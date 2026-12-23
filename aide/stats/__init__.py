"""Statistical utilities for data engineering.

This package provides utilities for statistical analysis relevant to
data quality, drift detection, and change analysis.

Introduced in Module 0.4 (Statistics).
Extended in Module 3.3 (Drift Detection).
"""

from .comparison import (
    compare_distributions,
    compute_effect_size,
    is_change_significant,
    sample_size_for_effect,
)
from .descriptive import (
    coefficient_of_variation,
    describe_column,
    iqr,
    percentile,
)

__all__ = [
    "describe_column",
    "percentile",
    "iqr",
    "coefficient_of_variation",
    "compare_distributions",
    "is_change_significant",
    "compute_effect_size",
    "sample_size_for_effect",
]
