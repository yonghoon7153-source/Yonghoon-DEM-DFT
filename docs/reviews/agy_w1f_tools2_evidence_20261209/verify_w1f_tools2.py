#!/usr/bin/env python3
"""Independent narrow-recheck verification & numerical cross-check for W1F-TOOLS2-1209.

Strictly deterministic (no wall-clock timings, no host paths, no git commit pins).
Local CPU unit & fake-Slurm checks only (0 GPU runs, 0 remote calls).
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_k] = "1"

import numpy as np  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
W1F_DIR = REPO / "docs" / "reviews" / "suyoung_3d_wave1f_m3_qual_20261209"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_am_benchmark as bm  # noqa: E402
import suyoung_3d_wave1f as w1f  # noqa: E402
import test_suyoung_3d_wave1f as tw  # noqa: E402


def _hashes(path: Path) -> tuple[int, str, str, int]:
    raw = path.read_bytes()
    return len(raw), hashlib.md5(raw).hexdigest(), hashlib.sha256(raw).hexdigest(), raw.count(b"\x0d")


def main() -> int:
    print("=== SECTION 1: TARGET FILES, LOCKED PRODUCER & PREREG ALIGNMENT ===")
    checks = [
        ("scripts/suyoung_3d_wave1f.py", 85319, None, "a50e76c02e39f9ae17c9d45de0e7dc3d007eec1700456db5889f0dee6b44215a"),
        ("scripts/make_suyoung_3d_wave1f_ibb_block.py", 6099, None, "94d8224c417a4ddfd9e70f4236fb69767d5603d1acea129f09bfafe26a45fae5"),
        ("scripts/test_suyoung_3d_wave1f.py", 41563, None, "66c4d79be7f001b7bb18789aa0310dd7082091cba91d2fc84c2c6fd37a18b97b"),
        ("docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/run_wave1f_ibb.sh", 15556, "a7e3276237f7594f2ea55a81e6e4210a", "6e4415e0fbb6b94436043849b43d33149bc1c823ff889620b08babf43dfde71b"),
        ("docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb.sh", 14541, "2da3aa43b355fc9acf338293044a4f0e", "b4cffe2662b96e1d1d2aef9f2e7ab3ddb78f80175f8f35c304f676f9b991b1f8"),
        ("docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb_block.txt", 30858, "d5dd44b755354b139f69eb3742d51d6e", "1560bb35cce2113fb81f7cfe69274c74c6d1311fd6710b20f2b4ab47e2d3d8ef"),
        ("docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md", 38862, None, "9c51490a970973bbc6922e30a86ab2500c1234db793ff11b8eae0276af2c512e"),
        ("docs/reviews/agy_w1f_tools2_request_20261209.md", 5710, None, "a38888040982c8903dcc6ebb5ef2fe75468a54123f39490d82ff27184ab1d983"),
        ("scripts/suyoung_3d_am_benchmark.py", 275790, None, "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de"),
        ("scripts/suyoung_3d_stage4_dev.py", 90037, None, "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22"),
        ("scripts/additives.py", 104659, None, "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a"),
    ]
    for rel, wsz, wmd5, wsha in checks:
        sz, md5, sha, cr = _hashes(REPO / rel)
        print(
            f"FILE {rel}: bytes={sz}({sz == wsz}) md5_ok={wmd5 is None or md5 == wmd5} "
            f"sha_ok={sha == wsha} cr={cr}"
        )

    prereg = (W1F_DIR / "preregistration.md").read_text(encoding="utf-8")
    print(
        "PREREG_ALIGN: "
        f"l3_status={'W1F-TOOLS2-1209' in prereg} "
        f"l115_3gpu={'--qos=rtx3090-5' in prereg and '--gres=gpu:rtx3090:3' in prereg} "
        f"l129_floor_sub={'z_at_target_box - z_floor_box' in prereg} "
        f"l241_practice06={'practice_06' in prereg}"
    )

    print("\n=== SECTION 2: R1 & R5 PRODUCER ARGPARSE 9/9 PARITY & FAKE-SLURM IBB BLOCK ===")
    sh_txt = (W1F_DIR / "run_wave1f_ibb.sh").read_text(encoding="utf-8")
    m_ap = re.search(r"(arm_params\(\)\{.*?\n\})", sh_txt, re.S)
    assert m_ap is not None
    bash_probe = m_ap.group(1) + """
