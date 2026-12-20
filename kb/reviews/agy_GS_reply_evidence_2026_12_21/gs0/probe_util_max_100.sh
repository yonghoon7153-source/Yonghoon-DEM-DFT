#!/usr/bin/env bash
# probe_util_max_100.sh — Adversarial red-team probe of 12-21 UTIL_MAX=100 change at 4a09b2d70
set -u
export PATH="/tmp/venv_agy_theta/bin:$PATH"
PY=/tmp/venv_agy_theta/bin/python
REPO=/tmp/gs_review_4a09b2d70
RUNNER=$REPO/tools/wad/run_gb_theta_uma_kgy.sh
WATCH=$REPO/tools/wad/watch_gb_theta_uma_ibb.sh
OUT_JSON=/tmp/gs_probe_0/probe_util_max_100.json
W=/tmp/gs_probe_0/work_util
rm -rf "$W"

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
RMSG='Process-level GPU information is restricted.'

cp "$REPO"/tools/wad/*.py "$RT/tools/wad/"
cp "$RUNNER" "$RT/tools/wad/run_gb_theta_uma_kgy.sh"
cp -r "$REPO/db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25" "$RT/db/inputs/dem_req03_gb_sep_2026_12_07/"
cp "$REPO/db/raw/dem_req03_gb_sep_010_398866"/[0-9][0-9]_*.in \
   "$REPO/db/raw/dem_req03_gb_sep_010_398866/manifest.json" \
   "$REPO/db/raw/dem_req03_gb_sep_010_398866/SHA256SUMS" \
   "$RT/db/raw/dem_req03_gb_sep_010_398866/"

# Create fast-sleep runner variant (UTIL_EVERY=0 only, leaving UTIL_MAX=100 & all logic untouched)
# AND verify exact original runner on boundary cases too!
sed 's/UTIL_EVERY=5/UTIL_EVERY=0/' "$RT/tools/wad/run_gb_theta_uma_kgy.sh" > "$RT/tools/wad/run_fast.sh"

truncate -s "$CK_BYTES" "$H/.cache/fairchem/models--facebook--UMA/snapshots/s0/checkpoints/uma-s-1p1.pt"

cat > "$W/bin/sha256sum" <<EOF
#!/usr/bin/env bash
if [ \$# = 1 ] && [ "\${1##*/}" = uma-s-1p1.pt ]; then echo "$CK  \$1"; exit 0; fi
exec "$sha_real" "\$@"
EOF
cat > "$W/bin/tmux" <<'EOF'
#!/usr/bin/env bash
exit 1
EOF
cat > "$W/bin/nvidia-smi" <<'EOF'
#!/usr/bin/env bash
M="$MOCK_DIR"
case "$*" in
  *memory.total*)
    if [ -e "$M/q_raw" ]; then cat "$M/q_raw"; exit "${MOCK_Q_RC:-0}"; fi
    cat "$M/gpu"; exit 0;;
  *query-compute-apps*)
    printf '%s\n' 'Process-level GPU information is restricted.'; exit 1;;
  *memory.used,utilization.gpu*)
    n=$(( $(cat "$M/sc" 2>/dev/null || echo 0) + 1 ))
    echo "$n" > "$M/sc"
    if [ -e "$M/sraw_$n" ]; then cat "$M/sraw_$n"; exit 0; fi
    if [ -e "$M/sraw_all" ]; then cat "$M/sraw_all"; exit 0; fi
    line=$(sed -n "${n}p" "$M/samples")
    [ -n "$line" ] || line=$(tail -n 1 "$M/samples")
    printf '%s\n' "$line"; exit 0;;
  *index,memory.used*) echo "0, 3812"; exit 0;;
  *index,utilization.gpu*) echo "0, 62"; exit 0;;
  *) exit 1;;
esac
EOF
cat > "$H/apps/miniforge3/envs/uma/bin/python" <<EOF
#!/usr/bin/env bash
if [ "\$1" = -I ] && [ "\$2" = -c ]; then case \$3 in
  *θV1-판-탐침*) printf 'python=3.11.15\ntorch=2.8.0+cu128\nfairchem-core=2.21.0\nase=3.29.0\nnumpy=2.4.6\ncuda=1\n'; exit 0;;
  *θV1-결박-탐침*) printf 'bind_ckpt=%s\nbind_fairchem=2.21.0\nbind_weights_match=True\nbind_aux=ok\nbind_secs=0\n' "$CK"; exit 0;;
  *봉인\ 칸*) exec "$PY" "\$@";;
