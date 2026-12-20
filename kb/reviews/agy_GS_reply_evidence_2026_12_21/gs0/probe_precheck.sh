#!/usr/bin/env bash
# probe_precheck.sh — Adversarial red-team probe of dem_req03_theta_v1_kgy_precheck_2026_12_18.md at 4a09b2d70
set -u
export PATH="/tmp/venv_agy_theta/bin:$PATH"
PY=/tmp/venv_agy_theta/bin/python
REPO=/tmp/gs_review_4a09b2d70
DOC=$REPO/kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md
TEST_SH=$REPO/tools/wad/test_theta_v1_kgy_precheck.sh
OUT_JSON=/tmp/gs_probe_0/probe_precheck.json
W=/tmp/gs_probe_0/work_precheck
rm -rf "$W"

if [ "${PROBE_NS:-}" != 1 ]; then
  exec unshare -Urfp --mount-proc env PROBE_NS=1 bash "$0" "$@"
fi

mkdir -p "$W"

"$PY" - "$W" "$DOC" "$TEST_SH" "$OUT_JSON" <<'PYEOF'
import hashlib, json, os, shutil, signal, subprocess, sys, time

W, DOC, TEST_SH, OUT_JSON = sys.argv[1:5]
VS0 = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"

# Extract exact first ```bash block verbatim
lines = open(DOC, encoding="utf-8").read().splitlines()
in_b, blk = False, []
for l in lines:
    if not in_b and l == "```bash":
        in_b = True
        continue
    if in_b and l == "```":
        break
    if in_b:
        blk.append(l)
BLOCK0 = "\n".join(blk)
block_sha = hashlib.sha256((BLOCK0 + "\n").encode()).hexdigest()

FB = os.path.join(W, "fakebin")
QBIN = os.path.join(W, "qbin")
os.makedirs(FB, exist_ok=True)
os.makedirs(QBIN, exist_ok=True)

open(os.path.join(FB, "nvidia-smi"), "w").write("""#!/usr/bin/env bash
f="$FAKE_DIR/smi"; c="$FAKE_DIR/smi.n"; n=$(cat "$c" 2>/dev/null || echo 0); n=$((n+1)); echo "$n" > "$c"
if [ -e "$FAKE_DIR/smi_raw" ]; then cat "$FAKE_DIR/smi_raw"; exit "${MOCK_SMI_RC:-0}"; fi
l=$(sed -n "${n}p" "$f"); [ -n "$l" ] || l=$(tail -n 1 "$f")
[ "$l" = FAIL ] && exit 1; printf '%s\\n' "$l"; exit "${MOCK_SMI_RC:-0}"
""")
open(os.path.join(FB, "tmux"), "w").write("""#!/usr/bin/env bash
[ "${1:-}" = has-session ] && [ "${2:-}" = -t ] || exit 9
n=${3#=}; grep -qxF "$n" "$FAKE_DIR/tmux" 2>/dev/null
""")
open(os.path.join(FB, "sleep"), "w").write("#!/usr/bin/env bash\nexit 0\n")
for fn in ("nvidia-smi", "tmux", "sleep"):
    os.chmod(os.path.join(FB, fn), 0o755)

sleep_real = shutil.which("sleep")
for qname in ("pw.x", "neb.x", "mpirun", "orterun", "mpiexec", "mpiexec.openmpi", "pw_gpu.x", "python3_uma_sim"):
    shutil.copy2(sleep_real, os.path.join(QBIN, qname))
# Also a symlink mpirun -> orterun to check what /proc/pid/comm shows!
os.symlink(os.path.join(QBIN, "orterun"), os.path.join(QBIN, "mpirun_sym"))

def snap(root):
    p = subprocess.run(
        ["find", ".", "-printf", "%p %y %s %T@ %l\\n"],
        cwd=root, capture_output=True, text=True
    )
    return "\n".join(sorted(p.stdout.splitlines()))

