#!/usr/bin/env python3
"""
REQ03B-R2-1207 (Li6PS5Cl 1 um GB Track B) — 54-Run G-O Pellet DEM Suite Runner.

Strictly obeys:
  - docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md (r2, §3-1..§3-6, §4-2)
  - REQ03B-R2-P2-01: sign-corrected pure virial (`c_pvir[1],[2]`) manual `change_box` lateral sigma_xx=sigma_yy=0 control
  - REQ03B-R2-P2-02: `fix nve/bpm/sphere all` + `fix setforce NULL NULL 0.0` + `velocity set NULL NULL +-vz` + `pair_style zero 1.5`
  - REQ03B-R2-P3-01: unified 2R=1.0 um threshold for bond creation & `n_nb_overlap_never`
  - REQ03B-R2-P3-02: L0=12 um (standard) and L0=24 um (2x box sensitivity)
"""
from __future__ import annotations

import argparse
import concurrent.futures
import contextlib
import csv
import hashlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter, deque
from pathlib import Path
from typing import Optional

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from req03_trackb_bpm_mapping import (
    XIE2024_TABLE_S3,
    analyze_nonbonded_and_closure,
    map_bpm_bond,
)

STOICH_FORMATS = [r for r in XIE2024_TABLE_S3 if r["stoich"] == "stoich"]  # 3 formats: 0.11, 0.28, 0.56
ALL11_FORMATS = list(XIE2024_TABLE_S3)
W_CMEAN_A1 = sum(r["W_sep"] for r in STOICH_FORMATS) / len(STOICH_FORMATS)  # 0.95/3
W_CMEAN_A3 = sum(r["W_sep"] for r in ALL11_FORMATS) / len(ALL11_FORMATS)    # 5.25/11


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _mc_union_porosity(pos: np.ndarray, R: float, lx: float, ly: float, lz: float, n_mc: int = 160000, seed: int = 777) -> float:
    """Exact sphere-union Monte Carlo porosity in [0, lx] x [0, ly] x [0, lz] (periodic x, y; bounded z)."""
    rng = np.random.default_rng(seed)
    pts = np.empty((n_mc, 3), dtype=np.float64)
    pts[:, 0] = rng.uniform(0.0, lx, n_mc)
    pts[:, 1] = rng.uniform(0.0, ly, n_mc)
    pts[:, 2] = rng.uniform(0.0, lz, n_mc)

    cell = max(R * 1.05, 0.5)
    nx = max(1, int(math.floor(lx / cell)))
    ny = max(1, int(math.floor(ly / cell)))
    nz = max(1, int(math.floor(lz / cell)))
    dx_c, dy_c, dz_c = lx / nx, ly / ny, lz / nz

    # Bin spheres into spatial cells
    sx = np.clip((pos[:, 0] / dx_c).astype(int), 0, nx - 1)
    sy = np.clip((pos[:, 1] / dy_c).astype(int), 0, ny - 1)
    sz = np.clip((pos[:, 2] / dz_c).astype(int), 0, nz - 1)
    cell_id = (sx * ny + sy) * nz + sz
    order = np.argsort(cell_id)
    sorted_pos = pos[order]
    counts = np.bincount(cell_id, minlength=nx * ny * nz)
    starts = np.zeros(nx * ny * nz + 1, dtype=int)
    np.cumsum(counts, out=starts[1:])

    px = np.clip((pts[:, 0] / dx_c).astype(int), 0, nx - 1)
    py = np.clip((pts[:, 1] / dy_c).astype(int), 0, ny - 1)
    pz = np.clip((pts[:, 2] / dz_c).astype(int), 0, nz - 1)

    inside = np.zeros(n_mc, dtype=bool)
    R2 = R * R
    # Check 27 neighboring cells
    p_cell = (px * ny + py) * nz + pz
    p_order = np.argsort(p_cell)
    p_counts = np.bincount(p_cell, minlength=nx * ny * nz)
    p_starts = np.zeros(nx * ny * nz + 1, dtype=int)
    np.cumsum(p_counts, out=p_starts[1:])

    for ix in range(nx):
        for iy in range(ny):
            for iz in range(nz):
                cid = (ix * ny + iy) * nz + iz
                ps, pe = p_starts[cid], p_starts[cid + 1]
                if ps == pe:
                    continue
                p_idx = p_order[ps:pe]
                q = pts[p_idx]
                loc_in = np.zeros(len(p_idx), dtype=bool)
                for ox in (-1, 0, 1):
                    jx = (ix + ox) % nx
                    for oy in (-1, 0, 1):
                        jy = (iy + oy) % ny
                        for oz in (-1, 0, 1):
                            jz = iz + oz
                            if jz < 0 or jz >= nz:
                                continue
                            ncid = (jx * ny + jy) * nz + jz
                            ss, se = starts[ncid], starts[ncid + 1]
                            if ss == se:
                                continue
                            s_blk = sorted_pos[ss:se]
                            rem = ~loc_in
                            if not np.any(rem):
                                break
                            qr = q[rem]
                            ddx = qr[:, None, 0] - s_blk[None, :, 0]
                            ddx -= lx * np.round(ddx / lx)
                            ddy = qr[:, None, 1] - s_blk[None, :, 1]
                            ddy -= ly * np.round(ddy / ly)
                            ddz = qr[:, None, 2] - s_blk[None, :, 2]
                            hit = np.any(ddx * ddx + ddy * ddy + ddz * ddz <= R2, axis=1)
                            loc_in[rem] = hit
                inside[p_idx] = loc_in

    return float(1.0 - np.mean(inside))


def _find_overlapping_pairs(pos: np.ndarray, R: float, lx: float, ly: float) -> list[tuple[int, int, float, float, float, float]]:
    """Return all pairs (i, j, r, a, nx, ny, nz) with r < 2R under periodic x, y and open z."""
    n = pos.shape[0]
    two_R = 2.0 * R
    cell = max(two_R * 1.02, 1.02)
    nx = max(1, int(math.floor(lx / cell)))
    ny = max(1, int(math.floor(ly / cell)))
    lz = float(np.max(pos[:, 2]) - np.min(pos[:, 2]) + 2.0 * R)
    z0 = float(np.min(pos[:, 2]) - R)
    nz = max(1, int(math.floor(lz / cell)))
    dx_c, dy_c, dz_c = lx / nx, ly / ny, lz / nz

    buckets: dict[tuple[int, int, int], list[int]] = {}
    coords = []
    for i in range(n):
        ix = int(pos[i, 0] / dx_c) % nx
        iy = int(pos[i, 1] / dy_c) % ny
        iz = min(nz - 1, max(0, int((pos[i, 2] - z0) / dz_c)))
        coords.append((ix, iy, iz))
        buckets.setdefault((ix, iy, iz), []).append(i)

    pairs = []
    seen = set()
    two_R2 = two_R * two_R
    for i in range(n):
        ix, iy, iz = coords[i]
        xi, yi, zi = pos[i]
        for ox in (-1, 0, 1):
            jx = (ix + ox) % nx
            for oy in (-1, 0, 1):
                jy = (iy + oy) % ny
                for oz in (-1, 0, 1):
                    jz = iz + oz
                    if jz < 0 or jz >= nz:
                        continue
                    for j in buckets.get((jx, jy, jz), ()):
                        if j <= i:
                            continue
                        key = (i, j)
                        if key in seen:
                            continue
                        seen.add(key)
                        dx = pos[j, 0] - xi
                        dx -= lx * round(dx / lx)
                        dy = pos[j, 1] - yi
                        dy -= ly * round(dy / ly)
                        dz = pos[j, 2] - zi
                        r2 = dx * dx + dy * dy + dz * dz
                        if 1e-12 < r2 < two_R2:
                            r = math.sqrt(r2)
                            a = math.sqrt(max(0.0, R * R - 0.25 * r2))
                            pairs.append((i + 1, j + 1, r, a, dz / r))
    return pairs


def generate_go_geometry(
    lmp_bin: str,
    cache_path: Path,
    geom_seed: int,
    L0_um: float = 12.0,
    target_porosity: float = 0.115,
    R_target: float = 0.5,
) -> dict:
    """Generate & cache a G-O sphere packing (random jammed -> uniform radius expansion -> 1/lambda rescale to R=0.5 um)."""
    if cache_path.is_file():
        return json.loads(cache_path.read_text(encoding="utf-8"))

    t0 = time.time()
    n_p = int(round(0.64 * (L0_um ** 3) / ((4.0 / 3.0) * math.pi * (R_target ** 3))))
    rng = np.random.default_rng(geom_seed)
    # Initial random positions inside [0, L0] x [0, L0] x [R_target, L0 - R_target]
    init_pos = np.empty((n_p, 3), dtype=np.float64)
    init_pos[:, 0] = rng.uniform(0.0, L0_um, n_p)
    init_pos[:, 1] = rng.uniform(0.0, L0_um, n_p)
    init_pos[:, 2] = rng.uniform(R_target, L0_um - R_target, n_p)

    # Relax overlaps with soft repulsion + Hertz at R_target in LAMMPS (geometry-only stage; zero residual stress kept)
    with tempfile.TemporaryDirectory(prefix=f"go_pack_s{geom_seed}_") as td:
        data_p = Path(td) / "init.data"
        lines = [
            "G-O initial packing\n",
            f"{n_p} atoms\n1 atom types\n",
            f"0.0 {L0_um:.12f} xlo xhi\n0.0 {L0_um:.12f} ylo yhi\n0.0 {L0_um:.12f} zlo zhi\n",
            "\nAtoms # sphere\n\n",
        ]
        for i in range(n_p):
            lines.append(f"{i+1} 1 {2.0*R_target:.6f} 1.64 {init_pos[i,0]:.10f} {init_pos[i,1]:.10f} {init_pos[i,2]:.10f}\n")
        data_p.write_text("".join(lines), encoding="utf-8", newline="\n")

        deck = f"""units micro
dimension 3
boundary p p f
atom_style sphere
atom_modify map yes
comm_modify vel yes cutoff 2.5
read_data init.data

pair_style soft 1.02
pair_coeff * * 0.0 1.02
variable pref equal ramp(0.0,5.0e5)
fix fadapt all adapt 1 pair soft a * * v_pref

fix wlo all wall/gran hertz/history 2.0e6 NULL 2.0e3 NULL 0.0 0 zplane 0.0 {L0_um:.12f}
fix integ all nve/sphere
fix damp all viscous 2.0e3
timestep 1.0e-4
run 3000

unfix fadapt
pair_style granular
pair_coeff * * hertz/material 2.206e7 1.0e-3 0.356 tangential linear_nohistory 0.0 0.0 damping viscoelastic
fix damp2 all viscous 5.0e3
timestep 2.0e-5
run 4000

write_dump all custom packed.dump id x y z modify sort id
"""
        in_p = Path(td) / "in.pack"
        in_p.write_text(deck, encoding="utf-8", newline="\n")
        proc = subprocess.run([lmp_bin, "-log", "none", "-in", str(in_p)], cwd=td, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"G-O pack failed:\n{proc.stdout}\n{proc.stderr}")

        # Parse packed.dump
        dl = (Path(td) / "packed.dump").read_text(encoding="utf-8").splitlines()
        idx_atoms = next(i for i, l in enumerate(dl) if l.startswith("ITEM: ATOMS")) + 1
        pos = np.empty((n_p, 3), dtype=np.float64)
        for ln in dl[idx_atoms : idx_atoms + n_p]:
            sp = ln.split()
            aid = int(sp[0]) - 1
            pos[aid, 0] = float(sp[1]) % L0_um
            pos[aid, 1] = float(sp[2]) % L0_um
            pos[aid, 2] = float(sp[3])

    # Bisect uniform radius expansion lambda until exact-union MC porosity == target_porosity (11.5%)
    lo_lam, hi_lam = 1.02, 1.40
    best_lam, best_por = 1.20, 0.12
    for _ in range(14):
        mid = 0.5 * (lo_lam + hi_lam)
        por = _mc_union_porosity(pos, R_target * mid, L0_um, L0_um, L0_um, n_mc=120000, seed=geom_seed + 99)
        best_lam, best_por = mid, por
        if por > target_porosity:
            lo_lam = mid
        else:
            hi_lam = mid
    # High-accuracy final MC check (200k points)
    final_por = _mc_union_porosity(pos, R_target * best_lam, L0_um, L0_um, L0_um, n_mc=200000, seed=geom_seed + 199)

    # Global rescale by 1/lambda -> exact R = 0.5 um, final box L_final = L0 / lambda (§3-1)
    scale = 1.0 / best_lam
    pos_s = pos * scale
    L_final = L0_um * scale
    # Shift z cleanly so min(z) >= 0.0 and record z_lo / z_hi
    zmin = float(np.min(pos_s[:, 2]))
    pos_s[:, 2] -= zmin
    Lz_final = float(np.max(pos_s[:, 2])) + 2.0 * R_target  # generous non-periodic z padding inside box
    # Shift up by R_target so particles sit inside [R_target, L_final - R_target]
    pos_s[:, 2] += R_target
    Lz_box = float(np.max(pos_s[:, 2]) + R_target)

    pairs = _find_overlapping_pairs(pos_s, R_target, L_final, L_final)
    a_vals = [p[3] for p in pairs]
    geom = {
        "geom_seed": geom_seed,
        "L0_um": L0_um,
        "lambda_expand": best_lam,
        "radius_rescale_factor": scale,
        "box_final_um": L_final,
        "lz_bed_um": Lz_box,
        "porosity_pct": final_por * 100.0,
        "porosity_definition": "exact_union_MC_box_200k",
        "n_particles": n_p,
        "n_bonds": len(pairs),
        "coord_Z_mean": 2.0 * len(pairs) / n_p,
        "a_mean_um": float(np.mean(a_vals)),
        "a_max_um": float(np.max(a_vals)),
        "a_min_um": float(np.min(a_vals)),
        "gen_elapsed_s": round(time.time() - t0, 2),
        "positions": pos_s.tolist(),
        "pairs": pairs,  # [i1, j1, r0_um, a_um, nz]
    }
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(geom), encoding="utf-8", newline="\n")
    print(f"[G-O] seed={geom_seed} L0={L0_um} -> lam={best_lam:.4f} L_fin={L_final:.3f}um por={final_por*100:.2f}% Np={n_p} Nb={len(pairs)} Z={2*len(pairs)/n_p:.2f} a_mean={np.mean(a_vals):.3f} a_max={np.max(a_vals):.3f} ({geom['gen_elapsed_s']}s)")
    return geom


