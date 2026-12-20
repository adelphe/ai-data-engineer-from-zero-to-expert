# Quiz — Module 1.1

## Questions

### Q1
What is the primary purpose of the raw data zone?

A) To store cleaned, validated data ready for analysis
B) To preserve exact copies of source data for reproducibility
C) To store aggregated metrics for dashboards
D) To store ML-ready training splits

### Q2
Which type of data leakage occurs when the same customer appears in both training and test sets?

A) Temporal leakage
B) Feature leakage
C) Group leakage
D) Label leakage

### Q3
What does the `authoritative_source` field in a DatasetManifest specify?

A) The user who created the dataset
B) The single source of truth for this data's definitions
C) The file format of the source data
D) The timestamp when the data was collected

### Q4
In a leakage-free temporal split, the training set should contain:

A) Random samples from all time periods
B) The most recent data
C) The oldest data
D) Data from peak traffic periods

### Q5
What is a dataset card primarily used for?

A) Storing the actual data
B) Encrypting sensitive fields
C) Documenting limitations and intended use
D) Computing data quality metrics

### Q6
When splitting customer support tickets for training, why must all tickets from one customer go to the same split?

A) To reduce storage costs
B) To improve processing speed
C) To prevent the model from memorizing customer-specific patterns
D) To ensure equal split sizes

### Q7
Which zone would contain data that has been deduplicated but not yet joined with other sources?

A) Raw
B) Bronze
C) Silver
D) Gold

### Q8
What information does a `SplitInfo` object contain?

A) Only the file path
B) Only the number of rows
C) Row count, file path, content hash, and creation time
D) Only the content hash

### Q9
Why should the content hash be stored in the manifest?

A) For encryption purposes
B) To verify data integrity and detect corruption
C) To compress the data
D) To improve query performance

### Q10
What happens if you train a model on data from January-December 2023 and test on a random sample from the same period?

A) The model will generalize perfectly
B) You risk temporal leakage since test events occur before some training events
C) The model will be too conservative
D) The splits will be perfectly balanced

---

## Spaced review (from previous modules)

### SR1 (from 0.3)
When comparing Polars DataFrame results to DuckDB SQL results, what function should you use to verify they match?

A) `pl.equals()`
B) `df.compare()`
C) `compare_results()`
D) `assert_equal()`

### SR2 (from 0.4)
When determining if a week-over-week change in order counts is statistically significant, which approach is most appropriate?

A) Compare the absolute difference
B) Calculate the percentage change
C) Perform a hypothesis test with effect size
D) Take the average of both weeks

---

## Answer key

| Q | Answer | Explanation |
|---|--------|-------------|
| 1 | B | Raw zone preserves exact copies for reproducibility and reprocessing |
| 2 | C | Group leakage occurs when entities appear in multiple splits |
| 3 | B | Authoritative source names the single source of truth |
| 4 | C | Training should use oldest data to predict future (val/test) |
| 5 | C | Dataset cards document limitations, use cases, and metadata |
| 6 | C | Prevents memorizing patterns specific to individual customers |
| 7 | B | Bronze has basic validation/dedup but no cross-source joins |
| 8 | C | SplitInfo captures row count, path, hash, and timestamp |
| 9 | B | Content hashes enable integrity verification |
| 10 | B | Random sampling from same period allows future data in training |
| SR1 | C | `compare_results()` from aide.data handles type differences |
| SR2 | C | Statistical significance + effect size avoids p-hacking |
