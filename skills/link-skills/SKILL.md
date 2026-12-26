---
name: link-skills
description: Share the skills in ~/.agents/skills with every installed AI tool. Use after installing a skill or a new tool, when a skill is missing from one, or when asked where skills go.
---

# Link skills

## What it does

One global folder, the hub, holds every skill that should always be loaded. The hub is `~/.agents/skills` by default. This skill gives each installed AI tool one symlink (a shortcut) per skill, from the tool's own skills folder to the hub. Codex reads the hub itself, so it gets no links. Antigravity's folder is `~/.gemini/config/skills`. Skills that ship with a tool stay in that tool's own folder and are never touched.

Skills that should not always be loaded, such as project-only ones, go in `~/.agents/library`. Link one into a project with `--hub ~/.agents/library --ai none --tool-dir ./.claude/skills --only <name>`.

It also adds a short install rule note to each tool's global instruction file, so agents know where new skills go. The note is added only if the file lacks it, and it is never rewritten.

The script creates folders and symlinks, and appends that note. It never overwrites anything. It removes only one thing, with `--prune`: a broken link that points into the hub or the library.

It edits these instruction files: `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` and `~/.gemini/GEMINI.md`, which Gemini CLI and Antigravity share. It creates a missing file. It leaves a symlink or an unwritable file alone. For Cursor, Cline and Kiro, it prints the note for you to paste.

## Steps

1. Run `<this skill's folder>/scripts/link-skills.sh`, keeping the project as the working directory, with `--dry-run --changes-only` and any flags the user needs. It prints a plan and changes nothing.
2. If there is nothing to link, no note to add and no broken link, say so and stop. Still report any `conflict` or `own copy`.
3. Explain the plan in plain words. Say how many links it will create, which instruction files get the note, which tools are affected, which broken links it found, and what it will leave alone.
4. Ask the user before you run it for real. If there are broken links, ask whether to remove them too.
5. Only after the user says yes, run the same command with `--yes` instead of `--dry-run`. Add `--prune` only if they agreed to remove the broken links.
6. Report the result.

Rules:

- Never overwrite anything, and remove nothing except through `--prune`. Never run `ln -sf`, `rm` or `mv` to fix a problem.
- A `conflict` is a link that is broken or points somewhere else. An `own copy` is a real folder or file where a link would go. Report both to the user. Do not fix them quietly.
- Tell the user to restart each tool so it picks up the new skills.

## Flags

| Flag | Meaning |
| --- | --- |
| `--hub DIR` | The hub folder. Default `~/.agents/skills`. |
| `--from DIR` | A folder of skill folders. Each one with a `SKILL.md` is linked into the hub first. |
| `--only a,b,c` | Only these skill names. |
| `--ai t1,t2` | Only these tools: claude, codex, cursor, gemini, antigravity, cline, kiro. Default: every installed tool. `--ai none` links only into `--tool-dir` folders. |
| `--tool-dir DIR` | An extra skills folder, such as `./.claude/skills` in a project. Can be repeated. |
| `--no-note` | Skip the install rule note in the tools' instruction files. |
| `--prune` | Remove broken links that point into the hub or library. |
| `--changes-only` | Leave lines that are already `ok` out of the plan. |
| `--dry-run` | Show the plan and change nothing. |
| `--yes` | Do not ask before making changes. |
| `--list-tools` | Print the installed tools and their skills folders, then exit. |

A tool counts as installed if its command is on your `PATH` or `~/.<tool>` exists. Its skills folder is `~/.<tool>/skills`. Antigravity counts if `agy` is on your `PATH` or its folder under `~/.gemini` exists.
