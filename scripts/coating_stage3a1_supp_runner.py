#!/usr/bin/env python3
"""Standalone runner & evaluator for Stage 3A-1 36c 3-arm supplement (COAT3A1-RES-P2-01 + W* bracket).

Strictly imports the locked Stage 3A-1 solver (`scripts/coating_mpm_stage3a.py`,
sha256 4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2) without
modifying a single byte of it.

3 Supplement Arms (all 36c, MU50, legacy_node, sigma_c = 0.5*sigma_y, dt_eff <= T_coh/20):
  1. S3A1_C36_MU50_W5e4_SC05     (W* = 5e-4, dt_CFL(36), n_sub = 2, T_coh/dt_eff = 39.51)
  2. S3A1_C36_MU50_W7e4_SC05     (W* = 7e-4, dt_CFL(36), n_sub = 1, T_coh/dt_eff = 23.37)
  3. S3A1_C36_MU50_W3e3_SC05_DT2 (W* = 3e-3, dt_CFL(36)/2, n_sub = 1, T_coh/dt_eff = 96.77)

Scope: DEVELOPMENT_DATA_ONLY (physics_result=False, stage3_go=False, three_dimensional_go=False).
"""
from __future__ import annotations

import os

for _thr_var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_thr_var] = "1"

import argparse
import concurrent.futures
import hashlib
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import coating_mpm_stage3a as cm  # noqa: E402

LABEL = "DEVELOPMENT_DATA_ONLY"
SUPP_REGISTRATION = "coating_stage3a1_supp_3arms_36c_20261210"
SUPP_STUDY_SCOPE = "STAGE3A1_36C_BRACKET_AND_DT2_SUPPLEMENT"
LOCKED_STAGE3A_SHA = "4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2"
DEFAULT_BASE_DIR = REPO / "docs/data/coating_stage3a1_20261210"


def build_stage3a1_supp_specs(limit_s: float = cm.DEFAULT_ARM_LIMIT_S) -> list[dict[str, Any]]:
    """Build the 3 preregistered Stage 3A-1 36c supplement specs."""
    dt36 = cm.dt_cfl(36)
    specs: list[dict[str, Any]] = []

    def _add(arm_id: str, group: str, dt_base: float, w_star: float) -> None:
        w_ad = float(w_star) * cm.SIGMA_Y * cm.D_SE
        sigma_c = 0.5 * cm.SIGMA_Y
        ts = cm.compute_cohesive_timestep(36, w_ad=w_ad, sigma_c=sigma_c, dt_base=dt_base)
        specs.append({
            "arm_id": arm_id,
            "group": group,
            "arm_kind": "A",
            "contact_mode": "legacy_node",
            "registration": SUPP_REGISTRATION,
            "study_scope": SUPP_STUDY_SCOPE,
            "cells": 36,
            "dt_nominal": float(dt_base),
            "dt_eff": float(ts["dt_eff"]),
            "n_sub": int(ts["n_sub"]),
            "T_coh_over_dt_eff": float(ts["T_coh_over_dt_eff"]),
            "mu": 0.5,
            "w_star": float(w_star),
            "w_ad": w_ad,
            "sigma_c_over_sigma_y": 0.5,
            "sigma_c": sigma_c,
            "limit_s": float(limit_s),
        })

    _add("S3A1_C36_MU50_W5e4_SC05", "BRACKET_36C", dt36, 5e-4)
    _add("S3A1_C36_MU50_W7e4_SC05", "BRACKET_36C", dt36, 7e-4)
    _add("S3A1_C36_MU50_W3e3_SC05_DT2", "DT2_36C_CHECK", 0.5 * dt36, 3e-3)
    assert len(specs) == 3
    return specs


def _safe_finite_float(val: Any) -> float | None:
    try:
        fv = float(val)
    except (TypeError, ValueError):
        return None
    return fv if math.isfinite(fv) else None


