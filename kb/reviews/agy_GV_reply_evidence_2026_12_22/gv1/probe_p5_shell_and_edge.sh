#!/usr/bin/env bash
set -euo pipefail

BASE=$(mktemp -d /tmp/gv_agy_probe_1/p5_XXXXXX)
trap 'rm -rf "$BASE"' EXIT

NEW_DOC=/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md
REPO_SRC=/tmp/gv_agy_1957613ef
RT=de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53
B=claude/friendly-meitner-lldvar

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
printf '#!/usr/bin/env bash\necho "JobID|JobName|State|ExitCode|Elapsed|Start|End"\necho "600001|gbrlx010r1|COMPLETED|0:0|00:05:00|2026-12-22T01:00:00|2026-12-22T01:05:00"\n' > "$FAKEBIN/sacct"
printf '#!/usr/bin/env bash\necho "login01.cluster.example.invalid"\n' > "$FAKEBIN/hostname"
printf '#!/usr/bin/env bash\necho "testuser:x:1000:1000::${HOME}:/bin/bash"\n' > "$FAKEBIN/getent"
chmod +x "$FAKEBIN"/*

# Seed small origin
WORK=$BASE/seed
mkdir -p "$WORK/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1"
cp "$REPO_SRC/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1"/* "$WORK/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1/"
git init -q "$WORK"
git -C "$WORK" checkout -q -b "$B"
git -C "$WORK" add -A
git -C "$WORK" -c user.name=s -c user.email=s@example.invalid commit -q -m "seed"

make_job() {
  local fh=$1 jobid=$2
  local jd=$fh/work/ibb_jobs/gbrlx010r1_${jobid}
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

run_env_test() {
  local label=$1 preamble=$2 extra_gitcfg=${3:-}
  local fh=$BASE/h_$label orig=$BASE/o_$label.git
  mkdir -p "$fh/work"
  git clone --bare -q "$WORK" "$orig"
  local mn=$fh/work/Yonghoon-DEM-DFT
  git clone -q --no-checkout "file://$orig" "$mn"
  if [ -n "$extra_gitcfg" ]; then
    eval "$extra_gitcfg"
  fi
  make_job "$fh" "600001"
  sed "s/N=FILL_JOB_NAME; J=FILL_JOBID/N=gbrlx010r1; J=600001/" "$BASE/new_collect.sh" > "$BASE/c_$label.sh"
  set +e
  HOME="$fh" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash -c "$preamble; source \"$BASE/c_$label.sh\"" > "$BASE/c_$label.out" 2>&1
  local crc=$?
  set -e
  local D=$(sed -nE 's/^  push 블록 셋째 줄: N=gbrlx010r1; J=600001; D=([0-9a-f]{64})$/\1/p' "$BASE/c_$label.out")
  local prc="N/A"
  if [ "$crc" -eq 0 ] && [ -n "$D" ]; then
    sed "s/N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST/N=gbrlx010r1; J=600001; D=$D/" "$BASE/new_push.sh" > "$BASE/p_$label.sh"
    HOME="$fh" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash -c "$preamble; source \"$BASE/p_$label.sh\"" < /dev/null > "$BASE/p_${label}_dry.out" 2>&1 || true
    local VH=$(sed -nE 's/.*여덟 글자 ([0-9a-f]{8}) 를 치고 Enter.*/\1/p' "$BASE/p_${label}_dry.out")
    if [ -n "$VH" ]; then
      set +e
      printf '%s\n' "$VH" | HOME="$fh" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash -c "$preamble; source \"$BASE/p_$label.sh\"" > "$BASE/p_$label.out" 2>&1
      prc=$?
      set -e
    else
      prc="NO_VH"
    fi
  fi
  echo "  [$label] collect_rc=$crc push_rc=$prc | c_last=$(tail -n 1 "$BASE/c_$label.out" | cut -c1-85)"
  if [ "$prc" != "0" ] && [ "$prc" != "N/A" ] && [ -f "$BASE/p_$label.out" ]; then
    echo "      p_last=$(tail -n 2 "$BASE/p_$label.out" | tr '\n' ' ' | cut -c1-120)"
  elif [ "$prc" = "NO_VH" ]; then
    echo "      p_dry=$(tail -n 3 "$BASE/p_${label}_dry.out" | tr '\n' ' ' | cut -c1-120)"
  fi
}

