"""Run: python3 test_switch_thread.py"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("switch-thread.py")
TARGET = json.dumps({"providerInstanceId": "codex", "model": "gpt-6.2-sol", "options": {"reasoningEffort": "high"}})
CONFIGURE = ["thread", "configure", "thread-1", "--provider", "codex", "--model", "gpt-6.2-sol", "--option", "reasoningEffort=high"]
# Logs each call, and answers it with the next line of the answers file, where an empty line is success.
FAKE_T3 = """#!/usr/bin/env python3
import json, sys
from pathlib import Path
here = Path(__file__).parent
with open(here / "calls", "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
first, _, rest = (here / "answers").read_text().partition("\\n")
(here / "answers").write_text(rest)
if first:
    sys.exit(first)
"""


class SwitchThread(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        self.t3 = self.dir / "t3"
        self.t3.write_text(FAKE_T3)
        self.t3.chmod(0o755)

    def switch(self, answers, *args, expected_sends=1):
        """The calls T3 got, up to the last message it was sent."""
        (self.dir / "answers").write_text("\n".join(answers) + "\n")
        subprocess.run([sys.executable, "-I", str(SCRIPT), "--poll", "0.01", *args, "thread-1", TARGET], input="go on\n",
                       env={**os.environ, "HOME": str(self.dir), "T3CODE_CLI_PATH": str(self.t3)}, text=True, check=True, capture_output=True)
        for _ in range(500):
            calls = [json.loads(line) for line in (self.dir / "calls").read_text().splitlines()] if (self.dir / "calls").exists() else []
            sends = sum(c[1] == "send" for c in calls)
            if sends == expected_sends:
                return calls
            time.sleep(0.01)
        self.fail(f"no message sent: {calls}")

    def test_it_waits_for_the_turn_to_end(self):
        busy = "Thread thread-1 has an active turn."
        self.assertEqual(self.switch([busy, busy, ""]), [CONFIGURE, CONFIGURE, CONFIGURE, ["thread", "send", "thread-1", "go on\n"]])

    def test_a_failed_send_is_tried_again(self):
        send = ["thread", "send", "thread-1", "go on\n"]
        self.assertEqual(self.switch(["", "offline", ""], expected_sends=2), [CONFIGURE, send, send])

    def test_a_send_that_never_works_is_logged(self):
        self.switch([""] + ["offline"] * 200, "--timeout", "0.2")
        log = self.dir / ".cache/switch-thread.log"
        for _ in range(500):
            if log.exists() and log.read_text():
                break
            time.sleep(0.01)
        self.assertIn("thread-1: offline", log.read_text())

    def test_a_refused_model_is_reported_to_the_thread(self):
        *tries, (_, _, _, message) = self.switch(["Unknown model."])
        self.assertEqual(tries, [CONFIGURE])
        self.assertIn("could not move to gpt-6.2-sol: Unknown model.", message)

    def test_a_turn_that_never_ends_is_reported(self):
        *_, (_, _, _, message) = self.switch(["has an active turn"] * 200, "--timeout", "0.2")
        self.assertIn("could not move to gpt-6.2-sol: has an active turn", message)


if __name__ == "__main__":
    unittest.main()
