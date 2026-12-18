# 03 — Appendix A1 (optional): Deploying to the cloud

Optional, after DocChat v2. Not graded by CI; graded by a checklist rubric and a screenshot/URL in the learner's report.

| Topic | Content |
|---|---|
| Containerize | multi-stage Dockerfile for DocChat API + UI + worker; health checks; non-root user |
| Pick one provider | choose in an ADR; default to a provider with a free or low-cost tier; give equivalent notes for AWS, GCP, Azure |
| Infrastructure as code | minimal Terraform (or the provider's native tool) for container service, object storage, managed Postgres with pgvector |
| Secrets & config | secret manager, environment separation (dev/prod), no keys in images |
| Cost control | budget alerts, autoscaling limits, scale-to-zero where possible, a **teardown script** (`make cloud-destroy`) |
| Operations | logs, metrics, uptime check, rollback |

Lab: deploy DocChat v2, run the eval suite against the deployed URL, record cost for 1,000 queries, destroy everything.
