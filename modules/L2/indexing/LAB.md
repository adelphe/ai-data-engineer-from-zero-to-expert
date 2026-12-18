# Lab 2.6 — Building a Hybrid Retriever

## Context

Northpeak's support team needs fast, accurate search across 50,000 help articles. The current brute-force search takes too long, and pure keyword search misses semantic matches.

Your task is to build a hybrid retriever that combines:
- **Vector search** for semantic similarity
- **BM25 search** for exact term matching
- **RRF fusion** for combining results

The system must also support:
- Metadata filtering (search only within certain sources)
- Deletes (remove outdated articles)
- Consistency (deleted docs don't appear in results)

## Tasks

### Task 1: Implement BruteForceIndex

Complete the `BruteForceIndex` class in the starter code. The index should:
- Store embeddings, IDs, and metadata
- Normalize vectors for cosine similarity
- Support search with optional metadata filters
- Support delete by ID

### Task 2: Implement BM25Index

Complete the `BM25Index` class. The index should:
- Tokenize text using whitespace split
- Use the rank_bm25 library for scoring
- Support search with optional filters
- Support delete by ID

### Task 3: Implement HybridRetriever

Complete the `HybridRetriever` class with:
- `add(chunks)` — Add chunks to both indexes
- `search(query_embedding, query_text, k, filters)` — Hybrid search with RRF
- `delete(chunk_ids)` — Remove from both indexes
- `upsert(chunks)` — Update or insert

### Task 4: Verify Consistency

Write tests that verify:
- Deleted documents don't appear in search results
- Upserts replace old versions
- Filters correctly restrict results

---

## Acceptance Criteria

| Criterion | Test | Points |
|-----------|------|--------|
| BruteForceIndex returns correct top-k | `test_brute_force_search` | 15 |
| BruteForceIndex applies filters | `test_brute_force_filters` | 10 |
| BM25Index returns relevant results | `test_bm25_search` | 10 |
| HybridRetriever combines results | `test_hybrid_search` | 15 |
| RRF fusion is correct | `test_rrf_fusion` | 15 |
| Delete removes from both indexes | `test_delete_consistency` | 15 |
| Upsert replaces existing | `test_upsert` | 10 |
| Filters work in hybrid search | `test_hybrid_filters` | 10 |

**Total: 100 points**

---

## How to Run

```bash
# Run all lab tests
make lab M=2.6

# Run with verbose output
uv run pytest modules/L2/indexing/lab/tests/ -v

# Run a specific test
uv run pytest modules/L2/indexing/lab/tests/test_retrieval.py::test_hybrid_search -v
```

---

## Common Errors and What They Mean

### `IndexError: index out of bounds`

**Meaning**: Array indexing error, usually from empty results or mismatched lengths.

**Fix**: Check for empty arrays before indexing; ensure IDs and embeddings have same length.

### `ValueError: shapes (100,) and (384,) not aligned`

**Meaning**: Matrix multiplication shape mismatch.

**Fix**: Ensure query is shape (1, dim) or (dim,) and embeddings are (n, dim).

### `KeyError: 'chunk-id'`

**Meaning**: Trying to access a chunk that doesn't exist in the retriever's storage.

**Fix**: Check that chunks are added before searching; verify chunk IDs are correct.

---

## Stretch Goals (Ungraded)

1. **Score normalization**: Normalize vector and BM25 scores before fusion
2. **Batch search**: Support searching multiple queries at once
3. **LanceDB**: Replace BruteForceIndex with LanceDB for persistence
4. **Recall measurement**: Compare hybrid recall vs individual index recall
