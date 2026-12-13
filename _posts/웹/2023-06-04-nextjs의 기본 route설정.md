---
layout: post
title: nextjs의 기본 route설정
categories: 웹
tags: [nextjs, 설정, router]
toc: true
math: true
---

# nextjs에서 기본 router를 설정하자.
`example.com/`으로접속시 `example.com/main`로 접속하게 하고 싶을때

## next.config.js를 수정하자.
- redirects를 활용하자.
- 코드를 확인

```js
/** @type {import('next').NextConfig} */
const nextConfig = {
  //redirects를 적용
  async redirects() {
      return [
        {
          source: '/',
          destination: '/main',
          permanent: true, //캐쉬여부로 true를 하면 캐쉬에서 저장해서 리다이랙트 진행
        },
      ]
    },
}
module.exports = nextConfig

```


## 참고
- [참고 stackoverflow](https://stackoverflow.com/questions/70318668/can-you-create-a-default-route-in-next-js)

## 덧붙임 (2026.12)

`permanent: true`는 308, `false`는 307 상태 코드로 리다이렉트한다. `true`는 브라우저가 결과를 오래 기억하므로, 경로가 아직 바뀔 수 있다면 `false`로 두는 편이 안전하다.

`next.config.js`의 `redirects`는 서버가 필요한 기능이라, 정적 파일만 내보내는 설정(`output: 'export'`)에서는 동작하지 않는다.
