#!/usr/bin/env python3
"""Tests for the Suyoung 3D Wave 1E evaluator (scripts/suyoung_3d_wave1e.py) — written before the module.

Contract = preregistration docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/preregistration.md
  §2   base grid 8c · refinement gate 8c -> 10c with the 6c -> 8c thresholds · shift diagnostic moved to
       8c with dx = base arm d_se_um / cells_per_d_se (not a hard-coded 1/6)
  §3/§10 arms 1-8 · arm 7 (6c) and arm 8 (mu=0) are report-only and never enter a gate
  §4   gates and thresholds = Wave 1D §5 unchanged (exact decimal, strict <)
  §5-3 recontact rule (나): exactly one accepted 'recontact-only INCOMPLETE' shape — load side judged,
       unload side UNLOAD_RECONTACT_HOLD; every other INCOMPLETE and every inconsistent PASS record =
       TECH_ERROR; recontact is never a reason for an automatic re-run; report-only trace summary.
Arm names and output names = docs/data/suyoung_3d_wave1e_ibb_20261208/plan.json.  The registered arm
table is written below a second time, independently of plan.json and of the module.

Synthetic receipts only: the builder mirrors the producer receipt schema of the archived Wave 1D
receipts (docs/data/suyoung_3d_wave1d_ibb_20261207/) and the Wave 1D test helper.  No Wave 1E result
exists and none is read.  Wave 1D is NOT re-judged: the guard tests only check that the Wave 1E rule
does not leak into the Wave 1D module (its own archived guard stays in scripts/test_suyoung_3d_wave1d.py).
"""
from __future__ import annotations

import contextlib
import copy
from decimal import Decimal
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

import additives  # noqa: E402
import suyoung_3d_am_benchmark as bm  # noqa: E402
import suyoung_3d_wave1d as w1d  # noqa: E402
import test_suyoung_3d_wave1d as t1d  # noqa: E402  (Wave 1D synthetic receipt helper, reused for the guard)
import suyoung_3d_wave1e as w1e  # noqa: E402

ROOT = _THIS_DIR.parent
PLAN_PATH = ROOT / "docs" / "data" / "suyoung_3d_wave1e_ibb_20261208" / "plan.json"

# ---------------------------------------------------------------------------
# Contract (written independently of plan.json and of the module)
# ---------------------------------------------------------------------------
LABEL = "DEVELOPMENT_DATA_ONLY / WAVE1E_M3_8C_LAB20261014"
OUT_DIR = "out_wave1e_d84db0237_ibb"
A1 = "w1e_m3_mu25_v0025_8c_s101"
A2 = "w1e_m3_mu25_v00125_8c_s101"
A3 = "w1e_m3_mu25_v0025_10c_s101"
A4 = "w1e_m3_mu25_v0025_8c_sh05"
A5 = "w1e_m3_mu25_v0025_8c_s202"
A6 = "w1e_m3_mu25_v0025_8c_s303"
A7 = "w1e_m3_mu25_v0025_6c_s101"
A8 = "w1e_m3_mu00_v0025_8c_s101"
REG = {
    A1: dict(no=1, symbol="①", mu=0.25, mach=0.0025, cells=8, shift=0.0, seed=101, role="primary_base", report_only=False),
    A2: dict(no=2, symbol="②", mu=0.25, mach=0.00125, cells=8, shift=0.0, seed=101, role="primary_qs_vhalf", report_only=False),
    A3: dict(no=3, symbol="③", mu=0.25, mach=0.0025, cells=10, shift=0.0, seed=101, role="grid_refined_10c", report_only=False),
    A4: dict(no=4, symbol="④", mu=0.25, mach=0.0025, cells=8, shift=0.5, seed=101, role="shift_8c", report_only=False),
    A5: dict(no=5, symbol="⑤", mu=0.25, mach=0.0025, cells=8, shift=0.0, seed=202, role="seed_202", report_only=False),
    A6: dict(no=6, symbol="⑥", mu=0.25, mach=0.0025, cells=8, shift=0.0, seed=303, role="seed_303", report_only=False),
    A7: dict(no=7, symbol="⑦", mu=0.25, mach=0.0025, cells=6, shift=0.0, seed=101, role="report_only_6c", report_only=True),
    A8: dict(no=8, symbol="⑧", mu=0.0, mach=0.0025, cells=8, shift=0.0, seed=101, role="report_only_mu00", report_only=True),
}
GATE_ARMS = (A1, A2, A3, A4, A5, A6)
REPORT_ONLY_ARMS = (A7, A8)
# Wave 1D §5 thresholds, unchanged (registration §4)
THR = dict(
    qs=dict(phi="0.01", fam="0.05", rel_tau2="0.05"),
    refine=dict(phi="0.01", fam="0.05", rel_tau2="0.10"),
    shift=dict(phi="0.005", fam="0.03", rel_tau2="0.05"),
)
RECONTACT_ONLY_VERDICT = dict(
    real_load_reached=True, u4_unload_clean=True, finite_ok=True, stabilization_complete=True,
    recontact_free=False, detach_ok=False, u4_real_load_verified=False,
)
PASS_VERDICT = {k: True for k in RECONTACT_ONLY_VERDICT}
# Wave 1D evaluator after the W1DE-P201 fix (commit 37a5b9fc6) — must stay byte-identical (registration §5-3)
WAVE1D_MODULE_SHA256 = "ea3f8e52b03b3f3af515056a493f01a8f3272a8017845e7a74d0d9bd56c86d6f"
WAVE1D_NAMES = (
    "w1d_m3_mu25_v0025_s101", "w1d_m3_mu25_v00125_s101", "w1d_m3_mu00_v0025_s101", "w1d_m3_mu00_v00125_s101",
    "w1d_m3_mu00_v005_s101", "w1d_m3_mu25_v0025_6c_sh05", "w1d_m3_mu25_v0025_8c", "w1d_m3_mu25_v0025_8c_sh05",
    "w1d_m3_mu25_v0025_s202", "w1d_m3_mu25_v0025_s303",
)
TECH = "TECH_ERROR"
HOLD = "SCIENTIFIC_HOLD"
GO = "GO"


def _clock(cells: int, mach: float) -> dict:
    return bm.compute_3way_physical_clock_schedule(
        am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=cells,
        e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25, platen_mach=mach, dens_gen="lab20261014",
    )


def _make_trace(*, steps_load, steps_hold, dt, detach_locals, above, extra, p_top, p_bot, f_am, phi, h_um):
    """Producer-shaped trace: load rows, one load_target row, unload rows (global step = load + hold +
    unload substeps), one 'unload_detach' row per detach, a stabilization-end row."""
    tr = [
        dict(phase="load", step=20, z_lid_um=17.4, porosity=0.56, p_top_gpa=0.0, p_bot_gpa=0.0, f_am_top=0.0,
             f_am_bot=0.0, ke_am=0.0, ke_se=0.0, max_vam_over_vw=0.0, rms_vam_over_vw=0.0, rms_wamr_over_vw=0.0),
        dict(phase="load_target", step=steps_load, z_lid_um=round(h_um, 4), porosity=round(1.0 - phi, 5),
             p_top_gpa=p_top, p_bot_gpa=p_bot, f_am_top=f_am, f_am_bot=0.5842, ke_am=5.4e-05, ke_se=1.0e-05),
    ]
    u0 = steps_load + steps_hold
    rows = [(20, "unload", 0.25, 0.258), (320, "unload", 0.21, 0.212)]
    for d in detach_locals:
        rows.append((d, "unload_detach", 9e-05, 0.0001))
    for s, pm, px in above:
        rows.append((s, "unload", pm, px))
    rows.append((detach_locals[-1] + extra, "unload", 8e-05, 8e-05))
    rows.sort()
    for s, ph, pm, px in rows:
        g = u0 + s
        tr.append(dict(phase=ph, step=g, t_phys=round(g * dt, 6), z_lid_um=12.0, p_top_gpa=pm,
                       p_top_max_sub_gpa=px, p_bot_gpa=0.0025, ke_am=5e-06, ke_se=2.7e-06))
    return tr


def make_receipt(
    name: str,
    *,
    phi: float = 0.72921,
    f_am: float = 0.7679,
    tau2: float = 7.3202,
    p_top: float = 0.30125,
    p_bot: float = 0.31255,
    ke_am: float = 0.0043,
    ke_se: float = 0.0009,
    h_um: str = "10.79",
    z_after_load_box: float | None = None,
    z_bed_load_um: float = 10.7815,
    z_bed_unload_um: float = 11.8604,
    tau2_ul: float | None = 363.0936,
    perc_ul: bool = True,
    pack_sha256: str | None = None,
    recontact: bool = False,
    steps_load: int = 143600,
    detach_local: int = 22160,
) -> dict:
    """Synthetic Wave 1E receipt in the producer schema (run_am_3way_benchmark), registered values."""
    reg = REG[name]
    cells = reg["cells"]
    nx = 20 * cells
    z_floor_cells = max(2, int(round(0.5 * cells)))
    z_floor = (Decimal(z_floor_cells) + Decimal(str(reg["shift"]))) / Decimal(nx)
    if z_after_load_box is None:
        z_after_load_box = float(z_floor + Decimal(str(h_um)) / Decimal("20"))
    h_float = (z_after_load_box - float(z_floor)) * 20.0
    clk = _clock(cells, reg["mach"])
    hold = int(clk["hold_steps_eff"])
    confirm = int(clk["detach_confirm_steps_target"])
    extra = int(clk["detach_extra_steps_target"])
    dt = float(clk["dt"])
    if pack_sha256 is None:
        pack_sha256 = f"{reg['seed']:064x}"
    rec_d = additives.dens_record("lab20261014")
    rho_am_rel = rec_d["dens_g_cm3"]["AM"] / rec_d["dens_g_cm3"]["SE"]
    se_vf = (0.20 / rec_d["dens_g_cm3"]["SE"]) / (0.80 / rec_d["dens_g_cm3"]["AM"] + 0.20 / rec_d["dens_g_cm3"]["SE"])
    if recontact:
        d1 = detach_local - 4955
        detach_locals = [d1, detach_local]
        above = [(d1 + 180, 0.00011, 0.00011), (d1 + 480, 0.00014, 0.00014), (d1 + 780, 0.00012, 0.00012)]
        verdict = dict(RECONTACT_ONLY_VERDICT)
        status = "AM_3WAY_INCOMPLETE"
        rc_count, rc_max = 1, 0.000101
    else:
        detach_locals = [detach_local]
        above = []
        verdict = dict(PASS_VERDICT)
        status = "AM_3WAY_PASS"
        rc_count, rc_max = 0, 0.0
    steps_unload = detach_local + extra
    spr = round(100.0 * (z_bed_unload_um - z_bed_load_um) / z_bed_load_um, 3)
    return dict(
        label=LABEL,
        physics_result=False,
        stage3_go=False,
        three_dimensional_go=False,
        name=name,
        am_model="full_mpm",
        arch="cuda",
        seed=reg["seed"],
        box_um=[20.0, 20.0, 18.0],
        d_am_um=6.0,
        d_se_um=1.0,
        am_wt_actual=0.80001,
        n_am=16,
        n_se=2555,
        pack_sha256=pack_sha256,
        cells_per_d_se=cells,
        grid=[nx, nx, int(round(18.0 * cells)) + 14],
        dx_um=round(20.0 / nx, 5),
        grid_origin_shift_dx=[reg["shift"]] * 3,
        z_floor_box=float(z_floor),
        z_floor_um=float(z_floor * 20),
        z_after_load_box=z_after_load_box,
        z_lid_load_target_um=round(h_float, 6),
        load_target_nz_expected=86,
        h_bed_init_um=18.06,
        n_fields=12,
        k_am=4,
        k_se=8,
        e_se_gpa=22.06,
        nu_se=0.36,
        sigma_y_se_gpa=0.3,
        e_am_gpa=140.0,
        nu_am=0.25,
        target_gpa=0.3,
        rho_am_rel=round(rho_am_rel, 5),
        mu_se_se=0.0,
        mu_am_se=reg["mu"],
        mu_am_am=0.25,
        hertz_e_rest=None,
        beta_pos=0.15,
        damp_load_dev_zeta=0.0,
        damp_unload_zeta=0.05,
        platen_mach=reg["mach"],
        dt=dt,
        dt_se_ref=clk["dt_se_ref"],
        dt_clock_ref=clk["dt_clock_ref"],
        v_wall=clk["v_wall"],
        steps_load=steps_load,
        steps_hold=hold,
        steps_unload=steps_unload,
        t_hold_phys_target=round(clk["hold_time_phys_target"], 6),
        t_hold_phys=round(hold * dt, 6),
        detach_confirm_steps_target=confirm,
        detach_extra_steps_target=extra,
        reached_target=True,
        porosity_at_target=round(1.0 - phi, 5),
        phi_at_target=phi,
        p_top_at_target_gpa=p_top,
        p_bot_at_target_gpa=p_bot,
        force_balance_rel_at_target=round(abs(p_top - p_bot) / p_top, 4),
        f_am_top_at_target=f_am,
        f_am_bot_at_target=0.5842,
        p_top_hold_end_gpa=round(p_top * 0.92, 5),
        p_bot_hold_end_gpa=round(p_bot * 0.96, 5),
        f_am_top_hold_end=f_am,
        z_bed_load_um=z_bed_load_um,
        z_bed_unload_um=z_bed_unload_um,
        porosity_after_unload_bed=0.33,
        phi_after_unload_bed=0.67,
        springback_pct=spr,
        detached=True,
        detach_stabilization_complete=True,
        detach_extra_steps_remaining=0,
        recontact_after_detach=recontact,
        recontact_event_count=rc_count,
        max_recontact_substep_gpa=rc_max,
        detach_step=detach_local,
        p_top_unload_end_gpa=8.7e-05,
        p_top_unload_end_max_sub_gpa=8.8e-05,
        p_bot_unload_end_gpa=0.002535,
        min_p_top_unload_gpa=2.5e-05,
        u4_neg_top_steps=0,
        nonfinite_count=0,
        w_ext_load=0.0157,
        ke_am_over_wext_target=ke_am,
        ke_se_over_wext_target=ke_se,
        save_state_path=f"{OUT_DIR}/{name}.npz",
        state_npz_sha256="ab" * 32,
        voxel_load=dict(
            contact_area_role="diagnostic_only",
            am_vox_source="deformed_mpm_points",
            se_grain_ids_valid=True,
            se_percolating=True,
            fv_converged=True,
            tau2_bulk_fv=tau2,
            a_real_over_a_am=0.0005,
            vox_grid=[nx, nx, 86],
            downsample_used=1,
        ),
        voxel_unload=dict(
            contact_area_role="diagnostic_only",
            am_vox_source="deformed_mpm_points",
            se_grain_ids_valid=True,
            se_percolating=perc_ul,
            fv_converged=True,
            tau2_bulk_fv=tau2_ul if perc_ul else None,
            a_real_over_a_am=0.0,
            vox_grid=[nx, nx, 95],
            downsample_used=1,
        ),
        verdict=verdict,
        status=status,
        trace=_make_trace(steps_load=steps_load, steps_hold=hold, dt=dt, detach_locals=detach_locals, above=above,
                          extra=extra, p_top=p_top, p_bot=p_bot, f_am=f_am, phi=phi, h_um=h_float),
        dens_gen="lab20261014",
        dens_g_cm3=rec_d["dens_g_cm3"],
        dens_carried_from_gen1=rec_d["dens_carried_from_gen1"],
        se_vol_frac_target=round(se_vf, 6),
        se_vol_frac_realized=round(se_vf, 6),
    )


