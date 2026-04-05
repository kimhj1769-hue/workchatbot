"""
하네스 구조: 추상 인터페이스 및 기본 타입
각 컴포넌트는 이 인터페이스를 구현하여 교체 가능하도록 설계
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# 데이터 모델
# ============================================================================

@dataclass
class Document:
    """문서 단위"""
    id: str
    content: str
    filename: str
    source: str  # "onedrive", "local", etc.
    created_at: datetime
    metadata: Dict[str, Any]


@dataclass
class SearchResult:
    """검색 결과"""
    query: str
    results: List[Dict[str, Any]]
    source: str  # "vector_db", "web_search", etc.
    timestamp: datetime


@dataclass
class ChatMessage:
    """대화 메시지"""
    role: str  # "user", "assistant", "system"
    content: str
    timestamp: datetime
    metadata: Dict[str, Any] = None


# ============================================================================
# 추상 인터페이스 (Harness)
# ============================================================================

class StorageProvider(ABC):
    """스토리지 추상 클래스"""

    @abstractmethod
    async def connect(self) -> bool:
        """스토리지 연결"""
        pass

    @abstractmethod
    async def list_files(self, folder: str = "/") -> List[str]:
        """파일 목록 조회"""
        pass

    @abstractmethod
    async def download_file(self, file_path: str) -> bytes:
        """파일 다운로드"""
        pass

    @abstractmethod
    async def upload_file(self, file_path: str, content: bytes) -> bool:
        """파일 업로드"""
        pass

    @abstractmethod
    async def sync(self) -> Dict[str, int]:
        """전체 동기화 (새/수정/삭제 파일 개수 반환)"""
        pass


class DocumentParser(ABC):
    """문서 파싱 추상 클래스"""

    @abstractmethod
    def parse(self, file_path: str, content: bytes) -> Optional[Document]:
        """파일 파싱 → Document 객체"""
        pass

    @abstractmethod
    def supported_formats(self) -> List[str]:
        """지원 형식 (확장자)"""
        pass


class EmbeddingModel(ABC):
    """임베딩 모델 추상 클래스"""

    @abstractmethod
    def embed(self, text: str) -> List[float]:
        """텍스트를 벡터로 변환"""
        pass

    @abstractmethod
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """배치 임베딩"""
        pass

    @abstractmethod
    def dimension(self) -> int:
        """벡터 차원"""
        pass


class VectorDB(ABC):
    """벡터 데이터베이스 추상 클래스"""

    @abstractmethod
    def initialize(self, dimension: int) -> bool:
        """초기화"""
        pass

    @abstractmethod
    def add(self, documents: List[Document], embeddings: List[List[float]]) -> bool:
        """문서 추가"""
        pass

    @abstractmethod
    def search(self, query_embedding: List[float], top_k: int = 5) -> List[Tuple[Document, float]]:
        """유사도 검색"""
        pass

    @abstractmethod
    def delete(self, doc_ids: List[str]) -> bool:
        """문서 삭제"""
        pass

    @abstractmethod
    def clear(self) -> bool:
        """전체 삭제"""
        pass


class WebSearch(ABC):
    """웹 검색 추상 클래스"""

    @abstractmethod
    async def search(self, query: str, max_results: int = 5) -> SearchResult:
        """웹 검색"""
        pass

    @abstractmethod
    async def is_available(self) -> bool:
        """API 가용성 확인"""
        pass


class ChatModel(ABC):
    """채팅 모델 추상 클래스"""

    @abstractmethod
    async def generate(
        self,
        messages: List[ChatMessage],
        context: Optional[str] = None,
        max_tokens: int = 2000,
    ) -> str:
        """응답 생성"""
        pass

    @abstractmethod
    async def stream_generate(
        self,
        messages: List[ChatMessage],
        context: Optional[str] = None,
    ):
        """스트리밍 응답"""
        pass


# ============================================================================
# 의존성 주입 컨테이너
# ============================================================================

class DIContainer:
    """간단한 DI 컨테이너"""

    def __init__(self):
        self._services: Dict[str, Any] = {}
        self._factories: Dict[str, callable] = {}

    def register(self, name: str, service: Any) -> None:
        """서비스 등록 (싱글톤)"""
        self._services[name] = service
        logger.info(f"✓ Registered service: {name}")

    def register_factory(self, name: str, factory: callable) -> None:
        """팩토리 등록 (매번 새 인스턴스)"""
        self._factories[name] = factory
        logger.info(f"✓ Registered factory: {name}")

    def get(self, name: str) -> Any:
        """서비스 획득"""
        if name in self._services:
            return self._services[name]
        if name in self._factories:
            return self._factories[name]()
        raise KeyError(f"Service not found: {name}")

    def has(self, name: str) -> bool:
        """서비스 존재 여부"""
        return name in self._services or name in self._factories


# ============================================================================
# 설정 관리
# ============================================================================

@dataclass
class Config:
    """전체 설정"""
    # Storage
    storage_type: str  # "onedrive", "local", "s3"
    storage_path: str

    # Embedding
    embedding_model: str  # "openai", "huggingface"

    # Vector DB
    vectordb_type: str  # "chroma", "pinecone"
    vectordb_path: str

    # Web Search
    web_search_type: str  # "tavily", "serper"
    web_search_enabled: bool

    # Chat
    chat_model: str  # "claude", "gpt4"
    api_key: str

    # Server
    debug: bool = False
    port: int = 8000

    @classmethod
    def from_env(cls) -> "Config":
        """환경변수에서 설정 로드"""
        import os
        from dotenv import load_dotenv

        load_dotenv()

        return cls(
            storage_type=os.getenv("STORAGE_TYPE", "local"),
            storage_path=os.getenv("STORAGE_PATH", "./data"),
            embedding_model=os.getenv("EMBEDDING_MODEL", "huggingface"),
            vectordb_type=os.getenv("VECTORDB_TYPE", "chroma"),
            vectordb_path=os.getenv("VECTORDB_PATH", "./chroma_db"),
            web_search_type=os.getenv("WEB_SEARCH_TYPE", "tavily"),
            web_search_enabled=os.getenv("WEB_SEARCH_ENABLED", "true").lower() == "true",
            chat_model=os.getenv("CHAT_MODEL", "claude"),
            api_key=os.getenv("ANTHROPIC_API_KEY", ""),
            debug=os.getenv("DEBUG", "false").lower() == "true",
            port=int(os.getenv("PORT", "8000")),
        )
