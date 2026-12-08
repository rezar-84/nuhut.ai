---
name: sdlc-doctor
description: Check the project's own SDLC documents for gaps, staleness, and drift before relying on them — blank charter commands, unticked roles with no reason, artifacts past their staleness window, backlog and worklog IDs that do not match, backlog rows sitting past the staleness window (a zombie In progress claim, a Blocked or Parked row nobody chased, a Ready row nobody picked up), an oversized worklog, or a profile that disagrees with the charter. Use at the start of a session in an unfamiliar project, before a release, for a health check of the project records, or when a document looks like it may not describe reality.
---

# Doctor — is this project's paperwork still true?

Run `/sdlc-doctor` for the full audit; use this skill before relying on project docs.

## 1. Run the script first

```sh
python3 .ai-sdlc/bin/sdlc.py doctor
```

It mechanically checks `AGENTS.md` pointers, blank charter commands/approvers/branch/staleness,
unticked roles with empty reasons, effort/acquisition modes, aged backlog rows, worklog size,
and `.ai-sdlc/profile.json` drift (charter always wins on conflict). Do not re-read every table
by hand to duplicate it.

## 2. Check the specific artifact you are about to trust

- Read its frontmatter `last-reviewed` and `status`. Treat `status: stale` as "verify before
  relying on it", never as "ignore".
- **A blank charter cell is *Unknown*, not "absent"** — never guess a check command.

## 3. Act on findings

- **Fix mechanically fixable drift** (`sdlc.py fix <sync-profile|wire-pointer|restore-bite|unlock-tests|all>`,
  `sdlc.py fix rotate-worklog --apply`, or `sdlc.py config --set-check`).
- **Never invent human answers** (blank approver, undecided role, missing check command): log
  in `{{DOCS_DIR}}/project/assumptions-and-risks.md` and name who can settle it.
- **Aged backlog rows:** finish, park on a named human, defer with a condition, or move to
  `Dropped` with a reason — never delete a row.
