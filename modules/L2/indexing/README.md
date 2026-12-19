# 2.6 — Indexing & Retrieval

**Level:** L2 Intermediate | **Type:** Build | **Time:** 6–8 hours | **Prereqs:** 2.5 Embeddings
**Competencies:** C10 Vector indexing, C11 Hybrid search | **Foundations:** F1 Freshness

---

## Learning Objectives

By the end of this module you will be able to:

1. Implement brute-force kNN search from scratch to understand vector similarity
2. Use approximate nearest neighbor (ANN) indexes for scalable search
3. Combine vector and lexical search using Reciprocal Rank Fusion (RRF)
4. Apply metadata filters to restrict search to authorized documents
5. Handle upserts and deletes while maintaining index consistency

---

## The Problem

Northpeak's customer support team handles 2,000 tickets daily. Each ticket is compared against 50,000 help articles to suggest relevant solutions. At 50ms per comparison (brute-force kNN), searching takes **42 minutes per ticket** — by which point the customer has given up and called the phone line.

The team tried caching, but queries are too varied. They tried batching, but support SLAs require sub-second responses. The fundamental problem is **search latency at scale**.

Additionally, keyword search alone fails because:
- "My package didn't arrive" won't match "shipment delivery issue"
- "Return policy" matches dozens of irrelevant documents containing those words
- Rare terms like specific product SKUs don't have good embeddings

The solution combines **approximate vector search** (for semantic understanding) with **BM25 lexical search** (for exact terms) using **hybrid retrieval**.

---

## The Concept

### Vector Search: The Distance Problem

Vector search finds the most similar embeddings to a query. With d-dimensional vectors and n documents:

| Method | Time Complexity | Space | Exact? |
|--------|-----------------|-------|--------|
| Brute force | O(n × d) | O(n × d) | Yes |
| HNSW | O(log n) | O(n × d × M) | No |
| IVF | O(n/p + p) | O(n × d + k × d) | No |

Where M = edges per node, p = number of clusters to search.

### Similarity Metrics

```mermaid
flowchart LR
    subgraph Cosine["Cosine Similarity"]
        C1[Angle between vectors]
        C2[Range: -1 to 1]
        C3["sim(a,b) = a·b / (||a|| × ||b||)"]
    end

    subgraph L2["Euclidean Distance"]
        L1[Straight-line distance]
        L2[Range: 0 to ∞]
        L3["dist(a,b) = √Σ(ai - bi)²"]
    end

    subgraph Dot["Dot Product"]
        D1[Scaled cosine]
        D2[Range: -∞ to ∞]
        D3["dot(a,b) = Σ(ai × bi)"]
    end
```

For normalized embeddings, **cosine similarity = dot product**. This is why we normalize.

### HNSW: Hierarchical Navigable Small Worlds

HNSW builds a multi-layer graph where:
- Each layer is a "skip list" over the data
- Higher layers have fewer nodes, enabling fast navigation
- Search starts at the top and descends to find neighbors

```
Layer 2:  ●───────────●───────────●
          │           │           │
Layer 1:  ●──●──●──●──●──●──●──●──●
          │  │  │  │  │  │  │  │  │
Layer 0:  ●●●●●●●●●●●●●●●●●●●●●●●●●
```

Trade-offs:
- Build time: O(n × log n)
- Query time: O(log n)
- Memory: ~1.5-2x raw vectors
- Recall: 95-99% with proper tuning

### BM25: Best Matching 25

BM25 scores documents based on term frequency:

```
score(D, Q) = Σ IDF(qi) × f(qi, D) × (k1 + 1) / (f(qi, D) + k1 × (1 - b + b × |D|/avgdl))
```

Where:
- **IDF(qi)**: How rare is term qi across all documents?
- **f(qi, D)**: How often does qi appear in document D?
- **k1**: Saturation parameter (default 1.5)
- **b**: Length normalization (default 0.75)

