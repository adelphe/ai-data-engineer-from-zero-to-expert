# 02 — The agent-ready data spine

Seven foundations decide whether an AI system — especially an agent that takes actions — can be trusted with data. They run through the whole course; each is introduced early, deepened later, and checked at every gate. Publish them as `docs/agent-ready-checklist.md`.

| # | Foundation | Question it answers | Introduced | Deepened | Checked |
|---|---|---|---|---|---|
| F1 | Freshness | Is the data current enough **for this action**? A daily dashboard tolerates yesterday; pricing, fraud escalation, logistics alerts may not | 1.2, 1.4 | 3.4, 3.6, 3.8 | G1–G4 |
| F2 | Data quality | Missing values, duplicates, schema changes, volume anomalies, business-rule violations caught **before** an agent acts | 1.3, 1.4 | 3.3, 3.8 | G1–G4 |
| F3 | Semantic clarity | What do revenue, active customer, churn, available stock, net margin, delivery delay mean? Which table is authoritative? | 0.3, 1.1 | 3.7, 3.8 | G2–G4 |
| F4 | Access control | Least privilege for data, for agents (read vs write), and for who may trigger which action | 2.2 | 4.3, 4.9 | G2–G4 |
| F5 | Lineage & auditability | Which data was used, where from, how transformed, what action the agent took | 1.5 | 3.4, 4.9 | G1–G4 |
| F6 | Human-in-the-loop | Which actions are automated / recommend-only / approval-required / never automated; which are reversible | 2.7 | 4.9 | G3–G4 |
| F7 | Agent observability | Right data used? right tools called? escalated when it should? outcomes reliable over time? | 3.5 | 4.10 | G3–G4 |

## Scorecard
`aide agent-ready score <pipeline-dir>` inspects metadata, configs, tests, and run logs and prints 0–3 per foundation with evidence links and missing items (0 absent, 1 basic, 2 tested, 3 tested + monitored + documented).

Thresholds: G1 — F1, F2, F5 ≥ 1. G2 — F1–F5 ≥ 1. G3 — all ≥ 1, F1, F2, F5 ≥ 2. Capstone — all ≥ 2, at least three at 3.

## Rules
- Every lesson's "Failure modes" names the foundation each failure breaks.
- Default behavior taught everywhere: **fail closed** — when a quality or freshness check fails, block or downgrade (execute → recommend → escalate), never silently proceed.
- The eight context questions (metric meaning, authoritative table, required freshness, access, overriding business rule, behavior on failed check, reversibility, approval need) appear as a worksheet in 3.8, 4.9, the capstone, and the workshop kit.