OUT=out_test
LABEL="DEVELOPMENT_DATA_ONLY / WAVE1F_M3_8C_ROUTE_II_LAB20261014"
for a in "$@"; do
  arm_params "$a"
  J=$OUT/$a.json; N=$OUT/$a.npz
  ARGV=(RUN_3WAY --name "$a" --am-model full_mpm --dens-gen lab20261014
        --lx 20.0 --ly 20.0 --lz 18.0 --d-am 6.0 --d-se 1.0 --am-wt 0.80 --n-am 16
        --mu-se-se 0.0 --mu-am-se "$MU" --mu-am-am 0.25
        --platen-mach "$MACH" --cells "$CELLS"
        --grid-origin-shift "$SX" "$SY" "$SZ" --seed "$SEED"
        --target-gpa 0.30 --damp-load-dev 0.0 --damp-unload 0.05
        --voxel-downsample 1 --max-load-steps 480000
        --save-state "$N" --label "$LABEL" --arch cuda --out "$J")
  if [ "$BC" = "w1f_v2" ]; then
    ARGV+=(--floor-bc k_floor --lid-bc linear --lid-control two_stage_servo
           --lid-slow-trigger-frac 0.75 --lid-slow-factor 0.25 --lid-servo-kp 0.5)
  fi
  "$PY_BIN" -c 'import json,sys; print(json.dumps(sys.argv[1:]))' "${ARGV[@]}"
done
"""
    arm_names = list(w1f.WAVE1F_REGISTERED_ARMS.keys())
    p_sh = subprocess.run(
        ["bash", "-c", bash_probe, "_"] + arm_names,
        env=dict(os.environ, PY_BIN=sys.executable),
        capture_output=True, text=True, check=True,
    )
    sh_argvs = [json.loads(ln) for ln in p_sh.stdout.splitlines()]

    orig_run = bm.run_am_3way_benchmark
    cap: list[dict] = []
    bm.run_am_3way_benchmark = lambda **kw: (cap.append(kw), {"status": "AM_3WAY_PASS", "verdict": {"u4_real_load_verified": True}, "trace": []})[1]
    orig_cwd = os.getcwd()
    try:
        with tempfile.TemporaryDirectory() as td:
            os.chdir(td)
            all_match = True
            for nm, sh_av in zip(arm_names, sh_argvs):
                py_av = w1f.build_arm_cli_args(nm, out_dir=Path("out_test"), arch="cuda")
                cap.clear()
                with contextlib.redirect_stdout(io.StringIO()):
                    rc_sh = bm.main(sh_av)
                kw_sh = dict(cap[0])
                cap.clear()
                with contextlib.redirect_stdout(io.StringIO()):
                    rc_py = bm.main(py_av)
                kw_py = dict(cap[0])
                diffs = [k for k in sorted(set(kw_sh) | set(kw_py)) if kw_sh.get(k) != kw_py.get(k)]
                ok_arm = (rc_sh == 0 and rc_py == 0 and not diffs)
                all_match = all_match and ok_arm
                print(f"CLI_9ARM {nm:33s}: rc_sh={rc_sh} rc_py={rc_py} kw_diffs={len(diffs)}")
            print(f"CLI_9ARM_ALL_EXACT={all_match}")
    finally:
        os.chdir(orig_cwd)
        bm.run_am_3way_benchmark = orig_run

    # Block --check, bash -n, lint, and fake-Slurm E2E
    gen = SCRIPTS / "make_suyoung_3d_wave1f_ibb_block.py"
    blk = W1F_DIR / "w1f_ibb_block.txt"
    blk_txt = blk.read_text(encoding="utf-8")
    p_chk = subprocess.run([sys.executable, str(gen), "--check"], cwd=str(REPO), capture_output=True, text=True)
    p_bn = subprocess.run(["bash", "-n", str(blk)], capture_output=True, text=True)
    print(
        f"IBB_BLOCK_LINT: check_rc={p_chk.returncode} bash_n_rc={p_bn.returncode} "
        f"bang={blk_txt.count(chr(33))} tab={blk_txt.count(chr(9))} cr={blk_txt.count(chr(13))}"
    )

    with tempfile.TemporaryDirectory(prefix="w1f_fs_") as td:
        tdir = Path(td)
        home = tdir / "fhome"
        fbin = tdir / "bin"
        sdir = tdir / "slurm"
        home.mkdir(); fbin.mkdir(); sdir.mkdir()
        (sdir / "jobs.json").write_text("[]", encoding="utf-8")
        (sdir / "sinfo.txt").write_text(
            "node99  idle  0/64/0/64  gpu:rtx3090:4(S:0-1)  gpu:rtx3090:0(IDX:N/A)\n",
            encoding="utf-8",
        )

        def _mk(name: str, body: str) -> None:
            fp = fbin / name
            fp.write_text(body, encoding="utf-8", newline="\n")
            fp.chmod(0o755)

        py = sys.executable
        _mk("sinfo", '#!/bin/bash\ncat "$FAKE_SLURM_DIR/sinfo.txt"\n')
        _mk("squeue", f"""#!{py}
import json, os, sys
jobs = json.load(open(os.path.join(os.environ["FAKE_SLURM_DIR"], "jobs.json")))
args = sys.argv[1:]
fmt = "%i %j %T"; jid = None
for i, a in enumerate(args):
    if a in ("-o", "--format"): fmt = args[i+1]
    if a in ("-j", "--jobs"): jid = args[i+1]
