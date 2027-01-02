# skills

My collection of skills for AI coding agents such as Claude Code. Each skill is a folder under `skills/` with a `SKILL.md` that tells the agent when to use it and what to do.

## Skills

- **simply.** Makes the agent write in plain, clear English and shrinks long text into a short summary. It cleans AI writing habits from everything you read, including commits and specs. Meant to be on in every chat.
- **wayfinder.** For builds spanning sessions, keep one map in `.plan/` and write tickets only for the current usable milestone. Demonstrate it before expanding the next. Setup stays local unless you enable publishing to `wayfinder-maps`. Existing hooks and older decision and build maps still work. Adapted from Matt Pocock's skill. See `NOTICE`.
- **wayfinder-master.** Hands ready wayfinder tickets to `wayfinder-runner` threads in batches. It picks a Claude or GPT model for each ticket, and for itself, from how hard the work is and how much of each plan is left. It merges each finished batch and keeps a run log. A ticket you start yourself with `wayfinder-runner` stays on that chat's own model.
- **wayfinder-runner.** Works through related tickets in the same thread when there is enough context. Automatic solo work stays local. Explicit runs use the branch and CI workflow.
- **council-audit.** Has three reviewers from three companies (Claude, Gemini and GPT) judge finished work in parallel. It passes when no bug or missed requirement is left open. `wayfinder-runner` uses it for high-risk work, and you can ask for it directly. Reviewers without quota are skipped. Pass `full-mode` to seat all three without the quota check, or `single-mode [model]` to run only the Claude seat.
- **handoff.** Saves unfinished work to a note in `.handoff/`, and can continue it in a new T3 thread.
- **session-pickup.** Resumes work from a handoff note without redoing it.
- **youtube-breakdown.** Fetches a YouTube transcript and turns it into a short breakdown with a TL;DR, key points and timestamps.
- **apple.** Design rules for Apple platforms from Apple's Human Interface Guidelines: target and text sizes, contrast, Liquid Glass, components and colors. You call it with `/apple`.
- **ui.** Picks the one design guide a UI task needs (web, Apple or Expo), reads it from `~/.agents/library` and says which it loaded. It asks before the heavier audits. The guides other than `apple` are not in this repo.
- **virtual-desktop.** Runs GUI work in a private session, so agents never touch your real screen. Linux (KDE Plasma Wayland) is tested; the macOS part is not yet.
- **worldbuild.** Builds and maintains notes for a fictional setting by interviewing you about it, or with subagents if you say `send it`. You call it with `/worldbuild`.
- **link-skills.** Keeps one global skills folder and links it into every AI tool you have installed. The agent calls it when a skill is missing from a tool or after you add a skill.

## Install

Clone the repo and run the wizard.

```sh
git clone https://github.com/atendev/skills.git ~/atendev-skills
bash ~/atendev-skills/install.sh
```

The wizard lists the skills and asks `Install all skills [y/N]`. If you say no, it asks about each skill one at a time. Every question defaults to no, so only a `y` installs or links anything. Next it finds the AI tools on your machine and asks `Link all detected tools [y/N]` the same way, with the same one-by-one fallback. It shows its plan and waits for your OK before it changes anything. You can also run it straight from the web. That first clones the repo to `~/.local/share/atendev-skills`.

```sh
curl -fsSL https://raw.githubusercontent.com/atendev/skills/main/install.sh | bash
```

If everything you pick is already linked, the wizard skips the confirm screen. To see every screen anyway, run `bash install.sh --force-screens` (or set `ATENDEV_FORCE_SCREENS=1` for a piped install). This helps when testing.

Start a new session in each tool so it finds the skills.

## How the linking works

All skills live in one global folder, `~/.agents/skills`. Each installed AI tool gets one symlink (a shortcut to another folder) per skill, from its own `skills/` folder to the global folder. Codex reads the global folder itself, so it gets none. Skills you don't want always loaded go in `~/.agents/library`. Skills that ship with a tool stay in that tool's folder and are never touched.

The script creates folders and symlinks and appends a note. It never overwrites anything, and the only thing it removes, with `--prune`, is a broken link into the global or library folder. It leaves real folders and wrong links alone and tells you about them. It also adds a short install rule note to each tool's global instruction file where it can (Claude Code, Codex, Gemini CLI and Antigravity). For the other tools, it prints the text for you to paste. Use `--no-note` to skip the note.

Install new skills into `~/.agents/skills`, then run `skills/link-skills/scripts/link-skills.sh` (or ask your agent to run the `link-skills` skill). Use `--dry-run` first to see the plan.

Link each skill under the folder name it already has. Some skills call scripts at `~/.claude/skills/<name>/`, so a different folder name breaks them.

## Skills that depend on others

- Install the three Wayfinder skills together. The runner uses `code-review` for ordinary work and `council-audit` for high-risk work.
- `wayfinder-master` starts `wayfinder-runner` threads, and runs the Jev toolbox's `pick-model.ts` under `~/tools/jev-toolbox` with `bun`.
- `council-audit` needs T3 Code's `delegate_task` tool and the Jev toolbox: its `get_usage` tool, and `usage-probe.ts` under `~/tools/jev-toolbox` run with `bun`.
- `handoff` and `session-pickup` work as a pair. Starting a new thread needs T3 Code.
- The wayfinder skills expect a `.plan/` folder in your project to track maps and tickets.
- `worldbuild` needs the `grilling` skill.
- `ui` needs its design guides in `~/.agents/library`.
- `virtual-desktop` needs `kwin_wayland` and `spectacle` on Linux, and Xcode or [Tart](https://tart.run) on macOS.
- `youtube-breakdown` runs `scripts/yt.py` and needs [`uv`](https://docs.astral.sh/uv/).

## Tests

To compare time and tokens for equivalent work in Claude Code or Codex, see [Measuring runs](skills/wayfinder-master/measurement.md). The report reads local transcripts on demand.

Run `bash scripts/verify.sh` with Python 3 and Git. It checks the Wayfinder shell scripts and runs the map, runner, dispatcher and council usage tests locally. It starts no live agents.

## Adding a skill

Make a folder under `skills/` with a `SKILL.md` that starts with a `name` and a `description`. The agent reads the description to decide when to use the skill. Also add a line to `skills.txt` (`name: short blurb`) so the install wizard shows a short summary. Without that line, the wizard shows the start of the description.

## License

MIT. See `LICENSE`. The `wayfinder` skill is derived from Matt Pocock's work, which is also MIT, as is `handoff`. `session-pickup` is adapted from Lauren Tan's MIT playbook; its `LICENSE` is in the folder. See `NOTICE`.
