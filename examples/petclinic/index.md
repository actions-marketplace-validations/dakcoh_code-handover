# Spring PetClinic 마이크로서비스 인수인계

## 프로젝트 개요

동물병원 직원이 보호자(owner), 반려동물(pet), 진료 기록(visit), 수의사(vet)를 조회하고 등록하는 웹 서비스입니다. 화면은 API 게이트웨이가 함께 내려주는 Vue 단일 페이지 앱이고, 업무 데이터는 고객·진료·수의사 서비스가 각자 저장합니다. (`router.js:14`, `ApiGatewayApplication.java:70`)

화면 오른쪽 아래의 채팅 창은 OpenAI 모델을 부르는 GenAI 서비스로 이어집니다. 채팅으로 보호자 목록을 묻거나 보호자·반려동물을 등록할 수 있습니다. (`ChatBox.js:47`, `PetclinicTools.java:38`)

로그인이나 권한 검사는 없습니다. 화면을 열 수 있는 사람은 누구나 모든 보호자 정보를 보고 고칠 수 있습니다. 스프링 시큐리티 의존성이나 설정은 어느 모듈에도 없고, 게이트웨이의 공통 필터도 회로 차단과 재시도뿐입니다. (`spring-petclinic-api-gateway/…/application.yml:12`)

## 주요 업무와 사용자 결과

| 업무 | 사용자가 얻는 결과 | 담당 구성 요소 | 처음 열 문서 |
|---|---|---|---|
| 보호자 찾기 | 전체 보호자 목록을 받아 입력한 글자로 화면에서 거릅니다 | api-gateway 화면, customers-service | [보호자 등록과 수정](details/flows/owner-register.md) |
| 보호자 상세 | 보호자 정보, 반려동물, 반려동물별 진료 기록을 한 화면에서 봅니다 | api-gateway, customers-service, visits-service | [보호자 상세 조회](details/flows/owner-details.md) |
| 보호자 등록·수정 | 이름, 주소, 전화번호를 저장합니다 | customers-service | [보호자 등록과 수정](details/flows/owner-register.md) |
| 반려동물 등록·수정 | 이름, 생일, 종류를 저장합니다 | customers-service | [반려동물 등록과 수정](details/flows/pet-register.md) |
| 진료 기록 추가 | 날짜와 내용을 남기고 이전 기록을 봅니다 | visits-service | [진료 기록 추가](details/flows/visit-add.md) |
| 수의사 목록 | 수의사와 전문 분야를 봅니다 | vets-service | [수의사 목록 조회](details/flows/vets-list.md) |
| AI 채팅 | 자연어로 조회하고 보호자·반려동물을 등록합니다 | genai-service | [AI 채팅](details/flows/chat.md) |

## 전체 구성

브라우저는 api-gateway 한 곳만 부릅니다. 게이트웨이는 `/api/<서비스>/**` 경로를 서비스 이름으로 찾아 전달하고, 보호자 상세 화면만 두 서비스의 응답을 직접 합칩니다. 서비스 위치는 Eureka(discovery-server)가, 설정은 config-server가 알려 줍니다. Kubernetes 기본 모드에서는 이 둘 대신 Kubernetes Service와 ConfigMap을 씁니다. (`spring-petclinic-api-gateway/…/application.yml:23`, `ApiGatewayController.java:54`)

```mermaid
flowchart LR
  user[직원 브라우저] -->|화면과 /api 요청| gw[api-gateway]
  gw -->|/api/customer| cust[customers-service]
  gw -->|/api/visit 와 상세 화면의 방문 조회| visits[visits-service]
  gw -->|/api/vet| vets[vets-service]
  gw -->|/api/genai| genai[genai-service]
  genai -->|보호자 조회와 등록| cust
  genai -->|대화와 도구 호출| openai[OpenAI API]
  cust -->|저장| db1[(HSQLDB 또는 MySQL)]
  visits -->|저장| db2[(HSQLDB 또는 MySQL)]
  vets -->|조회| db3[(HSQLDB 또는 MySQL)]
  gw -.->|위치 조회| eureka[discovery-server]
  cfg[config-server] -.->|설정 제공| gw
```

genai-service의 수의사 답변은 수의사 서비스를 매번 부르지 않습니다. 기동할 때 저장소에 포함된 `vectorstore.json`을 읽어 씁니다. 자세한 내용은 [AI 채팅](details/flows/chat.md)에 있습니다.

## 기술 구성과 버전

