---
layout: post
title: GitHub Pages 블로그 검색 설정 다시하기 (sitemap, robots.txt, 구글 서치 콘솔)
categories: 기타개발
tags: [git블로그, github-pages, jekyll, sitemap, robots.txt, google search console, 색인, adsense]
toc: true
description: Jekyll 블로그의 사이트맵, robots.txt, 파비콘을 설정하고 Google Search Console에서 실제 크롤링 및 색인 상태를 확인하는 방법과 기존 설정의 문제점을 정리한다.
---

## 다시 블로그 설정을 확인하게 된 이유

- 예전에 [색인작업](https://deokisys.github.io/%EA%B8%B0%ED%83%80%EA%B0%9C%EB%B0%9C/2024/01/20/%EC%83%89%EC%9D%B8%EC%9E%91%EC%97%85.html)이라는 글을 작성했었다.
  - 구글에서 내가 작성한 post가 검색이 안돼서 직접 색인 요청을 했던 내용이다.
- 이번에는 애드센스 심사를 하다가 다시 문제가 발생했다.
  - ads.txt 파일이 브라우저에서는 잘 열리는데 애드센스에서는 찾을 수 없다고 나타났다.
  - 심사도 몇번 거절되었는데 정확히 어느 부분이 문제라는 것인지 파악하기 어려웠다.
- 예전에는 블로그를 만들면서 다른 사람의 블로그에 있는 설정을 따라 적용했었다.
  - 파일이 만들어지고 페이지가 잘 열리니 제대로 설정된 것이라 생각했다.
  - 하지만 내 블로그의 Jekyll 테마와 페이지 구조에 필요한 설정인지, 실제 검색엔진이 읽고 있는지까지는 확인하지 않았다.
- 그래서 이번에는 GPT를 활용하여 실제 github repository의 코드와 Google Search Console의 상태를 같이 확인하고 설정을 수정했다.
- 나중에 또 블로그를 만들거나 설정을 변경하게 되면 헷갈릴 수 있으니 왜 필요한지부터 정리해보자.

## 크롤링과 색인이란

- 크롤링(crawling)은 검색엔진의 봇이 웹 페이지를 방문하여 내용을 읽어오는 작업이다.
- 색인(indexing)은 읽어온 페이지의 내용을 분석하여 검색엔진의 색인에 저장하는 작업이다.
  - 색인이 생성되어야 일반적인 구글 검색결과에 페이지가 노출될 수 있다.
  - 색인이 생성되었다고 무조건 검색 상위에 노출되는 것은 아니다.

| 구분 | 하는 역할 |
| --- | --- |
| sitemap.xml | 검색엔진에게 사이트에 어떤 URL들이 있는지 알려준다. |
| robots.txt | 검색엔진의 크롤러가 어느 경로를 읽을 수 있는지 알려준다. |
| Google Search Console | 사이트 소유권을 확인하고 크롤링, 색인, 사이트맵 등의 상태를 확인하는 도구 |
| ads.txt | 사이트의 광고 판매가 허용된 판매자 정보를 알려주는 파일 |

- 사이트맵이 있다고 색인이 무조건 생성되는 것은 아니다.
- 사이트맵을 제출하면 모든 post를 하나하나 등록하지 않고도 구글이 URL을 발견하는데 도움을 줄 수 있다.
- Search Console의 검색용 크롤러와 애드센스의 광고 관련 크롤러는 역할이 다르다. 색인에 문제가 있다고 애드센스의 거절 원인이라고 단정할 수는 없다.

## 내 블로그의 설정 문제점

- 2026년 12월 29일 기준으로 확인한 내용이다.

| 확인한 부분 | 기존 상태 |
| --- | --- |
| sitemap.xml | 실제 파일에는 261개의 post URL만 존재 |
| Search Console 사이트맵 | 상태는 성공, 발견된 페이지는 251개, 마지막으로 읽은 날짜는 2024년 10월 11일 |
| 메인 페이지 | 색인은 존재했지만 최근 크롤링 날짜가 2026년 10월 24일 |
| 개인정보처리방침 | Google에 아직 알려지지 않은 URL이라고 나타남 |
| favicon.ico | 루트 경로에 파일이 없어 크롤링 통계에서 404가 발생 |
| robots.txt | 정상 접근 가능, 크롤링 차단 설정 없음 |

- 가장 먼저 sitemap.xml이 어떻게 만들어지는지 확인했다.

```xml
{% raw %}{% for post in site.posts %}
  <url>
    <loc>{{ site.url }}{{ post.url }}</loc>
  </url>
{% endfor %}{% endraw %}
```

- 기존 코드의 핵심 부분이다.
  - Jekyll에서 `site.posts`는 _posts의 게시글들을 의미한다.
  - 반복문이 게시글만을 대상으로 하므로 메인 페이지, 운영자 소개, 카테고리와 태그 페이지 같은 일반 페이지는 포함되지 않는다.
  - 내 블로그에는 개인정보처리방침 페이지도 있었는데 해당 페이지 역시 포함되지 않았다.
- jekyll-sitemap 플러그인도 이미 설정해놓았었다. 하지만 직접 작성한 sitemap.xml이 존재하고 있었고 실제 배포된 파일의 내용은 내가 작성해놓은 코드에 따라 생성되고 있었다.
- 사이트맵의 상태가 성공이라고 되어있어서 그냥 잘 되고 있다고 생각했다!
  - 성공 표시와 별개로 마지막으로 읽은 날짜, 발견된 페이지 수, 개별 URL의 최근 크롤링을 확인해야 한다.
  - 실제로 최근에 작성한 docker compose 글은 이미 색인이 되어 있었다. 사이트맵의 마지막 읽은 날짜가 오래되었다고 그동안 모든 페이지가 크롤링되지 않았다는 의미는 아니다.

## GitHub Pages 설정하기

- 아래는 Jekyll로 만들어진 `아이디.github.io` 형태의 사용자 블로그를 기준으로 한다.
  - 프로젝트용 GitHub Pages는 주소 뒤에 repository 이름이 들어갈 수 있다.
  - 커스텀 도메인을 사용한다면 실제 사용하고 있는 도메인 주소에 맞춰 설정한다.
- 내 블로그는 Jekyll의 Hamilton 테마를 사용하고 있다. 테마마다 파일의 위치나 페이지의 permalink는 다를 수 있다.

### _config.yml

```yml
url: 'https://아이디.github.io'
baseurl: ''

plugins:
  - jekyll-seo-tag
  - jekyll-feed
  - jekyll-sitemap
```

- 기존의 _config.yml 파일을 전부 덮어쓰지는 말고 필요한 부분만 추가하거나 수정한다.
- url은 블로그의 실제 도메인 주소이다.
  - 프로젝트용 페이지라면 예를 들어 url은 `https://아이디.github.io`, baseurl은 `/repository이름`이 된다.
  - 내 블로그처럼 도메인 바로 아래에서 서비스하는 경우 baseurl은 빈 문자열이거나 생략할 수 있다.
- jekyll-seo-tag는 제목, 메타데이터, canonical URL 등을 생성하는 플러그인이다. 해당 테마에서 head에 SEO 태그를 출력하고 있는지도 확인한다.
- jekyll-sitemap은 사이트맵을 자동 생성해준다.
  - 기본 생성 방식으로 충분하다면 직접 sitemap.xml을 작성할 필요는 없다.
  - 로컬에서 Jekyll로 빌드할 경우에는 설치된 gem이나 Gemfile에도 필요한 의존성이 있어야 한다.
  - 내 블로그는 기존에 직접 만든 sitemap.xml이 있었으므로 새 파일을 추가로 만들지 않고 기존 파일을 수정하였다.

## sitemap.xml 설정

### 먼저 자동 생성 플러그인이 있는지 확인

- 다른 블로그에서 sitemap.xml을 직접 만들라고 해서 나도 예전에 그냥 따라 만들었었다.
  - 테마마다 설정과 페이지의 구조가 다른데 내 블로그에 해당 코드가 필요한지 확인하지 않았던 것이다.
  - 이번에 확인해보니 이미 jekyll-sitemap이 설정되어 있었다!
- 사이트맵을 새로 작성하기 전에 먼저 `_config.yml`의 plugins 부분을 확인해보자.

```yml
plugins:
  - jekyll-seo-tag
  - jekyll-feed
  - jekyll-sitemap
  - jekyll-paginate
```

- 위 코드는 내 블로그에 이미 적용되어 있던 설정이다. 기존에 사용하던 다른 플러그인까지 지울 필요는 없다.
- Gemfile이나 테마의 `.gemspec` 파일에서도 jekyll-sitemap이 의존성으로 설정되어 있는지 확인한다.
  - 내 블로그의 Gemfile에는 `gemspec`이라고 작성되어 있고 `jekyll-theme-hamilton.gemspec`에 아래와 같은 코드가 있었다.

```ruby
spec.add_runtime_dependency "jekyll-sitemap", "~> 1.4"
```

- 즉 Gemfile에 jekyll-sitemap이라는 문구가 직접 나타나지 않더라도 테마에서 설치하고 있을 수 있다.
- 플러그인이 없다면 Jekyll을 사용하는 블로그인지 확인하고, 필요한 경우 Gemfile에 `gem 'jekyll-sitemap'`을 추가하여 `bundle install`을 진행한다. `_config.yml`의 plugins 목록에도 jekyll-sitemap을 추가한다.

### 플러그인을 이용해서 자동 생성하기

- jekyll-sitemap은 빌드할 때 post와 일반 HTML 페이지 등을 읽어 sitemap.xml을 만들어준다.
  - 별도로 사이트맵의 포맷을 작성하거나 글을 추가할 때마다 URL을 관리하지 않아도 된다.
  - 실제로 내 블로그에서 사용 중인 1.4.0 버전의 [플러그인 코드](https://github.com/jekyll/jekyll-sitemap/blob/v1.4.0/lib/jekyll/jekyll-sitemap.rb)를 확인해보면 이미 `/sitemap.xml` 경로를 사용하는 파일이 있을 경우 자동으로 생성하지 않는다.
  - 플러그인을 설정해놓고 내가 작성한 sitemap.xml까지 추가했으니 자동 생성 기능을 사용하지 않고 있었던 것이다.
- 기본 생성 방식으로 충분하다면 아래와 같이 진행하면 된다.

  1. `_config.yml`의 url과 baseurl이 실제 블로그 주소에 맞게 설정되어 있는지 확인한다.
  2. jekyll-sitemap이 의존성에 포함되어 있고 plugins에도 설정되어 있는지 확인한다.
  3. 기존에 직접 작성한 sitemap.xml이 있다면 내용을 백업해두고 소스 루트의 해당 파일만 제거한다. 이미 정상적으로 자동 생성되고 있다면 제거하거나 작성할 파일은 없다.
  4. 다시 빌드 및 배포하여 `/sitemap.xml`에 생성된 XML을 확인한다. 기존 글과 필요한 일반 페이지가 누락되지 않았는지, 불필요한 URL이 포함되지는 않았는지 확인한다.

- 로컬에서 빌드한다면 `bundle exec jekyll build` 실행 후 `_site/sitemap.xml`을 확인할 수 있다.
  - GitHub Pages에 배포한 후에도 실제 서비스 주소의 sitemap.xml이 정상적으로 열리는지 확인한다.
- 기본 생성 방식에서 특정 페이지를 사이트맵에서 제외하려면 해당 페이지의 front matter에 `sitemap: false`를 추가할 수 있다.
  - 일반 파일의 경우 `_config.yml`의 defaults를 이용하여 파일 경로별로 제외할 수도 있다. 예를 들어 검색에 노출할 필요가 없는 소유권 확인용 HTML 파일이 포함되었다면 해당 파일만 사이트맵에서 제외할 수 있다.
  - 사이트맵에서 제외한다고 페이지 자체가 삭제되거나 검색엔진의 색인이 차단되는 것은 아니다.
- 기존 사이트맵과 배포 주소가 동일하다면 robots.txt나 Search Console에 등록된 사이트맵 주소를 변경할 필요는 없다. 필요하면 같은 주소를 재제출한다.
- 이번에는 기존에 직접 작성한 파일의 문제점을 찾아 수정하였고, 아직 자동 생성 방식으로 전환한 것은 아니다.
  - 새로 블로그를 만드는 경우라면 먼저 플러그인의 자동 생성 방식을 사용해보고 필요한 URL이 잘 포함되는지 확인하는 편이 간단할 것 같다.

### 직접 sitemap.xml을 생성하는 방법

- 자동 생성 플러그인의 결과를 사용하기 어렵거나 사이트맵의 대상과 포맷을 직접 관리해야 하는 경우에는 아래 방법으로 작성할 수 있다.
- 이미 자동 생성된 사이트맵이 문제없이 동작한다면 이 부분은 넘어가도 된다.

- github repository의 Jekyll 소스 루트(_config.yml이 있는 위치)에 sitemap.xml을 작성한다.
- Jekyll은 Liquid 문법을 통해 빌드할 때 post의 목록을 가져올 수 있다.
  - post를 새로 작성할 때마다 사이트맵의 URL을 직접 추가할 필요가 없다.
- 이번에 내 블로그에 적용한 코드이다.

{% raw %}
```xml
---
layout: null
---
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  {% assign navigation_paths = '/|/about/|/privacy/|/categories/|/tags/|/years/' | split: '|' %}
  {% for path in navigation_paths %}
    <url>
      <loc>{{ path | absolute_url | xml_escape }}</loc>
    </url>
  {% endfor %}
  {% for post in site.posts %}
    <url>
      <loc>{{ post.url | absolute_url | xml_escape }}</loc>
      <lastmod>{{ post.lastmod | default: post.date | date_to_xmlschema }}</lastmod>
    </url>
  {% endfor %}
</urlset>
```
{% endraw %}

- 맨 위에 YAML front matter를 작성해주어야 Liquid 문법이 Jekyll에서 처리된다.
  - layout을 null로 지정한 이유는 XML 파일에 블로그의 HTML 레이아웃이 붙지 않도록 하기 위해서이다.
- navigation_paths
  - 게시글 외에 내 블로그에서 검색엔진이 발견할 수 있도록 추가할 주요 페이지들이다.
  - `/about/`, `/privacy/` 등은 실제 페이지가 존재하는 경로로 작성해야 한다. 없는 페이지를 그대로 추가하지 않도록 주의한다.
- absolute_url
  - Jekyll의 url, baseurl 설정을 이용하여 전체 주소를 생성한다.
- xml_escape
  - XML의 특수문자 때문에 문서가 깨지지 않도록 처리한다.
- lastmod
  - 게시글에 lastmod가 지정되어 있으면 사용하고, 없으면 게시글의 작성일을 사용한다.
  - 내용을 실제로 수정해서 날짜를 갱신하려면 post의 front matter에 `lastmod: 2026-12-29`처럼 실제 수정일을 지정해주면 된다.
  - 모든 글의 수정 시간을 현재 빌드 시간으로 바꾸는 방법은 사용하지 않는다.
  - 수정일을 알 수 없다면 lastmod 자체를 생략해도 된다.
- 이전에 작성했던 changefreq, priority는 구글에서 사용하지 않는 값이라 이번에 제거하였다.
- 404 페이지나 인증용 html 파일, 이미지 파일 등은 사이트맵에 넣지 않았다. 사이트맵에는 검색에 노출시키려는 실제 페이지의 대표 URL을 넣는다.

### 사이트맵 확인

- git에 commit을 했다고 바로 반영된 것은 아니다.
  1. repository의 Settings - Pages에서 배포 브랜치 또는 GitHub Actions 설정을 확인한다.
  2. Actions에서 GitHub Pages 빌드와 배포가 성공했는지 확인한다.
  3. 브라우저에서 실제 배포된 주소에 직접 접속한다.

```text
https://아이디.github.io/sitemap.xml
```

- 실제 XML이 나타나야 한다. Liquid 코드가 그대로 나타나거나 404가 나온다면 정상적으로 생성된 것이 아니다.
- `<loc>` 항목이 어떤 URL을 출력하는지 확인한다.
  - 전체 도메인이 맞는지, 글과 일반 페이지가 모두 포함되는지, 중복 URL은 없는지 확인한다.
- 배포 직후에는 캐시 때문에 기존 사이트맵이 잠시 나타날 수 있으니 새로고침 후 다시 확인한다.

## robots.txt 작성

- sitemap.xml과 같이 repository의 소스 루트에 `robots.txt` 파일을 생성한다.

```text
User-agent: *
Allow: /

Sitemap: https://아이디.github.io/sitemap.xml
```

- User-agent: * 는 특정 봇에 한정하지 않고 이 규칙을 적용한다.
- Allow: / 는 모든 경로를 크롤링할 수 있도록 한다는 의미이다.
  - 반대로 Disallow: / 를 써놓으면 전체 경로를 크롤링하지 못하게 된다.
- Sitemap에는 실제 배포된 사이트맵의 전체 주소를 작성한다.
- 브라우저에서 `https://아이디.github.io/robots.txt`를 열어 내용이 출력되는지 확인한다.
- robots.txt는 도메인의 루트 경로에 있어야 한다. 프로젝트용 페이지라면 /repository이름/robots.txt에 파일을 만들어도 도메인 전체의 robots.txt를 제어할 수 있는 것은 아니다.
- 검색에서 페이지를 제외할 목적이라면 robots.txt의 차단만 사용하는 것은 적절하지 않다. 크롤러가 읽을 수 있는 페이지에 noindex를 설정하는 등 목적에 맞게 처리해야 한다.

## favicon.ico

- Search Console의 설정 - 크롤링 통계에서 404가 발생한 URL을 확인하다 보니 대부분 favicon.ico였다.
- favicon은 브라우저 탭 등에 표시되는 작은 아이콘이다.
- 내 블로그에는 이미 `assets/img/favicon/favicon.ico`가 있었다.
  - 그런데 일부 요청은 `/favicon.ico`로 들어오고 있었다.
  - 기존 파일을 루트에도 복사해서 해당 경로에서 아이콘이 정상적으로 열리도록 수정했다.

```sh
cp assets/img/favicon/favicon.ico favicon.ico
```

- 위 명령은 내 테마의 파일 위치를 기준으로 한다. 다른 테마에서는 기존 favicon의 경로에 맞춰서 사용하면 된다.
- favicon이 없다면 정사각형 아이콘 이미지를 준비하고 ico 파일이나 png 파일을 사용하면 된다.
- head에 favicon의 경로를 명시해줄 수도 있다.

{% raw %}
```html
<link rel="icon" href="{{ '/favicon.ico' | relative_url }}">
```
{% endraw %}

- 내 블로그에는 기존 PNG 파비콘을 참조하는 link 태그들이 있어 그대로 유지했다. 루트에 파일만 추가하였다.
- favicon의 404 자체가 색인 실패나 광고 승인 실패의 이유라고 볼 수는 없다. 실제 불필요한 404가 있었다는 점에서 수정하였다.

## Google Search Console에 등록하기

- [Google Search Console](https://search.google.com/search-console/)에 접속해서 구글 계정으로 로그인한다.

### 소유권 확인하기

- 좌측 상단에서 속성 추가를 선택한다.
- 직접 DNS 설정을 할 수 없는 github.io 블로그의 경우 URL 접두어 방식을 이용하면 된다.
  - `https://아이디.github.io/`를 등록한다.
  - http와 https, 커스텀 도메인과 github.io 주소를 혼동하지 않도록 한다.
  - 예전에 사용했던 도메인이 있다면 현재 서비스 중인 주소를 기준으로 등록한다.
- 이미 등록한 속성이 있다면 다시 추가하거나 삭제할 필요는 없다.

#### HTML 파일 방식

1. Google이 제공하는 소유권 확인용 html 파일을 다운로드한다.
2. Jekyll 소스 루트에 파일 이름과 내용을 변경하지 않고 추가한다.
3. 배포 후 Google에서 안내한 URL에 브라우저로 접속해서 파일이 열리는지 확인한다.
4. Search Console의 확인 버튼을 눌러서 소유권 확인을 완료한다.

- 확인을 완료했다고 파일을 삭제하면 안된다. 구글에서 소유권을 다시 확인할 수 있다.

#### 메타 태그 방식

- HTML 파일 대신 Google이 제공하는 메타 태그를 메인 페이지의 head에 넣는 방법도 있다.

```html
<meta name="google-site-verification" content="구글에서 받은 인증값">
```

- Jekyll 테마에서는 보통 `_includes/head.html` 또는 `_includes/custom-head.html`에서 설정할 수 있다.
- jekyll-seo-tag를 사용하고 테마의 head에서 SEO 태그를 출력하고 있다면 _config.yml의 google_site_verification에 인증값을 추가하는 방법도 있다.
- 실제 배포된 홈페이지의 페이지 소스를 확인해서 메타 태그가 head에 출력되는 것을 확인한 후 소유권 확인을 진행한다.

### Sitemaps 등록하기

1. 좌측 메뉴에서 색인생성 - Sitemaps를 선택한다.
2. 새 사이트맵 추가 부분에 `sitemap.xml`을 입력한다. 앞의 사이트 주소가 이미 입력되어 있다면 전체 주소를 중복으로 입력하지 않아도 된다.
3. 제출 버튼을 눌러준다.
4. 제출된 사이트맵의 상태를 확인한다.

- 기존에 같은 파일이 등록된 경우 내용이 크게 변경되었거나 다시 확인이 필요할 때 같은 주소를 재제출할 수 있다.
- 내 블로그는 기존에 등록된 사이트맵을 삭제하지 않고 재제출하였다.
- 제출 날짜와 마지막으로 읽은 날짜는 다른 값이다.
  - 제출 날짜는 내가 사이트맵을 등록한 날짜이다.
  - 마지막으로 읽은 날짜는 구글에서 사이트맵을 실제로 읽은 날짜이다.
- 사이트맵이 제출됐다고 바로 새로운 페이지 수로 변경되는 것은 아니다. 구글에서 다시 처리할 때까지 기다려야 한다.

## 색인 생성 확인하기

- Search Console의 URL 검사를 이용하면 특정 URL이 현재 어떻게 처리되어 있는지 확인할 수 있다.

1. 상단의 URL 검사 입력란에 메인 페이지나 확인하려는 post의 전체 URL을 입력한다.
2. URL이 Google에 등록되어 있는지 확인한다.
3. 페이지 색인 생성 부분을 펼쳐서 최근 크롤링 날짜, 크롤링 허용 여부, 페이지 가져오기 성공 여부, 표준 URL을 확인한다.
4. 우측 상단의 실제 URL 테스트를 선택하면 현재 배포된 페이지가 구글에서 접근 가능한지도 확인 가능하다.
5. 색인이 없거나 내용이 변경된 중요한 페이지에 대해서는 색인 생성 요청을 진행한다.

- 실제 URL 테스트는 현재 상태를 확인하는 것이고, URL 검사에서 처음 나타나는 결과는 구글이 기존에 수집한 정보를 보여주는 것이다.
- 색인 생성 요청됨은 크롤링 대기열에 들어갔다는 의미이다.
  - 바로 색인이 등록되었다는 의미는 아니다.
  - 구글의 재수집에는 며칠에서 몇주 정도 걸릴 수 있으며, 모든 URL의 색인이 생성된다는 보장도 없다.
  - 같은 URL을 계속 요청해도 빨라지는 것은 아니다.

### 색인이 생성되지 않는 이유 확인

| 표시되는 상태 | 확인해야 할 부분 |
| --- | --- |
| Google에는 아직 알려지지 않은 URL | 사이트맵 및 내부 링크에 주소가 포함되어 있는지 확인 |
| 발견됨 - 현재 색인이 생성되지 않음 | URL은 발견했지만 아직 크롤링되지 않음. 접근 상태와 내부 링크 등을 확인하고 기다린다. |
| 크롤링됨 - 현재 색인이 생성되지 않음 | 이미 크롤링한 상태. 중복 페이지인지, 내용이 충분한지, canonical 설정 등을 확인 |
| robots.txt에 의해 차단됨 | robots.txt의 차단 규칙 확인 |
| noindex 태그에 의해 제외됨 | HTML 메타 태그나 HTTP 헤더의 noindex 확인 |
| 찾을 수 없음(404) | 실제 배포 주소 및 페이지의 permalink 확인 |

- 단순히 색인이 안되었다고 기존 post를 삭제할 필요는 없다. 제외된 이유를 확인하고 의도치 않은 설정이 있는지 확인하는 것이 먼저이다.
- 검색창에 아래처럼 site: 필터를 사용해서 검색해볼 수도 있다.

```text
site:아이디.github.io 검색할 내용
```

- site: 검색은 대략적으로 검색 노출을 확인하는 용도이다. 전체 색인된 URL의 목록을 보장하지 않으므로 특정 URL의 색인 상태는 Search Console에서 확인한다.

## ads.txt는 별개이다

- 애드센스를 신청한 사람이라면 Google에서 제공하는 ads.txt 내용도 내 블로그의 루트에 파일로 추가한다.

```text
google.com, pub-XXXXXXXXXXXXXXXX, DIRECT, f08c47fec0942fa0
```

- 예시이므로 pub- 뒤의 값은 자신의 애드센스 계정에서 제공되는 게시자 ID로 바꿔야 한다. 실제로는 안내받은 한 줄을 그대로 복사하는 것이 간단하다.
- Search Console의 소유권 확인 메타 태그, 애드센스의 소유권 확인용 메타 태그, ads.txt는 용도가 다르다.
- 확인할 것
  - `https://아이디.github.io/ads.txt` 주소로 로그인하지 않고도 접속 가능한가?
  - 실제 등록한 사이트의 도메인과 파일이 배포된 도메인이 일치하는가?
  - Google이 제공한 게시자 ID 등 내용이 정확히 일치하는가?
  - HTML 오류 페이지가 아니라 실제 텍스트가 제공되는가?
- 내 블로그는 애드센스에서 사이트 소유권 확인은 통과했으나 사이트 목록의 ads.txt 상태는 찾을 수 없음으로 표시되고 있었다.
  - 직접 파일을 확인했을 때는 정상적으로 열렸고 게시자 ID도 일치했다.
  - Google의 안내에 따르면 ads.txt의 상태가 변경되기까지 며칠 정도 걸릴 수 있고 광고 요청이 적은 사이트는 한달 정도 걸릴 수도 있다고 한다.
  - 이 이유만으로 심사가 거절된 것인지는 확인되지 않았다. 사이트를 삭제하고 계속해서 심사를 다시 요청하는 방식은 피하는 것이 좋다.

## 수정 결과

- 기존 post를 삭제하거나 URL을 변경하지 않고 설정만 수정하였다.
- 기존 설정에 비해 sitemap에 무엇이 추가되었고 실제로 작동하는지도 확인했다.

| 구분 | 수정 전 | 수정 후(설정 점검 시점) |
| --- | --- | --- |
| 전체 사이트맵 URL | 261개 | 267개 (기존 261개 + 일반 페이지 6개) |
| 중복 URL | - | 0개 |
| 기존 게시글 URL | 261개 | 모두 유지 |
| /favicon.ico | 404 | 정상 이미지 출력 |
| 사이트맵 제출 날짜 | 2026-12-13 | 2026-12-29 재제출 완료 |
| 홈페이지, 소개, 개인정보처리방침 | 기존 상태 확인 | 색인 생성 요청 접수 완료 |

- [실제 수정한 PR](https://github.com/deokisys/deokisys.github.io/pull/2)
- [내 블로그의 sitemap.xml](https://deokisys.github.io/sitemap.xml)
  - 위 URL 개수는 설정 수정 후 이 글을 추가하기 전 확인한 개수이다. 이후 게시글을 추가하면 자동으로 증가한다.
- 2026년 12월 29일 현재 아직 애드센스 심사 중이며, 사이트맵과 색인 갱신 결과도 이후에 확인해야 한다.
  - 이번 작업은 애드센스 승인을 보장하는 방법이 아니다. 실제 블로그 구조에 맞춰 검색엔진이 사이트를 읽을 수 있는 기본 환경을 다시 확인한 것이다.

## 다음에 확인할 것

- [ ] 실제 서비스 주소와 _config.yml의 url이 일치하는가?
- [ ] jekyll-sitemap 플러그인이 이미 설정되어 있는지, 직접 작성한 사이트맵이 자동 생성 기능을 대신하고 있지는 않은지 확인했는가?
- [ ] sitemap.xml에 post와 필요한 일반 페이지가 포함되어 있는가?
- [ ] robots.txt가 루트에서 접근 가능하고 사이트맵 주소가 올바른가?
- [ ] GitHub Pages 배포에 성공했는가?
- [ ] Search Console에서 현재 도메인의 소유권이 확인되어 있는가?
- [ ] 사이트맵의 마지막 읽은 날짜와 발견 페이지 수를 확인했는가?
- [ ] URL 검사에서 주요 페이지의 크롤링 및 색인 상태를 확인했는가?
- [ ] 애드센스를 사용한다면 ads.txt 상태와 심사 상태를 별도로 확인했는가?

- 예전에는 설정 방법만 찾아서 적용하고, 만들어진 파일이 올바른지 확인하는 과정을 넘어갔었다.
- 다른 블로그의 코드를 참고하더라도 사용하는 테마나 페이지 구조에 따라 결과가 다를 수 있다. 파일을 생성하는 것에서 끝내지 말고 실제 배포된 파일과 검색엔진의 상태까지 확인하자.

## 참고

- [GitHub Pages와 Jekyll](https://docs.github.com/en/pages/setting-up-a-github-pages-site-with-jekyll/about-github-pages-and-jekyll)
- [GitHub Pages 배포 설정](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [jekyll-sitemap](https://github.com/jekyll/jekyll-sitemap)
- [Jekyll Liquid Filter](https://jekyllrb.com/docs/liquid/filters/)
- [사이트맵 제작 및 제출하기 - Google 공식문서](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap?hl=ko)
- [robots.txt - Google 공식문서](https://developers.google.com/search/docs/crawling-indexing/robots/intro?hl=ko)
- [Search Console 소유권 확인](https://support.google.com/webmasters/answer/9008080?hl=ko)
- [Search Console 사이트맵 보고서](https://support.google.com/webmasters/answer/7451001?hl=ko)
- [Google 재크롤링 요청](https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl?hl=ko)
- [애드센스 ads.txt 문제해결](https://support.google.com/adsense/answer/12171244?hl=ko)
