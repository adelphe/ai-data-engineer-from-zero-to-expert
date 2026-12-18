"""Vector indexing and hybrid retrieval.

This module provides components for building search systems:
- VectorIndex: Protocol for vector similarity search
- BruteForceIndex: Reference implementation using exhaustive search
- LanceDBIndex: Production-ready vector index using LanceDB
- BM25Index: Lexical search using BM25 algorithm
- HybridRetriever: Combines vector and lexical search with RRF

Key concepts:
- Approximate Nearest Neighbor (ANN): Fast similarity search
- BM25: Term frequency-based ranking
- Reciprocal Rank Fusion (RRF): Combining multiple rankings
- Metadata filtering: Restricting search to matching documents

Example:
    >>> from aide.index import HybridRetriever, BruteForceIndex, BM25Index
    >>> retriever = HybridRetriever(
    ...     vector_index=BruteForceIndex(dimension=384),
    ...     bm25_index=BM25Index(),
    ...     alpha=0.5,
    ... )
    >>> retriever.add(chunks)
    >>> results = retriever.search(query_embedding, query_text, k=10)
"""

from .base import Chunk, SearchResult, VectorIndex
from .bm25 import BM25Index
from .brute_force import BruteForceIndex
from .hybrid import HybridRetriever

__all__ = [
    "Chunk",
    "SearchResult",
    "VectorIndex",
    "BruteForceIndex",
    "BM25Index",
    "HybridRetriever",
]
