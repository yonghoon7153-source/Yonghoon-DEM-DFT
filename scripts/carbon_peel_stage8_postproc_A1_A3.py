#!/usr/bin/env python3
"""
Stage 8 Zero-Run Post-Processing Engine (A1 + A2 + A3) — v3 (Claude N-P1-1..2 / N-P2-1..2 / P1-S8-4 Fixed):
  A1 (MUST): Causal energy comparison of G_DEM and G_grip against:
             - JKR force-controlled pull-off work U_fl = 0.4413 * W * pi * a0^2 (PRIMARY baseline; matches LAMMPS jkr B2 W_sep/W_fc = 1.0000)
             - JKR fixed-grip pull-off work U_fg = 0.6367 * W * pi * a0^2 (secondary reference; ratio = 0.6931)
             - Dupre real-contact work (sum W_ij * pi * a_ij^2 / A_app, using exact dR = delta * Reff)
             - BPM bond-breakage elastic estimate (when bond_break_stats present; explicitly flagged if absent)
             - Unattributed residual ("미분해 잔여": G_DEM - G_JKR_fl_ref - G_BPM) & bulk/elastic residual (G_grip - G_DEM).
  A2 (HIGH, 1-panel compact):
             VGCF fiber orientation tensor A_zz (noting generator contribution),
             contact fabric tensor deviator F'_zz & force-chain stats on BOTH peak-loaded (pairs_peak_comp)
             and unloaded equilibrium (pairs_step0) states (explicit missing_peak_dump flag if absent).
  A3 (HIGH, STRICT 3-HAZARD LOCK):
             (1) 3D voxel inscribed pore diameter stats & transport tortuosity tau2 = eps / (D_eff/D0)
                 [P1-S8-3: transport tau2, NOT geometric tortuosity; P2-S8-6: NO z-wrap in x/y;
                  N-P1-2: percolating-component-only solve + strict NaN/singularity error;
                  LOCK: geometric_pore_channel_only — NEVER claim as Li deposition path, Sandoval 2025]
             (2) Bulk + Holm series contact network vs voxel continuum reference (grid/alignment sensitive; NOT an upper bound)
                 [P1-S8-4: series bulk + Holm resistance, no upper-bound claim; P2-S8-7: no arbitrary CNF x2 factor;
                  N-P1-2: percolating-component-only solve + strict NaN/singularity error;
                  LOCK: dimensionless Mold/Pouch relative ratio ONLY — NEVER absolute S/cm]
             (3) 3D pore-diameter distribution shift ONLY [LOCK: NEVER compute Coble creep rate, Park 2025].

Matches locked preregistration (v3):
  docs/reviews/dft_carbon_peel_stage8_followup_20261201/stage8_followup_preregistration.md
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import warnings
from pathlib import Path
from typing import Any

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import LinearOperator, MatrixRankWarning, cg, spsolve

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carbon_peel_stage1_run as s1
import carbon_peel_stage2_run as s2


# ---------------------------------------------------------------------------
# LAMMPS dump readers
# ---------------------------------------------------------------------------
def read_atoms_dump_first(path: Path) -> tuple[tuple[float, float, float, float, float, float], np.ndarray]:
    lines = path.read_text(encoding="utf-8").splitlines()
    idx = 0
    n_lines = len(lines)
    while idx < n_lines and not lines[idx].startswith("ITEM: NUMBER OF ATOMS"):
        idx += 1
    n_atoms = int(lines[idx + 1].strip())
    idx += 2
    while idx < n_lines and not lines[idx].startswith("ITEM: BOX BOUNDS"):
        idx += 1
    bx = [float(v) for v in lines[idx + 1].split()[:2]]
    by = [float(v) for v in lines[idx + 2].split()[:2]]
    bz = [float(v) for v in lines[idx + 3].split()[:2]]
    idx += 4
    while idx < n_lines and not lines[idx].startswith("ITEM: ATOMS"):
        idx += 1
    header = lines[idx].split()[2:]
    col = {name: i for i, name in enumerate(header)}
    idx += 1
    arr = np.zeros((n_atoms, 6), dtype=np.float64)
    for k in range(n_atoms):
        p = lines[idx + k].split()
        arr[k, 0] = float(p[col["id"]])
        arr[k, 1] = float(p[col["type"]])
        arr[k, 2] = float(p[col["x"]])
        arr[k, 3] = float(p[col["y"]])
        arr[k, 4] = float(p[col["z"]])
        arr[k, 5] = float(p[col["radius"]]) if "radius" in col else s1.RADII_BY_TYPE[int(p[col["type"]])]
    return (bx[0], bx[1], by[0], by[1], bz[0], bz[1]), arr


def read_pairs_dump_first(path: Path) -> list[tuple[int, int, int, int, float, float]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    idx = 0
    n_lines = len(lines)
    pairs: list[tuple[int, int, int, int, float, float]] = []
    while idx < n_lines:
        if lines[idx].startswith("ITEM: ENTRIES"):
            idx += 1
            while idx < n_lines and not lines[idx].startswith("ITEM:"):
                p = lines[idx].split()
                idx += 1
                if len(p) < 7:
                    continue
                force = float(p[6])
                if abs(force) <= 1e-12:
                    continue
                pairs.append((int(p[1]), int(p[2]), int(p[3]), int(p[4]), float(p[5]), force))
            break
        idx += 1
    return pairs


# ---------------------------------------------------------------------------
# A1: Exact JKR Pull-Off Work (P1-S8-1) & Causal Energy Comparison
# ---------------------------------------------------------------------------
def _jkr_work_antideriv(x: float) -> float:
    """
    Exact dimensionless JKR pull-off work antiderivative in units of (W * pi * a0^2):
      a0 = (9*pi*W*R*^2 / (2*E*))^(1/3)
      F(x) = 6*pi*W*R* * (x^3 - x^(3/2))  [tensile < 0 on x < 1]
      delta(x) = (a0^2 / R*) * (x^2 - (2/3)*x^(1/2))
      d(delta)/dx = (a0^2 / R*) * (2*x - (1/3)*x^(-1/2))
      Integrand = (-F / (W*pi*a0^2)) * (d(delta)/dx) * (R*/a0^2)
                = 6 * (x^(3/2) - x^3) * (2*x - (1/3)*x^(-1/2))
                = 12*x^(5/2) - 2*x - 12*x^4 + 2*x^(5/2)
                = 14*x^(5/2) - 2*x - 12*x^4
    Antiderivative = 4*x^(7/2) - x^2 - (12/5)*x^5
    """
    return 4.0 * (x ** 3.5) - (x ** 2) - 2.4 * (x ** 5)


def jkr_force_controlled_pulloff_work_J(Reff_um: float, E_star_kPa: float, W_Jm2: float) -> float:
    """Exact JKR pull-off work to force-controlled instability x_fl = 4^(-1/3) = 0.629961 (coeff = 0.44127)."""
    R_m = Reff_um * 1e-6
    E_Pa = E_star_kPa * 1e3
    a0_m = (9.0 * math.pi * W_Jm2 * (R_m ** 2) / (2.0 * E_Pa)) ** (1.0 / 3.0)
    x_fl = 4.0 ** (-1.0 / 3.0)
    dimless = _jkr_work_antideriv(1.0) - _jkr_work_antideriv(x_fl)
    return dimless * W_Jm2 * math.pi * (a0_m ** 2)


def jkr_exact_pulloff_work_J(Reff_um: float, E_star_kPa: float, W_Jm2: float) -> float:
    """Exact JKR pull-off work to fixed-grip instability x_fg = (1/6)^(2/3) = 0.302853 (coeff = 0.63668)."""
    R_m = Reff_um * 1e-6
    E_Pa = E_star_kPa * 1e3
    a0_m = (9.0 * math.pi * W_Jm2 * (R_m ** 2) / (2.0 * E_Pa)) ** (1.0 / 3.0)
    x_fg = (1.0 / 6.0) ** (2.0 / 3.0)
    dimless = _jkr_work_antideriv(1.0) - _jkr_work_antideriv(x_fg)
    return dimless * W_Jm2 * math.pi * (a0_m ** 2)


def compute_A1_energy_decomposition(
    case_rec: dict[str, Any],
    atoms_step0: np.ndarray,
    pairs_step0: list[tuple[int, int, int, int, float, float]],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    A_app_um2: float,
    W_cc: float = 0.332,
    W_agc: float = 0.493,
) -> dict[str, Any]:
    id_to_idx = {int(atoms_step0[k, 0]): k for k in range(len(atoms_step0))}
    rad_map = {int(atoms_step0[k, 0]): float(atoms_step0[k, 5]) for k in range(len(atoms_step0))}
    z_map = {int(atoms_step0[k, 0]): float(atoms_step0[k, 4]) for k in range(len(atoms_step0))}

    z_cnf_max = float(np.max(atoms_step0[atoms_step0[:, 1] == 1, 4])) if np.any(atoms_step0[:, 1] == 1) else 0.0
    z_band_lo = z_cnf_max - 0.15
    z_band_hi = z_cnf_max + 0.35

    # Match LAMMPS deck pair table exactly: (3,3) Ag-Ag uses W_cc baseline (0.332) per Stage 1-7 pair table
    w_lookup = {
        (1, 1): W_cc, (1, 2): W_cc, (2, 2): W_cc,
        (1, 3): W_agc, (2, 3): W_agc, (3, 3): W_cc,
    }
    area_inter = 0.0
    G_dupre_inter = 0.0
    G_jkr_fl_inter = 0.0
    G_jkr_fg_inter = 0.0
    area_band = 0.0
    G_dupre_band = 0.0
    G_jkr_fl_band = 0.0
    G_jkr_fg_band = 0.0
    n_inter = 0
    A_app_m2 = A_app_um2 * 1e-12

    for a1, a2, t1, t2, dist, _fn in pairs_step0:
        if a1 not in id_to_idx or a2 not in id_to_idx:
            continue
        kpair = (min(t1, t2), max(t1, t2))
        r1, r2 = rad_map[a1], rad_map[a2]
        Reff = (r1 * r2) / (r1 + r2)
        delta = (r1 + r2) - dist
        _, _, _, gamma, Emix = ptbl[kpair]
        # P1-S8-0 FIX: LAMMPS dR = delta * Reff (um^2), NOT raw delta!
        ac = s1.jkr_contact_radius_lammps(Reff, Emix, gamma, delta * Reff)
        a_pair = math.pi * ac * ac  # um^2
        w_pair = w_lookup[kpair]    # J/m^2
        u_fl_J = jkr_force_controlled_pulloff_work_J(Reff, Emix, w_pair)
        u_fg_J = jkr_exact_pulloff_work_J(Reff, Emix, w_pair)
        if kpair[0] == 1 and kpair[1] in (2, 3):
            n_inter += 1
            area_inter += a_pair
            G_dupre_inter += w_pair * a_pair / A_app_um2
            G_jkr_fl_inter += u_fl_J / A_app_m2
            G_jkr_fg_inter += u_fg_J / A_app_m2
        z_mid = 0.5 * (z_map[a1] + z_map[a2])
        if z_band_lo <= z_mid <= z_band_hi and abs(z_map[a1] - z_map[a2]) > 0.01:
            area_band += a_pair
            G_dupre_band += w_pair * a_pair / A_app_um2
            G_jkr_fl_band += u_fl_J / A_app_m2
            G_jkr_fg_band += u_fg_J / A_app_m2

    G_dem = float(case_rec["G_dem_J_m2"])
    G_grip = float(case_rec.get("G_dem_grip_J_m2", G_dem))
    sigma_max = case_rec.get("sigma_max_MPa")
    frac_up = case_rec.get("frac_agc_moved_up")
    bbs = case_rec.get("bond_break_stats")
    if bbs is None:
        G_bpm_est = None
        bpm_val = 0.0
        bpm_status = "not_provided"
    else:
        brk_peel = int(bbs["nbonds_broken_peel"])
        # Stage 7 bond_type 3 (CB neck): 0.5 * Fcr^2 / Kr = 0.0833 fJ per broken bond (estimate, not upper bound for binder)
        e_bond_J = 0.5 * (120.0 ** 2) / 8.64e4 * 1e-15
        bpm_val = (brk_peel * e_bond_J) / A_app_m2
        G_bpm_est = round(bpm_val * 1e3, 4)
        bpm_status = "cb3_elastic_estimate"

    # P2-S8-2 & P3 FIX: do NOT silently default missing break_location to 'interface'
    raw_brk = case_rec.get("break_location")
    brk_missing = raw_brk is None or str(raw_brk).strip() == ""
    brk_loc = "missing_break_location" if brk_missing else str(raw_brk)
    use_band = "intralayer" in brk_loc.lower()
    G_jkr_ref_fg = G_jkr_fg_band if use_band else G_jkr_fg_inter
    G_jkr_ref_fl = G_jkr_fl_band if use_band else G_jkr_fl_inter

    # WAD07-R01 FIX: propagate invalid peel / flyer-grip artifact directly inside production A1 function
    explicit_invalid = (case_rec.get("peel_valid") is False) or bool(case_rec.get("invalid_reason"))
    nonpositive_peel = (
        (not math.isfinite(G_dem)) or G_dem <= 0.0
        or (not math.isfinite(G_grip)) or G_grip <= 0.0
        or (sigma_max is not None and (not math.isfinite(float(sigma_max)) or float(sigma_max) <= 0.0))
    )
    flyer_artifact = (
        nonpositive_peel
        and frac_up is not None
        and math.isfinite(float(frac_up))
        and float(frac_up) < 0.01
    )
    peel_invalid = explicit_invalid or nonpositive_peel
    if peel_invalid:
        inv_reason = (
            str(case_rec["invalid_reason"])
            if case_rec.get("invalid_reason")
            else ("INVALID_GRIP_FLYER_ARTIFACT" if flyer_artifact else "INVALID_NONPOSITIVE_PEEL")
        )
        return {
            "break_location": brk_loc,
            "break_location_missing": brk_missing,
            "ref_zone_used": "band_around_z_cnf" if use_band else "interface_type1_vs_2_3",
            "primary_jkr_baseline": "force_controlled_U_fl_0p4413",
            "bond_break_status": bpm_status,
            "A_real_over_A_nom_inter": round(area_inter / A_app_um2, 5),
            "A_real_over_A_nom_band": round(area_band / A_app_um2, 5),
            "n_contacts_inter_step0": n_inter,
            "peel_valid": False,
            "invalid_reason": inv_reason,
            "G_dem_mJm2": None,
            "G_grip_mJm2": None,
            "G_dupre_area_inter_mJm2": round(G_dupre_inter * 1e3, 4),
            "G_jkr_force_ctrl_inter_mJm2": round(G_jkr_fl_inter * 1e3, 4),
            "G_jkr_fixed_grip_inter_mJm2": round(G_jkr_fg_inter * 1e3, 4),
            "G_jkr_force_ctrl_ref_mJm2": round(G_jkr_ref_fl * 1e3, 4),
            "G_jkr_fixed_grip_ref_mJm2": round(G_jkr_ref_fg * 1e3, 4),
            "G_bpm_break_cb3_est_mJm2": None,
            "G_unattributed_residual_mJm2": None,
            "G_unattributed_residual_fg_ref_mJm2": None,
            "G_grip_minus_G_dem_mJm2": None,
            "share_of_G_dem_pct": {
                "jkr_force_ctrl_ref_primary": None,
                "jkr_fixed_grip_ref_secondary": None,
                "bpm_break_est": None,
                "unattributed_residual_primary_U_fl": None,
                "unattributed_residual_secondary_U_fg": None,
            },
            "share_of_G_grip_pct": {
                "G_dem_band": None,
                "grip_minus_dem_bulk_elastic_viscous": None,
            },
        }

    # N-P2-1 FIX: PRIMARY baseline is U_fl (force-controlled, 0.4413, matching LAMMPS jkr B2 W_sep/W_fc = 1.0000)
    G_unattributed_residual_fl = G_dem - G_jkr_ref_fl - bpm_val
    G_unattributed_residual_fg = G_dem - G_jkr_ref_fg - bpm_val
    G_grip_minus_dem = G_grip - G_dem

    def pct(val: float, denom: float) -> float:
        return round(100.0 * val / denom, 2) if abs(denom) > 1e-12 else 0.0

    return {
        "break_location": brk_loc,
        "break_location_missing": brk_missing,
        "ref_zone_used": "band_around_z_cnf" if use_band else "interface_type1_vs_2_3",
        "primary_jkr_baseline": "force_controlled_U_fl_0p4413",
        "bond_break_status": bpm_status,
        "A_real_over_A_nom_inter": round(area_inter / A_app_um2, 5),
        "A_real_over_A_nom_band": round(area_band / A_app_um2, 5),
        "n_contacts_inter_step0": n_inter,
        "G_dem_mJm2": round(G_dem * 1e3, 4),
        "G_grip_mJm2": round(G_grip * 1e3, 4),
        "G_dupre_area_inter_mJm2": round(G_dupre_inter * 1e3, 4),
        "G_jkr_force_ctrl_inter_mJm2": round(G_jkr_fl_inter * 1e3, 4),
        "G_jkr_fixed_grip_inter_mJm2": round(G_jkr_fg_inter * 1e3, 4),
        "G_jkr_force_ctrl_ref_mJm2": round(G_jkr_ref_fl * 1e3, 4),
        "G_jkr_fixed_grip_ref_mJm2": round(G_jkr_ref_fg * 1e3, 4),
        "G_bpm_break_cb3_est_mJm2": G_bpm_est,
        "G_unattributed_residual_mJm2": round(G_unattributed_residual_fl * 1e3, 4),
        "G_unattributed_residual_fg_ref_mJm2": round(G_unattributed_residual_fg * 1e3, 4),
        "G_grip_minus_G_dem_mJm2": round(G_grip_minus_dem * 1e3, 4),
        "share_of_G_dem_pct": {
            "jkr_force_ctrl_ref_primary": pct(G_jkr_ref_fl, G_dem),
            "jkr_fixed_grip_ref_secondary": pct(G_jkr_ref_fg, G_dem),
            "bpm_break_est": pct(bpm_val, G_dem) if G_bpm_est is not None else None,
            "unattributed_residual_primary_U_fl": pct(G_unattributed_residual_fl, G_dem),
            "unattributed_residual_secondary_U_fg": pct(G_unattributed_residual_fg, G_dem),
        },
        "share_of_G_grip_pct": {
            "G_dem_band": pct(G_dem, G_grip),
            "grip_minus_dem_bulk_elastic_viscous": pct(G_grip_minus_dem, G_grip),
        },
    }


# ---------------------------------------------------------------------------
# A2: Fiber Orientation Tensor (A_zz), Contact Fabric Tensor (F'_zz), Force Chains
# ---------------------------------------------------------------------------
def compute_A2_fabric_and_force_chains(
    box: tuple[float, float, float, float, float, float],
    atoms: np.ndarray,
    pairs: list[tuple[int, int, int, int, float, float]],
    state_label: str = "step0_unloaded",
) -> dict[str, Any]:
    Lx, Ly = box[1] - box[0], box[3] - box[2]
    id_to_pos = {int(atoms[k, 0]): atoms[k, 2:5] for k in range(len(atoms))}

    def min_img_vec(p1: np.ndarray, p2: np.ndarray) -> np.ndarray:
        dv = p2 - p1
        if dv[0] > 0.5 * Lx:
            dv[0] -= Lx
        elif dv[0] < -0.5 * Lx:
            dv[0] += Lx
        if dv[1] > 0.5 * Ly:
            dv[1] -= Ly
        elif dv[1] < -0.5 * Ly:
            dv[1] += Ly
        return dv

    cnf = atoms[atoms[:, 1] == 1]
    cnf_sorted = cnf[np.argsort(cnf[:, 0])]
    A_mat = np.zeros((3, 3), dtype=np.float64)
    n_seg = 0
    for k in range(len(cnf_sorted) - 1):
        if int(cnf_sorted[k + 1, 0]) == int(cnf_sorted[k, 0]) + 1:
            dv = min_img_vec(cnf_sorted[k, 2:5], cnf_sorted[k + 1, 2:5])
            L = float(np.linalg.norm(dv))
            if 0.10 < L < 0.32:
                u = dv / L
                A_mat += np.outer(u, u)
                n_seg += 1
    if n_seg > 0:
        A_mat /= n_seg

    F_mat = np.zeros((3, 3), dtype=np.float64)
    F_inter = np.zeros((3, 3), dtype=np.float64)
    fn_all, fn_agc, fn_inter = [], [], []
    n_c, n_ci = 0, 0
    for a1, a2, t1, t2, _dist, fn in pairs:
        if a1 not in id_to_pos or a2 not in id_to_pos:
            continue
        dv = min_img_vec(id_to_pos[a1], id_to_pos[a2])
        L = float(np.linalg.norm(dv))
        if L <= 1e-12:
            continue
        n = dv / L
        nn = np.outer(n, n)
        F_mat += nn
        n_c += 1
        fmag = abs(fn)
        fn_all.append(fmag)
        kt = (min(t1, t2), max(t1, t2))
        if kt[0] == 1 and kt[1] in (2, 3):
            F_inter += nn
            n_ci += 1
            fn_inter.append(fmag)
        elif kt[0] in (2, 3) and kt[1] in (2, 3):
            fn_agc.append(fmag)
    if n_c > 0:
        F_mat /= n_c
    if n_ci > 0:
        F_inter /= n_ci

    def fc_stats(arr: list[float]) -> dict[str, float]:
        if not arr:
            return {"count": 0, "mean_nN": 0.0, "strong_gt_mean_frac_pct": 0.0, "top10_load_share_pct": 0.0}
        a = np.asarray(arr, dtype=np.float64)
        mu = float(np.mean(a))
        strong = float(np.mean(a > mu)) * 100.0
        s = np.sort(a)
        k10 = max(1, int(math.ceil(0.10 * len(s))))
        top10_share = float(np.sum(s[-k10:]) / max(np.sum(s), 1e-12)) * 100.0
        return {
            "count": int(len(a)),
            "mean_nN": round(mu, 4),
            "strong_gt_mean_frac_pct": round(strong, 2),
            "top10_load_share_pct": round(top10_share, 2),
        }

    return {
        "state_label": state_label,
        "vgcf_orientation_note": "includes initial nonwoven generator horizontal bias + compaction flattening",
        "vgcf_n_segments": n_seg,
        "vgcf_A_zz": round(float(A_mat[2, 2]), 5),
        "vgcf_A_xx_yy_avg": round(0.5 * float(A_mat[0, 0] + A_mat[1, 1]), 5),
        "contact_F_zz_all": round(float(F_mat[2, 2]), 5),
        "contact_F_dev_zz_all": round(float(F_mat[2, 2] - 1.0 / 3.0), 5),
        "contact_F_dev_zz_inter": round(float(F_inter[2, 2] - 1.0 / 3.0), 5),
        "force_chains_all": fc_stats(fn_all),
        "force_chains_inter": fc_stats(fn_inter),
        "force_chains_agc_internal": fc_stats(fn_agc),
    }


# ---------------------------------------------------------------------------
# A3: Transport Tortuosity tau2 (P1-S8-3), Non-Wrapping z-BC (P2-S8-6),
#     Inscribed Pore Diameter (P2-S8-6), Bulk+Holm Network (P1-S8-4)
# ---------------------------------------------------------------------------
def _extract_percolating_mask(m: np.ndarray, periodic_t1: bool, periodic_t2: bool) -> np.ndarray:
    """
    [N-P1-2 FIX] Keep ONLY connected components (6-connectivity, respecting periodic transverse BCs)
    that touch BOTH face 0 (m[0]) AND face -1 (m[-1]).
    Eliminates floating disconnected clusters (e.g. 1x1x2 islands) that make the interior Laplacian
    exactly singular.
    """
    labels, n_comp = ndimage.label(m)  # 6-connectivity default structure
    if n_comp == 0:
        return np.zeros_like(m, dtype=bool)
    parent = np.arange(n_comp + 1, dtype=np.int32)

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = int(parent[x])
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    if periodic_t1 and m.shape[1] > 1:
        a = labels[:, 0, :]
        b = labels[:, -1, :]
        both = (a > 0) & (b > 0) & (a != b)
        if np.any(both):
            pairs = np.unique(np.stack([a[both], b[both]], axis=1), axis=0)
            for la, lb in pairs:
                union(int(la), int(lb))
    if periodic_t2 and m.shape[2] > 1:
        a = labels[:, :, 0]
        b = labels[:, :, -1]
        both = (a > 0) & (b > 0) & (a != b)
        if np.any(both):
            pairs = np.unique(np.stack([a[both], b[both]], axis=1), axis=0)
            for la, lb in pairs:
                union(int(la), int(lb))

    roots = np.array([find(i) for i in range(n_comp + 1)], dtype=np.int32)
    r_f0 = set(int(roots[x]) for x in np.unique(labels[0]) if x > 0)
    r_f1 = set(int(roots[x]) for x in np.unique(labels[-1]) if x > 0)
    span = r_f0 & r_f1
    if not span:
        return np.zeros_like(m, dtype=bool)
    keep_lut = np.zeros(n_comp + 1, dtype=bool)
    for i in range(1, n_comp + 1):
        if int(roots[i]) in span:
            keep_lut[i] = True
    return keep_lut[labels]


def _solve_voxel_diffusion_axis(mask: np.ndarray, axis: int) -> float:
    """
    Solve steady Laplace div(grad phi)=0 on boolean phase mask (shape [nz, nx, ny]) along `axis`.
    CRITICAL FIXES:
      - P2-S8-6: Original axis 0 (z) is ALWAYS non-periodic (zero-flux Neumann);
        only original axes 1 (x) and 2 (y) are periodic!
      - N-P1-2: Solve ONLY on the percolating connected component(s) spanning BOTH opposite faces;
        raise RuntimeError immediately on any MatrixRankWarning or non-finite solution (no silent nan_to_num).
    """
    # Map original axes (0=z non-periodic, 1=x periodic, 2=y periodic) after moveaxis(mask, axis, 0)
    orig_axes = [axis] + [a for a in (0, 1, 2) if a != axis]
    periodic_t1 = orig_axes[1] in (1, 2)
    periodic_t2 = orig_axes[2] in (1, 2)

    m_raw = np.moveaxis(mask, axis, 0)
    n0, n1, n2 = m_raw.shape
    if n0 < 3 or not np.any(m_raw[0]) or not np.any(m_raw[-1]):
        return 0.0
    m = _extract_percolating_mask(m_raw, periodic_t1, periodic_t2)
    if not np.any(m):
        return 0.0

    idx_map = np.full(m.shape, -1, dtype=np.int32)
    interior_mask = m[1 : n0 - 1]
    n_int = int(np.sum(interior_mask))
    if n_int == 0:
        return float(np.mean(m[0] & m[-1]))
    idx_map[1 : n0 - 1][interior_mask] = np.arange(n_int, dtype=np.int32)

    rows_l: list[np.ndarray] = []
    cols_l: list[np.ndarray] = []
    vals_l: list[np.ndarray] = []
    diag = np.zeros(n_int, dtype=np.float64)
    rhs = np.zeros(n_int, dtype=np.float64)

    i0, i1, i2 = np.nonzero(interior_mask)
    i0 = i0 + 1
    u = idx_map[i0, i1, i2]

    shifts = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]
    for d0, d1, d2 in shifts:
        j0 = i0 + d0
        j1 = i1 + d1
        j2 = i2 + d2
        valid = np.ones(len(u), dtype=bool)
        if d1 != 0:
            if periodic_t1:
                j1 = j1 % n1
            else:
                valid &= (j1 >= 0) & (j1 < n1)
        if d2 != 0:
            if periodic_t2:
                j2 = j2 % n2
            else:
                valid &= (j2 >= 0) & (j2 < n2)
        if not np.any(valid):
            continue
        u_v, j0_v, j1_v, j2_v = u[valid], j0[valid], j1[valid], j2[valid]
        active = m[j0_v, j1_v, j2_v]
        if not np.any(active):
            continue
        u_a, j0_a, j1_a, j2_a = u_v[active], j0_v[active], j1_v[active], j2_v[active]
        v_a = idx_map[j0_a, j1_a, j2_a]
        is_int = v_a >= 0
        if np.any(is_int):
            ui, vi = u_a[is_int], v_a[is_int]
            rows_l.append(ui)
            cols_l.append(vi)
            vals_l.append(np.full(len(ui), -1.0))
            np.add.at(diag, ui, 1.0)
        is_b0 = (~is_int) & (j0_a == 0)
        if np.any(is_b0):
            ub = u_a[is_b0]
            np.add.at(diag, ub, 1.0)
            np.add.at(rhs, ub, 1.0)
        is_b1 = (~is_int) & (j0_a == n0 - 1)
        if np.any(is_b1):
            ub = u_a[is_b1]
            np.add.at(diag, ub, 1.0)

    if np.any(diag <= 0.0):
        raise RuntimeError("N-P1-2 guard: zero-diagonal voxel found after percolating-component extraction!")
    rows_l.append(np.arange(n_int, dtype=np.int32))
    cols_l.append(np.arange(n_int, dtype=np.int32))
    vals_l.append(diag)
    if n_int <= 4000:
        A = sparse.coo_matrix((np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))), shape=(n_int, n_int)).tocsc()
        with warnings.catch_warnings():
            warnings.simplefilter("error", MatrixRankWarning)
            phi_int = spsolve(A, rhs)
    else:
        # [N-P2-4 FIX] On percolating component, A is strictly SPD -> Jacobi-preconditioned CG is O(N) RAM & fast at dx=20 nm!
        A = sparse.coo_matrix((np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))), shape=(n_int, n_int)).tocsr()
        inv_diag = 1.0 / diag
        M = LinearOperator((n_int, n_int), matvec=lambda v: inv_diag * v, dtype=np.float64)
        # Linear initial guess along transport axis accelerates CG convergence
        x0 = 1.0 - (i0.astype(np.float64) / float(n0 - 1))
        phi_int, info = cg(A, rhs, x0=x0, rtol=1e-8, atol=0.0, maxiter=20000, M=M)
        if info != 0:
            raise RuntimeError(f"N-P1-2/N-P2-4 guard: CG failed to converge (info={info}) in _solve_voxel_diffusion_axis!")
    if not np.all(np.isfinite(phi_int)):
        raise RuntimeError("N-P1-2 guard: non-finite solution in _solve_voxel_diffusion_axis!")

    z1_mask = m[0] & m[1]
    u1 = idx_map[1][z1_mask]
    flux = float(np.sum(1.0 - phi_int[u1])) if len(u1) > 0 else 0.0
    return max(0.0, min(1.0, flux * (n0 - 1) / float(n1 * n2)))


def compute_pore_diameter_stats(pore: np.ndarray, dz: float, dx: float, dy: float) -> dict[str, float]:
    """
    Compute 3D Euclidean Distance Transform pore-size descriptors (explicitly NOT claiming GeoDict PSD D50):
      - inscribed_max_diameter_nm: 2 * max(EDT) (exact D_true for a single spherical pore!)
      - edt_2x_p90_nm / edt_2x_median_nm: voxel-weighted 2*EDT quantiles (clearly labeled as EDT local distance).
    """
    edt = ndimage.distance_transform_edt(pore, sampling=(dz, dx, dy))
    vals = edt[pore] * 1000.0
    if len(vals) == 0:
        return {"inscribed_max_diameter_nm": 0.0, "edt_2x_p90_nm": 0.0, "edt_2x_median_nm": 0.0}
    return {
        "inscribed_max_diameter_nm": round(float(2.0 * np.max(vals)), 2),
        "edt_2x_p90_nm": round(float(2.0 * np.percentile(vals, 90)), 2),
        "edt_2x_median_nm": round(float(2.0 * np.median(vals)), 2),
    }


def _solve_bulk_plus_holm_network_dimensionless(
    atoms: np.ndarray,
    pairs: list[tuple[int, int, int, int, float, float]],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    z_lo: float,
    z_hi: float,
    A_app_um2: float,
) -> float:
    """
    Dimensionless series (particle bulk + Holm point-contact constriction) z-conductance (sigma_0 = 1):
      R_bulk_ij = r_i / (pi * r_i^2) + r_j / (pi * r_j^2) = 1/(pi*r_i) + 1/(pi*r_j)
      R_holm_ij = 1 / (2 * a_c)   [using exact dR = delta * Reff!]
      g_ij = 1 / (R_bulk_ij + R_holm_ij)
    CRITICAL FIX (N-P1-2): Solve ONLY on connected component(s) spanning BOTH bottom and top electrodes;
    raise RuntimeError on any MatrixRankWarning or non-finite solution (no silent nan_to_num).
    Note (P1-S8-4): Complementary model to voxel continuum (grid/alignment sensitive; NOT bounded above by voxel).
    """
    n = len(atoms)
    id_to_i = {int(atoms[k, 0]): k for k in range(n)}
    z = atoms[:, 4]
    r = atoms[:, 5]
    bot = (z - r) <= (z_lo + 0.12)
    top = (z + r) >= (z_hi - 0.12)
    if not np.any(bot) or not np.any(top):
        return 0.0

    # Precompute edges and extract spanning connected component(s) touching BOTH bot and top
    # Deduplicate undirected edges (P3-01 / CE-5 guard against duplicate reverse-order pair rows)
    edges: list[tuple[int, int, float]] = []
    seen_edges: set[tuple[int, int]] = set()
    adj_r: list[int] = []
    adj_c: list[int] = []
    for a1, a2, t1, t2, dist, _fn in pairs:
        if a1 not in id_to_i or a2 not in id_to_i:
            continue
        i, j = id_to_i[a1], id_to_i[a2]
        if i == j:
            continue
        ekey = (i, j) if i < j else (j, i)
        if ekey in seen_edges:
            continue
        seen_edges.add(ekey)
        kpair = (min(t1, t2), max(t1, t2))
        Reff = (r[i] * r[j]) / (r[i] + r[j])
        delta = (r[i] + r[j]) - dist
        _, _, _, gamma, Emix = ptbl[kpair]
        ac = max(s1.jkr_contact_radius_lammps(Reff, Emix, gamma, delta * Reff), 1e-6)
        r_holm = 1.0 / (2.0 * ac)
        r_bulk = (1.0 / (math.pi * r[i])) + (1.0 / (math.pi * r[j]))
        g_ij = 1.0 / (r_bulk + r_holm)
        edges.append((i, j, g_ij))
        adj_r.extend([i, j])
        adj_c.extend([j, i])

    if not edges:
        return 0.0
    adj = sparse.coo_matrix((np.ones(len(adj_r), dtype=np.int8), (adj_r, adj_c)), shape=(n, n))
    _n_cc, cc_labels = connected_components(adj, directed=False)
    bot_ccs = set(int(c) for c in cc_labels[bot])
    top_ccs = set(int(c) for c in cc_labels[top])
    span_ccs = bot_ccs & top_ccs
    if not span_ccs:
        return 0.0
    in_span = np.isin(cc_labels, list(span_ccs))

    free = in_span & (~(bot | top))
    f_idx = np.full(n, -1, dtype=np.int32)
    n_free = int(np.sum(free))
    f_idx[free] = np.arange(n_free, dtype=np.int32)

    rows_l: list[int] = []
    cols_l: list[int] = []
    vals_l: list[float] = []
    diag = np.zeros(n_free, dtype=np.float64)
    rhs = np.zeros(n_free, dtype=np.float64)
    bot_edges: list[tuple[int, float]] = []
    direct_current = 0.0

    for i, j, g_ij in edges:
        if not (in_span[i] and in_span[j]):
            continue
        fi, fj = int(f_idx[i]), int(f_idx[j])
        if fi >= 0 and fj >= 0:
            rows_l.extend([fi, fj])
            cols_l.extend([fj, fi])
            vals_l.extend([-g_ij, -g_ij])
            diag[fi] += g_ij
            diag[fj] += g_ij
        elif fi >= 0 and bot[j]:
            diag[fi] += g_ij
            rhs[fi] += g_ij
            bot_edges.append((fi, g_ij))
        elif fj >= 0 and bot[i]:
            diag[fj] += g_ij
            rhs[fj] += g_ij
            bot_edges.append((fj, g_ij))
        elif fi >= 0 and top[j]:
            diag[fi] += g_ij
        elif fj >= 0 and top[i]:
            diag[fj] += g_ij
        elif (bot[i] and top[j]) or (bot[j] and top[i]):
            direct_current += g_ij

    Lz = max(z_hi - z_lo, 0.1)
    if n_free == 0:
        return max(0.0, float(direct_current * Lz / A_app_um2))
    if np.any(diag <= 0.0):
        raise RuntimeError("N-P1-2 guard: zero-diagonal node in _solve_bulk_plus_holm_network_dimensionless!")
    rows_l.extend(range(n_free))
    cols_l.extend(range(n_free))
    vals_l.extend(diag.tolist())
    A = sparse.coo_matrix((vals_l, (rows_l, cols_l)), shape=(n_free, n_free)).tocsc()
    with warnings.catch_warnings():
        warnings.simplefilter("error", MatrixRankWarning)
        phi = spsolve(A, rhs)
    if not np.all(np.isfinite(phi)):
        raise RuntimeError("N-P1-2 guard: non-finite solution in _solve_bulk_plus_holm_network_dimensionless!")
    current = direct_current + sum(g * (1.0 - float(phi[fi])) for fi, g in bot_edges)
    return max(0.0, float(current * Lz / A_app_um2))


def compute_A3_pore_and_relative_conductance(
    box: tuple[float, float, float, float, float, float],
    atoms: np.ndarray,
    pairs: list[tuple[int, int, int, int, float, float]],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    dx_um: float = 0.020,
) -> dict[str, Any]:
    Lx, Ly = box[1] - box[0], box[3] - box[2]
    z_lo = float(np.min(atoms[:, 4] - atoms[:, 5])) + 0.05
    z_hi = float(np.max(atoms[:, 4] + atoms[:, 5])) - 0.05
    Lz = max(z_hi - z_lo, 0.20)
    nx = max(12, int(round(Lx / dx_um)))
    ny = max(12, int(round(Ly / dx_um)))
    nz = max(12, int(round(Lz / dx_um)))
    dx, dy, dz = Lx / nx, Ly / ny, Lz / nz

    solid = np.zeros((nz, nx, ny), dtype=bool)
    gx = (np.arange(nx) + 0.5) * dx + box[0]
    gy = (np.arange(ny) + 0.5) * dy + box[2]
    gz = (np.arange(nz) + 0.5) * dz + z_lo

    for k in range(len(atoms)):
        x0, y0, z0, r0 = float(atoms[k, 2]), float(atoms[k, 3]), float(atoms[k, 4]), float(atoms[k, 5])
        iz0 = max(0, int(math.floor((z0 - r0 - z_lo) / dz)))
        iz1 = min(nz, int(math.ceil((z0 + r0 - z_lo) / dz)) + 1)
        if iz1 <= iz0:
            continue
        rx = int(math.ceil(r0 / dx)) + 1
        ry = int(math.ceil(r0 / dy)) + 1
        ixc = int(((x0 - box[0]) % Lx) / dx) % nx
        iyc = int(((y0 - box[2]) % Ly) / dy) % ny
        ixs = np.arange(ixc - rx, ixc + rx + 1) % nx
        iys = np.arange(iyc - ry, iyc + ry + 1) % ny
        izs = np.arange(iz0, iz1)
        ddx = gx[ixs] - x0
        ddx = np.where(ddx > 0.5 * Lx, ddx - Lx, np.where(ddx < -0.5 * Lx, ddx + Lx, ddx))
        ddy = gy[iys] - y0
        ddy = np.where(ddy > 0.5 * Ly, ddy - Ly, np.where(ddy < -0.5 * Ly, ddy + Ly, ddy))
        ddz = gz[izs] - z0
        d2 = ddz[:, None, None] ** 2 + ddx[None, :, None] ** 2 + ddy[None, None, :] ** 2
        solid[np.ix_(izs, ixs, iys)] |= (d2 <= r0 * r0)

    pore = ~solid
    porosity = float(np.mean(pore))
    p_stats = compute_pore_diameter_stats(pore, dz, dx, dy)

    # P1-S8-3 FIX: transport tortuosity tau2 = eps / (D_eff / D0) (CLAUDE.md & comparison_vs_ours_DEM §J)
    deff_pore_z = _solve_voxel_diffusion_axis(pore, axis=0)
    deff_pore_x = _solve_voxel_diffusion_axis(pore, axis=1)
    deff_pore_y = _solve_voxel_diffusion_axis(pore, axis=2)
    deff_pore_xy = 0.5 * (deff_pore_x + deff_pore_y)
    tau2_z = round(porosity / deff_pore_z, 4) if deff_pore_z > 1e-6 else None
    tau2_xy = round(porosity / deff_pore_xy, 4) if deff_pore_xy > 1e-6 else None

    sigma_voxel_dimless = _solve_voxel_diffusion_axis(solid, axis=0)
    sigma_bulk_holm_dimless = _solve_bulk_plus_holm_network_dimensionless(atoms, pairs, ptbl, z_lo, z_hi, Lx * Ly)
    ratio_net_over_voxel = (
        round(sigma_bulk_holm_dimless / sigma_voxel_dimless, 5)
        if sigma_voxel_dimless > 1e-8
        else None
    )

    return {
        "hazard_locks": {
            "pore_scope": "geometric_pore_channel_only_NOT_Li_deposition_path (Sandoval 2025)",
            "tortuosity_def": "transport_tortuosity_tau2 = eps / (D_eff / D0) (CLAUDE.md & comparison §J)",
            "conductance_scope": "dimensionless_bulk_plus_Holm_relative_ratio_only_NO_absolute_S_per_cm",
            "creep_scope": "3D_pore_diameter_distribution_shift_only_NO_Coble_creep_rate (Park 2025)",
        },
        "voxel_grid": [nz, nx, ny],
        "voxel_dx_nm": round(dx * 1e3, 2),
        "porosity_3d": round(porosity, 5),
        **p_stats,
        "transport_tortuosity_tau2_z": tau2_z,
        "transport_tortuosity_tau2_xy": tau2_xy,
        "sigma_solid_voxel_dimless": round(sigma_voxel_dimless, 6),
        "sigma_bulk_plus_holm_net_dimless": round(sigma_bulk_holm_dimless, 6),
        "net_over_voxel_ratio": ratio_net_over_voxel,
    }


def analyze_stage_dir(stage_dir: Path, dx_um: float = 0.020) -> dict[str, Any]:
    sum_files = sorted(stage_dir.glob("stage*_summary.json"))
    if not sum_files:
        raise FileNotFoundError(f"No stage*_summary.json found in {stage_dir}")
    summary = json.loads(sum_files[0].read_text(encoding="utf-8"))
    cases = summary.get("cases") or summary.get("runs") or []
    if not cases:
        raise RuntimeError(f"Empty cases/runs list in {sum_files[0]}")

    out_cases: list[dict[str, Any]] = []
    for c in cases:
        cid = c["case_id"]
        cdir = stage_dir / "contacts"
        atoms_p = cdir / f"atoms_step0_{cid}.dump"
        pairs_p = cdir / f"pairs_step0_{cid}.dump"
        if not atoms_p.exists() or not pairs_p.exists():
            raise FileNotFoundError(f"Missing required step0 contact/atom dump for {cid}: {atoms_p}, {pairs_p}")

        # P2-S8-4 FIX: use exact per-case W and E parameters!
        w_cc = float(c.get("W_CC_Jm2", 0.332))
        w_agc = float(c.get("W_AgC_Jm2", 0.493))
        e_cb = float(c.get("E_CB_GPa", 5.0))
        e_cnf = float(c.get("E_CNF_GPa", 20.0))
        ptbl = s2.build_pair_table_custom(W_cc=w_cc, W_agc=w_agc, E_cb_gpa=e_cb, E_cnf_gpa=e_cnf)

        box, atoms = read_atoms_dump_first(atoms_p)
        pairs = read_pairs_dump_first(pairs_p)
        A_app = (box[1] - box[0]) * (box[3] - box[2])

        a1 = compute_A1_energy_decomposition(c, atoms, pairs, ptbl, A_app, W_cc=w_cc, W_agc=w_agc)
        a2_step0 = compute_A2_fabric_and_force_chains(box, atoms, pairs, state_label="step0_unloaded")
        a2_peak = None
        a2_peak_status = "missing_peak_dump"
        pk_p = cdir / f"pairs_peak_comp_{cid}.dump"
        pk_a = cdir / f"atoms_peak_comp_{cid}.dump"
        if pk_p.exists() and pk_a.exists():
            pk_box, pk_atoms = read_atoms_dump_first(pk_a)
            pk_pairs = read_pairs_dump_first(pk_p)
            a2_peak = compute_A2_fabric_and_force_chains(pk_box, pk_atoms, pk_pairs, state_label="peak_lamination_loaded")
            a2_peak_status = "ok"
        a3 = compute_A3_pore_and_relative_conductance(box, atoms, pairs, ptbl, dx_um=dx_um)
        out_cases.append({
            "case_id": cid, "P_form_MPa": c.get("P_form_MPa"),
            "A1": a1, "A2_unloaded": a2_step0, "A2_peak_loaded": a2_peak, "A2_peak_status": a2_peak_status, "A3": a3,
        })

    ref = min(out_cases, key=lambda x: float(x["P_form_MPa"] or 1e9))
    ref_h = ref["A3"]["sigma_bulk_plus_holm_net_dimless"]
    ref_v = ref["A3"]["sigma_solid_voxel_dimless"]
    for oc in out_cases:
        oc["A3"]["sigma_net_rel_vs_ref"] = round(oc["A3"]["sigma_bulk_plus_holm_net_dimless"] / ref_h, 4) if ref_h > 1e-12 else None
        oc["A3"]["sigma_voxel_rel_vs_ref"] = round(oc["A3"]["sigma_solid_voxel_dimless"] / ref_v, 4) if ref_v > 1e-12 else None
        oc["A3"]["rel_reference_case_id"] = ref["case_id"]

    return {"source_dir": str(stage_dir.name), "n_cases": len(out_cases), "cases": out_cases}


def main() -> None:
    ap = argparse.ArgumentParser(description="Stage 8 A1-A3 zero-run postprocessor (v2, Claude P1/P2 fixed).")
    ap.add_argument("--stage-dir", type=Path, required=True)
    ap.add_argument("--out-json", type=Path, default=None)
    ap.add_argument("--dx-um", type=float, default=0.020)
    args = ap.parse_args()
    res = analyze_stage_dir(args.stage_dir, dx_um=args.dx_um)
    out = args.out_json or (args.stage_dir / "stage8_A1_A3_postproc.json")
    out.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[STAGE 8 A1-A3 DONE] {res['n_cases']} cases -> {out}")


if __name__ == "__main__":
    main()