BM25 excels at:
- Exact term matching ("SKU-12345")
- Rare but important terms
- Known-item search

### Hybrid Search with RRF

Reciprocal Rank Fusion combines multiple rankings:

```
RRF(d) = Σ 1 / (k + rank(d))
```

Where k = 60 (constant preventing top results from dominating).

```mermaid
flowchart LR
    Q[Query] --> V[Vector Search]
    Q --> B[BM25 Search]

    V --> RRF[RRF Fusion]
    B --> RRF

    RRF --> R[Combined Results]

    subgraph Example["RRF Example"]
        E1["Doc A: vector rank 1, BM25 rank 3"]
        E2["RRF = 1/(60+1) + 1/(60+3) = 0.0164 + 0.0159 = 0.032"]
    end
```

The α parameter controls the balance:
- α = 1.0: Vector only
- α = 0.0: BM25 only
- α = 0.5: Equal weight

---

## Build It

We'll build the `aide.index` package with brute-force search, BM25, and hybrid retrieval.

### Step 1: Brute-Force Index

Understanding exact search helps you debug approximate search later:

```python
# aide/index/brute_force.py
import numpy as np


class BruteForceIndex:
    """Exact nearest neighbor search."""

    def __init__(self, dimension: int, metric: str = "cosine"):
        self._dimension = dimension
        self._metric = metric
        self._embeddings: np.ndarray | None = None
        self._ids: list[str] = []
        self._metadata: list[dict] = []

    def add(self, embeddings: np.ndarray, ids: list[str], metadata: list[dict] | None = None):
        # Normalize for cosine similarity
        if self._metric == "cosine":
            norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
            embeddings = embeddings / np.maximum(norms, 1e-10)

        if self._embeddings is None:
            self._embeddings = embeddings
        else:
            self._embeddings = np.vstack([self._embeddings, embeddings])

        self._ids.extend(ids)
        self._metadata.extend(metadata or [{} for _ in ids])

    def search(self, query: np.ndarray, k: int = 10, filters: dict | None = None):
        # Normalize query
        query = query / np.maximum(np.linalg.norm(query), 1e-10)

        # Compute all similarities (dot product of normalized = cosine)
        scores = (self._embeddings @ query.T).flatten()

        # Apply filters
        if filters:
            for i, meta in enumerate(self._metadata):
                if not all(meta.get(k) == v for k, v in filters.items()):
                    scores[i] = -np.inf

        # Return top-k
        top_k = np.argsort(scores)[::-1][:k]
        return [(self._ids[i], float(scores[i])) for i in top_k if scores[i] > -np.inf]
```

### Step 2: Hybrid Retriever with RRF

Combine vector and BM25 results:

```python
# aide/index/hybrid.py
class HybridRetriever:
    def __init__(self, vector_index, bm25_index, alpha: float = 0.5, rrf_k: int = 60):
        self.vector_index = vector_index
        self.bm25_index = bm25_index
        self.alpha = alpha
        self.rrf_k = rrf_k

    def search(self, query_embedding, query_text, k: int = 10, filters: dict | None = None):
        # Get results from both indexes (fetch more for better fusion)
        vector_results = self.vector_index.search(query_embedding, k=k * 3, filters=filters)
        bm25_results = self.bm25_index.search(query_text, k=k * 3, filters=filters)

        # Combine with RRF
        scores = {}
        for rank, (id_, _) in enumerate(vector_results):
            scores[id_] = scores.get(id_, 0) + self.alpha / (self.rrf_k + rank + 1)

        for rank, (id_, _) in enumerate(bm25_results):
            scores[id_] = scores.get(id_, 0) + (1 - self.alpha) / (self.rrf_k + rank + 1)

        # Sort and return top-k
        sorted_ids = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)[:k]
        return [(id_, scores[id_]) for id_ in sorted_ids]
```

### Step 3: Upserts and Deletes

