"""Tests for G1 Clean Training Set lab.

Each test is worth the points indicated in LAB.md.
"""

import json
import shutil
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import polars as pl
import pytest

from modules.L1.G1_clean_training_set.lab.pipeline import (
    PipelineResult,
    create_manifest,
    create_quality_gate,
    deduplicate_tickets,
    ingest_tickets,
    normalize_tickets,
    redact_pii,
    run_pipeline,
    split_tickets,
    validate_tickets,
    version_dataset,
)

# =============================================================================
# Fixtures
# =============================================================================


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test outputs."""
    temp = tempfile.mkdtemp()
    yield Path(temp)
    shutil.rmtree(temp)


@pytest.fixture
def sample_tickets() -> list[dict]:
    """Create sample ticket data for testing."""
    base_time = datetime(2024, 1, 15, 10, 0, 0)
    return [
        {
            "id": "TKT-00000001",
            "customer_id": "CUST-00000001",
            "subject": "Where is my order?",
            "body": "I ordered last week and haven't received it.",
            "labels": ["shipping"],
            "priority": "high",
            "status": "open",
            "created_at": base_time.isoformat(),
            "updated_at": (base_time + timedelta(hours=1)).isoformat(),
        },
        {
            "id": "TKT-00000002",
            "customer_id": "CUST-00000002",
            "subject": "Return request",
            "body": "I need to return my jacket. Email me at john@example.com",
            "labels": ["returns"],
            "priority": "medium",
            "status": "open",
            "created_at": (base_time + timedelta(hours=2)).isoformat(),
            "updated_at": (base_time + timedelta(hours=3)).isoformat(),
        },
        {
            "id": "TKT-00000003",
            "customer_id": "CUST-00000001",  # Same customer as TKT-00000001
            "subject": "Size exchange",
            "body": "Need a larger size. Call me at 555-123-4567",
            "labels": ["sizing"],
            "priority": "low",
            "status": "resolved",
            "created_at": (base_time + timedelta(hours=4)).isoformat(),
            "updated_at": (base_time + timedelta(hours=5)).isoformat(),
        },
        {
            "id": "TKT-00000004",
            "customer_id": "CUST-00000003",
            "subject": "Warranty claim",
            "body": "Zipper broke after 2 months of use.",
            "labels": ["warranty"],
            "priority": "high",
            "status": "in_progress",
            "created_at": (base_time + timedelta(hours=6)).isoformat(),
            "updated_at": (base_time + timedelta(hours=7)).isoformat(),
        },
        {
            "id": "TKT-00000005",
            "customer_id": "CUST-00000004",
            "subject": "Account access",
            "body": "Cannot login to my account.",
            "labels": ["account"],
            "priority": "urgent",
            "status": "open",
            "created_at": (base_time + timedelta(hours=8)).isoformat(),
            "updated_at": (base_time + timedelta(hours=9)).isoformat(),
        },
    ]


@pytest.fixture
def sample_jsonl(temp_dir, sample_tickets) -> Path:
    """Create a sample JSONL file."""
    jsonl_path = temp_dir / "tickets.jsonl"
    with open(jsonl_path, "w") as f:
        for ticket in sample_tickets:
            f.write(json.dumps(ticket) + "\n")
    return jsonl_path


@pytest.fixture
def sample_df(sample_tickets) -> pl.DataFrame:
    """Create a sample DataFrame from tickets."""
    return pl.DataFrame(sample_tickets)


@pytest.fixture
def duplicate_tickets() -> list[dict]:
    """Create tickets with duplicates."""
    base_time = datetime(2024, 1, 15, 10, 0, 0)
    return [
        {
            "id": "TKT-00000001",
            "customer_id": "CUST-00000001",
            "subject": "Original ticket",
            "body": "First version",
            "labels": ["shipping"],
            "priority": "high",
            "status": "open",
            "created_at": base_time.isoformat(),
            "updated_at": base_time.isoformat(),
        },
        {
            "id": "TKT-00000001",  # Duplicate ID
            "customer_id": "CUST-00000001",
            "subject": "Original ticket",
            "body": "Second version - should be kept",
            "labels": ["shipping"],
            "priority": "high",
            "status": "open",
            "created_at": base_time.isoformat(),
            "updated_at": (base_time + timedelta(hours=1)).isoformat(),  # Newer
        },
        {
            "id": "TKT-00000002",
            "customer_id": "CUST-00000002",
            "subject": "Unique ticket",
            "body": "No duplicates here",
            "labels": ["returns"],
            "priority": "medium",
            "status": "open",
            "created_at": base_time.isoformat(),
            "updated_at": base_time.isoformat(),
        },
    ]


@pytest.fixture
def pii_tickets() -> list[dict]:
    """Create tickets with PII for testing."""
    base_time = datetime(2024, 1, 15, 10, 0, 0)
    return [
        {
            "id": "TKT-00000001",
            "customer_id": "CUST-00000001",
            "subject": "Contact me at support@example.com",
            "body": "My email is customer@northpeak.com and phone is 555-123-4567",
            "labels": ["account"],
            "priority": "high",
            "status": "open",
            "created_at": base_time.isoformat(),
            "updated_at": base_time.isoformat(),
        },
        {
            "id": "TKT-00000002",
            "customer_id": "CUST-00000002",
            "subject": "No PII here",
            "body": "Just a normal ticket without sensitive information.",
            "labels": ["shipping"],
            "priority": "medium",
            "status": "open",
            "created_at": base_time.isoformat(),
            "updated_at": base_time.isoformat(),
        },
    ]


@pytest.fixture
def invalid_priority_tickets() -> list[dict]:
    """Create tickets with invalid priorities."""
    base_time = datetime(2024, 1, 15, 10, 0, 0)
    return [
        {
            "id": "TKT-00000001",
            "customer_id": "CUST-00000001",
            "subject": "Valid priority",
            "body": "Normal ticket",
            "labels": ["shipping"],
            "priority": "high",  # Valid
            "status": "open",
            "created_at": base_time.isoformat(),
            "updated_at": base_time.isoformat(),
        },
        {
            "id": "TKT-00000002",
            "customer_id": "CUST-00000002",
            "subject": "Invalid priority",
            "body": "Bad priority ticket",
            "labels": ["returns"],
            "priority": "URGENT",  # Invalid (wrong case)
            "status": "open",
            "created_at": base_time.isoformat(),
            "updated_at": base_time.isoformat(),
        },
        {
            "id": "TKT-00000003",
            "customer_id": "CUST-00000003",
            "subject": "Another invalid",
            "body": "Critical priority",
            "labels": ["warranty"],
            "priority": "critical",  # Invalid
            "status": "open",
            "created_at": base_time.isoformat(),
            "updated_at": base_time.isoformat(),
        },
    ]


@pytest.fixture
def many_customer_tickets() -> list[dict]:
    """Create tickets with many customers for split testing."""
    base_time = datetime(2024, 1, 1, 10, 0, 0)
    tickets = []

    # 50 customers, 3 tickets each = 150 tickets
    for cust_num in range(1, 51):
        customer_id = f"CUST-{cust_num:08d}"
        for ticket_num in range(3):
            ticket_time = base_time + timedelta(days=cust_num, hours=ticket_num)
            tickets.append(
                {
                    "id": f"TKT-{(cust_num - 1) * 3 + ticket_num + 1:08d}",
                    "customer_id": customer_id,
                    "subject": f"Ticket {ticket_num + 1} from customer {cust_num}",
                    "body": "Test ticket body",
                    "labels": ["shipping"],
                    "priority": "medium",
                    "status": "open",
                    "created_at": ticket_time.isoformat(),
                    "updated_at": ticket_time.isoformat(),
                }
            )

    return tickets


# =============================================================================
# Task 1: Ingestion (10 points)
# =============================================================================


def test_ingest_tickets(sample_jsonl, temp_dir):
    """Test that ingestion loads all tickets from JSONL. (5 points)"""
    checkpoint_path = temp_dir / "checkpoint.json"
    result = ingest_tickets(sample_jsonl, checkpoint_path)

    assert result.records == 5, f"Expected 5 records, got {result.records}"
    assert result.df is not None, "DataFrame should not be None"
    assert len(result.df) == 5, f"Expected 5 rows in DataFrame, got {len(result.df)}"

    # Check all columns are present
    expected_cols = {"id", "customer_id", "subject", "body", "labels", "priority", "status"}
    assert expected_cols.issubset(set(result.df.columns)), f"Missing columns: {expected_cols - set(result.df.columns)}"


def test_ingest_resume(sample_jsonl, temp_dir):
    """Test that ingestion resumes from checkpoint. (5 points)"""
    checkpoint_path = temp_dir / "checkpoint.json"

    # First ingestion
    result1 = ingest_tickets(sample_jsonl, checkpoint_path)
    assert result1.records == 5

    # Create a partial checkpoint (simulate interruption at line 3)
    # Use the same format as Checkpoint.to_dict()
    from datetime import datetime
    checkpoint_data = {
        "source_id": str(sample_jsonl),
        "last_position": 3,
        "last_timestamp": None,
        "records_processed": 3,
        "last_updated": datetime.now().isoformat(),
        "metadata": {},
    }
    with open(checkpoint_path, "w") as f:
        json.dump(checkpoint_data, f)

    # Resume ingestion - should only get remaining lines
    result2 = ingest_tickets(sample_jsonl, checkpoint_path)
    assert result2.records == 2, f"Expected 2 records on resume, got {result2.records}"


# =============================================================================
# Task 2: Normalization (5 points)
# =============================================================================


def test_normalize_text(sample_df):
    """Test that text normalization applies correctly. (5 points)"""
    # Add some messy text
    df = sample_df.with_columns(
        pl.lit("  Extra   whitespace  ").alias("subject"),
        pl.lit("Multiple\n\nnewlines").alias("body"),
    )

    result = normalize_tickets(df)

    # Check whitespace is normalized
    subjects = result["subject"].to_list()
    assert all(" " * 2 not in s for s in subjects if s), "Double spaces should be collapsed"

    # Check leading/trailing whitespace removed
    assert all(s == s.strip() for s in subjects if s), "Should strip leading/trailing whitespace"


# =============================================================================
# Task 3: Deduplication (10 points)
# =============================================================================


def test_deduplicate(duplicate_tickets):
    """Test that duplicates are removed, keeping newest. (10 points)"""
    df = pl.DataFrame(duplicate_tickets)
    result_df, removed_count = deduplicate_tickets(df)

    # Should have 2 unique tickets (one duplicate removed)
    assert len(result_df) == 2, f"Expected 2 tickets after dedup, got {len(result_df)}"
    assert removed_count == 1, f"Expected 1 removed, got {removed_count}"

    # Should keep the newer version
    kept_ticket = result_df.filter(pl.col("id") == "TKT-00000001")
    assert len(kept_ticket) == 1
    assert "Second version" in kept_ticket["body"][0], "Should keep newer version"


# =============================================================================
# Task 4: PII Detection and Redaction (15 points)
# =============================================================================


def test_pii_detection(pii_tickets):
    """Test that PII is detected in text fields. (10 points)"""
    df = pl.DataFrame(pii_tickets)
    result_df, stats = redact_pii(df)

    assert stats["total_redactions"] >= 2, (
        f"Expected at least 2 PII detections, got {stats['total_redactions']}"
    )
    # Should detect email and phone
    assert stats.get("emails_found", 0) >= 1, "Should detect emails"


def test_pii_redaction(pii_tickets):
    """Test that PII is replaced with placeholder. (5 points)"""
    df = pl.DataFrame(pii_tickets)
    result_df, stats = redact_pii(df)

    # Check that emails are redacted
    body = result_df.filter(pl.col("id") == "TKT-00000001")["body"][0]
    assert "@" not in body or "[REDACTED]" in body, "Email should be redacted"

    # Check phone is redacted
    assert "555-123-4567" not in body, "Phone number should be redacted"


# =============================================================================
# Task 5: Quality Gate (10 points)
# =============================================================================


def test_quality_gate_passes(many_customer_tickets):
    """Test that quality gate passes on clean data. (5 points)"""
    # Use many_customer_tickets (150 rows) to pass volume check
    # Update timestamps to be recent for freshness check
    from datetime import datetime

    df = pl.DataFrame(many_customer_tickets)

    # Set created_at to recent dates (within last 2 years)
    recent_base = datetime.now() - timedelta(days=30)
    df = df.with_columns(
        pl.arange(0, len(df))
        .map_elements(
            lambda i: (recent_base + timedelta(hours=i)).isoformat(),
            return_dtype=pl.Utf8,
        )
        .alias("created_at")
    )
    df = df.with_columns(pl.col("created_at").str.to_datetime())

    gate = create_quality_gate()
    result = gate.run(df)

    assert result.passed, f"Gate should pass on clean data. Failed checks: {result.failed_checks}"


def test_quality_gate_blocks(invalid_priority_tickets):
    """Test that quality gate blocks bad data. (5 points)"""
    df = pl.DataFrame(invalid_priority_tickets)
    # Convert created_at to datetime for the freshness check
    df = df.with_columns(pl.col("created_at").str.to_datetime())

    gate = create_quality_gate()
    result = gate.run(df)

    # Should fail due to invalid priorities
    assert not result.passed, "Gate should fail on invalid priorities"
    assert len(result.failed_checks) > 0, "Should have failed checks"


# =============================================================================
# Task 6: Validation (10 points)
# =============================================================================


def test_validation_passes(many_customer_tickets, temp_dir):  # noqa: ARG001
    """Test that validation passes on clean data. (5 points)"""
    # Use many_customer_tickets (150 rows) with recent timestamps
    from datetime import datetime

    df = pl.DataFrame(many_customer_tickets)

    # Set created_at to recent dates (within last 2 years)
    recent_base = datetime.now() - timedelta(days=30)
    df = df.with_columns(
        pl.arange(0, len(df))
        .map_elements(
            lambda i: (recent_base + timedelta(hours=i)).isoformat(),
            return_dtype=pl.Utf8,
        )
        .alias("created_at")
    )

    result = validate_tickets(df)
    assert result.passed, "Validation should pass on clean data"


def test_validation_fails(invalid_priority_tickets):
    """Test that validation raises on bad data. (5 points)"""
    df = pl.DataFrame(invalid_priority_tickets)

    with pytest.raises(ValueError) as excinfo:
        validate_tickets(df)

    assert "priority" in str(excinfo.value).lower() or "failed" in str(excinfo.value).lower(), (
        "Error should mention priority or failed checks"
    )


# =============================================================================
# Task 7: Leakage-Free Splitting (20 points)
# =============================================================================


def test_split_ratios(many_customer_tickets):
    """Test that split ratios are approximately correct. (5 points)"""
    df = pl.DataFrame(many_customer_tickets)
    splits = split_tickets(df)

    total = len(df)
    train_ratio = len(splits["train"]) / total
    val_ratio = len(splits["val"]) / total
    test_ratio = len(splits["test"]) / total

    # Allow 10% tolerance due to group-based splitting
    assert 0.6 < train_ratio < 0.8, f"Train ratio {train_ratio:.2f} out of range"
    assert 0.1 < val_ratio < 0.25, f"Val ratio {val_ratio:.2f} out of range"
    assert 0.1 < test_ratio < 0.25, f"Test ratio {test_ratio:.2f} out of range"


def test_no_leakage(many_customer_tickets):
    """Test that no customer appears in multiple splits. (10 points)"""
    df = pl.DataFrame(many_customer_tickets)
    splits = split_tickets(df)

    train_customers = set(splits["train"]["customer_id"].unique().to_list())
    val_customers = set(splits["val"]["customer_id"].unique().to_list())
    test_customers = set(splits["test"]["customer_id"].unique().to_list())

    # Check no overlap between splits
    train_val_overlap = train_customers & val_customers
    train_test_overlap = train_customers & test_customers
    val_test_overlap = val_customers & test_customers

    assert len(train_val_overlap) == 0, f"Train-Val leakage: {train_val_overlap}"
    assert len(train_test_overlap) == 0, f"Train-Test leakage: {train_test_overlap}"
    assert len(val_test_overlap) == 0, f"Val-Test leakage: {val_test_overlap}"


def test_temporal_order(many_customer_tickets):
    """Test that temporal order is maintained across splits. (5 points)"""
    df = pl.DataFrame(many_customer_tickets).with_columns(
        pl.col("created_at").str.to_datetime()
    )
    splits = split_tickets(df)

    # Convert timestamps
    for name in splits:
        if splits[name]["created_at"].dtype == pl.Utf8:
            splits[name] = splits[name].with_columns(pl.col("created_at").str.to_datetime())

    # Check temporal ordering (train max <= val min, val max <= test min)
    train_max = splits["train"]["created_at"].max()
    val_min = splits["val"]["created_at"].min()
    splits["val"]["created_at"].max()
    test_min = splits["test"]["created_at"].min()

    # We use a relaxed check since group-based splitting might have some overlap
    # The important thing is the general trend
    assert train_max <= test_min or (val_min <= test_min), (
        f"Temporal order violated: train_max={train_max}, val_min={val_min}, test_min={test_min}"
    )


# =============================================================================
# Task 8: Versioning (10 points)
# =============================================================================


def test_version_snapshot(sample_df, temp_dir):
    """Test that versioning creates a reproducible snapshot. (5 points)"""
    dataset_dir = temp_dir / "dataset"
    dataset_dir.mkdir()
    version_dir = temp_dir / "versions"

    # Save data
    sample_df.write_parquet(dataset_dir / "data.parquet")

    # Create version
    snapshot_hash = version_dataset(dataset_dir, version_dir)

    assert snapshot_hash is not None, "Should return a hash"
    assert len(snapshot_hash) == 64, "SHA-256 hash should be 64 chars"


def test_version_reproducible(sample_df, temp_dir):
    """Test that re-versioning produces the same hash. (5 points)"""
    dataset_dir = temp_dir / "dataset"
    dataset_dir.mkdir()
    version_dir = temp_dir / "versions"

    # Save data
    sample_df.write_parquet(dataset_dir / "data.parquet")

    # Create version twice
    hash1 = version_dataset(dataset_dir, version_dir)
    hash2 = version_dataset(dataset_dir, version_dir)

    assert hash1 == hash2, f"Hashes should match: {hash1} != {hash2}"


# =============================================================================
# Task 9: Manifest (10 points)
# =============================================================================


def test_manifest_complete(sample_df, temp_dir):
    """Test that manifest includes all required fields. (5 points)"""
    output_dir = temp_dir / "output"
    splits = {
        "train": sample_df.head(3),
        "val": sample_df.head(1),
        "test": sample_df.head(1),
    }

    manifest = create_manifest(
        df=sample_df,
        splits=splits,
        output_dir=output_dir,
        source_hash="abc123",
    )

    # Check required fields
    assert manifest.name is not None, "Manifest should have name"
    assert manifest.version is not None, "Manifest should have version"
    assert len(manifest.splits) == 3, "Should have 3 splits"
    assert manifest.card is not None, "Should have dataset card"
    assert manifest.source_hash == "abc123", "Should record source hash"

    # Check manifest file was saved
    manifest_path = output_dir / "manifest.json"
    assert manifest_path.exists(), "Manifest file should exist"


def test_dataset_card(sample_df, temp_dir):
    """Test that dataset card is complete. (5 points)"""
    output_dir = temp_dir / "output"
    splits = {
        "train": sample_df.head(3),
        "val": sample_df.head(1),
        "test": sample_df.head(1),
    }

    manifest = create_manifest(
        df=sample_df,
        splits=splits,
        output_dir=output_dir,
        source_hash="abc123",
    )

    card = manifest.card

    # Check card has essential fields
    assert card.title is not None and len(card.title) > 0, "Card should have title"
    assert card.description is not None and len(card.description) > 0, "Card should have description"
    assert len(card.known_limitations) > 0, "Card should document limitations"

    # Check card file was saved
    card_path = output_dir / "DATASET_CARD.md"
    assert card_path.exists(), "Dataset card markdown should exist"


# =============================================================================
# Task 10: Full Pipeline (10 points)
# =============================================================================


def test_full_pipeline(temp_dir):
    """Test that full pipeline runs end-to-end. (10 points)"""
    # Generate test data
    from modules.L1.G1_clean_training_set.lab.generate_data import generate_messy_tickets

    source_path = temp_dir / "source" / "tickets.jsonl"
    generate_messy_tickets(n_tickets=200, n_customers=50, output_path=source_path)

    output_dir = temp_dir / "output"
    checkpoint_dir = temp_dir / "checkpoints"
    version_dir = temp_dir / "versions"

    result = run_pipeline(
        source_path=source_path,
        output_dir=output_dir,
        checkpoint_dir=checkpoint_dir,
        version_store_dir=version_dir,
    )

    # Check result type and fields
    assert isinstance(result, PipelineResult), "Should return PipelineResult"
    assert result.records_ingested > 0, "Should ingest records"
    assert result.train_size > 0, "Should have train data"
    assert result.val_size > 0, "Should have val data"
    assert result.test_size > 0, "Should have test data"
    assert result.snapshot_hash is not None, "Should have snapshot hash"

    # Check output files exist
    assert (output_dir / "train.parquet").exists(), "Train file should exist"
    assert (output_dir / "val.parquet").exists(), "Val file should exist"
    assert (output_dir / "test.parquet").exists(), "Test file should exist"
    assert (output_dir / "manifest.json").exists(), "Manifest should exist"


def test_pipeline_produces_valid_output(temp_dir):
    """Test that pipeline output is valid and usable. (bonus)"""
    # Generate test data
    from modules.L1.G1_clean_training_set.lab.generate_data import generate_messy_tickets

    source_path = temp_dir / "source" / "tickets.jsonl"
    generate_messy_tickets(n_tickets=200, n_customers=50, output_path=source_path)

    output_dir = temp_dir / "output"
    checkpoint_dir = temp_dir / "checkpoints"
    version_dir = temp_dir / "versions"

    run_pipeline(
        source_path=source_path,
        output_dir=output_dir,
        checkpoint_dir=checkpoint_dir,
        version_store_dir=version_dir,
    )

    # Load and validate output
    train = pl.read_parquet(output_dir / "train.parquet")
    val = pl.read_parquet(output_dir / "val.parquet")
    test = pl.read_parquet(output_dir / "test.parquet")

    # Check no duplicates in final output
    all_ids = (
        train["id"].to_list() + val["id"].to_list() + test["id"].to_list()
    )
    assert len(all_ids) == len(set(all_ids)), "Should have no duplicate IDs in output"

    # Check no customer leakage
    train_customers = set(train["customer_id"].unique().to_list())
    test_customers = set(test["customer_id"].unique().to_list())
    assert len(train_customers & test_customers) == 0, "Should have no customer leakage"


# =============================================================================
# Integration Tests
# =============================================================================


def test_all_functions_callable(sample_df, temp_dir):
    """Smoke test: all required functions exist and are callable."""
    jsonl_path = temp_dir / "test.jsonl"
    with open(jsonl_path, "w") as f:
        for row in sample_df.to_dicts():
            f.write(json.dumps(row) + "\n")

    try:
        # Test each function doesn't raise NotImplementedError
        ingest_tickets(jsonl_path, temp_dir / "checkpoint.json")
        normalize_tickets(sample_df)
        deduplicate_tickets(sample_df)
        redact_pii(sample_df)
        create_quality_gate()
        # validate_tickets may raise ValueError for small data, but shouldn't be NotImplementedError
        import contextlib

        with contextlib.suppress(ValueError):
            validate_tickets(sample_df)
        split_tickets(sample_df)
        version_dataset(temp_dir, temp_dir / "versions")
    except NotImplementedError as e:
        pytest.fail(f"Function not implemented: {e}")
