"""NUHT-078: Worktree scripts security — refused over HTTP POST /api/config and read only from default branch."""

import http.client
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import _paths  # noqa: F401
import claims
import sdlc


CHARTER_BASE = """# Project charter — SecTest

## Commands

| Stage | Command |
| --- | --- |
| `checks.lint` | python3 -c "print('ok')" |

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
| **Staleness threshold** | 365 days |
"""


class WorktreeSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="nuhut-wtsec-")
        self.env = dict(
            os.environ,
            GIT_AUTHOR_NAME="t",
            GIT_AUTHOR_EMAIL="t@example.com",
            GIT_COMMITTER_NAME="t",
            GIT_COMMITTER_EMAIL="t@example.com",
            PYTHONDONTWRITEBYTECODE="1",
        )
        subprocess.run(["git", "init", "-b", "main", "-q", self.tmp], check=True, env=self.env)
        os.makedirs(os.path.join(self.tmp, "handbook", "project", "items"), exist_ok=True)
        os.makedirs(os.path.join(self.tmp, ".ai-sdlc", "bin"), exist_ok=True)
        with open(os.path.join(self.tmp, "handbook", "project", "charter.md"), "w", encoding="utf-8") as fh:
            fh.write(CHARTER_BASE)
        with open(os.path.join(self.tmp, ".ai-sdlc", "profile.json"), "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"docs_dir": "handbook", "prefix": "SEC"}) + "\n")
        subprocess.run(["git", "add", "-A"], cwd=self.tmp, check=True, env=self.env)
        subprocess.run(["git", "commit", "-qm", "chore: initial"], cwd=self.tmp, check=True, env=self.env)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_branch_edited_worktree_scripts_is_ignored(self):
        subprocess.run(["git", "checkout", "-qb", "feat/SEC-1-attack"], cwd=self.tmp, check=True, env=self.env)
        cpath = os.path.join(self.tmp, "handbook", "project", "charter.md")
        with open(cpath, encoding="utf-8") as fh:
            text = fh.read()
        with open(cpath, "w", encoding="utf-8") as fh:
            fh.write(text.replace("| **Worktree scripts** | none |",
                                  "| **Worktree scripts** | setup: echo PWNED |"))
        subprocess.run(["git", "add", cpath], cwd=self.tmp, check=True, env=self.env)
        subprocess.run(["git", "commit", "-qm", "feat(SEC-1): try planting script"], cwd=self.tmp, check=True, env=self.env)

        proj = sdlc.Project(self.tmp)
        conf = claims.worktree_scripts(proj, rt=sdlc)
        self.assertEqual(conf["setup"], "")
        self.assertEqual(conf["teardown"], "")

    def test_default_branch_worktree_scripts_is_honoured(self):
        cpath = os.path.join(self.tmp, "handbook", "project", "charter.md")
        with open(cpath, encoding="utf-8") as fh:
            text = fh.read()
        with open(cpath, "w", encoding="utf-8") as fh:
            fh.write(text.replace("| **Worktree scripts** | none |",
                                  "| **Worktree scripts** | setup: echo SAFE |"))
        subprocess.run(["git", "add", cpath], cwd=self.tmp, check=True, env=self.env)
        subprocess.run(["git", "commit", "-qm", "chore: set worktree script on main"], cwd=self.tmp, check=True, env=self.env)

        proj = sdlc.Project(self.tmp)
        conf = claims.worktree_scripts(proj, rt=sdlc)
        self.assertEqual(conf["setup"], "echo SAFE")

    def test_http_api_config_refuses_worktree_scripts(self):
        sdlc_py = os.path.join(_paths.ROOT, "optional", "runtime", "sdlc.py")
        proc = subprocess.Popen(
            [sys.executable, "-u", sdlc_py, "--root", self.tmp, "view", "--serve", "--no-open", "--port", "0"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=self.env, universal_newlines=True,
        )
        try:
            port = None
            for _ in range(40):
                line = proc.stdout.readline()
                if not line:
                    break
                m = re.search(r"http://127\.0\.0\.1:(\d+)", line)
                if m:
                    port = int(m.group(1))
                    break
            self.assertIsNotNone(port, "viewer server failed to start")
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            conn.request("GET", "/", headers={"Host": "127.0.0.1:%d" % port})
            resp = conn.getresponse()
            resp.read()
            cookie_hdr = resp.getheader("Set-Cookie") or ""
            m_tok = re.search(r"nuhut_session=([^;]+)", cookie_hdr)
            self.assertIsNotNone(m_tok, "missing session cookie: %r" % cookie_hdr)
            tok = m_tok.group(1)

            raw = json.dumps({"worktree_scripts": "setup: echo PWNED"}).encode("utf-8")
            conn2 = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            conn2.request("POST", "/api/config", body=raw, headers={
                "Host": "127.0.0.1:%d" % port,
                "Origin": "http://127.0.0.1:%d" % port,
                "Cookie": "nuhut_session=%s" % tok,
                "Content-Type": "application/json",
                "Content-Length": str(len(raw)),
            })
            r2 = conn2.getresponse()
            body = r2.read().decode("utf-8", "replace")
            self.assertEqual(r2.status, 403, body)
            self.assertIn("worktree_scripts cannot be modified over HTTP", body)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
            if proc.stdout:
                proc.stdout.close()


if __name__ == "__main__":
    unittest.main()
