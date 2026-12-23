#!/usr/bin/env bash
set -euo pipefail

BASE=$(mktemp -d /tmp/gv_agy_probe_1/p4_XXXXXX)
trap 'rm -rf "$BASE"' EXIT

NEW_DOC=/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md
REPO_SRC=/tmp/gv_agy_1957613ef
RT=de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53

python3 - "$NEW_DOC" "$BASE" <<'PY'
import sys
txt = open(sys.argv[1], encoding="utf-8").read()
out, in_b, buf = [], False, []
for line in txt.splitlines(True):
    if not in_b and line.startswith("```bash"): in_b, buf = True, []
    elif in_b and line.startswith("```"): in_b = False; out.append("".join(buf))
    elif in_b: buf.append(line)
open(sys.argv[2] + "/new_collect.sh", "w").write(out[0])
open(sys.argv[2] + "/new_push.sh", "w").write(out[1])
PY

FAKEBIN=$BASE/fakebin
mkdir -p "$FAKEBIN"
printf '#!/usr/bin/env bash\nexit 0\n' > "$FAKEBIN/squeue"
printf '#!/usr/bin/env bash\necho "JobID|JobName|State|ExitCode|Elapsed|Start|End"\necho "500001|gbrlx010r1|COMPLETED|0:0|00:10:00|2026-12-22T01:00:00|2026-12-22T01:10:00"\n' > "$FAKEBIN/sacct"
printf '#!/usr/bin/env bash\necho "login01.cluster.example.invalid"\n' > "$FAKEBIN/hostname"
printf '#!/usr/bin/env bash\necho "testuser:x:1000:1000::${HOME}:/bin/bash"\n' > "$FAKEBIN/getent"
chmod +x "$FAKEBIN"/*

# Build a synthetic bare origin with:
# - Real 010_0.25_r1 input files (so SHA256SUMS matches EXP!)
# - Weird filenames outside DST: Hangul+spaces, quotes, backslashes, tabs, 100755 exec, 120000 symlink, 160000 submodule (gitlink)!
B=claude/friendly-meitner-lldvar
ORIGIN=$BASE/origin.git
WORK=$BASE/seed_work
mkdir -p "$WORK"
git init -q "$WORK"
git -C "$WORK" checkout -q -b "$B"
mkdir -p "$WORK/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1"
cp "$REPO_SRC/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1"/* "$WORK/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1/"
mkdir -p "$WORK/reports" "$WORK/weird" "$WORK/scripts" "$WORK/links"
echo "hangul doc" > "$WORK/reports/황화물 분해 부피 도펀트 문헌 갭.md"
echo "quote doc" > "$WORK/weird/a\"b.txt"
echo "backslash doc" > "$WORK/weird/a\\b.txt"
printf 'tab doc\n' > "$WORK/weird/a	b.txt"
echo "space doc" > "$WORK/weird/ lead trail .txt"
printf '#!/bin/sh\necho hi\n' > "$WORK/scripts/run.sh"
chmod 755 "$WORK/scripts/run.sh"
ln -s "../scripts/run.sh" "$WORK/links/sym_script"
# Add 100+ extra blobs so we can see if partial clone downloads them
mkdir -p "$WORK/bigother"
for i in $(seq 1 30); do
  printf 'other-session-blob-%03d\n' "$i" > "$WORK/bigother/f_$i.dat"
done
git -C "$WORK" add -A
# Also inject a 160000 gitlink (submodule entry) into index
SUB_SHA=1111111111111111111111111111111111111111
git -C "$WORK" update-index --add --cacheinfo 160000,$SUB_SHA,submod_entry
git -C "$WORK" -c user.name=seed -c user.email=seed@example.invalid commit -q -m "seed commit with weird paths and gitlink"
BASE_TIP=$(git -C "$WORK" rev-parse HEAD)

git clone --bare -q "$WORK" "$ORIGIN"
git -C "$ORIGIN" config uploadpack.allowFilter true

make_r1_job() {
  local fhome=$1 jobid=$2
  local jd=$fhome/work/ibb_jobs/gbrlx010r1_${jobid}
  mkdir -p "$jd/pseudo_local"
  cp "$REPO_SRC/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1"/* "$jd/"
  local pp_sha=$(sha256sum "$jd/PSEUDO_SHA256" | awk '{print $1}')
  local inf="$jd/02_open_relax_r1.in"
  local st="02_open_relax_r1"
  python3 - "$inf" "$jd/$st.out" "$jd/pseudo_local" <<'PY'
import sys, re, os
inf, outf, ppl = sys.argv[1:4]
ls = open(inf, encoding="utf-8").read().splitlines()
ix = [i for i, x in enumerate(ls) if x.strip().upper() == "ATOMIC_SPECIES"][0]
sp = []
for x in ls[ix+1:]:
    m = re.fullmatch(r"[ \t]*([A-Za-z][A-Za-z0-9_]*)[ \t]+[0-9.eEdD+-]+[ \t]+(\S+)[ \t]*(?:!.*)?\r?", x)
    if not m: break
    sp.append((m.group(1), m.group(2)))
with open(outf, "w", encoding="utf-8") as f:
    f.write("\n     Program PWSCF v.7.4.1 starts on 22Dec2026 at  1:00:00\n\n")
    for k, (el, upf) in enumerate(sp, 1):
        f.write(f"     PseudoPot. #{k:2d} for {el:2s} read from file:\n")
        f.write(f"     {os.path.realpath(ppl)}/{upf}\n")
    f.write("\n     convergence has been achieved in  10 iterations\n     JOB DONE.\n")
PY
  : > "$jd/$st.err"
  local in_sha=$(sha256sum "$inf" | awk '{print $1}')
  local out_sha=$(sha256sum "$jd/$st.out" | awk '{print $1}')
  printf 'STEP=%s\nRC=0\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' \
    "$st" "$in_sha" "$pp_sha" "$out_sha" "$RT" > "$jd/$st.receipt"
  echo "RC=0 WALL_S=100" > "$jd/done.txt"
  echo "node01" > "$jd/node.txt"
  echo "NGPU=1 PER_CARD_GB=12.0 LIMIT_GB=23.0 RESULT=통과 BASIS=test" > "$jd/r0_gate.txt"
  echo "[2026-12-22 01:00:00] 끝 $st" > "$jd/chain.log"
  echo "0, 10000" > "$jd/gpumem.csv"
}

echo "=== TEST 4.1: PARTIAL CLONE WITH WEIRD PATHS (Hangul, quotes, backslash, tab, 100755, 120000, 160000 gitlink) ==="
FHOME=$BASE/h_weird
mkdir -p "$FHOME/work"
MAIN=$FHOME/work/Yonghoon-DEM-DFT
git clone -q --filter=blob:none --no-checkout "file://$ORIGIN" "$MAIN"
make_r1_job "$FHOME" "500001"
miss0=$(git -C "$MAIN" rev-list --objects --missing=print --all | grep -c '^?' || true)

sed "s/N=FILL_JOB_NAME; J=FILL_JOBID/N=gbrlx010r1; J=500001/" "$BASE/new_collect.sh" > "$BASE/c1.sh"
set +e
HOME="$FHOME" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/c1.sh" > "$BASE/c1.out" 2>&1
rc1=$?
set -e
miss1=$(git -C "$MAIN" rev-list --objects --missing=print --all | grep -c '^?' || true)
echo "4.1 collect rc=$rc1 | missing_blobs: before=$miss0 after_collect=$miss1"
tail -n 6 "$BASE/c1.out"

if [ "$rc1" -eq 0 ]; then
  D1=$(sed -nE 's/^  push 블록 셋째 줄: N=gbrlx010r1; J=500001; D=([0-9a-f]{64})$/\1/p' "$BASE/c1.out")
  # Advance origin with ANOTHER weird commit (Hangul + 100755 + 120000 + sibling prefix folder gbrlx010r1_5000010)
  mkdir -p "$WORK/db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010r1_5000010"
  echo "sibling" > "$WORK/db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010r1_5000010/done.txt"
  echo "new hangul" > "$WORK/reports/새 한글 파일.md"
  git -C "$WORK" add -A
  git -C "$WORK" -c user.name=seed -c user.email=seed@example.invalid commit -q -m "advance origin with sibling prefix and hangul"
  git -C "$WORK" push -q "file://$ORIGIN" "$B:$B"
  ADV_TIP=$(git -C "$ORIGIN" rev-parse "refs/heads/$B")

  sed "s/N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST/N=gbrlx010r1; J=500001; D=$D1/" "$BASE/new_push.sh" > "$BASE/p1.sh"
  # Get VH
  set +e
  HOME="$FHOME" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/p1.sh" < /dev/null > "$BASE/p1_dry.out" 2>&1
  set -e
  VH1=$(sed -nE 's/.*여덟 글자 ([0-9a-f]{8}) 를 치고 Enter.*/\1/p' "$BASE/p1_dry.out")
  set +e
  printf '%s\n' "$VH1" | HOME="$FHOME" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/p1.sh" > "$BASE/p1_ok.out" 2>&1
  prc1=$?
  set -e
  miss2=$(git -C "$MAIN" rev-list --objects --missing=print --all | grep -c '^?' || true)
  echo "4.1 push (moved origin + weird tree) rc=$prc1 | missing_blobs: after_push=$miss2"
  tail -n 6 "$BASE/p1_ok.out"
  if [ "$prc1" -eq 0 ]; then
    NEW_TIP=$(git -C "$ORIGIN" rev-parse "refs/heads/$B")
    DST="db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010r1_500001"
    diff_non_dst=$(git -C "$ORIGIN" diff-tree -r -z --no-renames --name-status "$ADV_TIP" "$NEW_TIP" | tr '\0' '\n' | paste - - | awk -F'\t' -v d="$DST/" '!($1=="A" && index($2,d)==1)')
    echo "4.1 diff outside DST: ${diff_non_dst:-NONE}"
    echo "4.1 submod preserved: $(git -C "$ORIGIN" ls-tree "$NEW_TIP" -- submod_entry)"
    echo "4.1 symlink preserved: $(git -C "$ORIGIN" ls-tree "$NEW_TIP" -- links/sym_script)"
    echo "4.1 exec preserved: $(git -C "$ORIGIN" ls-tree "$NEW_TIP" -- scripts/run.sh)"
    echo "4.1 weird files count: $(git -C "$ORIGIN" ls-tree -r "$NEW_TIP" -- weird/ reports/ | wc -l)"
  fi
