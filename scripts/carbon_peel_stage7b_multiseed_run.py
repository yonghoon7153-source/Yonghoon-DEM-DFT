#!/usr/bin/env python3
"""
Stage 7B — Wad Core Multiseed Closure & 35 MPa Transition Bridge (16 peel runs):
  - Arm A (4 peel, 8,450 spheres): 4-sphere deformable/breakable BPM Denka CB clusters
      on independent gravity-settled nonwoven VGCF mats for seeds s202 & s303 (pouch + mold).
      Combines with Stage 7 s101 -> full 3-seed medians for Arm A.
  - Arm B (12 peel, 3,059 spheres): Single-stage fabrication-pressure sweep (<=150 MPa cap):
      * P_fab = 35 MPa bridge across 3 seeds (s101, s202, s303) -> pins 20 <-> 50 MPa transition
      * P_fab in {5, 20, 50, 100} MPa across s202 & s303 -> full 3-seed medians with Stage 7 s101
      * P_fab = 150 MPa -> 0 MPa gentle damped unload recovery on s101 (eliminates 1-atom flyer grip)

All 16 runs record exact dR = delta * R* contact area ratio, dup_steps, nonfinite_count,
n_top_grip (STATE_GRIP), peak Hertz delta/R audit, and raw step0/peak contact & trajectory dumps.

Preregistration:
  docs/reviews/dft_carbon_peel_stage7b_multiseed_20261203/stage7b_preregistration.md
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import datetime
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carbon_peel_stage1_run as s1
import carbon_peel_stage2_run as s2
import carbon_peel_stage5_p1_closure_run as s5
import carbon_peel_stage6_bonus_run as s6
import carbon_peel_stage6b_fcr_sweep_run as s6b
import carbon_peel_stage7_physics_run as s7


def audit_peel_curve_csv(csv_path: Path) -> dict[str, Any]:
    """Verify monotonic unique steps and zero nonfinite entries on a peel curve CSV."""
    if not csv_path.exists():
        return {"exists": False, "n_rows": 0, "dup_steps": -1, "nonfinite_count": -1}
    seen_steps: set[int] = set()
    dup_steps = 0
    nonfinite = 0
    n_rows = 0
    prev_step = None
    non_monotonic = 0
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            n_rows += 1
            for k, v in row.items():
                if v is None or v == "":
                    continue
                try:
                    fv = float(v)
                    if not math.isfinite(fv):
                        nonfinite += 1
                except ValueError:
                    pass
            if "step" in row and row["step"] not in (None, ""):
                st = int(round(float(row["step"])))
                if st in seen_steps:
                    dup_steps += 1
                seen_steps.add(st)
                if prev_step is not None and st <= prev_step:
                    non_monotonic += 1
                prev_step = st
    return {
        "exists": True,
        "n_rows": n_rows,
        "dup_steps": dup_steps,
        "non_monotonic_steps": non_monotonic,
        "nonfinite_count": nonfinite,
    }


def build_stage7b_peel_deck(
    spec: dict[str, Any],
    bed: dict[str, Any],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
) -> str:
    """Build Stage 7B LAMMPS deck: Stage 7 physics + STATE_GRIP audit + optional gentle unload."""
    deck = s7.build_stage7_peel_deck(spec, bed, ptbl)

    # 1) Grip selection: legacy max-z (default for bit-exact compat) OR flyer-immune z_p95 binary search + ngrip>=300 gate
    if spec.get("p95_grip", False):
        old_grip = """compute zmax_agc agc_grp reduce max z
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

region r_top_grip block INF INF INF INF ${z_grip_cut} INF
group tmp_tg region r_top_grip
group top_grip intersect tmp_tg agc_grp"""
        new_grip = """compute zmax_agc agc_grp reduce max z
compute zmin_agc agc_grp reduce min z
compute zmax_cnf cnf_grp reduce max z
run 0

