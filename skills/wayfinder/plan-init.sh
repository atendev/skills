#!/usr/bin/env sh
# Sets up .plan/ in the current project locally. Pass --publish to install publishing hooks.
# Safe to run again. It updates an outdated .plan/README.md and nothing else in .plan/.
set -eu

case ${1:-} in
  ""|--publish) ;;
  *) echo "usage: plan-init.sh [--publish]" >&2; exit 2 ;;
esac

SKILL="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$ROOT"
RULES=.plan/README.md
MARKER="$(grep -m1 'wayfinder-rules:' "$SKILL/plan-template/README.md")"

mkdir -p .plan/maps
if [ ! -e "$RULES" ]; then
  cp "$SKILL/plan-template/README.md" "$RULES"
  echo "wrote   $RULES"
elif grep -qF -- "$MARKER" "$RULES"; then
  :
else
  # Only replace unmodified copies of the v2 through v4 templates.
  case "$(cksum < "$RULES")" in
    "2697024598 2670"|"3811017156 2040"|"2076539169 2664"|"2543207471 2703"|"2544419562 3089")
      cp "$SKILL/plan-template/README.md" "$RULES"
      echo "updated $RULES"
      ;;
    *) echo "kept    $RULES (custom rules; compare it with $SKILL/plan-template/README.md)" ;;
  esac
fi

[ "${1:-}" = --publish ] || exit 0
git rev-parse --git-dir >/dev/null 2>&1 || exit 0

case "$SKILL" in
  "$HOME"/*) SCRIPT="\$HOME/${SKILL#"$HOME"/}/publish-map.sh" ;;
  *) SCRIPT="$SKILL/publish-map.sh" ;;
esac

for pair in post-commit:commit post-merge:merge; do
  name="${pair%:*}"
  line="[ -f \"$SCRIPT\" ] && sh \"$SCRIPT\" ${pair#*:} || true"
  hook="$(git rev-parse --git-path "hooks/$name")"
  if [ -f "$hook" ] && grep -qF "publish-map.sh" "$hook"; then
    continue
  fi
  if [ -n "$(git config core.hooksPath || true)" ] || { [ -f "$hook" ] && ! head -n 1 "$hook" | grep -qE '^#!.*[ /](ba|z|da)?sh'; }; then
    echo "manual  add this line to the project's $name hook: $line"
    continue
  fi
  mkdir -p "$(dirname "$hook")"
  [ -f "$hook" ] || printf '#!/bin/sh\n' > "$hook"
  # Goes right after the shebang so an early exit in an existing hook cannot skip it.
  rest="$(awk -v line="$line" 'NR == 1 { print; print line; next } 1' "$hook")"
  printf '%s\n' "$rest" > "$hook"
  chmod +x "$hook"
  echo "wrote   $name hook"
done
