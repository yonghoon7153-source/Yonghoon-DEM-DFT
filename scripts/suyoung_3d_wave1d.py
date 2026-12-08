#!/usr/bin/env python3
"""Wave 1D — Model 3 (full_mpm) Qualification Module (Mach 0.0025 + lab20261014 density).

DEVELOPMENT_DATA_ONLY (physics_result=False, stage3_go=False, three_dimensional_go=False).
Isolated from Wave 1C specs & evaluators in scripts/suyoung_3d_am_benchmark.py (C2 hybrid layout).

Implements Claude conditional PRE_GPU_GO (2026-12-07) requirements:
  - A-1..A-4: Reads canonical lab20261014 densities exclusively from scripts/additives.py;
              rejects missing, non-lab20261014, or mixed-generation receipts/NPZs as TECH_ERROR.
  - B-1/B-2:  Preserves mu=0.0 half-speed pair (v0025/v00125) as pre-registered report-only
              friction control plus optional v005 3-point velocity-exponent arm; computes
              KE_AM reduction ratio, velocity exponent, and non-inertial sliding indicator.
  - C1:       Option A RVE (20x20x18 um, 16 AM, 2555 SE, 80:20 wt% -> 42.51 vol% SE).
  - C3:       Unchanged strict Decimal thresholds (0.5 dx |dPhi| < 0.005, 6c->8c |dPhi| < 0.01,
              |df_AM| < 0.05/0.03, rel_tau2 < 0.05/0.10, 0 <= KE/W_ext < 0.01); splits reporting
              into mechanical_verdict vs transport_verdict (three_dimensional_go stays False);
              computes shift dh/dx & dz_after_load/dx diagnostics and 8c_sh05 diagnostic check;
              reports tau2 geometric mean & sample std of ln(tau2) alongside arithmetic CV%.
"""
from __future__ import annotations

import argparse
from decimal import Decimal
import json
import math
from pathlib import Path
import sys

import numpy as np

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

import additives  # noqa: E402
import suyoung_3d_am_benchmark as bm  # noqa: E402

WAVE1D_LABEL_DEFAULT = "DEVELOPMENT_DATA_ONLY / WAVE1D_M3_LAB20261014"
WAVE1D_DENS_GEN = "lab20261014"


def _lab_dens_info() -> dict:
    """Read canonical lab20261014 densities exclusively from scripts/additives.py (A-1)."""
    rec = additives.dens_record(WAVE1D_DENS_GEN)
    rho_am = float(rec["dens_g_cm3"]["AM"])
    rho_se = float(rec["dens_g_cm3"]["SE"])
    rho_am_rel = rho_am / rho_se
    se_vol_frac_target = (0.20 / rho_se) / (0.80 / rho_am + 0.20 / rho_se)
    return dict(
        dens_record=rec,
        rho_am=rho_am,
        rho_se=rho_se,
        rho_am_rel=rho_am_rel,
        se_vol_frac_target=se_vol_frac_target,
    )


WAVE1D_COMMON_SPEC = dict(
    am_model="full_mpm",
    am_vox_source="deformed_mpm_points",
    box_um=(20.0, 20.0, 18.0),
    d_am_um=6.0,
    d_se_um=1.0,
    am_wt_frac=0.80,
    n_am=16,
    n_se=2555,
    target_gpa=0.30,
    mu_se_se=0.0,
    mu_am_am=0.25,
    e_se_gpa=22.06,
    nu_se=0.36,
    sigma_y_se_gpa=0.30,
    e_am_gpa=140.0,
    nu_am=0.25,
    damp_load_dev_zeta=0.0,
    damp_unload_zeta=0.05,
    k_am=4,
    k_se=8,
    n_fields=12,
    k_se_by_seed={101: 8, 202: 8, 303: 8},
    dens_gen=WAVE1D_DENS_GEN,
)

# Registered 10-arm Wave 1D matrix (Option A: 20x20x18 um, 16-AM, lab20261014)
WAVE1D_REGISTERED_ARMS = {
    "w1d_m3_mu25_v0025_s101": dict(mu_am_se=0.25, platen_mach=0.0025, cells_per_d_se=6, shift_dx=(0.0, 0.0, 0.0), seed=101, role="primary_base"),
    "w1d_m3_mu25_v00125_s101": dict(mu_am_se=0.25, platen_mach=0.00125, cells_per_d_se=6, shift_dx=(0.0, 0.0, 0.0), seed=101, role="primary_qs_vhalf"),
    "w1d_m3_mu00_v0025_s101": dict(mu_am_se=0.0, platen_mach=0.0025, cells_per_d_se=6, shift_dx=(0.0, 0.0, 0.0), seed=101, role="control_mu00_base"),
    "w1d_m3_mu00_v00125_s101": dict(mu_am_se=0.0, platen_mach=0.00125, cells_per_d_se=6, shift_dx=(0.0, 0.0, 0.0), seed=101, role="control_mu00_vhalf"),
    "w1d_m3_mu00_v005_s101": dict(mu_am_se=0.0, platen_mach=0.005, cells_per_d_se=6, shift_dx=(0.0, 0.0, 0.0), seed=101, role="diag_mu00_3pt_v005"),
    "w1d_m3_mu25_v0025_6c_sh05": dict(mu_am_se=0.25, platen_mach=0.0025, cells_per_d_se=6, shift_dx=(0.5, 0.5, 0.5), seed=101, role="primary_shift_6c"),
    "w1d_m3_mu25_v0025_8c": dict(mu_am_se=0.25, platen_mach=0.0025, cells_per_d_se=8, shift_dx=(0.0, 0.0, 0.0), seed=101, role="primary_grid_8c"),
    "w1d_m3_mu25_v0025_8c_sh05": dict(mu_am_se=0.25, platen_mach=0.0025, cells_per_d_se=8, shift_dx=(0.5, 0.5, 0.5), seed=101, role="diag_shift_8c"),
    "w1d_m3_mu25_v0025_s202": dict(mu_am_se=0.25, platen_mach=0.0025, cells_per_d_se=6, shift_dx=(0.0, 0.0, 0.0), seed=202, role="primary_seed_202"),
    "w1d_m3_mu25_v0025_s303": dict(mu_am_se=0.25, platen_mach=0.0025, cells_per_d_se=6, shift_dx=(0.0, 0.0, 0.0), seed=303, role="primary_seed_303"),
}

# Pre-registered QS pairs: role -> (arm_v, arm_vhalf, pair_role_class)
WAVE1D_QS_REGISTERED_PAIRS = {
    "primary_mu25": ("w1d_m3_mu25_v0025_s101", "w1d_m3_mu25_v00125_s101", "primary_gate"),
    "control_mu00": ("w1d_m3_mu00_v0025_s101", "w1d_m3_mu00_v00125_s101", "report_only_friction_control"),
    "aux_mu00_v005_v0025": ("w1d_m3_mu00_v005_s101", "w1d_m3_mu00_v0025_s101", "report_only_velocity_exponent"),
}


def _check_w1d_scope_labels(tag: str, arm: dict, tech_reasons: list[str]) -> None:
    lbl = arm.get("label")
    if lbl != WAVE1D_LABEL_DEFAULT:
        tech_reasons.append(f"{tag}_label_not_wave1d:{lbl!r}!={WAVE1D_LABEL_DEFAULT!r}")
    for k in ("physics_result", "stage3_go", "three_dimensional_go"):
        if arm.get(k) is not False:
            tech_reasons.append(f"{tag}_{k}_not_false:{arm.get(k)!r}")


