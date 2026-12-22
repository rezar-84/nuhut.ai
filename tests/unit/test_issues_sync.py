"""NUHT-084: `issues sync`, and the Closes #N that PRs and finish commits carry."""

import argparse
import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import _paths
import dispatch
import sdlc
import shards

_SPEC = importlib.util.spec_from_file_location("nuhut_issues", os.path.join(
    _paths.ROOT, "optional", "extensions", "github-issues", "issues.py"))
issues = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(issues)

CHARTER = """# Project charter

| | |
| --- | --- |
| **Work item prefix** | `SYN` |
| **Default branch** | `main` |
"""


class FakeGitHub(object):
    """The gh calls sync makes, acting on an in-memory repository."""

    def __init__(self):
        self.issues, self.labels, self.writes, self.fail, self.unlisted = {}, set(), [], set(), set()

    def add(self, number, state="OPEN", reason="", labels=(), assignees=()):
        self.issues[number] = {"number": number, "state": state, "stateReason": reason,
                               "labels": [{"name": n} for n in labels],
                               "assignees": [{"login": n} for n in assignees]}
        self.labels.update(labels)

    def names(self, number):
        return sorted(l["name"] for l in self.issues[number]["labels"])

    def __call__(self, args, repo=None):
        verb = tuple(args[:2])
        if verb == ("issue", "list"):
            return json.dumps([i for n, i in self.issues.items() if n not in self.unlisted])
        if verb == ("label", "list"):
            return json.dumps([{"name": n} for n in sorted(self.labels)])
        if verb == ("issue", "view"):
            return json.dumps(self.issues[int(args[2])])
        self.writes.append(list(args))
        if verb == ("label", "create"):
            self.labels.add(args[2])
            return ""
        number = int(args[2])
        if number in self.fail:
            raise issues.GhError("gh issue failed (exit 1)")
        issue = self.issues[number]
        if verb == ("issue", "close"):
            issue.update(state="CLOSED", stateReason=args[args.index("--reason") + 1])
            return ""
        for arg in args[3:]:
            flag, value = arg.split("=", 1)
            if flag == "--add-label":
                if value not in self.labels:
                    raise issues.GhError("label not found: " + value)
                issue["labels"].append({"name": value})
            elif flag == "--remove-label":
                issue["labels"] = [l for l in issue["labels"] if l["name"] != value]
            elif flag == "--add-assignee":
                issue["assignees"].append({"login": value})
        return ""


class RepoCase(unittest.TestCase):
    """A temporary project and a fake gh; no tests of its own."""

    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix="nuhut-sync-")
        self.addCleanup(shutil.rmtree, self.repo, True)
        self.write("docs/project/charter.md", CHARTER)
        self.write("docs/project/people.json", json.dumps({"people": [
            {"handle": "sam", "name": "Sam", "roles": [], "github": "sam-gh"}]}))
        self.git("init", "-q", "-b", "main")
        self.gh = FakeGitHub()
        patcher = mock.patch.object(issues, "gh", self.gh)
        patcher.start()
        self.addCleanup(patcher.stop)

    def write(self, rel, text):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)

    def git(self, *args):
        subprocess.check_call(["git", "-c", "user.name=t", "-c", "user.email=t@t",
                               "-c", "commit.gpgsign=false"] + list(args), cwd=self.repo)

    def item(self, iid, issue=None, **fields):
        data = dict({"id": iid, "title": "t " + iid, "tier": "2", "status": "Ready"}, **fields)
        if issue:
            data["issue"] = issue
        shards.save_item(sdlc.Project(self.repo), data)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "records")

    def sync(self, *ids, **kw):
        opts = argparse.Namespace(ids=list(ids), repo=None, json=True, dry_run=kw.get("dry", False))
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = issues.cmd_sync(sdlc, sdlc.Project(self.repo), opts)
        return code, (json.loads(out.getvalue()) if out.getvalue() else None), err.getvalue()


