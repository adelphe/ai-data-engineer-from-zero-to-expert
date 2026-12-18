# PR — Review a level (run after each level is finished)

Replace `{{LEVEL}}`.

---

Review level **{{LEVEL}}** as an independent reviewer.

If you can start a subagent, give this review to a fresh subagent that has not seen how the work was built. Tell it to act as a learner who has only the prerequisites of {{LEVEL}}.

The reviewer must:
1. Read each lesson top to bottom and follow it literally; note every point of confusion, missing step, unexplained term, or jump in difficulty.
2. Run every lab from the starter with `make lab` and `make grade`; check error messages are helpful.
3. Check lesson claims against the code; check "Failure modes" names foundations; check minimum depth rules in `specs/01`.
4. Check the gate project is achievable with what the level taught.
5. Score each module 1–5 on clarity, correctness, difficulty fit, and engagement.

Then fix every issue rated important, list what you fixed and what you left (with reasons), commit (`fix(review-{{LEVEL}}): ...`), update `BUILD_PROGRESS.md`, and stop.
