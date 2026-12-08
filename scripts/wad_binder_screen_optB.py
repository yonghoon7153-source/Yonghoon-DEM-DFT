#!/usr/bin/env python3
"""W_ad binder-strength screen, option B — runner + readout (registration draft 12-08, results 0).

Registration (rules, thresholds, readouts): docs/reviews/wad_binder_screen_optionB_prereg_20261208.md

Arms: Ag-C internal bridges (bond type 4, PVDF-like) x3 · x10 · x30 while the interface bridges
(type 3, SBR-like) stay x1 · mold 150->20->0 MPa · seed 101 · 3 runs.  Same 0 MPa bed as the Stage 5
mold s101 arms (bridge counts 599 / 6594 must reproduce).  The x1 values are our assumption.

Stages (LAMMPS runs only on the run machine — never in a cloud container):
  prep       reuse the Stage 5 mold s101 prep (--reuse-prep DIR) or make it again; check bridge counts
  plan       dt rule per arm from the bonded data (no LAMMPS)
  twosphere  two-particle classifier checks (tension / compression in the pull phase · break during
             re-equilibration) at each arm's dt — seconds
  pst        short pre-stability test per arm (one re-equilibration cycle, diagnostics on)
  run        the 3 main runs (raw outputs kept) + readout
  readout    re-read a kept run directory (no LAMMPS)
  screen     screen-level summary of the 3 readouts

Every raw output stays on disk (no temporary directories); a stage refuses to overwrite a run directory.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import math
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Iterable, Iterator

SCRIPT_DIR = Path(__file__).resolve().parent
REPO = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

import carbon_peel_stage1_run as s1  # noqa: E402
import carbon_peel_stage2_run as s2  # noqa: E402
import carbon_peel_stage5_p1_closure_run as s5  # noqa: E402

REGISTRATION = "docs/reviews/wad_binder_screen_optionB_prereg_20261208.md"
STAGE5_SUMMARY = REPO / "docs/reviews/dft_carbon_peel_stage5_p1_closure_20261201/stage5_summary.json"
STAGE5_PAIR_CASE = "S5_bind1x_mold20_B_s101"

# --- fixed settings (registration §2) -----------------------------------------------------------
BRANCH, P_FORM, P_OPER, SEED = "mold", 150.0, 20.0, 101
V_PULL_MPS = 0.10            # = 0.10 um/us
MAX_DISP_UM = 1.20
S3 = 1.0                     # interface bridges (type 3) stay 1x
ARMS: tuple[tuple[str, float], ...] = (
    ("WBSB_t4x3_mold20_B_s101", 3.0),
    ("WBSB_t4x10_mold20_B_s101", 10.0),
    ("WBSB_t4x30_mold20_B_s101", 30.0),
)

# --- numerical safety (registration §6) ---------------------------------------------------------
BASE_DT_US = 5.0e-6          # Stage 5 base dt (contacts validated there)
DT_SAFETY = 0.8              # dt <= 0.8 x bound
DIAG = {"brk_every": 2000, "bond_every": 2000, "skel_every": 1000, "thermo_every": 1000}  # base steps x step_mult
PST_MAX_OMEGA_DT_RAD = 0.01  # max_i |omega_i| * dt per thermo record
PST_MAX_V_DT_UM = 3.0e-4     # max_i |v_i| * dt per thermo record (= 0.01 R_Ag)
PST_MAX_BREAKS = 5           # bonds broken during the pre-stability test

# --- readout rules (registration §5) ------------------------------------------------------------
RHO_MIN = 0.5                        # radial term at the last record >= 0.5 of its limit -> resolved
COMPRESSION_SHARE_QUALIFIER = 0.10   # compression / resolved type-4 pull breaks
UNRESOLVED_SHARE_QUALIFIER = 0.50    # (unresolved + no record) / type-4 pull breaks
GRIP_BAND_UM = 0.10                  # |z_break - z_grip(t)|
GRIP_MARGIN = 0.10                   # grip-limited: frac_agc_moved_up <= f_grip + margin
#: VGCF skeleton reference break levels = Stage 6 B arm input (scripts/carbon_peel_stage6b_fcr_sweep_run.py
#: B1_THRESH_BASE / B2_THRESH_BASE first two values).  Reference only: the binder decks keep 1e7 / 1e6 nN.
SKELETON_REF: dict[int, dict[str, float]] = {1: {"Fcr": 1.23e5, "Fcs": 6.0e4}, 2: {"Fcr": 1.2e3, "Fcs": 5.0e4}}

MOVED_LABELS = ("moved_to_interface", "partly_moved_to_interface")
BREAK_CLASSES = ("compression", "tension", "unresolved", "no_record")
TWOSPHERE_CASES = ("C1_tension_pull", "C2_compression_pull", "C3_tension_eq")
TWOSPHERE_PAIR_TYPE = {(1, 2): 4, (3, 4): 1}
RAW_FILES = (
    "bonded.data", "in.wbsb", "log.lammps", "stdout.txt", "stderr.txt", "run_meta.json", "pull_trace.txt",
    "pairs.dump", "pairs_eq.dump", "atoms_key.dump", "breaks_eq.dump", "breaks_pull.dump", "bonds_eq.dump",
    "bonds_pull.dump", "skel_eq.dump", "skel_pull.dump",
)


# =============================================================================================== io
def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def read_data_atoms_bonds(path: Path) -> tuple[dict[int, int], list[tuple[int, int, int]]]:
    """Atom types and bonds (btype, a1, a2) from a LAMMPS data file (bpm/sphere); fail-closed on inconsistency."""
    lines = path.read_text(encoding="utf-8").splitlines()
    n_atoms = n_bonds = None
    section = None
    atom_types: dict[int, int] = {}
    bonds: list[tuple[int, int, int]] = []
    for ln in lines[1:]:
        s = ln.split("#", 1)[0].strip()
        if not s:
            continue
        if s[0].isalpha():
            section = s.split()[0]
            continue
        toks = s.split()
        if section is None:
            if len(toks) == 2 and toks[1] == "atoms":
                n_atoms = int(toks[0])
            elif len(toks) == 2 and toks[1] == "bonds":
                n_bonds = int(toks[0])
            continue
        if section == "Atoms":
            aid, atype = int(toks[0]), int(toks[2])
            if aid in atom_types:
                raise ValueError(f"{path}: duplicate atom id {aid}")
            atom_types[aid] = atype
        elif section == "Bonds":
            bonds.append((int(toks[1]), int(toks[2]), int(toks[3])))
    if n_atoms is None or n_bonds is None:
        raise ValueError(f"{path}: header atom/bond counts missing")
    if len(atom_types) != n_atoms or len(bonds) != n_bonds:
        raise ValueError(f"{path}: counts {len(atom_types)}/{len(bonds)} != header {n_atoms}/{n_bonds}")
    pairs: set[tuple[int, int]] = set()
    for bt, a1, a2 in bonds:
        if a1 not in atom_types or a2 not in atom_types:
            raise ValueError(f"{path}: bond {bt} {a1} {a2} names a missing atom")
        key = (min(a1, a2), max(a1, a2))
        if key in pairs:
            raise ValueError(f"{path}: pair {key} bonded twice")
        pairs.add(key)
    return atom_types, bonds


def pair_type_map(bonds: Iterable[tuple[int, int, int]]) -> dict[tuple[int, int], int]:
    return {(min(a1, a2), max(a1, a2)): bt for bt, a1, a2 in bonds}


def iter_local_dump(path: Path) -> Iterator[tuple[int, list[str], list[list[str]]]]:
    """Stream a LAMMPS 'dump local' file: yields (step, column names, rows); fail-closed on a short block."""
    with path.open("r", encoding="utf-8") as f:
        while True:
            line = f.readline()
            if not line:
                return
            if line.strip() != "ITEM: TIMESTEP":
                if line.strip():
                    raise ValueError(f"{path}: unexpected line {line.strip()[:60]!r}")
                continue
            step = int(f.readline().strip())
            if f.readline().strip() != "ITEM: NUMBER OF ENTRIES":
                raise ValueError(f"{path}: step {step}: no NUMBER OF ENTRIES")
            n = int(f.readline().strip())
            hdr = f.readline()
            if hdr.startswith("ITEM: BOX BOUNDS"):
                for _ in range(3):
                    f.readline()
                hdr = f.readline()
            if not hdr.startswith("ITEM: ENTRIES"):
                raise ValueError(f"{path}: step {step}: no ENTRIES header")
            cols = hdr.split()[2:]
            rows: list[list[str]] = []
            for _ in range(n):
                toks = f.readline().split()
                if len(toks) != len(cols):
                    raise ValueError(f"{path}: step {step}: row has {len(toks)} fields, header {len(cols)}")
                rows.append(toks)
            yield step, cols, rows


def _col_index(cols: list[str], names: list[str], path: Path) -> list[int]:
    try:
        return [cols.index(c) for c in names]
    except ValueError as exc:
        raise ValueError(f"{path}: columns {names} not all in {cols}") from exc


# =========================================================================================== dt rule
def _mass_inertia(atype: int) -> tuple[float, float, float]:
    R = s1.RADII_BY_TYPE[atype]
    m = (4.0 / 3.0) * math.pi * R ** 3 * s1.RHO_BY_TYPE[atype]
    return R, m, 0.4 * m * R * R


def _combined_dt(c: float, k: float, inertia: float) -> float:
    """Velocity-Verlet stability with damping c and stiffness k on inertia I: (w dt)^2 + 2 (c/I) dt <= 4.

    Root written as 4 / (a + sqrt(a^2 + 4b)) (a = c/I, b = k/I) to avoid cancellation; k = 0 gives 2/a.
    """
    a, b = c / inertia, k / inertia
    if a <= 0.0 and b <= 0.0:
        return math.inf
    return 4.0 / (a + math.sqrt(a * a + 4.0 * b))


def ag_rot_damping_bound_us(n_bonds: int, s: float, lever: bool = True) -> float:
    """Rotational damping-only bound for a 60 nm Ag sphere with n type-4 bridges at multiplier s.

    lever=False is the Stage 5 registered criterion (sum gamma_r / I_Ag) dt < 2; lever=True adds the
    shear lever-arm term R_Ag^2 gamma_s (agy review WADB-P3-02).
    """
    R, _m, I = _mass_inertia(3)
    c4 = s2.BINDER_BOND_COEFF_1X[4]
    per_bond = max(c4[10], c4[11]) + (R * R * c4[9] if lever else 0.0)
    return 2.0 * I / (n_bonds * math.sqrt(s) * per_bond)


def dt_rule(
    atom_types: dict[int, int],
    bonds: Iterable[tuple[int, int, int]],
    scales: dict[int, float],
    exclude_ids: Iterable[int] = (),
    base_dt_us: float = BASE_DT_US,
    safety: float = DT_SAFETY,
) -> dict[str, Any]:
    """Registered dt rule (registration §6-1) from the actual bonded data.

    Per free sphere i, sums over its bonds b (scaled coefficients: stiffness x s, damping x sqrt(s)):
      rotation:    c = max(gamma_r, gamma_t) + R_i^2 gamma_s      k = max(K_b, K_t) + R_i^2 K_s
      translation: c = max(gamma_n, gamma_s)                       k = max(K_r, K_s)
    bound_i = min over the two channels of 4 / (a + sqrt(a^2 + 4 b)), a = c/I (or m), b = k/I (or m).
    dt = base / m with the smallest integer m >= 1 such that dt <= safety x min_i bound_i.
    Conservative variant (report only): lever max(R_i, (R_i + R_j)/2), neighbour counter-moving
    (factor 1 + sqrt(I_i / I_j) or 1 + sqrt(m_i / m_j)).
    """
    excl = set(exclude_ids)
    acc: dict[int, list[float]] = {}
    for bt, a1, a2 in bonds:
        if bt in (3, 4):
            if bt not in scales:
                raise ValueError(f"scale for bond type {bt} missing")
            scale = float(scales[bt])
        else:
            scale = 1.0
        v = s2.binder_bond_coeff_values(bt, scale)
        kr, ks, kt, kb = v[0], v[1], v[2], v[3]
        gn, gs, gr, gt = v[8], v[9], v[10], v[11]
        for i, j in ((a1, a2), (a2, a1)):
            if i in excl:
                continue
            Ri, mi, Ii = _mass_inertia(atom_types[i])
            Rj, mj, Ij = _mass_inertia(atom_types[j])
            a = acc.setdefault(i, [0.0] * 8 + [0.0])
            a[0] += max(gr, gt) + Ri * Ri * gs
            a[1] += max(kb, kt) + Ri * Ri * ks
            a[2] += max(gn, gs)
            a[3] += max(kr, ks)
            lev = max(Ri, 0.5 * (Ri + Rj))
            g_rot, g_tr = 1.0 + math.sqrt(Ii / Ij), 1.0 + math.sqrt(mi / mj)
            a[4] += g_rot * (max(gr, gt) + lev * lev * gs)
            a[5] += g_rot * (max(kb, kt) + lev * lev * ks)
            a[6] += g_tr * max(gn, gs)
            a[7] += g_tr * max(kr, ks)
            a[8] += 1.0
    if not acc:
        raise ValueError("no bonded free atom")
    best = (math.inf, -1)
    best_damp = (math.inf, -1)
    cons = math.inf
    ag_max = 0
    for i, a in acc.items():
        _R, m, I = _mass_inertia(atom_types[i])
        b_i = min(_combined_dt(a[0], a[1], I), _combined_dt(a[2], a[3], m))
        if b_i < best[0]:
            best = (b_i, i)
        d_i = 2.0 * I / a[0] if a[0] > 0 else math.inf
        if d_i < best_damp[0]:
            best_damp = (d_i, i)
        cons = min(cons, _combined_dt(a[4], a[5], I), _combined_dt(a[6], a[7], m))
        if atom_types[i] == 3:
            ag_max = max(ag_max, int(a[8]))
    bound, i_min = best
    step_mult = max(1, math.ceil(base_dt_us / (safety * bound) * (1.0 - 1e-12)))
    dt = base_dt_us / step_mult
    return {
        "scales": {str(k): float(v) for k, v in sorted(scales.items())},
        "base_dt_us": base_dt_us,
        "safety": safety,
        "bound_us": bound,
        "argmin_atom": i_min,
        "argmin_type": atom_types[i_min],
        "argmin_n_bonds": int(acc[i_min][8]),
        "bound_damping_only_us": best_damp[0],
        "argmin_damping_only_atom": best_damp[1],
        "step_mult": int(step_mult),
        "dt_us": dt,
        "dt_over_bound": dt / bound,
        "conservative_bound_us": cons,
        "dt_over_conservative": dt / cons,
        "ag_max_bonds": ag_max,
        "n_atoms_considered": len(acc),
    }


def estimate_hours(step_mult: int, ms_per_step: tuple[float, float] = (2.3, 3.2),
                   phys_us: tuple[float, float] = (4.3, 12.9)) -> tuple[float, float]:
    """[estimate] wall hours = physical time / dt x cost per step (Stage 5 local-PC cost, 4 runs at once)."""
    dt = BASE_DT_US / step_mult
    lo = phys_us[0] / dt * ms_per_step[0] * 1e-3 / 3600.0
    hi = phys_us[1] / dt * ms_per_step[1] * 1e-3 / 3600.0
    return lo, hi


# ===================================================================================== break records
def u_break_by_type() -> dict[int, float]:
    """Radial break stretch f_rc / k_r per bond type (independent of the multiplier: both scale with s)."""
    out = {}
    for bt in (1, 2, 3, 4):
        v = s2.binder_bond_coeff_values(bt, 1.0)
        out[bt] = v[4] / v[0]
    return out


def collect_breaks(path: Path, phase: str, brk_every_steps: int) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Broken bonds from a store/local dump.  A row is valid if T - N <= t <= T (T = dump step, t = break step,
    N = record interval); other rows are stale (left in the fix from an earlier interval) and dropped.
    Repeated pairs (a bond reported twice) keep the first row."""
    names = [f"f_{s5.DIAG_BREAK_FIX_ID}[{k}]" for k in range(1, len(s5.DIAG_BREAK_ATTRS) + 1)]
    out: list[dict[str, Any]] = []
    seen: set[tuple[int, int]] = set()
    st = {"rows": 0, "stale": 0, "duplicate": 0, "snapshots": 0}
    for T, cols, rows in iter_local_dump(path):
        st["snapshots"] += 1
        i1, i2, it, ix, iy, iz = _col_index(cols, names, path)
        for r in rows:
            st["rows"] += 1
            a, b = int(round(float(r[i1]))), int(round(float(r[i2])))
            t = int(round(float(r[it])))
            if not (T - brk_every_steps <= t <= T):
                st["stale"] += 1
                continue
            pair = (min(a, b), max(a, b))
            if pair in seen:
                st["duplicate"] += 1
                continue
            seen.add(pair)
            out.append({"pair": pair, "t": t, "x": float(r[ix]), "y": float(r[iy]), "z": float(r[iz]),
                        "T": T, "phase": phase})
    return out, st


