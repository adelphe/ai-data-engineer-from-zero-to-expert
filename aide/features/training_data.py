"""Training data builders for LLM fine-tuning.

This module provides tools for creating and validating training datasets
for fine-tuning large language models:

- SFT (Supervised Fine-Tuning): Input-output pairs for instruction tuning
- DPO (Direct Preference Optimization): Preference pairs showing chosen
  vs rejected responses

Introduced in Module 2.1 (Features & Training Data).
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

import polars as pl


@dataclass
class SFTExample:
    """A single supervised fine-tuning example.

    SFT examples teach the model how to respond to prompts. Each example
    has a prompt (input) and completion (desired output).

    Attributes:
        prompt: The input text (instruction, question, or context).
        completion: The desired output text.
        system: Optional system prompt for chat-style fine-tuning.
        metadata: Optional metadata (source, timestamp, etc.).
    """

    prompt: str
    completion: str
    system: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self, format: Literal["basic", "chat"] = "basic") -> dict[str, Any]:
        """Convert to dictionary for JSON export.

        Args:
            format: Output format:
                - "basic": {"prompt": ..., "completion": ...}
                - "chat": OpenAI messages format

        Returns:
            Dictionary representation.
        """
        if format == "basic":
            result = {"prompt": self.prompt, "completion": self.completion}
            if self.metadata:
                result["metadata"] = self.metadata
            return result
        else:  # chat format
            messages = []
            if self.system:
                messages.append({"role": "system", "content": self.system})
            messages.append({"role": "user", "content": self.prompt})
            messages.append({"role": "assistant", "content": self.completion})
            result: dict[str, Any] = {"messages": messages}
            if self.metadata:
                result["metadata"] = self.metadata
            return result

    def validate(self) -> list[str]:
        """Validate the example.

        Returns:
            List of validation errors (empty if valid).
        """
        errors = []
        if not self.prompt or not self.prompt.strip():
            errors.append("Empty prompt")
        if not self.completion or not self.completion.strip():
            errors.append("Empty completion")
        if len(self.prompt) < 5:
            errors.append(f"Prompt too short ({len(self.prompt)} chars)")
        if len(self.completion) < 5:
            errors.append(f"Completion too short ({len(self.completion)} chars)")
        return errors


@dataclass
class DPOExample:
    """A single Direct Preference Optimization example.

    DPO examples teach the model which responses are preferred. Each
    example has a prompt, a chosen (better) response, and a rejected
    (worse) response.

    Attributes:
        prompt: The input prompt.
        chosen: The preferred response.
        rejected: The less preferred response.
        system: Optional system prompt.
        metadata: Optional metadata.
    """

    prompt: str
    chosen: str
    rejected: str
    system: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON export."""
        result = {
            "prompt": self.prompt,
            "chosen": self.chosen,
            "rejected": self.rejected,
        }
        if self.system:
            result["system"] = self.system
        if self.metadata:
            result["metadata"] = self.metadata
        return result

    def validate(self) -> list[str]:
        """Validate the example.

        Returns:
            List of validation errors (empty if valid).
        """
        errors = []
        if not self.prompt or not self.prompt.strip():
            errors.append("Empty prompt")
        if not self.chosen or not self.chosen.strip():
            errors.append("Empty chosen response")
        if not self.rejected or not self.rejected.strip():
            errors.append("Empty rejected response")
        if self.chosen == self.rejected:
            errors.append("Chosen and rejected responses are identical")
        return errors


