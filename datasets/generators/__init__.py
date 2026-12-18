"""Data generators for the Northpeak Outfitters fictional company.

All generators use seeded randomness for reproducibility.
Run `make generate` to generate data, `make generate-check` to verify determinism.
"""

from .config import GeneratorConfig, Scale
from .entities import (
    ArticleGenerator,
    CustomerGenerator,
    DriveFileGenerator,
    MetricGenerator,
    OrderGenerator,
    ProductGenerator,
    StoreGenerator,
    SupportTicketGenerator,
    WikiPageGenerator,
)

__all__ = [
    "GeneratorConfig",
    "Scale",
    "ProductGenerator",
    "CustomerGenerator",
    "StoreGenerator",
    "OrderGenerator",
    "SupportTicketGenerator",
    "ArticleGenerator",
    "WikiPageGenerator",
    "DriveFileGenerator",
    "MetricGenerator",
]
