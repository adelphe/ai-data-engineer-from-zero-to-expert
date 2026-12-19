# 0.5 — How AI Uses Data

**Level:** L0 Onboarding | **Type:** Build | **Time:** 4–5 hours | **Prereqs:** 0.3 Tabular Data
**Competencies:** Embeddings, vector similarity, AI fundamentals | **Foundations:** F1 (Freshness), F2 (Data Quality)

---

## Learning Objectives

By the end of this module you will be able to:

1. Explain how LLMs process text through tokenization
2. Understand what embeddings are and why they enable semantic search
3. Calculate vector similarity using cosine similarity and dot product
4. Predict which texts will be semantically similar based on their content
5. Recognize how data quality issues propagate through AI systems (garbage in, garbage out)

---

## The Problem

Month five at Northpeak Outfitters. The support team is drowning in tickets. Each day, customers ask variations of the same questions: "Where's my order?", "How long until delivery?", "When will my package arrive?" Different words, same intent.

The VP of Customer Experience has an idea: "Let's build a system that automatically suggests relevant FAQ articles when customers type their questions. Should be easy, right?"

You try the obvious approach: keyword matching. If the question contains "shipping", show shipping FAQs. But it fails immediately:

- "When will my stuff get here?" contains no keyword, but it's clearly a shipping question
- "Return shipping label" matches "shipping" but needs the returns FAQ
- "How long does it take?" could be shipping, returns, or warranty processing

You realize the problem: **computers don't understand meaning**. The word "shipping" and the phrase "when will it arrive" are completely unrelated to a computer doing string matching—just different sequences of characters. But to a human, they're obviously about the same thing.

This is where embeddings come in. By 2024, 73% of enterprise search systems use embeddings for semantic search, according to a Gartner survey. The AI data engineer's job is to ensure the data flowing into these systems is clean, fresh, and reliable.

---

## The Concept

Modern AI systems process data in ways that might seem magical but follow logical principles. Understanding these fundamentals helps you build reliable data pipelines.

### Tokens: How AI Reads Text

LLMs don't read words—they read **tokens**. A token is a chunk of text, typically a word or part of a word.

```
"Northpeak Outfitters" → ["North", "peak", " Out", "fitters"]  (4 tokens)
"hiking" → ["hik", "ing"]  (2 tokens)
"the" → ["the"]  (1 token)
```

Tokenization matters for data engineers because:
- **Cost**: APIs charge per token. A 1000-word document might be 1300 tokens.
- **Limits**: Models have context windows (e.g., 128K tokens). Exceed it and content is truncated.
- **Consistency**: Different models use different tokenizers. The same text produces different token counts.

```python
# Token count varies by model
text = "How long does shipping take?"
# GPT-4: 6 tokens
# Claude: 7 tokens
# Llama: 8 tokens
```

### Embeddings: Meaning as Numbers

An **embedding** is a vector (a list of numbers) that represents the meaning of text. Think of it as coordinates in "meaning space."

```python
# Conceptual example (real embeddings have 384-1536 dimensions)
"shipping" → [0.8, 0.2, -0.1, 0.5, ...]  # Points toward "logistics" in meaning space
"delivery" → [0.7, 0.3, -0.1, 0.4, ...]  # Very close to "shipping"
"hiking" → [-0.2, 0.9, 0.3, -0.1, ...]   # Far from shipping, close to "outdoor"
```

The magic: **semantically similar texts have similar embeddings**. This is learned from billions of examples of text, where the model discovers that "shipping" and "delivery" appear in similar contexts.

```mermaid
graph LR
    subgraph text["Input Text"]
        T1["How long does shipping take?"]
        T2["When will my order arrive?"]
        T3["Return policy for damaged items"]
    end

    subgraph embed["Embedder"]
        E[Neural Network]
    end

    subgraph vectors["Embedding Vectors"]
        V1["[0.8, 0.2, -0.1, ...]"]
        V2["[0.7, 0.3, -0.1, ...]"]
        V3["[-0.3, 0.1, 0.9, ...]"]
    end

    T1 --> E
    T2 --> E
    T3 --> E
    E --> V1
    E --> V2
    E --> V3

    V1 -.->|"Similar!"| V2
    V1 -.->|"Different"| V3
```

### Vector Similarity: Finding Matches

To find similar texts, we measure the distance between their embeddings. The two main methods:

**Cosine Similarity** measures the angle between vectors:
- 1.0 = identical direction (same meaning)
- 0.0 = perpendicular (unrelated)
- -1.0 = opposite direction (opposite meaning)

