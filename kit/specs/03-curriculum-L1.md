# 03 — Curriculum L1: Beginner — Data foundations for AI

| # | Module | Core ideas | Lab |
|---|---|---|---|
| 1.1 | Data management for AI | raw/bronze/silver/gold zones, schemas, dataset cards, train/val/test splits, leakage (group and time), naming the authoritative source (F3) | `DatasetManifest` + leakage-free splitter for support tickets |
| 1.2 | Ingestion | files / HTML / PDF / JSONL / mocked API, idempotency, incremental loads, checkpoints, retries with backoff, recording ingestion time (F1) | Idempotent incremental ingester that resumes after an injected crash |
| 1.3 | Cleaning & transformation | normalization, Unicode, language detection, exact dedup, type coercion, PII detection and redaction basics | Cleaning pipeline; tests check dedup rate and PII removal |
| 1.4 | Data quality & contracts | Pydantic/Pandera schemas, expectations, data contracts, volume anomaly checks, business-rule checks (discount ≤ 40%, delivery ≥ order date), freshness checks, quarantine with reasons, gates that fail a run (fail closed) | Gate blocks a poisoned batch, a half-empty batch, and a business-rule-breaking batch |
| 1.5 | Versioning, reproducibility & lakehouse tables | content-addressed storage **from scratch**, then DVC; then **Apache Iceberg** tables (PyIceberg with a local SQL catalog, DuckDB reads): snapshots, time travel, schema evolution; seeds and environment pinning; lineage basics (F5) | `aide version snapshot/diff/checkout`; rebuild v1 after v2 with identical hashes; time-travel query on an Iceberg table after a schema change |
| **G1** | **Clean Training Set** | | Messy ticket dump → versioned, deduplicated, leakage-free classification dataset + dataset card; scorecard F1, F2, F5 ≥ 1 |
