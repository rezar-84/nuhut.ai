---
name: sdlc-test-first
description: Write the test before the code it checks, and prove the test can fail. Use when building new behaviour, fixing a defect, or refactoring code that has no tests yet, and whenever about to write tests after the implementation, edit a failing test to make it pass, or call a change covered because a suite is green.
---

# Test first

A test written after code describes what it does; a test written before describes what it
should do. Rules: `{{DOCS_DIR}}/CARD.md` ("Checks", "Evidence"), `{{DOCS_DIR}}/roles/qa.md`.

## The cycle

Take one acceptance criterion at a time:

1. **Red.** Write one failing test. Run the charter's test command and confirm it fails
   because the behaviour is missing (not an import error, typo, or missing fixture).
2. **Green.** Write the least code to pass. Run the whole suite, not just the new test.
3. **Refactor.** Tidy with the suite green; change no behaviour; commit separately.
4. Prove the item's tests bite:

```sh
python3 .ai-sdlc/bin/sdlc.py bite <the charter's test command>
```

(`bite` reverts product files to base, runs the tests, restores them, and passes only when
tests fail without the change and pass with it.)

## Which tests to write

- **Planned cases:** one test per behaviour, named for the behaviour, through the caller's
  interface (never private state).
- **Failure paths:** bad input, missing records, timeouts, full disk; at Tier 1 also denied
  (wrong user/tenant) and malformed cases.
- **Boundaries:** empty, one, many, and each side of every limit.
- **Defects:** commit the reproducing test first on its own; never edit it while fixing.
- **Untested legacy code:** pin current behaviour with passing tests and commit before
  changing code; note changed pinned behaviours in the worklog.

## Never do this

- Never write tests to match observed output, assert only mock calls, accept unread
  snapshots, edit a failing test to make it pass, or skip/weaken/delete a failing test
  (if a test is wrong, stop and ask a human).
- Never chase coverage numbers with assertion-less tests or claim passing from memory
  (run `sdlc.py verify` and cite the run).
- When a behaviour genuinely cannot be automated (third-party sandbox, device, visual
  judgment), record *Not run* with the reason, name who can run it, and put manual steps in
  `{{DOCS_DIR}}/templates/test-plan.md`.

## Output

For each behaviour: test name, command, failing output before (one line), passing run after,
`bite` result, and what remains untested and why.
