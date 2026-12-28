"""Solution for Lab 2.1: Point-in-Time Features & Training Data.

This module implements:
- Point-in-time feature joins
- Label quality analysis
- Consensus labeling
- SFT/DPO dataset building
"""

from collections import Counter
from datetime import timedelta
from pathlib import Path
from typing import Any

import polars as pl

from aide.features import (
    DPOExport,
    LabelQualityReport,
    PointInTimeJoin,
    PointInTimeJoinConfig,
    SFTExport,
    TrainingDataBuilder,
    TrainingDataConfig,
    compute_label_quality,
)


def create_training_features(
    tickets: pl.DataFrame,
    customer_features: pl.DataFrame,
    max_lookback_days: int = 30,
) -> pl.DataFrame:
    """Join tickets with customer features using point-in-time semantics.

    Returns tickets enriched with the most recent customer features
    that were available at ticket creation time.

    Args:
        tickets: DataFrame with tickets (must have customer_id, created_at).
        customer_features: DataFrame with features (must have customer_id, computed_at).
        max_lookback_days: Maximum days to look back for features.

    Returns:
        Tickets with feature columns added.
    """
    config = PointInTimeJoinConfig(
        entity_col="customer_id",
        time_col="created_at",
        feature_time_col="computed_at",
        max_lookback=timedelta(days=max_lookback_days),
    )

    pit = PointInTimeJoin(config)
    result = pit.join(tickets, customer_features)

    return result


def validate_no_leakage(result: pl.DataFrame) -> dict[str, Any]:
    """Validate that no temporal leakage occurred in the join.

    Args:
        result: Result of point-in-time join with computed_at_matched column.

    Returns:
        Validation result dict with 'valid', 'leakage_rows', etc.
    """
    # Filter to rows with feature matches
    matched_col = "computed_at_matched"

    if matched_col not in result.columns:
        return {
            "valid": True,
            "total_rows": len(result),
            "matched_rows": 0,
            "unmatched_rows": len(result),
            "leakage_rows": 0,
        }

    with_matches = result.filter(pl.col(matched_col).is_not_null())

    if len(with_matches) == 0:
        return {
            "valid": True,
            "total_rows": len(result),
            "matched_rows": 0,
            "unmatched_rows": len(result),
            "leakage_rows": 0,
        }

    # Check for any rows where feature time > event time
    leakage = with_matches.filter(pl.col(matched_col) > pl.col("created_at"))

    return {
        "valid": len(leakage) == 0,
        "total_rows": len(result),
        "matched_rows": len(with_matches),
        "unmatched_rows": len(result) - len(with_matches),
        "leakage_rows": len(leakage),
        "leakage_examples": leakage.head(5).to_dicts() if len(leakage) > 0 else [],
    }


def analyze_label_quality(
    labels_df: pl.DataFrame,
    rater_columns: list[str],
) -> LabelQualityReport:
    """Analyze inter-rater agreement and class distribution.

    Args:
        labels_df: DataFrame with item_id and rater columns.
        rater_columns: Columns containing rater labels.

    Returns:
        LabelQualityReport with Kappa values and recommendations.
    """
    return compute_label_quality(labels_df, rater_columns)


def compute_consensus_labels(
    labels_df: pl.DataFrame,
    rater_columns: list[str],
    min_agreement: int = 2,
) -> pl.DataFrame:
    """Compute consensus labels using majority vote.

    Args:
        labels_df: DataFrame with item_id and rater columns.
        rater_columns: Columns containing rater labels.
        min_agreement: Minimum raters that must agree for consensus.

    Returns:
        DataFrame with ticket_id, consensus_label, agreement_count, is_ambiguous.
    """
    # Get the item ID column (first column not in rater_columns)
    id_col = [c for c in labels_df.columns if c not in rater_columns][0]

    results = []
    for row in labels_df.iter_rows(named=True):
        item_id = row[id_col]

        # Get labels from all raters
        rater_labels = [row[col] for col in rater_columns]

        # Count votes
        vote_counts = Counter(rater_labels)
        most_common = vote_counts.most_common()

        # Get consensus (majority vote, tie-break alphabetically)
        max_count = most_common[0][1]
        tied_labels = sorted([label for label, count in most_common if count == max_count])
        consensus_label = tied_labels[0]

        agreement_count = max_count
        is_ambiguous = agreement_count < min_agreement

        results.append({
            id_col: item_id,
            "consensus_label": consensus_label,
            "agreement_count": agreement_count,
            "is_ambiguous": is_ambiguous,
        })

    return pl.DataFrame(results)


def build_sft_dataset(
    training_data: pl.DataFrame,
    output_path: Path,
) -> SFTExport:
    """Build and validate an SFT dataset for ticket classification.

    Args:
        training_data: DataFrame with 'prompt' and 'completion' columns.
        output_path: Path to save the JSONL output.

    Returns:
        SFTExport with validation results.
    """
    config = TrainingDataConfig(
        format="sft",
        output_format="chat",
        system_prompt="You are a helpful support ticket classifier for NorthPeak Outfitters.",
        min_prompt_length=10,
        min_completion_length=5,
        require_unique_prompts=True,
    )

    builder = TrainingDataBuilder(config)

    # Add examples from DataFrame
    metadata_cols = [c for c in training_data.columns if c not in ["prompt", "completion"]]
    builder.add_sft_from_df(
        training_data,
        prompt_col="prompt",
        completion_col="completion",
        metadata_cols=metadata_cols,
    )

    return builder.build()


