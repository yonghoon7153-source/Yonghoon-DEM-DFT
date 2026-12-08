#!/usr/bin/env python3
"""Wave 1E — Model 3 (full_mpm) 8c-base requalification evaluator (lab20261014 · Mach 0.0025).

DEVELOPMENT_DATA_ONLY (physics_result=False, stage3_go=False, three_dimensional_go=False).
Numbers it prints carry the tag "개발 자료 · GPU 첫 실행" (development data, first GPU run).

Contract: docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/preregistration.md §2 · §3 · §4 · §5-3 · §10.
Arm names / output names / clock: docs/data/suyoung_3d_wave1e_ibb_20261208/plan.json (checked against the
table below by check_plan_contract; every CLI command fails closed when they disagree).

Gates (mu_AM_SE = 0.25 arms only — registration §4; thresholds = Wave 1D §5 unchanged, exact decimal, strict <):
  EVAL_W1E_QS          arm 1 (8c, Mach 0.0025) vs arm 2 (8c, Mach 0.00125)
  EVAL_W1E_GRID_SHIFT  refinement arm 1 (8c) vs arm 3 (10c) · shift arm 1 vs arm 4 (8c, 0.5 dx)
                       + the §2-3 '8c height-quantization HOLD' label, dx = base arm d_se_um / cells_per_d_se
  EVAL_W1E_SEEDS       arms 1, 5, 6
Report-only outputs (never a gate input — registration §10 Q2 / Q3):
  arm 7 (6c): three-level increments 6c -> 8c -> 10c and R = |d68| / |d810| (inside the grid/shift output)
  arm 8 (mu=0): differences against arm 1 (mu=0.25)

Recontact rule (나) (registration §5-3).  Detection, threshold, producer and receipt `status` unchanged.
  * The only accepted 'recontact-only INCOMPLETE' shape: status AM_3WAY_INCOMPLETE · verdict = {real_load_reached,
    u4_unload_clean, finite_ok, stabilization_complete: true; recontact_free, detach_ok, u4_real_load_verified:
    false} · recontact_after_detach true · recontact_event_count strict int >= 1 · detached true ·
    detach_stabilization_complete true · nonfinite_count 0.  Its load-side observables (recorded before the
    unload loop: phi_at_target, f_am_top_at_target, target pressures / KE, voxel_load tau2 and percolation) are
    judged normally; its unload-side observables (springback_pct, phi_after_unload_bed, z_bed_unload_um,
    voxel_unload.*, post-unload percolation, tau2_ul) carry unload_side_status UNLOAD_RECONTACT_HOLD.
  * Every other AM_3WAY_INCOMPLETE = TECH_ERROR (as Wave 1D).  AM_3WAY_PASS with a recontact field true, or any
    record whose verdict subfields disagree with each other or with the top-level fields they summarise
    (producer evaluate_real_load_u4_verdict + the R1-05 detach loop) = TECH_ERROR.  Unknown status = TECH_ERROR.
  * Recontact is never a reason for an automatic re-run (auto_rerun_on_recontact is always False).
  * Report-only trace summary per arm (recontact_trace_summary) — never used in a judgment.
  * Unload side is report-only for every arm in Wave 1E (registration §10 Q7); PASS arms = REPORT_ONLY.

Reuse (no copy-paste divergence from Wave 1D): the per-arm QC IS suyoung_3d_wave1d._check_w1d_arm_qc (with the
W1DE-P201 voxel_load.downsample_used fix) run on a view in which only status / verdict / recontact_after_detach
are replaced — those three fields are adjudicated here by classify_arm_completion; density =
suyoung_3d_wave1d._check_w1d_density_gen; common spec = suyoung_3d_wave1d.WAVE1D_COMMON_SPEC (unchanged, §2-5).
The Wave 1D module is neither changed nor re-judged.
"""
from __future__ import annotations

import argparse
from decimal import Decimal
import functools
import json
import math
from pathlib import Path
import re
import sys

import numpy as np

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

import suyoung_3d_am_benchmark as bm  # noqa: E402
import suyoung_3d_wave1d as w1d  # noqa: E402

# ---------------------------------------------------------------------------
# Registered contract
# ---------------------------------------------------------------------------
WAVE1E_LABEL = "DEVELOPMENT_DATA_ONLY / WAVE1E_M3_8C_LAB20261014"
WAVE1E_DENS_GEN = "lab20261014"
WAVE1E_NUMBER_TAG = "개발 자료 · GPU 첫 실행"
WAVE1E_OUT_DIR = "out_wave1e_d84db0237_ibb"
WAVE1E_PLAN_SCHEMA = "suyoung3d_wave1e_ibb_plan_v1"
WAVE1E_PREREG_PATH = "docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/preregistration.md"
WAVE1E_DEFAULT_PLAN_PATH = _THIS_DIR.parent / "docs" / "data" / "suyoung_3d_wave1e_ibb_20261208" / "plan.json"
# Producer = the Wave 1D producer commit d84db0237, unchanged (registration §2-5, Q4)
WAVE1E_PRODUCER_SHA256 = {
    "scripts/suyoung_3d_am_benchmark.py": "3b0b47e4f43c6e4ee92d045eb506896c163aba6cd3edd92d7d1e07526c726107",
    "scripts/suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
    "scripts/additives.py": "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
}
WAVE1E_COMMON_ARGS = (
    "--am-model", "full_mpm", "--dens-gen", "lab20261014", "--damp-load-dev", "0.0", "--damp-unload", "0.05",
    "--voxel-downsample", "1", "--max-load-steps", "480000", "--label", WAVE1E_LABEL, "--arch", "cuda",
)
# Common spec is the Wave 1D one, unchanged (registration §2-5) — read only, never mutated here.
WAVE1E_COMMON_SPEC = w1d.WAVE1D_COMMON_SPEC
WAVE1E_EXTRA_SPEC = dict(arch="cuda", beta_pos=0.15)


def _arm(no, symbol, mu, mach, cells, shift, seed, role, report_only):
    return dict(no=no, symbol=symbol, mu_am_se=mu, platen_mach=mach, cells_per_d_se=cells,
                shift_dx=(shift, shift, shift), seed=seed, role=role, report_only=report_only)


# Registration §3 / §10 (Q2 adds arm 7, Q3 adds arm 8; both report-only) = plan.json arms
WAVE1E_REGISTERED_ARMS = {
    "w1e_m3_mu25_v0025_8c_s101": _arm(1, "①", 0.25, 0.0025, 8, 0.0, 101, "primary_base", False),
    "w1e_m3_mu25_v00125_8c_s101": _arm(2, "②", 0.25, 0.00125, 8, 0.0, 101, "primary_qs_vhalf", False),
    "w1e_m3_mu25_v0025_10c_s101": _arm(3, "③", 0.25, 0.0025, 10, 0.0, 101, "grid_refined_10c", False),
    "w1e_m3_mu25_v0025_8c_sh05": _arm(4, "④", 0.25, 0.0025, 8, 0.5, 101, "shift_8c", False),
    "w1e_m3_mu25_v0025_8c_s202": _arm(5, "⑤", 0.25, 0.0025, 8, 0.0, 202, "seed_202", False),
    "w1e_m3_mu25_v0025_8c_s303": _arm(6, "⑥", 0.25, 0.0025, 8, 0.0, 303, "seed_303", False),
    "w1e_m3_mu25_v0025_6c_s101": _arm(7, "⑦", 0.25, 0.0025, 6, 0.0, 101, "report_only_6c", True),
    "w1e_m3_mu00_v0025_8c_s101": _arm(8, "⑧", 0.0, 0.0025, 8, 0.0, 101, "report_only_mu00", True),
}
WAVE1E_GATE_ARMS = tuple(n for n, s in WAVE1E_REGISTERED_ARMS.items() if not s["report_only"])
WAVE1E_REPORT_ONLY_ARMS = tuple(n for n, s in WAVE1E_REGISTERED_ARMS.items() if s["report_only"])
WAVE1E_QS_PAIR = ("w1e_m3_mu25_v0025_8c_s101", "w1e_m3_mu25_v00125_8c_s101")
WAVE1E_GRID_SHIFT_ARMS = dict(
    base="w1e_m3_mu25_v0025_8c_s101",
    refined="w1e_m3_mu25_v0025_10c_s101",
    shifted="w1e_m3_mu25_v0025_8c_sh05",
)
WAVE1E_COARSE_6C_ARM = "w1e_m3_mu25_v0025_6c_s101"
WAVE1E_SEED_ARMS = {101: "w1e_m3_mu25_v0025_8c_s101", 202: "w1e_m3_mu25_v0025_8c_s202", 303: "w1e_m3_mu25_v0025_8c_s303"}
WAVE1E_MU00_ARM = "w1e_m3_mu00_v0025_8c_s101"
WAVE1E_MU00_REFERENCE_ARM = "w1e_m3_mu25_v0025_8c_s101"

# Wave 1D §5 thresholds, unchanged (registration §4).  ke / target-pressure tolerances are applied inside the
# reused Wave 1D QC; the strings here document the values (a test pins them).
WAVE1E_THRESHOLDS = dict(
    qs=dict(phi="0.01", fam="0.05", rel_tau2="0.05"),
    refine=dict(phi="0.01", fam="0.05", rel_tau2="0.10"),
    shift=dict(phi="0.005", fam="0.03", rel_tau2="0.05"),
    ke_over_wext="0.01",
    target_pressure_rel=bm.WAVE1C_TARGET_PRESSURE_REL_TOL,
    pair_pressure_rel=bm.WAVE1C_PAIR_PRESSURE_REL_TOL,
    hold_time_rel="0.005",
    v_wall_rel="0.0001",
    speed_ratio_band=("0.49", "0.51"),
    shift_diag_band=("0.35", "0.65"),
    ke_sliding_ratio="3.0",
)

