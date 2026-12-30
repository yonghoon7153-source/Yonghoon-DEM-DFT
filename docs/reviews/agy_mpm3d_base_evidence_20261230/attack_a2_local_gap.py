"""Attack A2: Live Taichi 1.7.3 tests of local_gap (EDGE_LEAD=0.235, TIP_LEAD=0.35) bias.

Tests:
  A2-1:  Two axis-aligned flat boxes (curvature=0, slope=0) approaching: contact onset & 10 MPa stress onset vs true gap = 0
  A2-2:  Two 45-degree tilted flat slabs with ALL faces marked: separate interior (true parallel planes, s=0) vs edge/corner bias
  A2-2b: Tilted flat slab vs horizontal flat slab (30-deg & 45-deg wedge, curvature=0 on both): measures EDGE_LEAD * s bias
  A2-3:  Flattened plastic SE spheres (8c and 12c):
         (a) Steady & incremental compression load bias of frozen b_tip = 0.35*dx/R_0 vs updated b_tip = 0 (with e.run()!)
         (b) Unload + re-approach gap onset on already-flattened pancake spheres (frozen b_tip vs b_tip = 0)
  A2-4:  Unmarked pairs (p_wa==0 -> p_allow=0 fallback): phantom early contact across open +0.77-cell gap
"""
from dataclasses import replace
import math
import os
import sys
from pathlib import Path

os.environ["TI_SKIP_VERSION_CHECK"] = "ON"

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

import numpy as np  # noqa: E402

import suyoung_3d_engine_v2 as eng  # noqa: E402

eng.start(arch="cpu", threads=1)


def test_flat_boxes():
    print("=== A2-1: Two axis-aligned flat boxes (curvature=0, slope=0) approaching ===")
    mats = (eng.material_se(sigma_y_gpa=10.0),)
    fric = np.array([[0.0]])
    for rule in ("local_gap", "none"):
        bodies = [
            eng.Box(lo_um=(0.0, 0.0, 0.0), hi_um=(1.0, 1.0, 1.0), material=0),
            eng.Box(lo_um=(0.0, 0.0, 1.25), hi_um=(1.0, 1.0, 2.25), material=0),
        ]
        bed = eng.bed_from_bodies(bodies, materials=mats, friction=fric, box_um=(1.0, 1.0, 2.5), cells_per_um=8, lid_um=2.25)
        e = eng.Engine(bed, contact_rule="simultaneous", touch_rule=rule, wall_touch_rule="local_gap", transfer="double", damping=0.02)
        c_p, _ = eng.wave_speeds(mats[0])
        v_lid = 0.02 * c_p
        first_touch_gap_cells = None
        first_stress_gap_cells = None
        for _ in range(900):
            e.run(1, -v_lid, move=lambda z, v: max(bed.z_floor + 3 * bed.dx, z + v * e.dt))
            mx = e._um(e.mx.to_numpy())
            mb = e.bed.mbody
            z0_max = float(mx[mb == 0, 2].max())
            z1_min = float(mx[mb == 1, 2].min())
            true_gap_cells = (z1_min - z0_max) * 8.0
            p_lam_sum = float(e.ns.p_lam.to_numpy()[:int(e.ns.n_p[None])].sum()) if int(e.ns.n_p[None]) > 0 else 0.0
            if first_touch_gap_cells is None and p_lam_sum > 1e-12:
                first_touch_gap_cells = true_gap_cells
            p_flr_step = float(e.ns.s_floor[None]) / (e.dt * e.ly)
            if first_stress_gap_cells is None and p_flr_step > 0.01:
                first_stress_gap_cells = true_gap_cells
                break
        fmt = lambda x: "None" if x is None else f"{x:+.4f}"
        print(
            f"  touch_rule={rule:10s}: first_impulse_at_true_gap = {fmt(first_touch_gap_cells)} cells | "
            f"10MPa_transmitted_at_true_gap = {fmt(first_stress_gap_cells)} cells"
        )


