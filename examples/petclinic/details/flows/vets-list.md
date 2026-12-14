# 수의사 목록 조회

## 업무 결과

직원이 메뉴의 Veterinarians를 누르면 수의사 이름과 전문 분야가 나옵니다. 전문 분야가 없는 수의사는 "none"으로 표시됩니다. (`VetsPage.js:10,37`)

## 입력과 조건

입력값은 없습니다. 모든 수의사를 돌려주며 정렬 조건은 지정하지 않았습니다. 전문 분야는 이름순입니다. (`VetResource.java:47`, `model/Vet.java:67`)

결과는 `vets` 캐시에 저장되어 두 번째 요청부터 DB를 읽지 않습니다. 캐시는 `production` 프로필에서만 켜집니다. (`VetResource.java:45`, `CacheConfig.java:28`)

## 요청과 데이터 흐름

```mermaid
flowchart TD
  a[수의사 화면] -->|GET /api/vet/vets| b[api-gateway]
  b -->|접두어 제거 후 GET /vets| c[vets-service]
  c --> d{캐시에 있나}
  d -->|있음| e[캐시 결과 반환]
  d -->|없음| f[vets와 전문 분야 조회 후 캐시에 저장]
  f --> e
  e --> a
```

1. 화면이 `/api/vet/vets`를 부릅니다. (`VetsPage.js:10`)
2. 게이트웨이가 `/vets`로 바꿔 vets-service에 보냅니다. (`spring-petclinic-api-gateway/…/application.yml:26`)
3. vets-service가 캐시를 확인하고 없으면 모든 수의사를 읽습니다. (`VetResource.java:46`)

## 실패와 복구

| 실패 | 사용자가 보는 것 | 근거 |
|---|---|---|
| vets-service 중단 | "Veterinarian data is temporarily unavailable." | `VetsPage.js:23`, `LoadingState.js:24` |
| DB를 직접 고친 뒤 | 서비스를 다시 띄울 때까지 이전 목록. TTL 설정이 적용되지 않음 | `VetsProperties.java:30` |

## 코드 근거

- 서버: `VetResource.java:44`
- 화면: `VetsPage.js:6`

## 확인 범위

- 캐시 만료 동작은 실행해서 확인 필요합니다.
- 관련 문서: [vets-service](../vets-service.md) · [처음으로](../../index.md)

## 인용한 파일

본문에 파일명으로 적은 소스의 위치입니다.

- `spring-petclinic-api-gateway/src/main/resources/application.yml`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/components/LoadingState.js`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VetsPage.js`
- `spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/Vet.java`
- `spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/system/CacheConfig.java`
- `spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/system/VetsProperties.java`
- `spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java`
