#!/usr/bin/env python3
"""
Stage 8 B1 — Mixed-Mode (45 deg) & Mode II Pure Shear Peel (Wad Follow-Up Standalone):
  Implements BOTH pre-execution P1 locks from AGY adversarial design review:
    Lock 1 (Dilatancy control & decomposition):
      - 45-deg mixed-mode (PRIMARY CZM metric): top grip moves at (v*cos45, 0, v*sin45), naturally
        relieving dilatancy and achieving complete detachment (|F_tot| -> 0, truncated=False).
      - Mode II free-z (PRIMARY pure-shear metric): top grip integrated via
        `fix rigid/nve single force 1 off off on torque 1 off off off` with v_x = v_pull, v_y = 0,
        allowing rigid z-dilation Delta_z(u_x) at P_zz = 0 (zero artificial normal clamping).
      - Mode II const-z (DIAGNOSTIC control): fixed z-height shear recording induced normal stress
        sigma_zz(u_x) and friction-subtracted tau_eff = tau - mu * max(0, sigma_zz) to expose
        the dilatancy-clamping artifact explicitly.
    Lock 2 (Periodic residual sliding subtraction):
      - Under periodic x-y boundaries, Mode II converges to steady sliding friction tau_res > 0.
      - Primary shear cohesive energy is defined strictly as excess cohesive work:
          G_II_excess = integral_0^{u_cut} max(0, tau(u_x) - tau_res) du_x
        where tau_res = median(tau) on the tail plateau u_x in [0.60, 0.80] um.

Matches locked preregistration:
  docs/reviews/dft_carbon_peel_stage8_followup_20261201/stage8_followup_preregistration.md
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime
import hashlib
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carbon_peel_stage1_run as s1
import carbon_peel_stage2_run as s2


def _import_s6():
    import carbon_peel_stage6_bonus_run as s6  # type: ignore[import-not-found]
    return s6


def _import_s7():
    import carbon_peel_stage7_physics_run as s7  # type: ignore[import-not-found]
    return s7


def build_stage8_b1_deck(
    spec: dict[str, Any],
    bed: dict[str, Any],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
) -> str:
    mode_tag = spec["shear_mode"]  # "mix45", "mode2_freez", "mode2_constz"
    branch = spec["pressure_branch"]
    P_form = float(spec["P_form_MPa"])
    P_oper = float(spec["P_oper_MPa"])
    v_pull = float(spec["velocity_mps"])
    max_disp = float(spec["max_disp_um"])
    dt = 5.0e-6
    A_app = bed["A_app_um2"]
    bot_ids_str = " ".join(str(i) for i in bed["bot_grip_ids"])

    compaction_lmp = s2.build_compaction_lmp(branch, P_form, P_oper)
    pb_lines = ["pair_style granular"]
    for (i, j), (E_in, eta, nu, gamma, _) in sorted(ptbl.items()):
        pb_lines.append(
            f"pair_coeff {i} {j} jkr {E_in:.6e} {eta:.6e} {nu:.4f} {gamma:.4f} "
            f"tangential mindlin NULL 1.0 0.30 damping viscoelastic"
        )
    pb_lines += [
        "bond_style bpm/rotational overlay/pair yes smooth no break no",
        "bond_coeff 1 1.9635e7 7.5519e6 5.8999e4 7.6699e4 0 0 0 0 180.0 110.0 0.80 0.90",
        "bond_coeff 2 2.0000e6 1.0000e6 5.0000e3 5.0000e3 0 0 0 0 60.0 40.0 0.20 0.25",
    ]
    pb_block = "\n".join(pb_lines)

    n_chunk_steps = 20000
    total_steps = int(math.ceil(max_disp / (v_pull * dt)))
    max_chunks = int(math.ceil(max_disp / (v_pull * n_chunk_steps * dt)))
    print_every = 200
    traj_every = 4000

    if mode_tag == "mix45":
        vx = v_pull * math.sqrt(0.5)
        vz = v_pull * math.sqrt(0.5)
        pull_driver = f"""fix int_free free_grp nve/bpm/sphere
fix f_bot bot_grip move linear 0.0 0.0 0.0
fix f_top top_grip move linear {vx:.8f} 0.0 {vz:.8f}"""
        disp_x_expr = f"{vx:.8f} * step * dt"
        disp_z_expr = "c_z_tg - v_z_tg0"
        f_stop = 10.0 if branch == "mold" else 5.0
        peak_thr = 150.0 if branch == "mold" else 40.0
        run_block = f"""variable peak_seen equal 0
variable zero_streak equal 0
variable c loop {max_chunks}
label pull_loop
  if "${{c}} == 1" then "run {n_chunk_steps} pre yes post no" else "run {n_chunk_steps} pre no post no"
  variable ftot_now equal "sqrt(v_Fx_top*v_Fx_top + v_Fz_top*v_Fz_top)"
  variable utot_now equal "sqrt(v_ux*v_ux + v_uz*v_uz)"
  if "${{ftot_now}} > {peak_thr:.1f}" then "variable peak_seen equal 1"
  variable zs_next equal "v_zero_streak + 1"
  variable zs_val equal $(v_zs_next)
  if "${{peak_seen}} == 1 && ${{utot_now}} >= 0.25 && ${{ftot_now}} < {f_stop:.1f}" then &
    "variable zero_streak equal ${{zs_val}}" &
  else &
    "variable zero_streak equal 0"
  if "${{zero_streak}} >= 2" then "jump SELF pull_done"
