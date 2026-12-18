# 09 — Career, instructor, community, feedback, maintenance, translation

## Career (`career/`)
- Role description; how it differs from data engineer, ML engineer, AI engineer.
- Interview bank (~60 questions by level: concepts, debugging, system design) with model answers; 5 system-design case studies (e.g. "RAG over 50M docs with per-customer ACLs and 15-min freshness").
- **Portfolio kit** (`career/portfolio/`): one-page case-study template (problem → architecture → key decisions → metrics: recall@5, groundedness, freshness SLA, p95 latency, cost per 1k queries, scorecard → next steps); 2-minute demo video script; GitHub profile README and pinned-repo checklist; filled-in examples for every gate, DocChat version, and capstone track.
- **LinkedIn kit:** headline options — "AI Data Engineer | RAG & Retrieval Pipelines | Data Quality, Evaluation & LLMOps"; "AI Data Engineer | Agent-ready data: context layers, data quality, lineage & governance"; "Data Engineer → AI Data Engineer | Building trustworthy RAG & training-data pipelines"; "Retrieval Engineer | Search, Embeddings & RAG Evaluation". About-section template, keyword skills list, a post template per gate project and capstone, and a table: project → business use case → résumé bullet → STAR interview story.
- **Agent-readiness workshop kit** (`career/agent-readiness-workshop/`): 90-minute session a graduate can run at work — the seven foundations, scoring worksheet, the eight context questions.

## Instructor (`instructor/`)
16-week cohort and self-paced schedules, slide outlines per module, live-coding scripts, rubric calibration examples (strong/average/weak per gate), common misconceptions per module, office-hour FAQ, an **instructor dashboard** script that aggregates anonymized progress reports (completion, gate pass rates, hint/checkpoint use, slowest modules).

## Community and support
- GitHub Discussions with categories per level + "Show your project" + "Job hunting".
- Issue templates: bug in lab, unclear lesson, broken link, suggestion. `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`.
- Troubleshooting guide per level (`docs/troubleshooting/`).

## Feedback and measurement
- 3-question anonymous feedback form linked at the end of each module (clarity, difficulty, time spent) — a GitHub issue form or a link to a form tool configured in `docs/feedback.md`.
- Pilot-cohort plan (`instructor/pilot.md`): 8–15 learners, what to measure, exit criteria before public launch.

## Maintenance
Renovate; quarterly review of "In industry" boxes and LinkedIn/market notes (`docs/maintenance.md` checklist); deprecation policy for tools; versioned releases.

## Translation (French first, optional)
English is the source. Structure for translation: lesson text separate from code, `docs/glossary.md` with an `fr` column, MkDocs i18n plugin configured, `i18n/fr/` mirror. Code, identifiers, and test messages stay in English.
