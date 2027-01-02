#!/usr/bin/env python3
"""Move a T3 thread to another model once its turn ends, then send it a message.

Usage: switch-thread.py THREAD_ID TARGET_JSON < message

TARGET_JSON is what pick-model.ts prints after PICK. T3 refuses to change a thread's
provider while a turn runs, so a detached copy of this script keeps trying after the
thread that called it ends its turn. If the change fails, the thread gets a message that
says so and stays on its old model.
"""
import argparse
import json
import os
import subprocess
import sys
import time

T3 = os.environ.get("T3CODE_CLI_PATH") or "t3"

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
deadline = time.time() + a.timeout
while True:
    r = subprocess.run(configure, capture_output=True, text=True)
    error = (r.stderr or r.stdout).strip()
    if r.returncode == 0 or "active turn" not in error or time.time() > deadline:
        break
    time.sleep(a.poll)
message = a.message if r.returncode == 0 else (
    f"This thread could not move to {a.target['model']}: {error}\nYou are still on your old model. "
    "Do not try to switch again in this run.")
subprocess.run([T3, "thread", "send", a.thread, message])
