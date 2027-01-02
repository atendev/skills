# Plan layout

<!-- wayfinder-rules: 5 -->

This folder holds Wayfinder maps for the project. Keep one map per outcome. Local work stays in the project until committed.

```
.plan/
  README.md                 this file
  maps/<slug>/
    map.md                  destination, milestones, decisions, questions and scope
    spec.md                 optional settled specification
    tickets/NNN-slug.md     one ticket per file
    assets/                 reports, research findings, prototypes
```

## Rules

- Load one `map.md` and the one ticket being worked. Never read the whole folder.
- Finish one ticket at a time. Related tickets can share a thread. Keep claims, checks and answers separate.
- Ticket numbers are per map and are never reused. A new map starts at 001. A new ticket takes the map's highest number plus one.
- Status is derived, never stored. A ticket with a non-empty `## Answer` is resolved. One with a non-empty `## Ruled out` is out of scope. One with `claimed_by` set is claimed. Otherwise it is open.
- A ticket is ready when it is open, outside the deferred list and every ticket in `blocked_by` is resolved or ruled out.
- Frontmatter keys: `type` (grilling, prototype, design, research, task), `blocked_by`, `assets`, `claimed_by`, `claimed_at`.
- Claim a ticket before working on it: set `claimed_by` and `claimed_at` (UTC, `2026-01-31T12:00:00Z`) and commit for shared work. A claim over a day old with no progress goes to the user, who says whether to take it over.
- Never delete a ticket. Update it or rule it out.
- `.handoff/` stays out of git.

## Resolving a ticket

1. Add `## Answer` with the decision, the reason, and what was excluded. The ticket is now resolved; nothing moves.
2. Add one bullet to Decisions so far in `map.md`: `- [Title](./tickets/NNN-slug.md): gist.`
3. Add tickets only for the current milestone. Put future work under Later milestones and unresolved questions under Open questions.
4. To rule a ticket out, add `## Ruled out` instead and list it under Out of scope.

## Milestones

Mix decisions and implementation on the same map. Open tickets serve Current milestone. On migrated maps, existing later work can wait under Later milestones on one line such as `Deferred tickets: 020-034, 037`. Keep those ticket files. Remove numbers from that line when promoting them. Demonstrate each milestone on the combined work and record proof in Completed milestones. Finish only when no deferred tickets remain.

## Existing decision and build maps

Keep their original rules. Move a specific question from Not yet specified into a ticket when it becomes clear. If the map already has a "Create the build map" task, add new prerequisites to its `blocked_by`. Only for that existing task:

1. Go through the leftover fog with the user. Each piece becomes a new ticket on this map, a line in Out of scope, or fog on the build map.
2. Create the build map. Its Notes say it carries the work itself, overriding "plan, don't do". Each build ticket names the decisions it implements, its tests and its "Done when" check. A build ticket does not reopen a decision: if one looks wrong, stop and tell the user.
3. Show the list of build tickets and wait for the user's OK, under wayfinder-master too.
