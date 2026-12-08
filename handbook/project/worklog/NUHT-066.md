## NUHT-066 — Release job validates the release commit, not the uncommitted bump

- **Date:** 2026-11-27 (recorded retroactively 2026-12-07)
- **Tier:** 1
- **Effort:** Normal
- **Owner:** software-engineer
- **What changed:** Moved `python3 validate.py` in `.github/workflows/version.yml` to run after the `chore(release)` commit and before tagging/pushing (commit `c26d76c`, merged in `add6def`).
- **Evidence:** Not run locally (retroactive record; exercised by GitHub Actions release runs `v6.0.0` through `v6.2.0`).
