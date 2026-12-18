# P07 — Capstone track (one per session)

Replace `{{TRACK}}` with A, B, C, D, or E. Track B is DocChat v3: run P05 with V=3 first, then this prompt to connect it to the capstone core.

---

Build capstone track **{{TRACK}}**.

Read: `CLAUDE.md`, `PLAN.md`, `BUILD_PROGRESS.md`, `specs/05-capstone.md`, `specs/02-agent-ready-spine.md`, `specs/06-data-universe.md`, and the curriculum files of the modules the track relies on.

Deliver in `capstone/tracks/{{TRACK}}/`: track brief with business use case, generator slice with hidden surprises, golden set, public + hidden tests, track rubric, reference solution, filled `OPERATIONS_REPORT.md` example, case study + demo script + LinkedIn post in `career/portfolio/examples/`.

Check: reference solution passes `make capstone-chaos TRACK={{TRACK}}` and reaches the capstone scorecard thresholds. Commit, update `BUILD_PROGRESS.md`, stop with a summary.
