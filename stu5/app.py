import streamlit as st

from google import genai
from google.genai import types

import tools


# =====================================
# 1. 웹페이지 기본 설정
# =====================================


st.set_page_config(
    page_title="우리 학교 AI 사서",
    page_icon="📚",
    layout="centered"
)


# =====================================
# 1-1. 도서관 분위기 디자인 (CSS)
# =====================================

LIBRARY_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&family=Gowun+Batang:wght@400;700&display=swap');

/* 전체 배경: 원목 책장과 책등 */
[data-testid="stAppViewContainer"] {
    background-color: #3b2414;
    background-image:
        /* 선반 판자 */
        repeating-linear-gradient(
            180deg,
            transparent 0px,
            transparent 170px,
            #5a3a20 170px,
            #6b4628 178px,
            #2a170b 178px,
            #2a170b 184px
        ),
        /* 책등 */
        repeating-linear-gradient(
            90deg,
            #7a2e22 0px,  #7a2e22 22px,
            #2a170b 22px, #2a170b 24px,
            #2f4a3a 24px, #2f4a3a 40px,
            #2a170b 40px, #2a170b 42px,
            #8a6a2e 42px, #8a6a2e 60px,
            #2a170b 60px, #2a170b 62px,
            #233552 62px, #233552 86px,
            #2a170b 86px, #2a170b 88px,
            #5c2a3c 88px, #5c2a3c 104px,
            #2a170b 104px, #2a170b 106px,
            #4a3a28 106px, #4a3a28 126px,
            #2a170b 126px, #2a170b 128px
        );
}

/* 책장 위에 은은한 조명 효과 */
[data-testid="stAppViewContainer"]::before {
    content: "";
    position: fixed;
    inset: 0;
    background: radial-gradient(
        ellipse at 50% 0%,
        rgba(255, 214, 150, 0.25) 0%,
        rgba(20, 10, 4, 0.55) 70%
    );
    pointer-events: none;
    z-index: 0;
}

[data-testid="stHeader"] {
    background: transparent;
}