def _check_w1d_density_gen(tag: str, arm: dict, tech_reasons: list[str]) -> None:
    """Fail-closed A-4 density generation guard (rejects missing, non-lab20261014, or mismatched values)."""
    info = _lab_dens_info()
    exp_rec = info["dens_record"]
    got_gen = arm.get("dens_gen")
    if got_gen is None:
        tech_reasons.append(f"missing:{tag}.dens_gen")
        return
    if got_gen != WAVE1D_DENS_GEN:
        tech_reasons.append(f"{tag}_dens_gen_mismatch:got={got_gen!r}_expected={WAVE1D_DENS_GEN!r}")
    got_map = arm.get("dens_g_cm3")
    if not isinstance(got_map, dict):
        tech_reasons.append(f"missing_or_invalid:{tag}.dens_g_cm3")
    else:
        for ph in ("AM", "SE"):
            v = got_map.get(ph)
            if not (isinstance(v, (int, float)) and not isinstance(v, bool) and abs(float(v) - float(exp_rec["dens_g_cm3"][ph])) <= 1e-9):
                tech_reasons.append(f"{tag}_dens_g_cm3_{ph}_mismatch:got={v!r}_expected={exp_rec['dens_g_cm3'][ph]!r}")
    got_carried = arm.get("dens_carried_from_gen1")
    if got_carried != exp_rec["dens_carried_from_gen1"]:
        tech_reasons.append(f"{tag}_dens_carried_from_gen1_mismatch")

    rho_got = bm._extract_finite_float(arm, "rho_am_rel", tag, tech_reasons)
    if rho_got is not None and abs(rho_got - info["rho_am_rel"]) > 1e-4:
        tech_reasons.append(f"{tag}_rho_am_rel_mismatch:got={rho_got}_expected={info['rho_am_rel']:.5f}")

    for k in ("se_vol_frac_target", "se_vol_frac_realized"):
        v = bm._extract_finite_float(arm, k, tag, tech_reasons)
        if v is not None and abs(v - info["se_vol_frac_target"]) > 5e-3:
            tech_reasons.append(f"{tag}_{k}_out_of_band:got={v}_expected={info['se_vol_frac_target']:.5f}")


def _check_w1d_registered_role(
    tag: str,
    arm: dict,
    vl: dict,
    expected_arm_name: str,
    tech_reasons: list[str],
    *,
    require_exact_name: bool = False,
) -> None:
    spec = WAVE1D_REGISTERED_ARMS.get(expected_arm_name)
    if spec is None:
        tech_reasons.append(f"{tag}_unknown_wave1d_role:{expected_arm_name!r}")
        return
    _check_w1d_scope_labels(tag, arm, tech_reasons)
    _check_w1d_density_gen(tag, arm, tech_reasons)

    name_got = arm.get("name")
    if not isinstance(name_got, str) or not name_got.strip():
        tech_reasons.append(f"missing:{tag}.name")
    elif require_exact_name and name_got != expected_arm_name:
        tech_reasons.append(f"{tag}_name_mismatch:got={name_got!r}_expected={expected_arm_name!r}")
    elif name_got in WAVE1D_REGISTERED_ARMS and name_got != expected_arm_name:
        tech_reasons.append(f"{tag}_registered_name_role_mismatch:got={name_got!r}_expected={expected_arm_name!r}")

    if arm.get("am_model") != WAVE1D_COMMON_SPEC["am_model"]:
        tech_reasons.append(f"{tag}_am_model_not_registered:{arm.get('am_model')!r}")
    if vl.get("am_vox_source") != WAVE1D_COMMON_SPEC["am_vox_source"]:
        tech_reasons.append(f"{tag}_am_vox_source_not_registered:{vl.get('am_vox_source')!r}")

    if not bm._is_strict_nonneg_int(arm.get("n_am"), expected=WAVE1D_COMMON_SPEC["n_am"]):
        tech_reasons.append(f"{tag}_n_am_not_registered:{arm.get('n_am')!r}")
    if not bm._is_strict_nonneg_int(arm.get("n_se"), expected=WAVE1D_COMMON_SPEC["n_se"]):
        tech_reasons.append(f"{tag}_n_se_not_registered:{arm.get('n_se')!r}!={WAVE1D_COMMON_SPEC['n_se']}")
    if not bm._is_strict_nonneg_int(arm.get("k_am"), expected=WAVE1D_COMMON_SPEC["k_am"]):
        tech_reasons.append(f"{tag}_k_am_not_registered:{arm.get('k_am')!r}")
    if not bm._is_strict_nonneg_int(arm.get("k_se"), expected=WAVE1D_COMMON_SPEC["k_se"]):
        tech_reasons.append(f"{tag}_k_se_not_registered:{arm.get('k_se')!r}")
    if not bm._is_strict_nonneg_int(arm.get("n_fields"), expected=WAVE1D_COMMON_SPEC["n_fields"]):
        tech_reasons.append(f"{tag}_n_fields_not_registered:{arm.get('n_fields')!r}")

    if not bm._is_strict_nonneg_int(arm.get("seed"), expected=spec["seed"]):
        tech_reasons.append(f"{tag}_seed_not_registered:{arm.get('seed')!r}!={spec['seed']}")
    if not bm._is_strict_nonneg_int(arm.get("cells_per_d_se"), expected=spec["cells_per_d_se"]):
        tech_reasons.append(f"{tag}_cells_not_registered:{arm.get('cells_per_d_se')!r}!={spec['cells_per_d_se']}")

    sh = bm._parse_explicit_receipt_shift_dx(arm, f"{tag}_role", tech_reasons)
    if sh is not None and any(abs(sh[i] - spec["shift_dx"][i]) > 1e-6 for i in range(3)):
        tech_reasons.append(f"{tag}_shift_not_registered:{sh}!={spec['shift_dx']}")

    box = arm.get("box_um")
    if not (
        isinstance(box, (list, tuple))
        and len(box) == 3
        and all(isinstance(v, (int, float)) and not isinstance(v, bool) and abs(float(v) - exp_v) <= 1e-6 for v, exp_v in zip(box, WAVE1D_COMMON_SPEC["box_um"]))
    ):
        tech_reasons.append(f"{tag}_box_um_not_registered:{box!r}")

    for k, exp_v in (
        ("mu_am_se", spec["mu_am_se"]),
        ("platen_mach", spec["platen_mach"]),
        ("d_am_um", WAVE1D_COMMON_SPEC["d_am_um"]),
        ("d_se_um", WAVE1D_COMMON_SPEC["d_se_um"]),
        ("target_gpa", WAVE1D_COMMON_SPEC["target_gpa"]),
        ("mu_se_se", WAVE1D_COMMON_SPEC["mu_se_se"]),
        ("mu_am_am", WAVE1D_COMMON_SPEC["mu_am_am"]),
        ("e_se_gpa", WAVE1D_COMMON_SPEC["e_se_gpa"]),
        ("nu_se", WAVE1D_COMMON_SPEC["nu_se"]),
        ("sigma_y_se_gpa", WAVE1D_COMMON_SPEC["sigma_y_se_gpa"]),
        ("e_am_gpa", WAVE1D_COMMON_SPEC["e_am_gpa"]),
        ("nu_am", WAVE1D_COMMON_SPEC["nu_am"]),
        ("damp_load_dev_zeta", WAVE1D_COMMON_SPEC["damp_load_dev_zeta"]),
        ("damp_unload_zeta", WAVE1D_COMMON_SPEC["damp_unload_zeta"]),
    ):
        got_v = bm._extract_finite_float(arm, k, f"{tag}_role", tech_reasons)
        if got_v is not None and abs(got_v - exp_v) > 1e-9:
            tech_reasons.append(f"{tag}_{k}_not_registered:{got_v}!={exp_v}")

    clk_exp = bm.compute_3way_physical_clock_schedule(
        am_model=WAVE1D_COMMON_SPEC["am_model"],
        lx_um=WAVE1D_COMMON_SPEC["box_um"][0],
        d_se_um=WAVE1D_COMMON_SPEC["d_se_um"],
        cells_per_d_se=spec["cells_per_d_se"],
        e_se_gpa=WAVE1D_COMMON_SPEC["e_se_gpa"],
        nu_se=WAVE1D_COMMON_SPEC["nu_se"],
        e_am_gpa=WAVE1D_COMMON_SPEC["e_am_gpa"],
        nu_am=WAVE1D_COMMON_SPEC["nu_am"],
        platen_mach=spec["platen_mach"],
        dens_gen=WAVE1D_DENS_GEN,
    )
    vw_exp = float(clk_exp["v_wall"])
    vw_got = bm._extract_finite_float(arm, "v_wall", f"{tag}_role", tech_reasons)
    if vw_got is not None:
        if vw_got <= 0.0:
            tech_reasons.append(f"nonpositive:{tag}_role.v_wall")
        elif not bm._dec_rel_max_le(vw_got, vw_exp, "0.0001"):
            tech_reasons.append(f"{tag}_v_wall_not_registered:got={vw_got:.10g}_expected={vw_exp:.10g}")


