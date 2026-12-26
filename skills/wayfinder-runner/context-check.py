#!/usr/bin/env python3
"""Print a thread's current context size and whether it passed the handoff limit.

Usage: context-check.py [MARKER] [--limit 200000]

With no MARKER the script reads this session's own transcript, found by
CLAUDE_CODE_SESSION_ID. A subagent shares its parent's session ID, so it echoes a tag
once with printf and passes it as MARKER; the script then finds the newest transcript
under ~/.claude/projects whose Bash call printed it.
Output is one line starting with OK, HANDOFF or UNKNOWN.
"""
import argparse
import glob
import json
import os
import time

PROJECTS = os.path.expanduser("~/.claude/projects")


def echoed(path, marker):
    with open(path, errors="replace") as f:
        for line in f:
            if marker not in line or "printf" not in line:
                continue
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            content = (d.get("message") or {}).get("content")
            if d.get("type") != "assistant" or not isinstance(content, list):
                continue
            for b in content:
                cmd = str((b.get("input") or {}).get("command", "")) if isinstance(b, dict) else ""
                if b.get("type") == "tool_use" and b.get("name") == "Bash" and "printf" in cmd and marker in cmd:
                    return True
    return False


def last_context(path):
    ctx = 0
    with open(path, errors="replace") as f:
        for line in f:
            if '"usage"' not in line:
                continue
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            u = (d.get("message") or {}).get("usage")
            if d.get("type") == "assistant" and u:
                ctx = u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
    return ctx


def tagged(marker):
    tail = marker.split("-", 1)[1] if marker.startswith(("wfm-", "wfs-")) else marker
    cutoff = time.time() - 12 * 3600
    paths = sorted((p for p in glob.glob(os.path.join(PROJECTS, "**", "*.jsonl"), recursive=True)
                    if os.path.getmtime(p) >= cutoff), key=os.path.getmtime, reverse=True)
    return next((p for p in paths if echoed(p, tail)), None)


def own_session():
    session = os.environ.get("CLAUDE_CODE_SESSION_ID")
    if not session:
        return None
    return next(iter(glob.glob(os.path.join(PROJECTS, "*", f"{session}.jsonl"))), None)


ap = argparse.ArgumentParser()
ap.add_argument("marker", nargs="?")
ap.add_argument("--limit", type=int, default=200000)
a = ap.parse_args()
path = tagged(a.marker) if a.marker else own_session()
ctx = last_context(path) if path else 0
if ctx:
    state = "HANDOFF" if ctx >= a.limit else "OK"
    print(f"{state} context {ctx // 1000}k of {a.limit // 1000}k limit")
else:
    what = f"echoed {a.marker} in the last 12 hours" if a.marker else "found for this session"
    print(f"UNKNOWN context size: no transcript {what}")
