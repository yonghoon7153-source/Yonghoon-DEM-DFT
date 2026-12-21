#!/usr/bin/env python3
"""Tests first — scripts/suyoung_3d_unload_section.py (press -> unload section figure · CPU · no taichi).

Plan T1-T8 (DEM 우선 (수영) (나) 계산 계획 §1) on a tiny real-geometry state: cells 2 · seed 101 (pack_sha256 = the
seed pin) · synthetic load / unload point clouds · stored maps painted by the locked producer itself
(`compute_voxel_metrics_and_tau2(return_vox=True)`) and saved by its own `save_benchmark_state_npz`.

Development data only · grid not converged.  Run (one CPU thread, < 2 min):
    PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
        python3 -B scripts/test_suyoung_3d_unload_section.py
"""
from __future__ import annotations

import copy
import hashlib
import io
import json
import math
import os
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import numpy as np

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_am_benchmark as bm  # noqa: E402
import suyoung_3d_stage4_dev as s3d  # noqa: E402

TOOL_PATH = SCRIPTS / "suyoung_3d_unload_section.py"
ARM = "ulsec_m3_mu25_v0025_8c_s101"
LABEL = "DEVELOPMENT_DATA_ONLY / ULSEC_M3_8C_UNLOAD_SECTION_GRID_UNCONVERGED_LAB20261014"
FIG_LABEL = "개발 자료 · 격자 미수렴"
SEED_PIN_101 = "60db4631a7c5ad7dd25ceee275b4b3ae7f901d59349014d1583edbccf68bb23c"
CELLS = 2
SPEC = dict(
    am_model="full_mpm", lx_um=20.0, ly_um=20.0, lz_um=18.0, d_am_um=6.0, d_se_um=1.0,
    am_wt_frac=0.80, n_am_target=16, cells_per_d_se=CELLS, seed=101,
    grid_origin_shift_dx=[0.0, 0.0, 0.0], dens_gen="lab20261014",
)

us = None            # the tool module (None until it exists)
_TOOL_IMPORT_ERR = None
FIX: dict = {}       # shared tiny fixture (built once)


def _json_default(o):
    if hasattr(o, "item"):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def _sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _deform(pts, z_floor, factor, rng, jitter, ly_box):
    p = np.asarray(pts, dtype=np.float64).copy()
    p[:, 2] = z_floor + (p[:, 2] - z_floor) * factor
    p[:, :2] += rng.normal(0.0, jitter, size=(len(p), 2))
    p[:, 0] %= 1.0
    p[:, 1] %= ly_box
    return p.astype(np.float32)


def _bed_height_um(se_pts, am_pts, z_floor, lx_um):
    z_se = float(np.percentile(se_pts[:, 2], 99.5) - z_floor) * lx_um
    z_am = float(np.percentile(am_pts[:, 2], 99.5) - z_floor) * lx_um
    return max(z_se, z_am)


def _vox_dict(v):
    return {k: val for k, val in v.items() if not k.startswith("_")}


def _hangul_font_available():
    try:
        from matplotlib import font_manager as fm
    except Exception:  # noqa: BLE001
        return False
    for fam in ("Malgun Gothic", "NanumGothic", "Noto Sans CJK KR", "Noto Sans KR", "WenQuanYi Zen Hei"):
        try:
            fm.findfont(fm.FontProperties(family=fam), fallback_to_default=False)
            return True
        except Exception:  # noqa: BLE001
            continue
    return False


def _make_receipt(state_sha, *, recontact=False):
    f = FIX
    init = f["init"]
    pack = init["pack"]
    rcd = bool(recontact)
    verdict = s3d.evaluate_real_load_u4_verdict(
        reached_target=True, max_p_top_load_gpa=0.3012, target_gpa=0.3, u4_neg_top_steps=0,
        nonfinite_count=0, min_p_top_unload_gpa=0.0, require_detach=True, detached=True,
        stabilization_complete=True, recontact_after_detach=rcd,
    )
    rec = dict(
        label=LABEL, physics_result=False, stage3_go=False, three_dimensional_go=False, name=ARM,
        am_model="full_mpm", arch="cuda", seed=101, box_um=[20.0, 20.0, 18.0], d_am_um=6.0, d_se_um=1.0,
        am_wt_actual=pack["am_wt_actual"], n_am=init["n_am"], n_se=init["n_se"], pack_sha256=pack["pack_sha256"],
        cells_per_d_se=CELLS, grid=[init["nx"], init["ny"], init["nz"]], dx_um=round(20.0 / init["nx"], 5),
        grid_origin_shift_dx=[0.0, 0.0, 0.0], z_floor_box=round(f["zf"], 6), z_floor_um=round(f["zf"] * 20.0, 5),
        z_after_load_box=round(f["z_after_load"], 6),
        z_lid_load_target_um=round((f["z_after_load"] - f["zf"]) * 20.0, 6),
        load_target_nz_expected=int(f["vox_load"]["vox_grid"][2]),
        h_bed_init_um=init["h_bed_init_um"], n_fields=init["n_fields"], k_am=init["k_am"], k_se=init["k_se"],
        n_points_total=init["n_pts"], n_points_se=init["n_pts_se"], n_points_am=init["n_pts_am"],
        target_gpa=0.3, mu_se_se=0.0, mu_am_se=0.25, mu_am_am=0.25, platen_mach=0.0025,
        reached_target=True, porosity_init_lid=round(init["por0"], 5), porosity_at_target=0.1,
        z_bed_load_um=round(f["z_bed_load_um"], 4), z_bed_unload_um=round(f["z_bed_ul_um"], 4),
        porosity_after_unload_bed=0.2, springback_pct=round(f["spr_pct"], 3),
        detached=True, detach_stabilization_complete=True, recontact_after_detach=rcd,
        recontact_event_count=(2 if rcd else 0), nonfinite_count=0,
        save_state_path="out_ulsec/" + ARM + "_state.npz", state_npz_sha256=state_sha,
        voxel_load=_vox_dict(f["vox_load"]), voxel_unload=_vox_dict(f["vox_ul"]), verdict=verdict,
        status=("AM_3WAY_PASS" if verdict["u4_real_load_verified"] else "AM_3WAY_INCOMPLETE"),
    )
    dm = init["dens_meta"]
    rec["dens_gen"] = dm["dens_gen"]
    rec["se_vol_frac_target"] = dm["se_vol_frac_target"]
    rec["se_vol_frac_realized"] = dm["se_vol_frac_realized"]
    rec.update(f["bc"])
    return rec


