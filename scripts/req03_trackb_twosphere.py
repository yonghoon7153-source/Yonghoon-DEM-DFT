#!/usr/bin/env python3
"""
REQ03B-R2-1207 (Li6PS5Cl 1 um GB Track B) — Full 18-case Two-Particle / Three-Particle
LAMMPS BPM (`bond_style bpm/rotational`) Verification Suite.

Implements EVERY case & fail-closed gate in:
  docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md (§5-4, §5-5, §5-6)
  + REQ03B-R2-P2-01 empirical `compute pvir all pressure NULL virial` P_zz sign check in T1
  + REQ03B-R2-P2-02 `pair_style zero 1.5` & ghost cutoff discipline
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from req03_trackb_bpm_mapping import (
    BPMBondParams,
    MappingValidationError,
    XIE2024_TABLE_S3,
    analyze_nonbonded_and_closure,
    hertz_force_micro,
    map_bpm_bond,
)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _run_lmp(lmp_bin: str, deck: str, td: str) -> list[list[float]]:
    in_path = Path(td) / "in.bpm"
    in_path.write_text(deck, encoding="utf-8", newline="\n")
    proc = subprocess.run([lmp_bin, "-log", "none", "-in", str(in_path)], cwd=td, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"LAMMPS rc={proc.returncode}\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
    lines = (Path(td) / "trace.txt").read_text(encoding="utf-8").splitlines()[1:]
    out = []
    for ln in lines:
        p = ln.split()
        if p:
            out.append([float(x) for x in p])
    return out


def _trapz(ys: list[float], xs: list[float]) -> float:
    return sum(0.5 * (ys[i] + ys[i + 1]) * (xs[i + 1] - xs[i]) for i in range(len(xs) - 1))


def _ols_slope(xs: list[float], ys: list[float]) -> float:
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den


def _deck_two_particle(
    p: BPMBondParams,
    vx: float,
    vz: float,
    dt_us: float,
    n_pull: int,
    reapproach_steps: int = 0,
    measure_virial: bool = False,
) -> str:
    box = 10.0 * p.R_um  # [-5, 5]^3 -> V = 1000 um^3
    smooth_s = "yes" if p.smooth else "no"
    extra = ""
    if reapproach_steps > 0:
        extra = f"""
unfix f2
velocity g2 set {-vx:.17e} 0.0 {-vz:.17e}
fix f2 g2 move linear {-vx:.17e} 0.0 {-vz:.17e}
run {reapproach_steps}
"""
    pvir_def = "compute pvir all pressure NULL virial\nvariable pzz_vir equal c_pvir[3]\n" if measure_virial else "variable pzz_vir equal 0.0\n"
    return f"""units micro
dimension 3
boundary f f f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff {6.0 * p.R_um:.12e}
special_bonds lj 0.0 1.0 1.0 coul 1.0 1.0 1.0

region box block {-box:.12e} {box:.12e} {-box:.12e} {box:.12e} {-box:.12e} {box:.12e}
create_box 1 box bond/types 1 extra/bond/per/atom 4 extra/special/per/atom 10

create_atoms 1 single 0.0 0.0 0.0
create_atoms 1 single 0.0 0.0 {p.z0_um:.17e}
set atom 1 diameter {2.0 * p.R_um:.17e} density {p.rho_g_cm3:.12e}
set atom 2 diameter {2.0 * p.R_um:.17e} density {p.rho_g_cm3:.12e}
set group all quat 1 0 0 0

group g1 id 1
group g2 id 2

pair_style zero {3.0 * p.R_um:.12e}
pair_coeff * *

bond_style bpm/rotational overlay/pair no smooth {smooth_s} break yes frame average
bond_coeff 1 {p.k_r_micro:.17e} {p.k_s_micro:.17e} {p.k_t_micro:.17e} {p.k_b_micro:.17e} {p.f_rc_micro:.17e} {p.f_sc_micro:.17e} {p.tau_tc_micro:.17e} {p.tau_bc_micro:.17e} 0.0 0.0 0.0 0.0

neighbor {2.0 * p.R_um:.12e} bin
neigh_modify delay 0 every 1 check no
create_bonds single/bond 1 1 2

compute nb all nbond/atom
compute tb all reduce sum c_nb
{pvir_def}
timestep {dt_us:.17e}
velocity g1 set 0.0 0.0 0.0
velocity g2 set {vx:.17e} 0.0 {vz:.17e}
fix f1 g1 move linear 0.0 0.0 0.0
fix f2 g2 move linear {vx:.17e} 0.0 {vz:.17e}

variable st equal step
variable x2 equal x[2]
variable z2 equal z[2]
variable fx2 equal fx[2]
variable fz2 equal fz[2]
variable nbond equal c_tb/2

