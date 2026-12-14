# genai-service: AI 채팅

## 역할

화면의 채팅 창에서 받은 문장을 OpenAI 모델에 보내고 답을 돌려줍니다. 모델은 이 서비스의 도구를 불러 보호자를 조회·등록하고, 반려동물을 등록하고, 수의사를 찾습니다. (`PetclinicChatClient.java:57`, `PetclinicTools.java:38`)

## 담당 기능

| 도구 | 하는 일 | 데이터 출처 | 근거 |
|---|---|---|---|
| `listOwners` | 모든 보호자 목록 | customers-service `GET /owners` | `PetclinicTools.java:39`, `AIDataProvider.java:45` |
| `addOwnerToPetclinic` | 보호자 등록 | customers-service `POST /owners` | `PetclinicTools.java:48`, `AIDataProvider.java:82` |
| `listVets` | 질문과 비슷한 수의사 찾기 | 메모리 벡터 저장소 | `PetclinicTools.java:54`, `AIDataProvider.java:66` |
| `addPetToOwner` | 반려동물 등록 | customers-service `POST /owners/{id}/pets` | `PetclinicTools.java:69`, `AIDataProvider.java:73` |

모델 설정은 `gpt-4o-mini`, temperature 0.7입니다. API 키가 없으면 `demo`를 씁니다. (`spring-petclinic-genai-service/…/application.yml:22,17`)

## 대표 업무 흐름

[AI 채팅](flows/chat.md)에 요청부터 도구 호출, 실패 표시까지 정리했습니다.

## 변경·장애 시 확인

- 수의사 답변은 기동 때 읽은 `vectorstore.json`에서 나옵니다. 파일이 클래스패스에 있으면 vets-service를 부르지 않습니다. 수의사 데이터를 바꾸면 이 파일을 다시 만들어야 채팅에 반영됩니다. (`VectorStoreController.java:54,60`)
- 파일이 없을 때만 vets-service에서 수의사를 받아 임베딩하고, 결과를 임시 파일로 저장합니다. 이 파일은 다음 기동 때 읽히지 않습니다. (`VectorStoreController.java:67,85`)
- customers-service 주소는 Eureka 등에서 받은 첫 번째 인스턴스입니다. 인스턴스가 없으면 도구 호출이 예외로 끝나고 채팅은 "Chat is currently unavailable" 답을 돌려줍니다. (`AIDataProvider.java:90`)
- 모든 사용자의 대화가 같은 대화 번호 `default`를 씁니다. 다른 사람의 질문이 대화 기억에 섞입니다. (`PetclinicChatClient.java:65`)
- 반려동물 종류 목록이 도구 설명에 글로 적혀 있습니다. 종류를 바꾸면 이 설명도 고칩니다. (`PetclinicTools.java:66`)
- Helm 기본값에서는 이 서비스가 꺼져 있고, 켜려면 `genai.openaiApiKey`나 기존 Secret이 필요합니다. (`values.yaml:87`, `genai-secret.yaml:1`)

## 코드 근거

- 시스템 프롬프트와 도구 등록: `PetclinicChatClient.java:35,53`
- 벡터 저장소: `AIBeanConfiguration.java:21`

## 확인 범위

- Spring AI가 만드는 `ChatMemory`의 보관 개수와 수명은 프레임워크 기본값이라 실행해서 확인 필요합니다.
- Azure OpenAI 설정은 README에만 있고 `application.yml`에는 해당 값이 없습니다.
- `vectorstore.json` 안의 수의사가 현재 vets-service 초기 데이터와 같은지는 첫 항목만 확인했습니다.
- [처음으로](../index.md) · [아키텍처](architecture.md)

## 인용한 파일

본문에 파일명으로 적은 소스의 위치입니다.

- `charts/petclinic/templates/genai-secret.yaml`
- `charts/petclinic/values.yaml`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIBeanConfiguration.java`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java`
- `spring-petclinic-genai-service/src/main/resources/application.yml`
