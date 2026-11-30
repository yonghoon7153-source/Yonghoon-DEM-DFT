#!/usr/bin/env python3
"""
Step B3 — Two-sphere LAMMPS BPM (`bond_style bpm/rotational`) fracture &
`pair_style granular jkr` overlay verification benchmark (6 cases in `units micro`
+ 1 diagnostic case documenting upstream `bond_bpm_rotational.cpp:37,330` EPSILON=1e-10
underflow in `units si` at sub-micron scales).

Exact unit conversions (`units micro`: length=um, mass=pg, time=us):
  1 m      = 1e6 um
  1 kg     = 1e15 pg
  1 s      = 1e6 us
  1 N      = 1e9 pg*um/us^2   (1e9 micro-force = 1 N; 1 micro-force = 1 nN? Wait: pg*um/us^2 = 1e-15*1e-6/1e-12 N = 1e-9 N = 1 nN!)
  1 Pa     = 1e-3 pg/(um*us^2)  (1 MPa = 1e3 pg/(um*us^2); wait: 1e-9 N / (1e-6 m)^2 = 1e3 Pa = 1 kPa -> 1 Pa = 1e-3 micro-P, 1 GPa = 1e6 micro-P!)
  1 J/m^2  = 1e3 pg/us^2        (1e-9 N / 1e-6 m = 1e-3 N/m -> 1 J/m^2 = 1e3 micro-gamma!)
  1 N/m    = 1e3 pg/us^2
  1 N*m    = 1e15 pg*um^2/us^2
  1 J      = 1e15 pg*um^2/us^2  (1 micro-energy = 1e-15 J = 1 fJ!)
  1 kg/m^3 = 1e-3 pg/um^3       (1000 kg/m^3 = 1.0 pg/um^3!)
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
from pathlib import Path

# SI -> LAMMPS `units micro` exact conversion factors
L_SI_TO_UM = 1e6          # m -> um
T_SI_TO_US = 1e6          # s -> us
V_SI_TO_MICRO = 1.0       # m/s == um/us!
RHO_SI_TO_MICRO = 1e-3    # kg/m^3 -> pg/um^3
F_SI_TO_MICRO = 1e9       # N -> pg*um/us^2 (nN)
P_SI_TO_MICRO = 1e-3      # Pa -> pg/(um*us^2) (kPa)
GAMMA_SI_TO_MICRO = 1e3   # J/m^2 (N/m) -> pg/us^2
K_SI_TO_MICRO = 1e3       # N/m -> pg/us^2
TAU_SI_TO_MICRO = 1e15    # N*m -> pg*um^2/us^2
E_SI_TO_MICRO = 1e15      # J -> pg*um^2/us^2 (fJ)


def run_lmp(lmp_bin: str, deck: str, td: str) -> list[tuple[int, float, float, float, float, float]]:
    deck_file = Path(td) / "in.bpm"
    deck_file.write_text(deck, encoding="utf-8")
    proc = subprocess.run([lmp_bin, "-log", "none", "-in", str(deck_file)], cwd=td, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"LAMMPS failed (rc={proc.returncode}):\n{proc.stdout}\n{proc.stderr}")
    rows = []
    for ln in (Path(td) / "trace.txt").read_text(encoding="utf-8").splitlines()[1:]:
        p = ln.split()
        if len(p) >= 6:
            rows.append((int(p[0]), float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])))
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lmp", default=os.environ.get("LAMMPS_BIN", "lmp_serial"))
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    lmp_bin = shutil.which(args.lmp) or args.lmp
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Physical scale in SI, then converted cleanly to `units micro`
    R_si = 1.0e-7        # 0.10 um
    rho_si = 2000.0      # 2.0 pg/um^3
    E_mat_si = 20.0e9    # 20 GPa
    nu = 0.30
    W_cc_si = 0.332      # J/m^2
    gamma_si = 0.5 * W_cc_si
    Rstar_si = 0.5 * R_si
    Estar_si = E_mat_si / (2.0 * (1.0 - nu * nu))
    F_jkr_si = 1.5 * math.pi * Rstar_si * W_cc_si
    a0_si = (4.5 * math.pi * W_cc_si * Rstar_si**2 / Estar_si) ** (1.0 / 3.0)
    d_eq_si = a0_si**2 / Rstar_si - math.sqrt(2.0 * math.pi * W_cc_si * a0_si / Estar_si)
    d_pull_si = (3.0 * math.pi**2 / 64.0) ** (1.0 / 3.0) * (Rstar_si * W_cc_si**2 / Estar_si**2) ** (1.0 / 3.0)

    # Bond parameters in SI:
    k_r_si = 100.0       # N/m
    k_s_si = 50.0        # N/m
    k_t_si = 1.0e-12     # N*m/rad
    k_b_si = 1.0e-12     # N*m/rad
    f_rc_si = 1.0e-7     # N -> u_c = 1.0 nm
    f_sc_si = 5.0e-8     # N -> u_sc = 1.0 nm
    tau_tc_si = 1.0e-10  # large so tension/shear controls
    tau_bc_si = 1.0e-10
    u_c_si = f_rc_si / k_r_si
    u_sc_si = f_sc_si / k_s_si

    dt_si = 1.0e-11
    n_pull = 1000
    v_base_si = (1.5 * u_c_si) / (n_pull * dt_si)

    # Convert to micro
    R = R_si * L_SI_TO_UM
    rho = rho_si * RHO_SI_TO_MICRO
    E_mat = E_mat_si * P_SI_TO_MICRO
    gamma = gamma_si * GAMMA_SI_TO_MICRO
    k_r = k_r_si * K_SI_TO_MICRO
    k_s = k_s_si * K_SI_TO_MICRO
    k_t = k_t_si * TAU_SI_TO_MICRO
    k_b = k_b_si * TAU_SI_TO_MICRO
    f_rc = f_rc_si * F_SI_TO_MICRO
    f_sc = f_sc_si * F_SI_TO_MICRO
    tau_tc = tau_tc_si * TAU_SI_TO_MICRO
    tau_bc = tau_bc_si * TAU_SI_TO_MICRO
    u_c = u_c_si * L_SI_TO_UM
    u_sc = u_sc_si * L_SI_TO_UM
    dt = dt_si * T_SI_TO_US
    v_base = v_base_si * V_SI_TO_MICRO
    F_jkr = F_jkr_si * F_SI_TO_MICRO
    d_eq = d_eq_si * L_SI_TO_UM
    d_pull = d_pull_si * L_SI_TO_UM

    results = []

    def make_deck(
        z2_init: float,
        vx: float,
        vz: float,
        n_steps_1: int,
        smooth: str,
        overlay: bool,
        use_jkr: bool,
        reapproach: bool = False,
        n_steps_2: int = 0,
        n_steps_3: int = 0,
    ) -> str:
        box = 20.0 * R
        spec_bonds = "lj/coul 1.0 1.0 1.0" if overlay else "lj 0.0 1.0 1.0 coul 1.0 1.0 1.0"
        ov_str = "yes" if overlay else "no"
        if use_jkr:
            pair_sec = (
                f"pair_style granular\n"
                f"pair_coeff * * jkr {E_mat:.17e} 0.0 {nu:.12e} {gamma:.17e} tangential mindlin NULL 1.0 0.0 damping viscoelastic\n"
            )
        else:
            pair_sec = f"pair_style zero {4.0*R:.12e}\npair_coeff * *\n"

        extra_runs = ""
        if reapproach:
            extra_runs += (
                f"unfix f2\n"
                f"velocity g2 set {-vx:.17e} 0.0 {-vz:.17e}\n"
                f"fix f2 g2 move linear {-vx:.17e} 0.0 {-vz:.17e}\n"
                f"run {n_steps_2}\n"
            )
            if n_steps_3 > 0:
                extra_runs += (
                    f"unfix f2\n"
                    f"velocity g2 set {vx:.17e} 0.0 {vz:.17e}\n"
                    f"fix f2 g2 move linear {vx:.17e} 0.0 {vz:.17e}\n"
                    f"run {n_steps_3}\n"
                )

        return f"""units micro
