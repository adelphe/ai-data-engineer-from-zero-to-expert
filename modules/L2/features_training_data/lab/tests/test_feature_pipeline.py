"""Tests for Lab 2.1: Point-in-Time Features & Training Data.

These tests verify:
- Point-in-time join correctness
- Label quality analysis
- Consensus labeling
- SFT/DPO dataset building
"""

from datetime import datetime, timedelta
from pathlib import Path

import polars as pl
import pytest

from aide.features import (
    DPOExample,
    DPOExport,
    LabelQualityReport,
    PointInTimeJoin,
    PointInTimeJoinConfig,
    SFTExample,
    SFTExport,
    TrainingDataBuilder,
    TrainingDataConfig,
    cohens_kappa,
    compute_label_distribution,
    compute_label_quality,
    point_in_time_join,
)


# =============================================================================
# Fixtures
# =============================================================================


@pytest.fixture
def sample_tickets() -> pl.DataFrame:
    """Sample tickets for testing."""
    return pl.DataFrame({
        "ticket_id": ["T001", "T002", "T003", "T004", "T005"],
        "customer_id": ["C1", "C1", "C2", "C2", "C3"],
        "created_at": [
            datetime(2024, 1, 15),
            datetime(2024, 2, 20),
            datetime(2024, 1, 25),
            datetime(2024, 3, 10),
            datetime(2024, 2, 1),
        ],
        "subject": [
            "Order delay",
            "Refund request",
            "Size exchange",
            "Missing item",
            "Warranty claim",
        ],
    })


@pytest.fixture
def sample_customer_features() -> pl.DataFrame:
    """Sample customer feature snapshots."""
    return pl.DataFrame({
        "customer_id": ["C1", "C1", "C1", "C2", "C2", "C3"],
        "computed_at": [
            datetime(2024, 1, 1),   # Before T001
            datetime(2024, 1, 20),  # After T001, before T002
            datetime(2024, 2, 15),  # Before T002
            datetime(2024, 1, 10),  # Before T003
            datetime(2024, 3, 1),   # After T003, before T004
            datetime(2024, 1, 15),  # Before T005
        ],
        "avg_resolution_hours": [24.0, 20.0, 18.0, 36.0, 30.0, 12.0],
        "ticket_count": [5, 8, 10, 2, 5, 3],
    })


@pytest.fixture
def sample_ratings() -> pl.DataFrame:
    """Sample ratings from multiple annotators."""
    return pl.DataFrame({
        "ticket_id": ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"],
        "alice": ["billing", "shipping", "returns", "billing", "shipping", "returns", "other", "billing"],
        "bob":   ["billing", "shipping", "returns", "shipping", "shipping", "returns", "other", "billing"],
        "carol": ["billing", "shipping", "billing", "billing", "shipping", "returns", "other", "other"],
    })


# =============================================================================
# Test Data Generation (10 points)
# =============================================================================


def test_data_generation() -> None:
    """Test that data generation is reproducible (10 points)."""
    # Import the student's generate_data module
    from lab.generate_data import generate_all_data

    # Generate twice with same seed
    data1 = generate_all_data(seed=42)
    data2 = generate_all_data(seed=42)

    # Verify reproducibility
    assert data1["tickets"].equals(data2["tickets"]), "Tickets not reproducible"
    assert data1["features"].equals(data2["features"]), "Features not reproducible"
    assert data1["labels"].equals(data2["labels"]), "Labels not reproducible"

    # Verify data shape
    assert len(data1["tickets"]) == 500, "Should generate 500 tickets"
    assert len(data1["features"]) == 1000, "Should generate 1000 feature snapshots"


# =============================================================================
# Point-in-Time Join Tests (25 points)
# =============================================================================


def test_pit_join_correctness(
    sample_tickets: pl.DataFrame,
    sample_customer_features: pl.DataFrame,
) -> None:
    """Test PIT join returns correct features (10 points)."""
    from lab.feature_pipeline import create_training_features

    result = create_training_features(
        sample_tickets,
        sample_customer_features,
        max_lookback_days=60,
    )

    # T001 (Jan 15) should get features from Jan 1 (the only one before it)
    t001 = result.filter(pl.col("ticket_id") == "T001")
    assert t001["avg_resolution_hours"][0] == 24.0
    assert t001["ticket_count"][0] == 5

    # T002 (Feb 20) should get features from Feb 15 (most recent before Feb 20)
    t002 = result.filter(pl.col("ticket_id") == "T002")
    assert t002["avg_resolution_hours"][0] == 18.0
    assert t002["ticket_count"][0] == 10


