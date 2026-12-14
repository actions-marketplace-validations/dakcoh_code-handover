# AI 채팅

## 업무 결과

직원이 화면 오른쪽 아래 채팅 창에 질문을 쓰면 AI가 답합니다. 보호자 목록을 묻거나, 수의사를 찾거나, 보호자와 반려동물을 등록할 수 있습니다. 답은 Markdown으로 그려집니다. (`ChatBox.js:47,9`)

채팅으로 등록한 보호자와 반려동물은 화면에서 등록한 것과 같은 customers-service 데이터입니다. (`AIDataProvider.java:79`)

## 입력과 조건

| 항목 | 조건 | 근거 |
|---|---|---|
| 질문 | 앞뒤 공백을 빼고 비어 있지 않을 때만 전송 | `ChatBox.js:33` |
| 대화 기록(화면) | 브라우저 `localStorage`의 `petclinic.chat.messages`에 보관 | `ChatBox.js:14,21` |
| 대화 기억(서버) | 모든 사용자가 대화 번호 `default` 하나를 공유 | `PetclinicChatClient.java:65` |
| 수의사 검색 개수 | 조건이 있으면 20건, 없으면 50건 | `AIDataProvider.java:55,58` |
| 보호자 등록 규칙 | 이름·성·주소·도시 필수, 전화번호 숫자 12자리 이하 | `PetclinicTools.java:76` |

## 요청과 데이터 흐름

```mermaid
flowchart TD
  a[채팅 창] -->|POST /api/genai/chatclient| b[api-gateway]
  b -->|접두어 제거| c[genai-service]
  c -->|질문과 대화 기억| d[OpenAI 모델]
  d -->|도구 호출| e{어떤 도구}
  e -->|보호자 조회와 등록, 반려동물 등록| f[customers-service]
  e -->|수의사 찾기| g[메모리 벡터 저장소]
  d -->|답| c
  c -.->|예외| h[안내 문장을 HTTP 200으로 반환]
  c -->|답| a
```

1. 채팅 창이 질문을 JSON 문자열로 `/api/genai/chatclient`에 보냅니다. (`ChatBox.js:47`)
2. 게이트웨이가 `/chatclient`로 바꿔 genai-service에 보냅니다. 이 라우트에는 별도 회로 차단기 `genaiCircuitBreaker`가 붙습니다. (`spring-petclinic-api-gateway/…/application.yml:47`)
3. genai-service가 시스템 프롬프트, 대화 기억, 도구 목록과 함께 모델을 부릅니다. (`PetclinicChatClient.java:62`)
4. 모델이 도구를 고르면 customers-service를 부르거나 벡터 저장소에서 수의사를 찾습니다. 자세한 도구 표는 [genai-service](../genai-service.md)에 있습니다.
5. 답은 화면 대화 목록에 붙고 `localStorage`에 저장됩니다. (`ChatBox.js:48,76`)

수의사 데이터는 기동 때 읽은 `vectorstore.json`에서 나옵니다. vets-service의 현재 데이터와 다를 수 있습니다. (`VectorStoreController.java:58`)

## 실패와 복구

| 실패 | 사용자가 보는 것 | 근거 |
|---|---|---|
| 모델이나 도구 호출 예외 | "Chat is currently unavailable. Please try again later." 답. HTTP는 200 | `PetclinicChatClient.java:70` |
| genai-service 중단·게이트웨이 대체 응답 | 붉은 오류 알림과 "Chat is currently unavailable" 말풍선 | `ChatBox.js:53,56` |
| 수의사 검색 JSON 변환 실패 | 빈 목록. 모델은 수의사가 없다고 답할 수 있음 | `PetclinicTools.java:58` |
| 저장된 대화 기록이 깨짐 | 기록을 지우고 빈 창으로 시작 | `ChatBox.js:71` |

genai-service의 실패는 HTTP 200으로 돌아오므로 게이트웨이 메트릭이나 화면 알림에는 남지 않습니다. 로그의 "Error processing chat message"로 찾습니다. (`PetclinicChatClient.java:69`)

## 코드 근거

- 채팅 API: `PetclinicChatClient.java:57`
- 도구: `PetclinicTools.java:27`
- 화면: `ChatBox.js:32`

## 확인 범위

- OpenAI 응답 내용과 도구 선택은 모델에 달려 있어 실행해서 확인 필요합니다.
- 채팅으로 등록한 보호자에게 중복 검사가 없는 점은 화면 등록과 같습니다. [보호자 등록과 수정](owner-register.md)
- 관련 문서: [genai-service](../genai-service.md) · [처음으로](../../index.md)

## 인용한 파일

본문에 파일명으로 적은 소스의 위치입니다.

- `spring-petclinic-api-gateway/src/main/resources/application.yml`
- `spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java`
- `spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java`
