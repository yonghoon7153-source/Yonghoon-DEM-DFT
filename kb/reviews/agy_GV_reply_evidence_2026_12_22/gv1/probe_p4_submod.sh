#!/usr/bin/env bash
set -euo pipefail

# Dedicated clean test of 160000 submodule + weird filenames + missing blobs in partial clone
BASE=$(mktemp -d /tmp/gv_agy_probe_1/p4_submod_XXXXXX)
trap 'rm -rf "$BASE"' EXIT

B=claude/friendly-meitner-lldvar
WORK=$BASE/w
ORIGIN=$BASE/origin.git
SUB=$BASE/sub
mkdir -p "$SUB"
git init -q "$SUB"
echo "sub" > "$SUB/f.txt"
git -C "$SUB" add -A && git -C "$SUB" -c user.name=s -c user.email=s@example.invalid commit -q -m "sub"
SUB_SHA=$(git -C "$SUB" rev-parse HEAD)

mkdir -p "$WORK"
git init -q "$WORK"
git -C "$WORK" checkout -q -b "$B"
mkdir -p "$WORK/reports" "$WORK/weird" "$WORK/scripts" "$WORK/links"
echo "hangul" > "$WORK/reports/황화물 분해 부피.md"
echo "q" > "$WORK/weird/a\"b.txt"
echo "bs" > "$WORK/weird/a\\b.txt"
printf 'tab\n' > "$WORK/weird/a	b.txt"
printf '#!/bin/sh\necho ok\n' > "$WORK/scripts/run.sh"
chmod 755 "$WORK/scripts/run.sh"
ln -s "../scripts/run.sh" "$WORK/links/sym"
git -C "$WORK" add -A
git -C "$WORK" update-index --add --cacheinfo 160000,$SUB_SHA,submod_entry
git -C "$WORK" -c user.name=s -c user.email=s@example.invalid commit -q -m "base with submod"
T1=$(git -C "$WORK" rev-parse HEAD)

# Advance origin WITHOUT deleting submod_entry (keep submod_entry in index!)
mkdir -p "$WORK/extra"
echo "adv" > "$WORK/extra/new.txt"
git -C "$WORK" add extra/new.txt
git -C "$WORK" -c user.name=s -c user.email=s@example.invalid commit -q -m "advance keeping submod"
T2=$(git -C "$WORK" rev-parse HEAD)

git clone --bare -q "$WORK" "$ORIGIN"
git -C "$ORIGIN" config uploadpack.allowFilter true

echo "Origin T1 submod: $(git -C "$ORIGIN" ls-tree "$T1" -- submod_entry)"
echo "Origin T2 submod: $(git -C "$ORIGIN" ls-tree "$T2" -- submod_entry)"

# Test partial clone collect (--skip-worktree) on T1 AND push (read-tree + update-index --index-info + write-tree --missing-ok) on T2!
CLONE=$BASE/clone
git clone -q --filter=blob:none --no-checkout "file://$ORIGIN" "$CLONE"
WT=$BASE/wt
git -C "$CLONE" worktree add -q --no-checkout --detach "$WT" "$T1"
git -C "$WT" read-tree "$T1"
git -C "$WT" ls-files -z | git -C "$WT" update-index -z --skip-worktree --stdin
DST="db/raw/stage2/job_1"
mkdir -p "$WT/$DST"
echo "hello" > "$WT/$DST/done.txt"
git -C "$WT" add -f -- "$DST"
git -C "$WT" -c user.name=ibb -c user.email=ibb@localhost commit -q -m "collect"
C=$(git -C "$WT" rev-parse HEAD)
echo "After collect diff T1..C:"
git -C "$CLONE" diff-tree -r --no-renames --name-status "$T1" "$C"
echo "After collect C submod: $(git -C "$CLONE" ls-tree "$C" -- submod_entry)"

# Now simulate push rebuild on moved T2 using EXACT push block L761+L778 commands!
LT=$BASE/lt
IDX=$BASE/idx
git -C "$CLONE" ls-tree -r --full-tree "$C" -- "$DST" > "$LT"
GIT_INDEX_FILE="$IDX" git -C "$CLONE" read-tree "$T2"
GIT_INDEX_FILE="$IDX" git -C "$CLONE" update-index --index-info < "$LT"
TR=$(GIT_INDEX_FILE="$IDX" git -C "$CLONE" write-tree --missing-ok)
PS=$(printf 'collect\n' | env GIT_AUTHOR_NAME=ibb GIT_AUTHOR_EMAIL=ibb@localhost GIT_COMMITTER_NAME=ibb GIT_COMMITTER_EMAIL=ibb@localhost git -C "$CLONE" commit-tree "$TR" -p "$T2")
echo "After push rebuild diff T2..PS:"
git -C "$CLONE" diff-tree -r --no-renames --name-status "$T2" "$PS"
echo "After push rebuild PS submod: $(git -C "$CLONE" ls-tree "$PS" -- submod_entry)"
echo "After push rebuild PS weird/reports:"
git -C "$CLONE" ls-tree -r "$PS" -- weird/ reports/ scripts/ links/

# ALSO test: what if core.quotepath=true (default) AND a file inside DST has Hangul or quotes (before GV or in old commit) -> what does ls-tree > lt + update-index --index-info do?
DST_Q="db/raw/stage2/job_q"
mkdir -p "$WT/$DST_Q"
echo "hangul_in_dst" > "$WT/$DST_Q/한글.txt"
git -C "$WT" add -f -- "$DST_Q"
git -C "$WT" -c user.name=ibb -c user.email=ibb@localhost commit -q -m "collect_q"
CQ=$(git -C "$WT" rev-parse HEAD)
git -C "$CLONE" ls-tree -r --full-tree "$CQ" -- "$DST_Q" > "$BASE/lt_q"
echo "ls-tree quoted output for Hangul in DST:"
cat "$BASE/lt_q"
IDX2=$BASE/idx2
GIT_INDEX_FILE="$IDX2" git -C "$CLONE" read-tree "$T2"
GIT_INDEX_FILE="$IDX2" git -C "$CLONE" update-index --index-info < "$BASE/lt_q"
TR2=$(GIT_INDEX_FILE="$IDX2" git -C "$CLONE" write-tree --missing-ok)
echo "write-tree after update-index with quoted Hangul path:"
git -C "$CLONE" ls-tree -r -z "$TR2" -- "$DST_Q" | tr '\0' '\n'
