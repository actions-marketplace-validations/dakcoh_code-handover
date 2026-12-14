# 진료 기록 추가

## 업무 결과

직원이 반려동물의 진료 날짜와 내용을 남깁니다. 같은 화면 아래에 그 반려동물의 이전 기록이 나오고, 저장하면 보호자 상세 화면으로 이동해 새 기록을 확인합니다. (`VisitsPage.js:42,86`)

## 입력과 조건

| 항목 | 화면 검사 | 서버 검사 | 근거 |
|---|---|---|---|
| 날짜 | 필수, 오늘이 기본값. 미래 날짜도 허용 | 없으면 저장 시각 | `VisitsPage.js:18`, `Visit.java:42` |
| 내용 | 필수, 8192자까지 | 8192자 초과면 400 | `VisitsPage.js:75`, `Visit.java:44` |
| 반려동물 번호 | 경로 값 | 1 이상. 존재 여부는 확인 안 함 | `VisitResource.java:60` |

## 요청과 데이터 흐름

```mermaid
flowchart TD
  a[진료 기록 화면] -->|GET /api/visit/owners/id/pets/petId/visits| b[visits-service]
  b -->|이전 기록| a
  a -->|POST 같은 주소| c[api-gateway]
  c -->|접두어 제거| d[visits-service]
  d --> e[경로의 petId를 기록에 넣고 저장]
  e -->|201| f[보호자 상세로 이동]
  e -.->|HSQLDB에서 없는 반려동물| g[그대로 저장됨]
```

1. 화면이 열리면 `/api/visit/owners/{ownerId}/pets/{petId}/visits`로 이전 기록을 받습니다. (`VisitsPage.js:21`, `VisitResource.java:69`)
2. 제출하면 같은 주소로 날짜와 내용을 보냅니다. (`VisitsPage.js:35`)
3. visits-service가 경로의 반려동물 번호를 기록에 넣어 저장합니다. 본문의 `petId`는 덮어씁니다. (`VisitResource.java:62,64`)
4. 보호자 상세 화면이 다시 열리며 [보호자 상세 조회](owner-details.md) 흐름으로 새 기록을 보여 줍니다.

## 실패와 복구

| 실패 | 사용자가 보는 것 | 근거 |
|---|---|---|
| 내용이 너무 김 | 400 오류 알림 | `Visit.java:44` |
| visits-service 중단 | 게이트웨이 대체 응답의 503. POST는 한 번 재시도 | `spring-petclinic-api-gateway/…/application.yml:21` |
| 없는 반려동물 번호 | HSQLDB에서는 저장 성공, MySQL에서는 외래 키 오류 | `spring-petclinic-visits-service/src/main/resources/db/mysql/schema.sql:10` |

진료 기록 수정·삭제 API는 없습니다. 잘못 넣은 기록은 DB에서 직접 고쳐야 합니다. (`VisitResource.java:46`)

## 코드 근거

- 화면: `VisitsPage.js:27`
- 서버: `VisitResource.java:58`

## 확인 범위

- 이전 기록 목록의 날짜는 서버가 준 `yyyy-MM-dd` 문자열을 그대로 보여 줍니다. 시간대 변환은 실행해서 확인 필요합니다. (`Visit.java:41`)
- 관련 문서: [visits-service](../visits-service.md) · [처음으로](../../index.md)

## 인용한 파일

본문에 파일명으로 적은 소스의 위치입니다.

- `spring-petclinic-api-gateway/src/main/resources/application.yml`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js`
- `spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/model/Visit.java`
- `spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java`
