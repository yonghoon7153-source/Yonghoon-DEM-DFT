#!/usr/bin/env python3
"""Coating 2D MPM Stage 3B-0 r2 (v3.2 ratified) — 7-Disk Cluster W_ad=0 Baseline & 3B-1 r2 Sweep Wrapper.

Preregistration: docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md (v3.2, R2-A, 2026-12-13)
Codex reviews: COAT3B0-RES-R2-1213 (Part A GO) · COAT3B0-R2V2-1213 · COAT3B0-R2V3-1213 (Part B v3.2 GO)

Strictly imports locked Stage 3A (`scripts/coating_mpm_stage3a.py`, sha256
4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2) and locked Stage 3B v2.3
(`scripts/coating_mpm_stage3b.py`, sha256
b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31) read-only with 0 bytes modified.

Scope labels (mandatory on all outputs):
  DEVELOPMENT_DATA_ONLY | physics_result=False | stage3_go=False | three_dimensional_go=False
  design_decision_note="S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정"
  posthoc_amendment=True | amendment_id="G3B0-R2-C1"
"""
from __future__ import annotations

import os

for _thr_var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ.setdefault(_thr_var, "1")

import argparse
import concurrent.futures
import hashlib
import inspect
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_stage3a as cm  # noqa: E402
import coating_mpm_stage3b as s3b  # noqa: E402

# ---------------------------------------------------------------------------
# 0. Scope Labels, Lock Pins & Ratified Stage 3B-0 r2 v3.2 Constants
# ---------------------------------------------------------------------------

LABEL = cm.LABEL
DESIGN_DECISION_NOTE = cm.DESIGN_DECISION_NOTE
POSTHOC_AMENDMENT = True
AMENDMENT_ID = "G3B0-R2-C1"

STAGE3B0_R2_REGISTRATION = "coating_stage3b0_r2_7disk_baseline_20261213_v3_2"
STAGE3B0_R2_STUDY_SCOPE = "STAGE3B0_R2_7DISK_CLUSTER_BASELINE_WAD0_V3_2"
STAGE3B1_R2_REGISTRATION = "coating_stage3b1_r2_7disk_wad_sweep_20261213_v3_2"
STAGE3B1_R2_STUDY_SCOPE = "STAGE3B1_R2_7DISK_CLUSTER_WAD_SWEEP_V3_2"

BOUNDARY_EPS = s3b.BOUNDARY_EPS
TIME_STEP_FP_TOL = s3b.TIME_STEP_FP_TOL
DEFAULT_ARM_LIMIT_S = s3b.DEFAULT_ARM_LIMIT_S

LOCKED_STAGE3A_SHA256 = "4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2"
LOCKED_STAGE3B_SHA256 = "b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31"

Y_BLADE0_R2 = 0.5850
Y_B_END_R2 = 0.4400
Y_REL_END_R2 = 0.5200
U_PINCH_R2 = Y_BLADE0_R2 - Y_B_END_R2   # 0.1450
U_REL_R2 = Y_REL_END_R2 - Y_B_END_R2    # 0.0800
T_DWELL_R2 = 1.0
T_HOLD_FREE_R2 = 2.0
T_TOTAL_STAGE3B_R2 = U_PINCH_R2 / cm.V_B + T_DWELL_R2 + U_REL_R2 / cm.V_B + T_HOLD_FREE_R2

STAGE3B_R2_CODE_FILES_TO_HASH = (
    "scripts/coating_mpm_stage3b_r2.py",
    "scripts/test_coating_mpm_stage3b_r2.py",
    "docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md",
    *s3b.STAGE3B_CODE_FILES_TO_HASH,
)


# ---------------------------------------------------------------------------
# 1. Strict JSON, Lock Checks, Geometry & r2 Phase Schedule
# ---------------------------------------------------------------------------

def _reject_dup_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate JSON key: {k!r}")
        out[k] = v
    return out


def _reject_nonfinite_json(token: str) -> Any:
    raise ValueError(f"non-finite JSON constant rejected: {token!r}")


def _load_json_strict(path: Path) -> Any:
    return json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=_reject_dup_keys,
        parse_constant=_reject_nonfinite_json,
    )


def _verify_locked_upstream_hashes(root: Path = REPO) -> tuple[bool, list[str]]:
    errs: list[str] = []
    checks = (
        ("scripts/coating_mpm_stage3a.py", LOCKED_STAGE3A_SHA256),
        ("scripts/coating_mpm_stage3b.py", LOCKED_STAGE3B_SHA256),
    )
    for rel, want in checks:
        p = root / rel
        try:
            if not p.is_file():
                errs.append(f"missing:{rel}")
                continue
            got = hashlib.sha256(p.read_bytes()).hexdigest()
        except OSError as exc:
            errs.append(f"read_error:{rel}:{type(exc).__name__}")
            continue
        if got != want:
            errs.append(f"sha256_mismatch:{rel}:{got}!={want}")
    return (not errs), errs


def build_stage3b_r2_cluster_geometry(seed: int, cells: int) -> dict[str, Any]:
    """Reuse locked Stage 3B geometry (x_shift=0, dy_lift=+0.0030) and record r2 node-alignment metrics."""
    gm = dict(s3b.build_stage3b_cluster_geometry(seed=int(seed), cells=int(cells)))
    g = int(gm["grid"])
    gm["y_blade0_r2"] = Y_BLADE0_R2
    gm["y_b_end_r2"] = Y_B_END_R2
    gm["y_rel_end_r2"] = Y_REL_END_R2
    gm["phi_b_end_r2"] = abs(float(Y_B_END_R2) * float(g) - round(float(Y_B_END_R2) * float(g)))
    gm["phi_rel_end_r2"] = abs(float(Y_REL_END_R2) * float(g) - round(float(Y_REL_END_R2) * float(g)))
    return gm


def build_stage3b_r2_phases(dt_eff: float) -> list[tuple[str, int, float, float, float]]:
    """Build exact 4-phase r2 vertical blade schedule (y_b,end=0.4400, y_rel_end=0.5200, V_B=1.0x)."""
    dt_e = float(dt_eff)
    if not math.isfinite(dt_e) or dt_e <= 0.0:
        raise ValueError(f"dt_eff must be finite positive, got {dt_eff!r}")
    t_pinch = U_PINCH_R2 / cm.V_B
    t_rel = U_REL_R2 / cm.V_B
    n_pinch = int(math.ceil(t_pinch / dt_e))
    n_dwell = int(math.ceil(T_DWELL_R2 / dt_e))
    n_rel = int(math.ceil(t_rel / dt_e))
    n_hold = int(math.ceil(T_HOLD_FREE_R2 / dt_e))
    return [
        ("PINCH", n_pinch, t_pinch / float(n_pinch), 0.0, -cm.V_B),
        ("DWELL", n_dwell, T_DWELL_R2 / float(n_dwell), 0.0, 0.0),
        ("RELEASE", n_rel, t_rel / float(n_rel), 0.0, cm.V_B),
        ("HOLD_FREE", n_hold, T_HOLD_FREE_R2 / float(n_hold), 0.0, 0.0),
    ]


# ---------------------------------------------------------------------------
# 2. Exact Integer Lattice Ray-Key Contact Arc (B-01 v3.2 §2-3) & S_pinched
# ---------------------------------------------------------------------------

def _validate_strict_real_array(obj: Any, *, ndim: int, name: str) -> np.ndarray:
    """RI-07: reject bool, str, complex, object, or non-finite values BEFORE float coercion (zero warnings)."""
    if isinstance(obj, np.ndarray):
        if obj.ndim != ndim:
            raise ValueError(f"{name} must have ndim={ndim}, got {obj.ndim}")
        if obj.dtype.kind not in ("i", "u", "f"):
            raise ValueError(f"{name} must have real numeric dtype, got {obj.dtype}")
        arr = obj.astype(float, copy=False)
    else:
        if ndim == 1:
            if not isinstance(obj, (list, tuple)):
                raise ValueError(f"{name} must be a 1D real sequence")
            vals: list[float] = []
            for x in obj:
                fv = s3b._safe_finite_float(x)
                if fv is None:
                    raise ValueError(f"{name} contains non-real or non-finite entry: {x!r}")
                vals.append(fv)
            arr = np.asarray(vals, dtype=float)
        elif ndim == 2:
            if not isinstance(obj, (list, tuple)):
                raise ValueError(f"{name} must be a 2D real sequence")
            rows: list[list[float]] = []
            for row in obj:
                if isinstance(row, np.ndarray):
                    if row.ndim != 1 or row.dtype.kind not in ("i", "u", "f"):
                        raise ValueError(f"{name} row has invalid shape/dtype")
                    r_vals = [float(x) for x in row]
                elif isinstance(row, (list, tuple)):
                    r_vals = []
                    for x in row:
                        fv = s3b._safe_finite_float(x)
                        if fv is None:
                            raise ValueError(f"{name} contains non-real or non-finite entry: {x!r}")
                        r_vals.append(fv)
                else:
                    raise ValueError(f"{name} row must be a sequence")
                rows.append(r_vals)
            arr = np.asarray(rows, dtype=float) if rows else np.empty((0, 2), dtype=float)
        else:
            raise ValueError(f"unsupported ndim={ndim}")
    if arr.ndim != ndim:
        raise ValueError(f"{name} shape mismatch")
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"non-finite {name}")
    return arr


def _validate_strict_int_1d(obj: Any, *, name: str) -> np.ndarray:
    """RI-07: reject bool, float, str, complex, or non-integer entries in node_ids."""
    if isinstance(obj, np.ndarray):
        if obj.ndim != 1 or obj.dtype == bool or not np.issubdtype(obj.dtype, np.integer):
            raise ValueError(f"{name} must be a 1D integer array")
        return obj
    if not isinstance(obj, (list, tuple)):
        raise ValueError(f"{name} must be a 1D integer sequence")
    out: list[int] = []
    for x in obj:
        if isinstance(x, bool) or isinstance(x, np.bool_) or not isinstance(x, (int, np.integer)):
            raise ValueError(f"{name} contains non-integer entry: {x!r}")
        out.append(int(x))
    try:
        return np.asarray(out, dtype=np.int64)
    except OverflowError as exc:
        raise ValueError(f"{name} contains integer out of int64 range") from exc