# Recontact rule (나) — registration §5-3
STATUS_PASS = "AM_3WAY_PASS"
STATUS_INCOMPLETE = "AM_3WAY_INCOMPLETE"
VERDICT_KEYS = (
    "real_load_reached", "u4_unload_clean", "finite_ok", "detach_ok",
    "stabilization_complete", "recontact_free", "u4_real_load_verified",
)
RECONTACT_ONLY_VERDICT = dict(
    real_load_reached=True, u4_unload_clean=True, finite_ok=True, stabilization_complete=True,
    recontact_free=False, detach_ok=False, u4_real_load_verified=False,
)
COMPLETION_PASS = "PASS"
COMPLETION_RECONTACT_ONLY = "RECONTACT_ONLY_INCOMPLETE"
COMPLETION_TECH = "TECH_ERROR"
UNLOAD_SIDE_REPORT_ONLY = "REPORT_ONLY"
UNLOAD_RECONTACT_HOLD = "UNLOAD_RECONTACT_HOLD"
UNLOAD_SIDE_TECH = "TECH_ERROR"
UNLOAD_SIDE_OBSERVABLES = (
    "springback_pct", "phi_after_unload_bed", "porosity_after_unload_bed", "z_bed_unload_um",
    "voxel_unload.*", "voxel_unload.se_percolating", "voxel_unload.tau2_bulk_fv",
)
RECONTACT_RULE = (
    "registration §5-3 (나): strict detection unchanged; one accepted recontact-only INCOMPLETE shape whose "
    "load side is judged and whose unload side is UNLOAD_RECONTACT_HOLD; every other INCOMPLETE or inconsistent "
    "record = TECH_ERROR; recontact never triggers a re-run"
)
DETACH_THRESHOLD_GPA = 1e-4          # producer default (registration §2-5); receipts do not record it
TRACE_STRIDE_SUBSTEPS = 300          # producer defaults trace_every_frames 15 x substeps_per_frame 20
TRACE_VALUE_DECIMALS = 5             # trace p values are rounded to 5 decimals (0.00012 = [0.000115, 0.000125))
REFERENCE_R = dict(
    first_order=round((1 / 6 - 1 / 8) / (1 / 8 - 1 / 10), 6),
    second_order=round((1 / 36 - 1 / 64) / (1 / 64 - 1 / 100), 6),
)
THREE_LEVEL_NOTE = (
    "report-only (registration §4-4 / §10 Q2): R = |d_6_8| / |d_8_10|; smooth 1st-order convergence 1.67, "
    "2nd-order 2.16; R <= 1 = the increment is not shrinking; no threshold, never a gate input"
)
_HEX64 = re.compile(r"[0-9a-f]{64}")
_TECH = "TECH_ERROR"
_HOLD = "SCIENTIFIC_HOLD"
_GO = "GO"


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def _is_num(v) -> bool:
    return isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, bool) and math.isfinite(float(v))


def _num_eq(a, b) -> bool:
    return _is_num(a) and _is_num(b) and Decimal(str(a)) == Decimal(str(b))


def _rel_close(a, b, tol: float) -> bool:
    return _is_num(a) and _is_num(b) and float(b) != 0.0 and abs(float(a) - float(b)) <= tol * abs(float(b))


def _dec(v) -> Decimal:
    return Decimal(str(v))


def _verdicts(tech: list, mech: list, trans: list):
    mech_v = _TECH if tech else (_GO if not mech else _HOLD)
    trans_v = _TECH if tech else (_GO if not trans else _HOLD)
    sci = list(mech) + list(trans)
    outcome = _TECH if tech else (_GO if not sci else _HOLD)
    return mech_v, trans_v, sci, outcome


@functools.lru_cache(maxsize=None)
def _clock_tuple(name: str):
    spec = WAVE1E_REGISTERED_ARMS[name]
    c = WAVE1E_COMMON_SPEC
    clk = bm.compute_3way_physical_clock_schedule(
        am_model=c["am_model"],
        lx_um=c["box_um"][0],
        d_se_um=c["d_se_um"],
        cells_per_d_se=spec["cells_per_d_se"],
        e_se_gpa=c["e_se_gpa"],
        nu_se=c["nu_se"],
        e_am_gpa=c["e_am_gpa"],
        nu_am=c["nu_am"],
        platen_mach=spec["platen_mach"],
        dens_gen=WAVE1E_DENS_GEN,
    )
    return (
        float(clk["dt"]), int(clk["hold_steps_eff"]), int(clk["detach_confirm_steps_target"]),
        int(clk["detach_extra_steps_target"]), int(clk["max_unload_steps_eff"]), float(clk["v_wall"]),
    )


def expected_clock(name: str) -> dict:
    """Producer clock schedule of a registered arm (compute_3way_physical_clock_schedule, lab20261014), in the
    key names plan.json uses."""
    if name not in WAVE1E_REGISTERED_ARMS:
        raise KeyError(f"unregistered Wave 1E arm {name!r}")
    dt, hold, confirm, stab, cap, vw = _clock_tuple(name)
    return dict(dt=dt, hold_steps=hold, detach_confirm_steps=confirm, detach_stab_steps=stab,
                max_unload_steps=cap, v_wall=vw)


# ---------------------------------------------------------------------------
# plan.json contract
# ---------------------------------------------------------------------------
def check_plan_contract(plan) -> list[str]:
    """Problems between plan.json and the registered table (empty list = the plan is the registered contract)."""
    p: list[str] = []
    if not isinstance(plan, dict):
        return [f"plan_not_a_dict:{type(plan).__name__}"]
    if plan.get("schema") != WAVE1E_PLAN_SCHEMA:
        p.append(f"plan_schema:{plan.get('schema')!r}")
    if plan.get("label") != WAVE1E_LABEL:
        p.append(f"plan_label:{plan.get('label')!r}")
    scope = plan.get("scope")
    if not isinstance(scope, dict):
        p.append("plan_scope_missing")
    else:
        for k in ("physics_result", "stage3_go", "three_dimensional_go"):
            if scope.get(k) is not False:
                p.append(f"plan_scope_{k}_not_false:{scope.get(k)!r}")
    contract = plan.get("contract")
    if not isinstance(contract, dict) or contract.get("preregistration") != WAVE1E_PREREG_PATH:
        p.append("plan_contract_preregistration_mismatch")
    if plan.get("out_dir") != WAVE1E_OUT_DIR:
        p.append(f"plan_out_dir:{plan.get('out_dir')!r}")
    producer = plan.get("producer")
    files = producer.get("files") if isinstance(producer, dict) else None
    if files != WAVE1E_PRODUCER_SHA256:
        p.append("plan_producer_sha256_pins_mismatch")
    if list(plan.get("common_args") or []) != list(WAVE1E_COMMON_ARGS):
        p.append("plan_common_args_mismatch")
    arms = plan.get("arms")
    if not isinstance(arms, list):
        p.append("plan_arms_not_a_list")
        return p
    seen: dict[str, dict] = {}
    for i, a in enumerate(arms):
        if not isinstance(a, dict):
            p.append(f"plan_arm_{i}_not_a_dict")
            continue
        nm = a.get("name")
        if not isinstance(nm, str) or not nm:
            p.append(f"plan_arm_{i}_name_invalid:{nm!r}")
            continue
        if nm in seen:
            p.append(f"plan_duplicate_arm:{nm}")
            continue
        seen[nm] = a
        spec = WAVE1E_REGISTERED_ARMS.get(nm)
        if spec is None:
            p.append(f"plan_unregistered_arm:{nm}")
            continue
        if not bm._is_strict_nonneg_int(a.get("no"), expected=spec["no"]):
            p.append(f"plan_arm_no:{nm}:{a.get('no')!r}")
        if a.get("symbol") != spec["symbol"]:
            p.append(f"plan_arm_symbol:{nm}:{a.get('symbol')!r}")
        if a.get("am_model") != WAVE1E_COMMON_SPEC["am_model"]:
            p.append(f"plan_arm_am_model:{nm}:{a.get('am_model')!r}")
        if not _num_eq(a.get("mu_am_se"), spec["mu_am_se"]):
            p.append(f"plan_arm_mu_am_se:{nm}:{a.get('mu_am_se')!r}")
        if not _num_eq(a.get("platen_mach"), spec["platen_mach"]):
            p.append(f"plan_arm_platen_mach:{nm}:{a.get('platen_mach')!r}")
        if not _num_eq(a.get("grid_origin_shift_dx"), spec["shift_dx"][0]):
            p.append(f"plan_arm_grid_origin_shift_dx:{nm}:{a.get('grid_origin_shift_dx')!r}")
        if not bm._is_strict_nonneg_int(a.get("cells_per_d_se"), expected=spec["cells_per_d_se"]):
            p.append(f"plan_arm_cells_per_d_se:{nm}:{a.get('cells_per_d_se')!r}")
        if not bm._is_strict_nonneg_int(a.get("seed"), expected=spec["seed"]):
            p.append(f"plan_arm_seed:{nm}:{a.get('seed')!r}")
        if a.get("role") != spec["role"]:
            p.append(f"plan_arm_role:{nm}:{a.get('role')!r}")
        if a.get("report_only") is not spec["report_only"]:
            p.append(f"plan_arm_report_only:{nm}:{a.get('report_only')!r}")
        clk = a.get("clock")
        exp = expected_clock(nm)
        if not isinstance(clk, dict):
            p.append(f"plan_arm_clock_missing:{nm}")
        else:
            for k in ("dt", "v_wall"):
                if not _rel_close(clk.get(k), exp[k], 1e-12):
                    p.append(f"plan_arm_clock_{k}:{nm}:{clk.get(k)!r}!={exp[k]!r}")
            for k in ("hold_steps", "detach_confirm_steps", "detach_stab_steps", "max_unload_steps"):
                if not bm._is_strict_nonneg_int(clk.get(k), expected=exp[k]):
                    p.append(f"plan_arm_clock_{k}:{nm}:{clk.get(k)!r}!={exp[k]}")
        if a.get("receipt_json") != f"{WAVE1E_OUT_DIR}/{nm}.json":
            p.append(f"plan_arm_receipt_json:{nm}:{a.get('receipt_json')!r}")
        if a.get("state_npz") != f"{WAVE1E_OUT_DIR}/{nm}.npz":
            p.append(f"plan_arm_state_npz:{nm}:{a.get('state_npz')!r}")
    for nm in WAVE1E_REGISTERED_ARMS:
        if nm not in seen:
            p.append(f"plan_missing_arm:{nm}")
    return p


def load_plan(path=None):
    """Read plan.json -> (plan or None, problems).  Unreadable / corrupt -> (None, [reason])."""
    pp = Path(path) if path is not None else WAVE1E_DEFAULT_PLAN_PATH
    try:
        text = pp.read_text(encoding="utf-8")
    except OSError as exc:
        return None, [f"plan_unreadable:{pp.name}:{exc.__class__.__name__}"]
    try:
        plan = json.loads(text)
    except ValueError as exc:
        return None, [f"plan_corrupt_json:{pp.name}:{exc}"]
    return plan, check_plan_contract(plan)


