---
layout: post
title: docker compose 명령어와 compose.yaml 정리
categories: 기타개발
tags: [docker, docker-compose, compose.yaml]
toc: true
description: docker compose up, down, ps 명령어와 compose.yaml의 image, restart, volumes, networks, healthcheck, depends_on 설정을 정리했습니다.
---

## docker compose란
- 여러 컨테이너의 설정을 `compose.yaml` 파일 하나에 적고 한 번에 실행하는 도구
- 예전에는 `docker-compose`였고, 지금은 docker의 플러그인인 `docker compose`를 쓴다.

## 파일 이름
- 지금 권장하는 이름은 `compose.yaml`이다. `compose.yml`도 된다.
- 예전 이름인 `docker-compose.yaml`, `docker-compose.yml`도 호환을 위해 계속 읽는다.
- 둘 다 있으면 `compose.yaml`을 우선한다.

## 자주 쓰는 명령어
- 아래 명령은 `compose.yaml`이 있는 폴더에서 실행한다.

### 실행과 삭제
```sh
docker compose up        # 컨테이너를 만들고 실행 (로그가 터미널에 계속 나온다)
docker compose up -d     # 백그라운드로 실행
docker compose down      # 컨테이너와 네트워크를 삭제
docker compose down -v   # 볼륨까지 삭제
```

- `down`만 하면 이름 있는 볼륨은 남는다. DB 데이터가 유지된다.
- `down -v`는 볼륨도 지운다. **DB 데이터가 사라지니 주의한다.**
  - 내 컴퓨터의 폴더를 직접 연결한 것(bind mount)은 지워지지 않는다.

### 파일을 지정해서 실행하기 (-f)
- 아무것도 지정하지 않으면 위의 기본 이름 파일을 읽는다.
- 다른 이름의 파일은 `-f`로 지정한다. `-f`는 `up` 같은 명령보다 **앞에** 적는다.

```sh
docker compose -f compose.dev.yaml up -d
docker compose -f compose.dev.yaml down     # 내릴 때도 같은 파일을 지정
```

- `-f`를 여러 번 쓰면 파일들을 합쳐서 실행한다. 같은 항목은 뒤의 파일이 덮어쓰거나 덧붙인다.

```sh
docker compose -f compose.yaml -f compose.prod.yaml up -d
```

- 합칠 때 파일 안의 상대 경로는 첫 번째 파일의 위치를 기준으로 한다.
- 파일을 나눠도 프로젝트 이름이 같으면 같은 프로젝트로 다뤄진다. 개발용과 운영용을 동시에 띄우려면 `-p`로 프로젝트 이름을 다르게 준다.

### 껐다 켜기
```sh
docker compose stop      # 컨테이너를 멈춤 (삭제하지 않음)
docker compose start     # 멈춘 컨테이너를 다시 시작
docker compose restart   # 재시작
```

- `stop`은 컨테이너가 남아 있고, `down`은 컨테이너를 없앤다.
- `compose.yaml`을 고쳤다면 `restart`로는 반영되지 않는다. `docker compose up -d`를 다시 실행한다.

### 상태 확인
```sh
docker compose ps        # 이 프로젝트의 컨테이너 목록
docker compose ps -a     # 멈춘 컨테이너까지
docker compose ls        # 실행 중인 compose 프로젝트 목록
docker ps                # 이 컴퓨터에서 실행 중인 모든 컨테이너
docker compose logs -f 서비스이름   # 로그 계속 보기
```

## compose.yaml의 구성
- `services` 아래에 실행할 컨테이너를 하나씩 적는다.
- `docker compose up`을 하면 대략 이렇게 진행된다.
  1. 네트워크와 볼륨이 없으면 만든다.
  2. 이미지가 없으면 내려받는다.
  3. 서비스마다 컨테이너를 만든다.
  4. `depends_on`에 적은 순서에 맞춰 실행한다.

```yaml
name: myapp                  # 프로젝트 이름

services:
  backend:                   # 서비스 이름
    image: registry.example.com/myapp/backend:latest
    container_name: backend_test   # 컨테이너 이름 (생략 가능)
    restart: unless-stopped
    ports:
      - "8080:8080"
    environment:
      DB_HOST: postgres
      DB_PASSWORD: ${DB_PASSWORD}
    depends_on:
      postgres:
        condition: service_healthy
    networks:
      - app-network

  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      retries: 5
    networks:
      - app-network

volumes:
  postgres_data:

networks:
  app-network:
    driver: bridge
```

### 이름 세 가지: 프로젝트, 서비스, 컨테이너
- 가장 헷갈리는 부분. `services` 아래의 `backend`, `postgres`는 컨테이너 이름이 아니라 **서비스 이름**이다.

| 구분 | 적는 곳 | 안 적으면 |
|---|---|---|
| 프로젝트 이름 | 맨 위의 `name:` | `compose.yaml`이 있는 폴더 이름 |
| 서비스 이름 | `services` 바로 아래 | 생략할 수 없음 |
| 컨테이너 이름 | 서비스 안의 `container_name:` | `프로젝트이름-서비스이름-번호` |

- 위 예시를 실행하면 컨테이너 이름은 이렇게 된다.
  - `backend_test` (`container_name`을 적었기 때문)
  - `myapp-postgres-1`
- `name:`과 `container_name:`은 다르다.
  - `name:`은 파일 맨 위에 적는 프로젝트 전체의 이름이다.
  - 컨테이너 하나의 이름을 정할 때는 서비스 안에 `container_name:`을 쓴다. 서비스 안에 `name:`을 쓰면 오류가 난다.
