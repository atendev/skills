#!/usr/bin/env sh
# Sets up .plan/ in the current project and installs the hooks that publish it.
# Safe to run again. It updates an outdated .plan/README.md and nothing else in .plan/.
set -eu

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
elif [ "$(head -n 1 "$RULES")" = "# Plan layout" ]; then
  cp "$SKILL/plan-template/README.md" "$RULES"
  echo "updated $RULES"
else
  echo "kept    $RULES (not from the template; compare it with $SKILL/plan-template/README.md)"
fi

git rev-parse --git-dir >/dev/null 2>&1 || exit 0

if ! grep -qxF ".agent-state.md" .gitignore 2>/dev/null; then
  [ -s .gitignore ] && [ -n "$(tail -c 1 .gitignore)" ] && echo >> .gitignore
  echo ".agent-state.md" >> .gitignore
  echo "wrote   .gitignore entry for .agent-state.md"
fi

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
