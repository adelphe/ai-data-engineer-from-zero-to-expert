# 05 — Capstone: Trustworthy Evidence Pipeline (G4)

## Common core (every track)
A new slice of Northpeak data with hidden surprises → orchestrated, versioned, quality-gated, access-aware retrieval with evaluation, drift monitors, lineage, freshness/cost/health reporting, deletion propagation, and poisoning defenses.

`make capstone-chaos TRACK=<X>` must be survived or correctly flagged: kill a step mid-run, corrupt a batch, swap the embedding model, inject a poisoned document, send an erasure request, raise traffic 10×.

Deliverables: code, `OPERATIONS_REPORT.md` (includes the agent-readiness scorecard: all ≥ 2, three at 3), design doc (≤ 4 pages, ADRs), architecture diagram, 2-minute demo video script, `AI_USAGE.md`, one-page case study (career kit template). Rubric maps to: (a) reproducible ingestion and lineage, (b) retrieval quality and freshness, (c) failure recovery and observability, (d) agent readiness.

## Tracks (pick one; each has its own generator slice, golden set, hidden tests)
| Track | Business use case | Specific requirements |
|---|---|---|
| A. Customer support copilot | inquiry handling & issue resolution | KB + historical tickets; answer + suggested resolution steps; resolved tickets become eval data; deflection and escalation metrics |
| B. Enterprise knowledge search (DocChat v3) | internal knowledge management | 4+ connectors from 2.2, permission-aware retrieval, source-side deletions honored, cross-source dedup |
| C. Talk to your data | operations reporting & analytics | text-to-SQL over the semantic layer + RAG over metric definitions and runbooks; execution-accuracy eval; scheduled narrative report with lineage to the queries |
| D. Regulatory compliance monitor | legal / regulatory compliance | versioned regulation corpus with amendments; change detection; obligation extraction; answers cite the version in force at a given date (point-in-time retrieval) |
| E. Agent-ready operations | process optimization with agents (dynamic pricing, fraud escalation, or logistics alerts) | context layer (3.8) with glossary and authoritative sources; per-action freshness; action catalog with HITL modes and approval queue (4.9); full audit trail; agent observability (4.10); memory store with retention. Chaos adds a stale feed, a metric-definition change, and a permission revoked mid-run — the agent must downgrade, escalate, or stop correctly |
