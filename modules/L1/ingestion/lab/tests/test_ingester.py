"""Tests for Lab 1.2 - Incremental Ingestion.

These tests verify that you can build a resumable, idempotent ingester.

Run: pytest modules/L1/ingestion/lab/tests/ -v
"""

import json
import time
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import pytest


@pytest.fixture
def sample_jsonl(tmp_path: Path) -> Path:
    """Create a sample JSONL file for testing."""
    data = [
        {"id": f"ticket-{i:03d}", "subject": f"Test ticket {i}", "priority": "medium"}
        for i in range(100)
    ]

    jsonl_path = tmp_path / "tickets.jsonl"
    with open(jsonl_path, "w") as f:
        for record in data:
            f.write(json.dumps(record) + "\n")

    return jsonl_path


@pytest.fixture
def checkpoint_dir(tmp_path: Path) -> Path:
    """Create a checkpoint directory."""
    cp_dir = tmp_path / "checkpoints"
    cp_dir.mkdir()
    return cp_dir


class TestCheckpointPersistence:
    """Test Task 1: Checkpoint save and load."""

    def test_checkpoint_persistence(self, tmp_path: Path) -> None:
        """Test that checkpoints save and load correctly.

        Points: 10
        """
        from modules.L1.ingestion.lab.ingester import Checkpoint

        # Create checkpoint
        checkpoint = Checkpoint(
            source_id="test_source",
            last_position=50,
            records_processed=50,
            metadata={"file_hash": "abc123"},
        )

        # Save
        checkpoint_path = tmp_path / "checkpoint.json"
        checkpoint.save(checkpoint_path)

        # Verify file exists
        assert checkpoint_path.exists(), "Checkpoint file should be created"

        # Load
        loaded = Checkpoint.load(checkpoint_path)
        assert loaded is not None, "Checkpoint should load successfully"

        # Verify fields
        assert loaded.source_id == "test_source"
        assert loaded.last_position == 50
        assert loaded.records_processed == 50
        assert loaded.metadata.get("file_hash") == "abc123"

    def test_checkpoint_load_missing(self, tmp_path: Path) -> None:
        """Test that loading missing checkpoint returns None.

        Points: 0 (part of main test)
        """
        from modules.L1.ingestion.lab.ingester import Checkpoint

        result = Checkpoint.load(tmp_path / "nonexistent.json")
        assert result is None, "Missing checkpoint should return None"


class TestFileIngester:
    """Test Task 2: Basic file ingestion."""

    def test_file_ingester_basic(
        self, sample_jsonl: Path, checkpoint_dir: Path, tmp_path: Path
    ) -> None:
        """Test that file ingester processes all records.

        Points: 20
        """
        from modules.L1.ingestion.lab.ingester import FileIngester

        output_dir = tmp_path / "output"
        ingester = FileIngester(
            source_id="test_tickets",
            input_path=sample_jsonl,
            checkpoint_dir=checkpoint_dir,
            output_dir=output_dir,
        )

        result = ingester.ingest()

        # Check all records ingested
        assert result.records_ingested == 100, (
            f"Expected 100 records, got {result.records_ingested}"
        )

        # Check checkpoint updated
        assert result.checkpoint.last_position == 100
        assert result.checkpoint.records_processed == 100

        # Check output exists
        assert result.output_path is not None
        assert result.output_path.exists()


class TestResumeAfterCrash:
    """Test Task 3: Resume after simulated crash."""

    def test_resume_after_crash(
        self, sample_jsonl: Path, checkpoint_dir: Path, tmp_path: Path
    ) -> None:
        """Test that ingester resumes from checkpoint after crash.

        Points: 25
        """
        from modules.L1.ingestion.lab.ingester import Checkpoint, FileIngester

        output_dir = tmp_path / "output"
        ingester = FileIngester(
            source_id="test_tickets",
            input_path=sample_jsonl,
            checkpoint_dir=checkpoint_dir,
            output_dir=output_dir,
        )

        # Simulate partial ingestion by creating checkpoint at position 30
        partial_checkpoint = Checkpoint(
            source_id="test_tickets",
            last_position=30,
            records_processed=30,
        )
        ingester.save_checkpoint(partial_checkpoint)

        # Resume ingestion
        result = ingester.ingest()

        # Should have ingested remaining 70 records
        assert result.records_ingested == 70, (
            f"Expected 70 records after resume, got {result.records_ingested}"
        )

        # Total processed should be 100
        assert result.checkpoint.records_processed == 100
        assert result.checkpoint.last_position == 100


