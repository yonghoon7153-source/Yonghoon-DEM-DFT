#!/usr/bin/env python3
"""
Stage 1 — Ag-C (top) <-> VGCF/CNF (bottom) interface-band normal peel DEM pilot
(7 peel runs + 1 independent Kang 2026 Fig. S12 VGCF 5 MPa compression check).

Matches locked preregistration:
  docs/reviews/dft_carbon_peel_stage1_20261130/stage1_preregistration.md
and Letter 3 v2 / Step C design memo:
  docs/reviews/dft_carbon_peel_design_memo_20261130.md

Engine: upstream LAMMPS `pair_style granular` (`jkr`, gamma = W/2) +
        `bond_style bpm/rotational overlay/pair yes` in `units micro` (um, pg, us).
Mandatory labels:
  - binder = none ("결합제 없음")
  - LAMMPS jkr force-controlled pull-off cutoff (F_pull 1.000x, fixed-grips JKR work 0.6931x)
  - W_CC = 0.332 J/m2 = ideal graphite basal-plane 2-body DFT fixed input (CNF edge plane outside W)
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import json
import math
import os
import random
import shutil
import statistics
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any


# Exact JKR contact radius a(delta) matching LAMMPS `GranSubModNormalJKR::calculate_contact_radius`
# (`src/GRANULAR/gran_sub_mod_normal.cpp:395-419`).
PI27SQ = 27.0 * math.pi * math.pi
THREEROOT3 = 3.0 * math.sqrt(3.0)
SIXROOT6 = 6.0 * math.sqrt(6.0)
INVROOT6 = 1.0 / math.sqrt(6.0)


def jkr_contact_radius_lammps(Reff: float, Emix: float, gamma: float, dR: float) -> float:
    """Exact LAMMPS JKR contact radius a(dR) in units micro (um), where dR = delta * Reff (um^2), valid for delta >= -delta_pulloff."""
    R2 = Reff * Reff
    dR2 = dR * dR
    t0 = gamma * gamma * R2 * R2 * Emix
    t1 = PI27SQ * t0
    t2 = 8.0 * dR * dR2 * Emix * Emix * Emix
    t3 = 4.0 * dR2 * Emix
    sqrt1 = max(0.0, t0 * (t1 + 2.0 * t2))
    arg_cbrt = t1 + t2 + THREEROOT3 * math.pi * math.sqrt(sqrt1)
    t4 = math.copysign(abs(arg_cbrt) ** (1.0 / 3.0), arg_cbrt)
    if abs(t4) < 1e-30:
        return 0.0
    t5 = t3 / t4 + t4 / Emix
    sqrt2 = max(0.0, 2.0 * dR + t5)
    t6 = math.sqrt(sqrt2)
    if t6 < 1e-30:
        return 0.0
    sqrt3 = max(0.0, 4.0 * dR - t5 + SIXROOT6 * gamma * math.pi * R2 / (Emix * t6))
    return INVROOT6 * (t6 + math.sqrt(sqrt3))


# Preregistered pair parameters in `units micro` (um, pg, us; 1 GPa = 1e6 kPa; 1 J/m2 = 1e3 pg/us2)
# Types: 1 = CNF (d=0.25, E=20 GPa, nu=0.30), 2 = CB_agg (d=0.14, E=5 GPa, nu=0.30), 3 = Ag (d=0.06, E=20 GPa, nu=0.37)
RADII_BY_TYPE = {1: 0.125, 2: 0.070, 3: 0.030}
RHO_BY_TYPE = {1: 1.60, 2: 1.58, 3: 10.49}

# Pair table: (t1, t2) -> (E_in_kPa, eta_n0, nu_ij, gamma_micro, Emix_kPa)
def _build_pair_table() -> dict[tuple[int, int], tuple[float, float, float, float, float]]:
    E_mat = {1: 20.0e6, 2: 5.0e6, 3: 20.0e6}
    nu_mat = {1: 0.30, 2: 0.30, 3: 0.37}
    eta_pair = {
        (1, 1): 1.8e5,
        (2, 2): 2.0e5,
        (3, 3): 5.0e5,
        (1, 2): 2.0e5,
        (1, 3): 3.0e5,
        (2, 3): 3.0e5,
    }
    W_pair = {
        (1, 1): 0.332,
        (2, 2): 0.332,
        (3, 3): 0.332,  # conservative C-C lower bound for rare intralayer Ag-Ag (0 interlayer contacts)
        (1, 2): 0.332,
        (1, 3): 0.493,
        (2, 3): 0.493,
    }
    tbl: dict[tuple[int, int], tuple[float, float, float, float, float]] = {}
    for (i, j), W in W_pair.items():
        Estar = 1.0 / ((1.0 - nu_mat[i] ** 2) / E_mat[i] + (1.0 - nu_mat[j] ** 2) / E_mat[j])
        nu_ij = 0.5 * (nu_mat[i] + nu_mat[j])
        E_in = 2.0 * (1.0 - nu_ij * nu_ij) * Estar
        gamma = 0.5 * W * 1e3  # J/m2 -> micro pg/us2
        tbl[(i, j)] = (E_in, eta_pair[(i, j)], nu_ij, gamma, Estar)
    return tbl


PAIR_TABLE = _build_pair_table()


def build_stage1_bed(
    seed: int = 101,
    include_agc: bool = True,
    Lx: float = 2.0,
    Ly: float = 2.0,
    H_vgcf_ref: float = 1.50,
    H_agc_target: float = 1.20,
) -> dict[str, Any]:
    """Build preregistered Stage 1 Ag-C / VGCF interface-band bed (exact Kang 2026 ratios)."""
    rng = random.Random(seed)
    d_cnf, d_cb, d_ag = 0.25, 0.14, 0.06
    r_cnf, r_cb, r_ag = 0.5 * d_cnf, 0.5 * d_cb, 0.5 * d_ag
    rho_cnf, rho_cb, rho_ag = RHO_BY_TYPE[1], RHO_BY_TYPE[2], RHO_BY_TYPE[3]
    rho_pvdf, rho_sbr = 1.79, 0.94

    # Exact mass -> solid volume fractions (Kang 2026 Table S2, S4)
    v_cb_w, v_ag_w, v_pvdf_w = 69.0 / rho_cb, 23.0 / rho_ag, 8.0 / rho_pvdf
    v_agc_tot = v_cb_w + v_ag_w + v_pvdf_w
    fv_cb, fv_ag, fv_pvdf = v_cb_w / v_agc_tot, v_ag_w / v_agc_tot, v_pvdf_w / v_agc_tot

    v_cnf_w, v_sbr_w = 66.7 / rho_cnf, 33.3 / rho_sbr
    v_vgcf_tot = v_cnf_w + v_sbr_w
    fv_cnf, fv_sbr = v_cnf_w / v_vgcf_tot, v_sbr_w / v_vgcf_tot

    # Bottom VGCF/CNF: 6 touching alternating crossing layers (x/y/x/y/x/y), counts (3,2,2,3,2,3) = 15 periodic fibers
    # Exact H_vgcf = 6 * 0.25 = 1.500 um, CNF solid vol frac = 0.1636 vs Kang 2026 target 0.1622 (+0.9%), ZERO air gap!
    n_beads_per_fiber = 8
    spacing = Lx / n_beads_per_fiber  # 0.25 um
    atoms: list[tuple[int, int, float, float, float, float, float, int]] = []
    bonds: list[tuple[int, int, int]] = []
    bot_grip_ids: list[int] = []
    mol = 0
    layer_counts = (3, 2, 2, 3, 2, 3)
    z_layer_step = 0.2495  # slight 0.5 nm initial touch across crossing layers for immediate JKR load path
    z_cnf_max_init = 0.0
    layer_fibers: list[list[list[tuple[int, float, float, float]]]] = []

    for layer_idx, n_fib_layer in enumerate(layer_counts):
        orient_x = (layer_idx % 2 == 0)
        L_perp = Ly if orient_x else Lx
        t_positions: list[float] = []
        for _f in range(n_fib_layer):
            for _att in range(1000):
                cand = rng.uniform(0.0, L_perp)
                ok = True
                for tp in t_positions:
                    dt_p = abs(cand - tp)
                    dt_p = min(dt_p, L_perp - dt_p)
                    if dt_p < 0.34:
                        ok = False
                        break
                if ok:
                    t_positions.append(cand)
                    break
        t_positions.sort()
        fibs_this_layer: list[list[tuple[int, float, float, float]]] = []
        for t_f in t_positions:
            mol += 1
            z_f = 0.125 + layer_idx * z_layer_step
            z_cnf_max_init = max(z_cnf_max_init, z_f + r_cnf)
            phase = rng.uniform(0.0, spacing)
            first_id = len(atoms) + 1
            f_beads: list[tuple[int, float, float, float]] = []
            for k in range(n_beads_per_fiber):
                pos_along = (phase + k * spacing) % Lx
                x = pos_along if orient_x else t_f
                y = t_f if orient_x else pos_along
                aid = len(atoms) + 1
                atoms.append((aid, 1, x, y, z_f, d_cnf, rho_cnf, mol))
                f_beads.append((aid, x, y, z_f))
                if layer_idx == 0:
                    bot_grip_ids.append(aid)
            for k in range(n_beads_per_fiber):
                a1 = first_id + k
                a2 = first_id + ((k + 1) % n_beads_per_fiber)
                bonds.append((1, a1, a2))
            fibs_this_layer.append(f_beads)
        layer_fibers.append(fibs_this_layer)

    # Stage 1b: add elastic cross-links (bond_type 2) at nearest bead pairs of crossing CNF fibers
    # between adjacent VGCF layers so the porous CNF mat acts as a coherent deformable VGCF host
    # while Ag-C <-> VGCF interface and Ag-C bulk remain 100% binder=none pure DFT W_ad JKR.
    n_cross_bonds = 0
    for l_idx in range(len(layer_fibers) - 1):
        for fib_a in layer_fibers[l_idx]:
            for fib_b in layer_fibers[l_idx + 1]:
                best_d2 = 1e9
                best_pair = None
                for id_a, xa, ya, za in fib_a:
                    for id_b, xb, yb, zb in fib_b:
                        ddx = xa - xb
                        if ddx > 0.5 * Lx:
                            ddx -= Lx
                        elif ddx < -0.5 * Lx:
                            ddx += Lx
                        ddy = ya - yb
                        if ddy > 0.5 * Ly:
                            ddy -= Ly
                        elif ddy < -0.5 * Ly:
                            ddy += Ly
                        ddz = za - zb
                        d2 = ddx * ddx + ddy * ddy + ddz * ddz
                        if d2 < best_d2:
                            best_d2 = d2
                            best_pair = (id_a, id_b)
                if best_pair is not None:
                    bonds.append((2, best_pair[0], best_pair[1]))
                    n_cross_bonds += 1

    n_cnf_beads = len(atoms)
    V_cnf_actual = n_cnf_beads * (4.0 / 3.0) * math.pi * (r_cnf**3)

    placed_cb = 0
    placed_ag = 0
    z_agc_lo = z_cnf_max_init + 0.035
    H_agc_loose = 3.00
    z_agc_hi = z_agc_lo + H_agc_loose

    if include_agc:
        V_agc_box = Lx * Ly * H_agc_target
        V_agc_solid = (1.0 - 0.38) * (fv_cb + fv_ag) * V_agc_box
        V_cb_target = V_agc_solid * (fv_cb / (fv_cb + fv_ag))
        V_ag_target = V_agc_solid * (fv_ag / (fv_cb + fv_ag))
        n_cb = int(round(V_cb_target / ((4.0 / 3.0) * math.pi * r_cb**3)))
        n_ag = int(round(V_ag_target / ((4.0 / 3.0) * math.pi * r_ag**3)))

        cell_size = d_cb * 1.1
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
                        b = grid.get(((ix + dx) % nx_c, (iy + dy) % ny_c, iz + dz))
                        if not b:
                            continue
                        for ox, oy, oz, orad in b:
                            ddx = x - ox
                            if ddx > 0.5 * Lx:
                                ddx -= Lx
                            elif ddx < -0.5 * Lx:
                                ddx += Lx
                            ddy = y - oy
                            if ddy > 0.5 * Ly:
                                ddy -= Ly
                            elif ddy < -0.5 * Ly:
                                ddy += Ly
                            ddz = z - oz
                            rsum = rad + orad + 1e-4
                            if ddx * ddx + ddy * ddy + ddz * ddz < rsum * rsum:
                                return False
            return True

        def register(x: float, y: float, z: float, rad: float) -> None:
            ix = int(x / cell_size) % nx_c
            iy = int(y / cell_size) % ny_c
            iz = int((z - z_agc_lo) / cell_size)
            grid.setdefault((ix, iy, iz), []).append((x, y, z, rad))

        for _ in range(n_cb):
            for _att in range(2500):
                x = rng.uniform(0.0, Lx)
                y = rng.uniform(0.0, Ly)
                z = rng.uniform(z_agc_lo + r_cb, z_agc_hi - r_cb)
                if can_place(x, y, z, r_cb):
                    register(x, y, z, r_cb)
                    atoms.append((len(atoms) + 1, 2, x, y, z, d_cb, rho_cb, 0))
                    placed_cb += 1
                    break

        for _ in range(n_ag):
            for _att in range(2500):
                x = rng.uniform(0.0, Lx)
                y = rng.uniform(0.0, Ly)
                z = rng.uniform(z_agc_lo + r_ag, z_agc_hi - r_ag)
                if can_place(x, y, z, r_ag):
                    register(x, y, z, r_ag)
                    atoms.append((len(atoms) + 1, 3, x, y, z, d_ag, rho_ag, 0))
                    placed_ag += 1
                    break
        assert placed_cb == n_cb and placed_ag == n_ag, f"Placement shortfall: CB {placed_cb}/{n_cb}, Ag {placed_ag}/{n_ag}"

    z_top_start = (z_agc_hi + 0.05) if include_agc else (z_cnf_max_init + 0.05)
    z_box_hi = z_top_start + 1.20
    return {
        "Lx": Lx,
        "Ly": Ly,
        "A_app_um2": Lx * Ly,
        "z_cnf_max_init": z_cnf_max_init,
        "z_top_start": z_top_start,
        "z_box_hi": z_box_hi,
        "n_cnf": n_cnf_beads,
        "n_cb": placed_cb,
        "n_ag": placed_ag,
        "n_total": len(atoms),
        "n_bonds": len(bonds),
        "bot_grip_ids": bot_grip_ids,
        "V_cnf_um3": V_cnf_actual,
        "V_agc_solid_um3": placed_cb * (4.0 / 3.0) * math.pi * r_cb**3 + placed_ag * (4.0 / 3.0) * math.pi * r_ag**3,
        "atoms": atoms,
        "bonds": bonds,
    }


def write_lammps_data(bed: dict[str, Any], path: Path) -> None:
    lines = [
        "Stage 1 Ag-C / VGCF interface-band data (units micro, atom_style bpm/sphere)",
        "",
        f"{bed['n_total']} atoms",
        f"{bed['n_bonds']} bonds",
        "3 atom types",
        "2 bond types",
        "",
        f"0.0 {bed['Lx']:.8f} xlo xhi",
        f"0.0 {bed['Ly']:.8f} ylo yhi",
        f"-0.25 {bed['z_box_hi']:.8f} zlo zhi",
        "",
        "Atoms # bpm/sphere",
        "",
    ]
    for aid, atype, x, y, z, diam, rho, mol in bed["atoms"]:
        lines.append(f"{aid} {mol} {atype} {diam:.8f} {rho:.6f} {x:.8f} {y:.8f} {z:.8f}")
    lines += ["", "Bonds", ""]
    for bi, (bt, a1, a2) in enumerate(bed["bonds"], 1):
        lines.append(f"{bi} {bt} {a1} {a2}")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def pair_coeff_block() -> str:
    lines = ["pair_style granular"]
    for (i, j), (E_in, eta, nu, gamma, _) in sorted(PAIR_TABLE.items()):
        lines.append(
            f"pair_coeff {i} {j} jkr {E_in:.6e} {eta:.6e} {nu:.4f} {gamma:.4f} "
            f"tangential mindlin NULL 1.0 0.30 damping viscoelastic"
        )
    lines += [
        "bond_style bpm/rotational overlay/pair yes smooth no break no",
        "bond_coeff 1 1.9635e7 7.5519e6 5.8999e4 7.6699e4 0 0 0 0 180.0 110.0 0.80 0.90",
        "bond_coeff 2 2.0000e6 1.0000e6 5.0000e3 5.0000e3 0 0 0 0 60.0 40.0 0.20 0.25",
    ]
    return "\n".join(lines)


def run_vgcf_5mpa_check(lmp_bin: str, seed: int = 101) -> dict[str, Any]:
    """Independent Kang 2026 Fig. S12 (5 MPa VGCF compression) check — NO fitting."""
    bed = build_stage1_bed(seed=seed, include_agc=False)
    dt = 5.0e-6
    A_app = bed["A_app_um2"]
    with tempfile.TemporaryDirectory(prefix="s1_vgcf5_") as td:
        tdir = Path(td)
        write_lammps_data(bed, tdir / "bed.data")
        deck = f"""units micro
