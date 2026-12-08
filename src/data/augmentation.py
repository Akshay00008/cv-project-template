"""Albumentations pipelines. No augmentation on val/test.

Workflow phase: 03 (see docs/phases/).
This is a template stub: replace each NotImplementedError with your project code.
"""
from typing import Any


def build_transforms(*args: Any, **kwargs: Any) -> Any:
    """Return the transforms for one split."""
    raise NotImplementedError("build_transforms: implement in Phase 03")