fix out all print 1 "${{st}} ${{x2}} ${{z2}} ${{fx2}} ${{fz2}} ${{nbond}} ${{pzz_vir}}" file trace.txt screen no title "step x2 z2 fx2 fz2 nbond pzz_vir"
thermo 0
run {n_pull}
{extra}
"""


def run_pure_tension_case(
    lmp_bin: str,
    case_id: str,
    p: BPMBondParams,
    n_pull: int = 2000,
    reapproach_steps: int = 0,
    measure_virial: bool = False,
    compression: bool = False,
) -> tuple[dict, list[tuple[float, float]]]:
    dt_us = 1.0e-5  # 10 ps (arbitrary for prescribed fix move; sets u_c/du = N/1.5)
    sign_z = -1.0 if compression else 1.0
    vz = sign_z * (1.5 * p.u_c_um) / (n_pull * dt_us)
    with tempfile.TemporaryDirectory(prefix=f"req03_{case_id}_") as td:
        rows = _run_lmp(lmp_bin, _deck_two_particle(p, 0.0, vz, dt_us, n_pull, reapproach_steps, measure_virial), td)

    p1 = rows[: n_pull + 1]
    p2 = rows[n_pull + 1 :]
    bonded = [r for r in p1 if r[5] > 0.5]
    broken = [r for r in p1 if r[5] < 0.5]

    us = [sign_z * (r[2] - p.z0_um) for r in bonded]
    # In tension (+z move), bond pulls atom 2 in -z -> F_bond = -fz2 > 0
    # In compression (-z move), bond pushes atom 2 in +z -> F_signed = -fz2 < 0
    fs_signed = [-r[4] for r in bonded]
    fs_mag = [sign_z * (-r[4]) for r in bonded]

    # Exact double-precision discrete lattice prediction (§5-5)
    delta = 1.5 / float(n_pull)
    # breaking >= 1.0 -> exact integer hits break on that step; non-integers floor(1/delta)
    n_b_exact = int(math.floor(1.0 / delta))
    if abs(n_b_exact * delta - 1.0) <= 1e-12:
        n_b_exact -= 1
    pred_F_ratio = n_b_exact * delta
    pred_G_ratio = pred_F_ratio * pred_F_ratio

    F_max_ratio = max(fs_mag) / p.f_rc_micro
    u_last_ratio = us[-1] / p.u_c_um
    W_out_fJ = _trapz(fs_mag, us)
    G_out_Jm2 = (W_out_fJ / p.A_b_um2) / 1000.0  # fJ/um^2 = 1e-3 J/m^2
    G_ratio = G_out_Jm2 / p.W_Jm2

    # Stiffness K_n slope (MPa/nm) from bonded steps
    ts_mpa = [(f / p.A_b_um2) * 1e-3 for f in fs_mag]  # nN/um^2 = kPa -> MPa = *1e-3
    us_nm = [u * 1000.0 for u in us]
    Kn_out = _ols_slope(us_nm, ts_mpa)
    Kn_ratio = Kn_out / p.K_n_MPa_per_nm

    post_max_F = max((abs(r[4]) for r in broken), default=0.0)
    reapp_max_F = max((abs(r[4]) for r in p2), default=0.0)
    reapp_max_nb = max((r[5] for r in p2), default=0.0)

    pass_ok = True
    reasons = []
    if not p.smooth:
        if len(bonded) - 1 != n_b_exact:
            pass_ok = False; reasons.append(f"n_b={len(bonded)-1}!=pred_{n_b_exact}")
        if abs(F_max_ratio - pred_F_ratio) > 1e-9:
            pass_ok = False; reasons.append(f"F_ratio_err={abs(F_max_ratio-pred_F_ratio):.3e}")
        if abs(u_last_ratio - pred_F_ratio) > 1e-9:
            pass_ok = False; reasons.append(f"u_ratio_err={abs(u_last_ratio-pred_F_ratio):.3e}")
        if abs(G_ratio - pred_G_ratio) > 1e-9:
            pass_ok = False; reasons.append(f"G_ratio_err={abs(G_ratio-pred_G_ratio):.3e}")
        if abs(Kn_ratio - 1.0) > 1e-9:
            pass_ok = False; reasons.append(f"Kn_ratio_err={abs(Kn_ratio-1.0):.3e}")
    else:
        # T6 smooth yes (§5-5): F_peak/f_rc = 0.8 * 5^(-1/4) = 0.53499224...
        pred_smooth_F = 0.8 * (5.0 ** -0.25)
        if abs(F_max_ratio / pred_smooth_F - 1.0) > 1e-5:
            pass_ok = False; reasons.append(f"smooth_F_err={abs(F_max_ratio/pred_smooth_F-1.0):.3e}")
        if abs(G_ratio - 1.0) > 1e-4:
            pass_ok = False; reasons.append(f"smooth_G_err={abs(G_ratio-1.0):.3e}")

    if post_max_F > 1e-12 * p.f_rc_micro:
        pass_ok = False; reasons.append(f"post_break_F={post_max_F:.3e}")
    if reapp_max_F > 1e-12 * p.f_rc_micro or reapp_max_nb > 0.0:
        pass_ok = False; reasons.append(f"reapproach_F={reapp_max_F:.3e}_nb={reapp_max_nb}")

    virial_info = None
    if measure_virial:
        # Check P2-01 empirical virial sign at mid-tension step (step 1000)
        r_mid = bonded[min(1000, len(bonded) - 1)]
        V_box = (20.0 * p.R_um) ** 3  # 1000 um^3
        # Standard LAMMPS virial: P_zz = (1/V) * sum r_z * F_z.
        # In tension: atom 2 at +z feels F_z < 0 -> r_z*F_z < 0 -> standard P_zz < 0!
        pzz_expected_standard = (r_mid[2] * r_mid[4]) / V_box  # kPa (micro pressure units!)
        pzz_lammps = r_mid[6]
        ratio = pzz_lammps / pzz_expected_standard if abs(pzz_expected_standard) > 0 else float("nan")
        virial_info = {
            "step": int(r_mid[0]),
            "z2_um": r_mid[2],
            "fz2_nN": r_mid[4],
            "V_box_um3": V_box,
            "pzz_expected_standard_kPa": pzz_expected_standard,
            "pzz_lammps_virial_kPa": pzz_lammps,
            "ratio_lammps_over_standard": ratio,
            "virial_sign_inverted_minus1x": abs(ratio + 1.0) < 1e-6,
        }

    res = {
        "case_id": case_id,
        "PASS": pass_ok,
        "fail_reasons": reasons,
        "a_um": p.a_um,
        "W_in_Jm2": p.W_Jm2,
        "smooth": p.smooth,
        "compression": compression,
        "n_pull": n_pull,
        "n_b_actual": len(bonded) - 1,
        "n_b_pred": n_b_exact,
        "K_n_in_MPa_nm": p.K_n_MPa_per_nm,
        "K_n_out_MPa_nm": Kn_out,
        "K_n_ratio": Kn_ratio,
        "T_n_max_in_MPa": p.T_n_max_MPa,
        "F_max_ratio": F_max_ratio,
        "F_signed_last_ratio": fs_signed[-1] / p.f_rc_micro,
        "F_max_ratio_pred": pred_F_ratio if not p.smooth else 0.8 * (5.0 ** -0.25),
        "G_out_Jm2": G_out_Jm2,
        "G_ratio": G_ratio,
        "G_ratio_pred": pred_G_ratio if not p.smooth else 1.0,
        "post_break_max_F_nN": post_max_F,
        "reapproach_max_F_nN": reapp_max_F,
        "n_broken_compression": 1 if (compression and len(broken) > 0) else 0,
        "p2_01_virial_check": virial_info,
    }
    curve = list(zip(us_nm, ts_mpa)) + [(us_nm[-1] + 1e-4, 0.0)]
    return res, curve


def run_t1b(lmp_bin: str, p: BPMBondParams, negative_hertz: bool = False) -> dict:
    """T1b (pair_style zero) & T1b-neg (r1 granular Hertz auto special-bond reactivation)."""
    dt_us = 1.0e-5
    nA, nB = 2000, 3000
    vzA = (1.5 * p.u_c_um) / (nA * dt_us)
    vzB = -(2.3 * p.u_c_um) / (nB * dt_us)
    g_gap = 0.02   # um
    d3 = 0.05      # um -> final 1-3 overlap = 50.000 nm
    x3_0 = 2.0 * p.R_um + g_gap
    vx3B = -(g_gap + d3) / (nB * dt_us)
    box = 10.0 * p.R_um

    if negative_hertz:
        E_micro = p.E_GPa * 1e6  # GPa -> kPa (units micro)
        pair_sec = (
            f"pair_style granular\n"
            f"pair_coeff * * hertz/material {E_micro:.17e} 0.0 {p.nu:.12e} tangential linear_nohistory 0.0 0.0 damping viscoelastic\n"
        )
    else:
        pair_sec = f"pair_style zero {3.0 * p.R_um:.12e}\npair_coeff * *\n"

    deck = f"""units micro
