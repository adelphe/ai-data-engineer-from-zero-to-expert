"""Near-duplicate detection using MinHash and LSH.

This module provides tools for detecting near-duplicate documents
using locality-sensitive hashing (LSH) with MinHash signatures.

MinHash provides efficient approximate Jaccard similarity estimation,
while LSH enables fast candidate identification without comparing
all document pairs.

Introduced in Module 2.3 (Document Processing).
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from typing import Any

import numpy as np


def _tokenize(text: str, ngram_size: int = 3) -> set[str]:
    """Tokenize text into character n-grams (shingles).

    Args:
        text: Text to tokenize.
        ngram_size: Size of character n-grams.

    Returns:
        Set of unique n-grams.
    """
    # Normalize text
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    text = text.strip()

    if len(text) < ngram_size:
        return {text} if text else set()

    # Generate n-grams
    ngrams = set()
    for i in range(len(text) - ngram_size + 1):
        ngrams.add(text[i : i + ngram_size])

    return ngrams


class MinHasher:
    """Compute MinHash signatures for documents.

    MinHash is a locality-sensitive hashing technique that estimates
    Jaccard similarity between sets. The signature is a fixed-size
    representation that can be compared efficiently.

    Example:
        >>> hasher = MinHasher(num_hashes=128)
        >>> sig1 = hasher.compute("The quick brown fox")
        >>> sig2 = hasher.compute("The quick brown dog")
        >>> similarity = hasher.estimate_similarity(sig1, sig2)
        >>> similarity > 0.5  # High similarity
        True
    """

    def __init__(
        self,
        num_hashes: int = 128,
        ngram_size: int = 3,
        seed: int = 42,
    ) -> None:
        """Initialize the MinHasher.

        Args:
            num_hashes: Number of hash functions (signature size).
            ngram_size: Size of character n-grams for shingling.
            seed: Random seed for hash function generation.
        """
        self.num_hashes = num_hashes
        self.ngram_size = ngram_size
        self.seed = seed

        # Generate hash function parameters
        rng = np.random.default_rng(seed)
        # Using the form h(x) = (a*x + b) mod p
        self._p = (1 << 31) - 1  # Large prime
        self._a = rng.integers(1, self._p, size=num_hashes, dtype=np.int64)
        self._b = rng.integers(0, self._p, size=num_hashes, dtype=np.int64)

    def _hash_shingle(self, shingle: str, hash_idx: int) -> int:
        """Hash a shingle using the specified hash function."""
        # Get a numeric value from the shingle
        h = int(hashlib.md5(shingle.encode()).hexdigest(), 16) % self._p
        # Apply the hash function
        return int((self._a[hash_idx] * h + self._b[hash_idx]) % self._p)

    def compute(self, text: str) -> np.ndarray:
        """Compute MinHash signature for a document.

        Args:
            text: Document text.

        Returns:
            MinHash signature as numpy array of shape (num_hashes,).
        """
        shingles = _tokenize(text, self.ngram_size)

        if not shingles:
            # Empty document - return max values
            return np.full(self.num_hashes, np.iinfo(np.int64).max, dtype=np.int64)

        # Initialize signature with max values
        signature = np.full(self.num_hashes, np.iinfo(np.int64).max, dtype=np.int64)

        # For each shingle, update the minimum hash for each function
        for shingle in shingles:
            for i in range(self.num_hashes):
                h = self._hash_shingle(shingle, i)
                if h < signature[i]:
                    signature[i] = h

        return signature

    def estimate_similarity(
        self,
        sig1: np.ndarray,
        sig2: np.ndarray,
    ) -> float:
        """Estimate Jaccard similarity from MinHash signatures.

        Args:
            sig1: First signature.
            sig2: Second signature.

        Returns:
            Estimated Jaccard similarity (0.0 to 1.0).
        """
        return float(np.mean(sig1 == sig2))


@dataclass
class DuplicateGroup:
    """A group of near-duplicate documents.

    Attributes:
        canonical_id: ID of the canonical (primary) document.
        duplicate_ids: IDs of documents that are duplicates of the canonical.
        similarity: Average similarity within the group.
    """

    canonical_id: str
    duplicate_ids: list[str] = field(default_factory=list)
    similarity: float = 0.0

    @property
    def all_ids(self) -> list[str]:
        """Get all document IDs in this group."""
        return [self.canonical_id] + self.duplicate_ids

    @property
    def size(self) -> int:
        """Get the number of documents in this group."""
        return len(self.all_ids)


class NearDuplicateDetector:
    """Detect near-duplicate documents using LSH.

    Uses MinHash for signature computation and LSH (Locality-Sensitive
    Hashing) for efficient candidate identification. LSH bands similar
    documents into the same bucket, reducing the number of comparisons.

    Example:
        >>> detector = NearDuplicateDetector(threshold=0.8)
        >>> detector.add("doc1", "The quick brown fox jumps over the lazy dog")
        >>> detector.add("doc2", "The quick brown fox leaps over the lazy dog")
        >>> detector.add("doc3", "Something completely different")
        >>> groups = detector.find_duplicates()
        >>> len(groups)  # doc1 and doc2 are near-duplicates
        1
    """

    def __init__(
        self,
        threshold: float = 0.8,
        num_hashes: int = 128,
        num_bands: int = 16,
        ngram_size: int = 3,
        seed: int = 42,
    ) -> None:
        """Initialize the detector.

        Args:
            threshold: Similarity threshold for near-duplicates (0.0-1.0).
            num_hashes: Number of hash functions for MinHash.
            num_bands: Number of LSH bands. More bands = more candidates.
            ngram_size: Size of character n-grams.
            seed: Random seed.
        """
        self.threshold = threshold
        self.num_bands = num_bands
        self.rows_per_band = num_hashes // num_bands

        self.hasher = MinHasher(
            num_hashes=num_hashes,
            ngram_size=ngram_size,
            seed=seed,
        )

        # Document storage
        self._documents: dict[str, str] = {}  # id -> text
        self._signatures: dict[str, np.ndarray] = {}  # id -> signature

        # LSH buckets: band_idx -> bucket_hash -> [doc_ids]
        self._buckets: dict[int, dict[int, list[str]]] = {
            i: {} for i in range(num_bands)
        }

    def _band_hash(self, signature: np.ndarray, band_idx: int) -> int:
        """Hash a band of the signature."""
        start = band_idx * self.rows_per_band
        end = start + self.rows_per_band
        band = signature[start:end]
        return hash(tuple(band.tolist()))

    def add(self, doc_id: str, text: str) -> None:
        """Add a document to the detector.

        Args:
            doc_id: Unique document identifier.
            text: Document text.
        """
        self._documents[doc_id] = text
        signature = self.hasher.compute(text)
        self._signatures[doc_id] = signature

        # Add to LSH buckets
        for band_idx in range(self.num_bands):
            bucket_hash = self._band_hash(signature, band_idx)
            if bucket_hash not in self._buckets[band_idx]:
                self._buckets[band_idx][bucket_hash] = []
            self._buckets[band_idx][bucket_hash].append(doc_id)

    def get_candidates(self, doc_id: str) -> set[str]:
        """Get candidate duplicates for a document.

        Uses LSH to find documents that share at least one bucket.

        Args:
            doc_id: Document to find candidates for.

        Returns:
            Set of candidate document IDs (excluding the query doc).
        """
        if doc_id not in self._signatures:
            return set()

        signature = self._signatures[doc_id]
        candidates: set[str] = set()

        for band_idx in range(self.num_bands):
            bucket_hash = self._band_hash(signature, band_idx)
            if bucket_hash in self._buckets[band_idx]:
                candidates.update(self._buckets[band_idx][bucket_hash])

        candidates.discard(doc_id)
        return candidates

    def compute_similarity(self, doc_id1: str, doc_id2: str) -> float:
        """Compute similarity between two documents.

        Args:
            doc_id1: First document ID.
            doc_id2: Second document ID.

        Returns:
            Estimated Jaccard similarity.
        """
        sig1 = self._signatures.get(doc_id1)
        sig2 = self._signatures.get(doc_id2)

        if sig1 is None or sig2 is None:
            return 0.0

        return self.hasher.estimate_similarity(sig1, sig2)

    def find_duplicates(self) -> list[DuplicateGroup]:
        """Find all near-duplicate groups.

        Returns:
            List of DuplicateGroup objects.
        """
        # Track which documents have been assigned to a group
        assigned: set[str] = set()
        groups: list[DuplicateGroup] = []

        # Process documents in order
        for doc_id in self._documents:
            if doc_id in assigned:
                continue

            # Find candidates
            candidates = self.get_candidates(doc_id)
            if not candidates:
                continue

            # Check similarity for each candidate
            duplicates: list[tuple[str, float]] = []
            for candidate_id in candidates:
                if candidate_id in assigned:
                    continue

                similarity = self.compute_similarity(doc_id, candidate_id)
                if similarity >= self.threshold:
                    duplicates.append((candidate_id, similarity))

            if duplicates:
                # Create group
                duplicate_ids = [d[0] for d in duplicates]
                avg_similarity = sum(d[1] for d in duplicates) / len(duplicates)

                group = DuplicateGroup(
                    canonical_id=doc_id,
                    duplicate_ids=duplicate_ids,
                    similarity=avg_similarity,
                )
                groups.append(group)

                # Mark all as assigned
                assigned.add(doc_id)
                assigned.update(duplicate_ids)

        return groups

    def is_duplicate(self, doc_id1: str, doc_id2: str) -> bool:
        """Check if two documents are near-duplicates.

        Args:
            doc_id1: First document ID.
            doc_id2: Second document ID.

        Returns:
            True if similarity >= threshold.
        """
        return self.compute_similarity(doc_id1, doc_id2) >= self.threshold

    def clear(self) -> None:
        """Clear all stored documents."""
        self._documents.clear()
        self._signatures.clear()
        self._buckets = {i: {} for i in range(self.num_bands)}
