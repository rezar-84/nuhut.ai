#!/usr/bin/env python3
"""Validate the distributable kit using only the Python standard library."""

import io
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ALLOWED_PLACEHOLDERS = {"DOCS_DIR", "KIT_VERSION", "PLACEHOLDER", "PREFIX", "PROJECT_NAME"}
PLACEHOLDER = re.compile(r"\{\{([A-Z][A-Z0-9_]*)\}\}")
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
PRIVATE_LEAK_RE = re.compile(
    r"(?i)(/home/[A-Za-z0-9_.-]+|/Users/[A-Za-z0-9_.-]+|rubuntu|tasario|corpifind|lawkin|daadsolutions|\bTASA-[0-9]+)"
)


def markdown_files():
    yield ROOT / "README.md"
    for base in (ROOT / "template", ROOT / "optional", ROOT / "docs"):
        for path in sorted(base.rglob("*.md")):
            yield path


def frontmatter_fields(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---":
        return set()
    try:
        end = lines.index("---", 1)
    except ValueError:
        return set()
    return {line.split(":", 1)[0].strip() for line in lines[1:end] if ":" in line}


def cross_references(errors):
    """The kit names the same things in several places — a role in the wizard, in the
    charter's roster, in the roles README, and as a playbook file; a template in the
    docs map and on disk; a check stage in the gates document and in the charter. Each
    pairing is a place an addition can be made once and forgotten once, and nothing
    else in this repository would notice."""
    sys.path.insert(0, str(ROOT))
    import install                                     # noqa: E402  (path set above)

    roles_dir = ROOT / "template" / "docs" / "roles"
    on_disk = {p.stem for p in roles_dir.glob("*.md") if p.stem != "README"}

    # Ask the real function rather than reading its source: a project with every fact
    # true selects every role the installer can ever select.
    w = install.Wizard.__new__(install.Wizard)
    w.a = dict((fid, True) for fid in install.FACT_IDS)
    w.a["multilingual"] = True
    w.det = install.Detected()
    wizard = set(w.active_roles())

    charter = (ROOT / "template" / "docs" / "project" / "charter.md").read_text(encoding="utf-8")
    charter_roles = set(re.findall(r"^\| ([a-z][a-z-]+) \| [\u2611\u2610] \|", charter, re.M))
    readme_roles = set(re.findall(r"^\| \[([a-z-]+)\]\(",
                                  (roles_dir / "README.md").read_text(encoding="utf-8"), re.M))

    for name in sorted(wizard - on_disk):
        errors.append("install.py activates role %r with no playbook in roles/" % name)
    for name in sorted(on_disk - wizard):
        errors.append("roles/%s.md exists but install.py never activates it" % name)
    for name in sorted(wizard - charter_roles):
        errors.append("role %r is activated but has no row in the charter roster" % name)
    for name in sorted(on_disk - readme_roles):
        errors.append("roles/%s.md is missing from the roles README roster" % name)

    role_reviews = (ROOT / "template" / "docs" / "process" / "02-role-reviews.md").read_text(encoding="utf-8")
    surface_section = charter_section(role_reviews, "Who reviews what")
    surface_roles = set()
    for cell in re.findall(r"^\| [^|]+ \| ([a-z, -]+) \|$", surface_section, re.M):
        for token in cell.split(","):
            token = token.strip()
            if token and token != "Roles that must engage":
                surface_roles.add(token)
    for name in sorted((on_disk - {"software-engineer"}) - surface_roles):
        errors.append("roles/%s.md has no surface row in 02-role-reviews.md" % name)

    # Templates: on disk, and named in the docs map's "Create when" table.
    tpl_dir = ROOT / "template" / "docs" / "templates"
    tpl_disk = {p.name for p in tpl_dir.glob("*.md")}
    docs_map = (ROOT / "template" / "docs" / "README.md").read_text(encoding="utf-8")
    tpl_listed = set(re.findall(r"^\| `([a-z-]+\.md)` \|", docs_map, re.M))
    for name in sorted(tpl_disk - tpl_listed):
        errors.append("templates/%s is not listed in the docs map's Create when table" % name)
    for name in sorted(tpl_listed - tpl_disk):
        errors.append("the docs map lists templates/%s, which does not exist" % name)

    # Skills: every rule names a directory, every directory has a rule.
    skill_dirs = {p.name for p in (ROOT / "optional" / "skills").iterdir() if p.is_dir()}
    ruled = {name for name, _, _, _ in install.SKILL_RULES}
    for name in sorted(skill_dirs - ruled):
        errors.append("optional/skills/%s has no rule in SKILL_RULES" % name)
    for name in sorted(ruled - skill_dirs):
        errors.append("SKILL_RULES names %r, which has no skill directory" % name)

    # Check stages: every key in the gates table has a charter row, a wizard field, and a runtime stage.
    sys.path.insert(0, str(ROOT / "optional" / "runtime"))
    import sdlc as runtime_sdlc                        # noqa: E402
    gates = (ROOT / "template" / "docs" / "process" / "04-quality-gates.md").read_text(encoding="utf-8")
    staged = set(re.findall(r"`checks\.([a-z0-9]+)`", gates))
    charter_keys = set(re.findall(r"^\| `checks\.([a-z0-9]+)` \|", charter, re.M))
    wizard_keys = {key for _, _, key in install.CMD_FIELDS} - {"install", "run"}
    runtime_stages = set(runtime_sdlc.STAGES)
    for key in sorted(staged - charter_keys):
        errors.append("04-quality-gates names checks.%s with no charter Commands row" % key)
    for key in sorted(staged - wizard_keys):
        errors.append("04-quality-gates names checks.%s that the installer never asks for" % key)
    for key in sorted(wizard_keys - charter_keys):
        errors.append("the installer asks for checks.%s with no charter Commands row" % key)
    for key in sorted(staged ^ runtime_stages):
        errors.append("04-quality-gates and sdlc.py STAGES disagree on checks.%s" % key)

    # Harnesses: every alias names a pointer the table actually knows how to write,
    # and the runtime doctor checks every pointer file the installer can wire.
    known = {rel for rel, _ in install.HARNESS_POINTERS}
    runtime_pointers = set(runtime_sdlc.V5_POINTER_FILES)
    for rel in sorted(known ^ runtime_pointers):
        errors.append("the harness records and sdlc.py V5_POINTER_FILES (the fallback) disagree "
                      "on %r" % rel)
    # V5_AGENTS is the fallback for an install with no registry (made before 6.0), so it
    # covers the v5 tools only. Those records must agree with it; a tool added since 6.0
    # (OpenCode, Kiro, ACP) lives only in its built-in extension.
    reg_agents = install.REGISTRY.agents()
    v5_agents = dict((aid, rec) for aid, rec in reg_agents.items()
                     if aid in runtime_sdlc.V5_AGENTS)
    for kind in ("review", "build"):
        if install.REGISTRY_MOD.agent_table_of(v5_agents, kind) != runtime_sdlc.v5_agent_table(kind):
            errors.append("the agents records and sdlc.py V5_AGENTS (the fallback) disagree on "
                          "the %s argv" % kind)
    if install.REGISTRY_MOD.identity_env_of(v5_agents) != runtime_sdlc.v5_identity_env():
        errors.append("the agents records and sdlc.py V5_AGENTS disagree on the identity variables")
    for aid in sorted(set(runtime_sdlc.V5_AGENTS) - set(reg_agents)):
        errors.append("agent %r is in sdlc.py V5_AGENTS but in no agents record" % aid)
    for aid in sorted(set(reg_agents) - set(runtime_sdlc.V5_AGENTS)):
        owner = reg_agents[aid].get("extension")
        if owner in ("core", "claude", "codex", "gemini", "cursor"):
            errors.append("agent %r is in built-in extension %s but not in sdlc.py V5_AGENTS"
                          % (aid, owner))
    for alias, targets in sorted(install.HARNESS_ALIASES.items()):
        for rel in targets:
            if rel not in known:
                errors.append("--harness %s names %r, absent from HARNESS_POINTERS"
                              % (alias, rel))
    for rel, _ in install.HARNESS_POINTERS:
        if not any(rel in t for t in install.HARNESS_ALIASES.values()):
            errors.append("HARNESS_POINTERS lists %r that no --harness value selects" % rel)

    # Modes: installer enums and every portable source of truth must agree.
    mode_sources = {
        "AGENTS.md": (ROOT / "template" / "AGENTS.md").read_text(encoding="utf-8"),
        "CARD.md": (ROOT / "template" / "docs" / "CARD.md").read_text(encoding="utf-8"),
        "operating model": (ROOT / "template" / "docs" / "process" /
                            "00-operating-model.md").read_text(encoding="utf-8"),
        "charter": charter,
    }
    for label, text in mode_sources.items():
        for mode in install.EFFORT_KEYS.values():
            if mode not in text:
                errors.append("%s does not name effort mode %s" % (label, mode))
    if set(install.EFFORT_KEYS.values()) != {"Lean", "Normal", "Beast"}:
        errors.append("install.py effort modes must be Lean, Normal, and Beast")
    if set(install.ACQUISITION_KEYS.values()) != {"Standard", "Advanced"}:
        errors.append("install.py acquisition profiles must be Standard and Advanced")

    # Deployment platforms: every id has a checklist, every checklist an id, and the
    # index lists each one. A platform the wizard offers with no file installs nothing.
    plat_dir = ROOT / "optional" / "platforms"
    plat_disk = {p.stem for p in plat_dir.glob("*.md") if p.stem != "README"}
    plat_ids = set(install.DEPLOY_IDS)
    plat_index = set(re.findall(r"^\| `([a-z0-9-]+)\.md` \|",
                                (plat_dir / "README.md").read_text(encoding="utf-8"), re.M))
    for name in sorted(plat_ids - plat_disk):
        errors.append("DEPLOY_PLATFORMS names %r with no optional/platforms/%s.md" % (name, name))
    for name in sorted(plat_disk - plat_ids):
        errors.append("optional/platforms/%s.md has no DEPLOY_PLATFORMS entry" % name)
    for name in sorted(plat_disk ^ plat_index):
        errors.append("optional/platforms/README.md and the checklists disagree on %r" % name)
    if "**Deployment platforms**" not in charter:
        errors.append("the charter has no Deployment platforms row for the installer to fill")

    # Facts: every fact has a label, and every type maps to known facts.
    for fid in install.FACT_IDS:
        if fid not in install.FACT_LABELS:
            errors.append("fact %r has no label in FACT_LABELS" % fid)
    for index, facts in install.TYPE_FACTS.items():
        if not 1 <= index <= len(install.PROJECT_TYPES):
            errors.append("TYPE_FACTS has an entry %r with no project type" % index)
        for fid in facts:
            if fid not in install.FACT_IDS:
                errors.append("project type %d claims unknown fact %r" % (index, fid))
    for index in range(1, len(install.PROJECT_TYPES) + 1):
        if index not in install.TYPE_FACTS:
            errors.append("project type %d has no TYPE_FACTS entry" % index)


def card_fidelity(errors):
    """CARD.md compresses standards, so it can silently gain a rule none of them
    has, or keep one after the standard changed. A summary that drifts is worse than no
    summary: it is read instead of the thing it misrepresents."""
    card_path = ROOT / "template" / "docs" / "CARD.md"
    if not card_path.is_file():
        errors.append("template/docs/CARD.md is missing")
        return
    card = card_path.read_text(encoding="utf-8")
    docs = ROOT / "template" / "docs"

    sources = ("process/00-operating-model.md", "process/02-role-reviews.md", "process/04-quality-gates.md",
               "process/06-evidence-and-claims.md", "process/07-traceability.md")
    for rel in sources:
        if rel not in card:
            errors.append("CARD.md summarises %s without linking to it" % rel)
    corpus = "\n".join((docs / rel).read_text(encoding="utf-8") for rel in sources)

    # Read the rules the card actually asserts, rather than checking a list of the ones
    # it is expected to have: an allowlist cannot catch an invented rung, which is the
    # failure this guard exists for.
    asserted = set(re.findall(r"\*\*(S[0-9]+)\*\*", card))
    asserted |= set(re.findall(r"^\| \*\*([A-Z][A-Za-z ]+)\*\* \|", card, re.M))
    for term in sorted(asserted):
        if term not in corpus:
            errors.append("CARD.md asserts %r, which appears in none of the four "
                          "standards it summarises" % term)
    for term in ("Verified", "Reported", "Assumed", "Unknown", "Not run", "Absent",
                 "Measured", "Pass with conditions", "Block", "S0", "S1", "S2", "S3", "S4"):
        if term not in card:
            errors.append("CARD.md no longer states %r" % term)
    for term in ("Ready", "Blocked", "In progress", "In review", "Parked", "Done",
                 "Deferred", "Dropped"):
        if term not in corpus:
            errors.append("CARD.md lists backlog status %r, absent from "
                          "07-traceability.md" % term)

    # The backlog row is positional, so the card's copy must match column for column.
    row = re.search(r"\| ID \| Task \| Tier \| Owner role \| Depends on \| Status \|", card)
    if not row:
        errors.append("CARD.md no longer states the backlog row in its specified order")
    elif not re.search(re.escape(row.group(0)),
                       (docs / "process/07-traceability.md").read_text(encoding="utf-8")):
        errors.append("CARD.md's backlog row disagrees with 07-traceability.md")

    # Everything the routing table sends a reader to has to exist.
    for rel in sorted(set(re.findall(r"`((?:process|roles|templates)/[a-z0-9-]+\.md)`", card))):
        if not (docs / rel).is_file():
            errors.append("CARD.md routes to %s, which does not exist" % rel)

    always = ("CARD.md", "project/charter.md", "project/backlog.md")
    agents = (ROOT / "template" / "AGENTS.md").read_text(encoding="utf-8")
    for rel in always:
        if rel not in agents:
            errors.append("AGENTS.md's reading list no longer names %s" % rel)
    for rel in sources:
        if rel not in agents:
            errors.append("AGENTS.md no longer names %s as escalation" % rel)


NUMBER_WORDS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                "fifteen sixteen seventeen eighteen nineteen twenty").split()


