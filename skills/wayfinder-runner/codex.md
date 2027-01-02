# Running in Codex

The ticket skills name Claude Code's tools. Use these in their place, and keep every gate, round count and status word as written.

| The skill says | Use |
| --- | --- |
| AskUserQuestion | `request_user_input_async`. Every question in these skills needs its answer: keep it pending, and start nothing that depends on it. |
| `opus` subagent, SendMessage | `delegate_task` with `target.providerInstanceId: "claudeAgent"`, `target.model: "claude-opus-5-6"`, then `t3_thread_send` to its `childThreadId` |
| `sonnet` subagent | `spawn_agent` on `gpt-6.2-sol`, high effort |
| `haiku` subagent | `spawn_agent` on `gpt-6.2-sol`, low effort |
| ToolSearch | the T3 tool itself: all of them are loaded |
| `get_usage` | `~/.bun/bin/bun ~/tools/jev-toolbox/usage-probe.ts --json`, which prints the same `council` block |
| `watch_pull_request`, or a background command with `t3_background_wait` | `gh pr checks <number> --watch` or `gh run watch <id> --exit-status`, polled until it exits, without ending your turn |

- **Launch messages.** Codex does not list these skills. After `/wayfinder-runner <ticket name>` in a message you launch a thread with, add: "If the skill does not load, read ~/.claude/skills/wayfinder-runner/SKILL.md and follow it."
- **Context checks.** With or without a tag, `context-check.py` reads the chat that runs it, and a subagent counts as its own chat.
- **Held commands.** As a child of a wayfinder-master, outside super-auto mode, return `WAITING` with the command the shell guard held.

## Codex usage limit

No notice warns you about Codex usage. Check it after claiming the ticket, before each audit round and before CI:

```
~/.bun/bin/bun ~/tools/jev-toolbox/usage-probe.ts --json | python3 -I ~/.claude/skills/council-audit/scripts/usage-level.py --provider codex
```

On `STOP` or `WRAPUP`, follow the runner's Usage limit section. Write the line as `Limit: codex resets <ISO time>`, so a master knows that Claude can take over. The council's own check still reads Claude usage, because its `claude` seat runs there.
