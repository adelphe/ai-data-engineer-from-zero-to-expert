# P03 — Build one module (reuse for every module)

Replace `{{ID}}` (e.g. `2.3`) and `{{LEVEL}}` (e.g. `L2`). For speed you may list 2–3 modules of the same level, in order; never more than 3 per session.

---

Build module(s) **{{ID}}** of level **{{LEVEL}}**.

Read: `CLAUDE.md`, `PLAN.md`, `BUILD_PROGRESS.md`, `specs/01-levels-and-pedagogy.md`, `specs/02-agent-ready-spine.md`, `specs/03-curriculum-{{LEVEL}}.md`, `specs/06-data-universe.md`. Read `specs/07-tech-stack.md` only if the module uses a new tool.

Before coding, check `BUILD_PROGRESS.md` for provisional code this module should replace, and read the lesson of the previous module so the story and the `aide/` API stay continuous.

Follow the module workflow and definition of done in `CLAUDE.md`. Apply the scaffolding level for {{LEVEL}}. Make the "Failure modes" section name foundations F1–F7. If the spec lists an optional local-LLM run, add it as an ungraded section.

Commit per module, update `BUILD_PROGRESS.md`, and stop with: what was built, word/diagram/failure-mode counts, test results, runtimes, any ADRs, anything for me to review.
