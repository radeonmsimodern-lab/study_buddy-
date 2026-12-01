import json
import os

import streamlit as st
from openai import OpenAI

# ---------- Page setup ----------
LOGO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png")
HAS_LOGO = os.path.exists(LOGO_PATH)

st.set_page_config(
    page_title="Study Buddy AI",
    page_icon=LOGO_PATH if HAS_LOGO else "📚",  # icon in the browser tab
    layout="centered",
)

if HAS_LOGO:
    # logo at the top of the sidebar
    st.logo(LOGO_PATH, size="large")

# Models are tried in order. If Groq retires one, the app moves to the next.
MODELS = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
]
BASE_URL = "https://api.groq.com/openai/v1"

# ---------- Sidebar: settings ----------
st.sidebar.title("⚙️ Settings")

api_key = os.getenv("GROQ_API_KEY") or st.sidebar.text_input(
    "Groq API key", type="password", help="Get a free key at console.groq.com/keys"
)
language = st.sidebar.selectbox("Language", ["English", "Hindi", "Hinglish (Hindi + English)"])
grade = st.sidebar.selectbox("Your class", [f"Class {i}" for i in range(5, 13)], index=4)
subject = st.sidebar.selectbox(
    "Subject",
    ["General", "Maths", "Science", "Physics", "Chemistry", "Biology",
     "Social Science", "English", "Computer Science"],
)

if not api_key:
    st.title("📚 Study Buddy AI")
    st.info("Add your free Groq API key in the sidebar to start. Get one at console.groq.com/keys")
    st.stop()

client = OpenAI(base_url=BASE_URL, api_key=api_key)

BASE_PERSONA = (
    f"You are Study Buddy, a friendly and patient tutor for a student in {grade}. "
    f"Subject focus: {subject}. Reply in {language}. "
    "Use simple words, short paragraphs, and examples from everyday Indian life when helpful. "
    "Be accurate. If you are not sure about something, say so instead of guessing."
)


def ask(system_prompt, messages, json_mode=False, temperature=0.5):
    """Send a request to the model and return the reply text."""
    last_error = None
    for model in MODELS:
        kwargs = {}
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        if "gpt-oss" in model:
            # keeps the "thinking" short so answers are fast and not cut off
            kwargs["extra_body"] = {"reasoning_effort": "low"}
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "system", "content": system_prompt}] + messages,
                temperature=temperature,
                max_tokens=4000,
                **kwargs,
            )
            return resp.choices[0].message.content or ""
        except Exception as e:  # network error, bad key, rate limit, retired model...
            last_error = e
            text = str(e).lower()
            model_problem = (
                "model" in text
                and ("does not exist" in text or "decommissioned" in text or "not found" in text)
            )
            if not model_problem:
                break  # a different problem (key, limit, internet): trying other models won't help
    return f"⚠️ Something went wrong: {last_error}"


# ---------- Session state ----------
st.session_state.setdefault("chat", [])
st.session_state.setdefault("quiz", [])
st.session_state.setdefault("quiz_id", 0)

if HAS_LOGO:
    col_logo, col_title = st.columns([1, 6], vertical_alignment="center")
    col_logo.image(LOGO_PATH, width=70)
    col_title.title("Study Buddy AI")
else:
    st.title("📚 Study Buddy AI")
st.caption("Your personal tutor. Ask doubts, get simple explanations, and test yourself.")

tab_chat, tab_explain, tab_quiz = st.tabs(["💬 Ask a doubt", "🧒 Explain simply", "📝 Quiz me"])

