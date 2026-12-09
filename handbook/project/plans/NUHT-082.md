# Plan — NUHT-082: Fix token-saving off fallback, sharded rotate-worklog, and self-hosted kit drift

**Tier:** 1 (touches `.ai-sdlc/**`, declared Tier 1 in `handbook/project/charter.md`)  
**Owner:** architect  
**Effort:** Lean  

## Problem

1. `config --token-saving off` invoked without a prior `on` falls back to literal `"Lean"` instead of `default_effort_mode(project)` (`NUHT-080` review finding S3-G), flipping an unmodified `Normal` install to `Lean`.
2. `finish.rotate_worklog(..., apply=True)` moves older entries out of `worklog.md` into `worklog-archive/`, leaving the corresponding `<docs>/project/worklog/<ID>.md` shards behind so the next `sdlc.py render --check` fails and `sdlc.py render` restores all rotated entries.
3. This repo's self-hosted kit carries 10 stale manifest digests (4 outdated kit files + 6 stale hashes) and an unrotated 2,841-line `handbook/project/worklog.md`, producing 11 actionable `doctor` warnings.

## Approach

1. Update `optional/runtime/sdlc.py` (`configure_kit` `token_saving`) to preserve all four governance rows (`effort_mode`, `independent_review`, `tier_rules`, and `agent_budget`) from the current charter when `off` is invoked without a prior `pre_token_saving` snapshot, and remove dead fallback arms on `on`.
2. Update `optional/runtime/finish.py` (`rotate_worklog`) to render fresh from worklog shards before cutting (preventing loss of unrendered shard edits), write the archive and trimmed `worklog.md` atomically via `shards._atomic_write_text`, remove archived `<ID>.md` shard files after writing, re-render `worklog.md`, and report removed shard counts in preview/apply output.
3. Add reproducing unit tests in `tests/unit/test_hardening.py` (Strict + Tier 1 + custom budget preservation; unrendered shard edit archival + archived shard deletion + kept shard retention) and verify they bite with `sdlc.py bite`.
4. Mirror updated runtime scripts to `.ai-sdlc/bin/`, refresh the 4 outdated self-hosted kit files from templates, update all 12 manifest digests in `.ai-sdlc/manifest.json`, and run `sdlc.py fix rotate-worklog --apply` + `sdlc.py render`.

## Files that change

- `optional/runtime/sdlc.py`
- `optional/runtime/finish.py`
- `tests/unit/test_hardening.py`
- `.ai-sdlc/bin/sdlc.py`
- `.ai-sdlc/bin/finish.py`
- `.ai-sdlc/manifest.json`
- `.claude/commands/sdlc-finish.md`
- `.agents/skills/sdlc-finish/SKILL.md`
- `handbook/process/05-change-control.md`
- `handbook/process/10-multi-agent.md`

## Rollback

Revert the `NUHT-082` commits. Archived worklog entries remain preserved in `handbook/project/worklog-archive/2026-part2.md` and git history restores the deleted shards if reverted.

## Verification

- `sdlc.py bite "python3 -m unittest discover -s tests/unit"` (already proved: exit 0 with change, exit 1 without).
- Full Tier 1 `python3 .ai-sdlc/bin/sdlc.py verify --item NUHT-082` (`lint`, `unit`, `integration --jobs 4`, `build`).
- Independent ship review via Claude (`--model fable`).
- `ci-check --base main --head HEAD --charter-ref main`, `render --check`, `doctor --strict`, `plan-check NUHT-082 --strict`, `validate.py`.