dimension 3
boundary p p f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff 0.55
special_bonds lj/coul 1.0 1.0 1.0

read_data bed.data extra/bond/per/atom 8 extra/special/per/atom 16
set group all quat 1 0 0 0

{pair_coeff_block()}

neighbor 0.15 bin
neigh_modify delay 0 every 1 check yes

variable z_base equal {bed['z_top_start']:.8f}
variable s0 equal 0
variable v_p equal 0.0
variable ztop equal "v_z_base + v_v_p * (step - v_s0) * dt"

fix wbot all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane 0.0 NULL contacts
fix wtop all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane NULL v_ztop contacts
fix fdrag all viscous 0.25
fix int all nve/bpm/sphere

compute ftop all reduce sum f_wtop[4]
compute fbot all reduce sum f_wbot[4]
variable Ptop equal "-c_ftop / ({A_app:.4f} * 1000.0)"
variable Pbot equal "c_fbot / ({A_app:.4f} * 1000.0)"
variable ke_all equal ke

timestep {dt:.8e}
thermo 5000
thermo_style custom step v_ztop v_Ptop v_Pbot ke

# Phase A: gentle seat to 0.05 MPa (record H0)
variable P_tgt equal 0.05
variable i loop 200
label seat_loop
  run 500 pre yes post no
  variable zcur equal $(v_ztop)
  variable pcur equal $(v_Ptop)
  variable scur equal $(step)
  if "${{pcur}} < 0.002" then &
    "variable vp_new equal -0.40" &
  else &
    "variable vp_new equal 0.08*(v_pcur-v_P_tgt)/0.05"
  if "${{vp_new}} > 0.15" then "variable vp_new equal 0.15"
  if "${{vp_new}} < -0.40" then "variable vp_new equal -0.40"
  variable z_base equal ${{zcur}}
  variable s0 equal ${{scur}}
  variable v_p equal ${{vp_new}}
