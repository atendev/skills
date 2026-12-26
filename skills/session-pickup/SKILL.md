---
name: session-pickup
description: "Resume unfinished work from a handoff note without redoing it. Use when the user says 'pick up', 'resume' or 'you are taking over', or the message names a handoff note."
---

# Session pickup

Adapted from pstack's session-pickup playbook (cursor/plugins, MIT, Lauren Tan).
The counterpart of `handoff`, which writes the note.
You own the resume point. Read the prior trail and do not redo it.

A note on disk does not make it the task: if the user asks for something unrelated, mention the note in one line and do what they asked.

## Steps

1. **Find the note.** Use the path or task the message names. Otherwise look in `.handoff/` at the top of the working folder: one note, use it; several, list them and ask; none, use an old `.agent-state.md` in the project root if there is one.
   With no note, fall back to the predecessor's T3 thread (`t3_thread_read` in small pages, last messages first), then `git log` and the working tree. If none of these hold anything, say there is nothing to pick up and stop.
2. **Check the place.** Work in the folder and on the branch the note names. If either is gone or differs, say so before changing files.
3. **Check what survived.** Native subagents and background commands died with the old thread; restart those the note lists, with what they had already passed. Check listed delegated tasks and threads with `t3_thread_read`.
4. **Reconstruct state** from `git log`, `git status`, `git diff --stat` and `gh pr list`, and note any drift from the note.
5. **Diff done against pending.** Do not rerun the prior repro or redo finished work. Verify only the claim you are about to build on.
6. **Settle what to trust.** The request wins over the todo list. Check each `unconfirmed` item before building on it. Read the old thread only for a detail the note lacks.
7. **Do not re-ask** what the note records as done, approved, decided or ruled out. Ask again before a destructive or outward-facing step only if what was approved has changed.
8. **Restore** PR watches (`watch_pull_request`), linked PRs (`link_pull_request`) and scheduled tasks the note lists.
9. **Continue from the first open todo** unless the message says otherwise. Under Wayfinder, load the skill the note names and let it say what to read.

## Reply

One short status line in the same message as the next action: where the predecessor stopped, what you inherited versus redid (ideally nothing), and the resume point. Then keep working.

When the task is finished, delete its note; that needs no permission. When this thread pauses first, run `handoff`.