Maintaining consistency when documents change:

```python
def upsert(self, chunks: list[Chunk]):
    """Update or insert chunks."""
    # Find existing IDs
    existing = [c.id for c in chunks if c.id in self._chunks]

    # Delete old versions
    if existing:
        self.delete(existing)

    # Add new versions
    self.add(chunks)


def delete(self, chunk_ids: list[str]) -> int:
    """Delete chunks from both indexes."""
    deleted = 0
    for chunk_id in chunk_ids:
        if chunk_id in self._chunks:
            del self._chunks[chunk_id]
            deleted += 1

    self.vector_index.delete(chunk_ids)
    self.bm25_index.delete(chunk_ids)

    return deleted
```

---

## Use It

Index Northpeak's help articles and search:

```python
from aide.index import HybridRetriever, BruteForceIndex, BM25Index, Chunk
from aide.embed import HashingEmbedder

# Create indexes
vector_index = BruteForceIndex(dimension=384)
bm25_index = BM25Index()
retriever = HybridRetriever(vector_index, bm25_index, alpha=0.5)

# Create embedder
embedder = HashingEmbedder(dimension=384)

# Index documents
chunks = [
    Chunk(id="article-1", text="How to return an item within 30 days", source_doc="returns.md"),
    Chunk(id="article-2", text="Shipping and delivery times for orders", source_doc="shipping.md"),
    # ... more chunks
]

# Embed chunks
for chunk in chunks:
    chunk.embedding = embedder.embed_single(chunk.text)

retriever.add(chunks)

# Search
query_text = "return policy"
query_embedding = embedder.embed_single(query_text)

results = retriever.search(query_embedding, query_text, k=5)
for result in results:
    print(f"{result.chunk_id}: {result.score:.4f}")
    print(f"  {result.text[:80]}...")
```

---

## In Industry

### Production Vector Databases

Teams use managed vector databases instead of building from scratch:

**Pinecone** (managed):
```python
import pinecone

pinecone.init(api_key="...")
index = pinecone.Index("northpeak-articles")

# Upsert
index.upsert(
    vectors=[
        {"id": "article-1", "values": embedding.tolist(), "metadata": {"source": "returns.md"}}
    ]
)

# Query with filter
results = index.query(
    vector=query_embedding.tolist(),
    top_k=10,
    filter={"source": {"$eq": "returns.md"}},
    include_metadata=True,
)
```

**pgvector** (PostgreSQL extension):
```sql
-- Enable extension
CREATE EXTENSION vector;

-- Create table with vector column
CREATE TABLE articles (
    id TEXT PRIMARY KEY,
    content TEXT,
    embedding vector(384),
    source TEXT
);

-- Create HNSW index
CREATE INDEX ON articles USING hnsw (embedding vector_cosine_ops);

-- Search with filter
SELECT id, content, 1 - (embedding <=> $1::vector) AS similarity
FROM articles
WHERE source = 'returns.md'
ORDER BY embedding <=> $1::vector
LIMIT 10;
```

**LanceDB** (embedded, used in this course):
```python
import lancedb
from lancedb.embeddings import get_registry

db = lancedb.connect("northpeak.lance")

# Create table with embeddings
table = db.create_table("articles", data=[{"id": "article-1", "text": "...", "vector": embedding}])

# Search
results = table.search(query_embedding).limit(10).to_list()
```

---

## Ship It

This module adds `aide.index` to the toolkit:

```
aide/
└── index/
    ├── __init__.py      # Package exports
    ├── base.py          # Chunk, SearchResult, VectorIndex protocol
    ├── brute_force.py   # Reference exact-search implementation
    ├── bm25.py          # BM25 lexical search
    └── hybrid.py        # HybridRetriever with RRF
```

Future modules build on this:
- **2.7 Context & RAG**: Use retriever in RAG pipeline
- **3.1 Evaluation**: Measure recall and precision
- **4.2 Vector Scale**: Replace BruteForceIndex with FAISS/HNSW

