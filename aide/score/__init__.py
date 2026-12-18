"""Agent-ready scoring for the AI Data Engineer course.

This module provides the AgentReadyScorer which evaluates pipelines
against the 7 agent-ready foundations:

- F1 Freshness: Data is current and timestamps are tracked
- F2 Data Quality: Validation, cleaning, and defect detection
- F3 Semantic Clarity: Clear definitions, resolved conflicts
- F4 Access Control: Permissions, tenant isolation, PII handling
- F5 Lineage & Auditability: Provenance tracking, reproducibility
- F6 Human-in-the-Loop: Approval flows, uncertainty handling
- F7 Agent Observability: Metrics, traces, monitoring
"""

from .scorer import AgentReadyScorer, Scorecard

__all__ = ["AgentReadyScorer", "Scorecard"]
