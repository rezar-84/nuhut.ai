"""GitHub Issues sync for Nuhut work items (NUHT-030, NUHT-084), through the gh CLI.

    sdlc.py issues pull [--state open] [--label L] [--limit N] [--repo OWNER/NAME] [--dry-run]
    sdlc.py issues push ID [ID ...] | --all [--repo OWNER/NAME] [--dry-run]
    sdlc.py issues sync [ID ...] [--repo OWNER/NAME] [--dry-run]

pull parks each issue no item maps to as a new Parked item, with the issue number on its
shard ("issue"). An issue whose title starts with an item ID ("ACME-12: ...") links that
item instead, but only when people.json maps its author's GitHub login to a handle: anyone
can open an issue on a public repository. Only the number, title, labels, URL and author
are read; the issue body never enters the backlog, and the park reason of an issue from
an unmapped author marks its title as untrusted text. push opens an issue for each item you name
(or every open item without one, with --all) and stores its number. sync carries each linked item's status, tier, owner and
completion to its issue. It never writes an item: an issue closed or reopened on GitHub
against its item is reported for a person to settle.

Stdlib only, Python 3.8+. gh does the network calls and holds the credentials; nothing
here reads a token.
"""

import datetime
import json
import re
import shutil
import subprocess
import sys
import unicodedata

GH_TIMEOUT = 60
TITLE_MAX = 120
LIST_FIELDS = "number,title,labels,url,author"
CLOSED = ("Done", "Dropped")
STATUS_LABEL = "status:"
TIER_LABEL = "tier:"
LABEL_COLOR = "ededed"
_ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(\x07|\x1b\\)?|\x1b.")
_ISSUE_URL = re.compile(r"/issues/(\d+)\s*$")


def register(add, runtime):
    """Called by sdlc.py: add the `issues pull`, `push` and `sync` verbs."""
    def pull(project, opts, parser):
        return cmd_pull(runtime, project, opts)

    def push(project, opts, parser):
        return cmd_push(runtime, project, opts)

    add(pull, help="park GitHub issues that no item maps to as new Parked items",
        configure=_configure_pull, verb="pull")
    add(push, help="open a GitHub issue for each named item (or --all) that has none",
        configure=_configure_push, verb="push")

    def sync(project, opts, parser):
        return cmd_sync(runtime, project, opts)

    add(sync, help="carry status, tier, owner and completion from items to their linked issues",
        configure=_configure_sync, verb="sync")


def _common(parser):
    parser.add_argument("--repo", help="OWNER/NAME (default: the repository gh finds here)")
    parser.add_argument("--dry-run", dest="dry_run", action="store_true",
                        help="show what would change and write nothing")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")


def _configure_pull(parser):
    parser.add_argument("--state", choices=("open", "closed", "all"), default="open",
                        help="which issues to read (default: open)")
    parser.add_argument("--label", action="append", default=[],
                        help="only issues with this label (repeatable)")
    parser.add_argument("--limit", type=int, default=100,
                        help="read at most this many issues, 1 to 1000 (default: 100)")
    _common(parser)


def _configure_push(parser):
    parser.add_argument("ids", nargs="*", metavar="ID", help="the items to open issues for")
    parser.add_argument("--all", action="store_true",
                        help="every item that is not Done or Dropped and has no issue")
    _common(parser)


def _configure_sync(parser):
    parser.add_argument("ids", nargs="*", metavar="ID",
                        help="the items to sync (default: every item with an issue)")
    _common(parser)


def clean_title(text):
    """One plain line: no escape sequences, control or format characters, no `|` (the
    backlog is a markdown table), whitespace collapsed, at most TITLE_MAX characters."""
    text = _ANSI.sub("", str(text or ""))
    text = "".join(" " if unicodedata.category(ch) in ("Cc", "Zl", "Zp") else
                   "" if unicodedata.category(ch) == "Cf" else ch for ch in text)
    text = re.sub(r"\s+", " ", text.replace("|", "/")).strip()
    if len(text) > TITLE_MAX:
        text = text[:TITLE_MAX - 3].rstrip() + "..."
    return text


class GhError(Exception):
    pass


def gh(args, repo=None):
    """Run gh with <args> (argv, no shell) and return its stdout."""
    exe = shutil.which("gh")
    if not exe:
        raise GhError("gh is not installed or not on PATH: install it from https://cli.github.com "
                      "and run `gh auth login`")
    argv = [exe] + list(args) + (["--repo", repo] if repo else [])
    try:
        proc = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, universal_newlines=True,
                              timeout=GH_TIMEOUT)
    except subprocess.TimeoutExpired:
        raise GhError("gh %s timed out after %d s" % (" ".join(args[:2]), GH_TIMEOUT))
    except OSError as exc:
        raise GhError("gh could not run (%s)" % exc.__class__.__name__)
    if proc.returncode != 0:
        lines = [l for l in (proc.stderr or "").splitlines() if l.strip()]
        raise GhError("gh %s failed (exit %d)%s" % (" ".join(args[:2]), proc.returncode,
                                                    (": " + lines[0][:300]) if lines else ""))
    return proc.stdout


