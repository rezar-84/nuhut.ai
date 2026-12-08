# Review — NUHT-079 (ship, architect)

- **Work item:** NUHT-079
- **Stage:** ship
- **Role:** architect
- **Reviewer:** claude-code (`fable`)
- **Author:** antigravity (`gemini-4-neon`)
- **Independence:** independent (claude vs gemini)
- **Date:** 2026-12-08
- **Verdict:** Pass

## Paraphrase

Debloats `routing.py` (removing unused fields and `effort_cli_args`), splits slow smoke tests out of `checks.unit` while keeping full `tests/smoke.py` in `checks.integration` and CI, makes `plan-check` owed in `finish` and enforced in `ci-check` scoped to each item's net diff, guards charter `checks.*` and `Worktree scripts` rows as Tier 1 in `ci-check`, strips Unicode line-breaking characters in `_set_charter_row` / `_set_check_row`, fixes `review --stage design` to read the plan file, adds an empty-base duplicate-ID guard to `merge-shard`, and releases synced remote leases with local fallback on `finish`.

## Checked

- Full diffs across `optional/runtime/` (`sdlc.py`, `finish.py`, `claims.py`, `shards.py`, `routing.py`), `handbook/project/charter.md`, `tests/unit/test_hardening.py`, `.ai-sdlc/bin/`, and `.ai-sdlc/manifest.json`.
- Full Tier 1 verify run `20261208T113527Z` at `654bd23` (lint, unit 58/58, full `tests/smoke.py`, build — all exit 0) and independent re-run of `tests/unit/test_hardening.py` (9/9 pass).

## Not checked

- Live remote lease takeover race and Ubuntu CI runner execution.

## Findings

| # | Sev | Location | Finding | Consequence | Fix |
| --- | --- | --- | --- | --- | --- |
| 1 | S4 | `optional/runtime/sdlc.py:3835` | `net_changed` uses default rename detection (`git diff --name-only`) | Non-blocking; matches local `changed_files` | Optional `--no-renames` follow-up |
| 2 | S4 | `optional/runtime/sdlc.py:3835` | `Project.git` returns empty string on git error | Unlikely since both refs are verified immediately above | Optional error check follow-up |