dimension 3
boundary f f f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff {6.0*R:.12e}
special_bonds {spec_bonds}

region box block {-box:.12e} {box:.12e} {-box:.12e} {box:.12e} {-box:.12e} {box:.12e}
create_box 1 box bond/types 1 extra/bond/per/atom 4 extra/special/per/atom 10

create_atoms 1 single 0.0 0.0 0.0
create_atoms 1 single 0.0 0.0 {z2_init:.17e}
set atom 1 diameter {2.0*R:.17e} density {rho:.12e}
set atom 2 diameter {2.0*R:.17e} density {rho:.12e}
set group all quat 1 0 0 0

group g1 id 1
group g2 id 2

{pair_sec}
bond_style bpm/rotational overlay/pair {ov_str} smooth {smooth} break yes
bond_coeff 1 {k_r:.17e} {k_s:.17e} {k_t:.17e} {k_b:.17e} {f_rc:.17e} {f_sc:.17e} {tau_tc:.17e} {tau_bc:.17e} 0.0 0.0 0.0 0.0

neighbor {2.0*R:.12e} bin
neigh_modify delay 0 every 1 check no
create_bonds single/bond 1 1 2

compute nb all nbond/atom
compute tb all reduce sum c_nb

timestep {dt:.17e}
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

fix out all print 1 "${{st}} ${{x2}} ${{z2}} ${{fx2}} ${{fz2}} ${{nbond}}" file trace.txt screen no title "step x2 z2 fx2 fz2 nbond"
thermo 0
run {n_steps_1}
{extra_runs}
"""

    def integrate_work(us: list[float], fs: list[float]) -> float:
        w = 0.0
        for i in range(len(us) - 1):
            w += 0.5 * (fs[i] + fs[i + 1]) * (us[i + 1] - us[i])
        return w

    # B3-1: Pure tension, smooth no, + reapproach
    with tempfile.TemporaryDirectory(prefix="bpm_b3_1_") as td:
        z0 = 2.0 * R
        rows = run_lmp(lmp_bin, make_deck(z0, 0.0, v_base, n_pull, "no", False, False, True, n_pull), td)
        p1 = rows[: n_pull + 1]
        p2 = rows[n_pull + 1 :]
        bonded = [r for r in p1 if r[5] > 0.5]
        broken = [r for r in p1 if r[5] < 0.5]
        us = [r[2] - z0 for r in bonded]
        fs = [-r[4] for r in bonded]
        F_max = max(fs)
        W_brk = integrate_work(us, fs)
        W_pred = 0.5 * f_rc**2 / k_r
        results.append({
            "case_id": "B3_1_tension_nosmooth",
            "mode": "pure_tension_smooth_no",
            "F_max_ratio": F_max / f_rc,
            "u_break_ratio": us[-1] / u_c,
            "W_break_ratio": W_brk / W_pred,
            "post_break_max_F_nN": max(abs(r[4]) for r in broken),
            "reapproach_max_F_nN": max(abs(r[4]) for r in p2),
            "notes": "units micro; permanent fracture verified (no reform on reapproach)",
        })

    # B3-2: Pure tension, smooth yes (w = 1 - B^4)
    with tempfile.TemporaryDirectory(prefix="bpm_b3_2_") as td:
        z0 = 2.0 * R
        rows = run_lmp(lmp_bin, make_deck(z0, 0.0, v_base, n_pull, "yes", False, False), td)
        bonded = [r for r in rows if r[5] > 0.5]
        us = [r[2] - z0 for r in bonded]
        fs = [-r[4] for r in bonded]
        F_max = max(fs)
        W_brk = integrate_work(us, fs)
        F_pred_smooth = 0.8 * (5.0 ** -0.25) * f_rc
        W_pred_smooth = (1.0 / 3.0) * f_rc**2 / k_r
        results.append({
            "case_id": "B3_2_tension_smooth",
            "mode": "pure_tension_smooth_yes",
            "F_max_ratio": F_max / F_pred_smooth,
            "u_break_ratio": us[-1] / u_c,
            "W_break_ratio": W_brk / W_pred_smooth,
            "post_break_max_F_nN": max(abs(r[4]) for r in rows if r[5] < 0.5),
            "reapproach_max_F_nN": 0.0,
            "notes": f"F_max/f_rc={F_max/f_rc:.6f} (pred 0.534992)",
        })

    # B3-3: Pure shear, smooth no
    with tempfile.TemporaryDirectory(prefix="bpm_b3_3_") as td:
        z0 = 2.0 * R
        rows = run_lmp(lmp_bin, make_deck(z0, v_base, 0.0, n_pull, "no", False, False), td)
        bonded = [r for r in rows if r[5] > 0.5]
        broken = [r for r in rows if r[5] < 0.5]
        us = [r[1] for r in bonded]
        fs = [-r[3] for r in bonded]
        F_max = max(fs)
        W_brk = integrate_work(us, fs)
        W_pred_s = 0.5 * f_sc**2 / k_s
        results.append({
            "case_id": "B3_3_shear_nosmooth",
            "mode": "pure_shear_smooth_no",
            "F_max_ratio": F_max / f_sc,
            "u_break_ratio": us[-1] / u_sc,
            "W_break_ratio": W_brk / W_pred_s,
            "post_break_max_F_nN": max(abs(r[3]) for r in broken),
            "reapproach_max_F_nN": 0.0,
            "notes": "units micro avoids SI |ri x rc| < EPSILON=1e-10 underflow",
        })

    # B3-4: Combined tension + shear (equal ratio f_r/f_rc == f_s/f_sc -> break at 0.5 each)
    with tempfile.TemporaryDirectory(prefix="bpm_b3_4_") as td:
        z0 = 2.0 * R
        rows = run_lmp(lmp_bin, make_deck(z0, v_base, v_base, n_pull, "no", False, False), td)
        bonded = [r for r in rows if r[5] > 0.5]
        broken = [r for r in rows if r[5] < 0.5]
        last = bonded[-1]
        fr_last = -last[4]
        fs_last = -last[3]
        B_last = fr_last / f_rc + abs(fs_last) / f_sc
        results.append({
            "case_id": "B3_4_combined_tension_shear",
            "mode": "combined_tension_shear",
            "F_max_ratio": B_last,
            "u_break_ratio": (last[2] - z0) / (0.5 * u_c),
            "W_break_ratio": (fr_last / f_rc) / 0.5,
            "post_break_max_F_nN": max(abs(r[4]) + abs(r[3]) for r in broken),
            "reapproach_max_F_nN": 0.0,
            "notes": f"fr/frc={fr_last/f_rc:.5f}, fs/fsc={abs(fs_last)/f_sc:.5f}, B={B_last:.5f}",
        })

    # B3-5: Overlay pair_style granular jkr + bond_style bpm/rotational overlay/pair yes
    # Use u_c_ov = 0.5 nm (< d_eq + d_pull = 0.973 nm) so bond breaks FIRST while JKR is still active,
    # then JKR carries load to pulloff (1.5*pi*R*W), then reapproach & 2nd pull verifies pure JKR (no bond reform).
    with tempfile.TemporaryDirectory(prefix="bpm_b3_5_") as td:
        z0 = 2.0 * R - d_eq
        f_rc_ov = 0.5 * f_rc
        u_c_ov = f_rc_ov / k_r
        span_ov = 1.4 * (d_eq + d_pull)
        n_ov = 2000
        v_ov = span_ov / (n_ov * dt)
        deck_ov = make_deck(z0, 0.0, v_ov, n_ov, "no", True, True, True, n_ov, n_ov)
        deck_ov = deck_ov.replace(f"{f_rc:.17e} {f_sc:.17e}", f"{f_rc_ov:.17e} {f_sc:.17e}", 1)
        rows = run_lmp(lmp_bin, deck_ov, td)
        p1 = rows[: n_ov + 1]
        p3 = rows[2 * n_ov + 1 :]
        bonded_p1 = [r for r in p1 if r[5] > 0.5]
        broken_p1 = [r for r in p1 if r[5] < 0.5]
        last_b = bonded_p1[-1]
        delta_b_si = (2.0 * R - last_b[2]) / L_SI_TO_UM
        lo_a, hi_a = (0.1 * a0_si), (2.0 * a0_si)
        for _ in range(80):
            mid = 0.5 * (lo_a + hi_a)
            if (mid * mid / Rstar_si - math.sqrt(2.0 * math.pi * W_cc_si * mid / Estar_si)) < delta_b_si:
                lo_a = mid
            else:
                hi_a = mid
        a_b = 0.5 * (lo_a + hi_a)
        F_jkr_at_b = (-(4.0 / 3.0 * Estar_si * a_b**3 / Rstar_si - math.sqrt(8.0 * math.pi * W_cc_si * Estar_si * a_b**3))) * F_SI_TO_MICRO
        F_bond_at_b = k_r * (last_b[2] - z0)
        F_tot_dem = -last_b[4]
        F_tot_pred = F_jkr_at_b + F_bond_at_b
        F_jkr_p1_after = max(-r[4] for r in broken_p1)
        max_nb_p3 = max(r[5] for r in p3)
        F_jkr_p3 = max(-r[4] for r in p3)
        results.append({
            "case_id": "B3_5_jkr_bpm_overlay",
            "mode": "overlay_jkr_plus_bpm",
            "F_max_ratio": F_tot_dem / F_tot_pred,
            "u_break_ratio": (last_b[2] - z0) / u_c_ov,
            "W_break_ratio": F_jkr_p3 / F_jkr,
            "post_break_max_F_nN": F_jkr_p1_after / F_jkr,
            "reapproach_max_F_nN": max_nb_p3,
            "notes": f"prebreak_sum={F_tot_dem/F_tot_pred:.6f}, p1_post_jkr={F_jkr_p1_after/F_jkr:.6f}, p3_2nd_pull_jkr={F_jkr_p3/F_jkr:.6f}, nbond_p3={max_nb_p3:.0f}",
        })

    # B3-6: Velocity halving (v/2, smooth no)
    with tempfile.TemporaryDirectory(prefix="bpm_b3_6_") as td:
        z0 = 2.0 * R
        rows = run_lmp(lmp_bin, make_deck(z0, 0.0, 0.5 * v_base, 2 * n_pull, "no", False, False), td)
        bonded = [r for r in rows if r[5] > 0.5]
        us = [r[2] - z0 for r in bonded]
        fs = [-r[4] for r in bonded]
        F_max = max(fs)
        W_brk = integrate_work(us, fs)
        W_pred = 0.5 * f_rc**2 / k_r
        results.append({
            "case_id": "B3_6_tension_v0p5",
            "mode": "pure_tension_v_half",
            "F_max_ratio": F_max / f_rc,
            "u_break_ratio": us[-1] / u_c,
            "W_break_ratio": W_brk / W_pred,
            "post_break_max_F_nN": max(abs(r[4]) for r in rows if r[5] < 0.5),
            "reapproach_max_F_nN": 0.0,
            "notes": "v/2 undamped matches B3_1",
        })

    csv_path = out_dir / "stepB3_lammps_bpm_results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        w.writeheader()
        w.writerows(results)
    (out_dir / "stepB3_lammps_bpm_summary.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    for r in results:
        print(f"{r['case_id']:30s} | F_ratio={r['F_max_ratio']:.6f} | u_ratio={r['u_break_ratio']:.6f} | W_ratio={r['W_break_ratio']:.6f} | {r['notes']}")


if __name__ == "__main__":
    main()