# Flyer-immune 95th-percentile top surface (20-step binary search, ignores detached rebound beads)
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
variable z_int_eq equal "v_z_cnf_top_eq - 0.10"
variable z_tb_lo equal "v_z_int_eq - 0.30"
variable z_tb_hi equal "v_z_int_eq + 0.45"
variable z_bb_lo equal "v_z_int_eq - 0.55"
variable z_bb_hi equal "v_z_int_eq + 0.35"

region r_top_grip block INF INF INF INF ${z_grip_cut} ${z_grip_hi}
group tmp_tg region r_top_grip
group top_grip intersect tmp_tg agc_grp
variable ngrip_top equal $(count(top_grip))
print "STATE_GRIP ngrip=${ngrip_top} z_p95=${z_agc_top_eq} z_raw_max=${z_agc_max_raw} z_cut=${z_grip_cut} z_hi=${z_grip_hi}"
if "${ngrip_top} < 300" then "print 'ERROR_NGRIP_TOO_LOW ngrip=${ngrip_top}'" "quit 1" """
        assert deck.count(old_grip) == 1, "Legacy grip block anchor not found for p95_grip patch!"
        deck = deck.replace(old_grip, new_grip.rstrip(), 1)
    else:
        grip_anchor = "group top_grip intersect tmp_tg agc_grp"
        assert deck.count(grip_anchor) == 1, "top_grip anchor not found in Stage 7 deck!"
        deck = deck.replace(
            grip_anchor,
            grip_anchor
            + '\nvariable ngrip_top equal $(count(top_grip))'
            + '\nprint "STATE_GRIP ngrip=${ngrip_top}"'
            + '\nif "${ngrip_top} < 100" then "print \'ERROR_NGRIP_BELOW_PREREG_MIN ngrip=${ngrip_top}\'" "quit 1"',
            1,
        )

    # 2) Optional gentle damped unload for 150 -> 0 MPa to prevent single-atom ballistic springback
    if spec.get("gentle_unload", False):
        old_u = """# Mode B: smooth unload to 0 MPa & free-contact equilibrium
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
thermo_style custom step v_Pbot ke bonds
variable Ptop delete
unfix wtop
uncompute ftop

run 30000
unfix fdrag
run 35000"""
        new_u = """# Mode B (gentle damped unload for 150 -> 0 MPa): prevent ballistic single-atom springback
variable z_base equal $(v_ztop)
variable s0 equal $(step)
variable v_p equal 0.12
variable i delete
variable i loop 1200
label u_loop
  run 500 pre yes post no
  variable zcur equal $(v_ztop)
  variable pcur equal $(v_Ptop)
  variable scur equal $(step)
  variable z_base equal ${zcur}
  variable s0 equal ${scur}
  variable v_p equal 0.12
  if "${pcur} <= 1.0e-5" then "jump SELF u_done"
next i
jump SELF u_loop
label u_done

variable z_base equal $(v_ztop)
variable s0 equal $(step)
variable v_p equal 0.30
run 4000
thermo_style custom step v_Pbot ke bonds
variable Ptop delete
unfix wtop
uncompute ftop

