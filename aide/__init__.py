"""AI Data Engineer toolkit - shared components for the course.

This package contains reusable components that learners build
throughout the course. Each subpackage is introduced in specific
modules and extended later.

Key components:
- aide.io: File I/O utilities (RobustReader)
- aide.embed: Embedding utilities (HashingEmbedder, SentenceTransformerEmbedder)
- aide.llm: LLM interfaces (MockLLM, real adapters)
- aide.eval: Evaluation judges (MockJudge)
- aide.score: Agent-ready scorer
- aide.grade: Grader CLI
"""

__version__ = "0.1.0"

from .io import RobustReader
from .embed import HashingEmbedder
from .llm import MockLLM
from .eval import MockJudge
from .score import AgentReadyScorer, Scorecard

__all__ = [
    "RobustReader",
    "HashingEmbedder",
    "MockLLM",
    "MockJudge",
    "AgentReadyScorer",
    "Scorecard",
]
