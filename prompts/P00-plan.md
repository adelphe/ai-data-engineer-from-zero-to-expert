# P00 — Plan (run once)

Read `CLAUDE.md` and **all** files in `specs/`. Do not write any code yet.

Write `PLAN.md` containing:
1. The final module list with IDs, titles, levels, estimated learner time, and dependencies (Mermaid graph: modules → gates → DocChat → capstone tracks).
2. The `aide/` package API: subpackages, key classes and function signatures, and which module introduces each one.
3. The Northpeak generator design: entities, files, the incident timeline, the defect catalogue, scale knobs, determinism strategy.
4. The fake source APIs in `fakes/` (endpoints, pagination, permission model).
5. The competency matrix (~25 competencies) and the mapping of modules/projects to competencies and to foundations F1–F7.
6. The grader design (`aide-grade`, hints, checkpoints, progress report) and the `aide agent-ready score` design.
7. Choices that need an ADR (orchestrator, UI framework, cloud provider for the appendix, local model) with your recommendation.
8. Risks and open questions for me.

Create an empty `BUILD_PROGRESS.md` with sections: Done / Next / Open issues / Decisions / Provisional code to replace.

Commit (`docs: add build plan`) and **stop**. Summarize the plan in ≤ 20 lines and list your questions.
