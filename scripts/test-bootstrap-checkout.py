#!/usr/bin/env python3
"""Exercise SessionStart checkout warnings against real local Git histories."""

import json
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import unittest


SCRIPT = Path(__file__).absolute().with_name("dockit-bootstrap-context.sh")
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
        self.config = root / "config"
        self.policy = self.config / "llm-dockit/init-policy"
        self.policy.parent.mkdir(parents=True)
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

    def bootstrap(self, mode="--human", **environment):
        result = subprocess.run(
            [SHELL, str(SCRIPT), mode, "--project", str(self.reader)],
            cwd=self.reader,
            env={**os.environ, "XDG_CONFIG_HOME": str(self.config), **environment},
            timeout=15, text=True, capture_output=True, check=True
        )
        return result.stdout

    def diagnostic(self, body, **environment):
        self.policy.write_text("#!/bin/sh\n" + body + "\n", encoding="utf-8")
        self.policy.chmod(0o700)
        begin = time.monotonic()
        text = json.loads(self.bootstrap("--json", **environment))["hookSpecificOutput"]["additionalContext"]
        self.assertLess(time.monotonic() - begin, 15)
        self.assertIn("LLM_START_HERE.md", text)
        self.assertIn("HANDOFF.md", text)
        return text

    def test_fast_success_and_rejection_without_timeout_binary(self):
        # A Windows command named timeout must not be trusted as GNU timeout.
        fake = self.config / "timeout"
        fake.write_text("#!/bin/sh\nexit 127\n")
        fake.chmod(0o700)
        env = dict(PATH=str(self.config) + os.pathsep + os.environ["PATH"])
        text = self.diagnostic(r"""printf '\033[33mOK\033[0m\r\n"\134foo"'""", **env)
        self.assertIn(r'Host intake diagnosis (exit 0): OK "\foo"', text)
        self.assertNotIn("\033", text)
        text = self.diagnostic("echo incomplete; exit 3", **env)
        self.assertIn("Host intake diagnosis (exit 3): incomplete", text)

    def test_hanging_policy_and_pipe_holder_are_bounded(self):
        for body in ("trap '' TERM; sleep 40", "sleep 40 & exit 0"):
            with self.subTest(body=body):
                text = self.diagnostic(body)
                self.assertIn("Adoption unknown", text)
                self.assertIn("--check-existing", text)
                self.assertNotIn("Resolve missing adoption", text)

    def test_noise_and_broken_policy_are_unknown(self):
        text = self.diagnostic("while :; do printf '%0800d' 1; done")
        self.assertIn("Adoption unknown", text)
        self.policy.chmod(0o600)
        self.assertIn("Adoption unknown", self.bootstrap())

    def test_relative_host_path_does_not_run_a_checkout_policy(self):
        for env in ({}, {"PATH": str(self.config) + os.pathsep + os.environ["PATH"]}):
            if env:
                fake = self.config / "python3"
                fake.write_text("#!/bin/sh\nexit 127\n")
                fake.chmod(0o700)
            text = self.diagnostic("touch relative-execution", XDG_CONFIG_HOME="../config", **env)
            self.assertIn("absolute trusted host", text)
            self.assertFalse((self.reader / "relative-execution").exists())

    def test_partial_coverage_and_shortened_diagnostic(self):
        probe = self.reader / "scripts/dockit-leftovers.py"
        probe.parent.mkdir()
        probe.write_text("""print('{"project":"demo", "git_coverage":"unknown"}')\n""")
        text = self.diagnostic("printf '%0900d' 1")
        self.assertIn("BACKLOG incomplete", text)
        self.assertIn("[truncated]", text)

    def test_manual_return_without_interpreter(self):
        fake = self.config / "python3"
        fake.write_text("#!/bin/sh\nexit 127\n")
        fake.chmod(0o700)
        text = self.diagnostic("echo should-not-run", PATH=str(self.config) + os.pathsep + os.environ["PATH"])
        self.assertIn("Adoption unknown", text)
        self.assertIn("CHECKOUT STATE unavailable", text)
        self.assertIn("--check-existing", text)
        self.assertNotIn("should-not-run", text)

    def test_backlog_keeps_drain_guidance(self):
        probe = self.reader / "scripts/dockit-leftovers.py"
        probe.parent.mkdir()
        probe.write_text("""print('{"project":"demo", "git_coverage":"complete", "worktrees":2}')\n""")
        text = self.diagnostic("echo OK")
        self.assertIn("BACKLOG demo@", text)
        self.assertIn("2 worktrees", text)
        self.assertIn("task-workspace drain", text)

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
