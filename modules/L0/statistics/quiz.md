# Quiz — 0.4 Statistics You Actually Need

## Question 1

A p-value of 0.03 means:

- A) There's a 3% chance the null hypothesis is true
- B) There's a 3% chance of seeing this data (or more extreme) if no real difference exists
- C) The effect size is 3%
- D) We're 97% confident the result is correct

<details>
<summary>Answer</summary>

**B) There's a 3% chance of seeing this data (or more extreme) if no real difference exists**

The p-value is NOT the probability that the null hypothesis is true. It's the probability of observing data at least as extreme as what we saw, assuming the null hypothesis is true. This is a subtle but important distinction.

</details>

---

## Question 2

Cohen's d effect size of 0.3 is interpreted as:

- A) Negligible
- B) Small
- C) Medium
- D) Large

<details>
<summary>Answer</summary>

**B) Small**

Cohen's conventions: |d| < 0.2 is negligible, 0.2-0.5 is small, 0.5-0.8 is medium, > 0.8 is large. A "small" effect means the distributions overlap substantially but there's a detectable shift.

</details>

---

## Question 3

What does the coefficient of variation (CV) measure?

- A) How spread out the data is in absolute terms
- B) How spread out the data is relative to the mean
- C) The correlation between two variables
- D) The difference between two distributions

<details>
<summary>Answer</summary>

**B) How spread out the data is relative to the mean**

CV = standard deviation / mean. It's unitless, making it useful for comparing variability across different scales. A CV of 0.2 means "about 20% spread around the mean."

</details>

---

## Question 4

Your anomaly detection model is 99% accurate. If anomalies occur in 0.1% of cases, what percentage of flagged items are likely to be true anomalies?

- A) About 99%
- B) About 50%
- C) About 10%
- D) About 1%

<details>
<summary>Answer</summary>

**C) About 10%**

This is the base rate fallacy. Even with 99% accuracy:
- In 1,000 cases: ~1 true anomaly (0.1%), ~10 false positives (1% of 999 normal cases)
- Precision = 1 / (1 + 10) ≈ 9%

When the base rate is very low, most flags are false positives.

</details>

---

## Question 5

The IQR (interquartile range) is preferred over standard deviation when:

- A) The data is normally distributed
- B) You need to compare different variables
- C) The data has outliers or is skewed
- D) The sample size is small

<details>
<summary>Answer</summary>

**C) The data has outliers or is skewed**

The IQR only considers the middle 50% of data, making it robust to outliers. Standard deviation is affected by extreme values. For skewed distributions or data with outliers, IQR gives a more representative measure of typical spread.

</details>

---

## Question 6

A test shows p=0.001 but Cohen's d=0.05. What should you conclude?

- A) The difference is both significant and important
- B) The difference is statistically significant but negligible in practice
- C) The test was done incorrectly
- D) The sample size was too small

<details>
<summary>Answer</summary>

**B) The difference is statistically significant but negligible in practice**

With large sample sizes, even tiny differences become "statistically significant." But d=0.05 means the effect is negligible—the distributions are almost identical. Always report effect size alongside p-value.

</details>

---

## Question 7

What does Welch's t-test assume that Student's t-test does NOT relax?

- A) Normal distribution
- B) Equal variances between groups
- C) Independent samples
- D) Random sampling

<details>
<summary>Answer</summary>

**B) Equal variances between groups**

Welch's t-test (used with `equal_var=False` in scipy) doesn't assume equal variances between groups, making it more robust. Both tests assume independent samples and reasonably normal distributions (though they're robust to non-normality with large samples).

</details>

---

## Question 8

Correlation between ice cream sales and drowning deaths is r=0.85. This means:

- A) Ice cream causes drowning
- B) Drowning causes ice cream sales
- C) Ice cream sales and drowning both increase together
- D) The relationship is weak

<details>
<summary>Answer</summary>

**C) Ice cream sales and drowning both increase together**

Correlation measures co-occurrence, NOT causation. Both variables are likely driven by a confounding variable (summer weather). High correlation (r=0.85) only tells us they move together.

</details>

---

## Question 9

Statistical power of 80% means:

- A) 80% of your results will be correct
- B) You have an 80% chance of detecting a true effect if one exists
- C) 80% of your p-values will be below 0.05
- D) Your effect size is at least 0.8

<details>
<summary>Answer</summary>

**B) You have an 80% chance of detecting a true effect if one exists**

Power = 1 - β, where β is the false negative rate. 80% power means if there IS a real effect, you'll detect it 80% of the time. The other 20% of the time, you'll incorrectly conclude no effect exists.

</details>

---

## Question 10

Why is it important to decide your significance level (α) BEFORE looking at the data?

- A) To save computation time
- B) To avoid p-hacking and inflated false positive rates
- C) Because α changes after you see the data
- D) It doesn't matter; you can decide after

<details>
<summary>Answer</summary>

**B) To avoid p-hacking and inflated false positive rates**

If you choose α after seeing p=0.047, you might conveniently pick α=0.05. This is called p-hacking. Pre-registration of significance levels prevents researchers from moving the goalposts to get "significant" results.

</details>

---

## Spaced Review Questions

### From Module 0.2 (Python for Data Engineering)

**Q: Why should file reading code report warnings instead of silently skipping bad lines?**

<details>
<summary>Answer</summary>

Silent failures hide data quality issues. If your code silently skips 5% of records, you won't know until someone notices wrong results. By reporting warnings, you make problems visible—the core of the fail-closed principle (Foundation F2).

</details>

### From Module 0.3 (Tabular Data)

**Q: Why should you run the same analysis in both Polars and SQL?**

<details>
<summary>Answer</summary>

Running in both tools catches semantic ambiguity and implementation bugs. If results differ, your query logic might be wrong, or you might have different assumptions about null handling, sorting, or aggregation. This is especially important when validating AI-generated SQL (Foundation F3: Semantic Clarity).

</details>