/* 가운데 본문: 열람실 책상 위 오래된 종이 */
.block-container {
    position: relative;
    z-index: 1;
    background: linear-gradient(180deg, #f6ecd6 0%, #efe0c0 100%);
    border: 1px solid #c9a96e;
    border-radius: 6px;
    box-shadow:
        0 0 0 8px #6b4628,
        0 0 0 10px #3b2414,
        0 18px 40px rgba(0, 0, 0, 0.6);
    padding: 2.5rem 2.2rem 6rem 2.2rem !important;
    margin-top: 2.5rem;
    margin-bottom: 2rem;
}

html, body, [class*="css"], .stMarkdown, .stMarkdown p, li {
    font-family: 'Gowun Batang', 'Nanum Myeongjo', serif;
    color: #3a2a1a;
}

/* 제목: 도서관 현판 */
h1 {
    font-family: 'Nanum Myeongjo', serif !important;
    font-weight: 800 !important;
    text-align: center;
    color: #f3e2b8 !important;
    background: linear-gradient(180deg, #5a3a20, #3b2414);
    border: 3px double #c9a96e;
    border-radius: 4px;
    padding: 0.6rem 0.5rem !important;
    letter-spacing: 0.08em;
    text-shadow: 0 2px 2px rgba(0, 0, 0, 0.6);
}

/* 부제목 */
[data-testid="stCaptionContainer"] p {
    text-align: center;
    font-style: italic;
    color: #6b4628 !important;
    font-size: 1rem;
}

/* 채팅 말풍선: 도서 카드 느낌 */
[data-testid="stChatMessage"] {
    background: #fffaf0;
    border: 1px solid #d8c08e;
    border-left: 6px solid #7a2e22;
    border-radius: 4px;
    box-shadow: 2px 3px 8px rgba(80, 50, 20, 0.18);
    margin-bottom: 0.9rem;
    background-image: repeating-linear-gradient(
        180deg,
        transparent 0px,
        transparent 27px,
        rgba(160, 120, 70, 0.12) 27px,
        rgba(160, 120, 70, 0.12) 28px
    );
}

/* 사서 답변의 굵은 항목(도서명:, 저자: 등) */
[data-testid="stChatMessage"] strong {
    color: #7a2e22;
}

/* 하단 입력창 영역 */
[data-testid="stBottom"],
[data-testid="stBottom"] > div {
    background: transparent !important;
}

[data-testid="stChatInput"] {
    background: #fffaf0;
    border: 2px solid #8a6a2e;
    border-radius: 6px;
}

[data-testid="stChatInput"] textarea {
    font-family: 'Gowun Batang', serif;
    color: #3a2a1a;
}

/* 사이드바: 사서 데스크 (짙은 원목) */
[data-testid="stSidebar"] {
    background:
        repeating-linear-gradient(
            90deg,
            rgba(255, 255, 255, 0.02) 0px,
            rgba(255, 255, 255, 0.02) 3px,
            transparent 3px,
            transparent 9px
        ),
        linear-gradient(180deg, #4a2e18 0%, #2e1b0d 100%);
    border-right: 4px solid #c9a96e;
}

[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #f3e2b8 !important;
    font-family: 'Nanum Myeongjo', serif;
}

[data-testid="stSidebar"] input {
    background: #fffaf0 !important;
    color: #3a2a1a !important;
}

[data-testid="stSidebar"] hr {
    border-color: #c9a96e;
}

/* 버튼: 황동 명패 */
.stButton > button {
    background: linear-gradient(180deg, #d9b872, #a8823e);
    color: #2e1b0d;
    font-family: 'Nanum Myeongjo', serif;
    font-weight: 700;
    border: 1px solid #6b4628;
    border-radius: 4px;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.4),
                0 2px 4px rgba(0, 0, 0, 0.4);
}

.stButton > button:hover {
    background: linear-gradient(180deg, #e8c983, #b8914a);
    color: #2e1b0d;
    border-color: #3b2414;
}
</style>
"""

st.markdown(LIBRARY_CSS, unsafe_allow_html=True)

st.title("📚 우리 학교 AI 사서")

st.caption(
    "여러분의 관심 분야와 진로에 맞는 책을 찾아드립니다."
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

7.제미나이 모델의 기존기능 등 가능한 경로로 책의 도입 내용을 찾아 3줄 요약제시 한다.

8. 각 책을 읽었을 때 학생이 얻을 수 있는 장점
   (지식, 사고력, 관점, 역량 등)을 정리한다.

9. 학생이 말한 진로·관심 분야와 그 책이
   어떻게 연결되는지 구체적으로 설명한다.
   (예: 관련 학과, 직업에 필요한 역량, 탐구 활동 아이디어)

10.학생에게 적합한 책을 최대 7권 추천한다.

[업무 규칙]

- 일반적인 인사에는 자연스럽게 답변한다.
- 질문에 필요한 도구만 선택해서 사용한다.
- 학교에 등록된 책만 추천한다.
- 검색 결과에 없는 책은 추천하지 않는다.
- 도서명, 저자, ISBN을 만들어내지 않는다.
- 책 내용이 확인되지 않았다면 표시한다.
- 검색 결과가 없다면 솔직하게 알려준다.
- API 오류가 발생하면 학생에게 알려준다.
- 학교 소장 여부와 대출 가능 여부를 구분한다.
- 고등학생이 이해하기 쉽게 설명한다.
- 책의 내용을 만들어 내지 않는다.
- 장점과 진로와 연관성은 확인된 책 정보를 바탕으로 작성하고,
  책 내용이 확인되지 않았다면 그 사실을 함께 표시한다.
- 학생이 진로를 말하지 않았다면 진로와 연관성 항목에
  "진로를 알려주시면 더 자세히 연결해 드릴게요."라고 안내한다.
-사용자가 특별히 추천 책의 개수를 말하지 않는 이상 책의 추천 개수는 3개로 한다.
- 각 항목 이름(도서명:, 저자: 등)은 굵게(**) 표시하고,
  책과 책 사이는 구분선(---)으로 나눈다.

[도서 추천 형식]

도서명:
저자:
ISBN:
추천 이유:
장점:
진로와 연관성:
학교 소장 확인 여부:
도입 내용 3줄 요약:
"""


# =====================================
# 4. 대화 기록 저장 공간 준비
# =====================================

if "messages" not in st.session_state:

    st.session_state.messages = [

        {
            "role": "assistant",
            "content": (
                "안녕하세요! 우리 학교 AI 사서입니다. "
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
        "AI 사서 연결하기",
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

    avatar = "🧑‍🎓" if message["role"] == "user" else "📖"

    with st.chat_message(message["role"], avatar=avatar):

        st.markdown(message["content"])


# =====================================
# 10. 학생 질문 입력
# =====================================

question = st.chat_input(

    "관심 분야나 꿈꾸는 직업을 알려주세요.",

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
    with st.chat_message("user", avatar="🧑‍🎓"):

        st.write(question)

    # AI 사서 답변 영역
    with st.chat_message("assistant", avatar="📖"):

        with st.spinner("AI 사서가 서가에서 책을 찾고 있습니다..."):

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
