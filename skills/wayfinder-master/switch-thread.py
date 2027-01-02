#!/usr/bin/env python3
"""Move a T3 thread to another model once its turn ends, then send it a message.

Usage: switch-thread.py THREAD_ID TARGET_JSON < message

TARGET_JSON is what pick-model.ts prints after PICK. T3 refuses to change a thread's
provider while a turn runs, so a detached copy of this script keeps trying after the
thread that called it ends its turn. If the change fails, the thread gets a message that
says so and stays on its old model. If the message cannot be sent either, LOG says why.
"""
import argparse
import json
import os
import subprocess
import sys
import time

T3 = os.environ.get("T3CODE_CLI_PATH") or "t3"
LOG = os.path.expanduser("~/.cache/switch-thread.log")

ap = argparse.ArgumentParser()
ap.add_argument("thread")
ap.add_argument("target", type=json.loads)
ap.add_argument("--poll", type=float, default=2)
ap.add_argument("--timeout", type=float, default=600)
ap.add_argument("--message", help="set for the detached copy")
a = ap.parse_args()

if a.message is None:
    subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), *sys.argv[1:], "--message", sys.stdin.read()],
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    print(f"This thread moves to {a.target['model']} when this turn ends. End it now.")
    sys.exit()

configure = [T3, "thread", "configure", a.thread, "--provider", a.target["providerInstanceId"], "--model", a.target["model"]]
for option in a.target["options"].items():
    configure += ["--option", "=".join(option)]


def t3(command, retry):
    """Run a command until it works, `retry` rejects its error or time runs out. Returns the error, or None."""
    deadline = time.time() + a.timeout
    while True:
        r = subprocess.run(command, capture_output=True, text=True)
        if r.returncode == 0:
            return None
        error = (r.stderr or r.stdout).strip()
        if not retry(error) or time.time() > deadline:
            return error
        time.sleep(a.poll)


error = t3(configure, retry=lambda e: "active turn" in e)
message = a.message if error is None else (
    f"This thread could not move to {a.target['model']}: {error}\nYou are still on your old model. "
    "Do not try to switch again in this run.")
unsent = t3([T3, "thread", "send", a.thread, message], retry=lambda e: True)
if unsent is not None:
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} {a.thread}: {unsent}\n")
