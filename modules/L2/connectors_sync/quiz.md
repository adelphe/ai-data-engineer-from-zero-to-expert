# Quiz: Connectors & Sync

## Question 1
Why is cursor-based pagination preferred over offset-based for sync operations?

A) Cursors are faster to compute
B) Cursors handle new/deleted items without skipping or duplicating
C) Offsets require more memory
D) Cursors are more secure

## Question 2
What happens if you don't track deletes during sync?

A) The sync fails
B) Deleted documents remain in your index forever
C) The API returns an error
D) Memory usage increases

## Question 3
Why should permissions be synced alongside content?

A) It's required by the API
B) To ensure access control stays consistent with the source
C) Permissions are part of the content
D) It makes the sync faster

## Question 4
What's the purpose of a checkpoint in incremental sync?

A) To verify data integrity
B) To enable resuming sync from where it left off
C) To track API rate limits
D) To encrypt the data

## Question 5
How does content hashing help with cross-source deduplication?

A) It makes documents smaller
B) Documents with identical content have identical hashes
C) It encrypts the content
D) It speeds up API calls

## Question 6
What should happen when a sync fails halfway through?

A) Start over from the beginning
B) Resume from the last checkpoint
C) Skip the failed documents
D) Delete all synced documents

## Question 7
Why is exponential backoff used for rate limit handling?

A) It's faster than linear backoff
B) It reduces load on the server while still retrying
C) It's required by HTTP standards
D) It uses less memory

## Question 8
What's the difference between polling and webhooks?

A) Polling is faster
B) Polling pulls changes; webhooks push notifications
C) Webhooks require more API calls
D) There is no difference

## Question 9
How would you handle a source that doesn't expose a change log API?

A) You can't do incremental sync
B) Store document hashes and compare on each full sync
C) Use webhooks instead
D) Sync more frequently

## Question 10
Why is permission change detection a security concern?

A) It affects API rate limits
B) Changed permissions might expose or restrict access to sensitive data
C) It makes sync slower
D) It increases storage costs

---

## Spaced Review Questions

### Question 11 (from Module 1.2)
How does the idempotency principle from module 1.2 apply to document sync?

A) Sync should produce the same result if run multiple times
B) Sync should run faster each time
C) Sync should use less memory
D) Sync should handle larger documents

### Question 12 (from Module 1.3)
How might PII detection from module 1.3 integrate with document sync?

A) PII detection replaces sync
B) Scan synced documents for PII before indexing
C) PII detection makes sync faster
D) They are unrelated

---

## Answers

1. **B** - Cursors maintain a stable position even when data changes
2. **B** - Without delete tracking, removed documents stay in your index
3. **B** - Permissions must stay in sync with the source for proper access control
4. **B** - Checkpoints enable resuming interrupted sync operations
5. **B** - Identical content produces identical hashes, enabling duplicate detection
6. **B** - Resume from checkpoint to avoid re-processing everything
7. **B** - Exponential backoff reduces server load while ensuring eventual retry
8. **B** - Polling is pull-based; webhooks are push-based notifications
9. **B** - Store hashes and compare to detect changes via full sync
10. **B** - Permission changes affect who can access potentially sensitive documents
11. **A** - Idempotent sync produces consistent results regardless of run count
12. **B** - Scan documents for PII during or after sync to protect sensitive data
