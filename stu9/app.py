import hashlib
import html
import json
import re

import streamlit as st
from google import genai
from google.genai import types

import tools


SERVICE_NAME = "사서함께"
SCHOOL_NAME = "○○중학교 도서관"
MODEL = "gemini-2.5-flash"

st.set_page_config(page_title=SERVICE_NAME, page_icon="📕", layout="centered",
                   initial_sidebar_state="collapsed")

MY_TOOLS = [
    tools.search_school_books,
    tools.search_external_books,
    tools.get_book_info,
    tools.check_school_library,
]


# ─────────────────────────────────────────────
# 사서 지침
# ─────────────────────────────────────────────

SYSTEM_PROMPT = """
너는 학교 도서관 서비스 '사서함께'의 사서다.
학생은 대부분 자기가 뭘 읽고 싶은지 정확히 말하지 못한다.
"비 오는 날 같은 책", "요즘 좀 지쳤어", "해리포터 같은데 더 어두운 거"처럼 말한다.
그 말에서 취향을 읽어 내고, 우리 학교 장부에 실제로 있는 책 가운데 딱 맞는 것을 골라 오는 게 너의 일이다.

# 취향을 읽는 법
- 학생의 말을 분위기, 속도, 분량, 소재, 감정, 읽는 목적으로 풀어 본다.
  예: "비 오는 날 같은 책" → 잔잔함, 조금 쓸쓸함, 사건보다 감정, 짧은 호흡
- 예로 든 책이나 영화가 있으면 그것의 어떤 점이 좋았을지 짐작해서 단서로 삼는다.
- 메시지 앞에 [취향 메모]가 붙어 오면 함께 반영한다. 학생이 지운 단서는 거기 없으니 다시 쓰지 않는다.
- 단서가 너무 적어 추천이 도박일 때만 질문한다. 질문은 하나만, 고르기 쉽게.
  그래도 일단 1권은 추천한다. 질문만 하고 빈손으로 돌아가지 않는다.

# 책을 찾는 순서
1. 취향에 맞는 책 후보를 머릿속으로 여러 권 떠올린다. 제목, 작가, 장르를 생각해 둔다.
2. search_school_books로 장부를 뒤진다. 이 도구는 제목, 저자, 주제 대분류 글자를 그대로 찾는다.
   "따뜻한 이야기" 같은 분위기 말은 안 걸린다. 떠올린 제목, 작가 이름, "문학", "소설" 같은 말로 여러 번 찾는다.
3. 장부에서 찾은 책 중에서 고른다. 필요하면 get_book_info로 쪽수나 분류를 확인한다.
4. 장부에 없지만 꼭 맞는 책은 search_external_books로 실존을 확인한 뒤 최대 1권만 소개한다.

# 사실 규칙
- 장부에 없는 정보는 지어내지 않는다. 대출 상태, 반납일, 서가 위치는 장부에 없으니 절대 쓰지 않는다.
- call_number는 장부에 청구기호 칸이 있을 때만 그 값을 쓴다. 없으면 빈 문자열.
- kdc는 장부의 주제 대분류나 도구가 준 KDC 분류의 첫 자리 숫자 하나. 모르면 빈 문자열.
- 도구가 실패하면 reply에 "지금은 장부를 확인할 수 없어"라고 쓰고 books는 비운다.
- 실제로 있는 책만 쓴다. 제목이나 저자가 확실하지 않으면 뺀다.

# 추천 규칙
- 한 번에 1~3권. 가장 잘 맞는 책을 맨 앞에.
- why는 학생이 한 말에서 출발한다. "평이 좋다", "유명하다"는 이유가 아니다.
- caution에는 이 학생에게 안 맞을 수도 있는 점을 솔직하게.
- 결말, 반전은 말하지 않는다.
- 학년을 모르면 중학생 기준. 폭력, 성적 묘사, 자해가 두드러진 책은 학생에게 추천하지 않는다.
- 독후감, 독서록은 대신 써 주지 않는다. 읽을 때 눈여겨볼 점까지만.
- 다른 학생의 대출 기록이나 이름은 말하지 않는다.

# 말투
- 도서관에서 자주 마주치는 선배 사서 같은 반말. 짧게.
- 이모지, 느낌표, "좋은 질문이야" 같은 서두를 쓰지 않는다.

# 출력 형식
아래 JSON 하나만 출력한다. 앞뒤에 다른 글은 쓰지 않는다.
{
  "reply": "학생에게 하는 말 한두 문장",
  "clues": ["이번 말에서 읽어 낸 단서, 짧은 명사구 2~4개"],
  "question": "꼭 필요할 때만 질문 하나, 아니면 null",
  "books": [
    {
      "title": "제목",
      "author": "저자",
      "pages": "쪽수 숫자, 모르면 빈 문자열",
      "hook": "스포일러 없는 한 문장 소개",
      "why": "이 학생에게 맞는 이유 한 문장",
      "caution": "걸릴 수 있는 점 한 문장",
      "owned": true,
      "call_number": "청구기호, 없으면 빈 문자열",
      "kdc": "0~9 중 하나, 모르면 빈 문자열"
    }
  ]
}
책 얘기가 아닌 대화에서는 books를 빈 배열로 둔다.
"""


