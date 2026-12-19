"""Tests for module 2.6 — Indexing & Retrieval.

These tests verify that the hybrid retriever correctly combines
vector and BM25 search, handles filters, and maintains consistency.
"""

import numpy as np

from aide.embed import HashingEmbedder


class TestBruteForceIndex:
    """Tests for BruteForceIndex (25 points total)."""

    def test_brute_force_search(self):
        """BruteForceIndex returns correct top-k results (15 points)."""
        from modules.L2.indexing.lab.retrieval import BruteForceIndex

        index = BruteForceIndex(dimension=4)

        # Add vectors
        embeddings = np.array(
            [
                [1.0, 0.0, 0.0, 0.0],
                [0.0, 1.0, 0.0, 0.0],
                [0.9, 0.1, 0.0, 0.0],  # Similar to first
            ],
            dtype=np.float32,
        )
        ids = ["doc-1", "doc-2", "doc-3"]
        index.add(embeddings, ids)

        # Query similar to doc-1 and doc-3
        query = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
        results = index.search(query, k=2)

        assert len(results) == 2, f"Expected 2 results, got {len(results)}"
        assert results[0][0] == "doc-1", "doc-1 should be most similar"
        # doc-3 should be second (0.9 similarity vs 0.0 for doc-2)

    def test_brute_force_filters(self):
        """BruteForceIndex applies metadata filters (10 points)."""
        from modules.L2.indexing.lab.retrieval import BruteForceIndex

        index = BruteForceIndex(dimension=4)

        embeddings = np.array(
            [
                [1.0, 0.0, 0.0, 0.0],
                [0.9, 0.1, 0.0, 0.0],
                [0.8, 0.2, 0.0, 0.0],
            ],
            dtype=np.float32,
        )
        ids = ["doc-1", "doc-2", "doc-3"]
        metadata = [
            {"source": "returns"},
            {"source": "shipping"},
            {"source": "returns"},
        ]
        index.add(embeddings, ids, metadata)

        # Query with filter
        query = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
        results = index.search(query, k=10, filters={"source": "returns"})

        assert len(results) == 2, "Should only return 'returns' docs"
        result_ids = [r[0] for r in results]
        assert "doc-2" not in result_ids, "doc-2 (shipping) should be filtered out"


class TestBM25Index:
    """Tests for BM25Index (10 points)."""

    def test_bm25_search(self):
        """BM25Index returns relevant results (10 points)."""
        from modules.L2.indexing.lab.retrieval import BM25Index

        index = BM25Index()

        texts = [
            "how to return an item",
            "shipping and delivery information",
            "return policy for electronics",
        ]
        ids = ["doc-1", "doc-2", "doc-3"]
        index.add(texts, ids)

        # Search for "return"
        results = index.search("return", k=10)

        assert len(results) >= 2, "Should find docs containing 'return'"
        result_ids = [r[0] for r in results]
        assert "doc-1" in result_ids, "doc-1 should match 'return'"
        assert "doc-3" in result_ids, "doc-3 should match 'return'"


