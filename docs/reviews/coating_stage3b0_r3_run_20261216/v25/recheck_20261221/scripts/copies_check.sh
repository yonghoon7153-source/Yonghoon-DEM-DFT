#!/bin/bash
# Recheck 12-21: every file of a copy (no __pycache__) = the git blob of the same path at the given commit.
# usage (from the work-tree root): bash <this file> <copy dir> <commit>
set -u
C="$1"; REV="$2"
git ls-tree -r "$REV" > "${TMPDIR:-/tmp}/lstree_$$.txt"
n=0; same=0; miss=0
while IFS= read -r -d '' f; do
  rel="${f#$C/}"; n=$((n+1))
  b=$(awk -v p="$rel" -F'\t' '$2==p {split($1,a," "); print a[3]; exit}' "${TMPDIR:-/tmp}/lstree_$$.txt")
  if [ -z "$b" ]; then miss=$((miss+1)); echo "NOT_IN_COMMIT $rel"; continue; fi
  h=$(git hash-object "$f")
  if [ "$h" = "$b" ]; then same=$((same+1)); else echo "DIFF $rel"; fi
done < <(find "$C" -type f -not -path '*/__pycache__/*' -print0)
rm -f "${TMPDIR:-/tmp}/lstree_$$.txt"
echo "# $REV: files $n · same blob $same · not in commit $miss"
