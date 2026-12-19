# Plan — NUHT-085: marketing and measurement setup for new public websites

**Tier:** 2 (templates, a skill and an installer default; a revert undoes it). Tier 1 if the
launch check moves into the runtime.
**Owner:** cro-analyst
**Effort:** Lean
**Status:** proposed; no build before the owner approves the scope

## Problem

The kit says what to measure. It does not say how to set measurement up, prove that events
arrive, or decide that a site is ready for paid traffic.

## Approach

1. **Template `marketing-setup.md`.** Vendor-neutral decisions: account ownership, tags per
   environment, campaign naming, landing pages, the arrival-test record and the
   ready-for-ads checklist. Consent and claims rules are linked, not repeated.
2. **Skill `sdlc-marketing-setup`** with `plan`, `audit` and `launch-check`. Vendor details
   go in a reference file beside it, read only when needed.
3. **`launch-check` is a script, not prose**, so it can fail. Standard library only. It
   reads the filled template and exits 1 on an unticked item, a missing or failed arrival
   test, or one older than 7 days. It proves the record is complete, not that it is true.
4. **Small additions.** Measurement plan: arrival test and standard click fields. CRO role:
   a zero is a tracking question first. Release runbook: repeat the arrival test after a
   release that touches tags, consent, links or the proxy.
5. **Installer.** A new fact, "marketed or measured", shown in the existing facts step and
   on by default when a project has both public content and a conversion goal. Marketing
   sites get it without a new prompt; other project types do not change.

## Differences from the request

- **No charter change.** The Tier 1 reading list is at 21,999 of 22,000 words, and the
  charter already has an analytics row. Account owners go in the template.
- **Two analytics systems is the default for sites that run ads**, not a rule for every
  site. A site may have a privacy reason to run one.
- **Cookieless does not mean exempt from consent.** The project's privacy decision governs.
- **Recovery contacts are recorded as a role**, because a repository may be public.
- **The early-click queue and per-site streams stay out** until proven on a live site.
- **Platform claims need a dated official source** before they enter the reference file,
  starting with whether an ad account's time zone can ever be changed.

## Files that change

- `template/docs/templates/marketing-setup.md` (new)
- `template/docs/templates/measurement-plan.md`
- `template/docs/templates/release-runbook.md`
- `template/docs/roles/cro-analyst.md`
- `template/docs/README.md`
- `optional/skills/sdlc-marketing-setup/` (new)
- `optional/skills/README.md`
- `install.py`
- `docs/skills.md`
- `tests/smoke.py`
- `tests/unit/test_marketing_setup.py` (new)
- `CHANGELOG.md`
- the matching files under `handbook/`

## Open decisions for the owner

1. Approve this scope.
2. On by default for public sites with a conversion goal (recommended), or always ask.

## Adoption by existing sites

Opt in per project, with its owner's yes: upgrade the kit, turn the fact on, run `audit`,
then fill the template from what is already live. Existing event names stay.

## Verification

- The script fails on a sample without an arrival test, on a stale one and on an unticked
  item, and passes on a complete one; `sdlc.py bite` proves the tests catch it.
- Installer tests: a marketing site gets the template and skill; an API project does not.
- Skill routing prompts, `validate.py` (word budgets) and a full `sdlc.py verify`.

## Rollback

Revert the NUHT-085 commits. Files already installed in a project stay until removed there.
