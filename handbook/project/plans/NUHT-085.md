# Plan — NUHT-085: marketing and measurement setup for new public websites

**Tier:** 2 (templates, a skill and an installer default; a revert undoes it). Tier 1 if the
launch check moves into the runtime.
**Owner:** cro-analyst
**Effort:** Lean
**Status:** scope approved by rezar-84 in chat on 2026-12-20, on by default as recommended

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
   test, or one older than 7 days. The record states how the test was done, and only a real
   tap on a real device, found in each system, counts; an intercepted request is refused.
   It records events sent and events found per system: at least 10 sent, all found in each.
   Ten catches a system that loses half its events; a loss of a few percent can still pass,
   which is what the weekly check is for.
   Budgets must fit the cap and a stop limit must be reachable before the campaign ends. It
   proves the record is complete, not that it is true.
4. **Small additions.** Measurement plan: arrival test and standard click fields. CRO role:
   a zero is a tracking question first. Release runbook: repeat the arrival test after a
   release that touches tags, consent, links or the proxy.
   Self-hosted analytics (reference file, from project experience): give each service its own
   unique internal name on a shared network; the proxy checks the server's answer and logs
   anything not stored; each week, look at the share of visits with events but no page view.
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
- **Platform claims carry a dated official source** in the reference file (table below).
  Everything else is labelled as project experience.
- **First-party analytics may be run by the agency** if the template names the owner and how
  the client gets the data on exit. The brief says the client owns every account, but its
  own example has the agency owning this one.

## Platform sources

Google help pages, opened and checked on 2026-12-20. All support the claim; the spending
limits are stated only "for most campaigns", and the reference file says so.

| Claim | Page under support.google.com |
| --- | --- |
| An ad account's currency cannot be changed after setup | `/google-ads/answer/9842104` |
| Nor its time zone; a manager account can be reset once by Google, only to the east | `/google-ads/answer/17006726` |
| Missing the advertiser verification deadline pauses the account | `/adspolicy/answer/15588490` |
| "Presence or interest" is the default location setting; "Presence" is narrower | `/google-ads/answer/1722038` |
| Up to 2x the daily budget in a day and 30.4x in a month, with exceptions | `/google-ads/answer/10486637` |
| An "Incomplete" Performance Max asset group lacks the minimum assets to serve | `/google-ads/answer/14143250` |
| Performance Max minimum assets and sizes | `/google-ads/answer/14528220` |

The last two add a vendor check: no Performance Max asset group is "Incomplete" at launch.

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
- `docs/design.md`
- `tests/smoke.py`
- `tests/skill-routing.json`
- `tests/unit/test_marketing_setup.py` (new)
- `CHANGELOG.md`

`handbook/` is not edited: its hashes are in `.ai-sdlc/manifest.json`, which only a person
changes, and this repository is not a marketed site. The next kit upgrade brings it in.

## Found while building

- Every template installs in every project, so only the skill and the suggestion to write the
  record follow the new fact.
- A non-interactive install (`-y`) declares no facts, so it does not add the skill.
- The launch check also refuses more events found than sent (a double count), a deleted
  checklist item, and amounts such as `1.500` that people read differently.

## Adoption by existing sites

Opt in per project, with its owner's yes: upgrade the kit, turn the fact on, run `audit`,
then fill the template from what is already live. Existing event names stay.

## Verification

- The script passes on a complete sample with invented values and dates set relative to the
  day of the run. It fails when the arrival test is absent, 8 days old or intercepted, when
  one system misses the tap, when fewer than 10 events were sent or a system has fewer than
  were sent, when budgets exceed the cap, when a stop limit cannot be
  reached in time, and on one unticked item. `sdlc.py bite` proves the tests catch it.
- Installer tests: a marketing site gets the skill; an API project does not.
- Skill routing prompts, `validate.py` (word budgets) and a full `sdlc.py verify`.

## Rollback

Revert the NUHT-085 commits. Files already installed in a project stay until removed there.
