---
name: sdlc-intake
description: Frame an incoming request as a tracked work item before writing any code — read the charter, assign the next {{PREFIX}}-### ID, classify the risk tier, and produce the reading list for that tier. Use whenever a new request, bug report, or idea arrives and no work item exists for it yet, including the ones that look like a two-minute fix.
---

# Intake — turn a request into a tracked work item

Frame every request before writing code so it is traceable, properly tiered, and checked
against the charter.

## 1. Read first

- `{{DOCS_DIR}}/project/charter.md` (identity, stack, commands, active roles, risk defaults;
  if critical cells are blank, run `sdlc-charter-audit` and report Unknown rather than guessing).
- `{{DOCS_DIR}}/project/assumptions-and-risks.md` (known blockers).
- `{{DOCS_DIR}}/project/backlog.md` (highest ID in use, including `Dropped` rows).

## 2. Restate

Restate the request in one sentence. If an upstream spec exists (Spec Kit, Kiro, or spec
file), cite it and adopt its problem statement and scope. If two readings lead to different
work, stop and ask now.

Above Tier 3, write five short lines (for the plan or response, not a new file):
- **Problem:** what is wrong or missing, and for whom (quote trigger evidence for alerts/scans).
- **Outcome:** what will be observably true afterwards.
- **Affected:** users, systems, and contracts touched.
- **Constraints:** what must not change.
- **Open questions:** what nobody has answered yet.

## 3. Assign ID & classify tier and effort

- Assign the next `{{PREFIX}}-###` (highest used anywhere in `{{DOCS_DIR}}/project/` + 1;
  never reuse IDs) and add a terse row to `{{DOCS_DIR}}/project/backlog.md`.
- Classify **risk tier** per `AGENTS.md` ("Risk tiers") + charter **Risk defaults** (tier
  by blast radius and reversibility, never line count; when in doubt, tier up).
- Resolve **effort mode** independently: explicit request → work-item override → charter
  **Default effort mode** → `Lean`. Risk is the floor (Lean never drops required checks or
  approvals; Beast never widens product scope).

## 4. Check readiness & produce reading list

- Check Definition of Ready items knowable at FRAME (an upstream Given/When/Then spec
  satisfies acceptance criteria). Record blockers rather than guessing past them; park any
  Tier 1 item missing accountable human, approvers, or data/jurisdiction facts.
- Name the exact files to read before designing: applicable role playbooks (`{{DOCS_DIR}}/roles/`),
  artifacts falsified, and code paths touched (Tier 3 may be one line).

## Output

Report restatement, ID, tier + rationale, effort mode, reviewing roles, reading list, and
blockers. Hand off to `/sdlc-plan` — do not start implementing from inside this skill.
