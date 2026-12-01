#!/usr/bin/env python3
"""
Stage 3 — Multi-seed (n=3) statistical closure for `binder=bonds (1x)` & `W_CC=0.370`,
`binder=bonds` quasi-static `v/2` check, CNF diameter sensitivity (`150` & `400 nm`),
and contact friction sensitivity (`mu = 0.10` & `0.50`) — 11 runs total.

Matches locked preregistration:
  docs/reviews/dft_carbon_peel_stage3_20261201/stage3_preregistration.md
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import json
import math
import os
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carbon_peel_stage1_run as s1
import carbon_peel_stage2_run as s2


def build_stage3_bed_custom_cnf(
    seed: int = 101,
    d_cnf: float = 0.25,
    Lx: float = 2.0,
    Ly: float = 2.0,
    H_agc_target: float = 1.20,
) -> dict[str, Any]:
    """Build Stage 3 bed with configurable CNF diameter (0.15, 0.25, or 0.40 um) preserving ~0.162 CNF vol frac."""
    if abs(d_cnf - 0.25) < 1e-6:
        bed = s1.build_stage1_bed(seed=seed, include_agc=True, Lx=Lx, Ly=Ly, H_agc_target=H_agc_target)
        bed["d_cnf"] = 0.25
        bed["cnf_bond_params"] = (1.9635e7, 7.5519e6, 5.8999e4, 7.6699e4, 180.0, 110.0, 0.80, 0.90)
        return bed

    rng = random.Random(seed)
    r_cnf, d_cb, d_ag = 0.5 * d_cnf, 0.14, 0.06
    r_cb, r_ag = 0.5 * d_cb, 0.5 * d_ag
    rho_cnf, rho_cb, rho_ag = 1.60, 1.58, 10.49
    rho_pvdf = 1.79
    v_cb_w, v_ag_w, v_pvdf_w = 69.0 / rho_cb, 23.0 / rho_ag, 8.0 / rho_pvdf
    v_agc_tot = v_cb_w + v_ag_w + v_pvdf_w
    fv_cb, fv_ag = v_cb_w / v_agc_tot, v_ag_w / v_agc_tot

    if abs(d_cnf - 0.15) < 1e-6:
        layer_counts = (5, 4, 4, 4, 4, 4, 4, 4, 4, 5)  # 10 layers, 42 fibers, H=1.50 um, phi_cnf=0.1608
        n_beads_per_fiber = 13
        min_clear = 0.21
    elif abs(d_cnf - 0.40) < 1e-6:
        layer_counts = (2, 1, 1, 2)  # 4 layers, 6 fibers, H=1.60 um, phi_cnf=0.1571
        n_beads_per_fiber = 5
        min_clear = 0.55
    else:
        raise ValueError(f"Unsupported d_cnf={d_cnf}")

    spacing = Lx / n_beads_per_fiber
    z_layer_step = d_cnf - 0.0005
    atoms: list[tuple[int, int, float, float, float, float, float, int]] = []
    bonds: list[tuple[int, int, int]] = []
    bot_grip_ids: list[int] = []
    layer_fibers: list[list[list[tuple[int, float, float, float]]]] = []
    mol = 0
    z_cnf_max_init = 0.0

    for layer_idx, n_fib_layer in enumerate(layer_counts):
        orient_x = (layer_idx % 2 == 0)
        L_perp = Ly if orient_x else Lx
        t_positions: list[float] = []
        for _f in range(n_fib_layer):
            for _att in range(2000):
                cand = rng.uniform(0.0, L_perp)
                if all(min(abs(cand - tp), L_perp - abs(cand - tp)) >= min_clear for tp in t_positions):
                    t_positions.append(cand)
                    break
        assert len(t_positions) == n_fib_layer, f"Could not place {n_fib_layer} CNF fibers for d={d_cnf}"
        t_positions.sort()
        fibs_this: list[list[tuple[int, float, float, float]]] = []
        for t_f in t_positions:
            mol += 1
            z_f = r_cnf + layer_idx * z_layer_step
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
                bonds.append((1, first_id + k, first_id + ((k + 1) % n_beads_per_fiber)))
            fibs_this.append(f_beads)
        layer_fibers.append(fibs_this)

    # Cross-link adjacent touching CNF crossing layers (bond_type 2)
    for l_idx in range(len(layer_fibers) - 1):
        for fib_a in layer_fibers[l_idx]:
            for fib_b in layer_fibers[l_idx + 1]:
                best_d2, best_pair = 1e9, None
                for id_a, xa, ya, za in fib_a:
                    for id_b, xb, yb, zb in fib_b:
                        ddx = xa - xb
                        if ddx > 0.5 * Lx: ddx -= Lx
                        elif ddx < -0.5 * Lx: ddx += Lx
                        ddy = ya - yb
                        if ddy > 0.5 * Ly: ddy -= Ly
                        elif ddy < -0.5 * Ly: ddy += Ly
                        ddz = za - zb
                        d2 = ddx * ddx + ddy * ddy + ddz * ddz
                        if d2 < best_d2:
                            best_d2, best_pair = d2, (id_a, id_b)
                if best_pair is not None:
                    bonds.append((2, best_pair[0], best_pair[1]))

    n_cnf_beads = len(atoms)
    V_cnf_actual = n_cnf_beads * (4.0 / 3.0) * math.pi * (r_cnf**3)

    # Top Ag-C layer (identical 1,797 CB + 1,146 Ag exact Kang 2026 ratios)
    z_agc_lo = z_cnf_max_init + 0.035
    H_agc_loose = 3.00
    z_agc_hi = z_agc_lo + H_agc_loose
    V_agc_box = Lx * Ly * H_agc_target
    V_agc_solid = (1.0 - 0.38) * (fv_cb + fv_ag) * V_agc_box
    n_cb = int(round(V_agc_solid * (fv_cb / (fv_cb + fv_ag)) / ((4.0 / 3.0) * math.pi * r_cb**3)))
    n_ag = int(round(V_agc_solid * (fv_ag / (fv_cb + fv_ag)) / ((4.0 / 3.0) * math.pi * r_ag**3)))

    cell_size = d_cb * 1.1
    nx_c, ny_c = max(1, int(Lx / cell_size)), max(1, int(Ly / cell_size))
    grid: dict[tuple[int, int, int], list[tuple[float, float, float, float]]] = {}

    def can_place(x: float, y: float, z: float, rad: float) -> bool:
        ix, iy, iz = int(x / cell_size) % nx_c, int(y / cell_size) % ny_c, int((z - z_agc_lo) / cell_size)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for ox, oy, oz, orad in grid.get(((ix + dx) % nx_c, (iy + dy) % ny_c, iz + dz), ()):
                        ddx = x - ox
                        if ddx > 0.5 * Lx: ddx -= Lx
                        elif ddx < -0.5 * Lx: ddx += Lx
                        ddy = y - oy
                        if ddy > 0.5 * Ly: ddy -= Ly
                        elif ddy < -0.5 * Ly: ddy += Ly
                        ddz = z - oz
                        rsum = rad + orad + 1e-4
                        if ddx * ddx + ddy * ddy + ddz * ddz < rsum * rsum:
                            return False
        return True

    def register(x: float, y: float, z: float, rad: float) -> None:
        grid.setdefault((int(x / cell_size) % nx_c, int(y / cell_size) % ny_c, int((z - z_agc_lo) / cell_size)), []).append((x, y, z, rad))

    placed_cb = placed_ag = 0
    for _ in range(n_cb):
        for _att in range(2500):
            x, y, z = rng.uniform(0.0, Lx), rng.uniform(0.0, Ly), rng.uniform(z_agc_lo + r_cb, z_agc_hi - r_cb)
            if can_place(x, y, z, r_cb):
                register(x, y, z, r_cb)
                atoms.append((len(atoms) + 1, 2, x, y, z, d_cb, rho_cb, 0))
                placed_cb += 1
                break
    for _ in range(n_ag):
        for _att in range(2500):
            x, y, z = rng.uniform(0.0, Lx), rng.uniform(0.0, Ly), rng.uniform(z_agc_lo + r_ag, z_agc_hi - r_ag)
            if can_place(x, y, z, r_ag):
                register(x, y, z, r_ag)
                atoms.append((len(atoms) + 1, 3, x, y, z, d_ag, rho_ag, 0))
                placed_ag += 1
                break
    assert placed_cb == n_cb and placed_ag == n_ag

    # Euler-Bernoulli CNF beam stiffness in `units micro` for E_|| = 100 GPa, nu = 0.30
    E_ax = 1.0e8
    G_ax = E_ax / 2.6
    A_c = math.pi * d_cnf**2 / 4.0
    I_c = math.pi * d_cnf**4 / 64.0
    J_c = 2.0 * I_c
    k_r = E_ax * A_c / spacing
    k_s = G_ax * A_c / spacing
    k_t = G_ax * J_c / spacing
    k_b = E_ax * I_c / spacing
    m_eff = 0.5 * (4.0 / 3.0) * math.pi * (r_cnf**3) * rho_cnf
    I_eff = 0.5 * 0.4 * (2.0 * m_eff) * (r_cnf**2)
    gn = 0.25 * 2.0 * math.sqrt(k_r * m_eff)
    gs = 0.25 * 2.0 * math.sqrt(k_s * m_eff)
    gt = 0.25 * 2.0 * math.sqrt(k_t * I_eff)
    gb = 0.25 * 2.0 * math.sqrt(k_b * I_eff)

    z_top_start = z_agc_hi + 0.05
    return {
        "Lx": Lx, "Ly": Ly, "A_app_um2": Lx * Ly,
        "d_cnf": d_cnf,
        "z_cnf_max_init": z_cnf_max_init,
        "z_top_start": z_top_start,
        "z_box_hi": z_top_start + 1.20,
        "n_cnf": n_cnf_beads, "n_cb": placed_cb, "n_ag": placed_ag,
        "n_total": len(atoms), "n_bonds": len(bonds),
        "bot_grip_ids": bot_grip_ids,
        "V_cnf_um3": V_cnf_actual,
        "V_agc_solid_um3": placed_cb * (4.0 / 3.0) * math.pi * r_cb**3 + placed_ag * (4.0 / 3.0) * math.pi * r_ag**3,
        "atoms": atoms, "bonds": bonds,
        "cnf_bond_params": (k_r, k_s, k_t, k_b, gn, gs, gt, gb),
    }


def parse_pairs_dump_with_radii(
    path: Path, A_app_um2: float, ptbl: dict, r_cnf: float
) -> dict[int, dict[str, Any]]:
    radii = {1: r_cnf, 2: 0.070, 3: 0.030}
    snapshots: dict[int, dict[str, Any]] = {}
    lines = path.read_text(encoding="utf-8").splitlines()
    idx, n_lines = 0, len(lines)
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
            n_inter = n_intra_cnf = n_intra_agc = n_inter_cb = n_inter_ag = 0
            area_inter = 0.0
            overlaps: list[float] = []
            for _ in range(n_entries):
                parts = lines[idx].split()
                idx += 1
                if len(parts) < 7 or abs(float(parts[6])) <= 1e-12:
                    continue
                t1, t2 = int(parts[3]), int(parts[4])
                dist = float(parts[5])
                if t1 > t2:
                    t1, t2 = t2, t1
                r1, r2 = radii[t1], radii[t2]
                delta = (r1 + r2) - dist
                if t1 == 1 and t2 in (2, 3):
                    n_inter += 1
                    if t2 == 2: n_inter_cb += 1
                    else: n_inter_ag += 1
                    Reff = (r1 * r2) / (r1 + r2)
                    _, _, _, gamma, Emix = ptbl[(t1, t2)]
                    a_c = s1.jkr_contact_radius_lammps(Reff, Emix, gamma, delta * Reff)
                    area_inter += math.pi * a_c * a_c
                    overlaps.append(delta * 1000.0)
                elif t1 == 1 and t2 == 1:
                    n_intra_cnf += 1
                else:
                    n_intra_agc += 1
            snapshots[step] = {
                "n_inter": n_inter, "n_inter_cb": n_inter_cb, "n_inter_ag": n_inter_ag,
                "n_intra": n_intra_cnf + n_intra_agc,
                "area_ratio_inter": area_inter / A_app_um2,
                "mean_overlap_nm": (sum(overlaps) / len(overlaps)) if overlaps else 0.0,
            }
        else:
            idx += 1
    return snapshots


def run_stage3_none_case(spec: dict[str, Any], lmp_bin: str, out_dir: Path) -> dict[str, Any]:
    """Run one Stage 3 binder=none case (W370 multi-seed, custom d_cnf, or custom mu)."""
    case_id = spec["case_id"]
    d_cnf = float(spec.get("d_cnf_um", 0.25))
    mu = float(spec.get("mu", 0.30))
    seed = int(spec["seed"])
    W_cc, W_agc = float(spec["W_CC_Jm2"]), float(spec["W_AgC_Jm2"])
    v_pull = float(spec["velocity_mps"])
    dt = 3.5e-6 if d_cnf < 0.20 else 5.0e-6

    bed = build_stage3_bed_custom_cnf(seed=seed, d_cnf=d_cnf)
    ptbl = s2.build_pair_table_custom(W_cc=W_cc, W_agc=W_agc)
    A_app = bed["A_app_um2"]
    bot_ids_str = " ".join(str(i) for i in bed["bot_grip_ids"])
    kr, ks, kt, kb, gn, gs, gt, gb = bed["cnf_bond_params"]
    comm_cut = max(0.55, d_cnf + 0.32)

    p_lines = ["pair_style granular"]
    for (i, j), (E_in, eta, nu, gamma, _) in sorted(ptbl.items()):
        p_lines.append(
            f"pair_coeff {i} {j} jkr {E_in:.6e} {eta:.6e} {nu:.4f} {gamma:.4f} "
            f"tangential mindlin NULL 1.0 {mu:.2f} damping viscoelastic"
        )
    p_lines += [
        "bond_style bpm/rotational overlay/pair yes smooth no break no",
        f"bond_coeff 1 {kr:.5e} {ks:.5e} {kt:.5e} {kb:.5e} 0 0 0 0 {gn:.4e} {gs:.4e} {gt:.4e} {gb:.4e}",
        "bond_coeff 2 2.0000e6 1.0000e6 5.0000e3 5.0000e3 0 0 0 0 60.0 40.0 0.20 0.25",
    ]
    pair_blk = "\n".join(p_lines)
    comp_blk = s2.build_compaction_lmp("pouch", 1.0, 1.0)
    n_chunk_steps = int(round(0.010 / (v_pull * dt)))  # ~10 nm per chunk
    max_chunks = 55
    dump_every = max(1000, n_chunk_steps // 10)
    trace_every = max(100, n_chunk_steps // 100)

    with tempfile.TemporaryDirectory(prefix=f"s3_{case_id}_") as td:
        tdir = Path(td)
        s1.write_lammps_data(bed, tdir / "bed.data")
        deck = f"""units micro
