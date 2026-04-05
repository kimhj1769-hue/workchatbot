# WorkChatBot 프로젝트

AI 기반 문서 분석 및 대화형 챗봇 시스템. 하네스 구조로 설계하여 모든 컴포넌트가 교체 가능.

---

## 하네스 구조 (Harness Architecture)

### 핵심 개념
- **추상 인터페이스 (ABC)**: 모든 컴포넌트가 추상 베이스 클래스로 정의됨 (`core.py`)
- **구체적 구현체**: 인터페이스를 구현하는 다양한 구현체 (Local, OneDrive, Chroma, Pinecone 등)
- **의존성 주입 (DI)**: 모든 의존성이 DIContainer에서 주입됨
- **테스트 가능**: Mock 객체로 쉽게 대체 가능

### 컴포넌트

| 컴포넌트 | 추상 클래스 | 구현체 | 선택 |
|---------|----------|------|------|
| **Storage** | `StorageProvider` | LocalFileStorage, OneDriveStorage | env |
| **Embedding** | `EmbeddingModel` | HuggingFaceEmbedding, OpenAIEmbedding | env |
| **VectorDB** | `VectorDB` | ChromaVectorDB, MockVectorDB | env |
| **WebSearch** | `WebSearch` | TavilySearch, MockWebSearch | env |
| **ChatModel** | `ChatModel` | ClaudeChatbot, MockChatbot | env |

---

## 폴더 구조

```
workchatbot/
├── backend/
│   ├── __init__.py
│   ├── core.py              # 추상 인터페이스 & DI 컨테이너
│   ├── storage.py           # StorageProvider 구현
│   ├── embeddings.py        # EmbeddingModel 구현
│   ├── vectordb.py          # VectorDB 구현
│   ├── web_search.py        # WebSearch 구현
│   ├── chatbot.py           # ChatModel 구현
│   ├── parsers.py           # 문서 파서 (PDF, DOCX 등)
│   ├── sync_engine.py       # 동기화 엔진
│   └── main.py              # FastAPI 메인 서버
├── frontend/
│   └── streamlit/
│       └── app.py           # Streamlit 웹 UI
├── scripts/
│   ├── setup.sh             # 초기 설정
│   └── deploy.sh            # 배포 스크립트
├── docs/
│   ├── ROADMAP.md           # 5주 로드맵
│   └── API_DOCS.md          # API 문서
├── .env.example             # 환경변수 템플릿
├── requirements.txt         # 의존성
├── CLAUDE.md               # 이 파일
└── README.md               # 프로젝트 개요
```

---

## 실행 방법

### 1. 초기 설정
```bash
# 저장소 클론
git clone <repo_url>
cd workchatbot

# 환경변수 설정
cp .env.example .env
# .env 파일 수정 (API 키 등)

# 의존성 설치
pip install -r requirements.txt
```

### 2. 로컬 실행 (개발 모드)
```bash
# 터미널 1: 백엔드 (FastAPI)
cd backend
python -m uvicorn main:app --reload --port 8000

# 터미널 2: 프론트엔드 (Streamlit)
streamlit run frontend/streamlit/app.py --server.port 8501
```

### 3. 접속
- **백엔드 API**: http://localhost:8000/docs (Swagger)
- **프론트엔드**: http://localhost:8501

---

## 환경변수 설정

### 필수
```bash
ANTHROPIC_API_KEY=your_api_key          # Claude API 키
```

### 선택
```bash
STORAGE_TYPE=local|onedrive             # 스토리지 타입
VECTORDB_TYPE=chroma|pinecone           # 벡터 DB 타입
WEB_SEARCH_ENABLED=true|false           # 웹 검색 활성화
```

---

## API 엔드포인트

### POST `/chat`
**챗 요청**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "자료를 요약해줄래?"}
    ],
    "context": null
  }'
```

**응답**
```json
{
  "reply": "다음은 자료의 요약입니다...",
  "context_used": false
}
```

### POST `/sync`
**동기화 요청**
```bash
curl -X POST http://localhost:8000/sync
```

**응답**
```json
{
  "added": 5,
  "modified": 0,
  "deleted": 0
}
```

### GET `/health`
**헬스체크**
```bash
curl http://localhost:8000/health
```

---

## 필수 규칙 (MUST FOLLOW)

1. **하네스 구조 유지**
   - 모든 새 컴포넌트는 `core.py`의 추상 클래스를 구현해야 함
   - DIContainer를 통해 의존성을 주입할 것
   - Mock 버전도 함께 작성할 것

2. **환경변수 기반 설정**
   - 구현체는 `.env`에서 선택되어야 함
   - 하드코딩된 설정 금지

3. **비동기 함수**
   - 모든 I/O 작업은 `async/await` 사용
   - FastAPI에서 `async def` 사용

4. **로깅**
   - 모든 중요 작업은 logger로 기록
   - 디버깅 정보도 logger.debug() 사용

5. **테스트**
   - Mock 객체로 단위 테스트 가능하도록 설계
   - `pytest`로 테스트 작성

---

## 커스텀 스킬

| 스킬 | 설명 |
|------|------|
| `/sync-schedule` | 주간 동기화 스케줄 설정 (APScheduler) |
| `/vector-reindex` | 벡터 DB 재인덱싱 |
| `/test-chatbot` | 챗봇 테스트 (로컬) |

---

## 다음 단계 (Phase 2+)

- **Phase 2**: OneDrive API 연동 (OAuth 2.0)
- **Phase 3**: 웹 검색 (Tavily) 통합
- **Phase 4**: 모바일 앱 (React Native)
- **Phase 5**: 프로덕션 배포 (Docker + Azure)

---

## 참고

- **하네스 패턴**: 테스트 하네스와 플러그인 아키텍처를 결합한 설계
- **DI 컨테이너**: 느슨한 결합과 의존성 주입으로 확장성 높임
- **Mock 객체**: 개발/테스트 시 외부 API 없이도 동작 가능
