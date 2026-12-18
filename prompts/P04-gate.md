# P04 — Build a gate project (G0, G1, G3)

Replace `{{GATE}}` and `{{LEVEL}}`. For G2, use P05 (DocChat v1). For G3, run this prompt for the Silent Drift Incident, then P05 for DocChat v2.

---

Build gate project **{{GATE}}** (level {{LEVEL}}).

Read: `CLAUDE.md`, `PLAN.md`, `BUILD_PROGRESS.md`, `specs/02-agent-ready-spine.md`, `specs/03-curriculum-{{LEVEL}}.md`, `specs/04-projects-docchat.md`, `specs/06-data-universe.md`, `specs/09-career-instructor-community.md` (portfolio section only).

Deliver in `projects/{{GATE}}/`: `brief.md` naming the business use case, starter or pre-broken system, public tests, hidden tests (L3+, in the instructor location from `specs/08`), `rubric.md` with the scorecard threshold, an `AI_USAGE.md` template, and a reference solution in `solutions/`. Add a filled-in example case study and LinkedIn post to `career/portfolio/examples/`.

Check: reference solution scores ≥ 90/100 with the grader, the starter scores < 30, `aide agent-ready score` meets the gate threshold. Commit, update `BUILD_PROGRESS.md`, stop with a summary.
