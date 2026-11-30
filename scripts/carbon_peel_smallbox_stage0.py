#!/usr/bin/env python3
"""
Stage 0 — Ag-C (top) <-> VGCF/CNF (bottom) interface-band small-box geometry,
porosity, composition, and 1,000-step LAMMPS `granular jkr` + `bpm/rotational`
timing/cost verification (NO peel calculation, 0 peel results).

Matches Kang et al. (2026) / Letter 3 §1 exact inputs:
  - Top layer (Ag-C): Denka CB 69 / Ag 23 / PVDF 8 wt% (rho = 1.58 / 10.49 / 1.79 g/cm3)
    Solid vol%: CB 86.76%, Ag 4.36%, PVDF 8.88%; target porosity = 38% (37-40%)
  - Bottom layer (VGCF/CNF): CNF 66.7 / SBR 33.3 wt% (rho = 1.60 / 0.94 g/cm3)
    Solid vol%: CNF 54.06%, SBR 45.94%; target total porosity = 70%
  - Units: LAMMPS `units micro` (um, pg, us) to avoid upstream `bond_bpm_rotational.cpp`
    EPSILON=1e-10 underflow in SI meters (Step B3 finding).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import subprocess
import tempfile
import time
from pathlib import Path


def build_stage0_bed(
    Lx: float = 2.0,
    Ly: float = 2.0,
    H_vgcf: float = 1.5,
    H_agc: float = 1.2,
    d_cnf: float = 0.25,
    d_cb_agg: float = 0.14,
    d_ag: float = 0.06,
    seed: int = 101,
) -> dict:
    """Build non-overlapping initial interface-band bed (periodic x, y; z: VGCF bottom, Ag-C top)."""
    rng = random.Random(seed)
    # 1) Mass -> solid volume fractions (Kang 2026 Table S2, S4)
    rho_cb, rho_ag, rho_pvdf = 1.58, 10.49, 1.79  # pg/um^3 == g/cm^3
    rho_cnf, rho_sbr = 1.60, 0.94

    v_cb_w = 69.0 / rho_cb
    v_ag_w = 23.0 / rho_ag
    v_pvdf_w = 8.0 / rho_pvdf
    v_agc_tot = v_cb_w + v_ag_w + v_pvdf_w
    fv_cb, fv_ag, fv_pvdf = v_cb_w / v_agc_tot, v_ag_w / v_agc_tot, v_pvdf_w / v_agc_tot

    v_cnf_w = 66.7 / rho_cnf
    v_sbr_w = 33.3 / rho_sbr
    v_vgcf_tot = v_cnf_w + v_sbr_w
    fv_cnf, fv_sbr = v_cnf_w / v_vgcf_tot, v_sbr_w / v_vgcf_tot

    # 2) Bottom VGCF layer (z in [0, H_vgcf]): periodic crossing CNF bead chains (`binder=none` -> CNF skeleton)
    # Target CNF solid volume inside VGCF box: (1 - 0.70) * fv_cnf * Lx * Ly * H_vgcf
    V_vgcf_box = Lx * Ly * H_vgcf
    target_V_cnf = (1.0 - 0.70) * fv_cnf * V_vgcf_box  # CNF-only solid vol (porosity 70% includes 45.9% SBR vol; CNF-only phi = 83.8%)
    r_cnf = 0.5 * d_cnf
    # Build straight/slightly wavy periodic fibers across x or y (bead spacing = d_cnf, non-overlapping bonded chain)
    n_beads_per_fiber = max(4, int(round(Lx / d_cnf)))
    spacing = Lx / n_beads_per_fiber
    vol_fiber = n_beads_per_fiber * (4.0 / 3.0) * math.pi * (r_cnf**3)
    n_fibers = max(4, int(round(target_V_cnf / vol_fiber)))

    atoms = []  # (id, type, x, y, z, diam, rho, mol_id)
    bonds = []  # (bond_type, id1, id2)
    # Types: 1=CNF, 2=CB_agg, 3=Ag
    # Place fibers in z layers without overlap
    fiber_centers = []
    mol = 0
    for f_idx in range(n_fibers):
        orient_x = (f_idx % 2 == 0)
        placed = False
        for _attempt in range(500):
            z_f = rng.uniform(r_cnf + 0.02, H_vgcf - r_cnf - 0.02)
            t_f = rng.uniform(0.0, Ly if orient_x else Lx)
            # Check vertical/lateral clearance against existing fibers
            ok = True
            for ox, tf0, z0 in fiber_centers:
                if abs(z_f - z0) < d_cnf * 1.02:
                    if ox == orient_x:
                        dt_p = abs(t_f - tf0)
                        L_p = Ly if orient_x else Lx
                        dt_p = min(dt_p, L_p - dt_p)
                        if dt_p < d_cnf * 1.02:
                            ok = False
                            break
                    else:
                        ok = False
                        break
            if ok:
                fiber_centers.append((orient_x, t_f, z_f))
                mol += 1
                first_id = len(atoms) + 1
                for k in range(n_beads_per_fiber):
                    pos_along = (k + 0.5) * spacing
                    x = pos_along if orient_x else t_f
                    y = t_f if orient_x else pos_along
                    atoms.append((len(atoms) + 1, 1, x, y, z_f, d_cnf, rho_cnf, mol))
                for k in range(n_beads_per_fiber):
                    a1 = first_id + k
                    a2 = first_id + ((k + 1) % n_beads_per_fiber)
                    bonds.append((1, a1, a2))  # periodic closed ring across box boundary!
                placed = True
                break
        if not placed:
            break

    n_cnf_beads = len(atoms)
    V_cnf_actual = n_cnf_beads * (4.0 / 3.0) * math.pi * (r_cnf**3)

    # 3) Top Ag-C layer (z in [H_vgcf + 0.05, H_vgcf + 0.05 + H_agc_loose]):
    # Target Ag-C solid volume at final H_agc with 38% porosity (binder=none -> CB + Ag occupying CB+Ag solid fraction)
    V_agc_target_box = Lx * Ly * H_agc
    V_agc_solid_target = (1.0 - 0.38) * (fv_cb + fv_ag) * V_agc_target_box
    V_cb_target = V_agc_solid_target * (fv_cb / (fv_cb + fv_ag))
    V_ag_target = V_agc_solid_target * (fv_ag / (fv_cb + fv_ag))

    r_cb = 0.5 * d_cb_agg
    r_ag = 0.5 * d_ag
    n_cb = int(round(V_cb_target / ((4.0 / 3.0) * math.pi * r_cb**3)))
    n_ag = int(round(V_ag_target / ((4.0 / 3.0) * math.pi * r_ag**3)))

    # Place CB agglomerates then Ag spheres in loose pre-compaction height (2.6 * H_agc) for 100% placement
    H_agc_loose = 2.6 * H_agc
    z_agc_lo = H_vgcf + 0.04
    z_agc_hi = z_agc_lo + H_agc_loose

    cell_size = d_cb_agg * 1.1
    nx_c = max(1, int(Lx / cell_size))
    ny_c = max(1, int(Ly / cell_size))
    grid: dict[tuple[int, int, int], list[tuple[float, float, float, float]]] = {}

    def can_place(x: float, y: float, z: float, rad: float) -> bool:
        ix = int(x / cell_size) % nx_c
        iy = int(y / cell_size) % ny_c
        iz = int((z - z_agc_lo) / cell_size)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    bucket = grid.get(((ix + dx) % nx_c, (iy + dy) % ny_c, iz + dz))
                    if not bucket:
                        continue
                    for ox, oy, oz, orad in bucket:
                        ddx = x - ox
                        if ddx > 0.5 * Lx: ddx -= Lx
                        elif ddx < -0.5 * Lx: ddx += Lx
                        ddy = y - oy
                        if ddy > 0.5 * Ly: ddy -= Ly
                        elif ddy < -0.5 * Ly: ddy += Ly
                        ddz = z - oz
                        rsum = rad + orad
                        if ddx * ddx + ddy * ddy + ddz * ddz < rsum * rsum:
                            return False
        return True

    def register(x: float, y: float, z: float, rad: float) -> None:
        ix = int(x / cell_size) % nx_c
        iy = int(y / cell_size) % ny_c
        iz = int((z - z_agc_lo) / cell_size)
        grid.setdefault((ix, iy, iz), []).append((x, y, z, rad))

    placed_cb = 0
    for _ in range(n_cb):
        for _att in range(400):
            x = rng.uniform(0.0, Lx)
            y = rng.uniform(0.0, Ly)
            z = rng.uniform(z_agc_lo + r_cb, z_agc_hi - r_cb)
            if can_place(x, y, z, r_cb):
                register(x, y, z, r_cb)
                atoms.append((len(atoms) + 1, 2, x, y, z, d_cb_agg, rho_cb, 0))
                placed_cb += 1
                break

    placed_ag = 0
    for _ in range(n_ag):
        for _att in range(400):
            x = rng.uniform(0.0, Lx)
            y = rng.uniform(0.0, Ly)
            z = rng.uniform(z_agc_lo + r_ag, z_agc_hi - r_ag)
            if can_place(x, y, z, r_ag):
                register(x, y, z, r_ag)
                atoms.append((len(atoms) + 1, 3, x, y, z, d_ag, rho_ag, 0))
                placed_ag += 1
                break

    # Compute exact Rayleigh dt in `units micro` (us)
    # R_min = 0.03 um (Ag, rho = 10.49 pg/um3) vs CB (0.07 um, rho = 1.58 pg/um3)
    # E_cb = 5 GPa = 5e6 kPa, E_ag = 20 GPa = 20e6 kPa, E_cnf = 20 GPa (transverse)
    def dt_rayleigh_us(R_um: float, E_gpa: float, nu: float, rho_gcm3: float) -> float:
        E_kpa = E_gpa * 1e6
        G = E_kpa / (2.0 * (1.0 + nu))
        return math.pi * R_um * math.sqrt(rho_gcm3 / G) / (0.1631 * nu + 0.8766)

    dt_r_ag = dt_rayleigh_us(r_ag, 20.0, 0.37, rho_ag)
    dt_r_cb = dt_rayleigh_us(r_cb, 5.0, 0.30, rho_cb)
    dt_r_cnf = dt_rayleigh_us(r_cnf, 20.0, 0.30, rho_cnf)
    dt_r_min = min(dt_r_ag, dt_r_cb, dt_r_cnf)
    dt_run = 0.1 * dt_r_min

    # Mass check
    m_cb = placed_cb * (4.0 / 3.0) * math.pi * r_cb**3 * rho_cb
    m_ag = placed_ag * (4.0 / 3.0) * math.pi * r_ag**3 * rho_ag

    return {
        "box_um": {"Lx": Lx, "Ly": Ly, "H_vgcf": H_vgcf, "H_agc_target": H_agc, "H_agc_loose": H_agc_loose, "z_hi": z_agc_hi + 0.5},
        "solid_vol_frac_check": {
            "AgC_CB_vol_pct": round(100 * fv_cb, 2),
            "AgC_Ag_vol_pct": round(100 * fv_ag, 2),
            "AgC_PVDF_vol_pct": round(100 * fv_pvdf, 2),
            "VGCF_CNF_vol_pct": round(100 * fv_cnf, 2),
            "VGCF_SBR_vol_pct": round(100 * fv_sbr, 2),
        },
        "counts": {
            "n_cnf_fibers": len(fiber_centers),
            "n_cnf_beads": n_cnf_beads,
            "n_cnf_bonds": len(bonds),
            "n_cb_agg_target": n_cb,
            "n_cb_agg_placed": placed_cb,
            "n_ag_target": n_ag,
            "n_ag_placed": placed_ag,
            "total_atoms": len(atoms),
        },
        "achieved_ratios": {
            "Ag_to_CB_mass_ratio": round(m_ag / m_cb, 4) if m_cb else 0.0,
            "target_Ag_to_CB_mass_ratio": round(23.0 / 69.0, 4),
            "VGCF_CNF_solid_vol_frac": round(V_cnf_actual / V_vgcf_box, 4),
            "VGCF_CNF_target_vol_frac": round((1.0 - 0.70) * fv_cnf, 4),
            "AgC_at_target_H_solid_vol_frac_no_pvdf": round((placed_cb * (4/3)*math.pi*r_cb**3 + placed_ag * (4/3)*math.pi*r_ag**3) / V_agc_target_box, 4),
            "AgC_target_solid_vol_frac_no_pvdf": round((1.0 - 0.38) * (fv_cb + fv_ag), 4),
        },
        "rayleigh_dt_us": {
            "Ag_20GPa": dt_r_ag,
            "CB_5GPa": dt_r_cb,
            "CNF_20GPa": dt_r_cnf,
            "min_rayleigh_us": dt_r_min,
            "run_dt_us_0p1": dt_run,
        },
        "atoms": atoms,
        "bonds": bonds,
    }


def write_lammps_data(bed: dict, data_path: Path) -> None:
    b = bed["box_um"]
    atoms = bed["atoms"]
    bonds = bed["bonds"]
    lines = [
        "Stage 0 Ag-C / VGCF interface-band dry-run data (units micro, atom_style bpm/sphere)",
        "",
        f"{len(atoms)} atoms",
        f"{len(bonds)} bonds",
        "3 atom types",
        "1 bond types",
        "",
        f"0.0 {b['Lx']:.8f} xlo xhi",
        f"0.0 {b['Ly']:.8f} ylo yhi",
        f"-0.2 {b['z_hi']:.8f} zlo zhi",
        "",
        "Atoms # bpm/sphere",
        "",
    ]
    # atom_style bpm/sphere data format: atom-ID molecule-ID atom-type diameter density x y z
    for aid, atype, x, y, z, diam, rho, mol in atoms:
        lines.append(f"{aid} {mol} {atype} {diam:.8f} {rho:.6f} {x:.8f} {y:.8f} {z:.8f}")
    lines += ["", "Bonds", ""]
    for bi, (bt, a1, a2) in enumerate(bonds, 1):
        lines.append(f"{bi} {bt} {a1} {a2}")
    lines.append("")
    data_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lmp", required=True)
    ap.add_argument("--np", type=int, default=4)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    bed = build_stage0_bed()
    dt = bed["rayleigh_dt_us"]["run_dt_us_0p1"]
    with tempfile.TemporaryDirectory(prefix="stage0_dryrun_") as td:
        tdir = Path(td)
        write_lammps_data(bed, tdir / "bed.data")
        # 1,000-step dry-run timing check (units micro, granular jkr + bpm/rotational CNF chains, NO peel!)
        # W_CC = 0.332 J/m2 -> gamma = 166 pg/us2; W_AgC = 0.493 J/m2 -> gamma = 246.5 pg/us2
        deck = f"""units micro