@dataclass
class TrainingDataValidation:
    """Validation results for a training dataset.

    Attributes:
        valid: Whether the dataset passed all validations.
        total_examples: Total number of examples.
        valid_examples: Number of examples that passed validation.
        invalid_examples: Number of examples that failed validation.
        errors: List of (index, error_messages) for invalid examples.
        warnings: List of warnings (not fatal but worth noting).
        statistics: Dataset statistics (lengths, etc.).
    """

    valid: bool
    total_examples: int
    valid_examples: int
    invalid_examples: int
    errors: list[tuple[int, list[str]]]
    warnings: list[str]
    statistics: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for reporting."""
        return {
            "valid": self.valid,
            "total_examples": self.total_examples,
            "valid_examples": self.valid_examples,
            "invalid_examples": self.invalid_examples,
            "errors": [{"index": i, "messages": m} for i, m in self.errors],
            "warnings": self.warnings,
            "statistics": self.statistics,
        }


@dataclass
class TrainingDataConfig:
    """Configuration for training data creation.

    Attributes:
        format: Output format ("sft" or "dpo").
        output_format: JSON structure ("basic" or "chat").
        min_prompt_length: Minimum prompt character length.
        max_prompt_length: Maximum prompt character length.
        min_completion_length: Minimum completion character length.
        max_completion_length: Maximum completion character length.
        require_unique_prompts: Whether to deduplicate by prompt.
        system_prompt: Default system prompt to include.
    """

    format: Literal["sft", "dpo"] = "sft"
    output_format: Literal["basic", "chat"] = "basic"
    min_prompt_length: int = 5
    max_prompt_length: int = 10000
    min_completion_length: int = 5
    max_completion_length: int = 10000
    require_unique_prompts: bool = True
    system_prompt: str | None = None


@dataclass
class SFTExport:
    """Export metadata for an SFT dataset.

    Attributes:
        examples: List of SFT examples.
        config: Configuration used to create the dataset.
        validation: Validation results.
        created_at: When the dataset was created.
        content_hash: SHA-256 hash of the examples.
    """

    examples: list[SFTExample]
    config: TrainingDataConfig
    validation: TrainingDataValidation
    created_at: datetime
    content_hash: str

    def save(self, path: Path) -> None:
        """Save to JSONL file.

        Args:
            path: Output path (.jsonl).
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            for example in self.examples:
                json.dump(example.to_dict(self.config.output_format), f)
                f.write("\n")

        # Also save metadata
        meta_path = path.with_suffix(".meta.json")
        with open(meta_path, "w") as f:
            json.dump(
                {
                    "format": "sft",
                    "output_format": self.config.output_format,
                    "n_examples": len(self.examples),
                    "created_at": self.created_at.isoformat(),
                    "content_hash": self.content_hash,
                    "validation": self.validation.to_dict(),
                },
                f,
                indent=2,
            )


