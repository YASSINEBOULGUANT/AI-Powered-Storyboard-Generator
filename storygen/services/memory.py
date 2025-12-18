"""Memory utilities."""

import gc
import torch


def clear_memory() -> None:
    """Release GPU and CPU caches to reduce memory pressure."""
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    gc.collect()
