from datetime import date
import streamlit as st
from services.supabase_client import save_row, get_user_rows


def render(supabase, user):
    st.subheader("📅 Study Planner")
    with st.form("new_task"):
        title = st.text_input("Task or study goal")
        due = st.date_input("Due date", value=date.today())
        priority = st.selectbox("Priority", ["Normal", "High", "Low"])
        submitted = st.form_submit_button("Add task")
    if submitted and title.strip():
        try:
            save_row(supabase, "study_tasks", {"user_id": user.id, "title": title.strip(), "due_date": due.isoformat(), "priority": priority, "is_done": False})
            st.success("Task added.")
            st.rerun()
        except Exception as exc:
            st.error(f"Could not save task: {exc}")
    st.divider()
    st.write("**Your tasks**")
    try:
        tasks = get_user_rows(supabase, "study_tasks", user.id)
        if not tasks:
            st.info("No tasks yet. Add your first study task above.")
        for task in tasks:
            done = st.checkbox(f"{task['title']} — due {task.get('due_date', 'not set')} · {task.get('priority', 'Normal')}", value=task.get("is_done", False), key=f"task_{task['id']}")
            if done != task.get("is_done", False):
                supabase.table("study_tasks").update({"is_done": done}).eq("id", task["id"]).eq("user_id", user.id).execute()
                st.rerun()
    except Exception as exc:
        st.error(f"Could not load tasks: {exc}")
