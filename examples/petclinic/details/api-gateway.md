# api-gateway: 화면 제공과 요청 전달

## 역할

직원이 여는 유일한 입구입니다. Vue 화면 파일을 내려주고, 화면이 보내는 `/api/**` 요청을 각 서비스로 전달합니다. 보호자 상세 화면에 필요한 데이터만 게이트웨이가 직접 두 서비스를 불러 합칩니다. (`ApiGatewayApplication.java:70`, `ApiGatewayController.java:54`)

## 담당 기능

### 서버

| 기능 | 동작 | 근거 |
|---|---|---|
| 화면 경로 | HTML을 원하는 GET 요청에 `index.html`을 돌려줍니다 | `ApiGatewayApplication.java:60` |
| 서비스 전달 | `/api/vet`, `/api/visit`, `/api/customer`, `/api/genai` 접두어를 떼고 전달합니다 | `spring-petclinic-api-gateway/…/application.yml:26` |
| 기본 회로 차단 | 모든 라우트가 실패하면 `/fallback`으로 보냅니다 | `spring-petclinic-api-gateway/…/application.yml:16` |
| POST 재시도 | 503을 받은 POST만 한 번 더 보냅니다 | `spring-petclinic-api-gateway/…/application.yml:19` |
| 대체 응답 | 503과 "The requested service is currently unavailable" 문장 | `FallbackController.java:15` |
| 보호자 상세 합성 | `/api/gateway/owners/{ownerId}` | `ApiGatewayController.java:54` |
| 회로 차단 시간 제한 | 기본 10초 | `ApiGatewayApplication.java:81` |

POST 재시도는 등록 요청이 두 번 저장될 수 있다는 뜻입니다. 첫 요청이 저장된 뒤 503이 돌아오면 같은 보호자나 진료 기록이 하나 더 생길 수 있습니다. 실제로 그런 상황이 생기는지는 실행해서 확인 필요합니다.

### 화면

| 화면 경로 | 화면 | 부르는 API | 근거 |
|---|---|---|---|
| `/` | 환영 화면 | 없음 | `router.js:15` |
| `/owners` | 보호자 찾기 | `GET /api/customer/owners` | `OwnersPage.js:12` |
| `/owners/new`, `/owners/:id/edit` | 보호자 등록·수정 | `POST`·`PUT /api/customer/owners` | `OwnerFormPage.js:46` |
| `/owners/details/:id` | 보호자 상세 | `GET /api/gateway/owners/:id` | `OwnerDetailsPage.js:13` |
| `/owners/:id/new-pet`, `/owners/:id/pets/:petId` | 반려동물 등록·수정 | `/api/customer/...pets` | `PetFormPage.js:54` |
| `/owners/:id/pets/:petId/visits` | 진료 기록 | `/api/visit/...visits` | `VisitsPage.js:21` |
| `/vets` | 수의사 목록 | `GET /api/vet/vets` | `VetsPage.js:10` |
| 모든 화면 | 채팅 창 | `POST /api/genai/chatclient` | `ChatBox.js:47` |

알 수 없는 화면 경로는 환영 화면으로 돌아갑니다. (`router.js:45`)

보호자 찾기의 입력 칸 이름은 "Last name"이지만 실제로는 이름, 주소, 도시, 전화번호, 반려동물 이름과 종류까지 모든 값에서 찾습니다. 서버 검색이 아니라 전체 목록을 받은 뒤 화면에서 거릅니다. (`OwnersPage.js:19`, `matchesQuery.js:15`)

## 대표 업무 흐름

보호자 상세 조회가 게이트웨이의 고유 로직입니다. [보호자 상세 조회](flows/owner-details.md)에 단계별로 있습니다.

화면 요청은 모두 공통 `request` 함수를 지납니다. 15초 안에 응답이 없으면 요청을 끊고 시간 초과로 표시합니다. 응답이 2xx가 아니면 상태 코드를 담은 오류로 바뀝니다. (`client.js:1,81`)

## 변경·장애 시 확인

| 증상 | 확인할 곳 |
|---|---|
| 화면에 "temporarily unavailable" | 하위 서비스가 503 또는 대체 응답을 돌려줌. Eureka 등록과 서비스 로그 확인 (`LoadingState.js:23`) |
| 화면에 "took too long to load" | 15초 시간 초과. 게이트웨이 회로 차단 10초보다 길게 기다린 경우 (`LoadingState.js:20`) |
| 새 화면 경로가 404 | 화면 경로가 `/api`, `/actuator`, `/webjars`로 시작하면 `index.html`을 받지 못함 (`ApiGatewayApplication.java:65`) |
| 새 서비스 경로가 안 됨 | `routes`에 추가했는지, Helm 기본 모드라면 차트의 호출 대상 목록에도 넣었는지 (`_config.tpl:90`) |

`messages/messages*.properties`는 Vue 화면이 쓰지 않습니다. 화면의 문구는 각 화면 파일에 영어로 들어 있습니다. (`_config.tpl:116`)

## 코드 근거

- 라우트와 필터: `spring-petclinic-api-gateway/…/application.yml:12`
- 화면 경로 표: `router.js:14`
- 오류 표시: `errors.js:23`

## 확인 범위

- CSS, 폰트, 이미지 같은 정적 자원은 읽지 않았습니다.
- 게이트웨이의 테스트 코드(`GatewayRetryAndCircuitBreakerTest.java` 등)는 읽지 않았습니다.
- [처음으로](../index.md) · [아키텍처](architecture.md)

## 인용한 파일

본문에 파일명으로 적은 소스의 위치입니다.

- `charts/petclinic/templates/_config.tpl`
- `spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java`
- `spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java`
- `spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/FallbackController.java`
- `spring-petclinic-api-gateway/src/main/resources/application.yml`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/components/LoadingState.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VetsPage.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/state/errors.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/utils/matchesQuery.js`
