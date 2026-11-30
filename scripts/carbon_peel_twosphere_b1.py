#!/usr/bin/env python3
"""Step B1 — Two-sphere displacement-controlled peel benchmark (LIGGGHTS sjkr vs JKR).

Runs single-pair two-sphere pull-off tests with local serial LIGGGHTS (`--lmp`) and
compares peak tensile force and separation work against:
  1. Small-overlap Hertz + sjkr analytic formulas (Acont ~ 2*pi*R**delta)
  2. Exact LIGGGHTS intersection-circle integral (cohesion_model_sjkr.h:98)
  3. Displacement-controlled JKR theory (F_pull = 1.5*pi*R**W, W_sep_jkr)

Development data only. No hardcoded host/user paths.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
import tempfile
from pathlib import Path

# Universal dimensionless JKR displacement-controlled separation work constant:
# W_sep_jkr = C_JKR_W * (W^5 * R*^4 / E*^2)^(1/3), integrated from a0 (F=0) to ac (d(delta)/da=0).
def _compute_jkr_work_constant(n_steps: int = 200000) -> float:
    # Set R* = 1, E* = 1, W = 1
    a0 = (9.0 * math.pi / 2.0) ** (1.0 / 3.0)
    ac = (math.pi / 8.0) ** (1.0 / 3.0)
    da = (a0 - ac) / n_steps
    total = 0.0
    for k in range(n_steps):
        a = ac + (k + 0.5) * da
        f_jkr = (4.0 / 3.0) * (a ** 3) - math.sqrt(8.0 * math.pi * (a ** 3))
        ddelta_da = 2.0 * a - 0.5 * math.sqrt(2.0 * math.pi / a)
        total += (-f_jkr) * ddelta_da * da
    return total


C_JKR_W = _compute_jkr_work_constant()
C_SJKR_W_FORCE_MATCHED = (81.0 / 80.0) * ((9.0 / 4.0) ** (5.0 / 3.0)) * (math.pi ** (5.0 / 3.0))
THEORY_W_RATIO_FORCE_MATCHED = C_SJKR_W_FORCE_MATCHED / C_JKR_W  # ~2.254053
THEORY_F_RATIO_WORK_MATCHED = THEORY_W_RATIO_FORCE_MATCHED ** (-3.0 / 5.0)  # ~0.614075


def estar_of(e1: float, nu1: float, e2: float, nu2: float) -> float:
    return 1.0 / ((1.0 - nu1 * nu1) / e1 + (1.0 - nu2 * nu2) / e2)


def rstar_of(r1: float, r2: float) -> float:
    return (r1 * r2) / (r1 + r2)


def ced_jkr_force_matched(w: float, estar: float, rstar: float) -> float:
    return (9.0 * w * (estar ** 2) / (4.0 * (math.pi ** 2) * rstar)) ** (1.0 / 3.0)


def ced_jkr_work_matched(w: float, estar: float, rstar: float) -> float:
    return ced_jkr_force_matched(w, estar, rstar) * (THEORY_W_RATIO_FORCE_MATCHED ** (-1.0 / 5.0))


def small_overlap_analytic(rstar: float, estar: float, ced: float) -> dict[str, float]:
    d_eq = ((3.0 * math.pi * math.sqrt(rstar) * ced) / (2.0 * estar)) ** 2
    d_star = (4.0 / 9.0) * d_eq
    f_pull = (2.0 / 3.0) * (math.pi ** 3) * (rstar ** 2) * (ced ** 3) / (estar ** 2)
    w_sep = (1.0 / 5.0) * math.pi * rstar * ced * (d_eq ** 2)
    return {"d_eq": d_eq, "d_star": d_star, "F_pull": f_pull, "W_sep": w_sep}


def exact_sjkr_acont(r1: float, r2: float, delta: float) -> float:
    """Exact sphere-sphere intersection area from cohesion_model_sjkr.h:98."""
    if delta <= 0.0:
        return 0.0
    r = r1 + r2 - delta
    if r <= abs(r1 - r2):
        return math.pi * (min(r1, r2) ** 2)
    return -0.25 * math.pi * ((r - r1 - r2) * (r + r1 - r2) * (r - r1 + r2) * (r + r1 + r2)) / (r * r)


def exact_hertz_sjkr_curve(r1: float, r2: float, estar: float, ced: float, delta_max_eval: float, n_pts: int = 20000) -> dict[str, float]:
    """Numerical exact peak tensile force and tensile separation work using exact Acont(r)."""
    rstar = rstar_of(r1, r2)
    ds = [delta_max_eval * k / n_pts for k in range(n_pts + 1)]
    ft_vals = []
    for d in ds:
        fn_h = (4.0 / 3.0) * estar * math.sqrt(rstar) * (d ** 1.5)
        f_coh = ced * exact_sjkr_acont(r1, r2, d)
        ft_vals.append(f_coh - fn_h)  # positive = tensile
    # Find zero crossing (d_eq_exact) where ft goes from positive to negative
    f_peak = 0.0
    d_peak = 0.0
    w_sep = 0.0
    for k in range(n_pts):
        f0, f1 = ft_vals[k], ft_vals[k + 1]
        if f0 > f_peak:
            f_peak = f0
            d_peak = ds[k]
        if f1 > f_peak:
            f_peak = f1
            d_peak = ds[k + 1]
        # Trapezoidal integral of max(ft, 0)
        p0, p1 = max(f0, 0.0), max(f1, 0.0)
        if p0 > 0.0 or p1 > 0.0:
            w_sep += 0.5 * (p0 + p1) * (ds[k + 1] - ds[k])
    return {"F_pull_exact": f_peak, "delta_at_Fpull_exact": d_peak, "W_sep_exact": w_sep}


def w_sep_jkr_analytic(w: float, rstar: float, estar: float) -> float:
    return C_JKR_W * ((w ** 5) * (rstar ** 4) / (estar ** 2)) ** (1.0 / 3.0)


def rayleigh_dt(r_min: float, e_max: float, nu: float, rho: float) -> float:
    g = e_max / (2.0 * (1.0 + nu))
    return math.pi * r_min * math.sqrt(rho / g) / (0.1631 * nu + 0.8766)


def run_liggghts_case(lmp_bin: Path, spec: dict, work_dir: Path) -> dict:
    r1 = spec["R1_m"]
    r2 = spec["R2_m"]
    rstar = rstar_of(r1, r2)
    e_val = spec["E_Pa"]
    nu = spec["nu"]
    estar = estar_of(e_val, nu, e_val, nu)
    w_val = spec["W_Jm2"]
    rho = 2000.0

    if spec["mapping_mode"] == "force_matched":
        ced = ced_jkr_force_matched(w_val, estar, rstar)
    elif spec["mapping_mode"] == "work_matched":
        ced = ced_jkr_work_matched(w_val, estar, rstar)
    else:
        raise ValueError(spec["mapping_mode"])

    ana = small_overlap_analytic(rstar, estar, ced)
    d_eq = ana["d_eq"]
    d_star = ana["d_star"]

    start_state = spec["start_state"]
    if start_state == "eq_unloaded":
        d0 = d_eq
    elif start_state == "compressed_0p5dstar":
        d0 = 0.5 * d_star
    elif start_state == "compressed_2dstar":
        d0 = 2.0 * d_star
    elif start_state == "compressed_5dstar":
        d0 = 5.0 * d_star
    else:
        raise ValueError(start_state)

    # Exact Acont integral truncated at d0 (matches eq_unloaded when d0 >= d_eq, truncated when d0 < d_eq)
    exact_eval = exact_hertz_sjkr_curve(r1, r2, estar, ced, d0)

    # Choose safe timestep <= 0.1 * Rayleigh dt
    dt_ray = rayleigh_dt(min(r1, r2), e_val, nu, rho)
    dt = 0.1 * dt_ray

    # Pull steps: base 2000 steps across d0 (or scaled by vel_scale)
    # Using displacement-controlled fix move linear: push in from touch (d_touch = 1e-6*d0) -> d0 in n_push steps,
    # hold 5 steps, then pull from d0 -> -0.05*d0 in n_pull steps.
    n_push = 200
    n_pull_base = 2000
    vel_scale = spec["vel_scale"]  # 1.0 = base v, 0.5 = v/2, 0.1 = v/10
    n_pull = int(round(n_pull_base / vel_scale))
    d_pull_total = 1.05 * d0
    v_pull = d_pull_total / (n_pull * dt)
    v_push = -(d0 * (1.0 - 1e-6)) / (n_push * dt)

    rmax = max(r1, r2)
    rmin = min(r1, r2)
    box_half = 8.0 * rmax
    skin = 0.5 * rmin
    z_start = r1 + r2 - d0 * 1e-6
    cor = spec["cor"]
    normal_model = spec["normal_model"]

    extra_props = ""
    if normal_model == "hertz":
        pair_line = "pair_style gran model hertz tangential history cohesion sjkr"
    elif normal_model == "hooke/hysteresis":
        pair_line = "pair_style gran model hooke/hysteresis tangential history cohesion sjkr"
        extra_props = (
            "fix m_k2 all property/global coefficientMaxElasticStiffness peratomtypepair 2 5.0 5.0 5.0 5.0\n"
            "fix m_kc all property/global coefficientAdhesionStiffness peratomtypepair 2 0.0 0.0 0.0 0.0\n"
            "fix m_pf all property/global coefficientPlasticityDepth peratomtypepair 2 0.05 0.05 0.05 0.05\n"
        )
    else:
        raise ValueError(normal_model)

    deck = f"""units si
