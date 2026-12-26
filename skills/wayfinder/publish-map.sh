#!/usr/bin/env sh
# Copies .plan/ changes from the latest commit or merge onto the wayfinder-maps branch and pushes it.
# Usage: publish-map.sh commit|merge   (run by the post-commit and post-merge hooks)
# Each file the commit touched is three-way merged into the published copy, so an older branch
# adds its own change without rolling back newer ones.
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
  LOCKED=1
}
unlock() {
  [ -z "${LOCKED:-}" ] || rmdir "$LOCK" 2>/dev/null || true
  LOCKED=
}
trap 'unlock; rm -rf "$TMP"' EXIT

# blob TREEISH PATH OUT: write the file's content, or nothing when it does not exist there.
blob() { git cat-file blob "$1:$2" > "$3" 2>/dev/null || : > "$3"; }

# merged PARENT FROM TO PATH: the published file with the FROM to TO change applied; prints its sha.
merged() {
  blob "$1" "$4" "$TMP/published"
  blob "$2" "$4" "$TMP/base"
  blob "$3" "$4" "$TMP/new"
  case "$4" in
    */map.md) side=--union ;;
    *) side=--theirs ;;
  esac
  if git merge-file -q "$side" "$TMP/published" "$TMP/base" "$TMP/new" 2>/dev/null; then
    [ "$side" = --union ] && awk '!(/^- \[/ && seen[$0]++)' "$TMP/published" > "$TMP/new" && cp "$TMP/new" "$TMP/published"
    git hash-object -w "$TMP/published"
  else
    git rev-parse "$3:$4"
  fi
}

# overlay PARENT FROM TO: commit onto PARENT what changed in .plan between FROM and TO.
overlay() {
  parent="$1"
  rm -f "$TMP/index"
  [ -n "$parent" ] && GIT_INDEX_FILE="$TMP/index" git read-tree "$parent"
  git -c core.quotePath=false diff-tree -r --no-renames "$2" "$3" -- .plan > "$TMP/changes"
  tab="$(printf '\t')"
  while IFS="$tab" read -r meta path; do
    set -f
    set -- "$1" "$2" "$3" $meta
    set +f
    mode="$5" sha="$7" status="$8"
    if [ "$status" = D ]; then
      printf '0 %s\t%s\n' "$sha" "$path"
    else
      [ -n "$parent" ] && git cat-file -e "$parent:$path" 2>/dev/null && sha="$(merged "$parent" "$2" "$3" "$path")"
      printf '%s %s\t%s\n' "$mode" "$sha" "$path"
    fi
  done < "$TMP/changes" > "$TMP/entries"
  GIT_INDEX_FILE="$TMP/index" git update-index --index-info < "$TMP/entries"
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
