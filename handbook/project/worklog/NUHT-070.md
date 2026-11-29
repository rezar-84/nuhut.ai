## NUHT-070 — doctor reports edited kit files and extensions that Extensions allowed forbids

**Date:** 2026-11-29 **Tier:** 2 **Effort:** Normal
**Status:** Done
**Branch/commits:** `main` / `5f26efa`

### What changed

- Added `check_manifest_drift(project, out)` in `optional/runtime/sdlc.py` and wired it into `doctor()`. It checks `.ai-sdlc/manifest.json` `files` hashes and warns on edited or missing kit files, noting that `install.sh --upgrade` overwrites local edits.
- Added unit tests in `tests/unit/test_doctor_checks.py` covering manifest drift and blocked executable extensions when `Extensions allowed` is `none` (confirming `check_extensions` already warns on blocked extensions).

### Why

`doctor` previously did not compare kit files against `.ai-sdlc/manifest.json` hashes, leaving hand-edited kit files unreported until an upgrade overwrote them.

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

Verify file hashes in `manifest.json` inside `doctor()` with path-traversal guards, and add unit coverage for both manifest drift and `Extensions allowed: none`.

### Reviews

Self-verified via unit tests and fast smoke suite.
