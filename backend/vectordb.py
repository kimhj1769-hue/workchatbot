"""
벡터 데이터베이스: Chroma, Pinecone, etc.
"""

import logging
from typing import List, Tuple
from pathlib import Path

from .core import VectorDB, Document, EmbeddingModel

logger = logging.getLogger(__name__)


class ChromaVectorDB(VectorDB):
    """Chroma 벡터 데이터베이스 (로컬 오픈소스)"""

    def __init__(self, persist_directory: str, embedding_model: EmbeddingModel):
        try:
            import chromadb
            from chromadb.config import Settings

            self.chromadb = chromadb
            self.embedding_model = embedding_model

            # Persistent Chroma client 생성
            self.client = chromadb.Client(
                Settings(
                    chroma_db_impl="duckdb+parquet",
                    persist_directory=persist_directory,
                    anonymized_telemetry=False,
                )
            )

            self.collection = None
            self.persist_directory = persist_directory
            logger.info(f"✓ Chroma initialized: {persist_directory}")

        except ImportError:
            logger.error("chromadb not installed")
            self.client = None

    def initialize(self, dimension: int) -> bool:
        """컬렉션 초기화"""
        if not self.client:
            return False

        try:
            # 기존 컬렉션 삭제 후 재생성
            try:
                self.client.delete_collection(name="documents")
            except:
                pass

            self.collection = self.client.create_collection(
                name="documents",
                metadata={"hnsw:space": "cosine"},
            )

            logger.info(f"✓ Chroma collection created (dimension={dimension})")
            return True

        except Exception as e:
            logger.error(f"Failed to initialize Chroma: {e}")
            return False

    def add(self, documents: List[Document], embeddings: List[List[float]]) -> bool:
        """문서 추가"""
        if not self.collection:
            logger.warning("Collection not initialized")
            return False

        try:
            self.collection.add(
                ids=[doc.id for doc in documents],
                embeddings=embeddings,
                metadatas=[
                    {
                        "filename": doc.filename,
                        "source": doc.source,
                        "created_at": doc.created_at.isoformat(),
                    }
                    for doc in documents
                ],
                documents=[doc.content for doc in documents],
            )

            logger.info(f"✓ Added {len(documents)} documents to Chroma")
            return True

        except Exception as e:
            logger.error(f"Failed to add documents: {e}")
            return False

    def search(self, query_embedding: List[float], top_k: int = 5) -> List[Tuple[Document, float]]:
        """유사도 검색"""
        if not self.collection:
            logger.warning("Collection not initialized")
            return []

        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
            )

            documents = []
            for i in range(len(results["ids"][0])):
                doc_id = results["ids"][0][i]
                content = results["documents"][0][i]
                metadata = results["metadatas"][0][i]
                distance = results["distances"][0][i]

                # 거리를 유사도로 변환 (cosine distance → similarity)
                similarity = 1 - distance

                doc = Document(
                    id=doc_id,
                    content=content,
                    filename=metadata.get("filename", "unknown"),
                    source=metadata.get("source", "unknown"),
                    created_at=None,
                    metadata=metadata,
                )

                documents.append((doc, similarity))

            logger.debug(f"Found {len(documents)} similar documents")
            return documents

        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []

    def delete(self, doc_ids: List[str]) -> bool:
        """문서 삭제"""
        if not self.collection:
            return False

        try:
            self.collection.delete(ids=doc_ids)
            logger.info(f"Deleted {len(doc_ids)} documents")
            return True
        except Exception as e:
            logger.error(f"Failed to delete documents: {e}")
            return False

    def clear(self) -> bool:
        """전체 삭제"""
        if not self.client:
            return False

        try:
            try:
                self.client.delete_collection(name="documents")
            except:
                pass

            self.collection = self.client.create_collection(
                name="documents",
                metadata={"hnsw:space": "cosine"},
            )

            logger.info("✓ Cleared all documents from Chroma")
            return True

        except Exception as e:
            logger.error(f"Failed to clear Chroma: {e}")
            return False


class MockVectorDB(VectorDB):
    """테스트용 Mock VectorDB"""

    def __init__(self):
        self.documents = {}
        self.embeddings = {}
        self.initialized = False
        logger.info("✓ Mock VectorDB initialized")

    def initialize(self, dimension: int) -> bool:
        self.initialized = True
        return True

    def add(self, documents: List[Document], embeddings: List[List[float]]) -> bool:
        for doc, emb in zip(documents, embeddings):
            self.documents[doc.id] = doc
            self.embeddings[doc.id] = emb
        return True

    def search(self, query_embedding: List[float], top_k: int = 5) -> List[Tuple[Document, float]]:
        # 간단한 코사인 유사도 계산
        results = []
        for doc_id, emb in self.embeddings.items():
            dot = sum(a * b for a, b in zip(query_embedding, emb))
            norm_q = sum(x ** 2 for x in query_embedding) ** 0.5
            norm_e = sum(x ** 2 for x in emb) ** 0.5
            if norm_q > 0 and norm_e > 0:
                similarity = dot / (norm_q * norm_e)
                results.append((self.documents[doc_id], similarity))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

    def delete(self, doc_ids: List[str]) -> bool:
        for doc_id in doc_ids:
            self.documents.pop(doc_id, None)
            self.embeddings.pop(doc_id, None)
        return True

    def clear(self) -> bool:
        self.documents.clear()
        self.embeddings.clear()
        return True
