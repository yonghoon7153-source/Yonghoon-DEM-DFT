#!/usr/bin/env python3
"""Independent deterministic verification script for REQ03B-RR-1209.

Modes:
  Default (repo-only, no LAMMPS, no raw ZIP):
    python3 docs/reviews/agy_req03b_rr_evidence_20261209/verify_req03b_rr.py
  Full (with raw ZIP geometry/count-only JSONs and pinned lmp_serial):
    python3 docs/reviews/agy_req03b_rr_evidence_20261209/verify_req03b_rr.py \\
      --traces-zip <AGY_REQ03B-TRACES-1208.zip> --lmp <lmp_serial>

STRICT BLINDING:
  - Never reads or prints any 12-07 54-run strength/energy/modulus/summary/pair-ratio values.
  - Never prints absolute paths, usernames, hostnames, or wall-clock timings.
  - Deterministic output across repeated runs.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import importlib.util
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

import make_req03b_rerun_ibb_block as mkb  # noqa: E402
import req03_trackb_bpm_mapping as M  # noqa: E402
import req03_trackb_pellet_runner as R  # noqa: E402
import test_req03b_rerun_ibb_block as TB  # noqa: E402
import test_req03b_rerun_runner as T  # noqa: E402

PIN_FILES = {
    "scripts/req03_trackb_pellet_runner.py": ("d9729a1512fab4fb8b14b9b31f53e897be7cf892ba8e2a750b5b6b2a4073372b", 103468),
    "scripts/req03_trackb_bpm_mapping.py": ("7769c6e93a41352df4f0b0b19663469293a18e7ef01500032e9597232602eff8", 14355),
    "docs/reviews/req03b_rerun_20261209/ibb_block.txt": ("dc8cb72921fe98f2dc9b75318076974d1257183d9921769aaca64a2d0850edda", 171547),
    "docs/data/req03_trackb_pellet_20261207/dt_energy_precheck.json": ("0cac32cce1d34dbd47643ad6615f20ae03d74a2529372ea939085acaa8bff221", 1542),
    "docs/data/req03_trackb_pellet_20261207/req03_trackB_pellet.csv": ("00ab25854b859acd03fe20667df0b185f9cd28028fbdf8643d2f58c359c93e1e", 39855),
}
PIN_ZIP_SHA = "0d66f1cc509561d263e165d12f8be0ebbbb78b8a6aa7c0d263d9f218c9a065d7"
PIN_ZIP_SIZE = 4310632
PIN_LMP_SHA = "228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_d94_runner(tmp: Path):
    d = tmp / "old_d94"
    d.mkdir(parents=True, exist_ok=True)
    for name in ("req03_trackb_pellet_runner.py", "req03_trackb_bpm_mapping.py"):
        raw = subprocess.check_output(["git", "-C", str(ROOT), "show", f"d94c55861:scripts/{name}"])
        (d / name).write_bytes(raw)
    spec = importlib.util.spec_from_file_location("req03_old_d94", d / "req03_trackb_pellet_runner.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def section_repo_only(td: Path) -> None:
    print("=== S1. FILE SHA256 & DIFF STATS ===")
    for rel, (exp_sha, exp_sz) in PIN_FILES.items():
        p = ROOT / rel
        sz = p.stat().st_size
        h = sha256_file(p)
        print(f"  {rel}: size={sz} (match={sz == exp_sz}) sha256_match={h == exp_sha}")
    d_map = subprocess.check_output(
        ["git", "-C", str(ROOT), "diff", "--numstat", "d94c55861", "HEAD", "--", "scripts/req03_trackb_bpm_mapping.py"],
        text=True,
    ).strip()
    d_run = subprocess.check_output(
        ["git", "-C", str(ROOT), "diff", "--numstat", "d94c55861", "HEAD", "--", "scripts/req03_trackb_pellet_runner.py"],
        text=True,
    ).strip()
    print(f"  diff_numstat_mapping={d_map or '0 0'}")
    print(f"  diff_numstat_runner={d_run.split()[0]}+{d_run.split()[1]}-" if d_run else "  diff_numstat_runner=0")

    print("\n=== S2. PURE ARITHMETIC: Q5 (2 MPa FLOOR & MIN 3 STEPS) & Q8(c) FIXTURE dt ===")
    dt_pin = json.loads((ROOT / "docs/data/req03_trackb_pellet_20261207/dt_energy_precheck.json").read_text(encoding="utf-8"))
    dt_us_fp = dt_pin["flat_punch"]["chosen"]["dt_us"]
    tb_real_ns = dt_pin["flat_punch"]["T_b_min_ns"]
    e_min_std = 2.0 / (9.0 / 37500.0) * 1e-3
    e_min_rh = 2.0 / (20.0 / 75000.0) * 1e-3
    print(f"  min_E_Heff_3steps_std_GPa={e_min_std:.6f}")
    print(f"  min_E_Heff_3steps_rateHalf_GPa={e_min_rh:.6f}")
    for tag, e_gpa in (("Song_4.7", 4.7), ("Song_hi_5.8", 5.8), ("Voigt_Ed_Z6_8.79", 8.79),
                       ("Voigt_FP_Z6_9.31", 9.31), ("Voigt_FP_Z8_12.42", 12.42), ("Voigt_FP_Z10_15.52", 15.52)):
        n_std = sum(1 for k in range(0, 12) if (e_gpa * 1e3) * (k / 37500.0) >= 2.0)
        n_rh = sum(1 for k in range(0, 23) if (e_gpa * 1e3) * (k / 75000.0) >= 2.0)
        print(f"  {tag:18s}: std_steps={n_std:2d} rateHalf_steps={n_rh:2d}")
    print(f"  sig_at_15.52GPa_k5_MPa={15.52e3 * 5.0 / 37500.0:.6f} (steps_k5..11=7, registration_text_3_6_off_by_1)")

    geom_fx = R._fixture_geometry()
    fids_fx, ws_fx = R._assign_bond_formats(geom_fx["pairs"], "C-mean_A1", 1)
    fx_meta_dir = td / "fx_meta"
    fx_meta_dir.mkdir()
    _, _, meta_fx = R._write_pellet_data_and_coeffs(
        fx_meta_dir, geom_fx, fids_fx, ws_fx, E_GPa=22.06, nu=0.356, r_s=1.0,
        law_form="linear_brittle_energy_equivalent", Kn_law="flat_punch", zeta_damp=0.08,
    )
    tb_fx_ns = meta_fx["T_b_min_ns"]
    print(f"  fixture_a_max_um={geom_fx['a_max_um']:.6f} T_b_min_ns={tb_fx_ns:.6f} "
          f"ratio_to_real={tb_fx_ns / tb_real_ns:.6f} Tb_over_dt={tb_fx_ns * 1e-3 / dt_us_fp:.3f}")
    # Analytical periodic-bond corruption in fixture at step 0 (before running LAMMPS)
    bp_fx = M.map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=geom_fx["a_max_um"], W_Jm2=R.W_CMEAN_A1)
    eb_per_fx = 0.5 * (bp_fx.k_r_micro * (5.4 - 0.9) ** 2 + bp_fx.k_s_micro * (5.4 ** 2) * (math.pi ** 2))
    print(f"  fixture_periodic_step0_engpot_analytic_fJ={eb_per_fx:.5f} (70_bonds_sum={70.0 * eb_per_fx:.6e})")

    print("\n=== S3. Q4(b) 1-ULP eps_cap BOUNDARY & Q4(e) EARLY-IN-CAP COUNTEREXAMPLE ===")
    h_fx = geom_fx["lz_bed_um"] - 1.0
    vz_fx = (0.002 * h_fx) / (400 * dt_us_fp)
    eps_fx = [(st * dt_us_fp * vz_fx) / h_fx for st in range(0, 401, 20)]
    w_fx = R.eeff_window_registered(eps_fx, [0] * len(eps_fx))
    print(f"  fixture_eps_tick3={eps_fx[3]:.18e} diff_from_3e-4={eps_fx[3] - 3e-4:+.3e} "
          f"idx_cap={w_fx['idx_cap']} status={w_fx['status']} n_points={w_fx['n_points']}")

    env = T.FakeEnv()
    geom = T.make_lattice_geom()
    try:
        for rid, brk_tick in (("EARLY_IN_CAP", 9), ("LATE_AFTER_CAP", 20)):
            sc = T.default_scenario(geom, E_MPa=15520.0, lat_bed=0.003, lat_ticks={"9": 0.015})
            sc["breaks"] = [[brk_tick, 0]] + sc["breaks"][1:]
            env.scenario(sc)
            out = env.out(rid)
            T.run_arm(R, env, T.rerun_spec(rid), geom, out)
            _, unmet, mx, status = T.lateral_verdict(out, rid)
            reg = json.loads((out / "registered" / f"{rid}.json").read_text(encoding="utf-8"))
            print(f"  {rid:14s}: i_end={reg['eeff_window']['i_end']} steps_checked={reg['lateral_reg']['steps_checked']} "
                  f"status={status} unmet={unmet} max_ratio={mx:.6f}")

        # Also verify N/A drops lateral_sensitivity to empty {}
        sc_na = T.default_scenario(geom, E_MPa=5000.0, lat_bed=0.005)
        env.scenario(sc_na)
        out_na = env.out("NA_SENS")
        T.run_arm(R, env, T.rerun_spec("NA_SENS"), geom, out_na)
        reg_na = json.loads((out_na / "registered" / "NA_SENS.json").read_text(encoding="utf-8"))
        print(f"  NA_SENS_E5GPa : status={reg_na['lateral_reg']['status']} steps_checked={reg_na['lateral_reg']['steps_checked']} "
              f"lateral_sensitivity_keys={sorted(reg_na['lateral_sensitivity'].keys())}")
    finally:
        env.close()

    print("\n=== S4. Q10(a) MIXED-ENGPOT RESUME & Q11(f) PATH LEAKAGE & SELF-230 ===")
    env2 = T.FakeEnv()
    try:
        inp = T.make_rerun_inputs(env2.tmp / "inputs")
        lmp_sha = sha256_file(env2.lmp)
        out_res = env2.tmp / "resume_out"
        g = T.make_lattice_geom()
        env2.scenario(T.default_scenario(g))
        dt_syn = json.loads(inp["dt"].read_text(encoding="utf-8"))
        with redirect_stdout(io.StringIO()):
            R.run_single_pellet_arm(
                str(env2.lmp),
                {"run_id": "S101_Cmean_A1", "geom_seed": 101, "arm": "C-mean_A1", "assign_seed": 1,
                 "rerun": {"mode": "record_v1", "role": "main", "engpot": True}},
                g, dt_syn["flat_punch"]["chosen"]["dt_us"], "dt", out_res,
            )
        env2.scenario(T.default_scenario(g, fail_if_engpot=True))
        argv = [
            sys.executable, "-B", str(ROOT / "scripts/req03_trackb_pellet_runner.py"),
            "--lmp", str(env2.lmp), "--out-dir", str(out_res), "--workers", "2",
            "--lmp-sha256", lmp_sha,
            "--geom-zip", str(inp["zip"]), "--geom-zip-sha256", inp["zip_sha"],
            "--dt-pin", str(inp["dt"]), "--dt-pin-sha256", inp["dt_sha"],
            "--rerun-record", "--smoke-test", "--grammar-fixture",
        ]
        r_res = subprocess.run(argv, capture_output=True, text=True)
        done = json.loads((out_res / "registered" / "RERUN_DONE.json").read_text(encoding="utf-8"))
        st_map = {rid: json.loads((out_res / "registered" / f"{rid}.json").read_text(encoding="utf-8"))["engpot_status"]
                  for rid in ("S101_Cmean_A1", "S101_Cbulk", "S101_A1_a1")}
        print(f"  mixed_engpot_resume: rc={r_res.returncode} RERUN_DONE.engpot_recorded={done['engpot_recorded']} statuses={st_map}")

        # Path leakage on failed grammar fixture (synthetic failing binary echoing argv)
        bad_lmp = env2.tmp / "bad_lmp.sh"
        bad_lmp.write_text("#!/bin/bash\necho \"ERROR on input: $*\" >&2\nexit 1\n", encoding="utf-8")
        bad_lmp.chmod(0o755)
        res_leak = R.run_grammar_fixture(str(bad_lmp), env2.tmp / "leak_fx", dt_us_fp, "dt", with_engpot=True)
        print(f"  failed_fixture_leaks_abs_in_path={str(env2.tmp) in res_leak['reason']} "
              f"contains_in_pellet={'in.pellet' in res_leak['reason']}")
    finally:
        env2.close()

    # SELF-230: do_bundle omits fixture_no_engpot/
    tc = TB.TestBlockFakeSlurm()
    tc.setUp()
    try:
        tc.scen.write_text(json.dumps(T.default_scenario(T.make_lattice_geom(), fail_if_engpot=True)), encoding="utf-8")
        env3 = tc._env()
        tc._paste(tc._test_block(), env3)
        tc._tool("start", env3)
        rb = tc._tool("bundle", env3)
        tgz = tc.home / TB.RUNDIR / "rr_receipt.tgz"
        with tarfile.open(tgz) as tf:
            names = tf.getnames()
        fx2_disk = (tc.home / TB.RUNDIR / "out" / "fixture_no_engpot" / "grammar_fixture_result.json").is_file()
        print(f"  self230_bundle: rc={rb.returncode} fixture_no_engpot_on_disk={fx2_disk} "
              f"fixture_no_engpot_in_tgz={any('fixture_no_engpot' in n for n in names)} "
              f"fixture_raw_in_tgz={any(n.startswith('fixture/raw/') for n in names)}")
    finally:
        tc.tearDown()

    print("\n=== S5. Q1 CLI GUARD & Q13 COMMIT SHA AUDIT ===")
    cli_ok = True
    for flag in (["--vz-lin-height", "H_free"], ["--ctrl-volume", "bed"], ["--aux-zeta0"],
                 ["--grammar-fixture"], ["--lmp-sha256", "a" * 64], ["--min-free-gb", "1"]):
        rc = subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts/req03_trackb_pellet_runner.py"), "--out-dir", str(td / "cli"), *flag],
            capture_output=True, text=True,
        ).returncode
        if rc == 0:
            cli_ok = False
    print(f"  default_mode_rejects_rerun_flags={cli_ok}")

    for label, sha in (("reg_runner", "b080d1049"), ("reg_test1", "af8d55e77"), ("reg_test2", "caa35ec51"),
                       ("ledger_runner", "bb05dad6e"), ("ledger_test1", "0e8f9b6ea"), ("ledger_test2", "6c4be25de")):
        rc = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-t", sha], capture_output=True, text=True).returncode
        print(f"  git_commit_{label}({sha}): exists={rc == 0}")

    print("\n=== S6. Q12 PRE-FIX TEST FAIL COUNT & M6 SURVIVAL CHECK ===")
    old_dir = td / "prefix_chk"
    old_dir.mkdir()
    for name in ("req03_trackb_pellet_runner.py", "req03_trackb_bpm_mapping.py"):
        raw = subprocess.check_output(["git", "-C", str(ROOT), "show", f"d94c55861:scripts/{name}"])
        (old_dir / name).write_bytes(raw)
    t_src = (ROOT / "scripts/test_req03b_rerun_runner.py").read_text(encoding="utf-8")
    t_src_patched = t_src.replace("ROOT = _THIS_DIR.parent", f"ROOT = Path({str(ROOT)!r})")
    (old_dir / "test_req03b_rerun_runner.py").write_text(t_src_patched, encoding="utf-8")
    r_pre = subprocess.run([sys.executable, "-B", str(old_dir / "test_req03b_rerun_runner.py")], capture_output=True, text=True)
    pre_tail = [ln for ln in (r_pre.stderr + "\n" + r_pre.stdout).splitlines() if ln.startswith(("Ran ", "FAILED", "OK"))]
    # Remove timing from "Ran 32 tests in X.XXXs" for determinism
    pre_clean = [ln.split(" in ")[0] if ln.startswith("Ran ") else ln for ln in pre_tail]
    print(f"  d94c55861_vs_32tests: rc={r_pre.returncode} summary={' | '.join(pre_clean)}")

    # Mutation M6 (rejecting all_zero in run_grammar_fixture -> proves 32 tests don't check SELF-229!)
    m6_dir = td / "mut_m6"
    m6_dir.mkdir()
    orig = (ROOT / "scripts/req03_trackb_pellet_runner.py").read_text(encoding="utf-8")
    target = 'elif with_engpot and res["engpot_status"] in ("missing", "nonfinite"):'
    repl = 'elif with_engpot and res["engpot_status"] in ("missing", "nonfinite", "all_zero"):'
    assert target in orig
    (m6_dir / "req03_trackb_pellet_runner.py").write_text(orig.replace(target, repl, 1), encoding="utf-8")
    shutil.copy(ROOT / "scripts/req03_trackb_bpm_mapping.py", m6_dir / "req03_trackb_bpm_mapping.py")
    (m6_dir / "test_req03b_rerun_runner.py").write_text(t_src_patched, encoding="utf-8")
    r_m6 = subprocess.run([sys.executable, "-B", str(m6_dir / "test_req03b_rerun_runner.py")], capture_output=True, text=True)
    m6_tail = [ln.split(" in ")[0] if ln.startswith("Ran ") else ln
               for ln in (r_m6.stderr + "\n" + r_m6.stdout).splitlines() if ln.startswith(("Ran ", "FAILED", "OK"))]
    print(f"  mutation_M6_all_zero_fixture: rc={r_m6.returncode} summary={' | '.join(m6_tail)}")


def section_zip_and_lmp(td: Path, zip_path: Path | None, lmp_path: Path | None) -> None:
    dt_pin = json.loads((ROOT / "docs/data/req03_trackb_pellet_20261207/dt_energy_precheck.json").read_text(encoding="utf-8"))

    if zip_path is not None:
        print("\n=== S7. ZIP-BACKED CHECKS (Q1 54/54, Q2(a) 54/54, Q3 PERIODIC CENSUS, Q8(a) BITWISE dt, Q9(a) & Q9(d)) ===")
        zsz = zip_path.stat().st_size
        zsha = sha256_file(zip_path)
        print(f"  zip_size={zsz} (match={zsz == PIN_ZIP_SIZE}) zip_sha256_match={zsha == PIN_ZIP_SHA}")
        assert zsz == PIN_ZIP_SIZE and zsha == PIN_ZIP_SHA

        geom_dir = td / "geoms"
        R.extract_geometry_from_zip(zip_path, zsha, geom_dir)
        geoms = {(gs, float(L)): json.loads((geom_dir / f"go_s{gs}_L{L}.json").read_text(encoding="utf-8"))
                 for gs, L in ((101, 12), (202, 12), (303, 12), (101, 24))}

        # Q8(a): bitwise dt_us match on real go_s101_L12
        g101 = geoms[(101, 12.0)]
        fids101, ws101 = R._assign_bond_formats(g101["pairs"], "C-mean_A1", 1)
        for kn in ("flat_punch", "bpm_E_over_d"):
            dsub = td / f"dt_chk_{kn}"
            dsub.mkdir()
            _, _, meta = R._write_pellet_data_and_coeffs(
                dsub, g101, fids101, ws101, E_GPa=22.06, nu=0.356, r_s=1.0,
                law_form="linear_brittle_energy_equivalent", Kn_law=kn, zeta_damp=0.0,
            )
            p = dt_pin[kn]
            dt_calc = (meta["T_b_min_ns"] * 1e-3) / float(p["chosen"]["div"])
            print(f"  q8a_{kn}: Tb_eq={meta['T_b_min_ns'] == p['T_b_min_ns']} dt_bitwise_eq={dt_calc == p['chosen']['dt_us']}")

        # Q1 + Q2(a) + Q9(d): 54/54 deck & data byte-equality
        OLD = load_d94_runner(td)
        cap_lmp = td / "cap_lmp.py"
        cap_lmp.write_text(
            "#!/usr/bin/env python3\nimport os, sys\nfrom pathlib import Path\n"
            "argv = sys.argv[1:]\ndeck = argv[argv.index('-in') + 1]\ncap = Path(os.environ['CAP_DIR'])\n"
            "(cap / 'in.pellet').write_bytes(Path(deck).read_bytes())\n"
            "(cap / 'pellet.data').write_bytes((Path.cwd() / 'pellet.data').read_bytes())\n"
            "(cap / 'argv.txt').write_text(' '.join(argv) + '\\n', encoding='utf-8')\nsys.exit(99)\n",
            encoding="utf-8",
        )
        cap_lmp.chmod(0o755)

        def cap_one(mod, sp, g, dt_u, dt_b, tag):
            cdir = td / f"cap_{tag}"
            if cdir.exists():
                shutil.rmtree(cdir)
            cdir.mkdir()
            os.environ["CAP_DIR"] = str(cdir)
            try:
                mod.run_single_pellet_arm(str(cap_lmp), dict(sp), g, dt_u, dt_b, td / f"out_{tag}")
            except RuntimeError as exc:
                assert "rc=99" in str(exc)
            return ((cdir / "in.pellet").read_bytes(), (cdir / "pellet.data").read_bytes(),
                    [Path(x).name if "/" in x else x for x in (cdir / "argv.txt").read_text().strip().split()])

        specs54 = R.build_54_matrix()
        q1_deck = q1_data = q1_argv = q2_data = q2_e1 = q2_e0 = q2_argv = 0
        rr_cache = {}
        for idx, s in enumerate(specs54):
            sp = dict(s)
            if sp.get("unload_eps") == "AUTO":
                sp["unload_eps"] = 0.004
            g = geoms[(sp["geom_seed"], float(sp.get("L0_um", 12.0)))]
            kn = sp.get("Kn_law", "flat_punch")
            dt_u, dt_b = dt_pin[kn]["chosen"]["dt_us"], dt_pin[kn]["chosen"]["dt_basis"]
            do, po, ao = cap_one(OLD, sp, g, dt_u, dt_b, f"o_{idx}")
            dn, pn, an = cap_one(R, sp, g, dt_u, dt_b, f"n_{idx}")
            q1_deck += int(do == dn)
            q1_data += int(po == pn)
            q1_argv += int(ao == an)

            dr, pr, ar = cap_one(R, dict(sp, rerun={"mode": "record_v1", "role": "main", "engpot": True}),
                                 g, dt_u, dt_b, f"r1_{idx}")
            dr0, _, _ = cap_one(R, dict(sp, rerun={"mode": "record_v1", "role": "main", "engpot": False}),
                                g, dt_u, dt_b, f"r0_{idx}")
            q2_data += int(po == pr)
            q2_argv += int(ar == ["-log", "log.lammps", "-in", "in.pellet"])
            ol = do.decode().splitlines()
            i_db = ol.index("dump dbon all local 400 bond.dump c_bprop[1] c_bprop[2] c_bl")
            exp1 = [
                "compute bl2 all bond/local dist engpot",
                "dump dbon100 all local 100 bond100.dump c_bprop[1] c_bprop[2] c_bl2[1] c_bl2[2]",
                "dump_modify dbon100 format float %.15g",
                "dump dposf all custom 200 posfine.dump id x y z",
                "dump_modify dposf sort id format float %.15g",
            ]
            exp0 = [
                "compute bl2 all bond/local dist",
                "dump dbon100 all local 100 bond100.dump c_bprop[1] c_bprop[2] c_bl2",
                "dump_modify dbon100 format float %.15g",
                "dump dposf all custom 200 posfine.dump id x y z",
                "dump_modify dposf sort id format float %.15g",
            ]
            q2_e1 += int(dr.decode().splitlines() == ol[:i_db + 1] + exp1 + ol[i_db + 1:])
            q2_e0 += int(dr0.decode().splitlines() == ol[:i_db + 1] + exp0 + ol[i_db + 1:])
            if sp["run_id"] in ("SENS_LEFM_A1", "SENS_W2p0_A1", "SENS_LEFM_Cmean", "SENS_W2p0_Cmean"):
                rr_cache[sp["run_id"]] = (dr, pr)

        print(f"  q1_54runs: deck_eq={q1_deck}/54 data_eq={q1_data}/54 argv_eq={q1_argv}/54")
        print(f"  q2a_54runs: data_eq={q2_data}/54 exact5_engpot={q2_e1}/54 exact5_noengpot={q2_e0}/54 argv_ok={q2_argv}/54")
        for a, b in R.DETERMINISM_PAIRS:
            print(f"  q9d_det_pair({a},{b}): deck_eq={rr_cache[a][0] == rr_cache[b][0]} data_eq={rr_cache[a][1] == rr_cache[b][1]}")

        # Q3 periodic-wrapping bond census across all 4 real G-O geometry caches
        for (gs, L0), g in sorted(geoms.items()):
            pos = g["positions"]
            Lx = g["box_final_um"]
            n_tot = len(g["pairs"])
            per_e = []
            per_rat = []
            for i1, j1, r0, a_val, _nz in g["pairs"]:
                p1, p2 = pos[i1 - 1], pos[j1 - 1]
                raw_d = math.dist(p1, p2)
                if abs(raw_d - r0) > 1e-3:
                    bp = M.map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=a_val, W_Jm2=R.W_CMEAN_A1)
                    dxr, dyr, dzr = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
                    dxm = dxr - Lx * round(dxr / Lx)
                    dym = dyr - Lx * round(dyr / Lx)
                    c = max(-1.0, min(1.0, (dxr * dxm + dyr * dym + dzr * dzr) / (raw_d * r0)))
                    gam = math.acos(c)
                    eb = 0.5 * (bp.k_r_micro * (raw_d - r0) ** 2 + bp.k_s_micro * (raw_d ** 2) * (gam ** 2))
                    per_e.append(eb)
                    per_rat.append(eb / bp.W_Ab_fJ)
            per_e.sort()
            print(f"  q3_geom(go_s{gs}_L{int(L0)}): N_p={g['n_particles']} N_b={n_tot} periodic={len(per_e)} "
                  f"({100.0 * len(per_e) / n_tot:.2f}%) corrupt_fJ_med={per_e[len(per_e)//2]:.3e} "
                  f"corrupt_fJ_max={per_e[-1]:.3e} ratio_WAb_range=[{min(per_rat):.2e},{max(per_rat):.2e}]")

        # Q9(a): count-only --compare-legacy-csv self-test on 12-07 per-run JSONs (ZERO value output!)
        leg_dir = td / "leg54"
        leg_dir.mkdir()
        n_ext = 0
        with zipfile.ZipFile(zip_path) as z:
            for nm in sorted(z.namelist()):
                if nm.endswith(".json") and "geometries" not in nm:
                    bn = Path(nm).name
                    if bn.startswith(("S101_", "S202_", "S303_", "SENS_")):
                        (leg_dir / bn).write_bytes(z.read(nm))
                        n_ext += 1
        r_cmp = subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts/req03_trackb_pellet_runner.py"),
             "--out-dir", str(leg_dir),
             "--compare-legacy-csv", str(ROOT / "docs/data/req03_trackb_pellet_20261207/req03_trackB_pellet.csv"),
             "--legacy-csv-sha256", PIN_FILES["docs/data/req03_trackb_pellet_20261207/req03_trackB_pellet.csv"][0]],
            capture_output=True, text=True,
        )
        cnt = json.loads((leg_dir / "registered" / "legacy_compare_counts.json").read_text(encoding="utf-8"))
        print(f"  q9a_legacy_compare: extracted={n_ext} rc={r_cmp.returncode} "
              f"all_same={cnt['all_same']} n_runs={cnt['n_runs']} missing={cnt['runs_missing']} "
              f"runs_with_diff={cnt['runs_with_diff']} fields_with_diff={cnt['fields_with_diff']}")

    if lmp_path is not None:
        print("\n=== S8. PINNED REAL lmp_serial CHECKS (Q2(d) FIXTURE, Q3 P1-01 COUNTEREXAMPLE, Q6(a) W_lat) ===")
        lsha = sha256_file(lmp_path)
        print(f"  lmp_sha256_match={lsha == PIN_LMP_SHA}")
        assert lsha == PIN_LMP_SHA

        # 1) Grammar fixture (245 spheres, 800 steps) + WITH vs WITHOUT 5 record lines byte-equality
        out_fx = td / "real_fx"
        res_fx = R.run_grammar_fixture(str(lmp_path), out_fx, dt_pin["flat_punch"]["chosen"]["dt_us"],
                                       dt_pin["flat_punch"]["chosen"]["dt_basis"], with_engpot=True)
        raw_fx = out_fx / "fixture" / "raw" / "FIXTURE_grammar"
        reg_fx = json.loads((out_fx / "fixture" / "registered" / "FIXTURE_grammar.json").read_text(encoding="utf-8"))
        print(f"  fixture_result: status={res_fx['status']} engpot_status={res_fx['engpot_status']} "
              f"two_rows={res_fx['trace_steps_with_two_rows']} more_rows={res_fx['trace_steps_with_more_rows']} "
              f"eeff_status={reg_fx['eeff_window']['status']} lat_status={reg_fx['lateral_reg']['status']}")

        # Decompress bond100.dump and verify step 0 & step 400 interior vs periodic sums vs trace pe
        b100 = td / "fx_b100.dump"
        with gzip.open(raw_fx / "bond100.dump.gz", "rb") as fi:
            b100.write_bytes(fi.read())
        g_fx = R._fixture_geometry()
        pm = {i + 1: p for i, p in enumerate(g_fx["positions"])}
        per_set = {(min(a, b), max(a, b)) for a, b, r0, _, _ in g_fx["pairs"] if abs(math.dist(pm[a], pm[b]) - r0) > 1e-3}
        tr_pe = {}
        for ln in (raw_fx / "trace.txt").read_text(encoding="utf-8").splitlines()[1:]:
            sp = ln.split()
            tr_pe.setdefault(int(round(float(sp[0]))), []).append(float(sp[10]))
        for step, cur, ncol in R.iter_local_dump(b100):
            if step in (0, 100, 400, 800):
                s_int = sum(v[1] for k, v in cur.items() if k not in per_set)
                s_per = sum(v[1] for k, v in cur.items() if k in per_set)
                print(f"  fixture_b100(step={step:3d}): ncol={ncol} trace_pe={tr_pe[step][0]:.6f} "
                      f"sum_int={s_int:.6f} sum_per={s_per:.6e}")

        # Strip the 5 record lines and compare trace.txt, bond.dump, pos.dump byte-for-byte
        rec_pfx = ("compute bl2 ", "dump dbon100 ", "dump_modify dbon100 ", "dump dposf ", "dump_modify dposf ")
        d_no = td / "fx_norec"
        d_no.mkdir()
        shutil.copy(raw_fx / "pellet.data", d_no / "pellet.data")
        deck_nr = "\n".join(ln for ln in (raw_fx / "in.pellet").read_text(encoding="utf-8").splitlines()
                            if not ln.startswith(rec_pfx)) + "\n"
        (d_no / "in.pellet").write_text(deck_nr, encoding="utf-8", newline="\n")
        p_nr = subprocess.run([str(lmp_path), "-log", "none", "-in", "in.pellet"], cwd=d_no, capture_output=True, text=True)
        assert p_nr.returncode == 0
        for fn in ("trace.txt", "bond.dump", "pos.dump"):
            b_ctrl = (d_no / fn).read_bytes()
            b_rr = (raw_fx / fn).read_bytes() if (raw_fx / fn).is_file() else gzip.decompress((raw_fx / (fn + ".gz")).read_bytes())
            print(f"  q2d_byte_eq({fn:9s}): equal={b_ctrl == b_rr} bytes={len(b_ctrl)}")

        # 2) Minimal 4-atom 2-bond P1-01 breaking counterexample (interior vs x-periodic identical bond)
        t4 = td / "p1_4atom"
        t4.mkdir()
        bp = M.map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=0.25, W_Jm2=0.43)
        (t4 / "per.data").write_text(
            "p1 counterexample\n4 atoms\n2 bonds\n1 atom types\n1 bond types\n"
            "0.0 6.3 xlo xhi\n0.0 6.3 ylo yhi\n0.0 6.3 zlo zhi\n\nAtoms # bpm/sphere\n\n"
            "1 1 1 1.0 1.64 1.00 3.15 3.15\n2 1 1 1.0 1.64 1.90 3.15 3.15\n"
            "3 1 1 1.0 1.64 5.85 3.15 1.15\n4 1 1 1.0 1.64 0.45 3.15 1.15\n\nBonds\n\n1 1 1 2\n2 1 3 4\n",
            encoding="utf-8", newline="\n",
        )
        dt_t = 1.0e-5
        vp = (1.2 * bp.u_c_um) / (1000 * dt_t)
        (t4 / "in.per").write_text(
            f"units micro\ndimension 3\nboundary p p f\natom_style bpm/sphere\natom_modify map yes\n"
            f"newton on off\ncomm_modify vel yes cutoff 3.0\nspecial_bonds lj 0.0 1.0 1.0 coul 1.0 1.0 1.0\n"
            f"read_data per.data extra/special/per/atom 10\nset group all quat 1 0 0 0\n"
            f"pair_style zero 1.5\npair_coeff * *\n"
            f"bond_style bpm/rotational overlay/pair no smooth no break yes frame average\n"
            f"bond_coeff 1 {bp.k_r_micro:.12e} {bp.k_s_micro:.12e} {bp.k_t_micro:.12e} {bp.k_b_micro:.12e} "
            f"{bp.f_rc_micro:.12e} {bp.f_sc_micro:.12e} {bp.tau_tc_micro:.12e} {bp.tau_bc_micro:.12e} 0 0 0 0\n"
            f"neighbor 0.5 bin\nneigh_modify delay 0 every 1 check no\n"
            f"group gfix id 1 3\ngroup gmov id 2 4\nfix mfix gfix move linear 0.0 0.0 0.0\n"
            f"fix mmov gmov move linear {vp:.15e} 0.0 0.0\ncompute pe all pe\n"
            f"compute bl2 all bond/local dist engpot\ncompute bprop all property/local batom1 batom2\n"
            f"variable st equal step\nvariable vpe equal c_pe\n"
            f"fix out all print 100 \"${{st}} ${{vpe}}\" file tr.txt screen no title \"step pe\"\n"
            f"dump dbon all local 100 b.dump c_bprop[1] c_bprop[2] c_bl2[1] c_bl2[2]\n"
            f"dump_modify dbon format float %.15g\ntimestep {dt_t:.15e}\nthermo 0\nrun 1000\n",
            encoding="utf-8", newline="\n",
        )
        p4 = subprocess.run([str(lmp_path), "-log", "none", "-in", "in.per"], cwd=t4, capture_output=True, text=True)
        assert p4.returncode == 0
        pe4 = {int(ln.split()[0]): float(ln.split()[1]) for ln in (t4 / "tr.txt").read_text().splitlines()[1:]}
        for step, cur, _ in R.iter_local_dump(t4 / "b.dump"):
            if step in (0, 800, 900):
                e_int = cur[(1, 2)][1] if (1, 2) in cur else None
                e_per = cur[(3, 4)][1] if (3, 4) in cur else None
                print(f"  p1_4atom(step={step:3d}): trace_pe={pe4[step]:.6f} "
                      f"bond12_int={e_int if e_int is None else f'{e_int:.6f}'} "
                      f"bond34_per={e_per if e_per is None else f'{e_per:.6f}'}")

        # 3) Exact single-step change_box W_lat sign check
        tw = td / "wlat_2atom"
        tw.mkdir()
        (tw / "b.data").write_text(
            "wlat\n2 atoms\n1 bonds\n1 atom types\n1 bond types\n"
            "0.0 6.3 xlo xhi\n0.0 6.3 ylo yhi\n0.0 6.3 zlo zhi\n\nAtoms # bpm/sphere\n\n"
            "1 1 1 1.0 1.64 2.00 3.15 3.15\n2 1 1 1.0 1.64 2.90 3.15 3.15\n\nBonds\n\n1 1 1 2\n",
            encoding="utf-8", newline="\n",
        )
        (tw / "in.wlat").write_text(
            f"units micro\ndimension 3\nboundary p p f\natom_style bpm/sphere\natom_modify map yes\n"
            f"newton on off\ncomm_modify vel yes cutoff 3.0\nspecial_bonds lj 0.0 1.0 1.0 coul 1.0 1.0 1.0\n"
            f"read_data b.data extra/special/per/atom 10\nset group all quat 1 0 0 0\n"
            f"pair_style zero 1.5\npair_coeff * *\n"
            f"bond_style bpm/rotational overlay/pair no smooth no break yes frame average\n"
            f"bond_coeff 1 {bp.k_r_micro:.12e} {bp.k_s_micro:.12e} {bp.k_t_micro:.12e} {bp.k_b_micro:.12e} "
            f"{bp.f_rc_micro:.12e} {bp.f_sc_micro:.12e} {bp.tau_tc_micro:.12e} {bp.tau_bc_micro:.12e} 0 0 0 0\n"
            f"neighbor 0.5 bin\nneigh_modify delay 0 every 1 check no\n"
            f"compute pvir all pressure NULL virial\ncompute pe all pe\n"
            f"variable st equal step\nvariable clx equal lx\nvariable cly equal ly\nvariable clz equal lz\n"
            f"variable sxx equal c_pvir[1]\nvariable vpe equal c_pe\n"
            f"fix out all print 1 \"${{st}} ${{clx}} ${{cly}} ${{clz}} ${{sxx}} ${{vpe}}\" file tr.txt screen no title \"step lx ly lz sxx pe\"\n"
            f"thermo 0\nrun 0\nchange_box all x scale 1.002 remap\nrun 0\nchange_box all x scale 0.999 remap\nrun 0\n",
            encoding="utf-8", newline="\n",
        )
        pw = subprocess.run([str(lmp_path), "-log", "none", "-in", "in.wlat"], cwd=tw, capture_output=True, text=True)
        assert pw.returncode == 0
        wrows = [list(map(float, ln.split())) for ln in (tw / "tr.txt").read_text().splitlines()[1:] if ln.strip()]
        for i in range(1, len(wrows)):
            a, b = wrows[i - 1], wrows[i]
            va, vb = a[1] * a[2] * a[3], b[1] * b[2] * b[3]
            wl = 0.5 * (a[4] * va + b[4] * vb) * (b[1] - a[1]) / a[1]
            dpe = b[5] - a[5]
            print(f"  q6a_wlat_step({i-1}->{i}): W_lat={wl:+.6f} dPE={dpe:+.6f} rel_err={(wl - dpe) / abs(dpe):+.3e}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--traces-zip", default="", help="Optional path to AGY_REQ03B-TRACES-1208.zip")
    ap.add_argument("--lmp", default="", help="Optional path to pinned lmp_serial (sha256 228499ff...)")
    args = ap.parse_args()
    with tempfile.TemporaryDirectory(prefix="agy_verify_rr_") as td_s:
        td = Path(td_s)
        section_repo_only(td)
        zp = Path(args.traces_zip) if args.traces_zip else None
        lp = Path(args.lmp) if args.lmp else None
        if zp is not None or lp is not None:
            section_zip_and_lmp(td, zp, lp)


if __name__ == "__main__":
    main()