def classify_breaks(
    breaks_by_phase: dict[str, list[dict[str, Any]]],
    bond_dump_by_phase: dict[str, Path],
    pair_type: dict[tuple[int, int], int],
    u_break: dict[int, float] | None = None,
    rho_min: float = RHO_MIN,
) -> dict[str, Any]:
    """Compression / tension / unresolved class of every broken bond (registration §5-2).

    The bond state is the last bond/local record strictly before the break step: delta = dist - r0
    (b1 = r0).  rho = |delta| / u_break.  rho >= rho_min: compression (delta < 0) or tension (delta > 0);
    otherwise unresolved; no record = no_record.  Phases are read in the order eq -> pull; a pair already
    broken in an earlier phase is counted as a cross-phase duplicate and dropped.
    """
    ub = u_break or u_break_by_type()
    phases = [p for p in ("eq", "pull") if p in breaks_by_phase]
    counts = {p: {str(t): {c: 0 for c in BREAK_CLASSES} for t in (1, 2, 3, 4)} for p in phases}
    records: list[dict[str, Any]] = []
    seen: set[tuple[int, int]] = set()
    dup_across = 0
    type_mismatch = 0
    for phase in phases:
        kept = []
        for b in sorted(breaks_by_phase[phase], key=lambda r: (r["t"], r["pair"])):
            pair = tuple(b["pair"])
            if pair in seen:
                dup_across += 1
                continue
            seen.add(pair)
            kept.append(b)
        last: dict[tuple[int, int], tuple[int, float, float, int]] = {}
        path = bond_dump_by_phase.get(phase)
        it = iter_local_dump(path) if path is not None and path.exists() else iter(())
        pending = next(it, None)
        prev_step = None
        idx = None
        for b in kept:
            while pending is not None and pending[0] < b["t"]:
                step, cols, rows = pending
                if step != prev_step:
                    idx = _col_index(cols, ["c_bprop_d[1]", "c_bprop_d[2]", "c_bprop_d[3]", "c_bloc_d[1]",
                                            "c_bloc_d[2]"], path)
                    for r in rows:
                        x1, x2 = int(round(float(r[idx[0]]))), int(round(float(r[idx[1]])))
                        bt = int(round(float(r[idx[2]])))
                        if bt > 0:
                            last[(min(x1, x2), max(x1, x2))] = (step, float(r[idx[3]]), float(r[idx[4]]), bt)
                prev_step = step
                pending = next(it, None)
            pair = tuple(b["pair"])
            rec = last.get(pair)
            btype = pair_type.get(pair, rec[3] if rec else 0)
            if rec is not None and rec[3] != btype:
                type_mismatch += 1
            if rec is None or btype not in ub:
                cls, lag, delta, rho = "no_record", None, None, None
            else:
                delta = rec[1] - rec[2]
                rho = abs(delta) / ub[btype]
                if rho >= rho_min and delta < 0.0:
                    cls = "compression"
                elif rho >= rho_min and delta > 0.0:
                    cls = "tension"
                else:
                    cls = "unresolved"
                lag = b["t"] - rec[0]
            records.append({"pair": list(pair), "btype": btype, "phase": phase, "t": b["t"],
                            "rec_step": rec[0] if rec else None, "lag_steps": lag, "delta_um": delta,
                            "rho_r": rho, "x": b.get("x"), "y": b.get("y"), "z": b.get("z"), "class": cls})
            if str(btype) in counts[phase]:
                counts[phase][str(btype)][cls] += 1
    shares: dict[str, dict[str, dict[str, float | None]]] = {}
    for p in phases:
        shares[p] = {}
        for t, c in counts[p].items():
            n = sum(c.values())
            res = c["compression"] + c["tension"]
            shares[p][t] = {
                "n": n,
                "compression_of_resolved": (c["compression"] / res) if res else None,
                "unresolved_or_no_record": ((c["unresolved"] + c["no_record"]) / n) if n else None,
            }
    return {"breaks": records, "counts": counts, "shares": shares, "duplicates_across_phases": dup_across,
            "type_mismatch": type_mismatch, "rho_min": rho_min, "basis": "last bond/local record before the break step"}