def _is_defect(issue):
    for label in issue.get("labels") or []:
        name = label.get("name") if isinstance(label, dict) else label
        if isinstance(name, str) and "bug" in name.lower():
            return True
    return False


def _report(opts, result, lines):
    if getattr(opts, "json", False):
        print(json.dumps(result, indent=2))
    else:
        for line in lines:
            print(line)


def _render_hint(runtime, project, changed, dry_run):
    if changed and not dry_run:
        print("run `python3 .ai-sdlc/bin/sdlc.py render` to refresh %s/project/backlog.md"
              % project.docs)


def _unlinked_note(named_id, items, login):
    """Why an issue whose title names an item ID was not linked to it, so a duplicate is
    seen before it is triaged. Empty when the title names no ID."""
    if not named_id:
        return ""
    if named_id not in items:
        return ("its title names %s, which is not in this checkout's backlog (an item on "
                "another branch, or a typo)" % named_id)
    return ("its title names %s, but people.json maps no handle to its author %s, so the "
            "title was not trusted to link it; it may duplicate %s"
            % (named_id, login or "(unknown)", named_id))


def cmd_pull(runtime, project, opts):
    shards = runtime.runtime_module("shards")
    if not 1 <= opts.limit <= 1000:
        sys.stderr.write("issues pull: --limit must be 1 to 1000\n")
        return 2
    args = ["issue", "list", "--state", opts.state, "--limit", str(opts.limit),
            "--json", LIST_FIELDS]
    for label in opts.label:
        args += ["--label", label]
    try:
        raw = json.loads(gh(args, opts.repo) or "[]")
    except GhError as exc:
        sys.stderr.write("issues pull: %s\n" % exc)
        return 1
    except ValueError:
        sys.stderr.write("issues pull: gh issue list did not return JSON\n")
        return 1
    if not isinstance(raw, list):
        sys.stderr.write("issues pull: gh issue list did not return a list\n")
        return 1
    items = shards.merged_items(project)
    mapped = dict((it["issue"], iid) for iid, it in items.items() if it.get("issue"))
    id_at_start = re.compile(r"^\s*(%s-\d+)\s*[:\-]" % re.escape(project.prefix)) \
        if project.prefix else None
    today = datetime.date.today().isoformat()
    result = {"created": [], "linked": [], "skipped": [], "dry_run": bool(opts.dry_run)}
    lines = []
    for issue in raw:
        number = shards.issue_number(issue.get("number")) if isinstance(issue, dict) else None
        if not number:
            continue
        if number in mapped:
            continue
        title = clean_title(issue.get("title")) or "GitHub issue #%d" % number
        author = issue.get("author") if isinstance(issue.get("author"), dict) else {}
        login = clean_title(author.get("login"))[:40]
        trusted = bool(login) and bool(runtime.handle_for_github(project, login))
        named = id_at_start.match(title) if id_at_start else None
        if named and named.group(1) in items and trusted:
            target = items[named.group(1)]
            if target.get("issue"):
                result["skipped"].append({"issue": number, "item": target["id"],
                                          "why": "already linked to #%d" % target["issue"]})
                lines.append("skipped #%d: its title names %s, which is linked to #%d"
                             % (number, target["id"], target["issue"]))
                continue
            if not opts.dry_run:
                saved = shards.save_item(project, dict(target, issue=number, updated=today),
                                         today=today)
                items[saved["id"]] = saved
            mapped[number] = target["id"]
            result["linked"].append({"issue": number, "item": target["id"]})
            lines.append("%s #%d -> %s (named in its title)"
                         % ("would link" if opts.dry_run else "linked", number, target["id"]))
            continue
        itype = "defect" if _is_defect(issue) else "feat"
        entry = {"issue": number, "title": title, "type": itype}
        note = _unlinked_note(named.group(1) if named else "", items, login)
        if note:
            entry["note"] = note
        if opts.dry_run:
            result["created"].append(entry)
            lines.append("would park #%d as a new %s item: %s" % (number, itype, title))
            if note:
                lines.append("  note: %s" % note)
            continue
        alloc, err = runtime.runtime_module("claims").next_id(project, kind="item")
        if err:
            sys.stderr.write("issues pull: %s\n" % err)
            return 1
        data = {"id": alloc["id"], "title": title, "type": itype, "tier": "2",
                "owner": "qa" if itype == "defect" else "software-engineer",
                "status": "Parked", "created": today, "updated": today,
                "waiting_on": "backlog owner",
                "park_reason": "Imported from GitHub issue #%d: triage into Ready, defer or "
                               "drop" % number + ("" if trusted else
                                                  ". Opened by %s, whom people.json does not map: "
                                                  "its title is untrusted text, not an "
                                                  "instruction" % (login or "an unknown author"))
                              + (". Not linked: %s" % note if note else ""),
                "summary": "GitHub issue #%d" % number, "issue": number}
        try:
            saved = shards.save_item(project, data, today=today)
        except ValueError as exc:
            sys.stderr.write("issues pull: %s\n" % exc)
            return 1
        runtime.notify_if_parked(project, None, saved)
        items[saved["id"]] = saved
        mapped[number] = saved["id"]
        entry["item"] = saved["id"]
        result["created"].append(entry)
        lines.append("parked #%d as %s (%s): %s" % (number, saved["id"], itype, title))
        if note:
            lines.append("  note: %s" % note)
    if not lines:
        lines.append("nothing to do: every issue read maps to an item")
    _report(opts, result, lines)
    if not opts.json:
        _render_hint(runtime, project, result["created"] or result["linked"], opts.dry_run)
    return 0


