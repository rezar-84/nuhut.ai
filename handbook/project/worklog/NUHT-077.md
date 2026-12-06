## NUHT-077 — Model economy mode: task-aware model routing, retry escalation, budget enforcement, and speed/effort presets

- **Date:** 2026-12-06
- **Tier:** 2
- **Effort:** Normal
- **Owner:** architect
- **What changed:** Added `optional/runtime/routing.py` (registered in `install.py`) implementing opt-in Model Economy Mode (`off` / `economy` / `balanced` / `quality`), speed presets (`fast` / `balanced` / `thorough`), custom model slots, automatic retry escalation, and thread-safe `BudgetTracker` guardrails; integrated into `optional/runtime/dispatch.py`, `optional/runtime/sdlc.py` (`config`, `dispatch`, and new `route` subcommand), the viewer (`optional/runtime/view/` + rebuilt `view.html`), docs (`docs/cli.md`, `README.md`, `template/docs/process/10-multi-agent.md`), and unit tests (`tests/unit/test_model_economy.py`).
- **Evidence:** `.ai-sdlc/evidence/20261206T072459Z/` (`checks.lint` Verified: pass; `checks.build` Verified: pass; `tests/unit` 46/46 + `sdlc.py --selftest` Verified: pass; `checks.unit` fast smoke had 1 pre-existing host-timing failure on `warm doctor run with 120 shards`; `checks.integration` Not run — CI runs full `tests/smoke.py`).
- **Decisions / Follow-ups:** Owner (`rezar-84`) authorised merge and push to `main` for release via `.github/workflows/version.yml`.