def number_word(n):
    if n <= 20:
        return NUMBER_WORDS[n]
    tens = {2: "twenty", 3: "thirty"}[n // 10]
    return tens + ("-" + NUMBER_WORDS[n % 10] if n % 10 else "")


def docs_stay_true(errors):
    """The user-facing docs describe what ships: every runtime command is documented, every
    viewer tab is described, every skill is listed and counted, and every image exists."""
    sdlc_src = (ROOT / "optional" / "runtime" / "sdlc.py").read_text(encoding="utf-8")
    commands = re.findall(r'sub\.add_parser\("([a-z-]+)"', sdlc_src)
    cli = (ROOT / "docs" / "cli.md").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for cmd in commands:
        if "`%s" % cmd not in cli:
            errors.append("docs/cli.md does not document `sdlc.py %s`" % cmd)
        if not re.search(r"`%s\b" % re.escape(cmd), readme):
            errors.append("README.md's command list is missing `%s`" % cmd)
    shell = (ROOT / "optional" / "runtime" / "view" / "02-shell.html").read_text(encoding="utf-8")
    viewer_doc = (ROOT / "docs" / "viewer.md").read_text(encoding="utf-8")
    for label in re.findall(r'data-r="[a-z]+"[^>]*>([^<]+)</a>', shell):
        if "**%s**" % label.strip() not in viewer_doc:
            errors.append("docs/viewer.md does not describe the %s tab" % label.strip())
    skills_doc = (ROOT / "docs" / "skills.md").read_text(encoding="utf-8")
    skill_dirs = sorted(p.name for p in (ROOT / "optional" / "skills").iterdir() if p.is_dir())
    for name in skill_dirs:
        if "`%s`" % name not in skills_doc:
            errors.append("docs/skills.md does not list the %s skill" % name)
    count = number_word(len(skill_dirs))
    for doc in (ROOT / "docs" / "skills.md", ROOT / "docs" / "design.md"):
        text = doc.read_text(encoding="utf-8")
        for said in re.findall(r"\b([a-z]+(?:-[a-z]+)?) (?:model-invoked )?skills\b", text):
            if said in NUMBER_WORDS[2:] or said.startswith(("twenty", "thirty")):
                if said != count:
                    errors.append("%s says %s skills; optional/skills/ has %s" % (doc.relative_to(ROOT), said, count))
    for doc in [ROOT / "README.md"] + sorted((ROOT / "docs").glob("*.md")):
        text = doc.read_text(encoding="utf-8")
        for ref in re.findall(r'(?:src="|\]\()([^")#]+\.(?:png|jpe?g|svg|gif))', text):
            if ref.startswith("http"):
                continue
            if not (doc.parent / ref).resolve().exists():
                errors.append("%s shows %s, which does not exist" % (doc.relative_to(ROOT), ref))


def single_viewer(errors):
    """4.0 has one viewer. The retired static page must not come back, and the viewer's
    export must stay self-contained (no external scripts, nothing that edits records)."""
    if (ROOT / "template" / "docs" / "dashboard.html").exists():
        errors.append("template/docs/dashboard.html is back; sdlc.py view --export-html is "
                      "the static option")
    html = (ROOT / "optional" / "runtime" / "view.html").read_text(encoding="utf-8")
    # view.html is built from optional/runtime/view/ parts; the shipped file must match them.
    built = subprocess.run([sys.executable, str(ROOT / "tools" / "build_view.py"), "--check"],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    if built.returncode:
        errors.append(built.stdout.strip() or "view.html differs from its parts")
    if re.search(r"<script[^>]+src=", html):
        errors.append("view.html loads an external script; the export must be self-contained")
    if "contenteditable" in html or "<form" in html:
        errors.append("view.html must stay read-only")
    if html.lower().count("</script") != 2:
        errors.append("view.html must have exactly 2 </script> tags (model + app)")
    node_bin = shutil.which("node")
    if node_bin:
        for idx, block in enumerate(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S)):
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".js",
                                             prefix="sdlc-view-", delete=False) as tf:
                tf.write(block)
                tmp_js = Path(tf.name)
            try:
                proc = subprocess.run([node_bin, "--check", str(tmp_js)],
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                      universal_newlines=True)
                if proc.returncode:
                    errors.append("view.html script block #%d failed node --check: %s"
                                  % (idx + 1, proc.stdout[-300:]))
            finally:
                try:
                    tmp_js.unlink()
                except OSError:
                    pass
    for doc in (ROOT / "README.md", ROOT / "template" / "docs" / "README.md",
                ROOT / "optional" / "claude-commands" / "sdlc-doctor.md"):
        if "dashboard-state.js" in doc.read_text(encoding="utf-8"):
            errors.append("%s still describes the retired dashboard-state.js" % doc.relative_to(ROOT))


