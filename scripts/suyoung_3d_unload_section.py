#!/usr/bin/env python3
"""Suyoung 3D press -> unload x-z section figure — CPU post-processing of one RUN_3WAY state (no taichi).

Development data only · grid not converged (표지 '개발 자료 · 격자 미수렴').  [DEM 우선 (수영)] (나) 계산 계획 §1 · §4.

Inputs = the receipt `out_ulsec/<arm>.json` and the state `out_ulsec/<arm>_state.npz` of the run block
`docs/reviews/suyoung_3d_unload_section_20261221/ulsec_run.sh` (arm `ulsec_m3_mu25_v0025_8c_s101`).
Gates (fail closed · nothing is written on a refusal · rc 1):
  PRODUCER  the imported producer files = the Wave 1G pin table (scripts/suyoung_3d_wave1g.py).
  T7        sha256(state) == --expect-sha256 == receipt state_npz_sha256 · receipt = strict JSON.
  T8        end criteria = the run block endcheck (bindings · status · reached_target · detached ·
            detach_stabilization_complete · recontact_after_detach · verdict consistency).  A recontact-only
            receipt is drawn with the chip '탈압 재접촉' (rc 10, like the run block's UNLOAD_RECONTACT_HOLD).
  STRUCT    receipt <-> state consistency (names · counts · shapes · heights · stored-map porosity).
  T1        the stored load / unload points repainted with the producer's own rules (steps 1-3 of
            compute_voxel_metrics_and_tau2, its helpers imported, defaults read from its signature) are bit
            identical to sid_vox_load / sid_vox_ul · grain-id maps equal on every assigned cell + the drawn planes.
  T2        the pre-press state (a) is rebuilt with prepare_shifted_3way_initial_state from the receipt inputs
            (+ am_wt_frac from the pinned WAVE1G_COMMON_SPEC) · pack_sha256 = state = seed pin and more.  If it
            does not match, (a) is NOT drawn (no approximation) and rc = 3.
Outputs (out dir must be empty): section_main.{svg,png} · section_si.{svg,png} · void_fraction_z.csv ·
section_data.npz (small · re-render with --render-from) · summary.json · caption.txt.
The figure cannot show accumulated plastic strain (the model does not track it) or stress (F is not stored).
"""
from __future__ import annotations

import argparse
import csv
import datetime
import glob
import hashlib
import inspect
import json
import logging
import math
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

TOOL_VERSION = "ulsec_section_v1"
FIG_LABEL = "개발 자료 · 격자 미수렴"
CHIP_RECONTACT = "탈압 재접촉"
DRAFT_MARK = "초안"

# ---- run block constants (docs/reviews/suyoung_3d_unload_section_20261221/ulsec_run.sh · run_endcheck) ----
ARM = "ulsec_m3_mu25_v0025_8c_s101"
RUN_LABEL = "DEVELOPMENT_DATA_ONLY / ULSEC_M3_8C_UNLOAD_SECTION_GRID_UNCONVERGED_LAB20261014"
OUT_REL = "out_ulsec"
EXPECT_SEED = 101
EXPECT_CELLS_DEFAULT = 8
VERDICT_KEYS = ("real_load_reached", "u4_unload_clean", "finite_ok", "detach_ok",
                "stabilization_complete", "recontact_free", "u4_real_load_verified")
RECONTACT_ONLY = {"real_load_reached": True, "u4_unload_clean": True, "finite_ok": True,
                  "stabilization_complete": True, "recontact_free": False, "detach_ok": False,
                  "u4_real_load_verified": False}
EXPECT_STR_RUN = {
    "bc_fix_generation": "w1f_route_ii_bc_v2",
    "am_model": "full_mpm",
    "dens_gen": "lab20261014",
    "arch": "cuda",
    "lid_control": "two_stage_servo",
    "floor_bc": "k_floor",
    "lid_bc": "linear",
}                                   # + pack_sha256 = WAVE1G_SEED_PACK_SHA256[101] (read from the pin table)
EXPECT_NUM = {"platen_mach": 0.0025, "mu_am_se": 0.25, "mu_am_am": 0.25, "mu_se_se": 0.0, "target_gpa": 0.3}

RC_PASS, RC_REFUSED, RC_PARTIAL, RC_RECONTACT = 0, 1, 3, 10

# ---- colours (ep04 s20 colour words · docs/avi/ep04_mpm/sources.md s13; AM fill = build_scenes.py AM_FILL;
#      every SE shade passes the ep04 review purple rule B - R > 60 and B > 170 — review/s4_fix_r2_20261215.md) ----
AM_RGB = (0xDE / 255.0, 0xD6 / 255.0, 0xCF / 255.0)
SE_SHADES = np.array([(118, 82, 196), (158, 124, 228), (98, 66, 182), (140, 104, 214),
                      (108, 92, 206), (166, 140, 236), (127, 72, 192), (92, 58, 174)], dtype=np.float64) / 255.0
LINE_STYLE = {"a": ("#9A9A9A", (0, (5, 1.5, 1, 1.5))), "b": ("#4B2E83", "-"), "c": ("#D17A22", "-")}  # (a) dash-dot
# (the gray DASHED line is reserved for the (b) bed height drawn in (c))

_PRODUCER = None


class Refused(Exception):
    """A gate refused the inputs (fail closed)."""

    def __init__(self, gate, msg):
        super().__init__(f"[{gate}] {msg}")
        self.gate = gate
        self.msg = msg


def import_producer():
    """(benchmark, stage4_dev, wave1g) — module imports only; taichi is imported inside producer functions only."""
    global _PRODUCER
    if _PRODUCER is None:
        import suyoung_3d_am_benchmark as bm  # noqa: PLC0415
        import suyoung_3d_stage4_dev as s3d  # noqa: PLC0415
        import suyoung_3d_wave1g as w1g  # noqa: PLC0415
        _PRODUCER = (bm, s3d, w1g)
    return _PRODUCER


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def is_hex64(s):
    return isinstance(s, str) and len(s) == 64 and all(c in "0123456789abcdef" for c in s)


def _log(msg):
    print(f"[ulsec] {msg}", flush=True)


def _peak_rss_mb():
    try:
        import resource  # noqa: PLC0415
        return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)
    except Exception:  # noqa: BLE001 — not on every platform
        return None


# ===================================================================== input gates
def strict_json_load(raw):
    """Receipt parser = the run block's strict_json (duplicate keys · NaN · Inf refused)."""
    def pairs(ps):
        d = {}
        for k, v in ps:
            if k in d:
                raise ValueError(f"duplicate key {k!r}")
            d[k] = v
        return d

    def bad_const(s):
        raise ValueError(f"non-finite constant {s}")

    def fin(s):
        v = float(s)
        if not math.isfinite(v):
            raise ValueError("non-finite float")
        return v

    try:
        return json.loads(bytes(raw).decode("utf-8"), object_pairs_hook=pairs, parse_constant=bad_const,
                          parse_float=fin)
    except Exception as exc:  # noqa: BLE001
        raise Refused("T7", f"receipt is not strict JSON: {exc}") from None


def gate_producer():
    """The imported producer files must equal the Wave 1G pin table (T1 then binds the painting rules)."""
    bm, s3d, w1g = import_producer()
    pins = dict(w1g.WAVE1G_PRODUCER_SHA256)
    got = {}
    for fn in pins:
        p = SCRIPTS / fn
        got[fn] = sha256_file(p) if p.is_file() else None
    for mod, fn in ((bm, "suyoung_3d_am_benchmark.py"), (s3d, "suyoung_3d_stage4_dev.py")):
        if Path(mod.__file__).resolve() != (SCRIPTS / fn).resolve():
            raise Refused("PRODUCER", f"imported {fn} is not the file next to this tool")
    bad = [fn for fn in pins if got[fn] != pins[fn]]
    if bad:
        raise Refused("PRODUCER", f"producer files differ from the pin table: {bad}")
    got["suyoung_3d_wave1g.py"] = sha256_file(Path(w1g.__file__).resolve())
    return got


def gate_t7_sha(state_path, expect_sha256, receipt):
    if not is_hex64(expect_sha256):
        raise Refused("T7", "--expect-sha256 must be 64 lowercase hex characters")
    actual = sha256_file(state_path)
    if actual != expect_sha256:
        raise Refused("T7", f"state sha256 {actual[:12]}… != --expect-sha256 {expect_sha256[:12]}…")
    if receipt.get("state_npz_sha256") != actual:
        raise Refused("T7", f"state sha256 {actual[:12]}… != receipt state_npz_sha256")
    return actual


