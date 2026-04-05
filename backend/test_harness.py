"""
하네스 구조 테스트
Mock 객체로 외부 의존성 없이 테스트 가능함을 증명
"""

import pytest
from datetime import datetime
from typing import List

# 핵심 클래스들
from .core import (
    Document,
    ChatMessage,
    DIContainer,
    Config,
    StorageProvider,
    VectorDB,
    EmbeddingModel,
    ChatModel,
)
from .storage import LocalFileStorage
from .embeddings import MockEmbedding
from .vectordb import MockVectorDB
from .chatbot import MockChatbot


# ============================================================================
# Mock 스토리지 (테스트용)
# ============================================================================


class TestStorageProvider(StorageProvider):
    """테스트용 스토리지"""

    async def connect(self) -> bool:
        return True

    async def list_files(self, folder: str = "/") -> List[str]:
        return ["file1.txt", "file2.txt"]

    async def download_file(self, file_path: str) -> bytes:
        return b"test content"

    async def upload_file(self, file_path: str, content: bytes) -> bool:
        return True

    async def sync(self):
        return {"added": 2, "modified": 0, "deleted": 0}


# ============================================================================
# 테스트
# ============================================================================


class TestHarnessArchitecture:
    """하네스 아키텍처 테스트"""

    def test_di_container_registration(self):
        """DI 컨테이너에 서비스 등록"""
        container = DIContainer()

        # Mock 객체 등록
        storage = TestStorageProvider()
        embedding = MockEmbedding(dim=384)
        vector_db = MockVectorDB()
        chatbot = MockChatbot()

        container.register("storage", storage)
        container.register("embedding", embedding)
        container.register("vector_db", vector_db)
        container.register("chatbot", chatbot)

        # 검증
        assert container.has("storage")
        assert container.has("embedding")
        assert container.has("vector_db")
        assert container.has("chatbot")

        # 획득
        assert container.get("storage") == storage
        assert container.get("embedding") == embedding

    @pytest.mark.asyncio
    async def test_storage_interface(self):
        """StorageProvider 인터페이스 테스트"""
        storage = TestStorageProvider()

        # 연결
        assert await storage.connect() == True

        # 파일 목록
        files = await storage.list_files()
        assert len(files) == 2

        # 파일 다운로드
        content = await storage.download_file("file1.txt")
        assert content == b"test content"

        # 동기화
        result = await storage.sync()
        assert result["added"] == 2

    def test_embedding_mock(self):
        """Mock 임베딩 모델 테스트"""
        embedding = MockEmbedding(dim=384)

        # 임베딩
        vec = embedding.embed("test text")
        assert len(vec) == 384
        assert all(isinstance(v, float) for v in vec)

        # 배치 임베딩
        vecs = embedding.embed_batch(["text1", "text2", "text3"])
        assert len(vecs) == 3
        assert all(len(v) == 384 for v in vecs)

        # 차원
        assert embedding.dimension() == 384

    def test_vectordb_mock(self):
        """Mock 벡터 DB 테스트"""
        vector_db = MockVectorDB()
        embedding = MockEmbedding(dim=384)

        # 초기화
        assert vector_db.initialize(384) == True

        # 문서 추가
        docs = [
            Document(
                id="doc1",
                content="This is document 1",
                filename="doc1.txt",
                source="test",
                created_at=datetime.now(),
                metadata={},
            ),
            Document(
                id="doc2",
                content="This is document 2",
                filename="doc2.txt",
                source="test",
                created_at=datetime.now(),
                metadata={},
            ),
        ]

        embeddings = [embedding.embed(doc.content) for doc in docs]
        assert vector_db.add(docs, embeddings) == True

        # 검색
        query_embedding = embedding.embed("document")
        results = vector_db.search(query_embedding, top_k=2)
        assert len(results) <= 2

        # 삭제
        assert vector_db.delete(["doc1"]) == True

        # 초기화
        assert vector_db.clear() == True

    @pytest.mark.asyncio
    async def test_chatbot_mock(self):
        """Mock 챗봇 테스트"""
        chatbot = MockChatbot()

        # 메시지 생성
        messages = [
            ChatMessage(
                role="user",
                content="Hello, what is AI?",
                timestamp=datetime.now(),
            )
        ]

        reply = await chatbot.generate(messages)
        assert isinstance(reply, str)
        assert len(reply) > 0

    @pytest.mark.asyncio
    async def test_di_container_usage(self):
        """DI 컨테이너로 의존성 주입"""
        # 컨테이너 설정
        container = DIContainer()

        storage = TestStorageProvider()
        embedding = MockEmbedding()
        vector_db = MockVectorDB()
        chatbot = MockChatbot()

        container.register("storage", storage)
        container.register("embedding", embedding)
        container.register("vector_db", vector_db)
        container.register("chatbot", chatbot)

        # 서비스 획득 및 사용
        s = container.get("storage")
        assert await s.connect() == True

        e = container.get("embedding")
        vec = e.embed("test")
        assert len(vec) == e.dimension()

        v = container.get("vector_db")
        assert v.initialize(e.dimension()) == True

        c = container.get("chatbot")
        msg = [ChatMessage(role="user", content="Hi", timestamp=datetime.now())]
        reply = await c.generate(msg)
        assert isinstance(reply, str)

    def test_implementation_swapping(self):
        """구현체 교체 (하네스 구조 핵심)"""
        container = DIContainer()

        # 처음: Mock 사용
        vector_db_mock = MockVectorDB()
        container.register("vector_db", vector_db_mock)
        assert container.get("vector_db") == vector_db_mock

        # 나중: 실제 구현체로 교체 (OneDrive, Pinecone 등)
        # container.register("vector_db", ChromaVectorDB(...))
        # 테스트 코드 변경 없음!

        print("✓ 구현체 교체 가능 (하네스 구조 검증)")


# ============================================================================
# 실행
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
