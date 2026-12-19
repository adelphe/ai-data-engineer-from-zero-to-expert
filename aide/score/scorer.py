"""Agent-ready scorer implementation.

Scores pipelines against the 7 agent-ready foundations.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

# Foundation definitions
FOUNDATIONS = {
    "F1": "Freshness",
    "F2": "Data Quality",
    "F3": "Semantic Clarity",
    "F4": "Access Control",
    "F5": "Lineage & Auditability",
    "F6": "Human-in-the-Loop",
    "F7": "Agent Observability",
}

# File patterns that indicate foundation implementation
FOUNDATION_PATTERNS = {
    "F1": ["*freshness*", "*timestamp*", "*ttl*", "*stale*", "*age*"],
    "F2": ["*quality*", "*validat*", "*clean*", "*dedupe*", "*schema*"],
    "F3": ["*semantic*", "*glossary*", "*definition*", "*conflict*"],
    "F4": ["*access*", "*permission*", "*acl*", "*tenant*", "*pii*", "*privacy*"],
    "F5": ["*lineage*", "*provenance*", "*audit*", "*version*", "*hash*"],
    "F6": ["*hitl*", "*human*", "*approval*", "*review*", "*uncertain*"],
    "F7": ["*observ*", "*metric*", "*trace*", "*monitor*", "*alert*", "*log*"],
}

# Test patterns for foundations
TEST_PATTERNS = {
    "F1": ["*test*freshness*", "*test*stale*", "*test*ttl*"],
    "F2": ["*test*quality*", "*test*valid*", "*test*schema*"],
    "F3": ["*test*semantic*", "*test*glossary*"],
    "F4": ["*test*access*", "*test*permission*", "*test*acl*"],
    "F5": ["*test*lineage*", "*test*audit*"],
    "F6": ["*test*hitl*", "*test*approval*"],
    "F7": ["*test*metric*", "*test*observ*"],
}


@dataclass
class Scorecard:
    """Agent-ready scorecard for a pipeline.

    Scores range from 0-3 for each foundation:
    - 0: Foundation not addressed
    - 1: Basic implementation exists
    - 2: Implementation + tests
    - 3: Implementation + tests + monitoring/docs
    """

    scores: dict[str, int] = field(default_factory=dict)
    evidence: dict[str, list[str]] = field(default_factory=dict)
    missing: dict[str, list[str]] = field(default_factory=dict)

    @property
    def total_score(self) -> int:
        """Sum of all foundation scores."""
        return sum(self.scores.values())

    @property
    def max_score(self) -> int:
        """Maximum possible score (7 foundations * 3 points)."""
        return 21

    @property
    def overall(self) -> Literal["not_ready", "basic", "ready", "production"]:
        """Overall readiness level based on scores."""
        total = self.total_score
        if total < 7:
            return "not_ready"
        elif total < 14:
            return "basic"
        elif total < 18:
            return "ready"
        else:
            return "production"

    def meets_threshold(self, threshold: dict[str, int]) -> bool:
        """Check if scores meet a minimum threshold.

        Args:
            threshold: Dict mapping foundation IDs to minimum scores.

        Returns:
            True if all thresholds are met.
        """
        for foundation, min_score in threshold.items():
            if self.scores.get(foundation, 0) < min_score:
                return False
        return True


class AgentReadyScorer:
    """Scores pipelines against the 7 agent-ready foundations.

    Example:
        >>> scorer = AgentReadyScorer()
        >>> scorecard = scorer.score(Path("projects/docchat/v1"))
        >>> print(scorecard.overall)
        'basic'
        >>> print(scorecard.scores)
        {'F1': 2, 'F2': 1, 'F3': 1, 'F4': 0, 'F5': 2, 'F6': 1, 'F7': 1}
    """

    def __init__(self) -> None:
        """Initialize the scorer."""
        pass

    def _find_files(self, path: Path, patterns: list[str]) -> list[Path]:
        """Find files matching any of the glob patterns."""
        matches: list[Path] = []
        for pattern in patterns:
            matches.extend(path.rglob(pattern))
        return list(set(matches))

    def _score_foundation(
        self,
        path: Path,
        foundation: str,
    ) -> tuple[int, list[str], list[str]]:
        """Score a single foundation.

        Returns:
            Tuple of (score, evidence_files, missing_items).
        """
        evidence = []
        missing = []

        # Check for implementation files
        impl_patterns = FOUNDATION_PATTERNS.get(foundation, [])
        impl_files = self._find_files(path, impl_patterns)
        impl_py_files = [f for f in impl_files if f.suffix == ".py"]

        # Check for test files
        test_patterns = TEST_PATTERNS.get(foundation, [])
        test_files = self._find_files(path, test_patterns)

        # Check for config/docs
        config_patterns = [f"*{foundation.lower()}*.yaml", f"*{foundation.lower()}*.json"]
        config_files = self._find_files(path, config_patterns)

        doc_patterns = [f"*{foundation.lower()}*.md", f"docs/*{FOUNDATIONS[foundation].lower()}*"]
        doc_files = self._find_files(path, doc_patterns)

        # Calculate score
        score = 0

        if impl_py_files:
            score = 1
            evidence.extend([str(f.relative_to(path)) for f in impl_py_files[:3]])
        else:
            missing.append(f"No {FOUNDATIONS[foundation]} implementation found")

        if test_files:
            score = max(score, 2)
            evidence.extend([str(f.relative_to(path)) for f in test_files[:2]])
        elif score > 0:
            missing.append(f"No tests for {FOUNDATIONS[foundation]}")

        if config_files or doc_files:
            if score >= 2:
                score = 3
            evidence.extend([str(f.relative_to(path)) for f in (config_files + doc_files)[:2]])
        elif score >= 2:
            missing.append(f"No monitoring/docs for {FOUNDATIONS[foundation]}")

        return score, evidence, missing

    def score(self, pipeline_dir: Path) -> Scorecard:
        """Score a pipeline directory against all foundations.

        Args:
            pipeline_dir: Path to the pipeline directory.

        Returns:
            Scorecard with scores for each foundation.
        """
        if not pipeline_dir.exists():
            raise ValueError(f"Pipeline directory not found: {pipeline_dir}")

        scorecard = Scorecard()

        for foundation in FOUNDATIONS:
            score, evidence, missing = self._score_foundation(pipeline_dir, foundation)
            scorecard.scores[foundation] = score
            scorecard.evidence[foundation] = evidence
            scorecard.missing[foundation] = missing

        return scorecard

    def print_scorecard(self, scorecard: Scorecard, pipeline_name: str = "") -> None:
        """Print a formatted scorecard to console."""
        print(f"\nAgent-Ready Scorecard{f' for {pipeline_name}' if pipeline_name else ''}")
        print("=" * 50)
        print()
        print(f"{'Foundation':<25} {'Score':<8} {'Evidence'}")
        print("-" * 50)

        for foundation, name in FOUNDATIONS.items():
            score = scorecard.scores.get(foundation, 0)
            evidence = scorecard.evidence.get(foundation, [])
            evidence_str = ", ".join(evidence[:2]) if evidence else "—"
            print(f"{foundation} {name:<20} {score}/3      {evidence_str}")

        print("-" * 50)
        print(
            f"{'Overall':<25} {scorecard.total_score}/{scorecard.max_score}     {scorecard.overall.upper()}"
        )
        print()

        # Print missing items
        all_missing = []
        for _foundation, items in scorecard.missing.items():
            all_missing.extend(items)

        if all_missing:
            print("Missing:")
            for item in all_missing[:5]:
                print(f"  - {item}")
            if len(all_missing) > 5:
                print(f"  ... and {len(all_missing) - 5} more")


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python -m aide.score.scorer <pipeline_dir>")
        sys.exit(1)

    path = Path(sys.argv[1])
    scorer = AgentReadyScorer()
    scorecard = scorer.score(path)
    scorer.print_scorecard(scorecard, path.name)
