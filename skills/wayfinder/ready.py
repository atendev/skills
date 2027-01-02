#!/usr/bin/env python3
"""List a Wayfinder map's open tickets and say which are ready.

Usage: ready.py MAP_DIR    (for example .plan/maps/<slug>)

Reads each ticket on disk, on its own wayfinder/<slug>-NNN branch and on the map's master
branch, so a claim or answer committed there counts. One line per open ticket, in number order:

  READY | 003 | grilling | Title | path [| needs branch B]
  CLAIMED | 004 | task | Title | path | by X since T [| on B] [| handoff] [| over a day old]
  WAITING | 005 | task | Title | path | on 003, 004
  GIVEN UP | 006 | task | Title | path

Migrated maps count deferred tickets separately and never offer them for dispatch.
With no current open tickets on a milestone map, report PLAN, INTEGRATE or VERIFY
before the counts. Only the map owner can confirm the demonstration passed.
"""

import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def git(cwd, *args):
    r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=False)
    return r.stdout if r.returncode == 0 else ""


def parse(text):
    meta, key = {}, None
    front = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    for line in front.group(1).splitlines() if front else []:
        if line.lstrip().startswith("- ") and key:
            meta[key] += " " + line.lstrip()[2:]
        elif ":" in line:
            key, _, value = line.partition(":")
            meta[key] = value.strip()

    def section(name):
        m = re.search(rf"^## {name}[ \t]*\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
        return bool(m and m.group(1).strip())

    title = re.search(r"^# (.+)$", text, re.MULTILINE)
    return {
        "type": meta.get("type", "?"),
        "blocked_by": [int(n) for n in re.findall(r"\d+", meta.get("blocked_by", ""))],
        "claimed_by": meta.get("claimed_by", ""),
        "claimed_at": meta.get("claimed_at", ""),
        "title": title.group(1).strip() if title else "",
        "answered": section("Answer"),
        "ruled_out": section("Ruled out"),
        "handoff": section("Handoff"),
        "given_up": bool(re.search(r"^Last child thread:", text, re.MULTILINE)),
    }


def stale(claimed_at):
    try:
        then = datetime.fromisoformat(claimed_at.replace("Z", "+00:00"))
    except ValueError:
        return False
    if not then.tzinfo:
        then = then.replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - then).total_seconds() > 86400


def ticket_number(path):
    return int(re.findall(r"^\d+", path.name)[0])


def first(copies, key):
    return next(((b, c) for b, c in copies if c[key]), None)


def deferred_tickets(document, tickets):
    later = document.partition("\n## Later milestones\n")[2].partition("\n## ")[0]
    lines = re.findall(r"^Deferred tickets:(.*)$", document, re.MULTILINE)
    if not lines:
        return set()
    if (
        len(lines) != 1
        or not re.search(r"^Deferred tickets:", later, re.MULTILINE)
        or "## Result" in document.splitlines()
    ):
        sys.exit("Use one Deferred tickets: line under Later milestones, before the final result")

    deferred = set()
    for item in lines[0].split(","):
        match = re.fullmatch(r"([0-9]+)(?:-([0-9]+))?", item.strip())
        if not match:
            sys.exit(f"Invalid deferred ticket number or range: {item}")
        start = int(match[1])
        end = int(match[2] or match[1])
        if end < start or end - start >= len(tickets):
            sys.exit(f"Invalid deferred range: {item}")
        for number in range(start, end + 1):
            t = tickets.get(number)
            if not t or t["answered"] or t["ruled_out"] or t["claim"] or t["handoff"] or t["given_up_here"]:
                sys.exit(f"Only open, unclaimed tickets without prior work can be deferred: {number:03d}")
            deferred.add(number)

    current = document.partition("\n## Current milestone\n")[2].partition("\n## ")[0]
    for number, t in tickets.items():
        if number in deferred:
            if f"](./tickets/{Path(t['path']).name})" in current:
                sys.exit(f"Current milestone links deferred ticket {number:03d}")
        elif not (t["answered"] or t["ruled_out"]):
            for dependency in t["blocked_by"]:
                if dependency in deferred:
                    sys.exit(f"Current ticket {number:03d} needs deferred ticket {dependency:03d}")
    return deferred


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    map_dir = Path(sys.argv[1]).resolve()
    index = map_dir / "map.md"
    document = index.read_text() if index.exists() else ""
    headings = set(document.splitlines())
    milestones = "## Completed milestones" in headings
    files = sorted((map_dir / "tickets").glob("[0-9]*.md"), key=ticket_number)
    if not files and not milestones:
        sys.exit(f"No tickets under {map_dir / 'tickets'}")
    root = git(map_dir, "rev-parse", "--show-toplevel").strip()
    refs = git(map_dir, "for-each-ref", "--format=%(refname:short)", "refs/heads/wayfinder/").split()
    branches = [b for b in refs if b.startswith(f"wayfinder/{map_dir.name}-")]

    tickets = {}
    for path in files:
        number = ticket_number(path)
        here = parse(path.read_text())
        copies = [(None, here)]
        for b in branches:
            if b not in (f"wayfinder/{map_dir.name}-{number:03d}", f"wayfinder/{map_dir.name}-master"):
                continue
            text = git(root, "show", f"{b}:{path.relative_to(root).as_posix()}")
            if text:
                copies.append((b, parse(text)))

        tickets[number] = {
            **here,
            "given_up_here": here["given_up"] and not here["claimed_by"],
            "path": path.relative_to(root).as_posix() if root else str(path),
            "answered": first(copies, "answered"),
            "ruled_out": first(copies, "ruled_out"),
            "claim": first(copies, "claimed_by"),
            "handoff": first(copies, "handoff"),
        }

    deferred = deferred_tickets(document, tickets) if milestones else set()
    counts = {"resolved": 0, "ruled out": 0, "open": 0}
    for number, t in tickets.items():
        if number in deferred:
            continue
        if t["ruled_out"]:
            counts["ruled out"] += 1
            continue
        if t["answered"]:
            counts["resolved"] += 1
            continue
        counts["open"] += 1
        head = f"{number:03d} | {t['type']} | {t['title']} | {t['path']}"
        waiting = [
            n for n in t["blocked_by"] if n not in tickets or not (tickets[n]["answered"] or tickets[n]["ruled_out"])
        ]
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
            elsewhere = sorted(
                {
                    tickets[n]["answered"][0]
                    for n in t["blocked_by"]
                    if tickets[n]["answered"] and tickets[n]["answered"][0]
                }
            )
            print(f"READY | {head}" + (f" | needs branch {', '.join(elsewhere)}" if elsewhere else ""))
    if milestones and not counts["open"]:
        pending = sorted(
            {
                result[0]
                for ticket in tickets.values()
                if (result := ticket["ruled_out"] or ticket["answered"]) and result[0]
            }
        )
        if pending:
            print("INTEGRATE | " + ", ".join(pending))
        elif "## Result" not in headings:
            current = document.partition("\n## Current milestone\n")[2].partition("\n## ")[0]
            if any(f"](./tickets/{path.name})" in current for path in files):
                print("VERIFY | Demonstrate the current milestone on this checkout")
            else:
                print("PLAN | Choose the next milestone within the requested scope")
    if deferred:
        counts["deferred"] = len(deferred)
    print(", ".join(f"{v} {k}" for k, v in counts.items()))


if __name__ == "__main__":
    main()