dimension 3
boundary p p f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff {comm_cut:.2f}
special_bonds lj/coul 1.0 1.0 1.0

read_data bed.data extra/bond/per/atom 12 extra/special/per/atom 24
set group all quat 1 0 0 0

group cnf_grp type 1
group agc_grp type 2 3
group bot_grip id {bot_ids_str}

{pair_blk}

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

{comp_blk}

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

variable z_base equal $(v_ztop)
variable s0 equal $(step)
variable v_p equal 1.00
run 2000
thermo_style custom step v_Pbot ke
variable Ptop delete
unfix wtop
uncompute ftop

run 30000
unfix fdrag
run 35000

compute zmax_agc agc_grp reduce max z
compute zmax_cnf cnf_grp reduce max z
run 0

variable z_agc_top_eq equal $(c_zmax_agc)
variable z_cnf_top_eq equal $(c_zmax_cnf)
variable z_grip_cut equal "v_z_agc_top_eq - 0.25"
variable z_int_eq equal "v_z_cnf_top_eq - 0.10"
variable z_tb_lo equal "v_z_int_eq - 0.30"
variable z_tb_hi equal "v_z_int_eq + 0.45"
variable z_bb_lo equal "v_z_int_eq - {max(0.55, 1.8 * d_cnf):.2f}"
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