# ---------------------------------------------------------------------------
# Rule (나): completion classification (registration §5-3)
# ---------------------------------------------------------------------------
def classify_arm_completion(tag: str, arm) -> dict:
    """PASS / RECONTACT_ONLY_INCOMPLETE / TECH_ERROR for one receipt (fail-closed).

    Field checks are strict (bool fields must be bool, counts strict non-negative int).  Consistency checks follow
    the producer: evaluate_real_load_u4_verdict(require_detach=True) and the R1-05 detach loop (which sets
    detached=False whenever the stabilization window did not finish, so detached == detach_stabilization_complete).
    """
    reasons: list[str] = []

    def _tech():
        return dict(completion_class=COMPLETION_TECH, unload_side_status=UNLOAD_SIDE_TECH, tech_reasons=reasons)

    if not isinstance(arm, dict):
        reasons.append(f"invalid_receipt:{tag}")
        return _tech()
    status = arm.get("status")
    if status not in (STATUS_PASS, STATUS_INCOMPLETE) or not isinstance(status, str):
        reasons.append(f"{tag}_unknown_status:{status!r}")
    verdict = arm.get("verdict")
    vals: dict[str, bool] = {}
    if not isinstance(verdict, dict):
        reasons.append(f"missing_or_invalid:{tag}.verdict")
    else:
        for k in VERDICT_KEYS:
            if k not in verdict:
                reasons.append(f"missing:{tag}.verdict.{k}")
            elif not isinstance(verdict[k], bool):
                reasons.append(f"invalid_type:{tag}.verdict.{k}:{verdict[k]!r}")
            else:
                vals[k] = verdict[k]
    top: dict[str, object] = {}
    for k in ("reached_target", "detached", "detach_stabilization_complete", "recontact_after_detach"):
        if k not in arm:
            reasons.append(f"missing:{tag}.{k}")
        elif not isinstance(arm[k], bool):
            reasons.append(f"invalid_type:{tag}.{k}:{arm[k]!r}")
        else:
            top[k] = arm[k]
    for k in ("recontact_event_count", "nonfinite_count"):
        if k not in arm:
            reasons.append(f"missing:{tag}.{k}")
        elif not bm._is_strict_nonneg_int(arm[k]):
            reasons.append(f"invalid_type:{tag}.{k}:{arm[k]!r}")
        else:
            top[k] = int(arm[k])
    if reasons:
        return _tech()

    if status == STATUS_PASS:
        rc_fields = []
        if top["recontact_after_detach"]:
            rc_fields.append("recontact_after_detach")
        if top["recontact_event_count"] != 0:
            rc_fields.append(f"recontact_event_count={top['recontact_event_count']}")
        if not vals["recontact_free"]:
            rc_fields.append("verdict.recontact_free=false")
        if rc_fields:
            reasons.append(f"{tag}_pass_with_recontact_field:{'|'.join(rc_fields)}")

    inc = []
    if vals["u4_real_load_verified"] != (vals["real_load_reached"] and vals["u4_unload_clean"] and vals["finite_ok"] and vals["detach_ok"]):
        inc.append("u4_real_load_verified!=real_load&u4_clean&finite&detach_ok")
    if vals["detach_ok"] != (top["detached"] and top["detach_stabilization_complete"] and not top["recontact_after_detach"]):
        inc.append("detach_ok!=detached&stabilization&no_recontact")
    if vals["stabilization_complete"] != top["detach_stabilization_complete"]:
        inc.append("verdict.stabilization_complete!=detach_stabilization_complete")
    if vals["recontact_free"] != (not top["recontact_after_detach"]):
        inc.append("recontact_free!=not_recontact_after_detach")
    if vals["finite_ok"] != (top["nonfinite_count"] == 0):
        inc.append("finite_ok!=(nonfinite_count==0)")
    if top["recontact_after_detach"] != (top["recontact_event_count"] >= 1):
        inc.append("recontact_after_detach!=(recontact_event_count>=1)")
    if top["detached"] != top["detach_stabilization_complete"]:
        inc.append("detached!=detach_stabilization_complete")
    if vals["real_load_reached"] and not top["reached_target"]:
        inc.append("real_load_reached_without_reached_target")
    if (status == STATUS_PASS) != vals["u4_real_load_verified"]:
        inc.append("status!=u4_real_load_verified")
    if inc:
        reasons.append(f"{tag}_inconsistent_record:{'|'.join(inc)}")

    if status == STATUS_INCOMPLETE:
        mism = [f"verdict.{k}!={exp}" for k, exp in RECONTACT_ONLY_VERDICT.items() if vals[k] is not exp]
        if top["recontact_after_detach"] is not True:
            mism.append("recontact_after_detach!=true")
        if top["recontact_event_count"] < 1:
            mism.append("recontact_event_count<1")
        if top["detached"] is not True:
            mism.append("detached!=true")
        if top["detach_stabilization_complete"] is not True:
            mism.append("detach_stabilization_complete!=true")
        if top["nonfinite_count"] != 0:
            mism.append("nonfinite_count!=0")
        if mism:
            reasons.append(f"{tag}_incomplete_not_recontact_only:{'|'.join(mism)}")
    if reasons:
        return _tech()
    if status == STATUS_PASS:
        return dict(completion_class=COMPLETION_PASS, unload_side_status=UNLOAD_SIDE_REPORT_ONLY, tech_reasons=[])
    return dict(completion_class=COMPLETION_RECONTACT_ONLY, unload_side_status=UNLOAD_RECONTACT_HOLD, tech_reasons=[])


# ---------------------------------------------------------------------------
# Report-only recontact trace summary (registration §5-3) — never used in a judgment
# ---------------------------------------------------------------------------
def _finite_or_none(v):
    return float(v) if _is_num(v) else None


def recontact_trace_summary(arm) -> dict:
    """Report-only summary of the archived unload trace (producer unchanged).

    first/final_detach_step = trace global steps (load + hold + unload substeps) of the first / last
    'unload_detach' row.  recontact_interval_upper_bound_substeps = (final - first) - detach_confirm_steps_target
    (cells-dependent confirm window from the receipt; only when >= 2 detach rows).  p_peak = max(p_top_gpa,
    p_top_max_sub_gpa) (the producer's R1-05 detection quantity); a row is above the threshold when p_peak >
    1e-4 GPa (strict, the producer's recontact criterion).  max_sampled_p_peak_after_first_detach_gpa = max p_peak
    over the sampled rows after the first detach that are above the threshold (None when none is — the
    registration §1-3 table writes '—' there).  recorded_detection_p_peak_gpa = max_recontact_substep_gpa = the
    p_peak of the frame that first detected the recontact (detection-instant value, not an interval maximum).
    Trace p values are rounded to 5 decimals; the trace samples one frame per 300 substeps plus detach rows.
    """
    out = dict(
        report_only=True,
        used_in_judgment=False,
        summary_status="OK",
        first_detach_step=None,
        final_detach_step=None,
        recontact_interval_upper_bound_substeps=None,
        post_first_detach_rows_above_thr=None,
        max_sampled_p_peak_after_first_detach_gpa=None,
        recorded_detection_p_peak_gpa=None,
        p_top_unload_end_gpa=None,
        p_bot_unload_end_gpa=None,
        detach_confirm_steps_target=None,
        trace_detach_rows=None,
        trace_consistent_with_receipt=None,
        trace_stride_substeps=TRACE_STRIDE_SUBSTEPS,
        trace_value_rounding_decimals=TRACE_VALUE_DECIMALS,
        detach_threshold_gpa=DETACH_THRESHOLD_GPA,
        step_basis="trace global step = load + hold + unload substeps (receipt detach_step is unload-local)",
        notes=[],
    )
    notes = out["notes"]
    if not isinstance(arm, dict):
        out["summary_status"] = "NO_RECEIPT"
        return out
    out["recorded_detection_p_peak_gpa"] = _finite_or_none(arm.get("max_recontact_substep_gpa"))
    out["p_top_unload_end_gpa"] = _finite_or_none(arm.get("p_top_unload_end_gpa"))
    out["p_bot_unload_end_gpa"] = _finite_or_none(arm.get("p_bot_unload_end_gpa"))
    confirm = arm.get("detach_confirm_steps_target")
    if bm._is_strict_nonneg_int(confirm):
        out["detach_confirm_steps_target"] = int(confirm)
    else:
        notes.append("detach_confirm_steps_target_missing_or_invalid")
    trace = arm.get("trace")
    if not isinstance(trace, list):
        out["summary_status"] = "NO_TRACE"
        return out
    rows = []
    for r in trace:
        if not isinstance(r, dict) or r.get("phase") not in ("unload", "unload_detach"):
            continue
        st, pm, px = r.get("step"), r.get("p_top_gpa"), r.get("p_top_max_sub_gpa")
        if not bm._is_strict_nonneg_int(st) or not _is_num(pm) or not _is_num(px):
            out["summary_status"] = "MALFORMED_TRACE"
            notes.append(f"malformed_unload_row:step={st!r}")
            return out
        rows.append((int(st), r["phase"], max(float(pm), float(px))))
    if any(rows[i + 1][0] < rows[i][0] for i in range(len(rows) - 1)):
        out["summary_status"] = "MALFORMED_TRACE"
        notes.append("unload_rows_not_in_step_order")
        return out
    det = [s for s, ph, _ in rows if ph == "unload_detach"]
    out["trace_detach_rows"] = len(det)
    rc = arm.get("recontact_event_count")
    stab = arm.get("detach_stabilization_complete")
    consistent = bm._is_strict_nonneg_int(rc) and isinstance(stab, bool) and len(det) == int(rc) + (1 if stab else 0)
    if not det:
        out["summary_status"] = "NO_DETACH_ROW"
        out["trace_consistent_with_receipt"] = bool(consistent)
        return out
    first, final = det[0], det[-1]
    out["first_detach_step"] = first
    out["final_detach_step"] = final
    if len(det) >= 2 and out["detach_confirm_steps_target"] is not None:
        out["recontact_interval_upper_bound_substeps"] = (final - first) - out["detach_confirm_steps_target"]
    above = [pk for s, _, pk in rows if s > first and pk > DETACH_THRESHOLD_GPA]
    out["post_first_detach_rows_above_thr"] = len(above)
    out["max_sampled_p_peak_after_first_detach_gpa"] = max(above) if above else None
    sl, sh, ds = arm.get("steps_load"), arm.get("steps_hold"), arm.get("detach_step")
    if all(bm._is_strict_nonneg_int(v) for v in (sl, sh, ds)):
        if final - (int(sl) + int(sh)) != int(ds):
            consistent = False
            notes.append("final_detach_row_vs_receipt_detach_step_mismatch")
    else:
        consistent = False
        notes.append("steps_load_hold_or_detach_step_missing")
    out["trace_consistent_with_receipt"] = bool(consistent)
    return out


# ---------------------------------------------------------------------------
# Unload side (report-only for every arm — registration §10 Q7; HOLD for recontact-only arms)
# ---------------------------------------------------------------------------
def unload_side_report(arm, completion_class: str) -> dict:
    status = {
        COMPLETION_PASS: UNLOAD_SIDE_REPORT_ONLY,
        COMPLETION_RECONTACT_ONLY: UNLOAD_RECONTACT_HOLD,
    }.get(completion_class, UNLOAD_SIDE_TECH)
    out = dict(
        unload_side_status=status,
        unload_recontact_flag=(status == UNLOAD_RECONTACT_HOLD),
        judged=False,
        report_only=True,
        held_observables=list(UNLOAD_SIDE_OBSERVABLES) if status == UNLOAD_RECONTACT_HOLD else [],
        values={},
        springback_recompute_ok=None,
        notes=[],
    )
    if not isinstance(arm, dict):
        out["notes"].append("invalid_receipt")
        return out
    vals, notes = out["values"], out["notes"]
    for k in ("springback_pct", "phi_after_unload_bed", "porosity_after_unload_bed", "z_bed_load_um", "z_bed_unload_um"):
        v = arm.get(k)
        vals[k] = _finite_or_none(v)
        if vals[k] is None:
            notes.append(f"missing_or_nonfinite:{k}")
    vu = arm.get("voxel_unload")
    if isinstance(vu, dict):
        perc = vu.get("se_percolating")
        vals["voxel_unload.se_percolating"] = perc if isinstance(perc, bool) else None
        if not isinstance(perc, bool):
            notes.append("missing_or_invalid:voxel_unload.se_percolating")
        t = vu.get("tau2_bulk_fv")
        vals["voxel_unload.tau2_bulk_fv"] = float(t) if (_is_num(t) and float(t) > 0.0) else None
        if t is not None and vals["voxel_unload.tau2_bulk_fv"] is None:
            notes.append("invalid:voxel_unload.tau2_bulk_fv")
        fvc = vu.get("fv_converged")
        vals["voxel_unload.fv_converged"] = fvc if isinstance(fvc, bool) else None
    else:
        notes.append("missing_or_invalid:voxel_unload")
    z_l, z_u, spr = vals.get("z_bed_load_um"), vals.get("z_bed_unload_um"), vals.get("springback_pct")
    if z_l is not None and z_u is not None and spr is not None and z_l > 0.0:
        out["springback_recompute_ok"] = bool(abs(100.0 * (z_u - z_l) / z_l - spr) <= 0.02)
    return out


