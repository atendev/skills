#!/usr/bin/env bash
#
# link-skills.sh: give every AI tool a symlink to each skill in one hub folder.
#
# This script runs `mkdir -p` and `ln -s`, and appends the install rule note to
# instruction files. It never overwrites anything. The only thing it removes,
# and only with --prune, is a broken symlink that points into the hub or the
# library. Works on bash 3.2 (macOS) and newer.

set -euo pipefail
unset CDPATH

PROG=$(basename "$0")
KNOWN_TOOLS="claude codex cursor gemini antigravity cline kiro"

usage() {
  cat <<USAGE
Usage: $PROG [options]

Link every skill in one hub folder into each AI tool's skills folder.
Each tool gets one symlink per skill. It also adds a short install rule note
to the global instruction file of Claude Code, Codex, Gemini CLI and
Antigravity. Codex reads
\$HOME/.agents/skills itself, so it gets no links when that is the hub. Nothing
is overwritten, and nothing is removed unless you pass --prune.

Skills you do not want every tool to load go in \$HOME/.agents/library. Link
one into a project with --hub and --tool-dir.

Options:
  --hub DIR        The hub folder that holds every skill.
                   Default: \$HOME/.agents/skills
  --from DIR       A folder of skill folders. Each one with a SKILL.md is
                   linked into the hub first. Without this, only skills
                   already in the hub are linked.
  --only a,b,c     Only these skill names.
  --ai t1,t2       Only these tools. Known: claude, codex, cursor, gemini,
                   antigravity, cline, kiro. Default: every tool that is
                   installed.
                   Use --ai none to skip the tools and link only into
                   --tool-dir folders.
  --tool-dir DIR   An extra skills folder to link into, such as
                   ./.claude/skills in a project. Can be repeated.
  --no-note        Skip the install rule note. Without this flag, the note is
                   added to \$HOME/.claude/CLAUDE.md, \$HOME/.codex/AGENTS.md
                   and \$HOME/.gemini/GEMINI.md when they lack it. A missing
                   file is created. An existing file only gets text appended.
                   Cursor, Cline and Kiro get a message to paste the note
                   yourself.
  --prune          Remove broken links that point into the hub or library.
  --changes-only   Leave lines that are already ok out of the plan.
  --dry-run        Show the plan and change nothing.
  --yes            Do not ask before making changes.
  --list-tools     Print the installed tools and their skills folders, then
                   exit. Each line is: name, display name, folder (tab separated).
  -h, --help       Show this help.

A tool counts as installed if its command is on PATH or \$HOME/.<tool> exists.
Its skills folder is \$HOME/.<tool>/skills. Antigravity counts if agy is on PATH
or its folder under \$HOME/.gemini exists, and uses \$HOME/.gemini/config/skills.

Exit codes: 0 done (conflicts do not change this), 2 usage error.
USAGE
}

die_usage() {
  printf '%s: %s\n' "$PROG" "$1" >&2
  printf 'Try: %s --help\n' "$PROG" >&2
  exit 2
}

display_name() {
  case "$1" in
    claude) printf 'Claude Code' ;;
    codex) printf 'Codex' ;;
    cursor) printf 'Cursor' ;;
    gemini) printf 'Gemini CLI' ;;
    antigravity) printf 'Antigravity' ;;
    cline) printf 'Cline' ;;
    kiro) printf 'Kiro' ;;
    *) printf '%s' "$1" ;;
  esac
}

is_known_tool() {
  local t
  for t in $KNOWN_TOOLS; do
    [ "$t" = "$1" ] && return 0
  done
  return 1
}

tool_detected() {
  if [ "$1" = antigravity ]; then
    command -v agy >/dev/null 2>&1 || [ -d "$HOME/.gemini/antigravity-cli" ] || [ -d "$HOME/.gemini/antigravity" ]
    return
  fi
  command -v "$1" >/dev/null 2>&1 || [ -d "$HOME/.$1" ]
}

tool_skills_dir() {
  case "$1" in
    antigravity) printf '%s' "$HOME/.gemini/config/skills" ;;
    *) printf '%s' "$HOME/.$1/skills" ;;
  esac
}