# ---------- Tab 1: Chat ----------
with tab_chat:
    hint_mode = st.toggle(
        "Hint mode (guide me, don't give the full answer)",
        help="Great for homework: the tutor gives hints and asks you questions.",
    )

    if st.button("🗑️ Clear chat"):
        st.session_state.chat = []
        st.rerun()

    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_msg = st.chat_input("Type your question here...")
    if user_msg:
        st.session_state.chat.append({"role": "user", "content": user_msg})
        with st.chat_message("user"):
            st.markdown(user_msg)

        system = BASE_PERSONA
        if hint_mode:
            system += (
                " The student is doing homework. Do NOT give the final answer directly. "
                "Give one hint or ask one guiding question at a time, and let them try."
            )
        else:
            system += " Explain step by step, then end with one short check-question."

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                # keep only the last 10 messages to save tokens
                reply = ask(system, st.session_state.chat[-10:])
            st.markdown(reply)
        st.session_state.chat.append({"role": "assistant", "content": reply})

# ---------- Tab 2: Explain simply ----------
with tab_explain:
    topic = st.text_input("What topic do you want explained?", placeholder="e.g. Photosynthesis")
    style = st.radio(
        "Explain it like...",
        ["I'm 10 years old", "I'm in my class level", "I'm revising before an exam"],
        horizontal=True,
    )
    if st.button("Explain it", type="primary") and topic.strip():
        prompt = (
            f"Explain this topic: {topic}\n"
            f"Level: explain it like {style}.\n"
            "Format:\n"
            "1. A simple explanation\n"
            "2. A real-life analogy\n"
            "3. Three key points to remember\n"
            "4. One fun fact"
        )
        with st.spinner("Preparing explanation..."):
            st.markdown(ask(BASE_PERSONA, [{"role": "user", "content": prompt}]))

# ---------- Tab 3: Quiz ----------
with tab_quiz:
    q_topic = st.text_input("Quiz topic", placeholder="e.g. Newton's laws of motion")
    num_q = st.slider("Number of questions", 3, 10, 5)

    if st.button("Generate quiz", type="primary") and q_topic.strip():
        prompt = (
            f"Create {num_q} multiple-choice questions on: {q_topic}, suitable for {grade} {subject}. "
            "Return ONLY valid JSON in exactly this format:\n"
            '{"questions": [{"question": "...", "options": ["A", "B", "C", "D"], '
            '"answer_index": 0, "explanation": "..."}]}\n'
            "Each question must have exactly 4 options. answer_index is 0 to 3."
        )
        with st.spinner("Creating your quiz..."):
            raw = ask(BASE_PERSONA, [{"role": "user", "content": prompt}], json_mode=True, temperature=0.4)
        try:
            data = json.loads(raw)
            questions = [
                q for q in data["questions"]
                if len(q.get("options", [])) == 4 and q.get("answer_index") in (0, 1, 2, 3)
            ]
            if not questions:
                raise ValueError("No valid questions")
            st.session_state.quiz = questions
            st.session_state.quiz_id += 1  # new keys so old answers reset
        except Exception:
            st.error("Couldn't build the quiz this time. Please try again.")

    if st.session_state.quiz:
        with st.form(f"quiz_form_{st.session_state.quiz_id}"):
            for i, q in enumerate(st.session_state.quiz):
                st.radio(
                    f"**Q{i + 1}. {q['question']}**",
                    q["options"],
                    index=None,
                    key=f"q_{st.session_state.quiz_id}_{i}",
                )
            submitted = st.form_submit_button("Submit answers")

        if submitted:
            score = 0
            for i, q in enumerate(st.session_state.quiz):
                chosen = st.session_state.get(f"q_{st.session_state.quiz_id}_{i}")
                correct = q["options"][q["answer_index"]]
                if chosen == correct:
                    score += 1
                    st.success(f"Q{i + 1}: Correct ✅")
                else:
                    st.error(f"Q{i + 1}: Your answer: {chosen or 'not answered'} | Correct: {correct}")
                st.caption(q.get("explanation", ""))

            total = len(st.session_state.quiz)
            st.subheader(f"Your score: {score} / {total}")
            if score == total:
                st.balloons()

st.sidebar.markdown("---")
st.sidebar.caption("AI can make mistakes. Double-check important facts with your textbook.")
