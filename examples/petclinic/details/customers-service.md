# customers-service: 보호자와 반려동물

## 역할

보호자, 반려동물, 반려동물 종류를 저장하고 돌려줍니다. 화면은 게이트웨이의 `/api/customer/**`로 이 서비스를 부르고, genai-service도 보호자 조회와 등록에 이 서비스를 씁니다. (`OwnerResource.java:39`, `AIDataProvider.java:45`)

## 담당 기능

| 기능 | HTTP | 결과 | 근거 |
|---|---|---|---|
| 보호자 등록 | `POST /owners` | 201과 저장된 보호자 | `OwnerResource.java:57` |
| 보호자 한 명 조회 | `GET /owners/{ownerId}` | 보호자와 반려동물 | `OwnerResource.java:67` |
| 보호자 전체 조회 | `GET /owners` | 모든 보호자, 페이지 나눔 없음 | `OwnerResource.java:76` |
| 보호자 수정 | `PUT /owners/{ownerId}` | 204 | `OwnerResource.java:83` |
| 반려동물 종류 | `GET /petTypes` | 이름순 종류 목록 | `PetRepository.java:41` |
| 반려동물 등록 | `POST /owners/{ownerId}/pets` | 201과 저장된 반려동물 | `PetResource.java:55` |
| 반려동물 조회 | `GET /owners/*/pets/{petId}` | 반려동물과 보호자 이름 | `PetResource.java:89` |
| 반려동물 수정 | `PUT /owners/*/pets/{petId}` | 204 | `PetResource.java:69` |

삭제 API는 없습니다. 보호자나 반려동물을 지우려면 DB에서 직접 지워야 합니다.

보호자를 불러오면 반려동물도 함께 읽어 이름순으로 붙입니다. 보호자 전체 조회도 모든 반려동물을 함께 읽습니다. (`Owner.java:66,78`)

## 대표 업무 흐름

- [보호자 등록과 수정](flows/owner-register.md)
- [반려동물 등록과 수정](flows/pet-register.md)
- 보호자 상세 화면은 게이트웨이를 거칩니다: [보호자 상세 조회](flows/owner-details.md)

## 변경·장애 시 확인

- 반려동물 조회와 수정은 경로의 보호자 번호를 보지 않습니다. 다른 보호자 번호로 요청해도 반려동물 번호만 맞으면 수정됩니다. (`PetResource.java:69`)
- 없는 보호자를 수정하거나 그 보호자에게 반려동물을 등록하면 404입니다. (`OwnerResource.java:86`, `ResourceNotFoundException.java:6`)
- 없는 보호자를 한 명 조회하면 404가 아니라 빈 `Optional`을 돌려줍니다. 응답 본문이 어떻게 나가는지는 실행해서 확인 필요합니다. 화면은 객체가 아니면 "Owner not found."로 표시합니다. (`OwnerResource.java:68`, `OwnerDetailsPage.js:13`)
- 전화번호 규칙은 숫자 최대 12자리입니다. MySQL 컬럼은 20자, HSQLDB 컬럼은 12자입니다. (`OwnerRequest.java:11`, `spring-petclinic-customers-service/src/main/resources/db/mysql/schema.sql:17`)
- 응답 시간은 `petclinic.owner`, `petclinic.pet` 이름의 메트릭으로 남습니다. 모든 메트릭에 `application=petclinic` 태그가 붙습니다. (`OwnerResource.java:41`, `customers/config/MetricConfig.java:15`)

### 반려동물 종류를 추가할 때

종류는 `types` 테이블의 초기 데이터에 있습니다. genai-service의 도구 설명에도 같은 목록(1=cat … 6=hamster)이 글로 적혀 있습니다. 종류를 추가하면 HSQLDB·MySQL 초기 데이터 두 곳과 `PetclinicTools.java`의 설명을 함께 고칩니다. 빠뜨리면 화면에는 나오지만 채팅은 새 종류를 모릅니다. (`spring-petclinic-customers-service/src/main/resources/db/hsqldb/data.sql:6`, `PetclinicTools.java:66`)

## 코드 근거

- 보호자 API: `OwnerResource.java:39`
- 반려동물 API: `PetResource.java:36`
- 테이블: `spring-petclinic-customers-service/src/main/resources/db/hsqldb/schema.sql:21`

## 확인 범위

- 데이터소스 주소와 `mysql` 프로필의 연결 값은 외부 설정 저장소나 Helm 환경 변수에서 오며, 로컬 실행 값은 확인하지 못했습니다.
- Chaos Monkey 설정은 Helm의 `chaos-monkey` 프로필만 읽었습니다. (`_config.tpl:66`)
- [처음으로](../index.md) · [아키텍처](architecture.md)

## 인용한 파일

본문에 파일명으로 적은 소스의 위치입니다.

- `charts/petclinic/templates/_config.tpl`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/config/MetricConfig.java`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/Owner.java`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/PetRepository.java`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerRequest.java`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java`
- `spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/ResourceNotFoundException.java`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java`
