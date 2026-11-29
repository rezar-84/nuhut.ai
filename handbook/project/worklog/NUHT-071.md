## NUHT-071 — doctor reports charter Commands rows that disagree with profile.json

**Date:** 2026-11-29 **Tier:** 2 **Effort:** Normal
**Status:** Done
**Branch/commits:** `main` / `5f26efa`

### What changed

- Updated `check_profile()` in `optional/runtime/sdlc.py` so it only skips `detected` stages when the charter row is blank (`""`), not when it is `"absent"` or disagrees with `profile.json`.
- Added unit test in `tests/unit/test_doctor_checks.py`.

### Why

`check_profile()` previously skipped every stage in `detected_commands(project)`, hiding disagreements when the charter declared `absent` while `profile.json` still held a detected command.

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

Narrow the `check_profile()` skip condition from `stage not in detected` to `not (stage in detected and charter.get(stage, "") == "")`.

### Reviews

Self-verified via unit tests and fast smoke suite.