def _check_w1d_arm_qc(
    tag: str,
    arm: dict,
    tech_reasons: list[str],
    mech_hold_reasons: list[str],
    trans_hold_reasons: list[str],
) -> dict:
    """Common per-arm QC separated into technical, mechanical-hold, and transport-hold reasons."""
    vl = arm.get("voxel_load")
    if not isinstance(vl, dict):
        tech_reasons.append(f"missing_or_invalid:{tag}.voxel_load")
        vl = {}

    if arm.get("status") != "AM_3WAY_PASS":
        tech_reasons.append(f"{tag}_status_not_pass:{arm.get('status')!r}")
    v_dict = arm.get("verdict")
    if not isinstance(v_dict, dict) or v_dict.get("u4_real_load_verified") is not True:
        tech_reasons.append(f"{tag}_u4_real_load_verified_not_true")
    if not bm._is_strict_nonneg_int(arm.get("nonfinite_count"), expected=0):
        tech_reasons.append(f"{tag}_nonfinite_count_nonzero")
    if arm.get("reached_target") is not True:
        mech_hold_reasons.append(f"{tag}_reached_target_false")
    if arm.get("detached") is not True:
        mech_hold_reasons.append(f"{tag}_detached_false")
    if arm.get("detach_stabilization_complete") is not True:
        mech_hold_reasons.append(f"{tag}_detach_stabilization_incomplete")
    if arm.get("recontact_after_detach") is not False:
        mech_hold_reasons.append(f"{tag}_recontact_after_detach")
    # W1DE-P201 (fixed 12-08 for Wave 1E): the producer (run_am_3way_benchmark) records the voxel
    # downsample factor ONLY at voxel_load.downsample_used; real receipts carry no top-level
    # voxel_downsample key, so the old top-level read flagged every real arm and could let a stale
    # top-level key mask a bad real value.  Fail-closed: missing / bool / float / str / != 1 = TECH_ERROR
    # (same strict-int check as the Wave 1C evaluators).  Wave 1D was judged on the archived evals/
    # outputs of the pre-fix code (1st author 12-08); this fix is not used to re-judge Wave 1D.
    if "downsample_used" not in vl:
        tech_reasons.append(f"missing:{tag}.voxel_load.downsample_used")
    elif not bm._is_strict_nonneg_int(vl.get("downsample_used"), expected=1):
        tech_reasons.append(f"{tag}_voxel_downsample_not_1:{vl.get('downsample_used')!r}")

    # Energy ratios: negative -> TECH_ERROR; >= 0.01 -> mechanical SCIENTIFIC_HOLD
    ke_am = bm._extract_finite_float(arm, "ke_am_over_wext_target", tag, tech_reasons)
    ke_se = bm._extract_finite_float(arm, "ke_se_over_wext_target", tag, tech_reasons)
    if ke_am is not None:
        if ke_am < 0.0:
            tech_reasons.append(f"negative:{tag}.ke_am_over_wext_target={ke_am}")
        elif not (bm._dec_num(ke_am) < Decimal("0.01")):
            mech_hold_reasons.append(f"{tag}_ke_am_over_wext={ke_am:.6f}>=0.01")
    if ke_se is not None:
        if ke_se < 0.0:
            tech_reasons.append(f"negative:{tag}.ke_se_over_wext_target={ke_se}")
        elif not (bm._dec_num(ke_se) < Decimal("0.01")):
            mech_hold_reasons.append(f"{tag}_ke_se_over_wext={ke_se:.6f}>=0.01")

    # Achieved pressure band (< 15%) -> split trace/missing (tech) vs overshoot (mech hold)
    p_tmp: list[str] = []
    p_info = bm._check_arm_target_pressure_band(tag, arm, p_tmp, max_rel_dev=bm.WAVE1C_TARGET_PRESSURE_REL_TOL)
    for r in p_tmp:
        if "overshoot_or_dev" in r or "target_dev" in r or "below_nominal" in r:
            mech_hold_reasons.append(r)
        else:
            tech_reasons.append(r)

    # Transport observables (FV + percolation + grain IDs)
    if vl.get("fv_converged") is not True:
        tech_reasons.append(f"{tag}_fv_not_converged")
    if vl.get("se_grain_ids_valid") is not True:
        tech_reasons.append(f"{tag}_se_grain_ids_invalid")

    perc = vl.get("se_percolating")
    tau2_raw = vl.get("tau2_bulk_fv")
    tau2 = None
    if perc is True:
        if not (isinstance(tau2_raw, (int, float)) and not isinstance(tau2_raw, bool) and math.isfinite(float(tau2_raw)) and float(tau2_raw) > 0.0):
            tech_reasons.append(f"{tag}_percolating_but_tau2_invalid:{tau2_raw!r}")
        else:
            tau2 = float(tau2_raw)
    elif perc is False:
        if tau2_raw is not None:
            tech_reasons.append(f"{tag}_nonpercolating_but_tau2_nonnull:{tau2_raw!r}")
        trans_hold_reasons.append(f"{tag}_se_not_percolating")
    else:
        tech_reasons.append(f"missing_or_invalid:{tag}.voxel_load.se_percolating")

    phi = bm._extract_finite_float(arm, "phi_at_target", tag, tech_reasons)
    fam = bm._extract_finite_float(arm, "f_am_top_at_target", tag, tech_reasons)
    pack_dig = bm._validate_pack_sha256_strict(arm.get("pack_sha256"), tag, tech_reasons)
    thold = bm._extract_finite_float(arm, "t_hold_phys", tag, tech_reasons)

    return dict(
        vl=vl,
        p_info=p_info,
        phi=phi,
        fam=fam,
        tau2=tau2,
        ke_am=ke_am,
        ke_se=ke_se,
        pack_digest=pack_dig,
        t_hold_phys=thold,
    )


