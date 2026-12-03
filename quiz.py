import json
import streamlit as st
from services.ai import ask_ai
from services.supabase_client import save_row


def render(client, supabase, user, context):
    st.subheader("📝 AI Quiz Generator")
    topic = st.text_input("Quiz topic", placeholder="e.g. The French Revolution")
    count = st.slider("Number of questions", 3, 10, 5)
    if st.button("Generate quiz", type="primary") and topic.strip():
        prompt = (
            f"Create {count} multiple-choice questions about {topic} for {context['grade']} {context['subject']}. "
            "Return JSON only: {\"questions\":[{\"question\":\"...\",\"options\":[\"...\",\"...\",\"...\",\"...\"],\"answer_index\":0,\"explanation\":\"...\"}]}. "
            "Each question must have four distinct options and answer_index must be an integer from 0 to 3."
        )
        try:
            with st.spinner("Generating questions..."):
                raw = ask_ai(client, [{"role": "user", "content": prompt}], context, max_tokens=2200, temperature=0.3)
            data = json.loads(raw)
            valid = []
            for q in data.get("questions", []):
                if (isinstance(q.get("question"), str) and isinstance(q.get("options"), list)
                    and len(q["options"]) == 4 and isinstance(q.get("answer_index"), int)
                    and 0 <= q["answer_index"] <= 3):
                    valid.append(q)
            if not valid:
                raise ValueError("The AI did not return valid quiz questions.")
            st.session_state.current_quiz = valid
            st.session_state.quiz_attempt_id = st.session_state.get("quiz_attempt_id", 0) + 1
            st.session_state.quiz_topic = topic
        except Exception as exc:
            st.error(f"Could not generate the quiz: {exc}")
    questions = st.session_state.get("current_quiz", [])
    if questions:
        with st.form(f"quiz_form_{st.session_state.quiz_attempt_id}"):
            chosen = []
            for i, q in enumerate(questions):
                chosen.append(st.radio(f"Q{i + 1}. {q['question']}", q["options"], index=None, key=f"quiz_{st.session_state.quiz_attempt_id}_{i}"))
            submitted = st.form_submit_button("Submit quiz")
        if submitted:
            score = sum(answer == q["options"][q["answer_index"]] for answer, q in zip(chosen, questions))
            st.subheader(f"Your score: {score}/{len(questions)}")
            for i, (answer, q) in enumerate(zip(chosen, questions)):
                correct = q["options"][q["answer_index"]]
                if answer == correct:
                    st.success(f"Q{i + 1}: Correct")
                else:
                    st.error(f"Q{i + 1}: Correct answer: {correct}")
                st.caption(q.get("explanation", ""))
            try:
                save_row(supabase, "quiz_results", {
                    "user_id": user.id, "topic": st.session_state.get("quiz_topic", topic),
                    "score": score, "total": len(questions),
                })
                st.success("Your result was saved to your account.")
            except Exception as exc:
                st.warning(f"Quiz completed, but the result could not be saved: {exc}")
