# P08 — Appendix A1: deploying to the cloud

Read: `CLAUDE.md`, `PLAN.md`, `BUILD_PROGRESS.md`, `specs/03-curriculum-appendix.md`, `specs/07-tech-stack.md`.

Write the ADR choosing the default provider. Build `modules/appendix/A1-cloud-deploy/`: lesson (same template, no CI-graded lab), Dockerfiles, minimal infrastructure-as-code, secrets setup, budget alerts, `make cloud-deploy` and `make cloud-destroy`, a checklist rubric, and notes for the other two major providers. Never commit real credentials; everything reads from env vars.

Run what can be checked locally (image builds, IaC validate/plan with dummy values). Commit, update `BUILD_PROGRESS.md`, stop with a summary and what I must test manually with a real account.
