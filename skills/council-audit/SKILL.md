---
name: council-audit
description: Council audit. Three auditors from three providers (Claude, Gemini, GPT) judge finished work in parallel, each returning APPROVE or DISAPPROVE, a 1-10 score and a concrete problem list. Auto mode, the default, seats only the providers that have quota left. Pass `full-mode` to force all three seats, or `single-mode [model]` to run only the Claude seat. Use when a skill, such as wayfinder-runner, needs an audit gate before work is committed.
---

Run one audit gate on finished work. Three seats, one per provider, each audit on their own. The gate opens when the council agrees the work holds up. The caller sets the round cap and counts each dispatch here as one round.

The caller gives you: the ticket's question, the Notes and Decisions the ticket depends on, the diff, the round cap, and the rounds already used.

## Auto mode

Auto mode runs when the caller passes no mode. `full-mode` skips the quota check and seats all three.

1. Before any spawn, call `get_usage` (jev-toolbox MCP server) and read its `council` field.
2. The `claude` seat always sits. `gemini` sits only when `council.seats.gemini` is true, meaning Antigravity's Gemini group has more than 10% of its 5-hour window left. `gpt` sits only when `council.seats.gpt` is true, meaning Copilot has more than 20 credits left.
3. If `get_usage` errors or `council.mode` is `single`, run [single mode](#single-mode) with no `model`.
4. A seat auto mode leaves out counts as skipped, the same as the two-seat answer in the [approval gate](#approval-gate), with no question to the user. With two seats, the brief says "two-model" in place of "three-model".
5. Add `auto (<council.mode>)` after the round number in the return line, and list each skipped seat's `council.reasons` entry under `Open`.

## Single mode

`single-mode [model]` runs one audit seat instead of three. Use it when the other providers are out of quota. The user or the caller passes it.

- The seat is `claude`, spawned as in the table. With no `model`, it uses the table's baseline model. With a `model`, the `claude` seat's Agent `model` is that value instead.
- Do not call `orchestrator_capabilities` or `delegate_task`. Skip the `gemini` and `gpt` seats.
- Use the [brief](#brief) as written, but say "the sole seat of a single-model audit" in place of "the <seat> seat of a three-model audit council".
- Rounds, triage, the ledger and seat failures work as below with one seat. The [approval gate](#approval-gate) opens when that seat's latest verdict is APPROVE with a score of 8 or more on the current state of the work, and every `blocking` problem is `fixed` or `rebutted` as described there. The "raised by two or more seats" rule does not apply.
- With one seat there is no cross-check, so fix or rebut every problem. Decline only a clearly minor one, with a one-line reason.
- Return the line below with `gemini skipped | gpt skipped`, and add `single-mode (<model>)` after the round number.

## Seats

| Seat | How to spawn |
| --- | --- |
| `claude` | Agent tool, `model: "haiku"`, `run_in_background: false` |
| `gemini` | `delegate_task`, `target.providerInstanceId: "antigravity"`, `target.model`: a Gemini model, `gemini-4-neon` by default |
| `gpt` | `delegate_task`, `target.providerInstanceId: "acpRegistry_github_copilot"`, `target.model: "gpt-6.1-sol"` |

Every `delegate_task` seat sets `role: "review"`, `mode: "async"` and `isolation: "shared"`. That way it reads the same checkout, including uncommitted work. Call `orchestrator_capabilities` once per thread before the first `delegate_task`. If `antigravity` no longer lists `gemini-4-neon`, seat another `gemini-*` model it does list and name it under `Open`. Edit this table when the Claude or GPT model leaves the catalog. Every spawn starts fresh, so each brief must stand on its own. It carries the hunks, the ledger rows and the full file path the seat needs. A seat never sees another seat's findings.

Start both `delegate_task` seats first, then the `claude` seat, so all three run at once. If the `claude` seat returns while a delegate is still running, end your turn. The delegate's completion wakes this thread, and `task_status` then reads its reply. Run triage once every seat you started has replied.

## Rounds

1. **First round.** All three seats get the [brief](#brief) with the full diff.
2. **Triage.** Add every problem from the replies to the [ledger](#ledger). For each one, fix it, rebut it with evidence (`file:line` or command output), or decline it if it is minor and only one seat raised it. Two problems match when they point at the same defect, however they are worded. The main thread decides whether they match.
3. **Gate.** Apply the [approval gate](#approval-gate). If it opens, return `APPROVE`.
4. **Next dispatch.** Check the caller's cap first. At the cap, return `STOPPED` with the open problems. Otherwise dispatch, then go back to step 2. Each seat you dispatch gets the hunks changed since the diff it last saw, plus its own ledger rows.
   - Start with the dissenters. These are seats that replied DISAPPROVE or scored below 8, and seats that raised a problem now marked `rebutted`, so each can drop it or hold it.
   - If none are left, run a confirming round with every seat whose approval came before a later fix.
   - If the rounds left under the cap would not cover a confirming round after the dissenters, dispatch both at once.

The round number `<n>` counts dispatches, starting at 1. A retry does not add one.

## Approval gate

The gate opens when all of these hold:

- Every seat's latest verdict is APPROVE with a score of 8 or more, on the current state of the work. A fix makes an earlier approval stale until that seat re-checks the changed hunks. If the user chose to skip a seat (the two-seat answer), that seat drops out. The remaining seats must still meet every bullet here.
- Every problem marked `blocking` by any seat, and every problem raised by two or more seats, is either `fixed`, or `rebutted` with every raising seat's latest reply no longer listing it.
- A seat that lists a `blocking` problem counts as DISAPPROVE, whatever verdict it wrote.

The main thread handles a minor problem from one seat. It fixes the problem or declines it with a one-line reason. Declined problems go into the caller's decision report.

## Brief

Fill the angle-bracket fields and send the rest word for word:

```
You are the <seat> seat of a three-model audit council, round <n>. Judge the work below on substance: whether it is correct, whether each claim has evidence behind it, and whether it answers the ticket's question. Wording and style are out of scope.

The parent session already ran the Jev audit and the user approved it. Ignore the Jev audit. Do not call `ask_jev_model_audit` and do not stop on a model mismatch. A held command follows the Shell guard.

Limits: read only files that appear in the diff, the diff file the brief names, or your open problems' fixes and rebuttals, make at most 5 tool calls, and leave every file and the repo state as you found them. Answer from the evidence below.

Score 1-10:
9-10  nothing to fix
8     minor problems only, the work stands as is
5-7   a problem that affects correctness, evidence, or the ticket's answer
1-4   the work is wrong at its core or misses the ticket's question
APPROVE needs a score of 8 or more and no blocking problem.

Ticket question: <question>
Notes and decisions: <the entries the ticket depends on>
Evidence: <full diff in round 1; changed hunks after that>
Your open problems from last round, each with the fix or rebuttal: <ledger rows for this seat, or "none, first round">

Reply with exactly this and nothing else:
VERDICT: APPROVE or DISAPPROVE
SCORE: <1-10>
PROBLEMS:
<n>. blocking or minor | <file:line or claim> | <what is wrong, one line>
Write `none` under PROBLEMS when there are none.
```

Leave your own verdict out of the first brief. Paste the diff into the brief. If the diff is too large to paste, save it to a file in the shared checkout and put the file's path in the brief.

## Ledger

The main thread keeps one row per problem. Each row has the id, the seats that raised it, the status (`open`, `fixed`, `rebutted`, `declined`), and the fix or evidence in one line. A seat gets only its own rows, without any other seat's name. A rebuttal stands once that seat's next reply drops the problem.

## Return

```
COUNCIL <APPROVE or STOPPED> | round <n> | claude <score> | gemini <score> | gpt <score>
Open: <one line per open problem, with the seats that raised it, or the failed seat's name, on STOPPED>
Declined: <one line per declined minor problem>
```

A seat skipped through the user's two-seat answer, by `single-mode`, or by auto mode shows `skipped` in place of its score.

## Seat failures

A seat fails when its call errors, its reply is in the wrong format, or its reply contradicts itself (APPROVE under 8, or DISAPPROVE with `none`). Retry a failed seat once with the same brief. A retry is not a round. If the model is missing from the catalog, skip the retry. On a second failure, ask the user with AskUserQuestion: "Retry the seat", "Continue with two seats" or "Stop". If the caller cannot ask the user (AskUserQuestion is unavailable, it is a child of wayfinder-master, or it is in auto mode), return `STOPPED` and name the seat. Approve with two seats only after the user says so explicitly.

The `claude` seat runs inside the caller's transcript, so token reports cover it. The `gemini` and `gpt` seats have no Claude transcript, so they are not measured.
