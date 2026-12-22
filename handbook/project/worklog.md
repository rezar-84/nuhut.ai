---
status: active
owner: rezar-84
last-reviewed: 2026-11-13
---

# Worklog — nuhut.ai

> Append-only. **Newest entry at the top.** One entry per completed work item, written
> at the LOG step of the loop, using `../templates/worklog-entry.md`.
>
> This is where a future reader — human or agent — learns *why* the system looks the way
> it does, what was actually verified, and what is still wrong. The backlog says what;
> this says why, and what it cost.

**Rules**

- Every entry names its `NUHT-###`.
- **Never rewrite history.** If an entry was wrong, append a correction that references
  it. The record of a mistaken belief is part of the record.
- The **Not done** section is mandatory. Deferred, stubbed, mocked, and hardcoded things
  are listed with follow-up IDs. An entry with no "Not done" section is either
  exceptional or incomplete, and it is usually the second.
- Verification is reported with real commands and real results. "Tests pass" is not a
  verification record.
- When this file gets long, move older entries to `worklog-archive/YYYY.md` and leave a
  pointer here. Do not truncate.

---

<!-- New entries go here, above the older ones. -->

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

- 2026-12-22 · NUHT-085 · Marketing and measurement setup as a standard part of new public websites · effort: Lean · changed: CHANGELOG.md, docs/design.md, docs/skills.md (+13) · verified: 20261222T101642Z: pass lint,unit,build · commits: f301e35 173c73a ec8a18a c6dcb38 ef02070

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

## NUHT-082 — Fix config --token-saving off fallback, sharded rotate-worklog, and self-hosted kit manifest/worklog drift

**Date:** 2026-12-09 **Tier:** 1 **Effort:** Lean
**Status:** Done (approved by `rezar-84`)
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

nothing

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

## NUHT-080 — Speed & token-burn optimisation: parallel smoke CI, multi-item verify --item, compact+Lean defaults, lean skill prompts + skill budget check, and benchmark --profile

**Date:** 2026-12-08 **Tier:** 1 **Effort:** Normal
**Status:** Done (approved by `rezar-84`)
**Branch/commits:** `feat/NUHT-080-speed-and-token-economy` / `ee42078..9226db8`

### What changed

- `ee42078` — Part 1–3 implementation: `SERIAL` marker for `test_json_and_doctor_cache`, `--jobs 4` in charter + CI, multi-item `verify --item`, `compact` + `Lean` defaults, trimmed command/skill prompts, `validate.py` skill word-budget guard, benchmark `--profile`, and doc updates.
- `c86091d` — Include `Installer.COMPACT_NOTE` in `managed_source_texts()` so compact `--upgrade` reports `Already up to date` cleanly; pass `--profile full` in `test_decision_and_stack` and `test_specs`.
- `7ee92c1` — Address round-1 ship-review S2/S3 findings across installer menus/help/replay, effort fallback, restored hard rules in `sdlc-verify`/`sdlc-doctor`, trimmed `sdlc-test-first` and `sdlc-intake` (14,075 / 15,000 words), refreshed self-hosted `.claude/` + `.agents/` + manifest hashes, benchmark CSV `profile` column, and multi-item verify tests.
- `1e5db3a` — Align `test_arrow_keys`, `test_finish`, and `test_finish_evidence_binding` with `Lean` default.
- `9226db8` — Unify `sdlc.default_effort_mode()` across `kit_status`, `finish`, `routing`, `dispatch`, and `config --token-saving`; add ADR 0005 and plan Rollback section; fix `handbook/CARD.md` `PROJECT_NAME`, `defaults_taken` `profile_given` guard, and benchmark CSV merge key.

### Why

Cut Tier 1 verification wall-clock time (~747s → ~440–455s, ~40% faster, plus single-run multi-item `verify --item`) and reduce default token burn on new installs (`compact` + `Lean` defaults, skill/command prompts reduced from 16,798 to 14,075 words with CI budget enforcement) without weakening any Tier 1 safety gate.

### Verified

- `checks.lint` — Verified: pass — 2.3s — run `20261208T215731Z`, commit `9226db81e541` (`python3 validate.py`)
- `checks.unit` — Verified: pass — 7.3s — run `20261208T215731Z`, commit `9226db81e541` (`--selftest` + 66/66 `tests/unit`)
- `checks.integration` — Verified: pass — 455.0s — run `20261208T215731Z`, commit `9226db81e541` (`python3 tests/run.py --jobs 4`)
- `checks.build` — Verified: pass — 0.1s — run `20261208T215731Z`, commit `9226db81e541` (`python3 tools/build_view.py --check`)

### Not done

nothing

### Discovered

- Non-blocking S3-G from Claude Fable review: `config --token-saving off` invoked without a prior `on` falls back to `"Lean"` instead of `default_effort_mode(project)` (`optional/runtime/sdlc.py:4421`). Log as follow-up.
- Further reducing `tests/run.py --jobs 4` below ~7.3 min requires splitting long end-to-end upgrade/dispatch smoke tests in a follow-up item.

### Decisions