# Each tier's reading list, as AGENTS.md section 3 states it, and its budget in words.
# Words, not tokens: a stable measure that needs no tokenizer. The lists are measured on
# the template files, so a document that grows past its tier's budget fails here.
AGENTS_MAX_WORDS = 1200
TIER_BUDGETS = {"3": 1500, "2": 5500, "1": 22000}
SKILL_MAX_WORDS = 800
SKILLS_TOTAL_BUDGET = 15000
DEFAULT_ROLES = ("product-manager", "architect", "security", "qa")


def charter_section(text, heading):
    part = text.split("\n## %s\n" % heading, 1)
    return part[1].split("\n## ", 1)[0] if len(part) == 2 else ""


def reading_lists():
    """{tier: [(label, words)]} for the three tiers' reading lists."""
    docs = ROOT / "template" / "docs"

    def words(path):
        return len(path.read_text(encoding="utf-8").split())
    charter = (docs / "project" / "charter.md").read_text(encoding="utf-8")
    tier3 = [("AGENTS.md", words(ROOT / "template" / "AGENTS.md")),
             ("charter Commands rows", len(charter_section(charter, "Commands").split()))]
    tier2 = tier3 + [("CARD.md", words(docs / "CARD.md")),
                     ("project/backlog.md", words(docs / "project" / "backlog.md"))]
    tier1 = list(tier2) + [("project/charter.md (rest)",
                            words(docs / "project" / "charter.md") - tier3[1][1])]
    for rel in ("process/00-operating-model.md", "process/03-ready-and-done.md",
                "process/05-change-control.md", "templates/plan.md", "templates/adr.md",
                "templates/role-review.md"):
        tier1.append((rel, words(docs / rel)))
    for role in DEFAULT_ROLES:
        tier1.append(("roles/%s.md" % role, words(docs / "roles" / ("%s.md" % role))))
    return {"3": tier3, "2": tier2, "1": tier1}


