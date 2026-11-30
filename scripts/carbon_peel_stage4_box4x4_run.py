#!/usr/bin/env python3
"""
Stage 4 — Lateral box-size convergence check (4 um x 4 um, A_app = 16 um^2, ~12,252 spheres):
  1) S4_box4x4_pouch1_B_s101  (Pouch 1 -> 0 MPa, Mode B, binder=none, seed 101)
  2) S4_box4x4_mold20_B_s101  (Mold 150 -> 20 -> 0 MPa, Mode B, binder=none, seed 101)

Matches locked preregistration:
  docs/reviews/dft_carbon_peel_stage4_20261201/stage4_box4x4_preregistration.md
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import json
import math
import os
import random
import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carbon_peel_stage1_run as s1


def build_stage4_bed_4x4(
    seed: int = 101,
    include_agc: bool = True,
    Lx: float = 4.0,
    Ly: float = 4.0,
    H_vgcf_ref: float = 1.50,
    H_agc_target: float = 1.20,
) -> dict[str, Any]:
    """Build exact 4x-area (4 um x 4 um) Stage 1b Ag-C / VGCF bed preserving all ratios & thicknesses."""
    rng = random.Random(seed)
    d_cnf, d_cb, d_ag = 0.25, 0.14, 0.06
    r_cnf, r_cb, r_ag = 0.5 * d_cnf, 0.5 * d_cb, 0.5 * d_ag
    rho_cnf, rho_cb, rho_ag = s1.RHO_BY_TYPE[1], s1.RHO_BY_TYPE[2], s1.RHO_BY_TYPE[3]
    rho_pvdf = 1.79

    v_cb_w, v_ag_w, v_pvdf_w = 69.0 / rho_cb, 23.0 / rho_ag, 8.0 / rho_pvdf
    v_agc_tot = v_cb_w + v_ag_w + v_pvdf_w
    fv_cb, fv_ag = v_cb_w / v_agc_tot, v_ag_w / v_agc_tot

    n_beads_per_fiber = 16
    spacing = Lx / n_beads_per_fiber  # 0.25 um exact
    layer_counts = (6, 4, 4, 6, 4, 6)  # 30 fibers x 16 = 480 CNF beads (phi_cnf = 0.1636 exact)
    z_layer_step = 0.2495
    atoms: list[tuple[int, int, float, float, float, float, float, int]] = []
    bonds: list[tuple[int, int, int]] = []
    bot_grip_ids: list[int] = []
    mol = 0
    z_cnf_max_init = 0.0
    layer_fibers: list[list[list[tuple[int, float, float, float]]]] = []

    for layer_idx, n_fib_layer in enumerate(layer_counts):
        orient_x = (layer_idx % 2 == 0)
        L_perp = Ly if orient_x else Lx
        t_positions: list[float] = []
        for _f in range(n_fib_layer):
            for _att in range(2000):
                cand = rng.uniform(0.0, L_perp)
                if all(min(abs(cand - tp), L_perp - abs(cand - tp)) >= 0.34 for tp in t_positions):
                    t_positions.append(cand)
                    break
        assert len(t_positions) == n_fib_layer, f"Failed to place {n_fib_layer} CNF fibers in layer {layer_idx}"
        t_positions.sort()
        fibs_this: list[list[tuple[int, float, float, float]]] = []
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
                bonds.append((1, first_id + k, first_id + ((k + 1) % n_beads_per_fiber)))
            fibs_this.append(f_beads)
        layer_fibers.append(fibs_this)

    # Elastic cross-links (bond_type 2) at nearest bead pairs of crossing CNF fibers (112 links = 4x Stage 1b)
    for l_idx in range(len(layer_fibers) - 1):
        for fib_a in layer_fibers[l_idx]:
            for fib_b in layer_fibers[l_idx + 1]:
                best_d2, best_pair = 1e9, None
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

        assert placed_cb == n_cb and placed_ag == n_ag, f"Incomplete Ag-C placement: CB {placed_cb}/{n_cb}, Ag {placed_ag}/{n_ag}"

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


STD_LIMITS_NOTE = (
    "결합제: 계면·Ag-C 결합제 없음 (binder=none, VGCF 내부 CNF-CNF 112교차점 탄성 골격 결합만 적용 · 결합제 증감 방향 단정 금지); "
    "강성: E_CB=5.0 GPa / E_CNF=20.0 GPa (μ=0.30 기본); "
    "섬유: 실제 입자 1:1 · 상자 4x4 um (A_app=16 um^2) · CNF 지름 250 nm (φ≈0.164) · VGCF CNF 66.7/SBR 33.3 wt% · Ag-C 69/23/8 wt%; "
    "실물 표면: W_CC=0.332/W_AgC=0.493 (DFT 2체 기저면) · 이상 흑연 기저면 한정 (컵 적층형 CNF 가장자리·비정질 CB·산소기 실물 표면 효과 제외 · W 역보정 0건 · W_ad!=G_DEM); "
    "JKR 절단: LAMMPS granular jkr 힘 제어 이탈점 절단 (F_pull 1.000x · 고정변위 일 0.6931x); "
    "x2.25 보정: 해당 없음 (갈래 (나) LIGGGHTS sjkr 전용)"
)


def _worker(spec: dict[str, Any], lmp_bin: str, out_dir_str: str) -> dict[str, Any]:
    s1.build_stage1_bed = build_stage4_bed_4x4
    res = s1.run_peel_case(spec, lmp_bin, Path(out_dir_str))
    res["limits_note"] = STD_LIMITS_NOTE
    res["box_xy_um"] = "4.0x4.0"
    res["A_app_um2"] = 16.0
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description="Stage 4 4x4 um lateral box-size convergence pair (2 runs).")
    ap.add_argument("--lmp-bin", default=os.environ.get("LAMMPS_BIN", "lmp_serial"))
    ap.add_argument("--out-dir", type=Path, default=Path("docs/reviews/dft_carbon_peel_stage4_20261201"))
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--dry-run-bed", action="store_true", help="Only verify 4x4 bed build and exit.")
    args = ap.parse_args()

    if args.dry_run_bed:
        bed = build_stage4_bed_4x4(seed=101, include_agc=True)
        print(json.dumps({k: bed[k] for k in ("Lx", "Ly", "A_app_um2", "n_cnf", "n_cb", "n_ag", "n_total", "n_bonds")}, indent=2))
        return

    args.out_dir.mkdir(parents=True, exist_ok=True)
    specs = [
        {"case_id": "S4_box4x4_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "seed": 101, "velocity_mps": 0.10},
        {"case_id": "S4_box4x4_mold20_B_s101", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "seed": 101, "velocity_mps": 0.10},
    ]

    t0 = time.time()
    results_by_id: dict[str, dict[str, Any]] = {}
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(_worker, sp, args.lmp_bin, str(args.out_dir)): sp["case_id"] for sp in specs}
        for fut in concurrent.futures.as_completed(futs):
            cid = futs[fut]
            res = fut.result()
            results_by_id[cid] = res
            print(f"[DONE] {cid}: sigma_max={res['sigma_max_MPa']:.4f} MPa, G_dem={res['G_dem_J_m2']:.5f} J/m2, "
                  f"n_inter0={res['n_contacts_interlayer_start']}, break={res['break_location']}, wall={res['wall_s']:.1f}s", flush=True)

    ordered = [results_by_id[sp["case_id"]] for sp in specs]
    total_wall = round(time.time() - t0, 2)

    cols = [
        "case_id", "branch_id", "engine", "pressure_branch", "P_form_MPa", "P_oper_MPa",
        "mode", "binder", "W_scenario", "W_CC_Jm2", "W_AgC_Jm2", "W_label",
        "E_CB_GPa", "E_CNF_GPa", "velocity_mps", "sigma_first_MPa", "sigma_max_MPa",
        "delta_at_max_um", "delta_full_um", "K_MPa_per_um", "K_fit_range_um",
        "G_dem_J_m2", "G_dem_over_W", "delta_0_um", "delta_f_def", "delta_f_um",
        "G_czm_J_m2", "G_czm_over_G_dem", "break_location", "n_contacts_interlayer_start",
        "n_contacts_interlayer_end", "contact_area_ratio_start", "residual_overlap_at_zero_nm",
        "vel_half_rel_diff_pct", "limits_note",
    ]
    with (args.out_dir / "peel_summary.csv").open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in ordered:
            for ddef, df_val, gczm, gratio in (
                ("energy_matched", r["delta_f_energy_um"], r["G_czm_energy_J_m2"], 1.0),
                ("full_detach", r["delta_f_full_um"], r["G_czm_full_J_m2"], r["G_czm_full_over_G_dem"]),
            ):
                w.writerow({
                    "case_id": r["case_id"], "branch_id": r["branch_id"], "engine": r["engine"],
                    "pressure_branch": r["pressure_branch"], "P_form_MPa": r["P_form_MPa"], "P_oper_MPa": r["P_oper_MPa"],
                    "mode": r["mode"], "binder": r["binder"], "W_scenario": r["W_scenario"],
                    "W_CC_Jm2": r["W_CC_Jm2"], "W_AgC_Jm2": r["W_AgC_Jm2"], "W_label": r["W_label"],
                    "E_CB_GPa": r["E_CB_GPa"], "E_CNF_GPa": r["E_CNF_GPa"], "velocity_mps": r["velocity_mps"],
                    "sigma_first_MPa": r["sigma_first_MPa"], "sigma_max_MPa": r["sigma_max_MPa"],
                    "delta_at_max_um": r["delta_at_max_um"], "delta_full_um": r["delta_full_um"],
                    "K_MPa_per_um": r["K_MPa_per_um"], "K_fit_range_um": r["K_fit_range_um"],
                    "G_dem_J_m2": r["G_dem_J_m2"], "G_dem_over_W": r["G_dem_over_W"], "delta_0_um": r["delta_0_um"],
                    "delta_f_def": ddef, "delta_f_um": df_val, "G_czm_J_m2": gczm, "G_czm_over_G_dem": gratio,
                    "break_location": r["break_location"],
                    "n_contacts_interlayer_start": r["n_contacts_interlayer_start"],
                    "n_contacts_interlayer_end": r["n_contacts_interlayer_end"],
                    "contact_area_ratio_start": r["contact_area_ratio_start"],
                    "residual_overlap_at_zero_nm": r["residual_overlap_at_zero_nm"],
                    "vel_half_rel_diff_pct": "", "limits_note": r["limits_note"],
                })

    summary = {"total_wall_s": total_wall, "n_runs": len(ordered), "runs": ordered}
    (args.out_dir / "stage4_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"STAGE4_ALL_DONE total_wall_s={total_wall}")


if __name__ == "__main__":
    main()