def gate_t8_endcheck(rec, expect_cells=EXPECT_CELLS_DEFAULT):
    """Mirror of the run block endcheck (receipt part · no done marker here).  PASS / UNLOAD_RECONTACT_HOLD or refuse."""
    _bm, _s3d, w1g = import_producer()
    if isinstance(expect_cells, bool) or not isinstance(expect_cells, int) or expect_cells < 1:
        raise Refused("T8", "expect_cells must be a positive int")
    if not isinstance(rec, dict):
        raise Refused("T8", "receipt is not an object")
    expect_int = {"cells_per_d_se": int(expect_cells), "seed": EXPECT_SEED}
    expect_str = dict(EXPECT_STR_RUN, pack_sha256=w1g.WAVE1G_SEED_PACK_SHA256[EXPECT_SEED])
    rs = []
    if rec.get("name") != ARM:
        rs.append("receipt_name_mismatch")
    if rec.get("label") != RUN_LABEL:
        rs.append("receipt_label_mismatch")
    if rec.get("save_state_path") != OUT_REL + "/" + ARM + "_state.npz":
        rs.append("receipt_save_state_path_mismatch")
    for k in ("physics_result", "stage3_go", "three_dimensional_go"):
        if (k not in rec) or (rec[k] is not False):
            rs.append("receipt_" + k + "_not_false")
    for k, want in expect_int.items():
        v = rec.get(k)
        if not ((type(v) is int) and v == want):
            rs.append("receipt_binding:" + k)
    for k, want in expect_str.items():
        v = rec.get(k)
        if not (isinstance(v, str) and v == want):
            rs.append("receipt_binding:" + k)
    for k, want in EXPECT_NUM.items():
        v = rec.get(k)
        if not (isinstance(v, (int, float)) and (not isinstance(v, bool)) and float(v) == want):
            rs.append("receipt_binding:" + k)
    nf = rec.get("nonfinite_count")
    if not ((type(nf) is int) and nf == 0):
        rs.append("nonfinite_count_not_0")
    for k in ("reached_target", "detached", "detach_stabilization_complete"):
        if rec.get(k) is not True:
            rs.append(k + "_not_true")
    rcd = rec.get("recontact_after_detach")
    if not isinstance(rcd, bool):
        rs.append("recontact_after_detach_not_bool")
    cnt = rec.get("recontact_event_count")
    if not ((type(cnt) is int) and cnt >= 0):
        rs.append("recontact_event_count_invalid")
    status = rec.get("status")
    if status not in ("AM_3WAY_PASS", "AM_3WAY_INCOMPLETE"):
        rs.append("status_unknown")
    verdict = rec.get("verdict")
    vals = {}
    if not isinstance(verdict, dict):
        rs.append("verdict_missing")
    else:
        for k in VERDICT_KEYS:
            if not isinstance(verdict.get(k), bool):
                rs.append("verdict_key_invalid:" + k)
            else:
                vals[k] = verdict[k]
    if rs:
        raise Refused("T8", ";".join(rs))
    det, stab = rec["detached"], rec["detach_stabilization_complete"]
    inc = []
    if not (vals["u4_real_load_verified"] == (vals["real_load_reached"] and vals["u4_unload_clean"]
                                              and vals["finite_ok"] and vals["detach_ok"])):
        inc.append("u4_real_load_verified")
    if not (vals["detach_ok"] == (det and stab and (not rcd))):
        inc.append("detach_ok")
    if not (vals["stabilization_complete"] == stab):
        inc.append("stabilization_complete")
    if not (vals["recontact_free"] == (not rcd)):
        inc.append("recontact_free")
    if not (vals["finite_ok"] == (nf == 0)):
        inc.append("finite_ok")
    if not (rcd == (cnt >= 1)):
        inc.append("recontact_event_count")
    if not ((status == "AM_3WAY_PASS") == vals["u4_real_load_verified"]):
        inc.append("status_vs_u4_real_load_verified")
    if inc:
        raise Refused("T8", "receipt_inconsistent:" + "|".join(inc))
    if status == "AM_3WAY_PASS" and rcd is False and cnt == 0 and all(vals[k] for k in VERDICT_KEYS):
        return {"cls": "PASS", "recontact": False, "chips": [FIG_LABEL]}
    mism = [k for k, want in RECONTACT_ONLY.items() if vals[k] is not want]
    if status == "AM_3WAY_INCOMPLETE" and rcd is True and cnt >= 1 and not mism:
        return {"cls": "UNLOAD_RECONTACT_HOLD", "recontact": True, "chips": [FIG_LABEL, CHIP_RECONTACT]}
    raise Refused("T8", "not a clean pass and not recontact-only" + ((":" + "|".join(mism)) if mism else ""))


# ===================================================================== state · structure
def load_state(path):
    try:
        with np.load(path, allow_pickle=False) as z:
            return {k: z[k] for k in z.files}
    except Exception as exc:  # noqa: BLE001
        raise Refused("STRUCT", f"state npz does not load without pickle: {exc}") from None


def _sv(state, key):
    a = np.asarray(state[key])
    return a.item() if a.shape == () else a.reshape(-1)[0].item()


_STATE_KEYS = ("se_pts_load", "se_pts_ul", "se_gids", "se_fids", "am_centers_load_box", "am_centers_ul_box",
               "am_radii_box", "z_floor_box", "z_after_load", "z_bed_ul_um", "z_bed_load_um", "dx", "lx_um", "ly_um",
               "lz_um", "nx", "ny", "pvol_se_box", "pvol_am_box", "grid_origin_shift_dx", "seed", "pack_sha256",
               "am_model", "arm_name", "mu_am_se", "platen_mach", "cells_per_d_se", "am_pts_load", "am_pts_ul",
               "am_gids", "sid_vox_load", "sid_vox_ul", "vox_se_gid_load", "vox_se_gid_ul", "dens_gen",
               "bc_fix_generation", "floor_bc", "lid_bc", "lid_control")


def map_porosity(vox):
    """Producer eps_voxel definition: 1 - phi_SE - phi_AM over the whole map."""
    bm = import_producer()[0]
    n = float(vox.size)
    return 1.0 - float(np.sum(vox == bm.SID_SE)) / n - float(np.sum(vox == bm.SID_AM_P)) / n


def gate_structure(rec, state, expect_cells=EXPECT_CELLS_DEFAULT):
    bm = import_producer()[0]
    miss = [k for k in _STATE_KEYS if k not in state]
    if miss:
        raise Refused("STRUCT", f"state lacks keys {miss}")
    rs = []

    def chk(ok, msg):
        if not ok:
            rs.append(msg)

    try:
        nx, ny = int(_sv(state, "nx")), int(_sv(state, "ny"))
        lx, ly, lz = float(_sv(state, "lx_um")), float(_sv(state, "ly_um")), float(_sv(state, "lz_um"))
        zf = float(_sv(state, "z_floor_box"))
        cells = int(_sv(state, "cells_per_d_se"))
        chk(str(_sv(state, "arm_name")) == rec.get("name"), "arm_name != receipt name")
        chk(int(_sv(state, "seed")) == rec.get("seed"), "seed")
        chk(str(_sv(state, "pack_sha256")) == rec.get("pack_sha256"), "pack_sha256")
        chk(str(_sv(state, "am_model")) == rec.get("am_model"), "am_model")
        chk(cells == rec.get("cells_per_d_se") == int(expect_cells), "cells_per_d_se")
        chk(float(_sv(state, "mu_am_se")) == rec.get("mu_am_se"), "mu_am_se")
        chk(float(_sv(state, "platen_mach")) == rec.get("platen_mach"), "platen_mach")
        grid = rec.get("grid") or [None, None]
        chk(nx == grid[0] and ny == grid[1], "nx / ny != receipt grid")
        chk(nx == int(round(lx * cells)), "nx != lx_um * cells")
        chk([lx, ly, lz] == list(rec.get("box_um") or []), "box_um")
        chk(float(_sv(state, "dx")) == 1.0 / float(nx), "dx != 1/nx")
        chk(round(zf, 6) == rec.get("z_floor_box"), "z_floor_box")
        chk(round(float(_sv(state, "z_after_load")), 6) == rec.get("z_after_load_box"), "z_after_load_box")
        zbl, zbu = float(_sv(state, "z_bed_load_um")), float(_sv(state, "z_bed_ul_um"))
        chk(round(zbl, 4) == rec.get("z_bed_load_um"), "z_bed_load_um")
        chk(round(zbu, 4) == rec.get("z_bed_unload_um"), "z_bed_unload_um")
        chk(round((zbu - zbl) / max(zbl, 1e-6) * 100.0, 3) == rec.get("springback_pct"), "springback_pct")
        chk([float(v) for v in np.asarray(state["grid_origin_shift_dx"]).reshape(-1)]
            == [float(v) for v in (rec.get("grid_origin_shift_dx") or [])], "grid_origin_shift_dx")
        for k in ("dens_gen", "bc_fix_generation", "floor_bc", "lid_bc", "lid_control"):
            chk(str(_sv(state, k)) == rec.get(k), k)
        n_se, n_am = rec.get("n_points_se"), rec.get("n_points_am")
        for k in ("se_pts_load", "se_pts_ul"):
            a = state[k]
            chk(a.dtype == np.float32 and a.shape == (n_se, 3), f"{k} shape/dtype")
            chk(bool(np.all(np.isfinite(a))), f"{k} not finite")
        for k in ("am_pts_load", "am_pts_ul"):
            a = state[k]
            chk(a.dtype == np.float32 and a.shape == (n_am, 3), f"{k} shape/dtype")
            chk(bool(np.all(np.isfinite(a))), f"{k} not finite")
        chk(state["se_gids"].shape == (n_se,) and state["se_fids"].shape == (n_se,), "se_gids / se_fids length")
        chk(state["am_gids"].shape == (n_am,), "am_gids length")
        n_am_s = rec.get("n_am")
        for k in ("am_centers_load_box", "am_centers_ul_box"):
            chk(state[k].shape == (n_am_s, 3) and bool(np.all(np.isfinite(state[k]))), k)
        chk(state["am_radii_box"].shape == (n_am_s,), "am_radii_box")
        for mk, gk, vk, ztop in (("sid_vox_load", "vox_se_gid_load", "voxel_load", float(_sv(state, "z_after_load"))),
                                 ("sid_vox_ul", "vox_se_gid_ul", "voxel_unload", zf + zbu / lx)):
            v, g = state[mk], state[gk]
            vr = rec.get(vk) or {}
            nz_want = max(4, int(round((ztop - zf) / (1.0 / float(nx)))))
            chk(v.dtype == np.uint8 and v.ndim == 3 and list(v.shape) == list(vr.get("vox_grid") or []),
                f"{mk} shape != receipt {vk}.vox_grid")
            chk(v.shape == (nx, ny, nz_want), f"{mk} nz != producer rule for its top")
            chk(g.shape == v.shape and np.issubdtype(g.dtype, np.integer), f"{gk} shape/dtype")
            chk(bool(np.all(np.isin(v, (bm.SID_VOID, bm.SID_AM_P, bm.SID_SE)))), f"{mk} has unknown phase codes")
            if v.size:
                n = float(v.size)
                p_se = float(np.sum(v == bm.SID_SE)) / n
                p_am = float(np.sum(v == bm.SID_AM_P)) / n
                chk(round(1.0 - p_se - p_am, 5) == vr.get("eps_voxel"), f"{mk} porosity != receipt {vk}.eps_voxel")
                chk(round(p_se, 5) == vr.get("phi_se_voxel") and round(p_am, 5) == vr.get("phi_am_voxel"),
                    f"{mk} phase fractions != receipt {vk}")
    except Refused:
        raise
    except Exception as exc:  # noqa: BLE001 — malformed state / receipt value
        raise Refused("STRUCT", f"malformed state or receipt: {type(exc).__name__}: {exc}") from None
    if rs:
        raise Refused("STRUCT", "; ".join(rs))
    return True


# ===================================================================== painting (producer steps 1-3)
def producer_paint_defaults():
    bm = import_producer()[0]
    sig = inspect.signature(bm.compute_voxel_metrics_and_tau2)
    return float(sig.parameters["occ_threshold"].default), int(sig.parameters["ppc_axis"].default)


