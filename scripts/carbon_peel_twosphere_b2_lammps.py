#!/usr/bin/env python3
"""
Step B2 — Two-sphere displacement-controlled peel benchmark in upstream LAMMPS
(`pair_style granular` + `jkr` normal model, `GranSubModNormalJKR`).

Compares live LAMMPS `jkr` pull-off force, beyond-contact detachment distance,
force at detachment, contact-formation hysteresis, and separation work against:
  (1) Force-controlled JKR theory (a_0 -> a_F, LAMMPS `pulloff_distance` cutoff),
  (2) Fixed-grips JKR theory (a_0 -> a_c, Addendum §2 definition).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any


# Exact JKR analytical constants (dimensionless prefactors in terms of R*, E*, W = 2*gamma)
#   a_0 = (4.5 * pi * W * R*^2 / E*)^(1/3)
#   a_F = a_0 / 4^(1/3)    (max tensile force F = -1.5 * pi * R* * W)
#   a_c = a_0 / 36^(1/3)   (fixed-grips detachment d(delta)/da = 0, F = -(5/6) * pi * R* * W)
def jkr_exact_quantities(Rstar: float, Estar: float, W: float) -> dict[str, float]:
    gamma = 0.5 * W
    a0 = (4.5 * math.pi * W * Rstar**2 / Estar) ** (1.0 / 3.0)
    aF = a0 / (4.0 ** (1.0 / 3.0))
    ac = a0 / (36.0 ** (1.0 / 3.0))

    def delta_of_a(a: float) -> float:
        return (a * a) / Rstar - math.sqrt(2.0 * math.pi * W * a / Estar)

    def antideriv(a: float) -> float:
        return (
            (4.0 / 3.0) * math.sqrt(2.0 * math.pi * W * Estar) / Rstar * (a**3.5)
            - math.pi * W * (a**2)
            - (8.0 / 15.0) * Estar / (Rstar**2) * (a**5)
        )

    d_a0 = delta_of_a(a0)
    d_aF = delta_of_a(aF)  # negative; |d_aF| = cbrt(3*pi^2/16) * (R* gamma^2 / E*^2)^(1/3)
    d_ac = delta_of_a(ac)  # negative; |d_ac| = cbrt(27*pi^2/64) * (R* W^2 / E*^2)^(1/3)
    W_fg = antideriv(a0) - antideriv(ac)
    W_fc = antideriv(a0) - antideriv(aF)
    F_jkr = 1.5 * math.pi * Rstar * W
    F_fg_end = (5.0 / 6.0) * math.pi * Rstar * W
    return {
        "gamma": gamma,
        "a0": a0,
        "aF": aF,
        "ac": ac,
        "delta_a0": d_a0,
        "delta_pulloff_lammps": -d_aF,
        "delta_pulloff_fg": -d_ac,
        "F_jkr": F_jkr,
        "F_fg_end": F_fg_end,
        "W_sep_jkr_fg": W_fg,
        "W_sep_jkr_fc": W_fc,
    }


def rayleigh_dt(Rmin: float, E: float, nu: float, rho: float) -> float:
    G = E / (2.0 * (1.0 + nu))
    return math.pi * Rmin * math.sqrt(rho / G) / (0.1631 * nu + 0.8766)


@dataclass
class CaseSpec:
    case_id: str
    pair_label: str
    R1: float
    R2: float
    E_mat: float
    nu: float
    W: float
    W_label: str
    damping_mode: str  # "none" or "viscoelastic"
    start_state: str   # "eq_unloaded", "compressed_2deq", "compressed_5deq", "start_0p1deq", "no_prior_touch_neg0p5dpull"
    vel_scale: float = 1.0
    visc_target_frac: float = 0.0  # if > 0, choose eta_n0 so F_nd(aF, v_base) = visc_target_frac * F_jkr


def build_cases() -> list[CaseSpec]:
    nu = 0.30
    E20 = 20e9
    E2 = 2e9
    cases = [
        # B2_1: Main suite (identical to B1 main 8 cases)
        CaseSpec("B2_1_CC_R0p03_E20_W332", "C-C", 3e-8, 3e-8, E20, nu, 0.332, "DFT_CC_2body", "none", "eq_unloaded"),
        CaseSpec("B2_1_CC_R0p10_E20_W332", "C-C", 1e-7, 1e-7, E20, nu, 0.332, "DFT_CC_2body", "none", "eq_unloaded"),
        CaseSpec("B2_1_CC_R0p30_E20_W332", "C-C", 3e-7, 3e-7, E20, nu, 0.332, "DFT_CC_2body", "none", "eq_unloaded"),
        CaseSpec("B2_1_CC_R1p00_E20_W332", "C-C", 1e-6, 1e-6, E20, nu, 0.332, "DFT_CC_2body", "none", "eq_unloaded"),
        CaseSpec("B2_1_CC_R0p10_E20_W370", "C-C", 1e-7, 1e-7, E20, nu, 0.370, "EXP_CC_Wang2015", "none", "eq_unloaded"),
        CaseSpec("B2_1_AgC_R0p03_0p10_E20_W493", "Ag-C", 3e-8, 1e-7, E20, nu, 0.493, "DFT_AgC_graphite3L", "none", "eq_unloaded"),
        CaseSpec("B2_1_AgC_R0p10_0p30_E20_W493", "Ag-C", 1e-7, 3e-7, E20, nu, 0.493, "DFT_AgC_graphite3L", "none", "eq_unloaded"),
        CaseSpec(
            "B2_1_AgC_R0p03_0p10_E20_W449",
            "Ag-C",
            3e-8,
            1e-7,
            E20,
            nu,
            0.449,
            "DFT_AgC_graphene_endpoint_fail_k_unverified",
            "none",
            "eq_unloaded",
        ),
        # B2_2: Softened stiffness E = 2 GPa (identical to B1 B2_* 4 cases)
        CaseSpec("B2_2_CC_R0p03_E2_W332", "C-C", 3e-8, 3e-8, E2, nu, 0.332, "DFT_CC_2body", "none", "eq_unloaded"),
        CaseSpec("B2_2_CC_R0p10_E2_W332", "C-C", 1e-7, 1e-7, E2, nu, 0.332, "DFT_CC_2body", "none", "eq_unloaded"),
        CaseSpec("B2_2_CC_R1p00_E2_W332", "C-C", 1e-6, 1e-6, E2, nu, 0.332, "DFT_CC_2body", "none", "eq_unloaded"),
        CaseSpec("B2_2_AgC_R0p03_0p10_E2_W493", "Ag-C", 3e-8, 1e-7, E2, nu, 0.493, "DFT_AgC_graphite3L", "none", "eq_unloaded"),
        # B2_3: Pre-compression & contact hysteresis checks
        CaseSpec("B2_3_CC_R0p10_E20_W332_2deq", "C-C", 1e-7, 1e-7, E20, nu, 0.332, "DFT_CC_2body", "none", "compressed_2deq"),
        CaseSpec("B2_3_CC_R0p10_E20_W332_5deq", "C-C", 1e-7, 1e-7, E20, nu, 0.332, "DFT_CC_2body", "none", "compressed_5deq"),
        CaseSpec("B2_3_CC_R0p10_E20_W332_0p1deq", "C-C", 1e-7, 1e-7, E20, nu, 0.332, "DFT_CC_2body", "none", "start_0p1deq"),
        CaseSpec("B2_3_CC_R0p10_E20_W332_nopriortouch", "C-C", 1e-7, 1e-7, E20, nu, 0.332, "DFT_CC_2body", "none", "no_prior_touch_neg0p5dpull"),
        # B2_4: Velocity halving & viscoelastic damping checks
        CaseSpec("B2_4_CC_R0p10_E20_W332_v0p5_none", "C-C", 1e-7, 1e-7, E20, nu, 0.332, "DFT_CC_2body", "none", "eq_unloaded", vel_scale=0.5),
        CaseSpec("B2_4_CC_R0p10_E20_W332_v1_visc", "C-C", 1e-7, 1e-7, E20, nu, 0.332, "DFT_CC_2body", "viscoelastic", "eq_unloaded", vel_scale=1.0, visc_target_frac=0.01),
        CaseSpec("B2_4_CC_R0p10_E20_W332_v0p5_visc", "C-C", 1e-7, 1e-7, E20, nu, 0.332, "DFT_CC_2body", "viscoelastic", "eq_unloaded", vel_scale=0.5, visc_target_frac=0.01),
        CaseSpec("B2_4_CC_R0p10_E20_W332_v0p1_visc", "C-C", 1e-7, 1e-7, E20, nu, 0.332, "DFT_CC_2body", "viscoelastic", "eq_unloaded", vel_scale=0.1, visc_target_frac=0.01),
    ]
    return cases


def run_single_case(lmp_bin: str, spec: CaseSpec, rho: float = 2000.0) -> dict[str, Any]:
    Rstar = (spec.R1 * spec.R2) / (spec.R1 + spec.R2)
    Estar = spec.E_mat / (2.0 * (1.0 - spec.nu * spec.nu))
    jkr = jkr_exact_quantities(Rstar, Estar, spec.W)
    d_eq = jkr["delta_a0"]
    d_pull = jkr["delta_pulloff_lammps"]

    if spec.start_state == "eq_unloaded":
        delta0 = d_eq
    elif spec.start_state == "compressed_2deq":
        delta0 = 2.0 * d_eq
    elif spec.start_state == "compressed_5deq":
        delta0 = 5.0 * d_eq
    elif spec.start_state == "start_0p1deq":
        delta0 = 0.1 * d_eq
    elif spec.start_state == "no_prior_touch_neg0p5dpull":
        delta0 = -0.5 * d_pull
    else:
        raise ValueError(f"Unknown start_state: {spec.start_state}")

    # Match B1 time-step scale: dt = 0.05 * dt_Rayleigh, ~2000 steps across (d_eq + d_pull) at vel_scale=1.0
    dt = 0.05 * rayleigh_dt(min(spec.R1, spec.R2), spec.E_mat, spec.nu, rho)
    span_base = d_eq + d_pull
    v_base = span_base / (2000.0 * dt)
    v_pull = v_base * spec.vel_scale

    # Total travel: from delta0 past -1.3 * d_pull (or 0.8 * d_pull for no-prior-touch test)
    if spec.start_state == "no_prior_touch_neg0p5dpull":
        total_travel = 1.0 * d_pull
        n_steps = 400
        v_pull = total_travel / (n_steps * dt)
    else:
        total_travel = delta0 + 1.35 * d_pull
        n_steps = int(math.ceil(total_travel / (v_pull * dt)))

    # Compute viscoelastic eta_n0 if requested:
    # GranSubModDampingViscoelastic: F_nd = -eta_n0 * m_eff * contact_radius * v_n
    m1 = (4.0 / 3.0) * math.pi * (spec.R1**3) * rho
    m2 = (4.0 / 3.0) * math.pi * (spec.R2**3) * rho
    m_eff = (m1 * m2) / (m1 + m2)
    if spec.damping_mode == "viscoelastic":
        eta_n0 = (spec.visc_target_frac * jkr["F_jkr"]) / (m_eff * jkr["aF"] * v_base)
    else:
        eta_n0 = 0.0

    Rmax = max(spec.R1, spec.R2)
    box_xy = 10.0 * Rmax
    z_lo = -4.0 * Rmax
    z_hi = spec.R1 + spec.R2 + total_travel + 6.0 * Rmax
    z2_init = spec.R1 + spec.R2 - delta0
    skin = max(0.5 * Rmax, 4.0 * d_pull)

    with tempfile.TemporaryDirectory(prefix="lmp_b2_") as td:
        tdir = Path(td)
        trace_file = tdir / "trace.txt"
        deck_file = tdir / "in.peel"
        deck = f"""units si
