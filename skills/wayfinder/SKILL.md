---
name: wayfinder
description: "Create, resume or migrate a Wayfinder map. Use for a requested map, saved milestone plan or build whose decisions or dependencies span sessions."
---

# Wayfinder

## When to use a map

- For advice, estimates or a plan in chat, answer read-only. Create a planning artifact only when requested. A request for a map alone authorizes planning, not implementation.
- Build directly if one session is enough. Reconsider when a dependency spans sessions or several pieces need a shared record. A long checklist, a large diff or an unfamiliar library alone is no reason to map.
- Check for an existing map of this outcome first. Read its destination and notes. For an older map or a migration request, follow [Existing maps](#existing-maps) before setup. Respect an explicit request to skip Wayfinder.
- For a new build, tell the user the first useful result and why a map helps, then start. Ask only about choices that materially change that result or require permission.

## Set up

Run `sh ~/.claude/skills/wayfinder/plan-init.sh` in the project. Read `.plan/README.md` once for ticket and claim rules. Keep the project's existing conventions. For a new map, save the map and first tickets together on the current checkout. Commit them before any shared dispatch. Link maps and tickets by title in user-facing replies.

Setup is local. Only use `--publish` when the user requests publishing the map to the `wayfinder-maps` branch. Existing hooks remain in place. For a local request leave files uncommitted. Check for publishing hooks before any later commit and respect the user's sharing permissions.

## One map per outcome

Write `.plan/maps/<slug>/map.md`. Planning and implementation share the map. If the user later asks to build a saved plan, continue on it. Keep historical decisions in their tickets and link them here.

```markdown
# <Title>

## Destination
<What the user will be able to do when the requested work is complete.>

## Current milestone
<A usable result and how to demonstrate it, including the expected outcome.>
Start with [<first ticket title>](./tickets/NNN-slug.md).

## Later milestones
- <A possible next result, in one sentence.>

## Completed milestones

## Decisions so far

## Open questions

## Notes
<Project constraints, standing choices and the project's verification command or guide, if known.>

## Out of scope
```

Choose the shortest path through the real product that tests an important assumption. For a deck editor, save one deck, close it and reopen it with the same cards. Filtering and sharing can wait. Revisit the order after trying the result.

Write tickets only for the current milestone. Keep later ideas and questions as brief notes, even if they could be specified now. Leave speculative work out. For a plan-only request, save the requested plan and stop.

## Tickets

Use `tickets/NNN-slug.md`. Prefer one observable result that fits a session (budget 100k tokens). Split where results can be tested independently, a real dependency blocks progress or the work will not fit. Include implementation and tests together.

```markdown
---
type: task
blocked_by: []
claimed_by:
claimed_at:
---

# <Title>

## Question
<What needs to work or be decided, and any decisions it depends on.>

## Done when
- [ ] <Observable behavior and a concrete check.>
- [ ] <Important failure case or constraint.>
```

Use `task` for builds or practical work. Resolve minor implementation choices and simple lookups inside the task. Create a separate ticket only for an actual prerequisite:

- `research` when a comparison of sources changes the choice.
- `grilling` when linked product decisions need the user.
- `prototype` when a cheap experiment and the user's reaction can settle behavior.
- `design` when a mockup needs approval before implementation.

Set `blocked_by` to the prerequisite ticket numbers. Record only relevant findings under `## Answer`, linking any larger assets. Newly discovered work follows the same current-milestone test.

## Execution

1. Carry the user's exact scope, order and stopping point. A request to build the destination includes its milestones. A request for one ticket or milestone ends there. A map name alone resumes one ready ticket. Never infer `auto-mode` or `super-auto`.
2. Run `python3 -I ~/.claude/skills/wayfinder/ready.py .plan/maps/<slug>`. Stop on error. Only take in-scope `READY` tickets. For an explicit request to bring later work forward, follow [promotion](milestones.md#promotion). A claim, handoff or missing prerequisite needs resolution first. If no tickets are ready, check [milestone completion](milestones.md).
3. Use `wayfinder-runner` in this thread by default. Pass the map, current ticket and original scope before claiming. For automatic selection use its local execution path. Use `wayfinder-master` only for independent ready work that benefits from parallel execution and meets its dispatch conditions, or when explicitly requested. Keep tightly coupled work together.
4. At each boundary follow [Continuing a map](continuation.md). The map owner checks [milestone completion](milestones.md) before deciding the run is finished.

## Existing maps

When resuming a legacy build for implementation or asked to migrate, use [Migration](migration.md) once, before claiming work. A migration request alone ends after verification. For advice, read only. Leave finished maps, decision maps and their links intact. Honor a pending "Create the build map" ticket and its approval step. Keep the existing workflow if the user or project requires it.
