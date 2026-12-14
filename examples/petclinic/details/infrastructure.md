# 인프라와 배포: 설정, 서비스 찾기, 실행과 배포

## 역할

업무 서비스가 뜨고 서로 찾도록 돕는 세 서버와, 로컬·Docker·Kubernetes 실행 방법, 이미지 배포를 다룹니다. config-server가 설정을, discovery-server가 서비스 위치를, admin-server가 상태 화면을 맡습니다. (`ConfigServerApplication.java:25`, `DiscoveryServerApplication.java:26`, `SpringBootAdminApplication.java:24`)

## 담당 기능

| 구성 요소 | 하는 일 | 근거 |
|---|---|---|
| config-server | GitHub 설정 저장소의 `main` 브랜치를 기동 때 받아 제공. 최대 60초마다 다시 받음 | `spring-petclinic-config-server/src/main/resources/application.yml:11` |
| config-server `native` 프로필 | `GIT_REPO` 폴더의 파일을 제공 | `spring-petclinic-config-server/src/main/resources/application.yml:15` |
| discovery-server | Eureka 서버 | `DiscoveryServerApplication.java:26` |
| admin-server | Spring Boot Admin. 서비스는 Kubernetes 프로필에서만 직접 등록 | `spring-petclinic-customers-service/…/application.yml:34` |
| 모니터링 | Prometheus가 게이트웨이와 세 데이터 서비스의 `/actuator/prometheus`를 15초마다 수집 | `docker/prometheus/prometheus.yml:3,15` |

Prometheus 수집 대상에 genai-service는 없습니다. (`docker/prometheus/prometheus.yml:14`)

## 대표 업무 흐름

### 처음 실행

1. `./mvnw clean install`로 빌드합니다. 실행 스크립트는 각 모듈의 `target/*.jar`가 없으면 멈춥니다. (`run_all.sh:66`)
2. `./scripts/run_all.sh`가 Grafana, Prometheus, Zipkin 컨테이너를 띄웁니다. (`run_all.sh:87`)
3. config-server(8888)가 건강해질 때까지 기다리고, 다음으로 discovery-server(8761)를 기다립니다. 각 기다림은 최대 120초이며 넘으면 경고만 남기고 계속합니다. (`run_all.sh:46,55`)
4. 나머지 서비스를 8081~8084, 8080, 9090 포트로 띄웁니다. 로그는 `target/<이름>.log`입니다. (`run_all.sh:95,39`)
5. 화면은 `localhost:8080`, Eureka는 8761, Admin은 9090, Grafana는 3030, Prometheus는 9091입니다. (`docker-compose.yml:116,153,163`)

`run_all.sh`는 시작할 때 `spring-petclinic`가 들어간 프로세스를 모두 강제 종료합니다. 같은 PC에서 다른 PetClinic 프로세스를 돌리고 있으면 함께 꺼집니다. (`run_all.sh:71`)

Docker Compose에서는 `depends_on`의 건강 검사로 순서를 맞춥니다. 컨테이너마다 메모리 512M 제한이 있습니다. (`docker-compose.yml:33,8`)

### 배포

- GitHub 릴리스를 게시하면 이미지 배포 워크플로가 실행됩니다. Git 태그가 `v<Maven 버전>`이 아니면 멈춥니다. (`docker-publish.yml:50`)
- 같은 워크플로는 동시에 하나만 돌고, 진행 중인 실행을 취소하지 않습니다. (`docker-publish.yml:28`)
- amd64와 arm64 이미지를 `springcommunity/<모듈>:<버전>`으로 올리고, 정식 릴리스이거나 수동 실행에서 선택하면 `latest`도 옮깁니다. (`docker-publish.yml:79,83`)
- 이 워크플로는 원본 저장소 `spring-petclinic/spring-petclinic-microservices`에서만 실행됩니다. 포크에서는 자체 배포 방법이 필요합니다. (`docker-publish.yml:33`)

### 되돌리기

