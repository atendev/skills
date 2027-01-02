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

    def test_a_child_that_hides_the_command_output_holds_a_slot(self):
        command = f"printf 'wfm-%s\\n' 'my-map-012-{RUN}'"
        self.transcript(1, [STARTED, *call(command, "")])
        self.assertEqual(self.free(), "slots free: 2 of 3")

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
        brief = {"task": f"Before anything else, run `printf 'wfm-%s\\n' 'my-map-012-{RUN}'` once."}
        spawn = {"type": "custom_tool_call", "call_id": "call_1", "name": "exec",
                 "input": f"text(await tools.exec_command({{cmd:'git status'}})); text(await tools.mcp__t3_code__delegate_task({json.dumps(brief)}))"}
        self.transcript(1, [STARTED, {"type": "response_item", "payload": spawn}])
        self.assertEqual(self.runs("--run", RUN), ["slots free: 3 of 3"])

    def test_looking_up_a_delegate_tool_beside_the_tag_holds_a_slot(self):
        tag, output = tagged("012")
        tag["payload"]["input"] = "text(ALL_TOOLS.filter(x=>/delegate_task/.test(x.name))); " + tag["payload"]["input"]
        self.transcript(1, [STARTED, tag, output])
        self.assertEqual(self.free(), "slots free: 2 of 3")

    def test_a_master_is_listed_for_its_map(self):
        self.transcript(1, [STARTED, *tagged("master")])
        self.assertEqual(self.runs("--slug", "my-map"), [f"my-map run {RUN}: master, 0 active child thread(s) ", f"same map: {RUN}"])


class Claude(unittest.TestCase):
    def free(self, last):
        rows = [{"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Bash", "input": {"command": f"printf 'wfm-%s\\n' 'my-map-012-{RUN}'"}}]}}, last]
        with tempfile.TemporaryDirectory() as home:
            path = Path(home) / ".claude" / "projects" / "demo" / "session-1.jsonl"
            path.parent.mkdir(parents=True)
            path.write_text("".join(json.dumps(r) + "\n" for r in rows))
            return subprocess.run([sys.executable, "-I", str(SCRIPT), "--run", RUN], env={"HOME": home},
                                  capture_output=True, text=True, check=True).stdout.splitlines()[-1]

    def test_slots(self):
        def reply(text, stop):
            return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}], "stop_reason": stop}}
        self.assertEqual(self.free(reply("Running the tests", "tool_use")), "slots free: 2 of 3")
        self.assertEqual(self.free(reply("REVIEWING | the ticket", "end_turn")), "slots free: 2 of 3")
        self.assertEqual(self.free(reply("DONE | the ticket", "end_turn")), "slots free: 3 of 3")
        self.assertEqual(self.free({"type": "user", "message": {"content": "[Request interrupted by user]"}}), "slots free: 3 of 3")


if __name__ == "__main__":
    unittest.main()