def _fill_gid_planes(vox, gid, se_arr, g_se, nx_i, ny_i, nz_bed, dx, ppc_a, z_origin, planes):
    """The producer's B-spline gid fill restricted to whole y-planes (exact on those planes).

    The helper's vote for a voxel uses only SE points with |MIC dy| <= 2.5 dx of the voxel centre and sums with
    fsum(sorted()), so feeding it the points of a 3 dx slab around the planes gives the same result there.  Its last
    fallback (no point within 2.5 dx -> nearest of ALL points) is redone with the full point set.
    """
    bm = import_producer()[0]
    planes = sorted({int(p) for p in planes})
    miss = (vox == bm.SID_SE) & (gid < 0)
    on = np.zeros(ny_i, dtype=bool)
    on[planes] = True
    off_miss = miss & ~on[None, :, None]
    work = gid.copy()
    work[off_miss] = 0
    ly_box = float(ny_i) * float(dx)
    lx_box = float(nx_i) * float(dx)
    keep = np.zeros(len(se_arr), dtype=bool)
    for iy in planes:
        cy = (float(iy) + 0.5) * float(dx)
        ddy = ((se_arr[:, 1] - cy + 0.5 * ly_box) % ly_box) - 0.5 * ly_box
        keep |= np.abs(ddy) <= 3.0 * float(dx)
    sub, gsub = se_arr[keep], g_se[keep]
    rad = 2.5 * float(dx)
    lonely = []
    for vx_i, vy_i, vz_i in zip(*[a.tolist() for a in np.nonzero(miss & on[None, :, None])]):
        cx = (float(vx_i) + 0.5) * float(dx)
        cy = (float(vy_i) + 0.5) * float(dx)
        cz = float(z_origin) + (float(vz_i) + 0.5) * float(dx)
        ddx = ((sub[:, 0] - cx + 0.5 * lx_box) % lx_box) - 0.5 * lx_box
        ddy = ((sub[:, 1] - cy + 0.5 * ly_box) % ly_box) - 0.5 * ly_box
        if not np.any((np.abs(ddx) <= rad) & (np.abs(ddy) <= rad) & (np.abs(sub[:, 2] - cz) <= rad)):
            lonely.append((vx_i, vy_i, vz_i))
    n = bm._fill_missing_se_voxel_grain_ids_bspline_invariant(vox, work, sub, gsub, nx_i, ny_i, nz_bed, dx, ppc_a,
                                                             z_origin)
    if lonely:
        w2 = gid.copy()
        w2[miss] = 0
        for t in lonely:
            w2[t] = -1
        bm._fill_missing_se_voxel_grain_ids_bspline_invariant(vox, w2, se_arr, g_se, nx_i, ny_i, nz_bed, dx, ppc_a,
                                                             z_origin)
        for t in lonely:
            work[t] = w2[t]
    work[off_miss] = -1
    return work, int(n)


def paint_phase_map(se_pts, am_centers, am_radii, nx, ny, z_floor_box, z_top_box, *, am_pts=None, se_gids=None,
                    pvol_se=None, pvol_am=None, occ_threshold=None, ppc_axis=None, gid_fill="all"):
    """Steps 1-3 of the producer's compute_voxel_metrics_and_tau2 (no contact / FV / shape stats), same helpers.

    gid_fill: None (no B-spline gid fill) · "all" (the producer's fill, whole map) · iterable of y-planes.
    """
    bm = import_producer()[0]
    thr_d, ppc_d = producer_paint_defaults()
    thr = float(thr_d if occ_threshold is None else occ_threshold)
    ppc_a = max(1, int(ppc_d if ppc_axis is None else ppc_axis))
    nx_i, ny_i = int(nx), int(ny)
    dx = 1.0 / float(nx_i)
    z_origin = float(z_floor_box)
    nz_bed = max(4, int(round((float(z_top_box) - z_origin) / dx)))
    ppc_vol = float(ppc_a ** 3)
    vol_vox = dx ** 3
    h_sub = dx / float(ppc_a)
    nx_s, ny_s, nz_s = nx_i * ppc_a, ny_i * ppc_a, nz_bed * ppc_a
    vox = np.zeros((nx_i, ny_i, nz_bed), dtype=np.uint8)
    vox_se_gid = None

    # 1. SE occupancy
    cnt_se = np.zeros((nx_i, ny_i, nz_bed), dtype=np.int32)
    se_arr = np.asarray(se_pts, dtype=np.float64) if se_pts is not None else np.zeros((0, 3), dtype=np.float64)
    if se_gids is not None:
        g_se = bm._validate_nonneg_int64_grain_ids(se_gids, context="se_grain_ids_pts", expected_len=len(se_arr))
    else:
        g_se = None
    if len(se_arr) > 0:
        ix = np.floor(se_arr[:, 0] * nx_i).astype(np.int32) % nx_i
        iy = np.floor(se_arr[:, 1] * nx_i).astype(np.int32) % ny_i
        iz = np.floor((se_arr[:, 2] - z_origin) / dx).astype(np.int32)
        valid = (iz >= 0) & (iz < nz_bed)
        np.add.at(cnt_se, (ix[valid], iy[valid], iz[valid]), 1)
        if g_se is not None:
            vox_se_gid = bm.assign_voxel_se_grain_ids_invariant(
                ix[valid], iy[valid], iz[valid], g_se[valid], (nx_i, ny_i, nz_bed))
        del ix, iy, iz, valid
        nz_c = cnt_se[cnt_se > 0]
        eff_ppc_se = ppc_vol if (len(nz_c) > 0 and float(np.percentile(nz_c, 90)) >= 4.0) else 1.0
        coarse_1pt_se = ((pvol_se is not None and float(pvol_se) >= 0.5 * vol_vox)
                         or (pvol_se is None and eff_ppc_se == 1.0))
        if coarse_1pt_se:
            if pvol_se is not None and float(pvol_se) > 0.0:
                occ_se = cnt_se.astype(np.float64) * (float(pvol_se) / vol_vox)
            else:
                occ_se = cnt_se.astype(np.float64)
        else:
            pv_se = float(pvol_se) if (pvol_se is not None and float(pvol_se) > 0.0) else (h_sub ** 3)
            occ_se_sub = bm._deposit_bspline2_sub_occ(se_arr, pv_se, nx_s, ny_s, nz_s, h_sub, z_origin)
            occ_se = occ_se_sub.reshape(nx_i, ppc_a, ny_i, ppc_a, nz_bed, ppc_a).mean(axis=(1, 3, 5))
            del occ_se_sub
    else:
        occ_se = np.zeros((nx_i, ny_i, nz_bed), dtype=np.float64)
    del cnt_se

    # 2. AM occupancy
    if am_pts is not None and len(am_pts) > 0:
        am_arr = np.asarray(am_pts, dtype=np.float64)
        cnt_am = np.zeros((nx_i, ny_i, nz_bed), dtype=np.int32)
        ix_a = np.floor(am_arr[:, 0] * nx_i).astype(np.int32) % nx_i
        iy_a = np.floor(am_arr[:, 1] * nx_i).astype(np.int32) % ny_i
        iz_a = np.floor((am_arr[:, 2] - z_origin) / dx).astype(np.int32)
        valid_a = (iz_a >= 0) & (iz_a < nz_bed)
        np.add.at(cnt_am, (ix_a[valid_a], iy_a[valid_a], iz_a[valid_a]), 1)
        del ix_a, iy_a, iz_a, valid_a
        nz_ca = cnt_am[cnt_am > 0]
        eff_ppc_am = ppc_vol if (len(nz_ca) > 0 and float(np.percentile(nz_ca, 90)) >= 4.0) else 1.0
        coarse_1pt_am = ((pvol_am is not None and float(pvol_am) >= 0.5 * vol_vox)
                         or (pvol_am is None and eff_ppc_am == 1.0))
        if coarse_1pt_am:
            if pvol_am is not None and float(pvol_am) > 0.0:
                occ_am = cnt_am.astype(np.float64) * (float(pvol_am) / vol_vox)
            else:
                occ_am = cnt_am.astype(np.float64)
        else:
            pv_am = float(pvol_am) if (pvol_am is not None and float(pvol_am) > 0.0) else (h_sub ** 3)
            occ_am_sub = bm._deposit_bspline2_sub_occ(am_arr, pv_am, nx_s, ny_s, nz_s, h_sub, z_origin)
            occ_am = occ_am_sub.reshape(nx_i, ppc_a, ny_i, ppc_a, nz_bed, ppc_a).mean(axis=(1, 3, 5))
            del occ_am_sub
        del am_arr, cnt_am
        am_vox_source = "deformed_mpm_points"
    else:
        occ_am_sub = bm._deposit_rigid_spheres_sub_occ(am_centers, am_radii, nx_s, ny_s, nz_s, h_sub, z_origin)
        occ_am = occ_am_sub.reshape(nx_i, ppc_a, ny_i, ppc_a, nz_bed, ppc_a).mean(axis=(1, 3, 5))
        del occ_am_sub
        am_vox_source = "common_subcell_rigid_spheres"

    # 3. common coarse phase assignment (0.5 occupancy threshold · AM priority)
    occ_tot = occ_am + occ_se
    is_solid = occ_tot >= thr
    is_am = (occ_am >= thr) | (is_solid & (occ_am >= occ_se) & (occ_am > 0.0))
    is_se = is_solid & (~is_am) & (occ_se > 0.0)
    vox[is_se] = bm.SID_SE
    vox[is_am] = bm.SID_AM_P
    del occ_tot, is_solid, is_am, is_se, occ_am, occ_se
    gid_assigned, n_missing, n_filled = None, 0, 0
    if vox_se_gid is not None:
        vox_se_gid[vox != bm.SID_SE] = -1
        gid_assigned = vox_se_gid.copy()
        n_missing = int(np.count_nonzero((vox == bm.SID_SE) & (vox_se_gid < 0)))
        if len(se_arr) > 0 and g_se is not None and gid_fill is not None:
            if isinstance(gid_fill, str):
                if gid_fill != "all":
                    raise ValueError(f"gid_fill={gid_fill!r}")
                n_filled = int(bm._fill_missing_se_voxel_grain_ids_bspline_invariant(
                    vox, vox_se_gid, se_arr, g_se, nx_i, ny_i, nz_bed, dx, ppc_a, z_origin))
            else:
                vox_se_gid, n_filled = _fill_gid_planes(vox, vox_se_gid, se_arr, g_se, nx_i, ny_i, nz_bed, dx, ppc_a,
                                                        z_origin, gid_fill)
    return dict(vox=vox, gid=vox_se_gid, gid_assigned=gid_assigned, n_missing_gid=n_missing, n_filled=n_filled,
                am_vox_source=am_vox_source, nz=nz_bed, occ_threshold=thr, ppc_axis=ppc_a)


