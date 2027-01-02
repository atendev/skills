# Adopting milestone planning

Migrate only the existing build map for the requested outcome. Keep its path. For a migration-only request, stop after verification. A map with `## Completed milestones` already uses milestones. On a repeat, verify it and keep its current scope and evidence. Do not restart a completed map.

## Before editing

1. Run `ready.py` on the map and note the open numbers, blockers and claims. Check Git status, worktrees, publishing hooks and the project's rules. A pending build-map approval stays in the existing workflow. Leave an active dispatch under its owner. Do not edit a map another session is changing.
2. For a claim with no visible handoff, check `git log --all --oneline -- <ticket path>` and inspect relevant revisions and worktrees. A T3 branch can have a different name from its ticket. Record the branch, commit, pending check and any conflict with newer work in the map. Preserve ownership. Migration never resumes, clears or takes over a claim.
3. Identify the smallest useful demonstration in the requested scope. Include its prerequisites. Keep project-specific tests, approvals, spending limits and exclusions. If competing goals or custom rules leave a real choice, ask before changing them.

## Apply locally

- Run `sh ~/.claude/skills/wayfinder/plan-init.sh` once in the project. It upgrades known stock rules and preserves custom ones. Reconcile only obsolete Wayfinder defaults in the selected map's Notes, such as one session per ticket and duplicate reports. Keep required evidence. Use the project's verification command or group repeated checks under the rulebook's Verification rules.
- Add `## Current milestone` with the expected result, a concrete demonstration and a relative link to its first existing ticket. Add `## Later milestones` and an empty `## Completed milestones`. Retain the destination, decisions, unanswered questions, history and every ticket file. Never infer a successful milestone from closed tickets.
- Under Later milestones, list existing open tickets outside the demonstration on one line, for example `Deferred tickets: 020-034, 037`. Omit the line if none. Describe those later outcomes briefly. Keep claims, handoffs, given-up work and current prerequisites out of the deferred list. New tickets default to current work.

## Verify

Rerun `ready.py`. Account for every previously open number as current or deferred. Verify the first link, blockers, claims and handoff locations. Inspect the diff for lost constraints, ticket edits or unrelated changes. Leave changes local. Do not install hooks, publish, merge branches, run live jobs or start implementing just to migrate. Continue only when implementation is in scope.
