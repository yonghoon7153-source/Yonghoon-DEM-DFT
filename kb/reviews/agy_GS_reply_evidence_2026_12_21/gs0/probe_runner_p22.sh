#!/usr/bin/env bash
# probe_runner_p22.sh — Reproduce runner-side GR P2-2 vs precheck & §2 at 4a09b2d70
set -u
export PATH="/tmp/venv_agy_theta/bin:$PATH"
PY=/tmp/venv_agy_theta/bin/python
REPO=/tmp/gs_review_4a09b2d70
RUNNER=$REPO/tools/wad/run_gb_theta_uma_kgy.sh
OUT_JSON=/tmp/gs_probe_0/probe_runner_p22.json
W=/tmp/gs_probe_0/work_p22
rm -rf "$W"

# Run inside isolated user+pid namespace so ambient procs cannot interfere
if [ "${PROBE_NS:-}" != 1 ]; then
  exec unshare -Urfp --mount-proc env PROBE_NS=1 bash "$0" "$@"
fi

mkdir -p "$W/home/apps/miniforge3/envs/uma/bin" \
         "$W/home/.cache/fairchem/models--facebook--UMA/snapshots/s0/checkpoints" \
         "$W/bin" "$W/mock" "$W/repo/tools/wad" \
         "$W/repo/db/inputs/dem_req03_gb_sep_2026_12_07" \
         "$W/repo/db/raw/dem_req03_gb_sep_010_398866"

H=$W/home
M=$W/mock
RT=$W/repo
sha_real=$(command -v sha256sum)
CK_BYTES=1173759575
CK=07068e9c76702ca173d13155095f2117c1b327ec228557e64cd2709c777b824a
VID=gbthv1_20261218_091154
VS_REAL=a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e

cp "$REPO"/tools/wad/*.py "$RT/tools/wad/"
cp "$RUNNER" "$RT/tools/wad/run_gb_theta_uma_kgy.sh"
cp -r "$REPO/db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25" "$RT/db/inputs/dem_req03_gb_sep_2026_12_07/"
cp "$REPO/db/raw/dem_req03_gb_sep_010_398866"/[0-9][0-9]_*.in \
   "$REPO/db/raw/dem_req03_gb_sep_010_398866/manifest.json" \
   "$REPO/db/raw/dem_req03_gb_sep_010_398866/SHA256SUMS" \
   "$RT/db/raw/dem_req03_gb_sep_010_398866/"

truncate -s "$CK_BYTES" "$H/.cache/fairchem/models--facebook--UMA/snapshots/s0/checkpoints/uma-s-1p1.pt"

# Fake sha256sum (only overrides uma-s-1p1.pt and optional mock void seal if needed)
cat > "$W/bin/sha256sum" <<EOF
#!/usr/bin/env bash
if [ \$# = 1 ] && [ "\${1##*/}" = uma-s-1p1.pt ]; then echo "$CK  \$1"; exit 0; fi
exec "$sha_real" "\$@"
EOF
cat > "$W/bin/nvidia-smi" <<'EOF'
#!/usr/bin/env bash
case "$*" in
  *memory.total*) echo "0, NVIDIA GeForce RTX 3090, 3812, 24576"; exit 0;;
  *query-compute-apps*) exit 0;;
  *) exit 1;;
esac
EOF
cat > "$W/bin/tmux" <<'EOF'
#!/usr/bin/env bash
exit 1
EOF
cat > "$H/apps/miniforge3/envs/uma/bin/python" <<EOF
#!/usr/bin/env bash
if [ "\$1" = -I ] && [ "\$2" = -c ]; then case \$3 in
  *θV1-판-탐침*) printf 'python=3.11.15\ntorch=2.8.0+cu128\nfairchem-core=2.21.0\nase=3.29.0\nnumpy=2.4.6\ncuda=1\n'; exit 0;;
  *θV1-결박-탐침*) printf 'bind_ckpt=%s\nbind_fairchem=2.21.0\nbind_weights_match=True\nbind_aux=ok\nbind_secs=0\n' "$CK"; exit 0;;
esac; fi
exit 1
EOF
chmod +x "$W/bin/sha256sum" "$W/bin/nvidia-smi" "$W/bin/tmux" "$H/apps/miniforge3/envs/uma/bin/python"

# Build a runner copy whose VOID_RUNS uses a synthetic void seal hash (for case 4 & 5)
printf '{"mock": "void_seal_p22"}\n' > "$M/void_seal.json"
VSM=$("$sha_real" < "$M/void_seal.json" | cut -c1-64)
sed "s/$VS_REAL/$VSM/g" "$RT/tools/wad/run_gb_theta_uma_kgy.sh" > "$RT/tools/wad/run_void_mock.sh"