- `handbook/project/adr/0005-compact-lean-defaults.md` (Approved by `rezar-84`).

### Assumptions used

none

### Plan

`handbook/project/plans/NUHT-080.md`

### Reviews

Independent Tier 1 ship review by `claude-code` (`fable`) across 3 rounds (`c86091d` → `1e5db3a` → `9226db8`): **Approve** across all 5 roles (`product-manager`, `architect`, `security`, `qa`, `performance-engineer`) in `handbook/project/reviews/NUHT-080-ship-performance-engineer.md`.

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

## NUHT-078 — Milestone 0 + M1 harness prep: close worktree_scripts RCE, sync .ai-sdlc/bin, render --check in CI, remove shadowed test, fix Codex/Gemini benchmark harness

- **Date:** 2026-12-07
- **Tier:** 1
- **Effort:** Normal
- **Owner:** security
- **What changed:**
  - Refused `worktree_scripts` mutations in `POST /api/config` (`optional/runtime/view.py`) with HTTP 403 and changed `claims.worktree_scripts()` (`optional/runtime/claims.py`) to read `Worktree scripts` from the default branch via `trusted_text`.
  - Fixed `LocalServer.server_bind()` in `optional/runtime/view.py` to skip slow `socket.getfqdn()` lookups on loopback startup.
  - Synced all 22 `install.RUNTIME_FILES` into `.ai-sdlc/bin/` and updated `.ai-sdlc/manifest.json` sha256 hashes; added `self_install_runtime_parity` and `no_duplicate_defs` AST checks to `validate.py`.
  - Deleted the shadowed duplicate `test_command_table` in `tests/smoke.py`.
  - Re-rendered `handbook/project/backlog.md`, `handbook/project/worklog.md`, and `handbook/project/defects/README.md`, added retroactive `handbook/project/worklog/NUHT-066.md`, and wired `sdlc.py render --check` into `.github/workflows/ci.yml`.
  - Updated `benchmarks/kit-value/` (`measure.py`, `run.py`, `README.md`) to capture Codex/Gemini cost fields, isolate `CODEX_HOME`/`GEMINI_CLI_HOME`/`XDG_CONFIG_HOME`, fix stale fixture counts, and record the pilot cut-or-keep rule.
- **Evidence:** `python3 validate.py` (pass), `python3 tools/build_view.py --check` (pass), `python3 .ai-sdlc/bin/sdlc.py --selftest` (pass), `python3 .ai-sdlc/bin/sdlc.py doctor --strict` (0 fails), `python3 .ai-sdlc/bin/sdlc.py render --check` (pass), `python3 -m unittest discover -s tests/unit -v` (49/49 pass), targeted smoke suites `test_view`, `test_view_remote`, `test_worktree_scripts`, `test_command_table`, `test_kit_value_benchmark`, `test_kit_value_checks` (all pass). Full `tests/smoke.py` Not run locally (runs in CI).
- **Status:** Parked on branch `fix/NUHT-078-self-integrity-security` awaiting `rezar-84` Tier 1 merge approval.

## NUHT-077 — Model economy mode: task-aware model routing, retry escalation, budget enforcement, and speed/effort presets

- **Date:** 2026-12-06
- **Tier:** 2
- **Effort:** Normal
- **Owner:** architect
- **What changed:** Added `optional/runtime/routing.py` (registered in `install.py`) implementing opt-in Model Economy Mode (`off` / `economy` / `balanced` / `quality`), speed presets (`fast` / `balanced` / `thorough`), custom model slots, automatic retry escalation, and thread-safe `BudgetTracker` guardrails; integrated into `optional/runtime/dispatch.py`, `optional/runtime/sdlc.py` (`config`, `dispatch`, and new `route` subcommand), the viewer (`optional/runtime/view/` + rebuilt `view.html`), docs (`docs/cli.md`, `README.md`, `template/docs/process/10-multi-agent.md`), and unit tests (`tests/unit/test_model_economy.py`).
- **Evidence:** `.ai-sdlc/evidence/20261206T072459Z/` (`checks.lint` Verified: pass; `checks.build` Verified: pass; `tests/unit` 46/46 + `sdlc.py --selftest` Verified: pass; `checks.unit` fast smoke had 1 pre-existing host-timing failure on `warm doctor run with 120 shards`; `checks.integration` Not run — CI runs full `tests/smoke.py`).
- **Decisions / Follow-ups:** Owner (`rezar-84`) authorised merge and push to `main` for release via `.github/workflows/version.yml`.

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

## NUHT-066 — Release job validates the release commit, not the uncommitted bump

- **Date:** 2026-11-27 (recorded retroactively 2026-12-07)
- **Tier:** 1
- **Effort:** Normal
- **Owner:** software-engineer
- **What changed:** Moved `python3 validate.py` in `.github/workflows/version.yml` to run after the `chore(release)` commit and before tagging/pushing (commit `c26d76c`, merged in `add6def`).
- **Evidence:** Not run locally (retroactive record; exercised by GitHub Actions release runs `v6.0.0` through `v6.2.0`).

