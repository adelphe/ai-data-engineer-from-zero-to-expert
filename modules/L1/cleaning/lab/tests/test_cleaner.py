"""Tests for Lab 1.3 - Data Cleaning Pipeline.

Run: pytest modules/L1/cleaning/lab/tests/ -v
"""

import polars as pl
import pytest


@pytest.fixture
def sample_tickets() -> pl.DataFrame:
    """Create sample ticket data with cleaning challenges."""
    return pl.DataFrame(
        {
            "id": [
                "TKT-001",
                "TKT-002",
                "TKT-001",  # Duplicate
                "TKT-003",
                "TKT-002",  # Duplicate with different data
            ],
            "customer_id": ["C001", "C002", "C001", "C003", "C002"],
            "subject": [
                "  Help needed  ",
                "Order issue",
                "  Help needed  ",
                "Return request",
                "Order issue - URGENT",
            ],
            "body": [
                "Contact me at john@example.com",
                "Call 555-123-4567 please",
                "Contact me at john@example.com",
                "No PII here",
                "My card is 4111-1111-1111-1111",
            ],
            "status": ["open", "open", "open", "open", "resolved"],
            "updated_at": [
                "2024-01-01T10:00:00",
                "2024-01-02T10:00:00",
                "2024-01-01T10:00:00",
                "2024-01-03T10:00:00",
                "2024-01-02T15:00:00",  # Later than first TKT-002
            ],
        }
    )


class TestNormalizeText:
    """Test Task 1: Text normalization."""

    def test_normalize_text(self, sample_tickets: pl.DataFrame) -> None:
        """Test that text is normalized correctly.

        Points: 15
        """
        from modules.L1.cleaning.lab.cleaner import normalize_dataframe

        result = normalize_dataframe(sample_tickets, ["subject", "body"])

        # Check whitespace is stripped and collapsed
        subjects = result["subject"].to_list()
        assert "  Help needed  " not in subjects, "Should strip whitespace"
        assert "Help needed" in subjects, "Should have normalized text"

        # Check all values are strings (not None errors)
        for subject in subjects:
            assert subject is not None or subjects.index(subject) > 2


class TestExactDedup:
    """Test Task 2: Exact deduplication."""

    def test_exact_dedup(self, sample_tickets: pl.DataFrame) -> None:
        """Test exact deduplication.

        Points: 20
        """
        from modules.L1.cleaning.lab.cleaner import exact_deduplicate

        result = exact_deduplicate(sample_tickets, subset=["id", "subject", "body"])

        # Should remove exact duplicates (TKT-001 appears twice with same data)
        assert result.original_count == 5
        assert result.final_count == 4, "Should have 4 unique rows"
        assert result.duplicates_removed == 1


class TestKeyBasedDedup:
    """Test Task 3: Key-based deduplication."""

    def test_key_based_dedup(self, sample_tickets: pl.DataFrame) -> None:
        """Test key-based deduplication keeps most recent.

        Points: 15
        """
        from modules.L1.cleaning.lab.cleaner import key_based_deduplicate

        result = key_based_deduplicate(
            sample_tickets, key_columns=["id"], sort_column="updated_at"
        )

        # Should keep 3 unique IDs
        assert result.final_count == 3, f"Expected 3, got {result.final_count}"

        # TKT-002 should have the later data (resolved status)
        tkt_002 = result.deduplicated.filter(pl.col("id") == "TKT-002")
        assert len(tkt_002) == 1
        assert tkt_002["status"][0] == "resolved", "Should keep most recent version"


class TestDetectPII:
    """Test Task 4: PII detection."""

    def test_detect_pii(self) -> None:
        """Test PII detection in text.

        Points: 20
        """
        from modules.L1.cleaning.lab.cleaner import detect_pii_in_text

        # Test email
        email_matches = detect_pii_in_text("Contact john@example.com please")
        assert len(email_matches) >= 1
        assert any(m["type"] == "email" for m in email_matches)

        # Test phone
        phone_matches = detect_pii_in_text("Call 555-123-4567")
        assert len(phone_matches) >= 1
        assert any(m["type"] == "phone" for m in phone_matches)

        # Test SSN
        ssn_matches = detect_pii_in_text("SSN: 123-45-6789")
        assert len(ssn_matches) >= 1
        assert any(m["type"] == "ssn" for m in ssn_matches)

        # Test credit card
        cc_matches = detect_pii_in_text("Card: 4111-1111-1111-1111")
        assert len(cc_matches) >= 1
        assert any(m["type"] == "credit_card" for m in cc_matches)


class TestRedactPII:
    """Test Task 5: PII redaction."""

    def test_redact_pii(self) -> None:
        """Test PII redaction in DataFrame.

        Points: 20
        """
        from modules.L1.cleaning.lab.cleaner import redact_pii_in_dataframe

        df = pl.DataFrame(
            {
                "text": [
                    "Email: john@example.com",
                    "Phone: 555-123-4567",
                    "No PII here",
                ]
            }
        )

        redacted_df, counts = redact_pii_in_dataframe(df, ["text"])

        # Check counts
        assert counts["text"] >= 2, f"Expected at least 2 redactions, got {counts}"

        # Check redaction format
        texts = redacted_df["text"].to_list()
        assert "[EMAIL]" in texts[0] or "john@example.com" not in texts[0]
        assert "[PHONE]" in texts[1] or "555-123-4567" not in texts[1]


class TestFullPipeline:
    """Test Task 6: Complete pipeline."""

    def test_full_pipeline(self, sample_tickets: pl.DataFrame) -> None:
        """Test the full cleaning pipeline.

        Points: 10
        """
        from modules.L1.cleaning.lab.cleaner import clean_tickets

        cleaned, report = clean_tickets(sample_tickets)

        # Check report
        assert report.original_rows == 5
        assert report.final_rows <= 3, "Should deduplicate to 3 or fewer"
        assert report.duplicates_removed >= 2

        # Check no PII remains
        for text in cleaned["body"].to_list():
            if text:
                assert "john@example.com" not in text
                assert "555-123-4567" not in text
                assert "4111-1111-1111-1111" not in text
