"""Tests for Module 0.5 lab: Embedding FAQs and finding similar questions.

Point values:
- test_cosine_similarity: 15 points
- test_cosine_similarity_zero: 5 points
- test_find_similar: 15 points
- test_find_similar_top_k: 5 points
- test_predict_similarity_high: 10 points
- test_predict_similarity_range: 10 points
- test_verify_prediction: 10 points
- test_faq_index_add: 10 points
- test_faq_index_search: 15 points
- test_faq_index_empty: 5 points
Total: 100 points
"""

import numpy as np
import pytest

from aide.embed import HashingEmbedder

from ..embeddings import (
    FAQEntry,
    FAQIndex,
    SearchResult,
    cosine_similarity,
    find_similar,
    predict_similarity_category,
    verify_prediction,
)


class TestCosineSimilarity:
    """Tests for cosine_similarity function."""

    def test_cosine_similarity(self) -> None:
        """Cosine similarity computed correctly (15 points)."""
        # Identical vectors -> similarity of 1.0
        a = np.array([1.0, 0.0, 0.0])
        b = np.array([1.0, 0.0, 0.0])
        assert cosine_similarity(a, b) == pytest.approx(1.0, abs=1e-6)

        # Orthogonal vectors -> similarity of 0.0
        a = np.array([1.0, 0.0, 0.0])
        b = np.array([0.0, 1.0, 0.0])
        assert cosine_similarity(a, b) == pytest.approx(0.0, abs=1e-6)

        # Opposite vectors -> similarity of -1.0
        a = np.array([1.0, 0.0, 0.0])
        b = np.array([-1.0, 0.0, 0.0])
        assert cosine_similarity(a, b) == pytest.approx(-1.0, abs=1e-6)

        # Arbitrary vectors
        a = np.array([1.0, 2.0, 3.0])
        b = np.array([4.0, 5.0, 6.0])
        expected = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
        assert cosine_similarity(a, b) == pytest.approx(expected, abs=1e-6)

    def test_cosine_similarity_zero(self) -> None:
        """Zero vectors handled properly (5 points)."""
        zero = np.array([0.0, 0.0, 0.0])
        normal = np.array([1.0, 2.0, 3.0])

        # Zero vector with normal vector
        assert cosine_similarity(zero, normal) == 0.0

        # Normal vector with zero vector
        assert cosine_similarity(normal, zero) == 0.0

        # Both zero vectors
        assert cosine_similarity(zero, zero) == 0.0


class TestFindSimilar:
    """Tests for find_similar function."""

    def test_find_similar(self) -> None:
        """Find similar returns correct order (15 points)."""
        embedder = HashingEmbedder(seed=42)

        # Create a small corpus
        corpus_texts = [
            "How long does shipping take?",
            "What is your return policy?",
            "How do I track my order?",
            "Size guide for jackets",
        ]
        corpus_embeddings = embedder.embed(corpus_texts)

        # Query should be most similar to itself when added
        query = "When will my order arrive?"
        query_embedding = embedder.embed_single(query)

        results = find_similar(query_embedding, corpus_embeddings, corpus_texts, top_k=4)

        # Check we got results
        assert len(results) == 4
        assert all(isinstance(r, SearchResult) for r in results)

        # Check results are sorted descending by score
        scores = [r.score for r in results]
        assert scores == sorted(scores, reverse=True)

        # Check result fields are populated correctly
        for r in results:
            assert r.text in corpus_texts
            assert r.index == corpus_texts.index(r.text)
            assert -1.0 <= r.score <= 1.0

    def test_find_similar_top_k(self) -> None:
        """Find similar respects top_k (5 points)."""
        embedder = HashingEmbedder(seed=42)

        corpus_texts = ["Text A", "Text B", "Text C", "Text D", "Text E"]
        corpus_embeddings = embedder.embed(corpus_texts)
        query_embedding = embedder.embed_single("Query")

        # Request fewer than available
        results = find_similar(query_embedding, corpus_embeddings, corpus_texts, top_k=2)
        assert len(results) == 2

        # Request more than available
        results = find_similar(query_embedding, corpus_embeddings, corpus_texts, top_k=10)
        assert len(results) == 5  # Only 5 available

        # Request exactly available
        results = find_similar(query_embedding, corpus_embeddings, corpus_texts, top_k=5)
        assert len(results) == 5


class TestPredictSimilarity:
    """Tests for predict_similarity_category function."""

    def test_predict_similarity_high(self) -> None:
        """Predict high similarity correctly (10 points)."""
        # Same topic, same intent
        pairs = [
            ("How long does shipping take?", "What is the delivery time?"),
            ("When will my order arrive?", "How long until my package comes?"),
            ("Return policy", "How to return an item"),
            ("Track my order", "Where is my package?"),
        ]

        for text_a, text_b in pairs:
            result = predict_similarity_category(text_a, text_b)
            assert result == "high", f"Expected 'high' for ({text_a!r}, {text_b!r}), got {result!r}"

    def test_predict_similarity_range(self) -> None:
        """Predict medium/low similarity correctly (10 points)."""
        # Medium: same general topic, different aspect
        medium_pairs = [
            ("Shipping costs", "Return shipping label"),
            ("How to wash jacket", "Jacket size guide"),
            ("Create account", "Account login issues"),
        ]

        for text_a, text_b in medium_pairs:
            result = predict_similarity_category(text_a, text_b)
            assert result in ("medium", "high"), (
                f"Expected 'medium' or 'high' for ({text_a!r}, {text_b!r}), got {result!r}"
            )

        # Low: unrelated topics
        low_pairs = [
            ("Shipping time", "Tent waterproofing"),
            ("Return policy", "Hiking boot care"),
            ("Track order", "Sleeping bag storage"),
        ]

        for text_a, text_b in low_pairs:
            result = predict_similarity_category(text_a, text_b)
            assert result == "low", f"Expected 'low' for ({text_a!r}, {text_b!r}), got {result!r}"