for j in jobs:
    if jid and str(j["id"]) != jid: continue
    s = fmt
    for k, v in (("%i", j["id"]), ("%j", j["name"]), ("%T", j["state"]), ("%q", j["qos"]), ("%C", j["cpus"]), ("%D", 1), ("%b", j["gres"]), ("%M", "0:01"), ("%l", "24:00:00"), ("%r", "None")):
        s = s.replace(k, str(v))
    print(s)
""")
        _mk("sbatch", f"""#!{py}
import os, re, subprocess, sys
D = os.environ["FAKE_SLURM_DIR"]
args = sys.argv[1:]
script = [a for a in args if not a.startswith("-")][0]
sargs = args[args.index(script)+1:]
txt = open(script).read()
name = re.search(r"^#SBATCH --job-name=(\\S+)", txt, re.M).group(1)
jid = open(os.path.join(D, "next_jid")).read().strip() if os.path.exists(os.path.join(D, "next_jid")) else "88801"
outp = re.search(r"^#SBATCH --output=(\\S+)", txt, re.M).group(1).replace("%x", name).replace("%j", jid)
env = dict(os.environ, SLURM_JOB_ID=jid, SLURM_JOB_NAME=name, SLURM_SUBMIT_DIR=os.getcwd(), SLURM_JOB_NUM_NODES="1", SLURM_CPUS_PER_TASK="60", CUDA_VISIBLE_DEVICES="0,1,2")
with open(outp, "w") as fo:
    rc = subprocess.call(["bash", script] + sargs, cwd=os.getcwd(), env=env, stdout=fo, stderr=subprocess.STDOUT)
open(os.path.join(D, "job_rc"), "w").write(str(rc))
print(jid)
""")
        _mk("sacct", '#!/bin/bash\necho "88801|w1f_full|COMPLETED|00:00:02|0:0|100K|gres/gpu=3"\n')
        _mk("nvidia-smi", '#!/bin/bash\necho "NVIDIA GeForce RTX 3090, 24576 MiB, 550.54"\n')

        vbin = home / "gpu-venv" / "bin"
        vbin.mkdir(parents=True)
        (vbin / "activate").write_text('export VIRTUAL_ENV="$HOME/gpu-venv"\nexport PATH="$VIRTUAL_ENV/bin:$PATH"\n', encoding="utf-8", newline="\n")
        stub = vbin / "python"
        stub.write_text(f"""#!{py}
import hashlib, json, os, sys
D = os.environ["FAKE_SLURM_DIR"]
argv = sys.argv[1:]
if len(argv) >= 2 and argv[0] == "-c" and "W1F_VERSION_PROBE" in argv[1]:
    print("W1F_VERSION_PROBE 3.10.20 1.26.4 1.7.3")
    sys.exit(0)
if argv and argv[0].endswith("suyoung_3d_am_benchmark.py"):
    sub = argv[1]; rest = argv[2:]
    opt = lambda k: rest[rest.index(k)+1] if k in rest else None
    if sub == "U10_UNIT":
        print("home leak test:", os.environ.get("HOME"), os.environ.get("USER"))
        open(opt("--out"), "w").write(json.dumps({{"status": "U10_AM_3WAY_PASS"}}) + "\\n")
        sys.exit(0)
    if sub == "RUN_3WAY":
        nm = opt("--name"); out = opt("--out"); npz = opt("--save-state")
        print("arm log path:", os.environ.get("HOME"), os.environ.get("USER"), nm)
        with open(os.path.join(D, "calls.jsonl"), "a") as f:
            f.write(json.dumps({{"name": nm, "cvd": os.environ.get("CUDA_VISIBLE_DEVICES")}}) + "\\n")
        data = ("NPZ-" + nm).encode()
        open(npz, "wb").write(data)
        inc = (nm == "w1f_m3_mu25_v00125_8c_s101")
        rec = {{"name": nm, "label": opt("--label"), "status": "AM_3WAY_INCOMPLETE" if inc else "AM_3WAY_PASS",
                "recontact_after_detach": inc, "recontact_event_count": 1 if inc else 0, "nonfinite_count": 0,
                "verdict": {{"u4_real_load_verified": not inc}}, "state_npz_sha256": hashlib.sha256(data).hexdigest()}}
        open(out, "w").write(json.dumps(rec) + "\\n")
        sys.exit(1 if inc else 0)
