#!/usr/bin/env python3
"""Say whether Claude usage allows new work.

Usage: bun ~/tools/jev-toolbox/usage-probe.ts --json | python3 -I usage-level.py

Prints one line: `OK`, `WRAPUP` or `STOP` with the reading and the reset time, or
`UNKNOWN`. The limits match jev-toolbox's usage-hook: the 5-hour window wraps up
at 93% and stops at 97%, and the weekly window counts from 97%.
"""
import json
import sys

WRAPUP_AT = 0.93
STOP_AT = 0.97
NAMES = {"five_hour": "5-hour", "seven_day": "weekly"}


def level(view):
    claude = view["providers"]["claude"]
    used = {w["id"]: w for w in claude["windows"] if w["id"] in NAMES and w["utilization"] is not None}
    if claude["status"] != "ok" or "five_hour" not in used:
        return "UNKNOWN"
    floor = {"five_hour": WRAPUP_AT, "seven_day": STOP_AT}
    tripped = [w for i, w in used.items() if w["utilization"] >= floor[i]]
    shown = tripped or [used["five_hour"]]
    reading = ", ".join(f"{NAMES[w['id']]} {w['utilization'] * 100:.0f}%" for w in shown)
    if not tripped:
        return f"OK {reading}"
    word = "STOP" if any(w["utilization"] >= STOP_AT for w in tripped) else "WRAPUP"
    reset = max((w["resetsAt"] for w in tripped if w["resetsAt"]), default="unknown")
    return f"{word} {reading} resets {reset}"


if __name__ == "__main__":
    try:
        print(level(json.load(sys.stdin)))
    except (ValueError, KeyError, TypeError):
        print("UNKNOWN")
