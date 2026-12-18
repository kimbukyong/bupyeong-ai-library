import streamlit as st

from google import genai
from google.genai import types

import tools


# =====================================
# 1. 웹페이지 기본 설정 및 다크 도서관 테마
# =====================================

st.set_page_config(
    page_title="우리 학교 AI 사서 | 심야 열람실",
    page_icon="🏛️",
    layout="centered"
)

st.markdown(
    """
    <style>
        /* 전체 배경 및 기본 글자색 강제 지정 */
        html, body, .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stHeader"],
        [data-testid="stBottom"],
        [data-testid="stBottom"] > div {
            background-color: #12100E !important;
            color: #F5EFE6 !important;
        }

        /* 본문·사이드바·캡션·라벨 글자색 고정 */
        .stApp p, .stApp span, .stApp label, .stApp li, .stApp div,
        .stApp h1, .stApp h2, .stApp h3,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] li,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: #F5EFE6 !important;
        }

        /* 사이드바 배경 */
        [data-testid="stSidebar"],
        [data-testid="stSidebar"] > div:first-child {
            background-color: #191512 !important;
            border-right: 1px solid #2E2720 !important;
        }

        /* 사이드바 입력창 */
        [data-testid="stSidebar"] input {
            background-color: #241F1A !important;
            color: #FAF5EC !important;
            border: 1px solid #4A3F33 !important;
            border-radius: 8px !important;
        }

        [data-testid="stSidebar"] input::placeholder {
            color: #9C8E7E !important;
            opacity: 1 !important;
        }

        /* 도서관 헤더 배너 */
        .library-banner {
            background-color: #1E1915 !important;
            border: 1px solid #382F26 !important;
            border-left: 6px solid #7BA38F !important;
            border-radius: 12px !important;
            padding: 18px 22px !important;
            margin-bottom: 18px !important;
        }

        .library-banner-badge {
            display: inline-block;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            color: #C7E8D7 !important;
            background-color: #25382F !important;
            border: 1px solid #3B574A !important;
            padding: 3px 10px;
            border-radius: 999px;
            margin-bottom: 8px;
        }

        .library-title {
            margin: 0 0 6px 0 !important;
            font-size: 1.75rem !important;
            font-weight: 700 !important;
            color: #FAF5EC !important;
        }

        .library-subtitle {
            margin: 0 !important;
            font-size: 0.96rem !important;
            color: #D1C5B4 !important;
        }

        /* 버튼 스타일 (사이드바 버튼 + 추천 질문 버튼) */
        .stButton > button,
        [data-testid="stBaseButton-secondary"] {
            background-color: #262019 !important;
            color: #FAF5EC !important;
            border: 1px solid #4D4033 !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
        }

        .stButton > button p,
        .stButton > button span,
        [data-testid="stBaseButton-secondary"] p,
        [data-testid="stBaseButton-secondary"] span {
            color: #FAF5EC !important;
        }

        .stButton > button:hover,
        [data-testid="stBaseButton-secondary"]:hover {
            background-color: #362D24 !important;
            border-color: #8BB5A0 !important;
            color: #FFFFFF !important;
        }

        /* 채팅 메시지 말풍선 */
        [data-testid="stChatMessage"] {
            background-color: #1C1814 !important;
            border: 1px solid #332B22 !important;
            border-radius: 12px !important;
            padding: 12px 16px !important;
            margin-bottom: 10px !important;
        }

        /* 하단 채팅 입력창 */
        [data-testid="stChatInput"] > div,
        [data-testid="stChatInput"] textarea {
            background-color: #1E1915 !important;
            color: #FAF5EC !important;
            border-color: #463B2F !important;
        }

        [data-testid="stChatInput"] textarea::placeholder {
            color: #9C8E7E !important;
            opacity: 1 !important;
        }

        /* 알림 박스(info, warning, error, success) */
        [data-testid="stAlert"] {
            background-color: #1E1915 !important;
            color: #FAF5EC !important;
            border: 1px solid #3E342A !important;
            border-radius: 10px !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="library-banner">
        <div class="library-banner-badge">SCHOOL LIBRARY REFERENCE DESK</div>
        <h1 class="library-title">🏛️ 우리 학교 AI 사서</h1>
        <p class="library-subtitle">서가 안내부터 진로·관심 분야 맞춤 도서 추천까지 차근차근 도와드립니다.</p>
    </div>
    """,
    unsafe_allow_html=True
)


# =====================================
# 2. AI가 사용할 도구 4개
# =====================================

MY_TOOLS = [
    tools.search_school_books,
    tools.search_external_books,
    tools.get_book_info,
    tools.check_school_library,
]


# =====================================
# 3. AI 사서 업무 매뉴얼(SOP)
# =====================================

SYSTEM_PROMPT = """
너는 따뜻하고 친절한 학교 도서관 AI 사서야.
학생의 관심 분야와 진로를 분석하고, 우리 학교 도서관에 소장된 책을 중심으로 추천해.

[업무 절차]
1. 학생의 질문과 관심 분야를 분석한다.
2. 관련 검색어를 3~5개 생각한다.
3. 학교 도서 검색 도구를 사용한다.
4. 검색 결과가 부족하면 다른 검색어로 다시 검색한다.
5. 필요한 경우 외부 도서 검색 도구와 ISBN 정보 조회 도구를 사용한다.
6. 외부에서 찾은 책은 반드시 학교 소장 여부를 확인한다.
7. 학생에게 적합한 책을 최대 5권 추천한다.

[업무 규칙]
- 일반적인 인사에는 사서답게 따뜻하고 자연스럽게 답변한다.
- 질문에 필요한 도구만 선택해서 사용한다.
- 학교에 등록된 책만 추천한다.
- 검색 결과에 없는 책은 추천하지 않는다.
- 도서명, 저자, ISBN을 만들어내지 않는다.
- 책 내용이 확인되지 않았다면 반드시 표시한다.
- 검색 결과가 없다면 솔직하게 알려준다.
- API 오류가 발생하면 학생에게 알기 쉽게 알려준다.
- 학교 소장 여부와 대출 가능 여부를 구분한다.
- 누구나 쉽게 이해할 수 있도록 친절하고 명확하게 설명한다.

[도서 추천 형식]
도서명:
저자:
ISBN:
추천 이유:
학교 소장 확인 여부:
"""


