# 보호자 상세 조회

## 업무 결과

직원이 보호자 이름을 누르면 보호자 정보, 반려동물 목록, 반려동물마다의 진료 기록이 한 화면에 나옵니다. 게이트웨이가 customers-service와 visits-service를 차례로 불러 한 응답으로 합칩니다. (`OwnerDetailsPage.js:13`, `ApiGatewayController.java:56`)

진료 기록 서비스가 실패하면 기록이 빈 채로 화면이 열립니다. 사용자는 기록이 없는 것과 장애를 구별할 수 없습니다. (`ApiGatewayController.java:61`)

## 입력과 조건

| 입력 | 조건 | 근거 |
|---|---|---|
| 화면 경로 `/owners/details/:ownerId` | 보호자 찾기 목록의 이름 링크 | `OwnersPage.js:55` |
| `ownerId` | 정수. 숫자가 아니면 게이트웨이가 요청을 거절 | `ApiGatewayController.java:55` |
| 진료 기록 연결 | 반려동물 번호가 같은 기록만 붙임 | `ApiGatewayController.java:73` |

## 요청과 데이터 흐름

```mermaid
flowchart TD
  a[보호자 상세 화면] -->|GET /api/gateway/owners/id| b[api-gateway]
  b -->|GET /owners/id| c[customers-service]
  c -->|보호자와 반려동물| b
  b -->|GET /pets/visits?petId=...| d[visits-service]
  d -->|items| e[반려동물별로 기록 붙이기]
  d -.->|실패 또는 10초 초과| f[빈 기록으로 대체]
  f --> e
  e -->|합친 보호자| a
  c -.->|실패| g[화면에 로드 실패 표시]
```

1. 화면이 열리면 `/api/gateway/owners/{ownerId}`를 부릅니다. 이 경로는 게이트웨이가 직접 처리하며 라우트 설정을 거치지 않습니다. (`OwnerDetailsPage.js:13`, `ApiGatewayController.java:37`)
2. 게이트웨이가 `http://customers-service/owners/{ownerId}`에서 보호자와 반려동물을 받습니다. (`CustomersServiceClient.java:37`)
3. 반려동물 번호를 쉼표로 이어 `http://visits-service/pets/visits?petId=...`를 부릅니다. (`VisitsServiceClient.java:45`, `ApiGatewayController.java:58`)
4. visits-service는 번호 목록에 해당하는 기록을 모두 돌려줍니다. (`VisitResource.java:74`)
5. 게이트웨이가 기록의 `petId`를 반려동물 번호와 맞춰 각 반려동물의 `visits`에 넣습니다. (`ApiGatewayController.java:70`)
6. 화면은 반려동물마다 이름, 생일, 종류, 진료 날짜와 내용을 보여 주고 수정·진료 추가 링크를 둡니다. (`OwnerDetailsPage.js:56`)

## 실패와 복구

| 실패 | 사용자가 보는 것 | 근거 |
|---|---|---|
| visits-service 오류나 10초 초과 | 보호자는 보이고 진료 기록만 비어 있음. 로그나 오류 표시 없음 | `ApiGatewayController.java:61`, `ApiGatewayApplication.java:81` |
| customers-service 오류 | "Owner details could not be loaded." 등 로드 실패 문구 | `OwnerDetailsPage.js:27` |
| 응답이 객체가 아님 | "Owner not found." | `OwnerDetailsPage.js:13` |
| 15초 안에 응답 없음 | "took too long to load" | `client.js:38` |

customers-service 호출에는 회로 차단기가 없습니다. 이 서비스가 느리면 화면의 15초 제한까지 기다립니다. (`ApiGatewayController.java:56`)

## 코드 근거

- 합성 API: `ApiGatewayController.java:54`
- 방문 조회: `VisitsServiceClient.java:42`

## 확인 범위

- 보호자가 반려동물이 없을 때 visits-service에 빈 `petId`로 요청이 가는지는 실행해서 확인 필요합니다.
- 관련 문서: [api-gateway](../api-gateway.md) · [visits-service](../visits-service.md) · [처음으로](../../index.md)

## 인용한 파일

본문에 파일명으로 적은 소스의 위치입니다.

- `spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java`
- `spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application/CustomersServiceClient.java`
- `spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application/VisitsServiceClient.java`
- `spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js`
- `spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java`
