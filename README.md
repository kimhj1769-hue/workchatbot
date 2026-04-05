# WorkChatBot 🤖

문서 분석 및 지능형 대화형 챗봇 시스템

**핵심 기능**:
- 🔄 자동 파일 동기화 (로컬 / OneDrive)
- 🧠 Claude AI 기반 지능형 챗봇
- 📚 벡터 검색 (문서 관련성 파악)
- 🌐 웹 검색 통합 (최신 정보)
- 💻 웹 UI (Streamlit)
- 📱 모바일 친화적

---

## ⚡ 빠른 시작 (30초)

```bash
# 1. 저장소 클론
git clone <repo_url>
cd workchatbot

# 2. 환경 설정
cp .env.example .env
# .env 파일에서 ANTHROPIC_API_KEY 설정

# 3. 의존성 설치
pip install -r requirements.txt

# 4. 백엔드 실행 (터미널 1)
python -m uvicorn backend.main:app --reload

# 5. 프론트엔드 실행 (터미널 2)
streamlit run frontend/streamlit/app.py
```

**완료!**
- 백엔드: http://localhost:8000/docs
- 프론트엔드: http://localhost:8501

---

## 🏗️ 하네스 구조 (Harness Architecture)

모든 컴포넌트가 **플러그인처럼** 교체 가능합니다:

```python
# Storage: Local 또는 OneDrive 중 선택
StorageProvider → LocalFileStorage
              → OneDriveStorage

# VectorDB: Chroma 또는 Pinecone 중 선택
VectorDB → ChromaVectorDB
        → PineconeVectorDB

# Embedding: HuggingFace 또는 OpenAI
EmbeddingModel → HuggingFaceEmbedding
              → OpenAIEmbedding

# Chat: Claude 또는 GPT-4
ChatModel → ClaudeChatbot
         → GPT4Chatbot

# 모두 .env에서 선택!
```

**장점**:
- ✅ 각 컴포넌트 독립적 테스트
- ✅ 구현체 쉽게 교체 가능
- ✅ Mock 객체로 개발/테스트 가능
- ✅ 확장성 높음

---

## 📁 폴더 구조

```
workchatbot/
├── backend/                 # FastAPI 백엔드
│   ├── core.py             # 추상 인터페이스 & DI
│   ├── storage.py          # 스토리지 구현
│   ├── embeddings.py       # 임베딩 모델
│   ├── vectordb.py         # 벡터 DB
│   ├── chatbot.py          # Claude 챗봇
│   ├── parsers.py          # 문서 파서
│   ├── sync_engine.py      # 동기화 엔진
│   └── main.py             # 메인 서버
├── frontend/streamlit/     # Streamlit UI
│   └── app.py
├── scripts/                # 배포/설정 스크립트
├── docs/                   # 문서
├── .env.example           # 환경변수 템플릿
├── requirements.txt       # 의존성
└── CLAUDE.md             # 프로젝트 규칙
```

---

## 🔌 기술 스택

| 계층 | 기술 | 용도 |
|-----|------|------|
| **백엔드** | FastAPI + Python 3.11+ | REST API |
| **AI** | Claude API (Opus 4.6) | 챗봇 |
| **벡터 DB** | Chroma (로컬) | 문서 검색 |
| **임베딩** | Sentence Transformers | 벡터 변환 |
| **파싱** | pdfplumber, python-docx | 문서 읽기 |
| **프론트** | Streamlit | 웹 UI |
| **저장소** | Local / OneDrive | 파일 저장 |

---

## 📖 API 예시

### 1. 챗 요청
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "자료를 요약해줄래?"}
    ]
  }'
```

### 2. 동기화 (새 자료 로드)
```bash
curl -X POST http://localhost:8000/sync
```

### 3. Swagger UI
http://localhost:8000/docs

---

## 🛠️ 개발 모드

### 필요한 패키지 설치
```bash
pip install -r requirements.txt
```

### 환경변수 설정
```bash
cp .env.example .env
```

필수 설정:
```bash
ANTHROPIC_API_KEY=your_api_key
```

선택 설정:
```bash
STORAGE_TYPE=local              # local / onedrive
VECTORDB_TYPE=chroma            # chroma / pinecone
WEB_SEARCH_ENABLED=false        # true / false
```

### 테스트 실행
```bash
pytest backend/
```

---

## 🚀 배포 (프로덕션)

### Docker 빌드
```bash
docker build -t workchatbot .
docker run -p 8000:8000 -p 8501:8501 \
  --env-file .env \
  workchatbot
```

### Azure App Service (권장)
```bash
az webapp up --name workchatbot --runtime "PYTHON|3.11"
```

### AWS EC2
```bash
./scripts/deploy.sh
```

---

## 📚 자료 형식 지원

- 📄 **Text**: `.txt`, `.md`, `.log`
- 📕 **PDF**: `.pdf`
- 📘 **Word**: `.docx`
- 📗 **Excel**: `.xlsx`

---

## 🔄 동기화 스케줄

자동 주간 동기화 설정:
```bash
# 매주 수요일 오전 9시
APScheduler 또는 GitHub Actions 사용
```

---

## 🐛 문제 해결

### 1. API 연결 실패
```bash
# 백엔드가 실행 중인지 확인
curl http://localhost:8000/health
```

### 2. 벡터 DB 초기화 실패
```bash
# Chroma 재설정
rm -rf ./chroma_db
python -c "from backend.main import create_app; app = create_app()"
```

### 3. 메모리 부족
```bash
# Mock 객체 사용 (테스트 모드)
VECTORDB_TYPE=mock
EMBEDDING_MODEL=mock
```

---

## 📝 라이센스

MIT License - 자유롭게 사용하세요!

---

## 🎯 다음 단계

- Phase 2: OneDrive 연동 (OAuth 2.0)
- Phase 3: 웹 검색 (Tavily)
- Phase 4: 모바일 앱
- Phase 5: 프로덕션 배포

자세한 내용은 `CLAUDE.md` 참고!
