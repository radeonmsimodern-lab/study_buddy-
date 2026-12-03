import io
import streamlit as st
import fitz
from services.ai import ask_ai


def extract_pdf_text(file_bytes):
    doc = fitz.open(stream=io.BytesIO(file_bytes), filetype="pdf")
    pages = [page.get_text("text") for page in doc]
    return "\n\n".join(f"[Page {i + 1}]\n{text}" for i, text in enumerate(pages) if text.strip())


def render(client, supabase, user, context):
    st.subheader("📄 PDF Question Answering")
    uploaded = st.file_uploader("Upload a text-based PDF", type=["pdf"], key="pdf_upload")
    if uploaded:
        try:
            text = extract_pdf_text(uploaded.getvalue())
            if not text.strip():
                st.error("No selectable text was found. This may be a scanned PDF; OCR is not included in this starter version.")
                return
            st.session_state.pdf_text = text[:80000]
            st.session_state.pdf_name = uploaded.name
            st.success(f"Read {uploaded.name}. Extracted text from the PDF.")
        except Exception as exc:
            st.error(f"Could not read this PDF: {exc}")
    if st.session_state.get("pdf_text"):
        st.caption(f"Current document: {st.session_state.get('pdf_name', 'Uploaded PDF')}")
        question = st.text_input("Ask a question about this PDF")
        if st.button("Ask about PDF", type="primary") and question.strip():
            prompt = (
                "Answer the student's question using only the supplied PDF text. "
                "If the answer is not in the document, say that clearly. Include page references when available.\n\n"
                f"PDF TEXT:\n{st.session_state.pdf_text}\n\nQUESTION:\n{question}"
            )
            try:
                with st.spinner("Searching the document and preparing an answer..."):
                    answer = ask_ai(client, [{"role": "user", "content": prompt}], context, max_tokens=1600)
                st.markdown(answer)
            except Exception as exc:
                st.error(f"Could not answer from the PDF: {exc}")
        if st.button("Remove current PDF"):
            st.session_state.pop("pdf_text", None)
            st.session_state.pop("pdf_name", None)
            st.rerun()
