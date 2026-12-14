# 반려동물 등록과 수정

## 업무 결과

직원이 보호자 상세 화면에서 반려동물을 추가하거나 고칩니다. 이름, 생일, 종류를 저장하고 보호자 상세 화면으로 돌아갑니다. (`PetFormPage.js:59,60`)

## 입력과 조건

| 항목 | 화면 검사 | 서버 검사 | 근거 |
|---|---|---|---|
| 이름 | 필수 | 1자 이상 | `PetFormPage.js:100`, `web/PetRequest.java:30` |
| 생일 | 필수, 오늘까지 | 오늘 이전이나 오늘, `yyyy-MM-dd` | `PetFormPage.js:106`, `web/PetRequest.java:29` |
| 종류 | 목록에서 선택, 새 반려동물은 첫 종류가 기본 | 없는 번호면 무시 | `PetFormPage.js:38`, `PetResource.java:82` |

종류 목록은 `/api/customer/petTypes`에서 이름순으로 받습니다. 기본 데이터는 cat, dog, lizard, snake, bird, hamster입니다. (`PetFormPage.js:25`, `PetRepository.java:41`)

## 요청과 데이터 흐름

```mermaid
flowchart TD
  a[반려동물 입력 화면] -->|종류 목록과 기존 값 조회| b[customers-service]
  a -->|제출| c{반려동물 번호가 있나}
  c -->|없음| d[POST owners/id/pets]
  c -->|있음| e[PUT owners/*/pets/petId]
  d --> f[보호자 찾기, 없으면 404]
  f --> g[이름, 생일, 종류 설정 후 저장]
  e --> h[반려동물 찾기, 없으면 404]
  h --> g
  g -.->|종류 번호가 없음| i[종류를 바꾸지 않고 저장]
  g --> j[보호자 상세로 이동]
```

1. 수정이면 `/api/customer/owners/{ownerId}/pets/{petId}`에서 값을 채우고, 등록이면 보호자 이름만 불러옵니다. (`PetFormPage.js:28,36`)
2. 등록은 보호자를 찾아 새 반려동물을 붙인 뒤 저장합니다. (`PetResource.java:61,65`)
3. 수정은 반려동물 번호로만 찾습니다. 경로의 보호자 번호는 쓰지 않으므로 반려동물의 보호자는 바뀌지 않습니다. (`PetResource.java:69,73`)
4. 이름과 생일을 넣고, 종류는 번호로 찾았을 때만 바꿉니다. (`PetResource.java:79,83`)

## 실패와 복구

| 실패 | 사용자가 보는 것 | 근거 |
|---|---|---|
| 서버가 400 | "Birth date must be today or earlier." 고정 문구. 실제 원인이 이름이어도 같은 문구 | `PetFormPage.js:64` |
| 보호자나 반려동물 없음 | 404 오류 알림 | `PetResource.java:62,98` |
| 없는 종류 번호로 수정 | 성공으로 보이지만 종류는 이전 값 | `PetResource.java:83` |
| 없는 종류 번호로 등록 | 종류가 비어 `type_id NOT NULL` 제약에 걸림. 응답 코드는 실행해서 확인 필요 | `spring-petclinic-customers-service/src/main/resources/db/hsqldb/schema.sql:25` |

화면은 목록에 있는 종류만 보내므로 위 두 경우는 채팅이나 직접 API 호출에서 생깁니다.

## 코드 근거

- 화면: `PetFormPage.js:43`
- 서버: `PetResource.java:77`

## 확인 범위

- 생일의 시간대 처리(브라우저의 `Date`와 서버의 `java.util.Date`)는 실행해서 확인 필요합니다.
- 관련 문서: [customers-service](../customers-service.md) · [AI 채팅](chat.md) · [처음으로](../../index.md)

## 인용한 파일

본문에 파일명으로 적은 소스의 위치입니다.

- `spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/PetRepository.java`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetRequest.java`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java`
