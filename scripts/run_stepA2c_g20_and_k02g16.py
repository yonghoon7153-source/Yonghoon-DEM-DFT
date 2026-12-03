#!/usr/bin/env python3
"""Suyoung 2D Step A-2C (R3): 19-arm Revised Development Load-Sensitivity Pack (K02 g16 x 10 + K10 g20 x 9).

Scope: DEVELOPMENT_DATA_ONLY / DEVELOPMENT_LOAD_SENSITIVITY
  (physics_result=False, slim_3b_n64=True, full_memo32_stage3_complete=False,
   stage3_go=False, three_dimensional_go=False).

Revisions locking Codex audit_prelaunch_hit2_1203 (A-01..A-03, X-01) and
Codex audit_prelaunch_hit2_r2_1203 (R2-01..R2-08):
  - R2-08: Thread env vars (OMP/OPENBLAS/MKL/NUMEXPR) set BEFORE importing numpy and recorded in
    both arm_meta.json and summary JSON; canonical entrypoint is run_hit2_stepA2c.sh.
  - R2-01: Full 3-seed K02 diagnostic (strict 3-seed & both-sided interval checks, detailed vs summary
    rules) + K10 per-seed ordering, positive-denominator raw pressure ratios, CB20 [0.94, 1.00] checks,
    and 9-series actual-grid Richardson table wired directly into stepA2c_summary.json AND offline
    --analyze-only (supporting verified archived Step A-2 / rem6 / Step A-2B baseline tarballs/dirs).
  - R2-02 & R2-07: Exact pinned-driver 25-step mean + check_3b_load_stop cap-before-target priority;
    strict trace-vs-result consistency verification on publish & resume; required trace columns
    (never silently defaults missing mean_abs_theta_AM_rad to 0); explicit u4_status='NOT_MEASURED_LOAD_ONLY'.
  - R2-03: Pre-computed seed pack_sha256, actual integer grid, exact dt, v_wall, p_cap, and limit_s
    hashed inside spec_sha256 and verified against result.json and every LOAD trace time step.
  - R2-04: Strict finiteness check on all 4 crosscheck_100 values and diffs (never max() over NaN)
    blocking both publication and Stage 1 launch on any non-finite value.
  - R2-05: Non-COMPLETE / TIME_LIMIT arms preserved intact under _incomplete/ (never deleted, never
    published as complete cache); exclusive single-writer OS lock on output root & per-arm plus
    live-PID check protecting in-progress staging dirs from concurrent recovery deletion.
  - R2-06: Strict p > 0.5 requirement in compute_richardson_3pt (exact p=0.5 -> N/A) and explicit
    CB20 [0.94, 1.00] upper-bound excursion classification.
"""
from __future__ import annotations

import os

# R2-08: Set all four BLAS/OpenMP/NumExpr thread env vars BEFORE importing numpy!
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import argparse
import concurrent.futures
import csv
import datetime
import functools
import hashlib
import io
import json
import math
import platform
import posixpath
import re
import shutil
import sys
import tarfile
import time
from pathlib import Path
from typing import Any

try:
    import resource
except ImportError:  # Windows local unit-test environment
    resource = None  # type: ignore[assignment]

try:
    import fcntl
except ImportError:
    fcntl = None  # type: ignore[assignment]

try:
    import msvcrt
except ImportError:
    msvcrt = None  # type: ignore[assignment]

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import suyoung_planA_step2_driver as s2  # noqa: E402

LABEL = "DEVELOPMENT_DATA_ONLY"
STUDY_SCOPE = "DEVELOPMENT_LOAD_SENSITIVITY"
REGISTRATION = "suyoung_planA_step2c_g20_and_k02g16_20261203"
FIXED_WINDOW_TIME = 0.010
P_CAP_OVER_E = 0.50
LIMIT_S_K02 = 43200.0   # 12h per-arm safety cap for K02 g16 (~0.35-2.02h typical)
LIMIT_S_K10 = 108000.0  # 30h per-arm safety cap for K10 g20 (~14.8-17.5h typical @ 9 concurrent)

REQUIRED_SEEDS = (101, 202, 303)
THREAD_ENV_KEYS = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)
REQUIRED_TRACE_COLUMNS = (
    "step",
    "time_code",
    "phase",
    "height",
    "phi_m",
    "phi_d",
    "p_bot_over_E",
    "p_bot_SE_over_E",
    "p_bot_AM_over_E",
    "am_load_share",
    "p_top_over_E",
    "p_top_SE_over_E",
    "p_top_AM_over_E",
    "o10_nonaff_over_d0",
    "mean_abs_theta_AM_rad",
    "kinetic_energy",
    "momentum_y_residual",
    "floor_max_penetration",
)

DRIVER_PINS = {
    "docs/reviews/suyoung_next_registrations_20261125/driver/driver.py": "d45c53f5d8dd43e629fa97eb322cb97446ba894d96c900c4e8976514217d3179",
    "scripts/suyoung_planA_step2_driver.py": "c2c33832797305891499e252922c643c16e083717adeb5906d96860e456cb9f8",
}

REF_S100 = {
    "step": 100,
    "phi_m": 0.7007856531531778,
    "phi_d": 0.7007842183101668,
    "p_bot_over_E": 0.0,
    "o10_nonaff_over_d0": 0.004496871854793672,
}

# Stage 1: 10 short K02 g16 arms (recovered & summarized BEFORE launching long K10 g20!)
ARMS_K02_G16 = [
    # 4 x mu=0.5 (completes 3-seed with archived s101)
    ("K02_A05_g16_s202", 0.20, "A", 0.5, 16, 202),
    ("K02_F05_g16_s202", 0.20, "F", 0.5, 16, 202),
    ("K02_A05_g16_s303", 0.20, "A", 0.5, 16, 303),
    ("K02_F05_g16_s303", 0.20, "F", 0.5, 16, 303),
    # 6 x mu=0.0 (3-seed auxiliary control)
    ("K02_A00_g16_s101", 0.20, "A", 0.0, 16, 101),
    ("K02_F00_g16_s101", 0.20, "F", 0.0, 16, 101),
    ("K02_A00_g16_s202", 0.20, "A", 0.0, 16, 202),
    ("K02_F00_g16_s202", 0.20, "F", 0.0, 16, 202),
    ("K02_A00_g16_s303", 0.20, "A", 0.0, 16, 303),
    ("K02_F00_g16_s303", 0.20, "F", 0.0, 16, 303),
]

# Stage 2: 9 long K10 g20 arms (3-point screening ladder g12 -> g16 -> g20 across all 3 seeds)
ARMS_K10_G20 = [
    ("K10_F00_g20_s101", 1.00, "F", 0.0, 20, 101),
    ("K10_F05_g20_s101", 1.00, "F", 0.5, 20, 101),
    ("K10_S_g20_s101",   1.00, "S", 0.5, 20, 101),
    ("K10_F00_g20_s202", 1.00, "F", 0.0, 20, 202),
    ("K10_F05_g20_s202", 1.00, "F", 0.5, 20, 202),
    ("K10_S_g20_s202",   1.00, "S", 0.5, 20, 202),
    ("K10_F00_g20_s303", 1.00, "F", 0.0, 20, 303),
    ("K10_F05_g20_s303", 1.00, "F", 0.5, 20, 303),
    ("K10_S_g20_s303",   1.00, "S", 0.5, 20, 303),
]

ARMS_ALL = ARMS_K02_G16 + ARMS_K10_G20

_STAGING_PID_RE = re.compile(r"\.(?:staging|stale)\.(\d+)(?:\.\d+)?$")


# ---------------------------------------------------------------------------
# Basic verification, strict JSON equality, atomic IO, and single-writer locks
# ---------------------------------------------------------------------------

def verify_pinned_drivers(root: Path = ROOT) -> dict[str, str]:
    """3B-S01 / X-01: Verify exact SHA-256 of both pinned drivers before any output creation or execution."""
    verified: dict[str, str] = {}
    for rel, expected in DRIVER_PINS.items():
        p = Path(root) / rel
        if not p.is_file():
            raise RuntimeError(f"Pinned driver missing: {rel}")
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError(f"Pinned driver SHA-256 mismatch for {rel}: actual={actual} expected={expected}")
        verified[rel] = actual
    return verified


def _env_snapshot() -> dict[str, Any]:
    """Capture runtime environment including all 4 required thread variables (R2-08)."""
    env = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "rss_metric_note": "Linux ru_maxrss process cumulative high-water mark in MiB (None on Windows)",
    }
    for k in THREAD_ENV_KEYS:
        env[k] = os.environ.get(k)
    return env


def _is_real_number(val: Any) -> bool:
    return (not isinstance(val, bool)) and isinstance(val, (int, float)) and math.isfinite(float(val))


def _is_strict_int(val: Any) -> bool:
    return (not isinstance(val, bool)) and isinstance(val, int)


