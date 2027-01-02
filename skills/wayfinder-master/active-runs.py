#!/usr/bin/env python3
"""Show wayfinder-master runs across all projects and one run's free child-thread slots.

Usage: active-runs.py [--minutes 15] [--per-master 3] [--slug SLUG] [--run RUN]

Claude Code and Codex transcripts both count. Each ticket counts through its newest tagged
transcript. That transcript is active when it changed within the window and its last turn
did not end (an end_turn reply, a task_complete event or an interruption), so finished,
handed-off and cancelled children free their slot at once. A turn that ended on
`REVIEWING` is still active for up to 60 minutes: the child waits for its council.
Masters are listed when their transcript changed within 120 minutes, since a master sits
idle while its children work. Each master has its own budget of --per-master children.
With --slug, a line "same map: <run>" flags another master on that map (--run excludes
this thread's own run). With --run, the last line is "slots free: N of M" for that run.
"""
import argparse
import glob
import json
import os
import re
import time

PROJECTS = os.path.expanduser("~/.claude/projects")
TAG = re.compile(r"printf 'wfm-%s\\n' '([A-Za-z0-9._-]+)-(master|\d+)-(\d+)'")
CODEX = os.path.expanduser("~/.codex")
# Codex runs commands from a script, so the quotes and the backslash can arrive escaped.
CODEX_TAG = re.compile(r"""printf \\*['"]wfm-%s\\+n\\*['"] \\*['"]([A-Za-z0-9._-]+)-(master|\d+)-(\d+)""")
BRIEFING = re.compile(r"(?:delegate_task|spawn_agent|t3_thread_send|t3_thread_launch|create_threads)\s*\(")

ap = argparse.ArgumentParser()
ap.add_argument("--minutes", type=int, default=15)
ap.add_argument("--per-master", type=int, default=3)
ap.add_argument("--slug", default="")
ap.add_argument("--run", default="")
a = ap.parse_args()
now = time.time()


def scan(path):
    tag, last = None, None
    with open(path, errors="replace") as f:
        for line in f:
            if '"user"' not in line and '"assistant"' not in line:
                continue
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            if d.get("type") not in ("user", "assistant"):
                continue
            last = d
            content = (d.get("message") or {}).get("content")
            if tag or d["type"] != "assistant" or not isinstance(content, list):
                continue
            for b in content:
                if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "Bash":
                    m = TAG.search(str((b.get("input") or {}).get("command", "")))
                    if m:
                        tag = m.groups()
                        break
    return tag, last


def text_of(msg):
    content = msg.get("content")
    if isinstance(content, str):
        return content
    return " ".join(str(b.get("text", "")) for b in content or [] if isinstance(b, dict))


def reviewing(last):
    return bool(last) and last["type"] == "assistant" and text_of(
        last.get("message") or {}).lstrip("* \n").startswith("REVIEWING")


def turn_ended(last):
    if not last:
        return True
    msg = last.get("message") or {}
    if last["type"] == "assistant":
        return msg.get("stop_reason") == "end_turn" and not reviewing(last)
    return "[Request interrupted" in text_of(msg)


def codex_chats():
    """Each Codex chat's files, newest first: resuming a chat starts a new file, and T3 archives a delegated chat when its task ends."""
    chats = {}
    for folder in ("sessions", "archived_sessions"):
        for p in glob.glob(os.path.join(CODEX, folder, "**", "rollout-*.jsonl"), recursive=True):
            chats.setdefault(os.path.basename(p)[28:64], []).append(p)
    return [sorted(paths, key=os.path.getmtime, reverse=True) for paths in chats.values()]


def codex_rows(path):
    with open(path, errors="replace") as f:
        for line in f:
            try:
                yield json.loads(line).get("payload") or {}
            except json.JSONDecodeError:
                continue


def codex_tag(paths):
    """The first tag the chat ran. A call that briefs another chat can quote the command, so it does not count."""
    for path in reversed(paths):
        for row in codex_rows(path):
            if row.get("type") != "custom_tool_call" or BRIEFING.search(row["input"]):
                continue
            m = CODEX_TAG.search(row["input"])
            if m:
                return m.groups()
    return None


def codex_status(path):
    """"working", "reviewing" or "ended"."""
    status = "ended"
    for row in codex_rows(path):
        if row.get("type") == "task_started":
            status = "working"
        elif row.get("type") == "turn_aborted":
            status = "ended"
        elif row.get("type") == "task_complete":
            waiting = (row["last_agent_message"] or "").lstrip("* \n").startswith("REVIEWING")
            status = "reviewing" if waiting else "ended"
    return status


runs = {}
newest = {}


def record(tag, mtime, status):
    slug, who, run = tag
    r = runs.setdefault((slug, run), {"master": False, "children": set()})
    if who == "master":
        r["master"] = True
    elif mtime > newest.get(tag, (0, None))[0]:
        newest[tag] = (mtime, status)


for p in glob.glob(os.path.join(PROJECTS, "**", "*.jsonl"), recursive=True):
    mtime = os.path.getmtime(p)
    if now - mtime > 120 * 60:
        continue
    with open(p, errors="replace") as f:
        if "printf 'wfm-" not in f.read():
            continue
    tag, last = scan(p)
    if tag:
        record(tag, mtime, "reviewing" if reviewing(last) else "ended" if turn_ended(last) else "working")
for paths in codex_chats():
    mtime = os.path.getmtime(paths[0])
    if now - mtime > 120 * 60:
        continue
    tag = codex_tag(paths)
    if tag:
        record(tag, mtime, codex_status(paths[0]))
for (slug, who, run), (mtime, status) in newest.items():
    window = max(a.minutes, 60) if status == "reviewing" else a.minutes
    if now - mtime <= window * 60 and status != "ended":
        runs[(slug, run)]["children"].add(who)
for (slug, run), r in sorted(runs.items()):
    print(f"{slug} run {run}: {'master, ' if r['master'] else ''}{len(r['children'])} active child thread(s) {' '.join(sorted(r['children']))}")
    if a.slug and slug == a.slug and r["master"] and run != a.run:
        print(f"same map: {run}")
if a.run:
    mine = sum(len(r["children"]) for (s, run), r in runs.items() if run == a.run)
    print(f"slots free: {max(a.per_master - mine, 0)} of {a.per_master}")
