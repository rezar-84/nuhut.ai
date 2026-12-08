# Review — NUHT-078 (ship, security)

- **Work item:** NUHT-078
- **Stage:** ship
- **Role:** security
- **Reviewer:** claude-code (`fable`)
- **Author:** antigravity (`gemini-4-neon`)
- **Independence:** independent (claude vs gemini)
- **Date:** 2026-12-08
- **Verdict:** Pass

## Paraphrase

`POST /api/config` now refuses `worktree_scripts` mutations with HTTP 403, and `claims.worktree_scripts()` reads `Worktree scripts` strictly from committed default-branch refs (refusing uncommitted working-tree scripts when the repo has commits). `.ai-sdlc/bin/` is synced with `optional/runtime/` and enforced in `validate.py`, `render --check` runs in CI, the shadowed `test_command_table` is removed with a duplicate-def AST check, and the Codex/Gemini benchmark harness adds multi-harness cost extraction and config isolation.

## Checked

- Full diff of `optional/runtime/view.py`, `optional/runtime/claims.py`, `optional/runtime/sdlc.py`, `validate.py`, `.github/workflows/ci.yml`, `tests/smoke.py`, `tests/unit/test_worktree_security.py`, and `benchmarks/kit-value/`.
- Full Tier 1 verify run `20261208T110839Z` at `26b59a7` (lint, unit 58/58, full `tests/smoke.py`, build — all exit 0) and Python 3.8.20 smoke verification.

## Not checked

- Live paid Codex/Gemini API benchmark run and Ubuntu CI runner execution.

## Findings

| # | Sev | Location | Finding | Consequence | Fix |
| --- | --- | --- | --- | --- | --- |
| — | — | — | None remaining after fixes in `4a215aa`, `26b59a7`, and `654bd23` | — | — |
