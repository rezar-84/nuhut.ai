<p align="center">
  <img src="assets/nuhut-logo.svg" alt="Nuhut" width="560">
</p>

<p align="center">
  Sponsored by <a href="https://codazzel.com"><strong>Codazzel</strong></a>, a digital design and technology studio.
</p>

<p align="center">
  <a href="https://github.com/rezar-84/nuhut.ai/actions/workflows/ci.yml"><img src="https://github.com/rezar-84/nuhut.ai/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/rezar-84/nuhut.ai/releases"><img src="https://img.shields.io/github/v/release/rezar-84/nuhut.ai?sort=semver" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/rezar-84/nuhut.ai" alt="License"></a>
  <img src="https://img.shields.io/badge/python-3.8%2B-blue" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/dependencies-none%20(stdlib)-brightgreen" alt="No dependencies">
</p>

**Nuhut** (chickpea) makes an AI coding agent work like a disciplined product team
instead of a fast typist. It installs a short operating contract (`AGENTS.md`), process
documents read on demand, and a standard-library Python runtime. The runtime checks the
records, runs the project's checks, and draws the whole project as one live page.

- **Risk-tiered process.** A typo is a commit; an auth change gets a plan, reviews from a
  second model family, an ADR and your approval. The tier is decided by blast radius and
  reversibility, not topic.
- **Proof, not claims.** Only a recorded `sdlc.py verify` run makes a result *Verified*.
  Every commit names its work item and agent. A doctor audits the records.
- **One place to see it all.** A live viewer shows what needs you, the work, build errors,
  vulnerable packages, deploy and environment, and the skills and MCP servers shaping your
  agents.

Stack-agnostic, works with any agent tool that reads `AGENTS.md`, and never overwrites a
file.

## Contents

