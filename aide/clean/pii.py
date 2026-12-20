"""PII detection and redaction utilities.

This module provides functions for detecting and redacting
Personally Identifiable Information (PII):
- Email addresses
- Phone numbers
- Social Security Numbers (SSN)
- Credit card numbers
- IP addresses

Note: This is a basic implementation for educational purposes.
Production systems should use dedicated PII detection libraries
like Microsoft Presidio or Google DLP.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

import polars as pl


class PIIType(StrEnum):
    """Types of PII that can be detected."""

    EMAIL = "email"
    PHONE = "phone"
    SSN = "ssn"
    CREDIT_CARD = "credit_card"
    IP_ADDRESS = "ip_address"


@dataclass
class PIIMatch:
    """A detected PII match.

    Attributes:
        type: Type of PII detected.
        value: The actual PII value found.
        start: Start position in the text.
        end: End position in the text.
        confidence: Confidence score (0-1).
    """

    type: PIIType
    value: str
    start: int
    end: int
    confidence: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "type": self.type.value,
            "value": self.value,
            "start": self.start,
            "end": self.end,
            "confidence": self.confidence,
        }


@dataclass
class RedactionConfig:
    """Configuration for PII redaction.

    Attributes:
        types_to_redact: Which PII types to redact. All types if None.
        replacement_format: How to format the replacement text.
            - "type": Replace with [TYPE], e.g., [EMAIL]
            - "asterisk": Replace with asterisks of same length
            - "hash": Replace with hash of original value
            - Custom string: Use as literal replacement
        min_confidence: Minimum confidence for redaction.
    """

    types_to_redact: set[PIIType] | None = None
    replacement_format: str = "type"
    min_confidence: float = 0.5


# Regex patterns for PII detection
# Note: These are simplified patterns for educational purposes
PII_PATTERNS: dict[PIIType, re.Pattern[str]] = {
    PIIType.EMAIL: re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        re.IGNORECASE,
    ),
    PIIType.PHONE: re.compile(
        r"\b(?:\+?1[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}\b"
    ),
    PIIType.SSN: re.compile(
        r"\b\d{3}[-.\s]?\d{2}[-.\s]?\d{4}\b"
    ),
    PIIType.CREDIT_CARD: re.compile(
        r"\b(?:\d{4}[-.\s]?){3}\d{4}\b"
    ),
    PIIType.IP_ADDRESS: re.compile(
        r"\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\b"
    ),
}


def detect_pii(
    text: str,
    types: set[PIIType] | None = None,
) -> list[PIIMatch]:
    """Detect PII in text.

    Args:
        text: Text to scan for PII.
        types: Types of PII to detect. All types if None.

    Returns:
        List of PIIMatch objects for each detection.

    Example:
        >>> text = "Contact me at john@example.com or 555-123-4567"
        >>> matches = detect_pii(text)
        >>> [m.type for m in matches]
        [<PIIType.EMAIL: 'email'>, <PIIType.PHONE: 'phone'>]
    """
    types_to_check = types or set(PIIType)
    matches = []

    for pii_type in types_to_check:
        if pii_type not in PII_PATTERNS:
            continue

        pattern = PII_PATTERNS[pii_type]
        for match in pattern.finditer(text):
            # Calculate confidence based on pattern match quality
            confidence = _calculate_confidence(pii_type, match.group())

            matches.append(
                PIIMatch(
                    type=pii_type,
                    value=match.group(),
                    start=match.start(),
                    end=match.end(),
                    confidence=confidence,
                )
            )

    # Sort by position
    matches.sort(key=lambda m: m.start)

    return matches


def _calculate_confidence(pii_type: PIIType, value: str) -> float:
    """Calculate confidence score for a PII match.

    This applies additional validation beyond regex matching.
    """
    if pii_type == PIIType.CREDIT_CARD:
        # Luhn algorithm check for credit cards
        return 0.9 if _luhn_check(value) else 0.3

    if pii_type == PIIType.SSN:
        # SSN validation: not all zeros, valid area number
        digits = re.sub(r"\D", "", value)
        if len(digits) != 9:
            return 0.3
        area = int(digits[:3])
        if area == 0 or area == 666 or area >= 900:
            return 0.3
        return 0.9

    if pii_type == PIIType.EMAIL:
        # Basic email validation
        if "@" in value and "." in value.split("@")[-1]:
            return 0.95
        return 0.5

    if pii_type == PIIType.PHONE:
        # Phone number length validation
        digits = re.sub(r"\D", "", value)
        if len(digits) in (10, 11):  # US phone numbers
            return 0.85
        return 0.5

    return 0.8


def _luhn_check(card_number: str) -> bool:
    """Validate credit card number using Luhn algorithm."""
    digits = re.sub(r"\D", "", card_number)
    if not digits:
        return False

    total = 0
    for i, digit in enumerate(reversed(digits)):
        d = int(digit)
        if i % 2 == 1:  # Every second digit from right
            d *= 2
            if d > 9:
                d -= 9
        total += d

    return total % 10 == 0


def redact_pii(
    text: str,
    config: RedactionConfig | None = None,
    matches: list[PIIMatch] | None = None,
) -> tuple[str, list[PIIMatch]]:
    """Redact PII from text.

    Args:
        text: Text to redact.
        config: Redaction configuration. Uses defaults if None.
        matches: Pre-computed PII matches. Detects if None.

    Returns:
        Tuple of (redacted text, list of redacted matches).

    Example:
        >>> text = "Email me at john@example.com"
        >>> redacted, matches = redact_pii(text)
        >>> redacted
        'Email me at [EMAIL]'
    """
    if config is None:
        config = RedactionConfig()

    # Detect PII if not provided
    if matches is None:
        types = config.types_to_redact
        matches = detect_pii(text, types)

    # Filter by types and confidence
    filtered_matches = []
    for match in matches:
        if config.types_to_redact and match.type not in config.types_to_redact:
            continue
        if match.confidence < config.min_confidence:
            continue
        filtered_matches.append(match)

    # Sort by position (descending) to replace from end
    filtered_matches.sort(key=lambda m: m.start, reverse=True)

    # Redact
    result = text
    for match in filtered_matches:
        replacement = _get_replacement(match, config)
        result = result[: match.start] + replacement + result[match.end:]

    # Return with matches in original order
    return result, list(reversed(filtered_matches))


def _get_replacement(match: PIIMatch, config: RedactionConfig) -> str:
    """Get the replacement string for a PII match."""
    fmt = config.replacement_format

    if fmt == "type":
        return f"[{match.type.value.upper()}]"

    if fmt == "asterisk":
        return "*" * len(match.value)

    if fmt == "hash":
        import hashlib

        hash_val = hashlib.md5(match.value.encode()).hexdigest()[:8]
        return f"[{match.type.value.upper()}:{hash_val}]"

    # Custom string
    return fmt


def redact_dataframe(
    df: pl.DataFrame,
    columns: list[str],
    config: RedactionConfig | None = None,
) -> tuple[pl.DataFrame, dict[str, int]]:
    """Redact PII from specified columns in a DataFrame.

    Args:
        df: DataFrame to process.
        columns: Columns to scan and redact.
        config: Redaction configuration.

    Returns:
        Tuple of (redacted DataFrame, dict of column -> redaction count).

    Example:
        >>> df = pl.DataFrame({"text": ["Email: john@example.com", "No PII here"]})
        >>> redacted_df, counts = redact_dataframe(df, ["text"])
        >>> counts
        {'text': 1}
    """
    if config is None:
        config = RedactionConfig()

    result = df.clone()
    redaction_counts: dict[str, int] = {}

    for col in columns:
        if col not in result.columns:
            continue

        col_data = result[col].to_list()
        redacted_data = []
        count = 0

        for value in col_data:
            if value is None or not isinstance(value, str):
                redacted_data.append(value)
                continue

            redacted_text, matches = redact_pii(value, config)
            redacted_data.append(redacted_text)
            count += len(matches)

        result = result.with_columns(pl.Series(col, redacted_data))
        redaction_counts[col] = count

    return result, redaction_counts
