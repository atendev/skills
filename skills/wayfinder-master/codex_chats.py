"""Find Codex chats and the wayfinder tag each one ran."""

import glob
import json
import os
import re
from collections.abc import Iterator

CODEX = os.path.expanduser("~/.codex")
# Codex runs commands from a script, so the quotes and the backslash can arrive escaped.
TAG = re.compile(r"""printf \\*['"]wfm-%s\\+n\\*['"] \\*['"]([A-Za-z0-9._-]+)-(master|\d+)-(\d+)""")
BRIEFING = re.compile(r"(?:delegate_task|spawn_agent|t3_thread_send|t3_thread_launch|create_threads)\s*\(")


def chats():
    """Each Codex chat's files, newest first: resuming a chat starts a new file, and T3 archives a delegated chat when its task ends."""
    found: dict[str, list[str]] = {}
    for folder in ("sessions", "archived_sessions"):
        for p in glob.glob(os.path.join(CODEX, folder, "**", "rollout-*.jsonl"), recursive=True):
            found.setdefault(os.path.basename(p)[28:64], []).append(p)
    return [sorted(paths, key=os.path.getmtime, reverse=True) for paths in found.values()]


def rows(path) -> Iterator[dict]:
    with open(path, errors="replace") as f:
        for line in f:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def tag(paths):
    """The first tag the chat ran. A call that briefs another chat can quote the command, so it does not count."""
    for path in reversed(paths):
        for row in rows(path):
            payload = row.get("payload") or {}
            if payload.get("type") != "custom_tool_call" or BRIEFING.search(payload["input"]):
                continue
            m = TAG.search(payload["input"])
            if m:
                return m.groups()
    return None