class IssuesSyncTest(RepoCase):
    def test_labels_follow_the_item_and_others_stay(self):
        self.item("SYN-1", 1, status="In progress", tier="1")
        self.commit()
        self.gh.add(1, labels=["bug", "status:ready", "tier:2", "status:custom"])
        self.assertEqual(self.sync()[0], 0)
        self.assertEqual(self.gh.names(1), ["bug", "status:custom", "status:in-progress", "tier:1"])
        self.gh.writes = []
        self.assertEqual(self.sync()[1]["updated"], [])
        self.assertEqual(self.gh.writes, [], "a second sync writes nothing")

    def test_dry_run_writes_nothing(self):
        self.item("SYN-1", 1, status="Done", owner="sam")
        self.item("SYN-2", 2, owner="sam")
        self.commit()
        self.gh.add(1)
        self.gh.add(2)
        code, res, _ = self.sync(dry=True)
        self.assertEqual((code, self.gh.writes), (0, []))
        self.assertEqual([r["item"] for r in res["closed"]], ["SYN-1"])

    def test_closes_done_and_dropped_once_merged(self):
        self.item("SYN-1", 1, status="Done")
        self.item("SYN-2", 2, status="Dropped", dropped_reason="no")
        self.commit()
        self.gh.add(1)
        self.gh.add(2)
        self.assertEqual(self.sync()[0], 0)
        self.assertEqual([self.gh.issues[n]["stateReason"] for n in (1, 2)],
                         ["completed", "not planned"])

    def test_an_unmerged_branch_cannot_close_an_issue(self):
        self.item("SYN-1", 1)
        self.commit()
        self.git("checkout", "-q", "-b", "feat/x")
        self.item("SYN-1", 1, status="Done")
        self.commit()
        self.gh.add(1)
        code, res, _ = self.sync()
        self.assertEqual((code, self.gh.writes), (0, []))
        self.assertEqual(res["waiting"], [{"item": "SYN-1", "issue": 1}])

    def test_disagreement_is_reported_and_changes_nothing(self):
        self.item("SYN-1", 1)
        self.item("SYN-2", 2, status="Done")
        self.commit()
        self.gh.add(1, state="CLOSED", reason="COMPLETED")
        self.gh.add(2, reason="REOPENED")
        code, res, _ = self.sync()
        self.assertEqual((code, self.gh.writes), (0, []))
        self.assertEqual([d["item"] for d in res["drift"]], ["SYN-1", "SYN-2"])
        self.assertEqual(shards.load_item(sdlc.Project(self.repo), "SYN-1")["status"], "Ready")

    def test_owner_in_people_is_assigned_and_a_role_is_not(self):
        self.item("SYN-1", 1, owner="sam")
        self.item("SYN-2", 2, owner="qa")
        self.commit()
        self.gh.add(1, assignees=["someone"])
        self.gh.add(2)
        self.sync()
        self.assertEqual([a["login"] for a in self.gh.issues[1]["assignees"]], ["someone", "sam-gh"])
        self.assertEqual(self.gh.issues[2]["assignees"], [])

    def test_one_failure_does_not_stop_the_rest(self):
        self.item("SYN-1", 1)
        self.item("SYN-2", 2)
        self.commit()
        self.gh.add(1)
        self.gh.add(2)
        self.gh.fail.add(1)
        self.gh.unlisted.add(2)
        code, res, err = self.sync()
        self.assertEqual((code, [e["item"] for e in res["errors"]]), (1, ["SYN-1"]))
        self.assertIn("SYN-1 #1", err)
        self.assertIn("status:ready", self.gh.names(2))

    def test_an_unlinked_or_unknown_id_is_refused(self):
        self.item("SYN-1")
        self.assertEqual(self.sync("SYN-1")[0], 2)
        self.assertEqual(self.sync("SYN-404")[0], 2)

    def test_finish_commit_closes_the_issue_only_when_done(self):
        self.commit()
        for iid, issue, status, want in (("SYN-1", 7, "Done", True), ("SYN-2", 8, "Parked", False),
                                         ("SYN-3", None, "Done", False)):
            self.item(iid, issue, status=status)
            env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                   "GIT_COMMITTER_EMAIL": "t@t", "AI_SDLC_AGENT": "claude-code",
                   "AI_SDLC_MODEL": "m"}
            with mock.patch.dict(os.environ, env):
                sha, why = sdlc.commit_finish_records(sdlc.Project(self.repo), iid, status)
            self.assertTrue(sha, why)
            message = sdlc.Project(self.repo).git("log", "-1", "--format=%B")
            self.assertEqual("Closes: #" in message, want, message)
            self.assertIn(iid, json.dumps(sdlc.trailers(message), default=list))

    def test_pr_body_closes_the_linked_issue(self):
        done = mock.Mock(returncode=0, stdout=b"https://x/pull/1", stderr=b"")
        for item, want in (({"id": "SYN-1", "issue": 7}, True), ({"id": "SYN-1"}, False)):
            with mock.patch.object(dispatch.subprocess, "run", return_value=done) as run, \
                    mock.patch.object(dispatch.shutil, "which", return_value="gh"):
                dispatch._create_pr(mock.Mock(root=self.repo), "b", item, "note")
            self.assertEqual("Closes #7" in run.call_args[0][0][-1], want)


class IssuesPullNoteTest(RepoCase):
    """pull says why an issue whose title names an item was parked instead of linked."""

    def pull(self, dry):
        opts = argparse.Namespace(repo=None, json=True, dry_run=dry, state="open", limit=100,
                                  label=[])
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = issues.cmd_pull(sdlc, sdlc.Project(self.repo), opts)
        return code, json.loads(out.getvalue())

    def reported(self, number, title, login):
        self.gh.add(number)
        self.gh.issues[number].update(title=title, author={"login": login}, url="", labels=[])

    def test_a_trusted_author_links_and_others_get_a_note(self):
        self.item("SYN-1")
        self.commit()
        self.reported(5, "SYN-1: crash on save", "sam-gh")
        self.reported(6, "SYN-1: crash on save", "stranger")
        self.reported(7, "SYN-9: from another branch", "sam-gh")
        self.reported(8, "plain report", "stranger")
        code, res = self.pull(dry=True)
        self.assertEqual(code, 0)
        self.assertEqual(res["linked"], [{"issue": 5, "item": "SYN-1"}])
        notes = dict((c["issue"], c.get("note", "")) for c in res["created"])
        self.assertIn("may duplicate SYN-1", notes[6])
        self.assertIn("stranger", notes[6])
        self.assertIn("not in this checkout's backlog", notes[7])
        self.assertEqual(notes[8], "")

    def test_the_note_reaches_the_parked_item(self):
        self.item("SYN-1")
        self.commit()
        self.reported(6, "SYN-1: crash on save", "stranger")
        code, res = self.pull(dry=False)
        self.assertEqual(code, 0)
        saved = shards.merged_items(sdlc.Project(self.repo))[res["created"][0]["item"]]
        self.assertIn("may duplicate SYN-1", saved["park_reason"])
        self.assertEqual(saved["status"], "Parked")


if __name__ == "__main__":
    unittest.main()
