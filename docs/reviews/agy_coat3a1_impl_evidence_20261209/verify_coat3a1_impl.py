#!/usr/bin/env python3
"""Deterministic independent verification suite for COAT3A1-IMPL-1209.

Verifies Stage 3A-1 W_ad > 0 implementation (C3-07, T_AD1..T_AD7), closure of
COAT3A1-R2-P2-01 / R2-P3-01..02, bit-exact non-regression vs upstream afd05b631,
and direct deterministic counterexamples for COAT3A1-IMPL-P1-01..03, P2-01..03,
and P3-01..02.

No remote servers, no production hit2 runs, no timings, no host paths.
"""
from __future__ import annotations

import hashlib
import inspect
import io
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import warnings

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_stage3a as s3a  # noqa: E402

UPSTREAM_BASE_PIN = "afd05b6315a028ad68cbb7a9ecd34b26ff18227c"

EXPECTED_SHA256 = {
    "scripts/coating_mpm_stage3a.py": (
        "499d701443a429587ae5838135eb608ea52eb5224e5785f5037ca449029a77c5"
    ),
    "scripts/test_coating_stage3a1_adhesion.py": (
        "2f7314b208b873f0bd646a2b33717e6f26ecba998a5b0b6ce55790afd37e80e2"
    ),
    "docs/reviews/coating_stage3a1_prereg_draft_20261209.md": (
        "4f5a071bbb6633ae701549058ba15ea2aa1cbda36b064a600832f5e751ce4979"
    ),
    "docs/reviews/agy_coat3a1_impl_request_20261209.md": (
        "d1b8e34436f1675db094f3a13dc7be72b6d7bb8c76122a1a8f8e1e0d258759ed"
    ),
}


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def section(title: str) -> None:
    print(f"\n=== {title} ===")


def check_pins_and_hygiene() -> None:
    section("1. TARGET SHA-256 PINS & HYGIENE")
    priv_pat = re.compile(
        r"(?:[A-Za-z]:" + r"\\" + r"|/(?:ho" + r"me|mn" + r"t/[a-z])/|192\.168\.|10\.\d+\.\d+\.)"
    )
    for rel, exp in EXPECTED_SHA256.items():
        p = REPO / rel
        got = sha256_file(p)
        raw = p.read_bytes()
        cr = raw.count(b"\r")
        txt = raw.decode("utf-8")
        bt64 = re.findall(r"`[0-9a-fA-F]{64}`", txt)
        priv = priv_pat.findall(txt)
        ok = (got == exp) and (cr == 0) and (len(bt64) == 0) and (len(priv) == 0)
        print(f"PIN_HYGIENE {'OK' if ok else 'FAIL'} {rel} bytes={len(raw)} CR={cr} bt64={len(bt64)} sha256={got}")
        assert ok, f"Pin/hygiene failure on {rel}"


def check_unit_tests() -> None:
    section("2. UNIT TEST SUITES (-W DEFAULT, 0 WARNINGS)")
    for k in s3a.THREAD_ENV_KEYS:
        os.environ[k] = "1"
    for rel, exp_run in (
        ("scripts/test_coating_stage3a1_adhesion.py", 8),
        ("scripts/test_coating_stage3a0_amendment_and_contact.py", 11),
        ("scripts/test_coating_mpm_stage3a.py", 18),
    ):
        mod_name = Path(rel).stem
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromName(mod_name)
        buf = io.StringIO()
        with warnings.catch_warnings(record=True) as wrec:
            warnings.simplefilter("default")
            res = unittest.TextTestRunner(stream=buf, verbosity=0).run(suite)
        n_run = res.testsRun
        n_fail = len(res.failures) + len(res.errors)
        n_warn = len(wrec)
        print(f"UNITTEST {rel} ran={n_run} failed={n_fail} warnings={n_warn} ok={res.wasSuccessful()}")
        assert res.wasSuccessful() and n_run == exp_run and n_warn == 0


