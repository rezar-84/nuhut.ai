"""NUHT-075: runner capability labels (requires on items, --label on parallel/dispatch)."""

import json
import os
import shutil
import tempfile
import unittest

import _paths  # noqa: F401
import claims
import dispatch
import sdlc
import shards
import view


class RunnerLabelsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="nuhut-labels-")
        os.makedirs(os.path.join(self.tmp, "docs", "project"), exist_ok=True)
        with open(os.path.join(self.tmp, "docs", "project", "charter.md"), "w", encoding="utf-8") as fh:
            fh.write("| **Work item prefix** | `LBL` |\n")
        self.project = sdlc.Project(self.tmp)
        shards.save_item(self.project, {
            "id": "LBL-001", "title": "Mac build", "tier": "2", "status": "Ready",
            "touch": "src/mac.py", "requires": "macos,codesign",
        })
        shards.save_item(self.project, {
            "id": "LBL-002", "title": "Linux test", "tier": "2", "status": "Ready",
            "touch": "src/linux.py", "requires": ["linux"],
        })
        shards.save_item(self.project, {
            "id": "LBL-003", "title": "Any host", "tier": "2", "status": "Ready",
            "touch": "src/any.py",
        })
        shards.render(self.project)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_requires_normalized_lowercase_and_deduped(self):
        loaded = shards.load_items(self.project)
        self.assertEqual(loaded["LBL-001"]["requires"], ["macos", "codesign"])
        self.assertEqual(loaded["LBL-002"]["requires"], ["linux"])
        self.assertEqual(loaded["LBL-003"]["requires"], [])

    def test_parallel_without_label_schedules_all(self):
        par = claims.parallel(self.project, sdlc, view)
        scheduled = [iid for grp in par["groups"] for iid in grp]
        self.assertEqual(set(scheduled), {"LBL-001", "LBL-002", "LBL-003"})
        self.assertEqual(par["unmatched_labels"], [])

    def test_parallel_with_label_filters_unmatched(self):
        par = claims.parallel(self.project, sdlc, view, labels=["linux", "docker"])
        scheduled = [iid for grp in par["groups"] for iid in grp]
        self.assertEqual(set(scheduled), {"LBL-002", "LBL-003"})
        self.assertEqual([x["id"] for x in par["unmatched_labels"]], ["LBL-001"])

    def test_dispatch_preview_respects_labels(self):
        preview = dispatch.select_waves_preview(
            sdlc, self.project, claims, view, {"2", "3"}, workers=4, max_items=0,
            labels=["macos"],
        )
        # Only LBL-003 has no requirements; LBL-001 also needs codesign, LBL-002 needs linux.
        scheduled = [iid for wave in preview["waves"] for iid in wave]
        self.assertEqual(scheduled, ["LBL-003"])


if __name__ == "__main__":
    unittest.main()
