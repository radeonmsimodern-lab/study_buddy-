import streamlit as st
from services.ai import ask_ai, speech_model


def render(client, context):
    st.subheader("🎙️ Voice Tutor")
    st.caption("This starter version converts an audio question to text, then sends it to the AI tutor. Spoken AI replies are not included yet.")
    audio = st.audio_input("Record your question") if hasattr(st, "audio_input") else None
    if audio:
        st.audio(audio)
        if st.button("Transcribe and answer", type="primary"):
            try:
                transcription = client.audio.transcriptions.create(
                    model=speech_model(),
                    file=("question.wav", audio.getvalue(), audio.type or "audio/wav"),
                )
                transcript = transcription.text
                st.write("**You said:**", transcript)
                answer = ask_ai(client, [{"role": "user", "content": transcript}], context)
                st.markdown(answer)
            except Exception as exc:
                st.error(f"Audio transcription failed. Check the configured speech model and Groq audio availability: {exc}")
    else:
        st.info("If your Streamlit version does not show the recorder, update Streamlit using the requirements file.")
