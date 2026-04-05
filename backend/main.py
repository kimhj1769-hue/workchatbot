"""
WorkChatBot FastAPI 메인 서버
하네스 구조: 모든 의존성이 DI 컨테이너에서 주입됨
"""

import logging
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .core import Config, DIContainer, ChatMessage, SearchResult
from .storage import LocalFileStorage, OneDriveStorage
from .embeddings import HuggingFaceEmbedding, MockEmbedding
from .vectordb import ChromaVectorDB, MockVectorDB
from .web_search import TavilySearch, MockWebSearch
from .chatbot import ClaudeChatbot, MockChatbot
from .sync_engine import SyncEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# Pydantic 모델
# ============================================================================


class ChatRequest(BaseModel):
    """챗 요청"""

    messages: List[dict]  # [{"role": "user", "content": "..."}, ...]
    context: str = None


class ChatResponse(BaseModel):
    """챗 응답"""

    reply: str
    context_used: bool


class SearchRequest(BaseModel):
    """검색 요청"""

    query: str
    max_results: int = 5


class SyncResponse(BaseModel):
    """동기화 응답"""

    added: int
    modified: int
    deleted: int


# ============================================================================
# 의존성 주입 (DI) 설정
# ============================================================================


def setup_di_container(config: Config) -> DIContainer:
    """DI 컨테이너 설정"""
    container = DIContainer()

    # 1. 스토리지 선택
    if config.storage_type == "onedrive":
        storage = OneDriveStorage(
            client_id=config.api_key.split(":")[0],
            client_secret=config.api_key.split(":")[1],
        )
    else:
        storage = LocalFileStorage(base_path=config.storage_path)

    container.register("storage", storage)

    # 2. 임베딩 모델 선택
    if config.embedding_model == "openai":
        embedding = HuggingFaceEmbedding()  # TODO: OpenAI 지원
    else:
        embedding = HuggingFaceEmbedding()

    if not embedding.model:
        logger.warning("Using mock embedding")
        embedding = MockEmbedding()

    container.register("embedding", embedding)

    # 3. 벡터 DB 선택
    if config.vectordb_type == "pinecone":
        vector_db = MockVectorDB()  # TODO: Pinecone 지원
    else:
        vector_db = ChromaVectorDB(
            persist_directory=config.vectordb_path,
            embedding_model=embedding,
        )

    if not vector_db.initialize(embedding.dimension()):
        logger.warning("Using mock vector DB")
        vector_db = MockVectorDB()
        vector_db.initialize(embedding.dimension())

    container.register("vector_db", vector_db)

    # 4. 웹 검색 선택
    if config.web_search_enabled:
        if config.web_search_type == "tavily":
            web_search = TavilySearch(api_key=config.api_key)
        else:
            web_search = MockWebSearch()
    else:
        web_search = None

    if web_search:
        container.register("web_search", web_search)

    # 5. 챗봇 (Claude)
    chatbot = ClaudeChatbot(
        api_key=config.api_key,
        vector_db=vector_db,
        embedding_model=embedding,
        web_search=web_search,
    )

    if not chatbot.client:
        logger.warning("Using mock chatbot")
        chatbot = MockChatbot()

    container.register("chatbot", chatbot)

    # 6. 동기화 엔진
    sync_engine = SyncEngine(
        storage=storage,
        vector_db=vector_db,
        embedding_model=embedding,
    )
    container.register("sync_engine", sync_engine)

    logger.info("✅ DI container configured")
    return container


# ============================================================================
# Lifespan 이벤트
# ============================================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """앱 시작/종료 이벤트"""
    logger.info("🚀 WorkChatBot starting...")

    # 시작: 스토리지 연결 및 초기 동기화
    storage = app.state.di.get("storage")
    await storage.connect()

    sync_engine = app.state.di.get("sync_engine")
    result = await sync_engine.sync()
    logger.info(f"Initial sync: +{result['added']} docs")

    yield

    logger.info("🛑 WorkChatBot stopping...")


# ============================================================================
# FastAPI 앱 초기화
# ============================================================================


def create_app(config: Config = None) -> FastAPI:
    """FastAPI 앱 생성"""
    if not config:
        config = Config.from_env()

    app = FastAPI(
        title="WorkChatBot API",
        description="AI-powered document analysis chatbot",
        version="1.0.0",
        lifespan=lifespan,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # DI 컨테이너를 app state에 저장
    app.state.di = setup_di_container(config)
    app.state.config = config

    return app


# ============================================================================
# API 엔드포인트
# ============================================================================

app = create_app()


@app.get("/health")
async def health():
    """헬스체크"""
    return {
        "status": "ok",
        "service": "WorkChatBot",
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """챗 엔드포인트"""
    try:
        # 요청 메시지를 ChatMessage 객체로 변환
        messages = [
            ChatMessage(
                role=msg["role"],
                content=msg["content"],
                timestamp=None,
            )
            for msg in request.messages
        ]

        # 챗봇 응답 생성
        chatbot = app.state.di.get("chatbot")
        reply = await chatbot.generate(
            messages=messages,
            context=request.context,
        )

        return ChatResponse(
            reply=reply,
            context_used=request.context is not None,
        )

    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/sync", response_model=SyncResponse)
async def sync():
    """동기화 엔드포인트"""
    try:
        sync_engine = app.state.di.get("sync_engine")
        result = await sync_engine.sync()

        logger.info(f"✓ Sync complete: {result}")
        return SyncResponse(**result)

    except Exception as e:
        logger.error(f"Sync error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/status")
async def status():
    """상태 확인"""
    config = app.state.config

    return {
        "config": {
            "storage_type": config.storage_type,
            "vectordb_type": config.vectordb_type,
            "chat_model": config.chat_model,
            "web_search_enabled": config.web_search_enabled,
        },
        "services": {
            "storage": "ready",
            "vector_db": "ready",
            "chatbot": "ready",
        },
    }


if __name__ == "__main__":
    import uvicorn

    config = Config.from_env()
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=config.port,
        log_level="info",
    )