atom_style sphere
atom_modify map yes
dimension 3
boundary f f f
comm_modify vel yes

region box block {-box_xy:.12e} {box_xy:.12e} {-box_xy:.12e} {box_xy:.12e} {z_lo:.12e} {z_hi:.12e}
create_box 2 box

create_atoms 1 single 0.0 0.0 0.0
create_atoms 2 single 0.0 0.0 {z2_init:.17e}
set atom 1 diameter {2.0 * spec.R1:.17e} density {rho:.12e}
set atom 2 diameter {2.0 * spec.R2:.17e} density {rho:.12e}

group g1 id 1
group g2 id 2

pair_style granular
pair_coeff * * jkr {spec.E_mat:.17e} {eta_n0:.17e} {spec.nu:.12e} {jkr['gamma']:.17e} tangential mindlin NULL 1.0 0.0 damping viscoelastic

neighbor {skin:.12e} bin
neigh_modify delay 0 every 1 check no

timestep {dt:.17e}
velocity g1 set 0.0 0.0 0.0
velocity g2 set 0.0 0.0 {v_pull:.17e}
fix f1 g1 move linear 0.0 0.0 0.0
fix f2 g2 move linear 0.0 0.0 {v_pull:.17e}

variable st equal step
variable z2 equal z[2]
variable delta equal {spec.R1 + spec.R2:.17e}-z[2]
variable fz1 equal fz[1]
variable fz2 equal fz[2]