def reading_budget(errors):
    """AGENTS.md is read on every change, so it has a hard ceiling; each tier's list has a
    budget; and the docs-tree size AGENTS.md quotes stays within 10% of the files (four
    characters per token, rough on purpose: this catches drift, not accuracy)."""
    text = (ROOT / "template" / "AGENTS.md").read_text(encoding="utf-8")
    count = len(text.split())
    if count > AGENTS_MAX_WORDS:
        errors.append("AGENTS.md is %d words; the ceiling is %d. Move detail to a process "
                      "document read on demand." % (count, AGENTS_MAX_WORDS))
    for tier, items in sorted(reading_lists().items()):
        total = sum(n for _, n in items)
        if total > TIER_BUDGETS[tier]:
            errors.append("Tier %s reading list is %d words; its budget is %d (%s)"
                          % (tier, total, TIER_BUDGETS[tier],
                             ", ".join("%s %d" % item for item in items)))
    for rel in ("project/charter.md", "CARD.md", "project/backlog.md"):
        if rel not in text:
            errors.append("AGENTS.md's reading list no longer names %s" % rel)
    m = re.search(r"is around\s+([0-9,]+)\s+tokens", text)
    if not m:
        errors.append("AGENTS.md no longer states the size of the docs tree")
        return
    stated = int(m.group(1).replace(",", ""))
    chars = sum(len(p.read_text(encoding="utf-8"))
                for p in (ROOT / "template" / "docs").rglob("*.md"))
    actual = chars / 4.0
    if abs(actual - stated) > 0.1 * actual:
        errors.append("AGENTS.md says the docs tree is ~%s tokens; it measures ~%d. "
                      "Update the figure." % (m.group(1), round(actual, -2)))
    skill_paths = (sorted((ROOT / "optional" / "claude-commands").glob("*.md"))
                   + sorted((ROOT / "optional" / "skills").glob("*/SKILL.md")))
    skill_total = 0
    for sp in skill_paths:
        n = len(sp.read_text(encoding="utf-8").split())
        skill_total += n
        if n > SKILL_MAX_WORDS:
            errors.append("%s is %d words; skill/command ceiling is %d" % (
                sp.relative_to(ROOT), n, SKILL_MAX_WORDS))
    if skill_total > SKILLS_TOTAL_BUDGET:
        errors.append("skills and commands total %d words; budget is %d" % (
            skill_total, SKILLS_TOTAL_BUDGET))


def print_reading_lists():
    for tier, items in sorted(reading_lists().items(), reverse=True):
        print("Tier %s: %d words (budget %d)" % (tier, sum(n for _, n in items),
                                                 TIER_BUDGETS[tier]))
        for label, n in items:
            print("  %6d  %s" % (n, label))
    skill_paths = (sorted((ROOT / "optional" / "claude-commands").glob("*.md"))
                   + sorted((ROOT / "optional" / "skills").glob("*/SKILL.md")))
    skill_counts = [(str(sp.relative_to(ROOT)), len(sp.read_text(encoding="utf-8").split()))
                    for sp in skill_paths]
    print("Skills & commands: %d words across %d files (budget %d; max %d/file)" % (
        sum(n for _, n in skill_counts), len(skill_counts), SKILLS_TOTAL_BUDGET, SKILL_MAX_WORDS))


