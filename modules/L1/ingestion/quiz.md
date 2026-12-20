# Quiz — Module 1.2

## Questions

### Q1
What does it mean for an operation to be idempotent?

A) It runs exactly once
B) It produces the same result regardless of how many times it runs
C) It never fails
D) It runs in parallel

### Q2
In a checkpoint-based ingester, when should the checkpoint be saved?

A) Before starting to read records
B) After each individual record is processed
C) After a batch of records is successfully persisted
D) At midnight daily

### Q3
What is the purpose of exponential backoff in retry logic?

A) To make retries happen faster
B) To avoid overwhelming a struggling service with rapid retries
C) To guarantee exactly-once delivery
D) To reduce memory usage

### Q4
What is "jitter" in the context of retry strategies?

A) Network latency
B) Random variance added to retry delays
C) CPU throttling
D) Disk fragmentation

### Q5
If a file ingester crashes at line 500 and the checkpoint shows last_position=450, what happens on restart?

A) Start from line 0
B) Start from line 450
C) Start from line 500
D) Skip the file entirely

### Q6
Why is `_ingested_at` important for data pipelines?

A) It's required by SQL databases
B) It enables freshness tracking and debugging
C) It improves query performance
D) It reduces storage costs

### Q7
What's the problem with saving a checkpoint BEFORE persisting records?

A) It's slower
B) If the write fails, the checkpoint will cause records to be skipped on retry
C) It uses more disk space
D) It violates data privacy rules

### Q8
An API returns a cursor for pagination. Where should this cursor be stored?

A) In the checkpoint's last_position field
B) In a separate database
C) In memory only
D) In the HTTP headers

### Q9
With `base_delay=1`, `exponential_base=2`, and `max_delay=10`, what's the delay after 4 failures (attempt 4)?

A) 4 seconds
B) 8 seconds
C) 10 seconds (capped at max_delay)
D) 16 seconds

### Q10
What's a "thundering herd" problem in the context of retries?

A) Memory overflow
B) Many clients retrying simultaneously after recovering from an outage
C) CPU overload
D) Disk contention

---

## Spaced review (from previous modules)

### SR1 (from 1.1)
What is "group leakage" in the context of ML dataset splitting?

A) Memory leaks during training
B) The same entity (customer, document) appearing in multiple splits
C) Data being exposed to unauthorized users
D) Model weights being shared between runs

### SR2 (from 0.4)
When comparing two distributions to detect drift, which metric measures the magnitude of the difference in practical terms?

A) P-value
B) Effect size
C) Standard deviation
D) Mean

---

## Answer key

| Q | Answer | Explanation |
|---|--------|-------------|
| 1 | B | Idempotent operations produce the same result when run multiple times |
| 2 | C | Checkpoint after batch is persisted ensures we don't skip data on retry |
| 3 | B | Exponential backoff prevents overwhelming struggling services |
| 4 | B | Jitter adds randomness to prevent synchronized retry storms |
| 5 | B | Resume from checkpoint position (450), re-processing lines 450-499 |
| 6 | B | Ingestion timestamps enable freshness checks and pipeline debugging |
| 7 | B | Checkpoint before persist = potential data loss on failure |
| 8 | A | Cursors are position markers, stored in checkpoint.last_position |
| 9 | C | 2^4=16, capped at max_delay of 10 |
| 10 | B | Thundering herd = many clients retrying at once after outage |
| SR1 | B | Group leakage = same entity in train and test |
| SR2 | B | Effect size measures practical significance, not just statistical |
