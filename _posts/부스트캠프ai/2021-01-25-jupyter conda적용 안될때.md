---
layout: post
title: jupyter conda적용 안될때
categories: python
tags: [jupyter,python, anaconda]
---

## 문제
- conda로 가상환경만들고, conda로 모듈을 설치하고 `jupyter notebook`을 하였지만 jupyter에서는 모듈이 import가 안됨
- terminal에서는 conda가상환경 적용도 되고 모듈도 설치되었는데 jupyter는 적용이 안되고 있었음

## 해결
- `conda install notebook`를 해줘서 conda에서 jupyter가 돌게 해준다.

## 확인
- `jupyter kernelspec list`를 하면 conda가 깔린 폴더를 보여주는지 확인하면 된다.

## 덧붙임 (2026.12)

설치 후에도 import가 안 되면 jupyter가 어떤 python을 쓰는지 확인해본다. 노트북에서 `import sys; print(sys.executable)`을 실행했을 때 경로가 가상환경이 아니라면, 가상환경을 커널로 등록하고 노트북에서 그 커널을 선택한다.

```sh
conda install ipykernel
python -m ipykernel install --user --name 환경이름
```