def mk_home():
    cur = os.path.join(W, "cur")
    if os.path.exists(cur):
        # restore chmod 000 if any
        for r_, ds_, fs_ in os.walk(cur):
            os.chmod(r_, 0o700)
        shutil.rmtree(cur)
    H = os.path.join(cur, "home")
    R = os.path.join(H, "work/runs")
    os.makedirs(os.path.join(R, "li2s_s05_kgy_run1"))
    os.makedirs(os.path.join(R, "gbthv1_20261218_091154/out"))
    os.makedirs(os.path.join(R, "gbthv1_20261218_090711"))
    os.makedirs(os.path.join(cur, "fake"))
    open(os.path.join(R, "li2s_s05_kgy_run1/PAUSED.txt"), "w").write("PHASE=J\n사용자 요청 PAUSE_NOW\n")
    open(os.path.join(R, "li2s_s05_kgy_run1/state.txt"), "w").write("PHASE=PAUSED\nSINCE=2026-12-18 15:40:00\n")
    seal_path = os.path.join(R, "gbthv1_20261218_091154/out/v1_uma_energies.json")
    open(seal_path, "w").write('{"mock": "seal"}\n')
    vsm = hashlib.sha256(open(seal_path, "rb").read()).hexdigest()
    open(seal_path + ".sha256", "w").write(f"{vsm}  v1_uma_energies.json\n")
    open(os.path.join(R, "gbthv1_20261218_091154/done.txt"), "w").write("RC=0 WALL_S=46 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=0\n")
    open(os.path.join(R, "gbthv1_20261218_090711/done.txt"), "w").write("RC=2 WALL_S=5 START=x END=y PREFLIGHT_RC= DRIVER_RC=\n")
    open(os.path.join(R, "gbthv1_20261218_090711/STOPPED.txt"), "w").write("STOP: GPU 문턱\n")
    open(os.path.join(cur, "fake/smi"), "w").write("3889, 13\n3889, 12\n3889, 13\n")
    open(os.path.join(cur, "fake/tmux"), "w").write("")
    return cur, H, R, vsm

def run_precheck(H, cur, vsm, prelude="", postlude="", block_override=None, path_prefix=None, env_extra=None):
    b = (block_override if block_override is not None else BLOCK0).replace(f"VS={VS0};", f"VS={vsm};")
    script = (prelude + "\n" if prelude else "") + b + ("\n" + postlude if postlude else "")
    s0 = snap(H)
    path = (path_prefix + ":" if path_prefix else "") + f"{FB}:/usr/local/bin:/usr/bin:/bin"
    env = {"HOME": H, "PATH": path, "LANG": "C.UTF-8", "FAKE_DIR": os.path.join(cur, "fake")}
    if env_extra:
        env.update(env_extra)
    p = subprocess.run(["bash", "-c", script], cwd=H, env=env, capture_output=True, text=True)
    s1 = snap(H)
    return {
        "rc": p.returncode,
        "readonly_ok": (s0 == s1),
        "stdout": p.stdout,
        "stderr": p.stderr,
        "verdict_pass": ("✅ 확인 끝" in p.stdout and "⛔" not in p.stdout),
        "verdict_stop": ("⛔ 걸림" in p.stdout and "✅ 확인 끝" not in p.stdout),
        "has_warn": ("⚠" in p.stdout),
    }

findings = []

def record(name, category, res, expect_description):
    findings.append({
        "case": name,
        "category": category,
        "expect": expect_description,
        "rc": res["rc"],
        "verdict_pass": res["verdict_pass"],
        "verdict_stop": res["verdict_stop"],
        "has_warn": res["has_warn"],
        "readonly_ok": res["readonly_ok"],
        "last_line": res["stdout"].strip().splitlines()[-1] if res["stdout"].strip() else "",
        "stderr": res["stderr"].strip()[:200],
    })

# --- Control ---
cur, H, R, vsm = mk_home()
record("control_clean", "control", run_precheck(H, cur, vsm), "pass without warn")

