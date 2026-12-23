#!/usr/bin/env python3
"""Exercise the public adoption record without a network or user profile edits."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch


def module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


HERE = Path(__file__).parent.resolve()
audit = module(HERE / "dockit-adoption.py")
notice = module(HERE / "dockit-update-notice.py")


class Adoption(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        env = patch.dict(os.environ, XDG_STATE_HOME=str(root / "private"))
        env.start()
        self.addCleanup(env.stop)
        self.p = root / "example"
        self.p.mkdir()
        (self.p / ".dockit-enabled").touch()
        self.git("init", "-q")
        for path in [*audit.managed(), audit.ENTRY]:
            (self.p / path).parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(audit.ROOT / path, self.p / path)
        self.ver = (audit.ROOT / "VERSION").read_text().strip()
        self.record()

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.p), *args], text=True).strip()

    def record(self):
        self.data = dict(audit.compare(self.p), source="a" * 40)
        self.save()

    def save(self):
        (self.p / audit.STAMP).write_text(json.dumps(self.data))

    def test_fresh_clone_does_not_need_private_state(self):
        self.assertEqual(audit.check(self.p)["status"], "current")
        self.assertFalse((self.p / ".git/.dockit").exists())
        (self.p / audit.ENTRY).write_text("Local notes\n" + (self.p / audit.ENTRY).read_text())
        self.assertEqual(audit.check(self.p)["status"], "current")
        self.data["managed_sha256"] = "0" * 64
        self.save()
        self.assertEqual(audit.check(self.p)["status"], "drifted")

    def test_regular_files_and_local_edits(self):
        target = self.p / "scripts/dockit-resume.py"
        target.write_text("changed\n")
        self.assertEqual(audit.check(self.p)["status"], "drifted")
        self.assertIn("managed content", audit.check(self.p)["reason"])
        target.unlink()
        target.symlink_to(audit.ROOT / "scripts/dockit-resume.py")
        self.assertIn("unsafe", audit.check(self.p)["reason"])

    def test_hook_preservation_is_explicit(self):
        path = "scripts/pre-commit-hook.sh"
        (self.p / path).write_text("#!/bin/sh\nexit 42\n")
        self.assertEqual(audit.conflicts(self.p, {path}), [path])
        (self.p / audit.PRESERVE).write_text(path + "\n")
        self.assertFalse(audit.conflicts(self.p, set(audit.managed()) - audit.exceptions(self.p)))
        self.record()
        self.assertEqual(audit.check(self.p)["owner_files"], [path])
        (self.p / audit.PRESERVE).write_text("../secret\n")
        with self.assertRaises(ValueError):
            audit.exceptions(self.p)
        self.assertEqual(audit.check(self.p)["status"], "drifted")

    def test_release_question_deferral_and_no_downgrade(self):
        self.data["version"] = "1.0.0"
        self.save()
        self.assertEqual(audit.check(self.p)["status"], "behind")
        self.assertIn("¿Actualizo", notice.update_action(self.p, "1.0.0", self.ver, "behind", True))
        self.assertNotIn("¿Actualizo", notice.update_action(self.p, "1.0.0", self.ver, "behind", False))
        notice.defer(self.p, self.ver)
        self.assertIn("differ", notice.update_action(self.p, self.ver, self.ver, "drifted", True))
        self.assertIn("deferred", notice.update_action(self.p, "1.0.0", self.ver, "behind", True))
        self.assertIn("¿Actualizo", notice.update_action(self.p, "1.0.0", "999.0.1", "behind", True))
        self.data["version"] = "999.0.0"
        self.save()
        self.assertEqual(audit.check(self.p)["status"], "ahead")
        self.assertIn("Do not downgrade", notice.update_action(self.p, "999.0.0", self.ver, "ahead", True))
        with self.assertRaises(ValueError):
            notice.defer(self.p, "999.0.0")

    def test_broken_metadata_is_not_a_release(self):
        self.data["version"] = "unrecorded"
        self.save()
        with self.assertRaises(ValueError):
            audit.check(self.p)
        self.assertNotIn("¿Actualizo", notice.update_action(self.p, "", self.ver, "unverified", True))

    def test_operator_notes_and_partial_ownership(self):
        (self.p / audit.CONFIG).write_text("adoption_mode: partial\nexclude_sections:\n  LLM_START_HERE.md:\n    - checklist\n")
        self.record()
        self.assertEqual(self.data["mode"], "partial")
        self.assertEqual(self.data["excluded_sections"], ["checklist"])
        text = (self.p / audit.ENTRY).read_text()
        (self.p / audit.ENTRY).write_text(text.replace("### Resume work", "### Edited"))
        self.assertIn("resume-work", audit.check(self.p)["reason"])

    def test_deferral_survives_legacy_install_and_session_reload(self):
        (self.p / audit.STAMP).unlink()
        notice.defer(self.p, self.ver)
        notice.record_install()
        self.assertIn("deferred", notice.update_action(self.p, "", self.ver, "local state only", False))
        with notice.State() as state:
            self.assertIn("deferred", notice.notice(self.p, "1.0.0", self.ver, state.data))
        self.assertNotIn("deferred for the clone", notice.update_action(self.p, "", "99.0.1", "unverified", False))

    def test_partial_empty_and_malformed_sections(self):
        (self.p / audit.CONFIG).write_text("adoption_mode: partial # owner guide\n")
        (self.p / audit.ENTRY).write_text("# Our project\n")
        self.record()
        self.assertEqual(audit.check(self.p)["mode"], "partial")
        (self.p / audit.ENTRY).write_text("<!-- DOCKIT-TEMPLATE:START footer -->\n")
        self.assertEqual(audit.check(self.p)["status"], "drifted")

    def sync(self, *args, valid=True):
        result = subprocess.run([str(HERE / "dockit-sync.sh"), "--project", str(self.p), *args],
                                text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(result.returncode == 0, valid, result.stdout + result.stderr)
        return result.stdout

    def initialize(self):
        (self.p / audit.STAMP).unlink()
        self.git("add", ".")
        self.git("-c", "user.email=test@example.invalid", "-c", "user.name=Test", "commit", "-qm", "fixture")
        self.sync("--init-state", "--untracked-existing-adoption")

    def test_dry_run_and_apply_keep_custom_copies(self):
        paths = ["scripts/dockit-validate-session.sh", "scripts/dockit-resume.py"]
        for path in paths:
            (self.p / path).write_text("owner content\n")
        self.initialize()
        for mode in ("--dry-run", "--apply"):
            output = json.loads(self.sync(mode, "--json", valid=False))
            self.assertEqual(sorted(row["file"] for row in output if row["status"] == "CONFLICT"), sorted(paths))
            self.assertFalse((self.p / audit.STAMP).exists())
            for path in paths:
                self.assertEqual((self.p / path).read_text(), "owner content\n")

    def test_partial_sync_and_preserved_link(self):
        (self.p / audit.CONFIG).write_text("adoption_mode: partial  # project choice\n")
        entry = self.p / audit.ENTRY
        entry.write_text("# Owner guide\n")
        hook = self.p / "scripts/pre-commit-hook.sh"
        hook.unlink()
        hook.symlink_to("owner-hook")
        (self.p / audit.PRESERVE).write_text("scripts/pre-commit-hook.sh\n")
        manifest = self.p / audit.MANIFEST
        manifest.write_text("targets:\n# keep this note\n- path: LOCAL marker: version-file\n")
        self.initialize()
        self.sync("--apply")
        self.assertTrue(hook.is_symlink())
        self.assertFalse(hook.exists())
        self.assertIn("# keep this note\n- path: LOCAL marker: version-file", manifest.read_text())
        self.assertEqual(entry.read_text(), "# Owner guide\n")
        self.assertEqual(audit.check(self.p)["status"], "current")
        files = self.git("status", "--porcelain")
        self.sync("--apply")
        self.assertEqual(files, self.git("status", "--porcelain"))

    def test_initial_state_does_not_grant_section_ownership(self):
        target = self.p / audit.ENTRY
        target.write_text(target.read_text().replace("### Resume work", "### Local owner text"))
        original = target.read_bytes()
        self.initialize()
        state = self.p / ".git/.dockit/state.yml"
        self.assertIn("    resume-work:", state.read_text())
        for stored in (True, False):
            if not stored:
                state.write_text("".join(line for line in state.read_text().splitlines(True)
                                         if not line.startswith("    resume-work:")))
            private = state.read_bytes()
            for mode in ("--dry-run", "--apply"):
                report = json.loads(self.sync(mode, "--json", valid=False))
                self.assertEqual([(r["file"], r["status"]) for r in report],
                                 [(audit.ENTRY + ":resume-work", "CONFLICT")])
                self.assertEqual(target.read_bytes(), original)
                self.assertEqual(state.read_bytes(), private)
                self.assertFalse((self.p / audit.STAMP).exists())
        self.sync("--apply", "--only", "LLM_START_HERE.md:footer")
        self.assertEqual(target.read_bytes(), original)
        (self.p / audit.CONFIG).write_text("exclude_sections:\n  LLM_START_HERE.md:\n    - resume-work\n")
        self.sync("--apply")
        self.assertEqual(target.read_bytes(), original)
        self.assertEqual(audit.check(self.p)["status"], "current")

    def test_selective_inner_edit_is_protected_inside_excluded_outer(self):
        (self.p / audit.CONFIG).write_text("exclude_sections:\n  LLM_START_HERE.md:\n    - checklist\n")
        entry = self.p / audit.ENTRY
        entry.write_text("<!-- DOCKIT-TEMPLATE:START checklist -->\n"
                         "<!-- DOCKIT-TEMPLATE:START resume-work -->\n"
                         "Operator-owned wording\n<!-- DOCKIT-TEMPLATE:END resume-work -->\n"
                         "<!-- DOCKIT-TEMPLATE:END checklist -->\n")
        original = entry.read_bytes()
        self.initialize()
        for mode in ("--dry-run", "--apply"):
            self.sync(mode, "--only", "LLM_START_HERE.md:resume-work", valid=False)
            self.assertEqual(original, entry.read_bytes())
            self.assertFalse((self.p / audit.STAMP).exists())

    def test_unknown_exclusion_forms_do_not_authorize_an_overwrite(self):
        for config in ('exclude_sections:\n  "LLM_START_HERE.md":\n    - footer\n',
                       "exclude_sections:\n  LLM_START_HERE.md: [footer]\n", "exclude_sections: {}\n"):
            (self.p / audit.CONFIG).write_text(config)
            with self.assertRaises(ValueError):
                audit.policy(self.p)

    def test_older_template_sections_and_copies_upgrade(self):
        # Create actual source history without depending on the live repository.
        source = self.p.parent / "source"
        for name in [*audit.managed(), audit.ENTRY, "VERSION", "dockit-sync-manifest.yml",
                     "scripts/dockit-sync.sh", "scripts/dockit-adoption.py"]:
            (source / name).parent.mkdir(exist_ok=True, parents=True)
            shutil.copy2(audit.ROOT / name, source / name)

        def release():
            self.git("-C", str(source), "add", ".")
            self.git("-C", str(source), "-c", "user.email=test@example.invalid", "-c",
                     "user.name=Test", "commit", "-qm", "release")

        self.git("-C", str(source), "init", "-q")
        old = (source / audit.ENTRY).read_text().replace("### Resume work", "### Prior release")
        helper = "scripts/dockit-resume.py"
        for root in (self.p, source):
            (root / audit.ENTRY).write_text(old)
            (root / helper).write_text("# previous release\n")
        release()
        for name in [helper, audit.ENTRY]:
            shutil.copy2(audit.ROOT / name, source / name)
        release()
        self.initialize()
        subprocess.run([str(source / "scripts/dockit-sync.sh"), "--project", str(self.p), "--apply"],
                       capture_output=True, check=True)
        for name in [helper, audit.ENTRY]:
            self.assertEqual((self.p / name).read_bytes(), (source / name).read_bytes())
        self.assertEqual(audit.check(self.p)["status"], "current")

    def test_notice_keeps_other_installers_comments(self):
        owned = json.dumps(notice.hook_command("start"))
        source = ("[[hooks.SessionStart]]\n[[hooks.SessionStart.hooks]]\ncommand = " + owned
                  + "\n# owner note\n" + notice.BEGIN + "\n[profile]\nx = 2\n")
        output = notice.strip_codex(source)
        self.assertIn("# owner note\n" + notice.BEGIN, output)
        self.assertNotIn(owned, output)

    def test_selective_does_not_read_an_unselected_custom_hook(self):
        hook = self.p / "scripts/pre-commit-hook.sh"
        hook.write_text("owner copy\n")
        self.initialize()
        self.sync("--apply", "--only", "scripts/dockit-resume.py")
        self.assertEqual(hook.read_text(), "owner copy\n")
        self.assertFalse((self.p / audit.STAMP).exists())


if __name__ == "__main__":
    unittest.main()