def state_paint_kwargs(state, which):
    """The producer's call arguments for the stored load / unload map (receipt-side z top rules)."""
    nx, ny = int(_sv(state, "nx")), int(_sv(state, "ny"))
    zf = float(_sv(state, "z_floor_box"))
    lx = float(_sv(state, "lx_um"))
    full = str(_sv(state, "am_model")) == "full_mpm"
    pva = float(_sv(state, "pvol_am_box"))
    if which == "load":
        se, am, amc, ztop = state["se_pts_load"], state.get("am_pts_load"), state["am_centers_load_box"], \
            float(_sv(state, "z_after_load"))
    elif which == "unload":
        se, am, amc = state["se_pts_ul"], state.get("am_pts_ul"), state["am_centers_ul_box"]
        ztop = zf + float(_sv(state, "z_bed_ul_um")) / lx
    else:
        raise ValueError(which)
    return dict(se_pts=se, am_centers=amc, am_radii=state["am_radii_box"], nx=nx, ny=ny, z_floor_box=zf,
                z_top_box=ztop, am_pts=(am if full else None), se_gids=state["se_gids"],
                pvol_se=float(_sv(state, "pvol_se_box")), pvol_am=(pva if (full and pva > 0.0) else None))


def default_y_indices(ny):
    out = []
    for p in (int(ny) // 2, int(ny) // 4, (3 * int(ny)) // 4):
        if p not in out:
            out.append(p)
    return out


def gate_t1_repaint(state, planes):
    """Repaint load + unload from the state points; stored maps must match bit for bit (else refuse)."""
    bm = import_producer()[0]
    out = {}
    for which, mk, gk, tag in (("load", "sid_vox_load", "vox_se_gid_load", "load"),
                               ("unload", "sid_vox_ul", "vox_se_gid_ul", "ul")):
        res = paint_phase_map(**state_paint_kwargs(state, which), gid_fill=planes)
        stored = state[mk]
        if res["vox"].shape != stored.shape:
            raise Refused("T1", f"{mk}: repaint shape {res['vox'].shape} != stored {stored.shape}")
        nd = int(np.count_nonzero(res["vox"] != stored))
        if nd:
            raise Refused("T1", f"{mk}: repaint differs from the stored map in {nd} cells")
        sg = np.asarray(state[gk]).astype(np.int64)
        non_se = res["vox"] != bm.SID_SE
        if np.any(sg[non_se] != -1):
            raise Refused("T1", f"{gk}: stored grain id on a non-SE cell")
        a = res["gid_assigned"]
        m = a >= 0
        if np.any(sg[m] != a[m]):
            raise Refused("T1", f"{gk}: {int(np.count_nonzero(sg[m] != a[m]))} assigned cells differ")
        for iy in planes:
            if not np.array_equal(res["gid"][:, iy, :], sg[:, iy, :]):
                raise Refused("T1", f"{gk}: plane y={iy} differs after the B-spline fill")
        out["vox_" + tag] = res["vox"]
        out["gid_" + tag] = res["gid"]
        out["n_missing_" + tag] = res["n_missing_gid"]
        out["n_cells_" + tag] = int(stored.size)
        out["am_vox_source_" + tag] = res["am_vox_source"]
        del res
    return out


# ===================================================================== T2 (pre-press state)
def t2_inputs(rec):
    """prepare_shifted_3way_initial_state keywords from the receipt; am_wt_frac (not recorded) from the pinned spec."""
    w1g = import_producer()[2]
    box = rec["box_um"]
    return dict(
        am_model=str(rec["am_model"]), lx_um=float(box[0]), ly_um=float(box[1]), lz_um=float(box[2]),
        d_am_um=float(rec["d_am_um"]), d_se_um=float(rec["d_se_um"]),
        am_wt_frac=float(w1g.WAVE1G_COMMON_SPEC["am_wt_frac"]), n_am_target=int(rec["n_am"]),
        cells_per_d_se=int(rec["cells_per_d_se"]), seed=int(rec["seed"]),
        grid_origin_shift_dx=[float(v) for v in rec["grid_origin_shift_dx"]], dens_gen=rec.get("dens_gen"),
    )


def t2_check(rec, state, wrapper):
    """All T2 comparisons for a built pre-press state {'inputs': kwargs, 'init': producer dict}."""
    _bm, _s3d, w1g = import_producer()
    rs = []

    def chk(ok, msg):
        if not ok:
            rs.append(msg)

    try:
        inputs = t2_inputs(rec)
        chk(wrapper.get("inputs") == inputs, "build inputs differ from the receipt inputs")
        spec = w1g.WAVE1G_COMMON_SPEC
        chk([spec["lx_um"], spec["ly_um"], spec["lz_um"]] == [inputs["lx_um"], inputs["ly_um"], inputs["lz_um"]],
            "pinned spec box != receipt box (am_wt_frac 0.80 would not apply)")
        chk(spec["d_am_um"] == inputs["d_am_um"] and spec["d_se_um"] == inputs["d_se_um"], "pinned spec diameters")
        chk(spec["n_am_target"] == inputs["n_am_target"] and spec["n_se_expected"] == rec.get("n_se"),
            "pinned spec n_am / n_se")
        chk(spec["am_model"] == inputs["am_model"] and spec.get("dens_gen", inputs["dens_gen"]) == inputs["dens_gen"],
            "pinned spec model / dens_gen")
        init = wrapper["init"]
        pack = init["pack"]
        pin = w1g.WAVE1G_SEED_PACK_SHA256.get(int(rec["seed"]))
        chk(pin is not None, "no seed pin for this seed")
        chk(pack["pack_sha256"] == pin, "rebuilt pack_sha256 != seed pin")
        chk(pack["pack_sha256"] == str(_sv(state, "pack_sha256")), "rebuilt pack_sha256 != state")
        chk(pack["pack_sha256"] == rec.get("pack_sha256"), "rebuilt pack_sha256 != receipt")
        chk(init["h_bed_init_um"] == rec.get("h_bed_init_um"), "h_bed_init_um")
        chk(init["n_pts_se"] == rec.get("n_points_se") == len(state["se_gids"]), "n_points_se")
        chk(init["n_pts_am"] == rec.get("n_points_am") == len(state["am_gids"]), "n_points_am")
        chk([init["nx"], init["ny"], init["nz"]] == list(rec.get("grid") or []), "grid")
        chk(round(init["z_floor_box"], 6) == rec.get("z_floor_box"), "z_floor_box vs receipt")
        chk(init["z_floor_box"] == float(_sv(state, "z_floor_box")), "z_floor_box vs state")
        chk((init["k_am"], init["k_se"], init["n_fields"]) == (rec.get("k_am"), rec.get("k_se"), rec.get("n_fields")),
            "k_am / k_se / n_fields")
        chk(round(init["por0"], 5) == rec.get("porosity_init_lid"), "porosity_init_lid")
        chk(pack["am_wt_actual"] == rec.get("am_wt_actual"), "am_wt_actual")
        chk(init["n_se"] == rec.get("n_se") and init["n_am"] == rec.get("n_am"), "n_se / n_am")
        chk(np.array_equal(np.asarray(init["se_gid_pts"], np.int64), np.asarray(state["se_gids"], np.int64)),
            "se_gids (point order / grain ids) != rebuilt")
        chk(np.array_equal(np.asarray(init["am_gid_pts"], np.int64), np.asarray(state["am_gids"], np.int64)),
            "am_gids != rebuilt")
        chk(np.array_equal(np.asarray(init["se_fids_local"], np.int32), np.asarray(state["se_fids"], np.int32)),
            "se_fids != rebuilt")
        chk(np.array_equal(np.asarray(init["am_r_box"]).astype(np.float32), np.asarray(state["am_radii_box"])),
            "am_radii_box != rebuilt")
        chk(init["pvol_se"] == float(_sv(state, "pvol_se_box")), "pvol_se_box")
        chk(init["pvol_am"] == float(_sv(state, "pvol_am_box")), "pvol_am_box")
        dm = init.get("dens_meta") or {}
        if "se_vol_frac_target" in rec:
            chk(dm.get("se_vol_frac_target") == rec.get("se_vol_frac_target"), "se_vol_frac_target")
    except Exception as exc:  # noqa: BLE001 — malformed receipt value or build dict
        rs.append(f"T2 check error: {type(exc).__name__}: {exc}")
    return {"ok": not rs, "reasons": rs}


def t2_rebuild_and_check(rec, state):
    """Fast pin check first; then rebuild (a) with the producer (pure NumPy) and run every T2 comparison."""
    bm, _s3d, w1g = import_producer()
    try:
        seed = int(rec["seed"])
    except Exception:  # noqa: BLE001
        return {"ok": False, "reasons": ["receipt seed unreadable"], "pack_sha256": None, "wrapper": None}
    pin = w1g.WAVE1G_SEED_PACK_SHA256.get(seed)
    st_pack = str(_sv(state, "pack_sha256"))
    if pin is None or st_pack != pin:
        return {"ok": False, "reasons": [f"state pack_sha256 {st_pack[:12]}… != seed pin for seed {seed}"],
                "pack_sha256": None, "wrapper": None}
    try:
        inputs = t2_inputs(rec)
        init = bm.prepare_shifted_3way_initial_state(**inputs)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "reasons": [f"rebuild failed: {type(exc).__name__}: {exc}"], "pack_sha256": None,
                "wrapper": None}
    wrapper = {"inputs": inputs, "init": init}
    r = t2_check(rec, state, wrapper)
    r["pack_sha256"] = init["pack"]["pack_sha256"]
    r["wrapper"] = wrapper
    return r


# ===================================================================== sections · curves · displacement
def section_slice(vox, iy):
    """x-z section at y-cell iy as an image array [z, x] (row 0 = floor · use origin='lower')."""
    return np.ascontiguousarray(np.asarray(vox)[:, int(iy), :].T)


def section_extent_um(nx, nz, dx_um):
    return (0.0, float(nx) * float(dx_um), 0.0, float(nz) * float(dx_um))


