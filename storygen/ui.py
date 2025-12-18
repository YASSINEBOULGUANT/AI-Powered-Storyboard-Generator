"""Streamlit UI and orchestration."""

import base64
import io
import logging
import time

import streamlit as st

from storygen.config import settings
from storygen.services.audio_generation import generate_audio
from storygen.services.image_generation import generate_image
from storygen.services.memory import clear_memory
from storygen.services.text_generation import refine_scene_description, split_story_into_scenes
from storygen.styles import BASE_CSS

logger = logging.getLogger(__name__)


def _set_page_config() -> None:
    st.set_page_config(
        page_title=settings.page_title,
        page_icon="SG",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def _load_css() -> None:
    st.markdown(BASE_CSS, unsafe_allow_html=True)


def _story_section() -> tuple[str, str, str, str]:
    st.subheader("Animation Script")
    creation_mode = st.radio(
        "Que veux-tu generer ?",
        ["Image unique", "Histoire complete"],
        horizontal=True,
    )
    animation_style = st.selectbox("Animation Style", ["ghibli", "pixar", "anime", "disney", "cartoon"], format_func=str.capitalize)
    st.session_state.mode = creation_mode

    prompt_for_image = st.session_state.get("story", "")
    raw_scene = st.session_state.get("raw_scene", "")

    if creation_mode == "Image unique":
        st.info("Decris ta scene: le LLM la reformule pour le modele d'image avant la generation.")
        raw_scene = st.text_area("Description de la scene", value=raw_scene, height=150)
        st.session_state.raw_scene = raw_scene
        if raw_scene:
            prompt_for_image = raw_scene

        if st.button("Corriger la scene avec le LLM"):
            refined = refine_scene_description(raw_scene, animation_style)
            st.session_state.story = refined
            st.session_state.language = "en"
            st.session_state.scenes = []
            prompt_for_image = refined
            if refined:
                st.session_state.last_refined_raw = raw_scene
                st.session_state.last_refined_scene = refined
                st.success("Description corrigee, prete pour la generation d'image.")
    else:
        st.info("Decris l'histoire globale, le LLM la decoupera en plusieurs scenes (images).")
        story_text = st.text_area("Pitch de l'histoire", height=180)
        scene_count = st.slider("Nombre de scenes a generer", min_value=2, max_value=8, value=4)
        if st.button("Decouper l'histoire en scenes"):
            scenes = split_story_into_scenes(story_text, animation_style, scene_count)
            st.session_state.scenes = scenes
            st.session_state.language = "en"
            if scenes:
                st.session_state.story = scenes[0]
                prompt_for_image = scenes[0]
                st.success(f"{len(scenes)} scenes proposees.")
            else:
                st.warning("Aucune scene generee. Ajoute plus de details et reessaie.")

    if creation_mode == "Histoire complete" and st.session_state.get("scenes"):
        st.markdown("### Scenes proposees")
        for idx, scene in enumerate(st.session_state.scenes, start=1):
            st.markdown(f"**Scene {idx}:** {scene}")
        scene_choice = st.selectbox(
            "Choisis la scene a illustrer",
            options=list(range(len(st.session_state.scenes))),
            format_func=lambda i: f"Scene {i + 1}",
        )
        prompt_for_image = st.session_state.scenes[scene_choice]
        st.session_state.story = prompt_for_image

    if prompt_for_image:
        st.markdown(f'<div class="story-container">{prompt_for_image}</div>', unsafe_allow_html=True)

    return creation_mode, animation_style, prompt_for_image, raw_scene


def _audio_section(story_text: str) -> None:
    if not story_text:
        st.info("Ajoute ou selectionne une scene pour generer la voix.")
        return

    audio_language = st.selectbox("Audio Language", ["en", "fr"], format_func=lambda x: "English" if x == "en" else "Francais")
    if st.button("Generate Character Voice"):
        audio_data = generate_audio(story_text, audio_language)
        if audio_data:
            st.audio(audio_data, format="audio/mp3")


def _image_section(creation_mode: str, animation_style: str, story_text: str, raw_scene: str) -> None:
    st.subheader("Animation Frame Generator")
    animation_modifiers = [
        "none",
        "sunset lighting, golden hour",
        "dramatic scene, emotional moment",
        "magical effects, glowing particles",
        "action sequence, dynamic composition",
        "fantasy landscape, detailed background",
        "vibrant colors, stylized artwork",
    ]
    style_modifier = st.selectbox(
        "Animation Style Enhancer",
        animation_modifiers,
        format_func=lambda x: "None" if x == "none" else x,
        help="Choose a style modifier to enhance your animation frame",
    )
    with st.expander("Advanced Settings"):
        negative_prompt = st.text_area(
            "Negative Prompt (elements to avoid)",
            value="realistic, photograph, photorealistic, 3d render, deformed, ugly, bad anatomy, worst quality, low quality",
            help="Specify elements you don't want in your animation frame",
        )

    if st.button("Generate Animation Frame"):
        base_prompt = raw_scene if creation_mode == "Image unique" else story_text
        if not base_prompt.strip():
            st.info("Ajoute une scene (unique ou issue du decoupage) pour generer l'image.")
            return

        story_for_image = base_prompt.strip()
        if creation_mode == "Image unique":
            already_refined = (
                st.session_state.get("last_refined_raw") == base_prompt.strip()
                and st.session_state.get("last_refined_scene")
            )
            if already_refined:
                story_for_image = st.session_state["last_refined_scene"]
            else:
                story_for_image = refine_scene_description(base_prompt, animation_style)
                st.session_state.last_refined_raw = base_prompt.strip()
                st.session_state.last_refined_scene = story_for_image
            st.session_state.story = story_for_image
            st.session_state.language = "en"
            st.session_state.scenes = []

        st.session_state.image = generate_image(
            story_for_image,
            animation_style,
            style_modifier,
            negative_prompt,
        )

    if creation_mode == "Histoire complete" and st.session_state.get("scenes"):
        st.markdown("### Generer toutes les scenes + voix")
        if st.button("Generer le storyboard complet"):
            st.session_state.storyboard = []
            with st.spinner("Generation des scenes et de la narration..."):
                for scene in st.session_state.scenes:
                    refined_scene = refine_scene_description(scene, animation_style)
                    image = generate_image(refined_scene, animation_style, style_modifier, negative_prompt)
                    audio_bytes = generate_audio(refined_scene, st.session_state.language)
                    st.session_state.storyboard.append(
                        {
                            "scene": refined_scene,
                            "image_bytes": _image_to_bytes(image),
                            "audio_bytes": audio_bytes,
                            "duration": _estimate_audio_duration(refined_scene),
                        }
                    )
            st.success(f"{len(st.session_state.storyboard)} scenes generees.")

        _storyboard_player()

    if "image" in st.session_state and st.session_state.image is not None:
        _render_image(st.session_state.image)


def _render_image(image) -> None:
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    img_bytes = buffered.getvalue()

    img_b64 = base64.b64encode(img_bytes).decode()
    st.markdown(f'<div class="image-container"><img src="data:image/png;base64,{img_b64}" width="100%"/></div>', unsafe_allow_html=True)
    st.download_button(
        label="Download Animation Frame",
        data=img_bytes,
        file_name="animation_frame.png",
        mime="image/png",
    )


def _image_to_bytes(image) -> bytes:
    """Convert a PIL image to raw bytes."""
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    return buffered.getvalue()


def _estimate_audio_duration(text: str) -> float:
    """Roughly estimate narration duration in seconds based on word count."""
    words = len(text.split())
    return max(3.0, words / 2.5)


def _storyboard_player() -> None:
    """Play generated scenes sequentially with audio."""
    storyboard = st.session_state.get("storyboard") or []
    if not storyboard:
        return

    st.markdown("### Lecture sequentielle des scenes")
    autoplay = st.checkbox("Lecture automatique", value=True)
    if st.button("Lancer la lecture sequentielle"):
        placeholder = st.empty()
        for idx, item in enumerate(storyboard, start=1):
            img_b64 = base64.b64encode(item["image_bytes"]).decode()
            audio_b64 = base64.b64encode(item["audio_bytes"]).decode()
            with placeholder.container():
                st.markdown(f"**Scene {idx}**")
                st.markdown(f'<div class="story-container">{item["scene"]}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="image-container"><img src="data:image/png;base64,{img_b64}" width="100%"/></div>', unsafe_allow_html=True)
                st.markdown(
                    f'<audio {"autoplay" if autoplay else ""} controls>'
                    f'<source src="data:audio/mp3;base64,{audio_b64}" type="audio/mpeg">'
                    "Votre navigateur ne supporte pas l'audio."
                    "</audio>",
                    unsafe_allow_html=True,
                )
            wait_time = item["duration"]
            if autoplay:
                time.sleep(wait_time)
            else:
                st.info("Appuie sur 'Lancer la lecture sequentielle' pour passer a la scene suivante.")
                break


def _about_section() -> None:
    st.subheader("About StoryGen Animation Studio")
    st.markdown(
        """
        StoryGen Animation Studio helps you craft animation-style scenes:
        - Generate scene descriptions in English with animation-flavored prompts.
        - Render frames in styles such as Studio Ghibli, Pixar, Anime, Disney, or Cartoon.
        - Add stylistic modifiers and negative prompts to refine results.
        - Produce narration audio in English or French.
        """
    )


def render_app() -> None:
    _set_page_config()
    _load_css()

    if "story" not in st.session_state:
        st.session_state.story = ""
    if "language" not in st.session_state:
        st.session_state.language = "en"
    if "image" not in st.session_state:
        st.session_state.image = None
    if "scenes" not in st.session_state:
        st.session_state.scenes = []
    if "raw_scene" not in st.session_state:
        st.session_state.raw_scene = ""
    if "last_refined_raw" not in st.session_state:
        st.session_state.last_refined_raw = ""
    if "last_refined_scene" not in st.session_state:
        st.session_state.last_refined_scene = ""
    if "storyboard" not in st.session_state:
        st.session_state.storyboard = []

    st.title("StoryGen Animation Studio")
    st.write("Create animated stories, film-style images, and narration with AI.")

    with st.sidebar:
        st.header("Animation Studio Options")
        device_info = "GPU available" if settings.device == "cuda" else "CPU mode (slower)"
        st.info(device_info)
        if st.button("Clear Memory"):
            clear_memory()
            st.success("Memory cleared")

    tab1, tab2 = st.tabs(["Create Animation", "About"])
    with tab1:
        col1, col2 = st.columns([3, 2])
        with col1:
            creation_mode, animation_style, prompt_for_image, raw_scene = _story_section()
            _audio_section(prompt_for_image)
        with col2:
            _image_section(creation_mode, animation_style, prompt_for_image, raw_scene)
    with tab2:
        _about_section()