atom_style granular
atom_modify map array
hard_particles yes
boundary f f f
newton off
communicate single vel yes

region box block {-box_half:.12e} {box_half:.12e} {-box_half:.12e} {box_half:.12e} {-box_half:.12e} {box_half:.12e} units box
create_box 2 box

neighbor {skin:.12e} bin
neigh_modify delay 0

create_atoms 1 single 0.0 0.0 0.0 units box
create_atoms 2 single 0.0 0.0 {z_start:.17g} units box
set atom 1 diameter {2.0*r1:.17g} density {rho:.17g}
set atom 2 diameter {2.0*r2:.17g} density {rho:.17g}

group g1 id 1
group g2 id 2

fix m1 all property/global youngsModulus peratomtype {e_val:.12e} {e_val:.12e}
fix m2 all property/global poissonsRatio peratomtype {nu:.12g} {nu:.12g}
fix m3 all property/global coefficientRestitution peratomtypepair 2 {cor:.12g} {cor:.12g} {cor:.12g} {cor:.12g}
fix m4 all property/global coefficientFriction peratomtypepair 2 0.5 0.5 0.5 0.5
fix m5 all property/global characteristicVelocity scalar 1.0
fix m6 all property/global cohesionEnergyDensity peratomtypepair 2 {ced:.17g} {ced:.17g} {ced:.17g} {ced:.17g}
{extra_props}{pair_line}
pair_coeff * *