esac; fi
# Mock driver for --run test
if [ "\$1" = -I ] && [ "\$2" = -u ]; then
  drv=\$3; shift 3
  if [ "\$1" = v1-run ]; then
    out=""; pre=0
    while [ \$# -gt 0 ]; do
      case \$1 in --out) out=\$2; shift 2;; --preflight) pre=1; shift;; *) shift;; esac
    done
    [ "\$pre" = 1 ] && exit 0
    drv_sha=\$("$sha_real" < "\$drv" | cut -c1-64)
    mkdir -p "\$out"
    printf '{"driver_sha256":"%s","calc":{"checkpoint_sha256":"%s","loaded_checkpoint_sha256":"%s","checkpoint":{"sha256":"%s","source":"loaded_calc"}}}\n' \
      "\$drv_sha" "$CK" "$CK" "$CK" > "\$out/v1_uma_energies.json"
    s1=\$("$sha_real" < "\$out/v1_uma_energies.json" | cut -c1-64)
    printf '%s  v1_uma_energies.json\n' "\$s1" > "\$out/v1_uma_energies.json.sha256"
    printf 'sealed_sha256=%s\nverdict=봉인 끝\n' "\$s1" > "\$out/progress.txt"
    exit 0
  fi
fi
exit 1
EOF
chmod +x "$W/bin/sha256sum" "$W/bin/tmux" "$W/bin/nvidia-smi" "$H/apps/miniforge3/envs/uma/bin/python"

"$PY" - "$W" "$H" "$M" "$RT" "$REPO" "$WATCH" "$OUT_JSON" <<'PYEOF'
import hashlib, json, os, re, shutil, subprocess, sys

W, H, M, RT, REPO, WATCH, OUT_JSON = sys.argv[1:8]
RN_FAST = os.path.join(RT, "tools/wad/run_fast.sh")
RN_ORIG = os.path.join(RT, "tools/wad/run_gb_theta_uma_kgy.sh")

env_base = {
    "HOME": H,
    "PATH": f"{W}/bin:/usr/local/bin:/usr/bin:/bin",
    "LANG": "C.UTF-8",
    "MOCK_DIR": M,
}

def clear_mock():
    for f in os.listdir(M):
        os.unlink(os.path.join(M, f))
    open(os.path.join(M, "gpu"), "w").write("0, NVIDIA GeForce RTX 3090, 3812, 24576\n")

def test_sample(name, gpu_line=None, samples=None, raw_bytes=None, sraw_idx=None, expect_rc=None, use_orig=False):
    clear_mock()
    if gpu_line is not None:
        open(os.path.join(M, "gpu"), "w").write(gpu_line)
    if samples is not None:
        open(os.path.join(M, "samples"), "w").write("\n".join(samples) + "\n")
    if raw_bytes is not None:
        fname = f"sraw_{sraw_idx}" if sraw_idx else "sraw_all"
        open(os.path.join(M, fname), "wb").write(raw_bytes)
    script = RN_ORIG if use_orig else RN_FAST
    p = subprocess.run(["bash", script, "--check"], env=env_base, capture_output=True, text=True)
    ok = (expect_rc is None) or (p.returncode == expect_rc)
    return {
        "case": name,
        "rc": p.returncode,
        "expect_rc": expect_rc,
        "pass": ok,
        "key_line": next((l for l in p.stdout.splitlines() if "⛔" in l or "제한 갈래 ✓" in l), p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""),
    }

cases = []
# Valid cases
cases.append(test_sample("util_62_65_57_kgy_actual", samples=["4382, 62", "4382, 65", "4382, 57"], expect_rc=0))
cases.append(test_sample("util_100_used_8000", gpu_line="0, NVIDIA GeForce RTX 3090, 8000, 24576\n",
                         samples=["8000, 100", "8000, 100", "8000, 100"], expect_rc=0))
cases.append(test_sample("util_0", samples=["3800, 0", "3800, 0", "3800, 0"], expect_rc=0))
cases.append(test_sample("util_00", samples=["3800, 00", "3800, 00", "3800, 00"], expect_rc=0))
cases.append(test_sample("util_000100_6digits", samples=["3800, 000100", "3800, 000100", "3800, 000100"], expect_rc=0))
cases.append(test_sample("util_trailing_space", samples=["3800, 50 ", "3800, 50 ", "3800, 50 "], expect_rc=0))

