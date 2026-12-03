import streamlit as st
from services.ai import ask_ai
from services.supabase_client import save_row


def render(client, supabase, user, context):
    st.subheader("📝 AI Notes Maker")
    source = st.text_area("Enter a topic or paste your study material", height=180)
    style = st.selectbox("Notes style", ["Short revision notes", "Detailed notes", "Exam-focused notes", "Question-and-answer notes"])
    if st.button("Create notes", type="primary") and source.strip():
        prompt = f"Create {style} for {context['grade']} students about the following. Use headings, key terms and concise bullet points. Do not add unsupported facts.\n\n{source}"
        try:
            with st.spinner("Making notes..."):
                result = ask_ai(client, [{"role": "user", "content": prompt}], context, max_tokens=1800)
            st.markdown(result)
            st.download_button("Download notes as text", result, file_name="study_notes.txt", mime="text/plain")
            try:
                save_row(supabase, "study_notes", {"user_id": user.id, "title": "AI notes", "content": result})
            except Exception:
                st.caption("Notes generated. Database saving is unavailable until the study_notes table is created.")
        except Exception as exc:
            st.error(f"Could not create notes: {exc}")