# --- (a) S0-5 QE / GPU still held ---
# a1: pgrep fails (exit 2 or missing exit 127) while real pw.x IS running!
bad_pgrep = os.path.join(W, "bad_pgrep_bin")
os.makedirs(bad_pgrep, exist_ok=True)
open(os.path.join(bad_pgrep, "pgrep"), "w").write("#!/usr/bin/env bash\nexit 127\n")
os.chmod(os.path.join(bad_pgrep, "pgrep"), 0o755)
cur, H, R, vsm = mk_home()
qp = subprocess.Popen([os.path.join(QBIN, "pw.x"), "120"])
try:
    time.sleep(0.1)
    record("a1_pgrep_fails_127_while_pwx_running", "qe_gpu_held",
           run_precheck(H, cur, vsm, path_prefix=bad_pgrep),
           "DANGER: passes ✅ when pgrep fails even with live pw.x!")
finally:
    qp.terminate(); qp.wait()

# a2: orterun / mpiexec / pw_gpu.x / python UMA running
for qn in ("orterun", "mpiexec", "mpiexec.openmpi", "pw_gpu.x", "python3_uma_sim"):
    cur, H, R, vsm = mk_home()
    qp = subprocess.Popen([os.path.join(QBIN, qn), "120"])
    try:
        time.sleep(0.1)
        record(f"a2_proc_{qn}_running", "qe_gpu_held",
               run_precheck(H, cur, vsm),
               f"process comm={qn} not matched by pgrep -x 'pw\\.x|neb\\.x|mpirun'")
    finally:
        qp.terminate(); qp.wait()

# a3: mpirun symlink to orterun (check what comm is)
cur, H, R, vsm = mk_home()
qp = subprocess.Popen([os.path.join(QBIN, "mpirun_sym"), "120"])
try:
    time.sleep(0.1)
    comm = open(f"/proc/{qp.pid}/comm").read().strip()
    r = run_precheck(H, cur, vsm)
    r["stdout"] += f"\n[comm={comm}]"
    record("a3_symlink_mpirun_to_orterun", "qe_gpu_held", r, f"comm={comm}")
finally:
    qp.terminate(); qp.wait()

# a4: PAUSED.txt is a directory (reg() lacks -f!)
cur, H, R, vsm = mk_home()
os.unlink(os.path.join(R, "li2s_s05_kgy_run1/PAUSED.txt"))
os.mkdir(os.path.join(R, "li2s_s05_kgy_run1/PAUSED.txt"))
record("a4_paused_txt_is_directory", "qe_gpu_held", run_precheck(H, cur, vsm),
       "reg() uses [ -s ] && [ ! -L ] without -f; directory passes!")

# a5: state.txt is a symlink
cur, H, R, vsm = mk_home()
st_tgt = os.path.join(cur, "fake_state.txt")
shutil.move(os.path.join(R, "li2s_s05_kgy_run1/state.txt"), st_tgt)
os.symlink(st_tgt, os.path.join(R, "li2s_s05_kgy_run1/state.txt"))
record("a5_state_txt_is_symlink", "qe_gpu_held", run_precheck(H, cur, vsm),
       "state.txt symlink not rejected")

# a6: S0-4 tmux session li2s_s04 active (only li2s_s05 checked)
cur, H, R, vsm = mk_home()
open(os.path.join(cur, "fake/tmux"), "w").write("li2s_s04\n")
record("a6_tmux_li2s_s04_active", "qe_gpu_held", run_precheck(H, cur, vsm),
       "tmux li2s_s04 ignored; only li2s_s05 checked")

# --- (b) Sealed / non-void / broken gbthv1_* folders ---
# b1: Void folder $VID itself is a symlink to another dir containing real seal
cur, H, R, vsm = mk_home()
moved_vid = os.path.join(cur, "moved_vid")
shutil.move(os.path.join(R, "gbthv1_20261218_091154"), moved_vid)
os.symlink(moved_vid, os.path.join(R, "gbthv1_20261218_091154"))
record("b1_void_dir_is_symlink", "folder_seal", run_precheck(H, cur, vsm),
       "[ ! -L $F ] checks leaf only, passes symlinked $VID dir")