fix out all print 1 "${{st}} ${{delta}} ${{fz2}} ${{fz1}}" file {trace_file.as_posix()} screen no title "step delta fz2 fz1"

thermo 0
run {n_steps}
"""
        deck_file.write_text(deck, encoding="utf-8")
        proc = subprocess.run(
            [lmp_bin, "-log", "none", "-in", str(deck_file)],
            cwd=td,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"LAMMPS failed for {spec.case_id} (rc={proc.returncode}):\n{proc.stdout}\n{proc.stderr}")

        rows: list[tuple[int, float, float, float]] = []
        for ln in trace_file.read_text(encoding="utf-8").splitlines()[1:]:
            parts = ln.split()
            if len(parts) >= 4:
                rows.append((int(parts[0]), float(parts[1]), float(parts[2]), float(parts[3])))

    # Analyze trace:
    # fz2 < 0 is tensile attraction on sphere 2; F_tens = -fz2
    max_action_react_err = max(abs(r[2] + r[3]) for r in rows)
    F_tens_list = [-r[2] for r in rows]
    deltas = [r[1] for r in rows]

    idx_peak = max(range(len(rows)), key=lambda i: F_tens_list[i])
    F_pull_dem = F_tens_list[idx_peak]
    delta_at_Fpull = deltas[idx_peak]

    # Last attached step (|fz2| > 0) and first post-detach step
    attached_idxs = [i for i, r in enumerate(rows) if abs(r[2]) > 0.0]
    if attached_idxs:
        last_att = attached_idxs[-1]
        delta_detach_dem = deltas[last_att]
        F_at_detach = -rows[last_att][2]
        F_post_detach = -rows[last_att + 1][2] if (last_att + 1 < len(rows)) else 0.0
        stayed_beyond_contact = (delta_detach_dem < 0.0)
        max_neg_sep_m = max(0.0, -delta_detach_dem)
    else:
        delta_detach_dem = float("nan")
        F_at_detach = 0.0
        F_post_detach = 0.0
        stayed_beyond_contact = False
        max_neg_sep_m = 0.0

    # Separation work W_sep_dem: integral of F_tens(u) du over tensile segment (F_tens > 0),
    # starting from F_tens = 0 crossing (interpolated linearly if starting in compression) up to detachment.
    W_sep_dem = 0.0
    if attached_idxs:
        # Build tensile segment samples (u = delta0 - delta, F_tens)
        seg: list[tuple[float, float]] = []
        for i in range(len(rows)):
            ft = F_tens_list[i]
            u = delta0 - deltas[i]
            if ft > 0.0:
                if not seg and i > 0 and F_tens_list[i - 1] <= 0.0:
                    # Linear interpolation to exact F = 0 crossing
                    f0, f1 = F_tens_list[i - 1], ft
                    u0, u1 = delta0 - deltas[i - 1], u
                    if f1 > f0:
                        u_zero = u0 + (-f0) * (u1 - u0) / (f1 - f0)
                        seg.append((u_zero, 0.0))
                seg.append((u, ft))
            elif seg:
                # Contact detached! Note: LAMMPS breaks contact abruptly between last_att and last_att+1
                # within <= 1 step (v*dt); integrate strictly up to the last attached point (no artificial ramp).
                break
        for j in range(len(seg) - 1):
            du = seg[j + 1][0] - seg[j][0]
            W_sep_dem += 0.5 * (seg[j][1] + seg[j + 1][1]) * du

    return {
        "case_id": spec.case_id,
        "pair_label": spec.pair_label,
        "R1_m": spec.R1,
        "R2_m": spec.R2,
        "Rstar_m": Rstar,
        "Estar_Pa": Estar,
        "W_Jm2": spec.W,
        "gamma_Jm2": jkr["gamma"],
        "W_label": spec.W_label,
        "damping_mode": spec.damping_mode,
        "eta_n0": eta_n0,
        "start_state": spec.start_state,
        "delta0_m": delta0,
        "velocity_mps": v_pull,
        "vel_scale": spec.vel_scale,
        "dt_s": dt,
        "n_steps": n_steps,
        "F_pull_dem_N": F_pull_dem,
        "F_jkr_1p5piRW_N": jkr["F_jkr"],
        "F_ratio_jkr": F_pull_dem / jkr["F_jkr"],
        "delta_at_Fpull_m": delta_at_Fpull,
        "stayed_attached_beyond_contact": stayed_beyond_contact,
        "delta_detach_dem_m": delta_detach_dem,
        "delta_pulloff_lammps_m": jkr["delta_pulloff_lammps"],
        "delta_pulloff_fg_m": jkr["delta_pulloff_fg"],
        "delta_detach_ratio_lammps": (max_neg_sep_m / jkr["delta_pulloff_lammps"]) if attached_idxs else 0.0,
        "delta_detach_ratio_fg": (max_neg_sep_m / jkr["delta_pulloff_fg"]) if attached_idxs else 0.0,
        "F_at_detach_N": F_at_detach,
        "F_at_detach_ratio_jkr": F_at_detach / jkr["F_jkr"],
        "F_post_detach_N": F_post_detach,
        "W_sep_dem": W_sep_dem,
        "W_sep_jkr": jkr["W_sep_jkr_fg"],
        "W_sep_jkr_fc": jkr["W_sep_jkr_fc"],
        "W_sep_ratio": W_sep_dem / jkr["W_sep_jkr_fg"],
        "W_sep_ratio_fc": W_sep_dem / jkr["W_sep_jkr_fc"],
        "max_action_react_err_N": max_action_react_err,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lmp", default=os.environ.get("LAMMPS_BIN", "lmp_serial"))
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    lmp_bin = shutil.which(args.lmp) or args.lmp
    if not Path(lmp_bin).exists():
        raise FileNotFoundError(f"LAMMPS binary not found: {lmp_bin}")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    cases = build_cases()
    results = [run_single_case(lmp_bin, c) for c in cases]

    csv_path = out_dir / "stepB2_lammps_jkr_results.csv"
    fieldnames = list(results[0].keys())
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(results)

    # Summary checks against Step B2 preregistered tolerances
    main_12 = [r for r in results if r["case_id"].startswith(("B2_1_", "B2_2_"))]
    f_ratios = [r["F_ratio_jkr"] for r in main_12]
    d_ratios_lmp = [r["delta_detach_ratio_lammps"] for r in main_12]
    f_det_ratios = [r["F_at_detach_ratio_jkr"] for r in main_12]
    w_ratios_fc = [r["W_sep_ratio_fc"] for r in main_12]
    w_ratios_fg = [r["W_sep_ratio"] for r in main_12]

    by_id = {r["case_id"]: r for r in results}
    ref = by_id["B2_1_CC_R0p10_E20_W332"]
    v1 = by_id["B2_4_CC_R0p10_E20_W332_v1_visc"]
    v05 = by_id["B2_4_CC_R0p10_E20_W332_v0p5_visc"]
    v01 = by_id["B2_4_CC_R0p10_E20_W332_v0p1_visc"]

    df_v1 = v1["F_ratio_jkr"] - ref["F_ratio_jkr"]
    df_v05 = v05["F_ratio_jkr"] - ref["F_ratio_jkr"]
    df_v01 = v01["F_ratio_jkr"] - ref["F_ratio_jkr"]
    dw_v1 = v1["W_sep_ratio_fc"] - ref["W_sep_ratio_fc"]
    dw_v05 = v05["W_sep_ratio_fc"] - ref["W_sep_ratio_fc"]
    dw_v01 = v01["W_sep_ratio_fc"] - ref["W_sep_ratio_fc"]

    summary = {
        "lammps_tag": "stable_30Sep2026_update1",
        "lammps_commit": "098ffdefa525cabc82272925de02e9884f58c657",
        "n_cases": len(results),
        "main_12_F_ratio_jkr_range": [min(f_ratios), max(f_ratios)],
        "main_12_delta_detach_ratio_lammps_range": [min(d_ratios_lmp), max(d_ratios_lmp)],
        "main_12_F_at_detach_ratio_jkr_range": [min(f_det_ratios), max(f_det_ratios)],
        "main_12_all_stayed_beyond_contact": all(r["stayed_attached_beyond_contact"] for r in main_12),
        "main_12_max_F_post_detach_N": max(abs(r["F_post_detach_N"]) for r in main_12),
        "main_12_W_sep_ratio_fc_range": [min(w_ratios_fc), max(w_ratios_fc)],
        "main_12_W_sep_ratio_fg_range": [min(w_ratios_fg), max(w_ratios_fg)],
        "hysteresis_no_prior_touch_F_pull_N": by_id["B2_3_CC_R0p10_E20_W332_nopriortouch"]["F_pull_dem_N"],
        "precomp_2deq_F_rel_diff": abs(by_id["B2_3_CC_R0p10_E20_W332_2deq"]["F_pull_dem_N"] / ref["F_pull_dem_N"] - 1.0),
        "precomp_5deq_F_rel_diff": abs(by_id["B2_3_CC_R0p10_E20_W332_5deq"]["F_pull_dem_N"] / ref["F_pull_dem_N"] - 1.0),
        "precomp_2deq_W_rel_diff": abs(by_id["B2_3_CC_R0p10_E20_W332_2deq"]["W_sep_dem"] / ref["W_sep_dem"] - 1.0),
        "precomp_5deq_W_rel_diff": abs(by_id["B2_3_CC_R0p10_E20_W332_5deq"]["W_sep_dem"] / ref["W_sep_dem"] - 1.0),
        "undamped_v0p5_F_rel_diff": abs(by_id["B2_4_CC_R0p10_E20_W332_v0p5_none"]["F_pull_dem_N"] / ref["F_pull_dem_N"] - 1.0),
        "undamped_v0p5_W_rel_diff": abs(by_id["B2_4_CC_R0p10_E20_W332_v0p5_none"]["W_sep_dem"] / ref["W_sep_dem"] - 1.0),
        "visc_excess_F": {"v1": df_v1, "v0p5": df_v05, "v0p1": df_v01, "v1_over_v0p5": df_v1 / df_v05 if df_v05 else None},
        "visc_excess_W": {"v1": dw_v1, "v0p5": dw_v05, "v0p1": dw_v01, "v1_over_v0p5": dw_v1 / dw_v05 if dw_v05 else None},
        "max_action_react_err_N": max(r["max_action_react_err_N"] for r in results),
    }
    (out_dir / "stepB2_lammps_jkr_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(summary, indent=2))
    print("\n=== PER-CASE TABLE ===")
    for r in results:
        print(
            f"{r['case_id']:38s} | F/Fjkr={r['F_ratio_jkr']:.6f} | d_det/d_lmp={r['delta_detach_ratio_lammps']:.6f} "
            f"| F_det/Fjkr={r['F_at_detach_ratio_jkr']:.6f} | W/Wfc={r['W_sep_ratio_fc']:.6f} | W/Wfg={r['W_sep_ratio']:.6f} "
            f"| beyond={r['stayed_attached_beyond_contact']}"
        )


if __name__ == "__main__":
    main()
