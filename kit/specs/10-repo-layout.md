# 10 — Repository layout

```
ai-data-engineer-from-zero-to-expert/
├── README.md  SYLLABUS.md  CONTRIBUTING.md  CHANGELOG.md  CODE_OF_CONDUCT.md  LICENSE
├── CLAUDE.md  BUILD_ORDER.md  PLAN.md  BUILD_PROGRESS.md
├── specs/  prompts/                       # this build kit
├── Makefile  pyproject.toml  uv.lock  .pre-commit-config.yaml  .env.example  renovate.json
├── .devcontainer/  docker-compose.yml (profiles)
├── .github/workflows/{ci,grade,docs,link-check}.yml  ISSUE_TEMPLATE/  DISCUSSION_TEMPLATE/
├── aide/                                  # shared toolkit the learner grows (incl. agent-ready scorer)
├── datasets/generators/  datasets/DEFECTS.md
├── fakes/                                 # local fake APIs: wiki, chat, drive, email, tickets
├── assessments/{placement,level-reviews}/
├── modules/{L0-onboarding,L1-foundations,L2-retrieval,L3-operations,L4-expert,appendix}/<id-slug>/
│   ├── README.md  exercises.md  quiz.md  hints/{1,2,3}.md
│   └── lab/{starter/,tests/,LAB.md}
├── projects/{G0,G1,G3,docchat/{v1,v2,v3},extra/}/   # brief.md, starter/, tests/, rubric.md
├── capstone/{core,tracks/{A,B,C,D,E},chaos,templates}/
├── career/{portfolio,linkedin,interview,agent-readiness-workshop}/
├── instructor/
├── checkpoints/                           # per-module reference packages
├── solutions/
├── docs/                                  # MkDocs site, glossary, competencies, ADRs, troubleshooting
├── i18n/fr/                               # optional
└── tools/{grader,strip_solutions.py,check_links.py,instructor_dashboard.py}
```