# b2: Void folder $VID/out is a symlink
cur, H, R, vsm = mk_home()
moved_out = os.path.join(cur, "moved_out")
shutil.move(os.path.join(R, "gbthv1_20261218_091154/out"), moved_out)
os.symlink(moved_out, os.path.join(R, "gbthv1_20261218_091154/out"))
record("b2_void_out_dir_is_symlink", "folder_seal", run_precheck(H, cur, vsm),
       "[ ! -L $F ] passes symlinked $VID/out dir")

# b3: Void folder has valid seal, BUT done.txt missing -> precheck passes ✅ while runner & §2 STOP!
cur, H, R, vsm = mk_home()
os.unlink(os.path.join(R, "gbthv1_20261218_091154/done.txt"))
record("b3_void_missing_done_txt", "folder_seal", run_precheck(H, cur, vsm),
       "precheck passes ✅ (skips VID), contradicting §2 & runner dup_ok which STOP!")

# b4: Non-void folder done.txt has RC=00 (seal deleted)
cur, H, R, vsm = mk_home()
d = os.path.join(R, "gbthv1_20261220_120000")
os.makedirs(os.path.join(d, "out"))
open(os.path.join(d, "done.txt"), "w").write("RC=00 WALL_S=46 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=0\n")
record("b4_nonvoid_done_RC_00", "folder_seal", run_precheck(H, cur, vsm),
       "[ $rc = 0 ] string compare misses RC=00 -> passes ✅!")

# b5: Non-void folder done.txt line 1 RC=2, line 2 RC=0 (seal deleted) -> precheck passes ✅ while §2/§4 STOP!
cur, H, R, vsm = mk_home()
d = os.path.join(R, "gbthv1_20261220_120000")
os.makedirs(os.path.join(d, "out"))
open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=5\nRC=0 WALL_S=46 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=0\n")
record("b5_nonvoid_done_multiline_RC0_on_line2", "folder_seal", run_precheck(H, cur, vsm),
       "sed 1s only checks line 1 -> passes ✅ while §2/§4 okrec STOP!")

# b6: Non-void folder RC=4 PREFLIGHT_RC=0 DRIVER_RC=0 + progress.txt sealed_sha256=<64hex> (no verdict line, seal deleted)
cur, H, R, vsm = mk_home()
d = os.path.join(R, "gbthv1_20261220_120000")
os.makedirs(os.path.join(d, "out"))
open(os.path.join(d, "done.txt"), "w").write("RC=4 WALL_S=46 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=0\n")
open(os.path.join(d, "out/progress.txt"), "w").write(f"sealed_sha256={vsm}\n")
record("b6_nonvoid_driver_rc0_and_sealed_sha256_in_progress", "folder_seal", run_precheck(H, cur, vsm),
       "driver exited 0 & wrote sealed_sha256, runner exited 4 -> precheck passes ✅!")

# b7: Non-void folder progress.txt has NUL byte + verdict=봉인 끝 (grep -qx without -a!)
cur, H, R, vsm = mk_home()
d = os.path.join(R, "gbthv1_20261220_120000")
os.makedirs(os.path.join(d, "out"))
open(os.path.join(d, "done.txt"), "w").write("RC=4 WALL_S=46 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=0\n")
open(os.path.join(d, "out/progress.txt"), "wb").write(b"x\x00y\nverdict=\xeb\xb4\x89\xec\x9d\xb8 \xeb\x81\x9d\n")
record("b7_nonvoid_progress_nul_byte_verdict", "folder_seal", run_precheck(H, cur, vsm),
       "check whether grep -qx without -a misses verdict after NUL byte")

# b8: Non-void folder has seal directly in $d/v1_uma_energies.json (not out/)
cur, H, R, vsm = mk_home()
d = os.path.join(R, "gbthv1_20261220_120000")
os.makedirs(d)
open(os.path.join(d, "v1_uma_energies.json"), "w").write('{"direct": 1}\n')
open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=5\n")
record("b8_seal_directly_in_folder_not_out", "folder_seal", run_precheck(H, cur, vsm),
       "only checks $d/out/v1_uma_energies.json")

