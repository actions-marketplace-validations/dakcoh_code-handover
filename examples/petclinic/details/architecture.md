# 아키텍처: 실행 단위와 데이터 흐름

## 시스템 경계

사용자는 api-gateway가 내려주는 화면만 씁니다. 게이트웨이 밖으로 나가는 호출은 genai-service가 부르는 OpenAI API 하나입니다. 설정은 config-server가 GitHub의 설정 저장소에서 읽어 옵니다. (`spring-petclinic-genai-service/…/application.yml:17`, `spring-petclinic-config-server/src/main/resources/application.yml:7`)

인증 경계는 없습니다. 게이트웨이와 각 서비스 모두 요청을 그대로 받습니다.

## 실행 구성

| 실행 단위 | 맡는 일 | 포트 | 근거 |
|---|---|---|---|
| api-gateway | Vue 화면 제공, `/api/**` 라우팅, 보호자 상세 합치기 | 8080 | `ApiGatewayApplication.java:58`, `_helpers.tpl:34` |
| customers-service | 보호자·반려동물·반려동물 종류 저장 | 8081 | `OwnerResource.java:39`, `_helpers.tpl:30` |
| visits-service | 진료 기록 저장과 조회 | 8082 | `VisitResource.java:56`, `_helpers.tpl:31` |
| vets-service | 수의사와 전문 분야 조회 | 8083 | `VetResource.java:34`, `_helpers.tpl:32` |
| genai-service | 채팅, 도구 호출로 보호자 조회·등록 | 8084 | `PetclinicChatClient.java:57`, `_helpers.tpl:33` |
| config-server | 설정 제공 | 8888 | `spring-petclinic-config-server/src/main/resources/application.yml:1` |
| discovery-server | Eureka 서비스 목록 | 8761 | `DiscoveryServerApplication.java:26`, `_helpers.tpl:29` |
| admin-server | Spring Boot Admin 화면 | 9090 | `SpringBootAdminApplication.java:24`, `_helpers.tpl:35` |

포트는 Helm 차트와 실행 스크립트에 적힌 값입니다. 로컬·Docker에서 서비스 포트를 정하는 곳은 외부 설정 저장소이며 이 저장소에서는 확인하지 못했습니다. (`_helpers.tpl:30`, `run_all.sh:95`)

### 코드 계층

| 계층 | 폴더 | 맡는 일 | 고칠 때 |
|---|---|---|---|
| 웹 | `*/web/` | HTTP 매핑, 요청 검증, 응답 상태 | 경로나 입력 규칙을 바꿀 때 |
| 모델 | `*/model/` | JPA 엔티티와 Spring Data 저장소 | 컬럼, 정렬, 쿼리를 바꿀 때 |
| 설정 | `*/config/`, `*/system/` | 메트릭 공통 태그, 캐시 | 운영 설정을 바꿀 때 |
| 게이트웨이 경계 | `api/boundary/web/` | 화면 전용 합성 API와 대체 응답 | 상세 화면 데이터를 바꿀 때 |
| 게이트웨이 호출 | `api/application/` | 다른 서비스를 부르는 WebClient | 하위 서비스 주소가 바뀔 때 |

서비스 계층은 따로 없습니다. 웹 클래스가 저장소를 바로 부릅니다. (`OwnerResource.java:61`)

## 요청과 데이터 흐름

```mermaid
flowchart LR
  b[브라우저] -->|GET 화면 경로| gw[api-gateway]
  gw -->|index.html| b
  b -->|/api/customer/**| gw
  gw -->|접두어 2단계 제거 후 전달| cust[customers-service]
  b -->|/api/gateway/owners/id| gw
  gw -->|보호자 조회| cust
  gw -->|반려동물 id 목록으로 방문 조회| visits[visits-service]
  gw -->|/api/vet/**| vets[vets-service]
  gw -->|/api/genai/**| genai[genai-service]
```

1. 브라우저가 화면 경로를 HTML로 요청하면 게이트웨이가 `index.html`을 돌려줍니다. `/api`, `/actuator`, `/webjars`, `/fallback`은 제외합니다. (`ApiGatewayApplication.java:65`)
2. `/api/vet`, `/api/visit`, `/api/customer`, `/api/genai`로 시작하는 요청은 앞의 두 단계를 떼고 같은 이름의 서비스로 갑니다. 예를 들어 `/api/customer/owners`는 customers-service의 `/owners`가 됩니다. (`spring-petclinic-api-gateway/…/application.yml:28`)
3. 서비스 주소는 `lb://<서비스 이름>`으로 찾습니다. Eureka가 있으면 Eureka에서, Kubernetes 기본 모드에서는 차트가 넣은 고정 주소 목록에서 찾습니다. (`spring-petclinic-api-gateway/…/application.yml:24`, `_config.tpl:130`)