next i
jump SELF seat_loop

variable H0 equal $(v_ztop)
variable Ptop_seat equal $(v_Ptop)
variable Pbot_seat equal $(v_Pbot)
print "VGCF_SEAT H0=${{H0}} Ptop=${{Ptop_seat}} Pbot=${{Pbot_seat}}"

# Phase B: smooth compression to 5.0 MPa using normalized relative-error servo
variable i delete
variable i loop 600
label comp_loop
  variable frac equal "v_i / 150.0"
  if "${{frac}} > 1.0" then "variable frac equal 1.0"
  variable P_tgt equal "0.05 + 4.95 * v_frac"
  run 500 pre yes post no
  variable zcur equal $(v_ztop)
  variable pcur equal $(v_Ptop)
  variable scur equal $(step)
  variable rel_err equal "(v_pcur - v_P_tgt) / v_P_tgt"
  variable vp_new equal "0.35 * v_rel_err"
  if "${{vp_new}} > 0.30" then "variable vp_new equal 0.30"
  if "${{vp_new}} < -0.60" then "variable vp_new equal -0.60"
  variable z_base equal ${{zcur}}
  variable s0 equal ${{scur}}
  variable v_p equal ${{vp_new}}
next i
jump SELF comp_loop

# Hold with zero background drag at fixed ztop for pure physical equilibrium check
variable z_hold equal $(v_ztop)
variable z_base equal ${{z_hold}}
variable s0 equal $(step)
variable v_p equal 0.0
unfix fdrag
run 20000

variable H5 equal $(v_ztop)
variable Ptop5 equal $(v_Ptop)
variable Pbot5 equal $(v_Pbot)
variable ke5 equal $(ke)
print "VGCF_5MPA H5=${{H5}} Ptop5=${{Ptop5}} Pbot5=${{Pbot5}} KE5=${{ke5}}"
"""
        (tdir / "in.vgcf5").write_text(deck, encoding="utf-8")
        t0 = time.perf_counter()
        proc = subprocess.run([lmp_bin, "-log", "none", "-in", "in.vgcf5"], cwd=td, capture_output=True, text=True)
        wall = time.perf_counter() - t0
        if proc.returncode != 0:
            raise RuntimeError(f"VGCF 5MPa check failed:\n{proc.stdout[-2000:]}\n{proc.stderr[-1000:]}")
        parsed: dict[str, float] = {}
        for ln in proc.stdout.splitlines():
            if ln.startswith("VGCF_SEAT ") or ln.startswith("VGCF_5MPA "):
                for tok in ln.split()[1:]:
                    k, v = tok.split("=")
                    parsed[k] = float(v)
        H0 = parsed["H0"]
        H5 = parsed["H5"]
        P_avg = 0.5 * (parsed["Ptop5"] + parsed["Pbot5"])
        strain_pct = 100.0 * (H0 - H5) / H0
        E_sec_MPa = P_avg / ((H0 - H5) / H0) if H0 > H5 else float("inf")
        return {
            "case_id": "S1_vgcf_5MPa_check",
            "seed": seed,
            "binder": "none",
            "lateral_bc": "periodic_confined_xy",
            "H0_um": round(H0, 6),
            "H_5MPa_um": round(H5, 6),
            "P_top_MPa": round(parsed["Ptop5"], 4),
            "P_bot_MPa": round(parsed["Pbot5"], 4),
            "P_avg_MPa": round(P_avg, 4),
            "strain_pct": round(strain_pct, 3),
            "secant_modulus_MPa": round(E_sec_MPa, 2),
            "ref_figS12_strain_pct": 5.58,
            "ref_figS12_secant_MPa": 90.0,
            "strain_ratio_to_figS12": round(strain_pct / 5.58, 3),
            "secant_ratio_to_figS12": round(E_sec_MPa / 90.0, 3),
            "wall_s": round(wall, 2),
            "note": "Uncalibrated independent check (binder=none: 45.9 vol% SBR omitted; lateral confinement periodic xy; Kang 2026 Fig. S12 lateral confinement unverified).",
        }


def parse_pairs_dump(path: Path, A_app_um2: float) -> dict[int, dict[str, Any]]:
    """Parse LAMMPS local pairs.dump -> per-timestep interlayer/intralayer counts, real JKR area, overlaps."""
    snapshots: dict[int, dict[str, Any]] = {}
    lines = path.read_text(encoding="utf-8").splitlines()
    idx = 0
    n_lines = len(lines)
    while idx < n_lines:
        if lines[idx].strip() == "ITEM: TIMESTEP":
            step = int(lines[idx + 1].strip())
            idx += 2
            while idx < n_lines and lines[idx].strip() != "ITEM: NUMBER OF ENTRIES":
                idx += 1
            n_entries = int(lines[idx + 1].strip())
            idx += 2
            while idx < n_lines and not lines[idx].startswith("ITEM: ENTRIES"):
                idx += 1
            idx += 1
            n_inter = 0
            n_intra_cnf = 0
            n_intra_agc = 0
            n_inter_cb = 0
            n_inter_ag = 0
            area_inter = 0.0
            overlaps_inter: list[float] = []
            inter_atoms_cnf: set[int] = set()
            inter_atoms_agc: set[int] = set()
            for _ in range(n_entries):
                parts = lines[idx].split()
                idx += 1
                if len(parts) < 7:
                    continue
                force = float(parts[6])
                if abs(force) <= 1e-12:
                    continue  # non-touching neighbor pair
                a1, a2 = int(parts[1]), int(parts[2])
                t1, t2 = int(parts[3]), int(parts[4])
                dist = float(parts[5])
                if t1 > t2:
                    t1, t2 = t2, t1
                    a1, a2 = a2, a1
                r1, r2 = RADII_BY_TYPE[t1], RADII_BY_TYPE[t2]
                delta = (r1 + r2) - dist
                if t1 == 1 and t2 in (2, 3):
                    n_inter += 1
                    if t2 == 2:
                        n_inter_cb += 1
                    else:
                        n_inter_ag += 1
                    Reff = (r1 * r2) / (r1 + r2)
                    _, _, _, gamma, Emix = PAIR_TABLE[(t1, t2)]
                    a_c = jkr_contact_radius_lammps(Reff, Emix, gamma, delta * Reff)
                    area_inter += math.pi * a_c * a_c
                    overlaps_inter.append(delta * 1000.0)  # nm
                    inter_atoms_cnf.add(a1)
                    inter_atoms_agc.add(a2)
                elif t1 == 1 and t2 == 1:
                    n_intra_cnf += 1
                else:
                    n_intra_agc += 1
            snapshots[step] = {
                "n_inter": n_inter,
                "n_inter_cb": n_inter_cb,
                "n_inter_ag": n_inter_ag,
                "n_intra": n_intra_cnf + n_intra_agc,
                "n_intra_cnf": n_intra_cnf,
                "n_intra_agc": n_intra_agc,
                "area_ratio_inter": area_inter / A_app_um2,
                "mean_overlap_nm": (sum(overlaps_inter) / len(overlaps_inter)) if overlaps_inter else 0.0,
                "max_overlap_nm": max(overlaps_inter) if overlaps_inter else 0.0,
                "n_inter_cnf_atoms": len(inter_atoms_cnf),
                "n_inter_agc_atoms": len(inter_atoms_agc),
            }
        else:
            idx += 1
    return snapshots


def parse_last_and_first_atoms(path: Path) -> tuple[dict[int, tuple[int, float]], dict[int, tuple[int, float]]]:
    """Read first and last snapshots of atoms_key.dump -> {atom_id: (type, z)}."""
    frames: list[dict[int, tuple[int, float]]] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    idx = 0
    n_lines = len(lines)
    while idx < n_lines:
        if lines[idx].strip() == "ITEM: TIMESTEP":
            idx += 2
            while idx < n_lines and lines[idx].strip() != "ITEM: NUMBER OF ATOMS":
                idx += 1
            n_at = int(lines[idx + 1].strip())
            idx += 2
            while idx < n_lines and not lines[idx].startswith("ITEM: ATOMS"):
                idx += 1
            idx += 1
            d: dict[int, tuple[int, float]] = {}
            for _ in range(n_at):
                p = lines[idx].split()
                idx += 1
                d[int(p[0])] = (int(p[1]), float(p[4]))
            frames.append(d)
        else:
            idx += 1
    return frames[0], frames[-1]


def run_peel_case(spec: dict[str, Any], lmp_bin: str, out_dir: Path) -> dict[str, Any]:
    """Execute one full Stage 1 Mode-B peel case (Compaction -> [Mold 20 MPa] -> 0 MPa eq -> Pull)."""
    case_id = spec["case_id"]
    branch = spec["pressure_branch"]  # "pouch" or "mold"
    P_form = float(spec["P_form_MPa"])
    P_oper = float(spec["P_oper_MPa"])
    seed = int(spec["seed"])
    v_pull = float(spec["velocity_mps"])  # m/s == um/us!

    bed = build_stage1_bed(seed=seed, include_agc=True)
    dt = 5.0e-6  # us (5 ps)
    A_app = bed["A_app_um2"]
    bot_ids_str = " ".join(str(i) for i in bed["bot_grip_ids"])

    # Build compaction servo commands depending on Pouch (1 MPa) vs Mold (150 -> 20 MPa).
    # Self-terminating dual-wall (Ptop & Pbot) servo: closes loose Ag-C gap until Pbot > 0,
    # then smoothly ramps & holds until BOTH Ptop and Pbot match target pressure within +/-5%.
    if branch == "pouch":
        compaction_lmp = f"""
