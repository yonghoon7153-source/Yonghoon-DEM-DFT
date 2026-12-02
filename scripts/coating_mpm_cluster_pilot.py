#!/usr/bin/env python3
"""2D Coating MPM Stage 2: Multi-SE Agglomerate Cluster (N_SE=7) Pinch-Shear Coating on Curved AM (6:1).

DEVELOPMENT_DATA_ONLY (physics_result=False, stage3_go=False, three_dimensional_go=False).
Compares single-field S (SE-SE welded) vs multi-field F (pinned GapProjector, mu=0.5) on an
agglomerated 7-grain plastic SE cluster squeezed and sheared onto a curved rigid AM (R_AM = 6 R_SE).
Imports the 7 byte-pinned suyoung sources read-only WITHOUT modifying a single byte.
"""
import argparse
import concurrent.futures
import csv
import importlib.util
import json
import math
import os
from pathlib import Path
import sys
import time

import numpy as np


REPO = Path(__file__).resolve().parents[1]
DRIVER_PATH = REPO / "docs" / "reviews" / "suyoung_next_registrations_20261125" / "driver" / "driver.py"
PILOT_PATH = REPO / "scripts" / "coating_mpm_impact_pilot.py"
LABEL = "DEVELOPMENT_DATA_ONLY"


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


driver = _load_module("suyoung_pinned_reg_driver_clust", DRIVER_PATH)
pilot = _load_module("coating_mpm_impact_pilot_for_clust", PILOT_PATH)


def load_engine(root=REPO):
    return driver.Engine(root)


def build_7disk_se_cluster(am_center, r_am, r_se, grid):
    """Deterministic non-overlapping 7-disk SE agglomerate nestled on curved AM crown."""
    gap_surf = 0.6 / float(grid)
    gap_dd = 0.0025  # small positive separation so initial Z0 == 0 strictly
    pitch = 2.0 * r_se + gap_dd
    r_orb = r_am + r_se + gap_surf
    # Row 0 (bottom 2 disks nestled symmetrically around AM crown at +-dtheta)
    dtheta = math.asin(min(0.95, (0.5 * pitch) / r_orb))
    c0_l = np.array([am_center[0] - r_orb * math.sin(dtheta), am_center[1] + r_orb * math.cos(dtheta)])
    c0_r = np.array([am_center[0] + r_orb * math.sin(dtheta), am_center[1] + r_orb * math.cos(dtheta)])

    # Row 1 (middle 3 disks sitting cleanly above row 0)
    y1_center = c0_l[1] + math.sqrt(max(pitch * pitch - (0.5 * pitch) ** 2, 1e-6)) + 0.001
    # Ensure outer middle disks also clear AM circle!
    y1_outer_min = am_center[1] + math.sqrt(max(r_orb * r_orb - (pitch) ** 2, 0.0)) + 0.001
    y1 = max(y1_center, y1_outer_min)
    c1_l = np.array([am_center[0] - pitch, y1])
    c1_m = np.array([am_center[0], y1])
    c1_r = np.array([am_center[0] + pitch, y1])

    # Row 2 (top 2 disks nestled above middle row)
    y2 = y1 + math.sqrt(max(pitch * pitch - (0.5 * pitch) ** 2, 1e-6)) + 0.001
    c2_l = np.array([am_center[0] - 0.5 * pitch, y2])
    c2_r = np.array([am_center[0] + 0.5 * pitch, y2])

    centers = np.vstack((c0_l, c0_r, c1_l, c1_m, c1_r, c2_l, c2_r))
    # Verify strictly zero overlap (disk-disk and disk-AM)
    for i in range(len(centers)):
        d_am = float(np.linalg.norm(centers[i] - am_center))
        if d_am < r_am + r_se:
            raise ValueError(f"SE disk {i} overlaps AM: dist={d_am} < {r_am + r_se}")
        for j in range(i + 1, len(centers)):
            d_ij = float(np.linalg.norm(centers[i] - centers[j]))
            if d_ij < 2.0 * r_se:
                raise ValueError(f"SE disks {i},{j} overlap: dist={d_ij} < {2*r_se}")
    return centers


