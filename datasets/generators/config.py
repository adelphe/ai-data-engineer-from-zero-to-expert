"""Configuration for Northpeak Outfitters data generators."""

import os
from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum
from pathlib import Path


class Scale(StrEnum):
    """Data generation scale."""

    SMALL = "small"  # Labs, seconds to generate
    MEDIUM = "medium"  # Gates, minutes to generate
    LARGE = "large"  # L4 only, ~5-10 GB


SCALE_MULTIPLIERS = {
    Scale.SMALL: 1,
    Scale.MEDIUM: 10,
    Scale.LARGE: 100,
}


@dataclass
class GeneratorConfig:
    """Configuration for data generation.

    All generators use this config to ensure consistency and reproducibility.
    The seed is used for all random operations (random, numpy, Faker).
    """

    scale: Scale = Scale.SMALL
    seed: int = 42
    start_date: date = field(default_factory=lambda: date(2023, 1, 1))
    months: int = 18
    inject_defects: bool = True
    defect_rate: float = 0.02  # 2% of records have defects
    output_dir: Path = field(default_factory=lambda: Path("datasets/generated"))

    @classmethod
    def from_env(cls) -> "GeneratorConfig":
        """Create config from environment variables."""
        return cls(
            scale=Scale(os.getenv("NORTHPEAK_SCALE", "small")),
            seed=int(os.getenv("NORTHPEAK_SEED", "42")),
            inject_defects=os.getenv("NORTHPEAK_INJECT_DEFECTS", "1") == "1",
        )

    @property
    def multiplier(self) -> int:
        """Get the scale multiplier for record counts."""
        return SCALE_MULTIPLIERS[self.scale]

    def get_count(self, base_count: int) -> int:
        """Scale a base count by the multiplier."""
        return base_count * self.multiplier


# Base counts for small scale (multiplied by scale factor)
BASE_COUNTS = {
    "products": 500,
    "stores": 40,
    "suppliers": 50,
    "customers": 2000,
    "orders": 10_000,
    "tickets": 1000,
    "articles": 100,
    "wiki_pages": 200,
    "drive_files": 100,
    "emails": 500,
    "events": 5000,
    "faqs": 50,  # FAQ entries for 0.5 lab
}


# Regions for the fictional company
REGIONS = ["EU", "UK", "US"]

# Product categories
CATEGORIES = [
    "Camping & Hiking",
    "Climbing",
    "Cycling",
    "Fishing",
    "Running",
    "Snow Sports",
    "Water Sports",
    "Fitness",
    "Outdoor Clothing",
    "Footwear",
]

# Support ticket labels
TICKET_LABELS = [
    "order_status",
    "shipping",
    "returns",
    "product_question",
    "technical_support",
    "billing",
    "account",
    "feedback",
    "complaint",
    "warranty",
]

# Customer tiers
CUSTOMER_TIERS = ["bronze", "silver", "gold", "platinum"]
