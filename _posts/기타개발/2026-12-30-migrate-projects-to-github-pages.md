---
layout: post
date: 2026-12-30 08:50:25 +0900
title: 개인 프로젝트를 GitHub Pages로 이전하기 (Webpack, GitHub Actions)
categories: 기타개발
tags: [github, github-pages, action, webpack, react, 배포]
toc: true
description: 개인 서버에 rsync로 배포했던 화장 시뮬레이터와 각스더를 GitHub Pages로 옮기는 이유, 기존 배포 방식 및 설정 방법을 정리한다.
---

## 다시 GitHub Pages를 사용하게 된 이유

- 요새 GPT의 사이트 기능을 이용하여 간단한 웹 프로젝트를 만들고 바로 확인하고 있다.
  - 그러다보니 예전에 내가 개인 프로젝트를 만들어서 배포할 때에도 비슷한게 있었던게 기억났다. 바로 GitHub Pages이다.
- 내가 예전에 직접 개발해서 퍼블리싱했던 화장 시뮬레이터와 각스더의 repository를 다시 확인했다.
  - 두 프로젝트 모두 React와 Webpack을 이용하여 빌드하고, GitHub Actions에서 내가 관리하는 서버로 파일을 옮기는 구조로 만들어놨었다.
  - 각스더는 예전에 GitHub Pages에도 올렸던 흔적이 있었다. gh-pages 브랜치가 지금도 존재한다.
- 기능 중 서버에서 데이터를 처리할 필요가 없는 것들은 굳이 내가 서버를 관리하면서 서비스할 필요가 없지 않을까 싶었다.

### 예전에 작성했던 글

