
import streamlit as st

from google import genai
from google.genai import types

import tools


# =====================================
# 1. 웹페이지 기본 설정
# =====================================

st.set_page_config(
    page_title="우리 학교 AI 사서",
    page_icon="🌸",
    layout="centered"
)

st.markdown("""
<style>
.stApp {background: linear-gradient(145deg,#fff0f6,#fce7f3 55%,#f3e8ff);color:#713653;}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#fce7f3,#fff5fa);}
[data-testid="stSidebar"] p,[data-testid="stSidebar"] label,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3 {color:#713653;}
.block-container {max-width:900px;padding-top:2.5rem;}
.library-hero {position:relative;overflow:hidden;background:linear-gradient(125deg,#be397b,#db659e,#a66bc6);color:white;border-radius:30px;padding:36px;box-shadow:0 12px 32px #c54b8a30;margin-bottom:22px;}
.library-hero h1 {color:white;font-size:clamp(1.8rem,4vw,2.8rem);padding:10px 0;}
.library-hero p {color:#fff5fa;margin:0;}
.library-brand {font-size:.75rem;letter-spacing:.18em;font-weight:700;}
.library-guide {background:#ffffffcc;color:#713653;border:1px solid #f5c3dc;border-radius:24px;padding:22px;margin-bottom:20px;}
.library-guide strong {color:#a72c6c;}
.question-grid {display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:14px;}
.question-card {background:#fff0f7;border:1px solid #f6c6df;border-radius:16px;padding:15px;font-size:.9rem;}
.question-card b {display:block;font-size:1.05rem;margin-bottom:6px;}
[data-testid="stChatMessage"] {background:#fffafd;color:#713653;border:1px solid #f5c3dc;border-radius:22px;padding:16px;margin-bottom:12px;}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {background:#fce0ee;}
[data-testid="stChatMessage"] p {color:#713653;}
.stButton > button {background:linear-gradient(110deg,#b83277,#d64c91);color:white;border:0;border-radius:24px;font-weight:700;min-height:44px;}
.stButton > button:hover {background:#a72c6c;color:white;}
.snow-layer {position:fixed;inset:0;pointer-events:none;z-index:999;overflow:hidden;}
.snow-layer span {position:absolute;top:-40px;color:white;text-shadow:0 0 5px #d59ac4;opacity:.85;animation:snowfall linear infinite;}
@keyframes snowfall {0% {transform:translate(0,-5vh) rotate(0deg);} 100% {transform:translate(45px,110vh) rotate(240deg);}}
@media(prefers-reduced-motion:reduce) {.snow-layer {display:none;}}
@media(max-width:600px) {.library-hero {padding:24px;}.question-grid {grid-template-columns:1fr;}.block-container {padding-top:1.5rem;}}
</style>
<div class="snow-layer" aria-hidden="true"><span style="left:0%;animation-duration:8s;animation-delay:-0.0s;font-size:12px">❄</span><span style="left:37%;animation-duration:9s;animation-delay:-1.7s;font-size:17px">❄</span><span style="left:74%;animation-duration:10s;animation-delay:-3.4s;font-size:22px">❄</span><span style="left:11%;animation-duration:11s;animation-delay:-5.1s;font-size:27px">❄</span><span style="left:48%;animation-duration:12s;animation-delay:-6.8s;font-size:12px">❄</span><span style="left:85%;animation-duration:13s;animation-delay:-8.5s;font-size:17px">❄</span><span style="left:22%;animation-duration:14s;animation-delay:-10.2s;font-size:22px">❄</span><span style="left:59%;animation-duration:15s;animation-delay:-11.9s;font-size:27px">❄</span><span style="left:96%;animation-duration:16s;animation-delay:-13.6s;font-size:12px">❄</span><span style="left:33%;animation-duration:8s;animation-delay:-15.3s;font-size:17px">❄</span><span style="left:70%;animation-duration:9s;animation-delay:-17.0s;font-size:22px">❄</span><span style="left:7%;animation-duration:10s;animation-delay:-18.7s;font-size:27px">❄</span><span style="left:44%;animation-duration:11s;animation-delay:-20.4s;font-size:12px">❄</span><span style="left:81%;animation-duration:12s;animation-delay:-22.1s;font-size:17px">❄</span><span style="left:18%;animation-duration:13s;animation-delay:-23.8s;font-size:22px">❄</span><span style="left:55%;animation-duration:14s;animation-delay:-25.5s;font-size:27px">❄</span><span style="left:92%;animation-duration:15s;animation-delay:-27.2s;font-size:12px">❄</span><span style="left:29%;animation-duration:16s;animation-delay:-28.9s;font-size:17px">❄</span><span style="left:66%;animation-duration:8s;animation-delay:-30.6s;font-size:22px">❄</span><span style="left:3%;animation-duration:9s;animation-delay:-32.3s;font-size:27px">❄</span><span style="left:40%;animation-duration:10s;animation-delay:-34.0s;font-size:12px">❄</span><span style="left:77%;animation-duration:11s;animation-delay:-35.7s;font-size:17px">❄</span><span style="left:14%;animation-duration:12s;animation-delay:-37.4s;font-size:22px">❄</span><span style="left:51%;animation-duration:13s;animation-delay:-39.1s;font-size:27px">❄</span><span style="left:88%;animation-duration:14s;animation-delay:-40.8s;font-size:12px">❄</span><span style="left:25%;animation-duration:15s;animation-delay:-42.5s;font-size:17px">❄</span><span style="left:62%;animation-duration:16s;animation-delay:-44.2s;font-size:22px">❄</span><span style="left:99%;animation-duration:8s;animation-delay:-45.9s;font-size:27px">❄</span><span style="left:36%;animation-duration:9s;animation-delay:-47.6s;font-size:12px">❄</span><span style="left:73%;animation-duration:10s;animation-delay:-49.3s;font-size:17px">❄</span></div>
<div class="library-hero">
<div class="library-brand">BUPYEONG HIGH SCHOOL · WINTER LIBRARY</div>
<h1>💗 나만의 AI 도서관</h1>
<p>🐰 눈꽃 사서와 함께 꿈을 찾아가는 따뜻한 책 여행</p>
</div>
<div class="library-guide">
<strong>🎀 오늘은 어떤 꿈을 찾아볼까요?</strong>
<div class="question-grid">
<div class="question-card"><b>🌙 우주 여행</b>우주 관련 진로에 맞는 책을 추천해 줘.</div>
<div class="question-card"><b>🤖 AI 탐험</b>인공지능을 처음 배우려면 어떤 책이 좋을까?</div>
<div class="question-card"><b>🌷 생명과학</b>환경과 생명과학에 관한 책을 찾아줘.</div>
</div></div>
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
- 도서명, 저자, ISBN을 만들어내지 않는다.
- 책 내용이 확인되지 않았다면 표시한다.
- 검색 결과가 없다면 솔직하게 알려준다.
- API 오류가 발생하면 학생에게 알려준다.
- 학교 소장 여부와 대출 가능 여부를 구분한다.
- 고등학생이 이해하기 쉽게 설명한다.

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

    st.header("🔐 AI 사서 연결")

    st.caption("두 인증키를 입력한 뒤 연결 버튼을 눌러 주세요.")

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

    st.subheader("🔎 AI 사서의 검색 도구")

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

    st.sidebar.success("● AI 사서 준비 완료")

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

    with st.chat_message(message["role"], avatar="🐰" if message["role"] == "assistant" else "👤"):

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
    with st.chat_message("user", avatar="👤"):

        st.write(question)

    # AI 사서 답변 영역
    with st.chat_message("assistant", avatar="🐰"):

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
