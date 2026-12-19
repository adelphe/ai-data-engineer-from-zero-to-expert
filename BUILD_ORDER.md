# Build order

Run one row per Claude Code session (`/clear` between rows). Tick the box when done. **REVIEW** = stop and check the work yourself before continuing.

| ✓ | # | Prompt | What | Notes |
|---|---|---|---|---|
| ✓ | 1 | P00-plan | Write `PLAN.md` | **REVIEW** the plan, answer its questions, reply "go" |
| ✓ | 2 | P01-scaffold | Tooling, generators, fakes, grader, CI, docs skeleton | |
| ✓ | 3 | P02-pilot | Modules 0.1, 1.4, 2.6 end to end | **REVIEW** carefully: tone, depth, difficulty. Edit `specs/01` if needed before going on |
| ✓ | 4 | P03-module | L0: 0.2, 0.3, 0.4 | |
| ✓ | 5 | P03-module | L0: 0.5, 0.6 | |
| ✓ | 6 | P04-gate | G0 Data Detective | |
| ☐ | 7 | PR-review | L0 | **REVIEW** |
| ☐ | 8 | P03-module | L1: 1.1, 1.2, 1.3 | replaces provisional code from the pilot |
| ☐ | 9 | P03-module | L1: 1.5 | 1.4 already built in the pilot |
| ☐ | 10 | P04-gate | G1 Clean Training Set | |
| ☐ | 11 | PR-review | L1 | **REVIEW** |
| ☐ | 12 | P03-module | L2: 2.1, 2.2 | |
| ☐ | 13 | P03-module | L2: 2.3, 2.4, 2.5 | |
| ☐ | 14 | P03-module | L2: 2.7 | 2.6 already built in the pilot |
| ☐ | 15 | P05-docchat | DocChat v1 = G2 | try it yourself: `make docchat V=1` |
| ☐ | 16 | PR-review | L2 | **REVIEW** |
| ☐ | 17 | P03-module | L3: 3.1, 3.2 | |
| ☐ | 18 | P03-module | L3: 3.3, 3.4 | |
| ☐ | 19 | P03-module | L3: 3.5, 3.6 | |
| ☐ | 20 | P03-module | L3: 3.7 | |
| ☐ | 21 | P03-module | L3: 3.8 | |
| ☐ | 22 | P04-gate | G3 Silent Drift Incident | |
| ☐ | 23 | P05-docchat | DocChat v2 | |
| ☐ | 24 | PR-review | L3 | **REVIEW** |
| ☐ | 25 | P03-module | L4: 4.1, 4.2 | |
| ☐ | 26 | P03-module | L4: 4.3, 4.4 | |
| ☐ | 27 | P03-module | L4: 4.5, 4.6 | |
| ☐ | 28 | P03-module | L4: 4.7, 4.8 | |
| ☐ | 29 | P03-module | L4: 4.9 | |
| ☐ | 30 | P03-module | L4: 4.10 | |
| ☐ | 31 | PR-review | L4 | **REVIEW** |
| ☐ | 32 | P06-capstone-core | Capstone core + chaos harness | |
| ☐ | 33 | P05-docchat + P07 | DocChat v3 → track B | two sessions |
| ☐ | 34 | P07-capstone-track | Track A | |
| ☐ | 35 | P07-capstone-track | Track C | |
| ☐ | 36 | P07-capstone-track | Track D | |
| ☐ | 37 | P07-capstone-track | Track E | **REVIEW** the capstone |
| ☐ | 38 | P08-appendix-cloud | Appendix A1 | test with a real cloud account yourself |
| ☐ | 39 | P09-assessments | Placement test, level reviews, coverage | |
| ☐ | 40 | P10-career | Career, portfolio, LinkedIn, workshop | |
| ☐ | 41 | P11-instructor-community | Instructor kit, community, feedback | |
| ☐ | 42 | P12-release | Final checks, learner template, rc1 | **REVIEW** before publishing |
| ☐ | 43 | P13-pilot-cohort | Pilot preparation | run again after the pilot |
| ☐ | 44+ | P14-translate-fr | French, one level per session | optional |

**If a session is interrupted:** run `PX-resume`.
**If you change your mind about the design:** edit the relevant file in `specs/`, commit it, and tell Claude Code which modules already built are affected.
