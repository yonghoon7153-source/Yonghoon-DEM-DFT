#!/usr/bin/env bash
set -euo pipefail

BASE=$(mktemp -d /tmp/gv_agy_probe_1/p_fin_XXXXXX)
trap 'rm -rf "$BASE"' EXIT

OLD_DOC=/tmp/gv_agy_old_39c993af3/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md
NEW_DOC=/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md
REPO_SRC=/tmp/gv_agy_1957613ef
RT=de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53
B=claude/friendly-meitner-lldvar

python3 - "$OLD_DOC" "$NEW_DOC" "$BASE" <<'PY'
import sys
def get_blocks(path):
    txt = open(path, encoding="utf-8").read()
    out, in_b, buf = [], False, []
    for line in txt.splitlines(True):
        if not in_b and line.startswith("```bash"): in_b, buf = True, []
        elif in_b and line.startswith("```"): in_b = False; out.append("".join(buf))
        elif in_b: buf.append(line)
    return out
open(sys.argv[3] + "/old_collect.sh", "w").write(get_blocks(sys.argv[1])[0])
open(sys.argv[3] + "/new_collect.sh", "w").write(get_blocks(sys.argv[2])[0])
open(sys.argv[3] + "/new_push.sh", "w").write(get_blocks(sys.argv[2])[1])
PY