def make_closed_slab(ctr, n_vec, t_vec, u_lo, u_hi, t_half, ly, cells, marker_spacing_cells: float = 0.70):
    ds = 0.5 / cells
    us = np.arange(u_lo, u_hi, ds) + 0.5 * ds
    ts = np.arange(-t_half, t_half, ds) + 0.5 * ds
    ys = np.arange(0.0, ly, ds) + 0.5 * ds
    U, Y, T = np.meshgrid(us, ys, ts, indexing="ij")
    pts = ctr + U.ravel()[:, None] * n_vec + T.ravel()[:, None] * t_vec
    pts[:, 1] = Y.ravel()

    # Put surface markers on ALL 4 non-periodic faces (u=u_lo, u=u_hi, t=-t_half, t=+t_half)
    sm = marker_spacing_cells / cells
    ts_m = np.arange(-t_half, t_half, sm) + 0.5 * sm
    us_m = np.arange(u_lo, u_hi, sm) + 0.5 * sm
    ys_m = np.arange(0.0, ly, sm) + 0.5 * sm
    m_list = []
    for u_s in (u_lo, u_hi):
        Ym, Tm = np.meshgrid(ys_m, ts_m, indexing="ij")
        mp = ctr + u_s * n_vec + Tm.ravel()[:, None] * t_vec
        mp[:, 1] = Ym.ravel()
        m_list.append(mp)
    for t_s in (-t_half, t_half):
        Ym, Um = np.meshgrid(ys_m, us_m, indexing="ij")
        mp = ctr + Um.ravel()[:, None] * n_vec + t_s * t_vec
        mp[:, 1] = Ym.ravel()
        m_list.append(mp)
    mpts = np.vstack(m_list)
    vol = (u_hi - u_lo) * (2.0 * t_half) * ly
    area = 2.0 * ((2.0 * t_half) + (u_hi - u_lo)) * ly
    return pts, mpts, vol, area


