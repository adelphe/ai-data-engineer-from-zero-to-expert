"""Evaluation utilities for the AI Data Engineer course.

This module provides evaluation harnesses and judges for RAG systems.
The MockJudge is deterministic and requires no API keys.
"""

from .base import Judge, JudgeResult
from .mock import MockJudge

__all__ = ["Judge", "JudgeResult", "MockJudge"]
