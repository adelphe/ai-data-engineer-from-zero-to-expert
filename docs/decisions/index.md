# Architecture Decisions

This directory contains Architecture Decision Records (ADRs) documenting significant technical choices made in the course.

## What is an ADR?

An ADR captures:
- The context and problem
- The decision made
- The consequences and trade-offs

## Decisions

| ADR | Decision | Status |
|-----|----------|--------|
| ADR-001 | Use Prefect for orchestration | Accepted |
| ADR-002 | Use Streamlit for UI | Accepted |
| ADR-003 | Use GCP for cloud appendix | Accepted |
| ADR-004 | Use Llama 3.2 3B for local LLM | Accepted |
| ADR-005 | Use LanceDB for vector index | Accepted |

## Template

When adding a new ADR, use this template:

```markdown
# ADR-NNN: Title

## Status
Proposed | Accepted | Deprecated | Superseded

## Context
What is the issue we're addressing?

## Decision
What did we decide?

## Consequences
What are the results (positive and negative)?
```
