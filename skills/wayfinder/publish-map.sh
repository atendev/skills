#!/usr/bin/env sh
# Copies .plan/ changes from the latest commit or merge onto the wayfinder-maps branch and pushes it.
# Usage: publish-map.sh commit|merge   (run by the post-commit and post-merge hooks)
# Only the files the commit touched are copied, so an older branch cannot roll back the rest.
# A worktree with a wayfinder-no-publish file in its git directory never publishes.
set -eu

BRANCH=wayfinder-maps
REF="refs/heads/$BRANCH"
REMOTE_REF="refs/remotes/origin/$BRANCH"
[ -f "$(git rev-parse --git-dir)/wayfinder-no-publish" ] && exit 0
unset GIT_INDEX_FILE
cd "$(git rev-parse --show-toplevel)"
git rev-parse --verify -q HEAD:.plan >/dev/null || exit 0

COMMON="$(git rev-parse --git-common-dir)"
LOCK="$COMMON/wayfinder-publish.lock"
TMP="$(mktemp -d)"
EMPTY="$(git hash-object -t tree /dev/null)"

lock() {
  i=0
  until mkdir "$LOCK" 2>/dev/null; do
    [ -n "$(find "$LOCK" -maxdepth 0 -mmin +10 2>/dev/null)" ] && rmdir "$LOCK" 2>/dev/null
    i=$((i + 1))
    [ "$i" -lt 30 ] || return 1
    sleep 1
  done
}
unlock() { rmdir "$LOCK" 2>/dev/null || true; }
trap 'unlock; rm -rf "$TMP"' EXIT

# overlay PARENT FROM TO: commit onto PARENT the .plan files that differ between FROM and TO.
overlay() {
  parent="$1"
  rm -f "$TMP/index"
  [ -n "$parent" ] && GIT_INDEX_FILE="$TMP/index" git read-tree "$parent"
  git diff-tree -r --no-renames "$2" "$3" -- .plan |
    awk -F '\t' '{ split($1, m, " "); if (m[5] == "D") printf "0 %s\t%s\n", m[4], $2; else printf "%s %s\t%s\n", m[2], m[4], $2 }' |
    GIT_INDEX_FILE="$TMP/index" git update-index --index-info
  tree="$(GIT_INDEX_FILE="$TMP/index" git write-tree)"
  if [ -n "$parent" ] && [ "$tree" = "$(git rev-parse "$parent^{tree}")" ]; then
    git update-ref "$REF" "$parent"
    return 0
  fi
  new="$(git commit-tree "$tree" ${parent:+-p "$parent"} -m "plan: publish $(git rev-parse --short HEAD)")"
  git update-ref "$REF" "$new"
}

lock || { echo "wayfinder: publish skipped, $LOCK is held" >&2; exit 0; }
parent="$(git rev-parse --verify -q "$REF" || true)"
remote="$(git rev-parse --verify -q "$REMOTE_REF" || true)"
if [ -n "$remote" ] && { [ -z "$parent" ] || git merge-base --is-ancestor "$parent" "$remote"; }; then
  parent="$remote"
fi
if [ -z "$parent" ]; then
  from="$EMPTY"
elif [ "$1" = merge ]; then
  from=ORIG_HEAD
else
  from="$(git rev-parse --verify -q HEAD^ || echo "$EMPTY")"
fi
overlay "$parent" "$from" HEAD
unlock

git remote get-url origin >/dev/null 2>&1 || exit 0

push() {
  lock || return 0
  for _ in 1 2 3; do
    git push -q origin "$REF:$REF" && break
    git fetch -q origin "+$REF:$REMOTE_REF" || break
    mine="$(git rev-parse "$REF")"
    theirs="$(git rev-parse "$REMOTE_REF")"
    base="$(git merge-base "$mine" "$theirs" || echo "$EMPTY")"
    overlay "$theirs" "$base" "$mine"
  done
}

if [ -n "${WAYFINDER_SYNC:-}" ]; then
  push
else
  trap - EXIT
  (trap 'unlock; rm -rf "$TMP"' EXIT; push) </dev/null >/dev/null 2>&1 &
fi
