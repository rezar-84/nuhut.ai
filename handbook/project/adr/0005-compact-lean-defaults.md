---
status: approved
owner: rezar-84
last-reviewed: 2026-12-08
---

# ADR 0005: Default new installs to compact docs profile and Lean effort mode

- **Status:** Approved on 2026-12-08 by `rezar-84` in an agent session; the agent recorded this line.
- **Date:** 2026-12-08
- **Deciders:** rezar-84
- **Work item:** NUHT-080

## Context

Fresh Nuhut installs previously defaulted to `--profile full` (~97k-token `process/`
handbook, Tier 1 reading list at 21,999 / 22,000 words) and `Normal` effort mode, while
all installed commands and skills totaled 16,798 words with no word-budget guard. On
real projects, this front-loaded large reference essays into agent contexts even for
routine Tier 2/3 changes, inflating token cost and wall-clock latency without changing
any risk-tier safety rule.

## Decision

1. Default new installs (`install.py`, wizard menus, and `template/docs/project/charter.md`)
   to the `compact` documentation profile (`CARD.md`, roles, templates, and records without
   numbered `process/` essays) and `Lean` effort mode.
2. Keep `--profile full` and `--preset team` (`Normal` effort) as explicit opt-ins, and
   preserve `full` + `normal` on `--upgrade` for every existing installation via
   `installed_profile()` and `refresh_profile()`.
3. Unify undecided effort fallback across the runtime (`sdlc.default_effort_mode()`, used
   by `kit_status`, `finish`, `routing`, `dispatch`, and `config --token-saving`) to
   `decided charter row -> profile.json effort_mode -> Lean`.
4. Enforce skill/command prompt budgets in `validate.py` (`SKILL_MAX_WORDS = 800`,
   `SKILLS_TOTAL_BUDGET = 15000`).

## Consequences

- **Positive:** Lower token burn on new installs out of the box without lowering any
  risk-tier floor (Tier 1 still requires plans, independent ship reviews, ADRs, full
  verification, and human approval).
- **Trade-off:** A default compact install omits numbered `process/` escalation essays;
  `CARD.md` notes this as *Absent* and points users to `--profile full` when needed.
- **Reversibility:** Fully reversible in one commit (`install.py` defaults + charter
  fallback); individual projects can switch at any time with `--profile full` or
  `--effort-mode normal`.
