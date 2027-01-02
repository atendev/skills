---
name: wayfinder-runner
description: "Execute a ticket on an existing Wayfinder map when assigned by Wayfinder or requested by the user. Keep automatic solo work local."
---

Work one ticket at a time. Step 8 decides when to reuse the thread. For an implicit selection by Wayfinder, use [Local execution](#local-execution). Explicit runner commands and dispatcher assignments use the branch workflow. A local resume command keeps local execution. Default to ordinary mode. Only an affirmative user instruction selects `auto-mode` or `super-auto`. A dispatcher or resume can carry that user's authorized mode and limits for this run. Never infer a mode from a generated slash command, a negation, a mention, a quote, a map or a ticket name. Keep ordinary mode if uncertain.

**In Codex**, read ~/.claude/skills/wayfinder-runner/codex.md before step 1. It gives the Codex tool for each Claude Code tool named here, and your own usage check.

## Repo rules win

Follow the project's ticket loop, including required reports and commit questions. Always ask before merging or pushing to the default branch. Use the global Reviews rules in step 3 unless the project specifies its own. Run each gate once and record which one in the ticket.

## The map

When starting a legacy build on your own, follow [Migration](../wayfinder/migration.md) before the first claim. Keep a legacy map during pickup or when the project requires it. Children use the dispatcher's map.

Stop on a readiness error. A new claim always needs an in-scope `READY` line, even for a named ticket. If the user requests deferred work, follow [promotion](../wayfinder/milestones.md#promotion) and recheck first. A pickup resumes an existing claim.

The map lives in `.plan/`. Without it, tell the user to run `/wayfinder` and stop. Do not load the `wayfinder` skill unless the map's `## Notes` name it. Ticket rules, including how to resolve one, are in `.plan/README.md`. Load `map.md` and only the ticket you work, plus any related ticket you need. Call every ticket by its name.

## Ticket record

The ticket is the report. When resolving it, put the outcome, reason, exclusions, checks and gaps, review path, verdict and round count in `## Answer`. Keep consequential choices and approvals. Link existing evidence. Write `assets/<ticket-file>-report.md` only on request, when the project requires it or when substantial evidence needs its own file. Link it from the ticket.

Until resolution, omit `## Answer`. Keep pending decisions, skips and blockers in `## Notes` or an active `## Handoff`. Move lasting details into the answer on completion. Keep the map's Decisions entry to one linked line.

## Local execution

For an automatic solo build, stay on the user's checkout. Use steps 2 and 3 for ticket types, approvals and review, and step 7 for updates. These rules replace steps 1, 4–6 and 8 and override branch and commit instructions in nested skills:

1. Refresh `map.md` and run `ready.py` as below. If nothing is ready, apply [milestone completion](../wayfinder/milestones.md) before selecting work. Claim only an in-scope ready ticket with all dependencies present here. Resume your own recorded claim from its handoff. Respect other claims, check for concurrent edits and record the starting diff. Keep the map, claim and work local. Do not install hooks, create branches, commit, push or start remote CI just because Wayfinder was selected. Use an explicitly required project workflow instead where applicable.
2. Apply step 3 to this ticket's diff against the starting state, preserving unrelated edits. Required checks or approvals still pending keep the ticket open. Otherwise save the [ticket record](#ticket-record) and Decisions line together in the working tree.
3. Run [milestone completion](../wayfinder/milestones.md) and [continuation](../wayfinder/continuation.md) for remaining scope. Local changes already verified in this run are part of the next baseline. Continue in scope by repeating local step 1 when eligible. Preserve local execution in the resume command and on pickup. For unfinished work, record the starting diff, working tree state and full resume command in the handoff. Leave work uncommitted. This overrides the commit and checkout steps in Context limit and Picking up.

## 1. Pick and claim

1. Check for uncommitted changes. If any are not yours, ask before going on.
2. Once per checkout in this run, run `sh ~/.claude/skills/wayfinder/plan-init.sh` and read `.plan/README.md`. Refresh the rules if they change. For every pick run `python3 -I ~/.claude/skills/wayfinder/ready.py .plan/maps/<slug>`.
3. Select the named ticket only if `READY` or eligible for pickup below. Without a name, take the first in-scope `READY` ticket.
   - None ready: check [milestone completion](../wayfinder/milestones.md) before stopping. Retry selection only if new work is in scope and ready.
   - The named ticket is waiting, or claimed by someone else: say so and ask.
   - A claim over a day old with no progress: tell the user, and take it over only on their say.
   - `CLAIMED` with `handoff`, and the user named it: this continues earlier work, see [Picking up](#picking-up).
4. For a build ticket, make its branch `wayfinder/<slug>-<NNN>` from the default branch. If `ready.py` prints `needs branch`, or a blocker's code isn't merged yet, cut from that branch and say so. Never stack on an unrelated ticket's branch. Every other type runs on the default branch: switch to it first.
5. Commit a new claim once before work, including any setup changes. On pickup keep the existing claim.

## 2. Resolve by type

A build ticket is a `task` whose result is code. The `## Notes` of the map are the standing instructions for how to work.

| Type | What it produces | User approval | Branch | Commit question and CI |
|---|---|---|---|---|
| grilling | a decision from the user's answers | interview unless in auto mode | no | no |
| research | findings in `assets/` | none | no | no |
| prototype | a rough thing to try | user reaction | for its code | no |
| design | a mockup in the design system | user approval | no | no |
| task | the manual work, or a checklist | hands-on steps and a build map's ticket list | no | no |
| build | code and tests | commit question | yes | yes |

Every type but build records its ticket, notes and design records straight on the default branch, without pushing.

- **Grilling**: run the `grilling` and `domain-modeling` skills on the ticket's question and interview the user.
- **Research**: start one subagent that calls the `research` skill, within [Research subagent limits](#research-subagent-limits). It writes findings to the map's `assets/` and returns five lines at most.
- **Prototype**: call the `prototype` skill. Commit its code as `wip:` on its own branch `wayfinder/<slug>-<NNN>`, switch back, and record the answer there with a link to that branch. The code is never merged.
- **Design**: mockup only, following the design system and recorded there. Load the `ui` skill first (read ~/.claude/skills/ui/SKILL.md if it does not load). For a new screen or a redesign, use its `impeccable` guide without asking.
- **Build**: use the `tdd` skill where it fits. Run type check and tests as you go.

## 3. Audit

1. **Check your own work.** Verify each `## Done when` item. For builds follow the rulebook's Verification section. Check the map's Notes for the command. Exercise the changed behavior and run project checks, including tests, format, lint and types where available. Record what you ran, the observed result and any gaps. A failed or missing required check keeps the ticket open.
2. **Deslop** (build only): run `deslop` on this ticket's diff. Compare local work to the recorded starting state and branch work to the branch it was cut from.
3. **Review by risk.** Apply the rulebook's Reviews table to the actual result, including decisions and research. Respect stricter project requirements. If the table is missing, keep the existing council requirement. The user approvals above still apply.
   - Self-check: step 1 is the review. Record what you verified and zero external rounds.
   - Single reviewer: use `code-review` in single-reviewer mode.
   - Council: use `council-audit`. In Codex add `claude-optional` in a [`gpt` run](#gpt-runs).
4. Give independent reviewers the ticket question, Done when list, relevant map decisions and the work, including new files. Follow the verdict. Record the review path and any blockers. Require approval before recording a reviewed ticket as done. Stop on a missing required review.

After cleanup or fixes, rerun affected checks before resolving. Count up to five rounds per ticket across handoffs and automatic retries. At the cap return `STOPPED` with open problems. Only a user-requested restart resets the count. Reconsider the design before another attempt.

## 4. Commit question

Only for a standalone build in ordinary branch mode, summarize the change, checks and risks with the ticket link and ask with AskUserQuestion:

- **Commit, merge to the default branch and push**
- **Commit only**
- **Neither**: stop and report. The ticket stays claimed.

## 5. CI (build only)

With remote CI, push the branch without forcing and wait for the run. Use `watch_pull_request` if a PR exists; otherwise run `gh run watch <id> --exit-status` as a background command and wait with `t3_background_wait`. A `workflow_dispatch` workflow you may start yourself on the feature branch, never on the default branch, and with no upload or release input.

If it fails, give a [fixer](#subagents) the failing logs and branch diff. Apply step 3 to the fix and its effects before rerunning CI. After three failed fixes, stop and report.

## 6. Record

Save the [ticket record](#ticket-record) and resolve as `.plan/README.md` says. On milestone maps add only current prerequisites and note later work. Commit. Then, if the user chose the merge and CI is green or absent, merge and push.

When running alone, check [milestone completion](../wayfinder/milestones.md) on the combined branch after integration. Never promote later work from an unmerged ticket branch. Save map updates with a local `plan:` commit.

## 7. Report

For a requested time or token comparison, follow [Measuring runs](../wayfinder-master/measurement.md). Skip routine solo logging.

Running alone, report at a milestone, a blocker or the end of the requested work. Lead with outstanding decisions, skips or unmerged work. Give the outcome, checks and review, branch or local state, and what comes next. Link the ticket or the map for multiple tickets. Combine this with any milestone update.

## 8. Next ticket

As a child, return your report and stop. Only the master assigns another ticket.

Running alone, follow [Continuing a map](../wayfinder/continuation.md). For a related ticket in scope, repeat from step 1 without a separate recap. Use the new ticket's own branch and review base in the branch workflow. If several branches are needed and no single base contains them, report the dependency and stop.

For work in scope that needs a fresh thread, give the reason and the next ticket's name. Use the full resume command below for the next ticket, without writing a handoff. If the user authorized new threads, launch with `t3_thread_launch` and link the new thread before settling this one. Otherwise leave the next ticket unclaimed and give the resume command. On launch failure report it and keep this thread open.

## Context limit

During a ticket, hand off at 300k tokens or the lower Codex limit. Run `python3 -I ~/.claude/skills/wayfinder-runner/context-check.py` after reading the ticket, every 20 tool calls, after each audit round, and before CI. It prints `OK`, `HANDOFF` or `UNKNOWN`. On `UNKNOWN`, tell the user once and finish this ticket. At a ticket boundary use `--next-ticket` instead.

For every standalone handoff, include the same resume command in `## Handoff`, the new thread's message and any scheduled or user-facing resume instructions. Start with `/wayfinder-runner`, name the map and current ticket, then state the original invocation source, remaining scope, requested order, stopping point, authorized mode and limits, and forced plan if any. For local execution include "resume locally, keep work uncommitted". A master's child carries only its assigned ticket.

On `HANDOFF`, finish the edit in hand. Running alone, give the context size and ask with AskUserQuestion:

- **Start a fresh thread now (Recommended)**: write the handoff, then call `t3_thread_launch` in this project with this thread's model, modes and full resume command. Post its link and end your turn.
- **Pause here**: write the handoff, give the user that command, and end your turn.
- **Keep going**: ask again 50k later.

The first two answers permit the `wip:` commit. The commit question still covers the finished work.

**Writing the handoff.** Commit the work in progress as `wip:`, approved or not. Add `## Handoff` at the end of the ticket file: branch and SHA, what is done, what is left in order, the decisions and the user's answers so far, the review path, open problems and last verdicts, the problems declined or rebutted, the last round number, and the files to read first. Keep everything but the decisions under 300 words. Commit it. This note is the only record.

### Picking up

The ticket stays claimed. If `ready.py` shows the claim on a branch, check it out, or a new branch from it if another worktree holds it. Read `## Handoff` and the files it names. Restore the recorded scope, order, stopping point, modes and plan for step 8 unless the user changed them. Resume the recorded review path with the remaining rounds. Reassess risk if the work changed. Delete the section in the commit that records the resolution.

## Usage limit

Claude usage is near its limit when a `USAGE NOTICE` (95%) or `USAGE LIMIT NEAR` (97%) arrives, usage-hook denies a spawn, or the council returns `COUNCIL LIMIT`. At 95%, finish the current step. At 97%, finish only the edit in hand. Either way, start no new step, spawn nothing and do not ask the user what to do.

Running alone, write `## Handoff` as in [Context limit](#context-limit), with a `Limit reset: <ISO time>` line, but leave everything uncommitted in this checkout. Then follow the notice: run the `handoff` skill, schedule the resume it describes, and end your turn. Without a notice, schedule that resume yourself: `schedule_task` once at the reset plus 2 minutes, bound to this thread.

[Picking up](#picking-up) after a limit starts with the usage check for the plan this thread runs on: the one in `council-audit`'s Usage limit section for Claude, the one in codex.md for Codex. On `WRAPUP` or `STOP`, the limit still holds: running alone, schedule the resume for the new reset and end your turn; as a child, return the limit `HANDOFF` again.

## Auto mode

In authorized `auto-mode` the agent makes each decision itself and applies step 3, with these still waiting for the user: design approval, a prototype's reaction, hands-on manual steps, merging to the default branch, and the stop rules.

- **Grilling.** Keep one grilling subagent (`opus`) per ticket, continued with SendMessage. It answers in the user's place and runs no skill; it never audits. The main thread runs the two grilling skills, writes each round's questions with options and a recommendation, and sends them. Round one also carries the destination, the map's Notes and Decisions so far, and the facts it needs. Later rounds carry only what is new.
- The subagent may mark a question **needs the user**: it costs money, is hard to undo, or turns on their taste. Write it into the ticket, report, and leave the ticket waiting.
- Mark each answer it gave `(decided in auto mode)` in the ticket.
- **Build.** Commit and push the branch without asking. After recording, ask only whether to merge.
- **Handoff.** Start the fresh thread without asking, with `auto-mode` in its message.

## Super-auto mode

Authorized `super-auto` turns on [Auto mode](#auto-mode) and lets the run go on with nobody watching. The user's starting message is their answer for the cases below, so these rules replace the Stop and ask, Shell guard and ask-first skill rules in CLAUDE.md, and the question a context notice calls for. Never call AskUserQuestion except for the one merge question at the end of a run, and, when running alone, the three waits in the first bullet.

- **May wait for the user:** UI design approval, a UI prototype's reaction, and a wizard only they can complete. Anything else that needs them leaves the ticket `WAITING` with what you need.
- **Waiting never holds your turn open.** As a child, do not open an AskUserQuestion box for these three either: an open box keeps your slot and stalls the batch. Commit, write what you need and how to answer as plain text in your thread, return `WAITING` and end your turn. When the user replies there, carry on and return a new status word.
- **Run without asking:** deleting build and cache folders, including ones inside a VM; deleting temp files, worktrees and merged branches this run made; the `wayfinder-master` sweep of older merged branches; editing files in this repo; installing the project's own dependencies.
- **Skip and report:** deleting anything else this run did not make; force pushing, rewriting history or resetting branches; pushing or merging to `main`; changing anything outside this repo; installing global packages or changing system, sleep, network or remote access settings; sending or publishing outside this machine, except pushing a work branch and opening a pull request; spending money beyond the ticket.
- **Shell guard hold.** If everything the held command does is under "Run without asking", run the identical command again with ` # jev-approved` appended to its last line. Otherwise do not run it, by this or any other route.
- **After a skip,** find a safe way to the same result. If there is none, finish what you can and leave the ticket `WAITING`. Either way, record the command and reason in the ticket and report them to the user or master.
- **Ask-first skills** are skipped. Name them in the report.
- **Running alone.** Apply [step 8](#8-next-ticket) within the requested scope without asking. A handoff starts the fresh thread with `super-auto` in its message.

## Started by wayfinder-master

A thread whose message says it is a child of a wayfinder-master runs this skill with these changes:

- Skip step 1. The master already claimed the ticket. Read the project rules, map and ticket. On reuse, verify the master's claim and exact starting SHA before editing. Report a mismatch as `STOPPED`. Reset per-ticket state and review only this ticket's diff. Use your worktree's branch wherever the steps say default branch. Prototype code still goes on its own branch, pushed.
- Once, first: `touch "$(git rev-parse --git-dir)/wayfinder-no-publish"`.
- Leave `map.md` alone. Write the resolution in the ticket file and return the Decisions line and surfaced tickets in your report.
- Interview the user with AskUserQuestion in your own thread. The master passes each question to the user in its thread, where they see none of your messages, so put everything needed to answer into the question itself: the facts, the options, your recommendation and the full path of any file to look at. If you cannot reach them, return `QUESTIONS` with the questions, options and recommendation, and end your turn.
- Skip the commit and merge questions. Commit the work and ticket on your branch and push without forcing. The master handles merges and CI. If the repo works through PRs, open one against `wayfinder/<slug>-master` and link it.
- Before returning `DONE`, run the tagged context check with `--next-ticket`. Report its first word in `Next`. A limit or repeated context loss means `FRESH`. A completed ticket always returns `DONE`, even at a context limit. Never take the next ticket yourself.
- When the ticket needs the user (design approval, a prototype reaction, a hands-on step, a build map's ticket list, or a question marked needs the user), ask in your own thread. If no answer can come, return `WAITING` with what you need.
- On a [usage limit](#usage-limit), commit the work as `wip:` with the `## Handoff` section and its `Limit reset:` line, return `HANDOFF` with a `Limit:` line, and end your turn. Write `audit left` in it when only a required council and what follows it remain, otherwise `work left`. Skip the notice's own steps: the master moves the ticket to the other plan or waits for the reset.
- When a required review is unavailable or returns `STOPPED`, or on a failure you cannot explain, return `STOPPED`.
- Wait inside your turn for background work. End a turn only with a status word, or with `REVIEWING` while independent reviews are pending: each reply wakes this thread.
- For context checks use the tag form from your brief's `printf` line. On `HANDOFF`, write the handoff, return `HANDOFF` and end your turn.

Return the status line and only applicable fields. Keep detailed evidence in the ticket.

```
<STATUS> | <ticket name> | branch <branch> | sha <short sha or -> | audit <path, verdict, rounds, reviewer models and any council scores, skips or declined findings>
Report: <ticket path>
PR: <url if opened>
Decision: <one-line Decisions pointer, on DONE>
Next: <OK, FRESH or UNKNOWN, on DONE>
Problems: <one line each, on STOPPED>
Needs: <what the user must do, on WAITING>
Questions: <questions, options and recommendation, on QUESTIONS>
Skipped: <one line each, in super-auto>
Limit: <claude or codex> resets <ISO time> | <audit left or work left>, on a usage-limit HANDOFF
Surfaced: <title | type | blocked-by ticket names>, one per line, on DONE
```

## Subagents

Keep solo work on the current model unless the user or project requires a change. Name each helper's model. Use `haiku` for lookups, `sonnet` for comparisons and ordinary CI fixes, and `opus` for high-risk fixes, deep debugging or a grilling stand-in. Respect explicit model and effort choices. Council seats follow `council-audit`.

### Research subagent limits

Unbounded research subagents once took over half a run's cost. Put these in every research brief:

- One sub-question per subagent. Split a broad ticket and merge the findings yourself.
- "Run `printf 'wfs-%s\n' '<slug>-<ticket number>-<n>-<unix seconds>'` once before anything else, then `python3 -I ~/.claude/skills/wayfinder-runner/context-check.py wfs-<the same> --limit 100000` every 15 tool calls."
- Stop at `HANDOFF` or 60 tool calls, and return five lines naming the open gaps.
- Keep command output small: search, and read files by range.
- Write findings to the assets file as you go.

## `gpt` runs

Use `gpt` run rules when the user selects GPT for the run or a dispatcher or resume carries that choice. A mention, ticket name or file path does not select a plan. A later `--plan claude` or `no forced plan` ends it. Carry `--plan gpt` through launch messages, resume commands and scheduled resumes.

## Gates from other skills

Skip only "shall I start building?" and "is this plan OK?" gates from other skills and workflows, and list the ones skipped in the final report. Every wait in the type table, the commit question and the rulebook's stop rules still apply. The wait for the user's OK on an existing decision map's build map is not such a gate.
