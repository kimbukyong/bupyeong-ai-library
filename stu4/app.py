import streamlit as st

from google import genai
from google.genai import types

import tools


# =====================================
# 1. 웹페이지 기본 설정
# =====================================

st.set_page_config(
    page_title="비블리오와 함께하는 책 검색",
    page_icon="📚",
    layout="centered"
)

AUTUMN_STYLE = """
<style>
    :root {
        --primary-color: #E07A47;
        --background-color: #FFF6EC;
        --secondary-background-color: #FDEBD9;
        --text-color: #4A352C;
    }

    html, body,
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stBottomBlockContainer"] {
        background-color: #FFF6EC !important;
        color: #4A352C !important;
    }

    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div:first-child {
        background-color: #FDEBD9 !important;
        border-right: 1px solid #F3D1B3 !important;
    }

    .autumn-banner {
        background-color: #FDEBD9;
        border: 1px solid #F3D1B3;
        border-left: 5px solid #E07A47;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
    }
    .autumn-banner h1 {
        margin: 0;
        font-size: 1.8rem;
        color: #4A352C;
    }
    .autumn-banner p {
        margin: 0.3rem 0 0 0;
        color: #9A5A3A;
        font-size: 0.95rem;
    }

    [data-testid="stTextInput"] input,
    [data-testid="stChatInput"] textarea {
        background-color: #FFFDFB !important;
        color: #4A352C !important;
        border-color: #EBC5A5 !important;
    }

    [data-testid="stChatInput"] > div,
    [data-testid="stChatInput"] [data-testid="stChatInputSubmitButton"] ~ div,
    [data-baseweb="textarea"] {
        background-color: #FFFDFB !important;
        border-color: #E6BC98 !important;
    }

    .stButton > button,
    [data-testid="stBaseButton-secondary"] {
        background-color: #E07A47 !important;
        color: #FFFDFB !important;
        border: 1px solid #CC6836 !important;
    }
    .stButton > button:hover,
    [data-testid="stBaseButton-secondary"]:hover {
        background-color: #CC6836 !important;
        color: #FFFDFB !important;
    }

    [data-testid="stChatMessage"] {
        background-color: #FFFDFB !important;
        border: 1px solid #F4D8BE !important;
        border-radius: 12px !important;
        padding: 0.65rem 0.9rem !important;
        margin-bottom: 0.55rem !important;
    }

    hr {
        border-color: #F3D1B3 !important;
    }
</style>
"""

if hasattr(st, "html"):
    st.html(AUTUMN_STYLE)
else:
    st.markdown(AUTUMN_STYLE, unsafe_allow_html=True)