class TestVerifyPrediction:
    """Tests for verify_prediction function."""

    def test_verify_prediction(self) -> None:
        """Verify prediction returns correct format (10 points)."""
        embedder = HashingEmbedder(seed=42)

        text_a = "How long does shipping take?"
        text_b = "What is delivery time?"

        result = verify_prediction(text_a, text_b, embedder)

        # Check all required keys exist
        assert "text_a" in result
        assert "text_b" in result
        assert "predicted" in result
        assert "actual_score" in result
        assert "actual_category" in result

        # Check values
        assert result["text_a"] == text_a
        assert result["text_b"] == text_b
        assert result["predicted"] in ("high", "medium", "low")
        assert isinstance(result["actual_score"], float)
        assert -1.0 <= result["actual_score"] <= 1.0
        assert result["actual_category"] in ("high", "medium", "low")

        # Check actual_category is computed from actual_score
        score = result["actual_score"]
        if score >= 0.7:
            assert result["actual_category"] == "high"
        elif score >= 0.3:
            assert result["actual_category"] == "medium"
        else:
            assert result["actual_category"] == "low"


class TestFAQIndex:
    """Tests for FAQIndex class."""

    def test_faq_index_add(self) -> None:
        """FAQ index add embeds all entries (10 points)."""
        index = FAQIndex()

        entries = [
            FAQEntry("FAQ-001", "Shipping question", "Answer 1", "shipping"),
            FAQEntry("FAQ-002", "Return question", "Answer 2", "returns"),
            FAQEntry("FAQ-003", "Account question", "Answer 3", "account"),
        ]

        index.add_entries(entries)

        # Check entries were added
        assert len(index.entries) == 3
        assert index.entries[0].id == "FAQ-001"
        assert index.entries[2].category == "account"

        # Check embeddings were created
        assert index.embeddings is not None
        assert index.embeddings.shape == (3, 384)  # Default dimension

        # Add more entries
        more_entries = [
            FAQEntry("FAQ-004", "Size question", "Answer 4", "sizing"),
        ]
        index.add_entries(more_entries)

        assert len(index.entries) == 4
        assert index.embeddings.shape == (4, 384)

    def test_faq_index_search(self) -> None:
        """FAQ index search returns ranked results (15 points)."""
        index = FAQIndex(embedder=HashingEmbedder(seed=42))

        entries = [
            FAQEntry("FAQ-001", "How long does shipping take?", "5-7 days", "shipping"),
            FAQEntry("FAQ-002", "What is your return policy?", "30 days", "returns"),
            FAQEntry("FAQ-003", "How do I track my order?", "Use tracking link", "shipping"),
            FAQEntry("FAQ-004", "What sizes are available?", "XS to XXL", "sizing"),
            FAQEntry("FAQ-005", "International shipping options", "We ship worldwide", "shipping"),
        ]
        index.add_entries(entries)

        # Search for shipping-related query
        results = index.search("When will my package arrive?", top_k=3)

        # Check we got results
        assert len(results) == 3
        assert all(isinstance(r, tuple) and len(r) == 2 for r in results)

        # Check result format
        entry, score = results[0]
        assert isinstance(entry, FAQEntry)
        assert isinstance(score, float)
        assert -1.0 <= score <= 1.0

        # Check results are sorted by score descending
        scores = [r[1] for r in results]
        assert scores == sorted(scores, reverse=True)

    def test_faq_index_empty(self) -> None:
        """FAQ index handles empty corpus (5 points)."""
        index = FAQIndex()

        # Search on empty index should return empty list
        results = index.search("Any query", top_k=5)
        assert results == []


class TestIntegration:
    """Integration tests with real FAQ data."""

    def test_with_generated_faqs(self) -> None:
        """Index works with generated FAQ data."""
        # Import generator only in this test
        from datasets.generators.config import GeneratorConfig
        from datasets.generators.entities import FAQGenerator

        config = GeneratorConfig(scale="small", seed=42, inject_defects=False)
        generator = FAQGenerator(config)
        faqs = list(generator.generate())[:20]  # Use first 20 for speed

        # Build index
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

        # Search
        results = index.search("How do I return something?", top_k=3)
        assert len(results) == 3

        # All results should be valid FAQ entries
        for entry, _score in results:
            assert entry.id.startswith("FAQ-")
            assert len(entry.question) > 0
            assert len(entry.answer) > 0
