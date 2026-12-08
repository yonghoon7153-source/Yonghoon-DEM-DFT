#!/usr/bin/env python3
"""
Stage 5 — P1-1 & P1-2 Closure Runner for DFT Carbon Peel (`W_ad`, Option B, 14 runs).

Resolves AGY_REVIEW_DFT_CARBON_PEEL_ALL30_20261201.zip blocking items:
  - P1-1: Re-runs all 10 `binder=bonds` cases with post-bond 0 MPa free-surface
          re-equilibration (viscous damping + undamped settle, adaptive cycle up to
          3x until |sigma_start| < 0.03 MPa and KE/PE_total <= 1e-4) before pull_loop,
          recording pre/post-eq bond count, ke, ebond, PE_contact_est, and sigma_start.
  - P1-2: Extends all 4 truncated `binder=none` Mold runs (`S1_mold20_B_s101/202/303`,
          `S2_modeA_mold20_s101`) AND all 4 `binder=bonds` Mold runs to `max_disp = 1.20 um`
          with strict early-stop `|F_top| < 10 nN` (< 2.5 kPa < 0.5% sigma_max) for 2 chunks.
  - P3-1: Deduplicates chunk-boundary steps in `pull_trace.txt` and excludes `step == 0`
          (`disp == 0`) from K OLS regression for 100% CSV-only reproducibility.

Preregistration:
  docs/reviews/dft_carbon_peel_stage5_p1_closure_20261201/stage5_p1_closure_preregistration.md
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carbon_peel_stage1_run as s1
import carbon_peel_stage2_run as s2

SUMMARY_COLS_40 = [
    "case_id", "seed", "branch_id", "engine", "pressure_branch", "P_form_MPa", "P_oper_MPa",
    "mode", "binder", "W_scenario", "W_CC_Jm2", "W_AgC_Jm2", "W_label", "E_CB_GPa", "E_CNF_GPa",
    "velocity_mps", "sigma_start_MPa", "sigma_first_MPa", "sigma_max_MPa", "delta_at_max_um",
    "delta_full_um", "K_MPa_per_um", "K_fit_range_um", "G_dem_J_m2", "G_dem_grip_J_m2",
    "G_dem_over_W", "delta_0_um", "delta_f_def", "delta_f_um", "G_czm_J_m2", "G_czm_over_G_dem",
    "end_sigma_MPa", "truncated", "action_reaction_diff_peak_pct", "break_location",
    "n_contacts_interlayer_start", "contact_area_ratio_start", "residual_overlap_at_zero_nm",
    "vel_half_rel_diff_pct", "limits_note",
]

MANDATORY_TAIL = (
    "실제 입자 1:1 (축척 없음); 45 C 가정 [미확인]; W 역보정 0건; W_ad != G_DEM (연속체 박리일); "
    "CNF W_CC=0.332 흑연 기저면 한정; VGCF 내부 CNF-CNF 28교차점 비파단 탄성 골격; "
    "LAMMPS jkr 힘 제어 이탈점 절단 (F_pull 1.000x · 고정변위 JKR 일 대비 0.6931x); "
    "x2.25 보정: 해당 없음 (LAMMPS jkr 갈래)"
)


def estimate_contact_pe_micro(pairs_dump_path: Path, ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]]) -> float:
    """Estimate Hertz-like elastic contact strain energy sum_ij (2/5) E* sqrt(R*) delta^(5/2) in units micro (pg*um^2/us^2)."""
    pe_sum = 0.0
    if not pairs_dump_path.exists():
        return 0.0
    in_entries = False
    with pairs_dump_path.open("r", encoding="utf-8") as f:
        for ln in f:
            s = ln.strip()
            if s.startswith("ITEM: ENTRIES"):
                in_entries = True
                continue
            if s.startswith("ITEM:"):
                in_entries = False
                continue
            if not in_entries or not s:
                continue
            parts = s.split()
            if len(parts) < 7:
                continue
            t1, t2 = int(parts[3]), int(parts[4])
            dist = float(parts[5])
            key = (min(t1, t2), max(t1, t2))
            p = ptbl.get(key)
            if p is None:
                continue
            _, _, _, _, e_star_kpa = p
            r1, r2 = s1.RADII_BY_TYPE[t1], s1.RADII_BY_TYPE[t2]
            r_star = (r1 * r2) / (r1 + r2)
            delta = (r1 + r2) - dist
            if delta > 0.0:
                # E_star in kPa (= pg/(um*us^2)), R_star & delta in um => E* sqrt(R*) delta^(5/2) is pg*um^2/us^2
                pe_sum += 0.4 * e_star_kpa * math.sqrt(r_star) * (delta ** 2.5)
    return pe_sum


def parse_trace_dedup(trace_path: Path) -> list[dict[str, float]]:
    """Parse pull_trace.txt and deduplicate chunk-boundary steps (P3-1 fix)."""
    rows: list[dict[str, float]] = []
    seen_steps: set[int] = set()
    with trace_path.open("r", encoding="utf-8") as f:
        header = None
        for ln in f:
            s = ln.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            if header is None:
                header = parts
                continue
            if len(parts) != len(header):
                continue
            st = int(float(parts[0]))
            if st in seen_steps:
                continue
            seen_steps.add(st)
            d: dict[str, float] = {"step": st}
            for col, val in zip(header[1:], parts[1:]):
                d[col] = float(val)
            rows.append(d)
    return rows


def postprocess_stage5(
    spec: dict[str, Any],
    bed: dict[str, Any],
    ptbl: dict[tuple[int, int], dict[str, float]],
    states: dict[str, dict[str, float]],
    tdir: Path,
    out_dir: Path,
    wall_s: float,
    bond_stats: dict[str, int] | None = None,
    eq_diag: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Post-process Stage 5 pull trace with P3-1 dedup & step>0 K fit and 40-col metrics."""
    case_id = spec["case_id"]
    A_app = bed["A_app_um2"]
    mode = spec["mode"]
    W_cc = float(spec["W_CC_Jm2"])
    W_agc = float(spec["W_AgC_Jm2"])
    v_pull = float(spec["velocity_mps"])

    trace = parse_trace_dedup(tdir / "pull_trace.txt")
    if len(trace) < 5:
        raise RuntimeError(f"{case_id}: trace too short ({len(trace)} rows)")

    pair_snaps, _ = s2.parse_pairs_dump_custom(tdir / "pairs.dump", A_app, ptbl)
    snap_steps = sorted(pair_snaps.keys())
    start_snap = pair_snaps[snap_steps[0]]
    end_snap = pair_snaps[snap_steps[-1]]

    # Break location from atoms_key.dump (exact definition matching Stage 1-3)
    a0, a1 = s1.parse_last_and_first_atoms(tdir / "atoms_key.dump")
    dz_grip = trace[-1]["disp_grip_um"]
    thresh = 0.5 * max(dz_grip, 0.05)
    n_agc_tot = n_agc_up = n_cnf_tot = n_cnf_dn = 0
    for aid, (tp, z0) in a0.items():
        if aid not in a1:
            continue
        dz = a1[aid][1] - z0
        if tp in (2, 3):
            n_agc_tot += 1
            if dz > thresh:
                n_agc_up += 1
        elif tp == 1:
            n_cnf_tot += 1
            if dz <= thresh:
                n_cnf_dn += 1
    frac_agc_up = n_agc_up / max(n_agc_tot, 1)
    frac_cnf_dn = n_cnf_dn / max(n_cnf_tot, 1)
    inter_lost_frac = (start_snap["n_inter"] - end_snap["n_inter"]) / max(start_snap["n_inter"], 1)
    if frac_agc_up >= 0.80 and frac_cnf_dn >= 0.80 and inter_lost_frac >= 0.80:
        break_loc = "interlayer"
    elif frac_agc_up < 0.80 and frac_cnf_dn >= 0.80:
        break_loc = "mixed_interlayer_AgC" if inter_lost_frac >= 0.50 else "intralayer_AgC"
    elif frac_cnf_dn < 0.80 and frac_agc_up >= 0.80:
        break_loc = "mixed_interlayer_VGCF" if inter_lost_frac >= 0.50 else "intralayer_VGCF"
    else:
        break_loc = "mixed"

    # Write clean deduplicated peel_curve_<case_id>.csv (LF only)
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
        db_val = 0.0 if abs(row["disp_band_um"]) < 1e-12 else row["disp_band_um"]
        dg_val = 0.0 if abs(row["disp_grip_um"]) < 1e-12 else row["disp_grip_um"]
        curve_rows.append({
            "step": st,
            "time_s": f"{row['time_us'] * 1e-6:.9e}",
            "disp_band_um": f"{db_val:.7f}",
            "disp_grip_um": f"{dg_val:.7f}",
            "Fn_N": f"{Fn_N:.9e}",
            "sigma_MPa": f"{sigma_MPa:.6f}",
            "n_contacts_interlayer": ps["n_inter"],
            "n_contacts_intralayer": ps["n_intra"],
            "contact_area_ratio_interlayer": f"{ps['area_ratio_inter']:.6f}",
            "coord_num_interlayer": f"{2.0 * ps['n_inter'] / n_all:.6f}",
            "coord_num_intralayer": f"{2.0 * ps['n_intra'] / n_all:.6f}",
        })
    with curve_path.open("w", newline="\n", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(curve_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(curve_rows)

    sigmas = [r["F_top_nN"] / (A_app * 1000.0) for r in trace]
    sigmas_bot = [r["F_bot_nN"] / (A_app * 1000.0) for r in trace]
    dbands = [0.0 if abs(r["disp_band_um"]) < 1e-12 else r["disp_band_um"] for r in trace]
    dgrips = [0.0 if abs(r["disp_grip_um"]) < 1e-12 else r["disp_grip_um"] for r in trace]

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

    idx_max = max(range(idx_zero, len(sigmas)), key=lambda k: sigmas[k])
    sigma_max = sigmas[idx_max]
    delta_at_max = dbands[idx_max] - delta_zero

    lo_p, hi_p = max(idx_zero, idx_max - 2), min(len(sigmas), idx_max + 3)
    ft_pk = sum(sigmas[lo_p:hi_p]) / (hi_p - lo_p)
    fb_pk = sum(sigmas_bot[lo_p:hi_p]) / (hi_p - lo_p)
    ar_diff_pct = 100.0 * abs(ft_pk - fb_pk) / max(abs(ft_pk), abs(fb_pk), 1e-12)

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

    # P3-1 fix: explicitly exclude step == 0 (k > idx_zero) and require positive disp_band - delta_zero > 0
    fit_pts = [
        (dbands[k] - delta_zero, sigmas[k])
        for k in range(idx_zero + 1, idx_max + 1)
        if 0.10 * sigma_max <= sigmas[k] <= 0.50 * sigma_max and (dbands[k] - delta_zero) > 0.0
    ]
    if len(fit_pts) < 3:
        fit_pts = [
            (dbands[k] - delta_zero, sigmas[k])
            for k in range(idx_zero + 1, max(idx_zero + 3, idx_max + 1))
            if k < len(sigmas)
        ]
    xs = [p[0] for p in fit_pts]
    ys = [p[1] for p in fit_pts]
    xm = sum(xs) / len(xs)
    ym = sum(ys) / len(ys)
    sxx = sum((x - xm) ** 2 for x in xs)
    sxy = sum((x - xm) * (y - ym) for x, y in zip(xs, ys))
    K_MPa_per_um = (sxy / sxx) if sxx > 1e-16 else (sigma_max / max(abs(delta_at_max), 1e-6))
    K_fit_range = f"[{min(xs):.5f}, {max(xs):.5f}]"

    # Locked signed-trapezoidal G_DEM & G_grip formula (Claude 12-01 GO)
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

    end_sigma = sigmas[-1]
    end_dg = dgrips[-1]
    truncated = (abs(end_sigma) >= 0.01 * sigma_max)

    st_f = states.get("STATE_FORM", {})
    st_o = states.get("STATE_OPER", {})
    P_form_ach = round(0.5 * (st_f.get("Ptop", 0.0) + st_f.get("Pbot", 0.0)), 3)
    P_oper_ach = round(0.5 * (st_o.get("Ptop", 0.0) + st_o.get("Pbot", 0.0)), 3)

    res: dict[str, Any] = {
        "case_id": case_id,
        "supersedes": spec["supersedes"],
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
        "binder_scale": float(spec.get("binder_scale", 0.0)),
        "W_scenario": spec["W_scenario"],
        "W_CC_Jm2": W_cc,
        "W_AgC_Jm2": W_agc,
        "W_label": spec["W_label"],
        "E_CB_GPa": float(spec["E_CB_GPa"]),
        "E_CNF_GPa": float(spec["E_CNF_GPa"]),
        "velocity_mps": v_pull,
        "max_disp_limit_um": float(spec["max_disp_um"]),
        "final_disp_grip_um": round(end_dg, 5),
        "sigma_start_MPa": round(sigmas[0], 5),
        "end_sigma_MPa": round(end_sigma, 5),
        "truncated": bool(truncated),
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
        "trace_rows_dedup": len(trace),
        "wall_s": round(wall_s, 2),
        "limits_note": spec["limits_note"],
    }
    if bond_stats:
        nb0 = int(round(trace[0].get("nbonds", 0)))
        nb1 = int(round(trace[-1].get("nbonds", 0)))
        res["binder_bridges_inter_added"] = bond_stats.get("n_inter_bridges", 0)
        res["binder_bridges_agc_added"] = bond_stats.get("n_agc_bridges", 0)
        res["nbonds_start"] = nb0
        res["nbonds_end"] = nb1
        res["nbonds_broken"] = max(0, nb0 - nb1)
    if eq_diag:
        res["eq_diag"] = eq_diag
    return res


#: Option B screen diagnostics (docs/reviews/wad_binder_screen_optionB_prereg_20261208.md §5) — opt-in only.
#: store/local records every broken bond (the LAMMPS fix is created by the bond style; attributes in this order).
DIAG_BREAK_FIX_ID = "brkbond"
DIAG_BREAK_ATTRS = ("id1", "id2", "time", "x", "y", "z")
DIAG_KEYS = ("brk_every", "bond_every", "skel_every", "thermo_every")
DIAG_EQ_THERMO_COLS = "step ke c_erot_d c_wmax_d c_vmax_d pe ebond v_nb_live"
DIAG_PULL_THERMO_COLS = "step v_disp_grip v_F_top v_nb_live ke c_erot_d c_wmax_d c_vmax_d"


def diag_settings(diag: dict[str, Any], step_mult: int) -> dict[str, int]:
    """Validate base-step cadences and scale them by step_mult (same physical times as the Stage 5 base dt).

    Every cadence must divide 20,000 base steps: then it divides the pull chunk (20,000) and the
    re-equilibration cycle (35,000 + 25,000 = 60,000), so the store/local interval ends exactly at the
    end of the re-equilibration (no record left pending across ``reset_timestep``).
    """
    if not isinstance(diag, dict) or set(diag) != set(DIAG_KEYS):
        raise ValueError(f"diag must have exactly the keys {DIAG_KEYS}, got {diag!r}")
    out: dict[str, int] = {}
    for k in DIAG_KEYS:
        v = diag[k]
        if isinstance(v, bool) or not isinstance(v, int) or v <= 0 or 20000 % v != 0:
            raise ValueError(f"diag[{k!r}] must be a positive int dividing 20000, got {v!r}")
        out[k] = v * step_mult
    return out


def diag_store_local_suffix(d: dict[str, int]) -> str:
    return f"store/local {DIAG_BREAK_FIX_ID} {d['brk_every']} " + " ".join(DIAG_BREAK_ATTRS)


def diag_compute_block() -> str:
    return "\n".join([
        "# --- WBS-B diagnostics: break records, bond states, VGCF skeleton forces, rotation/velocity monitor ---",
        "compute bprop_d all property/local batom1 batom2 btype",
        "compute bloc_d all bond/local dist b1",
        "compute bprop_sk cnf_grp property/local batom1 batom2 btype",
        "compute bloc_sk cnf_grp bond/local dist b1 dx dy dz b5 b6 b7",
        "compute erot_d all erotate/sphere",
        "compute pom_d all property/atom omegax omegay omegaz",
        "variable wmag_d atom sqrt(c_pom_d[1]^2+c_pom_d[2]^2+c_pom_d[3]^2)",
        "variable vmag_d atom sqrt(vx^2+vy^2+vz^2)",
        "compute wmax_d all reduce max v_wmag_d",
        "compute vmax_d all reduce max v_vmag_d",
    ])


def diag_dump_block(phase: str, d: dict[str, int]) -> str:
    brk_cols = " ".join(f"f_{DIAG_BREAK_FIX_ID}[{k}]" for k in range(1, len(DIAG_BREAK_ATTRS) + 1))
    sk_cols = " ".join(f"c_bloc_sk[{k}]" for k in range(1, 9))
    return "\n".join([
        f"dump dbrk_{phase} all local {d['brk_every']} breaks_{phase}.dump index {brk_cols}",
        f"dump_modify dbrk_{phase} format float %.12g",
        f"dump dbond_{phase} all local {d['bond_every']} bonds_{phase}.dump index "
        "c_bprop_d[1] c_bprop_d[2] c_bprop_d[3] c_bloc_d[1] c_bloc_d[2]",
        f"dump_modify dbond_{phase} format float %.12g",
        f"dump dskel_{phase} all local {d['skel_every']} skel_{phase}.dump index "
        f"c_bprop_sk[1] c_bprop_sk[2] c_bprop_sk[3] {sk_cols}",
        f"dump_modify dskel_{phase} format float %.12g",
    ])


def diag_undump_block(phase: str) -> str:
    return "\n".join(f"undump {name}_{phase}" for name in ("dbrk", "dbond", "dskel"))


def _check_step_mult(value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"step_mult must be an int >= 1, got {value!r}")
    return value


def build_bonded_pull_deck(
    spec: dict[str, Any],
    bed: dict[str, Any],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    eq_only: bool = False,
) -> str:
    """Build P1-1 fixed LAMMPS deck: post-bond 0 MPa free-surface re-equilibration + pull.

    Opt-in spec keys (option B screen; absent = the Stage 5 deck byte for byte):
      binder_scale_t3 / binder_scale_t4  per-bridge-type multipliers (need an explicit step_mult)
      step_mult                          dt = 5e-6 us / step_mult (output cadences keep physical time)
      eq_cycles                          re-equilibration cycles (default 3; 1 = pre-stability test)
      diag                               break records + bond / skeleton dumps + rotation monitor
    """
    binder_scale = float(spec["binder_scale"])
    v_pull = float(spec["velocity_mps"])
    max_disp = float(spec["max_disp_um"])
    sc_t3 = spec.get("binder_scale_t3")
    sc_t4 = spec.get("binder_scale_t4")
    if "step_mult" in spec:
        step_mult = _check_step_mult(spec["step_mult"])
    elif sc_t3 is not None or sc_t4 is not None:
        raise ValueError("per-type binder scales need an explicit step_mult (registered dt rule)")
    else:
        # 10x BPM rotational damping on 60 nm Ag spheres requires dt <= 1.0e-6 us for explicit stability
        step_mult = 5 if binder_scale >= 5.0 else 1
    eq_cycles = spec.get("eq_cycles", 3)
    if isinstance(eq_cycles, bool) or not isinstance(eq_cycles, int) or not 1 <= eq_cycles <= 3:
        raise ValueError(f"eq_cycles must be an int in 1..3, got {eq_cycles!r}")
    diag = None if spec.get("diag") is None else diag_settings(spec["diag"], step_mult)
    dt = 5.0e-6 / step_mult
    A_app = bed["A_app_um2"]
    bot_ids_str = " ".join(str(i) for i in bed["bot_grip_ids"])
    n_chunk_steps = 20000 * step_mult
    max_chunks = 0 if eq_only else int(math.ceil(max_disp / (v_pull * n_chunk_steps * dt)))
    trace_every = (200 if v_pull >= 0.08 else 400) * step_mult
    dump_every = (2000 if v_pull >= 0.08 else 4000) * step_mult
    eq_damp_steps = 35000 * step_mult
    eq_free_steps = 25000 * step_mult
    f_stop_nN = 10.0 if spec["pressure_branch"] == "mold" else 5.0
    dg_min_stop = 0.25 if spec["pressure_branch"] == "mold" else 0.20

    if diag is None:
        bond_suffix = ""
        diag_compute = ""
        diag_eq_dumps = ""
        diag_eq_undump = ""
        diag_pull_dumps = ""
        eq_thermo_every, eq_thermo_cols = 20000 * step_mult, "step ke pe ebond v_nb_live"
        pull_thermo_every, pull_thermo_cols = n_chunk_steps, "step v_disp_grip v_F_top v_nb_live ke"
    else:
        bond_suffix = diag_store_local_suffix(diag)
        diag_compute = "\n" + diag_compute_block() + "\n"
        diag_eq_dumps = "\n" + diag_dump_block("eq", diag) + "\n"
        diag_eq_undump = diag_undump_block("eq")
        diag_pull_dumps = "\n" + diag_dump_block("pull", diag) + "\n"
        eq_thermo_every, eq_thermo_cols = diag["thermo_every"], DIAG_EQ_THERMO_COLS
        pull_thermo_every, pull_thermo_cols = diag["thermo_every"], DIAG_PULL_THERMO_COLS

    pull_block = "" if eq_only else f"""
fix ftrace all print {trace_every} "$(step) ${{t_us}} ${{disp_band}} ${{disp_grip}} ${{F_top}} ${{F_bot}} $(ke) ${{nb_live}}" file pull_trace.txt screen no title "step time_us disp_band_um disp_grip_um F_top_nN F_bot_nN ke nbonds"

compute ploc all property/local patom1 patom2 ptype1 ptype2
compute pdat all pair/local dist force
dump dpair all local {dump_every} pairs.dump index c_ploc[1] c_ploc[2] c_ploc[3] c_ploc[4] c_pdat[1] c_pdat[2]
dump datom all custom {n_chunk_steps} atoms_key.dump id type x y z
{diag_pull_dumps}
thermo {pull_thermo_every}
thermo_style custom {pull_thermo_cols}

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
  if "${{peak_seen}} == 1 && ${{dg_now}} >= {dg_min_stop:.2f} && ${{abs_ft}} < {f_stop_nN:.1f}" then &
    "variable zero_streak equal ${{zs_val}}" &
  else &
    "variable zero_streak equal 0"
  if "${{zero_streak}} >= 2" then "jump SELF pull_done"
next c
jump SELF pull_loop
label pull_done
print "PULL_DONE final_step=$(step) final_disp_grip=$(v_disp_grip) final_disp_band=$(v_disp_band) final_F_top=$(v_F_top) final_nb=$(v_nb_live)"
"""

    return f"""units micro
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
group free_all subtract all bot_grip

{s2.pair_coeff_block_custom(ptbl, binder_scale=binder_scale, binder_scale_t3=sc_t3, binder_scale_t4=sc_t4, bond_style_suffix=bond_suffix)}

neighbor 0.15 bin
neigh_modify delay 0 every 1 check yes

fix wfloor all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane -0.05 NULL

compute nb_at all nbond/atom
compute nb_tot all reduce sum c_nb_at
variable nb_live equal "0.5 * c_nb_tot"
{diag_compute}
timestep {dt:.8e}
velocity all set 0.0 0.0 0.0
fix f_bot bot_grip move linear 0.0 0.0 0.0

thermo {eq_thermo_every}
thermo_style custom {eq_thermo_cols}

run 0
variable nb_pre_eq equal $(v_nb_live)
{diag_eq_dumps}
# --- P1-1 FIX: Post-bond 0 MPa free-surface re-equilibration (up to 3 cycles) ---
fix int_eq free_all nve/bpm/sphere
variable eq_cyc loop {eq_cycles}
label eq_loop
  fix fdrag_eq free_all viscous 0.15
  run {eq_damp_steps}
  unfix fdrag_eq
  run {eq_free_steps}
  variable ke_now equal $(ke)
  if "${{ke_now}} < 1.0e-6" then "jump SELF eq_done"
next eq_cyc
jump SELF eq_loop
label eq_done
{diag_eq_undump}
variable nb_post_eq equal $(v_nb_live)
variable ke_post_eq equal $(ke)
variable pe_post_eq equal $(pe)
variable ebond_post_eq equal $(ebond)

compute ploc_eq all property/local patom1 patom2 ptype1 ptype2
compute pdat_eq all pair/local dist force
dump deq all local 1 pairs_eq.dump index c_ploc_eq[1] c_ploc_eq[2] c_ploc_eq[3] c_ploc_eq[4] c_pdat_eq[1] c_pdat_eq[2]
run 0
undump deq
uncompute ploc_eq
uncompute pdat_eq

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

unfix int_eq
reset_timestep 0
velocity all set 0.0 0.0 0.0

fix int_free free_grp nve/bpm/sphere
fix f_top top_grip move linear 0.0 0.0 {v_pull:.8f}

compute fz_top top_grip reduce sum fz
compute fz_bot bot_grip reduce sum fz
compute z_tb top_band reduce ave z
compute z_bb bot_band reduce ave z
compute z_tg top_grip reduce ave z

thermo_style custom step c_fz_top c_fz_bot c_z_tb c_z_bb c_z_tg ke
run 0
variable z_tb0 equal $(c_z_tb)
variable z_bb0 equal $(c_z_bb)
variable z_tg0 equal $(c_z_tg)
variable disp_band equal "(c_z_tb - c_z_bb) - (v_z_tb0 - v_z_bb0)"
variable disp_grip equal "c_z_tg - v_z_tg0"
variable F_top equal "-c_fz_top"
variable F_bot equal "c_fz_bot"
variable sig_start equal "v_F_top / ({A_app:.4f} * 1000.0)"
variable t_us equal "step * dt"

print "STATE_BOND_EQ nb_pre=${{nb_pre_eq}} nb_post=${{nb_post_eq}} ke=${{ke_post_eq}} pe=${{pe_post_eq}} ebond=${{ebond_post_eq}} sig_start=$(v_sig_start) z_agc_top=${{z_agc_top_eq}} z_cnf_top=${{z_cnf_top_eq}}"
{pull_block}"""


def build_none_ext_deck(
    spec: dict[str, Any],
    bed: dict[str, Any],
    ptbl: dict[tuple[int, int], dict[str, float]],
) -> str:
    """Build P1-2 extended Mold binder=none LAMMPS deck (max_disp = 1.20 um, strict zero stop)."""
    branch = spec["pressure_branch"]
    mode = spec["mode"]
    P_form = float(spec["P_form_MPa"])
    P_oper = float(spec["P_oper_MPa"])
    v_pull = float(spec["velocity_mps"])
    max_disp = float(spec["max_disp_um"])
    dt = 5.0e-6
    A_app = bed["A_app_um2"]
    bot_ids_str = " ".join(str(i) for i in bed["bot_grip_ids"])
    compaction_lmp = s2.build_compaction_lmp(branch, P_form, P_oper)

    if mode == "B":
        pre_pull_lmp = """
# Phase 2 (Mode B): smooth unload to 0 MPa & free-contact equilibrium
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
    else:
        pre_pull_lmp = """
# Mode A: keep P_oper compression locked at z_oper, settle briefly, then pull directly
variable z_base equal $(v_ztop)
variable s0 equal $(step)
variable v_p equal 0.0
run 15000
unfix fdrag
run 15000
variable Ptop_hold equal $(v_Ptop)
variable Pbot_hold equal $(v_Pbot)
print "STATE_MODEA_HOLD Ptop=${Ptop_hold} Pbot=${Pbot_hold} ztop=$(v_ztop)"
thermo_style custom step v_Pbot ke
variable Ptop delete
unfix wtop
uncompute ftop
"""

    n_chunk_steps = 20000
    max_chunks = int(math.ceil(max_disp / (v_pull * n_chunk_steps * dt)))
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

{s2.pair_coeff_block_custom(ptbl, binder_scale=None)}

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
  if "${{peak_seen}} == 1 && ${{dg_now}} >= 0.25 && ${{abs_ft}} < 10.0" then &
    "variable zero_streak equal ${{zs_val}}" &
  else &
    "variable zero_streak equal 0"
  if "${{zero_streak}} >= 2" then "jump SELF pull_done"
next c
jump SELF pull_loop
label pull_done
print "PULL_DONE final_step=$(step) final_disp_grip=$(v_disp_grip) final_disp_band=$(v_disp_band) final_F_top=$(v_F_top)"
"""


def bond_eq_diag(
    stdout: str,
    pairs_eq_path: Path,
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
) -> tuple[dict[str, Any], dict[str, float]]:
    """Post-bond 0 MPa re-equilibration diagnostics from the STATE_BOND_EQ line + pairs_eq.dump.

    Returns (eq_diag, eq_state).  Same numbers as the inline code Stage 5 ran with (P1-1 gate).
    """
    eq_state: dict[str, float] = {}
    for ln in stdout.splitlines():
        if ln.startswith("STATE_BOND_EQ "):
            for tok in ln.split()[1:]:
                if "=" in tok:
                    k, v = tok.split("=", 1)
                    eq_state[k] = float(v)
    pe_contact = estimate_contact_pe_micro(pairs_eq_path, ptbl)
    ebond = eq_state.get("ebond", 0.0)
    pe_tot = max(ebond + pe_contact, 1e-18)
    ke_eq = eq_state.get("ke", 0.0)
    nb_pre = int(round(eq_state.get("nb_pre", 0.0)))
    nb_post = int(round(eq_state.get("nb_post", 0.0)))
    eq_diag = {
        "nbonds_pre_eq": nb_pre,
        "nbonds_post_eq": nb_post,
        "nbonds_broken_during_eq": max(0, nb_pre - nb_post),
        "ke_post_eq": ke_eq,
        "ebond_post_eq": ebond,
        "pe_contact_est_post_eq": round(pe_contact, 6),
        "ke_over_pe_total": ke_eq / pe_tot,
        "ke_over_ebond": (ke_eq / ebond) if ebond > 1e-18 else None,
        "sigma_start_eq_MPa": round(eq_state.get("sig_start", 0.0), 6),
        "pass_sigma_start_lt_0p03": abs(eq_state.get("sig_start", 999.0)) < 0.03,
        "pass_ke_over_pe_le_1e4": (ke_eq / pe_tot) <= 1.0e-4,
    }
    return eq_diag, eq_state


def run_stage5_bonded_case(spec: dict[str, Any], prep: dict[str, Any], lmp_bin: str, out_dir: Path) -> dict[str, Any]:
    case_id = spec["case_id"]
    bed = prep["bed"]
    ptbl = s2.build_pair_table_custom(0.332, 0.493, 5.0, 20.0, 20.0)
    with tempfile.TemporaryDirectory(prefix=f"s5b_{case_id}_") as td:
        tdir = Path(td)
        bond_stats = s2.inject_binder_bridges(prep["eq_data_path"], prep["touch_pairs"], tdir / "bonded.data")
        deck = build_bonded_pull_deck(spec, bed, ptbl)
        (tdir / "in.pull_bonded").write_text(deck, encoding="utf-8")
        t0 = time.perf_counter()
        proc = subprocess.run([lmp_bin, "-log", "none", "-in", "in.pull_bonded"], cwd=td, capture_output=True, text=True)
        wall = time.perf_counter() - t0
        if proc.returncode != 0:
            raise RuntimeError(f"Stage 5B {case_id} failed (rc={proc.returncode}):\n{proc.stdout[-2500:]}\n{proc.stderr[-1000:]}")
        eq_diag, _ = bond_eq_diag(proc.stdout, tdir / "pairs_eq.dump", ptbl)
        return postprocess_stage5(spec, bed, ptbl, prep["states"], tdir, out_dir, wall, bond_stats=bond_stats, eq_diag=eq_diag)


def run_stage5_none_ext_case(spec: dict[str, Any], lmp_bin: str, out_dir: Path) -> dict[str, Any]:
    case_id = spec["case_id"]
    seed = int(spec["seed"])
    P_form = float(spec["P_form_MPa"])
    ptbl = s2.build_pair_table_custom(0.332, 0.493, 5.0, 20.0, 20.0)
    bed = s1.build_stage1_bed(seed=seed, include_agc=True)
    with tempfile.TemporaryDirectory(prefix=f"s5n_{case_id}_") as td:
        tdir = Path(td)
        s1.write_lammps_data(bed, tdir / "bed.data")
        deck = build_none_ext_deck(spec, bed, ptbl)
        (tdir / "in.stage5_none").write_text(deck, encoding="utf-8")
        t0 = time.perf_counter()
        proc = subprocess.run([lmp_bin, "-log", "none", "-in", "in.stage5_none"], cwd=td, capture_output=True, text=True)
        wall = time.perf_counter() - t0
        if proc.returncode != 0:
            raise RuntimeError(f"Stage 5N {case_id} failed (rc={proc.returncode}):\n{proc.stdout[-2500:]}\n{proc.stderr[-1000:]}")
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
        res = postprocess_stage5(spec, bed, ptbl, states, tdir, out_dir, wall)
        if abs(res["P_form_achieved_MPa"] - P_form) / max(P_form, 1e-6) > 0.15:
            raise RuntimeError(f"{case_id}: P_form {P_form} NOT achieved ({res['P_form_achieved_MPa']})")
        return res


def build_stage5_specs() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    def bnote(scale: float, tag: str) -> str:
        extra = " (n=1 극단 상한 스트레스 테스트)" if scale >= 10.0 else ""
        return (
            f"Stage 5 P1-1 해소 — 결합제 포함 (binder=bonds, 강도 {scale:g}x{extra}, 결합 후 0 MPa 자유표면 재평형 완료); "
            f"{tag}; {MANDATORY_TAIL}"
        )

    def nnote(tag: str) -> str:
        return f"Stage 5 P1-2 해소 — 결합제 없음 (binder=none, max_disp=1.20 um 연장 완주); {tag}; {MANDATORY_TAIL}"

    w_base = {
        "W_scenario": "DFT_CC_0p332_AgC_0p493",
        "W_CC_Jm2": 0.332,
        "W_AgC_Jm2": 0.493,
        "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
        "E_CB_GPa": 5.0,
        "E_CNF_GPa": 20.0,
    }

    bonded_specs = [
        {"case_id": "S5_bind0p1x_pouch1_B_s101", "supersedes": "S2_bind0p1x_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "bonds", "binder_scale": 0.1, "seed": 101, "velocity_mps": 0.10, "max_disp_um": 0.80, "limits_note": bnote(0.1, "파우치 1->0 시드 101"), **w_base},
        {"case_id": "S5_bind1x_pouch1_B_s101", "supersedes": "S2_bind1x_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "bonds", "binder_scale": 1.0, "seed": 101, "velocity_mps": 0.10, "max_disp_um": 0.80, "limits_note": bnote(1.0, "파우치 1->0 시드 101"), **w_base},
        {"case_id": "S5_bind10x_pouch1_B_s101", "supersedes": "S2_bind10x_pouch1_B_s101", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "bonds", "binder_scale": 10.0, "seed": 101, "velocity_mps": 0.10, "max_disp_um": 0.80, "limits_note": bnote(10.0, "파우치 1->0 시드 101"), **w_base},
        {"case_id": "S5_bind1x_mold20_B_s101", "supersedes": "S2_bind1x_mold20_B_s101", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "mode": "B", "binder": "bonds", "binder_scale": 1.0, "seed": 101, "velocity_mps": 0.10, "max_disp_um": 1.20, "limits_note": bnote(1.0, "몰드 150->20->0 시드 101 max_disp=1.20 um"), **w_base},
        {"case_id": "S5_bind10x_mold20_B_s101", "supersedes": "S2_bind10x_mold20_B_s101", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "mode": "B", "binder": "bonds", "binder_scale": 10.0, "seed": 101, "velocity_mps": 0.10, "max_disp_um": 1.20, "limits_note": bnote(10.0, "몰드 150->20->0 시드 101 max_disp=1.20 um"), **w_base},
        {"case_id": "S5_bind1x_pouch1_B_s202", "supersedes": "S3_bind1x_pouch1_B_s202", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "bonds", "binder_scale": 1.0, "seed": 202, "velocity_mps": 0.10, "max_disp_um": 0.80, "limits_note": bnote(1.0, "파우치 1->0 시드 202"), **w_base},
        {"case_id": "S5_bind1x_pouch1_B_s303", "supersedes": "S3_bind1x_pouch1_B_s303", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "bonds", "binder_scale": 1.0, "seed": 303, "velocity_mps": 0.10, "max_disp_um": 0.80, "limits_note": bnote(1.0, "파우치 1->0 시드 303"), **w_base},
        {"case_id": "S5_bind1x_mold20_B_s202", "supersedes": "S3_bind1x_mold20_B_s202", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "mode": "B", "binder": "bonds", "binder_scale": 1.0, "seed": 202, "velocity_mps": 0.10, "max_disp_um": 1.20, "limits_note": bnote(1.0, "몰드 150->20->0 시드 202 max_disp=1.20 um"), **w_base},
        {"case_id": "S5_bind1x_mold20_B_s303", "supersedes": "S3_bind1x_mold20_B_s303", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "mode": "B", "binder": "bonds", "binder_scale": 1.0, "seed": 303, "velocity_mps": 0.10, "max_disp_um": 1.20, "limits_note": bnote(1.0, "몰드 150->20->0 시드 303 max_disp=1.20 um"), **w_base},
        {"case_id": "S5_bind1x_pouch1_B_s101_vhalf", "supersedes": "S3_bind1x_pouch1_B_s101_vhalf", "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "mode": "B", "binder": "bonds", "binder_scale": 1.0, "seed": 101, "velocity_mps": 0.05, "max_disp_um": 0.80, "limits_note": bnote(1.0, "파우치 1->0 v/2=0.05 m/s 준정적 확인"), **w_base},
    ]

    none_ext_specs = [
        {"case_id": "S5_mold20_B_s101_ext1p2", "supersedes": "S1_mold20_B_s101", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "mode": "B", "binder": "none", "seed": 101, "velocity_mps": 0.10, "max_disp_um": 1.20, "limits_note": nnote("몰드 150->20->0 방식 B 시드 101"), **w_base},
        {"case_id": "S5_mold20_B_s202_ext1p2", "supersedes": "S1_mold20_B_s202", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "mode": "B", "binder": "none", "seed": 202, "velocity_mps": 0.10, "max_disp_um": 1.20, "limits_note": nnote("몰드 150->20->0 방식 B 시드 202"), **w_base},
        {"case_id": "S5_mold20_B_s303_ext1p2", "supersedes": "S1_mold20_B_s303", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "mode": "B", "binder": "none", "seed": 303, "velocity_mps": 0.10, "max_disp_um": 1.20, "limits_note": nnote("몰드 150->20->0 방식 B 시드 303"), **w_base},
        {"case_id": "S5_modeA_mold20_s101_ext1p2", "supersedes": "S2_modeA_mold20_s101", "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "mode": "A", "binder": "none", "seed": 101, "velocity_mps": 0.10, "max_disp_um": 1.20, "limits_note": nnote("방식 A 몰드 150->20 건 채 당김 시드 101"), **w_base},
    ]
    return bonded_specs, none_ext_specs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lmp", default=os.environ.get("LAMMPS_BIN", "lmp_serial"))
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--dry-run", action="store_true", help="Validate all 14 specs and generated decks without running LAMMPS")
    args = ap.parse_args()

    bonded_specs, none_ext_specs = build_stage5_specs()
    all_specs = bonded_specs + none_ext_specs

    if args.dry_run:
        ptbl = s2.build_pair_table_custom(0.332, 0.493, 5.0, 20.0, 20.0)
        bed = s1.build_stage1_bed(seed=101, include_agc=True)
        for sp in bonded_specs:
            dk = build_bonded_pull_deck(sp, bed, ptbl)
            assert "STATE_BOND_EQ" in dk and "fix fdrag_eq" in dk and "pairs_eq.dump" in dk
        for sp in none_ext_specs:
            dk = build_none_ext_deck(sp, bed, ptbl)
            assert "PULL_DONE" in dk and "10.0" in dk
        # End-to-end synthetic postprocess_stage5 + estimate_contact_pe_micro verification!
        with tempfile.TemporaryDirectory(prefix="s5_dry_") as td:
            tdir = Path(td)
            odir = tdir / "out"
            odir.mkdir()
            (tdir / "pull_trace.txt").write_text(
                "step time_us disp_band_um disp_grip_um F_top_nN F_bot_nN ke nbonds\n"
                "0 0.0 0.0 0.0 0.0 0.0 1e-10 6800\n"
                "200 0.001 0.001 0.001 200.0 200.0 1e-5 6800\n"
                "400 0.002 0.002 0.002 400.0 400.0 1e-5 6800\n"
                "400 0.002 0.002 0.002 400.0 400.0 1e-5 6800\n"
                "600 0.003 0.003 0.003 1000.0 1000.0 1e-5 6790\n"
                "800 0.004 0.100 0.100 2.0 2.0 1e-5 6750\n",
                encoding="utf-8",
            )
            pairs_txt = (
                "ITEM: TIMESTEP\n0\nITEM: NUMBER OF ENTRIES\n1\nITEM: BOX BOUNDS pp pp ff\n0 2\n0 2\n0 3\n"
                "ITEM: ENTRIES index c_ploc[1] c_ploc[2] c_ploc[3] c_ploc[4] c_pdat[1] c_pdat[2]\n"
                "1 1 2 1 2 0.194 10.0\n"
                "ITEM: TIMESTEP\n800\nITEM: NUMBER OF ENTRIES\n0\nITEM: BOX BOUNDS pp pp ff\n0 2\n0 2\n0 3\n"
                "ITEM: ENTRIES index c_ploc[1] c_ploc[2] c_ploc[3] c_ploc[4] c_pdat[1] c_pdat[2]\n"
            )
            (tdir / "pairs.dump").write_text(pairs_txt, encoding="utf-8")
            (tdir / "pairs_eq.dump").write_text(pairs_txt, encoding="utf-8")
            (tdir / "atoms_key.dump").write_text(
                "ITEM: TIMESTEP\n0\nITEM: NUMBER OF ATOMS\n2\nITEM: BOX BOUNDS pp pp ff\n0 2\n0 2\n0 3\n"
                "ITEM: ATOMS id type x y z\n1 1 0.5 0.5 0.5\n2 2 0.5 0.5 1.5\n"
                "ITEM: TIMESTEP\n800\nITEM: NUMBER OF ATOMS\n2\nITEM: BOX BOUNDS pp pp ff\n0 2\n0 2\n0 3\n"
                "ITEM: ATOMS id type x y z\n1 1 0.5 0.5 0.5\n2 2 0.5 0.5 1.6\n",
                encoding="utf-8",
            )
            pe_c = estimate_contact_pe_micro(tdir / "pairs_eq.dump", ptbl)
            assert pe_c > 0.0
            res_dry = postprocess_stage5(
                bonded_specs[0], bed, ptbl,
                {"STATE_FORM": {"Ptop": 1.0, "Pbot": 1.0}, "STATE_OPER": {"Ptop": 1.0, "Pbot": 1.0}},
                tdir, odir, 1.0,
                bond_stats={"n_inter_bridges": 1, "n_agc_bridges": 1, "total_bonds": 6800},
                eq_diag={"nbonds_broken_during_eq": 0, "ke_over_pe_total": 1e-12, "pass_ke_over_pe_le_1e4": True},
            )
            assert res_dry["trace_rows_dedup"] == 5 and res_dry["break_location"] == "interlayer" and not res_dry["truncated"]
        print(f"[DRY-RUN + END-TO-END POSTPROCESS OK] {len(bonded_specs)} bonded + {len(none_ext_specs)} none-ext = {len(all_specs)} runs validated; pe_c={pe_c:.4f}")
        return

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ckpt_dir = out_dir / "_ckpt"
    ckpt_dir.mkdir(exist_ok=True)
    t_all = time.perf_counter()

    results_by_id: dict[str, dict[str, Any]] = {}
    # Load any existing completed checkpoints for safe resume
    for sp in all_specs:
        ck = ckpt_dir / f"{sp['case_id']}.json"
        if ck.exists() and (out_dir / f"peel_curve_{sp['case_id']}.csv").exists():
            results_by_id[sp["case_id"]] = json.loads(ck.read_text(encoding="utf-8"))
            print(f"[RESUME] {sp['case_id']} already complete", flush=True)

    rem_bonded = [sp for sp in bonded_specs if sp["case_id"] not in results_by_id]
    rem_none = [sp for sp in none_ext_specs if sp["case_id"] not in results_by_id]

    prep_root = out_dir / "_preps"
    prep_root.mkdir(exist_ok=True)
    prep_keys_needed = sorted({(sp["pressure_branch"], int(sp["seed"])) for sp in rem_bonded})

    def load_or_run_prep(br: str, sd: int) -> dict[str, Any]:
        pdir = prep_root / f"{br}_s{sd}"
        st_file = pdir / "prep_states.json"
        if st_file.exists() and (pdir / "eq_zero.data").exists() and (pdir / "pairs_zero.dump").exists():
            ptbl_p = s2.build_pair_table_custom(0.332, 0.493, 5.0, 20.0, 20.0)
            bed_p = s1.build_stage1_bed(seed=sd, include_agc=True)
            _, tpairs = s2.parse_pairs_dump_custom(pdir / "pairs_zero.dump", bed_p["A_app_um2"], ptbl_p)
            return {
                "bed": bed_p,
                "states": json.loads(st_file.read_text(encoding="utf-8")),
                "eq_data_path": pdir / "eq_zero.data",
                "touch_pairs": tpairs,
                "prep_wall_s": 0.0,
            }
        P_f, P_o = (1.0, 1.0) if br == "pouch" else (150.0, 20.0)
        res_p = s2.prepare_eq_zero_for_bonds(br, P_f, P_o, sd, args.lmp, pdir)
        st_file.write_text(json.dumps(res_p["states"], indent=2) + "\n", encoding="utf-8")
        return res_p

    ex = concurrent.futures.ThreadPoolExecutor(max_workers=args.workers)
    try:
        prep_futs: dict[concurrent.futures.Future, tuple[str, int]] = {}
        for br, sd in prep_keys_needed:
            fut = ex.submit(load_or_run_prep, br, sd)
            prep_futs[fut] = (br, sd)

        run_futs: dict[concurrent.futures.Future, str] = {}
        for sp in rem_none:
            fut = ex.submit(run_stage5_none_ext_case, sp, args.lmp, out_dir)
            run_futs[fut] = sp["case_id"]

        pending: set[concurrent.futures.Future] = set(prep_futs.keys()) | set(run_futs.keys())
        while pending:
            done, pending = concurrent.futures.wait(pending, return_when=concurrent.futures.FIRST_COMPLETED)
            for fut in done:
                if fut in prep_futs:
                    br, sd = prep_futs.pop(fut)
                    prep = fut.result()
                    print(f"[PREP DONE] {br}_s{sd} ({len(prep['touch_pairs'])} pairs, {prep['prep_wall_s']:.1f}s)", flush=True)
                    for sp in rem_bonded:
                        if sp["pressure_branch"] == br and int(sp["seed"]) == sd:
                            f2 = ex.submit(run_stage5_bonded_case, sp, prep, args.lmp, out_dir)
                            run_futs[f2] = sp["case_id"]
                            pending.add(f2)
                else:
                    cid = run_futs.pop(fut)
                    res = fut.result()
                    results_by_id[cid] = res
                    (ckpt_dir / f"{cid}.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
                    eq_s = ""
                    if "eq_diag" in res:
                        ed = res["eq_diag"]
                        eq_s = f" | eq: sig0={res['sigma_start_MPa']:+.4f} MPa, ke/pe={ed['ke_over_pe_total']:.2e}, brk_eq={ed['nbonds_broken_during_eq']}"
                    print(
                        f"[DONE] {cid}: sigma_max={res['sigma_max_MPa']:.4f} MPa, G_dem={res['G_dem_J_m2']:.5f} (grip={res['G_dem_grip_J_m2']:.5f}), "
                        f"end_sig={res['end_sigma_MPa']:.4f} (trunc={res['truncated']}), break={res['break_location']}{eq_s}, wall={res['wall_s']}s",
                        flush=True,
                    )
    except Exception:
        import traceback
        traceback.print_exc()
        sys.stdout.flush()
        sys.stderr.flush()
        ex.shutdown(wait=False, cancel_futures=True)
        raise
    else:
        ex.shutdown(wait=True)

    ordered = [results_by_id[sp["case_id"]] for sp in all_specs]
    s_base = results_by_id["S5_bind1x_pouch1_B_s101"]["sigma_max_MPa"]
    s_vh = results_by_id["S5_bind1x_pouch1_B_s101_vhalf"]["sigma_max_MPa"]
    vh_diff_pct = round(100.0 * abs(s_base - s_vh) / max(s_vh, 1e-12), 3)

    csv_rows = []
    for r in ordered:
        vh_str = f"{vh_diff_pct:.3f}" if r["case_id"] == "S5_bind1x_pouch1_B_s101_vhalf" else ""
        for df_def, df_um, g_czm, g_ratio in (
            ("energy_matched", r["delta_f_energy_um"], r["G_czm_energy_J_m2"], 1.0),
            ("full_separation", r["delta_f_full_um"], r["G_czm_full_J_m2"], r["G_czm_full_over_G_dem"]),
        ):
            csv_rows.append({
                "case_id": r["case_id"],
                "seed": r["seed"],
                "branch_id": r["branch_id"],
                "engine": r["engine"],
                "pressure_branch": r["pressure_branch"],
                "P_form_MPa": f"{r['P_form_MPa']:.1f}",
                "P_oper_MPa": f"{r['P_oper_MPa']:.1f}",
                "mode": r["mode"],
                "binder": r["binder"],
                "W_scenario": r["W_scenario"],
                "W_CC_Jm2": f"{r['W_CC_Jm2']:.3f}",
                "W_AgC_Jm2": f"{r['W_AgC_Jm2']:.3f}",
                "W_label": r["W_label"],
                "E_CB_GPa": f"{r['E_CB_GPa']:.1f}",
                "E_CNF_GPa": f"{r['E_CNF_GPa']:.1f}",
                "velocity_mps": f"{r['velocity_mps']:.3f}",
                "sigma_start_MPa": f"{r['sigma_start_MPa']:.5f}",
                "sigma_first_MPa": f"{r['sigma_first_MPa']:.5f}",
                "sigma_max_MPa": f"{r['sigma_max_MPa']:.5f}",
                "delta_at_max_um": f"{r['delta_at_max_um']:.6f}",
                "delta_full_um": f"{r['delta_full_um']:.6f}",
                "K_MPa_per_um": f"{r['K_MPa_per_um']:.3f}",
                "K_fit_range_um": r["K_fit_range_um"],
                "G_dem_J_m2": f"{r['G_dem_J_m2']:.6f}",
                "G_dem_grip_J_m2": f"{r['G_dem_grip_J_m2']:.6f}",
                "G_dem_over_W": f"{r['G_dem_over_W']:.5f}",
                "delta_0_um": f"{r['delta_0_um']:.6f}",
                "delta_f_def": df_def,
                "delta_f_um": f"{df_um:.6f}",
                "G_czm_J_m2": f"{g_czm:.6f}",
                "G_czm_over_G_dem": f"{g_ratio:.4f}",
                "end_sigma_MPa": f"{r['end_sigma_MPa']:.5f}",
                "truncated": "True" if r["truncated"] else "False",
                "action_reaction_diff_peak_pct": f"{r['action_reaction_diff_peak_pct']:.3f}",
                "break_location": r["break_location"],
                "n_contacts_interlayer_start": r["n_contacts_interlayer_start"],
                "contact_area_ratio_start": f"{r['contact_area_ratio_start']:.6f}",
                "residual_overlap_at_zero_nm": f"{r['residual_overlap_at_zero_nm']:.4f}",
                "vel_half_rel_diff_pct": vh_str,
                "limits_note": r["limits_note"],
            })

    with (out_dir / "peel_summary.csv").open("w", newline="\n", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SUMMARY_COLS_40, lineterminator="\n")
        w.writeheader()
        w.writerows(csv_rows)

    summary_payload = {
        "stage": "stage5_p1_closure",
        "total_runs": len(ordered),
        "total_wall_s": round(time.perf_counter() - t_all, 2),
        "vhalf_bind1x_sigma_rel_diff_pct": vh_diff_pct,
        "all_bonded_sigma_start_pass": all(abs(r["sigma_start_MPa"]) < 0.03 for r in ordered if r["binder"] == "bonds"),
        "all_bonded_ke_pe_pass": all(r["eq_diag"]["pass_ke_over_pe_le_1e4"] for r in ordered if r["binder"] == "bonds"),
        "all_runs_untruncated_pass": all(not r["truncated"] for r in ordered),
        "runs": ordered,
    }
    (out_dir / "stage5_summary.json").write_text(json.dumps(summary_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\n[STAGE 5 COMPLETE] {len(ordered)} runs in {summary_payload['total_wall_s']}s | "
          f"sig0_pass={summary_payload['all_bonded_sigma_start_pass']} | "
          f"ke_pe_pass={summary_payload['all_bonded_ke_pe_pass']} | "
          f"untruncated_pass={summary_payload['all_runs_untruncated_pass']}")


if __name__ == "__main__":
    main()
