"""Solution: Incremental file ingester for Northpeak ticket data."""

import hashlib
import json
import random
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import datetime
from functools import wraps
from pathlib import Path
from typing import Any, TypeVar

import polars as pl

T = TypeVar("T")


@dataclass
class Checkpoint:
    """Persistent state for resumable ingestion."""

    source_id: str
    last_position: int | str | None = None
    last_timestamp: datetime | None = None
    records_processed: int = 0
    last_updated: datetime = field(default_factory=datetime.now)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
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
    def from_dict(cls, data: dict[str, Any]) -> "Checkpoint":
        """Create from dictionary."""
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
        """Save checkpoint to JSON file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, path: Path) -> "Checkpoint | None":
        """Load checkpoint from JSON file."""
        if not path.exists():
            return None
        with open(path) as f:
            return cls.from_dict(json.load(f))


@dataclass
class IngestResult:
    """Result of an ingestion operation."""

    records_ingested: int
    checkpoint: Checkpoint
    ingested_at: datetime
    source_id: str
    output_path: Path | None = None
    errors: list[str] = field(default_factory=list)

    @property
    def success(self) -> bool:
        """Whether ingestion completed without errors."""
        return len(self.errors) == 0


class FileIngester:
    """Ingester for JSONL files with line-based checkpointing."""

    def __init__(
        self,
        source_id: str,
        input_path: Path,
        checkpoint_dir: Path,
        output_dir: Path | None = None,
    ):
        """Initialize the ingester."""
        self.source_id = source_id
        self.input_path = input_path
        self.checkpoint_dir = checkpoint_dir
        self.output_dir = output_dir
        self._checkpoint_path = checkpoint_dir / f"{source_id}_checkpoint.json"

    def load_checkpoint(self) -> Checkpoint | None:
        """Load the latest checkpoint for this source."""
        return Checkpoint.load(self._checkpoint_path)

    def save_checkpoint(self, checkpoint: Checkpoint) -> None:
        """Save a checkpoint."""
        checkpoint.save(self._checkpoint_path)

    def get_file_hash(self) -> str:
        """Compute SHA-256 hash of the input file."""
        hasher = hashlib.sha256()
        with open(self.input_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    def is_file_changed(self) -> bool:
        """Check if input file has changed since last ingestion."""
        checkpoint = self.load_checkpoint()
        if checkpoint is None:
            return True
        stored_hash = checkpoint.metadata.get("file_hash")
        if stored_hash is None:
            return True
        return stored_hash != self.get_file_hash()

    def _read_records(self, checkpoint: Checkpoint) -> Iterator[dict[str, Any]]:
        """Read records from JSONL file, starting from checkpoint."""
        start_line = int(checkpoint.last_position or 0)

        with open(self.input_path) as f:
            for line_num, line in enumerate(f):
                # Skip already processed lines
                if line_num < start_line:
                    continue

                line = line.strip()
                if not line:
                    continue

                try:
                    record = json.loads(line)
                    record["position"] = line_num + 1
                    record["_ingested_at"] = datetime.now().isoformat()
                    yield record
                except json.JSONDecodeError:
                    continue

    def ingest(self, checkpoint: Checkpoint | None = None) -> IngestResult:
        """Run ingestion, resuming from checkpoint if available."""
        # Load or create checkpoint
        if checkpoint is None:
            checkpoint = self.load_checkpoint()
        if checkpoint is None:
            checkpoint = Checkpoint(source_id=self.source_id)

        # Read records
        records = list(self._read_records(checkpoint))

        # Write output
        output_path = None
        if self.output_dir and records:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = self.output_dir / f"{self.source_id}_{timestamp}.parquet"
            df = pl.DataFrame(records)
            df.write_parquet(output_path)

        # Update checkpoint
        last_position = records[-1]["position"] if records else checkpoint.last_position
        new_checkpoint = Checkpoint(
            source_id=self.source_id,
            last_position=last_position,
            records_processed=checkpoint.records_processed + len(records),
            last_updated=datetime.now(),
            metadata={"file_hash": self.get_file_hash()},
        )

        # Save checkpoint AFTER output
        self.save_checkpoint(new_checkpoint)

        return IngestResult(
            records_ingested=len(records),
            checkpoint=new_checkpoint,
            ingested_at=datetime.now(),
            source_id=self.source_id,
            output_path=output_path,
        )

    def resume(self) -> IngestResult:
        """Resume from the last checkpoint."""
        checkpoint = self.load_checkpoint()
        if checkpoint is None:
            raise ValueError(f"No checkpoint found for source '{self.source_id}'")
        return self.ingest(checkpoint)


def retry_with_backoff(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    exponential_base: float = 2.0,
    jitter: bool = True,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Decorator for retrying functions with exponential backoff."""

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            last_exception: Exception | None = None

            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e

                    # Don't sleep after last attempt
                    if attempt < max_attempts - 1:
                        delay = base_delay * (exponential_base**attempt)
                        if jitter:
                            delay += random.uniform(0, delay * 0.25)
                        time.sleep(delay)

            # All attempts failed
            raise last_exception  # type: ignore[misc]

        return wrapper

    return decorator


def main():
    """Main entry point."""
    data_dir = Path(__file__).parent.parent.parent / "data"
    input_path = data_dir / "tickets_ingestion.jsonl"
    checkpoint_dir = data_dir / "checkpoints"
    output_dir = data_dir / "bronze" / "tickets"

    if not input_path.exists():
        print(f"Data not found at {input_path}")
        print("Run: python modules/L1/ingestion/lab/generate_data.py")
        return

    ingester = FileIngester(
        source_id="tickets",
        input_path=input_path,
        checkpoint_dir=checkpoint_dir,
        output_dir=output_dir,
    )

    # First run
    result = ingester.ingest()
    print(f"Ingested {result.records_ingested} records")
    print(f"Checkpoint: position={result.checkpoint.last_position}")

    # Second run - should return 0 new records
    result2 = ingester.ingest()
    print(f"Second run: {result2.records_ingested} records (should be 0)")


if __name__ == "__main__":
    main()
