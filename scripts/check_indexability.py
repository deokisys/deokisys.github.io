#!/usr/bin/env python3
"""Check generated Jekyll output before publishing (no network or API calls).

Usage: python3 scripts/check_indexability.py _site --expected-count 269
Omit --expected-count when the blog's URL count changes.
"""
import argparse
import re
import sys
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

ORIGIN = "https://deokisys.github.io"
SITEMAP = ORIGIN + "/sitemap.xml"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
POST_PATH = re.compile(r"/\d{4}/\d{2}/\d{2}/")


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.canonicals = []
        self.links = []
        self.noindex = False
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        href = attrs.get("href") or ""
        if tag == "a" and href:
            self.links.append(href)
        if tag == "link" and "canonical" in (attrs.get("rel") or "").lower().split():
            self.canonicals.append(href)
        if tag == "meta" and (attrs.get("name") or "").lower() in ("robots", "googlebot"):
            tokens = re.split(r"[\s,]+", (attrs.get("content") or "").lower())
            if "noindex" in tokens or "none" in tokens:
                self.noindex = True


def normalized(url):
    parsed = urlsplit(url)
    # URL-encoded Korean paths and decoded paths represent the same resource.
    return (parsed.scheme.lower(), parsed.netloc.lower(), unquote(parsed.path),
            parsed.query, parsed.fragment)


def output_file(root, path):
    decoded = unquote(path)
    target = root / decoded.lstrip("/")
    if decoded.endswith("/"):
        target = target / "index.html"
    target = target.resolve()
    if not target.is_relative_to(root):
        raise ValueError(f"Path escapes site directory: {path}")
    return target


def check(root, expected_count):
    errors = []
    root = root.resolve()
    xml = ElementTree.parse(root / "sitemap.xml").getroot()
    entries = xml.findall("s:url", NS)
    locations = []
    pages = {}
    if not entries:
        errors.append("Sitemap has no URL entries")
    if expected_count is not None and len(entries) != expected_count:
        errors.append(f"Expected {expected_count} sitemap URLs; found {len(entries)}")

    for entry in entries:
        url = (entry.findtext("s:loc", default="", namespaces=NS) or "").strip()
        parsed = urlsplit(url)
        if parsed.scheme != "https" or parsed.netloc != "deokisys.github.io" or parsed.query or parsed.fragment:
            errors.append(f"Unexpected sitemap URL: {url}")
            continue
        key = normalized(url)
        if key in locations:
            errors.append(f"Duplicate sitemap URL: {url}")
        locations.append(key)
        lastmod = entry.findtext("s:lastmod", namespaces=NS)
        if lastmod:
            try:
                datetime.fromisoformat(lastmod.replace("Z", "+00:00"))
            except ValueError:
                errors.append(f"Invalid lastmod: {url}: {lastmod}")
        try:
            page = Page(output_file(root, parsed.path).read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            errors.append(f"Cannot read built page: {url}: {exc}")
            continue
        pages[key] = page
        if len(page.canonicals) != 1 or normalized(page.canonicals[0]) != key:
            errors.append(f"Canonical mismatch: {url}: {page.canonicals}")
        if page.noindex:
            errors.append(f"Noindex on sitemap URL: {url}")

    years = pages.get(normalized(ORIGIN + "/years/"))
    if not years:
        errors.append("Missing years archive")
    else:
        links = {normalized(urljoin(ORIGIN + "/years/", link)) for link in years.links}
        for key in locations:
            if POST_PATH.search(key[2]) and key not in links:
                errors.append(f"Sitemap post missing from years archive: {key[2]}")
        sitemap_posts = {key for key in locations if POST_PATH.search(key[2])}
        for key in links:
            if key[:2] == ("https", "deokisys.github.io") and POST_PATH.search(key[2]) and key not in sitemap_posts:
                errors.append(f"Years archive post missing from sitemap: {key[2]}")

    robots = (root / "robots.txt").read_text(encoding="utf-8").splitlines()
    if not any(line.strip() == "Sitemap: " + SITEMAP for line in robots):
        errors.append("robots.txt missing current sitemap URL")
    if any(re.fullmatch(r"\s*Disallow:\s*/\s*", line, re.I) for line in robots):
        errors.append("robots.txt contains a site-wide Disallow: /")

    print(f"Sitemap: {len(entries)} entries, {len(set(locations))} unique URLs")
    print(f"Built pages checked: {len(pages)}")
    for error in errors:
        print("ERROR:", error, file=sys.stderr)
    return not errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site_dir", type=Path)
    parser.add_argument("--expected-count", type=int)
    args = parser.parse_args()
    try:
        return 0 if check(args.site_dir, args.expected_count) else 1
    except (OSError, ValueError, ElementTree.ParseError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