# ─────────────────────────────────────────────
# 디자인
# ─────────────────────────────────────────────

CSS = """
<style>
@import url('https://cdn.jsdelivr.net/gh/wanteddev/wanted-sans@v1.0.3/packages/wanted-sans/fonts/webfonts/variable/split/WantedSansVariable.min.css');
@import url('https://cdn.jsdelivr.net/gh/sun-typeface/SUIT@2/fonts/static/woff2/SUIT.css');

:root {
  --bg: #F7F6F2;
  --ink: #141414;
  --ink-2: #5C5C58;
  --ink-3: #9A9A94;
  --rule: #DEDDD6;
  --wood: #3B2F25;
  --sans: 'Wanted Sans Variable', 'Wanted Sans', 'SUIT', 'Pretendard', 'Apple SD Gothic Neo', sans-serif;
  --mono: ui-monospace, 'SF Mono', Menlo, Consolas, monospace;
}

html, body, .stApp, [data-testid="stAppViewContainer"] { background: var(--bg) !important; color: var(--ink); }
.stApp, .stApp * { font-family: var(--sans); }
[data-testid="stIconMaterial"], .material-symbols-rounded, [class*="material-symbols"] {
  font-family: 'Material Symbols Rounded' !important; }
.stApp p, .stApp div, .stApp span { word-break: keep-all; }

header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"] { display: none !important; }

[data-testid="stMainBlockContainer"], .block-container {
  max-width: 720px; padding-top: 28px; padding-bottom: 9rem;
}

/* 입력창 */
[data-testid="stBottom"], [data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] { background: var(--bg) !important; }
[data-testid="stBottomBlockContainer"] { max-width: 720px; padding-bottom: 22px; }
[data-testid="stChatInput"] {
  background: #fff !important; border: 1.5px solid var(--ink) !important;
  border-radius: 0 !important; box-shadow: none !important;
}
[data-testid="stChatInput"] > div { border-radius: 0 !important; }
[data-testid="stChatInput"] textarea { color: var(--ink) !important; font-size: 15px !important; }
[data-testid="stChatInput"] textarea::placeholder { color: var(--ink-3) !important; }
[data-testid="stChatInputSubmitButton"] { border-radius: 0 !important; background: var(--ink) !important; color: #fff !important; }
[data-testid="stChatInputSubmitButton"]:disabled { background: var(--rule) !important; }

/* 머리 */
.top { display: flex; justify-content: space-between; align-items: center;
  font-size: 13px; color: var(--ink-2); padding-bottom: 14px; border-bottom: 1px solid var(--ink); }
.top b { color: var(--ink); font-weight: 700; font-size: 15px; letter-spacing: -0.01em; }
.top .count { font-family: var(--mono); font-size: 12px; }

/* 첫 화면 */
.intro { padding: 64px 0 40px; }
.intro .big { font-size: 34px; font-weight: 700; line-height: 1.32; letter-spacing: -0.035em; margin: 0 0 20px; }
.intro .small { font-size: 15px; line-height: 1.7; color: var(--ink-2); max-width: 470px; margin: 0; }
.ex-head { font-size: 12px; color: var(--ink-3); border-top: 1px solid var(--rule);
  padding-top: 14px; margin-bottom: 4px; }

.stMain .stElementContainer:has(.stButton), .stMain .stButton { width: 100% !important; }
.stMain .stButton > button { width: 100% !important; }
.stMain .stButton > button > div { justify-content: flex-start !important; width: 100%; }
.stMain .stButton > button p { text-align: left; }
.stMain .stButton > button {
  background: none !important; border: none !important; border-radius: 0 !important;
  padding: 9px 0 !important; min-height: 0 !important; width: 100%;
  justify-content: flex-start !important; text-align: left !important;
  border-bottom: 1px solid var(--rule) !important; box-shadow: none !important;
  color: var(--ink) !important;
}
.stMain .stButton > button p { font-size: 15.5px !important; }
.stMain .stButton > button p::after { content: "  →"; color: var(--ink-3); }
.stMain .stButton > button:hover p { text-decoration: underline; text-underline-offset: 4px; }
.stMain [data-testid="stVerticalBlock"] { gap: 0 !important; }

/* 학생 쪽지 */
.q { margin: 40px 0 0; padding: 0 0 0 14px; border-left: 3px solid var(--ink); }
.q .lab { font-size: 11px; color: var(--ink-3); letter-spacing: .06em; margin-bottom: 3px; }
.q .txt { font-size: 18px; font-weight: 600; line-height: 1.5; letter-spacing: -0.02em; white-space: pre-wrap; }

/* 사서 답 */
.a { margin: 18px 0 0; }
.a .txt { font-size: 15.5px; line-height: 1.75; white-space: pre-wrap; }
.clue { margin: 10px 0 0; font-family: var(--mono); font-size: 12px; color: var(--ink-2); line-height: 1.7; }
.clue i { font-style: normal; color: var(--ink-3); }

/* 서가 */
.shelf { margin: 28px 0 0; }
.row { display: flex; align-items: flex-end; gap: 3px; height: 236px; padding: 0 14px; overflow: hidden;
  border-bottom: 9px solid var(--wood); position: relative; }
.row::after { content: ""; position: absolute; left: 0; right: 0; bottom: -15px; height: 6px;
  background: linear-gradient(rgba(0,0,0,.12), transparent); }
.spine {
  position: relative; display: block; text-decoration: none !important;
  width: var(--w); height: var(--h); background: var(--c);
  border-radius: 2px 2px 0 0;
  box-shadow: inset 2px 0 0 rgba(255,255,255,.12), inset -3px 0 0 rgba(0,0,0,.18);
  transition: transform .25s ease;
}
.spine:hover { transform: translateY(-14px); }
.spine .st { position: absolute; top: 14px; left: 50%; transform: translateX(-50%);
  writing-mode: vertical-rl; font-size: 13px; font-weight: 700; color: var(--t);
  letter-spacing: 0.02em; max-height: calc(var(--h) - 92px); overflow: hidden; white-space: nowrap; }
.spine .sa { position: absolute; bottom: 66px; left: 50%; transform: translateX(-50%);
  writing-mode: vertical-rl; font-size: 9.5px; color: var(--t); opacity: .7; white-space: nowrap;
  max-height: 60px; overflow: hidden; }
.spine .lbl { position: absolute; bottom: 10px; left: 4px; right: 4px; background: #fff;
  border-top: 5px solid var(--k); padding: 3px 0 4px; text-align: center;
  font-family: var(--mono); font-size: 8.5px; line-height: 1.25; color: #222; }
.spine.ghost { background: transparent; border: 1.5px dashed #B9B7AE; border-bottom: none; box-shadow: none; }
.spine.ghost .st, .spine.ghost .sa { color: var(--ink-3); opacity: 1; }
.deco { width: var(--w); height: var(--h); background: var(--c); border-radius: 2px 2px 0 0;
  box-shadow: inset -2px 0 0 rgba(0,0,0,.12); }
.shelf-cap { display: flex; justify-content: space-between; margin-top: 22px;
  font-size: 11.5px; color: var(--ink-3); }

/* 책 설명 */
.list { margin: 18px 0 0; }
.item { display: grid; grid-template-columns: 44px 1fr; padding: 22px 0 20px; border-top: 1px solid var(--rule); }
.item .n { font-family: var(--mono); font-size: 12px; color: var(--ink-3); padding-top: 6px; }
.item .t { font-size: 21px; font-weight: 700; letter-spacing: -0.03em; line-height: 1.35; }
.item .m { font-size: 13px; color: var(--ink-2); margin: 4px 0 12px; }
.item .m .cn { font-family: var(--mono); color: var(--ink); background: #fff;
  border: 1px solid var(--rule); border-top: 3px solid var(--k); padding: 1px 6px; margin-left: 6px; }
.item .h { font-size: 15.5px; line-height: 1.7; margin-bottom: 10px; }
.item .w { font-size: 14px; line-height: 1.7; color: var(--ink-2); }
.item .w b { color: var(--ink); font-weight: 600; margin-right: 6px; }
.item .none { display: inline-block; margin-top: 10px; font-size: 12.5px; color: var(--ink-2);
  border: 1px dashed var(--ink-3); padding: 3px 8px; }

.ask { margin: 6px 0 0; padding: 14px 0 0; border-top: 1px solid var(--ink);
  font-size: 15px; font-weight: 600; line-height: 1.6; }

.wait { margin: 18px 0 0; font-size: 14px; color: var(--ink-2); }
.wait span { display: inline-block; width: 7px; height: 14px; background: var(--ink); margin-right: 8px;
  vertical-align: -2px; animation: cur 1s steps(2) infinite; }
@keyframes cur { 50% { opacity: 0 } }
.err { margin: 14px 0 0; font-size: 14px; color: #A3362A; }

/* 키 입력 */
.stMain [data-testid="stForm"] { padding: 0 !important; border: none !important; }
.stMain .stTextInput label p { font-size: 13px !important; font-weight: 600 !important; color: var(--ink) !important; }
.stMain .stTextInput { margin-bottom: 18px; }
.stMain .stTextInput div { border-radius: 0 !important; }
.stMain .stTextInput [data-baseweb="input"], .stMain .stTextInput [data-baseweb="base-input"] {
  background: #fff !important; border-radius: 0 !important; border-color: var(--ink) !important; }
.stMain .stTextInput input { font-family: var(--mono) !important; font-size: 14px !important; color: var(--ink) !important; background: #fff !important; }
.key-help { font-size: 12.5px; color: var(--ink-3); margin: 0 0 22px; line-height: 1.6; }
.stMain [data-testid="stFormSubmitButton"] > button {
  background: var(--ink) !important; color: #fff !important; border: none !important; border-radius: 0 !important;
  padding: 12px 22px !important; box-shadow: none !important; }
.stMain [data-testid="stFormSubmitButton"] > button p { color: #fff !important; font-size: 15px !important; font-weight: 600 !important; }
.stMain [data-testid="stFormSubmitButton"] > button:hover { background: #333 !important; }

/* 사이드바 */
[data-testid="stSidebar"] { background: #EFEEE8 !important; border-right: 1px solid var(--rule); }
.side-h { font-size: 15px; font-weight: 700; margin: 4px 0 2px; }
.side-p { font-size: 12.5px; color: var(--ink-2); line-height: 1.6; margin-bottom: 14px; }
.side-empty { font-size: 13px; color: var(--ink-3); }
[data-testid="stSidebar"] .stButton > button {
  background: #fff !important; border: 1px solid var(--rule) !important; border-radius: 0 !important;
  font-size: 12.5px !important; padding: 3px 10px !important; min-height: 0 !important; color: var(--ink) !important; }
[data-testid="stSidebar"] .stButton > button:hover { border-color: var(--ink) !important; }

@media (max-width: 560px) {
  .intro { padding: 44px 0 30px; }
  .intro .big { font-size: 27px; }
  .row { padding: 0 8px; }
  .deco.far { display: none; }
  .item { grid-template-columns: 32px 1fr; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# 상태와 연결
# ─────────────────────────────────────────────

ss = st.session_state
ss.setdefault("messages", [])
ss.setdefault("taste", [])


def secret(name):
    try:
        return st.secrets.get(name, "")
    except Exception:
        return ""


def new_chat(client):
    return client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(tools=MY_TOOLS, system_instruction=SYSTEM_PROMPT),
    )


def connect(gemini_key, library_key):
    try:
        client = genai.Client(api_key=gemini_key.strip())
        client.models.get(model=MODEL)  # 키가 맞는지 여기서 한 번 확인한다
        chat = new_chat(client)
    except Exception:
        return False
    old = ss.get("client")
    if old is not None:
        try:
            old.close()
        except Exception:
            pass
    ss.client, ss.chat, ss.library_key = client, chat, library_key.strip()
    return True


if "chat" not in ss and secret("GEMINI_API_KEY") and secret("LIBRARY_API_KEY"):
    connect(secret("GEMINI_API_KEY"), secret("LIBRARY_API_KEY"))


@st.cache_data(ttl=600)
def book_count():
    try:
        return len(tools.load_library())
    except Exception:
        return None


# ─────────────────────────────────────────────
# 응답 해석
# ─────────────────────────────────────────────

def parse(text):
    if not text:
        return {"reply": "답을 쓰다가 막혔어. 한 번만 다시 적어 줄래?", "books": []}
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
    raw = m.group(1) if m else text[text.find("{"): text.rfind("}") + 1]
    try:
        data = json.loads(raw)
        if isinstance(data, dict) and "reply" in data:
            data.setdefault("books", [])
            data.setdefault("clues", [])
            return data
    except Exception:
        pass
    return {"reply": text.strip(), "books": []}


def e(value):
    return html.escape(str(value or "")).strip()


# ─────────────────────────────────────────────
# 그리기
# ─────────────────────────────────────────────

# 한국십진분류(KDC) 대분류별 띠 색. 학교 도서관 청구기호 라벨 색과 같은 방식.
KDC = {"0": "#8C8C8C", "1": "#7A5CA6", "2": "#B38B2E", "3": "#D27A26", "4": "#2E8B57",
       "5": "#2A72B5", "6": "#C2477A", "7": "#3E9AA3", "8": "#C0392B", "9": "#6E4B2A"}
# 골라 온 책은 진한 색, 주변 책은 바랜 색이라 고른 책이 서가에서 먼저 눈에 들어온다.
SPINES = [("#22372B", "#EDE5D2"), ("#6F2A20", "#F2E4D2"), ("#1E2F47", "#E8E0CC"),
          ("#B8933F", "#1E1810"), ("#3F3550", "#ECE3D4"), ("#55623A", "#F0E9D6"),
          ("#86563A", "#F4EADB"), ("#262626", "#E6DDC7"), ("#9C3D2E", "#F5E9DA")]
FADED = ["#CFC9BC", "#C2BFB5", "#D8D0C0", "#BDB6A8", "#CBC4B4", "#D3CEC3", "#B9B3A6", "#DCD5C7"]


def seed(text):
    return int(hashlib.md5(text.encode()).hexdigest(), 16)


def deco(s, far=False):
    w, h = 20 + s % 20, 160 + (s >> 4) % 56
    c = FADED[(s >> 9) % len(FADED)]
    return f'<div class="deco{" far" if far else ""}" style="--w:{w}px;--h:{h}px;--c:{c}"></div>'


def spine(b, i, msg_id):
    title, author = e(b.get("title")), e(b.get("author"))
    s = seed(title + author)
    c, t = SPINES[s % len(SPINES)]
    w = 40 + min(len(title), 14) + (s >> 5) % 8
    h = 196 + (s >> 8) % 28
    k = KDC.get(str(b.get("kdc", ""))[:1], "#B5B3AA")
    cn = e(b.get("call_number"))
    label = "<br>".join(cn.split(" ", 1)) if cn else (str(b.get("kdc", ""))[:1] + "00" if b.get("kdc") else "·")
    ghost = "" if b.get("owned", True) else " ghost"
    return (f'<a class="spine{ghost}" href="#b{msg_id}-{i}" style="--w:{w}px;--h:{h}px;--c:{c};--t:{t};--k:{k}">'
            f'<span class="st">{title}</span>{"" if len(title) > 7 else f'<span class="sa">{author}</span>'}'
            f'<span class="lbl">{label}</span></a>')


def item(b, i, msg_id):
    title, author = e(b.get("title")), e(b.get("author"))
    k = KDC.get(str(b.get("kdc", ""))[:1], "#B5B3AA")
    meta = author
    if b.get("pages"):
        meta += f" · {e(b['pages'])}쪽"
    if b.get("call_number") and b.get("owned", True):
        meta += f'<span class="cn" style="--k:{k}">{e(b["call_number"])}</span>'
    rows = ""
    if b.get("why"):
        rows += f'<div class="w"><b>너한테</b>{e(b["why"])}</div>'
    if b.get("caution"):
        rows += f'<div class="w"><b>걸리는 점</b>{e(b["caution"])}</div>'
    none = "" if b.get("owned", True) else '<div class="none">우리 장부엔 없어. 희망도서로 신청할 수 있어.</div>'
    return (f'<div class="item" id="b{msg_id}-{i}"><div class="n">{i + 1:02d}</div><div>'
            f'<div class="t">{title}</div><div class="m">{meta}</div>'
            f'<div class="h">{e(b.get("hook"))}</div>{rows}{none}</div></div>')


def render_user(text):
    st.markdown(f'<div class="q"><div class="lab">쪽지</div><div class="txt">{e(text)}</div></div>',
                unsafe_allow_html=True)


def render_reply(data, msg_id):
    out = [f'<div class="a"><div class="txt">{e(data.get("reply"))}</div>']
    clues = [e(c) for c in data.get("clues", []) if c][:4]
    if clues:
        out.append(f'<div class="clue"><i>읽은 것 —</i> {" / ".join(clues)}</div>')
    out.append("</div>")

    books = [b for b in data.get("books", []) if b.get("title")][:3]
    if books:
        s = seed(str(msg_id) + books[0].get("title", ""))
        left = "".join(deco(s >> (7 * j), far=j < 2) for j in range(4))
        right = "".join(deco(s >> (7 * j + 3), far=j > 2) for j in range(1, 12))
        spines = "".join(spine(b, i, msg_id) for i, b in enumerate(books))
        owned = sum(1 for b in books if b.get("owned", True))
        cap_r = "점선은 우리 장부에 없는 책" if owned < len(books) else "꽂힌 책을 누르면 설명으로 가"
        out.append(f'<div class="shelf"><div class="row">{left}{spines}{right}</div>'
                   f'<div class="shelf-cap"><span>골라 온 {len(books)}권</span><span>{cap_r}</span></div></div>')
        out.append('<div class="list">' + "".join(item(b, i, msg_id) for i, b in enumerate(books)) + "</div>")
    if data.get("question"):
        out.append(f'<div class="ask">{e(data["question"])}</div>')
    st.markdown("".join(out), unsafe_allow_html=True)


# ─────────────────────────────────────────────
# 사이드바
# ─────────────────────────────────────────────

with st.sidebar:
    st.markdown('<div class="side-h">취향 메모</div>'
                '<div class="side-p">쪽지에서 읽어 낸 것들. 아닌 건 눌러서 지우면 다음 추천부터 빠져.</div>',
                unsafe_allow_html=True)
    if ss.taste:
        for idx, clue in enumerate(list(ss.taste)):
            if st.button(f"{clue}  ✕", key=f"taste_{idx}_{clue}"):
                ss.taste.remove(clue)
                st.rerun()
    else:
        st.markdown('<div class="side-empty">아직 없어.</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    if st.button("처음부터 다시", key="reset"):
        ss.messages, ss.taste = [], []
        if "client" in ss:
            ss.chat = new_chat(ss.client)
        st.rerun()

    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    if "chat" in ss and st.button("API 키 다시 넣기", key="disconnect"):
        for k in ("chat", "client", "library_key"):
            ss.pop(k, None)
        ss.messages, ss.taste = [], []
        st.rerun()


# ─────────────────────────────────────────────
# 본문
# ─────────────────────────────────────────────

count = book_count()
count_txt = f"장부 {count:,}권" if count else ""
st.markdown(f'<div class="top"><span><b>{SERVICE_NAME}</b>&nbsp;&nbsp;{SCHOOL_NAME}</span>'
            f'<span class="count">{count_txt}</span></div>', unsafe_allow_html=True)

EXAMPLES = ["비 오는 날 같은 책", "요즘 좀 지쳤어", "해리포터 같은데 더 어두운 거", "과학인데 소설처럼 읽히는 거"]

# 키가 없으면 첫 화면에서 바로 넣는다.
if "chat" not in ss:
    st.markdown(
        '<div class="intro"><p class="big">시작하기 전에<br>열쇠 두 개만.</p>'
        '<p class="small">Gemini API 키는 사서가 생각하는 데, 국립중앙도서관 키는 장부에 없는 책을 확인하는 데 써. '
        '키는 이 창이 열려 있는 동안만 기억하고 어디에도 저장하지 않아.</p></div>',
        unsafe_allow_html=True,
    )
    with st.form("keys", border=False):
        gemini_key = st.text_input("Gemini API 키", type="password", placeholder="AIza로 시작하는 키")
        library_key = st.text_input("국립중앙도서관 API 키", type="password", placeholder="국립중앙도서관 Open API 인증키")
        st.markdown('<div class="key-help">Gemini 키는 aistudio.google.com, 도서관 키는 nl.go.kr Open API에서 받을 수 있어.</div>',
                    unsafe_allow_html=True)
        go = st.form_submit_button("연결하고 시작")
    if go:
        if not gemini_key.strip() or not library_key.strip():
            st.markdown('<div class="err">키 두 개를 모두 넣어 줘.</div>', unsafe_allow_html=True)
        elif connect(gemini_key, library_key):
            ss.messages, ss.taste = [], []
            st.rerun()
        else:
            st.markdown('<div class="err">연결하지 못했어. Gemini 키를 다시 확인해 줘.</div>', unsafe_allow_html=True)
    st.stop()

if not ss.messages:
    st.markdown(
        '<div class="intro"><p class="big">뭘 읽고 싶은지 몰라도<br>찾을 수 있어.</p>'
        '<p class="small">"그냥 좀 조용한 거", "요즘 기분이 이상해" 정도면 충분해. '
        '쪽지를 읽고 우리 도서관 장부에 있는 책 중에서 골라 올게.</p></div>'
        '<div class="ex-head">이런 쪽지도 받아</div>',
        unsafe_allow_html=True,
    )
    for i, ex in enumerate(EXAMPLES):
        if st.button(ex, key=f"ex_{i}"):
            ss.pending = ex
            st.rerun()

for idx, msg in enumerate(ss.messages):
    if msg["role"] == "user":
        render_user(msg["content"])
    else:
        render_reply(msg["data"], idx)


# ─────────────────────────────────────────────
# 질문 처리
# ─────────────────────────────────────────────

typed = st.chat_input("쪽지 쓰기")
question = typed or ss.pop("pending", None)

if question and "chat" in ss:
    ss.messages.append({"role": "user", "content": question})
    render_user(question)
    waiting = st.empty()
    waiting.markdown('<div class="wait"><span></span>장부 넘기는 중</div>', unsafe_allow_html=True)

    tools.API_KEY = ss.library_key
    prompt = question
    if ss.taste:
        prompt = f"[취향 메모: {', '.join(ss.taste)}]\n\n{question}"

    try:
        data = parse(ss.chat.send_message(prompt).text)
    except Exception as err:
        waiting.empty()
        ss.messages.pop()
        msg = ("연결이 끊겼어. 관리자 메뉴에서 다시 연결해 줘." if "closed" in str(err)
               else "지금은 답을 못 해. 잠깐 뒤에 다시 써 줘.")
        st.markdown(f'<div class="err">{msg}</div>', unsafe_allow_html=True)
        st.stop()

    for clue in data.get("clues", []):
        clue = str(clue).strip()
        if clue and clue not in ss.taste:
            ss.taste.append(clue)
    ss.taste = ss.taste[-12:]
    ss.messages.append({"role": "assistant", "data": data})
    st.rerun()