def void_fraction_profile(vox, dx_um):
    """eps(z) = x-y mean of void cells per z-layer · z = cell centres (µm above the floor)."""
    bm = import_producer()[0]
    v = np.asarray(vox)
    eps = np.mean(v == bm.SID_VOID, axis=(0, 1)).astype(np.float64)
    z = (np.arange(v.shape[2], dtype=np.float64) + 0.5) * float(dx_um)
    return z, eps


def se_displacement_um(b_box, c_box, lx_um, ly_box):
    """|c - b| in µm with the minimum image in x and y (box units in, z not periodic)."""
    bm = import_producer()[0]
    d = bm.mic_delta_xy(np.asarray(c_box, np.float64) - np.asarray(b_box, np.float64), 1.0, float(ly_box))
    return np.sqrt(np.sum(d * d, axis=1)) * float(lx_um)


def _displacement_planes(state, planes, nz_c):
    nx, ny = int(_sv(state, "nx")), int(_sv(state, "ny"))
    dx = 1.0 / float(nx)
    zf = float(_sv(state, "z_floor_box"))
    lx, ly = float(_sv(state, "lx_um")), float(_sv(state, "ly_um"))
    c = state["se_pts_ul"]
    c64y = np.asarray(c[:, 1], np.float64)
    iy_c = np.floor(c64y * nx).astype(np.int32) % ny
    out = {}
    for iy in planes:
        sel = np.nonzero(iy_c == iy)[0]
        cs = np.asarray(c[sel], np.float64)
        ix = np.floor(cs[:, 0] * nx).astype(np.int64) % nx
        iz = np.floor((cs[:, 2] - zf) / dx).astype(np.int64)
        ok = (iz >= 0) & (iz < nz_c)
        d = se_displacement_um(state["se_pts_load"][sel][ok], cs[ok], lx, ly / lx)
        flat = iz[ok] * nx + ix[ok]
        s = np.bincount(flat, weights=d, minlength=nz_c * nx)
        n = np.bincount(flat, minlength=nz_c * nx)
        mean = np.full(nz_c * nx, np.nan)
        mean[n > 0] = s[n > 0] / n[n > 0]
        out[iy] = (mean.reshape(nz_c, nx).astype(np.float32), n.reshape(nz_c, nx).astype(np.int32),
                   int(ok.sum()))
    return out


def tick_formatter():
    """Tick text: '0' not '0.0' · no thousands comma · true minus sign (U+2212)."""
    from matplotlib.ticker import FuncFormatter  # noqa: PLC0415
    return FuncFormatter(lambda x, _pos: f"{x:g}".replace("-", "\u2212"))


# ===================================================================== run
def _fmt_num(v):
    return f"{float(v):g}".replace("-", "\u2212")


def _require_matplotlib():
    try:
        import matplotlib  # noqa: F401, PLC0415
    except ImportError:
        raise Refused("INPUT", "matplotlib is not installed here — run with --no-render, then --render-from on a "
                               "computer that has it") from None


