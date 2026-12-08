---
description: Check this project's SDLC documents for gaps, staleness, and drift
argument-hint: "[optional: charter | roles | staleness | traceability | profile]"
---

Audit the installed kit in this repository and report what is wrong. Scoped to:

$ARGUMENTS

(If no argument is given, run every section below.)

This command **reports**; it does not edit files. Findings become backlog items, and
human decisions (unticked roles, missing approvers, blank check commands) stay with the human.

## 1. Mechanical checks first

```sh
python3 .ai-sdlc/bin/sdlc.py doctor
```

**Report its findings verbatim; do not re-read every table to redo what the script checked.**
For safe mechanical setup drift (`profile.json` drift, missing pointer, interrupted `bite`,
stale test locks), recommend `python3 .ai-sdlc/bin/sdlc.py fix <action>` (or `sdlc.py config`).
If `sdlc.py` or `python3` is missing, audit the sections below manually.

- **Missing `AGENTS.md` pointer** (no instruction file pointing at `AGENTS.md`, excluding
  native readers Codex/Jules/Zed/Factory/opencode): **highest-severity finding** — the
  process is not running even though the files exist.

## 2. Charter & roles (`charter`, `roles`)

- Report unresolved `[{][{]` placeholders and blank `Commands`, `Approvers`, `Default branch`,
  or `Staleness` rows (a blank cell is **Unknown**, distinct from explicit `absent`).
- Flag deployment platforms disagreeing with `{{DOCS_DIR}}/platforms/`, blank `Model & data`
  or `Budgets` cells when their role is ticked, unticked roles with no reason, and ticked
  roles missing their owned artifacts (`{{DOCS_DIR}}/README.md` → "Create when").
- An undecided mode row (still listing all options) is a **question, not an error**
  (documented defaults apply: `Lean` / `Standard`). A legacy `Operating mode: Beast mode`
  row is ambiguous and must be migrated explicitly.

## 3. Staleness & traceability (`staleness`, `traceability`)

- Flag `{{DOCS_DIR}}/project/` docs past the staleness window (ADRs exempt) and `status: stale`
  docs with no backlog item.
- Check backlog/worklog ID parity, `Parked` rows without blocker/owner, unbounded `worklog.md`
  size, and aged `In progress` / `In review` / `Blocked` / `Parked` / `Ready` rows — recommend
  finish, park, defer, or drop (never delete a row).

## 4. Profile & viewer (`profile`)

- Compare `.ai-sdlc/profile.json` against the charter (**charter wins**); flag older
  `kit_version` than `.ai-sdlc/manifest.json` as an incomplete upgrade.
- Mention `python3 .ai-sdlc/bin/sdlc.py view` (`--serve` or `--export-html <path>`). Do not
  start a server on the user's behalf.

## Output

One table: `area · finding · severity (S0–S4 per CARD.md) · who can fix it`, then the top
2–3 actions first. State explicitly when a section is clean ("no findings").