timestep {dt:.17g}
thermo 1000000
thermo_style custom step atoms

fix hold1 g1 move linear 0.0 0.0 0.0

# Phase 1: push to pre-compression overlap d0
fix push2 g2 move linear 0.0 0.0 {v_push:.17g}
run {n_push}
unfix push2

# Phase 2: brief zero-velocity hold (5 steps)
fix hold2 g2 move linear 0.0 0.0 0.0
run 5
unfix hold2

# Phase 3: displacement-controlled pull at +v_pull
variable st equal step
variable z2 equal z[2]
variable fz2 equal fz[2]
fix pull2 g2 move linear 0.0 0.0 {v_pull:.17g}
fix rec all print 1 "${{st}} ${{z2}} ${{fz2}}" file pull_curve.txt screen no title "step z2 fz2"
run {n_pull}
"""
    case_dir = work_dir / spec["case_id"]
    case_dir.mkdir(parents=True, exist_ok=True)
    (case_dir / "in.peel").write_text(deck, encoding="ascii")

    res = subprocess.run(
        [str(lmp_bin), "-in", "in.peel", "-log", "log.lammps", "-screen", "screen.log"],
        cwd=case_dir,
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"LIGGGHTS failed on {spec['case_id']} rc={res.returncode}\n{(case_dir/'screen.log').read_text(errors='replace')[-1000:]}")

    # Parse pull_curve.txt
    pts = []
    for ln in (case_dir / "pull_curve.txt").read_text(encoding="ascii").splitlines()[1:]:
        parts = ln.split()
        if len(parts) != 3:
            continue
        step = int(parts[0])
        z2 = float(parts[1])
        fz2 = float(parts[2])
        delta = (r1 + r2) - z2
        ft = -fz2  # tensile force pulling sphere 2 back toward sphere 1 (positive = attractive/tensile)
        pts.append((step, z2, delta, ft))

    assert len(pts) >= n_pull, f"short curve on {spec['case_id']}: {len(pts)}"

    # Find peak tensile force and integrate tensile area W_sep_dem = int max(ft, 0) dz
    f_pull_dem = 0.0
    delta_at_fpull = 0.0
    w_sep_dem = 0.0
    for k, (_, z2, delta, ft) in enumerate(pts):
        if ft > f_pull_dem:
            f_pull_dem = ft
            delta_at_fpull = delta
        if k > 0:
            dz = z2 - pts[k - 1][1]
            p0 = max(pts[k - 1][3], 0.0)
            p1 = max(ft, 0.0)
            if p0 > 0.0 or p1 > 0.0:
                w_sep_dem += 0.5 * (p0 + p1) * dz

    f_jkr = 1.5 * math.pi * rstar * w_val
    w_jkr = w_sep_jkr_analytic(w_val, rstar, estar)

    return {
        "case_id": spec["case_id"],
        "pair_label": spec["pair_label"],
        "R1_m": r1,
        "R2_m": r2,
        "Rstar_m": rstar,
        "Estar_Pa": estar,
        "W_Jm2": w_val,
        "W_label": spec["W_label"],
        "CED_Jm3": ced,
        "normal_model": normal_model,
        "cor": cor,
        "mapping_mode": spec["mapping_mode"],
        "start_state": start_state,
        "precomp_overlap_m": d0,
        "d_eq_over_Rstar": d_eq / rstar,
        "velocity_mps": v_pull,
        "vel_scale": vel_scale,
        "F_pull_dem_N": f_pull_dem,
        "delta_at_Fpull_m": delta_at_fpull,
        "F_pull_analytic_N": ana["F_pull"],
        "F_pull_exact_Acont_N": exact_eval["F_pull_exact"],
        "F_jkr_1p5piRW_N": f_jkr,
        "F_ratio_jkr": f_pull_dem / f_jkr,
        "F_ratio_exact_Acont": f_pull_dem / exact_eval["F_pull_exact"] if exact_eval["F_pull_exact"] > 0 else float("nan"),
        "W_sep_dem_J": w_sep_dem,
        "W_sep_exact_Acont_J": exact_eval["W_sep_exact"],
        "W_sep_jkr_J": w_jkr,
        "W_sep_ratio": w_sep_dem / w_jkr,
        "W_ratio_exact_Acont": w_sep_dem / exact_eval["W_sep_exact"] if exact_eval["W_sep_exact"] > 0 else float("nan"),
    }


def build_specs() -> list[dict]:
    specs = []
    def add(cid, plab, r1_um, r2_um, e_gpa, w, wlab, nmod="hertz", mmode="force_matched", sstate="eq_unloaded", cor=0.9999, vscale=1.0):
        specs.append({
            "case_id": cid, "pair_label": plab,
            "R1_m": r1_um * 1e-6, "R2_m": r2_um * 1e-6,
            "E_Pa": e_gpa * 1e9, "nu": 0.30,
            "W_Jm2": w, "W_label": wlab,
            "normal_model": nmod, "mapping_mode": mmode,
            "start_state": sstate, "cor": cor, "vel_scale": vscale,
        })

    # Block 1: Size & pair sweep (E = 20 GPa, force_matched, eq_unloaded, hertz)
    for r_um in (0.03, 0.10, 0.30, 1.00):
        add(f"B1_CC_R{str(r_um).replace('.','p')}_E20_W332", "C-C", r_um, r_um, 20.0, 0.332, "DFT_CC_2body")
    add("B1_CC_R0p10_E20_W370", "C-C", 0.10, 0.10, 20.0, 0.370, "EXP_CC_Wang2015")
    add("B1_AgC_R0p03_0p10_E20_W493", "Ag-C", 0.03, 0.10, 20.0, 0.493, "DFT_AgC_graphite3L")
    add("B1_AgC_R0p10_0p30_E20_W493", "Ag-C", 0.10, 0.30, 20.0, 0.493, "DFT_AgC_graphite3L")
    add("B1_AgC_R0p03_0p10_E20_W449", "Ag-C", 0.03, 0.10, 20.0, 0.449, "DFT_AgC_graphene_endpoint_fail_k_unverified")

    # Block 2: Softened E = 2 GPa (10x softer, force_matched, eq_unloaded)
    for r_um in (0.03, 0.10, 1.00):
        add(f"B2_CC_R{str(r_um).replace('.','p')}_E2_W332", "C-C", r_um, r_um, 2.0, 0.332, "DFT_CC_2body")
    add("B2_AgC_R0p03_0p10_E2_W493", "Ag-C", 0.03, 0.10, 2.0, 0.493, "DFT_AgC_graphite3L")

    # Block 3: work_matched (CED_W) verification
    add("B3_CC_R0p10_E20_W332_workmatch", "C-C", 0.10, 0.10, 20.0, 0.332, "DFT_CC_2body", mmode="work_matched")
    add("B3_CC_R0p10_E2_W332_workmatch", "C-C", 0.10, 0.10, 2.0, 0.332, "DFT_CC_2body", mmode="work_matched")
    add("B3_AgC_R0p03_0p10_E20_W493_workmatch", "Ag-C", 0.03, 0.10, 20.0, 0.493, "DFT_AgC_graphite3L", mmode="work_matched")

    # Block 4: Pre-compression start_state sweep on hertz + sjkr
    add("B4_CC_R0p10_E20_W332_0p5dstar", "C-C", 0.10, 0.10, 20.0, 0.332, "DFT_CC_2body", sstate="compressed_0p5dstar")
    add("B4_CC_R0p10_E20_W332_2dstar", "C-C", 0.10, 0.10, 20.0, 0.332, "DFT_CC_2body", sstate="compressed_2dstar")
    add("B4_CC_R0p10_E20_W332_5dstar", "C-C", 0.10, 0.10, 20.0, 0.332, "DFT_CC_2body", sstate="compressed_5dstar")

    # Block 5: Velocity halving (v vs v/2) with low damping (cor=0.9999) and finite damping (cor=0.5)
    add("B5_CC_R0p10_E20_W332_v0p5_cor9999", "C-C", 0.10, 0.10, 20.0, 0.332, "DFT_CC_2body", cor=0.9999, vscale=0.5)
    add("B5_CC_R0p10_E20_W332_v1_cor0p5", "C-C", 0.10, 0.10, 20.0, 0.332, "DFT_CC_2body", cor=0.5, vscale=1.0)
    add("B5_CC_R0p10_E20_W332_v0p5_cor0p5", "C-C", 0.10, 0.10, 20.0, 0.332, "DFT_CC_2body", cor=0.5, vscale=0.5)
    add("B5_CC_R0p10_E20_W332_v0p1_cor0p5", "C-C", 0.10, 0.10, 20.0, 0.332, "DFT_CC_2body", cor=0.5, vscale=0.1)

    # Block 6: hooke/hysteresis + sjkr pre-compression dependence
    add("B6_HYS_CC_R0p10_E20_W332_eq", "C-C", 0.10, 0.10, 20.0, 0.332, "DFT_CC_2body", nmod="hooke/hysteresis", sstate="eq_unloaded")
    add("B6_HYS_CC_R0p10_E20_W332_2dstar", "C-C", 0.10, 0.10, 20.0, 0.332, "DFT_CC_2body", nmod="hooke/hysteresis", sstate="compressed_2dstar")
    add("B6_HYS_CC_R0p10_E20_W332_5dstar", "C-C", 0.10, 0.10, 20.0, 0.332, "DFT_CC_2body", nmod="hooke/hysteresis", sstate="compressed_5dstar")
    add("B6_HYS_CC_R0p10_E20_W332_2dstar_v0p5", "C-C", 0.10, 0.10, 20.0, 0.332, "DFT_CC_2body", nmod="hooke/hysteresis", sstate="compressed_2dstar", vscale=0.5)
    return specs


def build_ced_table() -> list[dict]:
    rows = []
    pairs = [
        ("C-C", 0.03, 0.03), ("C-C", 0.10, 0.10), ("C-C", 0.30, 0.30), ("C-C", 1.00, 1.00),
        ("Ag-C", 0.03, 0.10), ("Ag-C", 0.10, 0.30),
    ]
    w_map = {
        "C-C": [(0.332, "DFT_CC_2body"), (0.370, "EXP_CC_Wang2015")],
        "Ag-C": [(0.493, "DFT_AgC_graphite3L"), (0.449, "DFT_AgC_graphene_endpoint_fail_k_unverified")],
    }
    for plab, r1_um, r2_um in pairs:
        r1, r2 = r1_um * 1e-6, r2_um * 1e-6
        rstar = rstar_of(r1, r2)
        for e_gpa in (20.0, 2.0):
            estar = estar_of(e_gpa * 1e9, 0.30, e_gpa * 1e9, 0.30)
            for w_val, wlab in w_map[plab]:
                ced_f = ced_jkr_force_matched(w_val, estar, rstar)
                ced_w = ced_jkr_work_matched(w_val, estar, rstar)
                ana_f = small_overlap_analytic(rstar, estar, ced_f)
                rows.append({
                    "pair": plab, "R1_um": r1_um, "R2_um": r2_um, "Rstar_um": rstar * 1e6,
                    "E_GPa": e_gpa, "Estar_GPa": estar * 1e-9, "W_Jm2": w_val, "W_label": wlab,
                    "F_jkr_nN": 1.5 * math.pi * rstar * w_val * 1e9,
                    "W_sep_jkr_aJ": w_sep_jkr_analytic(w_val, rstar, estar) * 1e18,
                    "CED_JKR_force_matched_Jm3": ced_f,
                    "CED_JKR_work_matched_Jm3": ced_w,
                    "d_eq_force_matched_nm": ana_f["d_eq"] * 1e9,
                    "d_eq_over_Rstar": ana_f["d_eq"] / rstar,
                })
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--lmp", type=Path, required=True, help="Path to serial LIGGGHTS executable (e.g. lmp_serial)")
    ap.add_argument("--out-dir", type=Path, required=True, help="Output directory for CSV/JSON results")
    args = ap.parse_args()

    lmp_bin = args.lmp.resolve(strict=True)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    specs = build_specs()

    results = []
    with tempfile.TemporaryDirectory(prefix="carbon_peel_b1_") as td:
        work = Path(td)
        for spec in specs:
            r = run_liggghts_case(lmp_bin, spec, work)
            results.append(r)
            print(
                f"{r['case_id']:40s} | F_dem/F_jkr={r['F_ratio_jkr']:.4f} (ex={r['F_ratio_exact_Acont']:.4f}) "
                f"| W_dem/W_jkr={r['W_sep_ratio']:.4f} (ex={r['W_ratio_exact_Acont']:.4f})"
            )

    csv_path = args.out_dir / "stepB1_twosphere_results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(results)

    ced_rows = build_ced_table()
    ced_path = args.out_dir / "stepB1_ced_jkr_table.csv"
    with ced_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ced_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(ced_rows)

    summary = {
        "constants": {
            "C_JKR_W": C_JKR_W,
            "C_SJKR_W_FORCE_MATCHED": C_SJKR_W_FORCE_MATCHED,
            "THEORY_W_RATIO_FORCE_MATCHED": THEORY_W_RATIO_FORCE_MATCHED,
            "THEORY_F_RATIO_WORK_MATCHED": THEORY_F_RATIO_WORK_MATCHED,
        },
        "case_count": len(results),
        "ced_table_rows": len(ced_rows),
    }
    (args.out_dir / "stepB1_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"DONE: {len(results)} cases -> {csv_path}")


if __name__ == "__main__":
    main()
