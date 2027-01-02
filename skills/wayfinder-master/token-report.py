#!/usr/bin/env python3
"""Measure a time window in a solo chat or a tagged Wayfinder run.

Usage:
  token-report.py --since 2026-11-12T18:00:00Z [--baseline claude-opus-5-6] LABEL=MARKER [LABEL=MARKER ...]
  token-report.py --current --since START [--until END] [--json] [--compare BEFORE.json]

Each MARKER is a unique string the thread echoed once (see the skill's Token report
section). The script finds every transcript of that thread, since a thread that changed plan
has one in Claude Code and one in Codex, adds its native subagents, and sums usage per
model. The first LABEL is the master; the rest are children, in the order they started.
"""

import argparse
import glob
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import codex_chats

PROJECTS = os.path.expanduser("~/.claude/projects")
FIELDS = ("input", "cache_write_5m", "cache_write_1h", "cache_read", "output")


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def echoed_marker(path, marker):
    """True if this thread ran the marker's printf in its own Bash call.

    The master's transcript also contains every child's marker, inside the
    delegate_task briefs, so a plain text match tags every thread as the master.
    """
    tail = marker.removeprefix("wfm-")
    with open(path, errors="replace") as f:
        for line in f:
            if tail not in line:
                continue
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            content = (d.get("message") or {}).get("content")
            if d.get("type") != "assistant" or not isinstance(content, list):
                continue
            for b in content:
                if (
                    isinstance(b, dict)
                    and b.get("type") == "tool_use"
                    and b.get("name") == "Bash"
                    and "printf" in str((b.get("input") or {}).get("command", ""))
                    and tail in str((b.get("input") or {}).get("command", ""))
                ):
                    return True
    return False


def find_session(marker, since):
    cutoff = since.timestamp()
    return [
        p
        for p in glob.glob(os.path.join(PROJECTS, "*", "*.jsonl"))
        if os.path.getmtime(p) >= cutoff and echoed_marker(p, marker)
    ]


def read_usage(path, since, until):
    """Return {model: Counter}, call count, first timestamp, last context size."""
    by_msg: dict[str, tuple[str, str, dict]] = {}
    first = None
    with open(path, errors="replace") as f:
        for line in f:
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            if d.get("type") != "assistant":
                continue
            ts = d.get("timestamp")
            if not ts:
                continue
            msg = d.get("message") or {}
            u = msg.get("usage")
            if not u or not msg.get("model") or msg["model"].startswith("<"):
                continue
            # Claude can repeat one message across windows. Keep its first timestamp and final usage.
            key = msg.get("id") or f"row-{len(by_msg)}"
            if key in by_msg:
                ts = by_msg[key][0]
            by_msg[key] = (ts, msg["model"], u)
    totals: dict[str, dict[str, int]] = defaultdict(lambda: dict.fromkeys(FIELDS, 0))
    calls = last_ctx = 0
    for ts, model, u in sorted(by_msg.values(), key=lambda x: x[0]):
        if not since <= parse_ts(ts) < until:
            continue
        calls += 1
        first = first or ts
        cc = u.get("cache_creation") or {}
        w1h = cc.get("ephemeral_1h_input_tokens", 0)
        w5m = cc.get("ephemeral_5m_input_tokens", u.get("cache_creation_input_tokens", 0) - w1h)
        t = totals[model]
        t["input"] += u.get("input_tokens", 0)
        t["cache_write_5m"] += max(w5m, 0)
        t["cache_write_1h"] += w1h
        t["cache_read"] += u.get("cache_read_input_tokens", 0)
        t["output"] += u.get("output_tokens", 0)
        last_ctx = (
            u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
        )
    return totals, calls, first, last_ctx