- [github페이지에 간단 호스팅](https://deokisys.github.io/%EC%9B%B9/2021/11/23/github%ED%8E%98%EC%9D%B4%EC%A7%80%EC%97%90-%EA%B0%84%EB%8B%A8-%ED%98%B8%EC%8A%A4%ED%8C%85.html) (2021-11-23)
  - 예시로 넣은 repository 주소가 바로 지금 이전하는 각스더였다. 당시에는 gh-pages 패키지를 설치하고 로컬에서 빌드하여 직접 배포했다.
- [github action과 ssh](https://deokisys.github.io/%EA%B8%B0%ED%83%80%EA%B0%9C%EB%B0%9C/2021/12/22/github-action%EA%B3%BC-ssh.html) (2021-12-22)
  - SSH, SCP, rsync를 이용해서 내 서버로 파일을 보내는 방법을 정리한 내용.
- [github페이지를 action으로 한번에](https://deokisys.github.io/%EC%9B%B9/2021/12/23/github%ED%8E%98%EC%9D%B4%EC%A7%80%EB%A5%BC-action%EC%9C%BC%EB%A1%9C-%ED%95%9C%EB%B2%88%EC%97%90.html) (2021-12-23)
  - 직접 빌드하고 배포하던 과정을 Action으로 자동화했었다.
- [도메인 변경후 ncloud설정 및 다른 설정들](https://deokisys.github.io/%EA%B8%B0%ED%83%80%EA%B0%9C%EB%B0%9C/2022/11/27/%EB%8F%84%EB%A9%94%EC%9D%B8-%EB%B3%80%EA%B2%BD%ED%9B%84-ncloud%EC%84%A4%EC%A0%95.html) (2022-11-27)
  - 도메인 갱신 가격이 올라 다른 도메인으로 변경하면서 DNS, Nginx, SSL 설정 등을 수정한 내용이다.

## 기존 배포 방식

- 로컬에서 React를 개발하고 github에 코드를 올린다.
- Action에서 Node.js를 설치하고 라이브러리 설치 및 Webpack 빌드(`npm run build`)를 진행한다.
- 빌드를 통해 만들어진 `dist/` 폴더의 내용을 rsync를 이용하여 서버로 보낸다.
- 서버의 Nginx 등을 통해 해당 파일을 서비스할 수 있도록 설정해놓고, 도메인과 연결한다.

```text
GitHub repository
    ↓ GitHub Actions (npm install / npm run build)
dist/
    ↓ SSH + rsync
개인 서버의 웹 서비스 디렉토리
    ↓ Nginx, DNS, SSL 설정
사용자 브라우저
```

- 두 repository에 작성해뒀던 기존 workflow를 확인하니 아래와 같은 차이가 있었다.

| 구분 | 화장 시뮬레이터 | 각스더 |
| --- | --- | --- |
| repository | w4makeupFE | foundark-Front |
| Action 실행 브랜치 | master | develop |
| Node 버전 | 19.9.0 | 18.17.0 |
| 빌드 결과 | dist/ | dist/ |
| rsync 대상 | /var/www/face/ | /var/www/foundark/ |
| 예전 도메인 | face.deokisys.xyz | loa.deokisys.site |

- 기존 workflow에서 공통으로 사용했던 rsync 부분은 아래와 같다. 실제 서버 접속 정보는 repository의 Secrets를 이용했었다.

{% raw %}
```yml
- name: rsync market
  uses: burnett01/rsync-deployments@5.1
  with:
    switches: -avzr
    path: dist/
    remote_path: /var/www/face/
    remote_host: ${{ secrets.SSH_HOST }}
    remote_user: ${{ secrets.SSH_USERNAME }}
    remote_key: ${{ secrets.SSH_KEY }}
```
{% endraw %}

- 직접 서버를 관리하면 백엔드와 프론트를 같은 환경으로 구성하는 등 자유롭게 사용할 수 있다.
- 이와 별개로 정적 파일만 서비스하는 경우에는 아래와 같은 부분까지 내가 관리하게 된다.
  - **관리의 편의**: 서버의 운영체제, Nginx, 인증서, SSH 접속 정보, 파일 경로 등을 관리해야 한다.
  - **도메인 변경**: 저렴한 가격의 도메인을 구매하다 갱신 비용이 증가하면 다른 도메인을 사용할 수 있다. 변경 시 DNS, Nginx 및 HTTPS 설정도 다시 확인해야 한다.
  - **서버 구독 해지 가능성**: 다른 서비스를 더 이상 운영하지 않게 된다면 유료 서버를 해지할 수도 있다. 프론트만 있는 프로젝트까지 함께 내려가는 것은 아쉽다.
- GitHub Pages의 기본 주소를 사용하는 경우 별도의 도메인 구매와 서버 구독 없이 이런 정적 프로젝트를 유지할 수 있다.

## GitHub Pages란

- HTML, CSS, JavaScript 등 정적 파일을 GitHub repository에서 웹사이트로 호스팅해주는 기능이다.
- 빌드된 React, Vue 프로젝트도 가능하다. 서버에서 동작해야 하는 Express, FastAPI, Spring Boot 등의 프로그램을 Pages에서 직접 실행할 수 있는 것은 아니다.
- 공개 repository는 GitHub Free에서도 사용 가능하다. 비공개 repository에서 Pages를 이용하려면 지원되는 유료 플랜이 필요하며, 비공개 repository라고 해서 일반 Pages 사이트까지 비공개가 되는 것은 아니다.
- 프로젝트용 Pages의 기본 주소는 `https://아이디.github.io/repository이름/` 형태이다.
  - 블로그용 repository와는 다른 repository를 사용해도 된다.
- 상업용 SaaS나 온라인 비즈니스를 무료로 운영하기 위한 용도로 사용할 수 있는 서비스는 아니다. [GitHub Pages 제한사항](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) 참고.

## GitHub Pages 설정하기

### 1. 빌드 확인

- Pages에서 호스팅할 것은 소스코드 전체가 아니라 빌드된 파일들이다.
- 사전에 실제 프로젝트에서 빌드가 되는지 확인한다. 이번 두 프로젝트의 webpack output은 dist로 설정되어 있다.

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm run build
```

- 예전에 사용했던 node-sass는 Dart Sass로 변경했고 Pages의 Action은 Node.js 22를 사용하도록 설정했다.
  - 이 프로젝트의 브라우저용 의존성을 정리한 뒤 install script 없이 빌드하도록 설정한 것이다. 다른 프로젝트가 postinstall이나 네이티브 모듈을 필요로 한다면 무조건 ignore-scripts 옵션을 따라 사용할 필요는 없다.
- `dist/index.html`과 JavaScript, CSS, 이미지 등이 정상적으로 생성되었는지 확인한다.

### 2. repository의 Pages 설정

1. GitHub에서 배포할 repository로 이동한다.
2. Settings - Pages로 이동한다.
3. Build and deployment의 Source에서 **GitHub Actions**를 선택한다.

- 예전 글에서는 gh-pages 브랜치를 만들어 빌드된 결과를 올리고, Deploy from a branch를 선택했었다.
- 지금도 그 방식은 가능하지만 이번에는 GitHub의 공식 Pages Action을 이용하여 빌드 결과(artifact)를 직접 배포하는 방식을 사용한다.
  - 매번 빌드 파일을 따로 gh-pages 브랜치에 commit할 필요가 없다.
  - 기존 gh-pages 브랜치를 삭제할 필요도 없다.

### 3. GitHub Actions 설정

- repository의 `.github/workflows/main.yml`에서 기존 rsync 배포 단계를 Pages 배포로 교체한다.
- 아래는 설정의 핵심 부분이다. 실제 두 프로젝트는 PR에서는 빌드만 수행하고 master에 반영하면 배포하도록 build와 deploy job을 나눴다.

{% raw %}
```yml
name: Build and deploy to GitHub Pages

on:
  pull_request:
    branches: [master]
  push:
    branches: [master]
  workflow_dispatch:

permissions:
  contents: read

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-node@v6
        with:
          node-version: "22"
          cache: npm
      - run: npm ci --ignore-scripts --no-audit --no-fund
      - run: npm run build
      - name: Upload site
        if: github.event_name != 'pull_request' && github.ref == 'refs/heads/master'
        uses: actions/upload-pages-artifact@v4
        with:
          path: dist

  deploy:
    if: github.event_name != 'pull_request' && github.ref == 'refs/heads/master'
    needs: build
    runs-on: ubuntu-latest
    permissions:
      contents: read
      pages: write
      id-token: write
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - uses: actions/configure-pages@v5
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v4
```
{% endraw %}

- upload-pages-artifact: 빌드 결과 폴더를 Pages에 배포할 수 있는 artifact로 만든다.
- deploy-pages: 위에서 만든 artifact를 Pages에 배포한다.
- pages: write, id-token: write는 배포 job에 필요한 권한이다. 기존 서버의 SSH 키를 Action에 추가할 필요는 없다.
- 위에서는 내 repository의 기본 브랜치가 master이므로 master를 사용한다. 기본 브랜치가 main인 repository라면 main으로 변경한다.

### 4. React 프로젝트의 경로

- 프로젝트용 Pages는 도메인의 루트가 아닌 repository 이름 밑에 사이트가 위치한다.
- 예를 들어 `/image.png`는 `https://deokisys.github.io/image.png`를 바라본다. 각스더에서 원하는 이미지가 있는 경로는 `/foundark-Front/` 쪽이다.
- Webpack에서 빌드된 스크립트와 이미지가 상대 경로로 제공되도록 `output.publicPath: "auto"`를 사용하고, CSS의 이미지 경로 및 동적으로 참조하는 이미지도 확인하였다.
- React Router의 Browser Router는 하위 URL에서 새로고침했을 때 정적 호스팅이 해당 경로를 별도의 파일로 찾으므로 404가 발생할 수 있다.
  - 각스더에서는 Hash Router를 사용하도록 변경했다.
  - 예시: `/foundark-Front/#/ella`. # 뒤 내용은 서버로 요청하는 경로가 아닌 프론트의 라우터에서 처리하는 값이다.

### 5. 배포 확인

- Actions에서 build와 deploy가 모두 성공하는지 확인한다.
  - PR에서 build만 성공한 것은 사이트 배포가 완료된 것은 아니다.
- Settings - Pages의 공개 주소에 접속한다.
- 실제 브라우저에서 JS, CSS, 모델 파일 등이 정상적으로 로딩되는지 확인한다. 각스더는 메뉴 이동 및 새로고침도 확인할 것.
- 예전 서버나 도메인은 다른 프로젝트에서 사용하고 있을 수 있으므로 새 사이트의 동작이 확인되기 전에는 해지하지 않는다.

## 이번에 이전한 프로젝트

### 화장 시뮬레이터

- [w4makeupFE repository](https://github.com/deokisys/w4makeupFE)
- 예전에 개발했던 얼굴 화장 시뮬레이션 UI이다.
- face-api.js의 얼굴인식과 랜드마크를 통해 입술과 볼의 위치를 알아내고, Canvas에 색을 적용하여 전후를 비교할 수 있다.
- 서버로 사진을 전송하여 연산하는 방식이 아니라 브라우저에서 처리한다.
- 기존에 외부에서 모델을 불러오고 있었지만 repository에 있는 face landmark / tiny face detector 모델을 빌드 결과의 models 폴더에 같이 넣도록 변경했다. 이전 환경의 아이콘 링크도 기존 로컬 이미지로 변경했다.
- [변경 PR](https://github.com/deokisys/w4makeupFE/pull/4)

### 각스더 (Foundark)

- [foundark-Front repository](https://github.com/deokisys/foundark-Front)
- 로스트아크를 하면서 직접 만들어 사용하던 도구들을 모아놓은 사이트이다.
  - 아브렐슈드 파메 계산기, 엘라어 생성기, 초월 도구.
- 초기에 만들었던 각인 검색 기능은 API 서버가 필요하고, 현재 React 메뉴에는 연결되어 있지 않으므로 이번 정적 배포에는 포함하지 않는다. 기존 코드는 삭제하지 않는다.
- 엘라어 이미지가 예전 Ncloud Object Storage의 주소를 사용하고 있어 원래 파일을 repository에 포함하도록 변경하였다.
- 초월 카드 이미지 경로와 새로고침 경로도 수정했다.
- [변경 PR](https://github.com/deokisys/foundark-Front/pull/57)

## 배포 주소

- 두 프로젝트 모두 로컬 production 빌드 및 GitHub Actions의 build, deploy가 성공했다.
  - [화장 시뮬레이터 Action 실행 결과](https://github.com/deokisys/w4makeupFE/actions/runs/52639796113)
  - [각스더 Action 실행 결과](https://github.com/deokisys/foundark-Front/actions/runs/52639785608)
- 실제 공개 페이지에서도 HTML, JS, CSS 및 이미지 파일이 정상적으로 로딩되는 것을 확인했다.
  - 화장 시뮬레이터는 얼굴인식 모델의 manifest와 weight 파일들이 정상적으로 제공되고 모델 로딩 후 사진 선택이 활성화되는 것까지 확인했다. 실제 얼굴 사진으로 화장 결과를 확인하는 테스트는 별도로 진행하지 않았다.
  - 각스더는 기존 reducer 테스트 31개가 통과했으며 파메 계산기, 엘라어 생성기, 초월 도구 메뉴 이동 및 초월 카드 이미지, 하위 페이지에서의 새로고침을 확인했다.
- 각스더의 develop 브랜치도 master의 이전 변경 사항까지 fast-forward하여 기존 rsync workflow가 남아있지 않도록 정리했다. 기존 gh-pages 브랜치는 그대로 두었다.

| 프로젝트 | GitHub Pages 주소 |
| --- | --- |
| 화장 시뮬레이터 | [화장 시뮬레이터 바로가기](https://deokisys.github.io/w4makeupFE/) |
| 각스더 | [각스더 바로가기](https://deokisys.github.io/foundark-Front/) |

- 예전에 직접 구성했던 배포 과정도 좋은 경험이었으나, 간단한 프론트 프로젝트를 계속 서비스하기 위해 서버까지 유지할 필요는 없을 것 같다.
- 앞으로는 서버가 필요한 프로젝트와 정적 호스팅으로 충분한 프로젝트를 구분하고, 정적 웹 프로젝트는 가능하면 GitHub Pages 등을 이용해보려고 한다.

## 참고

- [GitHub Pages 사용법](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [GitHub Custom Pages Actions](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
