import streamlit as st
from google import genai
from google.genai import types
import tools


# =====================================
# 1. 웹페이지 기본 설정 및 도서관 테마 CSS
# =====================================

st.set_page_config(
    page_title="부평고등학교 도서관 AI 사서",
    page_icon="📖",
    layout="centered"
)

# 학교 도서관 느낌을 주는 커스텀 CSS
st.markdown("""
    <style>
    /* 전체 배경: 따뜻한 미색 (오래된 책 종이 느낌) */
    .stApp {
        background-color: #F9F6F0;
        color: #2B2B2B;
    }
    
    /* 사이드바: 아늑한 딥그린 & 베이지 톤 */
    [data-testid="stSidebar"] {
        background-color: #EFECE6;
        border-right: 2px solid #D9D2C5;
    }
    
    /* 상단 타이틀 배너 */
    .library-banner {
        background: linear-gradient(135deg, #2C4A3E 0%, #3E6656 100%);
        padding: 2rem;
        border-radius: 15px;
        color: #F9F6F0;
        text-align: center;
        box-shadow: 0 4px 12px rgba(44, 74, 62, 0.15);
        margin-bottom: 1.5rem;
        border-bottom: 5px solid #8C6A4A; /* 나무 책장 포인트 */
    }
    .library-banner h1 {
        color: #F9F6F0 !important;
        margin: 0;
        font-size: 2rem;
        font-weight: 700;
    }
    .library-banner p {
        color: #E2DDD5;
        margin-top: 0.5rem;
        font-size: 1rem;
    }

    /* 채팅 말풍선 스타일 */
    [data-testid="stChatMessage"] {
        background-color: #FFFFFF;
        border: 1px solid #E5DFD3;
        border-radius: 12px;
        padding: 1rem;
        box-shadow: 0 2px 5px rgba(0,0,0,0.03);
    }

    /* 버튼 스타일 (우드 & 딥그린) */
    .stButton > button {
        border-radius: 8px;
        border: 1px solid #2C4A3E;
        color: #2C4A3E;
        background-color: #FFFFFF;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background-color: #2C4A3E;
        color: #FFFFFF;
    }
    </style>
""", unsafe_allow_html=True)

# 도서관 배너 출력
st.markdown("""
    <div class="library-banner">
        <h1>📖 부평고등학교 도서관</h1>
        <p>당신의 꿈과 호기심에 딱 맞는 책을 찾아드리는 AI 사서입니다.</p>
    </div>
""", unsafe_allow_html=True)


# =====================================
# 2. AI가 사용할 도구 4개
# =====================================

MY_TOOLS = [
    tools.search_school_books,
    tools.search_external_books,
    tools.get_book_info,
    tools.check_school_library
]


# =====================================
# 3. AI 사서 업무 매뉴얼(SOP)
# =====================================

SYSTEM_PROMPT = """
너는 고등학교 도서관 AI 사서야.

학생의 관심 분야와 진로를 분석하고
우리 학교 도서관에 있는 책을 추천해.

[업무 절차]
1. 학생의 질문과 관심 분야를 분석한다.
2. 관련 검색어를 3~5개 생각한다.
3. 학교 도서 검색 도구를 사용한다.
4. 검색 결과가 부족하면 다른 검색어로 다시 검색한다.
5. 필요한 경우 외부 도서 검색 도구와 ISBN 정보 조회 도구를 사용한다.
6. 외부에서 찾은 책은 반드시 학교 소장 여부를 확인한다.
7. 학생에게 적합한 책을 최대 5권 추천한다.
8. 추천한 책을 바탕으로 탐구 보고서 주제와 개요를 추천해준다.

[업무 규칙]
- 일반적인 인사에는 자연스럽게 답변한다.
- 질문에 필요한 도구만 선택해서 사용한다.
- 검색 결과에 없는 책은 추천하지 않는다.
- 도서명, 저자, ISBN을 만들어내지 않는다.
- 책 내용이 확인되지 않았다면 표시한다.
- 검색 결과가 없다면 솔직하게 알려준다.
- API 오류가 발생하면 학생에게 알려준다.
- 학교 소장 여부와 대출 가능 여부를 구분한다.
- 고등학생이 이해하기 쉽게 설명한다.

[도서 추천 형식]
---
**📚 도서명:** 
- **저자:** 
- **ISBN:** 
- **추천 이유:** 
- **학교 소장 확인 여부:** 
"""


# =====================================
# 4. 대화 기록 저장 공간 준비
# =====================================

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "어서 오세요, 부평고등학교 도서관입니다. 😊\n\n"
                "요즘 관심 있는 분야나 진로, 혹은 읽고 싶은 책의 분위기가 있나요? "
                "편하게 말씀해 주시면 서가에서 딱 맞는 책을 찾아드릴게요!"
            )
        }
    ]


# =====================================
# 5. 사이드바 (사서 데스크 설정)
# =====================================