next c
jump SELF pull_loop
label pull_done"""
    elif mode_tag == "mode2_freez":
        # Rigid horizontal top platen at constant v_x, free to dilate in z (P_zz = 0!)
        pull_driver = f"""fix int_free free_grp nve/bpm/sphere
fix f_bot bot_grip move linear 0.0 0.0 0.0
velocity top_grip set {v_pull:.8f} 0.0 0.0
fix f_top top_grip rigid/nve single force 1 off off on torque 1 off off off"""
        disp_x_expr = f"{v_pull:.8f} * step * dt"
        disp_z_expr = "c_z_tg - v_z_tg0"
        # Single continuous run -> zero chunk-boundary duplicate steps (dup_steps == 0) & zero pre-yes re-evaluation!
        run_block = f"""# Mode II free-z single continuous run to full max_disp ({total_steps} steps -> dup_steps == 0)
run {total_steps}"""
    elif mode_tag == "mode2_constz":
        pull_driver = f"""fix int_free free_grp nve/bpm/sphere
fix f_bot bot_grip move linear 0.0 0.0 0.0
fix f_top top_grip move linear {v_pull:.8f} 0.0 0.0"""
        disp_x_expr = f"{v_pull:.8f} * step * dt"
        disp_z_expr = "c_z_tg - v_z_tg0"
        run_block = f"""# Diagnostic const-z Mode II single continuous run ({total_steps} steps -> dup_steps == 0)
run {total_steps}"""
    else:
        raise ValueError(f"Unknown shear_mode: {mode_tag}")

    if spec.get("p95_grip", False):
        grip_block = """compute zmax_agc agc_grp reduce max z
compute zmin_agc agc_grp reduce min z
compute zmax_cnf cnf_grp reduce max z
run 0

# Flyer-immune 95th-percentile top surface (20-step binary search, ignores detached rebound beads at 150 MPa)
variable n_agc_tot equal $(count(agc_grp))
variable n_p95_tgt equal $(0.05 * v_n_agc_tot)
variable zlo_bs equal $(c_zmin_agc)
variable zhi_bs equal $(c_zmax_agc)
variable ibs loop 20
label p95_loop
  variable zmid_bs equal $(0.5 * (v_zlo_bs + v_zhi_bs))
  region r_bs_tmp block INF INF INF INF ${zmid_bs} INF
  group g_bs_tmp region r_bs_tmp
  group g_bs_agc intersect g_bs_tmp agc_grp
  variable n_above equal $(count(g_bs_agc))
  group g_bs_agc delete
  group g_bs_tmp delete
  region r_bs_tmp delete
  if "${n_above} >= ${n_p95_tgt}" then "variable zlo_bs equal ${zmid_bs}" else "variable zhi_bs equal ${zmid_bs}"
next ibs
jump SELF p95_loop

variable z_agc_top_eq equal ${zlo_bs}
variable z_agc_max_raw equal $(c_zmax_agc)
variable z_cnf_top_eq equal $(c_zmax_cnf)
variable z_grip_cut equal $(v_z_agc_top_eq - 0.25)
variable z_grip_hi equal $(v_z_agc_top_eq + 0.15)

region r_top_grip block INF INF INF INF ${z_grip_cut} ${z_grip_hi}
group tmp_tg region r_top_grip
group top_grip intersect tmp_tg agc_grp
variable ngrip_top equal $(count(top_grip))
print "STATE_GRIP ngrip=${ngrip_top} z_p95=${z_agc_top_eq} z_raw_max=${z_agc_max_raw} z_cut=${z_grip_cut} z_hi=${z_grip_hi}"
if "${ngrip_top} < 300" then "print 'ERROR_NGRIP_TOO_LOW ngrip=${ngrip_top}'" "quit 1"
group grips union top_grip bot_grip
group free_grp subtract all grips"""
    else:
        grip_block = """compute zmax_agc agc_grp reduce max z
compute zmax_cnf cnf_grp reduce max z
run 0

variable z_agc_top_eq equal $(c_zmax_agc)
variable z_cnf_top_eq equal $(c_zmax_cnf)
variable z_grip_cut equal "v_z_agc_top_eq - 0.25"

region r_top_grip block INF INF INF INF ${z_grip_cut} INF
group tmp_tg region r_top_grip
group top_grip intersect tmp_tg agc_grp
variable ngrip_top equal $(count(top_grip))
print "STATE_GRIP ngrip=${ngrip_top} z_p95=${z_agc_top_eq} z_raw_max=${z_agc_top_eq}"
group grips union top_grip bot_grip
group free_grp subtract all grips"""

    return f"""units micro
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

{pb_block}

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

# Mode B: smooth unload to 0 MPa & free-contact equilibrium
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

{grip_block}

