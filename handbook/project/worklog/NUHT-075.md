## NUHT-075 — Runner capability labels (requires on items, --label on parallel/dispatch)

**Date:** 2026-11-30 **Tier:** 2 **Effort:** Normal
**Status:** Done
**Branch/commits:** `main`

### What changed

- Added `_clean_labels()` and `requires` field normalization in `optional/runtime/shards.py`.
- Carried `requires` through `claims.items()` and added `labels=None` filtering (`unmatched_labels`) to `claims.parallel()` in `optional/runtime/claims.py`.
- Wired `--label` through `select_waves_preview()` and `run_dispatch()` in `optional/runtime/dispatch.py`.
- Added `--requires` to `item` and `--label` to `parallel` and `dispatch` in `optional/runtime/sdlc.py`, and documented both in `docs/cli.md` and `docs/multi-agent.md`.
- Added unit tests in `tests/unit/test_runner_labels.py`.

### Why

Multi-machine workers running `parallel --sync-refs` or `dispatch --sync-refs` need to avoid claiming items whose builds or checks require capabilities (e.g. `macos`, `docker`) that the current host lacks.

### Verified

- `checks.lint` — Verified: pass — `python3 validate.py`
- `checks.unit` — Verified: pass — `python3 optional/runtime/sdlc.py --selftest && python3 tests/run.py --fast --jobs 8` and `python3 -m unittest discover -s tests/unit` (39 tests)
- `checks.build` — Verified: pass — `python3 tools/build_view.py --check`
- `checks.integration` — Not run (fast verify: CI runs it)

### Not done

Nothing deferred.

### Discovered

Nothing.

### Decisions

None.

### Assumptions used

None.

### Plan

Store optional normalized lowercase `requires` labels on item shards and filter Ready items in `claims.parallel()` when `--label` is provided.

### Reviews

Self-verified via unit tests and fast smoke suite.
