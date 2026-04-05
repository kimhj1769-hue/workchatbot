# WorkChatBot API 문서

FastAPI 기반 REST API

---

## 기본 정보

- **Base URL**: `http://localhost:8000`
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

---

## 엔드포인트

### 1. GET `/health`

헬스체크

**응답 (200)**:
```json
{
  "status": "ok",
  "service": "WorkChatBot"
}
```

---

### 2. POST `/chat`

사용자 메시지에 대한 응답 생성

**요청 본문**:
```json
{
  "messages": [
    {
      "role": "user",
      "content": "자료를 요약해줄래?"
    },
    {
      "role": "assistant",
      "content": "다음은 자료의 요약입니다..."
    }
  ],
  "context": "추가 컨텍스트 (선택사항)"
}
```

**응답 (200)**:
```json
{
  "reply": "자료의 요약은 다음과 같습니다...",
  "context_used": true
}
```

**에러 (500)**:
```json
{
  "detail": "에러 메시지"
}
```

**예시**:
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "안녕하세요, 자료를 분석해줄 수 있나요?"}
    ]
  }'
```

---

### 3. POST `/sync`

스토리지에서 새 파일을 다운로드하고 벡터 DB에 추가

**요청 본문**: 없음

**응답 (200)**:
```json
{
  "added": 5,
  "modified": 0,
  "deleted": 0
}
```

**설명**:
- `added`: 새로 추가된 문서 수
- `modified`: 수정된 문서 수
- `deleted`: 삭제된 문서 수

**예시**:
```bash
curl -X POST http://localhost:8000/sync
```

---

### 4. GET `/status`

서비스 상태 및 설정 확인

**응답 (200)**:
```json
{
  "config": {
    "storage_type": "local",
    "vectordb_type": "chroma",
    "chat_model": "claude-opus-4-6",
    "web_search_enabled": false
  },
  "services": {
    "storage": "ready",
    "vector_db": "ready",
    "chatbot": "ready"
  }
}
```

**예시**:
```bash
curl http://localhost:8000/status
```

---

## 데이터 모델

### ChatMessage
```json
{
  "role": "user|assistant|system",
  "content": "메시지 내용",
  "timestamp": "2024-01-01T12:00:00Z",
  "metadata": {}
}
```

### Document
```json
{
  "id": "doc_id_hash",
  "content": "문서 내용",
  "filename": "file.txt",
  "source": "local|onedrive",
  "created_at": "2024-01-01T12:00:00Z",
  "metadata": {
    "type": "text|pdf|docx",
    "size": 1024
  }
}
```

### SearchResult
```json
{
  "query": "검색 쿼리",
  "results": [
    {
      "title": "결과 제목",
      "url": "https://example.com",
      "content": "결과 내용"
    }
  ],
  "source": "vector_db|web_search|tavily",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

---

## 에러 처리

### 400 Bad Request
```json
{
  "detail": "요청 형식이 잘못되었습니다"
}
```

### 500 Internal Server Error
```json
{
  "detail": "서버 오류: [에러 메시지]"
}
```

---

## 인증 (향후 구현)

현재: 인증 없음

향후 JWT 토큰 기반 인증 예정

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/chat
```

---

## 레이트 제한 (향후 구현)

현재: 레이트 제한 없음

향후 구현:
- 분당 100 요청
- 시간당 1000 요청

---

## 예시 (완전한 대화)

### 1. 파일 동기화
```bash
curl -X POST http://localhost:8000/sync
# 응답: {"added": 3, "modified": 0, "deleted": 0}
```

### 2. 첫 메시지 (사용자)
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "자료의 핵심 내용은?"}
    ]
  }'
# 응답: {"reply": "자료의 핵심 내용은...", "context_used": true}
```

### 3. 두 번째 메시지 (대화 계속)
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "자료의 핵심 내용은?"},
      {"role": "assistant", "content": "자료의 핵심 내용은..."},
      {"role": "user", "content": "더 자세히 설명해줄 수 있나?"}
    ]
  }'
# 응답: {"reply": "더 자세한 설명은...", "context_used": true}
```

---

## Python 클라이언트 예제

```python
import requests

api_url = "http://localhost:8000"

# 동기화
response = requests.post(f"{api_url}/sync")
print(response.json())

# 채팅
messages = [
    {"role": "user", "content": "자료를 분석해줄래?"}
]

response = requests.post(
    f"{api_url}/chat",
    json={"messages": messages}
)

print(response.json()["reply"])
```

---

## cURL 예제 모음

**동기화**:
```bash
curl -X POST http://localhost:8000/sync
```

**간단한 채팅**:
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "Hi"}]}'
```

**복잡한 채팅**:
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "Question 1?"},
      {"role": "assistant", "content": "Answer 1"},
      {"role": "user", "content": "Question 2?"}
    ],
    "context": "Additional context"
  }'
```

**상태 확인**:
```bash
curl http://localhost:8000/status
```

**헬스체크**:
```bash
curl http://localhost:8000/health
```

---

## 성능 팁

1. **배치 동기화**: 대량의 파일은 한 번에 `/sync` 호출
2. **캐싱**: 클라이언트에서 응답 캐싱
3. **타임아웃**: 장시간 요청은 타임아웃 설정
4. **에러 처리**: 재시도 로직 구현

---

## 향후 확장

- [ ] WebSocket 지원 (실시간 채팅)
- [ ] 파일 업로드 엔드포인트
- [ ] 파일 목록 조회
- [ ] 검색 엔드포인트 (웹 검색)
- [ ] 사용자 인증
- [ ] 호스팅된 웹 UI
