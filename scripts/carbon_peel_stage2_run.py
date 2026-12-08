#!/usr/bin/env python3
"""
Stage 2 — Ag-C (top) <-> VGCF/CNF (bottom) interface-band normal peel sensitivity
& LAMMPS BPM breakable binder-bridge (`binder = bonds`) 12-run suite.

Matches locked preregistration:
  docs/reviews/dft_carbon_peel_stage2_20261130/stage2_preregistration.md
and Letter 3 v2 / Step C design memo:
  docs/reviews/dft_carbon_peel_design_memo_20261130.md

Block 2A (7 runs, binder=none):
  - W_CC = 0.370 J/m2 (Wang 2015, "방법이 섞인 비" label) on Pouch 1 MPa & Mold 150->20->0
  - W 3-body lower sensitivity (W_CC = 0.257, W_AgC = 0.378) on Pouch 1 MPa
  - Pouch 2 MPa -> 0 -> pull (Mode B)
  - Mode A (pull directly from P_oper = 1 MPa Pouch & 150->20 MPa Mold)
  - Softened stiffness E_CB = E_CNF_perp = E_Ag = 2 GPa on Pouch 1 MPa (Mode B)

Block 2B (5 runs, binder=bonds, LAMMPS BPM permanent fracture bridges):
  - Pouch 1->0 (Mode B): binder strength 0.1x, 1.0x, 10.0x
  - Mold 150->20->0 (Mode B): binder strength 1.0x, 10.0x
  All binder properties explicitly labeled 45 C assumption [미확인] + 0.1x-10x sensitivity.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import json
import math
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

# Reuse exact Stage 1 geometry, JKR contact radius, and dump parsers (zero duplication)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import carbon_peel_stage1_run as s1


def build_pair_table_custom(
    W_cc: float = 0.332,
    W_agc: float = 0.493,
    E_cb_gpa: float = 5.0,
    E_cnf_gpa: float = 20.0,
    E_ag_gpa: float = 20.0,
) -> dict[tuple[int, int], tuple[float, float, float, float, float]]:
    """Build exact LAMMPS `granular jkr` pair coeff table for custom (W, E) with constant damping ratio."""
    E_mat = {1: E_cnf_gpa * 1e6, 2: E_cb_gpa * 1e6, 3: E_ag_gpa * 1e6}
    E_ref = {1: 20.0e6, 2: 5.0e6, 3: 20.0e6}
    nu_mat = {1: 0.30, 2: 0.30, 3: 0.37}
    eta_ref = {
        (1, 1): 1.8e5,
        (2, 2): 2.0e5,
        (3, 3): 5.0e5,
        (1, 2): 2.0e5,
        (1, 3): 3.0e5,
        (2, 3): 3.0e5,
    }
    W_pair = {
        (1, 1): W_cc,
        (2, 2): W_cc,
        (3, 3): W_cc,  # conservative C-C lower bound for rare intralayer Ag-Ag (0 interlayer)
        (1, 2): W_cc,
        (1, 3): W_agc,
        (2, 3): W_agc,
    }
    tbl: dict[tuple[int, int], tuple[float, float, float, float, float]] = {}
    for (i, j), W in W_pair.items():
        Estar = 1.0 / ((1.0 - nu_mat[i] ** 2) / E_mat[i] + (1.0 - nu_mat[j] ** 2) / E_mat[j])
        Estar_ref = 1.0 / ((1.0 - nu_mat[i] ** 2) / E_ref[i] + (1.0 - nu_mat[j] ** 2) / E_ref[j])
        nu_ij = 0.5 * (nu_mat[i] + nu_mat[j])
        E_in = 2.0 * (1.0 - nu_ij * nu_ij) * Estar
        eta = eta_ref[(i, j)] * math.sqrt(Estar / Estar_ref)
        gamma = 0.5 * W * 1e3  # J/m2 -> units micro pg/us2
        tbl[(i, j)] = (E_in, eta, nu_ij, gamma, Estar)
    return tbl


#: 1x binder-bridge coefficients, LAMMPS bpm/rotational order
#: (K_r K_s K_t K_b f_rc f_sc tau_tc tau_bc gamma_n gamma_s gamma_r gamma_t) — Stage 2 prereg Block 2B.
#: A strength multiplier s multiplies the first eight and sqrt(s) the four damping terms (u_break fixed).
#: Type 3: interfacial SBR-like bridge (1x: sigma_b=5 MPa, r_b=0.045 um, u_break=40 nm -> f_rc=31.81 nN)
#: Type 4: Ag-C intralayer PVDF-like bridge (1x: sigma_b=8 MPa, r_b=0.028 um, u_break=5 nm -> f_rc=19.70 nN)
BINDER_BOND_COEFF_1X: dict[int, tuple[float, ...]] = {
    3: (795.2, 278.3, 0.20, 0.30, 31.81, 19.09, 100.0, 100.0, 2.0, 1.0, 0.01, 0.01),
    4: (3941.0, 1458.0, 1.00, 1.50, 19.70, 11.82, 100.0, 100.0, 3.0, 1.5, 0.02, 0.02),
}
#: Type 1 & 2 in binder runs: CNF fibre ring & 28 mat cross-link skeleton, same stiffness/damping as the
#: binder-free decks, break thresholds set out of reach (1e7 / 1e6 nN) = the "unbreakable" VGCF skeleton.
SKELETON_BOND_COEFF_BINDER: dict[int, str] = {
    1: "1.9635e7 7.5519e6 5.8999e4 7.6699e4 1.0e7 1.0e7 1.0e6 1.0e6 180.0 110.0 0.80 0.90",
    2: "2.0000e6 1.0000e6 5.0000e3 5.0000e3 1.0e6 1.0e6 1.0e5 1.0e5 60.0 40.0 0.20 0.25",
}
#: frame keyword absent = LAMMPS default `frame average`: breaking uses |f_r|/f_rc (compression breaks too).
BINDER_BOND_STYLE = "bond_style bpm/rotational overlay/pair yes smooth no break yes"


def _positive_finite_scale(value: Any, name: str) -> float:
    try:
        v = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a number, got {value!r}") from exc
    if not math.isfinite(v) or v <= 0.0:
        raise ValueError(f"{name} must be finite and > 0, got {value!r}")
    return v


def binder_bond_coeff_values(btype: int, scale: float) -> list[float]:
    """Numeric bond_coeff values for a bond type: types 3/4 scaled (s, sqrt(s)); types 1/2 = skeleton (unscaled)."""
    if btype in BINDER_BOND_COEFF_1X:
        vals = BINDER_BOND_COEFF_1X[btype]
        sq = math.sqrt(scale)
        return [v * scale for v in vals[:8]] + [v * sq for v in vals[8:]]
    if btype in SKELETON_BOND_COEFF_BINDER:
        return [float(t) for t in SKELETON_BOND_COEFF_BINDER[btype].split()]
    raise ValueError(f"unknown bond type {btype}")


def _binder_bond_coeff_line(btype: int, sc: float) -> str:
    sq = math.sqrt(sc)
    vals = BINDER_BOND_COEFF_1X[btype]
    return f"bond_coeff {btype} " + " ".join(
        [f"{v * sc:.6e}" for v in vals[:8]] + [f"{v * sq:.6e}" for v in vals[8:]]
    )


def pair_coeff_block_custom(
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    binder_scale: float | None = None,
    *,
    binder_scale_t3: float | None = None,
    binder_scale_t4: float | None = None,
    bond_style_suffix: str = "",
) -> str:
    """JKR pair block + bpm/rotational bond block.

    ``binder_scale`` (uniform, as in Stage 2-5) multiplies both bridge types.  ``binder_scale_t3`` /
    ``binder_scale_t4`` (option B screen, docs/reviews/wad_binder_screen_optionB_prereg_20261208.md)
    override it per type; left out they equal ``binder_scale`` so the text stays byte-identical.
    ``bond_style_suffix`` may only add a ``store/local`` record keyword to the bond_style line.
    """
    lines = ["pair_style granular"]
    for (i, j), (E_in, eta, nu, gamma, _) in sorted(ptbl.items()):
        lines.append(
            f"pair_coeff {i} {j} jkr {E_in:.6e} {eta:.6e} {nu:.4f} {gamma:.4f} "
            f"tangential mindlin NULL 1.0 0.30 damping viscoelastic"
        )
    suffix = bond_style_suffix.strip()
    if suffix and ("\n" in bond_style_suffix or "\r" in bond_style_suffix or not suffix.startswith("store/local ")):
        raise ValueError(f"bond_style_suffix may only be a one-line store/local keyword, got {bond_style_suffix!r}")
    if binder_scale is None:
        if binder_scale_t3 is not None or binder_scale_t4 is not None or suffix:
            raise ValueError("per-type binder scales / store/local need binder_scale (binder=bonds)")
        lines += [
            "bond_style bpm/rotational overlay/pair yes smooth no break no",
            "bond_coeff 1 1.9635e7 7.5519e6 5.8999e4 7.6699e4 0 0 0 0 180.0 110.0 0.80 0.90",
            "bond_coeff 2 2.0000e6 1.0000e6 5.0000e3 5.0000e3 0 0 0 0 60.0 40.0 0.20 0.25",
        ]
    else:
        sc = float(binder_scale)
        sc3 = sc if binder_scale_t3 is None else _positive_finite_scale(binder_scale_t3, "binder_scale_t3")
        sc4 = sc if binder_scale_t4 is None else _positive_finite_scale(binder_scale_t4, "binder_scale_t4")
        lines += [
            BINDER_BOND_STYLE + (" " + suffix if suffix else ""),
            f"bond_coeff 1 {SKELETON_BOND_COEFF_BINDER[1]}",
            f"bond_coeff 2 {SKELETON_BOND_COEFF_BINDER[2]}",
            _binder_bond_coeff_line(3, sc3),
            _binder_bond_coeff_line(4, sc4),
        ]
    return "\n".join(lines)


def parse_pairs_dump_custom(
    path: Path,
    A_app_um2: float,
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
) -> tuple[dict[int, dict[str, Any]], list[tuple[int, int, int, int]]]:
    """Parse LAMMPS local pairs.dump using custom pair table; also return active touching pairs at first snapshot."""
    snapshots: dict[int, dict[str, Any]] = {}
    first_touch_pairs: list[tuple[int, int, int, int]] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    idx = 0
    n_lines = len(lines)
    is_first = True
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
            for _ in range(n_entries):
                parts = lines[idx].split()
                idx += 1
                if len(parts) < 7:
                    continue
                force = float(parts[6])
                if abs(force) <= 1e-12:
                    continue
                a1, a2 = int(parts[1]), int(parts[2])
                t1, t2 = int(parts[3]), int(parts[4])
                dist = float(parts[5])
                if t1 > t2:
                    t1, t2 = t2, t1
                    a1, a2 = a2, a1
                r1, r2 = s1.RADII_BY_TYPE[t1], s1.RADII_BY_TYPE[t2]
                delta = (r1 + r2) - dist
                if is_first:
                    first_touch_pairs.append((a1, a2, t1, t2))
                if t1 == 1 and t2 in (2, 3):
                    n_inter += 1
                    if t2 == 2:
                        n_inter_cb += 1
                    else:
                        n_inter_ag += 1
                    Reff = (r1 * r2) / (r1 + r2)
                    _, _, _, gamma, Emix = ptbl[(t1, t2)]
                    a_c = s1.jkr_contact_radius_lammps(Reff, Emix, gamma, delta * Reff)
                    area_inter += math.pi * a_c * a_c
                    overlaps_inter.append(delta * 1000.0)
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
            }
            is_first = False
        else:
            idx += 1
    return snapshots, first_touch_pairs


def build_compaction_lmp(branch: str, P_form: float, P_oper: float) -> str:
    if branch == "pouch":
        return f"""
