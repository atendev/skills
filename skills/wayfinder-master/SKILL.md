---
name: wayfinder-master
description: Dispatch Wayfinder frontier tickets to /wayfinder-runner child threads in batches, route each to the cheapest model that can do it, and merge each finished batch.
disable-model-invocation: true
---

This thread is a **dispatcher**. It sends tickets to children, runs CI once per batch, keeps the map, and merges each batch. Children resolve every ticket, grilling included. The master's context stays small because it holds only `map.md`, one ticket body at a time, and each child's short report. Diffs, audit rounds and interviews stay inside the children.

## Standing rules

- Run the Jev model check once for this thread, as CLAUDE.md says. It covers only this thread's own model.
- The map lives in `.plan/`. Without it, tell the user to run `/wayfinder` and stop. Run `sh ~/.claude/skills/wayfinder/plan-init.sh` once on the master branch, commit what it changed, then read `.plan/README.md` once.
- Read `.plan/maps/<slug>/map.md` once at the start, and again after each batch merges. Read a ticket body only right before you route it.
- Refer to every ticket by its name.
- The master works on the **master branch**, `wayfinder/<slug>-master`, cut from the default branch. It holds the map edits (claims, Decisions lines, new tickets) and the merged work of every batch. Children's worktrees start from its latest commit, so commit there before you start any child.
- Children commit and push their own branch. Only the master merges, and only at the end of a batch.
- Call `orchestrator_capabilities` once before the first child starts. It tells you the valid model IDs and whether `effort` is an option.
- One master per map, and a replacement is the same master. Masters on different projects run side by side, and each has its own budget of 3 child threads, set in [Pick a batch](#loop). Runs with no cap have used up the 5-hour limit mid-batch. Before tagging this thread, run `python3 -I ~/.claude/skills/wayfinder-master/active-runs.py --slug <slug>`, adding `--run <run>` in a replacement. A `same map:` run with 0 active child threads is an old master that the user replaced to get a fresh context, so go ahead without asking. If a `same map:` run has active child threads, ask with AskUserQuestion: "Leave it to that master (Recommended)" or "Start anyway". On "Leave it", end the turn.
- At the start, note the UTC start time and set `<run>` to the Unix seconds; a replacement reuses both from its note. Then run `printf 'wfm-%s\n' '<slug>-master-<run>'` once. This tags this thread's transcript for the [Run log](#run-log).
- The master's own context can fill up or be replaced. Before a pause, a handoff or a replacement, run the `handoff` skill. It writes this thread's id, the UTC start time, the run tag, the batch number, the next ticket, and each unmerged child's ticket, `childThreadId`, branch and status to `.handoff/wfm-<slug>.md`. A replacement master starts with `session-pickup` and reads that file, not the earlier run history. Children's reports still wake the old thread, so on starting, the replacement uses `t3_thread_send` to tell it: forward every child report to the new thread's id with `t3_thread_send`, and do nothing else with it. That includes reports from any unmerged child, whatever its status. A pause gives the user the same message as below to resume with. When this master's own context passes the handoff limit, start the replacement yourself; never ask the user to spawn it. Run `handoff` as **continue now**, with this thread's model and modes and the message `/wayfinder-master <this run's arguments>` followed by "Run `session-pickup` from <absolute note path> before anything else." Running children report to this thread, so wait for them before launching; never cancel one for a handoff.

## Auto mode

Auto mode is on when the user's message that starts this skill includes the phrase `auto-mode`. It passes the runner's own Auto mode to every child, so a grilling child resolves its ticket with a grilling subagent and the council instead of interviewing the user. In auto mode:

- Write the [Child brief](#child-brief)'s first line as `/wayfinder-runner <ticket name> auto-mode`. The runner turns on its Auto mode when that phrase is in its starting message.
- Skip Loop step 4. Wait for reports.

Design approval, a prototype's reaction and hands-on manual steps still wait for the user: point them to that child's thread. A waiting ticket does not hold up the batch merge; merge the finished ones and leave it open.

Everything else stays the same, including the routing in Loop step 2, the active-run check, the batch gate in [Batch merge](#batch-merge) step 5, and the Stop and ask, Shell guard and Jev model check rules.

## Super-auto mode

Super-auto mode is on when the user's message that starts this skill includes `super-auto`, alone or with a batch count: `/wayfinder-master <map> super-auto 3`. No number means one batch. The run finishes that many batches with no question to the user, then asks once. It is [Auto mode](#auto-mode) plus the changes below, and it follows the Super-auto rules in the `wayfinder-runner` skill: read ~/.claude/skills/wayfinder-runner/SKILL.md now, and apply them to this thread too.

- **Start.** This is the one time to raise a problem, while the user is still there. Check that `orchestrator_capabilities` gives `runtimeMode` `full-access`; any other mode can stop on a permission box, so say so and ask before starting. The active-run question still applies.
- **Children.** Write the [Child brief](#child-brief)'s first line as `/wayfinder-runner <ticket name> super-auto`.
- **Subagents.** Add to every brief, the CI fixer's included: "If the shell guard holds a command, do not run it or work around it. Report it."
- **Model check.** On `ASK_USER`, an error or a failed switch, keep the current model, say so in the final report and go on.
- **Waiting tickets.** Only UI design approval, a UI prototype's reaction and a wizard to complete may reach the user during the run: post one line linking that thread, ask no question here, and carry on. Every other `WAITING` or `QUESTIONS` ticket stays claimed until the final report; do not answer a child's question for the user.
- **Between batches.** Replace [Batch merge](#batch-merge) step 5: keep the work on the master branch, offer no review, and start the next batch from it. Count a batch when its merge, CI and cleanup are done.
- **Last batch.** After the last counted batch, or when no ticket is `READY` and no child is still working, run step 5 once for the whole run, then write the final report. Every answer to it ends the run. That call is the only question: offer the final report's extras as text, not as a second one.
- **Red CI.** If the batch's CI is still red after three fixes, start no more batches. Go to the last-batch step and lead with the failure.
- **Handoff.** Every handoff note records that the run is in super-auto, the batch count asked for, the batches done, each finished batch's CI result and every skipped step. A replacement's launch message keeps `super-auto`. A context notice is answered by replacing yourself, with no question.

## Loop

1. **Pick a batch.** Run the [Usage check](#usage-check) first. Then run `python3 -I ~/.claude/skills/wayfinder-master/active-runs.py --run <run>` and read its `slots free:` line. It counts only this run's children. A child frees its slot when its turn ends, unless it ended on `REVIEWING`, or when it is cancelled. A child you cancelled yourself is free even if the script still counts it. The batch size is the number of free slots, at most 3. If no slot is free, tell the user which of this run's children hold them and end the turn. The **pace check** below runs on every pass, before that message, and the warning goes into it. It only warns and never changes the batch size or ends the turn. Call `get_usage` and read the `claude` `seven_day` window. The week's elapsed share is `1 - (resetsAt - now) / 7 days`. If `utilization` is more than 0.10 above that share, add one line to your next message: weekly used, week elapsed, and the reset time. Warn at most once per batch. If `get_usage` errors, skip the check. Run `python3 -I ~/.claude/skills/wayfinder/ready.py .plan/maps/<slug>` and take that many `READY` tickets. `GIVEN UP` tickets wait for the user to ask, then resume as [Escalation](#escalation) describes instead of steps 2 and 3.
2. **Pick each child's model.** The ticket's `type:` sets the default:
   - research: `claude-sonnet-5-6`, medium effort
   - task: `claude-sonnet-5-6`, medium effort
   - prototype: `claude-sonnet-5-6`, medium effort
   - grilling or design: `claude-opus-5-6`, medium effort

   Then run `ask_jev_model_audit` with `current_model` set to this thread's model ID and `task_prompt` set to only the ticket body and its `type:`. Jev can raise a sonnet default to `claude-opus-5-6`, but only when it returns opus with a `task_scope` of `complex_architecture` and a `model_confidence` of 70% or more. Effort stays at the default and never goes above high. Keep Fable for [Escalation](#escalation) resumes. The audit's `model_match` and `recommended_skills` play no part in routing. If Jev returns an error, keep the default.

   **GPT children.** When the message that starts this run puts a kind of ticket on a GPT model, as in `build tickets on gpt-6.2-sol`, that model at high effort replaces the sonnet default for it. A build ticket is a `task` whose result is code. The user's choice stands, so skip the Jev audit for that ticket. Spawn it with `target.providerInstanceId: "codex"` and the effort in `target.options.reasoningEffort`.

   Record the pick and the reason (default, GPT by request, or Jev raise with its confidence) for the final report.
3. **Claim and spawn.** Claim every ticket in the batch on the master branch in one commit. Then call `delegate_task` once per ticket with `isolation: "worktree"`, `mode: "async"`, `role` set to `implementation`, `research` or `design` (grilling), the `target` from step 2 (model, and effort in `target.options.effort`, or as **GPT children** says), a title of the ticket's name, and the brief from [Child brief](#child-brief). Keep each ticket's `taskId` and `childThreadId`.
4. **Point the user at children that need them**: grilling (not in [Auto mode](#auto-mode)), prototype, design and hands-on tasks. Each talks to the user in its own thread. Tell the user once which thread to open, with its link. Then end the turn and wait for reports.
5. **Answer each report** as it arrives. Each one starts with a status word:
   - `DONE`: mark the ticket done and wait for the rest of the batch.
   - `STOPPED`: run [Escalation](#escalation).
   - `HANDOFF`: with a `Limit: codex` line, [move the child to Claude](#moving-a-gpt-child-to-claude). With any other `Limit:` line, go to [Usage limit](#usage-limit). Otherwise run [Handoff](#handoff).
   - `WAITING`: tell the user what it needs and link its thread. The ticket stays claimed and open. When that child later returns `DONE`, merge it with the next batch, or on its own if there is none.
   - `QUESTIONS`: put the child's questions, options and recommendations into one `AskUserQuestion`, then send the answers to the child with `t3_thread_send`.
   - `REVIEWING`: the child is waiting on its council and wakes itself. Leave it. If its council tasks have ended and it has no active run, treat it as **No status word**.
   - **No status word**: if its last message or failed run reports a usage limit, it may have written no handoff, so do not replace or remind it: [move a GPT child to Claude](#moving-a-gpt-child-to-claude), and for any other child go to [Usage limit](#usage-limit). Otherwise, a child whose turn ended with no status word is idle, not working. Read its thread status with `t3_thread_read` (limit 3). After two reminders, treat it as `STOPPED`. Otherwise, if no run is active, send it this with `t3_thread_send`: "Your turn ended without a status word. Continue now and return DONE, STOPPED, HANDOFF, WAITING, QUESTIONS or REVIEWING." Say so in your next message. Never tell the user "still waiting" about a child with no active run. Before any "waiting" message, check that every child that hasn't reported has a running run or is `REVIEWING`.
6. **Merge the batch** when every ticket in it is `DONE`, given up, or `WAITING`. Run [Batch merge](#batch-merge).
7. **Repeat** from step 1 until the frontier is empty or the user ends the run. Then run [Batch merge](#batch-merge) for any `DONE` child not yet merged, run [Session end](#session-end) and write the final report.

## Usage check

Run this before every batch, [Escalation](#escalation) resume and [Handoff](#handoff) replacement. Do not ask the user about it.

```
~/.bun/bin/bun ~/tools/jev-toolbox/usage-probe.ts --json | python3 -I ~/.claude/skills/council-audit/scripts/usage-level.py
```

- `OK`: go on.
- `WRAPUP` (93%) or `STOP` (97%): go to [Usage limit](#usage-limit).
- `UNKNOWN`: start or resume at most one child, and tell the user the check failed.

Before a GPT child, run it a second time with `--provider codex` added at the end. On `WRAPUP` or `STOP` there, only the GPT plan has run out: give that ticket the Claude default for its type, model and effort, and go on.

## Usage limit

Use this when the usage check says `WRAPUP` or `STOP`, a usage-hook notice or denial reaches this thread, or a child hits the limit. Never ask the user whether to wait. These steps replace the notice's own. At 93%, first finish the step in hand. At 97%, finish only the edit in hand.

1. Start and resume no children. Running children return their own limit `HANDOFF`.
2. Commit the map edits on the master branch. Run the `handoff` skill, adding to the note each ticket waiting on the reset, its `childThreadId`, branch and SHA, and whether it returned a limit `HANDOFF`.
3. Call `schedule_task` once for this reset: `schedule` `{"type":"once","runAt":"<reset + 2 minutes>"}`, `bindToCurrentThread: true`, prompt "The usage limit has reset. Continue this wayfinder-master run: run `session-pickup` from .handoff/wfm-<slug>.md, then the Usage check." If the reset time is unknown or the call fails, tell the user to resume this thread after the reset.
4. Tell the user in one line when the run resumes, and end your turn.

After the reset, run the usage check. Replace each child that returned a limit `HANDOFF` as [Handoff](#handoff) describes. Resume each child that stopped without one in its own thread with `t3_thread_send`: "The usage limit has reset. Continue your ticket and return a status word." Neither counts as an attempt or toward the four handoffs.

## Child brief

Fill the angle-bracket fields and send the rest word for word. In [Auto mode](#auto-mode), change the first line as that section says.

```
/wayfinder-runner <ticket name>

Before anything else, run `printf 'wfm-%s\n' '<slug>-<ticket number>-<run>'` once. If the skill does not load, read ~/.claude/skills/wayfinder-runner/SKILL.md and follow it. You are a child of a wayfinder-master thread: follow "Started by wayfinder-master" in that skill. Map: .plan/maps/<slug>/map.md. Ticket: <ticket file path>.
```

## Ticket messages

Post one line when each child starts and one when it returns. The final report carries the detail.

On spawn:

```
▶ Started: #<number> <ticket name> · <model> · <effort>
```

On return:

```
✅ Done: #<number> <ticket name> · <the child's Decision line>
■ Stopped: #<number> <ticket name> · <the child's Problems, in one line>
↻ Handed off: #<number> <ticket name> · audit round <r>
⏸ Waiting: #<number> <ticket name> · <what it needs from the user>
```

## CI

Children never run CI. A project without remote CI gets the local type check and tests instead. The master runs CI twice: once per batch on the merged master branch ([Batch merge](#batch-merge) step 3), and once more at [Session end](#session-end) for the release upload. Each run costs a CI slot and, with an upload, a release build, so start no others.

To run CI on a branch: if the workflow starts on push, find the run with `gh run list --branch <branch> --limit 1`. If it is `workflow_dispatch` only, start it with `gh workflow run <workflow> --ref <branch>`. Run `gh run watch <id> --exit-status` as a background command and wait for it with `t3_background_wait`. Never start a run for `main`.

## Batch merge

1. On the master branch, merge each `DONE` child branch with `--no-ff`, in blocking order where there is one. Resolve conflicts with the `resolving-merge-conflicts` skill.
2. Add every child's Decisions line to `map.md`. Write the surfaced tickets yourself, as `.plan/README.md` says, with their `blocked_by` in the same pass. Turn any fog the answers made specific into tickets. Append the batch to the [Run log](#run-log). Make this one `plan:` commit.
3. Run the type check and the tests on the merged master branch. Push it and, if the project has remote CI, run [CI](#ci) on it, with no upload input set. This is the batch's only CI run, so a failure can come from any ticket in it or from the merge. Fix it on the master branch with a sonnet subagent, giving it the failing logs and the batch's merged diff. If the failure can't be reproduced from the logs and needs runtime instrumentation, use the `diagnosing-bugs` skill for the fix instead. After three failed fixes, stop and report.
4. **Clean up the batch.** Do this only when step 3 is green and the master branch is pushed. Take every branch this batch's tickets used, including the earlier branches of any [Handoff](#handoff). First list the open pull requests with `gh pr list --state open --limit 1000 --json headRefName,baseRefName`. If `origin` is on GitHub and that command fails, delete no remote branch. Clean up each one that `git merge-base --is-ancestor <branch> wayfinder/<slug>-master` accepts:
   1. Remove its worktree with `git worktree remove <path>`, with no `--force`. Find the path with `git worktree list --porcelain`.
   2. Delete the local branch with `git branch -d <branch>`.
   3. If it was pushed, delete the remote branch with `git push origin --delete <branch>`.

   Never force a delete. Leave these alone: a branch that is not an ancestor (a given-up ticket and its `Last child thread:` branch), a worktree with uncommitted changes (the remove fails, so keep it), the branch and worktree of a `WAITING` child, a head or base branch of an open pull request, and the master branch.

   **Then sweep older branches**, so leftovers from earlier runs and other chats go too. Run `git fetch --prune origin`. `<base>` is `origin/<default>`, where `<default>` is the default branch. In a repo with no `origin`, skip the fetch and the remote half, and `<base>` is the local default branch. List the finished `t3/`, `wayfinder/` and `worktree-agent-` branches:

   ```
   git for-each-ref --merged=<base> --format='%(refname:short)' 'refs/heads/t3' 'refs/heads/wayfinder' 'refs/heads/worktree-agent-*'
   git for-each-ref --merged=<base> --format='%(refname:lstrip=3)' refs/remotes/origin/t3 refs/remotes/origin/wayfinder 'refs/remotes/origin/worktree-agent-*'
   ```

   Keep these names, locally and on `origin` alike: every `wayfinder/*-master`, every branch that `git worktree list --porcelain` names, merged or not (a running chat's branch is one) and every head or base branch in that pull request list. Delete the rest without asking:

   - Local: `git branch --set-upstream-to=<base> <branch>`, then `git branch -d <branch>`, each as its own command with nothing chained. If `-d` refuses, keep the branch.
   - Remote: a single `git push origin --delete <branches>` command, nothing chained to it.

   The sweep removes no worktrees.

   Finish with `git worktree prune`. Count what you deleted and list what you kept from this batch with the reason. The thread records stay.
5. Ask the user once with `AskUserQuestion`, and put a batch summary above it in the same message, written in the `simply` style (answer first, short sentences, everyday words): each ticket's decision report path, SHA, audit verdict and CI result, plus the cleanup counts and anything kept. The merge question's options are "Merge the batch to main", "Keep it on the master branch", "Merge to main and stop" and "Stop". When the batch's merged diff against `main` is over about 300 changed lines, or a file crosses 1000 lines, add a second question in the same call: "Run a thermo-nuclear review of this batch first?" with "Yes, once" and "No". When the batch touches logins, data deletion or concurrency, offer `blast-radius` the same way. On "Yes", start one sonnet subagent on that skill with the merged diff, run it once (never in a loop), put its findings in the summary, and then ask the merge question again. Fixing its findings is the user's choice, not an automatic step. On "Merge", merge the master branch to main and push without forcing. On "Keep", start the next batch from the master branch. On "Merge to main and stop", merge and push as for "Merge", then run [Session end](#session-end), including its upload, and write the final report. On "Stop", run [Session end](#session-end) and write the final report.

## Session end

When the frontier is empty or the user ends the run, and the master branch holds work, check the project's notes for an upload input the master sets at session end. If there is one, run [CI](#ci) on the master branch once with it set, and put the result in the final report. Skip this when the last batch's CI was red or the user chose "Stop" over a red run.

## Escalation

A stopped ticket keeps its thread. The thread's worktree, branch and history hold everything the child learned. A fresh child has to pay to learn it again. Restarted children have cost a third of a run's spend.

1. **First `STOPPED`: resume.** Move the thread up one step with `t3_thread_configure` (`threadId` set to the child's `childThreadId`). A sonnet child goes to `claude-opus-5-6` at medium effort. So does a GPT child, as [Moving a GPT child to Claude](#moving-a-gpt-child-to-claude) describes. An opus child stays on its model at xhigh effort. Use `claude-fable-5-2` only when the user asks for it. If the tool has no effort option, change the model only. Then send it the open problems with `t3_thread_send`. The resume is the ticket's second attempt and gets five audit rounds of its own.
2. **Second `STOPPED`: give it up.** Tell the child to commit its work as a draft. On the master branch, unclaim the ticket and add `Last child thread: <childThreadId> | branch <branch>` as the ticket file's last line, in one commit. List the ticket in the batch summary.
3. **Picking it up later.** A later batch takes a ticket with that line only when the user asks. Claim it, then send that thread this message with `t3_thread_send`: "Merge `wayfinder/<slug>-master` into your branch, then continue with these open problems: <problems>." That resume is one attempt with five rounds. If it stops, give the ticket up again as in step 2. If the old thread cannot be found, start a new child from the saved branch.

If the user asks you to keep retrying a stopped ticket, each request buys one resume of its thread, as in step 3.

## Moving a GPT child to Claude

A GPT child that stopped, or that ran out of GPT usage with or without a status word, goes on in its own thread on Claude. Its worktree can hold uncommitted work, so start no replacement.

1. Set its thread with `t3_thread_configure` to `instanceId` `claudeAgent`. A stopped child gets the model and effort from [Escalation](#escalation). One that ran out of usage gets the Claude default for its ticket type, and that move does not count as an attempt.
2. Send it this with `t3_thread_send`: "You now run in Claude Code, so codex.md no longer applies. First run `printf 'wfm-%s\n' '<slug>-<ticket number>-<run>'` once. Then read your ticket and your branch's diff, uncommitted work included, and <fix these open problems: <problems> | continue your ticket>. Return a status word." The move starts a new transcript, and without that tag the context check and the slot count cannot see the child.

## Handoff

A `HANDOFF` without a `Limit:` line means the child passed 300k tokens of context, committed its work, and wrote a `## Handoff` section into the ticket on its branch. A fresh thread that starts from that section costs less per turn than the old one. Handle it without asking the user:

1. Call `delegate_task` with the old child's provider, model, effort, role and `isolation: "worktree"`, a title of `<ticket name> (handoff <n>)`, and the [Child brief](#child-brief) with this line added at its end: "Pick up the `## Handoff` section in the ticket on branch `<branch>` at `<sha>`. Create a new branch from it, because the old worktree still holds that branch."
2. Replace the ticket's `taskId` and `childThreadId` with the new ones. From now on, Escalation acts on the new thread.
3. A handoff does not count as an attempt. The audit round count carries over in the `## Handoff` section. A ticket's fourth handoff means it is too big for one ticket. Give it up as in Escalation step 2 and mark it "needs a split" in the batch summary.

## Run log

`.plan/maps/<slug>/assets/run-log.md` keeps data for later audits and is not shown to the user. At each batch merge, run the [Token report](#token-report) script and append one line per ticket of the batch:

```
| <ticket> | <type> | <model> | <effort> | <why that model> | <review rounds> | <stuck or handoffs> | <tokens> | <cost> |
```

Write `-` for what a thread did not record.

## Token report

Show it only when the user asks. Run:

```
python3 -I ~/.claude/skills/wayfinder-master/token-report.py --since <start time> --baseline <this thread's model> \
  master=wfm-<slug>-master-<run> '<ticket name>=wfm-<slug>-<ticket number>-<run>' ...
```

List the master first, then one entry per child started so far. The script reads Claude Code transcripts. It covers the master, every child, and each child's Claude council seat and fixer subagents. The Gemini and GPT council seats have no transcript, so say they were not measured. It prints a table per thread and model with input, cache write, cache read, output and cost, then two savings lines:

- Routing savings are measured. They are the same tokens priced as if every thread ran on the baseline model, minus the actual cost.
- Fresh-context savings are an estimate. They are the cache reads one thread would have repeated if it had run every child ticket in turn.

Show the script's output as it is. Then add one line per child with the model it ran on and why. The script names any thread it could not find. The script does not read a GPT child's transcript, so say it was not measured. Prices live in `prices.json` next to the script. Edit that file when prices change.

## Final report

Write it in the `simply` style:

1. One headline sentence.
2. **Needs your attention**: stuck or waiting tickets, work on the master branch that is not on main, skipped approvals, and in [Super-auto mode](#super-auto-mode) every step it skipped, with why and the command to run it.
3. A table with one row per ticket: name, result, model and why, commit, links to the thread and decision report.
4. Checks: each batch's CI result and merge answer, and the session-end upload.
5. What is ready next.

Then, only if one applies, one `AskUserQuestion` with multiSelect on: "Survey the codebase with improve-codebase-architecture" (only when the frontier is empty), "Create a verification skill" (only when the repo has a runnable app and no `verify-*` skill), and "Skip". Run what the user picks.