# Octal & threshold & malformed rejection cases (MUST STOP -> rc=1)
cases.append(test_sample("util_101", samples=["3800, 0", "3800, 0", "3800, 101"], expect_rc=1))
cases.append(test_sample("util_0101_octal_trap", samples=["3800, 0101", "3800, 0", "3800, 0"], expect_rc=1))
cases.append(test_sample("util_0000100_7digits", samples=["3800, 0000100"], expect_rc=1))
cases.append(test_sample("util_neg1", samples=["3800, -1"], expect_rc=1))
cases.append(test_sample("util_plus50", samples=["3800, +50"], expect_rc=1))
cases.append(test_sample("util_50_0_float", samples=["3800, 50.0"], expect_rc=1))
cases.append(test_sample("util_NA", samples=["3800, N/A"], expect_rc=1))
cases.append(test_sample("util_bracket_NA", samples=["3800, [N/A]"], expect_rc=1))
cases.append(test_sample("util_not_supported", samples=["3800, [Not Supported]"], expect_rc=1))
cases.append(test_sample("util_empty_field", samples=["3800, "], expect_rc=1))
cases.append(test_sample("util_trailing_CR", raw_bytes=b"3800, 50\r\n", expect_rc=1))
cases.append(test_sample("util_extra_comma", samples=["3800, 50, 1"], expect_rc=1))
cases.append(test_sample("util_missing_line_empty", raw_bytes=b"", expect_rc=1))
cases.append(test_sample("util_two_lines", raw_bytes=b"3800, 50\n3800, 50\n", expect_rc=1))
cases.append(test_sample("util_double_newline", raw_bytes=b"3800, 50\n\n", expect_rc=1))
cases.append(test_sample("util_inner_space", samples=["3800, 5 0"], expect_rc=1))
cases.append(test_sample("util_tab", raw_bytes=b"3800,\t50\n", expect_rc=1))
cases.append(test_sample("used_8001_card_util_50", gpu_line="0, NVIDIA GeForce RTX 3090, 8001, 24576\n",
                         samples=["3800, 50", "3800, 50", "3800, 50"], expect_rc=1))
cases.append(test_sample("used_8001_sample2_util_50", samples=["3800, 50", "8001, 50", "3800, 50"], expect_rc=1))

# Test a full --run under UTIL_MAX=100 (util=62/65/57) and check node.txt / gates.txt / done.txt / chain.log / watch / §4 regexes!
clear_mock()
open(os.path.join(M, "samples"), "w").write("4382, 62\n4382, 65\n4382, 57\n")
# Compute PC for run_fast.sh? Wait: code_copy copies REPO/tools/wad/run_gb_theta_uma_kgy.sh (RN_ORIG),
# so let's compute PC for RN_ORIG and run RN_FAST? No, run_fast is only for --check; for --run let's use RN_FAST
# by temporarily copying RN_FAST over RN_ORIG inside our isolated $RT copy!
shutil.copy2(RN_FAST, RN_ORIG)
code_files = [
    "tools/wad/run_gb_theta_uma_kgy.sh",
    "tools/wad/gb_theta_uma.py",
    "tools/wad/gb_csl_bicrystal.py",
    "tools/wad/gb_rigid_separation.py",
    "tools/wad/relax_uma_d3.py",
    "tools/wad/se_sym_slab.py",
]
pin_lines = []
shas = {}
for rel in code_files:
    h = hashlib.sha256(open(os.path.join(RT, rel), "rb").read()).hexdigest()
    shas[rel] = h
    pin_lines.append(f"{h}  {rel}\n")
PC = hashlib.sha256("".join(pin_lines).encode()).hexdigest()
run_id = "20261221_070000"
# Need git repo in RT so git rev-parse HEAD works like real kgy
subprocess.run(["git", "-C", RT, "init", "-q"], check=True)
subprocess.run(["git", "-C", RT, "config", "user.email", "test@example.invalid"], check=True)
subprocess.run(["git", "-C", RT, "config", "user.name", "test"], check=True)
subprocess.run(["git", "-C", RT, "add", "."], check=True)
subprocess.run(["git", "-C", RT, "commit", "-q", "-m", "mock"], check=True)

prun = subprocess.run(["bash", RN_ORIG, "--run", run_id, PC], env=env_base, capture_output=True, text=True)
rdir = os.path.join(H, "work/runs", f"gbthv1_{run_id}")
node_txt = open(os.path.join(rdir, "node.txt"), encoding="utf-8").read() if os.path.exists(os.path.join(rdir, "node.txt")) else ""
gates_txt = open(os.path.join(rdir, "gates.txt"), encoding="utf-8").read() if os.path.exists(os.path.join(rdir, "gates.txt")) else ""
done_raw = open(os.path.join(rdir, "done.txt"), "rb").read() if os.path.exists(os.path.join(rdir, "done.txt")) else b""
chain_log = open(os.path.join(rdir, "chain.log"), encoding="utf-8").read() if os.path.exists(os.path.join(rdir, "chain.log")) else ""

