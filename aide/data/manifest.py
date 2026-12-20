"""Dataset manifest and leakage-free splitting for ML datasets.

This module provides tools for documenting and managing ML datasets:
- DatasetManifest: Complete metadata for a versioned dataset
- DatasetCard: Human-readable documentation for a dataset
- LeakageFreeSplitter: Prevents data leakage in train/val/test splits

Introduced in Module 1.1 (Data Management for AI).
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import polars as pl


@dataclass
class SplitInfo:
    """Metadata for a single dataset split.

    Attributes:
        name: Split name (train, val, test).
        num_rows: Number of rows in this split.
        file_path: Path to the split file (relative to dataset root).
        content_hash: SHA-256 hash of the split data for verification.
        created_at: When this split was created.
    """

    name: str
    num_rows: int
    file_path: str
    content_hash: str
    created_at: datetime

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "name": self.name,
            "num_rows": self.num_rows,
            "file_path": self.file_path,
            "content_hash": self.content_hash,
            "created_at": self.created_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SplitInfo:
        """Create from dictionary."""
        return cls(
            name=data["name"],
            num_rows=data["num_rows"],
            file_path=data["file_path"],
            content_hash=data["content_hash"],
            created_at=datetime.fromisoformat(data["created_at"]),
        )


@dataclass
class DatasetCard:
    """Human-readable documentation for a dataset.

    Dataset cards provide context for ML practitioners:
    - What is this data and where did it come from?
    - What are known limitations or biases?
    - What is the intended use case?

    Following the model card pattern from Mitchell et al. (2019).

    Attributes:
        title: Dataset title.
        description: Detailed description of the dataset.
        source: Where the data came from (system, API, etc.).
        collection_method: How the data was collected.
        date_range: Time period covered by the data.
        known_limitations: Known issues, biases, or gaps.
        intended_use: What the dataset should be used for.
        not_suitable_for: Use cases the dataset is not appropriate for.
        contact: Who to contact about this dataset.
        license: Data license or usage terms.
        additional_info: Any other relevant information.
    """

    title: str
    description: str
    source: str
    collection_method: str = ""
    date_range: str = ""
    known_limitations: list[str] = field(default_factory=list)
    intended_use: str = ""
    not_suitable_for: str = ""
    contact: str = ""
    license: str = ""
    additional_info: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "title": self.title,
            "description": self.description,
            "source": self.source,
            "collection_method": self.collection_method,
            "date_range": self.date_range,
            "known_limitations": self.known_limitations,
            "intended_use": self.intended_use,
            "not_suitable_for": self.not_suitable_for,
            "contact": self.contact,
            "license": self.license,
            "additional_info": self.additional_info,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DatasetCard:
        """Create from dictionary."""
        return cls(
            title=data["title"],
            description=data["description"],
            source=data["source"],
            collection_method=data.get("collection_method", ""),
            date_range=data.get("date_range", ""),
            known_limitations=data.get("known_limitations", []),
            intended_use=data.get("intended_use", ""),
            not_suitable_for=data.get("not_suitable_for", ""),
            contact=data.get("contact", ""),
            license=data.get("license", ""),
            additional_info=data.get("additional_info", {}),
        )

    def to_markdown(self) -> str:
        """Render the dataset card as Markdown."""
        lines = [
            f"# {self.title}",
            "",
            self.description,
            "",
            "## Source",
            self.source,
            "",
        ]

        if self.collection_method:
            lines.extend(["## Collection Method", self.collection_method, ""])

        if self.date_range:
            lines.extend(["## Date Range", self.date_range, ""])

        if self.known_limitations:
            lines.append("## Known Limitations")
            for limitation in self.known_limitations:
                lines.append(f"- {limitation}")
            lines.append("")

        if self.intended_use:
            lines.extend(["## Intended Use", self.intended_use, ""])

        if self.not_suitable_for:
            lines.extend(["## Not Suitable For", self.not_suitable_for, ""])

        if self.contact:
            lines.extend(["## Contact", self.contact, ""])

        if self.license:
            lines.extend(["## License", self.license, ""])

        return "\n".join(lines)


@dataclass
class DatasetManifest:
    """Complete metadata for a versioned ML dataset.

    The manifest is the single source of truth for a dataset:
    - Version and provenance tracking
    - Schema definition
    - Split information with hashes
    - Human-readable documentation (card)

    Attributes:
        name: Dataset identifier.
        version: Semantic version string.
        created_at: When this version was created.
        source_hash: Hash of the source data used to create this dataset.
        schema: Column names and types.
        splits: Information about train/val/test splits.
        card: Human-readable dataset documentation.
        authoritative_source: The system of record for this data (F3: Semantic Clarity).
        lineage: Optional lineage information (parent datasets, transformations).
    """

    name: str
    version: str
    created_at: datetime
    source_hash: str
    schema: dict[str, str]
    splits: dict[str, SplitInfo]
    card: DatasetCard
    authoritative_source: str = ""
    lineage: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert manifest to dictionary for JSON serialization."""
        return {
            "name": self.name,
            "version": self.version,
            "created_at": self.created_at.isoformat(),
            "source_hash": self.source_hash,
            "schema": self.schema,
            "splits": {name: split.to_dict() for name, split in self.splits.items()},
            "card": self.card.to_dict(),
            "authoritative_source": self.authoritative_source,
            "lineage": self.lineage,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DatasetManifest:
        """Create manifest from dictionary."""
        return cls(
            name=data["name"],
            version=data["version"],
            created_at=datetime.fromisoformat(data["created_at"]),
            source_hash=data["source_hash"],
            schema=data["schema"],
            splits={
                name: SplitInfo.from_dict(split) for name, split in data["splits"].items()
            },
            card=DatasetCard.from_dict(data["card"]),
            authoritative_source=data.get("authoritative_source", ""),
            lineage=data.get("lineage", {}),
        )

    def save(self, path: Path) -> None:
        """Save manifest to a JSON file.

        Args:
            path: Path to save the manifest.
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, path: Path) -> DatasetManifest:
        """Load manifest from a JSON file.

        Args:
            path: Path to the manifest file.

        Returns:
            DatasetManifest instance.
        """
        with open(path) as f:
            return cls.from_dict(json.load(f))

    def total_rows(self) -> int:
        """Get total number of rows across all splits."""
        return sum(split.num_rows for split in self.splits.values())

    def validate_schema(self, df: pl.DataFrame) -> list[str]:
        """Validate that a DataFrame matches the manifest schema.

        Args:
            df: DataFrame to validate.

        Returns:
            List of validation errors (empty if valid).
        """
        errors = []
        df_schema = {col: str(dtype) for col, dtype in df.schema.items()}

        # Check for missing columns
        missing = set(self.schema.keys()) - set(df_schema.keys())
        if missing:
            errors.append(f"Missing columns: {missing}")

        # Check for extra columns
        extra = set(df_schema.keys()) - set(self.schema.keys())
        if extra:
            errors.append(f"Unexpected columns: {extra}")

        # Check type mismatches (for columns that exist in both)
        for col in set(self.schema.keys()) & set(df_schema.keys()):
            if self.schema[col] != df_schema[col]:
                errors.append(
                    f"Type mismatch for '{col}': expected {self.schema[col]}, got {df_schema[col]}"
                )

        return errors


class LeakageFreeSplitter:
    """Split datasets without data leakage.

    Data leakage occurs when information from the validation or test set
    "leaks" into the training set. Common sources:

    1. **Group leakage**: Same entity (customer, ticket) in multiple splits.
       A model might memorize customer-specific patterns rather than learn
       generalizable features.

    2. **Temporal leakage**: Training on future data to predict the past.
       This is cheating - in production you can't see the future!

    This splitter prevents both by:
    - Keeping all rows with the same group_col value in the same split
    - Splitting by time: train < val < test chronologically

    Example:
        >>> splitter = LeakageFreeSplitter()
        >>> splits = splitter.split(
        ...     df,
        ...     group_col="customer_id",
        ...     time_col="created_at",
        ...     ratios=(0.7, 0.15, 0.15),
        ... )
        >>> # All tickets from each customer are in exactly one split
        >>> # Train contains oldest, test contains newest
    """

    def split(
        self,
        df: pl.DataFrame,
        group_col: str,
        time_col: str,
        ratios: tuple[float, float, float] = (0.7, 0.15, 0.15),
    ) -> dict[str, pl.DataFrame]:
        """Split a DataFrame without leakage.

        Args:
            df: DataFrame to split.
            group_col: Column to group by (entities that must stay together).
            time_col: Column with timestamps for temporal ordering.
            ratios: Tuple of (train, val, test) ratios, must sum to 1.0.

        Returns:
            Dictionary with 'train', 'val', 'test' DataFrames.

        Raises:
            ValueError: If ratios don't sum to 1.0 or columns are missing.
        """
        # Validate ratios
        if abs(sum(ratios) - 1.0) > 0.001:
            raise ValueError(f"Ratios must sum to 1.0, got {sum(ratios)}")

        # Validate columns exist
        if group_col not in df.columns:
            raise ValueError(f"Group column '{group_col}' not found in DataFrame")
        if time_col not in df.columns:
            raise ValueError(f"Time column '{time_col}' not found in DataFrame")

        # Step 1: Get the earliest timestamp for each group
        # This determines the temporal order of groups
        group_times = (
            df.group_by(group_col)
            .agg(pl.col(time_col).min().alias("first_time"))
            .sort("first_time")
        )

        # Step 2: Assign groups to splits based on temporal order
        # Earlier groups go to train, later ones to val/test
        n_groups = len(group_times)
        train_cutoff = int(n_groups * ratios[0])
        val_cutoff = int(n_groups * (ratios[0] + ratios[1]))

        # Add split assignment
        group_times = group_times.with_row_index("idx").with_columns(
            pl.when(pl.col("idx") < train_cutoff)
            .then(pl.lit("train"))
            .when(pl.col("idx") < val_cutoff)
            .then(pl.lit("val"))
            .otherwise(pl.lit("test"))
            .alias("split")
        )

        # Step 3: Join split assignments back to original data
        split_assignments = group_times.select([group_col, "split"])
        df_with_splits = df.join(split_assignments, on=group_col)

        # Step 4: Create the split DataFrames
        return {
            "train": df_with_splits.filter(pl.col("split") == "train").drop("split"),
            "val": df_with_splits.filter(pl.col("split") == "val").drop("split"),
            "test": df_with_splits.filter(pl.col("split") == "test").drop("split"),
        }

    def validate_no_leakage(
        self,
        splits: dict[str, pl.DataFrame],
        group_col: str,
    ) -> dict[str, Any]:
        """Validate that there's no group leakage between splits.

        Args:
            splits: Dictionary with split DataFrames.
            group_col: Column to check for leakage.

        Returns:
            Dictionary with validation results:
            - 'valid': True if no leakage detected
            - 'leaked_groups': Set of groups appearing in multiple splits
            - 'split_overlaps': Which splits share groups
        """
        # Get unique groups per split
        groups_per_split = {}
        for name, df in splits.items():
            groups_per_split[name] = set(df[group_col].unique().to_list())

        # Check for overlaps
        leaked_groups: set[Any] = set()
        split_overlaps: list[tuple[str, str, int]] = []

        split_names = list(groups_per_split.keys())
        for i, name1 in enumerate(split_names):
            for name2 in split_names[i + 1 :]:
                overlap = groups_per_split[name1] & groups_per_split[name2]
                if overlap:
                    leaked_groups.update(overlap)
                    split_overlaps.append((name1, name2, len(overlap)))

        return {
            "valid": len(leaked_groups) == 0,
            "leaked_groups": leaked_groups,
            "split_overlaps": split_overlaps,
        }

    def validate_temporal_order(
        self,
        splits: dict[str, pl.DataFrame],
        time_col: str,
    ) -> dict[str, Any]:
        """Validate temporal ordering of splits.

        Checks that train < val < test chronologically (using max timestamps).

        Args:
            splits: Dictionary with split DataFrames.
            time_col: Column with timestamps.

        Returns:
            Dictionary with validation results:
            - 'valid': True if temporal order is correct
            - 'max_times': Max timestamp per split
            - 'violations': List of temporal order violations
        """
        max_times = {}
        for name, df in splits.items():
            if len(df) > 0:
                max_times[name] = df[time_col].max()
            else:
                max_times[name] = None

        violations = []

        # Check train <= val
        train_time = max_times.get("train")
        val_time = max_times.get("val")
        if train_time is not None and val_time is not None:
            val_min = splits["val"][time_col].min()
            if train_time > val_min:  # type: ignore[operator]
                violations.append(f"Train max ({train_time}) > Val min ({val_min})")

        # Check val <= test
        test_time = max_times.get("test")
        if val_time is not None and test_time is not None:
            val_max = max_times["val"]
            test_min = splits["test"][time_col].min()
            if val_max > test_min:  # type: ignore[operator]
                violations.append(f"Val max ({val_max}) > Test min ({test_min})")

        return {
            "valid": len(violations) == 0,
            "max_times": max_times,
            "violations": violations,
        }


def compute_content_hash(df: pl.DataFrame) -> str:
    """Compute a deterministic hash of DataFrame contents.

    This creates a reproducible hash that can be used to verify
    data integrity. The hash is computed from the Arrow bytes
    representation of the DataFrame.

    Args:
        df: DataFrame to hash.

    Returns:
        SHA-256 hex digest of the DataFrame contents.
    """
    # Sort by all columns for deterministic ordering
    df_sorted = df.sort(df.columns)

    # Convert to Arrow bytes for hashing
    arrow_bytes = df_sorted.to_arrow().to_batches()[0].serialize().to_pybytes() if len(df) > 0 else b""

    return hashlib.sha256(arrow_bytes).hexdigest()


def create_manifest(
    name: str,
    version: str,
    df: pl.DataFrame,
    splits: dict[str, pl.DataFrame],
    card: DatasetCard,
    output_dir: Path,
    authoritative_source: str = "",
) -> DatasetManifest:
    """Create a complete dataset manifest and save splits.

    This is a convenience function that:
    1. Computes hashes for all splits
    2. Saves splits to Parquet files
    3. Creates and saves the manifest

    Args:
        name: Dataset identifier.
        version: Semantic version string.
        df: Original DataFrame (for source hash).
        splits: Dictionary of split DataFrames.
        card: Dataset documentation.
        output_dir: Directory to save splits and manifest.
        authoritative_source: System of record for this data.

    Returns:
        The created DatasetManifest.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    now = datetime.now()

    # Compute source hash
    source_hash = compute_content_hash(df)

    # Get schema from original DataFrame
    schema = {col: str(dtype) for col, dtype in df.schema.items()}

    # Save splits and create SplitInfo
    split_infos = {}
    for split_name, split_df in splits.items():
        file_path = f"{split_name}.parquet"
        full_path = output_dir / file_path

        # Save to Parquet
        split_df.write_parquet(full_path)

        # Create SplitInfo
        split_infos[split_name] = SplitInfo(
            name=split_name,
            num_rows=len(split_df),
            file_path=file_path,
            content_hash=compute_content_hash(split_df),
            created_at=now,
        )

    # Create manifest
    manifest = DatasetManifest(
        name=name,
        version=version,
        created_at=now,
        source_hash=source_hash,
        schema=schema,
        splits=split_infos,
        card=card,
        authoritative_source=authoritative_source,
    )

    # Save manifest
    manifest.save(output_dir / "manifest.json")

    # Save dataset card as Markdown
    card_path = output_dir / "DATASET_CARD.md"
    with open(card_path, "w") as f:
        f.write(card.to_markdown())

    return manifest
