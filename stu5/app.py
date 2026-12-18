import streamlit as st

st.set_page_config(
    page_title="부평고 AI 프로젝트",
    page_icon="📚"
)

st.title("📚 나만의 AI 도서관")

st.info("현재 학생이 AI 사서를 개발하고 있습니다.")

st.write("곧 멋진 AI 사서가 찾아옵니다!")

st.progress(0, text="프로젝트 준비 중")