# Quiz — G1: Clean Training Set

## Questions

### 1. What is data leakage in the context of ML datasets?

a) When data is lost during transfer between systems
b) When information from outside the training distribution contaminates the model
c) When database connections are not properly closed
d) When PII is exposed to unauthorized users

<details>
<summary>Answer</summary>
b) When information from outside the training distribution contaminates the model

Data leakage occurs when information that wouldn't be available in production "leaks" into the training process. Common examples include the same customer appearing in both train and test sets, or using future data to predict past events.
</details>

### 2. Why is group-based splitting important for ticket classification?

a) It ensures equal number of tickets per category
b) It prevents the same customer's tickets from appearing in multiple splits
c) It reduces the total dataset size
d) It automatically handles class imbalance

<details>
<summary>Answer</summary>
b) It prevents the same customer's tickets from appearing in multiple splits

If the same customer appears in both training and test sets, the model might learn customer-specific patterns (like writing style) instead of general classification features. Group-based splitting ensures all tickets from each customer stay in one split.
</details>

### 3. What does "fail closed" mean in the context of a quality gate?

a) The gate returns detailed error messages when it fails
b) The gate blocks data from proceeding when validation fails
c) The gate closes database connections after checking
d) The gate logs failures but allows data to pass

<details>
<summary>Answer</summary>
b) The gate blocks data from proceeding when validation fails

"Fail closed" is a safety principle: when in doubt, block rather than allow. For data quality, this means blocking batches that fail validation rather than letting potentially bad data contaminate downstream systems.
</details>

### 4. Why do we redact PII before creating training datasets?

a) To reduce file size
b) To prevent models from memorizing and potentially leaking sensitive information
c) To improve model accuracy
d) To speed up training

<details>
<summary>Answer</summary>
b) To prevent models from memorizing and potentially leaking sensitive information

ML models can memorize training data, including PII. If a model is trained on data containing email addresses, it might generate or reveal those emails in its outputs. Redacting PII protects customer privacy and helps comply with regulations like GDPR.
</details>

### 5. What is the purpose of content-addressed storage?

a) To search for data by its content
b) To ensure the same content always produces the same identifier
c) To compress data more efficiently
d) To encrypt sensitive content

<details>
<summary>Answer</summary>
b) To ensure the same content always produces the same identifier

Content-addressed storage uses cryptographic hashes as identifiers. This provides immutability (content can't change without changing the hash), deduplication (identical content stored once), and verification (any corruption is detected).
</details>

### 6. What information should a dataset card include?

a) Only the number of rows and columns
b) Documentation of source, limitations, intended use, and known biases
c) Just the schema definition
d) The code used to generate the dataset

<details>
<summary>Answer</summary>
b) Documentation of source, limitations, intended use, and known biases

Dataset cards (following the pattern from "Datasheets for Datasets") document context that future users need: where the data came from, what it should and shouldn't be used for, known limitations, and potential biases. This prevents misuse and helps users make informed decisions.
</details>

### 7. Why sort by `updated_at` before deduplicating tickets?

a) To improve performance
b) To ensure we keep the most recent version when duplicates exist
c) To maintain chronological order in the output
d) To detect duplicates more accurately

<details>
<summary>Answer</summary>
b) To ensure we keep the most recent version when duplicates exist

When duplicate IDs exist (same ticket exported twice), we want to keep the version with the most recent information. Sorting descending by `updated_at` puts the newest record first, and deduplication keeps the first occurrence.
</details>

### 8. What does the `LeakageFreeSplitter` validate after splitting?

a) That file sizes are equal across splits
b) That no group (e.g., customer) appears in multiple splits
c) That each split has the same schema
d) That dates are formatted correctly

<details>
<summary>Answer</summary>
b) That no group (e.g., customer) appears in multiple splits

The splitter's `validate_no_leakage()` method checks that the group column values (like customer_id) don't overlap between splits. If the same customer appears in train and test, the model could memorize customer-specific patterns.
</details>

---

## Spaced Review Questions

### From Module 1.2 (Ingestion):

9. What is the purpose of a checkpoint in an ingestion pipeline?

a) To improve data quality
b) To enable resumption after failures without reprocessing all data
c) To validate schema compatibility
d) To compress data during transfer

<details>
<summary>Answer</summary>
b) To enable resumption after failures without reprocessing all data

Checkpoints record the pipeline's progress (e.g., which lines or records have been processed). If the pipeline crashes, it can resume from the checkpoint rather than starting over. This is essential for large datasets and production reliability.
</details>

### From Module 1.4 (Data Quality):

10. What is the difference between a quality gate that "blocks" vs one that "warns"?

a) Blocking is faster than warning
b) Blocking stops the pipeline; warning logs but continues
c) Warning is for production; blocking is for testing
d) There is no difference in behavior

<details>
<summary>Answer</summary>
b) Blocking stops the pipeline; warning logs but continues

The `FailAction` determines what happens when checks fail. `BLOCK` stops the pipeline and prevents bad data from proceeding. `WARN` logs the issues but allows data to continue. For ML training data, blocking is usually preferred to prevent silent quality degradation.
</details>
