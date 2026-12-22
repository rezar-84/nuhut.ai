---
status: active
owner: product-manager
last-reviewed: 2026-11-13
---

# Backlog — nuhut.ai

> **This table stays terse. One line per item.** Narrative — what happened, what was
> verified, what was discovered — goes in `worklog.md`, found via the ID.
>
> Column rules, the eight status values, and why the separation matters:
> `../process/07-traceability.md`.
>
> **How the sections and the eight statuses line up.** An item's row moves between
> sections as its status changes; the `Status` cell is always the precise value.
>
> | Section | Statuses it holds | Columns |
> | --- | --- | --- |
> | Now | `In progress`, `In review` | the six-column spec |
> | Next | `Ready` | the six-column spec |
> | Blocked | `Blocked` | six-column spec **+ Who can unblock, Since** |
> | Parked | `Parked` | six-column spec **+ Waiting on whom, For what decision, Since** |
> | Later | `Deferred` | six-column spec **+ Becomes relevant when** |
> | Done | `Done` | six-column spec **+ Completed** |
> | Dropped | `Dropped` | six-column spec **+ Why dropped, When** |
>
> Every section carries the six mandated columns, in order, and adds its own to the
> right. A row never loses a cell by moving — that is how the Owner role and Tier of a
> finished item survive to be looked up later.

## Now

Actively in progress. Keep this short enough to be real — if everything is here, nothing
is prioritised.

| ID | Task | Tier | Owner role | Depends on | Status |
| --- | --- | --- | --- | --- | --- |

## Next

Agreed, not started. Ordered by priority.

| ID | Task | Tier | Owner role | Depends on | Status |
| --- | --- | --- | --- | --- | --- |
| NUHT-062 | 6.0 retro ship-review follow-ups (release resumability, semver, deploy ledger durability) | 2 | devops-sre |  | Ready |
| NUHT-072 | Audit work-item shape: whole-project role audits with templates and review naming (touch: optional/runtime/sdlc.py) | 2 | software-engineer |  | Ready |
| NUHT-083 | Warm doctor speed check fails on a loaded machine in serial runs (touch: tests/smoke.py) (touch: tests/smoke.py) | 3 (effort: Lean) | qa |  | Ready |

## Blocked

Cannot proceed. The blocker must be a real, identified thing with an owner — not "needs
more thought".

| ID | Task | Tier | Owner role | Depends on | Status | Who can unblock | Since |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Parked — awaiting a human

Built and verified as far as an agent can take it; stopped at an approval or a waiver
only a named human can give. This is a finished state for the agent, not an excuse to
proceed. See "Waiting on a human" in `../process/00-operating-model.md`.

| ID | Task | Tier | Owner role | Depends on | Status | Waiting on whom | For what decision | Since |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NUHT-074 | Lease TTL and renewal on refs/nuhut/claims/<ID> (touch: optional/runtime/claims.py, optional/runtime/dispatch.py, optional/runtime/sdlc.py) | 1 | architect |  | Parked | rezar-84 | Tier 1 plan approval: changes claim lease contract | 2026-11-30 |
| NUHT-049 | ADR 0004: the kit records approvals; a system outside the agent's reach authenticates them (touch: handbook/project/adr/0004-trust-boundary.md, handbook/project/adr/README.md) | 1 | architect |  | Parked | rezar-84 | ADR decision: accept or reject the trust boundary (Tier 1 governance) | 2026-11-25 |
| NUHT-037 | view --serve over the network: --host tailscale\|<ip>, access key in the link, read-only unless --allow-actions (touch: optional/runtime/view.py, docs/cli.md) | 1 | software-engineer |  | Parked | rezar-84 | Tier 1 by the charter (view --serve control plane), closed at Tier 2 by mistake: Tier 1 ship review and approval owed (NUHT-041 review finding 8) | 2026-11-23 |
| NUHT-007 | Fresh-context review as a recorded independence level | 1 | architect |  | Parked | rezar-84 | plan and ADR approval: changes a Tier 1 governance gate | 2026-11-21 |

