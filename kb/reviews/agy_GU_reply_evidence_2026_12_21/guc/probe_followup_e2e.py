#!/usr/bin/env python3
"""Follow-up E2E verification probe:
  1. §4 L890 run.pid FIFO hang check (strict 3s timeout)
  2. §2 & §4 gq RC=0\\xff repro + verify LC_ALL=C fix catches both RC=0\\xff and UTF-8 verdict
  3. §4-1 E2E h64 + DG under shopt -s nocasematch + uppercase sha256sum
  4. §5 E2E with real git repo under shopt -s nocasematch (uppercase VOID SHA + uppercase h64)
  5. Exact tracebacks for theta_v1_kgy_pins.py nested GK_PINS non-str values and dup key
Strict hygiene: RFC test addresses / fake users (alice) / fake paths only.
"""
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time

REPO = "/tmp/gu_review_7c8400ae7"
DOC = os.path.join(REPO, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
PINS_PY = os.path.join(REPO, "tools/wad/theta_v1_kgy_pins.py")
PYTHON = "/tmp/venv_agy_theta/bin/python"

def extract_fences(path):
    lines = open(path, encoding="utf-8").read().splitlines(True)
    in_b, buf, out = False, [], []
    for ln in lines:
        if not in_b and ln == "```bash\n":
            in_b, buf = True, []
        elif in_b and ln == "```\n":
            in_b = False
            out.append("".join(buf))
        elif in_b:
            buf.append(ln)
    return out

S2, S4, S41, S5 = extract_fences(DOC)
VOID_NAME = "gbthv1_20261218_091154"
VOID_SEAL_ORIG = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"
SEAL_BYTES = b'{"mock_void_seal": true}\n'
SEAL_SHA = hashlib.sha256(SEAL_BYTES).hexdigest()
LIVE_ID = "20261221_063048"
LIVE_SEAL_BYTES = b'{"mock_live_seal": true}\n'
LIVE_SEAL_SHA = hashlib.sha256(LIVE_SEAL_BYTES).hexdigest()

out = {}

# 1. §4 L890 run.pid as FIFO (strict 3s timeout)
tmp = tempfile.mkdtemp(prefix="gu_fup1_")
try:
    home = os.path.join(tmp, "home_alice")
    runs = os.path.join(home, "work", "runs")
    fbin = os.path.join(tmp, "fakebin")
    os.makedirs(runs, exist_ok=True)
    os.makedirs(fbin, exist_ok=True)
    open(os.path.join(fbin, "tmux"), "w").write("#!/usr/bin/env bash\necho \"can't find session\" >&2\nexit 1\n")
    os.chmod(os.path.join(fbin, "tmux"), 0o755)
    vd = os.path.join(runs, VOID_NAME)
    os.makedirs(os.path.join(vd, "out"), exist_ok=True)
    open(os.path.join(vd, "out", "v1_uma_energies.json"), "wb").write(SEAL_BYTES)
    open(os.path.join(vd, "done.txt"), "w").write("RC=0 WALL_S=1\n")
    jd = os.path.join(runs, f"gbthv1_{LIVE_ID}")
    os.makedirs(os.path.join(jd, "out"), exist_ok=True)
    os.makedirs(os.path.join(jd, "in"), exist_ok=True)
    open(os.path.join(jd, "out", "v1_uma_energies.json"), "wb").write(LIVE_SEAL_BYTES)
    open(os.path.join(jd, "done.txt"), "w").write("RC=0 WALL_S=1\n")
    os.mkfifo(os.path.join(jd, "run.pid"))

    t0 = time.monotonic()
    try:
        p = subprocess.run(
            ["bash", "-c", S4.replace(VOID_SEAL_ORIG, SEAL_SHA)],
            cwd=home,
            env={"HOME": home, "PATH": f"{fbin}:/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8"},
            capture_output=True, text=True, timeout=3,
        )
        out["s4_run_pid_fifo"] = {"timed_out": False, "rc": p.returncode, "elapsed_s": round(time.monotonic()-t0, 3), "stdout_tail": p.stdout[-200:]}
    except subprocess.TimeoutExpired as e:
        out["s4_run_pid_fifo"] = {"timed_out": True, "elapsed_s": round(time.monotonic()-t0, 3), "stdout_tail": (e.stdout.decode("utf-8","replace") if e.stdout else "")[-200:]}
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# 2. Verify grep -aqE '^RC=0([^0-9]|$)' on RC=0\xff under C.UTF-8 vs LC_ALL=C (and verdict=봉인 끝 under LC_ALL=C)
tmp = tempfile.mkdtemp(prefix="gu_fup2_")
try:
    f_done = os.path.join(tmp, "done.txt")
    f_prog = os.path.join(tmp, "progress.txt")
    open(f_done, "wb").write(b"RC=0\xffWALL_S=1\n")
    open(f_prog, "wb").write("verdict=봉인 끝\n".encode("utf-8"))
    r_utf8 = subprocess.run(["grep", "-aqE", "--", "^RC=0([^0-9]|$)", f_done], env={"LC_ALL": "C.UTF-8", "PATH": "/usr/bin:/bin"})
    r_c = subprocess.run(["grep", "-aqE", "--", "^RC=0([^0-9]|$)", f_done], env={"LC_ALL": "C", "PATH": "/usr/bin:/bin"})
    r_prog_c = subprocess.run(["grep", "-aqE", "--", "^verdict=봉인 끝", f_prog], env={"LC_ALL": "C", "PATH": "/usr/bin:/bin"})
    out["grep_invalid_utf8_fix_check"] = {
        "rc0_0xff_under_C_UTF8_rc": r_utf8.returncode,
        "rc0_0xff_under_LC_ALL_C_rc": r_c.returncode,
        "verdict_utf8_under_LC_ALL_C_rc": r_prog_c.returncode,
    }
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# 3. §4-1 E2E dg() with uppercase sha256sum and uppercase DG under shopt -s nocasematch
tmp = tempfile.mkdtemp(prefix="gu_fup3_")
try:
    home = os.path.join(tmp, "home_alice")
    fbin = os.path.join(tmp, "fakebin")
    os.makedirs(fbin, exist_ok=True)
    open(os.path.join(fbin, "sha256sum"), "w").write("#!/usr/bin/env bash\n/usr/bin/sha256sum \"$@\" | tr 'a-f' 'A-F'\n")
    os.chmod(os.path.join(fbin, "sha256sum"), 0o755)

    w = os.path.join(home, "work", "wt_gbth")
    os.makedirs(w, exist_ok=True)
    def g(*a):
        return subprocess.run(["git", "-C", w, *a], capture_output=True, text=True, check=True).stdout.strip()
    g("init", "-b", "claude/evac-2026-12-16")
    g("config", "user.name", "gbthv1")
    g("config", "user.email", "gbthv1@localhost")
    open(os.path.join(w, "README.md"), "w").write("base\n")
    g("add", "README.md")
    g("commit", "-m", "base")
    dst = f"db/raw/dem_req03_gb_theta_v1_kgy_{LIVE_ID}"
    os.makedirs(os.path.join(w, dst), exist_ok=True)
    open(os.path.join(w, dst, "v1_uma_energies.json"), "wb").write(LIVE_SEAL_BYTES)
    g("add", dst)
    m1 = f"DEM 03 theta V1 (kgy RTX 3090): UMA single-point seal and run records (run {LIVE_ID}, home path redacted)"
    m2 = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
    m3 = "Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs"
    g("commit", "-m", m1, "-m", m2, "-m", m3)
    c_sha = g("rev-parse", "HEAD")
    g("update-ref", f"refs/gbthv1/collect/{LIVE_ID}", c_sha)
    ls_tree = subprocess.run(["git", "-C", w, "ls-tree", "-r", "--full-tree", c_sha, "--", dst], capture_output=True, check=True).stdout
    dg_upper = hashlib.sha256(ls_tree).hexdigest().upper()

    r_41_def = subprocess.run(
        ["bash", "-c", f"ID={LIVE_ID}; DG={dg_upper}\n{S41}"],
        cwd=home, env={"HOME": home, "PATH": f"{fbin}:/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8"},
        capture_output=True, text=True,
    )
    r_41_nc = subprocess.run(
        ["bash", "-c", f"shopt -s nocasematch\nID={LIVE_ID}; DG={dg_upper}\n{S41}"],
        cwd=home, env={"HOME": home, "PATH": f"{fbin}:/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8"},
        capture_output=True, text=True,
    )
    out["s41_e2e_nocasematch_upper_h64"] = {
        "default_passed_stage1": "✓ 로컬 회수 커밋" in r_41_def.stdout,
        "default_stop": next((l for l in r_41_def.stdout.splitlines() if "⛔" in l), ""),
        "nocasematch_passed_stage1": "✓ 로컬 회수 커밋" in r_41_nc.stdout,
        "nocasematch_stdout_lines": [l for l in r_41_nc.stdout.splitlines() if "✓" in l or "⛔" in l],
    }
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# 4. Exact full traceback for GK_PINS_REL non-string value and duplicate key in theta_v1_kgy_pins.py
tmp = tempfile.mkdtemp(prefix="gu_fup4_")
try:
    r = os.path.join(tmp, "repo")
    shutil.copytree(os.path.join(REPO, "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25"),
                    os.path.join(r, "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25"))
    for rel in [
        "tools/wad/run_gb_theta_uma_kgy.sh", "tools/wad/gb_theta_uma.py",
        "tools/wad/gb_csl_bicrystal.py", "tools/wad/gb_rigid_separation.py",
        "tools/wad/relax_uma_d3.py", "tools/wad/se_sym_slab.py",
        "tools/wad/build_aprime_interfaces.py", "tools/wad/gb_relax_parent_proofs.py",
        "db/properties/uma_checkpoint_provenance_2026_09_13.json",
        "kb/reviews/codex_GK_evidence_2026_12_15/pins.json",
        "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json",
        "db/governance/decisions.json",
        "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md",
    ]:
        src = os.path.join(REPO, rel)
        if os.path.exists(src):
            dst = os.path.join(r, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
    gk_path = os.path.join(r, "kb/reviews/codex_GK_evidence_2026_12_15/pins.json")
    open(gk_path, "w").write(json.dumps({"sha256": {"tools/wad/gb_theta_uma.py": 123}}))
    p = subprocess.run([PYTHON, PINS_PY, "--check", "--repo", r], capture_output=True, text=True)
    out["pins_gk_nested_int_traceback"] = {"rc": p.returncode, "stderr": p.stderr}

    gk_orig = json.load(open(os.path.join(REPO, "kb/reviews/codex_GK_evidence_2026_12_15/pins.json")))
    raw = '{"sha256": {"tools/wad/gb_theta_uma.py": "0000000000000000000000000000000000000000000000000000000000000000", "tools/wad/gb_theta_uma.py": "' + gk_orig["sha256"]["tools/wad/gb_theta_uma.py"] + '"}}'
    open(gk_path, "w").write(raw)
    p2 = subprocess.run([PYTHON, PINS_PY, "--check", "--repo", r], capture_output=True, text=True)
    out["pins_gk_dup_key"] = {"rc": p2.returncode, "stdout": p2.stdout.strip()}
finally:
    shutil.rmtree(tmp, ignore_errors=True)

with open("/tmp/gu_probe_C/probe_followup_results.json", "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
