# Lab 0.4 — Comparing Two Weeks of Orders

## Context

The VP of Sales is concerned about a decline in order values between Week 1 and Week 2. Before the company launches a "recovery" campaign, you need to determine:

1. **Is the difference real?** — Statistical significance test
2. **How big is the difference?** — Effect size analysis
3. **What else should we look at?** — Distribution comparison

Your task is to implement functions that analyze the two weeks of data and produce a comprehensive report answering these questions.

---

## Tasks

### Task 1: Compute Descriptive Statistics

Implement `compute_weekly_stats()` that returns a `WeeklyStats` dataclass with:
- Mean, median, standard deviation
- Percentiles (p25, p50, p75, p95)
- IQR and coefficient of variation
- Sample size

**Test:** `test_weekly_stats`

### Task 2: Compare Two Weeks

Implement `compare_weeks()` that:
- Runs a statistical significance test (Welch's t-test)
- Calculates the p-value
- Computes Cohen's d effect size
- Returns a `WeekComparison` dataclass with all results

**Test:** `test_compare_weeks_basic`, `test_compare_weeks_significance`

### Task 3: Determine If Change Is Meaningful

Implement `is_change_meaningful()` that returns True only if:
- The difference is statistically significant (p < 0.05)
- AND the effect size is at least "small" (|d| >= 0.2)

This function separates statistical significance from practical importance.

**Test:** `test_meaningful_change`

### Task 4: Analyze Order Distribution

Implement `analyze_distribution_shape()` that checks:
- Skewness of each week's distribution
- Whether distributions have similar shapes
- Identifies which percentile ranges differ most

**Test:** `test_distribution_shape`

### Task 5: Generate Analysis Report

Implement `generate_analysis_report()` that returns a dictionary with:
- Summary statistics for both weeks
- Comparison results
- Recommendation: "investigate", "no_action", or "monitor"

**Test:** `test_analysis_report`

---

## Acceptance Criteria

| Criterion | Test | Points |
|-----------|------|--------|
| Correctly calculates mean, std, percentiles | `test_weekly_stats` | 15 |
| Correctly computes IQR and CV | `test_iqr_cv` | 10 |
| Welch's t-test returns correct p-value | `test_compare_weeks_basic` | 15 |
| Identifies significant vs non-significant correctly | `test_compare_weeks_significance` | 10 |
| Cohen's d calculation is correct | `test_effect_size` | 15 |
| Meaningful change requires both significance AND effect | `test_meaningful_change` | 10 |
| Distribution shape analysis correct | `test_distribution_shape` | 10 |
| Report recommendations follow rules | `test_analysis_report` | 10 |
| All type hints present | `test_type_hints` | 5 |

**Total: 100 points**

---

## How to Run

```bash
# Run all lab tests
make lab M=0.4

# Run specific test
pytest modules/L0/statistics/lab/tests/test_analysis.py::test_weekly_stats -v

# Check your grade
make grade M=0.4

# Get hints (1=nudge, 2=approach, 3=near-solution)
make hint M=0.4 N=1
```

---

## Starter Code

The starter code is in `modules/L0/statistics/lab/analysis.py`. Each function has a docstring explaining the expected input and output.

```python
# Example function signature
@dataclass
class WeeklyStats:
    """Statistics for one week of data."""
    mean: float
    median: float
    std: float
    p25: float
    p75: float
    p95: float
    iqr: float
    cv: float
    count: int


def compute_weekly_stats(orders: np.ndarray) -> WeeklyStats:
    """Compute comprehensive statistics for a week of order values.

    Args:
        orders: Array of order values (totals in euros).

    Returns:
        WeeklyStats with all computed statistics.
    """
    # TODO: Implement this function
    # Test: test_weekly_stats
    raise NotImplementedError("Implement compute_weekly_stats")
```

---

## Common Errors

### "AssertionError: Expected p-value around 0.14, got 0.001"

You may be using a different statistical test. Use Welch's t-test specifically:

```python
from scipy import stats
statistic, p_value = stats.ttest_ind(week1, week2, equal_var=False)
```

The `equal_var=False` is important—it makes it Welch's t-test instead of Student's t-test.

### "Effect size is inf or nan"

This happens when standard deviation is zero (all values are identical). Handle this case:

```python
if pooled_std == 0:
    return 0.0 if mean_diff == 0 else float('inf')
```

### "IQR is negative"

You may have swapped p25 and p75. IQR should be:

```python
iqr = p75 - p25  # Not p25 - p75
```

### "Recommendation logic doesn't match"

The recommendation rules are:
- `"investigate"`: significant AND effect >= small
- `"monitor"`: significant BUT effect < small
- `"no_action"`: not significant

```python
if is_significant and abs(effect_size) >= 0.2:
    return "investigate"
elif is_significant:
    return "monitor"
else:
    return "no_action"
```

---

## Stretch Goals (Ungraded)

1. **Bootstrap confidence intervals**: Compute 95% CI for the mean difference using bootstrapping
2. **Non-parametric test**: Add Mann-Whitney U test as an alternative
3. **Visualization**: Create a histogram comparing the two distributions
4. **Power analysis**: Calculate how many orders we'd need to detect a 5% change with 80% power