def test_tilted_planes():
    print("\n=== A2-2: Two 45-degree tilted flat slabs (all 4 faces marked) — interior vs edge bias ===")
    lx, ly, lz = 4.0, 1.0, 4.0
    cells = 8
    nx, ny, nz = int(lx * cells), int(ly * cells), int(lz * cells) + 12
    dx = 1.0 / nx
    k_floor = 4
    z_floor = k_floor * dx
    mats = (eng.material_se(sigma_y_gpa=10.0),)
    fric = np.array([[0.0]])
    n_vec = np.array([1.0, 0.0, 1.0]) / math.sqrt(2.0)
    t_vec = np.array([-1.0, 0.0, 1.0]) / math.sqrt(2.0)
    ctr = np.array([2.0, 0.5, 2.0])

    # Wide slabs (t in [-0.9, +0.9]) so center |t| < 0.35 is strictly interior (7+ cells from edges)
    c_p, _ = eng.wave_speeds(mats[0])
    v0 = 0.005 * c_p

    for rule, m_sp in (("local_gap", 0.70), ("local_gap", 0.25), ("none", 0.70)):
        pts_a, mpts_a, vol_a, area_a = make_closed_slab(ctr, n_vec, t_vec, -0.725, -0.125, 0.90, ly, cells, marker_spacing_cells=m_sp)
        pts_b, mpts_b, vol_b, area_b = make_closed_slab(ctr, n_vec, t_vec, +0.125, +0.725, 0.90, ly, cells, marker_spacing_cells=m_sp)
        x_all = np.vstack([pts_a, pts_b]) / lx + np.array([0.0, 0.0, z_floor])
        mx_all = np.vstack([mpts_a, mpts_b]) / lx + np.array([0.0, 0.0, z_floor])
        x_all[:, 0] %= 1.0
        x_all[:, 1] %= ly / lx
        mx_all[:, 0] %= 1.0
        mx_all[:, 1] %= ly / lx
        v_all = np.zeros((len(x_all), 3), dtype=np.float32)
        v_all[:len(pts_a)] = (+v0) * n_vec
        v_all[len(pts_a):] = (-v0) * n_vec
        bed = eng.Bed(
            lx_um=lx, ly_um=ly, nx=nx, ny=ny, nz=nz, k_floor=k_floor, z_lid0=z_floor + 3.8 / lx,
            materials=mats, friction=fric,
            x=x_all, v=v_all, C=np.zeros((len(x_all), 3, 3), dtype=np.float32),
            body=np.array([0] * len(pts_a) + [1] * len(pts_b), dtype=np.int32),
            body_material=np.array([0, 0], dtype=np.int32),
            body_pvol=np.array([vol_a / (lx ** 3) / len(pts_a), vol_b / (lx ** 3) / len(pts_b)], dtype=np.float64),
            body_accel=np.zeros((2, 3), dtype=np.float64),
            body_curvature=np.array([0.0, 0.0], dtype=np.float64),
            mx=mx_all,
            mbody=np.array([0] * len(mpts_a) + [1] * len(mpts_b), dtype=np.int32),
            marea=np.array([area_a / (lx ** 2) / len(mpts_a)] * len(mpts_a) + [area_b / (lx ** 2) / len(mpts_b)] * len(mpts_b), dtype=np.float64),
        )
        e = eng.Engine(bed, contact_rule="simultaneous", touch_rule=rule, wall_touch_rule="none", transfer="double", damping=0.0)
        first_any_gap = None
        first_int_gap = None
        first_int_ang = None
        first_int_lead = None
        first_unmk = 0
        for _ in range(1500):
            e.run(1, 0.0)
            mx_um = e._um(e.mx.to_numpy())
            d_a = mx_um[bed.mbody == 0] - ctr
            d_b = mx_um[bed.mbody == 1] - ctr
            ta, tb = d_a @ t_vec, d_b @ t_vec
            ua = float((d_a[np.abs(ta) < 0.35] @ n_vec).max())
            ub = float((d_b[np.abs(tb) < 0.35] @ n_vec).min())
            true_gap_cells = (ub - ua) * cells
            nq = int(e.ns.n_q[None])
            if nq > 0:
                qat = e.ns.q_at.to_numpy()[:nq]
                qp0 = e.ns.q_p0.to_numpy()[:nq]
                qnb = e.ns.q_nb.to_numpy()[:nq]
                lams = e.ns.p_lam.to_numpy()[:int(e.ns.n_p[None])]
                pns = e.ns.p_n.to_numpy()[:int(e.ns.n_p[None])]
                pleads = e.p_lead.to_numpy()[:int(e.ns.n_p[None])] if rule == "local_gap" else np.zeros(int(e.ns.n_p[None]))
                if first_any_gap is None and float(lams.sum()) > 1e-12:
                    first_any_gap = true_gap_cells
                int_lam = 0.0
                w_n = np.zeros(3)
                max_ld = 0.0
                for q in range(nq):
                    if qnb[q] >= 2:
                        at = int(qat[q])
                        ii = at // (ny * nz)
                        kk = at % nz
                        node_um = np.array([ii / cells, 0.5, (kk - k_floor) / cells])
                        t_node = float((node_um - ctr) @ t_vec)
                        if abs(t_node) < 0.35:
                            p = int(qp0[q])
                            if lams[p] > 1e-12:
                                int_lam += float(lams[p])
                                w_n += float(lams[p]) * pns[p]
                                max_ld = max(max_ld, float(pleads[p]))
                if first_int_gap is None and int_lam > 1e-12:
                    first_int_gap = true_gap_cells
                    w_n /= np.linalg.norm(w_n)
                    first_int_ang = math.degrees(math.acos(min(1.0, abs(float(np.dot(w_n, n_vec))))))
                    first_int_lead = max_ld
                    first_unmk = int(e.n_unmarked[None])
            if first_int_gap is not None and true_gap_cells < first_int_gap - 0.15:
                break
            if true_gap_cells < -0.5:
                break
        f = lambda x: "None" if x is None else f"{x:+.4f}"
        fa = lambda x: "None" if x is None else f"{x:.2f}"
        print(
            f"  45-deg parallel slabs ({rule:9s}, m={m_sp:.2f}c): interior_gap={f(first_int_gap)}c "
            f"(normal_err={fa(first_int_ang)} deg, lead={fa(first_int_lead)}c, unmarked={first_unmk}) | any_gap={f(first_any_gap)}c"
        )

    print("\n=== A2-2b: Flat tilted slab approaching horizontal flat box (30-deg & 45-deg wedge, curvature=0) ===")
    for deg in (30.0, 45.0):
        th = math.radians(deg)
        # Bottom body: horizontal flat box z in [0.4, 1.0], x in [0.5, 3.5]
        # Top body: flat slab tilted by `deg`, lowest corner starts at z = 1.25 (true gap = 0.25 um = 2.0 cells)
        n_b = np.array([-math.sin(th), 0.0, math.cos(th)])
        t_b = np.array([math.cos(th), 0.0, math.sin(th)])
        # Place bottom corner at (x=1.5, z=1.25): corner = ctr_b + (-t_half)*t_b + (-u_half)*n_b
        t_half = 0.50
        u_half = 0.25
        corner = np.array([1.5, 0.5, 1.25])
        ctr_b = corner + t_half * t_b + u_half * n_b
        pts_a, mpts_a, vol_a, area_a = make_closed_slab(
            np.array([2.0, 0.5, 0.70]), np.array([0.0, 0.0, 1.0]), np.array([1.0, 0.0, 0.0]),
            -0.30, +0.30, 1.30, ly, cells,
        )
        pts_b, mpts_b, vol_b, area_b = make_closed_slab(ctr_b, n_b, t_b, -u_half, +u_half, t_half, ly, cells)
        x_all = np.vstack([pts_a, pts_b]) / lx + np.array([0.0, 0.0, z_floor])
        mx_all = np.vstack([mpts_a, mpts_b]) / lx + np.array([0.0, 0.0, z_floor])
        v_all = np.zeros((len(x_all), 3), dtype=np.float32)
        v_all[len(pts_a):, 2] = -v0 * 2.0  # move tilted slab straight down onto horizontal flat box
        bed = eng.Bed(
            lx_um=lx, ly_um=ly, nx=nx, ny=ny, nz=nz, k_floor=k_floor, z_lid0=z_floor + 3.8 / lx,
            materials=mats, friction=fric,
            x=x_all, v=v_all, C=np.zeros((len(x_all), 3, 3), dtype=np.float32),
            body=np.array([0] * len(pts_a) + [1] * len(pts_b), dtype=np.int32),
            body_material=np.array([0, 0], dtype=np.int32),
            body_pvol=np.array([vol_a / (lx ** 3) / len(pts_a), vol_b / (lx ** 3) / len(pts_b)], dtype=np.float64),
            body_accel=np.zeros((2, 3), dtype=np.float64),
            body_curvature=np.array([0.0, 0.0], dtype=np.float64),
            mx=mx_all,
            mbody=np.array([0] * len(mpts_a) + [1] * len(mpts_b), dtype=np.int32),
            marea=np.array([area_a / (lx ** 2) / len(mpts_a)] * len(mpts_a) + [area_b / (lx ** 2) / len(mpts_b)] * len(mpts_b), dtype=np.float64),
        )
        e = eng.Engine(bed, contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="none", transfer="double", damping=0.0)
        first_gap = None
        lead_at_touch = None
        for _ in range(1500):
            e.run(1, 0.0)
            mx_um = e._um(e.mx.to_numpy())
            z_top_a = float(mx_um[bed.mbody == 0, 2].max())
            z_bot_b = float(mx_um[bed.mbody == 1, 2].min())
            true_gap_cells = (z_bot_b - z_top_a) * cells
            np_cnt = int(e.ns.n_p[None])
            if np_cnt > 0:
                lams = e.ns.p_lam.to_numpy()[:np_cnt]
                if float(lams.sum()) > 1e-12:
                    first_gap = true_gap_cells
                    lead_at_touch = float(e.p_lead.to_numpy()[:np_cnt][lams > 1e-12].max())
                    break
            if true_gap_cells < -0.5:
                break
        s_theory = 2.0 * math.sin(0.5 * th)
        print(
            f"  {deg:4.1f}-deg flat-on-flat wedge: first_impulse_at_true_gap={first_gap:+.4f} cells "
            f"(p_lead_at_touch={lead_at_touch:.4f} cells vs EDGE_LEAD*2*sin(th/2)={eng.EDGE_LEAD*s_theory:.4f} cells)"
        )


