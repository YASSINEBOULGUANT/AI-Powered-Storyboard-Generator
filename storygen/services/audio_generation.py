"""Audio generation service."""

import time
from pathlib import Path

import streamlit as st
from gtts import gTTS

from storygen.config import settings


def generate_audio(text: str, language: str) -> bytes:
    """Generate an mp3 narration for the story."""
    lang_code = "fr" if language == "fr" else "en"
    settings.temp_dir.mkdir(exist_ok=True, parents=True)
    audio_path = Path(settings.temp_dir) / f"story_{int(time.time())}.mp3"

    with st.spinner("Generating audio..."):
        tts = gTTS(text=text, lang=lang_code, slow=False)
        tts.save(audio_path)

    with open(audio_path, "rb") as handle:
        return handle.read()