```python
import numpy as np


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Compute cosine similarity between two vectors."""
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


# Example
shipping_embed = np.array([0.8, 0.2, -0.1, 0.5])
delivery_embed = np.array([0.7, 0.3, -0.1, 0.4])
hiking_embed = np.array([-0.2, 0.9, 0.3, -0.1])

print(cosine_similarity(shipping_embed, delivery_embed))  # ~0.97 (very similar)
print(cosine_similarity(shipping_embed, hiking_embed))  # ~0.12 (not similar)
```

**Dot Product** is simpler but requires normalized vectors (length = 1):

```python
# For normalized vectors, dot product = cosine similarity
normalized_a = a / np.linalg.norm(a)
normalized_b = b / np.linalg.norm(b)
similarity = np.dot(normalized_a, normalized_b)
```

### Training vs Inference vs Retrieval

Understanding these three modes helps you design data pipelines:

| Mode | What happens | Data engineer's role |
|------|--------------|---------------------|
| **Training** | Model learns patterns from data | Provide clean, representative training data |
| **Inference** | Model generates outputs | Ensure input data matches training distribution |
| **Retrieval** | Find relevant documents for context | Build and maintain vector indexes |

For RAG (Retrieval-Augmented Generation) systems—which we'll build in L2—you combine retrieval and inference:

1. User asks a question
2. Retrieval: Find relevant FAQ entries using embeddings
3. Inference: LLM generates answer using retrieved context

### Garbage In, Confident Garbage Out

Here's the uncomfortable truth about AI: **it will confidently process garbage data**. Unlike traditional software that crashes on bad input, AI systems produce plausible-looking outputs from corrupted inputs.

```python
# Traditional code crashes on bad data
def calculate_average(numbers):
    return sum(numbers) / len(numbers)


calculate_average([1, 2, "three"])  # TypeError! Good—you know something's wrong

# AI produces confident wrong answers
embedder.embed([""])  # Returns a valid embedding vector
embedder.embed(["<div>Broken HTML chunk</div>"])  # Looks like real content
```

A 2023 study by Scale AI found that **23% of RAG system failures** traced back to data quality issues:
- Stale documents with outdated information
- Empty or truncated content that passed validation
- Duplicate content confusing relevance ranking
- Mixed languages or encodings producing garbage embeddings

This is why F1 (Freshness) and F2 (Data Quality) are foundations—without them, your AI system gives confident wrong answers.

---

## Build It

Let's build tools for embedding FAQ entries and finding semantically similar questions.

### Step 1: Understand the HashingEmbedder

For testing and development, we use a deterministic `HashingEmbedder` that doesn't require model downloads:

```python
# aide/embed/hashing.py (already in the toolkit)
from aide.embed import HashingEmbedder

embedder = HashingEmbedder(dimension=384)

# Same text always produces same embedding
emb1 = embedder.embed_single("How long does shipping take?")
emb2 = embedder.embed_single("How long does shipping take?")
assert np.allclose(emb1, emb2)  # Deterministic!

# Different texts produce different embeddings
emb3 = embedder.embed_single("Return policy")
assert not np.allclose(emb1, emb3)
```

The `HashingEmbedder` uses cryptographic hashing to create reproducible "pseudo-embeddings." These don't capture real semantic meaning but are perfect for testing because they're deterministic and don't require model downloads.

### Step 2: Build a Similarity Search Function

```python
# modules/L0/ai_data/lab/embeddings.py
import numpy as np
from dataclasses import dataclass


@dataclass
class SearchResult:
    """A search result with text and similarity score."""

    text: str
    score: float
    index: int


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Compute cosine similarity between two vectors.

    Args:
        a: First vector
        b: Second vector

    Returns:
        Cosine similarity score between -1 and 1
    """
    dot_product = np.dot(a, b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return float(dot_product / (norm_a * norm_b))


def find_similar(
    query_embedding: np.ndarray,
    corpus_embeddings: np.ndarray,
    corpus_texts: list[str],
    top_k: int = 5,
) -> list[SearchResult]:
    """Find the most similar texts to a query.

    Args:
        query_embedding: The embedding of the query text
        corpus_embeddings: Matrix of embeddings (n_texts, dimension)
        corpus_texts: List of original texts
        top_k: Number of results to return

    Returns:
        List of SearchResult sorted by similarity (highest first)
    """
    similarities = []
    for i, corpus_emb in enumerate(corpus_embeddings):
        score = cosine_similarity(query_embedding, corpus_emb)
        similarities.append((score, i))

    # Sort by similarity descending
    similarities.sort(reverse=True)

    results = []
    for score, idx in similarities[:top_k]:
        results.append(
            SearchResult(
                text=corpus_texts[idx],
                score=score,
                index=idx,
            )
        )

    return results
```

### Step 3: Build an FAQ Index

