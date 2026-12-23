#!/usr/bin/env bash
set -euo pipefail

BASE=$(mktemp -d /tmp/gv_agy_probe_1/p3f_XXXXXX)
trap 'rm -rf "$BASE"' EXIT

OLD_DOC=/tmp/gv_agy_old_39c993af3/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md
NEW_DOC=/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md
REPO_SRC=/tmp/gv_agy_1957613ef
RT=de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53

python3 - "$OLD_DOC" "$NEW_DOC" "$BASE" <<'PY'
import sys, hashlib
def get_blocks(path):
    txt = open(path, encoding="utf-8").read()
    out, in_b, buf = [], False, []
    for line in txt.splitlines(True):
        if not in_b and line.startswith("```bash"): in_b, buf = True, []
        elif in_b and line.startswith("```"): in_b = False; out.append("".join(buf))
        elif in_b: buf.append(line)
    return out
ob, nb = get_blocks(sys.argv[1]), get_blocks(sys.argv[2])
assert hashlib.sha256(ob[0].encode()).hexdigest()[:16] == "b940f561ac8b974b"
assert hashlib.sha256(nb[0].encode()).hexdigest()[:16] == "31e07e2d44790a0e"
assert hashlib.sha256(nb[1].encode()).hexdigest()[:16] == "f8f44d03466603b7"
open(sys.argv[3] + "/old_collect.sh", "w").write(ob[0])
open(sys.argv[3] + "/new_collect.sh", "w").write(nb[0])
open(sys.argv[3] + "/new_push.sh", "w").write(nb[1])
PY

