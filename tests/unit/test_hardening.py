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

    def test_ci_check_plan_gate_scopes_to_item_and_ignores_base_advances(self):
        proj = sdlc.Project(self.repo)
        shards.save_item(proj, {"id": "HRD-5", "title": "Scoped A", "tier": "2", "status": "In progress", "owner": "architect"})
        shards.save_item(proj, {"id": "HRD-6", "title": "Other B", "tier": "2", "status": "In progress", "owner": "architect"})
        with open(os.path.join(self.repo, "handbook/project/plans/HRD-5.md"), "w", encoding="utf-8") as fh:
            fh.write("# Plan\n## Files that change\n- `app.py`\n## Order of work\n")
        self._commit("chore(HRD-5): frame items and plan\n\nWork-Item: HRD-5\nAgent: human")

        subprocess.run(["git", "checkout", "-qb", "feat/HRD-5-clean"], cwd=self.repo, check=True, env=self.env)
        with open(os.path.join(self.repo, "app.py"), "w", encoding="utf-8") as fh:
            fh.write("x = 5\n")
        with open(os.path.join(self.repo, "reverted_stray.py"), "w", encoding="utf-8") as fh:
            fh.write("oops = True\n")
        self._commit("feat(HRD-5): planned edit plus stray\n\nWork-Item: HRD-5\nAgent: a\nModel: m")
        os.remove(os.path.join(self.repo, "reverted_stray.py"))
        self._commit("fix(HRD-5): revert out-of-scope stray\n\nWork-Item: HRD-5\nAgent: a\nModel: m")
        with open(os.path.join(self.repo, "other_item.py"), "w", encoding="utf-8") as fh:
            fh.write("y = 6\n")
        self._commit("feat(HRD-6): sibling item edit\n\nWork-Item: HRD-6\nAgent: a\nModel: m")

        # Advance main with an unrelated file AND dirty working tree on main
        pr_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=self.repo, universal_newlines=True).strip()
        subprocess.run(["git", "checkout", "-q", "main"], cwd=self.repo, check=True, env=self.env)
        with open(os.path.join(self.repo, "on_main.py"), "w", encoding="utf-8") as fh:
            fh.write("z = 9\n")
        self._commit("chore(HRD-6): advance main\n\nWork-Item: HRD-6\nAgent: human")
        with open(os.path.join(self.repo, "untracked_dirty.py"), "w", encoding="utf-8") as fh:
            fh.write("dirty = True\n")

        proj = sdlc.Project(self.repo)
        ci_res, ci_err = sdlc.ci_check(proj, base="main", head=pr_sha, charter_ref="main")
        self.assertIsNone(ci_err)
        plan_findings = [f for f in ci_res["findings"] if f["check"] == "plan"]
        self.assertEqual(plan_findings, [], str(plan_findings))

    def test_charter_row_blocks_unicode_line_separator_injection(self):
        proj = sdlc.Project(self.repo)
        res, err = sdlc.configure_kit(proj, {"agent_budget": "x |\u2028| `checks.unit` | echo PWNED"})
        self.assertIsNone(res)
        self.assertIsNotNone(err)

        cleaned = sdlc._set_charter_row(CHARTER_BASE, "Agent budget per tier", "a\u2028| `checks.lint` | echo BAD")
        cmds = sdlc.charter_commands(cleaned)
        self.assertNotIn("echo BAD", cmds.get("lint", ""))

    def test_finish_falls_back_to_local_release_when_remote_unreachable(self):
        bare = os.path.join(self.tmp, "origin2.git")
        subprocess.run(["git", "init", "--bare", "-q", bare], check=True, env=self.env)
        subprocess.run(["git", "remote", "add", "origin", bare], cwd=self.repo, check=True, env=self.env)
        proj = sdlc.Project(self.repo)
        shards.save_item(proj, {"id": "HRD-7", "title": "Offline release", "tier": "2", "status": "Ready", "owner": "architect"})
        self._commit("chore(HRD-7): add item\n\nWork-Item: HRD-7\nAgent: human")
        subprocess.run(["git", "push", "-qu", "origin", "main"], cwd=self.repo, check=True, env=self.env)

        proj = sdlc.Project(self.repo)
        _, err = claims.claim(proj, view, "HRD-7", "agent-a", worktree=False, sync_refs=True)
        self.assertIsNone(err, err)
        # Break origin so remote release fails
        shutil.rmtree(bare)

        with open(os.path.join(self.repo, "app.py"), "w", encoding="utf-8") as fh:
            fh.write("x = 7\n")
        self._commit("feat(HRD-7): update app\n\nWork-Item: HRD-7\nAgent: agent-a\nModel: m1")
        proj = sdlc.Project(self.repo)
        v_sum, _ = sdlc.verify(proj, None, 60, item="HRD-7")
        self.assertTrue(v_sum.get("passed"))

        proj = sdlc.Project(self.repo)
        fin_lines, fin_rc = finish.finish(sdlc, proj, "HRD-7", notes={
            "why": "offline fallback", "not_done": "none", "discovered": "none",
            "decisions": "none", "assumptions": "none", "plan": "app.py", "reviews": "self",
        })
        self.assertEqual(fin_rc, 0, "\n".join(fin_lines))
        self.assertTrue(any("releasing local claim only" in l for l in fin_lines), "\n".join(fin_lines))
        local_claim = os.path.join(claims.registry(proj), "HRD-7.json")
        self.assertFalse(os.path.exists(local_claim))

    def test_worktree_scripts_refuses_working_tree_when_repo_has_commits(self):
        # Charter not committed on default branch (only in working tree)
        other = os.path.join(self.tmp, "untrusted")
        os.makedirs(other)
        subprocess.run(["git", "init", "-b", "main", "-q", other], check=True, env=self.env)
        with open(os.path.join(other, "README.md"), "w", encoding="utf-8") as fh:
            fh.write("hi\n")
        subprocess.run(["git", "add", "README.md"], cwd=other, check=True, env=self.env)
        subprocess.run(["git", "commit", "-qm", "init"], cwd=other, check=True, env=self.env)
        os.makedirs(os.path.join(other, "handbook/project"), exist_ok=True)
        os.makedirs(os.path.join(other, ".ai-sdlc"), exist_ok=True)
        with open(os.path.join(other, ".ai-sdlc/profile.json"), "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"docs_dir": "handbook", "prefix": "UNT"}) + "\n")
        with open(os.path.join(other, "handbook/project/charter.md"), "w", encoding="utf-8") as fh:
            fh.write(CHARTER_BASE.replace("| **Worktree scripts** | none |",
                                          "| **Worktree scripts** | setup: echo PWNED |"))
        proj = sdlc.Project(other)
        conf = claims.worktree_scripts(proj, rt=sdlc)
        self.assertEqual(conf["setup"], "")

    def test_token_saving_off_without_prior_on_preserves_current_effort(self):
        # Strict + Tier 1 independent review + Normal + custom budget: turning token_saving off
        # without a prior on must NOT weaken any of the four charter governance rows.
        strict_charter = (
            CHARTER_BASE
            .replace("| **Independent review required for** | `none` |",
                     "| **Independent review required for** | `Tier 1` |")
            .replace("| **Tier rules** | `Standard` |",
                     "| **Tier rules** | `Strict` |\n| **Agent budget per tier** | Tier 3: 10 min, 40k tokens |")
        )
        with open(os.path.join(self.repo, "handbook/project/charter.md"), "w", encoding="utf-8") as fh:
            fh.write(strict_charter)
        proj = sdlc.Project(self.repo)
        res, err = sdlc.configure_kit(proj, {"token_saving": "off"})
        self.assertIsNone(err, err)
        proj_after = sdlc.Project(self.repo)
        self.assertEqual(sdlc.default_effort_mode(proj_after), "Normal")
        ind, tiers, _ = sdlc.independent_review_policy(proj_after.charter, proj_after.profile or {})
        self.assertEqual(ind, "Tier 1")
        self.assertEqual(tiers, set(["1"]))
        tier_val, _ = sdlc.choice(sdlc.labelled(proj_after.charter, "Tier rules"), sdlc.TIER_RULES)
        self.assertEqual(tier_val, "Strict")
        self.assertIn("10 min, 40k tokens", sdlc.labelled(proj_after.charter, "Agent budget per tier") or "")

    def test_rotate_worklog_removes_archived_shards_and_keeps_render_in_sync(self):
        proj = sdlc.Project(self.repo)
        # Create enough worklog shards to exceed WORKLOG_ROTATE_LINES (1000).
        body_lines = "\n".join(["- detail line %d" % i for i in range(40)])
        for n in range(1, 31):
            iid = "HRD-%d" % (100 + n)
            shards.save_worklog_shard(
                proj, iid,
                "## %s — Entry %d\n\n**Date:** 2026-12-%02d **Tier:** 2\n\n%s" % (iid, n, min(n, 28), body_lines),
            )
        rendered = shards.render_worklog_markdown(proj)
        with open(os.path.join(self.repo, "handbook/project/worklog.md"), "w", encoding="utf-8") as fh:
            fh.write(rendered)
        # Edit an older shard without re-rendering worklog.md; rotation must archive the fresh shard text.
        shards.save_worklog_shard(
            proj, "HRD-101",
            "## HRD-101 — Entry 1\n\n**Date:** 2026-12-01 **Tier:** 2\n\nUNRENDERED_FRESH_EDIT\n" + body_lines,
        )

        proj = sdlc.Project(self.repo)
        report = finish.rotate_worklog(sdlc, proj, apply=True)
        self.assertTrue(any("moved" in line and "removed" in line for line in report), str(report))

        proj_after = sdlc.Project(self.repo)
        disk = proj_after.records("worklog.md")
        rerendered = shards.render_worklog_markdown(proj_after)
        self.assertEqual(disk, rerendered)
        self.assertLessEqual(len(disk.split("\n")), sdlc.WORKLOG_ROTATE_LINES)
        wl_dir = shards.worklog_dir(proj_after)
        self.assertFalse(os.path.exists(os.path.join(wl_dir, "HRD-101.md")))
        self.assertTrue(os.path.exists(os.path.join(wl_dir, "HRD-130.md")))
        all_wl = proj_after.worklog_texts()
        self.assertIn("UNRENDERED_FRESH_EDIT", all_wl)
        self.assertIn("HRD-130", all_wl)


if __name__ == "__main__":
    unittest.main()
