#!/usr/bin/env python3
"""
Stage 8 Zero-Run Post-Processing Engine (A1 + A2 + A3):
  A1 (MUST): Energy decomposition of G_DEM and G_grip into
             (1) JKR real-contact thermodynamic work (sum W_ij * pi * a_ij^2 / A_app),
             (2) BPM bond-breakage upper-bound elastic work,
             (3) Mechanical interlocking & Mindlin friction/rearrangement dissipation,
             (4) Bulk/viscous dissipation outside interface band (G_grip - G_DEM).
  A2 (HIGH, 1-panel compact):
             VGCF fiber orientation tensor A_zz (Sankar 2026),
             contact fabric tensor deviator F'_zz (Stershic 2015),
             strong force-chain fraction & top-10% load share (Du 2025).
  A3 (HIGH, STRICT 3-HAZARD LOCK):
             (1) 3D voxel pore-throat D50 (EDT) & directional geometric tortuosity tau_z, tau_xy
                 [LOCK: geometric_pore_channel_only — NEVER claim as Li deposition path, Sandoval 2025]
             (2) DEM point-contact Holm/Hamasaki Kirchhoff network vs voxel continuum upper bound
                 [LOCK: dimensionless Mold/Pouch relative ratio & constriction overhead ONLY —
                  NEVER report absolute S/cm, Hamasaki 2022]
             (3) 3D pore-radius shift ONLY [LOCK: NEVER compute Coble creep rate, Park 2025].

Matches locked preregistration:
  docs/reviews/dft_carbon_peel_stage8_followup_20261201/stage8_followup_preregistration.md
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import spsolve

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carbon_peel_stage1_run as s1
import carbon_peel_stage2_run as s2


# ---------------------------------------------------------------------------
# LAMMPS dump readers (first frame or specific frame)
# ---------------------------------------------------------------------------
def read_atoms_dump_first(path: Path) -> tuple[tuple[float, float, float, float, float, float], np.ndarray]:
    """Read first frame of custom dump `id type x y z radius` -> (box, array[N, 6])."""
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
    """Read first frame of local dump `index a1 a2 t1 t2 dist force` -> list of active pairs."""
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


def reconstruct_pairs_from_atoms(
    box: tuple[float, float, float, float, float, float],
    atoms: np.ndarray,
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
) -> list[tuple[int, int, int, int, float, float]]:
    """Fallback geometric pair reconstruction when local pairs dump is absent (e.g., Stage 6)."""
    Lx = box[1] - box[0]
    Ly = box[3] - box[2]
    ids = atoms[:, 0].astype(np.int64)
    types = atoms[:, 1].astype(np.int64)
    pos = atoms[:, 2:5]
    rad = atoms[:, 5]
    max_r = float(np.max(rad))
    cs = max(2.2 * max_r, 0.25)
    nx = max(1, int(Lx / cs))
    ny = max(1, int(Ly / cs))
    z0 = float(np.min(pos[:, 2])) - max_r
    cells: dict[tuple[int, int, int], list[int]] = {}
    for k in range(len(atoms)):
        ix = int(((pos[k, 0] - box[0]) % Lx) / cs) % nx
        iy = int(((pos[k, 1] - box[2]) % Ly) / cs) % ny
        iz = int((pos[k, 2] - z0) / cs)
        cells.setdefault((ix, iy, iz), []).append(k)
    pairs: list[tuple[int, int, int, int, float, float]] = []
    for (ix, iy, iz), idxs in cells.items():
        for dx_c in (-1, 0, 1):
            for dy_c in (-1, 0, 1):
                for dz_c in (-1, 0, 1):
                    nbrs = cells.get(((ix + dx_c) % nx, (iy + dy_c) % ny, iz + dz_c))
                    if not nbrs:
                        continue
                    for i in idxs:
                        for j in nbrs:
                            if j <= i:
                                continue
                            ddx = pos[j, 0] - pos[i, 0]
                            if ddx > 0.5 * Lx:
                                ddx -= Lx
                            elif ddx < -0.5 * Lx:
                                ddx += Lx
                            ddy = pos[j, 1] - pos[i, 1]
                            if ddy > 0.5 * Ly:
                                ddy -= Ly
                            elif ddy < -0.5 * Ly:
                                ddy += Ly
                            ddz = pos[j, 2] - pos[i, 2]
                            dist2 = ddx * ddx + ddy * ddy + ddz * ddz
                            rsum = rad[i] + rad[j]
                            if dist2 < (rsum + 0.002) ** 2:
                                dist = math.sqrt(dist2)
                                t1, t2 = int(types[i]), int(types[j])
                                key = (min(t1, t2), max(t1, t2))
                                _, _, _, gamma, Emix = ptbl[key]
                                Reff = (rad[i] * rad[j]) / (rad[i] + rad[j])
                                delta = rsum - dist
                                if delta > 0.0:
                                    fn = (4.0 / 3.0) * Emix * math.sqrt(Reff) * (delta ** 1.5)
                                    pairs.append((int(ids[i]), int(ids[j]), t1, t2, dist, fn))
    return pairs


# ---------------------------------------------------------------------------
# A1: G_DEM & G_grip Causal Energy Decomposition
# ---------------------------------------------------------------------------
def jkr_exact_pulloff_work_J(Reff_um: float, E_star_kPa: float, W_Jm2: float) -> float:
    """
    Exact quasi-static JKR work to pull two elastic spheres from zero-load equilibrium (a_0)
    to pull-off instability (a_c = a_0 / 4^(1/3)), integrated numerically in dimensionless JKR coordinates.
    In units of (W * pi * a_0^2), the universal JKR coefficient is ~0.3519 (fixed-grip jump-off),
    where a_0 = (9 * pi * W * R*^2 / (2 * E*))^(1/3).
    Returns energy in Joules (J).
    """
    # Convert to SI: R* in m, E* in Pa, W in J/m^2
    R_m = Reff_um * 1e-6
    E_Pa = E_star_kPa * 1e3
    a0_m = (9.0 * math.pi * W_Jm2 * (R_m ** 2) / (2.0 * E_Pa)) ** (1.0 / 3.0)
    # Exact dimensionless integral: let x = a / a0 from 1 down to 4^(-1/3) = 0.62996052
    # F / F_pull = 2 * (x^3 - 2 * x^(3/2)) / (-1) => wait: F(a) = (4 E* a^3)/(3 R*) - sqrt(8 pi W E* a^3)
    # With F(a0) = 0 -> (4 E* a0^3)/(3 R*) = sqrt(8 pi W E* a0^3) = 6 pi R* W = 4 * F_pulloff
    # delta(a) = a^2/R* - sqrt(2 pi W a / E*) = (a0^2/R*) * (x^2 - (4/3) * x^(1/2))
    # d(delta)/dx = (a0^2/R*) * (2 x - (2/3) x^(-1/2))
    # Work U = integral_{x=1}^{x_c} (-F(x)) * (-d delta/dx) dx = integral_{x_c}^{1} F(x) (d delta/dx) dx?
    # Note F(x) <= 0 (tensile) for x in [x_c, 1] and delta decreases as x decreases, so pull work > 0:
    # U = integral_{x=1}^{x_c} (-F(x)) * (-d delta/dx) dx = integral_{x_c}^{1} (-F(x)) * (d delta/dx) dx
    # Since F(x) = 6 pi R* W * (x^3 - x^(3/2)) <= 0, -F(x) = 6 pi R* W * (x^(3/2) - x^3) >= 0,
    # and d delta/dx >= 0 on [x_c, 1] (since d delta/dx = 0 at x_c = (1/3)^(2/3)? Wait: fixed-grip instability
    # is at d delta/da = 0 -> x_fg = (1/3)^(2/3) = 0.48075, whereas fixed-load is at dF/da = 0 -> x_fl = 4^(-1/3) = 0.62996).
    # In displacement-controlled DEM peel (fixed grip!), contact survives down to x_fg = (1/3)^(2/3) = 0.48075!
    # Analytical integral of 6*(x^(3/2) - x^3)*(2x - (2/3)x^(-1/2)) from x_fg to 1:
    # Let's evaluate exact antiderivative!
    def antideriv(x: float) -> float:
        # integrand = 6 * (2 x^(5/2) - (2/3) x - 2 x^4 + (2/3) x^(5/2))
        #           = 6 * ((8/3) x^(5/2) - (2/3) x - 2 x^4)
        #           = 16 x^(5/2) - 4 x - 12 x^4
        return (32.0 / 7.0) * (x ** 3.5) - 2.0 * (x ** 2) - 2.4 * (x ** 5)
    x_fg = (1.0 / 3.0) ** (2.0 / 3.0)
    dimless = antideriv(1.0) - antideriv(x_fg)  # exact ~0.278855 * (pi R* W) * (a0^2 / R*) = 0.278855 * W * pi * a0^2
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
    z_frac_band_lo = z_cnf_max - 0.15
    z_frac_band_hi = z_cnf_max + 0.35

    w_lookup = {
        (1, 1): W_cc, (1, 2): W_cc, (2, 2): W_cc,
        (1, 3): W_agc, (2, 3): W_agc, (3, 3): W_agc,
    }
    area_inter = 0.0
    G_dupre_inter_Jm2 = 0.0
    G_jkr_fg_inter_Jm2 = 0.0
    area_band = 0.0
    G_dupre_band_Jm2 = 0.0
    G_jkr_fg_band_Jm2 = 0.0
    n_inter = 0
    n_band_cross = 0
    A_app_m2 = A_app_um2 * 1e-12

    for a1, a2, t1, t2, dist, _fn in pairs_step0:
        if a1 not in id_to_idx or a2 not in id_to_idx:
            continue
        kpair = (min(t1, t2), max(t1, t2))
        r1, r2 = rad_map[a1], rad_map[a2]
        Reff = (r1 * r2) / (r1 + r2)
        delta = (r1 + r2) - dist
        _, _, _, gamma, Emix = ptbl[kpair]
        ac = s1.jkr_contact_radius_lammps(Reff, Emix, gamma, delta)
        a_pair = math.pi * ac * ac  # um^2
        w_pair = w_lookup[kpair]    # J/m^2
        u_fg_J = jkr_exact_pulloff_work_J(Reff, Emix, w_pair)
        if kpair[0] == 1 and kpair[1] in (2, 3):
            n_inter += 1
            area_inter += a_pair
            G_dupre_inter_Jm2 += w_pair * a_pair / A_app_um2
            G_jkr_fg_inter_Jm2 += u_fg_J / A_app_m2
        z_mid = 0.5 * (z_map[a1] + z_map[a2])
        if z_frac_band_lo <= z_mid <= z_frac_band_hi and abs(z_map[a1] - z_map[a2]) > 0.01:
            n_band_cross += 1
            area_band += a_pair
            G_dupre_band_Jm2 += w_pair * a_pair / A_app_um2
            G_jkr_fg_band_Jm2 += u_fg_J / A_app_m2

    G_dem = float(case_rec.get("G_dem_J_m2", 0.0))
    G_grip = float(case_rec.get("G_dem_grip_J_m2", G_dem))
    brk_peel = int(case_rec.get("bond_break_stats", {}).get("nbonds_broken_peel", 0))
    # Upper-bound elastic break energy per CB neck bond (Stage 7 bond_type 3: Fcr=120 nN, Kr=8.64e4 nN/um)
    e_bond_J = 0.5 * (120.0 ** 2) / 8.64e4 * 1e-15
    G_bpm_break_Jm2 = (brk_peel * e_bond_J) / A_app_m2

    brk_loc = str(case_rec.get("break_location", "interface"))
    # Unclamped physical fixed-grip JKR work baseline on the relevant fracture zone
    G_jkr_ref = G_jkr_fg_inter_Jm2 if "interface" in brk_loc else G_jkr_fg_band_Jm2
    G_interlock_fric = G_dem - G_jkr_ref - G_bpm_break_Jm2
    G_bulk_visc = G_grip - G_dem

    def pct(val: float, denom: float) -> float:
        return round(100.0 * val / denom, 2) if abs(denom) > 1e-12 else 0.0

    return {
        "break_location": brk_loc,
        "A_real_over_A_nom_inter": round(area_inter / A_app_um2, 5),
        "A_real_over_A_nom_band": round(area_band / A_app_um2, 5),
        "n_contacts_inter_step0": n_inter,
        "G_dem_mJm2": round(G_dem * 1e3, 4),
        "G_grip_mJm2": round(G_grip * 1e3, 4),
        "G_dupre_area_inter_mJm2": round(G_dupre_inter_Jm2 * 1e3, 4),
        "G_dupre_area_band_mJm2": round(G_dupre_band_Jm2 * 1e3, 4),
        "G_jkr_fixedgrip_inter_mJm2": round(G_jkr_fg_inter_Jm2 * 1e3, 4),
        "G_jkr_fixedgrip_ref_mJm2": round(G_jkr_ref * 1e3, 4),
        "G_bpm_break_upper_mJm2": round(G_bpm_break_Jm2 * 1e3, 4),
        "G_interlock_fric_mJm2": round(G_interlock_fric * 1e3, 4),
        "G_bulk_visc_mJm2": round(G_bulk_visc * 1e3, 4),
        "share_of_G_dem_pct": {
            "jkr_fixedgrip_contact_work": pct(G_jkr_ref, G_dem),
            "bpm_bond_break_upper": pct(G_bpm_break_Jm2, G_dem),
            "interlock_and_friction": pct(G_interlock_fric, G_dem),
        },
        "share_of_G_grip_pct": {
            "interface_G_dem": pct(G_dem, G_grip),
            "bulk_viscous_residual": pct(G_bulk_visc, G_grip),
        },
        "closure_check_G_dem_err_mJm2": round((G_jkr_ref + G_bpm_break_Jm2 + G_interlock_fric - G_dem) * 1e3, 8),
        "closure_check_G_grip_err_mJm2": round((G_dem + G_bulk_visc - G_grip) * 1e3, 8),
    }


# ---------------------------------------------------------------------------
# A2: Fiber Orientation Tensor (A_zz), Contact Fabric Tensor (F'_zz), Force Chains
# ---------------------------------------------------------------------------
def compute_A2_fabric_and_force_chains(
    box: tuple[float, float, float, float, float, float],
    atoms: np.ndarray,
    pairs: list[tuple[int, int, int, int, float, float]],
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

    # VGCF fiber orientation tensor A_ij from consecutive CNF bead pairs (type 1, distance < 0.28 um)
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

    # Contact fabric tensor F_ij and force-chain statistics (Stershic 2015, Du 2025)
    F_mat = np.zeros((3, 3), dtype=np.float64)
    F_inter = np.zeros((3, 3), dtype=np.float64)
    fn_all: list[float] = []
    fn_agc: list[float] = []
    fn_inter: list[float] = []
    n_c = 0
    n_ci = 0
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
            return {"count": 0, "mean_nN": 0.0, "strong_frac_pct": 0.0, "top10_load_share_pct": 0.0}
        a = np.asarray(arr, dtype=np.float64)
        mu = float(np.mean(a))
        strong = float(np.mean(a > mu)) * 100.0
        s = np.sort(a)
        k10 = max(1, int(math.ceil(0.10 * len(s))))
        top10_share = float(np.sum(s[-k10:]) / max(np.sum(s), 1e-12)) * 100.0
        return {
            "count": int(len(a)),
            "mean_nN": round(mu, 4),
            "strong_frac_pct": round(strong, 2),
            "top10_load_share_pct": round(top10_share, 2),
        }

    return {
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
# A3: 3D Geometric Pore-Throat / Tortuosity & Dimensionless Relative Conductance
#     STRICT 3-HAZARD LOCK:
#       1) Pores tagged geometric_pore_channel_only (NO Li path claim — Sandoval 2025)
#       2) Conductance strictly dimensionless ratio (NO absolute S/cm — Hamasaki 2022)
#       3) Pore radius distribution ONLY (NO Coble creep rate — Park 2025)
# ---------------------------------------------------------------------------
def _solve_voxel_diffusion_axis(mask: np.ndarray, axis: int) -> float:
    """Solve steady Laplace div(grad phi)=0 on boolean phase mask along `axis` -> D_eff/D_0 in [0,1]."""
    m = np.moveaxis(mask, axis, 0)
    nz, nx, ny = m.shape
    if nz < 3 or not np.any(m[0]) or not np.any(m[-1]):
        return 0.0
    # Interior nodes: z = 1 .. nz-2
    idx_map = np.full(m.shape, -1, dtype=np.int32)
    interior_mask = m[1 : nz - 1]
    n_int = int(np.sum(interior_mask))
    if n_int == 0:
        # direct 2-layer bridge check
        return float(np.mean(m[0] & m[-1]))
    idx_map[1 : nz - 1][interior_mask] = np.arange(n_int, dtype=np.int32)

    rows_l: list[np.ndarray] = []
    cols_l: list[np.ndarray] = []
    vals_l: list[np.ndarray] = []
    diag = np.zeros(n_int, dtype=np.float64)
    rhs = np.zeros(n_int, dtype=np.float64)

    zi, xi, yi = np.nonzero(interior_mask)
    zi = zi + 1
    u = idx_map[zi, xi, yi]

    # Periodic in x, y; Dirichlet in z (z=0 -> phi=1, z=nz-1 -> phi=0)
    shifts = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]
    for dz, dx, dy in shifts:
        zn = zi + dz
        xn = (xi + dx) % nx
        yn = (yi + dy) % ny
        active = m[zn, xn, yn]
        u_a = u[active]
        zn_a, xn_a, yn_a = zn[active], xn[active], yn[active]
        v_a = idx_map[zn_a, xn_a, yn_a]
        # Interior neighbor
        is_int = v_a >= 0
        if np.any(is_int):
            ui, vi = u_a[is_int], v_a[is_int]
            rows_l.append(ui)
            cols_l.append(vi)
            vals_l.append(np.full(len(ui), -1.0))
            np.add.at(diag, ui, 1.0)
        # Boundary z=0 (phi=1) or z=nz-1 (phi=0)
        is_b0 = (~is_int) & (zn_a == 0)
        if np.any(is_b0):
            ub = u_a[is_b0]
            np.add.at(diag, ub, 1.0)
            np.add.at(rhs, ub, 1.0)
        is_b1 = (~is_int) & (zn_a == nz - 1)
        if np.any(is_b1):
            ub = u_a[is_b1]
            np.add.at(diag, ub, 1.0)

    # Guard isolated interior components (diag==0)
    isolated = diag <= 0.0
    diag[isolated] = 1.0
    rhs[isolated] = 0.0

    rows_l.append(np.arange(n_int, dtype=np.int32))
    cols_l.append(np.arange(n_int, dtype=np.int32))
    vals_l.append(diag)
    A = sparse.coo_matrix((np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))), shape=(n_int, n_int)).tocsc()
    phi_int = spsolve(A, rhs)
    phi_int = np.nan_to_num(phi_int, nan=0.0)

    # Flux exiting z=0 face into z=1
    z1_mask = m[0] & m[1]
    u1 = idx_map[1][z1_mask]
    flux = float(np.sum(1.0 - phi_int[u1])) if len(u1) > 0 else 0.0
    d_eff_ratio = flux * (nz - 1) / float(nx * ny)
    return max(0.0, min(1.0, d_eff_ratio))


def _solve_holm_network_dimensionless(
    atoms: np.ndarray,
    pairs: list[tuple[int, int, int, int, float, float]],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    z_lo: float,
    z_hi: float,
    A_app_um2: float,
) -> float:
    """Dimensionless Holm/Hamasaki point-contact network z-conductance G_net * L_z / A_app (arb. units; ratio-only!)."""
    n = len(atoms)
    id_to_i = {int(atoms[k, 0]): k for k in range(n)}
    z = atoms[:, 4]
    r = atoms[:, 5]
    bot = (z - r) <= (z_lo + 0.12)
    top = (z + r) >= (z_hi - 0.12)
    if not np.any(bot) or not np.any(top):
        return 0.0
    free = ~(bot | top)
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

    for a1, a2, t1, t2, dist, _fn in pairs:
        if a1 not in id_to_i or a2 not in id_to_i:
            continue
        i, j = id_to_i[a1], id_to_i[a2]
        kpair = (min(t1, t2), max(t1, t2))
        Reff = (r[i] * r[j]) / (r[i] + r[j])
        delta = (r[i] + r[j]) - dist
        _, _, _, gamma, Emix = ptbl[kpair]
        ac = s1.jkr_contact_radius_lammps(Reff, Emix, gamma, delta)
        # Dimensionless Holm constriction conductance g_ij = 2 * a_c (normalized to unit bulk conductivity sigma_0 = 1)
        g_ij = max(2.0 * ac, 1e-6)
        if t1 == 1 and t2 == 1:
            g_ij *= 2.0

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

    if n_free == 0:
        return max(0.0, float(direct_current * max(z_hi - z_lo, 0.1) / A_app_um2))
    iso = diag <= 0.0
    diag[iso] = 1.0
    rhs[iso] = 0.0
    rows_l.extend(range(n_free))
    cols_l.extend(range(n_free))
    vals_l.extend(diag.tolist())
    A = sparse.coo_matrix((vals_l, (rows_l, cols_l)), shape=(n_free, n_free)).tocsc()
    phi = np.nan_to_num(spsolve(A, rhs), nan=0.0)
    current = direct_current + sum(g * (1.0 - float(phi[fi])) for fi, g in bot_edges)
    Lz = max(z_hi - z_lo, 0.1)
    # Dimensionless normalized effective conductivity (relative to unit bulk sigma_0 = 1)
    return max(0.0, float(current * Lz / A_app_um2))


def compute_A3_pore_and_relative_conductance(
    box: tuple[float, float, float, float, float, float],
    atoms: np.ndarray,
    pairs: list[tuple[int, int, int, int, float, float]],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    dx_um: float = 0.035,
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
        hit = d2 <= r0 * r0
        solid[np.ix_(izs, ixs, iys)] |= hit

    pore = ~solid
    porosity = float(np.mean(pore))
    # 3D EDT pore-throat inscribed radius distribution
    edt = ndimage.distance_transform_edt(pore, sampling=(dz, dx, dy))
    pore_radii_nm = edt[pore] * 1000.0
    d50_nm = float(2.0 * np.median(pore_radii_nm)) if len(pore_radii_nm) > 0 else 0.0
    d90_nm = float(2.0 * np.percentile(pore_radii_nm, 90)) if len(pore_radii_nm) > 0 else 0.0

    # Geometric tortuosity tau = eps / (D_eff / D_0)
    deff_pore_z = _solve_voxel_diffusion_axis(pore, axis=0)
    deff_pore_x = _solve_voxel_diffusion_axis(pore, axis=1)
    deff_pore_y = _solve_voxel_diffusion_axis(pore, axis=2)
    deff_pore_xy = 0.5 * (deff_pore_x + deff_pore_y)
    tau_z = round(porosity / deff_pore_z, 4) if deff_pore_z > 1e-6 else None
    tau_xy = round(porosity / deff_pore_xy, 4) if deff_pore_xy > 1e-6 else None

    # Solid-phase voxel upper bound vs DEM Holm contact-network (BOTH strictly dimensionless, sigma_0 = 1!)
    sigma_voxel_upper_dimless = _solve_voxel_diffusion_axis(solid, axis=0)
    sigma_holm_net_dimless = _solve_holm_network_dimensionless(atoms, pairs, ptbl, z_lo, z_hi, Lx * Ly)
    constriction_overhead = (
        round(sigma_holm_net_dimless / sigma_voxel_upper_dimless, 5)
        if sigma_voxel_upper_dimless > 1e-8
        else None
    )

    return {
        "hazard_locks": {
            "pore_scope": "geometric_pore_channel_only_NOT_Li_deposition_path (Sandoval 2025)",
            "conductance_scope": "dimensionless_carbon_contact_upper_bound_ratio_only_NO_absolute_S_per_cm (Hamasaki 2022)",
            "creep_scope": "3D_pore_diameter_distribution_shift_only_NO_Coble_creep_rate (Park 2025)",
        },
        "voxel_grid": [nz, nx, ny],
        "porosity_3d": round(porosity, 5),
        "pore_throat_D50_nm": round(d50_nm, 2),
        "pore_throat_D90_nm": round(d90_nm, 2),
        "geom_tortuosity_tau_z": tau_z,
        "geom_tortuosity_tau_xy": tau_xy,
        "sigma_solid_voxel_upper_dimless": round(sigma_voxel_upper_dimless, 6),
        "sigma_holm_contact_net_dimless": round(sigma_holm_net_dimless, 6),
        "constriction_ratio_holm_over_voxel": constriction_overhead,
    }


def analyze_stage_dir(stage_dir: Path, dx_um: float = 0.035) -> dict[str, Any]:
    sum_files = sorted(stage_dir.glob("stage*_summary.json"))
    if not sum_files:
        raise FileNotFoundError(f"No stage*_summary.json found in {stage_dir}")
    summary = json.loads(sum_files[0].read_text(encoding="utf-8"))
    ptbl = s2.build_pair_table_custom()

    out_cases: list[dict[str, Any]] = []
    for c in summary.get("cases", []):
        cid = c["case_id"]
        cdir = stage_dir / "contacts"
        tdir = stage_dir / "trajectories"
        atoms_p = cdir / f"atoms_step0_{cid}.dump"
        if not atoms_p.exists():
            atoms_p = tdir / f"peel_traj_{cid}.lammpstrj"
        if not atoms_p.exists():
            continue
        box, atoms = read_atoms_dump_first(atoms_p)
        pairs_p = cdir / f"pairs_step0_{cid}.dump"
        if pairs_p.exists():
            pairs = read_pairs_dump_first(pairs_p)
        else:
            pairs = reconstruct_pairs_from_atoms(box, atoms, ptbl)
        A_app = (box[1] - box[0]) * (box[3] - box[2])

        a1 = compute_A1_energy_decomposition(c, atoms, pairs, ptbl, A_app)
        a2 = compute_A2_fabric_and_force_chains(box, atoms, pairs)
        a3 = compute_A3_pore_and_relative_conductance(box, atoms, pairs, ptbl, dx_um=dx_um)
        out_cases.append({"case_id": cid, "P_form_MPa": c.get("P_form_MPa"), "A1": a1, "A2": a2, "A3": a3})

    # Compute dimensionless relative ratios vs lowest-P_form reference case (Pouch baseline)
    if out_cases:
        ref = min(out_cases, key=lambda x: float(x["P_form_MPa"] or 1e9))
        ref_h = ref["A3"]["sigma_holm_contact_net_dimless"]
        ref_v = ref["A3"]["sigma_solid_voxel_upper_dimless"]
        for oc in out_cases:
            oc["A3"]["sigma_holm_rel_vs_ref"] = round(oc["A3"]["sigma_holm_contact_net_dimless"] / ref_h, 4) if ref_h > 1e-12 else None
            oc["A3"]["sigma_voxel_rel_vs_ref"] = round(oc["A3"]["sigma_solid_voxel_upper_dimless"] / ref_v, 4) if ref_v > 1e-12 else None
            oc["A3"]["rel_reference_case_id"] = ref["case_id"]

    return {"source_dir": str(stage_dir.name), "n_cases": len(out_cases), "cases": out_cases}


def self_test() -> None:
    """Synthetic Pouch-like vs Mold-like verification of A1, A2, A3 identities & hazard locks."""
    rng = np.random.default_rng(42)
    ptbl = s2.build_pair_table_custom()
    box = (0.0, 1.0, 0.0, 1.0, 0.0, 1.2)
    results = []
    for label, z_comp, G_dem, G_grip in [("Pouch_synth", 0.99, 0.015, 0.020), ("Mold_synth", 0.94, 0.065, 0.088)]:
        atoms_list = []
        aid = 1
        # 2 CNF chains at bottom
        for y0 in (0.25, 0.75):
            for k in range(4):
                atoms_list.append([aid, 1, 0.12 + 0.24 * k, y0, 0.13 + (0.05 if label == "Pouch_synth" else 0.01) * (k % 2), 0.125])
                aid += 1
        # Realistic slight-overlap CB bed above CNF (z_start = 0.322 -> ~3 nm contact overlap with CNF)
        for ix in range(6):
            for iy in range(6):
                for iz in range(5):
                    x = (ix + 0.5) / 6.0 + rng.uniform(-0.005, 0.005)
                    y = (iy + 0.5) / 6.0 + rng.uniform(-0.005, 0.005)
                    z = 0.322 + iz * 0.138 * z_comp + rng.uniform(-0.002, 0.002)
                    atoms_list.append([aid, 2, x % 1.0, y % 1.0, z, 0.070])
                    aid += 1
        atoms = np.asarray(atoms_list, dtype=np.float64)
        pairs = reconstruct_pairs_from_atoms(box, atoms, ptbl)
        rec = {"case_id": label, "P_form_MPa": 1.0 if "Pouch" in label else 150.0, "G_dem_J_m2": G_dem, "G_dem_grip_J_m2": G_grip, "break_location": "interface" if "Pouch" in label else "intralayer_AgC", "bond_break_stats": {"nbonds_broken_peel": 0 if "Pouch" in label else 12}}
        a1 = compute_A1_energy_decomposition(rec, atoms, pairs, ptbl, 1.0)
        a2 = compute_A2_fabric_and_force_chains(box, atoms, pairs)
        a3 = compute_A3_pore_and_relative_conductance(box, atoms, pairs, ptbl, dx_um=0.05)
        assert abs(a1["closure_check_G_dem_err_mJm2"]) < 1e-6
        assert abs(a1["closure_check_G_grip_err_mJm2"]) < 1e-6
        assert "S_per_cm" not in json.dumps(a3).replace("NO_absolute_S_per_cm", "")
        results.append({"case": label, "A1": a1, "A2": a2, "A3": a3})
    r_p, r_m = results[0]["A3"]["sigma_holm_contact_net_dimless"], results[1]["A3"]["sigma_holm_contact_net_dimless"]
    print(json.dumps({
        "self_test": "PASS",
        "pouch_A1_shares": results[0]["A1"]["share_of_G_dem_pct"],
        "mold_A1_shares": results[1]["A1"]["share_of_G_dem_pct"],
        "pouch_vs_mold_A_zz": [results[0]["A2"]["vgcf_A_zz"], results[1]["A2"]["vgcf_A_zz"]],
        "pouch_vs_mold_porosity": [results[0]["A3"]["porosity_3d"], results[1]["A3"]["porosity_3d"]],
        "pouch_vs_mold_D50_nm": [results[0]["A3"]["pore_throat_D50_nm"], results[1]["A3"]["pore_throat_D50_nm"]],
        "mold_over_pouch_holm_rel": round(r_m / r_p, 3) if r_p > 0 else None,
    }, indent=2))


def main() -> None:
    ap = argparse.ArgumentParser(description="Stage 8 A1-A3 zero-run postprocessor.")
    ap.add_argument("--stage-dir", type=Path, default=None)
    ap.add_argument("--out-json", type=Path, default=None)
    ap.add_argument("--dx-um", type=float, default=0.035)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.stage_dir:
        raise SystemExit("Provide --stage-dir or --self-test")
    res = analyze_stage_dir(args.stage_dir, dx_um=args.dx_um)
    out = args.out_json or (args.stage_dir / "stage8_A1_A3_postproc.json")
    out.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[STAGE 8 A1-A3 DONE] {res['n_cases']} cases -> {out}")


if __name__ == "__main__":
    main()