def verify_wave1d_arm_bundle(arm_name: str, json_path: Path | str, npz_path: Path | str) -> dict:
    """Fail-closed technical & identity verifier for one Wave 1D arm (JSON + NPZ cross-binding + A-4 lab20261014)."""
    reasons: list[str] = []
    if arm_name not in WAVE1D_REGISTERED_ARMS:
        return dict(verified=False, arm_name=arm_name, fail_reasons=[f"unregistered_arm_name:{arm_name!r}"])
    spec = WAVE1D_REGISTERED_ARMS[arm_name]
    jp = Path(json_path)
    np_p = Path(npz_path)
    if not jp.is_file() or jp.stat().st_size == 0:
        reasons.append("missing_or_empty_json")
    if not np_p.is_file() or np_p.stat().st_size == 0:
        reasons.append("missing_or_empty_npz")
    if reasons:
        return dict(verified=False, arm_name=arm_name, fail_reasons=reasons)

    try:
        arm = json.loads(jp.read_text(encoding="utf-8"))
    except Exception as exc:
        return dict(verified=False, arm_name=arm_name, fail_reasons=[f"corrupt_json:{exc}"])
    if not isinstance(arm, dict):
        return dict(verified=False, arm_name=arm_name, fail_reasons=["json_root_not_dict"])

    vl = arm.get("voxel_load") if isinstance(arm.get("voxel_load"), dict) else {}
    _check_w1d_registered_role("arm", arm, vl, arm_name, reasons, require_exact_name=True)

    if arm.get("status") != "AM_3WAY_PASS":
        reasons.append(f"arm_status_not_pass:{arm.get('status')!r}")
    v_dict = arm.get("verdict")
    if not isinstance(v_dict, dict) or v_dict.get("u4_real_load_verified") is not True:
        reasons.append("u4_real_load_verified_not_true")
    if not bm._is_strict_nonneg_int(arm.get("nonfinite_count"), expected=0):
        reasons.append("nonfinite_count_nonzero")
    if arm.get("reached_target") is not True:
        reasons.append("reached_target_not_true")

    bm._validate_pack_sha256_strict(arm.get("pack_sha256"), "arm", reasons)

    # NPZ SHA-256 + A-4 density generation binding inside NPZ
    rec_sha = arm.get("state_npz_sha256")
    actual_sha = bm._sha256_file_hex(np_p)
    if not isinstance(rec_sha, str) or rec_sha != actual_sha:
        reasons.append(f"state_npz_sha256_mismatch:receipt={rec_sha!r}_actual={actual_sha}")

    try:
        with np.load(np_p, allow_pickle=False) as zf:
            files = set(zf.files)
            for req_k in ("se_pts_load", "se_gids", "z_floor_box", "z_after_load", "z_bed_ul_um", "pack_sha256", "arm_name", "seed", "am_model"):
                if req_k not in files:
                    reasons.append(f"npz_missing:{req_k}")
            # A-4 mandatory density keys in NPZ
            if "dens_gen" not in files:
                reasons.append("npz_missing_dens_gen")
            else:
                npz_dg = str(zf["dens_gen"])
                if npz_dg != WAVE1D_DENS_GEN:
                    reasons.append(f"npz_dens_gen_mismatch:got={npz_dg!r}_expected={WAVE1D_DENS_GEN!r}")
            for dk in ("rho_am_rel", "se_vol_frac_target", "se_vol_frac_realized"):
                if dk not in files:
                    reasons.append(f"npz_missing:{dk}")
            if "pack_sha256" in files and str(zf["pack_sha256"]) != str(arm.get("pack_sha256")):
                reasons.append("npz_pack_sha256_mismatch")
            if "arm_name" in files and str(zf["arm_name"]) != arm_name:
                reasons.append(f"npz_arm_name_mismatch:{str(zf['arm_name'])!r}!={arm_name!r}")
            if "seed" in files and int(zf["seed"][0]) != spec["seed"]:
                reasons.append("npz_seed_mismatch")
            if "z_after_load" in files and isinstance(arm.get("z_after_load_box"), (int, float)):
                if abs(float(zf["z_after_load"][0]) - float(arm["z_after_load_box"])) > 2e-6:
                    reasons.append("npz_z_after_load_mismatch")
            if "z_bed_ul_um" in files and isinstance(arm.get("z_bed_unload_um"), (int, float)):
                if abs(float(zf["z_bed_ul_um"][0]) - float(arm["z_bed_unload_um"])) > 6e-5:
                    reasons.append("npz_z_bed_ul_um_mismatch")
    except Exception as exc:
        reasons.append(f"corrupt_npz:{exc}")

    # Springback recomputation check (matching W1C-R3-02)
    z_l = arm.get("z_bed_load_um")
    z_u = arm.get("z_bed_unload_um")
    spr = arm.get("springback_pct")
    if all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v)) for v in (z_l, z_u, spr)) and float(z_l) > 0:
        spr_re = 100.0 * (float(z_u) - float(z_l)) / float(z_l)
        if abs(spr_re - float(spr)) > 0.02:
            reasons.append(f"springback_height_mismatch:got={spr}_recomp={spr_re:.4f}")

    return dict(
        verified=(len(reasons) == 0),
        arm_name=arm_name,
        dens_gen=arm.get("dens_gen"),
        state_npz_sha256=actual_sha,
        fail_reasons=reasons,
    )