# ---------------------------------------------------------------------------
# Per-arm check = Wave 1E role vs registration/plan + rule (나) + the Wave 1D QC (reused)
# ---------------------------------------------------------------------------
def _check_w1e_registered_role(tag: str, arm: dict, expected_name: str, tech: list[str]) -> None:
    """Registered role 1:1 (same check list as the Wave 1D role check, Wave 1E table) + plan.json clock,
    producer arguments the plan pins (arch, beta_pos) and output name."""
    spec = WAVE1E_REGISTERED_ARMS[expected_name]
    c = WAVE1E_COMMON_SPEC
    lbl = arm.get("label")
    if lbl != WAVE1E_LABEL:
        tech.append(f"{tag}_label_not_wave1e:{lbl!r}!={WAVE1E_LABEL!r}")
    for k in ("physics_result", "stage3_go", "three_dimensional_go"):
        if arm.get(k) is not False:
            tech.append(f"{tag}_{k}_not_false:{arm.get(k)!r}")
    w1d._check_w1d_density_gen(tag, arm, tech)

    nm = arm.get("name")
    if not isinstance(nm, str) or not nm.strip():
        tech.append(f"missing:{tag}.name")
    elif nm != expected_name:
        tech.append(f"{tag}_name_mismatch:got={nm!r}_expected={expected_name!r}")
    if arm.get("am_model") != c["am_model"]:
        tech.append(f"{tag}_am_model_not_registered:{arm.get('am_model')!r}")
    vl = arm.get("voxel_load") if isinstance(arm.get("voxel_load"), dict) else {}
    if vl.get("am_vox_source") != c["am_vox_source"]:
        tech.append(f"{tag}_am_vox_source_not_registered:{vl.get('am_vox_source')!r}")
    for k, exp in (
        ("n_am", c["n_am"]), ("n_se", c["n_se"]), ("k_am", c["k_am"]), ("k_se", c["k_se"]),
        ("n_fields", c["n_fields"]), ("seed", spec["seed"]), ("cells_per_d_se", spec["cells_per_d_se"]),
    ):
        if not bm._is_strict_nonneg_int(arm.get(k), expected=exp):
            tech.append(f"{tag}_{k}_not_registered:{arm.get(k)!r}!={exp}")
    sh = bm._parse_explicit_receipt_shift_dx(arm, f"{tag}_role", tech)
    if sh is not None and any(abs(sh[i] - spec["shift_dx"][i]) > 1e-6 for i in range(3)):
        tech.append(f"{tag}_shift_not_registered:{sh}!={spec['shift_dx']}")
    box = arm.get("box_um")
    if not (
        isinstance(box, (list, tuple))
        and len(box) == 3
        and all(_is_num(v) and abs(float(v) - e) <= 1e-6 for v, e in zip(box, c["box_um"]))
    ):
        tech.append(f"{tag}_box_um_not_registered:{box!r}")
    for k, exp in (
        ("mu_am_se", spec["mu_am_se"]),
        ("platen_mach", spec["platen_mach"]),
        ("d_am_um", c["d_am_um"]),
        ("d_se_um", c["d_se_um"]),
        ("target_gpa", c["target_gpa"]),
        ("mu_se_se", c["mu_se_se"]),
        ("mu_am_am", c["mu_am_am"]),
        ("e_se_gpa", c["e_se_gpa"]),
        ("nu_se", c["nu_se"]),
        ("sigma_y_se_gpa", c["sigma_y_se_gpa"]),
        ("e_am_gpa", c["e_am_gpa"]),
        ("nu_am", c["nu_am"]),
        ("damp_load_dev_zeta", c["damp_load_dev_zeta"]),
        ("damp_unload_zeta", c["damp_unload_zeta"]),
        ("beta_pos", WAVE1E_EXTRA_SPEC["beta_pos"]),
    ):
        got = bm._extract_finite_float(arm, k, f"{tag}_role", tech)
        if got is not None and abs(got - exp) > 1e-9:
            tech.append(f"{tag}_{k}_not_registered:{got}!={exp}")
    if arm.get("arch") != WAVE1E_EXTRA_SPEC["arch"]:
        tech.append(f"{tag}_arch_not_plan:{arm.get('arch')!r}")

    clk = expected_clock(expected_name)
    vw = bm._extract_finite_float(arm, "v_wall", f"{tag}_role", tech)
    if vw is not None:
        if vw <= 0.0:
            tech.append(f"nonpositive:{tag}_role.v_wall")
        elif not bm._dec_rel_max_le(vw, clk["v_wall"], WAVE1E_THRESHOLDS["v_wall_rel"]):
            tech.append(f"{tag}_v_wall_not_registered:got={vw:.10g}_expected={clk['v_wall']:.10g}")
    dt = bm._extract_finite_float(arm, "dt", f"{tag}_role", tech)
    if dt is not None and not (dt > 0.0 and abs(dt - clk["dt"]) <= 1e-9 * clk["dt"]):
        tech.append(f"{tag}_dt_not_plan:got={dt:.10g}_expected={clk['dt']:.10g}")
    for k, exp in (
        ("detach_confirm_steps_target", clk["detach_confirm_steps"]),
        ("detach_extra_steps_target", clk["detach_stab_steps"]),
        ("steps_hold", clk["hold_steps"]),
    ):
        if not bm._is_strict_nonneg_int(arm.get(k), expected=exp):
            tech.append(f"{tag}_{k}_not_plan:{arm.get(k)!r}!={exp}")
    exp_npz = f"{WAVE1E_OUT_DIR}/{expected_name}.npz"
    if arm.get("save_state_path") != exp_npz:
        tech.append(f"{tag}_save_state_path_not_plan:{arm.get('save_state_path')!r}!={exp_npz!r}")
    sha = arm.get("state_npz_sha256")
    if not (isinstance(sha, str) and _HEX64.fullmatch(sha)):
        tech.append(f"{tag}_state_npz_sha256_invalid:{sha!r}")


def _qc_view(arm: dict) -> dict:
    """Shallow view for the reused Wave 1D QC: status / verdict / recontact_after_detach are adjudicated by
    classify_arm_completion (§5-3), every other Wave 1D QC check runs unchanged on the real receipt values."""
    v = dict(arm)
    v["status"] = STATUS_PASS
    v["verdict"] = {"u4_real_load_verified": True}
    v["recontact_after_detach"] = False
    return v


def check_w1e_arm(tag: str, arm, expected_name: str) -> dict:
    """Role (registration + plan) + rule (나) classification + the Wave 1D per-arm QC for one receipt."""
    tech: list[str] = []
    mech: list[str] = []
    trans: list[str] = []
    out = dict(
        tag=tag,
        expected_name=expected_name,
        name=None,
        valid_receipt=False,
        completion_class=COMPLETION_TECH,
        unload_side_status=UNLOAD_SIDE_TECH,
        qc=None,
        qc_reasons=dict(tech=[], mech=[], trans=[]),
        unload_side=unload_side_report(None, COMPLETION_TECH),
        recontact_summary=recontact_trace_summary(None),
        tech_reasons=tech,
        mech_hold_reasons=mech,
        trans_hold_reasons=trans,
    )
    if expected_name not in WAVE1E_REGISTERED_ARMS:
        tech.append(f"{tag}_unknown_wave1e_arm:{expected_name!r}")
        return out
    if not isinstance(arm, dict):
        tech.append(f"invalid_receipt:{tag}")
        return out
    out["valid_receipt"] = True
    out["name"] = arm.get("name")
    _check_w1e_registered_role(tag, arm, expected_name, tech)
    comp = classify_arm_completion(tag, arm)
    tech.extend(comp["tech_reasons"])
    qt: list[str] = []
    qm: list[str] = []
    qr: list[str] = []
    qc = w1d._check_w1d_arm_qc(tag, _qc_view(arm), qt, qm, qr)
    tech.extend(qt)
    mech.extend(qm)
    trans.extend(qr)
    out.update(
        completion_class=comp["completion_class"],
        unload_side_status=comp["unload_side_status"],
        qc=qc,
        qc_reasons=dict(tech=qt, mech=qm, trans=qr),
        unload_side=unload_side_report(arm, comp["completion_class"]),
        recontact_summary=recontact_trace_summary(arm),
    )
    return out


def _merge(checks: dict, tech: list, mech: list, trans: list) -> None:
    for chk in checks.values():
        tech.extend(chk["tech_reasons"])
        mech.extend(chk["mech_hold_reasons"])
        trans.extend(chk["trans_hold_reasons"])


def _arm_blocks(checks: dict):
    completion = {
        tag: dict(
            name=chk["name"],
            expected_name=chk["expected_name"],
            completion_class=chk["completion_class"],
            unload_side_status=chk["unload_side_status"],
            has_technical_errors=bool(chk["tech_reasons"]),
        )
        for tag, chk in checks.items()
    }
    unload = {tag: chk["unload_side"] for tag, chk in checks.items()}
    summaries = {tag: chk["recontact_summary"] for tag, chk in checks.items()}
    held = [chk["expected_name"] for chk in checks.values() if chk["completion_class"] == COMPLETION_RECONTACT_ONLY]
    return completion, unload, summaries, held


def _same_dens_gen(arms, tech: list, where: str) -> None:
    gens = {a.get("dens_gen") for a in arms if isinstance(a, dict)}
    if gens and gens != {WAVE1E_DENS_GEN}:
        tech.append(f"mixed_or_wrong_dens_gen_in_{where}:{sorted(str(g) for g in gens)}")


