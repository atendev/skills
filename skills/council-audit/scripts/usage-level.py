#!/usr/bin/env python3
"""Say whether Claude or Codex usage allows new work.

Usage: ~/.bun/bin/bun ~/tools/jev-toolbox/usage-probe.ts --json | python3 -I usage-level.py [--provider codex]

Prints one line: `OK`, `WRAPUP` or `STOP` with the reading and the reset time, or
`UNKNOWN`. The limits match jev-toolbox's usage-hook: the 5-hour window wraps up
at 95% and stops at 97%, and the weekly window counts from 97%. A Codex plan can have
only the weekly window.
"""
import argparse
import json
import sys

WRAPUP_AT = 0.95
STOP_AT = 0.97
NAMES = {"five_hour": "5-hour", "seven_day": "weekly", "weekly": "weekly"}
FLOORS = {"five_hour": WRAPUP_AT, "seven_day": STOP_AT, "weekly": STOP_AT}
MAIN = {"claude": "five_hour", "codex": "weekly"}


def level(view, provider):
    reading = view["providers"][provider]
    used = {w["id"]: w for w in reading["windows"] if w["id"] in NAMES and w["utilization"] is not None}
    tripped = [w for i, w in used.items() if w["utilization"] >= FLOORS[i]]
    if reading["status"] != "ok" or (MAIN[provider] not in used and not tripped):
        return "UNKNOWN"
    shown = tripped or [used[MAIN[provider]]]
    text = ", ".join(f"{NAMES[w['id']]} {w['utilization'] * 100:.0f}%" for w in shown)
    if not tripped:
        return f"OK {text}"
    word = "STOP" if any(w["utilization"] >= STOP_AT for w in tripped) else "WRAPUP"
    reset = max((w["resetsAt"] for w in tripped if w["resetsAt"]), default="unknown")
    return f"{word} {text} resets {reset}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", choices=MAIN, default="claude")
    a = ap.parse_args()
    try:
        print(level(json.load(sys.stdin), a.provider))
    except (ValueError, KeyError, TypeError):
        print("UNKNOWN")
