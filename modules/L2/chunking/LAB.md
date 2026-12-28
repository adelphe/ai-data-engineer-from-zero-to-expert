# Lab 2.4: Chunking Strategies

Build and compare different chunking strategies for document retrieval.

## Context

NorthPeak needs to chunk their knowledge base for embedding. Different documents need different strategies:
- FAQ pages: semantic chunking (complete Q&A pairs)
- Policy documents: structure-aware (sections matter)
- Product descriptions: fixed/recursive (uniform content)

## Tasks

### Task 1: Fixed Chunker (15 points)
Implement `chunk_fixed()` to split text at fixed intervals with overlap.

### Task 2: Recursive Chunker (20 points)
Implement `chunk_recursive()` to split using a hierarchy of separators.

### Task 3: Semantic Chunker (20 points)
Implement `chunk_semantic()` to split at sentence boundaries.

### Task 4: Structure-Aware Chunker (20 points)
Implement `chunk_structure()` to respect document sections.

### Task 5: Stable Chunk IDs (10 points)
Implement `generate_chunk_id()` to create deterministic IDs.

### Task 6: Compare Strategies (15 points)
Implement `compare_chunkers()` to analyze different strategies on the same document.

## Acceptance Criteria

| Criterion | Test | Points |
|-----------|------|--------|
| Fixed respects size | `test_fixed_size` | 10 |
| Fixed overlap works | `test_fixed_overlap` | 5 |
| Recursive uses separators | `test_recursive_separators` | 10 |
| Recursive respects size | `test_recursive_size` | 10 |
| Semantic complete sentences | `test_semantic_sentences` | 10 |
| Semantic groups properly | `test_semantic_groups` | 10 |
| Structure uses sections | `test_structure_sections` | 10 |
| Structure splits large | `test_structure_large` | 10 |
| IDs are deterministic | `test_id_deterministic` | 10 |
| Compare returns stats | `test_compare_stats` | 15 |
| **Total** | | **100** |

## How to Run

```bash
make lab M=2.4
make grade M=2.4
```