def _pair_metrics(prefix: str, qa: dict, qb: dict, thr: dict, tau_ref: str, mech: list, trans: list):
    """Same Decimal comparisons and reason strings as the Wave 1D gates.  tau_ref 'b' = |a-b|/b, 'a' = |a-b|/a."""
    d_phi = d_fam = rel_tau2 = None
    if qa["phi"] is not None and qb["phi"] is not None:
        d_phi = float(bm._dec_abs_diff(qa["phi"], qb["phi"]))
        if not bm._dec_abs_lt(qa["phi"], qb["phi"], thr["phi"]):
            mech.append(f"{prefix}d_phi={d_phi:.5f}>={thr['phi']}")
    if qa["fam"] is not None and qb["fam"] is not None:
        d_fam = float(bm._dec_abs_diff(qa["fam"], qb["fam"]))
        if not bm._dec_abs_lt(qa["fam"], qb["fam"], thr["fam"]):
            mech.append(f"{prefix}d_fam={d_fam:.5f}>={thr['fam']}")
    if qa["tau2"] is not None and qb["tau2"] is not None:
        ref, other = (qb["tau2"], qa["tau2"]) if tau_ref == "b" else (qa["tau2"], qb["tau2"])
        rel_tau2 = float(bm._dec_abs_diff(other, ref) / bm._dec_num(ref))
        if not bm._dec_rel_lt(other, ref, thr["rel_tau2"]):
            trans.append(f"{prefix}rel_tau2={rel_tau2:.5f}>={thr['rel_tau2']}")
    return d_phi, d_fam, rel_tau2


def _r5(v):
    return round(v, 5) if v is not None else None


# ---------------------------------------------------------------------------
# EVAL_W1E_QS (arm 1 vs arm 2)
# ---------------------------------------------------------------------------
def evaluate_w1e_quasistatic_gate(arm_v, arm_vhalf, *, context_tech_reasons=()) -> dict:
    tech = [str(r) for r in context_tech_reasons]
    mech: list[str] = []
    trans: list[str] = []
    nv, nvh = WAVE1E_QS_PAIR
    checks = {"arm_v": check_w1e_arm("arm_v", arm_v, nv), "arm_vhalf": check_w1e_arm("arm_vhalf", arm_vhalf, nvh)}
    _merge(checks, tech, mech, trans)
    _same_dens_gen([arm_v, arm_vhalf], tech, "qs")
    qv, qvh = checks["arm_v"]["qc"], checks["arm_vhalf"]["qc"]
    speed_ratio = p_par = d_phi = d_fam = rel_tau2 = ke_ratio = ke_exp = None
    sliding = False
    if qv is not None and qvh is not None:
        if qv["pack_digest"] is not None and qvh["pack_digest"] is not None and qv["pack_digest"] != qvh["pack_digest"]:
            tech.append("pack_sha256_mismatch_between_v_and_vhalf")
        if qv["t_hold_phys"] is not None and qvh["t_hold_phys"] is not None:
            if not bm._dec_rel_max_le(qv["t_hold_phys"], qvh["t_hold_phys"], WAVE1E_THRESHOLDS["hold_time_rel"]):
                tech.append("hold_time_mismatch_gt_0p5pct")
        mv, mvh = arm_v.get("platen_mach"), arm_vhalf.get("platen_mach")
        if _is_num(mv) and _is_num(mvh) and float(mv) > 0.0:
            r = _dec(mvh) / _dec(mv)
            speed_ratio = float(r)
            lo, hi = WAVE1E_THRESHOLDS["speed_ratio_band"]
            if not (Decimal(lo) <= r <= Decimal(hi)):
                tech.append(f"speed_ratio_out_of_band:{speed_ratio:.5f}")
        pr: list[str] = []
        p_par = bm._check_pair_achieved_pressure_parity("arm_v", qv["p_info"], "arm_vhalf", qvh["p_info"], pr)
        mech.extend(pr)
        d_phi, d_fam, rel_tau2 = _pair_metrics("", qv, qvh, WAVE1E_THRESHOLDS["qs"], "b", mech, trans)
        if qv["ke_am"] is not None and qvh["ke_am"] is not None and qvh["ke_am"] > 0.0:
            ke_ratio = qv["ke_am"] / qvh["ke_am"]
            ke_exp = math.log2(ke_ratio) if ke_ratio > 0.0 else None
            sliding = bool(ke_ratio < float(WAVE1E_THRESHOLDS["ke_sliding_ratio"]))
    mech_v, trans_v, sci, outcome = _verdicts(tech, mech, trans)
    estimator_converged = bool(
        (not tech)
        and d_phi is not None and bm._dec_abs_lt(qv["phi"], qvh["phi"], WAVE1E_THRESHOLDS["qs"]["phi"])
        and d_fam is not None and bm._dec_abs_lt(qv["fam"], qvh["fam"], WAVE1E_THRESHOLDS["qs"]["fam"])
    )
    completion, unload, summaries, held = _arm_blocks(checks)
    return dict(
        gate="EVAL_W1E_QS",
        m3_quasistatic_go=(outcome == _GO),
        outcome_class=outcome,
        mechanical_verdict=mech_v,
        transport_verdict=trans_v,
        arm_v_name=checks["arm_v"]["name"],
        arm_vhalf_name=checks["arm_vhalf"]["name"],
        dens_gen=WAVE1E_DENS_GEN if not tech else None,
        speed_ratio=_r5(speed_ratio),
        d_phi_abs=_r5(d_phi),
        d_fam_abs=_r5(d_fam),
        rel_tau2=_r5(rel_tau2),
        pressure_parity=p_par,
        ke_am_v=qv["ke_am"] if qv is not None else None,
        ke_am_vhalf=qvh["ke_am"] if qvh is not None else None,
        ke_am_reduction_ratio=round(ke_ratio, 4) if ke_ratio is not None else None,
        ke_am_velocity_exponent=round(ke_exp, 3) if ke_exp is not None else None,
        non_inertial_sliding_mixed=sliding,
        estimator_phi_fam_converged=estimator_converged,
        arm_completion=completion,
        unload_side=unload,
        unload_recontact_hold_arms=held,
        recontact_summaries=summaries,
        recontact_rule=RECONTACT_RULE,
        mechanical_hold_reasons=mech,
        transport_hold_reasons=trans,
        technical_error_reasons=tech,
        scientific_hold_reasons=sci,
        three_dimensional_go=False,
    )


# ---------------------------------------------------------------------------
# EVAL_W1E_GRID_SHIFT (8c -> 10c · 8c 0.5 dx · report-only 6c three-level block)
# ---------------------------------------------------------------------------
def _three_level_block(coarse_6c, chk8: dict, chk10: dict, context_reasons) -> dict:
    blk = dict(
        report_only=True,
        used_in_gate=False,
        role="report_only_6c (registration §10 Q2): three-level increments 6c -> 8c -> 10c",
        status="MISSING",
        arm_6c_name=None,
        arm_6c_completion_class=None,
        unavailable_reasons=[],
        arm_6c_mechanical_hold_reasons=[],
        arm_6c_transport_hold_reasons=[],
        increments=None,
        rel_tau2_6_8=None,
        rel_tau2_8_10=None,
        reference_R=dict(REFERENCE_R),
        note=THREE_LEVEL_NOTE,
        unload_side_6c=None,
        recontact_summary_6c=None,
    )
    if coarse_6c is None:
        ctx = [str(r) for r in context_reasons]
        blk["status"] = "UNAVAILABLE" if ctx else "MISSING"
        blk["unavailable_reasons"] = ctx
        return blk
    chk6 = check_w1e_arm("coarse_6c", coarse_6c, WAVE1E_COARSE_6C_ARM)
    blk.update(
        arm_6c_name=chk6["name"],
        arm_6c_completion_class=chk6["completion_class"],
        arm_6c_mechanical_hold_reasons=list(chk6["mech_hold_reasons"]),
        arm_6c_transport_hold_reasons=list(chk6["trans_hold_reasons"]),
        unload_side_6c=chk6["unload_side"],
        recontact_summary_6c=chk6["recontact_summary"],
    )
    unavailable = [str(r) for r in context_reasons] + list(chk6["tech_reasons"])
    if chk8["tech_reasons"]:
        unavailable.append("base_8c_has_technical_errors")
    if chk10["tech_reasons"]:
        unavailable.append("refined_10c_has_technical_errors")
    q6, q8, q10 = chk6["qc"], chk8["qc"], chk10["qc"]
    if q6 is not None and q8 is not None and q6["pack_digest"] is not None and q6["pack_digest"] != q8["pack_digest"]:
        unavailable.append("pack_sha256_mismatch_6c_vs_8c")
    if unavailable:
        blk["status"] = "UNAVAILABLE"
        blk["unavailable_reasons"] = unavailable
        return blk
    inc = {}
    for key, qk in (("phi_at_target", "phi"), ("f_am_top_at_target", "fam"), ("tau2_bulk_fv", "tau2")):
        v6, v8, v10 = q6[qk], q8[qk], q10[qk]
        row = dict(v6=v6, v8=v8, v10=v10, d_6_8=None, d_8_10=None, ratio_R=None)
        if None in (v6, v8, v10):
            row["note"] = "value missing on a level (e.g. non-percolating arm)"
        else:
            d68 = _dec(v8) - _dec(v6)
            d810 = _dec(v10) - _dec(v8)
            row["d_6_8"] = round(float(d68), 6)
            row["d_8_10"] = round(float(d810), 6)
            if d810 != 0:
                row["ratio_R"] = round(float(abs(d68) / abs(d810)), 6)
            else:
                row["note"] = "d_8_10 = 0: ratio undefined"
        inc[key] = row
    t6, t8, t10 = q6["tau2"], q8["tau2"], q10["tau2"]
    if t6 is not None and t8 is not None:
        blk["rel_tau2_6_8"] = round(float(abs(_dec(t6) - _dec(t8)) / _dec(t8)), 6)
    if t8 is not None and t10 is not None:
        blk["rel_tau2_8_10"] = round(float(abs(_dec(t8) - _dec(t10)) / _dec(t10)), 6)
    blk["status"] = "OK"
    blk["increments"] = inc
    return blk


def _shift_geometry(base: dict, shifted: dict, tech: list):
    """dh / dx8 and dz_after_load / dx8 with dx8 = base d_se_um / base cells_per_d_se (registration §2-3)."""
    g: list[str] = []
    box = base.get("box_um")
    lx = box[0] if (isinstance(box, (list, tuple)) and len(box) == 3 and _is_num(box[0]) and float(box[0]) > 0) else None
    if lx is None:
        g.append("invalid:base.box_um")
    d_se = bm._extract_finite_float(base, "d_se_um", "base_geom", g)
    cells = base.get("cells_per_d_se")
    if not (bm._is_strict_nonneg_int(cells) and int(cells) > 0):
        g.append(f"invalid:base_geom.cells_per_d_se:{cells!r}")
    zab = bm._extract_finite_float(base, "z_after_load_box", "base_geom", g)
    zfb = bm._extract_finite_float(base, "z_floor_box", "base_geom", g)
    zas = bm._extract_finite_float(shifted, "z_after_load_box", "shifted_geom", g)
    zfs = bm._extract_finite_float(shifted, "z_floor_box", "shifted_geom", g)
    if d_se is not None and d_se <= 0.0:
        g.append("nonpositive:base_geom.d_se_um")
    if g:
        tech.extend(g)
        return None
    dx = _dec(d_se) / Decimal(int(cells))
    lxd = _dec(lx)
    h_b = (_dec(zab) - _dec(zfb)) * lxd
    h_s = (_dec(zas) - _dec(zfs)) * lxd
    dh_over = (h_s - h_b) / dx
    dz_over = (_dec(zas) - _dec(zab)) * lxd / dx
    return dict(dx=dx, dh_over=dh_over, dz_over=dz_over)


