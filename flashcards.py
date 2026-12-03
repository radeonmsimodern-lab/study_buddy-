import json
import streamlit as st
from services.ai import ask_ai
from services.supabase_client import save_row


def render(client, supabase, user, context):
    st.subheader("🗂️ Flashcards")
    topic = st.text_input("Topic for flashcards")
    count = st.slider("Number of cards", 3, 15, 8)
    if st.button("Generate flashcards", type="primary") and topic.strip():
        prompt = f"Create {count} study flashcards about {topic}. Return JSON only in format {{\"cards\":[{{\"front\":\"question or term\",\"back\":\"short answer\"}}]}}."
        try:
            raw = ask_ai(client, [{"role": "user", "content": prompt}], context, max_tokens=1800, temperature=0.3)
            cards = json.loads(raw).get("cards", [])
            cards = [c for c in cards if isinstance(c.get("front"), str) and isinstance(c.get("back"), str)]
            if not cards:
                raise ValueError("No valid flashcards returned")
            st.session_state.flashcards = cards
            st.session_state.flashcard_index = 0
        except Exception as exc:
            st.error(f"Could not generate flashcards: {exc}")
    cards = st.session_state.get("flashcards", [])
    if cards:
        index = st.session_state.flashcard_index % len(cards)
        card = cards[index]
        st.markdown(f"**Card {index + 1} of {len(cards)}**")
        with st.container(border=True):
            st.subheader(card["front"])
            if st.toggle("Show answer", key=f"flash_show_{index}"):
                st.write(card["back"])
        left, right = st.columns(2)
        if left.button("← Previous", use_container_width=True):
            st.session_state.flashcard_index = (index - 1) % len(cards)
            st.rerun()
        if right.button("Next →", use_container_width=True):
            st.session_state.flashcard_index = (index + 1) % len(cards)
            st.rerun()
        if st.button("Save this set"):
            try:
                save_row(supabase, "flashcard_sets", {"user_id": user.id, "title": "Flashcards", "cards": cards})
                st.success("Flashcard set saved.")
            except Exception as exc:
                st.error(f"Could not save flashcards: {exc}")
