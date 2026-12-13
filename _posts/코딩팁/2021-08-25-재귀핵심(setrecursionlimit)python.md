---
layout: post
title: 재귀핵심(setrecursionlimit)python
categories: 코딩테스트
tags: [코딩테스트, python,setrecursionlimit,재귀핵심]
toc : true
math : true
---

## 재귀핵심(setrecursionlimit)(python기준)
- 재귀와 같은 여러번 함수를 호출하는 경우 그 한계를 돌파하게 해줘서 어느순간 사라지는 호출을 막아준다.
- 재귀할때는 일단 쓰고 시작해야한다.

## 코드
```python
import sys
sys.setrecursionlimit(300000)
```

## 사용된곳(더있을 수 있음)
- https://programmers.co.kr/learn/courses/30/lessons/76503
- https://programmers.co.kr/learn/courses/30/lessons/64063

## 덧붙임 (2026.12)

CPython의 기본 재귀 한도는 1000이고, 이를 넘으면 `RecursionError`가 발생한다.

한도를 늘려도 메모리(스택)가 늘어나는 것은 아니라서, 너무 깊은 재귀는 프로그램이 그대로 종료될 수 있다. 깊이가 아주 크다면 `list`를 스택으로 쓰는 반복문으로 바꾸는 방법도 있다.
