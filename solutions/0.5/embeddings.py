"""Solution for Lab 0.5: Embedding FAQs and finding similar questions."""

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


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Compute cosine similarity between two vectors."""
    dot_product = np.dot(a, b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)

    # Handle zero vectors
    if norm_a == 0 or norm_b == 0:
        return 0.0

    return float(dot_product / (norm_a * norm_b))


def find_similar(
    query_embedding: np.ndarray,
    corpus_embeddings: np.ndarray,
    corpus_texts: list[str],
    top_k: int = 5,
) -> list[SearchResult]:
    """Find the most similar texts to a query."""
    similarities: list[tuple[float, int]] = []

    for i, corpus_emb in enumerate(corpus_embeddings):
        score = cosine_similarity(query_embedding, corpus_emb)
        similarities.append((score, i))

    # Sort by similarity descending
    similarities.sort(reverse=True)

    # Limit to top_k or available results
    top_k = min(top_k, len(corpus_texts))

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


def predict_similarity_category(text_a: str, text_b: str) -> str:
    """Predict the similarity category based on semantic analysis."""
    # Normalize texts for comparison
    text_a_lower = text_a.lower()
    text_b_lower = text_b.lower()

    # Define topic keywords
    shipping_keywords = {
        "shipping",
        "delivery",
        "arrive",
        "package",
        "track",
        "order",
        "shipped",
        "transit",
        "comes",  # "when will it come"
        "long",  # "how long"
    }
    returns_keywords = {"return", "refund", "exchange", "policy", "money back"}
    account_keywords = {"account", "login", "password", "sign", "create", "profile"}
    product_keywords = {
        "size",
        "wash",
        "clean",
        "care",
        "waterproof",
        "jacket",
        "tent",
        "boot",
        "bag",
    }

    # Count keyword overlaps
    def get_topics(text: str) -> set[str]:
        topics = set()
        if any(kw in text for kw in shipping_keywords):
            topics.add("shipping")
        if any(kw in text for kw in returns_keywords):
            topics.add("returns")
        if any(kw in text for kw in account_keywords):
            topics.add("account")
        if any(kw in text for kw in product_keywords):
            topics.add("product")
        return topics

    topics_a = get_topics(text_a_lower)
    topics_b = get_topics(text_b_lower)

    # Calculate topic overlap
    overlap = topics_a & topics_b

    # Check for high similarity: multiple shipping keywords
    shipping_in_a = {kw for kw in shipping_keywords if kw in text_a_lower}
    shipping_in_b = {kw for kw in shipping_keywords if kw in text_b_lower}

    # Both texts are shipping-related with 2+ keywords each = high
    if len(shipping_in_a) >= 2 and len(shipping_in_b) >= 2:
        return "high"

    # Check for high similarity indicators via synonym pairs
    high_similarity_pairs = [
        ("shipping", "delivery"),
        ("arrive", "delivery"),
        ("arrive", "comes"),
        ("track", "order"),
        ("order", "package"),
        ("package", "arrive"),
        ("package", "comes"),
        ("return", "refund"),
        ("return", "exchange"),
        ("login", "password"),
        ("account", "sign"),
    ]

    words_a = set(text_a_lower.split())
    words_b = set(text_b_lower.split())

    # High: Same topic with same intent
    for word_pair in high_similarity_pairs:
        if (word_pair[0] in text_a_lower or word_pair[1] in text_a_lower) and (
            word_pair[0] in text_b_lower or word_pair[1] in text_b_lower
        ):
            return "high"

    # Check word overlap
    common_words = words_a & words_b
    meaningful_common = {w for w in common_words if len(w) > 3}

    if len(meaningful_common) >= 2:
        return "high"

    # Medium: Same general topic
    if overlap:
        return "medium"

    # Also medium if any topic keywords shared
    all_a_kw = {
        kw
        for kw in shipping_keywords | returns_keywords | account_keywords | product_keywords
        if kw in text_a_lower
    }
    all_b_kw = {
        kw
        for kw in shipping_keywords | returns_keywords | account_keywords | product_keywords
        if kw in text_b_lower
    }

    if all_a_kw & all_b_kw:
        return "medium"

    # Low: Unrelated
    return "low"


def verify_prediction(
    text_a: str,
    text_b: str,
    embedder: HashingEmbedder,
) -> dict:
    """Verify a similarity prediction with actual embeddings."""
    # Get prediction
    predicted = predict_similarity_category(text_a, text_b)

    # Compute actual similarity
    emb_a = embedder.embed_single(text_a)
    emb_b = embedder.embed_single(text_b)
    actual_score = cosine_similarity(emb_a, emb_b)

    # Convert score to category
    if actual_score >= 0.7:
        actual_category = "high"
    elif actual_score >= 0.3:
        actual_category = "medium"
    else:
        actual_category = "low"

    return {
        "text_a": text_a,
        "text_b": text_b,
        "predicted": predicted,
        "actual_score": actual_score,
        "actual_category": actual_category,
    }


class FAQIndex:
    """A searchable index of FAQ entries."""

    def __init__(self, embedder: HashingEmbedder | None = None) -> None:
        """Initialize the FAQ index."""
        self.embedder = embedder or HashingEmbedder()
        self.entries: list[FAQEntry] = []
        self.embeddings: np.ndarray | None = None

    def add_entries(self, entries: list[FAQEntry]) -> None:
        """Add FAQ entries to the index."""
        self.entries.extend(entries)

        # Embed all questions
        questions = [e.question for e in entries]
        new_embeddings = self.embedder.embed(questions)

        if self.embeddings is None:
            self.embeddings = new_embeddings
        else:
            self.embeddings = np.vstack([self.embeddings, new_embeddings])

    def search(self, query: str, top_k: int = 5) -> list[tuple[FAQEntry, float]]:
        """Search for FAQ entries similar to the query."""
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