[Quick start](#quick-start) · [Try it in one minute](#try-it-in-one-minute) ·
[What you get](#what-you-get) · [Commands](#commands) · [Works with](#works-with) ·
[Install options](#install-options) · [Upgrading](#upgrading) ·
[How it compares](#how-it-compares) · [FAQ](#faq) · [Documentation](#documentation) ·
[Status](#status)

## Quick start

Needs **Python 3.8+** and **git**. Nothing else.

```sh
git clone https://github.com/rezar-84/nuhut.ai.git
./nuhut.ai/install.sh /path/to/your-project     # guided: shows what it detected, asks the rest
cd /path/to/your-project
python3 .ai-sdlc/bin/sdlc.py view --serve       # the live viewer, beside your agent
```

Then ask your agent for a change. In Claude Code: `/sdlc-plan Add a "Remember me"
checkbox to login`. Other tools use the same loop as skills, or simply follow `AGENTS.md`.
The full walkthrough is in [getting started](docs/getting-started.md).

## Try it in one minute

See every view populated before installing into real work:

```sh
python3 nuhut.ai/tools/demo_project.py acme-shop-demo
cd acme-shop-demo && python3 .ai-sdlc/bin/sdlc.py view --serve
```

"Acme Shop" is fictional. It has a backlog in every column, dated commits from two
agents, real verify runs (the latest with a failing typecheck), a vulnerable dependency, a
Dockerfile, living specs and two claimed items.

<p align="center"><img src="assets/screens/dashboard.jpg" alt="The Dashboard: what needs you, health and flow" width="100%"></p>

## What you get

### A process scaled to risk

<p align="center">
  <img src="assets/nuhut-loop.svg" alt="Frame, plan, design review, build, verify, ship review, log, close, with findings looping back as new work" width="100%">
</p>

| Tier | When | The agent |
| --- | --- | --- |
| 1 | it changes a contract others consume, stored data, auth, money-movement rules, a release pipeline, or is hard to reverse | plans, gets design and ship reviews (one from a different model family), writes an ADR, and stops for human approval |
| 2 | new or changed behaviour that tests cover and a revert undoes | writes a short plan, tests, a worklog entry, and commits as the charter says |
| 3 | a typo, a test, a patch bump | commits on the current branch; the commit message is the record |

Each tier has a reading list with a word budget that CI enforces. A Tier 3 change reads
about 1,500 words. The charter sets an **effort mode** (Lean, Normal, Beast), a **decision
style** (Ask, Guide, Autopilot) and a **method** (one item, or an epic of several). None of
them lowers a tier's requirements.

### Evidence and independent review

- `sdlc.py verify` runs the charter's checks and writes logs plus a committed evidence
  ledger (`--item ID1,ID2` verifies multiple items on one branch in a single run, enforcing
  the strictest tier). A *Verified* claim cites a file the script wrote, not an agent's memory.
- `sdlc.py bite` proves a test catches the defect: it fails without the change and passes
  with it.
- `sdlc.py review ACME-12 --role security --by codex` gets one role's review from another
  model family, and records who reviewed whom.
- `sdlc.py doctor` flags stale rows, unproven claims, Tier 1 items without an independent
  review, and leaked credentials.

### The viewer

<table>
<tr>
<td width="50%"><img src="assets/screens/inbox.jpg" alt="Inbox: a work item's lifecycle thread"><br><b>Inbox:</b> each item's story as a thread (plan, commits, verify runs, reviews), and its next command with the reason.</td>
<td width="50%"><img src="assets/screens/board-panel.jpg" alt="Board with the side panel"><br><b>Board:</b> lifecycle columns, ages, claims and verify results; any item opens beside the board.</td>
</tr>
<tr>
<td><img src="assets/screens/project-security.jpg" alt="Project lens: security"><br><b>Project:</b> stack and dependencies, build errors, vulnerable packages, secrets risks, deploy, CI and containers, env names, and the agentic stack.</td>
<td><img src="assets/screens/project-build.jpg" alt="Build errors from the logs"><br><b>Build &amp; errors:</b> <code>file:line</code> errors lifted from the failing verify log.</td>
</tr>
</table>

The Dashboard leads with **Needs you**: failing checks, security problems, and items
waiting on a person. It links to full pages for tests, runs and logs, and doctor
findings. A side panel holds the item you're looking at, notifications and issues. Every
view works from the keyboard. [The viewer, in full](docs/viewer.md).

### Several agents at once

```sh
python3 .ai-sdlc/bin/sdlc.py claim ACME-12   # atomic claim, its branch, its own worktree
python3 .ai-sdlc/bin/sdlc.py parallel        # which Ready items can run side by side
```

Joining a project someone else set up? [The joining checklist](docs/joining.md) ends
with `sdlc.py status`, which says what to do next on your branch.

Claims are shared by every worktree, so a second agent is refused. `parallel` groups
Ready items whose plans touch different files, and treats migrations, lockfiles and the
charter as single-writer. [Multi-agent work](docs/multi-agent.md).

<p align="center"><img src="assets/screens/parallel.jpg" alt="Parallel work: claims, groups and a conflict" width="100%"></p>

### Living specs (opt-in)

What the system does now, as requirements with WHEN/THEN scenarios in
`docs/project/specs/`. A work item that changes behaviour carries a spec change that is
merged when it closes. The headings match OpenSpec, so existing `openspec/` and Spec Kit
folders are read alongside without migrating. [Specs](docs/specs.md).

### Copy that does not read as generated (opt-in)

`--slop-filter on|strict` adds a writing standard built on Wikipedia's *Signs of AI
writing*: a scanner that lists stock phrasings by line, a skill that rewrites them without
adding or losing a claim, and `/sdlc-slop`. Strict covers all prose the agent writes and
fails the file in CI. [Slop filter](docs/slop-filter.md).

### Enforcement, when you want it

`--hooks` refuses unsafe tool calls in Claude Code, Gemini CLI and Cursor: a commit with no
work item, a credential in a file, an edit to a locked test, a gated deploy. `--git-hooks`
refuses the commit-time ones for every tool and every person. CI runs
`sdlc.py doctor --strict`.

## Commands

The runtime, `python3 .ai-sdlc/bin/sdlc.py <command>` (each has `-h` with examples):

| | |
| --- | --- |
| **Start here** | `status` what to do next: missing setup, your items and the step each owes, Parked on you, Ready to take |
| **Records and checks** | `doctor` audit the records · `verify` run the checks, keep the evidence · `bite` prove a test catches the change · `plan-check` diff vs plan (`--pre` before the build) · `ci-check` a pull request's trailers, ledger records, Tier 1 reviews and tier floor · `finish` close an item: evidence, review, worklog draft, status · `approvals` merge approvals from the item branch's GitHub PR reviews · `approve` an approver approves in their own terminal · `render` materialise `backlog.md` and `worklog.md` from shards · `merge-shard` the git merge driver for item shards (`fix merge-driver` turns it on) |
| **Viewer and reports** | `view` the project as one page (`--serve` live) · `lens` stack, build, security, deploy, env, agents · `audit` vulnerable packages · `metrics` process and DORA delivery measures |
| **Work items and agents** | `item` per-item shards · `hotfix` the hotfix fast path, retroactive review owed · `bug` report a defect with its severity; open S0–S2 defects show at session start and in `status` · `rerate` a blind severity re-rating by another agent, needed before an agent lowers S0–S2 · `next-id` atomic ID allocation · `claim` / `unclaim` / `claims` (`release` is the deprecated old name) · `parallel` · `dispatch` headless multi-worker queue execution with Model Economy routing · `route` preview resolved model, effort, escalation, and timeout for an item · `trailers` commit trailers · `sync` behind the remote? conflicts? · `review` independent review · `log` worklog lines from commits · `guard` the finish reminder the session hooks run · `mcp` the records as read-only MCP tools (`install.sh --mcp` registers it) |
| **Releases and deploys** | `deploy record` which version went to which environment, with its commits and items · `deploy list` what runs where |
| **Specs** | `spec list \| show \| validate \| apply` |
| **Writing** | `slop` find the phrasings that read as machine-written (`--strict` fails the file) |
| **Setup** | `config` see or change the charter's constraints · `fix` safe repairs · `hooks` the guard hooks, what each blocks, and turning one off (a person) · `ext` add, update, remove, search and package [extensions](docs/extensions.md) as Claude Code, Gemini, Codex or Kiro plugins · `notify` the webhook for items that wait on a person (`--test` sends one) |
| **Extension commands** | `issues pull` park GitHub issues that no item maps to · `issues push` open issues for the items you name · `issues sync` carry status, tier, owner and completion to linked issues (the `github-issues` built-in, through `gh`) |

In Claude Code: `/sdlc-plan`, `/sdlc-build`, `/sdlc-verify`, `/sdlc-review`, `/sdlc-finish`, `/sdlc-log`,
`/sdlc-doctor`, `/sdlc-issues`, `/sdlc-slop`. Every flag: [command reference](docs/cli.md).

## Works with

`AGENTS.md` is the contract, and most tools read it directly. The documents, the runtime,
the git hooks and CI work with all of them.

| Loop step | Claude Code | Codex, Cursor, Gemini CLI, Copilot, Antigravity | Others (Windsurf, Cline, Roo, Amp, Aider, Jules, Zed, …) |
| --- | --- | --- | --- |
| Plan, build, verify, review, log | `/sdlc-plan` … `/sdlc-log` | the `sdlc-plan` … `sdlc-log` skills | `AGENTS.md` |
| Audit the records | `/sdlc-doctor` | the `sdlc-doctor` skill | `sdlc.py doctor` |
| Take in GitHub issues | `/sdlc-issues` | ask for the `sdlc-issues` step | `sdlc.py issues pull` |

As a Claude Code plugin, for the `/sdlc-*` commands in every project:
`/plugin marketplace add rezar-84/nuhut.ai` then `/plugin install ai-sdlc@ai-sdlc`.
Details per tool: [agent tools](docs/harnesses.md).

## Install options

```sh
./install.sh                                    # guided, arrow keys; ? explains any question
./install.sh ~/code/shop SHOP --quick           # use what it detects, ask about 4 things
./install.sh ~/code/shop SHOP -y --preset team --harness claude,codex,cursor --hooks
./install.sh --help                             # one page; --help full, --list <what>, --explain <topic>
```

New installs default to the `compact` docs profile (operating card, roles, templates, and
records) and `Lean` effort mode to keep token overhead low; pass `--profile full` for the
full numbered `process/` handbook or `--preset team` for `Normal` effort. Existing full
installs stay full on `--upgrade`.

The guided setup first shows what it found (stack, check commands, AI tools) and what it
would set up. Nothing is written until you confirm the review screen, which can list
every file and prints the same install as a command you can rerun. `--plain` gives numbered
prompts for screen readers and logs. Everything is in [installing and upgrading](docs/install.md).

## Upgrading

```sh
./install.sh /path/to/project --upgrade
```

Upgrading replaces only the kit's own files that you have not changed. It keeps every
record and setting, adds new charter rows, and backs up what it changes. A 3.x project gets
**Tier rules: Strict**, which keeps the 3.x behaviour until you choose otherwise.
[CHANGELOG.md](CHANGELOG.md) has the migration notes. The kit itself is versioned
automatically from its commits, with semantic versioning.

### What's new in 6.0

- `finish` trusts only evidence bound to the item, and approvers read from the default
  branch. Solo projects can set **Tier 1 approvals** to `1`.
- Fast verify for Tier 2 and 3 (`Verify at finish: fast: lint, unit`), and
  `finish --commit` to commit the item's records in one step.
- Commit checks run as git hooks; `sdlc.py hooks list|on|off` explains and switches each.
- `sdlc.py status`, `bug`, `deploy`, `ext` and `ci-check` on any git host.

Before upgrading a 5.x project, read
[Upgrading to 6.0](CHANGELOG.md#upgrading-to-60): commits now count only with a
`Work-Item:` trailer, and the **Approvers** row must be filled.

## How it compares

Spec-driven tools (GitHub Spec Kit, OpenSpec, Kiro) answer *what should this feature do*.
Nuhut answers *how every change is made, reviewed, verified and recorded*: risk tiers, role
reviews, an evidence vocabulary, traceability, and a runtime that checks them. It also
carries opt-in living specs in OpenSpec's format, so you can use it alone or alongside
them. [What the kit is, and is not](docs/design.md).

## FAQ

**Will it overwrite my files?** No. Install never overwrites, and upgrade replaces only
unmodified kit files.

**Can I take it out again?** Yes. `./install.sh <project> --uninstall` removes the kit's
unedited files and hook entries, and keeps your records. `--repair` restores kit files
that were edited or deleted.

**Do I need Claude Code?** No. Any tool that reads `AGENTS.md` works; Claude Code adds
typed commands.

**Does it cost more tokens?** Some, scaled by tier. See [status](#status) for what has
been measured.

**Is the viewer safe to leave running?** It serves only on 127.0.0.1. It never reads
secret values (environment *names* only), and it keeps user-level items off exported
pages.

More: [troubleshooting and FAQ](docs/troubleshooting.md).

## Documentation

[Getting started](docs/getting-started.md) · [The viewer](docs/viewer.md) ·
[Multi-agent work](docs/multi-agent.md) · [Specs](docs/specs.md) · [Slop filter](docs/slop-filter.md) ·
[Command reference](docs/cli.md) · [The runtime](docs/runtime.md) ·
[Installing](docs/install.md) · [Agent tools](docs/harnesses.md) ·
[Skills](docs/skills.md) · [Design](docs/design.md) ·
[Troubleshooting](docs/troubleshooting.md). Index: [docs/](docs/README.md).

## Status

The 3.5.0 benchmark found that the kit changed agent behaviour in useful ways: tests
always ran, bugs got a failing test first, and work was traceable. It also cost about five
times the tokens and time of no kit, with no measured gain in correctness on a strong
model. Some of the benchmark's own checks were biased against the kit.

4.x fixed the benchmark ([v2 changes](benchmarks/kit-value/README.md#v2-changes)) and cut
what the kit makes an agent read and write. The comparison against the 3.5.0 kit (tag
`bench-baseline-v0`) has still not run, for 4.x, 5.x or 6.0. Until it does, no claim is
made that the kit is cheaper or better in practice.

The installer, runtime, viewer, hooks and benchmark code are tested (`validate.py`,
`tests/smoke.py`, CI).

### What the kit enforces, and what it only records

Everything the kit runs, runs where the agent runs. A check is only as strong as the place
it runs:

| Rule | Checked by | Can an agent in the same environment get around it? |
| --- | --- | --- |
| A commit names its work item (`Work-Item:` trailer) | the commit hook, then `ci-check` in CI | Locally yes; in CI only if the host requires the CI job |
| `finish` needs a full `verify` run on the item's newest code commit | `finish`, then `ci-check` in CI | Locally yes (the ledger is a file); in CI only if required |
| Locked tests, kit files and protected paths are not edited | the agent tool's hooks, when installed with `--hooks` | Yes, from a tool without hooks or a shell the hook cannot read |
| Tier 1 needs approvals | `finish` reads GitHub PR reviews from people in Approvers | Only GitHub branch protection with required reviews stops a merge |
| Local approvals, verify waivers, severity re-ratings | recorded with who and when | Yes. They are unsigned records of intent, not proof of identity |
| A review came from another model family | the review file's Independence field | Yes. It is what the review says about itself |

Enforcement that an agent cannot get around comes from outside its environment: branch
protection on the git host with required reviews, and the kit's CI job as a required
check. `doctor` reports when the CI job exists but nothing requires it.

## Contributing, security, licence

[CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) · [LICENSE](LICENSE).

The commands and paths still carry the kit's working name, `ai-sdlc`: `/sdlc-*`,
`.ai-sdlc/`, and the plugin ID. Renaming them would break `--upgrade` for existing
installs, so they change only in a release that migrates them.
