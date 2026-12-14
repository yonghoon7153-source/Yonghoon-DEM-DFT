#!/usr/bin/env python3
"""Independent read-only audit & recomputation for COAT3B0R2-HOLD-1214.

No new MPM simulations, no threshold/definition/frozen-asset changes.
Performs:
  [S1] SHA-256 verification of return_406840/SHA256SUMS.txt (9/9) and 21 pinned sources in s3b0_r2_run.sh
  [S2] Pinned evaluator recomputation vs recheck_20261214.json & stage3b0_r2_summary.json + summary_consistency
  [S3] Completely independent pure-Python recomputation of all G3B0-R2-L, G3B0-R2-NEG, G3B0-R2-C metrics
  [S4] Subprojection breakdown (100% sum_pos_blade), ULP(k_ga) vs ULP(max_w_b) analysis, and locked-kernel
       single-step floating-point rounding counterexample (exact w_blade < 0, IEEE-754 w_blade > 0)
  [S5] Stage 3A tol_proj vs Stage 3B strict == 0.0 & sealed 3A-1 / 3B-0 v2.3 historical sum_pos_subproj check
  [S6] G3B0-R2-C deep diagnostics: GC-1 breakdown, 36c seed scatter, pinched_disk_ids switching, DT36 vs DT36H
  [S7] Operational & hygiene audit: s3b0_r2_run.sh RUN_DIR inheritance, return_406840/ & target doc hygiene/labels
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np


REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_impact_pilot as pilot  # noqa: E402
import coating_mpm_stage3a as cm  # noqa: E402
import coating_mpm_stage3b as s3b  # noqa: E402
import coating_mpm_stage3b_r2 as r2  # noqa: E402


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def indep_gc1(x1: float, x2: float, x3: float, sat: float = 0.02, r_min: float = 0.843) -> dict[str, Any]:
    d1 = x2 - x1
    d2 = x3 - x2
    ax3 = abs(x3)
    d1_rel = abs(d1) / ax3
    d2_rel = abs(d2) / ax3
    ga_ok = abs(d2) <= 0.05 * ax3
    sat_ok = (abs(d1) <= sat * ax3) and (abs(d2) <= sat * ax3)
    r_val = abs(d1) / abs(d2) if abs(d2) > 1e-30 else math.inf
    ord_ok = (d1 * d2 > 0.0) and (r_val >= r_min) and (d1_rel <= 0.15)
    passed = bool(ga_ok and (sat_ok or ord_ok))
    return {
        "d1": d1, "d2": d2, "d1_rel": d1_rel, "d2_rel": d2_rel,
        "R": r_val, "ga_ok": ga_ok, "sat_ok": sat_ok, "ord_ok": ord_ok, "pass": passed,
    }


def main() -> int:
    out: list[str] = []
    emit = out.append

    data_dir = REPO / "docs/data/coating_stage3b0_r2_20261214"
    ret_dir = data_dir / "return_406840"
    run_sh = REPO / "docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh"
    prereg_p = REPO / "docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md"
    req_p = REPO / "docs/reviews/rebuttal_coating3b0r2_hold_request_20261214.md"

    emit("COAT3B0R2-HOLD-1214 INDEPENDENT RECOMPUTATION & AUDIT (NO NEW RUNS · NO THRESHOLD CHANGES)")
    emit("")

    # ------------------------------------------------------------------
    # [S1] SHA-256 pins & return_406840/SHA256SUMS.txt
    # ------------------------------------------------------------------
    emit("[S1] CHECKSUMS & 21-FILE CODE PINS")
    for rel in (
        "docs/reviews/rebuttal_coating3b0r2_hold_request_20261214.md",
        "docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md",
        "docs/data/coating_stage3b0_r2_20261214/README.md",
        "docs/data/coating_stage3b0_r2_20261214/recheck_20261214.json",
        "docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh",
    ):
        p = REPO / rel
        raw = p.read_bytes()
        emit(f"  {rel}: bytes={len(raw)} sha256={hashlib.sha256(raw).hexdigest()}")

    sums_lines = [ln.strip() for ln in (ret_dir / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines() if ln.strip()]
    bad_sums: list[str] = []
    for ln in sums_lines:
        h, rel = ln.split("  ", 1)
        got = sha256_file(ret_dir / rel)
        if got != h:
            bad_sums.append(rel)
    emit(f"  return_406840/SHA256SUMS.txt: verified={len(sums_lines) - len(bad_sums)}/{len(sums_lines)} bad={bad_sums}")

    sh_txt = run_sh.read_text(encoding="utf-8")
    pin_blk = sh_txt.split('PINNED_SHA256="', 1)[1].split('"', 1)[0]
    pin_pairs = [ln.split() for ln in pin_blk.splitlines() if ln.strip()]
    bad_pins: list[str] = []
    for want_h, rel in pin_pairs:
        if sha256_file(REPO / rel) != want_h:
            bad_pins.append(rel)
    emit(f"  s3b0_r2_run.sh 21-file pins vs repo: matched={len(pin_pairs) - len(bad_pins)}/{len(pin_pairs)} bad={bad_pins}")

    # Also verify provenance hashes inside stage3b0_r2_summary.json match repo
    summ = r2._load_json_strict(ret_dir / "stage3b0_r2_summary.json")
    prov_bad: list[str] = []
    prov_total = 0
    for grp in ("pinned_7_sources", "code_hashes", "stage3b_r2_code_hashes"):
        for rel, want_h in summ["provenance"][grp].items():
            prov_total += 1
            if sha256_file(REPO / rel) != want_h:
                prov_bad.append(f"{grp}:{rel}")
    emit(f"  summary provenance hashes vs repo: matched={prov_total - len(prov_bad)}/{prov_total} bad={prov_bad}")

    # ------------------------------------------------------------------
    # [S2] Pinned evaluator recomputation vs recheck & summary
    # ------------------------------------------------------------------
    emit("")
    emit("[S2] PINNED EVALUATOR RECOMPUTATION VS RECHECK & SUMMARY")
    recs = r2._load_arm_receipts_r2(ret_dir, "S3B0R2_")
    ev = r2.evaluate_stage3b0_r2_suite(recs)
    recheck = r2._load_json_strict(data_dir / "recheck_20261214.json")
    chk = r2.verify_stage3b0_r2_summary_consistency(summ, ev)
    eval_sha = sha256_file(REPO / "scripts/coating_mpm_stage3b_r2.py")

    emit(f"  evaluator_sha256_matches_recheck = {eval_sha == recheck['evaluator_sha256']} ({eval_sha})")
    emit(f"  verdict: ev={ev['verdict']} recheck={recheck['verdict_recomputed']} summ={summ['verdict']}")
    emit(f"  gates:   ev={ev['gates']} recheck={recheck['gates']} summ={summ['gates']}")
    emit(f"  arm_statuses_exact_match = {ev['arm_statuses'] == recheck['arm_statuses'] == summ['arm_statuses']}")
    emit(f"  details_ev_eq_recheck    = {ev['details'] == recheck['details']}")
    emit(f"  details_ev_eq_summary    = {ev['details'] == summ['details']}")
    emit(f"  summary_consistency      = {chk}")
    # Verify summary_consistency matches recheck_20261214.json exactly
    emit(f"  summary_consistency_matches_recheck = {(chk['pass'] == recheck['summary_consistency']['pass']) and (chk['errors'] == recheck['summary_consistency']['errors'])}")
    # Verify 3B-1 r2 prerequisite auto-block
    ev_3b1 = r2.evaluate_stage3b1_r2_suite({}, recs)
    emit(f"  3B-1_r2_prereq_auto_block: verdict={ev_3b1['verdict']} G3B0-R2-PREREQ={ev_3b1['gates']['G3B0-R2-PREREQ']}")

    # ------------------------------------------------------------------
    # [S3] Independent pure-Python arithmetic recomputation from raw arm_receipt.json
    # ------------------------------------------------------------------
    emit("")
    emit("[S3] INDEPENDENT PURE-PYTHON RECOMPUTATION FROM RAW ARM RECEIPTS")
    raw_arms: dict[str, dict[str, Any]] = {}
    for arm_dir in sorted(ret_dir.glob("S3B0R2_*")):
        d = json.loads((arm_dir / "arm_receipt.json").read_text(encoding="utf-8"))
        raw_arms[d["arm_id"]] = d

    # G3B0-R2-L independent check
    l_fail_arms = []
    max_res_fail_arms = 0.0
    max_res_all_arms = 0.0
    for aid in sorted(raw_arms):
        d = raw_arms[aid]
        ls = d["ledger_summary"]
        sps = float(ls["sum_pos_subproj"])
        sp_parts = (
            float(ls["sum_pos_se_se"]),
            float(ls["sum_pos_st1"]),
            float(ls["sum_pos_blade"]),
            float(ls["sum_pos_st2"]),
        )
        assert abs(sum(sp_parts) - sps) == 0.0
        reg_res = float(ls["max_registered_identity_rel_residual"])
        max_res_all_arms = max(max_res_all_arms, reg_res)
        ok_res = (
            0.0 <= float(ls["max_identity_rel_residual"]) <= 1e-12
            and 0.0 <= float(ls["max_registered_step_identity_rel_residual"]) <= 1e-12
            and 0.0 <= float(ls["max_registered_cum_identity_rel_residual"]) <= 1e-12
            and 0.0 <= reg_res <= 1e-12
        )
        ok_pi = float(ls["max_Pi"]) <= 0.01 * float(ls["max_w_b"])
        ok_sp = (sps == 0.0)
        if not ok_sp:
            l_fail_arms.append(aid)
            max_res_fail_arms = max(max_res_fail_arms, reg_res)
        emit(
            f"  L[{aid}]: sp={sps:.6e} (se={sp_parts[0]:.1e}, st1={sp_parts[1]:.1e}, blade={sp_parts[2]:.6e}, st2={sp_parts[3]:.1e}) "
            f"reg_res={reg_res:.3e} step_res={ls['max_registered_step_identity_rel_residual']:.3e} "
            f"max_Pi={ls['max_Pi']:.1e} cum_E_exit={ls['cum_E_exit']:.1e} ok_res={ok_res} ok_pi={ok_pi} ok_sp={ok_sp}"
        )
    emit(f"  indep_L_fail_arms ({len(l_fail_arms)}) = {l_fail_arms}")
    emit(f"  max_reg_res_among_3_fail_arms = {max_res_fail_arms:.6e}; max_reg_res_all_7_arms = {max_res_all_arms:.6e}")

    # G3B0-R2-NEG independent check
    for aid in ("S3B0R2_C36_MU50_DT36_S202", "S3B0R2_C36_MU50_DT36_S101"):
        d = raw_arms[aid]
        neg_ok = (
            d["n_attached"] == 0
            and d["n_separated"] + d["n_domain_exit"] == 7
            and d["bar_theta_react_total_deg"]["eps"] == 0.0
            and all(v == 0.0 for v in d["per_disk_tail_am_jn_max"])
        )
        emit(
            f"  NEG[{aid}]: pass={neg_ok} att={d['n_attached']} sep={d['n_separated']} ex={d['n_domain_exit']} "
            f"bar_th={d['bar_theta_react_total_deg']['eps']:.1f} hold_free_jbn={d['blade_projection_diag']['n_hold_free_jbn_pos']}"
        )

    # G3B0-R2-C independent check vs recheck
    def rel_diff(base_id: str, fine_id: str, key: str) -> tuple[float, float, float, bool]:
        b = float(raw_arms[base_id][key])
        f = float(raw_arms[fine_id][key])
        rd = abs(f - b) / abs(f)
        return b, f, rd, bool(rd <= 0.05 + 1e-12)

    pairs_to_check = [
        ("dt36_pair", "S3B0R2_C36_MU50_DT36_S202", "S3B0R2_C36_MU50_DT36H_S202", "P_bar_W"),
        ("dt36_pair", "S3B0R2_C36_MU50_DT36_S202", "S3B0R2_C36_MU50_DT36H_S202", "P_dwell"),
        ("dt24_pair", "S3B0R2_C24_MU50_DT24_S202", "S3B0R2_C24_MU50_DT24H_S202", "P_bar_W"),
        ("dt24_pair", "S3B0R2_C24_MU50_DT24_S202", "S3B0R2_C24_MU50_DT24H_S202", "P_dwell"),
    ]
    for pname, bid, fid, key in pairs_to_check:
        b, f, rd, ok = rel_diff(bid, fid, key)
        rc_rd = recheck["details"]["G3B0-R2-C"][pname][key]["rel_diff"]
        emit(f"  C[{pname}.{key}]: base={b:.12f} fine={f:.12f} rel={rd*100:.6f}% pass={ok} diff_vs_recheck={abs(rd-rc_rd):.3e}")

    for key in ("P_bar_W", "P_dwell", "I_pinch"):
        x1 = float(raw_arms["S3B0R2_C18_MU50_DT36_S202"][key])
        x2 = float(raw_arms["S3B0R2_C24_MU50_DT36_S202"][key])
        x3 = float(raw_arms["S3B0R2_C36_MU50_DT36_S202"][key])
        g = indep_gc1(x1, x2, x3)
        rc_g = (
            recheck["details"]["G3B0-R2-C"]["grid_18_24_36"][key]
            if key != "I_pinch"
            else recheck["details"]["G3B0-R2-C"]["I_pinch_collapse_diag"]["grid_18_24_36"]
        )
        diff_r = abs(g["R"] - rc_g["R"])
        diff_d2 = abs(g["d2_rel"] - rc_g["d2_rel"])
        emit(
            f"  C[grid_18_24_36.{key}]: x=[{x1:.6f},{x2:.6f},{x3:.6f}] d1={g['d1']:+.6f} d2={g['d2']:+.6f} "
            f"d1_rel={g['d1_rel']*100:.4f}% d2_rel={g['d2_rel']*100:.4f}% R={g['R']:.6f} "
            f"ga={g['ga_ok']} sat={g['sat_ok']} ord={g['ord_ok']} pass={g['pass']} "
            f"diff_vs_recheck=(R:{diff_r:.2e},d2:{diff_d2:.2e})"
        )

    # ------------------------------------------------------------------
    # [S4] R2 deep analysis: ULP(k_ga) vs ULP(max_w_b) + locked-kernel counterexample + DWELL monotonicity
    # ------------------------------------------------------------------
    emit("")
    emit("[S4] R2 ANALYSIS: 100% sum_pos_blade, ULP(k_ga) VS ULP(max_w_b), LOCKED-KERNEL COUNTEREXAMPLE")
    for aid in l_fail_arms:
        d = raw_arms[aid]
        ls = d["ledger_summary"]
        spb = float(ls["sum_pos_blade"])
        mwb = float(ls["max_w_b"])
        ke_rel = float(d["ke_release_start_cluster"])
        u_mwb = math.ulp(mwb)
        u_ke = math.ulp(ke_rel)
        bd = d["blade_projection_diag"]
        n_mov_pos = int(bd["PINCH"]["n_jbn_positive"]) + int(bd["RELEASE"]["n_jbn_positive"])
        emit(
            f"  {aid}: sum_pos_blade={spb:.6e} | max_w_b={mwb:.4e} (ulp={u_mwb:.3e}, spb/ulp={spb/u_mwb:.4f}) "
            f"| ke_rel={ke_rel:.4e} (ulp={u_ke:.3e}, spb/ulp={spb/u_ke:.4f}) | moving_blade_pos_steps={n_mov_pos}"
        )

    # Exact locked-kernel single-step counterexample (PINCH vy_b < 0 and RELEASE vy_b > 0 vs DWELL vy_b == 0)
    grid = 400
    dt_24 = float(cm.dt_cfl(24))
    y_b = 0.4400
    n_bulk = 500
    mass = np.full(n_bulk + 1, 1.0e-5, dtype=float)
    xy = np.zeros((n_bulk + 1, 2), dtype=float)
    xy[:n_bulk, 1] = 0.30
    xy[n_bulk, 1] = y_b  # gap = 0 -> allow = 0
    gv_base = np.zeros((n_bulk + 1, 2), dtype=float)
    gv_base[:n_bulk, 0] = 0.045  # KE_bulk = 5.0625e-6 (matches 7-disk cluster scale)

    for phase_lbl, vy_b in (("PINCH", -float(cm.V_B)), ("RELEASE", +float(cm.V_B)), ("DWELL", 0.0)):
        pos_cases = []
        vcs = (1.0e-12, 1.5e-12, 2.3e-12, 3.7e-12, 5.1e-11, 1.7e-10, 5.1e-10, 1.3e-9, 4.7e-9, 9.1e-9)
        for vc in vcs:
            gv = gv_base.copy()
            gv[n_bulk, 1] = vy_b + vc
            k_ga = cm.grid_ke(mass, gv)
            j_bn, j_bt = pilot.project_top_blade_unilateral(xy, mass, gv, y_b, 0.0, vy_b, dt_24, grid, mu=0.5)
            k_gb = cm.grid_ke(mass, gv)
            w_b = cm.blade_work_step(j_bn, j_bt, 0.0, vy_b)
            w_blade = (k_gb - k_ga) - w_b
            exact_w = -0.5 * mass[n_bulk] * (vc ** 2)
            if w_blade > 0.0:
                pos_cases.append((vc, k_ga, math.ulp(k_ga), exact_w, w_blade))
        emit(f"  locked_kernel_counterexample[{phase_lbl}, vy_b={vy_b:+.6f}]: n_pos={len(pos_cases)}/{len(vcs)}")
        for vc, kga, ulp_k, exw, wb in pos_cases[:3]:
            emit(f"    vc={vc:.2e}: k_ga={kga:.6e} (1 ULP={ulp_k:.3e}), exact={exw:.3e} (<0), fl_w_blade={wb:+.6e} ({wb/ulp_k:.3f} ULP)")

    # ------------------------------------------------------------------
    # [S5] R3: Stage 3A tol_proj vs Stage 3B strict == 0.0 & sealed history
    # ------------------------------------------------------------------
    emit("")
    emit("[S5] R3: STAGE 3A tol_proj VS STAGE 3B STRICT == 0.0 & SEALED DATASETS")
    s3a_txt = (REPO / "scripts/coating_mpm_stage3a.py").read_text(encoding="utf-8").splitlines()
    s3b_txt = (REPO / "scripts/coating_mpm_stage3b.py").read_text(encoding="utf-8").splitlines()
    emit(f"  stage3a.py L1000: {s3a_txt[999].strip()}")
    emit(f"  stage3a.py L1002: {s3a_txt[1001].strip()}")
    emit(f"  stage3b.py L2229: {s3b_txt[2228].strip()}")
    emit(f"  stage3b.py L2230: {s3b_txt[2229].strip()}")
    for aid in l_fail_arms:
        ls = raw_arms[aid]["ledger_summary"]
        tol_3a = 1e-9 * float(ls["max_w_b"])
        spb = float(ls["sum_pos_subproj"])
        emit(f"  {aid}: sum_pos={spb:.3e} vs 3A tol_proj(1e-9*max_w_b)={tol_3a:.3e} (ratio={spb/tol_3a:.3e})")

    for sealed in ("coating_stage3a1_20261210", "coating_stage3b0_20261213"):
        dp = REPO / "docs/data" / sealed
        n_tot = n_zero = 0
        for jf in sorted(dp.rglob("arm_receipt.json")):
            obj = json.loads(jf.read_text(encoding="utf-8"))
            if "ledger_summary" in obj:
                n_tot += 1
                if float(obj["ledger_summary"].get("sum_pos_subproj", -1.0)) == 0.0:
                    n_zero += 1
        emit(f"  sealed {sealed}: sum_pos_subproj==0.0 in {n_zero}/{n_tot} arms")

    # ------------------------------------------------------------------
    # [S6] R4: Seed scatter, pinched_disk_ids switching, DT36 vs DT36H diagnostic
    # ------------------------------------------------------------------
    emit("")
    emit("[S6] R4 DIAGNOSTICS: 36c SEED SCATTER, PINCHED TOPOLOGY SWITCH, DT36 VS DT36H")
    s202 = raw_arms["S3B0R2_C36_MU50_DT36_S202"]
    s101 = raw_arms["S3B0R2_C36_MU50_DT36_S101"]
    for key in ("P_dwell", "P_bar_W", "I_pinch"):
        v2, v1 = float(s202[key]), float(s101[key])
        d_s202 = abs(v2 - v1) / abs(v2)
        d_mean = abs(v2 - v1) / (0.5 * (abs(v2) + abs(v1)))
        emit(f"  36c_seed_scatter[{key}]: s202={v2:.6f}, s101={v1:.6f} -> rel(s202)={d_s202*100:.2f}%, rel(mean)={d_mean*100:.2f}%")

    for aid in sorted(raw_arms):
        d = raw_arms[aid]
        emit(
            f"  arm[{aid}]: pinched={d['pinched_disk_ids_dwell_end']} (n={d['n_pinched_dwell_end']}) "
            f"P_bar_W={d['P_bar_W']:.6f} P_dwell={d['P_dwell']:.6f} I_pinch={d['I_pinch']:.6f} "
            f"KE_cluster={d['ke_over_e_tot_release_start']*100:.2f}% KE_pinched={d['ke_over_e_tot_pinched_release_start']*100:.4f}%"
        )

    # Diagnostic only (never alters registered GC-1): compare C36_DT36H vs C24_DT36 and C18_DT36
    p36_base = float(raw_arms["S3B0R2_C36_MU50_DT36_S202"]["P_dwell"])
    p36_fine = float(raw_arms["S3B0R2_C36_MU50_DT36H_S202"]["P_dwell"])
    p24_36 = float(raw_arms["S3B0R2_C24_MU50_DT36_S202"]["P_dwell"])
    p18_36 = float(raw_arms["S3B0R2_C18_MU50_DT36_S202"]["P_dwell"])
    dt36_shift = p36_fine - p36_base
    grid_d2 = p36_base - p24_36
    emit(
        f"  diag_temporal_vs_grid[P_dwell]: C18={p18_36:.6f}, C24={p24_36:.6f}, C36_DT36={p36_base:.6f}, C36_DT36H={p36_fine:.6f}; "
        f"|dt36_shift|={abs(dt36_shift):.6f} > |grid_d2|={abs(grid_d2):.6f} "
        f"(|C36_DT36H - C24|/C36_DT36H = {abs(p36_fine - p24_36)/p36_fine*100:.2f}%)"
    )

    # ------------------------------------------------------------------
    # [S7] R5 & R7: Runner RUN_DIR audit, mandatory labels, bundle hygiene
    # ------------------------------------------------------------------
    emit("")
    emit("[S7] R5 & R7 AUDIT: RUNNER RUN_DIR, MANDATORY LABELS, HYGIENE")
    sh_lines = sh_txt.splitlines()
    emit(f"  s3b0_r2_run.sh L17: {sh_lines[16].strip()}")
    emit(f"  s3b0_r2_run.sh L346: {sh_lines[345].strip()}")
    emit(f"  s3b0_r2_run.sh L350: {sh_lines[349].strip()}")
    emit(f"  s3b0_r2_run.sh L492: {sh_lines[491].strip()}")

    # Check mandatory labels in recheck, summary, all 7 arm receipts, README
    req_labels = {
        "label": "DEVELOPMENT_DATA_ONLY",
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "posthoc_amendment": True,
        "amendment_id": "G3B0-R2-C1",
    }
    label_bad: list[str] = []
    for name, obj in [("recheck", recheck), ("summary", summ)] + [(aid, raw_arms[aid]) for aid in sorted(raw_arms)]:
        for k, want in req_labels.items():
            if obj.get(k) != want:
                label_bad.append(f"{name}.{k}={obj.get(k)!r}")
    emit(f"  mandatory_scope_labels (9 JSONs x 6 keys = 54): bad={label_bad}")

    # Hygiene scan on all 12 files in docs/data/coating_stage3b0_r2_20261214/
    priv_pats = [
        r"[A-Za-z]:\\[Uu]sers\\",
        r"/mnt/[a-z]/",
        r"/home/[a-zA-Z0-9_]+/",
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        r"\b\d{1,3}(?:\.\d{1,3}){3}\b",
    ]
    hyg_cr = 0
    hyg_bom = 0
    hyg_priv: list[str] = []
    bt64_files: list[str] = []
    all_target_files = sorted(p for p in data_dir.rglob("*") if p.is_file())
    for p in all_target_files:
        raw = p.read_bytes()
        rel = p.relative_to(data_dir).as_posix()
        if raw.count(b"\r") > 0:
            hyg_cr += 1
        if raw.startswith(b"\xef\xbb\xbf"):
            hyg_bom += 1
        txt = raw.decode("utf-8")
        if re.search(r"`[0-9a-f]{64}`", txt):
            bt64_files.append(rel)
        for pat in priv_pats:
            if re.search(pat, txt):
                hyg_priv.append(f"{rel}:{pat}")
    emit(
        f"  target_folder_hygiene ({len(all_target_files)} files): "
        f"CR_files={hyg_cr} BOM_files={hyg_bom} priv_leaks={hyg_priv} bt64_files={bt64_files}"
    )

    # Check README §3 L45 SELF-232 premature sealing text
    readme_txt = (data_dir / "README.md").read_text(encoding="utf-8")
    emit(f"  readme_has_self232_premature_line = {'이 회수로 그 조건이 섰다' in readme_txt}")
    emit(f"  readme_mentions_sum_pos_blade = {'sum_pos_blade' in readme_txt}")
    readme_sec2 = readme_txt.split("## 2.", 1)[1]
    emit(f"  readme_sec2_explains_summary_consistency_false = {'recomputed_G3B0_R2_L_not_true' in readme_sec2}")

    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
