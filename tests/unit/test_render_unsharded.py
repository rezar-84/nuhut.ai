"""NUHT-068: render refuses on an unsharded install instead of rewriting from empty shards."""

import os
import tempfile
import unittest

import _paths  # noqa: F401
import sdlc
import shards


BACKLOG = """# Backlog

## Now

| ID | Task | Tier | Owner role | Depends on | Status |
| --- | --- | --- | --- | --- | --- |
| APP-001 | Existing row | 2 | software-engineer | | In progress |

## Done

| ID | Task | Tier | Owner role | Depends on | Status | Completed |
| --- | --- | --- | --- | --- | --- | --- |
"""

WORKLOG = """# Worklog

## APP-000 — Previous work

**Date:** 2026-11-01 **Tier:** 2
"""


class RenderUnshardedTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="nuhut-unsharded-")
        pdir = os.path.join(self.tmp, "handbook", "project")
        os.makedirs(pdir, exist_ok=True)
        with open(os.path.join(pdir, "backlog.md"), "w", encoding="utf-8") as fh:
            fh.write(BACKLOG)
        with open(os.path.join(pdir, "worklog.md"), "w", encoding="utf-8") as fh:
            fh.write(WORKLOG)
        with open(os.path.join(pdir, "charter.md"), "w", encoding="utf-8") as fh:
            fh.write("| **Work item prefix** | `APP` |\n")
        # Even if ledger/ exists from verify, there are no item or worklog shards.
        os.makedirs(os.path.join(pdir, "ledger"), exist_ok=True)
        self.project = sdlc.Project(self.tmp)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_render_check_reports_unsharded_and_in_sync(self):
        res = shards.render(self.project, check_only=True)
        self.assertTrue(res.get("unsharded"))
        self.assertTrue(res.get("in_sync"))
        self.assertEqual(res.get("drift"), [])

    def test_render_refuses_to_write_on_unsharded(self):
        res = shards.render(self.project, check_only=False)
        self.assertTrue(res.get("unsharded"))
        self.assertEqual(res.get("files"), [])
        with open(os.path.join(self.tmp, "handbook", "project", "backlog.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), BACKLOG)
        with open(os.path.join(self.tmp, "handbook", "project", "worklog.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), WORKLOG)

    def test_cmd_render_exits_nonzero_on_unsharded_write(self):
        class Opts:
            check = False
            json = False
        rc = sdlc._cmd_render(self.project, Opts(), None)
        self.assertNotEqual(rc, 0)
        Opts.check = True
        rc_check = sdlc._cmd_render(self.project, Opts(), None)
        self.assertEqual(rc_check, 0)


if __name__ == "__main__":
    unittest.main()
