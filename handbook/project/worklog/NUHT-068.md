## NUHT-068 — render refuses on an unsharded install instead of rewriting from empty shards

**Date:** 2026-11-29 **Tier:** 2 **Effort:** Normal
**Status:** Done
**Branch/commits:** `main` / `5f26efa`

### What changed

- Added `_has_render_shards(project)` in `optional/runtime/shards.py` to check for `.json` shards in `items/` or `.md` shards in `worklog/`.
- Updated `shards.render()` to return `{"in_sync": True, "unsharded": True, "drift": [], "files": []}` without writing when no shards exist.
- Updated `_cmd_render()` in `optional/runtime/sdlc.py` to report unsharded installs and exit 0 for `--check` and 1 when refusing to write.
- Added test-first unit tests in `tests/unit/test_render_unsharded.py`.

### Why

On an unsharded install, `render --check` reported drift and `render` would overwrite `backlog.md` and `worklog.md` from empty shards. Refusing when no shards exist prevents data loss.

### Verified

- `checks.lint` — Verified: pass — `python3 validate.py`
- `checks.unit` — Verified: pass — `python3 optional/runtime/sdlc.py --selftest && python3 tests/run.py --fast --jobs 8` and `python3 -m unittest discover -s tests/unit`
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

Detect absence of item/worklog shards before rendering; return `unsharded: True` from `shards.render()` and refuse writes in `_cmd_render()`.

### Reviews

Self-verified via unit tests and fast smoke suite.
