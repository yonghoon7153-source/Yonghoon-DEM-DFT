#!/usr/bin/env bash
set -euo pipefail

BASE=$(mktemp -d /tmp/gv_agy_probe_1/p3_XXXXXX)
trap 'rm -rf "$BASE"' EXIT

OLD_DOC=/tmp/gv_agy_old_39c993af3/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md
NEW_DOC=/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md
REPO_SRC=/tmp/gv_agy_1957613ef
RT=de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53

# Extract blocks cleanly using python
python3 - "$OLD_DOC" "$NEW_DOC" "$BASE" <<'PY'
import sys, re, hashlib

def get_blocks(path):
    txt = open(path, encoding="utf-8").read()
    out = []
    in_b, buf = False, []
    for line in txt.splitlines(True):
        if not in_b and line.startswith("```bash"):
            in_b, buf = True, []
        elif in_b and line.startswith("```"):
            in_b = False
            out.append("".join(buf))
        elif in_b:
            buf.append(line)
    return out

old_b = get_blocks(sys.argv[1])
new_b = get_blocks(sys.argv[2])
h_old = hashlib.sha256(old_b[0].encode()).hexdigest()[:16]
h_new_col = hashlib.sha256(new_b[0].encode()).hexdigest()[:16]
h_new_push = hashlib.sha256(new_b[1].encode()).hexdigest()[:16]
print(f"Extracted: old_collect={h_old}, new_collect={h_new_col}, new_push={h_new_push}")
assert h_old == "b940f561ac8b974b", h_old
assert h_new_col == "31e07e2d44790a0e", h_new_col
assert h_new_push == "f8f44d03466603b7", h_new_push
open(sys.argv[3] + "/old_collect.sh", "w").write(old_b[0])
open(sys.argv[3] + "/new_collect.sh", "w").write(new_b[0])
open(sys.argv[3] + "/new_push.sh", "w").write(new_b[1])
PY

