"""Base classes for Northpeak data generators."""

import hashlib
import json
import random
from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
from faker import Faker

from .config import GeneratorConfig


@dataclass
class GeneratorResult:
    """Result of a generation run."""

    entity: str
    record_count: int
    output_path: Path
    checksum: str
    generation_time: float


class BaseGenerator(ABC):
    """Base class for all entity generators.

    Provides deterministic random number generation and common utilities.
    Subclasses implement generate() to produce specific entity data.
    """

    def __init__(self, config: GeneratorConfig) -> None:
        self.config = config
        self._init_random(config.seed)

    def _init_random(self, seed: int) -> None:
        """Initialize all random sources with the seed for reproducibility."""
        self.random = random.Random(seed)
        self.rng = np.random.default_rng(seed)
        self.faker = Faker()
        Faker.seed(seed)

    @property
    @abstractmethod
    def entity_name(self) -> str:
        """Name of the entity being generated."""
        ...

    @abstractmethod
    def generate(self) -> Iterator[dict[str, Any]]:
        """Generate records for this entity.

        Yields:
            Dict records to be written to output.
        """
        ...

    def should_inject_defect(self) -> bool:
        """Check if a defect should be injected based on config rate."""
        if not self.config.inject_defects:
            return False
        return self.random.random() < self.config.defect_rate

    def random_date(self, start: date, end: date) -> date:
        """Generate a random date between start and end."""
        delta = (end - start).days
        random_days = self.random.randint(0, delta)
        return start + timedelta(days=random_days)

    def random_datetime(self, start: datetime, end: datetime) -> datetime:
        """Generate a random datetime between start and end."""
        delta = (end - start).total_seconds()
        random_seconds = self.random.random() * delta
        return start + timedelta(seconds=random_seconds)

    def random_choice(self, items: list[Any]) -> Any:
        """Choose a random item from a list."""
        return self.random.choice(items)

    def random_sample(self, items: list[Any], k: int) -> list[Any]:
        """Sample k items from a list without replacement."""
        return self.random.sample(items, min(k, len(items)))

    def random_int(self, low: int, high: int) -> int:
        """Generate a random integer between low and high (inclusive)."""
        return self.random.randint(low, high)

    def random_float(self, low: float, high: float) -> float:
        """Generate a random float between low and high."""
        return self.random.uniform(low, high)

    def random_normal(self, mean: float, std: float) -> float:
        """Generate a random float from a normal distribution."""
        return float(self.rng.normal(mean, std))


def compute_checksum(file_path: Path) -> str:
    """Compute SHA-256 checksum of a file."""
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def compute_records_checksum(records: list[dict[str, Any]]) -> str:
    """Compute SHA-256 checksum of a list of records."""
    sha256 = hashlib.sha256()
    # Sort keys for deterministic ordering
    for record in records:
        sha256.update(json.dumps(record, sort_keys=True, default=str).encode())
    return sha256.hexdigest()
