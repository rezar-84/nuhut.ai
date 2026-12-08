# Review — NUHT-080 (ship, performance-engineer)

- **Work item:** NUHT-080
- **Stage:** ship
- **Role:** performance-engineer
- **Reviewer:** claude-code (`fable`)
- **Author:** antigravity (`gemini-4-neon`)
- **Independence:** independent (claude vs gemini)
- **Date:** 2026-12-08
- **Verdict:** Approve

## Paraphrase

Optimises Tier 1 verification speed and token burn across three parts: marks `test_json_and_doctor_cache` `SERIAL` and switches `checks.integration` / CI smoke runs to `python3 tests/run.py --jobs 4`; adds multi-item `verify --item ID1,ID2` with strictest-tier enforcement and per-item ledger shards; defaults new installs to `compact` docs profile + `Lean` effort mode with a shared `sdlc.default_effort_mode()` fallback (preserving `full` + `normal` on `--upgrade` for existing installs); trims the largest skill/command prompts to 14,075 / 15,000 words with a `validate.py` word-budget guard and refreshed self-hosted copies; records `--profile` in `benchmarks/kit-value/run.py`; and documents the changes in `README.md`, `docs/cli.md`, `docs/install.md`, `docs/harnesses.md`, and ADR 0005.

## Checked

- Three rounds of independent read-only review (`c86091d` → `1e5db3a` → `9226db8`), resolving all 6 round-1 S2 findings, round-2 S2-A (`routing.py`/`dispatch.py` effort fallback), and S3-A through S3-F.
- Verified directly by reviewer at `9226db8`: `validate.py`, `validate.py --reading-lists`, unit suite (`66/66`), `render --check`, `.ai-sdlc/bin/` parity and manifest digests, and `handbook/CARD.md` rendering.
- Full Tier 1 verify run `20261208T215731Z` at `9226db81e541` (`checks.lint` 2.3s, `checks.unit` 7.3s, `checks.integration` 455.0s via `--jobs 4`, `checks.build` 0.1s — all exit 0).

## Not checked

- Reviewer did not re-run the full integration suite (`tests/run.py --jobs 4`) or live GitHub Actions Ubuntu runner; relied on verify run `20261208T215731Z`.

## Per-role sign-off

| Role | Sign-off | Basis |
| --- | --- | --- |
| product-manager | Approve | Compact + Lean defaults documented in ADR 0005 with explicit opt-outs (`--profile full`, `--preset team`) and accurate `defaults_taken()`. |
| architect | Approve | Single `sdlc.default_effort_mode()` resolver across `kit_status`, `finish`, `routing`, `dispatch`, and `config --token-saving`; clean revert rollback with no schema change. |
| security | Approve | No new dependencies, shell execution, or permission widening; item IDs sanitised into ledger filenames; Tier 1 gates unchanged. |
| qa | Approve | Unit tests cover multi-item verify, empty/unknown item handling, `link_evidence`, and all three undecided-effort fallback branches; smoke suite covers compact upgrade and wizard replay. |
| performance-engineer | Approve | `--jobs 4` cuts integration verify from ~747s to ~440–455s (~40% faster); skill/command prompt size cut from 16,798 to 14,075 words with CI budget enforcement; dispatch/routing honor Lean fallback. |

## Findings

| # | Sev | Location | Finding | Consequence | Fix |
| --- | --- | --- | --- | --- | --- |
| 1 | S3 | `optional/runtime/sdlc.py:4421` | `config --token-saving off` when never turned on falls back to literal `"Lean"` instead of `default_effort_mode(project)` | Non-blocking; flips an unmodified `Normal` install to `Lean` if `off` is invoked without a prior `on`; recoverable with `config --effort normal` | Follow-up item to fall back to `default_effort_mode(project)` |
