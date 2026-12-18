# 03 — Curriculum L0: Onboarding

Each module = lesson + auto-graded lab + quiz + hints + checkpoint. All data from Northpeak Outfitters (specs/06).

| # | Module | Core ideas | Lab |
|---|---|---|---|
| 0.1 | Your workstation | terminal, uv, VS Code / devcontainer / Codespaces, git & GitHub flow, Make, running tests, reading a failing test | Fork → set up → make the first test pass → open a PR |
| 0.2 | Python for data engineering | typing, dataclasses, Pydantic, generators, files and encodings, logging, error handling, pytest basics | Robust file reader handling encodings and bad lines in Northpeak supplier files |
| 0.3 | Tabular data with Polars & DuckDB | dataframes, lazy evaluation, Parquet vs CSV vs JSONL, SQL essentials (SELECT, JOIN, GROUP BY, window functions); first look at "what does revenue mean?" (F3) | Answer 10 business questions in Polars and SQL; results must match |
| 0.4 | Statistics you actually need | distributions, sampling, percentiles, hypothesis-test intuition, correlation, base rates; preview of drift | Compare two weeks of orders; explain whether the change is real |
| 0.5 | How AI uses data | tokens, LLMs, embeddings, vector similarity, training vs inference vs retrieval, garbage in → confident garbage out | Embed Northpeak FAQ entries (HashingEmbedder), predict and verify nearest neighbors |
| 0.6 | Working with AI coding assistants | how coding agents help and fail (hallucinated APIs, plausible-but-wrong SQL, silent edge cases), test-first review, reading diffs, secrets hygiene, the course AI-assistance policy | Given an AI-generated pipeline with 5 subtle bugs, write tests that expose them, fix them, and write `AI_USAGE.md` |
| **G0** | **Data Detective** | | Profile a messy Northpeak export with SQL + Polars; one-page findings note |
