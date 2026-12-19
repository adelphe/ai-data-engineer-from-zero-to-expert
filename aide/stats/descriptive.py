"""Descriptive statistics utilities.

These functions provide quick statistical summaries for data quality checks
and exploratory analysis.
"""

from dataclasses import dataclass
from typing import Any

import numpy as np
import polars as pl


@dataclass
class ColumnStats:
    """Summary statistics for a numeric column."""

    name: str
    count: int
    null_count: int
    mean: float
    std: float
    min: float
    max: float
    p25: float
    p50: float  # median
    p75: float
    p95: float
    p99: float
    iqr: float
    cv: float  # coefficient of variation


def describe_column(df: pl.DataFrame, column: str) -> ColumnStats:
    """Compute comprehensive statistics for a numeric column.

    Args:
        df: Polars DataFrame.
        column: Name of the numeric column to analyze.

    Returns:
        ColumnStats with all summary statistics.

    Example:
        >>> orders = pl.DataFrame({"total": [100, 200, 150, 300, 250]})
        >>> stats = describe_column(orders, "total")
        >>> stats.mean
        200.0
    """
    series = df[column]

    if not series.dtype.is_numeric():
        raise ValueError(f"Column '{column}' is not numeric (type: {series.dtype})")

    count = len(series)
    null_count = series.null_count()

    # Drop nulls for calculations
    values = series.drop_nulls()

    if len(values) == 0:
        return ColumnStats(
            name=column,
            count=count,
            null_count=null_count,
            mean=float("nan"),
            std=float("nan"),
            min=float("nan"),
            max=float("nan"),
            p25=float("nan"),
            p50=float("nan"),
            p75=float("nan"),
            p95=float("nan"),
            p99=float("nan"),
            iqr=float("nan"),
            cv=float("nan"),
        )

    mean = float(values.mean())  # type: ignore[arg-type]
    std = float(values.std())  # type: ignore[arg-type]
    min_val = float(values.min())  # type: ignore[arg-type]
    max_val = float(values.max())  # type: ignore[arg-type]

    p25 = float(values.quantile(0.25))  # type: ignore[arg-type]
    p50 = float(values.quantile(0.50))  # type: ignore[arg-type]
    p75 = float(values.quantile(0.75))  # type: ignore[arg-type]
    p95 = float(values.quantile(0.95))  # type: ignore[arg-type]
    p99 = float(values.quantile(0.99))  # type: ignore[arg-type]

    iqr_val = p75 - p25
    cv = (std / mean) if mean != 0 else float("inf")

    return ColumnStats(
        name=column,
        count=count,
        null_count=null_count,
        mean=mean,
        std=std,
        min=min_val,
        max=max_val,
        p25=p25,
        p50=p50,
        p75=p75,
        p95=p95,
        p99=p99,
        iqr=iqr_val,
        cv=cv,
    )


def percentile(values: np.ndarray | pl.Series, q: float) -> float:
    """Calculate a percentile.

    Args:
        values: Numeric array or Series.
        q: Percentile to compute (0-100).

    Returns:
        The q-th percentile.
    """
    if isinstance(values, pl.Series):
        return float(values.quantile(q / 100))  # type: ignore[arg-type]
    return float(np.percentile(values, q))


def iqr(values: np.ndarray | pl.Series) -> float:
    """Calculate the interquartile range.

    The IQR is the difference between the 75th and 25th percentiles.
    It's a robust measure of spread, resistant to outliers.

    Args:
        values: Numeric array or Series.

    Returns:
        The interquartile range.
    """
    return percentile(values, 75) - percentile(values, 25)


def coefficient_of_variation(values: np.ndarray | pl.Series) -> float:
    """Calculate the coefficient of variation (CV).

    The CV is the ratio of standard deviation to mean, expressed as a ratio.
    It's useful for comparing variability across different scales.

    Args:
        values: Numeric array or Series.

    Returns:
        The coefficient of variation (std / mean).
    """
    if isinstance(values, pl.Series):
        mean = float(values.mean())  # type: ignore[arg-type]
        std = float(values.std())  # type: ignore[arg-type]
    else:
        mean = float(np.mean(values))
        std = float(np.std(values))

    if mean == 0:
        return float("inf")
    return std / mean
