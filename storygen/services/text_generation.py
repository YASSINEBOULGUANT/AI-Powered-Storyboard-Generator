"""Text generation service."""

import logging
import random
import re
from typing import Dict, List

import streamlit as st
from transformers import pipeline

from storygen.config import settings

logger = logging.getLogger(__name__)


@st.cache_resource(show_spinner=False)
def load_text_model():
    """Lazy-load and cache the text generation model."""
    try:
        logger.info("Loading text model %s on %s", settings.text_model_id, settings.device)
        model = pipeline(
            "text2text-generation",
            model=settings.text_model_id,
            device=0 if settings.device == "cuda" else -1,
            torch_dtype=settings.dtype,
        )
        return model
    except Exception as exc:  # noqa: BLE001
        logger.warning("Primary model failed: %s. Falling back to %s", exc, settings.text_model_fallback)
        fallback = pipeline(
            "text2text-generation",
            model=settings.text_model_fallback,
            device=0 if settings.device == "cuda" else -1,
            torch_dtype=settings.dtype,
        )
        return fallback


CHARACTER_NAMES: Dict[str, list[str]] = {
    "pixar": ["Spark", "Bolt", "Luna", "Cosmo", "Rex", "Dash", "Joy", "Nova", "Buzz", "Woody"],
    "anime": ["Hiro", "Aki", "Yuki", "Zen", "Kira", "Mako", "Sora", "Ryu", "Aoi", "Taki"],
    "ghibli": ["Sora", "Kiki", "Haku", "Ponyo", "Sen", "Naoko", "Mei", "Totoro", "Moro", "Ashitaka"],
    "disney": ["Aurora", "Flora", "Jasmine", "Nala", "Simba", "Ariel", "Elsa", "Merida", "Tiana", "Mulan"],
    "cartoon": ["Finn", "Jake", "Bubbles", "Mojo", "Dexter", "Blossom", "Courage", "Daphne", "Garnet", "Steven"],
}


def generate_story(theme: str, animation_style: str) -> str:
    """Generate a concise animation scene description."""
    model = load_text_model()
    char_name = random.choice(CHARACTER_NAMES.get(animation_style, ["Hero", "Nova", "Luna", "Echo", "Spark"]))
    prompt = (
        f"Write an animation scene description about {theme} in {animation_style} style. "
        f"Format: '{char_name}: ' followed by a concise visual description. "
        "Maximum 150 characters. Respond only with the scene description."
    )

    with st.spinner("Generating scene description..."):
        result = model(prompt, max_length=75, do_sample=True, temperature=0.9)

    story = _extract_text(result)
    story = story.strip().replace(prompt, "").strip()
    if char_name not in story:
        story = f"{char_name}: {story}"
    if not story or len(story) < 10:
        story = _fallback_story(animation_style, char_name)
    if len(story) > 150:
        story = story[:147] + "..."

    logger.info("Generated story: %s", story[:80])
    return story


def _extract_text(result) -> str:
    """Normalize pipeline outputs to text."""
    if isinstance(result, list) and result:
        first = result[0]
        if isinstance(first, dict) and "generated_text" in first:
            return str(first["generated_text"])
        return str(first)
    return str(result)


def _fallback_story(style: str, char_name: str) -> str:
    fallbacks = {
        "pixar": f"{char_name}: a small robot explores an abandoned planet, discovering nature with wide curious eyes.",
        "anime": f"{char_name}: the young samurai faces a fire dragon with a glowing sword under the moonlight.",
        "ghibli": f"{char_name}: a child and a magical cat travel through an enchanted forest full of glowing spirits.",
        "disney": f"{char_name}: the princess sings by a crystal lake, surrounded by dancing fantastic creatures.",
        "cartoon": f"{char_name}: a hero with flaming hair jumps across rooftops in a colorful city at sunset.",
    }
    return fallbacks.get(style, f"{char_name}: in a magical world, the character lives an extraordinary adventure.")


def refine_scene_description(description: str, animation_style: str) -> str:
    """Send a user-written scene to the LLM to clarify and enrich it for image generation."""
    if not description.strip():
        return ""

    model = load_text_model()
    prompt = (
        "Improve this animation scene so an image generation model understands it clearly. "
        f"Keep it concise (under 90 words) and align with a {animation_style} film style. "
        "Return only the improved scene description."
        f"\nScene: {description.strip()}"
    )

    with st.spinner("Affinage de la description avec le LLM..."):
        result = model(prompt, max_length=200, do_sample=True, temperature=0.7)

    cleaned = _extract_text(result).strip()
    # Avoid runaway generations
    return cleaned[:600] if len(cleaned) > 600 else cleaned


def split_story_into_scenes(story_description: str, animation_style: str, scene_count: int = 4) -> List[str]:
    """Convert a long story idea into several concise scenes."""
    if not story_description.strip():
        return []

    model = load_text_model()
    prompt = (
        f"Break the animated story below into {scene_count} numbered visual scenes for illustration. "
        f"Each scene must be vivid, 1-2 sentences, and fit a {animation_style} animation film tone. "
        "Keep scenes under 80 words. Respond with numbered scenes, one per line."
        f"\nStory: {story_description.strip()}"
    )

    with st.spinner("Découpage de l'histoire en scènes via le LLM..."):
        result = model(prompt, max_length=max(scene_count * 120, 200), do_sample=True, temperature=0.65)

    scenes_text = _extract_text(result)
    scenes = _parse_scenes(scenes_text, scene_count)
    return scenes


def _parse_scenes(raw_text: str, max_scenes: int) -> List[str]:
    """Extract clean scene lines from a numbered or bulleted LLM response."""
    lines = re.split(r"\n+", raw_text)
    scenes: List[str] = []
    for line in lines:
        cleaned = re.sub(r"^\s*(\d+[\).\:\-]\s*)", "", line).strip()
        if cleaned:
            scenes.append(cleaned)
            if len(scenes) >= max_scenes:
                break
    if not scenes and raw_text.strip():
        scenes.append(raw_text.strip())
    return scenes