st.markdown(
    """
    <div class="autumn-banner">
        <h1>📚 비블리오 AI 사서</h1>
        <p>여러분이 원하는 책을 찾아드립니다.</p>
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

    tools.check_school_library

]


# =====================================
# 3. AI 사서 업무 매뉴얼(SOP)
# =====================================

SYSTEM_PROMPT = """
너는 고등학교 도서관 AI 사서야.

학생의 관심 분야와 진로를 분석하고
우리 학교 도서관에 있는 책을 추천해.
또한 소설 등의 문학 작품의 경우 단편, 장편 등 형식이나
로맨스, 공포 등의 장르를 판단하여 책을 추천해.

[업무 절차]

1. 학생의 질문과 관심 분야를 분석한다.

2. 관련 검색어를 3~5개 생각한다.

3. 학교 도서 검색 도구를 사용한다.

4. 검색 결과가 부족하면 다른 검색어로
   다시 검색한다.

5. 필요한 경우 외부 도서 검색 도구와
   ISBN 정보 조회 도구를 사용한다.

6. 외부에서 찾은 책은 반드시
   학교 소장 여부를 확인한다. 

7. 학생에게 적합한 책을 최대 5권 추천한다.

[업무 규칙]

- 일반적인 인사에는 자연스럽게 답변한다.
- 질문에 필요한 도구만 선택해서 사용한다.
- 학교에 등록된 책만 추천한다.
- 검색 결과에 없는 책은 추천하지 않는다.
- 도서명, 저자, ISBN, 청구기호를 만들어내지 않는다.
- 책 내용이 확인되지 않았다면 표시한다.
- 검색 결과가 없다면 솔직하게 알려준다.
- API 오류가 발생하면 학생에게 알려준다.
- 학교 소장 여부와 대출 가능 여부를 구분한다.
- 고등학생이 이해하기 쉽게 설명한다.
- 도서명을 크게 적어 눈에 띄게 하고, 각각 세부 정보를 잘 구별하여 설명한다.

[도서 추천 형식]

도서명 :
저자 :
청구기호 :
추천 이유 :
학교 소장 확인 여부 :
"""


# =====================================
# 4. 대화 기록 저장 공간 준비
# =====================================

if "messages" not in st.session_state:

    st.session_state.messages = [

        {
            "role": "assistant",
            "content": (
                "안녕하세요! 비블리오 AI 사서입니다. "
                "여러분의 관심 분야나 꿈꾸는 직업을 "
                "알려주세요."
            )
        }

    ]


# =====================================
# 5. 사이드바 만들기
# =====================================

with st.sidebar:

    st.header("⚙️ AI 사서 설정")

    gemini_key = st.text_input(
        "Gemini API 인증키",
        type="password"
    )

    library_key = st.text_input(
        "도서관 API 인증키",
        type="password"
    )

    connect_button = st.button(
        "비블리오 AI 사서 연결하기",
        use_container_width=True
    )

    st.divider()

    st.subheader("사용 가능한 도구")

    st.write("📘 학교 도서 검색")
    st.write("🔍 외부 도서 검색")
    st.write("📖 ISBN 정보 조회")
    st.write("✅ 학교 소장 확인")

    st.divider()

    reset_button = st.button(
        "새로운 대화",
        use_container_width=True
    )


# =====================================
# 6. Gemini와 도구 연결하기
# =====================================

if connect_button:

    if not gemini_key or not library_key:

        st.warning("두 개의 API 인증키를 입력하세요.")

    else:

        try:

            # Gemini 연결
            client = genai.Client(
                api_key=gemini_key.strip()
            )

            # AI 사서 생성
            chat = client.chats.create(

                model="gemini-2.5-flash",

                config=types.GenerateContentConfig(

                    tools=MY_TOOLS,

                    system_instruction=SYSTEM_PROMPT

                )
            )

            # 기존 연결 종료
            if "client" in st.session_state:

                st.session_state.client.close()

            # 연결 객체와 대화 객체 저장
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
                    "content": (
                        "AI 사서가 준비되었습니다! "
                        "어떤 책을 찾고 있나요?"
                    )
                }

            ]

        except Exception:

            st.error("AI 사서 생성에 실패했습니다.")


# =====================================
# 7. 연결 상태 표시
# =====================================

if "chat" in st.session_state:

    st.sidebar.success("AI 사서 준비 완료")

else:

    st.sidebar.info("AI 사서를 연결해 주세요.")


# =====================================
# 8. 새로운 대화 시작하기
# =====================================

if reset_button:

    if "client" in st.session_state:

        # 기존 client를 사용해 새 대화 생성
        st.session_state.chat = (
            st.session_state.client.chats.create(

                model="gemini-2.5-flash",

                config=types.GenerateContentConfig(

                    tools=MY_TOOLS,

                    system_instruction=SYSTEM_PROMPT

                )
            )
        )

        # 화면 대화 기록도 초기화
        st.session_state.messages = [

            {
                "role": "assistant",
                "content": "새로운 대화를 시작합니다!"
            }

        ]


# =====================================
# 9. 이전 대화 기록 출력
# =====================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# =====================================
# 10. 학생 질문 입력
# =====================================

question = st.chat_input(

    "원하는 책이나 관심 분야, 꿈꾸는 직업을 알려주세요.",

    disabled="chat" not in st.session_state

)


# =====================================
# 11. AI 사서에게 질문 전달
# =====================================

if question:

    # 학생 질문 저장
    st.session_state.messages.append({

        "role": "user",

        "content": question

    })

    # 학생 질문 화면 출력
    with st.chat_message("user"):

        st.write(question)

    # AI 사서 답변 영역
    with st.chat_message("assistant"):

        with st.spinner("AI 사서가 책을 찾고 있습니다..."):

            try:

                # 국립중앙도서관 인증키 설정
                tools.API_KEY = (
                    st.session_state.library_key
                )

                # Gemini에게 질문 전달
                response = (
                    st.session_state.chat.send_message(
                        question
                    )
                )

                # AI 답변 가져오기
                answer = response.text

                if not answer:

                    answer = "답변을 생성하지 못했습니다."

                # AI 답변 화면 출력
                st.markdown(answer)

                # AI 답변 저장
                st.session_state.messages.append({

                    "role": "assistant",

                    "content": answer

                })

            except Exception as e:

                st.error("AI 사서 요청 중 오류가 발생했습니다.")

                # 오류 종류만 화면에 출력
                st.write(
                    "오류 종류:",
                    type(e).__name__
                )

                # 연결이 닫힌 경우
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