def _assign_bond_formats(
    pairs: list,
    arm: str,
    assign_seed: int,
    W_scale: float = 1.0,
) -> tuple[list[str], list[float]]:
    """Assign (format_id, W_Jm2) to every bond according to §3-3."""
    nb = len(pairs)
    rng = np.random.default_rng(assign_seed * 10007 + 31)
    if arm == "C-mean_A1":
        return ["C-mean_A1"] * nb, [W_CMEAN_A1 * W_scale] * nb
    if arm == "C-mean_A3":
        return ["C-mean_A3"] * nb, [W_CMEAN_A3 * W_scale] * nb
    if arm == "C-bulk":
        return ["C-bulk_Wf043"] * nb, [0.43 * W_scale] * nb
    if arm == "A1":
        idx = rng.integers(0, len(STOICH_FORMATS), size=nb)
        return [STOICH_FORMATS[k]["gb_id"] for k in idx], [STOICH_FORMATS[k]["W_sep"] * W_scale for k in idx]
    if arm == "A3":
        idx = rng.integers(0, len(ALL11_FORMATS), size=nb)
        return [ALL11_FORMATS[k]["gb_id"] for k in idx], [ALL11_FORMATS[k]["W_sep"] * W_scale for k in idx]
    if arm in ("A2+", "A2-"):
        # Rank bonds by |n_z|; assign weakest stoich (xie_111_stoich, W=0.11) to top 1/3 (A2+) or bottom 1/3 (A2-)
        abs_nz = np.array([abs(p[4]) for p in pairs], dtype=np.float64)
        order = np.argsort(abs_nz)
        n_weak = nb // 3
        weak_set = set(order[-n_weak:].tolist()) if arm == "A2+" else set(order[:n_weak].tolist())
        other = [r for r in STOICH_FORMATS if r["gb_id"] != "xie_111_stoich"]  # 0.28, 0.56
        fids, ws = [], []
        for k in range(nb):
            if k in weak_set:
                fids.append("xie_111_stoich")
                ws.append(0.11 * W_scale)
            else:
                ch = other[int(rng.integers(0, len(other)))]
                fids.append(ch["gb_id"])
                ws.append(ch["W_sep"] * W_scale)
        return fids, ws
    raise ValueError(f"Unknown arm: {arm}")


def _write_pellet_data_and_coeffs(
    td: Path,
    geom: dict,
    fids: list[str],
    ws: list[float],
    E_GPa: float,
    nu: float,
    r_s: float,
    law_form: str,
    Kn_law: str,
    zeta_damp: float,
    n_a_bins: int = 80,
) -> tuple[Path, list[str], dict]:
    """Write LAMMPS bpm/sphere data file + bond_coeff lines with fine a-binning (exact a_bin tracked per bond)."""
    pos = geom["positions"]
    pairs = geom["pairs"]
    L = geom["box_final_um"]
    Lz = geom["lz_bed_um"]
    R = 0.5
    rho = 1.64

    a_arr = np.array([p[3] for p in pairs], dtype=np.float64)
    a_lo = max(1e-3, float(np.min(a_arr)))
    a_hi = min(0.495, float(np.max(a_arr)))
    edges = np.linspace(a_lo, a_hi + 1e-9, n_a_bins + 1)
    centers = 0.5 * (edges[:-1] + edges[1:])

    # Map unique (bin_idx, round(W, 8)) -> bond_type (1..N_btypes)
    type_map: dict[tuple[int, float], int] = {}
    type_params: dict[int, object] = {}
    bond_records = []  # (i, j, btype, r0, u_c, f_rc, fid, W)

    for idx, (i1, j1, r0, a_val, nz) in enumerate(pairs):
        bidx = int(np.clip(np.searchsorted(edges, a_val, side="right") - 1, 0, n_a_bins - 1))
        a_bin = float(centers[bidx])
        w_val = float(ws[idx])
        key = (bidx, round(w_val, 8))
        if key not in type_map:
            bt = len(type_map) + 1
            type_map[key] = bt
            type_params[bt] = map_bpm_bond(
                E_GPa=E_GPa, nu=nu, R_um=R, a_um=a_bin, W_Jm2=w_val,
                rho_g_cm3=rho, r_s=r_s, law_form=law_form, smooth=False, Kn_law=Kn_law,
            )
        bt = type_map[key]
        bp = type_params[bt]
        bond_records.append((i1, j1, bt, r0, bp.u_c_um, bp.f_rc_micro, fids[idx], w_val, bp.k_r_micro, bp.A_b_um2))

    n_btypes = len(type_map)
    data_path = td / "pellet.data"
    out_lines = [
        "REQ03B-R2 G-O pellet bpm/sphere\n",
        f"{len(pos)} atoms\n{len(bond_records)} bonds\n",
        f"1 atom types\n{n_btypes} bond types\n",
        f"0.0 {L:.12f} xlo xhi\n0.0 {L:.12f} ylo yhi\n{-2.0:.6f} {Lz+4.0:.12f} zlo zhi\n",
        "\nAtoms # bpm/sphere\n\n",
    ]
    # atom_style bpm/sphere format: atom-ID molecule-ID atom-type diameter density x y z
    for idx, (x, y, z) in enumerate(pos, 1):
        out_lines.append(f"{idx} 1 1 {2.0*R:.8f} {rho:.6f} {x:.10f} {y:.10f} {z:.10f}\n")
    out_lines.append("\nBonds\n\n")
    for b_id, (i1, j1, bt, *_rest) in enumerate(bond_records, 1):
        out_lines.append(f"{b_id} {bt} {i1} {j1}\n")
    data_path.write_text("".join(out_lines), encoding="utf-8", newline="\n")

    coeff_lines = []
    max_kr = 0.0
    min_Tb_ns = float("inf")
    frc_list = []
    for bt in range(1, n_btypes + 1):
        bp = type_params[bt]
        if bp.k_r_micro > max_kr:
            max_kr = bp.k_r_micro
            min_Tb_ns = bp.T_b_ns
        # Critical damping for radial/shear/twist/bend in `units micro`
        if zeta_damp > 0.0:
            gr = zeta_damp * 2.0 * math.sqrt(bp.m_red_pg * bp.k_r_micro)
            gs = zeta_damp * 2.0 * math.sqrt(bp.m_red_pg * bp.k_s_micro)
            # Rotational inertia I = 0.4 * m * R^2, I_red = 0.5 * I
            I_red = 0.2 * bp.m_particle_pg * (R * R)
            gt = zeta_damp * 2.0 * math.sqrt(I_red * bp.k_t_micro)
            gb = zeta_damp * 2.0 * math.sqrt(I_red * bp.k_b_micro)
        else:
            gr = gs = gt = gb = 0.0
        coeff_lines.append(
            f"bond_coeff {bt} {bp.k_r_micro:.12e} {bp.k_s_micro:.12e} {bp.k_t_micro:.12e} {bp.k_b_micro:.12e} "
            f"{bp.f_rc_micro:.12e} {bp.f_sc_micro:.12e} {bp.tau_tc_micro:.12e} {bp.tau_bc_micro:.12e} "
            f"{gr:.8e} {gs:.8e} {gt:.8e} {gb:.8e}"
        )
    for rec in bond_records:
        frc_list.append(rec[5])

    meta = {
        "n_btypes": n_btypes,
        "max_kr_micro": max_kr,
        "T_b_min_ns": min_Tb_ns,
        "f_rc_med_micro": float(np.median(frc_list)),
        "bond_records": bond_records,
    }
    return data_path, coeff_lines, meta


def run_dt_energy_precheck(lmp_bin: str, geom: dict, Kn_law: str = "flat_punch", keep_dir: Optional[Path] = None) -> dict:
    """§3-6 aggregate energy conservation check (zero damping, zero loading, 10k steps, rel fluct <= 1e-3).

    keep_dir (REQ03B rerun): run in that folder with log files kept; None = temporary folder (d94c55861 behaviour).
    """
    fids, ws = _assign_bond_formats(geom["pairs"], "C-mean_A1", 1)
    with (_KeepDir(keep_dir) if keep_dir is not None else tempfile.TemporaryDirectory(prefix=f"req03_dt_{Kn_law}_")) as td_s:
        td = Path(td_s)
        _, coeff_lines, meta = _write_pellet_data_and_coeffs(
            td, geom, fids, ws, E_GPa=22.06, nu=0.356, r_s=1.0,
            law_form="linear_brittle_energy_equivalent", Kn_law=Kn_law, zeta_damp=0.0,
        )
        Tb_min_us = meta["T_b_min_ns"] * 1e-3
        trials = []
        chosen = None
        for div in (100, 200, 400):
            dt_us = Tb_min_us / float(div)
            deck = f"""units micro
dimension 3
boundary p p f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff 3.0
special_bonds lj 0.0 1.0 1.0 coul 1.0 1.0 1.0
read_data pellet.data extra/special/per/atom 40
set group all quat 1 0 0 0
pair_style zero 1.5
pair_coeff * *
bond_style bpm/rotational overlay/pair no smooth no break yes frame average
{chr(10).join(coeff_lines)}
neighbor 0.5 bin
neigh_modify delay 0 every 1 check no
fix integ all nve/bpm/sphere
timestep {dt_us:.15e}
run 0
velocity all create 1.0e5 12345 dist gaussian
compute ke all ke
compute er all erotate/sphere
compute pe all pe
variable st equal step
variable etot equal c_ke+c_er+c_pe
variable n_ke equal c_ke+c_er
variable n_pe equal c_pe
fix out all print 100 "${{st}} ${{n_ke}} ${{n_pe}} ${{etot}}" file echeck_{div}.txt screen no title "step ke_plus_er pe etot"
thermo 0
run 10000
"""
            in_p = td / f"in_dt_{div}.lmp"
            in_p.write_text(deck, encoding="utf-8", newline="\n")
            in_arg = in_p.name if keep_dir is not None else str(in_p)
            proc = subprocess.run([lmp_bin, "-log", (f"log_dt_{div}.lammps" if keep_dir is not None else "none"),
                                   "-in", in_arg], cwd=td, capture_output=True, text=True)
            if keep_dir is not None:
                (td / f"stdout_dt_{div}.txt").write_text(proc.stdout, encoding="utf-8", newline="\n")
            if proc.returncode != 0:
                trials.append({"div": div, "dt_ps": dt_us * 1e6, "rc": proc.returncode, "fluct": None})
                continue
            rows = [list(map(float, l.split())) for l in (td / f"echeck_{div}.txt").read_text().splitlines()[1:] if l.strip()]
            etots = [r[3] for r in rows]
            emin, emax = min(etots), max(etots)
            fluct = (emax - emin) / abs(emin) if abs(emin) > 0 else float("inf")
            trials.append({"div": div, "dt_ps": dt_us * 1e6, "rc": 0, "fluct": fluct, "pass": fluct <= 1e-3})
            if chosen is None and fluct <= 1e-3:
                chosen = {"div": div, "dt_us": dt_us, "dt_ps": dt_us * 1e6, "fluct": fluct, "dt_basis": f"energy_check_Tbmin_over_{div}" + ("_own_kr" if Kn_law == "bpm_E_over_d" else "")}
        if chosen is None:
            # fallback to /400 if still slightly above
            div = 400
            dt_us = Tb_min_us / 400.0
            chosen = {"div": div, "dt_us": dt_us, "dt_ps": dt_us * 1e6, "fluct": trials[-1]["fluct"], "dt_basis": "energy_check_Tbmin_over_400_fallback"}
        return {"Kn_law": Kn_law, "T_b_min_ns": meta["T_b_min_ns"], "trials": trials, "chosen": chosen}


# ---------------------------------------------------------------------------
# REQ03B rerun (2026-12-09) — registered definitions · raw retention · opt-in dynamics
#   fix plan     docs/reviews/req03b_xchk_fix_plan_20261208.md (first author 12-08: Q1-Q10 as recommended)
#   registration docs/reviews/req03b_rerun_registration_20261209.md (draft · result 0)
#   tests        scripts/test_req03b_rerun_runner.py
# A spec WITHOUT a "rerun" key and without the dynamics keys (vz_lin_height · ctrl_volume · zeta_damp) runs the
# d94c55861 deck and writes the d94c55861 JSON, byte for byte (only elapsed_s differs).  spec["rerun"] = record
# mode: the same dynamics lines + recording lines only, the LAMMPS folder is kept (raw/<run_id>/), the main JSON
# keeps the executed (legacy) definitions, and the registered definitions go to registered/<run_id>.json.
# ---------------------------------------------------------------------------
REG_DEFS = {
    "version": "req03b_rerun_reg_v1",
    "registration": "docs/reviews/req03b_rerun_registration_20261209.md",
    "eps_cap_runner_strain": 3.0e-4,   # E_eff window cap on the runner strain dz / H_eff (= the executed window rows)
    "min_eeff_points": 4,              # fewer points before the first break -> E_eff and lateral QC = N/A (no clamp)
    "sig_floor_MPa": 2.0,              # fixed small-strain exclusion for the lateral ratio (all runs · all rows)
    "lat_tol": 0.01,                   # |sigma_xx|, |sigma_yy| <= 1 % |sigma_zz| (registration r2 §3-1)
    "min_lat_steps": 3,                # fewer checked steps -> lateral verdict N/A (never pass)
    "sens_floors_MPa": [1.0, 3.0],     # reported only (not judged)
    "bond_rec_every": 100,             # registered compression-break and engpot record (registration r2 §3-4)
    "pos_rec_every": 200,              # readout frames: sigma_init · sigma_peak · separation · unload end
    "gauge_primary": "H_free",         # E_eff primary gauge height (fix plan Q5)
    "lateral_denominator": "bed_volume",
}
DETERMINISM_PAIRS = (("SENS_LEFM_A1", "SENS_W2p0_A1"), ("SENS_LEFM_Cmean", "SENS_W2p0_Cmean"))
DETERMINISM_FILES = ("in.pellet", "pellet.data", "trace.txt", "bond.dump", "bond100.dump", "pos.dump", "posfine.dump")
RAW_GZIP = ("bond.dump", "bond100.dump", "pos.dump", "posfine.dump")
_VZ_LIN_HEIGHTS = ("H_eff", "H_free")
_CTRL_VOLUMES = ("box", "bed")


class _KeepDir:
    """Context manager: a fresh persistent folder (raw/<run_id>/) used instead of a TemporaryDirectory."""

    def __init__(self, path: Path):
        self.path = Path(path)

    def __enter__(self) -> str:
        if self.path.exists():
            shutil.rmtree(self.path)
        self.path.mkdir(parents=True)
        return str(self.path)

    def __exit__(self, *exc) -> bool:
        return False


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _gzip_deterministic(src: Path) -> Path:
    """src -> src.gz (gzip header without file name and with mtime 0, so equal content gives equal bytes)."""
    import gzip

    dst = src.with_name(src.name + ".gz")
    with src.open("rb") as fi, dst.open("wb") as fo:
        with gzip.GzipFile(filename="", mode="wb", fileobj=fo, compresslevel=6, mtime=0) as gz:
            for chunk in iter(lambda: fi.read(1 << 20), b""):
                gz.write(chunk)
    src.unlink()
    return dst