def read_codex_usage(paths, since, until):
    """The same as read_usage, for one Codex chat."""
    totals: dict[str, dict[str, int]] = defaultdict(lambda: dict.fromkeys(FIELDS, 0))
    calls, first, last_ctx = 0, None, 0
    model, total = "unknown", None
    for path in reversed(paths):
        for row in codex_chats.rows(path):
            payload = row.get("payload") or {}
            if row.get("type") == "turn_context":
                model = payload["model"]
            if payload.get("type") != "token_count" or not payload.get("info"):
                continue
            # Codex can write the same call's count twice, and then its running total does not move.
            if payload["info"]["total_token_usage"] == total:
                continue
            total = payload["info"]["total_token_usage"]
            if not since <= parse_ts(row["timestamp"]) < until:
                continue
            u = payload["info"]["last_token_usage"]
            t = totals[model]
            writes = u.get("cache_write_input_tokens", 0)
            reads = u.get("cached_input_tokens", 0)
            t["input"] += u["input_tokens"] - reads - writes
            t["cache_write_5m"] += writes
            t["cache_read"] += reads
            t["output"] += u["output_tokens"]
            calls += 1
            first = first or row["timestamp"]
            last_ctx = u["input_tokens"]
    return totals, calls, first, last_ctx


def codex_threads(since, current_id=None):
    """Map each tag to its chats, and each chat to the files of the subagents it started."""
    tagged, subagents = defaultdict(list), defaultdict(list)
    for paths in codex_chats.chats():
        if os.path.getmtime(paths[0]) < since.timestamp():
            continue
        meta = next(codex_chats.rows(paths[-1]), {}).get("payload", {})
        if not meta.get("id"):
            continue
        root = meta.get("session_id", meta["id"])
        if current_id and meta["id"] == current_id:
            tagged["current"].append((current_id, paths))
        elif root != meta["id"]:
            subagents[root].append(paths)
        elif not current_id:
            tag = codex_chats.tag(paths)
            if tag:
                tagged[f"wfm-{'-'.join(tag)}"].append((meta["id"], paths))
    return tagged, subagents


def cost(t, p):
    return sum(t[k] * p[k] for k in FIELDS) / 1e6


def fmt(n):
    return f"{n:,}"


def collect(threads, since, until, current):
    rows, children, missing = [], [], []
    seen = set()
    codex_id = os.getenv("CODEX_THREAD_ID") if current else None
    claude_id = os.getenv("CLAUDE_CODE_SESSION_ID") if current and not codex_id else None
    codex, codex_subagents = ({}, {}) if claude_id else codex_threads(since, codex_id)
    for i, (marker, label) in enumerate(threads.items()):
        if current:
            sessions = glob.glob(os.path.join(PROJECTS, "*", glob.escape(claude_id) + ".jsonl")) if claude_id else []
        else:
            sessions = find_session(marker, since)
        parts = []
        for s in sessions:
            if s in seen:
                continue
            seen.add(s)
            parts.append((label, False, read_usage(s, since, until)))
            sub = os.path.join(os.path.dirname(s), os.path.basename(s)[:-6])
            parts += [
                (label, True, read_usage(p, since, until))
                for p in glob.glob(os.path.join(sub, "**", "*.jsonl"), recursive=True)
            ]
        for chat, paths in codex.get(marker, []):
            parts.append((label, False, read_codex_usage(paths, since, until)))
            parts += [(label, True, read_codex_usage(p, since, until)) for p in codex_subagents[chat]]
        own = sorted((p for _, helper, p in parts if not helper and p[1]), key=lambda p: p[2])
        if not own:
            missing.append(label)
        elif i > 0:
            children.append((sum(p[1] for p in own), own[0][2], own[-1][3]))
        rows.extend(parts)
    return rows, children, missing


def measure(parts, since, until):
    totals = dict.fromkeys(FIELDS, 0)
    calls = helpers = 0
    for _, helper, (models, count, _, _) in parts:
        calls += count
        for usage in models.values():
            for key in FIELDS:
                totals[key] += usage[key]
            if helper:
                helpers += sum(usage.values())
    return {
        "elapsed_seconds": round((until - since).total_seconds(), 3),
        "calls": calls,
        "tokens": sum(totals.values()),
        "uncached_input": totals["input"] + totals["cache_write_5m"] + totals["cache_write_1h"],
        "cache_read": totals["cache_read"],
        "output": totals["output"],
        "native_helper_tokens": helpers,
    }


