## NUHT-087 — /sdlc-issues: GitHub issue intake command, and pull notes for unlinked item IDs

**Date:** 2026-12-22 **Tier:** 2 **Effort:** Normal
**Status:** Done
**Branch/commits:** `feat/NUHT-087-sdlc-issues` / `3b7ef2d..bb52bd6`

### What changed

- chore(NUHT-087): record the verify run (bb52bd6)
- test(NUHT-087): count the slash commands instead of expecting eight (440baab)
- feat(NUHT-087): /sdlc-issues for GitHub issue intake, and pull notes for unlinked item IDs (3b7ef2d)

Files: `tests/smoke.py`, `CHANGELOG.md`, `README.md`, `docs/cli.md`, `docs/extensions.md`, `optional/claude-commands/sdlc-issues.md`, `optional/extensions/github-issues/issues.py`, `template/docs/CARD.md`, `template/docs/process/07-traceability.md`, `tests/unit/test_issues_sync.py`

### Why

The issues commands existed but nothing an agent reads mentioned them. A command keeps intake human-decided: the agent suggests, the person chooses. Loosening the link rule for unmapped authors was rejected: the note explains the duplicate instead.

### Verified

- `checks.lint` — Verified: pass — run 20261222T101557Z, commit 440baab
- `checks.unit` — Verified: pass — run 20261222T101557Z, commit 440baab
- `checks.build` — Verified: pass — run 20261222T101557Z, commit 440baab

### Not done

Not tried against a real repository's issues; the note is tested against a fake gh. This repository's handbook/ and .ai-sdlc/ copies follow at the next kit upgrade.

### Discovered

A smoke check expected exactly eight commands; it now counts them.

### Decisions

none

### Assumptions used

none

### Plan

[NUHT-087.md](plans/NUHT-087.md)

### Reviews

Self-review by the building agent against the plan; the charter requires no independent review.