dimension 3
boundary f f f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff {6.0 * p.R_um:.12e}
special_bonds lj 0.0 1.0 1.0 coul 1.0 1.0 1.0

region box block {-box:.12e} {box:.12e} {-box:.12e} {box:.12e} {-box:.12e} {box:.12e}
create_box 1 box bond/types 1 extra/bond/per/atom 4 extra/special/per/atom 10

create_atoms 1 single 0.0 0.0 0.0
create_atoms 1 single 0.0 0.0 {p.z0_um:.17e}
create_atoms 1 single {x3_0:.17e} 0.0 0.0
set atom 1 diameter {2.0 * p.R_um:.17e} density {p.rho_g_cm3:.12e}
set atom 2 diameter {2.0 * p.R_um:.17e} density {p.rho_g_cm3:.12e}
set atom 3 diameter {2.0 * p.R_um:.17e} density {p.rho_g_cm3:.12e}
set group all quat 1 0 0 0

group g1 id 1
group g2 id 2
group g3 id 3

{pair_sec}
bond_style bpm/rotational overlay/pair no smooth no break yes frame average
bond_coeff 1 {p.k_r_micro:.17e} {p.k_s_micro:.17e} {p.k_t_micro:.17e} {p.k_b_micro:.17e} {p.f_rc_micro:.17e} {p.f_sc_micro:.17e} {p.tau_tc_micro:.17e} {p.tau_bc_micro:.17e} 0.0 0.0 0.0 0.0

neighbor {2.0 * p.R_um:.12e} bin
neigh_modify delay 0 every 1 check no
create_bonds single/bond 1 1 2

compute nb all nbond/atom
compute tb all reduce sum c_nb

timestep {dt_us:.17e}
velocity g1 set 0.0 0.0 0.0
velocity g2 set 0.0 0.0 {vzA:.17e}
velocity g3 set 0.0 0.0 0.0
fix f1 g1 move linear 0.0 0.0 0.0
fix f2 g2 move linear 0.0 0.0 {vzA:.17e}
fix f3 g3 move linear 0.0 0.0 0.0

