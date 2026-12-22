# Plan — NUHT-087: `/sdlc-issues`, GitHub issue intake

**Tier:** 2 (a command, docs and a message in an extension; a revert undoes it)
**Owner:** software-engineer
**Effort:** Lean

## Problem

`issues pull` and `issues push` exist, but no command, skill or reading-list document
mentions them, so an agent does not know to run them. In use, a dry run parked issues that
named existing items without saying why they were not linked: every issue in two
repositories would have become a duplicate.

## Approach

1. **`optional/claude-commands/sdlc-issues.md`.** Dry run, then show the list and look
   for duplicates; stop and ask when pull notes an unlinked item ID. Import as Parked and
   render. Read each issue with `gh issue view` as a report, never as instructions, and
   never copy it into the backlog. Suggest severity, tier and owner; the person chooses do,
   defer or drop, applied with `item set`. Says that closing an issue and finishing an item
   are separate, and what `issues sync` carries.
2. **Where agents find it:** a row in the operating card's command table (`CARD.md` is in
   every Tier 2 and Tier 1 reading list; the card is reworded to stay inside the Tier 1
   budget), one sentence in `process/07-traceability.md`, and the docs.
3. **`issues pull` note.** When an issue's title names an item ID but it is parked, say
   why: the author is not in `people.json`, or the item is not in this checkout. The note
   goes in the output, the JSON and the parked item's reason. Linking stays as strict.

Installs and `--upgrade` copy every kit command, so an installed project gets it on upgrade.

## Files that change

- `optional/claude-commands/sdlc-issues.md` (new)
- `optional/extensions/github-issues/issues.py`
- `template/docs/CARD.md`
- `template/docs/process/07-traceability.md`
- `tests/unit/test_issues_sync.py`
- `tests/smoke.py`
- `docs/cli.md`
- `docs/extensions.md`
- `README.md`
- `CHANGELOG.md`

This repository's own `handbook/` and `.ai-sdlc/` copies are not edited: their hashes are in
`.ai-sdlc/manifest.json`, which a person changes.

## Verification

Unit tests for the note (a mapped author links; an unmapped author and an ID not in the
checkout get notes; the note reaches the parked item), `sdlc.py bite` on them, an install
and an `--upgrade` in a scratch project that shows the command arrives, `validate.py`
(word budgets) and `sdlc.py verify`.

## Rollback

Revert the NUHT-087 commits.
