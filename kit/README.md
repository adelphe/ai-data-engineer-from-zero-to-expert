# AI Data Engineer: From Zero to Expert — Claude Code build kit (v5)

This kit lets you build the course **step by step** with Claude Code, one module or milestone at a time.

## Why a kit instead of one big prompt

A single 300-line prompt gets diluted over many sessions: Claude Code forgets details, the context fills up, and later modules get thinner. This kit splits it into three parts:

| Part | What it is | When Claude Code reads it |
|---|---|---|
| `CLAUDE.md` | The rules: workflow, quality bar, constraints, definition of done | **Automatically, every session** |
| `specs/` | The full course design, split by topic and level | Only the files a step needs (each prompt names them) |
| `prompts/` | Short prompts, one per step | You paste one at a time |

Each session therefore starts with the rules + only the relevant spec, which keeps quality steady from module 0.1 to 4.10.

## How to use it

1. Create an empty GitHub repository and clone it.
2. Copy **everything in this kit** into the repository root (`CLAUDE.md`, `specs/`, `prompts/`, `BUILD_ORDER.md`) and commit: `git commit -m "chore: add course build kit"`.
3. Open Claude Code in the repository.
4. Follow `BUILD_ORDER.md` top to bottom. For each step, open the named prompt file, replace the `{{...}}` placeholders, and paste it.
5. Start a fresh session (`/clear`) between steps. Claude Code reads `BUILD_PROGRESS.md` to know where it is.
6. Stop at every **REVIEW** step in `BUILD_ORDER.md` and check the work yourself before going on.

## Changing the design

Edit the files in `specs/` — they are the single source of truth. If Claude Code needs to deviate from a spec, it writes an ADR in `docs/decisions/` and tells you.

## Contents

```
CLAUDE.md
BUILD_ORDER.md
specs/
  00-vision.md
  01-levels-and-pedagogy.md
  02-agent-ready-spine.md
  03-curriculum-L0.md … 03-curriculum-L4.md, 03-curriculum-appendix.md
  04-projects-docchat.md
  05-capstone.md
  06-data-universe.md
  07-tech-stack.md
  08-assessment-grading-ci.md
  09-career-instructor-community.md
  10-repo-layout.md
prompts/
  P00-plan.md … P14-translate-fr.md, PR-review.md, PX-resume.md
```