def _write_case(root, receipt):
    out = Path(root) / "out_ulsec"
    out.mkdir(parents=True, exist_ok=True)
    jp = out / (ARM + ".json")
    jp.write_text(json.dumps(receipt, default=_json_default, indent=1), encoding="utf-8")
    return jp


def setUpModule():  # noqa: N802
    global us, _TOOL_IMPORT_ERR
    try:
        import suyoung_3d_unload_section as _us  # noqa: F401
        us = _us
    except Exception as exc:  # noqa: BLE001 — red phase: the tool does not exist yet
        _TOOL_IMPORT_ERR = f"{type(exc).__name__}: {exc}"
        us = None
    t0 = time.monotonic()
    init = bm.prepare_shifted_3way_initial_state(**SPEC)
    nx, ny = init["nx"], init["ny"]
    zf = init["z_floor_box"]
    ly_box = init["ly_box"]
    n_am_pts = init["n_pts_am"]
    se0 = init["se_pts_box"]
    am0 = init["pts_all"][:n_am_pts]
    rng = np.random.default_rng(20261221)
    jit = 0.1 / nx
    se_l = _deform(se0, zf, 0.62, rng, jit, ly_box)
    am_l = _deform(am0, zf, 0.62, rng, jit, ly_box)
    se_u = _deform(se_l, zf, 1.08, rng, jit, ly_box)
    am_u = _deform(am_l, zf, 1.08, rng, jit, ly_box)
    amc0 = init["am_c_box_init"]
    amc_l = amc0.copy()
    amc_l[:, 2] = zf + (amc_l[:, 2] - zf) * 0.62
    amc_u = amc_l.copy()
    amc_u[:, 2] = zf + (amc_u[:, 2] - zf) * 1.08
    z_after_load = zf + (init["z_lid_init"] - zf) * 0.62
    z_bed_load_um = _bed_height_um(se_l, am_l, zf, 20.0)
    z_bed_ul_um = _bed_height_um(se_u, am_u, zf, 20.0)
    spr = (z_bed_ul_um - z_bed_load_um) / max(z_bed_load_um, 1e-6) * 100.0
    common = dict(
        downsample=1, am_gids=init["am_gid_pts"], se_grain_ids_pts=init["se_gid_pts"],
        pvol_se_box=init["pvol_se"], pvol_am_box=init["pvol_am"], return_vox=True,
    )
    vox_load = bm.compute_voxel_metrics_and_tau2(
        se_l, amc_l, init["am_r_box"], nx, ny, zf, z_after_load, 20.0, 20.0, am_pts_box=am_l, **common)
    vox_ul = bm.compute_voxel_metrics_and_tau2(
        se_u, amc_u, init["am_r_box"], nx, ny, zf, zf + z_bed_ul_um / 20.0, 20.0, 20.0, am_pts_box=am_u, **common)
    k_floor = int(round(zf / init["dx"]))
    bc = bm.make_bc_fix_meta(
        "k_floor", "linear", k_floor, init["dx"], None, "linear", lid_control="two_stage_servo",
        lid_slow_trigger_frac=0.75, lid_slow_factor=0.25, lid_servo_kp=0.5,
    )
    tmp = tempfile.TemporaryDirectory(prefix="ulsec_test_")
    root = Path(tmp.name) / "case"
    (root / "out_ulsec").mkdir(parents=True)
    state_p = root / "out_ulsec" / (ARM + "_state.npz")
    bm.save_benchmark_state_npz(
        state_p, se_pts_load=se_l, se_pts_ul=se_u, se_gids=init["se_gid_pts"], se_fids=init["se_fids_local"],
        am_centers_load_box=amc_l, am_centers_ul_box=amc_u, am_radii_box=init["am_r_box"], z_floor_box=zf,
        z_after_load=z_after_load, z_bed_ul_um=z_bed_ul_um, z_bed_load_um=z_bed_load_um, dx=init["dx"],
        lx_um=20.0, ly_um=20.0, lz_um=18.0, nx=nx, ny=ny, pvol_se_box=init["pvol_se"], pvol_am_box=init["pvol_am"],
        am_pts_load=am_l, am_pts_ul=am_u, am_gids=init["am_gid_pts"], sid_vox_load=vox_load["_vox"],
        sid_vox_ul=vox_ul["_vox"], vox_se_gid_load=vox_load["_vox_se_gid"], vox_se_gid_ul=vox_ul["_vox_se_gid"],
        grid_origin_shift_dx=[0.0, 0.0, 0.0], pack_sha256=init["pack"]["pack_sha256"], seed=101,
        am_model="full_mpm", arm_name=ARM, mu_am_se=0.25, platen_mach=0.0025, cells_per_d_se=CELLS,
        dens_meta=init["dens_meta"], bc_fix_meta=bc,
    )
    FIX.update(
        tmp=tmp, root=root, init=init, zf=zf, z_after_load=z_after_load, z_bed_load_um=z_bed_load_um,
        z_bed_ul_um=z_bed_ul_um, spr_pct=spr, vox_load=vox_load, vox_ul=vox_ul, bc=bc, state_path=state_p,
        state_sha=_sha_file(state_p), build_s=time.monotonic() - t0,
    )
    with np.load(state_p, allow_pickle=False) as z:
        FIX["state"] = {k: z[k] for k in z.files}
    FIX["receipt"] = _make_receipt(FIX["state_sha"])
    FIX["receipt_path"] = _write_case(root, FIX["receipt"])
    FIX["wrapper"] = {"inputs": dict(SPEC), "init": init}


