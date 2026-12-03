import streamlit as st
from services.supabase_client import get_user_rows


def render(supabase, user):
    st.subheader("📈 Learning Progress")
    try:
        results = get_user_rows(supabase, "quiz_results", user.id)
        tasks = get_user_rows(supabase, "study_tasks", user.id)
        completed = sum(bool(t.get("is_done")) for t in tasks)
        c1, c2, c3 = st.columns(3)
        c1.metric("Quizzes completed", len(results))
        c2.metric("Tasks completed", completed)
        c3.metric("Total tasks", len(tasks))
        if results:
            st.write("**Recent quiz results**")
            for item in results[:20]:
                st.write(f"{item.get('topic', 'Quiz')}: {item.get('score', 0)}/{item.get('total', 0)}")
        else:
            st.info("Complete a quiz to start tracking your scores.")
    except Exception as exc:
        st.error(f"Could not load progress: {exc}")