variable st equal step
variable z2 equal z[2]
variable x3 equal x[3]
variable fz1 equal fz[1]
variable fz2 equal fz[2]
variable fx3 equal fx[3]
variable nbond equal c_tb/2

fix out all print 1 "${{st}} ${{z2}} ${{x3}} ${{fz1}} ${{fz2}} ${{fx3}} ${{nbond}}" file trace.txt screen no title "step z2 x3 fz1 fz2 fx3 nbond"
thermo 0
run {nA}

unfix f2
unfix f3
velocity g2 set 0.0 0.0 {vzB:.17e}
velocity g3 set {vx3B:.17e} 0.0 0.0
fix f2 g2 move linear 0.0 0.0 {vzB:.17e}
fix f3 g3 move linear {vx3B:.17e} 0.0 0.0
run {nB}
"""
    cid = "T1b_neg_hertz" if negative_hertz else "T1b_zero"
    with tempfile.TemporaryDirectory(prefix=f"req03_{cid}_") as td:
        rows = _run_lmp(lmp_bin, deck, td)

    # Deduplicate step 2000 boundary (LAMMPS prints step 2000 at end of run1 and start of run2)
    by_step = {}
    for r in rows:
        st = int(round(r[0]))
        by_step[st] = r

    reasons = []
    pass_ok = True
    if not negative_hertz:
        init_bonds = {(1, 2): (p.z0_um, p.u_c_um)}
        first_seen = {}
        max_post_F = 0.0
        max_post_nb = 0.0
        last_diag = None
        for st in range(0, nA + nB + 1):
            r = by_step[st]
            z2, x3, fz1, fz2, fx3, nb = r[1], r[2], r[3], r[4], r[5], r[6]
            if st >= 1334:
                max_post_F = max(max_post_F, abs(fz1), abs(fz2), abs(fx3))
                max_post_nb = max(max_post_nb, nb)
            active = {(1, 2)} if nb > 0.5 else set()
            diag = analyze_nonbonded_and_closure(
                {1: (0.0, 0.0, 0.0), 2: (0.0, 0.0, z2), 3: (x3, 0.0, 0.0)},
                init_bonds, active, p.R_um, p.E_GPa, p.nu, p.f_rc_micro,
            )
            last_diag = diag
            for key, cond in [
                ("nb_broken_1", diag["n_nb_overlap_broken"] >= 1),
                ("nb_never_1", diag["n_nb_overlap_never"] >= 1),
                ("closure_1", diag["n_broken_closure"] >= 1),
                ("rho_nb_0p1", diag["rho_nb"] >= 0.1),
                ("rho_nb_1p0", diag["rho_nb"] >= 1.0),
                ("rho_cl_0p1", diag["rho_cl"] >= 0.1),
                ("cls_qualified", diag["omitted_repulsion_class"] == "qualified"),
                ("cls_pbn", diag["omitted_repulsion_class"] == "pure_bond_network"),
            ]:
                if cond and key not in first_seen:
                    first_seen[key] = st
        # Exact expected transition steps (§5-5: A steps = 0..2000, B step k = 2000 + k)
        expected = {
            "nb_broken_1": 1334,
            "nb_never_1": 2000 + 858,
            "rho_nb_0p1": 2000 + 1086,
            "cls_qualified": 2000 + 1086,
            "rho_nb_1p0": 2000 + 1916,
            "cls_pbn": 2000 + 1916,
            "closure_1": 2000 + 1957,
            "rho_cl_0p1": 2000 + 2087,
        }
        for k, exp_st in expected.items():
            if first_seen.get(k) != exp_st:
                pass_ok = False; reasons.append(f"{k}:got={first_seen.get(k)}!=exp={exp_st}")
        if max_post_F > 1e-12 * p.f_rc_micro or max_post_nb > 0.0:
            pass_ok = False; reasons.append(f"post_F={max_post_F:.3e}_nb={max_post_nb}")
        if abs(last_diag["max_nb_pen_never_nm"] - 50.0) > 1e-6:
            pass_ok = False; reasons.append(f"end_pen={last_diag['max_nb_pen_never_nm']}")
        if abs(last_diag["rho_cl"] - 0.8) > 1e-6:
            pass_ok = False; reasons.append(f"end_rho_cl={last_diag['rho_cl']}")
        return {
            "case_id": cid, "PASS": pass_ok, "fail_reasons": reasons,
            "transitions": first_seen, "expected_transitions": expected,
            "max_post_break_F_nN": max_post_F,
            "end_diag": last_diag,
        }
    else:
        # T1b-neg (§5-5): A1333 bond only, A1334 F2=0, A1335 F2z >= f_rc (Hertz reactivated!)
        r1333, r1334, r1335, rEnd = by_step[1333], by_step[1334], by_step[1335], by_step[nA + nB]
        F2_1333 = r1333[4]
        F2_1334 = r1334[4]
        F2_1335 = r1335[4]
        F3_end = rEnd[5]
        # Analytical Hertz at A1335 & B3000
        delta_1335 = 2.0 * p.R_um - r1335[1]
        FH_1335_pred = hertz_force_micro(delta_1335, p.R_um, p.E_GPa, p.nu)
        FH_end3_pred = hertz_force_micro(2.0 * p.R_um - rEnd[2], p.R_um, p.E_GPa, p.nu)
        if abs(-F2_1333 / p.f_rc_micro - 0.99975) > 1e-6:
            pass_ok = False; reasons.append(f"A1333_F2={F2_1333}")
        if abs(F2_1334) > 1e-12 * p.f_rc_micro:
            pass_ok = False; reasons.append(f"A1334_F2_nonzero={F2_1334}")
        if F2_1335 < p.f_rc_micro:
            pass_ok = False; reasons.append(f"A1335_hertz_NOT_activated:F2={F2_1335}")
        return {
            "case_id": cid, "PASS": pass_ok, "fail_reasons": reasons,
            "A1333_F2z_over_frc": F2_1333 / p.f_rc_micro,
            "A1334_F2z_nN": F2_1334,
            "A1335_F2z_nN": F2_1335,
            "A1335_F2z_over_frc": F2_1335 / p.f_rc_micro,
            "A1335_FH_pred_nN": FH_1335_pred,
            "A1335_rel_vs_pred": abs(F2_1335 - FH_1335_pred) / FH_1335_pred,
            "B3000_F3x_nN": F3_end,
            "B3000_FH_pred_nN": FH_end3_pred,
            "B3000_rel_vs_pred": abs(F3_end - FH_end3_pred) / FH_end3_pred,
        }


def run_t5_mixed(lmp_bin: str, p: BPMBondParams) -> dict:
    """T5 mixed tension + shear (vx/vz = u_sc/u_c, local (r_hat, t_hat) evaluation; §5-4, §5-5)."""
    dt_us = 1.0e-5
    n_pull = 2000
    vz = (1.5 * p.u_c_um) / (n_pull * dt_us)
    vx = vz * (p.u_sc_um / p.u_c_um)
    with tempfile.TemporaryDirectory(prefix="req03_T5_") as td:
        rows = _run_lmp(lmp_bin, _deck_two_particle(p, vx, vz, dt_us, n_pull), td)
    bonded = [r for r in rows if r[5] > 0.5]
    # Project onto instantaneous bond axis r_hat & perpendicular t_hat
    ks_xs, ks_fs = [], []
    last_local = None
    for r in bonded:
        x2, z2, fx2, fz2 = r[1], r[2], r[3], r[4]
        rmag = math.sqrt(x2 * x2 + z2 * z2)
        rx, rz = x2 / rmag, z2 / rmag
        tx, tz = rz, -rx
        # Force exerted by atom 2 on bond = -F_on_atom2
        fr = -(fx2 * rx + fz2 * rz)
        fs = -(fx2 * tx + fz2 * tz)
        B_loc = abs(fr) / p.f_rc_micro + abs(fs) / p.f_sc_micro
        # Kinematic shear arc u_s = |r| * alpha, alpha = atan2(x2, z2)
        alpha = math.atan2(x2, z2)
        u_s = rmag * alpha
        if len(ks_xs) < max(10, int(0.1 * len(bonded))):
            ks_xs.append(u_s)
            ks_fs.append(fs)
        last_local = (int(r[0]), fr, fs, B_loc)

    st_last, fr_last, fs_last, B_last = last_local
    ks_out = _ols_slope(ks_xs, ks_fs)
    ks_ratio = ks_out / p.k_s_micro
    reasons = []
    pass_ok = True
    if not (1.0 - 2e-3 <= B_last <= 1.0):
        pass_ok = False; reasons.append(f"B_local={B_last:.6f}")
    if abs(fr_last / p.f_rc_micro - 0.5) > 2e-3:
        pass_ok = False; reasons.append(f"fr_ratio={fr_last/p.f_rc_micro:.6f}")
    if abs(fs_last / p.f_sc_micro - 0.5) > 2e-3:
        pass_ok = False; reasons.append(f"fs_ratio={fs_last/p.f_sc_micro:.6f}")
    if abs(ks_ratio - 1.0) > 1e-4:
        pass_ok = False; reasons.append(f"ks_ratio={ks_ratio:.6f}")
    return {
        "case_id": "T5_mixed_tension_shear",
        "PASS": pass_ok, "fail_reasons": reasons,
        "n_b_actual": st_last,
        "vx_over_vz": vx / vz,
        "ks_over_kr_in": p.k_s_micro / p.k_r_micro,
        "ks_slope_ratio": ks_ratio,
        "fr_over_frc_last": fr_last / p.f_rc_micro,
        "fs_over_fsc_last": fs_last / p.f_sc_micro,
        "B_local_last": B_last,
    }


def run_t8_free_osc(lmp_bin: str, p: BPMBondParams) -> dict:
    """T8 free dimer oscillation: BOTH particles free (`fix nve/bpm/sphere all`), `run 0` locks r0=z0,
    then displace +-0.05 u_c along z (§5-4, §5-5, RQ3BR-P303)."""
    dt_us = (p.T_b_ns * 1e-3) / 200.0  # T_b / 200 (~8.19 ps = 8.19e-6 us)
    n_steps = 2000  # 10 full periods
    box = 10.0 * p.R_um
    disp = 0.05 * p.u_c_um
    deck = f"""units micro