def evaluate_w1d_quasistatic_gate(
    arm_v: dict,
    arm_vhalf: dict,
    *,
    pair_role: str = "primary_mu25",
    require_exact_arm_names: bool = False,
) -> dict:
    """Fail-closed Wave 1D speed-halving gate with A-4 density guard, B-2 KE reduction ratio, & C3 split verdict."""
    if pair_role not in WAVE1D_QS_REGISTERED_PAIRS:
        raise ValueError(f"Unknown Wave 1D QS pair_role={pair_role!r}")
    exp_v_name, exp_vh_name, role_class = WAVE1D_QS_REGISTERED_PAIRS[pair_role]

    tech_reasons: list[str] = []
    mech_hold: list[str] = []
    trans_hold: list[str] = []

    if not isinstance(arm_v, dict) or not isinstance(arm_vhalf, dict):
        return dict(
            m3_quasistatic_go=False,
            outcome_class="TECH_ERROR",
            mechanical_verdict="TECH_ERROR",
            transport_verdict="TECH_ERROR",
            pair_role=pair_role,
            pair_role_class=role_class,
            technical_error_reasons=["invalid_receipt_root"],
            scientific_hold_reasons=[],
        )

    # A-4 cross-arm generation mismatch check (explicit!)
    if arm_v.get("dens_gen") != arm_vhalf.get("dens_gen"):
        tech_reasons.append(f"mixed_dens_gen:{arm_v.get('dens_gen')!r}_vs_{arm_vhalf.get('dens_gen')!r}")

    vl_v = arm_v.get("voxel_load") if isinstance(arm_v.get("voxel_load"), dict) else {}
    vl_vh = arm_vhalf.get("voxel_load") if isinstance(arm_vhalf.get("voxel_load"), dict) else {}
    _check_w1d_registered_role("arm_v", arm_v, vl_v, exp_v_name, tech_reasons, require_exact_name=require_exact_arm_names)
    _check_w1d_registered_role("arm_vhalf", arm_vhalf, vl_vh, exp_vh_name, tech_reasons, require_exact_name=require_exact_arm_names)

    qc_v = _check_w1d_arm_qc("arm_v", arm_v, tech_reasons, mech_hold, trans_hold)
    qc_vh = _check_w1d_arm_qc("arm_vhalf", arm_vhalf, tech_reasons, mech_hold, trans_hold)

    # Same packing & hold time
    if qc_v["pack_digest"] is not None and qc_vh["pack_digest"] is not None and qc_v["pack_digest"] != qc_vh["pack_digest"]:
        tech_reasons.append("pack_sha256_mismatch_between_v_and_vhalf")
    if qc_v["t_hold_phys"] is not None and qc_vh["t_hold_phys"] is not None:
        if not bm._dec_rel_max_le(qc_v["t_hold_phys"], qc_vh["t_hold_phys"], "0.005"):
            tech_reasons.append("hold_time_mismatch_gt_0p5pct")

    # Speed ratio check [0.49, 0.51]
    mv = arm_v.get("platen_mach")
    mvh = arm_vhalf.get("platen_mach")
    speed_ratio = None
    if isinstance(mv, (int, float)) and isinstance(mvh, (int, float)) and mv > 0:
        speed_ratio = float(mvh) / float(mv)
        if not (0.49 <= speed_ratio <= 0.51):
            tech_reasons.append(f"speed_ratio_out_of_band:{speed_ratio:.5f}")

    # Inter-arm pressure parity (< 10% -> mechanical hold)
    p_par_reasons: list[str] = []
    p_par = bm._check_pair_achieved_pressure_parity("arm_v", qc_v["p_info"], "arm_vhalf", qc_vh["p_info"], p_par_reasons)
    mech_hold.extend(p_par_reasons)

    # Unchanged strict Decimal thresholds (C3): |dPhi| < 0.01, |df_AM| < 0.05, rel_tau2 < 0.05
    d_phi = d_fam = rel_tau2 = None
    if qc_v["phi"] is not None and qc_vh["phi"] is not None:
        d_phi = float(bm._dec_abs_diff(qc_v["phi"], qc_vh["phi"]))
        if not bm._dec_abs_lt(qc_v["phi"], qc_vh["phi"], "0.01"):
            mech_hold.append(f"d_phi={d_phi:.5f}>=0.01")
    if qc_v["fam"] is not None and qc_vh["fam"] is not None:
        d_fam = float(bm._dec_abs_diff(qc_v["fam"], qc_vh["fam"]))
        if not bm._dec_abs_lt(qc_v["fam"], qc_vh["fam"], "0.05"):
            mech_hold.append(f"d_fam={d_fam:.5f}>=0.05")
    if qc_v["tau2"] is not None and qc_vh["tau2"] is not None:
        rel_tau2 = float(bm._dec_abs_diff(qc_v["tau2"], qc_vh["tau2"]) / bm._dec_num(qc_vh["tau2"]))
        if not bm._dec_rel_lt(qc_v["tau2"], qc_vh["tau2"], "0.05"):
            trans_hold.append(f"rel_tau2={rel_tau2:.5f}>=0.05")

    # B-2 KE reduction ratio & velocity scaling exponent (inertia ~ 4x vs sliding < 3x)
    ke_ratio = ke_exp = None
    non_inertial_sliding = False
    if qc_v["ke_am"] is not None and qc_vh["ke_am"] is not None and qc_vh["ke_am"] > 0.0:
        ke_ratio = qc_v["ke_am"] / qc_vh["ke_am"]
        ke_exp = math.log2(ke_ratio) if ke_ratio > 0.0 else None
        non_inertial_sliding = bool(ke_ratio < 3.0)

    mech_verdict = "TECH_ERROR" if tech_reasons else ("GO" if not mech_hold else "SCIENTIFIC_HOLD")
    trans_verdict = "TECH_ERROR" if tech_reasons else ("GO" if not trans_hold else "SCIENTIFIC_HOLD")
    sci_hold = list(mech_hold) + list(trans_hold)
    outcome = "TECH_ERROR" if tech_reasons else ("GO" if not sci_hold else "SCIENTIFIC_HOLD")
    # Estimator convergence summary (B-2 rule when sliding mixed)
    estimator_converged = bool(
        (not tech_reasons)
        and (d_phi is not None and bm._dec_abs_lt(qc_v["phi"], qc_vh["phi"], "0.01"))
        and (d_fam is not None and bm._dec_abs_lt(qc_v["fam"], qc_vh["fam"], "0.05"))
    )

    return dict(
        m3_quasistatic_go=(outcome == "GO"),
        outcome_class=outcome,
        mechanical_verdict=mech_verdict,
        transport_verdict=trans_verdict,
        pair_role=pair_role,
        pair_role_class=role_class,
        dens_gen=arm_v.get("dens_gen"),
        speed_ratio=round(speed_ratio, 5) if speed_ratio is not None else None,
        d_phi_abs=round(d_phi, 5) if d_phi is not None else None,
        d_fam_abs=round(d_fam, 5) if d_fam is not None else None,
        rel_tau2=round(rel_tau2, 5) if rel_tau2 is not None else None,
        pressure_parity=p_par,
        ke_am_v=qc_v["ke_am"],
        ke_am_vhalf=qc_vh["ke_am"],
        ke_am_reduction_ratio=round(ke_ratio, 4) if ke_ratio is not None else None,
        ke_am_velocity_exponent=round(ke_exp, 3) if ke_exp is not None else None,
        non_inertial_sliding_mixed=non_inertial_sliding,
        estimator_phi_fam_converged=estimator_converged,
        mechanical_hold_reasons=mech_hold,
        transport_hold_reasons=trans_hold,
        technical_error_reasons=tech_reasons,
        scientific_hold_reasons=sci_hold,
    )


