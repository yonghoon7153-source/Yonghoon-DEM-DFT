#!/usr/bin/env python3
"""Independent deterministic verification script for COAT3A1-1209 rebuttal review.

Covers Q1-Q9 of docs/reviews/agy_coat3a1_request_20261209.md:
  [0] Target file SHA-256 hashes and pinned Stage 3A constants
  [1] Q1: Independent 40-arm recomputation from raw arm_receipt.json (zero posthoc import)
  [2] Q2: GC-1 C3-13 preservation + synthetic non-convergent counterexamples
  [3] Q3: E0-1 O(dt) ratios + synthetic loophole counterexamples
  [4] Q4: particle_am zero-contact test_A06 audit, edge cases, 12c PINCH+DWELL stress-leakage
          repro, dt/h^2 scaling, and root-cause ablation
  [5] Q5: particle_am L_c^jn streaming moments equivalence & bins_delta_eq_r3 edge case
  [6] Q6: legacy_node bit-exact invariance vs base pin afd05b631 during active contact
  [7] Q7: Stage 3A-1 C3-07 cohesive law N_dOmega0, s_p vs A_p, T_coh/dt stability table,
          1-DOF explicit pull-off work error, and 33.33% compression perimeter stretch
  [8] Q8-Q9: Lambda table from A_C36_MU50_DT36, DFT-anchor ban & public-repo hygiene sweep

Zero production 6-arm / Stage 3A-1 runs, zero network access, zero timings or host paths.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import math
import os
import re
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

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_impact_pilot as pilot  # noqa: E402
import coating_mpm_stage3a as s3a  # noqa: E402

BASE_PIN = "afd05b6315a028ad68cbb7a9ecd34b26ff18227c"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def section_0() -> None:
    print("[0] TARGET FILE SHA-256 & CONSTANTS")
    targets = (
        "scripts/coating_mpm_stage3a.py",
        "scripts/test_coating_stage3a0_amendment_and_contact.py",
        "scripts/test_coating_mpm_stage3a.py",
        "docs/reviews/coating_stage3a0_disposition_20261209.md",
        "docs/reviews/coating_stage3a1_prereg_draft_20261209.md",
        "docs/reviews/agy_coat3a1_request_20261209.md",
        "docs/collab/agy_to_claude/20261209-0750_coat3a0-amendment-and-3a1-draft.md",
    )
    for rel in targets:
        p = REPO / rel
        print(f"  {rel}: bytes={len(p.read_bytes())} sha256={sha256_file(p)}")
    print(
        f"  constants: E={s3a.E_MOD:.6g} NU={s3a.NU:.6g} RHO={s3a.RHO:.6g} "
        f"SIGMA_Y={s3a.SIGMA_Y:.6g} C_P={s3a.C_P:.8f} C_S={s3a.C_S:.8f} "
        f"V_B={s3a.V_B:.8f} R_AM={s3a.R_AM:.6g} R_SE={s3a.R_SE:.6g} D_SE={s3a.D_SE:.6g}"
    )
    for c in (12, 18, 24, 36):
        g = s3a.grid_of(c)
        x0, vol0 = s3a.seed_single_disk_r3(s3a.SE_CENTER, c)
        print(
            f"  lattice c={c:2d}: grid={g} h={1.0/g:.8f} dt_cfl={s3a.dt_cfl(c):.8e} "
            f"N_p={len(x0)} V_p={vol0[0]:.8e}"
        )


def _indep_gc_posthoc(x1: float, x2: float, x3: float, *, sat: float, ladder: str) -> dict:
    d1, d2 = x2 - x1, x3 - x2
    ax3 = abs(x3)
    ga = abs(d2) <= 0.05 * ax3
    sat_ok = (abs(d1) <= sat * ax3) and (abs(d2) <= sat * ax3)
    r_val = (abs(d1) / abs(d2)) if abs(d2) > 1e-30 else (math.inf if abs(d1) > 0.0 else 0.0)
    if ladder == "grid":
        ord_ok = (d1 * d2 > 0.0) and (r_val >= 0.843)
    else:
        ord_ok = (d1 * d2 > 0.0) and (1.414 <= r_val <= 8.0)
    return {
        "pass": bool(ga and (sat_ok or ord_ok)),
        "d1_rel": d1 / ax3,
        "d2_rel": d2 / ax3,
        "R": r_val,
        "ga_ok": ga,
        "sat_ok": sat_ok,
        "ord_ok": ord_ok,
    }


def section_1() -> dict[str, dict]:
    print("\n[1] Q1: INDEPENDENT 40-ARM RECOMPUTATION (RAW RECEIPTS ONLY)")
    data_dir = REPO / "docs/data/coating_stage3a0_20261207"
    receipts = {
        p.parent.name: json.loads(p.read_text(encoding="utf-8"))
        for p in sorted(data_dir.glob("*/arm_receipt.json"))
    }
    suite = json.loads((data_dir / "stage3a0_summary.json").read_text(encoding="utf-8"))
    ev_ph = s3a.evaluate_stage3a0_posthoc_amendment(receipts, data_dir)

    print(f"  n_receipts={len(receipts)} suite_verdict={suite['verdict']}")
    print(
        f"  posthoc_r3_preserved={ev_ph['r3_official_verdict'] == suite['verdict']} "
        f"r3_gates_preserved={ev_ph['r3_official_gates'] == suite['gates']} "
        f"overall_posthoc={ev_ph['overall_posthoc_status']}"
    )

    # Independent E0-1
    e0_ids = ("E0_C12_DT36", "E0_C18_DT36", "E0_C24_DT36", "E0_C36_DT36")
    e0t_ids = ("E0t_C24_DT10", "E0t_C24_DT05", "E0t_C24_DT025")
    all_e0 = e0_ids + e0t_ids
    e0t_pi = [receipts[a]["ledger_summary"]["max_Pi"] / receipts[a]["ledger_summary"]["e0_init"] for a in e0t_ids]
    e0t_da = [receipts[a]["gate_GE0"]["da_windows"]["max_rel_err"] for a in e0t_ids]
    da_all = {a: receipts[a]["gate_GE0"]["da_windows"]["max_rel_err"] for a in all_e0}
    indep_e01 = (
        all(bool(receipts[a]["gate_GE0"]["ga_no_plastic"]) for a in all_e0)
        and all(bool(receipts[a]["gate_GE0"]["na_xfer_sign"]) for a in all_e0)
        and all(
            bool(receipts[a]["gate_GE0"]["ra_period_fft"]["pass"])
            for a in all_e0
            if receipts[a]["gate_GE0"].get("period_required", True)
        )
        and (e0t_pi[0] > e0t_pi[1] > e0t_pi[2])
        and (e0t_pi[2] <= 0.010)
        and (e0t_da[0] > e0t_da[1] > e0t_da[2])
        and all(v <= 0.030 for v in da_all.values())
        and (da_all["E0_C36_DT36"] <= 0.015)
    )
    max_diff_pi = max(
        abs(e0t_pi[i] - ev_ph["details_posthoc"]["G-E0"]["e0t_max_pi_over_e0"][i]) for i in range(3)
    )
    print(
        f"  E0-1 indep_pass={indep_e01} module_pass={ev_ph['details_posthoc']['G-E0']['pass']} "
        f"max_diff_pi={max_diff_pi:.3e} "
        f"e0t_pi_pct={[round(v*100.0, 4) for v in e0t_pi]} "
        f"e0t_da_pct={[round(v*100.0, 4) for v in e0t_da]} "
        f"c36_da_pct={da_all['E0_C36_DT36']*100.0:.4f}"
    )

    # Independent G-S (r3 + GS-1)
    hs = (1.0 / 300.0, 1.0 / 400.0, 1.0 / 600.0)
    for mtag in ("MU00", "MU50"):
        ids = (f"A_C18_{mtag}_DT36", f"A_C24_{mtag}_DT36", f"A_C36_{mtag}_DT36")
        deqs = [float(receipts[i]["delta_eq"]) for i in ids]
        rats = [deqs[k] / hs[k] for k in range(3)]
        tds = [
            abs(
                float(receipts[i]["theta_react_dwell_end_deg"]["eps_half"])
                - float(receipts[i]["theta_react_dwell_end_deg"]["eps"])
            )
            for i in ids
        ]
        abs_r = [abs(r) for r in rats]
        oh_ok = (abs_r[2] <= 0.1) and (abs_r[0] > abs_r[1] > abs_r[2]) and all(td <= 2.0 for td in tds)
        mean_r = sum(rats) / 3.0
        max_dev = max(abs(r - mean_r) / abs(mean_r) for r in rats)
        r3_st = "O(h)_OFFSET" if (all(r < 0.0 for r in rats) and max_dev <= 0.20) else "FAIL"
        gs1_st = "PASS_OH_CONVERGENT" if oh_ok else r3_st
        mod_st = ev_ph["details_posthoc"]["G-S"][mtag]["status"]
        max_diff_r = max(abs(rats[k] - ev_ph["details_posthoc"]["G-S"][mtag]["delta_eq_over_h"][k]) for k in range(3))
        print(
            f"  GS-1 {mtag}: indep_r3={r3_st} indep_gs1={gs1_st} module_gs1={mod_st} "
            f"rats={[round(r, 6) for r in rats]} mean_r={mean_r:.6f} max_dev={max_dev*100.0:.2f}% "
            f"max_diff_r={max_diff_r:.3e}"
        )

    # Independent G-C (GC-1) across all 16 ladders
    max_diff_gc = 0.0
    mismatches = 0
    for ladder, tpl in (
        ("grid", ("A_C18_{m}_DT36", "A_C24_{m}_DT36", "A_C36_{m}_DT36")),
        ("dt", ("At_C24_{m}_DT10", "At_C24_{m}_DT05", "At_C24_{m}_DT025")),
    ):
        for mtag in ("MU00", "MU50"):
            ids = [t.format(m=mtag) for t in tpl]
            for metric in ("I_pinch", "P_bar_W", "P_dwell", "L_c_jn"):
                xs = [float(receipts[i][metric]) for i in ids]
                ind = _indep_gc_posthoc(*xs, sat=0.020, ladder=ladder)
                mod = ev_ph["details_posthoc"]["G-C"][ladder][mtag][metric]
                max_diff_gc = max(max_diff_gc, abs(ind["R"] - float(mod["R"])))
                if ind["pass"] != bool(mod["pass"]):
                    mismatches += 1
                print(
                    f"  GC-1 {ladder:4s} {mtag} {metric:7s}: "
                    f"d1={ind['d1_rel']*100:+6.2f}% d2={ind['d2_rel']*100:+6.2f}% "
                    f"R={ind['R']:6.3f} pass={str(ind['pass']):5s} "
                    f"(sat={str(ind['sat_ok']):5s}, ord={str(ind['ord_ok']):5s})"
                )
    print(f"  GC-1 indep_vs_module: mismatches={mismatches} max_diff_R={max_diff_gc:.3e}")
    return receipts


def section_2() -> None:
    print("\n[2] Q2: GC-1 C3-13 PRESERVATION & NON-CONVERGENT COUNTEREXAMPLES")
    cases = (
        ("C3-13 CE1 (P_bar_W)", (0.175815, 0.237056, 0.232132), "grid"),
        ("C3-13 CE2 (I_pinch)", (0.356499, 0.395057, 0.379437), "grid"),
        ("Diverging <2% (R=0.667)", (1.000, 1.008, 1.020), "grid"),
        ("Oscillating <2% (d1*d2<0)", (1.000, 1.019, 1.000), "grid"),
        ("Grid 95.5% 1st jump (R=21.2)", (0.000, 0.955, 1.000), "grid"),
        ("dt Diverging <2% (R=0.721)", (0.753222, 0.760961, 0.771695), "dt"),
    )
    for label, seq, lad in cases:
        r_r3 = s3a.evaluate_gc_ladder(*seq, sat=0.005, ladder=lad)
        r_gc1 = s3a.evaluate_gc_ladder_posthoc(*seq, sat=0.020, ladder=lad)
        print(
            f"  {label:28s}: r3={str(r_r3['pass']):5s} GC1={str(r_gc1['pass']):5s} "
            f"(ga={r_gc1['ga_ok']}, sat={r_gc1['sat_ok']}, ord={r_gc1['ord_ok']}, "
            f"R={r_gc1['R']:.3f}, d2_rel={r_gc1['d2_rel']*100:.2f}%)"
        )


def section_3(receipts: dict[str, dict]) -> None:
    print("\n[3] Q3: E0-1 SCALING & LOOPHOLE AUDIT")
    e0t_ids = ("E0t_C24_DT10", "E0t_C24_DT05", "E0t_C24_DT025")
    pis = [receipts[a]["ledger_summary"]["max_Pi"] / receipts[a]["ledger_summary"]["e0_init"] for a in e0t_ids]
    das = [receipts[a]["gate_GE0"]["da_windows"]["max_rel_err"] for a in e0t_ids]
    print(f"  E0t max_Pi/E0 halving ratios: DT10/DT05={pis[0]/pis[1]:.4f}, DT05/DT025={pis[1]/pis[2]:.4f}")
    print(f"  E0t da_win    halving ratios: DT10/DT05={das[0]/das[1]:.4f}, DT05/DT025={das[1]/das[2]:.4f}")

    # Loophole 1: E0_C36_DT36 max_Pi/E0 = 50% + id_res = 1e-2
    fake1 = copy.deepcopy(receipts)
    fake1["E0_C36_DT36"]["ledger_summary"]["max_Pi"] = 0.50 * fake1["E0_C36_DT36"]["ledger_summary"]["e0_init"]
    fake1["E0_C36_DT36"]["ledger_summary"]["max_identity_rel_residual"] = 1e-2
    print(f"  Loophole1 (C36 max_Pi=50%, id_res=1e-2): E0-1 pass={s3a.evaluate_ge0_posthoc_e01(fake1)['pass']}")

    # Loophole 2: Sublinear E0t (1.02% -> 1.01% -> 0.99%, p ~ 0.03)
    fake2 = copy.deepcopy(receipts)
    for aid, val in (("E0t_C24_DT10", 0.0102), ("E0t_C24_DT05", 0.0101), ("E0t_C24_DT025", 0.0099)):
        fake2[aid]["ledger_summary"]["max_Pi"] = val * fake2[aid]["ledger_summary"]["e0_init"]
        fake2[aid]["gate_GE0"]["da_windows"]["max_rel_err"] = val
    print(f"  Loophole2 (sublinear E0t 1.02->1.01->0.99%): E0-1 pass={s3a.evaluate_ge0_posthoc_e01(fake2)['pass']}")

    # Posthoc router edge: MU00 FAIL + lc_jn_grid False -> REQUIRES_CONTACT_CALIBRATION_CHECK
    fake3 = copy.deepcopy(receipts)
    fake3["A_C18_MU00_DT36"]["delta_eq"] = 0.0010  # flip sign so MU00 becomes FAIL (not O(h)_OFFSET)
    ev3 = s3a.evaluate_stage3a0_posthoc_amendment(fake3, REPO / "docs/data/coating_stage3a0_20261207")
    print(
        f"  RouterEdge (MU00={ev3['posthoc_gates']['G-S']['MU00']}, "
        f"lc_grid={ev3['posthoc_gates']['G-C']['lc_jn_grid_all_pass']}): "
        f"overall={ev3['overall_posthoc_status']}"
    )


def _run_dwell_quintiles_12c_mu50(eng, mode: str) -> tuple[list[float], list[float]]:
    mat = eng.solver.model
    g = 200
    h = 1.0 / g
    nn = (g + 1) ** 2
    phases, y_b_end = s3a._build_single_disk_phases("A", s3a.dt_cfl(12))
    x, vol = s3a.seed_single_disk_r3(s3a.SE_CENTER, 12)
    v = np.zeros_like(x)
    affine = np.zeros((len(x), 2, 2), dtype=float)
    elastic = np.broadcast_to(np.eye(2), affine.shape).copy()
    am_o = pilot.RigidDisk(
        x=np.array(s3a.AM_CENTER, dtype=float), v=np.zeros(2), theta=0.0, omega=0.0,
        radius=s3a.R_AM, mass=math.inf, inertia=math.inf,
    )
    yb = float(s3a.Y_B0)
    use_p = (mode == "particle_am")
    dw_p: list[float] = []
    dw_u: list[float] = []
    for pname, n_ph, dt_ph, vxb, vyb in phases[:2]:
        for ph_step in range(1, n_ph + 1):
            yb = float(y_b_end) if ((pname == "PINCH" and ph_step == n_ph) or pname == "DWELL") else (yb + vyb * dt_ph)
            nodes, weights, _grad, offset = mat.stencil(x, g)
            key, slots = np.unique(nodes.ravel(), return_inverse=True)
            slots = slots.reshape(weights.shape)
            wm = vol[:, None] * weights
            flat = slots.ravel()
            mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))
            transfer = vol[:, None, None] * (affine - dt_ph * 4.0 * g * g * mat.stress(elastic))
            mom_p = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * np.einsum("pij,pqj->pqi", transfer, offset)
            mom = np.column_stack([np.bincount(flat, weights=mom_p[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
            gv = np.divide(mom, mass[:, None], out=np.zeros_like(mom), where=mass[:, None] > 0.0)
            xy = np.column_stack(np.divmod(key % nn, g + 1)) / float(g)
            if not use_p:
                pilot.project_disk_se_contact(xy, mass, gv, am_o, dt_ph, g, mu=0.5, bilateral=False, n_sweeps=6)
            j_bn, _ = pilot.project_top_blade_unilateral(xy, mass, gv, yb, vxb, vyb, dt_ph, g, mu=0.5)
            if not use_p:
                pilot.project_disk_se_contact(xy, mass, gv, am_o, dt_ph, g, mu=0.5, bilateral=False, n_sweeps=6)
            v, affine = s3a.g2p_step(gv, slots, weights, offset, g)
            if use_p:
                s3a.project_am_particle_unilateral(x, vol, v, am_o, dt_ph, h, mu=0.5)
            x = x + dt_ph * v
            elastic = mat.plastic_project((np.eye(2)[None, :, :] + dt_ph * affine) @ elastic)
            if pname == "DWELL":
                dw_p.append((j_bn / dt_ph) / (s3a.SIGMA_Y * s3a.D_SE))
                if ph_step in (1, n_ph // 4, n_ph // 2, 3 * n_ph // 4, n_ph):
                    dw_u.append(float(vol @ s3a.psi_fcr(elastic)))
    n_dw = len(dw_p)
    quint = [float(np.mean(dw_p[i * n_dw // 5 : (i + 1) * n_dw // 5])) for i in range(5)]
    return quint, dw_u


def _run_static_hold_ablation(eng, cells: int, dt_val: float, n_steps: int, variant: str) -> dict:
    mat = eng.solver.model
    g = s3a.validate_lattice_cells(cells, require_common_100=True)
    h = 1.0 / g
    nn = (g + 1) ** 2
    am_c = np.array(s3a.AM_CENTER, dtype=float)
    x, vol = s3a.seed_single_disk_r3(s3a.SE_CENTER_B, cells)
    eps_y = -0.02
    y_ref = float(am_c[1] + s3a.R_AM + 0.25 * h)
    x[:, 1] = y_ref + (1.0 + eps_y) * (x[:, 1] - y_ref)
    dx0, dy0 = x[:, 0] - am_c[0], x[:, 1] - am_c[1]
    r0 = np.hypot(dx0, dy0)
    r_min = s3a.R_AM + 0.25 * h
    mask_in = r0 < r_min
    if np.any(mask_in):
        x[mask_in, 0] = am_c[0] + dx0[mask_in] * (r_min / r0[mask_in])
        x[mask_in, 1] = am_c[1] + dy0[mask_in] * (r_min / r0[mask_in])
    y_blade = float(np.max(x[:, 1]) + 0.25 * h)
    v = np.zeros_like(x)
    affine = np.zeros((len(x), 2, 2), dtype=float)
    elastic = np.broadcast_to(np.diag([1.0, 1.0 + eps_y]), affine.shape).copy()
    am = pilot.RigidDisk(x=am_c.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=s3a.R_AM, mass=math.inf, inertia=math.inf)
    am_shifted = pilot.RigidDisk(x=am_c.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=s3a.R_AM + 0.25 * h, mass=math.inf, inertia=math.inf)
    u_el0 = float(vol @ s3a.psi_fcr(elastic))
    fb_list: list[float] = []
    min_dp = math.inf
    for _ in range(n_steps):
        nodes, weights, _grad, offset = mat.stencil(x, g)
        key, slots = np.unique(nodes.ravel(), return_inverse=True)
        slots = slots.reshape(weights.shape)
        wm = vol[:, None] * weights
        flat = slots.ravel()
        mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))
        transfer = vol[:, None, None] * (affine - dt_val * 4.0 * g * g * mat.stress(elastic))
        mom_p = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * np.einsum("pij,pqj->pqi", transfer, offset)
        mom = np.column_stack([np.bincount(flat, weights=mom_p[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
        gv = np.divide(mom, mass[:, None], out=np.zeros_like(mom), where=mass[:, None] > 0.0)
        xy = np.column_stack(np.divmod(key % nn, g + 1)) / float(g)
        if variant == "legacy_node":
            pilot.project_disk_se_contact(xy, mass, gv, am, dt_val, g, mu=0.5, bilateral=False, n_sweeps=6)
        elif variant == "grid_shifted_025h":
            pilot.project_disk_se_contact(xy, mass, gv, am_shifted, dt_val, g, mu=0.5, bilateral=False, n_sweeps=6)
        j_bn, _ = pilot.project_top_blade_unilateral(xy, mass, gv, y_blade, 0.0, 0.0, dt_val, g, mu=0.5)
        if variant == "legacy_node":
            pilot.project_disk_se_contact(xy, mass, gv, am, dt_val, g, mu=0.5, bilateral=False, n_sweeps=6)
        elif variant == "grid_shifted_025h":
            pilot.project_disk_se_contact(xy, mass, gv, am_shifted, dt_val, g, mu=0.5, bilateral=False, n_sweeps=6)
        v, affine = s3a.g2p_step(gv, slots, weights, offset, g)
        if variant == "particle_am":
            s3a.project_am_particle_unilateral(x, vol, v, am, dt_val, h, mu=0.5)
        elif variant == "particle_am_zeroC_act":
            _, jn_p = s3a.project_am_particle_unilateral(x, vol, v, am, dt_val, h, mu=0.5)
            affine[jn_p > 0.0] = 0.0
        elif variant == "particle_am_reproj_gv":
            s3a.project_am_particle_unilateral(x, vol, v, am, dt_val, h, mu=0.5)
            mom2 = np.column_stack([np.bincount(flat, weights=(wm * v[:, d:d+1]).ravel(), minlength=len(key)) for d in range(2)])
            gv2 = np.divide(mom2, mass[:, None], out=np.zeros_like(mom2), where=mass[:, None] > 0.0)
            _, affine = s3a.g2p_step(gv2, slots, weights, offset, g)
        x = x + dt_val * v
        elastic = mat.plastic_project((np.eye(2)[None, :, :] + dt_val * affine) @ elastic)
        dp = np.hypot(x[:, 0] - am_c[0], x[:, 1] - am_c[1]) - s3a.R_AM - 0.25 * h
        min_dp = min(min_dp, float(np.min(dp)))
        fb_list.append((j_bn / dt_val) / (s3a.SIGMA_Y * s3a.D_SE))
    u_end = float(vol @ s3a.psi_fcr(elastic))
    return {
        "u_ratio": u_end / u_el0,
        "fb_tail": float(np.mean(fb_list[-max(1, n_steps // 8):])),
        "min_dp_over_h": min_dp / h,
    }


def section_4(eng) -> None:
    print("\n[4] Q4: particle_am CONTACT AUDIT & P1-01 AFFINE STRESS-LEAKAGE REPRO")
    # 4a: test_A06 zero-contact proof
    for mu in (0.0, 0.5):
        rl = s3a.run_single_disk_steps(eng, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(36), mu=mu, n_steps_override=60, contact_mode="legacy_node")
        rp = s3a.run_single_disk_steps(eng, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(36), mu=mu, n_steps_override=60, contact_mode="particle_am")
        print(
            f"  test_A06_60st mu={mu:.1f}: same_sha={rl['final_state_sha256']==rp['final_state_sha256']} "
            f"W_b={rp['ledger_summary']['max_w_b']:.3e} D_c={rp['ledger_summary']['cum_D_c']:.3e}"
        )

    # 4b: Standalone edge cases (pre-penetrated inward/outward, dist==0)
    am = pilot.RigidDisk(x=np.array(s3a.AM_CENTER, dtype=float), v=np.zeros(2), theta=0.0, omega=0.0, radius=s3a.R_AM, mass=math.inf, inertia=math.inf)
    h18 = 1.0 / 300.0
    xe = np.array([
        [0.50, s3a.AM_CENTER[1] + s3a.R_AM + 0.25 * h18 - 0.001],
        [0.50, s3a.AM_CENTER[1] + s3a.R_AM + 0.25 * h18 - 0.001],
        [0.50, s3a.AM_CENTER[1]],
    ], dtype=float)
    ve = np.array([[0.005, -0.01], [0.005, +0.01], [0.005, -0.01]], dtype=float)
    vole = np.full(3, 1e-6)
    ke0 = 0.5 * float(vole @ np.einsum("pi,pi->p", ve, ve))
    ste, jne = s3a.project_am_particle_unilateral(xe, vole, ve, am, s3a.dt_cfl(36), h18, mu=0.5)
    ke1 = 0.5 * float(vole @ np.einsum("pi,pi->p", ve, ve))
    print(f"  standalone_edge: active={ste['active_particles']} jn={[round(z, 12) for z in jne.tolist()]} ke_noninc={ke1 <= ke0}")

    # 4c: 12c PINCH+DWELL (2724 steps, dt_cfl(12)) MU00 & MU50
    for mu_val, mtag in ((0.0, "MU00"), (0.5, "MU50")):
        res_pair = {}
        for mode in ("legacy_node", "particle_am"):
            r = s3a.run_single_disk_steps(eng, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(12), mu=mu_val, n_steps_override=2724, contact_mode=mode)
            res_pair[mode] = r
            ls = r["ledger_summary"]
            wb = ls["max_w_b"]
            print(
                f"  12c_PD {mtag} {mode:11s}: GL={r['gate_GL']['pass']} I_pinch={r['I_pinch']:.5f} "
                f"P_bar_W={r['P_bar_W']:.5f} P_dwell={r['P_dwell']:.5f} L_c_jn={r['L_c_jn']:.5f} "
                f"deq/h={r['delta_eq_over_h']:+.4f} D_pl/Wb={ls['cum_D_pl']/wb:.4f} "
                f"D_xfer/Wb={ls['cum_D_xfer']/wb:.4f} (D_c-R_t)/Wb={(ls['cum_D_c']-ls['cum_R_t'])/wb:.4f} "
                f"sum_pos={ls['sum_pos_subproj']:.2e} id_res={ls['max_identity_rel_residual']:.2e}"
            )
        p_leg = res_pair["legacy_node"]["P_dwell"]
        p_prt = res_pair["particle_am"]["P_dwell"]
        print(f"  12c_PD {mtag} P_dwell_rel_change={(p_prt/p_leg - 1.0)*100:+.2f}%")

    # 4d: DWELL 5-quintile decay profile (12c MU50)
    for mode in ("legacy_node", "particle_am"):
        quint, u_snaps = _run_dwell_quintiles_12c_mu50(eng, mode)
        print(
            f"  12c_DWELL_quintiles MU50 {mode:11s}: P_blade={[round(z, 4) for z in quint]} "
            f"U_el={[round(z, 9) for z in u_snaps]}"
        )

    # 4e: Root-cause ablation (12c static 2% elastic hold, T=0.20, 223 steps) & dt/h^2 scaling
    for var in ("legacy_node", "particle_am", "particle_am_zeroC_act", "particle_am_reproj_gv", "grid_shifted_025h"):
        ab = _run_static_hold_ablation(eng, 12, s3a.dt_cfl(12), 223, var)
        print(
            f"  ablation_12c {var:22s}: U_el(T)/U_el(0)={ab['u_ratio']:.4f} "
            f"F_blade_tail={ab['fb_tail']:.4f} min_dp/h={ab['min_dp_over_h']:+.3e}"
        )
    # Grid refinement scaling at fixed dt=dt_cfl(36), T=0.20 (668 steps) on 12c vs 18c
    for c in (12, 18):
        h = 1.0 / s3a.grid_of(c)
        dt36 = s3a.dt_cfl(36)
        ab_l = _run_static_hold_ablation(eng, c, dt36, 668, "legacy_node")
        ab_p = _run_static_hold_ablation(eng, c, dt36, 668, "particle_am")
        print(
            f"  scaling_T020 c={c:2d} (dt/h^2={dt36/(h*h):4.1f}): "
            f"legacy(U={ab_l['u_ratio']:.4f},Fb={ab_l['fb_tail']:.4f}) vs "
            f"part_am(U={ab_p['u_ratio']:.4f},Fb={ab_p['fb_tail']:.4f})"
        )


def section_5() -> None:
    print("\n[5] Q5: L_c^jn STREAMING MOMENTS & bins_delta_eq_r3 EDGE CASE")
    rng = np.random.default_rng(20261209)
    for label, phi_c in (("crown_0deg", 0.0), ("rot_10deg", math.radians(10.0))):
        all_xy, all_j = [], []
        sj = sjs = sjs2 = 0.0
        for _ in range(200):
            phi = phi_c + rng.uniform(-0.18, 0.18, size=30)
            r = s3a.R_AM + 0.25 / 600.0
            xy = np.column_stack((s3a.AM_CENTER[0] + r * np.sin(phi), s3a.AM_CENTER[1] + r * np.cos(phi)))
            j = rng.uniform(1e-9, 1e-6, size=30)
            sp = s3a.R_AM * np.arctan2(xy[:, 0] - s3a.AM_CENTER[0], xy[:, 1] - s3a.AM_CENTER[1])
            sj += float(np.sum(j))
            sjs += float(np.sum(j * sp))
            sjs2 += float(np.sum(j * sp * sp))
            all_xy.append(xy)
            all_j.append(j)
        lc_s = math.sqrt(12.0 * max(0.0, sjs2 / sj - (sjs / sj) ** 2))
        lc_e = s3a.compute_lc_jn(np.vstack(all_xy), np.concatenate(all_j), np.array(s3a.AM_CENTER), s3a.R_AM)
        print(f"  {label:10s}: lc_stream={lc_s:.15f} lc_exact={lc_e:.15f} diff={abs(lc_s - lc_e):.3e}")
    h36 = 1.0 / 600.0
    w_bin = h36 / s3a.R_AM
    b_gap = s3a.bins_delta_eq_r3(
        np.array([-5.0 * w_bin, 5.0 * w_bin]),
        np.array([-5.0 * w_bin, -4.5 * w_bin, 4.5 * w_bin, 5.0 * w_bin]),
        np.zeros(4),
        h36,
    )
    print(f"  bins_sparse_interior: defined={b_gap['defined']} reason={b_gap['reason']} kept_empty={b_gap['kept_empty']}/{b_gap['kept']}")


def section_6(eng) -> None:
    print("\n[6] Q6: legacy_node BIT-EXACT INVARIANCE VS BASE PIN DURING ACTIVE CONTACT")
    old_src = subprocess.check_output(["git", "-C", str(REPO), "show", f"{BASE_PIN}:scripts/coating_mpm_stage3a.py"])
    with tempfile.TemporaryDirectory() as td:
        p_old = Path(td) / "s3a_base.py"
        p_old.write_bytes(old_src)
        spec = importlib.util.spec_from_file_location("s3a_base", p_old)
        s3a_base = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(s3a_base)
        for mu_val, mtag in ((0.0, "MU00"), (0.5, "MU50")):
            ro = s3a_base.run_single_disk_steps(eng, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(12), mu=mu_val, n_steps_override=600)
            rn = s3a.run_single_disk_steps(eng, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(12), mu=mu_val, n_steps_override=600)
            print(
                f"  12c_600st {mtag}: W_b={rn['ledger_summary']['max_w_b']:.4e} "
                f"I_pinch={rn['I_pinch']:.5f} bit_exact_sha={ro['final_state_sha256']==rn['final_state_sha256']} "
                f"dI={abs(ro['I_pinch']-rn['I_pinch']):.3e}"
            )


def _boundary_counts(cells: int) -> tuple[float, float, int, int, int]:
    g = s3a.grid_of(cells)
    h = 1.0 / g
    x0, vol0 = s3a.seed_single_disk_r3(s3a.SE_CENTER, cells)
    m_p = s3a.RHO * vol0[0]
    s_p = vol0[0] / (0.5 * h)
    r_d = np.hypot(x0[:, 0] - s3a.SE_CENTER[0], x0[:, 1] - s3a.SE_CENTER[1])
    n_half = int(np.count_nonzero(s3a.R_SE - r_d <= 0.5 * h))
    s_step = 0.5 * h
    ij = set(
        zip(
            np.round((x0[:, 0] - s3a.SE_CENTER[0]) / s_step - 0.5).astype(int),
            np.round((x0[:, 1] - s3a.SE_CENTER[1]) / s_step - 0.5).astype(int),
        )
    )
    n_4 = sum(1 for (i, j) in ij if any((i + di, j + dj) not in ij for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))))
    n_8 = sum(
        1
        for (i, j) in ij
        if any((i + di, j + dj) not in ij for di in (-1, 0, 1) for dj in (-1, 0, 1) if (di, dj) != (0, 0))
    )
    return m_p, s_p, n_4, n_half, n_8


def section_7() -> None:
    print("\n[7] Q7: STAGE 3A-1 C3-07 COHESIVE LAW STABILITY, AREA AMBIGUITY & STRETCH")
    circum = 2.0 * math.pi * s3a.R_SE
    for c in (18, 24, 36):
        h = 1.0 / s3a.grid_of(c)
        m_p, s_p, n4, nh, n8 = _boundary_counts(c)
        ap4 = circum / n4
        aph = circum / nh
        ap8 = circum / n8
        print(
            f"  area c={c:2d}: s_p={s_p:.6e} | N4={n4} Ap4={ap4:.6e} (vs s_p {(ap4/s_p-1)*100:+.1f}%) "
            f"| Nh={nh} Aph={aph:.6e} | N8={n8} Ap8={ap8:.6e}"
        )

    # Full T_coh / dt_CFL table for 18c(dt18), 24c(dt24), 36c(dt36)
    for c in (18, 24, 36):
        h = 1.0 / s3a.grid_of(c)
        dt = s3a.dt_cfl(c)
        m_p, s_p, n4, _, _ = _boundary_counts(c)
        ap4 = circum / n4
        for sr in (0.5, 1.0):
            sc = sr * s3a.SIGMA_Y
            for ws in (1e-4, 3e-4, 1e-3, 3e-3, 1e-2):
                wad = ws * s3a.SIGMA_Y * s3a.D_SE
                dc = 2.0 * wad / sc
                d0 = 0.2 * dc
                k_coh = sc / d0
                om_ap4 = math.sqrt(ap4 * k_coh / m_p)
                om_sp = math.sqrt(s_p * k_coh / m_p)
                t_ap4 = 2.0 * math.pi / om_ap4
                t_sp = 2.0 * math.pi / om_sp
                print(
                    f"  stab c={c:2d} sc/sy={sr:.1f} W*={ws:7.1e}: d0/h={d0/h:.4f} "
                    f"Ap4(T/dt={t_ap4/dt:6.2f},w*dt={om_ap4*dt:.3f}) "
                    f"sp(T/dt={t_sp/dt:6.2f},w*dt={om_sp*dt:.3f})"
                )

    # 36c 1-DOF coupled SE-bulk + bilinear cohesive pull-off work error + subcycles + sc_max
    m_p36, _, n4_36, _, _ = _boundary_counts(36)
    ap4_36 = circum / n4_36
    dt36 = s3a.dt_cfl(36)
    k_se = (s3a.E_MOD / (1.0 - s3a.NU ** 2)) * ap4_36 / s3a.R_SE

    def sim_pull(sc: float, wad: float, dt_use: float) -> float:
        dc = 2.0 * wad / sc
        d0 = 0.2 * dc
        d = v = w_num = t = 0.0
        max_t = 2.0 * (dc + sc * s3a.R_SE / (s3a.E_MOD / (1.0 - s3a.NU ** 2))) / s3a.V_B + 0.05
        for _ in range(int(math.ceil(max_t / dt_use))):
            t += dt_use
            yp = s3a.V_B * t
            if d <= 0.0 or d >= dc:
                tn = 0.0
            elif d <= d0:
                tn = sc * (d / d0)
            else:
                tn = sc * (dc - d) / (dc - d0)
            v_new = v + ((k_se * (yp - d) - ap4_36 * tn) / m_p36) * dt_use
            d_new = d + v_new * dt_use
            if d_new < 0.0:
                d_new = v_new = 0.0
            w_num += tn * (d_new - d)
            d, v = d_new, v_new
            if d >= dc:
                break
        return w_num / wad

    for sr in (0.5, 1.0):
        sc = sr * s3a.SIGMA_Y
        for ws in (1e-4, 3e-4, 1e-3, 1e-2):
            wad = ws * s3a.SIGMA_Y * s3a.D_SE
            dc = 2.0 * wad / sc
            d0 = 0.2 * dc
            k_coh = sc / d0
            dt_req = (2.0 * math.pi / math.sqrt(ap4_36 * k_coh / m_p36)) / 20.0
            sub = math.ceil(dt36 / dt_req)
            sc_max = (2.0 * math.pi / (20.0 * dt36)) * math.sqrt(wad * m_p36 / (2.5 * ap4_36))
            w_r = sim_pull(sc, wad, dt36)
            w_ref = sim_pull(sc, wad, dt36 / 50.0)
            print(
                f"  pulloff_36c sc/sy={sr:.1f} W*={ws:7.1e}: W_num/W_ad={w_r:.4f} (ref={w_ref:.4f}) "
                f"err={(w_r-1)*100:+6.2f}% steps_d0(V_B)={d0/(s3a.V_B*dt36):.2f} "
                f"subcyc={sub} sc_max/sy={sc_max/s3a.SIGMA_Y:.3f}"
            )

    # 33.33% compression 2D perimeter stretch
    r_end = 0.020
    l_flat = math.pi * (s3a.R_SE ** 2 - r_end ** 2) / (2.0 * r_end)
    p_stad = 2.0 * math.pi * r_end + 2.0 * l_flat
    b_el = 0.020
    a_el = s3a.R_SE ** 2 / b_el
    h_el = ((a_el - b_el) / (a_el + b_el)) ** 2
    p_ell = math.pi * (a_el + b_el) * (1.0 + 3.0 * h_el / (10.0 + math.sqrt(4.0 - 3.0 * h_el)))
    print(
        f"  perimeter_stretch: P0={circum:.6f} stadium={p_stad:.6f} (+{(p_stad/circum-1)*100:.2f}%) "
        f"ellipse={p_ell:.6f} (+{(p_ell/circum-1)*100:.2f}%)"
    )


def section_8(receipts: dict[str, dict]) -> None:
    print("\n[8] Q8-Q9: LAMBDA TABLE & PUBLIC-REPO HYGIENE SWEEP")
    r36 = receipts["A_C36_MU50_DT36"]
    u_el = r36["e_tot_release_start"] - r36["ke_release_start"]
    lc = r36["L_c_jn"]
    print(f"  A_C36_MU50_DT36: U_el_rel={u_el:.6e} L_c_jn={lc:.6f} Lambda/W*={(s3a.SIGMA_Y*s3a.D_SE*lc/u_el):.4f}")
    for ws in (1e-4, 3e-4, 1e-3, 3e-3, 1e-2):
        lam = ws * s3a.SIGMA_Y * s3a.D_SE * lc / u_el
        print(f"    W*={ws:7.1e}: Lambda={lam:.5f}")

    files = (
        "scripts/coating_mpm_stage3a.py",
        "scripts/test_coating_stage3a0_amendment_and_contact.py",
        "docs/reviews/coating_stage3a0_disposition_20261209.md",
        "docs/reviews/coating_stage3a1_prereg_draft_20261209.md",
        "docs/reviews/agy_coat3a1_request_20261209.md",
        "docs/collab/agy_to_claude/20261209-0610_coat3a0-disposition.md",
        "docs/collab/agy_to_claude/20261209-0750_coat3a0-amendment-and-3a1-draft.md",
    )
    pats = (
        ("CR", re.compile(r"\r")),
        ("home_path", re.compile(r"/" + "home" + r"/[A-Za-z0-9._-]+")),
        ("win_path", re.compile(r"[A-Za-z]:\\")),
        ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
        ("ip_port", re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b")),
        ("bt_sha64", re.compile(r"`[0-9a-f]{64}`")),
        ("sha_placeholder", re.compile(r"<<sha:[^>]+>>")),
    )
    for rel in files:
        txt = (REPO / rel).read_bytes().decode("utf-8")
        hits = {k: len(p.findall(txt)) for k, p in pats if p.findall(txt)}
        print(f"  hygiene {rel}: {hits}")


def main() -> int:
    eng = s3a.load_engine(REPO)
    section_0()
    receipts = section_1()
    section_2()
    section_3(receipts)
    section_4(eng)
    section_5()
    section_6(eng)
    section_7()
    section_8(receipts)
    print("\nALL_CHECKS_DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
