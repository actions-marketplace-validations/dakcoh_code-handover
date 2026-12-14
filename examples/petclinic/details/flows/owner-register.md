# 보호자 찾기, 등록과 수정

## 업무 결과

직원이 보호자 이름, 주소, 도시, 전화번호를 입력해 새 보호자를 만들거나 고칩니다. 등록 후에는 보호자 목록으로, 수정 후에는 그 보호자의 상세 화면으로 이동합니다. (`OwnerFormPage.js:47,50`)

보호자 찾기 화면은 서버에서 모든 보호자를 한 번에 받고 화면에서 거릅니다. 보호자가 많아지면 이 화면이 느려집니다. (`OwnersPage.js:12`, `OwnerResource.java:76`)

## 입력과 조건

| 항목 | 화면 검사 | 서버 검사 | 근거 |
|---|---|---|---|
| 이름, 성, 주소, 도시 | 필수 | 비어 있으면 400 | `OwnerFormPage.js:80`, `OwnerRequest.java:6` |
| 전화번호 | 숫자 1~12자리 | 정수 12자리 이하 | `OwnerFormPage.js:96`, `OwnerRequest.java:11` |
| 공백 | 앞뒤 공백 제거 후 전송 | 없음 | `OwnerFormPage.js:35` |

중복 보호자 검사는 없습니다. 같은 이름과 전화번호로 여러 번 등록할 수 있습니다. (`OwnerResource.java:60`)

## 요청과 데이터 흐름

```mermaid
flowchart TD
  a[보호자 입력 화면] -->|브라우저 검사 통과| b{보호자 번호가 있나}
  b -->|없음| c[POST /api/customer/owners]
  b -->|있음| d[PUT /api/customer/owners/id]
  c -->|접두어 제거| e[customers-service 등록]
  d -->|접두어 제거| f[customers-service 수정]
  e -->|201| g[보호자 목록으로 이동]
  f -->|204| h[보호자 상세로 이동]
  f -.->|보호자 없음| i[404 오류 표시]
```

1. 수정 화면이면 먼저 `/api/customer/owners/{ownerId}`로 기존 값을 채웁니다. (`OwnerFormPage.js:23`)
2. 제출하면 같은 저장 요청이 진행 중일 때는 다시 보내지 않습니다. (`OwnerFormPage.js:30`, `useSubmission.js:8`)
3. 등록은 새 `Owner`에 입력값을 옮겨 저장합니다. (`OwnerResource.java:60`, `OwnerEntityMapper.java:12`)
4. 수정은 보호자를 찾아 입력값을 덮어쓰고 저장합니다. 반려동물은 바뀌지 않습니다. (`OwnerResource.java:86,90`)

### 보호자 찾기

입력한 글자가 보호자 객체의 어느 값에라도 들어 있으면 남깁니다. 반려동물 이름이나 종류로도 걸립니다. 대소문자는 구별하지 않습니다. (`OwnersPage.js:15`, `matchesQuery.js:7`)

## 실패와 복구

| 실패 | 사용자가 보는 것 | 근거 |
|---|---|---|
| 서버 검증 실패 | 붉은 알림에 서버 메시지와 필드별 오류 | `errors.js:23` |
| 없는 보호자 수정 | 404 오류 알림 | `OwnerResource.java:86` |
| customers-service 중단 | 게이트웨이 대체 응답의 503 | `FallbackController.java:15` |

등록 POST가 503을 받으면 게이트웨이가 한 번 더 보냅니다. 첫 요청이 실제로 저장됐다면 같은 보호자가 두 번 생길 수 있습니다. 실행해서 확인 필요합니다. (`spring-petclinic-api-gateway/…/application.yml:21`)

## 코드 근거

- 화면: `OwnerFormPage.js:44`
- 서버: `OwnerResource.java:57`

## 확인 범위

- 화면 오류 알림에 서버의 어떤 필드가 들어오는지는 Spring의 오류 응답 형식에 달려 있어 실행해서 확인 필요합니다.
- 관련 문서: [customers-service](../customers-service.md) · [처음으로](../../index.md)

## 인용한 파일

본문에 파일명으로 적은 소스의 위치입니다.

- `spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/FallbackController.java`
- `spring-petclinic-api-gateway/src/main/resources/application.yml`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/state/errors.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/utils/matchesQuery.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/utils/useSubmission.js`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerRequest.java`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/mapper/OwnerEntityMapper.java`