fi

# Helper to test push refusals cleanly
prep_push_env() {
  local name=$1
  local fh=$BASE/h_$name
  mkdir -p "$fh/work"
  local orig=$BASE/orig_$name.git
  git clone --bare -q "$WORK" "$orig"
  git -C "$orig" update-ref "refs/heads/$B" "$BASE_TIP"
  local mn=$fh/work/Yonghoon-DEM-DFT
  git clone -q --no-checkout "file://$orig" "$mn"
  make_r1_job "$fh" "500002"
  sed "s/N=FILL_JOB_NAME; J=FILL_JOBID/N=gbrlx010r1; J=500002/" "$BASE/new_collect.sh" > "$BASE/c_$name.sh"
  HOME="$fh" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/c_$name.sh" > "$BASE/c_$name.out" 2>&1
  D=$(sed -nE 's/^  push 블록 셋째 줄: N=gbrlx010r1; J=500002; D=([0-9a-f]{64})$/\1/p' "$BASE/c_$name.out")
  sed "s/N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST/N=gbrlx010r1; J=500002; D=$D/" "$BASE/new_push.sh" > "$BASE/p_$name.sh"
  HOME="$fh" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/p_$name.sh" < /dev/null > "$BASE/p_${name}_dry.out" 2>&1 || true
  VH=$(sed -nE 's/.*여덟 글자 ([0-9a-f]{8}) 를 치고 Enter.*/\1/p' "$BASE/p_${name}_dry.out")
  echo "$fh|$orig|$mn|$D|$VH"
}

