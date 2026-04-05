# WorkChatBot 로드맵

5주 구현 계획

---

## Phase 1: 기초 설정 (완료 ✅)

**목표**: 하네스 구조 기반 프로젝트 초기화

**완료 항목**:
- ✅ 폴더 구조 설계
- ✅ 추상 인터페이스 (StorageProvider, VectorDB 등)
- ✅ DI 컨테이너 구현
- ✅ LocalFileStorage 구현 (개발용)
- ✅ Mock 객체 (임베딩, 벡터 DB, 챗봇)
- ✅ 문서 파서 (TXT, PDF, DOCX)
- ✅ Streamlit 웹 UI
- ✅ 환경변수 설정 (.env)
- ✅ CLAUDE.md 작성
- ✅ API 문서 (Swagger)
- ✅ 테스트 (하네스 검증)

**산출물**:
```
backend/
├── core.py              ✅ 추상 인터페이스
├── storage.py           ✅ Local/OneDrive
├── embeddings.py        ✅ HF/OpenAI/Mock
├── vectordb.py          ✅ Chroma/Mock
├── web_search.py        ✅ Tavily/Mock
├── chatbot.py           ✅ Claude/Mock
├── parsers.py           ✅ PDF/DOCX
├── sync_engine.py       ✅ 동기화
├── main.py              ✅ FastAPI
└── test_harness.py      ✅ 테스트

frontend/
└── streamlit/app.py     ✅ 웹 UI

.env.example             ✅ 환경변수
requirements.txt         ✅ 의존성
CLAUDE.md               ✅ 규칙
README.md               ✅ 가이드
```

**테스트**:
```bash
pytest backend/test_harness.py -v
# ✓ DI 컨테이너 테스트
# ✓ 인터페이스 테스트
# ✓ Mock 객체 테스트
# ✓ 구현체 교체 검증
```

---

## Phase 2: OneDrive API 연동 (1주)

**목표**: OneDrive와 자동 동기화

**할 일**:
- [ ] Microsoft Graph SDK 설치
- [ ] OAuth 2.0 인증 구현
  - [ ] Authorization Code Flow
  - [ ] 토큰 새로고침
  - [ ] Azure AD 연동
- [ ] OneDriveStorage.list_files() 구현
- [ ] OneDriveStorage.download_file() 구현
- [ ] Delta Query (증분 동기화)
- [ ] 테스트
  - [ ] 파일 목록 조회
  - [ ] 파일 다운로드
  - [ ] 동기화 확인

**예상 코드**:
```python
# backend/onedrive.py
from microsoft_graph_core import GraphServiceClient

class OneDriveStorage(StorageProvider):
    async def connect(self):
        # OAuth 토큰 획득
        token = await self._get_token()
        self.client = GraphServiceClient(token)

    async def list_files(self):
        # /me/drive/root/children
        files = await self.client.drives["root"].children.get()
```

**테스트 방법**:
```bash
pytest backend/test_onedrive.py -v
```

**기대 결과**:
- OneDrive 파일 자동 다운로드
- 매주 스케줄 동기화
- 삭제된 파일 감지 및 제거

---

## Phase 3: 웹 검색 & Claude 통합 (1주)

**목표**: 웹 검색 + Claude AI 완전 통합

**할 일**:
- [ ] Tavily API 통합
  - [ ] API 키 설정
  - [ ] 웹 검색 기능
  - [ ] 결과 파싱
- [ ] Claude API 개선
  - [ ] 스트리밍 응답
  - [ ] 컨텍스트 윈도우 관리
  - [ ] 토큰 카운팅
- [ ] 검색 결과 + 로컬 문서 통합
  - [ ] 우선순위 설정 (로컬 먼저)
  - [ ] 결과 병합
- [ ] 테스트
  - [ ] 웹 검색 기능
  - [ ] Claude 응답
  - [ ] 통합 테스트

**예상 코드**:
```python
# backend/chatbot.py
async def generate(self, messages, context):
    # 1. 벡터 검색 (로컬 문서)
    local_results = self.vector_db.search(query_embedding)

    # 2. 웹 검색 (필요시)
    if web_search_enabled:
        web_results = await self.web_search.search(query)

    # 3. Claude에 전달
    response = self.client.messages.create(
        system=system_prompt,
        messages=messages
    )
```

**테스트 방법**:
```bash
pytest backend/test_chatbot.py -v
```

**기대 결과**:
- 로컬 문서 + 웹 정보 결합
- 더 정확한 답변
- 실시간 정보 제공

---

## Phase 4: 모바일 앱 (1주)

**목표**: 모바일 접근 지원

