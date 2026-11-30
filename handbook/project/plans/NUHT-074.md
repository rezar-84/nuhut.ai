---
status: draft
owner: architect
last-reviewed: 2026-11-30
---

# Plan — NUHT-074 Lease TTL and renewal on refs/nuhut/claims/<ID>

**Tier:** 1 **Effort:** Normal **Depends on:** none

## Problem

Remote claims pushed to `refs/nuhut/claims/<ID>` (`sdlc.py claim --sync-refs`) currently have no expiration time. If a remote worker machine crashes, loses power, or disconnects mid-build, its claim stays locked indefinitely until a human manually runs `unclaim --force`.

## Outcome

Remote and local claims carry an optional `ttl_seconds` and `expires_at` timestamp, holders can renew active leases atomically with `--force-with-lease`, `dispatch` renews its workers' leases on a heartbeat, and another machine can atomically reclaim an expired lease.

## Approach

1. **`optional/runtime/claims.py`**:
   - Add `ttl_seconds` (int) and `expires_at` (ISO-8601 UTC string) to local claim records and `refs/nuhut/claims/<ID>` JSON blobs when `--ttl` is given (default: `None` / no expiry for backwards compatibility; `dispatch` sets a default TTL such as `1800`s).
   - Add `is_expired(record, now=None)`: returns `True` only when `expires_at` is present, valid ISO-8601, and `now > expires_at`.
   - In `claim(..., ttl=None)`: if a remote or local claim exists and `is_expired(existing)` is `True`, allow taking over the lease using `git push --force-with-lease=refs/nuhut/claims/<ID>:<existing_sha>` (atomic CAS against the expired commit SHA so two racing reclaimers cannot both win).
   - Add `renew(project, item, agent, ttl, sync_refs=False)`: verifies the caller holds the claim (matching `agent` or `force`), computes a new `expires_at`, and pushes a child commit to `refs/nuhut/claims/<ID>` with `--force-with-lease=<ref>:<expected_sha>`.
2. **`optional/runtime/sdlc.py` & `docs/cli.md` / `README.md`**:
   - Add `--ttl <seconds>` to `claim` and `--renew` (or `claim renew` / `claim <ID> --renew --ttl <seconds>`) in `sdlc.py`, and document both in `docs/cli.md` and `README.md`.
3. **`optional/runtime/dispatch.py`**:
   - Pass a bounded `ttl` when claiming items and run a background heartbeat thread that calls `claims.renew(...)` every `ttl / 3` seconds while the worker subprocess is running, stopping cleanly on completion.

## Spec changes

none — charter `Specs` row is `off`.

## Files that change

- `optional/runtime/claims.py`
- `optional/runtime/dispatch.py`
- `optional/runtime/sdlc.py`
- `docs/cli.md`
- `README.md`
- `tests/unit/test_claim_leases.py` (new)

## Order of work

1. Add `ttl_seconds`, `expires_at`, `is_expired()`, `renew()`, and expired-lease CAS takeover in `optional/runtime/claims.py`. (Riskiest step: CAS race handling under `--force-with-lease`.)
2. Wire `--ttl` and `--renew` flags in `optional/runtime/sdlc.py` and document in `docs/cli.md` and `README.md`.
3. Add heartbeat renewal thread in `optional/runtime/dispatch.py`.
4. Add unit + bare-remote CAS race tests in `tests/unit/test_claim_leases.py`.

## Alternatives rejected

| Option | Why not |
| --- | --- |
| Delete expired refs before `claim` | Two separate git operations create a TOCTOU race where two reclaimers both delete and push; `--force-with-lease` against `expected_sha` is single-step atomic. |
| External lease daemon / Redis | Violates the zero-dependency, git-only architecture of the kit. |

## Affected surfaces

- **Code:** `optional/runtime/claims.py`, `optional/runtime/dispatch.py`, `optional/runtime/sdlc.py`
- **Data:** Optional `ttl_seconds` and `expires_at` fields in `.git/nuhut/claims/<ID>.json` and `refs/nuhut/claims/<ID>`
- **Contracts:** `refs/nuhut/claims/<ID>` JSON payload and `sdlc.py claim` CLI flags
- **Docs to update:** `docs/cli.md`, `README.md`, `docs/multi-agent.md`

## Failure modes

- Clock skew between machines: `ttl_seconds` defaults to generous intervals (e.g., 1800s in `dispatch`); `is_expired` fails closed (treats unparseable `expires_at` as non-expired).
- Two machines race to reclaim an expired lease: `--force-with-lease=<ref>:<old_sha>` lets exactly one succeed and rejects the second.
- Network drop during `dispatch` heartbeat: renewal failure logs a warning and retries on the next tick without killing the local worker.

## Test strategy

- **Acceptance criteria mapping:** Active lease blocks second claim; expired lease allows atomic CAS takeover by another agent; `renew` extends `expires_at` only for the holder.
- **Unit:** `is_expired()`, `renew()`, expired takeover against a bare `origin` repo in `tests/unit/test_claim_leases.py`.
- **Integration:** `python3 tests/smoke.py` (existing distributed git-ref CAS suite + new TTL cases).
- **Negative cases:** Non-holder `renew` refused; malformed/negative `--ttl` refused; racing second reclaimer rejected by CAS; unparseable `expires_at` treated as active.
- **Proof:** `python3 .ai-sdlc/bin/sdlc.py verify --item NUHT-074`

## Rollback

Revert the commits for `NUHT-074`. Existing claims without `ttl_seconds` / `expires_at` remain valid with no migration required.

## Out of scope

- Multi-machine capability filtering (tracked in `NUHT-075`).
- Push-based remote runner extension docs (tracked in `NUHT-076`).

## Assumptions

- Worker machines have roughly synchronized UTC clocks (within a few seconds).

## Review

| Role | Verdict | Notes |
| --- | --- | --- |
| architect | Pending | Needs design review + human approval before build |
