"""
WorkChatBot Streamlit 프론트엔드
"""

import streamlit as st
import requests
import logging
from datetime import datetime

# 로깅
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# 페이지 설정
# ============================================================================

st.set_page_config(
    page_title="WorkChatBot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# CSS 다크테마
st.markdown(
    """
<style>
    body {
        background-color: #1e1e1e;
        color: #ffffff;
    }
    .stChatMessage {
        background-color: #2d2d2d;
        border-radius: 8px;
        padding: 12px;
    }
    .stButton>button {
        background-color: #0066cc;
        color: white;
        border-radius: 6px;
        width: 100%;
    }
    .stButton>button:hover {
        background-color: #004499;
    }
</style>
""",
    unsafe_allow_html=True,
)

# ============================================================================
# API 클라이언트
# ============================================================================


class WorkChatBotAPI:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url

    def chat(self, messages: list, context: str = None) -> str:
        """챗 API 호출"""
        try:
            response = requests.post(
                f"{self.base_url}/chat",
                json={"messages": messages, "context": context},
                timeout=30,
            )
            response.raise_for_status()
            return response.json()["reply"]
        except Exception as e:
            return f"Error: {str(e)}"

    def sync(self) -> dict:
        """동기화 API 호출"""
        try:
            response = requests.post(f"{self.base_url}/sync", timeout=60)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def status(self) -> dict:
        """상태 조회"""
        try:
            response = requests.get(f"{self.base_url}/status", timeout=5)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}


# ============================================================================
# 세션 상태 초기화
# ============================================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "api_url" not in st.session_state:
    st.session_state.api_url = "http://localhost:8000"

if "api" not in st.session_state:
    st.session_state.api = WorkChatBotAPI(st.session_state.api_url)

# ============================================================================
# 사이드바
# ============================================================================

with st.sidebar:
    st.title("⚙️ 설정")

    # API 설정
    st.subheader("API 설정")
    api_url = st.text_input(
        "API URL",
        value=st.session_state.api_url,
        help="WorkChatBot 백엔드 주소",
    )

    if api_url != st.session_state.api_url:
        st.session_state.api_url = api_url
        st.session_state.api = WorkChatBotAPI(api_url)

    # 상태 확인
    st.subheader("서비스 상태")
    if st.button("🔄 상태 조회"):
        status = st.session_state.api.status()
        if "error" not in status:
            st.success("✅ API 연결 성공")
            st.json(status)
        else:
            st.error(f"❌ API 연결 실패: {status['error']}")

    # 동기화
    st.subheader("데이터 동기화")
    if st.button("🔗 지금 동기화"):
        with st.spinner("동기화 중..."):
            result = st.session_state.api.sync()
            if "error" not in result:
                st.success(
                    f"✅ 동기화 완료\n"
                    f"- 추가: {result.get('added', 0)}\n"
                    f"- 수정: {result.get('modified', 0)}\n"
                    f"- 삭제: {result.get('deleted', 0)}"
                )
            else:
                st.error(f"❌ 동기화 실패: {result['error']}")

    # 채팅 초기화
    st.subheader("대화 관리")
    if st.button("🗑️ 대화 초기화"):
        st.session_state.messages = []
        st.success("대화가 초기화되었습니다.")

# ============================================================================
# 메인 페이지
# ============================================================================

st.title("🤖 WorkChatBot")
st.markdown("문서 분석 및 지능형 대화 시스템")

# 탭
tab1, tab2 = st.tabs(["💬 채팅", "📊 정보"])

with tab1:
    # 채팅 히스토리 표시
    chat_container = st.container()

    with chat_container:
        for i, msg in enumerate(st.session_state.messages):
            with st.chat_message(msg["role"]):
                st.write(msg["content"])

    # 채팅 입력
    st.markdown("---")

    col1, col2 = st.columns([0.85, 0.15])

    with col1:
        user_input = st.chat_input(
            "메시지를 입력하세요...",
            key="chat_input",
        )

    with col2:
        send_button = st.button("전송", use_container_width=True)

    # 메시지 전송
    if user_input and (send_button or user_input):
        # 사용자 메시지 추가
        st.session_state.messages.append({"role": "user", "content": user_input})

        with st.chat_message("user"):
            st.write(user_input)

        # API 메시지 형식 변환
        api_messages = [
            {
                "role": msg["role"],
                "content": msg["content"],
            }
            for msg in st.session_state.messages
        ]

        # 어시스턴트 응답
        with st.chat_message("assistant"):
            with st.spinner("응답 생성 중..."):
                reply = st.session_state.api.chat(api_messages)
                st.write(reply)

        # 응답 메시지 저장
        st.session_state.messages.append({"role": "assistant", "content": reply})

        # 페이지 새로고침
        st.rerun()

with tab2:
    st.subheader("📊 시스템 정보")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### API 설정")
        st.code(f"URL: {st.session_state.api_url}", language="bash")

    with col2:
        st.markdown("### 대화 통계")
        st.metric("메시지 수", len(st.session_state.messages))
        st.metric("사용자 메시지", len([m for m in st.session_state.messages if m["role"] == "user"]))

    st.markdown("---")
    st.markdown("### 도움말")
    st.info(
        """
        **WorkChatBot 사용 가이드**

        1. **채팅**: 왼쪽 탭에서 질문을 입력하세요.
        2. **동기화**: 왼쪽 사이드바에서 '지금 동기화' 버튼으로 최신 자료를 로드합니다.
        3. **상태 확인**: '상태 조회' 버튼으로 API 연결 상태를 확인합니다.
        4. **대화 초기화**: '대화 초기화' 버튼으로 이전 대화를 삭제합니다.

        **팁**:
        - 백엔드가 실행 중이어야 합니다.
        - 기본 API URL: `http://localhost:8000`
        - 자료가 동기화되어야 관련 내용을 기반으로 답변합니다.
        """
    )