echo "=== 5.1 SHELL OPTIONS & ENV HYGIENE MATRIX ==="
run_env_test "clean_C"       "true"
run_env_test "set_C_noclob"  "set -C"
run_env_test "set_u_nounset" "set -u"
run_env_test "set_e_errexit" "set -e"
run_env_test "set_pipefail"  "set -o pipefail"
run_env_test "set_a_allexp"  "set -a"
run_env_test "ifs_colon"     "IFS=:"
run_env_test "shopts_all"    "shopt -s nocasematch nullglob failglob nocaseglob extglob dotglob globstar"
run_env_test "globignore"    "GLOBIGNORE='*'"
run_env_test "ro_globignore" "readonly GLOBIGNORE='*'"
run_env_test "git_dir_evil"  "export GIT_DIR=/tmp/nonexistent_git_dir GIT_WORK_TREE=/tmp/nonexistent_wt"
run_env_test "ro_git_dir"    "export GIT_DIR=/tmp/nonexistent_git_dir; readonly GIT_DIR"
run_env_test "umask_0000"    "umask 0000"
run_env_test "umask_0077"    "umask 0077"
run_env_test "gpgsign_true"  "true" 'git -C "$mn" config commit.gpgsign true'
run_env_test "autocrlf_true" "true" 'git -C "$mn" config core.autocrlf true'
run_env_test "quotepath_off" "true" 'git -C "$mn" config core.quotepath false'
run_env_test "push_refspec"  "true" 'git -C "$mn" config remote.origin.push "refs/heads/*:refs/heads/hijacked/*"'
run_env_test "python_env"    "export PYTHONPATH=/nonexistent PYTHONINSPECT=1 PYTHONUTF8=0"
run_env_test "interactive_alias" "shopt -s expand_aliases; alias cp='cp -i' mv='mv -i' rm='rm -i' grep='grep --color=always'"

echo ""
echo "=== 5.2 FAILED-GATE CLEANUP TESTS ==="
# (a) Fail at GV in collect (step 6): verify wt_fetch removed AND no local ref
fh=$BASE/h_gvfail; orig=$BASE/o_gvfail.git; mkdir -p "$fh/work"
git clone --bare -q "$WORK" "$orig"
mn=$fh/work/Yonghoon-DEM-DFT; git clone -q --no-checkout "file://$orig" "$mn"
make_job "$fh" "600002"
printf 'bad control \x1b[31mred\x1b[0m\n' >> "$fh/work/ibb_jobs/gbrlx010r1_600002/chain.log"
sed "s/N=FILL_JOB_NAME; J=FILL_JOBID/N=gbrlx010r1; J=600002/" "$BASE/new_collect.sh" > "$BASE/c_gvfail.sh"
set +e
HOME="$fh" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/c_gvfail.sh" > "$BASE/c_gvfail.out" 2>&1
rc_gv=$?
set -e
wt_exists=$([ -e "$fh/work/wt_fetch600002" ] && echo YES || echo NO)
ref_exists=$(git -C "$mn" rev-parse --verify -q refs/gbrlx/collect/gbrlx010r1_600002 >/dev/null && echo YES || echo NO)
gbf_refs=$(git -C "$mn" for-each-ref refs/gbfetch/ | wc -l)
echo "  [gv_fail_step6] rc=$rc_gv | wt_left=$wt_exists | local_ref_created=$ref_exists | gbfetch_refs_left=$gbf_refs"

# (b) Fail at literal check in collect (step 5): check if wt_fetch is left behind!
fh=$BASE/h_chkfail; orig=$BASE/o_chkfail.git; mkdir -p "$fh/work"
git clone --bare -q "$WORK" "$orig"
mn=$fh/work/Yonghoon-DEM-DFT; git clone -q --no-checkout "file://$orig" "$mn"
make_job "$fh" "600003"
echo "leaked 192.0.2.99" >> "$fh/work/ibb_jobs/gbrlx010r1_600003/chain.log"
sed "s/N=FILL_JOB_NAME; J=FILL_JOBID/N=gbrlx010r1; J=600003/" "$BASE/new_collect.sh" > "$BASE/c_chkfail.sh"
set +e
HOME="$fh" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/c_chkfail.sh" > "$BASE/c_chkfail.out" 2>&1
rc_chk=$?
set -e
wt_exists2=$([ -e "$fh/work/wt_fetch600003" ] && echo YES || echo NO)
ref_exists2=$(git -C "$mn" rev-parse --verify -q refs/gbrlx/collect/gbrlx010r1_600003 >/dev/null && echo YES || echo NO)
gbf_refs2=$(git -C "$mn" for-each-ref refs/gbfetch/ | wc -l)
echo "  [check_fail_step5] rc=$rc_chk | wt_left=$wt_exists2 | local_ref_created=$ref_exists2 | gbfetch_refs_left=$gbf_refs2"
