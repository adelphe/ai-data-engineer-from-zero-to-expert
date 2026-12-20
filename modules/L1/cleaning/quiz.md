# Quiz — Module 1.3

## Questions

### Q1
Which Unicode normalization form is recommended for search and deduplication?

A) NFC
B) NFD
C) NFKC
D) ASCII

### Q2
What does a dedup rate of 15% mean?

A) 15% of rows were unique
B) 15% of rows were removed as duplicates
C) 15% of columns had duplicates
D) The dedup took 15% less time

### Q3
When using `deduplicate_by_key` with `sort_descending=True`, which record is kept?

A) The first occurrence
B) The last occurrence
C) The one with the highest sort column value
D) A random selection

### Q4
Which PII type uses the Luhn algorithm for validation?

A) Email
B) Phone
C) SSN
D) Credit card

### Q5
What is the purpose of `min_confidence` in RedactionConfig?

A) Sets the minimum number of characters to redact
B) Filters out low-confidence PII detections
C) Sets the minimum redaction length
D) Controls the replacement format

### Q6
When normalizing text, what does "collapse whitespace" do?

A) Removes all whitespace
B) Converts spaces to tabs
C) Replaces multiple spaces with a single space
D) Adds whitespace between words

### Q7
What is the risk of NOT normalizing Unicode before deduplication?

A) Slower performance
B) Increased storage
C) Visually identical records treated as different
D) Loss of accented characters

### Q8
Which field should you check to understand why records were marked as duplicates?

A) `deduplicated`
B) `duplicate_keys`
C) `final_count`
D) `dedup_rate`

### Q9
What does the SSN pattern `\d{3}[-.\s]?\d{2}[-.\s]?\d{4}` match?

A) Only SSNs with dashes
B) SSNs with any separator or no separator
C) Only valid SSN area codes
D) Credit card numbers

### Q10
What happens when you redact with `replacement_format="hash"`?

A) PII is deleted entirely
B) PII is replaced with asterisks
C) PII is replaced with a partial hash of the value
D) PII is encrypted

---

## Spaced review (from previous modules)

### SR1 (from 1.2)
What is the purpose of exponential backoff in retry logic?

A) To speed up retries
B) To avoid overwhelming a struggling service
C) To guarantee exactly-once delivery
D) To reduce memory usage

### SR2 (from 1.1)
What field in DatasetManifest identifies the single source of truth for the data?

A) source_hash
B) authoritative_source
C) lineage
D) card

---

## Answer key

| Q | Answer | Explanation |
|---|--------|-------------|
| 1 | C | NFKC compatibility composition is best for search/dedup |
| 2 | B | Dedup rate = percentage of rows removed as duplicates |
| 3 | C | sort_descending=True keeps highest value (most recent if sorting by date) |
| 4 | D | Credit cards use Luhn checksum validation |
| 5 | B | min_confidence filters detections below the threshold |
| 6 | C | Collapse whitespace = multiple spaces → single space |
| 7 | C | Different Unicode representations won't match |
| 8 | B | duplicate_keys shows which keys had duplicates |
| 9 | B | The pattern matches with dash, period, space, or no separator |
| 10 | C | Hash format shows [TYPE:hash_prefix] |
| SR1 | B | Exponential backoff prevents overwhelming struggling services |
| SR2 | B | authoritative_source names the single source of truth |