def summarize_skeleton(phase_paths: list[tuple[str, Path]], ref: dict[int, dict[str, float]] = SKELETON_REF) -> dict[str, Any]:
    """Largest VGCF skeleton bond forces (types 1, 2) from the skeleton dumps (registration §6-3).

    Radial elastic force F_r = K_r (dist - r0); total force from b5..b7 (incl. damping); shear = the part of
    the total force normal to the bond vector (dx, dy, dz).  Index = |F_r|/F_cr + F_shear/F_cs against the
    Stage 6 B reference levels and against the deck's own thresholds (torques not logged).
    """
    kr, fcr, fcs = {}, {}, {}
    for bt in (1, 2):
        v = s2.binder_bond_coeff_values(bt, 1.0)
        kr[bt], fcr[bt], fcs[bt] = v[0], v[4], v[5]
    names = ["c_bprop_sk[1]", "c_bprop_sk[2]", "c_bprop_sk[3]"] + [f"c_bloc_sk[{k}]" for k in range(1, 9)]
    by_type: dict[str, dict[str, Any]] = {}
    for bt in (1, 2):
        by_type[str(bt)] = {"n_rows": 0, "max_abs_fr_el_nN": 0.0, "max_abs_fr_el_sign": None, "max_abs_fr_el_at": None,
                            "max_total_nN": 0.0, "max_shear_nN": 0.0, "max_ref_index": 0.0, "max_deck_index": 0.0,
                            "ref_Fcr_nN": ref[bt]["Fcr"], "ref_Fcs_nN": ref[bt]["Fcs"]}
    missing = []
    for phase, path in phase_paths:
        if not path.exists():
            missing.append(str(path.name))
            continue
        for step, cols, rows in iter_local_dump(path):
            idx = _col_index(cols, names, path)
            for r in rows:
                v = [float(r[k]) for k in idx]
                bt = int(round(v[2]))
                if bt not in (1, 2):
                    continue
                dist, b1, dx, dy, dz, fx, fy, fz = v[3:11]
                fr = kr[bt] * (dist - b1)
                fmag = math.sqrt(fx * fx + fy * fy + fz * fz)
                rn = math.sqrt(dx * dx + dy * dy + dz * dz)
                fpar = (fx * dx + fy * dy + fz * dz) / rn if rn > 0.0 else 0.0
                fsh = math.sqrt(max(0.0, fmag * fmag - fpar * fpar))
                e = by_type[str(bt)]
                e["n_rows"] += 1
                if abs(fr) > e["max_abs_fr_el_nN"]:
                    e["max_abs_fr_el_nN"] = abs(fr)
                    e["max_abs_fr_el_sign"] = "tension" if fr > 0 else "compression"
                    e["max_abs_fr_el_at"] = {"phase": phase, "step": step, "pair": [int(v[0]), int(v[1])]}
                e["max_total_nN"] = max(e["max_total_nN"], fmag)
                e["max_shear_nN"] = max(e["max_shear_nN"], fsh)
                e["max_ref_index"] = max(e["max_ref_index"], abs(fr) / ref[bt]["Fcr"] + fsh / ref[bt]["Fcs"])
                e["max_deck_index"] = max(e["max_deck_index"], abs(fr) / fcr[bt] + fsh / fcs[bt])
    for e in by_type.values():
        e["ref_exceeded"] = e["max_ref_index"] >= 1.0
        e["deck_threshold_reached"] = e["max_deck_index"] >= 1.0
    return {
        "by_type": by_type,
        "ref_exceeded_any": any(e["ref_exceeded"] for e in by_type.values()),
        "deck_threshold_reached_any": any(e["deck_threshold_reached"] for e in by_type.values()),
        "missing_files": missing,
        "reference": "Stage 6 B input break levels (scripts/carbon_peel_stage6b_fcr_sweep_run.py); torques not logged",
    }