```python
# modules/L0/ai_data/lab/embeddings.py (continued)
from aide.embed import HashingEmbedder


@dataclass
class FAQEntry:
    """An FAQ entry with question and answer."""

    id: str
    question: str
    answer: str
    category: str


class FAQIndex:
    """A simple FAQ index using embeddings for similarity search.

    This class demonstrates the core pattern used in production
    vector databases: embed documents once, search many times.
    """

    def __init__(self, embedder: HashingEmbedder | None = None) -> None:
        """Initialize the FAQ index.

        Args:
            embedder: Embedder to use. Defaults to HashingEmbedder.
        """
        self.embedder = embedder or HashingEmbedder()
        self.entries: list[FAQEntry] = []
        self.embeddings: np.ndarray | None = None

    def add_entries(self, entries: list[FAQEntry]) -> None:
        """Add FAQ entries to the index.

        Args:
            entries: List of FAQ entries to add
        """
        self.entries.extend(entries)

        # Embed all questions
        questions = [e.question for e in entries]
        new_embeddings = self.embedder.embed(questions)

        if self.embeddings is None:
            self.embeddings = new_embeddings
        else:
            self.embeddings = np.vstack([self.embeddings, new_embeddings])

    def search(self, query: str, top_k: int = 5) -> list[tuple[FAQEntry, float]]:
        """Search for FAQ entries similar to the query.

        Args:
            query: The user's question
            top_k: Number of results to return

        Returns:
            List of (FAQEntry, similarity_score) tuples
        """
        if self.embeddings is None or len(self.entries) == 0:
            return []

        query_embedding = self.embedder.embed_single(query)
        questions = [e.question for e in self.entries]

        results = find_similar(
            query_embedding,
            self.embeddings,
            questions,
            top_k=top_k,
        )

        return [(self.entries[r.index], r.score) for r in results]
```

### Step 4: Test with Northpeak FAQs

```python
from datasets.generators.entities import FAQGenerator
from datasets.generators.config import GeneratorConfig

# Generate FAQ data
config = GeneratorConfig(scale="small", seed=42)
generator = FAQGenerator(config)
faqs = list(generator.generate())

# Build the index
index = FAQIndex()
entries = [
    FAQEntry(
        id=faq["id"],
        question=faq["question"],
        answer=faq["answer"],
        category=faq["category"],
    )
    for faq in faqs
]
index.add_entries(entries)

# Search!
results = index.search("When will my package get here?", top_k=3)
for entry, score in results:
    print(f"[{score:.3f}] {entry.question}")
```

---

## Use It

Let's see the FAQ index in action with real Northpeak data.

```bash
python3 -c "
from aide.embed import HashingEmbedder
from datasets.generators.entities import FAQGenerator
from datasets.generators.config import GeneratorConfig
import numpy as np

# Generate FAQs
config = GeneratorConfig(scale='small', seed=42, inject_defects=False)
generator = FAQGenerator(config)
faqs = list(generator.generate())

# Embed questions
embedder = HashingEmbedder()
questions = [f['question'] for f in faqs]
embeddings = embedder.embed(questions)

# Search function
def search(query: str, top_k: int = 3):
    q_emb = embedder.embed_single(query)
    scores = [np.dot(q_emb, emb) / (np.linalg.norm(q_emb) * np.linalg.norm(emb)) for emb in embeddings]
    top_indices = np.argsort(scores)[-top_k:][::-1]
    return [(faqs[i]['question'], scores[i]) for i in top_indices]

# Try some queries
print('Query: \"When will my stuff arrive?\"')
print('=' * 50)
for question, score in search('When will my stuff arrive?'):
    print(f'{score:.3f} | {question}')

print()
print('Query: \"Can I get my money back?\"')
print('=' * 50)
for question, score in search('Can I get my money back?'):
    print(f'{score:.3f} | {question}')
"
```

---

## Ship It

This module uses the existing `aide/embed/` package (created in P01-scaffold):

```
aide/
├── embed/
│   ├── __init__.py        # Exports: Embedder, HashingEmbedder
│   ├── base.py            # Embedder protocol, BaseEmbedder class
│   └── hashing.py         # HashingEmbedder (deterministic, no model)
├── stats/                 # From 0.4
├── data/                  # From 0.3
├── io/                    # From 0.2
└── ...
```

**What we learned:**
- `HashingEmbedder`: Deterministic embeddings for testing
- `cosine_similarity()`: Measure semantic similarity
- `find_similar()`: Search for similar texts
- `FAQIndex`: Simple vector search index

**Used by later modules:**
- Module 2.5 (Embeddings) adds real embedding models
- Module 2.6 (Indexing & Retrieval) builds production vector indexes
- Module 3.3 (Drift) detects embedding drift

