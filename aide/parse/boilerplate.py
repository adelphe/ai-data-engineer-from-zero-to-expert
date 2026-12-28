"""Boilerplate detection and removal.

This module provides tools for detecting and removing boilerplate
content from documents, such as:
- Navigation elements
- Headers and footers
- Legal disclaimers
- Repeated templates

Introduced in Module 2.3 (Document Processing).
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field


@dataclass
class BoilerplatePattern:
    """A pattern that identifies boilerplate content.

    Attributes:
        name: Human-readable name for the pattern.
        pattern: Regex pattern or exact string to match.
        is_regex: Whether pattern is a regex.
        min_occurrences: Minimum occurrences across docs to be boilerplate.
    """

    name: str
    pattern: str
    is_regex: bool = False
    min_occurrences: int = 2


@dataclass
class BoilerplateResult:
    """Result of boilerplate removal.

    Attributes:
        original_text: Original text before removal.
        clean_text: Text after boilerplate removal.
        removed_sections: List of removed boilerplate sections.
        removal_ratio: Ratio of characters removed.
    """

    original_text: str
    clean_text: str
    removed_sections: list[str] = field(default_factory=list)

    @property
    def removal_ratio(self) -> float:
        """Calculate the ratio of content removed."""
        if not self.original_text:
            return 0.0
        return 1.0 - (len(self.clean_text) / len(self.original_text))


class BoilerplateRemover:
    """Remove boilerplate content from documents.

    Uses multiple strategies to identify and remove boilerplate:
    1. Known patterns (copyright, legal, navigation)
    2. Repeated content across documents (learning mode)
    3. Position-based heuristics (first/last lines)

    Example:
        >>> remover = BoilerplateRemover()
        >>> remover.add_pattern(BoilerplatePattern(
        ...     name="copyright",
        ...     pattern=r"Copyright © \\d{4}.*",
        ...     is_regex=True,
        ... ))
        >>> text = "Main content here.\\n\\nCopyright © 2024 Company Inc."
        >>> result = remover.remove(text)
        >>> result.clean_text
        'Main content here.'
    """

    # Default boilerplate patterns
    DEFAULT_PATTERNS = [
        BoilerplatePattern(
            name="copyright",
            pattern=r"(?:Copyright|©)\s*(?:©\s*)?\d{4}.*",
            is_regex=True,
        ),
        BoilerplatePattern(
            name="all_rights_reserved",
            pattern=r"All [Rr]ights [Rr]eserved\.?",
            is_regex=True,
        ),
        BoilerplatePattern(
            name="legal_disclaimer",
            pattern=r"(?:This document is|The information contained).*(?:confidential|proprietary).*",
            is_regex=True,
        ),
        BoilerplatePattern(
            name="contact_us",
            pattern=r"(?:Contact [Uu]s|Get in [Tt]ouch|Reach [Oo]ut).*",
            is_regex=True,
        ),
        BoilerplatePattern(
            name="newsletter",
            pattern=r"(?:Subscribe|Sign up).*(?:newsletter|updates|mailing list).*",
            is_regex=True,
        ),
        BoilerplatePattern(
            name="social_media",
            pattern=r"(?:Follow us|Connect with us).*(?:Twitter|Facebook|LinkedIn|Instagram).*",
            is_regex=True,
        ),
        BoilerplatePattern(
            name="privacy_policy_link",
            pattern=r"(?:Privacy [Pp]olicy|Terms (?:of [Ss]ervice|and [Cc]onditions)).*",
            is_regex=True,
        ),
        BoilerplatePattern(
            name="cookie_notice",
            pattern=r"(?:We use cookies|This site uses cookies).*",
            is_regex=True,
        ),
    ]

    def __init__(
        self,
        patterns: list[BoilerplatePattern] | None = None,
        use_default_patterns: bool = True,
        min_content_ratio: float = 0.1,
        learning_enabled: bool = False,
    ) -> None:
        """Initialize the remover.

        Args:
            patterns: Custom patterns to use.
            use_default_patterns: Whether to include default patterns.
            min_content_ratio: Minimum content to keep (safety limit).
            learning_enabled: Enable learning repeated content.
        """
        self.min_content_ratio = min_content_ratio
        self.learning_enabled = learning_enabled

        # Compile patterns
        self._patterns: list[tuple[BoilerplatePattern, re.Pattern | None]] = []

        if use_default_patterns:
            for p in self.DEFAULT_PATTERNS:
                self.add_pattern(p)

        if patterns:
            for p in patterns:
                self.add_pattern(p)

        # Learning state: track repeated content
        self._paragraph_counts: Counter[str] = Counter()
        self._learned_boilerplate: set[str] = set()

    def add_pattern(self, pattern: BoilerplatePattern) -> None:
        """Add a pattern for boilerplate detection.

        Args:
            pattern: Pattern to add.
        """
        if pattern.is_regex:
            compiled = re.compile(pattern.pattern, re.IGNORECASE | re.MULTILINE)
        else:
            compiled = None
        self._patterns.append((pattern, compiled))

    def learn(self, texts: list[str]) -> int:
        """Learn repeated content from a corpus.

        Analyzes a collection of documents to find repeated paragraphs
        that appear across multiple documents.

        Args:
            texts: List of document texts.

        Returns:
            Number of boilerplate patterns learned.
        """
        if not self.learning_enabled:
            return 0

        # Split all texts into paragraphs
        for text in texts:
            paragraphs = self._split_paragraphs(text)
            for para in paragraphs:
                normalized = self._normalize_for_comparison(para)
                if len(normalized) >= 20:  # Only consider substantial paragraphs
                    self._paragraph_counts[normalized] += 1

        # Find paragraphs that appear in multiple documents
        learned_count = 0
        for para, count in self._paragraph_counts.items():
            if count >= 2:  # Appears in 2+ documents
                self._learned_boilerplate.add(para)
                learned_count += 1

        return learned_count

    def _split_paragraphs(self, text: str) -> list[str]:
        """Split text into paragraphs."""
        paragraphs = re.split(r"\n\s*\n", text)
        return [p.strip() for p in paragraphs if p.strip()]

    def _normalize_for_comparison(self, text: str) -> str:
        """Normalize text for comparison."""
        # Lowercase, collapse whitespace
        text = text.lower()
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def _remove_patterns(self, text: str) -> tuple[str, list[str]]:
        """Remove pattern-matched boilerplate.

        Returns:
            Tuple of (cleaned text, list of removed sections).
        """
        removed: list[str] = []

        for pattern, compiled in self._patterns:
            if compiled:
                # Regex pattern
                matches = compiled.findall(text)
                for match in matches:
                    removed.append(match if isinstance(match, str) else match[0])
                text = compiled.sub("", text)
            else:
                # Exact string
                if pattern.pattern in text:
                    removed.append(pattern.pattern)
                    text = text.replace(pattern.pattern, "")

        return text, removed

    def _remove_learned(self, text: str) -> tuple[str, list[str]]:
        """Remove learned boilerplate.

        Returns:
            Tuple of (cleaned text, list of removed sections).
        """
        if not self.learning_enabled:
            return text, []

        removed: list[str] = []
        paragraphs = self._split_paragraphs(text)
        clean_paragraphs: list[str] = []

        for para in paragraphs:
            normalized = self._normalize_for_comparison(para)
            if normalized in self._learned_boilerplate:
                removed.append(para)
            else:
                clean_paragraphs.append(para)

        return "\n\n".join(clean_paragraphs), removed

    def _remove_positional(self, text: str, lines_start: int = 0, lines_end: int = 0) -> str:
        """Remove content from start/end of document.

        Args:
            text: Text to process.
            lines_start: Number of lines to remove from start.
            lines_end: Number of lines to remove from end.

        Returns:
            Cleaned text.
        """
        if lines_start == 0 and lines_end == 0:
            return text

        lines = text.split("\n")

        if lines_start > 0:
            lines = lines[lines_start:]
        if lines_end > 0:
            lines = lines[:-lines_end]

        return "\n".join(lines)

    def remove(
        self,
        text: str,
        remove_positional_start: int = 0,
        remove_positional_end: int = 0,
    ) -> BoilerplateResult:
        """Remove boilerplate from text.

        Args:
            text: Text to clean.
            remove_positional_start: Lines to remove from start.
            remove_positional_end: Lines to remove from end.

        Returns:
            BoilerplateResult with cleaned text.
        """
        original = text
        removed_sections: list[str] = []

        # Apply pattern removal
        text, pattern_removed = self._remove_patterns(text)
        removed_sections.extend(pattern_removed)

        # Apply learned removal
        text, learned_removed = self._remove_learned(text)
        removed_sections.extend(learned_removed)

        # Apply positional removal
        text = self._remove_positional(
            text, remove_positional_start, remove_positional_end
        )

        # Clean up whitespace
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = text.strip()

        # Safety check: don't remove too much
        if len(text) < len(original) * self.min_content_ratio:
            # Revert to original
            return BoilerplateResult(
                original_text=original,
                clean_text=original,
                removed_sections=[],
            )

        return BoilerplateResult(
            original_text=original,
            clean_text=text,
            removed_sections=removed_sections,
        )

    def reset_learning(self) -> None:
        """Reset learned boilerplate."""
        self._paragraph_counts.clear()
        self._learned_boilerplate.clear()
