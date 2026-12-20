"""Base classes for incremental data ingestion.

This module provides the core abstractions for building resumable,
idempotent data ingestion pipelines.
"""

from __future__ import annotations

import hashlib
import json
from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import polars as pl


@dataclass
class Checkpoint:
    """Persistent state for resumable ingestion.

    A checkpoint captures everything needed to resume an interrupted
    ingestion from where it left off:
    - Which records have been processed
    - Any pagination cursors or offsets
    - Timestamps for incremental loads

    Attributes:
        source_id: Identifier for the data source.
        last_position: Last successfully processed position (offset, cursor, etc.).
        last_timestamp: Timestamp of the last processed record (for time-based incremental).
        records_processed: Total number of records processed so far.
        last_updated: When this checkpoint was last updated.
        metadata: Additional source-specific state.
    """

    source_id: str
    last_position: int | str | None = None
    last_timestamp: datetime | None = None
    records_processed: int = 0
    last_updated: datetime = field(default_factory=datetime.now)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert checkpoint to dictionary for JSON serialization."""
        return {
            "source_id": self.source_id,
            "last_position": self.last_position,
            "last_timestamp": (
                self.last_timestamp.isoformat() if self.last_timestamp else None
            ),
            "records_processed": self.records_processed,
            "last_updated": self.last_updated.isoformat(),
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Checkpoint:
        """Create checkpoint from dictionary."""
        return cls(
            source_id=data["source_id"],
            last_position=data.get("last_position"),
            last_timestamp=(
                datetime.fromisoformat(data["last_timestamp"])
                if data.get("last_timestamp")
                else None
            ),
            records_processed=data.get("records_processed", 0),
            last_updated=datetime.fromisoformat(data["last_updated"]),
            metadata=data.get("metadata", {}),
        )

    def save(self, path: Path) -> None:
        """Save checkpoint to a JSON file.

        Args:
            path: Path to save the checkpoint.
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, path: Path) -> Checkpoint | None:
        """Load checkpoint from a JSON file.

        Args:
            path: Path to the checkpoint file.

        Returns:
            Checkpoint if file exists, None otherwise.
        """
        if not path.exists():
            return None
        with open(path) as f:
            return cls.from_dict(json.load(f))


@dataclass
class IngestResult:
    """Result of an ingestion operation.

    Attributes:
        records_ingested: Number of new records ingested in this run.
        checkpoint: Updated checkpoint after this run.
        ingested_at: When the ingestion completed.
        source_id: Identifier for the data source.
        output_path: Path to the output file (if applicable).
        errors: List of any errors encountered (non-fatal).
    """

    records_ingested: int
    checkpoint: Checkpoint
    ingested_at: datetime
    source_id: str
    output_path: Path | None = None
    errors: list[str] = field(default_factory=list)

    @property
    def success(self) -> bool:
        """Whether the ingestion completed without errors."""
        return len(self.errors) == 0

    def to_dict(self) -> dict[str, Any]:
        """Convert result to dictionary for logging/serialization."""
        return {
            "records_ingested": self.records_ingested,
            "checkpoint": self.checkpoint.to_dict(),
            "ingested_at": self.ingested_at.isoformat(),
            "source_id": self.source_id,
            "output_path": str(self.output_path) if self.output_path else None,
            "errors": self.errors,
            "success": self.success,
        }