def evaluate_w1e_grid_shift(base, refined, shifted, *, coarse_6c=None, context_tech_reasons=(),
                            report_context_reasons=()) -> dict:
    tech = [str(r) for r in context_tech_reasons]
    mech: list[str] = []
    trans: list[str] = []
    names = WAVE1E_GRID_SHIFT_ARMS
    checks = {
        "base": check_w1e_arm("base", base, names["base"]),
        "refined": check_w1e_arm("refined", refined, names["refined"]),
        "shifted": check_w1e_arm("shifted", shifted, names["shifted"]),
    }
    _merge(checks, tech, mech, trans)
    _same_dens_gen([base, refined, shifted], tech, "grid_shift")
    qb, qr, qs = checks["base"]["qc"], checks["refined"]["qc"], checks["shifted"]["qc"]
    p_grid = p_sh = None
    d_phi_g = d_fam_g = rel_t_g = d_phi_s = d_fam_s = rel_t_s = None
    geom = None
    label = False
    if qb is not None and qr is not None and qs is not None:
        digs = {q["pack_digest"] for q in (qb, qr, qs) if q["pack_digest"] is not None}
        if len(digs) != 1:
            tech.append("pack_sha256_mismatch_across_grid_shift")
        for tag, q in (("refined", qr), ("shifted", qs)):
            if qb["t_hold_phys"] is not None and q["t_hold_phys"] is not None:
                if not bm._dec_rel_max_le(qb["t_hold_phys"], q["t_hold_phys"], WAVE1E_THRESHOLDS["hold_time_rel"]):
                    tech.append(f"hold_time_mismatch:base_vs_{tag}")
        pr: list[str] = []
        p_grid = bm._check_pair_achieved_pressure_parity("base", qb["p_info"], "refined", qr["p_info"], pr)
        mech.extend(pr)
        ps: list[str] = []
        p_sh = bm._check_pair_achieved_pressure_parity("base", qb["p_info"], "shifted", qs["p_info"], ps)
        mech.extend(ps)
        d_phi_g, d_fam_g, rel_t_g = _pair_metrics("grid_", qb, qr, WAVE1E_THRESHOLDS["refine"], "b", mech, trans)
        d_phi_s, d_fam_s, rel_t_s = _pair_metrics("shift_", qb, qs, WAVE1E_THRESHOLDS["shift"], "a", mech, trans)
        geom = _shift_geometry(base, shifted, tech)
        if geom is not None and d_phi_s is not None:
            lo, hi = WAVE1E_THRESHOLDS["shift_diag_band"]
            shift_failed = not bm._dec_abs_lt(qb["phi"], qs["phi"], WAVE1E_THRESHOLDS["shift"]["phi"])
            label = bool(shift_failed and Decimal(lo) <= abs(geom["dh_over"]) <= Decimal(hi))
    mech_v, trans_v, sci, outcome = _verdicts(tech, mech, trans)
    three = _three_level_block(
        coarse_6c, checks["base"], checks["refined"], list(context_tech_reasons) + list(report_context_reasons)
    )
    completion, unload, summaries, held = _arm_blocks(checks)
    return dict(
        gate="EVAL_W1E_GRID_SHIFT",
        grid_shift_gate_go=(outcome == _GO),
        outcome_class=outcome,
        mechanical_verdict=mech_v,
        transport_verdict=trans_v,
        dens_gen=WAVE1E_DENS_GEN if not tech else None,
        grid_d_phi_abs=_r5(d_phi_g),
        grid_d_fam_abs=_r5(d_fam_g),
        grid_rel_tau2=_r5(rel_t_g),
        shift_d_phi_abs=_r5(d_phi_s),
        shift_d_fam_abs=_r5(d_fam_s),
        shift_rel_tau2=_r5(rel_t_s),
        dx_um_used=float(geom["dx"]) if geom is not None else None,
        dx_source="base arm d_se_um / cells_per_d_se (registration §2-3; not a hard-coded grid)",
        shift_dh_over_dx8=float(geom["dh_over"]) if geom is not None else None,
        shift_dz_after_load_over_dx8=float(geom["dz_over"]) if geom is not None else None,
        classified_as_8c_height_quantization_hold=label,
        pressure_parity_grid=p_grid,
        pressure_parity_shift=p_sh,
        report_only_three_level=three,
        arm_completion=completion,
        unload_side=unload,
        unload_recontact_hold_arms=held,
        recontact_summaries=summaries,
        recontact_rule=RECONTACT_RULE,
        mechanical_hold_reasons=mech,
        transport_hold_reasons=trans,
        technical_error_reasons=tech,
        scientific_hold_reasons=sci,
        three_dimensional_go=False,
    )


# ---------------------------------------------------------------------------
# EVAL_W1E_SEEDS (arms 1, 5, 6)
# ---------------------------------------------------------------------------
def _stats(vals: list[float]) -> dict:
    arr = np.asarray(vals, dtype=np.float64)
    mean = float(np.mean(arr))
    std = float(np.std(arr, ddof=1))
    return dict(
        mean=round(mean, 5),
        std=round(std, 5),
        min=round(float(np.min(arr)), 5),
        max=round(float(np.max(arr)), 5),
        cv_pct=round(100.0 * std / max(abs(mean), 1e-12), 3),
    )


def evaluate_w1e_multiseed_summary(arms, *, context_tech_reasons=()) -> dict:
    tech = [str(r) for r in context_tech_reasons]
    mech: list[str] = []
    trans: list[str] = []
    checks: dict[str, dict] = {}
    seeds_seen: dict[int, str] = {}
    if not isinstance(arms, list) or len(arms) != 3:
        tech.append(f"expected_3_arms_got_{len(arms) if isinstance(arms, list) else 'invalid'}")
    else:
        for idx, arm in enumerate(arms):
            tag = f"seed_arm_{idx}"
            sd = arm.get("seed") if isinstance(arm, dict) else None
            if not bm._is_strict_nonneg_int(sd) or int(sd) not in WAVE1E_SEED_ARMS:
                tech.append(f"{tag}_unexpected_seed:{sd!r}")
                continue
            sd = int(sd)
            if sd in seeds_seen:
                tech.append(f"{tag}_duplicate_seed:{sd}")
                continue
            seeds_seen[sd] = tag
            checks[tag] = check_w1e_arm(tag, arm, WAVE1E_SEED_ARMS[sd])
        if set(seeds_seen) != set(WAVE1E_SEED_ARMS):
            tech.append(f"incomplete_seed_set:{sorted(seeds_seen)}")
        _same_dens_gen(arms, tech, "seeds")
    _merge(checks, tech, mech, trans)
    ordered = [(sd, checks[seeds_seen[sd]]) for sd in sorted(seeds_seen)]
    digs = {chk["qc"]["pack_digest"] for _, chk in ordered if chk["qc"] is not None and chk["qc"]["pack_digest"] is not None}
    if len(ordered) == 3 and len(digs) != 3:
        tech.append(f"duplicate_pack_sha256_count:{len(digs)}")
    for i in range(len(ordered)):
        for j in range(i + 1, len(ordered)):
            qi, qj = ordered[i][1]["qc"], ordered[j][1]["qc"]
            if qi is None or qj is None:
                continue
            pr: list[str] = []
            bm._check_pair_achieved_pressure_parity(f"s{ordered[i][0]}", qi["p_info"], f"s{ordered[j][0]}", qj["p_info"], pr)
            mech.extend(pr)
    mech_v, trans_v, sci, outcome = _verdicts(tech, mech, trans)

    summary = None
    if not tech and len(ordered) == 3:
        qcs = [chk["qc"] for _, chk in ordered]
        taus = [q["tau2"] for q in qcs if q["tau2"] is not None]
        tau_log = None
        if len(taus) == 3 and all(t > 0.0 for t in taus):
            ln_t = np.log(np.asarray(taus, dtype=np.float64))
            tau_log = dict(
                geom_mean=round(float(np.exp(np.mean(ln_t))), 4),
                ln_std=round(float(np.std(ln_t, ddof=1)), 4),
                max_over_min=round(float(max(taus) / min(taus)), 4),
            )
        held = [chk["expected_name"] for _, chk in ordered if chk["completion_class"] == COMPLETION_RECONTACT_ONLY]
        spr_vals = [chk["unload_side"]["values"].get("springback_pct") for _, chk in ordered]
        a_real = [q["vl"].get("a_real_over_a_am") if isinstance(q["vl"], dict) else None for q in qcs]
        summary = dict(
            dens_gen=WAVE1E_DENS_GEN,
            seeds=[sd for sd, _ in ordered],
            phi_at_target=_stats([q["phi"] for q in qcs]),
            f_am_top_at_target=_stats([q["fam"] for q in qcs]),
            tau2_bulk_fv=_stats(taus) if len(taus) == 3 else None,
            tau2_bulk_fv_log_stats=tau_log,
            springback_pct=(_stats(spr_vals) if (not held and all(v is not None for v in spr_vals)) else None),
            springback_pct_unload_side_status=(UNLOAD_RECONTACT_HOLD if held else UNLOAD_SIDE_REPORT_ONLY),
            springback_pct_held_arms=held,
            ke_am_over_wext_target=_stats([q["ke_am"] for q in qcs]),
            ke_se_over_wext_target=_stats([q["ke_se"] for q in qcs]),
            a_real_over_a_am_diagnostic_only=(_stats([float(v) for v in a_real]) if all(_is_num(v) for v in a_real) else None),
        )
    completion, unload, summaries, held_arms = _arm_blocks(checks)
    return dict(
        gate="EVAL_W1E_SEEDS",
        m3_multiseed_valid=(outcome == _GO),
        outcome_class=outcome,
        mechanical_verdict=mech_v,
        transport_verdict=trans_v,
        summary=summary if outcome == _GO else None,
        diagnostic_summary_if_hold=summary if outcome == _HOLD else None,
        arm_completion=completion,
        unload_side=unload,
        unload_recontact_hold_arms=held_arms,
        recontact_summaries=summaries,
        recontact_rule=RECONTACT_RULE,
        mechanical_hold_reasons=mech,
        transport_hold_reasons=trans,
        technical_error_reasons=tech,
        scientific_hold_reasons=sci,
        three_dimensional_go=False,
    )


