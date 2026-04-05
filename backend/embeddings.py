"""
임베딩 모델: OpenAI, HuggingFace, etc.
"""

import logging
from typing import List

from .core import EmbeddingModel

logger = logging.getLogger(__name__)


class HuggingFaceEmbedding(EmbeddingModel):
    """HuggingFace Sentence Transformers 기반 임베딩"""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        try:
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer(model_name)
            self.model_name = model_name
            logger.info(f"✓ Loaded HuggingFace model: {model_name}")
        except ImportError:
            logger.error("sentence-transformers not installed")
            self.model = None

    def embed(self, text: str) -> List[float]:
        """단일 텍스트 임베딩"""
        if not self.model:
            return []

        embedding = self.model.encode(text, convert_to_tensor=False)
        return embedding.tolist()

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """배치 임베딩"""
        if not self.model:
            return []

        embeddings = self.model.encode(texts, convert_to_tensor=False)
        return [emb.tolist() for emb in embeddings]

    def dimension(self) -> int:
        """벡터 차원"""
        if not self.model:
            return 0
        return self.model.get_sentence_embedding_dimension()


class OpenAIEmbedding(EmbeddingModel):
    """OpenAI Embedding API"""

    def __init__(self, api_key: str, model: str = "text-embedding-3-small"):
        try:
            from openai import OpenAI

            self.client = OpenAI(api_key=api_key)
            self.model_name = model
            self._dim = 1536 if "3-small" in model else 3072
            logger.info(f"✓ Initialized OpenAI embedding: {model}")
        except ImportError:
            logger.error("openai not installed")
            self.client = None

    def embed(self, text: str) -> List[float]:
        """단일 텍스트 임베딩"""
        if not self.client:
            return []

        response = self.client.embeddings.create(
            input=text,
            model=self.model_name,
        )
        return response.data[0].embedding

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """배치 임베딩"""
        if not self.client:
            return []

        response = self.client.embeddings.create(
            input=texts,
            model=self.model_name,
        )
        return [item.embedding for item in response.data]

    def dimension(self) -> int:
        """벡터 차원"""
        return self._dim


class MockEmbedding(EmbeddingModel):
    """테스트용 Mock 임베딩"""

    def __init__(self, dim: int = 384):
        self.dim = dim
        logger.info(f"✓ Mock embedding model (dimension={dim})")

    def embed(self, text: str) -> List[float]:
        """더미 임베딩"""
        import hashlib

        hash_obj = hashlib.md5(text.encode())
        hash_int = int(hash_obj.hexdigest(), 16)
        import random

        random.seed(hash_int)
        return [random.random() for _ in range(self.dim)]

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """배치 더미 임베딩"""
        return [self.embed(text) for text in texts]

    def dimension(self) -> int:
        """벡터 차원"""
        return self.dim