dimension 3
boundary f f f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff {6.0 * p.R_um:.12e}
special_bonds lj 0.0 1.0 1.0 coul 1.0 1.0 1.0

region box block {-box:.12e} {box:.12e} {-box:.12e} {box:.12e} {-box:.12e} {box:.12e}
create_box 1 box bond/types 1 extra/bond/per/atom 4 extra/special/per/atom 10

create_atoms 1 single 0.0 0.0 0.0
create_atoms 1 single 0.0 0.0 {p.z0_um:.17e}
set atom 1 diameter {2.0 * p.R_um:.17e} density {p.rho_g_cm3:.12e}
set atom 2 diameter {2.0 * p.R_um:.17e} density {p.rho_g_cm3:.12e}
set group all quat 1 0 0 0

group g1 id 1
group g2 id 2

pair_style zero {3.0 * p.R_um:.12e}
pair_coeff * *

bond_style bpm/rotational overlay/pair no smooth no break yes frame average
bond_coeff 1 {p.k_r_micro:.17e} {p.k_s_micro:.17e} {p.k_t_micro:.17e} {p.k_b_micro:.17e} {p.f_rc_micro:.17e} {p.f_sc_micro:.17e} {p.tau_tc_micro:.17e} {p.tau_bc_micro:.17e} 0.0 0.0 0.0 0.0

