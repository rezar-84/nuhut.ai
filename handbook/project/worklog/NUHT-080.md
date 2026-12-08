## NUHT-080 — Speed & token-burn optimisation: parallel smoke CI, multi-item verify --item, compact+Lean defaults, lean skill prompts + skill budget check, and benchmark --profile

**Date:** 2026-12-08 **Tier:** 1 **Effort:** Normal
**Status:** Parked (awaiting `rezar-84` Tier 1 merge approval)
**Branch/commits:** `feat/NUHT-080-speed-and-token-economy` / `ee42078..9226db8`

### What changed

- `ee42078` — Part 1–3 implementation: `SERIAL` marker for `test_json_and_doctor_cache`, `--jobs 4` in charter + CI, multi-item `verify --item`, `compact` + `Lean` defaults, trimmed command/skill prompts, `validate.py` skill word-budget guard, benchmark `--profile`, and doc updates.
- `c86091d` — Include `Installer.COMPACT_NOTE` in `managed_source_texts()` so compact `--upgrade` reports `Already up to date` cleanly; pass `--profile full` in `test_decision_and_stack` and `test_specs`.
- `7ee92c1` — Address round-1 ship-review S2/S3 findings across installer menus/help/replay, effort fallback, restored hard rules in `sdlc-verify`/`sdlc-doctor`, trimmed `sdlc-test-first` and `sdlc-intake` (14,075 / 15,000 words), refreshed self-hosted `.claude/` + `.agents/` + manifest hashes, benchmark CSV `profile` column, and multi-item verify tests.
- `1e5db3a` — Align `test_arrow_keys`, `test_finish`, and `test_finish_evidence_binding` with `Lean` default.
- `9226db8` — Unify `sdlc.default_effort_mode()` across `kit_status`, `finish`, `routing`, `dispatch`, and `config --token-saving`; add ADR 0005 and plan Rollback section; fix `handbook/CARD.md` `PROJECT_NAME`, `defaults_taken` `profile_given` guard, and benchmark CSV merge key.

### Why

Cut Tier 1 verification wall-clock time (~747s → ~440–455s, ~40% faster, plus single-run multi-item `verify --item`) and reduce default token burn on new installs (`compact` + `Lean` defaults, skill/command prompts reduced from 16,798 to 14,075 words with CI budget enforcement) without weakening any Tier 1 safety gate.

### Verified

- `checks.lint` — Verified: pass — 2.3s — run `20261208T215731Z`, commit `9226db81e541` (`python3 validate.py`)
- `checks.unit` — Verified: pass — 7.3s — run `20261208T215731Z`, commit `9226db81e541` (`--selftest` + 66/66 `tests/unit`)
- `checks.integration` — Verified: pass — 455.0s — run `20261208T215731Z`, commit `9226db81e541` (`python3 tests/run.py --jobs 4`)
- `checks.build` — Verified: pass — 0.1s — run `20261208T215731Z`, commit `9226db81e541` (`python3 tools/build_view.py --check`)

### Not done

- Merge to `main` and release (Tier 1 human approval required from `rezar-84`).

### Discovered

- Non-blocking S3-G from Claude Fable review: `config --token-saving off` invoked without a prior `on` falls back to `"Lean"` instead of `default_effort_mode(project)` (`optional/runtime/sdlc.py:4421`). Log as follow-up.
- Further reducing `tests/run.py --jobs 4` below ~7.3 min requires splitting long end-to-end upgrade/dispatch smoke tests in a follow-up item.

### Decisions

- `handbook/project/adr/0005-compact-lean-defaults.md` (Proposed; awaiting `rezar-84` approval).

### Assumptions used

none

### Plan

`handbook/project/plans/NUHT-080.md`

### Reviews

Independent Tier 1 ship review by `claude-code` (`fable`) across 3 rounds (`c86091d` → `1e5db3a` → `9226db8`): **Approve** across all 5 roles (`product-manager`, `architect`, `security`, `qa`, `performance-engineer`) in `handbook/project/reviews/NUHT-080-ship-performance-engineer.md`.
