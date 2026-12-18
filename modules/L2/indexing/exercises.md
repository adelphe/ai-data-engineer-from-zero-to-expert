# Exercises — Module 2.6

These exercises reinforce indexing and retrieval concepts.

---

## Exercise 1: Similarity Metrics (Easy)

Given two vectors:
- a = [1, 0, 0, 0]
- b = [0.6, 0.8, 0, 0]

Calculate:
1. Cosine similarity
2. Euclidean distance (L2)
3. Dot product

<details>
<summary>Solution</summary>

1. **Cosine similarity**:
   - ||a|| = 1, ||b|| = 1 (√(0.36 + 0.64))
   - cos(a,b) = (a·b) / (||a|| × ||b||) = 0.6 / 1 = 0.6

2. **Euclidean distance**:
   - L2 = √((1-0.6)² + (0-0.8)²) = √(0.16 + 0.64) = √0.8 ≈ 0.894

3. **Dot product**:
   - a·b = 1×0.6 + 0×0.8 = 0.6

</details>

---

## Exercise 2: RRF Calculation (Medium)

Document D appears at:
- Rank 2 in vector search
- Rank 5 in BM25 search

With alpha=0.7 and k=60, what is D's RRF score?

<details>
<summary>Solution</summary>

```
RRF(D) = alpha × 1/(k + rank_v + 1) + (1-alpha) × 1/(k + rank_b + 1)
       = 0.7 × 1/(60 + 2 + 1) + 0.3 × 1/(60 + 5 + 1)
       = 0.7 × 1/63 + 0.3 × 1/66
       = 0.7 × 0.0159 + 0.3 × 0.0152
       = 0.0111 + 0.0046
       = 0.0157
```

</details>

---

## Exercise 3: Filter Design (Medium)

Design metadata schemas for these filter requirements:

1. Search only documents the user has access to
2. Search only documents from the last 7 days
3. Search only documents from specific departments

<details>
<summary>Solution</summary>

```python
# 1. Access control filter
metadata = {
    "permissions": ["user_123", "group_engineering"],  # list of allowed principals
    # or
    "public": False,
    "owner": "user_123",
}
# Filter: {"permissions": user_id} or {"public": True}

# 2. Time-based filter
metadata = {
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-16T14:00:00Z",
}
# Filter implemented in search logic (not simple equality)

# 3. Department filter
metadata = {
    "department": "engineering",
    "subdepartment": "platform",
}
# Filter: {"department": "engineering"}
```

</details>

---

## Exercise 4: Recall Analysis (Hard)

You have:
- Brute-force recall@10 = 100% (by definition)
- HNSW recall@10 = 92%
- BM25 recall@10 = 65%
- Hybrid (α=0.5) recall@10 = 95%

Answer:
1. Why is HNSW recall not 100%?
2. Why might hybrid recall be higher than HNSW alone?
3. How would you improve hybrid recall further?

<details>
<summary>Solution</summary>

1. **HNSW not 100%**: HNSW is an approximate algorithm. It navigates a graph and may miss some neighbors due to:
   - Limited edges per node (M parameter)
   - Greedy search not exploring all paths
   - Trade-off between speed and recall

2. **Hybrid > HNSW**: BM25 catches documents that:
   - Have exact term matches that embeddings miss
   - Contain rare terms with weak embedding signal
   - Combining rankings surfaces documents missed by either alone

3. **Improving hybrid recall**:
   - Increase fetch_k (search more candidates before fusion)
   - Try different alpha values
   - Use score normalization before fusion
   - Increase HNSW ef_search parameter
   - Add more retrieval signals (metadata boost, freshness)

</details>

---

## Solutions

Work through each exercise before checking solutions!