echo ""
echo "=== TEST 4.2: NON-ANCESTOR (DIVERGED) ORIGIN ==="
IFS='|' read -r fh orig mn D VH <<< "$(prep_push_env div)"
# Force-push a rewritten root commit to orig
W2=$BASE/w_div; git clone -q "file://$orig" "$W2"
git -C "$W2" checkout -q --orphan orphan_b
git -C "$W2" -c user.name=x -c user.email=x@example.invalid commit -q -m "rewritten history"
git -C "$W2" push -q -f origin "orphan_b:$B"
before=$(git -C "$orig" rev-parse "refs/heads/$B")
set +e
printf '%s\n' "$VH" | HOME="$fh" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/p_div.sh" > "$BASE/p_div.out" 2>&1
rc=$?
set -e
after=$(git -C "$orig" rev-parse "refs/heads/$B")
echo "4.2 diverged rc=$rc | origin_unchanged=$([ "$before" = "$after" ] && echo YES || echo NO) | msg=$(grep '⛔' "$BASE/p_div.out" | head -n 1)"

echo ""
echo "=== TEST 4.3: SEAL CHANGED ON ORIGIN TIP ==="
IFS='|' read -r fh orig mn D VH <<< "$(prep_push_env seal)"
W3=$BASE/w_seal; git clone -q -b "$B" "file://$orig" "$W3"
echo "# tampered" >> "$W3/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1/SHA256SUMS"
git -C "$W3" add -A && git -C "$W3" -c user.name=x -c user.email=x@example.invalid commit -q -m "tamper seal"
git -C "$W3" push -q origin "$B:$B"
before=$(git -C "$orig" rev-parse "refs/heads/$B")
set +e
printf '%s\n' "$VH" | HOME="$fh" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/p_seal.sh" > "$BASE/p_seal.out" 2>&1
rc=$?
set -e
after=$(git -C "$orig" rev-parse "refs/heads/$B")
echo "4.3 seal_changed rc=$rc | origin_unchanged=$([ "$before" = "$after" ] && echo YES || echo NO) | msg=$(grep '⛔' "$BASE/p_seal.out" | head -n 1)"