# =====================================
# 4. 대화 기록 저장 공간 준비
# =====================================

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "안녕하세요, 열람실에 오신 것을 환영합니다! 📚\n\n"
                "관심 있는 주제나 꿈꾸는 직업, 혹은 요즘 끌리는 분위기를 알려주시면 "
                "우리 학교 서가에서 딱 맞는 책을 찾아드릴게요."
            )
        }
    ]


# =====================================
# 5. 사이드바 만들기 (서가 & 데스크 설정)
# =====================================

with st.sidebar:
    st.header("🗂️ 사서 데스크 설정")

    gemini_key = st.text_input(
        "Gemini API 인증키",
        type="password",
        placeholder="AIza..."
    )

    library_key = st.text_input(
        "도서관 API 인증키",
        type="password",
        placeholder="도서관 API 키 입력"
    )

    connect_button = st.button(
        "🔑 AI 사서 연결하기",
        use_container_width=True
    )

    st.divider()

    st.subheader("📚 열람 지원 도구")
    st.caption("AI 사서가 상황에 맞게 아래 도구를 활용합니다.")
    st.markdown(
        """
        * 📘 **학교 도서 검색** — 우리 학교 서가 조회
        * 🔍 **외부 도서 검색** — 신규·연계 도서 탐색
        * 📖 **ISBN 정보 조회** — 서지·출판 정보 확인
        * ✅ **학교 소장 확인** — 교내 비치 여부 대조
        """
    )

    st.divider()

    reset_button = st.button(
        "🔄 새 열람 상담 시작",
        use_container_width=True
    )


# =====================================
# 6. Gemini와 도구 연결하기
# =====================================

if connect_button:
    if not gemini_key or not library_key:
        st.warning("Gemini API 인증키와 도서관 API 인증키를 모두 입력해 주세요.")
    else:
        try:
            client = genai.Client(
                api_key=gemini_key.strip()
            )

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
                    "content": (
                        "사서 데스크 연결이 완료되었습니다! 🏛️\n"
                        "어떤 책을 찾고 계신가요? 관심 분야나 진로를 편하게 말씀해 주세요."
                    )
                }
            ]

        except Exception:
            st.error("AI 사서 연결에 실패했습니다. 인증키를 다시 확인해 주세요.")


# =====================================
# 7. 연결 상태 표시
# =====================================

if "chat" in st.session_state:
    st.sidebar.success("🟢 열람실 사서 대기 중")
else:
    st.sidebar.info("⚪ 왼쪽에서 API 인증키를 입력해 연결해 주세요.")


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
                "content": "새 열람 상담을 시작합니다! 📖 오늘은 어떤 주제의 책을 찾아볼까요?"
            }
        ]


# =====================================
# 9. 추천 질문 칩 (첫 방문 시 빠른 탐색)
# =====================================

sample_prompt = None
if len(st.session_state.messages) == 1:
    st.caption("💡 이런 식으로 물어보세요:")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🔬 과학·실험 진로 책", use_container_width=True, disabled="chat" not in st.session_state):
            sample_prompt = "과학자나 연구원이 되는 데 도움이 될 만한 교내 도서를 추천해 주세요."
    with col2:
        if st.button("🌱 환경·기후 에세이", use_container_width=True, disabled="chat" not in st.session_state):
            sample_prompt = "환경과 기후 변화에 대해 쉽게 읽을 수 있는 책을 찾고 있어요."
    with col3:
        if st.button("✍️ 글쓰기·인문 입문", use_container_width=True, disabled="chat" not in st.session_state):
            sample_prompt = "생각을 정리하고 글쓰기 실력을 키우는 데 좋은 책을 추천해 주세요."


# =====================================
# 10. 이전 대화 기록 출력
# =====================================

AVATAR_MAP = {
    "assistant": "🏛️",
    "user": "🎓",
}

for message in st.session_state.messages:
    role = message["role"]
    with st.chat_message(role, avatar=AVATAR_MAP.get(role)):
        st.markdown(message["content"])


# =====================================
# 11. 학생 질문 입력
# =====================================

typed_question = st.chat_input(
    "관심 분야, 진로, 혹은 찾고 싶은 책 주제를 입력해 주세요.",
    disabled="chat" not in st.session_state
)

question = typed_question or sample_prompt


# =====================================
# 12. AI 사서에게 질문 전달
# =====================================

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user", avatar="🎓"):
        st.write(question)

    with st.chat_message("assistant", avatar="🏛️"):
        with st.spinner("서가에서 알맞은 책을 찾고 있습니다..."):
            try:
                tools.API_KEY = st.session_state.library_key

                response = st.session_state.chat.send_message(
                    question
                )

                answer = response.text
                if not answer:
                    answer = "답변을 생성하지 못했습니다."

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:
                st.error("AI 사서 응답 처리 중 오류가 발생했습니다.")
                st.write("오류 종류:", type(e).__name__)

                if "client has been closed" in str(e):
                    st.warning(
                        "연결이 종료되었습니다. "
                        "사서 데스크에서 AI 사서를 다시 연결해 주세요."
                    )
                else:
                    st.info(
                        "인증키, 모델, API 사용 한도, "
                        "네트워크 상태를 확인해 주세요."
                    )