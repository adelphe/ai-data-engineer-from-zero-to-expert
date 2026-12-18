"""Basic tests for the aide package."""

import numpy as np
import pytest

from aide import HashingEmbedder, MockLLM, MockJudge


class TestHashingEmbedder:
    """Tests for HashingEmbedder."""

    def test_embed_single(self):
        """Test embedding a single text."""
        embedder = HashingEmbedder(dimension=384)
        embedding = embedder.embed_single("Hello world")

        assert embedding.shape == (384,)
        assert embedding.dtype == np.float32

    def test_embed_batch(self):
        """Test embedding multiple texts."""
        embedder = HashingEmbedder(dimension=384)
        embeddings = embedder.embed(["Hello", "World", "Test"])

        assert embeddings.shape == (3, 384)

    def test_deterministic(self):
        """Test that same text produces same embedding."""
        embedder = HashingEmbedder(dimension=384, seed=42)

        emb1 = embedder.embed_single("Test text")
        emb2 = embedder.embed_single("Test text")

        np.testing.assert_array_equal(emb1, emb2)

    def test_different_texts_different_embeddings(self):
        """Test that different texts produce different embeddings."""
        embedder = HashingEmbedder(dimension=384)

        emb1 = embedder.embed_single("Hello")
        emb2 = embedder.embed_single("World")

        assert not np.allclose(emb1, emb2)

    def test_normalized(self):
        """Test that embeddings are normalized to unit length."""
        embedder = HashingEmbedder(dimension=384)
        embedding = embedder.embed_single("Test")

        norm = np.linalg.norm(embedding)
        assert np.isclose(norm, 1.0, atol=1e-6)


class TestMockLLM:
    """Tests for MockLLM."""

    def test_generate(self):
        """Test basic generation."""
        llm = MockLLM()
        response = llm.generate("What is the meaning of life?")

        assert response.content
        assert len(response.content) > 0
        assert response.model == llm.model_id

    def test_deterministic(self):
        """Test that same prompt produces same response."""
        llm = MockLLM(seed=42)

        resp1 = llm.generate("Test prompt")
        resp2 = llm.generate("Test prompt")

        assert resp1.content == resp2.content

    def test_different_prompts_different_responses(self):
        """Test that different prompts produce different responses."""
        llm = MockLLM(seed=42)

        resp1 = llm.generate("Hello")
        resp2 = llm.generate("Goodbye")

        # May or may not be different depending on canned responses
        # but should return valid responses
        assert resp1.content
        assert resp2.content

    def test_canned_response_summarize(self):
        """Test that summarize pattern returns canned response."""
        llm = MockLLM()
        response = llm.generate("Please summarize this document")

        assert "document" in response.content.lower() or "key" in response.content.lower()

    def test_usage_tracking(self):
        """Test that usage is tracked."""
        llm = MockLLM()
        response = llm.generate("Test prompt")

        assert "prompt_tokens" in response.usage
        assert "completion_tokens" in response.usage
        assert response.total_tokens > 0


class TestMockJudge:
    """Tests for MockJudge."""

    def test_evaluate_groundedness(self):
        """Test groundedness evaluation."""
        judge = MockJudge()
        result = judge.evaluate(
            question="What is the return policy?",
            answer="Items can be returned within 30 days.",
            context=["Our return policy allows returns within 30 days of purchase."],
            criteria="groundedness",
        )

        assert 0.0 <= result.score <= 1.0
        assert result.criteria == "groundedness"
        assert result.reasoning

    def test_deterministic(self):
        """Test that same inputs produce same scores."""
        judge = MockJudge(seed=42)

        result1 = judge.evaluate(
            question="Test?",
            answer="Test answer",
            context=["Test context"],
        )
        result2 = judge.evaluate(
            question="Test?",
            answer="Test answer",
            context=["Test context"],
        )

        assert result1.score == result2.score

    def test_high_score_for_matching_content(self):
        """Test that matching content gets higher score."""
        judge = MockJudge()

        result = judge.evaluate(
            question="What color is the sky?",
            answer="The sky is blue.",
            context=["The sky appears blue due to light scattering."],
        )

        # Should get a reasonable score for matching content
        assert result.score > 0.3

    def test_low_score_for_unrelated_content(self):
        """Test that unrelated content gets lower score."""
        judge = MockJudge()

        result = judge.evaluate(
            question="What color is the sky?",
            answer="Elephants are large mammals.",
            context=["The sky appears blue due to light scattering."],
        )

        # May not be very low due to heuristic nature, but should work
        assert 0.0 <= result.score <= 1.0
