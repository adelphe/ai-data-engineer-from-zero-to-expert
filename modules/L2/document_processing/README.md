# 2.3 — Document Processing

| Level | Type | Time | Prerequisites | Competencies | Foundations |
|-------|------|------|---------------|--------------|-------------|
| L2 | Build | 5–6 hours | 2.2 | C07 Document Processing | F2 Data Quality |

## Learning Objectives

After completing this module, you will be able to:

1. **Parse** HTML and Markdown documents to extract clean text and structure
2. **Extract** headings, sections, tables, and links from documents
3. **Detect** near-duplicate documents using MinHash and LSH
4. **Remove** boilerplate content that pollutes retrieval results
5. **Build** a document processing pipeline that handles multiple formats

## The Problem

NorthPeak's internal wiki has 10,000 pages, their Google Drive has 5,000 documents, and the help center has 2,000 articles. When customers ask questions like "What's the return policy?", the RAG system retrieves:

1. **The actual return policy** (good)
2. **A draft from 2019 that was never deleted** (outdated duplicate)
3. **The return policy with the entire navigation bar and footer** (boilerplate)
4. **An HR memo that happens to mention "returns"** (irrelevant)

The result: confused answers that mix current and outdated information, wasted token budget on navigation menus, and poor retrieval precision.

**The cost:** A major retailer found that 23% of their knowledge base was near-duplicate content. After deduplication, their RAG accuracy improved by 15% and embedding storage costs dropped by 20%.

## The Concept

Document processing transforms raw HTML, Markdown, PDF, and DOCX files into clean, structured text suitable for chunking and embedding. This involves four key operations:

### 1. Parsing: Extracting Structure

Different formats encode structure differently:

```mermaid
graph LR
    subgraph Input["Raw Documents"]
        HTML["HTML<br/>&lt;h1&gt;, &lt;p&gt;, &lt;table&gt;"]
        MD["Markdown<br/>#, *, |---|"]
        PDF["PDF<br/>Font sizes, positions"]
    end

    subgraph Parser["Parsers"]
        HP["HTML Parser"]
        MP["Markdown Parser"]
        PP["PDF Parser"]
    end

    subgraph Output["Structured Output"]
        S["Sections"]
        T["Tables"]
        L["Links"]
        TX["Clean Text"]
    end

    HTML --> HP
    MD --> MP
    PDF --> PP

    HP --> S & T & L & TX
    MP --> S & T & L & TX
    PP --> S & T & TX
```

A good parser:
- Extracts **headings** with their hierarchy (h1 > h2 > h3)
- Preserves **semantic structure** (sections, lists, definitions)
- Identifies **tables** and their headers
- Extracts **links** for reference tracking
- Removes **markup** while keeping content

### 2. Near-Duplicate Detection with MinHash/LSH

Exact deduplication (identical hashes) catches only perfect copies. Near-duplicate detection finds documents that are *almost* the same:

- Same content with different formatting
- Updated versions with minor changes
- Templates with filled-in values
- Copy-pasted sections across documents

**MinHash** provides an efficient way to estimate **Jaccard similarity** between documents:

```python
# Jaccard similarity = |A ∩ B| / |A ∪ B|
# For documents as sets of shingles (n-grams)

doc1_shingles = {"the", "he ", "e q", " qu", "qui", "uic", "ick", ...}
doc2_shingles = {"the", "he ", "e q", " qu", "qui", "uic", "ick", ...}

jaccard = len(doc1_shingles & doc2_shingles) / len(doc1_shingles | doc2_shingles)
```

The problem: comparing all document pairs is O(n²). For 10,000 documents, that's 50 million comparisons.

**MinHash** reduces each document to a fixed-size signature:

```python
# Instead of storing all shingles, compute a signature
signature = [min(hash_1(shingles)), min(hash_2(shingles)), ..., min(hash_k(shingles))]

# Signature comparison approximates Jaccard similarity
# If signatures have 80% matching values → ~80% Jaccard similarity
```

**LSH (Locality-Sensitive Hashing)** further reduces comparisons by grouping similar documents into buckets:

```mermaid
graph TD
    subgraph Documents
        D1["Doc 1"]
        D2["Doc 2"]
        D3["Doc 3"]
        D4["Doc 4"]
    end

    subgraph Signatures["MinHash Signatures"]
        S1["[3, 7, 2, 9, 1, 4, 8, 2]"]
        S2["[3, 7, 2, 9, 5, 4, 8, 6]"]
        S3["[1, 2, 5, 8, 3, 7, 1, 9]"]
        S4["[3, 7, 2, 9, 1, 4, 8, 2]"]
    end

    subgraph Bands["LSH Bands"]
        B1["Band 1: [3,7]"]
        B2["Band 2: [2,9]"]
    end

    subgraph Buckets["Hash Buckets"]
        BK1["Bucket A: D1, D2, D4"]
        BK2["Bucket B: D3"]
    end

    D1 --> S1
    D2 --> S2
    D3 --> S3
    D4 --> S4

    S1 & S2 & S4 --> B1 --> BK1
    S3 --> B1 --> BK2
```

