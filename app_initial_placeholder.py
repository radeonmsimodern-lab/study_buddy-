import streamlit as st

from services.ai import get_ai_client
from services.supabase_client import get_supabase
from features.auth import render_auth, render_logout
from features import (
    tutor, pdf_qa, image_solver, quiz, notes, flashcards,
    planner, progress, voice, coding,
)

st.set_page_config(page_title="Study Buddy AI", page_icon="📚", layout="wide")

st.title("📚 Study Buddy AI")
st.caption("Your personal AI learning workspace")

try:
    supabase = get_supabase()
    ai_client = get_ai_client()
except Exception as exc:
    st.error(str(exc))
    st.info("Follow SETUP.md / README.md to add your Supabase and Groq secrets.")
    st.stop()

if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:
    render_auth(supabase)
    st.stop()

user = st.session_state.user

with st.sidebar:
    st.success(f"Signed in: {user.email}")
    language = st.selectbox("Response language", ["English", "Hindi", "Hinglish"], key="language")
    grade = st.selectbox("Class", [f"Class {i}" for i in range(5, 13)], index=4, key="grade")
    subject = st.selectbox(
        "Main subject",
        ["General", "Maths", "Science", "Physics", "Chemistry", "Biology", "Social Science", "English", "Computer Science"],
        key="subject",
    )
    st.divider()
    page = st.radio(
        "Study tools",
        ["Dashboard", "AI Tutor", "PDF Assistant", "Image Solver", "Quiz Generator", "AI Notes", "Flashcards", "Study Planner", "Progress", "Voice Tutor", "Coding Tutor"],
    )
    render_logout(supabase)

context = {"language": language, "grade": grade, "subject": subject}

if page == "Dashboard":
    st.subheader("Welcome to your study space")
    st.write("Choose a tool from the sidebar to start learning.")
    cols = st.columns(3)
    cards = [
        ("💬 AI Tutor", "Ask questions and learn step by step."),
        ("📄 PDF Assistant", "Ask questions about your study material."),
        ("🧠 Quiz Generator", "Generate practice questions and track scores."),
        ("🖼️ Image Solver", "Upload a question image for help."),
        ("📝 AI Notes", "Turn a topic or text into revision notes."),
        ("📈 Progress", "Review your saved quiz scores and tasks."),
    ]
    for i, (title, description) in enumerate(cards):
        with cols[i % 3]:
            st.info(f"**{title}**\n\n{description}")
    st.caption("AI can make mistakes. Check important facts with your teacher or textbook.")
elif page == "AI Tutor":
    tutor.render(ai_client, supabase, user, context)
elif page == "PDF Assistant":
    pdf_qa.render(ai_client, supabase, user, context)
elif page == "Image Solver":
    image_solver.render(ai_client, context)
elif page == "Quiz Generator":
    quiz.render(ai_client, supabase, user, context)
elif page == "AI Notes":
    notes.render(ai_client, supabase, user, context)
elif page == "Flashcards":
    flashcards.render(ai_client, supabase, user, context)
elif page == "Study Planner":
    planner.render(supabase, user)
elif page == "Progress":
    progress.render(supabase, user)
elif page == "Voice Tutor":
    voice.render(ai_client, context)
elif page == "Coding Tutor":
    coding.render(ai_client, context)