def run(args, prebuilt_initial=None):
    t0 = time.monotonic()
    timing = {}
    receipt_p, state_p, out_dir = Path(args.receipt), Path(args.state), Path(args.out_dir)
    if not args.no_render:
        _require_matplotlib()
    for p, what in ((receipt_p, "receipt"), (state_p, "state")):
        if not p.is_file():
            raise Refused("INPUT", f"{what} file not found: {p.name}")
    if out_dir.exists() and (not out_dir.is_dir() or any(out_dir.iterdir())):
        raise Refused("INPUT", "out dir exists and is not empty (stale figures would mix)")
    raw = receipt_p.read_bytes()
    rec = strict_json_load(raw)
    if not isinstance(rec, dict):
        raise Refused("T7", "receipt is not a JSON object")
    prod = gate_producer()
    _log(f"PRODUCER ok (benchmark {prod['suyoung_3d_am_benchmark.py'][:8]})")
    state_sha = gate_t7_sha(state_p, args.expect_sha256, rec)
    _log(f"T7 ok (state {state_sha[:8]})")
    t8 = gate_t8_endcheck(rec, expect_cells=int(args.expect_cells))
    _log(f"T8 ok ({t8['cls']})")
    state = load_state(state_p)
    gate_structure(rec, state, expect_cells=int(args.expect_cells))
    _log("STRUCT ok")
    timing["gates_s"] = round(time.monotonic() - t0, 2)
    nx, ny = int(_sv(state, "nx")), int(_sv(state, "ny"))
    lx, ly = float(_sv(state, "lx_um")), float(_sv(state, "ly_um"))
    dx_um = lx / float(nx)
    if args.y_index is not None:
        if not (0 <= int(args.y_index) < ny):
            raise Refused("INPUT", f"--y-index must be in [0, {ny})")
        planes = [int(args.y_index)] + [p for p in default_y_indices(ny)[1:] if p != int(args.y_index)]
    else:
        planes = default_y_indices(ny)
    t1 = time.monotonic()
    t1res = gate_t1_repaint(state, planes)
    timing["t1_repaint_s"] = round(time.monotonic() - t1, 2)
    _log(f"T1 ok ({t1res['n_cells_load']} + {t1res['n_cells_ul']} cells bit identical)")
    t2s = time.monotonic()
    if prebuilt_initial is not None:
        t2 = t2_check(rec, state, prebuilt_initial)
        t2["wrapper"] = prebuilt_initial if t2["ok"] else None
        t2["source"] = "prebuilt (same checks)"
    else:
        t2 = t2_rebuild_and_check(rec, state)
        t2["source"] = "prepare_shifted_3way_initial_state"
    a_res = None
    if t2["ok"]:
        init = t2["wrapper"]["init"]
        full = str(rec["am_model"]) == "full_mpm"
        a_res = paint_phase_map(
            init["se_pts_box"], init["am_c_box_init"], init["am_r_box"], init["nx"], init["ny"], init["z_floor_box"],
            init["z_lid_init"], am_pts=(init["pts_all"][:init["n_pts_am"]] if full else None),
            se_gids=init["se_gid_pts"], pvol_se=init["pvol_se"], pvol_am=(init["pvol_am"] if full else None),
            gid_fill=planes)
        _log(f"T2 ok · (a) painted ({a_res['n_missing_gid']} cells needed the gid fill)")
    else:
        _log("T2 FAILED — (a) is not drawn: " + "; ".join(t2["reasons"]))
    t2_reasons = list(t2["reasons"])
    t2 = None
    timing["t2_initial_s"] = round(time.monotonic() - t2s, 2)

    maps = {"b": (t1res["vox_load"], t1res["gid_load"]), "c": (t1res["vox_ul"], t1res["gid_ul"])}
    if a_res is not None:
        maps["a"] = (a_res["vox"], a_res["gid"])
    nz = {k: int(v[0].shape[2]) for k, v in maps.items()}
    disp = _displacement_planes(state, planes, nz["c"])
    data = {"planes": np.asarray(planes, dtype=np.int32)}
    porosity, profiles = {"a": None, "b": None, "c": None}, {}
    for s in ("a", "b", "c"):
        if s not in maps:
            continue
        v, g = maps[s]
        porosity[s] = round(map_porosity(v), 6)
        z, eps = void_fraction_profile(v, dx_um)
        profiles[s] = (z, eps)
        data["z_" + s], data["eps_" + s] = z, eps
        for iy in planes:
            data[f"sec_{s}_{iy}"] = section_slice(v, iy)
            data[f"gid_{s}_{iy}"] = section_slice(g, iy).astype(np.int64)
    for iy in planes:
        data[f"disp_{iy}"], data[f"disp_n_{iy}"], _n = disp[iy]
    zf = float(_sv(state, "z_floor_box"))
    lid_um = (float(_sv(state, "z_after_load")) - zf) * lx
    meta = dict(
        nx=nx, ny=ny, lx_um=lx, ly_um=ly, dx_um=dx_um, nz=nz, z_max_um=max(nz.values()) * dx_um,
        planes=planes, y_um={str(iy): round((iy + 0.5) * dx_um, 4) for iy in planes},
        cells=int(rec["cells_per_d_se"]), seed=int(rec["seed"]), target_gpa=float(rec["target_gpa"]),
        platen_mach=float(rec["platen_mach"]), mu_am_se=float(rec["mu_am_se"]), dx_um_receipt=float(rec["dx_um"]),
        z_bed_load_um=float(rec["z_bed_load_um"]), z_bed_unload_um=float(rec["z_bed_unload_um"]),
        a_drawn=a_res is not None, recontact=bool(t8["recontact"]), state8=state_sha[:8],
        producer8=prod["suyoung_3d_am_benchmark.py"][:8], date=datetime.date.today().isoformat(),
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    np.savez(out_dir / "section_data.npz", **data)
    with open(out_dir / "void_fraction_z.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["state", "z_index", "z_center_um", "void_fraction"])
        for s in ("a", "b", "c"):
            if s in profiles:
                z, eps = profiles[s]
                for k in range(len(z)):
                    w.writerow([s, k, format(float(z[k]), ".10g"), format(float(eps[k]), ".10g")])
    thr, ppc = producer_paint_defaults()
    gates = {
        "PRODUCER": {"passed": True},
        "T7": {"passed": True},
        "T8": {"passed": True, "class": t8["cls"]},
        "STRUCT": {"passed": True},
        "T1": {"passed": True, "cells_compared": t1res["n_cells_load"] + t1res["n_cells_ul"],
               "gid_planes": planes, "gid_missing_before_fill": {"load": t1res["n_missing_load"],
                                                                 "unload": t1res["n_missing_ul"]},
               "am_vox_source": t1res["am_vox_source_load"]},
        "T2": {"passed": a_res is not None, "reasons": t2_reasons,
               "am_wt_frac_source": "WAVE1G_COMMON_SPEC (not recorded in the receipt)"},
    }
    summary = dict(
        tool=TOOL_VERSION, tool_sha256=sha256_file(Path(__file__).resolve()), label=FIG_LABEL,
        run_label=rec.get("label"), arm=rec.get("name"), endcheck=t8["cls"], chips=list(t8["chips"]),
        a_drawn=a_res is not None, gates=gates,
        inputs=dict(receipt_name=receipt_p.name, receipt_sha256=hashlib.sha256(raw).hexdigest(),
                    state_name=state_p.name, state_npz_sha256=state_sha, state_npz_bytes=state_p.stat().st_size),
        producer_sha256=prod,
        bed_height_um=dict(initial=rec.get("h_bed_init_um"), lid_at_hold_end=round(lid_um, 6),
                           load=rec.get("z_bed_load_um"), unload=rec.get("z_bed_unload_um")),
        springback_pct_receipt=rec.get("springback_pct"),
        porosity_voxel=porosity,
        porosity_receipt=dict(initial_lid=rec.get("porosity_init_lid"), at_target=rec.get("porosity_at_target"),
                              after_unload_bed=rec.get("porosity_after_unload_bed")),
        paint_rule=dict(occ_threshold=thr, ppc_axis=ppc, am_priority=True,
                        source="compute_voxel_metrics_and_tau2 steps 1-3 (helpers imported)"),
        cannot_show=["accumulated plastic strain (the model does not track it)", "stress (F is not stored)"],
        y_indices=dict(main=planes[0], si=planes[1:]), figure_meta=meta,
        section_data_sha256=sha256_file(out_dir / "section_data.npz"),
        displacement_points_on_planes={str(iy): disp[iy][2] for iy in planes},
        options=dict(y_index=args.y_index, expect_cells=int(args.expect_cells), no_render=bool(args.no_render),
                     dpi=int(args.dpi)),
        versions=dict(python=platform.python_version(), numpy=np.__version__),
        figure_report=None, figure_report_si=None,
    )
    del state, t1res, maps, a_res
    if not args.no_render:
        tr = time.monotonic()
        rep, rep_si, mpl_ver = render_all(data, summary, out_dir, int(args.dpi))
        summary["figure_report"], summary["figure_report_si"] = rep, rep_si
        summary["versions"]["matplotlib"] = mpl_ver
        if rep.get("draft_mark"):
            summary["chips"].append(DRAFT_MARK)
        timing["render_s"] = round(time.monotonic() - tr, 2)
    timing["total_s"] = round(time.monotonic() - t0, 2)
    summary["timing_s"] = timing
    summary["peak_rss_mb"] = _peak_rss_mb()
    rc = RC_PARTIAL if not summary["a_drawn"] else (RC_RECONTACT if t8["recontact"] else RC_PASS)
    summary["rc"] = rc
    _write_caption(out_dir / "caption.txt", summary)
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    _log(f"done rc={rc} · {timing['total_s']} s · peak RSS {summary['peak_rss_mb']} MB")
    return rc


def _source_line(meta):
    return (f"{FIG_LABEL} · 격자 {meta['cells']}c (dx {_fmt_num(meta['dx_um_receipt'])} µm) · 시드 {meta['seed']} · "
            f"생산자 {meta['producer8']} · Mach {_fmt_num(meta['platen_mach'])} · μ(AM–SE) {_fmt_num(meta['mu_am_se'])}"
            f" · 목표 {meta['target_gpa']:.2f} GPa · 상태 {meta['state8']} · {meta['date']}")


def _write_caption(path, summ):
    meta = summ["figure_meta"]
    lines = [
        f"# 가압 → 탈압 단면 — {FIG_LABEL}",
        f"(a) 가압 전 = 처음 상태를 생산자 함수로 다시 만든 것 (pack_sha256 = 시드 핀) · (b) 목표 {meta['target_gpa']:.2f} GPa "
        "유지 끝 (저장 칸 지도) · (c) 탈압 뒤 (저장 칸 지도) · 같은 µm 축척 · 같은 z 범위.",
        "칸 칠하기 = 생산자 규칙 그대로 (점유 0.5 문턱 · AM 우선 — 얇은 SE 목이 사라지거나 생길 수 있다) · 칠한 지도 = 저장 지도와 "
        "비트 같음 (T1).",
        "색 = SE 보라 (알갱이 번호마다 다른 보라 · 이웃 알갱이는 다른 색) · AM 회색 · 빈틈 흰색.",
        f"(c) 의 회색 점선 = (b) 층 높이 {_fmt_num(meta['z_bed_load_um'])} µm (영수증 z_bed_load_um · SE · AM 점 z 99.5 "
        "백분위).  (c) 지도의 위 끝 = 탈압 뒤 층 높이 — 그 위 점 (0.5 %) 은 지도 밖.",
        "(d) 빈틈 몫 ε(z) = 칸 지도 x · y 평균 (세 상태 · 각자 지도 높이까지).",
        "(e) SE 변위 크기 (b→c) = 탈압 뒤 점 위치의 칸마다 SE 점 |Δ| 평균 (x · y 최소 상) · SE 점 없는 칸 = 흰색 "
        "(AM 칸은 회색 밑그림) · 색 끝 = 상위 1 % 값 (그보다 큰 칸도 끝 색).",
        "그리지 못하는 것: 누적 소성 변형 (모델이 추적하지 않음) · 응력 (F 를 저장하지 않음).",
        "출처: " + _source_line(meta),
    ]
    if not meta["a_drawn"]:
        lines.insert(1, "⚠ (a) 그리지 않음 — 처음 상태 재현이 영수증 · 상태 파일과 맞지 않음: "
                     + "; ".join(summ["gates"]["T2"]["reasons"]))
    if meta["recontact"]:
        lines.insert(1, f"⚠ {CHIP_RECONTACT} — 탈압 뒤 다시 닿음 (영수증 recontact_after_detach) · 그림은 그대로 그림.")
    rep = summ.get("figure_report") or {}
    miss = sorted(set(rep.get("missing_glyphs") or []) | set((summ.get("figure_report_si") or {}).get("missing_glyphs")
                                                              or []))
    if miss:
        lines.append(f"{DRAFT_MARK}: 그리지 못한 글자 {len(miss)} 종 ({', '.join(miss[:8])}{' …' if len(miss) > 8 else ''}) — "
                     "한글 글꼴이 있는 PC 에서 --render-from 으로 다시 그린다.")
    if rep.get("fonts_missing"):
        lines.append(f"{DRAFT_MARK}: 이 컴퓨터에 없는 글꼴 {rep['fonts_missing']} → 대체 글꼴로 렌더 · 마지막 그림 = 맑은 고딕 · "
                     "Aptos 가 있는 PC 에서 --render-from 으로.")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


# ===================================================================== rendering
_LATIN_FALLBACK = ("Arial", "Liberation Sans", "Helvetica", "DejaVu Sans")
_KOREAN_FALLBACK = ("NanumGothic", "NanumBarunGothic", "Noto Sans CJK KR", "Noto Sans KR", "Apple SD Gothic Neo",
                    "AppleGothic", "WenQuanYi Zen Hei", "Unifont")
_FONT_FILE_GLOBS = ("/mnt/c/Windows/Fonts/malgun.ttf", "/mnt/c/Windows/Fonts/malgunbd.ttf", "C:/Windows/Fonts/malgun.ttf",
                    "/mnt/c/Windows/Fonts/Aptos*.ttf", "C:/Windows/Fonts/Aptos*.ttf",
                    "/mnt/c/Users/*/AppData/Local/Microsoft/Windows/Fonts/Aptos*.ttf",
                    "/mnt/c/Users/*/AppData/Local/Microsoft/Windows/Fonts/malgun*.ttf",
                    "~/AppData/Local/Microsoft/Windows/Fonts/Aptos*.ttf", "/Library/Fonts/Aptos*.ttf",
                    "~/Library/Fonts/Aptos*.ttf",
                    # Office cloud fonts (numbered file names in a family folder) [추정 경로]
                    "/mnt/c/Users/*/AppData/Local/Microsoft/FontCache/4/CloudFonts/Aptos*/*.ttf")


def _font_setup():
    """Aptos (Latin) + Malgun Gothic (Korean) first, then fallbacks that exist; missing names stay in the svg."""
    from matplotlib import font_manager as fm  # noqa: PLC0415
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    for pat in _FONT_FILE_GLOBS:
        for path in sorted(glob.glob(os.path.expanduser(pat))):
            try:
                fm.fontManager.addfont(path)
            except Exception:  # noqa: BLE001 — unreadable font file
                continue

    def has(fam):
        try:
            fm.findfont(fm.FontProperties(family=fam), fallback_to_default=False)
            return True
        except Exception:  # noqa: BLE001
            return False

    found = {f: has(f) for f in ("Aptos", "Malgun Gothic")}
    fams = ["Aptos", "Malgun Gothic"]
    for f in _LATIN_FALLBACK + _KOREAN_FALLBACK:
        if f not in fams and has(f):
            fams.append(f)
    latin = "Aptos" if found["Aptos"] else next((f for f in _LATIN_FALLBACK if has(f)), "DejaVu Sans")
    hangul = "Malgun Gothic" if found["Malgun Gothic"] else next((f for f in _KOREAN_FALLBACK if has(f)), None)
    # Korean-first list for strings that mix Hangul with $..$ math: mathtext lays the non-math part out with ONE
    # font (the first family that exists, no per-glyph fallback) -> a Latin-only first font gives dummy boxes
    fams_ko = ["Malgun Gothic"] + [f for f in _KOREAN_FALLBACK if has(f)] + ["Aptos"] + \
        [f for f in _LATIN_FALLBACK if has(f)]
    missing = [f for f in ("Malgun Gothic", "Aptos") if not found[f]]
    return {"families": fams, "families_ko": fams_ko, "latin": latin, "hangul": hangul, "missing": missing}


def _has_hangul(s):
    return any(0xAC00 <= ord(c) <= 0xD7A3 or 0x1100 <= ord(c) <= 0x11FF or 0x3130 <= ord(c) <= 0x318F for c in s)


def _family_for_text(s, fonts):
    """Korean-first family for a string that matplotlib will lay out as mathtext and that carries Hangul, else None.

    Same math test as matplotlib Text._preprocess_math: an even, non-zero count of unescaped '$'.
    """
    s = str(s)
    n = s.count("$") - s.count(r"\$")
    if n > 0 and n % 2 == 0 and _has_hangul(s):
        return list(fonts["families_ko"])
    return None


def _apply_mixed_families(fig, fonts):
    from matplotlib.text import Text  # noqa: PLC0415
    n = 0
    for t in fig.findobj(Text):
        fam = _family_for_text(t.get_text(), fonts)
        if fam is not None:
            t.set_fontfamily(fam)
            n += 1
    return n


class _GlyphWatch:
    """Collect glyphs matplotlib could not draw (mathtext dummy '¤' · Agg 'missing from font') during a render."""

    def __init__(self):
        self.missing = set()
        self._handler = None
        self._wctx = None
        self._log = logging.getLogger("matplotlib.mathtext")
        self._prop = None

    def __enter__(self):
        import warnings  # noqa: PLC0415
        watch = self

        class _H(logging.Handler):
            def emit(self, record):
                if "does not have a glyph" in str(record.msg):
                    try:
                        watch.missing.add("U+%04X" % int(record.args[2]))
                    except Exception:  # noqa: BLE001
                        watch.missing.add("?")

        self._handler = _H(level=logging.WARNING)
        self._log.addHandler(self._handler)
        self._prop = self._log.propagate
        self._log.propagate = False
        self._wctx = warnings.catch_warnings(record=True)
        self._records = self._wctx.__enter__()
        warnings.simplefilter("always")
        return self

    def current(self):
        import re  # noqa: PLC0415
        for w in self._records:
            msg = str(w.message)
            if "missing from font" in msg:
                m = re.search(r"Glyph (\d+)", msg)
                self.missing.add("U+%04X" % int(m.group(1)) if m else "?")
        return sorted(self.missing)

    def __exit__(self, *exc):
        import warnings  # noqa: PLC0415
        self.current()
        self._wctx.__exit__(*exc)
        for w in self._records:                      # other warnings are not hidden
            if "missing from font" not in str(w.message):
                warnings.showwarning(w.message, w.category, w.filename, w.lineno)
        self._log.removeHandler(self._handler)
        self._log.propagate = self._prop
        return False


def _grain_colors(gid_sections):
    """Greedy colouring of SE grains over the sections of one plane (one colour per grain across a-b-c)."""
    nodes, adj = set(), {}
    for g in gid_sections:
        if g is None:
            continue
        nodes.update(int(v) for v in np.unique(g[g >= 0]))
        for a, b in ((g[:, 1:], g[:, :-1]), (g[1:, :], g[:-1, :])):
            m = (a >= 0) & (b >= 0) & (a != b)
            if not np.any(m):
                continue
            pr = np.unique(np.stack([np.minimum(a[m], b[m]), np.maximum(a[m], b[m])], axis=1), axis=0)
            for u, v in pr.tolist():
                adj.setdefault(u, set()).add(v)
                adj.setdefault(v, set()).add(u)
    color = {}
    k = len(SE_SHADES)
    for n in sorted(nodes):
        used = {color[m] for m in adj.get(n, ()) if m in color}
        free = [c for c in range(k) if c not in used]
        color[n] = free[0] if free else n % k
    return color


def _section_rgb(sec, gid, colors):
    img = np.ones(sec.shape + (3,), dtype=np.float64)
    am = (sec == 2) | (sec == 1)
    img[am] = AM_RGB
    se = sec == 6
    if np.any(se):
        u, inv = np.unique(gid[se], return_inverse=True)
        cidx = np.array([colors.get(int(v), 0) if v >= 0 else 0 for v in u], dtype=np.int64)
        img[se] = SE_SHADES[cidx[inv.reshape(-1)]]
    return img


def _style_axis(ax, fmt, lx, z_max, *, xlabel=True, ylabel=True):
    from matplotlib.ticker import MaxNLocator  # noqa: PLC0415
    ax.set_xlim(0.0, lx)
    ax.set_ylim(0.0, z_max)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
    ax.xaxis.set_major_formatter(fmt)
    ax.yaxis.set_major_formatter(fmt)
    if xlabel:
        ax.set_xlabel(r"$x$ (µm)")
    if ylabel:
        ax.set_ylabel(r"$z$ (µm)")
    else:
        ax.tick_params(labelleft=False)


def _axes_report(fig, data_axes, legend_ax):
    fig.canvas.draw()
    labels, max_ticks = set(), 0
    for ax in data_axes:
        for axis, (lo, hi) in ((ax.xaxis, ax.get_xlim()), (ax.yaxis, ax.get_ylim())):
            lo, hi = min(lo, hi), max(lo, hi)
            tol = 1e-9 * max(1.0, abs(hi - lo))
            locs = [t for t in axis.get_majorticklocs() if lo - tol <= t <= hi + tol]
            max_ticks = max(max_ticks, len(locs))
            for t in axis.get_ticklabels():
                if t.get_visible() and t.get_text():
                    labels.add(t.get_text())
    return dict(
        top_right_spines_visible=any(ax.spines["top"].get_visible() or ax.spines["right"].get_visible()
                                     for ax in data_axes),
        max_ticks_per_axis=max_ticks, tick_labels=sorted(labels),
        axis_labels=[s for ax in data_axes for s in (ax.get_xlabel(), ax.get_ylabel()) if s],
        legend_outside_axes=all(ax.get_legend() is None for ax in data_axes) and legend_ax.get_legend() is not None,
    )


_CHIP = dict(boxstyle="round,pad=0.28", lw=0.6)
_CHIP_Y2 = 0.935          # second text line (right end) — chips never stack down into the panels / legend


def _top_texts(fig, title, meta, fonts):
    """Title (left) · label chip (top right) · '탈압 재접촉' chip left of it on the same line · draft chip line 2."""
    fig.text(0.012, 0.985, title, ha="left", va="top", fontsize=8.5, fontweight="bold")
    lab = fig.text(0.988, 0.985, FIG_LABEL, ha="right", va="top", fontsize=7.5,
                   bbox=dict(_CHIP, fc="#FFF3D1", ec="#B8860B"))
    chips = [FIG_LABEL]
    if meta["recontact"]:
        bb = lab.get_window_extent(fig.canvas.get_renderer()).transformed(fig.transFigure.inverted())
        fig.text(bb.x0 - 0.03, 0.985, CHIP_RECONTACT, ha="right", va="top", fontsize=7.5,
                 bbox=dict(_CHIP, fc="#FBE0DC", ec="#B03A2E"))
        chips.append(CHIP_RECONTACT)
    if fonts["missing"]:
        fig.text(0.988, _CHIP_Y2, f"{DRAFT_MARK} · 대체 글꼴", ha="right", va="top", fontsize=7, color="#555555",
                 bbox=dict(_CHIP, fc="#EEEEEE", ec="#999999"))
        chips.append(DRAFT_MARK)
    fig.text(0.012, 0.012, _source_line(meta), ha="left", va="bottom", fontsize=6.3, color="#444444")
    return chips


def _late_draft_chip(fig, chips, fonts, gw):
    """Glyphs missing although both lab fonts exist -> the figure still carries the draft mark."""
    if gw.current() and DRAFT_MARK not in chips:
        fig.text(0.988, _CHIP_Y2, f"{DRAFT_MARK} · 빠진 글자", ha="right", va="top", fontsize=7, color="#555555",
                 bbox=dict(_CHIP, fc="#EEEEEE", ec="#999999"))
        chips = list(chips) + [DRAFT_MARK]
    return chips


def _legend_handles(meta, with_curves=True):
    from matplotlib.lines import Line2D  # noqa: PLC0415
    from matplotlib.patches import Patch  # noqa: PLC0415
    h = [Patch(fc=SE_SHADES[0], ec="none", label="SE (알갱이마다 다른 보라)"),
         Patch(fc=AM_RGB, ec="none", label="AM"),
         Patch(fc="white", ec="#555555", lw=0.6, label="빈틈"),
         Line2D([0], [0], color="#777777", ls="--", lw=0.9, label="(b) 층 높이 — (c) 위 점선")]
    if with_curves:
        names = {"a": "(a) 가압 전", "b": f"(b) {meta['target_gpa']:.2f} GPa 유지 끝", "c": "(c) 탈압 뒤"}
        h.append(Line2D([], [], color="none", label=" "))                                   # spacer
        h.append(Line2D([], [], color="none", label=r"(d) 빈틈 몫 $\varepsilon$ 곡선"))      # sub-heading
        for s in ("a", "b", "c"):
            if s == "a" and not meta["a_drawn"]:
                continue
            col, ls = LINE_STYLE[s]
            h.append(Line2D([0], [0], color=col, ls=ls, lw=1.3, label=names[s]))
    return h


def _draw_section(ax, data, s, iy, colors, meta):
    sec = data[f"sec_{s}_{iy}"]
    img = _section_rgb(sec, data[f"gid_{s}_{iy}"], colors)
    ax.imshow(img, origin="lower", extent=section_extent_um(meta["nx"], sec.shape[0], meta["dx_um"]),
              interpolation="nearest", aspect="equal")


def render_all(data, summ, out_dir, dpi=300):
    import matplotlib  # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # noqa: PLC0415
    meta = summ["figure_meta"]
    fonts = _font_setup()
    fmt = tick_formatter()
    rc = {"font.family": fonts["families"], "font.size": 7.5, "axes.spines.top": False, "axes.spines.right": False,
          "svg.fonttype": "none", "mathtext.fontset": "custom", "mathtext.rm": fonts["latin"],
          "mathtext.it": fonts["latin"] + ":italic", "mathtext.bf": fonts["latin"] + ":bold",
          "axes.linewidth": 0.8, "axes.titlesize": 7.5, "axes.labelsize": 7.5, "legend.fontsize": 7}
    names = {"a": "(a) 가압 전 (재현)", "b": f"(b) {meta['target_gpa']:.2f} GPa 유지 끝", "c": "(c) 탈압 뒤"}
    lx, z_max = meta["lx_um"], meta["z_max_um"]
    planes = [int(p) for p in data["planes"]]
    reports = []
    with plt.rc_context(rc):
        # ---- main figure: (a)(b)(c) at the main plane · (d) eps(z) · (e) |Δ| b->c
        iy = planes[0]
        colors = _grain_colors([data.get(f"gid_{s}_{iy}") for s in ("a", "b", "c")])
        with _GlyphWatch() as gw:
            fig = plt.figure(figsize=(7.2, 5.5))
            gs = fig.add_gridspec(2, 3, left=0.075, right=0.975, top=0.84, bottom=0.115, wspace=0.30, hspace=0.42)
            axs = [fig.add_subplot(gs[0, j]) for j in range(3)]
            ax_d, ax_e, ax_l = fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1]), fig.add_subplot(gs[1, 2])
            ax_l.axis("off")
            for j, s in enumerate(("a", "b", "c")):
                ax = axs[j]
                _style_axis(ax, fmt, lx, z_max, ylabel=(j == 0))
                ax.set_title(names[s], loc="left")
                if s == "a" and not meta["a_drawn"]:
                    ax.text(0.5, 0.5, "(a) 처음 상태 재현 불일치\n— 그리지 않음", ha="center", va="center",
                            transform=ax.transAxes, fontsize=7.5, color="#B03A2E")
                    continue
                _draw_section(ax, data, s, iy, colors, meta)
                if s == "c":
                    ax.axhline(meta["z_bed_load_um"], color="#777777", ls="--", lw=0.9)
            for s in ("a", "b", "c"):
                if f"eps_{s}" in data:
                    col, ls = LINE_STYLE[s]
                    ax_d.plot(data[f"eps_{s}"], data[f"z_{s}"], color=col, ls=ls, lw=1.2)
            _style_axis(ax_d, fmt, 1.0, z_max, xlabel=False)
            ax_d.set_xlabel(r"$\varepsilon$ (빈틈 몫)")
            ax_d.set_title(r"(d) 빈틈 몫 · $x$–$y$ 평균", loc="left")
            dmap = data[f"disp_{iy}"]
            fin = dmap[np.isfinite(dmap)]
            _style_axis(ax_e, fmt, lx, z_max, ylabel=False)
            ax_e.set_title("(e) SE 변위 크기 (b→c)", loc="left")
            sec_c = data[f"sec_c_{iy}"]
            under = np.ones(sec_c.shape + (3,))
            under[(sec_c == 2) | (sec_c == 1)] = AM_RGB                   # AM = gray under the map · rest white
            ax_e.imshow(under, origin="lower", extent=section_extent_um(meta["nx"], sec_c.shape[0], meta["dx_um"]),
                        interpolation="nearest", aspect="equal")
            cmap = matplotlib.colormaps["viridis"].with_extremes(bad=(1.0, 1.0, 1.0, 0.0))
            vmax = float(np.percentile(fin, 99)) if fin.size else 1.0
            im = ax_e.imshow(np.ma.masked_invalid(dmap), origin="lower", cmap=cmap, vmin=0.0, vmax=max(vmax, 1e-9),
                             extent=section_extent_um(meta["nx"], dmap.shape[0], meta["dx_um"]), interpolation="nearest",
                             aspect="equal")
            cax = ax_e.inset_axes([1.05, 0.0, 0.05, 1.0])
            cb = fig.colorbar(im, cax=cax)
            cb.outline.set_visible(False)
            from matplotlib.ticker import MaxNLocator  # noqa: PLC0415
            cb.locator = MaxNLocator(nbins=4)
            cb.formatter = fmt
            cb.update_ticks()
            cb.set_label(r"$|\Delta|$ (µm)")
            ax_l.legend(handles=_legend_handles(meta), loc="upper left", frameon=False, borderaxespad=0.0,
                        bbox_to_anchor=(0.12, 1.0), handlelength=1.8)
            title = (f"3D MPM 가압 → 탈압 단면 · $x$–$z$ 단면 $y$ = {meta['y_um'][str(iy)]:g} µm (칸 {iy} / {meta['ny']})")
            fig.text(0.012, 0.935, "칸 칠하기 = 생산자 규칙 (점유 0.5 문턱 · AM 우선) · 소성 변형 · 응력은 그리지 않음 "
                     "(모델이 추적 · 저장하지 않음)", ha="left", va="top", fontsize=6.5, color="#333333")
            chips = _top_texts(fig, title, meta, fonts)
            n_mixed = _apply_mixed_families(fig, fonts)
            rep = _axes_report(fig, axs + [ax_d, ax_e], ax_l)
            chips = _late_draft_chip(fig, chips, fonts, gw)
            fig.savefig(out_dir / "section_main.png", dpi=dpi, facecolor="white", bbox_inches="tight", pad_inches=0.05)
            fig.savefig(out_dir / "section_main.svg", facecolor="white", bbox_inches="tight", pad_inches=0.05,
                        metadata={"Date": None})
            plt.close(fig)
        rep.update(fonts_missing=fonts["missing"], font_families=fonts["families"], hangul_font=fonts["hangul"],
                   mixed_math_hangul_strings=n_mixed, missing_glyphs=gw.current(),
                   draft_mark=bool(fonts["missing"]) or bool(gw.missing), chips=chips, plane=iy,
                   disp_vmax_um=round(vmax, 6), files=["section_main.svg", "section_main.png"])
        reports.append(rep)

        # ---- SI figure: the other planes, (a)(b)(c)
        si = planes[1:]
        with _GlyphWatch() as gw:
            fig = plt.figure(figsize=(7.2, 0.95 + 1.80 * max(1, len(si))))
            gs = fig.add_gridspec(max(1, len(si)), 4, width_ratios=[1, 1, 1, 0.62], left=0.075, right=0.985,
                                  top=1.0 - 0.62 / fig.get_figheight(), bottom=0.48 / fig.get_figheight(),
                                  wspace=0.30, hspace=0.30)
            ax_l = fig.add_subplot(gs[:, 3])
            ax_l.axis("off")
            data_axes = []
            for r, iy2 in enumerate(si):
                colors = _grain_colors([data.get(f"gid_{s}_{iy2}") for s in ("a", "b", "c")])
                for j, s in enumerate(("a", "b", "c")):
                    ax = fig.add_subplot(gs[r, j])
                    data_axes.append(ax)
                    _style_axis(ax, fmt, lx, z_max, xlabel=(r == len(si) - 1), ylabel=(j == 0))
                    ax.set_title(f"{names[s]} · $y$ = {meta['y_um'][str(iy2)]:g} µm", loc="left", fontsize=6.8)
                    if s == "a" and not meta["a_drawn"]:
                        ax.text(0.5, 0.5, "(a) 처음 상태 재현 불일치\n— 그리지 않음", ha="center", va="center",
                                transform=ax.transAxes, fontsize=7, color="#B03A2E")
                        continue
                    _draw_section(ax, data, s, iy2, colors, meta)
                    if s == "c":
                        ax.axhline(meta["z_bed_load_um"], color="#777777", ls="--", lw=0.9)
            ax_l.legend(handles=_legend_handles(meta, with_curves=False), loc="upper left", frameon=False,
                        borderaxespad=0.0, handlelength=1.6)
            chips = _top_texts(fig, "SI · 가압 → 탈압 단면 — 다른 $y$ 칸 (¼ · ¾)", meta, fonts)
            n_mixed = _apply_mixed_families(fig, fonts)
            rep = _axes_report(fig, data_axes, ax_l)
            chips = _late_draft_chip(fig, chips, fonts, gw)
            fig.savefig(out_dir / "section_si.png", dpi=dpi, facecolor="white", bbox_inches="tight", pad_inches=0.05)
            fig.savefig(out_dir / "section_si.svg", facecolor="white", bbox_inches="tight", pad_inches=0.05,
                        metadata={"Date": None})
            plt.close(fig)
        rep.update(fonts_missing=fonts["missing"], hangul_font=fonts["hangul"], mixed_math_hangul_strings=n_mixed,
                   missing_glyphs=gw.current(), draft_mark=bool(fonts["missing"]) or bool(gw.missing), chips=chips,
                   planes=si, files=["section_si.svg", "section_si.png"])
        reports.append(rep)
    return reports[0], reports[1], matplotlib.__version__


