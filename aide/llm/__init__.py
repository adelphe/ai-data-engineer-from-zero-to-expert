"""LLM utilities for the AI Data Engineer course.

This module provides LLM interfaces and mock implementations.
The MockLLM is deterministic and requires no API keys.
"""

from .base import LLM, LLMConfig, LLMResponse
from .mock import MockLLM

__all__ = ["LLM", "LLMConfig", "LLMResponse", "MockLLM"]
