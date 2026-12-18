# BUILD_PROGRESS.md

Live status of the build. Updated at the end of each session.

---

## Done

- **P00-plan**: PLAN.md and BUILD_PROGRESS.md created, committed, pushed to GitHub

---

## Next

- P01: Repository scaffolding (Makefile, pyproject.toml, CI workflows)
- P02: Northpeak generators core
- P03: Fake APIs scaffold

---

## Open Issues

_None yet._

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
| — | — | — |