## 저장소와 실행 환경

각 데이터 서비스는 자기 테이블만 만듭니다. 기본은 서비스마다 따로 뜨는 메모리 HSQLDB입니다. `mysql` 프로필에서는 세 서비스가 같은 `petclinic` 데이터베이스를 씁니다. (`spring-petclinic-customers-service/src/main/resources/db/mysql/schema.sql:1`, `spring-petclinic-visits-service/src/main/resources/db/mysql/schema.sql:1`)

### 주요 테이블 관계

| 관계 | 잇는 방법 | 함께 삭제 | 근거 |
|---|---|---|---|
| 보호자 → 반려동물 | `pets.owner_id` 외래 키 | JPA `cascade = ALL`이지만 삭제 API가 없음 | `Owner.java:66` |
| 반려동물 → 종류 | `pets.type_id` 외래 키 | 없음 | `spring-petclinic-customers-service/src/main/resources/db/hsqldb/schema.sql:29` |
| 반려동물 → 진료 기록 | `visits.pet_id` 값. MySQL에서만 `pets(id)` 외래 키 | 없음 | `spring-petclinic-visits-service/src/main/resources/db/mysql/schema.sql:10` |
| 수의사 ↔ 전문 분야 | `vet_specialties` 연결 테이블, 외래 키 | 없음 | `model/Vet.java:53` |

진료 기록과 반려동물은 다른 서비스에 있습니다. HSQLDB에서는 없는 반려동물 번호로도 진료 기록이 저장됩니다. MySQL에서는 외래 키 때문에 같은 요청이 실패합니다. (`spring-petclinic-visits-service/src/main/resources/db/hsqldb/schema.sql:5`)

### 환경별 차이

| 환경 | 설정 출처 | 서비스 찾기 | 근거 |
|---|---|---|---|
| 로컬 | `CONFIG_SERVER_URL` 또는 localhost:8888, 없으면 무시 | Eureka | `spring-petclinic-customers-service/…/application.yml:13` |
| Docker(`docker` 프로필) | `config-server:8888` 필수 | Eureka | `spring-petclinic-customers-service/…/application.yml:21` |
| Kubernetes 기본 모드 | `/config/` 아래 ConfigMap 파일 | 차트의 고정 주소 | `spring-petclinic-customers-service/…/application.yml:27` |

## 변경·장애 영향

- customers-service가 멈추면 보호자 목록, 상세, 등록, 반려동물 화면이 모두 실패합니다. 게이트웨이의 기본 회로 차단기가 503과 안내 문장을 돌려줍니다. (`spring-petclinic-api-gateway/…/application.yml:16`, `FallbackController.java:15`)
- visits-service가 멈추면 보호자 상세는 진료 기록 없이 열립니다. 사용자는 기록이 비었는지 장애인지 구별할 수 없습니다. 자세한 내용은 [보호자 상세 조회](flows/owner-details.md)에 있습니다.
- genai-service는 Helm 기본값에서 꺼져 있습니다. 꺼져 있어도 채팅 창은 화면에 남고 503이 납니다. (`values.yaml:87`)
- 경로를 추가할 때는 게이트웨이 라우트, 화면의 요청 주소, Helm 차트의 호출 대상 목록을 함께 고칩니다. (`_config.tpl:90`)

## 코드 근거

- 라우팅: `spring-petclinic-api-gateway/…/application.yml:22`
- 화면 경로 처리: `ApiGatewayApplication.java:60`
- 환경별 설정 출처: `spring-petclinic-vets-service/…/application.yml:17`

## 확인 범위

- 외부 설정 저장소의 포트, 데이터소스, 트레이싱 값은 확인하지 못했습니다.
- Eureka 등록 시점과 게이트웨이 동기화 지연은 실행해서 확인 필요합니다.
- [처음으로](../index.md)

## 인용한 파일

본문에 파일명으로 적은 소스의 위치입니다.

- `charts/petclinic/templates/_config.tpl`
- `charts/petclinic/templates/_helpers.tpl`
- `charts/petclinic/values.yaml`
- `scripts/run_all.sh`
- `spring-petclinic-admin-server/src/main/java/org/springframework/samples/petclinic/admin/SpringBootAdminApplication.java`
- `spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java`
- `spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/FallbackController.java`
- `spring-petclinic-api-gateway/src/main/resources/application.yml`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/Owner.java`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java`
- `spring-petclinic-customers-service/src/main/resources/application.yml`
- `spring-petclinic-discovery-server/src/main/java/org/springframework/samples/petclinic/discovery/DiscoveryServerApplication.java`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java`
- `spring-petclinic-genai-service/src/main/resources/application.yml`
- `spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/Vet.java`
- `spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java`
- `spring-petclinic-vets-service/src/main/resources/application.yml`
- `spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java`
