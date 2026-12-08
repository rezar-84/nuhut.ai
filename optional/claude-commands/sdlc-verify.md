---
description: Run the project's full check sequence and report real results
argument-hint: "[optional: a stage, path, or work item ID to scope the run]"
---

Run VERIFY per `{{DOCS_DIR}}/CARD.md` ("Checks" and "Evidence"), scoped to:

$ARGUMENTS

(With no argument, run the full sequence against the current working tree.)

## 1. Run the verification runtime (do not invent commands)

```sh
python3 .ai-sdlc/bin/sdlc.py verify --item <ID>       # full (or fast for Tier 2/3); comma-separate IDs on multi-item branches
python3 .ai-sdlc/bin/sdlc.py verify --stage unit,lint
```

`sdlc.py verify` reads `{{DOCS_DIR}}/project/charter.md` → Commands verbatim, reports any
profile drift, executes each stage in order, and writes logs + `summary.md` under
`.ai-sdlc/evidence/<timestamp>/`. **Quote `summary.md` directly.** Run commands by hand
only if `sdlc.py` or `python3` is missing (charter wins on any conflict with `profile.json`).

## 2. Report strictly in the seven evidence words

Use only **Verified** (pass/fail with real counts/output), **Measured** (number with method,
version, N, spread, date, and baseline), **Not run** (with reason), and **Absent** (no charter
command). Never write "mostly passing" or loosen/skip a check inside `/sdlc-verify`.

- **Infra plans** showing destroy, replacement, or permission widening go to a named human.
- **Data-quality failures** stop the pipeline; never publish and warn.

## 3. Behavioural checks & teardown

- For user-facing or permissioned changes, exercise real states (empty, error, unauthorised,
  oversized input, denial cases); for probabilistic outputs, check refusal/empty-retrieval paths.
- **Tear down ephemeral environments** (Docker containers, test servers, mock daemons) before
  finishing and confirm none remain running.

## Output

Quote the stage → result table, then state plainly what is verified, what is not, and what
could not be checked from here.
