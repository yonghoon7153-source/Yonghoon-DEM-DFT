#!/usr/bin/env python3
"""Independent narrow-recheck verification & numerical cross-check for COAT3A1-IMPL2-1209.

Strictly deterministic (no wall-clock timings, no host paths, no git commit pins).
Local CPU unit & 12c checks only (0 production hit2 runs, 0 remote calls).
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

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
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_stage3a as s3a  # noqa: E402


def _sha256(path: Path) -> tuple[int, str]:
    raw = path.read_bytes()
    return len(raw), hashlib.sha256(raw).hexdigest()


def _indep_stage3a1_arm_math(cells: int, w_star: float, sc_ratio: float, dt_base: float) -> dict[str, float | int]:
    c = int(cells)
    limit = 4 * c * c
    coords = [(j, l) for j in range(-c, c) for l in range(-c, c) if (2 * j + 1) ** 2 + (2 * l + 1) ** 2 < limit]
    cset = set(coords)
    n_p = len(coords)
    n_b = sum(
        1
        for (j, l) in coords
        if any((j + dj, l + dl) not in cset for dj, dl in ((-1, 0), (1, 0), (0, -1), (0, 1)))
    )
    m_p = math.pi * (s3a.R_SE ** 2) / float(n_p)
    a_p = 2.0 * math.pi * s3a.R_SE / float(n_b)
    w_ad = float(w_star) * s3a.SIGMA_Y * s3a.D_SE
    sc = float(sc_ratio) * s3a.SIGMA_Y
    if w_ad == 0.0:
        return {"n_b": n_b, "n_sub": 1, "dt_eff": dt_base, "T_coh_over_dt_eff": math.inf}
    k_coh = 2.5 * sc * sc / w_ad
    t_coh = 2.0 * math.pi * math.sqrt(m_p / (a_p * k_coh))
    n_sub = max(1, int(math.ceil(20.0 * dt_base / t_coh)))
    dt_eff = dt_base / float(n_sub)
    return {"n_b": n_b, "n_sub": n_sub, "dt_eff": dt_eff, "T_coh_over_dt_eff": t_coh / dt_eff}


def _call_worker_quiet(spec: dict, td: str) -> tuple[str, dict]:
    with contextlib.redirect_stdout(io.StringIO()):
        return s3a._run_one_worker((spec, td))


def main() -> int:
    eng = s3a.load_engine(REPO)
    env = dict(os.environ)
    for k in s3a.THREAD_ENV_KEYS:
        env[k] = "1"

    print("=== SECTION 1: TARGET FILES, HASHES & PREREG ALIGNMENT ===")
    target_checks = [
        ("scripts/coating_mpm_stage3a.py", 150232, "e2783fb8578b0b7f8d096feb18d7e49aa915eb513ddb3bdbe4078e1241900a38"),
        ("scripts/test_coating_stage3a1_adhesion.py", 26187, "cc57f25eacb5b0b36e5bf1510ebbfa65f23bf168fe4de9b6125c0d92a591399a"),
        ("scripts/test_coating_stage3a0_amendment_and_contact.py", None, "e5cc39a405efa4afb53f06a9d5d4680cb7138f34d86d4a253ca2c3ef571a0a6c"),
        ("docs/reviews/coating_stage3a1_prereg_draft_20261209.md", 21095, "05a8f4679a208ae9e4f7aa46533daef9c4e4b609918778c42b5753285a3a5b54"),
        ("docs/reviews/agy_coat3a1_impl2_request_20261209.md", 4716, "a0158f054eefed138cd9cad81121c2eabb5daa8f1880d585d2964d7974379a90"),
    ]
    for rel, want_sz, want_sha in target_checks:
        sz, sha = _sha256(REPO / rel)
        sz_ok = (want_sz is None or sz == want_sz)
        sha_ok = (sha == want_sha)
        print(f"FILE {rel}: bytes={sz} sz_ok={sz_ok} sha256={sha} sha_ok={sha_ok}")

    prereg_txt = (REPO / "docs/reviews/coating_stage3a1_prereg_draft_20261209.md").read_text(encoding="utf-8")
    print(f"CODE_FILES_TO_HASH_COUNT={len(s3a.CODE_FILES_TO_HASH)}")
    for rel in (
        "scripts/test_coating_stage3a0_amendment_and_contact.py",
        "scripts/test_coating_stage3a1_adhesion.py",
        "docs/reviews/coating_stage3a1_prereg_draft_20261209.md",
    ):
        print(f"CODE_HASH_LIST_HAS {rel}: {rel in s3a.CODE_FILES_TO_HASH}")
    print(
        "PREREG_V2_ALIGNMENT: "
        f"has_impl2_status={'COAT3A1-IMPL2-1209' in prereg_txt} "
        f"has_union_def={'compressive_am_nodes_union_active_cohesive_particles' in prereg_txt} "
        f"has_new_driver_sha={'e2783fb8578b0b7f8d096feb18d7e49aa915eb513ddb3bdbe4078e1241900a38' in prereg_txt} "
        f"has_new_test_sha={'cc57f25eacb5b0b36e5bf1510ebbfa65f23bf168fe4de9b6125c0d92a591399a' in prereg_txt}"
    )

    print("\n=== SECTION 2: R1 & R2 INDEPENDENT 11-ARM SPEC MATH, WORKER & CACHE-SKIP ===")
    specs = s3a.build_stage3a1_specs()
    dt36_ind = 0.35 / (600.0 * s3a.C_P)
    print(f"STAGE3A1_SPEC_COUNT={len(specs)}")
    for sp in specs:
        dt_base = 0.5 * dt36_ind if sp["arm_id"].endswith("_DT2") else dt36_ind
        ind = _indep_stage3a1_arm_math(sp["cells"], sp["w_star"], sp["sigma_c_over_sigma_y"], dt_base)
        nsub_ok = int(ind["n_sub"]) == int(sp["n_sub"])
        dt_diff = abs(float(ind["dt_eff"]) - float(sp["dt_eff"]))
        r_ind = float(ind["T_coh_over_dt_eff"])
        r_sp = float(sp["T_coh_over_dt_eff"])
        r_ok = (math.isinf(r_ind) and math.isinf(r_sp)) or abs(r_ind - r_sp) <= 1e-12
        r_str = "inf" if math.isinf(r_ind) else f"{r_ind:.6f}"
        print(
            f"SPEC {sp['arm_id']:28s} c={sp['cells']:2d} w*={sp['w_star']:6.0e} "
            f"sc/sy={sp['sigma_c_over_sigma_y']:.1f} n_sub={sp['n_sub']}({nsub_ok}) "
            f"T_coh/dt={r_str}({r_ok}) dt_diff={dt_diff:.2e}"
        )

    dt12 = s3a.dt_cfl(12)
    with tempfile.TemporaryDirectory() as td:
        # R1: Stage 3A-1 W0 worker JSON allow_nan=False
        sp_w0 = dict(specs[0])
        sp_w0.update({"arm_id": "V_W0_12C", "cells": 12, "dt_nominal": dt12, "dt_eff": dt12, "n_sub": 1, "n_steps_override": 15})
        _call_worker_quiet(sp_w0, td)
        rec_w0 = json.loads((Path(td) / "V_W0_12C" / "arm_receipt.json").read_text(encoding="utf-8"))
        print(
            f"R1_WORKER_3A1_W0: status={rec_w0['status']} T_coh={rec_w0['adhesion']['T_coh']} "
            f"T_coh_over_dt_eff={rec_w0['adhesion']['T_coh_over_dt_eff']} "
            f"reg={rec_w0['registration']} scope={rec_w0['study_scope']}"
        )

        # R1/R4: Stage 3A-0 default spec (w_ad=0, no registration/study_scope in spec)
        sp_3a0 = dict([s for s in s3a.build_stage3a0_specs() if s["group"] == "A" and s["cells"] == 18][0])
        sp_3a0.update({"arm_id": "V_3A0_12C", "cells": 12, "dt_nominal": dt12, "n_steps_override": 15})
        _call_worker_quiet(sp_3a0, td)
        rec_3a0 = json.loads((Path(td) / "V_3A0_12C" / "arm_receipt.json").read_text(encoding="utf-8"))
        print(
            f"R1_WORKER_3A0_W0: status={rec_3a0['status']} T_coh={rec_3a0['adhesion']['T_coh']} "
            f"T_coh_over_dt_eff={rec_3a0['adhesion']['T_coh_over_dt_eff']} "
            f"reg={rec_3a0['registration']} scope={rec_3a0['study_scope']}"
        )

        # R2: SC10 worker forwarding (12c -> n_sub=3, sigma_c=0.04)
        ind_12_sc10 = _indep_stage3a1_arm_math(12, 1e-3, 1.0, dt12)
        sp_sc10 = dict(specs[6])  # S3A1_C36_MU50_W1e3_SC10
        sp_sc10.update({
            "arm_id": "V_SC10_12C", "cells": 12, "dt_nominal": dt12,
            "dt_eff": float(ind_12_sc10["dt_eff"]), "n_sub": int(ind_12_sc10["n_sub"]),
            "n_steps_override": 15,
        })
        _call_worker_quiet(sp_sc10, td)
        rec_sc10 = json.loads((Path(td) / "V_SC10_12C" / "arm_receipt.json").read_text(encoding="utf-8"))
        print(
            f"R2_WORKER_SC10_12C: sigma_c={rec_sc10['sigma_c']:.6f} sc/sy={rec_sc10['adhesion']['sigma_c_over_sigma_y']:.3f} "
            f"n_sub={rec_sc10['adhesion']['n_sub']} dt_diff={abs(rec_sc10['dt_eff'] - float(ind_12_sc10['dt_eff'])):.2e} "
            f"reg={rec_sc10['registration']} scope={rec_sc10['study_scope']}"
        )

        # R2: Fail-closed RuntimeError on spec <-> receipt n_sub mismatch
        sp_bad = dict(sp_sc10, arm_id="V_BAD_NSUB", n_sub=1, dt_eff=dt12)
        try:
            _call_worker_quiet(sp_bad, td)
            print("R2_FAIL_CLOSED_NSUB: UNEXPECTED_NO_ERROR")
        except RuntimeError as exc:
            wrote = (Path(td) / "V_BAD_NSUB" / "arm_receipt.json").exists()
            print(f"R2_FAIL_CLOSED_NSUB: RuntimeError=True receipt_written={wrote} msg={exc}")

        # R2: Cache-skip verification + P2-02 cells/mu counterexample
        cdir = Path(td) / "V_CACHE"
        cdir.mkdir(parents=True)
        base_sp = {
            "arm_id": "V_CACHE", "group": "PRIMARY_SWEEP", "arm_kind": "A",
            "contact_mode": "legacy_node", "registration": s3a.STAGE3A1_REGISTRATION,
            "study_scope": s3a.STAGE3A1_STUDY_SCOPE, "cells": 12, "dt_nominal": dt12,
            "dt_eff": dt12, "n_sub": 1, "mu": 0.5, "w_ad": 0.0, "sigma_c": 0.02, "limit_s": 60.0,
        }
        cached_obj = {
            "arm_id": "V_CACHE", "status": "COMPLETE", "w_ad": 0.0, "sigma_c": 0.02,
            "contact_mode": "legacy_node", "cells": 12, "mu": 0.5, "dt_nominal": dt12,
            "dt_eff": dt12, "adhesion": {"n_sub": 1}, "marker": "CACHED",
        }
        (cdir / "arm_receipt.json").write_text(json.dumps(cached_obj), encoding="utf-8")
        _, r_hit = _call_worker_quiet(base_sp, td)
        print(f"R2_CACHE_EXACT_HIT: skipped={r_hit.get('marker') == 'CACHED'}")

        orig_run = s3a.run_single_disk_steps
        def _sentinel_run(*args, **kwargs):
            raise RuntimeError("SENTINEL_RERUN")
        s3a.run_single_disk_steps = _sentinel_run
        try:
            for fld, bval in (("sigma_c", 0.04), ("w_ad", 1e-6), ("contact_mode", "particle_am"), ("n_sub", 2), ("cells", 18), ("mu", 0.0)):
                try:
                    _, r_t = _call_worker_quiet(dict(base_sp, **{fld: bval}), td)
                    print(f"R2_CACHE_MISMATCH {fld:12s}: rejected=False false_skip={r_t.get('marker') == 'CACHED'}")
                except RuntimeError as exc:
                    print(f"R2_CACHE_MISMATCH {fld:12s}: rejected={str(exc) == 'SENTINEL_RERUN'} false_skip=False")
        finally:
            s3a.run_single_disk_steps = orig_run

    p_chk = subprocess.run(
        [sys.executable, str(SCRIPTS / "coating_mpm_stage3a.py"), "--check-stage3a1", "--allow-no-git"],
        cwd=str(REPO), env=env, capture_output=True, text=True,
    )
    d_chk = json.loads(p_chk.stdout)
    print(
        f"CLI_CHECK_STAGE3A1: rc={p_chk.returncode} status={d_chk['status']} n_arms={d_chk['n_arms']} "
        f"n_code_hashes={len(d_chk['provenance']['code_hashes'])} "
        f"has_inf_nan={'Infinity' in p_chk.stdout or 'NaN' in p_chk.stdout} "
        f"w0_ratio={d_chk['arms'][0]['T_coh_over_dt_eff']} min_ratio={d_chk['min_T_coh_over_dt_eff']:.6f}"
    )

    print("\n=== SECTION 3: R3 FULL-CYCLE 12c HOLD_FREE READOUT & SEPARATION CLASSIFIER ===")
    for tag, ws, scr in (
        ("W0_SC05", 0.0, 0.5),
        ("W3e3_SC05", 3e-3, 0.5),
        ("W3e3_SC10", 3e-3, 1.0),
        ("W1e2_SC05", 1e-2, 0.5),
    ):
        r = s3a.run_single_disk_steps(
            eng, arm_kind="A", cells=12, dt_nominal=dt12, mu=0.5,
            w_ad=ws * s3a.SIGMA_Y * s3a.D_SE, sigma_c=scr * s3a.SIGMA_Y, contact_mode="legacy_node",
        )
        th_e = r["theta_react_hold_free_end_deg"]
        th_m = r["theta_react_hold_free_tail_median_deg"]
        th_c = r["theta_react_hold_free_end_comp_only_deg"]
        th_g = r["theta_gap_hold_free_end_deg"]
        lc_th_ind = s3a.R_AM * math.radians(th_e["eps"])
        lc_th_diff = abs(lc_th_ind - float(r["L_c_theta_hold_free_end"]))
        ls = r["ledger_summary"]
        print(
            f"FULL12C {tag:9s}: st={r['status']} cat={r['separation']['outcome_category']:9s} "
            f"def={r['theta_react_hold_free_definition']} "
            f"end=({th_e['eps_half']:.4f},{th_e['eps']:.4f},{th_e['eps_double']:.4f}) "
            f"med=({th_m['eps_half']:.4f},{th_m['eps']:.4f},{th_m['eps_double']:.4f}) "
            f"comp_eps={th_c['eps']:.4f} gap_eps={th_g['eps']:.4f} "
            f"Lc_th_diff={lc_th_diff:.2e} Lc_jn_hf={r['L_c_jn_hold_free_end']:.6f} "
            f"GL={r['gate_GL']['pass']} Gth={r['gate_Gtheta']['pass']} "
            f"id_res={ls['max_identity_rel_residual']:.2e} Dcoh={ls['cum_D_coh']:.4e} "
            f"jbn={r['min_j_bn']:.2e} reg={r['registration']}"
        )

    # classify_separation_from_history independent matrix (including legacy Stage 3A-0 dict without new keys)
    sep_cases = [
        ("pure_tension", [
            {"step": 1, "phase": "RELEASE", "time": 1.0, "am_jn_sum": 1e-4, "active_coh_particles": 0, "e_coh": 0.0, "intact_bonded_particles": 3, "com_v": [0.0, 0.0], "ke": 1e-8},
            {"step": 2, "phase": "HOLD_FREE", "time": 1.1, "am_jn_sum": 0.0, "active_coh_particles": 2, "e_coh": 1e-9, "intact_bonded_particles": 3, "com_v": [0.0, 1e-4], "ke": 1e-8},
        ], "COMPLETE", None),
        ("zero_cross_intact", [
            {"step": 1, "phase": "RELEASE", "time": 1.0, "am_jn_sum": 1e-4, "active_coh_particles": 0, "e_coh": 0.0, "intact_bonded_particles": 2, "com_v": [0.0, 0.0], "ke": 1e-8},
            {"step": 2, "phase": "HOLD_FREE", "time": 1.1, "am_jn_sum": 0.0, "active_coh_particles": 0, "e_coh": 0.0, "intact_bonded_particles": 2, "com_v": [0.0, 1e-4], "ke": 1e-8},
        ], "COMPLETE", None),
        ("all_ruptured", [
            {"step": 1, "phase": "RELEASE", "time": 1.0, "am_jn_sum": 1e-4, "active_coh_particles": 2, "e_coh": 1e-9, "intact_bonded_particles": 2, "com_v": [0.0, 0.0], "ke": 1e-8},
            {"step": 2, "phase": "HOLD_FREE", "time": 1.1, "am_jn_sum": 0.0, "active_coh_particles": 0, "e_coh": 0.0, "intact_bonded_particles": 0, "com_v": [0.0, 1e-3], "ke": 1e-8},
        ], "COMPLETE", None),
        ("legacy_3a0_no_coh_keys", [
            {"step": 1, "phase": "RELEASE", "time": 1.0, "am_jn_sum": 1e-4, "com_v": [0.0, 0.0], "ke": 1e-8},
            {"step": 2, "phase": "HOLD_FREE", "time": 1.1, "am_jn_sum": 0.0, "com_v": [0.0, 1e-3], "ke": 1e-8},
        ], "COMPLETE", None),
        ("domain_exit_hf", [
            {"step": 1, "phase": "HOLD_FREE", "time": 1.0, "am_jn_sum": 0.0, "active_coh_particles": 0, "e_coh": 0.0, "intact_bonded_particles": 0, "com_v": [0.0, 1e-2], "ke": 1e-7},
        ], "DOMAIN_EXIT_HOLD_FREE", {"exit_step": 2, "exit_phase": "HOLD_FREE"}),
    ]
    for cname, hist, st, dex in sep_cases:
        out = s3a.classify_separation_from_history(hist, status=st, domain_exit_info=dex)
        print(f"SEP_CASE {cname:24s}: cat={out['outcome_category']} sep_step={out['separation_step']} exit_step={out['exit_step']}")

    print("\n=== SECTION 4: R4 GATE_GL, STAGE3A1 SUITE EVALUATOR & COUNTEREXAMPLES ===")
    base_ls = {
        "max_w_b": 1e-5, "max_Pi": 0.0, "sum_pos_subproj": 0.0,
        "d_xfer_sign_ok": True, "d_pl_sign_ok": True, "d_coh_sign_ok": True,
        "cum_D_coh": 1e-8, "max_identity_rel_residual": 1e-15,
    }
    for lname, mod in (
        ("ok", {}),
        ("d_coh_sign_false", {"d_coh_sign_ok": False}),
        ("cum_D_coh_neg", {"cum_D_coh": -1e-6}),
        ("id_res_gt_1e12", {"max_identity_rel_residual": 1.01e-12}),
        ("id_res_nan", {"max_identity_rel_residual": float("nan")}),
    ):
        g = s3a.evaluate_gate_gl(dict(base_ls, **mod), is_arm_b=False)
        print(f"GATE_GL {lname:18s}: pass={g['pass']} ma={g['ma_dcoh_sign_ok']} ba={g['ba_id_res_ok']}")

    theta_by_w = {0.0: 0.0, 1e-4: 0.0, 3e-4: 6.0, 1e-3: 10.0, 3e-3: 14.0, 1e-2: 18.0}
    fake = {}
    for sp in specs:
        ws = sp["w_star"]
        th = theta_by_w[ws]
        cat = "SEPARATED" if ws <= 1e-4 else "ATTACHED"
        fake[sp["arm_id"]] = {
            "arm_id": sp["arm_id"], "status": "COMPLETE",
            "w_ad": sp["w_ad"], "sigma_c": sp["sigma_c"], "contact_mode": sp["contact_mode"],
            "cells": sp["cells"], "mu": sp["mu"], "min_j_bn": 0.0,
            "e_tot_release_start": 2.5e-6, "L_c_jn": 0.05, "L_c_theta": 0.055,
            "adhesion": {"n_sub": sp["n_sub"], "sigma_c_over_sigma_y": sp["sigma_c_over_sigma_y"]},
            "separation": {"outcome_category": cat},
            "gate_Gtheta": {"pass": (ws == 0.0)},
            "ledger_summary": dict(base_ls),
            "theta_react_hold_free_end_deg": {"eps_half": th * 0.9, "eps": th, "eps_double": th * 1.1},
            "theta_react_hold_free_tail_median_deg": {"eps_half": th * 0.9, "eps": th, "eps_double": th * 1.1},
        }
    ev_empty = s3a.evaluate_stage3a1_suite({})
    ev_ok = s3a.evaluate_stage3a1_suite(fake)
    print(f"SUITE_EMPTY: verdict={ev_empty['verdict']} missing={len(ev_empty['missing_arms'])}")
    print(f"SUITE_PASS: verdict={ev_ok['verdict']} all_gates={all(ev_ok['gates'].values())}")

    # Independent Lambda_jn / Lambda_theta check on W3e3
    lam_w3e3 = ev_ok["details"]["lambda_dual"]["S3A1_C36_MU50_W3e3_SC05"]
    want_ljn = (3e-3 * s3a.SIGMA_Y * s3a.D_SE) * 0.05 / 2.5e-6
    want_lth = (3e-3 * s3a.SIGMA_Y * s3a.D_SE) * 0.055 / 2.5e-6
    print(
        f"LAMBDA_DUAL_W3E3: L_jn={lam_w3e3['Lambda_jn']:.8f} diff={abs(lam_w3e3['Lambda_jn'] - want_ljn):.2e} "
        f"L_th={lam_w3e3['Lambda_theta']:.8f} diff={abs(lam_w3e3['Lambda_theta'] - want_lth):.2e} "
        f"ratio={lam_w3e3['L_c_theta_over_L_c_jn']:.6f}"
    )

    # Anti-forgery SC10
    fake_sc10_bad = {k: dict(v) for k, v in fake.items()}
    fake_sc10_bad["S3A1_C36_MU50_W1e3_SC10"] = dict(fake["S3A1_C36_MU50_W1e3_SC10"], sigma_c=0.5 * s3a.SIGMA_Y)
    ev_sc10 = s3a.evaluate_stage3a1_suite(fake_sc10_bad)
    print(f"SUITE_SC10_FORGERY: verdict={ev_sc10['verdict']} G1-SIGMA={ev_sc10['gates']['G1-SIGMA']}")

    # All SEPARATED -> 3A1_EXTEND_UPPER_SWEEP_NEEDED
    fake_ext = {
        k: dict(v, separation={"outcome_category": "SEPARATED"}, theta_react_hold_free_end_deg={"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0})
        for k, v in fake.items()
    }
    ev_ext = s3a.evaluate_stage3a1_suite(fake_ext)
    print(f"SUITE_ALL_SEPARATED: verdict={ev_ext['verdict']} G1-MONO={ev_ext['gates']['G1-MONO']}")

    # P2-01 counterexample: missing W0 theta_react -> inf -> allow_nan=False crash
    fake_p201 = {k: dict(v) for k, v in fake.items()}
    del fake_p201["S3A1_C36_MU50_W0_SC05"]["theta_react_hold_free_end_deg"]
    ev_p201 = s3a.evaluate_stage3a1_suite(fake_p201)
    try:
        json.dumps(ev_p201, allow_nan=False)
        p201_crash = False
    except ValueError:
        p201_crash = True
    print(f"P2_01_W0_MISSING_THETA: allow_nan_crash={p201_crash} w0_th={ev_p201['details']['G1-NEG']['theta_react_eps_deg']}")

    fake_p201b = {k: dict(v) for k, v in fake.items()}
    fake_p201b["S3A1_C36_MU50_W0_SC05"] = dict(fake["S3A1_C36_MU50_W0_SC05"], theta_react_hold_free_end_deg={"eps": None})
    try:
        s3a.evaluate_stage3a1_suite(fake_p201b)
        p201b_err = "NONE"
    except Exception as exc:
        p201b_err = type(exc).__name__
    print(f"P2_01_W0_NONE_THETA: exc={p201b_err}")

    # P2-02 counterexample: forged cells/contact_mode/w_ad/mu/n_sub passes suite
    fake_p202 = {k: dict(v) for k, v in fake.items()}
    fake_p202["S3A1_C24_MU50_W3e3_SC05"] = dict(fake["S3A1_C24_MU50_W3e3_SC05"], cells=36, contact_mode="particle_am")
    fake_p202["S3A1_C36_MU50_W1e2_SC05"] = dict(fake["S3A1_C36_MU50_W1e2_SC05"], w_ad=0.0, mu=0.0)
    fake_p202["S3A1_C36_MU50_W1e4_SC05"] = dict(fake["S3A1_C36_MU50_W1e4_SC05"], adhesion={"n_sub": 1})
    ev_p202 = s3a.evaluate_stage3a1_suite(fake_p202)
    print(f"P2_02_FORGED_RECEIPTS: verdict={ev_p202['verdict']} all_gates={all(ev_p202['gates'].values())}")

    # P3-01 counterexample: category flip ATT->SEP->ATT within 1 deg
    fake_p301 = {k: dict(v) for k, v in fake.items()}
    fake_p301["S3A1_C36_MU50_W1e4_SC05"] = dict(fake["S3A1_C36_MU50_W1e4_SC05"], separation={"outcome_category": "ATTACHED"}, theta_react_hold_free_end_deg={"eps_half": 0.5, "eps": 0.5, "eps_double": 0.5})
    fake_p301["S3A1_C36_MU50_W3e4_SC05"] = dict(fake["S3A1_C36_MU50_W3e4_SC05"], separation={"outcome_category": "SEPARATED"}, theta_react_hold_free_end_deg={"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0})
    ev_p301 = s3a.evaluate_stage3a1_suite(fake_p301)
    print(f"P3_01_CAT_FLIP_MONO: verdict={ev_p301['verdict']} G1-MONO={ev_p301['gates']['G1-MONO']}")

    # CLI --evaluate-stage3a1 empty dir
    with tempfile.TemporaryDirectory() as td:
        p_ev = subprocess.run(
            [sys.executable, str(SCRIPTS / "coating_mpm_stage3a.py"), "--evaluate-stage3a1", "--out", td],
            cwd=str(REPO), env=env, capture_output=True, text=True,
        )
        d_ev = json.loads(p_ev.stdout)
        print(f"CLI_EVALUATE_STAGE3A1_EMPTY: rc={p_ev.returncode} verdict={d_ev['verdict']} missing={len(d_ev['missing_arms'])}")

    # P3-03 check on Stage 3A-0 A_C36_MU50_DT36 baseline
    p36 = REPO / "docs/data/coating_stage3a0_20261207/A_C36_MU50_DT36/arm_receipt.json"
    if p36.is_file():
        d36 = json.loads(p36.read_text(encoding="utf-8"))
        ke36 = float(d36["ke_release_start"])
        et36 = float(d36["e_tot_release_start"])
        el36 = et36 - ke36
        lc36 = float(d36["L_c_jn"])
        print(
            f"P3_03_3A0_36C_BASE: ke/etot={ke36 / et36:.6e} "
            f"Lam_jn_per_Wstar_etot={(s3a.SIGMA_Y * s3a.D_SE * lc36) / et36:.4f} "
            f"Lam_jn_per_Wstar_el={(s3a.SIGMA_Y * s3a.D_SE * lc36) / el36:.4f}"
        )

    print("\n=== SECTION 5: R5 INPUT GUARDS & BIT-EXACT W_ad=0 NON-REGRESSION ===")
    arr = np.array([1e-4], dtype=float)
    ap = np.array([1e-3], dtype=float)
    ct = np.array([True], dtype=bool)
    zr = np.array([0.0], dtype=float)
    for gname, fn_name, kw in (
        ("step_wad_neg", "step", {"w_ad": -1e-4, "sigma_c": 0.02}),
        ("step_sc_zero", "step", {"w_ad": 1e-4, "sigma_c": 0.0}),
        ("step_sc_neg", "step", {"w_ad": 1e-4, "sigma_c": -0.02}),
        ("trac_wad_neg", "trac", {"w_ad": -1e-4, "sigma_c": 0.02}),
        ("trac_sc_zero", "trac", {"w_ad": 1e-4, "sigma_c": 0.0}),
        ("step_wad_nan", "step", {"w_ad": float("nan"), "sigma_c": 0.02}),
        ("step_sc_nan", "step", {"w_ad": 1e-4, "sigma_c": float("nan")}),
    ):
        try:
            if fn_name == "step":
                out = s3a.eval_bilinear_cohesive_step(arr, ap, ct, zr, zr, **kw)
                print(f"GUARD {gname:14s}: NO_ERROR t_n={out[0][0]} e_coh={out[1]} d_coh={out[2]}")
            else:
                out = s3a._bilinear_traction_only(arr, ct, zr, **kw)
                print(f"GUARD {gname:14s}: NO_ERROR t_n={out[0]}")
        except Exception as exc:
            print(f"GUARD {gname:14s}: raised {type(exc).__name__}")

    r_nr = s3a.run_single_disk_steps(
        eng, arm_kind="A", cells=12, dt_nominal=dt12, mu=0.5, w_ad=0.0,
        n_steps_override=600, contact_mode="legacy_node",
    )
    want_hash = "d786174641f064e41834d12bc2b2d3920d3fd570bc2404d079bc38b7bc716f57"
    print(
        f"NONREG_12C_600: sha256={r_nr['final_state_sha256']} "
        f"match_afd05b631={r_nr['final_state_sha256'] == want_hash} "
        f"I_pinch={r_nr['I_pinch']:.16f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
