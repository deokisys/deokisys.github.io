---
layout: post
title: Axios x-www-form-urlencoded로 전송하기
categories: 웹
tags: [axios,x-www-form-urlencoded]
toc : true
math : true
---

## x-www-form-urlencoded 전송법
- 코드 스크랩 저장용

### 코드

```js

//전달하는 파라미터 지정
const params = new URLSearchParams()
params.append('키', '값')
params.append('키', true) //bool타입

//주소와 header 지정
const url = "url"
const config = {
    headers: {
        'Content-Type': 'application/x-www-form-urlencoded'//header타입 
    }
}

//전송
axios.post(url, params, config)
.then((result) => {//정상 응답
    res.json({"status":"good"})
})
.catch((err) => {//에러
    console.log(err)
    res.json({"status":"error"})
})
```


### 출처
- https://gist.github.com/akexorcist/ea93ee47d39cf94e77802bc39c46589b

## 덧붙임 (2026.12)

`URLSearchParams` 객체를 그대로 넘기면 axios가 `Content-Type`을 `application/x-www-form-urlencoded`로 맞춰주기 때문에 header 설정은 생략할 수 있다. 반대로 일반 객체를 넘기면 기본적으로 JSON으로 전송된다.

위 코드의 `res`는 axios의 응답이 아니라, 이 요청을 호출한 서버(Express 등)의 응답 객체다. axios가 받은 응답 데이터는 `result.data`에 들어 있다.