def utc(value):
    dt = parse_ts(value)
    return dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", type=utc, required=True, help="ISO start, inclusive")
    ap.add_argument("--until", type=utc, default=datetime.now(timezone.utc), help="ISO end, exclusive (default now)")
    ap.add_argument("--current", action="store_true", help="use this chat instead of dispatcher tags")
    ap.add_argument("--json", action="store_true", help="print only an aggregate snapshot")
    ap.add_argument("--compare", type=argparse.FileType("r"), help="earlier --json snapshot for equivalent work")
    ap.add_argument("--baseline", default="claude-opus-5-6", help="model every ticket would use without routing")
    ap.add_argument("--prices", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "prices.json"))
    ap.add_argument("threads", nargs="*", metavar="LABEL=MARKER")
    a = ap.parse_args()
    if a.since >= a.until:
        ap.error("--until must follow --since")
    if a.current == bool(a.threads):
        ap.error("choose --current or LABEL=MARKER entries")
    threads: dict[str, str] = {}
    for spec in a.threads:
        label, _, marker = spec.rpartition("=")
        if not label or not marker:
            ap.error("each thread needs LABEL=MARKER")
        threads.setdefault(marker, label)
    if a.current:
        if not (os.getenv("CODEX_THREAD_ID") or os.getenv("CLAUDE_CODE_SESSION_ID")):
            ap.error("--current needs CODEX_THREAD_ID or CLAUDE_CODE_SESSION_ID")
        threads["current"] = "current"
    parts, children, missing = collect(threads, a.since, a.until, a.current)
    metrics = measure(parts, a.since, a.until)
    snapshot = {
        "since": a.since.isoformat(),
        "until": a.until.isoformat(),
        "metrics": metrics,
        "models": sorted({m for _, _, (models, *_) in parts for m in models}),
        "missing": missing,
        "scope": "selected chats and native helpers only",
    }
    if a.compare:
        try:
            before = json.load(a.compare)
            changes = {k: round(v - before["metrics"][k], 3) for k, v in metrics.items()}
            incomplete = before["missing"]
        except (ValueError, KeyError, TypeError):
            ap.error("--compare expects an earlier --json snapshot")
        if missing or incomplete:
            ap.error("cannot compare windows missing usage for requested threads")
        snapshot["change"] = changes
    if a.json:
        print(json.dumps(snapshot))
        return
    print(
        f"Window {a.since.isoformat()} to {a.until.isoformat()}: " + ", ".join(f"{k}={v}" for k, v in metrics.items())
    )
    print("Elapsed time includes waits. Tokens include cache reads and native helpers. Untagged T3 delegates excluded.")
    if a.compare:
        print("Change vs earlier window: " + ", ".join(f"{k}={v:+}" for k, v in snapshot["change"].items()))

    print_costs(parts, children, missing, a.prices, a.baseline)


def print_costs(parts, children, missing, price_file, baseline):
    with open(price_file) as f:
        prices = {k: v for k, v in json.load(f).items() if not k.startswith("_")}
    base = prices.get(baseline)
    rows = [(lab, helper, model, t) for lab, helper, (totals, *_) in parts for model, t in totals.items()]

    print("| Thread | Model | Input | Cache write | Cache read | Output | Cost (USD) |")
    print("|---|---|--:|--:|--:|--:|--:|")
    actual = baseline_cost = 0.0
    unpriced = set()
    for label, helper, model, t in rows:
        lab = f"{label} subagents" if helper else label
        p = prices.get(model)
        if p is None:
            unpriced.add(model)
            c = "n/a"
        else:
            cv = cost(t, p)
            actual += cv
            baseline_cost += cost(t, base) if base and not helper else cv
            c = f"{cv:.2f}"
        print(
            f"| {lab} | {model} | {fmt(t['input'])} | {fmt(t['cache_write_5m'] + t['cache_write_1h'])} | {fmt(t['cache_read'])} | {fmt(t['output'])} | {c} |"
        )
    heading = "Priced subtotal" if unpriced or missing else "Total cost"
    print(f"\n{heading}: ${actual:.2f}")
    if children and base:
        if not unpriced and not missing:
            print(
                f"Routing estimate: ${baseline_cost - actual:.2f} vs pricing the same main-thread tokens at {baseline}."
            )
        extra, carried = 0, 0
        for calls, _, ctx in sorted(children, key=lambda c: c[1]):
            extra += calls * carried
            carried += ctx
        print(f"Fresh-context savings: about {fmt(extra)} cache-read tokens estimated for the observed children.")

    if unpriced:
        print(f"\nNo price for {', '.join(sorted(unpriced))}. Add it to prices.json.")
    if missing:
        print(f"Not found: {', '.join(missing)}. No usage in this window.")


if __name__ == "__main__":
    sys.exit(main())