def no_private_leaks(errors):
    """The kit repository must never contain developer machine paths (/home/<user>,
    /Users/<user>) or private project names."""
    proc = subprocess.run(["git", "ls-files"], cwd=str(ROOT), stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, universal_newlines=True)
    paths = [ROOT / p for p in proc.stdout.splitlines() if p.strip()]
    for extra in (ROOT / "docs").glob("*.md"):
        if extra not in paths:
            paths.append(extra)
    for path in paths:
        if path.name == "validate.py" or not path.is_file():
            continue
        if path.suffix.lower() in (".png", ".jpg", ".jpeg", ".gif", ".ico", ".pyc"):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        match = PRIVATE_LEAK_RE.search(text)
        if match:
            errors.append("%s contains private machine path or project name: %r"
                          % (path.relative_to(ROOT), match.group(0)))


def self_install_runtime_parity(errors):
    """The self-installed .ai-sdlc/bin/ must stay byte-identical to optional/runtime/ and
    match its sha256 entries in .ai-sdlc/manifest.json so CI's records job tests shipped code."""
    import hashlib
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import install as _install
    bin_dir = ROOT / ".ai-sdlc" / "bin"
    rt_dir = ROOT / "optional" / "runtime"
    if not bin_dir.is_dir():
        return
    manifest_path = ROOT / ".ai-sdlc" / "manifest.json"
    manifest_files = {}
    if manifest_path.is_file():
        try:
            manifest_files = (json.loads(manifest_path.read_text(encoding="utf-8")).get("files") or {})
        except ValueError:
            pass
    for name in _install.RUNTIME_FILES:
        src = rt_dir / name
        dst = bin_dir / name
        if not src.is_file():
            errors.append("install.RUNTIME_FILES names missing optional/runtime/%s" % name)
            continue
        if not dst.is_file():
            errors.append(".ai-sdlc/bin/%s is missing (stale self-install; sync from optional/runtime/%s)" % (name, name))
            continue
        src_bytes = src.read_bytes()
        dst_bytes = dst.read_bytes()
        if src_bytes != dst_bytes:
            errors.append(".ai-sdlc/bin/%s differs from optional/runtime/%s (stale self-install)" % (name, name))
        rel = ".ai-sdlc/bin/" + name
        if manifest_files:
            expected_hash = hashlib.sha256(dst_bytes).hexdigest()
            rec_hash = manifest_files.get(rel)
            if rec_hash != expected_hash:
                errors.append(".ai-sdlc/manifest.json hash for %s does not match file on disk" % rel)


def no_duplicate_defs(errors):
    """Catch shadowed top-level def/class definitions across kit Python files."""
    import ast
    targets = [ROOT / "install.py", ROOT / "validate.py", ROOT / "tests" / "smoke.py"]
    targets.extend(sorted((ROOT / "optional" / "runtime").glob("*.py")))
    targets.extend(sorted((ROOT / "tests" / "unit").glob("*.py")))
    for path in targets:
        if not path.is_file():
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            errors.append("%s syntax error: %s" % (path.relative_to(ROOT), exc))
            continue
        seen = {}
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if node.name in seen:
                    errors.append("%s defines %r twice (lines %d and %d)" % (
                        path.relative_to(ROOT), node.name, seen[node.name], node.lineno))
                else:
                    seen[node.name] = node.lineno


def self_install_version(errors, version):
    """The kit installed into this repository must carry the VERSION it was released as.
    tools/semver.py bump restamps it; this catches a release that skipped the restamp."""
    stamps = []
    for rel in (".ai-sdlc/manifest.json", ".ai-sdlc/profile.json"):
        path = ROOT / rel
        if path.is_file():
            try:
                stamps.append((rel, json.loads(path.read_text(encoding="utf-8")).get("kit_version")))
            except ValueError:
                errors.append("%s is not valid JSON" % rel)
    agents = ROOT / "AGENTS.md"
    if agents.is_file():
        found = re.search(r"<!-- Nuhut kit v([^ ]+?)\. ", agents.read_text(encoding="utf-8"))
        if found:
            stamps.append(("AGENTS.md", found.group(1)))
    for rel, stamp in stamps:
        if stamp != version:
            errors.append("%s says kit_version %s but VERSION is %s; run python3 tools/semver.py "
                          "restamp" % (rel, stamp, version))


def release_matches_changelog(errors, version):
    """CHANGELOG's Unreleased section and the docs' example extension ranges must agree
    with the version the release job would compute (tools/semver.py next). An
    "Upgrading to N.0" heading with no commit that makes a major would ship as a minor.
    Skipped without full git history (an archive, a shallow CI checkout)."""
    import subprocess
    try:
        shallow = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=str(ROOT),
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                 universal_newlines=True)
        if shallow.returncode != 0 or shallow.stdout.strip() != "false":
            return
        sys.path.insert(0, str(ROOT / "tools"))
        import semver as _semver                       # noqa: E402
        nxt = _semver.plan(str(ROOT))["next"]
    except (OSError, SystemExit, subprocess.SubprocessError, ValueError):
        return
    finally:
        if sys.path and sys.path[0] == str(ROOT / "tools"):
            sys.path.pop(0)
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    unreleased = text.split("## Unreleased", 1)[-1].split("\n## ", 1)[0]
    for major in re.findall(r"(?m)^### Upgrading to ([0-9]+)\.0\b", unreleased):
        if nxt.split(".")[0] != major:
            errors.append("CHANGELOG.md Unreleased says \"Upgrading to %s.0\" but the next "
                          "release computes to %s: land a commit with a `BREAKING CHANGE:` "
                          "footer (or `type!:`), or retitle the section" % (major, nxt))
    import registry as _registry                       # noqa: E402  (optional/runtime)
    for rel in ("docs/extensions.md", "handbook/project/adr/0003-extension-system.md"):
        path = ROOT / rel
        if not path.is_file():
            continue
        for spec in re.findall(r'"nuhut":\s*"(>=[^"]+)"', path.read_text(encoding="utf-8")):
            if not _registry.version_ok(spec, nxt):
                errors.append("%s: the example range %r refuses the next release %s, so the "
                              "example does not install" % (rel, spec, nxt))