def evaluate_w1d_grid_shift(
    base: dict,
    refined: dict,
    shifted: dict,
    *,
    shifted_8c: dict | None = None,
    require_exact_arm_names: bool = False,
) -> dict:
    """Fail-closed Wave 1D 6c->8c & 0.5 dx shift evaluator (C3 unchanged thresholds + dh/dx diagnostic + optional 8c_sh05)."""
    tech_reasons: list[str] = []
    mech_hold: list[str] = []
    trans_hold: list[str] = []

    arms_tri = [
        ("base", base, "w1d_m3_mu25_v0025_s101"),
        ("refined", refined, "w1d_m3_mu25_v0025_8c"),
        ("shifted", shifted, "w1d_m3_mu25_v0025_6c_sh05"),
    ]
    gens = {a.get("dens_gen") for _, a, _ in arms_tri if isinstance(a, dict)}
    if len(gens) != 1 or next(iter(gens)) != WAVE1D_DENS_GEN:
        tech_reasons.append(f"mixed_or_wrong_dens_gen_in_grid_shift:{sorted(str(g) for g in gens)}")

    qcs = {}
    for tag, arm, exp_name in arms_tri:
        if not isinstance(arm, dict):
            tech_reasons.append(f"invalid_receipt:{tag}")
            continue
        vl = arm.get("voxel_load") if isinstance(arm.get("voxel_load"), dict) else {}
        _check_w1d_registered_role(tag, arm, vl, exp_name, tech_reasons, require_exact_name=require_exact_arm_names)
        qcs[tag] = _check_w1d_arm_qc(tag, arm, tech_reasons, mech_hold, trans_hold)

    if len(qcs) == 3:
        digs = {qcs[t]["pack_digest"] for t in ("base", "refined", "shifted") if qcs[t]["pack_digest"] is not None}
        if len(digs) != 1:
            tech_reasons.append("pack_sha256_mismatch_across_grid_shift")
        for tag in ("refined", "shifted"):
            if qcs["base"]["t_hold_phys"] is not None and qcs[tag]["t_hold_phys"] is not None:
                if not bm._dec_rel_max_le(qcs["base"]["t_hold_phys"], qcs[tag]["t_hold_phys"], "0.005"):
                    tech_reasons.append(f"hold_time_mismatch:base_vs_{tag}")

        # Pressure parity checks (< 10%)
        p_grid_r: list[str] = []
        p_grid = bm._check_pair_achieved_pressure_parity("base", qcs["base"]["p_info"], "refined", qcs["refined"]["p_info"], p_grid_r)
        mech_hold.extend(p_grid_r)
        p_sh_r: list[str] = []
        p_sh = bm._check_pair_achieved_pressure_parity("base", qcs["base"]["p_info"], "shifted", qcs["shifted"]["p_info"], p_sh_r)
        mech_hold.extend(p_sh_r)

        # Unchanged C3 strict Decimal thresholds:
        #   6c -> 8c: |dPhi| < 0.01, |df_AM| < 0.05, rel_tau2 < 0.10
        #   0.5 dx:   |dPhi| < 0.005, |df_AM| < 0.03, rel_tau2 < 0.05
        d_phi_g = d_fam_g = rel_t_g = None
        if qcs["base"]["phi"] is not None and qcs["refined"]["phi"] is not None:
            d_phi_g = float(bm._dec_abs_diff(qcs["base"]["phi"], qcs["refined"]["phi"]))
            if not bm._dec_abs_lt(qcs["base"]["phi"], qcs["refined"]["phi"], "0.01"):
                mech_hold.append(f"grid_d_phi={d_phi_g:.5f}>=0.01")
        if qcs["base"]["fam"] is not None and qcs["refined"]["fam"] is not None:
            d_fam_g = float(bm._dec_abs_diff(qcs["base"]["fam"], qcs["refined"]["fam"]))
            if not bm._dec_abs_lt(qcs["base"]["fam"], qcs["refined"]["fam"], "0.05"):
                mech_hold.append(f"grid_d_fam={d_fam_g:.5f}>=0.05")
        if qcs["base"]["tau2"] is not None and qcs["refined"]["tau2"] is not None:
            rel_t_g = float(bm._dec_abs_diff(qcs["base"]["tau2"], qcs["refined"]["tau2"]) / bm._dec_num(qcs["refined"]["tau2"]))
            if not bm._dec_rel_lt(qcs["base"]["tau2"], qcs["refined"]["tau2"], "0.10"):
                trans_hold.append(f"grid_rel_tau2={rel_t_g:.5f}>=0.10")

        d_phi_s = d_fam_s = rel_t_s = None
        if qcs["base"]["phi"] is not None and qcs["shifted"]["phi"] is not None:
            d_phi_s = float(bm._dec_abs_diff(qcs["base"]["phi"], qcs["shifted"]["phi"]))
            if not bm._dec_abs_lt(qcs["base"]["phi"], qcs["shifted"]["phi"], "0.005"):
                mech_hold.append(f"shift_d_phi={d_phi_s:.5f}>=0.005")
        if qcs["base"]["fam"] is not None and qcs["shifted"]["fam"] is not None:
            d_fam_s = float(bm._dec_abs_diff(qcs["base"]["fam"], qcs["shifted"]["fam"]))
            if not bm._dec_abs_lt(qcs["base"]["fam"], qcs["shifted"]["fam"], "0.03"):
                mech_hold.append(f"shift_d_fam={d_fam_s:.5f}>=0.03")
        if qcs["base"]["tau2"] is not None and qcs["shifted"]["tau2"] is not None:
            rel_t_s = float(bm._dec_abs_diff(qcs["base"]["tau2"], qcs["shifted"]["tau2"]) / bm._dec_num(qcs["base"]["tau2"]))
            if not bm._dec_rel_lt(qcs["base"]["tau2"], qcs["shifted"]["tau2"], "0.05"):
                trans_hold.append(f"shift_rel_tau2={rel_t_s:.5f}>=0.05")

        # C3 grid-quantization diagnostic: dh / dx and dz_after_load / dx
        lx = float(base["box_um"][0])
        dx6 = 1.0 / 6.0
        h_base = (float(base["z_after_load_box"]) - float(base["z_floor_box"])) * lx
        h_sh = (float(shifted["z_after_load_box"]) - float(shifted["z_floor_box"])) * lx
        dz_al_um = (float(shifted["z_after_load_box"]) - float(base["z_after_load_box"])) * lx
        dh_um = h_sh - h_base
        shift_dh_over_dx = dh_um / dx6
        shift_dz_over_dx = dz_al_um / dx6
        grid_limit_hold_flag = bool(
            d_phi_s is not None and not bm._dec_abs_lt(qcs["base"]["phi"], qcs["shifted"]["phi"], "0.005")
            and 0.35 <= abs(shift_dh_over_dx) <= 0.65
        )
    else:
        p_grid = p_sh = None
        d_phi_g = d_fam_g = rel_t_g = d_phi_s = d_fam_s = rel_t_s = None
        shift_dh_over_dx = shift_dz_over_dx = None
        grid_limit_hold_flag = False

    # Optional C3 report-only 8c shift diagnostic (does NOT alter primary gate pass/fail)
    diag_8c_shift = None
    if isinstance(shifted_8c, dict) and isinstance(refined, dict):
        t8: list[str] = []
        mh8: list[str] = []
        th8: list[str] = []
        vl8 = shifted_8c.get("voxel_load") if isinstance(shifted_8c.get("voxel_load"), dict) else {}
        _check_w1d_registered_role("shifted_8c", shifted_8c, vl8, "w1d_m3_mu25_v0025_8c_sh05", t8, require_exact_name=require_exact_arm_names)
        qc8 = _check_w1d_arm_qc("shifted_8c", shifted_8c, t8, mh8, th8)
        lx8 = float(refined["box_um"][0])
        dx8 = 1.0 / 8.0
        h_r8 = (float(refined["z_after_load_box"]) - float(refined["z_floor_box"])) * lx8
        h_s8 = (float(shifted_8c["z_after_load_box"]) - float(shifted_8c["z_floor_box"])) * lx8
        dphi8 = float(bm._dec_abs_diff(qcs["refined"]["phi"], qc8["phi"])) if ("refined" in qcs and qcs["refined"]["phi"] is not None and qc8["phi"] is not None) else None
        dfam8 = float(bm._dec_abs_diff(qcs["refined"]["fam"], qc8["fam"])) if ("refined" in qcs and qcs["refined"]["fam"] is not None and qc8["fam"] is not None) else None
        rtau8 = (
            float(bm._dec_abs_diff(qcs["refined"]["tau2"], qc8["tau2"]) / bm._dec_num(qcs["refined"]["tau2"]))
            if ("refined" in qcs and qcs["refined"]["tau2"] is not None and qc8["tau2"] is not None)
            else None
        )
        diag_8c_shift = dict(
            role="report_only_8c_grid_quantization_diagnostic",
            d_phi_abs=round(dphi8, 5) if dphi8 is not None else None,
            d_fam_abs=round(dfam8, 5) if dfam8 is not None else None,
            rel_tau2=round(rtau8, 5) if rtau8 is not None else None,
            shift_dh_over_dx8=round((h_s8 - h_r8) / dx8, 4),
            passes_shift_0p005=bool(dphi8 is not None and bm._dec_abs_lt(qcs["refined"]["phi"], qc8["phi"], "0.005")),
            tech_reasons=t8,
        )

    mech_verdict = "TECH_ERROR" if tech_reasons else ("GO" if not mech_hold else "SCIENTIFIC_HOLD")
    trans_verdict = "TECH_ERROR" if tech_reasons else ("GO" if not trans_hold else "SCIENTIFIC_HOLD")
    sci_hold = list(mech_hold) + list(trans_hold)
    outcome = "TECH_ERROR" if tech_reasons else ("GO" if not sci_hold else "SCIENTIFIC_HOLD")

    return dict(
        grid_shift_gate_go=(outcome == "GO"),
        outcome_class=outcome,
        mechanical_verdict=mech_verdict,
        transport_verdict=trans_verdict,
        dens_gen=WAVE1D_DENS_GEN if not tech_reasons else None,
        grid_d_phi_abs=round(d_phi_g, 5) if d_phi_g is not None else None,
        grid_d_fam_abs=round(d_fam_g, 5) if d_fam_g is not None else None,
        grid_rel_tau2=round(rel_t_g, 5) if rel_t_g is not None else None,
        shift_d_phi_abs=round(d_phi_s, 5) if d_phi_s is not None else None,
        shift_d_fam_abs=round(d_fam_s, 5) if d_fam_s is not None else None,
        shift_rel_tau2=round(rel_t_s, 5) if rel_t_s is not None else None,
        shift_dh_over_dx=round(shift_dh_over_dx, 4) if shift_dh_over_dx is not None else None,
        shift_dz_after_load_over_dx=round(shift_dz_over_dx, 4) if shift_dz_over_dx is not None else None,
        classified_as_6c_grid_limit_hold=grid_limit_hold_flag,
        diagnostic_8c_shift=diag_8c_shift,
        pressure_parity_grid=p_grid,
        pressure_parity_shift=p_sh,
        mechanical_hold_reasons=mech_hold,
        transport_hold_reasons=trans_hold,
        technical_error_reasons=tech_reasons,
        scientific_hold_reasons=sci_hold,
    )


