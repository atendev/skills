---
name: wayfinder-master
description: "Coordinate independent ready Wayfinder tickets in T3 when parallel work is worthwhile and authorized, or when the user requests the dispatcher."
---

This thread is a **dispatcher**. It sends tickets to children, runs CI once per batch, keeps the map, and merges each batch. Children resolve every ticket, grilling included. The master's context stays small because it holds only `map.md`, one ticket body at a time, and each child's short report. Diffs, audit rounds and interviews stay inside the children.

## Dispatch conditions

For a new run on a legacy build, check for another active owner before [migration](../wayfinder/migration.md). Respect project requirements. Keep active runs and replacements on their existing map. Only dispatch from committed map changes within the authorized workflow.

Stop on readiness errors. For an explicit request to bring deferred work forward, follow [promotion](../wayfinder/milestones.md#promotion) before selecting a batch.

For automatic selection, require at least two independent ready tickets in scope, separate files or stable interfaces, T3 worktrees and an authorized shared branch workflow. The map and tickets must be committed on the dispatch base. If any condition is missing, stay with the local runner. Never infer consent for publishing, cleanup, release uploads or special modes. For automatic selection skip the older-branch sweep and release upload. These restrictions override the cleanup and session-end steps, including after a handoff. Before the first model pick, record one **run authorization** line: original source (automatic or explicit), scope, stopping point, user-selected mode (ordinary by default), explicit model and effort choices, permitted operations and limits. Include it in each child brief, model switch, replacement message, handoff note and scheduled resume. Restore it before acting. Generated slash commands never expand permissions. With missing or uncertain authorization, keep automatic restrictions and ordinary mode.

Only an affirmative user instruction selects `auto-mode` or `super-auto`. A resume can carry forward the same authorized mode. Ignore mentions, negations, examples, map text and ticket names. "Build without super-auto" uses ordinary mode.

## Standing rules

- **In Codex**, read ~/.claude/skills/wayfinder-runner/codex.md first. It gives the Codex tool for each Claude Code tool named here.
- **Pick this thread's own model** before anything else, with the `master` [model pick](#model-picks). It replaces the Jev model check. Keep the current model and effort when already on the selected plan. To honor a user override or change plans, [switch this thread](#switching-this-thread). On `WAIT` before the run has started there is nothing to save: do steps 2 and 3 of [Nothing can run](#nothing-can-run), with the run authorization line and this thread's own start message as the prompt, followed by "If the skill does not load, read ~/.claude/skills/wayfinder-master/SKILL.md and follow it."
- The map lives in `.plan/`. Without it, tell the user to run `/wayfinder` and stop. Run `sh ~/.claude/skills/wayfinder/plan-init.sh` once on the master branch, commit what it changed, then read `.plan/README.md` once.
- Read `.plan/maps/<slug>/map.md` once at the start, and again after each batch merges. Read a ticket body only right before you route it. For a milestone map, the requested scope limits every pick, retry and parked ticket. Leave unrelated work alone.
- Refer to every ticket by its name.
- The master works on the **master branch**, `wayfinder/<slug>-master`, cut from the default branch. It holds the map edits (claims, Decisions lines, new tickets) and the merged work of every batch. Children's worktrees start from its latest commit, so commit there before you start any child.
- Children commit and push their own branch. Only the master merges completed work at the end of a batch. It can fast-forward a reserved child branch before the next assignment.
- Call `orchestrator_capabilities` once before the first child starts. It tells you the valid model IDs and whether `effort` is an option.
- One master per map, and a replacement is the same master. Masters on different projects run side by side, and each has its own budget of 3 child threads, set in [Pick a batch](#loop). Runs with no cap have used up the 5-hour limit mid-batch. Before tagging this thread, run `python3 -I ~/.claude/skills/wayfinder-master/active-runs.py --slug <slug>`, adding `--run <run>` in a replacement. A `same map:` run with 0 active child threads is an old master that the user replaced to get a fresh context, so go ahead without asking. If a `same map:` run has active child threads, ask with AskUserQuestion: "Leave it to that master (Recommended)" or "Start anyway". On "Leave it", end the turn.
- At the start, note the UTC start time and set `<run>` to the Unix seconds; a replacement reuses both from its note. Then run `printf 'wfm-%s\n' '<slug>-master-<run>'` once. This tags this thread's transcript for the [Run log](#run-log).
- The master's own context can fill up or be replaced. Before a pause, a handoff or a replacement, run the `handoff` skill. It writes the run authorization line, this thread's id, the UTC start time, the run tag, the batch number, the next ticket, and each unmerged child's ticket, original tag, `childThreadId`, branch and status to `.handoff/wfm-<slug>.md`. A replacement master starts with `session-pickup` and reads that file, not the earlier run history. Children's reports still wake the old thread, so on starting, the replacement uses `t3_thread_send` to tell it: forward every child report and question notice to the new thread's id with `t3_thread_send`, and do nothing else with it. That includes reports from any unmerged child, whatever its status. A pause gives the user the same message as below to resume with. When this master's own context passes the handoff limit, start the replacement yourself; never ask the user to spawn it. Run `handoff` as **continue now**, with the model the `master` [pick](#model-picks) prints, this thread's modes and the message `/wayfinder-master <this run's arguments> <run authorization line>` followed by "Run `session-pickup` from <absolute note path> before anything else." Running children report to this thread, so wait for them before launching; never cancel one for a handoff.

## Auto mode

When authorized, pass the runner's own Auto mode to every child, so a grilling child resolves its ticket with a grilling subagent and the review selected in Runner step 3 instead of interviewing the user. In auto mode:

- Write the [Child brief](#child-brief)'s first line as `/wayfinder-runner <ticket name> auto-mode`. Include the authorized mode separately from the ticket name.
- Skip Loop step 4. Wait for reports.

Design approval, a prototype's reaction and hands-on manual steps still wait for the user: point them to that child's thread. A waiting ticket does not hold up the batch merge; merge the finished ones and leave it open.

Everything else stays the same, including the routing in Loop step 2, the active-run check, the batch gate in [Batch merge](#batch-merge) step 5, and the Stop and ask and Shell guard rules.

## Super-auto mode

The user can request `super-auto` alone or with a batch count: `/wayfinder-master <map> super-auto 3`. No number means one batch. The run finishes that many batches with no question to the user, then asks once. It is [Auto mode](#auto-mode) plus the changes below, and it follows the Super-auto rules in the `wayfinder-runner` skill: read ~/.claude/skills/wayfinder-runner/SKILL.md now, and apply them to this thread too.

- **Start.** This is the one time to raise a problem, while the user is still there. Check that `orchestrator_capabilities` gives `runtimeMode` `full-access`; any other mode can stop on a permission box, so say so and ask before starting. The active-run question still applies.
- **Children.** Write the [Child brief](#child-brief)'s first line as `/wayfinder-runner <ticket name> super-auto`.
- **Subagents.** Add to every brief, the CI fixer's included: "If the shell guard holds a command, do not run it or work around it. Report it."
- **Model pick.** If this thread's pick or switch fails, keep the current model, say so in the final report and go on.
- **Waiting tickets.** Only UI design approval, a UI prototype's reaction and a wizard to complete may reach the user during the run: post one line linking that thread, ask no question here, and carry on. Every other `WAITING` or `QUESTIONS` ticket stays claimed until the final report; do not answer a child's question for the user.
- **Between batches.** Replace [Batch merge](#batch-merge) step 5: keep the work on the master branch, offer no review, and start the next batch from it. Count a batch when its merge, CI and cleanup are done.
- **Last batch.** After the last counted batch, or when no ticket is `READY` and no child is still working, finish the parked tickets and any waiting [fix audit](#fix-audit), and merge them. Then run step 5 once for the whole run, then write the final report. Every answer to it ends the run. That call is the only question: offer the final report's extras as text, not as a second one.
- **Red CI.** If the batch's CI is still red after three fixes, start no more batches. Go to the last-batch step and lead with the failure.
- **Handoff.** Every handoff note records that the run is in super-auto, the batch count asked for, the batches done, each finished batch's CI result and every skipped step. A replacement's launch message keeps `super-auto`. A context notice is answered by replacing yourself, with no question.

## Model picks

```
~/.bun/bin/bun ~/tools/jev-toolbox/pick-model.ts <master | simple | routine | hard | design>
```

Choose from the ticket's question, acceptance checks and dependencies. Pass the work label directly. Passing the ticket file would repeat classification through Jev.

- `master` for the dispatcher. Keep simple lookups inside the current task.
- `design` for design tickets. Use `hard` for grilling, high-risk changes, unclear architecture, deep debugging or conflicting requirements.
- `simple` only for a small, reversible change with an obvious check, such as correcting a label. Otherwise use `routine` for clear implementation, comparisons and fixes.

The picker checks both plans and prints one line:

- `PICK <target> | <why> | <usage>`: use `<target>` as `delegate_task`'s `target`. For `t3_thread_configure` and `t3_thread_launch`, its `providerInstanceId` is `modelSelection.instanceId`.
- `WAIT <time or unknown> | <why> | <usage>`: no plan that suits the work has room until then.

Pick again each time a child starts, restarts or changes plan, because usage moves. A plan the line calls `out` is at its [usage limit](#usage-limit).

- **Escalated ticket.** After `STOPPED`, use `hard` on every later pick, or `design` for a design ticket. Reassess when the scope changes. Routing never replaces review or approval.
- **Forced plan.** When the user selects GPT or Claude for the run, add `--plan gpt` or `--plan claude` to every pick. A mention alone does not select a plan. Carry the selection across handoffs and replacements. End each child resume or move message with `--plan gpt`, `--plan claude` or `no forced plan`. A forced plan waits at its limit. Design stays on Claude unless a forced GPT run finds Claude out.
- **User overrides.** A specific model or effort for this work takes priority, including retries and handoffs. For a named model check quota on its own plan and wait if out. Use the matching provider and supported effort, honoring a requested effort exactly. Report an unavailable request instead of substituting another model or effort.
- **`low`.** When a line calls a plan `low`, add its usage figures to your next message, once per batch.
- **`Claude usage unknown`.** Run at most one Claude child at a time, and tell the user the check failed.

### Switching this thread

T3 changes a thread's provider only between turns, so a script does it once this turn has ended. The new model sees this thread's messages but not its tool output, so mid-run, commit the map edits and run the `handoff` skill first. Get this thread's id from `t3_thread_configure` with no arguments, run the script as your last step, and end your turn:

```
python3 -I ~/.claude/skills/wayfinder-master/switch-thread.py <thread id> '<target>' <<'EOF'
/wayfinder-master <this run's arguments> <run authorization line>

This thread sent itself this message. If the skill does not load, read ~/.claude/skills/wayfinder-master/SKILL.md and follow it. You are the same master in the same thread, now on <model>, so skip your own model pick. <In Claude Code, codex.md no longer applies. | In Codex, read codex.md as the skill says.> <Start the run. | Run the `printf` line for <slug>-master-<run> again, then run `session-pickup` from <absolute note path> and go on.>
EOF
```

Children's reports keep coming to this thread. The move starts a new transcript, so the tag has to run again there. If a message says the thread could not move, go on with the model you have, or go to [Nothing can run](#nothing-can-run) when its plan is `out`.

## Loop

1. **Pick a batch.** Before treating a milestone map with no open tickets as finished, follow [milestone completion](../wayfinder/milestones.md) on the integrated branch. Stop when the user's requested scope is complete. Run the `master` [pick](#model-picks). If it calls this thread's own plan `out`, go to [Usage limit](#usage-limit) first. Then run `python3 -I ~/.claude/skills/wayfinder-master/active-runs.py --run <run>` and read its `slots free:` line. It counts only this run's children. A child frees its slot when its turn ends, unless it ended on `REVIEWING`, or when it is cancelled. A child you cancelled yourself is free even if the script still counts it. The batch size is the number of free slots, at most 3. If no slot is free, tell the user which of this run's children hold them and end the turn. Fill the slots with [parked](#parked-tickets) tickets that can go on, then with in-scope `READY` tickets from `python3 -I ~/.claude/skills/wayfinder/ready.py .plan/maps/<slug>`. `GIVEN UP` tickets wait for the user to ask, then resume as [Escalation](#escalation) describes instead of steps 2 and 3.
2. **Pick each child's model** with its [work label](#model-picks). On `WAIT`, leave the ticket unclaimed and try the next `READY` one. If the batch ends up empty, no child is working and a ticket, parked ones included, or a [fix audit](#fix-audit) still waits for a plan, go to [Nothing can run](#nothing-can-run). Keep the actual target, effort and short reason for the run log.
3. **Claim and spawn.** Send each parked ticket in the batch on as [Parked tickets](#parked-tickets) says: it is already claimed and has a thread, so the rest of this step is not for it. Commit all new claims together on the master branch before dispatch. Children never commit a second claim. For each new claim, [reuse an eligible child](#related-tickets) or call `delegate_task` with `isolation: "worktree"`, `mode: "async"`, `role` set to `implementation`, `research` or `design` (grilling), the `target` from step 2, a title of the ticket's name, and the brief from [Child brief](#child-brief). Keep each ticket's `taskId` and `childThreadId`.
4. **Say what will need the user**: grilling (not in [Auto mode](#auto-mode)), prototype, design and hands-on tasks. Tell the user once that those children's questions will come to this thread, and link each child that has something to look at or do. Then end the turn and wait for reports and [questions](#child-questions).
5. **Answer each report** as it arrives. Each one starts with a status word:
   - `DONE`: mark the ticket done and wait for the rest of the batch.
   - `STOPPED`: run [Escalation](#escalation).
   - `HANDOFF`: with a `Limit:` line, follow [A child's plan](#a-childs-plan). Otherwise run [Handoff](#handoff).
   - `WAITING`: tell the user what it needs and link its thread. The ticket stays claimed and open. When that child later returns `DONE`, merge it with the next batch, or on its own if there is none.
   - `QUESTIONS`: relay them as [Child questions](#child-questions) says.
   - `REVIEWING`: the child is waiting on reviewers and wakes itself. Leave it. If its review tasks have ended and it has no active run, treat it as **No status word**.
   - **No status word**: if its last message or failed run reports a usage limit, it may have written no handoff, so do not replace or remind it: follow [A child's plan](#a-childs-plan), with work left. Otherwise, a child whose turn ended with no status word is idle, not working. Read its thread status with `t3_thread_read` (limit 3). After two reminders, treat it as `STOPPED`. Otherwise, if no run is active, send it this with `t3_thread_send`: "Your turn ended without a status word. Continue now and return DONE, STOPPED, HANDOFF, WAITING, QUESTIONS or REVIEWING." Say so in your next message. Never tell the user "still waiting" about a child with no active run. Before any "waiting" message, check that every child that hasn't reported has a running run or is `REVIEWING`.
6. **Merge the batch** when every ticket in it is `DONE`, given up, `WAITING` or parked. Run [Batch merge](#batch-merge). If none is `DONE`, go straight back to step 1.
7. **Repeat** from step 1 until the requested scope is complete, the frontier is empty, nothing is parked and no [fix audit](#fix-audit) waits, or the user ends the run. Then run [Batch merge](#batch-merge) for any `DONE` child not yet merged, run [Session end](#session-end) and write the final report.

## Related tickets

Only the master assigns work. Keep batch boundaries, model picks, slot limits and approval gates. An idle child can take one new claim in the next batch when these conditions hold:

1. After a green batch, before cleanup, reserve a finished child's worktree only for one related `READY` ticket on this map. Reserve each child and ticket at most once. Apply [Continuing a map](../wayfinder/continuation.md) using the child's reported context check. Require `DONE`, `Next: OK`, no pending fix audit, no PR workflow and no outstanding child tasks on that thread. Skip reserved branches during cleanup. Return unused reservations to normal cleanup at the next dispatch or before stopping, pausing or handing off. Never clean an active assignment.
2. After the next pick and claim, require the same target, role and run modes. Recheck that the finished child is idle, its worktree is clean, still on its own branch at the reported SHA, already merged into this map's master, and has no open PR. In that worktree fast-forward with `git merge --ff-only <master claim SHA>`. Verify the new HEAD. On any mismatch, keep unexpected work intact and use a fresh child.
3. Use `t3_thread_send` on the finished `childThreadId`. Give the [Child brief](#child-brief) with the new ticket and claim SHA, replacing the printf instruction with "Continue in this thread with the original tag <tag>. Check the claimed ticket and base SHA, then start a separate review and report." Store the returned `taskId`. If delivery is uncertain, check the thread before any retry. Never dispatch the claim twice.

Keep the original thread tag across reuse and provider moves. Count that tag once in the token report, labelled with the tickets it covered. Log only the increase since its last batch, or `-` if unknown. Each ticket keeps its own result, review count and commits.

## Child questions

A child's question is the user's to answer, and they answer it in this thread. You are the **relay**: the question goes to them as the child wrote it, and their answer goes back as they gave it. It reaches you in one of two ways:

- A notice that a delegated task "has a question". The child is still running and waits for the answer. Find it with `t3_pending_request` on the child's `childThreadId`: `list`, then `read` each id. An empty list means the user already answered in the child's thread, so there is nothing to relay.
- A `QUESTIONS` report. The child's turn has ended and the questions are in the report.

For each one:

1. **Ask here** with `AskUserQuestion`: every question in full, with all its options and the child's recommendation, and the ticket's name in the question. When it needs something looked at or tried, add the link to the child's thread and to each file it names. Questions that do not fit in one call go in the next one, until all are asked.
2. **Send the answers back** in the user's words: `t3_pending_request` `respond`, with `answers` keyed by the question ids that `read` gave, or `t3_thread_send` for a `QUESTIONS` report. If `respond` says the question is gone, the user answered it in the child's thread.
3. **Repeat** for the child's next question. A long interview runs through here to its end.

Only the user's reply is an answer. When the map, a ticket or an earlier answer seems to settle a question, say so in the question and still ask it.

In [Auto mode](#auto-mode), link the child's thread instead of asking here, and leave the question for the user.

## Usage limit

A plan is at its limit when a pick calls it `out`, or when a usage-hook notice or denial reaches this thread, for Claude. These steps replace the notice's own. Never ask the user whether to wait. At a 95% notice, finish the step in hand first. At 97%, finish only the edit in hand.

### This thread's plan

Run the `master` [pick](#model-picks). On a `PICK` on the other plan, [switch this thread](#switching-this-thread) and go on. On `WAIT`, go to [Nothing can run](#nothing-can-run).

### A child's plan

Only a required council uses `audit left` and waits for its Claude seat. Self-checks and single reviews follow the ordinary model pick. A `gpt` run is the exception: its council passes on `gemini` and `gpt` while Claude is out, so a child returns `Limit: claude` only when one of those seats is missing too. Everything else goes on wherever there is room.

- `Limit: claude`, with `audit left`: **park** the ticket until a pick no longer calls Claude `out`. In a `gpt` run, a child that is still on Claude, such as a design ticket's, is [moved](#moving-a-child-to-the-other-plan) instead: pick again, and park it only on `WAIT`.
- Any other limit: [pick](#model-picks) for the ticket again. On `WAIT`, park it. On a `PICK`, send the child on.

To send a child on when its pick is on its own plan, message its thread: "The usage limit has reset. Continue your ticket from its `## Handoff` section, or from your branch's diff if it has none, and return a status word." When the pick is on the other plan, [move the child](#moving-a-child-to-the-other-plan) instead. Neither counts as an attempt or toward the four handoffs.

### Parked tickets

A parked ticket stays claimed with its thread, holds no slot and does not hold up the batch merge. Note why you parked it, because that decides what happens when it can go on:

- **A usage limit:** send the child on, as above.
- **An [Escalation](#escalation) resume that got `WAIT`:** run that step now, with the open problems. It counts as the second attempt.
- **A [Handoff](#handoff) that got `WAIT`:** run that step now, which starts the fresh thread.

### Nothing can run

When no child is working and nothing can start until a plan has room, even if only parked tickets or a waiting [fix audit](#fix-audit) are left:

1. Commit the map edits on the master branch. Run the `handoff` skill, adding to the note each parked ticket with its `childThreadId`, branch, SHA, why it is parked, whether it has been escalated and its open problems.
2. Call `schedule_task` once for the earliest reset a `WAIT` or `Limit:` line named: `schedule` `{"type":"once","runAt":"<reset + 2 minutes>"}`, `bindToCurrentThread: true`, prompt "<run authorization line> The usage limit has reset. Continue this wayfinder-master run: run `session-pickup` from .handoff/wfm-<slug>.md, then Loop step 1." If the time is unknown or the call fails, tell the user to resume this thread after the reset.
3. Tell the user in one line when the run resumes, and end your turn.

## Child brief

Fill the angle-bracket fields and send the rest word for word. In [Auto mode](#auto-mode), change the first line as that section says. With a [forced plan](#model-picks), add at the end: "Add `--plan <plan>` to every `pick-model.ts` call."

```
/wayfinder-runner <ticket name>
<run authorization line, scoped to this ticket>

Before anything else, run `printf 'wfm-%s\n' '<slug>-<ticket number>-<run>'` once. If the skill does not load, read ~/.claude/skills/wayfinder-runner/SKILL.md and follow it. You are a child of a wayfinder-master thread: follow "Started by wayfinder-master" in that skill. Map: .plan/maps/<slug>/map.md. Ticket: <ticket file path>.
```

## Progress

Group routine starts, completions and handoffs into the next batch or milestone update. Relay questions, blockers needing the user, usage warnings and required approvals when they arise, subject to the selected mode. Link the relevant thread when the user needs to act there.

## CI

Children never run CI. Without remote CI, use the local project checks in Batch merge. The master runs CI twice: once per batch on the merged master branch ([Batch merge](#batch-merge) step 3), and once more at [Session end](#session-end) for the release upload. Each run costs a CI slot and, with an upload, a release build, so start no others.

To run CI on a branch: if the workflow starts on push, find the run with `gh run list --branch <branch> --limit 1`. If it is `workflow_dispatch` only, start it with `gh workflow run <workflow> --ref <branch>`. Run `gh run watch <id> --exit-status` as a background command and wait for it with `t3_background_wait`. Never start a run for `main`.

## Batch merge

1. On the master branch, merge each `DONE` child branch with `--no-ff`, in blocking order where there is one. Resolve conflicts with the `resolving-merge-conflicts` skill.
2. Add each merged ticket's Decisions line to `map.md`. On milestone maps, create tickets only for current work and record later discoveries as notes. On legacy maps follow the existing ticket rules. Append the batch to the [Run log](#run-log). Make this one `plan:` commit.
3. Run the project's verification command on the merged master branch. Run any tests, formatting, lint and type checks it leaves out. If there is no command, run these checks directly. A blocked required check keeps the batch open. Once local checks pass, push the branch and, if the project has remote CI, run [CI](#ci) on it, with no upload input set. This is the batch's only CI run, so a failure can come from any ticket in it or from the merge. Fix it on the master branch with a `delegate_task` child in `isolation: "shared"`, on the [pick](#model-picks) for the failure (`routine` for a clear fix, `hard` for high risk or deep debugging), giving it the failing logs and the batch's merged diff. If the failure can't be reproduced from the logs and needs runtime instrumentation, use the `diagnosing-bugs` skill for the fix instead. After three failed fixes, stop and report. Once CI is green, every fix made here gets a [fix audit](#fix-audit).
   After green checks and any fix audit, run [milestone completion](../wayfinder/milestones.md) on the integrated master branch. Repeat this check before declaring the frontier empty, including at startup or after a parked audit. Commit any milestone updates as `plan:` and push the master branch before dispatching them. Preserve the batch count and stop at the requested boundary. An empty ready list with unresolved tickets is blocked, never complete.

4. **Clean up the batch.** In an automatically selected run keep branches and worktrees unless cleanup was authorized. Skip the older-branch sweep. Only after step 3 is green and the master branch is pushed, reserve eligible worktrees for [related tickets](#related-tickets), then clean up the rest. Take every branch this batch's tickets used, including the earlier branches of any [Handoff](#handoff). First list the open pull requests with `gh pr list --state open --limit 1000 --json headRefName,baseRefName`. If `origin` is on GitHub and that command fails, delete no remote branch. Clean up each one that `git merge-base --is-ancestor <branch> wayfinder/<slug>-master` accepts:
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
5. If a [fix audit](#fix-audit) is still waiting, skip this step and go on with the next batch from the master branch. Otherwise ask the user once with `AskUserQuestion`, and summarize all work up for merge in the same message. Give the outcome, master SHA, review and CI results, open risks, cleanup counts and anything kept. Link the map for ticket details. The merge question's options are "Merge the batch to main", "Keep it on the master branch", "Merge to main and stop" and "Stop". Leave out both merge options while any CI fix on the master branch that is not yet on main has no `APPROVE` from its [fix audit](#fix-audit), whether that audit is waiting, stopped or never ran, as when CI stays red. List those commits as unapproved in the summary and the final report. On "Merge", merge the master branch to main and push without forcing. On "Keep", start the next batch from the master branch. On "Merge to main and stop", merge and push as for "Merge", then run [Session end](#session-end), including its upload, and write the final report. On "Stop", run [Session end](#session-end) and write the final report.

### Fix audit

Review the fix commits against the failing logs before merging to main. Use the global Reviews table with at least one independent reviewer for these post-integration changes. For high risk use `council-audit` (add `claude-optional` for a Codex master in a `gpt` run). Otherwise use `code-review` in single-reviewer mode. Have the fixer fix any blocking problem, then rerun the project checks and CI.

- `APPROVE`: go on, and put the verdict in the batch summary.
- `STOPPED`: counts as a failed fix.
- `COUNCIL LIMIT`: skip that skill's own resume. The audit waits until a [pick](#model-picks) no longer calls Claude `out`, then run it before anything else in the Loop. When it passes with no batch in progress, ask the [Batch merge](#batch-merge) step 5 question it held back; otherwise the next batch's question covers it. Name the waiting commits in every handoff note and, if the run ends first, in the final report.

## Session end

Skip release uploads in automatically selected runs. In explicit runs, when the frontier is empty or the user ends the run and the master branch holds work, check the project's notes for an upload input the master sets at session end. If there is one, run [CI](#ci) on the master branch once with it set, and put the result in the final report. Skip this when the last batch's CI was red or the user chose "Stop" over a red run.

## Escalation

A stopped ticket keeps its thread. The thread's worktree, branch and history hold everything the child learned. A fresh child has to pay to learn it again. Restarted children have cost a third of a run's spend.

1. **First `STOPPED`: resume.** If all five rounds are spent, go directly to step 2. Otherwise move the thread up one step with `t3_thread_configure` (`threadId` set to the child's `childThreadId`), to the `hard` [pick](#model-picks), or `design` for a design ticket. If the model is unchanged, raise effort to xhigh only when supported and the user has not fixed the effort. If it is on the other plan, [move the child](#moving-a-child-to-the-other-plan). On `WAIT`, [park](#parked-tickets) the ticket. Use `claude-fable-5-2` only when the user asks for it. Then send it the open problems with `t3_thread_send`. Send the round count too. The second attempt has only the remaining review rounds.
2. **Second `STOPPED`: give it up.** Tell the child to commit its work as a draft. On the master branch, unclaim the ticket and add `Last child thread: <childThreadId> | branch <branch>` as the ticket file's last line, in one commit. List the ticket in the batch summary.
3. **Picking it up later.** A later batch takes a ticket with that line only when the user asks. Claim it, then send that thread this message with `t3_thread_send`: "Merge `wayfinder/<slug>-master` into your branch, then continue with these open problems: <problems>." That resume is one attempt with five rounds. If it stops, give the ticket up again as in step 2. If the old thread cannot be found, start a new child from the saved branch.

If the user asks you to keep retrying a stopped ticket, each request buys one resume of its thread, as in step 3.

## Moving a child to the other plan

The child goes on in its own thread. Its worktree can hold uncommitted work, so start no replacement.

1. Set its thread with `t3_thread_configure` to the pick's target.
2. Send it this with `t3_thread_send`: "You now run in <Claude Code, so codex.md no longer applies | Codex, so read ~/.claude/skills/wayfinder-runner/codex.md first>. Repeat your original tag command: <printf command>. Then read your ticket and your branch's diff, uncommitted work included, and <fix these open problems: <problems> | continue your ticket>. Keep following ~/.claude/skills/wayfinder-runner/SKILL.md and return a status word." The move starts a new transcript, and without that tag the context check and the slot count cannot see the child.

## Handoff

A `HANDOFF` without a `Limit:` line means the child passed 300k tokens of context, committed its work, and wrote a `## Handoff` section into the ticket on its branch. A fresh thread that starts from that section costs less per turn than the old one. Handle it without asking the user:

1. Call `delegate_task` with a new [pick](#model-picks) for the ticket, the old child's role and `isolation: "worktree"`, a title of `<ticket name> (handoff <n>)`, and the [Child brief](#child-brief) with this line added at its end: "Pick up the `## Handoff` section in the ticket on branch `<branch>` at `<sha>`. Create a new branch from it, because the old worktree still holds that branch." On `WAIT`, [park](#parked-tickets) the ticket.
2. Replace the ticket's `taskId` and `childThreadId` with the new ones. From now on, Escalation acts on the new thread.
3. A handoff does not count as an attempt. The audit round count carries over in the `## Handoff` section. A ticket's fourth handoff means it is too big for one ticket. Give it up as in Escalation step 2 and mark it "needs a split" in the batch summary.

## Run log

`.plan/maps/<slug>/assets/run-log.md` keeps data for later audits and is not shown to the user. At each batch merge, run the [Token report](#token-report) script and append one line per ticket of the batch:

```
| <ticket> [<original thread tag>] | <type> | <model> | <effort> | <why that model> | <review rounds> | <stuck or handoffs> | <tokens> | <cost> |
```

Keep the latest `Window` line per run with the batch number and any missing threads. It covers work through this sample, including unfinished children. Never add cumulative windows together. Write `-` for missing values. A replacement master reads this run's rows to recover which merged tickets shared a tag. Combine them with the unmerged assignments from the handoff. For older untagged rows, use the ticket's own tag only when the run is known.

## Token report

Show it only when the user asks. Run:

```
python3 -I ~/.claude/skills/wayfinder-master/token-report.py --since <start time> --baseline <this thread's model> \
  master=wfm-<slug>-master-<run> '<ticket names>=<original thread tag>' ...
```

List the master first, then each original child tag once, including replacements with new tags. Report missing usage and untagged T3 delegates. The script includes native helpers. Routing and fresh-context savings are hypothetical. Prices in `prices.json` estimate cost.

For a requested comparison, follow [Measuring runs](measurement.md). For a full token report include the table and model choices.

## Final report

Write it in the `simply` style:

1. One headline sentence.
2. **Needs your attention**: required councils that passed without a Claude review, stuck, waiting or parked tickets, work on the master branch that is not on main, skipped approvals, and in [Super-auto mode](#super-auto-mode) every step it skipped, with why and the command to run it.
3. Link the map for decisions and ticket evidence. Link threads that need action. Include a ticket breakdown with commits, threads, model choices and ticket links only when requested or required.
4. Summarize checks, merges and any session-end upload. Call out failures and missing checks.
5. What is ready next.

Only for a specific need under the rulebook, offer one `AskUserQuestion` with multiSelect on: "Survey the codebase with improve-codebase-architecture" (only when the frontier is empty), "Create a verification skill" (only when the repo has a runnable app and no `verify-*` skill), and "Skip". Run what the user picks.