# Phase 0a (Pouch): close loose Ag-C gap rapidly until force transmits to bottom substrate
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

# Phase 0b (Pouch): normalized servo hold at P_form ({P_form:.2f} MPa)
variable P_tgt equal {P_form:.4f}
variable ok_streak equal 0
variable i delete
variable i loop 650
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
        return f"""
# Phase 0a (Mold): close loose Ag-C gap rapidly until force transmits to bottom substrate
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

# Phase 0b (Mold): smooth lamination ramp 1 MPa -> 150 MPa & hold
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

# Phase 1 (Mold): smooth unload 150 MPa -> 20 MPa operating pressure & hold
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


def postprocess_pull(
    spec: dict[str, Any],
    bed: dict[str, Any],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    states: dict[str, dict[str, float]],
    tdir: Path,
    out_dir: Path,
    wall_s: float,
    bond_stats: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Unified post-processing for Mode B, Mode A, and binder=bonds cases (Letter 3 §5 exact schema)."""
    case_id = spec["case_id"]
    mode = spec["mode"]
    A_app = bed["A_app_um2"]
    v_pull = float(spec["velocity_mps"])
    W_cc = float(spec["W_CC_Jm2"])
    W_agc = float(spec["W_AgC_Jm2"])

    trace: list[dict[str, float]] = []
    for ln in (tdir / "pull_trace.txt").read_text(encoding="utf-8").splitlines()[1:]:
        p = ln.split()
        if len(p) >= 7:
            row = {
                "step": int(float(p[0])),
                "time_us": float(p[1]),
                "disp_band_um": float(p[2]),
                "disp_grip_um": float(p[3]),
                "F_top_nN": float(p[4]),
                "F_bot_nN": float(p[5]),
                "ke": float(p[6]),
            }
            if len(p) >= 8:
                row["nbonds"] = float(p[7])
            trace.append(row)

    pair_snaps, _ = parse_pairs_dump_custom(tdir / "pairs.dump", A_app, ptbl)
    snap_steps = sorted(pair_snaps.keys())
    start_snap = pair_snaps[snap_steps[0]]
    end_snap = pair_snaps[snap_steps[-1]]

    atoms_start, atoms_end = s1.parse_last_and_first_atoms(tdir / "atoms_key.dump")
    final_disp_grip = trace[-1]["disp_grip_um"]
    agc_up = agc_dn = cnf_up = cnf_dn = 0
    for aid, (atype, z0) in atoms_start.items():
        dz = atoms_end[aid][1] - z0
        moved = dz > 0.5 * max(final_disp_grip, 0.05)
        if atype in (2, 3):
            if moved:
                agc_up += 1
            else:
                agc_dn += 1
        else:
            if moved:
                cnf_up += 1
            else:
                cnf_dn += 1
    frac_agc_up = agc_up / max(1, agc_up + agc_dn)
    frac_cnf_dn = cnf_dn / max(1, cnf_up + cnf_dn)
    inter_lost_frac = (start_snap["n_inter"] - end_snap["n_inter"]) / max(1, start_snap["n_inter"])
    if frac_agc_up >= 0.80 and frac_cnf_dn >= 0.80 and inter_lost_frac >= 0.80:
        break_loc = "interlayer"
    elif frac_agc_up < 0.80 and frac_cnf_dn >= 0.80:
        break_loc = "mixed_interlayer_AgC" if inter_lost_frac >= 0.50 else "intralayer_AgC"
    elif frac_cnf_dn < 0.80 and frac_agc_up >= 0.80:
        break_loc = "mixed_interlayer_VGCF" if inter_lost_frac >= 0.50 else "intralayer_VGCF"
    else:
        break_loc = "mixed"

    # Write full curve CSV (`peel_curve_<case_id>.csv`) matching Letter 3 §5 columns verbatim
    curve_path = out_dir / f"peel_curve_{case_id}.csv"
    curve_rows = []
    s_idx = 0
    n_all = bed["n_total"]
    for row in trace:
        st = row["step"]
        while s_idx + 1 < len(snap_steps) and abs(snap_steps[s_idx + 1] - st) <= abs(snap_steps[s_idx] - st):
            s_idx += 1
        ps = pair_snaps[snap_steps[s_idx]]
        Fn_N = row["F_top_nN"] * 1e-9
        sigma_MPa = row["F_top_nN"] / (A_app * 1000.0)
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
            "coord_num_interlayer": f"{2.0 * ps['n_inter'] / n_all:.6f}",
            "coord_num_intralayer": f"{2.0 * ps['n_intra'] / n_all:.6f}",
        })
    with curve_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(curve_rows[0].keys()))
        w.writeheader()
        w.writerows(curve_rows)

    sigmas = [r["F_top_nN"] / (A_app * 1000.0) for r in trace]
    sigmas_bot = [r["F_bot_nN"] / (A_app * 1000.0) for r in trace]
    dbands = [r["disp_band_um"] for r in trace]
    dgrips = [r["disp_grip_um"] for r in trace]

    # Mode A starts at sigma < 0: find first upward zero-crossing idx_zero!
    idx_zero = 0
    delta_zero = 0.0
    delta_zero_grip = 0.0
    if mode == "A":
        for k in range(len(sigmas)):
            if sigmas[k] >= 0.0:
                idx_zero = k
                delta_zero = dbands[k]
                delta_zero_grip = dgrips[k]
                break

    # Tensile peak after idx_zero
    idx_max = max(range(idx_zero, len(sigmas)), key=lambda k: sigmas[k])
    sigma_max = sigmas[idx_max]
    delta_at_max = dbands[idx_max] - delta_zero

    lo_p, hi_p = max(idx_zero, idx_max - 2), min(len(sigmas), idx_max + 3)
    ft_pk = sum(sigmas[lo_p:hi_p]) / (hi_p - lo_p)
    fb_pk = sum(sigmas_bot[lo_p:hi_p]) / (hi_p - lo_p)
    ar_diff_pct = 100.0 * abs(ft_pk - fb_pk) / max(abs(ft_pk), abs(fb_pk), 1e-12)

    # sigma_first: first interlayer contact drop after idx_zero (or sigma_max if none before peak)
    sigma_first = sigma_max
    step_zero = trace[idx_zero]["step"]
    s_at_zero = min(snap_steps, key=lambda st_s: abs(st_s - step_zero))
    n_zero_inter = pair_snaps[s_at_zero]["n_inter"]
    for st_s in snap_steps:
        if st_s >= step_zero and pair_snaps[st_s]["n_inter"] < n_zero_inter:
            k_near = min(range(len(trace)), key=lambda k: abs(trace[k]["step"] - st_s))
            if sigmas[k_near] > 0.0:
                sigma_first = sigmas[k_near]
                break

    # Initial tensile stiffness K (MPa/um) in linear pre-peak window [0.10*sigma_max, 0.50*sigma_max]
    fit_pts = [
        (dbands[k] - delta_zero, sigmas[k])
        for k in range(idx_zero, idx_max + 1)
        if 0.10 * sigma_max <= sigmas[k] <= 0.50 * sigma_max and (dbands[k] - delta_zero) >= 0.0
    ]
    if len(fit_pts) < 3:
        fit_pts = [(dbands[k] - delta_zero, sigmas[k]) for k in range(idx_zero, max(idx_zero + 2, idx_max + 1))]
    xs = [p[0] for p in fit_pts]
    ys = [p[1] for p in fit_pts]
    xm = sum(xs) / len(xs)
    ym = sum(ys) / len(ys)
    sxx = sum((x - xm) ** 2 for x in xs)
    sxy = sum((x - xm) * (y - ym) for x, y in zip(xs, ys))
    K_MPa_per_um = (sxy / sxx) if sxx > 1e-16 else (sigma_max / max(abs(delta_at_max), 1e-6))
    K_fit_range = f"[{min(xs):.5f}, {max(xs):.5f}]"

    # Tensile fracture work G_DEM = integral_{sigma > 0, k >= idx_zero} sigma d(delta) (1 MPa*um = 1 J/m2)
    G_dem = 0.0
    for k in range(max(1, idx_zero + 1), len(trace)):
        x0, x1 = dbands[k - 1] - delta_zero, dbands[k] - delta_zero
        y0, y1 = max(0.0, sigmas[k - 1]), max(0.0, sigmas[k])
        if x1 >= 0.0 and x0 >= 0.0 and (y0 > 0.0 or y1 > 0.0):
            G_dem += 0.5 * (y0 + y1) * (x1 - x0)
    G_dem_grip = 0.0
    for k in range(max(1, idx_zero + 1), len(trace)):
        x0, x1 = dgrips[k - 1] - delta_zero_grip, dgrips[k] - delta_zero_grip
        y0, y1 = max(0.0, sigmas[k - 1]), max(0.0, sigmas[k])
        if x1 >= 0.0 and x0 >= 0.0 and (y0 > 0.0 or y1 > 0.0):
            G_dem_grip += 0.5 * (y0 + y1) * (x1 - x0)

    # delta_full (relative to delta_zero)
    delta_full = dbands[-1] - delta_zero
    full_found = False
    for st_s in snap_steps:
        if st_s >= trace[idx_max]["step"] and pair_snaps[st_s]["n_inter"] == 0:
            k_near = min(range(len(trace)), key=lambda k: abs(trace[k]["step"] - st_s))
            delta_full = dbands[k_near] - delta_zero
            full_found = True
            break
    if not full_found:
        for k in range(idx_max + 1, len(trace)):
            if sigmas[k] <= 0.01 * sigma_max:
                delta_full = dbands[k] - delta_zero
                break

    delta_0 = sigma_max / K_MPa_per_um if K_MPa_per_um > 1e-12 else delta_at_max
    delta_f_energy = (2.0 * G_dem / sigma_max) if sigma_max > 1e-12 else 0.0
    G_czm_energy = 0.5 * sigma_max * delta_f_energy
    G_czm_full = 0.5 * sigma_max * delta_full

    st_f = states.get("STATE_FORM", {})
    st_o = states.get("STATE_OPER", {})
    st_z = states.get("STATE_ZERO", {})
    P_form_ach = round(0.5 * (st_f.get("Ptop", 0.0) + st_f.get("Pbot", 0.0)), 3)
    P_oper_ach = round(0.5 * (st_o.get("Ptop", 0.0) + st_o.get("Pbot", 0.0)), 3)

    res = {
        "case_id": case_id,
        "seed": int(spec["seed"]),
        "branch_id": "A_LAMMPS_JKR" if spec["binder"] == "none" else "A_LAMMPS_JKR_BPM",
        "engine": "LAMMPS_granular_jkr_bpm_micro",
        "pressure_branch": spec["pressure_branch"],
        "P_form_MPa": float(spec["P_form_MPa"]),
        "P_oper_MPa": float(spec["P_oper_MPa"]),
        "P_form_achieved_MPa": P_form_ach,
        "P_oper_achieved_MPa": P_oper_ach,
        "mode": mode,
        "binder": spec["binder"],
        "binder_scale": spec.get("binder_scale", 0.0),
        "W_scenario": spec["W_scenario"],
        "W_CC_Jm2": W_cc,
        "W_AgC_Jm2": W_agc,
        "W_label": spec["W_label"],
        "E_CB_GPa": float(spec["E_CB_GPa"]),
        "E_CNF_GPa": float(spec["E_CNF_GPa"]),
        "velocity_mps": v_pull,
        "sigma_start_MPa": round(sigmas[0], 5),
        "delta_zero_um": round(delta_zero, 6),
        "sigma_first_MPa": round(sigma_first, 5),
        "sigma_max_MPa": round(sigma_max, 5),
        "delta_at_max_um": round(delta_at_max, 6),
        "delta_full_um": round(delta_full, 6),
        "K_MPa_per_um": round(K_MPa_per_um, 3),
        "K_fit_range_um": K_fit_range,
        "G_dem_J_m2": round(G_dem, 6),
        "G_dem_grip_J_m2": round(G_dem_grip, 6),
        "G_dem_over_W": round(G_dem / W_cc, 5),
        "delta_0_um": round(delta_0, 6),
        "delta_f_energy_um": round(delta_f_energy, 6),
        "G_czm_energy_J_m2": round(G_czm_energy, 6),
        "delta_f_full_um": round(delta_full, 6),
        "G_czm_full_J_m2": round(G_czm_full, 6),
        "G_czm_full_over_G_dem": round(G_czm_full / max(G_dem, 1e-12), 4),
        "break_location": break_loc,
        "frac_agc_moved_up": round(frac_agc_up, 4),
        "frac_cnf_stayed_bot": round(frac_cnf_dn, 4),
        "n_contacts_interlayer_start": start_snap["n_inter"],
        "n_contacts_interlayer_cb_start": start_snap["n_inter_cb"],
        "n_contacts_interlayer_ag_start": start_snap["n_inter_ag"],
        "n_contacts_interlayer_end": end_snap["n_inter"],
        "contact_area_ratio_start": round(start_snap["area_ratio_inter"], 6),
        "residual_overlap_at_zero_nm": round(start_snap["mean_overlap_nm"], 4),
        "action_reaction_diff_peak_pct": round(ar_diff_pct, 3),
        "wall_s": round(wall_s, 2),
        "limits_note": spec["limits_note"],
    }
    if bond_stats:
        nb0 = int(round(trace[0].get("nbonds", 0)))
        nb1 = int(round(trace[-1].get("nbonds", 0)))
        res["binder_bridges_inter_added"] = bond_stats["n_inter_bridges"]
        res["binder_bridges_agc_added"] = bond_stats["n_agc_bridges"]
        res["nbonds_start"] = nb0
        res["nbonds_end"] = nb1
        res["nbonds_broken"] = max(0, nb0 - nb1)
    return res


