# 07 — Tech stack and constraints

## Principles
- **Offline-first and free.** After `make setup`, every graded test passes with no API keys and no network.
- **From scratch, then the tool:** content-addressed versioning → DVC → Iceberg; brute-force kNN → ANN; DAG runner → orchestrator; drift metrics → library; lineage emitter → OpenLineage.
- Runs on macOS, Linux, Windows (WSL), and GitHub Codespaces (devcontainer).

## Core (pinned, managed with `uv`)
Python 3.11+, Polars, DuckDB, PyArrow, Pydantic v2, Pandera, NumPy, scikit-learn, datasketch, rank-bm25, FAISS-cpu or hnswlib, LanceDB, PyIceberg, DVC, FastAPI, Streamlit, sqlglot, the official MCP Python SDK, Typer, OpenTelemetry SDK, prometheus-client, Prefect **or** Dagster (ADR), Ray (L4), pytest (+ timeout, xdist), Hypothesis (L3+), Ruff, mypy, pre-commit.

## Models
| Profile | What | Used for |
|---|---|---|
| default | `HashingEmbedder`, `MockLLM`, `MockJudge` (deterministic) | all graded tests and CI |
| `models` extra | `SentenceTransformerEmbedder` (all-MiniLM-L6-v2) | better retrieval demos |
| `local-llm` | Ollama with a small instruct model (≈3–4B, ~8 GB RAM); `make llm-up` | optional real-behavior runs in 2.7, 3.1, 3.7, 3.8, 4.5, 4.10, DocChat; produces a "mock vs real" comparison report |
| `cloud-llm` | adapters reading API keys from env vars | optional only |

## Optional Docker Compose profiles (L3+), each with an in-process fallback
`pgvector`, `observability` (Prometheus + Grafana), `lineage` (Marquez), `streaming` (Redpanda), `storage` (MinIO as local S3).

## Optional `industry` extra
LangChain, LlamaIndex, and vector-DB clients for the "In industry" boxes. No graded test imports it.

## Budgets
Lab runtime < 60 s (L0–L2), < 3 min (L3), documented for L4.

## Security & maintenance
No secrets in the repo, `.env.example`, secret scanning, pre-commit hooks. Renovate for dependency updates (grouped, weekly). License: MIT for code, CC BY 4.0 for text.
