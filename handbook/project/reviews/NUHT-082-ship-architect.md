# Review — NUHT-082 (ship, architect)

- **Work item:** NUHT-082
- **Stage:** ship
- **Role:** architect
- **Reviewer:** claude-code (`fable`)
- **Author:** antigravity (`gemini-4-neon`)
- **Independence:** independent (claude vs gemini)
- **Date:** 2026-12-09
- **Verdict:** Approve

## Paraphrase

Fixes `config --token-saving off` without a prior snapshot so it preserves all four current charter governance rows (`effort_mode`, `independent_review`, `tier_rules`, and `agent_budget`) instead of downgrading them; fixes `finish.rotate_worklog()` on sharded repos to render fresh from shards before cutting, write atomically, delete archived worklog shards safely, and report removed shard counts; refreshes 4 outdated self-hosted kit files and all 12 stale manifest digests; and rotates 47 older worklog entries into `handbook/project/worklog-archive/2026-part2.md` (reducing `doctor` warnings from 15 to 2).

## Governance notes for approver (`rezar-84`)

- **ADR:** None needed (bug fixes and self-hosted kit sync; no new dependency, data model, protocol, or expensive-to-reverse architectural decision).
- **Retroactive Tier 1 promotion:** Initially framed as Tier 2 and promoted to Tier 1 when `ci-check` flagged `.ai-sdlc/**` parity sync; design review was retroactive and verified across two full independent ship-review rounds.
- **Template sync note:** `handbook/process/05-change-control.md:196` was synced to the v6.4.0 template wording (`Tier 1 approvals: 1`, matching this project's existing charter row).

## Checked

- Two independent read-only review rounds (`ba0047c` → `a43972c`) confirming resolution of round-1 S2 (governance-row downgrade on `token-saving off`) and round-1 S3s (unrendered shard edits, atomic writes, shard-removal reporting, and unit test coverage).
- Verified directly by reviewer at `a43972c`: `tests/unit` (68/68 OK), `render --check` (exit 0), `.ai-sdlc/manifest.json` (121/121 digests match, 0 mismatched), `.ai-sdlc/bin/` byte-identical to `optional/runtime/`, and all 47 rotated shards verified verbatim in `handbook/project/worklog-archive/2026-part2.md`.
- Full Tier 1 verify run `20261209T003452Z` at `a43972ca965b` (`checks.lint` 1.9s, `checks.unit` 6.7s, `checks.integration` 453.7s via `--jobs 4`, `checks.build` 0.1s — all exit 0).

## Not checked

- Reviewer did not re-run `lint`, `integration`, or `build`; relied on verify run `20261209T003452Z`.

## Per-role sign-off

| Role | Sign-off | Basis |
| --- | --- | --- |
| product-manager | Approve | All three plan problems resolved; `token-saving off` no longer mutates unrelated rows; rotation reports shard removal; plan updated to close S3-c. |
| architect | Approve | Render-then-cut makes shards the single source for rotation; atomic writes + write-before-delete ordering are sound; ADR not needed. |
| security | Approve | Closes silent governance downgrade of `independent_review` and `tier_rules`; shard deletion restricted to validated IDs inside `worklog/`. |
| qa | Approve | 68/68 unit tests pass; both new tests fail against round-1 code by construction; full Tier 1 verify including integration passed at `a43972ca965b`. |

## Findings

| # | Sev | Location | Finding | Consequence | Fix |
| --- | --- | --- | --- | --- | --- |
| 1 | S3 | `optional/runtime/finish.py:1324`, `sdlc.py:969` | `rotate_worklog` counts rendered lines while `check_worklog_size` counts on-disk `worklog.md` | Non-blocking; if `worklog.md` is stale, doctor and rotate may disagree on line count | Optional follow-up |
| 2 | S3 | `tests/unit/test_hardening.py` | Preview path (`apply=False`) and blank/undecided fallback arms on `token-saving off` have no dedicated unit assertion | Non-blocking; covered indirectly by smoke suite | Optional follow-up |
