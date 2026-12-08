# Plan — NUHT-080: Speed & token-burn optimisation

**Tier:** 1  
**Owner:** performance-engineer  
**Effort:** Normal  

## Problem

1. Full Tier 1 `sdlc.py verify` takes ~11 minutes per run (`tests/smoke.py` runs sequentially) and multi-item PRs must run the entire suite once per item (~24 minutes for two Tier 1 items).
2. New installs default to the `full` documentation profile (~97k-token `process/` handbook, Tier 1 reading list at 21,999 / 22,000 words) and `Normal` effort mode, while commands/skills total ~16,798 words with no word-budget check in `validate.py`.
3. `benchmarks/kit-value/run.py` cannot explicitly compare `--profile compact` vs `--profile full`.

## Approach

### Part 1 — Tier 1 Verification Speed
- Mark `test_json_and_doctor_cache` in `tests/smoke.py` `SERIAL` so `tests/run.py --jobs 4` runs timing-sensitive tests serially without CPU-contention flakes.
- Switch `checks.integration` in `handbook/project/charter.md` and the smoke step in `.github/workflows/ci.yml` to `python3 tests/run.py --jobs 4`.
- Support comma-separated and repeated `--item` values in `optional/runtime/sdlc.py` (`verify --item ID1,ID2`), running the check suite once at HEAD and writing one ledger shard per item while keeping the strictest tier among named items (so any Tier 1 item forces full verify).

### Part 2 — Token-Burn Reduction
- Change new-install defaults in `install.py` and `template/docs/project/charter.md` from `full` + `Normal` to `compact` + `Lean` (`--profile full` remains opt-in; existing `full` installs preserve `full` on `--upgrade`).
- Trim repetitive boilerplate from the largest command/skill prompts (`optional/claude-commands/sdlc-doctor.md`, `optional/claude-commands/sdlc-verify.md`, `optional/skills/sdlc-slop-filter/SKILL.md`, `optional/skills/sdlc-test-first/SKILL.md`, `optional/skills/sdlc-doctor/SKILL.md`, `optional/skills/sdlc-intake/SKILL.md`) without losing any hard rules or commands.
- Add a skill/command word-budget check to `validate.py` (`reading_budget`) so prompt bloat cannot silently creep back in.

### Part 3 — Benchmark Comparison & Docs
- Add `--profile compact|full` to `benchmarks/kit-value/run.py` and document the comparison in `benchmarks/kit-value/README.md`.
- Update `docs/cli.md`, `docs/install.md`, and `README.md` to document multi-item `verify --item` and the `compact` + `Lean` defaults.

## Files that change
- `tests/smoke.py`
- `tests/unit/test_verify_multi_item.py` (new)
- `tests/unit/test_model_economy.py`
- `optional/runtime/**`
- `install.py`
- `template/docs/**`
- `optional/claude-commands/**`
- `optional/skills/**`
- `handbook/CARD.md`
- `handbook/process/00-operating-model.md`
- `.claude/**`
- `.agents/**`
- `validate.py`
- `.github/workflows/ci.yml`
- `benchmarks/kit-value/run.py`
- `benchmarks/kit-value/README.md`
- `docs/cli.md`
- `docs/install.md`
- `docs/harnesses.md`
- `README.md`
- `.ai-sdlc/bin/**`
- `.ai-sdlc/manifest.json`
- `.ai-sdlc/profile.json`

## Rollback
- Revert the `NUHT-080` merge commit (or commits on `feat/NUHT-080-speed-and-token-economy`).
- No stored data format, shard schema, or manifest schema changes are introduced; existing installs retain their recorded `profile` and `effort_mode` across upgrades and rollbacks.
- Individual projects can opt out without rollback via `--profile full` or `--preset team` / `--effort-mode normal`.

## Verification
- Measure `python3 tests/run.py --jobs 4` wall-clock time (original stretch target `<3 min`; measured `439.9s` / ~7.3 min vs ~747s sequential — ~41% speedup, 0 failures; serial tests and long end-to-end upgrade/dispatch suites form the critical path, so further reduction requires splitting those suites in a follow-up item).
- Run `python3 validate.py --reading-lists`, `python3 validate.py`, `python3 -m unittest discover -s tests/unit`.
- Run full Tier 1 `python3 .ai-sdlc/bin/sdlc.py verify --item NUHT-080`, `ci-check`, `render --check`, `doctor --strict`.
- Independent ship review via Claude (`--model fable`).
