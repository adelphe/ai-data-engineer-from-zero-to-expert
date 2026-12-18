"""Mock judge for testing without API keys.

The MockJudge provides deterministic evaluation scores based on
simple heuristics. Use this for all graded tests.
"""

import hashlib
import re

from .base import BaseJudge, JudgeResult


class MockJudge(BaseJudge):
    """Mock judge that uses heuristics for scoring.

    Evaluates based on:
    - Word overlap between answer and context
    - Answer length relative to question
    - Presence of key terms

    Example:
        >>> judge = MockJudge()
        >>> result = judge.evaluate(
        ...     question="What is the return policy?",
        ...     answer="You can return items within 30 days.",
        ...     context=["Our return policy allows returns within 30 days of purchase."],
        ... )
        >>> result.score > 0.5
        True
    """

    def __init__(self, seed: int = 42, strictness: float = 0.5) -> None:
        """Initialize the mock judge.

        Args:
            seed: Seed for deterministic scoring.
            strictness: Base threshold for passing (0.0 to 1.0).
        """
        self._seed = seed
        self._strictness = strictness

    @property
    def model_id(self) -> str:
        return f"mock-judge-seed{self._seed}"

    def _word_overlap(self, text1: str, text2: str) -> float:
        """Calculate word overlap ratio."""
        words1 = set(re.findall(r"\w+", text1.lower()))
        words2 = set(re.findall(r"\w+", text2.lower()))

        if not words1 or not words2:
            return 0.0

        overlap = len(words1 & words2)
        return overlap / max(len(words1), len(words2))

    def _context_coverage(self, answer: str, context: list[str]) -> float:
        """Calculate how much of the answer is covered by context."""
        if not context:
            return 0.0

        combined_context = " ".join(context)
        return self._word_overlap(answer, combined_context)

    def _hash_for_variance(self, *texts: str) -> float:
        """Add deterministic variance based on input hash."""
        combined = "".join(texts)
        h = hashlib.sha256(combined.encode()).digest()
        # Map to small variance range (-0.1 to 0.1)
        variance = (int.from_bytes(h[:2], "big") / 65535 - 0.5) * 0.2
        return variance

    def evaluate(
        self,
        question: str,
        answer: str,
        context: list[str],
        criteria: str = "groundedness",
    ) -> JudgeResult:
        """Evaluate an answer using heuristics.

        Args:
            question: The original question.
            answer: The generated answer.
            context: Context passages used.
            criteria: Evaluation criteria.

        Returns:
            JudgeResult with heuristic score.
        """
        # Base score from context coverage
        coverage = self._context_coverage(answer, context)

        # Adjust based on criteria
        if criteria == "groundedness":
            # Groundedness: how well answer is supported by context
            base_score = coverage * 0.8 + 0.2  # Minimum 0.2

        elif criteria == "faithfulness":
            # Faithfulness: accuracy of representation
            base_score = coverage * 0.9 + 0.1

        elif criteria == "relevance":
            # Relevance: how well answer addresses question
            question_overlap = self._word_overlap(answer, question)
            base_score = (coverage * 0.5 + question_overlap * 0.5) * 0.8 + 0.2

        else:
            base_score = coverage

        # Add deterministic variance
        variance = self._hash_for_variance(question, answer, criteria)
        score = max(0.0, min(1.0, base_score + variance))

        # Generate reasoning
        if score >= 0.8:
            reasoning = f"The answer demonstrates strong {criteria}. "
            reasoning += "Key information from the context is accurately represented."
        elif score >= 0.5:
            reasoning = f"The answer shows acceptable {criteria}. "
            reasoning += "Most claims are supported, with minor gaps."
        else:
            reasoning = f"The answer has weak {criteria}. "
            reasoning += "Significant information appears unsupported by context."

        return JudgeResult(
            score=round(score, 3),
            reasoning=reasoning,
            criteria=criteria,
            metadata={
                "mock": True,
                "seed": self._seed,
                "coverage": round(coverage, 3),
            },
        )
