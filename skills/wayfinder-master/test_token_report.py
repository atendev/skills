"""Run: python3 test_token_report.py"""
import itertools
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("token-report.py")
RUN = "1798842210"
SINCE = "2027-01-02T00:00:00Z"


def tag(who):
    return f"printf 'wfm-%s\\n' 'my-map-{who}-{RUN}'"


class TokenReport(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)

    def write(self, path, rows):
        path = self.home / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))

    def codex(self, chat, who=None, parent=None, model="gpt-6.2-sol", at="01:00", usage=((1_000_000, 900_000, 100_000),), totals=None):
        rows = [{"type": "session_meta", "payload": {"id": f"{chat:036d}", "session_id": f"{parent or chat:036d}"}},
                {"type": "turn_context", "payload": {"model": model}}]
        if who:
            rows.append({"type": "response_item", "payload": {
                "type": "custom_tool_call", "input": f"text(await tools.exec_command({{cmd:{json.dumps(tag(who))}}}))"}})
        rows += [{"timestamp": f"2027-01-02T{at}:00.000Z", "type": "event_msg", "payload": {"type": "token_count", "info": {
            "total_token_usage": {"total_tokens": total},
            "last_token_usage": {"input_tokens": i, "cached_input_tokens": c, "cache_write_input_tokens": 0, "output_tokens": o}}}}
            for total, (i, c, o) in zip(totals or itertools.count(1), usage)]
        self.write(f".codex/sessions/2027/01/02/rollout-2027-01-02T08-54-53-{chat:036d}.jsonl", rows)

    def claude(self, session, who, at="01:00", model="claude-sonnet-5-6"):
        self.write(f".claude/projects/demo/{session}.jsonl", [{
            "type": "assistant", "timestamp": f"2027-01-02T{at}:00.000Z", "message": {
                "id": "m1", "model": model,
                "content": [{"type": "tool_use", "name": "Bash", "input": {"command": tag(who)}}],
                "usage": {"input_tokens": 1_000_000, "output_tokens": 100_000}}}])

    def report(self, *who, since=SINCE, baseline="claude-sonnet-5-6"):
        threads = [f"{w}=wfm-my-map-{w}-{RUN}" for w in who]
        out = subprocess.run([sys.executable, "-I", str(SCRIPT), "--since", since, "--baseline", baseline, *threads],
                             env={"HOME": str(self.home)}, capture_output=True, text=True, check=True).stdout
        return [line for line in out.splitlines() if line]

    def test_a_gpt_child_is_priced(self):
        self.claude("s1", "master")
        self.codex(1, "012")
        out = self.report("master", "012")
        self.assertIn("| 012 | gpt-6.2-sol | 100,000 | 0 | 900,000 | 100,000 | 1.29 |", out)
        self.assertIn("Total cost: $4.29", out)

    def test_a_repeated_usage_event_counts_once(self):
        call = (1_000_000, 900_000, 100_000)
        self.codex(1, "012", usage=(call, call, call), totals=(1, 1, 2))
        self.assertIn("| 012 | gpt-6.2-sol | 200,000 | 0 | 1,800,000 | 200,000 | 2.58 |", self.report("012"))

    def test_a_gpt_master_can_be_the_baseline(self):
        self.codex(1, "master")
        out = self.report("master", baseline="gpt-6.2-sol")
        self.assertIn("| master | gpt-6.2-sol | 100,000 | 0 | 900,000 | 100,000 | 1.29 |", out)

    def test_a_moved_thread_counts_on_both_plans(self):
        self.claude("s1", "012")
        self.codex(1, "012", at="02:00")
        out = self.report("012")
        self.assertIn("| 012 | claude-sonnet-5-6 | 1,000,000 | 0 | 0 | 100,000 | 3.00 |", out)
        self.assertIn("| 012 | gpt-6.2-sol | 100,000 | 0 | 900,000 | 100,000 | 1.29 |", out)

    def test_a_gpt_childs_subagents_are_their_own_row(self):
        self.codex(1, "012")
        self.codex(2, parent=1)
        self.codex(3)
        out = self.report("012")
        self.assertEqual([line for line in out if "| gpt" in line], [
            "| 012 | gpt-6.2-sol | 100,000 | 0 | 900,000 | 100,000 | 1.29 |",
            "| 012 subagents | gpt-6.2-sol | 100,000 | 0 | 900,000 | 100,000 | 1.29 |"])

    def test_usage_before_the_run_is_left_out(self):
        self.codex(1, "012", at="01:00")
        out = self.report("012", since="2027-01-02T01:30:00Z")
        self.assertEqual([line for line in out if "| gpt" in line], [])

    def test_a_missing_master_drops_no_child(self):
        self.codex(1, "012", at="01:00")
        self.codex(2, "013", at="02:00")
        out = self.report("master", "012", "013")
        self.assertTrue(any(line.startswith("Fresh-context savings: about 1,000,000 cache-read tokens") for line in out), out)
        self.assertTrue(any(line.startswith("Not found: master.") for line in out), out)


if __name__ == "__main__":
    unittest.main()
