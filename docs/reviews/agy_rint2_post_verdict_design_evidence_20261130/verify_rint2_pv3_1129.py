#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent verification and hand-solvable counterexample suite for RINT2-PV3-1129.

Stdlib-only (exact rational arithmetic via fractions.Fraction where applicable).
Does NOT read any sealed verdict_results.json or Rint sigma / R_j values.
Does NOT emit any local paths, hostnames, accounts, or colleague names.
"""
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import sys

REPO = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parent


def solve_rational_linear(A, b):
    """Exact Gaussian elimination with partial pivoting over fractions.Fraction."""
    n = len(b)
    M = [[Fraction(A[i][j]) for j in range(n)] + [Fraction(b[i])] for i in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError(f"Singular matrix at column {col}")
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= pv
        for r in range(n):
            if r != col and M[r][col] != 0:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def solve_network(n, edges, bot_couplings, top_couplings):
    """Solve passive resistor network: phi_bot = 1, phi_top = 0.
    edges: list of (u, v, G)
    bot_couplings: list of (u, gb)
    top_couplings: list of (u, gt)
    Returns (phi, I_bot, I_top, P_int, P_bot, P_top).
    """
    A = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    b = [Fraction(0) for _ in range(n)]
    for u, v, g in edges:
        g = Fraction(g)
        A[u][u] += g
        A[v][v] += g
        A[u][v] -= g
        A[v][u] -= g
    for u, gb in bot_couplings:
        gb = Fraction(gb)
        A[u][u] += gb
        b[u] += gb  # phi_bot = 1
    for u, gt in top_couplings:
        gt = Fraction(gt)
        A[u][u] += gt
    phi = solve_rational_linear(A, b)
    I_bot = sum(Fraction(gb) * (Fraction(1) - phi[u]) for u, gb in bot_couplings)
    I_top = sum(Fraction(gt) * phi[u] for u, gt in top_couplings)
    P_int = sum(Fraction(g) * (phi[u] - phi[v]) ** 2 for u, v, g in edges)
    P_bot = sum(Fraction(gb) * (Fraction(1) - phi[u]) ** 2 for u, gb in bot_couplings)
    P_top = sum(Fraction(gt) * (phi[u]) ** 2 for u, gt in top_couplings)
    return phi, I_bot, I_top, P_int, P_bot, P_top


def audit_q1_s0_and_porosity():
    sbe_p = REPO / "docs/data/rint2_s0_sbe_20261108/files/sdcp/ca1_s0_sbe_20261106_memfix/s0_stage1_kit_SBE_vgcf100.json"
    dbe_p = REPO / "docs/data/rint2_s0_dbe_20261118/files/a2/s0_stage2_kit_DBE_sdcp1um_vgcf100.summary.json"
    sbe = json.loads(sbe_p.read_text(encoding="utf-8"))
    dbe = json.loads(dbe_p.read_text(encoding="utf-8"))

    sdcp_off = int(dbe["raster"]["cells_by_sid"]["off"]["5"])
    cover = dbe["ledger"]["sdcp_cover"]["off"]
    cover_sum = sum(int(v) for v in cover.values())
    nosdcp = dbe["raster"]["cells_by_sid"]["off_nosdcp"]
    sbe_off = sbe["raster"]["cells_by_sid"]["off"]

    vgcf_nosdcp = int(nosdcp["3"])
    se_nosdcp = int(nosdcp["6"])
    stretch = dbe["ledger"]["sdcp_stretch"]["off"]
    via = dbe["ledger"]["sdcp_via"]["off"]
    jc_dbe = dbe["junction_census"]["census"]
    jc_sbe = sbe["junction_census"]["census"]

    # Porosity denominator check (Doc 1 §3-3)
    um_box = float(dbe["inputs"]["metrics"]["um_box_um"])
    thick = float(dbe["inputs"]["metrics"]["thickness_um"])
    por_sbe = float(sbe["inputs"]["metrics"]["porosity_settled_pct"])
    por_dbe = float(dbe["inputs"]["metrics"]["porosity_settled_pct"])
    por_arm2 = 8.599  # reported in 20261127-0436_rint2-r-merge1-exp12-and-bed2-pass.md §3
    v_vgcf = float(dbe["inputs"]["metrics"]["vol_um3"]["VGCF"])
    v_ptfe_sbe = float(sbe["inputs"]["metrics"]["vol_um3"]["PTFE"])
    v_ptfe_dbe = float(dbe["inputs"]["metrics"]["vol_um3"]["PTFE"])
    v_sdcp_dbe = float(dbe["inputs"]["metrics"]["vol_um3"]["SDCP"])

    # Physical bed volume: WIDTH = 0.92, lateral_box = 50.0 um -> 50^2 * thickness
    # (mpm3d_compaction.py L1948, L1950, L2028, L3063, L3261; cbd_contacts_per_am.py L25-26)
    v_box_wrong = um_box * um_box * thick
    v_bed_true = 50.0 * 50.0 * thick
    dv_arm2_vs_dbe = v_sdcp_dbe + v_vgcf * 0.00531
    dv_sbe_vs_dbe = (v_ptfe_dbe + v_sdcp_dbe) - v_ptfe_sbe  # 893.26 um3

    por_check = {
        "um_box_um": um_box,
        "thickness_um": thick,
        "box_hi_xy_um": dbe["raster"]["box_hi_um"][:2],
        "V_wrong_um_box_sq_x_thick_um3": round(v_box_wrong, 2),
        "V_true_50x50xthick_um3": round(v_bed_true, 2),
        "ratio_V_wrong_over_V_true": round(v_box_wrong / v_bed_true, 6),
        "obs_arm2_minus_dbe_pp": round(por_arm2 - por_dbe, 4),
        "obs_sbe_minus_dbe_pp": round(por_sbe - por_dbe, 4),
        "wrong_denom": {
            "sdcp_pct": round(100.0 * v_sdcp_dbe / v_box_wrong, 4),
            "arm2_vgcf_delta_pct": round(100.0 * (v_vgcf * 0.00531) / v_box_wrong, 4),
            "arm2_minus_dbe_pred_pp": round(100.0 * dv_arm2_vs_dbe / v_box_wrong, 4),
            "arm2_minus_dbe_residual_pp": round((por_arm2 - por_dbe) - 100.0 * dv_arm2_vs_dbe / v_box_wrong, 4),
            "sbe_minus_dbe_pred_pp": round(100.0 * dv_sbe_vs_dbe / v_box_wrong, 4),
            "sbe_minus_dbe_residual_pp": round((por_sbe - por_dbe) - 100.0 * dv_sbe_vs_dbe / v_box_wrong, 4),
        },
        "true_denom_50x50x72p534": {
            "sdcp_pct": round(100.0 * v_sdcp_dbe / v_bed_true, 4),
            "arm2_vgcf_delta_pct": round(100.0 * (v_vgcf * 0.00531) / v_bed_true, 4),
            "arm2_minus_dbe_pred_pp": round(100.0 * dv_arm2_vs_dbe / v_bed_true, 4),
            "arm2_minus_dbe_residual_pp": round((por_arm2 - por_dbe) - 100.0 * dv_arm2_vs_dbe / v_bed_true, 4),
            "sbe_minus_dbe_pred_pp": round(100.0 * dv_sbe_vs_dbe / v_bed_true, 4),
            "sbe_minus_dbe_residual_pp": round((por_sbe - por_dbe) - 100.0 * dv_sbe_vs_dbe / v_bed_true, 4),
        },
    }

    return {
        "dbe_sdcp_cells_off": sdcp_off,
        "dbe_sdcp_cover_off": {
            "counts": cover,
            "sum": cover_sum,
            "sum_matches_sdcp_cells": cover_sum == sdcp_off,
            "pct_of_sdcp": {k: round(100.0 * int(v) / sdcp_off, 4) for k, v in cover.items()},
            "se_plus_void_cells": int(cover["6"]) + int(cover["0"]),
            "se_plus_void_pct": round(100.0 * (int(cover["6"]) + int(cover["0"])) / sdcp_off, 4),
            "vgcf_share_of_nosdcp_vgcf_pct": round(100.0 * int(cover["3"]) / vgcf_nosdcp, 4),
            "se_share_of_nosdcp_se_pct": round(100.0 * int(cover["6"]) / se_nosdcp, 4),
        },
        "dbe_sdcp_stretch_off": {
            "n_runs": stretch["n_runs"],
            "cells_total": stretch["cells_total"],
            "fibres_affected": stretch["fibres_affected"],
            "n_vgcf_fibres": jc_dbe["n_vgcf_fibres"],
            "fibres_affected_pct": round(100.0 * stretch["fibres_affected"] / jc_dbe["n_vgcf_fibres"], 4),
            "axial_3_5_faces": stretch["axial_3_5_faces"],
        },
        "dbe_sdcp_via_off": {
            "n_bridging": via["n_bridging"],
            "n_fid_pairs": via["n_fid_pairs"],
        },
        "junction_census": {
            "dbe_unrealized": jc_dbe["n_unrealized_by_reason"],
            "dbe_port_relation": jc_dbe["port_relation"],
            "sbe_port_relation": jc_sbe["port_relation"],
        },
        "crossing_cells_off_sid3": {
            "sbe": sbe["ledger"]["crossing_cells"]["off_sid3"],
            "dbe": dbe["ledger"]["crossing_cells"]["off_sid3"],
        },
        "ionic_face_alpha": {
            "sbe_by_class": sbe["ledger"]["alpha"]["faces"]["ionic"]["by_class"],
            "dbe_by_class": dbe["ledger"]["alpha"]["faces"]["ionic"]["by_class"],
            "sbe_capsule_vol_ratio": round(float(sbe["ledger"]["capsule"]["volume_ratio"]), 6),
            "dbe_capsule_vol_ratio": round(float(dbe["ledger"]["capsule"]["volume_ratio"]), 6),
            "sbe_off_grid_ptfe_point_cells": sbe["ledger"]["alpha"]["off_grid_ptfe_point_cells"],
            "dbe_off_grid_ptfe_point_cells": dbe["ledger"]["alpha"]["off_grid_ptfe_point_cells"],
        },
        "sbe_off_minus_dbe_off_nosdcp": {
            k: int(sbe_off[k]) - int(nosdcp[k]) for k in sorted(sbe_off.keys())
        },
        "porosity_denominator_audit": por_check,
    }


def audit_q2_q3_code_contracts():
    def read_lines(rel):
        return (REPO / rel).read_text(encoding="utf-8").splitlines()

    cj = read_lines("scripts/carbon_junction.py")
    s3 = read_lines("scripts/step3_sigma.py")
    pfa = read_lines("scripts/ptfe_face_alpha.py")
    rc = read_lines("scripts/run_contract.py")
    mp = read_lines("scripts/mpm_webapp_payload.py")
    ma = read_lines("scripts/rint2_middle_arm.py")

    def find_hits(lines, pat):
        return [(i, ln.strip()) for i, ln in enumerate(lines, 1) if pat in ln]

    # Exact hand-solvable CjuncAssembler DOF-index counterexample:
    # 1D-like 4 conducting cells (lin = 0,1,2,3) in cond C-order:
    #   cell 0 (bot), cell 1 (crossing of fibre A & B -> primary dof 1 + extra dof 4),
    #   cell 2 (top), cell 3 (floating island, disconnected from plates).
    # Case 1 (no floating island: cells 0,1,2 -> int(cond.sum()) = 3):
    #   n_cells = 3, n_extra = 1 -> n_total = 4 -> all 4 plate-reachable -> len(phi_dof) = 4 != 3!
    #   Result: P[cond] = phi raises ValueError("NumPy boolean array indexing assignment cannot assign 4 input values to the 3 output values").
    # Case 2 (with 1 floating island: cells 0,1,2,3 -> int(cond.sum()) = 4):
    #   n_cells = 4, n_extra = 1 (crossing at cell 1 -> dof 4), dof 3 (cell 3) is floating and pruned -> kept = [0,1,2,4], n_kept = 4 == int(cond.sum())!
    #   If a reader blindly assigns P[cond] = phi_dof (C-order), phi_dof[3] (= fibre B at cell 1!) is silently written into cell 3 (the floating island)!
    dof_counterexample = {
        "case1_crossing_no_floating": {
            "cond_cells_lin": [0, 1, 2],
            "n_cond_cells": 3,
            "extra_membership_dofs": [{"dof": 3, "cell_lin": 1, "fibre": "B"}],
            "n_kept_dofs": 4,
            "P_cond_eq_phi_fails_with_shape_mismatch": True,
        },
        "case2_crossing_plus_1_floating": {
            "cond_cells_lin": [0, 1, 2, 3],
            "n_cond_cells": 4,
            "extra_membership_dofs": [{"dof": 4, "cell_lin": 1, "fibre": "B"}],
            "pruned_floating_dofs": [3],
            "kept_dof_to_cell_lin": [0, 1, 2, 1],
            "n_kept_dofs": 4,
            "len_matches_cond_sum_accidentally": True,
            "naive_cond_c_order_maps_dof3_to_cell": 3,
            "true_cell_of_dof3": 1,
            "silent_spatial_corruption": True,
        },
    }

    return {
        "cjunc_return_field_refusal": find_hits(cj, "if return_field:"),
        "cjunc_return_field_msg": cj[2334].strip() if len(cj) >= 2335 else "",
        "step3_p_cond_eq_phi": find_hits(s3, "P[cond] = phi"),
        "step3_out_cjunc_export": [s3[i - 1].strip() for i in range(2421, 2425)],
        "cjunc_sys_keys_line": [cj[i - 1].strip() for i in range(2816, 2820)],
        "step3_fa_refuse_calls": find_hits(s3, "_fa_refuse("),
        "run_contract_lean_gate": [rc[i - 1].strip() for i in range(1274, 1280)],
        "ptfe_face_alpha_field_gate": [pfa[i - 1].strip() for i in range(850, 856)],
        "payload_cjunc_return_field_false": [mp[i - 1].strip() for i in range(2541, 2546)],
        "middle_arm_check_mono_args": [ma[i - 1].strip() for i in range(973, 979)],
        "middle_arm_sv_cf_off": [ma[i - 1].strip() for i in range(62, 68)],
        "dof_counterexample": dof_counterexample,
    }


def counterexample_q9a_monotonicity_and_residual_band():
    # Part 1: Passive 4-node network verifying Rayleigh monotonicity f(I2) >= f(I0)
    # Nodes: 0 (col0,z0), 1 (col0,z1), 2 (col1,z0), 3 (col1,z1)
    # Bottom plate couples to 0, 2 (gb=1); top plate couples to 1, 3 (gt=1)
    # Edges: (0,1, G=1) open; (2,3, G=alpha) blocked in I0 (alpha=0) -> open in I2 (alpha=1)
    phi0, Ib0, It0, Pi0, Pb0, Pt0 = solve_network(4, [(0, 1, 1)], [(0, 1), (2, 1)], [(1, 1), (3, 1)])
    phi2, Ib2, It2, Pi2, Pb2, Pt2 = solve_network(4, [(0, 1, 1), (2, 3, 1)], [(0, 1), (2, 1)], [(1, 1), (3, 1)])

    # Part 2: Ill-conditioned passive 2-node chain demonstrating residual != conductance relative error
    # Chain: bot(phi=1) --[gb=1e6]--> node 0 --[G01=1]--> node 1 --[gt=1e6]--> top(phi=0)
    # Exact solution: I_exact = 1 / (1e-6 + 1 + 1e-6) = 10^6 / (10^6 + 2) ~ 0.999998
    # L = [[1e6 + 1, -1], [-1, 1e6 + 1]], b = [1e6, 0]
    # Perturb phi_0 by eps = 5e-7 downward (keep phi_1 exact):
    #   r_0 = (1e6 + 1)*(-eps) = -0.5000005, r_1 = +eps = 5e-7
    #   ||r||_2 / ||b||_2 = 5.000005e-7
    #   Meanwhile I_bot(phi_approx) = 1e6 * (1 - (phi_0 - eps)) = I_exact + 0.5 -> relative error in I_bot is 50.0%!!
    #   Even though ||r||_2 / ||b||_2 = 5e-7 (a 1,000,000x amplification of residual into plate current!).
    G_big = Fraction(10**6)
    phi_ex, Ib_ex, It_ex, *_ = solve_network(2, [(0, 1, 1)], [(0, G_big)], [(1, G_big)])
    eps = Fraction(5, 10**7)  # 5e-7
    phi_ap = [phi_ex[0] - eps, phi_ex[1]]
    # r = b - L * phi_ap
    r0 = G_big - ((G_big + 1) * phi_ap[0] - phi_ap[1])
    r1 = Fraction(0) - (-phi_ap[0] + (G_big + 1) * phi_ap[1])
    rel_resid = math.sqrt(float(r0 * r0 + r1 * r1)) / float(G_big)
    Ib_ap = G_big * (Fraction(1) - phi_ap[0])
    It_ap = G_big * phi_ap[1]
    rel_err_Ibot = abs(float(Ib_ap - Ib_ex)) / float(Ib_ex)
    imbalance = abs(float(Ib_ap - It_ap)) / (0.5 * abs(float(Ib_ap + It_ap)))

    return {
        "rayleigh_monotonicity_exact": {
            "I_bot_I0_exact": str(Ib0),
            "I_bot_I2_exact": str(Ib2),
            "I_bot_I0_float": float(Ib0),
            "I_bot_I2_float": float(Ib2),
            "monotone_I2_ge_I0": Ib2 >= Ib0,
            "I_top_matches_I_bot": (Ib0 == It0) and (Ib2 == It2),
        },
        "naive_residual_band_counterexample": {
            "G_plate": int(G_big),
            "G_neck": 1,
            "phi_exact": [str(x) for x in phi_ex],
            "I_exact": float(Ib_ex),
            "perturbation_eps": float(eps),
            "rel_residual_l2": rel_resid,
            "I_bot_approx": float(Ib_ap),
            "I_top_approx": float(It_ap),
            "rel_err_I_bot": rel_err_Ibot,
            "amplification_err_over_resid": rel_err_Ibot / rel_resid,
            "plate_imbalance": imbalance,
        },
    }


def counterexample_q9b_z_plane_conservation():
    # 2 columns (x=0,1) x 4 z-layers (k=0,1,2,3):
    # Col x=0: conducting at k=0,1,2,3 -> node ids 0,1,2,3; p2-occupied-surface-first bot at k=0 (node 0), top at k=3 (node 3)
    # Col x=1: void at k=0, conducting at k=1,2,3 -> node ids 4,5,6; p2-occupied-surface-first bot at k=1 (node 4), top at k=3 (node 6)
    node_z = {0: 0, 1: 1, 2: 2, 3: 3, 4: 1, 5: 2, 6: 3}
    # Part A: Pure voxel faces (G=1), no junction edges; gb=2, gt=2
    face_edges = [(0, 1, 1), (1, 2, 1), (2, 3, 1), (4, 5, 1), (5, 6, 1)]
    bot = [(0, 2), (4, 2)]  # k_bot = {0, 1}
    top = [(3, 2), (6, 2)]  # k_top = {3, 3}

    def eval_planes(edges_list, junc_indices=()):
        phi, Ib, It, Pi, Pb, Pt = solve_network(7, edges_list, bot, top)
        planes = {}
        for k in range(3):  # cut plane z = k + 0.5
            I_face_only = Fraction(0)
            I_all_edges = Fraction(0)
            for idx, (u, v, g) in enumerate(edges_list):
                zu, zv = node_z[u], node_z[v]
                if min(zu, zv) <= k < max(zu, zv):
                    sgn = 1 if zv > zu else -1
                    cur = Fraction(sgn) * Fraction(g) * (phi[u] - phi[v])
                    I_all_edges += cur
                    if idx not in junc_indices:
                        I_face_only += cur
            I_bot_above = sum(Fraction(gb) * (Fraction(1) - phi[u]) for u, gb in bot if node_z[u] > k)
            I_top_below = sum(Fraction(gt) * phi[u] for u, gt in top if node_z[u] <= k)
            I_gen = I_all_edges + I_bot_above - I_top_below
            planes[f"z={k+0.5}"] = {
                "I_face_only": str(I_face_only),
                "I_all_edges": str(I_all_edges),
                "I_all_edges_eq_I_bot": (I_all_edges == Ib),
                "I_face_only_eq_I_bot": (I_face_only == Ib),
                "I_generalized_kirchhoff": str(I_gen),
                "I_generalized_eq_I_bot": (I_gen == Ib),
            }
        return {
            "I_bot": str(Ib),
            "I_top": str(It),
            "energy_identity_exact": (Pi + Pb + Pt == Ib),
            "planes": planes,
        }

    part_a = eval_planes(face_edges, junc_indices=())
    # Part B: Add a multi-layer-jumping vv_junction edge from node 0 (x=0, k=0) to node 5 (x=1, k=2) with G_j = 1
    edges_with_junc = face_edges + [(0, 5, 1)]
    part_b = eval_planes(edges_with_junc, junc_indices=(len(face_edges),))
    return {
        "part_a_nonplanar_plate_contacts": part_a,
        "part_b_with_2layer_jumping_vv_junction": part_b,
    }


def counterexample_q9c_common_p998():
    # N = 1000 conducting cells per bed, normalized so mean(J/<J>) = 1.0 exactly
    N = 1000
    # Bed A: 3 hot cells (0.3%) at 100.0, remaining 997 cells at (1000 - 300)/997
    bg_a = (N - 3 * 100.0) / 997.0
    bed_a = sorted([bg_a] * 997 + [100.0] * 3)
    # Bed B: 500 cells at 0.5, 500 cells at 1.5 (3x real spatial contrast, mean = 1.0)
    bed_b = sorted([0.5] * 500 + [1.5] * 500)

    def percentile_linear(xs, q):
        pos = (len(xs) - 1) * (q / 100.0)
        lo = int(math.floor(pos))
        hi = int(math.ceil(pos))
        frac = pos - lo
        return xs[lo] * (1.0 - frac) + xs[hi] * frac

    p998_a = percentile_linear(bed_a, 99.8)
    p998_b = percentile_linear(bed_b, 99.8)
    ceiling = max(p998_a, p998_b)
    lin_lo, lin_hi = 0.5 / ceiling, 1.5 / ceiling
    # Log10 colorbar over [0.1, ceiling]
    log_min, log_max = math.log10(0.1), math.log10(ceiling)
    log_lo = (math.log10(0.5) - log_min) / (log_max - log_min)
    log_hi = (math.log10(1.5) - log_min) / (log_max - log_min)
    return {
        "N_cells_per_bed": N,
        "bed_a_mean": round(sum(bed_a) / N, 12),
        "bed_b_mean": round(sum(bed_b) / N, 12),
        "bed_a_p99_8": round(p998_a, 6),
        "bed_b_p99_8": round(p998_b, 6),
        "common_ceiling_max_p99_8": round(ceiling, 6),
        "bed_b_linear_colorbar_range": [round(lin_lo, 6), round(lin_hi, 6)],
        "bed_b_linear_colorbar_span_pct": round(100.0 * (lin_hi - lin_lo), 4),
        "bed_b_log10_colorbar_span_pct_over_0p1_to_ceiling": round(100.0 * (log_hi - log_lo), 4),
    }


def audit_q6_anchor():
    sigma_eis = 0.137e-3  # S/cm
    f_old = 0.18395
    s0_old = sigma_eis / f_old
    k_old = s0_old / 3.0e-3
    s_sdcp_old = k_old * 1.0e-3
    return {
        "sigma_eis_S_cm": sigma_eis,
        "f_SBE_old": f_old,
        "sigma_0_eff_old_exact_S_cm": round(s0_old, 9),
        "sigma_0_eff_old_3sig_S_cm": 7.45e-4,
        "scale_k_old": round(k_old, 6),
        "sigma_sdcp_ion_old_exact_S_cm": round(s_sdcp_old, 9),
        "sigma_sdcp_ion_old_3sig_S_cm": 2.48e-4,
        "option_b_drift_formula": "sigma_SBE_option_b = 0.137 * (f_SBE_new / 0.18395) mS/cm",
    }


def main():
    summary = {
        "review_id": "RINT2-PV3-1129",
        "q1_s0_and_porosity": audit_q1_s0_and_porosity(),
        "q2_q3_code_contracts": audit_q2_q3_code_contracts(),
        "q6_anchor": audit_q6_anchor(),
        "q9a_monotonicity_and_residual_band": counterexample_q9a_monotonicity_and_residual_band(),
        "q9b_z_plane_conservation": counterexample_q9b_z_plane_conservation(),
        "q9c_common_p998": counterexample_q9c_common_p998(),
    }
    out_json = OUT_DIR / "verification_summary.json"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Compact human-readable stdout
    print("=== RINT2-PV3-1129 INDEPENDENT VERIFICATION SUMMARY ===")
    q1 = summary["q1_s0_and_porosity"]
    print(f"[Q1] DBE SDCP off cells = {q1['dbe_sdcp_cells_off']} (cover sum match = {q1['dbe_sdcp_cover_off']['sum_matches_sdcp_cells']})")
    print(f"     sdcp_cover pct = {q1['dbe_sdcp_cover_off']['pct_of_sdcp']}")
    print(f"     VGCF share of nosdcp = {q1['dbe_sdcp_cover_off']['vgcf_share_of_nosdcp_vgcf_pct']}%, SE share = {q1['dbe_sdcp_cover_off']['se_share_of_nosdcp_se_pct']}%")
    print(f"     stretch = {q1['dbe_sdcp_stretch_off']}")
    print(f"     via = {q1['dbe_sdcp_via_off']}")
    print(f"     crossing_cells off_sid3: SBE={q1['crossing_cells_off_sid3']['sbe']}, DBE={q1['crossing_cells_off_sid3']['dbe']}")
    pc = q1["porosity_denominator_audit"]
    print(f"[P1-03] Porosity denominator audit:")
    print(f"     Wrong denom (um_box^2*thick = {pc['V_wrong_um_box_sq_x_thick_um3']} um3): {pc['wrong_denom']}")
    print(f"     True  denom (50^2*thick     = {pc['V_true_50x50xthick_um3']} um3): {pc['true_denom_50x50x72p534']}")

    q23 = summary["q2_q3_code_contracts"]
    print(f"[P1-01] cjunc return_field refusal: {q23['cjunc_return_field_refusal']} -> {q23['cjunc_return_field_msg']}")
    print(f"     step3 P[cond]=phi: {q23['step3_p_cond_eq_phi']}")
    print(f"     _fa_refuse calls: {q23['step3_fa_refuse_calls']}")
    print(f"     DOF counterexample case1 mismatch={q23['dof_counterexample']['case1_crossing_no_floating']['P_cond_eq_phi_fails_with_shape_mismatch']}, case2 silent_corruption={q23['dof_counterexample']['case2_crossing_plus_1_floating']['silent_spatial_corruption']}")

    q9a = summary["q9a_monotonicity_and_residual_band"]
    print(f"[Q9a/P2-01] Rayleigh exact: I0={q9a['rayleigh_monotonicity_exact']['I_bot_I0_exact']} <= I2={q9a['rayleigh_monotonicity_exact']['I_bot_I2_exact']} ({q9a['rayleigh_monotonicity_exact']['monotone_I2_ge_I0']})")
    rb = q9a["naive_residual_band_counterexample"]
    print(f"     Naive residual band trap: rel_resid={rb['rel_residual_l2']:.3e}, rel_err_I_bot={rb['rel_err_I_bot']:.4f} (amplification={rb['amplification_err_over_resid']:.1f}x)")

    q9b = summary["q9b_z_plane_conservation"]
    print(f"[Q9b/P1-02] Non-planar plate contact (Part A): I_bot={q9b['part_a_nonplanar_plate_contacts']['I_bot']}")
    for k, v in q9b["part_a_nonplanar_plate_contacts"]["planes"].items():
        print(f"     {k}: I_all={v['I_all_edges']} (==I_bot? {v['I_all_edges_eq_I_bot']}), I_gen={v['I_generalized_kirchhoff']} (==I_bot? {v['I_generalized_eq_I_bot']})")
    print(f"     With 2-layer-jumping vv_junction (Part B): I_bot={q9b['part_b_with_2layer_jumping_vv_junction']['I_bot']}")
    for k, v in q9b["part_b_with_2layer_jumping_vv_junction"]["planes"].items():
        print(f"     {k}: I_face_only={v['I_face_only']} (==I_bot? {v['I_face_only_eq_I_bot']}), I_all={v['I_all_edges']} (==I_bot? {v['I_all_edges_eq_I_bot']}), I_gen={v['I_generalized_kirchhoff']} (==I_bot? {v['I_generalized_eq_I_bot']})")

    q9c = summary["q9c_common_p998"]
    print(f"[Q9c/P2-03] Common p99.8 ceiling={q9c['common_ceiling_max_p99_8']}: Bed B linear span={q9c['bed_b_linear_colorbar_span_pct']}% vs log10 span={q9c['bed_b_log10_colorbar_span_pct_over_0p1_to_ceiling']}%")
    print("WROTE:", out_json.name)


if __name__ == "__main__":
    main()