def tearDownModule():  # noqa: N802
    t = FIX.get("tmp")
    if t is not None:
        t.cleanup()


class _Base(unittest.TestCase):
    def setUp(self):
        if us is None:
            self.fail("tool scripts/suyoung_3d_unload_section.py is missing or does not import: " + str(_TOOL_IMPORT_ERR))

    def assertRefused(self, gate, fn, *a, **kw):  # noqa: N802
        with self.assertRaises(us.Refused) as cm:
            fn(*a, **kw)
        self.assertEqual(cm.exception.gate, gate, msg=str(cm.exception))
        return cm.exception

    @staticmethod
    def state_copy():
        return {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in FIX["state"].items()}

    @staticmethod
    def run_cli(argv, prebuilt=True):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = us.main(argv, prebuilt_initial=(FIX["wrapper"] if prebuilt else None))
        return rc, out.getvalue(), err.getvalue()


# ---------------------------------------------------------------- T1 — repaint = stored maps, bit for bit
class T1Repaint(_Base):
    def test_t1_repaint_matches_stored_maps_bit_for_bit(self):
        st = FIX["state"]
        planes = us.default_y_indices(int(st["ny"][0]))
        res = us.gate_t1_repaint(st, planes)
        for key, mk in (("vox_load", "sid_vox_load"), ("vox_ul", "sid_vox_ul")):
            self.assertEqual(res[key].dtype, np.uint8)
            self.assertTrue(np.array_equal(res[key], st[mk]), key)
        for key, mk in (("gid_load", "vox_se_gid_load"), ("gid_ul", "vox_se_gid_ul")):
            for iy in planes:
                self.assertTrue(np.array_equal(res[key][:, iy, :], st[mk][:, iy, :].astype(np.int64)), (key, iy))

    def test_t1_tampered_stored_map_refused(self):
        st = self.state_copy()
        v = st["sid_vox_load"]
        idx = tuple(int(i[0]) for i in np.nonzero(v == 6))
        v[idx] = 0
        self.assertRefused("T1", us.gate_t1_repaint, st, us.default_y_indices(int(st["ny"][0])))
        st2 = self.state_copy()
        g = st2["vox_se_gid_ul"]
        iy = us.default_y_indices(int(st2["ny"][0]))[0]
        sel = np.nonzero(g[:, iy, :] >= 0)
        g[sel[0][0], iy, sel[1][0]] += 1
        self.assertRefused("T1", us.gate_t1_repaint, st2, us.default_y_indices(int(st2["ny"][0])))

    def test_t1_rules_read_from_producer_and_drift_detected(self):
        thr, ppc = us.producer_paint_defaults()
        self.assertEqual((thr, ppc), (0.5, 2))
        st = FIX["state"]
        kw = us.state_paint_kwargs(st, "load")
        drift = us.paint_phase_map(**kw, occ_threshold=0.45, gid_fill=None)
        self.assertFalse(np.array_equal(drift["vox"], st["sid_vox_load"]))

    def test_t1_rigid_sphere_route_matches_producer(self):
        rng = np.random.default_rng(7)
        nx = ny = 16
        zf = 2.0 / nx
        se = np.column_stack([rng.random(3000), rng.random(3000), zf + 0.4 * rng.random(3000)]).astype(np.float32)
        gid = rng.integers(0, 40, size=len(se)).astype(np.int32)
        amc = np.array([[0.30, 0.40, zf + 0.15], [0.75, 0.70, zf + 0.22]], dtype=np.float64)
        amr = np.array([0.12, 0.10], dtype=np.float64)
        ref = bm.compute_voxel_metrics_and_tau2(
            se, amc, amr, nx, ny, zf, zf + 0.42, 20.0, 20.0, se_grain_ids_pts=gid,
            pvol_se_box=(1.0 / nx) ** 3 / 10.0, return_vox=True)
        mine = us.paint_phase_map(se, amc, amr, nx, ny, zf, zf + 0.42, am_pts=None, se_gids=gid,
                                  pvol_se=(1.0 / nx) ** 3 / 10.0, pvol_am=None, gid_fill="all")
        self.assertEqual(ref["am_vox_source"], "common_subcell_rigid_spheres")
        self.assertTrue(np.array_equal(mine["vox"], ref["_vox"]))
        self.assertTrue(np.array_equal(mine["gid"], ref["_vox_se_gid"]))

    def test_t1_plane_fill_equals_full_fill(self):
        init = FIX["init"]
        n_am = init["n_pts_am"]
        kw = dict(se_pts=init["se_pts_box"], am_centers=init["am_c_box_init"], am_radii=init["am_r_box"],
                  nx=init["nx"], ny=init["ny"], z_floor_box=init["z_floor_box"], z_top_box=init["z_lid_init"],
                  am_pts=init["pts_all"][:n_am], se_gids=init["se_gid_pts"], pvol_se=init["pvol_se"],
                  pvol_am=init["pvol_am"])
        planes = us.default_y_indices(init["ny"])
        full = us.paint_phase_map(**kw, gid_fill="all")
        part = us.paint_phase_map(**kw, gid_fill=planes)
        ref = bm.compute_voxel_metrics_and_tau2(
            init["se_pts_box"], init["am_c_box_init"], init["am_r_box"], init["nx"], init["ny"], init["z_floor_box"],
            init["z_lid_init"], 20.0, 20.0, am_pts_box=init["pts_all"][:n_am], se_grain_ids_pts=init["se_gid_pts"],
            pvol_se_box=init["pvol_se"], pvol_am_box=init["pvol_am"], return_vox=True)
        self.assertTrue(np.array_equal(full["vox"], ref["_vox"]))           # (a) painting = producer on (a)
        self.assertTrue(np.array_equal(full["gid"], ref["_vox_se_gid"]))
        for iy in planes:
            self.assertTrue(np.array_equal(part["gid"][:, iy, :], full["gid"][:, iy, :]), iy)
        # the cells-2 initial state needs no B-spline gid fill (n_missing 0) -> a cloud that does:
        rng = np.random.default_rng(11)
        nx = ny = 16
        zf = 2.0 / nx
        n = 5000
        se = np.column_stack([rng.random(n), rng.random(n), zf + 0.45 * rng.random(n)]).astype(np.float32)
        gid = rng.integers(0, 60, size=n).astype(np.int32)
        pv = 0.45 * (1.0 / nx) ** 3
        kw2 = dict(am_centers=np.zeros((0, 3)), am_radii=np.zeros(0), nx=nx, ny=ny, z_floor_box=zf,
                   z_top_box=zf + 0.45, am_pts=None, se_gids=gid, pvol_se=pv, pvol_am=None)
        full2 = us.paint_phase_map(se, **kw2, gid_fill="all")
        self.assertGreater(full2["n_missing_gid"], 0, "vacuous: no voxel needed the B-spline gid fill")
        ref2 = bm.compute_voxel_metrics_and_tau2(se, np.zeros((0, 3)), np.zeros(0), nx, ny, zf, zf + 0.45, 20.0,
                                                 20.0, se_grain_ids_pts=gid, pvol_se_box=pv, return_vox=True)
        self.assertTrue(np.array_equal(full2["gid"], ref2["_vox_se_gid"]))
        planes2 = [3, 8, 12]
        part2 = us.paint_phase_map(se, **kw2, gid_fill=planes2)
        filled_on_planes = 0
        for iy in planes2:
            self.assertTrue(np.array_equal(part2["gid"][:, iy, :], full2["gid"][:, iy, :]), iy)
            filled_on_planes += int(np.count_nonzero((full2["gid_assigned"][:, iy, :] < 0)
                                                     & (full2["vox"][:, iy, :] == 6)))
        self.assertGreater(filled_on_planes, 0, "vacuous: no filled cell on the compared planes")
        off = np.ones(ny, bool)
        off[planes2] = False
        self.assertTrue(np.all(part2["gid"][:, off, :][part2["vox"][:, off, :] == 6]
                               == full2["gid_assigned"][:, off, :][part2["vox"][:, off, :] == 6]))

    def test_t1_plane_fill_lonely_voxel_uses_all_points(self):
        nx = ny = 8
        vox = np.zeros((nx, ny, 6), dtype=np.uint8)
        vox[2, 4, 3] = 6
        gid = np.full(vox.shape, -1, dtype=np.int64)
        dx = 1.0 / nx
        se = np.array([[0.30, 0.05, 0.40], [0.90, 0.95, 0.10], [0.31, 0.06, 0.41]], dtype=np.float64)
        g = np.array([7, 3, 5], dtype=np.int64)
        ref = gid.copy()
        bm._fill_missing_se_voxel_grain_ids_bspline_invariant(vox, ref, se, g, nx, ny, 6, dx, 2, 0.0)
        got, _n = us._fill_gid_planes(vox, gid.copy(), se, g, nx, ny, 6, dx, 2, 0.0, [4])
        self.assertGreaterEqual(int(ref[2, 4, 3]), 0)
        self.assertEqual(int(got[2, 4, 3]), int(ref[2, 4, 3]))


