"""Base classes for LLM interfaces."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass
class LLMConfig:
    """Configuration for an LLM."""

    model: str = "mock"
    temperature: float = 0.0
    max_tokens: int = 1000
    system_prompt: str | None = None


@dataclass
class LLMResponse:
    """Response from an LLM call."""

    content: str
    model: str
    usage: dict[str, int] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def total_tokens(self) -> int:
        """Total tokens used (prompt + completion)."""
        return self.usage.get("total_tokens", 0)


class LLM(Protocol):
    """Protocol for LLM interfaces.

    All LLM implementations must follow this protocol.
    """

    @property
    def model_id(self) -> str:
        """Return a unique identifier for this LLM."""
        ...

    def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.0,
        max_tokens: int = 1000,
    ) -> LLMResponse:
        """Generate a response from the LLM.

        Args:
            prompt: The user prompt.
            system_prompt: Optional system prompt to prepend.
            temperature: Sampling temperature (0 = deterministic).
            max_tokens: Maximum tokens to generate.

        Returns:
            LLMResponse with the generated content.
        """
        ...

    def chat(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.0,
        max_tokens: int = 1000,
    ) -> LLMResponse:
        """Generate a response from a conversation.

        Args:
            messages: List of {"role": str, "content": str} messages.
            temperature: Sampling temperature.
            max_tokens: Maximum tokens to generate.

        Returns:
            LLMResponse with the generated content.
        """
        ...


class BaseLLM(ABC):
    """Abstract base class for LLM implementations."""

    def __init__(self, config: LLMConfig | None = None) -> None:
        self.config = config or LLMConfig()

    @property
    @abstractmethod
    def model_id(self) -> str:
        """Return a unique identifier for this LLM."""
        ...

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.0,
        max_tokens: int = 1000,
    ) -> LLMResponse:
        """Generate a response."""
        ...

    def chat(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.0,
        max_tokens: int = 1000,
    ) -> LLMResponse:
        """Generate a response from a conversation.

        Default implementation converts chat to a single prompt.
        """
        # Extract system prompt if present
        system_prompt = None
        user_messages = []

        for msg in messages:
            if msg["role"] == "system":
                system_prompt = msg["content"]
            else:
                user_messages.append(f"{msg['role']}: {msg['content']}")

        prompt = "\n".join(user_messages)
        return self.generate(prompt, system_prompt, temperature, max_tokens)