class IncrementalIngester(ABC):
    """Abstract base class for incremental data ingesters.

    Subclasses implement the specific logic for reading from a data source
    while this class handles:
    - Checkpoint management
    - Resume logic after failures
    - Recording ingestion timestamps (F1: Freshness)

    Example:
        >>> class MyIngester(IncrementalIngester):
        ...     def _read_records(self, checkpoint):
        ...         # Read from offset
        ...         for record in my_source.read(offset=checkpoint.last_position):
        ...             yield record
        ...
        >>> ingester = MyIngester("my_source", checkpoint_dir)
        >>> result = ingester.ingest()  # First run
        >>> result = ingester.ingest()  # Incremental - continues from checkpoint
    """

    def __init__(
        self,
        source_id: str,
        checkpoint_dir: Path,
        output_dir: Path | None = None,
    ):
        """Initialize the ingester.

        Args:
            source_id: Unique identifier for this data source.
            checkpoint_dir: Directory to store checkpoint files.
            output_dir: Directory to write output files (optional).
        """
        self.source_id = source_id
        self.checkpoint_dir = checkpoint_dir
        self.output_dir = output_dir
        self._checkpoint_path = checkpoint_dir / f"{source_id}_checkpoint.json"

    def load_checkpoint(self) -> Checkpoint | None:
        """Load the latest checkpoint for this source.

        Returns:
            Checkpoint if one exists, None for first run.
        """
        return Checkpoint.load(self._checkpoint_path)

    def save_checkpoint(self, checkpoint: Checkpoint) -> None:
        """Save a checkpoint.

        Args:
            checkpoint: Checkpoint to save.
        """
        checkpoint.save(self._checkpoint_path)

    def ingest(self, checkpoint: Checkpoint | None = None) -> IngestResult:
        """Run an ingestion, resuming from checkpoint if available.

        This method:
        1. Loads or creates a checkpoint
        2. Reads records incrementally from the checkpoint position
        3. Writes output (if output_dir is set)
        4. Saves the updated checkpoint
        5. Returns the result

        Args:
            checkpoint: Optional checkpoint to resume from.
                       If None, loads from disk or creates new.

        Returns:
            IngestResult with counts and updated checkpoint.
        """
        # Load or create checkpoint
        if checkpoint is None:
            checkpoint = self.load_checkpoint()
        if checkpoint is None:
            checkpoint = Checkpoint(source_id=self.source_id)

        # Track ingestion
        records = []
        errors = []
        last_position = checkpoint.last_position
        last_timestamp = checkpoint.last_timestamp

        # Read records
        try:
            for record in self._read_records(checkpoint):
                records.append(record)

                # Update position tracking
                if "position" in record:
                    last_position = record["position"]
                if "timestamp" in record:
                    ts = record["timestamp"]
                    if isinstance(ts, str):
                        ts = datetime.fromisoformat(ts)
                    if last_timestamp is None or ts > last_timestamp:
                        last_timestamp = ts

        except Exception as e:
            errors.append(f"Read error: {e}")

        # Write output if configured
        output_path = None
        if self.output_dir and records:
            output_path = self._write_output(records, checkpoint)

        # Update checkpoint
        new_checkpoint = Checkpoint(
            source_id=self.source_id,
            last_position=last_position,
            last_timestamp=last_timestamp,
            records_processed=checkpoint.records_processed + len(records),
            last_updated=datetime.now(),
            metadata=checkpoint.metadata,
        )

        # Save checkpoint
        self.save_checkpoint(new_checkpoint)

        return IngestResult(
            records_ingested=len(records),
            checkpoint=new_checkpoint,
            ingested_at=datetime.now(),
            source_id=self.source_id,
            output_path=output_path,
            errors=errors,
        )

    def resume(self) -> IngestResult:
        """Resume ingestion from the last checkpoint.

        Convenience method that loads the checkpoint and runs ingest.

        Returns:
            IngestResult from the resumed ingestion.

        Raises:
            ValueError: If no checkpoint exists to resume from.
        """
        checkpoint = self.load_checkpoint()
        if checkpoint is None:
            raise ValueError(f"No checkpoint found for source '{self.source_id}'")
        return self.ingest(checkpoint)

    @abstractmethod
    def _read_records(self, checkpoint: Checkpoint) -> Iterator[dict[str, Any]]:
        """Read records from the source, starting from checkpoint.

        Subclasses must implement this method to read from their
        specific data source.

        Args:
            checkpoint: Current checkpoint with position/timestamp.

        Yields:
            Records as dictionaries. Include 'position' and/or 'timestamp'
            keys to enable checkpoint tracking.
        """
        ...

    def _write_output(
        self, records: list[dict[str, Any]], checkpoint: Checkpoint  # noqa: ARG002
    ) -> Path:
        """Write records to output file.

        Default implementation writes to Parquet. Override for different formats.

        Args:
            records: Records to write.
            checkpoint: Current checkpoint (for naming).

        Returns:
            Path to the output file.
        """
        if self.output_dir is None:
            raise ValueError("output_dir not configured")

        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Create incremental filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.source_id}_{timestamp}.parquet"
        output_path = self.output_dir / filename

        # Write as Parquet
        df = pl.DataFrame(records)
        df.write_parquet(output_path)

        return output_path