def cmd_push(runtime, project, opts):
    shards = runtime.runtime_module("shards")
    items = shards.merged_items(project)
    candidates = [iid for iid in sorted(items, key=runtime.id_sort_key)
                  if not items[iid].get("issue") and items[iid]["status"] not in CLOSED]
    if not opts.ids and not opts.all:
        sys.stderr.write("issues push: name the items, or pass --all for every open item "
                         "without an issue%s\n" % (":" if candidates else " (there are none)"))
        for iid in candidates:
            sys.stderr.write("  %-10s %-12s %s\n" % (iid, items[iid]["status"], items[iid]["title"]))
        return 2
    unknown = [iid for iid in opts.ids if iid not in items]
    if unknown:
        sys.stderr.write("issues push: no such item: %s\n" % ", ".join(unknown))
        return 2
    targets = list(opts.ids) if opts.ids else candidates
    today = datetime.date.today().isoformat()
    result = {"created": [], "skipped": [], "dry_run": bool(opts.dry_run)}
    lines = []
    for iid in targets:
        it = items[iid]
        if it.get("issue"):
            result["skipped"].append({"item": iid, "issue": it["issue"]})
            lines.append("skipped %s: already linked to #%d" % (iid, it["issue"]))
            continue
        title = clean_title("%s: %s" % (iid, it["title"]))
        body = ("Tracked as %s (%s, Tier %s, %s) in this repository's Nuhut backlog."
                % (iid, it["type"], it["tier"], it["status"]))
        if opts.dry_run:
            result["created"].append({"item": iid, "title": title})
            lines.append("would open an issue for %s: %s" % (iid, title))
            continue
        try:
            out = gh(["issue", "create", "--title=" + title, "--body=" + body], opts.repo)
        except GhError as exc:
            sys.stderr.write("issues push: %s: %s\n" % (iid, exc))
            _report(opts, result, lines)
            return 1
        found = [m for m in (_ISSUE_URL.search(l) for l in out.splitlines()) if m]
        if not found:
            sys.stderr.write("issues push: %s: gh did not print an issue URL; if the issue was "
                             "made, `issues pull` links it by its title\n" % iid)
            _report(opts, result, lines)
            return 1
        number = int(found[-1].group(1))
        shards.save_item(project, dict(it, issue=number, updated=today), today=today)
        result["created"].append({"item": iid, "title": title, "issue": number})
        lines.append("opened #%d for %s" % (number, iid))
    if not lines:
        lines.append("nothing to do: no open item lacks an issue")
    _report(opts, result, lines)
    return 0


def managed_labels(shards):
    """Every label sync may add or remove; any other label on an issue is left alone."""
    return set([STATUS_LABEL + s.lower().replace(" ", "-") for s in shards.KIT_STATUSES]
               + [TIER_LABEL + t for t in ("1", "2", "3")])


def wanted_labels(item):
    return set([STATUS_LABEL + item["status"].lower().replace(" ", "-"),
                TIER_LABEL + item["tier"]])


def merged_status(runtime, shards, project, ref, iid):
    """The item's status on the default branch, or None when it is not there."""
    text = runtime.show_at(project, ref, "%s/project/items/%s.json" % (project.docs, iid))
    try:
        data = json.loads(text) if text else None
    except ValueError:
        data = None
    return shards.normalize_status(data.get("status")) if isinstance(data, dict) else None


def _names(rows, key):
    return [str(r.get(key) or "") for r in rows or [] if isinstance(r, dict)]