| 구성 요소 | 기술과 용도 | 버전·기준 | 코드 근거 |
|---|---|---|---|
| 모든 서버 모듈 | Java, Spring Boot | Java 17(`java.version`), Spring Boot 4.2.0(부모 POM) | `pom.xml:9,30` |
| 모든 서버 모듈 | Spring Cloud(Gateway, Config, Eureka, Resilience4j) | BOM 2026.0.0 · 개별 아티팩트 버전은 BOM 관리 | `pom.xml:32` |
| 모니터링 | Spring Boot Admin | 4.1.5 | `pom.xml:33` |
| customers·visits·vets | Spring Data JPA, HSQLDB(기본), MySQL 커넥터 | Boot BOM 관리 · 정확한 버전 미확인 | `spring-petclinic-customers-service/pom.xml:31` |
| genai-service | Spring AI OpenAI 스타터, 메모리 벡터 저장소 | Spring AI BOM 2.1.0, 모델 gpt-4o-mini | `spring-petclinic-genai-service/pom.xml:20`, `spring-petclinic-genai-service/…/application.yml:23` |
| 화면 | Vue 3, Vue Router, Bootstrap, marked, DOMPurify를 WebJar로 받아 빌드 없이 실행 | Vue 3.5.17, 나머지는 속성 값 | `spring-petclinic-api-gateway/pom.xml:132`, `spring-petclinic-api-gateway/…/index.html:24` |
| 빌드 | Maven Wrapper | Maven 3.9.8 | `maven-wrapper.properties:17` |
| CI | GitHub Actions에서 JDK 17로 `mvn package` | 17(adopt) | `maven-build.yml:18` |
| 이미지 | Dockerfile 빌드·실행 단계 모두 eclipse-temurin:17 | 17 | `docker/Dockerfile:1,8` |
| 배포 | Docker Compose, Helm 차트 | 이미지 태그 기본 `latest` | `values.yaml:19` |

## 구성 요소별 읽기 순서

1. [아키텍처](details/architecture.md): 실행 단위, 포트, 설정이 오는 곳, 테이블 관계.
2. [api-gateway와 화면](details/api-gateway.md): 라우팅, 회로 차단, Vue 화면과 오류 표시.
3. [customers-service](details/customers-service.md): 보호자와 반려동물.
4. [visits-service](details/visits-service.md): 진료 기록.
5. [vets-service](details/vets-service.md): 수의사와 캐시.
6. [genai-service](details/genai-service.md): 채팅과 도구 호출.
7. [인프라와 배포](details/infrastructure.md): config-server, discovery-server, admin-server, Compose, Helm, CI.

업무 흐름 문서는 [보호자 상세 조회](details/flows/owner-details.md), [보호자 등록과 수정](details/flows/owner-register.md), [반려동물 등록과 수정](details/flows/pet-register.md), [진료 기록 추가](details/flows/visit-add.md), [수의사 목록 조회](details/flows/vets-list.md), [AI 채팅](details/flows/chat.md)입니다.

## 첫 확인 항목

- 로컬과 Docker에서 각 서비스의 포트, DB 연결, 트레이싱 주소는 외부 설정 저장소(spring-petclinic-microservices-config)에서 옵니다. 이 저장소에는 없으므로 먼저 받아 두어야 합니다. (`spring-petclinic-config-server/src/main/resources/application.yml:7`)
- 기본 DB는 메모리 HSQLDB입니다. 서비스를 다시 띄우면 입력한 보호자와 진료 기록이 사라집니다. MySQL은 `mysql` 프로필로 켭니다. (`_config.tpl:23,55`)
- 채팅은 `OPENAI_API_KEY`가 없으면 `demo` 키로 동작합니다. 실패해도 HTTP 200과 안내 문장을 돌려주므로 로그의 "Error processing chat message"를 봐야 합니다. (`spring-petclinic-genai-service/…/application.yml:17`, `PetclinicChatClient.java:69`)
- 수의사 캐시의 `vets.cache.ttl`, `heap-size` 값은 코드가 읽지 않습니다. 수의사 데이터를 바꿔도 서비스를 다시 띄우기 전에는 이전 목록이 보일 수 있습니다. [vets-service](details/vets-service.md)를 보세요.

## 확인 범위

- 분석 시점의 로컬 파일 기준 · Git 미확인. 작성일 2026-12-14.
- 범위: 저장소 전체 8개 Maven 모듈, Vue 화면, Docker Compose, Helm 차트의 설정 생성 부분, GitHub Actions.
- 결과 위치: `docs/petclinic_code-handover/petclinic_20261214203603/`.
- 외부 설정 저장소, OpenAI 응답, Spring AI의 기본 대화 메모리 구현은 소스에 없어 확인하지 못했습니다.
- Helm 차트는 설정 생성(`_config.tpl`, `_helpers.tpl`, `validate.yaml`)만 읽었습니다. Grafana·Prometheus·MySQL·Zipkin 템플릿과 차트 테스트는 훑지 않았습니다.
- `.github/workflows/check-pr-template.yml`은 업스트림 저장소의 PR 분류 자동화라서 서비스 동작과 무관해 다루지 않았습니다.

## 인용한 파일

본문에 파일명으로 적은 소스의 위치입니다.

- `.github/workflows/maven-build.yml`
- `.mvn/wrapper/maven-wrapper.properties`
- `charts/petclinic/templates/_config.tpl`
- `charts/petclinic/values.yaml`
- `spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java`
- `spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java`
- `spring-petclinic-api-gateway/src/main/resources/application.yml`
- `spring-petclinic-api-gateway/src/main/resources/static/index.html`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java`
- `spring-petclinic-genai-service/src/main/resources/application.yml`