# ---------------------------------------------------------------- T2 — pre-press state (a) rebuilt from the run inputs
class T2Initial(_Base):
    def test_t2_inputs_come_from_receipt_and_pins(self):
        self.assertEqual(us.t2_inputs(FIX["receipt"]), SPEC)

    def test_t2_rebuild_positive_end_to_end(self):
        r = us.t2_rebuild_and_check(FIX["receipt"], FIX["state"])
        self.assertTrue(r["ok"], r["reasons"])
        self.assertEqual(r["pack_sha256"], SEED_PIN_101)
        self.assertEqual(r["pack_sha256"], str(FIX["state"]["pack_sha256"]))

    def test_t2_state_pack_not_pin_refused_fast(self):
        st = self.state_copy()
        st["pack_sha256"] = np.array("0" * 64)
        t0 = time.monotonic()
        r = us.t2_rebuild_and_check(FIX["receipt"], st)
        self.assertFalse(r["ok"])
        self.assertLess(time.monotonic() - t0, 3.0)
        self.assertTrue(any("pin" in s for s in r["reasons"]), r["reasons"])

    def test_t2_receipt_tamper_detected(self):
        rec = copy.deepcopy(FIX["receipt"])
        rec["h_bed_init_um"] = rec["h_bed_init_um"] + 0.001
        r = us.t2_check(rec, FIX["state"], FIX["wrapper"])
        self.assertFalse(r["ok"])
        rec2 = copy.deepcopy(FIX["receipt"])
        rec2["box_um"] = [20.0, 20.0, 17.9]
        r2 = us.t2_check(rec2, FIX["state"], FIX["wrapper"])
        self.assertFalse(r2["ok"])
        ok = us.t2_check(FIX["receipt"], FIX["state"], FIX["wrapper"])
        self.assertTrue(ok["ok"], ok["reasons"])

    def test_t2_point_order_binding(self):
        st = self.state_copy()
        g = st["se_gids"]
        j = int(np.nonzero(g != g[0])[0][0])
        g[0], g[j] = g[j], g[0]
        r = us.t2_check(FIX["receipt"], st, FIX["wrapper"])
        self.assertFalse(r["ok"])
        self.assertTrue(any("se_gids" in s for s in r["reasons"]), r["reasons"])


