"""Base classes for evaluation judges."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass
class JudgeResult:
    """Result from a judge evaluation."""

    score: float  # 0.0 to 1.0
    reasoning: str
    criteria: str
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        """Whether the evaluation passed (score >= 0.5)."""
        return self.score >= 0.5


class Judge(Protocol):
    """Protocol for evaluation judges.

    Judges evaluate generated content against criteria like:
    - Groundedness: Is the answer supported by the context?
    - Faithfulness: Does the answer accurately represent the sources?
    - Relevance: Is the answer relevant to the question?
    """

    @property
    def model_id(self) -> str:
        """Return a unique identifier for this judge."""
        ...

    def evaluate(
        self,
        question: str,
        answer: str,
        context: list[str],
        criteria: str = "groundedness",
    ) -> JudgeResult:
        """Evaluate an answer against the given context.

        Args:
            question: The original question.
            answer: The generated answer to evaluate.
            context: List of context passages used for generation.
            criteria: What to evaluate (groundedness, faithfulness, relevance).

        Returns:
            JudgeResult with score and reasoning.
        """
        ...


class BaseJudge(ABC):
    """Abstract base class for judges."""

    @property
    @abstractmethod
    def model_id(self) -> str:
        """Return a unique identifier for this judge."""
        ...

    @abstractmethod
    def evaluate(
        self,
        question: str,
        answer: str,
        context: list[str],
        criteria: str = "groundedness",
    ) -> JudgeResult:
        """Evaluate an answer."""
        ...