run 50000
unfix fdrag
run 25000"""
        assert deck.count(old_u) == 1, "Unload block anchor not found for gentle_unload!"
        deck = deck.replace(old_u, new_u, 1)

    return deck


def build_stage7b_specs() -> list[dict[str, Any]]:
    """Build 16 preregistered Stage 7B cases ordered longest-first for optimal 14-CPU utilization."""
    w_base = {
        "W_scenario": "DFT_CC_0p332_AgC_0p493",
        "W_CC_Jm2": 0.332,
        "W_AgC_Jm2": 0.493,
        "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
        "E_CB_GPa": 5.0,
        "E_CNF_GPa": 20.0,
    }

    def note(extra: str) -> str:
        return (
            f"결합제: 계면·Ag-C 결합제 없음 (binder=none, {extra}); "
            f"축척: 실제 입자 1:1 (상자 2x2 um, A_app=4 um^2); "
            f"강성: E_CB=5.0 GPa / E_CNF=20.0 GPa (μ=0.30); "
            f"실물 표면: W_CC=0.332/W_AgC=0.493 (DFT 2체 기저면 한정 · 45 C 가정 [미확인] · W 역보정 0건 · W_ad!=G_DEM); "
            f"x2.25 보정: 해당 없음"
        )

    specs: list[dict[str, Any]] = []

    # 1) Longest runs FIRST (slots 1..4 at t=0): Arm A 4-sphere Denka CB clusters (s202, s303)
    for seed in (202, 303):
        specs.append(
            {
                "case_id": f"S7B_cbcluster_mold20_B_s{seed}",
                "supersedes": "S7_cbcluster_mold20_B_s101_multiseed_peer",
                "arm": "A_cbcluster",
                "pressure_branch": "mold",
                "P_form_MPa": 150.0,
                "P_oper_MPa": 20.0,
                "mode": "B",
                "binder": "none",
                "seed": seed,
                "velocity_mps": 0.10,
                "max_disp_um": 1.40,
                "f_stop_nN": 10.0,
                "peak_thr_nN": 150.0,
                "gentle_unload": False,
                "limits_note": note(f"중력 부직포 VGCF(s{seed}) + 4구 유연·파단형 BPM 덴카 CB 클러스터(d=88.2nm, Fcr=120 nN)"),
                **w_base,
            }
        )
        specs.append(
            {
                "case_id": f"S7B_cbcluster_pouch1_B_s{seed}",
                "supersedes": "S7_cbcluster_pouch1_B_s101_multiseed_peer",
                "arm": "A_cbcluster",
                "pressure_branch": "pouch",
                "P_form_MPa": 1.0,
                "P_oper_MPa": 1.0,
                "mode": "B",
                "binder": "none",
                "seed": seed,
                "velocity_mps": 0.10,
                "max_disp_um": 1.00,
                "f_stop_nN": 5.0,
                "peak_thr_nN": 40.0,
                "gentle_unload": False,
                "limits_note": note(f"중력 부직포 VGCF(s{seed}) + 4구 유연·파단형 BPM 덴카 CB 클러스터(d=88.2nm, Fcr=120 nN)"),
                **w_base,
            }
        )

    # 2) Arm B: 35 MPa mode-transition bridge (3 seeds: s101, s202, s303)
    for seed in (101, 202, 303):
        specs.append(
            {
                "case_id": f"S7B_plam35_B_s{seed}",
                "supersedes": "S7_plam_transition_bridge_35MPa",
                "arm": "B_plam_sweep",
                "pressure_branch": "plam_sweep",
                "P_form_MPa": 35.0,
                "P_oper_MPa": 0.0,
                "mode": "B",
                "binder": "none",
                "seed": seed,
                "velocity_mps": 0.10,
                "max_disp_um": 1.40,
                "f_stop_nN": 8.0,
                "peak_thr_nN": 85.0,
                "gentle_unload": False,
                "limits_note": note(f"중력 부직포 VGCF(s{seed}) + B2 전환 구간 중간점 P_fab=35 MPa -> 0 MPa 제하"),
                **w_base,
            }
        )

    # 3) Arm B: Multiseed closure for {5, 20, 50, 100} MPa (s202, s303)
    plam_ms = [
        (5.0, 1.00, 5.0, 40.0),
        (20.0, 1.40, 8.0, 70.0),
        (50.0, 1.40, 8.0, 100.0),
        (100.0, 1.50, 10.0, 140.0),
    ]
    for seed in (202, 303):
        for p_lam, mdisp, fstop, pthr in plam_ms:
            tag = f"{int(round(p_lam))}"
            specs.append(
                {
                    "case_id": f"S7B_plam{tag}_B_s{seed}",
                    "supersedes": f"S7_plam{tag}_B_s101_multiseed_peer",
                    "arm": "B_plam_sweep",
                    "pressure_branch": "plam_sweep",
                    "P_form_MPa": p_lam,
                    "P_oper_MPa": 0.0,
                    "mode": "B",
                    "binder": "none",
                    "seed": seed,
                    "velocity_mps": 0.10,
                    "max_disp_um": mdisp,
                    "f_stop_nN": fstop,
                    "peak_thr_nN": pthr,
                    "gentle_unload": False,
                    "limits_note": note(f"중력 부직포 VGCF(s{seed}) + B2 단일 압착압 스윕 P_fab={tag} MPa -> 0 MPa 제하 (<=150 MPa 상한)"),
                    **w_base,
                }
            )

    # 4) Arm B: Clean gentle-unload recovery for 150 -> 0 MPa on s101
    specs.append(
        {
            "case_id": "S7B_plam150_B_s101_gentle",
            "supersedes": "S7_plam150_B_s101_flyer_recovery",
            "arm": "B_plam_sweep",
            "pressure_branch": "plam_sweep",
            "P_form_MPa": 150.0,
            "P_oper_MPa": 0.0,
            "mode": "B",
            "binder": "none",
            "seed": 101,
            "velocity_mps": 0.10,
            "max_disp_um": 1.50,
            "f_stop_nN": 10.0,
            "peak_thr_nN": 150.0,
            "gentle_unload": True,
            "limits_note": note("중력 부직포 VGCF(s101) + B2 P_fab=150 MPa -> 0 MPa 완속 감쇠 제하(v_p=0.12, 1-입자 비산 복구)"),
            **w_base,
        }
    )

    assert len(specs) == 16
    return specs


def build_stage7b_p95_patch_specs() -> list[dict[str, Any]]:
    """Build targeted 3-run z_p95 grip-fix patch for the 3 high-P arms that hit ngrip=1..2 under max-z."""
    target_ids = (
        "S7B_plam50_B_s202",
        "S7B_plam100_B_s202",
        "S7B_plam150_B_s101_gentle",
    )
    by_id = {sp["case_id"]: sp for sp in build_stage7b_specs()}
    patch_specs: list[dict[str, Any]] = []
    for cid in target_ids:
        sp = dict(by_id[cid])
        sp["supersedes"] = cid
        sp["case_id"] = cid + "_p95"
        sp["p95_grip"] = True
        sp["limits_note"] = sp["limits_note"] + " [z_p95 그립 보완 · ngrip>=300 게이트]"
        patch_specs.append(sp)
    assert len(patch_specs) == 3
    return patch_specs


def build_stage7b_p95_complement_specs() -> list[dict[str, Any]]:
    """Build 4-run z_p95 complement: 150 MPa gentle s202/s303 (3/3 seeds) + 50/100 MPa s101 z_p95 crosscheck."""
    by_id = {sp["case_id"]: sp for sp in build_stage7b_specs()}
    comp_specs: list[dict[str, Any]] = []
    # 1) 150 MPa gentle s202 & s303 (completes 3-seed 150 MPa gentle rebound study!)
    base_150 = by_id["S7B_plam150_B_s101_gentle"]
    for sd in (202, 303):
        sp = dict(base_150)
        sp["seed"] = sd
        sp["case_id"] = f"S7B_plam150_B_s{sd}_gentle_p95"
        sp["supersedes"] = f"S7B_plam150_B_s{sd}_multiseed_peer"
        sp["p95_grip"] = True
        sp["limits_note"] = sp["limits_note"].replace("s101", f"s{sd}") + " [z_p95 그립 보완 · ngrip>=300 게이트]"
        comp_specs.append(sp)
    # 2) 50 & 100 MPa s101 z_p95 crosscheck against Stage 7 legacy max-z runs
    for p_tag, base_key in (("50", "S7B_plam50_B_s202"), ("100", "S7B_plam100_B_s202")):
        sp = dict(by_id[base_key])
        sp["seed"] = 101
        sp["case_id"] = f"S7B_plam{p_tag}_B_s101_p95"
        sp["supersedes"] = f"S7_plam{p_tag}_B_s101_p95_crosscheck"
        sp["p95_grip"] = True
        sp["limits_note"] = sp["limits_note"].replace("s202", "s101") + " [z_p95 vs legacy max-z 일관성 교차대조]"
        comp_specs.append(sp)
    assert len(comp_specs) == 4
    return comp_specs


def _settle_seed_if_needed(seed: int, lmp_bin: str, out_dir: Path, stage6_s101_cache: Path | None) -> tuple[int, dict[str, Any]]:
    cache_path = out_dir / f"_settled_nonwoven_cnf_s{seed}.json"
    if seed == 101 and stage6_s101_cache and stage6_s101_cache.exists() and not cache_path.exists():
        shutil.copy2(stage6_s101_cache, cache_path)
    if cache_path.exists():
        nw = json.loads(cache_path.read_text(encoding="utf-8"))
        nw["atoms"] = [tuple(a) for a in nw["atoms"]]
        nw["bonds"] = [tuple(b) for b in nw["bonds"]]
        print(f"[CACHE-NW s{seed}] Loaded H={nw['settled_height_um']} um, cross={nw['n_cross_bonds']}", flush=True)
        return seed, nw
    t0 = time.perf_counter()
    print(f"[SETTLE-NW s{seed}] Gravity-settling nonwoven VGCF mat...", flush=True)
    nw = s6.gravity_settle_nonwoven_cnf(lmp_bin, seed=seed)
    cache_path.write_text(json.dumps(nw, indent=2) + "\n", encoding="utf-8")
    print(f"[SETTLE-NW s{seed}] Done in {time.perf_counter() - t0:.1f}s (H={nw['settled_height_um']} um, cross={nw['n_cross_bonds']})", flush=True)
    return seed, nw


def min_required_ngrip(spec: dict[str, Any]) -> int:
    """Preregistered minimum top-grip atom count (R2-7B02): 300 for z_p95, 100 for legacy max-z."""
    return 300 if spec.get("p95_grip", False) else 100


def validate_grip_qc(case_id: str, n_top_grip: int, spec: dict[str, Any]) -> None:
    """Explicitly reject runs/receipts that violate preregistered minimum top-grip count (R2-7B02)."""
    min_req = min_required_ngrip(spec)
    if n_top_grip < min_req:
        raise RuntimeError(
            f"QC_FAIL_NGRIP_TOO_LOW ({case_id}): n_top_grip={n_top_grip} < required {min_req} "
            f"(p95_grip={bool(spec.get('p95_grip', False))}); refusing to accept or write passing receipt."
        )


def _worker_run_case(
    spec: dict[str, Any],
    lmp_bin: str,
    out_dir_str: str,
    settled_nw: dict[str, Any],
) -> dict[str, Any]:
    out_dir = Path(out_dir_str)
    cid = spec["case_id"]
    ckpt = out_dir / f"_done_{cid}.json"
    if ckpt.exists():
        prev = json.loads(ckpt.read_text(encoding="utf-8"))
        validate_grip_qc(cid, int(prev.get("n_top_grip", -1)), spec)
        print(f"[SKIP-CKPT] {cid} already complete (ngrip={prev.get('n_top_grip')})", flush=True)
        return prev

    arm = spec["arm"]
    if arm == "A_cbcluster":
        bed = s7.build_cb_cluster_bed_on_cnf(settled_nw, seed=spec["seed"])
        s1.RADII_BY_TYPE[2] = s7.R_CB_CLUSTER_SUB
        n_bond_types = 3
    else:
        bed = s6.add_agc_layer_on_cnf(settled_nw, seed=spec["seed"])
        s1.RADII_BY_TYPE[2] = 0.070
        n_bond_types = 2

    ptbl = s2.build_pair_table_custom(
        W_cc=spec["W_CC_Jm2"],
        W_agc=spec["W_AgC_Jm2"],
        E_cb_gpa=spec["E_CB_GPa"],
        E_cnf_gpa=spec["E_CNF_GPa"],
    )
    deck = build_stage7b_peel_deck(spec, bed, ptbl)

    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix=f"s7b_{cid}_") as td:
        tdir = Path(td)
        s7.write_lammps_data_ntypes(bed, tdir / "bed.data", n_bond_types=n_bond_types)
        (tdir / "in.peel").write_text(deck, encoding="utf-8")
        proc = subprocess.run([lmp_bin, "-log", "none", "-in", "in.peel"], cwd=td, capture_output=True, text=True)
        wall = time.perf_counter() - t0
        if proc.returncode != 0:
            raise RuntimeError(f"{cid} failed (rc={proc.returncode}):\n{proc.stdout[-2500:]}\n{proc.stderr[-1500:]}")

        states = s6.parse_states(proc.stdout)
        nb0 = int(round(states.get("STATE_BONDS_INIT", {}).get("nb", bed["n_bonds"])))
        nb_comp = int(round(states.get("STATE_ZERO", {}).get("nb", nb0)))
        nb_end = int(round(states.get("STATE_BONDS_END", {}).get("nb", nb_comp)))
        n_top_grip = int(round(states.get("STATE_GRIP", {}).get("ngrip", -1)))
        validate_grip_qc(cid, n_top_grip, spec)
        bond_stats = {
            "nbonds_init": nb0,
            "nbonds_post_comp": nb_comp,
            "nbonds_end": nb_end,
            "nbonds_broken_comp": max(0, nb0 - nb_comp),
            "nbonds_broken_peel": max(0, nb_comp - nb_end),
        }

        peak_audit = s7.parse_peak_overlap_audit(
            tdir / "pairs_peak_comp.dump",
            dict(s1.RADII_BY_TYPE),
            bed["A_app_um2"],
            ptbl,
        )
        # Extract step0 pair dump and compute exact dR = delta * R* contact metrics for BOTH peak & step0
        step0_pairs = tdir / "pairs_step0.dump"
        s7.extract_first_dump_frame(tdir / "pairs.dump", step0_pairs)
        exact_peak = s6b.compute_exact_contact_metrics(tdir / "pairs_peak_comp.dump", bed["A_app_um2"], ptbl)
        exact_step0 = s6b.compute_exact_contact_metrics(step0_pairs, bed["A_app_um2"], ptbl) if step0_pairs.exists() else {}

        res = s5.postprocess_stage5(spec, bed, ptbl, states, tdir, out_dir, wall, bond_stats=bond_stats)
        curve_qc = audit_peel_curve_csv(out_dir / f"peel_curve_{cid}.csv")

        res["arm"] = arm
        res["gentle_unload"] = bool(spec.get("gentle_unload", False))
        res["n_total_spheres"] = bed["n_total"]
        res["n_top_grip"] = n_top_grip
        res["dup_steps"] = curve_qc["dup_steps"]
        res["nonfinite_count"] = curve_qc["nonfinite_count"]
        res["curve_qc"] = curve_qc
        res["bond_break_stats"] = bond_stats
        res["peak_comp_hertz_audit"] = peak_audit
        res["exact_dR_peak_comp"] = exact_peak
        res["exact_dR_step0"] = exact_step0
        # Override contact_area_ratio_start with exact dR = delta * R* value so CSV is directly accurate
        if exact_step0:
            res["contact_area_ratio_start"] = exact_step0["A_real_over_A_app_exact_dR"]
        res["timestamp_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")

        # Archive raw dumps & 3D trajectory for independent verification
        traj_src = tdir / "peel_traj.lammpstrj"
        if traj_src.exists():
            traj_dir = out_dir / "trajectories"
            traj_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(traj_src, traj_dir / f"peel_traj_{cid}.lammpstrj")

        cdir = out_dir / "contacts_raw"
        cdir.mkdir(parents=True, exist_ok=True)
        for fn in ("pairs_peak_comp.dump", "atoms_peak_comp.dump"):
            src_f = tdir / fn
            if src_f.exists():
                shutil.copy2(src_f, cdir / f"{fn[:-5]}_{cid}.dump")
        if step0_pairs.exists():
            shutil.copy2(step0_pairs, cdir / f"pairs_step0_{cid}.dump")
        s7.extract_first_dump_frame(tdir / "peel_traj.lammpstrj", cdir / f"atoms_step0_{cid}.dump")

    ckpt.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    ar_pct = exact_step0.get("A_real_over_A_app_exact_dR", 0.0) * 100.0
    print(
        f"[DONE] {cid}: sig={res['sigma_max_MPa']:.4f} MPa, G_DEM={res['G_dem_J_m2']*1e3:.2f}, "
        f"G_grip={res['G_dem_grip_J_m2']*1e3:.2f} mJ/m2, Areal={ar_pct:.2f}%, "
        f"loc={res['break_location']}, ngrip={n_top_grip}, trunc={res['truncated']}, "
        f"dup={curve_qc['dup_steps']}, nf={curve_qc['nonfinite_count']}, "
        f"brk(c/p)={bond_stats['nbonds_broken_comp']}/{bond_stats['nbonds_broken_peel']}, wall={wall:.1f}s",
        flush=True,
    )
    return res


def dry_run_self_test() -> dict[str, Any]:
    """Offline structural self-test of all 16 Stage 7B decks without requiring LAMMPS."""
    specs = build_stage7b_specs()
    ptbl = s2.build_pair_table_custom()
    n_gentle = 0
    for seed in (101, 202, 303):
        nw0 = s6.build_nonwoven_initial_cnf(seed=seed)
        nw_mock = dict(nw0)
        nw_mock["bot_grip_ids"] = list(range(1, 25))
        nw_mock["n_cross_bonds"] = 20
        cb_bed = s7.build_cb_cluster_bed_on_cnf(nw_mock, seed=seed)
        b2_bed = s6.add_agc_layer_on_cnf(nw_mock, seed=seed)
        for sp in [x for x in specs if x["seed"] == seed]:
            assert sp["P_form_MPa"] <= 150.0, f"Hard Hertz cap violated: {sp}"
            bed = cb_bed if sp["arm"] == "A_cbcluster" else b2_bed
            deck = build_stage7b_peel_deck(sp, bed, ptbl)
            assert 'print "STATE_GRIP ngrip=${ngrip_top}"' in deck
            assert "ERROR_NGRIP_BELOW_PREREG_MIN" in deck
            assert "dump_modify dpair_pk first yes" in deck
            assert "dump_modify datom_pk first yes" in deck
            assert " mdr " not in deck
            if sp["arm"] == "A_cbcluster":
                assert "bond_coeff 3 " in deck and "frame particle break yes" in deck
            else:
                assert "bond_style bpm/rotational overlay/pair yes smooth no break no" in deck
            if sp.get("gentle_unload"):
                n_gentle += 1
                assert "variable v_p equal 0.12" in deck
                assert "run 50000" in deck
    assert n_gentle == 1
    out = {
        "dry_run": "PASS",
        "n_specs": len(specs),
        "armA_cases": [x["case_id"] for x in specs if x["arm"] == "A_cbcluster"],
        "armB_cases": [x["case_id"] for x in specs if x["arm"] == "B_plam_sweep"],
        "seeds": sorted({x["seed"] for x in specs}),
        "plam_max_MPa_cap": max(x["P_form_MPa"] for x in specs),
        "n_gentle_unload": n_gentle,
    }
    print(json.dumps(out, indent=2))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Stage 7B Wad Core Multiseed & 35 MPa Bridge (16 peel runs).")
    ap.add_argument("--lmp-bin", default=os.environ.get("LAMMPS_BIN", "lmp_serial"))
    ap.add_argument("--out-dir", type=Path, default=Path("docs/reviews/dft_carbon_peel_stage7b_multiseed_20261203"))
    ap.add_argument("--stage6-s101-cache", type=Path, default=None, help="Optional _settled_nonwoven_cnf_s101.json cache.")
    ap.add_argument("--workers", type=int, default=14)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--smoke-b2", action="store_true")
    ap.add_argument("--patch-p95-3runs", action="store_true", help="Run only the 3 z_p95 grip-fix patch cases (50/100 s202 + 150 s101).")
    ap.add_argument("--complement-p95-4runs", action="store_true", help="Run 4 z_p95 complement cases (150 gentle s202/s303 + 50/100 s101 crosscheck).")
    args = ap.parse_args()

    if args.dry_run:
        dry_run_self_test()
        return

    if args.smoke_b2:
        print(json.dumps(s7.smoke_b2_dump_test(args.lmp_bin), indent=2), flush=True)
        return

    args.out_dir.mkdir(parents=True, exist_ok=True)
    t_all = time.perf_counter()

    if args.complement_p95_4runs:
        specs = build_stage7b_p95_complement_specs()
    elif args.patch_p95_3runs:
        specs = build_stage7b_p95_patch_specs()
    else:
        specs = build_stage7b_specs()
    needed_seeds = sorted({int(sp["seed"]) for sp in specs})

    # Step 1: Settle/load gravity-settled nonwoven VGCF mats for needed seeds in parallel (~25s)
    settled_by_seed: dict[int, dict[str, Any]] = {}
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(len(needed_seeds), args.workers)) as ex:
        futs = [
            ex.submit(_settle_seed_if_needed, sd, args.lmp_bin, args.out_dir, args.stage6_s101_cache)
            for sd in needed_seeds
        ]
        for fut in concurrent.futures.as_completed(futs):
            sd, nw = fut.result()
            settled_by_seed[sd] = nw

    # Step 2: Run selected Stage 7B peel cases across workers
    results_by_id: dict[str, dict[str, Any]] = {}
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(len(specs), args.workers)) as ex:
        fut_map = {
            ex.submit(_worker_run_case, sp, args.lmp_bin, str(args.out_dir), settled_by_seed[sp["seed"]]): sp["case_id"]
            for sp in specs
        }
        for fut in concurrent.futures.as_completed(fut_map):
            cid = fut_map[fut]
            results_by_id[cid] = fut.result()

    ordered = [results_by_id[sp["case_id"]] for sp in specs]
    csv_rows: list[dict[str, Any]] = []
    for r in ordered:
        for df_def, df_um, g_czm, g_ratio in (
            ("energy_matched", r["delta_f_energy_um"], r["G_czm_energy_J_m2"], 1.0),
            ("full_detach", r["delta_f_full_um"], r["G_czm_full_J_m2"], r["G_czm_full_over_G_dem"]),
        ):
            row = {k: r.get(k, "") for k in s5.SUMMARY_COLS_40}
            row["delta_f_def"] = df_def
            row["delta_f_um"] = df_um
            row["G_czm_J_m2"] = g_czm
            row["G_czm_over_G_dem"] = g_ratio
            csv_rows.append(row)

    if args.complement_p95_4runs:
        summary_name = "stage7b_p95_comp4_summary.json"
        csv_name = "peel_summary_p95_comp4.csv"
        stage_title = "Stage 7B z_p95 4-Run Complement (150 gentle s202/s303 + 50/100 s101 crosscheck)"
    elif args.patch_p95_3runs:
        summary_name = "stage7b_p95_patch_summary.json"
        csv_name = "peel_summary_p95_patch.csv"
        stage_title = "Stage 7B z_p95 Grip-Fix Patch (3 high-P runs: 50/100 s202 + 150 s101)"
    else:
        summary_name = "stage7b_summary.json"
        csv_name = "peel_summary.csv"
        stage_title = "Stage 7B Wad Core Multiseed & 35 MPa Transition Bridge (16 peel runs)"
    with (args.out_dir / csv_name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=s5.SUMMARY_COLS_40)
        w.writeheader()
        w.writerows(csv_rows)

    qc_summary = {
        "n_cases": len(ordered),
        "n_truncated": sum(1 for r in ordered if r.get("truncated")),
        "total_dup_steps": sum(int(r.get("dup_steps", 0)) for r in ordered),
        "total_nonfinite": sum(int(r.get("nonfinite_count", 0)) for r in ordered),
        "min_n_top_grip": min(int(r.get("n_top_grip", 0)) for r in ordered),
    }
    summary = {
        "stage": stage_title,
        "total_wall_s": round(time.perf_counter() - t_all, 2),
        "qc_summary": qc_summary,
        "cases": ordered,
    }
    (args.out_dir / summary_name).write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"[ALL STAGE 7B COMPLETE] {len(ordered)}/{len(ordered)} runs in {summary['total_wall_s']}s | QC={qc_summary}", flush=True)


if __name__ == "__main__":
    main()