def _strict_json_equal(a: Any, b: Any) -> bool:
    """Strict JSON value & type equality preventing Python bool==int coercion (X-01)."""
    if type(a) is bool or type(b) is bool:
        return type(a) is type(b) and a == b
    if isinstance(a, dict) and isinstance(b, dict):
        if a.keys() != b.keys():
            return False
        return all(_strict_json_equal(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return False
        return all(_strict_json_equal(x, y) for x, y in zip(a, b))
    if type(a) is not type(b):
        return False
    return a == b


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    """Write JSON to a sibling temporary file, fsync, and atomically replace target path (X-01)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.parent / f".{path.name}.tmp.{os.getpid()}.{time.time_ns()}"
    data = (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    try:
        with tmp_path.open("wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def _publish_staged_dir(stage_dir: Path, dst_dir: Path) -> None:
    """Publish a verified staging directory via two-rename swap with rollback (X-01)."""
    stale_dir: Path | None = None
    if dst_dir.exists():
        stale_dir = dst_dir.parent / f".{dst_dir.name}.stale.{os.getpid()}.{time.time_ns()}"
        os.rename(dst_dir, stale_dir)
    try:
        os.rename(stage_dir, dst_dir)
    except Exception:
        if stale_dir is not None and stale_dir.exists() and not dst_dir.exists():
            os.rename(stale_dir, dst_dir)
        raise
    if stale_dir is not None and stale_dir.exists():
        shutil.rmtree(stale_dir, ignore_errors=True)


def _summary_matches_expected(
    summary_path: Path,
    expected: dict[str, Any],
    *,
    volatile_keys: tuple[str, ...] = ("wall_s", "timestamp_utc"),
) -> bool:
    """Strict type-aware deep equality check of existing summary JSON vs reconstructed summary (X-01)."""
    if not summary_path.is_file():
        return False
    try:
        prev = json.loads(summary_path.read_text(encoding="utf-8"))
        if not isinstance(prev, dict):
            return False
        prev_cmp = {k: v for k, v in prev.items() if k not in volatile_keys}
        exp_cmp = {k: v for k, v in expected.items() if k not in volatile_keys}
        return _strict_json_equal(prev_cmp, exp_cmp)
    except (OSError, ValueError, TypeError):
        return False


def _max_rss_mb() -> float | None:
    if resource is None:
        return None
    try:
        ru = resource.getrusage(resource.RUSAGE_SELF)
        return round(float(ru.ru_maxrss) / 1024.0, 2)
    except Exception:
        return None


def _is_pid_alive(pid: int) -> bool:
    """Best-effort check whether an OS process with given PID is currently alive (R2-05)."""
    if pid <= 0:
        return False
    if pid == os.getpid():
        return True
    if os.name == "nt":
        try:
            import ctypes
            PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
            STILL_ACTIVE = 259
            h = ctypes.windll.kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid))
            if not h:
                err = ctypes.windll.kernel32.GetLastError()
                return err == 5  # ERROR_ACCESS_DENIED => alive
            try:
                code = ctypes.c_ulong(0)
                if ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code)):
                    return int(code.value) == STILL_ACTIVE
                return False
            finally:
                ctypes.windll.kernel32.CloseHandle(h)
        except Exception:
            return False
    try:
        os.kill(int(pid), 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False


class _ExclusiveFileLock:
    """Non-blocking OS-enforced single-writer lockfile with PID metadata (R2-05)."""

    def __init__(self, lock_path: Path, owner_label: str) -> None:
        self.lock_path = Path(lock_path)
        self.owner_label = owner_label
        self._fp: Any = None

    def __enter__(self) -> "_ExclusiveFileLock":
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        fp = self.lock_path.open("a+b")
        try:
            if fcntl is not None:
                fcntl.flock(fp.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            elif msvcrt is not None:
                fp.seek(0)
                if self.lock_path.stat().st_size == 0:
                    fp.write(b" ")
                    fp.flush()
                fp.seek(0)
                msvcrt.locking(fp.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                raise RuntimeError("No OS file-locking primitive available")
        except OSError as exc:
            fp.close()
            raise RuntimeError(
                f"Active writer already holds exclusive lock {self.lock_path} ({self.owner_label})"
            ) from exc
        fp.seek(0)
        fp.truncate()
        meta = json.dumps(
            {
                "pid": os.getpid(),
                "owner": self.owner_label,
                "acquired_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            }
        ).encode("utf-8")
        fp.write(meta + b"\n")
        fp.flush()
        self._fp = fp
        return self

    def __exit__(self, *exc: Any) -> bool:
        if self._fp is not None:
            try:
                if fcntl is not None:
                    fcntl.flock(self._fp.fileno(), fcntl.LOCK_UN)
                elif msvcrt is not None:
                    self._fp.seek(0)
                    msvcrt.locking(self._fp.fileno(), msvcrt.LK_UNLCK, 1)
            except OSError:
                pass
            try:
                self._fp.close()
            except OSError:
                pass
            self._fp = None
        return False


# ---------------------------------------------------------------------------
# R2-03: Deterministic pre-computed physics spec (pack_sha256, grid, dt, limit_s)
# ---------------------------------------------------------------------------

@functools.lru_cache(maxsize=64)
def _cached_packing_and_material_params(
    kappa_target: float,
    cells_min_d: int,
    n_disks: int,
    seed: int,
    root_str: str,
) -> dict[str, Any]:
    eng = s2.load_engine(Path(root_str))
    pack = s2.generate_loose_polydisperse_packing(
        n_disks=int(n_disks), kappa_target=float(kappa_target), phi0_target=0.70, seed=int(seed)
    )
    d_min = 2.0 * float(pack["r_min"])
    grid = int(round(int(cells_min_d) / d_min))
    mat = s2.make_3b_elastic_material(eng, nu=0.49)
    c_p = math.sqrt(float(mat.LAM) + 2.0 * float(mat.MU))
    c_s = math.sqrt(float(mat.MU))
    dt = float(0.30 / (grid * c_p))
    v_wall = float(0.034 * c_s)
    width = float(pack["width"])
    natural_max_load_steps = int(math.ceil((0.35 * width) / (v_wall * dt)))
    natural_unload_steps = int(math.ceil((0.15 * width) / (v_wall * dt)))
    raw_psha = pack["pack_sha256"]
    pack_sha: Any = [str(x) for x in raw_psha] if isinstance(raw_psha, (list, tuple)) else str(raw_psha)
    return {
        "pack_sha256": pack_sha,
        "kappa_actual": float(pack["kappa_actual"]),
        "phi0": float(pack["phi0"]),
        "n_se_disks": int(pack["n_se"]),
        "n_am_disks": int(pack["n_am"]),
        "r_min": float(pack["r_min"]),
        "r_mean": float(pack["r_mean"]),
        "width": width,
        "grid": grid,
        "dt": dt,
        "v_wall": v_wall,
        "natural_max_load_steps": natural_max_load_steps,
        "natural_unload_steps": natural_unload_steps,
        "p_cap_over_E": float(P_CAP_OVER_E),
    }


def expected_arm_physics_params(
    kappa_target: float,
    cells_min_d: int,
    seed: int,
    *,
    n_disks: int = 64,
    root: Path = ROOT,
) -> dict[str, Any]:
    """Return exact deterministic initial packing hash, integer grid, dt, and v_wall for any 3b arm (R2-03)."""
    return dict(
        _cached_packing_and_material_params(
            float(kappa_target), int(cells_min_d), int(n_disks), int(seed), str(Path(root).resolve())
        )
    )


def build_arm_spec_contract(
    name: str,
    kappa: float,
    contact: str,
    mu: float,
    cells: int,
    seed: int,
    *,
    sources_record: dict[str, Any],
    pinned_drivers: dict[str, str],
    n_disks: int = 64,
    do_unload: bool = False,
    window_time: float = FIXED_WINDOW_TIME,
    limit_s: float | None = None,
    runner_sha256: str | None = None,
    root: Path = ROOT,
) -> dict[str, Any]:
    """Build deterministic execution contract & spec_sha256 binding pack_sha256, grid, dt, limit_s, sources & drivers (R2-03)."""
    p_target = 0.25 if float(kappa) >= 0.99 else 0.40
    aux_p = 0.24 if float(kappa) >= 0.99 else 0.38
    eff_limit_s = float(limit_s) if limit_s is not None else float(LIMIT_S_K10 if int(cells) >= 20 else LIMIT_S_K02)
    r_sha = runner_sha256 if runner_sha256 is not None else hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    phys = expected_arm_physics_params(kappa, cells, seed, n_disks=n_disks, root=root)
    spec_obj = {
        "registration": REGISTRATION,
        "study_scope": STUDY_SCOPE,
        "arm_id": str(name),
        "kappa_target": float(kappa),
        "kappa_actual": phys["kappa_actual"],
        "phi0": phys["phi0"],
        "n_se_disks": phys["n_se_disks"],
        "n_am_disks": phys["n_am_disks"],
        "pack_sha256": phys["pack_sha256"],
        "grid": phys["grid"],
        "dt": phys["dt"],
        "v_wall": phys["v_wall"],
        "natural_max_load_steps": phys["natural_max_load_steps"],
        "natural_unload_steps": phys["natural_unload_steps"],
        "p_cap_over_E": phys["p_cap_over_E"],
        "contact": str(contact),
        "mu": float(mu),
        "cells_min_d": int(cells),
        "seed": int(seed),
        "n_disks": int(n_disks),
        "do_unload": bool(do_unload),
        "p_target_over_E": float(p_target),
        "aux_p_over_E": float(aux_p),
        "fixed_window_time": float(window_time),
        "limit_s": eff_limit_s,
        "pinned_sources": sources_record,
        "pinned_drivers": pinned_drivers,
        "runner_sha256": r_sha,
    }
    canonical = json.dumps(spec_obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    spec_sha = hashlib.sha256(canonical).hexdigest()
    return {**spec_obj, "spec_sha256": spec_sha}


# ---------------------------------------------------------------------------
# A-02 / R2-02 / R2-07: Exact driver 25-step stop + fixed time-window readouts
# ---------------------------------------------------------------------------

def compute_trace_readouts(
    trace_bytes: bytes,
    *,
    p_target_over_E: float,
    aux_p_over_E: float,
    p_cap_over_E: float = P_CAP_OVER_E,
    window_time: float = FIXED_WINDOW_TIME,
    phi_levels: tuple[float, ...] = (0.86, 0.90, 0.94),
    expected_dt: float | None = None,
) -> dict[str, Any]:
    """Compute independent trace integrity, exact pinned-driver 25-step stop replay,
    exact backward fixed physical time-window (0.010) step-impulse integral, auxiliary
    common load point, and raw-curve Phi-level pressure readouts (A-02, R2-02, R2-07).

    Strict invariants:
      - All 18 S3B_COLUMNS including 'mean_abs_theta_AM_rad' are REQUIRED (never silently defaults to 0).
      - Native 25-step mean uses the exact same per-window float(np.mean(p_bot_hist[-25:])) and
        s2.check_3b_load_stop(m25, p_target, p_cap) cap-before-target precedence as the pinned driver.
      - Fixed time window (0.010) never fabricates/extrapolates: returns NOT_BRACKETED & phi_m=None.
    """
    reader = csv.DictReader(io.StringIO(trace_bytes.decode("ascii"), newline=""))
    fieldnames = reader.fieldnames or []
    missing_cols = [c for c in REQUIRED_TRACE_COLUMNS if c not in fieldnames]
    if missing_cols:
        raise ValueError(f"Missing required trace.csv column(s): {missing_cols}")

    rows = list(reader)
    if not rows:
        raise ValueError("Empty trace.csv")

    load_t: list[float] = []
    load_p: list[float] = []
    load_phim: list[float] = []
    load_phid: list[float] = []
    load_am_share: list[float] = []
    load_o10: list[float] = []
    load_theta: list[float] = []
    all_load_phim: list[float] = []
    all_load_p: list[float] = []
    n_unload = 0
    nonfinite = 0
    max_pen = 0.0
    max_res = 0.0
    seen_unload = False

    for idx_r, r in enumerate(rows):
        st_v = int(r["step"])
        if st_v != idx_r:
            raise ValueError(f"Non-contiguous step at row {idx_r}: got {st_v}")
        for k in REQUIRED_TRACE_COLUMNS:
            if k in ("step", "phase"):
                continue
            fv = float(r[k])
            if not math.isfinite(fv):
                nonfinite += 1
        ph = r["phase"]
        if idx_r == 0:
            if ph != "INITIAL":
                raise ValueError(f"Row 0 must have phase INITIAL, got {ph}")
        elif ph == "LOAD":
            if seen_unload:
                raise ValueError(f"LOAD row at step {idx_r} appeared after UNLOAD")
        elif ph == "UNLOAD":
            seen_unload = True
            n_unload += 1
        else:
            raise ValueError(f"Unexpected trace phase at step {idx_r}: {ph}")

        pm = float(r["phi_m"])
        pb = float(r["p_bot_over_E"])
        max_pen = max(max_pen, float(r["floor_max_penetration"]))
        max_res = max(max_res, abs(float(r["momentum_y_residual"])))
        if ph in ("INITIAL", "LOAD"):
            all_load_phim.append(pm)
            all_load_p.append(pb)
        if ph == "LOAD":
            load_t.append(float(r["time_code"]))
            load_p.append(pb)
            load_phim.append(pm)
            load_phid.append(float(r["phi_d"]))
            load_am_share.append(float(r["am_load_share"]))
            load_o10.append(float(r["o10_nonaff_over_d0"]))
            load_theta.append(float(r["mean_abs_theta_AM_rad"]))

    # Raw-curve first-crossing pressure at Phi_m levels (never mixed with smoothed stopping values!)
    raw_p_at_phi: dict[str, float | None] = {}
    for phi_tgt in phi_levels:
        val_out: float | None = None
        for i in range(1, len(all_load_phim)):
            f0, p0 = all_load_phim[i - 1], all_load_p[i - 1]
            f1, p1 = all_load_phim[i], all_load_p[i]
            if f0 <= phi_tgt <= f1 and f1 > f0:
                val_out = float(p0 + (phi_tgt - f0) / (f1 - f0) * (p1 - p0))
                break
        raw_p_at_phi[f"{phi_tgt:.2f}"] = val_out

    n_load = len(load_t)
    t_arr = np.asarray(load_t, dtype=np.float64)
    p_arr = np.asarray(load_p, dtype=np.float64)
    pm_arr = np.asarray(load_phim, dtype=np.float64)
    pd_arr = np.asarray(load_phid, dtype=np.float64)

    # Validate time step consistency across LOAD rows (R2-03)
    dt_step: float | None = None
    dt_max_abs_err: float | None = None
    if n_load >= 1:
        boundary = np.r_[0.0, t_arr]
        widths = np.diff(boundary)
        if not np.all(np.isfinite(widths)) or not np.all(widths > 0.0):
            raise ValueError("Non-positive or non-finite time step in LOAD trace")
        dt_step = float(widths[0])
        if expected_dt is not None:
            exp_t = float(expected_dt) * np.arange(1, n_load + 1, dtype=np.float64)
            dt_err_w = float(np.max(np.abs(widths - float(expected_dt))))
            dt_err_t = float(np.max(np.abs(t_arr - exp_t)))
            dt_max_abs_err = max(dt_err_w, dt_err_t)
            tol_w = max(1e-14, 1e-9 * float(expected_dt))
            tol_t = max(1e-14, 1e-9 * float(expected_dt) * n_load)
            if dt_err_w > tol_w or dt_err_t > tol_t:
                raise ValueError(
                    f"Trace dt mismatch vs expected_dt={expected_dt}: "
                    f"dt_trace={dt_step}, max_width_err={dt_err_w}, max_time_err={dt_err_t}"
                )

    # Exact pinned-driver 25-step rolling mean & cap-before-target stop replay (R2-02)
    # Uses sliding_window_view(p_arr, 25).mean(axis=1) (zero cumsum drift, bit-exact with np.mean(p[i-24:i+1])).
    max_native25: float | None = None
    driver_stop_kind: str | None = None
    driver_stop_idx: int | None = None
    native25_aux_idx: int | None = None
    native25_unc_target_idx: int | None = None
    if n_load >= 25:
        roll25 = np.lib.stride_tricks.sliding_window_view(p_arr, 25).mean(axis=1)
        max_native25 = float(np.max(roll25))
        hits_aux = np.nonzero(roll25 >= float(aux_p_over_E))[0]
        if len(hits_aux) > 0:
            native25_aux_idx = int(hits_aux[0] + 24)
        hits_unc = np.nonzero(roll25 >= float(p_target_over_E))[0]
        if len(hits_unc) > 0:
            native25_unc_target_idx = int(hits_unc[0] + 24)
        # First index hitting either p_target or p_cap, then apply exact s2.check_3b_load_stop (CAP before TARGET)
        hits_stop = np.nonzero((roll25 >= float(p_cap_over_E)) | (roll25 >= float(p_target_over_E)))[0]
        if len(hits_stop) > 0:
            i0 = int(hits_stop[0])
            driver_stop_idx = i0 + 24
            driver_stop_kind = s2.check_3b_load_stop(float(roll25[i0]), float(p_target_over_E), float(p_cap_over_E))

    # Exact backward fixed physical time-window (window_time = 0.010) step-impulse integral
    w_t = float(window_time)
    max_fixed: float | None = None
    fixed_target_idx: int | None = None
    fixed_aux_idx: int | None = None
    if n_load >= 1:
        boundary = np.r_[0.0, t_arr]
        widths = np.diff(boundary)
        impulse = np.r_[0.0, np.cumsum(p_arr * widths)]
        valid = t_arr >= w_t - 1e-15
        if np.any(valid):
            valid_idx = np.nonzero(valid)[0]
            fixed_vals = (impulse[valid_idx + 1] - np.interp(t_arr[valid_idx] - w_t, boundary, impulse)) / w_t
            max_fixed = float(np.max(fixed_vals))
            ht = np.nonzero(fixed_vals >= float(p_target_over_E))[0]
            if len(ht) > 0:
                fixed_target_idx = int(valid_idx[ht[0]])
            ha = np.nonzero(fixed_vals >= float(aux_p_over_E))[0]
            if len(ha) > 0:
                fixed_aux_idx = int(valid_idx[ha[0]])

    def _pack_hit(
        idx_hit: int | None,
        threshold: float,
        max_val: float | None,
        *,
        status_override: str | None = None,
    ) -> dict[str, Any]:
        if idx_hit is None or status_override == "HIT_PRESSURE_CAP":
            return {
                "status": status_override if status_override is not None else "NOT_BRACKETED",
                "threshold_p_over_E": float(threshold),
                "max_achieved_p_over_E": max_val,
                "load_step": int(idx_hit + 1) if (idx_hit is not None and status_override == "HIT_PRESSURE_CAP") else None,
                "time_code": float(t_arr[idx_hit]) if (idx_hit is not None and status_override == "HIT_PRESSURE_CAP") else None,
                "phi_m": None,
                "phi_d": None,
                "am_load_share": None,
                "o10_nonaff_over_d0": None,
                "mean_abs_theta_AM_rad": None,
            }
        return {
            "status": "REACHED",
            "threshold_p_over_E": float(threshold),
            "max_achieved_p_over_E": max_val,
            "load_step": int(idx_hit + 1),
            "time_code": float(t_arr[idx_hit]),
            "phi_m": float(pm_arr[idx_hit]),
            "phi_d": float(pd_arr[idx_hit]),
            "am_load_share": float(load_am_share[idx_hit]),
            "o10_nonaff_over_d0": float(load_o10[idx_hit]),
            "mean_abs_theta_AM_rad": float(load_theta[idx_hit]),
        }

    # Exact driver stopping record (cap takes precedence over target!)
    if driver_stop_kind == "TARGET":
        native25_target_rec = _pack_hit(driver_stop_idx, p_target_over_E, max_native25)
    elif driver_stop_kind == "CAP":
        native25_target_rec = _pack_hit(
            driver_stop_idx, p_target_over_E, max_native25, status_override="HIT_PRESSURE_CAP"
        )
    else:
        native25_target_rec = _pack_hit(None, p_target_over_E, max_native25)

    return {
        "n_rows": len(rows),
        "n_load_steps": n_load,
        "n_unload_steps": n_unload,
        "dt_trace": dt_step,
        "dt_max_abs_err": dt_max_abs_err,
        "nonfinite_trace_entries": int(nonfinite),
        "max_floor_penetration_trace": float(max_pen),
        "max_abs_momentum_residual_trace": float(max_res),
        "window_time": w_t,
        "p_cap_over_E": float(p_cap_over_E),
        "driver_stop_replay": {
            "stop_kind": driver_stop_kind,
            "stop_load_step": int(driver_stop_idx + 1) if driver_stop_idx is not None else None,
            "phi_m_at_stop": float(pm_arr[driver_stop_idx]) if driver_stop_kind == "TARGET" and driver_stop_idx is not None else None,
            "phi_d_at_stop": float(pd_arr[driver_stop_idx]) if driver_stop_kind == "TARGET" and driver_stop_idx is not None else None,
        },
        "native25_target": native25_target_rec,
        "native25_threshold_crossing_ignoring_cap": _pack_hit(
            native25_unc_target_idx, p_target_over_E, max_native25
        ),
        "native25_aux": _pack_hit(native25_aux_idx, aux_p_over_E, max_native25),
        "fixed_window_target": _pack_hit(fixed_target_idx, p_target_over_E, max_fixed),
        "fixed_window_aux": _pack_hit(fixed_aux_idx, aux_p_over_E, max_fixed),
        "raw_curve_p_over_E_at_phi": raw_p_at_phi,
        "o10_note": "disk_center_nonaffine_rms_over_d0_only_no_neighbor_swap_trajectory",
    }


# ---------------------------------------------------------------------------
# A-01 / R2-01: Canonical memo_v3_2 §4 detailed interval vs summary formula diagnostic
# ---------------------------------------------------------------------------

def evaluate_k02_af_diagnostic(
    delta_phi_by_seed: dict[int, float],
    *,
    delta_lo_by_seed: dict[int, float] | None = None,
    delta_hi_by_seed: dict[int, float] | None = None,
    required_seeds: tuple[int, ...] = REQUIRED_SEEDS,
    interval_basis: str = "point_interval",
) -> dict[str, Any]:
    """Evaluate K02 Delta phi = phi_m(F) - phi_m(A) under BOTH canonical memo_v3_2 §4 formulas (A-01, R2-01).

    Strict invariants:
      - Strictly labeled DEVELOPMENT_LOAD_SENSITIVITY (formal_grade_allowed=False).
      - Rejects one-sided interval arguments (must pass BOTH delta_lo_by_seed and delta_hi_by_seed or neither).
      - Requires ALL required_seeds (101, 202, 303) with finite values before issuing any 3-seed class.
      - Summary rule enforces BOTH mean(|Delta phi|) <= 0.01 AND full-interval containment in [-0.02, +0.02];
        point-only rule is reported separately under memo_v32_summary_point_only_class.
    """
    if (delta_lo_by_seed is None) != (delta_hi_by_seed is None):
        raise ValueError("delta_lo_by_seed and delta_hi_by_seed must either both be provided or both be None")

    present_seeds = sorted(int(s) for s in delta_phi_by_seed.keys())
    missing_seeds = [int(s) for s in required_seeds if int(s) not in delta_phi_by_seed]
    if missing_seeds:
        return {
            "diagnostic_only": True,
            "study_scope": STUDY_SCOPE,
            "formal_grade_allowed": False,
            "status": "INCOMPLETE_SEEDS",
            "interval_basis": interval_basis,
            "required_seeds": list(required_seeds),
            "seeds": present_seeds,
            "missing_seeds": missing_seeds,
            "per_seed_delta_phi": {str(s): float(delta_phi_by_seed[s]) for s in present_seeds},
            "memo_v32_detailed_interval_class": "INCOMPLETE_SEEDS",
            "memo_v32_summary_abs_class": "INCOMPLETE_SEEDS",
            "memo_v32_summary_point_only_class": "INCOMPLETE_SEEDS",
            "formulas_agree": None,
        }

    seeds = [int(s) for s in required_seeds]
    d_vals: list[float] = []
    l_vals: list[float] = []
    u_vals: list[float] = []
    for s in seeds:
        dv = delta_phi_by_seed[s]
        if not _is_real_number(dv):
            return {
                "diagnostic_only": True,
                "study_scope": STUDY_SCOPE,
                "formal_grade_allowed": False,
                "status": "INCOMPLETE_NONFINITE",
                "interval_basis": interval_basis,
                "seeds": seeds,
                "memo_v32_detailed_interval_class": "INCOMPLETE_NONFINITE",
                "memo_v32_summary_abs_class": "INCOMPLETE_NONFINITE",
                "memo_v32_summary_point_only_class": "INCOMPLETE_NONFINITE",
                "formulas_agree": None,
            }
        dv_f = float(dv)
        if delta_lo_by_seed is not None and delta_hi_by_seed is not None:
            if s not in delta_lo_by_seed or s not in delta_hi_by_seed:
                raise ValueError(f"Missing interval bound for seed {s}")
            lv = delta_lo_by_seed[s]
            uv = delta_hi_by_seed[s]
            if not (_is_real_number(lv) and _is_real_number(uv)):
                return {
                    "diagnostic_only": True,
                    "study_scope": STUDY_SCOPE,
                    "formal_grade_allowed": False,
                    "status": "INCOMPLETE_NONFINITE",
                    "interval_basis": interval_basis,
                    "seeds": seeds,
                    "memo_v32_detailed_interval_class": "INCOMPLETE_NONFINITE",
                    "memo_v32_summary_abs_class": "INCOMPLETE_NONFINITE",
                    "memo_v32_summary_point_only_class": "INCOMPLETE_NONFINITE",
                    "formulas_agree": None,
                }
            lv_f, uv_f = float(lv), float(uv)
            if lv_f > uv_f + 1e-15:
                raise ValueError(f"Inverted interval for seed {s}: L={lv_f} > U={uv_f}")
        else:
            lv_f = uv_f = dv_f
        d_vals.append(dv_f)
        l_vals.append(lv_f)
        u_vals.append(uv_f)

    mean_d = float(np.mean(d_vals))
    mean_abs_d = float(np.mean([abs(v) for v in d_vals]))
    worst_abs_by_seed = [max(abs(lv), abs(uv)) for lv, uv in zip(l_vals, u_vals)]
    mean_worst_abs_d = float(np.mean(worst_abs_by_seed))
    mean_l = float(np.mean(l_vals))
    mean_u = float(np.mean(u_vals))
    med_d = float(np.median(d_vals))

    # Memo v3.2 §4 L453 detailed interval rule
    if mean_l >= 0.02 and all(v >= 0.01 for v in l_vals):
        detailed = "A_INSUFFICIENT"
    elif mean_u <= -0.02 and all(v <= -0.01 for v in u_vals):
        detailed = "A_OPPOSITE"
    elif mean_l >= -0.01 and mean_u <= 0.01 and all(lv >= -0.02 and uv <= 0.02 for lv, uv in zip(l_vals, u_vals)):
        detailed = "A_SUFFICIENT"
    else:
        detailed = "INTERMEDIATE"

    # Memo v3.2 L96 summary rule over FULL intervals [L_i, U_i]:
    # max_{x_i in [L_i, U_i]} mean(|x_i|) = mean(max(|L_i|, |U_i|)) <= 0.01 AND every [L_i, U_i] subset [-0.02, +0.02] (R2-01)
    if mean_l >= 0.02 and all(v >= 0.01 for v in l_vals):
        summary_interval = "A_INSUFFICIENT"
    elif mean_u <= -0.02 and all(v <= -0.01 for v in u_vals):
        summary_interval = "A_OPPOSITE"
    elif mean_worst_abs_d <= 0.01 and all(lv >= -0.02 and uv <= 0.02 for lv, uv in zip(l_vals, u_vals)):
        summary_interval = "A_SUFFICIENT"
    else:
        summary_interval = "INTERMEDIATE"

    # Point-estimate-only summary rule (recorded explicitly for audit transparency)
    if mean_l >= 0.02 and all(v >= 0.01 for v in l_vals):
        summary_point_only = "A_INSUFFICIENT"
    elif mean_u <= -0.02 and all(v <= -0.01 for v in u_vals):
        summary_point_only = "A_OPPOSITE"
    elif mean_abs_d <= 0.01 and all(abs(v) <= 0.02 for v in d_vals):
        summary_point_only = "A_SUFFICIENT"
    else:
        summary_point_only = "INTERMEDIATE"

    return {
        "diagnostic_only": True,
        "study_scope": STUDY_SCOPE,
        "formal_grade_allowed": False,
        "status": "OK_3SEED_DIAGNOSTIC",
        "interval_basis": interval_basis,
        "seeds": seeds,
        "per_seed_delta_phi": {str(s): float(dv) for s, dv in zip(seeds, d_vals)},
        "per_seed_interval_L": {str(s): float(lv) for s, lv in zip(seeds, l_vals)},
        "per_seed_interval_U": {str(s): float(uv) for s, uv in zip(seeds, u_vals)},
        "mean_delta_phi": round(mean_d, 6),
        "mean_abs_delta_phi": round(mean_abs_d, 6),
        "mean_worst_abs_delta_phi": round(mean_worst_abs_d, 6),
        "median_delta_phi_reference_only": round(med_d, 6),
        "mean_L": round(mean_l, 6),
        "mean_U": round(mean_u, 6),
        "memo_v32_detailed_interval_class": detailed,
        "memo_v32_summary_abs_class": summary_interval,
        "memo_v32_summary_point_only_class": summary_point_only,
        "formulas_agree": (detailed == summary_interval),
    }


# ---------------------------------------------------------------------------
# A-03 / R2-06: Actual integer-grid 3-point Richardson helper (strict p > 0.5 & CB20 [0.94, 1.00])
# ---------------------------------------------------------------------------

def compute_richardson_3pt(grids: tuple[int, int, int], q_vals: tuple[float, float, float]) -> dict[str, Any]:
    """Solve 3-point Richardson extrapolation on actual integer grids (h = 1/grid) (A-03, R2-06).

    Returns auxiliary extrapolated limit ONLY when:
      - grids strictly increase (g0 < g1 < g2 -> h0 > h1 > h2 > 0),
      - increments dq1 = q1 - q0 and dq2 = q2 - q1 are nonzero with identical sign (monotone),
      - observed convergence ratio r = (q0 - q1)/(q1 - q2) admits a STRICTLY stable order p > 0.5
        (exact p = 0.5 and sub-0.5 return status='N/A_ORDER_LE_0P5', p_obs=None, q_extrap=None).
    CB20 band check evaluates BOTH lower (0.94) and upper (1.00) bounds!
    """
    g0, g1, g2 = int(grids[0]), int(grids[1]), int(grids[2])
    q0, q1, q2 = float(q_vals[0]), float(q_vals[1]), float(q_vals[2])
    if not (g0 > 0 and g0 < g1 < g2):
        raise ValueError(f"Expected strictly increasing positive grids, got {grids}")
    if not all(math.isfinite(q) for q in (q0, q1, q2)):
        return {"status": "N/A_NONFINITE", "p_obs": None, "q_extrap": None, "extrap_error_at_finest": None}
    h0, h1, h2 = 1.0 / g0, 1.0 / g1, 1.0 / g2
    dq1 = q1 - q0
    dq2 = q2 - q1
    base = {
        "grids": [g0, g1, g2],
        "h": [h0, h1, h2],
        "q": [q0, q1, q2],
        "dq_01": dq1,
        "dq_12": dq2,
        "monotone": (dq1 * dq2 > 0.0),
        "ladder_scope": "DEVELOPMENT_3PT_SCREENING_NOT_FORMAL_12_16_24_LADDER",
    }
    if abs(dq1) <= 1e-12 or abs(dq2) <= 1e-12 or (dq1 * dq2 <= 0.0):
        return {**base, "status": "N/A_NONMONOTONE_OR_ZERO_DIFF", "p_obs": None, "q_extrap": None, "extrap_error_at_finest": None}

    ratio_obs = dq1 / dq2  # > 0

    def _f(p: float) -> float:
        return ((h0 ** p - h1 ** p) / (h1 ** p - h2 ** p)) - ratio_obs

    lo_p, hi_p = 0.5, 10.0
    f_lo, f_hi = _f(lo_p), _f(hi_p)
    # R2-06: Strict p > 0.5! Reject p <= 0.5 including exact p == 0.5 (f_lo >= -1e-9).
    if f_lo >= -1e-9:
        return {**base, "status": "N/A_ORDER_LE_0P5", "ratio_obs": round(ratio_obs, 6), "p_obs": None, "q_extrap": None, "extrap_error_at_finest": None}
    if f_hi < 0.0:
        return {**base, "status": "N/A_ORDER_GT_10_UNSTABLE", "ratio_obs": round(ratio_obs, 6), "p_obs": None, "q_extrap": None, "extrap_error_at_finest": None}
    for _ in range(80):
        mid = 0.5 * (lo_p + hi_p)
        if _f(mid) <= 0.0:
            lo_p = mid
        else:
            hi_p = mid
    p_obs = 0.5 * (lo_p + hi_p)
    if p_obs <= 0.5 + 1e-6:
        return {**base, "status": "N/A_ORDER_LE_0P5", "ratio_obs": round(ratio_obs, 6), "p_obs": None, "q_extrap": None, "extrap_error_at_finest": None}

    c_est = (q2 - q1) / (h2 ** p_obs - h1 ** p_obs)
    q_extrap = q2 - c_est * (h2 ** p_obs)
    err_finest = q_extrap - q2

    # R2-06: Closed CB20 band [0.94, 1.00] with numerical tolerance 1e-9 around endpoints
    # so exact mathematical limit q_extrap == 1.0 (e.g. 1 + 2e-16 from bisection) stays IN_CB20,
    # while true upper exceedance (> 1.0 + 1e-9) is still flagged.
    cb20_eps = 1e-9
    q2_gt_1 = q2 > 1.0 + cb20_eps
    ex_gt_1 = q_extrap > 1.0 + cb20_eps
    q2_lt_094 = q2 < 0.94 - cb20_eps
    ex_lt_094 = q_extrap < 0.94 - cb20_eps
    if q2_gt_1 or ex_gt_1:
        if q2_lt_094 or ex_lt_094:
            cb20_status = "INDETERMINATE_CROSSES_0P94_AND_EXCEEDS_1P00"
        elif (not q2_gt_1) and ex_gt_1:
            cb20_status = "EXTRAP_EXCEEDS_1P00_UPPER_BOUND"
        else:
            cb20_status = "EXCEEDS_1P00_UPPER_BOUND"
    elif (q2_lt_094 and not ex_lt_094) or (ex_lt_094 and not q2_lt_094):
        cb20_status = "INDETERMINATE_CROSSES_0P94"
    elif (not q2_lt_094) and (not ex_lt_094):
        cb20_status = "IN_CB20_0P94_1P00_BOTH"
    else:
        cb20_status = "BELOW_0P94_BOTH"

    return {
        **base,
        "status": "OK_AUXILIARY_EXTRAPOLATION",
        "ratio_obs": round(ratio_obs, 6),
        "p_obs": round(p_obs, 6),
        "q_extrap": round(q_extrap, 6),
        "extrap_error_at_finest": round(err_finest, 6),
        "cb20_0p94_1p00_band_check": cb20_status,
    }


# ---------------------------------------------------------------------------
# X-01 / R2-02 / R2-03 / R2-05: Per-arm verification, staging, preservation, resume
# ---------------------------------------------------------------------------

def _classify_arm_outcome(res: dict[str, Any], *, max_steps_override: int | None = None) -> tuple[bool, str]:
    """Strictly separate file_complete from target_reached and short override runs (X-01, R2-02)."""
    status = res.get("status")
    hit_cap = bool(res.get("hit_cap", False))
    phi_m = res.get("phi_m_at_target")
    phi_valid = _is_real_number(phi_m)
    if max_steps_override is not None and status == "COMPLETE":
        return False, "SHORT_OVERRIDE_COMPLETE"
    if status == "COMPLETE" and (not hit_cap) and phi_valid:
        return True, "TARGET_REACHED"
    if status == "COMPLETE" and hit_cap:
        return False, "HIT_PRESSURE_CAP"
    if status == "COMPLETE" and (not phi_valid):
        return False, "COMPLETE_TARGET_UNREACHED"
    return False, str(status or "INCOMPLETE")


def _verify_result_vs_trace_stop(
    res: dict[str, Any],
    readouts: dict[str, Any],
    *,
    do_unload: bool,
    natural_max_load_steps: int,
    natural_unload_steps: int = 0,
    max_steps_override: int | None,
) -> bool:
    """R2-02: Verify result.json stop outcome, target Phi, and natural full-stroke length match pinned driver."""
    steps_done = res.get("steps_done")
    if not _is_strict_int(steps_done) or steps_done <= 0:
        return False
    if do_unload:
        if readouts["n_load_steps"] + readouts["n_unload_steps"] != steps_done:
            return False
    else:
        if readouts["n_unload_steps"] != 0 or readouts["n_load_steps"] != steps_done:
            return False

    replay = readouts["driver_stop_replay"]
    stop_kind = replay["stop_kind"]
    stop_step = replay["stop_load_step"]
    hit_cap = res.get("hit_cap")
    if not isinstance(hit_cap, bool):
        return False
    phi_m_res = res.get("phi_m_at_target")
    phi_d_res = res.get("phi_d_at_target")

    # When max_steps_override is used, driver skips check_3b_load_stop & runs exact override steps (load-only)
    if max_steps_override is not None:
        return (
            (hit_cap is False)
            and (phi_m_res is None)
            and (phi_d_res is None)
            and (readouts["n_unload_steps"] == 0)
            and (readouts["n_load_steps"] == int(max_steps_override))
        )

    if stop_kind == "CAP":
        if not (hit_cap is True and phi_m_res is None and phi_d_res is None):
            return False
        if readouts["n_load_steps"] != stop_step or stop_step > int(natural_max_load_steps):
            return False
        if do_unload and readouts["n_unload_steps"] != int(natural_unload_steps):
            return False
        return True

    if stop_kind == "TARGET":
        if hit_cap is not False:
            return False
        if not (_is_real_number(phi_m_res) and _is_real_number(phi_d_res)):
            return False
        if not math.isclose(float(phi_m_res), float(replay["phi_m_at_stop"]), rel_tol=1e-12, abs_tol=1e-12):
            return False
        if not math.isclose(float(phi_d_res), float(replay["phi_d_at_stop"]), rel_tol=1e-12, abs_tol=1e-12):
            return False
        if readouts["n_load_steps"] != stop_step or stop_step > int(natural_max_load_steps):
            return False
        if do_unload and readouts["n_unload_steps"] != int(natural_unload_steps):
            return False
        return True

    # R2-02: Neither CAP nor TARGET reached in a production RUN -> driver ONLY finishes COMPLETE at exact natural_max_load_steps!
    return (
        (hit_cap is False)
        and (phi_m_res is None)
        and (phi_d_res is None)
        and (readouts["n_unload_steps"] == 0)
        and (readouts["n_load_steps"] == int(natural_max_load_steps))
    )


def _try_load_verified_arm(
    arm_dir: Path,
    contract: dict[str, Any],
    *,
    expected_max_steps_override: int | None = None,
) -> dict[str, Any] | None:
    """Verify arm dir against spec_sha256, file hashes, packing/grid/dt/limit_s, trace & driver stop (X-01, R2-02, R2-03)."""
    res_p = arm_dir / "result.json"
    rcpt_p = arm_dir / "receipt.json"
    trace_p = arm_dir / "trace.csv"
    meta_p = arm_dir / "arm_meta.json"
    if not (res_p.is_file() and rcpt_p.is_file() and trace_p.is_file() and meta_p.is_file()):
        return None
    try:
        res_bytes = res_p.read_bytes()
        rcpt_bytes = rcpt_p.read_bytes()
        trace_bytes = trace_p.read_bytes()
        res = json.loads(res_bytes.decode("utf-8"))
        rcpt = json.loads(rcpt_bytes.decode("utf-8"))
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        if not (isinstance(res, dict) and isinstance(rcpt, dict) and isinstance(meta, dict)):
            return None

        t_sha = hashlib.sha256(trace_bytes).hexdigest()
        r_sha = hashlib.sha256(res_bytes).hexdigest()
        rc_sha = hashlib.sha256(rcpt_bytes).hexdigest()

        # Check core flags, completion status, spec_sha256, limit_s, and artifact hashes
        if not (
            res.get("label") == LABEL
            and res.get("registration") == "planA_step2_3b"
            and res.get("schedule_kind") == "RUN"
            and res.get("slim_3b_n64") is True
            and res.get("full_memo32_stage3_complete") is False
            and res.get("status") == "COMPLETE"
            and res.get("physics_result") is False
            and res.get("stage3_go") is False
            and res.get("three_dimensional_go") is False
            and res.get("sources") == contract["pinned_sources"]
            and res.get("trace_sha256") == t_sha
            and rcpt.get("trace_sha256") == t_sha
            and rcpt.get("result_sha256") == r_sha
            and meta.get("label") == LABEL
            and meta.get("study_scope") == STUDY_SCOPE
            and meta.get("registration") == REGISTRATION
            and meta.get("physics_result") is False
            and meta.get("stage3_go") is False
            and meta.get("three_dimensional_go") is False
            and meta.get("arm_id") == contract["arm_id"]
            and meta.get("spec_sha256") == contract["spec_sha256"]
            and meta.get("trace_sha256") == t_sha
            and meta.get("result_sha256") == r_sha
            and meta.get("receipt_sha256") == rc_sha
            and meta.get("file_complete") is True
            and _is_real_number(meta.get("limit_s"))
            and math.isclose(float(meta["limit_s"]), contract["limit_s"], rel_tol=0.0, abs_tol=1e-12)
            and meta.get("max_steps_override") == expected_max_steps_override
            and not isinstance(meta.get("max_steps_override"), bool)
        ):
            return None

        # R2-03: If optional budget/cap keys are injected into result.json, reject any contradiction vs contract!
        if "limit_s" in res:
            if not (_is_real_number(res["limit_s"]) and math.isclose(float(res["limit_s"]), contract["limit_s"], rel_tol=0.0, abs_tol=1e-12)):
                return None
        if "p_cap_over_E" in res:
            if not (_is_real_number(res["p_cap_over_E"]) and math.isclose(float(res["p_cap_over_E"]), contract["p_cap_over_E"], rel_tol=0.0, abs_tol=1e-12)):
                return None

        # Verify ALL run & initial physics parameters in driver result.json match contract (R2-03)
        if not (
            res.get("contact") == contract["contact"]
            and _is_strict_int(res.get("cells_min_d")) and res.get("cells_min_d") == contract["cells_min_d"]
            and _is_strict_int(res.get("seed")) and res.get("seed") == contract["seed"]
            and _is_strict_int(res.get("n_disks")) and res.get("n_disks") == contract["n_disks"]
            and _is_strict_int(res.get("grid")) and res.get("grid") == contract["grid"]
            and _is_strict_int(res.get("n_se_disks")) and res.get("n_se_disks") == contract["n_se_disks"]
            and _is_strict_int(res.get("n_am_disks")) and res.get("n_am_disks") == contract["n_am_disks"]
            and res.get("pack_sha256") == contract["pack_sha256"]
            and res.get("do_unload") is contract["do_unload"]
            and _is_real_number(res.get("kappa_target")) and math.isclose(float(res["kappa_target"]), contract["kappa_target"], abs_tol=1e-12)
            and _is_real_number(res.get("kappa_actual")) and math.isclose(float(res["kappa_actual"]), contract["kappa_actual"], rel_tol=1e-12, abs_tol=1e-12)
            and _is_real_number(res.get("phi0")) and math.isclose(float(res["phi0"]), contract["phi0"], rel_tol=1e-12, abs_tol=1e-12)
            and _is_real_number(res.get("mu")) and math.isclose(float(res["mu"]), contract["mu"], abs_tol=1e-12)
            and _is_real_number(res.get("p_target_over_E")) and math.isclose(float(res["p_target_over_E"]), contract["p_target_over_E"], abs_tol=1e-12)
            and _is_real_number(res.get("dt")) and math.isclose(float(res["dt"]), contract["dt"], rel_tol=1e-12, abs_tol=1e-15)
            and _is_real_number(res.get("v_wall")) and math.isclose(float(res["v_wall"]), contract["v_wall"], rel_tol=1e-12, abs_tol=1e-15)
        ):
            return None

        steps_done = res.get("steps_done")
        if not _is_strict_int(steps_done) or steps_done <= 0:
            return None
        if rcpt.get("rows") != steps_done + 1:
            return None

        # Independently verify trace columns, contiguity, finiteness, dt, and exact driver stop (R2-02, R2-03, R2-07)
        readouts = compute_trace_readouts(
            trace_bytes,
            p_target_over_E=contract["p_target_over_E"],
            aux_p_over_E=contract["aux_p_over_E"],
            p_cap_over_E=contract["p_cap_over_E"],
            window_time=contract["fixed_window_time"],
            expected_dt=contract["dt"],
        )
        if readouts["n_rows"] != steps_done + 1 or readouts["nonfinite_trace_entries"] != 0:
            return None

        if not _verify_result_vs_trace_stop(
            res,
            readouts,
            do_unload=contract["do_unload"],
            natural_max_load_steps=contract["natural_max_load_steps"],
            natural_unload_steps=contract["natural_unload_steps"],
            max_steps_override=expected_max_steps_override,
        ):
            return None

        target_reached, disp = _classify_arm_outcome(res, max_steps_override=expected_max_steps_override)
        if meta.get("target_reached") is not target_reached or meta.get("outcome_disposition") != disp:
            return None

        u4_status = "NOT_MEASURED_LOAD_ONLY" if not contract["do_unload"] else ("PASS" if res.get("u4_pass") else "FAIL")
        return {
            "arm_id": contract["arm_id"],
            "spec_sha256": contract["spec_sha256"],
            "file_complete": True,
            "target_reached": target_reached,
            "outcome_disposition": disp,
            "u4_status": u4_status,
            "u4_driver_raw_history": res.get("u4_pass"),
            "driver_result": res,
            "readouts": readouts,
            "hashes": {
                "trace_sha256": t_sha,
                "result_sha256": r_sha,
                "receipt_sha256": rc_sha,
            },
            "max_rss_mb": meta.get("max_rss_mb"),
        }
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _staging_owner_pid(path: Path) -> int | None:
    m = _STAGING_PID_RE.search(path.name)
    if m is None:
        return None
    return int(m.group(1))


_TENTATIVE_COMPLETE_DISPOSITIONS = frozenset(
    {"TARGET_REACHED", "HIT_PRESSURE_CAP", "COMPLETE_TARGET_UNREACHED", "SHORT_OVERRIDE_COMPLETE", "COMPLETE"}
)


def _infer_staging_status(stage_dir: Path) -> str:
    for fn, key in (("arm_meta.json", "outcome_disposition"), ("result.json", "status")):
        p = stage_dir / fn
        if p.is_file():
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(d, dict) and isinstance(d.get(key), str) and d[key]:
                    val = str(d[key])
                    # Never reuse a tentative COMPLETE/TARGET_REACHED disposition on an unverified staging dir!
                    if val in _TENTATIVE_COMPLETE_DISPOSITIONS:
                        return "INTERRUPTED_UNVERIFIED"
                    return val
            except (OSError, ValueError, TypeError):
                pass
    return "INTERRUPTED_STAGING"


def _preserve_incomplete_staging(
    stage_dir: Path,
    out_root: Path,
    name: str,
    status: str,
    *,
    reason: str | None = None,
) -> Path:
    """Preserve non-COMPLETE / interrupted / failed-verification staging artifacts under _incomplete/ (R2-05).

    Leaves raw trace.csv, result.json, receipt.json untouched; guarantees arm_meta.json records file_complete=false
    and never leaves a conflicting COMPLETE/TARGET_REACHED disposition alongside file_complete=false.
    """
    eff_status = "INTERRUPTED_UNVERIFIED" if str(status or "") in _TENTATIVE_COMPLETE_DISPOSITIONS else str(status or "INCOMPLETE")
    meta_p = stage_dir / "arm_meta.json"
    need_meta_fix = False
    meta_obj: dict[str, Any] = {}
    if meta_p.is_file():
        try:
            loaded = json.loads(meta_p.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                meta_obj = loaded
                if (
                    meta_obj.get("file_complete") is not False
                    or meta_obj.get("outcome_disposition") in _TENTATIVE_COMPLETE_DISPOSITIONS
                    or reason is not None
                ):
                    need_meta_fix = True
            else:
                need_meta_fix = True
        except (OSError, ValueError, TypeError):
            need_meta_fix = True
    else:
        need_meta_fix = True

    if need_meta_fix:
        meta_obj.setdefault("label", LABEL)
        meta_obj.setdefault("study_scope", STUDY_SCOPE)
        meta_obj.setdefault("registration", REGISTRATION)
        meta_obj.setdefault("physics_result", False)
        meta_obj.setdefault("stage3_go", False)
        meta_obj.setdefault("three_dimensional_go", False)
        meta_obj.setdefault("arm_id", name)
        orig_disp = meta_obj.get("outcome_disposition")
        if orig_disp in _TENTATIVE_COMPLETE_DISPOSITIONS:
            meta_obj["tentative_outcome_disposition"] = orig_disp
            meta_obj["outcome_disposition"] = eff_status
        elif not orig_disp:
            meta_obj["outcome_disposition"] = eff_status
        meta_obj["file_complete"] = False
        meta_obj["target_reached"] = False
        if reason is not None:
            meta_obj["preservation_reason"] = str(reason)
        meta_obj["preserved_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        _atomic_write_json(meta_p, meta_obj)

    inc_root = Path(out_root) / "_incomplete"
    inc_root.mkdir(parents=True, exist_ok=True)
    safe_status = re.sub(r"[^A-Za-z0-9_.-]+", "_", eff_status)
    dst = inc_root / f"{name}.{safe_status}.{os.getpid()}.{time.time_ns()}"
    os.rename(stage_dir, dst)
    return dst


def _recover_interrupted_publish(out: Path, contract: dict[str, Any]) -> None:
    """Recover from crash BEFORE or BETWEEN publish renames while preserving interrupted raw artifacts (X-01, R2-05)."""
    parent = out.parent
    if not parent.is_dir():
        return
    staging_dirs = sorted(
        (p for p in parent.iterdir() if p.is_dir() and p.name.startswith(f".{out.name}.staging.")),
        key=lambda p: p.stat().st_mtime_ns,
        reverse=True,
    )
    stale_dirs = sorted(
        (p for p in parent.iterdir() if p.is_dir() and p.name.startswith(f".{out.name}.stale.")),
        key=lambda p: p.stat().st_mtime_ns,
        reverse=True,
    )
    # R2-05: Refuse to touch or delete any staging/stale dir owned by another LIVE process!
    for d in staging_dirs + stale_dirs:
        owner_pid = _staging_owner_pid(d)
        if owner_pid is not None and owner_pid != os.getpid() and _is_pid_alive(owner_pid):
            raise RuntimeError(
                f"Concurrent active writer (pid={owner_pid}) owns staging directory {d}; refusing recovery/cleanup"
            )

    out_valid = out.exists() and (_try_load_verified_arm(out, contract) is not None)
    if not out_valid:
        for cand in staging_dirs + stale_dirs:
            if _try_load_verified_arm(cand, contract) is not None:
                _publish_staged_dir(cand, out)
                out_valid = True
                break

    # R2-05: Preserve ANY readable non-empty staging dir (e.g. interrupted TIME_LIMIT / pre-archive crash) under _incomplete/!
    for orphan in staging_dirs:
        if not orphan.exists():
            continue
        if any(orphan.iterdir()):
            st_lbl = _infer_staging_status(orphan)
            _preserve_incomplete_staging(orphan, parent, out.name, st_lbl, reason=None)
        else:
            shutil.rmtree(orphan, ignore_errors=True)

    for orphan in stale_dirs:
        if not orphan.exists():
            continue
        if out_valid or not any(orphan.iterdir()):
            shutil.rmtree(orphan, ignore_errors=True)
        else:
            st_lbl = _infer_staging_status(orphan)
            _preserve_incomplete_staging(orphan, parent, out.name, f"STALE_{st_lbl}", reason="recovered_stale_dir")


def run_one_arm_staged(
    contract: dict[str, Any],
    out_root: Path,
    *,
    engine: Any = None,
    max_steps_override: int | None = None,
) -> tuple[str, dict[str, Any]]:
    """Run or safely reuse one Step A-2C arm via single-writer lock -> staging -> self-verify -> atomic publish (X-01, R2-05)."""
    name = contract["arm_id"]
    out_root = Path(out_root)
    out = out_root / name
    out.parent.mkdir(parents=True, exist_ok=True)

    with _ExclusiveFileLock(out_root / f".{name}.lock", owner_label=name):
        _recover_interrupted_publish(out, contract)
        if max_steps_override is None:
            verified = _try_load_verified_arm(out, contract)
            if verified is not None:
                dr = verified["driver_result"]
                print(
                    f"[SKIP-CKPT] {name}: disp={verified['outcome_disposition']} "
                    f"phi_m={dr.get('phi_m_at_target')} phi_d={dr.get('phi_d_at_target')}",
                    flush=True,
                )
                return name, verified
        else:
            # Never allow a short-override diagnostic call to overwrite an already-verified production arm!
            if _try_load_verified_arm(out, contract, expected_max_steps_override=None) is not None:
                raise RuntimeError(
                    f"Refusing to overwrite verified production arm {out} with max_steps_override={max_steps_override}"
                )

        stage_dir = out.parent / f".{out.name}.staging.{os.getpid()}.{time.time_ns()}"
        stage_dir.parent.mkdir(parents=True, exist_ok=True)
        preserved_incomplete: Path | None = None
        try:
            eng = engine if engine is not None else s2.load_engine(ROOT)
            r = s2.run_3b_arm(
                eng,
                kappa_target=contract["kappa_target"],
                contact=contract["contact"],
                mu=contract["mu"],
                cells_min_d=contract["cells_min_d"],
                n_disks=contract["n_disks"],
                seed=contract["seed"],
                out=stage_dir,
                do_unload=contract["do_unload"],
                kind="RUN",
                limit_s=contract["limit_s"],
                max_steps_override=max_steps_override,
            )
            trace_bytes = (stage_dir / "trace.csv").read_bytes()
            res_bytes = (stage_dir / "result.json").read_bytes()
            rcpt_bytes = (stage_dir / "receipt.json").read_bytes()
            readouts = compute_trace_readouts(
                trace_bytes,
                p_target_over_E=contract["p_target_over_E"],
                aux_p_over_E=contract["aux_p_over_E"],
                p_cap_over_E=contract["p_cap_over_E"],
                window_time=contract["fixed_window_time"],
                expected_dt=contract["dt"],
            )
            target_reached, disp = _classify_arm_outcome(r, max_steps_override=max_steps_override)
            is_complete = (r.get("status") == "COMPLETE") and (readouts["nonfinite_trace_entries"] == 0)
            arm_meta = {
                "label": LABEL,
                "study_scope": STUDY_SCOPE,
                "physics_result": False,
                "slim_3b_n64": True,
                "full_memo32_stage3_complete": False,
                "stage3_go": False,
                "three_dimensional_go": False,
                "registration": REGISTRATION,
                "arm_id": name,
                "spec_sha256": contract["spec_sha256"],
                "limit_s": contract["limit_s"],
                "max_steps_override": max_steps_override,
                "file_complete": is_complete,
                "target_reached": target_reached,
                "outcome_disposition": disp,
                "u4_status": "NOT_MEASURED_LOAD_ONLY" if not contract["do_unload"] else ("PASS" if r.get("u4_pass") else "FAIL"),
                "u4_driver_raw_history": r.get("u4_pass"),
                "h_sep_status": "NOT_MEASURED_LOAD_ONLY" if not contract["do_unload"] else "MEASURED",
                "springback_status": "NOT_MEASURED_LOAD_ONLY" if not contract["do_unload"] else "MEASURED",
                "trace_sha256": hashlib.sha256(trace_bytes).hexdigest(),
                "result_sha256": hashlib.sha256(res_bytes).hexdigest(),
                "receipt_sha256": hashlib.sha256(rcpt_bytes).hexdigest(),
                "readouts": readouts,
                "max_rss_mb": _max_rss_mb(),
                "env": _env_snapshot(),
                "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            }
            _atomic_write_json(stage_dir / "arm_meta.json", arm_meta)

            # R2-05: Preserve TIME_LIMIT / non-COMPLETE artifacts intact under _incomplete/!
            if r.get("status") != "COMPLETE":
                preserved_incomplete = _preserve_incomplete_staging(stage_dir, out_root, name, str(r.get("status")))
                raise RuntimeError(
                    f"Arm {name} ended with non-COMPLETE status={r.get('status')}; "
                    f"raw artifacts preserved at {preserved_incomplete}"
                )

            verified_staged = _try_load_verified_arm(
                stage_dir, contract, expected_max_steps_override=max_steps_override
            )
            if verified_staged is None:
                preserved_incomplete = _preserve_incomplete_staging(
                    stage_dir, out_root, name, "VERIFY_FAILED", reason="self_verification_failed"
                )
                raise RuntimeError(
                    f"Staged output failed self-verification for {name} (status={r.get('status')}); "
                    f"preserved at {preserved_incomplete}"
                )
            _publish_staged_dir(stage_dir, out)
            print(
                f"[DONE] {name}: disp={disp} steps={r['steps_done']} "
                f"phi_m={r['phi_m_at_target']} phi_d={r['phi_d_at_target']} "
                f"fixed010={readouts['fixed_window_target']['status']} wall={r['elapsed_s']:.1f}s",
                flush=True,
            )
            return name, verified_staged
        except Exception as exc:
            if preserved_incomplete is None and stage_dir.exists():
                if any(stage_dir.iterdir()):
                    preserved_incomplete = _preserve_incomplete_staging(
                        stage_dir, out_root, name, "EXCEPTION", reason=f"{type(exc).__name__}: {exc}"
                    )
                else:
                    shutil.rmtree(stage_dir, ignore_errors=True)
            raise


def _worker_entry(args_tuple: tuple[dict[str, Any], str]) -> tuple[str, dict[str, Any]]:
    contract, out_root_str = args_tuple
    return run_one_arm_staged(contract, Path(out_root_str))


# ---------------------------------------------------------------------------
# R2-04: Strict finite 100-step crosscheck gate
# ---------------------------------------------------------------------------

def run_crosscheck_100(eng: Any, out_root: Path) -> dict[str, Any]:
    """Run mandatory 100-step cross-machine parity gate via atomic staging (strictly finite checks, R2-04)."""
    out_root = Path(out_root)
    xc_dir = out_root / "_crosscheck_K02_F00_100"
    stage_dir = out_root / f"._crosscheck_K02_F00_100.staging.{os.getpid()}.{time.time_ns()}"
    stage_dir.parent.mkdir(parents=True, exist_ok=True)
    try:
        s2.run_3b_arm(
            eng,
            kappa_target=0.20,
            contact="F",
            mu=0.0,
            cells_min_d=12,
            n_disks=64,
            seed=101,
            out=stage_dir,
            do_unload=False,
            kind="CROSSCHECK_100",
            max_steps_override=100,
        )
        with (stage_dir / "trace.csv").open("r", encoding="ascii", newline="") as f:
            rows = list(csv.DictReader(f))
        if len(rows) != 101:
            raise RuntimeError(f"Crosscheck expected 101 rows (steps 0..100), got {len(rows)}")
        for idx_r, row in enumerate(rows):
            if int(row["step"]) != idx_r:
                raise RuntimeError(f"Crosscheck non-contiguous step at row {idx_r}: got {row['step']}")
        last = rows[-1]
        vals = {
            "phi_m": float(last["phi_m"]),
            "phi_d": float(last["phi_d"]),
            "p_bot_over_E": float(last["p_bot_over_E"]),
            "o10_nonaff_over_d0": float(last["o10_nonaff_over_d0"]),
        }
        # R2-04: Explicit finiteness check on EVERY value and EVERY diff (NEVER max() over NaN!)
        nonfinite_keys = [k for k, v in vals.items() if not math.isfinite(v)]
        diffs = {
            "d_phi_m": abs(vals["phi_m"] - REF_S100["phi_m"]),
            "d_phi_d": abs(vals["phi_d"] - REF_S100["phi_d"]),
            "d_p_bot_over_E": abs(vals["p_bot_over_E"] - REF_S100["p_bot_over_E"]),
            "d_o10": abs(vals["o10_nonaff_over_d0"] - REF_S100["o10_nonaff_over_d0"]),
        }
        ok = (
            len(nonfinite_keys) == 0
            and all(math.isfinite(d) and (d <= 1e-12) for d in diffs.values())
        )
        print(f"[CROSSCHECK_100] ok={ok} diffs={diffs}", flush=True)
        if not ok:
            raise RuntimeError(
                f"Cross-machine 100-step parity failed (nonfinite={nonfinite_keys}, diffs={diffs})"
            )
        _publish_staged_dir(stage_dir, xc_dir)
        return {"crosscheck_ok": True, "diffs": diffs}
    except Exception:
        shutil.rmtree(stage_dir, ignore_errors=True)
        raise


# ---------------------------------------------------------------------------
# R2-01: Verified archived baseline loader & full K02/K10 summary analysis
# ---------------------------------------------------------------------------

def _canonical_arm_key(kappa_target: float, contact: str, mu: float, cells: int, seed: int) -> str:
    """Strictly map ONLY exact registered Step A-2C/baseline parameters to canonical arm keys (R2-01)."""
    if not (_is_real_number(kappa_target) and _is_real_number(mu)):
        raise ValueError(f"Non-finite kappa_target={kappa_target!r} or mu={mu!r}")
    if not (_is_strict_int(cells) and _is_strict_int(seed)):
        raise ValueError(f"Non-integer cells={cells!r} or seed={seed!r}")
    kf = float(kappa_target)
    mf = float(mu)
    c_str = str(contact)
    ci = int(cells)
    si = int(seed)
    if si not in REQUIRED_SEEDS:
        raise ValueError(f"Unregistered seed={si} (expected {REQUIRED_SEEDS})")
    if math.isclose(kf, 0.20, rel_tol=0.0, abs_tol=1e-12):
        k_tag = "K02"
        if ci not in (12, 16):
            raise ValueError(f"Unregistered K02 cells_min_d={ci}")
        if c_str not in ("A", "F"):
            raise ValueError(f"Unregistered K02 contact={c_str!r}")
        if math.isclose(mf, 0.0, rel_tol=0.0, abs_tol=1e-12):
            c_tag = f"{c_str}00"
        elif math.isclose(mf, 0.5, rel_tol=0.0, abs_tol=1e-12):
            c_tag = f"{c_str}05"
        else:
            raise ValueError(f"Unregistered K02 mu={mf} (only 0.0 or 0.5 allowed)")
    elif math.isclose(kf, 1.00, rel_tol=0.0, abs_tol=1e-12):
        k_tag = "K10"
        if ci not in (12, 16, 20):
            raise ValueError(f"Unregistered K10 cells_min_d={ci}")
        if c_str == "S":
            if not math.isclose(mf, 0.5, rel_tol=0.0, abs_tol=1e-12):
                raise ValueError(f"Unregistered K10 S mu={mf} (only 0.5 allowed)")
            c_tag = "S"
        elif c_str == "F":
            if math.isclose(mf, 0.0, rel_tol=0.0, abs_tol=1e-12):
                c_tag = "F00"
            elif math.isclose(mf, 0.5, rel_tol=0.0, abs_tol=1e-12):
                c_tag = "F05"
            else:
                raise ValueError(f"Unregistered K10 F mu={mf} (only 0.0 or 0.5 allowed)")
        else:
            raise ValueError(f"Unregistered K10 contact={c_str!r}")
    else:
        raise ValueError(f"Unregistered kappa_target={kf} (only 0.20 or 1.00 allowed)")
    return f"{k_tag}_{c_tag}_g{ci}_s{si}"


def _verify_archived_3b_arm_bytes(
    *,
    arm_label: str,
    res_bytes: bytes,
    rcpt_bytes: bytes,
    trace_bytes: bytes,
    source_desc: str,
    root: Path = ROOT,
    expected_sources: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    """Independently verify one archived Step A-2 / rem6 / Step A-2B 3b arm from bytes (R2-01, R2-02, R2-03)."""
    res = json.loads(res_bytes.decode("utf-8"))
    rcpt = json.loads(rcpt_bytes.decode("utf-8"))
    if not (isinstance(res, dict) and isinstance(rcpt, dict)):
        return None
    if res.get("registration") != "planA_step2_3b":
        return None
    if res.get("schedule_kind") != "RUN" or arm_label.startswith("_"):
        return None
    if res.get("label") != LABEL:
        return None
    if ("physics_result" in res) and (res.get("physics_result") is not False):
        return None
    if res.get("full_memo32_stage3_complete") is not False:
        return None
    if res.get("stage3_go") is not False or res.get("three_dimensional_go") is not False:
        return None
    if res.get("status") != "COMPLETE":
        return None

    t_sha = hashlib.sha256(trace_bytes).hexdigest()
    r_sha = hashlib.sha256(res_bytes).hexdigest()
    rc_sha = hashlib.sha256(rcpt_bytes).hexdigest()
    if res.get("trace_sha256") != t_sha or rcpt.get("trace_sha256") != t_sha or rcpt.get("result_sha256") != r_sha:
        return None

    # R2-01: Verify exact registered condition BEFORE accepting; ignore non-registered exploratory arms (never alias mu=0.25 -> 0.5!)
    if not (
        _is_real_number(res.get("kappa_target"))
        and isinstance(res.get("contact"), str)
        and _is_real_number(res.get("mu"))
        and _is_strict_int(res.get("cells_min_d"))
        and _is_strict_int(res.get("seed"))
        and _is_strict_int(res.get("n_disks"))
    ):
        return None
    kappa = float(res["kappa_target"])
    contact = str(res["contact"])
    mu = float(res["mu"])
    cells = int(res["cells_min_d"])
    seed = int(res["seed"])
    n_disks = int(res["n_disks"])
    do_unload = res.get("do_unload", False)
    if not isinstance(do_unload, bool) or n_disks != 64:
        return None
    try:
        canon_key = _canonical_arm_key(kappa, contact, mu, cells, seed)
    except ValueError:
        return None

    # R2-01: Verify pinned 7 sources match identically!
    exp_src = expected_sources if expected_sources is not None else s2.load_engine(root).source_record()
    if res.get("sources") != exp_src:
        raise RuntimeError(f"Baseline arm {arm_label} failed pinned 7-source verification")

    p_target = 0.25 if kappa >= 0.99 else 0.40
    aux_p = 0.24 if kappa >= 0.99 else 0.38
    phys = expected_arm_physics_params(kappa, cells, seed, n_disks=n_disks, root=root)
    if not (
        res.get("pack_sha256") == phys["pack_sha256"]
        and _is_strict_int(res.get("grid")) and res.get("grid") == phys["grid"]
        and _is_strict_int(res.get("n_se_disks")) and res.get("n_se_disks") == phys["n_se_disks"]
        and _is_strict_int(res.get("n_am_disks")) and res.get("n_am_disks") == phys["n_am_disks"]
        and _is_real_number(res.get("kappa_actual")) and math.isclose(float(res["kappa_actual"]), phys["kappa_actual"], rel_tol=1e-12, abs_tol=1e-12)
        and _is_real_number(res.get("phi0")) and math.isclose(float(res["phi0"]), phys["phi0"], rel_tol=1e-12, abs_tol=1e-12)
        and _is_real_number(res.get("p_target_over_E")) and math.isclose(float(res["p_target_over_E"]), p_target, abs_tol=1e-12)
        and _is_real_number(res.get("dt")) and math.isclose(float(res["dt"]), phys["dt"], rel_tol=1e-12, abs_tol=1e-15)
        and _is_real_number(res.get("v_wall")) and math.isclose(float(res["v_wall"]), phys["v_wall"], rel_tol=1e-12, abs_tol=1e-15)
    ):
        raise RuntimeError(f"Baseline arm {arm_label} failed physics param verification vs pinned generator")
    if "p_cap_over_E" in res:
        if not (_is_real_number(res["p_cap_over_E"]) and math.isclose(float(res["p_cap_over_E"]), P_CAP_OVER_E, rel_tol=0.0, abs_tol=1e-12)):
            raise RuntimeError(f"Baseline arm {arm_label} p_cap_over_E contradicts contract {P_CAP_OVER_E}")
    # R2-03: If optional limit_s is present in an archived baseline result.json, require finite positive budget
    # (and exact contract match for registered Step A-2C arms)!
    if "limit_s" in res:
        if not (_is_real_number(res["limit_s"]) and float(res["limit_s"]) > 0.0):
            raise RuntimeError(f"Baseline arm {arm_label} has invalid non-positive/non-finite limit_s={res['limit_s']!r}")
        reg_k02 = {a[0] for a in ARMS_K02_G16}
        reg_k10 = {a[0] for a in ARMS_K10_G20}
        if canon_key in reg_k02 and not math.isclose(float(res["limit_s"]), LIMIT_S_K02, rel_tol=0.0, abs_tol=1e-12):
            raise RuntimeError(f"Baseline arm {arm_label} limit_s={res['limit_s']} != registered {LIMIT_S_K02}")
        if canon_key in reg_k10 and not math.isclose(float(res["limit_s"]), LIMIT_S_K10, rel_tol=0.0, abs_tol=1e-12):
            raise RuntimeError(f"Baseline arm {arm_label} limit_s={res['limit_s']} != registered {LIMIT_S_K10}")

    readouts = compute_trace_readouts(
        trace_bytes,
        p_target_over_E=p_target,
        aux_p_over_E=aux_p,
        p_cap_over_E=P_CAP_OVER_E,
        window_time=FIXED_WINDOW_TIME,
        expected_dt=phys["dt"],
    )
    steps_done = res.get("steps_done")
    if (
        not _is_strict_int(steps_done)
        or rcpt.get("rows") != steps_done + 1
        or readouts["n_rows"] != steps_done + 1
        or readouts["nonfinite_trace_entries"] != 0
    ):
        raise RuntimeError(f"Baseline arm {arm_label} failed trace row/finiteness verification")
    if not _verify_result_vs_trace_stop(
        res,
        readouts,
        do_unload=do_unload,
        natural_max_load_steps=phys["natural_max_load_steps"],
        natural_unload_steps=phys["natural_unload_steps"],
        max_steps_override=None,
    ):
        raise RuntimeError(f"Baseline arm {arm_label} result.json contradicts trace.csv driver stop or natural stroke length")

    target_reached, disp = _classify_arm_outcome(res)
    return {
        "arm_id": canon_key,
        "source_arm_label": arm_label,
        "source": source_desc,
        "file_complete": True,
        "target_reached": target_reached,
        "outcome_disposition": disp,
        "u4_status": "NOT_MEASURED_LOAD_ONLY" if not do_unload else ("PASS" if res.get("u4_pass") else "FAIL"),
        "u4_driver_raw_history": res.get("u4_pass"),
        "driver_result": res,
        "readouts": readouts,
        "hashes": {
            "trace_sha256": t_sha,
            "result_sha256": r_sha,
            "receipt_sha256": rc_sha,
        },
    }


def _register_verified_arm_no_conflict(
    store: dict[str, dict[str, Any]],
    rec: dict[str, Any],
    *,
    context: str,
) -> None:
    """Insert verified arm by canonical key; allow exact-hash duplicates, abort on ANY conflicting duplicate (R2-01)."""
    key = rec["arm_id"]
    if key in store:
        prev = store[key]
        if prev.get("hashes") != rec.get("hashes"):
            raise RuntimeError(
                f"Conflicting duplicate arm for canonical key {key} in {context}: "
                f"{prev.get('source', 'existing')} ({prev.get('hashes')}) vs "
                f"{rec.get('source', 'incoming')} ({rec.get('hashes')})"
            )
        return
    store[key] = rec


def load_baseline_arms_from_sources(
    sources: list[Path],
    *,
    root: Path = ROOT,
) -> tuple[dict[str, dict[str, Any]], list[dict[str, Any]]]:
    """Load and cryptographically verify archived Step A-2 / rem6 / Step A-2B 3b arms from dirs or .tar.gz archives (R2-01)."""
    arms: dict[str, dict[str, Any]] = {}
    source_records: list[dict[str, Any]] = []
    expected_sources = s2.load_engine(root).source_record()

    for src in sources:
        src = Path(src)
        if not src.exists():
            raise FileNotFoundError(f"Baseline source not found: {src}")
        loaded_from_src: list[str] = []
        if src.is_file() and (src.name.endswith(".tar.gz") or src.name.endswith(".tgz")):
            arc_sha = hashlib.sha256(src.read_bytes()).hexdigest()
            with tarfile.open(src, "r:gz") as tf:
                # R4-01 / R2-01: Check EVERY tar member BEFORE indexing by normalized path!
                # Reject conflicting duplicate normalized member paths regardless of archive order;
                # allow exact byte-identical duplicates idempotently.
                member_bytes: dict[str, bytes] = {}
                for m in tf.getmembers():
                    if not m.isfile():
                        continue
                    norm = posixpath.normpath(m.name.replace("\\", "/").lstrip("/"))
                    if norm in ("", ".") or norm.startswith("../"):
                        continue
                    ef = tf.extractfile(m)
                    if ef is None:
                        continue
                    data = ef.read()
                    if norm in member_bytes:
                        if member_bytes[norm] != data:
                            raise RuntimeError(
                                f"Conflicting duplicate tar member path {norm!r} in {src.name} (R4-01/R2-01)"
                            )
                        continue
                    member_bytes[norm] = data

                res_names = sorted(n for n in member_bytes if n.endswith("/result.json") or n == "result.json")
                for rname in res_names:
                    prefix = rname.rsplit("/", 1)[0] if "/" in rname else ""
                    rcname = f"{prefix}/receipt.json" if prefix else "receipt.json"
                    tname = f"{prefix}/trace.csv" if prefix else "trace.csv"
                    if rcname not in member_bytes or tname not in member_bytes:
                        continue
                    arm_lbl = prefix.rsplit("/", 1)[-1] if prefix else src.stem
                    rb = member_bytes[rname]
                    rcb = member_bytes[rcname]
                    tb = member_bytes[tname]
                    rec = _verify_archived_3b_arm_bytes(
                        arm_label=arm_lbl, res_bytes=rb, rcpt_bytes=rcb, trace_bytes=tb,
                        source_desc=f"{src.name}:{prefix}", root=root, expected_sources=expected_sources,
                    )
                    if rec is not None:
                        _register_verified_arm_no_conflict(arms, rec, context="baseline_tar")
                        loaded_from_src.append(rec["arm_id"])
            source_records.append(
                {"path_name": src.name, "kind": "tar.gz", "sha256": arc_sha, "n_arms_verified": len(loaded_from_src), "arms": sorted(loaded_from_src)}
            )
        elif src.is_dir():
            for res_p in sorted(src.rglob("result.json")):
                arm_dir = res_p.parent
                rc_p = arm_dir / "receipt.json"
                tr_p = arm_dir / "trace.csv"
                if not (rc_p.is_file() and tr_p.is_file()):
                    continue
                rec = _verify_archived_3b_arm_bytes(
                    arm_label=arm_dir.name,
                    res_bytes=res_p.read_bytes(),
                    rcpt_bytes=rc_p.read_bytes(),
                    trace_bytes=tr_p.read_bytes(),
                    source_desc=f"{src.name}/{arm_dir.name}",
                    root=root,
                    expected_sources=expected_sources,
                )
                if rec is not None:
                    _register_verified_arm_no_conflict(arms, rec, context="baseline_dir")
                    loaded_from_src.append(rec["arm_id"])
            source_records.append(
                {"path_name": src.name, "kind": "dir", "n_arms_verified": len(loaded_from_src), "arms": sorted(loaded_from_src)}
            )
        else:
            raise ValueError(f"Unsupported baseline source (expected dir or .tar.gz): {src}")

    return arms, source_records


def _extract_arm_readout_value(rec: dict[str, Any] | None, readout_key: str, field: str) -> float | None:
    if rec is None:
        return None
    rd = rec.get("readouts", {})
    sub = rd.get(readout_key)
    if not isinstance(sub, dict) or sub.get("status") != "REACHED":
        return None
    val = sub.get(field)
    return float(val) if _is_real_number(val) else None


def build_stepA2c_analysis(
    new_results: dict[str, dict[str, Any]],
    baseline_arms: dict[str, dict[str, Any]] | None = None,
    baseline_sources: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Assemble full K02 3-seed diagnostics and K10 9-series Richardson / ordering / pressure-ratio tables (R2-01)."""
    combined: dict[str, dict[str, Any]] = {}
    if baseline_arms:
        for k, v in baseline_arms.items():
            dr = v.get("driver_result", {})
            ck = _canonical_arm_key(dr["kappa_target"], dr["contact"], dr["mu"], dr["cells_min_d"], dr["seed"])
            _register_verified_arm_no_conflict(combined, {**v, "arm_id": ck}, context="build_analysis.baseline")
    for k, v in new_results.items():
        dr = v.get("driver_result", {})
        ck = _canonical_arm_key(dr["kappa_target"], dr["contact"], dr["mu"], dr["cells_min_d"], dr["seed"])
        _register_verified_arm_no_conflict(combined, {**v, "arm_id": ck}, context="build_analysis.new_results")

    # ---- K02 3-seed development load-sensitivity analysis (A-01 / R2-01) ----
    k02_analysis: dict[str, Any] = {
        "study_scope": STUDY_SCOPE,
        "formal_grade_allowed": False,
        "unload_u4_springback_note": "NOT_MEASURED_LOAD_ONLY_FOR_NEW_19_ARMS",
    }
    for mu_tag, mu_val in (("mu05", 0.5), ("mu00", 0.0)):
        per_readout_g16: dict[str, Any] = {}
        per_readout_2grid: dict[str, Any] = {}
        for rk in ("native25_target", "fixed_window_aux", "fixed_window_target"):
            # Single-grid g16 3-seed delta phi
            d_g16: dict[int, float] = {}
            per_seed_detail: dict[str, Any] = {}
            for s in REQUIRED_SEEDS:
                k_a = _canonical_arm_key(0.20, "A", mu_val, 16, s)
                k_f = _canonical_arm_key(0.20, "F", mu_val, 16, s)
                rec_a = combined.get(k_a)
                rec_f = combined.get(k_f)
                phi_a = _extract_arm_readout_value(rec_a, rk, "phi_m")
                phi_f = _extract_arm_readout_value(rec_f, rk, "phi_m")
                st_a = rec_a["readouts"][rk]["status"] if rec_a is not None else "MISSING_ARM"
                st_f = rec_f["readouts"][rk]["status"] if rec_f is not None else "MISSING_ARM"
                dp = (phi_f - phi_a) if (phi_a is not None and phi_f is not None) else None
                if dp is not None:
                    d_g16[s] = dp
                per_seed_detail[str(s)] = {
                    "arm_A": k_a,
                    "arm_F": k_f,
                    "status_A": st_a,
                    "status_F": st_f,
                    "phi_m_A": phi_a,
                    "phi_m_F": phi_f,
                    "delta_phi_F_minus_A": round(dp, 6) if dp is not None else None,
                }
            diag_g16 = evaluate_k02_af_diagnostic(
                d_g16, required_seeds=REQUIRED_SEEDS, interval_basis=f"g16_point_interval_{rk}"
            )
            per_readout_g16[rk] = {"per_seed": per_seed_detail, "diagnostic": diag_g16}

            # Cross-grid g12..g16 interval [L, U] = [min(F) - max(A), max(F) - min(A)] across g12 & g16
            d_2g: dict[int, float] = {}
            l_2g: dict[int, float] = {}
            u_2g: dict[int, float] = {}
            for s in REQUIRED_SEEDS:
                pa12 = _extract_arm_readout_value(combined.get(_canonical_arm_key(0.20, "A", mu_val, 12, s)), rk, "phi_m")
                pf12 = _extract_arm_readout_value(combined.get(_canonical_arm_key(0.20, "F", mu_val, 12, s)), rk, "phi_m")
                pa16 = _extract_arm_readout_value(combined.get(_canonical_arm_key(0.20, "A", mu_val, 16, s)), rk, "phi_m")
                pf16 = _extract_arm_readout_value(combined.get(_canonical_arm_key(0.20, "F", mu_val, 16, s)), rk, "phi_m")
                if None not in (pa12, pf12, pa16, pf16):
                    assert pa12 is not None and pf12 is not None and pa16 is not None and pf16 is not None
                    d_2g[s] = pf16 - pa16
                    l_2g[s] = min(pf12, pf16) - max(pa12, pa16)
                    u_2g[s] = max(pf12, pf16) - min(pa12, pa16)
            per_readout_2grid[rk] = evaluate_k02_af_diagnostic(
                d_2g,
                delta_lo_by_seed=l_2g if l_2g else None,
                delta_hi_by_seed=u_2g if u_2g else None,
                required_seeds=REQUIRED_SEEDS,
                interval_basis=f"g12_g16_2grid_envelope_{rk}",
            )
        k02_analysis[f"g16_{mu_tag}"] = per_readout_g16
        k02_analysis[f"g12_g16_envelope_{mu_tag}"] = per_readout_2grid

    # ---- K10 per-seed ordering, pressure ratios, CB20, and 9-series 3-point Richardson (A-03 / R2-01) ----
    g20_ordering: dict[str, Any] = {}
    for rk in ("native25_target", "fixed_window_aux", "fixed_window_target"):
        seed_orders: dict[str, Any] = {}
        all_ok = True
        any_reversed = False
        for s in REQUIRED_SEEDS:
            r_f00 = combined.get(_canonical_arm_key(1.00, "F", 0.0, 20, s))
            r_f05 = combined.get(_canonical_arm_key(1.00, "F", 0.5, 20, s))
            r_s = combined.get(_canonical_arm_key(1.00, "S", 0.5, 20, s))
            v_f00 = _extract_arm_readout_value(r_f00, rk, "phi_d")
            v_f05 = _extract_arm_readout_value(r_f05, rk, "phi_d")
            v_s = _extract_arm_readout_value(r_s, rk, "phi_d")
            if None in (v_f00, v_f05, v_s):
                st = "INCOMPLETE_OR_NOT_BRACKETED"
                all_ok = False
            elif v_f00 > v_f05 > v_s:  # type: ignore[operator]
                st = "ORDER_OK"
            else:
                st = "ORDER_REVERSED"
                all_ok = False
                any_reversed = True
            seed_orders[str(s)] = {
                "status": st,
                "phi_d_F00": v_f00,
                "phi_d_F05": v_f05,
                "phi_d_S": v_s,
            }
        g20_ordering[rk] = {
            "per_seed": seed_orders,
            "all_seeds_order_ok": all_ok,
            "any_seed_reversed": any_reversed,
        }

    # Per-seed raw-curve pressure ratios P(S) / P(F0.5) at Phi_m = 0.86, 0.90 (positive denominator enforced!)
    pressure_ratios: dict[str, Any] = {}
    for cells in (12, 16, 20):
        g_key = f"g{cells}"
        by_phi: dict[str, Any] = {}
        for phi_k in ("0.86", "0.90"):
            per_s: dict[str, Any] = {}
            all_gt1 = True
            for s in REQUIRED_SEEDS:
                rec_s = combined.get(_canonical_arm_key(1.00, "S", 0.5, cells, s))
                rec_f = combined.get(_canonical_arm_key(1.00, "F", 0.5, cells, s))
                ps = rec_s["readouts"]["raw_curve_p_over_E_at_phi"].get(phi_k) if rec_s is not None else None
                pf = rec_f["readouts"]["raw_curve_p_over_E_at_phi"].get(phi_k) if rec_f is not None else None
                if not (_is_real_number(ps) and _is_real_number(pf)):
                    per_s[str(s)] = {"status": "MISSING_OR_NOT_REACHED", "p_S": ps, "p_F05": pf, "ratio_S_over_F05": None, "ratio_gt_1": None}
                    all_gt1 = False
                elif float(pf) <= 0.0:  # type: ignore[arg-type]
                    per_s[str(s)] = {"status": "NONPOSITIVE_DENOMINATOR", "p_S": float(ps), "p_F05": float(pf), "ratio_S_over_F05": None, "ratio_gt_1": False}  # type: ignore[arg-type]
                    all_gt1 = False
                else:
                    rat = float(ps) / float(pf)  # type: ignore[arg-type]
                    gt1 = rat > 1.0
                    if not gt1:
                        all_gt1 = False
                    per_s[str(s)] = {
                        "status": "OK_RATIO_GT_1" if gt1 else "RATIO_LE_1_REVERSED",
                        "p_S": float(ps),  # type: ignore[arg-type]
                        "p_F05": float(pf),  # type: ignore[arg-type]
                        "ratio_S_over_F05": round(rat, 6),
                        "ratio_gt_1": gt1,
                    }
            by_phi[phi_k] = {"per_seed": per_s, "all_seeds_ratio_gt_1": all_gt1}
        pressure_ratios[g_key] = by_phi

    # Per-seed CB20 [0.94, 1.00] check for K10 F00 at g20
    g20_f00_cb20: dict[str, Any] = {}
    for s in REQUIRED_SEEDS:
        rec = combined.get(_canonical_arm_key(1.00, "F", 0.0, 20, s))
        v = _extract_arm_readout_value(rec, "native25_target", "phi_d")
        if v is None:
            cb_st = "NOT_REACHED_OR_MISSING"
        elif v > 1.0:
            cb_st = "EXCEEDS_1P00_UPPER_BOUND"
        elif v >= 0.94:
            cb_st = "IN_CB20_0P94_1P00"
        else:
            cb_st = "BELOW_0P94"
        g20_f00_cb20[str(s)] = {"phi_d_native25": v, "cb20_0p94_1p00_status": cb_st}

    # 9-series 3-point Richardson table: (S, F05, F00) x (101, 202, 303) on actual integer grids (g12, g16, g20)
    richardson_9_series: dict[str, Any] = {}
    for contact, mu_val, c_tag in (("S", 0.5, "S"), ("F", 0.5, "F05"), ("F", 0.0, "F00")):
        for s in REQUIRED_SEEDS:
            series_id = f"K10_{c_tag}_s{s}"
            r12 = combined.get(_canonical_arm_key(1.00, contact, mu_val, 12, s))
            r16 = combined.get(_canonical_arm_key(1.00, contact, mu_val, 16, s))
            r20 = combined.get(_canonical_arm_key(1.00, contact, mu_val, 20, s))
            if None in (r12, r16, r20):
                missing_g = [g for g, r in ((12, r12), (16, r16), (20, r20)) if r is None]
                richardson_9_series[series_id] = {
                    "status": "PENDING_MISSING_GRIDS",
                    "missing_cells_min_d": missing_g,
                    "arm_ids": {
                        "g12": r12["arm_id"] if r12 else None,
                        "g16": r16["arm_id"] if r16 else None,
                        "g20": r20["arm_id"] if r20 else None,
                    },
                }
                continue
            assert r12 is not None and r16 is not None and r20 is not None
            grids = (
                int(r12["driver_result"]["grid"]),
                int(r16["driver_result"]["grid"]),
                int(r20["driver_result"]["grid"]),
            )
            entry: dict[str, Any] = {
                "status": "EVALUATED",
                "actual_grids": list(grids),
                "arm_ids": {"g12": r12["arm_id"], "g16": r16["arm_id"], "g20": r20["arm_id"]},
            }
            for rk in ("native25_target", "fixed_window_aux"):
                q12 = _extract_arm_readout_value(r12, rk, "phi_d")
                q16 = _extract_arm_readout_value(r16, rk, "phi_d")
                q20 = _extract_arm_readout_value(r20, rk, "phi_d")
                if None in (q12, q16, q20):
                    entry[f"phi_d_{rk}"] = {"status": "N/A_NOT_BRACKETED_ALL_3_GRIDS", "q": [q12, q16, q20]}
                else:
                    entry[f"phi_d_{rk}"] = compute_richardson_3pt(grids, (q12, q16, q20))  # type: ignore[arg-type]
            richardson_9_series[series_id] = entry

    return {
        "baseline_sources": baseline_sources or [],
        "n_combined_arms_indexed": len(combined),
        "k02_analysis": k02_analysis,
        "k10_analysis": {
            "g20_per_seed_ordering": g20_ordering,
            "pressure_ratios_S_over_F05": pressure_ratios,
            "g20_f00_cb20_per_seed": g20_f00_cb20,
            "richardson_9_series": richardson_9_series,
        },
    }


# ---------------------------------------------------------------------------
# Summary writer & main CLI (online execution + offline --analyze-only)
# ---------------------------------------------------------------------------

def _write_or_reuse_summary(
    summary_path: Path,
    results: dict[str, dict[str, Any]],
    *,
    phase: str,
    xc: dict[str, Any],
    pinned_drivers: dict[str, str],
    sources_record: dict[str, Any],
    wall_s: float,
    baseline_arms: dict[str, dict[str, Any]] | None = None,
    baseline_sources: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    n_file_complete = sum(1 for v in results.values() if v.get("file_complete") is True)
    n_target_reached = sum(1 for v in results.values() if v.get("target_reached") is True)
    dispositions = {k: v.get("outcome_disposition") for k, v in results.items()}
    analysis = build_stepA2c_analysis(
        results, baseline_arms=baseline_arms, baseline_sources=baseline_sources
    )
    summary = {
        "label": LABEL,
        "study_scope": STUDY_SCOPE,
        "physics_result": False,
        "slim_3b_n64": True,
        "full_memo32_stage3_complete": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "registration": REGISTRATION,
        "phase": phase,
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "wall_s": round(float(wall_s), 2),
        "env": _env_snapshot(),
        "n_arms": len(results),
        "n_file_complete": n_file_complete,
        "n_target_reached": n_target_reached,
        "dispositions": dispositions,
        "pinned_drivers": pinned_drivers,
        "pinned_sources": sources_record,
        **xc,
        "analysis": analysis,
        "arms": results,
    }
    if _summary_matches_expected(summary_path, summary):
        print(f"[REUSE-SUMMARY] {summary_path.name} already verified for {len(results)} arms", flush=True)
    else:
        _atomic_write_json(summary_path, summary)
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Suyoung 2D Step A-2C (R3): 19-arm Development Load-Sensitivity Pack (K02 g16 x 10 + K10 g20 x 9)."
    )
    ap.add_argument("--check-only", action="store_true", help="Verify 7 pinned sources, 2 drivers & 19-arm spec (0 MPM steps).")
    ap.add_argument("--analyze-only", action="store_true", help="Verify existing --out arms + --baseline archives and write stepA2c_summary.json without running solver.")
    ap.add_argument("--phase", choices=("all", "k02_g16", "k10_g20"), default="all", help="Run Stage 1 (k02_g16), Stage 2 (k10_g20), or both sequentially.")
    ap.add_argument("--out", type=Path, default=ROOT / "out_stepA2c")
    ap.add_argument("--workers", type=int, default=10, help="Max concurrent workers (K02 capped at 10, K10 capped at 9).")
    ap.add_argument("--baseline", action="append", type=Path, default=[], help="Archived Step A-2 / rem6 / Step A-2B dir or .tar.gz for 3-seed K02 and 9-series K10 aggregation.")
    args = ap.parse_args(argv)

    # 3B-S01 / X-01: Verify pinned sources & pinned drivers BEFORE creating output dirs or running crosscheck!
    eng = s2.load_engine(ROOT)
    eng.verify()
    pinned_drivers = verify_pinned_drivers(ROOT)
    sources_record = eng.source_record()
    runner_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

    if args.phase == "k02_g16":
        stage_groups = [("k02_g16", ARMS_K02_G16)]
    elif args.phase == "k10_g20":
        stage_groups = [("k10_g20", ARMS_K10_G20)]
    else:
        stage_groups = [("k02_g16", ARMS_K02_G16), ("k10_g20", ARMS_K10_G20)]

    contracts_by_stage = [
        (
            st_name,
            [
                build_arm_spec_contract(
                    name, kappa, contact, mu, cells, seed,
                    sources_record=sources_record, pinned_drivers=pinned_drivers,
                    runner_sha256=runner_sha, root=ROOT,
                )
                for (name, kappa, contact, mu, cells, seed) in specs
            ],
        )
        for st_name, specs in stage_groups
    ]

    if args.check_only:
        all_c = [c for _, cs in contracts_by_stage for c in cs]
        print(
            json.dumps(
                {
                    "label": LABEL,
                    "study_scope": STUDY_SCOPE,
                    "physics_result": False,
                    "stage3_go": False,
                    "three_dimensional_go": False,
                    "registration": REGISTRATION,
                    "phase": args.phase,
                    "env": _env_snapshot(),
                    "pinned_sources_ok": True,
                    "n_pinned_sources": len(sources_record),
                    "pinned_drivers_ok": True,
                    "pinned_drivers": pinned_drivers,
                    "n_arms": len(all_c),
                    "arms": [c["arm_id"] for c in all_c],
                    "actual_grid_by_arm": {c["arm_id"]: c["grid"] for c in all_c},
                    "spec_sha256_by_arm": {c["arm_id"]: c["spec_sha256"] for c in all_c},
                    "mpm_steps": 0,
                },
                indent=2,
            )
        )
        return 0

    baseline_arms: dict[str, dict[str, Any]] = {}
    baseline_sources: list[dict[str, Any]] = []
    if args.baseline:
        baseline_arms, baseline_sources = load_baseline_arms_from_sources(args.baseline, root=ROOT)

    if args.analyze_only:
        t0 = time.monotonic()
        args.out.mkdir(parents=True, exist_ok=True)
        # R2-05: Acquire the same root exclusive lock AND write to a SEPARATE offline report so
        # production stepA2c_summary.json (with crosscheck_ok=True, diffs, wall_s) is NEVER overwritten!
        with _ExclusiveFileLock(args.out / ".stepA2c.lock", owner_label=f"analyze_only:{args.phase}"):
            all_c = [c for _, cs in contracts_by_stage for c in cs]
            loaded: dict[str, dict[str, Any]] = {}
            missing: list[str] = []
            for c in all_c:
                rec = _try_load_verified_arm(args.out / c["arm_id"], c)
                if rec is not None:
                    loaded[c["arm_id"]] = rec
                else:
                    missing.append(c["arm_id"])

            prod_summary_path = args.out / "stepA2c_summary.json"
            prod_link: dict[str, Any] | None = None
            inherited_xc: dict[str, Any] = {"crosscheck_ok": None, "analyze_only": True, "missing_new_arms": missing}
            if prod_summary_path.is_file():
                try:
                    raw_ps = prod_summary_path.read_bytes()
                    ps = json.loads(raw_ps.decode("utf-8"))
                    if isinstance(ps, dict):
                        prod_link = {
                            "path": prod_summary_path.name,
                            "sha256": hashlib.sha256(raw_ps).hexdigest(),
                            "phase": ps.get("phase"),
                            "n_arms": ps.get("n_arms"),
                            "crosscheck_ok": ps.get("crosscheck_ok"),
                            "diffs": ps.get("diffs"),
                            "wall_s": ps.get("wall_s"),
                            "timestamp_utc": ps.get("timestamp_utc"),
                        }
                        ps_diffs = ps.get("diffs")
                        req_diff_keys = ("d_phi_m", "d_phi_d", "d_p_bot_over_E", "d_o10")
                        parent_xc_valid = (
                            ps.get("label") == LABEL
                            and ps.get("registration") == REGISTRATION
                            and ps.get("physics_result") is False
                            and ps.get("stage3_go") is False
                            and ps.get("three_dimensional_go") is False
                            and ps.get("pinned_drivers") == pinned_drivers
                            and ps.get("pinned_sources") == sources_record
                            and ps.get("crosscheck_ok") is True
                            and isinstance(ps_diffs, dict)
                            and all(
                                k in ps_diffs and _is_real_number(ps_diffs[k]) and 0.0 <= float(ps_diffs[k]) <= 1e-12
                                for k in req_diff_keys
                            )
                        )
                        prod_link["parent_crosscheck_verified"] = parent_xc_valid
                        if parent_xc_valid:
                            inherited_xc["crosscheck_ok"] = True
                            inherited_xc["diffs"] = ps_diffs
                except (OSError, ValueError, TypeError):
                    prod_link = {"path": prod_summary_path.name, "status": "UNREADABLE"}
            inherited_xc["production_summary_link"] = prod_link

            offline_out = args.out / "stepA2c_offline_analysis.json"
            _write_or_reuse_summary(
                offline_out,
                loaded,
                phase=f"{args.phase}_analyze_only",
                xc=inherited_xc,
                pinned_drivers=pinned_drivers,
                sources_record=sources_record,
                wall_s=time.monotonic() - t0,
                baseline_arms=baseline_arms,
                baseline_sources=baseline_sources,
            )
            print(
                f"[ANALYZE-ONLY DONE] out={offline_out.name} verified_new={len(loaded)}/{len(all_c)} "
                f"verified_baseline={len(baseline_arms)} missing_new={len(missing)}",
                flush=True,
            )
        return 0

    t0 = time.monotonic()
    args.out.mkdir(parents=True, exist_ok=True)
    with _ExclusiveFileLock(args.out / ".stepA2c.lock", owner_label=f"main:{args.phase}"):
        print(f"[VERIFY] 7 pinned sources + 2 pinned drivers OK | phase={args.phase} | workers={args.workers}", flush=True)
        xc = run_crosscheck_100(eng, args.out)

        results: dict[str, dict[str, Any]] = {}
        for st_name, contracts in contracts_by_stage:
            st_workers = min(int(args.workers), len(contracts))
            print(f"[STAGE {st_name}] Launching {len(contracts)} arms with max_workers={st_workers}", flush=True)
            work_items = [(c, str(args.out)) for c in contracts]
            with concurrent.futures.ProcessPoolExecutor(max_workers=st_workers) as ex:
                for name, rec in ex.map(_worker_entry, work_items):
                    results[name] = rec
            _write_or_reuse_summary(
                args.out / f"stepA2c_{st_name}_summary.json",
                {c["arm_id"]: results[c["arm_id"]] for c in contracts},
                phase=st_name,
                xc=xc,
                pinned_drivers=pinned_drivers,
                sources_record=sources_record,
                wall_s=time.monotonic() - t0,
                baseline_arms=baseline_arms,
                baseline_sources=baseline_sources,
            )

        final_summary = _write_or_reuse_summary(
            args.out / "stepA2c_summary.json",
            results,
            phase=args.phase,
            xc=xc,
            pinned_drivers=pinned_drivers,
            sources_record=sources_record,
            wall_s=time.monotonic() - t0,
            baseline_arms=baseline_arms,
            baseline_sources=baseline_sources,
        )
        print(
            f"[STEP A-2C DONE] file_complete={final_summary['n_file_complete']}/{final_summary['n_arms']} "
            f"target_reached={final_summary['n_target_reached']}/{final_summary['n_arms']} "
            f"wall={final_summary['wall_s']}s",
            flush=True,
        )
        return 0 if final_summary["n_file_complete"] == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
