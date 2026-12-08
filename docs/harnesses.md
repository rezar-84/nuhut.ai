# Agent tools and enforcement

What each layer of the kit needs from the agent tool, and what each tool gets.

## Which agent tools this works with

`AGENTS.md` is the contract, and most tools now read it directly. The rest each look in
their own file, so the installer points them at it — appending to a file that already
exists, never overwriting, and never copying the contract itself.

| Tool | Wiring |
| --- | --- |
| Codex, Jules, Zed, Factory, OpenCode, Kiro, ACP agents, Antigravity | Nothing to do — they read `AGENTS.md`. Name them in `--harness` anyway to get the shared skills below. |
| Claude Code | `CLAUDE.md`, plus slash commands, skills and optional hooks |
| Gemini CLI · Amp · Copilot · Cursor · Windsurf · Cline · Roo Code · Aider | `--harness gemini,amp,copilot,cursor,windsurf,cline,roo,aider` (or `all`) |

What each layer of the kit needs from the tool:

| Layer | Claude Code | Any tool that reads `AGENTS.md` |
| --- | --- | --- |
| Contract, process, roles, templates, card | yes | yes |
| Runtime (`doctor`, `verify`, `plan-check`, `view`, `metrics`) | yes | yes — it is a shell command |
| Skills | `.claude/skills/` | `.agents/skills/`, the cross-client location of the [Agent Skills](https://agentskills.io) standard; installed when `--harness` names any tool other than claude, or added locally with `sdlc.py fix shared-skills` |
| Loop commands (`sdlc-plan`, `-build`, `-verify`, `-review`, `-finish`, `-log`, `-doctor`) | `/` commands in `.claude/commands/` | skills of the same name in `.agents/skills/`, so they appear in a `/` menu that lists skills (Antigravity, Cursor, Codex, Gemini CLI, Copilot); `CARD.md` names what each runs on any tool |
| Tool-call hooks (`--hooks`) | yes | Gemini CLI: all six rules; Cursor: the three shell rules; both through `.claude/hooks/adapter.sh`. Other tools: none; the installer prints "guards do not run for this tool" for each one it wires, and the git hooks still check their commits |
| Git hooks (`--git-hooks`) | yes | yes — git runs them for every agent and every human |
| CI (`--scaffold-ci`) | yes | yes — the doctor runs strictly before the quality commands; on GitHub, `ci-check` judges each pull request |

```sh
./install.sh /path/to/project ACME -y --harness claude,cursor,copilot
```

To add cross-tool skills (`.agents/skills/`) to an existing Claude-only install on any machine without re-running the installer:

```sh
python3 .ai-sdlc/bin/sdlc.py fix shared-skills
```
Or from the kit checkout: `./install.sh /path/to/project --upgrade --harness all`.

Each tool is a harness record in a built-in extension (`optional/extensions/<id>/nuhut-extension.json`).
Its `hooks.dialect` (`claude`, `gemini`, `cursor` or `null`) picks which of the hook formats the kit
writes and answers in; the formats themselves live in the kit, so an extension can reuse one but
cannot add one. `hooks.settings` and `hooks.events` name the settings file and the event names, and
`lens.dirs` and `lens.mcp` the folders and MCP files `sdlc.py lens` reads. With `dialect: null`,
guards do not run for this tool.

### OpenCode, Kiro and ACP agents

These three are built-in extensions made of data only (`optional/extensions/opencode/`,
`kiro/` and `acp/`); supporting them needed no change to the installer or the runtime.

| Tool | `--harness` | Reads | `review --by` / `dispatch` | Hooks |
| --- | --- | --- | --- | --- |
| OpenCode | `--harness opencode` | `AGENTS.md`; `.opencode/` is listed by `sdlc.py lens` | `opencode run "<prompt>"` for both review and build | `dialect: null`: OpenCode: guards do not run for this tool |
| Kiro | `--harness kiro` | `AGENTS.md`; `.kiro/` and `.kiro/settings/mcp.json` are read by `sdlc.py lens` | review: `kiro-cli chat --no-interactive "<prompt>"`; build adds `--trust-all-tools` | `dialect: null`: Kiro: guards do not run for this tool |
| ACP agents | `--harness acp` | `AGENTS.md`, through the ACP client (Zed and others) | none: the Agent Client Protocol has no single headless command, so use `--by cmd:<command>` with a reviewer that reads the prompt on stdin | `dialect: null`: ACP agents: guards do not run for this tool |

For all three, the installer prints "guards do not run for this tool" when it wires them, and
the git hooks (`--git-hooks`) still check their commits. Kiro and OpenCode have hook or plugin
systems of their own, but neither matches one of the kit's three dialects, and an extension
cannot add a dialect.

The agent argv in these records reaches a subprocess, so it counts as an executable
contribution; it loads because the extensions ship with the kit as built-ins
(`"nuhut": "builtin"`). A project extension that changed it would need the charter row
**Extensions allowed** and `"overrides"`. Both records give `family: "varies"`, because each
CLI runs whatever model it is configured with. Pass `--model` to `review`, so the review can be
labelled independent.

**If nothing points at `AGENTS.md`, the kit is installed and inert** — and nothing about
the repository looks wrong. The installer warns when it wires nothing, and
`/sdlc-doctor` rates that the most severe finding it can report.

Skills are the same `SKILL.md` files on every tool. For a tool that does not load
skills, the routing lives in the last table of `docs/CARD.md`: *when X is true, read Y*.

## Reading cost, and small models

Measured in words, and enforced by `validate.py`. A list that grows past its budget
fails CI. `python3 validate.py --reading-lists` prints them:

| Change | Reads | 3.5.0 | 4.0 | Budget |
| --- | --- | --- | --- | --- |
| Every change | `AGENTS.md` | 3,221 | 1,177 | 1,200 |
| Tier 3 | `AGENTS.md`, the charter's Commands rows | 3,514 | 1,470 | 1,500 |
| Tier 2 | adds `CARD.md` and the backlog, then only what the change touches | 14,843 | 4,590 | 5,500 |
| Tier 1, four roles | adds the charter, three process documents, three templates, the roles | 21,779 | 19,126 | 22,000 |

The 3.5.0 figures use that version's own reading lists. Tier 2's figure is before any
role playbook, which the change's surfaces add.

`--profile compact` is the default for new installs: it installs the operating card,
roles, templates and project records while omitting the numbered `process/` essays the
card summarises. One source for every rule either way — it is a packaging choice, not a
second copy written in shorter words. Pass `--profile full` whenever a project wants the
full numbered `process/` handbook for Tier 1 escalation reference; existing full installs
stay full on `--upgrade`. The charter's **Agent environment** table records which profile
is installed and the minimum context window the reading list assumes.

`--docs-dir` is for a project whose `docs/` already means something else. The installed
contract, commands, and skills all follow the chosen name automatically.