def test_pit_join_lookback(
    sample_tickets: pl.DataFrame,
    sample_customer_features: pl.DataFrame,
) -> None:
    """Test PIT join respects max_lookback (5 points)."""
    from lab.feature_pipeline import create_training_features

    # With 10-day lookback, T002 (Feb 20) should get Feb 15 features (5 days ago)
    # But T001 (Jan 15) should NOT get Jan 1 features (14 days ago)
    result = create_training_features(
        sample_tickets,
        sample_customer_features,
        max_lookback_days=10,
    )

    t002 = result.filter(pl.col("ticket_id") == "T002")
    assert t002["avg_resolution_hours"][0] == 18.0  # Feb 15 features (5 days)

    t001 = result.filter(pl.col("ticket_id") == "T001")
    # Jan 1 is 14 days before Jan 15, should be excluded with 10-day lookback
    assert t001["avg_resolution_hours"][0] is None or t001["avg_resolution_hours"].is_null()[0]


def test_pit_join_missing(
    sample_tickets: pl.DataFrame,
) -> None:
    """Test PIT join handles missing features gracefully (5 points)."""
    from lab.feature_pipeline import create_training_features

    # Create features only for C1
    features_c1_only = pl.DataFrame({
        "customer_id": ["C1"],
        "computed_at": [datetime(2024, 1, 10)],
        "avg_resolution_hours": [24.0],
        "ticket_count": [5],
    })

    result = create_training_features(
        sample_tickets,
        features_c1_only,
        max_lookback_days=60,
    )

    # C2 and C3 tickets should have null features
    c2_tickets = result.filter(pl.col("customer_id") == "C2")
    assert c2_tickets["avg_resolution_hours"].is_null().all()

    c3_tickets = result.filter(pl.col("customer_id") == "C3")
    assert c3_tickets["avg_resolution_hours"].is_null().all()


def test_pit_join_no_leakage(
    sample_tickets: pl.DataFrame,
    sample_customer_features: pl.DataFrame,
) -> None:
    """Test PIT join validates no leakage (5 points)."""
    from lab.feature_pipeline import create_training_features, validate_no_leakage

    result = create_training_features(
        sample_tickets,
        sample_customer_features,
        max_lookback_days=60,
    )

    validation = validate_no_leakage(result)

    assert validation["valid"], f"Leakage detected: {validation.get('leakage_examples', [])}"
    assert validation["leakage_rows"] == 0


# =============================================================================
# Label Quality Tests (20 points)
# =============================================================================


def test_label_quality_kappa(sample_ratings: pl.DataFrame) -> None:
    """Test label quality computes Kappa correctly (10 points)."""
    from lab.feature_pipeline import analyze_label_quality

    report = analyze_label_quality(sample_ratings, ["alice", "bob", "carol"])

    # Check structure
    assert isinstance(report, LabelQualityReport)
    assert report.n_raters == 3
    assert report.n_items == 8

    # Check pairwise kappas exist
    assert len(report.cohens_kappa_pairs) == 3  # 3 pairs: (a,b), (a,c), (b,c)

    # Verify kappa is in valid range
    for pair, kappa in report.cohens_kappa_pairs.items():
        assert -1 <= kappa <= 1, f"Invalid kappa for {pair}: {kappa}"


def test_label_quality_issues() -> None:
    """Test label quality identifies issues (10 points)."""
    from lab.feature_pipeline import analyze_label_quality

    # Create low-agreement data
    low_agreement = pl.DataFrame({
        "item": ["1", "2", "3", "4"],
        "rater1": ["a", "a", "a", "a"],
        "rater2": ["b", "b", "b", "b"],  # Complete disagreement
    })

    report = analyze_label_quality(low_agreement, ["rater1", "rater2"])

    # Should identify low agreement issue
    assert len(report.issues) > 0, "Should identify low agreement"
    assert report.average_kappa < 0.4, "Kappa should be low for complete disagreement"


# =============================================================================
# Consensus Label Tests (15 points)
# =============================================================================


def test_consensus_majority(sample_ratings: pl.DataFrame) -> None:
    """Test consensus handles majority vote (10 points)."""
    from lab.feature_pipeline import compute_consensus_labels

    result = compute_consensus_labels(sample_ratings, ["alice", "bob", "carol"])

    # T1: all say "billing" -> billing
    t1 = result.filter(pl.col("ticket_id") == "T1")
    assert t1["consensus_label"][0] == "billing"
    assert t1["agreement_count"][0] == 3

    # T6: all say "returns" -> returns
    t6 = result.filter(pl.col("ticket_id") == "T6")
    assert t6["consensus_label"][0] == "returns"


def test_consensus_ties() -> None:
    """Test consensus handles ties correctly (5 points)."""
    from lab.feature_pipeline import compute_consensus_labels

    # Create a tie scenario
    tie_data = pl.DataFrame({
        "item_id": ["X1"],
        "rater1": ["category_a"],
        "rater2": ["category_b"],
        "rater3": ["category_c"],  # Three-way tie
    })

    result = compute_consensus_labels(tie_data, ["rater1", "rater2", "rater3"])

    # Should pick alphabetically first
    assert result["consensus_label"][0] == "category_a"
    assert result["is_ambiguous"][0] == True  # noqa: E712


