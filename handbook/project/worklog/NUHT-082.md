## NUHT-082 — Fix config --token-saving off fallback, sharded rotate-worklog, and self-hosted kit manifest/worklog drift

**Date:** 2026-12-09 **Tier:** 1 **Effort:** Lean
**Status:** Parked (awaiting `rezar-84` Tier 1 merge approval)
**Branch/commits:** `fix/NUHT-082-token-saving-rotate-manifest` / `d4c3196..a43972c`

### What changed

- `d4c3196` — Fix `config --token-saving off` effort fallback, remove archived shards in `finish.rotate_worklog()`, add reproducing unit tests, sync `.ai-sdlc/bin/`, refresh 4 outdated self-hosted kit files + 12 manifest digests, and rotate 47 older worklog entries into `handbook/project/worklog-archive/2026-part2.md` (`doctor` warnings: 15 → 2).
- `ba0047c` — Promote `NUHT-082` to Tier 1 (touches `.ai-sdlc/**`) and add `handbook/project/plans/NUHT-082.md`.
- `a43972c` — Preserve all four governance rows (`effort_mode`, `independent_review`, `tier_rules`, `agent_budget`) on `config --token-saving off` without a prior snapshot; render fresh from shards before cutting in `rotate_worklog()`, write atomically, report removed shard counts, and strengthen unit tests (68/68 pass).

### Why

Close `NUHT-080` review finding S3-G plus its pre-existing governance-downgrade siblings, fix `rotate-worklog` breaking `render --check` on sharded repos, and clear 11 actionable self-hosted `doctor` warnings (10 manifest digest mismatches + 2,841-line `worklog.md`).

### Verified

- `checks.lint` — Verified: pass — 1.9s — run `20261209T003452Z`, commit `a43972ca965b` (`python3 validate.py`)
- `checks.unit` — Verified: pass — 6.7s — run `20261209T003452Z`, commit `a43972ca965b` (`--selftest` + 68/68 `tests/unit`)
- `checks.integration` — Verified: pass — 453.7s — run `20261209T003452Z`, commit `a43972ca965b` (`python3 tests/run.py --jobs 4`)
- `checks.build` — Verified: pass — 0.1s — run `20261209T003452Z`, commit `a43972ca965b` (`python3 tools/build_view.py --check`)
- `sdlc.py bite` — PASS (exit 0 with change, exit 1 without; `.ai-sdlc/evidence/20261209T002809Z-bite`)

### Not done

- Merge to `main` (Tier 1 human approval required from `rezar-84`).

### Discovered

- Non-blocking S3s from Claude Fable review: `check_worklog_size` counts on-disk `worklog.md` while `rotate_worklog` counts the fresh shard render; preview (`apply=False`) shard-removal message and blank/undecided fallback arms on `token-saving off` could use dedicated unit assertions in a follow-up.

### Decisions

- No ADR needed (bug fixes and self-hosted kit sync; no new dependency, data model, or interface).

### Assumptions used

none

### Plan

`handbook/project/plans/NUHT-082.md`

### Reviews

Independent Tier 1 ship review by `claude-code` (`fable`) across 2 rounds (`ba0047c` → `a43972c`): **Approve** across all 4 Tier 1 roles (`product-manager`, `architect`, `security`, `qa`) in `handbook/project/reviews/NUHT-082-ship-architect.md`.