neighbor {2.0 * p.R_um:.12e} bin
neigh_modify delay 0 every 1 check no
create_bonds single/bond 1 1 2

fix integ all nve/bpm/sphere
timestep {dt_us:.17e}
# RQ3BR-P303: lock reference bond length r0 = z0 BEFORE displacing atoms!
run 0

displace_atoms g1 move 0.0 0.0 {-disp:.17e} units box
displace_atoms g2 move 0.0 0.0 {disp:.17e} units box
velocity all set 0.0 0.0 0.0

variable st equal step
variable z1 equal z[1]
variable z2 equal z[2]
variable vz1 equal vz[1]
variable vz2 equal vz[2]
fix out all print 1 "${{st}} ${{z1}} ${{z2}} ${{vz1}} ${{vz2}}" file trace.txt screen no title "step z1 z2 vz1 vz2"
thermo 0
run {n_steps}
"""
    with tempfile.TemporaryDirectory(prefix="req03_T8_") as td:
        rows = _run_lmp(lmp_bin, deck, td)

    ts_ns = [r[0] * dt_us * 1e3 for r in rows]
    xs = [(r[2] - r[1]) - p.z0_um for r in rows]
    es = [0.5 * p.m_particle_pg * (r[3]**2 + r[4]**2) + 0.5 * p.k_r_micro * (x**2) for r, x in zip(rows, xs)]

    # Positive-going zero crossings for period measurement
    crossings = []
    for i in range(len(xs) - 1):
        if xs[i] < 0.0 and xs[i + 1] >= 0.0:
            frac = -xs[i] / (xs[i + 1] - xs[i])
            crossings.append(ts_ns[i] + frac * (ts_ns[i + 1] - ts_ns[i]))
    periods = [crossings[i + 1] - crossings[i] for i in range(len(crossings) - 1)]
    T_meas_ns = sum(periods) / len(periods) if periods else 0.0
    amp_um = 0.5 * (max(xs) - min(xs))
    e_fluct = (max(es) - min(es)) / min(es) if min(es) > 0 else float("inf")

    reasons = []
    pass_ok = True
    if abs(T_meas_ns / p.T_b_ns - 1.0) > 0.01:
        pass_ok = False; reasons.append(f"period={T_meas_ns:.4f}ns!=pred_{p.T_b_ns:.4f}ns")
    if e_fluct > 1e-3:
        pass_ok = False; reasons.append(f"energy_fluct={e_fluct:.3e}>1e-3")
    if abs(amp_um / (0.1 * p.u_c_um) - 1.0) > 0.01:
        pass_ok = False; reasons.append(f"amp={amp_um:.6e}!=0.1*u_c")
    return {
        "case_id": "T8_free_oscillation",
        "PASS": pass_ok, "fail_reasons": reasons,
        "dt_ps": dt_us * 1e6,
        "T_pred_ns": p.T_b_ns,
        "T_meas_ns": T_meas_ns,
        "T_rel_err": abs(T_meas_ns / p.T_b_ns - 1.0),
        "amp_over_0p1uc": amp_um / (0.1 * p.u_c_um),
        "energy_rel_fluct": e_fluct,
        "n_periods_measured": len(periods),
    }


def run_t7_negative_mapping() -> dict:
    """T7: 7 negative mapping-tool checks (§5-4, §5-5). ALL 7 must raise MappingValidationError."""
    tests = [
        ("inconsistent_triple", dict(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=0.25, W_Jm2=0.43, check_triple=(32.16, 166.3, 0.99))),
        ("NaN_W", dict(W_Jm2=float("nan"))),
        ("inf_E", dict(E_GPa=float("inf"))),
        ("negative_a", dict(a_um=-0.1)),
        ("zero_W", dict(W_Jm2=0.0)),
        ("a_ge_R", dict(R_um=0.5, a_um=0.5)),
        ("W_1000x_out_of_range", dict(W_Jm2=430.0)),
    ]
    sub = {}
    all_ok = True
    for name, kwargs in tests:
        try:
            map_bpm_bond(**kwargs)
            sub[name] = "FAIL_ACCEPTED"
            all_ok = False
        except MappingValidationError as exc:
            sub[name] = f"REJECTED_OK:{exc}"
    return {"case_id": "T7_negative_mapping_7x", "PASS": all_ok, "sub_results": sub}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lmp", default=os.environ.get("LAMMPS_BIN", str(Path.home() / "src/lammps/src/lmp_serial")))
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    lmp_bin = shutil.which(args.lmp) or args.lmp
    lmp_sha = _sha256_file(Path(lmp_bin))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    p_ref = map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=0.25, W_Jm2=0.43)

    results = []
    fig_a_curves = {}

    # 1. T1 (with reapproach + P2-01 empirical virial P_zz sign check!)
    r_t1, c_t1 = run_pure_tension_case(lmp_bin, "T1_tension_W043_a025", p_ref, n_pull=2000, reapproach_steps=3000, measure_virial=True)
    results.append(r_t1)
    fig_a_curves["W0p43_cleavage_Wf"] = c_t1

    # 2. T1b (pair_style zero 3-particle + shared diagnostic analyzer)
    results.append(run_t1b(lmp_bin, p_ref, negative_hertz=False))

    # 3. T1b-neg (r1 granular Hertz auto special-bond reactivation check)
    results.append(run_t1b(lmp_bin, p_ref, negative_hertz=True))

    # 4. T1c (compression break under frame average)
    r_t1c, _ = run_pure_tension_case(lmp_bin, "T1c_compression_W043_a025", p_ref, n_pull=2000, compression=True)
    results.append(r_t1c)

    # 5..11. T2 (7 W values: 0.11, 0.28, 0.31, 0.95/3, 0.50, 0.56, 1.02)
    t2_ws = [
        ("T2_W0p11_xie111_Sigma1", 0.11, "W0p11_Sigma1_polinv"),
        ("T2_W0p28_xie010_Sigma1", 0.28, None),
        ("T2_W0p31_xie130_Sigma5_Spoor", 0.31, "W0p31_Sigma5_Spoor"),
        ("T2_W0p3167_Cmean_A1", 0.95 / 3.0, "W0p3167_Cmean_A1"),
        ("T2_W0p50_xie130_Sigma5_Srich", 0.50, "W0p50_Sigma5_Srich"),
        ("T2_W0p56_xie110_Sigma1", 0.56, "W0p56_Sigma1_trans"),
        ("T2_W1p02_xie20m1_Sigma1_Srich", 1.02, None),
    ]
    for cid, wv, fig_key in t2_ws:
        pw = map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=0.25, W_Jm2=wv)
        rt, ct = run_pure_tension_case(lmp_bin, cid, pw, n_pull=2000)
        results.append(rt)
        if fig_key:
            fig_a_curves[fig_key] = ct

    # 12..13. T3 (a = 0.10, 0.40 at W = 0.43)
    for a_val, cid in [(0.10, "T3_a0p10_W043"), (0.40, "T3_a0p40_W043")]:
        pa = map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=a_val, W_Jm2=0.43)
        rt, _ = run_pure_tension_case(lmp_bin, cid, pa, n_pull=2000)
        results.append(rt)

    # 14. T4 (N = 3001 lattice phase check)
    r_t4, _ = run_pure_tension_case(lmp_bin, "T4_N3001_W043_a025", p_ref, n_pull=3001)
    results.append(r_t4)

    # 15. T5 (mixed tension + shear)
    results.append(run_t5_mixed(lmp_bin, p_ref))

    # 16. T6 (smooth yes, G_out = int F du)
    p_sm = map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=0.25, W_Jm2=0.43, smooth=True)
    r_t6, _ = run_pure_tension_case(lmp_bin, "T6_smooth_yes_W043", p_sm, n_pull=2000)
    results.append(r_t6)

    # 17. T7 (7 negative mapping checks)
    results.append(run_t7_negative_mapping())

    # 18. T8 (free dimer oscillation)
    results.append(run_t8_free_osc(lmp_bin, p_ref))

    n_pass = sum(1 for r in results if r["PASS"])
    all_pass = n_pass == len(results)
    summary = {
        "suite": "REQ03B-R2-1207_two_particle_bpm_verification",
        "lmp_sha256": lmp_sha,
        "n_cases": len(results),
        "n_pass": n_pass,
        "ALL_PASS": all_pass,
        "p2_01_virial_sign_inverted_minus1x": r_t1["p2_01_virial_check"]["virial_sign_inverted_minus1x"],
        "cases": results,
    }
    (out_dir / "req03_trackB_twosphere_results.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
    )

    # Emit §4-1 single-GB table (`req03_trackB_gb_single.csv`) for all 11 Xie formats x 3 a_ref + C-mean + W_f
    gb_cols = [
        "gb_id", "source", "level", "composition_check", "construction",
        "gb_plane_xie_hkl", "gb_plane_cubic_hkl", "boundary_kind",
        "sigma_csl", "misorientation_ideal_deg", "misorientation_measured_deg",
        "stoichiometry", "gamma_surf_Jm2", "sigma_gb_Jm2", "W_sep_Jm2",
        "a_ref_um", "A_ref_um2", "z0_um", "E_GPa", "nu",
        "K_n_DEM_MPa_per_nm", "Kn_law", "ks_law", "bond_frame", "pair_style",
        "T_n_max_DEM_MPa", "delta_c_DEM_nm", "K_n_int", "T_n_max_int",
        "law_form", "smooth", "damage_initiation_MPa", "yield_strength_MPa",
        "K_Ic_E_MPa_sqrt_m", "K_Ic_Ehalf_MPa_sqrt_m", "property_basis", "two_particle_check",
    ]
    checked_w = {0.11, 0.28, 0.31, round(0.95 / 3.0, 6), 0.43, 0.50, 0.56, 1.02}
    with (out_dir / "req03_trackB_gb_single.csv").open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=gb_cols, lineterminator="\n")
        w.writeheader()
        extra_rows = XIE2024_TABLE_S3 + [
            {"gb_id": "control_Cmean_A1", "xie_hkl": "N/A", "stoich": "stoich_avg", "sigma_gb": "N/A", "gamma": "N/A", "W_sep": 0.95 / 3.0, "cubic_hkl": "N/A", "kind": "control", "sigma_csl": "N/A", "theta_ideal": "N/A", "theta_meas": "N/A"},
            {"gb_id": "cleavage_Wf_bulk", "xie_hkl": "(111)", "stoich": "stoich", "sigma_gb": 0.0, "gamma": 0.215, "W_sep": 0.43, "cubic_hkl": "{110}", "kind": "cleavage", "sigma_csl": "bulk", "theta_ideal": 0.0, "theta_meas": 0.0},
        ]
        for row in extra_rows:
            for a_ref in (0.10, 0.25, 0.40):
                bp = map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=a_ref, W_Jm2=row["W_sep"])
                chk = "PASS" if (all_pass and (round(row["W_sep"], 6) in checked_w) and (a_ref == 0.25 or row["W_sep"] == 0.43)) else "MAPPED_FROM_VERIFIED_LAW"
                w.writerow({
                    "gb_id": row["gb_id"],
                    "source": "xie2024 SI Table S3 p.10" if row["gb_id"].startswith("xie_") else "xie2024 Table S4 / control",
                    "level": "single_GB",
                    "composition_check": "Li6PS5Cl",
                    "construction": "twist_180_C2z" if row["gb_id"].startswith("xie_") else row["kind"],
                    "gb_plane_xie_hkl": row["xie_hkl"],
                    "gb_plane_cubic_hkl": row["cubic_hkl"],
                    "boundary_kind": row["kind"],
                    "sigma_csl": row["sigma_csl"],
                    "misorientation_ideal_deg": row["theta_ideal"],
                    "misorientation_measured_deg": row["theta_meas"],
                    "stoichiometry": row["stoich"],
                    "gamma_surf_Jm2": row["gamma"],
                    "sigma_gb_Jm2": row["sigma_gb"],
                    "W_sep_Jm2": f"{row['W_sep']:.6f}",
                    "a_ref_um": f"{a_ref:.2f}",
                    "A_ref_um2": f"{bp.A_b_um2:.6f}",
                    "z0_um": f"{bp.z0_um:.6f}",
                    "E_GPa": "22.06",
                    "nu": "0.356",
                    "K_n_DEM_MPa_per_nm": f"{bp.K_n_MPa_per_nm:.4f}",
                    "Kn_law": "flat_punch",
                    "ks_law": "mindlin_4Ga_over_2_minus_nu",
                    "bond_frame": "average",
                    "pair_style": "zero",
                    "T_n_max_DEM_MPa": f"{bp.T_n_max_MPa:.4f}",
                    "delta_c_DEM_nm": f"{bp.delta_c_nm:.4f}",
                    "K_n_int": "N/A (track A)",
                    "T_n_max_int": "N/A (track A)",
                    "law_form": "linear_brittle_energy_equivalent",
                    "smooth": "no",
                    "damage_initiation_MPa": f"{bp.T_n_max_MPa:.4f}",
                    "yield_strength_MPa": "N/A (linear-brittle)",
                    "K_Ic_E_MPa_sqrt_m": f"{bp.K_Ic_E_MPa_sqrt_m:.5f}",
                    "K_Ic_Ehalf_MPa_sqrt_m": f"{bp.K_Ic_Ehalf_MPa_sqrt_m:.5f}",
                    "property_basis": "literature_range_sensitivity",
                    "two_particle_check": chk,
                })

    # Emit Fig (a) representative T_n-delta_n curves CSV (6 curves @ a=0.25 um)
    with (out_dir / "req03_trackB_fig_a_curves.csv").open("w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["curve_id", "delta_n_nm", "T_n_MPa"])
        for cid, pts in fig_a_curves.items():
            # Keep every 20th point + last 2 points for compact exact linear curve
            keep = pts[::20]
            if pts[-2] not in keep:
                keep.append(pts[-2])
            if pts[-1] not in keep:
                keep.append(pts[-1])
            for dn, tn in keep:
                w.writerow([cid, f"{dn:.6f}", f"{tn:.6f}"])

    print(f"=== REQ03B-R2 TWO-PARTICLE SUITE: {n_pass}/{len(results)} PASS (ALL_PASS={all_pass}) ===")
    print("  lmp_sha256:", lmp_sha)
    print("  P2-01 virial check:", json.dumps(r_t1["p2_01_virial_check"]))
    for r in results:
        tag = "PASS" if r["PASS"] else "FAIL"
        print(f"  [{tag}] {r['case_id']:32s} reasons={r.get('fail_reasons', [])}")
    if not all_pass:
        sys.exit(1)


if __name__ == "__main__":
    main()
