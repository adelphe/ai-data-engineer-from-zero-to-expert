# 08 — Assessment, grading and CI

## Assessment
- **Placement test** (`assessments/placement/`): ~30 questions + 3 short coding tasks; `aide-grade placement` recommends a starting level.
- **Competency matrix** (`docs/competencies.md`): ~25 competencies × 4 levels (aware / apply / analyze / design). Every module, lab, and project is tagged; every competency is assessed at least once.
- **Progress report:** `aide-grade progress` → `PROGRESS_REPORT.md` with modules done, scores, hints used, checkpoints used, competency heat map, scorecard history, next steps.
- **Spaced review:** 2 review questions per quiz; a cumulative quiz per level.
- **Hidden tests:** private instructor repo or encrypted folder (document both). Public tests are never removed to make labs harder.

## Grader
Typer CLI `aide-grade`: runs tests, maps them to points from `LAB.md` / `rubric.md`, writes `grades/*.json` + Markdown, updates the progress report. Also `make hint`, `make checkpoint`.

## CI (`.github/workflows/`)
- `ci.yml`: Ruff, mypy, pre-commit, all tests against `solutions/`, starters must fail, generator determinism hashes, `aide agent-ready score` thresholds for gate solutions, docs build.
- `grade.yml` (learner forks): grade on push, post a job summary.
- `docs.yml`: build and deploy MkDocs Material to GitHub Pages.
- `link-check.yml`: weekly link check of all lessons.

## Solutions and releases
- During development, solutions live in `solutions/` on `main`.
- `tools/strip_solutions.py` publishes a **learner template repo** without solutions or hidden tests; checkpoint packages ship as per-module reference packages unlocked after a graded attempt.
- Semantic versioning for the course (`v1.0.0`), `CHANGELOG.md`, GitHub Releases with migration notes for learners mid-course.
