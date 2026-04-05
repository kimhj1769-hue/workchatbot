"""
WorkChatBot Backend Package
하네스 구조 기반 AI 챗봇 백엔드
"""

__version__ = "1.0.0"
__author__ = "WorkChatBot Team"

# 핵심 모듈 임포트
from .core import (
    Config,
    DIContainer,
    Document,
    SearchResult,
    ChatMessage,
    StorageProvider,
    EmbeddingModel,
    VectorDB,
    WebSearch,
    ChatModel,
)

__all__ = [
    "Config",
    "DIContainer",
    "Document",
    "SearchResult",
    "ChatMessage",
    "StorageProvider",
    "EmbeddingModel",
    "VectorDB",
    "WebSearch",
    "ChatModel",
]
