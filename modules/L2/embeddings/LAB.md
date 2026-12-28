# Lab 2.5: Embedding Job with Cache and Model Versioning

**Time budget:** 60 minutes
**Grading:** 12 tests, 100 points total

## Scenario

Northpeak Outfitters needs to embed thousands of product descriptions and support documents. Their current approach re-embeds everything daily, wasting compute and hitting rate limits. You'll build an efficient embedding pipeline that:

1. Batches texts for optimal throughput
2. Caches embeddings with content-aware invalidation
3. Tags embeddings with model versions
4. Re-embeds only changed content

## Your Task

Implement the functions in `lab/embedder.py`:

### Part 1: Basic Embedding (20 points)

```python
def create_embedder(dimension: int = 384) -> HashingEmbedder:
    """Create a HashingEmbedder with the specified dimension.

    Args:
        dimension: Embedding vector dimension.

    Returns:
        Configured HashingEmbedder instance.
    """
```

```python
def embed_texts(embedder, texts: list[str]) -> np.ndarray:
    """Embed a list of texts.

    Args:
        embedder: Any embedder implementing the Embedder protocol.
        texts: List of texts to embed.

    Returns:
        numpy array of shape (len(texts), dimension).
    """
```

### Part 2: Batching (20 points)

```python
def create_batching_embedder(
    base_embedder,
    batch_size: int = 32,
) -> BatchingEmbedder:
    """Create a batching embedder wrapper.

    Args:
        base_embedder: Underlying embedder to wrap.
        batch_size: Maximum texts per batch.

    Returns:
        BatchingEmbedder instance.
    """
```

```python
def count_batches(num_texts: int, batch_size: int) -> int:
    """Calculate the number of batches needed.

    Args:
        num_texts: Total number of texts.
        batch_size: Texts per batch.

    Returns:
        Number of batches.
    """
```

### Part 3: Caching (30 points)

```python
def create_caching_embedder(
    base_embedder,
    model_version: str,
    cache = None,
) -> CachingEmbedder:
    """Create a caching embedder wrapper.

    Args:
        base_embedder: Underlying embedder to wrap.
        model_version: Version tag for cache keys.
        cache: Optional cache instance (defaults to InMemoryCache).

    Returns:
        CachingEmbedder instance.
    """
```

```python
def embed_with_cache(
    embedder: CachingEmbedder,
    texts: list[str],
    doc_ids: list[str],
) -> np.ndarray:
    """Embed texts using the caching embedder.

    Args:
        embedder: CachingEmbedder instance.
        texts: List of texts to embed.
        doc_ids: List of document IDs for cache keys.

    Returns:
        numpy array of embeddings.
    """
```

```python
def get_cache_stats(embedder: CachingEmbedder) -> dict:
    """Get cache statistics from a caching embedder.

    Args:
        embedder: CachingEmbedder instance.

    Returns:
        Dictionary with 'hits', 'misses', and 'hit_rate'.
    """
```

### Part 4: Model Versioning (30 points)

```python
def compute_content_hash(text: str) -> str:
    """Compute a SHA-256 hash of the text content.

    Args:
        text: Text to hash.

    Returns:
        Hex digest of the hash.
    """
```

```python
def needs_reembedding(
    embedder: CachingEmbedder,
    doc_id: str,
    new_content: str,
) -> bool:
    """Check if a document needs re-embedding.

    A document needs re-embedding if:
    - It's not in the cache, OR
    - The content hash has changed

    Args:
        embedder: CachingEmbedder instance.
        doc_id: Document ID to check.
        new_content: Current content of the document.

    Returns:
        True if re-embedding is needed.
    """
```

```python
def create_versioned_pipeline(
    cache_dir: str,
    model_version: str,
    batch_size: int = 32,
):
    """Create a complete embedding pipeline with batching, caching, and versioning.

    Args:
        cache_dir: Directory for disk cache storage.
        model_version: Version tag for the model.
        batch_size: Texts per batch.

    Returns:
        CachingEmbedder wrapping a BatchingEmbedder.
    """
```

## Running Tests

```bash
# Run all tests
pytest modules/L2/embeddings/lab/tests/ -v

# Run specific test
pytest modules/L2/embeddings/lab/tests/test_embeddings.py::test_embed_texts -v
```

## Hints

If you get stuck, check the hints in order:
1. `hints/1.md` - API nudges
2. `hints/2.md` - Approach guidance
3. `hints/3.md` - Near-complete solution

## Grading Rubric

| Test | Points | Checks |
|------|--------|--------|
| `test_create_embedder` | 10 | Creates HashingEmbedder with correct dimension |
| `test_embed_texts` | 10 | Returns correct shape embeddings |
| `test_batching_embedder` | 10 | Wraps embedder with batching |
| `test_count_batches` | 10 | Correctly calculates batch count |
| `test_caching_embedder` | 10 | Creates CachingEmbedder with version |
| `test_cache_hit` | 10 | Cache hit on repeated embed |
| `test_cache_miss_on_change` | 10 | Cache miss when content changes |
| `test_cache_stats` | 10 | Returns correct statistics |
| `test_content_hash` | 5 | Deterministic content hashing |
| `test_needs_reembedding` | 5 | Detects changed content |
| `test_versioned_pipeline` | 5 | Creates complete pipeline |
| `test_version_invalidation` | 5 | Different version causes re-embed |

**Total: 100 points**
