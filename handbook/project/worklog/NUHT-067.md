## NUHT-067 — Reviewer never defaults to codex; config and dispatch accept registry reviewers (touch: optional/runtime/view)

**Date:** 2026-11-29 **Tier:** 2 **Effort:** Normal
**Status:** Done
**Branch/commits:** `main` / `725f102..f190f6c`

### What changed

- Merge fix/NUHT-067: no silent codex reviewer (f190f6c)
- fix(NUHT-067): no silent codex reviewer; config saves any registry reviewer (725f102)

Files: `CHANGELOG.md`, `docs/cli.md`, `docs/multi-agent.md`, `optional/runtime/sdlc.py`, `optional/runtime/view.html`, `optional/runtime/view/js/05-chrome.js`, `optional/runtime/view/js/28-threads-chat-action-stream.js`, `optional/runtime/view/js/30-kit-control-repair-panel.js`, `tests/smoke.py`

### Why

When `preferred_reviewer` was unset, `sdlc.py` silently fell back to `codex`, spending a user's Codex budget unasked; `config --reviewer` only accepted `codex/claude/gemini`, rejecting registry/extension agents; and `dispatch --reviewer` and the viewer defaulted to `codex`. Derived allowed reviewers from `reviewer_choices()` and removed the silent default.

### Verified

- `checks.lint` — Verified: pass — run 20261129T081316Z, commit f190f6c
- `checks.unit` — Verified: pass — run 20261129T081316Z, commit f190f6c (with `ANTIGRAVITY_AGENT` unset; `test_hooks_command` in `tests/smoke.py` does not strip `ANTIGRAVITY_AGENT`)
- `checks.build` — Verified: pass — run 20261129T081316Z, commit f190f6c
- `checks.integration` — Not run (fast verify: CI runs it)

### Not done

Nothing deferred.

### Discovered

`test_hooks_command` in `tests/smoke.py` strips `CLAUDECODE`, `GEMINI_CLI`, `CODEX_SANDBOX`, etc. from the simulated human environment, but not `ANTIGRAVITY_AGENT`.

### Decisions

None.

### Assumptions used

None.

### Plan

Replace hardcoded reviewer tuples with `reviewer_choices()`, remove the silent `codex` fallback in `sdlc.py` and the viewer, and rebuild `view.html`.

### Reviews

Merged to `main` in `f190f6c`.
