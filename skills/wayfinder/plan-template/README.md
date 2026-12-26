# Plan layout

<!-- wayfinder-rules: 2 -->

This folder holds Wayfinder maps for the project. Commit it. It is the record of why decisions were made.

```
.plan/
  README.md                 this file
  maps/<slug>/
    map.md                  Destination, Notes, Decisions so far, Not yet specified, Out of scope
    spec.md                 optional settled specification
    tickets/NNN-slug.md     one ticket per file
    assets/                 reports, research findings, prototypes
```

## Rules

- Load one `map.md` and the one ticket being worked. Never read the whole folder.
- Resolve one ticket per session. Research tickets are the exception.
- Ticket numbers are per map and are never reused. A new map starts at 001. A new ticket takes the map's highest number plus one.
- Status is derived, never stored. A ticket with a non-empty `## Answer` is resolved. One with a non-empty `## Ruled out` is out of scope. One with `claimed_by` set is claimed. Otherwise it is open.
- A ticket is ready when it is open and every ticket in `blocked_by` is resolved or ruled out.
- Frontmatter keys: `type` (grilling, prototype, design, research, task), `blocked_by`, `assets`, `claimed_by`, `claimed_at`.
- Claim a ticket before working on it: set `claimed_by` and `claimed_at` (UTC, `2026-01-31T12:00:00Z`) and commit. A claim over a day old with no progress goes to the user, who says whether to take it over.
- Never delete a ticket. Update it or rule it out.
- `.agent-state.md` stays out of git.

## Resolving a ticket

1. Add `## Answer` with the decision, the reason, and what was excluded. The ticket is now resolved; nothing moves.
2. Add one bullet to Decisions so far in `map.md`: `- [Title](./tickets/NNN-slug.md): gist.`
3. Create any tickets the answer surfaced, and move fog from Not yet specified into a ticket once the question can be stated sharply. If the map has a "Create the build map" ticket, add each new ticket to its `blocked_by`.
4. To rule a ticket out, add `## Ruled out` instead and list it under Out of scope.
