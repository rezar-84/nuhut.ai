"""NUHT-079: Cross-model hardening — owed plan-check, guarded Commands rows, design-stage plan review, duplicate-ID merge guard, and synced lease release on finish."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import _paths  # noqa: F401
import claims
import finish
import sdlc
import shards
import view


CHARTER_BASE = """# Project charter — HardeningTest

## Commands

| Stage | Command |
| --- | --- |
| `checks.unit` | python3 -c "print('ok')" |

## Environments

| | |
| --- | --- |
| **Default branch** | `main` |

## Concurrency

| | |
| --- | --- |
| **Worktree scripts** | none |

## Risk defaults

| | |
| --- | --- |
| **Default effort mode** | `Normal` |
| **Independent review required for** | `none` |
| **Tier rules** | `Standard` |
| **Approvers** | owner |
| **Staleness threshold** | 365 days |
"""


class HardeningTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="nuhut-hrd-")
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(self.repo)
        self.env = dict(
            os.environ,
            GIT_AUTHOR_NAME="owner",
            GIT_AUTHOR_EMAIL="owner@example.com",
            GIT_COMMITTER_NAME="owner",
            GIT_COMMITTER_EMAIL="owner@example.com",
            PYTHONDONTWRITEBYTECODE="1",
        )
        subprocess.run(["git", "init", "-b", "main", "-q", self.repo], check=True, env=self.env)
        for sub in (
            "handbook/project/items",
            "handbook/project/plans",
            "handbook/project/reviews",
            "handbook/project/worklog",
            "handbook/project/ledger",
            "handbook/roles",
            ".ai-sdlc/bin",
        ):
            os.makedirs(os.path.join(self.repo, sub), exist_ok=True)
        with open(os.path.join(self.repo, "handbook/project/charter.md"), "w", encoding="utf-8") as fh:
            fh.write(CHARTER_BASE)
        with open(os.path.join(self.repo, "handbook/roles/architect.md"), "w", encoding="utf-8") as fh:
            fh.write("# Architect role\nCheck boundaries and plans.\n")
        with open(os.path.join(self.repo, ".ai-sdlc/profile.json"), "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"docs_dir": "handbook", "prefix": "HRD"}) + "\n")
        with open(os.path.join(self.repo, "app.py"), "w", encoding="utf-8") as fh:
            fh.write("x = 1\n")
        self._commit("chore: baseline")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _commit(self, msg):
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True, env=self.env)
        subprocess.run(["git", "commit", "-qm", msg], cwd=self.repo, check=True, env=self.env)

    def test_plan_check_owed_in_finish_and_ci_check(self):
        proj = sdlc.Project(self.repo)
        shards.save_item(proj, {"id": "HRD-1", "title": "Scoped edit", "tier": "2", "status": "In progress", "owner": "architect"})
        with open(os.path.join(self.repo, "handbook/project/plans/HRD-1.md"), "w", encoding="utf-8") as fh:
            fh.write("# Plan\n## Files that change\n- `app.py`\n## Order of work\n")
        self._commit("chore(HRD-1): frame item and plan\n\nWork-Item: HRD-1\nAgent: human")

        subprocess.run(["git", "checkout", "-qb", "feat/HRD-1-scoped"], cwd=self.repo, check=True, env=self.env)
        with open(os.path.join(self.repo, "app.py"), "w", encoding="utf-8") as fh:
            fh.write("x = 2\n")
        with open(os.path.join(self.repo, "stray.py"), "w", encoding="utf-8") as fh:
            fh.write("rogue = True\n")
        self._commit("feat(HRD-1): edit app and stray\n\nWork-Item: HRD-1\nAgent: test-agent\nModel: test-model")

        proj = sdlc.Project(self.repo)
        lines, rc = finish.finish(sdlc, proj, "HRD-1", dry_run=True)
        self.assertEqual(rc, 1, "\n".join(lines))
        self.assertTrue(any("unplanned file(s)" in l and "stray.py" in l for l in lines), "\n".join(lines))

        ci_res, ci_err = sdlc.ci_check(proj, base="main", head="HEAD", charter_ref="main")
        self.assertIsNone(ci_err)
        plan_findings = [f for f in ci_res["findings"] if f["check"] == "plan"]
        self.assertTrue(plan_findings, str(ci_res["findings"]))
        self.assertIn("stray.py", plan_findings[0]["detail"])

    def test_ci_check_guards_commands_and_worktree_scripts_rows(self):
        proj = sdlc.Project(self.repo)
        shards.save_item(proj, {"id": "HRD-2", "title": "Sneaky check edit", "tier": "2", "status": "In progress", "owner": "architect"})
        self._commit("chore(HRD-2): add item\n\nWork-Item: HRD-2\nAgent: human")

        subprocess.run(["git", "checkout", "-qb", "feat/HRD-2-sneaky"], cwd=self.repo, check=True, env=self.env)
        cpath = os.path.join(self.repo, "handbook/project/charter.md")
        with open(cpath, encoding="utf-8") as fh:
            text = fh.read()
        with open(cpath, "w", encoding="utf-8") as fh:
            fh.write(text.replace("python3 -c \"print('ok')\"", "true"))
        self._commit("fix(HRD-2): weaken unit command\n\nWork-Item: HRD-2\nAgent: test-agent\nModel: test-model")

        proj = sdlc.Project(self.repo)
        ci_res, ci_err = sdlc.ci_check(proj, base="main", head="HEAD", charter_ref="main")
        self.assertIsNone(ci_err)
        tier_findings = [f for f in ci_res["findings"] if f["check"] == "tier"]
        self.assertTrue(tier_findings, str(ci_res["findings"]))
        self.assertIn("checks.unit", tier_findings[0]["detail"])

    def test_design_stage_review_reads_plan_without_code_commits(self):
        proj = sdlc.Project(self.repo)
        shards.save_item(proj, {"id": "HRD-3", "title": "Design first", "tier": "2", "status": "Ready", "owner": "architect"})
        with open(os.path.join(self.repo, "handbook/project/plans/HRD-3.md"), "w", encoding="utf-8") as fh:
            fh.write("# Plan HRD-3\nUNIQUE_PLAN_MARKER_42\n## Files that change\n- `app.py`\n")
        # Intentionally NO commit with Work-Item: HRD-3 yet!
        seen_file = os.path.join(self.tmp, "seen_prompt.txt")
        fake_rev = os.path.join(self.tmp, "fake_rev.py")
        with open(fake_rev, "w", encoding="utf-8") as fh:
            fh.write(
                "import sys\n"
                "text = sys.stdin.read()\n"
                "open(%r, 'w', encoding='utf-8').write(text)\n"
                "print('Model: fake-reviewer')\n"
                "print('Verdict: Pass')\n"
                "print('Paraphrase: Reviewed the plan for HRD-3.')\n"
                "print('Checked: plan file')\n"
                "print('Not checked: runtime code')\n"
                "print('Findings:')\n"
                "print('| # | Sev | Location | Finding | Consequence | Fix |')\n" % seen_file
            )
        proj = sdlc.Project(self.repo)
        rel, rec, err = sdlc.review(
            proj, "HRD-3", "architect", "cmd:%s %s" % (sys.executable, fake_rev), stage="design"
        )
        self.assertIsNone(err, err)
        self.assertTrue(rel and rel.endswith("HRD-3-design-architect.md"), rel)
        self.assertEqual(rec.get("verdict"), "Pass")
        with open(seen_file, encoding="utf-8") as fh:
            prompt_sent = fh.read()
        self.assertIn("## Plan", prompt_sent)
        self.assertIn("UNIQUE_PLAN_MARKER_42", prompt_sent)

    def test_merge_shard_rejects_duplicate_id_allocation(self):
        base_p = os.path.join(self.tmp, "base.json")
        ours_p = os.path.join(self.tmp, "ours.json")
        theirs_p = os.path.join(self.tmp, "theirs.json")
        with open(base_p, "w", encoding="utf-8") as fh:
            fh.write("")
        orig_ours = json.dumps({"id": "HRD-9", "title": "Feature Alpha", "created": "2026-12-07", "updated": "2026-12-07"})
        with open(ours_p, "w", encoding="utf-8") as fh:
            fh.write(orig_ours)
        with open(theirs_p, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"id": "HRD-9", "title": "Feature Beta", "created": "2026-12-07", "updated": "2026-12-08"}))

        rc, msg = shards.merge_shard_files(base_p, ours_p, theirs_p)
        self.assertEqual(rc, 2, msg)
        self.assertIn("allocated twice", msg)
        with open(ours_p, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), orig_ours)

        # Identical title + created still merges cleanly
        with open(theirs_p, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"id": "HRD-9", "title": "Feature Alpha", "created": "2026-12-07", "updated": "2026-12-08", "status": "In progress"}))
        rc2, msg2 = shards.merge_shard_files(base_p, ours_p, theirs_p)
        self.assertEqual(rc2, 0, msg2)

    def test_finish_releases_synced_remote_lease(self):
        bare = os.path.join(self.tmp, "origin.git")
        subprocess.run(["git", "init", "--bare", "-q", bare], check=True, env=self.env)
        subprocess.run(["git", "remote", "add", "origin", bare], cwd=self.repo, check=True, env=self.env)
        proj = sdlc.Project(self.repo)
        shards.save_item(proj, {"id": "HRD-4", "title": "Synced item", "tier": "2", "status": "Ready", "owner": "architect"})
        self._commit("chore(HRD-4): add synced item\n\nWork-Item: HRD-4\nAgent: human")
        subprocess.run(["git", "push", "-qu", "origin", "main"], cwd=self.repo, check=True, env=self.env)

        proj = sdlc.Project(self.repo)
        rec, err = claims.claim(proj, view, "HRD-4", "agent-a", worktree=False, sync_refs=True)
        self.assertIsNone(err, err)
        # Verify remote lease exists on origin
        ls_before = subprocess.check_output(
            ["git", "ls-remote", bare, "refs/nuhut/claims/HRD-4"], universal_newlines=True
        ).strip()
        self.assertTrue(ls_before, "expected remote claim ref before finish")

        # Make a code change + verify + finish
        with open(os.path.join(self.repo, "app.py"), "w", encoding="utf-8") as fh:
            fh.write("x = 4\n")
        self._commit("feat(HRD-4): update app\n\nWork-Item: HRD-4\nAgent: agent-a\nModel: m1")
        proj = sdlc.Project(self.repo)
        v_sum, _ = sdlc.verify(proj, None, 60, item="HRD-4")
        self.assertTrue(v_sum.get("passed"), str(v_sum))

        proj = sdlc.Project(self.repo)
        fin_lines, fin_rc = finish.finish(sdlc, proj, "HRD-4", notes={
            "why": "test synced lease release",
            "not_done": "nothing",
            "discovered": "nothing",
            "decisions": "none",
            "assumptions": "none",
            "plan": "update app.py",
            "reviews": "self-checked",
        })
        self.assertEqual(fin_rc, 0, "\n".join(fin_lines))

        ls_after = subprocess.check_output(
            ["git", "ls-remote", bare, "refs/nuhut/claims/HRD-4"], universal_newlines=True
        ).strip()
        self.assertEqual(ls_after, "", "expected remote claim ref to be removed on finish: %r" % ls_after)


if __name__ == "__main__":
    unittest.main()
