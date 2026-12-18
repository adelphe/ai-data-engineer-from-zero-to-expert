# 03 — Curriculum L2: Intermediate — Training & retrieval data

From L2 on, every lesson has an **"In industry"** box: how teams do the same with common frameworks and services (LangChain / LlamaIndex loaders, splitters, retrievers; managed vector databases such as pgvector, Qdrant, Weaviate, Pinecone; dbt; Airflow), with an optional 10–20 line snippet. Ungraded, pinned in the `industry` extra.

| # | Module | Core ideas | Lab |
|---|---|---|---|
| 2.1 | Features & training data | point-in-time correctness, label quality and agreement (Cohen's κ), class balance, SFT and preference-pair datasets, dataset cards for fine-tuning | Point-in-time join + validated SFT/DPO JSONL builder |
| 2.2 | Connectors & sync | connectors for Northpeak's fake wiki, chat, drive, email, and ticketing APIs (pagination, rate limits, auth errors); incremental sync with cursors; **permissions synced with content** (F4); source-side deletions, renames, moves; cross-source dedup | Multi-source sync that converges to source state after edits, deletions, and permission changes; replay a 7-day change log |
| 2.3 | Document processing | parsing HTML/PDF/Markdown/DOCX/tables, structure extraction, near-dup with MinHash/LSH, boilerplate removal | Structure-aware parser + near-dup removal |
| 2.4 | Chunking strategies | fixed, recursive, structure-aware, semantic, parent/child, overlap, stable chunk IDs, metadata | Chunker comparison; measure the effect on retrieval in 2.6 |
| 2.5 | Embeddings | models, normalization, dimension, batching, caching, model versioning, re-embedding only what changed | Embedding job with cache and model-version tags |
| 2.6 | Indexing & retrieval | brute-force kNN **from scratch** → HNSW/FAISS/LanceDB; BM25; hybrid with RRF; metadata and permission filters; upserts and deletes | Hybrid retriever; recall vs brute force, filter and delete consistency |
| 2.7 | Context & multi-turn RAG | context assembly, token budgets, reranking (mock cross-encoder), dedup, citations, freshness-aware retrieval; query rewriting for follow-ups, conversation memory and its limits, clarifying questions, "not found in your documents"; first look at recommend-vs-act (F6) | RAG service with citations mapping to chunk IDs; a scripted 5-turn conversation where follow-ups retrieve the right chunks. Optional: rerun with the local LLM profile and compare |
| **G2** | **DocChat v1** (specs/04) | | Upload → index → multi-turn chat with clickable citations in a small web UI; scorecard F1–F5 ≥ 1 |
