"""NUHT-070 & NUHT-071: doctor reports manifest drift, blocked extensions, and charter/profile command disagreements."""

import hashlib
import json
import os
import shutil
import tempfile
import unittest

import _paths  # noqa: F401
import registry
import sdlc


CHARTER_BASE = """# Project charter — Test

## Commands

| Stage | Command |
| --- | --- |
| `checks.format` | absent |
| `checks.lint` | python3 validate.py |

## Risk defaults

| | |
| --- | --- |
| **Approvers** | owner |
| **Default branch** | main |
| **Staleness threshold** | 365 days |
| **Extensions allowed** | none |
"""


class DoctorChecksTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="nuhut-doc-")
        os.makedirs(os.path.join(self.tmp, "handbook", "project"), exist_ok=True)
        os.makedirs(os.path.join(self.tmp, ".ai-sdlc", "bin"), exist_ok=True)
        with open(os.path.join(self.tmp, "handbook", "project", "charter.md"), "w", encoding="utf-8") as fh:
            fh.write(CHARTER_BASE)
        with open(os.path.join(self.tmp, "package.json"), "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"scripts": {"format": "prettier --check ."}}))
        with open(os.path.join(self.tmp, ".ai-sdlc", "profile.json"), "w", encoding="utf-8") as fh:
            fh.write(json.dumps({
                "docs_dir": "handbook",
                "commands": {"format": "npm run format", "lint": "python3 validate.py"},
            }))
        kit_file = os.path.join(self.tmp, ".ai-sdlc", "bin", "sdlc.py")
        with open(kit_file, "w", encoding="utf-8") as fh:
            fh.write("# original\n")
        orig_hash = hashlib.sha256(b"# original\n").hexdigest()
        with open(os.path.join(self.tmp, ".ai-sdlc", "manifest.json"), "w", encoding="utf-8") as fh:
            json.dump({"kit_version": "6.0.0", "files": {".ai-sdlc/bin/sdlc.py": orig_hash}}, fh)
        # Edit the kit file after manifest recorded its hash.
        with open(kit_file, "w", encoding="utf-8") as fh:
            fh.write("# edited by hand\n")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_doctor_reports_manifest_drift(self):
        project = sdlc.Project(self.tmp)
        findings = sdlc.doctor(project, use_cache=False)
        hits = [f for f in findings if ".ai-sdlc/bin/sdlc.py" in f.get("where", "")
                and "upgrade" in f.get("message", "").lower()]
        self.assertTrue(hits, "expected manifest drift finding, got: %r" % findings)

    def test_doctor_reports_charter_absent_vs_profile_command(self):
        project = sdlc.Project(self.tmp)
        findings = sdlc.doctor(project, use_cache=False)
        hits = [f for f in findings if f.get("check") == "profile"
                and "format" in f.get("message", "")]
        self.assertTrue(hits, "expected profile/charter command disagreement for format, got: %r" % findings)

    def test_doctor_reports_blocked_extension_when_allowed_none(self):
        ext_dir = os.path.join(self.tmp, ".ai-sdlc", "local", "extensions", "my-ext")
        os.makedirs(ext_dir, exist_ok=True)
        with open(os.path.join(ext_dir, "nuhut-extension.json"), "w", encoding="utf-8") as fh:
            json.dump({
                "schema": 1,
                "id": "my-ext",
                "version": "1.0.0",
                "nuhut": ">=6.0.0,<7.0.0",
                "description": "test",
                "provides": {"hook_rules": [{"id": "r1", "file": "r1.py"}]},
            }, fh)
        with open(os.path.join(ext_dir, "r1.py"), "w", encoding="utf-8") as fh:
            fh.write("def evaluate(p, c, r):\n    return None\n")
        project = sdlc.Project(self.tmp)
        findings = sdlc.doctor(project, use_cache=False)
        hits = [f for f in findings if f.get("check") == "extensions"
                and "my-ext" in f.get("message", "")]
        self.assertTrue(hits, "expected blocked extension finding, got: %r" % findings)

    def test_doctor_enforcement_notices_existing_workflow(self):
        import subprocess
        subprocess.call(["git", "init", "-q", self.tmp])
        subprocess.call(["git", "remote", "add", "origin", "https://example.com/r.git"], cwd=self.tmp)
        wf_dir = os.path.join(self.tmp, ".github", "workflows")
        os.makedirs(wf_dir, exist_ok=True)
        with open(os.path.join(wf_dir, "build.yml"), "w", encoding="utf-8") as fh:
            fh.write("name: Build\non: [push]\n")
        project = sdlc.Project(self.tmp)
        findings = sdlc.doctor(project, use_cache=False)
        hits = [f for f in findings if f.get("check") == "enforcement"
                and "build.yml" in f.get("message", "") and "ci-check" in f.get("fix", "")]
        self.assertTrue(hits, "expected enforcement finding naming build.yml, got: %r" % findings)

    def test_registry_nuhut_range_error_names_builtin(self):
        with self.assertRaises(ValueError) as ctx:
            registry.version_ok("latest", "6.0.0")
        self.assertIn("builtin", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
