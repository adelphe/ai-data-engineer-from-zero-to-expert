# P01 — Scaffold (milestone M1)

Read: `CLAUDE.md`, `PLAN.md`, `BUILD_PROGRESS.md`, `specs/06-data-universe.md`, `specs/07-tech-stack.md`, `specs/08-assessment-grading-ci.md`, `specs/10-repo-layout.md`.

Build the foundation the modules will use:
1. Repository layout, `pyproject.toml` with extras (`models`, `local-llm`, `industry`, `l4`), `uv.lock`, Makefile targets (`setup test starter-check lint lab grade hint checkpoint links docs docchat capstone-chaos llm-up agent-ready`), pre-commit, `.env.example`, `renovate.json`, devcontainer, Docker Compose profiles (empty services allowed for now, with in-process fallbacks noted).
2. The Northpeak generators at `--scale small` with the defect catalogue (`datasets/DEFECTS.md`) and determinism hashes. Medium/large scale can be stubs marked provisional.
3. `fakes/` local fake APIs (minimal but working: pagination, rate limit, auth error, permissions).
4. `aide/` skeleton with `HashingEmbedder`, `MockLLM`, `MockJudge`, and an empty `agent_ready` scorer interface.
5. `tools/grader` (`aide-grade`: run, map points, JSON + Markdown, progress report), hints and checkpoint mechanics, `tools/check_links.py`.
6. CI workflows (`ci`, `grade`, `docs`, `link-check`), MkDocs Material skeleton with the glossary page, issue and discussion templates.
7. README skeleton (pitch, guiding idea, levels, how to start in 2 minutes), `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `LICENSE`.

Verify `make setup && make test` works offline on the empty course. Update `BUILD_PROGRESS.md`, commit, and stop with a summary.
