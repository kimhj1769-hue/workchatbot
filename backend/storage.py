"""
스토리지 구현체: OneDrive, Local, etc.
"""

import os
import asyncio
import logging
from pathlib import Path
from typing import List, Dict
from datetime import datetime
import aiofiles

from .core import StorageProvider, Document

logger = logging.getLogger(__name__)


class LocalFileStorage(StorageProvider):
    """로컬 파일 스토리지 (개발/테스트용)"""

    def __init__(self, base_path: str = "./data"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        self.connected = False

    async def connect(self) -> bool:
        """연결 (로컬은 항상 성공)"""
        self.connected = True
        logger.info(f"✓ Connected to local storage: {self.base_path}")
        return True

    async def list_files(self, folder: str = "/") -> List[str]:
        """파일 목록"""
        if not self.connected:
            await self.connect()

        folder_path = self.base_path / folder.lstrip("/")
        files = []

        if folder_path.exists():
            for item in folder_path.rglob("*"):
                if item.is_file():
                    rel_path = item.relative_to(self.base_path)
                    files.append(str(rel_path))

        logger.info(f"Found {len(files)} files in {folder}")
        return files

    async def download_file(self, file_path: str) -> bytes:
        """파일 다운로드"""
        full_path = self.base_path / file_path.lstrip("/")

        if not full_path.exists():
            logger.warning(f"File not found: {full_path}")
            return b""

        async with aiofiles.open(full_path, "rb") as f:
            content = await f.read()
            logger.debug(f"Downloaded: {file_path} ({len(content)} bytes)")
            return content

    async def upload_file(self, file_path: str, content: bytes) -> bool:
        """파일 업로드"""
        full_path = self.base_path / file_path.lstrip("/")
        full_path.parent.mkdir(parents=True, exist_ok=True)

        async with aiofiles.open(full_path, "wb") as f:
            await f.write(content)
            logger.info(f"Uploaded: {file_path} ({len(content)} bytes)")
        return True

    async def sync(self) -> Dict[str, int]:
        """전체 동기화 (로컬은 항상 최신)"""
        files = await self.list_files()
        return {
            "added": len(files),
            "modified": 0,
            "deleted": 0,
        }


class OneDriveStorage(StorageProvider):
    """OneDrive 스토리지"""

    def __init__(self, client_id: str, client_secret: str, tenant: str = "common"):
        self.client_id = client_id
        self.client_secret = client_secret
        self.tenant = tenant
        self.connected = False
        self.token = None
        # TODO: microsoft-graph-python-sdk 초기화

    async def connect(self) -> bool:
        """OneDrive 연결"""
        try:
            # OAuth 2.0 인증
            # token = await self._get_access_token()
            # if token:
            #     self.token = token
            #     self.connected = True
            #     logger.info("✓ Connected to OneDrive")
            #     return True
            logger.warning("OneDrive not configured yet (Phase 1)")
            return False
        except Exception as e:
            logger.error(f"OneDrive connection failed: {e}")
            return False

    async def list_files(self, folder: str = "/") -> List[str]:
        """OneDrive 파일 목록"""
        if not self.connected:
            return []
        # TODO: Microsoft Graph API 호출
        return []

    async def download_file(self, file_path: str) -> bytes:
        """OneDrive 파일 다운로드"""
        if not self.connected:
            return b""
        # TODO: Microsoft Graph API 호출
        return b""

    async def upload_file(self, file_path: str, content: bytes) -> bool:
        """OneDrive 파일 업로드"""
        if not self.connected:
            return False
        # TODO: Microsoft Graph API 호출
        return True

    async def sync(self) -> Dict[str, int]:
        """OneDrive 전체 동기화"""
        if not self.connected:
            return {"added": 0, "modified": 0, "deleted": 0}

        # TODO: 델타 동기화 구현
        return {"added": 0, "modified": 0, "deleted": 0}

    async def _get_access_token(self) -> str:
        """OAuth 토큰 획득"""
        # TODO: Microsoft OAuth 2.0 구현
        pass