FAKEBIN=$BASE/fakebin
mkdir -p "$FAKEBIN"
printf '#!/usr/bin/env bash\nexit 0\n' > "$FAKEBIN/squeue"
printf '#!/usr/bin/env bash\necho "JobID|JobName|State|ExitCode|Elapsed|Start|End"\necho "412183|gbrlx111|COMPLETED|0:0|01:23:45|2026-12-22T01:00:00|2026-12-22T02:23:45"\n' > "$FAKEBIN/sacct"
printf '#!/usr/bin/env bash\necho "login01.cluster.example.invalid"\n' > "$FAKEBIN/hostname"
printf '#!/usr/bin/env bash\necho "testuser:x:1000:1000::${HOME}:/bin/bash"\n' > "$FAKEBIN/getent"
chmod +x "$FAKEBIN"/*

# Build a fast realistic bare origin mirroring real repo structure:
#   claude/evac-2026-12-16 (evac base with ALL real stage2 inputs + Hangul paths + 100755 scripts)
#   claude/friendly-meitner-lldvar (descendant of evac with additional commits + 50 other-session blobs + new Hangul path)
WORK=$BASE/work_seed
mkdir -p "$WORK/db/inputs/dem_req03_gb_relax_2026_12_08" "$WORK/db/inputs/dem_req03_gb_relax_rerun_2026_12_15" "$WORK/reports" "$WORK/scripts"
cp -r "$REPO_SRC/db/inputs/dem_req03_gb_relax_2026_12_08"/* "$WORK/db/inputs/dem_req03_gb_relax_2026_12_08/"
cp -r "$REPO_SRC/db/inputs/dem_req03_gb_relax_rerun_2026_12_15"/* "$WORK/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/"
echo "hangul1" > "$WORK/reports/황화물 분해 부피 도펀트 문헌 갭.md"
printf '#!/bin/sh\necho ok\n' > "$WORK/scripts/run.sh" && chmod 755 "$WORK/scripts/run.sh"
git init -q "$WORK"
git -C "$WORK" checkout -q -b claude/evac-2026-12-16
git -C "$WORK" add -A
git -C "$WORK" -c user.name=s -c user.email=s@example.invalid commit -q -m "evac tip (like 220390aeb)"
EVAC_TIP=$(git -C "$WORK" rev-parse HEAD)

git -C "$WORK" checkout -q -b claude/friendly-meitner-lldvar
mkdir -p "$WORK/litdb/other"
for i in $(seq 1 50); do
  printf 'other-session-content-%03d\n' "$i" > "$WORK/litdb/other/item_$i.txt"
done
echo "hangul2" > "$WORK/reports/추가 한글 파일.md"
git -C "$WORK" add -A
git -C "$WORK" -c user.name=s -c user.email=s@example.invalid commit -q -m "friendly ahead of evac (like 1957613ef)"
FRIENDLY_TIP=$(git -C "$WORK" rev-parse HEAD)

ORIGIN=$BASE/origin.git
git clone --bare -q "$WORK" "$ORIGIN"
git -C "$ORIGIN" config uploadpack.allowFilter true

make_job() {
  local fhome=$1 jobname=$2 jobid=$3 in_rel=$4 mode=$5
  local jd=$fhome/work/ibb_jobs/${jobname}_${jobid}
  mkdir -p "$jd/pseudo_local"
  cp "$REPO_SRC/$in_rel"/* "$jd/"
  local pp_sha=$(sha256sum "$jd/PSEUDO_SHA256" | awk '{print $1}')
  local steps=( "$jd"/[0-9][0-9]_*.in )
  local nsteps=${#steps[@]} idx=0 st=""
  : > "$jd/chain.log"
  for inf in "${steps[@]}"; do
    idx=$((idx + 1))
    st=$(basename "$inf" .in)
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
    echo "partial out $fhome/work/ibb_jobs/${jobname}_${jobid}/pseudo_local/x.UPF" > "$jd/01_rigid_d08p00.out.incomplete_20261222_005000"
    echo "stderr line 1" > "$jd/01_rigid_d08p00.err.incomplete_20261222_005000"
    echo "TAINTED 01_rigid_d08p00 — test tainted" > "$jd/01_rigid_d08p00.tainted"
  elif [ "$mode" = "old_disallowed_file" ]; then
    echo "extra stray note" > "$jd/notes(1).log"
  elif [ "$mode" = "old_disallowed_char" ]; then
    printf 'progress \x1b[31mred\x1b[0m\n' >> "$jd/chain.log"
  elif [ "$mode" = "old_broken_json" ]; then
    echo "{broken json" > "$jd/extra.json"
  elif [ "$mode" = "no_redaction_proof" ]; then
    # Overwrite .out with no home path and matching receipt? Wait: ppid requires realpath/pseudo_local so every normal job with PP lines gets redacted.
    # Instead test a stopped-before-QE job (0 receipts, 0 postcheck, 0 redaction_proof)!
    rm -f "$jd"/*.out "$jd"/*.err "$jd"/*.receipt "$jd"/*.postcheck
    echo "RC=5 WALL_S=3" > "$jd/done.txt"
    echo "STOP: R0 넘음 — NGPU=1 장마다 25 GB > 문턱 23 GB (r0_gate.txt)" > "$jd/STOPPED.txt"
  fi
}

run_case() {
  local label=$1 clone_mode=$2 jobname=$3 jobid=$4 in_rel=$5 jmode=$6 expect_push=$7
  local fhome=$BASE/h_$label
  mkdir -p "$fhome/work"
  local main=$fhome/work/Yonghoon-DEM-DFT
  git -C "$ORIGIN" update-ref refs/heads/claude/friendly-meitner-lldvar "$FRIENDLY_TIP"
  git -C "$ORIGIN" update-ref refs/heads/claude/evac-2026-12-16 "$EVAC_TIP"

  if [ "$clone_mode" = "partial" ]; then
    git clone -q --filter=blob:none --no-checkout "file://$ORIGIN" "$main"
  else
    git clone -q --no-checkout "file://$ORIGIN" "$main"
  fi

  make_job "$fhome" "$jobname" "$jobid" "$in_rel" "$jmode"

  sed "s/N=FILL_JOB_NAME; J=FILL_JOBID/N=$jobname; J=$jobid/" "$BASE/old_collect.sh" > "$BASE/oc_$label.sh"
  set +e
  HOME="$fhome" USER="testuser" PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/oc_$label.sh" > "$BASE/oc_$label.out" 2>&1
  local crc=$?
  set -e
  if [ "$crc" -ne 0 ]; then
    echo "  [$label] OLD collect FAILED rc=$crc: $(grep '⛔' "$BASE/oc_$label.out" | head -n 1)"
    return 0
  fi
  local D=$(sed -nE "s/^  push 블록 셋째 줄: N=$jobname; J=$jobid; D=([0-9a-f]{64})$/\1/p" "$BASE/oc_$label.out")
  local miss_after_old=$(git -C "$main" rev-list --objects --missing=print refs/heads/claude/friendly-meitner-lldvar 2>/dev/null | grep -c '^?' || true)

  sed "s/N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST/N=$jobname; J=$jobid; D=$D/" "$BASE/new_push.sh" > "$BASE/np_$label.sh"
  set +e
  HOME="$fhome" USER="testuser" PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/np_$label.sh" < /dev/null > "$BASE/np_dry_$label.out" 2>&1
  local drc=$?
  set -e
  local VH=$(sed -nE 's/.*여덟 글자 ([0-9a-f]{8}) 를 치고 Enter.*/\1/p' "$BASE/np_dry_$label.out")
  if [ -z "$VH" ]; then
    local reason=$(grep '⛔\|— 정한\|JSON' "$BASE/np_dry_$label.out" | head -n 2 | tr '\n' ' ')
    local orig_now=$(git -C "$ORIGIN" rev-parse refs/heads/claude/friendly-meitner-lldvar)
    echo "  [$label] old_collect=OK -> new_push REFUSED (expect=$expect_push) rc=$drc | orig_unchanged=$([ "$orig_now" = "$FRIENDLY_TIP" ] && echo YES || echo NO) | msg=${reason:0:120}"
    return 0
  fi

  set +e
  printf '%s\n' "$VH" | HOME="$fhome" USER="testuser" PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/np_$label.sh" > "$BASE/np_ok_$label.out" 2>&1
  local prc=$?
  set -e
  local miss_after_push=$(git -C "$main" rev-list --objects --missing=print refs/heads/claude/friendly-meitner-lldvar 2>/dev/null | grep -c '^?' || true)
  local new_tip=$(git -C "$ORIGIN" rev-parse refs/heads/claude/friendly-meitner-lldvar)
  local evac_now=$(git -C "$ORIGIN" rev-parse refs/heads/claude/evac-2026-12-16)
  local dst="db/raw/dem_req03_gb_relax_stage2_2026_12_15/${jobname}_${jobid}"
  local n_add=$(git -C "$ORIGIN" diff-tree -r --no-renames --name-status "$FRIENDLY_TIP" "$new_tip" | wc -l)
  local non_dst=$(git -C "$ORIGIN" diff-tree -r -z --no-renames --name-status "$FRIENDLY_TIP" "$new_tip" | tr '\0' '\n' | paste - - | awk -F'\t' -v d="$dst/" '!($1=="A" && index($2,d)==1)' | wc -l)
  local ref_left=$(git -C "$main" rev-parse --verify -q "refs/gbrlx/collect/${jobname}_${jobid}" 2>/dev/null || echo GONE)
  echo "  [$label] old_collect=OK -> new_push rc=$prc (expect=$expect_push) | n_added=$n_add non_dst=$non_dst evac_unchanged=$([ "$evac_now" = "$EVAC_TIP" ] && echo YES || echo NO) ref=$ref_left | partial_miss: old=$miss_after_old push=$miss_after_push"
}