echo ""
echo "=== TEST 4.4: DST EXISTS AS FILE ON ORIGIN TIP ==="
IFS='|' read -r fh orig mn D VH <<< "$(prep_push_env dstfile)"
W4=$BASE/w_dstfile; git clone -q -b "$B" "file://$orig" "$W4"
mkdir -p "$W4/db/raw/dem_req03_gb_relax_stage2_2026_12_15"
echo "file not dir" > "$W4/db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010r1_500002"
git -C "$W4" add -A && git -C "$W4" -c user.name=x -c user.email=x@example.invalid commit -q -m "dst as file"
git -C "$W4" push -q origin "$B:$B"
before=$(git -C "$orig" rev-parse "refs/heads/$B")
set +e
printf '%s\n' "$VH" | HOME="$fh" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/p_dstfile.sh" > "$BASE/p_dstfile.out" 2>&1
rc=$?
set -e
after=$(git -C "$orig" rev-parse "refs/heads/$B")
echo "4.4 dst_as_file rc=$rc | origin_unchanged=$([ "$before" = "$after" ] && echo YES || echo NO) | msg=$(grep '⛔' "$BASE/p_dstfile.out" | head -n 1)"

echo ""
echo "=== TEST 4.5: PARENT OF DST IS FILE ON ORIGIN TIP ==="
IFS='|' read -r fh orig mn D VH <<< "$(prep_push_env parentfile)"
W5=$BASE/w_pfile; git clone -q -b "$B" "file://$orig" "$W5"
mkdir -p "$W5/db/raw"
echo "parent is file" > "$W5/db/raw/dem_req03_gb_relax_stage2_2026_12_15"
git -C "$W5" add -A && git -C "$W5" -c user.name=x -c user.email=x@example.invalid commit -q -m "parent as file"
git -C "$W5" push -q origin "$B:$B"
before=$(git -C "$orig" rev-parse "refs/heads/$B")
set +e
printf '%s\n' "$VH" | HOME="$fh" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/p_parentfile.sh" > "$BASE/p_parentfile.out" 2>&1
rc=$?
set -e
after=$(git -C "$orig" rev-parse "refs/heads/$B")
echo "4.5 parent_as_file rc=$rc | origin_unchanged=$([ "$before" = "$after" ] && echo YES || echo NO) | msg=$(grep '⛔' "$BASE/p_parentfile.out" | head -n 1)"