이전 버전으로 돌아가려면 이전 버전 태그의 이미지를 지정해 다시 띄웁니다. Helm은 `image.tag`, Compose는 이미지 이름을 바꿉니다. DB 스키마 이전 도구는 없고, 초기 SQL은 `CREATE TABLE IF NOT EXISTS`와 `INSERT IGNORE`라 기존 MySQL 데이터를 바꾸지 않습니다. (`values.yaml:19`, `spring-petclinic-customers-service/src/main/resources/db/mysql/data.sql:1`)

### Kubernetes(Helm)

기본 모드 `kubernetes-native`에서는 config-server와 discovery-server를 띄우지 않습니다. 대신 차트가 만든 ConfigMap을 `/config/`에 붙이고, 서비스 주소를 고정 목록으로 넣습니다. (`values.yaml:9`, `_config.tpl:88`)

| 기본으로 꺼진 기능 | 켤 때 함께 필요한 값 | 빠뜨리면 | 근거 |
|---|---|---|---|
| genai-service | `genai.openaiApiKey` 또는 `genai.existingSecret` | Secret이 만들어지지 않음 | `genai-secret.yaml:1` |
| MySQL | `mysql.password` 등 | 서비스마다 따로 HSQLDB를 쓰므로 파드가 하나로 고정 | `_helpers.tpl:46` |
| Grafana | `prometheus.enabled` | 설치가 거부됨 | `validate.yaml:14` |
| Ingress | `services.apiGateway.enabled` | 설치가 거부됨 | `validate.yaml:11` |

`kubernetes-native` 모드에서 `configRepository`를 주면 설치가 거부됩니다. 이미지 태그가 4.2.0보다 낮아도 거부됩니다. (`validate.yaml:18,23`)

## 변경·장애 시 확인

- config-server에 연결하지 못하면 로컬 실행은 설정 없이 뜹니다(`optional:`). Docker 프로필은 연결이 필수입니다. (`spring-petclinic-api-gateway/…/application.yml:55,61`)
- Eureka 동기화 전에는 게이트웨이가 서비스를 찾지 못해 잠시 503이 납니다. README가 같은 내용을 안내합니다.
- Chaos Monkey는 `--chaos-monkey`로 띄운 뒤 `scripts/chaos/call_chaos.sh`로 공격을 켭니다. 대상은 customers(8081), visits(8082), vets(8083)입니다. (`run_all.sh:81`, `call_chaos.sh:30`)
- CI는 main 브랜치 push와 PR에서 JDK 17로 `mvn package`를 실행합니다. (`maven-build.yml:29`)

## 코드 근거

- 실행 순서: `run_all.sh:91`
- 컨테이너 구성: `docker-compose.yml:1`
- 차트 포트 표: `_helpers.tpl:28`

## 확인 범위

- 외부 설정 저장소 내용은 확인하지 못했습니다. config-server의 안내 페이지(`static/index.html`)가 링크하는 `/application-default.yml`도 그 저장소에서 오는 파일이라 다루지 않았습니다.
- Grafana 대시보드, Zipkin, MySQL StatefulSet 템플릿, 차트 테스트(`charts/petclinic/tests/`)는 읽지 않았습니다.
- 경보(알림) 설정은 찾지 못했습니다. 장애를 사람에게 알리는 구성은 소스에 없습니다.
- [처음으로](../index.md) · [아키텍처](architecture.md)

## 인용한 파일

본문에 파일명으로 적은 소스의 위치입니다.

- `.github/workflows/docker-publish.yml`
- `.github/workflows/maven-build.yml`
- `charts/petclinic/templates/_config.tpl`
- `charts/petclinic/templates/_helpers.tpl`
- `charts/petclinic/templates/genai-secret.yaml`
- `charts/petclinic/templates/validate.yaml`
- `charts/petclinic/values.yaml`
- `scripts/chaos/call_chaos.sh`
- `scripts/run_all.sh`
- `spring-petclinic-admin-server/src/main/java/org/springframework/samples/petclinic/admin/SpringBootAdminApplication.java`
- `spring-petclinic-api-gateway/src/main/resources/application.yml`
- `spring-petclinic-config-server/src/main/java/org/springframework/samples/petclinic/config/ConfigServerApplication.java`
- `spring-petclinic-customers-service/src/main/resources/application.yml`
- `spring-petclinic-discovery-server/src/main/java/org/springframework/samples/petclinic/discovery/DiscoveryServerApplication.java`