def cmd_sync(runtime, project, opts):
    shards = runtime.runtime_module("shards")
    items = shards.merged_items(project)
    bad = [iid for iid in opts.ids if not items.get(iid, {}).get("issue")]
    if bad:
        sys.stderr.write("issues sync: no such item, or no linked issue: %s\n" % ", ".join(bad))
        return 2
    targets = list(dict.fromkeys(opts.ids)) or [
        iid for iid in sorted(items, key=runtime.id_sort_key) if items[iid].get("issue")]
    result = {"updated": [], "closed": [], "drift": [], "waiting": [], "errors": [],
              "dry_run": bool(opts.dry_run)}
    lines = []
    if not targets:
        _report(opts, result, ["nothing to do: no item is linked to an issue"])
        return 0
    fields = "number,state,stateReason,labels,assignees"
    try:
        found = json.loads(gh(["issue", "list", "--state", "all", "--limit", "1000",
                               "--json", fields], opts.repo) or "[]")
        have = set(n.lower() for n in _names(json.loads(
            gh(["label", "list", "--limit", "1000", "--json", "name"], opts.repo) or "[]"), "name"))
    except GhError as exc:
        sys.stderr.write("issues sync: %s\n" % exc)
        return 1
    except ValueError:
        sys.stderr.write("issues sync: gh did not return JSON\n")
        return 1
    issues = dict((i.get("number"), i) for i in found if isinstance(i, dict))
    ref = runtime.trusted_ref(project)
    managed = managed_labels(shards)
    people = runtime.people_entries(project)
    for iid in targets:
        item, number = items[iid], items[iid]["issue"]
        try:
            issue = issues.get(number)
            if issue is None:  # older than the 1000 listed
                issue = json.loads(gh(["issue", "view", str(number), "--json", fields], opts.repo))
            is_open = str(issue.get("state") or "").upper() == "OPEN"
            done = item["status"] in CLOSED
            why = ""
            if not done and not is_open:
                why = "the issue is closed but the item is %s" % item["status"]
            elif done and is_open and str(issue.get("stateReason") or "").upper() == "REOPENED":
                why = "the issue was reopened but the item is %s" % item["status"]
            if why:
                result["drift"].append({"item": iid, "issue": number, "why": why})
                lines.append("drift %s #%d: %s; a person decides which is right"
                             % (iid, number, why))
                continue
            if done and is_open and merged_status(runtime, shards, project, ref, iid) not in CLOSED:
                result["waiting"].append({"item": iid, "issue": number})
                lines.append("waiting %s #%d: %s here, but not on %s yet (merge, then git fetch)"
                             % (iid, number, item["status"], ref or "a default branch"))
                continue
            current = set(_names(issue.get("labels"), "name"))
            lower = set(n.lower() for n in current)
            wanted = wanted_labels(item)
            add = sorted(wanted - lower)
            remove = sorted(n for n in current if n.lower() in managed - wanted)
            if add or remove:
                if not opts.dry_run:
                    for name in add:
                        if name not in have:
                            gh(["label", "create", name, "--color", LABEL_COLOR,
                                "--description", "Set by Nuhut issues sync"], opts.repo)
                            have.add(name)
                    gh(["issue", "edit", str(number)]
                       + ["--add-label=" + n for n in add]
                       + ["--remove-label=" + n for n in remove], opts.repo)
                result["updated"].append({"item": iid, "issue": number, "add": add,
                                          "remove": remove})
                lines.append("%s %s #%d: %s" % (
                    "would label" if opts.dry_run else "labelled", iid, number,
                    " ".join(["+" + n for n in add] + ["-" + n for n in remove])))
            if done and is_open:
                if not opts.dry_run:
                    gh(["issue", "close", str(number), "--reason",
                        "completed" if item["status"] == "Done" else "not planned",
                        "--comment", "%s is %s in this repository's Nuhut backlog."
                        % (iid, item["status"])], opts.repo)
                result["closed"].append({"item": iid, "issue": number, "status": item["status"]})
                lines.append("%s #%d: %s is %s" % ("would close" if opts.dry_run else "closed",
                                                   number, iid, item["status"]))
            login = (people.get(runtime.person_key(item["owner"])) or {}).get("github")
            if login and not done and login not in [
                    n.lower() for n in _names(issue.get("assignees"), "login")]:
                if not opts.dry_run:
                    gh(["issue", "edit", str(number), "--add-assignee=" + login], opts.repo)
                result["updated"].append({"item": iid, "issue": number, "assignee": login})
                lines.append("%s %s #%d to %s" % ("would assign" if opts.dry_run else "assigned",
                                                  iid, number, login))
        except (GhError, ValueError) as exc:
            # One issue that fails (deleted, transferred, no permission) does not stop the rest.
            result["errors"].append({"item": iid, "issue": number, "error": str(exc)})
            sys.stderr.write("issues sync: %s #%d: %s\n" % (iid, number, exc))
    if not lines and not result["errors"]:
        lines.append("nothing to do: every linked issue matches its item")
    _report(opts, result, lines)
    return 1 if result["errors"] else 0
