"""Run: python3 test_active_runs.py"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("active-runs.py")
RUN = "1798842210"


def call(command, output, id="call_1"):
    return [
        {"type": "response_item", "payload": {"type": "custom_tool_call", "call_id": id, "name": "exec",
                                              "input": f"text(await tools.exec_command({{cmd:{json.dumps(command)}}}))"}},
        {"type": "response_item", "payload": {"type": "custom_tool_call_output", "call_id": id,
                                              "output": [{"type": "input_text", "text": output}]}},
    ]


def tagged(who):
    return call(f"printf 'wfm-%s\\n' 'my-map-{who}-{RUN}'", f"wfm-my-map-{who}-{RUN}\n")


STARTED = {"type": "event_msg", "payload": {"type": "task_started"}}
ABORTED = {"type": "event_msg", "payload": {"type": "turn_aborted"}}


def ended(message):
    return {"type": "event_msg", "payload": {"type": "task_complete", "last_agent_message": message}}


class Codex(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)

    def transcript(self, chat, rows, folder="sessions/2027/01/02", suffix="", minutes=0):
        path = self.home / ".codex" / folder / f"rollout-2027-01-02T08-54-53-{chat:036d}{suffix}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))
        os.utime(path, (time.time() - minutes * 60,) * 2)

    def runs(self, *args):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], env={"HOME": str(self.home)},
                              capture_output=True, text=True, check=True).stdout.splitlines()

    def free(self):
        return self.runs("--run", RUN)[-1]

    def test_a_working_child_holds_a_slot(self):
        self.transcript(1, [STARTED, *tagged("012")])
        self.assertEqual(self.runs("--run", RUN), [f"my-map run {RUN}: 1 active child thread(s) 012", "slots free: 2 of 3"])

    def test_a_finished_child_frees_its_slot(self):
        self.transcript(1, [STARTED, *tagged("012"), ended("DONE | the ticket")], folder="archived_sessions")
        self.transcript(2, [STARTED, *tagged("013"), ABORTED])
        self.assertEqual(self.free(), "slots free: 3 of 3")

    def test_a_reviewing_child_holds_its_slot_for_an_hour(self):
        self.transcript(1, [STARTED, *tagged("012"), ended("**REVIEWING** | the ticket")], minutes=50)
        self.transcript(2, [STARTED, *tagged("013"), ended("REVIEWING | the ticket")], minutes=70)
        self.assertEqual(self.free(), "slots free: 2 of 3")

    def test_a_silent_child_frees_its_slot(self):
        self.transcript(1, [STARTED, *tagged("012")], minutes=20)
        self.assertEqual(self.free(), "slots free: 3 of 3")

    def test_a_resumed_child_keeps_its_tag(self):
        self.transcript(1, [STARTED, *tagged("012"), ended("STOPPED | the ticket")], folder="archived_sessions", minutes=30)
        self.transcript(1, [STARTED], suffix="_resumed")
        self.assertEqual(self.free(), "slots free: 2 of 3")

    def test_a_brief_that_quotes_the_command_is_not_a_child(self):
        brief = f"Before anything else, run `printf 'wfm-%s\\n' 'my-map-012-{RUN}'` once."
        self.transcript(1, [STARTED, *tagged("master"), *call(brief, "task started", "call_2")])
        self.assertEqual(self.runs("--slug", "my-map"), [f"my-map run {RUN}: master, 0 active child thread(s) ", f"same map: {RUN}"])


if __name__ == "__main__":
    unittest.main()