def _quantile(sorted_vals: list[float], q: float) -> float:
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    pos = q * (len(sorted_vals) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def break_heights(
    breaks: list[dict[str, Any]],
    pair_type: dict[tuple[int, int], int],
    z_int_eq: float,
    z_grip_cut0: float,
    v_pull_um_per_us: float,
    dt_us: float,
) -> dict[str, dict[str, Any]]:
    """Pull-phase break heights per bond type: z (bond centre at the break, store/local) above the interface
    reference z_int_eq, and the share within GRIP_BAND_UM of the moving grip boundary z_grip0 + v dt t."""
    out: dict[str, dict[str, Any]] = {}
    for bt in (1, 2, 3, 4):
        sel = [b for b in breaks if b.get("phase") == "pull" and pair_type.get(tuple(b["pair"])) == bt
               and b.get("z") is not None]
        zs = sorted(b["z"] - z_int_eq for b in sel)
        grip = [abs(b["z"] - (z_grip_cut0 + v_pull_um_per_us * dt_us * b["t"])) <= GRIP_BAND_UM for b in sel]
        out[str(bt)] = {
            "n": len(sel),
            "median_z_above_interface_um": _quantile(zs, 0.5) if zs else None,
            "p10_z_above_interface_um": _quantile(zs, 0.1) if zs else None,
            "p90_z_above_interface_um": _quantile(zs, 0.9) if zs else None,
            "grip_band_fraction": (sum(grip) / len(grip)) if grip else None,
        }
    return out


def grip_fraction(atoms_key_path: Path, z_grip_cut: float) -> dict[str, Any]:
    """Share of Ag-C atoms (types 2, 3) inside the top grip at the pull start (z >= z_grip_cut)."""
    first, _last = s1.parse_last_and_first_atoms(atoms_key_path)
    agc = [z for (t, z) in first.values() if t in (2, 3)]
    n_grip = sum(1 for z in agc if z >= z_grip_cut)
    return {"n_agc": len(agc), "n_agc_grip": n_grip, "f_grip": (n_grip / len(agc)) if agc else None,
            "z_grip_cut_um": z_grip_cut}


# ==================================================================================== monitors / PST
def parse_thermo_blocks(stdout: str) -> list[dict[str, Any]]:
    """Thermo blocks (header 'Step ...' to 'Loop time'); rows = lines that parse fully as floats."""
    blocks: list[dict[str, Any]] = []
    cur: dict[str, Any] | None = None
    for ln in stdout.splitlines():
        toks = ln.split()
        if toks and toks[0] == "Step":
            cur = {"cols": toks, "rows": [], "warnings": []}
            blocks.append(cur)
            continue
        if cur is None:
            continue
        if ln.startswith("Loop time"):
            cur = None
            continue
        if ln.lstrip().startswith("WARNING"):
            cur["warnings"].append(ln.strip())
            continue
        if len(toks) == len(cur["cols"]):
            try:
                cur["rows"].append([float(t) for t in toks])
            except ValueError:
                pass
    return blocks


def numerics_monitor(stdout: str, dt_us: float) -> dict[str, Any]:
    """Runtime monitor: every diag thermo row finite, max|omega| dt and max|v| dt under the PST limits."""
    blocks = [b for b in parse_thermo_blocks(stdout) if "c_wmax_d" in b["cols"] and "c_vmax_d" in b["cols"]]
    reasons: list[str] = []
    if not blocks:
        return {"suspect": True, "reasons": ["no diag thermo columns (c_wmax_d / c_vmax_d)"],
                "max_omega_dt_rad": None, "max_v_dt_um": None, "n_rows": 0}
    w_max = v_max = 0.0
    n = 0
    nonfinite = 0
    for b in blocks:
        iw, iv = b["cols"].index("c_wmax_d"), b["cols"].index("c_vmax_d")
        for r in b["rows"]:
            n += 1
            if not all(math.isfinite(x) for x in r):
                nonfinite += 1
                continue
            w_max, v_max = max(w_max, r[iw]), max(v_max, r[iv])
    if n == 0:
        reasons.append("diag thermo block without rows")
    if nonfinite:
        reasons.append(f"{nonfinite} thermo rows not finite")
    if w_max * dt_us > PST_MAX_OMEGA_DT_RAD:
        reasons.append(f"max|omega| dt = {w_max * dt_us:.3e} rad > {PST_MAX_OMEGA_DT_RAD}")
    if v_max * dt_us > PST_MAX_V_DT_UM:
        reasons.append(f"max|v| dt = {v_max * dt_us:.3e} um > {PST_MAX_V_DT_UM}")
    return {"suspect": bool(reasons), "reasons": reasons, "max_omega_dt_rad": w_max * dt_us,
            "max_v_dt_um": v_max * dt_us, "n_rows": n}


def _state_tokens(stdout: str, tag: str) -> dict[str, float]:
    out: dict[str, float] = {}
    for ln in stdout.splitlines():
        if ln.startswith(tag + " "):
            for tok in ln.split()[1:]:
                if "=" in tok:
                    k, v = tok.split("=", 1)
                    try:
                        out[k] = float(v)
                    except ValueError:
                        out[k] = math.nan
    return out


def evaluate_pst(rc: int, stdout: str, stderr: str, dt_us: float, max_breaks: int = PST_MAX_BREAKS) -> dict[str, Any]:
    """Pre-stability test verdict (registration §6-2): P1 clean exit, P2 no runaway, P3 few breaks."""
    reasons: list[str] = []
    if rc != 0:
        reasons.append(f"P1 rc={rc}")
    errs = [ln.strip() for ln in (stdout + "\n" + stderr).splitlines() if ln.lstrip().startswith("ERROR")]
    if errs:
        reasons.append(f"P1 ERROR line: {errs[0][:120]}")
    st = _state_tokens(stdout, "STATE_BOND_EQ")
    n_breaks = None
    if "nb_pre" not in st or "nb_post" not in st:
        reasons.append("P1 no STATE_BOND_EQ line")
    else:
        n_breaks = int(round(st["nb_pre"])) - int(round(st["nb_post"]))
        if n_breaks > max_breaks:
            reasons.append(f"P3 {n_breaks} bonds broke during the test (> {max_breaks})")
    mon = numerics_monitor(stdout, dt_us)
    reasons += [f"P2 {r}" for r in mon["reasons"]]
    return {"pass": not reasons, "reasons": reasons, "max_omega_dt_rad": mon["max_omega_dt_rad"],
            "max_v_dt_um": mon["max_v_dt_um"], "n_breaks_pst": n_breaks, "n_thermo_rows": mon["n_rows"],
            "limits": {"omega_dt_rad": PST_MAX_OMEGA_DT_RAD, "v_dt_um": PST_MAX_V_DT_UM, "breaks": max_breaks}}


# ====================================================================================== two-sphere
def build_twosphere_deck(case: str, s4: float, step_mult: int) -> str:
    """Two bonded Ag spheres (type-4 bridge at s4) + one CNF skeleton pair, prescribed motion only.

    C1 / C2: nothing moves during an 'eq' segment, then the Ag pair is pulled apart / pushed together by
    1.5 u_break in the pull segment.  C3: the pull apart happens in the 'eq' segment; the pull segment is
    static (a stale store/local row, if LAMMPS leaves one, must be dropped).  Uses the same diagnostic
    command blocks as the main deck.
    """
    if case not in TWOSPHERE_CASES:
        raise ValueError(f"unknown case {case}")
    d = s5.diag_settings(DIAG, step_mult)
    dt = BASE_DT_US / step_mult
    n_move = 20 * d["bond_every"]
    c4 = s2.BINDER_BOND_COEFF_1X[4]
    u_c = c4[4] / c4[0]
    v = 1.5 * u_c / (n_move * dt)
    eq_case = case == "C3_tension_eq"
    n_eq, n_pull = (n_move, 2 * d["bond_every"]) if eq_case else (2 * d["bond_every"], n_move)
    v_eq = v if eq_case else 0.0
    v_pull = {"C1_tension_pull": v, "C2_compression_pull": -v, "C3_tension_eq": 0.0}[case]
    r_ag, r_cnf = s1.RADII_BY_TYPE[3], s1.RADII_BY_TYPE[1]
    ptbl = s2.build_pair_table_custom(0.332, 0.493, 5.0, 20.0, 20.0)
    pair = s2.pair_coeff_block_custom(ptbl, 1.0, binder_scale_t3=S3, binder_scale_t4=s4,
                                      bond_style_suffix=s5.diag_store_local_suffix(d))
    return f"""# WBSB two-sphere classifier check {case} (s4={s4:g}, step_mult={step_mult}) — {REGISTRATION}
units micro
dimension 3
boundary p p f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff 0.55
special_bonds lj/coul 1.0 1.0 1.0

region box block 0.0 2.0 0.0 2.0 -0.25 2.0
create_box 3 box bond/types 4 extra/bond/per/atom 8 extra/special/per/atom 16
create_atoms 3 single 0.5 0.5 1.0
create_atoms 3 single 0.5 0.5 {1.0 + 2.0 * r_ag:.8f}
create_atoms 1 single 1.5 1.5 0.5
create_atoms 1 single 1.5 1.5 {0.5 + 2.0 * r_cnf:.8f}
set atom 1 diameter {2.0 * r_ag:.8f} density {s1.RHO_BY_TYPE[3]:.6f}
set atom 2 diameter {2.0 * r_ag:.8f} density {s1.RHO_BY_TYPE[3]:.6f}
set atom 3 diameter {2.0 * r_cnf:.8f} density {s1.RHO_BY_TYPE[1]:.6f}
set atom 4 diameter {2.0 * r_cnf:.8f} density {s1.RHO_BY_TYPE[1]:.6f}
set group all quat 1 0 0 0

group cnf_grp type 1
group agc_grp type 2 3
group g1 id 1
group g2 id 2
group gsk id 3 4

{pair}

neighbor 0.15 bin
neigh_modify delay 0 every 1 check yes

create_bonds single/bond 4 1 2
create_bonds single/bond 1 3 4

compute nb_at all nbond/atom
compute nb_tot all reduce sum c_nb_at
variable nb_live equal "0.5 * c_nb_tot"

{s5.diag_compute_block()}

timestep {dt:.8e}
velocity all set 0.0 0.0 0.0
fix fm1 g1 move linear 0.0 0.0 0.0
fix fsk gsk move linear 0.0 0.0 0.0
fix fm2 g2 move linear 0.0 0.0 {v_eq:.8f}
thermo {d['thermo_every']}
thermo_style custom {s5.DIAG_EQ_THERMO_COLS}
run 0
{s5.diag_dump_block("eq", d)}
run {n_eq}
{s5.diag_undump_block("eq")}
unfix fm2
reset_timestep 0
{s5.diag_dump_block("pull", d)}
fix fm2 g2 move linear 0.0 0.0 {v_pull:.8f}
run {n_pull}
print "TWOSPHERE_DONE nb=$(v_nb_live)"
"""


def evaluate_twosphere(case: str, run_dir: Path, rc: int, stdout: str, step_mult: int) -> dict[str, Any]:
    """Pass = exactly one valid break of pair (1, 2) (type 4) in the expected phase with the expected class,
    skeleton pair present and unloaded, one bond left at the end."""
    d = s5.diag_settings(DIAG, step_mult)
    reasons: list[str] = []
    if rc != 0:
        reasons.append(f"rc={rc}")
    done = _state_tokens(stdout, "TWOSPHERE_DONE")
    if done.get("nb") is None or int(round(done["nb"])) != 1:
        reasons.append(f"bonds left at the end = {done.get('nb')} (expected 1)")
    brks: dict[str, list[dict[str, Any]]] = {}
    stats: dict[str, Any] = {}
    for ph in ("eq", "pull"):
        p = run_dir / f"breaks_{ph}.dump"
        if not p.exists():
            reasons.append(f"missing {p.name}")
            brks[ph] = []
            continue
        brks[ph], stats[ph] = collect_breaks(p, ph, d["brk_every"])
    cls = classify_breaks(brks, {ph: run_dir / f"bonds_{ph}.dump" for ph in ("eq", "pull")}, TWOSPHERE_PAIR_TYPE)
    exp_phase = "eq" if case == "C3_tension_eq" else "pull"
    exp_class = "compression" if case == "C2_compression_pull" else "tension"
    if len(cls["breaks"]) != 1:
        reasons.append(f"{len(cls['breaks'])} valid breaks (expected 1)")
    else:
        b = cls["breaks"][0]
        if b["pair"] != [1, 2] or b["btype"] != 4 or b["phase"] != exp_phase or b["class"] != exp_class:
            reasons.append(f"break {b['pair']} type {b['btype']} {b['phase']} {b['class']} "
                           f"(expected [1, 2] type 4 {exp_phase} {exp_class})")
    sk = summarize_skeleton([(ph, run_dir / f"skel_{ph}.dump") for ph in ("eq", "pull")])
    if sk["by_type"]["1"]["n_rows"] < 1:
        reasons.append("skeleton bond missing from the skeleton dumps")
    if sk["by_type"]["1"]["max_abs_fr_el_nN"] > 1.0e-3:
        reasons.append(f"static skeleton bond loaded: {sk['by_type']['1']['max_abs_fr_el_nN']:.3e} nN")
    return {"case": case, "pass": not reasons, "reasons": reasons, "breaks": cls["breaks"], "stats": stats,
            "stale_rows": sum(s.get("stale", 0) for s in stats.values())}


# ========================================================================================== decision
def decide_arm(
    stage5_res: dict[str, Any],
    f_grip: float | None,
    skeleton: dict[str, Any],
    t4_pull_shares: dict[str, Any],
    numerics: dict[str, Any],
    pst_fallback: bool,
    s4: float,
) -> dict[str, Any]:
    """Registered label + qualifiers for one arm (registration §5-4)."""
    loc = stage5_res["break_location"]
    frac = float(stage5_res["frac_agc_moved_up"])
    grip_limited = loc == "intralayer_AgC" and f_grip is not None and frac <= f_grip + GRIP_MARGIN
    if loc == "interlayer":
        label = "moved_to_interface"
    elif loc == "mixed_interlayer_AgC":
        label = "partly_moved_to_interface"
    elif loc == "intralayer_AgC":
        label = "grip_limited" if grip_limited else "not_moved"
    elif loc in ("intralayer_VGCF", "mixed_interlayer_VGCF"):
        label = "into_VGCF"
    else:
        label = "mixed"
    unusable: list[str] = []
    if skeleton.get("deck_threshold_reached_any"):
        unusable.append("skeleton reached its own deck threshold")
    if int(skeleton.get("skeleton_bonds_broken", 0)) > 0:
        unusable.append("a VGCF skeleton bond broke")
    if numerics.get("suspect"):
        unusable.append("numerics monitor: " + "; ".join(numerics.get("reasons", [])))
    q = [
        "one_x_assumption: 1x = our assumption (PVDF-like 8 MPa / 28 nm / 5 nm, SBR-like 5 MPa / 45 nm / 40 nm, "
        "45 C [unverified]); not a measured binder property",
        "one_seed: seed 101, one run per arm (development data)",
    ]
    if stage5_res.get("truncated"):
        q.append("truncated: force did not return to < 1 % of the peak — break location provisional")
    if skeleton.get("ref_exceeded_any"):
        q.append("skeleton_reference: VGCF skeleton force reached the Stage 6 B reference level — "
                 "result conditional on the unbreakable skeleton")
    comp = t4_pull_shares.get("compression_of_resolved")
    if comp is not None and comp >= COMPRESSION_SHARE_QUALIFIER:
        q.append(f"compression_mixed: {comp:.0%} of resolved Ag-C bridge breaks were compressive (frame average)")
    unres = t4_pull_shares.get("unresolved_or_no_record")
    if unres is not None and unres >= UNRESOLVED_SHARE_QUALIFIER:
        q.append(f"split_unresolved: {unres:.0%} of Ag-C bridge breaks have no resolved compression/tension class")
    if s4 > 10.0:
        q.append("model_response_only: bridge strength above the polymer card range — model-response test")
    if pst_fallback:
        q.append("pst_fallback: dt halved after a failed pre-stability test")
    return {"label": label, "break_location": loc, "grip_limited": grip_limited, "usable": not unusable,
            "unusable_reasons": unusable, "qualifiers": q}


def screen_summary(readouts: list[dict[str, Any]]) -> dict[str, Any]:
    """Screen statement over the three arms (registration §5-5)."""
    s4s = sorted(float(r["s4"]) for r in readouts)
    if s4s != [a[1] for a in ARMS]:
        raise ValueError(f"need exactly the arms {[a[1] for a in ARMS]}, got {s4s}")
    usable = {float(r["s4"]): r for r in readouts if r["decision"]["usable"]}
    moved = sorted(s for s, r in usable.items() if r["decision"]["label"] in MOVED_LABELS)
    s_star = moved[0] if moved else None
    non_mono = s_star is not None and any(
        s > s_star and r["decision"]["label"] not in MOVED_LABELS for s, r in usable.items())
    unusable = sorted(s for s in s4s if s not in usable)
    if s_star is None:
        verdict = "not_moved_up_to_30x" if not unusable else "inconclusive_unusable_arms"
    else:
        verdict = "moved_non_monotonic" if non_mono else "moved"
    return {"s_star": s_star, "non_monotonic": non_mono, "unusable_arms": unusable, "verdict": verdict,
            "labels": {f"{float(r['s4']):g}": r["decision"]["label"] for r in readouts},
            "baseline_x1": f"{STAGE5_PAIR_CASE} break_location (Stage 5 record)"}


def stage5_pairing_expected() -> dict[str, Any]:
    """Bridge counts + break location of the Stage 5 mold s101 1x arm (only those fields are read)."""
    d = json.loads(STAGE5_SUMMARY.read_text(encoding="utf-8"))
    run = next(r for r in d["runs"] if r.get("case_id") == STAGE5_PAIR_CASE)
    return {"case_id": STAGE5_PAIR_CASE, "n_inter_bridges": run["binder_bridges_inter_added"],
            "n_agc_bridges": run["binder_bridges_agc_added"], "break_location": run["break_location"]}


# ============================================================================================ specs
def make_arm_spec(case_id: str, s4: float, step_mult: int, eq_cycles: int = 3) -> dict[str, Any]:
    """Option B arm spec = the Stage 5 mold s101 1x spec with the type-4 multiplier, dt rule and diagnostics."""
    bonded, _ = s5.build_stage5_specs()
    base = next(sp for sp in bonded if sp["case_id"] == STAGE5_PAIR_CASE)
    note = (f"W_ad 결합제 스크리닝 안 B — Ag-C 안 다리 (type 4) x{s4:g} · 계면 다리 (type 3) x1 · "
            f"1x = 우리 가정 (PVDF 꼴 8 MPa · 28 nm · 5 nm / SBR 꼴 5 MPa · 45 nm · 40 nm) · "
            f"몰드 150->20->0 시드 101 max_disp=1.20 um; {s5.MANDATORY_TAIL}")
    if s4 > 10.0:
        note += "; 모델 응답 시험 (고분자 물성 범위 밖)"
    spec = {k: base[k] for k in ("pressure_branch", "P_form_MPa", "P_oper_MPa", "mode", "binder", "seed",
                                 "velocity_mps", "max_disp_um", "W_scenario", "W_CC_Jm2", "W_AgC_Jm2",
                                 "W_label", "E_CB_GPa", "E_CNF_GPa")}
    if (spec["pressure_branch"], spec["seed"], spec["velocity_mps"], spec["max_disp_um"]) != (BRANCH, SEED, V_PULL_MPS, MAX_DISP_UM):
        raise AssertionError("Stage 5 base spec drifted from the registered settings")
    spec.update({"case_id": case_id, "supersedes": "none (new arm, option B)", "binder_scale": 1.0,
                 "binder_scale_t3": S3, "binder_scale_t4": float(s4), "step_mult": int(step_mult),
                 "eq_cycles": eq_cycles, "diag": dict(DIAG), "limits_note": note})
    return spec


# ============================================================================================ runner
def _run_lammps(lmp_bin: str, deck_name: str, run_dir: Path) -> tuple[int, str, str, float]:
    t0 = time.perf_counter()
    proc = subprocess.run([lmp_bin, "-log", "log.lammps", "-in", deck_name], cwd=str(run_dir),
                          capture_output=True, text=True)
    return proc.returncode, proc.stdout, proc.stderr, time.perf_counter() - t0


def run_in_dir(run_dir: Path, deck_name: str, deck_text: str, lmp_bin: str,
               allow_existing: tuple[str, ...] = ("bonded.data",)) -> tuple[int, str, str, float]:
    """Write the deck, run LAMMPS in run_dir, keep everything (stdout/stderr/meta too); never overwrite."""
    if run_dir.exists():
        extra = sorted(p.name for p in run_dir.iterdir() if p.name not in allow_existing)
        if extra:
            raise FileExistsError(f"{run_dir} already holds {extra[:5]} — refusing to overwrite raw outputs")
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / deck_name).write_text(deck_text, encoding="utf-8")
    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    rc, out, err, wall = _run_lammps(lmp_bin, deck_name, run_dir)
    (run_dir / "stdout.txt").write_text(out, encoding="utf-8")
    (run_dir / "stderr.txt").write_text(err, encoding="utf-8")
    _write_json(run_dir / "run_meta.json", {"deck": deck_name, "deck_sha256": hashlib.sha256(deck_text.encode()).hexdigest(),
                                            "lmp": lmp_bin, "rc": rc, "wall_s": round(wall, 2), "started_utc": started,
                                            "registration": REGISTRATION})
    return rc, out, err, wall


