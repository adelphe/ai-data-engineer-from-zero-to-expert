# Lab 2.3: Document Processing Pipeline

Build a document processing pipeline that parses HTML and Markdown, detects near-duplicates, and removes boilerplate.

## Context

NorthPeak has accumulated documents from multiple sources:
- Wiki pages (Markdown)
- Help center articles (HTML)
- Internal guides (mixed formats)

Many documents have:
- Duplicate or near-duplicate versions
- Boilerplate headers/footers
- Inconsistent formatting

Your task is to build a processing pipeline that cleans and deduplicates this content.

## Tasks

### Task 1: Parse HTML Documents (15 points)

Implement `parse_html_document()` to extract structure from HTML:

```python
def parse_html_document(html_content: str, doc_id: str) -> ParsedDocument:
    """Parse HTML and extract sections, tables, and clean text."""
```

**Acceptance criteria:**
- Extract all headings (h1-h6) with hierarchy
- Extract tables with headers and rows
- Remove script/style/nav/footer content
- Return clean text without HTML tags

### Task 2: Parse Markdown Documents (15 points)

Implement `parse_markdown_document()` to extract structure from Markdown:

```python
def parse_markdown_document(md_content: str, doc_id: str) -> ParsedDocument:
    """Parse Markdown and extract sections, tables, and clean text."""
```

**Acceptance criteria:**
- Extract headings (# to ######)
- Extract tables (| header | format)
- Extract links [text](url)
- Return clean text without Markdown syntax

### Task 3: Compute MinHash Signatures (20 points)

Implement `compute_minhash()` to create document signatures:

```python
def compute_minhash(text: str, num_hashes: int = 128) -> np.ndarray:
    """Compute MinHash signature for near-duplicate detection."""
```

**Acceptance criteria:**
- Tokenize into character 3-grams
- Use provided hash functions
- Return array of shape (num_hashes,)
- Same text must produce same signature

### Task 4: Detect Near-Duplicates (20 points)

Implement `find_near_duplicates()` to group similar documents:

```python
def find_near_duplicates(
    documents: list[tuple[str, str]],  # (id, text) pairs
    threshold: float = 0.8,
) -> list[DuplicateGroup]:
    """Find groups of near-duplicate documents."""
```

**Acceptance criteria:**
- Use MinHash signatures for efficiency
- Group documents with similarity >= threshold
- Return canonical document and duplicates
- Handle empty documents gracefully

### Task 5: Remove Boilerplate (15 points)

Implement `remove_boilerplate()` to clean documents:

```python
def remove_boilerplate(
    text: str,
    patterns: list[str] | None = None,
) -> str:
    """Remove boilerplate content from text."""
```

**Acceptance criteria:**
- Remove copyright notices
- Remove navigation/contact sections
- Preserve main content
- Handle edge cases (empty text, all boilerplate)

### Task 6: Full Processing Pipeline (15 points)

Implement `process_document_collection()` to orchestrate everything:

```python
def process_document_collection(
    documents: list[Document],
) -> ProcessingResult:
    """Process a collection of documents end-to-end."""
```

**Acceptance criteria:**
- Parse each document based on content type
- Remove boilerplate from each
- Detect and mark near-duplicates
- Return structured results with statistics

## Acceptance Criteria Table

| Criterion | Test | Points |
|-----------|------|--------|
| HTML headings extracted | `test_html_headings` | 5 |
| HTML tables extracted | `test_html_tables` | 5 |
| HTML clean text | `test_html_clean_text` | 5 |
| Markdown headings extracted | `test_markdown_headings` | 5 |
| Markdown tables extracted | `test_markdown_tables` | 5 |
| Markdown links extracted | `test_markdown_links` | 5 |
| MinHash deterministic | `test_minhash_deterministic` | 5 |
| MinHash similarity estimate | `test_minhash_similarity` | 10 |
| MinHash different docs | `test_minhash_different` | 5 |
| Near-dup finds duplicates | `test_neardup_finds` | 10 |
| Near-dup respects threshold | `test_neardup_threshold` | 10 |
| Boilerplate copyright removed | `test_boilerplate_copyright` | 5 |
| Boilerplate preserves content | `test_boilerplate_preserves` | 5 |
| Boilerplate edge cases | `test_boilerplate_edge` | 5 |
| Pipeline processes all | `test_pipeline_all` | 10 |
| Pipeline stats correct | `test_pipeline_stats` | 5 |
| **Total** | | **100** |

## How to Run

```bash
# Generate test data
python -m lab.generate_data

# Run your implementation
python -m lab.document_processor

# Run tests
make lab M=2.3

# Grade your work
make grade M=2.3
```

## Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `KeyError: 'sections'` | ParsedDocument missing fields | Initialize all fields in dataclass |
| `IndexError` in MinHash | Empty shingle set | Handle empty text case |
| `0.0 similarity for identical` | Hash function not deterministic | Use fixed seed |
| `All content removed` | Overly aggressive boilerplate | Check removal ratio |

## Stretch Goals (Ungraded)

1. **PDF parsing**: Add support for PDF documents using pdfplumber
2. **Semantic dedup**: Use embeddings for semantic similarity
3. **Learning boilerplate**: Learn patterns from corpus statistics
4. **Table structure**: Preserve table structure for later chunking