def default_arms(**overrides_by_name) -> dict:
    """All 8 registered arms with GO-sized differences (8c base, 10c / shift / seeds / 6c / mu=0)."""
    kw = {
        A1: dict(ke_am=0.0040),
        A2: dict(phi=0.73000, f_am=0.7700, tau2=7.40, ke_am=0.0010),
        A3: dict(phi=0.73200, f_am=0.7750, tau2=7.00),
        A4: dict(phi=0.73000, f_am=0.7700, tau2=7.20, h_um="10.84"),
        A5: dict(phi=0.73100, f_am=0.7600, tau2=6.90, ke_am=0.0042),
        A6: dict(phi=0.72700, f_am=0.7720, tau2=7.70, ke_am=0.0039),
        A7: dict(phi=0.71600, f_am=0.6740, tau2=10.08),
        A8: dict(phi=0.72000, f_am=0.7000, tau2=8.00),
    }
    for nm, extra in overrides_by_name.items():
        kw[nm] = {**kw[nm], **extra}
    return {nm: make_receipt(nm, **kw[nm]) for nm in REG}


def _set_path(arm: dict, dotted: str, value) -> None:
    parts = dotted.split(".")
    d = arm
    for p in parts[:-1]:
        d = d[p]
    d[parts[-1]] = value


def _del_path(arm: dict, dotted: str) -> None:
    parts = dotted.split(".")
    d = arm
    for p in parts[:-1]:
        d = d[p]
    del d[parts[-1]]


def _gate_core(res: dict) -> dict:
    """Gate-relevant fields of a grid/shift result (everything except the report-only block)."""
    return {k: v for k, v in res.items() if k != "report_only_three_level"}