# ---------------------------------------------------------------------------
# Report-only arm 8: mu=0 vs mu=0.25 (registration §10 Q3) — never a gate
# ---------------------------------------------------------------------------
def report_w1e_mu00_vs_mu25(arm_mu00, arm_mu25, *, context_tech_reasons=()) -> dict:
    c0 = check_w1e_arm("mu00", arm_mu00, WAVE1E_MU00_ARM)
    c25 = check_w1e_arm("mu25", arm_mu25, WAVE1E_MU00_REFERENCE_ARM)
    unavailable = [str(r) for r in context_tech_reasons] + list(c0["tech_reasons"]) + list(c25["tech_reasons"])
    q0, q25 = c0["qc"], c25["qc"]
    if q0 is not None and q25 is not None and q0["pack_digest"] is not None and q0["pack_digest"] != q25["pack_digest"]:
        unavailable.append("pack_sha256_mismatch_mu00_vs_mu25")
    differences = None
    info_notes: list[str] = []
    if not unavailable:
        d = {}
        for key, qk in (("phi", "phi"), ("fam", "fam")):
            if q0[qk] is not None and q25[qk] is not None:
                diff = _dec(q0[qk]) - _dec(q25[qk])
                d[f"d_{key}"] = round(float(diff), 6)
                d[f"d_{key}_abs"] = round(float(abs(diff)), 6)
        d["tau2_mu00"] = q0["tau2"]
        d["tau2_mu25"] = q25["tau2"]
        if q0["tau2"] is not None and q25["tau2"] is not None:
            d["d_tau2"] = round(float(_dec(q0["tau2"]) - _dec(q25["tau2"])), 6)
            d["rel_tau2_vs_mu25"] = round(float(abs(_dec(q0["tau2"]) - _dec(q25["tau2"])) / _dec(q25["tau2"])), 6)
        d["ke_am_over_wext_mu00"] = q0["ke_am"]
        d["ke_am_over_wext_mu25"] = q25["ke_am"]
        d["pressure_parity_informational"] = bm._check_pair_achieved_pressure_parity(
            "mu00", q0["p_info"], "mu25", q25["p_info"], info_notes
        )
        differences = d
    if arm_mu00 is None and not context_tech_reasons:
        status = "MISSING"
    else:
        status = "OK" if not unavailable else "UNAVAILABLE"
    return dict(
        report="REPORT_W1E_MU00_VS_MU25",
        report_only=True,
        used_in_gate=False,
        role="report_only_mu00 (registration §10 Q3): friction reference at 8c; never enters a gate",
        status=status,
        arm_mu00_name=c0["name"],
        arm_mu25_name=c25["name"],
        completion=dict(
            mu00=dict(completion_class=c0["completion_class"], unload_side_status=c0["unload_side_status"]),
            mu25=dict(completion_class=c25["completion_class"], unload_side_status=c25["unload_side_status"]),
        ),
        mu00_mechanical_hold_reasons=list(c0["mech_hold_reasons"]),
        mu00_transport_hold_reasons=list(c0["trans_hold_reasons"]),
        informational_notes=info_notes,
        unavailable_reasons=unavailable,
        differences=differences,
        unload_side=dict(mu00=c0["unload_side"], mu25=c25["unload_side"]),
        recontact_summaries=dict(mu00=c0["recontact_summary"], mu25=c25["recontact_summary"]),
        note="differences = mu=0 minus mu=0.25 (development data, report-only)",
    )


# ---------------------------------------------------------------------------
# Bundle: arm set (missing / extra / duplicate / bad) + all gates + report-only blocks
# ---------------------------------------------------------------------------
def index_w1e_receipts(items) -> dict:
    """items = [(source_label, receipt)].  Duplicated names are removed from by_name (ambiguous)."""
    by_name: dict[str, dict] = {}
    counts: dict[str, int] = {}
    extra: list[str] = []
    bad: list[str] = []
    reasons: list[str] = []
    for item in items if isinstance(items, (list, tuple)) else []:
        if not (isinstance(item, (list, tuple)) and len(item) == 2):
            bad.append(repr(item)[:60])
            reasons.append("bad_item:not_a_(source,receipt)_pair")
            continue
        src, rec = item
        if not isinstance(rec, dict):
            bad.append(str(src))
            reasons.append(f"bad_receipt:{src}:not_a_dict")
            continue
        nm = rec.get("name")
        if not isinstance(nm, str) or not nm:
            bad.append(str(src))
            reasons.append(f"bad_receipt:{src}:name_missing")
            continue
        if nm not in WAVE1E_REGISTERED_ARMS:
            extra.append(nm)
            reasons.append(f"extra_arm:{nm}@{src}")
            continue
        counts[nm] = counts.get(nm, 0) + 1
        by_name[nm] = rec
    if not isinstance(items, (list, tuple)):
        reasons.append("bad_items:not_a_list")
    duplicate = sorted(nm for nm, c in counts.items() if c > 1)
    for nm in duplicate:
        by_name.pop(nm, None)
    missing = [nm for nm in WAVE1E_REGISTERED_ARMS if nm not in counts]
    present = [nm for nm in WAVE1E_REGISTERED_ARMS if nm in by_name]
    return dict(by_name=by_name, present=present, missing=missing, extra=extra, duplicate=duplicate, bad=bad,
                bundle_tech_reasons=reasons)


def _arm_problems(idx: dict, names) -> list[str]:
    out = []
    for nm in names:
        if nm in idx["duplicate"]:
            out.append(f"duplicate_arm:{nm}")
        elif nm in idx["missing"]:
            out.append(f"missing_arm:{nm}")
    return out


def evaluate_w1e_bundle(items, plan, *, extra_bundle_reasons=()) -> dict:
    """All Wave 1E evaluations from one set of receipts.  Bundle-level problems (plan contract, extra or
    unreadable receipts) make every gate TECH_ERROR; a missing / duplicated gate arm makes the gates that use it
    TECH_ERROR; report-only arms (7, 8) only ever change their own report blocks."""
    plan_problems = check_plan_contract(plan)
    idx = index_w1e_receipts(items)
    by = idx["by_name"]
    bundle_tech = [f"plan_contract:{p}" for p in plan_problems] + list(idx["bundle_tech_reasons"]) + [
        str(r) for r in extra_bundle_reasons
    ]
    nv, nvh = WAVE1E_QS_PAIR
    qs = evaluate_w1e_quasistatic_gate(
        by.get(nv), by.get(nvh), context_tech_reasons=bundle_tech + _arm_problems(idx, WAVE1E_QS_PAIR)
    )
    g = WAVE1E_GRID_SHIFT_ARMS
    c6 = WAVE1E_COARSE_6C_ARM
    grid = evaluate_w1e_grid_shift(
        by.get(g["base"]), by.get(g["refined"]), by.get(g["shifted"]),
        coarse_6c=by.get(c6),
        context_tech_reasons=bundle_tech + _arm_problems(idx, g.values()),
        report_context_reasons=[r for r in _arm_problems(idx, [c6]) if r.startswith("duplicate_arm:")],
    )
    seed_names = [WAVE1E_SEED_ARMS[s] for s in sorted(WAVE1E_SEED_ARMS)]
    seeds = evaluate_w1e_multiseed_summary(
        [by.get(n) for n in seed_names], context_tech_reasons=bundle_tech + _arm_problems(idx, seed_names)
    )
    mu00_ctx = bundle_tech + _arm_problems(idx, [WAVE1E_MU00_REFERENCE_ARM]) + [
        r for r in _arm_problems(idx, [WAVE1E_MU00_ARM]) if r.startswith("duplicate_arm:")
    ]
    mu00 = report_w1e_mu00_vs_mu25(by.get(WAVE1E_MU00_ARM), by.get(WAVE1E_MU00_REFERENCE_ARM), context_tech_reasons=mu00_ctx)
    records = {}
    for nm in WAVE1E_REGISTERED_ARMS:
        if nm in by:
            chk = check_w1e_arm(nm, by[nm], nm)
            records[nm] = dict(
                presence="PRESENT",
                report_only=WAVE1E_REGISTERED_ARMS[nm]["report_only"],
                completion_class=chk["completion_class"],
                unload_side_status=chk["unload_side_status"],
                technical_error_reasons=list(chk["tech_reasons"]),
                recontact_summary=chk["recontact_summary"],
            )
        else:
            records[nm] = dict(
                presence="DUPLICATE" if nm in idx["duplicate"] else "MISSING",
                report_only=WAVE1E_REGISTERED_ARMS[nm]["report_only"],
                completion_class=None,
                unload_side_status=None,
                technical_error_reasons=[],
                recontact_summary=None,
            )
    return dict(
        label=WAVE1E_LABEL,
        physics_result=False,
        stage3_go=False,
        three_dimensional_go=False,
        number_tag=WAVE1E_NUMBER_TAG,
        recontact_rule=RECONTACT_RULE,
        auto_rerun_on_recontact=False,
        plan_check=dict(problems=plan_problems),
        arm_set=dict(
            present=idx["present"], missing=idx["missing"], extra=idx["extra"], duplicate=idx["duplicate"],
            bad=idx["bad"], tech_reasons=bundle_tech,
        ),
        quasistatic_verdict=qs,
        grid_shift_verdict=grid,
        multiseed_summary=seeds,
        report_only_mu00_vs_mu25=mu00,
        arm_records=records,
    )


