# Module 2.5: Embeddings

**Competency:** E-EMB-1 (Embedding pipelines), E-EMB-2 (Model versioning)

## Learning Objectives

After completing this module, you will be able to:
1. Understand how embedding models convert text to vectors
2. Implement efficient batching for large embedding jobs
3. Build a caching layer with content-aware invalidation
4. Apply model versioning to manage embedding updates
5. Re-embed only changed content to minimize compute costs

## Why Embeddings Matter

Embeddings are dense vector representations that capture semantic meaning. Unlike keyword search, embeddings enable finding documents that are conceptually similar even when they share no exact words.

```
"The cat sat on the mat"  →  [0.12, -0.34, 0.56, ...]  (384 dimensions)
"A feline rested on a rug" →  [0.11, -0.32, 0.58, ...]  (similar vector!)
```

The distance between embedding vectors indicates semantic similarity. Documents with similar meanings cluster together in vector space.

## Core Concepts

### 1. Embedding Models

Embedding models encode text into fixed-dimension vectors. Key properties:

| Property | Description | Typical Values |
|----------|-------------|----------------|
| **Dimension** | Vector length | 384 (MiniLM), 768 (BERT), 1536 (OpenAI) |
| **Normalization** | Unit length vectors | Enables cosine similarity via dot product |
| **Context window** | Max input tokens | 256-8192 tokens |
| **Multilingual** | Language support | Single or 100+ languages |

```python
from aide.embed import HashingEmbedder

embedder = HashingEmbedder(dimension=384, normalize=True)
embedding = embedder.embed_single("Hello world")
# Shape: (384,), normalized to unit length
```

### 2. Batching for Efficiency

Embedding one text at a time wastes compute. Batching groups texts to maximize throughput:

```python
from aide.embed import BatchingEmbedder, HashingEmbedder

base = HashingEmbedder(dimension=384)
embedder = BatchingEmbedder(base, batch_size=32)

# Embeds 1000 texts in 32 batches instead of 1000 API calls
texts = ["document " + str(i) for i in range(1000)]
embeddings = embedder.embed(texts)
```

**Why batch?**
- API calls have overhead (network latency, authentication)
- GPUs process batches more efficiently than single items
- Rate limits often count requests, not tokens

### 3. Caching Embeddings

Computing embeddings is expensive. Caching avoids recomputing unchanged content:

```python
from aide.embed import CachingEmbedder, HashingEmbedder, InMemoryCache

base = HashingEmbedder(dimension=384)
cache = InMemoryCache(max_size=10000)
embedder = CachingEmbedder(base, model_version="1.0", cache=cache)

# First call: computes embedding
embedder.embed_with_ids(["Hello world"], ["doc-001"])

# Second call: returns cached embedding (no computation)
embedder.embed_with_ids(["Hello world"], ["doc-001"])

print(embedder.cache_stats())
# {'hits': 1, 'misses': 1, 'hit_rate': 0.5}
```

### 4. Content-Aware Invalidation

The cache key combines document ID, model ID, and content hash:

```
Cache Key: {model_id}:{model_version}:{doc_id}
Valid If:  content_hash matches AND model_id matches AND model_version matches
```

When content changes, the content hash changes, triggering re-embedding:

```python
# Original content
embedder.embed_with_ids(["Version 1"], ["doc-001"])

# Content changed - cache miss, re-embeds automatically
embedder.embed_with_ids(["Version 2"], ["doc-001"])
```

### 5. Model Versioning

When you upgrade to a new embedding model, all vectors must be recomputed. Model versioning ensures old cached embeddings don't get mixed with new ones:

```python
# Old model
embedder_v1 = CachingEmbedder(base, model_version="1.0")
embedder_v1.embed_with_ids(["Hello"], ["doc-001"])  # Cached as v1

# New model - same doc_id but different version
embedder_v2 = CachingEmbedder(base, model_version="2.0")
embedder_v2.embed_with_ids(["Hello"], ["doc-001"])  # Cache miss, re-embeds
```

**Version tagging strategy:**
- Include model name + version: `"minilm-v3"`, `"openai-ada-002"`
- Bump version when model weights change
- Store version with embeddings in your vector database

## Build It: Embedding Job Pipeline

Combine batching, caching, and versioning into a production-ready pipeline:

```python
from aide.embed import (
    HashingEmbedder,
    BatchingEmbedder,
    CachingEmbedder,
    DiskCache,
    compute_content_hash,
)

def create_embedding_pipeline(
    cache_dir: str,
    model_version: str = "1.0",
    batch_size: int = 32,
):
    """Create a production embedding pipeline."""
    base = HashingEmbedder(dimension=384)
    batching = BatchingEmbedder(base, batch_size=batch_size)
    cache = DiskCache(cache_dir)

    return CachingEmbedder(batching, model_version=model_version, cache=cache)

# Usage
pipeline = create_embedding_pipeline("/tmp/embed_cache", model_version="1.0")

# Process documents
docs = [("doc-001", "First document text"), ("doc-002", "Second document")]
texts = [text for _, text in docs]
ids = [doc_id for doc_id, _ in docs]

embeddings = pipeline.embed_with_ids(texts, ids)
print(f"Computed {len(embeddings)} embeddings")
print(f"Cache stats: {pipeline.cache_stats()}")
```

## Failure Modes

| Failure | Foundation | Impact |
|---------|------------|--------|
| Stale embeddings after model upgrade | F3 (Stale sync) | Search returns wrong results |
| Missing batching causes rate limits | F5 (Rate handling) | Jobs fail mid-way |
| No cache invalidation on content change | F3 (Stale sync) | Outdated vectors returned |
| Dimension mismatch across models | F3 (Stale sync) | Vector operations fail |

## In Industry

Production embedding systems use dedicated infrastructure:

**Vector databases** (Pinecone, Weaviate, Qdrant, pgvector) store embeddings with:
- Automatic model version tracking
- Efficient similarity search (ANN algorithms)
- Metadata filtering

**LangChain / LlamaIndex** provide embedding abstractions:
```python
# LangChain example (not graded)
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.cache import InMemoryCache

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    cache_folder="./model_cache",
)
```

**Managed embedding APIs** (OpenAI, Cohere, Voyage) handle:
- Model hosting and scaling
- Automatic batching
- Rate limit management

## Key Takeaways

1. **Batch for efficiency**: Group texts to maximize throughput and minimize API calls
2. **Cache by content hash**: Avoid recomputing embeddings for unchanged content
3. **Version your models**: Tag embeddings with model version to prevent mixing incompatible vectors
4. **Re-embed selectively**: Only recompute embeddings when content or model changes
5. **Normalize for similarity**: Unit-length vectors enable efficient cosine similarity

## Next Steps

Continue to [Module 2.6: Indexing & Retrieval](../indexing/README.md) to learn how to store embeddings and search them efficiently.
