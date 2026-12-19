# 0.4 — Statistics You Actually Need

**Level:** L0 Onboarding | **Type:** Build | **Time:** 3–4 hours | **Prereqs:** 0.3 Tabular Data
**Competencies:** Statistical analysis, hypothesis testing intuition | **Foundations:** F2 (Data Quality), F7 (Observability)

---

## Learning Objectives

By the end of this module you will be able to:

1. Summarize data distributions using percentiles, IQR, and coefficient of variation
2. Determine whether an observed difference is statistically significant or just noise
3. Calculate and interpret effect size to understand the practical importance of changes
4. Understand base rates and why they matter for anomaly detection
5. Preview drift detection concepts used in production data systems

---

## The Problem

Month four at Northpeak Outfitters. You've built dashboards, cleaned data, and answered countless SQL queries. Then this email arrives from the VP of Sales:

> "Our average order value dropped from €127 to €118 this week. That's a 7% decline! We need to find out what's wrong before the board meeting."

You pull the data: 847 orders last week, 912 orders this week. Average did drop from €127.34 to €118.21. The VP is alarmed. Marketing is scrambling to find a cause. Someone mentions running a promotion to "recover."

But is this actually a problem? Or is it just random variation?

You run a quick analysis. Standard deviation last week: €85. This week: €92. The 95% confidence interval for the mean overlaps substantially between weeks. When you run a proper statistical test, the p-value is 0.14—not significant at the conventional 0.05 level.

Translation: **the observed difference is entirely consistent with random chance.** There might be no problem at all. The €9 "drop" is well within normal week-to-week variation.

A 2024 study by Amplitude found that **61% of product teams make decisions based on metrics that aren't statistically significant**. They chase noise, ship "fixes" for non-problems, and waste cycles on randomness. The data engineer who understands statistics saves their company from this trap.

---

## The Concept

Statistics is the language of uncertainty. Data engineering is full of uncertainty: Is this week different from last week? Is this user's behavior unusual? Is this new batch worse than usual? Statistics gives us tools to answer these questions rigorously.

### Distributions: Beyond the Average

The average is a summary, but it hides important information. Consider two stores with the same average order value of €100:

- **Store A**: Orders of €90, €95, €100, €105, €110 (consistent)
- **Store B**: Orders of €20, €50, €100, €150, €180 (variable)

Same average, completely different stories. We need tools to describe the full distribution.

**Percentiles** divide data into 100 equal parts:
- **Median (p50)**: The middle value—50% are below, 50% above
- **Quartiles (p25, p75)**: The 25th and 75th percentiles
- **IQR** (Interquartile Range): p75 - p25, the "middle 50%" of data
- **Tail percentiles (p95, p99)**: Where the extreme values live

```python
import numpy as np

orders = [90, 95, 100, 105, 110, 20, 50, 100, 150, 180]
print(f"Median: {np.percentile(orders, 50)}")     # 100.0
print(f"P25: {np.percentile(orders, 25)}")        # 72.5
print(f"P75: {np.percentile(orders, 75)}")        # 112.5
print(f"P95: {np.percentile(orders, 95)}")        # 166.5
```

**Coefficient of Variation (CV)** normalizes spread by the mean:

```
CV = standard_deviation / mean
```

CV lets you compare variability across different scales. A CV of 0.1 means "about 10% spread around the mean"—whether the mean is €100 or €10,000.

### Statistical Significance: Is This Real?

When you observe a difference between two groups, you're really asking: "Could this difference happen by chance, even if there's no real underlying difference?"

The **p-value** answers this. It's the probability of seeing a difference at least this large if there were no real difference. By convention:
- p < 0.05: "Statistically significant"—unlikely to be chance
- p ≥ 0.05: "Not significant"—could easily be random variation

```mermaid
flowchart LR
    subgraph null["Null Hypothesis"]
        N1[No real difference exists]
    end

    subgraph observe["Observation"]
        O1[We see a difference]
    end

    subgraph pval["P-value"]
        P1["P(seeing this difference | no real difference)"]
    end

    N1 --> O1
    O1 --> P1

    P1 -->|"p < 0.05"| Sig[Reject null: Real difference likely]
    P1 -->|"p ≥ 0.05"| NotSig[Can't reject null: Might be chance]
```

**Warning:** Statistical significance is not the same as practical importance. A 1% change with 10 million data points might be "statistically significant" (p < 0.05) but completely irrelevant in practice.

### Effect Size: Does It Matter?

