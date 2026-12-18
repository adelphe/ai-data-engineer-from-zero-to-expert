# P02 — Pilot slice (build 3 modules, then stop for review)

Read: `CLAUDE.md`, `PLAN.md`, `BUILD_PROGRESS.md`, `specs/01-levels-and-pedagogy.md`, `specs/02-agent-ready-spine.md`, `specs/03-curriculum-L0.md`, `specs/03-curriculum-L1.md`, `specs/03-curriculum-L2.md`, `specs/06-data-universe.md`.

Goal: prove the lesson template, grader, tone, and scaffolding levels **before** building the rest. Build these three modules completely, one level of scaffolding each:
- **0.1 Your workstation** (guided, L0)
- **1.4 Data quality & contracts** (guided, L1)
- **2.6 Indexing & retrieval** (semi-guided, L2, with the "In industry" box)

Modules 1.4 and 2.6 depend on code from earlier modules. Write minimal reference versions of those dependencies in `aide/` and `solutions/`, mark them **provisional** in `BUILD_PROGRESS.md`, and replace them when those modules are built.

Follow the module workflow and definition of done in `CLAUDE.md` exactly (solution → tests → starter → lesson → LAB/exercises/quiz/hints → checkpoint → checks). One commit per module.

Then **stop** and give me:
- word count, diagram count, and failure-mode count per lesson;
- lab runtimes; solution pass / starter fail results;
- anything in the specs that was hard to apply or that you'd change;
- 3 questions for me about tone, depth, or difficulty.
