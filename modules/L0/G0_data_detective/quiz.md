# Quiz G0 — Data Detective

This quiz tests your cumulative understanding from all L0 modules.

---

## Questions

### 1. Data Profiling (0.3)

What is the primary purpose of data profiling?

- [ ] A. To visualize data in charts and graphs
- [x] B. To understand data structure, content, and quality before using it
- [ ] C. To compress data for efficient storage
- [ ] D. To transform data into a different format

### 2. Null Handling (0.2, 0.3)

You have a column with 15 null values out of 300 rows. What is the null percentage?

- [ ] A. 0.05%
- [x] B. 5%
- [ ] C. 15%
- [ ] D. 50%

### 3. Duplicate Detection (0.3)

Using Polars, which expression identifies rows where the `id` column has duplicate values?

- [ ] A. `pl.col("id").unique()`
- [x] B. `pl.col("id").is_duplicated()`
- [ ] C. `pl.col("id").count() > 1`
- [ ] D. `pl.col("id").has_duplicates()`

### 4. Encoding Issues (0.2)

What character is inserted by Python when it encounters invalid UTF-8 bytes?

- [ ] A. `?` (question mark)
- [ ] B. `#` (hash)
- [x] C. `\ufffd` (replacement character, often displayed as `�`)
- [ ] D. `_` (underscore)

### 5. Statistical Outliers (0.4)

Using the IQR method, if Q1 = 100 and Q3 = 200, what is the upper bound for outlier detection?

- [ ] A. 200
- [ ] B. 250
- [x] C. 350 (Q3 + 1.5 × IQR = 200 + 1.5 × 100)
- [ ] D. 400

### 6. Business Rule Validation (0.3, 1.4 preview)

A "fail closed" data quality gate should:

- [ ] A. Allow all data through and log errors
- [x] B. Block data that fails validation from proceeding
- [ ] C. Only validate a sample of the data
- [ ] D. Skip validation when deadlines are tight

### 7. SQL Verification (0.3)

Why might we verify Polars findings with SQL?

- [ ] A. SQL is faster than Polars
- [ ] B. SQL has better error messages
- [x] C. Cross-verification catches bugs and increases confidence
- [ ] D. SQL is required for production systems

### 8. Data Quality Impact on AI (0.5)

What is the "garbage in, garbage out" principle in AI context?

- [ ] A. AI models automatically clean bad data
- [x] B. AI models produce unreliable outputs when trained on low-quality data
- [ ] C. AI models reject data that doesn't meet quality standards
- [ ] D. Data quality only matters for rule-based systems

### 9. Health Score Design (0.4)

A data health score drops from 85 to 70. Which statement is most accurate?

- [ ] A. The drop is definitely significant and requires action
- [ ] B. The drop is definitely noise and can be ignored
- [x] C. The significance depends on what caused the change and the effect size
- [ ] D. Health scores are subjective and have no meaning

### 10. AI Coding Assistants (0.6)

When an AI assistant generates data validation code, what should you do?

- [ ] A. Trust it completely since AI is trained on best practices
- [ ] B. Only review the code if it looks complex
- [x] C. Review and test the code, checking edge cases and assumptions
- [ ] D. Reject it and write everything from scratch

---

## Spaced Review Questions

### R1. From Module 0.2

What is the difference between UTF-8 and Latin-1 encoding?

- [x] A. UTF-8 is variable-width and supports all Unicode; Latin-1 is fixed 8-bit and supports Western European characters
- [ ] B. UTF-8 is older and less efficient than Latin-1
- [ ] C. Latin-1 supports more characters than UTF-8
- [ ] D. They are different names for the same encoding

### R2. From Module 0.4

Cohen's d effect size of 0.3 is considered:

- [ ] A. Negligible
- [x] B. Small
- [ ] C. Medium
- [ ] D. Large

---

## Answer Key

1. B
2. B
3. B
4. C
5. C
6. B
7. C
8. B
9. C
10. C
R1. A
R2. B

---

## Scoring

- 10-12 correct: Excellent — ready for L1
- 8-9 correct: Good — review weak areas, then continue
- 6-7 correct: Fair — review modules before continuing
- <6 correct: Review L0 modules thoroughly before proceeding
