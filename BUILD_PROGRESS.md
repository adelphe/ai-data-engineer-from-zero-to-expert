# BUILD_PROGRESS.md

Live status of the build. Updated at the end of each session.

---

## Done

- **P00-plan**: PLAN.md and BUILD_PROGRESS.md created, committed, pushed to GitHub
- **P01-scaffold**: Complete repository foundation built:
  - `pyproject.toml` with extras (models, local-llm, industry, l4)
  - Makefile with all targets (setup, test, lint, grade, hint, checkpoint, etc.)
  - `.pre-commit-config.yaml`, `.env.example`, `renovate.json`
  - `.devcontainer/` and `docker-compose.yml` with profiles
  - `datasets/generators/` - Northpeak generators with defect catalogue
  - `datasets/DEFECTS.md` - documented defects
  - `fakes/` - local fake APIs (wiki, drive, tickets) with pagination, rate limits, auth
  - `aide/` skeleton with `HashingEmbedder`, `MockLLM`, `MockJudge`, agent-ready scorer
  - `aide/grade/` - grader CLI (aide-grade)
  - `tools/` - check_links.py, starter_check.py, strip_solutions.py
  - `.github/workflows/` - ci, grade, docs, link-check
  - `.github/ISSUE_TEMPLATE/` and `DISCUSSION_TEMPLATE/`
  - `mkdocs.yml` and `docs/` - MkDocs Material skeleton with glossary
  - README.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md, LICENSE
- **P02-pilot**: Three pilot modules built end-to-end:
  - **Module 0.1 (Workstation)**: README, LAB, exercises, quiz, 3-tier hints, tests, starter, solution, checkpoint
  - **Module 1.4 (Data Quality & Contracts)**: Full lesson with quality gates, fail-closed principle; `aide/quality/` package with FreshnessCheck, VolumeCheck, SchemaCheck, BusinessRuleCheck, QualityGate
  - **Module 2.6 (Indexing & Retrieval)**: Full lesson with brute-force kNN, BM25, hybrid RRF; `aide/index/` package with BruteForceIndex, BM25Index, HybridRetriever; "In industry" box
- **P03-module-0.2**: Module 0.2 (Python for Data Engineering) built:
  - **Module 0.2 (Python for Data Engineering)**: Full lesson on typing, dataclasses, generators, file encodings, error handling
  - `aide/io/` package with `RobustReader` class (encoding fallback, line-by-line generator, warning reporting)
  - `SupplierGenerator` added to `datasets/generators/entities.py` with encoding defects and bad lines
  - 11 tests (100 points), 3-tier hints, exercises, quiz with 10 Qs + 2 spaced review
  - Solution passes, starter fails, lint clean, runtime <1s
  - **Lint/type cleanup**: Fixed all ruff lint errors, applied ruff format, resolved mypy type errors across codebase
  - CI now passing (lint, format, mypy, tests)
- **P03-module-0.3-0.4**: Modules 0.3 and 0.4 built:
  - **Module 0.3 (Tabular Data with Polars & DuckDB)**: Full lesson on DataFrames, lazy evaluation, Parquet vs CSV, SQL essentials, semantic clarity (F3)
    - `aide/data/` package with `polars_to_duckdb`, `duckdb_to_polars`, `compare_results`, `schema_to_dict`
    - Lab: 10 business questions in Polars and SQL, verify results match (100 points)
    - 10 tests, 3-tier hints, exercises, quiz with 10 Qs + 2 spaced review
  - **Module 0.4 (Statistics You Actually Need)**: Full lesson on distributions, percentiles, hypothesis testing, effect size, base rates, drift preview
    - `aide/stats/` package with `describe_column`, `compare_distributions`, `compute_effect_size`, `is_change_significant`
    - Lab: Compare two weeks of orders, determine if change is real (100 points)
    - 9 tests, 3-tier hints, exercises, quiz with 10 Qs + 2 spaced review

---

## Next

- Remaining L0 modules (0.5, 0.6)
- G0 Data Detective gate

---

## Open Issues

- **uv.lock not generated**: Run `uv sync` after installing uv to generate lock file
- **Generator checksums empty**: Run `make generate && python -m datasets.generators.checksum --update` to populate

---

## Decisions

| ADR | Decision | Date | Notes |
|-----|----------|------|-------|
| ADR-001 | **Prefect** for orchestration | 2024-12-18 | Simpler learning curve than Dagster |
| ADR-002 | **Streamlit** for UI | 2024-12-18 | Single-file Python, built-in chat components |
| ADR-003 | **GCP** for cloud appendix | 2024-12-18 | Cloud Run scale-to-zero, generous free tier |
| ADR-004 | **Llama 3.2 3B** (8GB) default, **Mistral 7B** (16GB) alt | 2024-12-18 | Document both options |
| ADR-005 | **LanceDB** for vector index (FAISS in 4.2 scale lesson) | 2024-12-18 | Simpler API, built-in persistence |
| — | Hidden tests in **encrypted folder** (main repo) | 2024-12-18 | Simpler than separate private repo |
| — | **Defer** French translation | 2024-12-18 | Not in initial build; add i18n structure later |
| — | Instructor dashboard **later** | 2024-12-18 | Build when pilot cohort confirmed |
| — | License: **MIT** (code) + **CC BY 4.0** (text) | 2024-12-18 | Standard open-source course licensing |
| — | Community: **GitHub Discussions** | 2024-12-18 | Native to repo, no extra platform |
| — | Pass: **70/100**, Distinction: **90/100** | 2024-12-18 | Two-tier grading for gates |

---

## Provisional Code to Replace

_Code written as placeholder that will need replacement when the real implementation is built._

| File | Why Provisional | Replace When |
|------|-----------------|--------------|
| `fakes/chat.py` | Not implemented | P02 or when needed for 2.2 |
| `fakes/email.py` | Not implemented | P02 or when needed for 2.2 |
| `aide/grade/cli.py` | Minimal implementation | P02 when grading system is fully built |
| `datasets/generators/entities.py` | Missing: shipments, events | When needed by specific modules (3.6, 4.9) |