variable ke_eq equal $(ke)
variable pbot_eq equal $(v_Pbot)
print "STATE_ZERO z_agc_top=${{z_agc_top_eq}} z_cnf_top=${{z_cnf_top_eq}} ke=${{ke_eq}} Pbot=${{pbot_eq}}"

thermo_style custom step ke
variable Pbot delete
unfix int
unfix wbot
uncompute fbot
fix wfloor all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane -0.05 NULL

reset_timestep 0
velocity all set 0.0 0.0 0.0

compute fx_top top_grip reduce sum fx
compute fz_top top_grip reduce sum fz
compute fx_bot bot_grip reduce sum fx
compute fz_bot bot_grip reduce sum fz
compute z_tg top_grip reduce ave z

run 0
variable z_tg0 equal $(c_z_tg)
variable ux equal "{disp_x_expr}"
variable uz equal "{disp_z_expr}"
# Sign convention: Fx_top > 0 resists +x shear; Fz_top > 0 resists +z tension (negative = compressive dilatancy)
variable Fx_top equal "-c_fx_top"
variable Fz_top equal "-c_fz_top"
variable Fx_bot equal "c_fx_bot"
variable Fz_bot equal "c_fz_bot"
variable t_us equal "step * dt"

{pull_driver}

fix ftrace all print {print_every} "$(step) ${{t_us}} ${{ux}} ${{uz}} ${{Fx_top}} ${{Fz_top}} ${{Fx_bot}} ${{Fz_bot}} $(ke)" file shear_trace.txt screen no title "step time_us ux_um uz_um Fx_top_nN Fz_top_nN Fx_bot_nN Fz_bot_nN ke"
dump dtraj all custom {traj_every} shear_traj.lammpstrj id type x y z radius