def check_q1_r2_closures() -> None:
    section("3. Q1 COAT3A1-R2-P2-01 & R2-P3-01..02 CLOSURE")
    prereg_txt = (REPO / "docs/reviews/coating_stage3a1_prereg_draft_20261209.md").read_text(encoding="utf-8")
    for token in ("+0.12%", "+0.03%", "+0.19%", "+0.42%", "Σ T_n(d_k)·½(v_k + v_{k+1}) dt_eff", "δ_p ≤ 0", "전역 단축"):
        present = token in prereg_txt
        print(f"PREREG_V2_TOKEN {token!r} present={present}")
        assert present

    # CLI --check-contact-cal quarantine tag & evaluate_contact_cal_6arms missing-key HOLD
    env = os.environ.copy()
    for k in s3a.THREAD_ENV_KEYS:
        env[k] = "1"
    r_cc = subprocess.run(
        [sys.executable, str(SCRIPTS / "coating_mpm_stage3a.py"), "--check-contact-cal", "--allow-no-git"],
        capture_output=True, text=True, env=env,
    )
    assert r_cc.returncode == 0, r_cc.stderr
    d_cc = json.loads(r_cc.stdout)
    ev_miss = s3a.evaluate_contact_cal_6arms({})
    print(
        f"R2_P3_02 check_contact_cal_status={d_cc.get('particle_am_status')} "
        f"missing_key_verdict={ev_miss.get('verdict')} missing_n={len(ev_miss.get('missing_arms', []))}"
    )
    assert d_cc.get("particle_am_status") == "QUARANTINED_COAT3A1_P1_01"
    assert ev_miss.get("verdict") == "CONTACT_CAL_HOLD" and len(ev_miss["missing_arms"]) == 6

    # P3-02 stale text observation in prereg v2 L10 & L18
    has_stale_unimpl = "점착 코드 **미구현" in prereg_txt
    has_old_sha = "22f63743cb78ed93f8ca25635385f3a78b1cab02f64610dafc5294bd1316eb88" in prereg_txt
    print(f"P3_02_STALE_PREREG_TEXT unimpl_note={has_stale_unimpl} old_sha_present={has_old_sha}")