def test_flattened_sphere_stale_tip():
    print("\n=== A2-3: Flattened plastic SE spheres — frozen initial b_tip = 0.35*dx/R_0 bias ===")
    for cells in (8, 12):
        mats = (eng.material_se(sigma_y_gpa=0.426),)
        fric = np.array([[0.0]])
        bodies = [
            eng.Sphere(centre_um=(1.0, 1.0, 0.50), radius_um=0.5, material=0),
            eng.Sphere(centre_um=(1.0, 1.0, 1.50), radius_um=0.5, material=0),
        ]
        bed = eng.bed_from_bodies(bodies, materials=mats, friction=fric, box_um=(2.0, 2.0, 2.2), cells_per_um=cells, lid_um=2.00)
        e = eng.Engine(bed, contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double", damping=0.05)
        c_p, _ = eng.wave_speeds(mats[0])
        v_lid = 0.015 * c_p
        z_flat = bed.z_floor + 1.40 / bed.lx_um
        while e.z_lid > z_flat:
            n_st = max(1, min(30, int(math.ceil((e.z_lid - z_flat) / (v_lid * e.dt)))))
            e.run(n_st, -v_lid, move=lambda z, v: max(z_flat, z + v * e.dt))
        e.run(200, 0.0)
        e.frame()  # zero frame accumulators cleanly BEFORE saving state!
        st_flat = e.state()
        b_tip_val = float(e.b_tip.to_numpy()[0])

        # (a) Branch from identical flattened state (h=1.40 um) -> compress another 0.05 um to h=1.35 um & settle
        z_next = bed.z_floor + 1.35 / bed.lx_um
        e_frz = eng.Engine(bed, contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double", damping=0.05)
        e_upd = eng.Engine(bed, contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double", damping=0.05)
        e_frz.set_state(st_flat)
        e_upd.set_state(st_flat)
        e_upd.b_tip.fill(0.0)  # true zero curvature on flattened pancake facets

        for sim in (e_frz, e_upd):
            while sim.z_lid > z_next:
                n_st = max(1, min(20, int(math.ceil((sim.z_lid - z_next) / (v_lid * sim.dt)))))
                sim.run(n_st, -v_lid, move=lambda z, v: max(z_next, z + v * sim.dt))
            sim.frame()
            sim.run(250, 0.0)

        f_frz = e_frz.frame()
        r_frz = e_frz.readings()
        f_upd = e_upd.frame()
        r_upd = e_upd.readings()

        mx0 = e_frz._um(e_frz.mx.to_numpy())
        mb = e_frz.bed.mbody
        r_xy = np.hypot(mx0[:, 0] - 1.0, mx0[:, 1] - 1.0)
        z0_c = float(mx0[(mb == 0) & (r_xy < 0.25), 2].max())
        z1_c = float(mx0[(mb == 1) & (r_xy < 0.25), 2].min())
        c_gap_frz = (z1_c - z0_c) * cells

        mx1 = e_upd._um(e_upd.mx.to_numpy())
        r_xy1 = np.hypot(mx1[:, 0] - 1.0, mx1[:, 1] - 1.0)
        c_gap_upd = (float(mx1[(mb == 1) & (r_xy1 < 0.25), 2].min()) - float(mx1[(mb == 0) & (r_xy1 < 0.25), 2].max())) * cells

        # (b) Re-approach onset test on ALREADY-FLATTENED pancakes: separate sphere 1 up by +0.6*dx & give gentle downward velocity
        def reapproach_gap(zero_tip: bool) -> float:
            er = eng.Engine(bed, contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double", damping=0.0)
            er.set_state(st_flat)
            if zero_tip:
                er.b_tip.fill(0.0)
            x_np = er.x.to_numpy()
            mx_np = er.mx.to_numpy()
            v_np = np.zeros_like(er.v.to_numpy())
            C_np = np.zeros_like(er.C.to_numpy())
            shift = 0.6 * er.dx
            x_np[bed.body == 1, 2] += shift
            mx_np[bed.mbody == 1, 2] += shift
            v_np[bed.body == 1, 2] = -0.005 * c_p
            er.x.from_numpy(x_np)
            er.mx.from_numpy(mx_np)
            er.v.from_numpy(v_np)
            er.C.from_numpy(C_np)
            er.z_lid = er.z_lid + 1.5 * er.dx
            er._bounds()
            for _ in range(400):
                er.run(1, 0.0)
                mxu = er._um(er.mx.to_numpy())
                rxy = np.hypot(mxu[:, 0] - 1.0, mxu[:, 1] - 1.0)
                g_true = (float(mxu[(mb == 1) & (rxy < 0.25), 2].min()) - float(mxu[(mb == 0) & (rxy < 0.25), 2].max())) * cells
                np_c = int(er.ns.n_p[None])
                if np_c > 0 and float(er.ns.p_lam.to_numpy()[:np_c].sum()) > 1e-12:
                    return g_true
            return float("nan")

        g_on_frz = reapproach_gap(zero_tip=False)
        g_on_upd = reapproach_gap(zero_tip=True)
        rel_p_lid = (f_frz["p_lid_gpa"] - f_upd["p_lid_gpa"]) / max(f_upd["p_lid_gpa"], 1e-12) * 100.0
        rel_p_in = (r_frz["p_inside_gpa"] - r_upd["p_inside_gpa"]) / max(r_upd["p_inside_gpa"], 1e-12) * 100.0
        print(
            f"  cells={cells:2d}: b_tip={b_tip_val:.4f}c (pair 2*b_tip={2*b_tip_val:.4f}c) | "
            f"re-approach first-impulse true gap: frozen={g_on_frz:+.4f}c vs b_tip=0:{g_on_upd:+.4f}c (shift={g_on_frz-g_on_upd:+.4f}c)"
        )
        print(
            f"           at h=1.35 um: p_lid frozen={f_frz['p_lid_gpa']*1e3:.2f} vs b_tip=0:{f_upd['p_lid_gpa']*1e3:.2f} MPa ({rel_p_lid:+.2f}%) | "
            f"p_in frozen={r_frz['p_inside_gpa']*1e3:.2f} vs b_tip=0:{r_upd['p_inside_gpa']*1e3:.2f} MPa ({rel_p_in:+.2f}%) | "
            f"center_gap frz={c_gap_frz:+.3f}c vs upd={c_gap_upd:+.3f}c"
        )

    print("\n=== A2-4: Unmarked pairs (p_wa==0 -> p_allow=0) early-touch test ===")
    mats = (eng.material_se(sigma_y_gpa=10.0),)
    fric = np.array([[0.0]])
    bodies = [
        eng.Box(lo_um=(0.0, 0.0, 0.0), hi_um=(1.0, 1.0, 1.0), material=0),
        eng.Box(lo_um=(0.0, 0.0, 1.10), hi_um=(1.0, 1.0, 2.10), material=0),
    ]
    bed_ok = eng.bed_from_bodies(bodies, materials=mats, friction=fric, box_um=(1.0, 1.0, 2.3), cells_per_um=8, lid_um=2.10)
    mx_hole = bed_ok.mx.copy()
    hole_mask = (bed_ok.mbody == 1) & (mx_hole[:, 2] < bed_ok.z_floor + 1.5 / bed_ok.lx_um)
    mx_hole[hole_mask, 2] += 0.9 / bed_ok.lx_um
    bed_hole = replace(bed_ok, mx=mx_hole)
    c_p, _ = eng.wave_speeds(mats[0])
    v_lid = 0.01 * c_p
    for label, b_in in [("intact_markers", bed_ok), ("marker_hole(p_wb=0)", bed_hole)]:
        e = eng.Engine(b_in, contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double", damping=0.0)
        e.run(10, -v_lid)
        lam_sum = float(e.ns.p_lam.to_numpy()[:int(e.ns.n_p[None])].sum()) if int(e.ns.n_p[None]) > 0 else 0.0
        unmk = int(e.n_unmarked[None])
        print(f"  {label:20s} (true gap ~0.77 cells): unmarked={unmk:4d}, pair_impulse_sum={lam_sum:.4e}")


if __name__ == "__main__":
    test_flat_boxes()
    test_tilted_planes()
    test_flattened_sphere_stale_tip()