{run_block}
print "STATE_DONE ux=$(v_ux) uz=$(v_uz) Fx=$(v_Fx_top) Fz=$(v_Fz_top)"
"""


MODE_PHYSICAL_LABELS = {
    "mix45": "disp_path_45deg_mixed",
    "mode2_freez": "zero_normal_load_freez_shear",
    "mode2_constz": "fixed_height_constz_diagnostic",
}


def _file_sha256_short(path_str: str) -> str | None:
    p = shutil.which(path_str) or path_str
    pp = Path(p)
    if not pp.is_file():
        return None
    h = hashlib.sha256()
    with pp.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def _git_head_sha_short() -> str | None:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(Path(__file__).resolve().parent.parent), "rev-parse", "--short=12", "HEAD"],
            text=True, stderr=subprocess.DEVNULL,
        ).strip()
        return out or None
    except Exception:
        return None


def parse_shear_trace(trace_path: Path, A_app_um2: float, mode_tag: str, mu: float = 0.30) -> dict[str, Any]:
    rows = []
    seen = set()
    dup_steps = 0
    nonfinite_rows = 0
    malformed_line_numbers: list[int] = []
    for line_no, ln in enumerate(trace_path.read_text(encoding="utf-8").splitlines()[1:], start=2):
        stripped = ln.strip()
        if not stripped or stripped.startswith("#"):
            continue
        p = stripped.split()
        # WAD07-R02 + WAD18-01 FULL FIX: reject BOTH short (<9) AND extra-column (>9) malformed rows!
        if len(p) != 9:
            malformed_line_numbers.append(line_no)
            continue
        try:
            st = int(p[0])
            t_ns = float(p[1])
            ux, uz = float(p[2]), float(p[3])
            fx_t, fz_t = float(p[4]), float(p[5])
            fx_b, fz_b = float(p[6]), float(p[7])
            n_inter = float(p[8])
        except ValueError:
            malformed_line_numbers.append(line_no)
            continue
        if st in seen:
            dup_steps += 1
            continue
        seen.add(st)
        # WAD07-R02 FIX: check finiteness across ALL required numeric columns on EVERY row
        # (Python max() silently ignores NaN when the first element is finite!)
        if not all(math.isfinite(v) for v in (t_ns, ux, uz, fx_t, fz_t, fx_b, fz_b, n_inter)):
            nonfinite_rows += 1
        # 1 nN / 1 um^2 = 1e-3 MPa -> MPa = F_nN / (A_app_um2 * 1000.0)
        tau = fx_t / (A_app_um2 * 1000.0)
        sig = fz_t / (A_app_um2 * 1000.0)  # + = tensile, - = compressive
        tau_b = fx_b / (A_app_um2 * 1000.0)
        sig_b = fz_b / (A_app_um2 * 1000.0)
        rows.append((st, ux, uz, tau, sig, tau_b, sig_b))
    assert len(rows) >= 5 or malformed_line_numbers, "Too few trace rows"

    has_nonfinite = nonfinite_rows > 0
    has_malformed = len(malformed_line_numbers) > 0
    has_corrupt = has_nonfinite or has_malformed

    def _safe_round(val: float, digits: int) -> float | None:
        return round(val, digits) if (not has_corrupt and math.isfinite(val)) else None

    uxs = [r[1] for r in rows]
    uzs = [r[2] for r in rows]
    taus = [r[3] for r in rows]
    sigs = [r[4] for r in rows]
    # Compressive normal stress induced by dilatancy: sigma_zz_comp = max(0, -sig)
    sig_comp = [max(0.0, -s) for s in sigs]
    sig_tens = [max(0.0, s) for s in sigs]
    # P2-S8-10: report both total |T| and tensile-only T_eff (excluding compressive dilatancy)
    teffs_all = [math.sqrt(t * t + s * s) for t, s in zip(taus, sigs)]
    teffs_tens = [math.sqrt(t * t + st * st) for t, st in zip(taus, sig_tens)]

    tau_max = float("nan") if (has_corrupt or not rows) else max(taus)
    sig_max = float("nan") if (has_corrupt or not rows) else max(sigs)
    sig_comp_max = float("nan") if (has_corrupt or not rows) else max(sig_comp)
    teff_max = float("nan") if (has_corrupt or not rows) else max(teffs_all)
    teff_tens_max = float("nan") if (has_corrupt or not rows) else max(teffs_tens)
    uz_max = float("nan") if (has_corrupt or not rows) else max(uzs)

    # Integral helper: MPa * um = J/m^2! (1 MPa * 1 um = 1e6 N/m^2 * 1e-6 m = 1 J/m^2)
    G_raw_x = 0.0
    G_raw_z = 0.0
    if not has_corrupt and rows:
        for i in range(1, len(rows)):
            G_raw_x += 0.5 * (taus[i - 1] + taus[i]) * (uxs[i] - uxs[i - 1])
            G_raw_z += 0.5 * (sigs[i - 1] + sigs[i]) * (uzs[i] - uzs[i - 1])
    else:
        G_raw_x = float("nan")
        G_raw_z = float("nan")

    out: dict[str, Any] = {
        "mode_physical_label": MODE_PHYSICAL_LABELS.get(mode_tag, mode_tag),
        "n_rows": len(rows),
        "dup_steps": dup_steps,
        "nonfinite_rows": nonfinite_rows,
        "has_nonfinite": has_nonfinite,
        "malformed_rows": len(malformed_line_numbers),
        "malformed_line_numbers": malformed_line_numbers,
        "has_malformed": has_malformed,
        "ux_end_um": _safe_round(uxs[-1], 5) if rows else None,
        "uz_end_um": _safe_round(uzs[-1], 5) if rows else None,
        "dilatancy_uz_max_um": _safe_round(uz_max, 5),
        "tau_max_MPa": _safe_round(tau_max, 5),
        "sigma_tensile_max_MPa": _safe_round(sig_max, 5),
        "sigma_comp_dilatancy_max_MPa": _safe_round(sig_comp_max, 5),
        "T_eff_max_MPa": _safe_round(teff_max, 5),
        "T_eff_tensile_only_max_MPa": _safe_round(teff_tens_max, 5),
        "end_T_eff_MPa": _safe_round(teffs_all[-1], 5) if rows else None,
    }

    if mode_tag == "mix45":
        g_tot = G_raw_x + G_raw_z
        out["G_45_total_J_m2"] = _safe_round(g_tot, 6)
        out["G_45_shear_part_J_m2"] = _safe_round(G_raw_x, 6)
        out["G_45_normal_part_J_m2"] = _safe_round(G_raw_z, 6)
        out["G_45_shear_fraction"] = _safe_round(G_raw_x / g_tot, 4) if (not has_corrupt and g_tot > 0.0) else None
        if has_malformed:
            out["truncated"] = True
            out["gate_status"] = "INVALID_MALFORMED_ROW"
        elif has_nonfinite:
            out["truncated"] = True
            out["gate_status"] = "INVALID_NONFINITE"
        elif not math.isfinite(teff_max) or teff_max <= 0.0:
            out["truncated"] = True
            out["gate_status"] = "INDETERMINATE_NONPOSITIVE_PEAK"
        else:
            out["truncated"] = bool(teffs_all[-1] > 0.01 * teff_max)
            out["gate_status"] = "PASS" if (not out["truncated"] and dup_steps == 0) else "FAIL"
    else:
        # Lock 2 (P2-S8-9 & P3-S8-3 & NSQ-W8-02 & WAD07-R02): finite + complete-column guard + explicit u_cut_um + exact positive tau_max
        u_cut = uxs[-1] if rows else float("nan")
        u_lo = (0.60 if u_cut >= 0.70 else 0.75 * u_cut) if (not has_corrupt and math.isfinite(u_cut)) else float("nan")
        tail_taus = [t for u, t in zip(uxs, taus) if (not has_corrupt and u >= u_lo)]
        tau_res = statistics.median(tail_taus) if (not has_corrupt and tail_taus) else float("nan")
        tail_std = statistics.pstdev(tail_taus) if (not has_corrupt and len(tail_taus) >= 2) else float("nan")
        valid_peak = bool((not has_corrupt) and math.isfinite(tau_max) and tau_max > 0.0)
        tail_flat_ok = bool(valid_peak and len(tail_taus) >= 10 and math.isfinite(tail_std) and tail_std <= 0.05 * tau_max)
        G_II_ex = 0.0 if not has_corrupt else float("nan")
        if not has_corrupt:
            for i in range(1, len(rows)):
                du = uxs[i] - uxs[i - 1]
                ex0 = max(0.0, taus[i - 1] - tau_res)
                ex1 = max(0.0, taus[i] - tau_res)
                G_II_ex += 0.5 * (ex0 + ex1) * du
        if valid_peak:
            dil_ratio = sig_comp_max / tau_max
            tens_ratio = sig_max / tau_max
            max_abs_sig_ratio = max(dil_ratio, tens_ratio)
            gate_dil_pass = bool(math.isfinite(max_abs_sig_ratio) and max_abs_sig_ratio < 0.05)
        else:
            dil_ratio = None
            tens_ratio = None
            max_abs_sig_ratio = None
            gate_dil_pass = False

        out["u_cut_um"] = _safe_round(u_cut, 5)
        out["tail_window_um"] = [_safe_round(u_lo, 5), _safe_round(u_cut, 5)] if not has_corrupt else None
        out["tail_n_samples"] = len(tail_taus)
        out["tail_std_MPa"] = _safe_round(tail_std, 6)
        out["tail_flat_ok"] = tail_flat_ok
        out["tau_res_tail_MPa"] = _safe_round(tau_res, 5)
        out["tau_excess_peak_MPa"] = _safe_round(max(0.0, tau_max - tau_res), 5) if not has_corrupt else None
        out["G_II_excess_protocol_J_m2"] = _safe_round(G_II_ex, 6)
        out["G_II_raw_divergent_diagnostic_J_m2"] = _safe_round(G_raw_x, 6)
        out["tau_eff_minus_mu_sigma_max_MPa"] = (
            round(max(max(0.0, t - mu * sc) for t, sc in zip(taus, sig_comp)), 5)
            if (not has_corrupt and rows) else None
        )
        out["dilatancy_ratio_sigcomp_over_taumax"] = round(dil_ratio, 4) if dil_ratio is not None else None
        out["tensile_ratio_sigtens_over_taumax"] = round(tens_ratio, 4) if tens_ratio is not None else None
        out["max_abs_sigzz_over_taumax"] = round(max_abs_sig_ratio, 4) if max_abs_sig_ratio is not None else None
        out["gate_dilatancy_lt_0p05_pass"] = gate_dil_pass
        # P3-S8-3: do NOT hardcode truncated=False for Mode II
        out["truncated"] = bool(has_corrupt or (not tail_flat_ok))
        out["protocol_end_status"] = (
            "malformed_trace_rows" if has_malformed
            else ("nonfinite_trace_values" if has_nonfinite
                  else ("tail_plateau_flat" if tail_flat_ok else ("nonpositive_peak" if not valid_peak else "tail_not_flat")))
        )
        if has_malformed:
            out["gate_status"] = "INVALID_MALFORMED_ROW"
        elif has_nonfinite:
            out["gate_status"] = "INVALID_NONFINITE"
        elif mode_tag == "mode2_freez":
            if not valid_peak:
                out["gate_status"] = "INDETERMINATE_NONPOSITIVE_PEAK"
            else:
                out["gate_status"] = (
                    "PASS" if (gate_dil_pass and tail_flat_ok and dup_steps == 0)
                    else "GATE_FAIL_DILATANCY_OR_TAIL_THRESHOLD"
                )
        else:
            out["gate_status"] = "DIAGNOSTIC_CONTROL_ONLY"
    return out


def build_stage8_b1_specs(pilot_only: bool = False, v_pull: float = 0.10) -> list[dict[str, Any]]:
    status_tags = (
        {"study_status": "PILOT_DIAGNOSTIC", "prereg_b1_disposition": "STRUCTURAL_HOLD_FINAL"}
        if pilot_only
        else {"study_status": "EXPLORATORY_POST_STRUCTURAL_HOLD", "prereg_b1_disposition": "STRUCTURAL_HOLD_FINAL"}
    )
    w_base = {"W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493, "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, **status_tags}
    v_tag = "" if abs(v_pull - 0.10) < 1e-6 else f"_v{str(v_pull).replace('.', 'p')}"
    if pilot_only:
        return [
            {"case_id": f"S8_pilot_mix45_pouch1_s101{v_tag}", "shear_mode": "mix45", "pressure_branch": "pouch",
             "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "seed": 101, "velocity_mps": v_pull, "max_disp_um": 0.80, **w_base},
            {"case_id": f"S8_pilot_mode2_freez_pouch1_s101{v_tag}", "shear_mode": "mode2_freez", "pressure_branch": "pouch",
             "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "seed": 101, "velocity_mps": v_pull, "max_disp_um": 0.80, **w_base},
            {"case_id": f"S8_pilot_mode2_constz_pouch1_s101{v_tag}", "shear_mode": "mode2_constz", "pressure_branch": "pouch",
             "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "seed": 101, "velocity_mps": v_pull, "max_disp_um": 0.80, **w_base},
        ]
    return [
        {"case_id": f"S8_mix45_pouch1_s101{v_tag}", "shear_mode": "mix45", "pressure_branch": "pouch",
         "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "seed": 101, "velocity_mps": v_pull, "max_disp_um": 0.90, **w_base},
        {"case_id": f"S8_mix45_mold20_s101{v_tag}", "shear_mode": "mix45", "pressure_branch": "mold",
         "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "seed": 101, "velocity_mps": v_pull, "max_disp_um": 1.20, **w_base},
        {"case_id": f"S8_mode2_freez_pouch1_s101{v_tag}", "shear_mode": "mode2_freez", "pressure_branch": "pouch",
         "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "seed": 101, "velocity_mps": v_pull, "max_disp_um": 0.80, **w_base},
        {"case_id": f"S8_mode2_freez_mold20_s101{v_tag}", "shear_mode": "mode2_freez", "pressure_branch": "mold",
         "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "seed": 101, "velocity_mps": v_pull, "max_disp_um": 0.80, **w_base},
        {"case_id": f"S8_mode2_constz_mold20_diag_s101{v_tag}", "shear_mode": "mode2_constz", "pressure_branch": "mold",
         "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "seed": 101, "velocity_mps": v_pull, "max_disp_um": 0.80, **w_base},
    ]


def build_stage8_b1_multiseed_pack_specs() -> list[dict[str, Any]]:
    """Build 18-case Stage 8 B1 EXPLORATORY post-HOLD pack (longest-first, all z_p95 grip):
      - Official preregistered B1 disposition is STRUCTURAL_HOLD_FINAL (R2-B101: v=0.025 gave
        d_tau=-1.7807% <= 3% with max|sig_zz|/tau_max=7.5644% >= 5%).
      - Therefore all 18 runs below are explicitly tagged EXPLORATORY_POST_STRUCTURAL_HOLD
        (not eligible as preregistered B1 production):
          * 5 cases @ v=0.025 m/s (s101): rate-sensitivity diagnostic matrix
          * 5 cases @ v=0.05 m/s  (s101): paired diagnostic matrix
          * 8 cases @ v=0.05 m/s  (s202, s303): multiseed dispersion diagnostic for mix45 & mode2_freez
    """
    exploratory_tags = {
        "p95_grip": True,
        "study_status": "EXPLORATORY_POST_STRUCTURAL_HOLD",
        "prereg_b1_disposition": "STRUCTURAL_HOLD_FINAL",
    }
    w_base = {"W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493, "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, **exploratory_tags}
    specs: list[dict[str, Any]] = []
    # 1) Longest first: v=0.025 m/s 5-case exploratory rate matrix on s101
    for sp in build_stage8_b1_specs(pilot_only=False, v_pull=0.025):
        s_new = dict(sp)
        s_new.update(exploratory_tags)
        s_new["case_id"] = sp["case_id"] + "_p95"
        specs.append(s_new)
    # 2) Paired v=0.05 m/s 5-case exploratory matrix on s101
    for sp in build_stage8_b1_specs(pilot_only=False, v_pull=0.05):
        s_new = dict(sp)
        s_new.update(exploratory_tags)
        s_new["case_id"] = sp["case_id"] + "_p95"
        specs.append(s_new)
    # 3) Multiseed s202 & s303 @ v=0.05 m/s for mix45 & mode2_freez (mold20 before pouch1 for load balance)
    for branch, pf, po, mdisp_45 in (("mold", 150.0, 20.0, 1.20), ("pouch", 1.0, 1.0, 0.90)):
        b_tag = "mold20" if branch == "mold" else "pouch1"
        for mode_tag, mdisp in (("mix45", mdisp_45), ("mode2_freez", 0.80)):
            for sd in (202, 303):
                specs.append({
                    "case_id": f"S8_{mode_tag}_{b_tag}_s{sd}_v0p05_p95",
                    "shear_mode": mode_tag,
                    "pressure_branch": branch,
                    "P_form_MPa": pf,
                    "P_oper_MPa": po,
                    "seed": sd,
                    "velocity_mps": 0.05,
                    "max_disp_um": mdisp,
                    **w_base,
                })
    assert len(specs) == 18
    return specs


def _parse_state_grip(stdout: str) -> dict[str, Any]:
    out: dict[str, Any] = {"n_top_grip": -1}
    m = re.search(r"STATE_GRIP\s+ngrip=(\d+)(?:\s+z_p95=([0-9eE.+\-]+))?(?:\s+z_raw_max=([0-9eE.+\-]+))?", stdout)
    if m:
        out["n_top_grip"] = int(m.group(1))
        if m.group(2):
            out["z_agc_p95_eq_um"] = round(float(m.group(2)), 5)
        if m.group(3):
            out["z_agc_raw_max_eq_um"] = round(float(m.group(3)), 5)
    return out


def _enforce_b1_status_tags(rec: dict[str, Any], spec: dict[str, Any]) -> dict[str, Any]:
    """Return a non-mutating copy with required R2-B101 disposition & exploratory tags enforced on all paths."""
    out = dict(rec)
    req_status = spec.get("study_status", "EXPLORATORY_POST_STRUCTURAL_HOLD")
    req_disp = spec.get("prereg_b1_disposition", "STRUCTURAL_HOLD_FINAL")
    if out.get("study_status") != req_status or out.get("prereg_b1_disposition") != req_disp:
        out["legacy_cache_retagged"] = True
    out["study_status"] = req_status
    out["prereg_b1_disposition"] = req_disp
    return out


def _run_one(spec: dict[str, Any], lmp_bin: str, out_dir_str: str, settled_nw: dict[str, Any]) -> dict[str, Any]:
    out_dir = Path(out_dir_str)
    cid = spec["case_id"]
    ckpt = out_dir / f"_done_{cid}.json"
    if ckpt.exists():
        prev = json.loads(ckpt.read_text(encoding="utf-8"))
        return _enforce_b1_status_tags(prev, spec)

    s6 = _import_s6()
    s7 = _import_s7()
    bed = s6.add_agc_layer_on_cnf(settled_nw, seed=spec["seed"])
    ptbl = s2.build_pair_table_custom(
        W_cc=spec["W_CC_Jm2"], W_agc=spec["W_AgC_Jm2"], E_cb_gpa=spec["E_CB_GPa"], E_cnf_gpa=spec["E_CNF_GPa"]
    )
    deck = build_stage8_b1_deck(spec, bed, ptbl)
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix=f"s8_{cid}_") as td:
        tdir = Path(td)
        s7.write_lammps_data_ntypes(bed, tdir / "bed.data", n_bond_types=2)
        (tdir / "in.shear").write_text(deck, encoding="utf-8")
        proc = subprocess.run([lmp_bin, "-log", "none", "-in", "in.shear"], cwd=td, capture_output=True, text=True)
        wall = time.perf_counter() - t0
        if proc.returncode != 0:
            raise RuntimeError(f"{cid} failed:\n{proc.stdout[-2000:]}\n{proc.stderr[-1200:]}")
        metrics = parse_shear_trace(tdir / "shear_trace.txt", bed["A_app_um2"], spec["shear_mode"])
        grip_info = _parse_state_grip(proc.stdout)
        shutil.copy2(tdir / "shear_trace.txt", out_dir / f"shear_trace_{cid}.txt")
        traj_src = tdir / "shear_traj.lammpstrj"
        if traj_src.exists():
            t_out = out_dir / "trajectories"
            t_out.mkdir(parents=True, exist_ok=True)
            shutil.copy2(traj_src, t_out / f"shear_traj_{cid}.lammpstrj")
    # P2-S8-11: full reproducibility metadata
    meta = {
        "A_app_um2": round(float(bed["A_app_um2"]), 6),
        "n_atoms": len(bed["atoms"]),
        "n_bonds": len(bed["bonds"]),
        "box_xy_um": [round(float(bed.get("Lx", math.sqrt(bed["A_app_um2"]))), 5), round(float(bed.get("Ly", math.sqrt(bed["A_app_um2"]))), 5)],
        "unload_protocol": "Mode_B_unload_to_0MPa_before_shear",
        "code_git_sha": _git_head_sha_short(),
        "lammps_bin_sha256_16": _file_sha256_short(lmp_bin),
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        **grip_info,
    }
    res = {**spec, **meta, **metrics, "wall_s": round(wall, 2)}
    ckpt.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(f"[DONE] {cid}: ngrip={grip_info.get('n_top_grip')} {json.dumps(metrics)} (wall={wall:.1f}s)", flush=True)
    return res


def dry_run_self_test() -> None:
    try:
        s6 = _import_s6()
        nw0 = s6.build_nonwoven_initial_cnf(seed=101)
        nw_mock = dict(nw0)
        nw_mock["bot_grip_ids"] = list(range(1, 25))
        nw_mock["n_cross_bonds"] = 20
        bed = s6.add_agc_layer_on_cnf(nw_mock, seed=101)
        bed_source = "s6_nonwoven"
    except ModuleNotFoundError:
        bed = {"A_app_um2": 4.0, "bot_grip_ids": list(range(1, 25)), "z_top_start": 4.20}
        bed_source = "standalone_mock_bed"
    ptbl = s2.build_pair_table_custom()
    specs = build_stage8_b1_specs(pilot_only=False)
    for sp in specs:
        deck = build_stage8_b1_deck(sp, bed, ptbl)
        if sp["shear_mode"] == "mode2_freez":
            assert "rigid/nve single force 1 off off on torque 1 off off off" in deck
        elif sp["shear_mode"] == "mix45":
            assert "move linear 0.07071068 0.0 0.07071068" in deck
    print(json.dumps({"dry_run": "PASS", "bed_source": bed_source, "prereg_b1_disposition": "STRUCTURAL_HOLD_FINAL", "n_exploratory_specs": len(specs), "cases": [s["case_id"] for s in specs]}, indent=2))


def main() -> None:
    ap = argparse.ArgumentParser(description="Stage 8 B1 Mode II (free-z + const-z diag) & 45-deg mixed-mode peel.")
    ap.add_argument("--lmp-bin", default=os.environ.get("LAMMPS_BIN", "lmp_serial"))
    ap.add_argument("--out-dir", type=Path, default=Path("docs/reviews/dft_carbon_peel_stage8_followup_20261201/b1_pilot"))
    ap.add_argument("--stage6-cache", type=Path, default=None)
    ap.add_argument("--stage7b-cache-dir", type=Path, default=None, help="Optional dir containing _settled_nonwoven_cnf_s{101,202,303}.json caches.")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--pilot", action="store_true", help="Run Pouch 1 MPa local pilot (mix45 + free-z + const-z, or subset via --modes).")
    ap.add_argument("--multiseed-pack", action="store_true", help="Run 18-case B1 multiseed+rate pack (all z_p95 grip: 5@v0.025 + 5@v0.05 s101 + 8@v0.05 s202/s303).")
    ap.add_argument("--modes", nargs="+", default=None, choices=["mix45", "mode2_freez", "mode2_constz"], help="Optional subset of shear_modes to run.")
    ap.add_argument("--v-pull", type=float, default=0.10, help="Pull/shear velocity in m/s (use 0.05 for v/2 rate-sensitivity pilot).")
    args = ap.parse_args()

    if args.dry_run:
        dry_run_self_test()
        return

    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.multiseed_pack:
        specs = build_stage8_b1_multiseed_pack_specs()
    else:
        specs = build_stage8_b1_specs(pilot_only=args.pilot, v_pull=args.v_pull)
    if args.modes:
        specs = [sp for sp in specs if sp["shear_mode"] in args.modes]

    needed_seeds = sorted({int(sp["seed"]) for sp in specs})
    settled_by_seed: dict[int, dict[str, Any]] = {}
    for sd in needed_seeds:
        nw_cache = args.out_dir / f"_settled_nonwoven_cnf_s{sd}.json"
        if not nw_cache.exists():
            if sd == 101 and args.stage6_cache and args.stage6_cache.exists():
                shutil.copy2(args.stage6_cache, nw_cache)
            elif args.stage7b_cache_dir and (args.stage7b_cache_dir / f"_settled_nonwoven_cnf_s{sd}.json").exists():
                shutil.copy2(args.stage7b_cache_dir / f"_settled_nonwoven_cnf_s{sd}.json", nw_cache)
        if nw_cache.exists():
            nw = json.loads(nw_cache.read_text(encoding="utf-8"))
            nw["atoms"] = [tuple(a) for a in nw["atoms"]]
            nw["bonds"] = [tuple(b) for b in nw["bonds"]]
            settled_by_seed[sd] = nw
            print(f"[CACHE-NW s{sd}] Loaded H={nw['settled_height_um']} um", flush=True)
        else:
            print(f"[STEP 1] Gravity-settling nonwoven VGCF mat s{sd}...", flush=True)
            nw = _import_s6().gravity_settle_nonwoven_cnf(args.lmp_bin, seed=sd)
            nw_cache.write_text(json.dumps(nw, indent=2) + "\n", encoding="utf-8")
            settled_by_seed[sd] = nw

    out_map: dict[str, dict[str, Any]] = {}
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(_run_one, sp, args.lmp_bin, str(args.out_dir), settled_by_seed[int(sp["seed"])]): sp["case_id"] for sp in specs}
        for f in concurrent.futures.as_completed(futs):
            out_map[futs[f]] = f.result()

    ordered = [_enforce_b1_status_tags(out_map[sp["case_id"]], sp) for sp in specs]
    if args.multiseed_pack:
        summary_name = "stage8_b1_multiseed_pack_summary.json"
        stage_label = "Stage 8 B1 Exploratory Post-HOLD Multiseed & Rate Pack (18 cases, z_p95 grip)"
        study_status = "EXPLORATORY_POST_STRUCTURAL_HOLD"
    else:
        v_suffix = "" if abs(args.v_pull - 0.10) < 1e-6 else f"_v{str(args.v_pull).replace('.', 'p')}"
        summary_name = f"stage8_b1_summary{v_suffix}.json"
        if args.pilot:
            stage_label = "Stage 8 B1 Pilot (Preregistered B1 = STRUCTURAL_HOLD_FINAL)"
            study_status = "PILOT_DIAGNOSTIC"
        else:
            stage_label = "Stage 8 B1 Exploratory Post-HOLD (Preregistered B1 = STRUCTURAL_HOLD_FINAL)"
            study_status = "EXPLORATORY_POST_STRUCTURAL_HOLD"
    for r in ordered:
        assert r.get("study_status") == study_status, f"Missing/wrong study_status on {r.get('case_id')}"
        assert r.get("prereg_b1_disposition") == "STRUCTURAL_HOLD_FINAL"
    summary = {
        "stage": stage_label,
        "study_status": study_status,
        "prereg_b1_disposition": "STRUCTURAL_HOLD_FINAL",
        "v_pull_mps": "0.025/0.05" if args.multiseed_pack else args.v_pull,
        "n_cases": len(ordered),
        "cases": ordered,
    }
    (args.out_dir / summary_name).write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"[STAGE 8 B1 COMPLETE] {len(ordered)} cases -> {args.out_dir / summary_name}", flush=True)


if __name__ == "__main__":
    main()