---

## Failure Modes & Debugging

### Poor recall on semantic queries (F1)

**Symptom**: Relevant documents not returned; exact matches work but paraphrases don't

**Cause**: Embeddings don't capture semantics; model not fine-tuned for domain

**Detection**: Compare brute-force results with ANN results; check embedding quality

**Fix**: Try different embedding models; consider fine-tuning; verify vectors are normalized

**Foundation broken**: F1 (Freshness) — if embeddings are stale or from wrong model

### BM25 dominates hybrid results

**Symptom**: Results favor exact term matches over semantic similarity

**Cause**: Alpha too low; BM25 scores much higher than vector scores

**Detection**: Log individual index scores before fusion

**Fix**: Adjust alpha; normalize scores before fusion; increase rrf_k

**Foundation broken**: F1 — retrieval quality affects freshness of information

### Deleted documents still appearing (F1)

**Symptom**: Search returns documents that were deleted

**Cause**: Delete not propagated to all indexes; async replication lag

**Detection**: Query for specific deleted ID; check all index counts

**Fix**: Ensure delete() updates all indexes; add consistency check

**Foundation broken**: F1 (Freshness) — stale documents in index

---

## Going Deeper

### Approximate vs Exact Trade-offs

| Scenario | Recommendation |
|----------|----------------|
| < 10K documents | Brute force (simplest) |
| 10K - 1M documents | HNSW with LanceDB |
| > 1M documents | FAISS IVF + PQ, or managed service |
| Strict recall requirements | Brute force or high ef_search |
| Low latency requirements | Tune index parameters; use ANN |

### Tuning HNSW Parameters

- **M**: Edges per node (16-64). Higher = better recall, more memory
- **ef_construction**: Build quality (100-500). Higher = better index, slower build
- **ef_search**: Query quality (50-200). Higher = better recall, slower query

### Filtered Search Strategies

1. **Pre-filter**: Apply filter, then search filtered subset
2. **Post-filter**: Search all, then filter results (may return < k)
3. **Filter-aware ANN**: Build filter into graph (specialized indexes)

For small filter selectivity (< 1%), pre-filter is fastest.

---

## Lab

See [LAB.md](./LAB.md) for the hands-on exercise.

**Commands**:
- `make lab M=2.6` — Run lab tests
- `make grade M=2.6` — Grade your solution
- `make hint M=2.6 N=1` — Get a hint (tier 1-3)
- `make checkpoint M=2.6` — Install reference code

---

## Exercises

See [exercises.md](./exercises.md) for additional practice.

---

## Check Yourself

See [quiz.md](./quiz.md) for self-assessment questions.

---

## Key Terms

| Term | What people say | Precise definition |
|------|-----------------|-------------------|
| **kNN** | "K nearest neighbors", "similarity search" | Finding the k vectors closest to a query in embedding space |
| **HNSW** | "Hierarchical index", "graph-based ANN" | Approximate nearest neighbor algorithm using navigable small-world graphs |
| **BM25** | "Keyword search", "lexical matching" | Probabilistic ranking function based on term frequency and document length |
| **RRF** | "Rank fusion", "hybrid combination" | Reciprocal Rank Fusion — method for combining ranked lists from multiple sources |

---

## Further Reading

1. [HNSW Paper](https://arxiv.org/abs/1603.09320) — Malkov & Yashunin's original paper
2. [BM25 Explained](https://www.elastic.co/blog/practical-bm25-part-2-the-bm25-algorithm-and-its-variables) — Elasticsearch blog on BM25
3. [LanceDB Documentation](https://lancedb.github.io/lancedb/) — Embedded vector database
4. [Pinecone Learning Center](https://www.pinecone.io/learn/) — Vector search concepts
5. [pgvector GitHub](https://github.com/pgvector/pgvector) — PostgreSQL vector extension
