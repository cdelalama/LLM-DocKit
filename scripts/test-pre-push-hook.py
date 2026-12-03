#!/usr/bin/env python3
"""Exercise the installed hook through real local Git pushes."""

from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parent
SH = shutil.which("sh") or r"C:\Program Files\Git\bin\sh.exe"


def run(*args, cwd=None, check=True):
    result = subprocess.run(args, cwd=cwd, text=True, capture_output=True)
    if check and result.returncode:
        raise AssertionError(f"{args!r}: {result.stdout}\n{result.stderr}")
    return result


class PrePushHookTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="dockit-prepush-")
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.repo = root / "project"
        self.remote = root / "remote.git"
        run("git", "init", "--bare", str(self.remote))
        run("git", "init", "-b", "main", str(self.repo))
        run("git", "config", "user.name", "DocKit Test", cwd=self.repo)
        run("git", "config", "user.email", "test@example.invalid", cwd=self.repo)
        run("git", "remote", "add", "origin", str(self.remote), cwd=self.repo)
        (self.repo / "README.md").write_text("fixture\n", encoding="utf-8")
        run("git", "add", "README.md", cwd=self.repo)
        run("git", "commit", "-m", "fixture", cwd=self.repo)

    def install(self, check=False):
        args = [SH, str(SCRIPTS / "dockit-install-pre-push-hook.sh"),
                "--project", str(self.repo)]
        if check:
            args.append("--check")
        return run(*args)

    def test_real_push_blocks_then_passes_and_required_adapter_fails_closed(self):
        gate = self.repo / "scripts" / "project-pre-push-gate.sh"
        gate.parent.mkdir()
        gate.write_text("#!/bin/sh\necho BLOCKED >&2\nexit 19\n", encoding="utf-8")
        marker = self.repo / "docs" / "llm" / "PROJECT_PRE_PUSH_GATE_REQUIRED"
        marker.parent.mkdir(parents=True)
        marker.write_text("Required by project publication policy.\n", encoding="utf-8")
        run("git", "add", ".", cwd=self.repo)
        run("git", "commit", "-m", "require gate", cwd=self.repo)
        self.install()
        self.install(check=True)
        blocked = run("git", "push", "origin", "HEAD:main", cwd=self.repo, check=False)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("BLOCKED", blocked.stderr)
        self.assertEqual(run("git", "ls-remote", "origin", "refs/heads/main",
                             cwd=self.repo).stdout, "")

        gate.write_text(
            "#!/bin/sh\nread local_ref local_oid remote_ref remote_oid\n"
            "[ \"$remote_ref\" = refs/heads/main ] || exit 21\n"
            "[ -n \"$local_oid\" ] || exit 22\n",
            encoding="utf-8",
        )
        run("git", "add", "-u", cwd=self.repo)
        run("git", "commit", "-m", "allow reviewed push", cwd=self.repo)
        passed = run("git", "push", "origin", "HEAD:main", cwd=self.repo)
        self.assertEqual(passed.returncode, 0)
        self.assertIn("main", passed.stderr)

        deletion = run("git", "push", "origin", ":main", cwd=self.repo, check=False)
        self.assertNotEqual(deletion.returncode, 0)
        self.assertIn("refusing deletion of refs/heads/main", deletion.stderr)

        gate.unlink()
        marker.unlink()
        (self.repo / "README.md").write_text("changed\n", encoding="utf-8")
        run("git", "add", "-u", cwd=self.repo)
        run("git", "commit", "-m", "missing gate", cwd=self.repo)
        blocked = run("git", "push", "origin", "HEAD:main", cwd=self.repo, check=False)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("required project gate is not a regular Git blob", blocked.stderr)

    def test_unmanaged_hook_is_preserved(self):
        hook = self.repo / ".git" / "hooks" / "pre-push"
        hook.write_text("#!/bin/sh\n# LLM-DocKit managed pre-push hook v1\nexit 0\n",
                        encoding="utf-8")
        result = run(SH, str(SCRIPTS / "dockit-install-pre-push-hook.sh"),
                     "--project", str(self.repo), check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("exit 0", hook.read_text(encoding="utf-8"))

    def test_required_config_blocks_missing_gate_without_tracked_marker(self):
        gate = self.repo / "scripts" / "project-pre-push-gate.sh"
        gate.parent.mkdir()
        gate.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        run("git", "add", "-A", cwd=self.repo)
        run("git", "commit", "-m", "gate without marker", cwd=self.repo)
        run(SH, str(SCRIPTS / "dockit-install-pre-push-hook.sh"),
            "--project", str(self.repo), "--require-gate")
        run(SH, str(SCRIPTS / "dockit-install-pre-push-hook.sh"),
            "--project", str(self.repo), "--check", "--require-gate")
        gate.unlink()
        run("git", "add", "-u", cwd=self.repo)
        run("git", "commit", "-m", "remove gate", cwd=self.repo)
        blocked = run("git", "push", "origin", "HEAD:main", cwd=self.repo, check=False)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("required project gate is not a regular Git blob", blocked.stderr)

    def test_installer_resolves_linked_worktree_git_directory(self):
        sibling = Path(self.temp.name) / "linked"
        created = run("git", "worktree", "add", "--detach", str(sibling),
                      "HEAD", cwd=self.repo, check=False)
        if created.returncode and "Managed workspace required" in created.stderr:
            self.skipTest("host policy disallows raw synthetic worktree creation")
        if created.returncode:
            raise AssertionError(created.stderr)
        try:
            run(SH, str(SCRIPTS / "dockit-install-pre-push-hook.sh"),
                "--project", str(sibling))
            run(SH, str(SCRIPTS / "dockit-install-pre-push-hook.sh"),
                "--project", str(sibling), "--check")
        finally:
            run("git", "worktree", "remove", "--force", str(sibling), cwd=self.repo)

    def test_malformed_ref_lines_fail_closed(self):
        hook = SCRIPTS / "pre-push-hook.sh"
        for line in ("HEAD refs/heads/main 0000000000000000000000000000000000000000\n",
                     "HEAD  refs/heads/main 0000000000000000000000000000000000000000\n"):
            result = subprocess.run([SH, str(hook), "origin", str(self.remote)],
                                    cwd=self.repo, input=line, text=True,
                                    capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("malformed Git pre-push ref line", result.stderr)

    def test_check_refuses_nonexecutable_hook_and_install_repairs_it(self):
        self.install()
        hook = self.repo / ".git" / "hooks" / "pre-push"
        os.chmod(hook, 0o644)
        if os.access(hook, os.X_OK):
            self.skipTest("host filesystem does not represent executable mode")
        stale = run(SH, str(SCRIPTS / "dockit-install-pre-push-hook.sh"),
                    "--project", str(self.repo), "--check", check=False)
        self.assertNotEqual(stale.returncode, 0)
        self.install()
        self.install(check=True)

    def test_invalid_required_config_fails_closed(self):
        gate = self.repo / "scripts" / "project-pre-push-gate.sh"
        gate.parent.mkdir()
        gate.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        run("git", "add", "-A", cwd=self.repo)
        run("git", "commit", "-m", "gate", cwd=self.repo)
        run(SH, str(SCRIPTS / "dockit-install-pre-push-hook.sh"),
            "--project", str(self.repo), "--require-gate")
        run("git", "config", "--local", "dockit.prePushRequired", "nonsense", cwd=self.repo)
        blocked = run("git", "push", "origin", "HEAD:main", cwd=self.repo, check=False)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("invalid dockit.prePushRequired", blocked.stderr)

    def test_empty_gate_pin_and_empty_gate_blob_fail_closed(self):
        gate = self.repo / "scripts" / "project-pre-push-gate.sh"
        gate.parent.mkdir()
        gate.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        run("git", "add", "-A", cwd=self.repo)
        run("git", "commit", "-m", "gate", cwd=self.repo)
        run(SH, str(SCRIPTS / "dockit-install-pre-push-hook.sh"),
            "--project", str(self.repo), "--require-gate")
        run("git", "config", "--local", "dockit.prePushGateBlob", "", cwd=self.repo)
        blocked = run("git", "push", "origin", "HEAD:main", cwd=self.repo, check=False)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("invalid blob pin", blocked.stderr)

        run("git", "config", "--local", "--unset", "dockit.prePushRequired", cwd=self.repo)
        gate.write_bytes(b"")
        run("git", "add", "-u", cwd=self.repo)
        run("git", "commit", "-m", "empty gate", cwd=self.repo)
        blocked = run("git", "push", "origin", "HEAD:main", cwd=self.repo, check=False)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("must be 1..16384 bytes", blocked.stderr)

    def test_crlf_gate_blob_is_rejected(self):
        gate = self.repo / "scripts" / "project-pre-push-gate.sh"
        gate.parent.mkdir()
        gate.write_bytes(b"#!/bin/sh\r\nexit 0\r\n")
        run("git", "config", "core.autocrlf", "false", cwd=self.repo)
        run("git", "add", "-A", cwd=self.repo)
        run("git", "commit", "-m", "CRLF gate", cwd=self.repo)
        self.install()
        blocked = run("git", "push", "origin", "HEAD:main", cwd=self.repo, check=False)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("contains CR bytes", blocked.stderr)

    def test_committed_symlink_gate_is_rejected(self):
        gate = self.repo / "scripts" / "project-pre-push-gate.sh"
        gate.parent.mkdir()
        gate.write_text("README.md\n", encoding="utf-8")
        oid = run("git", "hash-object", "-w", str(gate), cwd=self.repo).stdout.strip()
        run("git", "update-index", "--add", "--cacheinfo", "120000", oid,
            "scripts/project-pre-push-gate.sh", cwd=self.repo)
        run("git", "commit", "-m", "symlink gate", cwd=self.repo)
        self.install()
        blocked = run("git", "push", "origin", "HEAD:main", cwd=self.repo, check=False)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("not a regular Git blob", blocked.stderr)

    def test_unknown_remote_oid_requires_fetch(self):
        self.install()
        head = run("git", "rev-parse", "HEAD", cwd=self.repo).stdout.strip()
        row = f"HEAD {head} refs/heads/main {'f' * 40}\n"
        result = subprocess.run([SH, str(SCRIPTS / "pre-push-hook.sh"),
                                 "origin", str(self.remote)], cwd=self.repo,
                                input=row, text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("fetch before pushing", result.stderr)

    def test_existing_symlink_hook_is_preserved(self):
        target = self.repo / "other-hook"
        target.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        hook = self.repo / ".git" / "hooks" / "pre-push"
        try:
            hook.symlink_to(target)
        except OSError:
            self.skipTest("host cannot create filesystem symlinks")
        result = run(SH, str(SCRIPTS / "dockit-install-pre-push-hook.sh"),
                     "--project", str(self.repo), check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(hook.is_symlink())
        self.assertEqual(target.read_text(encoding="utf-8"), "#!/bin/sh\nexit 0\n")

    def test_installer_normalizes_project_subdirectory(self):
        gate = self.repo / "scripts" / "project-pre-push-gate.sh"
        gate.parent.mkdir()
        gate.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        run("git", "add", "-A", cwd=self.repo)
        run("git", "commit", "-m", "gate", cwd=self.repo)
        nested = self.repo / "nested"
        nested.mkdir()
        run(SH, str(SCRIPTS / "dockit-install-pre-push-hook.sh"),
            "--project", str(nested), "--require-gate")
        run(SH, str(SCRIPTS / "dockit-install-pre-push-hook.sh"),
            "--project", str(nested), "--check", "--require-gate")

    def test_required_gate_refuses_dirty_checkout_and_non_head_source(self):
        gate = self.repo / "scripts" / "project-pre-push-gate.sh"
        gate.parent.mkdir()
        gate.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        run("git", "add", "-A", cwd=self.repo)
        run("git", "commit", "-m", "gate", cwd=self.repo)
        run(SH, str(SCRIPTS / "dockit-install-pre-push-hook.sh"),
            "--project", str(self.repo), "--require-gate")

        readme = self.repo / "README.md"
        readme.write_text("dirty\n", encoding="utf-8")
        blocked = run("git", "push", "origin", "HEAD:main", cwd=self.repo, check=False)
        self.assertIn("checkout is dirty", blocked.stderr)
        run("git", "restore", "README.md", cwd=self.repo)

        extra = self.repo / "untracked.txt"
        extra.write_text("fixture\n", encoding="utf-8")
        blocked = run("git", "push", "origin", "HEAD:main", cwd=self.repo, check=False)
        self.assertIn("untracked files", blocked.stderr)
        extra.unlink()

        run("git", "branch", "old", cwd=self.repo)
        readme.write_text("later\n", encoding="utf-8")
        run("git", "add", "README.md", cwd=self.repo)
        run("git", "commit", "-m", "later", cwd=self.repo)
        blocked = run("git", "push", "origin", "old:main", cwd=self.repo, check=False)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("not this checkout's HEAD", blocked.stderr)

    def test_failed_git_status_is_not_treated_as_clean(self):
        gate = self.repo / "scripts" / "project-pre-push-gate.sh"
        gate.parent.mkdir()
        gate.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        run("git", "add", "-A", cwd=self.repo)
        run("git", "commit", "-m", "gate", cwd=self.repo)
        self.install()
        head = run("git", "rev-parse", "HEAD", cwd=self.repo).stdout.strip()
        row = f"HEAD {head} refs/heads/main {'0' * 40}\n"
        env = os.environ.copy()
        env["GIT_INDEX_FILE"] = str(self.repo / "README.md")
        result = subprocess.run([SH, str(SCRIPTS / "pre-push-hook.sh"),
                                 "origin", str(self.remote)], cwd=self.repo,
                                input=row, text=True, capture_output=True, env=env)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("cannot inspect project checkout status", result.stderr)


if __name__ == "__main__":
    unittest.main()
