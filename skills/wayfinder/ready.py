#!/usr/bin/env python3
"""List a Wayfinder map's open tickets and say which are ready.

Usage: ready.py MAP_DIR    (for example .plan/maps/<slug>)

Reads each ticket on disk, on its own wayfinder/<slug>-NNN branch and on the map's master
branch, so a claim or answer committed there counts. One line per open ticket, in number order:

  READY | 003 | grilling | Title | path [| needs branch B]
  CLAIMED | 004 | task | Title | path | by X since T [| on B] [| handoff] [| over a day old]
  WAITING | 005 | task | Title | path | on 003, 004
  GIVEN UP | 006 | task | Title | path

The last line counts resolved, ruled out and open tickets.
"""
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def git(cwd, *args):
    r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def parse(text):
    meta, key = {}, None
    front = re.match(r"---\n(.*?)\n---\n", text, re.S)
    for line in front.group(1).splitlines() if front else []:
        if line.lstrip().startswith("- ") and key:
            meta[key] += " " + line.lstrip()[2:]
        elif ":" in line:
            key, _, value = line.partition(":")
            meta[key] = value.strip()

    def section(name):
        m = re.search(rf"^## {name}[ \t]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        return bool(m and m.group(1).strip())

    title = re.search(r"^# (.+)$", text, re.M)
    return {
        "type": meta.get("type", "?"),
        "blocked_by": [int(n) for n in re.findall(r"\d+", meta.get("blocked_by", ""))],
        "claimed_by": meta.get("claimed_by", ""),
        "claimed_at": meta.get("claimed_at", ""),
        "title": title.group(1).strip() if title else "",
        "answered": section("Answer"),
        "ruled_out": section("Ruled out"),
        "handoff": section("Handoff"),
        "given_up": bool(re.search(r"^Last child thread:", text, re.M)),
    }


def stale(claimed_at):
    try:
        then = datetime.fromisoformat(claimed_at.replace("Z", "+00:00"))
    except ValueError:
        return False
    if not then.tzinfo:
        then = then.replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - then).total_seconds() > 86400


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    map_dir = Path(sys.argv[1]).resolve()
    files = sorted((map_dir / "tickets").glob("[0-9]*.md"), key=lambda p: int(re.match(r"\d+", p.name).group()))
    if not files:
        sys.exit(f"No tickets under {map_dir / 'tickets'}")
    root = git(map_dir, "rev-parse", "--show-toplevel").strip()
    refs = git(map_dir, "for-each-ref", "--format=%(refname:short)", "refs/heads/wayfinder/").split()
    branches = [b for b in refs if b.startswith(f"wayfinder/{map_dir.name}-")]

    tickets = {}
    for path in files:
        number = int(re.match(r"\d+", path.name).group())
        here = parse(path.read_text())
        copies = [(None, here)]
        for b in branches:
            if b not in (f"wayfinder/{map_dir.name}-{number:03d}", f"wayfinder/{map_dir.name}-master"):
                continue
            text = git(root, "show", f"{b}:{path.relative_to(root).as_posix()}")
            if text:
                copies.append((b, parse(text)))

        def first(key):
            return next(((b, c) for b, c in copies if c[key]), None)

        tickets[number] = {
            **here,
            "given_up_here": here["given_up"] and not here["claimed_by"],
            "path": path.relative_to(root).as_posix() if root else str(path),
            "answered": first("answered"),
            "ruled_out": first("ruled_out"),
            "claim": first("claimed_by"),
            "handoff": first("handoff"),
        }

    counts = {"resolved": 0, "ruled out": 0, "open": 0}
    for number, t in tickets.items():
        if t["ruled_out"]:
            counts["ruled out"] += 1
            continue
        if t["answered"]:
            counts["resolved"] += 1
            continue
        counts["open"] += 1
        head = f"{number:03d} | {t['type']} | {t['title']} | {t['path']}"
        waiting = [n for n in t["blocked_by"] if n not in tickets or not (tickets[n]["answered"] or tickets[n]["ruled_out"])]
        if t["given_up_here"]:
            print(f"GIVEN UP | {head}")
        elif t["claim"]:
            branch, c = t["claim"]
            extra = f" | by {c['claimed_by']} since {c['claimed_at']}"
            extra += f" | on {branch}" if branch else ""
            extra += " | handoff" if t["handoff"] else ""
            extra += " | over a day old" if stale(c["claimed_at"]) else ""
            print(f"CLAIMED | {head}{extra}")
        elif waiting:
            print(f"WAITING | {head} | on {', '.join(f'{n:03d}' for n in waiting)}")
        else:
            elsewhere = sorted({
                tickets[n]["answered"][0] for n in t["blocked_by"]
                if tickets[n]["answered"] and tickets[n]["answered"][0]
            })
            print(f"READY | {head}" + (f" | needs branch {', '.join(elsewhere)}" if elsewhere else ""))
    print(", ".join(f"{v} {k}" for k, v in counts.items()))


if __name__ == "__main__":
    main()
