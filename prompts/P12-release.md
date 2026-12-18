# P12 — Release preparation and maintenance

Read: `CLAUDE.md`, `BUILD_PROGRESS.md`, `specs/08-assessment-grading-ci.md`, `specs/09-career-instructor-community.md`, `specs/00-vision.md`.

1. Run the whole-course checks: fresh clone → `make setup && make test` offline; all starters fail; all runtimes within budget; `make links`; docs build; scorecard thresholds for every gate; no placeholder text (grep); every lesson meets minimum depth.
2. Finish README (roadmap table, badges, 2-minute start, guiding idea, AI-assistance policy), `SYLLABUS.md`, glossary, `docs/maintenance.md` (quarterly checklist, deprecation policy), Renovate config.
3. `tools/strip_solutions.py` → produce the learner template repo in a separate folder; verify it works without solutions.
4. Tag `v1.0.0-rc1`, write `CHANGELOG.md` and release notes.

Do not push or publish anything. Stop with: the check results, total hours per level/module/project, competency coverage, known limitations, and the exact commands I need to publish.