# Check §4 exact regexes against done.txt and node.txt
T_RE = rb"[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9][+-](0[0-9]|1[0-4])[0-5][0-9]"
s4_done_ok = bool(re.fullmatch(rb"RC=0 WALL_S=[0-9]+ START=" + T_RE + rb" END=" + T_RE + rb" PREFLIGHT_RC=0 DRIVER_RC=0\n", done_raw))
drv_sha = shas["tools/wad/gb_theta_uma.py"]
run_sha = shas["tools/wad/run_gb_theta_uma_kgy.sh"]
node_lines = node_txt.splitlines()
s4_node_ok = (
    sum(1 for l in node_lines if l.startswith("commit ")) == 1
    and any(re.fullmatch(rf"commit [0-9a-f]{{40}} · 드라이버 sha256 {drv_sha}", l) for l in node_lines)
    and sum(1 for l in node_lines if l.startswith("실행기 sha256 ")) == 1
    and f"실행기 sha256 {run_sha}" in node_lines
    and sum(1 for l in node_lines if l.startswith("코드 사본 sha256 목록 ")) == 1
    and f"코드 사본 sha256 목록 {PC} (블록 핀 · 시작 직전 다시 대조)" in node_lines
    and sum(1 for l in node_lines if "MODE=" in l) == 1
    and any(re.fullmatch(r"MODE=v1-run PLANE=- CPU=[0-9]+ HF_HUB_OFFLINE=1", l) for l in node_lines)
)

# Run watch_gb_theta_uma_ibb.sh --kgy <run_id> on this completed run
pwatch = subprocess.run(
    ["bash", WATCH, "--kgy", run_id],
    env={**env_base, "WATCH_DRV": os.path.join(RT, "tools/wad/gb_theta_uma.py")},
    capture_output=True, text=True
)
watch_restricted_line = next((l for l in pwatch.stdout.splitlines() if "제한 갈래" in l), "")
chain_restricted_lines = [l for l in chain_log.splitlines() if "제한 갈래" in l]
gates_restricted_lines = [l for l in gates_txt.splitlines() if "제한 갈래" in l]
node_restricted_lines = [l for l in node_lines if "제한 갈래" in l]

# Verify decisions.json digest for D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off
sys.path.insert(0, os.path.join(REPO, "tools/sdcp"))
import prereg_ratify
decs = json.load(open(os.path.join(REPO, "db/governance/decisions.json"), encoding="utf-8"))["decisions"]
d_amend6 = next(d for d in decs if d.get("id") == "D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off")
want_dig = "sha256:" + prereg_ratify.decision_digest(d_amend6)
got_dig = d_amend6.get("ratification", {}).get("decision_digest")

# Check r45g stale '31' in original runne
orig_text = open(os.path.join(REPO, "tools/wad/run_gb_theta_uma_kgy.sh"), encoding="utf-8").read()
r45g_lines = [l for l in orig_text.splitlines() if "r45g" in l or "0\\n0\\n0\\n0\\n0\\n31\\n" in l]

summary = {
    "probe": "probe_util_max_100",
    "commit": "4a09b2d70",
    "sample_cases_total": len(cases),
    "sample_cases_passed": sum(1 for c in cases if c["pass"]),
    "sample_cases_failed": [c for c in cases if not c["pass"]],
    "sample_cases": cases,
    "run_62_65_57": {
        "rc": prun.returncode,
        "s4_done_regex_ok": s4_done_ok,
        "s4_node_regex_ok": s4_node_ok,
        "gates_restricted_lines": gates_restricted_lines,
        "node_restricted_lines": node_restricted_lines,
        "chain_restricted_lines": chain_restricted_lines,
        "watch_rc": pwatch.returncode,
        "watch_restricted_line": watch_restricted_line,
        "chain_claims_no_other_calc_via_util": any("사용률) 으로 남의 계산 없음" in l for l in chain_restricted_lines),
        "watch_claims_no_other_calc_via_util": "사용률 표본으로 남의 계산이 없다고 봤다" in watch_restricted_line,
    },
    "decision_amend6_digest": {
        "got": got_dig,
        "computed": want_dig,
        "match": got_dig == want_dig,
        "decision_state": d_amend6.get("decision_state"),
        "status": d_amend6.get("status"),
        "ratification_state": d_amend6.get("ratification", {}).get("state"),
        "results_seen": d_amend6.get("results_seen"),
    },
    "r45g_stale_31_lines": r45g_lines,
}

with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump(summary, fh, indent=2, ensure_ascii=False)

print(f"probe_util_max_100: samples {summary['sample_cases_passed']}/{summary['sample_cases_total']}, run_rc={prun.returncode}, s4_done={s4_done_ok}, s4_node={s4_node_ok}, digest_match={got_dig == want_dig}")
print("  chain_restricted:", chain_restricted_lines[0] if chain_restricted_lines else "NONE")
print("  watch_restricted:", watch_restricted_line)
PYEOF
