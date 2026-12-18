
import streamlit as st

from google import genai
from google.genai import types

import tools


# ==========================================
# 1단계. 웹사이트 기본 설정
# ==========================================

st.set_page_config(
    page_title="부평고 AI 사서",
    page_icon="📚",
    layout="centered"
)


# ==========================================
# 2단계. 웹사이트 디자인 설정
# ==========================================

st.markdown("""
<style>

/* 전체 배경 */
.stApp {
    background-color: #F3F0E8;
    color: #303A35;
}

/* 화면 너비와 여백 */
.block-container {
    max-width: 850px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* 메인 제목 */
h1 {
    color: #284B3C !important;
    font-weight: 800 !important;
}

/* 소제목 */
h2, h3 {
    color: #355C49 !important;
}

/* 일반 글자 */
p, label {
    color: #46564C;
}

/* 왼쪽 사이드바 */
[data-testid="stSidebar"] {
    background-color: #E6EDE5;
}

/* 버튼 기본 디자인 */
.stButton > button {
    background-color: #284B3C;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 0.65rem 1rem;
    font-weight: 600;
    transition: 0.2s;
}

/* 버튼에 마우스를 올렸을 때 */
.stButton > button:hover {
    background-color: #416B54;
    color: white;
    border: none;
}

/* 입력창 */
.stTextInput input {
    background-color: white;
    border: 1px solid #D5DED4;
    border-radius: 10px;
}

/* 채팅 입력창 */
[data-testid="stChatInput"] {
    background-color: white;
    border-radius: 15px;
}

/* 채팅 말풍선 */
[data-testid="stChatMessage"] {
    background-color: white;
    border-radius: 15px;
    padding: 15px;
    margin-bottom: 12px;
    border: 1px solid #E5E9E2;
}

/* 구분선 */
hr {
    border-color: #D5DED4;
}

/* 캡션 */
.stCaption {
    color: #718075;
}

/* 성공 메시지 */
[data-testid="stAlert"] {
    border-radius: 12px;
}

/* 사이드바 제목 */
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #284B3C !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3단계. 웹사이트 제목 만들기
# ==========================================

st.title("📚 부평고 AI 사서")

st.write(
    "안녕하세요! 여러분의 책 친구 AI 사서입니다 😊"
)

st.caption(
    "관심 분야와 꿈에 어울리는 책을 찾아드릴게요!"
)

st.divider()


# ==========================================
# 4단계. AI 사서가 사용할 도구 준비하기
# ==========================================

MY_TOOLS = [

    tools.search_school_books,       # 학교 도서 검색

    tools.search_external_books,     # 외부 도서 검색

    tools.get_book_info,             # 책 정보 확인

    tools.check_school_library       # 학교 소장 확인

]


# ==========================================
# 5단계. AI 사서의 역할 알려주기
# ==========================================

SYSTEM_PROMPT = """

너는 부평고등학교 도서관의 친절한 AI 사서야.

학생들이 관심 있는 분야나 진로에 맞는
책을 찾아주는 역할이야.

[해야 할 일]

1. 학생의 관심 분야를 파악해.
2. 관련 검색어를 3~5개 생각해.
3. 학교 도서관에 있는 책을 검색해.
4. 검색 결과가 부족하면 다른 검색어로 다시 검색해.
5. 필요하면 외부 도서 검색도 이용해.
6. 외부에서 찾은 책은 학교에 있는지 꼭 확인해.
7. 적합한 책을 최대 5권 추천해.

[꼭 지켜야 할 규칙]

- 인사에는 친절하게 대답해.
- 필요한 도구만 사용해.
- 학교에 등록된 책만 추천해.
- 검색하지 않은 책을 만들어서 추천하지 마.
- 책 정보를 모르면 모른다고 알려줘.
- 학교 소장 여부와 대출 가능 여부를 구분해.
- 중학생과 고등학생이 이해하기 쉽게 설명해.
- 오류가 발생하면 솔직하게 알려줘.

[책 추천 방법]

📚 책 제목:
✍️ 저자:
🔢 ISBN:
💡 추천 이유:
🏫 학교 소장 여부:

"""


# ==========================================
# 6단계. 대화 기록 준비하기
# ==========================================

if "messages" not in st.session_state:

    st.session_state.messages = [

        {
            "role": "assistant",

            "content": """
안녕하세요! 😊

저는 부평고 AI 사서입니다.

어떤 분야에 관심이 있나요?

또는 미래에 어떤 직업을 꿈꾸고 있나요?

여러분에게 어울리는 책을 찾아드릴게요! 📚
"""
        }

    ]


# ==========================================
# 7단계. 왼쪽 설정 메뉴 만들기
# ==========================================

with st.sidebar:

    st.header("⚙️ AI 사서 설정")

    st.write("먼저 API 인증키를 입력해 주세요.")

    st.divider()

    # Gemini 인증키 입력
    gemini_key = st.text_input(
        "Gemini API 인증키",
        type="password"
    )

    # 도서관 인증키 입력
    library_key = st.text_input(
        "도서관 API 인증키",
        type="password"
    )

    st.write("")

    # AI 사서 연결 버튼
    connect_button = st.button(
        "🚀 AI 사서 연결하기",
        use_container_width=True
    )

    st.divider()

    st.subheader("📚 사용 가능한 기능")

    st.write("📘 학교 도서 검색")
    st.write("🔍 외부 도서 검색")
    st.write("📖 책 정보 확인")
    st.write("✅ 학교 도서관 소장 확인")

    st.divider()

    # 새로운 대화 버튼
    reset_button = st.button(
        "🔄 새로운 대화 시작하기",
        use_container_width=True
    )

    st.divider()

    st.caption(
        "📚 BUPYEONG HIGH SCHOOL\n\n"
        "YOUR FRIENDLY AI LIBRARIAN"
    )


# ==========================================
# 8단계. Gemini AI와 연결하기
# ==========================================

if connect_button:

    if gemini_key == "" or library_key == "":

        st.warning(
            "⚠️ 두 가지 인증키를 모두 입력해 주세요."
        )

    else:

        try:

            # Gemini AI와 연결합니다.
            client = genai.Client(
                api_key=gemini_key.strip()
            )

            # AI 사서를 만듭니다.
            chat = client.chats.create(

                model="gemini-2.5-flash",

                config=types.GenerateContentConfig(

                    tools=MY_TOOLS,

                    system_instruction=SYSTEM_PROMPT

                )

            )

            # 이전 연결이 있다면 종료합니다.
            if "client" in st.session_state:

                st.session_state.client.close()

            # 연결 정보 저장
            st.session_state.client = client

            st.session_state.chat = chat

            # 도서관 인증키 저장
            st.session_state.library_key = (
                library_key.strip()
            )

            # 대화 기록 초기화
            st.session_state.messages = [

                {
                    "role": "assistant",

                    "content": """
🎉 AI 사서가 준비되었습니다!

이제 궁금한 책이나 관심 분야를
자유롭게 질문해 주세요. 📚
"""
                }

            ]

            st.success(
                "AI 사서 연결 성공!"
            )

        except Exception as e:

            st.error(
                "AI 사서 연결에 실패했습니다."
            )

            st.write(
                "오류 종류:",
                type(e).__name__
            )


# ==========================================
# 9단계. AI 사서 연결 상태 보여주기
# ==========================================

if "chat" in st.session_state:

    st.sidebar.success(
        "🟢 AI 사서 연결 완료"
    )

else:

    st.sidebar.info(
        "⚪ 아직 연결되지 않았습니다."
    )


# ==========================================
# 10단계. 새로운 대화 시작하기
# ==========================================

if reset_button:

    if "client" in st.session_state:

        # 새로운 대화방 만들기
        st.session_state.chat = (
            st.session_state.client.chats.create(

                model="gemini-2.5-flash",

                config=types.GenerateContentConfig(

                    tools=MY_TOOLS,

                    system_instruction=SYSTEM_PROMPT

                )

            )
        )

        # 화면 대화 기록 초기화
        st.session_state.messages = [

            {
                "role": "assistant",

                "content": """
안녕하세요! 😊

새로운 대화를 시작해 볼까요?

관심 있는 분야를 알려주세요! 📚
"""
            }

        ]

    else:

        st.warning(
            "먼저 AI 사서를 연결해 주세요."
        )


# ==========================================
# 11단계. 이전 대화 화면에 보여주기
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(
            message["content"]
        )


# ==========================================
# 12단계. 학생의 질문 입력받기
# ==========================================

question = st.chat_input(

    "💬 관심 분야나 읽고 싶은 책을 입력해 보세요!",

    disabled="chat" not in st.session_state

)


# ==========================================
# 13단계. AI 사서에게 질문하기
# ==========================================

if question:

    # 학생의 질문 저장
    st.session_state.messages.append({

        "role": "user",

        "content": question

    })

    # 학생 질문 화면에 보여주기
    with st.chat_message("user"):

        st.write(question)

    # AI 답변 영역
    with st.chat_message("assistant"):

        with st.spinner(
            "📚 AI 사서가 열심히 책을 찾고 있어요..."
        ):

            try:

                # 도서관 API 인증키 설정
                tools.API_KEY = (
                    st.session_state.library_key
                )

                # 학생 질문을 Gemini에게 전달
                response = (
                    st.session_state.chat.send_message(
                        question
                    )
                )

                # AI 답변 가져오기
                answer = response.text

                if not answer:

                    answer = (
                        "죄송해요. 답변을 만들지 못했어요. "
                        "다시 질문해 주세요!"
                    )

                # AI 답변 화면에 보여주기
                st.markdown(answer)

                # AI 답변 저장
                st.session_state.messages.append({

                    "role": "assistant",

                    "content": answer

                })

            except Exception as e:

                st.error(
                    "😥 AI 사서가 답변하는 중 문제가 발생했어요."
                )

                st.write(
                    "오류 종류:",
                    type(e).__name__
                )

                if "client has been closed" in str(e):

                    st.warning(
                        "AI 연결이 종료되었어요. "
                        "왼쪽 메뉴에서 다시 연결해 주세요."
                    )

                else:

                    st.info(
                        "인증키, 인터넷 연결, "
                        "API 사용 한도를 확인해 주세요."
                    )
