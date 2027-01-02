---
name: council-audit
description: Claude, Gemini and GPT each judge finished work, which passes only when they agree. Use it as wayfinder-runner's audit, or when the user asks for a council. For large or risky changes, offer it first.
---

One audit gate on finished work. Three seats, one per company, judge it separately.

## Input

The caller gives, and you gather yourself when the user calls this directly:

- the request, word for word
- its "Done when" list, if there is one
- the notes and decisions the work depends on
- the work: a diff, or an answer, findings or a mockup
- the round cap (5 if none is given) and the rounds already used

A round is one dispatch to the seats, counting from 1. A retry is not a round.

## Picking seats

By default, call `get_usage` (jev-toolbox MCP server; in Codex run `~/.bun/bin/bun ~/tools/jev-toolbox/usage-probe.ts --json`) and seat what `council.seats` marks true. The `claude` seat always sits. A seat left out is skipped without asking, with its `council.reasons` entry as the reason. If `get_usage` errors, seat all three and let [seat failures](#seat-failures) drop any that cannot run.

- `full-mode`: seat all three without the quota check.
- `single-mode [model]`: seat only `claude`, on `model` if one is given. Skip `gemini` and `gpt`.
- `claude-optional`: for a Codex caller in a run the user started with `gpt`. It lets the [other two seats decide](#without-claude) when Claude is out.

## Seats

| Seat | How to spawn |
| --- | --- |
| `claude` | Agent tool, `model: "opus"`, `run_in_background: false` |
| `claude` from Codex | `delegate_task`, `target.providerInstanceId: "claudeAgent"`, `target.model: "claude-opus-5-6"` |
| `gemini` | `delegate_task`, `target.providerInstanceId: "antigravity"`, `target.model: "gemini-4-neon"`, `runtimeMode: "full-access"` |
| `gpt` on `codex` | `delegate_task`, `target.providerInstanceId: "codex"`, `target.model: "gpt-6.3-astra"`, `target.options: {"reasoningEffort": "high"}` |
| `gpt` on `acpRegistry_github_copilot` | `delegate_task`, `target.providerInstanceId: "acpRegistry_github_copilot"`, `target.model: "gpt-6.1-sol"` |

There is one `gpt` seat. It runs on the provider `council.gptProvider` names, and on `codex` in `full-mode` or when `get_usage` errors.

Call `orchestrator_capabilities` once per thread before the first `delegate_task`. When it shows that the `gpt` provider cannot run a child task, use the other `gpt` row. When a listed model is gone, seat another model from the same company.

Each `delegate_task` seat sets `role: "review"`, `mode: "async"` and `isolation: "shared"`, so it reads this checkout, uncommitted work included. Every spawn is fresh and sees only its own brief.

The `gemini` seat needs `full-access`: Antigravity otherwise waits for a human click and stalls. If T3 rejects it as above the caller's mode, spawn the seat with `auto`.

Start both `delegate_task` seats, then the `claude` seat, so they run at once. If `claude` returns while a delegate is still running, or in Codex once all three are started, end your turn. Each delegate's completion wakes this thread; read its reply with `task_status`. Start triage, and change no files, only once every seat you started has replied or been skipped.

## Usage limit

Before each round, run:

```
~/.bun/bin/bun ~/tools/jev-toolbox/usage-probe.ts --json | python3 -I ~/.claude/skills/council-audit/scripts/usage-level.py
```

On `OK` or `UNKNOWN`, go on. A `USAGE NOTICE` or `WRAPUP` (95%) means dispatch nothing new, retries included, but let running seats reply and finish triage. A `USAGE LIMIT NEAR` notice, a spawn denied by usage-hook or `STOP` (97%) means also stop every running delegate seat with `task_cancel`.

If the gate opens on the replies in hand, return `APPROVE`. Otherwise return `COUNCIL LIMIT` with the open problems and follow the caller's usage-limit steps. With no caller, follow the notice's own, or with no notice, schedule your own resume with `schedule_task` once at the reset plus 2 minutes, bound to this thread. A limit is not a seat failure, and a round whose replies you cancelled is not used.

### Without Claude

This applies only with `claude-optional`. When the check says `WRAPUP` or `STOP` before a round, or the `claude` seat's call reports a usage limit, skip that seat and go on with `gemini` and `gpt`, in `single-mode` too. The skipped seat is not a failure, and its blocking problems already raised stay open until both other seats have re-checked them. Both other seats must reply: if either is missing, return `COUNCIL LIMIT`. Name the skip as `Skipped: claude, usage limit`. These rules replace the Claude limit steps above and the `claude` rule in [Seat failures](#seat-failures). A Codex limit still applies as the caller says.

## Brief

Fill the angle-bracket fields and send the rest word for word:

```
You are the <seat> reviewer on a <n>-reviewer council, round <r>.

Judge whether the work does what was asked, is correct, and backs its claims with proof. Wording and style are out of scope.

You may read any file in this project. At most 10 tool calls. Change nothing. If a command is held for approval, skip it.

blocking = a bug or a missed requirement. minor = anything else.

Score: 9-10 nothing to fix. 8 minor problems only. 5-7 a problem that affects correctness or the answer. 1-4 wrong at its core.
APPROVE needs 8 or more and no blocking problem.

From round 2: check the fixes and anything they broke. Raise nothing new that is minor.

Request, word for word: <request>
Done when: <list, or "none given">. Check this first.
Notes and decisions: <what the work depends on>
The work: <diff including new files, or answer / findings / mockup; after round 1, only what changed since this seat last looked>
Your open problems, with the fix or reply to each: <list, or "none">

Reply with exactly this and nothing else:
MODEL: <your model ID, or unknown>
VERDICT: APPROVE or DISAPPROVE
SCORE: <1-10>
PROBLEMS:
<n>. blocking or minor | <file:line or claim> | <what is wrong>
Write none under PROBLEMS if there are none.
```

The brief carries the work and the facts, never your own verdict or summary, in any round. After a handoff, the first dispatch sends the whole work and leaves out the "From round 2" line. When the user calls this directly on committed work, diff against the branch it was cut from. `git diff` leaves out untracked files, so add each with `git diff --no-index /dev/null <file>`. If the diff is too large to paste, save it to an untracked file in the checkout, give its path, and delete it before returning.

## Rounds

1. **First round.** Every seat gets the brief with the whole work.
2. **Triage.** Add every problem to the [ledger](#ledger). Fix each blocking problem, or rebut it with evidence (`file:line` or command output). Fix each minor problem once, or decline it with a one-line reason. A minor problem raised by two or more seats cannot be declined: fix it, or rebut it with evidence, which needs no re-check.
3. **Re-test.** After any fix, run the tests and checks again before going on.
4. **Gate.** Apply the [approval gate](#approval-gate). If it opens, return `APPROVE`.
5. **Next round.** At the cap, return `STOPPED`. Otherwise dispatch once, to all of these together, then go back to step 2:
   - each seat whose blocking problem was fixed or rebutted
   - after a fix to a blocking problem, every seat, since its earlier reply no longer covers the work

A seat that lists a blocking problem again after reading your rebuttal gets no second rebuttal. Ask the user who is right: if the seat, fix it and go on from step 3; if you, mark it settled. If you cannot ask (no question tool, a child of wayfinder-master, or auto mode), return `STOPPED`.

## Approval gate

The gate opens when every seated reviewer has replied and:

- every blocking problem is fixed and re-checked, dropped by its seat after your rebuttal, or settled by the user
- every minor problem is fixed, declined, or rebutted

Minor fixes need no re-check. Blocking problems decide: scores are information only, and a DISAPPROVE listing only minor problems counts as a pass.

## Ledger

One row per problem: id, seats that raised it, blocking or minor, status (`open`, `fixed`, `rebutted`, `declined`, `dropped` by its seat, `settled` by the user), and the fix or evidence in one line. Two problems match when they point at the same defect, however worded. A problem any seat calls blocking is blocking. A seat gets only its own rows, without other seats' names, with any user ruling on them.

## Return

```
COUNCIL <APPROVE, STOPPED or LIMIT> | round <r> | claude <model> <score> | gemini <model> <score> | gpt <model> <score>
Skipped: <seat, reason>
Resets: <ISO time, on LIMIT>
Open: <one line per open problem, and per blocking problem fixed or rebutted but not re-checked, with the seats that raised it>
Declined: <one line per declined problem>
```

For `gemini` and `gpt`, `<model>` is the `target.model` you sent. For `claude`, it is the reply's `MODEL` line, or `opus` (or the `single-mode` model) when that is missing or unknown. Leave a skipped seat off the first line. Leave out an empty line. Declined problems go into the caller's decision report.

## Seat failures

A seat fails when its call errors, its reply is in the wrong format, or it says DISAPPROVE with `none`. A missing `MODEL` line is not a failure. Retry it once with the same brief.

A `gemini` or `gpt` seat that fails twice is skipped: continue without asking and name it under `Skipped`. Blocking problems it already raised stay open. Where one needs its re-check, ask the user whether your fix or rebuttal settles it. On no, fix it, go on from step 3 with a new round to the remaining seats, and ask again after their replies. If you cannot ask, return `STOPPED`.

The `claude` seat must succeed, except [without Claude](#without-claude). If it fails twice, return `STOPPED` with `claude <model> failed` on the first line and `claude seat failed: <reason>` under `Open`.
