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

By default, call `get_usage` (jev-toolbox MCP server) and seat what `council.seats` marks true. The `claude` seat always sits. A seat left out is skipped without asking, with its `council.reasons` entry as the reason. If `get_usage` errors, seat all three and let [seat failures](#seat-failures) drop any that cannot run.

- `full-mode`: seat all three without the quota check.
- `single-mode [model]`: seat only `claude`, on `model` if one is given. Skip `gemini` and `gpt`.

## Seats

| Seat | How to spawn |
| --- | --- |
| `claude` | Agent tool, `model: "opus"`, `run_in_background: false` |
| `gemini` | `delegate_task`, `target.providerInstanceId: "antigravity"`, `target.model: "gemini-4-neon"` |
| `gpt` | `delegate_task`, `target.providerInstanceId: "acpRegistry_github_copilot"`, `target.model: "gpt-6.1-sol"` |

When a listed model is gone, seat another model from the same company.

Each `delegate_task` seat sets `role: "review"`, `mode: "async"` and `isolation: "shared"`, so it reads this checkout, uncommitted work included. Every spawn is fresh and sees only its own brief.

Start both `delegate_task` seats, then the `claude` seat, so they run at once. If `claude` returns while a delegate is still running, end your turn. The delegate's completion wakes this thread.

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
The work: <diff including new files, or answer / findings / mockup; only what changed after round 1>
Your open problems, with the fix or reply to each: <list, or "none">

Reply with exactly this and nothing else:
MODEL: <your model ID, or unknown>
VERDICT: APPROVE or DISAPPROVE
SCORE: <1-10>
PROBLEMS:
<n>. blocking or minor | <file:line or claim> | <what is wrong>
Write none under PROBLEMS if there are none.
```

The brief carries the work and the facts, never your own verdict or summary, in any round. `git diff` leaves out untracked files, so add each with `git diff --no-index /dev/null <file>`. If the diff is too large to paste, save it to an untracked file in the checkout, give its path, and delete it before returning.

## Rounds

1. **First round.** Every seat gets the brief with the whole work.
2. **Triage.** Add every problem to the [ledger](#ledger). Fix each blocking problem, or rebut it with evidence (`file:line` or command output). Fix each minor problem once, or decline it with a one-line reason. A minor problem raised by two or more seats cannot be declined.
3. **Re-test.** After any fix, run the tests and checks again before going on.
4. **Gate.** Apply the [approval gate](#approval-gate). If it opens, return `APPROVE`.
5. **Next round.** At the cap, return `STOPPED`. Otherwise dispatch once, to all of these together, then go back to step 2:
   - each seat whose blocking problem was fixed or rebutted
   - after a fix to a blocking problem, every seat, since its earlier reply no longer covers the work

A seat that lists a blocking problem again after reading your rebuttal gets no second rebuttal. Ask the user who is right. If you cannot ask (no AskUserQuestion, a child of wayfinder-master, or auto mode), return `STOPPED`.

## Approval gate

The gate opens when every seated reviewer has replied and:

- every blocking problem is fixed and re-checked, dropped by its seat after your rebuttal, or decided by the user
- every minor problem is fixed or declined

Minor fixes need no re-check. Blocking problems decide: scores are information only, and a DISAPPROVE listing only minor problems counts as a pass.

## Ledger

One row per problem: id, seats that raised it, blocking or minor, status (`open`, `fixed`, `rebutted`, `declined`), and the fix or evidence in one line. Two problems match when they point at the same defect, however worded. A problem any seat calls blocking is blocking. A seat gets only its own rows, without other seats' names.

## Return

```
COUNCIL <APPROVE or STOPPED> | round <r> | claude <model> <score> | gemini <model> <score> | gpt <model> <score>
Skipped: <seat, reason>
Open: <one line per open problem, with the seats that raised it>
Declined: <one line per declined problem>
```

Leave a skipped seat off the first line. Leave out an empty line. Declined problems go into the caller's decision report.

## Seat failures

A seat fails when its call errors, its reply is in the wrong format, or it says DISAPPROVE with `none`. Retry it once with the same brief.

A `gemini` or `gpt` seat that fails twice is skipped: continue without asking and name it under `Skipped`. Blocking problems it already raised stay open. Where one needs its re-check, ask the user who is right, or return `STOPPED` if you cannot ask.

The `claude` seat must succeed. If it fails twice, return `STOPPED`.