@dataclass
class DPOExport:
    """Export metadata for a DPO dataset.

    Attributes:
        examples: List of DPO examples.
        config: Configuration used to create the dataset.
        validation: Validation results.
        created_at: datetime
        content_hash: SHA-256 hash of the examples.
    """

    examples: list[DPOExample]
    config: TrainingDataConfig
    validation: TrainingDataValidation
    created_at: datetime
    content_hash: str

    def save(self, path: Path) -> None:
        """Save to JSONL file.

        Args:
            path: Output path (.jsonl).
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            for example in self.examples:
                json.dump(example.to_dict(), f)
                f.write("\n")

        # Also save metadata
        meta_path = path.with_suffix(".meta.json")
        with open(meta_path, "w") as f:
            json.dump(
                {
                    "format": "dpo",
                    "n_examples": len(self.examples),
                    "created_at": self.created_at.isoformat(),
                    "content_hash": self.content_hash,
                    "validation": self.validation.to_dict(),
                },
                f,
                indent=2,
            )


class TrainingDataBuilder:
    """Builder for creating validated training datasets.

    This builder helps create SFT and DPO datasets with:
    - Validation of all examples
    - Deduplication
    - Length filtering
    - Statistics computation
    - Export to JSONL format

    Example:
        >>> builder = TrainingDataBuilder(TrainingDataConfig(
        ...     format="sft",
        ...     output_format="chat",
        ...     system_prompt="You are a helpful support agent.",
        ... ))
        >>> for ticket in tickets:
        ...     builder.add_sft(
        ...         prompt=ticket["subject"],
        ...         completion=ticket["resolution"],
        ...         metadata={"ticket_id": ticket["id"]},
        ...     )
        >>> export = builder.build()
        >>> export.save(Path("training_data.jsonl"))
    """

    def __init__(self, config: TrainingDataConfig) -> None:
        """Initialize the builder.

        Args:
            config: Configuration for the training data.
        """
        self.config = config
        self._sft_examples: list[SFTExample] = []
        self._dpo_examples: list[DPOExample] = []
        self._seen_prompts: set[str] = set()

    def add_sft(
        self,
        prompt: str,
        completion: str,
        system: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> bool:
        """Add an SFT example.

        Args:
            prompt: The input prompt.
            completion: The desired output.
            system: Optional system prompt (overrides config default).
            metadata: Optional metadata.

        Returns:
            True if added, False if skipped (duplicate or invalid).
        """
        if self.config.format != "sft":
            raise ValueError("Builder configured for DPO, not SFT")

        # Use config system prompt if not specified
        actual_system = system if system is not None else self.config.system_prompt

        # Check for duplicates
        prompt_hash = hashlib.md5(prompt.encode()).hexdigest()
        if self.config.require_unique_prompts and prompt_hash in self._seen_prompts:
            return False
        self._seen_prompts.add(prompt_hash)

        example = SFTExample(
            prompt=prompt,
            completion=completion,
            system=actual_system,
            metadata=metadata or {},
        )
        self._sft_examples.append(example)
        return True

    def add_dpo(
        self,
        prompt: str,
        chosen: str,
        rejected: str,
        system: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> bool:
        """Add a DPO example.

        Args:
            prompt: The input prompt.
            chosen: The preferred response.
            rejected: The less preferred response.
            system: Optional system prompt.
            metadata: Optional metadata.

        Returns:
            True if added, False if skipped.
        """
        if self.config.format != "dpo":
            raise ValueError("Builder configured for SFT, not DPO")

        # Check for duplicates
        prompt_hash = hashlib.md5(prompt.encode()).hexdigest()
        if self.config.require_unique_prompts and prompt_hash in self._seen_prompts:
            return False
        self._seen_prompts.add(prompt_hash)

        example = DPOExample(
            prompt=prompt,
            chosen=chosen,
            rejected=rejected,
            system=system if system is not None else self.config.system_prompt,
            metadata=metadata or {},
        )
        self._dpo_examples.append(example)
        return True

    def add_sft_from_df(
        self,
        df: pl.DataFrame,
        prompt_col: str,
        completion_col: str,
        system_col: str | None = None,
        metadata_cols: list[str] | None = None,
    ) -> int:
        """Add SFT examples from a DataFrame.

        Args:
            df: DataFrame with training data.
            prompt_col: Column with prompts.
            completion_col: Column with completions.
            system_col: Optional column with system prompts.
            metadata_cols: Optional columns to include as metadata.

        Returns:
            Number of examples added.
        """
        added = 0
        for row in df.iter_rows(named=True):
            metadata = {}
            if metadata_cols:
                for col in metadata_cols:
                    if col in row:
                        metadata[col] = row[col]

            system = row.get(system_col) if system_col else None
            if self.add_sft(
                prompt=row[prompt_col],
                completion=row[completion_col],
                system=system,
                metadata=metadata,
            ):
                added += 1
        return added

    def add_dpo_from_df(
        self,
        df: pl.DataFrame,
        prompt_col: str,
        chosen_col: str,
        rejected_col: str,
        system_col: str | None = None,
        metadata_cols: list[str] | None = None,
    ) -> int:
        """Add DPO examples from a DataFrame.

        Args:
            df: DataFrame with preference data.
            prompt_col: Column with prompts.
            chosen_col: Column with chosen responses.
            rejected_col: Column with rejected responses.
            system_col: Optional column with system prompts.
            metadata_cols: Optional columns to include as metadata.

        Returns:
            Number of examples added.
        """
        added = 0
        for row in df.iter_rows(named=True):
            metadata = {}
            if metadata_cols:
                for col in metadata_cols:
                    if col in row:
                        metadata[col] = row[col]

            system = row.get(system_col) if system_col else None
            if self.add_dpo(
                prompt=row[prompt_col],
                chosen=row[chosen_col],
                rejected=row[rejected_col],
                system=system,
                metadata=metadata,
            ):
                added += 1
        return added

    def _validate_sft(self) -> TrainingDataValidation:
        """Validate all SFT examples."""
        errors = []
        warnings = []
        valid_count = 0

        prompt_lengths = []
        completion_lengths = []

        for i, example in enumerate(self._sft_examples):
            example_errors = example.validate()

            # Length checks
            if len(example.prompt) < self.config.min_prompt_length:
                example_errors.append(
                    f"Prompt too short ({len(example.prompt)} < {self.config.min_prompt_length})"
                )
            if len(example.prompt) > self.config.max_prompt_length:
                example_errors.append(
                    f"Prompt too long ({len(example.prompt)} > {self.config.max_prompt_length})"
                )
            if len(example.completion) < self.config.min_completion_length:
                example_errors.append(
                    f"Completion too short ({len(example.completion)} < {self.config.min_completion_length})"
                )
            if len(example.completion) > self.config.max_completion_length:
                example_errors.append(
                    f"Completion too long ({len(example.completion)} > {self.config.max_completion_length})"
                )

            if example_errors:
                errors.append((i, example_errors))
            else:
                valid_count += 1
                prompt_lengths.append(len(example.prompt))
                completion_lengths.append(len(example.completion))

        # Compute statistics
        statistics = {
            "prompt_length": {
                "min": min(prompt_lengths) if prompt_lengths else 0,
                "max": max(prompt_lengths) if prompt_lengths else 0,
                "mean": sum(prompt_lengths) / len(prompt_lengths) if prompt_lengths else 0,
            },
            "completion_length": {
                "min": min(completion_lengths) if completion_lengths else 0,
                "max": max(completion_lengths) if completion_lengths else 0,
                "mean": sum(completion_lengths) / len(completion_lengths) if completion_lengths else 0,
            },
        }

        return TrainingDataValidation(
            valid=len(errors) == 0,
            total_examples=len(self._sft_examples),
            valid_examples=valid_count,
            invalid_examples=len(errors),
            errors=errors,
            warnings=warnings,
            statistics=statistics,
        )

    def _validate_dpo(self) -> TrainingDataValidation:
        """Validate all DPO examples."""
        errors = []
        warnings = []
        valid_count = 0

        prompt_lengths = []
        chosen_lengths = []
        rejected_lengths = []

        for i, example in enumerate(self._dpo_examples):
            example_errors = example.validate()

            if example_errors:
                errors.append((i, example_errors))
            else:
                valid_count += 1
                prompt_lengths.append(len(example.prompt))
                chosen_lengths.append(len(example.chosen))
                rejected_lengths.append(len(example.rejected))

        # Compute statistics
        statistics = {
            "prompt_length": {
                "min": min(prompt_lengths) if prompt_lengths else 0,
                "max": max(prompt_lengths) if prompt_lengths else 0,
                "mean": sum(prompt_lengths) / len(prompt_lengths) if prompt_lengths else 0,
            },
            "chosen_length": {
                "min": min(chosen_lengths) if chosen_lengths else 0,
                "max": max(chosen_lengths) if chosen_lengths else 0,
                "mean": sum(chosen_lengths) / len(chosen_lengths) if chosen_lengths else 0,
            },
            "rejected_length": {
                "min": min(rejected_lengths) if rejected_lengths else 0,
                "max": max(rejected_lengths) if rejected_lengths else 0,
                "mean": sum(rejected_lengths) / len(rejected_lengths) if rejected_lengths else 0,
            },
        }

        return TrainingDataValidation(
            valid=len(errors) == 0,
            total_examples=len(self._dpo_examples),
            valid_examples=valid_count,
            invalid_examples=len(errors),
            errors=errors,
            warnings=warnings,
            statistics=statistics,
        )

    def _compute_hash(self, examples: list[SFTExample] | list[DPOExample]) -> str:
        """Compute content hash for examples."""

        def json_serializer(obj: Any) -> str:
            """Handle non-serializable objects."""
            if isinstance(obj, datetime):
                return obj.isoformat()
            raise TypeError(f"Object of type {type(obj)} is not JSON serializable")

        content = json.dumps(
            [e.to_dict() if isinstance(e, DPOExample) else e.to_dict("basic") for e in examples],
            sort_keys=True,
            default=json_serializer,
        )
        return hashlib.sha256(content.encode()).hexdigest()

    def build(self) -> SFTExport | DPOExport:
        """Build and validate the training dataset.

        Returns:
            SFTExport or DPOExport depending on configuration.

        Raises:
            ValueError: If no examples have been added.
        """
        if self.config.format == "sft":
            if not self._sft_examples:
                raise ValueError("No SFT examples added")

            validation = self._validate_sft()
            content_hash = self._compute_hash(self._sft_examples)

            return SFTExport(
                examples=self._sft_examples,
                config=self.config,
                validation=validation,
                created_at=datetime.now(),
                content_hash=content_hash,
            )
        else:  # dpo
            if not self._dpo_examples:
                raise ValueError("No DPO examples added")

            validation = self._validate_dpo()
            content_hash = self._compute_hash(self._dpo_examples)

            return DPOExport(
                examples=self._dpo_examples,
                config=self.config,
                validation=validation,
                created_at=datetime.now(),
                content_hash=content_hash,
            )