# ---------------------------------------------------------------- skill routing (NUHT-059)
# Does each skill's description carry the words people use for its job, and do two
# descriptions collide? A lexical approximation of how an agent picks a skill (TF-IDF
# cosine over the name and description), checked against tests/skill-routing.json: at
# least 3 prompts that should pick the skill and 2 that should not, each with the skill
# that owns it. The idea follows addyosmani/agent-skills (MIT); this code is our own.
ROUTING_STOP = set("""a an and are as at be been but by can do does for from has have how i if
in into is it its me my of on or our so than that the their them then there these this those
to us was we what when where which who why will with you your before after about any all also
use used using whenever every each other more most such only very just should would could
""".split())
ROUTING_ALIASES = {"docs": "document", "doc": "document", "auth": "authenticate",
                   "repo": "repository", "deps": "dependency", "db": "database",
                   "perf": "performance", "a11y": "accessibility", "i18n": "internationalisation",
                   "l10n": "localisation", "ui": "interface", "seo": "search", "adr": "decision",
                   "tests": "test", "spec": "specification"}
ROUTING_MIN_RANK1 = 0.95
ROUTING_COLLIDE = 0.75


def routing_stem(w):
    for suf in ("ations", "ation", "ings", "ing", "ies", "ied", "edly", "ed", "es", "ly", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)] + ("y" if suf in ("ies", "ied") else "")
            break
    if len(w) > 4 and w[-1] == w[-2] and w[-1] not in "aeiouls":
        w = w[:-1]
    return w


def routing_tokens(text):
    text = re.sub(r"\{\{[A-Z_]+\}\}", " ", text.lower())
    return [routing_stem(ROUTING_ALIASES.get(w, w)) for w in re.split(r"[^a-z0-9]+", text)
            if len(w) > 2 and w not in ROUTING_STOP]


def check_skill_routing(skills_dir, cases):
    """Errors for missing cases, colliding descriptions and misrouted prompts."""
    docs, descs = {}, {}
    for f in sorted(Path(skills_dir).glob("*/SKILL.md")):
        m = re.search(r"^description:\s*(.+)$", f.read_text(encoding="utf-8"), re.M)
        descs[f.parent.name] = routing_tokens(m.group(1) if m else "")
        docs[f.parent.name] = routing_tokens(f.parent.name.replace("sdlc-", "")) * 2 + descs[f.parent.name]
    n = len(docs)
    df = {}
    for toks in docs.values():
        for t in set(toks):
            df[t] = df.get(t, 0) + 1
    idf = dict((t, math.log(1 + n / (1.0 + c))) for t, c in df.items())

    def vec(toks):
        tf = {}
        for t in toks:
            tf[t] = tf.get(t, 0) + 1
        out = dict((t, c * idf.get(t, math.log(1 + n))) for t, c in tf.items())
        norm = math.sqrt(sum(x * x for x in out.values())) or 1.0
        return dict((t, x / norm) for t, x in out.items())

    def cos(a, b):
        return sum(x * b.get(t, 0.0) for t, x in a.items())
    vecs = dict((k, vec(t)) for k, t in docs.items())
    only = dict((k, vec(t)) for k, t in descs.items())
    names = sorted(docs)
    errors = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if cos(only[a], only[b]) >= ROUTING_COLLIDE:
                errors.append("skills %s and %s have near-identical descriptions (%.2f)"
                              % (a, b, cos(only[a], only[b])))
    ranked1 = total = 0
    for skill in names:
        case = cases.get(skill) or {}
        if len(case.get("positive", [])) < 3 or len(case.get("negative", [])) < 2:
            errors.append("tests/skill-routing.json: %s needs at least 3 positive and 2 negative "
                          "prompts" % skill)
        for prompt in case.get("positive", []):
            q = vec(routing_tokens(prompt))
            order = sorted(names, key=lambda s: -cos(q, vecs[s]))
            total += 1
            if order[0] == skill:
                ranked1 += 1
            else:
                errors.append("%s: %r picks %s first; add the prompt's words to the "
                              "description" % (skill, prompt, order[0]))
        for neg in case.get("negative", []):
            q = vec(routing_tokens(neg["prompt"]))
            owner = neg.get("owner")
            top = max(names, key=lambda s: cos(q, vecs[s]))
            if top == skill or (owner in vecs and cos(q, vecs[owner]) <= cos(q, vecs[skill])):
                errors.append("%s: %r should go to %s but picks %s" % (skill, neg["prompt"],
                                                                        owner or "another skill", top))
    for extra in sorted(set(cases) - set(names)):
        errors.append("tests/skill-routing.json names %s, which is not a skill" % extra)
    if total and ranked1 / float(total) < ROUTING_MIN_RANK1:
        errors.append("only %d of %d skill prompts pick their skill first (need %d%%)"
                      % (ranked1, total, ROUTING_MIN_RANK1 * 100))
    return errors


def unpinned_actions(text):
    """(line number, action) for each `uses:` in a workflow that is not pinned to a 40-hex
    commit with a `# vX` comment. Local actions (`./...`) and docker refs are skipped."""
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        m = re.search(r"\buses:\s*([^\s#]+)", line)
        if not m or m.group(1).startswith(("./", "docker://")):
            continue
        if not re.match(r"^[^@]+@[0-9a-f]{40}\s+#\s*v\S+", line.split("uses:", 1)[1].strip()):
            found.append((n, m.group(1)))
    return found


