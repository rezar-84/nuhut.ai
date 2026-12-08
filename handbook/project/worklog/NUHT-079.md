## NUHT-079 — Path B debloat & cross-model hardening: fast verify (<30s), owed plan-check, guarded Commands rows, design-stage plan review, duplicate-ID merge guard, lease cleanup, and routing.py cleanup (touch: handbook/project/charter.md, optional/runtime/routing.py, optional/runtime/finish.py, optional/runtime/sdlc.py, optional/runtime/shards.py, tests/unit/test_model_economy.py, tests/unit/test_hardening.py, .ai-sdlc/bin/)

**Date:** 2026-12-08 **Tier:** 2 **Effort:** Normal
**Status:** Done
**Branch/commits:** `feat/NUHT-079-debloat-hardening` / `a1c39fa..fe7f532`

### What changed

- fix(NUHT-079): guard claims.registry lookup for minimal claim release mocks (fe7f532)
- feat(NUHT-079): debloat routing, speed up fast verify, enforce plan-check, guard Commands rows, fix design review, duplicate-ID merge guard, and synced lease release (a1c39fa)

Files: `optional/runtime/finish.py`, `optional/runtime/routing.py`, `optional/runtime/sdlc.py`, `optional/runtime/shards.py`, `tests/unit/test_hardening.py`, `tests/unit/test_model_economy.py`

### Why

Debloat routing.py, speed up fast verify from 11m40s to ~7s, and close cross-model enforcement gaps (owed plan-check, guarded Commands rows, design-stage plan review, duplicate-ID merge guard, synced lease cleanup)

### Verified

- `checks.lint` — Verified: pass — run 20261208T091121Z, commit fe7f532
- `checks.unit` — Verified: pass — run 20261208T091121Z, commit fe7f532
- `checks.build` — Verified: pass — run 20261208T091121Z, commit fe7f532

### Not done

nothing

### Discovered

nothing

### Decisions

Moved slow smoke tests out of checks.unit while keeping full tests/smoke.py in checks.integration and CI

### Assumptions used

none

### Plan

Path B debloat and cross-model hardening

### Reviews

self-checked; 54/54 unit tests + ci_check, shard_merge_driver, and finish smoke suites green