# Split "a,b,c" into the global array CSV_OUT. Spaces are dropped.
split_csv() {
  local csv="${1// /}" item
  local IFS=','
  CSV_OUT=()
  # shellcheck disable=SC2086
  set -- $csv
  for item in "$@"; do
    if [ -n "$item" ]; then CSV_OUT[${#CSV_OUT[@]}]="$item"; fi
  done
}

# Absolute path that may not exist yet. Does not resolve symlinks.
abs_path() {
  local p="$1"
  if [ -d "$p" ]; then
    (cd "$p" && pwd)
    return
  fi
  case "$p" in
    /*) ;;
    *) p="$PWD/${p#./}" ;;
  esac
  while [ "${#p}" -gt 1 ] && [ "${p%/}" != "$p" ]; do p="${p%/}"; done
  printf '%s\n' "$p"
}

# Physical (symlink-free) path of a directory, or nothing if it is not one.
phys_dir() {
  (cd "$1" 2>/dev/null && pwd -P) || true
}

# ---------------------------------------------------------------- arguments

HUB=""
FROM=""
ONLY_CSV=""
AI_CSV=""
DRY_RUN=0
ASSUME_YES=0
NOTE_ON=1
PRUNE=0
CHANGES_ONLY=0
LIST_TOOLS=0
TOOL_DIR_COUNT=0
TOOL_DIRS=()

need_value() {
  [ "$2" -ge 2 ] || die_usage "$1 needs a value"
  case "$3" in
    -*) die_usage "$1 needs a value, got '$3'" ;;
  esac
}

while [ $# -gt 0 ]; do
  case "$1" in
    --hub) need_value "$1" "$#" "${2:-}"; HUB="$2"; shift 2 ;;
    --from) need_value "$1" "$#" "${2:-}"; FROM="$2"; shift 2 ;;
    --only) need_value "$1" "$#" "${2:-}"; ONLY_CSV="$2"; shift 2 ;;
    --ai) need_value "$1" "$#" "${2:-}"; AI_CSV="$2"; shift 2 ;;
    --tool-dir)
      need_value "$1" "$#" "${2:-}"
      TOOL_DIRS[TOOL_DIR_COUNT]="$2"
      TOOL_DIR_COUNT=$((TOOL_DIR_COUNT + 1))
      shift 2
      ;;
    --dry-run) DRY_RUN=1; shift ;;
    --yes) ASSUME_YES=1; shift ;;
    --no-note) NOTE_ON=0; shift ;;
    --prune) PRUNE=1; shift ;;
    --changes-only) CHANGES_ONLY=1; shift ;;
    --list-tools) LIST_TOOLS=1; shift ;;
    -h | --help) usage; exit 0 ;;
    *) die_usage "unknown option '$1'" ;;
  esac
done

[ -n "${HOME:-}" ] || die_usage "HOME is not set"
[ -n "$HUB" ] || HUB="$HOME/.agents/skills"
HUB=$(abs_path "$HUB")
case "$HUB" in
  "$HOME") HUBTILDE="~" ;;
  "$HOME"/*) HUBTILDE="~${HUB#"$HOME"}" ;;
  *) HUBTILDE="$HUB" ;;
esac

AI_LIST=()
AI_NONE=0
if [ "$AI_CSV" = "none" ]; then
  AI_NONE=1
elif [ -n "$AI_CSV" ]; then
  split_csv "$AI_CSV"
  AI_LIST=(${CSV_OUT[@]+"${CSV_OUT[@]}"})
  [ "${#AI_LIST[@]}" -gt 0 ] || die_usage "--ai needs at least one tool name"
  for t in "${AI_LIST[@]}"; do
    is_known_tool "$t" || die_usage "unknown tool '$t'. Known tools: ${KNOWN_TOOLS// /, }"
  done
fi

ONLY_LIST=()
if [ -n "$ONLY_CSV" ]; then
  split_csv "$ONLY_CSV"
  ONLY_LIST=(${CSV_OUT[@]+"${CSV_OUT[@]}"})
  [ "${#ONLY_LIST[@]}" -gt 0 ] || die_usage "--only needs at least one skill name"
fi

if [ -n "$FROM" ]; then
  [ -d "$FROM" ] || die_usage "--from folder not found: $FROM"
  FROM=$(abs_path "$FROM")
fi

only_allows() {
  local n
  [ "${#ONLY_LIST[@]}" -eq 0 ] && return 0
  for n in "${ONLY_LIST[@]}"; do
    [ "$n" = "$1" ] && return 0
  done
  return 1
}

ai_allows() {
  local n
  [ "$AI_NONE" -eq 1 ] && return 1
  [ "${#AI_LIST[@]}" -eq 0 ] && return 0
  for n in "${AI_LIST[@]}"; do
    [ "$n" = "$1" ] && return 0
  done
  return 1
}

# ---------------------------------------------------------------- tools

if [ "$LIST_TOOLS" -eq 1 ]; then
  for t in $KNOWN_TOOLS; do
    ai_allows "$t" || continue
    tool_detected "$t" || continue
    printf '%s\t%s\t%s\n' "$t" "$(display_name "$t")" "$(tool_skills_dir "$t")"
  done
  exit 0
fi

TOOL_HEADS=()
TOOL_DIRS_FINAL=()
TOOL_IDS=()
TOOL_COUNT=0

# add_tool HEADING DIR [TOOL_NAME]
add_tool() {
  TOOL_HEADS[TOOL_COUNT]="$1"
  TOOL_DIRS_FINAL[TOOL_COUNT]="$2"
  TOOL_IDS[TOOL_COUNT]="${3:-}"
  TOOL_COUNT=$((TOOL_COUNT + 1))
}

for t in $KNOWN_TOOLS; do
  ai_allows "$t" || continue
  if tool_detected "$t"; then
    add_tool "$(display_name "$t")" "$(tool_skills_dir "$t")" "$t"
  elif [ "${#AI_LIST[@]}" -gt 0 ]; then
    printf 'Note: %s is not installed, so it was skipped.\n' "$(display_name "$t")"
  fi
done

i=0
while [ "$i" -lt "$TOOL_DIR_COUNT" ]; do
  d=$(abs_path "${TOOL_DIRS[$i]}")
  add_tool "" "$d"
  i=$((i + 1))
done

# ---------------------------------------------------------------- planning

N_LINK=0
N_OK=0
N_CONFLICT=0
N_OWN=0
N_NOTE=0
N_STALE=0
STALE_LINKS=()
NOTE_FILES=()
LINK_DESTS=()
LINK_TARGETS=()
SEEN="|"

STATE=""
DETAIL=""

# decide DEST TARGET [FUTURE_PHYS]
# Sets STATE (link, ok, conflict, own) and DETAIL.
# FUTURE_PHYS is the physical path TARGET will have once a planned link exists.
decide() {
  local dest="$1" target="$2" future="${3:-}" d t raw
  DETAIL=""
  t=$(phys_dir "$target")
  [ -n "$t" ] || t="$future"
  if [ -L "$dest" ]; then
    d=$(phys_dir "$dest")
    if [ -n "$d" ] && [ -n "$t" ] && [ "$d" = "$t" ]; then
      STATE="ok"
    else
      STATE="conflict"
      raw=$(readlink "$dest" 2>/dev/null || true)
      if [ -z "$d" ]; then
        DETAIL="points to ${raw:-an unknown place}, which is not a folder"
      else
        DETAIL="points to ${raw:-$d}"
      fi
    fi
  elif [ -d "$dest" ]; then
    d=$(phys_dir "$dest")
    if [ -n "$d" ] && [ -n "$t" ] && [ "$d" = "$t" ]; then
      STATE="ok"
    else
      STATE="own"
      DETAIL="real folder, left alone"
    fi
  elif [ -e "$dest" ]; then
    STATE="own"
    DETAIL="real file, left alone"
  else
    STATE="link"
  fi
}

# Physical path of PATH as seen from DIR. PATH itself may be gone, as long as
# its parent folder exists.
phys_in() {
  (
    cd -P "$1" 2>/dev/null || exit 0
    if cd -P "$2" 2>/dev/null; then
      pwd -P
    elif cd -P "$(dirname "$2")" 2>/dev/null; then
      printf '%s/%s\n' "$(pwd -P)" "$(basename "$2")"
    fi
  )
}

# True if DEST is a broken link that points straight into the hub, the default
# hub or the library.
is_stale() {
  local dest="$1" dir parent
  [ -L "$dest" ] && [ ! -e "$dest" ] || return 1
  dir=$(dirname "$dest")
  parent=$(phys_in "$dir" "$(dirname "$(readlink "$dest")")")
  [ -n "$parent" ] || return 1
  [ "$parent" = "$(phys_in / "$HUB")" ] ||
    [ "$parent" = "$(phys_in / "$HOME/.agents/skills")" ] ||
    [ "$parent" = "$(phys_in / "$HOME/.agents/library")" ]
}

# Where PATH leads as seen from the folder DIR, following symlinks. Parts that
# do not exist yet are kept as written.
resolve_from() {
  local path="$2" cur="" part parts
  case "$path" in
    /*) ;;
    *) cur=$(phys_dir "$1") ;;
  esac
  IFS=/ read -r -a parts <<<"$path"
  for part in ${parts[@]+"${parts[@]}"}; do
    case "$part" in
      "" | .) ;;
      ..) cur="${cur%/*}" ;;
      *)
        cur="$cur/$part"
        [ ! -d "$cur" ] || cur=$(phys_dir "$cur")
        ;;
    esac
  done
  printf '%s\n' "${cur:-/}"
}

# True if the link DEST already points at TARGET, which may not exist yet.
points_at() {
  [ -L "$1" ] && [ "$(resolve_from "$(dirname "$1")" "$(readlink "$1")")" = "$(resolve_from / "$2")" ]
}

add_stale() {
  printf '  %-10s%s -> %s (broken)\n' "stale" "$1" "$(readlink "$1")"
  STALE_LINKS[N_STALE]="$1"
  N_STALE=$((N_STALE + 1))
}

add_link() {
  printf '  %-10s%s -> %s\n' "link" "$1" "$2"
  LINK_DESTS[N_LINK]="$1"
  LINK_TARGETS[N_LINK]="$2"
  N_LINK=$((N_LINK + 1))
}

# plan_pair DEST TARGET [FUTURE_PHYS]
plan_pair() {
  local dest="$1" target="$2" future="${3:-}"
  case "$SEEN" in
    *"|$dest|"*) return 0 ;;
  esac
  SEEN="$SEEN$dest|"
  # A link into the hub that --from is about to fill is not broken for long.
  if is_stale "$dest" && { [ -z "$future" ] || ! points_at "$dest" "$target"; }; then
    add_stale "$dest"
    [ "$PRUNE" -eq 0 ] || add_link "$dest" "$target"
    return 0
  fi
  decide "$dest" "$target" "$future"
  if [ "$STATE" = conflict ] && [ -n "$future" ] && points_at "$dest" "$target"; then
    STATE="ok"
  fi
  case "$STATE" in
    link)
      add_link "$dest" "$target"
      ;;
    ok)
      [ "$CHANGES_ONLY" -eq 1 ] || printf '  %-10s%s -> %s\n' "ok" "$dest" "$target"
      N_OK=$((N_OK + 1))
      ;;
    conflict)
      printf '  %-10s%s -> %s (%s)\n' "conflict" "$dest" "$target" "$DETAIL"
      N_CONFLICT=$((N_CONFLICT + 1))
      ;;
    own)
      printf '  %-10s%s -> %s (%s)\n' "own copy" "$dest" "$target" "$DETAIL"
      N_OWN=$((N_OWN + 1))
      ;;
  esac
}

# The install rule block. Exactly this text goes into instruction files.
note_block() {
  printf '%s\n' \
    '<!-- link-skills:start -->' \
    '## Skill install rule' \
    '' \
    "Install new skills into \`$HUBTILDE\`, then run the \`link-skills\` skill so every AI tool can see them. Put skills you don't want always loaded in \`~/.agents/library\`. Skills that ship with a tool stay in that tool's own folder." \
    '<!-- link-skills:end -->'
}

# The instruction file link-skills may edit for a tool. Empty if there is none.
note_file() {
  case "$1" in
    claude) printf '%s' "$HOME/.claude/CLAUDE.md" ;;
    codex) printf '%s' "$HOME/.codex/AGENTS.md" ;;
    gemini | antigravity) printf '%s' "$HOME/.gemini/GEMINI.md" ;;
    *) ;;
  esac
}

# plan_note TOOL_NAME
# Prints the note line for one tool. Records files that need a change.
plan_note() {
  local name="$1" file line
  [ "$NOTE_ON" -eq 1 ] || return 0
  [ -n "$name" ] || return 0
  file=$(note_file "$name")
  if [ -z "$file" ]; then
    printf '  %-10s%s keeps global rules somewhere link-skills cannot edit. Paste this text there yourself:\n' \
      "note" "$(display_name "$name")"
    while IFS= read -r line; do
      if [ -n "$line" ]; then printf '  %s\n' "$line"; else printf '\n'; fi
    done <<NOTE_TEXT
$(note_block)
NOTE_TEXT
    return 0
  fi
  case "$SEEN" in
    *"|$file|"*) return 0 ;;
  esac
  SEEN="$SEEN$file|"
  if [ -L "$file" ] || { [ -e "$file" ] && { [ ! -f "$file" ] || [ ! -r "$file" ] || [ ! -w "$file" ]; }; }; then
    printf '  %-10s%s (not a regular file, left alone)\n' "note" "$file"
    N_CONFLICT=$((N_CONFLICT + 1))
  elif [ ! -e "$file" ]; then
    printf '  %-10s%s (will create it with the install rule)\n' "note" "$file"
    NOTE_FILES[N_NOTE]="$file"
    N_NOTE=$((N_NOTE + 1))
  elif grep -qF 'link-skills:start' "$file"; then
    [ "$CHANGES_ONLY" -eq 1 ] || printf '  %-10s%s (install rule already there)\n' "ok" "$file"
    N_OK=$((N_OK + 1))
  else
    printf '  %-10s%s (will add the install rule)\n' "note" "$file"
    NOTE_FILES[N_NOTE]="$file"
    N_NOTE=$((N_NOTE + 1))
  fi
}

# write_note FILE
# Creates the file, or appends to it. Never overwrites.
write_note() {
  local file="$1" last
  if [ ! -e "$file" ] && [ ! -L "$file" ]; then
    mkdir -p "$(dirname "$file")" || return 1
    (set -C; note_block > "$file")
    return
  fi
  { [ -f "$file" ] && [ ! -L "$file" ]; } || return 1
  if [ -s "$file" ]; then
    last=$(tail -c 1 "$file" | od -An -tx1 | tr -d ' \n')
    {
      [ "$last" = "0a" ] || printf '\n'
      printf '\n'
      note_block
    } >> "$file"
  else
    note_block >> "$file"
  fi
}

# plan_stale DIR
# Records the broken links in DIR that no skill in the hub accounted for.
plan_stale() {
  local p
  for p in "$1"/*; do
    only_allows "$(basename "$p")" || continue
    is_stale "$p" || continue
    case "$SEEN" in
      *"|$p|"*) continue ;;
    esac
    SEEN="$SEEN$p|"
    add_stale "$p"
  done
}

# Names of skills (folders holding a SKILL.md, not starting with a dot).
SK_NAMES=()
SK_FUTURE=()
SK_COUNT=0
FOUND_NAMES="|"

add_skill() {
  SK_NAMES[SK_COUNT]="$1"
  SK_FUTURE[SK_COUNT]="$2"
  SK_COUNT=$((SK_COUNT + 1))
  FOUND_NAMES="$FOUND_NAMES$1|"
}

printf 'Hub: %s' "$HUB"
[ -d "$HUB" ] || printf ' (will be created)'
printf '\n'

# Step 1: add skills from --from to the hub.
FROM_NAMES=()
FROM_COUNT=0
PLANNED_NAMES=()
PLANNED_PHYS=()
PLANNED_COUNT=0
if [ -n "$FROM" ]; then
  for p in "$FROM"/*; do
    [ -f "$p/SKILL.md" ] || continue
    n=$(basename "$p")
    only_allows "$n" || continue
    FROM_NAMES[FROM_COUNT]="$n"
    FROM_COUNT=$((FROM_COUNT + 1))
  done
  printf '\nAdd to hub from %s\n' "$FROM"
  if [ "$FROM_COUNT" -eq 0 ]; then
    printf '  (no skills found)\n'
  fi
  i=0
  while [ "$i" -lt "$FROM_COUNT" ]; do
    n="${FROM_NAMES[$i]}"
    before=$N_LINK
    plan_pair "$HUB/$n" "$FROM/$n"
    if [ "$N_LINK" -gt "$before" ]; then
      PLANNED_NAMES[PLANNED_COUNT]="$n"
      PLANNED_PHYS[PLANNED_COUNT]=$(phys_dir "$FROM/$n")
      PLANNED_COUNT=$((PLANNED_COUNT + 1))
    fi
    i=$((i + 1))
  done
fi

# Skills that will be in the hub: what is there now, plus what step 1 adds.
if [ -d "$HUB" ]; then
  for p in "$HUB"/*; do
    [ -f "$p/SKILL.md" ] || continue
    n=$(basename "$p")
    only_allows "$n" || continue
    add_skill "$n" ""
  done
fi
i=0
while [ "$i" -lt "$PLANNED_COUNT" ]; do
  add_skill "${PLANNED_NAMES[$i]}" "${PLANNED_PHYS[$i]}"
  i=$((i + 1))
done

for n in ${ONLY_LIST[@]+"${ONLY_LIST[@]}"}; do
  case "$FOUND_NAMES" in
    *"|$n|"*) ;;
    *) printf 'Note: no skill named %s was found.\n' "$n" ;;
  esac
done

# Step 2: link each hub skill into each tool folder.
if [ "$TOOL_COUNT" -eq 0 ]; then
  printf '\nNo AI tools found. Use --tool-dir DIR to link into a folder.\n'
else
  if [ "$SK_COUNT" -eq 0 ]; then
    printf '\nNo skills found in the hub, so there is nothing to link into the tools.\n'
  fi
  ti=0
  while [ "$ti" -lt "$TOOL_COUNT" ]; do
    tdir="${TOOL_DIRS_FINAL[$ti]}"
    # With no skills, only tools that have a note to show get a heading.
    if [ "$SK_COUNT" -eq 0 ] && [ ! -d "$tdir" ] && { [ "$NOTE_ON" -ne 1 ] || [ -z "${TOOL_IDS[$ti]}" ]; }; then
      ti=$((ti + 1))
      continue
    fi
    if [ -n "${TOOL_HEADS[$ti]}" ]; then
      printf '\n%s (%s)' "${TOOL_HEADS[$ti]}" "$tdir"
    else
      printf '\nFolder %s' "$tdir"
    fi
    direct=0
    if [ "${TOOL_IDS[$ti]}" = codex ] && [ "$HUB" = "$HOME/.agents/skills" ]; then
      direct=1
    fi
    [ -d "$tdir" ] || [ "$direct" -eq 1 ] || printf ' (folder will be created)'
    printf '\n'
    si=0
    if [ "$direct" -eq 1 ]; then
      printf '  %-10s%s reads the hub itself, so it needs no links\n' "direct" "$(display_name codex)"
      si=$SK_COUNT
    fi
    while [ "$si" -lt "$SK_COUNT" ]; do
      plan_pair "$tdir/${SK_NAMES[$si]}" "$HUB/${SK_NAMES[$si]}" "${SK_FUTURE[$si]}"
      si=$((si + 1))
    done
    plan_stale "$tdir"
    plan_note "${TOOL_IDS[$ti]}"
    ti=$((ti + 1))
  done
fi

if [ "$NOTE_ON" -eq 1 ] && [ "$AI_NONE" -eq 0 ]; then
  printf '\nSummary: %d to link, %d note(s) to add, %d ok, %d conflict(s), %d own copy(ies).\n' \
    "$N_LINK" "$N_NOTE" "$N_OK" "$N_CONFLICT" "$N_OWN"
else
  printf '\nSummary: %d to link, %d ok, %d conflict(s), %d own copy(ies).\n' \
    "$N_LINK" "$N_OK" "$N_CONFLICT" "$N_OWN"
fi
if [ "$N_STALE" -gt 0 ]; then
  if [ "$PRUNE" -eq 1 ]; then
    printf '%d broken link(s) to remove.\n' "$N_STALE"
  else
    printf '%d broken link(s) left in place. Run with --prune to remove them.\n' "$N_STALE"
  fi
fi
N_PRUNE=0
[ "$PRUNE" -eq 0 ] || N_PRUNE=$N_STALE
if [ $((N_CONFLICT + N_OWN)) -gt 0 ]; then
  printf 'Conflicts and own copies are left alone. Fix them by hand if you want them linked.\n'
fi

# ---------------------------------------------------------------- doing it

if [ "$DRY_RUN" -eq 1 ]; then
  printf 'Dry run. Nothing was changed.\n'
  exit 0
fi

if [ $((N_LINK + N_NOTE + N_PRUNE)) -eq 0 ]; then
  [ -d "$HUB" ] || mkdir -p "$HUB"
  printf 'Nothing to link.\n'
  exit 0
fi

if [ "$ASSUME_YES" -ne 1 ]; then
  if [ $((N_NOTE + N_PRUNE)) -eq 0 ]; then
    printf 'Create %d link(s)? [y/N] ' "$N_LINK"
  else
    printf 'Make %d change(s)? [y/N] ' $((N_LINK + N_NOTE + N_PRUNE))
  fi
  ANSWER=""
  if ! read -r ANSWER 2>/dev/null </dev/tty; then
    read -r ANSWER || true
  fi
  case "$ANSWER" in
    y | Y) ;;
    *)
      printf 'No changes made.\n'
      exit 0
      ;;
  esac
fi

[ -d "$HUB" ] || mkdir -p "$HUB"

REMOVED=0
i=0
while [ "$i" -lt "$N_PRUNE" ]; do
  dest="${STALE_LINKS[$i]}"
  if [ -L "$dest" ] && [ ! -e "$dest" ] && rm "$dest"; then
    REMOVED=$((REMOVED + 1))
  fi
  i=$((i + 1))
done
[ "$N_PRUNE" -eq 0 ] || printf 'Removed %d broken link(s).\n' "$REMOVED"

MADE=0
FAILED=0
i=0
while [ "$i" -lt "$N_LINK" ]; do
  dest="${LINK_DESTS[$i]}"
  target="${LINK_TARGETS[$i]}"
  if mkdir -p "$(dirname "$dest")" && ln -s "$target" "$dest"; then
    MADE=$((MADE + 1))
  else
    FAILED=$((FAILED + 1))
    printf 'Could not link %s\n' "$dest" >&2
  fi
  i=$((i + 1))
done

if [ "$N_LINK" -gt 0 ] || [ "$N_NOTE" -eq 0 ]; then
  printf 'Created %d link(s).\n' "$MADE"
else
  printf 'Nothing to link.\n'
fi

NOTES_DONE=0
NOTE_FAILED=0
i=0
while [ "$i" -lt "$N_NOTE" ]; do
  if write_note "${NOTE_FILES[$i]}"; then
    NOTES_DONE=$((NOTES_DONE + 1))
  else
    NOTE_FAILED=$((NOTE_FAILED + 1))
    printf 'Could not add the install rule to %s\n' "${NOTE_FILES[$i]}" >&2
  fi
  i=$((i + 1))
done
if [ "$N_NOTE" -gt 0 ]; then
  printf 'Added the install rule to %d instruction file(s).\n' "$NOTES_DONE"
fi
if [ "$FAILED" -gt 0 ]; then
  printf '%d link(s) failed.\n' "$FAILED" >&2
fi
if [ "$NOTE_FAILED" -gt 0 ]; then
  printf '%d note(s) failed.\n' "$NOTE_FAILED" >&2
fi
[ $((FAILED + NOTE_FAILED)) -eq 0 ] || exit 1
exit 0
