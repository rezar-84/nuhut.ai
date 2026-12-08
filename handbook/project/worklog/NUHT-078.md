## NUHT-078 — Milestone 0 + M1 harness prep: close worktree_scripts RCE, sync .ai-sdlc/bin, render --check in CI, remove shadowed test, fix Codex/Gemini benchmark harness

- **Date:** 2026-12-07
- **Tier:** 1
- **Effort:** Normal
- **Owner:** security
- **What changed:**
  - Refused `worktree_scripts` mutations in `POST /api/config` (`optional/runtime/view.py`) with HTTP 403 and changed `claims.worktree_scripts()` (`optional/runtime/claims.py`) to read `Worktree scripts` from the default branch via `trusted_text`.
  - Fixed `LocalServer.server_bind()` in `optional/runtime/view.py` to skip slow `socket.getfqdn()` lookups on loopback startup.
  - Synced all 22 `install.RUNTIME_FILES` into `.ai-sdlc/bin/` and updated `.ai-sdlc/manifest.json` sha256 hashes; added `self_install_runtime_parity` and `no_duplicate_defs` AST checks to `validate.py`.
  - Deleted the shadowed duplicate `test_command_table` in `tests/smoke.py`.
  - Re-rendered `handbook/project/backlog.md`, `handbook/project/worklog.md`, and `handbook/project/defects/README.md`, added retroactive `handbook/project/worklog/NUHT-066.md`, and wired `sdlc.py render --check` into `.github/workflows/ci.yml`.
  - Updated `benchmarks/kit-value/` (`measure.py`, `run.py`, `README.md`) to capture Codex/Gemini cost fields, isolate `CODEX_HOME`/`GEMINI_CLI_HOME`/`XDG_CONFIG_HOME`, fix stale fixture counts, and record the pilot cut-or-keep rule.
- **Evidence:** `python3 validate.py` (pass), `python3 tools/build_view.py --check` (pass), `python3 .ai-sdlc/bin/sdlc.py --selftest` (pass), `python3 .ai-sdlc/bin/sdlc.py doctor --strict` (0 fails), `python3 .ai-sdlc/bin/sdlc.py render --check` (pass), `python3 -m unittest discover -s tests/unit -v` (49/49 pass), targeted smoke suites `test_view`, `test_view_remote`, `test_worktree_scripts`, `test_command_table`, `test_kit_value_benchmark`, `test_kit_value_checks` (all pass). Full `tests/smoke.py` Not run locally (runs in CI).
- **Status:** Parked on branch `fix/NUHT-078-self-integrity-security` awaiting `rezar-84` Tier 1 merge approval.