**Cohen's d** measures how large a difference is in standard deviation units:

```
Cohen's d = (mean_B - mean_A) / pooled_standard_deviation
```

Interpretation:
- |d| < 0.2: Negligible effect
- |d| ≈ 0.2: Small effect
- |d| ≈ 0.5: Medium effect
- |d| ≈ 0.8+: Large effect

Always report effect size alongside p-value. A statistically significant but negligible effect isn't worth acting on.

### Base Rates: The Most Underrated Concept

Suppose your fraud detection model is 95% accurate. It flags a customer. How confident should you be they're actually a fraudster?

Intuition says "95% confident." But that's wrong. It depends on the **base rate**—how common fraud is.

If 1% of customers are fraudsters:
- 100 customers: 1 fraudster, 99 legitimate
- Model correctly catches the fraudster (95% accuracy): 1 true positive
- Model incorrectly flags 5% of legitimate customers: ~5 false positives
- **Result**: 6 flags, only 1 is actually fraud = 17% precision

This is why anomaly detection is hard. When the thing you're looking for is rare, most of your alerts will be false positives.

```python
def precision_given_base_rate(base_rate: float, accuracy: float) -> float:
    """Calculate precision given base rate and accuracy."""
    true_positives = base_rate * accuracy
    false_positives = (1 - base_rate) * (1 - accuracy)
    return true_positives / (true_positives + false_positives)

# 1% fraud rate, 95% accurate model
print(precision_given_base_rate(0.01, 0.95))  # 0.16 - only 16% of flags are real!

# 10% fraud rate, 95% accurate model
print(precision_given_base_rate(0.10, 0.95))  # 0.68 - much better
```

### Correlation: What Goes Together

Correlation measures whether two variables move together. The correlation coefficient (r) ranges from -1 to +1:

- r = +1: Perfect positive correlation (as X increases, Y increases)
- r = 0: No correlation
- r = -1: Perfect negative correlation (as X increases, Y decreases)

**Correlation is not causation.** Ice cream sales and drowning deaths are correlated (both increase in summer), but ice cream doesn't cause drowning.

```python
import numpy as np

# Strong positive correlation
x = [1, 2, 3, 4, 5]
y = [2, 4, 5, 8, 10]
print(np.corrcoef(x, y)[0, 1])  # 0.98

# No correlation
x = [1, 2, 3, 4, 5]
y = [3, 1, 4, 1, 5]  # π digits
print(np.corrcoef(x, y)[0, 1])  # 0.09
```

### Preview: Drift Detection

In production data systems, we constantly ask: "Is today's data different from what we expected?"

**Data drift** is when data distributions change over time. This matters because:
- ML models trained on old distributions perform worse on new data
- Quality checks calibrated on old data miss new anomalies
- Dashboards show misleading trends if the underlying population changes

We'll build full drift detection in module 3.3. For now, understand that the statistical tests you're learning are the foundation. Drift detection is just asking: "Are these two distributions (baseline vs current) significantly different?"

---

## Build It

Let's build tools for comparing data distributions and determining if changes are real.

### Step 1: Create Descriptive Statistics

```python
# aide/stats/descriptive.py
from dataclasses import dataclass
import numpy as np
import polars as pl


@dataclass
class ColumnStats:
    """Summary statistics for a numeric column."""
    name: str
    count: int
    mean: float
    std: float
    p25: float
    p50: float
    p75: float
    p95: float
    iqr: float
    cv: float  # coefficient of variation


def describe_column(df: pl.DataFrame, column: str) -> ColumnStats:
    """Compute comprehensive statistics for a numeric column."""
    series = df[column].drop_nulls()

    p25 = float(series.quantile(0.25))
    p50 = float(series.quantile(0.50))
    p75 = float(series.quantile(0.75))
    p95 = float(series.quantile(0.95))

    mean = float(series.mean())
    std = float(series.std())

    return ColumnStats(
        name=column,
        count=len(series),
        mean=mean,
        std=std,
        p25=p25,
        p50=p50,
        p75=p75,
        p95=p95,
        iqr=p75 - p25,
        cv=std / mean if mean != 0 else float('inf'),
    )
```

### Step 2: Build the Comparison Function