def _load_plan() -> dict:
    return json.loads(PLAN_PATH.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# A. Registration, plan.json contract, pins
# ---------------------------------------------------------------------------
class TestW1ERegistrationAndPlan(unittest.TestCase):
    def test_registered_arms_match_independent_contract(self):
        self.assertEqual(w1e.WAVE1E_LABEL, LABEL)
        self.assertEqual(w1e.WAVE1E_DENS_GEN, "lab20261014")
        self.assertEqual(w1e.WAVE1E_OUT_DIR, OUT_DIR)
        self.assertEqual(set(w1e.WAVE1E_REGISTERED_ARMS), set(REG))
        for nm, r in REG.items():
            s = w1e.WAVE1E_REGISTERED_ARMS[nm]
            self.assertEqual(s["no"], r["no"], nm)
            self.assertEqual(s["symbol"], r["symbol"], nm)
            self.assertEqual(s["mu_am_se"], r["mu"], nm)
            self.assertEqual(s["platen_mach"], r["mach"], nm)
            self.assertEqual(s["cells_per_d_se"], r["cells"], nm)
            self.assertEqual(tuple(s["shift_dx"]), (r["shift"],) * 3, nm)
            self.assertEqual(s["seed"], r["seed"], nm)
            self.assertEqual(s["role"], r["role"], nm)
            self.assertIs(s["report_only"], r["report_only"], nm)

    def test_gate_membership_mu25_only_report_only_arms_excluded(self):
        self.assertEqual(tuple(w1e.WAVE1E_GATE_ARMS), GATE_ARMS)
        self.assertEqual(tuple(w1e.WAVE1E_REPORT_ONLY_ARMS), REPORT_ONLY_ARMS)
        self.assertEqual(tuple(w1e.WAVE1E_QS_PAIR), (A1, A2))
        self.assertEqual(dict(w1e.WAVE1E_GRID_SHIFT_ARMS), dict(base=A1, refined=A3, shifted=A4))
        self.assertEqual(w1e.WAVE1E_COARSE_6C_ARM, A7)
        self.assertEqual(dict(w1e.WAVE1E_SEED_ARMS), {101: A1, 202: A5, 303: A6})
        self.assertEqual(w1e.WAVE1E_MU00_ARM, A8)
        gate_names = set(w1e.WAVE1E_QS_PAIR) | set(w1e.WAVE1E_GRID_SHIFT_ARMS.values()) | set(w1e.WAVE1E_SEED_ARMS.values())
        self.assertEqual(gate_names, set(GATE_ARMS))
        for nm in gate_names:
            self.assertEqual(w1e.WAVE1E_REGISTERED_ARMS[nm]["mu_am_se"], 0.25, nm)
            self.assertFalse(w1e.WAVE1E_REGISTERED_ARMS[nm]["report_only"], nm)
        self.assertTrue(gate_names.isdisjoint(REPORT_ONLY_ARMS))

    def test_thresholds_unchanged_from_wave1d(self):
        t = w1e.WAVE1E_THRESHOLDS
        self.assertEqual(dict(t["qs"]), THR["qs"])
        self.assertEqual(dict(t["refine"]), THR["refine"])
        self.assertEqual(dict(t["shift"]), THR["shift"])
        self.assertEqual(t["ke_over_wext"], "0.01")
        self.assertEqual(t["target_pressure_rel"], "0.15")
        self.assertEqual(t["pair_pressure_rel"], "0.10")
        self.assertEqual(t["hold_time_rel"], "0.005")
        self.assertEqual(t["v_wall_rel"], "0.0001")
        self.assertEqual(tuple(t["speed_ratio_band"]), ("0.49", "0.51"))
        self.assertEqual(tuple(t["shift_diag_band"]), ("0.35", "0.65"))
        self.assertEqual(w1e.DETACH_THRESHOLD_GPA, 1e-4)

    def test_plan_json_matches_registration(self):
        plan = _load_plan()
        self.assertEqual(w1e.check_plan_contract(plan), [])
        loaded, problems = w1e.load_plan(PLAN_PATH)
        self.assertEqual(problems, [])
        self.assertEqual(loaded["label"], LABEL)
        for a in plan["arms"]:
            clk = w1e.expected_clock(a["name"])
            self.assertEqual(clk["detach_confirm_steps"], a["clock"]["detach_confirm_steps"], a["name"])
            self.assertEqual(clk["detach_stab_steps"], a["clock"]["detach_stab_steps"], a["name"])
            self.assertEqual(clk["hold_steps"], a["clock"]["hold_steps"], a["name"])

    def test_plan_mismatches_fail_closed(self):
        base = _load_plan()

        def arm_idx(name):
            return next(i for i, a in enumerate(base["arms"]) if a["name"] == name)

        def mut(fn):
            p = copy.deepcopy(base)
            fn(p)
            return p

        cases = {
            "mu": lambda p: p["arms"][arm_idx(A1)].__setitem__("mu_am_se", 0.0),
            "mu_bool": lambda p: p["arms"][arm_idx(A1)].__setitem__("mu_am_se", True),
            "mach_str": lambda p: p["arms"][arm_idx(A1)].__setitem__("platen_mach", "0.0025"),
            "cells": lambda p: p["arms"][arm_idx(A3)].__setitem__("cells_per_d_se", 12),
            "shift": lambda p: p["arms"][arm_idx(A4)].__setitem__("grid_origin_shift_dx", 0.25),
            "seed": lambda p: p["arms"][arm_idx(A5)].__setitem__("seed", 404),
            "report_only_7": lambda p: p["arms"][arm_idx(A7)].__setitem__("report_only", False),
            "report_only_8": lambda p: p["arms"][arm_idx(A8)].__setitem__("report_only", False),
            "gate_arm_report_only": lambda p: p["arms"][arm_idx(A2)].__setitem__("report_only", True),
            "role": lambda p: p["arms"][arm_idx(A6)].__setitem__("role", "seed_202"),
            "missing_arm": lambda p: p["arms"].pop(arm_idx(A8)),
            "duplicate_arm": lambda p: p["arms"].append(copy.deepcopy(p["arms"][arm_idx(A1)])),
            "extra_arm": lambda p: p["arms"].append(dict(copy.deepcopy(p["arms"][arm_idx(A1)]), name="w1e_m3_mu25_v0025_12c_s101")),
            "renamed": lambda p: p["arms"][arm_idx(A1)].__setitem__("name", "w1e_m3_mu25_v0025_8c_s101b"),
            "label": lambda p: p.__setitem__("label", "DEVELOPMENT_DATA_ONLY / WAVE1D_M3_LAB20261014"),
            "scope": lambda p: p["scope"].__setitem__("physics_result", True),
            "schema": lambda p: p.__setitem__("schema", "suyoung3d_wave1d_ibb_plan_v1"),
            "clock_dt": lambda p: p["arms"][arm_idx(A1)]["clock"].__setitem__("dt", p["arms"][arm_idx(A1)]["clock"]["dt"] * 1.01),
            "clock_cap": lambda p: p["arms"][arm_idx(A2)]["clock"].__setitem__("max_unload_steps", 105628),
            "clock_confirm": lambda p: p["arms"][arm_idx(A3)]["clock"].__setitem__("detach_confirm_steps", 660),
            "receipt_path": lambda p: p["arms"][arm_idx(A1)].__setitem__("receipt_json", "other/w1e_m3_mu25_v0025_8c_s101.json"),
            "npz_path": lambda p: p["arms"][arm_idx(A1)].__setitem__("state_npz", "out/w1e_m3_mu25_v0025_8c_s101.npz"),
            "common_args": lambda p: p.__setitem__("common_args", [x for x in p["common_args"] if x not in ("--voxel-downsample", "1")]),
            "producer_sha": lambda p: p["producer"]["files"].__setitem__("scripts/additives.py", "0" * 64),
            "out_dir": lambda p: p.__setitem__("out_dir", "out_wave1e_other"),
            "prereg": lambda p: p["contract"].__setitem__("preregistration", "docs/reviews/other.md"),
        }
        for label, fn in cases.items():
            problems = w1e.check_plan_contract(mut(fn))
            self.assertTrue(problems, f"plan mutation {label!r} not detected")
        self.assertTrue(w1e.check_plan_contract([]))
        self.assertTrue(w1e.check_plan_contract(None))
        with tempfile.TemporaryDirectory() as td:
            missing = Path(td) / "nope.json"
            plan, problems = w1e.load_plan(missing)
            self.assertIsNone(plan)
            self.assertTrue(problems)
            bad = Path(td) / "bad.json"
            bad.write_text("{not json", encoding="utf-8")
            plan, problems = w1e.load_plan(bad)
            self.assertIsNone(plan)
            self.assertTrue(problems)

    def test_producer_files_equal_plan_pins_and_wave1d_module_unchanged(self):
        plan = _load_plan()
        for rel, h in plan["producer"]["files"].items():
            self.assertEqual(hashlib.sha256((ROOT / rel).read_bytes()).hexdigest(), h, rel)
            self.assertEqual(w1e.WAVE1E_PRODUCER_SHA256[rel], h, rel)
        got = hashlib.sha256((_THIS_DIR / "suyoung_3d_wave1d.py").read_bytes()).hexdigest()
        self.assertEqual(got, WAVE1D_MODULE_SHA256,
                         "scripts/suyoung_3d_wave1d.py changed — registration §5-3 keeps Wave 1E rules in the new module")


# ---------------------------------------------------------------------------
# B. Recontact rule (나): completion classification
# ---------------------------------------------------------------------------
class TestW1ERecontactRuleNa(unittest.TestCase):
    def test_pass_record_classified_pass(self):
        c = w1e.classify_arm_completion("arm", make_receipt(A1))
        self.assertEqual(c["completion_class"], w1e.COMPLETION_PASS)
        self.assertEqual(c["unload_side_status"], w1e.UNLOAD_SIDE_REPORT_ONLY)
        self.assertEqual(c["tech_reasons"], [])

    def test_recontact_only_shape_accepted(self):
        arm = make_receipt(A2, recontact=True)
        c = w1e.classify_arm_completion("arm", arm)
        self.assertEqual(c["completion_class"], w1e.COMPLETION_RECONTACT_ONLY)
        self.assertEqual(c["unload_side_status"], w1e.UNLOAD_RECONTACT_HOLD)
        self.assertEqual(c["tech_reasons"], [])
        # recontact_event_count may be any strict int >= 1
        arm["recontact_event_count"] = 3
        self.assertEqual(w1e.classify_arm_completion("arm", arm)["completion_class"], w1e.COMPLETION_RECONTACT_ONLY)

    def test_recontact_only_deviations_are_tech_error(self):
        deviations = [
            ("verdict.real_load_reached", False), ("verdict.u4_unload_clean", False), ("verdict.finite_ok", False),
            ("verdict.stabilization_complete", False), ("verdict.recontact_free", True), ("verdict.detach_ok", True),
            ("verdict.u4_real_load_verified", True), ("verdict.real_load_reached", 1), ("verdict.detach_ok", None),
            ("verdict.recontact_free", "False"), ("recontact_after_detach", False), ("recontact_after_detach", 1),
            ("recontact_event_count", 0), ("recontact_event_count", 1.0), ("recontact_event_count", "1"),
            ("recontact_event_count", True), ("recontact_event_count", -1), ("recontact_event_count", None),
            ("detached", False), ("detached", None), ("detach_stabilization_complete", False),
            ("nonfinite_count", 1), ("nonfinite_count", 0.0), ("nonfinite_count", None), ("reached_target", False),
            ("verdict", None), ("verdict", []), ("verdict", "ok"),
        ]
        for path, val in deviations:
            arm = make_receipt(A2, recontact=True)
            _set_path(arm, path, val)
            c = w1e.classify_arm_completion("arm", arm)
            self.assertEqual(c["completion_class"], w1e.COMPLETION_TECH, f"{path}={val!r} accepted")
            self.assertTrue(c["tech_reasons"], f"{path}={val!r}")
            self.assertEqual(c["unload_side_status"], w1e.UNLOAD_SIDE_TECH)
        for path in [f"verdict.{k}" for k in RECONTACT_ONLY_VERDICT] + [
            "status", "verdict", "recontact_after_detach", "recontact_event_count", "detached",
            "detach_stabilization_complete", "nonfinite_count", "reached_target",
        ]:
            arm = make_receipt(A2, recontact=True)
            _del_path(arm, path)
            c = w1e.classify_arm_completion("arm", arm)
            self.assertEqual(c["completion_class"], w1e.COMPLETION_TECH, f"missing {path} accepted")

    def test_other_incomplete_shapes_are_tech_error(self):
        """Producer-consistent INCOMPLETE records that are not the recontact-only shape stay TECH_ERROR."""
        shapes = {
            "not_detached_budget": dict(
                top=dict(detached=False, detach_stabilization_complete=False, recontact_after_detach=False, recontact_event_count=0),
                verdict=dict(detach_ok=False, stabilization_complete=False, recontact_free=True, u4_real_load_verified=False)),
            "budget_after_recontact": dict(
                top=dict(detached=False, detach_stabilization_complete=False, recontact_after_detach=True, recontact_event_count=1),
                verdict=dict(detach_ok=False, stabilization_complete=False, recontact_free=False, u4_real_load_verified=False)),
            "u4_negative": dict(
                top=dict(u4_neg_top_steps=3),
                verdict=dict(u4_unload_clean=False, u4_real_load_verified=False)),
            "u4_negative_with_recontact": dict(
                top=dict(recontact_after_detach=True, recontact_event_count=1),
                verdict=dict(u4_unload_clean=False, detach_ok=False, recontact_free=False, u4_real_load_verified=False)),
            "nonfinite": dict(
                top=dict(nonfinite_count=4),
                verdict=dict(finite_ok=False, u4_real_load_verified=False)),
            "real_load_not_reached": dict(
                top=dict(reached_target=False),
                verdict=dict(real_load_reached=False, u4_real_load_verified=False)),
        }
        for label, sh in shapes.items():
            arm = make_receipt(A2)
            arm["status"] = "AM_3WAY_INCOMPLETE"
            arm.update(sh["top"])
            arm["verdict"].update(sh["verdict"])
            c = w1e.classify_arm_completion("arm", arm)
            self.assertEqual(c["completion_class"], w1e.COMPLETION_TECH, label)
            a1 = make_receipt(A1)
            res = w1e.evaluate_w1e_quasistatic_gate(a1, arm)
            self.assertEqual(res["outcome_class"], TECH, label)
            self.assertFalse(res["m3_quasistatic_go"], label)

    def test_pass_with_recontact_field_or_inconsistent_subfields_is_tech_error(self):
        mutations = {
            "recontact_after_detach": dict(top=dict(recontact_after_detach=True)),
            "recontact_event_count": dict(top=dict(recontact_event_count=1)),
            "recontact_all_fields": dict(top=dict(recontact_after_detach=True, recontact_event_count=1),
                                         verdict=dict(recontact_free=False)),
            "verdict_recontact_free": dict(verdict=dict(recontact_free=False)),
            "verdict_detach_ok": dict(verdict=dict(detach_ok=False)),
            "verdict_stabilization": dict(verdict=dict(stabilization_complete=False)),
            "verdict_u4_false": dict(verdict=dict(u4_real_load_verified=False)),
            "top_detached_false": dict(top=dict(detached=False)),
            "top_stabilization_false": dict(top=dict(detach_stabilization_complete=False)),
            "finite_ok_but_nonfinite": dict(top=dict(nonfinite_count=2)),
            "reached_target_false": dict(top=dict(reached_target=False)),
        }
        for label, m in mutations.items():
            arm = make_receipt(A1)
            arm.update(m.get("top", {}))
            arm["verdict"].update(m.get("verdict", {}))
            c = w1e.classify_arm_completion("arm", arm)
            self.assertEqual(c["completion_class"], w1e.COMPLETION_TECH, label)
            if label.startswith(("recontact_", "verdict_recontact_free")):
                # the reason names the recontact field explicitly (not only the generic inconsistency)
                self.assertTrue(any("pass_with_recontact_field" in r for r in c["tech_reasons"]), (label, c["tech_reasons"]))
            res = w1e.evaluate_w1e_quasistatic_gate(arm, make_receipt(A2))
            self.assertEqual(res["outcome_class"], TECH, label)

    def test_truthy_non_bool_fields_are_tech_error(self):
        """Python treats 1 == True: a PASS-shaped record whose flags are 1 / 1.0 / 'True' must not pass."""
        for bad in (1, 1.0, "True", "yes"):
            for k in RECONTACT_ONLY_VERDICT:
                arm = make_receipt(A1)
                arm["verdict"][k] = bad
                c = w1e.classify_arm_completion("arm", arm)
                self.assertEqual(c["completion_class"], w1e.COMPLETION_TECH, (k, bad))
                self.assertIn(f"invalid_type:arm.verdict.{k}:{bad!r}", c["tech_reasons"])
            for k in ("reached_target", "detached", "detach_stabilization_complete"):
                arm = make_receipt(A1)
                arm[k] = bad
                c = w1e.classify_arm_completion("arm", arm)
                self.assertEqual(c["completion_class"], w1e.COMPLETION_TECH, (k, bad))
                self.assertIn(f"invalid_type:arm.{k}:{bad!r}", c["tech_reasons"])
        for falsy in (0, 0.0, "", None):
            arm = make_receipt(A1)
            arm["recontact_after_detach"] = falsy
            c = w1e.classify_arm_completion("arm", arm)
            self.assertEqual(c["completion_class"], w1e.COMPLETION_TECH, falsy)

    def test_unknown_status_strings_are_tech_error(self):
        for st in ("AM_3WAY_FAIL", "", None, "am_3way_pass", "AM_3WAY_PASS ", "U10_AM_3WAY_PASS", 1, True):
            for recontact in (False, True):
                arm = make_receipt(A2, recontact=recontact)
                arm["status"] = st
                c = w1e.classify_arm_completion("arm", arm)
                self.assertEqual(c["completion_class"], w1e.COMPLETION_TECH, f"status={st!r}")
                self.assertTrue(any("status" in r for r in c["tech_reasons"]), c["tech_reasons"])
        self.assertEqual(w1e.classify_arm_completion("arm", None)["completion_class"], w1e.COMPLETION_TECH)
        self.assertEqual(w1e.classify_arm_completion("arm", [])["completion_class"], w1e.COMPLETION_TECH)


# ---------------------------------------------------------------------------
# C. Per-arm QC = Wave 1D QC (reused, incl. the W1DE-P201 fix) + Wave 1E role vs plan
# ---------------------------------------------------------------------------
class TestW1EArmQCReuse(unittest.TestCase):
    @staticmethod
    def _w1d_qc(arm):
        t, m, r = [], [], []
        w1d._check_w1d_arm_qc("arm", arm, t, m, r)
        return t, m, r

    def test_pass_arm_qc_reasons_equal_wave1d_qc(self):
        muts = [
            lambda a: None,
            lambda a: a["voxel_load"].__setitem__("downsample_used", 2),
            lambda a: a.__setitem__("ke_am_over_wext_target", 0.012),
            lambda a: a["voxel_load"].update(se_percolating=False, tau2_bulk_fv=None),
            lambda a: a.__delitem__("phi_at_target"),
            lambda a: a.__setitem__("p_top_at_target_gpa", 0.36),
            lambda a: a["voxel_load"].__setitem__("fv_converged", False),
        ]
        for i, fn in enumerate(muts):
            arm = make_receipt(A1)
            fn(arm)
            t, m, r = self._w1d_qc(arm)
            res = w1e.check_w1e_arm("arm", arm, A1)
            self.assertEqual(res["qc_reasons"]["tech"], t, i)
            self.assertEqual(res["qc_reasons"]["mech"], m, i)
            self.assertEqual(res["qc_reasons"]["trans"], r, i)

    def test_recontact_only_arm_qc_differs_from_wave1d_only_by_the_recontact_reasons(self):
        arm = make_receipt(A2, recontact=True, ke_am=0.0011)
        t, m, r = self._w1d_qc(arm)
        res = w1e.check_w1e_arm("arm", arm, A2)
        self.assertEqual(sorted(set(t) - set(res["qc_reasons"]["tech"])),
                         sorted(["arm_status_not_pass:'AM_3WAY_INCOMPLETE'", "arm_u4_real_load_verified_not_true"]))
        self.assertEqual(set(m) - set(res["qc_reasons"]["mech"]), {"arm_recontact_after_detach"})
        self.assertEqual(res["qc_reasons"]["trans"], r)
        self.assertEqual(res["tech_reasons"], [])
        self.assertEqual(res["mech_hold_reasons"], [])
        self.assertEqual(res["completion_class"], w1e.COMPLETION_RECONTACT_ONLY)

    def test_p201_downsample_strict_on_wave1e_arms(self):
        for recontact in (False, True):
            arm = make_receipt(A2, recontact=recontact)
            self.assertNotIn("voxel_downsample", arm)
            self.assertEqual(w1e.check_w1e_arm("arm", arm, A2)["tech_reasons"], [])
            for bad in (2, 0, -1, True, 1.0, "1", None):
                arm = make_receipt(A2, recontact=recontact)
                arm["voxel_load"]["downsample_used"] = bad
                res = w1e.check_w1e_arm("arm", arm, A2)
                self.assertTrue(any("downsample" in x for x in res["tech_reasons"]), f"{bad!r} recontact={recontact}")
            arm = make_receipt(A2, recontact=recontact)
            del arm["voxel_load"]["downsample_used"]
            self.assertIn("missing:arm.voxel_load.downsample_used", w1e.check_w1e_arm("arm", arm, A2)["tech_reasons"])
            arm = make_receipt(A2, recontact=recontact)
            arm["voxel_downsample"] = 1
            arm["voxel_load"]["downsample_used"] = 2
            self.assertTrue(any("downsample" in x for x in w1e.check_w1e_arm("arm", arm, A2)["tech_reasons"]))

    def test_recontact_only_arm_keeps_other_qc_checks(self):
        arm = make_receipt(A2, recontact=True, ke_am=0.01)
        res = w1e.check_w1e_arm("arm", arm, A2)
        self.assertTrue(any("ke_am_over_wext" in x for x in res["mech_hold_reasons"]), res["mech_hold_reasons"])
        arm = make_receipt(A2, recontact=True)
        arm["voxel_load"].update(se_percolating=False, tau2_bulk_fv=None)
        self.assertIn("arm_se_not_percolating", w1e.check_w1e_arm("arm", arm, A2)["trans_hold_reasons"])
        arm = make_receipt(A2, recontact=True)
        arm["voxel_load"]["fv_converged"] = False
        self.assertIn("arm_fv_not_converged", w1e.check_w1e_arm("arm", arm, A2)["tech_reasons"])
        arm = make_receipt(A2, recontact=True)
        arm["ke_se_over_wext_target"] = -1e-6
        self.assertTrue(any(x.startswith("negative:arm.ke_se") for x in w1e.check_w1e_arm("arm", arm, A2)["tech_reasons"]))

    def test_role_parameters_vs_plan_fail_closed(self):
        clk = _clock(8, 0.0025)
        muts = {
            "name_space": ("name", A1 + " "),
            "name_other_arm": ("name", A2),
            "label_wave1d": ("label", "DEVELOPMENT_DATA_ONLY / WAVE1D_M3_LAB20261014"),
            "physics_result": ("physics_result", True),
            "stage3_go": ("stage3_go", None),
            "three_d_go": ("three_dimensional_go", "false"),
            "dens_gen": ("dens_gen", "gen1"),
            "am_model": ("am_model", "hertz_rigid"),
            "vox_source": ("voxel_load.am_vox_source", "centers"),
            "mu": ("mu_am_se", 0.0),
            "mach": ("platen_mach", 0.00125),
            "cells": ("cells_per_d_se", 10),
            "cells_float": ("cells_per_d_se", 8.0),
            "shift": ("grid_origin_shift_dx", [0.5, 0.5, 0.5]),
            "shift_len": ("grid_origin_shift_dx", [0.0, 0.0]),
            "shift_none": ("grid_origin_shift_dx", None),
            "seed": ("seed", 202),
            "seed_float": ("seed", 101.0),
            "seed_bool": ("seed", True),
            "arch": ("arch", "cpu"),
            "beta_pos": ("beta_pos", 0.2),
            "dt": ("dt", clk["dt"] * 1.01),
            "dt_none": ("dt", None),
            "v_wall": ("v_wall", clk["v_wall"] * 1.001),
            "v_wall_zero": ("v_wall", 0.0),
            "confirm": ("detach_confirm_steps_target", 495),
            "confirm_float": ("detach_confirm_steps_target", 660.0),
            "extra": ("detach_extra_steps_target", 619),
            "hold": ("steps_hold", 659),
            "save_path": ("save_state_path", f"partial/{A1}.npz"),
            "save_path_none": ("save_state_path", None),
            "npz_sha_none": ("state_npz_sha256", None),
            "npz_sha_upper": ("state_npz_sha256", "AB" * 32),
            "npz_sha_short": ("state_npz_sha256", "ab" * 31),
            "n_se": ("n_se", 2554),
            "n_am": ("n_am", 15),
            "k_se": ("k_se", 7),
            "box": ("box_um", [20.0, 20.0, 17.0]),
            "d_se": ("d_se_um", 1.1),
            "target": ("target_gpa", 0.31),
            "damp_unload": ("damp_unload_zeta", 0.1),
            "mu_am_am": ("mu_am_am", 0.0),
            "e_se": ("e_se_gpa", 24.0),
            "rho_am_rel": ("rho_am_rel", 2.55),
        }
        for label, (path, val) in muts.items():
            arm = make_receipt(A1)
            _set_path(arm, path, val)
            res = w1e.check_w1e_arm("arm", arm, A1)
            self.assertTrue(res["tech_reasons"], f"role mutation {label!r} accepted")
        for path in ("label", "dens_gen", "arch", "beta_pos", "dt", "v_wall", "detach_confirm_steps_target",
                     "detach_extra_steps_target", "steps_hold", "save_state_path", "state_npz_sha256", "seed"):
            arm = make_receipt(A1)
            _del_path(arm, path)
            self.assertTrue(w1e.check_w1e_arm("arm", arm, A1)["tech_reasons"], f"missing {path} accepted")
        # the untouched arm is clean for every registered name
        for nm in REG:
            res = w1e.check_w1e_arm("arm", make_receipt(nm), nm)
            self.assertEqual(res["tech_reasons"], [], nm)
            self.assertEqual(res["mech_hold_reasons"], [], nm)
            self.assertEqual(res["trans_hold_reasons"], [], nm)
        self.assertTrue(w1e.check_w1e_arm("arm", make_receipt(A1), "w1d_m3_mu25_v0025_8c")["tech_reasons"])
        self.assertTrue(w1e.check_w1e_arm("arm", None, A1)["tech_reasons"])

    def test_nonfinite_and_missing_fields_fail_closed(self):
        muts = [
            ("phi_at_target", float("nan")), ("f_am_top_at_target", float("inf")), ("voxel_load.tau2_bulk_fv", float("nan")),
            ("voxel_load.tau2_bulk_fv", -1.0), ("t_hold_phys", None), ("ke_am_over_wext_target", float("nan")),
            ("p_bot_at_target_gpa", float("-inf")), ("voxel_load", None), ("mu_am_se", float("nan")),
            ("v_wall", float("inf")),
        ]
        for path, val in muts:
            arm = make_receipt(A1)
            _set_path(arm, path, val)
            self.assertTrue(w1e.check_w1e_arm("arm", arm, A1)["tech_reasons"], f"{path}={val!r} accepted")
        for path in ("phi_at_target", "f_am_top_at_target", "p_top_at_target_gpa", "t_hold_phys",
                     "voxel_load.se_percolating", "voxel_load.fv_converged", "pack_sha256", "trace"):
            arm = make_receipt(A1)
            _del_path(arm, path)
            self.assertTrue(w1e.check_w1e_arm("arm", arm, A1)["tech_reasons"], f"missing {path} accepted")


# ---------------------------------------------------------------------------
# D. EVAL_W1E_QS (arm 1 vs arm 2)
# ---------------------------------------------------------------------------
class TestW1EQuasistaticGate(unittest.TestCase):
    def test_go_and_ke_ratio(self):
        arms = default_arms()
        res = w1e.evaluate_w1e_quasistatic_gate(arms[A1], arms[A2])
        self.assertEqual(res["outcome_class"], GO, res["technical_error_reasons"] + res["scientific_hold_reasons"])
        self.assertTrue(res["m3_quasistatic_go"])
        self.assertEqual(res["mechanical_verdict"], GO)
        self.assertEqual(res["transport_verdict"], GO)
        self.assertEqual(res["speed_ratio"], 0.5)
        self.assertAlmostEqual(res["d_phi_abs"], 0.00079, places=6)
        self.assertAlmostEqual(res["rel_tau2"], abs(7.3202 - 7.40) / 7.40, places=5)
        self.assertAlmostEqual(res["ke_am_reduction_ratio"], 4.0, places=4)
        self.assertAlmostEqual(res["ke_am_velocity_exponent"], 2.0, places=3)
        self.assertFalse(res["non_inertial_sliding_mixed"])
        self.assertTrue(res["estimator_phi_fam_converged"])
        self.assertEqual(res["unload_recontact_hold_arms"], [])
        self.assertIs(res["three_dimensional_go"], False)
        self.assertEqual(res["arm_completion"]["arm_v"]["completion_class"], w1e.COMPLETION_PASS)

    def test_vhalf_recontact_only_judged_on_load_side(self):
        """Rule (나): the recontact-only half-speed arm keeps the gate; only its unload side is held."""
        arms = default_arms()
        clean = w1e.evaluate_w1e_quasistatic_gate(arms[A1], arms[A2])
        a2r = make_receipt(A2, recontact=True, phi=0.73000, f_am=0.7700, tau2=7.40, ke_am=0.0010)
        res = w1e.evaluate_w1e_quasistatic_gate(arms[A1], a2r)
        self.assertEqual(res["outcome_class"], GO, res["technical_error_reasons"] + res["scientific_hold_reasons"])
        self.assertEqual(res["mechanical_verdict"], GO)
        self.assertEqual(res["unload_recontact_hold_arms"], [A2])
        self.assertEqual(res["arm_completion"]["arm_vhalf"]["completion_class"], w1e.COMPLETION_RECONTACT_ONLY)
        self.assertEqual(res["unload_side"]["arm_vhalf"]["unload_side_status"], w1e.UNLOAD_RECONTACT_HOLD)
        self.assertTrue(res["unload_side"]["arm_vhalf"]["unload_recontact_flag"])
        self.assertEqual(res["unload_side"]["arm_v"]["unload_side_status"], w1e.UNLOAD_SIDE_REPORT_ONLY)
        held = res["unload_side"]["arm_vhalf"]["held_observables"]
        for k in ("springback_pct", "phi_after_unload_bed", "z_bed_unload_um", "voxel_unload.se_percolating",
                  "voxel_unload.tau2_bulk_fv"):
            self.assertIn(k, held)
        for k in ("d_phi_abs", "d_fam_abs", "rel_tau2", "speed_ratio", "ke_am_reduction_ratio", "pressure_parity"):
            self.assertEqual(res[k], clean[k], k)
        self.assertFalse(any("recontact" in r for r in res["mechanical_hold_reasons"]))
        self.assertFalse(any("recontact" in r for r in res["technical_error_reasons"]))
        summ = res["recontact_summaries"]["arm_vhalf"]
        self.assertIs(summ["report_only"], True)
        self.assertEqual(summ["post_first_detach_rows_above_thr"], 3)

    def test_exact_threshold_edges_strict_lt(self):
        cases = [
            (dict(phi=0.70), dict(phi=0.71), "mech", "d_phi=0.01000>=0.01"),
            (dict(phi=0.70), dict(phi=0.70999), None, None),
            (dict(f_am=0.75), dict(f_am=0.80), "mech", "d_fam=0.05000>=0.05"),
            (dict(f_am=0.75), dict(f_am=0.79999), None, None),
            (dict(tau2=21.0), dict(tau2=20.0), "trans", "rel_tau2=0.05000>=0.05"),
            (dict(tau2=20.99), dict(tau2=20.0), None, None),
        ]
        for kv, kvh, side, reason in cases:
            a1 = make_receipt(A1, ke_am=0.004, **kv)
            a2 = make_receipt(A2, ke_am=0.001, **kvh)
            res = w1e.evaluate_w1e_quasistatic_gate(a1, a2)
            self.assertEqual(res["technical_error_reasons"], [], (kv, kvh))
            if side is None:
                self.assertEqual(res["outcome_class"], GO, (kv, kvh, res["scientific_hold_reasons"]))
            else:
                self.assertEqual(res["outcome_class"], HOLD, (kv, kvh))
                key = "mechanical_hold_reasons" if side == "mech" else "transport_hold_reasons"
                self.assertIn(reason, res[key])
                self.assertEqual(res["mechanical_verdict" if side == "mech" else "transport_verdict"], HOLD)
                self.assertEqual(res["transport_verdict" if side == "mech" else "mechanical_verdict"], GO)

    def test_pressure_parity_and_ke_edges(self):
        a1 = make_receipt(A1, p_top=0.30, ke_am=0.004)
        a2 = make_receipt(A2, p_top=0.33, ke_am=0.001)
        res = w1e.evaluate_w1e_quasistatic_gate(a1, a2)
        self.assertEqual(res["outcome_class"], HOLD)
        self.assertTrue(any(r.startswith("achieved_pressure_top_mismatch") for r in res["mechanical_hold_reasons"]))
        a2 = make_receipt(A2, p_top=0.32999, ke_am=0.001)
        self.assertEqual(w1e.evaluate_w1e_quasistatic_gate(a1, a2)["outcome_class"], GO)
        res = w1e.evaluate_w1e_quasistatic_gate(make_receipt(A1, ke_am=0.01), make_receipt(A2, ke_am=0.001))
        self.assertEqual(res["mechanical_verdict"], HOLD)
        res = w1e.evaluate_w1e_quasistatic_gate(make_receipt(A1, ke_am=0.00999), make_receipt(A2, ke_am=0.001))
        self.assertEqual(res["outcome_class"], GO)
        res = w1e.evaluate_w1e_quasistatic_gate(make_receipt(A1, ke_am=0.0028), make_receipt(A2, ke_am=0.0014))
        self.assertTrue(res["non_inertial_sliding_mixed"])

    def test_swapped_and_report_only_arms_rejected(self):
        arms = default_arms()
        for v, vh in ((arms[A2], arms[A1]), (arms[A8], arms[A2]), (arms[A7], arms[A2]), (arms[A1], arms[A8]),
                      (arms[A1], arms[A1]), (None, arms[A2]), (arms[A1], "x")):
            res = w1e.evaluate_w1e_quasistatic_gate(v, vh)
            self.assertEqual(res["outcome_class"], TECH)
            self.assertFalse(res["m3_quasistatic_go"])

    def test_context_tech_reasons_force_tech_error(self):
        arms = default_arms()
        res = w1e.evaluate_w1e_quasistatic_gate(arms[A1], arms[A2], context_tech_reasons=["plan_contract:x"])
        self.assertEqual(res["outcome_class"], TECH)
        self.assertIn("plan_contract:x", res["technical_error_reasons"])


# ---------------------------------------------------------------------------
# E. EVAL_W1E_GRID_SHIFT (8c -> 10c refinement · 8c 0.5 dx shift · 6c report-only)
# ---------------------------------------------------------------------------
class TestW1EGridShiftGate(unittest.TestCase):
    def test_go(self):
        arms = default_arms()
        res = w1e.evaluate_w1e_grid_shift(arms[A1], arms[A3], arms[A4])
        self.assertEqual(res["outcome_class"], GO, res["technical_error_reasons"] + res["scientific_hold_reasons"])
        self.assertTrue(res["grid_shift_gate_go"])
        self.assertAlmostEqual(res["grid_d_phi_abs"], 0.00279, places=6)
        self.assertAlmostEqual(res["grid_rel_tau2"], abs(7.3202 - 7.0) / 7.0, places=5)
        self.assertAlmostEqual(res["shift_rel_tau2"], abs(7.3202 - 7.2) / 7.3202, places=5)
        self.assertAlmostEqual(res["dx_um_used"], 0.125, places=12)
        self.assertAlmostEqual(res["shift_dh_over_dx8"], 0.4, places=9)
        self.assertFalse(res["classified_as_8c_height_quantization_hold"])
        self.assertEqual(res["report_only_three_level"]["status"], "MISSING")
        self.assertIs(res["three_dimensional_go"], False)

    def test_refinement_edges_strict_lt(self):
        cases = [
            (dict(phi=0.72), dict(phi=0.73), dict(phi=0.72), "mech", "grid_d_phi=0.01000>=0.01"),
            (dict(phi=0.72), dict(phi=0.72999), dict(phi=0.72), None, None),
            (dict(f_am=0.76), dict(f_am=0.81), dict(f_am=0.76), "mech", "grid_d_fam=0.05000>=0.05"),
            (dict(f_am=0.76), dict(f_am=0.80999), dict(f_am=0.76), None, None),
            (dict(tau2=22.0), dict(tau2=20.0), dict(tau2=22.0), "trans", "grid_rel_tau2=0.10000>=0.10"),
            (dict(tau2=21.99), dict(tau2=20.0), dict(tau2=21.99), None, None),
        ]
        self._run_cases(cases)

    def test_shift_edges_strict_lt(self):
        cases = [
            (dict(phi=0.72), dict(phi=0.72), dict(phi=0.725), "mech", "shift_d_phi=0.00500>=0.005"),
            (dict(phi=0.72), dict(phi=0.72), dict(phi=0.72499), None, None),
            (dict(f_am=0.76), dict(f_am=0.76), dict(f_am=0.79), "mech", "shift_d_fam=0.03000>=0.03"),
            (dict(f_am=0.76), dict(f_am=0.76), dict(f_am=0.78999), None, None),
            (dict(tau2=20.0), dict(tau2=20.0), dict(tau2=21.0), "trans", "shift_rel_tau2=0.05000>=0.05"),
            (dict(tau2=20.0), dict(tau2=20.0), dict(tau2=20.99), None, None),
        ]
        self._run_cases(cases)

    def _run_cases(self, cases):
        for kb, kr, ks, side, reason in cases:
            b = make_receipt(A1, **kb)
            r = make_receipt(A3, **kr)
            s = make_receipt(A4, h_um="10.84", **ks)
            res = w1e.evaluate_w1e_grid_shift(b, r, s)
            self.assertEqual(res["technical_error_reasons"], [], (kb, kr, ks))
            if side is None:
                self.assertEqual(res["outcome_class"], GO, (kb, kr, ks, res["scientific_hold_reasons"]))
            else:
                self.assertEqual(res["outcome_class"], HOLD, (kb, kr, ks))
                key = "mechanical_hold_reasons" if side == "mech" else "transport_hold_reasons"
                self.assertIn(reason, res[key])

    def test_8c_height_quantization_label_uses_base_dx(self):
        """§2-3: label when shift_d_phi >= 0.005 and 0.35 <= |dh/dx8| <= 0.65, dx8 = base d_se/cells (0.125 um).
        dh = 0.05 um gives 0.40 with dx8 but 0.30 with the Wave 1D hard-coded 1/6; dh = 0.09 um gives 0.72
        with dx8 but 0.54 with 1/6 — both discriminate a hard-coded 6c dx."""
        b = make_receipt(A1, phi=0.72)
        r = make_receipt(A3, phi=0.72)
        cases = [
            ("0.05", 0.725, True, 0.4), ("0.09", 0.725, False, 0.72), ("0.04375", 0.725, True, 0.35),
            ("0.08125", 0.725, True, 0.65), ("0.0437375", 0.725, False, 0.3499), ("0.0812625", 0.725, False, 0.6501),
            ("-0.05", 0.725, True, -0.4), ("0.05", 0.724, False, 0.4), ("0.0", 0.725, False, 0.0),
        ]
        for dh, phi_s, expect, ratio in cases:
            h_sh = str(Decimal("10.79") + Decimal(dh))
            s = make_receipt(A4, phi=phi_s, h_um=h_sh)
            res = w1e.evaluate_w1e_grid_shift(b, r, s)
            self.assertEqual(res["technical_error_reasons"], [], dh)
            self.assertAlmostEqual(res["shift_dh_over_dx8"], ratio, places=9, msg=dh)
            self.assertIs(res["classified_as_8c_height_quantization_hold"], expect, (dh, phi_s))
            self.assertAlmostEqual(res["dx_um_used"], 0.125, places=12)
            if phi_s == 0.725:
                self.assertEqual(res["mechanical_verdict"], HOLD)  # the label never turns a failed gate into a pass

    def test_dz_after_load_diagnostic(self):
        b = make_receipt(A1)
        s = make_receipt(A4, h_um="10.84")
        res = w1e.evaluate_w1e_grid_shift(b, make_receipt(A3), s)
        exp = (Decimal(str(s["z_after_load_box"])) - Decimal(str(b["z_after_load_box"]))) * Decimal("20") / Decimal("0.125")
        self.assertAlmostEqual(res["shift_dz_after_load_over_dx8"], float(exp), places=9)

    def test_three_level_report_only(self):
        arms = default_arms()
        res = w1e.evaluate_w1e_grid_shift(arms[A1], arms[A3], arms[A4], coarse_6c=arms[A7])
        blk = res["report_only_three_level"]
        self.assertEqual(blk["status"], "OK", blk.get("unavailable_reasons"))
        self.assertIs(blk["report_only"], True)
        self.assertIs(blk["used_in_gate"], False)
        inc = blk["increments"]
        self.assertAlmostEqual(inc["phi_at_target"]["d_6_8"], 0.72921 - 0.716, places=6)
        self.assertAlmostEqual(inc["phi_at_target"]["d_8_10"], 0.732 - 0.72921, places=6)
        self.assertAlmostEqual(inc["phi_at_target"]["ratio_R"], (0.72921 - 0.716) / (0.732 - 0.72921), places=3)
        self.assertAlmostEqual(inc["f_am_top_at_target"]["ratio_R"], (0.7679 - 0.674) / (0.775 - 0.7679), places=3)
        self.assertAlmostEqual(inc["tau2_bulk_fv"]["d_6_8"], 7.3202 - 10.08, places=5)
        self.assertAlmostEqual(inc["tau2_bulk_fv"]["ratio_R"], abs(7.3202 - 10.08) / abs(7.0 - 7.3202), places=3)
        self.assertAlmostEqual(blk["reference_R"]["first_order"], 40.0 / 24.0, places=4)
        self.assertAlmostEqual(blk["reference_R"]["second_order"], (1 / 36 - 1 / 64) / (1 / 64 - 1 / 100), places=4)
        self.assertAlmostEqual(blk["rel_tau2_6_8"], abs(10.08 - 7.3202) / 7.3202, places=5)
        self.assertAlmostEqual(blk["rel_tau2_8_10"], abs(7.3202 - 7.0) / 7.0, places=5)
        # zero fine-level increment -> no ratio
        a3 = make_receipt(A3, phi=0.72921, f_am=0.775, tau2=7.0)
        blk = w1e.evaluate_w1e_grid_shift(arms[A1], a3, arms[A4], coarse_6c=arms[A7])["report_only_three_level"]
        self.assertIsNone(blk["increments"]["phi_at_target"]["ratio_R"])

    def test_report_only_6c_never_changes_gate(self):
        arms = default_arms()
        broken = []
        b = copy.deepcopy(arms[A7]); b["label"] = "x"; broken.append(b)
        b = copy.deepcopy(arms[A7]); b["status"] = "AM_3WAY_INCOMPLETE"; b["verdict"]["u4_real_load_verified"] = False; broken.append(b)
        b = copy.deepcopy(arms[A7]); b["voxel_load"].update(se_percolating=False, tau2_bulk_fv=None); broken.append(b)
        b = copy.deepcopy(arms[A7]); b["phi_at_target"] = float("nan"); broken.append(b)
        broken += [arms[A8], arms[A1], make_receipt(A7, recontact=True), None, "junk"]
        for s_kw in (dict(), dict(phi=0.725), dict(tau2=9.0)):
            s = make_receipt(A4, h_um="10.84", **{**dict(phi=0.73, f_am=0.77, tau2=7.2), **s_kw})
            ref = _gate_core(w1e.evaluate_w1e_grid_shift(arms[A1], arms[A3], s))
            for c6 in [arms[A7]] + broken:
                got = w1e.evaluate_w1e_grid_shift(arms[A1], arms[A3], s, coarse_6c=c6)
                self.assertEqual(_gate_core(got), ref, f"report-only 6c changed the gate: {type(c6)}")
                self.assertIs(got["report_only_three_level"]["used_in_gate"], False)
        blk = w1e.evaluate_w1e_grid_shift(arms[A1], arms[A3], arms[A4], coarse_6c=broken[0])["report_only_three_level"]
        self.assertEqual(blk["status"], "UNAVAILABLE")
        self.assertIsNone(blk["increments"])
        blk = w1e.evaluate_w1e_grid_shift(arms[A1], arms[A3], arms[A4], coarse_6c=broken[2])["report_only_three_level"]
        self.assertEqual(blk["status"], "OK")
        self.assertIsNone(blk["increments"]["tau2_bulk_fv"]["ratio_R"])
        self.assertIn("coarse_6c_se_not_percolating", blk["arm_6c_transport_hold_reasons"])

    def test_three_level_pack_mismatch_unavailable(self):
        arms = default_arms()
        c6 = make_receipt(A7, pack_sha256=f"{202:064x}", **default_arms_kw(A7))
        res = w1e.evaluate_w1e_grid_shift(arms[A1], arms[A3], arms[A4], coarse_6c=c6)
        blk = res["report_only_three_level"]
        self.assertEqual(blk["status"], "UNAVAILABLE")
        self.assertIn("pack_sha256_mismatch_6c_vs_8c", blk["unavailable_reasons"])
        self.assertIsNone(blk["increments"])
        self.assertEqual(_gate_core(res), _gate_core(w1e.evaluate_w1e_grid_shift(arms[A1], arms[A3], arms[A4])))

    def test_three_level_unavailable_when_8c_or_10c_broken(self):
        arms = default_arms()
        bad10 = copy.deepcopy(arms[A3])
        bad10["label"] = "x"
        for b, r in ((arms[A1], None), (None, arms[A3]), (arms[A1], bad10), (arms[A1], "junk")):
            res = w1e.evaluate_w1e_grid_shift(b, r, arms[A4], coarse_6c=arms[A7])
            self.assertEqual(res["outcome_class"], TECH)
            self.assertEqual(res["report_only_three_level"]["status"], "UNAVAILABLE")
            self.assertIsNone(res["report_only_three_level"]["increments"])

    def test_refined_or_shifted_recontact_only_judged_on_load_side(self):
        arms = default_arms()
        for nm, tag in ((A3, "refined"), (A4, "shifted"), (A1, "base")):
            kw = dict(default_arms_kw(nm), recontact=True)
            rec = make_receipt(nm, **kw)
            trio = dict(base=arms[A1], refined=arms[A3], shifted=arms[A4])
            trio[tag] = rec
            res = w1e.evaluate_w1e_grid_shift(trio["base"], trio["refined"], trio["shifted"])
            self.assertEqual(res["outcome_class"], GO, (nm, res["technical_error_reasons"]))
            self.assertEqual(res["unload_recontact_hold_arms"], [nm])
            self.assertEqual(res["unload_side"][tag]["unload_side_status"], w1e.UNLOAD_RECONTACT_HOLD)

    def test_role_swaps_and_geometry_fields_fail_closed(self):
        arms = default_arms()
        for trio in ((arms[A1], arms[A7], arms[A4]), (arms[A3], arms[A1], arms[A4]), (arms[A1], arms[A3], arms[A1]),
                     (arms[A8], arms[A3], arms[A4]), (arms[A1], None, arms[A4])):
            self.assertEqual(w1e.evaluate_w1e_grid_shift(*trio)["outcome_class"], TECH)
        for nm, path, val in ((A4, "z_after_load_box", float("nan")), (A1, "z_floor_box", None),
                              (A4, "z_floor_box", float("inf")), (A1, "z_after_load_box", "0.56")):
            t = dict(base=copy.deepcopy(arms[A1]), refined=arms[A3], shifted=copy.deepcopy(arms[A4]))
            arm = t["base"] if nm == A1 else t["shifted"]
            _set_path(arm, path, val)
            res = w1e.evaluate_w1e_grid_shift(t["base"], t["refined"], t["shifted"])
            self.assertEqual(res["outcome_class"], TECH, (nm, path, val))
            self.assertIsNone(res["shift_dh_over_dx8"])
        b = copy.deepcopy(arms[A4])
        b["pack_sha256"] = f"{202:064x}"
        self.assertEqual(w1e.evaluate_w1e_grid_shift(arms[A1], arms[A3], b)["outcome_class"], TECH)


def default_arms_kw(name: str) -> dict:
    return {
        A1: dict(ke_am=0.0040),
        A2: dict(phi=0.73000, f_am=0.7700, tau2=7.40, ke_am=0.0010),
        A3: dict(phi=0.73200, f_am=0.7750, tau2=7.00),
        A4: dict(phi=0.73000, f_am=0.7700, tau2=7.20, h_um="10.84"),
        A5: dict(phi=0.73100, f_am=0.7600, tau2=6.90, ke_am=0.0042),
        A6: dict(phi=0.72700, f_am=0.7720, tau2=7.70, ke_am=0.0039),
        A7: dict(phi=0.71600, f_am=0.6740, tau2=10.08),
        A8: dict(phi=0.72000, f_am=0.7000, tau2=8.00),
    }[name]


# ---------------------------------------------------------------------------
# F. EVAL_W1E_SEEDS (arms 1, 5, 6)
# ---------------------------------------------------------------------------
class TestW1ESeeds(unittest.TestCase):
    def test_go_summary_log_stats(self):
        a1 = make_receipt(A1, tau2=37.25)
        a5 = make_receipt(A5, tau2=18.22)
        a6 = make_receipt(A6, tau2=140.94)
        ms = w1e.evaluate_w1e_multiseed_summary([a1, a5, a6])
        self.assertEqual(ms["outcome_class"], GO, ms["technical_error_reasons"] + ms["scientific_hold_reasons"])
        self.assertTrue(ms["m3_multiseed_valid"])
        tlog = ms["summary"]["tau2_bulk_fv_log_stats"]
        lns = [math.log(37.25), math.log(18.22), math.log(140.94)]
        self.assertAlmostEqual(tlog["geom_mean"], math.exp(sum(lns) / 3.0), places=3)
        self.assertAlmostEqual(tlog["ln_std"], float(np.std(lns, ddof=1)), places=3)
        self.assertAlmostEqual(tlog["max_over_min"], 140.94 / 18.22, places=3)
        self.assertEqual(ms["summary"]["seeds"], [101, 202, 303])
        self.assertEqual(ms["summary"]["springback_pct_unload_side_status"], w1e.UNLOAD_SIDE_REPORT_ONLY)
        self.assertIsNotNone(ms["summary"]["springback_pct"])
        ms2 = w1e.evaluate_w1e_multiseed_summary([a6, a1, a5])
        self.assertEqual(ms2["outcome_class"], GO)
        self.assertEqual(ms2["summary"]["tau2_bulk_fv_log_stats"], tlog)

    def test_seed_set_failures(self):
        arms = default_arms()
        dup_pack = copy.deepcopy(arms[A6])
        dup_pack["pack_sha256"] = arms[A5]["pack_sha256"]
        seed_float = copy.deepcopy(arms[A5])
        seed_float["seed"] = 202.0
        for lst in ([arms[A1], arms[A5]], [arms[A1], arms[A5], arms[A6], arms[A1]], [arms[A1], arms[A5], arms[A5]],
                    [arms[A1], seed_float, arms[A6]], [arms[A1], arms[A5], dup_pack], [arms[A1], arms[A5], arms[A7]],
                    [arms[A8], arms[A5], arms[A6]], [arms[A1], arms[A5], None], "x", None):
            ms = w1e.evaluate_w1e_multiseed_summary(lst)
            self.assertEqual(ms["outcome_class"], TECH, repr(lst)[:80])
            self.assertFalse(ms["m3_multiseed_valid"])
        ms = w1e.evaluate_w1e_multiseed_summary([arms[A1], arms[A5], arms[A5]])
        self.assertIn("seed_arm_2_duplicate_seed:202", ms["technical_error_reasons"])
        ms = w1e.evaluate_w1e_multiseed_summary([arms[A1], arms[A5], dup_pack])
        self.assertIn("duplicate_pack_sha256_count:2", ms["technical_error_reasons"])

    def test_pairwise_parity_hold(self):
        arms = default_arms()
        a6 = make_receipt(A6, p_top=0.335)  # |0.335 - 0.30125| / 0.30 = 0.1125 >= 0.10
        ms = w1e.evaluate_w1e_multiseed_summary([arms[A1], arms[A5], a6])
        self.assertEqual(ms["outcome_class"], HOLD)
        self.assertTrue(any("achieved_pressure_top_mismatch" in r for r in ms["mechanical_hold_reasons"]))
        self.assertIsNone(ms["summary"])
        self.assertIsNotNone(ms["diagnostic_summary_if_hold"])

    def test_recontact_seed_arm_springback_held(self):
        arms = default_arms()
        a5 = make_receipt(A5, recontact=True, **default_arms_kw(A5))
        ms = w1e.evaluate_w1e_multiseed_summary([arms[A1], a5, arms[A6]])
        self.assertEqual(ms["outcome_class"], GO, ms["technical_error_reasons"])
        self.assertEqual(ms["unload_recontact_hold_arms"], [A5])
        self.assertIsNone(ms["summary"]["springback_pct"])
        self.assertEqual(ms["summary"]["springback_pct_unload_side_status"], w1e.UNLOAD_RECONTACT_HOLD)
        self.assertEqual(ms["summary"]["springback_pct_held_arms"], [A5])
        clean = w1e.evaluate_w1e_multiseed_summary([arms[A1], arms[A5], arms[A6]])
        for k in ("phi_at_target", "f_am_top_at_target", "tau2_bulk_fv", "tau2_bulk_fv_log_stats"):
            self.assertEqual(ms["summary"][k], clean["summary"][k], k)


# ---------------------------------------------------------------------------
# G. Report-only arm 8 (mu=0 vs mu=0.25)
# ---------------------------------------------------------------------------
class TestW1EMu00Report(unittest.TestCase):
    def test_mu00_report_differences(self):
        arms = default_arms()
        rep = w1e.report_w1e_mu00_vs_mu25(arms[A8], arms[A1])
        self.assertEqual(rep["status"], "OK", rep.get("unavailable_reasons"))
        self.assertIs(rep["report_only"], True)
        self.assertIs(rep["used_in_gate"], False)
        for k in ("outcome_class", "mechanical_verdict", "transport_verdict"):
            self.assertNotIn(k, rep)
        d = rep["differences"]
        self.assertAlmostEqual(d["d_phi"], 0.72 - 0.72921, places=6)
        self.assertAlmostEqual(d["d_fam"], 0.70 - 0.7679, places=6)
        self.assertAlmostEqual(d["d_tau2"], 8.0 - 7.3202, places=6)
        self.assertAlmostEqual(d["rel_tau2_vs_mu25"], abs(8.0 - 7.3202) / 7.3202, places=5)
        rep = w1e.report_w1e_mu00_vs_mu25(make_receipt(A8, recontact=True, **default_arms_kw(A8)), arms[A1])
        self.assertEqual(rep["status"], "OK")
        self.assertEqual(rep["unload_side"]["mu00"]["unload_side_status"], w1e.UNLOAD_RECONTACT_HOLD)

    def test_mu00_report_unavailable_or_missing(self):
        arms = default_arms()
        b = copy.deepcopy(arms[A8]); b["mu_am_se"] = 0.25
        self.assertEqual(w1e.report_w1e_mu00_vs_mu25(b, arms[A1])["status"], "UNAVAILABLE")
        self.assertIsNone(w1e.report_w1e_mu00_vs_mu25(b, arms[A1])["differences"])
        self.assertEqual(w1e.report_w1e_mu00_vs_mu25(arms[A1], arms[A1])["status"], "UNAVAILABLE")
        self.assertEqual(w1e.report_w1e_mu00_vs_mu25(None, arms[A1])["status"], "MISSING")
        self.assertEqual(w1e.report_w1e_mu00_vs_mu25(arms[A8], None)["status"], "UNAVAILABLE")
        self.assertEqual(w1e.report_w1e_mu00_vs_mu25(arms[A8], arms[A1], context_tech_reasons=["x"])["status"], "UNAVAILABLE")

    def test_mu00_pack_mismatch_unavailable(self):
        arms = default_arms()
        a8 = make_receipt(A8, pack_sha256=f"{303:064x}", **default_arms_kw(A8))
        rep = w1e.report_w1e_mu00_vs_mu25(a8, arms[A1])
        self.assertEqual(rep["status"], "UNAVAILABLE")
        self.assertIn("pack_sha256_mismatch_mu00_vs_mu25", rep["unavailable_reasons"])
        self.assertIsNone(rep["differences"])

    def test_mu00_arm_cannot_enter_a_gate(self):
        arms = default_arms()
        self.assertEqual(w1e.evaluate_w1e_quasistatic_gate(arms[A8], arms[A2])["outcome_class"], TECH)
        self.assertEqual(w1e.evaluate_w1e_grid_shift(arms[A8], arms[A3], arms[A4])["outcome_class"], TECH)
        self.assertEqual(w1e.evaluate_w1e_multiseed_summary([arms[A8], arms[A5], arms[A6]])["outcome_class"], TECH)


# ---------------------------------------------------------------------------
# H. Report-only recontact trace summary (§5-3)
# ---------------------------------------------------------------------------
class TestW1ERecontactSummary(unittest.TestCase):
    @staticmethod
    def _section_1_3_arm():
        """8c arm shaped like the §1-3 mu25_v00125 row: first detach 313,790, final 318,745 (trace global
        steps), 13 sampled rows above 1e-4 GPa from 313,970 to 317,570 (max 0.00014), recorded 0.000101."""
        arm = make_receipt(A2, recontact=True, steps_load=211780, detach_local=106305)
        u0 = 211780 + arm["steps_hold"]
        dt = arm["dt"]
        s1, s2 = 313790, 318745
        assert s2 - u0 == 106305
        rows = [(s1, "unload_detach", 9e-05, 0.0001), (s2, "unload_detach", 9e-05, 0.0001)]
        ps = [0.00011, 0.00012, 0.00013, 0.00014, 0.00012, 0.00011, 0.00013, 0.00012, 0.00011, 0.00012,
              0.00011, 0.00011, 0.00011]
        for k, p in enumerate(ps):
            rows.append((s1 + 180 + 300 * k, "unload", p, p))
        rows.append((s1 + 3900, "unload", 0.0001, 0.0001))      # exactly the threshold: not above
        rows.append((s1 + 4200, "unload", 9e-05, 9e-05))
        rows.append((s2 + arm["detach_extra_steps_target"], "unload", 8e-05, 8e-05))
        head = [r for r in arm["trace"] if r["phase"] in ("load", "load_target")]
        tr = list(head)
        tr.append(dict(phase="unload", step=u0 + 20, t_phys=round((u0 + 20) * dt, 6), z_lid_um=10.93,
                       p_top_gpa=0.249, p_top_max_sub_gpa=0.258, p_bot_gpa=0.301, ke_am=4.9e-06, ke_se=1.8e-06))
        for g, ph, pm, px in sorted(rows):
            tr.append(dict(phase=ph, step=g, t_phys=round(g * dt, 6), z_lid_um=14.4, p_top_gpa=pm,
                           p_top_max_sub_gpa=px, p_bot_gpa=0.00195, ke_am=1.6e-06, ke_se=9e-07))
        arm["trace"] = tr
        arm["max_recontact_substep_gpa"] = 0.000101
        arm["p_top_unload_end_gpa"] = 7.9e-05
        arm["p_bot_unload_end_gpa"] = 0.00181
        return arm

    def test_summary_reproduces_section_1_3_pattern(self):
        arm = self._section_1_3_arm()
        s = w1e.recontact_trace_summary(arm)
        self.assertEqual(s["summary_status"], "OK", s["notes"])
        self.assertIs(s["report_only"], True)
        self.assertIs(s["used_in_judgment"], False)
        self.assertEqual(s["first_detach_step"], 313790)
        self.assertEqual(s["final_detach_step"], 318745)
        self.assertEqual(s["detach_confirm_steps_target"], 660)
        self.assertEqual(s["recontact_interval_upper_bound_substeps"], 4955 - 660)
        self.assertEqual(s["post_first_detach_rows_above_thr"], 13)
        self.assertEqual(s["max_sampled_p_peak_after_first_detach_gpa"], 0.00014)
        self.assertEqual(s["recorded_detection_p_peak_gpa"], 0.000101)
        self.assertEqual(s["p_top_unload_end_gpa"], 7.9e-05)
        self.assertEqual(s["p_bot_unload_end_gpa"], 0.00181)
        self.assertEqual(s["trace_stride_substeps"], 300)
        self.assertEqual(s["trace_value_rounding_decimals"], 5)
        self.assertEqual(s["detach_threshold_gpa"], 1e-4)
        self.assertEqual(s["trace_detach_rows"], 2)
        self.assertIs(s["trace_consistent_with_receipt"], True)
        c = w1e.classify_arm_completion("arm", arm)
        self.assertEqual(c["completion_class"], w1e.COMPLETION_RECONTACT_ONLY)

    def test_summary_threshold_strict_and_uses_p_peak(self):
        arm = self._section_1_3_arm()
        rows = [r for r in arm["trace"] if r.get("phase") == "unload" and r["p_top_gpa"] == 9e-05]
        rows[0]["p_top_max_sub_gpa"] = 0.00015    # frame mean below, substep max above -> counted (p_peak)
        s = w1e.recontact_trace_summary(arm)
        self.assertEqual(s["post_first_detach_rows_above_thr"], 14)
        self.assertEqual(s["max_sampled_p_peak_after_first_detach_gpa"], 0.00015)
        arm = make_receipt(A2, recontact=True)
        for r in arm["trace"]:
            if r.get("phase") == "unload" and r["p_top_gpa"] > 1e-4 and r["p_top_gpa"] < 0.01:
                r["p_top_gpa"] = r["p_top_max_sub_gpa"] = 0.0001
        s = w1e.recontact_trace_summary(arm)
        self.assertEqual(s["post_first_detach_rows_above_thr"], 0)
        self.assertIsNone(s["max_sampled_p_peak_after_first_detach_gpa"])

    def test_summary_for_pass_arm_and_missing_trace(self):
        s = w1e.recontact_trace_summary(make_receipt(A1))
        self.assertEqual(s["summary_status"], "OK")
        self.assertEqual(s["first_detach_step"], s["final_detach_step"])
        self.assertIsNone(s["recontact_interval_upper_bound_substeps"])
        self.assertEqual(s["post_first_detach_rows_above_thr"], 0)
        self.assertEqual(s["recorded_detection_p_peak_gpa"], 0.0)
        arm = make_receipt(A2, recontact=True)
        del arm["trace"]
        s = w1e.recontact_trace_summary(arm)
        self.assertEqual(s["summary_status"], "NO_TRACE")
        self.assertIsNone(s["first_detach_step"])
        self.assertEqual(w1e.classify_arm_completion("arm", arm)["completion_class"], w1e.COMPLETION_RECONTACT_ONLY)

    def test_trace_problems_are_report_only(self):
        arms = default_arms()
        base = w1e.evaluate_w1e_quasistatic_gate(arms[A1], make_receipt(A2, recontact=True, **default_arms_kw(A2)))
        variants = []
        a = make_receipt(A2, recontact=True, **default_arms_kw(A2))   # first detach row dropped
        first = next(i for i, r in enumerate(a["trace"]) if r.get("phase") == "unload_detach")
        del a["trace"][first]
        variants.append((a, "OK", False))
        a = make_receipt(A2, recontact=True, **default_arms_kw(A2))   # malformed unload row
        next(r for r in a["trace"] if r.get("phase") == "unload")["p_top_max_sub_gpa"] = "x"
        variants.append((a, "MALFORMED_TRACE", None))
        a = make_receipt(A2, recontact=True, **default_arms_kw(A2))   # no detach row at all
        a["trace"] = [r for r in a["trace"] if r.get("phase") != "unload_detach"]
        variants.append((a, "NO_DETACH_ROW", False))
        a = make_receipt(A2, recontact=True, **default_arms_kw(A2))   # final detach != receipt detach_step
        a["detach_step"] = a["detach_step"] + 20
        variants.append((a, "OK", False))
        for arm, status, consistent in variants:
            s = w1e.recontact_trace_summary(arm)
            self.assertEqual(s["summary_status"], status)
            if consistent is not None:
                self.assertIs(s["trace_consistent_with_receipt"], consistent)
            res = w1e.evaluate_w1e_quasistatic_gate(arms[A1], arm)
            self.assertEqual(res["outcome_class"], base["outcome_class"])
            self.assertEqual(res["technical_error_reasons"], base["technical_error_reasons"])
            self.assertEqual(res["scientific_hold_reasons"], base["scientific_hold_reasons"])


# ---------------------------------------------------------------------------
# I. Bundle (all arms) + CLI
# ---------------------------------------------------------------------------
class TestW1EBundle(unittest.TestCase):
    def setUp(self):
        self.plan = _load_plan()

    def _items(self, arms):
        return [(nm, rec) for nm, rec in arms.items()]

    def test_full_bundle(self):
        arms = default_arms()
        out = w1e.evaluate_w1e_bundle(self._items(arms), self.plan)
        self.assertEqual(out["label"], LABEL)
        self.assertIs(out["three_dimensional_go"], False)
        self.assertIs(out["auto_rerun_on_recontact"], False)
        self.assertEqual(out["plan_check"]["problems"], [])
        self.assertEqual(out["arm_set"]["missing"], [])
        self.assertEqual(out["arm_set"]["extra"], [])
        self.assertEqual(out["arm_set"]["duplicate"], [])
        self.assertEqual(out["quasistatic_verdict"]["outcome_class"], GO)
        self.assertEqual(out["grid_shift_verdict"]["outcome_class"], GO)
        self.assertEqual(out["multiseed_summary"]["outcome_class"], GO)
        self.assertEqual(out["grid_shift_verdict"]["report_only_three_level"]["status"], "OK")
        self.assertEqual(out["report_only_mu00_vs_mu25"]["status"], "OK")
        self.assertEqual(set(out["arm_records"]), set(REG))
        direct = w1e.evaluate_w1e_quasistatic_gate(arms[A1], arms[A2])
        self.assertEqual(out["quasistatic_verdict"], direct)

    def test_bundle_with_recontact_arm(self):
        arms = default_arms()
        arms[A2] = make_receipt(A2, recontact=True, **default_arms_kw(A2))
        out = w1e.evaluate_w1e_bundle(self._items(arms), self.plan)
        self.assertEqual(out["quasistatic_verdict"]["outcome_class"], GO)
        self.assertEqual(out["arm_records"][A2]["completion_class"], w1e.COMPLETION_RECONTACT_ONLY)
        self.assertEqual(out["arm_records"][A2]["unload_side_status"], w1e.UNLOAD_RECONTACT_HOLD)
        self.assertEqual(out["arm_records"][A1]["unload_side_status"], w1e.UNLOAD_SIDE_REPORT_ONLY)

    def test_missing_arms(self):
        arms = default_arms()
        out = w1e.evaluate_w1e_bundle([(n, r) for n, r in arms.items() if n != A2], self.plan)
        self.assertEqual(out["arm_set"]["missing"], [A2])
        self.assertEqual(out["arm_records"][A2]["presence"], "MISSING")
        self.assertEqual(out["quasistatic_verdict"]["outcome_class"], TECH)
        self.assertIn(f"missing_arm:{A2}", out["quasistatic_verdict"]["technical_error_reasons"])
        self.assertEqual(out["grid_shift_verdict"]["outcome_class"], GO)
        self.assertEqual(out["multiseed_summary"]["outcome_class"], GO)
        out = w1e.evaluate_w1e_bundle([(n, r) for n, r in arms.items() if n not in (A7, A8)], self.plan)
        self.assertEqual(out["grid_shift_verdict"]["report_only_three_level"]["status"], "MISSING")
        self.assertEqual(out["report_only_mu00_vs_mu25"]["status"], "MISSING")
        for k in ("quasistatic_verdict", "multiseed_summary"):
            self.assertEqual(out[k]["outcome_class"], GO, k)
        self.assertEqual(out["grid_shift_verdict"]["outcome_class"], GO)

    def test_extra_and_bad_items_fail_every_gate(self):
        arms = default_arms()
        stray = t1d._make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_8c")
        for extra_item in (("stray.json", stray), ("bad.json", [1, 2]), ("noname.json", {"label": LABEL}),
                           ("x.json", make_receipt(A1) | {"name": "w1e_m3_mu25_v0025_12c_s101"})):
            out = w1e.evaluate_w1e_bundle(self._items(arms) + [extra_item], self.plan)
            for k in ("quasistatic_verdict", "grid_shift_verdict", "multiseed_summary"):
                self.assertEqual(out[k]["outcome_class"], TECH, (extra_item[0], k))
            self.assertTrue(out["arm_set"]["extra"] or out["arm_set"]["bad"])
            self.assertNotEqual(out["report_only_mu00_vs_mu25"]["status"], "OK")

    def test_duplicates(self):
        arms = default_arms()
        out = w1e.evaluate_w1e_bundle(self._items(arms) + [("copy.json", copy.deepcopy(arms[A1]))], self.plan)
        self.assertEqual(out["arm_set"]["duplicate"], [A1])
        self.assertNotIn(A1, out["arm_set"]["present"])
        self.assertEqual(out["arm_records"][A1]["presence"], "DUPLICATE")
        self.assertIsNone(out["arm_records"][A1]["completion_class"])
        for k in ("quasistatic_verdict", "grid_shift_verdict", "multiseed_summary"):
            self.assertEqual(out[k]["outcome_class"], TECH, k)
            self.assertIn(f"duplicate_arm:{A1}", out[k]["technical_error_reasons"])
        out = w1e.evaluate_w1e_bundle(self._items(arms) + [("copy.json", copy.deepcopy(arms[A5]))], self.plan)
        self.assertEqual(out["multiseed_summary"]["outcome_class"], TECH)
        self.assertEqual(out["quasistatic_verdict"]["outcome_class"], GO)
        self.assertEqual(out["grid_shift_verdict"]["outcome_class"], GO)
        for nm, key in ((A8, "report_only_mu00_vs_mu25"), (A7, None)):
            out = w1e.evaluate_w1e_bundle(self._items(arms) + [("copy.json", copy.deepcopy(arms[nm]))], self.plan)
            for k in ("quasistatic_verdict", "grid_shift_verdict", "multiseed_summary"):
                self.assertEqual(out[k]["outcome_class"], GO, (nm, k))
            blk = out[key] if key else out["grid_shift_verdict"]["report_only_three_level"]
            self.assertEqual(blk["status"], "UNAVAILABLE", nm)

    def test_plan_mismatch_fails_every_gate(self):
        arms = default_arms()
        plan = copy.deepcopy(self.plan)
        plan["arms"][0]["seed"] = 909
        out = w1e.evaluate_w1e_bundle(self._items(arms), plan)
        self.assertTrue(out["plan_check"]["problems"])
        for k in ("quasistatic_verdict", "grid_shift_verdict", "multiseed_summary"):
            self.assertEqual(out[k]["outcome_class"], TECH, k)
            self.assertTrue(any(r.startswith("plan_contract:") for r in out[k]["technical_error_reasons"]))
        self.assertEqual(w1e.evaluate_w1e_bundle(self._items(arms), None)["quasistatic_verdict"]["outcome_class"], TECH)

    def test_report_only_arms_never_change_gates(self):
        arms = default_arms()
        keys = ("quasistatic_verdict", "multiseed_summary")
        ref = w1e.evaluate_w1e_bundle(self._items(arms), self.plan)
        b7 = copy.deepcopy(arms[A7]); b7["label"] = "x"
        b8 = copy.deepcopy(arms[A8]); b8["status"] = "AM_3WAY_FAIL"
        variants = [
            {**arms, A7: b7}, {**arms, A8: b8}, {**arms, A7: b7, A8: b8},
            {n: r for n, r in arms.items() if n not in (A7, A8)},
            {**arms, A7: make_receipt(A7, recontact=True, **default_arms_kw(A7)),
             A8: make_receipt(A8, recontact=True, **default_arms_kw(A8))},
        ]
        for v in variants:
            out = w1e.evaluate_w1e_bundle(self._items(v), self.plan)
            for k in keys:
                self.assertEqual(out[k], ref[k], k)
            self.assertEqual(_gate_core(out["grid_shift_verdict"]), _gate_core(ref["grid_shift_verdict"]))
        out = w1e.evaluate_w1e_bundle(self._items(arms) + [("dup8.json", copy.deepcopy(arms[A8]))], self.plan)
        for k in keys:
            self.assertEqual(out[k], ref[k], k)

    def test_cli_eval_all_qs_and_report(self):
        arms = default_arms()
        arms[A2] = make_receipt(A2, recontact=True, **default_arms_kw(A2))
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            paths = {}
            for nm, rec in arms.items():
                p = tdp / f"{nm}.json"
                p.write_text(json.dumps(rec), encoding="utf-8")
                paths[nm] = p
            out = tdp / "eval_all.json"
            with contextlib.redirect_stdout(io.StringIO()):
                rc = w1e.main(["EVAL_W1E_ALL", "--receipts", *[str(p) for p in paths.values()],
                               "--plan", str(PLAN_PATH), "--out", str(out)])
            self.assertEqual(rc, 0)
            data = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(data["quasistatic_verdict"]["outcome_class"], GO)
            self.assertEqual(data["arm_records"][A2]["unload_side_status"], w1e.UNLOAD_RECONTACT_HOLD)
            out_qs = tdp / "eval_qs.json"
            with contextlib.redirect_stdout(io.StringIO()):
                rc = w1e.main(["EVAL_W1E_QS", "--arm-v", str(paths[A1]), "--arm-vhalf", str(paths[A2]),
                               "--plan", str(PLAN_PATH), "--out", str(out_qs)])
            self.assertEqual(rc, 0)
            qs = json.loads(out_qs.read_text(encoding="utf-8"))
            self.assertEqual(qs["label"], LABEL)
            self.assertEqual(qs["quasistatic_verdict"]["outcome_class"], GO)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = w1e.main(["EVAL_W1E_GRID_SHIFT", "--base", str(paths[A1]), "--refined", str(paths[A3]),
                               "--shifted", str(paths[A4]), "--coarse-6c", str(paths[A7]), "--plan", str(PLAN_PATH)])
                self.assertEqual(rc, 0)
                rc = w1e.main(["EVAL_W1E_SEEDS", "--arms", str(paths[A1]), str(paths[A5]), str(paths[A6]),
                               "--plan", str(PLAN_PATH)])
                self.assertEqual(rc, 0)
                rc = w1e.main(["REPORT_W1E_MU00", "--mu00", str(paths[A8]), "--mu25", str(paths[A1]),
                               "--plan", str(PLAN_PATH)])
                self.assertEqual(rc, 0)
                rc = w1e.main(["EVAL_W1E_QS", "--arm-v", str(paths[A1]), "--arm-vhalf", str(paths[A2]),
                               "--plan", str(tdp / "missing_plan.json")])
                self.assertEqual(rc, 1)
                rc = w1e.main(["EVAL_W1E_ALL", "--receipts", *[str(p) for n, p in paths.items() if n != A2],
                               "--plan", str(PLAN_PATH)])
                self.assertEqual(rc, 2)
                wrong = tdp / "renamed.json"
                wrong.write_text(json.dumps(arms[A6]), encoding="utf-8")
                rc = w1e.main(["EVAL_W1E_ALL", "--receipts", *[str(p) for n, p in paths.items() if n != A6],
                               str(wrong), "--plan", str(PLAN_PATH)])
                self.assertEqual(rc, 2)
                corrupt = tdp / f"{A1}.json"
                corrupt.write_text("{broken", encoding="utf-8")
                rc = w1e.main(["EVAL_W1E_QS", "--arm-v", str(corrupt), "--arm-vhalf", str(paths[A2]),
                               "--plan", str(PLAN_PATH)])
                self.assertEqual(rc, 1)


# ---------------------------------------------------------------------------
# J. VERIFY_WAVE1E_ARM (JSON + NPZ, rule (나), no re-run on recontact)
# ---------------------------------------------------------------------------
class TestW1EVerify(unittest.TestCase):
    @staticmethod
    def _bundle(td: Path, arm: dict, *, npz_arm_name=None, dens=True):
        npz = td / f"{arm['name']}.npz"
        rec_d = additives.dens_record("lab20261014")
        bm.save_benchmark_state_npz(
            npz,
            se_pts_load=np.zeros((2, 3), dtype=np.float32),
            se_pts_ul=np.zeros((2, 3), dtype=np.float32),
            se_gids=np.array([0, 1], dtype=np.int32),
            se_fids=np.array([0, 1], dtype=np.int32),
            am_centers_load_box=np.zeros((1, 3), dtype=np.float32),
            am_centers_ul_box=np.zeros((1, 3), dtype=np.float32),
            am_radii_box=np.array([0.1], dtype=np.float32),
            z_floor_box=arm["z_floor_box"], z_after_load=arm["z_after_load_box"],
            z_bed_ul_um=arm["z_bed_unload_um"], z_bed_load_um=arm["z_bed_load_um"],
            dx=1.0 / 160.0, lx_um=20.0, ly_um=20.0, lz_um=18.0, nx=160, ny=160, pvol_se_box=1e-6,
            grid_origin_shift_dx=arm["grid_origin_shift_dx"], pack_sha256=arm["pack_sha256"], seed=arm["seed"],
            am_model="full_mpm", arm_name=npz_arm_name or arm["name"], mu_am_se=arm["mu_am_se"],
            platen_mach=arm["platen_mach"], cells_per_d_se=arm["cells_per_d_se"],
            dens_meta=(dict(**rec_d, rho_am_rel=arm["rho_am_rel"], se_vol_frac_target=arm["se_vol_frac_target"],
                            se_vol_frac_realized=arm["se_vol_frac_realized"]) if dens else None),
        )
        arm = copy.deepcopy(arm)
        arm["state_npz_sha256"] = hashlib.sha256(npz.read_bytes()).hexdigest()
        jp = td / f"{arm['name']}.json"
        jp.write_text(json.dumps(arm), encoding="utf-8")
        return jp, npz, arm

    def test_verify_pass_and_recontact_only(self):
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            jp, npz, _ = self._bundle(tdp, make_receipt(A1))
            vr = w1e.verify_wave1e_arm_bundle(A1, jp, npz)
            self.assertTrue(vr["verified"], vr["fail_reasons"])
            self.assertEqual(vr["completion_class"], w1e.COMPLETION_PASS)
            self.assertIs(vr["recontact_only_incomplete"], False)
            self.assertIs(vr["auto_rerun_on_recontact"], False)
            jp, npz, _ = self._bundle(tdp, make_receipt(A2, recontact=True))
            vr = w1e.verify_wave1e_arm_bundle(A2, jp, npz)
            self.assertTrue(vr["verified"], vr["fail_reasons"])
            self.assertEqual(vr["completion_class"], w1e.COMPLETION_RECONTACT_ONLY)
            self.assertIs(vr["recontact_only_incomplete"], True)
            self.assertEqual(vr["unload_side_status"], w1e.UNLOAD_RECONTACT_HOLD)
            self.assertIs(vr["auto_rerun_on_recontact"], False)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = w1e.main(["VERIFY_WAVE1E_ARM", "--arm-name", A2, "--json", str(jp), "--npz", str(npz),
                               "--plan", str(PLAN_PATH)])
            self.assertEqual(rc, 0)

    def test_verify_failures(self):
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            other = make_receipt(A2)
            other["status"] = "AM_3WAY_INCOMPLETE"
            other.update(detached=False, detach_stabilization_complete=False)
            other["verdict"].update(detach_ok=False, stabilization_complete=False, u4_real_load_verified=False)
            jp, npz, _ = self._bundle(tdp, other)
            self.assertFalse(w1e.verify_wave1e_arm_bundle(A2, jp, npz)["verified"])
            jp, npz, arm = self._bundle(tdp, make_receipt(A1))
            arm["state_npz_sha256"] = "cd" * 32
            jp.write_text(json.dumps(arm), encoding="utf-8")
            vr = w1e.verify_wave1e_arm_bundle(A1, jp, npz)
            self.assertFalse(vr["verified"])
            self.assertTrue(any("state_npz_sha256_mismatch" in r for r in vr["fail_reasons"]))
            jp, npz, _ = self._bundle(tdp, make_receipt(A1), npz_arm_name=A5)
            self.assertFalse(w1e.verify_wave1e_arm_bundle(A1, jp, npz)["verified"])
            jp, npz, _ = self._bundle(tdp, make_receipt(A1), dens=False)
            self.assertFalse(w1e.verify_wave1e_arm_bundle(A1, jp, npz)["verified"])
            for path, val in (("z_bed_unload_um", float("nan")), ("springback_pct", None), ("springback_pct", 99.0)):
                rec = make_receipt(A1)
                jp, npz, arm = self._bundle(tdp, rec)
                arm[path] = val
                jp.write_text(json.dumps(arm), encoding="utf-8")
                self.assertFalse(w1e.verify_wave1e_arm_bundle(A1, jp, npz)["verified"], path)
            jp, npz, _ = self._bundle(tdp, make_receipt(A1))
            self.assertFalse(w1e.verify_wave1e_arm_bundle("w1d_m3_mu25_v0025_8c", jp, npz)["verified"])
            self.assertFalse(w1e.verify_wave1e_arm_bundle(A5, jp, npz)["verified"])
            bad = tdp / "bad.json"
            bad.write_text("{x", encoding="utf-8")
            self.assertFalse(w1e.verify_wave1e_arm_bundle(A1, bad, npz)["verified"])
            self.assertFalse(w1e.verify_wave1e_arm_bundle(A1, tdp / "none.json", npz)["verified"])


# ---------------------------------------------------------------------------
# K. Guard: the Wave 1E rule does not leak into the Wave 1D module (Wave 1D is not re-judged)
# ---------------------------------------------------------------------------
class TestWave1DGuard(unittest.TestCase):
    @staticmethod
    def _w1d_pair_recontact_only():
        a_v = t1d._make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_s101")
        a_vh = t1d._make_synthetic_w1d_receipt("w1d_m3_mu25_v00125_s101", ke_am=0.0007, ke_se=0.00015)
        a_vh["status"] = "AM_3WAY_INCOMPLETE"
        a_vh["recontact_after_detach"] = True
        a_vh["recontact_event_count"] = 1
        a_vh["verdict"] = dict(RECONTACT_ONLY_VERDICT)
        return a_v, a_vh

    def test_wave1d_rule_still_tech_error_on_recontact_only(self):
        a_v, a_vh = self._w1d_pair_recontact_only()
        before = w1d.evaluate_w1d_quasistatic_gate(a_v, a_vh, pair_role="primary_mu25", require_exact_arm_names=True)
        self.assertEqual(before["outcome_class"], TECH)
        self.assertIn("arm_vhalf_status_not_pass:'AM_3WAY_INCOMPLETE'", before["technical_error_reasons"])
        self.assertIn("arm_vhalf_u4_real_load_verified_not_true", before["technical_error_reasons"])
        self.assertIn("arm_vhalf_recontact_after_detach", before["mechanical_hold_reasons"])
        # exercise every Wave 1E entry point, then ask the Wave 1D evaluator again
        arms = default_arms()
        arms[A2] = make_receipt(A2, recontact=True, **default_arms_kw(A2))
        w1e.evaluate_w1e_bundle(list(arms.items()), _load_plan())
        w1e.check_w1e_arm("arm", arms[A2], A2)
        after = w1d.evaluate_w1d_quasistatic_gate(a_v, a_vh, pair_role="primary_mu25", require_exact_arm_names=True)
        self.assertEqual(after, before)
        clean_v = t1d._make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_s101", tau2=25.0)
        clean_vh = t1d._make_synthetic_w1d_receipt("w1d_m3_mu25_v00125_s101", tau2=24.5, ke_am=0.0007, ke_se=0.00015)
        self.assertEqual(
            w1d.evaluate_w1d_quasistatic_gate(clean_v, clean_vh, pair_role="primary_mu25", require_exact_arm_names=True)["outcome_class"],
            GO,
        )

    def test_wave1d_module_state_not_mutated(self):
        spec_before = copy.deepcopy(w1d.WAVE1D_COMMON_SPEC)
        arms_before = copy.deepcopy(w1d.WAVE1D_REGISTERED_ARMS)
        w1e.evaluate_w1e_bundle(list(default_arms().items()), _load_plan())
        self.assertEqual(tuple(sorted(w1d.WAVE1D_REGISTERED_ARMS)), tuple(sorted(WAVE1D_NAMES)))
        self.assertEqual(w1d.WAVE1D_REGISTERED_ARMS, arms_before)
        self.assertEqual(w1d.WAVE1D_COMMON_SPEC, spec_before)
        self.assertEqual(w1d.WAVE1D_LABEL_DEFAULT, "DEVELOPMENT_DATA_ONLY / WAVE1D_M3_LAB20261014")
        for nm in REG:
            self.assertNotIn(nm, w1d.WAVE1D_REGISTERED_ARMS)
        self.assertEqual(w1d._check_w1d_arm_qc.__module__, "suyoung_3d_wave1d")


if __name__ == "__main__":
    unittest.main()
