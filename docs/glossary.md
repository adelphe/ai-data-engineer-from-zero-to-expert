# Glossary

This glossary defines key terms used throughout the course. Terms are organized alphabetically and include cross-references.

---

## A

### AI_USAGE.md
A documentation file recording how AI tools were used in a project: what was generated, what was modified, and how it was verified.

### Agent
An AI system that can take actions autonomously based on data and instructions. Agents need reliable data foundations to make good decisions.

### Agent-Ready
A data system is agent-ready when it provides the seven foundations: freshness, quality, semantic clarity, access control, lineage, human-in-the-loop controls, and observability.

### Anchor
In entity resolution, an anchor is a stable identifier used to link records across sources.

## B

### BM25
Best Match 25, a probabilistic retrieval algorithm used for keyword-based search. Often combined with vector search in *hybrid retrieval*.

## C

### CDC (Change Data Capture)
A pattern for tracking and streaming changes from a source database to downstream systems. Essential for maintaining data freshness.

### Chunk
A segment of a document created by splitting for embedding. Chunk size and overlap affect retrieval quality.

### Content-Addressed Storage
A storage system where data is identified by its hash rather than a name. Enables versioning and deduplication.

### Context Layer

### Cosine Similarity
A measure of similarity between two vectors based on the angle between them. Range: -1 to 1. Used for comparing embeddings in semantic search.
The API surface that agents use to access governed data. Implements access control, freshness checks, and lineage tracking.

## D

### Data Contract
An explicit agreement about data schema, quality, and freshness between producer and consumer systems.

### Drift
Unintended changes in data distributions, schemas, or semantics over time. Can be statistical drift (PSI, KS) or embedding drift.

## E

### Embedding
A vector representation of text or other data, typically produced by a neural network. Enables semantic similarity search.

### Embedding Drift
Changes in the embedding space over time, often caused by model updates or vocabulary shifts.

## F

### Faithfulness
In RAG evaluation, faithfulness measures whether the generated answer accurately represents the source documents.

### Feature Store
A system for storing and serving features (derived data) for machine learning models.

### Freshness
How recently data was updated. Critical for agent reliability - stale data leads to wrong answers.

## G

### Gate
A checkpoint project that must be passed to advance to the next level. Gates assess competencies across multiple modules.

### Golden Set
A curated dataset of questions and expected answers used for evaluation.

### Groundedness
In RAG evaluation, groundedness measures whether claims in the answer are supported by the retrieved context.

## H

### Hallucinated API
Generated code that uses functions or parameters that don't exist in the actual library version, often because the AI was trained on outdated documentation.

### HITL (Human-in-the-Loop)
A pattern where humans review or approve AI decisions before execution. Essential for high-risk agent actions.

### Hybrid Retrieval
Combining multiple retrieval methods (e.g., BM25 + vector search) for better recall and precision.

## I

### Iceberg
Apache Iceberg, an open table format for large analytic datasets. Provides schema evolution, time travel, and partition evolution.

## J

### Judge
An LLM used to evaluate the quality of RAG responses. Can assess groundedness, faithfulness, and relevance.

## K

### KS Test (Kolmogorov-Smirnov)
A statistical test for detecting distribution drift between two samples.

## L

### Lakehouse
An architecture combining the best of data lakes and data warehouses. Provides reliable transactions and BI capabilities on open formats.

### Lineage
The provenance of data - where it came from, how it was transformed, and where it goes. Critical for debugging and compliance.

## M

### MCP (Model Context Protocol)
A protocol for providing context to LLMs. Used to implement the context layer.

### Mock Components
Deterministic implementations (MockLLM, MockJudge, HashingEmbedder) used for testing without API dependencies.

## N

### Near-Duplicate
Records that represent the same entity but differ in minor ways. Must be detected and handled in data quality.

### Northpeak Outfitters
The fictional outdoor gear retailer used throughout the course. All data is generated from this scenario.

## O

### Observability
The ability to understand what a system is doing through metrics, logs, and traces. Essential for detecting problems in production.

### OpenLineage
An open standard for data lineage metadata.

## P

### Pandera
A Python library for data validation using schemas defined in code.

### PII (Personally Identifiable Information)
Data that can identify an individual. Must be detected and protected.

### PSI (Population Stability Index)
A metric for detecting distribution drift between baseline and current data.

## Q

### Quality Gate
A checkpoint that blocks data flow if quality thresholds are not met. Implements the "fail closed" principle.

### Quarantine
Isolating problematic records rather than discarding them. Allows for review and recovery.

## R

### RAG (Retrieval-Augmented Generation)
A pattern where relevant documents are retrieved and provided as context to an LLM for answering questions.

### Reranker
A model that re-scores retrieved documents for better ranking. Typically more accurate but slower than initial retrieval.

## S

### Secrets Hygiene
Practices for handling credentials: use environment variables, run secret scanners, never paste secrets into AI prompts.

### Semantic Error
Code that is syntactically correct but doesn't match intended behavior. Compiles and runs but produces wrong results.

### Semantic Layer
A business abstraction over raw data that provides consistent metric definitions and entity relationships.

### Semantic Search
Finding documents based on meaning rather than exact keyword matching. Powered by embeddings and vector similarity.

### Spaced Repetition
A learning technique where material is reviewed at increasing intervals. Incorporated into quizzes.

## T

### Test-First Review
Review methodology where you write tests for expected behavior before examining AI-generated code. Ensures verification against requirements, not against the code itself.

### Time Travel
The ability to query data as of a specific point in time. Provided by lakehouse formats like Iceberg.

### Token
A unit of text processed by a language model, typically a word or subword. Count varies by tokenizer.

### TTL (Time To Live)
The maximum age of data before it's considered stale.

## V

### Vector Index
A data structure optimized for similarity search over embeddings. Examples: FAISS, LanceDB, pgvector.

## W

### Watermark
A timestamp indicating the completeness of event data. Used in streaming systems.