class FileIngester(IncrementalIngester):
    """Ingester for JSONL files with line-based checkpointing.

    Reads JSONL files line by line, tracking the line number for
    resumable ingestion. Useful for large files that can't fit in memory.

    Example:
        >>> ingester = FileIngester(
        ...     source_id="tickets",
        ...     input_path=Path("data/tickets.jsonl"),
        ...     checkpoint_dir=Path("checkpoints"),
        ... )
        >>> result = ingester.ingest()  # Processes all lines
        >>> # After crash, resume from last line:
        >>> result = ingester.resume()
    """

    def __init__(
        self,
        source_id: str,
        input_path: Path,
        checkpoint_dir: Path,
        output_dir: Path | None = None,
        batch_size: int = 1000,
    ):
        """Initialize file ingester.

        Args:
            source_id: Unique identifier for this source.
            input_path: Path to the JSONL file to read.
            checkpoint_dir: Directory for checkpoint files.
            output_dir: Directory for output files (optional).
            batch_size: Number of records to process before saving checkpoint.
        """
        super().__init__(source_id, checkpoint_dir, output_dir)
        self.input_path = input_path
        self.batch_size = batch_size

    def _read_records(self, checkpoint: Checkpoint) -> Iterator[dict[str, Any]]:
        """Read records from JSONL file, starting from checkpoint line.

        Args:
            checkpoint: Current checkpoint with line number position.

        Yields:
            Records with 'position' set to line number.
        """
        start_line = int(checkpoint.last_position or 0)

        with open(self.input_path) as f:
            for line_num, line in enumerate(f):
                # Skip already processed lines
                if line_num < start_line:
                    continue

                # Skip empty lines
                line = line.strip()
                if not line:
                    continue

                # Parse and yield
                try:
                    record = json.loads(line)
                    record["position"] = line_num + 1  # Next line to process
                    record["_ingested_at"] = datetime.now().isoformat()
                    yield record
                except json.JSONDecodeError:
                    # Log error but continue
                    continue

    def get_file_hash(self) -> str:
        """Compute hash of the input file for change detection.

        Returns:
            SHA-256 hash of the file contents.
        """
        hasher = hashlib.sha256()
        with open(self.input_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    def is_file_changed(self) -> bool:
        """Check if the input file has changed since last ingestion.

        Returns:
            True if file hash differs from checkpoint metadata.
        """
        checkpoint = self.load_checkpoint()
        if checkpoint is None:
            return True

        stored_hash = checkpoint.metadata.get("file_hash")
        if stored_hash is None:
            return True

        return stored_hash != self.get_file_hash()

    def ingest(self, checkpoint: Checkpoint | None = None) -> IngestResult:
        """Run ingestion with file hash tracking.

        Extends base ingest to track file hash in checkpoint metadata.
        """
        result = super().ingest(checkpoint)

        # Update file hash in checkpoint
        result.checkpoint.metadata["file_hash"] = self.get_file_hash()
        self.save_checkpoint(result.checkpoint)

        return result
