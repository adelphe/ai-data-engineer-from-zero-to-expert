"""Tests for Module 2.5: Embeddings."""

import tempfile

import numpy as np
import pytest


class TestBasicEmbedding:
    """Tests for Part 1: Basic Embedding (20 points)."""

    def test_create_embedder(self):
        """Test creating a HashingEmbedder (10 points)."""
        from lab.embedder import create_embedder

        embedder = create_embedder(dimension=384)
        assert embedder.dimension == 384

        embedder_512 = create_embedder(dimension=512)
        assert embedder_512.dimension == 512

    def test_embed_texts(self):
        """Test embedding a list of texts (10 points)."""
        from lab.embedder import create_embedder, embed_texts

        embedder = create_embedder(dimension=384)
        texts = ["Hello world", "Goodbye world", "Test document"]

        embeddings = embed_texts(embedder, texts)

        assert embeddings.shape == (3, 384)
        assert embeddings.dtype == np.float32

        # Embeddings should be normalized
        norms = np.linalg.norm(embeddings, axis=1)
        np.testing.assert_array_almost_equal(norms, [1.0, 1.0, 1.0], decimal=5)


class TestBatching:
    """Tests for Part 2: Batching (20 points)."""

    def test_batching_embedder(self):
        """Test creating a batching embedder (10 points)."""
        from lab.embedder import create_batching_embedder, create_embedder

        base = create_embedder(dimension=384)
        batching = create_batching_embedder(base, batch_size=16)

        assert batching.batch_size == 16
        assert batching.dimension == 384

        # Should still produce correct embeddings
        texts = ["text " + str(i) for i in range(50)]
        embeddings = batching.embed(texts)
        assert embeddings.shape == (50, 384)

    def test_count_batches(self):
        """Test batch count calculation (10 points)."""
        from lab.embedder import count_batches

        assert count_batches(100, 32) == 4  # 32 + 32 + 32 + 4
        assert count_batches(64, 32) == 2  # Exact fit
        assert count_batches(1, 32) == 1  # Single item
        assert count_batches(0, 32) == 0  # Empty
        assert count_batches(33, 32) == 2  # One over


class TestCaching:
    """Tests for Part 3: Caching (30 points)."""

    def test_caching_embedder(self):
        """Test creating a caching embedder (10 points)."""
        from lab.embedder import create_caching_embedder, create_embedder

        base = create_embedder(dimension=384)
        caching = create_caching_embedder(base, model_version="1.0")

        assert caching.model_version == "1.0"
        assert caching.dimension == 384

    def test_cache_hit(self):
        """Test cache hit on repeated embedding (10 points)."""
        from lab.embedder import (
            create_caching_embedder,
            create_embedder,
            embed_with_cache,
            get_cache_stats,
        )

        base = create_embedder(dimension=384)
        caching = create_caching_embedder(base, model_version="1.0")

        texts = ["Hello world"]
        doc_ids = ["doc-001"]

        # First embed - cache miss
        emb1 = embed_with_cache(caching, texts, doc_ids)

        # Second embed - cache hit
        emb2 = embed_with_cache(caching, texts, doc_ids)

        # Embeddings should be identical
        np.testing.assert_array_equal(emb1, emb2)

        stats = get_cache_stats(caching)
        assert stats["hits"] == 1
        assert stats["misses"] == 1

    def test_cache_miss_on_change(self):
        """Test cache miss when content changes (10 points)."""
        from lab.embedder import (
            create_caching_embedder,
            create_embedder,
            embed_with_cache,
            get_cache_stats,
        )

        base = create_embedder(dimension=384)
        caching = create_caching_embedder(base, model_version="1.0")

        doc_ids = ["doc-001"]

        # First embed with original content
        embed_with_cache(caching, ["Original content"], doc_ids)

        # Second embed with changed content - should be cache miss
        embed_with_cache(caching, ["Changed content"], doc_ids)

        stats = get_cache_stats(caching)
        assert stats["misses"] == 2  # Both are misses


class TestCacheStats:
    """Test cache statistics."""

    def test_cache_stats(self):
        """Test cache statistics (10 points)."""
        from lab.embedder import (
            create_caching_embedder,
            create_embedder,
            embed_with_cache,
            get_cache_stats,
        )

        base = create_embedder(dimension=384)
        caching = create_caching_embedder(base, model_version="1.0")

        # Initial stats
        stats = get_cache_stats(caching)
        assert stats["hits"] == 0
        assert stats["misses"] == 0
        assert stats["hit_rate"] == 0.0

        # After some operations
        embed_with_cache(caching, ["Text 1"], ["doc-001"])  # miss
        embed_with_cache(caching, ["Text 1"], ["doc-001"])  # hit
        embed_with_cache(caching, ["Text 2"], ["doc-002"])  # miss

        stats = get_cache_stats(caching)
        assert stats["hits"] == 1
        assert stats["misses"] == 2
        assert stats["hit_rate"] == pytest.approx(1 / 3)


class TestModelVersioning:
    """Tests for Part 4: Model Versioning (30 points)."""

    def test_content_hash(self):
        """Test content hashing (5 points)."""
        from lab.embedder import compute_content_hash

        hash1 = compute_content_hash("Hello world")
        hash2 = compute_content_hash("Hello world")
        hash3 = compute_content_hash("Different content")

        # Same content = same hash
        assert hash1 == hash2

        # Different content = different hash
        assert hash1 != hash3

        # Should be hex string
        assert all(c in "0123456789abcdef" for c in hash1)

    def test_needs_reembedding(self):
        """Test detecting changed content (5 points)."""
        from lab.embedder import (
            create_caching_embedder,
            create_embedder,
            embed_with_cache,
            needs_reembedding,
        )

        base = create_embedder(dimension=384)
        caching = create_caching_embedder(base, model_version="1.0")

        # First, nothing is cached
        assert needs_reembedding(caching, "doc-001", "Some content")

        # Embed the content
        embed_with_cache(caching, ["Some content"], ["doc-001"])

        # Same content - doesn't need re-embedding
        assert not needs_reembedding(caching, "doc-001", "Some content")

        # Changed content - needs re-embedding
        assert needs_reembedding(caching, "doc-001", "Different content")

    def test_versioned_pipeline(self):
        """Test creating a versioned pipeline (5 points)."""
        from lab.embedder import create_versioned_pipeline, embed_with_cache

        with tempfile.TemporaryDirectory() as tmpdir:
            pipeline = create_versioned_pipeline(
                cache_dir=tmpdir,
                model_version="2.0",
                batch_size=16,
            )

            assert pipeline.model_version == "2.0"
            assert pipeline.dimension == 384

            # Should work for embedding
            texts = ["Test document"]
            ids = ["doc-001"]
            embeddings = embed_with_cache(pipeline, texts, ids)
            assert embeddings.shape == (1, 384)

    def test_version_invalidation(self):
        """Test that different versions don't share cache (5 points)."""
        from lab.embedder import (
            create_caching_embedder,
            create_embedder,
            embed_with_cache,
            get_cache_stats,
        )

        base = create_embedder(dimension=384)

        v1 = create_caching_embedder(base, model_version="1.0")
        v2 = create_caching_embedder(base, model_version="2.0")

        texts = ["Same text"]
        doc_ids = ["doc-001"]

        # Embed with v1
        embed_with_cache(v1, texts, doc_ids)

        # Embed with v2 - should be cache miss (different version)
        embed_with_cache(v2, texts, doc_ids)

        # v1 should have 1 miss, v2 should have 1 miss
        assert get_cache_stats(v1)["misses"] == 1
        assert get_cache_stats(v2)["misses"] == 1