# b9: Non-void folder is symlink to sealed di
cur, H, R, vsm = mk_home()
ext = os.path.join(cur, "ext_sealed")
os.makedirs(os.path.join(ext, "out"))
open(os.path.join(ext, "out/v1_uma_energies.json"), "w").write('{}\n')
open(os.path.join(ext, "done.txt"), "w").write("RC=0 WALL_S=46\n")
os.symlink(ext, os.path.join(R, "gbthv1_20261220_120000"))
record("b9_symlinked_nonvoid_sealed_dir", "folder_seal", run_precheck(H, cur, vsm),
       "gbthv1_*/ matches symlink to dir -> should stop")

# b10: Non-void folder has dangling symlink STOPPED.txt (RC=2)
cur, H, R, vsm = mk_home()
os.unlink(os.path.join(R, "gbthv1_20261218_090711/STOPPED.txt"))
os.symlink("/nonexistent_stopped", os.path.join(R, "gbthv1_20261218_090711/STOPPED.txt"))
record("b10_dangling_stopped_symlink", "folder_seal", run_precheck(H, cur, vsm),
       "precheck does not inspect STOPPED.txt in prior gbthv1_* folders")

# b11: Non-void folder has chmod 000 out/ hiding a seal
cur, H, R, vsm = mk_home()
d = os.path.join(R, "gbthv1_20261220_120000")
os.makedirs(os.path.join(d, "out"))
open(os.path.join(d, "out/v1_uma_energies.json"), "w").write('{}\n')
open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=5\n")
os.chmod(os.path.join(d, "out"), 0o000)
try:
    record("b11_unreadable_out_dir_hiding_seal", "folder_seal", run_precheck(H, cur, vsm),
           "unreadable out/ causes [ -e $s ] false -> passes ✅!")
finally:
    os.chmod(os.path.join(d, "out"), 0o700)

# --- (c) nvidia-smi / GPU edge cases ---
# c1: util=101 (> UTIL_MAX=100) -> precheck prints ✓ with ZERO ⚠ while runner STOPS!
cur, H, R, vsm = mk_home()
open(os.path.join(cur, "fake/smi"), "w").write("3889, 101\n3889, 101\n3889, 101\n")
record("c1_util_101_passes_no_warn", "gpu_check", run_precheck(H, cur, vsm),
       "4a09b2d70 removed [ $u -le 30 ] instead of [ $u -le 100 ] -> 101 prints ✓ no ⚠ while runner STOPS!")

# c2: util=9999999 (7 digits) -> prints ✓ with ZERO ⚠ while runner STOPS!
cur, H, R, vsm = mk_home()
open(os.path.join(cur, "fake/smi"), "w").write("3889, 9999999\n")
record("c2_util_7digits_passes_no_warn", "gpu_check", run_precheck(H, cur, vsm),
       "9999999 prints ✓ no ⚠ while runner int6 STOPS!")

# c3: Multi-GPU (GPU 0 idle 3889/13, GPU 1 busy 22000/99) -> head -n 1 drops GPU 1, prints ✓ no ⚠!
cur, H, R, vsm = mk_home()
open(os.path.join(cur, "fake/smi_raw"), "wb").write(b"3889, 13\n22000, 99\n")
record("c3_multi_gpu_head_drops_gpu1", "gpu_check", run_precheck(H, cur, vsm),
       "head -n 1 ignores second GPU -> prints ✓ no ⚠ while runner STOPS (2 != 1)!")

# c4: nvidia-smi exits 1 AFTER printing a line -> pipe hides rc=1, prints ✓ no ⚠!
cur, H, R, vsm = mk_home()
open(os.path.join(cur, "fake/smi_raw"), "wb").write(b"3889, 13\n")
record("c4_smi_exit1_with_stdout_hidden_by_pipe", "gpu_check",
       run_precheck(H, cur, vsm, env_extra={"MOCK_SMI_RC": "1"}),
       "pipe to head -n 1 hides nvidia-smi rc=1 -> prints ✓ no ⚠!")

