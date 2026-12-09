---
name: sdlc-finish
description: "Finish a built work item — evidence, review, worklog entry and status in one step. Use when the user invokes /sdlc-finish or asks to finish, close or wrap up a work item that is built, and when the finish guard names an item this session left open."
---

<!-- Generated from the kit's optional/claude-commands/sdlc-finish.md by install.py. Kit-managed: change the kit, not this file. -->

Finish the work item, per `handbook/process/00-operating-model.md` (SHIP REVIEW → LOG →
CLOSE), with the runtime doing the mechanical part:

the request given with this skill: the text after its name, or the request in the conversation that called for it (expected: `<work item ID>`).

1. **Get in step first.** Run `python3 .ai-sdlc/bin/sdlc.py sync --fetch`. If the branch
   is behind the default branch, bring those commits in the way the charter's **Updating a
   branch** row says, resolve any conflict as `handbook/process/05-change-control.md`,
   "Conflicts", describes, and run `sdlc.py verify --item <ID>` again.

2. **Run it:**

   ```sh
   python3 .ai-sdlc/bin/sdlc.py finish <ID>
   ```

   It reads the item's tier and checks only what that tier owes. It needs a full
   `sdlc.py verify --item <ID>` run (no `--stage`) on the item's newest code commit (not
   at Tier 3), a ship review at Tier 1, and an independent review where the charter's
   policy asks for one. A commit is the item's only when it carries a `Work-Item: <ID>`
   trailer (`sdlc.py trailers <ID>`). It runs
   `plan-check` when there is a plan. Then it drafts the worklog entry from git and the
   evidence ledger and sets the backlog row to Done. At Tier 1 it sets **Parked** for
   the human merge approval instead; it never approves on anyone's behalf.

3. **Each `OWED` line says what is missing and the command that supplies it.** Do that,
   then run `finish` again. Do not edit records to make a line go away.

4. **When the checks genuinely cannot run here** (no database, no device), a person in
   the charter's **Approvers** row (read from the default branch) may waive them, never
   at Tier 1. The approver runs it; with no terminal attached, `finish` refuses unless
   `NUHUT_USER` (else `git config user.name`) is that approver:

   ```sh
   python3 .ai-sdlc/bin/sdlc.py finish <ID> --waive verify --by <name> --reason "..."
   ```

   The waiver is recorded as *Not run* with the name and reason. It never counts as
   Verified, and `sdlc.py metrics` counts waivers. Do not waive on your own initiative,
   and never set `NUHUT_USER` to someone else: ask the approver to run it.

5. **Fill the drafted entry.** For Tier 1 and 2, `finish` writes every section it can
   from git and the ledger and marks the rest `TODO(finish)`: Why, Not done,
   Discovered, Decisions, Assumptions, and for Tier 2 the plan and review verdicts.
   Replace each one with the real content. Write "nothing deferred" or "none" when that
   is the truth; never delete a section. `finish` refuses while a `TODO(finish)` is
   left. Run the last `finish` with `--commit`: it commits the item's shard, worklog
   entry and ledger rows in one commit with the item's trailers, and leaves anything
   else you staged out of it.

6. **Then do the closing work no script can.** Reconcile
   `handbook/project/assumptions-and-risks.md`. Update or mark stale the docs the change
   falsified. Add backlog rows for follow-ups. Merge the item's spec change
   (`sdlc.py spec apply <ID> --write`) when there is one. Write an ADR for a durable
   decision.

7. **Report** the final `finish` output: what is done, what is verified, what was
   waived and by whom, and what is open.