os.execv({py!r}, [{py!r}] + argv)
""", encoding="utf-8", newline="\n")
        stub.chmod(0o755)

        env_fs = dict(os.environ, HOME=str(home), USER="redactedusr", PATH=f"{fbin}:{os.environ['PATH']}", FAKE_SLURM_DIR=str(sdir))
        run_dir = home / "suyoung3d_w1f_20261209"
        r1 = subprocess.run(["bash"], input=blk_txt, text=True, cwd=str(home), env=env_fs, capture_output=True)
        subprocess.run([py, str(gen), "--make-code-tgz", str(run_dir / "w1f_code_76d0cf3a7.tgz")], check=True, capture_output=True)
        r2 = subprocess.run(["bash", str(run_dir / "w1f_ibb.sh"), "check"], cwd=str(home), env=env_fs, capture_output=True, text=True)
        (sdir / "jobs.json").write_text(json.dumps([{"id": 111, "name": "other", "state": "RUNNING", "qos": "rtx3090-5", "cpus": 30, "gres": "gpu:rtx3090:3"}]), encoding="utf-8")
        r3 = subprocess.run(["bash", str(run_dir / "w1f_ibb.sh"), "start"], cwd=str(home), env=env_fs, capture_output=True, text=True)
        (sdir / "jobs.json").write_text(json.dumps([{"id": 112, "name": "other", "state": "RUNNING", "qos": "rtx3090-5", "cpus": 50, "gres": "gpu:rtx3090:1"}]), encoding="utf-8")
        r4 = subprocess.run(["bash", str(run_dir / "w1f_ibb.sh"), "start"], cwd=str(home), env=env_fs, capture_output=True, text=True)
        (sdir / "jobs.json").write_text("[]", encoding="utf-8")
        r5 = subprocess.run(["bash", str(run_dir / "w1f_ibb.sh"), "start"], cwd=str(home), env=env_fs, capture_output=True, text=True)
        calls = [json.loads(ln) for ln in (sdir / "calls.jsonl").read_text().splitlines() if ln.strip()]
        out_w1f = run_dir / "out_wave1f_76d0cf3a7_ibb"
        st_j = json.loads((out_w1f / "wave1f_run_status.json").read_text(encoding="utf-8"))
        r_sha = subprocess.run(["sha256sum", "-c", "SHA256SUMS"], cwd=str(out_w1f), capture_output=True, text=True)
        by_gpu = {}
        for c_row in calls:
            by_gpu.setdefault(c_row["cvd"], []).append(c_row["name"])
        (out_w1f / "done" / "w1f_m3_mu25_v0025_6c_s101.done").unlink()
        (sdir / "next_jid").write_text("88802", encoding="utf-8")
        r6 = subprocess.run(["bash", str(run_dir / "w1f_ibb.sh"), "resume"], cwd=str(home), env=env_fs, capture_output=True, text=True)
        calls2 = [json.loads(ln) for ln in (sdir / "calls.jsonl").read_text().splitlines() if ln.strip()]
        pdirs = list((out_w1f / "partial").glob("w1f_m3_mu25_v0025_6c_s101.*"))
        r7 = subprocess.run(["bash", str(run_dir / "w1f_ibb.sh"), "collect"], cwd=str(home), env=env_fs, capture_output=True, text=True)
        leaks = []
        with tarfile.open(run_dir / "w1f_ibb_jsons_88802.tgz", "r:gz") as tf:
            for mem in tf.getmembers():
                if mem.isfile():
                    txt_m = tf.extractfile(mem).read().decode("utf-8", errors="replace")
                    if str(home) in txt_m or "redactedusr" in txt_m:
                        leaks.append(mem.name)
        print(
            f"FAKE_SLURM: paste_no_tgz_rc={r1.returncode} check_rc={r2.returncode} "
            f"gpu_quota_rc={r3.returncode} cpu_quota_rc={r4.returncode} "
            f"start_rc={r5.returncode} calls={len(calls)} status={st_j['runner_status']} "
            f"rc0={st_j['n_rc0']} nz={st_j['n_rc_nonzero_with_receipt']} sha_rc={r_sha.returncode} "
            f"resume_rc={r6.returncode} extra_calls={len(calls2) - len(calls)} partial_dirs={len(pdirs)} "
            f"collect_rc={r7.returncode} leaks={len(leaks)}"
        )
        for gid in ("0", "1", "2"):
            print(f"FAKE_SLURM_LANE_{gid}: {by_gpu.get(gid)}")

    # Wave 1E 20x20x18 actual steps_load headroom check vs 480000
    w1e_v125 = REPO / "docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/out/w1e_m3_mu25_v00125_8c_s101.json"
    if w1e_v125.is_file():
        d_w1e = json.loads(w1e_v125.read_text(encoding="utf-8"))
        sl = int(d_w1e["steps_load"])
        s_tr = next(int(r["step"]) for r in d_w1e["trace"] if r.get("phase") in ("load", "load_target") and float(r.get("p_top_gpa", 0.0)) >= 0.225)
        est_2st = s_tr + 4 * (sl - s_tr)
        print(f"W1E_ARM2_STEP_BUDGET: w1e_sl={sl} p0225_step={s_tr} est_2stage={est_2st} cap=480000 headroom={480000 - est_2st}")

    print("\n=== SECTION 3: R2 & R6 RECEIPT VALIDATION, EVALUATORS & P1-02 / P2-01 COUNTEREXAMPLES ===")
    # Real W1E legacy receipt as Arm 0
    w1e_8c = REPO / "docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/out/w1e_m3_mu25_v0025_8c_s101.json"
    if w1e_8c.is_file():
        d0 = json.loads(w1e_8c.read_text(encoding="utf-8"))
        d0["name"] = "w1f_gpu_bitcheck_legacy_8c_s101"
        d0["label"] = w1f.WAVE1F_LABEL
        print(f"REAL_W1E_AS_ARM0_VALIDATE: errs={w1f.validate_w1f_arm_receipt(d0)}")

    a1 = tw._make_real_schema_receipt("w1f_m3_mu25_v0025_8c_s101", phi_def=0.7800, f_am_hold=0.620, tau2_val=2.50)
    a2 = tw._make_real_schema_receipt("w1f_m3_mu25_v00125_8c_s101", phi_def=0.7820, f_am_hold=0.625, tau2_val=2.55, recontact_only=True)
    a3 = tw._make_real_schema_receipt("w1f_m3_mu25_v0025_10c_s101", phi_def=0.7840, f_am_hold=0.630, tau2_val=2.60)
    a4 = tw._make_real_schema_receipt("w1f_m3_mu25_v0025_8c_shxy", phi_def=0.7810, f_am_hold=0.622, tau2_val=2.52)
    a5 = tw._make_real_schema_receipt("w1f_m3_mu25_v0025_8c_s202", phi_def=0.7790, f_am_hold=0.618, tau2_val=2.48)
    a6 = tw._make_real_schema_receipt("w1f_m3_mu25_v0025_8c_s303", phi_def=0.7815, f_am_hold=0.623, tau2_val=2.53)
    a7 = tw._make_real_schema_receipt("w1f_m3_mu25_v0025_6c_s101", phi_def=0.7720, f_am_hold=0.605, tau2_val=2.30)
    a8 = tw._make_real_schema_receipt("w1f_m3_mu00_v0025_8c_s101", phi_def=0.7800, f_am_hold=0.620, tau2_val=2.50)

    errs_a1 = w1f.validate_w1f_arm_receipt(a1, npz_z_after_load=0.556000, npz_z_min_box=a1["z_floor_box"])
    errs_a2 = w1f.validate_w1f_arm_receipt(a2)
    _, qc_a1 = w1f._check_arm_mechanical(a1)
    print(f"R2_VALIDATE: a1_errs={errs_a1} a2_recontact_errs={errs_a2} w_ext_hold_over_load={qc_a1['w_ext_hold_over_load']:.6f}")

    # P1-02 counterexample: ideal v^2 KE scaling (ratio=4.0, exp=2.0) falsely sets ke_sliding_mixed_flag=True!
    ev_qs = w1f.evaluate_w1f_qs(a1, a2)
    print(
        f"P1_02_KE_SLIDING_FLAG_BUG: mech={ev_qs['mechanical_verdict']} trans={ev_qs['transport_verdict']} "
        f"unload_a2={ev_qs['unload_side_status']['arm2']} "
        f"ke_am_ratio={ev_qs['primary']['ke_am_reduction_ratio']:.4f} "
        f"ke_am_exp={ev_qs['primary']['ke_am_speed_exponent']:.4f} "
        f"ke_sliding_mixed_flag={ev_qs['primary']['ke_sliding_mixed_flag']}"
    )

    # Strict '<' Decimal check
    a2_edge = json.loads(json.dumps(a2))
    a2_edge["phi_deformed_j_load"] = 0.7900
    ev_edge = w1f.evaluate_w1f_qs(a1, a2_edge)
    print(f"STRICT_LT_DPHI_001: mech={ev_edge['mechanical_verdict']} reasons={ev_edge['mech_reasons']}")

    # P2-01 counterexamples: duplicate arm & role swap & unvalidated arm7
    ev_gs_dup = w1f.evaluate_w1f_grid_shift(a1, a1, a1)
    ev_qs_mu00 = w1f.evaluate_w1f_qs(a8, a2)
    a7_fake = json.loads(json.dumps(a7))
    a7_fake["label"] = "TEST_ONLY_FAKE"
    ev_gs_bad7 = w1f.evaluate_w1f_grid_shift(a1, a3, a4, arm7_6c=a7_fake)
    print(
        f"P2_01_ROLE_BINDING: gs_dup_a1={ev_gs_dup['mechanical_verdict']} "
        f"qs_mu00_as_a1={ev_qs_mu00['mechanical_verdict']} "
        f"gs_test_only_a7={ev_gs_bad7['mechanical_verdict']}"
    )

    # Spike boundary conservation
    tr_sp = [
        {"step": 100, "phase": "load", "p_top_gpa": 0.100, "z_lid_um": 10.000},
        {"step": 150, "phase": "load", "p_top_gpa": 0.120, "z_lid_um": 9.900},
        {"step": 200, "phase": "load", "p_top_gpa": 0.121, "z_lid_um": 9.800},
        {"step": 220, "phase": "load", "p_top_gpa": 0.145, "z_lid_um": 9.750},
        {"step": 240, "phase": "load", "p_top_gpa": 0.146, "z_lid_um": 9.720},
        {"step": 260, "phase": "load", "p_top_gpa": 0.170, "z_lid_um": 9.700},
    ]
    sp_out = w1f.analyze_lid_spikes_split(tr_sp, dx_um=0.125, latch_step=200, transient_frames=2, n_perm=50, rng_seed=0)
    print(
        f"R6_SPIKES_BOUNDARY: all={sp_out['all_load']['ge_12mpa']['n']} "
        f"parts=({sp_out['stage1']['ge_12mpa']['n']},{sp_out['stage2_transient']['ge_12mpa']['n']},{sp_out['stage2_steady']['ge_12mpa']['n']})"
    )

    # W1ES0-P201 non-hex & missing callback
    tool_sha = w1f.sha256_file(SCRIPTS / "suyoung_3d_wave1f.py")
    base_int = {
        "label": w1f.WAVE1F_LABEL, "registry_overridden": False, "tool_sha256": tool_sha,
        "case_plan_sha256": w1f.compute_case_plan_sha256(), "registry_sha256": w1f.compute_registry_sha256(),
        "producer_sha256": dict(w1f.WAVE1F_PRODUCER_SHA256),
        "inputs": [{"role": "primary_ref", "sha256": "a" * 64, "sha256_expected": "a" * 64, "sha256_after": "a" * 64, "sha256_ok": True}],
        "results": [{"x": 1}], "derived": {"n": 1},
    }
    r_nocb = w1f.verify_w1f_receipt_integrity(base_int, expected_input_roles=("primary_ref",))
    r_nonh = w1f.verify_w1f_receipt_integrity(
        dict(base_int, inputs=[{"role": "primary_ref", "sha256": "z" * 64, "sha256_expected": "z" * 64, "sha256_after": "z" * 64, "sha256_ok": True}]),
        expected_input_roles=("primary_ref",), recompute_derived=lambda rs: {"n": len(rs)},
    )
    print(f"R6_W1ES0_P201_HARDENING: no_cb_rc={r_nocb['rc']} nonhex_rc={r_nonh['rc']}")

    print("\n=== SECTION 4: R3 REAL PRODUCER TAU2_GEOM16 & C1R ===")
    nx, ny, nz = 6, 6, 6
    dx = 1.0 / nx
    lx_um = 6.0
    pts, gids, gid = [], [], 0
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                if i == 0 and j == 0:
                    continue
                for ox in (0.25, 0.75):
                    for oy in (0.25, 0.75):
                        for oz in (0.25, 0.75):
                            pts.append([(i + ox) * dx, (j + oy) * dx, (k + oz) * dx])
                            gids.append(gid)
                gid += 1
    se_pts = np.asarray(pts, dtype=np.float32)
    se_gids = np.asarray(gids, dtype=np.int32)
    pvol = (dx ** 3) / 8.0
    real_row = bm.compute_voxel_metrics_and_tau2(
        se_pts_box=se_pts, am_centers_box=np.zeros((0, 3), dtype=np.float32), am_radii_box=np.zeros((0,), dtype=np.float32),
        nx=nx, ny=ny, z_floor_box=0.0, z_top_box=1.0, lx_um=lx_um, ly_um=lx_um,
        downsample=1, r_gb=0.0, se_grain_ids_pts=se_gids, pvol_se_box=pvol,
    )
    agg16 = w1f.aggregate_tau2_geom16([dict(real_row) for _ in range(16)])
    with tempfile.TemporaryDirectory() as td:
        npz_t = Path(td) / "t6.npz"
        bm.save_benchmark_state_npz(
            npz_t, se_pts_load=se_pts, se_pts_ul=se_pts, se_gids=se_gids,
            se_fids=np.zeros(len(se_pts), dtype=np.int32),
            am_centers_load_box=np.zeros((0, 3), dtype=np.float32), am_centers_ul_box=np.zeros((0, 3), dtype=np.float32),
            am_radii_box=np.zeros((0,), dtype=np.float32),
            z_floor_box=0.0, z_after_load=1.0, z_bed_ul_um=lx_um, z_bed_load_um=lx_um,
            dx=dx, lx_um=lx_um, ly_um=lx_um, lz_um=lx_um, nx=nx, ny=ny, pvol_se_box=pvol, pvol_am_box=0.0,
        )
        res16 = w1f.run_tau2_geom16_from_npz(npz_t, state="load", r_gb=0.0, run_c1r=True)
    print(
        f"R3_TAU2_REAL: has_key={'sigma_se_rel_fv' in real_row} agg_st={agg16['status']} "
        f"n_perc={agg16['n_percolating']} diff={abs(agg16['tau2_geom16'] - real_row['tau2_bulk_fv']):.2e} "
        f"npz_st={res16['status']} c1r={res16['c1r_roll']['status']}"
    )

    print("\n=== SECTION 5: R4 LAYER 2, T7/T2 COAREA & P1-01 COUNTEREXAMPLES ===")
    print(f"SID_MATCH: am_p={w1f.SID_AM_P == bm.SID_AM_P}({w1f.SID_AM_P}) se={w1f.SID_SE == bm.SID_SE}({w1f.SID_SE})")
    ph_x = np.zeros((8, 8, 8), dtype=np.int32); amg_x = np.full((8, 8, 8), -1, dtype=np.int32); seg_x = np.full((8, 8, 8), -1, dtype=np.int32)
    ph_x[3, 3, 3] = bm.SID_AM_P; amg_x[3, 3, 3] = 0; ph_x[4, 3, 3] = bm.SID_SE; seg_x[4, 3, 3] = 10; ph_x[5, 3, 3] = bm.SID_SE; seg_x[5, 3, 3] = 11
    rx = w1f.compute_layer2_coverage_interface(ph_x, amg_x, seg_x, dx_um=1.0, periodic_xy=False)
    ph_z = np.zeros((8, 8, 8), dtype=np.int32); amg_z = np.full((8, 8, 8), -1, dtype=np.int32); seg_z = np.full((8, 8, 8), -1, dtype=np.int32)
    ph_z[3, 3, 3] = bm.SID_AM_P; amg_z[3, 3, 3] = 0; ph_z[3, 3, 4] = bm.SID_SE; seg_z[3, 3, 4] = 10
    rz = w1f.compute_layer2_coverage_interface(ph_z, amg_z, seg_z, dx_um=1.0, periodic_xy=False)
    print(f"NOPER_AXES: x_dir={rx['am_se_face_dir_counts']} x_C={rx['C_end_0']:.6f} x_se_pairs={rx['se_se_pair_count']} z_dir={rz['am_se_face_dir_counts']}")

    # T7 planes & T2 sphere
    ph_001 = np.full((8, 8, 8), bm.SID_SE, dtype=np.int32); ph_001[:, :, :4] = bm.SID_AM_P
    c001 = w1f._compute_q1_coarea_binary(ph_001 == bm.SID_AM_P, ph_001 == bm.SID_SE, 1.0, periodic_xy=True)
    ii, jj, kk = np.indices((16, 16, 8))
    ph_110 = np.where(ii + jj <= 15, bm.SID_AM_P, bm.SID_SE).astype(np.int32)
    c110 = w1f._compute_q1_coarea_binary(ph_110 == bm.SID_AM_P, ph_110 == bm.SID_SE, 1.0, periodic_xy=False)
    t110 = 15.0 * math.sqrt(2.0) * 7.0
    ii3, jj3, kk3 = np.indices((14, 14, 14))
    ph_111 = np.where(ii3 + jj3 + kk3 <= 19, bm.SID_AM_P, bm.SID_SE).astype(np.int32)
    c111 = w1f._compute_q1_coarea_binary(ph_111 == bm.SID_AM_P, ph_111 == bm.SID_SE, 1.0, periodic_xy=False)
    t111 = 0.75 * math.sqrt(3.0) * (13.0 ** 2)
    print(f"T7_COAREA: (001)={c001:.6f}(rel={(c001-64)/64:+.4%}) (110)={c110:.6f}(rel={(c110-t110)/t110:+.4%}) (111)={c111:.6f}(rel={(c111-t111)/t111:+.4%})")

    for ng in (12, 24, 36):
        h = 10.0 / ng
        cx, cy, cz = np.meshgrid((np.arange(ng) + 0.5) * h, (np.arange(ng) + 0.5) * h, (np.arange(ng) + 0.5) * h, indexing="ij")
        d_am = np.sqrt((cx - 5.0) ** 2 + (cy - 5.0) ** 2 + (cz - 5.0) ** 2)
        ca = w1f._compute_q1_coarea_binary(d_am <= 3.0, d_am > 3.0, h, periodic_xy=False)
        ta = 4.0 * math.pi * 9.0
        print(f"T2_SPHERE_P2_02: N={ng:2d} got={ca:.4f} true={ta:.4f} rel={(ca - ta) / ta:+.4%}")

    # Seed guard None check
    sg_none = w1f.verify_layer2_seed_guard(
        {"pack_sha256": "a" * 64, "n_pts_se": 10, "n_pts_am": 5, "se_gids_sha256": "b" * 64, "z_floor_box": 0.025, "am_centers_init_um": [[1, 2, 3]]},
        {"pack_sha256": "a" * 64, "n_pts_se": 10, "n_pts_am": 5, "se_gids_sha256": "b" * 64, "z_floor_box": None, "am_centers_init_um": [[1, 2, 3]]},
    )
    print(f"R4_SEED_GUARD_NONE: rc={sg_none['rc']} status={sg_none['status']}")

    # P1-01a counterexample: real producer prepare_shifted_3way_initial_state + save_benchmark_state_npz -> compute_layer2_from_npz CRASH!
    init_st = bm.prepare_shifted_3way_initial_state(
        am_model="full_mpm", lx_um=10.0, ly_um=10.0, lz_um=10.0, d_am_um=3.0, d_se_um=1.0,
        am_wt_frac=0.80, n_am_target=2, cells_per_d_se=4, seed=101, grid_origin_shift_dx=0.0, dens_gen="lab20261014",
    )
    missing_init_keys = [k for k in ("se_gids", "am_gids", "am_centers_init_um", "am_centers_box", "am_radii_box", "am_pts_box") if k not in init_st]
    n_pa = init_st["n_pts_am"]
    am_pts_init = init_st["pts_all"][:n_pa]
    z_top_i = init_st["z_floor_box"] + init_st["h_bed_init_um"] / 10.0
    vox_i = bm.compute_voxel_metrics_and_tau2(
        se_pts_box=init_st["se_pts_box"], am_centers_box=init_st["am_c_box_init"], am_radii_box=init_st["am_r_box"],
        nx=init_st["nx"], ny=init_st["ny"], z_floor_box=init_st["z_floor_box"], z_top_box=z_top_i,
        lx_um=10.0, ly_um=10.0, downsample=1, am_pts_box=am_pts_init, am_gids=init_st["am_gid_pts"],
        r_gb=0.0, se_grain_ids_pts=init_st["se_gid_pts"], return_vox=True,
        pvol_se_box=init_st["pvol_se"], pvol_am_box=init_st["pvol_am"],
    )
    with tempfile.TemporaryDirectory() as td:
        npzp = Path(td) / "r.npz"
        recp = Path(td) / "r.json"
        bm.save_benchmark_state_npz(
            npzp, se_pts_load=init_st["se_pts_box"], se_pts_ul=init_st["se_pts_box"],
            se_gids=init_st["se_gid_pts"], se_fids=init_st["se_fids_local"],
            am_centers_load_box=init_st["am_c_box_init"], am_centers_ul_box=init_st["am_c_box_init"],
            am_radii_box=init_st["am_r_box"], z_floor_box=init_st["z_floor_box"], z_after_load=z_top_i,
            z_bed_ul_um=init_st["h_bed_init_um"], z_bed_load_um=init_st["h_bed_init_um"],
            dx=init_st["dx"], lx_um=10.0, ly_um=10.0, lz_um=10.0, nx=init_st["nx"], ny=init_st["ny"],
            pvol_se_box=init_st["pvol_se"], pvol_am_box=init_st["pvol_am"],
            am_pts_load=am_pts_init, am_pts_ul=am_pts_init, am_gids=init_st["am_gid_pts"],
            sid_vox_load=vox_i["_vox"], sid_vox_ul=vox_i["_vox"],
            vox_se_gid_load=vox_i["_vox_se_gid"], vox_se_gid_ul=vox_i["_vox_se_gid"],
            grid_origin_shift_dx=[0.0, 0.0, 0.0], pack_sha256=init_st["pack"]["pack_sha256"],
            seed=101, am_model="full_mpm", arm_name="small", cells_per_d_se=4, dens_meta=init_st["dens_meta"],
        )
        recp.write_text(json.dumps({
            "am_model": "full_mpm", "d_am_um": 3.0, "d_se_um": 1.0, "n_am": 2,
            "cells_per_d_se": 4, "dens_gen": "lab20261014",
            "am_centers_init_um": np.round(init_st["pack"]["am_centers_um"], 5).tolist(),
        }), encoding="utf-8")
        try:
            w1f.compute_layer2_from_npz(npzp, recp)
            l2_err = "NONE"
        except Exception as exc:
            l2_err = f"{type(exc).__name__}:{exc}"
    print(f"P1_01A_LAYER2_FROM_NPZ_CRASH: err={l2_err} missing_6_keys={missing_init_keys}")

    # P1-01b counterexample: _rasterize_am_gids_to_vox periodic wrap misassignment + real seed wrap census
    vph = np.zeros((20, 20, 10), dtype=np.int32)
    vph[0, 10, 5] = bm.SID_AM_P; vph[19, 10, 5] = bm.SID_AM_P; vph[10, 10, 5] = bm.SID_AM_P
    pts_w = np.array([[0.025, 0.525, 0.275], [0.925, 0.525, 0.275], [0.525, 0.525, 0.275]], dtype=np.float64)
    gids_w = np.array([0, 0, 1], dtype=np.int32)
    out_g = w1f._rasterize_am_gids_to_vox(pts_w, gids_w, vph, z_floor_box=0.0, dx=0.05)
    print(f"P1_01B_RASTERIZE_WRAP_BUG: voxel_19_10_5_expected=0 actual={int(out_g[19, 10, 5])}")
    for sd in (101, 202, 303):
        pk = bm.generate_composite_3d_packing(
            lx_um=20.0, ly_um=20.0, lz_um=18.0, d_am_um=6.0, d_se_um=1.0,
            am_wt_frac=0.80, n_am_target=16, seed=sd, dens_gen="lab20261014",
        )
        ac, ar = pk["am_centers_um"], pk["am_radii_um"]
        wx = int(np.sum((ac[:, 0] - ar < 0.0) | (ac[:, 0] + ar > 20.0)))
        wy = int(np.sum((ac[:, 1] - ar < 0.0) | (ac[:, 1] + ar > 20.0)))
        print(f"PACK_SEED_{sd}: n_am={pk['n_am']} n_se={pk['n_se']} wrap_x={wx} wrap_y={wy} sha={pk['pack_sha256'][:12]}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
