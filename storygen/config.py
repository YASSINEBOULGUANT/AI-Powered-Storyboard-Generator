"""Configuration handling for StoryGen."""

import os
from dataclasses import dataclass, field
from pathlib import Path

import torch

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:  # pragma: no cover
    load_dotenv = None

BASE_DIR = Path(__file__).resolve().parents[1]

if load_dotenv is not None:
    load_dotenv(dotenv_path=BASE_DIR / ".env", override=False)


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables."""

    page_title: str = "StoryGen AI - Animation Edition"
    text_model_id: str = os.getenv("TEXT_MODEL_ID", "google/flan-t5-base")
    text_model_fallback: str = os.getenv("TEXT_MODEL_FALLBACK", "google/mt5-small")
    image_models: dict = field(
        default_factory=lambda: {
            "pixar": os.getenv("IMAGE_MODEL_PIXAR", "CompVis/stable-diffusion-v1-4"),
            "anime": os.getenv("IMAGE_MODEL_ANIME", "CompVis/stable-diffusion-v1-4"),
            "ghibli": os.getenv("IMAGE_MODEL_GHIBLI", "CompVis/stable-diffusion-v1-4"),
            "disney": os.getenv("IMAGE_MODEL_DISNEY", "stabilityai/stable-diffusion-2"),
            "cartoon": os.getenv("IMAGE_MODEL_CARTOON", "runwayml/stable-diffusion-v1-5"),
        }
    )
    default_image_model: str = os.getenv("DEFAULT_IMAGE_MODEL", "nitrosocke/Ghibli-Diffusion")
    temp_dir: Path = Path(os.getenv("TEMP_DIR", "temp"))
    enable_safety_checker: bool = os.getenv("ENABLE_SAFETY_CHECKER", "false").lower() == "true"

    @property
    def device(self) -> str:
        return "cuda" if torch.cuda.is_available() else "cpu"

    @property
    def dtype(self):
        return torch.float16 if self.device == "cuda" else torch.float32


settings = Settings()