Documents in the same bucket are **candidates** for detailed comparison. This reduces O(n²) to nearly O(n).

### 3. Boilerplate Removal

Boilerplate is repeated content that appears across many documents but adds no value for retrieval:

- Navigation menus and footers
- Copyright notices and legal disclaimers
- "Contact us" sections
- Cookie consent banners
- Template headers and signatures

**Detection strategies:**

1. **Pattern matching**: Known patterns like "Copyright © 2024"
2. **Frequency analysis**: Content appearing in >10% of documents
3. **Position heuristics**: First/last 5 lines of documents
4. **DOM structure**: HTML elements like `<nav>`, `<footer>`, `<aside>`

### 4. The Processing Pipeline

```mermaid
flowchart LR
    Raw["Raw Document"] --> Parse["Parse"]
    Parse --> Extract["Extract Structure"]
    Extract --> Clean["Remove Boilerplate"]
    Clean --> Dedup["Near-Dup Check"]
    Dedup --> Output["Clean Document"]

    Dedup -->|"Duplicate"| Skip["Skip/Mark"]
```

## Build It

### Step 1: Create the Document Parser

The parser extracts structure from HTML:

```python
# aide/parse/html_parser.py
from aide.parse.base import Document, ParsedDocument, Section, ContentType

class HTMLParser:
    """Parser for HTML documents."""

    def parse(self, document: Document) -> ParsedDocument:
        """Parse HTML and extract structure."""
        # Extract headings, tables, links
        # Return clean text with structure
```

### Step 2: Implement MinHash for Similarity

MinHash creates compact signatures for documents:

```python
# aide/parse/dedup.py
class MinHasher:
    """Compute MinHash signatures for documents."""

    def __init__(self, num_hashes: int = 128, ngram_size: int = 3):
        self.num_hashes = num_hashes
        self.ngram_size = ngram_size

    def compute(self, text: str) -> np.ndarray:
        """Compute MinHash signature for text."""
        shingles = self._tokenize(text)
        signature = np.full(self.num_hashes, np.iinfo(np.int64).max)

        for shingle in shingles:
            for i in range(self.num_hashes):
                h = self._hash(shingle, i)
                signature[i] = min(signature[i], h)

        return signature
```

### Step 3: Build LSH for Candidate Finding

LSH groups similar documents into buckets:

```python
class NearDuplicateDetector:
    """Detect near-duplicates using LSH."""

    def __init__(self, threshold: float = 0.8, num_bands: int = 16):
        self.threshold = threshold
        self.num_bands = num_bands
        self.hasher = MinHasher()
        self._buckets = {i: {} for i in range(num_bands)}

    def add(self, doc_id: str, text: str) -> None:
        """Add document to the detector."""
        signature = self.hasher.compute(text)
        # Add to buckets based on signature bands

    def find_duplicates(self) -> list[DuplicateGroup]:
        """Find all near-duplicate groups."""
        # Return groups of similar documents
```

### Step 4: Implement Boilerplate Removal

Remove common noise patterns:

```python
# aide/parse/boilerplate.py
class BoilerplateRemover:
    """Remove boilerplate from documents."""

    DEFAULT_PATTERNS = [
        r"Copyright © \d{4}.*",
        r"All [Rr]ights [Rr]eserved",
        r"Contact [Uu]s.*",
    ]

    def remove(self, text: str) -> BoilerplateResult:
        """Remove boilerplate and return clean text."""
```

## Use It

Process NorthPeak's document collection:

```bash
# Generate test documents
python -m lab.generate_data

# Run the processing pipeline
python -m lab.document_processor

# Output:
# Processed 100 documents
# - HTML: 40, Markdown: 35, Plain text: 25
# - Extracted 312 sections, 45 tables
# - Found 8 near-duplicate groups (23 documents)
# - Removed 15% boilerplate on average
```

## In Industry

Production document processing pipelines use specialized tools:

**Parsing libraries:**
- **BeautifulSoup** / **lxml**: HTML parsing with CSS selectors
- **pdfplumber** / **PyMuPDF**: PDF text and table extraction
- **python-docx**: Microsoft Word document parsing
- **Unstructured.io**: Multi-format parsing with ML-based layout analysis

