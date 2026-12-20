"""Text normalization utilities.

This module provides functions for normalizing text data:
- Unicode normalization (NFC, NFD, NFKC, NFKD)
- Whitespace normalization
- Case normalization
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from enum import StrEnum
from typing import Literal


class UnicodeForm(StrEnum):
    """Unicode normalization forms."""

    NFC = "NFC"  # Canonical composition
    NFD = "NFD"  # Canonical decomposition
    NFKC = "NFKC"  # Compatibility composition
    NFKD = "NFKD"  # Compatibility decomposition


@dataclass
class NormalizationConfig:
    """Configuration for text normalization.

    Attributes:
        unicode_form: Unicode normalization form to apply.
        lowercase: Whether to convert to lowercase.
        strip_whitespace: Whether to strip leading/trailing whitespace.
        collapse_whitespace: Whether to collapse multiple spaces to single.
        remove_control_chars: Whether to remove control characters.
        strip_accents: Whether to remove accent marks (diacritics).
    """

    unicode_form: UnicodeForm | Literal["NFC", "NFD", "NFKC", "NFKD"] = "NFKC"
    lowercase: bool = False
    strip_whitespace: bool = True
    collapse_whitespace: bool = True
    remove_control_chars: bool = True
    strip_accents: bool = False


def normalize_unicode(
    text: str,
    form: UnicodeForm | Literal["NFC", "NFD", "NFKC", "NFKD"] = "NFKC",
) -> str:
    """Normalize Unicode text to a standard form.

    Unicode normalization ensures that equivalent characters are represented
    the same way. This is important for:
    - Consistent text comparison
    - Deduplication
    - Search and retrieval

    Args:
        text: Text to normalize.
        form: Unicode normalization form:
            - NFC: Canonical composition (most compact)
            - NFD: Canonical decomposition
            - NFKC: Compatibility composition (recommended for search)
            - NFKD: Compatibility decomposition

    Returns:
        Normalized text.

    Example:
        >>> # Combining character vs precomposed
        >>> s1 = "caf\u0065\u0301"  # e + combining acute
        >>> s2 = "caf\u00e9"         # precomposed é
        >>> normalize_unicode(s1, "NFC") == normalize_unicode(s2, "NFC")
        True
    """
    form_str = form.value if isinstance(form, UnicodeForm) else form
    return unicodedata.normalize(form_str, text)


def normalize_whitespace(
    text: str,
    collapse: bool = True,
    strip: bool = True,
) -> str:
    """Normalize whitespace in text.

    Args:
        text: Text to normalize.
        collapse: Collapse multiple spaces to single space.
        strip: Strip leading and trailing whitespace.

    Returns:
        Normalized text.

    Example:
        >>> normalize_whitespace("  hello   world  ")
        'hello world'
    """
    result = text

    # Replace various whitespace characters with regular space
    result = re.sub(r"[\t\n\r\f\v]+", " ", result)

    # Collapse multiple spaces
    if collapse:
        result = re.sub(r" +", " ", result)

    # Strip leading/trailing
    if strip:
        result = result.strip()

    return result


def remove_control_characters(text: str) -> str:
    """Remove control characters from text.

    Control characters (C0, C1, and others) can cause issues in
    data processing and display.

    Args:
        text: Text to clean.

    Returns:
        Text with control characters removed.
    """
    # Keep newlines, tabs, and carriage returns (common whitespace)
    # Remove other control characters
    return "".join(
        char
        for char in text
        if not unicodedata.category(char).startswith("C")
        or char in "\n\r\t"
    )


def strip_accents(text: str) -> str:
    """Remove accent marks (diacritics) from text.

    This converts accented characters to their base form:
    é → e, ñ → n, ü → u, etc.

    Useful for fuzzy matching and search, but may lose meaning
    in some languages. Use with caution.

    Args:
        text: Text to process.

    Returns:
        Text with accents removed.

    Example:
        >>> strip_accents("café résumé naïve")
        'cafe resume naive'
    """
    # Decompose to separate base characters from combining marks
    decomposed = unicodedata.normalize("NFD", text)

    # Remove combining marks (category "Mn" = Mark, nonspacing)
    without_marks = "".join(
        char for char in decomposed if unicodedata.category(char) != "Mn"
    )

    # Recompose
    return unicodedata.normalize("NFC", without_marks)


def normalize_text(
    text: str,
    config: NormalizationConfig | None = None,
) -> str:
    """Apply comprehensive text normalization.

    This function applies all configured normalization steps in order:
    1. Unicode normalization
    2. Remove control characters
    3. Strip accents (optional)
    4. Lowercase (optional)
    5. Whitespace normalization

    Args:
        text: Text to normalize.
        config: Normalization configuration. Uses defaults if not provided.

    Returns:
        Normalized text.

    Example:
        >>> config = NormalizationConfig(lowercase=True, strip_accents=True)
        >>> normalize_text("  CAFÉ   Résumé  ", config)
        'cafe resume'
    """
    if config is None:
        config = NormalizationConfig()

    result = text

    # Unicode normalization
    result = normalize_unicode(result, config.unicode_form)

    # Remove control characters
    if config.remove_control_chars:
        result = remove_control_characters(result)

    # Strip accents
    if config.strip_accents:
        result = strip_accents(result)

    # Lowercase
    if config.lowercase:
        result = result.lower()

    # Whitespace normalization
    result = normalize_whitespace(
        result,
        collapse=config.collapse_whitespace,
        strip=config.strip_whitespace,
    )

    return result