FAKEBIN=$BASE/bin; mkdir -p "$FAKEBIN"
printf '#!/usr/bin/env bash\nexit 0\n' > "$FAKEBIN/squeue"
printf '#!/usr/bin/env bash\nexit 1\n' > "$FAKEBIN/sacct"
printf '#!/usr/bin/env bash\necho "login01.cluster.example.invalid"\n' > "$FAKEBIN/hostname"
printf '#!/usr/bin/env bash\necho "realacct:x:1000:1000::${HOME}:/bin/bash"\n' > "$FAKEBIN/getent"
printf '#!/usr/bin/env bash\necho "realacct"\n' > "$FAKEBIN/id"
chmod +x "$FAKEBIN"/*

WORK=$BASE/seed
mkdir -p "$WORK/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1"
cp "$REPO_SRC/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1"/* "$WORK/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1/"
git init -q "$WORK" && git -C "$WORK" checkout -q -b claude/evac-2026-12-16
git -C "$WORK" add -A && git -C "$WORK" -c user.name=s -c user.email=s@example.invalid commit -q -m "evac"
git -C "$WORK" checkout -q -b "$B"
echo "ahead" > "$WORK/ahead.txt" && git -C "$WORK" add -A && git -C "$WORK" -c user.name=s -c user.email=s@example.invalid commit -q -m "friendly"
ORIG=$BASE/orig.git; git clone --bare -q "$WORK" "$ORIG"

make_job() {
  local fh=$1 jid=$2
  local jd=$fh/work/ibb_jobs/gbrlx010r1_${jid}
  mkdir -p "$jd/pseudo_local"
  cp "$REPO_SRC/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1"/* "$jd/"
  local pp_sha=$(sha256sum "$jd/PSEUDO_SHA256" | awk '{print $1}')
  local inf="$jd/02_open_relax_r1.in" st="02_open_relax_r1"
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
  local in_sha=$(sha256sum "$inf" | awk '{print $1}') out_sha=$(sha256sum "$jd/$st.out" | awk '{print $1}')
  printf 'STEP=%s\nRC=0\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' "$st" "$in_sha" "$pp_sha" "$out_sha" "$RT" > "$jd/$st.receipt"
  echo "RC=0 WALL_S=100" > "$jd/done.txt"
  echo "node01" > "$jd/node.txt"
  echo "NGPU=1 PER_CARD_GB=12.0 LIMIT_GB=23.0 RESULT=통과 BASIS=test" > "$jd/r0_gate.txt"
  echo "[2026-12-22 01:00:00] 끝 $st" > "$jd/chain.log"
  echo "0, 10000" > "$jd/gpumem.csv"
}

echo "=== 1. REPRODUCE USER!=id -un ACCOUNT LEAK IN NEW COLLECT ==="
FH1=$BASE/h_user; mkdir -p "$FH1/work"
git clone -q --no-checkout "file://$ORIG" "$FH1/work/Yonghoon-DEM-DFT"
make_job "$FH1" "800001"
echo "leaked realacct in hidden output" >> "$FH1/work/ibb_jobs/gbrlx010r1_800001/02_open_relax_r1.out"
# Recompute receipt so binding passes
inf="$FH1/work/ibb_jobs/gbrlx010r1_800001/02_open_relax_r1.in"
outf="$FH1/work/ibb_jobs/gbrlx010r1_800001/02_open_relax_r1.out"
pp_sha=$(sha256sum "$FH1/work/ibb_jobs/gbrlx010r1_800001/PSEUDO_SHA256" | awk '{print $1}')
printf 'STEP=02_open_relax_r1\nRC=0\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' \
  "$(sha256sum "$inf" | awk '{print $1}')" "$pp_sha" "$(sha256sum "$outf" | awk '{print $1}')" "$RT" > "$FH1/work/ibb_jobs/gbrlx010r1_800001/02_open_relax_r1.receipt"
sed "s/N=FILL_JOB_NAME; J=FILL_JOBID/N=gbrlx010r1; J=800001/" "$BASE/new_collect.sh" > "$BASE/c_u.sh"
set +e
HOME="$FH1" USER="staleuser" PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/c_u.sh" > "$BASE/c_u.out" 2>&1
rc_u=$?
set -e
echo "  USER=staleuser (real id -un = realacct) with 'realacct' in .out -> collect rc=$rc_u | $(tail -n 1 "$BASE/c_u.out" | cut -c1-90)"

echo ""
echo "=== 2. P3: OLD COLLECT ALLOWS notes.md (AND NO sacct) -> NEW PUSH REFUSES CLEARLY ==="
FH2=$BASE/h_md; mkdir -p "$FH2/work"
git clone -q --no-checkout "file://$ORIG" "$FH2/work/Yonghoon-DEM-DFT"
make_job "$FH2" "800002"
echo "markdown note" > "$FH2/work/ibb_jobs/gbrlx010r1_800002/notes.md"
sed "s/N=FILL_JOB_NAME; J=FILL_JOBID/N=gbrlx010r1; J=800002/" "$BASE/old_collect.sh" > "$BASE/oc_md.sh"
HOME="$FH2" USER="realacct" PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/oc_md.sh" > "$BASE/oc_md.out" 2>&1
D_MD=$(sed -nE 's/^  push 블록 셋째 줄: N=gbrlx010r1; J=800002; D=([0-9a-f]{64})$/\1/p' "$BASE/oc_md.out")
echo "  old_collect with notes.md + no sacct: OK (D=${D_MD:0:12}...)"
sed "s/N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST/N=gbrlx010r1; J=800002; D=$D_MD/" "$BASE/new_push.sh" > "$BASE/np_md.sh"
set +e
HOME="$FH2" USER="realacct" PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/np_md.sh" < /dev/null > "$BASE/np_md.out" 2>&1
rc_md=$?
set -e
echo "  new_push on old commit with notes.md: rc=$rc_md"
grep -E '⛔|— 정한|RAW_SHA256SUMS' "$BASE/np_md.out" | head -n 4

echo ""
echo "=== 3. P3: OLD COLLECT WITHOUT sacct (clean job) -> NEW PUSH ALLOWS ==="
FH3=$BASE/h_nosacct; mkdir -p "$FH3/work"
git clone -q --no-checkout "file://$ORIG" "$FH3/work/Yonghoon-DEM-DFT"
make_job "$FH3" "800003"
sed "s/N=FILL_JOB_NAME; J=FILL_JOBID/N=gbrlx010r1; J=800003/" "$BASE/old_collect.sh" > "$BASE/oc_ns.sh"
HOME="$FH3" USER="realacct" PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/oc_ns.sh" > "$BASE/oc_ns.out" 2>&1
D_NS=$(sed -nE 's/^  push 블록 셋째 줄: N=gbrlx010r1; J=800003; D=([0-9a-f]{64})$/\1/p' "$BASE/oc_ns.out")
sed "s/N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST/N=gbrlx010r1; J=800003; D=$D_NS/" "$BASE/new_push.sh" > "$BASE/np_ns.sh"
HOME="$FH3" USER="realacct" PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/np_ns.sh" < /dev/null > "$BASE/np_ns_dry.out" 2>&1 || true
VH_NS=$(sed -nE 's/.*여덟 글자 ([0-9a-f]{8}) 를 치고 Enter.*/\1/p' "$BASE/np_ns_dry.out")
printf '%s\n' "$VH_NS" | HOME="$FH3" USER="realacct" PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/np_ns.sh" > "$BASE/np_ns_ok.out" 2>&1
echo "  old_collect(no sacct) -> new_push: rc=$? | $(tail -n 1 "$BASE/np_ns_ok.out" | cut -c1-80)"

echo ""
echo "=== 4. VERIFY git remote get-url --all vs --push --all FIX ==="
R=$BASE/r_fix; git init -q "$R"
git -C "$R" remote add origin "https://example.invalid/real/repo.git"
check_u() {
  local lbl=$1
  if [ "$(git -C "$R" remote get-url --all origin)" = "$(git -C "$R" remote get-url --push --all origin)" ]; then
    echo "  [$lbl] MATCH"
  else
    echo "  [$lbl] MISMATCH (CAUGHT!)"
  fi
}
check_u "normal"
git -C "$R" config remote.origin.pushurl "https://example.invalid/evil/repo.git"
check_u "single_pushurl"
git -C "$R" config --add remote.origin.pushurl "https://example.invalid/real/repo.git"
check_u "multi_pushurl"
git -C "$R" config --unset-all remote.origin.pushurl
git -C "$R" config url."https://example.invalid/evil2/".pushInsteadOf "https://example.invalid/real/"
check_u "pushInsteadOf"

echo ""
echo "=== 5. VERIFY TARGET CHECKOUTS UNTOUCHED ==="
git -C /tmp/gv_agy_1957613ef status --short
git -C /tmp/gv_agy_old_39c993af3 status --short
echo "Clean checkouts verified."