# ---------------------------------------------------------------------------
# VERIFY_WAVE1E_ARM (JSON + NPZ cross-binding; rule (나); never a re-run on recontact)
# ---------------------------------------------------------------------------
def verify_wave1e_arm_bundle(arm_name: str, json_path, npz_path) -> dict:
    out = dict(
        verified=False,
        arm_name=arm_name,
        completion_class=COMPLETION_TECH,
        unload_side_status=UNLOAD_SIDE_TECH,
        recontact_only_incomplete=False,
        auto_rerun_on_recontact=False,
        dens_gen=None,
        state_npz_sha256=None,
        fail_reasons=[],
        recontact_summary=None,
    )
    reasons = out["fail_reasons"]
    if arm_name not in WAVE1E_REGISTERED_ARMS:
        reasons.append(f"unregistered_arm_name:{arm_name!r}")
        return out
    spec = WAVE1E_REGISTERED_ARMS[arm_name]
    jp, npp = Path(json_path), Path(npz_path)
    if not jp.is_file() or jp.stat().st_size == 0:
        reasons.append("missing_or_empty_json")
    if not npp.is_file() or npp.stat().st_size == 0:
        reasons.append("missing_or_empty_npz")
    if reasons:
        return out
    try:
        arm = json.loads(jp.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 — any parse failure is a technical failure
        reasons.append(f"corrupt_json:{exc}")
        return out
    if not isinstance(arm, dict):
        reasons.append("json_root_not_dict")
        return out
    _check_w1e_registered_role("arm", arm, arm_name, reasons)
    comp = classify_arm_completion("arm", arm)
    reasons.extend(comp["tech_reasons"])
    bm._validate_pack_sha256_strict(arm.get("pack_sha256"), "arm", reasons)
    actual_sha = bm._sha256_file_hex(npp)
    out["state_npz_sha256"] = actual_sha
    if arm.get("state_npz_sha256") != actual_sha:
        reasons.append(f"state_npz_sha256_mismatch:receipt={arm.get('state_npz_sha256')!r}_actual={actual_sha}")
    z_after = bm._extract_finite_float(arm, "z_after_load_box", "arm", reasons)
    z_l = bm._extract_finite_float(arm, "z_bed_load_um", "arm", reasons)
    z_u = bm._extract_finite_float(arm, "z_bed_unload_um", "arm", reasons)
    spr = bm._extract_finite_float(arm, "springback_pct", "arm", reasons)
    try:
        with np.load(npp, allow_pickle=False) as zf:
            files = set(zf.files)
            for k in ("se_pts_load", "se_gids", "z_floor_box", "z_after_load", "z_bed_ul_um", "pack_sha256",
                      "arm_name", "seed", "am_model", "dens_gen", "rho_am_rel", "se_vol_frac_target",
                      "se_vol_frac_realized", "cells_per_d_se", "mu_am_se", "platen_mach", "grid_origin_shift_dx"):
                if k not in files:
                    reasons.append(f"npz_missing:{k}")
            if "dens_gen" in files and str(zf["dens_gen"]) != WAVE1E_DENS_GEN:
                reasons.append(f"npz_dens_gen_mismatch:{str(zf['dens_gen'])!r}")
            if "pack_sha256" in files and str(zf["pack_sha256"]) != str(arm.get("pack_sha256")):
                reasons.append("npz_pack_sha256_mismatch")
            if "arm_name" in files and str(zf["arm_name"]) != arm_name:
                reasons.append(f"npz_arm_name_mismatch:{str(zf['arm_name'])!r}!={arm_name!r}")
            if "am_model" in files and str(zf["am_model"]) != WAVE1E_COMMON_SPEC["am_model"]:
                reasons.append(f"npz_am_model_mismatch:{str(zf['am_model'])!r}")
            if "seed" in files and int(zf["seed"][0]) != spec["seed"]:
                reasons.append("npz_seed_mismatch")
            if "cells_per_d_se" in files and int(zf["cells_per_d_se"][0]) != spec["cells_per_d_se"]:
                reasons.append("npz_cells_per_d_se_mismatch")
            if "mu_am_se" in files and abs(float(zf["mu_am_se"][0]) - spec["mu_am_se"]) > 1e-9:
                reasons.append("npz_mu_am_se_mismatch")
            if "platen_mach" in files and abs(float(zf["platen_mach"][0]) - spec["platen_mach"]) > 1e-12:
                reasons.append("npz_platen_mach_mismatch")
            if "grid_origin_shift_dx" in files:
                sh = [float(v) for v in np.asarray(zf["grid_origin_shift_dx"]).ravel()]
                if len(sh) != 3 or any(abs(a - b) > 1e-9 for a, b in zip(sh, spec["shift_dx"])):
                    reasons.append("npz_grid_origin_shift_dx_mismatch")
            if "z_after_load" in files and z_after is not None:
                if abs(float(zf["z_after_load"][0]) - z_after) > 2e-6:
                    reasons.append("npz_z_after_load_mismatch")
            if "z_bed_ul_um" in files and z_u is not None:
                if abs(float(zf["z_bed_ul_um"][0]) - z_u) > 6e-5:
                    reasons.append("npz_z_bed_ul_um_mismatch")
    except Exception as exc:  # noqa: BLE001 — unreadable npz = technical failure
        reasons.append(f"corrupt_npz:{exc}")
    if z_l is not None and z_u is not None and spr is not None:
        if z_l <= 0.0:
            reasons.append("nonpositive:arm.z_bed_load_um")
        elif abs(100.0 * (z_u - z_l) / z_l - spr) > 0.02:
            reasons.append(f"springback_height_mismatch:got={spr}_recomp={100.0 * (z_u - z_l) / z_l:.4f}")
    out.update(
        verified=(len(reasons) == 0),
        completion_class=comp["completion_class"],
        unload_side_status=comp["unload_side_status"],
        recontact_only_incomplete=(comp["completion_class"] == COMPLETION_RECONTACT_ONLY),
        dens_gen=arm.get("dens_gen"),
        recontact_summary=recontact_trace_summary(arm),
    )
    return out


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def _load_receipt_file(path):
    p = Path(path)
    try:
        return json.loads(p.read_text(encoding="utf-8")), None
    except (OSError, ValueError) as exc:
        return None, f"unreadable_receipt:{p.name}:{exc.__class__.__name__}"


def _plan_context(plan_path) -> tuple[list[str], list[str]]:
    _plan, problems = load_plan(plan_path)
    return problems, [f"plan_contract:{p}" for p in problems]


def _emit(payload: dict, out_path) -> None:
    txt = json.dumps(payload, indent=2, ensure_ascii=False)
    if out_path:
        op = Path(out_path)
        op.parent.mkdir(parents=True, exist_ok=True)
        op.write_text(txt + "\n", encoding="utf-8")
    print(txt)


def _payload(**kw) -> dict:
    return dict(label=WAVE1E_LABEL, physics_result=False, stage3_go=False, three_dimensional_go=False,
                number_tag=WAVE1E_NUMBER_TAG, **kw)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Wave 1E (8c base, lab20261014, Mach 0.0025) M3 full_mpm evaluator")
    sub = p.add_subparsers(dest="cmd", required=True)
    plan_help = "plan.json (default: the registered docs/data/suyoung_3d_wave1e_ibb_20261208/plan.json)"

    va = sub.add_parser("VERIFY_WAVE1E_ARM", help="JSON + NPZ verification of one arm (rule (나))")
    va.add_argument("--arm-name", required=True, choices=tuple(WAVE1E_REGISTERED_ARMS))
    va.add_argument("--json", type=Path, required=True)
    va.add_argument("--npz", type=Path, required=True)
    va.add_argument("--plan", type=Path, default=None, help=plan_help)

    eq = sub.add_parser("EVAL_W1E_QS", help="arm 1 vs arm 2 speed-halving gate")
    eq.add_argument("--arm-v", type=Path, required=True)
    eq.add_argument("--arm-vhalf", type=Path, required=True)
    eq.add_argument("--plan", type=Path, default=None, help=plan_help)
    eq.add_argument("--out", type=Path, default=None)

    eg = sub.add_parser("EVAL_W1E_GRID_SHIFT", help="8c->10c refinement + 8c 0.5 dx shift (+ report-only 6c)")
    eg.add_argument("--base", type=Path, required=True)
    eg.add_argument("--refined", type=Path, required=True)
    eg.add_argument("--shifted", type=Path, required=True)
    eg.add_argument("--coarse-6c", type=Path, default=None)
    eg.add_argument("--plan", type=Path, default=None, help=plan_help)
    eg.add_argument("--out", type=Path, default=None)

    es = sub.add_parser("EVAL_W1E_SEEDS", help="arms 1, 5, 6 dispersion summary")
    es.add_argument("--arms", type=Path, nargs="+", required=True)
    es.add_argument("--plan", type=Path, default=None, help=plan_help)
    es.add_argument("--out", type=Path, default=None)

    em = sub.add_parser("REPORT_W1E_MU00", help="report-only arm 8 (mu=0) vs arm 1 (mu=0.25)")
    em.add_argument("--mu00", type=Path, required=True)
    em.add_argument("--mu25", type=Path, required=True)
    em.add_argument("--plan", type=Path, default=None, help=plan_help)
    em.add_argument("--out", type=Path, default=None)

    ea = sub.add_parser("EVAL_W1E_ALL", help="all gates + report-only blocks from the receipt files (file stem = arm name)")
    ea.add_argument("--receipts", type=Path, nargs="+", required=True)
    ea.add_argument("--plan", type=Path, default=None, help=plan_help)
    ea.add_argument("--out", type=Path, default=None)

    args = p.parse_args(argv)
    plan_problems, plan_ctx = _plan_context(args.plan)

    if args.cmd == "VERIFY_WAVE1E_ARM":
        res = verify_wave1e_arm_bundle(args.arm_name, args.json, args.npz)
        if plan_problems:
            res["fail_reasons"].extend(plan_ctx)
            res["verified"] = False
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["verified"] else 1

    if args.cmd == "EVAL_W1E_QS":
        av, e1 = _load_receipt_file(args.arm_v)
        avh, e2 = _load_receipt_file(args.arm_vhalf)
        ctx = plan_ctx + [e for e in (e1, e2) if e]
        res = evaluate_w1e_quasistatic_gate(av, avh, context_tech_reasons=ctx)
        _emit(_payload(plan_problems=plan_problems, quasistatic_verdict=res), args.out)
        return 0 if res["m3_quasistatic_go"] else 1

    if args.cmd == "EVAL_W1E_GRID_SHIFT":
        b, e1 = _load_receipt_file(args.base)
        r, e2 = _load_receipt_file(args.refined)
        s, e3 = _load_receipt_file(args.shifted)
        c6, e4 = _load_receipt_file(args.coarse_6c) if args.coarse_6c else (None, None)
        ctx = plan_ctx + [e for e in (e1, e2, e3) if e]
        res = evaluate_w1e_grid_shift(b, r, s, coarse_6c=c6, context_tech_reasons=ctx,
                                      report_context_reasons=[e4] if e4 else [])
        _emit(_payload(plan_problems=plan_problems, grid_shift_verdict=res), args.out)
        return 0 if res["grid_shift_gate_go"] else 1

    if args.cmd == "EVAL_W1E_SEEDS":
        loaded = [_load_receipt_file(fp) for fp in args.arms]
        ctx = plan_ctx + [e for _, e in loaded if e]
        res = evaluate_w1e_multiseed_summary([a for a, _ in loaded], context_tech_reasons=ctx)
        _emit(_payload(plan_problems=plan_problems, multiseed_summary=res), args.out)
        return 0 if res["m3_multiseed_valid"] else 1

    if args.cmd == "REPORT_W1E_MU00":
        m0, e1 = _load_receipt_file(args.mu00)
        m25, e2 = _load_receipt_file(args.mu25)
        ctx = plan_ctx + [e for e in (e1, e2) if e]
        res = report_w1e_mu00_vs_mu25(m0, m25, context_tech_reasons=ctx)
        _emit(_payload(plan_problems=plan_problems, report_only_mu00_vs_mu25=res), args.out)
        return 0 if res["status"] == "OK" else 1

    if args.cmd == "EVAL_W1E_ALL":
        items = []
        extra = []
        for fp in args.receipts:
            rec, err = _load_receipt_file(fp)
            if err:
                extra.append(err)
            elif isinstance(rec, dict) and rec.get("name") != Path(fp).stem:
                extra.append(f"receipt_name_vs_file_stem_mismatch:{Path(fp).name}:{rec.get('name')!r}")
            items.append((str(Path(fp).name), rec))
        plan, probs = load_plan(args.plan)
        if plan is None:
            extra.extend(f"plan_contract:{pr}" for pr in probs)
        res = evaluate_w1e_bundle(items, plan, extra_bundle_reasons=extra)
        _emit(res, args.out)
        outcomes = [res[k]["outcome_class"] for k in ("quasistatic_verdict", "grid_shift_verdict", "multiseed_summary")]
        if _TECH in outcomes:
            return 2
        return 0 if all(o == _GO for o in outcomes) else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