# Phase 0a (Pouch): close loose Ag-C gap rapidly until force transmits to bottom substrate (Pbot >= 0.20 MPa)
variable i loop 420
label p0a_loop
  run 500 pre yes post no
  variable zcur equal $(v_ztop)
  variable pbcur equal $(v_Pbot)
  variable ptcur equal $(v_Ptop)
  variable scur equal $(step)
  variable vp_new equal -4.00
  if "${{ptcur}} > 2.5" then "variable vp_new equal -1.00"
  if "${{pbcur}} >= 0.25" then "variable vp_new equal 0.0"
  variable z_base equal ${{zcur}}
  variable s0 equal ${{scur}}
  variable v_p equal ${{vp_new}}
  if "${{pbcur}} >= 0.25" then "jump SELF p0a_done"
next i
jump SELF p0a_loop
label p0a_done

# Phase 0b (Pouch): normalized servo hold at 1.0 MPa until BOTH Ptop & Pbot converge
variable P_tgt equal {P_form:.4f}
variable ok_streak equal 0
variable i delete
variable i loop 600
label p0b_loop
  run 500 pre yes post no
  variable zcur equal $(v_ztop)
  variable ptcur equal $(v_Ptop)
  variable pbcur equal $(v_Pbot)
  variable scur equal $(step)
  variable pavg equal "0.5 * (v_ptcur + v_pbcur)"
  variable vp_new equal "0.80 * (v_pavg - v_P_tgt) / v_P_tgt"
  if "${{vp_new}} > 0.50" then "variable vp_new equal 0.50"
  if "${{vp_new}} < -1.20" then "variable vp_new equal -1.20"
  variable z_base equal ${{zcur}}
  variable s0 equal ${{scur}}
  variable v_p equal ${{vp_new}}
  variable err_t equal "abs(v_ptcur - v_P_tgt) / v_P_tgt"
  variable err_b equal "abs(v_pbcur - v_P_tgt) / v_P_tgt"
  variable ok_next equal "v_ok_streak + 1"
  variable ok_val equal $(v_ok_next)
  if "${{err_t}} < 0.06 && ${{err_b}} < 0.06" then &
    "variable ok_streak equal ${{ok_val}}" &
  else &
    "variable ok_streak equal 0"
  if "${{ok_streak}} >= 25" then "jump SELF p0b_done"
next i
jump SELF p0b_loop
label p0b_done
variable Ptop_form equal $(v_Ptop)
variable Pbot_form equal $(v_Pbot)
variable z_form equal $(v_ztop)
print "STATE_FORM Ptop=${{Ptop_form}} Pbot=${{Pbot_form}} ztop=${{z_form}}"
variable Ptop_oper equal ${{Ptop_form}}
variable Pbot_oper equal ${{Pbot_form}}
variable z_oper equal ${{z_form}}
print "STATE_OPER Ptop=${{Ptop_oper}} Pbot=${{Pbot_oper}} ztop=${{z_oper}}"
"""
    else:
        compaction_lmp = f"""
# Phase 0a (Mold): close loose Ag-C gap rapidly until force transmits to bottom substrate (Pbot >= 0.50 MPa)
variable i loop 420
label p0a_loop
  run 500 pre yes post no
  variable zcur equal $(v_ztop)
  variable pbcur equal $(v_Pbot)
  variable ptcur equal $(v_Ptop)
  variable scur equal $(step)
  variable vp_new equal -4.00
  if "${{ptcur}} > 5.0" then "variable vp_new equal -1.80"
  if "${{pbcur}} >= 0.50" then "variable vp_new equal 0.0"
  variable z_base equal ${{zcur}}
  variable s0 equal ${{scur}}
  variable v_p equal ${{vp_new}}
  if "${{pbcur}} >= 0.50" then "jump SELF p0a_done"
next i
jump SELF p0a_loop
label p0a_done

# Phase 0b (Mold): smooth lamination ramp 1 MPa -> 150 MPa & hold until BOTH Ptop & Pbot converge
variable ok_streak equal 0
variable i delete
variable i loop 900
label p0b_loop
  variable frac equal "v_i / 140.0"
  if "${{frac}} > 1.0" then "variable frac equal 1.0"
  variable P_tgt equal "1.0 + ({P_form:.4f} - 1.0) * v_frac"
  run 500 pre yes post no
  variable zcur equal $(v_ztop)
  variable ptcur equal $(v_Ptop)
  variable pbcur equal $(v_Pbot)
  variable scur equal $(step)
  variable pavg equal "0.5 * (v_ptcur + v_pbcur)"
  variable vp_new equal "2.50 * (v_pavg - v_P_tgt) / v_P_tgt"
  if "${{vp_new}} > 0.80" then "variable vp_new equal 0.80"
  if "${{vp_new}} < -2.50" then "variable vp_new equal -2.50"
  variable z_base equal ${{zcur}}
  variable s0 equal ${{scur}}
  variable v_p equal ${{vp_new}}
  variable err_t equal "abs(v_ptcur - {P_form:.4f}) / {P_form:.4f}"
  variable err_b equal "abs(v_pbcur - {P_form:.4f}) / {P_form:.4f}"
  variable ok_next equal "v_ok_streak + 1"
  variable ok_val equal $(v_ok_next)
  if "${{frac}} >= 1.0 && ${{err_t}} < 0.05 && ${{err_b}} < 0.05" then &
    "variable ok_streak equal ${{ok_val}}" &
  else &
    "variable ok_streak equal 0"
  if "${{ok_streak}} >= 25" then "jump SELF p0b_done"
next i
jump SELF p0b_loop
label p0b_done
variable Ptop_form equal $(v_Ptop)
variable Pbot_form equal $(v_Pbot)
variable z_form equal $(v_ztop)
print "STATE_FORM Ptop=${{Ptop_form}} Pbot=${{Pbot_form}} ztop=${{z_form}}"

# Phase 1 (Mold): smooth unload 150 MPa -> 20 MPa operating pressure & hold until BOTH Ptop & Pbot converge
variable ok_streak equal 0
variable i delete
variable i loop 420
label p1_loop
  variable frac equal "v_i / 60.0"
  if "${{frac}} > 1.0" then "variable frac equal 1.0"
  variable P_tgt equal "{P_form:.4f} - ({P_form:.4f} - {P_oper:.4f}) * v_frac"
  run 500 pre yes post no
  variable zcur equal $(v_ztop)
  variable ptcur equal $(v_Ptop)
  variable pbcur equal $(v_Pbot)
  variable scur equal $(step)
  variable pavg equal "0.5 * (v_ptcur + v_pbcur)"
  variable vp_new equal "0.90 * (v_pavg - v_P_tgt) / v_P_tgt"
  if "${{vp_new}} > 1.00" then "variable vp_new equal 1.00"
  if "${{vp_new}} < -0.80" then "variable vp_new equal -0.80"
  variable z_base equal ${{zcur}}
  variable s0 equal ${{scur}}
  variable v_p equal ${{vp_new}}
  variable err_t equal "abs(v_ptcur - {P_oper:.4f}) / {P_oper:.4f}"
  variable err_b equal "abs(v_pbcur - {P_oper:.4f}) / {P_oper:.4f}"
  variable ok_next equal "v_ok_streak + 1"
  variable ok_val equal $(v_ok_next)
  if "${{frac}} >= 1.0 && ${{err_t}} < 0.05 && ${{err_b}} < 0.05" then &
    "variable ok_streak equal ${{ok_val}}" &
  else &
    "variable ok_streak equal 0"
  if "${{ok_streak}} >= 25" then "jump SELF p1_done"
