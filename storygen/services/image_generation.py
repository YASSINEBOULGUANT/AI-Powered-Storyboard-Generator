"""Image generation service."""

import logging
from typing import Dict

import streamlit as st
import torch
from diffusers import DPMSolverMultistepScheduler, StableDiffusionPipeline

from storygen.config import settings

logger = logging.getLogger(__name__)


@st.cache_resource(show_spinner=False)
def load_image_model(style: str = "animation") -> StableDiffusionPipeline:
    """Load and cache a diffusion pipeline for the selected style."""
    model_id = settings.image_models.get(style, settings.default_image_model)
    logger.info("Loading image model %s for style %s on %s", model_id, style, settings.device)

    pipe = StableDiffusionPipeline.from_pretrained(
        model_id,
        torch_dtype=settings.dtype,
        safety_checker=None if not settings.enable_safety_checker else None,
    ).to(settings.device)

    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
    if settings.device == "cuda":
        pipe.enable_attention_slicing()
        if hasattr(pipe, "enable_vae_slicing"):
            pipe.enable_vae_slicing()
    return pipe


STYLE_PROMPTS: Dict[str, str] = {
    "pixar": "Pixar animation style, 3D animated film, vibrant colors, detailed textures, cinematic lighting, emotional scene, movie still",
    "anime": "high quality anime film, crisp linework, vibrant colors, dramatic lighting, detailed backgrounds, Miyazaki inspired, movie still",
    "ghibli": "Studio Ghibli style animation, soft colors, detailed nature scenery, whimsical atmosphere, hand-drawn feel, movie still",
    "disney": "Disney animation style, magical, colorful, expressive characters, cinematic composition, professional animation film",
    "cartoon": "cartoon animation style, exaggerated features, bold colors, smooth lines, cel shading, expressive faces, comic feel",
}


def generate_image(story: str, style: str = "ghibli", additional_style: str = "", negative_prompt: str = ""):
    """Generate an animation frame image."""
    prompt = story.split(":", 1)[1].strip() if ":" in story else story
    enhanced_prompt = f"{prompt}, {STYLE_PROMPTS.get(style, '')}, animation film frame, cinematic composition, movie still"
    if additional_style and additional_style != "none":
        enhanced_prompt += f", {additional_style}"

    neg = negative_prompt or "realistic, photograph, photorealistic, 3d render, live action, blurry, bad quality, deformed, ugly, poor lighting"

    with st.spinner(f"Generating {style} animation image..."):
        pipe = load_image_model(style)
        result = pipe(
            prompt=enhanced_prompt,
            num_inference_steps=25,
            guidance_scale=7.5,
            negative_prompt=neg,
            width=512,
            height=512,
        )

    return result.images[0]