# ---------------------------------------------------------------- T3 — point counts · order · periodic minimum image
class T3Points(_Base):
    def test_t3_point_counts_bound(self):
        us.gate_structure(FIX["receipt"], FIX["state"], expect_cells=CELLS)
        st = self.state_copy()
        st["se_pts_ul"] = st["se_pts_ul"][:-1]
        self.assertRefused("STRUCT", us.gate_structure, FIX["receipt"], st, expect_cells=CELLS)
        st2 = self.state_copy()
        st2["am_pts_load"] = st2["am_pts_load"][:-1]
        self.assertRefused("STRUCT", us.gate_structure, FIX["receipt"], st2, expect_cells=CELLS)
        st3 = self.state_copy()
        st3["se_pts_load"] = st3["se_pts_load"].copy()
        st3["se_pts_load"][3, 2] = np.nan
        self.assertRefused("STRUCT", us.gate_structure, FIX["receipt"], st3, expect_cells=CELLS)

    def test_t3_periodic_minimum_image_displacement(self):
        b = np.array([[0.999, 0.5, 0.10], [0.4, 0.0005, 0.10], [0.2, 0.2, 0.10]])
        c = np.array([[0.001, 0.5, 0.10], [0.4, 0.9995, 0.10], [0.2, 0.2, 0.90]])
        d = us.se_displacement_um(b, c, lx_um=20.0, ly_box=1.0)
        self.assertAlmostEqual(float(d[0]), 0.04, places=9)
        self.assertAlmostEqual(float(d[1]), 0.02, places=9)
        self.assertAlmostEqual(float(d[2]), 16.0, places=9)


