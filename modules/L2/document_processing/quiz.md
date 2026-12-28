# Quiz: Document Processing

## Question 1
What is the main advantage of MinHash over comparing all document pairs directly?

A) MinHash is more accurate
B) MinHash reduces O(n²) comparisons to nearly O(n)
C) MinHash works with any file format
D) MinHash preserves document structure

## Question 2
What are "shingles" in the context of MinHash?

A) Document metadata fields
B) Contiguous sequences of characters or words
C) Hash function outputs
D) Document sections

## Question 3
How does LSH (Locality-Sensitive Hashing) work with MinHash?

A) It compresses the signatures
B) It groups signatures into bands and buckets likely similar documents
C) It encrypts the signatures
D) It converts signatures to embeddings

## Question 4
Why is boilerplate removal important for RAG systems?

A) It reduces storage costs
B) It wastes token budget on irrelevant content
C) It's required by search engines
D) It improves document parsing speed

## Question 5
What's the trade-off with MinHash signature size?

A) Larger = faster but less accurate
B) Larger = more accurate but more memory
C) Size doesn't affect accuracy
D) Larger = fewer duplicates detected

## Question 6
How should a parser handle malformed HTML?

A) Reject the document
B) Return empty content
C) Best-effort parsing with warnings
D) Convert to plain text

## Question 7
What makes two documents "near-duplicates"?

A) Same author
B) Same title
C) High textual similarity (e.g., >80% Jaccard)
D) Same file format

## Question 8
Why extract document structure (headings, sections) during parsing?

A) It's required by HTML standards
B) To enable structure-aware chunking later
C) To improve parse speed
D) To reduce file size

## Question 9
What's the risk of too aggressive boilerplate removal?

A) Documents become too short
B) Important content may be incorrectly removed
C) Parse errors increase
D) Duplicate detection fails

## Question 10
Which content should typically be removed as boilerplate?

A) Main article text
B) Navigation menus and footers
C) Section headings
D) Tables with data

---

## Spaced Review Questions

### Question 11 (from Module 2.1)
How does document processing relate to training data quality?

A) Clean documents improve label quality
B) Duplicates can cause data leakage if same content in train/test
C) Boilerplate reduces embedding quality
D) All of the above

### Question 12 (from Module 2.2)
How might permission changes affect document processing?

A) They don't - permissions are separate
B) Re-index only documents with changed permissions
C) Permission changes may require re-embedding
D) Permissions determine which parser to use

---

## Answers

1. **B** - MinHash with LSH reduces pairwise comparisons from O(n²) to nearly O(n)
2. **B** - Shingles are n-grams (character or word sequences) used as features
3. **B** - LSH divides signatures into bands; documents sharing a band bucket are candidates
4. **B** - Boilerplate content (menus, footers) wastes context tokens without adding value
5. **B** - More hash functions give better accuracy but use more memory
6. **C** - Best-effort parsing returns what can be extracted with logged warnings
7. **C** - Near-duplicates are documents with high textual similarity, not identical
8. **B** - Structure enables chunking that respects document organization
9. **B** - Overly aggressive patterns may remove legitimate content
10. **B** - Navigation, footers, and repeated template elements are boilerplate
11. **D** - All aspects of document processing affect downstream training quality
12. **B** - Permission changes may require re-indexing affected documents