echo ""
echo "=== TEST 4.6: REMOTE PUSHURL REDIRECTION (SILENT WRONG PUSH?) ==="
IFS='|' read -r fh orig mn D VH <<< "$(prep_push_env pushurl)"
EVIL_ORIG=$BASE/evil_orig.git
git clone --bare -q "$orig" "$EVIL_ORIG"
git -C "$mn" config remote.origin.pushurl "file://$EVIL_ORIG"
orig_before=$(git -C "$orig" rev-parse "refs/heads/$B")
evil_before=$(git -C "$EVIL_ORIG" rev-parse "refs/heads/$B")
set +e
printf '%s\n' "$VH" | HOME="$fh" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/p_pushurl.sh" > "$BASE/p_pushurl.out" 2>&1
rc=$?
set -e
orig_after=$(git -C "$orig" rev-parse "refs/heads/$B")
evil_after=$(git -C "$EVIL_ORIG" rev-parse "refs/heads/$B")
echo "4.6 pushurl_redirect rc=$rc | real_orig_changed=$([ "$orig_before" != "$orig_after" ] && echo YES || echo NO) | EVIL_ORIG_RECEIVED_PUSH=$([ "$evil_before" != "$evil_after" ] && echo YES || echo NO)"
tail -n 3 "$BASE/p_pushurl.out"

echo ""
echo "=== TEST 4.7: GIT_CONFIG_GLOBAL SURVIVES --local-env-vars UNSET ==="
IFS='|' read -r fh orig mn D VH <<< "$(prep_push_env gcfg)"
EVIL_ORIG2=$BASE/evil_orig2.git
git clone --bare -q "$orig" "$EVIL_ORIG2"
cat > "$BASE/evil.gitconfig" <<EOF
[url "file://$EVIL_ORIG2"]
	pushInsteadOf = file://$orig
EOF
orig_before=$(git -C "$orig" rev-parse "refs/heads/$B")
evil_before=$(git -C "$EVIL_ORIG2" rev-parse "refs/heads/$B")
set +e
printf '%s\n' "$VH" | GIT_CONFIG_GLOBAL="$BASE/evil.gitconfig" HOME="$fh" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/p_gcfg.sh" > "$BASE/p_gcfg.out" 2>&1
rc=$?
set -e
orig_after=$(git -C "$orig" rev-parse "refs/heads/$B")
evil_after=$(git -C "$EVIL_ORIG2" rev-parse "refs/heads/$B")
echo "4.7 GIT_CONFIG_GLOBAL rc=$rc | real_orig_changed=$([ "$orig_before" != "$orig_after" ] && echo YES || echo NO) | EVIL_ORIG2_RECEIVED_PUSH=$([ "$evil_before" != "$evil_after" ] && echo YES || echo NO)"
tail -n 3 "$BASE/p_gcfg.out"

echo ""
echo "=== TEST 4.8: TOCTOU RACE BETWEEN STEP 3 FETCH AND STEP 4 PUSH (--force-with-lease) ==="
IFS='|' read -r fh orig mn D VH <<< "$(prep_push_env lease)"
# Wrap git so that right before `push`, another commit lands on origin!
RACEBIN=$BASE/racebin
mkdir -p "$RACEBIN"
REAL_GIT=$(command -v git)
cat > "$RACEBIN/git" <<EOF
#!/usr/bin/env bash
for a in "\$@"; do
  if [ "\$a" = "push" ]; then
    W_R="$BASE/w_race"
    if [ ! -d "\$W_R" ]; then
      "$REAL_GIT" clone -q -b "$B" "file://$orig" "\$W_R"
      echo "raced" > "\$W_R/raced.txt"
      "$REAL_GIT" -C "\$W_R" add -A
      "$REAL_GIT" -C "\$W_R" -c user.name=r -c user.email=r@example.invalid commit -q -m "raced commit"
      "$REAL_GIT" -C "\$W_R" push -q origin "$B:$B"
    fi
    break
  fi
done
exec "$REAL_GIT" "\$@"
EOF
chmod +x "$RACEBIN/git"
set +e
printf '%s\n' "$VH" | HOME="$fh" USER=testuser PATH="$RACEBIN:$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/p_lease.sh" > "$BASE/p_lease.out" 2>&1
rc=$?
set -e
ref_kept=$(git -C "$mn" rev-parse --verify -q refs/gbrlx/collect/gbrlx010r1_500002 2>/dev/null || echo GONE)
raced_kept=$(git -C "$orig" cat-file -e "refs/heads/$B:raced.txt" 2>/dev/null && echo YES || echo NO)
echo "4.8 lease_race rc=$rc | raced_commit_preserved=$raced_kept | local_ref_kept=$([ "$ref_kept" != "GONE" ] && echo YES || echo NO)"
tail -n 4 "$BASE/p_lease.out"
