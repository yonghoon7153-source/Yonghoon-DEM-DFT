#!/usr/bin/env python3
"""Per-grain lid load record for the locked 3D MPM program (record only: the physics is not touched).

DEVELOPMENT_DATA_ONLY.  Plan: docs/reviews/suyoung_3d_s202_grain_load_20261222/plan.md, notes: grain_load_notes.md there.

The locked program (scripts/suyoung_3d_am_benchmark.py) stays as it is, 0 bytes changed.  This tool reads its text, checks
the sha256 against the pin the Wave 1H tool holds, applies the named source changes below (INSERTIONS: nine one-line calls;
REPLACEMENTS: none), writes the result to a temporary file and runs it as a module.  A real file is needed because Taichi
reads the source of every kernel again by file name.  With the record off nothing is changed: the text that runs is the
locked text.

What is recorded
  every frame kept (a frame = the program's own averaging window of 20 substeps; kept: the last --load-frames loading
  frames before the hold, all hold frames, the unloading frames at which the program writes a trace row), per AM grain:
    lid load and floor load averaged over the substeps, material points that receive lid weight, summed lid weight,
    smallest distance to the lid and to the floor, centre; next to them the program's own SE and AM sums
  node census (loading: first and every --census-every-th frame; hold and unloading: every frame kept):
    nodes with one or more, exactly two, three or more active fields (the mass cut of the program's contact step) and nodes
    where two different grains of ONE colour field both have mass above that cut (AM and SE apart, AM pairs named), in the
    whole bed, in the two node layers under the lid and in the layers with lid weight
  optional: the full state (x, v, C, F, ids, lid) at the end of loading and / or of the hold

How the lid load of a grid node is given to a grain
  The program keeps one velocity per colour field at a node (the AM grains share a few colours) and the lid step changes it
  by dv.  Every bit of mass at that node gets this same dv, and G2P hands it to the material points with the weights they
  had in P2G.  So the momentum the lid takes from grain g at node n is m_gn * dv, m_gn = mass of g at the node: one grain
  at the node gets the whole node load, two grains of one colour share it by their mass there (such nodes are counted).

Checks at every recorded frame (bounds derived in program_sum_bound / mass_bound / split_bound, not guessed)
  program  sum over grains = the program's own AM lid (floor) sum, within the float32 rounding of the program's sums
  split    sum over grains = sum over the recorded nodes, within float64 rounding (nothing lost or counted twice)
  mass     material points seen here = the node masses P2G made, within the float32 rounding of P2G
  reach    a grain with a load is within reach of the lid (floor)
  contact  a grain with 1 % or more of the run's largest lid (floor) load has points at the lid (floor) in that frame
and at the end against the receipt: trace rows, end of loading and hold, grain centres (same grains, same order).
A failed check never stops the physics: the run ends, the head names the check and the exit code is 3.

Commands
  CHECK                                                pins, anchors, argument hashes of the four arms (no Taichi)
  SHOW_PATCH                                           unified diff locked program -> patched program
  RUN_ARM --arm NAME --out-dir DIR [--arch cuda|cpu] [record options]
  RUN [record options] -- RUN_3WAY ...                 any argument list of the locked program
  VERIFY --head FILE [--receipt FILE]                  read a record back and repeat all checks
  UNIT [--arch cpu|cuda]                               seconds-long known-answer test of the record kernels on the device
  record options: --record on|off  --load-frames N  --census-every N (0 = no census)  --full-state none|load_end|hold_end|both
Exit codes: 0 / 1 = the locked program's own code with a good record, 2 = refused before any work, 3 = record failed.
"""
import argparse
import ast
import atexit
import collections
import difflib
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import sys
import tempfile
import textwrap
import time
import types
from typing import Any, NamedTuple, Optional

import numpy as np

# No 'from __future__ import annotations' here: Taichi reads the argument annotations of its functions as objects.

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

SCHEMA = "suyoung3d_grain_load_v1"
LABEL = "DEVELOPMENT_DATA_ONLY / SUYOUNG3D_GRAIN_LOAD_RECORD"
LOCKED_PROGRAM_NAME = "suyoung_3d_am_benchmark.py"
#: The text the changes below were written for.  Must equal the pin of the Wave 1H tool (check_pins).
LOCKED_PROGRAM_SHA256 = "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de"
PATCHED_MODULE_NAME = "suyoung_3d_am_benchmark_grain_load"

STATUS_OK = "GRAIN_LOAD_OK"
STATUS_CHECK_FAILED = "GRAIN_LOAD_CHECK_FAILED"
STATUS_RECORD_ERROR = "GRAIN_LOAD_RECORD_ERROR"
STATUS_PROGRAM_EXCEPTION = "GRAIN_LOAD_PROGRAM_EXCEPTION"
STATUS_PARTIAL = "GRAIN_LOAD_PARTIAL_HOLD_DONE"
RC_REFUSED = 2
RC_RECORD_FAILED = 3
PHASES = ("load", "hold", "unload")
FULL_STATE_CHOICES = ("none", "load_end", "hold_end", "both")


class GrainLoadError(RuntimeError):
    """Refusal with a fixed code (args[0]); no path, no value of the run."""


class RecordOptions(NamedTuple):
    load_frames: int = 60          # loading frames kept before the hold
    census_every: int = 15         # node census in loading: frame 1 and every n-th (the program's own trace interval), 0 = none
    full_state: str = "none"       # one of FULL_STATE_CHOICES
    bin_points: int = 1024         # points per work item of the record loops (no effect on the numbers beyond rounding)

    def validate(self) -> "RecordOptions":
        for k in ("load_frames", "census_every", "bin_points"):
            n = getattr(self, k)
            if isinstance(n, bool) or not isinstance(n, int) or n < (1 if k == "bin_points" else 0):
                raise GrainLoadError(f"RECORD_OPTION_INVALID:{k}")
        if self.full_state not in FULL_STATE_CHOICES:
            raise GrainLoadError("RECORD_OPTION_INVALID:full_state")
        return self


# ---------------------------------------------------------------------------
# 1. The whole difference to the locked program: named source changes
# ---------------------------------------------------------------------------

class Insertion(NamedTuple):
    name: str
    where: str      # 'before' or 'after' the anchor
    anchor: str     # one whole line of the program, must occur exactly once
    line: str       # the one line put in


class Replacement(NamedTuple):
    """Another body for one function of the program.  None is used for the record: a replacement changes the physics."""
    name: str
    anchor: str        # the 'def' line of the function, must occur exactly once
    old_sha256: str    # sha256 of the function text it replaces ('def' line to its last line)
    new_text: str      # the new function: same name, same indentation


INSERTIONS: tuple[Insertion, ...] = (
    # fields and constants exist, kernels not yet compiled: build the record fields (the program's locals are only read)
    Insertion("attach", "after", "    init_F()",
              "    _gl = _grain_load_attach(locals())"),
    # inside substep_kernel, just before the two wall steps read the grid: note what they will take from each AM node
    Insertion("before_wall_step_3", "before", "        # 3. Pre-contact unilateral wall BC",
              "        _gl.wall_pass(0, z_lid, v_plate_z)"),
    Insertion("before_wall_step_7", "before", "        # 7. Final unilateral wall BC on MPM grid",
              "        _gl.wall_pass(1, z_lid, v_plate_z)"),
    # host loops: zero the frame sums where the program zeroes its own, read them where the program reads its own
    Insertion("load_frame_begin", "after", "        v_cur = v_slow if (two_stage_on and stage2_latched) else v_wall",
              "        _gl.frame_begin('load', z_lid)"),
    Insertion("load_frame_end", "after", "        ke_se_now = float(ke_se_step[None])",
              "        _gl.frame_end('load', fr, steps_load_done, z_lid, sub_n)"),
    Insertion("hold_frame_begin", "after", "            n_sub_h = min(sub_n, hold_steps_eff - steps_hold_done)",
              "            _gl.frame_begin('hold', z_lid)"),
    Insertion("hold_frame_end", "after", "            f_am_top_hold = pt_am / max(p_top_hold, 1e-12)",
              "            _gl.frame_end('hold', hold_fr_idx, steps_load_done + steps_hold_done, z_lid, n_sub_h)"),
    Insertion("unload_frame_begin", "after", "            rem_budget = max_unload_steps_eff - steps_unload_done",
              "            _gl.frame_begin('unload', z_lid)"),
    Insertion("unload_frame_end", "after",
              "            if fr == 1 or fr % int(trace_every_frames) == 0 or just_det or detach_stabilization_complete"
              " or steps_unload_done >= max_unload_steps_eff:",
              "                _gl.frame_end('unload', fr, steps_load_done + steps_hold_done + steps_unload_done, z_lid,"
              " n_sub_u)"),
)
REPLACEMENTS: tuple[Replacement, ...] = ()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_locked_text(path: Optional[Path] = None) -> str:
    """Text of the locked program; stops unless its bytes are the pinned ones."""
    raw = Path(path if path is not None else _THIS_DIR / LOCKED_PROGRAM_NAME).read_bytes()
    if hashlib.sha256(raw).hexdigest() != LOCKED_PROGRAM_SHA256:
        raise GrainLoadError("LOCKED_PROGRAM_SHA256_MISMATCH")
    return raw.decode("utf-8")


def _only_line(lines: list[str], wanted: str, code: str) -> int:
    at = [i for i, ln in enumerate(lines) if ln == wanted]
    if len(at) != 1:
        raise GrainLoadError(code)
    return at[0]


def function_text(text: str, anchor: str, name: str = "function") -> tuple[int, int, str]:
    """(first line, line after the last, text) of the function whose 'def' line is the anchor."""
    lines = text.split("\n")
    at = _only_line(lines, anchor, f"ANCHOR_COUNT_NOT_ONE:{name}")
    node = next((n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.FunctionDef) and n.lineno == at + 1), None)
    if node is None:
        raise GrainLoadError(f"ANCHOR_IS_NO_FUNCTION:{name}")
    return at, node.end_lineno, "\n".join(lines[at:node.end_lineno])


def apply_changes(text: str, insertions: tuple[Insertion, ...] = INSERTIONS,
                  replacements: tuple[Replacement, ...] = REPLACEMENTS) -> str:
    """Replacements first, then insertions; every anchor must be there exactly once, else stop with a fixed code."""
    for rep in replacements:
        a, b, old = function_text(text, rep.anchor, rep.name)
        if sha256_text(old) != rep.old_sha256:
            raise GrainLoadError(f"REPLACED_FUNCTION_TEXT_DIFFERS:{rep.name}")
        indent = len(rep.anchor) - len(rep.anchor.lstrip())
        try:
            new = ast.parse(textwrap.dedent(rep.new_text)).body
        except SyntaxError as exc:
            raise GrainLoadError(f"REPLACEMENT_IS_NOT_THE_SAME_FUNCTION:{rep.name}") from exc
        same = len(new) == 1 and isinstance(new[0], ast.FunctionDef) and f"def {new[0].name}(" in rep.anchor
        if not same or rep.new_text[:indent].strip() or rep.new_text[indent:indent + 4] != "def " or rep.new_text.endswith("\n"):
            raise GrainLoadError(f"REPLACEMENT_IS_NOT_THE_SAME_FUNCTION:{rep.name}")
        lines = text.split("\n")
        text = "\n".join(lines[:a] + rep.new_text.split("\n") + lines[b:])
    before = text
    lines = text.split("\n")
    for ins in insertions:
        at = _only_line(lines, ins.anchor, f"ANCHOR_COUNT_NOT_ONE:{ins.name}")
        if ins.where not in ("before", "after"):
            raise GrainLoadError(f"INSERTION_PLACE_INVALID:{ins.name}")
        lines.insert(at + (1 if ins.where == "after" else 0), ins.line)
    out = "\n".join(lines)
    if remove_insertions(out, insertions) != before:
        raise GrainLoadError("INSERTION_NOT_REVERSIBLE")
    return out


def remove_insertions(text: str, insertions: tuple[Insertion, ...] = INSERTIONS) -> str:
    """Take the inserted lines out again (each must be there exactly once)."""
    lines = text.split("\n")
    for ins in insertions:
        del lines[_only_line(lines, ins.line, f"INSERTED_LINE_COUNT_NOT_ONE:{ins.name}")]
    return "\n".join(lines)


