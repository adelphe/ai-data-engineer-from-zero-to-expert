# 04 — Gate projects and DocChat

## Gate projects (G0–G3)
Learners must score ≥ 70/100 to move up a level. Each gate has `brief.md` (scenario, business use case, inputs, deliverables), starter or broken system, public tests, hidden tests (L3+), `rubric.md`, and the agent-readiness scorecard threshold (specs/02). Rubric weights: correctness 50, tests/quality 20, observability 15, write-up 15 — shifting toward design and write-up at L3–L4. Each gate also requires `AI_USAGE.md`.

## Extra practice projects (optional)
L1 "Contract-Guarded Feed", L2 "Fine-tuning Data Factory", L3 "Ops Cockpit" and "Weekly Ops Report Bot" (text-to-SQL + scheduled narrative report), L4 "Multi-tenant RAG Platform".

## Flagship: DocChat — chat with your documents
Lives in `projects/docchat/v1|v2|v3/`; each version starts from the previous reference solution. One command to run: `make docchat V=<n>`.

| Version | When | Adds | Acceptance highlights |
|---|---|---|---|
| v1 | Gate G2 | upload (PDF/HTML/MD/DOCX) → parse → chunk → embed → hybrid index; FastAPI backend; multi-turn chat with query rewriting; streamed answers; clickable citations opening the source passage; "not found in your documents"; small web UI (Streamlit or minimal HTML/JS) | new upload searchable in < 10 s on the small corpus; every factual sentence has a valid citation; scripted follow-ups resolve correctly |
| v2 | Gate G3 | versioned golden eval set + CI regression gate; thumbs up/down feedback turned into eval candidates; drift and freshness monitors; traces, cost per conversation, ops dashboard; re-index on update/delete; orchestrated ingestion; optional local-LLM mode | eval report in CI; a deleted document disappears from answers within the freshness SLA; cost and latency per turn reported |
| v3 | Capstone track B | workspaces with per-team access control; deletion propagation with lineage proof; poisoned/injected document defenses; embedding-model migration without downtime; load test | no cross-workspace leakage under hidden tests; injected documents quarantined; p95 within budget at 10× traffic |
