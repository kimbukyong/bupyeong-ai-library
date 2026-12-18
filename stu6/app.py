
import streamlit as st

from google import genai
from google.genai import types

import tools


# =====================================
# 1. 웹페이지 기본 설정
# =====================================

st.set_page_config(
    page_title="우리 학교 AI 사서",
    page_icon="🌿",
    layout="centered"
)


# =====================================
# 2. 자연 친화적인 디자인 CSS
# =====================================

st.markdown("""
<style>

/* ===== 움직이는 자연 배경 ===== */

@keyframes forestFlow {
    0% {
        background-position: 0% 50%;
    }
    50% {
        background-position: 100% 50%;
    }
    100% {
        background-position: 0% 50%;
    }
}

.stApp {
    background: linear-gradient(
        120deg,
        #e9f0e5,
        #f5f3e9,
        #dce9dc,
        #f4f0e5,
        #e6eee3
    );

    background-size: 300% 300%;
    animation: forestFlow 24s ease infinite;

    color: #293d2e;
}


/* 배경 위 콘텐츠 */
[data-testid="stAppViewContainer"] {
    background: transparent;
    position: relative;
    z-index: 1;
}


/* ===== 떨어지는 나뭇잎 ===== */

.floating-leaves {
    position: fixed;
    inset: 0;
    overflow: hidden;
    pointer-events: none;
    z-index: 0;
}

.floating-leaves span {
    position: absolute;
    top: -12vh;

    display: block;

    color: #789875;
    opacity: 0.30;

    font-size: 22px;

    animation: leafFall linear infinite;
}


/* 나뭇잎마다 위치와 속도 다르게 */

.floating-leaves span:nth-child(1) {
    left: 8%;
    animation-duration: 19s;
    animation-delay: -4s;
    font-size: 20px;
}

.floating-leaves span:nth-child(2) {
    left: 22%;
    animation-duration: 25s;
    animation-delay: -12s;
    font-size: 27px;
}

.floating-leaves span:nth-child(3) {
    left: 38%;
    animation-duration: 22s;
    animation-delay: -8s;
    font-size: 17px;
}

.floating-leaves span:nth-child(4) {
    left: 53%;
    animation-duration: 28s;
    animation-delay: -17s;
    font-size: 24px;
}

.floating-leaves span:nth-child(5) {
    left: 69%;
    animation-duration: 21s;
    animation-delay: -10s;
    font-size: 20px;
}

.floating-leaves span:nth-child(6) {
    left: 83%;
    animation-duration: 26s;
    animation-delay: -5s;
    font-size: 28px;
}

.floating-leaves span:nth-child(7) {
    left: 94%;
    animation-duration: 23s;
    animation-delay: -15s;
    font-size: 18px;
}


@keyframes leafFall {
    0% {
        transform: translate3d(0, -10vh, 0) rotate(0deg);
    }

    25% {
        transform: translate3d(35px, 25vh, 0) rotate(90deg);
    }

    50% {
        transform: translate3d(-25px, 50vh, 0) rotate(180deg);
    }

    75% {
        transform: translate3d(35px, 75vh, 0) rotate(270deg);
    }

    100% {
        transform: translate3d(-20px, 115vh, 0) rotate(360deg);
    }
}


/* ===== 기본 글씨 가독성 ===== */

.stApp,
.stApp p,
.stApp label,
.stApp li,
.stApp span {
    color: #293d2e;
}

h1 {
    color: #29432f !important;
    font-weight: 800 !important;
    letter-spacing: -1.5px;
}

h2, h3 {
    color: #385640 !important;
    font-weight: 700 !important;
}

.stCaption {
    color: #536b54 !important;
}


/* ===== 메인 화면 ===== */

.main .block-container {
    max-width: 900px;
    padding-top: 3rem;
    padding-bottom: 3rem;

    position: relative;
    z-index: 1;
}


.library-eyebrow {
    display: inline-block;

    background: #dce9d6;
    color: #385b3d !important;

    padding: 8px 17px;
    border-radius: 30px;

    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;

    margin-bottom: 15px;
}


.leaf-divider {
    height: 2px;

    background: linear-gradient(
        to right,
        transparent,
        #8da98a,
        #c4d3b9,
        transparent
    );

    margin: 25px 0;
}


/* ===== 소개 카드 ===== */

.welcome-card {
    background: rgba(255, 255, 248, 0.94);

    border: 1px solid #cadbc4;
    border-radius: 20px;

    padding: 23px 25px;
    margin: 20px 0 28px;

    box-shadow: 0 5px 20px rgba(53, 79, 53, 0.08);
}

.welcome-card p {
    color: #354b36 !important;
    margin: 0;
    font-size: 15px;
    line-height: 2;
}


/* ===== 사이드바 ===== */

section[data-testid="stSidebar"] {
    background: #e2ebdd;
    border-right: 1px solid #c4d2bd;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: #304735 !important;
}

section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #294831 !important;
}

section[data-testid="stSidebar"] hr {
    border-color: #c5d4be !important;
}


/* ===== 입력창 ===== */

.stTextInput input {
    background: #fffef8 !important;

    color: #293d2e !important;
    caret-color: #385f40;

    border: 1px solid #aebfa7 !important;
    border-radius: 12px !important;
}

.stTextInput input::placeholder {
    color: #71806e !important;
    opacity: 1;
}

.stTextInput input:focus {
    border-color: #648568 !important;

    box-shadow: 0 0 0 2px
        rgba(100, 133, 104, 0.2) !important;
}


/* ===== 채팅 메시지 ===== */

div[data-testid="stChatMessage"] {
    background: #fffef8 !important;

    border: 1px solid #d3dfcd;
    border-radius: 18px;

    padding: 1.2rem;
    margin-bottom: 16px;

    box-shadow: 0 5px 18px
        rgba(50, 75, 48, 0.07);
}


/* 채팅 내용 글씨 */
div[data-testid="stChatMessage"] p,
div[data-testid="stChatMessage"] li,
div[data-testid="stChatMessage"] span {
    color: #304333 !important;
    line-height: 1.9;
}


/* ===== 채팅 입력창 ===== */

div[data-testid="stChatInput"] {
    background: #fffef9 !important;

    border: 1.5px solid #a9bca2 !important;
    border-radius: 18px !important;

    box-shadow: 0 5px 20px
        rgba(52, 79, 52, 0.09);
}

div[data-testid="stChatInput"] textarea {
    color: #293d2e !important;
    caret-color: #385f40 !important;
}

div[data-testid="stChatInput"] textarea::placeholder {
    color: #71806e !important;
    opacity: 1 !important;
}


/* ===== 버튼 ===== */

.stButton > button {
    background: #617f60 !important;
    color: #ffffff !important;

    border: 1px solid #617f60 !important;
    border-radius: 12px !important;

    font-weight: 700;

    padding: 0.65rem 1rem;

    transition: all 0.25s ease;
}

.stButton > button:hover {
    background: #456746 !important;
    border-color: #456746 !important;

    transform: translateY(-2px);
}


/* ===== 안내창 ===== */

div[data-testid="stAlert"] {
    border-radius: 13px;
}


/* ===== 하단 ===== */

.footer {
    text-align: center;

    color: #536d54 !important;
    font-size: 12px;
    font-weight: 600;

    letter-spacing: 2px;

    padding-top: 35px;
    padding-bottom: 15px;
}


/* 애니메이션 줄이기 설정을 사용하는 경우 */
@media (prefers-reduced-motion: reduce) {
    .stApp {
        animation: none;
    }

    .floating-leaves span {
        animation: none;
        display: none;
    }
}


/* 모바일 대응 */
@media (max-width: 600px) {
    .main .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    h1 {
        font-size: 1.9rem !important;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================
# 3. 움직이는 나뭇잎 배경 출력
# =====================================

st.markdown("""
<div class="floating-leaves">
    <span>🍃</span>
    <span>🌿</span>
    <span>🍃</span>
    <span>🍂</span>
    <span>🌿</span>
    <span>🍃</span>
    <span>🍂</span>
</div>
""", unsafe_allow_html=True)


# =====================================
# 4. 메인 화면
# =====================================

st.markdown(
    '<div class="library-eyebrow">'
    'GREEN LIBRARY · SCHOOL AI LIBRARIAN'
    '</div>',
    unsafe_allow_html=True
)

st.title("🌿 우리 학교 AI 사서")

st.caption(
    "책 한 권에서 시작되는 새로운 발견"
)

st.markdown(
    '<div class="leaf-divider"></div>',
    unsafe_allow_html=True
)

st.markdown("""
<div class="welcome-card">
    <p>
        🌱 여러분이 읽었던 책의 제목을 입력해 주세요.<br>
        책의 저자를 찾아내고, 같은 작가가 쓴 새로운 책을 추천해 드립니다.<br>
        책장을 넘기듯 천천히 새로운 이야기를 만나보세요.
    </p>
</div>
""", unsafe_allow_html=True)


# =====================================
# 5. AI가 사용할 도구 4개
# =====================================

MY_TOOLS = [

    tools.search_school_books,

    tools.search_external_books,

    tools.get_book_info,

    tools.check_school_library

]


# =====================================
# 6. AI 사서 업무 매뉴얼(SOP)
# =====================================

SYSTEM_PROMPT = """
너는 고등학교 도서관 AI 사서야.

학생이 입력한 책 제목을 분석하고,
해당 책의 저자가 쓴 다른 책을 소개해 주는 역할을 해.

[업무 절차]

1. 학생이 입력한 책의 제목을 분석한다.

2. 해당 책의 저자와 대략적인 줄거리를 확인한다.

3. 저자가 쓴 다른 책을 3~5개 찾는다.

4. 학교 도서 검색 도구를 사용한다.

5. 검색 결과가 부족하면 다른 검색어로 다시 검색한다.

6. 필요한 경우 외부 도서 검색 도구와
   ISBN 정보 조회 도구를 사용한다.

7. 외부에서 찾은 책은 반드시
   학교 소장 여부를 확인한다.

8. 학생에게 적합한 책을 최대 5권 추천한다.

[업무 규칙]

- 일반적인 인사에는 자연스럽게 답변한다.
- 학생이 책 제목을 입력하도록 안내한다.
- 질문에 필요한 도구만 선택해서 사용한다.
- 학교에 등록된 책만 추천한다.
- 검색 결과에 없는 책은 추천하지 않는다.
- 도서명, 저자, ISBN을 만들어내지 않는다.
- 책 내용이 확인되지 않았다면 표시한다.
- 검색 결과가 없다면 솔직하게 알려준다.
- API 오류가 발생하면 학생에게 알려준다.
- 학교 소장 여부와 대출 가능 여부를 구분한다.
- 고등학생이 이해하기 쉽게 설명한다.
- 차분하고 친절한 말투로 답변한다.

[도서 추천 형식]

도서명:
저자:
ISBN:
추천 이유:
학교 소장 확인 여부:
"""


# =====================================
# 7. 대화 기록 저장 공간 준비
# =====================================

if "messages" not in st.session_state:

    st.session_state.messages = [

        {
            "role": "assistant",
            "content": (
                "안녕하세요! 🌿 우리 학교 AI 사서입니다.\n\n"
                "평소 재미있게 읽었던 책이나 "
                "추천받고 싶은 책의 제목을 입력해 주세요.\n\n"
                "같은 작가가 쓴 새로운 책을 찾아드릴게요."
            )
        }

    ]


# =====================================
# 8. 사이드바 만들기
# =====================================

with st.sidebar:

    st.markdown("## 🌱 AI 사서 설정")

    st.caption("자연과 함께하는 작은 도서관")

    st.divider()

    gemini_key = st.text_input(
        "Gemini API 인증키",
        type="password",
        placeholder="인증키를 입력하세요"
    )

    library_key = st.text_input(
        "도서관 API 인증키",
        type="password",
        placeholder="인증키를 입력하세요"
    )

    connect_button = st.button(
        "🌿 AI 사서 연결하기",
        use_container_width=True
    )

    st.divider()

    st.subheader("📚 사용 가능한 기능")

    st.write("📘 학교 도서 검색")
    st.write("🔍 외부 도서 검색")
    st.write("📖 ISBN 정보 조회")
    st.write("✅ 학교 소장 확인")

    st.divider()

    st.markdown("### 🍃 대화 관리")

    reset_button = st.button(
        "새로운 대화 시작하기",
        use_container_width=True
    )

    st.divider()

    st.caption(
        "A quiet place for books and ideas."
    )


# =====================================
# 9. Gemini와 도구 연결하기
# =====================================

if connect_button:

    if not gemini_key or not library_key:

        st.warning("두 개의 API 인증키를 입력하세요.")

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

            st.session_state.library_key = (
                library_key.strip()
            )

            st.session_state.messages = [

                {
                    "role": "assistant",
                    "content": (
                        "🌿 AI 사서가 준비되었습니다!\n\n"
                        "오늘은 어떤 책을 함께 찾아볼까요?"
                    )
                }

            ]

            st.rerun()

        except Exception:

            st.error("AI 사서 생성에 실패했습니다.")


# =====================================
# 10. 연결 상태 표시
# =====================================

if "chat" in st.session_state:

    st.sidebar.success("🌿 AI 사서 연결 완료")

else:

    st.sidebar.info("🍃 AI 사서를 연결해 주세요.")


# =====================================
# 11. 새로운 대화 시작하기
# =====================================

if reset_button:

    if "client" in st.session_state:

        try:

            st.session_state.chat = (
                st.session_state.client.chats.create(

                    model="gemini-2.5-flash",

                    config=types.GenerateContentConfig(

                        tools=MY_TOOLS,

                        system_instruction=SYSTEM_PROMPT

                    )
                )
            )

            st.session_state.messages = [

                {
                    "role": "assistant",
                    "content": (
                        "🍃 새로운 대화를 시작합니다!\n\n"
                        "추천받고 싶은 책의 제목을 알려주세요."
                    )
                }

            ]

            st.rerun()

        except Exception:

            st.error("새로운 대화를 시작하지 못했습니다.")


# =====================================
# 12. 이전 대화 기록 출력
# =====================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# =====================================
# 13. 학생 질문 입력
# =====================================

question = st.chat_input(

    "📖 추천받고 싶은 책의 제목을 입력해 주세요.",

    disabled="chat" not in st.session_state

)


# =====================================
# 14. AI 사서에게 질문 전달
# =====================================

if question:

    st.session_state.messages.append({

        "role": "user",

        "content": question

    })

    with st.chat_message("user"):

        st.write(question)

    with st.chat_message("assistant"):

        with st.spinner("🌿 어울리는 책을 찾고 있습니다..."):

            try:

                tools.API_KEY = (
                    st.session_state.library_key
                )

                response = (
                    st.session_state.chat.send_message(
                        question
                    )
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

                st.error(
                    "AI 사서 요청 중 오류가 발생했습니다."
                )

                st.write(
                    "오류 종류:",
                    type(e).__name__
                )

                if "client has been closed" in str(e):

                    st.warning(
                        "연결이 종료되었습니다. "
                        "AI 사서를 다시 연결해 주세요."
                    )

                else:

                    st.info(
                        "인증키, 모델, API 사용 한도, "
                        "네트워크 상태를 확인해 주세요."
                    )


# =====================================
# 15. 하단 문구
# =====================================

st.markdown(
    """
    <div class="footer">
        🌿 READ · DISCOVER · GROW 🌿
        <br><br>
        우리 학교 작은 도서관
    </div>
    """,
    unsafe_allow_html=True
)
