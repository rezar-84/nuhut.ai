# Review — NUHT-084 (ship, architect)

- **Work item:** NUHT-084
- **Stage:** ship
- **Role:** architect
- **Reviewer:** claude-code (`claude-opus-5-5`)
- **Author:** claude-code (`claude-opus-5-5`)
- **Independence:** self-review (same session wrote the code; the charter requires no independent review)
- **Date:** 2026-12-19
- **Verdict:** Approve with comments

## Paraphrase

Adds `issues sync`, which carries an item's status, tier, owner and completion to its linked
GitHub issue and never writes an item. Pull requests from `dispatch --pr` and Done commits
from `finish --commit` name the issue so GitHub closes it at merge.

## Checked

- The diff of the extension, `sdlc.py` and `dispatch.py`, read in full after the build.
- Verify run `20261219T105909Z`: every stage that has a command passed.
- `bite`: the new unit tests pass with the change and fail without it.
- Security: gh runs with an argument list and no shell. Issue titles, bodies and comments are
  not read by sync. Labels outside the fixed `status:` and `tier:` set are never removed.
- On real GitHub: `issues push NUHT-083` opened issue 4, `issues sync` created and set its
  two labels, a second sync and a pull found nothing to do.
- An unmerged branch cannot close an issue through sync: the default branch decides.

## Not checked

- Closing and assigning on real GitHub. The unit tests cover both with a fake gh.
- The GitHub Actions workflow in `docs/extensions.md` has not been run.

## Findings

| # | Sev | Location | Finding | Consequence | Fix |
| --- | --- | --- | --- | --- | --- |
| 1 | S3 | `issues.py` `cmd_sync` | Labels of open items come from the checked-out branch, not the default branch | Sync from a feature branch shows that branch's status; the next sync on main corrects it | Optional; the documented workflow runs on main |
| 2 | S3 | `dispatch.py` `_create_pr` | A pull request for a Parked Tier 1 item also says `Closes #N` | If merged while the item is Parked, the issue closes and sync reports drift | Optional; approval precedes the merge |
| 3 | S3 | `dispatch.py`, `sdlc.py` | The shard stores a number without its repository | With `--repo` naming another repository, `Closes #N` points at the wrong issue | Documented: one issue repository per project |

## Per-role sign-off

| Role | Sign-off | Basis |
| --- | --- | --- |
| product-manager | Approve | Closes the status, completion and assignee gaps; comments are left out on purpose |
| architect | Approve | The repository stays the source of truth; no new stored field or dependency |
| security | Approve | No new untrusted text reaches the records; no token is read |
| qa | Approve with comments | Failure, dry-run, drift and unmerged cases are tested; real GitHub close and assign are not |