def record_env(lmp_bin: str) -> dict[str, Any]:
    """Binary sha256 + version / packages (lmp -h), code file sha256, python, git HEAD if available."""
    resolved = shutil.which(lmp_bin) or lmp_bin
    env: dict[str, Any] = {"lmp": lmp_bin, "lmp_resolved": resolved, "python": sys.version.split()[0],
                           "platform": platform.platform()}
    if Path(resolved).is_file():
        env["lmp_sha256"] = _sha256_file(Path(resolved))
        hp = subprocess.run([resolved, "-h"], capture_output=True, text=True, timeout=60)
        txt = hp.stdout or ""
        env["lmp_version_line"] = next((ln.strip() for ln in txt.splitlines() if ln.strip().startswith("LAMMPS")), None)
        pk: list[str] = []
        lines = txt.splitlines()
        for k, ln in enumerate(lines):
            if ln.strip().startswith("Installed packages"):
                for ln2 in lines[k + 1:]:
                    if not ln2.strip():
                        if pk:
                            break
                        continue
                    pk += ln2.split()
                break
        env["lmp_packages"] = pk
        missing = [p for p in ("BPM", "GRANULAR", "MOLECULE") if p not in pk]
        env["lmp_packages_missing"] = missing
    env["code_sha256"] = {p.name: _sha256_file(p) for p in (
        SCRIPT_DIR / "carbon_peel_stage1_run.py", SCRIPT_DIR / "carbon_peel_stage2_run.py",
        SCRIPT_DIR / "carbon_peel_stage5_p1_closure_run.py", Path(__file__).resolve())}
    try:
        env["git_head"] = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(REPO), capture_output=True,
                                         text=True, timeout=30).stdout.strip() or None
        env["git_dirty"] = bool(subprocess.run(["git", "status", "--porcelain"], cwd=str(REPO), capture_output=True,
                                               text=True, timeout=60).stdout.strip())
    except (OSError, subprocess.SubprocessError):
        env["git_head"] = None
    return env