def evaluate_w1d_multiseed_summary(arms: list[dict], *, require_exact_arm_names: bool = False) -> dict:
    """Fail-closed Wave 1D 3-seed dispersion summary with C3 tau2 log statistics (geom mean & ln std)."""
    tech_reasons: list[str] = []
    mech_hold: list[str] = []
    trans_hold: list[str] = []
    expected_by_seed = {
        101: "w1d_m3_mu25_v0025_s101",
        202: "w1d_m3_mu25_v0025_s202",
        303: "w1d_m3_mu25_v0025_s303",
    }
    if not isinstance(arms, list) or len(arms) != 3:
        return dict(
            m3_multiseed_valid=False,
            outcome_class="TECH_ERROR",
            mechanical_verdict="TECH_ERROR",
            transport_verdict="TECH_ERROR",
            summary=None,
            technical_error_reasons=[f"expected_3_arms_got_{len(arms) if isinstance(arms, list) else 'invalid'}"],
            scientific_hold_reasons=[],
        )

    gens = {a.get("dens_gen") for a in arms if isinstance(a, dict)}
    if len(gens) != 1 or next(iter(gens)) != WAVE1D_DENS_GEN:
        tech_reasons.append(f"mixed_or_wrong_dens_gen_in_seeds:{sorted(str(g) for g in gens)}")

    seeds_seen = set()
    pack_digests = set()
    qcs = []
    for idx, arm in enumerate(arms):
        tag = f"seed_arm_{idx}"
        sd = arm.get("seed") if isinstance(arm, dict) else None
        if sd not in expected_by_seed:
            tech_reasons.append(f"{tag}_unexpected_seed:{sd!r}")
            continue
        seeds_seen.add(sd)
        vl = arm.get("voxel_load") if isinstance(arm.get("voxel_load"), dict) else {}
        _check_w1d_registered_role(tag, arm, vl, expected_by_seed[sd], tech_reasons, require_exact_name=require_exact_arm_names)
        qc = _check_w1d_arm_qc(tag, arm, tech_reasons, mech_hold, trans_hold)
        if qc["pack_digest"] is not None:
            pack_digests.add(qc["pack_digest"])
        qcs.append((sd, arm, qc))

    if seeds_seen != {101, 202, 303}:
        tech_reasons.append(f"incomplete_seed_set:{sorted(seeds_seen)}")
    if len(pack_digests) != 3:
        tech_reasons.append(f"duplicate_pack_sha256_count:{len(pack_digests)}")

    # Pairwise pressure parity (< 10%) across all 3 seeds
    for i in range(len(qcs)):
        for j in range(i + 1, len(qcs)):
            pr: list[str] = []
            bm._check_pair_achieved_pressure_parity(f"s{qcs[i][0]}", qcs[i][2]["p_info"], f"s{qcs[j][0]}", qcs[j][2]["p_info"], pr)
            mech_hold.extend(pr)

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

    mech_verdict = "TECH_ERROR" if tech_reasons else ("GO" if not mech_hold else "SCIENTIFIC_HOLD")
    trans_verdict = "TECH_ERROR" if tech_reasons else ("GO" if not trans_hold else "SCIENTIFIC_HOLD")
    sci_hold = list(mech_hold) + list(trans_hold)
    outcome = "TECH_ERROR" if tech_reasons else ("GO" if not sci_hold else "SCIENTIFIC_HOLD")

    summary = None
    if not tech_reasons and len(qcs) == 3:
        taus = [qc["tau2"] for _, _, qc in qcs if qc["tau2"] is not None]
        tau_log = None
        if len(taus) == 3 and all(t > 0.0 for t in taus):
            ln_t = np.log(np.asarray(taus, dtype=np.float64))
            tau_log = dict(
                geom_mean=round(float(np.exp(np.mean(ln_t))), 4),
                ln_std=round(float(np.std(ln_t, ddof=1)), 4),
                max_over_min=round(float(max(taus) / min(taus)), 4),
            )
        summary = dict(
            dens_gen=WAVE1D_DENS_GEN,
            seeds=[sd for sd, _, _ in qcs],
            phi_at_target=_stats([qc["phi"] for _, _, qc in qcs]),
            f_am_top_at_target=_stats([qc["fam"] for _, _, qc in qcs]),
            tau2_bulk_fv=_stats(taus) if len(taus) == 3 else None,
            tau2_bulk_fv_log_stats=tau_log,
            springback_pct=_stats([float(a["springback_pct"]) for _, a, _ in qcs]),
            ke_am_over_wext_target=_stats([qc["ke_am"] for _, _, qc in qcs]),
            ke_se_over_wext_target=_stats([qc["ke_se"] for _, _, qc in qcs]),
            a_real_over_a_am_diagnostic_only=_stats([float(qc["vl"]["a_real_over_a_am"]) for _, _, qc in qcs]),
        )

    return dict(
        m3_multiseed_valid=(outcome == "GO"),
        outcome_class=outcome,
        mechanical_verdict=mech_verdict,
        transport_verdict=trans_verdict,
        summary=summary if outcome == "GO" else None,
        diagnostic_summary_if_hold=summary if outcome == "SCIENTIFIC_HOLD" else None,
        mechanical_hold_reasons=mech_hold,
        transport_hold_reasons=trans_hold,
        technical_error_reasons=tech_reasons,
        scientific_hold_reasons=sci_hold,
    )