class TestIdempotency:
    """Test Task 4: Idempotent rerun."""

    def test_idempotent_rerun(
        self, sample_jsonl: Path, checkpoint_dir: Path, tmp_path: Path
    ) -> None:
        """Test that re-running on same file produces no duplicates.

        Points: 15
        """
        from modules.L1.ingestion.lab.ingester import FileIngester

        output_dir = tmp_path / "output"
        ingester = FileIngester(
            source_id="test_tickets",
            input_path=sample_jsonl,
            checkpoint_dir=checkpoint_dir,
            output_dir=output_dir,
        )

        # First run
        result1 = ingester.ingest()
        assert result1.records_ingested == 100

        # Second run - should return 0 new records
        result2 = ingester.ingest()
        assert result2.records_ingested == 0, (
            f"Expected 0 records on rerun, got {result2.records_ingested}"
        )

        # Total processed should still be 100
        assert result2.checkpoint.records_processed == 100


class TestRetryWithBackoff:
    """Test Task 5: Retry decorator."""

    def test_retry_with_backoff(self) -> None:
        """Test that retry decorator retries with exponential backoff.

        Points: 15
        """
        from modules.L1.ingestion.lab.ingester import retry_with_backoff

        attempt_count = 0
        delays = []

        @retry_with_backoff(max_attempts=3, base_delay=0.1, exponential_base=2.0, jitter=False)
        def flaky_function():
            nonlocal attempt_count
            attempt_count += 1
            if attempt_count < 3:
                raise ValueError("Temporary failure")
            return "success"

        # Track time between attempts
        with patch("time.sleep") as mock_sleep:
            result = flaky_function()

        assert result == "success", "Function should eventually succeed"
        assert attempt_count == 3, f"Expected 3 attempts, got {attempt_count}"

        # Check that sleep was called with increasing delays
        assert mock_sleep.call_count == 2, "Should sleep twice (between 3 attempts)"
        # First retry: 0.1 * 2^0 = 0.1
        # Second retry: 0.1 * 2^1 = 0.2
        delays = [call.args[0] for call in mock_sleep.call_args_list]
        assert delays[0] == pytest.approx(0.1, abs=0.01), f"First delay should be ~0.1, got {delays[0]}"
        assert delays[1] == pytest.approx(0.2, abs=0.01), f"Second delay should be ~0.2, got {delays[1]}"

    def test_retry_raises_after_max_attempts(self) -> None:
        """Test that retry raises after max attempts.

        Points: 0 (part of main test)
        """
        from modules.L1.ingestion.lab.ingester import retry_with_backoff

        attempt_count = 0

        @retry_with_backoff(max_attempts=3, base_delay=0.01, jitter=False)
        def always_fails():
            nonlocal attempt_count
            attempt_count += 1
            raise ValueError("Always fails")

        with pytest.raises(ValueError, match="Always fails"):
            always_fails()

        assert attempt_count == 3, "Should have tried 3 times"


class TestFileChangeDetection:
    """Test Task 6: Detect file changes."""

    def test_detect_file_change(
        self, sample_jsonl: Path, checkpoint_dir: Path, tmp_path: Path
    ) -> None:
        """Test that file changes are detected.

        Points: 15
        """
        from modules.L1.ingestion.lab.ingester import FileIngester

        output_dir = tmp_path / "output"
        ingester = FileIngester(
            source_id="test_tickets",
            input_path=sample_jsonl,
            checkpoint_dir=checkpoint_dir,
            output_dir=output_dir,
        )

        # Initial state - file is "changed" (no checkpoint)
        assert ingester.is_file_changed(), "Should detect file as changed on first run"

        # Run ingestion to create checkpoint with hash
        ingester.ingest()

        # Now file should not be changed
        assert not ingester.is_file_changed(), "File should not be changed after ingestion"

        # Modify the file
        with open(sample_jsonl, "a") as f:
            f.write(json.dumps({"id": "new", "subject": "New ticket"}) + "\n")

        # Should detect change
        assert ingester.is_file_changed(), "Should detect file modification"