# Create fake bin with squeue, sacct, hostname, getent
FAKEBIN=$BASE/fakebin
mkdir -p "$FAKEBIN"
cat > "$FAKEBIN/squeue" <<'EOF'
#!/usr/bin/env bash
exit 0
EOF
cat > "$FAKEBIN/sacct" <<'EOF'
#!/usr/bin/env bash
echo "JobID|JobName|State|ExitCode|Elapsed|Start|End"
echo "412183|gbrlx111|COMPLETED|0:0|01:23:45|2026-12-22T01:00:00|2026-12-22T02:23:45"
EOF
cat > "$FAKEBIN/hostname" <<'EOF'
#!/usr/bin/env bash
echo "login01.cluster.example.invalid"
EOF
cat > "$FAKEBIN/getent" <<'EOF'
#!/usr/bin/env bash
echo "testuser:x:1000:1000::${HOME}:/bin/bash"
EOF
chmod +x "$FAKEBIN"/*

# Build a realistic bare origin repo containing BOTH:
#   claude/evac-2026-12-16 at real commit 220390aeb
#   claude/friendly-meitner-lldvar at real commit 1957613ef (which has 220390aeb as ancestor, plus Hangul files, 100755 scripts, etc.)
ORIGIN=$BASE/origin.git
git clone --bare -q "$REPO_SRC" "$ORIGIN"
git -C "$ORIGIN" update-ref refs/heads/claude/evac-2026-12-16 220390aeb
git -C "$ORIGIN" update-ref refs/heads/claude/friendly-meitner-lldvar 1957613ef
git -C "$ORIGIN" config uploadpack.allowFilter true

echo "Origin setup: evac=$(git -C "$ORIGIN" rev-parse --short refs/heads/claude/evac-2026-12-16), friendly=$(git -C "$ORIGIN" rev-parse --short refs/heads/claude/friendly-meitner-lldvar)"

# Helper to populate a realistic job directory
make_job() {
  local fhome=$1 jobname=$2 jobid=$3 in_rel=$4 mode=$5
  local jd=$fhome/work/ibb_jobs/${jobname}_${jobid}
  mkdir -p "$jd/pseudo_local"
  cp "$REPO_SRC/$in_rel"/* "$jd/"
  # Parse PSEUDO_SHA256 and create matching dummy UPF files? Wait: PSEUDO_SHA256 has real sha256s;
  # we don't need real UPFs to match sha256 for collect (collect only checks pseudo_local sha256sum for PPL=ok/bad info, NOT blocking!).
  # Wait: let's check PSEUDO_SHA256 format and create files matching the names in ATOMIC_SPECIES
  local pp_sha=$(sha256sum "$jd/PSEUDO_SHA256" | awk '{print $1}')

  # For each NN_*.in, create realistic .out, .err, and .receipt or .postcheck
  local steps=( "$jd"/[0-9][0-9]_*.in )
  local nsteps=${#steps[@]}
  local idx=0
  : > "$jd/chain.log"
  for inf in "${steps[@]}"; do
    idx=$((idx + 1))
    local st=$(basename "$inf" .in)
    # Extract ATOMIC_SPECIES from .in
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
    f.write("\n     convergence has been achieved in  10 iterations\n")
    f.write("     JOB DONE.\n")
PY
    : > "$jd/$st.err"
    local in_sha=$(sha256sum "$inf" | awk '{print $1}')
    local out_sha=$(sha256sum "$jd/$st.out" | awk '{print $1}')
    echo "[2026-12-22 01:00:00] 시작 $st (gpumem 줄 0)" >> "$jd/chain.log"
    if [ "$mode" = "postcheck" ] && [ "$idx" -eq "$nsteps" ]; then
      printf 'STEP=%s\nRC=4\nPOSTCHECK=ok\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' \
        "$st" "$in_sha" "$pp_sha" "$out_sha" "$RT" > "$jd/$st.postcheck"
      echo "[2026-12-22 01:10:00] 멈춤 $st rc=4" >> "$jd/chain.log"
    else
      printf 'STEP=%s\nRC=0\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' \
        "$st" "$in_sha" "$pp_sha" "$out_sha" "$RT" > "$jd/$st.receipt"
      echo "[2026-12-22 01:10:00] 끝 $st (relax · gpumem 줄 2)" >> "$jd/chain.log"
    fi
  done

  if [ "$mode" = "postcheck" ]; then
    echo "RC=4 WALL_S=600" > "$jd/done.txt"
    echo "STOP ${st} rc=4 (bfgs converged 없음 — 카드 R1 · 뒤 단계는 안 돌린다)" > "$jd/STOPPED.txt"
  else
    echo "RC=0 WALL_S=600" > "$jd/done.txt"
  fi
  echo "node01" > "$jd/node.txt"
  echo "NGPU=1 PER_CARD_GB=12.0 LIMIT_GB=23.0 RESULT=통과 BASIS=test" > "$jd/r0_gate.txt"
  printf "0, 12000\n0, 12100\n" > "$jd/gpumem.csv"

  if [ "$mode" = "incomplete_tainted" ]; then
    echo "partial out with $fhome/work/ibb_jobs/${jobname}_${jobid}/pseudo_local/x.UPF" > "$jd/01_rigid_d08p00.out.incomplete_20261222_005000"
    echo "stderr line 1" > "$jd/01_rigid_d08p00.err.incomplete_20261222_005000"
    echo "TAINTED 01_rigid_d08p00 — test tainted" > "$jd/01_rigid_d08p00.tainted"
  fi
}

run_case() {
  local label=$1 clone_mode=$2 jobname=$3 jobid=$4 in_rel=$5 jmode=$6
  echo ""
  echo "============================================================"
  echo "CASE: $label (clone=$clone_mode, job=${jobname}_${jobid}, mode=$jmode)"
  echo "============================================================"
  local fhome=$BASE/home_$label
  mkdir -p "$fhome/work"
  local main=$fhome/work/Yonghoon-DEM-DFT
  # Reset origin friendly branch to 1957613ef before each case
  git -C "$ORIGIN" update-ref refs/heads/claude/friendly-meitner-lldvar 1957613ef

  if [ "$clone_mode" = "partial" ]; then
    git clone -q --filter=blob:none --no-checkout "file://$ORIGIN" "$main"
  else
    git clone -q --no-checkout "file://$ORIGIN" "$main"
  fi

  make_job "$fhome" "$jobname" "$jobid" "$in_rel" "$jmode"

  local missing_before=$(git -C "$main" rev-list --objects --missing=print --all 2>/dev/null | grep -c '^?' || true)

  # 1. Run REAL OLD collect block (39c993af3)
  sed "s/N=FILL_JOB_NAME; J=FILL_JOBID/N=$jobname; J=$jobid/" "$BASE/old_collect.sh" > "$BASE/run_old_$label.sh"
  local col_out=$BASE/out_old_$label.txt
  set +e
  HOME="$fhome" USER="testuser" PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/run_old_$label.sh" > "$col_out" 2>&1
  local crc=$?
  set -e
  echo "OLD collect rc=$crc"
  tail -n 12 "$col_out"
  if [ "$crc" -ne 0 ]; then
    echo "!!! OLD COLLECT FAILED !!!"
    return 1
  fi

  local D=$(sed -nE "s/^  push 블록 셋째 줄: N=$jobname; J=$jobid; D=([0-9a-f]{64})$/\1/p" "$col_out")
  echo "Extracted D=$D"
  local missing_after_old=$(git -C "$main" rev-list --objects --missing=print --all 2>/dev/null | grep -c '^?' || true)

  # 2. Run REAL NEW push block (1957613ef) — first dry run (empty stdin) to capture VH, verify NO push!
  sed "s/N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST/N=$jobname; J=$jobid; D=$D/" "$BASE/new_push.sh" > "$BASE/run_push_$label.sh"
  local dry_out=$BASE/out_push_dry_$label.txt
  set +e
  HOME="$fhome" USER="testuser" PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/run_push_$label.sh" < /dev/null > "$dry_out" 2>&1
  local drc=$?
  set -e
  local tip_after_dry=$(git -C "$ORIGIN" rev-parse refs/heads/claude/friendly-meitner-lldvar)
  echo "NEW push (EOF dry) rc=$drc | origin_unchanged=$([ "$tip_after_dry" = "$(git -C "$REPO_SRC" rev-parse 1957613ef)" ] && echo YES || echo NO)"
  if [ "$drc" -eq 0 ]; then
    echo "!!! P0: PUSHED ON EOF !!!"
    return 1
  fi
  local VH=$(sed -nE 's/.*여덟 글자 ([0-9a-f]{8}) 를 치고 Enter.*/\1/p' "$dry_out")
  echo "Captured VH=${VH:-NONE}"
  if [ -z "$VH" ]; then
    echo "DRY RUN OUTPUT:"
    cat "$dry_out"
    return 0
  fi

  # 3. Run REAL NEW push block with VH
  local push_out=$BASE/out_push_ok_$label.txt
  set +e
  printf '\n  %s  \n' "$VH" | HOME="$fhome" USER="testuser" PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/run_push_$label.sh" > "$push_out" 2>&1
  local prc=$?
  set -e
  echo "NEW push (with VH) rc=$prc"
  tail -n 10 "$push_out"
  local missing_after_push=$(git -C "$main" rev-list --objects --missing=print --all 2>/dev/null | grep -c '^?' || true)

  # 4. Verify pushed commit on ORIGIN!
  local new_tip=$(git -C "$ORIGIN" rev-parse refs/heads/claude/friendly-meitner-lldvar)
  local parent=$(git -C "$ORIGIN" rev-parse "$new_tip^1")
  local base_tip=$(git -C "$REPO_SRC" rev-parse 1957613ef)
  local dst="db/raw/dem_req03_gb_relax_stage2_2026_12_15/${jobname}_${jobid}"
  local diff_out=$(git -C "$ORIGIN" diff-tree -r --no-renames --name-status "$base_tip" "$new_tip")
  local non_dst=$(printf '%s\n' "$diff_out" | awk -F'\t' -v d="$dst/" '!($1=="A" && index($2,d)==1)')
  local n_added=$(printf '%s\n' "$diff_out" | wc -l)
  local ref_left=$(git -C "$main" rev-parse --verify -q "refs/gbrlx/collect/${jobname}_${jobid}" 2>/dev/null || echo "DELETED")
  local hangul_ok=$(git -C "$ORIGIN" diff-tree -r "$base_tip" "$new_tip" -- "reports/" "research_notes/" | wc -l)
  local fsck_ok=$(git -C "$ORIGIN" fsck --full --strict 2>&1 | grep -c 'error\|missing\|corrupt' || true)

  echo "VERIFY: parent==1957613ef=$([ "$parent" = "$base_tip" ] && echo YES || echo NO) | n_added=$n_added | non_dst_changes=${non_dst:-0} | hangul_diff=$hangul_ok | fsck_errs=$fsck_ok | local_ref=$ref_left"
  echo "PARTIAL_BLOBS_MISSING: before=$missing_before after_old_collect=$missing_after_old after_new_push=$missing_after_push"
}

run_case "111_full"    "full"    "gbrlx111"   "412183" "db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45"        "ok"
run_case "111_partial" "partial" "gbrlx111"   "412183" "db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45"        "ok"
run_case "010r1_ok"    "partial" "gbrlx010r1" "412200" "db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1" "ok"
run_case "010r1_post"  "partial" "gbrlx010r1" "412201" "db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1" "postcheck"
run_case "110_post"    "partial" "gbrlx110"   "412202" "db/inputs/dem_req03_gb_relax_2026_12_08/110_0.47"        "postcheck"
run_case "110_incomp"  "partial" "gbrlx110"   "412203" "db/inputs/dem_req03_gb_relax_2026_12_08/110_0.47"        "incomplete_tainted"