def verify_wave1d_eval_output(kind: str, json_path: Path | str, rc: int) -> dict:
    """Classify Wave 1D evaluator output into GO, SCIENTIFIC_HOLD (ok=True), or TECH_ERROR (ok=False)."""
    jp = Path(json_path)
    if not jp.is_file() or jp.stat().st_size == 0:
        return dict(ok=False, outcome_class="TECH_ERROR", reason="missing_eval_json")
    try:
        data = json.loads(jp.read_text(encoding="utf-8"))
    except Exception as exc:
        return dict(ok=False, outcome_class="TECH_ERROR", reason=f"corrupt_eval_json:{exc}")
    if kind == "analyze":
        anz = data.get("analysis", {})
        conv = anz.get("fv_converged") is True and rc == 0
        return dict(ok=conv, outcome_class="GO" if conv else "TECH_ERROR", reason="" if conv else "analyze_failed")
    key_map = {"qs": "quasistatic_verdict", "grid_shift": "grid_shift_verdict", "seeds": "multiseed_summary"}
    blk = data.get(key_map[kind], {})
    oc = blk.get("outcome_class")
    if oc == "GO" and rc == 0:
        return dict(ok=True, outcome_class="GO", mechanical_verdict=blk.get("mechanical_verdict"), transport_verdict=blk.get("transport_verdict"))
    if oc == "SCIENTIFIC_HOLD" and rc in (0, 1):
        return dict(ok=True, outcome_class="SCIENTIFIC_HOLD", mechanical_verdict=blk.get("mechanical_verdict"), transport_verdict=blk.get("transport_verdict"))
    return dict(ok=False, outcome_class="TECH_ERROR", reason=f"unexpected_outcome={oc!r}_rc={rc}")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Wave 1D (lab20261014 + Mach 0.0025) M3 full_mpm Qualification CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    varm = sub.add_parser("VERIFY_WAVE1D_ARM")
    varm.add_argument("--arm-name", required=True, choices=tuple(WAVE1D_REGISTERED_ARMS.keys()))
    varm.add_argument("--json", type=Path, required=True)
    varm.add_argument("--npz", type=Path, required=True)

    eqs = sub.add_parser("EVAL_W1D_QS")
    eqs.add_argument("--arm-v", type=Path, required=True)
    eqs.add_argument("--arm-vhalf", type=Path, required=True)
    eqs.add_argument("--pair-role", default="primary_mu25", choices=tuple(WAVE1D_QS_REGISTERED_PAIRS.keys()))
    eqs.add_argument("--strict-arm-names", action="store_true")
    eqs.add_argument("--out", type=Path, default=None)

    egs = sub.add_parser("EVAL_W1D_GRID_SHIFT")
    egs.add_argument("--base", type=Path, required=True)
    egs.add_argument("--refined", type=Path, required=True)
    egs.add_argument("--shifted", type=Path, required=True)
    egs.add_argument("--shifted-8c", type=Path, default=None)
    egs.add_argument("--strict-arm-names", action="store_true")
    egs.add_argument("--out", type=Path, default=None)

    ems = sub.add_parser("EVAL_W1D_SEEDS")
    ems.add_argument("--arms", type=Path, nargs="+", required=True)
    ems.add_argument("--strict-arm-names", action="store_true")
    ems.add_argument("--out", type=Path, default=None)

    vev = sub.add_parser("VERIFY_WAVE1D_EVAL")
    vev.add_argument("--kind", required=True, choices=("qs", "grid_shift", "seeds", "analyze"))
    vev.add_argument("--json", type=Path, required=True)
    vev.add_argument("--rc", type=int, required=True)

    pk = sub.add_parser("PACKING_PRECHECK")
    pk.add_argument("--seeds", type=int, nargs="+", default=[101, 202, 303])

    args = p.parse_args(argv)
    if args.cmd == "VERIFY_WAVE1D_ARM":
        res = verify_wave1d_arm_bundle(args.arm_name, args.json, args.npz)
        print(json.dumps(res, indent=2))
        return 0 if res["verified"] else 1
    if args.cmd == "EVAL_W1D_QS":
        av = json.loads(args.arm_v.read_text(encoding="utf-8"))
        avh = json.loads(args.arm_vhalf.read_text(encoding="utf-8"))
        q_res = evaluate_w1d_quasistatic_gate(av, avh, pair_role=args.pair_role, require_exact_arm_names=args.strict_arm_names)
        payload = dict(
            label=WAVE1D_LABEL_DEFAULT, physics_result=False, stage3_go=False, three_dimensional_go=False,
            arm_v_name=av.get("name"), arm_vhalf_name=avh.get("name"), quasistatic_verdict=q_res,
        )
        txt = json.dumps(payload, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0 if q_res["m3_quasistatic_go"] else 1
    if args.cmd == "EVAL_W1D_GRID_SHIFT":
        b_d = json.loads(args.base.read_text(encoding="utf-8"))
        r_d = json.loads(args.refined.read_text(encoding="utf-8"))
        s_d = json.loads(args.shifted.read_text(encoding="utf-8"))
        s8_d = json.loads(args.shifted_8c.read_text(encoding="utf-8")) if args.shifted_8c else None
        gs_res = evaluate_w1d_grid_shift(b_d, r_d, s_d, shifted_8c=s8_d, require_exact_arm_names=args.strict_arm_names)
        payload = dict(
            label=WAVE1D_LABEL_DEFAULT, physics_result=False, stage3_go=False, three_dimensional_go=False,
            base_name=b_d.get("name"), refined_name=r_d.get("name"), shifted_name=s_d.get("name"),
            shifted_8c_name=s8_d.get("name") if s8_d else None, grid_shift_verdict=gs_res,
        )
        txt = json.dumps(payload, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0 if gs_res["grid_shift_gate_go"] else 1
    if args.cmd == "EVAL_W1D_SEEDS":
        arms_d = [json.loads(fp.read_text(encoding="utf-8")) for fp in args.arms]
        ms_res = evaluate_w1d_multiseed_summary(arms_d, require_exact_arm_names=args.strict_arm_names)
        payload = dict(
            label=WAVE1D_LABEL_DEFAULT, physics_result=False, stage3_go=False, three_dimensional_go=False,
            multiseed_summary=ms_res,
        )
        txt = json.dumps(payload, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0 if ms_res["m3_multiseed_valid"] else 1
    if args.cmd == "VERIFY_WAVE1D_EVAL":
        ev = verify_wave1d_eval_output(args.kind, args.json, args.rc)
        print(json.dumps(ev, indent=2))
        return 0 if ev["ok"] else 1
    if args.cmd == "PACKING_PRECHECK":
        rows = []
        for sd in args.seeds:
            pk = bm.generate_composite_3d_packing(
                lx_um=20.0, ly_um=20.0, lz_um=18.0, d_am_um=6.0, d_se_um=1.0,
                am_wt_frac=0.80, n_am_target=16, seed=sd, dens_gen=WAVE1D_DENS_GEN,
            )
            rows.append(dict(
                seed=sd, n_am=pk["n_am"], n_se=pk["n_se"], n_se_target=pk["n_se_target"],
                am_wt_actual=pk["am_wt_actual"], se_vol_frac_target=pk["se_vol_frac_target"],
                se_vol_frac_realized=pk["se_vol_frac_realized"], dens_gen=pk["dens_gen"],
                rho_am_rel=round(pk["rho_am_rel"], 5), pack_sha256=pk["pack_sha256"],
            ))
        print(json.dumps(rows, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
