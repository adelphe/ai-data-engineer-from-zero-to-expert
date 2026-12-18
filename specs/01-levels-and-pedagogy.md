# 01 — Levels and pedagogy

## Levels
| Level | Name | Entry | Exit: the learner can… | Hours |
|---|---|---|---|---|
| L0 | Onboarding | basic Python syntax | use terminal, git, Python for data, SQL in DuckDB, basic statistics, AI coding assistants responsibly; explain LLMs, tokens, embeddings | 22–28 |
| L1 | Beginner — Data foundations for AI | L0 | ingest, clean, split, validate, and version a dataset reproducibly, including lakehouse tables | 25–30 |
| L2 | Intermediate — Training & retrieval data | L1 | build training-data and multi-source document-to-retrieval pipelines with embeddings, hybrid search, multi-turn RAG; ship DocChat v1 | 40–50 |
| L3 | Advanced — Evaluation & operations | L2 | evaluate, orchestrate, detect drift, expose lineage/freshness/cost/health, stream updates, build text-to-SQL, serve governed data to agents | 50–60 |
| L4 | Expert — Scale, trust & systems design | L3 | govern agent actions, scale pipelines and indexes, enforce access/privacy/deletion (GDPR, EU AI Act as engineering requirements), defend against poisoning, calibrate judges, run online eval, lead incidents and design reviews | 50–65 |

## Scaffolding fades by level
| Level | Lab style | Tests | Starter |
|---|---|---|---|
| L0–L1 | Guided: worked example first, step-by-step tasks | public, fine-grained, friendly messages | ~80% provided |
| L2 | Semi-guided: implement to an interface | public | ~50% |
| L3 | Open brief: requirements + acceptance criteria | public + a few hidden robustness tests | ~20% |
| L4 | Ambiguous / incident: messy scenario, trade-offs, written design | public smoke + hidden + rubric-graded write-up | skeleton or broken system |

Practice types mixed at every level: **build**, **debug** (fix a broken pipeline), **read** (review a PR, find bugs), **explain** (short written answers, rubric).

## Lesson template — `modules/<level>/<id-slug>/README.md`
```
# <id> — Title
Level | Type (Build/Debug/Read/Design) | Time | Prereqs | Competencies | Foundations (F1–F7)

## Learning objectives        3–5, measurable (identify → implement → diagnose → design)
## The problem                a concrete Northpeak production failure story
## The concept                explanation + Mermaid diagram; L0–L1 add an analogy and worked example
## Build it                   numbered steps: why + code that exists in the repo
## Use it                     run the real tool/CLI on Northpeak data, show expected output
## In industry                (L2+) how teams do it with common frameworks/services; optional snippet
## Ship it                    files added to aide/ and how later modules use them
## Failure modes & debugging  silent failures, symptoms, detection, foundation broken (F1–F7)
## Going deeper               optional expert notes, scale trade-offs
## Lab                        link to LAB.md; make lab / make grade / make hint / make checkpoint
## Exercises                  4, increasing difficulty
## Check yourself             quiz 8–10 Qs + 2 spaced-review Qs
## Key terms                  term | what people say | precise definition (feeds docs/glossary.md)
## Further reading            3–5 durable, verified references
```

## Minimum depth (prevents thin lessons)
- 1,500–3,500 words of lesson text (L0 can go to 4,000 for explanation).
- ≥ 1 worked example, ≥ 1 Mermaid diagram, ≥ 3 failure modes, ≥ 4 key terms.
- "The problem" is a specific story with numbers (what broke, how it was noticed, what it cost).
- Every module after 0.1 references at least one earlier module and says what a later module builds on it.

## LAB.md template
Context → tasks → **acceptance criteria table** (criterion → test → points) → how to run → common errors and what they mean (L0–L2) → stretch goals (ungraded).

## Help when stuck
- **Three-tier hints:** `make hint M=<id> N=1|2|3` — nudge → approach → near-solution pseudo-code. Hint use is recorded in the progress report (no penalty in L0–L1, small penalty L2+).
- **Checkpoints:** `make checkpoint M=<id>` installs that module's reference code into the learner's `aide/` so later labs work. Allowed after at least one graded attempt; the progress report marks the module "completed with checkpoint".
- **Troubleshooting guide** per level in `docs/troubleshooting/`.

## AI-assistance policy (state in README and module 0.6)
Learners may use AI coding assistants. In graded work they must: understand and be able to explain every line, write or review the tests themselves, and add an `AI_USAGE.md` note per project (what was generated, what was changed, what was checked). Gate write-ups and design docs are their own words.
