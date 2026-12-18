# Quiz — Module 2.6

Answer these questions to check your understanding.

---

## Questions

### 1. Vector Similarity

What does cosine similarity measure?

- A) The length difference between two vectors
- B) The angle between two vectors
- C) The sum of two vectors
- D) The distance in Euclidean space

<details>
<summary>Answer</summary>

**B) The angle between two vectors**

Cosine similarity ranges from -1 (opposite) to 1 (identical direction), regardless of magnitude.

</details>

---

### 2. Approximate Search

Why use approximate nearest neighbor (ANN) search instead of brute force?

- A) ANN gives better results
- B) Brute force doesn't work with embeddings
- C) ANN is faster at scale (O(log n) vs O(n))
- D) ANN uses less memory

<details>
<summary>Answer</summary>

**C) ANN is faster at scale (O(log n) vs O(n))**

For 1 million vectors, brute force requires comparing all 1M. HNSW only visits ~log(1M) ≈ 20 nodes.

</details>

---

### 3. BM25

What does BM25's IDF component measure?

- A) How often a term appears in a document
- B) How rare a term is across all documents
- C) The length of a document
- D) The frequency of queries

<details>
<summary>Answer</summary>

**B) How rare a term is across all documents**

IDF (Inverse Document Frequency) gives higher weight to terms that appear in fewer documents.

</details>

---

### 4. Hybrid Search

Why combine vector and BM25 search?

- A) To reduce computational cost
- B) Because vector search can miss exact matches, BM25 misses semantic matches
- C) To increase index size
- D) Because one is always better than the other

<details>
<summary>Answer</summary>

**B) Because vector search can miss exact matches, BM25 misses semantic matches**

Hybrid search gets the best of both: semantic understanding from vectors, exact matching from BM25.

</details>

---

### 5. RRF Formula

In RRF with k=60, what is the score contribution from a document ranked #1?

- A) 1/60
- B) 1/61
- C) 1/62
- D) 1

<details>
<summary>Answer</summary>

**C) 1/62**

RRF score = 1/(k + rank + 1) = 1/(60 + 1 + 1) = 1/62 ≈ 0.016

</details>

---

### 6. Delete Consistency

What must happen when a document is deleted from a hybrid retriever?

- A) Only the vector index needs updating
- B) Both vector and BM25 indexes must remove it
- C) The document is marked as deleted but kept
- D) Only the BM25 index needs updating

<details>
<summary>Answer</summary>

**B) Both vector and BM25 indexes must remove it**

Inconsistent deletes cause deleted documents to appear in search results.

</details>

---

### 7. Metadata Filters

When should filters be applied in search?

- A) After retrieving all results
- B) Before the search (pre-filter) or after scoring (post-filter)
- C) Only in the BM25 index
- D) Filters are not supported in vector search

<details>
<summary>Answer</summary>

**B) Before the search (pre-filter) or after scoring (post-filter)**

Pre-filter is more efficient for small result sets; post-filter ensures k results but may need to fetch more.

</details>

---

### 8. Normalization

Why normalize embeddings before indexing?

- A) To reduce storage size
- B) So dot product equals cosine similarity
- C) To improve BM25 scores
- D) Normalization is not recommended

<details>
<summary>Answer</summary>

**B) So dot product equals cosine similarity**

For unit vectors, a·b = cos(θ). Dot product is faster than computing full cosine.

</details>

---

## Spaced Review

### SR1: From Module 2.5 (Embeddings)

What determines if two chunks have similar embeddings?

<details>
<summary>Answer</summary>

The embedding model determines similarity. Similar embeddings mean the model learned that the texts have similar:
- Meaning (semantic similarity)
- Context (how words are used)
- Domain (trained on relevant data)

Poor embeddings (wrong model, missing domain) produce poor search results regardless of index quality.

</details>

---

### SR2: Looking Ahead

In module 3.1, you'll evaluate retrieval quality using metrics like Recall@k. How would you measure if your hybrid retriever is better than vector-only?

<details>
<summary>Answer</summary>

Compare metrics on a test set with known relevant documents:

1. **Recall@k**: What % of relevant docs appear in top k?
2. **MRR** (Mean Reciprocal Rank): How high is the first relevant doc?
3. **NDCG**: Does ranking match relevance grades?

Run both retrievers on the same queries, compare metrics. If hybrid has higher recall@10 on queries with exact terms (like SKUs), it's adding value.

Module 3.1 covers this in detail.

</details>