**LangChain / LlamaIndex loaders:**
```python
# LangChain document loaders
from langchain.document_loaders import (
    UnstructuredHTMLLoader,
    PyPDFLoader,
    UnstructuredWordDocumentLoader,
)

loader = UnstructuredHTMLLoader("article.html")
documents = loader.load()

# Unstructured.io for complex layouts
from unstructured.partition.auto import partition

elements = partition(filename="report.pdf")
```

**Near-duplicate detection at scale:**
- **datasketch**: Python library for MinHash and LSH
- **Spark MLlib**: Distributed MinHash for big data
- **Elasticsearch more_like_this**: Built-in similarity search

**Boilerplate removal:**
- **trafilatura**: Extract main content from web pages
- **readability-lxml**: Mozilla Readability algorithm in Python
- **newspaper3k**: Article extraction from news sites

## Ship It

This module adds `aide/parse/` with:

- `base.py`: Document, ParsedDocument, Section, Table dataclasses
- `html_parser.py`: HTML structure extraction
- `markdown_parser.py`: Markdown structure extraction
- `dedup.py`: MinHash and LSH near-duplicate detection
- `boilerplate.py`: Boilerplate pattern removal

Module 2.4 (Chunking) will use ParsedDocument to create chunks that respect document structure.

## Failure Modes & Debugging

| Failure | Symptom | Detection | Foundation |
|---------|---------|-----------|------------|
| **Parser fails on malformed HTML** | Exceptions, empty output | Try-catch with fallback to raw text | F2 Data Quality |
| **Too aggressive boilerplate removal** | Important content removed | Check removal ratio < 50% | F2 Data Quality |
| **Near-dup threshold too low** | False positives (different docs grouped) | Sample validation, manual review | F2 Data Quality |
| **Near-dup threshold too high** | Miss actual duplicates | Coverage metrics, known-dup tests | F2 Data Quality |
| **Encoding errors** | Garbled text, missing characters | Detect and log encoding issues | F2 Data Quality |

### Debugging Checklist

1. **Document not parsing?**
   - Check content type detection
   - Try alternative parsers
   - Log first 100 chars of raw content

2. **Too many duplicates detected?**
   - Lower the similarity threshold
   - Check n-gram size (smaller = more sensitive)
   - Review sample pairs manually

3. **Boilerplate still appearing in results?**
   - Add custom patterns for your domain
   - Enable learning mode on your corpus
   - Check HTML element filtering

## Going Deeper

**MinHash accuracy vs. signature size:**
- 128 hashes: ~8% error in similarity estimation
- 256 hashes: ~6% error
- 512 hashes: ~4% error
- Trade-off: More hashes = better accuracy but more memory

**LSH band configuration:**
- More bands = more candidates = better recall but slower
- Fewer bands = fewer candidates = faster but may miss duplicates
- Rule of thumb: `num_bands * rows_per_band ≈ num_hashes`

**When to use exact vs. near-duplicate detection:**
- **Exact (hash)**: Fast, catches perfect copies only
- **Near (MinHash)**: Catches variations, requires tuning
- **Semantic (embeddings)**: Catches paraphrases, needs embedding model

## Lab

See [LAB.md](LAB.md) for the hands-on exercise.

```bash
make lab M=2.3        # Run lab tests
make grade M=2.3      # Grade your work
make hint M=2.3 N=1   # Get a hint
make checkpoint M=2.3 # Install solution (after attempting)
```

## Exercises

See [exercises.md](exercises.md) for additional practice.

## Check Yourself

See [quiz.md](quiz.md) for the knowledge check.

## Key Terms

| Term | What People Say | Precise Definition |
|------|-----------------|-------------------|
| **Shingle** | "n-gram" | A contiguous sequence of n characters or words used as a feature for similarity |
| **MinHash** | "similarity hash" | A locality-sensitive hashing technique that estimates Jaccard similarity |
| **LSH** | "locality-sensitive hashing" | A technique that hashes similar items to the same bucket with high probability |
| **Boilerplate** | "template text" | Repeated content that appears across documents without adding informational value |
| **Near-duplicate** | "almost the same" | Documents with high similarity (e.g., >80%) but not identical |

## Further Reading

- [Mining of Massive Datasets - Ch. 3: Finding Similar Items](http://www.mmds.org/) - Stanford textbook on MinHash and LSH
- [Detecting Near-Duplicates for Web Crawling](https://dl.acm.org/doi/10.1145/1242572.1242592) - Google's seminal paper on SimHash
- [Unstructured.io Documentation](https://unstructured-io.github.io/unstructured/) - Modern document parsing library
- [datasketch Documentation](https://ekzhu.com/datasketch/) - Python MinHash and LSH implementation
