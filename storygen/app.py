"""Application bootstrap."""

import logging

from storygen.config import settings
from storygen.ui import render_app


def _configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    logging.getLogger("diffusers").setLevel(logging.WARNING)
    logging.getLogger("transformers").setLevel(logging.WARNING)


def main() -> None:
    """Run the Streamlit app."""
    _configure_logging()
    settings.temp_dir.mkdir(exist_ok=True, parents=True)
    render_app()


__all__ = ["main"]
