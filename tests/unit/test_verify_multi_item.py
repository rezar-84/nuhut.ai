"""NUHT-080: Multi-item verify --item ID1,ID2 writes per-item ledgers and enforces the strictest tier."""

import contextlib
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest

import _paths  # noqa: F401
import finish
import sdlc
import shards


CHARTER_BASE = """# Project charter — MultiVerifyTest

## Commands

| Stage | Command |
| --- | --- |
| `checks.lint` | python3 -c "print('lint ok')" |
| `checks.unit` | python3 -c "print('unit ok')" |
| `checks.integration` | python3 -c "print('integration ok')" |

## Environments

| | |
| --- | --- |
| **Default branch** | `main` |

## Risk defaults

| | |
| --- | --- |
| **Default effort mode** | `Lean` |
| **Independent review required for** | `none` |
| **Tier rules** | `Standard` |
| **Verify at finish** | `fast: lint, unit` |
| **Approvers** | owner |
| **Staleness threshold** | 365 days |
"""


class MultiItemVerifyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="nuhut-mver-")
        self.env = dict(
            os.environ,
            GIT_AUTHOR_NAME="owner",
            GIT_AUTHOR_EMAIL="owner@example.com",
            GIT_COMMITTER_NAME="owner",
            GIT_COMMITTER_EMAIL="owner@example.com",
            PYTHONDONTWRITEBYTECODE="1",
        )
        subprocess.run(["git", "init", "-b", "main", "-q", self.tmp], check=True, env=self.env)
        for sub in ("handbook/project/items", "handbook/project/ledger", ".ai-sdlc/bin"):
            os.makedirs(os.path.join(self.tmp, sub), exist_ok=True)
        with open(os.path.join(self.tmp, "handbook/project/charter.md"), "w", encoding="utf-8") as fh:
            fh.write(CHARTER_BASE)
        with open(os.path.join(self.tmp, ".ai-sdlc/profile.json"), "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"docs_dir": "handbook", "prefix": "MVR"}) + "\n")
        proj = sdlc.Project(self.tmp)
        shards.save_item(proj, {"id": "MVR-1", "title": "Tier 1 item", "tier": "1", "status": "In progress", "owner": "architect"})
        shards.save_item(proj, {"id": "MVR-2", "title": "Tier 2 item", "tier": "2", "status": "In progress", "owner": "architect"})
        shards.save_item(proj, {"id": "MVR-3", "title": "Tier 3 item", "tier": "3", "status": "In progress", "owner": "architect"})
        subprocess.run(["git", "add", "-A"], cwd=self.tmp, check=True, env=self.env)
        subprocess.run(["git", "commit", "-qm", "chore: baseline"], cwd=self.tmp, check=True, env=self.env)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run_verify(self, args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = sdlc.main(["--root", self.tmp, "verify"] + args)
        return rc, json.loads(buf.getvalue())

    def test_parse_verify_items_dedupes_and_splits(self):
        self.assertEqual(sdlc._parse_verify_items("MVR-1, MVR-2"), ["MVR-1", "MVR-2"])
        self.assertEqual(sdlc._parse_verify_items(["MVR-1", "MVR-2,MVR-1"]), ["MVR-1", "MVR-2"])
        self.assertEqual(sdlc._parse_verify_items(None), [])

    def test_empty_item_flag_is_rejected(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as ctx:
                sdlc.main(["--root", self.tmp, "verify", "--item", ",", "--json"])
        self.assertEqual(ctx.exception.code, 2)

    def test_single_item_sets_both_item_and_items_keys(self):
        rc, summary = self._run_verify(["--item", "MVR-2", "--json"])
        self.assertEqual(rc, 0)
        self.assertEqual(summary.get("item"), "MVR-2")
        self.assertEqual(summary.get("items"), ["MVR-2"])
        self.assertEqual(summary.get("mode"), "fast")

    def test_multi_item_tier2_and_tier3_uses_fast_verify_and_writes_both_ledgers(self):
        with open(os.path.join(self.tmp, "a.py"), "w", encoding="utf-8") as fh:
            fh.write("a = 1\n")
        subprocess.run(["git", "add", "a.py"], cwd=self.tmp, check=True, env=self.env)
        subprocess.run(["git", "commit", "-qm", "feat(MVR-2): a\n\nWork-Item: MVR-2\nAgent: a\nModel: m"], cwd=self.tmp, check=True, env=self.env)
        with open(os.path.join(self.tmp, "b.py"), "w", encoding="utf-8") as fh:
            fh.write("b = 1\n")
        subprocess.run(["git", "add", "b.py"], cwd=self.tmp, check=True, env=self.env)
        subprocess.run(["git", "commit", "-qm", "docs(MVR-3): b\n\nWork-Item: MVR-3\nAgent: a\nModel: m"], cwd=self.tmp, check=True, env=self.env)

        rc, summary = self._run_verify(["--item", "MVR-2,MVR-3", "--json"])
        self.assertEqual(rc, 0)
        self.assertEqual(summary.get("mode"), "fast")
        self.assertEqual(summary.get("items"), ["MVR-2", "MVR-3"])
        self.assertNotIn("item", summary)
        stages = {s["stage"]: s["result"] for s in summary["stages"]}
        self.assertTrue(stages["integration"].startswith("Not run"), str(stages))

        proj = sdlc.Project(self.tmp)
        st2 = finish.verify_state(sdlc, proj, "MVR-2", sdlc.item_commits(proj, "MVR-2"), "2")
        st3 = finish.verify_state(sdlc, proj, "MVR-3", sdlc.item_commits(proj, "MVR-3"), "3")
        self.assertEqual(st2[0], "pass", str(st2))
        self.assertEqual(st3[0], "pass", str(st3))
        rows = sdlc.ledger(proj)
        mvr2_rows = [r for r in rows if r.get("item") == "MVR-2"]
        mvr3_rows = [r for r in rows if r.get("item") == "MVR-3"]
        self.assertTrue(mvr2_rows and all(r.get("mode") == "fast" for r in mvr2_rows))
        self.assertTrue(mvr3_rows and all(r.get("mode") == "fast" for r in mvr3_rows))

    def test_mixed_tier1_and_tier2_forces_full_verify(self):
        with open(os.path.join(self.tmp, "c.py"), "w", encoding="utf-8") as fh:
            fh.write("c = 1\n")
        subprocess.run(["git", "add", "c.py"], cwd=self.tmp, check=True, env=self.env)
        subprocess.run(["git", "commit", "-qm", "feat(MVR-1): c\n\nWork-Item: MVR-1\nAgent: a\nModel: m"], cwd=self.tmp, check=True, env=self.env)
        with open(os.path.join(self.tmp, "d.py"), "w", encoding="utf-8") as fh:
            fh.write("d = 1\n")
        subprocess.run(["git", "add", "d.py"], cwd=self.tmp, check=True, env=self.env)
        subprocess.run(["git", "commit", "-qm", "feat(MVR-2): d\n\nWork-Item: MVR-2\nAgent: a\nModel: m"], cwd=self.tmp, check=True, env=self.env)

        rc, summary = self._run_verify(["--item", "MVR-1", "--item", "MVR-2", "--json"])
        self.assertEqual(rc, 0)
        self.assertNotIn("mode", summary)
        self.assertEqual(summary.get("items"), ["MVR-1", "MVR-2"])
        stages = {s["stage"]: s["result"] for s in summary["stages"]}
        self.assertEqual(stages["integration"], "Verified: pass")

        proj = sdlc.Project(self.tmp)
        st1 = finish.verify_state(sdlc, proj, "MVR-1", sdlc.item_commits(proj, "MVR-1"), "1")
        st2 = finish.verify_state(sdlc, proj, "MVR-2", sdlc.item_commits(proj, "MVR-2"), "2")
        self.assertEqual(st1[0], "pass", str(st1))
        self.assertEqual(st2[0], "pass", str(st2))

    def test_unknown_item_id_forces_full_verify(self):
        rc, summary = self._run_verify(["--item", "MVR-2,MVR-999", "--json"])
        self.assertEqual(rc, 0)
        self.assertNotIn("mode", summary)
        stages = {s["stage"]: s["result"] for s in summary["stages"]}
        self.assertEqual(stages["integration"], "Verified: pass")

    def test_backfill_ledger_expands_multi_item_summary(self):
        rc, summary = self._run_verify(["--item", "MVR-2,MVR-3", "--json"])
        self.assertEqual(rc, 0)
        ledger_dir = os.path.join(self.tmp, "handbook/project/ledger")
        for fn in os.listdir(ledger_dir):
            os.remove(os.path.join(ledger_dir, fn))
        proj = sdlc.Project(self.tmp)
        finish.link_evidence(sdlc, proj, apply=True)
        items_recorded = sorted(set(r.get("item") for r in sdlc.ledger(proj)))
        self.assertEqual(items_recorded, ["MVR-2", "MVR-3"])


if __name__ == "__main__":
    unittest.main()