dimension 3
boundary p p f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff 0.40
special_bonds lj/coul 1.0 1.0 1.0

read_data bed.data extra/bond/per/atom 4 extra/special/per/atom 10
set group all quat 1 0 0 0

pair_style granular
# Type 1=CNF (20 GPa), 2=CB_agg (5 GPa), 3=Ag (20 GPa); gamma = W/2 in micro units (1 J/m2 = 1e3)
pair_coeff 1 1 jkr 2.0e7 1.0e3 0.30 166.0 tangential mindlin NULL 1.0 0.3 damping viscoelastic
pair_coeff 2 2 jkr 5.0e6 1.0e3 0.30 166.0 tangential mindlin NULL 1.0 0.3 damping viscoelastic
pair_coeff 3 3 jkr 2.0e7 1.0e3 0.37 166.0 tangential mindlin NULL 1.0 0.3 damping viscoelastic
pair_coeff 1 2 jkr 7.28e6 1.0e3 0.30 166.0 tangential mindlin NULL 1.0 0.3 damping viscoelastic
pair_coeff 1 3 jkr 2.05e7 1.0e3 0.335 246.5 tangential mindlin NULL 1.0 0.3 damping viscoelastic
pair_coeff 2 3 jkr 7.36e6 1.0e3 0.335 246.5 tangential mindlin NULL 1.0 0.3 damping viscoelastic