def compute_lc_jn_corrected_lattice(
    xy: Any,
    jn: Any,
    g: int,
    *,
    am_center: tuple[float, float] = (0.50, 0.220),
    r_am: float = cm.R_AM,
    node_ids: Any = None,
) -> dict[str, Any]:
    """B-01 v3.2 exact integer lattice ray-key support count and circular-centered corrected arc width.

    Eliminates both single-node 1-ULP rounding and floating-point atan2 splitting of collinear
    positive-ray nodes without any arbitrary length or angle threshold.
    """
    if type(g) is not int:
        raise ValueError(f"grid g must be a native int multiple of 50, got {type(g).__name__}: {g!r}")
    g_int = g
    if g_int <= 0 or (g_int % 50) != 0:
        raise ValueError(f"grid g must be a positive multiple of 50, got {g_int}")

    i_c = g_int // 2
    j_c = (11 * g_int) // 50
    am_arr = _validate_strict_real_array(am_center, ndim=1, name="am_center")
    if am_arr.shape != (2,):
        raise ValueError(f"invalid am_center shape: {am_center!r}")
    if abs(float(am_arr[0]) - i_c / float(g_int)) > 1e-15 or abs(float(am_arr[1]) - j_c / float(g_int)) > 1e-15:
        raise ValueError(f"am_center {am_center!r} does not match exact lattice center (0.50, 0.220)")

    r_val = s3b._safe_finite_float(r_am)
    if r_val is None or r_val <= 0.0:
        raise ValueError(f"r_am must be finite positive real, got {r_am!r}")

    xy_arr = _validate_strict_real_array(xy, ndim=2, name="xy")
    jn_arr = _validate_strict_real_array(jn, ndim=1, name="jn")
    if xy_arr.shape[1] != 2 or len(xy_arr) != len(jn_arr):
        raise ValueError("shape mismatch between xy and jn")
    if np.any(jn_arr < 0.0):
        raise ValueError("negative normal impulse jn rejected")

    nids_arr: np.ndarray | None = None
    if node_ids is not None:
        nids_arr = _validate_strict_int_1d(node_ids, name="node_ids")
        if len(nids_arr) != len(jn_arr):
            raise ValueError("node_ids shape mismatch")

    mask = jn_arr > 0.0
    n_pos = int(np.count_nonzero(mask))
    if n_pos == 0:
        return {"n_pos": 0, "n_dir": 0, "L_c_jn_corrected": 0.0, "keys": []}

    grouped: dict[tuple[int, int], list[float]] = {}
    for k in np.flatnonzero(mask):
        x_v = float(xy_arr[k, 0])
        y_v = float(xy_arr[k, 1])
        i_k = int(round(x_v * g_int))
        j_k = int(round(y_v * g_int))
        if not (0 <= i_k <= g_int and 0 <= j_k <= g_int):
            raise ValueError(f"node index out of lattice bounds [0, {g_int}]: {(i_k, j_k)}")
        if abs(x_v * g_int - i_k) > 1e-9 or abs(y_v * g_int - j_k) > 1e-9:
            raise ValueError(f"non-lattice node coordinate {(x_v, y_v)} for g={g_int}")
        if nids_arr is not None:
            ni, nj = divmod(int(nids_arr[k]), g_int + 1)
            if (ni, nj) != (i_k, j_k):
                raise ValueError(f"node_id {(ni, nj)} mismatches recovered lattice index {(i_k, j_k)}")
        u = i_k - i_c
        v = j_k - j_c
        d = math.gcd(abs(u), abs(v))
        if d == 0:
            raise ValueError("undefined polar direction at AM center (u=0, v=0) with J > 0")
        key = (u // d, v // d)
        grouped.setdefault(key, []).append(float(jn_arr[k]))

    keys = sorted(grouped.keys())
    n_dir = len(keys)
    if n_dir < 2:
        return {"n_pos": n_pos, "n_dir": n_dir, "L_c_jn_corrected": 0.0, "keys": keys}

    weights = [math.fsum(grouped[k]) for k in keys]
    phis = [math.atan2(k[0], k[1]) for k in keys]
    phi0 = phis[0]
    ds = [r_val * math.atan2(math.sin(p - phi0), math.cos(p - phi0)) for p in phis]
    j_tot = math.fsum(weights)
    ds_mean = math.fsum(w * z for w, z in zip(weights, ds)) / j_tot
    var_s = math.fsum(w * (z - ds_mean) ** 2 for w, z in zip(weights, ds)) / j_tot
    width = math.sqrt(max(0.0, 12.0 * var_s))
    return {"n_pos": n_pos, "n_dir": n_dir, "L_c_jn_corrected": float(width), "keys": keys}


def compute_pinched_subset_and_lambdas(
    n_dir_per_disk: list[int],
    lc_corr_per_disk: list[float],
    u_el_per_disk: list[float],
    ke_per_disk: list[float],
    lc_theta_total: float,
    w_ad: float,
) -> dict[str, Any]:
    """Compute S_pinched, pinched elastic/kinetic totals, and Lambda_*_pinched_el per v3.2 §2-3."""
    if not (len(n_dir_per_disk) == len(lc_corr_per_disk) == len(u_el_per_disk) == len(ke_per_disk) == 7):
        raise ValueError("all per-disk arrays must have length 7")
    nd_vals: list[int] = []
    lc_vals: list[float] = []
    ue_vals: list[float] = []
    ke_vals: list[float] = []
    for d in range(7):
        nd = s3b._safe_exact_int(n_dir_per_disk[d])
        lc = s3b._safe_finite_float(lc_corr_per_disk[d])
        ue = s3b._safe_finite_float(u_el_per_disk[d])
        ke = s3b._safe_finite_float(ke_per_disk[d])
        if nd is None or nd < 0 or lc is None or lc < 0.0 or ue is None or ue < 0.0 or ke is None or ke < 0.0:
            raise ValueError(f"invalid per-disk input at disk {d}")
        nd_vals.append(nd)
        lc_vals.append(lc)
        ue_vals.append(ue)
        ke_vals.append(ke)
    lth_v = s3b._safe_finite_float(lc_theta_total)
    wad_v = s3b._safe_finite_float(w_ad)
    if lth_v is None or lth_v < 0.0 or wad_v is None or wad_v < 0.0:
        raise ValueError("invalid lc_theta_total or w_ad")
    s_pinched = [d for d in range(7) if nd_vals[d] >= 2 and lc_vals[d] > 0.0]
    lc_corr_total = float(math.fsum(lc_vals))
    u_el_total = float(math.fsum(ue_vals))
    u_el_pinched = float(math.fsum(ue_vals[d] for d in s_pinched))
    ke_pinched = float(math.fsum(ke_vals[d] for d in s_pinched))
    denom_ke = ke_pinched + u_el_pinched
    ke_ratio_pinched = (ke_pinched / denom_ke) if denom_ke > 0.0 else None
    if s_pinched and u_el_pinched > 0.0:
        lam_jn_pin = 0.0 if wad_v == 0.0 else wad_v * lc_corr_total / u_el_pinched
        lam_th_pin = 0.0 if wad_v == 0.0 else wad_v * lth_v / u_el_pinched
    else:
        lam_jn_pin = None
        lam_th_pin = None
    return {
        "L_c_jn_corrected_total": lc_corr_total,
        "pinched_disk_ids_dwell_end": s_pinched,
        "n_pinched_dwell_end": len(s_pinched),
        "u_el_total_release_start_cluster": u_el_total,
        "u_el_pinched_release_start": u_el_pinched,
        "ke_pinched_release_start": ke_pinched,
        "ke_over_e_tot_pinched_release_start": ke_ratio_pinched,
        "Lambda_jn_pinched_el": lam_jn_pin,
        "Lambda_theta_pinched_el": lam_th_pin,
    }


# ---------------------------------------------------------------------------
# 3. Non-Mutating Wrapper Runner Around Locked Stage 3B Core (v3.2 §2-1)
# ---------------------------------------------------------------------------

def run_stage3b_r2_cluster_arm(
    engine: Any,
    spec: dict[str, Any],
    *,
    custom_phases: list[tuple[str, int, float, float, float]] | None = None,
    n_steps_override: int | None = None,
    init_disk_vel_override: dict[int, tuple[float, float]] | None = None,
    y_blade0_override: float | None = None,
    y_b_end_snap_override: float | None = None,
    _disable_p2g_coh_force_for_test: bool = False,
) -> dict[str, Any]:
    """Run one Stage 3B r2 7-disk cluster arm via locked Stage 3B core + non-mutating observers."""
    try:
        locks_ok, lock_errs = _verify_locked_upstream_hashes(REPO)
    except Exception as exc:
        locks_ok, lock_errs = False, [f"lock_check_exception:{type(exc).__name__}"]
    if not locks_ok:
        raise RuntimeError(f"TECH_HOLD locked upstream hash mismatch: {lock_errs}")

    cmode = str(spec.get("contact_mode", "legacy_node"))
    if cmode != "legacy_node":
        raise ValueError(f"Stage 3B r2 requires contact_mode='legacy_node', got {cmode!r}")
    cells = int(spec["cells"])
    seed = int(spec["seed"])
    mu = float(spec["mu"])
    w_ad = float(spec["w_ad"])
    sigma_c = float(spec.get("sigma_c", cm.SIGMA_C_DEFAULT))
    dt_nom = float(spec["dt_nominal"])
    if w_ad < 0.0:
        raise ValueError(f"w_ad must be >= 0, got {w_ad}")
    ts_coh = cm.compute_cohesive_timestep(cells, w_ad=w_ad, sigma_c=sigma_c, dt_base=dt_nom)
    dt_run = float(ts_coh["dt_eff"]) if w_ad > 0.0 else dt_nom

    geom = build_stage3b_r2_cluster_geometry(seed=seed, cells=cells)
    if custom_phases is not None:
        phases = list(custom_phases)
        y_snap = float(y_b_end_snap_override) if y_b_end_snap_override is not None else None
    else:
        phases = build_stage3b_r2_phases(dt_run)
        if y_b_end_snap_override is not None:
            y_snap = float(y_b_end_snap_override)
        else:
            y_snap = Y_B_END_R2 if n_steps_override is None else None
        if n_steps_override is not None:
            rem = int(n_steps_override)
            clipped = []
            for pname, n_ph, dt_ph, vxb, vyb in phases:
                if rem <= 0:
                    break
                take = min(n_ph, rem)
                clipped.append((pname, take, dt_ph, vxb, vyb))
                rem -= take
            phases = clipped

    # Scoped non-mutating observers (v3.2 §2-1 item 3): zero mutation to locked core state or return values
    dwell_end_obs: dict[int, tuple[int, np.ndarray, np.ndarray, np.ndarray]] = {}
    ke_release_per_disk = [0.0] * 7
    ke_release_captured = False
    ke_release_sum_consistent: bool | None = None
    blade_diag: dict[str, dict[str, Any]] = {
        ph: {"steps": 0, "n_jbn_positive": 0, "max_jbn": 0.0}
        for ph in ("PINCH", "DWELL", "RELEASE", "HOLD_FREE")
    }
    dwell_sh_steps = 0
    dwell_sh_jbn: list[float] = []

    orig_compute_lc_jn = cm.compute_lc_jn
    orig_project_blade = s3b.pilot.project_top_blade_unilateral

    def _observe_lc(xy_in: Any, jn_in: Any, *args: Any, **kwargs: Any) -> Any:
        ret = orig_compute_lc_jn(xy_in, jn_in, *args, **kwargs)
        frame = inspect.currentframe()
        try:
            caller = frame.f_back if frame is not None else None
            if (
                caller is not None
                and caller.f_code.co_name == "_run_multifield_7disk_core"
                and caller.f_lineno == 1555
            ):
                loc = caller.f_locals
                if loc.get("pname") == "DWELL" and loc.get("ph_step") == loc.get("n_ph") and "dm" not in loc:
                    d_orig = int(loc["d_orig"])
                    g_loc = int(loc["g"])
                    nids_d = np.array(loc["node"][loc["fm_d"]], dtype=int, copy=True)
                    xy_c = np.array(xy_in, dtype=float, copy=True)
                    jn_c = np.array(jn_in, dtype=float, copy=True)
                    dwell_end_obs[d_orig] = (g_loc, nids_d, xy_c, jn_c)
        finally:
            del frame
        return ret

    def _observe_blade(
        xy_in: Any,
        mass_in: Any,
        gv_in: Any,
        y_b: Any,
        vxb: Any,
        vyb: Any,
        dt_ph: Any,
        g_in: Any,
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        nonlocal ke_release_captured, ke_release_sum_consistent, dwell_sh_steps
        pname_now: str | None = None
        ph_step_now = 0
        n_ph_now = 0
        frame = inspect.currentframe()
        try:
            caller = frame.f_back if frame is not None else None
            if (
                caller is not None
                and caller.f_code.co_name == "_run_multifield_7disk_core"
                and caller.f_lineno == 1364
            ):
                loc = caller.f_locals
                pname_now = str(loc.get("pname", ""))
                ph_step_now = int(loc.get("ph_step", 0))
                n_ph_now = int(loc.get("n_ph", 0))
                if pname_now == "RELEASE" and ph_step_now == 1 and not ke_release_captured:
                    se_ids_l = loc["se_ids"]
                    vol_l = loc["vol"]
                    v_l = loc["v"]
                    aff_l = loc["affine"]
                    h_l = float(loc["h"])
                    kp_cur_l = float(loc["kp_cur"])
                    for d_act in loc["active_disk_ids"]:
                        m_d = se_ids_l == d_act
                        if np.any(m_d):
                            ke_release_per_disk[int(d_act)] = float(cm.apic_ke(vol_l[m_d], v_l[m_d], aff_l[m_d], h_l))
                    ke_sum = float(math.fsum(ke_release_per_disk))
                    ke_release_sum_consistent = bool(abs(ke_sum - kp_cur_l) <= 1e-12 * max(1.0, abs(kp_cur_l)))
                    ke_release_captured = True
        finally:
            del frame

        ret = orig_project_blade(xy_in, mass_in, gv_in, y_b, vxb, vyb, dt_ph, g_in, *args, **kwargs)
        if pname_now in blade_diag:
            j_bn_v = float(ret[0])
            bd = blade_diag[pname_now]
            bd["steps"] += 1
            if j_bn_v > 0.0:
                bd["n_jbn_positive"] += 1
            if j_bn_v > bd["max_jbn"]:
                bd["max_jbn"] = j_bn_v
            if pname_now == "DWELL" and n_ph_now > 0 and ph_step_now >= (n_ph_now // 2) + 1:
                dwell_sh_steps += 1
                dwell_sh_jbn.append(j_bn_v)
        return ret

    cm.compute_lc_jn = _observe_lc
    s3b.pilot.project_top_blade_unilateral = _observe_blade
    try:
        res = s3b._run_multifield_7disk_core(
            engine,
            arm_id=str(spec["arm_id"]),
            cells=cells,
            seed=seed,
            mu=mu,
            w_ad=w_ad,
            sigma_c=sigma_c,
            dt_nominal=dt_nom,
            phases=phases,
            x=geom["x"],
            vol=geom["vol"],
            se_ids=geom["se_ids"],
            se_centers=geom["se_centers"],
            am_center=geom["am_center"],
            y_blade0=float(y_blade0_override) if y_blade0_override is not None else Y_BLADE0_R2,
            y_b_end_snap=y_snap,
            bmask=geom["bmask"],
            ap=geom["ap"],
            per_disk_pairs=geom["per_disk_pairs"],
            limit_s=float(spec.get("limit_s", DEFAULT_ARM_LIMIT_S)),
            init_disk_vel_override=init_disk_vel_override,
            enable_ledger=True,
            registration=str(spec.get("registration", STAGE3B0_R2_REGISTRATION)),
            study_scope=str(spec.get("study_scope", STAGE3B0_R2_STUDY_SCOPE)),
            w_star=float(spec.get("w_star", w_ad / (cm.SIGMA_Y * cm.D_SE))),
            n_sub=int(ts_coh["n_sub"]) if w_ad > 0.0 else 1,
            ts_coh=ts_coh,
            _disable_p2g_coh_force_for_test=_disable_p2g_coh_force_for_test,
        )
    finally:
        cm.compute_lc_jn = orig_compute_lc_jn
        s3b.pilot.project_top_blade_unilateral = orig_project_blade

    # Compute exact integer lattice ray-key support & corrected arc widths per disk
    n_pos_per_disk = [0] * 7
    n_dir_per_disk = [0] * 7
    lc_corr_per_disk = [0.0] * 7
    for d in range(7):
        obs = dwell_end_obs.get(d)
        if obs is not None:
            g_loc, nids_d, xy_c, jn_c = obs
            lat = compute_lc_jn_corrected_lattice(
                xy_c,
                jn_c,
                g_loc,
                am_center=(float(geom["am_center"][0]), float(geom["am_center"][1])),
                r_am=cm.R_AM,
                node_ids=nids_d,
            )
            n_pos_per_disk[d] = int(lat["n_pos"])
            n_dir_per_disk[d] = int(lat["n_dir"])
            lc_corr_per_disk[d] = float(lat["L_c_jn_corrected"])

    u_el_per_disk = [float(v) for v in res.get("u_el_release_start_per_disk", [0.0] * 7)]
    lc_theta_total = float(res.get("L_c_theta_total", 0.0))
    pin_info = compute_pinched_subset_and_lambdas(
        n_dir_per_disk=n_dir_per_disk,
        lc_corr_per_disk=lc_corr_per_disk,
        u_el_per_disk=u_el_per_disk,
        ke_per_disk=ke_release_per_disk,
        lc_theta_total=lc_theta_total,
        w_ad=w_ad,
    )

    res_out = dict(res)
    res_out.update({
        "posthoc_amendment": POSTHOC_AMENDMENT,
        "amendment_id": AMENDMENT_ID,
        "y_blade0": float(y_blade0_override) if y_blade0_override is not None else Y_BLADE0_R2,
        "y_b_end_r2": Y_B_END_R2,
        "y_rel_end_r2": Y_REL_END_R2,
        "L_c_jn_per_disk_raw": [float(v) for v in res.get("L_c_jn_per_disk", [0.0] * 7)],
        "L_c_jn_total_raw": float(res.get("L_c_jn_total", 0.0)),
        "n_pos_am_nodes_dwell_end_per_disk": n_pos_per_disk,
        "n_distinct_am_dir_dwell_end_per_disk": n_dir_per_disk,
        "L_c_jn_corrected_per_disk": lc_corr_per_disk,
        "ke_apic_release_start_per_disk": ke_release_per_disk,
        "ke_release_start_sum_consistent": ke_release_sum_consistent,
        **pin_info,
        "blade_projection_diag": {
            **blade_diag,
            "n_hold_free_jbn_pos": int(blade_diag["HOLD_FREE"]["n_jbn_positive"]),
            "max_hold_free_jbn": float(blade_diag["HOLD_FREE"]["max_jbn"]),
        },
        "dwell_second_half_diag": {
            "steps": int(dwell_sh_steps),
            "jbn_sum": float(math.fsum(dwell_sh_jbn)),
        },
    })
    return s3b._sanitize_json(res_out)


# ---------------------------------------------------------------------------
# 4. Arm Matrices (3B-0 r2 7 Arms, 3B-1 r2 9+1 Arms) & Fail-Closed Evaluators
# ---------------------------------------------------------------------------

def build_stage3b0_r2_specs(limit_s: float = DEFAULT_ARM_LIMIT_S) -> list[dict[str, Any]]:
    """Build ratified Stage 3B-0 r2 7-arm W_ad=0 matrix (v3.2 §3-1, LPT order)."""
    dt36 = cm.dt_cfl(36)
    dt24 = cm.dt_cfl(24)
    raw = [
        ("S3B0R2_C36_MU50_DT36H_S202", "DT36_CHECK", 36, 0.5 * dt36, 202),
        ("S3B0R2_C36_MU50_DT36_S202", "GRID_LADDER_BASE", 36, dt36, 202),
        ("S3B0R2_C36_MU50_DT36_S101", "SEED_NEG_CTRL", 36, dt36, 101),
        ("S3B0R2_C24_MU50_DT24H_S202", "DT24_LADDER", 24, 0.5 * dt24, 202),
        ("S3B0R2_C24_MU50_DT36_S202", "GRID_LADDER", 24, dt36, 202),
        ("S3B0R2_C24_MU50_DT24_S202", "DT24_LADDER", 24, dt24, 202),
        ("S3B0R2_C18_MU50_DT36_S202", "GRID_LADDER", 18, dt36, 202),
    ]
    specs: list[dict[str, Any]] = []
    for aid, grp, c, dt_b, sd in raw:
        planned = sum(p[1] for p in build_stage3b_r2_phases(dt_b))
        specs.append({
            "arm_id": aid,
            "group": grp,
            "registration": STAGE3B0_R2_REGISTRATION,
            "study_scope": STAGE3B0_R2_STUDY_SCOPE,
            "cells": int(c),
            "seed": int(sd),
            "mu": 0.5,
            "w_star": 0.0,
            "w_ad": 0.0,
            "sigma_c_over_sigma_y": 0.5,
            "sigma_c": cm.SIGMA_C_DEFAULT,
            "contact_mode": "legacy_node",
            "dt_nominal": float(dt_b),
            "dt_eff": float(dt_b),
            "n_sub": 1,
            "T_coh_over_dt_eff": None,
            "planned_steps": int(planned),
            "limit_s": float(limit_s),
        })
    assert len(specs) == 7
    return specs


def build_stage3b1_r2_specs(
    limit_s: float = DEFAULT_ARM_LIMIT_S,
    *,
    include_cond_w1e4: bool = False,
) -> list[dict[str, Any]]:
    """Build ratified Stage 3B-1 r2 9-arm (or 10-arm with conditional W1e4) 36c W* sweep matrix (v3.2 §3-2)."""
    dt36 = cm.dt_cfl(36)
    rows = [
        ("S3B1R2_C36_MU50_W3e4_SC05_S202", "PRIMARY_SWEEP", 3e-4, 0.5, 202, dt36),
        ("S3B1R2_C36_MU50_W1e3_SC05_S202", "PRIMARY_SWEEP", 1e-3, 0.5, 202, dt36),
        ("S3B1R2_C36_MU50_W3e3_SC05_S202", "PRIMARY_SWEEP", 3e-3, 0.5, 202, dt36),
        ("S3B1R2_C36_MU50_W1e2_SC05_S202", "PRIMARY_SWEEP", 1e-2, 0.5, 202, dt36),
        ("S3B1R2_C36_MU50_W3e2_SC05_S202", "PRIMARY_SWEEP", 3e-2, 0.5, 202, dt36),
        ("S3B1R2_C36_MU50_W1e3_SC10_S202", "SIGMA_C_PAIR", 1e-3, 1.0, 202, dt36),
        ("S3B1R2_C36_MU50_W3e3_SC10_S202", "SIGMA_C_PAIR", 3e-3, 1.0, 202, dt36),
        ("S3B1R2_C36_MU50_W3e3_SC05_S101", "SEED_CHECK", 3e-3, 0.5, 101, dt36),
        ("S3B1R2_C36_MU50_W3e3_SC05_S202_DT2", "DT36_CHECK", 3e-3, 0.5, 202, 0.5 * dt36),
    ]
    if include_cond_w1e4:
        rows.append(("S3B1R2_C36_MU50_W1e4_SC05_S202", "CONDITIONAL_LOWER_EXT", 1e-4, 0.5, 202, dt36))

    specs: list[dict[str, Any]] = []
    for aid, grp, w_star, sc_rat, sd, dt_b in rows:
        w_ad = float(w_star) * cm.SIGMA_Y * cm.D_SE
        sigma_c = float(sc_rat) * cm.SIGMA_Y
        ts = cm.compute_cohesive_timestep(36, w_ad=w_ad, sigma_c=sigma_c, dt_base=dt_b)
        planned = sum(p[1] for p in build_stage3b_r2_phases(float(ts["dt_eff"])))
        specs.append({
            "arm_id": aid,
            "group": grp,
            "registration": STAGE3B1_R2_REGISTRATION,
            "study_scope": STAGE3B1_R2_STUDY_SCOPE,
            "cells": 36,
            "seed": int(sd),
            "mu": 0.5,
            "w_star": float(w_star),
            "w_ad": w_ad,
            "sigma_c_over_sigma_y": float(sc_rat),
            "sigma_c": sigma_c,
            "contact_mode": "legacy_node",
            "dt_nominal": float(dt_b),
            "dt_eff": float(ts["dt_eff"]),
            "n_sub": int(ts["n_sub"]),
            "T_coh_over_dt_eff": float(ts["T_coh_over_dt_eff"]),
            "planned_steps": int(planned),
            "limit_s": float(limit_s),
        })
    return specs


def _verify_arm_spec_and_ledger_r2(r: Any, sp: dict[str, Any], *, require_tcoh_20: bool) -> dict[str, Any]:
    """Fail-closed r2 receipt validator (B-01 + B-02 + IM-02/03): r2 schedule, frozen _verify_finite_gl, & B-01 consistency."""
    if not isinstance(r, dict):
        return {"pass": False, "errors": ["missing_receipt"]}
    errs: list[str] = []

    phase_bounds: dict[str, tuple[int, int, float, float, float, float]] = {}
    s_acc = 0
    t_acc = 0.0
    for pname_b, n_ph_b, dt_ph_b, _, _ in build_stage3b_r2_phases(float(sp["dt_eff"])):
        phase_bounds[pname_b] = (
            s_acc + 1,
            s_acc + n_ph_b,
            t_acc,
            float(dt_ph_b),
            t_acc + dt_ph_b,
            t_acc + n_ph_b * dt_ph_b,
        )
        s_acc += n_ph_b
        t_acc += n_ph_b * dt_ph_b

    def _expected_time_for_step(pname_q: str, step_q: int) -> float:
        s_lo_q, _, t_prev_q, dt_q, _, _ = phase_bounds[pname_q]
        return t_prev_q + (step_q - s_lo_q + 1) * dt_q

    # Metadata, identity & mandatory scope labels
    if r.get("arm_id") != sp["arm_id"]:
        errs.append(f"arm_id:{r.get('arm_id')}!={sp['arm_id']}")
    if r.get("registration") != sp["registration"]:
        errs.append(f"registration:{r.get('registration')}!={sp['registration']}")
    if r.get("study_scope") != sp["study_scope"]:
        errs.append(f"study_scope:{r.get('study_scope')}!={sp['study_scope']}")
    if r.get("label") != LABEL:
        errs.append(f"label:{r.get('label')}!={LABEL}")
    if r.get("design_decision_note") != DESIGN_DECISION_NOTE:
        errs.append("design_decision_note_mismatch")
    if r.get("posthoc_amendment") is not True or r.get("amendment_id") != AMENDMENT_ID:
        errs.append("posthoc_amendment_marker_invalid")
    for fk in ("physics_result", "stage3_go", "three_dimensional_go"):
        if r.get(fk) is not False:
            errs.append(f"scope_flag_{fk}_not_false")
    if r.get("se_se_normal_mode") != s3b.SE_SE_NORMAL_MODE_STAGE3B:
        errs.append(f"se_se_normal_mode:{r.get('se_se_normal_mode')}")

    for yk, ywant in (("y_blade0", Y_BLADE0_R2), ("y_b_end_r2", Y_B_END_R2), ("y_rel_end_r2", Y_REL_END_R2)):
        yv = s3b._safe_finite_float(r.get(yk))
        if yv is None or abs(yv - ywant) > 1e-12:
            errs.append(f"{yk}_mismatch")

    status_v = r.get("status")
    if (not isinstance(status_v, str)) or (status_v not in s3b.VALID_3B_COMPLETE_STATUSES):
        errs.append(f"status:{type(status_v).__name__}")
    if r.get("pinch_dwell_completed") is not True:
        errs.append("pinch_dwell_not_completed")

    # Completeness checks against r2 schedule (RI-01: exact planned_steps, sim_time, tail_window_steps, grid, h, blade err)
    steps_v = s3b._safe_exact_int(r.get("steps_done"))
    if steps_v is None or steps_v != int(sp["planned_steps"]):
        errs.append(f"steps_done:{r.get('steps_done')}!={sp['planned_steps']}")
    sim_t = s3b._safe_finite_float(r.get("sim_time"))
    if sim_t is None or abs(sim_t - T_TOTAL_STAGE3B_R2) > TIME_STEP_FP_TOL:
        errs.append(f"sim_time_mismatch:{r.get('sim_time')}")

    hf_s_lo, hf_s_hi, _, hf_dt, _, _ = phase_bounds["HOLD_FREE"]
    hf_n = hf_s_hi - hf_s_lo + 1
    exp_tail_steps = min(hf_n, int(math.ceil(s3b.TAIL_WINDOW_TIME / float(hf_dt))))
    tail_n = s3b._safe_exact_int(r.get("tail_window_steps"))
    if tail_n is None or tail_n != exp_tail_steps:
        errs.append(f"tail_window_steps_mismatch:{r.get('tail_window_steps')}!={exp_tail_steps}")

    # Numerical spec matching (including exact grid, h, and dwell blade error)
    c_v = s3b._safe_exact_int(r.get("cells"))
    if c_v is None or c_v != int(sp["cells"]):
        errs.append(f"cells:{r.get('cells')}!={sp['cells']}")
    exp_grid = cm.validate_lattice_cells(int(sp["cells"]), require_common_100=True)
    g_v = s3b._safe_exact_int(r.get("grid"))
    if g_v is None or g_v != exp_grid:
        errs.append(f"grid:{r.get('grid')}!={exp_grid}")
    h_v = s3b._safe_finite_float(r.get("h"))
    exp_h = 1.0 / float(exp_grid)
    if h_v is None or abs(h_v - exp_h) > 1e-12 * exp_h:
        errs.append("h_mismatch_or_nonfinite")
    dwell_err_v = s3b._safe_finite_float(r.get("max_abs_y_blade_err_dwell"))
    if dwell_err_v is None or dwell_err_v != 0.0:
        errs.append("max_abs_y_blade_err_dwell_nonzero")
    sd_v = s3b._safe_exact_int(r.get("seed"))
    if sd_v is None or sd_v != int(sp["seed"]):
        errs.append(f"seed:{r.get('seed')}!={sp['seed']}")
    mu_v = s3b._safe_finite_float(r.get("mu"))
    if mu_v is None or abs(mu_v - float(sp["mu"])) > 1e-12:
        errs.append("mu_mismatch_or_nonfinite")
    w_v = s3b._safe_finite_float(r.get("w_ad"))
    if w_v is None or w_v < 0.0 or abs(w_v - float(sp["w_ad"])) > 1e-15 * max(1.0, abs(float(sp["w_ad"]))):
        errs.append("w_ad_mismatch_or_nonfinite")
    sc_v = s3b._safe_finite_float(r.get("sigma_c"))
    if sc_v is None or sc_v <= 0.0 or abs(sc_v - float(sp["sigma_c"])) > 1e-15 * max(1.0, abs(float(sp["sigma_c"]))):
        errs.append("sigma_c_mismatch_or_nonfinite")
    cmode_v = r.get("contact_mode")
    if (not isinstance(cmode_v, str)) or (cmode_v != "legacy_node"):
        errs.append("contact_mode_invalid")
    dtn_v = s3b._safe_finite_float(r.get("dt_nominal"))
    if dtn_v is None or abs(dtn_v - float(sp["dt_nominal"])) > 1e-15 * max(1.0, abs(float(sp["dt_nominal"]))):
        errs.append("dt_nominal_mismatch_or_nonfinite")
    dte_v = s3b._safe_finite_float(r.get("dt_eff"))
    if dte_v is None or abs(dte_v - float(sp["dt_eff"])) > 1e-15 * max(1.0, abs(float(sp["dt_eff"]))):
        errs.append("dt_eff_mismatch_or_nonfinite")

    adh = s3b._safe_dict(r.get("adhesion"))
    exp_adh_en = bool(float(sp["w_ad"]) > 0.0)
    if type(adh.get("enabled")) is not bool or adh.get("enabled") is not exp_adh_en:
        errs.append(f"adhesion_enabled_mismatch:{adh.get('enabled')}!={exp_adh_en}")
    nsub_v = s3b._safe_exact_int(adh.get("n_sub"))
    if nsub_v is None or nsub_v != int(sp["n_sub"]):
        errs.append(f"n_sub:{adh.get('n_sub')}!={sp['n_sub']}")
    if require_tcoh_20:
        tr = s3b._safe_finite_float(adh.get("T_coh_over_dt_eff"))
        if tr is None or tr < 20.0:
            errs.append("T_coh_over_dt_eff_lt_20")

    # RI-01: dual cum_D_coh consistency (adhesion vs ledger_summary) & zero-cohesion adhesion fields on W_ad==0
    led_dcoh = s3b._safe_finite_float(s3b._safe_dict(r.get("ledger_summary")).get("cum_D_coh"))
    adh_dcoh = s3b._safe_finite_float(adh.get("cum_D_coh"))
    if "cum_D_coh" not in adh or adh_dcoh is None or adh_dcoh < 0.0:
        errs.append("adhesion_cum_D_coh_missing_or_invalid")
    elif led_dcoh is not None:
        if not exp_adh_en:
            if abs(adh_dcoh) > 1e-15 or abs(led_dcoh) > 1e-15:
                errs.append("cum_D_coh_nonzero_on_wad0")
            if abs(adh_dcoh - led_dcoh) > 1e-15:
                errs.append("cum_D_coh_adhesion_ledger_mismatch")
        else:
            if (led_dcoh == 0.0 and adh_dcoh != 0.0) or (
                led_dcoh != 0.0 and abs(adh_dcoh - led_dcoh) > 1e-12 * max(abs(adh_dcoh), abs(led_dcoh))
            ):
                errs.append("cum_D_coh_adhesion_ledger_mismatch")
    if "w_ad" in adh:
        aw = s3b._safe_finite_float(adh.get("w_ad"))
        if aw is None or abs(aw - float(sp["w_ad"])) > 1e-15 * max(1.0, abs(float(sp["w_ad"]))):
            errs.append("adhesion_w_ad_mismatch")
    if "w_star" in adh:
        aws = s3b._safe_finite_float(adh.get("w_star"))
        if aws is None or abs(aws - float(sp["w_star"])) > 1e-15 * max(1.0, abs(float(sp["w_star"]))):
            errs.append("adhesion_w_star_mismatch")
    for ak_int in ("active_coh_particles_max", "ruptured_particles_end"):
        if ak_int in adh:
            ai_v = s3b._safe_exact_int(adh.get(ak_int))
            if ai_v is None or ai_v < 0 or ((not exp_adh_en) and ai_v != 0):
                errs.append(f"adhesion_{ak_int}_invalid")
    for ak_flt in ("max_E_coh", "cum_e_coh_exit"):
        if ak_flt in adh:
            af_v = s3b._safe_finite_float(adh.get(ak_flt))
            if af_v is None or af_v < 0.0 or ((not exp_adh_en) and abs(af_v) > 1e-15):
                errs.append(f"adhesion_{ak_flt}_invalid")
    if "cum_D_coh_per_disk" in adh:
        cpd = adh.get("cum_D_coh_per_disk")
        if not isinstance(cpd, list) or len(cpd) != 7 or any(
            (s3b._safe_finite_float(v) is None) or (float(s3b._safe_finite_float(v)) < 0.0) for v in cpd  # type: ignore[arg-type]
        ):
            errs.append("adhesion_cum_D_coh_per_disk_invalid")
        elif (not exp_adh_en) and any(abs(float(v)) > 1e-15 for v in cpd):
            errs.append("adhesion_cum_D_coh_per_disk_nonzero_on_wad0")

    # RI-01: mandatory presence & non-negativity of core load & raw minimum observables (allows scientific 0.0 HOLD)
    for ok_key in ("I_pinch", "P_bar_W", "P_bar_W_half", "P_bar_W_double", "P_dwell"):
        ov = s3b._safe_finite_float(r.get(ok_key))
        if ov is None or ov < 0.0:
            errs.append(f"{ok_key}_missing_or_invalid")

    jbn_v = s3b._safe_finite_float(r.get("min_j_bn"))
    jbn_ok = (jbn_v is not None) and (jbn_v >= 0.0)
    if not jbn_ok:
        errs.append("min_j_bn_invalid")
    amjn_v = s3b._safe_finite_float(r.get("min_am_jn_node"))
    amjn_raw_v = s3b._safe_finite_float(r.get("min_am_jn_node_raw"))
    amjn_ok = (
        (amjn_v is not None)
        and (amjn_v >= 0.0)
        and ("min_am_jn_node_raw" in r)
        and (amjn_raw_v is not None)
        and (amjn_raw_v >= 0.0)
        and (
            (amjn_v == 0.0 and amjn_raw_v == 0.0)
            or (amjn_v > 0.0 and abs(amjn_raw_v - amjn_v) <= 1e-12 * max(abs(amjn_raw_v), abs(amjn_v)))
        )
    )
    if not amjn_ok:
        errs.append("min_am_jn_node_invalid")

    bth = r.get("bar_theta_react_total_deg")
    if not isinstance(bth, dict):
        errs.append("bar_theta_react_total_deg_missing")
    else:
        for wk in ("eps_half", "eps", "eps_double"):
            tv = s3b._safe_finite_float(bth.get(wk))
            if tv is None or tv < 0.0 or tv > 360.0:
                errs.append(f"bar_theta_{wk}_out_of_range")

    # 3-category counts & COMPLETE_ALL_EXITED consistency
    na = s3b._safe_exact_int(r.get("n_attached"))
    ns = s3b._safe_exact_int(r.get("n_separated"))
    ne = s3b._safe_exact_int(r.get("n_domain_exit"))
    cats = r.get("per_disk_categories")
    cats_ok = (
        na is not None and ns is not None and ne is not None
        and (na >= 0 and ns >= 0 and ne >= 0)
        and (na + ns + ne == 7)
        and isinstance(cats, list) and len(cats) == 7
        and all(isinstance(c_cat, str) and (c_cat in s3b.VALID_3CAT) for c_cat in cats)
        and sum(1 for c_cat in cats if c_cat == "ATTACHED") == na
        and sum(1 for c_cat in cats if c_cat == "SEPARATED") == ns
        and sum(1 for c_cat in cats if c_cat == "DOMAIN_EXIT") == ne
    )
    if not cats_ok:
        errs.append("3cat_count_or_labels_invalid")
    else:
        if (status_v == "COMPLETE_ALL_EXITED") != (ne == 7):
            errs.append("status_all_exited_mismatch")

    # B-02: delegate ledger verification strictly to frozen Stage 3B _verify_finite_gl
    gl = s3b._verify_finite_gl(r.get("ledger_summary"), w_ad_expected=float(sp["w_ad"]))
    if not gl.get("pass"):
        errs.append("gate_GL_failed")

    # IM-02: exited_disks & per_disk_separation cross-consistency against r2 phase_bounds
    ex_disks = r.get("exited_disks")
    if cats_ok:
        expected_ex_keys = {str(d) for d, c_cat in enumerate(cats) if c_cat == "DOMAIN_EXIT"}
        if not isinstance(ex_disks, dict) or set(ex_disks.keys()) != expected_ex_keys:
            errs.append("exited_disks_keys_mismatch")
        else:
            sum_ex_e = 0.0
            for dk, ed in ex_disks.items():
                if not isinstance(ed, dict):
                    errs.append(f"exited_disk_{dk}_not_dict")
                    continue
                if s3b._safe_exact_int(ed.get("disk_id")) != int(dk):
                    errs.append(f"exited_disk_{dk}_id_mismatch")
                ex_ph = ed.get("exit_phase")
                ex_st = s3b._safe_exact_int(ed.get("exit_step"))
                ex_tm = s3b._safe_finite_float(ed.get("exit_time"))
                ex_cv = ed.get("com_v")
                ex_cv_ok = isinstance(ex_cv, list) and len(ex_cv) == 2 and all(s3b._safe_finite_float(v) is not None for v in ex_cv)
                if not ex_cv_ok:
                    errs.append(f"exited_disk_{dk}_com_v_invalid")
                if (not isinstance(ex_ph, str)) or (ex_ph not in ("RELEASE", "HOLD_FREE")):
                    errs.append(f"exited_disk_{dk}_phase_invalid")
                else:
                    s_lo, s_hi, _, _, t_lo, t_hi = phase_bounds[ex_ph]
                    if ex_st is None or ex_st < s_lo or ex_st > s_hi:
                        errs.append(f"exited_disk_{dk}_step_out_of_phase_bounds")
                    else:
                        t_exp_e = _expected_time_for_step(ex_ph, ex_st)
                        if (
                            ex_tm is None
                            or ex_tm < t_lo - TIME_STEP_FP_TOL
                            or ex_tm > t_hi + TIME_STEP_FP_TOL
                            or abs(ex_tm - t_exp_e) > TIME_STEP_FP_TOL
                        ):
                            errs.append(f"exited_disk_{dk}_time_mismatch_for_step")
                kt = s3b._safe_finite_float(ed.get("ke_trans_d"))
                ka = s3b._safe_finite_float(ed.get("ke_affine_d"))
                kap = s3b._safe_finite_float(ed.get("ke_apic_d"))
                uel = s3b._safe_finite_float(ed.get("u_el_d"))
                eco = s3b._safe_finite_float(ed.get("e_coh_d"))
                de = s3b._safe_finite_float(ed.get("delta_e_exit_d"))
                if any(v is None for v in (kt, ka, kap, uel, eco, de)):
                    errs.append(f"exited_disk_{dk}_nonfinite_energy")
                else:
                    assert kt is not None and ka is not None and kap is not None
                    assert uel is not None and eco is not None and de is not None
                    if kt < 0.0 or ka < 0.0 or kap < 0.0 or uel < -1e-15 or eco < -1e-15 or de < 0.0:
                        errs.append(f"exited_disk_{dk}_negative_energy")
                    if abs(kap - (kt + ka)) > 1e-12 * max(1.0, abs(kap)):
                        errs.append(f"exited_disk_{dk}_apic_sum_mismatch")
                    if abs(de - (kap + uel + eco)) > 1e-12 * max(1.0, abs(de)):
                        errs.append(f"exited_disk_{dk}_delta_e_mismatch")
                    sum_ex_e += de
            cum_ex = s3b._safe_finite_float(s3b._safe_dict(r.get("ledger_summary")).get("cum_E_exit"))
            if cum_ex is None or abs(cum_ex - sum_ex_e) > 1e-12 * max(1.0, abs(cum_ex), abs(sum_ex_e)):
                errs.append("cum_E_exit_sum_mismatch")

    psep = r.get("per_disk_separation")
    if cats_ok:
        if not isinstance(psep, list) or len(psep) != 7:
            errs.append("per_disk_separation_missing_or_len")
        else:
            for d, entry in enumerate(psep):
                if not isinstance(entry, dict) or s3b._safe_exact_int(entry.get("disk_id")) != d or entry.get("outcome_category") != cats[d]:
                    errs.append(f"per_disk_separation_{d}_mismatch")
                    continue
                if cats[d] == "SEPARATED":
                    s_st = s3b._safe_exact_int(entry.get("separation_step"))
                    s_ph = entry.get("separation_phase")
                    s_tm = s3b._safe_finite_float(entry.get("separation_time"))
                    s_ke = s3b._safe_finite_float(entry.get("separation_ke"))
                    s_cv = entry.get("separation_com_v")
                    cv_ok = isinstance(s_cv, list) and len(s_cv) == 2 and all(s3b._safe_finite_float(x_v) is not None for x_v in s_cv)
                    if (not isinstance(s_ph, str)) or (s_ph not in ("RELEASE", "HOLD_FREE")):
                        errs.append(f"per_disk_separation_{d}_phase_invalid")
                    else:
                        s_lo, s_hi, _, _, t_lo, t_hi = phase_bounds[s_ph]
                        if s_st is None or s_st < s_lo or s_st > s_hi:
                            errs.append(f"per_disk_separation_{d}_step_out_of_phase_bounds")
                        else:
                            t_exp_s = _expected_time_for_step(s_ph, s_st)
                            if (
                                s_tm is None
                                or s_tm < t_lo - TIME_STEP_FP_TOL
                                or s_tm > t_hi + TIME_STEP_FP_TOL
                                or abs(s_tm - t_exp_s) > TIME_STEP_FP_TOL
                            ):
                                errs.append(f"per_disk_separation_{d}_time_mismatch_for_step")
                    if s_ke is None or s_ke < 0.0 or not cv_ok:
                        errs.append(f"per_disk_separation_{d}_kinematics_invalid")
                    if entry.get("exit_step") is not None or entry.get("exit_phase") is not None:
                        errs.append(f"per_disk_separation_{d}_unexpected_exit_fields")
                elif cats[d] == "DOMAIN_EXIT":
                    if not (isinstance(ex_disks, dict) and str(d) in ex_disks and isinstance(ex_disks[str(d)], dict)):
                        errs.append(f"per_disk_separation_{d}_missing_exited_disk")
                    else:
                        ed_d = ex_disks[str(d)]
                        if s3b._safe_exact_int(entry.get("exit_step")) != s3b._safe_exact_int(ed_d.get("exit_step")):
                            errs.append(f"per_disk_separation_{d}_exit_step_mismatch")
                        ep_e = entry.get("exit_phase")
                        if (not isinstance(ep_e, str)) or ep_e != ed_d.get("exit_phase"):
                            errs.append(f"per_disk_separation_{d}_exit_phase_mismatch")
                    for sk in ("separation_step", "separation_phase", "separation_time", "separation_com_v", "separation_ke"):
                        if entry.get(sk) is not None:
                            errs.append(f"per_disk_separation_{d}_unexpected_{sk}")
                else:
                    for sk in ("separation_step", "separation_phase", "separation_time", "separation_com_v", "separation_ke", "exit_step", "exit_phase"):
                        if entry.get(sk) is not None:
                            errs.append(f"per_disk_separation_{d}_unexpected_{sk}")

    # B-01 v3.2 §2-3 internal consistency: raw, support counts, corrected arc, S_pinched, u_el_pinched, Lambda_*_pinched_el
    def _chk_len7_nonneg_int(key: str) -> list[int] | None:
        arr = r.get(key)
        if not isinstance(arr, list) or len(arr) != 7:
            errs.append(f"{key}_invalid_len")
            return None
        vals: list[int] = []
        for x_i in arr:
            iv = s3b._safe_exact_int(x_i)
            if iv is None or iv < 0:
                errs.append(f"{key}_invalid_entry")
                return None
            vals.append(iv)
        return vals

    def _chk_len7_nonneg_float(key: str) -> list[float] | None:
        arr = r.get(key)
        if not isinstance(arr, list) or len(arr) != 7:
            errs.append(f"{key}_invalid_len")
            return None
        vals: list[float] = []
        for x_f in arr:
            fv = s3b._safe_finite_float(x_f)
            if fv is None or fv < 0.0:
                errs.append(f"{key}_invalid_entry")
                return None
            vals.append(fv)
        return vals

    def _rel_match(got_val: float | None, exp_val: float, *, rel_tol: float = 1e-12) -> bool:
        if got_val is None or not math.isfinite(exp_val):
            return False
        if exp_val == 0.0:
            return got_val == 0.0
        return abs(got_val - exp_val) <= rel_tol * max(abs(got_val), abs(exp_val))

    def _safe_fsum(vals: list[float], tag: str) -> float | None:
        try:
            s_val = float(math.fsum(vals))
            if not math.isfinite(s_val):
                errs.append(f"{tag}_sum_nonfinite")
                return None
            return s_val
        except OverflowError:
            errs.append(f"{tag}_sum_overflow")
            return None

    # RI-01: mandatory explicit n_unobserved == 0, tail AM impulse & tail active cohesion matched to frozen classifier
    if "n_unobserved" not in r or s3b._safe_exact_int(r.get("n_unobserved")) != 0:
        errs.append("n_unobserved_missing_or_nonzero")
    tail_jns_l = _chk_len7_nonneg_float("per_disk_tail_am_jn_max")
    tail_coh_l = _chk_len7_nonneg_int("per_disk_tail_active_coh_max")
    if float(sp["w_ad"]) == 0.0 and tail_coh_l is not None:
        if any(c != 0 for c in tail_coh_l):
            errs.append("tail_active_coh_nonzero_on_wad0")
    if cats_ok and tail_jns_l is not None and tail_coh_l is not None:
        for d in range(7):
            exp_cat = s3b.classify_disk_3cat(cats[d] == "DOMAIN_EXIT", [tail_jns_l[d]], [tail_coh_l[d]])
            if exp_cat != cats[d]:
                errs.append(f"tail_classifier_mismatch_disk_{d}:{cats[d]}!={exp_cat}")

    n_pos_l = _chk_len7_nonneg_int("n_pos_am_nodes_dwell_end_per_disk")
    n_dir_l = _chk_len7_nonneg_int("n_distinct_am_dir_dwell_end_per_disk")
    lc_raw_l = _chk_len7_nonneg_float("L_c_jn_per_disk_raw")
    lc_orig_l = _chk_len7_nonneg_float("L_c_jn_per_disk")
    lc_corr_l = _chk_len7_nonneg_float("L_c_jn_corrected_per_disk")
    u_el_l = _chk_len7_nonneg_float("u_el_release_start_per_disk")
    ke_l = _chk_len7_nonneg_float("ke_apic_release_start_per_disk")
    lc_th_v = s3b._safe_finite_float(r.get("L_c_theta_total"))
    if lc_th_v is None or lc_th_v < 0.0:
        errs.append("L_c_theta_total_invalid")

    # RI-02: theta_react_dwell_end_deg.eps <-> L_c_theta_total consistency
    th_dw = r.get("theta_react_dwell_end_deg")
    if not isinstance(th_dw, dict):
        errs.append("theta_react_dwell_end_deg_missing")
    else:
        th_dw_eps = s3b._safe_finite_float(th_dw.get("eps"))
        if th_dw_eps is None or th_dw_eps < 0.0 or th_dw_eps > 360.0:
            errs.append("theta_react_dwell_end_deg_eps_invalid")
        elif lc_th_v is not None:
            exp_lc_th = float(cm.R_AM * math.radians(th_dw_eps))
            if not _rel_match(lc_th_v, exp_lc_th):
                errs.append("L_c_theta_total_mismatch_theta_dwell_end")

    # RI-02: per-disk KE sum == ke_release_start_cluster, e_tot consistency, and sum_consistent flag == True
    if r.get("ke_release_start_sum_consistent") is not True:
        errs.append("ke_release_start_sum_consistent_not_true")
    ke_cl_v = s3b._safe_finite_float(r.get("ke_release_start_cluster"))
    e_tot_cl_v = s3b._safe_finite_float(r.get("e_tot_release_start_cluster"))
    if ke_cl_v is None or ke_cl_v < 0.0:
        errs.append("ke_release_start_cluster_invalid")
    if e_tot_cl_v is None or e_tot_cl_v < 0.0:
        errs.append("e_tot_release_start_cluster_invalid")
    if ke_l is not None and ke_cl_v is not None:
        ke_sum_v = _safe_fsum(ke_l, "ke_apic_release_start_per_disk")
        if ke_sum_v is not None and not _rel_match(ke_sum_v, ke_cl_v):
            errs.append("ke_per_disk_sum_mismatch_cluster_ke")

    if n_pos_l is not None and n_dir_l is not None and lc_raw_l is not None and lc_corr_l is not None:
        if lc_orig_l is not None:
            for d in range(7):
                if lc_orig_l[d] != lc_raw_l[d]:
                    errs.append(f"L_c_jn_per_disk_raw_mismatch_disk_{d}")
        for d in range(7):
            if n_dir_l[d] > n_pos_l[d]:
                errs.append(f"n_dir_gt_n_pos_disk_{d}")
            if (n_pos_l[d] == 0) != (n_dir_l[d] == 0):
                errs.append(f"n_pos_n_dir_zero_contradiction_disk_{d}")
            if n_pos_l[d] == 0 and lc_raw_l[d] != 0.0:
                errs.append(f"raw_nonzero_with_zero_nodes_disk_{d}")
            if n_dir_l[d] < 2 and lc_corr_l[d] != 0.0:
                errs.append(f"corrected_nonzero_with_lt2_dirs_disk_{d}")
            if n_dir_l[d] >= 2 and lc_corr_l[d] <= 0.0:
                errs.append(f"corrected_nonpos_with_ge2_dirs_disk_{d}")

        lc_raw_tot = s3b._safe_finite_float(r.get("L_c_jn_total_raw"))
        lc_orig_tot = s3b._safe_finite_float(r.get("L_c_jn_total"))
        exp_raw_tot = _safe_fsum(lc_raw_l, "L_c_jn_per_disk_raw")
        if exp_raw_tot is not None:
            if not _rel_match(lc_raw_tot, exp_raw_tot):
                errs.append("L_c_jn_total_raw_mismatch")
            if not _rel_match(lc_orig_tot, exp_raw_tot):
                errs.append("L_c_jn_total_mismatch")

        lc_corr_tot = s3b._safe_finite_float(r.get("L_c_jn_corrected_total"))
        exp_corr_tot = _safe_fsum(lc_corr_l, "L_c_jn_corrected_per_disk")
        if exp_corr_tot is not None and not _rel_match(lc_corr_tot, exp_corr_tot):
            errs.append("L_c_jn_corrected_total_mismatch")

        if u_el_l is not None and ke_l is not None and lc_th_v is not None and w_v is not None and w_v >= 0.0:
            try:
                exp_pin = compute_pinched_subset_and_lambdas(
                    n_dir_l, lc_corr_l, u_el_l, ke_l, lc_th_v, w_v
                )
            except (ValueError, OverflowError):
                errs.append("pinched_subset_recompute_failed")
                exp_pin = None
            if exp_pin is not None:
                p_ids = r.get("pinched_disk_ids_dwell_end")
                if (
                    not isinstance(p_ids, list)
                    or any(s3b._safe_exact_int(x) is None for x in p_ids)
                    or [int(s3b._safe_exact_int(x)) for x in p_ids] != exp_pin["pinched_disk_ids_dwell_end"]  # type: ignore[arg-type]
                ):
                    errs.append("pinched_disk_ids_dwell_end_mismatch")
                n_pin_v = s3b._safe_exact_int(r.get("n_pinched_dwell_end"))
                if n_pin_v != exp_pin["n_pinched_dwell_end"]:
                    errs.append("n_pinched_dwell_end_mismatch")

                for ek in ("u_el_total_release_start_cluster", "u_el_pinched_release_start", "ke_pinched_release_start"):
                    gv = s3b._safe_finite_float(r.get(ek))
                    ev_k = float(exp_pin[ek])
                    if not _rel_match(gv, ev_k):
                        errs.append(f"{ek}_mismatch")

                if ke_cl_v is not None and e_tot_cl_v is not None:
                    exp_etot = ke_cl_v + float(exp_pin["u_el_total_release_start_cluster"])
                    if not _rel_match(e_tot_cl_v, exp_etot):
                        errs.append("e_tot_release_start_cluster_mismatch")

                    # RI-02: cluster release-start energy ratio & cluster Lambda_jn / Lambda_theta consistency
                    exp_cluster_ratios: dict[str, float | None] = {
                        "ke_over_e_tot_release_start": (ke_cl_v / e_tot_cl_v) if e_tot_cl_v > 0.0 else None,
                        "Lambda_jn": (
                            (0.0 if w_v == 0.0 else (w_v * float(exp_raw_tot) / e_tot_cl_v))
                            if (e_tot_cl_v > 0.0 and exp_raw_tot is not None)
                            else None
                        ),
                        "Lambda_theta": (
                            (0.0 if w_v == 0.0 else (w_v * float(lc_th_v) / e_tot_cl_v))
                            if e_tot_cl_v > 0.0
                            else None
                        ),
                    }
                    for ck, exp_cv in exp_cluster_ratios.items():
                        if ck not in r:
                            errs.append(f"{ck}_missing")
                        else:
                            got_cv = r.get(ck)
                            if exp_cv is None:
                                if got_cv is not None:
                                    errs.append(f"{ck}_expected_none")
                            else:
                                gv_c = s3b._safe_finite_float(got_cv)
                                if not _rel_match(gv_c, float(exp_cv)):
                                    errs.append(f"{ck}_mismatch")

                for lk in ("ke_over_e_tot_pinched_release_start", "Lambda_jn_pinched_el", "Lambda_theta_pinched_el"):
                    ev_l = exp_pin[lk]
                    got_l = r.get(lk)
                    if ev_l is None:
                        if got_l is not None:
                            errs.append(f"{lk}_expected_none")
                    else:
                        gl_v = s3b._safe_finite_float(got_l)
                        if not _rel_match(gl_v, float(ev_l)):
                            errs.append(f"{lk}_mismatch")

    # RI-02 & R6 #3: all 4 phases of blade_projection_diag bound to exact phase projection steps & non-contradiction
    bdiag = r.get("blade_projection_diag")
    if not isinstance(bdiag, dict):
        errs.append("blade_projection_diag_missing")
    else:
        last_exit_step: int | None = None
        if status_v == "COMPLETE_ALL_EXITED" and isinstance(ex_disks, dict) and len(ex_disks) == 7:
            ex_steps = [s3b._safe_exact_int(ed.get("exit_step")) for ed in ex_disks.values() if isinstance(ed, dict)]
            if len(ex_steps) == 7 and all(s is not None for s in ex_steps):
                last_exit_step = max(int(s) for s in ex_steps if s is not None)

        for ph_k in ("PINCH", "DWELL", "RELEASE", "HOLD_FREE"):
            ph_sub = bdiag.get(ph_k)
            if not isinstance(ph_sub, dict):
                errs.append(f"blade_projection_diag_{ph_k}_missing")
                continue
            ps = s3b._safe_exact_int(ph_sub.get("steps"))
            pn = s3b._safe_exact_int(ph_sub.get("n_jbn_positive"))
            pm = s3b._safe_finite_float(ph_sub.get("max_jbn"))
            s_lo_p, s_hi_p, _, _, _, _ = phase_bounds[ph_k]
            n_ph_p = s_hi_p - s_lo_p + 1
            if status_v == "COMPLETE_ALL_EXITED" and last_exit_step is not None and ph_k in ("RELEASE", "HOLD_FREE"):
                exp_steps_p = max(0, min(s_hi_p, last_exit_step) - s_lo_p + 1)
            else:
                exp_steps_p = n_ph_p
            if ps is None or ps != exp_steps_p:
                errs.append(f"blade_projection_diag_{ph_k}_steps_mismatch")
            if pn is None or pn < 0 or (ps is not None and pn > ps):
                errs.append(f"blade_projection_diag_{ph_k}_n_jbn_invalid")
            if pm is None or pm < 0.0:
                errs.append(f"blade_projection_diag_{ph_k}_max_jbn_invalid")
            elif pn is not None and ((pn == 0) != (pm == 0.0)):
                errs.append(f"blade_projection_diag_{ph_k}_zero_pos_contradiction")

        # RI-02: analytical blade-impulse upper bounds for DWELL (P_dwell, incl. k==1 exact dichotomy)
        # and PINCH (I_pinch & count-bounded C3-09 windows with cumsum rounding slack 1e-10)
        scale_bn = float(cm.SIGMA_Y * cm.D_SE * 3.0)
        load_fp_tol = 1e-10
        dw_sub = bdiag.get("DWELL")
        if isinstance(dw_sub, dict):
            dw_k = s3b._safe_exact_int(dw_sub.get("n_jbn_positive"))
            dw_jmax = s3b._safe_finite_float(dw_sub.get("max_jbn"))
            p_dw_v = s3b._safe_finite_float(r.get("P_dwell"))
            dw_lo_p, dw_hi_p, _, dt_dw_p, _, _ = phase_bounds["DWELL"]
            n_dw_p = dw_hi_p - dw_lo_p + 1
            n_half_dw = n_dw_p - (n_dw_p // 2)
            denom_dw = dt_dw_p * scale_bn
            if dw_k is not None and dw_jmax is not None and dw_k >= 0 and dw_jmax >= 0.0 and p_dw_v is not None and p_dw_v >= 0.0:
                if dw_k == 0:
                    if p_dw_v != 0.0:
                        errs.append("P_dwell_nonzero_with_zero_dwell_blade_impulse")
                else:
                    p_dw_ub = (dw_jmax * min(1.0, float(dw_k) / float(n_half_dw))) / denom_dw
                    if p_dw_v > p_dw_ub * (1.0 + load_fp_tol):
                        errs.append("P_dwell_exceeds_blade_impulse_upper_bound")
                    if dw_k == 1:
                        p_dw_sole = dw_jmax / (float(n_half_dw) * denom_dw)
                        if not (p_dw_v == 0.0 or _rel_match(p_dw_v, p_dw_sole, rel_tol=load_fp_tol)):
                            errs.append("P_dwell_impossible_for_single_dwell_impulse")
                if "dwell_second_half_diag" in r:
                    dsh = r.get("dwell_second_half_diag")
                    if not isinstance(dsh, dict):
                        errs.append("dwell_second_half_diag_not_dict")
                    else:
                        sh_st = s3b._safe_exact_int(dsh.get("steps"))
                        sh_sum = s3b._safe_finite_float(dsh.get("jbn_sum"))
                        if sh_st != n_half_dw or sh_sum is None or sh_sum < 0.0:
                            errs.append("dwell_second_half_diag_invalid")
                        else:
                            if dw_k == 0 and sh_sum != 0.0:
                                errs.append("dwell_second_half_diag_sum_nonzero_when_k0")
                            if dw_k == 1 and not (sh_sum == 0.0 or _rel_match(sh_sum, dw_jmax, rel_tol=load_fp_tol)):
                                errs.append("dwell_second_half_diag_impossible_for_k1")
                            if sh_sum > dw_jmax * float(min(dw_k, n_half_dw)) * (1.0 + load_fp_tol):
                                errs.append("dwell_second_half_diag_sum_exceeds_bound")
                            exp_p_dw = sh_sum / (float(n_half_dw) * denom_dw)
                            if not _rel_match(p_dw_v, exp_p_dw, rel_tol=load_fp_tol):
                                errs.append("P_dwell_mismatch_dwell_second_half_jbn_sum")

        pn_sub = bdiag.get("PINCH")
        if isinstance(pn_sub, dict):
            pn_k = s3b._safe_exact_int(pn_sub.get("n_jbn_positive"))
            pn_jmax = s3b._safe_finite_float(pn_sub.get("max_jbn"))
            pn_lo_p, pn_hi_p, _, dt_pn_p, _, _ = phase_bounds["PINCH"]
            n_pn_p = pn_hi_p - pn_lo_p + 1
            denom_pn = dt_pn_p * scale_bn
            w_c309 = float(s3b.W_C309)
            if pn_k is not None and pn_jmax is not None and pn_k >= 0 and pn_jmax >= 0.0:
                ip_v = s3b._safe_finite_float(r.get("I_pinch"))
                if ip_v is not None and ip_v >= 0.0:
                    if pn_k == 0 and ip_v != 0.0:
                        errs.append("I_pinch_nonzero_with_zero_pinch_blade_impulse")
                    elif pn_k > 0 and ip_v > (float(pn_k) * pn_jmax / scale_bn) * (1.0 + load_fp_tol):
                        errs.append("I_pinch_exceeds_blade_impulse_upper_bound")
                for pk, w_len in (
                    ("P_bar_W", w_c309),
                    ("P_bar_W_half", 0.5 * w_c309),
                    ("P_bar_W_double", 2.0 * w_c309),
                ):
                    pv = s3b._safe_finite_float(r.get(pk))
                    if pv is not None and pv >= 0.0:
                        if pn_k == 0 and pv != 0.0:
                            errs.append(f"{pk}_nonzero_with_zero_pinch_blade_impulse")
                        elif pn_k > 0:
                            ub_win = min(pn_jmax / denom_pn, (float(pn_k) * pn_jmax) / (scale_bn * w_len))
                            if pv > ub_win * (1.0 + load_fp_tol):
                                errs.append(f"{pk}_exceeds_blade_impulse_upper_bound")
                            if pn_k == 1 and dt_pn_p <= 0.5 * w_c309:
                                exp_1p = pn_jmax / (scale_bn * w_len)
                                if not _rel_match(pv, exp_1p, rel_tol=load_fp_tol):
                                    errs.append(f"{pk}_mismatch_single_pinch_impulse")

            # RI-02: adjacent C3-09 window necessary inequalities on same nonnegative PINCH signal (T_pinch >= 2W):
            # M(W/2)/2 <= M(W) <= M(W/2) and M(W)/2 <= M(2W) <= M(W)
            pw_v = s3b._safe_finite_float(r.get("P_bar_W"))
            pwh_v = s3b._safe_finite_float(r.get("P_bar_W_half"))
            pwd_v = s3b._safe_finite_float(r.get("P_bar_W_double"))
            if (
                float(n_pn_p) * dt_pn_p >= 2.0 * w_c309
                and pw_v is not None and pw_v >= 0.0
                and pwh_v is not None and pwh_v >= 0.0
                and pwd_v is not None and pwd_v >= 0.0
            ):
                if (0.5 * pwh_v > pw_v * (1.0 + load_fp_tol)) or (pw_v > pwh_v * (1.0 + load_fp_tol)):
                    errs.append("P_bar_W_inconsistent_with_P_bar_W_half")
                if (0.5 * pw_v > pwd_v * (1.0 + load_fp_tol)) or (pwd_v > pw_v * (1.0 + load_fp_tol)):
                    errs.append("P_bar_W_inconsistent_with_P_bar_W_double")

        nhf = s3b._safe_exact_int(bdiag.get("n_hold_free_jbn_pos"))
        mhf = s3b._safe_finite_float(bdiag.get("max_hold_free_jbn"))
        hf_sub = bdiag.get("HOLD_FREE")
        if nhf is None or nhf < 0 or mhf is None or mhf < 0.0:
            errs.append("blade_projection_diag_hold_free_invalid")
        elif isinstance(hf_sub, dict):
            sub_n = s3b._safe_exact_int(hf_sub.get("n_jbn_positive"))
            sub_m = s3b._safe_finite_float(hf_sub.get("max_jbn"))
            if sub_n != nhf or sub_m != mhf:
                errs.append("blade_projection_diag_hold_free_mismatch")

    return {
        "pass": bool(not errs),
        "errors": errs,
        "gate_GL": gl,
        "min_j_bn_ok": jbn_ok,
        "min_am_jn_node_ok": amjn_ok,
        "cats_ok": cats_ok,
    }


def _eval_gc1_scale_invariant(
    v18: float,
    v24: float,
    v36: float,
    *,
    sat: float = cm.GC_SAT_INTEGRAL_POSTHOC,
    ladder: str = "grid",
) -> dict[str, Any]:
    """RI-08: exact power-of-2 ldexp scaling before frozen stage3a GC-1 (zero ULP rounding drift, no 1e-30 underflow)."""
    f18, f24, f36 = float(v18), float(v24), float(v36)
    scale = max(abs(f18), abs(f24), abs(f36))
    if not math.isfinite(scale) or scale <= 0.0:
        return {"pass": False, "posthoc_amendment": True, "amendment_id": "GC-1", "reason": "ZERO_OR_NONFINITE_SCALE"}
    _, exp = math.frexp(scale)
    rg = dict(
        cm.evaluate_gc_ladder_posthoc(
            math.ldexp(f18, -exp),
            math.ldexp(f24, -exp),
            math.ldexp(f36, -exp),
            sat=sat,
            ladder=ladder,
        )
    )
    rg["x"] = [f18, f24, f36]
    rg["d1"] = f24 - f18
    rg["d2"] = f36 - f24
    return s3b._sanitize_json(rg)


def _compare_diag_obj(got: Any, exp: Any, *, rel_tol: float = 1e-12) -> bool:
    """RI-04: structural equality for mandatory summary diagnostics with tight relative float tolerance."""
    if exp is None:
        return got is None
    if isinstance(exp, bool):
        return type(got) is bool and got is exp
    if isinstance(exp, (int, np.integer)):
        iv = s3b._safe_exact_int(got)
        return iv is not None and iv == int(exp)
    if isinstance(exp, (float, np.floating)):
        fv = s3b._safe_finite_float(got)
        ev = float(exp)
        if fv is None or not math.isfinite(ev):
            return False
        if ev == 0.0:
            return fv == 0.0
        return abs(fv - ev) <= rel_tol * max(abs(fv), abs(ev))
    if isinstance(exp, str):
        return isinstance(got, str) and got == exp
    if isinstance(exp, list):
        return isinstance(got, list) and len(got) == len(exp) and all(_compare_diag_obj(g, e, rel_tol=rel_tol) for g, e in zip(got, exp))
    if isinstance(exp, dict):
        if not isinstance(got, dict) or set(got.keys()) != set(exp.keys()):
            return False
        return all(_compare_diag_obj(got[k], exp[k], rel_tol=rel_tol) for k in exp)
    return got == exp


def _rel_pair_strict(v_base: Any, v_fine: Any) -> dict[str, Any]:
    fb = s3b._safe_finite_float(v_base)
    ff = s3b._safe_finite_float(v_fine)
    if fb is None or ff is None or abs(ff) <= 0.0:
        return {"pass": False, "base": fb, "fine": ff, "rel_diff": None, "reason": "ZERO_DENOMINATOR" if (ff == 0.0) else "MISSING_OR_NONFINITE"}
    rel = abs(ff - fb) / abs(ff)
    return {"pass": bool(rel <= 0.05 + BOUNDARY_EPS), "base": fb, "fine": ff, "rel_diff": rel}


def _rel_pair_diag(v_base: Any, v_fine: Any) -> dict[str, Any]:
    fb = s3b._safe_finite_float(v_base)
    ff = s3b._safe_finite_float(v_fine)
    if fb is None or ff is None:
        return {"base": fb, "fine": ff, "rel_diff": None, "reason": "MISSING_OR_NONFINITE"}
    if ff == 0.0:
        return {"base": fb, "fine": ff, "rel_diff": None, "reason": "ZERO_DENOMINATOR"}
    return {"base": fb, "fine": ff, "rel_diff": abs(ff - fb) / abs(ff), "reason": None}


def evaluate_stage3b0_r2_suite(arm_results: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Fail-closed Stage 3B-0 r2 evaluator (v3.2 §3-1): 3B0_R2_PASS <=> G3B0-R2-L & G3B0-R2-NEG & G3B0-R2-C."""
    specs = build_stage3b0_r2_specs()
    spec_by_id = {sp["arm_id"]: sp for sp in specs}
    req_ids = [sp["arm_id"] for sp in specs]
    arms_map = arm_results if isinstance(arm_results, dict) else {}
    missing = [aid for aid in req_ids if aid not in arms_map]
    if missing:
        return s3b._sanitize_json({
            "registration": STAGE3B0_R2_REGISTRATION,
            "label": LABEL,
            "study_scope": STAGE3B0_R2_STUDY_SCOPE,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "design_decision_note": DESIGN_DECISION_NOTE,
            "posthoc_amendment": POSTHOC_AMENDMENT,
            "amendment_id": AMENDMENT_ID,
            "verdict": "3B0_R2_HOLD",
            "reason": "MISSING_ARMS",
            "missing_arms": missing,
            "gates": {"G3B0-R2-L": False, "G3B0-R2-NEG": False, "G3B0-R2-C": False},
        })

    # 1) G3B0-R2-L (7/7)
    l_per_arm = {
        aid: _verify_arm_spec_and_ledger_r2(arms_map.get(aid), spec_by_id[aid], require_tcoh_20=False)
        for aid in req_ids
    }
    g_l_ok = all(v["pass"] for v in l_per_arm.values())

    # 2) G3B0-R2-NEG (36c s202 & 36c s101)
    neg_details: dict[str, Any] = {}
    g_neg_ok = True
    for aid in ("S3B0R2_C36_MU50_DT36_S202", "S3B0R2_C36_MU50_DT36_S101"):
        r = s3b._safe_dict(arms_map.get(aid))
        na = s3b._safe_exact_int(r.get("n_attached"))
        ns = s3b._safe_exact_int(r.get("n_separated"))
        ne = s3b._safe_exact_int(r.get("n_domain_exit"))
        bar_eps = s3b._safe_finite_float(s3b._safe_dict(r.get("bar_theta_react_total_deg")).get("eps"))
        tail_jns = r.get("per_disk_tail_am_jn_max")
        jn_zero_ok = (
            isinstance(tail_jns, list)
            and len(tail_jns) == 7
            and all(s3b._safe_finite_float(v) == 0.0 for v in tail_jns)
        )
        ok_a = bool(
            na == 0
            and ns is not None and ne is not None and (ns + ne == 7)
            and bar_eps == 0.0
            and jn_zero_ok
        )
        neg_details[aid] = {
            "pass": ok_a,
            "n_attached": na,
            "n_separated": ns,
            "n_domain_exit": ne,
            "bar_theta_react_total_eps_deg": bar_eps,
            "all_disk_tail_am_jn_zero": jn_zero_ok,
        }
        g_neg_ok = g_neg_ok and ok_a

    # 3) G3B0-R2-C (post-hoc amendment G3B0-R2-C1):
    #    (a) strict nonzero pinch across all 7 arms (P_bar_W, P_dwell, W/2, 2W, L_c_jn_corrected_total > 0, n_pinched >= 1)
    #    (b) convergence on P_bar_W & P_dwell (dt36_pair, dt24_pair, 18->24->36c GC-1)
    #    (c) mandatory non-gating I_pinch_collapse_diag (all 7 arms finite >= 0.0; ZERO_DENOMINATOR safe)
    nonzero_pinch: dict[str, Any] = {}
    nonzero_all_ok = True
    i_pinch_valid_all = True
    for aid in req_ids:
        r = s3b._safe_dict(arms_map.get(aid))
        pw = s3b._safe_finite_float(r.get("P_bar_W"))
        ph = s3b._safe_finite_float(r.get("P_bar_W_half"))
        pdbl = s3b._safe_finite_float(r.get("P_bar_W_double"))
        pdw = s3b._safe_finite_float(r.get("P_dwell"))
        lc_c = s3b._safe_finite_float(r.get("L_c_jn_corrected_total"))
        npin = s3b._safe_exact_int(r.get("n_pinched_dwell_end"))
        ip = s3b._safe_finite_float(r.get("I_pinch"))
        ip_ok = (ip is not None) and (ip >= 0.0)
        if not ip_ok:
            i_pinch_valid_all = False
        arm_nz_ok = bool(
            pw is not None and pw > 0.0
            and ph is not None and ph > 0.0
            and pdbl is not None and pdbl > 0.0
            and pdw is not None and pdw > 0.0
            and lc_c is not None and lc_c > 0.0
            and npin is not None and npin >= 1
        )
        if not arm_nz_ok:
            nonzero_all_ok = False
        nonzero_pinch[aid] = {
            "pass": arm_nz_ok,
            "P_bar_W_half": ph,
            "P_bar_W": pw,
            "P_bar_W_double": pdbl,
            "P_dwell": pdw,
            "L_c_jn_corrected_total": lc_c,
            "n_pinched_dwell_end": npin,
            "I_pinch": ip,
            "I_pinch_valid": ip_ok,
        }

    primary_metrics = ("P_bar_W", "P_dwell")
    dt36_res: dict[str, Any] = {}
    dt24_res: dict[str, Any] = {}
    grid_res: dict[str, Any] = {}
    g_c_ok = nonzero_all_ok and i_pinch_valid_all

    for m in primary_metrics:
        r36 = _rel_pair_strict(
            s3b._safe_dict(arms_map.get("S3B0R2_C36_MU50_DT36_S202")).get(m),
            s3b._safe_dict(arms_map.get("S3B0R2_C36_MU50_DT36H_S202")).get(m),
        )
        r24 = _rel_pair_strict(
            s3b._safe_dict(arms_map.get("S3B0R2_C24_MU50_DT24_S202")).get(m),
            s3b._safe_dict(arms_map.get("S3B0R2_C24_MU50_DT24H_S202")).get(m),
        )
        v18 = s3b._safe_finite_float(s3b._safe_dict(arms_map.get("S3B0R2_C18_MU50_DT36_S202")).get(m))
        v24 = s3b._safe_finite_float(s3b._safe_dict(arms_map.get("S3B0R2_C24_MU50_DT36_S202")).get(m))
        v36 = s3b._safe_finite_float(s3b._safe_dict(arms_map.get("S3B0R2_C36_MU50_DT36_S202")).get(m))
        if v18 is None or v24 is None or v36 is None or v18 <= 0.0 or v24 <= 0.0 or v36 <= 0.0:
            rg = {"pass": False, "reason": "MISSING_OR_NONPOSITIVE"}
        else:
            rg = _eval_gc1_scale_invariant(v18, v24, v36, sat=cm.GC_SAT_INTEGRAL_POSTHOC, ladder="grid")
        dt36_res[m] = r36
        dt24_res[m] = r24
        grid_res[m] = rg
        g_c_ok = g_c_ok and bool(r36["pass"] and r24["pass"] and rg.get("pass"))

    # Mandatory non-gating I_pinch 3-layer collapse diagnostic
    ip18 = s3b._safe_finite_float(s3b._safe_dict(arms_map.get("S3B0R2_C18_MU50_DT36_S202")).get("I_pinch"))
    ip24 = s3b._safe_finite_float(s3b._safe_dict(arms_map.get("S3B0R2_C24_MU50_DT36_S202")).get("I_pinch"))
    ip36 = s3b._safe_finite_float(s3b._safe_dict(arms_map.get("S3B0R2_C36_MU50_DT36_S202")).get("I_pinch"))
    if ip18 is None or ip24 is None or ip36 is None:
        ip_grid_diag: dict[str, Any] = {"rel_diff": None, "reason": "MISSING_OR_NONFINITE"}
    elif ip36 == 0.0:
        ip_grid_diag = {"v18": ip18, "v24": ip24, "v36": ip36, "rel_diff": None, "reason": "ZERO_DENOMINATOR"}
    else:
        ip_grid_diag = _eval_gc1_scale_invariant(ip18, ip24, ip36, sat=cm.GC_SAT_INTEGRAL_POSTHOC, ladder="grid")

    ip_diag = {
        "all_arms_finite_nonneg": i_pinch_valid_all,
        "dt36_pair": _rel_pair_diag(
            s3b._safe_dict(arms_map.get("S3B0R2_C36_MU50_DT36_S202")).get("I_pinch"),
            s3b._safe_dict(arms_map.get("S3B0R2_C36_MU50_DT36H_S202")).get("I_pinch"),
        ),
        "dt24_pair": _rel_pair_diag(
            s3b._safe_dict(arms_map.get("S3B0R2_C24_MU50_DT24_S202")).get("I_pinch"),
            s3b._safe_dict(arms_map.get("S3B0R2_C24_MU50_DT24H_S202")).get("I_pinch"),
        ),
        "grid_18_24_36": ip_grid_diag,
    }

    gates = {
        "G3B0-R2-L": g_l_ok,
        "G3B0-R2-NEG": g_neg_ok,
        "G3B0-R2-C": g_c_ok,
    }
    verdict = "3B0_R2_PASS" if all(gates.values()) else "3B0_R2_HOLD"
    arm_statuses_out = s3b._safe_arm_statuses({aid: arms_map.get(aid) for aid in req_ids})
    return s3b._sanitize_json({
        "registration": STAGE3B0_R2_REGISTRATION,
        "label": LABEL,
        "study_scope": STAGE3B0_R2_STUDY_SCOPE,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "design_decision_note": DESIGN_DECISION_NOTE,
        "posthoc_amendment": POSTHOC_AMENDMENT,
        "amendment_id": AMENDMENT_ID,
        "verdict": verdict,
        "gates": gates,
        "arm_statuses": arm_statuses_out,
        "details": {
            "G3B0-R2-L": l_per_arm,
            "G3B0-R2-NEG": neg_details,
            "G3B0-R2-C": {
                "posthoc_amendment": POSTHOC_AMENDMENT,
                "amendment_id": AMENDMENT_ID,
                "nonzero_pinch_all_ok": nonzero_all_ok,
                "nonzero_pinch_per_arm": nonzero_pinch,
                "dt36_pair": dt36_res,
                "dt24_pair": dt24_res,
                "grid_18_24_36": grid_res,
                "I_pinch_collapse_diag": ip_diag,
            },
        },
    })


def verify_stage3b0_r2_summary_consistency(summary: Any, recomputed: Any) -> dict[str, Any]:
    """IM-05 & RI-04 strict r2 summary validator: binds verdict, gates, exact arm_statuses, and mandatory I_pinch diagnostics."""
    errs: list[str] = []
    if not isinstance(summary, dict):
        return {"pass": False, "errors": ["summary_not_dict"]}
    if not isinstance(recomputed, dict):
        return {"pass": False, "errors": ["recomputed_not_dict"]}

    if summary.get("registration") != STAGE3B0_R2_REGISTRATION or summary.get("registration") != recomputed.get("registration"):
        errs.append("registration_mismatch")
    if summary.get("label") != LABEL or summary.get("label") != recomputed.get("label"):
        errs.append("label_mismatch")
    if summary.get("study_scope") != STAGE3B0_R2_STUDY_SCOPE or summary.get("study_scope") != recomputed.get("study_scope"):
        errs.append("study_scope_mismatch")
    if summary.get("design_decision_note") != DESIGN_DECISION_NOTE or summary.get("design_decision_note") != recomputed.get("design_decision_note"):
        errs.append("design_decision_note_mismatch")
    if summary.get("posthoc_amendment") is not True or summary.get("amendment_id") != AMENDMENT_ID:
        errs.append("posthoc_amendment_mismatch")

    for fk in ("physics_result", "stage3_go", "three_dimensional_go"):
        if summary.get(fk) is not False:
            errs.append(f"scope_flag_{fk}_not_false")
        if recomputed.get(fk) is not False:
            errs.append(f"recomputed_flag_{fk}_not_false")

    sv = summary.get("verdict")
    rv = recomputed.get("verdict")
    if (not isinstance(sv, str)) or (sv not in ("3B0_R2_PASS", "3B0_R2_HOLD")) or (sv != rv):
        errs.append("verdict_mismatch")

    req_gates = {"G3B0-R2-L", "G3B0-R2-NEG", "G3B0-R2-C"}
    sg = summary.get("gates")
    rg = recomputed.get("gates")
    if (not isinstance(sg, dict)) or (set(sg.keys()) != req_gates):
        errs.append("summary_gates_invalid")
    elif (not isinstance(rg, dict)) or (set(rg.keys()) != req_gates):
        errs.append("recomputed_gates_invalid")
    else:
        for gk in sorted(req_gates):
            if type(sg[gk]) is not bool:
                errs.append(f"summary_gate_{gk}_not_bool")
            elif type(rg[gk]) is not bool or sg[gk] is not rg[gk]:
                errs.append(f"gate_{gk}_mismatch")
        if rg.get("G3B0-R2-L") is not True:
            errs.append("recomputed_G3B0_R2_L_not_true")
        if isinstance(sv, str) and all(type(sg[k]) is bool for k in req_gates):
            if (sv == "3B0_R2_PASS") != all(sg.values()):
                errs.append("verdict_contradicts_gates")

    # RI-04: exact per-arm status match against recomputed arm_statuses
    req_ids = {sp["arm_id"] for sp in build_stage3b0_r2_specs()}
    ast = summary.get("arm_statuses")
    rast = recomputed.get("arm_statuses")
    if (not isinstance(ast, dict)) or (set(ast.keys()) != req_ids):
        errs.append("arm_statuses_keys_mismatch")
    else:
        for aid in sorted(req_ids):
            st_v = ast.get(aid)
            if (not isinstance(st_v, str)) or (st_v not in s3b.VALID_3B_COMPLETE_STATUSES):
                errs.append(f"arm_status_{aid}_invalid")
            elif isinstance(rast, dict) and st_v != rast.get(aid):
                errs.append(f"arm_status_{aid}_mismatch_recomputed")

    # RI-04: bind ALL deterministic summary details (G3B0-R2-L, G3B0-R2-NEG, G3B0-R2-C incl. nonzero_pinch_per_arm & I_pinch_collapse_diag)
    s_det = summary.get("details")
    r_det = recomputed.get("details")
    req_det = {"G3B0-R2-L", "G3B0-R2-NEG", "G3B0-R2-C"}
    if not isinstance(s_det, dict) or set(s_det.keys()) != req_det or not isinstance(r_det, dict) or set(r_det.keys()) != req_det:
        errs.append("summary_details_keys_mismatch")
    else:
        for sec in ("G3B0-R2-L", "G3B0-R2-NEG", "G3B0-R2-C"):
            if not _compare_diag_obj(s_det.get(sec), r_det.get(sec)):
                errs.append(f"details_{sec}_mismatch")

    return {"pass": bool(not errs), "errors": errs, "verdict": rv if not errs else None}


def evaluate_stage3b1_r2_suite(
    arm_results: dict[str, dict[str, Any]],
    base_3b0_r2_results: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Fail-closed Stage 3B-1 r2 evaluator (v3.2 §3-2): enforces G3B0-R2-PREREQ == 3B0_R2_PASS."""
    specs = build_stage3b1_r2_specs()
    spec_by_id = {sp["arm_id"]: sp for sp in specs}
    req_ids = [sp["arm_id"] for sp in specs]
    arms_map = arm_results if isinstance(arm_results, dict) else {}
    base_map = base_3b0_r2_results if isinstance(base_3b0_r2_results, dict) else {}

    ev_3b0 = evaluate_stage3b0_r2_suite(base_map)
    g_prereq_ok = bool(ev_3b0.get("verdict") == "3B0_R2_PASS")

    missing_3b1 = [aid for aid in req_ids if aid not in arms_map]
    w0_id = "S3B0R2_C36_MU50_DT36_S202"
    missing_3b0 = [] if w0_id in base_map else [w0_id]
    if missing_3b1 or missing_3b0:
        return s3b._sanitize_json({
            "registration": STAGE3B1_R2_REGISTRATION,
            "label": LABEL,
            "study_scope": STAGE3B1_R2_STUDY_SCOPE,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "design_decision_note": DESIGN_DECISION_NOTE,
            "posthoc_amendment": POSTHOC_AMENDMENT,
            "amendment_id": AMENDMENT_ID,
            "verdict": "3B1_R2_HOLD",
            "reason": "MISSING_ARMS",
            "missing_3b1_arms": missing_3b1,
            "missing_3b0_arms": missing_3b0,
            "gates": {
                "G3B0-R2-PREREQ": g_prereq_ok,
                "G3B1-LEDGER": False,
                "G3B1-SIGMA": False,
                "G3B1-DT36": False,
                "G3B1-MONO": False,
            },
            "details": {"G3B0-R2-PREREQ": {"verdict": ev_3b0.get("verdict"), "gates": ev_3b0.get("gates")}},
        })

    l_per_arm = {
        aid: _verify_arm_spec_and_ledger_r2(arms_map.get(aid), spec_by_id[aid], require_tcoh_20=True)
        for aid in req_ids
    }
    g_ledger_ok = all(v["pass"] for v in l_per_arm.values())

    sigma_details: dict[str, Any] = {}
    g_sigma_ok = True
    for tag in ("W1e3", "W3e3"):
        id05 = f"S3B1R2_C36_MU50_{tag}_SC05_S202"
        id10 = f"S3B1R2_C36_MU50_{tag}_SC10_S202"
        r05, r10 = s3b._safe_dict(arms_map.get(id05)), s3b._safe_dict(arms_map.get(id10))
        sc05 = s3b._safe_finite_float(r05.get("sigma_c"))
        sc10 = s3b._safe_finite_float(r10.get("sigma_c"))
        sc_ok = (
            sc05 is not None and abs(sc05 - spec_by_id[id05]["sigma_c"]) <= 1e-12
            and sc10 is not None and abs(sc10 - spec_by_id[id10]["sigma_c"]) <= 1e-12
        )
        na05 = s3b._safe_exact_int(r05.get("n_attached"))
        na10 = s3b._safe_exact_int(r10.get("n_attached"))
        t05 = s3b._safe_finite_float(s3b._safe_dict(r05.get("bar_theta_react_total_deg")).get("eps"))
        t10 = s3b._safe_finite_float(s3b._safe_dict(r10.get("bar_theta_react_total_deg")).get("eps"))
        dth = abs(t10 - t05) if (t05 is not None and t10 is not None) else None
        ok_p = bool(sc_ok and na05 is not None and na10 is not None and (na05 == na10) and dth is not None and dth <= 3.0 + BOUNDARY_EPS)
        sigma_details[tag] = {
            "pass": ok_p,
            "sigma_c_verified": sc_ok,
            "n_attached_sc05": na05,
            "n_attached_sc10": na10,
            "delta_bar_theta_eps_deg": dth,
        }
        g_sigma_ok = g_sigma_ok and ok_p

    r_b = s3b._safe_dict(arms_map.get("S3B1R2_C36_MU50_W3e3_SC05_S202"))
    r_d = s3b._safe_dict(arms_map.get("S3B1R2_C36_MU50_W3e3_SC05_S202_DT2"))
    na_b = s3b._safe_exact_int(r_b.get("n_attached"))
    na_d = s3b._safe_exact_int(r_d.get("n_attached"))
    th_b = s3b._safe_finite_float(s3b._safe_dict(r_b.get("bar_theta_react_total_deg")).get("eps"))
    th_d = s3b._safe_finite_float(s3b._safe_dict(r_d.get("bar_theta_react_total_deg")).get("eps"))
    dth_dt = abs(th_d - th_b) if (th_b is not None and th_d is not None) else None
    g_dt36_ok = bool(na_b is not None and na_d is not None and (na_b == na_d) and dth_dt is not None and dth_dt <= 3.0 + BOUNDARY_EPS)

    sweep_6 = [
        (w0_id, 0.0, s3b._safe_dict(base_map.get(w0_id))),
        ("S3B1R2_C36_MU50_W3e4_SC05_S202", 3e-4, s3b._safe_dict(arms_map.get("S3B1R2_C36_MU50_W3e4_SC05_S202"))),
        ("S3B1R2_C36_MU50_W1e3_SC05_S202", 1e-3, s3b._safe_dict(arms_map.get("S3B1R2_C36_MU50_W1e3_SC05_S202"))),
        ("S3B1R2_C36_MU50_W3e3_SC05_S202", 3e-3, s3b._safe_dict(arms_map.get("S3B1R2_C36_MU50_W3e3_SC05_S202"))),
        ("S3B1R2_C36_MU50_W1e2_SC05_S202", 1e-2, s3b._safe_dict(arms_map.get("S3B1R2_C36_MU50_W1e2_SC05_S202"))),
        ("S3B1R2_C36_MU50_W3e2_SC05_S202", 3e-2, s3b._safe_dict(arms_map.get("S3B1R2_C36_MU50_W3e2_SC05_S202"))),
    ]
    n_atts = [s3b._safe_exact_int(rec.get("n_attached")) for _, _, rec in sweep_6]
    att_valid = all(v is not None and 0 <= v <= 7 for v in n_atts)
    att_nondec = att_valid and all(int(n_atts[i + 1]) >= int(n_atts[i]) for i in range(len(n_atts) - 1))  # type: ignore[arg-type]
    transition_obs = att_valid and (n_atts[0] == 0) and (int(n_atts[-1]) >= 1)  # type: ignore[arg-type]

    mono_widths: dict[str, bool] = {}
    min_delta_by_width: dict[str, float | None] = {}
    for wk in ("eps_half", "eps", "eps_double"):
        vals = [s3b._safe_finite_float(s3b._safe_dict(rec.get("bar_theta_react_total_deg")).get(wk)) for _, _, rec in sweep_6]
        if any(v is None for v in vals):
            mono_widths[wk] = False
            min_delta_by_width[wk] = None
        else:
            fvals = [float(v) for v in vals if v is not None]
            deltas = [fvals[i + 1] - fvals[i] for i in range(len(fvals) - 1)]
            mono_widths[wk] = all(d >= -1.0 - BOUNDARY_EPS for d in deltas)
            min_delta_by_width[wk] = min(deltas)
    g_mono_ok = bool(att_nondec and transition_obs and all(mono_widths.values()))

    lambda_dual: dict[str, Any] = {}
    for aid, rec in [(w0_id, s3b._safe_dict(base_map.get(w0_id)))] + [(a, s3b._safe_dict(arms_map.get(a))) for a in req_ids]:
        lambda_dual[aid] = {
            "n_attached": s3b._safe_exact_int(rec.get("n_attached")),
            "n_separated": s3b._safe_exact_int(rec.get("n_separated")),
            "n_domain_exit": s3b._safe_exact_int(rec.get("n_domain_exit")),
            "n_pinched_dwell_end": s3b._safe_exact_int(rec.get("n_pinched_dwell_end")),
            "Lambda_jn": rec.get("Lambda_jn"),
            "Lambda_theta": rec.get("Lambda_theta"),
            "Lambda_jn_pinched_el": rec.get("Lambda_jn_pinched_el"),
            "Lambda_theta_pinched_el": rec.get("Lambda_theta_pinched_el"),
            "bar_theta_react_total_deg": rec.get("bar_theta_react_total_deg"),
        }

    w3e4_att = s3b._safe_exact_int(s3b._safe_dict(arms_map.get("S3B1R2_C36_MU50_W3e4_SC05_S202")).get("n_attached"))
    cond_w1e4_triggered = bool(w3e4_att is not None and w3e4_att > 0)

    gates = {
        "G3B0-R2-PREREQ": g_prereq_ok,
        "G3B1-LEDGER": g_ledger_ok,
        "G3B1-SIGMA": g_sigma_ok,
        "G3B1-DT36": g_dt36_ok,
        "G3B1-MONO": g_mono_ok,
    }
    verdict = "3B1_R2_PASS" if all(gates.values()) else "3B1_R2_HOLD"
    return s3b._sanitize_json({
        "registration": STAGE3B1_R2_REGISTRATION,
        "label": LABEL,
        "study_scope": STAGE3B1_R2_STUDY_SCOPE,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "design_decision_note": DESIGN_DECISION_NOTE,
        "posthoc_amendment": POSTHOC_AMENDMENT,
        "amendment_id": AMENDMENT_ID,
        "verdict": verdict,
        "cond_3b1b_w1e4_triggered": cond_w1e4_triggered,
        "gates": gates,
        "details": {
            "G3B0-R2-PREREQ": {"verdict": ev_3b0.get("verdict"), "gates": ev_3b0.get("gates")},
            "G3B1-LEDGER": l_per_arm,
            "G3B1-SIGMA": sigma_details,
            "G3B1-DT36": {
                "n_attached_base": na_b,
                "n_attached_dt2": na_d,
                "bar_theta_base_eps_deg": th_b,
                "bar_theta_dt2_eps_deg": th_d,
                "delta_bar_theta_eps_deg": dth_dt,
            },
            "G3B1-MONO": {
                "n_attached_sweep": {aid: s3b._safe_exact_int(rec.get("n_attached")) for aid, _, rec in sweep_6},
                "n_attached_nondecreasing": att_nondec,
                "transition_observed": transition_obs,
                "monotonic_by_width": mono_widths,
                "min_step_delta_by_width_deg": min_delta_by_width,
            },
            "lambda_dual": lambda_dual,
        },
    })


# ---------------------------------------------------------------------------
# 5. Two-Stage Dry Timing Benchmark, Parallel Workers & Fail-Closed CLI
# ---------------------------------------------------------------------------

def run_stage3b_r2_dry_timing(
    engine: Any,
    *,
    n_noncontact: int = 30,
    n_contact_12c: int = 60,
    n_contact_36c: int = 30,
) -> dict[str, Any]:
    """Two-stage V2-B02 dry timing benchmark projecting r2 52,660 and 105,319 step budgets."""
    try:
        locks_ok, lock_errs = _verify_locked_upstream_hashes(REPO)
    except Exception as exc:
        locks_ok, lock_errs = False, [f"lock_check_exception:{type(exc).__name__}"]
    if not locks_ok:
        return {"status": "DRY_BENCH_FAIL", "fits_36h_budget": False, "probe_errors": lock_errs}

    dt36 = cm.dt_cfl(36)
    dt12 = cm.dt_cfl(12)
    sp36_nc = {
        "arm_id": "DRY_R2_36C_NONCONTACT",
        "cells": 36, "seed": 202, "mu": 0.5, "w_star": 0.0, "w_ad": 0.0,
        "sigma_c": cm.SIGMA_C_DEFAULT, "contact_mode": "legacy_node",
        "dt_nominal": dt36, "limit_s": 600.0,
    }
    r36_nc = run_stage3b_r2_cluster_arm(engine, sp36_nc, n_steps_override=int(n_noncontact))

    sp12_c = {
        "arm_id": "DRY_R2_12C_CONTACT",
        "cells": 12, "seed": 202, "mu": 0.5, "w_star": 0.0, "w_ad": 0.0,
        "sigma_c": cm.SIGMA_C_DEFAULT, "contact_mode": "legacy_node",
        "dt_nominal": dt12, "limit_s": 600.0,
    }
    r12_nc = run_stage3b_r2_cluster_arm(engine, sp12_c, n_steps_override=30)
    n_12ct = int(n_contact_12c) + 120
    r12_ct = run_stage3b_r2_cluster_arm(
        engine, sp12_c,
        custom_phases=[("PINCH", n_12ct, dt12, 0.0, -cm.V_B * 10.0)],
    )

    geom36 = build_stage3b_r2_cluster_geometry(seed=202, cells=36)
    sp36_ct = dict(sp36_nc, arm_id="DRY_R2_36C_CONTACT")
    r36_ct = run_stage3b_r2_cluster_arm(
        engine, sp36_ct,
        custom_phases=[("PINCH", int(n_contact_36c), dt36, 0.0, -cm.V_B)],
        y_blade0_override=float(geom36["y_top0"]),
    )

    probe_errors: list[str] = []
    probes = (
        ("r36_nc", r36_nc, int(n_noncontact), False),
        ("r12_nc", r12_nc, 30, False),
        ("r12_ct", r12_ct, n_12ct, True),
        ("r36_ct", r36_ct, int(n_contact_36c), True),
    )
    for tag, rec, want_steps, need_contact in probes:
        if not isinstance(rec, dict):
            probe_errors.append(f"{tag}:not_dict")
            continue
        if rec.get("status") != "COMPLETE":
            probe_errors.append(f"{tag}:status={rec.get('status')}")
        st_done = s3b._safe_exact_int(rec.get("steps_done"))
        if st_done is None or st_done != want_steps:
            probe_errors.append(f"{tag}:steps_done={rec.get('steps_done')}!={want_steps}")
        el_s = s3b._safe_finite_float(rec.get("elapsed_s"))
        ms_s = s3b._safe_finite_float(rec.get("ms_per_step"))
        if el_s is None or el_s <= 0.0 or ms_s is None or ms_s <= 0.0:
            probe_errors.append(f"{tag}:invalid_timing")
        elif st_done is not None and st_done > 0:
            ms_from_el = (el_s / float(st_done)) * 1000.0
            if (not math.isfinite(1000.0 * el_s)) or (not math.isfinite(ms_from_el)) or ms_from_el <= 0.0:
                probe_errors.append(f"{tag}:nonfinite_derived_ms_per_step")
            elif abs(ms_s - ms_from_el) > 1e-6 * max(ms_s, ms_from_el):
                probe_errors.append(f"{tag}:inconsistent_elapsed_vs_ms_per_step")
        if need_contact:
            ip = s3b._safe_finite_float(rec.get("I_pinch"))
            if ip is None or ip <= 0.0:
                probe_errors.append(f"{tag}:no_contact_I_pinch={rec.get('I_pinch')}")

    if probe_errors:
        return s3b._sanitize_json({
            "status": "DRY_BENCH_FAIL",
            "fits_36h_budget": False,
            "probe_errors": probe_errors,
            "n_noncontact_36c": int(n_noncontact),
        })

    def _eff_ms(rec_d: dict[str, Any]) -> tuple[float, float]:
        ms_r = float(rec_d["ms_per_step"])
        ms_d = (float(rec_d["elapsed_s"]) / float(rec_d["steps_done"])) * 1000.0
        return (min(ms_r, ms_d), max(ms_r, ms_d))

    _, ms_36_nc_hi = _eff_ms(r36_nc)
    _, ms_36_ct_hi = _eff_ms(r36_ct)
    ms_12_nc_lo, _ = _eff_ms(r12_nc)
    _, ms_12_ct_hi = _eff_ms(r12_ct)
    ms_36_nc = float(r36_nc["ms_per_step"])
    ms_36_ct = float(r36_ct["ms_per_step"])
    ms_12_nc = float(r12_nc["ms_per_step"])
    ms_12_ct = float(r12_ct["ms_per_step"])
    ratio_12c = ms_12_ct_hi / max(ms_12_nc_lo, 1e-9)
    est_ms_36c = max(ms_36_ct_hi, ms_36_nc_hi * max(1.0, ratio_12c))
    est_h_36c_1x = (est_ms_36c * 1e-3 * 52660.0) / 3600.0
    est_h_36c_dt2 = (est_ms_36c * 1e-3 * 105319.0) / 3600.0
    if not all(math.isfinite(v) for v in (ratio_12c, est_ms_36c, est_h_36c_1x, est_h_36c_dt2)):
        return s3b._sanitize_json({
            "status": "DRY_BENCH_FAIL",
            "fits_36h_budget": False,
            "probe_errors": ["nonfinite_budget_estimate"],
            "n_noncontact_36c": int(n_noncontact),
        })
    return s3b._sanitize_json({
        "status": "DRY_BENCH_OK",
        "probe_errors": [],
        "n_noncontact_36c": int(n_noncontact),
        "ms_per_step_36c_noncontact": ms_36_nc,
        "ms_per_step_36c_contact_probe": ms_36_ct,
        "ms_per_step_12c_noncontact": ms_12_nc,
        "ms_per_step_12c_contact": ms_12_ct,
        "contact_over_noncontact_ratio_12c": ratio_12c,
        "conservative_ms_per_step_36c": est_ms_36c,
        "est_hours_36c_1x_52660": round(est_h_36c_1x, 2),
        "est_hours_36c_dt2_105319": round(est_h_36c_dt2, 2),
        "fits_36h_budget": bool(est_h_36c_dt2 < 36.0),
    })


def collect_stage3b_r2_provenance(root: Path = REPO, *, allow_no_git: bool = False) -> dict[str, Any]:
    prov = cm.collect_provenance(root, allow_no_git=allow_no_git)
    prov["stage3b_r2_code_hashes"] = {
        rel: hashlib.sha256((root / rel).read_bytes()).hexdigest()
        for rel in STAGE3B_R2_CODE_FILES_TO_HASH
        if (root / rel).is_file()
    }
    return prov


def _load_arm_receipts_r2(root: Path, prefix: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if not root.is_dir():
        return out
    for p in sorted(root.glob(f"{prefix}*/arm_receipt.json")):
        try:
            out[p.parent.name] = _load_json_strict(p)
        except Exception:
            out[p.parent.name] = None
    return out


def _run_one_3b_r2_worker(task: tuple[dict[str, Any], str]) -> tuple[str, dict[str, Any]]:
    spec, out_root_s = task
    for k in cm.THREAD_ENV_KEYS:
        os.environ[k] = "1"
    out_root = Path(out_root_s)
    aid = str(spec["arm_id"])
    arm_dir = out_root / aid
    rec_path = arm_dir / "arm_receipt.json"

    if rec_path.is_file():
        try:
            cached = _load_json_strict(rec_path)
            chk = _verify_arm_spec_and_ledger_r2(cached, spec, require_tcoh_20=(float(spec["w_ad"]) > 0.0))
            if isinstance(cached, dict) and cached.get("arm_id") == aid and chk["pass"]:
                print(f"[SKIP-VERIFIED] {aid} status={cached['status']}", flush=True)
                return aid, cached
        except Exception:
            pass

    eng = cm.load_engine(REPO)
    print(f"[START] {aid} (c={spec['cells']} seed={spec['seed']} W*={spec['w_star']} n_sub={spec['n_sub']})", flush=True)
    res = run_stage3b_r2_cluster_arm(eng, spec)
    arm_dir.mkdir(parents=True, exist_ok=True)
    tmp_p = arm_dir / f".arm_receipt.{os.getpid()}.tmp"
    tmp_p.write_text(json.dumps(res, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    tmp_p.replace(rec_path)
    print(
        f"[DONE] {aid} status={res['status']} steps={res['steps_done']} wall={res['elapsed_s']:.1f}s "
        f"pinched={res['n_pinched_dwell_end']}/7 att={res['n_attached']}/7 exit={res['n_domain_exit']}/7",
        flush=True,
    )
    return aid, res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Coating 2D MPM Stage 3B-0 r2 (v3.2 ratified) 7-disk cluster wrapper")
    ap.add_argument("--check-3b0-r2", action="store_true", help="Dry spec/geometry/lock check for 3B-0 r2 (0 MPM steps)")
    ap.add_argument("--check-3b1-r2", action="store_true", help="Dry spec/lock check for 3B-1 r2 (0 MPM steps)")
    ap.add_argument("--dry-bench", action="store_true", help="Run 2-stage V2-B02 dry timing benchmark for r2 budgets")
    ap.add_argument("--run-3b0-r2", action="store_true", help="Run Stage 3B-0 r2 7-arm W_ad=0 baseline")
    ap.add_argument("--run-3b1-r2", action="store_true", help="Run Stage 3B-1 r2 9-arm W* sweep")
    ap.add_argument("--evaluate-only", action="store_true", help="Evaluate existing receipts in --out without running MPM")
    ap.add_argument("--out", type=Path, default=None, help="Output directory")
    ap.add_argument("--base-3b0-r2-dir", type=Path, default=None, help="Verified 3B-0 r2 receipt dir (for 3B-1 r2)")
    ap.add_argument("--workers", type=int, default=7, help="Parallel worker count (default 7)")
    ap.add_argument("--limit-s", type=float, default=DEFAULT_ARM_LIMIT_S, help="Per-arm wall timeout (s)")
    ap.add_argument("--allow-no-git", action="store_true", help="Allow running from unpacked code tarball without .git")
    args = ap.parse_args(argv)

    try:
        locks_ok, lock_errs = _verify_locked_upstream_hashes(REPO)
    except Exception as exc:
        locks_ok, lock_errs = False, [f"lock_check_exception:{type(exc).__name__}"]
    if not locks_ok:
        if (args.run_3b0_r2 or args.run_3b1_r2) and args.out is not None:
            args.out.mkdir(parents=True, exist_ok=True)
            if args.run_3b0_r2:
                s3b._atomic_write_json(args.out / "stage3b0_r2_summary.json", {
                    "registration": STAGE3B0_R2_REGISTRATION,
                    "label": LABEL,
                    "study_scope": STAGE3B0_R2_STUDY_SCOPE,
                    "physics_result": False,
                    "stage3_go": False,
                    "three_dimensional_go": False,
                    "design_decision_note": DESIGN_DECISION_NOTE,
                    "posthoc_amendment": POSTHOC_AMENDMENT,
                    "amendment_id": AMENDMENT_ID,
                    "verdict": "3B0_R2_HOLD",
                    "reason": "LOCKED_UPSTREAM_SHA256_MISMATCH",
                    "lock_errors": lock_errs,
                    "gates": {"G3B0-R2-L": False, "G3B0-R2-NEG": False, "G3B0-R2-C": False},
                    "wall_s": 0.0,
                })
            if args.run_3b1_r2:
                s3b._atomic_write_json(args.out / "stage3b1_r2_summary.json", {
                    "registration": STAGE3B1_R2_REGISTRATION,
                    "label": LABEL,
                    "study_scope": STAGE3B1_R2_STUDY_SCOPE,
                    "physics_result": False,
                    "stage3_go": False,
                    "three_dimensional_go": False,
                    "design_decision_note": DESIGN_DECISION_NOTE,
                    "posthoc_amendment": POSTHOC_AMENDMENT,
                    "amendment_id": AMENDMENT_ID,
                    "verdict": "3B1_R2_HOLD",
                    "reason": "LOCKED_UPSTREAM_SHA256_MISMATCH",
                    "lock_errors": lock_errs,
                    "gates": {"G3B0-R2-PREREQ": False, "G3B1-LEDGER": False, "G3B1-SIGMA": False, "G3B1-DT36": False, "G3B1-MONO": False},
                    "wall_s": 0.0,
                })
            print(f"STOP TECH_HOLD locked upstream hash mismatch: {lock_errs}", file=sys.stderr)
            return 2
        raise RuntimeError(f"TECH_HOLD locked upstream hash mismatch: {lock_errs}")

    if args.check_3b0_r2:
        specs0 = build_stage3b0_r2_specs(limit_s=args.limit_s)
        geom_ok = True
        for sd in (202, 101):
            for c in (18, 24, 36):
                gm = build_stage3b_r2_cluster_geometry(seed=sd, cells=c)
                if (
                    gm["n_am_halo_t0"] != 0
                    or gm["n_blade_halo_t0"] != 0
                    or gm["phi_b_end_r2"] != 0.0
                    or gm["phi_rel_end_r2"] != 0.0
                ):
                    geom_ok = False
        chk = {
            "status": "CHECK_3B0_R2_OK" if geom_ok else "CHECK_3B0_R2_FAIL",
            "registration": STAGE3B0_R2_REGISTRATION,
            "posthoc_amendment": POSTHOC_AMENDMENT,
            "amendment_id": AMENDMENT_ID,
            "y_b_end_r2": Y_B_END_R2,
            "y_rel_end_r2": Y_REL_END_R2,
            "n_arms": len(specs0),
            "arm_ids": [sp["arm_id"] for sp in specs0],
            "planned_steps": {sp["arm_id"]: sp["planned_steps"] for sp in specs0},
            "contact_mode": "legacy_node",
            "zero_t0_halo_and_phi_b_all": geom_ok,
            "locked_stage3a_sha256_ok": True,
            "locked_stage3b_sha256_ok": True,
        }
        print(json.dumps(chk, indent=2))
        return 0 if geom_ok else 2

    if args.check_3b1_r2:
        specs1 = build_stage3b1_r2_specs(limit_s=args.limit_s)
        chk = {
            "status": "CHECK_3B1_R2_OK",
            "registration": STAGE3B1_R2_REGISTRATION,
            "n_arms": len(specs1),
            "max_n_sub": max(sp["n_sub"] for sp in specs1),
            "min_T_coh_over_dt_eff": min(sp["T_coh_over_dt_eff"] for sp in specs1),
            "contact_mode": "legacy_node",
            "locked_stage3a_sha256_ok": True,
            "locked_stage3b_sha256_ok": True,
        }
        print(json.dumps(chk, indent=2))
        return 0

    if args.dry_bench:
        eng = cm.load_engine(REPO)
        res_dry = run_stage3b_r2_dry_timing(eng)
        print(json.dumps(res_dry, indent=2))
        return 0 if res_dry.get("status") == "DRY_BENCH_OK" else 2

    if not (args.run_3b0_r2 or args.run_3b1_r2):
        raise SystemExit("ERROR: pass one of --check-3b0-r2, --check-3b1-r2, --dry-bench, --run-3b0-r2, --run-3b1-r2")
    if args.out is None:
        raise SystemExit("ERROR: --out is required for --run-3b0-r2 / --run-3b1-r2")

    args.out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()

    if args.run_3b0_r2:
        out_s = args.out / "stage3b0_r2_summary.json"
        try:
            specs = build_stage3b0_r2_specs(limit_s=args.limit_s)
            if args.evaluate_only:
                receipts = _load_arm_receipts_r2(args.out, "S3B0R2_")
            else:
                tasks = [(sp, str(args.out)) for sp in specs]
                receipts = {}
                w = max(1, min(int(args.workers), len(tasks)))
                if w == 1:
                    for t in tasks:
                        aid, rec = _run_one_3b_r2_worker(t)
                        receipts[aid] = rec
                else:
                    with concurrent.futures.ProcessPoolExecutor(max_workers=w) as ex:
                        for aid, rec in ex.map(_run_one_3b_r2_worker, tasks):
                            receipts[aid] = rec
            summary = evaluate_stage3b0_r2_suite(receipts)
            summary["wall_s"] = round(time.perf_counter() - t0, 2)
            summary["provenance"] = collect_stage3b_r2_provenance(REPO, allow_no_git=args.allow_no_git)
            summary["arm_statuses"] = s3b._safe_arm_statuses(receipts)
            s3b._atomic_write_json(out_s, summary)
            print(f"STAGE3B0_R2_DONE verdict={summary['verdict']} wall_s={summary['wall_s']}", flush=True)
            return 0
        except Exception as exc:
            hold_s = {
                "registration": STAGE3B0_R2_REGISTRATION,
                "label": LABEL,
                "study_scope": STAGE3B0_R2_STUDY_SCOPE,
                "physics_result": False,
                "stage3_go": False,
                "three_dimensional_go": False,
                "design_decision_note": DESIGN_DECISION_NOTE,
                "posthoc_amendment": POSTHOC_AMENDMENT,
                "amendment_id": AMENDMENT_ID,
                "verdict": "3B0_R2_HOLD",
                "reason": f"EVALUATION_EXCEPTION:{type(exc).__name__}",
                "gates": {"G3B0-R2-L": False, "G3B0-R2-NEG": False, "G3B0-R2-C": False},
                "wall_s": round(time.perf_counter() - t0, 2),
            }
            s3b._atomic_write_json(out_s, hold_s)
            print(f"STAGE3B0_R2_DONE verdict=3B0_R2_HOLD reason={hold_s['reason']}", flush=True)
            return 2

    # --run-3b1-r2
    out_s = args.out / "stage3b1_r2_summary.json"
    try:
        base_3b0 = _load_arm_receipts_r2(args.base_3b0_r2_dir, "S3B0R2_") if args.base_3b0_r2_dir else {}
        if not args.evaluate_only:
            ev_pre = evaluate_stage3b0_r2_suite(base_3b0)
            pub_pre_ok = False
            pub_pre_verdict: Any = None
            pub_pre_errs: list[str] = []
            if args.base_3b0_r2_dir is not None:
                pub_p = args.base_3b0_r2_dir / "stage3b0_r2_summary.json"
                if pub_p.is_file():
                    try:
                        pub_obj = _load_json_strict(pub_p)
                        pub_pre_verdict = pub_obj.get("verdict") if isinstance(pub_obj, dict) else None
                        pub_chk = verify_stage3b0_r2_summary_consistency(pub_obj, ev_pre)
                        pub_pre_ok = bool(pub_chk.get("pass") is True and pub_chk.get("verdict") == "3B0_R2_PASS")
                        pub_pre_errs = list(pub_chk.get("errors", []))
                    except Exception as exc_p:
                        pub_pre_errs = [f"published_summary_error:{type(exc_p).__name__}"]
                else:
                    pub_pre_errs = ["published_summary_missing"]
            else:
                pub_pre_errs = ["base_3b0_r2_dir_missing"]
            if ev_pre.get("verdict") != "3B0_R2_PASS" or not pub_pre_ok:
                hold_pre = {
                    "registration": STAGE3B1_R2_REGISTRATION,
                    "label": LABEL,
                    "study_scope": STAGE3B1_R2_STUDY_SCOPE,
                    "physics_result": False,
                    "stage3_go": False,
                    "three_dimensional_go": False,
                    "design_decision_note": DESIGN_DECISION_NOTE,
                    "posthoc_amendment": POSTHOC_AMENDMENT,
                    "amendment_id": AMENDMENT_ID,
                    "verdict": "3B1_R2_HOLD",
                    "reason": "PREREQ_3B0_R2_HOLD",
                    "gates": {"G3B0-R2-PREREQ": False, "G3B1-LEDGER": False, "G3B1-SIGMA": False, "G3B1-DT36": False, "G3B1-MONO": False},
                    "prereq_3b0_r2_verdict": ev_pre.get("verdict"),
                    "prereq_3b0_r2_published_verdict": pub_pre_verdict,
                    "prereq_3b0_r2_published_errors": pub_pre_errs,
                    "prereq_3b0_r2_gates": ev_pre.get("gates"),
                    "wall_s": round(time.perf_counter() - t0, 2),
                }
                s3b._atomic_write_json(out_s, hold_pre)
                print(
                    f"STOP Stage 3B-1 r2 launch refused: prerequisite Stage 3B-0 r2 verdict={ev_pre.get('verdict')} published={pub_pre_verdict}",
                    file=sys.stderr,
                )
                return 2
        specs = build_stage3b1_r2_specs(limit_s=args.limit_s)
        if args.evaluate_only:
            receipts = _load_arm_receipts_r2(args.out, "S3B1R2_")
        else:
            tasks = [(sp, str(args.out)) for sp in specs]
            receipts = {}
            w = max(1, min(int(args.workers), len(tasks)))
            if w == 1:
                for t in tasks:
                    aid, rec = _run_one_3b_r2_worker(t)
                    receipts[aid] = rec
            else:
                with concurrent.futures.ProcessPoolExecutor(max_workers=w) as ex:
                    for aid, rec in ex.map(_run_one_3b_r2_worker, tasks):
                        receipts[aid] = rec
        summary = evaluate_stage3b1_r2_suite(receipts, base_3b0)
        summary["wall_s"] = round(time.perf_counter() - t0, 2)
        summary["provenance"] = collect_stage3b_r2_provenance(REPO, allow_no_git=args.allow_no_git)
        summary["arm_statuses"] = s3b._safe_arm_statuses(receipts)
        s3b._atomic_write_json(out_s, summary)
        print(f"STAGE3B1_R2_DONE verdict={summary['verdict']} wall_s={summary['wall_s']}", flush=True)
        return 0
    except Exception as exc:
        hold_s = {
            "registration": STAGE3B1_R2_REGISTRATION,
            "label": LABEL,
            "study_scope": STAGE3B1_R2_STUDY_SCOPE,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "design_decision_note": DESIGN_DECISION_NOTE,
            "posthoc_amendment": POSTHOC_AMENDMENT,
            "amendment_id": AMENDMENT_ID,
            "verdict": "3B1_R2_HOLD",
            "reason": f"EVALUATION_EXCEPTION:{type(exc).__name__}",
            "gates": {"G3B0-R2-PREREQ": False, "G3B1-LEDGER": False, "G3B1-SIGMA": False, "G3B1-DT36": False, "G3B1-MONO": False},
            "wall_s": round(time.perf_counter() - t0, 2),
        }
        s3b._atomic_write_json(out_s, hold_s)
        print(f"STAGE3B1_R2_DONE verdict=3B1_R2_HOLD reason={hold_s['reason']}", flush=True)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
