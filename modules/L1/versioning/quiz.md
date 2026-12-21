# Quiz — Module 1.5

## Concept Questions

### 1. What guarantees does content-addressed storage provide?

A) Files are compressed automatically
B) Same content always produces the same identifier (hash)
C) Files are encrypted for security
D) Storage is distributed across multiple servers

### 2. Why is content-addressed storage useful for data versioning?

A) It makes files smaller
B) It enables deduplication and verifies data integrity
C) It speeds up network transfers
D) It provides access control

### 3. What is a "snapshot" in content-addressed storage?

A) A compressed backup of all files
B) A capture of directory state at a point in time
C) A photograph of the server
D) A copy of files to a remote server

### 4. What does "time travel" mean in the context of Iceberg tables?

A) Predicting future data values
B) Querying data as it existed at a previous snapshot
C) Sending data back in time
D) Accelerating query execution

### 5. What is schema evolution in Iceberg?

A) Automatically generating better schemas
B) Modifying table structure without rewriting data files
C) Converting between different file formats
D) Optimizing queries by changing indexes

### 6. When you add a column via schema evolution, what value do existing rows have?

A) Zero
B) Empty string
C) NULL
D) Default value from schema

### 7. What does the `diff()` function return when comparing two snapshots?

A) A merged dataset
B) A list of changes (added, deleted, modified files)
C) A score indicating similarity
D) The older of the two snapshots

### 8. Why is lineage tracking important for AI/ML systems (F5)?

A) It makes models more accurate
B) It allows tracing data origins for debugging and compliance
C) It speeds up training
D) It reduces storage costs

## Scenario Questions

### 9. Your model suddenly performs worse after a data refresh. You have versioned data. What's your first step?

A) Delete the model and start over
B) Diff the old and new data versions to identify what changed
C) Increase the model's learning rate
D) Switch to a different ML framework

### 10. You need to comply with GDPR and show which version of a customer's data was used for a specific decision. Which feature helps most?

A) Data compression
B) Time travel queries with snapshot IDs
C) Schema evolution
D) Garbage collection

## Spaced Review (from earlier modules)

### 11. (From 1.4) What does "fail closed" mean for a quality gate?

A) The gate accepts all data when it fails
B) The gate blocks all data when it fails
C) The gate ignores the check when it fails
D) The gate sends an alert when it fails

### 12. (From 1.1) What is "group leakage" in ML training data?

A) Memory leak in the training process
B) Same entity appearing in multiple splits (train/val/test)
C) Data being accessed by unauthorized users
D) Missing values in group columns

---

## Answers

1. **B** - Same content always produces the same identifier (hash). This is the fundamental property of content-addressed storage.

2. **B** - It enables deduplication and verifies data integrity. The hash serves as both identifier and checksum.

3. **B** - A capture of directory state at a point in time. The snapshot records all files and their content hashes.

4. **B** - Querying data as it existed at a previous snapshot. Iceberg maintains history and allows reading any past version.

5. **B** - Modifying table structure without rewriting data files. This is a metadata-only operation in Iceberg.

6. **C** - NULL. When a column is added, existing rows have no value for it, represented as NULL.

7. **B** - A list of changes (added, deleted, modified files). The diff compares file lists and hashes between snapshots.

8. **B** - It allows tracing data origins for debugging and compliance. F5 (Lineage) is about knowing where data came from.

9. **B** - Diff the old and new data versions to identify what changed. This is the first diagnostic step.

10. **B** - Time travel queries with snapshot IDs. You can retrieve exactly the data version used for a decision.

11. **B** - The gate blocks all data when it fails. Fail closed means deny by default on error.

12. **B** - Same entity appearing in multiple splits. This causes the model to memorize rather than generalize.
