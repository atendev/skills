"""Run: python3 test_context_check.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("context-check.py")
CHAT = "01a2d3ad-7631-7151-86de-4782cba2adde"


def tokens(used, window=475000):
    return {"type": "event_msg", "payload": {"type": "token_count", "info": {
        "total_token_usage": {"input_tokens": 9_000_000},
        "last_token_usage": {"input_tokens": used, "cached_input_tokens": used - 1000},
        "model_context_window": window,
    }}}


class Codex(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)

    def transcript(self, folder, rows, suffix="", age=0):
        path = self.home / ".codex" / folder / f"rollout-2027-01-02T08-54-53-{CHAT}{suffix}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))
        os.utime(path, (path.stat().st_mtime - age,) * 2)

    def check(self, *args):
        env = {"HOME": str(self.home), "CODEX_THREAD_ID": CHAT}
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], env=env, capture_output=True, text=True, check=True).stdout.strip()

    def test_reads_the_last_request(self):
        self.transcript("sessions/2027/01/02", [tokens(310000), tokens(62788)])
        self.assertEqual(self.check(), "OK context 62k of 300k limit")

    def test_over_the_limit(self):
        self.transcript("sessions/2027/01/02", [tokens(300000)])
        self.assertEqual(self.check(), "HANDOFF context 300k of 300k limit")
        self.assertEqual(self.check("--next-ticket"), "FRESH context 300k of 300k limit")

    def test_next_ticket_reserves_room_inside_the_model_window(self):
        self.transcript("sessions/2027/01/02", [tokens(100000, window=250000)])
        self.assertEqual(self.check(), "OK context 100k of 200k limit")
        self.assertEqual(self.check("--next-ticket"), "FRESH context 100k of 200k limit")

    def test_hands_off_before_a_small_window_fills(self):
        self.transcript("sessions/2027/01/02", [tokens(210000, window=258400)])
        self.assertEqual(self.check(), "HANDOFF context 210k of 206k limit")

    def test_a_tag_still_reads_this_chat(self):
        self.transcript("sessions/2027/01/02", [tokens(100000)])
        self.assertEqual(self.check("wfs-map-003-1-1798842210", "--limit", "100000"), "HANDOFF context 100k of 100k limit")

    def test_a_resumed_chat_uses_its_newest_file(self):
        self.transcript("archived_sessions", [tokens(250000)], age=60)
        self.transcript("sessions/2027/01/02", [tokens(40000)], suffix="_01a2d3ae-3c47-7aa1-a6be-05403a05346e")
        self.assertEqual(self.check(), "OK context 40k of 300k limit")

    def test_a_reading_without_a_window_keeps_the_usual_limit(self):
        self.transcript("sessions/2027/01/02", [tokens(62788, window=None)])
        self.assertEqual(self.check(), "OK context 62k of 300k limit")

    def test_no_reading_yet(self):
        self.transcript("sessions/2027/01/02", [{"type": "event_msg", "payload": {"type": "token_count", "info": None}}])
        self.assertEqual(self.check(), "UNKNOWN context size: no transcript found for this session")
        self.assertTrue(self.check("--next-ticket").startswith("UNKNOWN"))


class Claude(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        path = self.home / ".claude" / "projects" / "demo" / "session-1.jsonl"
        path.parent.mkdir(parents=True)
        path.write_text("".join(json.dumps({"type": "assistant", "message": m}) + "\n" for m in [
            {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": "printf 'wfm-%s\\n' 'my-map-012-1798842210'"}}]},
            {"content": [], "usage": {"input_tokens": 10, "cache_creation_input_tokens": 990, "cache_read_input_tokens": 300000}},
        ]))

    def check(self, *args, **env):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], env={"HOME": str(self.home), **env},
                              capture_output=True, text=True, check=True).stdout.strip()

    def test_own_session(self):
        self.assertEqual(self.check(CLAUDE_CODE_SESSION_ID="session-1"), "HANDOFF context 301k of 300k limit")

    def test_tag(self):
        tag = "wfm-my-map-012-1798842210"
        self.assertEqual(self.check(tag, "--limit", "400000"), "OK context 301k of 400k limit")

    def test_next_ticket_on_a_tagged_thread(self):
        args = ("wfm-my-map-012-1798842210", "--next-ticket", "--limit")
        self.assertEqual(self.check(*args, "400000"), "FRESH context 301k of 400k limit")
        self.assertEqual(self.check(*args, "410000"), "OK context 301k of 410k limit")


if __name__ == "__main__":
    unittest.main()