def program_text(record: bool, path: Optional[Path] = None, replacements: tuple[Replacement, ...] = REPLACEMENTS) -> str:
    """The text that runs: record off and no replacement = the locked text itself."""
    text = read_locked_text(path)
    return apply_changes(text, INSERTIONS if record else (), replacements)


def check_pins() -> dict[str, str]:
    """Locked program = the text these changes belong to = the pin of the Wave 1H tool; helper files = their pins."""
    import suyoung_3d_wave1h as w1h  # noqa: PLC0415  (frozen, imported only)
    if w1h.WAVE1H_PRODUCER_SHA256.get(LOCKED_PROGRAM_NAME) != LOCKED_PROGRAM_SHA256:
        raise GrainLoadError("LOCKED_PROGRAM_PIN_DIFFERS_FROM_W1H_TOOL")
    read_locked_text()
    ok, got, errs = w1h.verify_pins_w1h()
    if not ok:
        raise GrainLoadError("PINNED_FILE_MISMATCH:" + ",".join(sorted(e.split(":")[-1] for e in errs)))
    got = dict(got)
    got["suyoung_3d_wave1h.py"] = sha256_file(_THIS_DIR / "suyoung_3d_wave1h.py")
    return got


def load_program(text: str, attach=None) -> types.ModuleType:
    """Run the program text as a module (never as __main__).

    The text goes to its own temporary file and is compiled under that name: Taichi fetches kernel sources by file name
    and line number, so compiling patched text under the locked file's name would silently hand it the wrong lines.
    """
    folder = tempfile.mkdtemp(prefix="suyoung3d_gl_")
    atexit.register(shutil.rmtree, folder, ignore_errors=True)
    src = os.path.join(folder, PATCHED_MODULE_NAME + ".py")
    with open(src, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    mod = types.ModuleType(PATCHED_MODULE_NAME)
    mod.__file__ = str(_THIS_DIR / LOCKED_PROGRAM_NAME)   # the program finds its helper modules from here
    if attach is not None:
        mod.__dict__["_grain_load_attach"] = attach
    sys.modules[PATCHED_MODULE_NAME] = mod
    exec(compile(text, src, "exec"), mod.__dict__)  # noqa: S102
    return mod


# ---------------------------------------------------------------------------
# 2. Arguments: the four arms, any RUN_3WAY list, the public form without folders
# ---------------------------------------------------------------------------

ARMS: tuple[str, ...] = (
    "w1g_m3_mu25_v0025_12c_s101",
    "w1g_m3_mu25_v0025_12c_s202",
    "w1h_m3_mu25_v0025_14c_s101",
    "w1h_m3_mu25_v0025_14c_s202",
)
_PATH_OPTIONS = ("--out", "--save-state")


def arm_args(arm: str, out_dir: Path, arch: str = "cuda") -> list[str]:
    """Exactly the RUN_3WAY argument list of the frozen Wave 1G / Wave 1H builders (relative output folder only)."""
    od = Path(out_dir)
    if od.is_absolute() or str(od).startswith("~") or any(p == ".." for p in od.parts):
        raise GrainLoadError("OUT_DIR_NOT_RELATIVE")
    if arm not in ARMS:
        raise GrainLoadError("ARM_NOT_REGISTERED")
    import suyoung_3d_wave1g as w1g  # noqa: PLC0415
    import suyoung_3d_wave1h as w1h  # noqa: PLC0415
    if arm in w1h.WAVE1H_NEW_ARMS:
        return w1h.build_arm_cli_args_w1h(arm, out_dir=od, arch=arch)
    return w1g.build_arm_cli_args(arm, out_dir=od, arch=arch)


def program_options() -> tuple[str, ...]:
    """Option names of RUN_3WAY, read from the pinned text."""
    text = read_locked_text()
    block = text[text.index('sub.add_parser("RUN_3WAY"'):text.index('sub.add_parser("SELECT_3WAY"')]
    return tuple(dict.fromkeys(re.findall(r'"(--[a-z0-9-]+)"', block)))


def parse_program_args(argv: list[str]) -> dict[str, Any]:
    """Output paths, model and the public argument list (folders cut off) of a RUN_3WAY list.

    Shortened, unknown or repeated option names are refused, so the file names read here are the ones the program uses.
    """
    argv = [str(a) for a in argv]
    if not argv or argv[0] != "RUN_3WAY":
        raise GrainLoadError("PROGRAM_COMMAND_NOT_RUN_3WAY")
    known = program_options()
    seen: dict[str, Optional[str]] = {}
    public = [argv[0]]
    i = 1
    while i < len(argv):
        name, eq, val = argv[i].partition("=")
        if name.startswith("--"):
            if name not in known:
                raise GrainLoadError("PROGRAM_OPTION_UNKNOWN")
            if name in seen:
                raise GrainLoadError("PROGRAM_OPTION_TWICE")
            if name in _PATH_OPTIONS:
                if not eq:
                    if i + 1 >= len(argv) or argv[i + 1].startswith("--"):
                        raise GrainLoadError("PROGRAM_OPTION_WITHOUT_VALUE")
                    i += 1
                    val = argv[i]
                public += [name, Path(val).name]
                seen[name] = val
            else:
                seen[name] = val if eq else (argv[i + 1] if i + 1 < len(argv) else None)
                public.append(argv[i])
        else:
            public.append(argv[i])
        i += 1
    out = seen.get("--out")
    if not out or not Path(out).name:
        raise GrainLoadError("PROGRAM_OUT_MISSING")
    return dict(out=Path(out), save_state=(Path(seen["--save-state"]) if seen.get("--save-state") else None),
                am_model=seen.get("--am-model"), public=public)


def args_sha256(public: list[str]) -> str:
    return hashlib.sha256(json.dumps(list(public), separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()


def record_paths(receipt: Path) -> dict[str, Path]:
    """Files next to the receipt: <stem>.grain_load.npz / .json, .partial of both until the end, full states on request."""
    p = Path(receipt)
    stem = (p.name[:-5] if p.name.endswith(".json") else p.name) + ".grain_load"
    names = {"npz": ".npz", "head": ".json", "partial_npz": ".partial.npz", "partial_head": ".partial.json",
             "state_load_end": ".state_load_end.npz", "state_hold_end": ".state_hold_end.npz"}
    return {k: p.with_name(stem + ext) for k, ext in names.items()}


# ---------------------------------------------------------------------------
# 3. Rounding bounds (derived, see the notes)
# ---------------------------------------------------------------------------

U32 = 2.0 ** -24    # unit roundoff float32, round to nearest
U64 = 2.0 ** -53


def gamma(k: float, u: float) -> float:
    """k rounding steps in a row: relative error <= k u / (1 - k u) (standard result; inf when it says nothing)."""
    ku = float(k) * u
    return ku / (1.0 - ku) if ku < 0.5 else math.inf


def _to_total(rel, total):
    """An error relative to the exact sum of non-negative terms, written with a computed sum (itself off by rel)."""
    rel, total = np.asarray(rel, dtype=np.float64), np.atleast_1d(np.asarray(total, dtype=np.float64))
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(total > 0.0, np.where(rel < 1.0, rel / (1.0 - rel), np.inf) * total, 0.0)


def program_sum_bound(n_nodes, n_sub, total, unweighted, p_all, *, nz: int, lid_slope: float):
    """Bound on |sum over grains - the program's AM sum| of one frame [GPa].

    All terms are >= 0.  The program adds n_nodes float32 numbers per substep in no fixed order (n_nodes - 1 additions at
    most on any path), then n_sub substeps, and rounds at most 12 more times per term (m*c*dv here and there, division by
    dt*A): gamma(n_nodes + n_sub + 12).  The lid weight c = k + 1/2 - z_lid/dx may be evaluated in another order or fused
    in the program: at most two roundings of numbers <= nz + 1 on each side, so the two c differ by <= 4 (nz + 1) u times
    the slope of the lid ramp; that acts on the sum without c (unweighted).  u * p_all is the floor for empty sums.
    """
    rel = np.array([gamma(float(n) + float(s) + 12.0, U32) for n, s in zip(np.atleast_1d(n_nodes), np.atleast_1d(n_sub))])
    return (_to_total(rel, total) + 4.0 * (nz + 1) * U32 * float(lid_slope) * np.asarray(unweighted, dtype=np.float64)
            + U32 * np.asarray(p_all, dtype=np.float64))


def split_bound(n_nodes, n_sub, pts_node_max, total, *, bin_points: int, n_bins: int):
    """Bound on |sum over grains - sum over recorded nodes| [GPa]: float64 sums only, counted generously."""
    n_sub = np.atleast_1d(n_sub).astype(np.float64)
    k = np.atleast_1d(n_nodes) * n_sub + 2.0 * np.atleast_1d(pts_node_max) + 27.0 * bin_points * n_sub + n_bins + 64.0
    return _to_total(2.0 * k * U64, total)


def mass_bound(pts_node_max, total, spread, p_all, *, n_max: int):
    """Bound on |node load weighted with (mass of the points seen here / node mass) - node load| [GPa].

    P2G adds at most pts_node_max float32 numbers per node.  Its weights come from Xp = x / dx in float32: position error
    <= u (n_max + 4) cells on either evaluation, weight slope <= 1 per axis, other two weights <= 3/4 each, three axes:
    <= 1.7 u (n_max + 4), doubled; acts on the unweighted point sum (spread).
    """
    rel = np.array([gamma(float(n) + 40.0, U32) for n in np.atleast_1d(pts_node_max)])
    return (_to_total(rel, total) + 3.4 * (n_max + 4) * U32 * np.asarray(spread, dtype=np.float64)
            + U32 * np.asarray(p_all, dtype=np.float64))


# ---------------------------------------------------------------------------
# 4. The recorder (Taichi side)
# ---------------------------------------------------------------------------

#: names read from the program's run function at the 'attach' line
PROGRAM_NAMES = (
    "ti", "am_model", "x", "v", "C", "F", "fid", "ph", "grid_v", "grid_m", "fids_all", "am_gid_pts", "se_gid_pts", "am_r_box",
    "n_am", "n_se", "n_pts_am", "n_pts", "n_fields", "k_am", "nx", "ny", "nz", "dx", "inv_dx", "lx_um", "ly_um", "ly_box",
    "box_area", "shift_xyz", "z_floor_box", "z_lid_init", "floor_k_on", "k_floor_pin", "lid_linear", "lid_ramp_on",
    "lid_ramp_smooth", "lid_ramp_half", "lid_ramp_inv", "m_cut_grid", "m_cut_contact", "rho_am_rel_val", "pvol_am", "pvol_se",
    "dt", "v_wall", "frame_ptop_se_sum", "frame_ptop_am_sum", "frame_pbot_se_sum", "frame_pbot_am_sum",
)
CENSUS_REGIONS = ("bed", "two_layers_under_lid", "layers_with_lid_weight")
CENSUS_KINDS = ("active", "two_fields", "three_or_more_fields", "same_colour_am", "same_colour_se")


def build_bins(gid_pts, n_grains: int, bin_points: int) -> dict[str, np.ndarray]:
    """Cut points stored grain after grain into runs of one grain with at most bin_points points."""
    g = np.asarray(gid_pts)
    if g.ndim != 1 or g.size == 0 or g[0] != 0 or np.any(np.diff(g) < 0) or int(g[-1]) != int(n_grains) - 1:
        raise GrainLoadError("POINTS_NOT_GRAIN_AFTER_GRAIN")
    counts = np.bincount(g, minlength=int(n_grains))
    if np.any(counts == 0):
        raise GrainLoadError("GRAIN_WITHOUT_POINTS")
    first = np.concatenate([[0], np.cumsum(counts)[:-1]])
    lo = [np.arange(s, s + c, int(bin_points)) for s, c in zip(first, counts)]
    hi = [np.minimum(e + int(bin_points), s + c) for e, s, c in zip(lo, first, counts)]
    grain = [np.full(len(e), a) for a, e in enumerate(lo)]
    out = {k: np.concatenate(q).astype(np.int32) for k, q in (("lo", lo), ("hi", hi), ("grain", grain))}
    out["first"], out["counts"] = first.astype(np.int32), counts.astype(np.int64)
    return out


class GrainLoadRecorder:
    """Fields and kernels of the record.  Reads x, fid, grid_v, grid_m of the program, writes only its own fields."""

    def __init__(self, loc: dict[str, Any], opt: RecordOptions):
        pg = types.SimpleNamespace(**{k: loc[k] for k in PROGRAM_NAMES})
        if pg.am_model != "full_mpm":
            raise GrainLoadError("RECORD_NEEDS_FULL_MPM")
        self.opt, self.n_am, self.n_fields, self.k_am = opt, int(pg.n_am), int(pg.n_fields), int(pg.k_am)
        n_pts_am = int(pg.n_pts_am)
        self.bins = build_bins(np.asarray(pg.am_gid_pts), self.n_am, opt.bin_points)
        fields = np.asarray(pg.fids_all)
        self.grain_field = fields[self.bins["first"]].astype(np.int32)
        if np.any(fields[:n_pts_am] != np.repeat(self.grain_field, self.bins["counts"])) or np.any(self.grain_field >= self.k_am):
            raise GrainLoadError("GRAIN_COLOUR_NOT_ONE_PER_GRAIN")
        self.load_ring: collections.deque = collections.deque(maxlen=opt.load_frames)
        self.rows: list[dict[str, Any]] = []
        self.census_rows: list[dict[str, Any]] = []
        self.host_s, self.last_n_sub, self.last_step, self._bytes = 0.0, 0, 0, 0

        # window rows of one colour field: rows 0 .. n_floor-1 = grid layers 0 .. n_floor-1 (floor zone), the n_lid rows
        # after them = grid layers lid_layer0 .. (lid zone, moves with the lid: 1 layer below the first weighted one up to
        # 5 above full weight).  AM mass above the window would leave the program's sum short here: check 'program'.
        lid_half = float(pg.lid_ramp_half) if pg.lid_ramp_on else (0.5 if pg.lid_linear else 0.0)
        n_floor = (int(pg.k_floor_pin) if pg.floor_k_on else int(math.floor(pg.z_floor_box / pg.dx + 0.5))) + 2
        n_lid = 8 + int(math.ceil(2.0 * lid_half))
        slope = (float(pg.lid_ramp_inv) * (1.5 if pg.lid_ramp_smooth else 1.0)) if pg.lid_ramp_on else float(bool(pg.lid_linear))
        lx, ly = float(pg.lx_um), float(pg.ly_um)
        self.meta = dict(
            n_am=self.n_am, n_se=int(pg.n_se), n_pts_am=n_pts_am, n_pts=int(pg.n_pts), k_am=self.k_am, n_fields=self.n_fields,
            nx=int(pg.nx), ny=int(pg.ny), nz=int(pg.nz), dx_um=lx / float(pg.nx), lx_um=lx, ly_um=ly, box_area_um2=lx * ly,
            dt=float(pg.dt), v_wall=float(pg.v_wall), z_floor_box=float(pg.z_floor_box), z_lid_init_box=float(pg.z_lid_init),
            contact_mass_cut_over_am_point=float(pg.m_cut_contact) / float(pg.rho_am_rel_val * pg.pvol_am),
            lid_half_cells=lid_half, lid_slope=slope, window_rows=[n_floor, n_lid], n_bins=int(len(self.bins["lo"])),
            options=opt._asdict(), taichi=".".join(str(q) for q in pg.ti.__version__),
            cpu_max_num_threads=int(pg.ti.cfg.cpu_max_num_threads), arch=str(pg.ti.cfg.arch).split(".")[-1],
        )
        self._box = dict(ly_box=float(pg.ly_box), z_floor=float(pg.z_floor_box), inv_dx=float(pg.inv_dx),
                         shift_um=(float(pg.shift_xyz[0]) * lx / float(pg.nx), float(pg.shift_xyz[1]) * lx / float(pg.nx)),
                         to_gpa=1.0 / (float(pg.dt) * float(pg.box_area)))
        self.grain_radius_um = np.asarray(pg.am_r_box, dtype=np.float64) * lx
        self._program_sums = (pg.frame_ptop_se_sum, pg.frame_ptop_am_sum)
        self._state_fields = {k: getattr(pg, k) for k in ("x", "v", "C", "F", "fid", "ph")}
        self._grain_ids = (np.asarray(pg.am_gid_pts), np.asarray(pg.se_gid_pts))
        self._build(pg, lid_half, n_floor, n_lid)
        self.meta["record_field_bytes"] = self._bytes

    def _field(self, ti, dtype, shape, n: int = 0):
        """A field of the record; counts its bytes (reported in the head)."""
        size = {ti.f64: 8, ti.f32: 4, ti.i32: 4}[dtype]
        self._bytes += size * max(n, 1) * int(np.prod(shape if isinstance(shape, tuple) else (shape,), dtype=np.int64))
        return ti.Vector.field(n, dtype=dtype, shape=shape) if n else ti.field(dtype=dtype, shape=shape)

    def _build(self, pg, lid_half, n_floor, n_lid):
        ti, bins = pg.ti, self.bins
        f32, f64, i32 = ti.f32, ti.f64, ti.i32
        x, fid, grid_v, grid_m = pg.x, pg.fid, pg.grid_v, pg.grid_m
        nx, ny, nz, dx, inv_dx, k_am, ly_box = int(pg.nx), int(pg.ny), int(pg.nz), pg.dx, pg.inv_dx, self.k_am, pg.ly_box
        z_floor_box, floor_k_on, k_floor_pin = pg.z_floor_box, pg.floor_k_on, pg.k_floor_pin
        lid_linear, lid_ramp_on, lid_ramp_smooth = pg.lid_linear, pg.lid_ramp_on, pg.lid_ramp_smooth
        lid_ramp_half, lid_ramp_inv = pg.lid_ramp_half, pg.lid_ramp_inv
        m_cut_grid, m_cut_contact = pg.m_cut_grid, pg.m_cut_contact
        ptop_se, ptop_am, pbot_se, pbot_am = pg.frame_ptop_se_sum, pg.frame_ptop_am_sum, pg.frame_pbot_se_sum, pg.frame_pbot_am_sum
        m_am = float(np.float32(pg.rho_am_rel_val * pg.pvol_am))   # mass of one AM / SE point as the program's kernel has it
        m_se = float(np.float32(pg.pvol_se))
        n_am, n_bins, n_rows = self.n_am, len(bins["lo"]), n_floor + n_lid
        lid_eps = dx / 1024.0

        def field(dtype, shape, n=0):
            return self._field(ti, dtype, shape, n)

        def filled(a):
            out = field(i32, len(a))
            out.from_numpy(np.asarray(a, dtype=np.int32))
            return out

        # --- own fields, load part ------------------------------------------------------------------------------------
        bin_lo, bin_hi, bin_grain, grain_first = (filled(bins[k]) for k in ("lo", "hi", "grain", "first"))
        win = (k_am, nx, ny, n_rows)
        node_load = field(f64, win)                                     # what the two wall steps take from this AM node now
        node_w, node_wlo, node_whi = (field(f64, win) for _ in range(3))   # point weights: all, lowest grain, highest grain
        node_pts, node_gmin, node_gmax = (field(i32, win) for _ in range(3))
        bin_top, bin_bot = field(f64, n_bins), field(f64, n_bins)
        # frame sums over nodes, [lid, floor]: load, load on nodes shared by grains of one colour, load * point mass / node
        # mass, load * (points at node) * point mass / node mass; lid only: load without the lid weight
        s_node, s_shared, s_mass, s_spread = ([field(f64, ()) for _ in range(2)] for _ in range(4))
        s_unweighted = field(f64, ())
        n_now, n_max, h_now, h_max = ([field(i32, ()) for _ in range(2)] for _ in range(4))   # node loads / shared ones
        pts_max = field(i32, ())
        scal = field(f64, 18)
        off, anchor = field(f64, n_bins, 3), field(f32, n_am, 3)
        z_hi, z_lo, w_lid = field(f32, n_bins), field(f32, n_bins), field(f64, n_bins)
        n_lid_pts, n_floor_pts = field(i32, n_bins), field(i32, n_bins)

        # --- the program's wall rules, same expressions (locked program L4433-4457, L4677-4701, L4419-4423) -------------
        @ti.func
        def lid_weight(k, z_lid):
            c_lid = 0.0
            if ti.static(lid_ramp_on):
                t_lid = ti.min(ti.max((ti.cast(k, f32) + lid_ramp_half - z_lid * inv_dx) * lid_ramp_inv, 0.0), 1.0)
                c_lid = t_lid
                if ti.static(lid_ramp_smooth):
                    c_lid = t_lid * t_lid * (3.0 - 2.0 * t_lid)
            elif ti.static(lid_linear):
                c_lid = ti.min(ti.max(ti.cast(k, f32) + 0.5 - z_lid * inv_dx, 0.0), 1.0)
            else:
                if ti.cast(k, f32) * dx >= z_lid:
                    c_lid = 1.0
            return c_lid

        @ti.func
        def on_floor(k):
            pinned = 0
            if ti.static(floor_k_on):
                if k <= k_floor_pin:
                    pinned = 1
            else:
                if ti.cast(k, f32) * dx <= z_floor_box:
                    pinned = 1
            return pinned

        @ti.func
        def lid_layer0(z_lid):
            return ti.cast(ti.floor(z_lid * inv_dx - lid_half), i32) - 1

        # B-spline of the program (L4327-4330).  The component number c must be a template argument: by value it would be a
        # run-time index into a vector field, and Taichi 1.7.3 crashes when it compiles that inside a branch.
        @ti.func
        def cells(p, c: ti.template()):   # coordinate c of point p in cells, exact in float64
            return ti.cast(x[p][c], f64) * inv_dx

        @ti.func
        def low_node(u):
            return ti.cast(ti.floor(u - 0.5), i32)

        @ti.func
        def weight(f, d):              # weight of node low_node + d (d = 0, 1, 2) for a point f cells above low_node
            w = 0.75 - (f - 1.0) ** 2
            if d == 0:
                w = 0.5 * (1.5 - f) ** 2
            elif d == 2:
                w = 0.5 * (f - 0.5) ** 2
            return w

        # Every function called at kernel top level takes its arguments by reference (ti.template()).  By value would put a
        # copy of z_lid at top level, and Taichi would then let the program's own wall tasks read that copy as well: their
        # code would change.  Test: compiled tasks of the program are identical with and without the record.
        @ti.func
        def add_node_loads(z_lid: ti.template(), v_plate_z: ti.template()):
            for f, i, j, r in ti.ndrange(k_am, nx, ny, n_rows):
                lid_zone = r >= n_floor
                k = r
                if lid_zone:
                    k = lid_layer0(z_lid) + r - n_floor
                if k >= 0 and k < nz:
                    m = grid_m[f, i, j, k]
                    if m > m_cut_grid:
                        vz = grid_v[f, i, j, k][2]
                        if on_floor(k) == 1 and vz < 0.0:
                            if not lid_zone:
                                q = ti.cast(m, f64) * ti.cast(-vz, f64)
                                node_load[f, i, j, r] += q
                                s_node[1][None] += q
                                n_now[1][None] += 1
                            vz = 0.0
                        if lid_zone and vz > v_plate_z:
                            dv = ti.cast(vz - v_plate_z, f64)
                            if lid_weight(k, z_lid - lid_eps) > 0.0:
                                s_unweighted[None] += ti.cast(m, f64) * dv
                            c = lid_weight(k, z_lid)
                            if c > 0.0:
                                q = ti.cast(m, f64) * ti.cast(c, f64) * dv
                                node_load[f, i, j, r] += q
                                s_node[0][None] += q
                                n_now[0][None] += 1

        @ti.func
        def visit_points(gather: ti.template(), z_lid: ti.template()):
            # gather: sum the point weights at the window nodes.  Not gather: hand each node's load per unit weight
            # (node_load was divided by node_w in between) to the points' grain, and weigh the outer two grains of the node.
            for b in range(n_bins):
                g = bin_grain[b]
                k0 = lid_layer0(z_lid)
                got_top = ti.cast(0.0, f64)
                got_bot = ti.cast(0.0, f64)
                for p in range(bin_lo[b], bin_hi[b]):
                    # quick float32 test with 0.1 cell to spare (a point reaches the layers z - 1.5 .. z + 1.5 cells); which
                    # node really is in the window is decided below ('inside')
                    z_near = x[p][2] * inv_dx
                    if z_near + 1.6 >= k0 or z_near < n_floor + 1.6:
                        cx, cy, cz = cells(p, 0), cells(p, 1), cells(p, 2)
                        bx, by, bz = low_node(cx), low_node(cy), low_node(cz)
                        f = fid[p]
                        for dk in range(3):
                            k = ti.max(0, ti.min(nz - 1, bz + dk))
                            wz = weight(cz - bz, dk)
                            for zone in range(2):
                                r = k
                                inside = k < n_floor
                                if zone == 0:
                                    r = n_floor + k - k0
                                    inside = k >= k0 and k < k0 + n_lid
                                if inside:
                                    for di in range(3):
                                        i = (bx + di + nx) % nx
                                        wxz = weight(cx - bx, di) * wz
                                        for dj in range(3):
                                            j = (by + dj + ny) % ny
                                            wt = wxz * weight(cy - by, dj)
                                            if ti.static(gather):
                                                node_w[f, i, j, r] += wt
                                                node_pts[f, i, j, r] += 1
                                                ti.atomic_min(node_gmin[f, i, j, r], g)
                                                ti.atomic_max(node_gmax[f, i, j, r], g)
                                            else:
                                                if zone == 0:
                                                    got_top += wt * node_load[f, i, j, r]
                                                else:
                                                    got_bot += wt * node_load[f, i, j, r]
                                                if node_gmin[f, i, j, r] != node_gmax[f, i, j, r]:
                                                    if g == node_gmin[f, i, j, r]:
                                                        node_wlo[f, i, j, r] += wt
                                                    elif g == node_gmax[f, i, j, r]:
                                                        node_whi[f, i, j, r] += wt
                if ti.static(not gather):
                    bin_top[b] += got_top
                    bin_bot[b] += got_bot

        @ti.func
        def node_load_per_weight(z_lid: ti.template()):
            for f, i, j, r in ti.ndrange(k_am, nx, ny, n_rows):
                q = node_load[f, i, j, r]
                if q > 0.0:
                    k = r
                    if r >= n_floor:
                        k = lid_layer0(z_lid) + r - n_floor
                    w = node_w[f, i, j, r]
                    seen = m_am / ti.cast(grid_m[f, i, j, k], f64)
                    if r >= n_floor:
                        s_mass[0][None] += q * w * seen
                        s_spread[0][None] += q * node_pts[f, i, j, r] * seen
                    else:
                        s_mass[1][None] += q * w * seen
                        s_spread[1][None] += q * node_pts[f, i, j, r] * seen
                    ti.atomic_max(pts_max[None], node_pts[f, i, j, r])
                    if w > 0.0:
                        node_load[f, i, j, r] = q / w

        @ti.func
        def two_above_cut(a, b, c):   # masses of the lowest grain, the highest grain, all others at a node
            n = 0
            if a > m_cut_contact:
                n += 1
            if b > m_cut_contact:
                n += 1
            if c > m_cut_contact:
                n += 1
            return n >= 2

        @ti.func
        def count_shared():
            for f, i, j, r in ti.ndrange(k_am, nx, ny, n_rows):
                if node_load[f, i, j, r] > 0.0 and node_gmin[f, i, j, r] < node_gmax[f, i, j, r]:
                    w, a, b = node_w[f, i, j, r], node_wlo[f, i, j, r], node_whi[f, i, j, r]
                    if two_above_cut(a * m_am, b * m_am, (w - a - b) * m_am):
                        if r >= n_floor:
                            s_shared[0][None] += node_load[f, i, j, r] * w
                            h_now[0][None] += 1
                        else:
                            s_shared[1][None] += node_load[f, i, j, r] * w
                            h_now[1][None] += 1

        @ti.func
        def wall_pass(which: ti.template(), z_lid: ti.template(), v_plate_z: ti.template()):
            if ti.static(which == 0):
                for s in ti.static(range(2)):
                    n_now[s][None] = 0
                    h_now[s][None] = 0
                for f, i, j, r in ti.ndrange(k_am, nx, ny, n_rows):
                    node_load[f, i, j, r] = 0.0
            add_node_loads(z_lid, v_plate_z)
            if ti.static(which == 1):
                # positions have not moved since P2G: point weights here = the weights that made the node masses
                for f, i, j, r in ti.ndrange(k_am, nx, ny, n_rows):
                    node_w[f, i, j, r] = 0.0
                    node_wlo[f, i, j, r] = 0.0
                    node_whi[f, i, j, r] = 0.0
                    node_pts[f, i, j, r] = 0
                    node_gmin[f, i, j, r] = n_am
                    node_gmax[f, i, j, r] = -1
                visit_points(True, z_lid)
                node_load_per_weight(z_lid)
                visit_points(False, z_lid)
                count_shared()
                for s in ti.static(range(2)):
                    if n_now[s][None] > n_max[s][None]:
                        n_max[s][None] = n_now[s][None]
                    if h_now[s][None] > h_max[s][None]:
                        h_max[s][None] = h_now[s][None]

        @ti.kernel
        def record_reset():
            for b in range(n_bins):
                bin_top[b] = 0.0
                bin_bot[b] = 0.0
            for s in ti.static(range(2)):
                s_node[s][None] = 0.0
                s_shared[s][None] = 0.0
                s_mass[s][None] = 0.0
                s_spread[s][None] = 0.0
                n_max[s][None] = 0
                h_max[s][None] = 0
            s_unweighted[None] = 0.0
            pts_max[None] = 0

        @ti.kernel
        def record_snapshot(z_lid: f32):
            for a in range(n_am):
                anchor[a] = x[grain_first[a]]
            for b in range(n_bins):
                p0 = grain_first[bin_grain[b]]
                s0 = ti.cast(0.0, f64)
                s1 = ti.cast(0.0, f64)
                s2 = ti.cast(0.0, f64)
                top = ti.cast(-1.0e30, f32)
                low = ti.cast(1.0e30, f32)
                for p in range(bin_lo[b], bin_hi[b]):
                    d0 = ti.cast(x[p][0], f64) - ti.cast(x[p0][0], f64)
                    d1 = ti.cast(x[p][1], f64) - ti.cast(x[p0][1], f64)
                    if d0 > 0.5:
                        d0 -= 1.0
                    elif d0 < -0.5:
                        d0 += 1.0
                    if d1 > 0.5 * ly_box:
                        d1 -= ly_box
                    elif d1 < -0.5 * ly_box:
                        d1 += ly_box
                    s0 += d0
                    s1 += d1
                    s2 += ti.cast(x[p][2], f64) - ti.cast(x[p0][2], f64)
                    top = ti.max(top, x[p][2])
                    low = ti.min(low, x[p][2])
                off[b] = ti.Vector([s0, s1, s2])
                z_hi[b] = top
                z_lo[b] = low
            for b in range(n_bins):
                w_sum = ti.cast(0.0, f64)
                n_w = 0
                n_f = 0
                for p in range(bin_lo[b], bin_hi[b]):
                    cz = cells(p, 2)
                    bz = low_node(cz)
                    if on_floor(ti.max(0, bz)) == 1:
                        n_f += 1
                    if lid_weight(ti.max(0, ti.min(nz - 1, bz + 2)), z_lid) > 0.0:
                        got = ti.cast(0.0, f64)
                        for dk in range(3):
                            got += weight(cz - bz, dk) * ti.cast(lid_weight(ti.max(0, ti.min(nz - 1, bz + dk)), z_lid), f64)
                        w_sum += got
                        if got > 0.0:
                            n_w += 1
                w_lid[b] = w_sum
                n_lid_pts[b] = n_w
                n_floor_pts[b] = n_f
            scal[0] = ptop_se[None]
            scal[1] = ptop_am[None]
            scal[2] = pbot_se[None]
            scal[3] = pbot_am[None]
            for s in ti.static(range(2)):
                scal[4 + s] = s_node[s][None]
                scal[6 + s] = s_shared[s][None]
                scal[8 + s] = s_mass[s][None]
                scal[10 + s] = s_spread[s][None]
                scal[12 + s] = n_max[s][None]
                scal[14 + s] = h_max[s][None]
            scal[16] = s_unweighted[None]
            scal[17] = pts_max[None]

        self.wall_pass = wall_pass
        self._reset, self._snapshot = record_reset, record_snapshot
        self._f = types.SimpleNamespace(bin_top=bin_top, bin_bot=bin_bot, scal=scal, off=off, anchor=anchor, z_hi=z_hi,
                                        z_lo=z_lo, w_lid=w_lid, n_lid_pts=n_lid_pts, n_floor_pts=n_floor_pts)
        if self.opt.census_every == 0:
            return

        # --- node census: scratch fields of one colour field at a time, used at census frames only ----------------------
        se = build_bins(np.asarray(pg.se_gid_pts), int(pg.n_se), self.opt.bin_points)
        shift = int(pg.n_pts_am)
        all_field_np = np.asarray(pg.fids_all)[np.concatenate([bins["lo"], se["lo"] + shift])]
        all_lo, all_hi, all_grain, all_field = (filled(a) for a in (
            np.concatenate([bins["lo"], se["lo"] + shift]), np.concatenate([bins["hi"], se["hi"] + shift]),
            np.concatenate([bins["grain"], se["grain"]]), all_field_np))
        n_all, n_ids, n_fields = len(all_field_np), max(n_am, int(pg.n_se)), self.n_fields
        grid = (nx, ny, nz)
        id_lo, id_hi, mark = (field(i32, grid) for _ in range(3))
        m_lo, m_hi, m_mid = (field(f32, grid) for _ in range(3))
        pair, count, n_open = field(i32, (n_am, n_am)), field(i32, (len(CENSUS_REGIONS), len(CENSUS_KINDS))), field(i32, ())

        @ti.func
        def census_points(b, first: ti.template()):
            g = all_grain[b]
            m_pt = m_se
            if all_field[b] < k_am:
                m_pt = m_am
            for p in range(all_lo[b], all_hi[b]):
                cx, cy, cz = cells(p, 0), cells(p, 1), cells(p, 2)
                bx, by, bz = low_node(cx), low_node(cy), low_node(cz)
                for di in range(3):
                    i = (bx + di + nx) % nx
                    wx = weight(cx - bx, di)
                    for dj in range(3):
                        j = (by + dj + ny) % ny
                        wxy = wx * weight(cy - by, dj)
                        for dk in range(3):
                            k = ti.max(0, ti.min(nz - 1, bz + dk))
                            wt = wxy * weight(cz - bz, dk)
                            if wt > 0.0:
                                if ti.static(first):
                                    if g < id_lo[i, j, k]:
                                        ti.atomic_min(id_lo[i, j, k], g)
                                    if g > id_hi[i, j, k]:
                                        ti.atomic_max(id_hi[i, j, k], g)
                                else:
                                    if id_lo[i, j, k] != id_hi[i, j, k]:
                                        q = ti.cast(wt * m_pt, f32)
                                        if g == id_lo[i, j, k]:
                                            m_lo[i, j, k] += q
                                        elif g == id_hi[i, j, k]:
                                            m_hi[i, j, k] += q
                                        else:
                                            m_mid[i, j, k] += q

        @ti.kernel
        def census_clear():
            for i, j, k in mark:
                mark[i, j, k] = 0
            for a, b in pair:
                pair[a, b] = 0
            for a, b in count:
                count[a, b] = 0
            n_open[None] = 0

        @ti.kernel
        def census_ids(f: i32):          # smallest and largest grain number at every node of this field
            for i, j, k in id_lo:
                id_lo[i, j, k] = n_ids
                id_hi[i, j, k] = -1
                m_lo[i, j, k] = 0.0
                m_hi[i, j, k] = 0.0
                m_mid[i, j, k] = 0.0
            for b in range(n_all):
                if all_field[b] == f:
                    census_points(b, True)

        @ti.kernel
        def census_mass(f: i32):         # their masses there, and the mass of any grain in between
            for b in range(n_all):
                if all_field[b] == f:
                    census_points(b, False)

        @ti.kernel
        def census_mark(am: i32):
            for i, j, k in id_lo:
                if id_lo[i, j, k] < id_hi[i, j, k]:
                    if two_above_cut(m_lo[i, j, k], m_hi[i, j, k], m_mid[i, j, k]):
                        if am == 1:
                            mark[i, j, k] = mark[i, j, k] | 1
                            if m_lo[i, j, k] > m_cut_contact and m_hi[i, j, k] > m_cut_contact:
                                pair[id_lo[i, j, k], id_hi[i, j, k]] += 1
                                if m_mid[i, j, k] > m_cut_contact:
                                    n_open[None] += 1
                            else:
                                n_open[None] += 1
                        else:
                            mark[i, j, k] = mark[i, j, k] | 2

        @ti.kernel
        def census_count(k_lid: i32, z_lid: f32):
            for i, j, k in mark:
                n = 0
                for f in range(n_fields):
                    if grid_m[f, i, j, k] > m_cut_contact:
                        n += 1
                for s in range(3):
                    inside = 1
                    if s == 1 and k != k_lid and k != k_lid - 1:
                        inside = 0
                    if s == 2 and not lid_weight(k, z_lid) > 0.0:
                        inside = 0
                    if inside == 1:
                        if n >= 1:
                            count[s, 0] += 1
                        if n == 2:
                            count[s, 1] += 1
                        if n >= 3:
                            count[s, 2] += 1
                        if mark[i, j, k] & 1:
                            count[s, 3] += 1
                        if mark[i, j, k] & 2:
                            count[s, 4] += 1

        self._census = types.SimpleNamespace(clear=census_clear, ids=census_ids, mass=census_mass, mark=census_mark,
                                             count_nodes=census_count, pair=pair, count=count, n_open=n_open,
                                             used=sorted(int(f) for f in np.unique(all_field_np)))

    # -- host side -----------------------------------------------------------------------------------------------------
    def zero(self) -> None:
        self._reset()

    def read_frame(self, phase: str, frame: int, step: int, z_lid: float, n_sub: int) -> dict[str, Any]:
        """One row: the frame averages and the state of the grains at the end of the frame."""
        self._snapshot(float(z_lid))
        f, bx, grain, n_am, lx = self._f, self._box, self.bins["grain"], self.n_am, self.meta["lx_um"]
        s = f.scal.to_numpy()
        ns = float(n_sub)
        q = bx["to_gpa"] / ns

        def total(a):
            return np.bincount(grain, weights=a.to_numpy().astype(np.float64), minlength=n_am)

        def extreme(a, how, start):
            out = np.full(n_am, start)
            how.at(out, grain, a.to_numpy().astype(np.float64))
            return out

        d = f.off.to_numpy()
        c = f.anchor.to_numpy().astype(np.float64)
        for ax in range(3):
            c[:, ax] += np.bincount(grain, weights=d[:, ax], minlength=n_am) / self.bins["counts"]
        c[:, 0] %= 1.0
        c[:, 1] %= bx["ly_box"]
        c *= lx
        c[:, 0] = (c[:, 0] - bx["shift_um"][0]) % lx
        c[:, 1] = (c[:, 1] - bx["shift_um"][1]) % self.meta["ly_um"]
        c[:, 2] -= bx["z_floor"] * lx
        return dict(
            phase=PHASES.index(phase), frame=int(frame), step=int(step), n_sub=int(n_sub), z_lid_box=float(z_lid),
            z_lid_um=(float(z_lid) - bx["z_floor"]) * lx,
            p_top_se_gpa=s[0] / ns, p_top_am_gpa=s[1] / ns, p_bot_se_gpa=s[2] / ns, p_bot_am_gpa=s[3] / ns,
            p_top_grain_gpa=total(f.bin_top) * q, p_bot_grain_gpa=total(f.bin_bot) * q,
            n_pts_lid=total(f.n_lid_pts).astype(np.int64), n_pts_floor=total(f.n_floor_pts).astype(np.int64),
            lid_weight_pts=total(f.w_lid),
            gap_lid_um=(float(z_lid) - extreme(f.z_hi, np.maximum, -np.inf)) * lx,
            gap_floor_um=(extreme(f.z_lo, np.minimum, np.inf) - bx["z_floor"]) * lx, centre_um=c,
            node_top_gpa=s[4] * q, node_bot_gpa=s[5] * q, shared_top_gpa=s[6] * q, shared_bot_gpa=s[7] * q,
            mass_top_gpa=s[8] * q, mass_bot_gpa=s[9] * q, spread_top_gpa=s[10] * q, spread_bot_gpa=s[11] * q,
            n_nodes_top=int(s[12]), n_nodes_bot=int(s[13]), n_shared_top=int(s[14]), n_shared_bot=int(s[15]),
            unweighted_top_gpa=s[16] * q, pts_node_max=int(s[17]),
        )

    def read_census(self, phase: str, frame: int, step: int, z_lid: float) -> dict[str, Any]:
        """Count nodes: active fields from the node masses of the last substep, same-colour grains from the points now."""
        c = self._census
        c.clear()
        for f in c.used:
            c.ids(f)
            c.mass(f)
            c.mark(1 if f < self.k_am else 0)
        c.count_nodes(int(math.floor(float(z_lid) * self._box["inv_dx"])), float(z_lid))
        pairs = c.pair.to_numpy()
        at = np.argwhere(pairs > 0)
        return dict(phase=PHASES.index(phase), frame=int(frame), step=int(step), nodes=c.count.to_numpy().astype(np.int64),
                    open_am=int(c.n_open[None]), pairs=[(int(a), int(b), int(pairs[a, b])) for a, b in at])

    def full_state(self, step: int, z_lid: float) -> dict[str, np.ndarray]:
        """Everything the physics carries from one substep to the next, plus what the lid control reads next."""
        n = float(max(self.last_n_sub, 1))
        se, am = (float(q[None]) / n for q in self._program_sums)
        out = {k: f.to_numpy() for k, f in self._state_fields.items()}
        out["grain_id"] = np.concatenate([a.astype(np.int32) for a in self._grain_ids])
        out.update({k: np.array(val) for k, val in (("step", int(step)), ("z_lid_box", float(z_lid)), ("p_top_last_frame_gpa", se + am),
                                                    ("dt", self.meta["dt"]), ("v_wall", self.meta["v_wall"]))})
        return out


class RecordSession:
    """Keeps one run's recorder.  After the start a failure in the host part ends the record, never the physics."""

    def __init__(self, options: RecordOptions = RecordOptions(), *, receipt: Optional[Path] = None,
                 head_base: Optional[dict[str, Any]] = None):
        self.options, self.receipt, self.head_base = options.validate(), receipt, dict(head_base or {})
        self.recorder: Optional[GrainLoadRecorder] = None
        self.error: Optional[str] = None
        self.full_states: dict[str, dict[str, Any]] = {}
        self._phase = ""

    # -- called from the inserted lines --------------------------------------------------------------------------------
    def attach(self, program_locals: dict[str, Any]) -> "RecordSession":
        self.recorder = GrainLoadRecorder(program_locals, self.options)
        self.wall_pass = self.recorder.wall_pass
        return self

    def frame_begin(self, phase: str, z_lid: float) -> None:
        self._guard("frame_begin", self._begin, phase, z_lid)

    def frame_end(self, phase: str, frame: int, step: int, z_lid: float, n_sub: int) -> None:
        self._guard("frame_end", self._end, phase, frame, step, z_lid, n_sub)

    # -- host part -----------------------------------------------------------------------------------------------------
    def _guard(self, where: str, fn, *args) -> None:
        if self.error is not None:
            return
        t0 = time.monotonic()
        try:
            fn(*args)
        except Exception as exc:  # noqa: BLE001  (the physics must finish; the head carries the code)
            self.error = f"{where}:{type(exc).__name__}"
            print(f"GRAIN_LOAD record stopped: {self.error} (physics goes on)", file=sys.stderr, flush=True)
        self.recorder.host_s += time.monotonic() - t0

    def _begin(self, phase: str, z_lid: float) -> None:
        if phase != self._phase:
            when = {"hold": "load_end", "unload": "hold_end"}.get(phase)
            if when is not None and self.options.full_state in (when, "both") and self.receipt is not None:
                self._save_full_state(when, z_lid)
            if phase == "unload" and self.receipt is not None:
                # the hold is what the record is for: keep it even if the unloading is cut off
                self.write(status=STATUS_PARTIAL, partial=True)
            self._phase = phase
        self.recorder.zero()

    def _end(self, phase: str, frame: int, step: int, z_lid: float, n_sub: int) -> None:
        rec, opt = self.recorder, self.options
        rec.last_n_sub, rec.last_step = int(n_sub), int(step)
        if phase != "load" or opt.load_frames > 0:
            row = rec.read_frame(phase, frame, step, z_lid, n_sub)
            (rec.load_ring if phase == "load" else rec.rows).append(row)
        if opt.census_every > 0 and (phase != "load" or frame == 1 or frame % opt.census_every == 0):
            rec.census_rows.append(rec.read_census(phase, frame, step, z_lid))

    def _save_full_state(self, when: str, z_lid: float) -> None:
        rec = self.recorder
        path = record_paths(self.receipt)["state_" + when]
        arr = rec.full_state(rec.last_step, z_lid)
        _replace_atomic(path, lambda fh: np.savez(fh, **arr))
        self.full_states[when] = {"file": path.name, "sha256": sha256_file(path), "bytes": path.stat().st_size,
                                  "step": int(arr["step"]), "z_lid_box": float(z_lid)}

    # -- after the run -------------------------------------------------------------------------------------------------
    def arrays(self) -> dict[str, np.ndarray]:
        rec = self.recorder
        return rows_to_arrays(list(rec.load_ring) + rec.rows, rec.census_rows, rec)

    def write(self, *, status: Optional[str] = None, partial: bool = False, receipt_path: Optional[Path] = None,
              program_rc: Optional[int] = None, program_exception: Optional[str] = None) -> dict[str, Any]:
        """Check the rows, write npz + head, return the head."""
        rec = self.recorder
        arr = self.arrays()
        receipt = json.loads(Path(receipt_path).read_text(encoding="utf-8")) if receipt_path is not None else None
        checks = evaluate_checks(arr, rec.meta, receipt)
        if status is None:
            status = (STATUS_RECORD_ERROR if self.error else STATUS_OK if checks["ok"] else STATUS_CHECK_FAILED)
        run_keys = ("name", "seed", "cells_per_d_se", "status", "pack_sha256", "steps_load", "steps_hold", "steps_unload")
        head = {
            "schema": SCHEMA, "status": status, "label": LABEL, "physics_result": False, "stage3_go": False,
            "three_dimensional_go": False, **self.head_base,
            "record_error": self.error, "program_exception": program_exception, "program_rc": program_rc,
            "run": {k: receipt.get(k) for k in run_keys} if receipt else None,
            "rows": {p: int(np.sum(arr["phase"] == i)) for i, p in enumerate(PHASES)}, "census_rows": len(arr["census_step"]),
            "meta": rec.meta, "record_host_seconds": round(rec.host_s, 3), "checks": checks,
            "census_at_hold_end": census_summary(arr), "full_states": self.full_states,
            "sha256": {
                **self.head_base.get("sha256", {}),
                "receipt": sha256_file(receipt_path) if receipt_path is not None else None,
                "state_npz": receipt.get("state_npz_sha256") if receipt else None,
            },
            "columns": COLUMNS,
        }
        paths = record_paths(self.receipt)
        write_record(paths["partial_npz" if partial else "npz"], paths["partial_head" if partial else "head"], arr, head)
        return head


# ---------------------------------------------------------------------------
# 5. Rows -> arrays, checks
# ---------------------------------------------------------------------------

COLUMNS: dict[str, str] = {
    "phase": "0 = load, 1 = hold, 2 = unload", "frame": "frame number of the program inside the phase",
    "step": "substeps done at the end of the frame (same number as in the receipt trace)", "n_sub": "substeps averaged",
    "z_lid_box": "lid height, box units (1 = lx)", "z_lid_um": "lid height above the floor plane [um]",
    "p_top_se_gpa": "lid load on SE, program's own sum / n_sub [GPa over the box area]",
    "p_top_am_gpa": "lid load on AM, program's own sum / n_sub", "p_bot_se_gpa": "floor load on SE, program",
    "p_bot_am_gpa": "floor load on AM, program",
    "p_top_grain_gpa": "[row, grain] lid load of the grain [GPa over the box area; times meta.box_area_um2 = mN]",
    "p_bot_grain_gpa": "[row, grain] floor load of the grain",
    "n_pts_lid": "[row, grain] material points that receive lid weight, end of frame",
    "n_pts_floor": "[row, grain] material points with a node on the pinned floor layers, end of frame",
    "lid_weight_pts": "[row, grain] summed lid weight of these points (a point fully under the lid counts 1)",
    "gap_lid_um": "[row, grain] lid height minus highest point, end of frame [um] (points sit up to dx/2 inside the surface)",
    "gap_floor_um": "[row, grain] lowest point minus floor plane, end of frame [um]",
    "centre_um": "[row, grain, xyz] mean of the points, end of frame, as am_centers_*_um of the receipt",
    "node_top_gpa": "sum over the AM nodes recorded here, lid", "node_bot_gpa": "same, floor",
    "shared_top_gpa": "part of node_top_gpa on nodes where two or more grains of one colour each have mass above the program's "
                      "contact cut: split by mass, the colour field alone does not name the grain", "shared_bot_gpa": "same, floor",
    "mass_top_gpa": "node_top weighted with (points seen here / node mass)",
    "mass_bot_gpa": "same, floor", "spread_top_gpa": "rounding term of the mass check", "spread_bot_gpa": "same, floor",
    "unweighted_top_gpa": "node_top without the lid weight, rounding term of the program check",
    "n_nodes_top": "largest number of AM node loads added by the program in one substep (two wall steps), lid",
    "n_nodes_bot": "same, floor", "n_shared_top": "largest number of loaded AM lid nodes shared by two or more grains of one "
    "colour in one substep", "n_shared_bot": "same, floor", "pts_node_max": "largest number of points at one loaded node",
    "bound_program_top_gpa": "bound for |sum over grains - p_top_am_gpa|", "bound_program_bot_gpa": "same, floor",
    "grain_field": "[grain] colour field of the grain (fixed at the start)", "grain_n_pts": "[grain] material points",
    "grain_radius_um": "[grain] radius at the start",
    "census_phase": "node census rows: phase", "census_frame": "frame", "census_step": "step",
    "census_nodes": "[census row, region, kind] number of nodes; regions " + ", ".join(CENSUS_REGIONS) + "; kinds "
                    + ", ".join(CENSUS_KINDS) + " (field counts: node masses of the last substep; same colour: two different "
                    "grains of one field each above the contact cut, points at the end of the frame; a node counts once)",
    "census_open_am": "[census row] same-colour AM nodes where the pair cannot be named fully (three grains, or an outer one below the cut)",
    "census_pair_row": "[pair entry] census row", "census_pair_grains": "[pair entry, 2] AM grains of one colour at common nodes",
    "census_pair_nodes": "[pair entry] number of such nodes",
}
_INT = {"phase": np.uint8, "frame": np.int32, "step": np.int32, "n_sub": np.int32, "n_pts_lid": np.int64, "n_pts_floor": np.int64,
        "n_nodes_top": np.int32, "n_nodes_bot": np.int32, "n_shared_top": np.int32, "n_shared_bot": np.int32,
        "pts_node_max": np.int32}
_ROW_KEYS = tuple(k for k in COLUMNS if not k.startswith(("grain_", "bound_", "census_")))
_GRAIN_KEYS = {"p_top_grain_gpa": (), "p_bot_grain_gpa": (), "n_pts_lid": (), "n_pts_floor": (), "lid_weight_pts": (),
               "gap_lid_um": (),               "gap_floor_um": (), "centre_um": (3,)}


def rows_to_arrays(rows: list[dict[str, Any]], census: list[dict[str, Any]], rec) -> dict[str, np.ndarray]:
    arr: dict[str, np.ndarray] = {}
    for k in _ROW_KEYS:
        tail = ((rec.n_am,) + _GRAIN_KEYS[k]) if k in _GRAIN_KEYS else ()
        arr[k] = np.array([r[k] for r in rows], dtype=_INT.get(k, np.float64)).reshape((len(rows),) + tail)
    arr["grain_field"] = np.asarray(rec.grain_field, dtype=np.int32)
    arr["grain_n_pts"] = np.asarray(rec.bins["counts"], dtype=np.int64)
    arr["grain_radius_um"] = np.asarray(rec.grain_radius_um, dtype=np.float64)
    b = compute_bounds(arr, rec.meta)
    arr["bound_program_top_gpa"], arr["bound_program_bot_gpa"] = b["program_top"], b["program_bot"]
    for k in ("phase", "frame", "step"):
        arr["census_" + k] = np.array([c[k] for c in census], dtype=_INT[k])
    arr["census_nodes"] = np.array([c["nodes"] for c in census], dtype=np.int64).reshape(len(census), len(CENSUS_REGIONS), len(CENSUS_KINDS))
    arr["census_open_am"] = np.array([c["open_am"] for c in census], dtype=np.int64)
    pairs = [(i, a, b, n) for i, c in enumerate(census) for a, b, n in c["pairs"]]
    pa = np.array(pairs, dtype=np.int64).reshape(len(pairs), 4)
    arr["census_pair_row"], arr["census_pair_grains"], arr["census_pair_nodes"] = pa[:, 0], pa[:, 1:3], pa[:, 3]
    return arr


def compute_bounds(arr: dict[str, np.ndarray], meta: dict[str, Any]) -> dict[str, np.ndarray]:
    n_max = max(meta["nx"], meta["ny"], meta["nz"])
    out = {}
    for s, slope, unw in (("top", meta["lid_slope"], arr["unweighted_top_gpa"]), ("bot", 0.0, np.zeros(len(arr["step"])))):
        grains = arr[f"p_{s}_grain_gpa"].sum(axis=1)
        prog, node = arr[f"p_{s}_am_gpa"], arr[f"node_{s}_gpa"]
        p_all = arr[f"p_{s}_se_gpa"] + prog
        total = np.maximum(np.maximum(prog, node), grains)
        split = split_bound(arr[f"n_nodes_{s}"], arr["n_sub"], arr["pts_node_max"], total,
                            bin_points=meta["options"]["bin_points"], n_bins=meta["n_bins"])
        out[f"split_{s}"] = split
        out[f"program_{s}"] = split + program_sum_bound(arr[f"n_nodes_{s}"], arr["n_sub"], total, unw, p_all, nz=meta["nz"],
                                                        lid_slope=slope)
        out[f"mass_{s}"] = mass_bound(arr["pts_node_max"], total, arr[f"spread_{s}_gpa"], p_all, n_max=n_max)
    return out


#: a 'real load' in the contact check: this share of the largest total lid (floor) load among the rows
CONTACT_SHARE = 0.01


def _num(v) -> Optional[float]:
    return float(v) if np.isfinite(v) else None


def evaluate_checks(arr: dict[str, np.ndarray], meta: dict[str, Any], receipt: Optional[dict[str, Any]] = None) -> dict[str, Any]:
    """All checks from the arrays alone (plus the receipt when there is one)."""
    out: dict[str, Any] = {}
    n = len(arr["step"])
    bounds = compute_bounds(arr, meta)
    out["finite"] = {"ok": all(bool(np.all(np.isfinite(a))) for a in arr.values() if a.dtype.kind == "f")}
    for s in ("top", "bot"):
        grains = arr[f"p_{s}_grain_gpa"].sum(axis=1)
        for name, a, b in ((f"program_{s}", grains, arr[f"p_{s}_am_gpa"]), (f"split_{s}", grains, arr[f"node_{s}_gpa"]),
                           (f"mass_{s}", arr[f"mass_{s}_gpa"], arr[f"node_{s}_gpa"])):
            d, bd = np.abs(a - b), bounds[name]
            good = d <= bd                      # False for nan
            with np.errstate(divide="ignore", invalid="ignore"):
                ratio = np.where(bd > 0.0, d / bd, np.where(d > 0.0, np.inf, 0.0))
                rel = np.where(b > 0.0, d / np.where(b > 0.0, b, 1.0), 0.0)
            out[name] = {"ok": bool(np.all(good)), "rows_failed": int(np.sum(~good)),
                         "worst_diff_gpa": _num(np.max(d)) if n else 0.0, "worst_diff_over_load": _num(np.max(rel)) if n else 0.0,
                         "worst_diff_over_bound": _num(np.max(ratio)) if n else 0.0}
        # reach: 1.5 cells of B-spline support (+ half the lid ramp), one more cell for the motion inside the frame
        reach = (2.5 + (meta["lid_half_cells"] if s == "top" else 0.0)) * meta["dx_um"]
        gap = arr["gap_lid_um" if s == "top" else "gap_floor_um"]
        bad = (arr[f"p_{s}_grain_gpa"] > 0.0) & ~(gap <= reach)
        out[f"reach_{s}"] = {"ok": not bool(np.any(bad)), "rows_failed": int(np.sum(np.any(bad, axis=1))), "reach_um": reach}
        # contact: a grain that carries a real load has points at the lid (floor) at the end of that very frame
        big = CONTACT_SHARE * float(np.max(arr[f"p_{s}_se_gpa"] + arr[f"p_{s}_am_gpa"])) if n else 0.0
        bad = (arr[f"p_{s}_grain_gpa"] >= max(big, 1.0e-300)) & (arr["n_pts_lid" if s == "top" else "n_pts_floor"] == 0)
        out[f"contact_{s}"] = {"ok": not bool(np.any(bad)), "rows_failed": int(np.sum(np.any(bad, axis=1))), "from_gpa": big}
    ph, fr = arr["phase"], arr["frame"]
    order = n > 0 and bool(np.all(np.diff(ph.astype(int)) >= 0)) and bool(np.all(np.diff(arr["step"]) > 0))
    for p in (0, 1):
        f = fr[ph == p]
        order = order and bool(np.all(np.diff(f) == 1)) and (p == 0 or len(f) == 0 or int(f[0]) == 1)
    out["frames"] = {"ok": order}
    c = arr["census_nodes"]
    out["census"] = {"ok": bool(np.all(c >= 0) and np.all(c[:, :, 1] + c[:, :, 2] <= c[:, :, 0]) and np.all(c <= c[:, :1, :])
                                and np.all(np.diff(arr["census_step"]) > 0))}
    if receipt is not None:
        out.update(_receipt_checks(arr, meta, receipt))
    out["ok"] = all(q["ok"] for q in out.values())
    out["failed"] = sorted(k for k, q in out.items() if isinstance(q, dict) and not q["ok"])
    return out


def _receipt_checks(arr, meta, receipt) -> dict[str, Any]:
    """The rows belong to this receipt: same numbers at the same steps, same grains in the same order."""
    out: dict[str, Any] = {}
    at = {(int(p), int(s)): i for i, (p, s) in enumerate(zip(arr["phase"], arr["step"]))}
    kinds = {"load": 0, "load_target": 0, "hold_servo": 1, "unload": 2, "unload_detach": 2}
    n_cmp, bad = 0, 0
    for t in receipt.get("trace", []):
        i = at.get((kinds.get(t.get("phase"), -1), t.get("step")))
        if i is None:
            continue
        n_cmp += 1
        se, am = float(arr["p_top_se_gpa"][i]), float(arr["p_top_am_gpa"][i])
        want = {"p_top_gpa": (se + am, 5), "z_lid_um": (float(arr["z_lid_um"][i]), 4),
                "p_bot_gpa": (float(arr["p_bot_se_gpa"][i]) + float(arr["p_bot_am_gpa"][i]), 5),
                "f_am_top": (am / max(se + am, 1e-12), 4)}
        # the trace rounds to d decimals: half a unit of the last one, plus float64 slack
        bad += any(k in t and not abs(float(t[k]) - val) <= 0.5 * 10.0 ** -d + 1.0e-9 for k, (val, d) in want.items())
    out["trace"] = {"ok": bad == 0 and n_cmp > 0, "rows_compared": n_cmp, "rows_failed": bad}
    hold, load = np.flatnonzero(arr["phase"] == 1), np.flatnonzero(arr["phase"] == 0)
    ok = int(np.sum(arr["n_sub"][hold])) == int(receipt.get("steps_hold") or 0)
    if len(hold):
        se, am = float(arr["p_top_se_gpa"][hold[-1]]), float(arr["p_top_am_gpa"][hold[-1]])
        ok = ok and receipt.get("f_am_top_hold_end") == round(am / max(se + am, 1e-12), 4)
        ok = ok and receipt.get("p_top_hold_end_gpa") == round(se + am, 5)
    if len(load):
        ok = ok and int(arr["step"][load[-1]]) == receipt.get("steps_load")
    out["hold_and_load_end"] = {"ok": bool(ok), "hold_rows": int(len(hold))}
    worst, n_c = 0.0, 0
    end = sum(int(receipt.get(k) or 0) for k in ("steps_load", "steps_hold", "steps_unload"))
    for key, rows in (("am_centers_load_um", hold), ("am_centers_unload_um", np.flatnonzero(arr["phase"] == 2))):
        if len(rows) == 0 or (key == "am_centers_unload_um" and int(arr["step"][rows[-1]]) != end):
            continue
        d = np.abs(arr["centre_um"][rows[-1]] - np.asarray(receipt[key], dtype=np.float64))
        for ax, period in ((0, meta["lx_um"]), (1, meta["ly_um"])):
            d[:, ax] = np.minimum(d[:, ax], np.abs(period - d[:, ax]))
        worst, n_c = max(worst, float(np.max(d))), n_c + 1
    out["centres"] = {"ok": worst <= 1.0e-5 and n_c > 0, "states_compared": n_c, "worst_diff_um": _num(worst)}
    return out


def census_summary(arr: dict[str, np.ndarray]) -> Optional[dict[str, Any]]:
    """Node counts and shares at the last hold census row, and every AM pair of one colour met in any census row."""
    rows = np.flatnonzero(arr["census_phase"] == 1)
    if len(rows) == 0:
        return None
    c = arr["census_nodes"][rows[-1]]
    out: dict[str, Any] = {"step": int(arr["census_step"][rows[-1]])}
    for i, region in enumerate(CENSUS_REGIONS):
        out[region] = {k: int(n) for k, n in zip(CENSUS_KINDS, c[i])}
        out[region]["share_three_or_more_fields"] = round(float(c[i][2]) / max(int(c[i][0]), 1), 6)
    met: dict[tuple[int, int], list[int]] = {}
    for r, (a, b), n in zip(arr["census_pair_row"], arr["census_pair_grains"], arr["census_pair_nodes"]):
        e = met.setdefault((int(a), int(b)), [int(arr["census_step"][r]), 0])
        e[1] = max(e[1], int(n))
    out["am_pairs_of_one_colour_at_common_nodes"] = [
        {"grains": list(k), "colour": int(arr["grain_field"][k[0]]), "first_census_step": e[0], "most_nodes": e[1]}
        for k, e in sorted(met.items())]
    return out


# ---------------------------------------------------------------------------
# 6. Files
# ---------------------------------------------------------------------------

def _replace_atomic(path: Path, writer) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp_gl_")
    try:
        with os.fdopen(fd, "wb") as fh:
            writer(fh)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def write_record(npz_path: Path, head_path: Path, arr: dict[str, np.ndarray], head: dict[str, Any]) -> None:
    _replace_atomic(npz_path, lambda fh: np.savez_compressed(fh, **arr))
    head = dict(head)
    head["sha256"] = {**head.get("sha256", {}), "record_npz": sha256_file(npz_path)}
    head["record_npz"] = Path(npz_path).name
    text = json.dumps(head, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
    _replace_atomic(head_path, lambda fh: fh.write(text.encode("utf-8")))


def read_record(head_path: Path) -> tuple[dict[str, Any], dict[str, np.ndarray]]:
    """Head and arrays; stops when the npz is not the one the head names."""
    head = json.loads(Path(head_path).read_text(encoding="utf-8"))
    if head.get("schema") != SCHEMA:
        raise GrainLoadError("RECORD_SCHEMA_UNKNOWN")
    npz = Path(head_path).with_name(head["record_npz"])
    if sha256_file(npz) != head["sha256"]["record_npz"]:
        raise GrainLoadError("RECORD_NPZ_SHA256_MISMATCH")
    with np.load(npz, allow_pickle=False) as d:
        arr = {k: d[k] for k in d.files}
    if sorted(arr) != sorted(COLUMNS):
        raise GrainLoadError("RECORD_COLUMNS_DIFFER")
    return head, arr


def verify_record(head_path: Path, receipt_path: Optional[Path] = None) -> dict[str, Any]:
    """Read back, repeat every check, compare with the head."""
    head, arr = read_record(head_path)
    errs = []
    receipt = None
    if receipt_path is not None:
        if sha256_file(receipt_path) != head["sha256"]["receipt"]:
            errs.append("RECEIPT_SHA256_MISMATCH")
        receipt = json.loads(Path(receipt_path).read_text(encoding="utf-8"))
    checks = evaluate_checks(arr, head["meta"], receipt)
    if not checks["ok"]:
        errs.append("CHECK_FAILED:" + ",".join(checks["failed"]))
    if receipt is not None and checks != head["checks"]:
        errs.append("CHECKS_DIFFER_FROM_HEAD")
    if head["status"] != STATUS_OK:
        errs.append("HEAD_STATUS:" + str(head["status"]))
    if head["sha256"].get("locked_program") != LOCKED_PROGRAM_SHA256:
        errs.append("LOCKED_PROGRAM_SHA256_DIFFERS")
    for when, st in head["full_states"].items():
        p = Path(head_path).with_name(st["file"])
        if p.exists() and sha256_file(p) != st["sha256"]:
            errs.append(f"FULL_STATE_SHA256_MISMATCH:{when}")
    return {"status": "GRAIN_LOAD_VERIFY_OK" if not errs else "GRAIN_LOAD_VERIFY_FAILED", "errors": errs, "checks": checks,
            "rows": head["rows"], "census_rows": head["census_rows"], "receipt_compared": receipt is not None}


# ---------------------------------------------------------------------------
# 7. Running
# ---------------------------------------------------------------------------

def _head_base(text: str, public: list[str], pins: dict[str, str], replacements: tuple[Replacement, ...]) -> dict[str, Any]:
    return {
        "record_only": not replacements,
        "source_changes": {"insertions": [i.name for i in INSERTIONS],
                           "replacements": [{"name": r.name, "old_sha256": r.old_sha256, "new_sha256": sha256_text(r.new_text)}
                                            for r in replacements]},
        "arguments": list(public),
        "versions": {"python": platform.python_version(), "numpy": np.__version__},
        "sha256": {"locked_program": LOCKED_PROGRAM_SHA256, "patched_program": sha256_text(text),
                   "grain_load_tool": sha256_file(Path(__file__).resolve()), "pinned_files": dict(pins),
                   "arguments": args_sha256(public)},
    }


def run_program(argv: list[str], *, record: bool = True, options: RecordOptions = RecordOptions(),
                replacements: tuple[Replacement, ...] = REPLACEMENTS, prepare=None) -> int:
    """Run the locked program with this RUN_3WAY list, record next to its receipt.  Returns the exit code.

    prepare(module) is for tests (hand-made beds).
    """
    pins = check_pins()
    pa = parse_program_args(argv)
    paths = record_paths(pa["out"])
    if record and pa["am_model"] != "full_mpm":
        raise GrainLoadError("RECORD_NEEDS_FULL_MPM")
    for p in (pa["out"], pa["save_state"], *(paths.values() if record else ())):
        if p is not None and Path(p).exists():
            raise GrainLoadError("OUTPUT_EXISTS")
    text = program_text(record, replacements=replacements)
    session = RecordSession(options, receipt=pa["out"], head_base=_head_base(text, pa["public"], pins, replacements)) if record else None
    mod = load_program(text, session.attach if session else None)
    if prepare is not None:
        prepare(mod)
    try:
        rc = int(mod.main(list(argv)))
    except GrainLoadError:
        raise
    except BaseException as exc:
        if session is not None and session.recorder is not None:
            session.write(status=STATUS_PROGRAM_EXCEPTION, program_exception=type(exc).__name__)
        raise
    if session is None or session.recorder is None:     # record off, or the program refused its arguments before the run
        print(json.dumps({"grain_load": "GRAIN_LOAD_RECORD_OFF" if session is None else "GRAIN_LOAD_NOT_STARTED", "rc": rc}))
        return rc
    head = session.write(receipt_path=pa["out"], program_rc=rc)
    for k in ("partial_npz", "partial_head"):
        if paths[k].exists():
            paths[k].unlink()
    rc_all = rc if head["status"] == STATUS_OK else RC_RECORD_FAILED
    print(json.dumps({"grain_load": head["status"], "failed_checks": head["checks"]["failed"], "record_error": head["record_error"],
                      "rows": head["rows"], "census_rows": head["census_rows"], "files": [paths["npz"].name, paths["head"].name],
                      "program_rc": rc, "rc": rc_all}))
    return rc_all


# ---------------------------------------------------------------------------
# 8. Known-answer test of the record kernels on the device (UNIT)
# ---------------------------------------------------------------------------

UNIT_M_AM, UNIT_M_SE, UNIT_CUT_GRID, UNIT_CUT_CONTACT = 3.0, 1.0, 1.0e-6, 1.0e-4   # same ratios as in the program


def unit_state(am, se, *, nx=8, ny=8, nz=12, k_am=4, k_se=4, k_floor=2, z_lid_cells=8.25, v_plate=-0.01, vz=None,
               lid=("linear", None, None), floor="k_floor", seed=0) -> dict[str, Any]:
    """Hand-made state.  am / se: lists of (colour, points in cells), one entry per grain; node masses by P2G."""
    dx = 1.0 / nx
    grains = [(c, np.atleast_2d(p), UNIT_M_AM) for c, p in am] + [(c + k_am, np.atleast_2d(p), UNIT_M_SE) for c, p in se]
    n_pts = [len(p) for _, p, _ in grains]
    x32 = (np.vstack([p for _, p, _ in grains]).astype(np.float64) * dx).astype(np.float32)
    owner = np.repeat(np.arange(len(grains)), n_pts)
    field = np.repeat([c for c, _, _ in grains], n_pts).astype(np.int32)
    xc = x32.astype(np.float64) * nx
    base = np.floor(xc - 0.5).astype(int)
    f = xc - base
    w = np.stack([0.5 * (1.5 - f) ** 2, 0.75 - (f - 1.0) ** 2, 0.5 * (f - 0.5) ** 2], axis=-1)
    share: dict[tuple, dict[int, float]] = {}            # (field, i, j, k) -> {grain: mass there}
    for p in range(len(x32)):
        for a in np.ndindex(3, 3, 3):
            wt = float(w[p, 0, a[0]] * w[p, 1, a[1]] * w[p, 2, a[2]])
            node = (int(field[p]), (base[p, 0] + a[0]) % nx, (base[p, 1] + a[1]) % ny, min(max(base[p, 2] + a[2], 0), nz - 1))
            at = share.setdefault(node, {})
            at[int(owner[p])] = at.get(int(owner[p]), 0.0) + wt * grains[owner[p]][2]
    mass = np.zeros((k_am + k_se, nx, ny, nz), dtype=np.float32)
    for node, by in share.items():
        mass[node] = sum(by.values())
    v3 = np.zeros(mass.shape + (3,), dtype=np.float32)
    v3[..., 2] = np.random.default_rng(seed).normal(0.0, 0.02, mass.shape) if vz is None else vz
    return dict(x=x32, field=field, owner=owner, n_am=len(am), n_se=len(se), n_pts_am=int(sum(n_pts[: len(am)])), share=share,
                mass=mass, v=v3, nx=nx, ny=ny, nz=nz, dx=dx, k_am=k_am, k_se=k_se, k_floor=k_floor, z_lid=z_lid_cells * dx,
                v_plate=v_plate, lid=lid, floor=floor)


def _lid_weight_np(k, st):
    kind, width, shape = st["lid"]
    zc = float(np.float32(st["z_lid"])) / st["dx"]
    if kind == "legacy":
        return 1.0 if k >= zc else 0.0
    wd = 1.0 if width is None else float(width)
    t = min(max((k + 0.5 * wd - zc) / wd, 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t) if shape == "smoothstep" else t


def reference_loads(st: dict[str, Any]) -> dict[str, np.ndarray]:
    """The rule in plain NumPy, node by node, one wall pass: load of the AM node, split by each grain's mass there."""
    top, bot = np.zeros(st["n_am"]), np.zeros(st["n_am"])
    for (f, i, j, k), by in st["share"].items():
        m, vz = float(st["mass"][f, i, j, k]), float(st["v"][f, i, j, k][2])
        if f >= st["k_am"] or m <= UNIT_CUT_GRID:
            continue
        part = np.array([by.get(g, 0.0) for g in range(st["n_am"])]) / sum(by.values())
        if k <= st["k_floor"] and vz < 0.0:
            bot += m * -vz * part
            vz = 0.0
        c, dv = _lid_weight_np(k, st), vz - float(np.float32(st["v_plate"]))
        if c > 0.0 and dv > 0.0:
            top += m * c * dv * part
    return {"top": top, "bot": bot}


def reference_census(st: dict[str, Any]) -> tuple[np.ndarray, dict[tuple[int, int], int]]:
    """Node counts [region, kind] and AM pairs of one colour, counted from the dictionary of node masses."""
    n_fields, same_am, same_se, pairs = {}, set(), set(), {}
    for (f, i, j, k), by in st["share"].items():
        if st["mass"][f, i, j, k] > np.float32(UNIT_CUT_CONTACT):
            n_fields[i, j, k] = n_fields.get((i, j, k), 0) + 1
        big = sorted(g for g, m in by.items() if m > UNIT_CUT_CONTACT)
        if len(big) >= 2:
            (same_am if f < st["k_am"] else same_se).add((i, j, k))
            if f < st["k_am"]:
                pairs[big[0], big[-1]] = pairs.get((big[0], big[-1]), 0) + 1
    k_lid = int(math.floor(st["z_lid"] / st["dx"]))
    out = np.zeros((len(CENSUS_REGIONS), len(CENSUS_KINDS)), dtype=np.int64)
    for s, inside in enumerate((lambda k: True, lambda k: k in (k_lid, k_lid - 1), lambda k: _lid_weight_np(k, st) > 0.0)):
        counts = [n for (_, _, k), n in n_fields.items() if inside(k)]
        out[s] = [len(counts), sum(n == 2 for n in counts), sum(n >= 3 for n in counts),
                  sum(inside(k) for _, _, k in same_am), sum(inside(k) for _, _, k in same_se)]
    return out, pairs


def run_unit_state(ti, st: dict[str, Any], *, options: RecordOptions = RecordOptions(bin_points=5)) -> tuple[dict, dict]:
    """Put a hand-made state on the device and let the record kernels see it as in the program (both wall passes)."""
    n, n_g = len(st["x"]), st["n_am"]
    shape = st["mass"].shape
    x, fid = ti.Vector.field(3, dtype=ti.f32, shape=n), ti.field(dtype=ti.i32, shape=n)
    grid_v, grid_m = ti.Vector.field(3, dtype=ti.f32, shape=shape), ti.field(dtype=ti.f32, shape=shape)
    sums = [ti.field(dtype=ti.f32, shape=()) for _ in range(4)]
    x.from_numpy(st["x"])
    fid.from_numpy(st["field"])
    grid_v.from_numpy(st["v"])
    grid_m.from_numpy(st["mass"])
    kind, width, form = st["lid"]
    npa = st["n_pts_am"]
    loc = dict(
        ti=ti, am_model="full_mpm", x=x, v=x, C=x, F=x, fid=fid, ph=fid, grid_v=grid_v, grid_m=grid_m, fids_all=st["field"],
        am_gid_pts=st["owner"][:npa], se_gid_pts=st["owner"][npa:] - n_g, am_r_box=np.full(n_g, st["dx"]), n_am=n_g,
        n_se=st["n_se"], n_pts_am=npa, n_pts=n, n_fields=shape[0], k_am=st["k_am"], nx=st["nx"], ny=st["ny"], nz=st["nz"],
        dx=st["dx"], inv_dx=float(st["nx"]), lx_um=float(st["nx"]), ly_um=float(st["ny"]), ly_box=st["ny"] / st["nx"],
        box_area=st["ny"] / st["nx"], shift_xyz=[0.0, 0.0, 0.0], z_floor_box=st["k_floor"] * st["dx"], z_lid_init=st["z_lid"],
        floor_k_on=(st["floor"] == "k_floor"), k_floor_pin=(st["k_floor"] if st["floor"] == "k_floor" else -1),
        lid_linear=(kind != "legacy"), lid_ramp_on=(width is not None), lid_ramp_smooth=(form == "smoothstep"),
        lid_ramp_half=0.5 * float(width) if width is not None else 0.5,
        lid_ramp_inv=1.0 / float(width) if width is not None else 1.0, m_cut_grid=UNIT_CUT_GRID, m_cut_contact=UNIT_CUT_CONTACT,
        rho_am_rel_val=UNIT_M_AM, pvol_am=1.0, pvol_se=UNIT_M_SE, dt=1.0, v_wall=0.0, frame_ptop_se_sum=sums[0],
        frame_ptop_am_sum=sums[1], frame_pbot_se_sum=sums[2], frame_pbot_am_sum=sums[3],
    )
    rec = GrainLoadRecorder(loc, options)

    @ti.kernel
    def both_passes(z_lid: ti.f32, v_plate_z: ti.f32):
        rec.wall_pass(0, z_lid, v_plate_z)
        rec.wall_pass(1, z_lid, v_plate_z)

    rec.zero()
    both_passes(st["z_lid"], st["v_plate"])
    return rec.read_frame("hold", 1, 1, st["z_lid"], 1), rec.read_census("hold", 1, 1, st["z_lid"])


def unit_cases() -> list[tuple[str, dict[str, Any]]]:
    rng = np.random.default_rng(7)

    def blob(c, m):
        return np.asarray(c) + rng.uniform(-1.4, 1.4, (m, 3))

    # AM grains 0 and 1: one colour, common nodes; grain 2 wraps around the box; grain 3 is far below the lid.
    # SE grains 0 and 1: one colour, common nodes, inside AM grain 0's cells: nodes with two and three bodies.
    am = [(0, blob((2.0, 2.0, 7.4), 24)), (0, blob((3.6, 2.4, 7.1), 16)), (1, blob((0.2, 6.9, 7.6), 20)), (2, blob((5.0, 5.0, 2.4), 24))]
    se = [(0, blob((2.5, 3.0, 6.6), 12)), (0, blob((4.4, 3.2, 6.4), 12)), (1, blob((1.6, 1.0, 6.9), 12)), (3, blob((6.0, 6.0, 4.0), 12))]
    return [(name, unit_state(am, se, lid=lid, floor=floor, z_lid_cells=7.8)) for name, lid, floor in (
        ("linear", ("linear", None, None), "k_floor"), ("ramp3", ("linear", 3.0, "linear"), "k_floor"),
        ("smooth2", ("linear", 2.0, "smoothstep"), "k_floor"), ("legacy", ("legacy", None, None), "legacy"))]


def unit_check(arch: str = "cpu") -> dict[str, Any]:
    """Record kernels against the NumPy rules on hand-made states: seconds, also on the GPU, before a day-long run."""
    import taichi as ti  # noqa: PLC0415
    res: dict[str, Any] = {}
    for name, st in unit_cases():
        ti.init(arch=ti.cuda if arch == "cuda" else ti.cpu, default_fp=ti.f32)
        got_arch = str(ti.cfg.arch).split(".")[-1]
        (row, cen), ref, (ref_nodes, ref_pairs) = run_unit_state(ti, st), reference_loads(st), reference_census(st)
        area = st["ny"] / st["nx"]
        top, bot = row["p_top_grain_gpa"] * area, row["p_bot_grain_gpa"] * area      # two passes over the same node values
        err = max(np.max(np.abs(got - 2.0 * ref[k])) / np.max(ref[k]) for k, got in (("top", top), ("bot", bot)))
        zero = bool(np.all(top[ref["top"] == 0.0] == 0.0) and np.all(bot[ref["bot"] == 0.0] == 0.0) and top[3] == 0.0)
        census = bool(np.array_equal(cen["nodes"], ref_nodes) and {(a, b): n for a, b, n in cen["pairs"]} == ref_pairs)
        res[name] = {"worst_rel_diff": float(err), "zero_where_no_reach": zero, "node_census_equal": census, "arch": got_arch,
                     "shared_part_of_lid_load": float(row["shared_top_gpa"] / row["node_top_gpa"]),
                     "nodes_in_bed": cen["nodes"][0].tolist(),
                     "ok": bool(err < 5.0e-5 and zero and census and row["shared_top_gpa"] > 0.0 and (arch != "cuda" or got_arch == "cuda"))}
    return {"status": "GRAIN_LOAD_UNIT_OK" if all(r["ok"] for r in res.values()) else "GRAIN_LOAD_UNIT_FAILED", "cases": res}


# ---------------------------------------------------------------------------
# 9. Command line
# ---------------------------------------------------------------------------

def check_report() -> dict[str, Any]:
    pins = check_pins()
    return {
        "status": "GRAIN_LOAD_CHECK_OK", "locked_program_sha256": LOCKED_PROGRAM_SHA256,
        "patched_program_sha256": sha256_text(program_text(True)), "record_off_text_sha256": sha256_text(program_text(False)),
        "grain_load_tool_sha256": sha256_file(Path(__file__).resolve()), "insertions": [i.name for i in INSERTIONS],
        "replacements": [r.name for r in REPLACEMENTS], "pinned_files": pins,
        "arms": {a: {"arguments_sha256": args_sha256(parse_program_args(arm_args(a, Path("out")))["public"])} for a in ARMS},
    }


def main(argv: Optional[list[str]] = None) -> int:
    d = RecordOptions()
    ap = argparse.ArgumentParser(description="Per-grain lid load record for the locked 3D MPM program (record only)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("CHECK")
    sub.add_parser("SHOW_PATCH")
    ra = sub.add_parser("RUN_ARM")
    ra.add_argument("--arm", required=True)
    ra.add_argument("--out-dir", required=True)
    ra.add_argument("--arch", default="cuda", choices=("cpu", "cuda"))
    rg = sub.add_parser("RUN")
    for p in (ra, rg):
        p.add_argument("--record", default="on", choices=("on", "off"))
        p.add_argument("--load-frames", type=int, default=d.load_frames)
        p.add_argument("--census-every", type=int, default=d.census_every)
        p.add_argument("--full-state", default=d.full_state, choices=FULL_STATE_CHOICES)
    rg.add_argument("program_args", nargs=argparse.REMAINDER)
    ve = sub.add_parser("VERIFY")
    ve.add_argument("--head", required=True, type=Path)
    ve.add_argument("--receipt", type=Path, default=None)
    un = sub.add_parser("UNIT")
    un.add_argument("--arch", default="cpu", choices=("cpu", "cuda"))
    a = ap.parse_args(argv)
    try:
        if a.cmd == "CHECK":
            print(json.dumps(check_report(), indent=1))
            return 0
        if a.cmd == "SHOW_PATCH":
            old, new = program_text(False), program_text(True)
            print("\n".join(difflib.unified_diff(old.split("\n"), new.split("\n"), LOCKED_PROGRAM_NAME, "with record", lineterm="", n=1)))
            return 0
        if a.cmd == "UNIT":
            res = unit_check(a.arch)
            print(json.dumps(res, indent=1))
            return 0 if res["status"] == "GRAIN_LOAD_UNIT_OK" else RC_RECORD_FAILED
        if a.cmd == "VERIFY":
            res = verify_record(a.head, a.receipt)
            print(json.dumps(res, indent=1))
            return 0 if res["status"] == "GRAIN_LOAD_VERIFY_OK" else RC_RECORD_FAILED
        if a.cmd == "RUN_ARM":
            args = arm_args(a.arm, Path(a.out_dir), a.arch)
        else:
            args = a.program_args[1:] if a.program_args[:1] == ["--"] else a.program_args
        return run_program(args, record=(a.record == "on"),
                           options=RecordOptions(a.load_frames, a.census_every, a.full_state))
    except GrainLoadError as exc:
        print(json.dumps({"grain_load": "GRAIN_LOAD_REFUSED", "code": str(exc.args[0])}), file=sys.stderr)
        return RC_REFUSED


if __name__ == "__main__":
    sys.exit(main())
