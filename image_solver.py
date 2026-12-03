import base64
import streamlit as st
from services.ai import tutor_prompt, vision_model


def render(client, context):
    st.subheader("🖼️ Image Question Solver")
    image = st.file_uploader("Upload a clear picture of a question", type=["png", "jpg", "jpeg", "webp"])
    if image:
        st.image(image, caption="Uploaded question", use_container_width=True)
        if st.button("Solve question", type="primary"):
            try:
                encoded = base64.b64encode(image.getvalue()).decode("utf-8")
                mime = image.type or "image/jpeg"
                data_url = f"data:{mime};base64,{encoded}"
                response = client.chat.completions.create(
                    model=vision_model(),
                    messages=[
                        {"role": "system", "content": tutor_prompt(context)},
                        {"role": "user", "content": [
                            {"type": "text", "text": "Read the question in this image and explain how to solve it step by step. If any part is unclear, tell me rather than guessing."},
                            {"type": "image_url", "image_url": {"url": data_url}},
                        ]},
                    ],
                    max_tokens=1400,
                )
                st.markdown(response.choices[0].message.content or "No answer returned.")
            except Exception as exc:
                st.error(f"Image solving failed. Check that your configured Groq vision model is currently available: {exc}")
