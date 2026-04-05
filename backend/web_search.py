"""
웹 검색 구현: Tavily, Serper, etc.
"""

import logging
from datetime import datetime
from typing import Optional

from .core import WebSearch, SearchResult

logger = logging.getLogger(__name__)


class TavilySearch(WebSearch):
    """Tavily 웹 검색"""

    def __init__(self, api_key: str):
        try:
            from tavily import TavilyClient

            self.client = TavilyClient(api_key=api_key)
            self.api_key = api_key
            logger.info("✓ Tavily search initialized")

        except ImportError:
            logger.error("tavily-python not installed")
            self.client = None

    async def search(self, query: str, max_results: int = 5) -> SearchResult:
        """웹 검색"""
        if not self.client:
            logger.warning("Tavily not available")
            return SearchResult(
                query=query,
                results=[],
                source="tavily",
                timestamp=datetime.now(),
            )

        try:
            response = self.client.search(query=query, max_results=max_results)

            results = []
            for item in response.get("results", []):
                results.append(
                    {
                        "title": item.get("title", ""),
                        "url": item.get("url", ""),
                        "content": item.get("content", ""),
                    }
                )

            logger.info(f"✓ Tavily search: {query} ({len(results)} results)")

            return SearchResult(
                query=query,
                results=results,
                source="tavily",
                timestamp=datetime.now(),
            )

        except Exception as e:
            logger.error(f"Tavily search failed: {e}")
            return SearchResult(
                query=query,
                results=[],
                source="tavily",
                timestamp=datetime.now(),
            )

    async def is_available(self) -> bool:
        """API 가용성 확인"""
        return self.client is not None


class MockWebSearch(WebSearch):
    """테스트용 Mock 웹 검색"""

    async def search(self, query: str, max_results: int = 5) -> SearchResult:
        """더미 검색 결과"""
        return SearchResult(
            query=query,
            results=[
                {
                    "title": f"Mock Result 1: {query}",
                    "url": "https://example.com/1",
                    "content": "This is a mock search result.",
                },
                {
                    "title": f"Mock Result 2: {query}",
                    "url": "https://example.com/2",
                    "content": "Another mock search result.",
                },
            ],
            source="mock",
            timestamp=datetime.now(),
        )

    async def is_available(self) -> bool:
        return True