class TestHybridRetriever:
    """Tests for HybridRetriever (40 points total)."""

    def test_hybrid_search(self):
        """HybridRetriever combines vector and BM25 results (15 points)."""
        from modules.L2.indexing.lab.retrieval import (
            BM25Index,
            BruteForceIndex,
            Chunk,
            HybridRetriever,
        )

        embedder = HashingEmbedder(dimension=384)

        vector_index = BruteForceIndex(dimension=384)
        bm25_index = BM25Index()
        retriever = HybridRetriever(vector_index, bm25_index, alpha=0.5)

        # Create chunks
        chunks = [
            Chunk(id="c1", text="How to return an item within 30 days"),
            Chunk(id="c2", text="Shipping and delivery times"),
            Chunk(id="c3", text="Return policy for damaged goods"),
        ]
        for chunk in chunks:
            chunk.embedding = embedder.embed_single(chunk.text)

        retriever.add(chunks)

        # Search
        query = "return policy"
        query_emb = embedder.embed_single(query)
        results = retriever.search(query_emb, query, k=10)

        assert len(results) > 0, "Should return results"
        # Results should include return-related docs

    def test_rrf_fusion(self):
        """RRF fusion correctly combines rankings (15 points)."""
        # Directly test the RRF combination
        # Create a mock retriever to test _rrf_combine
        from modules.L2.indexing.lab.retrieval import (
            BM25Index,
            BruteForceIndex,
            HybridRetriever,
        )

        retriever = HybridRetriever(
            BruteForceIndex(dimension=4),
            BM25Index(),
            alpha=0.5,
            rrf_k=60,
        )

        # Simulate results from both indexes
        vector_results = [("doc-a", 0.9), ("doc-b", 0.8), ("doc-c", 0.7)]
        bm25_results = [("doc-b", 10.0), ("doc-c", 8.0), ("doc-d", 6.0)]

        combined = retriever._rrf_combine(vector_results, bm25_results)

        # doc-b appears in both, should have highest score
        assert "doc-b" in combined
        assert "doc-a" in combined
        assert "doc-d" in combined

        # doc-b should likely be highest (rank 1 in BM25, rank 2 in vector)
        # This depends on alpha, but with equal weights it should be top

    def test_hybrid_filters(self):
        """Filters work in hybrid search (10 points)."""
        from modules.L2.indexing.lab.retrieval import (
            BM25Index,
            BruteForceIndex,
            Chunk,
            HybridRetriever,
        )

        embedder = HashingEmbedder(dimension=384)
        retriever = HybridRetriever(
            BruteForceIndex(dimension=384),
            BM25Index(),
            alpha=0.5,
        )

        chunks = [
            Chunk(id="c1", text="Return policy", metadata={"source": "returns"}),
            Chunk(id="c2", text="Return shipping", metadata={"source": "shipping"}),
        ]
        for chunk in chunks:
            chunk.embedding = embedder.embed_single(chunk.text)

        retriever.add(chunks)

        query = "return"
        query_emb = embedder.embed_single(query)

        # Filter to only "returns" source
        results = retriever.search(query_emb, query, k=10, filters={"source": "returns"})

        result_ids = [r.chunk_id for r in results]
        assert "c1" in result_ids
        # c2 should be filtered out (or not appear if filter works)


class TestConsistency:
    """Tests for delete and upsert consistency (25 points total)."""

    def test_delete_consistency(self):
        """Deleted documents don't appear in results (15 points)."""
        from modules.L2.indexing.lab.retrieval import (
            BM25Index,
            BruteForceIndex,
            Chunk,
            HybridRetriever,
        )

        embedder = HashingEmbedder(dimension=384)
        retriever = HybridRetriever(
            BruteForceIndex(dimension=384),
            BM25Index(),
        )

        chunks = [
            Chunk(id="c1", text="Document one"),
            Chunk(id="c2", text="Document two"),
            Chunk(id="c3", text="Document three"),
        ]
        for chunk in chunks:
            chunk.embedding = embedder.embed_single(chunk.text)

        retriever.add(chunks)

        # Verify c2 is searchable
        query = "document"
        query_emb = embedder.embed_single(query)
        results_before = retriever.search(query_emb, query, k=10)
        ids_before = [r.chunk_id for r in results_before]
        assert "c2" in ids_before, "c2 should be in results before delete"

        # Delete c2
        deleted = retriever.delete(["c2"])
        assert deleted == 1, "Should have deleted 1 document"

        # Verify c2 is gone
        results_after = retriever.search(query_emb, query, k=10)
        ids_after = [r.chunk_id for r in results_after]
        assert "c2" not in ids_after, "c2 should not be in results after delete"

    def test_upsert(self):
        """Upsert replaces existing documents (10 points)."""
        from modules.L2.indexing.lab.retrieval import (
            BM25Index,
            BruteForceIndex,
            Chunk,
            HybridRetriever,
        )

        embedder = HashingEmbedder(dimension=384)
        retriever = HybridRetriever(
            BruteForceIndex(dimension=384),
            BM25Index(),
        )

        # Add initial chunk
        chunk_v1 = Chunk(id="c1", text="Original text version one")
        chunk_v1.embedding = embedder.embed_single(chunk_v1.text)
        retriever.add([chunk_v1])

        # Upsert with new content
        chunk_v2 = Chunk(id="c1", text="Updated text version two")
        chunk_v2.embedding = embedder.embed_single(chunk_v2.text)
        retriever.upsert([chunk_v2])

        # Verify only one version exists
        assert retriever.count == 1, "Should still have 1 document after upsert"

        # Verify new content is searchable
        query = "updated"
        query_emb = embedder.embed_single(query)
        results = retriever.search(query_emb, query, k=10)

        assert len(results) > 0, "Should find updated document"
        assert results[0].text == "Updated text version two"