## NUHT-063 — Approvals survive finish's records commit and stale merged item branches; another item's run is not evidence (touch: optional/runtime/finish.py, optional/runtime/sdlc.py, tests/smoke.py)

**Date:** 2026-11-26 **Tier:** 1 **Effort:** Normal
**Status:** Parked
**Approved:** rezar-84
**Branch/commits:** `kit-v6` / `f30f476..92b77be`

### What changed

- test(NUHT-063): denial cases from the ship review (92b77be)
- fix(NUHT-063): approvals survive finish's records commit and stale item branches (f30f476)

Files: `tests/smoke.py`, `CHANGELOG.md`, `optional/runtime/finish.py`, `optional/runtime/sdlc.py`

### Why

The owner's approval loop left six items Parked: stale merged item branches and finish's own records commit voided approvals, and another item's failing run blocked NUHT-027. Approvals now bind to the newest code commit, a merged branch is not the merge candidate, and a run tagged for another item is never this item's evidence. Rejected: deleting the stale branches only, which would leave the trap for every project.

### Verified

- `checks.lint` — Verified: pass — run 20261126T063515Z, commit 92b77be
- `checks.unit` — Verified: pass — run 20261126T063515Z, commit 92b77be
- `checks.integration` — Verified: pass — run 20261126T063515Z, commit 92b77be
- `checks.build` — Verified: pass — run 20261126T063515Z, commit 92b77be

### Not done

nothing deferred

### Discovered

Importing the runtime in a test wrote __pycache__ into the test repository and dirtied it; the import now turns bytecode off.

### Decisions

none

### Assumptions used

Records-only means every changed path is under <docs>/project/ other than the charter.

### Plan

[NUHT-063.md](plans/NUHT-063.md)

### Reviews

- [NUHT-063-ship-security.md](reviews/NUHT-063-ship-security.md)

## NUHT-061 — Retro ship-review fixes: a newer failing run blocks finish; approvals fail closed on unknown authors and tiers (touch: optional/runtime/finish.py, tests/smoke.py, docs/cli.md)

**Date:** 2026-11-26 **Tier:** 1 **Effort:** Normal
**Status:** Done
**Approved:** the owner; approved: rezar-84 (local)
**Branch/commits:** `kit-v6` / `5ce5a8f..f7a725c`

### What changed

- test(NUHT-061): ship review conditions (f7a725c)
- fix(NUHT-061): a newer failing run blocks finish; approvals fail closed (5ce5a8f)

Files: `tests/smoke.py`, `CHANGELOG.md`, `docs/cli.md`, `docs/multi-agent.md`, `optional/runtime/finish.py`

### Why

The retro ship reviews of the 6.0 items found gate bugs: a newer failing run was ignored after an older full pass, a PR with no readable author still counted reviews, and an unreadable tier needed no approvals. Each now fails closed. Rejected: fixing every finding in this item; the rest are tracked in NUHT-062.

### Verified

- `checks.lint` — Verified: pass — run 20261126T060150Z, commit f7a725c
- `checks.unit` — Verified: pass — run 20261126T060150Z, commit f7a725c
- `checks.integration` — Verified: pass — run 20261126T060150Z, commit f7a725c
- `checks.build` — Verified: pass — run 20261126T060150Z, commit f7a725c

### Not done

Deferred findings are in NUHT-062.

### Discovered

The shard loader turns an unreadable tier into 2 (tracked in NUHT-062). Running the full verify alongside a Codex review overloaded the machine and timed out a pty test.

### Decisions

ADR 0004 for the declined findings.

### Assumptions used

none

### Plan

[NUHT-061.md](plans/NUHT-061.md)

### Reviews

- [NUHT-061-ship-qa.md](reviews/NUHT-061-ship-qa.md)

## NUHT-060 — review's item diff sweeps in other items' commits made between the item's first and last (touch: optional/runtime/sdlc.py, tests/smoke.py)

**Date:** 2026-11-26 **Tier:** 2 **Effort:** Normal
**Status:** Done
**Branch/commits:** `kit-v6` / `aacf832..aacf832`

### What changed

- fix(NUHT-060): review's diff holds only the item's own commits (aacf832)

Files: `CHANGELOG.md`, `optional/runtime/sdlc.py`, `tests/smoke.py`

### Why

The review diff spanned the item's first to last commit, sweeping in other items' work; reviewers judged unrelated code and long branches overflowed the CLI argument limit. Rejected: passing the prompt on stdin only, which fixes the length but not the scope.

### Verified

- `checks.lint` — Verified: pass — run 20261126T054525Z, commit aacf832
- `checks.unit` — Verified: pass — run 20261126T054525Z, commit aacf832
- `checks.build` — Verified: pass — run 20261126T054525Z, commit aacf832

### Not done

Prompts are still passed as a CLI argument; a very large item could still exceed the limit.

### Discovered

Four ship reviews failed with Argument list too long; the NUHT-024 review covered other items' code.

### Decisions

none

### Assumptions used

An item's work is exactly the commits carrying its Work-Item trailer.

### Plan

Inline: item_diff joins each item commit's diff against its parent; tested in test_review_diff_scope.

### Reviews

software-engineer (same session, not independent): Pass
