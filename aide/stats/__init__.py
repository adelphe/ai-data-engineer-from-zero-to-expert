"""Statistical utilities for data engineering.

This package provides utilities for statistical analysis relevant to
data quality, drift detection, and change analysis.

Introduced in Module 0.4 (Statistics).
Extended in Module 3.3 (Drift Detection).
"""

from .descriptive import (
    describe_column,
    percentile,
    iqr,
    coefficient_of_variation,
)
from .comparison import (
    compare_distributions,
    is_change_significant,
    compute_effect_size,
    sample_size_for_effect,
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