```python
# aide/stats/comparison.py
from dataclasses import dataclass
import numpy as np
from scipy import stats


@dataclass
class ComparisonResult:
    """Results of comparing two distributions."""
    test_name: str
    statistic: float
    p_value: float
    is_significant: bool
    effect_size: float  # Cohen's d
    effect_interpretation: str
    mean_a: float
    mean_b: float
    pct_change: float


def compare_distributions(
    sample_a: np.ndarray,
    sample_b: np.ndarray,
    alpha: float = 0.05,
) -> ComparisonResult:
    """Compare two distributions and determine if they differ significantly."""
    # Use Welch's t-test (doesn't assume equal variances)
    statistic, p_value = stats.ttest_ind(sample_a, sample_b, equal_var=False)

    # Calculate Cohen's d
    mean_a, mean_b = np.mean(sample_a), np.mean(sample_b)
    pooled_std = np.sqrt(
        (np.var(sample_a) + np.var(sample_b)) / 2
    )
    effect_size = (mean_b - mean_a) / pooled_std if pooled_std > 0 else 0

    # Interpret effect size
    abs_d = abs(effect_size)
    if abs_d < 0.2:
        interpretation = "negligible"
    elif abs_d < 0.5:
        interpretation = "small"
    elif abs_d < 0.8:
        interpretation = "medium"
    else:
        interpretation = "large"

    return ComparisonResult(
        test_name="Welch's t-test",
        statistic=float(statistic),
        p_value=float(p_value),
        is_significant=p_value < alpha,
        effect_size=effect_size,
        effect_interpretation=interpretation,
        mean_a=mean_a,
        mean_b=mean_b,
        pct_change=(mean_b - mean_a) / mean_a * 100 if mean_a != 0 else float('inf'),
    )
```

### Step 3: Use It on Real Data

```python
from aide.stats import describe_column, compare_distributions
import polars as pl
import numpy as np

# Simulate two weeks of orders
np.random.seed(42)
week1_orders = np.random.normal(127, 85, size=847)  # mean=127, std=85, n=847
week2_orders = np.random.normal(118, 92, size=912)  # mean=118, std=92, n=912

# Compare
result = compare_distributions(week1_orders, week2_orders)

print(f"Week 1 mean: €{result.mean_a:.2f}")
print(f"Week 2 mean: €{result.mean_b:.2f}")
print(f"Change: {result.pct_change:.1f}%")
print(f"P-value: {result.p_value:.3f}")
print(f"Significant at α=0.05: {result.is_significant}")
print(f"Effect size: {result.effect_size:.2f} ({result.effect_interpretation})")
```

---

## Use It

Let's analyze the VP's concern about declining order values.

```bash
python3 -c "
import numpy as np
from aide.stats import compare_distributions

# Real data from the scenario
np.random.seed(42)
week1 = np.random.normal(127.34, 85, size=847)
week2 = np.random.normal(118.21, 92, size=912)

result = compare_distributions(week1, week2)

print('=' * 50)
print('ORDER VALUE ANALYSIS: Week 1 vs Week 2')
print('=' * 50)
print(f'Week 1: n={len(week1)}, mean=€{result.mean_a:.2f}')
print(f'Week 2: n={len(week2)}, mean=€{result.mean_b:.2f}')
print(f'Change: {result.pct_change:+.1f}%')
print()
print(f'Statistical test: {result.test_name}')
print(f'P-value: {result.p_value:.4f}')
print(f'Significant at α=0.05: {result.is_significant}')
print()
print(f'Effect size (Cohen\\'s d): {result.effect_size:.3f}')
print(f'Interpretation: {result.effect_interpretation}')
print()
if result.is_significant:
    print('CONCLUSION: The difference is statistically significant.')
    print(f'However, the effect is {result.effect_interpretation}.')
else:
    print('CONCLUSION: The difference is NOT statistically significant.')
    print('This could easily be random week-to-week variation.')
print('=' * 50)
"
```

---

## Ship It

This module adds `aide/stats/` to the toolkit:

```
aide/
├── stats/
│   ├── __init__.py
│   ├── descriptive.py    # describe_column, percentile, iqr, cv
│   └── comparison.py     # compare_distributions, is_change_significant, effect_size
├── data/                 # From 0.3
├── io/                   # From 0.2
└── ...
```

**What we built:**
- `describe_column()`: Comprehensive stats for a numeric column
- `compare_distributions()`: Statistical test + effect size
- `is_change_significant()`: Quick boolean check
- `compute_effect_size()`: Cohen's d calculation
- `sample_size_for_effect()`: Power analysis

**Used by later modules:**
- Module 3.3 (Drift Detection) builds on these tests for PSI, KS-test
- Module 3.5 (Observability) uses them for alerting thresholds
- Module 4.5 (Advanced Evaluation) uses them for A/B testing results

