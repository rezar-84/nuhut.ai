---
name: sdlc-marketing-setup
description: Set up marketing measurement for a public website and prove it works — tag manager container, conversion events, campaign naming and UTM links, ad accounts, budgets and stop limits. Use when planning measurement for a new site, auditing whether conversions and phone taps reach analytics, or deciding whether a site is ready for ads or a paid campaign.
---

# Marketing setup

The record is `{{DOCS_DIR}}/project/marketing-setup.md`, copied from
`{{DOCS_DIR}}/templates/marketing-setup.md`. What to measure stays in
`{{DOCS_DIR}}/project/measurement-plan.md`; the playbook is
`{{DOCS_DIR}}/roles/cro-analyst.md`. Consent belongs to `sdlc-privacy-review`, claims to
`sdlc-content-seo`. Read `reference.md` beside this file only for a named vendor.

## Plan (a new site)

1. Copy the template. Fill what the repository and the owner can answer; mark the rest
   Unknown and say who can answer it.
2. Settle the choices that are hard to undo first: who owns each account, and the ad
   account's currency and time zone.
3. Turn missing tags, events and tests into backlog items.

## Audit (an existing site)

1. Fill the template from what is live. Do not rename existing events: that breaks history.
2. Treat a zero as a tracking question first. Run the arrival test before anyone calls it
   weak demand.
3. Report each gap with its location and what it costs.

## Launch check (before go-live, and before ads start)

Run the script beside this file from the project root:

```sh
python3 <this skill's directory>/launch_check.py {{DOCS_DIR}}/project/marketing-setup.md
```

It exits 1 and lists what is missing: an unticked item; an arrival test that is absent,
over 7 days old, intercepted, under 10 events or short in any system; budgets over the cap;
a stop limit the campaign cannot reach. It reads the record and cannot tell whether the
record is true.

## Rules

- Only a person can do the arrival test, on a real device. Never fill in its counts, or tick
  an item, from code or a browser automation run. Ask for the numbers.
- Never create, fund, enable or change an ad account or campaign without the owner's
  explicit yes for that action.
- Regulated sectors (health, legal, finance) need their named approver before remarketing,
  customer lists or claims. This skill is not legal advice.

## Output

The record's path, the launch check's real output, and what stays Unknown with who can
answer it.