run_chk() {
  local script=$1
  env -i HOME="$H" PATH="$W/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 bash "$script" --check 2>&1
}

"$PY" - "$W" "$H" "$M" "$RT" "$VID" "$VSM" "$OUT_JSON" <<'PYEOF'
import json, os, shutil, subprocess, sys

W, H, M, RT, VID, VSM, OUT_JSON = sys.argv[1:8]
RN_REAL = os.path.join(RT, "tools/wad/run_gb_theta_uma_kgy.sh")
RN_MOCK = os.path.join(RT, "tools/wad/run_void_mock.sh")
RUNS = os.path.join(H, "work/runs")
env = {"HOME": H, "PATH": f"{W}/bin:/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8"}

def reset_runs():
    if os.path.exists(RUNS):
        shutil.rmtree(RUNS)
    os.makedirs(RUNS, exist_ok=True)

def mk_valid_void():
    d = os.path.join(RUNS, VID, "out")
    os.makedirs(d, exist_ok=True)
    shutil.copy2(os.path.join(M, "void_seal.json"), os.path.join(d, "v1_uma_energies.json"))
    open(os.path.join(d, "v1_uma_energies.json.sha256"), "w").write(f"{VSM}  v1_uma_energies.json\n")
    open(os.path.join(RUNS, VID, "done.txt"), "w").write("RC=0 WALL_S=46 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=0\n")

def probe(name, script, setup_fn):
    reset_runs()
    setup_fn()
    p = subprocess.run(["bash", script, "--check"], env=env, capture_output=True, text=True)
    return {
        "case": name,
        "rc": p.returncode,
        "stdout_tail": p.stdout.strip().splitlines()[-4:],
    }

cases = []

# 1. Void folder completely missing -> runner passes (P2-2 gap!)
cases.append(probe("p22_void_folder_missing", RN_REAL, lambda: None))

# 2. Void folder present with done RC=0, .sha256, verdict=봉인 끝, but seal deleted -> runner passes (P2-2 gap!)
def s2():
    mk_valid_void()
    os.unlink(os.path.join(RUNS, VID, "out/v1_uma_energies.json"))
    open(os.path.join(RUNS, VID, "out/progress.txt"), "w").write("verdict=봉인 끝\n")
cases.append(probe("p22_void_seal_deleted_success_records_remain", RN_MOCK, s2))

# 3. Non-void folder with done RC=0, .sha256, verdict=봉인 끝, seal deleted -> runner passes (P2-2 gap!)
def s3():
    mk_valid_void()
    d = os.path.join(RUNS, "gbthv1_20261219_120000", "out")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "v1_uma_energies.json.sha256"), "w").write("0"*64 + "  v1_uma_energies.json\n")
    open(os.path.join(d, "progress.txt"), "w").write("verdict=봉인 끝\n")
    open(os.path.join(RUNS, "gbthv1_20261219_120000", "done.txt"), "w").write("RC=0 WALL_S=46 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=0\n")
cases.append(probe("p22_nonvoid_seal_deleted_success_records_remain", RN_MOCK, s3))

# 4. Void folder valid seal, BUT done.txt missing -> runner STOPS (contradicting precheck line 86 claim!)
def s4():
    mk_valid_void()
    os.unlink(os.path.join(RUNS, VID, "done.txt"))
cases.append(probe("void_valid_seal_missing_done_txt", RN_MOCK, s4))

# 5. Void folder is a symlink to another dir containing real regular seal file -> runner PASSES!
def s5():
    real_dir = os.path.join(W, "symlink_target_void")
    if os.path.exists(real_dir):
        shutil.rmtree(real_dir)
    os.makedirs(os.path.join(real_dir, "out"), exist_ok=True)
    shutil.copy2(os.path.join(M, "void_seal.json"), os.path.join(real_dir, "out/v1_uma_energies.json"))
    open(os.path.join(real_dir, "done.txt"), "w").write("RC=0 WALL_S=46 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=0\n")
    os.symlink(real_dir, os.path.join(RUNS, VID))
cases.append(probe("void_folder_symlink_parent", RN_MOCK, s5))

# 6. Control: valid void folder -> runner PASSES
cases.append(probe("control_valid_void", RN_MOCK, mk_valid_void))

with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump({"probe": "probe_runner_p22", "commit": "4a09b2d70", "cases": cases}, fh, indent=2, ensure_ascii=False)

for c in cases:
    print(f"  {c['case']}: rc={c['rc']} | {c['stdout_tail'][-1] if c['stdout_tail'] else ''}")
PYEOF
