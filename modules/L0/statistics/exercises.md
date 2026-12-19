# Exercises — 0.4 Statistics You Actually Need

## Exercise 1: Percentile Analysis (Easy)

Given the following order values, calculate:
- The median (p50)
- The IQR (p75 - p25)
- The 95th percentile
- Identify any outliers (values > p75 + 1.5 * IQR)

```python
import numpy as np

orders = [45, 67, 89, 92, 95, 102, 108, 125, 134, 156, 189, 234, 450, 892]

# Your calculations here
```

**Expected output:**
- Median: ~115
- IQR: ~82
- P95: ~638
- Outliers: 892 (and possibly 450)

---

## Exercise 2: Significance vs Effect Size (Medium)

A/B test results:

| Group | Sample Size | Mean Revenue | Std Dev |
|-------|-------------|--------------|---------|
| Control | 10,000 | €85.23 | €42.10 |
| Treatment | 10,000 | €85.89 | €41.95 |

1. Calculate the p-value using a t-test
2. Calculate Cohen's d
3. Answer: Should we roll out the treatment?

```python
import numpy as np
from scipy import stats

# Simulate data matching the stats
np.random.seed(42)
control = np.random.normal(85.23, 42.10, size=10000)
treatment = np.random.normal(85.89, 41.95, size=10000)

# Your analysis here
```

**Discussion:** Even if p < 0.05, is a €0.66 (0.77%) increase worth the engineering effort to maintain a different experience?

---

## Exercise 3: Base Rate Problem (Medium)

Your order fraud detection model has:
- 92% accuracy (correctly classifies 92% of orders)
- False positive rate: 10% (10% of legitimate orders flagged)
- False negative rate: 5% (5% of fraudulent orders missed)

Assume 0.5% of orders are actually fraudulent.

1. If the model flags an order, what's the probability it's actually fraudulent?
2. If you receive 10,000 orders per day, how many false positives will you get?
3. How many real fraud cases will you catch?

```python
def analyze_fraud_detection(
    n_orders: int,
    fraud_rate: float,
    false_positive_rate: float,
    false_negative_rate: float,
) -> dict:
    """Analyze fraud detection performance."""
    # Your implementation
    pass

result = analyze_fraud_detection(10000, 0.005, 0.10, 0.05)
```

---

## Exercise 4: Power Analysis (Hard)

The marketing team wants to run an A/B test to detect a 5% lift in conversion rate. Current conversion rate is 3%.

1. How many users per group do you need for 80% power at α=0.05?
2. If you can only get 5,000 users per group, what's the minimum detectable effect?
3. How long will the test take if you get 2,000 users per day?

```python
from aide.stats import sample_size_for_effect

# Cohen's d for a 5% lift from 3% to 3.15%
# Hint: Convert to proportions and use the effect size formula

# Your calculations here
```

**Discussion:** Many A/B tests are underpowered. What are the consequences of running an underpowered test?