def load_prep(pdir: Path) -> dict[str, Any]:
    for name in ("prep_states.json", "eq_zero.data", "pairs_zero.dump"):
        if not (pdir / name).is_file():
            raise FileNotFoundError(f"{pdir / name} missing")
    ptbl = s2.build_pair_table_custom(0.332, 0.493, 5.0, 20.0, 20.0)
    bed = s1.build_stage1_bed(seed=SEED, include_agc=True)
    _, touch = s2.parse_pairs_dump_custom(pdir / "pairs_zero.dump", bed["A_app_um2"], ptbl)
    return {"bed": bed, "states": json.loads((pdir / "prep_states.json").read_text(encoding="utf-8")),
            "eq_data_path": pdir / "eq_zero.data", "touch_pairs": touch}


def prep_stage(out: Path, lmp_bin: str, reuse_prep: Path | None, allow_unpaired: bool) -> dict[str, Any]:
    pdir = out / "prep"
    if (pdir / "prep_record.json").exists():
        raise FileExistsError(f"{pdir / 'prep_record.json'} exists — prep already done")
    pdir.mkdir(parents=True, exist_ok=True)
    rec: dict[str, Any] = {"registration": REGISTRATION, "env": record_env(lmp_bin)}
    if reuse_prep is not None:
        rec["source"] = "reused"
        rec["source_sha256"] = {}
        for name in ("prep_states.json", "eq_zero.data", "pairs_zero.dump"):
            src = reuse_prep / name
            rec["source_sha256"][name] = _sha256_file(src)
            shutil.copy2(src, pdir / name)
    else:
        rec["source"] = "remade"
        res = s2.prepare_eq_zero_for_bonds(BRANCH, P_FORM, P_OPER, SEED, lmp_bin, pdir, keep_stdout=True)
        _write_json(pdir / "prep_states.json", res["states"])
        rec["prep_wall_s"] = round(res["prep_wall_s"], 2)
    prep = load_prep(pdir)
    st = s2.inject_binder_bridges(prep["eq_data_path"], prep["touch_pairs"], pdir / "bonded_check.data")
    exp = stage5_pairing_expected()
    rec.update({"bridges": st, "stage5_expected": exp, "n_touch_pairs": len(prep["touch_pairs"]),
                "paired_with_stage5": (st["n_inter_bridges"], st["n_agc_bridges"]) == (exp["n_inter_bridges"], exp["n_agc_bridges"]),
                "file_sha256": {n: _sha256_file(pdir / n) for n in ("prep_states.json", "eq_zero.data", "pairs_zero.dump")}})
    _write_json(pdir / "prep_record.json", rec)
    if not rec["paired_with_stage5"] and not allow_unpaired:
        raise RuntimeError(f"bed bridges {st['n_inter_bridges']}/{st['n_agc_bridges']} != Stage 5 "
                           f"{exp['n_inter_bridges']}/{exp['n_agc_bridges']} — registration §3 (x1 control arm)")
    return rec


