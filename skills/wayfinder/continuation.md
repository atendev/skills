# Continuing a map

Running alone, a bare runner command or a map name alone means the first ready ticket. A named ticket means that ticket. Creating a requested map alone ends after planning. Modes do not expand the request. Continue automatically only for an explicit list, milestone or broader outcome. A resumed ticket keeps the original scope.

After recording a ticket, refresh the map and run `ready.py` again for any remaining work. Keep the requested order and stop at the requested outcome. A project or map that requires separate sessions takes precedence. Reassess parallel work at each milestone.

Continue in this thread when all of these hold:

- The next ticket is `READY` on the same map. It builds on the last result or needs the same decisions or code. Sharing a map alone is insufficient.
- The checkout is clean (or matches the local runner's recorded working state), the base is clear and all required checks and approvals for the previous ticket are complete. A new thread cannot clear a blocker.
- The same model and role still fit. No pending usage limit, handoff or repeated loss of context.
- `python3 -I ~/.claude/skills/wayfinder-runner/context-check.py --next-ticket` returns `OK`. This reserves 100k tokens below the existing limit. `FRESH` or `UNKNOWN` means use a new thread for the next ticket.

At every new ticket, recheck readiness on its intended base before claiming. Start a new diff from that base. Reset review rounds, attempts and approvals. Keep useful facts, verify them against current files and complete the ticket's own checks, answer and any required commits. A completed ticket needs no handoff note. For unfinished work, use the normal handoff rules.
