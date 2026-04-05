"""
Claude AI 챗봇 구현
"""

import logging
from typing import List, Optional

from .core import ChatModel, ChatMessage, VectorDB, WebSearch, EmbeddingModel

logger = logging.getLogger(__name__)


class ClaudeChatbot(ChatModel):
    """Claude AI 기반 챗봇"""

    def __init__(
        self,
        api_key: str,
        vector_db: VectorDB,
        embedding_model: EmbeddingModel,
        web_search: Optional[WebSearch] = None,
        model: str = "claude-opus-4-6",
    ):
        try:
            from anthropic import Anthropic

            self.client = Anthropic(api_key=api_key)
            self.model = model
            self.vector_db = vector_db
            self.embedding_model = embedding_model
            self.web_search = web_search

            logger.info(f"✓ Claude chatbot initialized (model={model})")

        except ImportError:
            logger.error("anthropic not installed")
            self.client = None

    async def generate(
        self,
        messages: List[ChatMessage],
        context: Optional[str] = None,
        max_tokens: int = 2000,
    ) -> str:
        """응답 생성"""
        if not self.client:
            logger.warning("Claude not available")
            return "Claude API is not configured."

        try:
            # 마지막 사용자 메시지로 벡터 검색
            user_messages = [m for m in messages if m.role == "user"]
            if user_messages:
                last_user_msg = user_messages[-1].content
                query_embedding = self.embedding_model.embed(last_user_msg)
                search_results = self.vector_db.search(query_embedding, top_k=3)

                context_text = ""
                if search_results:
                    context_text = "다음은 관련 자료입니다:\n\n"
                    for doc, similarity in search_results:
                        context_text += f"[{similarity:.2f}] {doc.filename}:\n{doc.content[:500]}\n\n"
            else:
                context_text = ""

            # Claude에 전송할 메시지 구성
            api_messages = []
            for msg in messages:
                api_messages.append({"role": msg.role, "content": msg.content})

            # 컨텍스트 추가
            system_prompt = "You are a helpful assistant analyzing documents."
            if context:
                system_prompt += f"\n\nAdditional context:\n{context}"
            if context_text:
                system_prompt += f"\n\nRelated documents:\n{context_text}"

            # Claude API 호출
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=api_messages,
            )

            reply = response.content[0].text
            logger.info(f"✓ Generated response ({len(reply)} chars)")

            return reply

        except Exception as e:
            logger.error(f"Failed to generate response: {e}")
            return f"Error: {str(e)}"

    async def stream_generate(
        self,
        messages: List[ChatMessage],
        context: Optional[str] = None,
    ):
        """스트리밍 응답"""
        if not self.client:
            logger.warning("Claude not available")
            yield "Claude API is not configured."
            return

        try:
            # 벡터 검색
            user_messages = [m for m in messages if m.role == "user"]
            context_text = ""
            if user_messages:
                last_user_msg = user_messages[-1].content
                query_embedding = self.embedding_model.embed(last_user_msg)
                search_results = self.vector_db.search(query_embedding, top_k=3)

                if search_results:
                    context_text = "다음은 관련 자료입니다:\n\n"
                    for doc, similarity in search_results:
                        context_text += f"[{similarity:.2f}] {doc.filename}:\n{doc.content[:500]}\n\n"

            # API 메시지 구성
            api_messages = []
            for msg in messages:
                api_messages.append({"role": msg.role, "content": msg.content})

            system_prompt = "You are a helpful assistant analyzing documents."
            if context:
                system_prompt += f"\n\nAdditional context:\n{context}"
            if context_text:
                system_prompt += f"\n\nRelated documents:\n{context_text}"

            # 스트리밍 응답
            with self.client.messages.stream(
                model=self.model,
                max_tokens=2000,
                system=system_prompt,
                messages=api_messages,
            ) as stream:
                for text in stream.text_stream:
                    yield text

        except Exception as e:
            logger.error(f"Stream generation failed: {e}")
            yield f"Error: {str(e)}"


class MockChatbot(ChatModel):
    """테스트용 Mock 챗봇"""

    async def generate(
        self,
        messages: List[ChatMessage],
        context: Optional[str] = None,
        max_tokens: int = 2000,
    ) -> str:
        """더미 응답"""
        return "This is a mock response to your query."

    async def stream_generate(
        self,
        messages: List[ChatMessage],
        context: Optional[str] = None,
    ):
        """스트리밍 더미 응답"""
        response = "This is a mock streaming response. "
        for word in response.split():
            yield word + " "
