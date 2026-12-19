# Quiz — Module 0.5

## Concept Questions (8)

### Q1: What is a token?

A) A unique identifier for each document in a corpus
B) A unit of text processed by a language model, typically a word or subword
C) A mathematical operation used in embedding calculation
D) A security credential for API authentication

<details>
<summary>Answer</summary>
B) A token is a unit of text processed by a language model. Most tokenizers split text into words or subwords (e.g., "shipping" → "ship" + "ping").
</details>

---

### Q2: What does an embedding represent?

A) The position of a word in a sentence
B) A compressed version of a document for storage
C) A numerical vector encoding the semantic meaning of text
D) The frequency of words in a corpus

<details>
<summary>Answer</summary>
C) An embedding is a fixed-size numerical vector that encodes the semantic meaning of text. Similar texts have similar embeddings.
</details>

---

### Q3: What is the range of cosine similarity?

A) 0 to 1
B) -1 to 1
C) 0 to infinity
D) -infinity to infinity

<details>
<summary>Answer</summary>
B) Cosine similarity ranges from -1 (opposite directions) to 1 (same direction), with 0 indicating perpendicular (unrelated) vectors.
</details>

---

### Q4: Why might two semantically similar sentences have low similarity when using HashingEmbedder?

A) The embedder is broken
B) HashingEmbedder doesn't capture real semantic meaning—it's deterministic but not meaningful
C) The sentences are too long
D) The dimension is too small

<details>
<summary>Answer</summary>
B) HashingEmbedder creates deterministic embeddings using hashing, not neural networks. It doesn't capture semantic meaning—it's designed for reproducible testing, not production similarity search.
</details>

---

### Q5: What happens when you embed an empty string?

A) An error is raised
B) A zero vector is returned
C) A valid embedding vector is returned (garbage in, confident garbage out)
D) The embedder crashes

<details>
<summary>Answer</summary>
C) Most embedders will produce a valid-looking embedding for empty strings. This is "garbage in, confident garbage out"—the system doesn't validate input quality.
</details>

---

### Q6: In RAG systems, what is the purpose of retrieval?

A) To train the language model
B) To find relevant documents to provide as context for the LLM
C) To delete outdated information
D) To compress the user's query

<details>
<summary>Answer</summary>
B) Retrieval finds relevant documents from a corpus to provide as context to the LLM. This grounds the LLM's responses in specific, retrieved information.
</details>

---

### Q7: Why does foundation F5 (Lineage) matter for embeddings?

A) To track which model produced which embeddings
B) To speed up embedding generation
C) To reduce storage costs
D) To enable multiple languages

<details>
<summary>Answer</summary>
A) Different embedding models produce incompatible vectors. Lineage tracking ensures you know which model created each embedding so you can compare embeddings computed by the same model.
</details>

---

### Q8: What is the main advantage of normalized embeddings?

A) They use less memory
B) Dot product equals cosine similarity, making similarity calculation faster
C) They work better for non-English text
D) They can represent more concepts

<details>
<summary>Answer</summary>
B) When embeddings are normalized to unit length, the dot product equals cosine similarity. This simplifies and speeds up similarity calculations.
</details>

---

## Spaced Review Questions (2)

### R1: (From Module 0.3) What is the difference between lazy and eager evaluation in Polars?

<details>
<summary>Answer</summary>
Lazy evaluation (using `lazy()`) builds a query plan without executing it, allowing the query optimizer to reorder operations, eliminate redundant work, and process data more efficiently. Eager evaluation executes operations immediately. Lazy evaluation is preferred for complex queries as it can significantly improve performance.
</details>

---

### R2: (From Module 0.4) Why is effect size important alongside p-value?

<details>
<summary>Answer</summary>
Statistical significance (p-value) tells you if a difference is likely real, but not if it matters. With large sample sizes, even tiny differences become "significant." Effect size (like Cohen's d) measures the magnitude of the difference. A statistically significant result with negligible effect size isn't worth acting on.
</details>
