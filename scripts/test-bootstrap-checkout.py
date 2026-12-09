#!/usr/bin/env python3
"""Exercise SessionStart checkout warnings against real local Git histories."""

import json
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("dockit-bootstrap-context.sh")
SHELL = os.environ.get("DOCKIT_TEST_SH") or shutil.which("sh")


def git(*args, cwd=None):
    result = subprocess.run(
        ["git", *args], cwd=cwd, text=True, capture_output=True, check=True
    )
    return result.stdout.strip()


@unittest.skipUnless(SHELL, "POSIX sh is required for the bootstrap script")
class CheckoutStateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.remote = root / "remote.git"
        self.writer = root / "writer"
        self.reader = root / "reader"
        git("init", "--bare", str(self.remote))
        git("clone", str(self.remote), str(self.writer))
        for key, value in (("user.name", "DocKit Test"), ("user.email", "test@example.invalid")):
            git("config", key, value, cwd=self.writer)
        (self.writer / "LLM_START_HERE.md").write_text(
            "Recommended reading order:\n1. LLM_START_HERE.md\n\n", encoding="utf-8"
        )
        git("add", "LLM_START_HERE.md", cwd=self.writer)
        git("commit", "-m", "initial", cwd=self.writer)
        git("push", "-u", "origin", "HEAD:main", cwd=self.writer)
        git("-C", str(self.remote), "symbolic-ref", "HEAD", "refs/heads/main")
        git("clone", str(self.remote), str(self.reader))
        for key, value in (("user.name", "DocKit Test"), ("user.email", "test@example.invalid")):
            git("config", key, value, cwd=self.reader)

    def bootstrap(self, mode="--human"):
        result = subprocess.run(
            [SHELL, str(SCRIPT), mode, "--project", str(self.reader)],
            text=True, capture_output=True, check=True
        )
        return result.stdout

    def test_clean_behind_and_dirty_without_fetch_or_worktree_write(self):
        index = self.reader / ".git" / "index"
        index_hash = hashlib.sha256(index.read_bytes()).digest()
        tracked = self.reader / "LLM_START_HERE.md"
        stamp = tracked.stat()
        os.utime(tracked, (stamp.st_atime, stamp.st_mtime + 2))
        self.assertNotIn("CHECKOUT STATE", self.bootstrap())
        self.assertEqual(index_hash, hashlib.sha256(index.read_bytes()).digest())
        (self.writer / "new.txt").write_text("published\n", encoding="utf-8")
        git("add", "new.txt", cwd=self.writer)
        git("commit", "-m", "next", cwd=self.writer)
        git("push", "origin", "HEAD:main", cwd=self.writer)
        git("fetch", "origin", cwd=self.reader)
        remote_before = git("rev-parse", "origin/main", cwd=self.reader)

        text = self.bootstrap()
        self.assertIn("1 behind and 0 ahead of origin/main", text)
        self.assertIn("tracked files unchanged", text)
        self.assertEqual(remote_before, git("rev-parse", "origin/main", cwd=self.reader))
        self.assertEqual("", git("status", "--porcelain", cwd=self.reader))

        (self.reader / "LLM_START_HERE.md").write_text("local edit\n", encoding="utf-8")
        status_before = git("status", "--porcelain", cwd=self.reader)
        text = self.bootstrap()
        self.assertIn("tracked files modified", text)
        self.assertEqual(status_before, git("status", "--porcelain", cwd=self.reader))
        encoded = self.bootstrap("--json")
        self.assertIn("CHECKOUT STATE", json.loads(encoded)["hookSpecificOutput"]["additionalContext"])

    def test_unpublished_local_commit_warns(self):
        (self.reader / "local.txt").write_text("unpublished\n", encoding="utf-8")
        git("add", "local.txt", cwd=self.reader)
        git("commit", "-m", "local", cwd=self.reader)
        text = self.bootstrap()
        self.assertIn("0 behind and 1 ahead of origin/main", text)

    def test_detached_and_no_upstream_warn(self):
        git("checkout", "--detach", cwd=self.reader)
        self.assertIn("branch (detached)", self.bootstrap())
        git("checkout", "-b", "local-only", cwd=self.reader)
        self.assertIn("unconfigured-upstream", self.bootstrap())


if __name__ == "__main__":
    unittest.main()
