import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent
MAP = """# Deck editor
## Current milestone
Reopen a saved deck. Start with [Save](./tickets/001-save.md).
## Completed milestones
"""
TICKET = "---\ntype: task\nblocked_by: []\n---\n# Save a deck\n"


class Milestones(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "core.hooksPath", "/dev/null")
        self.setup_map()
        self.map = self.root / ".plan/maps/editor"
        (self.map / "tickets").mkdir(parents=True)
        self.index = self.map / "map.md"
        self.index.write_text(MAP)
        self.ticket = self.map / "tickets/001-save.md"
        self.ticket.write_text(TICKET)

    def command(self, *args):
        return subprocess.check_output(args, cwd=self.root, text=True)

    def git(self, *args):
        return self.command("git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args)

    def setup_map(self, *args):
        return self.command("sh", SKILL / "plan-init.sh", *args)

    def ready(self):
        return self.command(sys.executable, "-I", SKILL / "ready.py", self.map)

    def test_local_setup_and_explicit_publishing(self):
        self.git("config", "--unset", "core.hooksPath")
        self.setup_map()
        hook = self.root / ".git/hooks/post-commit"
        self.assertFalse(hook.exists())
        self.setup_map("--publish")
        self.setup_map()
        self.assertIn('publish-map.sh" commit', hook.read_text())

    def test_custom_rules_are_preserved(self):
        rules = self.root / ".plan/README.md"
        custom = "# Plan layout\n<!-- wayfinder-rules: 3 -->\nLocal requirements\n"
        rules.write_text(custom)
        self.setup_map()
        self.assertEqual(rules.read_text(), custom)

    def test_open_claim_prevents_verification(self):
        self.ticket.write_text(TICKET.replace("type: task", "type: task\nclaimed_by: worker"))
        output = self.ready()
        self.assertTrue(output.startswith("CLAIMED | 001"))
        self.assertNotIn("VERIFY", output)

    def test_deferred_tickets_wait_for_promotion(self):
        later = self.map / "tickets/002-open.md"
        later.write_text(TICKET.replace("Save", "Open"))
        self.index.write_text(MAP + "## Later milestones\nDeferred tickets: 002\n")
        self.assertEqual(self.ready().splitlines()[-1], "0 resolved, 0 ruled out, 1 open, 1 deferred")
        self.assertNotIn("READY | 002", self.ready())
        self.ticket.write_text(TICKET + "## Answer\nSaved.\n")
        self.assertTrue(self.ready().startswith("VERIFY |"))
        self.index.write_text(
            "# Deck editor\n## Completed milestones\nSaved.\n## Later milestones\nDeferred tickets: 002\n"
        )
        self.assertTrue(self.ready().startswith("PLAN |"))
        self.index.write_text(MAP.replace("001-save", "002-open"))
        self.assertTrue(self.ready().startswith("READY | 002"))
        self.assertEqual(later.read_text(), TICKET.replace("Save", "Open"))

    def test_migration_keeps_claims_and_dependencies_visible(self):
        second = self.map / "tickets/002-open.md"
        second.write_text(TICKET)
        (self.map / "tickets/003-search.md").write_text(TICKET)
        self.index.write_text(MAP + "## Later milestones\nDeferred tickets: 002-003\n")
        self.assertIn("2 deferred", self.ready())
        self.ticket.write_text(TICKET.replace("[]", "[2]"))
        self.assert_ready_error("needs deferred ticket 002")
        self.ticket.write_text(TICKET)
        second.write_text(TICKET.replace("type: task", "type: task\nclaimed_by: worker"))
        self.assert_ready_error("unclaimed")
        second.write_text(TICKET + "## Handoff\nResume this branch.\n")
        self.assert_ready_error("prior work")

    def test_promoting_a_ticket_does_not_bypass_its_blocker(self):
        later = self.map / "tickets/002-open.md"
        later.write_text(TICKET.replace("[]", "[1]"))
        self.index.write_text(MAP + "## Later milestones\nDeferred tickets: 002\n")
        self.assertNotIn("READY | 002", self.ready())
        self.index.write_text(MAP)
        self.assertIn("WAITING | 002", self.ready())
        self.ticket.write_text(TICKET + "## Answer\nSaved.\n")
        self.assertIn("READY | 002", self.ready())

    def test_bad_backlog_never_advances(self):
        self.ticket.write_text(TICKET + "## Answer\nSaved.\n")
        for numbers in ["003-002", "002", "001", "all", ""]:
            with self.subTest(numbers=numbers):
                self.index.write_text(MAP + f"## Later milestones\nDeferred tickets: {numbers}\n")
                self.assert_ready_error("defer")
        self.index.write_text(MAP + "## Later milestones\nDeferred tickets: 001\n## Result\nFinished.\n")
        self.assert_ready_error("final result")

    def assert_ready_error(self, reason):
        result = subprocess.run(
            [sys.executable, "-I", SKILL / "ready.py", self.map],
            capture_output=True,
            text=True,
            cwd=self.root,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(reason, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_ticket_answer_unlocks_dependent_work(self):
        dependent = self.map / "tickets/002-open.md"
        dependent.write_text(TICKET.replace("[]", "[1]").replace("Save a deck", "Open a deck"))
        claimed = TICKET.replace("type: task", "type: task\nclaimed_by: worker")
        self.ticket.write_text(claimed + "## Notes\nWaiting for approval.\n")
        pending = self.ready()
        self.assertIn("CLAIMED | 001", pending)
        self.assertIn("WAITING | 002", pending)
        self.ticket.write_text(claimed + "## Answer\nSaved locally. Reload passed. Approved in one review.\n")
        self.assertTrue(self.ready().startswith("READY | 002"))

    def test_unmet_dependency_is_not_a_finished_milestone(self):
        self.ticket.write_text(TICKET.replace("blocked_by: []", "blocked_by: [2]"))
        output = self.ready()
        self.assertTrue(output.startswith("WAITING | 001"))
        self.assertNotIn("VERIFY", output)

    def test_no_tickets_requires_planning(self):
        self.ticket.rename(self.map / "example.md")
        self.assertTrue(self.ready().startswith("PLAN |"))

    def test_old_tickets_cannot_verify_a_new_milestone(self):
        self.ticket.write_text(TICKET + "## Answer\nSaved.\n")
        self.index.write_text(MAP.replace("001-save", "002-filter") + "[Save](./tickets/001-save.md)\n")
        self.assertTrue(self.ready().startswith("PLAN |"))

    def test_result_takes_precedence_over_a_leftover_heading(self):
        self.ticket.write_text(TICKET + "## Answer\nSaved.\n")
        self.index.write_text(MAP + "## Result\nDemonstrated reopening.\n")
        self.assertEqual(self.ready(), "1 resolved, 0 ruled out, 0 open\n")

    def test_milestone_boundaries(self):
        self.assertTrue(self.ready().startswith("READY | 001"))
        self.ticket.write_text(TICKET + "## Answer\nSaved and reopened.\n")
        self.assertTrue(self.ready().startswith("VERIFY |"))
        self.index.write_text("# Deck editor\n## Completed milestones\nSaved and reopened.\n")
        self.assertTrue(self.ready().startswith("PLAN |"))
        self.index.write_text(self.index.read_text() + "## Result\nDemonstrated reopening.\n")
        self.assertEqual(self.ready(), "1 resolved, 0 ruled out, 0 open\n")

    def test_unmerged_answer_requires_integration(self):
        self.git("add", ".plan")
        self.git("commit", "-qm", "start")
        self.git("switch", "-qc", "wayfinder/editor-001")
        self.ticket.write_text(TICKET + "## Answer\nSaved and reopened.\n")
        self.git("commit", "-qam", "save")
        self.git("switch", "-q", "main")
        self.assertTrue(self.ready().startswith("INTEGRATE | wayfinder/editor-001"))
        self.git("merge", "-q", "--ff-only", "wayfinder/editor-001")
        self.assertTrue(self.ready().startswith("VERIFY |"))

    def test_legacy_map_keeps_its_output(self):
        self.index.write_text("# Existing map\n## Not yet specified\n")
        self.ticket.write_text(TICKET + "## Ruled out\nNo longer required.\n")
        self.assertEqual(self.ready(), "0 resolved, 1 ruled out, 0 open\n")


if __name__ == "__main__":
    unittest.main()