bond_style bpm/rotational overlay/pair yes smooth no break no
bond_coeff 1 1.0e7 5.0e6 1.0e5 1.0e5 0 0 0 0 1.0e2 5.0e1 1.0 1.0

neighbor 0.15 bin
neigh_modify delay 0 every 1 check yes

fix wbot all wall/gran granular hertz/material 1.0e8 0.0 0.3 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane 0.0 NULL
fix int all nve/bpm/sphere

timestep {dt:.8e}
thermo 500
run 1000
"""
        (tdir / "in.dryrun").write_text(deck, encoding="utf-8")
        t0 = time.perf_counter()
        cmd = ["mpirun", "-np", str(args.np), args.lmp, "-log", "none", "-in", "in.dryrun"] if args.np > 1 else [args.lmp, "-log", "none", "-in", "in.dryrun"]
        proc = subprocess.run(cmd, cwd=td, capture_output=True, text=True)
        wall = time.perf_counter() - t0
        if proc.returncode != 0:
            raise RuntimeError(f"Dry-run failed (rc={proc.returncode}):\n{proc.stdout}\n{proc.stderr}")

    steps_per_s = 1000.0 / wall
    out = {k: v for k, v in bed.items() if k not in ("atoms", "bonds")}
    out["dryrun_timing"] = {
        "mpi_ranks": args.np,
        "steps": 1000,
        "wall_s": round(wall, 4),
        "steps_per_s": round(steps_per_s, 1),
        "est_wall_s_per_100k_steps": round(100000.0 / steps_per_s, 1),
        "est_wall_min_for_7runs_200k_each": round(7 * 200000.0 / steps_per_s / 60.0, 2),
        "peel_results_count": 0,
    }
    Path(args.out_json).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
