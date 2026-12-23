from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("dockit-resume.py")
HANDOFF = "docs/llm/HANDOFF.md"
HISTORY = "docs/llm/HISTORY.md"
ROUTES = "docs/llm/RESUME.md"
OWNER = "docs/operations/POWER.md"
TABLE = "# Resume\n\n## Topic routes\n\n- `corte de luz, energía` [Lighting](../operations/POWER.md)\n"
ORIGINAL = b"recent\r\nTrace: evidence\n\nold observation  \n"
RECORD = "Attempt failed. Do not retry.\n" + "Tiny observation " * 22 + "until dusk.\n"


class ContinuityTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Test")
        self.git("config", "core.autocrlf", "false")
        self.stage(HISTORY, ORIGINAL)
        self.stage(ROUTES, TABLE)
        self.stage(HANDOFF, "[Lighting](../operations/POWER.md#proof)\n")
        self.stage(OWNER, RECORD)
        self.stage("docs/llm/archive/HANDOFF_OLD.md", "old-only keyword\n")
        self.stage("docs/llm/work/tool.json", '{"id": "test-evidence-33"}\n')
        self.git("commit", "-qm", "receipt")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    def git(self, *args: str) -> str:
        return subprocess.check_output(["git", *args], cwd=self.root, env=self.env, text=True).strip()

    def stage(self, path: str, data: str | bytes) -> None:
        target = self.root / path
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_bytes(data.encode() if isinstance(data, str) else data)
        self.git("add", path)

    def cli(self, *args: str, success: bool = True, subdir: str = ".") -> str:
        result = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root / subdir, env=self.env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
        self.assertEqual(result.returncode == 0, success, result.stdout)
        return result.stdout

    def check(self, success: bool = True) -> str:
        return self.cli("--check", "HEAD", "--staged", success=success)

    def test_shared_guide_does_not_require_toolkit_or_optional_files(self) -> None:
        self.stage("LLM_START_HERE.md", "Follow LLM-DocKit docs/OPERATOR_CLARITY.md for examples.\n"
                   "Read `docs/llm/WORK_INDEX.md` when present.\n"
                   "Read docs/ARCHITECTURE.md if present.\n")
        self.check()

    def test_optional_mention_cannot_mask_a_required_link(self) -> None:
        self.stage("LLM_START_HERE.md", "Read `docs/llm/WORK_INDEX.md` when present.\n"
                   "See [evidence](docs/llm/WORK_INDEX.md).\n")
        self.assertIn("WORK_INDEX.md", self.check(success=False))

    def test_optional_mention_cannot_mask_a_named_route(self) -> None:
        self.stage("LLM_START_HERE.md", "Follow LLM-DocKit docs/OPERATOR_CLARITY.md for examples.\n")
        self.stage(ROUTES, TABLE + "- `clarity` [Local](../OPERATOR_CLARITY.md)\n")
        self.assertIn("OPERATOR_CLARITY.md", self.check(success=False))

    def test_optional_mention_still_protects_real_project_evidence(self) -> None:
        self.stage("LLM_START_HERE.md", "Read `docs/llm/WORK_INDEX.md` when present.\n")
        self.stage("docs/llm/WORK_INDEX.md", "Earlier task and its open hold.\n")
        self.git("commit", "-qm", "record")
        self.git("rm", "docs/llm/WORK_INDEX.md")
        self.assertIn("WORK_INDEX.md", self.check(success=False))

    def test_find_the_entire_owner_without_a_front_page_or_chat(self) -> None:
        self.stage(HANDOFF, "Different subject.\n")
        self.check()
        self.git("commit", "-qm", "move on")
        output = self.cli("--ref", "HEAD", "--full", "Sigue con lo del corte de luz.")
        self.assertIn(RECORD, output)
        self.assertIn(self.git("rev-parse", "HEAD"), output)
        self.assertIn(RECORD, self.cli("--full", "ENERGIA"))

    def test_not_fooled_by_dirty_or_diverged_work(self) -> None:
        self.stage(OWNER, "new staged status\n")
        (self.root / OWNER).write_text("dirty status\n")
        published = self.cli("--full", "energía")
        self.assertIn(RECORD, published)
        self.assertNotIn("new staged status", published)
        self.assertIn("local-only", published)
        staged = self.cli("--staged", "--full", "energía")
        self.assertIn("Unpublished", staged)
        self.assertIn("new staged status", staged)
        self.assertNotIn("dirty status", staged)

    def test_subdirectory_cannot_hide_a_lost_receipt(self) -> None:
        self.stage(HISTORY, "damaged\n")
        result = self.cli("--check", "HEAD", "--staged", subdir="docs/llm", success=False)
        self.assertIn("Preserve every previous byte", result)
        self.assertIn(RECORD, self.cli("--full", "energia", subdir="docs"))

    def test_repair_a_broken_directory_without_losing_valid_routes(self) -> None:
        self.stage(ROUTES, TABLE + "- invalid legacy entry\n")
        self.git("commit", "-qm", "inherited problem")
        self.stage(HISTORY, b"new evidence\n" + ORIGINAL)
        self.assertIn("pre-existing directory issue", self.check())
        self.stage(ROUTES, TABLE.replace("energía", "power"))
        self.assertIn("existing alias", self.check(False))
        self.stage(ROUTES, TABLE)
        self.check()

    def test_lookup_warns_and_reads_the_other_records(self) -> None:
        self.stage(ROUTES, TABLE + "- invalid legacy entry\n- `energía` [Missing](../operations/MISSING.md)\n")
        output = self.cli("--staged", "--full", "energia")
        self.assertIn("Unavailable topic records", output)
        self.assertIn("pre-existing directory issue", output)
        self.assertIn(RECORD, output)
        self.assertIn("Malformed topic route", self.check(False))

    def test_alias_reads_accented_and_unaccented_receipts(self) -> None:
        self.stage(HISTORY, "Energía restaurada.\nEnergia pendiente.\n".encode() + ORIGINAL)
        result = self.cli("--staged", "--full", "sigue con la energía")
        self.assertIn("Energía restaurada.", result)
        self.assertIn("Energia pendiente.", result)

    def test_phrase_keeps_the_decision_id_and_opens_its_scope(self) -> None:
        self.stage(ROUTES, TABLE.replace("energía", "energía, d-123"))
        self.stage("docs/llm/DECISIONS.md", "## D-123 - Scope\nDo not replay.\n## Other\nUnrelated.\n")
        self.stage(HISTORY, b"D-123 observed\nD-123 earlier\n" + ORIGINAL)
        output = self.cli("--staged", "--full", "Sigue con D-123")
        self.assertIn("Do not replay.", output)
        self.assertIn("D-123 earlier", output)
        self.assertIn("D-123 observed", output)
        self.assertNotIn("Unrelated.", output)
        self.assertIn("docs/llm/work/tool.json", self.cli("retoma test-evidence-33"))

    def test_repair_previously_invalid_front_page_bytes(self) -> None:
        self.stage(HANDOFF, b"old invalid byte \xff\n")
        self.git("commit", "-qm", "inherited encoding")
        self.stage(HANDOFF, "Repaired page.\n")
        self.check()

    def test_unlisted_topics_and_integral_detail(self) -> None:
        self.assertIn("Historical evidence", self.cli("old-only"))
        self.assertIn("docs/llm/work/tool.json", self.cli("test-evidence-33"))
        self.assertIn("[excerpt]", self.cli("tiny observation"))
        self.assertIn("until dusk.", self.cli("--all", "tiny observation"))
        self.assertIn("Not found in these sources", self.cli("no-such-topic", success=False))
        self.assertIn("Not found", self.cli("--", "--quiet", success=False))

    def test_removed_wording_has_a_git_recovery_path(self) -> None:
        self.stage(HANDOFF, "lamp-symptom\n")
        self.git("commit", "-qm", "a detail")
        first = self.git("rev-parse", "HEAD")
        self.stage(HANDOFF, "another topic\n")
        self.git("commit", "-qm", "replaced")
        self.assertIn(first, self.cli("--ref", "HEAD", "lamp-symptom"))

    def test_unlisted_historical_heading_includes_its_restrictions(self) -> None:
        self.stage("docs/llm/archive/HANDOFF_OLD.md",
                   "## Lab result\nTrial only.\n### Limits\nApproval spent.\n## Unrelated\nOther evidence.\n")
        output = self.cli("--staged", "--full", "Lab result")
        self.assertIn("Approval spent.", output)
        self.assertNotIn("Other evidence.", output)
        self.assertIn("L1-L4", output)

    def test_parallel_prepends_and_unrelated_maintenance_pass(self) -> None:
        self.stage(HISTORY, b"later\nanother agent\n" + ORIGINAL)
        self.stage("docs/new.md", "ordinary notes\n")
        self.check()
        self.git("commit", "-qm", "two receipts")
        self.cli("--check", "origin/main")

    def test_receipt_finds_newer_record_even_before_the_directory_changes(self) -> None:
        self.stage("docs/operations/POWER_LATER.md", "The earlier restriction expired.\n")
        self.stage("docs/operations/OTHER.md", "A different task.\n")
        self.stage(HISTORY, b"Power updated in docs/operations/POWER_LATER.md, docs/operations/OTHER.md.\n" + ORIGINAL)
        self.check()
        result = self.cli("--staged", "--full", "power")
        self.assertIn("The earlier restriction expired.", result)
        self.assertNotIn("A different task.", result)

    def test_deleted_altered_reordered_or_joined_history_fails(self) -> None:
        for bad in (ORIGINAL[1:], ORIGINAL.replace(b"\r", b""), b"prefix" + ORIGINAL,
                    b"".join(reversed(ORIGINAL.splitlines(True)))):
            with self.subTest(bad=bad):
                self.stage(HISTORY, bad)
                (self.root / HISTORY).write_bytes(ORIGINAL)
                self.assertIn("Preserve every previous byte", self.check(False))
        self.git("rm", "--cached", "-qf", HISTORY)
        self.assertIn("Preserve every previous byte", self.check(False))

    def test_removing_the_last_link_or_owner_is_not_a_rotation(self) -> None:
        self.stage(HANDOFF, "`docs/hosts/NEW.md`\n")
        self.stage("docs/hosts/NEW.md", "Recent matter.\n")
        self.git("commit", "-qm", "new record")
        self.stage(HANDOFF, "different subject\n")
        self.assertIn("Last route removed", self.check(False))
        self.stage(ROUTES, TABLE + "- `new` [New](../hosts/NEW.md)\n")
        self.check()
        self.git("rm", "-q", OWNER)
        self.assertIn("Missing or non-regular", self.check(False))

    def test_move_with_routes_passes_and_alias_loss_fails(self) -> None:
        self.git("mv", OWNER, "docs/operations/LIGHT.md")
        self.stage(HANDOFF, "removed\n")
        self.stage(ROUTES, TABLE.replace("POWER", "LIGHT"))
        self.check()
        self.stage(ROUTES, TABLE.replace("POWER", "LIGHT").replace(", energía", ""))
        self.assertIn("existing alias", self.check(False))

    def test_owner_shrink_warns_but_an_empty_record_fails(self) -> None:
        self.stage(OWNER, "New record.\n")
        self.assertIn("shrank", self.check())
        self.stage(OWNER, "  \n")
        self.assertIn("Empty topic record", self.check(False))

    def test_unsafe_targets_and_non_regular_blobs_rejected(self) -> None:
        for path in ("../../outside.md", "https://example.invalid/path.md", "/etc/test.md",
                     "../operations/../other.md", "RESUME.md"):
            with self.subTest(path=path):
                self.stage(ROUTES, TABLE.replace("../operations/POWER.md", path))
                self.assertIn("DocKit continuity error", self.check(False))
        self.stage(ROUTES, TABLE)
        oid = self.git("rev-parse", "HEAD:" + OWNER)
        self.git("update-index", "--add", "--cacheinfo", "120000," + oid + "," + OWNER)
        self.assertIn("Missing or non-regular", self.check(False))
        self.assertIn("Unavailable topic records", self.cli("--staged", "energía", success=False))

    def test_absent_base_or_deleted_directory_cannot_pass(self) -> None:
        self.assertIn("Missing commit", self.cli("--check", "bad-base", success=False))
        self.git("rm", "-q", ROUTES)
        self.assertIn("Restore", self.check(False))
        self.assertIn("No docs/llm/RESUME", self.cli("--staged", "power"))

    def test_projects_without_aliases_can_start_without_a_migration(self) -> None:
        self.git("rm", "-q", ROUTES)
        self.git("commit", "-qm", "plain docs")
        self.assertIn("Tiny observation", self.cli("--full", "--ref", "HEAD", "tiny observation"))
        self.stage(HISTORY, b"later\n" + ORIGINAL)
        self.check()
        self.stage(HISTORY, "oops\n")
        self.check(False)

    def test_limits_are_opt_in_and_checked_against_index(self) -> None:
        self.stage("LLM_START_HERE.md", "long\n" * 1000)
        self.check()
        self.stage(".dockit-config.yml", "resume_entry_max_lines: 800\n")
        self.assertIn("1000 lines", self.check(False))
        self.stage(".dockit-config.yml", "resume_entry_max_bytes: 32\n")
        self.assertIn("5000 bytes", self.check(False))
        self.stage(".dockit-config.yml", "resume_handoff_max_lines: no\n")
        self.assertIn("positive integer", self.check(False))

    def test_origin_head_wins_even_with_main_present(self) -> None:
        self.stage(OWNER, "Default branch evidence.\n")
        self.git("commit", "-qm", "published on master")
        self.git("update-ref", "refs/remotes/origin/master", "HEAD")
        self.assertIn("ambiguous", self.cli("energia", success=False))
        self.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/master")
        self.assertIn("Default branch evidence.", self.cli("--full", "energia"))
        self.assertIn(RECORD, self.cli("--ref", "origin/main", "--full", "energia"))


if __name__ == "__main__":
    unittest.main()