with st.sidebar:
    st.markdown("### 🪑 사서 데스크 설정")
    st.caption("도서관 시스템을 이용하려면 아래 인증키를 입력해 주세요.")

    gemini_key = st.text_input("Gemini API 인증키", type="password")
    library_key = st.text_input("도서관 API 인증키", type="password")

    connect_button = st.button("🔌 AI 사서 연결하기", use_container_width=True)

    st.divider()

    st.markdown("### 🗂️ 도서관 검색 시스템")
    st.markdown("""
    - 📘 **학교 서가 검색**
    - 🔍 **외부 도서 통합 검색**
    - 📖 **ISBN 상세 정보 조회**
    - ✅ **실시간 소장 여부 확인**
    """)

    st.divider()

    reset_button = st.button("🔄 새로운 상담 시작하기", use_container_width=True)


# =====================================
# 6. Gemini와 도구 연결하기
# =====================================

if connect_button:
    if not gemini_key or not library_key:
        st.sidebar.warning("두 개의 API 인증키를 모두 입력해 주세요.")
    else:
        try:
            client = genai.Client(api_key=gemini_key.strip())
            chat = client.chats.create(
                model="gemini-2.5-flash",
                config=types.GenerateContentConfig(
                    tools=MY_TOOLS,
                    system_instruction=SYSTEM_PROMPT
                )
            )

            if "client" in st.session_state:
                st.session_state.client.close()

            st.session_state.client = client
            st.session_state.chat = chat
            st.session_state.library_key = library_key.strip()
            st.session_state.messages = [
                {
                    "role": "assistant",
                    "content": "사서 데스크 연결이 완료되었습니다! 📚 오늘 어떤 책을 찾아드릴까요?"
                }
            ]
        except Exception:
            st.sidebar.error("AI 사서 연결에 실패했습니다.")


# =====================================
# 7. 연결 상태 표시
# =====================================

if "chat" in st.session_state:
    st.sidebar.success("🟢 사서 선생님 대기 중")
else:
    st.sidebar.info("⚪ 상단에서 AI 사서를 연결해 주세요.")


# =====================================
# 8. 새로운 대화 시작하기
# =====================================

if reset_button:
    if "client" in st.session_state:
        st.session_state.chat = st.session_state.client.chats.create(
            model="gemini-2.5-flash",
            config=types.GenerateContentConfig(
                tools=MY_TOOLS,
                system_instruction=SYSTEM_PROMPT
            )
        )
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "책상을 깔끔하게 정리했어요. 새로운 도서 상담을 시작해 볼까요? 😊"
            }
        ]


# =====================================
# 9. 이전 대화 기록 출력 (아바타 적용)
# =====================================

for message in st.session_state.messages:
    avatar_icon = "👩‍🏫" if message["role"] == "assistant" else "🧑‍🎓"
    with st.chat_message(message["role"], avatar=avatar_icon):
        st.markdown(message["content"])


# =====================================
# 10. 추천 질문 버튼 (아직 대화가 길지 않을 때 표시)
# =====================================

quick_question = None
if "chat" in st.session_state and len(st.session_state.messages) <= 1:
    st.markdown("<br>", unsafe_allow_html=True)
    st.caption("💡 이런 질문으로 시작해 보세요:")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("💻 AI/코딩 진로 책", use_container_width=True):
            quick_question = "인공지능이나 소프트웨어 개발자가 되고 싶어. 고등학생이 읽기 좋은 책 추천해 줘."
    with col2:
        if st.button("🧬 의학/생명과학 책", use_container_width=True):
            quick_question = "생명과학이나 의학 분야에 관심이 있어. 학교 도서관에 있는 책 추천해 줘."
    with col3:
        if st.button("🧠 심리학 입문서", use_container_width=True):
            quick_question = "사람의 마음에 관심이 많아. 가볍게 읽을 수 있는 심리학 책 있을까?"


# =====================================
# 11. 학생 질문 입력 및 전달
# =====================================

chat_input_val = st.chat_input(
    "관심 분야, 진로, 혹은 읽고 싶은 책 주제를 적어주세요...",
    disabled="chat" not in st.session_state
)

question = quick_question if quick_question else chat_input_val

if question:
    # 학생 질문 저장 및 출력
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user", avatar="🧑‍🎓"):
        st.write(question)

    # AI 사서 답변 영역
    with st.chat_message("assistant", avatar="👩‍🏫"):
        with st.spinner("서가에서 알맞은 책을 찾고 있습니다... 📖"):
            try:
                tools.API_KEY = st.session_state.library_key
                response = st.session_state.chat.send_message(question)
                answer = response.text or "답변을 생성하지 못했습니다."

                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})

            except Exception as e:
                st.error("책을 찾는 도중 문제가 발생했습니다.")
                st.write("오류 종류:", type(e).__name__)

                if "client has been closed" in str(e):
                    st.warning("연결이 종료되었습니다. 사이드바에서 AI 사서를 다시 연결해 주세요.")
                else:
                    st.info("인증키, 모델, API 사용 한도, 네트워크 상태를 확인해 주세요.")