**선택**:
- **PWA (권장)**: Next.js + React
- **React Native**: 네이티브 앱

**PWA 계획**:
```
frontend/
├── next/
│   ├── app/
│   │   ├── page.tsx       # 메인
│   │   ├── chat/page.tsx  # 챗
│   │   └── docs/page.tsx  # 문서
│   ├── public/
│   │   ├── manifest.json  # PWA 설정
│   │   └── icon.png
│   └── package.json
```

**할 일**:
- [ ] Next.js 프로젝트 생성
- [ ] 채팅 UI (React)
- [ ] PWA 설정 (manifest.json)
- [ ] 모바일 반응형 디자인
- [ ] 오프라인 지원 (Service Worker)
- [ ] iOS/Android 테스트

**테스트 방법**:
```bash
npm install
npm run dev
# http://localhost:3000
```

**기대 결과**:
- iOS/Android 모바일 앱처럼 동작
- 홈 화면 설치 가능
- 오프라인 모드

---

## Phase 5: 프로덕션 배포 (1주)

**목표**: 24/7 운영

**배포 옵션**:
1. **Azure App Service (권장)**
   - OneDrive 통합 용이
   - 자동 스케일링

2. **AWS EC2** (기존 market-indicator와 동일)
   - 기존 인프라 활용

3. **Docker + Kubernetes**
   - 고가용성

**할 일**:
- [ ] Docker 이미지 빌드
  ```dockerfile
  FROM python:3.11
  WORKDIR /app
  COPY requirements.txt .
  RUN pip install -r requirements.txt
  COPY . .
  CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0"]
  ```

- [ ] GitHub Actions 워크플로우
  ```yaml
  name: Deploy
  on: [push]
  jobs:
    deploy:
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v2
        - name: Deploy to Azure
          run: az webapp deployment
  ```

- [ ] 데이터베이스 마이그레이션
  - SQLite → PostgreSQL (선택)

- [ ] 모니터링 & 로깅
  - Application Insights (Azure)
  - CloudWatch (AWS)

- [ ] 자동 동기화 스케줄
  - GitHub Actions
  - Azure Automation
  - APScheduler

**배포 명령**:
```bash
# Azure
az webapp up --name workchatbot

# AWS
./scripts/deploy.sh

# Docker
docker build -t workchatbot .
docker run -p 8000:8000 -p 8501:8501 workchatbot
```

**기대 결과**:
- 24/7 운영
- 자동 백업
- 주간 동기화
- 모니터링

---

## 일정 및 마일스톤

| Phase | 기간 | 상태 | 마일스톤 |
|-------|------|------|---------|
| **Phase 1** | ✅ 완료 | ✅ | 기초 설정 |
| **Phase 2** | 1주 | ⏳ | OneDrive 연동 |
| **Phase 3** | 1주 | ⏳ | Web Search + Claude |
| **Phase 4** | 1주 | ⏳ | 모바일 앱 |
| **Phase 5** | 1주 | ⏳ | 프로덕션 배포 |
| **총** | **5주** | - | 완성 |

---

## 현재 상태 (2026-04-05)

✅ **Phase 1 완료**

완성된 파일:
- 하네스 구조 기반 백엔드
- Streamlit 웹 UI
- 로컬 파일 동기화
- Mock 객체 + 테스트
- API 문서
- 배포 가이드

다음 단계:
1. Phase 2: OneDrive API 연동
2. Phase 3: Tavily 웹 검색 + Claude 최적화
3. Phase 4: React/PWA 모바일 앱
4. Phase 5: Docker + Azure 배포

---

## 의존성 관리

### 필수 설치
```bash
pip install -r requirements.txt
```

### Phase 별 추가 의존성

**Phase 2** (OneDrive):
```bash
pip install msgraph-core azure-identity
```

**Phase 3** (웹 검색):
```bash
pip install tavily-python
```

**Phase 4** (모바일):
```bash
npm install next react
```

**Phase 5** (배포):
```bash
pip install gunicorn
# 또는
docker build -t workchatbot .
```

---

## 성공 기준

- ✅ Phase 1: 로컬에서 챗봇 작동
- ⏳ Phase 2: OneDrive 매주 동기화
- ⏳ Phase 3: 웹 검색 + 로컬 문서 통합
- ⏳ Phase 4: 모바일 앱 설치 가능
- ⏳ Phase 5: 24/7 운영 확인

---

## 기타

- **코드 리뷰**: PR 전 CLAUDE.md 검토
- **테스트**: pytest로 유닛 테스트 작성
- **문서**: 각 Phase 완료 후 README 업데이트
- **백업**: 매주 데이터 백업