def _write_sha256sums(folder: Path) -> str:
    lines = [f"{_sha256_file(p)}  {p.name}" for p in sorted(folder.iterdir(), key=lambda q: q.name)
             if p.is_file() and p.name != "SHA256SUMS"]
    (folder / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return _sha256_file(folder / "SHA256SUMS")


def _write_json_atomic(path: Path, obj: dict) -> None:
    """Atomic UTF-8 LF JSON writer (temp file + os.replace) so a mid-write SIGKILL never leaves partial JSON."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}.{threading.get_ident()}")
    try:
        tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def _sanitize_error(msg: str, extra_roots: tuple = ()) -> str:
    """Scrub absolute filesystem paths before writing failure metadata destined for public receipt bundles."""
    s = str(msg)
    for root in (*extra_roots, str(Path.home())):
        if root:
            s = s.replace(str(root), "<PATH>")
    s = re.sub(r"(?:[A-Za-z]:\\[^\s'\":]+|/(?:[^\s/'\":]+/){2,}[^\s'\":]*)", "<PATH>", s)
    return s[:300]


def group_trace_rows(raw_rows: list) -> list[dict]:
    """trace.txt rows in file order -> one group per step (adjacent rows of the same step).

    With `run N every 20 "change_box ..."` the same step is printed twice: at the end of a chunk (before
    change_box = 'pre') and at the setup of the next chunk (after change_box = 'post').  One row = 'single'.
    """
    groups: list[dict] = []
    for r in raw_rows:
        st = int(round(r[0]))
        if groups and groups[-1]["step"] == st:
            groups[-1]["rows"].append(r)
        else:
            groups.append({"step": st, "rows": [r]})
    for a, b in zip(groups, groups[1:]):
        if b["step"] <= a["step"]:
            raise ValueError(f"trace steps not increasing ({a['step']} -> {b['step']})")
    return groups


def _phased(rows: list) -> list[tuple[str, list]]:
    if len(rows) == 1:
        return [("single", rows[0])]
    out = [("pre", rows[0])]
    out += [("mid", r) for r in rows[1:-1]]
    out.append(("post", rows[-1]))
    return out


def eeff_window_registered(eps: list, nbk: list, eps_cap: float = REG_DEFS["eps_cap_runner_strain"],
                           min_points: int = REG_DEFS["min_eeff_points"]) -> dict:
    """Registered E_eff window on the post-row series: rows 0..min(first break - 1, cap) — N/A below min_points.

    Differs from the executed window (L743) only where that one clamps to 4 points across the first break.
    """
    import bisect

    n = len(eps)
    idx_first = next((i for i in range(n) if nbk[i] >= 1), None)
    idx_cap = bisect.bisect_right(list(eps), eps_cap) - 1
    end = idx_cap if idx_first is None else min(idx_first - 1, idx_cap)
    out = {"idx_first": idx_first, "idx_cap": idx_cap, "eps_cap_runner_strain": eps_cap, "min_points": min_points}
    if end + 1 < min_points or end < 0 or not (eps[end] > 1e-8):
        out.update(status="N/A", reason="fewer_points_than_registered_before_first_break_or_cap",
                   i_end=None, n_points=max(0, end + 1))
        return out
    out.update(status="ok", reason="", i_end=end, n_points=end + 1)
    return out


def registered_lateral_qc(groups_load: list[dict], i_cap: int, i_end: Optional[int], *, A0: float, Lz_bed: float,
                          dz_fn, sig_floor: float = REG_DEFS["sig_floor_MPa"], tol: float = REG_DEFS["lat_tol"],
                          min_steps: int = REG_DEFS["min_lat_steps"],
                          sens_floors=tuple(REG_DEFS["sens_floors_MPa"])) -> tuple[dict, dict, list[dict]]:
    """Registered lateral check: E_eff window rows (both change_box phases) with sigma_zz >= a fixed floor,
    lateral stress on the bed volume lx*ly*H_bed(t) (H_bed = Lz_bed + plate displacement), ratio per row.

    Returns (verdict, sensitivity, rows) — rows cover the cap window (index 0..i_cap) for the per-row CSV.
    """
    Lz_box = Lz_bed + 6.0
    rows: list[dict] = []
    for gi, g in enumerate(groups_load[: max(-1, i_cap) + 1]):
        st = g["step"]
        hb = Lz_bed + dz_fn(st)
        fac = Lz_box / hb
        in_win = i_end is not None and gi <= i_end
        for ph, r in _phased(g["rows"]):
            sig = 0.5 * (r[3] + r[4]) / A0 * 1e-3
            sxb = r[5] * 1e-3 * fac
            syb = r[6] * 1e-3 * fac
            if sig != 0.0:
                ratio = max(abs(sxb), abs(syb)) / abs(sig)
                ratio_box = max(abs(r[5]), abs(r[6])) * 1e-3 / abs(sig)
            else:
                ratio = ratio_box = float("inf")
            rows.append({"step": st, "phase": ph, "sigma_zz_MPa": sig, "sigma_xx_bed_MPa": sxb, "sigma_yy_bed_MPa": syb,
                         "H_bed_um": hb, "ratio_bed": ratio, "ratio_box": ratio_box, "in_window": int(in_win),
                         "checked": int(in_win and sig >= sig_floor)})
    verdict = {"status": "N/A", "reason": "", "basis": "bed_volume", "sig_floor_MPa": sig_floor, "tol": tol,
               "min_steps": min_steps, "rows_in_window": sum(r["in_window"] for r in rows), "rows_checked": 0,
               "steps_checked": 0, "max_ratio": None, "max_at_step": None, "max_at_phase": None,
               "n_rows_over_tol": None, "lateral_control_unmet_reg": None}
    if i_end is None:
        verdict["reason"] = "eeff_window_na"
        return verdict, {}, rows

    def _mx(sel):
        v = [r["ratio_bed"] for r in sel]
        return max(v) if v else None

    win = [r for r in rows if r["in_window"]]
    chk = [r for r in rows if r["checked"]]
    sens = {f"floor_{fl:g}MPa": _mx([r for r in win if r["sigma_zz_MPa"] >= fl]) for fl in sens_floors}
    sens["post_rows_only"] = _mx([r for r in chk if r["phase"] in ("post", "single")])
    sens["pre_rows_only"] = _mx([r for r in chk if r["phase"] == "pre"])
    sens["box_basis"] = max(r["ratio_box"] for r in chk) if chk else None
    verdict["rows_checked"] = len(chk)
    verdict["steps_checked"] = len({r["step"] for r in chk})
    if verdict["steps_checked"] < min_steps:
        verdict["reason"] = "fewer_checked_steps_than_registered"
        return verdict, sens, rows
    if not all(math.isfinite(r["ratio_bed"]) for r in chk):
        verdict["reason"] = "nonfinite_ratio"
        return verdict, sens, rows
    best = max(chk, key=lambda r: r["ratio_bed"])   # first maximal row in file order
    verdict.update(status="ok", max_ratio=best["ratio_bed"], max_at_step=best["step"], max_at_phase=best["phase"],
                   n_rows_over_tol=sum(1 for r in chk if r["ratio_bed"] > tol),
                   lateral_control_unmet_reg=bool(best["ratio_bed"] > tol))
    return verdict, sens, rows


def registered_work(rows_in_order: list, Lz_bed: float, dz_fn) -> tuple[list, list]:
    """Cumulative W_z and W_lat (fJ) over consecutive trace rows in file order.

    The box only changes at change_box, so the lateral term only collects the pre -> post pair of each step
    (agy P2-01); the z term only collects the continuous chunks (post(k-1) -> pre(k)).
    """
    Lz_box = Lz_bed + 6.0
    wz, wl = [0.0], [0.0]
    for a, b in zip(rows_in_order, rows_in_order[1:]):
        dza, dzb = dz_fn(int(round(a[0]))), dz_fn(int(round(b[0])))
        va, vb = a[1] * a[2] * Lz_box, b[1] * b[2] * Lz_box
        wz.append(wz[-1] + 0.5 * (a[3] + b[3]) * (dzb - dza))
        wl.append(wl[-1] + 0.5 * (a[5] * va + b[5] * vb) * (b[1] - a[1]) / a[1]
                  + 0.5 * (a[6] * va + b[6] * vb) * (b[2] - a[2]) / a[2])
    return wz, wl


def iter_local_dump(path: Path):
    """Yield (step, {pair: (dist, engpot or None)}, n_columns) per frame of a LAMMPS dump local file."""
    with Path(path).open("r", encoding="utf-8") as fh:
        while True:
            ln = fh.readline()
            if not ln:
                return
            if not ln.startswith("ITEM: TIMESTEP"):
                continue
            step = int(fh.readline().strip())
            fh.readline()
            nent = int(fh.readline().strip())
            for _ in range(5):
                fh.readline()
            cur: dict = {}
            ncol = 0
            for _ in range(nent):
                sp = fh.readline().split()
                ncol = len(sp)
                a1, a2 = int(sp[0]), int(sp[1])
                cur[(a1, a2) if a1 < a2 else (a2, a1)] = (float(sp[2]), float(sp[3]) if len(sp) > 3 else None)
            yield step, cur, ncol


def iter_pos_dump(path: Path, wanted: set):
    """Yield (step, {id: (x, y, z)}, lx, ly) for the frames whose step is in `wanted` (others are skipped)."""
    with Path(path).open("r", encoding="utf-8") as fh:
        while True:
            ln = fh.readline()
            if not ln:
                return
            if not ln.startswith("ITEM: TIMESTEP"):
                continue
            step = int(fh.readline().strip())
            fh.readline()
            nat = int(fh.readline().strip())
            fh.readline()
            bx = fh.readline().split()
            by = fh.readline().split()
            fh.readline()
            fh.readline()
            if step not in wanted:
                for _ in range(nat):
                    fh.readline()
                continue
            pdict = {}
            for _ in range(nat):
                sp = fh.readline().split()
                pdict[int(sp[0])] = (float(sp[1]), float(sp[2]), float(sp[3]))
            yield step, pdict, float(bx[1]) - float(bx[0]), float(by[1]) - float(by[0])


def _nearest_frame(target: int, every: int, last_step: int) -> int:
    lo = (target // every) * every
    hi = lo + every
    if hi > last_step:
        return min(lo, (last_step // every) * every)
    return lo if (target - lo) <= (hi - target) else hi


def _has_z_spanning_path(n_particles: int, active_bonds: set[tuple[int, int]], bot_ids: set[int], top_ids: set[int]) -> bool:
    adj: dict[int, list[int]] = {}
    for a, b in active_bonds:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    vis = set(bot_ids)
    q = deque(bot_ids)
    while q:
        u = q.popleft()
        if u in top_ids:
            return True
        for v in adj.get(u, ()):
            if v not in vis:
                vis.add(v)
                q.append(v)
    return False


def run_single_pellet_arm(
    lmp_bin: str,
    spec: dict,
    geom: dict,
    dt_us: float,
    dt_basis: str,
    out_dir: Path,
) -> dict:
    """Execute one REQ03B-R2 pellet uniaxial tension run with P2-01/P2-02 compliance & full diagnostics."""
    t0 = time.time()
    run_id = spec["run_id"]
    arm = spec["arm"]
    E_GPa = spec.get("E_GPa", 22.06)
    nu = spec.get("nu", 0.356)
    W_scale = spec.get("W_scale", 1.0)
    r_s = spec.get("r_s", 1.0)
    law_form = spec.get("law_form", "linear_brittle_energy_equivalent")
    Kn_law = spec.get("Kn_law", "flat_punch")
    rate_scale = spec.get("rate_scale", 1.0)
    assign_seed = spec.get("assign_seed", 1)
    unload_eps = spec.get("unload_eps", None)
    # REQ03B rerun: record mode + opt-in dynamics (absent keys = d94c55861 deck)
    rr = spec.get("rerun")
    zeta_damp = spec.get("zeta_damp", 0.08)
    vz_lin_height = spec.get("vz_lin_height", "H_eff")
    ctrl_volume = spec.get("ctrl_volume", "box")
    if vz_lin_height not in _VZ_LIN_HEIGHTS or ctrl_volume not in _CTRL_VOLUMES:
        raise ValueError(f"{run_id}: vz_lin_height {vz_lin_height!r} / ctrl_volume {ctrl_volume!r} not registered")
    if rr is not None and (not isinstance(rr, dict) or rr.get("mode") != "record_v1"):
        raise ValueError(f"{run_id}: unknown rerun mode {rr!r}")

    # Rescale dt slightly if E=27.4 (stiffer -> shorter T_b)
    if E_GPa > 23.0:
        dt_run = dt_us * math.sqrt(22.06 / E_GPa)
    else:
        dt_run = dt_us

    fids, ws = _assign_bond_formats(geom["pairs"], arm, assign_seed, W_scale=W_scale)
    pos = geom["positions"]
    L0_xy = geom["box_final_um"]
    Lz_bed = geom["lz_bed_um"]
    # Effective gauge height between top & bottom 1.0 um prescribed grip layers
    z_bot_cut = 1.0
    z_top_cut = Lz_bed - 1.0
    H_eff = Lz_bed - 1.0  # center-to-center height across bed (~Lz_bed - 1 um)
    bot_ids = {i + 1 for i, p in enumerate(pos) if p[2] <= z_bot_cut}
    top_ids = {i + 1 for i, p in enumerate(pos) if p[2] >= z_top_cut}

    # Quasi-static strain rate: eps_dot * H_eff = vz.
    # Target eps_max = 0.10 over 75,000 steps (~1.6 m/s << c_s ~ 3700 m/s, Mach ~ 4.3e-4) for clean complete separation
    eps_max = 0.10 if unload_eps is None else float(unload_eps)
    n_steps = int(round((75000 if unload_eps is None else 35000) / rate_scale))
    vz = (eps_max * H_eff) / (n_steps * dt_run)
    ctrl_every = 20
    dump_every = 2000
    bl_every = 400  # record bond distances every 400 steps for compression-break & exact GB energy accounting

    raw_dir = (out_dir / "raw" / run_id) if rr is not None else None
    with (_KeepDir(raw_dir) if rr is not None else tempfile.TemporaryDirectory(prefix=f"req03_{run_id}_")) as td_s:
        td = Path(td_s)
        _, coeff_lines, meta = _write_pellet_data_and_coeffs(
            td, geom, fids, ws, E_GPa=E_GPa, nu=nu, r_s=r_s,
            law_form=law_form, Kn_law=Kn_law, zeta_damp=zeta_damp,
        )
        bond_records = meta["bond_records"]
        n_bonds_0 = len(bond_records)
        init_bonds_map = {(min(r[0], r[1]), max(r[0], r[1])): (r[3], r[4]) for r in bond_records}
        bond_energy_map = {(min(r[0], r[1]), max(r[0], r[1])): (r[7], r[8], r[9]) for r in bond_records}
        bond_fmt_map = {(min(r[0], r[1]), max(r[0], r[1])): r[6] for r in bond_records}

        # P2-01 sign-corrected lateral zero-stress control: c_pvir[1],[2] = +sigma_xx,+sigma_yy (tension > 0)
        # To zero lateral tension (sigma_xx > 0), shrink Lx: sx = 1 - alpha * sigma_xx / K_lat_est
        K_lat_est = 1.2e7 * (E_GPa / 22.06)  # ~12 GPa in micro kPa
        unload_block = ""
        if unload_eps is not None:
            unload_block = f"""
velocity gtop set NULL NULL {-vz:.15e}
run {n_steps} post no every {ctrl_every} "change_box all x scale ${{sx}} y scale ${{sy}} remap"
"""

        # REQ03B rerun opt-ins — defaults reproduce the d94c55861 lines character for character
        vz_lin_den = H_eff if vz_lin_height == "H_eff" else (z_top_cut - z_bot_cut)
        if ctrl_volume == "box":
            ctrl_block = (f"variable sx_raw equal 1.0-0.55*v_sxx/{K_lat_est:.6e}\n"
                          f"variable sy_raw equal 1.0-0.55*v_syy/{K_lat_est:.6e}")
        else:
            zc_top0 = float(np.mean([pos[i - 1][2] for i in sorted(top_ids)]))
            ctrl_block = (f"variable vratio equal {Lz_bed + 6.0:.8f}/({Lz_bed:.8f}+xcm(gtop,z)-{zc_top0:.8f})\n"
                          f"variable sx_raw equal 1.0-0.55*v_sxx*v_vratio/{K_lat_est:.6e}\n"
                          f"variable sy_raw equal 1.0-0.55*v_syy*v_vratio/{K_lat_est:.6e}")
        rec_block = ""
        if rr is not None:
            if REG_DEFS["bond_rec_every"] % ctrl_every or REG_DEFS["pos_rec_every"] % ctrl_every or bl_every % ctrl_every:
                raise ValueError("record intervals must be multiples of ctrl_every (dump steps = chunk ends)")
            with_e = bool(rr.get("engpot", True))
            rec_block = (f"\ncompute bl2 all bond/local dist{' engpot' if with_e else ''}"
                         f"\ndump dbon100 all local {REG_DEFS['bond_rec_every']} bond100.dump "
                         f"c_bprop[1] c_bprop[2] {'c_bl2[1] c_bl2[2]' if with_e else 'c_bl2'}"
                         f"\ndump_modify dbon100 format float %.15g"
                         f"\ndump dposf all custom {REG_DEFS['pos_rec_every']} posfine.dump id x y z"
                         f"\ndump_modify dposf sort id format float %.15g")

        deck = f"""units micro
dimension 3
boundary p p f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff 3.0
special_bonds lj 0.0 1.0 1.0 coul 1.0 1.0 1.0
read_data pellet.data extra/special/per/atom 40
set group all quat 1 0 0 0

region rbot block INF INF INF INF INF {z_bot_cut:.8f}
region rtop block INF INF INF INF {z_top_cut:.8f} INF
group gbot region rbot
group gtop region rtop

pair_style zero 1.5
pair_coeff * *
bond_style bpm/rotational overlay/pair no smooth no break yes frame average
{chr(10).join(coeff_lines)}
neighbor 0.5 bin
neigh_modify delay 0 every 1 check no

compute pvir all pressure NULL virial
compute nb all nbond/atom
compute tb all reduce sum c_nb
compute ke all ke
compute er all erotate/sphere
compute pe all pe
compute bl all bond/local dist
compute bprop all property/local batom1 batom2

fix integ all nve/bpm/sphere
timestep {dt_run:.15e}
run 0

# P2-02: affine initial z-velocity removes step-function startup elastic shock; free x/y & rotation
variable vz_lin atom {vz:.15e}*(z-{z_bot_cut:.8f})/{vz_lin_den:.8f}
velocity all set 0.0 0.0 v_vz_lin
velocity gbot set NULL NULL 0.0
velocity gtop set NULL NULL {vz:.15e}
fix fbot gbot setforce NULL NULL 0.0
fix ftop gtop setforce NULL NULL 0.0

# P2-01: sign-corrected pure virial lateral zero-stress control (c_pvir[1] = +sigma_xx in tension)
variable sxx equal c_pvir[1]
variable syy equal c_pvir[2]
variable szz_v equal c_pvir[3]
{ctrl_block}
variable sx equal (v_sx_raw<0.999)*0.999+(v_sx_raw>1.001)*1.001+(v_sx_raw>=0.999)*(v_sx_raw<=1.001)*v_sx_raw
variable sy equal (v_sy_raw<0.999)*0.999+(v_sy_raw>1.001)*1.001+(v_sy_raw>=0.999)*(v_sy_raw<=1.001)*v_sy_raw

variable st equal step
variable clx equal lx
variable cly equal ly
variable fz_top equal -f_ftop[3]
variable fz_bot equal f_fbot[3]
variable nb_cur equal c_tb/2
variable v_ke equal c_ke+c_er
variable v_pe equal c_pe

fix out all print {ctrl_every} "${{st}} ${{clx}} ${{cly}} ${{fz_top}} ${{fz_bot}} ${{sxx}} ${{syy}} ${{szz_v}} ${{nb_cur}} ${{v_ke}} ${{v_pe}}" file trace.txt screen no title "step lx ly fz_top fz_bot sxx syy szz_v nb ke pe"
dump dpos all custom {dump_every} pos.dump id x y z
dump_modify dpos sort id
dump dbon all local {bl_every} bond.dump c_bprop[1] c_bprop[2] c_bl{rec_block}
thermo 0

run {n_steps} post no every {ctrl_every} "change_box all x scale ${{sx}} y scale ${{sy}} remap"
{unload_block}
"""
        in_p = td / "in.pellet"
        in_p.write_text(deck, encoding="utf-8", newline="\n")
        lmp_argv = [lmp_bin, "-log", ("log.lammps" if rr is not None else "none"),
                    "-in", (in_p.name if rr is not None else str(in_p))]
        proc = subprocess.run(lmp_argv, cwd=td, capture_output=True, text=True)
        if rr is not None:
            (td / "stdout.txt").write_text(proc.stdout, encoding="utf-8", newline="\n")
            (td / "stderr.txt").write_text(proc.stderr, encoding="utf-8", newline="\n")
        if proc.returncode != 0:
            raise RuntimeError(f"Pellet run {run_id} failed (rc={proc.returncode}):\n{proc.stdout[-800:]}\n{proc.stderr[-800:]}")

        # Parse trace.txt (keep LAST row per step = post-change_box stress state!)
        raw_rows = [list(map(float, l.split())) for l in (td / "trace.txt").read_text().splitlines()[1:] if l.strip()]
        tr_by_st = {int(round(r[0])): r for r in raw_rows}
        tr = [tr_by_st[k] for k in sorted(tr_by_st)]

        # Compute stress, strain, external work (W_z + W_lat)
        # Note: fz_top in nN, A_proj in um^2 -> fz_top / A_proj in kPa -> *1e-3 = MPa
        # c_pvir[1..3] in kPa -> *1e-3 = MPa
        steps = np.array([r[0] for r in tr])
        lxs = np.array([r[1] for r in tr])
        lys = np.array([r[2] for r in tr])
        fz_top = np.array([r[3] for r in tr])
        fz_bot = np.array([r[4] for r in tr])
        sxx_mpa = np.array([r[5] * 1e-3 for r in tr])
        syy_mpa = np.array([r[6] * 1e-3 for r in tr])
        szz_v_mpa = np.array([r[7] * 1e-3 for r in tr])
        nb_cur = np.array([r[8] for r in tr])
        ke_fJ = np.array([r[9] for r in tr])
        pe_fJ = np.array([r[10] for r in tr])

        if unload_eps is None:
            dz_um = steps * dt_run * vz
        else:
            dz_um = np.where(steps <= n_steps, steps * dt_run * vz, (2 * n_steps - steps) * dt_run * vz)
        eps_zz = dz_um / H_eff
        A_proj_0 = L0_xy * L0_xy
        # Nominal engineering stress sigma_zz = 0.5*(fz_top + fz_bot) / A_proj_0 (MPa)
        sig_zz_mpa = 0.5 * (fz_top + fz_bot) / A_proj_0 * 1e-3
        nb_broken = n_bonds_0 - nb_cur

        # Work integration (fJ): W_z = ∫ fz_top * d(dz), W_lat = ∫ (sxx*V*d(ln lx) + syy*V*d(ln ly))
        # Box volume in micro: V_box = lx * ly * (Lz_bed + 6.0); wait: c_pvir divides by LAMMPS V_box = lx*ly*(Lz_bed+6.0)!
        V_lmp = lxs * lys * (Lz_bed + 6.0)
        W_z_fJ = np.zeros_like(steps)
        W_lat_fJ = np.zeros_like(steps)
        for k in range(1, len(steps)):
            ddz = dz_um[k] - dz_um[k - 1]
            W_z_fJ[k] = W_z_fJ[k - 1] + 0.5 * (fz_top[k] + fz_top[k - 1]) * ddz
            # Work done ON system by lateral expansion: σ_xx * V * dε_xx (kPa * um^3 = 1e3 Pa * 1e-18 m^3 = 1e-15 J = 1 fJ!!)
            dex = (lxs[k] - lxs[k - 1]) / lxs[k - 1]
            dey = (lys[k] - lys[k - 1]) / lys[k - 1]
            W_lat_fJ[k] = W_lat_fJ[k - 1] + 0.5 * (tr[k][5] * V_lmp[k] + tr[k - 1][5] * V_lmp[k - 1]) * dex + 0.5 * (tr[k][6] * V_lmp[k] + tr[k - 1][6] * V_lmp[k - 1]) * dey

        # Loading slice (up to n_steps)
        m_load = steps <= n_steps
        st_l = steps[m_load]; eps_l = eps_zz[m_load]; sig_l = sig_zz_mpa[m_load]; nbk_l = nb_broken[m_load]
        sxx_l = sxx_mpa[m_load]; syy_l = syy_mpa[m_load]; lx_l = lxs[m_load]; ly_l = lys[m_load]

        # First break & strictly pre-damage E_eff window (cap at eps <= 0.00030 so all arms share identical linear window)
        idx_first = int(np.argmax(nbk_l >= 1)) if np.any(nbk_l >= 1) else len(st_l) - 1
        sig_first = float(sig_l[idx_first])
        idx_cap = int(np.searchsorted(eps_l, 0.00030, side="right")) - 1
        i_e_end = max(3, min(idx_first - 1, max(3, idx_cap)))
        # Linear fit for E_eff (GPa) = d(sig_MPa)/d(eps) * 1e-3
        if i_e_end >= 2 and eps_l[i_e_end] > 1e-8:
            e_sl = float(np.polyfit(eps_l[: i_e_end + 1], sig_l[: i_e_end + 1], 1)[0]) * 1e-3
            exx_w = (lx_l[: i_e_end + 1] - L0_xy) / L0_xy
            eyy_w = (ly_l[: i_e_end + 1] - L0_xy) / L0_xy
            nu_eff = float(-0.5 * (np.polyfit(eps_l[: i_e_end + 1], exx_w, 1)[0] + np.polyfit(eps_l[: i_e_end + 1], eyy_w, 1)[0]))
            i_lat_end = max(i_e_end, idx_first - 1)
            sig_cut = max(2.0, 0.30 * float(sig_l[i_lat_end]))
            m_lat = np.arange(len(sig_l)) <= i_lat_end
            m_lat &= (sig_l >= sig_cut)
            if not np.any(m_lat):
                m_lat = np.arange(len(sig_l)) == i_lat_end
            sig_ref = np.maximum(np.abs(sig_l[m_lat]), 1e-6)
            lat_frac = float(np.max(np.maximum(np.abs(sxx_l[m_lat]), np.abs(syy_l[m_lat])) / sig_ref))
        else:
            e_sl, nu_eff, lat_frac = float("nan"), float("nan"), float("nan")

        # sigma_init: cumulative broken >= max(5, 0.5% N_bond)
        n_init_thr = max(5, int(math.ceil(0.005 * n_bonds_0)))
        idx_init = int(np.argmax(nbk_l >= n_init_thr)) if np.any(nbk_l >= n_init_thr) else len(st_l) - 1
        sig_init = float(sig_l[idx_init])
        st_init = int(st_l[idx_init])

        # Secant 1% drop
        idx_sec = None
        for k in range(max(2, idx_first), len(st_l)):
            if eps_l[k] > 1e-7 and (sig_l[k] / eps_l[k]) * 1e-3 <= 0.99 * e_sl:
                idx_sec = k
                break
        sig_sec1 = float(sig_l[idx_sec]) if idx_sec is not None else float("nan")
        nb_sec1 = int(nbk_l[idx_sec]) if idx_sec is not None else -1

        # Peak
        idx_pk = int(np.argmax(sig_l))
        sig_pk = float(sig_l[idx_pk])
        eps_pk = float(eps_l[idx_pk])
        st_pk = int(st_l[idx_pk])

        # Parse bond.dump to track exact broken bonds, exact thermodynamic G_GB = sum(W_sep * A_b), compression breaks, & selectivity
        prev_bonds: dict[tuple[int, int], float] = {}
        broken_events: dict[tuple[int, int], dict] = {}
        first_break_comp = None
        with (td / "bond.dump").open("r", encoding="utf-8") as bf:
            while True:
                ln = bf.readline()
                if not ln:
                    break
                if ln.startswith("ITEM: TIMESTEP"):
                    bts = int(bf.readline().strip())
                    bf.readline()
                    nent = int(bf.readline().strip())
                    bf.readline(); bf.readline(); bf.readline(); bf.readline(); bf.readline()
                    cur: dict[tuple[int, int], float] = {}
                    for _ in range(nent):
                        sp = bf.readline().split()
                        a1, a2 = int(sp[0]), int(sp[1])
                        pr = (a1, a2) if a1 < a2 else (a2, a1)
                        cur[pr] = float(sp[2])
                    if prev_bonds:
                        for pr, dist_prev in prev_bonds.items():
                            if pr not in cur and pr not in broken_events:
                                r0_p, _uc_p = init_bonds_map[pr]
                                w_p, _kr_p, ab_p = bond_energy_map[pr]
                                is_comp = dist_prev < r0_p
                                if first_break_comp is None:
                                    first_break_comp = is_comp
                                # Exact GB fracture energy per broken bond in fJ: W_sep (J/m2) * A_b (um2) * 1e3 = fJ
                                e_gb_fJ = w_p * ab_p * 1e3
                                broken_events[pr] = {"step": bts, "dist_prev": dist_prev, "engpot_prev_fJ": e_gb_fJ, "is_compression": is_comp, "fmt": bond_fmt_map[pr]}
                    prev_bonds = cur
        final_active_bonds = set(prev_bonds.keys())

        # Tension-only sigma_init (§3-4 RQ3BR-P201)
        tens_steps = sorted(ev["step"] for ev in broken_events.values() if not ev["is_compression"])
        if len(tens_steps) >= n_init_thr:
            st_init_t = tens_steps[n_init_thr - 1]
            idx_it = int(np.argmin(np.abs(st_l - st_init_t)))
            sig_init_tens = float(sig_l[idx_it])
        else:
            sig_init_tens = float("nan")

        # Complete separation check (§3-4): z-spanning bond path == 0 AND sigma < 1% sigma_peak
        spanning_end = _has_z_spanning_path(len(pos), final_active_bonds, bot_ids, top_ids)
        sep_idx = None
        if not spanning_end:
            for k in range(idx_pk, len(st_l)):
                if sig_l[k] < 0.01 * sig_pk:
                    sep_idx = k
                    break

        if sep_idx is not None:
            W_ext_sep = float(W_z_fJ[sep_idx] + W_lat_fJ[sep_idx])
            W_lat_sep = float(W_lat_fJ[sep_idx])
            G_eff_raw = (W_ext_sep / A_proj_0) * 1e-3  # fJ/um^2 * 1e-3 = J/m^2
            st_sep = int(st_l[sep_idx])
            E_gb_fJ = sum(ev["engpot_prev_fJ"] for ev in broken_events.values() if ev["step"] <= st_sep)
            G_GB = (E_gb_fJ / A_proj_0) * 1e-3
            E_rem_fJ = float(ke_fJ[sep_idx] + pe_fJ[sep_idx])
            G_out = G_eff_raw - G_GB - (E_rem_fJ / A_proj_0) * 1e-3
            # Energy ledger residual: for damped system G_out = damping dissipation >= 0; check non-negativity / balance
            ledger_res = abs(W_ext_sep - (E_gb_fJ + E_rem_fJ + max(0.0, G_out * A_proj_0 * 1e3))) / max(abs(W_ext_sep), 1e-9)
            G_eff = G_eff_raw if ledger_res < 0.02 else None
        else:
            W_lat_sep = float(W_lat_fJ[-1])
            G_eff, G_GB, G_out, ledger_res, st_sep = None, None, None, float("nan"), int(st_l[-1])

        # Selectivity by format
        fmt_tot = Counter(fids)
        fmt_brk = Counter(ev["fmt"] for ev in broken_events.values())
        tot_brk = max(1, len(broken_events))
        sel = {k: round((fmt_brk[k] / tot_brk) / (v / n_bonds_0), 4) for k, v in fmt_tot.items()}

        # Parse pos.dump closest to st_pk & end for shared nonbonded-overlap / crack-closure analyzer
        dump_frames = {}
        with (td / "pos.dump").open("r", encoding="utf-8") as pf:
            while True:
                ln = pf.readline()
                if not ln:
                    break
                if ln.startswith("ITEM: TIMESTEP"):
                    pts_ts = int(pf.readline().strip())
                    pf.readline()
                    nat = int(pf.readline().strip())
                    pf.readline()
                    bx = pf.readline().split(); by = pf.readline().split(); pf.readline()
                    pf.readline()
                    lx_d = float(bx[1]) - float(bx[0]); ly_d = float(by[1]) - float(by[0])
                    pdict = {}
                    for _ in range(nat):
                        sp = pf.readline().split()
                        pdict[int(sp[0])] = (float(sp[1]), float(sp[2]), float(sp[3]))
                    dump_frames[pts_ts] = (pdict, lx_d, ly_d)

        def _diag_at(target_st: int) -> dict:
            kts = min(dump_frames.keys(), key=lambda s: abs(s - target_st))
            pdict, lxd, lyd = dump_frames[kts]
            act = {pr for pr in init_bonds_map if pr not in broken_events or broken_events[pr]["step"] > kts}
            d = analyze_nonbonded_and_closure(pdict, init_bonds_map, act, 0.5, E_GPa, nu, meta["f_rc_med_micro"], box_xy=(lxd, lyd))
            d["dump_step"] = kts
            return d

        diag_pk = _diag_at(st_pk)
        diag_end = _diag_at(int(steps[-1]))
        n_comp_tot = sum(1 for ev in broken_events.values() if ev["is_compression"])
        frac_comp_tot = n_comp_tot / max(1, len(broken_events))

        # Unload residual strain (for load-unload run)
        unload_res_strain = None
        if unload_eps is not None:
            m_ul = steps > n_steps
            sig_ul = sig_zz_mpa[m_ul]; eps_ul = eps_zz[m_ul]
            # Strain where stress crosses 0 on unload
            cross = np.where(sig_ul <= 0.0)[0]
            unload_res_strain = float(eps_ul[cross[0]]) if len(cross) > 0 else float(eps_ul[-1])

    row = {
        "run_id": run_id,
        "engine": "DEM_bpm",
        "geometry_source": "G-O",
        "geom_seed": geom["geom_seed"],
        "assign_seed": assign_seed,
        "arm": arm,
        "W_scale": W_scale,
        "E_GPa": E_GPa,
        "nu": nu,
        "r_s": r_s,
        "law_form": law_form,
        "Kn_law": Kn_law,
        "ks_law": "mindlin_4Ga_over_2_minus_nu",
        "pair_style": "zero",
        "bond_frame": "average",
        "smooth": "no",
        "lateral_bc": "stress_free_xy",
        "L0_um": geom["L0_um"],
        "box_final_um": round(L0_xy, 5),
        "porosity_pct": round(geom["porosity_pct"], 3),
        "porosity_definition": geom["porosity_definition"],
        "radius_rescale_factor": round(geom["radius_rescale_factor"], 6),
        "P_fab_MPa": "N/A (G-O porosity proxy)",
        "n_particles": geom["n_particles"],
        "n_bonds": n_bonds_0,
        "a_mean_um": round(geom["a_mean_um"], 5),
        "a_max_um": round(geom["a_max_um"], 5),
        "A_proj_um2": round(A_proj_0, 4),
        "dt_ps": round(dt_run * 1e6, 4),
        "dt_basis": dt_basis,
        "E_eff_GPa": round(e_sl, 5),
        "nu_eff": round(nu_eff, 5),
        "sigma_lat_max_frac": round(lat_frac, 6),
        "lateral_control_unmet": bool(lat_frac > 0.01) if math.isfinite(lat_frac) else True,
        "W_lateral_Jm2": round((W_lat_sep / A_proj_0) * 1e-3, 6),
        "sigma_init_MPa": round(sig_init, 4),
        "sigma_init_tension_only_MPa": round(sig_init_tens, 4) if math.isfinite(sig_init_tens) else "N/A",
        "sigma_first_break_MPa": round(sig_first, 4),
        "sigma_secant1pct_MPa": round(sig_sec1, 4) if math.isfinite(sig_sec1) else "N/A",
        "n_broken_at_secant1pct": nb_sec1,
        "sigma_peak_MPa": round(sig_pk, 4),
        "eps_peak": round(eps_pk, 6),
        "complete_separation": bool(sep_idx is not None),
        "G_eff_Jm2": round(G_eff, 6) if G_eff is not None else "N/A",
        "G_GB_Jm2": round(G_GB, 6) if G_GB is not None else "N/A",
        "G_out_Jm2": round(G_out, 6) if G_out is not None else "N/A",
        "ledger_residual_frac": round(ledger_res, 6) if math.isfinite(ledger_res) else "N/A",
        "broken_selectivity_json": json.dumps(sel, sort_keys=True),
        "n_broken_total": len(broken_events),
        "n_broken_compression": n_comp_tot,
        "frac_broken_compression": round(frac_comp_tot, 5),
        "first_break_compression": bool(first_break_comp) if first_break_comp is not None else False,
        "compression_basis": f"last_record_every_{bl_every}_steps",
        "n_nb_overlap_never_peak": diag_pk["n_nb_overlap_never"],
        "n_nb_overlap_broken_peak": diag_pk["n_nb_overlap_broken"],
        "max_nb_pen_never_peak_nm": round(diag_pk["max_nb_pen_never_nm"], 4),
        "max_closure_over_dc_peak": round(diag_pk["max_closure_over_dc"], 4),
        "rho_omitted_max_peak": round(diag_pk["rho_omitted_max"], 5),
        "omitted_repulsion_class_peak": diag_pk["omitted_repulsion_class"],
        "rho_omitted_max_end": round(diag_end["rho_omitted_max"], 5),
        "omitted_repulsion_class_end": diag_end["omitted_repulsion_class"],
        "yield_strength": "N/A (linear-brittle)",
        "unload_residual_strain": round(unload_res_strain, 7) if unload_res_strain is not None else "N/A",
        "rate_scale": rate_scale,
        "afm_comparable": "deferred_unconfirmed_afm_protocol",
        "level": "pellet_effective",
        "elapsed_s": round(time.time() - t0, 2),
    }
    if rr is not None:
        _registered_post(
            run_id=run_id, rr=rr, raw_dir=raw_dir, out_dir=out_dir, geom=geom, bot_ids=bot_ids, top_ids=top_ids,
            n_steps=n_steps, dt_run=dt_run, vz=vz, eps_max=eps_max, rate_scale=rate_scale,
            unload=unload_eps is not None, H_eff=H_eff, z_bot_cut=z_bot_cut, z_top_cut=z_top_cut, A0=A_proj_0,
            n_bonds_0=n_bonds_0, init_bonds_map=init_bonds_map, n_init_thr=n_init_thr, st_init=st_init,
            st_pk=st_pk, sig_pk=sig_pk, E_GPa=E_GPa, nu=nu, f_rc_med=meta["f_rc_med_micro"],
            dyn={"vz_lin_height": vz_lin_height, "ctrl_volume": ctrl_volume, "zeta_damp": zeta_damp},
            lmp_argv=[Path(lmp_argv[0]).name] + lmp_argv[1:3] + ["-in", "in.pellet"],
        )
    rec_path = out_dir / f"{run_id}.json"
    _write_json_atomic(rec_path, row)
    if rr is not None:   # value-free progress line in rerun mode (results stay closed until the registered comparison)
        print(f"[DONE] {run_id:30s} rerun_record ({row['elapsed_s']}s)", flush=True)
        return row
    print(f"[DONE] {run_id:30s} E={row['E_eff_GPa']:.3f}GPa lat={row['sigma_lat_max_frac']*100:.2f}% sig_init={row['sigma_init_MPa']:.2f} sig_pk={row['sigma_peak_MPa']:.2f}MPa sep={row['complete_separation']} G_eff={row['G_eff_Jm2']} G_GB={row['G_GB_Jm2']} rho_pk={row['rho_omitted_max_peak']:.3f}({row['omitted_repulsion_class_peak']}) comp={row['n_broken_compression']} ({row['elapsed_s']}s)", flush=True)
    return row


def _registered_post(*, run_id: str, rr: dict, raw_dir: Path, out_dir: Path, geom: dict, bot_ids: set, top_ids: set,
                     n_steps: int, dt_run: float, vz: float, eps_max: float, rate_scale: float, unload: bool,
                     H_eff: float, z_bot_cut: float, z_top_cut: float, A0: float, n_bonds_0: int,
                     init_bonds_map: dict, n_init_thr: int, st_init: int, st_pk: int, sig_pk: float,
                     E_GPa: float, nu: float, f_rc_med: float, dyn: dict, lmp_argv: list) -> dict:
    """Registered definitions (REG_DEFS) from the kept raw folder -> registered/<run_id>.json · raw SHA256SUMS."""
    Lz_bed = float(geom["lz_bed_um"])
    pos = geom["positions"]
    H_free = z_top_cut - z_bot_cut
    zt = [pos[i - 1][2] for i in sorted(top_ids)]
    zb = [pos[i - 1][2] for i in sorted(bot_ids)]
    H_c2c = (sum(zt) / len(zt)) - (sum(zb) / len(zb)) if zt and zb else float("nan")

    def dz_fn(step: int) -> float:
        return step * dt_run * vz if step <= n_steps else (2 * n_steps - step) * dt_run * vz

    rec: dict = {
        "run_id": run_id,
        "definitions": dict(REG_DEFS),
        "role": rr.get("role", "main"),
        "label": "development data (REQ03B rerun · registered definitions · before the first author opens values)",
        "dynamics": dict(dyn),
        "lmp_argv": list(lmp_argv),
        "dt_us": dt_run,
        "n_steps_load": n_steps,
        "eps_max_load": eps_max,
        "rate_scale": rate_scale,
        "plate_speed_um_per_us": vz,
        "plate_speed_m_per_s": vz,
        "strain_rate_per_s_H_eff": vz / H_eff * 1e6,
        "strain_rate_per_s_H_free": vz / H_free * 1e6,
        "Lz_bed_um": Lz_bed,
        "Lz_box_um": Lz_bed + 6.0,
        "H_eff_um": H_eff,
        "H_free_um": H_free,
        "H_c2c_um": H_c2c,
        "raw_dir": f"raw/{run_id}",
    }
    raw_rows = [list(map(float, ln.split())) for ln in (raw_dir / "trace.txt").read_text().splitlines()[1:] if ln.strip()]
    try:
        groups = group_trace_rows(raw_rows)
        rec["trace_status"] = "ok"
    except ValueError as exc:
        groups = None
        rec["trace_status"] = f"bad_order: {exc}"
    rec["trace_rows"] = len(raw_rows)
    rec["trace_steps_with_two_rows"] = sum(1 for g in (groups or []) if len(g["rows"]) == 2)
    rec["trace_steps_with_more_rows"] = sum(1 for g in (groups or []) if len(g["rows"]) > 2)

    lat_rows: list[dict] = []
    events: list[dict] = []
    sep_reg = None
    rec["eeff_window"] = {"status": "N/A", "reason": "trace_unusable"}
    rec["E_eff_GPa_H_eff"] = rec["E_eff_GPa_H_free"] = rec["E_eff_GPa_H_c2c"] = None
    rec["E_eff_gauge_primary"] = REG_DEFS["gauge_primary"]
    rec["lateral_reg"] = {"status": "N/A", "reason": "trace_unusable", "lateral_control_unmet_reg": None}
    rec["lateral_sensitivity"] = {}
    if groups:
        g_load = [g for g in groups if g["step"] <= n_steps]
        steps_p = [g["step"] for g in g_load]
        eps_p = [dz_fn(st) / H_eff for st in steps_p]
        sig_p = [0.5 * (g["rows"][-1][3] + g["rows"][-1][4]) / A0 * 1e-3 for g in g_load]
        nbk_p = [n_bonds_0 - g["rows"][-1][8] for g in g_load]
        win = eeff_window_registered(eps_p, nbk_p)
        rec["eeff_window"] = dict(win, step_end=(steps_p[win["i_end"]] if win["i_end"] is not None else None))
        if win["i_end"] is not None:
            ie = win["i_end"]
            e_h = float(np.polyfit(np.asarray(eps_p[: ie + 1]), np.asarray(sig_p[: ie + 1]), 1)[0]) * 1e-3
            rec["E_eff_GPa_H_eff"] = e_h
            rec["E_eff_GPa_H_free"] = e_h * (H_free / H_eff)
            rec["E_eff_GPa_H_c2c"] = e_h * (H_c2c / H_eff)
        verdict, sens, lat_rows = registered_lateral_qc(g_load, win["idx_cap"], win["i_end"], A0=A0, Lz_bed=Lz_bed,
                                                        dz_fn=dz_fn)
        rec["lateral_reg"] = verdict
        rec["lateral_sensitivity"] = sens

        wz, wl = registered_work(raw_rows, Lz_bed, dz_fn)
        rec["work_reg"] = {"pairing": "consecutive rows in file order (jump work = pre/post pair)",
                           "W_z_fJ_end": wz[-1], "W_lat_fJ_end": wl[-1], "W_lat_Jm2_end": wl[-1] / A0 * 1e-3}

        # 100-step bond record: breaks (compression) · engpot (incl. step-0 PBC sanity check) · registered separation
        sig_pre = {g["step"]: 0.5 * (g["rows"][0][3] + g["rows"][0][4]) / A0 * 1e-3 for g in groups}
        trace_pe_step0 = float(raw_rows[0][10]) if (raw_rows and int(round(raw_rows[0][0])) == 0) else None
        ncols, prev, reappear = set(), None, 0
        e_nonzero, e_nonfinite, e_pbc_corrupt, frames = False, False, False, 0
        step0_max_engpot, step0_sum_engpot = None, None
        for step, cur, ncol in iter_local_dump(raw_dir / "bond100.dump"):
            frames += 1
            ncols.add(ncol)
            for _d, e in cur.values():
                if e is not None:
                    if not math.isfinite(e):
                        e_nonfinite = True
                    elif e != 0.0:
                        e_nonzero = True
            if step == 0 and ncol >= 4 and cur:
                ev0 = [e for _d, e in cur.values() if e is not None]
                if ev0 and all(math.isfinite(v) for v in ev0):
                    step0_max_engpot = max(abs(v) for v in ev0)
                    step0_sum_engpot = sum(ev0)
                    pe_tol = max(1e-6, 1e-3 * abs(trace_pe_step0)) if trace_pe_step0 is not None else 1e-6
                    if step0_max_engpot > 1e-9 or (
                        trace_pe_step0 is not None and abs(step0_sum_engpot - trace_pe_step0) > pe_tol
                    ):
                        e_pbc_corrupt = True
            if prev is not None:
                for pr, (d_prev, e_prev) in prev.items():
                    if pr not in cur:
                        events.append({"pair": pr, "step": step, "dist_prev": d_prev, "engpot_prev": e_prev,
                                       "is_comp": d_prev < init_bonds_map[pr][0]})
                reappear += sum(1 for pr in cur if pr not in prev)
            if (sep_reg is None and step <= n_steps and step >= st_pk and step in sig_pre
                    and sig_pre[step] < 0.01 * sig_pk
                    and not _has_z_spanning_path(len(pos), set(cur.keys()), bot_ids, top_ids)):
                sep_reg = step
            prev = cur
        if not ncols or max(ncols) < 4:
            e_status = "missing"
        elif e_nonfinite:
            e_status = "nonfinite"
        elif e_pbc_corrupt:
            e_status = "pbc_corrupt"
        elif not e_nonzero:
            e_status = "all_zero"
        else:
            e_status = "ok"
        rec["engpot_status"] = e_status
        rec["engpot_requested"] = bool(rr.get("engpot", True))
        rec["engpot_step0_max_fJ"] = step0_max_engpot
        rec["engpot_step0_sum_fJ"] = step0_sum_engpot
        rec["trace_pe_step0_fJ"] = trace_pe_step0
        rec["bond100_frames"] = frames
        n_comp = sum(1 for ev in events if ev["is_comp"])
        tens = sorted(ev["step"] for ev in events if not ev["is_comp"])
        sit = None
        if len(tens) >= n_init_thr:
            st_t = tens[n_init_thr - 1]
            sit = sig_p[int(np.argmin(np.abs(np.asarray(steps_p) - st_t)))]
        rec["compression_reg"] = {
            "basis": f"last_record_every_{REG_DEFS['bond_rec_every']}_steps",
            "n_broken": len(events), "n_broken_compression": n_comp,
            "frac_broken_compression": n_comp / max(1, len(events)),
            "first_break_compression": bool(events[0]["is_comp"]) if events else False,
            "reappearing_bonds": reappear,
            "sigma_init_tension_only_reg_MPa": sit,
        }
        rec["separation_reg"] = {"status": "ok" if sep_reg is not None else "N/A", "step": sep_reg,
                                 "rule": "first 100-step record during load (step <= n_steps) at or after the peak "
                                         "with no z-spanning bond path and sigma_zz(pre row) < 1 % sigma_peak"}
        e_gb = None
        if e_status == "ok" and sep_reg is not None:
            e_gb = sum(ev["engpot_prev"] for ev in events if ev["step"] <= sep_reg)
        omitted_reason = str(rr.get("engpot_omitted_reason") or "")
        rec["G_GB_reg_Jm2"] = (e_gb / A0 * 1e-3) if e_gb is not None else None
        rec["G_GB_reg_reason"] = "" if e_gb is not None else (
            omitted_reason if (e_status == "missing" and omitted_reason) else (
                f"engpot_{e_status}" if e_status != "ok" else "separation_na"))
        led = {"status": "N/A", "reason": rec["G_GB_reg_reason"]}
        if sep_reg is not None:
            i_sep = next(i for i, r in enumerate(raw_rows) if int(round(r[0])) == sep_reg)
            w_ext = wz[i_sep] + wl[i_sep]
            dke = raw_rows[i_sep][9] - raw_rows[0][9]
            dpe = raw_rows[i_sep][10] - raw_rows[0][10]
            e_rel_pe = w_ext - dke - dpe
            g_rel_pe = e_rel_pe / A0 * 1e-3
            if e_gb is not None:
                res = w_ext - e_gb - dke - dpe
                led = {"status": "ok", "reason": "", "at_step": sep_reg, "W_ext_fJ": w_ext, "W_z_fJ": wz[i_sep],
                       "W_lat_fJ": wl[i_sep], "E_gb_fJ": e_gb, "dKE_fJ": dke, "dPE_fJ": dpe,
                       "E_release_from_pe_fJ": e_rel_pe, "G_release_from_pe_Jm2": g_rel_pe,
                       "residual_fJ": res, "residual_frac": (res / w_ext) if w_ext != 0.0 else None,
                       "meaning": "damped runs: residual = damping loss + integration error (reported, not a gate)"}
            else:
                led = {"status": "pe_release_only", "reason": rec["G_GB_reg_reason"], "at_step": sep_reg,
                       "W_ext_fJ": w_ext, "W_z_fJ": wz[i_sep], "W_lat_fJ": wl[i_sep],
                       "E_gb_fJ": None, "dKE_fJ": dke, "dPE_fJ": dpe,
                       "E_release_from_pe_fJ": e_rel_pe, "G_release_from_pe_Jm2": g_rel_pe,
                       "residual_fJ": None, "residual_frac": None,
                       "meaning": "engpot omitted/invalid: E_release_from_pe = W_ext - dKE - dPE from ghost-image "
                                  "compute pe (zeta=0: direct total fracture release energy; damped: includes damping loss)"}
        rec["ledger_reg"] = led

        # four registered readouts on the 200-step position record
        broken_at = {ev["pair"]: ev["step"] for ev in events}
        last_step = groups[-1]["step"]
        targets = {"sigma_init": st_init, "sigma_peak": st_pk, "separation": sep_reg,
                   "unload_end": last_step if unload else None}
        frame_of = {k: (_nearest_frame(int(t), REG_DEFS["pos_rec_every"], last_step) if t is not None else None)
                    for k, t in targets.items()}
        got: dict = {}
        for step, pdict, lx, ly in iter_pos_dump(raw_dir / "posfine.dump", {f for f in frame_of.values() if f is not None}):
            got[step] = (pdict, lx, ly)
        ro: dict = {}
        for k, t in targets.items():
            f = frame_of[k]
            if t is None:
                ro[k] = {"status": "N/A", "reason": "no_target"}
                continue
            if f not in got:
                ro[k] = {"status": "N/A", "reason": "frame_missing", "target_step": int(t)}
                continue
            pdict, lx, ly = got[f]
            act = {pr for pr in init_bonds_map if pr not in broken_at or broken_at[pr] > f}
            d = analyze_nonbonded_and_closure(pdict, init_bonds_map, act, 0.5, E_GPa, nu, f_rc_med, box_xy=(lx, ly))
            ro[k] = {"status": "ok", "target_step": int(t), "dump_step": f, "offset_steps": f - int(t),
                     "n_nb_overlap_never": d["n_nb_overlap_never"], "n_nb_overlap_broken": d["n_nb_overlap_broken"],
                     "max_nb_pen_never_nm": d["max_nb_pen_never_nm"], "max_closure_over_dc": d["max_closure_over_dc"],
                     "rho_omitted_max": d["rho_omitted_max"], "omitted_repulsion_class": d["omitted_repulsion_class"]}
        rec["readouts_reg"] = ro

    cols = ["step", "phase", "sigma_zz_MPa", "sigma_xx_bed_MPa", "sigma_yy_bed_MPa", "H_bed_um", "ratio_bed",
            "ratio_box", "in_window", "checked"]
    with (raw_dir / "lateral_rows.csv").open("w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in lat_rows:
            w.writerow({c: (repr(r[c]) if isinstance(r[c], float) else r[c]) for c in cols})

    content = {}
    for name in DETERMINISM_FILES + ("log.lammps", "stdout.txt", "stderr.txt", "lateral_rows.csv"):
        p = raw_dir / name
        if p.is_file():
            content[name] = _sha256_file(p)
    rec["raw_content_sha256"] = content
    if rr.get("gzip", True):
        for name in RAW_GZIP:
            if (raw_dir / name).is_file():
                _gzip_deterministic(raw_dir / name)
    rec["raw_sha256sums_sha256"] = _write_sha256sums(raw_dir)
    reg_dir = out_dir / "registered"
    reg_dir.mkdir(parents=True, exist_ok=True)
    _write_json_atomic(reg_dir / f"{run_id}.json", rec)
    return rec


def build_aux_specs() -> list[dict]:
    """Two zeta_damp = 0 auxiliary runs (energy-ledger check · fix plan P2-03) — not part of the 54-run matrix."""
    return [
        {"run_id": "AUX_zeta0_S101_Cmean_A1", "geom_seed": 101, "arm": "C-mean_A1", "assign_seed": 1, "zeta_damp": 0.0},
        {"run_id": "AUX_zeta0_S101_A1_a1", "geom_seed": 101, "arm": "A1", "assign_seed": 1, "zeta_damp": 0.0},
    ]


def build_54_matrix(smoke_only: bool = False) -> list[dict]:
    if smoke_only:
        return [
            {"run_id": "S101_Cmean_A1", "geom_seed": 101, "arm": "C-mean_A1", "assign_seed": 1},
            {"run_id": "S101_Cbulk", "geom_seed": 101, "arm": "C-bulk", "assign_seed": 1},
            {"run_id": "S101_A1_a1", "geom_seed": 101, "arm": "A1", "assign_seed": 1},
            {"run_id": "S101_A2plus_a1", "geom_seed": 101, "arm": "A2+", "assign_seed": 1},
            {"run_id": "S101_A2minus_a1", "geom_seed": 101, "arm": "A2-", "assign_seed": 1},
        ]
    specs = []
    # Core 36 runs: 3 geometry seeds x 12 arms
    for gs in (101, 202, 303):
        specs.append({"run_id": f"S{gs}_Cmean_A1", "geom_seed": gs, "arm": "C-mean_A1", "assign_seed": 1})
        specs.append({"run_id": f"S{gs}_Cbulk", "geom_seed": gs, "arm": "C-bulk", "assign_seed": 1})
        for a_s in (1, 2, 3):
            specs.append({"run_id": f"S{gs}_A1_a{a_s}", "geom_seed": gs, "arm": "A1", "assign_seed": a_s})
        for a_s in (1, 2):
            specs.append({"run_id": f"S{gs}_A2plus_a{a_s}", "geom_seed": gs, "arm": "A2+", "assign_seed": a_s})
        for a_s in (1, 2):
            specs.append({"run_id": f"S{gs}_A2minus_a{a_s}", "geom_seed": gs, "arm": "A2-", "assign_seed": a_s})
        for a_s in (1, 2):
            specs.append({"run_id": f"S{gs}_A3_a{a_s}", "geom_seed": gs, "arm": "A3", "assign_seed": a_s})
        specs.append({"run_id": f"S{gs}_Cmean_A3", "geom_seed": gs, "arm": "C-mean_A3", "assign_seed": 1})

    # Sensitivity 16 paired runs (geom_seed=101, assign_seed=1): A1 + C-mean_A1
    sens_knobs = [
        ("W0p5", {"W_scale": 0.5}),
        ("W2p0", {"W_scale": 2.0}),
        ("E27p4", {"E_GPa": 27.4, "nu": 0.37}),
        ("rs0p5", {"r_s": 0.5}),
        ("rs2p0", {"r_s": 2.0}),
        ("LEFM", {"law_form": "lefm_equivalent"}),
        ("KnEd", {"Kn_law": "bpm_E_over_d"}),
        ("Box2x", {"L0_um": 24.0}),
    ]
    for tag, kw in sens_knobs:
        for arm, atag in [("A1", "A1"), ("C-mean_A1", "Cmean")]:
            d = {"run_id": f"SENS_{tag}_{atag}", "geom_seed": 101, "arm": arm, "assign_seed": 1}
            d.update(kw)
            specs.append(d)

    # + 2 single C-mean_A1 runs: rate_half + load_unload (total = 36 + 16 + 2 = 54!)
    specs.append({"run_id": "SENS_rateHalf_Cmean", "geom_seed": 101, "arm": "C-mean_A1", "assign_seed": 1, "rate_scale": 0.5})
    specs.append({"run_id": "SENS_unload_Cmean", "geom_seed": 101, "arm": "C-mean_A1", "assign_seed": 1, "unload_eps": "AUTO"})
    assert len(specs) == 54, len(specs)
    return specs


# ---------------------------------------------------------------------------
# REQ03B rerun — driver helpers (registration docs/reviews/req03b_rerun_registration_20261209.md)
# ---------------------------------------------------------------------------
GEOM_MEMBERS = {(101, 12.0): "pellet_54/geometries/go_s101_L12.json",
                (202, 12.0): "pellet_54/geometries/go_s202_L12.json",
                (303, 12.0): "pellet_54/geometries/go_s303_L12.json",
                (101, 24.0): "pellet_54/geometries/go_s101_L24.json"}


def extract_geometry_from_zip(zip_path: Path, zip_sha256: str, geom_dir: Path, needed=None, dry_run: bool = False) -> list:
    """Copy the geometry caches out of the agy raw-output ZIP after checking the ZIP sha256 and each member against
    the ZIP's own SHA256SUMS.txt.  Only geometry members are read.  Any mismatch -> SystemExit (nothing written)."""
    import zipfile

    zip_path = Path(zip_path)
    if not zip_path.is_file():
        raise SystemExit(f"geom_zip_missing: {zip_path.name}")
    if _sha256_file(zip_path) != zip_sha256:
        raise SystemExit("geom_zip_sha256_mismatch")
    keys = sorted(needed) if needed is not None else sorted(GEOM_MEMBERS)
    blobs = {}
    with zipfile.ZipFile(zip_path) as z:
        sums = {}
        for ln in z.read("SHA256SUMS.txt").decode("utf-8").splitlines():
            if ln.strip():
                h, rel = ln.split(None, 1)
                sums[rel.strip().lstrip("*")] = h
        for key in keys:
            name = GEOM_MEMBERS.get((int(key[0]), float(key[1])))
            if name is None or name not in sums:
                raise SystemExit(f"geom_member_not_listed: {key}")
            data = z.read(name)
            if _sha256_bytes(data) != sums[name]:
                raise SystemExit(f"geom_member_sha256_mismatch: {Path(name).name}")
            blobs[Path(name).name] = data
    if dry_run:
        return sorted(blobs)
    geom_dir = Path(geom_dir)
    geom_dir.mkdir(parents=True, exist_ok=True)
    for name, data in blobs.items():
        dst = geom_dir / name
        if dst.is_file() and dst.read_bytes() != data:
            raise SystemExit(f"geometry_cache_differs: {name}")
    out = []
    for name, data in sorted(blobs.items()):
        dst = geom_dir / name
        if not dst.is_file():
            dst.write_bytes(data)
        out.append(dst)
    return out


def load_dt_pin(path: Path, sha256: str) -> dict:
    """The executed dt (old dt_energy_precheck.json) pinned by sha256 -> {"flat_punch": chosen, "bpm_E_over_d": chosen|None}."""
    path = Path(path)
    if not path.is_file():
        raise SystemExit(f"dt_pin_missing: {path.name}")
    if _sha256_file(path) != sha256:
        raise SystemExit("dt_pin_sha256_mismatch")
    d = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for kn in ("flat_punch", "bpm_E_over_d"):
        blk = d.get(kn)
        if blk is None:
            if kn == "flat_punch":
                raise SystemExit("dt_pin_without_flat_punch")
            out[kn] = None
            continue
        ch = blk.get("chosen") if isinstance(blk, dict) else None
        if not isinstance(ch, dict) or not all(k in ch for k in ("div", "dt_us", "dt_basis")):
            raise SystemExit(f"dt_pin_bad_structure: {kn}")
        if not (isinstance(ch["dt_us"], float) and math.isfinite(ch["dt_us"]) and ch["dt_us"] > 0.0):
            raise SystemExit(f"dt_pin_bad_dt: {kn}")
        out[kn] = dict(ch, T_b_min_ns=blk.get("T_b_min_ns"))
    return out


def determinism_check(reg_dir: Path, pairs=DETERMINISM_PAIRS) -> dict:
    """Same-input pairs (fix plan §2-1 (가) · Q6) must give byte-identical raw outputs (log/stdout/stderr excluded)."""
    res = []
    for a, b in pairs:
        pa, pb = Path(reg_dir) / f"{a}.json", Path(reg_dir) / f"{b}.json"
        if not (pa.is_file() and pb.is_file()):
            res.append({"a": a, "b": b, "status": "missing", "differing": []})
            continue
        ca = json.loads(pa.read_text(encoding="utf-8")).get("raw_content_sha256", {})
        cb = json.loads(pb.read_text(encoding="utf-8")).get("raw_content_sha256", {})
        diff = [n for n in DETERMINISM_FILES if ca.get(n) is None or ca.get(n) != cb.get(n)]
        same_in = ca.get("in.pellet") == cb.get("in.pellet") and ca.get("pellet.data") == cb.get("pellet.data")
        status = "identical" if not diff else ("outputs_differ" if same_in else "inputs_differ")
        res.append({"a": a, "b": b, "status": status, "differing": diff})
    return {"pairs": res, "all_identical": all(r["status"] == "identical" for r in res),
            "compared_files": list(DETERMINISM_FILES)}


def compare_legacy_csv(out_dir: Path, csv_path: Path, exclude=("elapsed_s",)) -> dict:
    """New main JSONs vs the executed 12-07 CSV, cell by cell as the CSV writer renders them — counts only."""
    out_dir = Path(out_dir)
    with Path(csv_path).open("r", encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        cols = list(rd.fieldnames or [])
        old_rows = list(rd)
    fields = {c: {"same": 0, "diff": 0, "missing": 0} for c in cols if c not in exclude}
    runs_missing = runs_with_diff = 0
    for orow in old_rows:
        p = out_dir / f"{orow['run_id']}.json"
        if not p.is_file():
            runs_missing += 1
            for c in fields:
                fields[c]["missing"] += 1
            continue
        new = json.loads(p.read_text(encoding="utf-8"))
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n", restval="", extrasaction="ignore")
        w.writerow({c: new[c] for c in cols if c in new})
        cells = dict(zip(cols, next(csv.reader(io.StringIO(buf.getvalue())))))
        nd = 0
        for c in fields:
            if c not in new:
                fields[c]["missing"] += 1
                nd += 1
            elif cells[c] == orow[c]:
                fields[c]["same"] += 1
            else:
                fields[c]["diff"] += 1
                nd += 1
        runs_with_diff += 1 if nd else 0
    res = {"n_runs": len(old_rows), "runs_missing": runs_missing, "runs_with_diff": runs_with_diff,
           "fields": fields, "fields_with_diff": sorted(c for c, v in fields.items() if v["diff"] or v["missing"]),
           "all_same": runs_missing == 0 and runs_with_diff == 0, "excluded": list(exclude)}
    print(f"LEGACY COMPARE runs={res['n_runs']} missing={runs_missing} runs_with_diff={runs_with_diff} "
          f"fields_with_diff={len(res['fields_with_diff'])}")
    return res


def _fixture_geometry() -> dict:
    """7 x 7 x 5 simple cubic lattice (R 0.5 um · spacing 0.9 um · box 6.3 um > 2 x comm cutoff) for the grammar fixture."""
    nx = ny = 7
    nz, s, R = 5, 0.9, 0.5
    pos, idx = [], {}
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                idx[(i, j, k)] = len(pos) + 1
                pos.append([i * s + 0.25, j * s + 0.25, R + k * s])
    a = math.sqrt(R * R - 0.25 * s * s)
    pairs = []
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                me = idx[(i, j, k)]
                for (di, dj, dk) in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                    if dk and k + 1 >= nz:
                        continue
                    other = idx[((i + di) % nx, (j + dj) % ny, k + dk)]
                    nzc = (1.0 if dk else 0.0) * (1.0 if other > me else -1.0)
                    pairs.append([min(me, other), max(me, other), s, a, nzc])
    return {"geom_seed": 0, "L0_um": 6.3, "lambda_expand": 1.0, "radius_rescale_factor": 1.0, "box_final_um": nx * s,
            "lz_bed_um": R + (nz - 1) * s + R, "porosity_pct": 47.6, "porosity_definition": "fixture_lattice",
            "n_particles": len(pos), "n_bonds": len(pairs), "coord_Z_mean": 2.0 * len(pairs) / len(pos),
            "a_mean_um": a, "a_max_um": a, "a_min_um": a, "gen_elapsed_s": 0.0, "positions": pos, "pairs": pairs}


def run_grammar_fixture(lmp_bin: str, out_dir: Path, dt_us: float, dt_basis: str, with_engpot: bool = True) -> dict:
    """One short record-mode run on a 245-sphere lattice (load to 0.002 then unload · 2,000 steps; rate_scale 35 ->
    50 load ticks of 4e-5 strain, 8 points <= 3e-4; E_GPa 44.12 -> real E_eff ~12.2 GPa so sigma_zz >= 2 MPa on >=3
    ticks <= 3e-4 and both eeff_window & lateral_reg are genuinely exercised) with the real binary."""
    fx_dir = Path(out_dir) / ("fixture" if with_engpot else "fixture_no_engpot")
    fx_dir.mkdir(parents=True, exist_ok=True)
    spec = {"run_id": "FIXTURE_grammar", "geom_seed": 0, "arm": "C-mean_A1", "assign_seed": 1, "unload_eps": 0.002,
            "rate_scale": 35.0, "E_GPa": 44.12,
            "rerun": {"mode": "record_v1", "role": "fixture", "engpot": with_engpot}}
    res = {"status": "technical_failure", "reason": "", "engpot_status": None, "with_engpot": with_engpot,
           "eeff_window_status": None, "lateral_reg_status": None,
           "engpot_step0_max_fJ": None, "engpot_step0_sum_fJ": None, "trace_pe_step0_fJ": None}
    try:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            run_single_pellet_arm(lmp_bin, spec, _fixture_geometry(), dt_us, dt_basis, fx_dir)
        reg = json.loads((fx_dir / "registered" / "FIXTURE_grammar.json").read_text(encoding="utf-8"))
        content = reg.get("raw_content_sha256", {})
        need = [n for n in DETERMINISM_FILES + ("log.lammps",) if n not in content]
        res["engpot_status"] = reg.get("engpot_status")
        res["engpot_step0_max_fJ"] = reg.get("engpot_step0_max_fJ")
        res["engpot_step0_sum_fJ"] = reg.get("engpot_step0_sum_fJ")
        res["trace_pe_step0_fJ"] = reg.get("trace_pe_step0_fJ")
        res["eeff_window_status"] = reg.get("eeff_window", {}).get("status")
        res["lateral_reg_status"] = reg.get("lateral_reg", {}).get("status")
        res["trace_steps_with_two_rows"] = reg.get("trace_steps_with_two_rows")
        res["trace_steps_with_more_rows"] = reg.get("trace_steps_with_more_rows")
        if need:
            res["reason"] = "missing_raw:" + ",".join(need)
        elif reg.get("trace_status") != "ok":
            res["reason"] = "trace_unusable"
        elif with_engpot and res["engpot_status"] != "ok":
            res["reason"] = f"engpot_{res['engpot_status']}"
        elif res["eeff_window_status"] != "ok":
            res["reason"] = f"eeff_window_{res['eeff_window_status']}"
        elif res["lateral_reg_status"] != "ok":
            res["reason"] = f"lateral_reg_{res['lateral_reg_status']}"
        else:
            res["status"] = "ok"
    except Exception as exc:   # noqa: BLE001 — any failure here stops the job before the 54 runs
        res["reason"] = _sanitize_error(f"{type(exc).__name__}: {exc}", (out_dir, fx_dir))
    _write_json_atomic(fx_dir / "grammar_fixture_result.json", res)
    return res


def _rerun_role(run_id: str) -> str:
    for a, b in DETERMINISM_PAIRS:
        if run_id == a:
            return f"determinism_pair_of:{b}"
        if run_id == b:
            return f"determinism_pair_of:{a}"
    return "aux_zeta0" if run_id.startswith("AUX_zeta0_") else "main"


def _rerun_checks(args, lmp_bin: str, out_dir: Path, run_help: bool) -> list[str]:
    """Shared by --preflight and the rerun driver: nothing is written, LAMMPS runs only for `-h` (optional)."""
    probs = []
    if not args.lmp_sha256:
        probs.append("lmp_sha256_not_given")
    elif not Path(lmp_bin).is_file():
        probs.append("lmp_missing")
    elif _sha256_file(Path(lmp_bin)) != args.lmp_sha256:
        probs.append("lmp_sha256_mismatch")
    elif run_help:
        try:
            hp = subprocess.run([lmp_bin, "-h"], capture_output=True, text=True, timeout=120)
            if "BPM" not in hp.stdout:
                probs.append("lmp_without_BPM_package")
        except Exception:   # noqa: BLE001
            probs.append("lmp_help_failed")
    if not (args.dt_pin and args.dt_pin_sha256):
        probs.append("dt_pin_not_given")
    else:
        try:
            load_dt_pin(Path(args.dt_pin), args.dt_pin_sha256)
        except SystemExit as exc:
            probs.append(str(exc))
    if args.geom_zip:
        try:
            extract_geometry_from_zip(Path(args.geom_zip), args.geom_zip_sha256 or "", out_dir / "geometries", dry_run=True)
        except SystemExit as exc:
            probs.append(str(exc))
    if args.min_free_gb > 0:
        probe = out_dir
        while not probe.exists() and probe != probe.parent:
            probe = probe.parent
        free_gb = shutil.disk_usage(probe).free / 1e9
        if free_gb < args.min_free_gb:
            probs.append(f"disk_free_below_{args.min_free_gb:g}GB")
    if (out_dir / "registered" / "RERUN_DONE.json").is_file():
        probs.append("rerun_already_done")
    return probs


def _main_rerun(args) -> int:
    lmp_bin = shutil.which(args.lmp) or args.lmp
    out_dir = Path(args.out_dir)
    print(f"RERUN python {sys.version.split()[0]} numpy {np.__version__}", flush=True)
    probs = _rerun_checks(args, lmp_bin, out_dir, run_help=args.preflight)
    if args.preflight:
        for p in probs:
            print(f"PREFLIGHT STOP code={p}")
        print("PREFLIGHT OK" if not probs else f"PREFLIGHT FAIL {len(probs)}")
        return 0 if not probs else 2
    if probs:
        for p in probs:
            print(f"RERUN STOP code={p}")
        return 2
    out_dir.mkdir(parents=True, exist_ok=True)
    reg_dir = out_dir / "registered"
    reg_dir.mkdir(exist_ok=True)
    geom_dir = out_dir / "geometries"
    geom_dir.mkdir(exist_ok=True)

    specs = build_54_matrix(smoke_only=args.smoke_test)
    aux = build_aux_specs() if args.aux_zeta0 else []
    allspecs = specs + aux
    needed = sorted({(s["geom_seed"], float(s.get("L0_um", 12.0))) for s in allspecs})
    if args.geom_zip:
        extract_geometry_from_zip(Path(args.geom_zip), args.geom_zip_sha256, geom_dir, needed)
    geoms = {}
    for gs, L0 in needed:
        gp = geom_dir / f"go_s{gs}_L{int(L0)}.json"
        if not gp.is_file():   # the rerun never regenerates a packing (a new packing = a different bed)
            print(f"RERUN STOP code=geometry_cache_missing name={gp.name}")
            return 2
        geoms[(gs, L0)] = json.loads(gp.read_text(encoding="utf-8"))

    pin = load_dt_pin(Path(args.dt_pin), args.dt_pin_sha256)
    kns = ["flat_punch"] + (["bpm_E_over_d"] if any(s.get("Kn_law") == "bpm_E_over_d" for s in allspecs) else [])
    dt_check = {}
    for kn in kns:
        p = pin.get(kn)
        if p is None:
            print(f"RERUN STOP code=dt_pin_without_{kn}")
            return 3
        chk = run_dt_energy_precheck(lmp_bin, geoms[(101, 12.0)], Kn_law=kn, keep_dir=out_dir / "raw" / f"_dt_precheck_{kn}")
        trial = next((t for t in chk["trials"] if t["div"] == p["div"]), None)
        dt_same = (chk["T_b_min_ns"] * 1e-3) / float(p["div"]) == p["dt_us"]
        fl_pin = p.get("fluct")
        fl_run = trial.get("fluct") if trial else None
        fl_diff = (fl_run - fl_pin) if (fl_pin is not None and fl_run is not None) else None
        fl_same = bool(fl_pin is not None and fl_run is not None and fl_run == fl_pin)
        ok = bool(trial is not None and trial.get("rc") == 0 and trial.get("pass")) and dt_same
        dt_check[kn] = {"pinned": p, "rerun": chk, "pinned_div_passes_here": bool(trial and trial.get("pass")),
                        "dt_us_bitwise_equal_for_pinned_div": dt_same, "fluct_diff": fl_diff,
                        "fluct_bitwise_equal": fl_same, "ok": ok}
        print(f"RERUN dt pin {kn}: {'ok' if ok else 'STOP'}", flush=True)
    _write_json_atomic(reg_dir / "dt_pin_check.json", dt_check)
    if not all(v["ok"] for v in dt_check.values()):
        print("RERUN STOP code=dt_pin_not_reproduced")
        return 3
    dtc = {kn: {"dt_us": pin[kn]["dt_us"], "dt_basis": pin[kn]["dt_basis"]} for kn in kns}

    with_engpot = not bool(args.no_engpot)
    engpot_omitted_reason = "cli_no_engpot" if args.no_engpot else ""
    if args.grammar_fixture:
        if with_engpot:
            fx = run_grammar_fixture(lmp_bin, out_dir, dtc["flat_punch"]["dt_us"], dtc["flat_punch"]["dt_basis"])
            print(f"RERUN fixture {fx['status']} engpot={fx['engpot_status']}", flush=True)
            if fx["status"] != "ok":
                fx2 = run_grammar_fixture(lmp_bin, out_dir, dtc["flat_punch"]["dt_us"], dtc["flat_punch"]["dt_basis"],
                                          with_engpot=False)
                print(f"RERUN fixture without engpot {fx2['status']}", flush=True)
                if fx2["status"] != "ok":
                    print("RERUN STOP code=grammar_fixture_failed")
                    return 3
                with_engpot = False
                engpot_omitted_reason = (
                    "upstream_single_pbc_bug" if fx.get("engpot_status") == "pbc_corrupt"
                    else (fx.get("reason") or "fixture_engpot_failed")
                )
        else:
            fx2 = run_grammar_fixture(lmp_bin, out_dir, dtc["flat_punch"]["dt_us"], dtc["flat_punch"]["dt_basis"],
                                      with_engpot=False)
            print(f"RERUN fixture without engpot {fx2['status']}", flush=True)
            if fx2["status"] != "ok":
                print("RERUN STOP code=grammar_fixture_failed")
                return 3

    for s in allspecs:
        rr_spec = {"mode": "record_v1", "role": _rerun_role(s["run_id"]), "engpot": with_engpot}
        if not with_engpot and engpot_omitted_reason:
            rr_spec["engpot_omitted_reason"] = engpot_omitted_reason
        s["rerun"] = rr_spec
        if args.vz_lin_height != "H_eff":
            s["vz_lin_height"] = args.vz_lin_height
        if args.ctrl_volume != "box":
            s["ctrl_volume"] = args.ctrl_volume

    # REQ03B-RR-P2-03: fail closed if an existing partial output directory used a different engpot or dynamics mode
    for s in allspecs:
        rp = reg_dir / f"{s['run_id']}.json"
        if not rp.is_file():
            continue
        try:
            prev_reg = json.loads(rp.read_text(encoding="utf-8"))
        except Exception:   # noqa: BLE001 — truncated/corrupt file will be re-run by _done()
            continue
        if not isinstance(prev_reg, dict):
            continue
        prev_eng = bool(prev_reg.get("engpot_requested", prev_reg.get("engpot_status") != "missing"))
        prev_dyn = prev_reg.get("dynamics") or {}
        if (prev_eng != with_engpot
                or prev_dyn.get("vz_lin_height", "H_eff") != args.vz_lin_height
                or prev_dyn.get("ctrl_volume", "box") != args.ctrl_volume):
            print(f"RERUN STOP code=resume_mode_mismatch run_id={s['run_id']}")
            return 2

    results: dict = {}
    failed: dict = {}

    def _done(rid: str) -> bool:
        mp, rp, sp = out_dir / f"{rid}.json", reg_dir / f"{rid}.json", out_dir / "raw" / rid / "SHA256SUMS"
        if not (mp.is_file() and rp.is_file() and sp.is_file()):
            return False
        try:
            mobj = json.loads(mp.read_text(encoding="utf-8"))
            robj = json.loads(rp.read_text(encoding="utf-8"))
        except Exception:   # noqa: BLE001 — truncated JSON from SIGKILL/TIMEOUT is re-run cleanly
            return False
        return isinstance(mobj, dict) and isinstance(robj, dict)

    def _run_one(s: dict):
        rid = s["run_id"]
        if _done(rid):
            return json.loads((out_dir / f"{rid}.json").read_text(encoding="utf-8"))
        g = geoms[(s["geom_seed"], float(s.get("L0_um", 12.0)))]
        d = dtc["bpm_E_over_d"] if s.get("Kn_law") == "bpm_E_over_d" else dtc["flat_punch"]
        try:
            r = run_single_pellet_arm(lmp_bin, s, g, d["dt_us"], d["dt_basis"], out_dir)
        except Exception as exc:   # noqa: BLE001 — recorded as a technical failure, the other runs continue
            failed[rid] = _sanitize_error(f"{type(exc).__name__}: {exc}", (out_dir,))
            _write_json_atomic(reg_dir / f"{rid}.failed.json", {"run_id": rid, "error": failed[rid]})
            print(f"[FAIL] {rid} technical failure", flush=True)
            return None
        (reg_dir / f"{rid}.failed.json").unlink(missing_ok=True)
        return r

    need_first = any(s.get("unload_eps") == "AUTO" for s in allspecs)
    first = [s for s in allspecs if need_first and s["run_id"] == "S101_Cmean_A1"]
    rest = [s for s in allspecs if not (need_first and s["run_id"] == "S101_Cmean_A1")]
    for s in first:
        results[s["run_id"]] = _run_one(s)
    for s in rest:
        if s.get("unload_eps") == "AUTO":
            base_r = results.get("S101_Cmean_A1")
            if base_r is None:
                failed[s["run_id"]] = "dependency: S101_Cmean_A1 failed"
                continue
            eps_init_est = (base_r["sigma_init_MPa"] / (base_r["E_eff_GPa"] * 1000.0)) if base_r["E_eff_GPa"] > 0 else 0.5 * base_r["eps_peak"]
            s["unload_eps"] = round(0.5 * (eps_init_est + base_r["eps_peak"]), 6)
    rest = [s for s in rest if s["run_id"] not in failed]
    rest.sort(key=lambda s: (float(s.get("L0_um", 12.0)) ** 3) / float(s.get("rate_scale", 1.0)), reverse=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(_run_one, s): s["run_id"] for s in rest}
        for fut in concurrent.futures.as_completed(futs):
            results[futs[fut]] = fut.result()

    ok54 = [s for s in specs if results.get(s["run_id"]) is not None]
    if len(ok54) == len(specs):   # the executed-definition CSV and summary keep the d94c55861 format
        ordered = [results[s["run_id"]] for s in specs]
        cols = list(ordered[0].keys())
        with (out_dir / "req03_trackB_pellet.csv").open("w", encoding="utf-8", newline="\n") as f:
            w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
            w.writeheader()
            for r in ordered:
                w.writerow(r)
        e_ids = [rid for rid in ("S101_Cmean_A1", "S101_Cbulk", "S101_A1_a1", "S101_A2plus_a1", "S101_A2minus_a1", "S101_A3_a1") if rid in results]
        e_vals = [results[rid]["E_eff_GPa"] for rid in e_ids]
        spread = (max(e_vals) - min(e_vals)) / min(e_vals) if e_vals and min(e_vals) > 0 else float("nan")
        summary = {"suite": "REQ03B-R2-1207_pellet_suite", "smoke_only": args.smoke_test,
                   "lmp_sha256": _sha256_file(Path(lmp_bin)), "n_runs_completed": len(ordered),
                   "E_eff_invariance_seed101_ids": e_ids, "E_eff_invariance_seed101_rel_spread": spread,
                   "E_eff_invariance_pass_le_0p5pct": bool(spread <= 0.005),
                   "dt_precheck": {"flat_punch": dt_check["flat_punch"]["rerun"],
                                   "bpm_E_over_d": dt_check.get("bpm_E_over_d", {}).get("rerun")}}
        (out_dir / "req03_trackB_pellet_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
    if aux:
        rows_aux = [results[s["run_id"]] for s in aux if results.get(s["run_id"]) is not None]
        if rows_aux:
            with (reg_dir / "req03b_aux_zeta0.csv").open("w", encoding="utf-8", newline="\n") as f:
                w = csv.DictWriter(f, fieldnames=list(rows_aux[0].keys()), lineterminator="\n")
                w.writeheader()
                for r in rows_aux:
                    w.writerow(r)

    det = determinism_check(reg_dir)
    _write_json_atomic(reg_dir / "determinism_check.json", det)
    lat = {"unmet": 0, "met": 0, "na": 0}
    for s in specs:
        p = reg_dir / f"{s['run_id']}.json"
        if p.is_file():
            v = json.loads(p.read_text(encoding="utf-8"))["lateral_reg"].get("lateral_control_unmet_reg")
            lat["na" if v is None else ("unmet" if v else "met")] += 1
    marker = {"version": REG_DEFS["version"], "registration": REG_DEFS["registration"],
              "n_main_specs": len(specs), "n_main_done": len(ok54), "n_aux_specs": len(aux),
              "n_aux_done": sum(1 for s in aux if results.get(s["run_id"]) is not None),
              "failed": sorted(failed), "determinism_all_identical": det["all_identical"],
              "lateral_reg_counts": lat, "python": sys.version.split()[0], "numpy": np.__version__,
              "lmp_sha256": _sha256_file(Path(lmp_bin)), "dt_pin_ok": True, "engpot_recorded": with_engpot,
              "engpot_omitted_reason": engpot_omitted_reason,
              "dynamics": {"vz_lin_height": args.vz_lin_height, "ctrl_volume": args.ctrl_volume}}
    done = not failed and len(ok54) == len(specs) and marker["n_aux_done"] == len(aux)
    _write_json_atomic(reg_dir / ("RERUN_DONE.json" if done else "RERUN_PARTIAL.json"), marker)
    if done:
        (reg_dir / "RERUN_PARTIAL.json").unlink(missing_ok=True)
    n_det = sum(1 for r in det["pairs"] if r["status"] == "identical")
    # completion counts only — the lateral verdict counts stay in RERUN_DONE.json (registration §9: opened later)
    print(f"=== RERUN {'COMPLETE' if done else 'PARTIAL'} main {len(ok54)}/{len(specs)} aux {marker['n_aux_done']}/{len(aux)} "
          f"failed {len(failed)} determinism {n_det}/{len(det['pairs'])} ===", flush=True)
    return 0 if done else 4


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lmp", default=str(Path.home() / "src/lammps/src/lmp_serial"))
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--smoke-test", action="store_true")
    ap.add_argument("--skip-box2x", action="store_true", help="Defer L0=24 um (16,897-particle) pair if running quick pass")
    rg = ap.add_argument_group("REQ03B rerun (registration docs/reviews/req03b_rerun_registration_20261209.md)")
    rg.add_argument("--rerun-record", action="store_true",
                    help="record mode: same dynamics, raw outputs kept, registered definitions in registered/")
    rg.add_argument("--preflight", action="store_true", help="rerun checks only (no LAMMPS run, nothing written)")
    rg.add_argument("--lmp-sha256", default="", help="pinned sha256 of the LAMMPS binary")
    rg.add_argument("--geom-zip", default="", help="agy raw-output ZIP holding the four geometry caches")
    rg.add_argument("--geom-zip-sha256", default="")
    rg.add_argument("--dt-pin", default="", help="executed dt_energy_precheck.json (dt is pinned to it)")
    rg.add_argument("--dt-pin-sha256", default="")
    rg.add_argument("--min-free-gb", type=float, default=0.0)
    rg.add_argument("--aux-zeta0", action="store_true", help="add the two zeta_damp = 0 auxiliary runs")
    rg.add_argument("--grammar-fixture", action="store_true", help="short real-binary record run before the 54 runs")
    rg.add_argument("--no-engpot", action="store_true", help="omit compute bond/local engpot (REQ03B-RR-P1-01 Option A)")
    rg.add_argument("--vz-lin-height", choices=list(_VZ_LIN_HEIGHTS), default="H_eff",
                    help="dynamics opt-in (stage 2 only): affine start denominator")
    rg.add_argument("--ctrl-volume", choices=list(_CTRL_VOLUMES), default="box",
                    help="dynamics opt-in (stage 2 only): lateral controller volume")
    rg.add_argument("--compare-legacy-csv", default="", help="count same/different cells vs the executed CSV and exit")
    rg.add_argument("--legacy-csv-sha256", default="")
    args = ap.parse_args()

    if args.compare_legacy_csv:
        if args.legacy_csv_sha256 and _sha256_file(Path(args.compare_legacy_csv)) != args.legacy_csv_sha256:
            raise SystemExit("legacy_csv_sha256_mismatch")
        res = compare_legacy_csv(Path(args.out_dir), Path(args.compare_legacy_csv))
        rd = Path(args.out_dir) / "registered"
        rd.mkdir(parents=True, exist_ok=True)
        (rd / "legacy_compare_counts.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8", newline="\n")
        return
    if args.rerun_record or args.preflight:
        sys.exit(_main_rerun(args))
    if (args.vz_lin_height != "H_eff" or args.ctrl_volume != "box" or args.aux_zeta0 or args.grammar_fixture
            or args.no_engpot or args.lmp_sha256 or args.geom_zip or args.geom_zip_sha256 or args.dt_pin
            or args.dt_pin_sha256 or args.min_free_gb or args.legacy_csv_sha256):
        raise SystemExit("rerun options need --rerun-record (legacy mode = the d94c55861 suite, unchanged)")

    lmp_bin = shutil.which(args.lmp) or args.lmp
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    geom_dir = out_dir / "geometries"
    geom_dir.mkdir(exist_ok=True)

    specs = build_54_matrix(smoke_only=args.smoke_test)
    if args.skip_box2x:
        specs = [s for s in specs if s.get("L0_um", 12.0) < 20.0]

    # 1. Generate / load required geometries
    needed_geoms = sorted({(s["geom_seed"], float(s.get("L0_um", 12.0))) for s in specs})
    geoms = {}
    for gs, L0 in needed_geoms:
        gp = geom_dir / f"go_s{gs}_L{int(L0)}.json"
        geoms[(gs, L0)] = generate_go_geometry(lmp_bin, gp, gs, L0_um=L0)

    # 2. Run aggregate dt energy conservation precheck (§3-6)
    dt_check_main = run_dt_energy_precheck(lmp_bin, geoms[(101, 12.0)], Kn_law="flat_punch")
    print("[DT-CHECK flat_punch]", json.dumps(dt_check_main))
    dt_check_ed = None
    if any(s.get("Kn_law") == "bpm_E_over_d" for s in specs):
        dt_check_ed = run_dt_energy_precheck(lmp_bin, geoms[(101, 12.0)], Kn_law="bpm_E_over_d")
        print("[DT-CHECK bpm_E_over_d]", json.dumps(dt_check_ed))
    (out_dir / "dt_energy_precheck.json").write_text(
        json.dumps({"flat_punch": dt_check_main, "bpm_E_over_d": dt_check_ed}, indent=2) + "\n",
        encoding="utf-8", newline="\n",
    )

    # 3. Execute arms (run S101_Cmean_A1 first ONLY if SENS_unload_Cmean needs AUTO eps_u)
    results = {}
    need_first = any(s.get("unload_eps") == "AUTO" for s in specs)
    first_specs = [s for s in specs if need_first and s["run_id"] == "S101_Cmean_A1"]
    rest_specs = [s for s in specs if not (need_first and s["run_id"] == "S101_Cmean_A1")]

    def _run_one(s: dict) -> dict:
        rec_p = out_dir / f"{s['run_id']}.json"
        if rec_p.is_file():
            return json.loads(rec_p.read_text(encoding="utf-8"))
        g = geoms[(s["geom_seed"], float(s.get("L0_um", 12.0)))]
        dtc = dt_check_ed["chosen"] if s.get("Kn_law") == "bpm_E_over_d" else dt_check_main["chosen"]
        return run_single_pellet_arm(lmp_bin, s, g, dtc["dt_us"], dtc["dt_basis"], out_dir)

    for s in first_specs:
        r = _run_one(s)
        results[s["run_id"]] = r

    # Patch unload_eps = 0.5*(eps_init_approx + eps_peak) for SENS_unload_Cmean
    for s in rest_specs:
        if s.get("unload_eps") == "AUTO":
            base_r = results["S101_Cmean_A1"]
            eps_init_est = (base_r["sigma_init_MPa"] / (base_r["E_eff_GPa"] * 1000.0)) if base_r["E_eff_GPa"] > 0 else 0.5 * base_r["eps_peak"]
            s["unload_eps"] = round(0.5 * (eps_init_est + base_r["eps_peak"]), 6)

    # LPT order: launch largest (L0=24) & slowest (rate_scale=0.5) runs first to eliminate tail stragglers
    rest_specs.sort(key=lambda s: (float(s.get("L0_um", 12.0)) ** 3) / float(s.get("rate_scale", 1.0)), reverse=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(_run_one, s): s["run_id"] for s in rest_specs}
        for fut in concurrent.futures.as_completed(futs):
            rid = futs[fut]
            results[rid] = fut.result()

    # 4. E_eff invariance check on geom_seed=101 (§3-5: <= 0.5%)
    e_check_ids = [rid for rid in ("S101_Cmean_A1", "S101_Cbulk", "S101_A1_a1", "S101_A2plus_a1", "S101_A2minus_a1", "S101_A3_a1") if rid in results]
    e_vals = [results[rid]["E_eff_GPa"] for rid in e_check_ids]
    e_rel_spread = (max(e_vals) - min(e_vals)) / min(e_vals) if e_vals and min(e_vals) > 0 else float("nan")

    ordered = [results[s["run_id"]] for s in specs]
    csv_p = out_dir / "req03_trackB_pellet.csv"
    cols = list(ordered[0].keys())
    with csv_p.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in ordered:
            w.writerow(r)

    summary = {
        "suite": "REQ03B-R2-1207_pellet_suite",
        "smoke_only": args.smoke_test,
        "lmp_sha256": _sha256_file(Path(lmp_bin)),
        "n_runs_completed": len(ordered),
        "E_eff_invariance_seed101_ids": e_check_ids,
        "E_eff_invariance_seed101_rel_spread": e_rel_spread,
        "E_eff_invariance_pass_le_0p5pct": bool(e_rel_spread <= 0.005),
        "dt_precheck": {"flat_punch": dt_check_main, "bpm_E_over_d": dt_check_ed},
    }
    (out_dir / "req03_trackB_pellet_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"=== COMPLETE {len(ordered)} RUNS | E_eff spread (s101) = {e_rel_spread*100:.4f}% (PASS={summary['E_eff_invariance_pass_le_0p5pct']}) ===")


if __name__ == "__main__":
    main()
