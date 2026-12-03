import streamlit as st
from services.ai import ask_ai


def render(client, context):
    st.subheader("💻 Coding Tutor")
    language = st.selectbox("Programming language", ["Python", "C", "C++", "Java", "JavaScript", "HTML/CSS"])
    mode = st.selectbox("What do you need?", ["Explain a concept", "Debug my code", "Write an example", "Give me a practice problem"])
    prompt = st.text_area("Describe your coding question or paste your code", height=180)
    if st.button("Ask Coding Tutor", type="primary") and prompt.strip():
        full_prompt = (
            f"Programming language: {language}. Task: {mode}. Student level: {context['grade']}. "
            "Explain in beginner-friendly steps. For debugging, identify the likely issue and show a corrected version. "
            "Do not claim code was executed unless it was.\n\n" + prompt
        )
        try:
            with st.spinner("Working through your coding question..."):
                answer = ask_ai(client, [{"role": "user", "content": full_prompt}], context, max_tokens=1800)
            st.markdown(answer)
        except Exception as exc:
            st.error(f"Coding tutor request failed: {exc}")
