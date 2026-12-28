# 2.4 — Chunking Strategies

| Level | Type | Time | Prerequisites | Competencies | Foundations |
|-------|------|------|---------------|--------------|-------------|
| L2 | Build | 4–5 hours | 2.3 | C08 Chunking Strategies | F2 Data Quality |

## Learning Objectives

After completing this module, you will be able to:

1. **Implement** fixed-size, recursive, structure-aware, and semantic chunking
2. **Generate** stable chunk IDs for consistent retrieval across re-indexing
3. **Configure** chunk size and overlap for different use cases
4. **Preserve** document structure (sections, paragraphs) during chunking
5. **Compare** chunking strategies and their impact on retrieval quality

## The Problem

NorthPeak indexed their 10,000-page knowledge base using fixed 500-character chunks. When customers ask "What's the warranty on hiking boots?", the RAG system retrieves:

1. A chunk ending with "...30-day warranty on" (cut mid-sentence)
2. A chunk starting with "hiking boots and backpacks..." (missing context)
3. A chunk from the middle of a table (unreadable without headers)

The result: fragmented, context-less chunks that the LLM can't use effectively.

**The cost:** A major SaaS company found that switching from fixed to structure-aware chunking improved their answer accuracy by 23% without any model changes.

## The Concept

Chunking transforms parsed documents into smaller pieces suitable for embedding and retrieval. The chunking strategy significantly affects retrieval quality.

### Chunking Strategies

```mermaid
graph TD
    subgraph Strategies["Chunking Strategies"]
        F["Fixed<br/>Split every N chars"]
        R["Recursive<br/>Try paragraphs, then sentences"]
        S["Structure-Aware<br/>Respect headings/sections"]
        SM["Semantic<br/>Complete sentences only"]
    end

    subgraph Quality["Quality Trade-offs"]
        F -->|"Fast, predictable"| FQ["May cut mid-sentence"]
        R -->|"Better breaks"| RQ["More complex"]
        S -->|"Best context"| SQ["Needs parsed structure"]
        SM -->|"Natural units"| SMQ["Variable sizes"]
    end
```

### Key Concepts

**Chunk Size**: Larger chunks provide more context but may dilute relevance. Smaller chunks are more precise but may lack context. Typical range: 256-1024 characters.

**Overlap**: Repeating content between chunks helps maintain context across boundaries. Typical range: 10-20% of chunk size.

**Stable IDs**: Chunk IDs should be deterministic so that re-indexing doesn't create duplicate embeddings.

**Metadata**: Each chunk carries metadata linking it to its source document, section, and position.

## Build It

### Step 1: Fixed Chunker

```python
# aide/chunk/fixed.py
class FixedChunker:
    def __init__(self, chunk_size: int = 512, overlap: int = 50):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk(self, text: str, document_id: str) -> list[Chunk]:
        # Split at fixed intervals with overlap
```

### Step 2: Recursive Chunker

```python
# aide/chunk/recursive.py
class RecursiveChunker:
    SEPARATORS = ["\n\n", "\n", ". ", " ", ""]

    def chunk(self, text: str, document_id: str) -> list[Chunk]:
        # Try splitting by paragraphs first, then sentences, etc.
```

### Step 3: Structure-Aware Chunker

```python
# aide/chunk/structure.py
class StructureAwareChunker:
    def chunk_document(self, document: ParsedDocument) -> list[Chunk]:
        # Use sections as natural boundaries
        # Split large sections with recursive chunker
```

### Step 4: Semantic Chunker

```python
# aide/chunk/semantic.py
class SemanticChunker:
    def chunk(self, text: str, document_id: str) -> list[Chunk]:
        # Split into sentences first
        # Group sentences into chunks
```

## Use It

```bash
# Compare chunking strategies
python -m lab.chunker_comparison

# Output:
# Fixed (512): 45 chunks, avg 489 chars
# Recursive: 42 chunks, avg 523 chars
# Structure-aware: 38 chunks, avg 567 chars
# Semantic: 40 chunks, avg 534 chars
```

## In Industry

**LangChain splitters:**
```python
from langchain.text_splitter import (
    CharacterTextSplitter,
    RecursiveCharacterTextSplitter,
    MarkdownHeaderTextSplitter,
    SentenceTransformersTokenTextSplitter,
)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    separators=["\n\n", "\n", ". ", " ", ""],
)
```

**LlamaIndex node parsers:**
```python
from llama_index.core.node_parser import (
    SentenceSplitter,
    SemanticSplitterNodeParser,
)

parser = SentenceSplitter(chunk_size=1024, chunk_overlap=200)
```

## Ship It

This module adds `aide/chunk/` with:
- `base.py`: Chunk, ChunkConfig, ChunkMetadata dataclasses
- `fixed.py`: FixedChunker
- `recursive.py`: RecursiveChunker
- `structure.py`: StructureAwareChunker
- `semantic.py`: SemanticChunker

Module 2.5 (Embeddings) will embed these chunks for retrieval.

## Failure Modes & Debugging

| Failure | Symptom | Detection | Foundation |
|---------|---------|-----------|------------|
| **Chunks too small** | Poor retrieval, lost context | Avg chunk size < 100 | F2 |
| **Chunks too large** | Diluted relevance | Avg chunk size > 2000 | F2 |
| **Cut mid-sentence** | Incoherent chunks | Manual review sample | F2 |
| **Duplicate IDs** | Index corruption | Check ID uniqueness | F2 |

## Going Deeper

**Token-based chunking**: For LLMs with token limits, chunk by tokens not characters. Libraries like tiktoken help count tokens accurately.

**Semantic chunking**: Use embeddings to find natural break points where meaning shifts.

**Parent-child chunks**: Store both large (context) and small (retrieval) chunks, linking them together.

## Lab

See [LAB.md](LAB.md) for the hands-on exercise.

## Exercises

See [exercises.md](exercises.md) for additional practice.

## Check Yourself

See [quiz.md](quiz.md) for the knowledge check.

## Key Terms

| Term | What People Say | Precise Definition |
|------|-----------------|-------------------|
| **Chunk** | "piece of text" | A segment of a document sized for embedding, with metadata |
| **Overlap** | "sliding window" | Repeated content between consecutive chunks for context |
| **Stable ID** | "deterministic ID" | An identifier that doesn't change across re-indexing |

## Further Reading

- [Chunking Strategies for LLM Applications](https://www.pinecone.io/learn/chunking-strategies/) - Pinecone guide
- [LangChain Text Splitters](https://python.langchain.com/docs/how_to/recursive_text_splitter/) - Documentation
- [Semantic Chunking with Embeddings](https://www.llamaindex.ai/blog/evaluating-the-ideal-chunk-size-for-a-rag-system-using-llamaindex-6207e5d3fec5) - LlamaIndex blog
