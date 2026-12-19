# Plan — NUHT-084: carry item state back to linked GitHub issues

**Tier:** 1 (the runtime copy in `.ai-sdlc/` changes with it, which is always Tier 1; first framed as Tier 2)
**Owner:** software-engineer
**Effort:** Lean

## Problem

`issues pull` and `issues push` link items and issues once. After that nothing moves: a
finished item leaves its issue open, and an issue closed on GitHub goes unnoticed.

## Approach

1. `sdlc.py issues sync [ID ...] [--dry-run] [--json] [--repo]`. The repository stays the
   source of truth: sync writes to GitHub and never to an item.
   - Sets one `status:<status>` and one `tier:<n>` label, creating missing labels and
     removing only labels from that fixed set.
   - Assigns the owner when `people.json` maps it to a GitHub login; never unassigns.
   - Closes the issue (`completed` for Done, `not planned` for Dropped) only when the item
     is also closed on the default branch, so an unmerged branch cannot close an issue.
   - Reports, and leaves alone, an issue closed while its item is open and an issue a
     person reopened after its item closed.
2. `dispatch --pr` adds `Closes #N` to the PR body; `finish --commit` adds a `Closes: #N`
   trailer when the item is Done. GitHub acts on either only at merge to the default branch.
3. Document a workflow that runs sync on pushes to the default branch and opens a pull
   request with newly parked issues daily. Not enabled in this repository.

Comments stay out: anyone can write one on a public repository, and agents read the records.

4. A person mirrors the changed runtime and extension files into this repository's own
   `.ai-sdlc/` (`validate.py` requires the runtime to match, and the guard hook keeps agents
   out). The installed extension was behind its source, so this also brings in the rule that
   only a mapped author's issue can link an item by title.

No ADR: no new dependency, stored field or protocol; the source-of-truth rule is unchanged.

## Files that change

- `optional/extensions/github-issues/issues.py`
- `optional/extensions/github-issues/nuhut-extension.json`
- `optional/runtime/sdlc.py`
- `optional/runtime/dispatch.py`
- `.ai-sdlc/bin/sdlc.py`
- `.ai-sdlc/bin/dispatch.py`
- `.ai-sdlc/extensions/github-issues/issues.py`
- `.ai-sdlc/extensions/github-issues/nuhut-extension.json`
- `.ai-sdlc/manifest.json`
- `tests/unit/test_issues_sync.py` (new)
- `docs/extensions.md`
- `docs/cli.md`
- `README.md`
- `CHANGELOG.md`

## Rollback

Revert the NUHT-084 commits. Labels already set on issues are harmless and can be deleted.

## Verification

`sdlc.py bite` on the new unit tests, then the full `sdlc.py verify --item NUHT-084`.
