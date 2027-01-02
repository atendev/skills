"""Run: python3 test_usage_level.py"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("usage-level.py")
FIVE_RESET = "2026-01-01T05:00:00.000Z"
WEEK_RESET = "2026-01-06T00:00:00.000Z"


def run(text, *args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], input=text, capture_output=True, text=True, check=True).stdout.strip()


def reading(five, week, status="ok"):
    windows = [
        {"id": "five_hour", "utilization": five, "resetsAt": FIVE_RESET},
        {"id": "seven_day", "utilization": week, "resetsAt": WEEK_RESET},
    ]
    return run(json.dumps({"providers": {"claude": {"status": status, "windows": windows}}}))


def codex(*windows):
    windows = [{"id": i, "utilization": u, "resetsAt": WEEK_RESET} for i, u in windows]
    return run(json.dumps({"providers": {"codex": {"status": "ok", "windows": windows}}}), "--provider", "codex")


class UsageLevel(unittest.TestCase):
    def test_below_95(self):
        self.assertEqual(reading(0.94, 0.5), "OK 5-hour 94%")

    def test_at_95(self):
        self.assertEqual(reading(0.95, 0.5), f"WRAPUP 5-hour 95% resets {FIVE_RESET}")

    def test_at_97(self):
        self.assertEqual(reading(0.97, 0.5), f"STOP 5-hour 97% resets {FIVE_RESET}")

    def test_weekly_counts_from_97(self):
        self.assertEqual(reading(0.2, 0.93), "OK 5-hour 20%")
        self.assertEqual(reading(0.2, 0.97), f"STOP weekly 97% resets {WEEK_RESET}")

    def test_waits_for_the_later_reset(self):
        self.assertEqual(reading(0.96, 0.98), f"STOP 5-hour 96%, weekly 98% resets {WEEK_RESET}")

    def test_codex_weekly_window(self):
        self.assertEqual(codex(("weekly", 0.5)), "OK weekly 50%")
        self.assertEqual(codex(("weekly", 0.93)), "OK weekly 93%")
        self.assertEqual(codex(("weekly", 0.97)), f"STOP weekly 97% resets {WEEK_RESET}")

    def test_codex_plan_with_a_5_hour_window(self):
        self.assertEqual(codex(("five_hour", 0.96), ("weekly", 0.5)), f"WRAPUP 5-hour 96% resets {WEEK_RESET}")

    def test_codex_5_hour_limit_without_a_weekly_reading(self):
        self.assertEqual(codex(("five_hour", 0.98)), f"STOP 5-hour 98% resets {WEEK_RESET}")

    def test_codex_without_windows(self):
        self.assertEqual(codex(), "UNKNOWN")

    def test_unreadable(self):
        self.assertEqual(reading(0.99, 0.99, status="unknown"), "UNKNOWN")
        self.assertEqual(run(""), "UNKNOWN")
        self.assertEqual(run('{"providers": {}}'), "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
