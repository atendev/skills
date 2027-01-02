---
name: wayfinder-runner
description: "Run the next Wayfinder ticket end to end: resolve it, audit it with a council, commit, watch remote CI, and fix failures."
disable-model-invocation: true
---

Take one ticket from the Wayfinder map and see it through. One ticket per run.

**In Codex**, read ~/.claude/skills/wayfinder-runner/codex.md before step 1. It gives the Codex tool for each Claude Code tool named here, and your own usage check.

## Repo rules win

If the repo's `workflow.md`, `AGENTS.md` or `CLAUDE.md` defines the ticket loop, follow it for gates and ticket flow, including the commit questions and how many reports are written. One gate stays whatever they say: ask the user before anything is merged or pushed to the default branch. Where they are silent, this skill applies, including the council audit. Run one version of each gate, and say which one in the final report.

## The map

The map lives in `.plan/`. Without it, tell the user to run `/wayfinder` and stop. Do not load the `wayfinder` skill unless the map's `## Notes` name it. Ticket rules, including how to resolve one, are in `.plan/README.md`. Load `map.md` and only the ticket you work, plus any related ticket you need. Call every ticket by its name.

## 1. Pick and claim

1. Check for uncommitted changes. If any are not yours, ask before going on.
2. Run `sh ~/.claude/skills/wayfinder/plan-init.sh`, read `.plan/README.md` once, then run `python3 -I ~/.claude/skills/wayfinder/ready.py .plan/maps/<slug>`.
3. Take the ticket the user named, or the first `READY` one, whatever its type.
   - None ready: say why (map done, all waiting, or all claimed) and stop.
   - The named ticket is waiting, or claimed by someone else: say so and ask.
   - A claim over a day old with no progress: tell the user, and take it over only on their say.
   - `CLAIMED` with `handoff`, and the user named it: this continues earlier work, see [Picking up](#picking-up).
4. For a build ticket, make its branch `wayfinder/<slug>-<NNN>` from the default branch. If `ready.py` prints `needs branch`, or a blocker's code isn't merged yet, cut from that branch and say so. Never stack on an unrelated ticket's branch. Every other type runs on the default branch: switch to it first.
5. Claim the ticket and commit the claim, with anything `plan-init.sh` changed.
6. Rename this chat to the ticket's name with the T3 thread tool (load it with ToolSearch). If that fails, say so in the final report.

## 2. Resolve by type

A build ticket is a `task` whose result is code. The `## Notes` of the map are the standing instructions for how to work.

| Type | What it produces | Signs off | Branch | Commit question and CI |
|---|---|---|---|---|
| grilling | a decision from the user's answers | council | no | no |
| research | findings in `assets/` | council | no | no |
| prototype | a rough thing to try | the user, then council | for its code | no |
| design | a mockup in the design system | council, then the user | no | no |
| task | the manual work, or a checklist | council; the user for hands-on steps and a build map's ticket list | no | no |
| build | code and tests | council, then the commit question | yes | yes |

Every type but build records its ticket, notes and design records straight on the default branch, without pushing.

- **Grilling**: run the `grilling` and `domain-modeling` skills on the ticket's question and interview the user.
- **Research**: start one subagent that calls the `research` skill, within [Research subagent limits](#research-subagent-limits). It writes findings to the map's `assets/` and returns five lines at most.
- **Prototype**: call the `prototype` skill. Commit its code as `wip:` on its own branch `wayfinder/<slug>-<NNN>`, switch back, and record the answer there with a link to that branch. The code is never merged.
- **Design**: mockup only, following the design system and recorded there. Load the `ui` skill first (read ~/.claude/skills/ui/SKILL.md if it does not load). For a new screen or a redesign, use its `impeccable` guide without asking.
- **Build**: use the `tdd` skill where it fits. Run type check and tests as you go.

## 3. Audit

1. **Check your own work.** For a build: tests, type check and linter. For every type: walk the `## Done when` list. Say what you couldn't check.
2. **Deslop** (build only): run the `deslop` skill on the diff, with the branch this one was cut from as its base.
3. **Council**: run the `council-audit` skill (read ~/.claude/skills/council-audit/SKILL.md if it does not load). In Codex, add `claude-optional` in a [`gpt` run](#gpt-runs). Give it the question together with the `## Done when` list, the map's Notes and Decisions so far, and the work: the diff, or for a ticket without code the answer, findings or mockup.
4. Follow its verdict. Only bugs and missed requirements start another round; fix nitpicks once.

Each attempt has five rounds, counted across handoffs, and nothing said later extends it. At the cap, stop and report the open problems. A new attempt, through the master's Escalation or the user's reply to that report, gets five more.

## 4. Decision report and commit question

For every ticket, write every decision made while grilling, auditing and building to `.plan/maps/<slug>/assets/<ticket-file>-report.md`: question, options, choice, who made it, audit verdict, minor problems declined. Only a build ticket gets the commit question. Show a short summary in the `simply` style with a link to the report, using `send_to_user` where available, then ask with AskUserQuestion:

- **Commit, merge to the default branch and push**
- **Commit only**
- **Neither**: stop and report. The ticket stays claimed.

When the diff is over about 300 changed lines, add a second question in the same call offering one `thermo-nuclear-code-quality-review`. When it touches logins, data deletion or concurrency, offer `blast-radius` the same way. Run what the user picks, once, then ask the commit question again.

## 5. CI (build only)

With remote CI, push the branch without forcing and wait for the run. Use `watch_pull_request` if a PR exists; otherwise run `gh run watch <id> --exit-status` as a background command and wait with `t3_background_wait`. A `workflow_dispatch` workflow you may start yourself on the feature branch, never on the default branch, and with no upload or release input.

If it fails, start a `sonnet` subagent with the failing logs and the branch diff. A fix under about 50 lines with nothing risky goes straight back to CI; a larger or risky one passes step 3 first, changed hunks only. After three failed fixes, stop and report.

## 6. Record

Resolve the ticket as `.plan/README.md` says, add the tickets your work surfaced, and commit. Then, if the user chose the merge and CI is green or absent, merge and push.

## 7. Report

Lead with what needs the user: stuck or waiting, not on the default branch, skipped gates. Then the ticket name, result, branch, commits, audit verdict, CI result, the report's link, and what is ready next.

## 8. Next ticket

Running alone, in auto mode too, once the ticket is recorded and `ready.py` shows another `READY` ticket: send the step 7 report with `send_to_user`, then ask with AskUserQuestion, naming that ticket:

- **Start the next ticket and settle this thread**: call `t3_thread_launch` in this project with this thread's model and modes and the message `/wayfinder-runner <next ticket name>`, plus `auto-mode` if this run had it. Post its link, then settle this thread with `t3_thread_organize` and end your turn. If the launch fails, say so and leave this thread unsettled.
- **Stop here**: end your turn and do nothing else.

A child of a wayfinder-master skips this step: the master picks the next ticket.

## Context limit

Hand off at 300k tokens of context, because every turn re-reads all of it. Run `python3 -I ~/.claude/skills/wayfinder-runner/context-check.py` after reading the ticket, every 20 tool calls, after each audit round, and before CI. It prints `OK`, `HANDOFF` or `UNKNOWN`. On `UNKNOWN`, tell the user once and carry on.

On `HANDOFF`, finish the edit in hand. Running alone, give the context size and ask with AskUserQuestion:

- **Start a fresh thread now (Recommended)**: write the handoff, then call `t3_thread_launch` in this project with this thread's model and modes and the message `/wayfinder-runner <ticket name>`. Post its link and end your turn.
- **Pause here**: write the handoff, give the user that command, and end your turn.
- **Keep going**: ask again 50k later.

The first two answers permit the `wip:` commit. The commit question still covers the finished work.

**Writing the handoff.** Commit the work in progress as `wip:`, approved or not. Add `## Handoff` at the end of the ticket file: branch and SHA, what is done, what is left in order, the decisions and the user's answers so far, the council's open problems with each seat's last verdict, the problems declined or rebutted, the last round number, and the files to read first. Keep everything but the decisions under 300 words. Commit it. This note is the only record.

### Picking up

The ticket stays claimed. If `ready.py` shows the claim on a branch, check it out, or a new branch from it if another worktree holds it. Read `## Handoff` and the files it names, and continue. Start a new council for the remaining rounds. Delete the section in the commit that records the resolution.

## Usage limit

Claude usage is near its limit when a `USAGE NOTICE` (95%) or `USAGE LIMIT NEAR` (97%) arrives, usage-hook denies a spawn, or the council returns `COUNCIL LIMIT`. At 95%, finish the current step. At 97%, finish only the edit in hand. Either way, start no new step, spawn nothing and do not ask the user what to do.

Running alone, write `## Handoff` as in [Context limit](#context-limit), with a `Limit reset: <ISO time>` line, but leave everything uncommitted in this checkout. Then follow the notice: run the `handoff` skill, schedule the resume it describes, and end your turn. Without a notice, schedule that resume yourself: `schedule_task` once at the reset plus 2 minutes, bound to this thread.

[Picking up](#picking-up) after a limit starts with the usage check for the plan this thread runs on: the one in `council-audit`'s Usage limit section for Claude, the one in codex.md for Codex. On `WRAPUP` or `STOP`, the limit still holds: running alone, schedule the resume for the new reset and end your turn; as a child, return the limit `HANDOFF` again.

## Auto mode

Auto mode is on when the message that starts this skill includes `auto-mode`. The agent then makes each decision itself and has it audited, with these still waiting for the user: design approval, a prototype's reaction, hands-on manual steps, merging to the default branch, and the stop rules.

- **Grilling.** Keep one grilling subagent (`opus`) per ticket, continued with SendMessage. It answers in the user's place and runs no skill; it never audits. The main thread runs the two grilling skills, writes each round's questions with options and a recommendation, and sends them. Round one also carries the destination, the map's Notes and Decisions so far, and the facts it needs. Later rounds carry only what is new.
- The subagent may mark a question **needs the user**: it costs money, is hard to undo, or turns on their taste. Write it into the ticket, report, and leave the ticket waiting.
- Mark each answer it gave `(decided in auto mode)` in the ticket.
- **Build.** Commit and push the branch without asking. After recording, ask only whether to merge.
- **Handoff.** Start the fresh thread without asking, with `auto-mode` in its message.

## Super-auto mode

Super-auto mode is on when the message that starts this skill includes `super-auto`. It turns on [Auto mode](#auto-mode) and lets the run go on with nobody watching. The user's starting message is their answer for the cases below, so these rules replace the Stop and ask, Shell guard and ask-first skill rules in CLAUDE.md, and the question a context notice calls for. Never call AskUserQuestion except for the one merge question at the end of a run, and, when running alone, the three waits in the first bullet.

- **May wait for the user:** UI design approval, a UI prototype's reaction, and a wizard only they can complete. Anything else that needs them leaves the ticket `WAITING` with what you need.
- **Waiting never holds your turn open.** As a child, do not open an AskUserQuestion box for these three either: an open box keeps your slot and stalls the batch. Commit, write what you need and how to answer as plain text in your thread, return `WAITING` and end your turn. When the user replies there, carry on and return a new status word.
- **Run without asking:** deleting build and cache folders, including ones inside a VM; deleting temp files, worktrees and merged branches this run made; the `wayfinder-master` sweep of older merged branches; editing files in this repo; installing the project's own dependencies.
- **Skip and report:** deleting anything else this run did not make; force pushing, rewriting history or resetting branches; pushing or merging to `main`; changing anything outside this repo; installing global packages or changing system, sleep, network or remote access settings; sending or publishing outside this machine, except pushing a work branch and opening a pull request; spending money beyond the ticket.
- **Shell guard hold.** If everything the held command does is under "Run without asking", run the identical command again with ` # jev-approved` appended to its last line. Otherwise do not run it, by this or any other route.
- **After a skip,** find a safe way to the same result. If there is none, finish what you can and leave the ticket `WAITING`. Either way, write the command and why you skipped it in the decision report.
- **Ask-first skills** are skipped. Name them in the report.
- **Running alone.** Do not offer the next ticket in [step 8](#8-next-ticket). A handoff starts the fresh thread without asking, with `super-auto` in its message.

## Started by wayfinder-master

A thread whose message says it is a child of a wayfinder-master runs this skill with these changes:

- The ticket is already claimed. Stay on your worktree's branch and commit there, notes included; "default branch" in the steps above means this branch. Prototype code still goes on its own branch, pushed.
- Once, first: `touch "$(git rev-parse --git-dir)/wayfinder-no-publish"`.
- Leave `map.md` alone. Write the resolution in the ticket file and return the Decisions line and surfaced tickets in your report.
- Interview the user with AskUserQuestion in your own thread. The master passes each question to the user in its thread, where they see none of your messages, so put everything needed to answer into the question itself: the facts, the options, your recommendation and the full path of any file to look at. If you cannot reach them, return `QUESTIONS` with the questions, options and recommendation, and end your turn.
- No commit or merge question, in auto mode too: commit every time. Your branch never merges.
- No CI. Push without forcing. If the repo works through PRs, open one against `wayfinder/<slug>-master` and link it.
- Record the resolution, commit, push, and return `DONE`.
- When the ticket needs the user (design approval, a prototype reaction, a hands-on step, a build map's ticket list, or a question marked needs the user), ask in your own thread. If no answer can come, return `WAITING` with what you need.
- On a [usage limit](#usage-limit), commit the work as `wip:` with the `## Handoff` section and its `Limit reset:` line, return `HANDOFF` with a `Limit:` line, and end your turn. Write `audit left` in it when only the audit and what follows it remain, otherwise `work left`. Skip the notice's own steps: the master moves the ticket to the other plan or waits for the reset.
- When the council returns `STOPPED`, or on a failure you cannot explain, return `STOPPED`.
- Wait inside your turn for background work. End a turn only with a status word, or with `REVIEWING` while council replies are pending: each reply wakes this thread.
- For context checks use the tag form from your brief's `printf` line. On `HANDOFF`, write the handoff, return `HANDOFF` and end your turn.

Report, at most 7 lines plus the skipped and surfaced lists:

```
<STATUS> | <ticket name> | branch <branch> | sha <short sha or -> | audit <verdict, round, each seat that ran with its model and score, skipped seats, declined count>
Work: <commits> commits | <files> files, +<added> -<removed> | <passing> tests pass   (against the master branch)
Report: <decision report path>
PR: <url or ->
Decision: <one-line Decisions pointer, on DONE>
Problems: <one line each, on STOPPED>
Needs: <what the user must do, on WAITING>
Skipped: <one line each, in super-auto>
Limit: <claude or codex> resets <ISO time> | <audit left or work left>, on a usage-limit HANDOFF
Surfaced: <title | type | blocked-by ticket names>, one per line, on DONE
```

## Subagents

Every spawn names its model. Council seats follow `council-audit`. Grilling stand-in: `opus`. CI fixer: `sonnet`. Research and helpers: `haiku` for a lookup, `sonnet` when comparing or judging.

### Research subagent limits

Unbounded research subagents once took over half a run's cost. Put these in every research brief:

- One sub-question per subagent. Split a broad ticket and merge the findings yourself.
- "Run `printf 'wfs-%s\n' '<slug>-<ticket number>-<n>-<unix seconds>'` once before anything else, then `python3 -I ~/.claude/skills/wayfinder-runner/context-check.py wfs-<the same> --limit 100000` every 15 tool calls."
- Stop at `HANDOFF` or 60 tool calls, and return five lines naming the open gaps.
- Keep command output small: search, and read files by range.
- Write findings to the assets file as you go.

## `gpt` runs

A run is a `gpt` run when the latest message that started, resumed or moved it and states a plan has `gpt` as a word of its own or `--plan gpt`. A `gpt` inside a ticket name, map name or file path does not count. A later `--plan claude` or `no forced plan` ends it. In a `gpt` run, add `gpt` to every message you launch a thread with, every command you give the user to resume and every resume you schedule.

## Gates from other skills

Skip only "shall I start building?" and "is this plan OK?" gates from other skills and workflows, and list the ones skipped in the final report. Every wait in the type table, the commit question and the rulebook's stop rules still apply. The wait for the user's OK on a build map is not such a gate.