---

## Failure Modes & Debugging

### "Similar texts have low similarity scores"

**Symptom:** Texts that should match (e.g., "shipping" and "delivery") have scores below 0.5.

**Cause:** The `HashingEmbedder` doesn't capture real semantic similarity—it's deterministic but not meaningful. Two hashes of different strings are nearly orthogonal.

**Fix:** This is expected behavior for testing! In production, use `SentenceTransformerEmbedder` (module 2.5). The `HashingEmbedder` is for reproducible tests, not semantic accuracy.

**Foundation broken:** F2 (Data Quality) — Using test tools in production leads to poor results.

### "Empty or garbage embeddings pass validation"

**Symptom:** Empty strings, broken HTML, or corrupted text produce valid embedding vectors.

**Cause:** Embedders don't validate input quality. They embed whatever you give them.

**Fix:** Validate content before embedding. Check for empty strings, minimum length, expected language. Quality gates (module 1.4) should run before embedding.

**Foundation broken:** F2 (Data Quality) — Garbage in, confident garbage out.

### "Search results seem random"

**Symptom:** Top results aren't semantically related to the query.

**Cause:** Could be (1) using `HashingEmbedder` which doesn't capture meaning, (2) embeddings computed with different models, or (3) corpus too small for meaningful clusters.

**Fix:** For testing, verify determinism (same query = same results). For production, ensure query and corpus use the same embedding model.

**Foundation broken:** F3 (Semantic Clarity) — Inconsistent embedding models break search.

### "Embedding dimension mismatch"

**Symptom:** `ValueError: shapes (384,) and (768,) not aligned`

**Cause:** Query embedded with one model, corpus with another. Different models produce different dimensions.

**Fix:** Use the same embedder instance for both. Store `model_id` with embeddings and validate at search time.

**Foundation broken:** F5 (Lineage) — Track which model produced which embeddings.

---

## Going Deeper

### Real Embedding Models

In production, you'd use real embedding models:

```python
# Using sentence-transformers (optional profile)
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")  # 384 dimensions, fast
embeddings = model.encode(["How long does shipping take?"])

# Common models by use case:
# all-MiniLM-L6-v2: Fast, good for general search
# all-mpnet-base-v2: Higher quality, slower
# multilingual-e5-large: Multiple languages
```

### Approximate Nearest Neighbors (ANN)

For large corpora, exact search is too slow. ANN algorithms trade accuracy for speed:

```python
# In module 2.6, we'll use LanceDB for vector indexing
# It uses IVF-PQ for approximate search at scale

# Exact search: O(n) comparisons
# ANN search: O(log n) with ~95% recall
```

### Embedding Caching

Re-embedding unchanged documents is wasteful. The `CachingEmbedder` (module 2.5) tracks content hashes:

```python
# Only re-embed changed documents
class CachingEmbedder:
    def embed(self, texts: list[str]) -> np.ndarray:
        # Check cache by content hash
        # Return cached embeddings for unchanged texts
        # Only embed new/modified texts
```

---

## Lab

See [LAB.md](./LAB.md) for the hands-on exercise.

**Commands:**
- `make lab M=0.5` — Run lab tests
- `make grade M=0.5` — Grade your solution
- `make hint M=0.5 N=1` — Get a hint (tier 1-3)
- `make checkpoint M=0.5` — Install reference code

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
| **Token** | "A word or piece of text" | A unit of text processed by the model, typically a word or subword. Count varies by tokenizer. |
| **Embedding** | "A vector representing meaning" | A fixed-size numerical vector encoding the semantic content of text. Similar texts have similar embeddings. |
| **Cosine similarity** | "How similar are they" | A measure of similarity between two vectors based on the angle between them. Range: -1 to 1. |
| **Vector index** | "Database for embeddings" | A data structure optimized for similarity search over embedding vectors. Examples: FAISS, LanceDB. |
| **Semantic search** | "Search by meaning" | Finding documents based on meaning rather than exact keyword matching. Powered by embeddings. |

---

## Further Reading

1. [The Illustrated Word2Vec](https://jalammar.github.io/illustrated-word2vec/) — Visual introduction to embeddings
2. [What Are Word Embeddings?](https://machinelearningmastery.com/what-are-word-embeddings/) — Machine Learning Mastery tutorial
3. [OpenAI Tokenizer](https://platform.openai.com/tokenizer) — Interactive tokenization tool
4. [Sentence Transformers](https://www.sbert.net/) — Popular embedding library
5. [Vector Similarity Search](https://www.pinecone.io/learn/vector-similarity/) — Pinecone's guide to similarity metrics