variable pbot_eq equal $(v_Pbot)
print "STATE_ZERO z_agc_top=${{z_agc_top_eq}} z_cnf_top=${{z_cnf_top_eq}} Pbot=${{pbot_eq}}"

thermo_style custom step ke
variable Pbot delete
unfix int
unfix wbot
uncompute fbot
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

variable peak_seen equal 0
variable zero_streak equal 0
variable c loop {max_chunks}
label pull_loop
  run {n_chunk_steps}
  variable dg_now equal $(v_disp_grip)
  variable ft_now equal $(v_F_top)
  variable abs_ft equal "abs(v_ft_now)"
  if "${{ft_now}} > 200.0" then "variable peak_seen equal 1"
  variable zs_next equal "v_zero_streak + 1"
  variable zs_val equal $(v_zs_next)
  if "${{peak_seen}} == 1 && ${{dg_now}} >= 0.16 && ${{abs_ft}} < 15.0" then &
    "variable zero_streak equal ${{zs_val}}" &
  else &
    "variable zero_streak equal 0"
  if "${{zero_streak}} >= 2" then "jump SELF pull_done"
next c
jump SELF pull_loop
label pull_done
"""
        (tdir / "in.stage3").write_text(deck, encoding="utf-8")
        t0 = time.perf_counter()
        proc = subprocess.run([lmp_bin, "-log", "none", "-in", "in.stage3"], cwd=td, capture_output=True, text=True)
        wall = time.perf_counter() - t0
        if proc.returncode != 0:
            raise RuntimeError(f"Stage 3 {case_id} failed:\n{proc.stdout[-2500:]}\n{proc.stderr[-1000:]}")
        states: dict[str, dict[str, float]] = {}
        for ln in proc.stdout.splitlines():
            for tag in ("STATE_FORM", "STATE_OPER", "STATE_ZERO"):
                if ln.startswith(tag + " "):
                    states[tag] = {tok.split("=", 1)[0]: float(tok.split("=", 1)[1]) for tok in ln.split()[1:] if "=" in tok}
        # Temporarily patch s1.RADII_BY_TYPE[1] only via our own clean postprocess wrapper for custom d_cnf!
        if abs(d_cnf - 0.25) < 1e-6:
            res = s2.postprocess_pull(spec, bed, ptbl, states, tdir, out_dir, wall)
        else:
            # Parse pairs with exact custom r_cnf, then compute identical metrics cleanly
            res = postprocess_custom_cnf(spec, bed, ptbl, states, tdir, out_dir, wall, 0.5 * d_cnf)
        res["d_cnf_um"] = d_cnf
        res["mu"] = mu
        return res


def postprocess_custom_cnf(
    spec: dict[str, Any], bed: dict[str, Any], ptbl: dict, states: dict, tdir: Path, out_dir: Path, wall_s: float, r_cnf: float
) -> dict[str, Any]:
    """Post-process custom d_cnf run with exact r_cnf contact-radius calculation (thread-safe)."""
    A_app = bed["A_app_um2"]
    W_cc = float(spec["W_CC_Jm2"])
    pair_snaps = parse_pairs_dump_with_radii(tdir / "pairs.dump", A_app, ptbl, r_cnf)
    snap_steps = sorted(pair_snaps.keys())
    start_snap, end_snap = pair_snaps[snap_steps[0]], pair_snaps[snap_steps[-1]]

    trace = []
    for ln in (tdir / "pull_trace.txt").read_text(encoding="utf-8").splitlines()[1:]:
        p = ln.split()
        if len(p) >= 7:
            trace.append({
                "step": int(float(p[0])), "time_us": float(p[1]),
                "disp_band_um": float(p[2]), "disp_grip_um": float(p[3]),
                "F_top_nN": float(p[4]), "F_bot_nN": float(p[5]),
            })
    atoms_start, atoms_end = s1.parse_last_and_first_atoms(tdir / "atoms_key.dump")
    dg_end = trace[-1]["disp_grip_um"]
    agc_up = sum(1 for aid, (t, z0) in atoms_start.items() if t in (2, 3) and (atoms_end[aid][1] - z0) > 0.5 * max(dg_end, 0.05))
    agc_tot = sum(1 for _, (t, _) in atoms_start.items() if t in (2, 3))
    cnf_dn = sum(1 for aid, (t, z0) in atoms_start.items() if t == 1 and (atoms_end[aid][1] - z0) <= 0.5 * max(dg_end, 0.05))
    cnf_tot = sum(1 for _, (t, _) in atoms_start.items() if t == 1)
    frac_agc_up = agc_up / max(1, agc_tot)
    frac_cnf_dn = cnf_dn / max(1, cnf_tot)
    inter_lost = (start_snap["n_inter"] - end_snap["n_inter"]) / max(1, start_snap["n_inter"])
    break_loc = "interlayer" if (frac_agc_up >= 0.8 and frac_cnf_dn >= 0.8 and inter_lost >= 0.8) else ("intralayer_AgC" if frac_agc_up < 0.8 and inter_lost < 0.5 else "mixed")

    curve_path = out_dir / f"peel_curve_{spec['case_id']}.csv"
    s_idx, n_all = 0, bed["n_total"]
    crows = []
    for row in trace:
        st = row["step"]
        while s_idx + 1 < len(snap_steps) and abs(snap_steps[s_idx + 1] - st) <= abs(snap_steps[s_idx] - st):
            s_idx += 1
        ps = pair_snaps[snap_steps[s_idx]]
        crows.append({
            "step": st, "time_s": f"{row['time_us']*1e-6:.9e}",
            "disp_band_um": f"{row['disp_band_um']:.7f}", "disp_grip_um": f"{row['disp_grip_um']:.7f}",
            "Fn_N": f"{row['F_top_nN']*1e-9:.9e}", "sigma_MPa": f"{row['F_top_nN']/(A_app*1000.0):.6f}",
            "n_contacts_interlayer": ps["n_inter"], "n_contacts_intralayer": ps["n_intra"],
            "contact_area_ratio_interlayer": f"{ps['area_ratio_inter']:.6f}",
            "coord_num_interlayer": f"{2.0*ps['n_inter']/n_all:.6f}", "coord_num_intralayer": f"{2.0*ps['n_intra']/n_all:.6f}",
        })
    with curve_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(crows[0].keys()))
        w.writeheader()
        w.writerows(crows)

    sigmas = [r["F_top_nN"] / (A_app * 1000.0) for r in trace]
    sigmas_bot = [r["F_bot_nN"] / (A_app * 1000.0) for r in trace]
    dbands = [r["disp_band_um"] for r in trace]
    dgrips = [r["disp_grip_um"] for r in trace]
    idx_max = max(range(len(sigmas)), key=lambda k: sigmas[k])
    sigma_max, delta_at_max = sigmas[idx_max], dbands[idx_max]
    lo_p, hi_p = max(0, idx_max - 2), min(len(sigmas), idx_max + 3)
    ar_diff = 100.0 * abs(sum(sigmas[lo_p:hi_p]) - sum(sigmas_bot[lo_p:hi_p])) / max(abs(sum(sigmas[lo_p:hi_p])), 1e-12)
    sigma_first = sigma_max
    for st_s in snap_steps:
        if pair_snaps[st_s]["n_inter"] < start_snap["n_inter"]:
            kn = min(range(len(trace)), key=lambda k: abs(trace[k]["step"] - st_s))
            if sigmas[kn] > 0: sigma_first = sigmas[kn]
            break
    fit_pts = [(dbands[k], sigmas[k]) for k in range(idx_max + 1) if 0.10 * sigma_max <= sigmas[k] <= 0.50 * sigma_max and dbands[k] >= 0.0]
    if len(fit_pts) < 3:
        fit_pts = [(dbands[k], sigmas[k]) for k in range(max(2, idx_max + 1))]
    xs, ys = [p[0] for p in fit_pts], [p[1] for p in fit_pts]
    xm, ym = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - xm) ** 2 for x in xs)
    K = (sum((x - xm) * (y - ym) for x, y in zip(xs, ys)) / sxx) if sxx > 1e-16 else (sigma_max / max(abs(delta_at_max), 1e-6))
    G_dem = sum(0.5 * (max(0.0, sigmas[k - 1]) + max(0.0, sigmas[k])) * (dbands[k] - dbands[k - 1]) for k in range(1, len(trace)) if dbands[k] >= 0 and dbands[k - 1] >= 0)
    G_grip = sum(0.5 * (max(0.0, sigmas[k - 1]) + max(0.0, sigmas[k])) * (dgrips[k] - dgrips[k - 1]) for k in range(1, len(trace)) if dgrips[k] >= 0 and dgrips[k - 1] >= 0)
    delta_full = dbands[-1]
    for k in range(idx_max + 1, len(trace)):
        if sigmas[k] <= 0.01 * sigma_max:
            delta_full = dbands[k]
            break
    delta_0 = sigma_max / K if K > 1e-12 else delta_at_max
    df_en = 2.0 * G_dem / sigma_max if sigma_max > 1e-12 else 0.0
    st_f = states.get("STATE_FORM", {})
    P_ach = round(0.5 * (st_f.get("Ptop", 0.0) + st_f.get("Pbot", 0.0)), 3)
    return {
        "case_id": spec["case_id"], "seed": int(spec["seed"]), "branch_id": "A_LAMMPS_JKR",
        "engine": "LAMMPS_granular_jkr_bpm_micro", "pressure_branch": "pouch",
        "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "P_form_achieved_MPa": P_ach, "P_oper_achieved_MPa": P_ach,
        "mode": "B", "binder": "none", "binder_scale": 0.0, "W_scenario": spec["W_scenario"],
        "W_CC_Jm2": W_cc, "W_AgC_Jm2": float(spec["W_AgC_Jm2"]), "W_label": spec["W_label"],
        "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "velocity_mps": float(spec["velocity_mps"]),
        "sigma_start_MPa": round(sigmas[0], 5), "delta_zero_um": 0.0,
        "sigma_first_MPa": round(sigma_first, 5), "sigma_max_MPa": round(sigma_max, 5),
        "delta_at_max_um": round(delta_at_max, 6), "delta_full_um": round(delta_full, 6),
        "K_MPa_per_um": round(K, 3), "K_fit_range_um": f"[{min(xs):.5f}, {max(xs):.5f}]",
        "G_dem_J_m2": round(G_dem, 6), "G_dem_grip_J_m2": round(G_grip, 6), "G_dem_over_W": round(G_dem / W_cc, 5),
        "delta_0_um": round(delta_0, 6), "delta_f_energy_um": round(df_en, 6), "G_czm_energy_J_m2": round(G_dem, 6),
        "delta_f_full_um": round(delta_full, 6), "G_czm_full_J_m2": round(0.5 * sigma_max * delta_full, 6),
        "G_czm_full_over_G_dem": round(0.5 * sigma_max * delta_full / max(G_dem, 1e-12), 4),
        "break_location": break_loc, "frac_agc_moved_up": round(frac_agc_up, 4), "frac_cnf_stayed_bot": round(frac_cnf_dn, 4),
        "n_contacts_interlayer_start": start_snap["n_inter"], "n_contacts_interlayer_cb_start": start_snap["n_inter_cb"],
        "n_contacts_interlayer_ag_start": start_snap["n_inter_ag"], "n_contacts_interlayer_end": end_snap["n_inter"],
        "contact_area_ratio_start": round(start_snap["area_ratio_inter"], 6),
        "residual_overlap_at_zero_nm": round(start_snap["mean_overlap_nm"], 4),
        "action_reaction_diff_peak_pct": round(ar_diff, 3), "wall_s": round(wall_s, 2), "limits_note": spec["limits_note"],
    }


def run_stage3_bonded_case(spec: dict[str, Any], lmp_bin: str, out_dir: Path) -> dict[str, Any]:
    """Prep STATE_ZERO for (branch, seed) and execute BPM binder=bonds 1x pull (supports custom v_pull)."""
    with tempfile.TemporaryDirectory(prefix=f"s3b_{spec['case_id']}_") as td:
        prep = s2.prepare_eq_zero_for_bonds(
            spec["pressure_branch"], float(spec["P_form_MPa"]), float(spec["P_oper_MPa"]), int(spec["seed"]), lmp_bin, Path(td)
        )
        res = s2.run_block2b_case(spec, prep, lmp_bin, out_dir)
        res["prep_wall_s"] = round(prep["prep_wall_s"], 2)
        return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lmp", default=os.environ.get("LAMMPS_BIN", "lmp_serial"))
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--workers", type=int, default=10)
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    none_note = (
        "계면·Ag-C 결합제 없음 (binder=none, VGCF 내부 CNF-CNF 탄성 골격 결합); "
        "실제 입자 1:1; CNF W_CC 흑연 기저면 한정; LAMMPS jkr 힘 제어 이탈점 절단 (고정변위 일 0.6931x)"
    )
    bond_note = (
        "결합제 포함 (binder=bonds, 강도 1x, LAMMPS bpm/rotational 영구 파단 결합 · 45 C SBR/PVDF 물성 가정 [미확인]); "
        "실제 입자 1:1; CNF W_CC=0.332 흑연 기저면 한정; LAMMPS jkr 힘 제어 이탈점 절단 (고정변위 일 0.6931x)"
    )

    bonded_specs = [
        {"case_id": "S3_bind1x_pouch1_B_s202", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "bonds", "binder_scale": 1.0, "seed": 202, "velocity_mps": 0.10, "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493, "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493", "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "limits_note": "파우치 1->0 시드 2; " + bond_note},
        {"case_id": "S3_bind1x_pouch1_B_s303", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "bonds", "binder_scale": 1.0, "seed": 303, "velocity_mps": 0.10, "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493, "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493", "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "limits_note": "파우치 1->0 시드 3; " + bond_note},
        {"case_id": "S3_bind1x_mold20_B_s202", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "mode": "B", "binder": "bonds", "binder_scale": 1.0, "seed": 202, "velocity_mps": 0.10, "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493, "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493", "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "limits_note": "몰드 150->20->0 시드 2; " + bond_note},
        {"case_id": "S3_bind1x_mold20_B_s303", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "mode": "B", "binder": "bonds", "binder_scale": 1.0, "seed": 303, "velocity_mps": 0.10, "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493, "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493", "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "limits_note": "몰드 150->20->0 시드 3; " + bond_note},
        {"case_id": "S3_bind1x_pouch1_B_s101_vhalf", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "bonds", "binder_scale": 1.0, "seed": 101, "velocity_mps": 0.05, "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493, "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493", "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "limits_note": "파우치 1->0 v/2=0.05 m/s 준정적 확인; " + bond_note},
    ]
    none_specs = [
        {"case_id": "S3_W370_pouch1_B_s202", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "none", "seed": 202, "velocity_mps": 0.10, "W_scenario": "EXP_CC_0p370_AgC_0p493", "W_CC_Jm2": 0.370, "W_AgC_Jm2": 0.493, "W_label": "EXP_Wang2015_CC_0.370_mixed_method_ratio__graphite3L_AgC_0.493", "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "d_cnf_um": 0.25, "mu": 0.30, "limits_note": "W_CC=0.370 (Wang 2015 · 방법이 섞인 비 라벨) 시드 2; " + none_note},
        {"case_id": "S3_W370_pouch1_B_s303", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "none", "seed": 303, "velocity_mps": 0.10, "W_scenario": "EXP_CC_0p370_AgC_0p493", "W_CC_Jm2": 0.370, "W_AgC_Jm2": 0.493, "W_label": "EXP_Wang2015_CC_0.370_mixed_method_ratio__graphite3L_AgC_0.493", "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "d_cnf_um": 0.25, "mu": 0.30, "limits_note": "W_CC=0.370 (Wang 2015 · 방법이 섞인 비 라벨) 시드 3; " + none_note},
        {"case_id": "S3_dcnf150_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "none", "seed": 101, "velocity_mps": 0.10, "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493, "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493", "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "d_cnf_um": 0.15, "mu": 0.30, "limits_note": "CNF 지름 150 nm 민감도 (타 제품 규격 · 동일 부피분율 0.161); " + none_note},
        {"case_id": "S3_dcnf400_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "none", "seed": 101, "velocity_mps": 0.10, "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493, "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493", "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "d_cnf_um": 0.40, "mu": 0.30, "limits_note": "CNF 지름 400 nm 민감도 (SEM 상단 · 동일 부피분율 0.157); " + none_note},
        {"case_id": "S3_mu01_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "none", "seed": 101, "velocity_mps": 0.10, "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493, "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493", "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "d_cnf_um": 0.25, "mu": 0.10, "limits_note": "저마찰 민감도 (mu=0.10 가정 [미확인]); " + none_note},
        {"case_id": "S3_mu05_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "none", "seed": 101, "velocity_mps": 0.10, "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493, "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493", "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "d_cnf_um": 0.25, "mu": 0.50, "limits_note": "고마찰 민감도 (mu=0.50 가정 [미확인]); " + none_note},
    ]

    t_all = time.perf_counter()
    results_by_id: dict[str, dict[str, Any]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {}
        for sp in bonded_specs:
            futs[ex.submit(run_stage3_bonded_case, sp, args.lmp, out_dir)] = sp["case_id"]
        for sp in none_specs:
            futs[ex.submit(run_stage3_none_case, sp, args.lmp, out_dir)] = sp["case_id"]
        for fut in concurrent.futures.as_completed(futs):
            cid = futs[fut]
            res = fut.result()
            results_by_id[cid] = res
            extra = f", broken={res.get('nbonds_broken')}" if "nbonds_broken" in res else f", d_cnf={res.get('d_cnf_um')}, mu={res.get('mu')}"
            print(
                f"[DONE] {cid}: sigma_max={res['sigma_max_MPa']:.4f} MPa, G_dem={res['G_dem_J_m2']:.5f} (grip={res['G_dem_grip_J_m2']:.5f}) J/m2, "
                f"n_inter0={res['n_contacts_interlayer_start']}, break={res['break_location']}{extra}, wall={res['wall_s']}s",
                flush=True,
            )

    ordered = [results_by_id[sp["case_id"]] for sp in (bonded_specs + none_specs)]

    # Compute bind1x v/2 rel diff vs Stage 2 S2_bind1x_pouch1_B_s101 (sigma_max = 0.34682 MPa)
    vh_s = results_by_id["S3_bind1x_pouch1_B_s101_vhalf"]["sigma_max_MPa"]
    vh_diff_pct = round(100.0 * abs(0.34682 - vh_s) / max(vh_s, 1e-12), 3)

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
        vh_str = f"{vh_diff_pct:.3f}" if r["case_id"] == "S3_bind1x_pouch1_B_s101_vhalf" else ""
        for df_def, df_um, g_czm, g_ratio in (
            ("energy_matched", r["delta_f_energy_um"], r["G_czm_energy_J_m2"], 1.0),
            ("full_detach", r["delta_f_full_um"], r["G_czm_full_J_m2"], r["G_czm_full_over_G_dem"]),
        ):
            csv_rows.append({
                "case_id": r["case_id"], "seed": r["seed"], "branch_id": r["branch_id"], "engine": r["engine"],
                "pressure_branch": r["pressure_branch"], "P_form_MPa": r["P_form_MPa"], "P_oper_MPa": r["P_oper_MPa"],
                "mode": r["mode"], "binder": r["binder"], "W_scenario": r["W_scenario"],
                "W_CC_Jm2": r["W_CC_Jm2"], "W_AgC_Jm2": r["W_AgC_Jm2"], "W_label": r["W_label"],
                "E_CB_GPa": r["E_CB_GPa"], "E_CNF_GPa": r["E_CNF_GPa"], "velocity_mps": r["velocity_mps"],
                "sigma_first_MPa": r["sigma_first_MPa"], "sigma_max_MPa": r["sigma_max_MPa"],
                "delta_at_max_um": r["delta_at_max_um"], "delta_full_um": r["delta_full_um"],
                "K_MPa_per_um": r["K_MPa_per_um"], "K_fit_range_um": r["K_fit_range_um"],
                "G_dem_J_m2": r["G_dem_J_m2"], "G_dem_over_W": r["G_dem_over_W"], "delta_0_um": r["delta_0_um"],
                "delta_f_def": df_def, "delta_f_um": df_um, "G_czm_J_m2": g_czm, "G_czm_over_G_dem": g_ratio,
                "break_location": r["break_location"],
                "n_contacts_interlayer_start": r["n_contacts_interlayer_start"],
                "contact_area_ratio_start": r["contact_area_ratio_start"],
                "residual_overlap_at_zero_nm": r["residual_overlap_at_zero_nm"],
                "vel_half_rel_diff_pct": vh_str, "limits_note": r["limits_note"],
            })
    with (out_dir / "peel_summary.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=summary_cols)
        w.writeheader()
        w.writerows(csv_rows)

    summary_json = {
        "total_wall_s": round(time.perf_counter() - t_all, 2),
        "n_runs": len(ordered),
        "bind1x_vel_half_sigma_rel_diff_pct": vh_diff_pct,
        "runs": ordered,
    }
    (out_dir / "stage3_summary.json").write_text(json.dumps(summary_json, indent=2) + "\n", encoding="utf-8")
    print(f"[STAGE 3 COMPLETE] n_runs={len(ordered)}, total_wall_s={summary_json['total_wall_s']}, bind1x_vhalf_diff={vh_diff_pct}%")


if __name__ == "__main__":
    main()
