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

    def test_parse_verify_items_dedupes_and_splits(self):
        self.assertEqual(sdlc._parse_verify_items("MVR-1, MVR-2"), ["MVR-1", "MVR-2"])
        self.assertEqual(sdlc._parse_verify_items(["MVR-1", "MVR-2,MVR-1"]), ["MVR-1", "MVR-2"])
        self.assertEqual(sdlc._parse_verify_items(None), [])

    def test_multi_item_tier2_and_tier3_uses_fast_verify_and_writes_both_ledgers(self):
        with open(os.path.join(self.tmp, "a.py"), "w", encoding="utf-8") as fh:
            fh.write("a = 1\n")
        subprocess.run(["git", "add", "a.py"], cwd=self.tmp, check=True, env=self.env)
        subprocess.run(["git", "commit", "-qm", "feat(MVR-2): a\n\nWork-Item: MVR-2\nAgent: a\nModel: m"], cwd=self.tmp, check=True, env=self.env)
        with open(os.path.join(self.tmp, "b.py"), "w", encoding="utf-8") as fh:
            fh.write("b = 1\n")
        subprocess.run(["git", "add", "b.py"], cwd=self.tmp, check=True, env=self.env)
        subprocess.run(["git", "commit", "-qm", "docs(MVR-3): b\n\nWork-Item: MVR-3\nAgent: a\nModel: m"], cwd=self.tmp, check=True, env=self.env)

        with contextlib.redirect_stdout(io.StringIO()):
            rc = sdlc.main(["--root", self.tmp, "verify", "--item", "MVR-2,MVR-3", "--json"])
        self.assertEqual(rc, 0)
        proj = sdlc.Project(self.tmp)
        st2 = finish.verify_state(sdlc, proj, "MVR-2", sdlc.item_commits(proj, "MVR-2"), "2")
        st3 = finish.verify_state(sdlc, proj, "MVR-3", sdlc.item_commits(proj, "MVR-3"), "3")
        self.assertEqual(st2[0], "pass", str(st2))
        self.assertEqual(st3[0], "pass", str(st3))
        ledger_files = os.listdir(os.path.join(self.tmp, "handbook/project/ledger"))
        self.assertTrue(any("MVR-2" in f for f in ledger_files), str(ledger_files))
        self.assertTrue(any("MVR-3" in f for f in ledger_files), str(ledger_files))

    def test_mixed_tier1_and_tier2_forces_full_verify(self):
        with open(os.path.join(self.tmp, "c.py"), "w", encoding="utf-8") as fh:
            fh.write("c = 1\n")
        subprocess.run(["git", "add", "c.py"], cwd=self.tmp, check=True, env=self.env)
        subprocess.run(["git", "commit", "-qm", "feat(MVR-1): c\n\nWork-Item: MVR-1\nAgent: a\nModel: m"], cwd=self.tmp, check=True, env=self.env)

        with contextlib.redirect_stdout(io.StringIO()):
            rc = sdlc.main(["--root", self.tmp, "verify", "--item", "MVR-1", "--item", "MVR-2", "--json"])
        self.assertEqual(rc, 0)
        proj = sdlc.Project(self.tmp)
        st1 = finish.verify_state(sdlc, proj, "MVR-1", sdlc.item_commits(proj, "MVR-1"), "1")
        self.assertEqual(st1[0], "pass", str(st1))


if __name__ == "__main__":
    unittest.main()