def _lambda_entry(r: dict[str, Any]) -> dict[str, Any]:
    w_ad_a = float(r.get("w_ad", 0.0))
    u_el = float(r.get("e_tot_release_start", 0.0))
    lc_jn = float(r.get("L_c_jn", 0.0))
    lc_th = float(r.get("L_c_theta", 0.0))
    return {
        "outcome_category": r.get("separation", {}).get("outcome_category"),
        "Lambda_jn": (w_ad_a * lc_jn / u_el) if u_el > 0.0 else None,
        "Lambda_theta": (w_ad_a * lc_th / u_el) if u_el > 0.0 else None,
        "L_c_theta_over_L_c_jn": (lc_th / lc_jn) if lc_jn > 0.0 else None,
        "theta_react_hold_free_end_deg": r.get("theta_react_hold_free_end_deg"),
        "theta_react_hold_free_end_comp_only_deg": r.get("theta_react_hold_free_end_comp_only_deg"),
        "theta_gap_hold_free_end_deg": r.get("theta_gap_hold_free_end_deg"),
    }


def evaluate_stage3a1_supp(
    supp_receipts: dict[str, dict[str, Any]],
    base_receipts: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Fail-closed evaluation of Stage 3A-1 3-arm 36c supplement against sealed 11-arm baseline."""
    specs = build_stage3a1_supp_specs()
    spec_by_id = {sp["arm_id"]: sp for sp in specs}
    req_supp = [sp["arm_id"] for sp in specs]
    req_base = [
        "S3A1_C36_MU50_W0_SC05",
        "S3A1_C36_MU50_W1e4_SC05",
        "S3A1_C36_MU50_W3e4_SC05",
        "S3A1_C36_MU50_W1e3_SC05",
        "S3A1_C36_MU50_W3e3_SC05",
        "S3A1_C36_MU50_W1e2_SC05",
    ]
    missing_supp = [aid for aid in req_supp if aid not in supp_receipts]
    missing_base = [aid for aid in req_base if aid not in base_receipts]
    if missing_supp or missing_base:
        return {
            "registration": SUPP_REGISTRATION,
            "label": LABEL,
            "study_scope": SUPP_STUDY_SCOPE,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "verdict": "3A1_SUPP_HOLD",
            "reason": "MISSING_ARMS",
            "missing_supp_arms": missing_supp,
            "missing_base_arms": missing_base,
            "gates": {"G1-SUPP-LEDGER": False, "G1-DT36": False, "G1-BRACKET": False},
        }

    valid_statuses = {
        "COMPLETE",
        "DOMAIN_EXIT_PINCH",
        "DOMAIN_EXIT_DWELL",
        "DOMAIN_EXIT_RELEASE",
        "DOMAIN_EXIT_HOLD_FREE",
    }
    bad_status = [aid for aid in req_supp if supp_receipts[aid].get("status") not in valid_statuses]

    # 1) G1-SUPP-LEDGER: spec match + extended G-L + min_j_bn >= 0 on all 3 arms
    bad_spec_arms: dict[str, list[str]] = {}
    gl_per_arm: dict[str, Any] = {}
    g1_supp_ledger_ok = not bad_status
    for aid in req_supp:
        r = supp_receipts[aid]
        sp = spec_by_id[aid]
        errs: list[str] = []
        if r.get("cells") is None or int(r["cells"]) != int(sp["cells"]):
            errs.append(f"cells:{r.get('cells')}!={sp['cells']}")
        if r.get("mu") is None or abs(float(r["mu"]) - float(sp["mu"])) > 1e-12:
            errs.append(f"mu:{r.get('mu')}!={sp['mu']}")
        if r.get("w_ad") is None or abs(float(r["w_ad"]) - float(sp["w_ad"])) > 1e-15 * max(1.0, abs(float(sp["w_ad"]))):
            errs.append(f"w_ad:{r.get('w_ad')}!={sp['w_ad']}")
        if r.get("sigma_c") is None or abs(float(r["sigma_c"]) - float(sp["sigma_c"])) > 1e-15 * max(1.0, abs(float(sp["sigma_c"]))):
            errs.append(f"sigma_c:{r.get('sigma_c')}!={sp['sigma_c']}")
        if str(r.get("contact_mode")) != str(sp["contact_mode"]):
            errs.append(f"contact_mode:{r.get('contact_mode')}!={sp['contact_mode']}")
        adh = r.get("adhesion") if isinstance(r.get("adhesion"), dict) else {}
        if adh.get("n_sub") is None or int(adh["n_sub"]) != int(sp["n_sub"]):
            errs.append(f"n_sub:{adh.get('n_sub')}!={sp['n_sub']}")
        if r.get("dt_eff") is None or abs(float(r["dt_eff"]) - float(sp["dt_eff"])) > 1e-15 * max(1.0, abs(float(sp["dt_eff"]))):
            errs.append(f"dt_eff:{r.get('dt_eff')}!={sp['dt_eff']}")
        if errs:
            bad_spec_arms[aid] = errs
        ls = r.get("ledger_summary")
        gl = cm.evaluate_gate_gl(ls, is_arm_b=False) if isinstance(ls, dict) else {"pass": False, "reason": "MISSING_LEDGER"}
        jbn_ok = float(r.get("min_j_bn", -1.0)) >= 0.0
        arm_ok = bool((not errs) and gl.get("pass") and jbn_ok and (aid not in bad_status))
        gl_per_arm[aid] = {"pass": arm_ok, "gate_GL": gl, "min_j_bn_ok": jbn_ok, "spec_ok": not errs}
        g1_supp_ledger_ok = g1_supp_ledger_ok and arm_ok

    # 2) G1-DT36 (COAT3A1-RES-P2-01): 36c W3e3 base vs 36c W3e3 DT2
    r_b = base_receipts["S3A1_C36_MU50_W3e3_SC05"]
    r_d = supp_receipts["S3A1_C36_MU50_W3e3_SC05_DT2"]
    cat_b = r_b.get("separation", {}).get("outcome_category")
    cat_d = r_d.get("separation", {}).get("outcome_category")
    th_b = _safe_finite_float(r_b.get("theta_react_hold_free_end_deg", {}).get("eps"))
    th_d = _safe_finite_float(r_d.get("theta_react_hold_free_end_deg", {}).get("eps"))
    gap_b = _safe_finite_float(r_b.get("theta_gap_hold_free_end_deg", {}).get("eps"))
    gap_d = _safe_finite_float(r_d.get("theta_gap_hold_free_end_deg", {}).get("eps"))
    comp_b = _safe_finite_float(r_b.get("theta_react_hold_free_end_comp_only_deg", {}).get("eps"))
    comp_d = _safe_finite_float(r_d.get("theta_react_hold_free_end_comp_only_deg", {}).get("eps"))
    dcoh_b = _safe_finite_float(r_b.get("adhesion", {}).get("cum_D_coh"))
    dcoh_d = _safe_finite_float(r_d.get("adhesion", {}).get("cum_D_coh"))
    dth_eps = abs(th_d - th_b) if (th_b is not None and th_d is not None) else None
    dgap_eps = abs(gap_d - gap_b) if (gap_b is not None and gap_d is not None) else None
    g1_dt36_ok = bool((cat_b == cat_d) and (dth_eps is not None) and (dth_eps <= 3.0))

    # 3) G1-BRACKET: 8-point ascending W* sweep (base 6 + W5e4 + W7e4)
    ext_order = [
        ("S3A1_C36_MU50_W0_SC05", 0.0, base_receipts["S3A1_C36_MU50_W0_SC05"]),
        ("S3A1_C36_MU50_W1e4_SC05", 1e-4, base_receipts["S3A1_C36_MU50_W1e4_SC05"]),
        ("S3A1_C36_MU50_W3e4_SC05", 3e-4, base_receipts["S3A1_C36_MU50_W3e4_SC05"]),
        ("S3A1_C36_MU50_W5e4_SC05", 5e-4, supp_receipts["S3A1_C36_MU50_W5e4_SC05"]),
        ("S3A1_C36_MU50_W7e4_SC05", 7e-4, supp_receipts["S3A1_C36_MU50_W7e4_SC05"]),
        ("S3A1_C36_MU50_W1e3_SC05", 1e-3, base_receipts["S3A1_C36_MU50_W1e3_SC05"]),
        ("S3A1_C36_MU50_W3e3_SC05", 3e-3, base_receipts["S3A1_C36_MU50_W3e3_SC05"]),
        ("S3A1_C36_MU50_W1e2_SC05", 1e-2, base_receipts["S3A1_C36_MU50_W1e2_SC05"]),
    ]
    mono_widths: dict[str, bool] = {}
    for wk in ("eps_half", "eps", "eps_double"):
        vals = [_safe_finite_float(rec.get("theta_react_hold_free_end_deg", {}).get(wk)) for _, _, rec in ext_order]
        if any(v is None for v in vals):
            mono_widths[wk] = False
        else:
            fvals = [float(v) for v in vals if v is not None]
            mono_widths[wk] = all(fvals[i + 1] >= fvals[i] - 1.0 for i in range(len(fvals) - 1))

    cats = [rec.get("separation", {}).get("outcome_category") for _, _, rec in ext_order]
    seen_att = False
    cat_mono = True
    for c_cat in cats:
        if c_cat == "ATTACHED":
            seen_att = True
        elif seen_att:
            cat_mono = False
            break
    transition_obs = (cats[0] in ("SEPARATED", "DOMAIN_EXIT")) and any(c == "ATTACHED" for c in cats[1:])
    g1_bracket_ok = bool(all(mono_widths.values()) and cat_mono and transition_obs)

    # Identify tightened critical transition bracket
    crit_w: list[float] | None = None
    crit_lam_jn: list[float | None] | None = None
    crit_lam_th: list[float | None] | None = None
    if cat_mono and transition_obs:
        first_att = next(i for i, c in enumerate(cats) if c == "ATTACHED")
        if first_att >= 1:
            _, w_lo, r_lo = ext_order[first_att - 1]
            _, w_hi, r_hi = ext_order[first_att]
            l_lo, l_hi = _lambda_entry(r_lo), _lambda_entry(r_hi)
            crit_w = [w_lo, w_hi]
            crit_lam_jn = [l_lo["Lambda_jn"], l_hi["Lambda_jn"]]
            crit_lam_th = [l_lo["Lambda_theta"], l_hi["Lambda_theta"]]

    gates = {
        "G1-SUPP-LEDGER": g1_supp_ledger_ok,
        "G1-DT36": g1_dt36_ok,
        "G1-BRACKET": g1_bracket_ok,
    }
    verdict = "3A1_SUPP_PASS" if all(gates.values()) else "3A1_SUPP_HOLD"

    return {
        "registration": SUPP_REGISTRATION,
        "label": LABEL,
        "study_scope": SUPP_STUDY_SCOPE,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "verdict": verdict,
        "bad_status_arms": bad_status,
        "bad_spec_arms": bad_spec_arms,
        "gates": gates,
        "details": {
            "G1-SUPP-LEDGER": gl_per_arm,
            "G1-DT36": {
                "cat_base": cat_b,
                "cat_dt2": cat_d,
                "theta_react_base_eps_deg": th_b,
                "theta_react_dt2_eps_deg": th_d,
                "delta_theta_react_eps_deg": dth_eps,
                "theta_gap_base_eps_deg": gap_b,
                "theta_gap_dt2_eps_deg": gap_d,
                "delta_theta_gap_eps_deg": dgap_eps,
                "comp_only_base_deg": comp_b,
                "comp_only_dt2_deg": comp_d,
                "cum_D_coh_base": dcoh_b,
                "cum_D_coh_dt2": dcoh_d,
            },
            "G1-BRACKET": {
                "monotonic_by_width": mono_widths,
                "category_monotonic": cat_mono,
                "transition_observed": transition_obs,
                "extended_categories": {aid: rec.get("separation", {}).get("outcome_category") for aid, _, rec in ext_order},
                "critical_w_star_bracket": crit_w,
                "critical_Lambda_jn_bracket": crit_lam_jn,
                "critical_Lambda_theta_bracket": crit_lam_th,
            },
            "lambda_dual": {aid: _lambda_entry(supp_receipts[aid]) for aid in req_supp},
        },
    }


def _load_dir_receipts(root: Path) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    if not root.is_dir():
        return out
    for p in sorted(root.glob("S3A1_*/arm_receipt.json")):
        out[p.parent.name] = json.loads(p.read_text(encoding="utf-8"))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Stage 3A-1 36c 3-arm supplement runner & evaluator")
    ap.add_argument("--out", type=Path, default=None, help="Output directory for 3 supplement arms")
    ap.add_argument("--base-dir", type=Path, default=DEFAULT_BASE_DIR, help="Sealed 11-arm Stage 3A-1 baseline dir")
    ap.add_argument("--workers", type=int, default=3, help="Parallel worker count (default 3)")
    ap.add_argument("--limit-s", type=float, default=cm.DEFAULT_ARM_LIMIT_S, help="Per-arm wall timeout (s)")
    ap.add_argument("--allow-no-git", action="store_true", help="Allow running from unpacked code tarball without .git")
    ap.add_argument("--evaluate-only", action="store_true", help="Evaluate existing receipts without running MPM")
    ap.add_argument("--check-supp", action="store_true", help="Dry spec/pin contract check without running MPM")
    args = ap.parse_args()

    # Fail-closed check: locked Stage 3A solver sha256 must match exactly
    got_sha = hashlib.sha256((REPO / "scripts/coating_mpm_stage3a.py").read_bytes()).hexdigest()
    if got_sha != LOCKED_STAGE3A_SHA:
        raise RuntimeError(f"Locked coating_mpm_stage3a.py sha256 mismatch: {got_sha} != {LOCKED_STAGE3A_SHA}")

    specs = build_stage3a1_supp_specs(limit_s=args.limit_s)
    if args.check_supp:
        chk = {
            "status": "CHECK_SUPP_OK",
            "registration": SUPP_REGISTRATION,
            "n_arms": len(specs),
            "arm_ids": [sp["arm_id"] for sp in specs],
            "contact_mode": "legacy_node",
            "min_T_coh_over_dt_eff": min(sp["T_coh_over_dt_eff"] for sp in specs),
            "locked_solver_sha256_ok": True,
        }
        print(json.dumps(chk, indent=2))
        return 0

    if args.out is None:
        raise SystemExit("ERROR: --out is required unless --check-supp is set")

    args.out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    if args.evaluate_only:
        supp_receipts = _load_dir_receipts(args.out)
    else:
        tasks = [(sp, str(args.out)) for sp in specs]
        supp_receipts: dict[str, dict[str, Any]] = {}
        w = max(1, min(int(args.workers), len(tasks)))
        if w == 1:
            for t in tasks:
                aid, rec = cm._run_one_worker(t)
                supp_receipts[aid] = rec
        else:
            with concurrent.futures.ProcessPoolExecutor(max_workers=w) as ex:
                for aid, rec in ex.map(cm._run_one_worker, tasks):
                    supp_receipts[aid] = rec

    base_receipts = _load_dir_receipts(args.base_dir)
    if base_receipts:
        summary = evaluate_stage3a1_supp(supp_receipts, base_receipts)
    else:
        # Standalone execution on hit2 without sealed base dir: record 3-arm ledger/spec + deferred base comparison
        summary = {
            "registration": SUPP_REGISTRATION,
            "label": LABEL,
            "study_scope": SUPP_STUDY_SCOPE,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "verdict": "PENDING_BASE_EVAL",
            "note": "base_dir not bundled on hit2; run --evaluate-only locally against sealed docs/data/coating_stage3a1_20261210/",
            "lambda_dual": {aid: _lambda_entry(supp_receipts[aid]) for aid in sorted(supp_receipts)},
        }

    summary["wall_s"] = round(time.perf_counter() - t0, 2)
    summary["provenance"] = cm.collect_provenance(REPO, allow_no_git=args.allow_no_git)
    summary["provenance"]["supp_runner_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    summary["arm_statuses"] = {aid: supp_receipts[aid].get("status") for aid in sorted(supp_receipts)}

    out_s = args.out / "stage3a1_supp_summary.json"
    tmp_s = args.out / f".stage3a1_supp_summary.{os.getpid()}.tmp"
    tmp_s.write_text(json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    tmp_s.replace(out_s)
    print(f"STAGE3A1_SUPP_DONE verdict={summary['verdict']} wall_s={summary['wall_s']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