def plan_stage(out: Path) -> dict[str, Any]:
    prep = load_prep(out / "prep")
    pdir = out / "plan"
    pdir.mkdir(parents=True, exist_ok=True)
    bonded = pdir / "bonded_plan.data"
    st = s2.inject_binder_bridges(prep["eq_data_path"], prep["touch_pairs"], bonded)
    types, bonds = read_data_atoms_bonds(bonded)
    excl = prep["bed"]["bot_grip_ids"]
    arms = {}
    for case_id, s4 in ARMS:
        r = dt_rule(types, bonds, {3: S3, 4: s4}, exclude_ids=excl)
        lo, hi = estimate_hours(r["step_mult"])
        arms[case_id] = {"s4": s4, "dt_rule": r, "est_hours": [round(lo, 2), round(hi, 2)]}
    cal = {}
    for tag, sc, dt_used in (("stage5_x1", 1.0, 5.0e-6), ("stage5_x10", 10.0, 1.0e-6)):
        r = dt_rule(types, bonds, {3: sc, 4: sc}, exclude_ids=excl)
        cal[tag] = {"bound_us": r["bound_us"], "stage5_dt_us": dt_used, "stage5_dt_over_bound": dt_used / r["bound_us"],
                    "argmin_n_bonds": r["argmin_n_bonds"], "ag_max_bonds": r["ag_max_bonds"]}
    plan = {"registration": REGISTRATION, "bridges": st, "bonded_sha256": _sha256_file(bonded), "arms": arms,
            "calibration": cal}
    _write_json(out / "plan.json", plan)
    return plan


def _plan(out: Path) -> dict[str, Any]:
    p = out / "plan.json"
    if not p.exists():
        raise FileNotFoundError("plan.json missing — run 'plan' first")
    return json.loads(p.read_text(encoding="utf-8"))


def twosphere_stage(out: Path, lmp_bin: str) -> dict[str, Any]:
    plan = _plan(out)
    results = []
    for case_id, s4 in ARMS:
        m = plan["arms"][case_id]["dt_rule"]["step_mult"]
        for case in TWOSPHERE_CASES:
            rd = out / "twosphere" / f"{case_id}__{case}"
            rc, o, e, _w = run_in_dir(rd, "in.twosphere", build_twosphere_deck(case, s4, m), lmp_bin)
            v = evaluate_twosphere(case, rd, rc, o, m)
            v.update({"case_id": case_id, "s4": s4, "step_mult": m})
            results.append(v)
    rec = {"registration": REGISTRATION, "pass": all(r["pass"] for r in results), "results": results}
    _write_json(out / "twosphere_record.json", rec)
    return rec


def _arm_bonded(run_dir: Path, prep: dict[str, Any]) -> dict[str, int]:
    run_dir.mkdir(parents=True, exist_ok=True)
    if (run_dir / "bonded.data").exists():
        raise FileExistsError(f"{run_dir / 'bonded.data'} exists — refusing to overwrite")
    return s2.inject_binder_bridges(prep["eq_data_path"], prep["touch_pairs"], run_dir / "bonded.data")


def pst_stage(out: Path, lmp_bin: str, workers: int) -> dict[str, Any]:
    plan = _plan(out)
    prep = load_prep(out / "prep")
    ptbl = s2.build_pair_table_custom(0.332, 0.493, 5.0, 20.0, 20.0)

    def one(case_id: str, s4: float) -> dict[str, Any]:
        attempts = []
        m = plan["arms"][case_id]["dt_rule"]["step_mult"]
        for k, mult in enumerate((m, 2 * m)):
            rd = out / "pst" / (case_id if k == 0 else f"{case_id}_dthalf")
            _arm_bonded(rd, prep)
            spec = make_arm_spec(case_id, s4, mult, eq_cycles=1)
            deck = s5.build_bonded_pull_deck(spec, prep["bed"], ptbl, eq_only=True)
            rc, o, e, w = run_in_dir(rd, "in.pst", deck, lmp_bin)
            v = evaluate_pst(rc, o, e, BASE_DT_US / mult)
            v.update({"step_mult": mult, "dir": rd.name, "wall_s": round(w, 2)})
            attempts.append(v)
            if v["pass"]:
                break
        ok = attempts[-1]["pass"]
        return {"s4": s4, "pass": ok, "step_mult_final": attempts[-1]["step_mult"] if ok else None,
                "fallback_used": ok and len(attempts) > 1, "attempts": attempts}

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(one, cid, s4): cid for cid, s4 in ARMS}
        res = {futs[f]: f.result() for f in concurrent.futures.as_completed(futs)}
    rec = {"registration": REGISTRATION, "arms": res}
    _write_json(out / "pst_record.json", rec)
    return rec


def readout_arm(
    run_dir: Path,
    spec: dict[str, Any],
    bed: dict[str, Any],
    prep_states: dict[str, Any],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    bond_stats: dict[str, int],
    pair_type: dict[tuple[int, int], int],
    stdout: str,
    rc: int,
    wall_s: float,
    dt_us: float,
) -> dict[str, Any]:
    """All registered readouts of one kept run directory (registration §5); writes readout.json."""
    if rc != 0:
        raise RuntimeError(f"{run_dir}: LAMMPS rc={rc} — no readout of a failed run")
    eq_diag, eq_state = s5.bond_eq_diag(stdout, run_dir / "pairs_eq.dump", ptbl)
    res = s5.postprocess_stage5(spec, bed, ptbl, prep_states, run_dir, run_dir, wall_s,
                                bond_stats=bond_stats, eq_diag=eq_diag)
    d = s5.diag_settings(spec["diag"], spec["step_mult"])
    brk_eq, st_eq = collect_breaks(run_dir / "breaks_eq.dump", "eq", d["brk_every"])
    brk_pull, st_pull = collect_breaks(run_dir / "breaks_pull.dump", "pull", d["brk_every"])
    cls = classify_breaks({"eq": brk_eq, "pull": brk_pull},
                          {"eq": run_dir / "bonds_eq.dump", "pull": run_dir / "bonds_pull.dump"}, pair_type)
    skel = summarize_skeleton([("eq", run_dir / "skel_eq.dump"), ("pull", run_dir / "skel_pull.dump")])
    skel["skeleton_bonds_broken"] = sum(1 for b in cls["breaks"] if b["btype"] in (1, 2))
    z_int = eq_state["z_cnf_top"] - 0.10
    z_grip = eq_state["z_agc_top"] - 0.25
    heights = break_heights(cls["breaks"], pair_type, z_int, z_grip, float(spec["velocity_mps"]), dt_us)
    grip = grip_fraction(run_dir / "atoms_key.dump", z_grip)
    numerics = numerics_monitor(stdout, dt_us)
    decision = decide_arm(res, grip["f_grip"], skel, cls["shares"]["pull"]["4"], numerics,
                          bool(spec.get("pst_fallback", False)), float(spec["binder_scale_t4"]))
    rec = {
        "registration": REGISTRATION,
        "case_id": spec["case_id"], "s3": float(spec["binder_scale_t3"]), "s4": float(spec["binder_scale_t4"]),
        "step_mult": int(spec["step_mult"]), "dt_us": dt_us,
        "label": "DEVELOPMENT_DATA_ONLY · 1x = our assumption · not a measured binder property",
        "stage5_postprocess": res, "eq_state": eq_state,
        "breaks": {"counts": cls["counts"], "shares": cls["shares"], "stats": {"eq": st_eq, "pull": st_pull},
                   "duplicates_across_phases": cls["duplicates_across_phases"], "type_mismatch": cls["type_mismatch"],
                   "basis": cls["basis"], "per_break": cls["breaks"]},
        "break_heights": heights, "skeleton": skel, "grip": grip, "numerics": numerics, "decision": decision,
        "raw_sha256": {n: _sha256_file(run_dir / n) for n in RAW_FILES if (run_dir / n).is_file()},
    }
    _write_json(run_dir / "readout.json", rec)
    return rec


