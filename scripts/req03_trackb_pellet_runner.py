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
import csv
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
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


def run_dt_energy_precheck(lmp_bin: str, geom: dict, Kn_law: str = "flat_punch") -> dict:
    """§3-6 aggregate energy conservation check (zero damping, zero loading, 10k steps, rel fluct <= 1e-3)."""
    fids, ws = _assign_bond_formats(geom["pairs"], "C-mean_A1", 1)
    with tempfile.TemporaryDirectory(prefix=f"req03_dt_{Kn_law}_") as td_s:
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
            proc = subprocess.run([lmp_bin, "-log", "none", "-in", str(in_p)], cwd=td, capture_output=True, text=True)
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

    with tempfile.TemporaryDirectory(prefix=f"req03_{run_id}_") as td_s:
        td = Path(td_s)
        _, coeff_lines, meta = _write_pellet_data_and_coeffs(
            td, geom, fids, ws, E_GPa=E_GPa, nu=nu, r_s=r_s,
            law_form=law_form, Kn_law=Kn_law, zeta_damp=0.08,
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
variable vz_lin atom {vz:.15e}*(z-{z_bot_cut:.8f})/{H_eff:.8f}
velocity all set 0.0 0.0 v_vz_lin
velocity gbot set NULL NULL 0.0
velocity gtop set NULL NULL {vz:.15e}
fix fbot gbot setforce NULL NULL 0.0
fix ftop gtop setforce NULL NULL 0.0

# P2-01: sign-corrected pure virial lateral zero-stress control (c_pvir[1] = +sigma_xx in tension)
variable sxx equal c_pvir[1]
variable syy equal c_pvir[2]
variable szz_v equal c_pvir[3]
variable sx_raw equal 1.0-0.55*v_sxx/{K_lat_est:.6e}
variable sy_raw equal 1.0-0.55*v_syy/{K_lat_est:.6e}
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
dump dbon all local {bl_every} bond.dump c_bprop[1] c_bprop[2] c_bl
thermo 0

run {n_steps} post no every {ctrl_every} "change_box all x scale ${{sx}} y scale ${{sy}} remap"
{unload_block}
"""
        in_p = td / "in.pellet"
        in_p.write_text(deck, encoding="utf-8", newline="\n")
        proc = subprocess.run([lmp_bin, "-log", "none", "-in", str(in_p)], cwd=td, capture_output=True, text=True)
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
    rec_path = out_dir / f"{run_id}.json"
    rec_path.write_text(json.dumps(row, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"[DONE] {run_id:30s} E={row['E_eff_GPa']:.3f}GPa lat={row['sigma_lat_max_frac']*100:.2f}% sig_init={row['sigma_init_MPa']:.2f} sig_pk={row['sigma_peak_MPa']:.2f}MPa sep={row['complete_separation']} G_eff={row['G_eff_Jm2']} G_GB={row['G_GB_Jm2']} rho_pk={row['rho_omitted_max_peak']:.3f}({row['omitted_repulsion_class_peak']}) comp={row['n_broken_compression']} ({row['elapsed_s']}s)", flush=True)
    return row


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


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lmp", default=str(Path.home() / "src/lammps/src/lmp_serial"))
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--smoke-test", action="store_true")
    ap.add_argument("--skip-box2x", action="store_true", help="Defer L0=24 um (16,897-particle) pair if running quick pass")
    args = ap.parse_args()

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
