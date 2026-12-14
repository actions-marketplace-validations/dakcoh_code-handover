# visits-service: 진료 기록

## 역할

반려동물별 진료 기록을 저장하고 돌려줍니다. 진료 기록 화면은 게이트웨이의 `/api/visit/**`로, 보호자 상세 화면은 게이트웨이 내부 호출로 이 서비스를 부릅니다. (`VisitResource.java:56`, `VisitsServiceClient.java:45`)

## 담당 기능

| 기능 | HTTP | 결과 | 근거 |
|---|---|---|---|
| 진료 기록 추가 | `POST /owners/*/pets/{petId}/visits` | 201과 저장된 기록 | `VisitResource.java:56` |
| 반려동물 하나의 기록 | `GET /owners/*/pets/{petId}/visits` | 기록 목록 | `VisitResource.java:67` |
| 여러 반려동물의 기록 | `GET /pets/visits?petId=1,2` | `items` 배열 | `VisitResource.java:72` |

경로의 보호자 자리는 `*`라서 어떤 값이든 받습니다. 반려동물이 실제로 있는지도 확인하지 않습니다. (`VisitResource.java:62`)

기록 목록의 정렬 조건은 없습니다. 저장소 메서드는 반려동물 번호로만 거릅니다. (`VisitRepository.java:35`)

## 대표 업무 흐름

- [진료 기록 추가](flows/visit-add.md)
- 상세 화면에서의 조회: [보호자 상세 조회](flows/owner-details.md)

## 변경·장애 시 확인

- 내용은 8192자까지입니다. 넘으면 400입니다. (`Visit.java:44`)
- 날짜를 보내지 않으면 저장 시각이 기본값입니다. (`Visit.java:42`)
- 응답 시간은 `petclinic.visit` 메트릭으로 남습니다. (`VisitResource.java:45`)
- MySQL에서는 `visits.pet_id`가 `pets(id)`를 참조합니다. customers-service와 같은 데이터베이스여야 이 스키마가 만들어집니다. (`spring-petclinic-visits-service/src/main/resources/db/mysql/schema.sql:10`)

## 코드 근거

- API: `VisitResource.java:44`
- 엔티티: `Visit.java:33`

## 확인 범위

- 데이터소스와 포트는 외부 설정 저장소에서 오며 확인하지 못했습니다.
- [처음으로](../index.md) · [아키텍처](architecture.md)

## 인용한 파일

본문에 파일명으로 적은 소스의 위치입니다.

- `spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application/VisitsServiceClient.java`
- `spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/model/Visit.java`
- `spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/model/VisitRepository.java`
- `spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java`
