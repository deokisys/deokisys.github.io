---
layout: post
title: 짜잘 ncloud sudo팁
categories: 기타개발
tags: [sudo,npm]
toc : true
math : true
---


## ncloud의 sudo 오류
- `sudo: unable to resolve host sjb`
- 에러는 아니지만 나오는 경고창
  - `/etc/hosts`의 127.0.0.1 줄의 localhost 뒤에 `/etc/hostname`에 적힌 호스트 이름을 추가해준다.
  - 둘의 이름이 달라서 생긴 오류라고 한다.

### npm 관리자권한 오류
- npm으로 -g옵션을 통해 설치를 하는데 permission denied에러가 나는경우
  - nvm으로 관리를 하는경우 아래의 명령어로 권한을 부여해준다.
  - `sudo chown -R $(whoami) ~/.nvm`

## 참고
- https://2ssue.github.io/programming/ubuntu_resolve_host_error/
- https://stackoverflow.com/questions/51923277/npm-install-permission-denied-error-using-root-user

## 덧붙임 (2026.12)

`/etc/hosts`의 `localhost`는 지우지 않는다. 호스트 이름은 사용자 계정 이름이 아니라 서버의 이름이고, 아래처럼 된다.

```
127.0.0.1 localhost 호스트이름
```

nvm으로 설치한 node는 `npm install -g`에 `sudo`가 필요 없다. 예전에 `sudo`로 설치해서 파일 소유자가 root로 바뀐 경우에 위의 `chown` 명령이 도움이 된다.