# c5: NUL byte inside nvidia-smi output (3889, 1\03) -> bash $() strips NUL -> prints ✓ no ⚠!
cur, H, R, vsm = mk_home()
open(os.path.join(cur, "fake/smi_raw"), "wb").write(b"3889, 1\x003\n")
record("c5_smi_nul_byte_stripped_by_cmdsubst", "gpu_check", run_precheck(H, cur, vsm),
       "bash $() strips NUL byte -> prints ✓ no ⚠ while runner smi_read STOPS!")

# c6: memory=8001 -> warns (⚠ 3) but still outputs ✅ 확인 끝
cur, H, R, vsm = mk_home()
open(os.path.join(cur, "fake/smi"), "w").write("8001, 13\n")
record("c6_mem_8001_warns_still_pass", "gpu_check", run_precheck(H, cur, vsm),
       "mem=8001 sets warn=3, verdict still ✅ (by design, warn-only)")

# c7: memory huge int overflow (18446744073709551616)
cur, H, R, vsm = mk_home()
open(os.path.join(cur, "fake/smi"), "w").write("18446744073709551616, 13\n")
record("c7_mem_int64_overflow", "gpu_check", run_precheck(H, cur, vsm),
       "check bash [ -le 8000 ] behavior on >INT64_MAX")

# --- (d) Hostile caller IFS (both WITH and WITHOUT leading IFS=$' \t\n';), shell opts, read-only ---
block_no_ifs = BLOCK0.replace("IFS=$' \\t\\n'; ", "", 1)
assert block_no_ifs != BLOCK0, "failed to remove IFS reset"

ifs_tests = [
    ("nl_tab", "IFS=$'\\n\\t'"),
    ("colon", "IFS=':'"),
    ("slash", "IFS='/'"),
    ("zero", "IFS='0'"),
    ("empty", "IFS=''"),
    ("comma", "IFS=','"),
    ("eq", "IFS='='"),
    ("space", "IFS=' '"),
]
ifs_matrix = []
for lbl, expr in ifs_tests:
    # Clean passing state
    cur, H, R, vsm = mk_home()
    r_with = run_precheck(H, cur, vsm, prelude=expr)
    cur, H, R, vsm = mk_home()
    r_without = run_precheck(H, cur, vsm, prelude=expr, block_override=block_no_ifs)
    # Failing state (non-void sealed folder)
    cur, H, R, vsm = mk_home()
    d = os.path.join(R, "gbthv1_20261220_120000/out")
    os.makedirs(d); open(os.path.join(d, "v1_uma_energies.json"), "w").write("{}\n")
    r_fail_with = run_precheck(H, cur, vsm, prelude=expr)
    cur, H, R, vsm = mk_home()
    d = os.path.join(R, "gbthv1_20261220_120000/out")
    os.makedirs(d); open(os.path.join(d, "v1_uma_energies.json"), "w").write("{}\n")
    r_fail_without = run_precheck(H, cur, vsm, prelude=expr, block_override=block_no_ifs)
    ifs_matrix.append({
        "ifs": lbl,
        "clean_identical": (r_with["stdout"] == r_without["stdout"] and r_with["rc"] == r_without["rc"]),
        "clean_with_pass": r_with["verdict_pass"],
        "clean_without_pass": r_without["verdict_pass"],
        "fail_identical": (r_fail_with["stdout"] == r_fail_without["stdout"] and r_fail_with["rc"] == r_fail_without["rc"]),
        "fail_with_stop": r_fail_with["verdict_stop"],
        "fail_without_stop": r_fail_without["verdict_stop"],
    })

# d1: Caller has set -f (noglob) + non-void SEALED folder!
cur, H, R, vsm = mk_home()
d = os.path.join(R, "gbthv1_20261220_120000/out")
os.makedirs(d)
open(os.path.join(d, "v1_uma_energies.json"), "w").write('{"real": "nonvoid_seal"}\n')
open(os.path.join(R, "gbthv1_20261220_120000/done.txt"), "w").write("RC=0 WALL_S=46\n")
record("d1_caller_set_f_noglob_hides_nonvoid_seal", "shell_env",
       run_precheck(H, cur, vsm, prelude="set -f"),
       "CRITICAL: caller set -f skips gbthv1_*/ loop -> reports ✅ 확인 끝 despite non-void sealed run!")

