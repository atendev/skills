---
name: wayfinder
description: Plan work too big for one session as a map of decisions.
disable-model-invocation: true
---

You have a loose idea that is too big for one agent session and wrapped in fog: you can't yet see the way from here to the **destination**. Wayfinding means finding that way. You draw it as a **shared map** in the repo's `.plan/` folder, then work through its **tickets** one at a time until the route is clear. A ticket is a question whose answer is a decision.

The destination differs for each effort, and naming it is the first step, because it shapes every ticket. It might be a spec to hand off, a decision to lock, or a change made in place, such as a data-structure migration. The map works for any field.

## Plan, don't do

By default a map is for **planning**. Each ticket settles a decision, and the map is done when nothing is left to decide. An effort can change this in the map's **Notes** and carry the work itself, as a [build map](#decision-maps-and-build-maps) does.

## Refer by name

In everything the human reads, call a map or ticket by its title, with the file linked inside the name. A list of bare numbers is unreadable.

## Setup

Run `sh ~/.claude/skills/wayfinder/plan-init.sh` in the project before charting or working a map. It is safe to repeat. It creates or updates `.plan/README.md` and installs git hooks that publish `.plan/` to the `wayfinder-maps` branch after each commit and merge. Follow any `manual` line it prints.

`.plan/README.md` holds the rules for layout, numbering, status, claiming and resolving. Read it once per session.

## The map

`.plan/maps/<slug>/map.md` is an **index**. Each decision lives in one place, its ticket. The map gives a one-line gist and a link. It does not list open tickets; `ready.py` does.

```markdown
# <Map title>

## Destination

<what reaching the end of this map looks like. One or two lines.>

## Notes

<domain; skills every session should consult; standing preferences for this effort>

## Decisions so far

- [<ticket title>](./tickets/NNN-slug.md): <one-line gist>

## Not yet specified

<fog, see below>

## Out of scope

<work ruled beyond the destination>
```

## Tickets

One file per ticket, `tickets/NNN-slug.md`, its question sized to one session of 100K tokens:

```markdown
---
type: grilling
blocked_by: []
claimed_by:
claimed_at:
---

# <Title>

## Question

<the decision or investigation this ticket resolves>

## Done when

- [ ] <2 to 5 checkable items>
```

The answer is added when the ticket is resolved, under `## Answer`. Link assets from the ticket instead of pasting them in.

## Ticket types

A **HITL** ticket (human in the loop) resolves only through a live exchange with the human. The agent never answers for them, except in the runner's auto mode. An **AFK** ticket the agent drives alone.

- **Grilling** (HITL): a conversation, and the default. Call the Skill tool twice, for "grilling" and "domain-modeling".
- **Prototype** (HITL): a cheap, rough, concrete thing to react to, when the question is how something should behave. Call the Skill tool with "prototype" and link it as an asset.
- **Design** (HITL): how something should look. Make a mockup that follows the project's design system and record the result there, with no app code. It always needs the human's approval, in auto mode too.
- **Research** (AFK): a decision waits on a fact someone has to read, in docs, APIs, knowledge bases or your own code. A subagent calls the Skill tool with "research", on `haiku` for a lookup and `sonnet` when it has to compare or judge.
- **Task** (HITL or AFK): work to be done rather than decided, such as signing up for a service or moving data, or a build on a build map. Do it alone where you can, otherwise give the human a precise checklist. The answer records what was done and any facts later tickets need.

## Decision maps and build maps

The usual effort is two maps. A **decision map** settles what to build. A **build map** builds it.

While charting, ask whether this map leads to a build. If it does, add a final `task` ticket, "Create the build map", blocked by every other ticket. Each ticket added later goes into its `blocked_by`.

Resolving that ticket:

1. Go through the leftover fog with the human. Each piece becomes a new ticket on this map, a line in Out of scope, or fog on the build map.
2. Create the build map. Its Notes say that it carries the work itself, overriding "Plan, don't do". Each build ticket names the decisions it implements, its tests and its "Done when" check. A build ticket does not reopen a decision: if one looks wrong, stop and tell the human.
3. Show the list of build tickets and wait for the human's OK. This holds under wayfinder-master too.

Build tickets are worked with `wayfinder-runner`. Say so when you hand the map over.

## Fog of war

The map is deliberately incomplete. **Not yet specified** holds the decisions you know are coming but can't state precisely yet. Each resolved ticket clears some fog, and whatever you can now state precisely becomes a ticket.

The test is whether you can state the question now, not whether you can answer it. Sharp but blocked is still a ticket. Fog is coarser than tickets: one patch may become several, or none.

## Out of scope

The destination sets the scope. Work beyond it is out of scope, not fog, and never becomes a ticket unless the destination moves. When an existing ticket turns out to sit past the destination, add `## Ruled out` to it and a line in **Out of scope** saying why, with a link. A ruled-out ticket no longer blocks anything.

## Chart the map

The user starts with a loose idea. Charting is one session.

1. **Name the destination.** Call the Skill tool twice, for "grilling" and "domain-modeling". Ask whether the map leads to a build.
2. **Map the frontier.** Grill again, breadth-first, across the whole space. If this turns up no fog and the whole job fits one session, you don't need a map: ask the user how to proceed.
3. **Create the map.** Run [Setup](#setup), then write `map.md` with Destination, Notes and the fog.
4. **Create the tickets you can state now**, then add `blocked_by` in a second pass.
5. **Run the research tickets.** Start one subagent per ticket with `model` set, having it write findings to the map's `assets/` and return five lines at most. As each returns, close its ticket: a short `## Answer`, a link to the findings, and a Decisions line. Subagents commit nothing.
6. **Commit** `.plan/` once, as `plan:`.
7. **Summarize**: the tickets by name, and which are ready. Stop.

## Work through the map

The user names a map, and optionally a ticket.

1. Read `map.md` and run `python3 -I ~/.claude/skills/wayfinder/ready.py .plan/maps/<slug>`.
2. Take the named ticket, or the first `READY` one. If none is ready, say why and stop. If the named one is waiting or claimed, say so and ask.
3. **Claim it** and commit the claim before any work.
4. Resolve it as its `type:` says. Read the full file of a related ticket when you need it. Call the Skill tool for any skills the map's Notes name. A build ticket goes to `wayfinder-runner` instead.
5. **Record it** as `.plan/README.md` says under "Resolving a ticket". If the decision makes other tickets wrong, update them or rule them out.
6. **Commit** `.plan/` as `plan:`.
7. When no tickets are open and no fog is left, tell the user the map is done.

Resolve one ticket per session; research tickets are the exception. Other sessions may be editing the map at the same time.