# ---------------------------------------------------------------- T4 — section orientation and scale
class T4Section(_Base):
    def test_t4_single_sphere_section_disc(self):
        nx = ny = 40
        dx_um = 20.0 / nx
        zf = 2.0 / nx
        x0, y0, z0, r = 0.30, 0.5625, zf + 0.20, 0.10
        res = us.paint_phase_map(np.zeros((0, 3), np.float32), np.array([[x0, y0, z0]]), np.array([r]), nx, ny,
                                 zf, zf + 0.7, am_pts=None, se_gids=None, pvol_se=None, pvol_am=None, gid_fill=None)
        iy = int(math.floor(y0 * nx)) % ny
        sec = us.section_slice(res["vox"], iy)
        nz = res["vox"].shape[2]
        self.assertEqual(sec.shape, (nz, nx))
        self.assertEqual(us.section_extent_um(nx, nz, dx_um), (0.0, 20.0, 0.0, nz * dx_um))
        kk, ii = np.nonzero(sec == 2)
        self.assertGreater(len(kk), 10)
        xc = (ii + 0.5) * dx_um
        zc = (kk + 0.5) * dx_um
        self.assertLess(abs(float(np.mean(xc)) - x0 * 20.0), 0.5 * dx_um)
        self.assertLess(abs(float(np.mean(zc)) - (z0 - zf) * 20.0), 0.5 * dx_um)
        yc = (iy + 0.5) / nx
        r_eff_um = math.sqrt(r * r - (yc - y0) ** 2) * 20.0
        area = len(kk) * dx_um * dx_um
        self.assertLess(abs(area / (math.pi * r_eff_um ** 2) - 1.0), 0.15)
        self.assertLess(int(np.max(kk)), nz // 2)            # z up: the low sphere sits in the low rows


# ---------------------------------------------------------------- T5 — void fraction against z
class T5Void(_Base):
    def test_t5_void_fraction_profile_hand_count(self):
        v = np.zeros((2, 2, 3), dtype=np.uint8)
        v[:, :, 0] = 6
        v[:, :, 1] = 2
        v[1, 1, 1] = 0
        z, eps = us.void_fraction_profile(v, dx_um=0.5)
        self.assertTrue(np.allclose(z, [0.25, 0.75, 1.25]))
        self.assertTrue(np.allclose(eps, [0.0, 0.25, 1.0]))
        self.assertAlmostEqual(us.map_porosity(v), 5.0 / 12.0)


# ---------------------------------------------------------------- T7 — input gates (sha256 binding · strict JSON)
class T7Input(_Base):
    def test_t7_receipt_sha_mismatch_refused(self):
        rec = copy.deepcopy(FIX["receipt"])
        rec["state_npz_sha256"] = "f" * 64
        self.assertRefused("T7", us.gate_t7_sha, FIX["state_path"], FIX["state_sha"], rec)
        self.assertRefused("T7", us.gate_t7_sha, FIX["state_path"], "e" * 64, FIX["receipt"])
        self.assertRefused("T7", us.gate_t7_sha, FIX["state_path"], FIX["state_sha"].upper(), FIX["receipt"])
        self.assertEqual(us.gate_t7_sha(FIX["state_path"], FIX["state_sha"], FIX["receipt"]), FIX["state_sha"])

    def test_t7_strict_json(self):
        self.assertRefused("T7", us.strict_json_load, b'{"a": 1, "a": 2}')
        self.assertRefused("T7", us.strict_json_load, b'{"a": NaN}')
        self.assertRefused("T7", us.strict_json_load, b'{"a": 1e999}')
        self.assertEqual(us.strict_json_load(b'{"a": 1.5}'), {"a": 1.5})

    def test_t7_cli_wrong_expect_sha_refused_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "o"
            rc, _o, err = self.run_cli(["--receipt", str(FIX["receipt_path"]), "--state", str(FIX["state_path"]),
                                        "--expect-sha256", "a" * 64, "--expect-cells", str(CELLS),
                                        "--out-dir", str(out), "--dpi", "60"])
            self.assertEqual(rc, 1)
            self.assertIn("T7", err)
            self.assertFalse(out.exists() and any(out.iterdir()))


# ---------------------------------------------------------------- T8 — end criteria (mirror of the run block endcheck)
class T8End(_Base):
    def test_t8_clean_pass(self):
        r = us.gate_t8_endcheck(FIX["receipt"], expect_cells=CELLS)
        self.assertEqual(r["cls"], "PASS")
        self.assertFalse(r["recontact"])

    def test_t8_each_criterion_broken_refused(self):
        cases = {
            "status_incomplete": ("status", "AM_3WAY_INCOMPLETE"),
            "status_unknown": ("status", "AM_3WAY_DONE"),
            "reached_target": ("reached_target", False),
            "detached": ("detached", False),
            "stab": ("detach_stabilization_complete", False),
            "recontact_alone": ("recontact_after_detach", True),
            "recontact_not_bool": ("recontact_after_detach", 0),
            "nonfinite": ("nonfinite_count", 1),
            "label": ("label", "DEVELOPMENT_DATA_ONLY / OTHER"),
            "name": ("name", "other_arm"),
            "save_state_path": ("save_state_path", "out_ulsec/x_state.npz"),
            "cells": ("cells_per_d_se", CELLS + 1),
            "mach": ("platen_mach", 0.003),
            "mu_bool": ("mu_am_se", True),
            "pack": ("pack_sha256", "1" * 64),
            "physics_result": ("physics_result", True),
            "verdict_key": ("verdict", {"real_load_reached": True}),
        }
        for name, (k, v) in cases.items():
            rec = copy.deepcopy(FIX["receipt"])
            rec[k] = v
            with self.subTest(name=name):
                self.assertRefused("T8", us.gate_t8_endcheck, rec, expect_cells=CELLS)
        rec = copy.deepcopy(FIX["receipt"])
        del rec["detached"]
        self.assertRefused("T8", us.gate_t8_endcheck, rec, expect_cells=CELLS)

    def test_t8_recontact_only_draws_with_chip(self):
        rec = _make_receipt(FIX["state_sha"], recontact=True)
        r = us.gate_t8_endcheck(rec, expect_cells=CELLS)
        self.assertEqual(r["cls"], "UNLOAD_RECONTACT_HOLD")
        self.assertTrue(r["recontact"])
        self.assertIn("탈압 재접촉", r["chips"])
        bad = copy.deepcopy(rec)
        bad["recontact_event_count"] = 0
        self.assertRefused("T8", us.gate_t8_endcheck, bad, expect_cells=CELLS)


# ---------------------------------------------------------------- full runs (T6 figure · outputs · recontact · partial)
class FullRun(_Base):
    runs: dict = {}

    @classmethod
    def setUpClass(cls):
        if us is None:
            return
        cls.td = tempfile.TemporaryDirectory(prefix="ulsec_full_")
        base = Path(cls.td.name)
        rec_rcd = _make_receipt(FIX["state_sha"], recontact=True)
        rcd_root = base / "rcd"
        rcd_json = _write_case(rcd_root, rec_rcd)
        bad = copy.deepcopy(FIX["receipt"])
        bad["h_bed_init_um"] = bad["h_bed_init_um"] + 0.5
        bad_json = _write_case(base / "bad", bad)
        for tag, rj in (("pass", FIX["receipt_path"]), ("rcd", rcd_json), ("t2fail", bad_json)):
            out = base / ("out_" + tag)
            argv = ["--receipt", str(rj), "--state", str(FIX["state_path"]), "--expect-sha256", FIX["state_sha"],
                    "--expect-cells", str(CELLS), "--out-dir", str(out), "--dpi", "60"]
            rc, o, e = _Base.run_cli(argv)
            cls.runs[tag] = dict(rc=rc, out=out, stdout=o, stderr=e)

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "td", None) is not None:
            cls.td.cleanup()

    def _svg(self, tag, name="section_main.svg"):
        return (self.runs[tag]["out"] / name).read_text(encoding="utf-8")

    def test_full_pass_outputs_and_summary(self):
        r = self.runs["pass"]
        self.assertEqual(r["rc"], 0, r["stderr"])
        out = r["out"]
        for fn in ("section_main.svg", "section_main.png", "section_si.svg", "section_si.png", "void_fraction_z.csv",
                   "summary.json", "section_data.npz", "caption.txt"):
            self.assertTrue((out / fn).is_file(), fn)
        s = json.loads((out / "summary.json").read_text(encoding="utf-8"))
        self.assertEqual(s["label"], FIG_LABEL)
        self.assertTrue(s["a_drawn"])
        self.assertEqual(s["endcheck"], "PASS")
        for g in ("T7", "T8", "STRUCT", "T1", "T2"):
            self.assertTrue(s["gates"][g]["passed"], g)
        self.assertEqual(s["inputs"]["state_npz_sha256"], FIX["state_sha"])
        self.assertEqual(s["inputs"]["receipt_sha256"], _sha_file(FIX["receipt_path"]))
        self.assertEqual(s["tool_sha256"], _sha_file(TOOL_PATH))
        self.assertTrue(s["producer_sha256"]["suyoung_3d_am_benchmark.py"].startswith("76d0cf3a"))
        self.assertEqual(s["springback_pct_receipt"], FIX["receipt"]["springback_pct"])
        self.assertEqual(s["bed_height_um"]["load"], FIX["receipt"]["z_bed_load_um"])
        self.assertEqual(s["bed_height_um"]["unload"], FIX["receipt"]["z_bed_unload_um"])
        self.assertEqual(set(s["porosity_voxel"]), {"a", "b", "c"})
        self.assertNotIn(str(FIX["root"]), json.dumps(s))          # no absolute paths in the summary
        rows = (out / "void_fraction_z.csv").read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(rows[0], "state,z_index,z_center_um,void_fraction")
        self.assertEqual({ln.split(",")[0] for ln in rows[1:]}, {"a", "b", "c"})
        nz_b = FIX["state"]["sid_vox_load"].shape[2]
        z, eps = us.void_fraction_profile(FIX["state"]["sid_vox_load"], dx_um=20.0 / int(FIX["state"]["nx"][0]))
        got = [float(ln.split(",")[3]) for ln in rows[1:] if ln.startswith("b,")]
        self.assertEqual(len(got), nz_b)
        self.assertTrue(np.allclose(got, eps))

    def test_t6_figure_label_fonts_spines_ticks(self):
        svg = self._svg("pass")
        self.assertGreaterEqual(svg.count(FIG_LABEL), 2)
        self.assertIn("Malgun Gothic", svg)
        self.assertIn("Aptos", svg)
        self.assertIn("<text", svg)
        self.assertNotIn("탈압 재접촉", svg)
        s = json.loads((self.runs["pass"]["out"] / "summary.json").read_text(encoding="utf-8"))
        rep = s["figure_report"]
        self.assertFalse(rep["top_right_spines_visible"])
        self.assertLess(rep["max_ticks_per_axis"], 7)
        self.assertNotIn("0.0", rep["tick_labels"])
        self.assertTrue(rep["legend_outside_axes"])
        if rep["fonts_missing"]:
            self.assertIn("초안", svg)
        si = self._svg("pass", "section_si.svg")
        self.assertGreaterEqual(si.count(FIG_LABEL), 2)
        for k in ("$z$", "$\\varepsilon$"):
            self.assertTrue(any(k in t for t in rep["axis_labels"]), k)
        # no tofu: a Hangul string that also carries $..$ math is laid out by mathtext with ONE font (no per-glyph
        # fallback) -> it must get a Hangul-capable family first (seen in the first render: '¤' boxes in titles)
        if _hangul_font_available():
            self.assertTrue(rep.get("hangul_font"))
            for r in (rep, s["figure_report_si"]):
                self.assertEqual(r["missing_glyphs"], [], r["missing_glyphs"])
            self.assertNotIn("\u00a4", svg)      # mathtext writes its dummy glyph '¤' for a missing one
            self.assertNotIn("\u00a4", si)

    def test_t6_mixed_math_hangul_strings_get_hangul_family(self):
        fonts = {"families": ["Aptos", "Malgun Gothic", "Liberation Sans"],
                 "families_ko": ["Malgun Gothic", "WenQuanYi Zen Hei", "Aptos", "Liberation Sans"]}
        self.assertEqual(us._family_for_text(r"$x$ (µm)", fonts), None)
        self.assertEqual(us._family_for_text("빈틈 몫", fonts), None)
        self.assertEqual(us._family_for_text(r"$\varepsilon$ (빈틈 몫)", fonts), fonts["families_ko"])
        self.assertEqual(us._family_for_text(r"가격 \$5", fonts), None)       # escaped dollar = no math

    def test_t6_tick_formatter(self):
        f = us.tick_formatter()
        self.assertEqual(f(0.0, 0), "0")
        self.assertEqual(f(5.0, 0), "5")
        self.assertEqual(f(-0.5, 0), "\u22120.5")
        self.assertEqual(f(1000.0, 0), "1000")

    def test_full_recontact_run_carries_chip(self):
        r = self.runs["rcd"]
        self.assertEqual(r["rc"], 10, r["stderr"])
        self.assertIn("탈압 재접촉", self._svg("rcd"))
        s = json.loads((r["out"] / "summary.json").read_text(encoding="utf-8"))
        self.assertEqual(s["endcheck"], "UNLOAD_RECONTACT_HOLD")
        self.assertIn("탈압 재접촉", s["chips"])

    def test_full_t2_failure_draws_without_a(self):
        r = self.runs["t2fail"]
        self.assertEqual(r["rc"], 3, r["stderr"])
        s = json.loads((r["out"] / "summary.json").read_text(encoding="utf-8"))
        self.assertFalse(s["a_drawn"])
        self.assertFalse(s["gates"]["T2"]["passed"])
        self.assertTrue(s["gates"]["T2"]["reasons"])
        svg = self._svg("t2fail")
        self.assertIn("그리지 않음", svg)
        self.assertGreaterEqual(svg.count(FIG_LABEL), 2)
        self.assertNotIn("a", {ln.split(",")[0] for ln in
                               (r["out"] / "void_fraction_z.csv").read_text(encoding="utf-8").strip().splitlines()[1:]})

    def test_render_from_reuses_small_bundle_and_checks_sha(self):
        src = self.runs["pass"]["out"]
        with tempfile.TemporaryDirectory() as td:
            dst = Path(td) / "re"
            dst.mkdir()
            for fn in ("summary.json", "section_data.npz"):
                (dst / fn).write_bytes((src / fn).read_bytes())
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                rc = us.main(["--render-from", str(dst), "--dpi", "60"])
            self.assertEqual(rc, 0, err.getvalue())
            self.assertGreaterEqual((dst / "section_main.svg").read_text(encoding="utf-8").count(FIG_LABEL), 2)
            raw = bytearray((dst / "section_data.npz").read_bytes())
            raw[-30] ^= 0xFF
            (dst / "section_data.npz").write_bytes(bytes(raw))
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                rc2 = us.main(["--render-from", str(dst), "--dpi", "60"])
            self.assertEqual(rc2, 1)