## Later

Valid, not now. Include the condition that would make it now.

| ID | Task | Tier | Owner role | Depends on | Status | Becomes relevant when |
| --- | --- | --- | --- | --- | --- | --- |
| NUHT-008 | Plugin bootstrap for Claude Code / Codex that runs install.py | 2 | devops-sre |  | Deferred | NUHT-005 and v5.0.0 are released |
| NUHT-009 | sdlc-drift: compare living specs and ADRs with code | 2 | architect |  | Deferred | the Specs row is on in a real project and drift is reported |
| NUHT-036 | Run the kit-value benchmark against bench-baseline-v0 and publish results (touch: benchmarks/) | 3 | qa |  | Deferred | Before v6 release notes make benefit claims |

## Done

Newest first. Move to `worklog-archive/` once this section gets long — the worklog is the
permanent record, and the entry is found by ID.

| ID | Task | Tier | Owner role | Depends on | Status | Completed |
| --- | --- | --- | --- | --- | --- | --- |
| NUHT-087 | /sdlc-issues: GitHub issue intake command, and pull notes for unlinked item IDs | 2 | software-engineer |  | Done | 2026-12-22 |
| NUHT-085 | Marketing and measurement setup as a standard part of new public websites | 2 (effort: Lean) | cro-analyst |  | Done | 2026-12-22 |
| NUHT-084 | GitHub Issues: issues sync (labels, assignee, close) and Closes #N on PRs and finish commits (touch: optional/extensions/github-issues, optional/runtime/sdlc.py, optional/runtime/dispatch.py, tests/unit, docs, README.md, CHANGELOG.md) | 1 (effort: Lean) | software-engineer |  | Done | 2026-12-19 |
| NUHT-082 | Fix config --token-saving off fallback, sharded rotate-worklog, and self-hosted kit manifest/worklog drift (touch: optional/runtime/sdlc.py, optional/runtime/finish.py, .ai-sdlc/bin/, .ai-sdlc/manifest.json, .claude/commands/sdlc-finish.md, .agents/skills/sdlc-finish/SKILL.md, handbook/process/05-change-control.md, handbook/process/10-multi-agent.md, handbook/project/, tests/unit/test_hardening.py) | 1 (effort: Lean) | architect |  | Done | 2026-12-09 |
| NUHT-080 | Speed & token-burn optimisation: parallel smoke CI, multi-item verify --item, compact+Lean defaults, lean skill prompts + skill budget check, and benchmark --profile (touch: tests/smoke.py, tests/unit/test_verify_multi_item.py, optional/runtime/, install.py, template/docs/, optional/claude-commands/, optional/skills/, validate.py, handbook/CARD.md, handbook/process/00-operating-model.md, handbook/project/adr/0005-compact-lean-defaults.md, handbook/project/charter.md, .claude/, .agents/, .github/workflows/ci.yml, benchmarks/kit-value/run.py, benchmarks/kit-value/README.md, docs/cli.md, docs/install.md, docs/harnesses.md, README.md, .ai-sdlc/bin/, .ai-sdlc/manifest.json, .ai-sdlc/profile.json) | 1 (effort: Normal) | performance-engineer |  | Done | 2026-12-08 |
| NUHT-079 | Path B debloat & cross-model hardening: fast verify (<30s), owed plan-check, guarded Commands rows, design-stage plan review, duplicate-ID merge guard, lease cleanup, and routing.py cleanup (touch: handbook/project/charter.md, optional/runtime/routing.py, optional/runtime/finish.py, optional/runtime/sdlc.py, optional/runtime/shards.py, tests/unit/test_model_economy.py, tests/unit/test_hardening.py, .ai-sdlc/bin/) | 1 | architect |  | Done | 2026-12-08 |
| NUHT-078 | Milestone 0 + M1 harness prep: close worktree_scripts RCE, sync .ai-sdlc/bin, render --check in CI, remove shadowed test, fix Codex/Gemini benchmark harness (touch: optional/runtime/view.py, optional/runtime/claims.py, optional/runtime/sdlc.py, validate.py, tests/smoke.py, tests/unit/test_worktree_security.py, benchmarks/kit-value/measure.py, benchmarks/kit-value/run.py, benchmarks/kit-value/README.md, .github/workflows/ci.yml, .ai-sdlc/bin/) | 1 | security |  | Done | 2026-12-08 |
| NUHT-077 | Model economy mode: task-aware model routing, retry escalation, budget enforcement, and speed/effort presets (touch: optional/runtime/routing.py, optional/runtime/dispatch.py, optional/runtime/sdlc.py, optional/runtime/view.py, optional/runtime/view/, install.py, docs/cli.md, README.md, template/docs/process/10-multi-agent.md) | 2 | architect |  | Done | 2026-12-06 |
| NUHT-066 | Release job validates the release commit, not the uncommitted bump (touch: .github/workflows/version.yml) | 1 | software-engineer |  | Done | 2026-12-06 |
| NUHT-076 | Document push-based remote runner extension pattern (touch: docs/multi-agent.md, docs/extensions.md) | 3 | software-engineer |  | Done | 2026-11-30 |
| NUHT-075 | Runner capability labels (requires on items, --label on parallel/dispatch) (touch: optional/runtime/shards.py, optional/runtime/claims.py, optional/runtime/dispatch.py, optional/runtime/sdlc.py, docs/cli.md, README.md) | 2 | software-engineer |  | Done | 2026-11-30 |
| NUHT-073 | sdlc-doctor names GEMINI.md for Antigravity; CI check notices a repo's own workflows (touch: optional/runtime/sdlc.py) | 3 | software-engineer |  | Done | 2026-11-29 |
| NUHT-071 | doctor reports charter Commands rows that disagree with profile.json (touch: optional/runtime/sdlc.py) | 2 | software-engineer |  | Done | 2026-11-29 |
| NUHT-070 | doctor reports edited kit files and extensions that Extensions allowed forbids (touch: optional/runtime/sdlc.py) | 2 | software-engineer |  | Done | 2026-11-29 |
| NUHT-069 | Extension nuhut-range error names builtin; template or ext add for a review-only agent (touch: docs/extensions.md) | 3 | software-engineer |  | Done | 2026-11-29 |
| NUHT-068 | render refuses on an unsharded install instead of rewriting from empty shards (touch: optional/runtime/shards.py) | 2 | software-engineer |  | Done | 2026-11-29 |
| NUHT-067 | Reviewer never defaults to codex; config and dispatch accept registry reviewers (touch: optional/runtime/view) | 2 | software-engineer |  | Done | 2026-11-29 |
| NUHT-064 | Smoke test failures show as GitHub annotations (touch: tests/smoke.py) | 3 | software-engineer |  | Done | 2026-11-26 |
| NUHT-063 | Approvals survive finish's records commit and stale merged item branches; another item's run is not evidence (touch: optional/runtime/finish.py, optional/runtime/sdlc.py, tests/smoke.py) | 1 | security |  | Done | 2026-11-26 |
| NUHT-061 | Retro ship-review fixes: a newer failing run blocks finish; approvals fail closed on unknown authors and tiers (touch: optional/runtime/finish.py, tests/smoke.py, docs/cli.md) | 1 | qa |  | Done | 2026-11-26 |
| NUHT-060 | review's item diff sweeps in other items' commits made between the item's first and last (touch: optional/runtime/sdlc.py, tests/smoke.py) | 2 | software-engineer |  | Done | 2026-11-26 |
| NUHT-059 | A routing check in validate.py: each skill's description picks its own prompts and no two collide (touch: validate.py, tests/skill-routing.json, optional/skills/) | 2 | qa |  | Done | 2026-11-26 |
| NUHT-055 | Hooks: commit checks move to git hooks, no guessing at inline code, sdlc.py hooks list/on/off (touch: optional/runtime/hooks.py, optional/runtime/sdlc.py, install.py, tests/smoke.py) | 1 | security |  | Done | 2026-11-26 |
| NUHT-053 | Fast verify: Tier 2 and 3 close on the charter's fast stages; CI and Tier 1 run every stage (touch: optional/runtime/sdlc.py, optional/runtime/finish.py, template/docs/project/charter.md, tests/smoke.py) | 1 | software-engineer |  | Done | 2026-11-26 |
| NUHT-046 | Pin GitHub Actions to commit SHAs and CI images to digests in ci.yml and the scaffolds | 1 | software-engineer |  | Done | 2026-11-26 |
| NUHT-044 | NUHT-038 follow-ups: other hosts' CI files are Tier 1, advisory is info without a remote, 5.x base falls back, this repo's CI runs ci-check (touch: optional/runtime/sdlc.py, install.py, .github/workflows/ci.yml) | 1 | software-engineer |  | Done | 2026-11-26 |
| NUHT-043 | Tier 1 approvals row (1 or 2), sdlc.py approve in a terminal, GitHub reviews only from Approvers (touch: optional/runtime/finish.py, optional/runtime/sdlc.py, optional/runtime/shards.py) | 1 | software-engineer |  | Done | 2026-11-26 |
| NUHT-041 | Block a release while an S1 defect is open | 1 | software-engineer | NUHT-040 | Done | 2026-11-26 |
| NUHT-027 | Release records and deploy ledger (environment, version, items); rename claim release to unclaim (touch: optional/runtime/) | 1 | devops-sre |  | Done | 2026-11-26 |
| NUHT-024 | Approvals read from GitHub PR reviews instead of charter names (touch: optional/runtime/finish.py) | 1 | security | NUHT-023 | Done | 2026-11-26 |
| NUHT-022 | ci-check: enforce trailers, ledger run on HEAD, review file and path-derived tier floor in PR CI (touch: optional/runtime/sdlc.py, install.py) | 1 | devops-sre |  | Done | 2026-11-26 |
| NUHT-016 | ADR 0003 and registry.py: nuhut-extension.json manifest, loader, version range (touch: optional/runtime/registry.py, install.py, optional/runtime/sdlc.py) | 1 | architect |  | Done | 2026-11-26 |
| NUHT-014 | Release pipeline: skip docs-only pushes, serialize runs, rebase before bot push, drop dead release.yml (touch: .github/workflows/version.yml, .github/workflows/release.yml, tools/semver.py) | 1 | devops-sre |  | Done | 2026-11-26 |
| NUHT-012 | finish accepts stale, stage-only or self-waived verify evidence (touch: optional/runtime/finish.py, optional/runtime/sdlc.py, tests/smoke.py) | 1 | qa |  | Done | 2026-11-26 |
| NUHT-058 | Fast verify labels stages the charter declares absent as Not run (touch: optional/runtime/sdlc.py, tests/smoke.py) | 2 | software-engineer |  | Done | 2026-11-25 |
| NUHT-057 | finish --commit: the item's records go in one commit with its trailers (touch: optional/runtime/sdlc.py, optional/claude-commands/sdlc-finish.md, tests/smoke.py) | 2 | software-engineer |  | Done | 2026-11-25 |
| NUHT-056 | The doctor cache timing test flakes under the parallel fast tier (touch: tests/smoke.py, tests/run.py) | 3 | qa |  | Done | 2026-11-25 |
| NUHT-054 | Rotate the worklog past its 1,000-line limit (touch: handbook/project/worklog.md, handbook/project/worklog-archive/) | 3 | technical-writer |  | Done | 2026-11-25 |
| NUHT-052 | A fresh install's doctor: blank Commands reported twice, empty records reported as never reviewed (touch: install.py, optional/runtime/sdlc.py, tests/smoke.py) | 2 | software-engineer |  | Done | 2026-11-25 |
| NUHT-051 | Roadmap and README status describe kit-v4; add an enforced-vs-recorded table (touch: docs/roadmap.md, README.md) | 3 | technical-writer |  | Done | 2026-11-25 |
| NUHT-050 | Two check-command detectors disagree (install.py detect vs sdlc.py detect_candidate_commands) (touch: optional/runtime/sdlc.py, install.py) | 2 | software-engineer |  | Done | 2026-11-25 |
| NUHT-048 | Detected check commands never reach the charter on a -y install (touch: install.py, tests/smoke.py) | 2 | software-engineer |  | Done | 2026-11-25 |
| NUHT-047 | status and parallel offer Ready items that already have code commits (touch: optional/runtime/claims.py, optional/runtime/status.py, tests/smoke.py) | 2 | software-engineer |  | Done | 2026-11-25 |
| NUHT-042 | Distribution review: per-host enforcement table and an advisory mode for local-only git (touch: docs/landscape.md) | 3 | software-engineer |  | Done | 2026-11-22 |
| NUHT-040 | Bugs agents notice: sdlc.py bug, severity on items, open S0-S2 in status and at session start, touch-path warnings, generated defects index (touch: optional/runtime/sdlc.py, optional/runtime/shards.py, optional/runtime/status.py, optional/runtime/hooks.py) | 2 | software-engineer |  | Done | 2026-11-22 |
| NUHT-038 | CI context beyond GitHub: GitLab, Bitbucket, Gitea and NUHUT_BASE/NUHUT_HEAD; more --scaffold-ci targets; doctor reports advisory-only repos (touch: optional/runtime/sdlc.py, optional/runtime/registry.py, install.py) | 2 | software-engineer |  | Done | 2026-11-22 |
| NUHT-035 | Move smoke tests to unittest with selection, a fast unit tier and a parallel pty tier (touch: tests/) | 2 | qa |  | Done | 2026-11-22 |
| NUHT-034 | Webhook notifications for blocked, approval-needed and review-blocking events | 2 | devops-sre | NUHT-018 | Done | 2026-11-22 |
| NUHT-033 | Standards discovery: extract codebase conventions via lens | 2 | architect |  | Done | 2026-11-22 |
| NUHT-032 | Worktree setup/run scripts for claim and dispatch | 2 | devops-sre |  | Done | 2026-11-22 |
| NUHT-031 | MCP server extension: backlog, verify, finish, doctor as tools (stdlib JSON-RPC) | 2 | software-engineer | NUHT-018 | Done | 2026-11-22 |
| NUHT-030 | Issue-tracker sync extension: GitHub Issues, then Linear and Jira | 2 | product-manager | NUHT-018 | Done | 2026-11-22 |
| NUHT-029 | DORA delivery metrics in metrics and the viewer (touch: optional/runtime/view.py, optional/runtime/view/) | 2 | devops-sre | NUHT-027 | Done | 2026-11-22 |
| NUHT-028 | Hotfix fast path with a doctor check for the retroactive review (touch: optional/runtime/sdlc.py, template/docs/process/05-change-control.md) | 2 | devops-sre |  | Done | 2026-11-22 |
| NUHT-026 | status / next: one-line next actions in the CLI (touch: optional/runtime/sdlc.py) | 3 | software-engineer |  | Done | 2026-11-22 |
| NUHT-025 | Merge driver for item shards; rendered backlog and worklog gitignored (touch: optional/runtime/shards.py, install.py) | 2 | software-engineer |  | Done | 2026-11-22 |
| NUHT-023 | People registry: owner and claims name humans (touch: optional/runtime/shards.py, optional/runtime/claims.py) | 2 | product-manager |  | Done | 2026-11-22 |
| NUHT-021 | Split sdlc.py command routing into a command table (touch: optional/runtime/sdlc.py) | 2 | software-engineer | NUHT-016 | Done | 2026-11-22 |
| NUHT-020 | New harness extensions: OpenCode, Kiro, ACP agents (no core changes) (touch: optional/extensions/) | 2 | software-engineer | NUHT-017 | Done | 2026-11-22 |
| NUHT-019 | Generate Claude, Gemini, Codex and Kiro plugin wrappers from the extension manifest (touch: .claude-plugin/, install.py) | 2 | devops-sre | NUHT-017, NUHT-008 | Done | 2026-11-22 |
| NUHT-018 | ext CLI: list, add, remove, update, search, validate; overlays; catalog (touch: optional/runtime/registry.py, optional/runtime/sdlc.py, docs/cli.md) | 2 | software-engineer | NUHT-016 | Done | 2026-11-22 |
| NUHT-017 | Move claude, codex, gemini, cursor support into built-in extensions (one agent table) (touch: optional/extensions/, install.py, optional/runtime/sdlc.py, optional/runtime/dispatch.py, optional/runtime/hooks.py) | 2 | software-engineer | NUHT-016 | Done | 2026-11-22 |
| NUHT-015 | install.sh version floor and wording; finish swallows exceptions silently (touch: install.sh, optional/runtime/finish.py, tests/smoke.py) | 2 | software-engineer |  | Done | 2026-11-22 |
| NUHT-013 | Test-lock and protected-path guards miss shell writes (sed -i, redirects, tee, python -c) (touch: optional/runtime/hooks.py, tests/smoke.py, template/docs/process/05-change-control.md) | 2 | security |  | Done | 2026-11-22 |
| NUHT-011 | Self-install kit_version drifts from VERSION after a release (touch: validate.py, .github/workflows/version.yml, .ai-sdlc/manifest.json, .ai-sdlc/profile.json, AGENTS.md, tests/smoke.py) | 2 | devops-sre |  | Done | 2026-11-22 |
| NUHT-010 | Guided installer draws 40 columns on Python 3.8-3.10 when the terminal reports size 0 (touch: install_ui.py, tests/smoke.py, CHANGELOG.md) | 2 | qa |  | Done | 2026-11-21 |
| NUHT-006 | plan-check --pre: refuse plans that name missing files before the build (touch: optional/runtime/sdlc.py, .ai-sdlc/bin/sdlc.py, tests/smoke.py, docs/cli.md, README.md, CHANGELOG.md) | 2 | architect |  | Done | 2026-11-21 |
| NUHT-005 | Review triage: paraphrase step and Contest/Escalate/Fix/Decline responses, escalations in Needs you (touch: template/docs/process/02-role-reviews.md, template/docs/templates/role-review.md, handbook/process/02-role-reviews.md, handbook/templates/role-review.md, optional/runtime/sdlc.py, .ai-sdlc/bin/sdlc.py, .claude/commands/sdlc-review.md, optional/commands/**, tests/smoke.py, CHANGELOG.md, docs/**) | 2 | qa |  | Done | 2026-11-21 |
| NUHT-004 | Release hygiene: CI Python 3.8 runner, installer names the unreleased version (touch: .github/workflows/ci.yml, install.py, tests/smoke.py, CHANGELOG.md, docs/install.md) | 2 | devops-sre |  | Done | 2026-11-21 |
| NUHT-003 | M3: Multi-worker headless dispatcher (dispatch.py), self-healing defect policy & effort-modes benchmark suite | 1 | architect | NUHT-002 | Done | 2026-11-21 |
| NUHT-002 | M2: Sharded zero-conflict store, git-ref leases, Tier 2 parallel scope globs, universal --json & cached doctor | 1 | architect | NUHT-001 | Done | 2026-11-21 |
| NUHT-001 | M1: Control-plane security hardening, unified Python hook engine, runtime bug fixes & contract reconciliation | 1 | security |  | Done | 2026-11-21 |

## Dropped

**Never delete a row — move it here.** The record that something was considered and
rejected stops it being proposed, discussed, and rejected again. The ID stays reserved.

| ID | Task | Tier | Owner role | Depends on | Status | Why dropped | When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NUHT-045 | Signed approvals: verify local approvals, waivers and defect acceptances against an allowed-signers file on the default branch | 1 | software-engineer |  | Dropped | ADR 0004: authentication comes from the git host, not from records in the agent's environment | 2026-11-25 |
| NUHT-039 | Server-side pre-receive hook running ci-check; approval readers for non-GitHub hosts as extensions | 1 | software-engineer |  | Dropped | ADR 0004: server-side enforcement is the git host's branch protection | 2026-11-25 |
