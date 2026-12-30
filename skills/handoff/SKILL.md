---
name: handoff
description: Save unfinished work to a handoff note, and optionally continue it in a new T3 thread. Use when the user pauses or ends a task, asks to hand off or continue in a new thread, or a context or usage limit calls for it.
argument-hint: "What will the next session be used for?"
---

Write a note a fresh agent can continue from with `session-pickup`. Arguments describe what the next session is for; shape the note around that.

Inside `wayfinder-runner`, its ticket note replaces this skill.

## Pause or continue

Write the note first, either way.

- **Pause** (default): give the note's path and tell the user to say `pick up <path>`, or give the resume message a calling skill sets. End your turn.
- **Continue now**: also [start a new thread](#continue-now). Only when the user asks, or a running skill says to. When unclear, pause.

At a usage limit, or where you cannot start a T3 thread, pause.

## The note

Save it to `.handoff/<task>.md` at the top of the folder you are working in (your worktree, if you are in one). `<task>` is a short slug such as `fix-login-bug`. A wayfinder ticket worked outside the runner uses `<map>-<NNN>`, and a wayfinder-master uses `wfm-<map>`. The same task rewrites its own note.

In a git repo, keep the folder out of git: make sure the file `git rev-parse --git-path info/exclude` names has a `.handoff/` line.

```
# <task name>
thread: <link or id of this thread>
folder: <absolute path> | branch: <name> | committed: <yes/no> | tests: <result>

## request
<the user's words, exactly, plus their later changes>

## goal
<what finished looks like>

## done
## todo          (numbered; 1 is the resume point)
## decisions     (settled, including what the user approved and for what)
## unconfirmed   (guesses the user has not checked)
## findings      (what took work to learn)
## running       (background commands to rerun, delegated tasks, native subagents, linked PRs, PR watches, scheduled tasks)
## files         (paths to read first)
skills: <which to load>
```

- At most 2,500 tokens. Over that, cut findings first, never the request or the decisions; a long request may go over the cap.
- The request stays word for word. The rest is caveman style: no articles or filler.
- Point to specs, commits, diffs and issues by path or URL.
- Leave out empty sections.
- No passwords, keys or personal data, in the request too.

Delete a note when its task is finished. That needs no permission.

## Continue now

1. **Let go of running work.** Wait for your delegated tasks, or cancel the ones no longer needed: their replies wake this thread, not the new one. Unwatch pull requests. Stop the background commands you started. Then rewrite the note with what those tasks returned, and list in `## running` what the new thread must restart.
2. **Pick the model.** Keep this thread's model, effort and modes, unless the calling skill picks them. Otherwise, on Claude, call `ask_jev_model_audit` with your model ID and the `## todo` section, and switch to the model and effort it recommends, passing both in `modelSelection`. Use this provider's own ID for the model, as `orchestrator_capabilities` lists it (`claude-sonnet-5-6`, not `claude-sonnet-5.6`). Ask the user first when it recommends Fable, or when `model_confidence` is under 70% and Opus or Fable is in doubt. When the doubt is only Haiku or Sonnet, use Sonnet. If the call fails, keep the model.
3. **Launch** with `t3_thread_launch`, titled after the task and leaving `projectId` unset. The message is `Run session-pickup from <absolute note path> before anything else.`, after any command the calling skill needs. In a worktree, set `workspaceStrategy` to `existing_worktree` with its `worktreePath`; otherwise leave it unset.
4. **Confirm.** On an error or a lost reply, check `t3_thread_list` before retrying with the same `clientRequestId`. If no thread can start, or the chosen model fails to apply, interrupt any thread that did start, tell the user and pause.
5. Post the new thread's link and end your turn. Change no more files.