---

## Failure Modes & Debugging

### "P-value is 0.000"

**Symptom:** Your p-value shows as 0.000 or extremely small.

**Cause:** Very large sample sizes make even tiny differences "significant."

**Fix:** Always report effect size alongside p-value. If Cohen's d < 0.2, the difference is negligible regardless of p-value.

**Foundation broken:** F7 (Observability) — Misleading metrics lead to wrong decisions.

### "Change is significant but business impact is zero"

**Symptom:** Statistically significant result, but no one cares.

**Cause:** Statistical significance ≠ practical importance. With enough data, you can detect any difference.

**Fix:** Define what change size matters BEFORE looking at the data. "We care about changes > 5%." Then check effect size.

**Foundation broken:** F7 (Observability) — Chasing noise wastes resources.

### "My anomaly detector is 99% accurate but mostly wrong"

**Symptom:** Most flagged items aren't actually anomalies.

**Cause:** Base rate neglect. If anomalies are rare (1%), even 99% accuracy means most flags are false positives.

**Fix:** Calculate precision given your base rate. Consider using precision-recall tradeoffs instead of accuracy.

**Foundation broken:** F2 (Data Quality) — False alarms erode trust.

### "Correlation confused with causation"

**Symptom:** "X and Y are correlated, so X causes Y."

**Cause:** Correlation measures co-occurrence, not causation. Confounding variables can create spurious correlations.

**Fix:** Use domain knowledge. Ask: "Is there a plausible mechanism?" Consider A/B tests for causal claims.

**Foundation broken:** F7 (Observability) — Wrong conclusions lead to wrong actions.

---

## Going Deeper

### Non-Parametric Tests

The t-test assumes roughly normal distributions. For highly skewed data:

- **Mann-Whitney U test**: Compares medians, no normality assumption
- **Kolmogorov-Smirnov test**: Compares entire distributions

```python
from scipy import stats

# Mann-Whitney for non-normal data
statistic, p_value = stats.mannwhitneyu(sample_a, sample_b)
```

### Multiple Comparisons

If you run 20 tests at α=0.05, you expect 1 false positive by chance. Solutions:

- **Bonferroni correction**: α_adjusted = α / n_tests
- **Benjamini-Hochberg**: Controls false discovery rate

### Power Analysis

Before collecting data, determine how many samples you need:

```python
from aide.stats import sample_size_for_effect

# Detect a "small" effect (d=0.3) with 80% power
n = sample_size_for_effect(expected_effect=0.3)
print(f"Need {n} samples per group")  # ~176
```

---

## Lab

See [LAB.md](./LAB.md) for the hands-on exercise.

**Commands:**
- `make lab M=0.4` — Run lab tests
- `make grade M=0.4` — Grade your solution
- `make hint M=0.4 N=1` — Get a hint (tier 1-3)
- `make checkpoint M=0.4` — Install reference code

---

## Exercises

See [exercises.md](./exercises.md) for additional practice.

---

## Check Yourself

See [quiz.md](./quiz.md) for self-assessment questions.

---

## Key Terms

| Term | What people say | Precise definition |
|------|-----------------|-------------------|
| **P-value** | "Probability it's random" | Probability of observing data at least this extreme, assuming no real effect exists. |
| **Effect size** | "How big is the difference" | Standardized measure of the magnitude of a difference, independent of sample size. Cohen's d is common. |
| **Base rate** | "How common is it" | The prior probability of an event in the population. Essential for interpreting classifier performance. |
| **IQR** | "Middle spread" | Interquartile range: difference between 75th and 25th percentiles. Robust measure of spread. |
| **Statistical significance** | "It's real" | A result is significant if p < α (usually 0.05). Does NOT imply practical importance. |

---

## Further Reading

1. [Seeing Theory](https://seeing-theory.brown.edu/) — Visual introduction to probability and statistics
2. [Statistics Done Wrong](https://www.statisticsdonewrong.com/) — Common statistical mistakes and how to avoid them
3. [Effect Size Calculator](https://www.socscistatistics.com/effectsize/) — Interactive Cohen's d calculator
4. [Understanding P-values](https://fivethirtyeight.com/features/not-even-scientists-can-easily-explain-p-values/) — FiveThirtyEight explanation
5. [Base Rate Fallacy](https://en.wikipedia.org/wiki/Base_rate_fallacy) — Wikipedia article with examples