def run_stage(out: Path, lmp_bin: str, workers: int, only: list[str] | None, dthalf: list[str]) -> dict[str, Any]:
    plan = _plan(out)
    ts = json.loads((out / "twosphere_record.json").read_text(encoding="utf-8"))
    pst = json.loads((out / "pst_record.json").read_text(encoding="utf-8"))
    if not ts["pass"]:
        raise RuntimeError("two-sphere check did not pass — no main run (registration §6-4)")
    prep = load_prep(out / "prep")
    ptbl = s2.build_pair_table_custom(0.332, 0.493, 5.0, 20.0, 20.0)
    _write_json(out / f"env_run_{int(time.time())}.json", record_env(lmp_bin))

    def one(case_id: str, s4: float) -> dict[str, Any]:
        p = pst["arms"][case_id]
        if not p["pass"]:
            return {"case_id": case_id, "status": "skipped_pst_failed"}
        m = p["step_mult_final"]
        name = case_id
        if case_id in dthalf:
            m, name = 2 * m, f"{case_id}_dthalf"
        rd = out / "arms" / name
        bond_stats = _arm_bonded(rd, prep)
        spec = make_arm_spec(case_id, s4, m)
        spec["pst_fallback"] = bool(p["fallback_used"]) or case_id in dthalf
        rc, o, e, w = run_in_dir(rd, "in.wbsb", s5.build_bonded_pull_deck(spec, prep["bed"], ptbl), lmp_bin)
        if rc != 0:
            return {"case_id": case_id, "status": "failed", "rc": rc, "dir": rd.name}
        _types, bonds = read_data_atoms_bonds(rd / "bonded.data")
        rec = readout_arm(rd, spec, prep["bed"], prep["states"], ptbl, bond_stats, pair_type_map(bonds),
                          o, rc, w, BASE_DT_US / m)
        return {"case_id": case_id, "status": "done", "dir": rd.name, "label": rec["decision"]["label"],
                "usable": rec["decision"]["usable"]}

    arms = [(c, s) for c, s in ARMS if not only or c in only]
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(one, c, s): c for c, s in arms}
        res = {futs[f]: f.result() for f in concurrent.futures.as_completed(futs)}
    rec = {"registration": REGISTRATION, "plan_bonded_sha256": plan["bonded_sha256"], "arms": res}
    _write_json(out / f"run_record_{int(time.time())}.json", rec)
    return rec


def readout_stage(out: Path, dirname: str) -> dict[str, Any]:
    rd = out / "arms" / dirname
    prep = load_prep(out / "prep")
    meta = json.loads((rd / "run_meta.json").read_text(encoding="utf-8"))
    case_id = dirname.replace("_dthalf", "")
    s4 = dict(ARMS)[case_id]
    pst = json.loads((out / "pst_record.json").read_text(encoding="utf-8"))
    m = pst["arms"][case_id]["step_mult_final"] * (2 if dirname.endswith("_dthalf") else 1)
    spec = make_arm_spec(case_id, s4, m)
    spec["pst_fallback"] = bool(pst["arms"][case_id]["fallback_used"]) or dirname.endswith("_dthalf")
    _types, bonds = read_data_atoms_bonds(rd / "bonded.data")
    bond_stats = {"n_inter_bridges": sum(1 for b in bonds if b[0] == 3), "n_agc_bridges": sum(1 for b in bonds if b[0] == 4),
                  "total_bonds": len(bonds)}
    ptbl = s2.build_pair_table_custom(0.332, 0.493, 5.0, 20.0, 20.0)
    return readout_arm(rd, spec, prep["bed"], prep["states"], ptbl, bond_stats, pair_type_map(bonds),
                       (rd / "stdout.txt").read_text(encoding="utf-8"), int(meta["rc"]), float(meta["wall_s"]),
                       BASE_DT_US / m)


def screen_stage(out: Path, dirs: list[str] | None) -> dict[str, Any]:
    names = dirs or [c for c, _ in ARMS]
    recs = [json.loads((out / "arms" / n / "readout.json").read_text(encoding="utf-8")) for n in names]
    summ = screen_summary(recs)
    summ["registration"] = REGISTRATION
    summ["arms"] = {r["case_id"]: {"dir": n, "label": r["decision"]["label"], "usable": r["decision"]["usable"],
                                   "qualifiers": r["decision"]["qualifiers"]} for n, r in zip(names, recs)}
    _write_json(out / "screen_summary.json", summ)
    return summ


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("prep", "plan", "twosphere", "pst", "run", "readout", "screen"):
        p = sub.add_parser(name)
        p.add_argument("--out", required=True, type=Path)
        if name in ("prep", "twosphere", "pst", "run"):
            p.add_argument("--lmp", default="lmp_serial")
        if name in ("pst", "run"):
            p.add_argument("--workers", type=int, default=3)
        if name == "prep":
            p.add_argument("--reuse-prep", type=Path, default=None)
            p.add_argument("--allow-unpaired", action="store_true")
        if name == "run":
            p.add_argument("--only", nargs="*", default=None)
            p.add_argument("--dthalf", nargs="*", default=[])
        if name == "readout":
            p.add_argument("--dir", required=True)
        if name == "screen":
            p.add_argument("--dirs", nargs="*", default=None)
    a = ap.parse_args(argv)
    if a.cmd == "prep":
        r = prep_stage(a.out, a.lmp, a.reuse_prep, a.allow_unpaired)
        print(json.dumps({"paired_with_stage5": r["paired_with_stage5"], "bridges": r["bridges"]}, indent=2))
    elif a.cmd == "plan":
        r = plan_stage(a.out)
        for cid, v in r["arms"].items():
            dr = v["dt_rule"]
            print(f"{cid}: step_mult={dr['step_mult']} dt={dr['dt_us']:.3e} us bound={dr['bound_us']:.3e} "
                  f"(atom {dr['argmin_atom']} type {dr['argmin_type']} n={dr['argmin_n_bonds']}) est_h={v['est_hours']}")
        print(json.dumps(r["calibration"], indent=2))
    elif a.cmd == "twosphere":
        r = twosphere_stage(a.out, a.lmp)
        print(f"two-sphere pass={r['pass']}")
        for x in r["results"]:
            print(f"  {x['case_id']} {x['case']}: {'PASS' if x['pass'] else 'FAIL ' + '; '.join(x['reasons'])}")
    elif a.cmd == "pst":
        r = pst_stage(a.out, a.lmp, a.workers)
        for cid, v in r["arms"].items():
            print(f"{cid}: pass={v['pass']} step_mult={v['step_mult_final']} fallback={v['fallback_used']}")
    elif a.cmd == "run":
        r = run_stage(a.out, a.lmp, a.workers, a.only, a.dthalf)
        print(json.dumps(r["arms"], indent=2, ensure_ascii=False))
    elif a.cmd == "readout":
        r = readout_stage(a.out, a.dir)
        print(r["decision"]["label"], r["decision"]["usable"])
    elif a.cmd == "screen":
        r = screen_stage(a.out, a.dirs)
        print(json.dumps({k: r[k] for k in ("verdict", "s_star", "non_monotonic", "unusable_arms", "labels")}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
