# Lab 0.5 — Embedding FAQs and Finding Similar Questions

## Context

Northpeak Outfitters wants to build a semantic search system for their FAQ. When a customer types a question, the system should suggest relevant FAQ entries even if the wording is different.

Your task is to implement the core components:

1. **Cosine similarity** — Measure how similar two embeddings are
2. **Find similar texts** — Search a corpus for the most similar entries
3. **Predict neighbors** — Given semantic relationships, predict which texts will be similar
4. **FAQ Index** — Build a searchable index of FAQ entries

---

## Tasks

### Task 1: Implement Cosine Similarity

Implement `cosine_similarity()` that computes the cosine similarity between two vectors.

```python
def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Compute cosine similarity between two vectors."""
    # TODO: Implement this function
    # Test: test_cosine_similarity
    raise NotImplementedError
```

**Test:** `test_cosine_similarity`

### Task 2: Find Similar Texts

Implement `find_similar()` that searches a corpus for texts most similar to a query.

```python
def find_similar(
    query_embedding: np.ndarray,
    corpus_embeddings: np.ndarray,
    corpus_texts: list[str],
    top_k: int = 5,
) -> list[SearchResult]:
    """Find the most similar texts to a query."""
    # TODO: Implement this function
    # Test: test_find_similar
    raise NotImplementedError
```

**Test:** `test_find_similar`, `test_find_similar_top_k`

### Task 3: Predict Semantic Neighbors

Given two texts, predict their approximate similarity based on semantic content.

Implement `predict_similarity_category()` that returns one of:
- `"high"`: Texts discuss the same topic with similar intent (e.g., "shipping time" and "delivery time")
- `"medium"`: Texts share a topic but different aspects (e.g., "return shipping" and "shipping cost")
- `"low"`: Texts are unrelated (e.g., "shipping" and "tent size")

```python
def predict_similarity_category(text_a: str, text_b: str) -> str:
    """Predict the similarity category based on semantic analysis."""
    # TODO: Implement this function
    # Test: test_predict_similarity
    raise NotImplementedError
```

**Test:** `test_predict_similarity`

### Task 4: Verify Predictions with Embeddings

Implement `verify_prediction()` that:
1. Embeds both texts
2. Computes their actual cosine similarity
3. Compares against the predicted category

```python
def verify_prediction(
    text_a: str,
    text_b: str,
    embedder: HashingEmbedder,
) -> dict:
    """Verify a similarity prediction with actual embeddings."""
    # TODO: Implement this function
    # Test: test_verify_prediction
    raise NotImplementedError
```

**Test:** `test_verify_prediction`

### Task 5: Build FAQ Index

Implement the `FAQIndex` class with:
- `add_entries()`: Add FAQ entries and embed them
- `search()`: Find similar FAQs for a query

```python
class FAQIndex:
    """A searchable index of FAQ entries."""

    def __init__(self, embedder: HashingEmbedder | None = None) -> None:
        # TODO: Initialize the index
        pass

    def add_entries(self, entries: list[FAQEntry]) -> None:
        """Add FAQ entries to the index."""
        # TODO: Implement this method
        # Test: test_faq_index_add
        raise NotImplementedError

    def search(self, query: str, top_k: int = 5) -> list[tuple[FAQEntry, float]]:
        """Search for similar FAQs."""
        # TODO: Implement this method
        # Test: test_faq_index_search
        raise NotImplementedError
```

**Tests:** `test_faq_index_add`, `test_faq_index_search`, `test_faq_index_empty`

---

## Acceptance Criteria

| Criterion | Test | Points |
|-----------|------|--------|
| Cosine similarity computed correctly | `test_cosine_similarity` | 15 |
| Zero vectors handled properly | `test_cosine_similarity_zero` | 5 |
| Find similar returns correct order | `test_find_similar` | 15 |
| Find similar respects top_k | `test_find_similar_top_k` | 5 |
| Predict high similarity correctly | `test_predict_similarity_high` | 10 |
| Predict medium/low similarity correctly | `test_predict_similarity_range` | 10 |
| Verify prediction returns correct format | `test_verify_prediction` | 10 |
| FAQ index add embeds all entries | `test_faq_index_add` | 10 |
| FAQ index search returns ranked results | `test_faq_index_search` | 15 |
| FAQ index handles empty corpus | `test_faq_index_empty` | 5 |

**Total: 100 points**

---

## How to Run

```bash
# Run all lab tests
make lab M=0.5

# Run specific test
pytest modules/L0/ai_data/lab/tests/test_embeddings.py::test_cosine_similarity -v

# Check your grade
make grade M=0.5

# Get hints (1=nudge, 2=approach, 3=near-solution)
make hint M=0.5 N=1
```

---

## Starter Code

The starter code is in `modules/L0/ai_data/lab/embeddings.py`. Each function has a docstring explaining the expected input and output.

```python
from dataclasses import dataclass
import numpy as np
from aide.embed import HashingEmbedder


@dataclass
class SearchResult:
    """A search result with text and similarity score."""

    text: str
    score: float
    index: int


@dataclass
class FAQEntry:
    """An FAQ entry with question and answer."""

    id: str
    question: str
    answer: str
    category: str
```

---

## Common Errors

### "ZeroDivisionError in cosine_similarity"

You need to handle zero vectors (vectors with all zeros). Check if the norms are zero before dividing:

```python
if norm_a == 0 or norm_b == 0:
    return 0.0  # Zero similarity for zero vectors
```

### "Results not in descending order"

Make sure you sort by similarity in descending order (highest first):

```python
similarities.sort(reverse=True)  # Highest scores first
```

### "IndexError in find_similar"

You might be trying to return more results than exist in the corpus. Respect the actual corpus size:

```python
top_k = min(top_k, len(corpus_texts))
```

### "predict_similarity_category returns wrong category"

The prediction should be based on semantic analysis of the text content:
- Same topic + same intent = "high"
- Same topic + different aspect = "medium"
- Different topics = "low"

Look for keyword overlap and topic indicators.

---

## Stretch Goals (Ungraded)

1. **Batch embedding efficiency**: Modify `FAQIndex.add_entries()` to embed in batches of 32 for efficiency
2. **Search with filters**: Add a `category` filter to `FAQIndex.search()`
3. **Deduplication**: Detect near-duplicate FAQs (similarity > 0.95) during indexing
4. **Quality check**: Add a method to flag FAQs with empty or very short answers
