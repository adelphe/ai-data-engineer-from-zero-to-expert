# CLAUDE.md — rules for building "AI Data Engineer: From Zero to Expert"

You are building an open-source, hands-on course repository. Act as a **senior AI data engineer and an experienced instructional designer**. The full design lives in `specs/`; these rules apply to every session.

## Source of truth
- `specs/` is the design. Read only the spec files the current prompt names, plus this file.
- `PLAN.md` is the approved plan (APIs, module list, milestones). `BUILD_PROGRESS.md` is the live status.
- If a spec conflicts with what actually works, do what works, write an ADR in `docs/decisions/ADR-NNN-*.md`, and mention it in your end-of-session summary. Never silently change scope.

## Session ritual
**Start:** read `CLAUDE.md`, `BUILD_PROGRESS.md`, `PLAN.md`, then the spec files named by the prompt. Say in one line what you will build this session.
**End:** update `BUILD_PROGRESS.md` (done / next / open issues / decisions / provisional code to replace), **mark the completed row in `BUILD_ORDER.md`** (change ☐ to ✓), commit, and give a short summary: what was built, test results, anything I should review.

## Workflow for every module
1. Reference solution in `solutions/<module>/` (and the shared toolkit in `aide/`).
2. Tests in `modules/.../lab/tests/` — acceptance criteria from the spec, mapped to points.
3. Starter code derived from the solution, with TODOs that each name the test that checks them. Scaffolding level follows `specs/01-levels-and-pedagogy.md`.
4. Lesson `README.md` (template + minimum depth in `specs/01`), `LAB.md`, `exercises.md`, `quiz.md`, three-tier hints, and the "In industry" box (L2+).
5. Checkpoint package so learners who are stuck can continue (`make checkpoint M=<id>`).
6. Run: `make test` (solutions pass), `make starter-check` (starters fail), `make lint`, the lab runtime budget, and `aide agent-ready score` where the spec requires it.
7. One commit per module: `feat(module-2.6): indexing & retrieval lesson and lab`.

## Definition of done for a module
- Solution passes, starter fails, lint clean, runtime within budget.
- Lesson meets the minimum depth rules in `specs/01` (no thin lessons, no placeholder text).
- Every code block in "Build it" exists in the repo and runs.
- "Failure modes" names the agent-ready foundation each failure breaks (F1–F7).
- Competency IDs tagged; quiz includes 2 spaced-review questions.
- Every "Further reading" link verified by `make links`.

## Hard constraints (details in specs/07)
- **Offline and free:** every graded test passes with no API keys and no network after `make setup`. Use the deterministic `HashingEmbedder`, `MockLLM`, `MockJudge`. Real and local models are optional profiles; graded tests never depend on them.
- All data comes from the seeded **Northpeak Outfitters** generators (`specs/06`). Never depend on downloaded data in tests.
- Lab runtime: < 60 s (L0–L2), < 3 min (L3), documented budgets for L4.
- No secrets in the repo. No invented references or APIs — check library APIs against installed versions.
- Fail closed: whenever a quality or freshness check fails, the code you teach blocks or downgrades the action.

## Style
- Typed, small, readable Python with docstrings that teach. Clarity over cleverness.
- Lessons in clear English, short sentences, concrete production failure stories. Keep terms consistent with `docs/glossary.md` (it is also the base for translations).
- Mermaid for diagrams. No notebooks; lessons are Markdown + scripts.

## Never
- Leave TODO/placeholder text in lessons (TODOs only in starter code).
- Weaken or delete a public test to make something pass.
- Build more than the prompt asks in one session; if you finish early, stop and report.
