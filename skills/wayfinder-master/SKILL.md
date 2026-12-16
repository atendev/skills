---
name: wayfinder-master
description: Dispatch Wayfinder frontier tickets to /wayfinder-runner child threads in batches, route each to the cheapest model that can do it, and merge each finished batch.
disable-model-invocation: true
---

This thread is a **dispatcher**. It sends tickets to children, runs CI once per batch, keeps the map, and merges each batch. Children resolve every ticket, grilling included. The master's context stays small because it holds only `map.md`, one ticket body at a time, and each child's short report. Diffs, audit rounds and interviews stay inside the children.

## Standing rules

- Run the Jev intake audit once for this thread, as CLAUDE.md says. Its halt rule covers only this thread's own model.
- The tracker is `.plan/` when the repo has `.plan/README.md`. Read its "Rules" and "Resolving a ticket" sections once. Otherwise use the issue tracker.
- Read `.plan/maps/<slug>/map.md` once at the start, and again after each batch merges. Read a ticket body only right before you route it.
- Refer to every ticket by its name.
- The master works on the **master branch**, `wayfinder/<slug>-master`, cut from the default branch. It holds the map edits (claims, Decisions lines, new tickets) and the merged work of every batch. Children's worktrees start from its latest commit, so commit there before you start any child.
- Children commit and push their own branch. Only the master merges, and only at the end of a batch.
- Call `orchestrator_capabilities` once before the first child starts. It tells you the valid model IDs and whether `effort` is an option.
- One master per map. Masters on different projects run side by side, and each has its own budget of 3 child threads, set in [Pick a batch](#loop). On Nov 13, five runs with no cap put 25 Opus threads in one hour and used up the 5-hour limit mid-batch. Before tagging this thread, run `python3 -I ~/.claude/skills/wayfinder-master/active-runs.py --slug <slug>`. A `same map:` run with 0 active child threads is an old master that the user replaced to get a fresh context, so go ahead without asking. If a `same map:` run has active child threads, ask with AskUserQuestion: "Leave it to that master (Recommended)" or "Start anyway". On "Leave it", end the turn.
- At the start, note the UTC start time and set `<run>` to the Unix seconds. Then run `printf 'wfm-%s\n' '<slug>-master-<run>'` once. This tags this thread's transcript for the [Token report](#token-report).
- The master's own context can fill up or be replaced. Before a pause, a handoff or a replacement, run the `handoff` skill. It writes the run tag, the batch number, the child threads still running, and the next ticket to `.agent-state.md`. A replacement master starts with `session-pickup` and reads that file, not the earlier run history. When this master's own context passes the handoff limit, start the replacement yourself; never ask the user to spawn it. After the `handoff` skill, call `t3_thread_launch` in the same project with this thread's model and modes and the message `/wayfinder-master <this run's arguments>` followed by "Run `session-pickup` from `.agent-state.md` before anything else." Post its link to the user, then end your turn.

## Auto mode

Auto mode is on when the user's message that starts this skill includes the phrase `auto-mode`. It passes the runner's own Auto mode to every child, so a grilling child resolves its ticket with a grilling subagent and the council instead of interviewing the user. In auto mode:

- Write the [Child brief](#child-brief)'s first line as `/wayfinder-runner <ticket name> auto-mode`. The runner turns on its Auto mode when that phrase is in its starting message.
- Replace the brief's "Grilling ticket" bullet with this one: "Grilling ticket: resolve it as the runner's Auto mode section says. Return QUESTIONS only when the runner's Stop and ask section tells you to stop."
- Skip Loop step 4. Wait for reports.

Everything else stays the same, including the routing in Loop step 2, the active-run check, the batch gate in [Batch merge](#batch-merge) step 5, and the Stop and ask, Shell guard and Jev halt rules.

## Loop

1. **Pick a batch.** Run `python3 -I ~/.claude/skills/wayfinder-master/active-runs.py --run <run>` and read its `slots free:` line. It counts only this run's children. A child frees its slot when its turn ends or it is cancelled. The batch size is the number of free slots, at most 3. If no slot is free, tell the user which of this run's children hold them and end the turn. Take that many open, unblocked, unclaimed tickets from `map.md`, with no blocking link between them. A ticket that ends with a `Last child thread:` line was given up in an earlier batch. Resume that thread as [Escalation](#escalation) describes, instead of doing steps 2 and 3.
2. **Pick each child's model.** The ticket's `type:` sets the default:
   - research: sonnet, medium effort
   - task: sonnet, high effort
   - grilling or design: opus, high effort

   Then run `ask_jev_model_audit` with `current_model` set to this thread's model ID and `task_prompt` set to only the ticket body and its `type:`. Jev can raise a sonnet default to opus, but only when it returns opus with a `task_scope` of `complex_architecture` and a `model_confidence` of 70% or more. Effort stays at the default and never goes above high. Keep xhigh and max for [Escalation](#escalation) resumes. The audit's `model_match` and `recommended_skills` play no part in routing. If Jev returns an error, keep the default.

   Record the pick and the reason (default, or Jev raise with its confidence) for the final report.
3. **Claim and spawn.** Claim every ticket in the batch on the master branch in one commit. Then call `delegate_task` once per ticket with `isolation: "worktree"`, `mode: "async"`, `role` set to `implementation`, `research` or `design` (grilling), `target.model` and `target.options.effort` from step 2, a title of the ticket's name, and the brief from [Child brief](#child-brief). Keep each ticket's `taskId` and `childThreadId`.
4. **Point the user at grilling children.** Skip this step in [Auto mode](#auto-mode). A grilling child interviews the user in its own thread. Tell the user once which thread to open, with its link. Then end the turn and wait for reports.
5. **Answer each report** as it arrives. Each one starts with a status word:
   - `DONE`: mark the ticket done and wait for the rest of the batch.
   - `STOPPED`: run [Escalation](#escalation).
   - `HANDOFF`: run [Handoff](#handoff).
   - `QUESTIONS`: put the child's questions, options and recommendations into one `AskUserQuestion`, then send the answers to the child with `t3_thread_send`.
   - **No status word**: a child whose turn ended with no status word is idle, not working. Read its thread status with `t3_thread_read` (limit 3). If no run is active, send it this with `t3_thread_send`: "Your turn ended without a status word. Continue now and return DONE, STOPPED, HANDOFF or QUESTIONS." Say so in your next message. Never tell the user "still waiting" about a child with no active run. Before any "waiting" message, check that every child that hasn't reported has a running run.
6. **Merge the batch** when every ticket in it is `DONE` or given up. Run [Batch merge](#batch-merge).
7. **Repeat** from step 1 until the frontier is empty or the user ends the run. Then run [Session end](#session-end) and write the final report.

## Child brief

Fill the angle-bracket fields and send the rest word for word. In [Auto mode](#auto-mode), change the first line and the grilling bullet as that section says.

```
/wayfinder-runner <ticket name>

Before anything else, run `printf 'wfm-%s\n' '<slug>-<ticket number>-<run>'` once. If the skill does not load, read ~/.claude/skills/wayfinder-runner/SKILL.md and follow it. The ticket is already claimed. Map: .plan/maps/<slug>/map.md. You are a child of a wayfinder-master thread. Run the runner with these changes:

- The parent session already ran the Jev audit and the user approved it. Ignore the Jev audit. Do not call `ask_jev_model_audit` and do not stop on a model mismatch.
- Leave map.md alone. Write the resolution into the ticket file only. Return the Decisions line and any surfaced tickets in your report, and the master adds them to the map.
- Grilling ticket: interview the user in this thread with AskUserQuestion. If you cannot reach the user, return QUESTIONS with the round's questions, options and your recommendation, and end your turn. The master sends back the answers.
- Research subagents: apply the "Research subagent limits" section of the runner skill. One sub-question each, its own wfs- tag with context-check every 15 tool calls, at most 60 tool calls, a stop on HANDOFF, small Bash output, findings written to the assets file as it goes.
- Step 5 (commit gate): commit every time, with no question to the user. Write the decision report to `.plan/maps/<slug>/assets/<ticket-file>-report.md` and commit it with the work. Skip unslop on it; the master's batch summary is what the user reads. The master merges. Your branch never merges.
- Steps 6 and 7 (CI): skip them. Never start a CI run. Push the branch without forcing. If the repo works through PRs, open one against `wayfinder/<slug>-master` and link it. The master runs CI on the merged batch.
- Step 8: record the resolution in the ticket file, commit, push, and return DONE.
- After five audit rounds without APPROVE, or a failure you cannot explain, return STOPPED with the open problems. Round five is the last round, even if a later message asks you to keep going. The master answers that by starting a new attempt.
- Never end your turn while waiting on council replies or any other background result. Wait inside your turn. End a turn only with a status word.
- Context limit: follow the runner's "Context limit" section with the wfm- tag above. On HANDOFF, commit, write the `## Handoff` section into the ticket file, return HANDOFF and end your turn.

- Timing: follow the runner's "Timing" section. Run its close before the DONE commit.

Report format, at most 7 lines plus the Surfaced list:
<STATUS> | <ticket name> | branch <branch> | sha <sha or -> | audit <verdict, round number, the three seat scores and the count of minor problems declined>
Work: <commits> commits | <files> files, +<added> -<removed> | <passing> tests pass   (from `git rev-list --count` and `git diff --shortstat` against the master branch)
Report: <decision report path>
PR: <url or ->
Decision: <one-line Decisions pointer, on DONE>
Timing: <the close's Timing line, on DONE>
Problems: <one line each, on STOPPED>
Surfaced: <title | type | blocked-by ticket names>, one per line, on DONE
```

## Ticket messages

Post one message to the user when each child starts, and one when it returns `DONE`, `STOPPED` or `HANDOFF`. Use these templates as written. Fill the fields from the master's own state and the child's report. Write `-` for a field you don't have, and leave out a line whose list is empty.

On spawn:

```
▶ **Started: #<number> <ticket name>**
<Type> · Batch <b>, slot <s> of 3 · Attempt <a>, handoff <h>

- **Model:** <model> · <effort>
- **Branch:** `<child branch>` from `wayfinder/<slug>-master`
- **Started:** <local time> · run `wfm-<slug>-master-<run>`
```

On `DONE`, using the child's `Timing:` line for Time, Phases, Events and Cost:

```
✅ **Done: #<number> <ticket name>**
<Type> · <model> · <effort> · Batch <b>: <done> of <size> done · <local time>

**Decision:** <the child's Decision line>

| | |
|---|---|
| **Work** | <n> commits · <files> files, +<added> −<removed> · <passing> tests pass |
| **Audit** | <verdict> in round <r> · Claude <score> · Gemini <score> · GPT <score> · <n> minor declined |
| **Time** | <wall> wall · <active> active · <user> user · <wait> wait · <blocked> blocked |
| **Phases** | <phase> <time> · … · audit <time> (<r> rounds) · … |
| **Events** | <n> tools (<n> subagent) · <n> limit hits (<kinds>) · <n> compactions · <n> handoffs · <ctx peak> peak context |
| **Cost** | <$ per model> · Gemini and GPT seats not measured |
| **Report** | `<decision report path>` |

**Surfaced**
- #<number> <title> · <type> · blocked by <tickets>
```

On `STOPPED` or `HANDOFF`, use the `DONE` layout with the header `■ **Stopped: …**` or `↻ **Handed off: …**`. Replace the Decision line with **Problems:** (one per line) or **Handoff:** `<branch>` · audit round <r>. Leave out Surfaced. These children return no `Timing:` line. Get it with `python3 -I ~/.claude/skills/wayfinder-runner/wf-time.py close --slug <slug> --ticket <number> --dry-run`, which records nothing.

## CI

Children never run CI. The master runs it twice: once per batch on the merged master branch ([Batch merge](#batch-merge) step 3), and once more at [Session end](#session-end) for the release upload. Each run costs a CI slot and, with an upload, a TestFlight build, so start no others.

To run CI on a branch: if the workflow starts on push, find the run with `gh run list --branch <branch> --limit 1`. If it is `workflow_dispatch` only, start it with `gh workflow run <workflow> --ref <branch>`. Run `gh run watch <id> --exit-status` as a background command and wait for it with `t3_background_wait`. Never start a run for `main`.

## Batch merge

1. On the master branch, merge each `DONE` child branch with `--no-ff`, in blocking order where there is one. Resolve conflicts with the `resolving-merge-conflicts` skill.
2. Add every child's Decisions line to `map.md`. Create the surfaced tickets with the `to-tickets` skill, numbered after the map's highest, with their blocking links written in the same pass. Turn any fog the answers made specific into tickets. Make this one commit, in the CLAUDE.md commit style.
3. Run the type check and the tests on the merged master branch. Push it and run [CI](#ci) on it, with no upload input set. This is the batch's only CI run, so a failure can come from any ticket in it or from the merge. Fix it on the master branch with a sonnet subagent, giving it the failing logs and the batch's merged diff. If the failure can't be reproduced from the logs and needs runtime instrumentation, use the `diagnosing-bugs` skill for the fix instead. After three failed fixes, stop and report.
4. **Clean up the batch.** Do this only when step 3 is green and the master branch is pushed. Take every branch this batch's tickets used, including the earlier branches of any [Handoff](#handoff). Clean up each one that `git merge-base --is-ancestor <branch> wayfinder/<slug>-master` accepts:
   1. Remove its worktree with `git worktree remove <path>`, with no `--force`. Find the path with `git worktree list --porcelain`.
   2. Delete the local branch with `git branch -d <branch>`.
   3. If it was pushed, delete the remote branch with `git push origin --delete <branch>`.

   Never force a delete. Leave these alone: a branch that is not an ancestor (a given-up ticket and its `Last child thread:` branch), a worktree with uncommitted changes (the remove fails, so keep it), and the master branch. Finish with `git worktree prune`. Count what you deleted and list what you kept with the reason. The thread records stay.
5. Ask the user once with `AskUserQuestion`, and put a batch summary above it in the same message, written in the `simply` style (answer first, short sentences, everyday words): each ticket's decision report path, SHA, audit verdict and CI result, plus the cleanup counts and anything kept. The merge question's options are "Merge the batch to main", "Keep it on the master branch" and "Stop". When the batch's merged diff against `main` is over about 300 changed lines, or a file crosses 1000 lines, add a second question in the same call: "Run a thermo-nuclear review of this batch first?" with "Yes, once" and "No". On "Yes", start one sonnet subagent on the `thermo-nuclear-code-quality-review` skill with the merged diff, run it once (never in a loop), put its findings in the summary, and then ask the merge question again. Fixing its findings is the user's choice, not an automatic step. On "Merge", merge the master branch to main and push without forcing. On "Keep", start the next batch from the master branch. On "Stop", run [Session end](#session-end) and write the final report.

## Session end

When the frontier is empty or the user ends the run, and the master branch holds work, check the repo's CI docs for an upload input the master sets at session end (`testflight` in nichiji-ios, started with `-f testflight=true`). If there is one, run [CI](#ci) on the master branch once with it set, and put the result in the final report. Skip this when the last batch's CI was red or the user chose "Stop" over a red run.

## Escalation

A stopped ticket keeps its thread. The thread's worktree, branch and history hold everything the child learned. A fresh child has to pay to learn it again. On Nov 13 and 14, re-started children cost $168 of the $480 the master runs spent.

1. **First `STOPPED`: resume.** Move the thread up one step with `t3_thread_configure` (`threadId` set to the child's `childThreadId`). A sonnet child goes to opus at high effort. An opus child goes to xhigh effort. If the tool has no effort option, change the model only. Then send it the open problems with `t3_thread_send`. The resume is the ticket's second attempt and gets five audit rounds of its own.
2. **Second `STOPPED`: give it up.** Tell the child to commit its work as a draft. On the master branch, unclaim the ticket and add `Last child thread: <childThreadId> | branch <branch>` as the ticket file's last line, in one commit. List the ticket in the batch summary.
3. **Picking it up later.** A later batch takes a ticket with that line only when the user asks, or when a merged decision changed its question. Claim it, then send that thread this message with `t3_thread_send`: "Merge `wayfinder/<slug>-master` into your branch, then continue with these open problems: <problems>." That resume is one attempt with five rounds. If it stops, give the ticket up again as in step 2.

If the user asks you to keep retrying a stopped ticket, each request buys one resume of its thread, as in step 3.

## Handoff

`HANDOFF` means the child passed 150k tokens of context, committed its work, and wrote a `## Handoff` section into the ticket on its branch. A fresh thread that starts from that section costs less per turn than the old one. Handle it without asking the user:

1. Call `delegate_task` with the old child's model, effort, role and `isolation: "worktree"`, a title of `<ticket name> (handoff <n>)`, and the [Child brief](#child-brief) with this line added after the map line: "Pick up the `## Handoff` section in the ticket on branch `<branch>` at `<sha>`. Create a new branch from it, because the old worktree still holds that branch."
2. Replace the ticket's `taskId` and `childThreadId` with the new ones. From now on, Escalation acts on the new thread.
3. A handoff does not count as an attempt. The audit round count carries over in the `## Handoff` section. A ticket's fourth handoff means it is too big for one ticket. Give it up as in Escalation step 2 and mark it "needs a split" in the batch summary.

## Token report

Show it when the user asks, at any point in the run, and offer it at the end. Run:

```
python3 -I ~/.claude/skills/wayfinder-master/token-report.py --since <start time> --baseline <this thread's model> \
  master=wfm-<slug>-master-<run> '<ticket name>=wfm-<slug>-<ticket number>-<run>' ...
```

List the master first, then one entry per child started so far. The script reads Claude Code transcripts. It covers the master, every child, and each child's Claude council seat and fixer subagents. The Gemini and GPT council seats have no transcript, so say they were not measured. It prints a table per thread and model with input, cache write, cache read, output and cost, then two savings lines:

- Routing savings are measured. They are the same tokens priced as if every thread ran on the baseline model, minus the actual cost.
- Fresh-context savings are an estimate. They are the cache reads one thread would have repeated if it had run every child ticket in turn.

Show the script's output as it is. Then add one line per child with the model it ran on and why. The script names any thread it could not find. A child on a non-Claude provider has no transcript, so say it was not measured. Prices live in `prices.json` next to the script. Edit that file when prices change.

## Time report

The master marks its own phases the way the runner does, with one Bash call at each start: `printf 'wft %s\n' '<phase>'`. The phases are `route` (Loop steps 1 to 3), `ci`, `merge` (Batch merge steps 1 to 4) and `gate` (Batch merge step 5). Time spent waiting for child reports counts without a mark. Do not mention the marks in replies.

Children close their own tickets and return the `Timing:` line. For the final report, run:

```
python3 -I ~/.claude/skills/wayfinder-runner/wf-time.py close --slug <slug> --run <run>
python3 -I ~/.claude/skills/wayfinder-runner/wf-time.py report --slug <slug> --since <start time> --phases
```

The first command records this thread's own time. The second prints one row per ticket and one for the master. Each row shows wall, active, user-wait, other-wait and limit-blocked time, audit rounds, tool calls, limit hits, compactions and handoffs. It then prints the totals per phase across tickets. Show its output as it is. A child on a non-Claude provider has no transcript, so it has no row.

## Final report

Write the final report in the `simply` style (answer first, short sentences, everyday words). For each ticket, give its name, the model and effort with the reason (default or Jev raise), any escalation, the commit SHAs, the decision report path, and the child's thread link. Then give each batch's CI result and merge answer, the session-end upload result, list the tickets still on the frontier, and say whether the master branch holds work that is not on main. Include the [Time report](#time-report) output. End with one `AskUserQuestion` with multiSelect on, offering "Show the token report", "Survey the codebase with improve-codebase-architecture" (only when the frontier is empty), "Create a verification skill" (only when the repo has a runnable app and no `verify-*` skill), and "Skip". Run what the user picks.