def render_from(args):
    """Re-render from a previous out dir (summary.json + section_data.npz) — e.g. on a PC with the lab fonts."""
    d = Path(args.render_from)
    _require_matplotlib()
    sp, dp = d / "summary.json", d / "section_data.npz"
    if not (sp.is_file() and dp.is_file()):
        raise Refused("RENDER", "summary.json and section_data.npz must both be in the folder")
    summ = strict_json_load(sp.read_bytes())
    if sha256_file(dp) != summ.get("section_data_sha256"):
        raise Refused("RENDER", "section_data.npz sha256 != summary section_data_sha256")
    if summ.get("label") != FIG_LABEL:
        raise Refused("RENDER", "summary label is not the development label")
    try:
        with np.load(dp, allow_pickle=False) as z:
            data = {k: z[k] for k in z.files}
    except Exception as exc:  # noqa: BLE001
        raise Refused("RENDER", f"section_data.npz does not load: {exc}") from None
    rep, rep_si, mpl_ver = render_all(data, summ, d, int(args.dpi))
    summ["figure_report"], summ["figure_report_si"] = rep, rep_si
    summ.setdefault("versions", {})["matplotlib"] = mpl_ver
    summ["chips"] = [c for c in summ.get("chips", []) if c != DRAFT_MARK] + ([DRAFT_MARK] if rep["draft_mark"] else [])
    summ["rendered_again"] = dict(date=datetime.date.today().isoformat(), dpi=int(args.dpi))
    _write_caption(d / "caption.txt", summ)
    sp.write_text(json.dumps(summ, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    _log(f"rendered again (fonts missing: {rep['fonts_missing'] or 'none'})")
    return RC_PASS


def build_parser():
    p = argparse.ArgumentParser(
        description="Press -> unload x-z section figure from one RUN_3WAY receipt + state (CPU · no taichi · "
                    "development data only, grid not converged).  rc: 0 figure · 10 figure + '탈압 재접촉' · "
                    "3 figure without (a) (T2 mismatch) · 1 refused (nothing written) · 2 usage.")
    p.add_argument("--receipt", help="out_ulsec/<arm>.json")
    p.add_argument("--state", help="out_ulsec/<arm>_state.npz")
    p.add_argument("--expect-sha256", help="sha256 of the state npz (must also equal the receipt state_npz_sha256)")
    p.add_argument("--out-dir", help="output folder (must be empty or absent)")
    p.add_argument("--y-index", type=int, default=None, help="main section y-cell (default ny//2; SI = ny//4, 3ny//4)")
    p.add_argument("--expect-cells", type=int, default=EXPECT_CELLS_DEFAULT,
                   help="cells per SE diameter the receipt must carry (run block = 8; tests use tiny states)")
    p.add_argument("--no-render", action="store_true", help="gates + data + csv + summary only (no matplotlib)")
    p.add_argument("--dpi", type=int, default=300, help="png resolution")
    p.add_argument("--render-from", default=None, help="re-render figures in a previous out dir (no receipt/state)")
    return p


def main(argv=None, *, prebuilt_initial=None):
    p = build_parser()
    args = p.parse_args(argv)
    try:
        if args.render_from:
            return render_from(args)
        missing = [o for o, v in (("--receipt", args.receipt), ("--state", args.state),
                                  ("--expect-sha256", args.expect_sha256), ("--out-dir", args.out_dir)) if not v]
        if missing:
            p.error("missing " + ", ".join(missing))
        return run(args, prebuilt_initial=prebuilt_initial)
    except Refused as exc:
        print(f"REFUSED {exc}", file=sys.stderr)
        return RC_REFUSED


if __name__ == "__main__":
    sys.exit(main())
