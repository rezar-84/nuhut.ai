---
name: sdlc-verify
description: "Run the project's full check sequence and report real results. Use when the user invokes /sdlc-verify or asks to run the checks, and before claiming that anything passes, works or is done."
---

<!-- Generated from the kit's optional/claude-commands/sdlc-verify.md by install.py. Kit-managed: change the kit, not this file. -->

Run VERIFY per `handbook/CARD.md` ("Checks" and "Evidence"), scoped to:

the request given with this skill: the text after its name, or the request in the conversation that called for it (expected: `[optional: a stage, path, or work item ID to scope the run]`).

(With no argument, run the full sequence against the current working tree.)

## 1. Run the verification runtime (do not invent commands)

```sh
python3 .ai-sdlc/bin/sdlc.py verify --item <ID>       # full (or fast for Tier 2/3); comma-separate IDs on multi-item branches
python3 .ai-sdlc/bin/sdlc.py verify --stage unit,lint
```

`sdlc.py verify` reads `handbook/project/charter.md` → Commands verbatim, reports any
profile drift, executes each stage in order, and writes logs + `summary.md` under
`.ai-sdlc/evidence/<timestamp>/`. **Quote `summary.md` directly.** Run commands by hand
only if `sdlc.py` or `python3` is missing (charter wins on any conflict with `profile.json`).

## 2. Report strictly in the evidence vocabulary

Use the stage-reporting words from `handbook/CARD.md` ("Evidence"), with no synonyms:

- **Verified**: pass or fail with real counts/output (never write "mostly passing").
- **Measured**: number with method, subject/version, N, spread, date, and baseline. A number
  with no baseline is a reading, not a gate — report the missing baseline as a finding.
- **Not run**: the stage exists but did not run; state why.
- **Absent**: no charter command for this stage — an absent stage is a QA finding with a
  reason, not a neutral fact.

**Do not fix anything to make a check pass** in this command, and never disable, skip, or
loosen a check.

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