next i
jump SELF p1_loop
label p1_done
variable Ptop_oper equal $(v_Ptop)
variable Pbot_oper equal $(v_Pbot)
variable z_oper equal $(v_ztop)
print "STATE_OPER Ptop=${{Ptop_oper}} Pbot=${{Pbot_oper}} ztop=${{z_oper}}"
"""

    # Pull chunking: chunks of 20,000 steps (10 nm at v=0.10, 5 nm at v=0.05) up to 0.50 um grip displacement
    n_chunk_steps = 20000
    disp_per_chunk = v_pull * n_chunk_steps * dt
    max_chunks = int(math.ceil(0.50 / disp_per_chunk))
    dump_every = 2000 if v_pull >= 0.08 else 4000  # ~1 nm grip displacement per pair dump!
    trace_every = 200 if v_pull >= 0.08 else 400   # ~0.1 nm grip displacement per scalar sample!

    with tempfile.TemporaryDirectory(prefix=f"s1_{case_id}_") as td:
        tdir = Path(td)
        write_lammps_data(bed, tdir / "bed.data")
        deck = f"""units micro
dimension 3
boundary p p f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff 0.55
special_bonds lj/coul 1.0 1.0 1.0

read_data bed.data extra/bond/per/atom 8 extra/special/per/atom 16
set group all quat 1 0 0 0

group cnf_grp type 1
group agc_grp type 2 3
group bot_grip id {bot_ids_str}

{pair_coeff_block()}

neighbor 0.15 bin
neigh_modify delay 0 every 1 check yes

variable z_base equal {bed['z_top_start']:.8f}
variable s0 equal 0
variable v_p equal 0.0
variable ztop equal "v_z_base + v_v_p * (step - v_s0) * dt"

fix wbot all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane 0.0 NULL contacts
fix wtop all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane NULL v_ztop contacts
fix fdrag all viscous 0.12
fix int all nve/bpm/sphere

compute ftop all reduce sum f_wtop[4]
compute fbot all reduce sum f_wbot[4]
variable Ptop equal "-c_ftop / ({A_app:.4f} * 1000.0)"
variable Pbot equal "c_fbot / ({A_app:.4f} * 1000.0)"

timestep {dt:.8e}
thermo 20000
thermo_style custom step v_ztop v_Ptop v_Pbot ke

{compaction_lmp}

# Phase 2 (Mode B): smooth unload to 0 MPa & pure-contact free equilibrium
variable z_base equal $(v_ztop)
variable s0 equal $(step)
variable v_p equal 0.40
variable i delete
variable i loop 300
label u_loop
  run 500 pre yes post no
  variable zcur equal $(v_ztop)
  variable pcur equal $(v_Ptop)
  variable scur equal $(step)
  variable z_base equal ${{zcur}}
  variable s0 equal ${{scur}}
  variable v_p equal 0.40
  if "${{pcur}} <= 1.0e-5" then "jump SELF u_done"
next i
jump SELF u_loop
label u_done

# Retract wall well clear of bed and remove top wall (switch thermo_style BEFORE uncompute!)
variable z_base equal $(v_ztop)
variable s0 equal $(step)
variable v_p equal 1.00
run 2000
thermo_style custom step v_Pbot ke
variable Ptop delete
unfix wtop
uncompute ftop

# Settle rebound gently with background drag, then ZERO background drag for pure physical equil
run 30000
unfix fdrag
run 35000

# Measure equilibrated geometry & dynamically assign top_grip / top_band / bot_band
compute zmax_agc agc_grp reduce max z
compute zmin_agc agc_grp reduce min z
compute zmax_cnf cnf_grp reduce max z
run 0

variable z_agc_top_eq equal $(c_zmax_agc)
variable z_agc_min_eq equal $(c_zmin_agc)
variable z_cnf_top_eq equal $(c_zmax_cnf)
variable z_grip_cut equal "v_z_agc_top_eq - 0.25"
variable z_int_eq equal "v_z_cnf_top_eq - 0.10"
variable z_tb_lo equal "v_z_int_eq - 0.30"
variable z_tb_hi equal "v_z_int_eq + 0.45"
variable z_bb_lo equal "v_z_int_eq - 0.55"
variable z_bb_hi equal "v_z_int_eq + 0.35"

region r_top_grip block INF INF INF INF ${{z_grip_cut}} INF
group tmp_tg region r_top_grip
group top_grip intersect tmp_tg agc_grp

region r_top_band block INF INF INF INF ${{z_tb_lo}} ${{z_tb_hi}}
group tmp_tb region r_top_band
group tmp_tb2 intersect tmp_tb agc_grp
group top_band subtract tmp_tb2 top_grip

region r_bot_band block INF INF INF INF ${{z_bb_lo}} ${{z_bb_hi}}
group tmp_bb region r_bot_band
group tmp_bb2 intersect tmp_bb cnf_grp
group bot_band subtract tmp_bb2 bot_grip

group grips union top_grip bot_grip
group free_grp subtract all grips

variable n_tg equal count(top_grip)
variable n_bg equal count(bot_grip)
variable n_tb equal count(top_band)
variable n_bb equal count(bot_band)
variable ke_eq equal $(ke)
variable pbot_eq equal $(v_Pbot)
print "STATE_ZERO z_agc_top=${{z_agc_top_eq}} z_agc_min=${{z_agc_min_eq}} z_cnf_top=${{z_cnf_top_eq}} z_int=${{z_int_eq}} n_tg=${{n_tg}} n_bg=${{n_bg}} n_tb=${{n_tb}} n_bb=${{n_bb}} ke=${{ke_eq}} Pbot=${{pbot_eq}}"

# Phase 3: Displacement-controlled normal pull (+v_pull on top_grip, bot_grip fixed, ZERO artificial drag)
thermo_style custom step ke
variable Pbot delete
unfix int
unfix wbot
uncompute fbot
# Safety floor slightly below bot_grip so bot_grip never touches wall -> pure internal F_bot reaction
fix wfloor all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane -0.05 NULL

reset_timestep 0
velocity bot_grip set 0.0 0.0 0.0
velocity top_grip set 0.0 0.0 {v_pull:.8f}

fix int_free free_grp nve/bpm/sphere
fix f_bot bot_grip move linear 0.0 0.0 0.0
fix f_top top_grip move linear 0.0 0.0 {v_pull:.8f}

compute fz_top top_grip reduce sum fz
compute fz_bot bot_grip reduce sum fz
compute z_tb top_band reduce ave z
compute z_bb bot_band reduce ave z
compute z_tg top_grip reduce ave z

run 0
variable z_tb0 equal $(c_z_tb)
variable z_bb0 equal $(c_z_bb)
variable z_tg0 equal $(c_z_tg)
variable disp_band equal "(c_z_tb - c_z_bb) - (v_z_tb0 - v_z_bb0)"
variable disp_grip equal "c_z_tg - v_z_tg0"
variable F_top equal "-c_fz_top"
variable F_bot equal "c_fz_bot"
variable t_us equal "step * dt"

fix ftrace all print {trace_every} "$(step) ${{t_us}} ${{disp_band}} ${{disp_grip}} ${{F_top}} ${{F_bot}} $(ke)" file pull_trace.txt screen no title "step time_us disp_band_um disp_grip_um F_top_nN F_bot_nN ke"

compute ploc all property/local patom1 patom2 ptype1 ptype2
compute pdat all pair/local dist force
dump dpair all local {dump_every} pairs.dump index c_ploc[1] c_ploc[2] c_ploc[3] c_ploc[4] c_pdat[1] c_pdat[2]
dump datom all custom {n_chunk_steps} atoms_key.dump id type x y z

variable zero_streak equal 0
variable c loop {max_chunks}
label pull_loop
  run {n_chunk_steps}
  variable dg_now equal $(v_disp_grip)
  variable ft_now equal $(v_F_top)
  variable abs_ft equal "abs(v_ft_now)"
  variable zs_next equal "v_zero_streak + 1"
  variable zs_val equal $(v_zs_next)
  if "${{dg_now}} >= 0.14 && ${{abs_ft}} < 15.0" then &
    "variable zero_streak equal ${{zs_val}}" &
  else &
    "variable zero_streak equal 0"
  if "${{zero_streak}} >= 2" then "jump SELF pull_done"