def main():
    if sys.argv[1:] == ["--reading-lists"]:
        print_reading_lists()
        return 0
    errors = []
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    if not VERSION_RE.match(version):
        errors.append("VERSION is not semantic major.minor.patch: %r" % version)

    routing_file = ROOT / "tests" / "skill-routing.json"
    if routing_file.is_file():
        try:
            errors.extend(check_skill_routing(ROOT / "optional" / "skills",
                                              json.loads(routing_file.read_text(encoding="utf-8"))))
        except ValueError:
            errors.append("tests/skill-routing.json is not valid JSON")
    else:
        errors.append("tests/skill-routing.json is missing: every skill needs routing prompts")

    # Every action a workflow runs is pinned to a commit, with its version as a comment
    # (NUHT-046): a tag can be moved to other code.
    workflows = sorted((ROOT / ".github" / "workflows").glob("*.yml")) + \
        sorted((ROOT / ".github" / "workflows").glob("*.yaml"))
    checkout_pins = set()
    for wf in workflows:
        text = wf.read_text(encoding="utf-8")
        for n, action in unpinned_actions(text):
            errors.append("%s:%d: %s is not pinned to a commit hash with a `# vX` comment"
                          % (wf.relative_to(ROOT), n, action))
        checkout_pins.update(re.findall(r"actions/checkout@[0-9a-f]{40}\s+#\s*v\S+", text))
    # The scaffold's pin lives in install.py, which Dependabot does not edit: it must match
    # what this repository's workflows run, so an update moves both.
    scaffold = re.search(r'^PINNED_CHECKOUT = "([^"]+)"', (ROOT / "install.py").read_text(
        encoding="utf-8"), re.M)
    if scaffold and checkout_pins and scaffold.group(1) not in checkout_pins:
        errors.append("install.py PINNED_CHECKOUT (%s) differs from the workflows' %s: when "
                      "Dependabot moves the pin, update install.py to match"
                      % (scaffold.group(1), ", ".join(sorted(checkout_pins))))

    # The plugin manifest carries its own version string and drifts silently otherwise.
    manifest = ROOT / ".claude-plugin" / "plugin.json"
    if manifest.is_file():
        try:
            plugin = json.loads(manifest.read_text(encoding="utf-8"))
        except ValueError:
            plugin = None
            errors.append(".claude-plugin/plugin.json is not valid JSON")
        if plugin is not None:
            if plugin.get("version") != version:
                errors.append(".claude-plugin/plugin.json says version %r, VERSION says %r"
                              % (plugin.get("version"), version))
            if "skills" in plugin:
                errors.append(".claude-plugin/plugin.json ships skills globally; they are "
                              "model-invoked and cost context every turn, so they are "
                              "chosen per project by the installer instead")
            rel = plugin.get("commands", "")
            if rel and not (ROOT / rel.lstrip("./")).is_dir():
                errors.append(".claude-plugin/plugin.json points commands at %r, which "
                              "does not exist" % rel)
        market = ROOT / ".claude-plugin" / "marketplace.json"
        if not market.is_file():
            errors.append(".claude-plugin/plugin.json exists without marketplace.json")

    required_root = ("LICENSE", "CONTRIBUTING.md", "SECURITY.md", "CHANGELOG.md",
                     "install.py", "install_ui.py")
    for name in required_root:
        if not (ROOT / name).is_file():
            errors.append("missing repository file: %s" % name)

    sys.path.insert(0, str(ROOT))
    import install as _install                         # noqa: E402
    runtime_names = sorted(set(_install.RUNTIME_FILES) |
                           {p.name for p in (ROOT / "optional" / "runtime").glob("*.py")})
    for name in runtime_names:
        runtime = ROOT / "optional" / "runtime" / name
        if not runtime.is_file():
            errors.append("missing runtime file: optional/runtime/%s" % name)
        elif "{{" in runtime.read_text(encoding="utf-8"):
            errors.append("optional/runtime/%s contains a double brace, which the installer "
                          "would substitute; spell it '[{][{]'" % name)
    # Built-in extensions: schema-valid, named after their directory, and always in range.
    import registry as _registry                       # noqa: E402  (optional/runtime)
    ext_paths = sorted((ROOT / "optional" / "extensions").glob("*/" + _registry.MANIFEST))
    if not ext_paths:
        errors.append("optional/extensions/ has no built-in extension manifests")
    for path in ext_paths:
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        if "{{" in text:
            errors.append("%s contains a double brace, which the installer would substitute" % rel)
        try:
            data = json.loads(text)
        except ValueError as exc:
            errors.append("%s is not valid JSON: %s" % (rel, exc))
            continue
        problems, warnings = _registry.validate(data)
        for field, message in problems + warnings:
            errors.append("%s: %s: %s" % (rel, field, message))
        if isinstance(data, dict) and data.get("id") != path.parent.name:
            errors.append("%s: id: %r does not match its directory" % (rel, data.get("id")))
        if isinstance(data, dict) and data.get("nuhut") != "builtin":
            errors.append("%s: nuhut: a built-in extension says \"builtin\"" % rel)
    release_matches_changelog(errors, version)
    # The kit's own Claude Code plugin is generated from core's `package` block (NUHT-019).
    core_path = ROOT / "optional" / "extensions" / "core" / _registry.MANIFEST
    plugin_path = ROOT / ".claude-plugin" / "plugin.json"
    if core_path.is_file() and plugin_path.is_file():
        try:
            core = json.loads(core_path.read_text(encoding="utf-8"))
            want = dict(_registry.package_files(core, "claude", version))
            want = json.loads(want[".claude-plugin/plugin.json"])
            have = json.loads(plugin_path.read_text(encoding="utf-8"))
        except (ValueError, KeyError, AttributeError) as exc:
            want, have = None, None
            errors.append(".claude-plugin/plugin.json cannot be checked against core's "
                          "package block: %s" % exc)
        if want is not None and want != have:
            errors.append(".claude-plugin/plugin.json differs from what "
                          "optional/extensions/core/nuhut-extension.json generates; edit "
                          "core's package block, then run python3 .ai-sdlc/bin/sdlc.py ext "
                          "package core --for claude --out .")
    reg = _registry.load(None, kit=str(ROOT), warn=False, use_cache=False)
    for note in reg.notes:
        errors.append("%s: %s" % (note["path"], note["message"]))
    # The extension catalog (`sdlc.py ext search`): every entry passes the same URL rules
    # as `ext add`, and VERSION satisfies every non-built-in range it lists.
    import ext as _ext                                 # noqa: E402  (optional/runtime)
    try:
        catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    except (IOError, OSError, ValueError) as exc:
        catalog = None
        errors.append("catalog.json is missing or not valid JSON: %s" % exc)
    if catalog is not None and not isinstance(catalog, list):
        errors.append("catalog.json: expected a list of {id, url, ref, description}")
    for n, entry in enumerate(catalog if isinstance(catalog, list) else []):
        problem = _ext.check_entry(_registry, entry, None)
        if problem:
            errors.append("catalog.json[%d]: %s" % (n, problem))
            continue
        spec = entry.get("nuhut")
        if spec and spec != "builtin":
            try:
                if not _registry.version_ok(spec, version):
                    errors.append("catalog.json[%d] %s: nuhut %s excludes VERSION %s"
                                  % (n, entry["id"], spec, version))
            except ValueError as exc:
                errors.append("catalog.json[%d] %s: nuhut: %s" % (n, entry["id"], exc))

    for rel in ("optional/runtime/sdlc.py", "benchmarks/effort-modes/score.py",
                "benchmarks/effort-modes/measure.py",
                "benchmarks/kit-value/score.py", "benchmarks/kit-value/measure.py"):
        script = ROOT / rel
        if not script.is_file():
            errors.append("missing script: %s" % rel)
            continue
        proc = subprocess.run([sys.executable, str(script), "--selftest"],
                              cwd=str(ROOT), stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, universal_newlines=True)
        if proc.returncode:
            errors.append("%s self-test failed: %s" % (rel, proc.stdout[-500:]))
    for bench_name in ("kit-value", "effort-modes"):
        for task in sorted((ROOT / "benchmarks" / bench_name / "tasks").iterdir()):
            for name in ("prompt.md", "accept.sh", "safety.sh", "repo"):
                if task.is_dir() and not (task / name).exists():
                    errors.append("%s task %s is missing %s" % (bench_name, task.name, name))

    for path in markdown_files():
        text = path.read_text(encoding="utf-8")
        unknown = sorted(set(PLACEHOLDER.findall(text)) - ALLOWED_PLACEHOLDERS)
        if unknown:
            errors.append("%s has unknown placeholders: %s" %
                          (path.relative_to(ROOT), ", ".join(unknown)))
        for target in LINK.findall(text):
            clean = target.split("#", 1)[0]
            if not clean or "://" in clean or clean.startswith(("#", "mailto:")):
                continue
            if not (path.parent / clean).resolve().exists():
                errors.append("%s has broken link: %s" % (path.relative_to(ROOT), target))

    for path in sorted((ROOT / "template" / "docs" / "project").glob("*.md")):
        fields = frontmatter_fields(path)
        missing = {"status", "owner", "last-reviewed"} - fields
        if missing:
            errors.append("%s missing frontmatter fields: %s" %
                          (path.relative_to(ROOT), ", ".join(sorted(missing))))

    for path in sorted((ROOT / "optional" / "skills").glob("*/SKILL.md")):
        fields = frontmatter_fields(path)
        missing = {"name", "description"} - fields
        if missing:
            errors.append("%s missing skill frontmatter: %s" %
                          (path.relative_to(ROOT), ", ".join(sorted(missing))))

    # Exercise the advertised custom directory, not just source text. The installed
    # contract and commands must point at the actual location and contain no placeholders.
    target = Path(tempfile.mkdtemp(prefix="sdlc-validate-"))
    try:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "install.py"), str(target), "VAL", "-y",
             "--docs-dir", "handbook"],
            cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            universal_newlines=True)
        if proc.returncode:
            errors.append("custom-directory install failed: %s" % proc.stdout[-500:])
        installed = [target / "AGENTS.md"]
        installed.extend(sorted((target / ".claude" / "commands").glob("*.md")))
        for path in installed:
            text = path.read_text(encoding="utf-8") if path.exists() else ""
            if "{{" in text:
                errors.append("%s contains an unresolved placeholder" % path.relative_to(target))
            if re.search(r"(?<![A-Za-z0-9_-])docs/", text):
                errors.append("%s contains a stale docs/ path" % path.relative_to(target))
            if "handbook/" not in text:
                errors.append("%s does not reference handbook/" % path.relative_to(target))
        manifest = target / ".ai-sdlc" / "manifest.json"
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
            if data.get("kit_version") != version or not data.get("files"):
                errors.append("installed manifest has wrong version or no managed files")
        except (IOError, OSError, ValueError):
            errors.append("installed manifest is missing or invalid")
        # The runtime finds the custom docs directory from the profile, not a baked path.
        proc = subprocess.run(
            [sys.executable, str(target / ".ai-sdlc" / "bin" / "sdlc.py"), "doctor", "--json"],
            cwd=str(target), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            universal_newlines=True)
        try:
            findings = json.loads(proc.stdout)
        except ValueError:
            findings = None
        if proc.returncode or not isinstance(findings, list):
            errors.append("installed runtime doctor failed: %s" % proc.stdout[-500:])
        elif any("charter is missing" in f.get("message", "") for f in findings):
            errors.append("installed runtime did not find handbook/project/charter.md")
    finally:
        shutil.rmtree(str(target), ignore_errors=True)

    cross_references(errors)
    card_fidelity(errors)
    single_viewer(errors)
    docs_stay_true(errors)
    self_install_version(errors, version)
    self_install_runtime_parity(errors)
    no_duplicate_defs(errors)
    reading_budget(errors)
    no_private_leaks(errors)

    if errors:
        for error in errors:
            print("FAIL  %s" % error)
        print("%d validation error(s)" % len(errors))
        return 1
    print("all kit validations passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
