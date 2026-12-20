# Exercises — Module 1.2

## Exercise 1: Checkpoint analysis (Beginner)

Given this checkpoint file:

```json
{
  "source_id": "orders_api",
  "last_position": "cursor_abc123",
  "last_timestamp": "2024-01-15T10:30:00",
  "records_processed": 45000,
  "last_updated": "2024-01-15T10:35:00",
  "metadata": {"page_size": 100}
}
```

Answer:
1. How many records have been successfully ingested?
2. What would the ingester use to request the next page?
3. If the source has 50,000 total records, how many remain?
4. What does `last_timestamp` tell you about freshness?

## Exercise 2: Backoff calculation (Beginner)

Given a RetryConfig with:
- `base_delay = 2.0`
- `max_delay = 30.0`
- `exponential_base = 2.0`
- `jitter = False`

Calculate the delay for attempts 0, 1, 2, 3, 4, and 5.

## Exercise 3: Idempotency design (Intermediate)

Your pipeline ingests from an API that returns records like:

```json
{"id": "ord-123", "total": 99.50, "status": "shipped"}
```

Design an idempotent write strategy. Consider:
1. What key would you use for deduplication?
2. How would you handle updates to existing records?
3. What happens if the same record appears with different values?

## Exercise 4: Checkpoint recovery scenarios (Advanced)

For each scenario, describe what should happen when the pipeline restarts:

1. **Crash after checkpoint, before write**: Checkpoint says position 500, but output file only has 400 records.

2. **Crash after write, before checkpoint**: Output has 600 records, checkpoint says position 500.

3. **Source file truncated**: Checkpoint says position 1000, but source file now only has 800 lines.

4. **Source file replaced**: Same filename, completely different content, checkpoint exists.