next c
jump SELF pull_loop
label pull_done
print "PULL_DONE final_step=$(step) final_disp_grip=$(v_disp_grip) final_disp_band=$(v_disp_band) final_F_top=$(v_F_top)"
"""
        (tdir / "in.stage1").write_text(deck, encoding="utf-8")
        t0 = time.perf_counter()
        proc = subprocess.run([lmp_bin, "-log", "none", "-in", "in.stage1"], cwd=td, capture_output=True, text=True)
        wall = time.perf_counter() - t0
        if proc.returncode != 0:
            raise RuntimeError(f"Stage 1 case {case_id} failed (rc={proc.returncode}):\n{proc.stdout[-2500:]}\n{proc.stderr[-1000:]}")

        # Parse state markers from stdout
        states: dict[str, dict[str, float]] = {}
        for ln in proc.stdout.splitlines():
            for tag in ("STATE_FORM", "STATE_OPER", "STATE_ZERO", "PULL_DONE"):
                if ln.startswith(tag + " "):
                    d: dict[str, float] = {}
                    for tok in ln.split()[1:]:
                        if "=" in tok:
                            k, v = tok.split("=", 1)
                            d[k] = float(v)
                    states[tag] = d

        # Parse high-frequency pull trace
        trace: list[dict[str, float]] = []
        for ln in (tdir / "pull_trace.txt").read_text(encoding="utf-8").splitlines()[1:]:
            p = ln.split()
            if len(p) >= 7:
                trace.append({
                    "step": int(float(p[0])),
                    "time_us": float(p[1]),
                    "disp_band_um": float(p[2]),
                    "disp_grip_um": float(p[3]),
                    "F_top_nN": float(p[4]),
                    "F_bot_nN": float(p[5]),
                    "ke": float(p[6]),
                })

        # Parse pairs.dump snapshots
        pair_snaps = parse_pairs_dump(tdir / "pairs.dump", A_app)
        snap_steps = sorted(pair_snaps.keys())
        start_snap = pair_snaps[snap_steps[0]]

        # Parse first & last atom frames for break_location classification
        atoms_start, atoms_end = parse_last_and_first_atoms(tdir / "atoms_key.dump")
        final_disp_grip = trace[-1]["disp_grip_um"]
        # Fraction of Ag-C atoms that moved >= 50% of top_grip displacement vs stayed with bottom CNF
        agc_moved_up = 0
        agc_stayed_bot = 0
        cnf_moved_up = 0
        cnf_stayed_bot = 0
        for aid, (atype, z0) in atoms_start.items():
            dz = atoms_end[aid][1] - z0
            moved = dz > 0.5 * max(final_disp_grip, 0.05)
            if atype in (2, 3):
                if moved:
                    agc_moved_up += 1
                else:
                    agc_stayed_bot += 1
            else:
                if moved:
                    cnf_moved_up += 1
                else:
                    cnf_stayed_bot += 1
        frac_agc_up = agc_moved_up / max(1, agc_moved_up + agc_stayed_bot)
        frac_cnf_down = cnf_stayed_bot / max(1, cnf_moved_up + cnf_stayed_bot)
        end_snap = pair_snaps[snap_steps[-1]]
        inter_lost_frac = (start_snap["n_inter"] - end_snap["n_inter"]) / max(1, start_snap["n_inter"])
        if frac_agc_up >= 0.80 and frac_cnf_down >= 0.80 and inter_lost_frac >= 0.80:
            break_loc = "interlayer"
        elif frac_agc_up < 0.80 and frac_cnf_down >= 0.80:
            if inter_lost_frac >= 0.50:
                break_loc = "mixed_interlayer_AgC"
            else:
                break_loc = "intralayer_AgC"
        elif frac_cnf_down < 0.80 and frac_agc_up >= 0.80:
            break_loc = "mixed_interlayer_VGCF" if inter_lost_frac >= 0.50 else "intralayer_VGCF"
        else:
            break_loc = "mixed"

        # Write full curve CSV (`peel_curve_<case_id>.csv`) matching Letter 3 §5 columns verbatim
        # Map each trace row to nearest pair snapshot (interpolated/nearest snapshot within dump_every)
        curve_path = out_dir / f"peel_curve_{case_id}.csv"
        curve_rows = []
        s_idx = 0
        n_cnf_tot = bed["n_cnf"]
        n_agc_tot = bed["n_cb"] + bed["n_ag"]
        n_all = bed["n_total"]
        for row in trace:
            st = row["step"]
            while s_idx + 1 < len(snap_steps) and abs(snap_steps[s_idx + 1] - st) <= abs(snap_steps[s_idx] - st):
                s_idx += 1
            ps = pair_snaps[snap_steps[s_idx]]
            Fn_N = row["F_top_nN"] * 1e-9
            sigma_MPa = row["F_top_nN"] / (A_app * 1000.0)
            coord_inter = 2.0 * ps["n_inter"] / n_all
            coord_intra = 2.0 * ps["n_intra"] / n_all
            curve_rows.append({
                "step": st,
                "time_s": f"{row['time_us'] * 1e-6:.9e}",
                "disp_band_um": f"{row['disp_band_um']:.7f}",
                "disp_grip_um": f"{row['disp_grip_um']:.7f}",
                "Fn_N": f"{Fn_N:.9e}",
                "sigma_MPa": f"{sigma_MPa:.6f}",
                "n_contacts_interlayer": ps["n_inter"],
                "n_contacts_intralayer": ps["n_intra"],
                "contact_area_ratio_interlayer": f"{ps['area_ratio_inter']:.6f}",
                "coord_num_interlayer": f"{coord_inter:.6f}",
                "coord_num_intralayer": f"{coord_intra:.6f}",
            })
        with curve_path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(curve_rows[0].keys()))
            w.writeheader()
            w.writerows(curve_rows)

        # Post-processing metrics (Letter 3 §5)
        sigmas = [r["F_top_nN"] / (A_app * 1000.0) for r in trace]
        sigmas_bot = [r["F_bot_nN"] / (A_app * 1000.0) for r in trace]
        dbands = [r["disp_band_um"] for r in trace]
        dgrips = [r["disp_grip_um"] for r in trace]

        # Global peak sigma_max
        idx_max = max(range(len(sigmas)), key=lambda k: sigmas[k])
        sigma_max = sigmas[idx_max]
        delta_at_max = dbands[idx_max]
        # Action-reaction balance at peak (average over [idx_max-2, idx_max+2] to reduce 1-step jitter)
        lo_p, hi_p = max(0, idx_max - 2), min(len(sigmas), idx_max + 3)
        ft_pk = sum(sigmas[lo_p:hi_p]) / (hi_p - lo_p)
        fb_pk = sum(sigmas_bot[lo_p:hi_p]) / (hi_p - lo_p)
        ar_diff_pct = 100.0 * abs(ft_pk - fb_pk) / max(abs(ft_pk), abs(fb_pk), 1e-12)

        # sigma_first: stress at first interlayer contact loss (n_inter < start_snap["n_inter"]) before/at peak
        sigma_first = sigma_max
        n0_inter = start_snap["n_inter"]
        for st_s in snap_steps:
            if pair_snaps[st_s]["n_inter"] < n0_inter:
                # find trace point closest to st_s
                k_near = min(range(len(trace)), key=lambda k: abs(trace[k]["step"] - st_s))
                if sigmas[k_near] > 0.0:
                    sigma_first = sigmas[k_near]
                break

        # Initial stiffness K (MPa/um): OLS over linear pre-peak window [0.10*sigma_max, 0.50*sigma_max]
        fit_pts = [
            (dbands[k], sigmas[k])
            for k in range(idx_max + 1)
            if 0.10 * sigma_max <= sigmas[k] <= 0.50 * sigma_max and dbands[k] >= 0.0
        ]
        if len(fit_pts) < 3:
            fit_pts = [(dbands[k], sigmas[k]) for k in range(max(2, idx_max + 1))]
        xs = [p[0] for p in fit_pts]
        ys = [p[1] for p in fit_pts]
        xm = sum(xs) / len(xs)
        ym = sum(ys) / len(ys)
        sxx = sum((x - xm) ** 2 for x in xs)
        sxy = sum((x - xm) * (y - ym) for x, y in zip(xs, ys))
        K_MPa_per_um = (sxy / sxx) if sxx > 1e-16 else (sigma_max / max(abs(delta_at_max), 1e-6))
        K_fit_range = f"[{min(xs):.5f}, {max(xs):.5f}]"

        # G_DEM = integral_{sigma > 0, delta >= 0} sigma d(delta) (1 MPa * um == 1 J/m2!)
        G_dem = 0.0
        for k in range(1, len(trace)):
            x0, x1 = dbands[k - 1], dbands[k]
            y0, y1 = max(0.0, sigmas[k - 1]), max(0.0, sigmas[k])
            if x1 >= 0.0 and x0 >= 0.0:
                G_dem += 0.5 * (y0 + y1) * (x1 - x0)
        # Also compute G_dem_grip (integral wrt disp_grip_um) for transparent bulk-compliance comparison
        G_dem_grip = 0.0
        for k in range(1, len(trace)):
            x0, x1 = dgrips[k - 1], dgrips[k]
            y0, y1 = max(0.0, sigmas[k - 1]), max(0.0, sigmas[k])
            if x1 >= 0.0 and x0 >= 0.0:
                G_dem_grip += 0.5 * (y0 + y1) * (x1 - x0)

        # delta_full: first disp_band after peak where n_inter == 0 (or sigma < 0.01*sigma_max if intralayer break)
        delta_full = dbands[-1]
        full_found = False
        for st_s in snap_steps:
            if st_s >= trace[idx_max]["step"] and pair_snaps[st_s]["n_inter"] == 0:
                k_near = min(range(len(trace)), key=lambda k: abs(trace[k]["step"] - st_s))
                delta_full = dbands[k_near]
                full_found = True
                break
        if not full_found:
            for k in range(idx_max + 1, len(trace)):
                if sigmas[k] <= 0.01 * sigma_max:
                    delta_full = dbands[k]
                    break

        # Bilinear CZM fits (both definitions)
        delta_0 = sigma_max / K_MPa_per_um if K_MPa_per_um > 1e-12 else delta_at_max
        delta_f_energy = (2.0 * G_dem / sigma_max) if sigma_max > 1e-12 else 0.0
        G_czm_energy = 0.5 * sigma_max * delta_f_energy
        G_czm_full = 0.5 * sigma_max * delta_full

        st_z = states.get("STATE_ZERO", {})
        st_f = states.get("STATE_FORM", {})
        st_o = states.get("STATE_OPER", {})
        # Total mass (pg) -> exact v_rms (m/s) at 0 MPa equilibrium & ratio to v_pull
        M_tot_pg = (
            bed["V_cnf_um3"] * RHO_BY_TYPE[1]
            + bed["n_cb"] * (4.0 / 3.0) * math.pi * (RADII_BY_TYPE[2] ** 3) * RHO_BY_TYPE[2]
            + bed["n_ag"] * (4.0 / 3.0) * math.pi * (RADII_BY_TYPE[3] ** 3) * RHO_BY_TYPE[3]
        )
        ke_eq = st_z.get("ke", 0.0)
        v_rms_eq = math.sqrt(max(0.0, 2.0 * ke_eq / max(M_tot_pg, 1e-12)))
        # Approximate total adhesive contact energy scale (fJ): n_contacts_all * W_CC * pi * (0.02 um)^2 * 1e3
        pe_scale_fJ = max((start_snap["n_inter"] + start_snap["n_intra"]) * 0.332 * math.pi * (0.015**2) * 1e3, 1e-12)
        ke_pe_eq = ke_eq / pe_scale_fJ
        H_tot_eq = st_z.get("z_agc_top", 0.0)
        H_vgcf_eq = st_z.get("z_cnf_top", 0.0)
        H_agc_eq = max(0.0, H_tot_eq - H_vgcf_eq)
        phi_agc_eq = 1.0 - bed["V_agc_solid_um3"] / max(A_app * H_agc_eq, 1e-9)

        P_form_ach = round(0.5 * (st_f.get("Ptop", 0.0) + st_f.get("Pbot", 0.0)), 3)
        P_oper_ach = round(0.5 * (st_o.get("Ptop", 0.0) + st_o.get("Pbot", 0.0)), 3)
        if abs(P_form_ach - P_form) / max(P_form, 1e-6) > 0.15:
            raise RuntimeError(f"{case_id}: P_form target {P_form} MPa NOT achieved (got {P_form_ach} MPa; top={st_f.get('Ptop')}, bot={st_f.get('Pbot')})")
        if abs(P_oper_ach - P_oper) / max(P_oper, 1e-6) > 0.15:
            raise RuntimeError(f"{case_id}: P_oper target {P_oper} MPa NOT achieved (got {P_oper_ach} MPa; top={st_o.get('Ptop')}, bot={st_o.get('Pbot')})")

        return {
            "case_id": case_id,
            "seed": seed,
            "branch_id": "A_LAMMPS_JKR",
            "engine": "LAMMPS_granular_jkr_bpm_micro",
            "pressure_branch": branch,
            "P_form_MPa": P_form,
            "P_oper_MPa": P_oper,
            "P_form_achieved_MPa": P_form_ach,
            "P_oper_achieved_MPa": P_oper_ach,
            "mode": "B",
            "binder": "none",
            "W_scenario": "DFT_CC_0p332_AgC_0p493",
            "W_CC_Jm2": 0.332,
            "W_AgC_Jm2": 0.493,
            "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
            "E_CB_GPa": 5.0,
            "E_CNF_GPa": 20.0,
            "velocity_mps": v_pull,
            "sigma_first_MPa": round(sigma_first, 5),
            "sigma_max_MPa": round(sigma_max, 5),
            "delta_at_max_um": round(delta_at_max, 6),
            "delta_full_um": round(delta_full, 6),
            "K_MPa_per_um": round(K_MPa_per_um, 3),
            "K_fit_range_um": K_fit_range,
            "G_dem_J_m2": round(G_dem, 6),
            "G_dem_grip_J_m2": round(G_dem_grip, 6),
            "G_dem_over_W": round(G_dem / 0.332, 5),
            "delta_0_um": round(delta_0, 6),
            "delta_f_energy_um": round(delta_f_energy, 6),
            "G_czm_energy_J_m2": round(G_czm_energy, 6),
            "delta_f_full_um": round(delta_full, 6),
            "G_czm_full_J_m2": round(G_czm_full, 6),
            "G_czm_full_over_G_dem": round(G_czm_full / max(G_dem, 1e-12), 4),
            "break_location": break_loc,
            "frac_agc_moved_up": round(frac_agc_up, 4),
            "frac_cnf_stayed_bot": round(frac_cnf_down, 4),
            "n_contacts_interlayer_start": start_snap["n_inter"],
            "n_contacts_interlayer_cb_start": start_snap["n_inter_cb"],
            "n_contacts_interlayer_ag_start": start_snap["n_inter_ag"],
            "n_contacts_interlayer_end": end_snap["n_inter"],
            "contact_area_ratio_start": round(start_snap["area_ratio_inter"], 6),
            "residual_overlap_at_zero_nm": round(start_snap["mean_overlap_nm"], 4),
            "residual_overlap_max_at_zero_nm": round(start_snap["max_overlap_nm"], 4),
            "action_reaction_diff_peak_pct": round(ar_diff_pct, 3),
            "ke_over_pe_at_zero": float(f"{ke_pe_eq:.3e}"),
            "v_rms_eq_mps": float(f"{v_rms_eq:.3e}"),
            "v_rms_over_vpull": float(f"{v_rms_eq / v_pull:.3e}"),
            "H_tot_eq_um": round(H_tot_eq, 4),
            "H_vgcf_eq_um": round(H_vgcf_eq, 4),
            "H_agc_eq_um": round(H_agc_eq, 4),
            "phi_agc_no_pvdf_eq": round(phi_agc_eq, 4),
            "n_top_grip": int(st_z.get("n_tg", 0)),
            "n_top_band": int(st_z.get("n_tb", 0)),
            "n_bot_band": int(st_z.get("n_bb", 0)),
            "wall_s": round(wall, 2),
        }


LIMITS_NOTE = (
    "계면·Ag-C 결합제 없음 (binder=none: VGCF SBR 45.9 vol% · Ag-C PVDF 8.9 vol% 미포함, 강도·인성 증감 방향 단정 금지; "
    "단 VGCF 내부 CNF-CNF 교차점 28개에만 탄성 골격 결합을 두어 계면 박리 거동을 계측함); "
    "실제 입자 1:1 (축척 없음, Ag-C 450/500 MPa 사전 압착은 목표 기공률 직접 배치 처리); "
    "E_CB=5 GPa · E_CNF_perp=20 GPa · E_Ag=20 GPa · mu=0.30 가정 [미확인]; "
    "CNF 2D 교차 주기 사슬 · W_CC=0.332 J/m2 흑연 기저면 한정 (cup-stacked CNF 가장자리 면 · 비정질 CB · 산소기는 W 밖); "
    "LAMMPS jkr 힘 제어 이탈점 절단 (F_pull 1.000x · 고정변위 JKR 일 대비 0.6931x)"
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lmp", default=os.environ.get("LAMMPS_BIN", "lmp_serial"))
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--only-vgcf5", action="store_true")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1) Independent Fig. S12 VGCF 5 MPa check
    vgcf5 = run_vgcf_5mpa_check(args.lmp, seed=101)
    (out_dir / "stage1_vgcf_5mpa_check.json").write_text(json.dumps(vgcf5, indent=2) + "\n", encoding="utf-8")
    print("[VGCF 5 MPa CHECK]", json.dumps(vgcf5))
    if args.only_vgcf5:
        return

    # 2) Preregistered 7 Stage 1 peel runs
    specs = [
        {"case_id": "S1_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "seed": 101, "velocity_mps": 0.10},
        {"case_id": "S1_pouch1_B_s202", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "seed": 202, "velocity_mps": 0.10},
        {"case_id": "S1_pouch1_B_s303", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "seed": 303, "velocity_mps": 0.10},
        {"case_id": "S1_mold20_B_s101", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "seed": 101, "velocity_mps": 0.10},
        {"case_id": "S1_mold20_B_s202", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "seed": 202, "velocity_mps": 0.10},
        {"case_id": "S1_mold20_B_s303", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "seed": 303, "velocity_mps": 0.10},
        {"case_id": "S1_pouch1_B_s101_vhalf", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "seed": 101, "velocity_mps": 0.05},
    ]

    t_all = time.perf_counter()
    results_by_id: dict[str, dict[str, Any]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        fut_map = {ex.submit(run_peel_case, sp, args.lmp, out_dir): sp["case_id"] for sp in specs}
        for fut in concurrent.futures.as_completed(fut_map):
            cid = fut_map[fut]
            res = fut.result()
            results_by_id[cid] = res
            print(
                f"[DONE] {cid}: Pform={res['P_form_achieved_MPa']:.2f}, Poper={res['P_oper_achieved_MPa']:.2f} MPa | "
                f"sigma_max={res['sigma_max_MPa']:.4f} MPa, G_dem={res['G_dem_J_m2']:.5f} J/m2, "
                f"n_inter0={res['n_contacts_interlayer_start']}, break={res['break_location']}, wall={res['wall_s']}s",
                flush=True,
            )

    ordered = [results_by_id[sp["case_id"]] for sp in specs]
    # Compute v vs v/2 relative difference on S1_pouch1_B_s101
    s_v1 = results_by_id["S1_pouch1_B_s101"]["sigma_max_MPa"]
    s_vh = results_by_id["S1_pouch1_B_s101_vhalf"]["sigma_max_MPa"]
    g_v1 = results_by_id["S1_pouch1_B_s101"]["G_dem_J_m2"]
    g_vh = results_by_id["S1_pouch1_B_s101_vhalf"]["G_dem_J_m2"]
    vel_half_sigma_diff_pct = round(100.0 * abs(s_v1 - s_vh) / max(s_vh, 1e-12), 3)
    vel_half_G_diff_pct = round(100.0 * abs(g_v1 - g_vh) / max(g_vh, 1e-12), 3)

    # Write Letter 3 §5 `peel_summary.csv` (2 rows per run: energy_matched & full_detach)
    summary_cols = [
        "case_id", "seed", "branch_id", "engine", "pressure_branch", "P_form_MPa", "P_oper_MPa",
        "mode", "binder", "W_scenario", "W_CC_Jm2", "W_AgC_Jm2", "W_label", "E_CB_GPa", "E_CNF_GPa",
        "velocity_mps", "sigma_first_MPa", "sigma_max_MPa", "delta_at_max_um", "delta_full_um",
        "K_MPa_per_um", "K_fit_range_um", "G_dem_J_m2", "G_dem_over_W", "delta_0_um",
        "delta_f_def", "delta_f_um", "G_czm_J_m2", "G_czm_over_G_dem", "break_location",
        "n_contacts_interlayer_start", "contact_area_ratio_start", "residual_overlap_at_zero_nm",
        "vel_half_rel_diff_pct", "limits_note",
    ]
    csv_rows = []
    for r in ordered:
        vh_val = f"{vel_half_sigma_diff_pct:.3f}" if r["case_id"] in ("S1_pouch1_B_s101", "S1_pouch1_B_s101_vhalf") else ""
        for df_def, df_um, g_czm, g_ratio in (
            ("energy_matched", r["delta_f_energy_um"], r["G_czm_energy_J_m2"], 1.0),
            ("full_detach", r["delta_f_full_um"], r["G_czm_full_J_m2"], r["G_czm_full_over_G_dem"]),
        ):
            csv_rows.append({
                "case_id": r["case_id"],
                "seed": r["seed"],
                "branch_id": r["branch_id"],
                "engine": r["engine"],
                "pressure_branch": r["pressure_branch"],
                "P_form_MPa": r["P_form_MPa"],
                "P_oper_MPa": r["P_oper_MPa"],
                "mode": r["mode"],
                "binder": r["binder"],
                "W_scenario": r["W_scenario"],
                "W_CC_Jm2": r["W_CC_Jm2"],
                "W_AgC_Jm2": r["W_AgC_Jm2"],
                "W_label": r["W_label"],
                "E_CB_GPa": r["E_CB_GPa"],
                "E_CNF_GPa": r["E_CNF_GPa"],
                "velocity_mps": r["velocity_mps"],
                "sigma_first_MPa": r["sigma_first_MPa"],
                "sigma_max_MPa": r["sigma_max_MPa"],
                "delta_at_max_um": r["delta_at_max_um"],
                "delta_full_um": r["delta_full_um"],
                "K_MPa_per_um": r["K_MPa_per_um"],
                "K_fit_range_um": r["K_fit_range_um"],
                "G_dem_J_m2": r["G_dem_J_m2"],
                "G_dem_over_W": r["G_dem_over_W"],
                "delta_0_um": r["delta_0_um"],
                "delta_f_def": df_def,
                "delta_f_um": df_um,
                "G_czm_J_m2": g_czm,
                "G_czm_over_G_dem": g_ratio,
                "break_location": r["break_location"],
                "n_contacts_interlayer_start": r["n_contacts_interlayer_start"],
                "contact_area_ratio_start": r["contact_area_ratio_start"],
                "residual_overlap_at_zero_nm": r["residual_overlap_at_zero_nm"],
                "vel_half_rel_diff_pct": vh_val,
                "limits_note": LIMITS_NOTE,
            })

    with (out_dir / "peel_summary.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=summary_cols)
        w.writeheader()
        w.writerows(csv_rows)

    # Aggregate statistics (medians & min-max ranges across n=3 seeds)
    pouch_runs = [results_by_id[f"S1_pouch1_B_s{s}"] for s in (101, 202, 303)]
    mold_runs = [results_by_id[f"S1_mold20_B_s{s}"] for s in (101, 202, 303)]

    def agg(rows: list[dict[str, Any]], key: str) -> dict[str, float]:
        vals = [float(r[key]) for r in rows]
        return {
            "median": round(statistics.median(vals), 6),
            "min": round(min(vals), 6),
            "max": round(max(vals), 6),
        }

    summary_json = {
        "total_wall_s": round(time.perf_counter() - t_all, 2),
        "vgcf_5mpa_check": vgcf5,
        "vel_half_check": {
            "sigma_max_v0p10_MPa": s_v1,
            "sigma_max_v0p05_MPa": s_vh,
            "sigma_max_rel_diff_pct": vel_half_sigma_diff_pct,
            "G_dem_v0p10_J_m2": g_v1,
            "G_dem_v0p05_J_m2": g_vh,
            "G_dem_rel_diff_pct": vel_half_G_diff_pct,
        },
        "aggregates": {
            "pouch_1MPa_B_n3": {
                k: agg(pouch_runs, k)
                for k in (
                    "sigma_first_MPa", "sigma_max_MPa", "delta_at_max_um", "delta_full_um",
                    "K_MPa_per_um", "G_dem_J_m2", "G_dem_over_W",
                    "n_contacts_interlayer_start", "contact_area_ratio_start", "residual_overlap_at_zero_nm",
                )
            },
            "mold_150_20_0_B_n3": {
                k: agg(mold_runs, k)
                for k in (
                    "sigma_first_MPa", "sigma_max_MPa", "delta_at_max_um", "delta_full_um",
                    "K_MPa_per_um", "G_dem_J_m2", "G_dem_over_W",
                    "n_contacts_interlayer_start", "contact_area_ratio_start", "residual_overlap_at_zero_nm",
                )
            },
        },
        "mold_over_pouch_median_ratios": {
            "sigma_max": round(statistics.median([r["sigma_max_MPa"] for r in mold_runs]) / max(statistics.median([r["sigma_max_MPa"] for r in pouch_runs]), 1e-12), 4),
            "G_dem": round(statistics.median([r["G_dem_J_m2"] for r in mold_runs]) / max(statistics.median([r["G_dem_J_m2"] for r in pouch_runs]), 1e-12), 4),
            "n_contacts_interlayer_start": round(statistics.median([r["n_contacts_interlayer_start"] for r in mold_runs]) / max(statistics.median([r["n_contacts_interlayer_start"] for r in pouch_runs]), 1e-12), 4),
            "contact_area_ratio_start": round(statistics.median([r["contact_area_ratio_start"] for r in mold_runs]) / max(statistics.median([r["contact_area_ratio_start"] for r in pouch_runs]), 1e-12), 4),
        },
        "runs": ordered,
    }
    (out_dir / "stage1_summary.json").write_text(json.dumps(summary_json, indent=2) + "\n", encoding="utf-8")
    print(f"[STAGE 1 COMPLETE] total_wall_s={summary_json['total_wall_s']}")


if __name__ == "__main__":
    main()
