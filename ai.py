import os
import streamlit as st
from openai import OpenAI


def secret(name: str, default=None):
    try:
        value = st.secrets.get(name, default)
    except Exception:
        value = default
    return value or os.getenv(name, default)


def get_ai_client():
    key = secret("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY is missing. Add it to Streamlit Secrets or your environment.")
    return OpenAI(api_key=key, base_url="https://api.groq.com/openai/v1")


def text_model():
    return secret("GROQ_MODEL", "llama-3.3-70b-versatile")


def vision_model():
    return secret("GROQ_VISION_MODEL", "meta-llama/llama-4-scout-17b-16e-instruct")


def speech_model():
    return secret("GROQ_STT_MODEL", "whisper-large-v3-turbo")


def tutor_prompt(context):
    return (
        f"You are Study Buddy, a careful and patient school tutor. The student is in {context['grade']}. "
        f"Subject: {context['subject']}. Reply in {context['language']}. "
        "Use age-appropriate, clear explanations and examples. Do not invent facts. "
        "When solving a problem, show understandable steps. Encourage learning rather than copying."
    )


def ask_ai(client, messages, context, model=None, max_tokens=1400, temperature=0.4):
    response = client.chat.completions.create(
        model=model or text_model(),
        messages=[{"role": "system", "content": tutor_prompt(context)}] + messages,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return response.choices[0].message.content or "I couldn't generate a response. Please try again."