- 볼륨과 네트워크에도 프로젝트 이름이 붙는다. 예: `myapp_postgres_data`, `myapp_app-network`
- `container_name`은 꼭 필요할 때만 쓴다. 이름은 컴퓨터에서 하나만 쓸 수 있어서, 같은 서비스를 여러 개로 늘릴 수 없다.

#### 명령어에서는 어떤 이름을 쓰나
```sh
docker compose logs backend     # docker compose 명령할때는 서비스 이름
docker logs backend_test        # docker 명령할때는 컨테이너 이름
```

#### 컨테이너 이름으로 접속하면 안 되나?
- 오류는 아니다. 같은 네트워크 안에서는 `backend_test` 같은 컨테이너 이름으로도 접속된다.
- 그래도 서비스 이름을 쓰는 편이 좋다. 컨테이너 이름은 프로젝트 이름이나 `container_name` 설정에 따라 바뀌지만, 서비스 이름은 yaml에 적은 그대로다.

#### 컨테이너 이름은 어디에 쓰나?
- 표시용만은 아니다. `docker logs`, `docker exec`처럼 `docker` 명령에서 컨테이너를 지정할 때 쓴다.
- `container_name`으로 고정하면 이름이 짧고 항상 같아서, 직접 입력하거나 스크립트에 적기 편하다.
- 대신 같은 이름의 컨테이너는 두 개를 만들 수 없어서 필요할 때만 쓴다.

### image
- 컨테이너를 만들 때 쓰는 원본. 직접 빌드(`build:`)하는 경우가 아니면 꼭 적어야 한다.
- 레지스트리(이미지 저장소)에 실제로 올라가 있는 이미지를 적는다.
  - `nginx:latest`처럼 주소가 없으면 Docker Hub에서 받는다.
  - `registry.example.com/...`처럼 주소를 적으면 그 저장소에서 받는다. 비공개 저장소는 `docker login`이 필요하다.
- `:` 뒤는 태그(버전). `latest`는 내용이 바뀔 수 있어서 운영에서는 버전을 고정하는 편이 안전하다.

### volumes
- 컨테이너는 일회성이라 삭제하면 안에서 만든 데이터도 사라진다.
- volume은 데이터를 컨테이너 바깥에 저장해서 유지하는 저장소다.
- `:`의 **왼쪽은 바깥, 오른쪽은 컨테이너 안의 경로**다.

| 예시 | 왼쪽의 의미 |
|---|---|
| `postgres_data:/var/lib/postgresql/data` | docker가 관리하는 볼륨 이름 |
| `./certs:/etc/ssl/certs/app:ro` | 내 컴퓨터의 폴더 (bind mount) |

- 끝의 `:ro`는 읽기 전용(read only). 안 적으면 `rw`(읽기와 쓰기)다. 쓰기 전용 옵션은 없다.

### networks
- 서로 다른 네트워크에 있는 컨테이너끼리는 통신할 수 없다.
- 같은 네트워크에 넣으면 랜선으로 연결한 것처럼 통신할 수 있다.
- 이때 **서비스 이름을 주소처럼** 쓴다. 위에서 backend는 `postgres`라는 이름으로 DB에 접속한다.
- `networks`를 적지 않아도 compose가 기본 네트워크를 하나 만들어 모두 연결한다. 직접 적으면 연결 범위를 나눌 수 있다.

### depends_on
- 컨테이너를 켜는 순서를 정한다.
- 이름만 적으면 상대 컨테이너가 **시작된 뒤** 켜진다. 준비가 끝날 때까지 기다리지는 않는다.
- 준비될 때까지 기다리려면 `condition: service_healthy`를 쓰고, 상대에 `healthcheck`가 있어야 한다.

### healthcheck
- 컨테이너가 켜져 있는 것과 서비스가 준비된 것은 다르다. 그래서 정상인지 주기적으로 확인한다.
  - `test`: 확인할 명령
  - `interval`: 확인 간격
  - `timeout`: 응답을 기다리는 시간
  - `retries`: 연속으로 몇 번 실패하면 `unhealthy`로 볼지
- `unhealthy`가 되어도 `restart`가 자동으로 재시작해주지는 않는다.

### environment
- 컨테이너 안에 넣어줄 환경변수
- 비밀번호는 파일에 직접 쓰지 않고 `${DB_PASSWORD}`처럼 적고, 같은 폴더의 `.env` 파일에 값을 둔다.
  - `.env`는 git에 올리지 않는다.

### ports
- `"호스트 포트:컨테이너 포트"`
- `"8080:80"`이면 내 컴퓨터의 8080으로 들어온 요청이 컨테이너의 80으로 간다.

### restart
- 컨테이너가 종료됐을 때 자동으로 다시 실행할지 정한다.

| 값 | 동작 |
|---|---|
| `no` | 다시 실행하지 않음 (기본값) |
| `on-failure` | 오류로 종료됐을 때만 |
| `always` | 항상 |
| `unless-stopped` | 항상. 단, 직접 멈춘 컨테이너는 그대로 둠 |

## 맨 아래의 volumes와 networks
- `services`에서 쓰는 볼륨과 네트워크를 선언하는 곳
- `postgres_data:`처럼 이름만 적으면 기본 설정으로 만든다.
- `driver: bridge`는 한 컴퓨터 안의 컨테이너를 연결하는 기본 네트워크 방식이다.