def run_block2a_case(spec: dict[str, Any], lmp_bin: str, out_dir: Path) -> dict[str, Any]:
    """Run one Block 2A case (binder=none: custom W, E, P, Mode A or Mode B)."""
    case_id = spec["case_id"]
    branch = spec["pressure_branch"]
    mode = spec["mode"]
    P_form = float(spec["P_form_MPa"])
    P_oper = float(spec["P_oper_MPa"])
    seed = int(spec["seed"])
    v_pull = float(spec["velocity_mps"])
    ptbl = build_pair_table_custom(
        W_cc=float(spec["W_CC_Jm2"]),
        W_agc=float(spec["W_AgC_Jm2"]),
        E_cb_gpa=float(spec["E_CB_GPa"]),
        E_cnf_gpa=float(spec["E_CNF_GPa"]),
        E_ag_gpa=float(spec["E_Ag_GPa"]),
    )

    bed = s1.build_stage1_bed(seed=seed, include_agc=True)
    dt = 5.0e-6
    A_app = bed["A_app_um2"]
    bot_ids_str = " ".join(str(i) for i in bed["bot_grip_ids"])
    compaction_lmp = build_compaction_lmp(branch, P_form, P_oper)

    if mode == "B":
        pre_pull_lmp = """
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
  variable z_base equal ${zcur}
  variable s0 equal ${scur}
  variable v_p equal 0.40
  if "${pcur} <= 1.0e-5" then "jump SELF u_done"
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
"""
        max_disp = 0.55
    else:
        # Mode A: hold at P_oper with fixed wall, remove background drag -> pure elastic equilibrium at P_oper,
        # then immediately freeze top_grip & pull directly from sigma = -P_oper!
        pre_pull_lmp = """
# Phase 2 (Mode A): hold operating pressure P_oper at fixed wall z_oper with zero background drag
variable z_hold equal $(v_ztop)
variable z_base equal ${z_hold}
variable s0 equal $(step)
variable v_p equal 0.0
unfix fdrag
run 25000
variable Ptop_hold equal $(v_Ptop)
variable Pbot_hold equal $(v_Pbot)
print "STATE_MODEA_HOLD Ptop=${Ptop_hold} Pbot=${Pbot_hold} ztop=${z_hold}"
thermo_style custom step v_Pbot ke
variable Ptop delete
unfix wtop
uncompute ftop
"""
        max_disp = 0.70

    n_chunk_steps = 20000
    disp_per_chunk = v_pull * n_chunk_steps * dt
    max_chunks = int(math.ceil(max_disp / disp_per_chunk))

    with tempfile.TemporaryDirectory(prefix=f"s2_{case_id}_") as td:
        tdir = Path(td)
        s1.write_lammps_data(bed, tdir / "bed.data")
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