def seed_cluster_disks(centers, r_se, grid):
    xs, ids, vols = [], [], []
    for idx, c in enumerate(centers):
        pts, v = pilot.seed_single_se_disk(c, r_se, grid)
        xs.append(pts)
        ids.append(np.full(len(pts), idx, dtype=int))
        vols.append(v)
    return np.vstack(xs), np.concatenate(ids), np.concatenate(vols)


def build_cluster_boundary(floor_mod, x, se_ids, centers, r_se, single_field):
    verts = floor_mod.DISK_BOUNDARY_VERTICES
    th = 2.0 * np.pi * np.arange(verts) / verts
    uc = np.column_stack((np.cos(th), np.sin(th)))
    pos, own = [], []
    for body in range(len(centers)):
        surf = centers[body] + float(r_se) * uc
        idx = np.flatnonzero(se_ids == body)
        delta = surf[:, None, :] - x[idx][None, :, :]
        closest = np.argmin(np.einsum("sqi,sqi->sq", delta, delta), axis=1)
        pos.append(surf)
        own.append(idx[closest])
    own = np.concatenate(own)
    grp = np.zeros(len(own), dtype=int) if single_field else se_ids[own]
    return floor_mod.MaterialBoundary(own, np.concatenate(pos), grp)


CLUSTER_COLS = (
    "step", "time", "phase", "y_blade", "blade_x_disp_over_D",
    "p_blade_n_over_sy", "p_blade_t_over_sy", "f_am_n_over_syD",
    "cluster_ar", "mean_grain_ar", "theta_cov_deg", "n_se_touch", "ke_se",
)


