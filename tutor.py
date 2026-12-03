import streamlit as st
from services.ai import ask_ai
from services.supabase_client import save_row


def render(client, supabase, user, context):
    st.subheader("💬 AI Tutor")
    st.caption("Ask a question, request an explanation, or use hint mode.")
    hint_mode = st.toggle("Hint mode — guide me instead of giving the full answer")
    if "tutor_history" not in st.session_state:
        st.session_state.tutor_history = []
    for item in st.session_state.tutor_history:
        with st.chat_message(item["role"]):
            st.markdown(item["content"])
    prompt = st.chat_input("Type your study question...")
    if prompt:
        st.session_state.tutor_history.append({"role": "user", "content": prompt})
        messages = st.session_state.tutor_history[-10:].copy()
        if hint_mode:
            messages.insert(0, {"role": "system", "content": "Give one hint at a time. Do not reveal the final answer immediately."})
        try:
            with st.spinner("Thinking..."):
                answer = ask_ai(client, messages, context)
            st.session_state.tutor_history.append({"role": "assistant", "content": answer})
            try:
                save_row(supabase, "chat_messages", {"user_id": user.id, "role": "user", "content": prompt, "module": "tutor"})
                save_row(supabase, "chat_messages", {"user_id": user.id, "role": "assistant", "content": answer, "module": "tutor"})
            except Exception:
                st.warning("The answer worked, but chat history could not be saved. Check your database table setup.")
            st.rerun()
        except Exception as exc:
            st.error(f"AI request failed: {exc}")
    if st.button("Clear this chat"):
        st.session_state.tutor_history = []
        st.rerun()