# ---------------------------------------------------------------- environment contract
class Env(_Base):
    def test_no_taichi_import_and_cli_help(self):
        code = ("import sys; sys.path.insert(0, %r); import suyoung_3d_unload_section as u; "
                "u.import_producer(); print('taichi' in sys.modules)") % str(SCRIPTS)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        p = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, env=env, timeout=120)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(p.stdout.strip().splitlines()[-1], "False")
        h = subprocess.run([sys.executable, "-B", str(TOOL_PATH), "--help"], capture_output=True, text=True,
                           env=env, timeout=120)
        self.assertEqual(h.returncode, 0, h.stderr)
        self.assertIn("--expect-sha256", h.stdout)

    def test_no_matplotlib_refuses_before_writing_unless_no_render(self):
        # server venv may lack matplotlib: without --no-render the tool must refuse up front (nothing written)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "o"
            code = ("import sys; sys.path.insert(0, %r); sys.modules['matplotlib'] = None; "
                    "import suyoung_3d_unload_section as u; sys.exit(u.main(sys.argv[1:]))") % str(SCRIPTS)
            argv = ["--receipt", str(FIX["receipt_path"]), "--state", str(FIX["state_path"]), "--expect-sha256",
                    FIX["state_sha"], "--expect-cells", str(CELLS), "--out-dir", str(out)]
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
            p = subprocess.run([sys.executable, "-B", "-c", code] + argv, capture_output=True, text=True, env=env,
                               timeout=300)
            self.assertEqual(p.returncode, 1, p.stderr)
            self.assertIn("--no-render", p.stderr)
            self.assertFalse(out.exists() and any(out.iterdir()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