def check_q2_bit_exact_and_boundary(eng) -> None:
    section("4. Q2 BIT-EXACT VS UPSTREAM afd05b631 (12c MU50 600 STEPS) & T_AD5 BOUNDARY")
    with tempfile.TemporaryDirectory(prefix="c3a1_bit_") as td:
        old_dir = Path(td) / "old"
        subprocess.check_call(
            ["git", "clone", "--shared", "--no-checkout", str(REPO), str(old_dir)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        subprocess.check_call(
            ["git", "-C", str(old_dir), "sparse-checkout", "init", "--cone"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        subprocess.check_call(
            ["git", "-C", str(old_dir), "sparse-checkout", "set", "scripts", "docs/reviews"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        subprocess.check_call(
            ["git", "-C", str(old_dir), "checkout", UPSTREAM_BASE_PIN],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        code = (
            "import json, sys; from pathlib import Path; "
            "sys.path.insert(0, str(Path(sys.argv[1]) / 'scripts')); "
            "import coating_mpm_stage3a as s3a; "
            "eng = s3a.load_engine(Path(sys.argv[1])); "
            "r = s3a.run_single_disk_steps(eng, arm_kind='A', cells=12, dt_nominal=s3a.dt_cfl(12), mu=0.5, w_ad=0.0, n_steps_override=600); "
            "print(json.dumps({'sha': r['final_state_sha256'], 'I_pinch': r['I_pinch'], 'cum_w_b': r['ledger_summary']['cum_w_b'], 'max_Pi': r['ledger_summary']['max_Pi']}))"
        )
        env = os.environ.copy()
        for k in s3a.THREAD_ENV_KEYS:
            env[k] = "1"
        old_j = json.loads(subprocess.check_output([sys.executable, "-c", code, str(old_dir)], env=env, text=True))
        new_j = json.loads(subprocess.check_output([sys.executable, "-c", code, str(REPO)], env=env, text=True))
    print(
        f"T_AD1_VS_AFD05B631 exact_match={old_j == new_j} sha={new_j['sha']} "
        f"I_pinch={new_j['I_pinch']:.12f} cum_w_b={new_j['cum_w_b']:.12e}"
    )
    assert old_j == new_j and new_j["I_pinch"] > 0.0

    # T_AD5 exact 4-neighbor boundary counts & perimeter conservation
    target_perim = 2.0 * math.pi * s3a.R_SE
    for c, want_n in ((18, 100), (24, 132), (36, 200)):
        bmask, ap = s3a.compute_boundary_set_and_area(c)
        pts, _ = s3a.seed_single_disk_r3(s3a.SE_CENTER, c)
        rel_err = abs(float(np.sum(ap)) - target_perim) / target_perim
        print(
            f"T_AD5 c={c} n_pts={len(pts)} n_b={int(np.sum(bmask))} want_n={want_n} "
            f"A_p={float(ap[bmask][0]):.10e} perim_rel_err={rel_err:.2e}"
        )
        assert len(bmask) == len(pts) and int(np.sum(bmask)) == want_n and rel_err < 1e-14


def check_q3_cohesive_law() -> None:
    section("5. Q3 1-DOF PULL-OFF (T_AD2), PARTIAL DAMAGE (T_AD3), UNCONTACTED (T_AD7)")
    # Exact 8 cases at 36c
    for w_star, sc_ratio in (
        (1e-4, 0.5),
        (3e-4, 0.5),
        (1e-3, 0.5),
        (3e-3, 0.5),
        (1e-2, 0.5),
        (1e-3, 1.0),
        (3e-3, 1.0),
        (1e-4, 1.0),
    ):
        w_ad = w_star * s3a.SIGMA_Y * s3a.D_SE
        sc = sc_ratio * s3a.SIGMA_Y
        ts = s3a.compute_cohesive_timestep(36, w_ad=w_ad, sigma_c=sc)
        r_sub = s3a.run_1dof_cohesive_pulloff(cells=36, w_ad=w_ad, sigma_c=sc, dt_step=ts["dt_eff"])
        r_un = s3a.run_1dof_cohesive_pulloff(cells=36, w_ad=w_ad, sigma_c=sc, dt_step=s3a.dt_cfl(36))
        print(
            f"T_AD2 W*={w_star:<6g} sc={sc_ratio:.1f} n_sub={ts['n_sub']} T/dt={ts['T_coh_over_dt_eff']:5.2f} "
            f"ke_eff={r_sub['rel_err_ke_work']*100:+6.2f}% trap_eff={r_sub['rel_err_trap_quad']*100:+6.2f}% "
            f"ke_n1={r_un['rel_err_ke_work']*100:+6.2f}% dcoh_rel={abs(r_sub['D_coh_per_area']-w_ad)/w_ad:.2e}"
        )
        assert abs(r_sub["rel_err_ke_work"]) <= 0.01 and abs(r_sub["rel_err_trap_quad"]) <= 0.01
        assert abs(r_sub["D_coh_per_area"] - w_ad) <= 1e-14 * w_ad
        if w_star == 1e-4:
            assert abs(r_un["rel_err_ke_work"]) > 0.01

    # T_AD3 analytic damage/dissipation exactness on unload-reload cycle
    w_ad = 1e-3 * s3a.SIGMA_Y * s3a.D_SE
    sc = 0.5 * s3a.SIGMA_Y
    dc = 2.0 * w_ad / sc
    d0 = s3a.ALPHA_B_COH * dc
    ap = np.array([1e-3], dtype=float)
    d_max = np.array([0.0])
    dmg = np.array([0.0])
    contacted = np.array([True])
    cum_dcoh = 0.0
    for val in (0.5 * d0, 0.5 * (d0 + dc), 0.1 * d0, 0.0, 0.5 * (d0 + dc), 0.8 * dc, 1.2 * dc, 0.3 * d0):
        tn, ecoh, ds, d_max, dmg = s3a.eval_bilinear_cohesive_step(
            np.array([val]), ap, contacted, d_max, dmg, w_ad=w_ad, sigma_c=sc
        )
        assert ds >= 0.0
        cum_dcoh += ds
    dcoh_err = abs(cum_dcoh - ap[0] * w_ad) / (ap[0] * w_ad)
    print(f"T_AD3 unload_reload_dcoh_rel_err={dcoh_err:.2e} final_D={float(dmg[0]):.1f} post_Tn={float(tn[0]):.1f}")
    assert dcoh_err < 1e-14 and float(dmg[0]) == 1.0 and float(tn[0]) == 0.0

    # T_AD7 uncontacted zero attraction
    tn_u, ecoh_u, ds_u, dm_u, dmg_u = s3a.eval_bilinear_cohesive_step(
        np.array([0.1 * dc, 0.5 * dc]), np.array([1e-3, 1e-3]), np.array([False, False]),
        np.zeros(2), np.zeros(2), w_ad=w_ad, sigma_c=sc,
    )
    print(f"T_AD7 uncontacted max_Tn={float(np.max(np.abs(tn_u))):.1f} E_coh={ecoh_u:.1f} D_coh={ds_u:.1f}")
    assert float(np.max(np.abs(tn_u))) == 0.0 and ecoh_u == 0.0 and ds_u == 0.0


def check_q4_active_mpm_and_full_cycle(eng) -> None:
    section("6. Q4 ACTIVE-CONTACT MPM (T_AD4/T_AD6) & FULL-CYCLE 12c TRANSITION")
    for w_star, label in ((0.0, "W0_NEG"), (3e-3, "W3e3_ATTACH")):
        w_ad = w_star * s3a.SIGMA_Y * s3a.D_SE
        r = s3a.run_single_disk_steps(
            eng, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(12), mu=0.5,
            w_ad=w_ad, sigma_c=0.5 * s3a.SIGMA_Y, contact_mode="legacy_node",
        )
        ls = r["ledger_summary"]
        ad = r["adhesion"]
        pi_pct = 100.0 * ls["max_Pi"] / max(ls["max_w_b"], 1e-18)
        print(
            f"FULL_12C {label:12s} steps={r['steps_done']} status={r['status']} "
            f"sep={r['separation']['outcome_category']} GL={r['gate_GL']['pass']} "
            f"Pi/Wb={pi_pct:.3f}% id_res={ls['max_identity_rel_residual']:.2e} "
            f"cont={ad['contacted_particles_max']} act={ad['active_coh_particles_max']} "
            f"rup={ad['ruptured_particles_end']} E_coh_max={ad['max_E_coh']:.3e} "
            f"D_coh={ls['cum_D_coh']:.3e} sum_pos={ls['sum_pos_subproj']:.1e} min_jbn={r['min_j_bn']:.1e}"
        )
        assert ls["max_identity_rel_residual"] <= 1e-12
        assert ls["sum_pos_subproj"] == 0.0 and ls["d_coh_sign_ok"] and r["min_j_bn"] >= 0.0
        if w_star > 0.0:
            assert ad["active_coh_particles_max"] > 0 and (ad["max_E_coh"] + ls["cum_D_coh"]) > 0.0
            assert r["separation"]["outcome_category"] == "ATTACHED"
        else:
            assert r["separation"]["outcome_category"] == "SEPARATED"


def check_q5_specs_and_counterexamples(eng) -> None:
    section("7. Q5 STAGE 3A-1 SPECS & DIRECT COUNTEREXAMPLES (P1-01..03, P2-01..02, P3-01)")
    # 11-arm specs + --check-stage3a1
    specs = s3a.build_stage3a1_specs()
    assert len(specs) == 11
    min_ratio = min(sp["T_coh_over_dt_eff"] for sp in specs if sp["w_ad"] > 0.0)
    print(f"STAGE3A1_SPECS n={len(specs)} all_legacy={all(sp['contact_mode']=='legacy_node' for sp in specs)} "
          f"all_mu50={all(sp['mu']==0.5 for sp in specs)} min_T_over_dt={min_ratio:.3f}")
    assert min_ratio >= 20.0

    # P1-01: w_ad == 0.0 writes float('inf') in adhesion.T_coh_over_dt_eff -> allow_nan=False crash!
    r_w0 = s3a.run_single_disk_steps(
        eng, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(12), mu=0.5, w_ad=0.0, n_steps_override=10
    )
    t_ratio_w0 = r_w0["adhesion"]["T_coh_over_dt_eff"]
    allow_nan_crashed = False
    try:
        json.dumps(r_w0, allow_nan=False)
    except ValueError as exc:
        allow_nan_crashed = "not JSON compliant" in str(exc)
    print(f"P1_01_WAD0_INF_CRASH T_coh_over_dt_eff={t_ratio_w0!r} allow_nan_false_ValueError={allow_nan_crashed}")
    assert math.isinf(t_ratio_w0) and allow_nan_crashed

    # P1-02: _run_one_worker omits sigma_c -> SC10 arms silently run at default 0.5*SIGMA_Y!
    wrk_src = inspect.getsource(s3a._run_one_worker)
    passes_sigma_c = "sigma_c=" in wrk_src
    spec_sc10 = next(sp for sp in specs if sp["arm_id"] == "S3A1_C36_MU50_W1e3_SC10")
    captured: dict[str, object] = {}
    orig_fn = s3a.run_single_disk_steps

    def _spy_run(*args, **kwargs):
        captured.update(kwargs)
        return {
            "status": "COMPLETE", "steps_done": 0, "elapsed_s": 0.0,
            "sigma_c_received": kwargs.get("sigma_c", "OMITTED_USES_DEFAULT_0.5_SY"),
        }

    with tempfile.TemporaryDirectory(prefix="c3a1_p102_") as td:
        s3a.run_single_disk_steps = _spy_run  # type: ignore[assignment]
        try:
            _, r_spy = s3a._run_one_worker((spec_sc10, td))
        finally:
            s3a.run_single_disk_steps = orig_fn  # type: ignore[assignment]
    # Also verify what compute_cohesive_timestep produces when sigma_c defaults to 0.5*SY vs spec 1.0*SY
    ts_want = s3a.compute_cohesive_timestep(36, w_ad=spec_sc10["w_ad"], sigma_c=spec_sc10["sigma_c"])
    ts_bug = s3a.compute_cohesive_timestep(36, w_ad=spec_sc10["w_ad"], sigma_c=s3a.SIGMA_C_DEFAULT)
    print(
        f"P1_02_WORKER_DROPS_SIGMA_C in_source={passes_sigma_c} spec_sigma_c={spec_sc10['sigma_c']} "
        f"forwarded={'sigma_c' in captured} want_nsub={ts_want['n_sub']} actual_bug_nsub={ts_bug['n_sub']}"
    )
    assert (not passes_sigma_c) and ("sigma_c" not in captured) and ts_want["n_sub"] == 2 and ts_bug["n_sub"] == 1

    # P1-03: Missing HOLD_FREE end theta_react(eps/2, eps, 2eps) in run_single_disk_steps receipt
    r_wpos = s3a.run_single_disk_steps(
        eng, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(12), mu=0.5,
        w_ad=3e-3 * s3a.SIGMA_Y * s3a.D_SE, sigma_c=0.5 * s3a.SIGMA_Y, n_steps_override=10,
    )
    theta_keys = sorted(k for k in r_wpos.keys() if "theta" in k.lower() or "hold_free" in k.lower())
    has_hf_theta_react = any("hold_free" in k.lower() and "theta_react" in k.lower() for k in r_wpos.keys())
    print(f"P1_03_MISSING_HOLD_FREE_THETA_REACT receipt_keys={theta_keys} has_hold_free_theta_react={has_hf_theta_react}")
    assert not has_hf_theta_react

    # P2-01: classify_separation_from_history misclassifies single zero-compressive-impulse tail as SEPARATED
    hist = [
        {"step": 1, "phase": "RELEASE", "time": 1.0, "am_jn_sum": 1e-5, "com_v": [0.0, 0.0], "ke": 1e-8},
        {"step": 2, "phase": "HOLD_FREE", "time": 2.0, "am_jn_sum": 1e-6, "com_v": [0.0, 0.0], "ke": 1e-9},
        {"step": 3, "phase": "HOLD_FREE", "time": 2.01, "am_jn_sum": 0.0, "com_v": [0.0, 0.0], "ke": 1e-9},
    ]
    sep_syn = s3a.classify_separation_from_history(hist, status="COMPLETE", domain_exit_info=None)
    print(f"P2_01_PURE_TENSION_SEPARATED_FALSE_POS outcome={sep_syn['outcome_category']} sep_step={sep_syn['separation_step']}")
    assert sep_syn["outcome_category"] == "SEPARATED"

    # P2-02: evaluate_gate_gl ignores d_coh_sign_ok=False & id_res=0.5; W_ad>0 stamps Stage 3A-0 registration/scope
    fake_ls = {
        "max_w_b": 1e-5, "max_Pi": 0.0, "sum_pos_subproj": 0.0,
        "d_xfer_sign_ok": True, "d_pl_sign_ok": True,
        "d_coh_sign_ok": False, "cum_D_coh": -1.0, "max_identity_rel_residual": 0.5,
    }
    gl_pass = s3a.evaluate_gate_gl(fake_ls, is_arm_b=False)["pass"]
    print(
        f"P2_02_GL_AND_SCOPE bad_coh_gl_pass={gl_pass} "
        f"wad_pos_reg={r_wpos['registration']!r} wad_pos_scope={r_wpos['study_scope']!r}"
    )
    assert gl_pass is True and r_wpos["registration"] == s3a.REGISTRATION

    # P3-01: eval_bilinear_cohesive_step(sigma_c=0.0) raises ZeroDivisionError
    exc_name = "NONE"
    try:
        s3a.eval_bilinear_cohesive_step(
            np.array([1e-4]), np.array([1e-3]), np.array([True]),
            np.array([0.0]), np.array([0.0]), w_ad=1e-4, sigma_c=0.0,
        )
    except Exception as exc:
        exc_name = type(exc).__name__
    print(f"P3_01_SIGMA_C_ZERO exc={exc_name}")
    assert exc_name == "ZeroDivisionError"


def main() -> int:
    print("COAT3A1-IMPL-1209 INDEPENDENT DETERMINISTIC VERIFICATION")
    check_pins_and_hygiene()
    check_unit_tests()
    check_q1_r2_closures()
    eng = s3a.load_engine(REPO)
    check_q2_bit_exact_and_boundary(eng)
    check_q3_cohesive_law()
    check_q4_active_mpm_and_full_cycle(eng)
    check_q5_specs_and_counterexamples(eng)
    print("\nALL_CHECKS_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