echo "=== P3 MATRIX: OLD COLLECT (39c993af3) -> NEW PUSH (1957613ef) ==="
run_case "111_full"            "full"    "gbrlx111"   "412183" "db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45"        "ok"                  "ALLOW"
run_case "111_partial"         "partial" "gbrlx111"   "412183" "db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45"        "ok"                  "ALLOW"
run_case "010r1_ok_partial"    "partial" "gbrlx010r1" "412200" "db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1" "ok"                "ALLOW"
run_case "010r1_post_partial"  "partial" "gbrlx010r1" "412201" "db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1" "postcheck"         "ALLOW"
run_case "110_post_partial"    "partial" "gbrlx110"   "412202" "db/inputs/dem_req03_gb_relax_2026_12_08/110_0.47"        "postcheck"           "ALLOW"
run_case "110_incomp_partial"  "partial" "gbrlx110"   "412203" "db/inputs/dem_req03_gb_relax_2026_12_08/110_0.47"        "incomplete_tainted"  "ALLOW"
run_case "111_no_proof_stop"   "partial" "gbrlx111"   "412204" "db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45"        "no_redaction_proof"  "ALLOW"
run_case "old_stray_filename"  "partial" "gbrlx111"   "412205" "db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45"        "old_disallowed_file" "REFUSE"
run_case "old_ansi_esc_char"   "partial" "gbrlx111"   "412206" "db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45"        "old_disallowed_char" "REFUSE"
run_case "old_broken_json"     "partial" "gbrlx111"   "412207" "db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45"        "old_broken_json"     "REFUSE"