def run_cluster_arm(
    engine,
    arm_id,
    contact="F",
    pinch_frac=0.40,
    shear_over_d=1.20,
    mu=0.5,
    cells=12,
    out=None,
    n_steps_override=None,
):
    driver.require(contact in ("S", "F"), f"unknown contact {contact}")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()

    mat = engine.solver.model  # byte-pinned 3a J2 plastic SE (E=1, nu=0.45, sigma_y=0.04)
    d_se = 0.06
    r_se = 0.5 * d_se
    r_am = 6.0 * r_se  # 0.18 (6:1 curved AM)
    grid = round(cells / d_se)  # 200 at 12 cells/D_SE
    dt = engine.u6b.step_size(type("S", (), {"DIAMETER": d_se, "model": mat})(), cells)
    c_s = math.sqrt(mat.MU / mat.RHO)
    sigma_y = 0.04 * mat.E

    am_center = np.array([0.50, 0.22], dtype=float)
    am = pilot.RigidDisk(
        x=am_center.copy(), v=np.zeros(2, dtype=float), theta=0.0, omega=0.0,
        radius=r_am, mass=math.inf, inertia=math.inf,
    )
    se_centers = build_7disk_se_cluster(am_center, r_am, r_se, grid)
    single_field = (contact == "S")
    floor = engine.fresh(driver.FLOOR_PATH, f"cl_floor_{arm_id}_{id(out)}")
    x, se_ids, volume = seed_cluster_disks(se_centers, r_se, grid)
    v = np.zeros_like(x)
    affine = np.zeros((len(x), 2, 2), dtype=float)
    elastic = np.broadcast_to(np.eye(2), affine.shape).copy()
    fields = np.zeros_like(se_ids) if single_field else se_ids.copy()
    boundary = build_cluster_boundary(floor, x, se_ids, se_centers, r_se, single_field)
    projector = None
    if not single_field:
        kernel = engine.fresh(driver.KERNEL_PATH, f"cl_kern_{arm_id}_{id(out)}")
        projector = engine.gap.GapProjector(kernel)

    y_crown = am_center[1] + r_am  # 0.40
    y_top0 = float(np.max(se_centers[:, 1])) + r_se
    h_clust0 = y_top0 - y_crown
    y_blade0 = y_top0 + 0.5 / float(grid)

    v_pinch = 0.03 * c_s
    v_shear = 0.03 * c_s
    u_pinch = float(pinch_frac) * h_clust0 + 0.8 / float(grid)
    u_shear = float(shear_over_d) * d_se
    u_rel = 0.35 * h_clust0

    if n_steps_override is None:
        n_pinch = math.ceil(u_pinch / (v_pinch * dt))
        n_shear = math.ceil(u_shear / (v_shear * dt)) if u_shear > 0.0 else 0
        n_rel = math.ceil(u_rel / (v_pinch * dt))
    else:
        n_pinch = int(n_steps_override)
        n_shear = int(n_steps_override) if u_shear > 0.0 else 0
        n_rel = int(n_steps_override)

    def diag_metrics():
        sh_all = pilot.compute_shape_metrics(x, volume, d_se)
        g_ars = []
        n_touch = 0
        cutoff = r_am + 1.5 / float(grid)
        for b in range(len(se_centers)):
            m = (se_ids == b)
            xb = x[m]
            g_ars.append(pilot.compute_shape_metrics(xb, volume[m], d_se)["aspect_ratio"])
            d_b = np.sqrt((xb[:, 0] - am.x[0]) ** 2 + (xb[:, 1] - am.x[1]) ** 2)
            if np.any(d_b <= cutoff):
                n_touch += 1
        cov_deg, _ = pilot.compute_conformal_arc_deg(x, am.x, am.radius, grid)
        return sh_all["aspect_ratio"], float(np.mean(g_ars)), cov_deg, n_touch

    cl_ar0, gr_ar0, cov0, nt0 = diag_metrics()
    y_blade = y_blade0
    x_blade_disp = 0.0
    peak_p_blade = 0.0
    max_load_step = 0
    theta_at_max_load = cov0
    min_blade_n = math.inf
    min_am_n = math.inf
    peak_cov = cov0
    max_arc_step = 0
    steps_done = 0
    nn = (grid + 1) ** 2

    phases = [("PINCH", n_pinch, 0.0, -v_pinch)]
    if n_shear > 0:
        phases.append(("SHEAR", n_shear, v_shear, 0.0))
    phases.append(("RELEASE", n_rel, 0.0, v_pinch))

    with (out / "trace.csv").open("w", encoding="ascii", newline="") as f:
        w = csv.writer(f)
        w.writerow(CLUSTER_COLS)
        w.writerow([0, 0.0, "INITIAL", y_blade, 0.0, 0.0, 0.0, 0.0, cl_ar0, gr_ar0, cov0, nt0, 0.0])

        for phase, n_ph, vxb, vyb in phases:
            for _ in range(n_ph):
                steps_done += 1
                y_blade += vyb * dt
                x_blade_disp += vxb * dt

                nodes, weights, gradient, offset = mat.stencil(x, grid)
                key, slots = np.unique((fields[:, None] * nn + nodes).ravel(), return_inverse=True)
                slots = slots.reshape(weights.shape)
                wm = volume[:, None] * weights
                transfer = volume[:, None, None] * (affine - dt * 4.0 * grid * grid * mat.stress(elastic))
                momentum = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * np.einsum("pij,pqj->pqi", transfer, offset)
                flat = slots.ravel()

                mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))
                mom = np.column_stack([np.bincount(flat, weights=momentum[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
                grad = np.column_stack([np.bincount(flat, weights=(-volume[:, None] * gradient[:, :, d]).ravel(), minlength=len(key)) for d in range(2)])
                gv = np.divide(mom, mass[:, None], out=np.zeros_like(mom), where=mass[:, None] > 0.0)
                node = key % nn
                xy = np.column_stack(np.divmod(node, grid + 1)) / float(grid)

                # Bind boundary vertices for GapProjector transport (floor=0.05 well below AM)
                wall = boundary.bind(x, weights, offset, slots, grid, 0.05, dt)

                # 1) Multi-field SE-SE contact (GapProjector) if F
                if projector is not None:
                    cnt = np.bincount(se_ids, minlength=len(se_centers))
                    cur_c = np.column_stack([np.bincount(se_ids, weights=x[:, d], minlength=len(se_centers)) / cnt for d in range(2)])
                    projector.project(boundary, dt, key // nn, node, mass, grad, gv, cur_c, mu)

                # 2) Curved AM unilateral A'-0 contact + Unilateral upper blade + re-project AM
                st1 = pilot.project_disk_se_contact(xy, mass, gv, am, dt, grid, mu=mu, bilateral=False, n_sweeps=6)
                j_bn, j_bt = pilot.project_top_blade_unilateral(xy, mass, gv, y_blade, vxb, vyb, dt, grid, mu=mu)
                st2 = pilot.project_disk_se_contact(xy, mass, gv, am, dt, grid, mu=mu, bilateral=False, n_sweeps=6)

                # G2P + boundary transport
                vel_s = gv[slots]
                v = np.einsum("pq,pqi->pi", weights, vel_s)
                affine = 4.0 * grid * grid * np.einsum("pq,pqi,pqj->pij", weights, vel_s, offset)
                x = x + dt * v
                elastic = mat.plastic_project((np.eye(2) + dt * affine) @ elastic)
                wall.transport(gv)

                if not np.isfinite(x).all():
                    raise ArithmeticError(f"nonfinite SE state in {arm_id} step {steps_done}")

                p_bn = (j_bn / dt) / (sigma_y * d_se * 3.0)  # normalized by 3*D_SE cluster footprint
                p_bt = (j_bt / dt) / (sigma_y * d_se * 3.0)
                f_amn = ((st1["jn_sum"] + st2["jn_sum"]) / dt) / (sigma_y * d_se * 3.0)
                min_blade_n = min(min_blade_n, p_bn)
                min_am_n = min(min_am_n, f_amn)

                # Log shape metrics every step (lightweight, N_pts ~ 1100)
                cl_ar, gr_ar, cov_d, nt = diag_metrics()
                if p_bn > peak_p_blade:
                    peak_p_blade = p_bn
                    max_load_step = steps_done
                    theta_at_max_load = cov_d
                if cov_d > peak_cov:
                    peak_cov = cov_d
                    max_arc_step = steps_done
                ke_se = 0.5 * float(volume @ np.einsum("pi,pi->p", v, v))
                w.writerow([steps_done, steps_done * dt, phase, y_blade, x_blade_disp / d_se,
                            p_bn, p_bt, f_amn, cl_ar, gr_ar, cov_d, nt, ke_se])

    trace_raw = (out / "trace.csv").read_bytes()
    cl_ar_end, gr_ar_end, cov_end, nt_end = diag_metrics()
    res = dict(
        label=LABEL,
        physics_result=False,
        stage3_go=False,
        three_dimensional_go=False,
        registration="coating_mpm_cluster_20261202",
        arm_id=arm_id,
        contact=contact,
        status="COMPLETE",
        n_se_disks=len(se_centers),
        n_se_points=len(x),
        r_am_over_r_se=6.0,
        pinch_frac=float(pinch_frac),
        shear_over_d=float(shear_over_d),
        mu=float(mu),
        cells=int(cells),
        grid=grid,
        dt=dt,
        steps_done=steps_done,
        elapsed_s=time.monotonic() - t0,
        cluster_ar_initial=cl_ar0,
        cluster_ar_final=cl_ar_end,
        mean_grain_ar_final=gr_ar_end,
        max_load_step=max_load_step,
        max_arc_step=max_arc_step,
        theta_cov_at_max_load_deg=theta_at_max_load,
        theta_cov_whole_trace_max_deg=peak_cov,
        theta_cov_peak_deg=peak_cov,
        theta_cov_final_deg=cov_end,
        n_se_touch_final=nt_end,
        peak_p_blade_over_sy=peak_p_blade,
        min_blade_n_over_sy=0.0 if math.isinf(min_blade_n) else min_blade_n,
        min_am_n_over_sy=0.0 if math.isinf(min_am_n) else min_am_n,
        sources=engine.source_record(),
        trace_sha256=driver.sha(trace_raw),
    )
    np.savez_compressed(out / "final_state.npz", se_x=x, se_ids=se_ids, am_x=am.x, am_r=np.array([am.radius]))
    driver.write_json(out / "result.json", res)
    driver.write_json(out / "receipt.json", dict(
        label=LABEL, trace_sha256=res["trace_sha256"],
        result_sha256=driver.sha((out / "result.json").read_bytes()), rows=steps_done + 1,
    ))
    return res


def _run_spec(args):
    arm_id, contact, pinch, shear, mu, cells, out_root = args
    eng = load_engine(REPO)
    r = run_cluster_arm(eng, arm_id, contact=contact, pinch_frac=pinch, shear_over_d=shear, mu=mu, cells=cells, out=Path(out_root) / arm_id)
    print(f"[DONE] {arm_id}: cov@Pmax={r['theta_cov_at_max_load_deg']:.1f} cov_max={r['theta_cov_whole_trace_max_deg']:.1f} cov_end={r['theta_cov_final_deg']:.1f} touch={r['n_se_touch_final']}/7 cl_AR={r['cluster_ar_final']:.3f} gr_AR={r['mean_grain_ar_final']:.3f} wall={r['elapsed_s']:.1f}s", flush=True)
    return arm_id, r


def main(argv=None):
    p = argparse.ArgumentParser(description="2D Coating MPM Stage 2: 7-SE Cluster S vs F Pinch-Shear")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("CHECK_ONLY", help="Verify 7 pinned sources and cluster packing (0 MPM steps)")
    ra = sub.add_parser("RUN_ALL", help="Run all 4 preregistered cluster arms in parallel")
    ra.add_argument("--out", required=True, type=Path)
    ra.add_argument("--workers", type=int, default=4)
    args = p.parse_args(argv)

    eng = load_engine(REPO)
    if args.cmd == "CHECK_ONLY":
        c7 = build_7disk_se_cluster(np.array([0.50, 0.22]), 0.18, 0.03, 200)
        print(json.dumps(dict(
            label=LABEL, pinned_sources_ok=True, n_pinned_sources=len(eng.source_record()),
            n_se_disks=len(c7), mpm_steps=0,
        ), indent=2))
        return 0
    if args.cmd == "RUN_ALL":
        t0 = time.monotonic()
        args.out.mkdir(parents=True, exist_ok=True)
        specs = [
            ("CLUST7_S_NORM_MU05",  "S", 0.40, 0.00, 0.5, 12, str(args.out)),
            ("CLUST7_S_SHEAR_MU05", "S", 0.40, 1.20, 0.5, 12, str(args.out)),
            ("CLUST7_F_NORM_MU05",  "F", 0.40, 0.00, 0.5, 12, str(args.out)),
            ("CLUST7_F_SHEAR_MU05", "F", 0.40, 1.20, 0.5, 12, str(args.out)),
        ]
        results = {}
        with concurrent.futures.ProcessPoolExecutor(max_workers=int(args.workers)) as ex:
            for k, r in ex.map(_run_spec, specs):
                results[k] = r
        summary = dict(
            label=LABEL, physics_result=False, stage3_go=False, three_dimensional_go=False,
            registration="coating_mpm_cluster_20261202", n_arms=len(results),
            wall_s=round(time.monotonic() - t0, 2), arms=results,
        )
        driver.write_json(args.out / "cluster_summary.json", summary)
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
