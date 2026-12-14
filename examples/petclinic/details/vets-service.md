# vets-service: 수의사 목록

## 역할

수의사와 전문 분야 목록을 돌려주는 조회 전용 서비스입니다. 화면의 수의사 목록과, 벡터 저장소 파일이 없을 때 genai-service의 기동 작업이 이 서비스를 부릅니다. (`VetResource.java:44`, `VectorStoreController.java:69`)

## 담당 기능

| 기능 | HTTP | 결과 | 근거 |
|---|---|---|---|
| 수의사 전체 조회 | `GET /vets` | 수의사와 이름순 전문 분야 | `VetResource.java:46`, `model/Vet.java:67` |

등록, 수정, 삭제 API는 없습니다. 수의사 데이터는 초기 데이터 SQL로만 들어갑니다. 기본 데이터는 수의사 6명과 전문 분야 3개입니다. (`spring-petclinic-vets-service/src/main/resources/db/hsqldb/data.sql:1,8`)

## 대표 업무 흐름

[수의사 목록 조회](flows/vets-list.md)에 캐시를 포함해 정리했습니다.

## 변경·장애 시 확인

- 결과는 `vets` 캐시에 남습니다. 캐시는 `production` 프로필에서만 켜지고, 이 서비스는 기본 프로필을 `production`으로 둡니다. (`CacheConfig.java:28`, `spring-petclinic-vets-service/…/application.yml:11`)
- `vets.cache.ttl`과 `vets.cache.heap-size`는 `VetsProperties`로 읽히지만 이 값을 쓰는 코드는 없습니다. Helm이 넣는 60과 100도 캐시에 적용되지 않습니다. (`VetsProperties.java:30`, `_config.tpl:108`)
- 따라서 DB에서 수의사를 바꿔도 서비스를 다시 띄우기 전까지 이전 목록이 나올 수 있습니다. 실제 캐시 구현과 만료 여부는 실행해서 확인 필요합니다.

## 코드 근거

- 조회: `VetResource.java:44`
- 캐시 켜는 조건: `CacheConfig.java:27`

## 확인 범위

- 캐시 구현(Caffeine 의존성이 있음)의 자동 설정 결과는 소스로 정할 수 없어 실행해서 확인 필요합니다. (`spring-petclinic-vets-service/pom.xml:81`)
- [처음으로](../index.md) · [아키텍처](architecture.md)

## 인용한 파일

본문에 파일명으로 적은 소스의 위치입니다.

- `charts/petclinic/templates/_config.tpl`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java`
- `spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/Vet.java`
- `spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/system/CacheConfig.java`
- `spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/system/VetsProperties.java`
- `spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java`
- `spring-petclinic-vets-service/src/main/resources/application.yml`
