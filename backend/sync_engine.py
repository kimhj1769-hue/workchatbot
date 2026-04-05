"""
동기화 엔진: 주기적으로 스토리지와 벡터 DB 동기화
"""

import logging
from typing import Dict, List
from datetime import datetime

from .core import (
    StorageProvider,
    VectorDB,
    EmbeddingModel,
    DocumentParserFactory,
)

logger = logging.getLogger(__name__)


class SyncEngine:
    """스토리지 ↔ 벡터 DB 동기화"""

    def __init__(
        self,
        storage: StorageProvider,
        vector_db: VectorDB,
        embedding_model: EmbeddingModel,
    ):
        self.storage = storage
        self.vector_db = vector_db
        self.embedding_model = embedding_model
        self.parser_factory = DocumentParserFactory()
        self.synced_files: Dict[str, str] = {}  # {file_path: file_hash}

    async def sync(self) -> Dict[str, int]:
        """전체 동기화"""
        logger.info("🔄 Starting sync...")

        try:
            # 1. 스토리지에서 파일 목록 조회
            files = await self.storage.list_files()
            logger.info(f"Found {len(files)} files in storage")

            # 2. 지원 형식 파일만 필터링
            supported_files = [
                f
                for f in files
                if any(f.endswith(ext) for ext in self.parser_factory.supported_formats())
            ]
            logger.info(f"Supported: {len(supported_files)} files")

            # 3. 파일 다운로드 및 파싱
            documents_to_add = []
            embeddings_to_add = []

            for file_path in supported_files:
                try:
                    # 파일 다운로드
                    content = await self.storage.download_file(file_path)
                    if not content:
                        logger.warning(f"Empty file: {file_path}")
                        continue

                    # 파싱
                    doc = self.parser_factory.parse(file_path, content)
                    if not doc:
                        logger.warning(f"Parse failed: {file_path}")
                        continue

                    # 임베딩
                    embedding = self.embedding_model.embed(doc.content)
                    if not embedding:
                        logger.warning(f"Embedding failed: {file_path}")
                        continue

                    documents_to_add.append(doc)
                    embeddings_to_add.append(embedding)
                    logger.debug(f"✓ Parsed and embedded: {file_path}")

                except Exception as e:
                    logger.error(f"Error processing {file_path}: {e}")
                    continue

            # 4. 벡터 DB에 추가
            if documents_to_add:
                success = self.vector_db.add(documents_to_add, embeddings_to_add)
                if success:
                    logger.info(f"✓ Added {len(documents_to_add)} documents to vector DB")
                    return {
                        "added": len(documents_to_add),
                        "modified": 0,
                        "deleted": 0,
                    }
                else:
                    logger.error("Failed to add documents to vector DB")
                    return {"added": 0, "modified": 0, "deleted": 0}
            else:
                logger.warning("No documents to add")
                return {"added": 0, "modified": 0, "deleted": 0}

        except Exception as e:
            logger.error(f"Sync failed: {e}")
            return {"added": 0, "modified": 0, "deleted": 0}

    async def incremental_sync(self) -> Dict[str, int]:
        """증분 동기화 (향후 구현)"""
        # TODO: 델타 동기화 구현
        return await self.sync()
