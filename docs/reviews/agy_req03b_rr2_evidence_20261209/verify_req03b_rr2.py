#!/usr/bin/env python3
"""Independent verification script for REQ03B-RR2-1209 (narrow recheck R1-R8).

Modes:
  - Repo-only mode (default): deterministic S1-S6 checks requiring only the git repo.
  - Full mode (--traces-zip <ZIP> --lmp <lmp_serial>): adds S7 (54/54 non-regression vs d94c55861
    using ONLY the 4 geometry caches, zero reading of 12-07 54-run values) and S8 (real lmp_serial
    245-sphere fixture, dynamics 3/3 byte equality, 4-atom PBC zeta=0 & 245-sphere zeta=0 ledger_reg,
    real dt_precheck path-leak check; add --real-dt-pin to also run full 10k-step L12 dt pin check).

Public-repo hygiene: zero host paths, zero timestamps/wall-clock timings, LF only, deterministic.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import importlib.util
import json
import math
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
DT_PIN = REPO / "docs/data/req03_trackb_pellet_20261207/dt_energy_precheck.json"
REG_DOC = REPO / "docs/reviews/req03b_rerun_registration_20261209.md"
IBB_BLOCK = REPO / "docs/reviews/req03b_rerun_20261209/ibb_block.txt"
NOTE_0730 = REPO / "docs/collab/agy_to_claude/20261209-0730_req03b-rr-p1-fix-and-v2-block.md"
NOTE_0712 = REPO / "docs/collab/agy_to_claude/20261209-0712_intake-req03b-rr-and-w1e-rii.md"

EXPECTED_SHA256 = {
    "scripts/req03_trackb_pellet_runner.py": "e28abed0f3db94354dd0bd57ee64b8032a8c6a43c3ca2f3ea3bad3e0f5c7a2f4",
    "scripts/make_req03b_rerun_ibb_block.py": "804f74828b7dfbac0ac40b046fdc06c45d67e0db4aced9796ea54efc168a1100",
    "docs/reviews/req03b_rerun_20261209/ibb_block.txt": "14f0d3ccb2ae56f9042cc8e68d6da2f6887b3e7bba117597c2294f31d8141d0f",
    "scripts/req03_trackb_bpm_mapping.py": "7769c6e93a41352df4f0b0b19663469293a18e7ef01500032e9597232602eff8",
}
EXPECTED_BLOCK_MD5 = "f58564667b79148cee689900247f5b54"
EXPECTED_BLOCK_BYTES = 183444
EXPECTED_LMP_SHA256 = "228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67"
EXPECTED_ZIP_SHA256 = "0d66f1cc509561d263e165d12f8be0ebbbb78b8a6aa7c0d263d9f218c9a065d7"

sys.path.insert(0, str(SCRIPTS))
import make_req03b_rerun_ibb_block as MKB  # noqa: E402
import req03_trackb_pellet_runner as R  # noqa: E402
import test_req03b_rerun_runner as T  # noqa: E402


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def md5_file(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def write_custom_fake_lmp(path: Path, mode: str) -> Path:
    """Minimal deterministic fake LAMMPS for testing all 6 fixture refusal modes."""
    body = f'''#!/usr/bin/env python3
import math, sys
from pathlib import Path

mode = {mode!r}
if "-h" in sys.argv:
    print("BPM package available")
    sys.exit(0)
cwd = Path.cwd()
in_text = (cwd / "in.pellet").read_text(encoding="utf-8")
has_engpot = "bond/local dist engpot" in in_text
# Parse geometry basics from pellet.data
n_atoms = 245
n_bonds = 686
with open(cwd / "pellet.data", encoding="utf-8") as fh:
    for ln in fh:
        sp = ln.split()
        if len(sp) == 2 and sp[1] == "atoms":
            n_atoms = int(sp[0])
        elif len(sp) == 2 and sp[1] == "bonds":
            n_bonds = int(sp[0])

# Write trace.txt (load steps 0..1000 every 20, unload 1020..2000 every 20)
lines = ["step lx ly fz_top fz_bot sxx syy szz nbonds ke pe\\n"]
A0 = 6.3 * 6.3
for st in range(0, 2001, 20):
    eff_st = st if st <= 1000 else (2000 - st)
    eps = 2e-6 * eff_st
    if mode == "eeff_window_na":
        nb = n_bonds if st < 40 else n_bonds - 5  # early break before 4 pts
    else:
        nb = n_bonds
    if mode == "lateral_reg_na":
        sig_mpa = 5000.0 * eps  # 5 GPa -> max sigma_zz <= 1.5 MPa < 2 MPa
    else:
        sig_mpa = 12235.0 * eps
    fz = sig_mpa * A0 * 1000.0
    pe = 0.5 * sig_mpa * eps * A0 * 3.6 * 1000.0
    lines.append(f"{{st}} 6.3 6.3 {{fz:.12g}} {{fz:.12g}} 0 0 {{sig_mpa:.12g}} {{nb}} 0 {{pe:.12g}}\\n")
    if st > 0 and st < 2000 and st != 1000:
        lines.append(f"{{st}} 6.3 6.3 {{fz:.12g}} {{fz:.12g}} 0 0 {{sig_mpa:.12g}} {{nb}} 0 {{pe:.12g}}\\n")
(cwd / "trace.txt").write_text("".join(lines), encoding="utf-8", newline="\\n")

# Write bond.dump and bond100.dump
def write_bond_dump(fname: str, step_stride: int, include_engpot: bool) -> None:
    out = []
    for st in range(0, 2001, step_stride):
        nb = 2
        hdr = "ITEM: ENTRIES c_bprop[1] c_bprop[2] c_bl2[1] c_bl2[2]" if include_engpot else "ITEM: ENTRIES c_bprop[1] c_bprop[2] c_bl2[1]"
        out.append(f"ITEM: TIMESTEP\\n{{st}}\\nITEM: NUMBER OF ENTRIES\\n{{nb}}\\nITEM: BOX BOUNDS pp pp ff\\n0 6.3\\n0 6.3\\n-2 8.6\\n{{hdr}}\\n")
        for idx, (a, b) in enumerate(((1, 2), (1, 8)), 1):
            if not include_engpot:
                out.append(f"{{a}} {{b}} 0.9\\n")
            else:
                if mode == "all_zero":
                    e = "0"
                elif mode == "pbc_corrupt":
                    e = "1.352878e9" if (idx == 2) else ("0" if st == 0 else "1.0")
                elif mode == "nonfinite":
                    e = "nan" if (st > 0 and idx == 1) else "0"
                else:
                    e = "0" if st == 0 else "1.0"
                out.append(f"{{a}} {{b}} 0.9 {{e}}\\n")
    (cwd / fname).write_text("".join(out), encoding="utf-8", newline="\\n")

write_bond_dump("bond.dump", 400, False)
write_bond_dump("bond100.dump", 100, has_engpot and mode != "missing")

# Write pos.dump and posfine.dump
def write_pos_dump(fname: str, stride: int) -> None:
    out = []
    for st in range(0, 2001, stride):
        out.append(f"ITEM: TIMESTEP\\n{{st}}\\nITEM: NUMBER OF ATOMS\\n{{n_atoms}}\\nITEM: BOX BOUNDS pp pp ff\\n0 6.3\\n0 6.3\\n-2 8.6\\nITEM: ATOMS id x y z\\n")
        for aid in range(1, n_atoms + 1):
            out.append(f"{{aid}} 1.0 1.0 1.0\\n")
    (cwd / fname).write_text("".join(out), encoding="utf-8", newline="\\n")

write_pos_dump("pos.dump", 2000)
write_pos_dump("posfine.dump", 200)
(cwd / "log.lammps").write_text("LAMMPS\\n", encoding="utf-8", newline="\\n")
sys.exit(0)
'''
    path.write_text(body, encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return path


def run_s1() -> None:
    print("=== [S1] PINNED FILE SHA-256, MD5, --check, & -W default UNIT TESTS ===")
    for rel, exp in EXPECTED_SHA256.items():
        got = sha256_file(REPO / rel)
        assert got == exp, f"SHA mismatch {rel}: {got} != {exp}"
        print(f"  FILE {rel:50s} sha256={got} MATCH")
    b_md5 = md5_file(IBB_BLOCK)
    b_len = len(IBB_BLOCK.read_bytes())
    assert b_md5 == EXPECTED_BLOCK_MD5 and b_len == EXPECTED_BLOCK_BYTES
    print(f"  BLOCK ibb_block.txt bytes={b_len} md5={b_md5} MATCH")

    r_chk = subprocess.run(
        [sys.executable, "-W", "default", str(SCRIPTS / "make_req03b_rerun_ibb_block.py"), "--check"],
        capture_output=True, text=True, check=False,
    )
    assert r_chk.returncode == 0 and "OK block in sync" in r_chk.stdout and "Warning" not in r_chk.stderr
    print(f"  BLOCK_CHECK rc={r_chk.returncode} out={r_chk.stdout.strip()!r} warnings=0")

    for name, argv, expect_n in (
        ("test_req03b_rerun_runner.py", [str(SCRIPTS / "test_req03b_rerun_runner.py"), "--selftest"], 39),
        ("test_req03b_rerun_ibb_block.py", [str(SCRIPTS / "test_req03b_rerun_ibb_block.py"), "--selftest"], 11),
        ("test_req03_trackb.py", [str(SCRIPTS / "test_req03_trackb.py")], 6),
    ):
        r = subprocess.run([sys.executable, "-W", "default"] + argv, capture_output=True, text=True, check=False)
        m = re.search(r"Ran (\d+) tests", r.stderr)
        n_ran = int(m.group(1)) if m else -1
        warn_cnt = r.stderr.count("Warning:")
        assert r.returncode == 0 and n_ran == expect_n and warn_cnt == 0, f"{name} failed: rc={r.returncode} n={n_ran} warn={warn_cnt}"
        print(f"  TEST {name:32s} ran={n_ran}/{expect_n} rc={r.returncode} warnings={warn_cnt} OK")


def run_s2() -> None:
    print("\n=== [S2] R2: ALL 6 FIXTURE REFUSAL MODES & MUTATION M6 ===")
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        for mode, expect_reason in (
            ("all_zero", "engpot_all_zero"),
            ("pbc_corrupt", "engpot_pbc_corrupt"),
            ("nonfinite", "engpot_nonfinite"),
            ("missing", "engpot_missing"),
            ("eeff_window_na", "eeff_window_N/A"),
            ("lateral_reg_na", "lateral_reg_N/A"),
        ):
            flmp = write_custom_fake_lmp(td_p / f"lmp_{mode}.py", mode)
            fx = R.run_grammar_fixture(str(flmp), td_p / f"out_{mode}", 1e-5, "test", with_engpot=True)
            assert fx["status"] == "technical_failure" and fx["reason"] == expect_reason, f"{mode}: {fx}"
            print(f"  FIXTURE_REFUSE {mode:16s} status={fx['status']} reason={fx['reason']} OK")

        # Mutation M6: restore old filter allowing all_zero -> runner tests must FAIL
        mut_dir = td_p / "m6"
        mut_dir.mkdir()
        for fn in ("req03_trackb_pellet_runner.py", "req03_trackb_bpm_mapping.py", "test_req03b_rerun_runner.py"):
            shutil.copy(SCRIPTS / fn, mut_dir / fn)
        src = (mut_dir / "req03_trackb_pellet_runner.py").read_text(encoding="utf-8")
        old_ln = 'elif with_engpot and res["engpot_status"] != "ok":'
        mut_ln = 'elif with_engpot and res["engpot_status"] in ("missing", "nonfinite"):'
        assert old_ln in src
        (mut_dir / "req03_trackb_pellet_runner.py").write_text(src.replace(old_ln, mut_ln, 1), encoding="utf-8")
        rm6 = subprocess.run([sys.executable, str(mut_dir / "test_req03b_rerun_runner.py"), "--selftest"], capture_output=True, text=True)
        m_fail = re.search(r"FAILED \(failures=(\d+)", rm6.stderr)
        assert rm6.returncode != 0 and m_fail and int(m_fail.group(1)) >= 1
        print(f"  MUTATION_M6 rc={rm6.returncode} failures={m_fail.group(1)} CAUGHT")


def run_s3() -> None:
    print("\n=== [S3] R3 & R4: PATH SANITIZATION, 3-AXIS RESUME MISMATCH, & TRUNCATED JSON RESUME ===")
    home_sample = f"RuntimeError: failed in {Path.home()}/req03b_rerun/out/S101"
    s_home = R._sanitize_error(home_sample, ("/tmp/sample_out",))
    assert str(Path.home()) not in s_home
    s_scratch = R._sanitize_error("RuntimeError: /scratch/user_x/req03b/in.pellet failed")
    assert "/scratch/" not in s_scratch and "user_x" not in s_scratch
    two_seg = "/" + "home" + "/other_acct"
    s_twoseg = R._sanitize_error(f"RuntimeError: {two_seg} failed")
    twoseg_leaked = "other_acct" in s_twoseg
    print(f"  SANITIZE home_scrubbed={str(Path.home()) not in s_home} scratch_3seg_scrubbed={'user_x' not in s_scratch} p3_03_twoseg_outside_home_remains={twoseg_leaked}")

    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        env = T.make_rerun_inputs(td_p / "inp")
        lmp_f = T.write_fake_lmp(td_p / "flmp")
        sp_ok = td_p / "sc_ok.json"
        sp_ok.write_text(json.dumps(T.default_scenario(T.make_lattice_geom())), encoding="utf-8")
        base_env = dict(os.environ, FAKE_LMP_SCENARIO=str(sp_ok))
        out_r = td_p / "res_test"
        base_argv = [
            sys.executable, str(SCRIPTS / "req03_trackb_pellet_runner.py"),
            "--lmp", str(lmp_f), "--out-dir", str(out_r),
            "--lmp-sha256", sha256_file(lmp_f),
            "--geom-zip", str(env["zip"]), "--geom-zip-sha256", env["zip_sha"],
            "--dt-pin", str(env["dt"]), "--dt-pin-sha256", env["dt_sha"],
            "--rerun-record", "--smoke-test",
        ]
        r0 = subprocess.run(base_argv, capture_output=True, text=True, env=base_env)
        assert r0.returncode == 0
        (out_r / "registered/RERUN_DONE.json").unlink()
        (out_r / "S101_Cbulk.json").unlink()
        for axis, extra in (
            ("engpot", ["--no-engpot"]),
            ("vz_lin_height", ["--vz-lin-height", "H_free"]),
            ("ctrl_volume", ["--ctrl-volume", "bed"]),
        ):
            rx = subprocess.run(base_argv + extra, capture_output=True, text=True, env=base_env)
            assert rx.returncode == 2 and "RERUN STOP code=resume_mode_mismatch" in rx.stdout
            print(f"  RESUME_MISMATCH {axis:14s} rc={rx.returncode} code=resume_mode_mismatch OK")

        # Truncated main JSON and truncated registered JSON both recover cleanly
        (out_r / "S101_Cmean_A1.json").write_text("{truncated", encoding="utf-8")
        (out_r / "registered/S101_A1_a1.json").write_text("{truncated", encoding="utf-8")
        r_tr = subprocess.run(base_argv, capture_output=True, text=True, env=base_env)
        done_tr = json.loads((out_r / "registered/RERUN_DONE.json").read_text(encoding="utf-8"))
        assert r_tr.returncode == 0 and done_tr["n_main_done"] == 5
        leftover_tmps = list(out_r.rglob("*.tmp.*"))
        assert not leftover_tmps
        print(f"  TRUNCATED_JSON_RESUME main+registered rc={r_tr.returncode} n_main_done={done_tr['n_main_done']} tmp_leftovers={len(leftover_tmps)} OK")


def run_s4() -> None:
    print("\n=== [S4] R5: LATERAL SENSITIVITY ON N/A & SEPARATION_REG LOAD-PHASE GUARD ===")
    g_dummy = [
        {"step": 0, "rows": [[0, 12.0, 12.0, 0.0, 0.0, 0.0, 0.0, 0.0, 10, 0.0, 0.0]]},
        {"step": 20, "rows": [[20, 12.0, 12.0, 200000.0, 200000.0, 0.001, 0.001, 0.0, 10, 0.0, 0.0]]},
        {"step": 40, "rows": [[40, 12.0, 12.0, 220000.0, 220000.0, 0.001, 0.001, 0.0, 10, 0.0, 0.0]]},
        {"step": 60, "rows": [[60, 12.0, 12.0, 240000.0, 240000.0, 0.001, 0.001, 0.0, 10, 0.0, 0.0]]},
    ]
    v_few, s_few, _ = R.registered_lateral_qc(g_dummy, 3, 3, A0=144.0, Lz_bed=12.0, dz_fn=lambda st: 1e-4 * st)
    v_na, s_na, _ = R.registered_lateral_qc(g_dummy, 3, None, A0=144.0, Lz_bed=12.0, dz_fn=lambda st: 1e-4 * st)
    g_nan = json.loads(json.dumps(g_dummy))
    for k in (1, 2, 3):
        g_nan[k]["rows"][0][3] = g_nan[k]["rows"][0][4] = 400000.0
    g_nan[3]["rows"][0][5] = float("nan")
    v_nf, s_nf, _ = R.registered_lateral_qc(g_nan, 3, 3, A0=144.0, Lz_bed=12.0, dz_fn=lambda st: 1e-4 * st)
    want_keys = ["box_basis", "floor_1MPa", "floor_3MPa", "post_rows_only", "pre_rows_only"]
    assert v_few["status"] == "N/A" and sorted(s_few.keys()) == want_keys
    assert v_nf["status"] == "N/A" and sorted(s_nf.keys()) == want_keys
    assert v_na["status"] == "N/A" and s_na == {}
    print(f"  LAT_SENS fewer_steps={sorted(s_few.keys())} nonfinite={sorted(s_nf.keys())} eeff_na={sorted(s_na.keys())} OK")


def run_s5() -> None:
    print("\n=== [S5] R6: ibb_block.txt OPERATIONAL FEATURES & P3-03 WATCH QUOTE CHECK ===")
    txt = IBB_BLOCK.read_text(encoding="utf-8")
    job = MKB.extract_job_script(txt)
    checks = {
        "sinfo_fail_closed": "sinfo -p cpu" in job and "sinfo 실패" in job,
        "watch_30s": "watch -n 30" in job,
        "do_job_chk_code_and_bpm": "chk_code" in job.split("do_job()")[1] and "grep -q 'BPM'" in job.split("do_job()")[1],
        "do_job_node_env": "node_env.json" in job and "ldd_sonames" in job and "os.path.basename" in job,
        "do_status_summary": all(k in job.split("do_status()")[1] for k in ("dt_pin_check.json", "fixture_no_engpot", "SHA256SUMS", "legacy_compare_counts.json")),
        "do_bundle_excludes_fixture_raw_logs": "find fixture/raw fixture_no_engpot/raw" in job and "-name SHA256SUMS -o -name lateral_rows.csv" in job,
    }
    for k, ok in checks.items():
        assert ok, f"ibb_block missing {k}"
        print(f"  IBB_BLOCK {k:38s} ok={ok}")
    watch_lines = [ln.strip() for ln in job.splitlines() if "watch -n 30" in ln]
    # Check whether inner quotes around $USER are preserved when echoed
    r_echo = subprocess.run(["bash", "-c", watch_lines[0]], capture_output=True, text=True, check=True)
    print(f"  P3-03_WATCH_ECHO rendered={r_echo.stdout.strip()!r}")


def run_s6() -> None:
    print("\n=== [S6] R8: DOC-VS-CODE pbc_corrupt THRESHOLDS, TEST-NAME AUDIT, & HYGIENE SWEEP ===")
    runner_src = (SCRIPTS / "req03_trackb_pellet_runner.py").read_text(encoding="utf-8")
    reg_txt = REG_DOC.read_text(encoding="utf-8")
    code_thr = [ln.strip() for ln in runner_src.splitlines() if "pe_tol =" in ln or "step0_max_engpot >" in ln]
    doc_thr = [ln.strip() for ln in reg_txt.splitlines() if "pbc_corrupt" in ln and "max(engpot)" in ln]
    assert "step0_max_engpot > 1e-9" in " ".join(code_thr) and "max(1e-6, 1e-3 *" in " ".join(code_thr)
    assert "max(engpot) > 1e-6 fJ" in " ".join(doc_thr) and "max(1e-3, 0.05" in " ".join(doc_thr)
    print("  P3-01_THRESHOLD_MISMATCH code=(1e-9, max(1e-6, 1e-3*|pe|)) vs doc=(1e-6, max(1e-3, 0.05*|pe|)) CONFIRMED")

    actual_tests = set()
    for tf in (SCRIPTS / "test_req03b_rerun_runner.py", SCRIPTS / "test_req03b_rerun_ibb_block.py"):
        actual_tests.update(re.findall(r"def (test_[A-Za-z0-9_]+)\(", tf.read_text(encoding="utf-8")))
    doc_refs = sorted(set(re.findall(r"`(test_[A-Za-z0-9_]+)`", reg_txt)))
    missing_refs = [t for t in doc_refs if t not in actual_tests]
    print(f"  P3-02_DOC_TEST_REFS total={len(doc_refs)} missing={len(missing_refs)} {missing_refs}")

    home_pat = "/" + "home" + "/[A-Za-z0-9._-]+"
    bad_pats = [
        ("host_path_or_email", re.compile(r"[A-Za-z]:\\Users\\|[A-Za-z]:/Users/|" + home_pat + r"|@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")),
        ("ip_addr", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
        ("model_id", re.compile(r"\b(?:claude|gpt|gemini)-\d", re.I)),
        ("bt64", re.compile(r"`[0-9a-f]{64}`")),
    ]
    for p in (
        SCRIPTS / "req03_trackb_pellet_runner.py",
        SCRIPTS / "make_req03b_rerun_ibb_block.py",
        IBB_BLOCK,
        SCRIPTS / "test_req03b_rerun_runner.py",
        SCRIPTS / "test_req03b_rerun_ibb_block.py",
        REG_DOC,
        NOTE_0730,
        NOTE_0712,
    ):
        raw = p.read_bytes()
        txt = raw.decode("utf-8")
        cr = raw.count(b"\r")
        hits = [(k, m.group(0)) for k, pat in bad_pats for m in pat.finditer(txt)]
        assert cr == 0 and not hits, f"Hygiene failure in {p.name}: cr={cr} hits={hits}"
        print(f"  HYGIENE {p.name:52s} CR={cr} HITS=0 OK")


def run_s7(traces_zip: Path, lmp_bin: Path) -> None:
    print("\n=== [S7] R7: 54/54 NON-REGRESSION VS d94c55861 (GEOM CACHE ONLY) & ldd CHECK ===")
    assert sha256_file(traces_zip) == EXPECTED_ZIP_SHA256, "traces zip sha256 mismatch"
    assert sha256_file(lmp_bin) == EXPECTED_LMP_SHA256, "lmp_serial sha256 mismatch"
    print("  INPUT_PINS traces_zip=MATCH lmp_serial=MATCH")

    p_ldd = subprocess.run(["ldd", str(lmp_bin)], capture_output=True, text=True, check=True)
    sonames = sorted({os.path.basename(ln.strip().split()[0]) for ln in p_ldd.stdout.splitlines() if ln.strip()})
    assert not any("/" in s for s in sonames)
    print(f"  LMP_LDD_SONAMES count={len(sonames)} any_slash=False sonames={sonames}")

    dt_pin = R.load_dt_pin(DT_PIN, sha256_file(DT_PIN))
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        old_src = subprocess.run(
            ["git", "-C", str(REPO), "show", "d94c55861:scripts/req03_trackb_pellet_runner.py"],
            capture_output=True, text=True, check=True,
        ).stdout
        (td_p / "old_runner.py").write_text(old_src, encoding="utf-8")
        shutil.copy(SCRIPTS / "req03_trackb_bpm_mapping.py", td_p / "req03_trackb_bpm_mapping.py")
        spec_old = importlib.util.spec_from_file_location("old_runner_d94", td_p / "old_runner.py")
        old_mod = importlib.util.module_from_spec(spec_old)
        spec_old.loader.exec_module(old_mod)

        # Read ONLY the 4 geometry caches from ZIP (zero 12-07 54-run values read)
        geoms = {}
        with zipfile.ZipFile(traces_zip) as z:
            for k, mem in R.GEOM_MEMBERS.items():
                geoms[k] = json.loads(z.read(mem).decode("utf-8"))

        cap_script = td_p / "cap_lmp.py"
        cap_script.write_text(
            "#!/usr/bin/env python3\nimport json, os, sys\nfrom pathlib import Path\n"
            "cap = Path(os.environ['CAP_DIR']); cwd = Path.cwd()\n"
            "(cap / 'argv.json').write_text(json.dumps(sys.argv[1:]))\n"
            "(cap / 'in.pellet').write_bytes((cwd / 'in.pellet').read_bytes())\n"
            "(cap / 'pellet.data').write_bytes((cwd / 'pellet.data').read_bytes())\n"
            "sys.exit(99)\n",
            encoding="utf-8",
        )
        cap_script.chmod(0o755)

        def_deck = def_data = def_argv = rr_on_ok = rr_off_ok = 0
        for s in R.build_54_matrix(smoke_only=False):
            s_use = dict(s)
            if s_use.get("unload_eps") == "AUTO":
                s_use["unload_eps"] = 0.004
            g = geoms[(s_use["geom_seed"], float(s_use.get("L0_um", 12.0)))]
            d = dt_pin["bpm_E_over_d"] if s_use.get("Kn_law") == "bpm_E_over_d" else dt_pin["flat_punch"]
            caps = {}
            for mode, mod, extra in (
                ("old", old_mod, {}),
                ("def", R, {}),
                ("rr_on", R, {"rerun": {"mode": "record_v1", "role": "main", "engpot": True}}),
                ("rr_off", R, {"rerun": {"mode": "record_v1", "role": "main", "engpot": False}}),
            ):
                cdir = td_p / f"c_{mode}"
                od = td_p / f"o_{mode}"
                for p in (cdir, od):
                    if p.exists():
                        shutil.rmtree(p)
                    p.mkdir()
                os.environ["CAP_DIR"] = str(cdir)
                s_m = dict(s_use)
                s_m.update(extra)
                try:
                    mod.run_single_pellet_arm(str(cap_script), s_m, g, d["dt_us"], d["dt_basis"], od)
                except RuntimeError:
                    pass
                caps[mode] = (
                    (cdir / "in.pellet").read_bytes(),
                    (cdir / "pellet.data").read_bytes(),
                    json.loads((cdir / "argv.json").read_text()),
                )
            if caps["old"][0] == caps["def"][0]:
                def_deck += 1
            if caps["old"][1] == caps["def"][1]:
                def_data += 1
            ao, ad = caps["old"][2], caps["def"][2]
            if ao[:3] == ad[:3] and Path(ao[3]).name == Path(ad[3]).name == "in.pellet" and len(ao) == len(ad) == 4:
                def_argv += 1
            for tag, expect_eng in (("rr_on", True), ("rr_off", False)):
                ol = caps["old"][0].decode().splitlines()
                rl = caps[tag][0].decode().splitlines()
                added = [ln for ln in rl if ln not in set(ol)]
                removed = [ln for ln in ol if ln not in set(rl)]
                ok_rec = (
                    caps["old"][1] == caps[tag][1]
                    and len(added) == 5 and len(removed) == 0
                    and caps[tag][2] == ["-log", "log.lammps", "-in", "in.pellet"]
                    and (("engpot" in added[0]) == expect_eng)
                )
                if ok_rec:
                    if expect_eng:
                        rr_on_ok += 1
                    else:
                        rr_off_ok += 1
        assert def_deck == 54 and def_data == 54 and def_argv == 54 and rr_on_ok == 54 and rr_off_ok == 54
        print(f"  DEFAULT_VS_d94c55861 deck={def_deck}/54 data={def_data}/54 argv={def_argv}/54 EXACT")
        print(f"  RERUN_5LINES_ONLY rr_on={rr_on_ok}/54 rr_off={rr_off_ok}/54 EXACT")


def run_s8(traces_zip: Path, lmp_bin: Path, real_dt_pin: bool) -> None:
    print("\n=== [S8] R1 & R7: REAL lmp_serial FIXTURE, DYNAMICS 3/3, 4-ATOM & 245-SPHERE ZETA=0 LEDGER ===")
    dt_pin = R.load_dt_pin(DT_PIN, sha256_file(DT_PIN))
    dt_fp, dt_fp_b = dt_pin["flat_punch"]["dt_us"], dt_pin["flat_punch"]["dt_basis"]

    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        fx_on = R.run_grammar_fixture(str(lmp_bin), td_p, dt_fp, dt_fp_b, with_engpot=True)
        fx_off = R.run_grammar_fixture(str(lmp_bin), td_p, dt_fp, dt_fp_b, with_engpot=False)
        assert fx_on["status"] == "technical_failure" and fx_on["reason"] == "engpot_pbc_corrupt"
        assert fx_off["status"] == "ok" and fx_off["engpot_status"] == "missing"
        assert fx_off["eeff_window_status"] == "ok" and fx_off["lateral_reg_status"] == "ok"
        print(
            f"  REAL_FIXTURE_ON  status={fx_on['status']} reason={fx_on['reason']} "
            f"step0_max={fx_on['engpot_step0_max_fJ']:.6e} step0_sum={fx_on['engpot_step0_sum_fJ']:.6e} "
            f"trace_pe0={fx_on['trace_pe_step0_fJ']:.1f} eeff={fx_on['eeff_window_status']} lat={fx_on['lateral_reg_status']}"
        )
        reg_off = json.loads((td_p / "fixture_no_engpot/registered/FIXTURE_grammar.json").read_text(encoding="utf-8"))
        # Independent recomputation of E_eff and lateral_reg directly from raw trace.txt
        tr_rows = [
            [float(x) for x in ln.split()]
            for ln in (td_p / "fixture_no_engpot/raw/FIXTURE_grammar/trace.txt").read_text(encoding="utf-8").splitlines()[1:]
            if ln.strip()
        ]
        by_step = []
        for r in tr_rows:
            st = int(round(r[0]))
            if not by_step or by_step[-1][0] != st:
                by_step.append((st, [r]))
            else:
                by_step[-1][1].append(r)
        A0, Lz_bed, H_eff = 6.3 * 6.3, 4.6, 3.6
        post_load = [grp[-1] for st, grp in by_step if st <= 1000]
        eps_arr = [2e-6 * r[0] for r in post_load]
        sig_arr = [0.5 * (r[3] + r[4]) / A0 * 1e-3 for r in post_load]
        win_idx = [i for i, e in enumerate(eps_arr) if e <= 3.0e-4]
        e_eff_ind = float(np.polyfit([eps_arr[i] for i in win_idx], [sig_arr[i] for i in win_idx], 1)[0]) * 1e-3
        e_eff_run = reg_off["E_eff_GPa_H_eff"]
        assert len(win_idx) == reg_off["eeff_window"]["n_points"] == 8
        assert abs(e_eff_ind - e_eff_run) < 1e-12
        # Independent lateral_reg using exact vz from registered JSON
        vz_fix = reg_off["plate_speed_um_per_us"]
        max_st_w = int(round(post_load[win_idx[-1]][0]))
        lat_ratios, lat_steps = [], set()
        for st, grp in by_step:
            if st > max_st_w:
                continue
            scale = (Lz_bed + 6.0) / (Lz_bed + vz_fix * st * dt_fp)
            for r in grp:
                szz = 0.5 * (r[3] + r[4]) / A0 * 1e-3
                if szz >= 2.0:
                    lat_ratios.append(max(abs(r[5] * scale), abs(r[6] * scale)) / abs(szz))
                    lat_steps.add(st)
        assert len(lat_steps) == reg_off["lateral_reg"]["steps_checked"] == 4
        assert abs(max(lat_ratios) - reg_off["lateral_reg"]["max_ratio"]) < 1e-24
        assert sorted(reg_off["lateral_sensitivity"].keys()) == ["box_basis", "floor_1MPa", "floor_3MPa", "post_rows_only", "pre_rows_only"]
        print(
            f"  REAL_FIXTURE_OFF status={fx_off['status']} n_pts={len(win_idx)} "
            f"E_eff_H_eff={e_eff_run:.9f} indep={e_eff_ind:.9f} diff={abs(e_eff_ind-e_eff_run):.3e} "
            f"steps_chk={len(lat_steps)} sens_keys=5/5"
        )

        # Real lmp_serial 245-sphere dynamics 3/3 byte-identical WITH vs WITHOUT 5 record lines (with_engpot=False)
        in_rec = (td_p / "fixture_no_engpot/raw/FIXTURE_grammar/in.pellet").read_text(encoding="utf-8")
        pdat = (td_p / "fixture_no_engpot/raw/FIXTURE_grammar/pellet.data").read_bytes()
        rec_lines = [ln for ln in in_rec.splitlines() if ln.startswith(("compute bl2 ", "dump dbon100 ", "dump_modify dbon100 ", "dump dposf ", "dump_modify dposf "))]
        assert len(rec_lines) == 5
        in_plain = "\n".join(ln for ln in in_rec.splitlines() if ln not in set(rec_lines)) + "\n"
        d_plain = td_p / "plain_dyn"
        d_plain.mkdir()
        (d_plain / "in.pellet").write_text(in_plain, encoding="utf-8", newline="\n")
        (d_plain / "pellet.data").write_bytes(pdat)
        rp = subprocess.run([str(lmp_bin), "-log", "none", "-in", "in.pellet"], cwd=d_plain, capture_output=True, text=True, check=True)
        assert rp.returncode == 0
        for fn, gz in (("trace.txt", False), ("bond.dump", True), ("pos.dump", True)):
            b_plain = (d_plain / fn).read_bytes()
            src_p = td_p / "fixture_no_engpot/raw/FIXTURE_grammar" / (fn + (".gz" if gz else ""))
            b_rec = gzip.decompress(src_p.read_bytes()) if gz else src_p.read_bytes()
            assert b_plain == b_rec, f"Dynamics mismatch in {fn}"
        print("  REAL_DYNAMICS_245_NO_ENGPOT trace.txt=EQUAL bond.dump=EQUAL pos.dump=EQUAL (3/3)")

        # Real lmp_serial 4-particle 2-bond (interior + x-PBC, zeta=0) full fracture
        r0_4 = math.hypot(0.3, 0.85)
        a_4 = math.sqrt(0.25 - 0.25 * r0_4 * r0_4)
        g4 = {
            "geom_seed": 0, "L0_um": 6.3, "lambda_expand": 1.0, "radius_rescale_factor": 1.0,
            "box_final_um": 6.3, "lz_bed_um": 2.3, "porosity_pct": 90.0, "porosity_definition": "4atom_pbc_test",
            "n_particles": 4, "n_bonds": 2, "coord_Z_mean": 1.0, "a_mean_um": a_4, "a_max_um": a_4, "a_min_um": a_4,
            "gen_elapsed_s": 0.0,
            "positions": [[2.0, 3.0, 0.5], [2.3, 3.0, 1.35], [6.15, 3.0, 0.5], [0.15, 3.0, 1.35]],
            "pairs": [[1, 2, r0_4, a_4, 0.85 / r0_4], [3, 4, r0_4, a_4, 0.85 / r0_4]],
        }
        e_rels = {}
        for tag, w_eng, omit_r in (("4atom_on", True, ""), ("4atom_off", False, "upstream_single_pbc_bug")):
            od = td_p / tag
            spec4 = {
                "run_id": tag, "geom_seed": 0, "arm": "C-mean_A1", "assign_seed": 1, "zeta_damp": 0.0, "rate_scale": 10.0,
                "rerun": {"mode": "record_v1", "role": "aux_zeta0", "engpot": w_eng, "engpot_omitted_reason": omit_r},
            }
            # Redirect stdout to keep output deterministic (no elapsed_s)
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                R.run_single_pellet_arm(str(lmp_bin), spec4, g4, dt_fp, dt_fp_b, od)
            reg4 = json.loads((od / "registered" / f"{tag}.json").read_text(encoding="utf-8"))
            led = reg4["ledger_reg"]
            e_check = led["W_ext_fJ"] - led["dKE_fJ"] - led["dPE_fJ"]
            assert led["status"] == "pe_release_only" and reg4["G_GB_reg_Jm2"] is None
            assert abs(led["E_release_from_pe_fJ"] - e_check) == 0.0
            e_rels[tag] = led["E_release_from_pe_fJ"]
            if tag == "4atom_on":
                assert reg4["engpot_status"] == "pbc_corrupt" and reg4["G_GB_reg_reason"] == "engpot_pbc_corrupt"
                tr4 = [list(map(float, ln.split())) for ln in (od / "raw/4atom_on/trace.txt").read_text().splitlines()[1:] if ln.strip()]
                last2 = [r for r in tr4 if int(round(r[8])) == 2][-1]
                pe_last2 = last2[10]
            else:
                assert reg4["engpot_status"] == "missing" and reg4["G_GB_reg_reason"] == "upstream_single_pbc_bug"
        assert e_rels["4atom_on"] == e_rels["4atom_off"]
        print(
            f"  REAL_4ATOM_ZETA0 sep=3200 E_rel_on={e_rels['4atom_on']:.9f} E_rel_off={e_rels['4atom_off']:.9f} "
            f"bitwise_eq=True pe_last_nb2={pe_last2:.6f} rel_gap={(e_rels['4atom_off']-pe_last2)/pe_last2:.3e}"
        )

        # Real lmp_serial 245-sphere zeta=0 full fracture
        od245 = td_p / "lat245_zeta0"
        spec245 = {
            "run_id": "LAT245_zeta0", "geom_seed": 0, "arm": "C-mean_A1", "assign_seed": 1,
            "zeta_damp": 0.0, "rate_scale": 35.0, "E_GPa": 44.12,
            "rerun": {"mode": "record_v1", "role": "aux_zeta0", "engpot": False, "engpot_omitted_reason": "upstream_single_pbc_bug"},
        }
        with contextlib.redirect_stdout(io.StringIO()):
            R.run_single_pellet_arm(str(lmp_bin), spec245, R._fixture_geometry(), dt_fp, dt_fp_b, od245)
        reg245 = json.loads((od245 / "registered/LAT245_zeta0.json").read_text(encoding="utf-8"))
        led245 = reg245["ledger_reg"]
        e245_chk = led245["W_ext_fJ"] - led245["dKE_fJ"] - led245["dPE_fJ"]
        g245_chk = e245_chk / A0 * 1e-3
        assert led245["status"] == "pe_release_only" and reg245["G_GB_reg_reason"] == "upstream_single_pbc_bug"
        assert abs(led245["E_release_from_pe_fJ"] - e245_chk) == 0.0
        assert abs(led245["G_release_from_pe_Jm2"] - g245_chk) == 0.0
        print(
            f"  REAL_245_ZETA0 sep={reg245['separation_reg']['step']} status={led245['status']} "
            f"E_rel={led245['E_release_from_pe_fJ']:.6f} G_rel={led245['G_release_from_pe_Jm2']:.6f} diff=0.0"
        )

        # Real lmp_serial dt_precheck path-leak check (fast fixture geom by default, or full L12 with --real-dt-pin)
        if real_dt_pin:
            with zipfile.ZipFile(traces_zip) as z:
                g101 = json.loads(z.read("pellet_54/geometries/go_s101_L12.json").decode("utf-8"))
            for kn in ("flat_punch", "bpm_E_over_d"):
                kd = td_p / f"_dt_precheck_{kn}"
                chk = R.run_dt_energy_precheck(str(lmp_bin), g101, Kn_law=kn, keep_dir=kd)
                p = dt_pin[kn]
                tr = next(t for t in chk["trials"] if t["div"] == p["div"])
                dt_same = (chk["T_b_min_ns"] * 1e-3) / float(p["div"]) == p["dt_us"]
                leaks = [f.name for f in sorted(kd.iterdir()) if str(td_p) in f.read_text(encoding="utf-8", errors="ignore")]
                assert dt_same and tr["pass"] and tr["fluct"] == p["fluct"] and not leaks
                print(f"  REAL_DT_PIN_L12 {kn:12s} dt_same={dt_same} fluct_diff={tr['fluct']-p['fluct']:.1f} exact=True path_leaks=[]")
        else:
            kd = td_p / "_dt_precheck_fixture"
            chk = R.run_dt_energy_precheck(str(lmp_bin), R._fixture_geometry(), Kn_law="flat_punch", keep_dir=kd)
            leaks = [f.name for f in sorted(kd.iterdir()) if str(td_p) in f.read_text(encoding="utf-8", errors="ignore")]
            assert not leaks and chk["chosen"]["div"] > 0
            print(f"  REAL_DT_PRECHECK_FIXTURE chosen_div={chk['chosen']['div']} path_leaks=[] OK")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--traces-zip", type=Path, default=None)
    ap.add_argument("--lmp", type=Path, default=None)
    ap.add_argument("--real-dt-pin", action="store_true")
    args = ap.parse_args()
    run_s1()
    run_s2()
    run_s3()
    run_s4()
    run_s5()
    run_s6()
    if args.traces_zip is not None and args.lmp is not None:
        run_s7(args.traces_zip, args.lmp)
        run_s8(args.traces_zip, args.lmp, args.real_dt_pin)
    print("\nALL_CHECKS_DONE status=OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