def build_dpo_dataset(
    preferences: pl.DataFrame,
    output_path: Path,
) -> DPOExport:
    """Build preference pairs for DPO training.

    Args:
        preferences: DataFrame with 'query', 'chosen' (or 'good_response'),
            and 'rejected' (or 'bad_response') columns.
        output_path: Path to save the JSONL output.

    Returns:
        DPOExport with validation results.
    """
    config = TrainingDataConfig(
        format="dpo",
        system_prompt="You are a helpful customer support agent for NorthPeak Outfitters.",
        require_unique_prompts=True,
    )

    builder = TrainingDataBuilder(config)

    # Normalize column names
    prompt_col = "query" if "query" in preferences.columns else "prompt"
    chosen_col = "good_response" if "good_response" in preferences.columns else "chosen"
    rejected_col = "bad_response" if "bad_response" in preferences.columns else "rejected"

    # Add examples
    for row in preferences.iter_rows(named=True):
        builder.add_dpo(
            prompt=row[prompt_col],
            chosen=row[chosen_col],
            rejected=row[rejected_col],
            metadata={k: v for k, v in row.items() if k not in [prompt_col, chosen_col, rejected_col]},
        )

    return builder.build()


if __name__ == "__main__":
    from generate_data import generate_all_data

    print("Loading tickets and customer history...")
    data = generate_all_data(seed=42)
    print(f"Loaded {len(data['tickets'])} tickets and {len(data['features'])} feature snapshots")

    print("\nRunning point-in-time join...")
    features_df = create_training_features(
        data["tickets"],
        data["features"],
        max_lookback_days=30,
    )

    # Validate
    validation = validate_no_leakage(features_df)
    matched = validation["matched_rows"]
    total = validation["total_rows"]
    print(f"✓ Joined {total} tickets with features")
    print(f"✓ {matched} tickets matched ({100 * matched / total:.1f}%)")

    if validation["valid"]:
        print("✓ No temporal leakage detected")
    else:
        print(f"⚠️ Leakage detected in {validation['leakage_rows']} rows!")

    print("\nAnalyzing label quality...")
    report = analyze_label_quality(data["labels"], ["rater_a", "rater_b", "rater_c"])
    print(f"✓ {report.n_raters} raters, {report.n_items} labeled tickets")
    print(f"✓ Average κ = {report.average_kappa:.2f} ({report.agreement_interpretation})")

    if report.issues:
        for issue in report.issues:
            print(f"  ⚠️ {issue}")

    print("\nComputing consensus labels...")
    consensus = compute_consensus_labels(data["labels"], ["rater_a", "rater_b", "rater_c"])
    ambiguous = consensus.filter(pl.col("is_ambiguous"))
    print(f"✓ {len(consensus)} items labeled")
    print(f"✓ {len(ambiguous)} ambiguous items (agreement < 2)")

    print("\nBuilding SFT dataset...")
    # Join features with consensus
    training_df = data["tickets"].join(
        consensus.select(["ticket_id", "consensus_label"]),
        on="ticket_id",
        how="left",
    )

    # Create prompts and completions
    training_df = training_df.with_columns([
        (
            pl.lit("Classify this support ticket:\n\nSubject: ") +
            pl.col("subject") +
            pl.lit("\nBody: ") +
            pl.col("body")
        ).alias("prompt"),
        (pl.lit("Category: ") + pl.col("consensus_label")).alias("completion"),
    ])

    # Filter to only labeled tickets
    training_df = training_df.filter(pl.col("consensus_label").is_not_null())

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    sft_export = build_sft_dataset(training_df, output_dir / "sft_tickets.jsonl")
    print(f"✓ {sft_export.validation.valid_examples} valid examples")
    print(f"✓ {sft_export.validation.invalid_examples} filtered for quality")

    # Class distribution
    dist = data["labels"]["rater_a"].value_counts().sort("count", descending=True)
    print(f"✓ Class distribution:")
    for row in dist.iter_rows():
        pct = 100 * row[1] / len(data["labels"])
        print(f"    {row[0]}: {pct:.0f}%")

    sft_export.save(output_dir / "sft_tickets.jsonl")
    print(f"\nSaved to {output_dir / 'sft_tickets.jsonl'}")

    # Build DPO dataset
    print("\nBuilding DPO dataset...")
    dpo_export = build_dpo_dataset(data["resolutions"], output_dir / "dpo_responses.jsonl")
    print(f"✓ {dpo_export.validation.valid_examples} valid preference pairs")
    dpo_export.save(output_dir / "dpo_responses.jsonl")
    print(f"Saved to {output_dir / 'dpo_responses.jsonl'}")