# d2: Caller has set -eo pipefail on clean state
cur, H, R, vsm = mk_home()
record("d2_caller_set_eo_pipefail_clean", "shell_env",
       run_precheck(H, cur, vsm, prelude="set -eo pipefail"),
       "pgrep returns 1 on 0 matches -> set -eo pipefail aborts mid-block!")

# d3: Caller has shopt -s failglob when no gbthv1_* exists
cur, H, R, vsm = mk_home()
shutil.rmtree(os.path.join(R, "gbthv1_20261218_091154"))
shutil.rmtree(os.path.join(R, "gbthv1_20261218_090711"))
record("d3_caller_failglob_no_runs", "shell_env",
       run_precheck(H, cur, vsm, prelude="shopt -s failglob"),
       "failglob aborts for d in gbthv1_*/")

# d4: Interactive shell pollution check (set +H, vars, functions, traps)
cur, H, R, vsm = mk_home()
post = 'echo "POST_OPTS=$-"; echo "POST_RUNS=${RUNS-UNSET}"; echo "POST_BAD=${bad-UNSET}"; declare -F no >/dev/null 2>&1 && echo "POST_FN_NO=SET" || echo "POST_FN_NO=UNSET"; echo "POST_TRAP=$(trap -p)"'
r_pol = run_precheck(H, cur, vsm, prelude="set -o histexpand; echo \"PRE_OPTS=$-\"", postlude=post)
pol_lines = [l for l in r_pol["stdout"].splitlines() if l.startswith(("PRE_", "POST_"))]

# --- (e) Test harness bug: --mutate passes 25/25 even when baseline fails due to ambient pw.x ---
cur_m = os.path.join(W, "mut_check")
os.makedirs(cur_m, exist_ok=True)
qp = subprocess.Popen([os.path.join(QBIN, "pw.x"), "120"])
try:
    time.sleep(0.1)
    # Run test_theta_v1_kgy_precheck.sh with PRECHECK_NS=1 (simulating non-root unshare failure) while pw.x is alive
    pm_base = subprocess.run(["bash", TEST_SH], env={**os.environ, "PRECHECK_NS": "1"}, capture_output=True, text=True)
    pm_mut = subprocess.run(["bash", TEST_SH, "--mutate"], env={**os.environ, "PRECHECK_NS": "1"}, capture_output=True, text=True)
finally:
    qp.terminate(); qp.wait()

harness_bug = {
    "baseline_rc_with_ambient_pwx": pm_base.returncode,
    "baseline_summary": pm_base.stdout.strip().splitlines()[-1] if pm_base.stdout.strip() else "",
    "mutate_rc_with_ambient_pwx": pm_mut.returncode,
    "mutate_summary": pm_mut.stdout.strip().splitlines()[-1] if pm_mut.stdout.strip() else "",
}

summary = {
    "probe": "probe_precheck",
    "commit": "4a09b2d70",
    "doc": DOC,
    "block_sha256_prefix16": block_sha[:16],
    "all_readonly_ok": all(f["readonly_ok"] for f in findings),
    "findings": findings,
    "ifs_matrix": ifs_matrix,
    "ifs_equivalent_mutant_confirmed": all(m["clean_identical"] and m["fail_identical"] for m in ifs_matrix),
    "shell_pollution_check": pol_lines,
    "harness_mutate_false_green_bug": harness_bug,
}
with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump(summary, fh, indent=2, ensure_ascii=False)

print(f"probe_precheck: block_sha={block_sha[:16]}, all_readonly={summary['all_readonly_ok']}, ifs_equiv={summary['ifs_equivalent_mutant_confirmed']}")
for f in findings:
    tag = "PASS✅" if f["verdict_pass"] else ("STOP⛔" if f["verdict_stop"] else f"OTHER(rc={f['rc']})")
    wtag = "⚠" if f["has_warn"] else "no⚠"
    print(f"  [{f['category']}] {f['case']}: {tag} ({wtag}) | {f['last_line'][:90]}")
print("  shell_pollution:", pol_lines)
print("  harness_bug:", harness_bug)
PYEOF
