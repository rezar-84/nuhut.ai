## NUHT-084 — GitHub Issues: issues sync (labels, assignee, close) and Closes #N on PRs and finish commits (touch: optional/extensions/github-issues, optional/runtime/sdlc.py, optional/runtime/dispatch.py, tests/unit, docs, README.md, CHANGELOG.md)

**Date:** 2026-12-19 **Tier:** 1 **Effort:** Lean
**Status:** Done (approved by `rezar-84`)
**Approved:** rezar-84
**Branch/commits:** `feat/NUHT-084-issues-sync` / `5f9f184..0a073f8`

### What changed

- chore(NUHT-084): mirror the runtime and github-issues extension into the self-install (0a073f8)
- feat(NUHT-084): issues sync, and Closes #N on PRs and finish commits (5f9f184)

Files: `CHANGELOG.md`, `README.md`, `docs/cli.md`, `docs/extensions.md`, `optional/extensions/github-issues/issues.py`, `optional/extensions/github-issues/nuhut-extension.json`, `optional/runtime/dispatch.py`, `optional/runtime/sdlc.py`, `tests/unit/test_issues_sync.py`

### Why

Linked issues never learned that an item moved or finished. The repository stays the source of truth; two-way sync was rejected because anyone can write to a public issue.

### Verified

- `checks.lint` — Verified: pass — run 20261219T105909Z, commit 0a073f8
- `checks.unit` — Verified: pass — run 20261219T105909Z, commit 0a073f8
- `checks.integration` — Verified: pass — run 20261219T105909Z, commit 0a073f8
- `checks.build` — Verified: pass — run 20261219T105909Z, commit 0a073f8

### Not done

Closing and assigning are not tested on real GitHub (opening, linking and labelling are, on issue 4); the documented Actions workflow is not enabled or run here; comments are not imported, on purpose.

### Discovered

The installed github-issues extension was behind its source, and validate.py does not check extensions for that; plan-check reports committed changes under the installed extensions folder as untouched.

### Decisions

none

### Assumptions used

none

### Plan

[NUHT-084.md](plans/NUHT-084.md)

### Reviews

- [NUHT-084-ship-architect.md](reviews/NUHT-084-ship-architect.md)