{pair_coeff_block_custom(ptbl, binder_scale=None)}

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
{pre_pull_lmp}

compute zmax_agc agc_grp reduce max z
compute zmin_agc agc_grp reduce min z
compute zmax_cnf cnf_grp reduce max z
run 0

variable z_agc_top_eq equal $(c_zmax_agc)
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

variable ke_eq equal $(ke)
variable pbot_eq equal $(v_Pbot)
print "STATE_ZERO z_agc_top=${{z_agc_top_eq}} z_cnf_top=${{z_cnf_top_eq}} z_int=${{z_int_eq}} ke=${{ke_eq}} Pbot=${{pbot_eq}}"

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

fix ftrace all print 200 "$(step) ${{t_us}} ${{disp_band}} ${{disp_grip}} ${{F_top}} ${{F_bot}} $(ke)" file pull_trace.txt screen no title "step time_us disp_band_um disp_grip_um F_top_nN F_bot_nN ke"

compute ploc all property/local patom1 patom2 ptype1 ptype2
compute pdat all pair/local dist force
dump dpair all local 2000 pairs.dump index c_ploc[1] c_ploc[2] c_ploc[3] c_ploc[4] c_pdat[1] c_pdat[2]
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
print "PULL_DONE final_step=$(step) final_disp_grip=$(v_disp_grip) final_disp_band=$(v_disp_band) final_F_top=$(v_F_top)"
"""
        (tdir / "in.stage2").write_text(deck, encoding="utf-8")
        t0 = time.perf_counter()
        proc = subprocess.run([lmp_bin, "-log", "none", "-in", "in.stage2"], cwd=td, capture_output=True, text=True)
        wall = time.perf_counter() - t0
        if proc.returncode != 0:
            raise RuntimeError(f"Stage 2A {case_id} failed (rc={proc.returncode}):\n{proc.stdout[-2500:]}\n{proc.stderr[-1000:]}")
        states: dict[str, dict[str, float]] = {}
        for ln in proc.stdout.splitlines():
            for tag in ("STATE_FORM", "STATE_OPER", "STATE_ZERO", "STATE_MODEA_HOLD", "PULL_DONE"):
                if ln.startswith(tag + " "):
                    d: dict[str, float] = {}
                    for tok in ln.split()[1:]:
                        if "=" in tok:
                            k, v = tok.split("=", 1)
                            d[k] = float(v)
                    states[tag] = d
        res = postprocess_pull(spec, bed, ptbl, states, tdir, out_dir, wall)
        if abs(res["P_form_achieved_MPa"] - P_form) / max(P_form, 1e-6) > 0.15:
            raise RuntimeError(f"{case_id}: P_form {P_form} NOT achieved ({res['P_form_achieved_MPa']})")
        return res


def prepare_eq_zero_for_bonds(
    branch: str,
    P_form: float,
    P_oper: float,
    seed: int,
    lmp_bin: str,
    work_dir: Path,
    keep_stdout: bool = False,
) -> dict[str, Any]:
    """Run Phase 0-2 once for (branch, seed) and save eq_zero.data + exact touching contacts for Block 2B.

    keep_stdout=True (option B screen) also writes prep_stdout.txt / prep_stderr.txt into work_dir.
    """
    ptbl = build_pair_table_custom(0.332, 0.493, 5.0, 20.0, 20.0)
    bed = s1.build_stage1_bed(seed=seed, include_agc=True)
    dt = 5.0e-6
    A_app = bed["A_app_um2"]
    bot_ids_str = " ".join(str(i) for i in bed["bot_grip_ids"])
    compaction_lmp = build_compaction_lmp(branch, P_form, P_oper)
    work_dir.mkdir(parents=True, exist_ok=True)
    s1.write_lammps_data(bed, work_dir / "bed.data")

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

{pair_coeff_block_custom(ptbl, binder_scale=None)}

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
compute ploc all property/local patom1 patom2 ptype1 ptype2
compute pdat all pair/local dist force
dump dzero all local 1 pairs_zero.dump index c_ploc[1] c_ploc[2] c_ploc[3] c_ploc[4] c_pdat[1] c_pdat[2]
run 0
undump dzero

variable z_agc_top_eq equal $(c_zmax_agc)
variable z_cnf_top_eq equal $(c_zmax_cnf)
variable ke_eq equal $(ke)
variable pbot_eq equal $(v_Pbot)
print "STATE_ZERO z_agc_top=${{z_agc_top_eq}} z_cnf_top=${{z_cnf_top_eq}} ke=${{ke_eq}} Pbot=${{pbot_eq}}"
write_data eq_zero.data nocoeff
"""
    (work_dir / "in.prep").write_text(deck, encoding="utf-8")
    t0 = time.perf_counter()
    proc = subprocess.run([lmp_bin, "-log", "none", "-in", "in.prep"], cwd=str(work_dir), capture_output=True, text=True)
    wall = time.perf_counter() - t0
    if keep_stdout:
        (work_dir / "prep_stdout.txt").write_text(proc.stdout or "", encoding="utf-8")
        (work_dir / "prep_stderr.txt").write_text(proc.stderr or "", encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(f"Prep {branch} failed:\n{proc.stdout[-2500:]}\n{proc.stderr[-1000:]}")
    states: dict[str, dict[str, float]] = {}
    for ln in proc.stdout.splitlines():
        for tag in ("STATE_FORM", "STATE_OPER", "STATE_ZERO"):
            if ln.startswith(tag + " "):
                d: dict[str, float] = {}
                for tok in ln.split()[1:]:
                    if "=" in tok:
                        k, v = tok.split("=", 1)
                        d[k] = float(v)
                states[tag] = d
    _, touch_pairs = parse_pairs_dump_custom(work_dir / "pairs_zero.dump", A_app, ptbl)
    return {
        "bed": bed,
        "states": states,
        "eq_data_path": work_dir / "eq_zero.data",
        "touch_pairs": touch_pairs,
        "prep_wall_s": wall,
    }


def inject_binder_bridges(eq_data_path: Path, touch_pairs: list[tuple[int, int, int, int]], out_data_path: Path) -> dict[str, int]:
    """Inject bond_type 3 (interlayer Ag-C<->CNF) & bond_type 4 (Ag-C<->Ag-C) into eq_zero.data."""
    raw_lines = eq_data_path.read_text(encoding="utf-8").splitlines()
    # Find existing Bonds section and existing bonded pairs so we never duplicate a bond
    existing_bonds: set[tuple[int, int]] = set()
    max_bid = 0
    in_bonds = False
    for ln in raw_lines:
        s = ln.strip()
        if s == "Bonds":
            in_bonds = True
            continue
        if in_bonds:
            if not s:
                continue
            parts = s.split()
            if len(parts) == 4 and parts[0].isdigit():
                bid, _, a1, a2 = int(parts[0]), int(parts[1]), int(parts[2]), int(parts[3])
                max_bid = max(max_bid, bid)
                existing_bonds.add((min(a1, a2), max(a1, a2)))
            elif not parts[0].isdigit():
                in_bonds = False

    new_bond_lines: list[str] = []
    n_inter_bridges = 0
    n_agc_bridges = 0
    for a1, a2, t1, t2 in touch_pairs:
        pair_key = (min(a1, a2), max(a1, a2))
        if pair_key in existing_bonds:
            continue
        if t1 == 1 and t2 in (2, 3):
            max_bid += 1
            new_bond_lines.append(f"{max_bid} 3 {a1} {a2}")
            existing_bonds.add(pair_key)
            n_inter_bridges += 1
        elif t1 in (2, 3) and t2 in (2, 3):
            max_bid += 1
            new_bond_lines.append(f"{max_bid} 4 {a1} {a2}")
            existing_bonds.add(pair_key)
            n_agc_bridges += 1

    # Rewrite header bond count & bond types = 4, and append new_bond_lines at end of Bonds section
    out_lines: list[str] = []
    in_bonds = False
    appended = False
    for ln in raw_lines:
        s = ln.strip()
        if s.endswith("bonds") and s.split()[0].isdigit():
            out_lines.append(f"{max_bid} bonds")
            continue
        if s.endswith("bond types") and s.split()[0].isdigit():
            out_lines.append("4 bond types")
            continue
        if s == "Bonds":
            in_bonds = True
            out_lines.append(ln)
            continue
        if in_bonds and s and not s.split()[0].isdigit() and not appended:
            out_lines.extend(new_bond_lines)
            out_lines.append("")
            appended = True
            in_bonds = False
        out_lines.append(ln)
    if in_bonds and not appended:
        out_lines.extend(new_bond_lines)
        out_lines.append("")
    out_data_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    return {"n_inter_bridges": n_inter_bridges, "n_agc_bridges": n_agc_bridges, "total_bonds": max_bid}


def run_block2b_case(spec: dict[str, Any], prep: dict[str, Any], lmp_bin: str, out_dir: Path) -> dict[str, Any]:
    """Run one Block 2B breakable BPM binder-bridge pull from exact prepped STATE_ZERO."""
    case_id = spec["case_id"]
    binder_scale = float(spec["binder_scale"])
    v_pull = float(spec["velocity_mps"])
    bed = prep["bed"]
    ptbl = build_pair_table_custom(0.332, 0.493, 5.0, 20.0, 20.0)
    dt = 5.0e-6
    bot_ids_str = " ".join(str(i) for i in bed["bot_grip_ids"])
    n_chunk_steps = 20000
    max_chunks = int(math.ceil(0.70 / (v_pull * n_chunk_steps * dt)))

    with tempfile.TemporaryDirectory(prefix=f"s2b_{case_id}_") as td:
        tdir = Path(td)
        bond_stats = inject_binder_bridges(prep["eq_data_path"], prep["touch_pairs"], tdir / "bonded.data")
        deck = f"""units micro
dimension 3
boundary p p f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff 0.55
special_bonds lj/coul 1.0 1.0 1.0

read_data bonded.data extra/bond/per/atom 32 extra/special/per/atom 64

group cnf_grp type 1
group agc_grp type 2 3
group bot_grip id {bot_ids_str}

{pair_coeff_block_custom(ptbl, binder_scale=binder_scale)}

neighbor 0.15 bin
neigh_modify delay 0 every 1 check yes

compute zmax_agc agc_grp reduce max z
compute zmax_cnf cnf_grp reduce max z
run 0

variable z_agc_top_eq equal $(c_zmax_agc)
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

fix wfloor all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane -0.05 NULL

timestep {dt:.8e}
reset_timestep 0
velocity all set 0.0 0.0 0.0
velocity top_grip set 0.0 0.0 {v_pull:.8f}

fix int_free free_grp nve/bpm/sphere
fix f_bot bot_grip move linear 0.0 0.0 0.0
fix f_top top_grip move linear 0.0 0.0 {v_pull:.8f}

compute fz_top top_grip reduce sum fz
compute fz_bot bot_grip reduce sum fz
compute z_tb top_band reduce ave z
compute z_bb bot_band reduce ave z
compute z_tg top_grip reduce ave z
compute nb_at all nbond/atom
compute nb_tot all reduce sum c_nb_at

run 0
variable z_tb0 equal $(c_z_tb)
variable z_bb0 equal $(c_z_bb)
variable z_tg0 equal $(c_z_tg)
variable disp_band equal "(c_z_tb - c_z_bb) - (v_z_tb0 - v_z_bb0)"
variable disp_grip equal "c_z_tg - v_z_tg0"
variable F_top equal "-c_fz_top"
variable F_bot equal "c_fz_bot"
variable nb_live equal "0.5 * c_nb_tot"
variable t_us equal "step * dt"

fix ftrace all print 200 "$(step) ${{t_us}} ${{disp_band}} ${{disp_grip}} ${{F_top}} ${{F_bot}} $(ke) ${{nb_live}}" file pull_trace.txt screen no title "step time_us disp_band_um disp_grip_um F_top_nN F_bot_nN ke nbonds"

compute ploc all property/local patom1 patom2 ptype1 ptype2
compute pdat all pair/local dist force
dump dpair all local 2000 pairs.dump index c_ploc[1] c_ploc[2] c_ploc[3] c_ploc[4] c_pdat[1] c_pdat[2]
dump datom all custom {n_chunk_steps} atoms_key.dump id type x y z

thermo 20000
thermo_style custom step v_disp_grip v_F_top v_nb_live ke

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
  if "${{peak_seen}} == 1 && ${{dg_now}} >= 0.20 && ${{abs_ft}} < 15.0" then &
    "variable zero_streak equal ${{zs_val}}" &
  else &
    "variable zero_streak equal 0"
  if "${{zero_streak}} >= 2" then "jump SELF pull_done"
next c
jump SELF pull_loop
label pull_done
print "PULL_DONE final_step=$(step) final_disp_grip=$(v_disp_grip) final_disp_band=$(v_disp_band) final_F_top=$(v_F_top) final_nb=$(v_nb_live)"
"""
        (tdir / "in.pull_bonded").write_text(deck, encoding="utf-8")
        t0 = time.perf_counter()
        proc = subprocess.run([lmp_bin, "-log", "none", "-in", "in.pull_bonded"], cwd=td, capture_output=True, text=True)
        wall = time.perf_counter() - t0
        if proc.returncode != 0:
            raise RuntimeError(f"Stage 2B {case_id} failed (rc={proc.returncode}):\n{proc.stdout[-2500:]}\n{proc.stderr[-1000:]}")
        return postprocess_pull(spec, bed, ptbl, prep["states"], tdir, out_dir, wall, bond_stats=bond_stats)


def build_stage2_specs() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    base_none_note = (
        "계면·Ag-C 결합제 없음 (binder=none, VGCF 내부 CNF-CNF 28교차점 탄성 골격 결합); "
        "실제 입자 1:1 (축척 없음); CNF W_CC 흑연 기저면 한정; "
        "LAMMPS jkr 힘 제어 이탈점 절단 (F_pull 1.000x · 고정변위 JKR 일 대비 0.6931x)"
    )
    specs_2a = [
        {
            "case_id": "S2_W370_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0,
            "mode": "B", "binder": "none", "seed": 101, "velocity_mps": 0.10,
            "W_scenario": "EXP_CC_0p370_AgC_0p493", "W_CC_Jm2": 0.370, "W_AgC_Jm2": 0.493,
            "W_label": "EXP_Wang2015_CC_0.370_mixed_method_ratio__graphite3L_AgC_0.493",
            "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "E_Ag_GPa": 20.0,
            "limits_note": "W_CC=0.370 (Wang 2015 · 방법이 섞인 비 라벨); " + base_none_note,
        },
        {
            "case_id": "S2_W370_mold20_B_s101", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0,
            "mode": "B", "binder": "none", "seed": 101, "velocity_mps": 0.10,
            "W_scenario": "EXP_CC_0p370_AgC_0p493", "W_CC_Jm2": 0.370, "W_AgC_Jm2": 0.493,
            "W_label": "EXP_Wang2015_CC_0.370_mixed_method_ratio__graphite3L_AgC_0.493",
            "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "E_Ag_GPa": 20.0,
            "limits_note": "W_CC=0.370 (Wang 2015 · 방법이 섞인 비 라벨); 몰드 150->20->0 경로; " + base_none_note,
        },
        {
            "case_id": "S2_W3body_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0,
            "mode": "B", "binder": "none", "seed": 101, "velocity_mps": 0.10,
            "W_scenario": "DFT_3body_CC_0p257_AgC_0p378", "W_CC_Jm2": 0.257, "W_AgC_Jm2": 0.378,
            "W_label": "DFT_3body_CC_0.257__AgC_0.378_sensitivity",
            "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "E_Ag_GPa": 20.0,
            "limits_note": "DFT 3체 하한 민감도 (W_CC=0.257, W_AgC=0.378); " + base_none_note,
        },
        {
            "case_id": "S2_pouch2_B_s101", "pressure_branch": "pouch", "P_form_MPa": 2.0, "P_oper_MPa": 2.0,
            "mode": "B", "binder": "none", "seed": 101, "velocity_mps": 0.10,
            "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493,
            "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
            "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "E_Ag_GPa": 20.0,
            "limits_note": "파우치 2 MPa 구동압 (CNF 라미네이션 없음); " + base_none_note,
        },
        {
            "case_id": "S2_modeA_pouch1_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0,
            "mode": "A", "binder": "none", "seed": 101, "velocity_mps": 0.10,
            "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493,
            "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
            "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "E_Ag_GPa": 20.0,
            "limits_note": "방식 A (1 MPa 건 채 당김 · sigma -1 MPa 출발, G_DEM=인장구간만 적분); " + base_none_note,
        },
        {
            "case_id": "S2_modeA_mold20_s101", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0,
            "mode": "A", "binder": "none", "seed": 101, "velocity_mps": 0.10,
            "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493,
            "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
            "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "E_Ag_GPa": 20.0,
            "limits_note": "방식 A (몰드 150->20 건 채 당김 · sigma -20 MPa 출발, G_DEM=인장구간만 적분); " + base_none_note,
        },
        {
            "case_id": "S2_Esoft_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0,
            "mode": "B", "binder": "none", "seed": 101, "velocity_mps": 0.10,
            "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493,
            "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
            "E_CB_GPa": 2.0, "E_CNF_GPa": 2.0, "E_Ag_GPa": 2.0,
            "limits_note": "연화 탄성률 민감도 (E_CB=E_CNF_perp=E_Ag=2 GPa 가정 [미확인]); " + base_none_note,
        },
    ]

    def bind_note(scale: float, branch_txt: str) -> str:
        return (
            f"결합제 포함 (binder=bonds, 강도 {scale:g}x, LAMMPS bpm/rotational 영구 파단 결합 · 45 C SBR/PVDF 물성 가정 [미확인] · 0.1x-10x 민감도 대역); "
            f"{branch_txt}; 실제 입자 1:1; CNF W_CC=0.332 흑연 기저면 한정; "
            "LAMMPS jkr 힘 제어 이탈점 절단 (F_pull 1.000x · 고정변위 JKR 일 대비 0.6931x)"
        )

    specs_2b = [
        {
            "case_id": "S2_bind0p1x_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0,
            "mode": "B", "binder": "bonds", "binder_scale": 0.1, "seed": 101, "velocity_mps": 0.10,
            "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493,
            "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
            "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "E_Ag_GPa": 20.0,
            "limits_note": bind_note(0.1, "파우치 1->0 방식 B"),
        },
        {
            "case_id": "S2_bind1x_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0,
            "mode": "B", "binder": "bonds", "binder_scale": 1.0, "seed": 101, "velocity_mps": 0.10,
            "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493,
            "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
            "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "E_Ag_GPa": 20.0,
            "limits_note": bind_note(1.0, "파우치 1->0 방식 B"),
        },
        {
            "case_id": "S2_bind10x_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0,
            "mode": "B", "binder": "bonds", "binder_scale": 10.0, "seed": 101, "velocity_mps": 0.10,
            "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493,
            "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
            "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "E_Ag_GPa": 20.0,
            "limits_note": bind_note(10.0, "파우치 1->0 방식 B"),
        },
        {
            "case_id": "S2_bind1x_mold20_B_s101", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0,
            "mode": "B", "binder": "bonds", "binder_scale": 1.0, "seed": 101, "velocity_mps": 0.10,
            "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493,
            "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
            "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "E_Ag_GPa": 20.0,
            "limits_note": bind_note(1.0, "몰드 150->20->0 방식 B"),
        },
        {
            "case_id": "S2_bind10x_mold20_B_s101", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0,
            "mode": "B", "binder": "bonds", "binder_scale": 10.0, "seed": 101, "velocity_mps": 0.10,
            "W_scenario": "DFT_CC_0p332_AgC_0p493", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493,
            "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
            "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0, "E_Ag_GPa": 20.0,
            "limits_note": bind_note(10.0, "몰드 150->20->0 방식 B"),
        },
    ]
    return specs_2a, specs_2b


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lmp", default=os.environ.get("LAMMPS_BIN", "lmp_serial"))
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--workers", type=int, default=10)
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    specs_2a, specs_2b = build_stage2_specs()
    t_all = time.perf_counter()

    results_by_id: dict[str, dict[str, Any]] = {}
    with tempfile.TemporaryDirectory(prefix="s2_prep_") as prep_root:
        proot = Path(prep_root)
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            # Launch all 7 Block 2A runs + 2 Block 2B eq_zero preps simultaneously!
            futs_2a = {ex.submit(run_block2a_case, sp, args.lmp, out_dir): sp["case_id"] for sp in specs_2a}
            fut_prep_pouch = ex.submit(prepare_eq_zero_for_bonds, "pouch", 1.0, 1.0, 101, args.lmp, proot / "pouch_s101")
            fut_prep_mold = ex.submit(prepare_eq_zero_for_bonds, "mold", 150.0, 20.0, 101, args.lmp, proot / "mold_s101")

            futs_2b: dict[concurrent.futures.Future, str] = {}
            pending: set[concurrent.futures.Future] = set(futs_2a.keys()) | {fut_prep_pouch, fut_prep_mold}
            while pending:
                done, pending = concurrent.futures.wait(pending, return_when=concurrent.futures.FIRST_COMPLETED)
                for fut in done:
                    if fut is fut_prep_pouch:
                        prep_p = fut.result()
                        print(f"[PREP DONE] pouch_s101 ({len(prep_p['touch_pairs'])} touch pairs, {prep_p['prep_wall_s']:.1f}s)", flush=True)
                        for sp in specs_2b:
                            if sp["pressure_branch"] == "pouch":
                                f2 = ex.submit(run_block2b_case, sp, prep_p, args.lmp, out_dir)
                                futs_2b[f2] = sp["case_id"]
                                pending.add(f2)
                    elif fut is fut_prep_mold:
                        prep_m = fut.result()
                        print(f"[PREP DONE] mold_s101 ({len(prep_m['touch_pairs'])} touch pairs, {prep_m['prep_wall_s']:.1f}s)", flush=True)
                        for sp in specs_2b:
                            if sp["pressure_branch"] == "mold":
                                f2 = ex.submit(run_block2b_case, sp, prep_m, args.lmp, out_dir)
                                futs_2b[f2] = sp["case_id"]
                                pending.add(f2)
                    else:
                        cid = futs_2a.get(fut) or futs_2b[fut]
                        res = fut.result()
                        results_by_id[cid] = res
                        ckpt_dir = out_dir / "_ckpt"
                        ckpt_dir.mkdir(exist_ok=True)
                        (ckpt_dir / f"{cid}.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
                        extra = f", broken={res.get('nbonds_broken')}" if "nbonds_broken" in res else f", sig0={res['sigma_start_MPa']:.2f}"
                        print(
                            f"[DONE] {cid}: Pform={res['P_form_achieved_MPa']:.1f}, Poper={res['P_oper_achieved_MPa']:.1f} | "
                            f"sigma_max={res['sigma_max_MPa']:.4f} MPa, G_dem={res['G_dem_J_m2']:.5f} (grip={res['G_dem_grip_J_m2']:.5f}) J/m2, "
                            f"n_inter0={res['n_contacts_interlayer_start']}, break={res['break_location']}{extra}, wall={res['wall_s']}s",
                            flush=True,
                        )

    ordered = [results_by_id[sp["case_id"]] for sp in (specs_2a + specs_2b)]

    # Write Letter 3 §5 exact 35-column `peel_summary.csv` (24 rows = 12 runs x 2 delta_f_def)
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
                "vel_half_rel_diff_pct": "", "limits_note": r["limits_note"],
            })
    with (out_dir / "peel_summary.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=summary_cols)
        w.writeheader()
        w.writerows(csv_rows)

    summary_json = {
        "total_wall_s": round(time.perf_counter() - t_all, 2),
        "n_runs": len(ordered),
        "runs": ordered,
    }
    (out_dir / "stage2_summary.json").write_text(json.dumps(summary_json, indent=2) + "\n", encoding="utf-8")
    print(f"[STAGE 2 COMPLETE] n_runs={len(ordered)}, total_wall_s={summary_json['total_wall_s']}")


if __name__ == "__main__":
    main()
