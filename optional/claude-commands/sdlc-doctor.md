---
description: Check this project's SDLC documents for gaps, staleness, and drift
argument-hint: "[optional: charter | roles | staleness | traceability | profile]"
---

Audit the installed kit in this repository and report what is wrong. Scoped to:

$ARGUMENTS

(If no argument is given, run the full audit.)

This command **reports**; it does not edit files. Findings become backlog items, and
human decisions (unticked roles, missing approvers, blank check commands) stay with the human.

## 1. Run the mechanical checks first

```sh
python3 .ai-sdlc/bin/sdlc.py doctor
```

**Report its findings verbatim; do not re-read every table to redo what the script already checked.**
It checks unresolved placeholders, `AGENTS.md` pointers, blank charter rows, role reasons,
staleness dates, backlog/worklog traceability, worklog size, and `.ai-sdlc/profile.json` drift.

- For safe mechanical setup drift (`profile.json` drift, missing pointer, interrupted `bite`,
  stale test locks), recommend `python3 .ai-sdlc/bin/sdlc.py fix <action>` (or `sdlc.py config`).
- If `sdlc.py` or `python3` is missing, check manually: unresolved `[{][{]` placeholders,
  a pointer to `AGENTS.md`, blank `Commands` / `Approvers` / `Default branch` / `Staleness`
  rows in `{{DOCS_DIR}}/project/charter.md`, stale `last-reviewed` dates, backlog/worklog
  mismatch, and oversized `worklog.md`.

## 2. Add the judgment checks the script cannot make

- **Severity** of each finding per `{{DOCS_DIR}}/CARD.md` (S0–S4).
- **Charter & artifacts**: whether deployment platforms match `{{DOCS_DIR}}/platforms/`,
  blank `Model & data` or `Budgets` cells when their role is ticked, and whether ticked roles'
  owned artifacts exist (`{{DOCS_DIR}}/README.md` → "Create when").
- **Stale / aged items**: whether any `status: stale` doc has a backlog item, and for aged
  `In progress` / `In review` / `Blocked` / `Parked` / `Ready` rows, recommend finish, park,
  defer, or drop (never delete a row).
- **Viewer**: mention `python3 .ai-sdlc/bin/sdlc.py view` (`--serve` or `--export-html <path>`).
  Do not start a server on the user's behalf.

## Output

One table: `area · finding · severity · who can fix it`, followed by the top 2–3 actions first.
State explicitly when a section is clean ("no findings").