# =============================================================================
# SFT Dataset Tests (15 points)
# =============================================================================


def test_sft_validation() -> None:
    """Test SFT dataset validates examples (10 points)."""
    from lab.feature_pipeline import build_sft_dataset

    # Create valid training data
    training_data = pl.DataFrame({
        "ticket_id": ["T1", "T2", "T3"],
        "prompt": [
            "Subject: Order delay\nBody: My order is late.",
            "Subject: Refund\nBody: I want a refund.",
            "Subject: Size\nBody: Need different size.",
        ],
        "completion": [
            "Category: shipping\nConfidence: high",
            "Category: returns\nConfidence: high",
            "Category: returns\nConfidence: medium",
        ],
    })

    export = build_sft_dataset(training_data, Path("/tmp/test_sft.jsonl"))

    assert export.validation.valid
    assert export.validation.valid_examples == 3
    assert export.validation.invalid_examples == 0


def test_sft_export(tmp_path: Path) -> None:
    """Test SFT dataset exports correctly (5 points)."""
    from lab.feature_pipeline import build_sft_dataset

    training_data = pl.DataFrame({
        "ticket_id": ["T1"],
        "prompt": ["What is the return policy?"],
        "completion": ["Our return policy allows returns within 30 days."],
    })

    output_path = tmp_path / "sft_test.jsonl"
    export = build_sft_dataset(training_data, output_path)
    export.save(output_path)

    assert output_path.exists()
    assert output_path.with_suffix(".meta.json").exists()

    # Verify JSONL format
    import json
    with open(output_path) as f:
        line = f.readline()
        data = json.loads(line)
        assert "messages" in data or "prompt" in data


# =============================================================================
# DPO Dataset Tests (15 points)
# =============================================================================


def test_dpo_validation() -> None:
    """Test DPO dataset validates pairs (10 points)."""
    from lab.feature_pipeline import build_dpo_dataset

    # Create preference pairs
    preferences = pl.DataFrame({
        "query": [
            "How do I return an item?",
            "Where is my order?",
        ],
        "chosen": [
            "To return an item, log into your account and go to Order History...",
            "I'll check on your order status. Your tracking number is...",
        ],
        "rejected": [
            "See our return policy.",
            "Check the website.",
        ],
    })

    export = build_dpo_dataset(preferences, Path("/tmp/test_dpo.jsonl"))

    assert export.validation.valid
    assert export.validation.valid_examples == 2


def test_dpo_export(tmp_path: Path) -> None:
    """Test DPO dataset exports correctly (5 points)."""
    from lab.feature_pipeline import build_dpo_dataset

    preferences = pl.DataFrame({
        "query": ["What is the warranty?"],
        "chosen": ["Our products come with a lifetime warranty covering..."],
        "rejected": ["Check the warranty page."],
    })

    output_path = tmp_path / "dpo_test.jsonl"
    export = build_dpo_dataset(preferences, output_path)
    export.save(output_path)

    assert output_path.exists()
    assert output_path.with_suffix(".meta.json").exists()

    # Verify JSONL format
    import json
    with open(output_path) as f:
        line = f.readline()
        data = json.loads(line)
        assert "prompt" in data
        assert "chosen" in data
        assert "rejected" in data


# =============================================================================
# Integration Tests
# =============================================================================


def test_full_pipeline(tmp_path: Path) -> None:
    """Test the complete pipeline end-to-end."""
    from lab.feature_pipeline import (
        analyze_label_quality,
        build_sft_dataset,
        compute_consensus_labels,
        create_training_features,
    )
    from lab.generate_data import generate_all_data

    # Generate data
    data = generate_all_data(seed=42)

    # Create features
    features_df = create_training_features(
        data["tickets"],
        data["features"],
        max_lookback_days=30,
    )

    # Analyze label quality
    report = analyze_label_quality(data["labels"], ["rater_a", "rater_b", "rater_c"])

    # Compute consensus
    consensus = compute_consensus_labels(data["labels"], ["rater_a", "rater_b", "rater_c"])

    # Build SFT dataset
    # Merge features with consensus labels
    training_df = features_df.join(
        consensus.select(["ticket_id", "consensus_label"]),
        on="ticket_id",
        how="left",
    )

    # Create prompts and completions
    training_df = training_df.with_columns([
        (
            pl.lit("Classify this ticket:\n\nSubject: ") +
            pl.col("subject") +
            pl.lit("\n")
        ).alias("prompt"),
        (pl.lit("Category: ") + pl.col("consensus_label")).alias("completion"),
    ])

    # Filter to only labeled tickets
    training_df = training_df.filter(pl.col("consensus_label").is_not_null())

    output_path = tmp_path / "sft_pipeline.jsonl"
    export = build_sft_dataset(training_df, output_path)

    assert export.validation.valid_examples > 0
