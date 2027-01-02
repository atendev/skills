# Running in Codex

The ticket skills name Claude Code's tools. Use these in their place, and keep every gate, round count and status word as written.

| The skill says | Use |
| --- | --- |
| AskUserQuestion | `request_user_input_async`. Every question in these skills needs its answer: keep it pending, and start nothing that depends on it. |
| `opus` subagent, SendMessage | `delegate_task` on the target that `~/.bun/bin/bun ~/tools/jev-toolbox/pick-model.ts hard` prints after `PICK`, then `t3_thread_send` to its `childThreadId`. On `WAIT`, follow the skill's usage limit steps. |
| `sonnet` subagent | `spawn_agent` on `gpt-6.2-sol`, high effort |
| `haiku` subagent | `spawn_agent` on `gpt-6.2-sol`, low effort |
| ToolSearch | the T3 tool itself: all of them are loaded |
| `get_usage` | `~/.bun/bin/bun ~/tools/jev-toolbox/usage-probe.ts --json`, which prints the same `council` block |
| `watch_pull_request` | the same tool. If it is missing, report the pull request's checks as pending and end your turn. A wayfinder-master's child has no CI step. |
| a background command with `t3_background_wait` | the same command, such as `gh run watch <id> --exit-status` for a branch with no pull request, polled until it exits, without ending your turn |

- **Launch messages.** Codex does not list these skills. After `/wayfinder-runner <ticket name>` in a message you launch a thread with, add: "If the skill does not load, read ~/.claude/skills/wayfinder-runner/SKILL.md and follow it."
- **Context checks.** With or without a tag, `context-check.py` reads the chat that runs it, and a subagent counts as its own chat.
- **Held commands.** When another thread's message started you, leave a command the shell guard held unrun, because only the user can answer the guard. Outside super-auto mode, return `WAITING` with the command. In super-auto mode, treat it as a skip and follow **After a skip**.
- **Super-auto deletions.** When another thread's message started you in super-auto mode, delete only inside build and cache folders. Every other deletion is a skip, including the temp files, worktrees and branches this run made.

## Codex usage limit

No notice warns you about Codex usage. Check it with every context check, before each audit round, and first thing when you pick up a ticket after a Codex limit:

```
~/.bun/bin/bun ~/tools/jev-toolbox/usage-probe.ts --json | python3 -I ~/.claude/skills/council-audit/scripts/usage-level.py --provider codex
```

On `STOP` or `WRAPUP`, follow the skill's Usage limit section, with `codex` in the `Limit:` line.

A Claude limit does not stop you until the council: its own check reads Claude usage, because its `claude` seat runs there. Finish everything else first. When the council then returns `COUNCIL LIMIT`, the line is `Limit: claude resets <ISO time> | audit left`.

## Running wayfinder-master

- **Context.** No notice warns you. Run `context-check.py` before each batch, and start your replacement on `HANDOFF`.
- **Replacement.** After `/wayfinder-master <arguments>` in its launch message, add: "If the skill does not load, read ~/.claude/skills/wayfinder-master/SKILL.md and follow it."
- **Switched thread.** When you moved this thread here from Claude Code, the user's own message above still started the run. The message you sent yourself is not a brief from another thread, so **Super-auto deletions** does not apply and the batch cleanup runs in full.
