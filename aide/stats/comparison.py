"""Distribution comparison and significance testing.

These functions help determine whether observed differences in data
are statistically significant or just random noise.
"""

from dataclasses import dataclass
from typing import Literal

import numpy as np
from scipy import stats


@dataclass
class ComparisonResult:
    """Results of comparing two distributions."""

    test_name: str
    statistic: float
    p_value: float
    is_significant: bool
    effect_size: float
    effect_interpretation: str
    sample_a_size: int
    sample_b_size: int
    mean_a: float
    mean_b: float
    mean_diff: float
    pct_change: float


def compare_distributions(
    sample_a: np.ndarray,
    sample_b: np.ndarray,
    alpha: float = 0.05,
    test: Literal["t", "mann-whitney", "auto"] = "auto",
) -> ComparisonResult:
    """Compare two distributions and determine if they differ significantly.

    Args:
        sample_a: First sample (e.g., week 1 order totals).
        sample_b: Second sample (e.g., week 2 order totals).
        alpha: Significance level (default 0.05).
        test: Which test to use:
            - "t": Student's t-test (assumes normal distribution)
            - "mann-whitney": Non-parametric test (no normality assumption)
            - "auto": Choose based on sample size and normality

    Returns:
        ComparisonResult with test statistics and interpretation.
    """
    sample_a = np.asarray(sample_a)
    sample_b = np.asarray(sample_b)

    # Choose test automatically if requested
    if test == "auto":
        # Use t-test for large samples (CLT applies), Mann-Whitney otherwise
        if len(sample_a) >= 30 and len(sample_b) >= 30:
            test = "t"
        else:
            test = "mann-whitney"

    # Run the appropriate test
    if test == "t":
        statistic, p_value = stats.ttest_ind(sample_a, sample_b, equal_var=False)
        test_name = "Welch's t-test"
    else:  # mann-whitney
        statistic, p_value = stats.mannwhitneyu(
            sample_a, sample_b, alternative="two-sided"
        )
        test_name = "Mann-Whitney U test"

    # Calculate means and change
    mean_a = float(np.mean(sample_a))
    mean_b = float(np.mean(sample_b))
    mean_diff = mean_b - mean_a
    pct_change = (mean_diff / mean_a * 100) if mean_a != 0 else float("inf")

    # Calculate effect size (Cohen's d)
    effect_size = compute_effect_size(sample_a, sample_b)
    effect_interpretation = interpret_effect_size(effect_size)

    return ComparisonResult(
        test_name=test_name,
        statistic=float(statistic),
        p_value=float(p_value),
        is_significant=p_value < alpha,
        effect_size=effect_size,
        effect_interpretation=effect_interpretation,
        sample_a_size=len(sample_a),
        sample_b_size=len(sample_b),
        mean_a=mean_a,
        mean_b=mean_b,
        mean_diff=mean_diff,
        pct_change=pct_change,
    )


def is_change_significant(
    sample_a: np.ndarray,
    sample_b: np.ndarray,
    alpha: float = 0.05,
) -> bool:
    """Quick check if two samples differ significantly.

    Args:
        sample_a: First sample.
        sample_b: Second sample.
        alpha: Significance level.

    Returns:
        True if the difference is statistically significant.
    """
    result = compare_distributions(sample_a, sample_b, alpha=alpha)
    return result.is_significant


def compute_effect_size(sample_a: np.ndarray, sample_b: np.ndarray) -> float:
    """Compute Cohen's d effect size.

    Cohen's d measures the standardized difference between two means.
    It tells you HOW MUCH the distributions differ, not just whether
    they differ (which is what p-value tells you).

    Args:
        sample_a: First sample.
        sample_b: Second sample.

    Returns:
        Cohen's d (positive means B > A).
    """
    sample_a = np.asarray(sample_a)
    sample_b = np.asarray(sample_b)

    mean_diff = np.mean(sample_b) - np.mean(sample_a)

    # Pooled standard deviation
    n_a = len(sample_a)
    n_b = len(sample_b)
    var_a = np.var(sample_a, ddof=1)
    var_b = np.var(sample_b, ddof=1)

    pooled_std = np.sqrt(((n_a - 1) * var_a + (n_b - 1) * var_b) / (n_a + n_b - 2))

    if pooled_std == 0:
        return 0.0 if mean_diff == 0 else float("inf")

    return float(mean_diff / pooled_std)


def interpret_effect_size(d: float) -> str:
    """Interpret Cohen's d effect size.

    Args:
        d: Cohen's d value.

    Returns:
        Human-readable interpretation.
    """
    abs_d = abs(d)
    if abs_d < 0.2:
        return "negligible"
    elif abs_d < 0.5:
        return "small"
    elif abs_d < 0.8:
        return "medium"
    else:
        return "large"


def sample_size_for_effect(
    expected_effect: float,
    alpha: float = 0.05,
    power: float = 0.80,
) -> int:
    """Calculate required sample size to detect an effect.

    This helps answer: "How many observations do I need to reliably
    detect a change of size X?"

    Args:
        expected_effect: Expected Cohen's d effect size.
        alpha: Significance level (default 0.05).
        power: Statistical power (default 0.80 = 80% chance of detecting true effect).

    Returns:
        Required sample size per group.
    """
    from scipy.stats import norm

    if expected_effect == 0:
        return float("inf")  # type: ignore[return-value]

    # Z-scores for alpha and power
    z_alpha = norm.ppf(1 - alpha / 2)  # Two-tailed
    z_beta = norm.ppf(power)

    # Sample size formula for two-sample t-test
    n = 2 * ((z_alpha + z_beta) / expected_effect) ** 2

    return int(np.ceil(n))
