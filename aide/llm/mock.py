"""Mock LLM for testing without API keys.

The MockLLM provides deterministic responses based on the input prompt.
Use this for all graded tests. Use real LLMs for optional exercises.
"""

import hashlib
import re
from dataclasses import dataclass

from .base import BaseLLM, LLMConfig, LLMResponse


@dataclass
class MockResponse:
    """A canned response pattern."""

    pattern: str
    response: str


# Canned responses for common patterns
CANNED_RESPONSES = [
    MockResponse(
        pattern=r".*summarize.*",
        response="This document discusses the key points mentioned in the text, "
        "providing an overview of the main topics and their relationships.",
    ),
    MockResponse(
        pattern=r".*question.*answer.*",
        response="Based on the provided context, the answer to the question is "
        "contained within the referenced documents.",
    ),
    MockResponse(
        pattern=r".*extract.*",
        response='{"extracted": "value", "confidence": 0.95}',
    ),
    MockResponse(
        pattern=r".*classify.*",
        response="Category: General\nConfidence: High",
    ),
    MockResponse(
        pattern=r".*translate.*",
        response="[Translation of the input text]",
    ),
]


class MockLLM(BaseLLM):
    """Mock LLM that returns deterministic responses.

    Useful for testing without API calls. Responses are based on:
    1. Pattern matching against canned responses
    2. Hash-based generation for unmatched prompts

    Example:
        >>> llm = MockLLM()
        >>> response = llm.generate("Please summarize this text: ...")
        >>> print(response.content)
        This document discusses the key points...

        >>> # Same prompt = same response
        >>> response2 = llm.generate("Please summarize this text: ...")
        >>> response.content == response2.content
        True
    """

    def __init__(
        self,
        config: LLMConfig | None = None,
        seed: int = 42,
        response_length: int = 100,
    ) -> None:
        """Initialize the mock LLM.

        Args:
            config: LLM configuration.
            seed: Seed for deterministic responses.
            response_length: Approximate length of generated responses.
        """
        super().__init__(config)
        self._seed = seed
        self._response_length = response_length

    @property
    def model_id(self) -> str:
        return f"mock-llm-seed{self._seed}"

    def _hash_prompt(self, prompt: str) -> int:
        """Create a deterministic hash from the prompt."""
        h = hashlib.sha256(prompt.encode("utf-8")).digest()
        return int.from_bytes(h[:8], byteorder="big") ^ self._seed

    def _match_canned_response(self, prompt: str) -> str | None:
        """Check if prompt matches a canned response pattern."""
        prompt_lower = prompt.lower()
        for canned in CANNED_RESPONSES:
            if re.match(canned.pattern, prompt_lower, re.IGNORECASE | re.DOTALL):
                return canned.response
        return None

    def _generate_response(self, prompt: str) -> str:
        """Generate a deterministic response based on prompt hash."""
        seed = self._hash_prompt(prompt)

        # Word bank for generating responses
        words = [
            "the",
            "data",
            "system",
            "process",
            "analysis",
            "result",
            "based",
            "on",
            "information",
            "provided",
            "context",
            "relevant",
            "findings",
            "indicate",
            "that",
            "approach",
            "methodology",
            "output",
            "input",
            "transformation",
        ]

        # Generate pseudo-random words
        response_words = []
        for i in range(self._response_length // 5):  # ~5 chars per word
            idx = (seed + i * 7) % len(words)
            response_words.append(words[idx])

        # Capitalize first word and add period
        text = " ".join(response_words)
        return text.capitalize() + "."

    def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        _temperature: float = 0.0,
        _max_tokens: int = 1000,
    ) -> LLMResponse:
        """Generate a mock response.

        Args:
            prompt: The user prompt.
            system_prompt: Optional system prompt (included in hash).
            _temperature: Ignored (always deterministic).
            _max_tokens: Ignored (uses response_length).

        Returns:
            LLMResponse with mock content.
        """
        # Include system prompt in hash for different responses
        full_prompt = f"{system_prompt or ''}\n{prompt}"

        # Try canned response first
        content = self._match_canned_response(full_prompt)
        if content is None:
            content = self._generate_response(full_prompt)

        # Estimate token usage
        prompt_tokens = len(full_prompt.split())
        completion_tokens = len(content.split())

        return LLMResponse(
            content=content,
            model=self.model_id,
            usage={
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
            },
            metadata={"mock": True, "seed": self._seed},
        )
