#!/usr/bin/env bash
set -euo pipefail

echo "=== 1. EXTRA IPv6 EDGE CASES ==="
python3 - <<'PY'
import re
md = open("/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", encoding="utf-8").read()
rd_src = re.search(r"cat > \"\$TMP/rd\.py\" <<'PY' &&\n(.*?)\nPY\n", md, re.S).group(1)
ns = {}
exec(compile(rd_src.split("md, a = sys.argv[1], sys.argv[2:]")[0], "rd", "exec"), ns)
ip_hits = ns["ip_hits"]

extra = [
    b"foo:::1",
    b"2001:db8::1::2",
    b"a:2001:db8::1",
    b"2001:db8::1:2:3:4:5:6:7",
    b"2001:db8::1234a",
    b"2001:db8::abcd1",
    b"2001:db8::1234err",
    b"2001:db8::1234log",
    b"server0.fe80::1",
    b"node1.2001::1",
    b"hosta.2001::1",
    b"v6.::1",
    b"x.::1",
    b"2001:0db8::1%eth0.log",
    b"2001:db8:0:0:0:0:2:1",
    b"fe80::1%25en0",
    b"0000:0000:0000:0000:0000:ffff:192.0.2.1",
    b"0:0:0:0:0:ffff:c000:0201",
    b"192.0.2.1:2001:db8::1",
]
for b in extra:
    print(f"  {b.decode():45s} -> hits={ip_hits(b, [])}")
PY

echo ""
echo "=== 2. CHECK REAL 402147 AT COMMIT 0be078d00 AGAINST GV ==="
python3 - <<'PY'
import re, subprocess, tempfile, os
md = open("/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", encoding="utf-8").read()
gv = re.search(r"^GV='(.*?)'$", md, re.M | re.S).group(1)
NMR = re.search(r"NMR='([^']*)'", md).group(1)
VWR = re.search(r"VWR='([^']*)'", md).group(1)
gv_py = "/tmp/gv_agy_probe_1/extracted_gv.py"
open(gv_py, "w").write(gv + "\n")
p = subprocess.run(
    ["python3", "-I", "-c",
     'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding="utf-8").read(), "gv", "exec"))',
     gv_py, "/tmp/gv_agy_1957613ef", "0be078d00", "db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147", NMR, VWR],
    env=dict(os.environ, LC_ALL="C"), stdout=subprocess.PIPE, stderr=subprocess.PIPE
)
lines = p.stdout.decode("utf-8").splitlines()
print(f"0be078d00 GV rc={p.returncode}, stdout_lines={len(lines)}")
for l in lines[:3]: print("  ", l[:100])
print("  ...")
for l in lines[-2:]: print("  ", l[:100])
PY

echo ""
echo "=== 3. TEST RESUMED JOB SYMLINKED JD (RUN_DIR -> JOBDIR) ==="
BASE=$(mktemp -d /tmp/gv_agy_probe_1/p_rundir_XXXXXX)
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
PY
FAKEBIN=$BASE/bin; mkdir -p "$FAKEBIN"
printf '#!/usr/bin/env bash\nexit 0\n' > "$FAKEBIN/squeue"
printf '#!/usr/bin/env bash\necho "JobID|JobName|State|ExitCode|Elapsed|Start|End"\necho "700002|gbrlx010r1|COMPLETED|0:0|00:05:00|2026-12-22T01:00:00|2026-12-22T01:05:00"\n' > "$FAKEBIN/sacct"
printf '#!/usr/bin/env bash\necho "login01.cluster.example.invalid"\n' > "$FAKEBIN/hostname"
printf '#!/usr/bin/env bash\necho "testuser:x:1000:1000::${HOME}:/bin/bash"\n' > "$FAKEBIN/getent"
chmod +x "$FAKEBIN"/*

WORK=$BASE/seed; mkdir -p "$WORK/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1"
cp "$REPO_SRC/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1"/* "$WORK/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1/"
git init -q "$WORK" && git -C "$WORK" checkout -q -b "$B" && git -C "$WORK" add -A && git -C "$WORK" -c user.name=s -c user.email=s@example.invalid commit -q -m "seed"
ORIG=$BASE/orig.git; git clone --bare -q "$WORK" "$ORIG"

FH=$BASE/fh; mkdir -p "$FH/work/ibb_jobs"
MN=$FH/work/Yonghoon-DEM-DFT; git clone -q --no-checkout "file://$ORIG" "$MN"
# Real job dir is 700001, resumed job dir 700002 is symlink -> 700001 (just like run_gb_relax_ibb.sbatch L69!)
OLD_JD=$FH/work/ibb_jobs/gbrlx010r1_700001
NEW_JD=$FH/work/ibb_jobs/gbrlx010r1_700002
mkdir -p "$OLD_JD/pseudo_local"
ln -sfn "$OLD_JD" "$NEW_JD"
cp "$REPO_SRC/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1"/* "$OLD_JD/"
pp_sha=$(sha256sum "$OLD_JD/PSEUDO_SHA256" | awk '{print $1}')
inf="$OLD_JD/02_open_relax_r1.in"; st="02_open_relax_r1"
python3 - "$inf" "$OLD_JD/$st.out" "$OLD_JD/pseudo_local" <<'PY'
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
: > "$OLD_JD/$st.err"
in_sha=$(sha256sum "$inf" | awk '{print $1}')
out_sha=$(sha256sum "$OLD_JD/$st.out" | awk '{print $1}')
printf 'STEP=%s\nRC=0\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' "$st" "$in_sha" "$pp_sha" "$out_sha" "$RT" > "$OLD_JD/$st.receipt"
echo "RC=0 WALL_S=100" > "$OLD_JD/done.txt"
echo "node01" > "$OLD_JD/node.txt"
echo "NGPU=1 PER_CARD_GB=12.0 LIMIT_GB=23.0 RESULT=통과 BASIS=test" > "$OLD_JD/r0_gate.txt"
echo "[2026-12-22 01:00:00] 끝 $st" > "$OLD_JD/chain.log"
echo "0, 10000" > "$OLD_JD/gpumem.csv"

sed "s/N=FILL_JOB_NAME; J=FILL_JOBID/N=gbrlx010r1; J=700002/" "$BASE/new_collect.sh" > "$BASE/c_res.sh"
set +e
HOME="$FH" USER=testuser PATH="$FAKEBIN:$PATH" LC_ALL=C bash "$BASE/c_res.sh" > "$BASE/c_res.out" 2>&1
rrc=$?
set -e
echo "Resumed RUN_DIR symlinked JD collect rc=$rrc"
tail -n 6 "$BASE/c_res.out"
