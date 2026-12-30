"""Attack B: Live Taichi 1.7.3 adversarial tests on scripts/suyoung_3d_shear_dev.py (B1 & B2).

Tests:
  B1-1:  Per-grain Coulomb bound (|t_i| <= mu * j_i) & simultaneous pair+wall solve in WallNodes
  B1-2:  High mass-ratio AM(M)-SE(m) on rough floor (inherits PGS stall from NodeSystem!)
  B1-3:  WallNodes.book_walls slipping_floor false-1.0 bug when mu_floor=0 and mu_lid>0 + 1-body floor+lid check
  B1-4:  Work ledger closure (w_lid + w_side + w_body = dE + d_plastic + d_friction + d_slip + d_stop + d_damping + d_rub + rem)
         in live ShearEngine (using sim.run()!) across keep='height', keep='load', asym mu, and 2-body AM-on-SE shear
  B1-5:  (a) Global damping shutoff side effect (damping=0 whenever rough & any(side), even on vertical servo or mu_lid=0!)
         (b) ShearSchedule keep='load' strain discrepancy (way/h_final vs integral ds/h(t))
  B2:    Analytical quadratic B-spline boundary-flux cap (continuum N2 & discrete APIC) AND live ShearEngine verification
         across lid sub-cell offsets off = +0.25, 0.0, -0.25, -0.45 at TWO grid resolutions (6c & 12c), plus Stage-5 300 MPa test!
"""
import math
import os
import sys
from pathlib import Path

os.environ["TI_SKIP_VERSION_CHECK"] = "ON"

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

import numpy as np  # noqa: E402

import suyoung_3d_engine_v2 as eng  # noqa: E402
import suyoung_3d_shear_dev as sh  # noqa: E402

eng.start(arch="cpu", threads=1)


def test_b1_wallnodes():
    print("=== B1-1: Per-grain load*mu bound & simultaneous pair+wall solve in WallNodes ===")
    wn = sh.WallNodes(cap_nodes=4, cap_bodies=16, cap_pairs=16, max_sweeps=200, tol=1e-6, mu_floor=0.5, mu_lid=0.5)
    wn.side[None] = (0.0, 0.0)
    nd = dict(
        m=[1.0, 10.0],
        v=[[5.0, 0.0, -0.2], [0.0, 0.0, -2.0]],
        n=[[1.0, 0.0, 0.0]],
        mu=[0.5],
        allow=[0.0],
        floor=[0.0, 0.0],
    )
    wn.put([nd], heaviest_first=True)
    wn.solve(0.0)
    res = wn.get()[0]
    for i in range(2):
        jf = float(res["floor"][i])
        tf = float(np.linalg.norm(res["rub_floor"][i]))
        print(
            f"  grain {i}: m={nd['m'][i]:4.1f}, j_floor={jf:.6f}, |t_floor|={tf:.6f}, "
            f"bound(mu*j)={0.5*jf:.6f}, viol={max(0.0, tf - 0.5*jf):.2e}, v_after={np.round(res['v'][i], 5)}"
        )
    rel_x = float(res["v"][0, 0] - res["v"][1, 0])
    print(f"  pair (0,1): lam={res['lam'][0]:.6f}, rel_n={rel_x:+.3e}, sweeps={res['sweeps']}, solved={res['solved']}")

    print("\n=== B1-2: High mass-ratio AM(M) pushing SE(m) on rough floor (mu_floor=0.5, mu_pair=0.5) ===")
    print("Analytical: AM (+2, 0, -1), SE (0, 0, -1) on floor -> SE pinned (v=0), lam_p=M, j_flr=M+m, v_AM_x=+1.500")
    for ratio in (1.0, 10.0, 100.0, 1000.0, 10000.0):
        wn2 = sh.WallNodes(cap_nodes=4, cap_bodies=16, cap_pairs=16, max_sweeps=200, tol=1e-6, mu_floor=0.5, mu_lid=0.5)
        wn2.side[None] = (0.0, 0.0)
        nd2 = dict(
            m=[1.0, ratio],
            v=[[0.0, 0.0, -1.0], [2.0, 0.0, -1.0]],
            n=[[0.0, 0.0, 1.0]],
            mu=[0.5],
            allow=[0.0],
            floor=[0.0, 100.0],
        )
        wn2.put([nd2], heaviest_first=True)
        wn2.solve(0.0)
        r2 = wn2.get()[0]
        pen = float(r2["v"][0, 2] - r2["v"][1, 2])
        tf0 = float(np.linalg.norm(r2["rub_floor"][0]))
        jf0 = float(r2["floor"][0])
        print(
            f"  M/m={ratio:6.0f}: sw={r2['sweeps']:3d} solved={str(r2['solved']):5s} "
            f"lam_p/M={r2['lam'][0]/ratio:.5f} j_flr/(M+m)={jf0/(ratio+1):.5f} "
            f"|t_flr|/(0.5*j_flr)={tf0/max(0.5*jf0,1e-30):.5f} pen_z={pen:+.3e} v_AM_x={r2['v'][1,0]:+.5f}"
        )

    print("\n=== B1-3: slipping_floor bug (mu_floor=0, mu_lid=0.5) & 1-body floor+lid patch check ===")
    wn3 = sh.WallNodes(cap_nodes=4, cap_bodies=16, cap_pairs=16, max_sweeps=200, tol=1e-6, mu_floor=0.0, mu_lid=0.5)
    wn3.side[None] = (1.0, 0.0)
    nd3 = dict(m=[1.0], v=[[0.5, 0.0, -1.0]], n=[], mu=[], allow=[], floor=[0.0])
    wn3.put([nd3], heaviest_first=True)
    wn3.solve(0.0)
    s_flr = float(wn3.s_floor[None])
    s_flr_slip = float(wn3.s_floor_slips[None])
    print(
        f"  mu_floor=0.0, mu_lid=0.5: s_floor={s_flr:.6f}, s_floor_slips={s_flr_slip:.6f} -> "
        f"slipping_floor={s_flr_slip/max(s_flr,1e-30):.4f} (BUG: 1.0000 for frictionless floor with |t|=0!)"
    )

    wn4 = sh.WallNodes(cap_nodes=4, cap_bodies=16, cap_pairs=16, max_sweeps=200, tol=1e-6, mu_floor=0.5, mu_lid=0.5)
    wn4.side[None] = (1.0, 0.0)
    nd4 = dict(m=[1.0], v=[[0.0, 0.0, 0.0]], n=[], mu=[], allow=[], floor=[0.0], lid=(1.0, [0.0]))
    wn4.put([nd4], heaviest_first=True)
    wn4.solve(-1.0)
    r4 = wn4.get()[0]
    print(f"  1-body floor+lid rough=True: sw={r4['sweeps']} solved={r4['solved']} v={np.round(r4['v'][0], 6)} floor={r4['floor'][0]:.4f} lid={r4['lid'][0]:.4f}")


def test_b1_energy_and_schedule():
    print("\n=== B1-4: Work ledger closure in REAL ShearEngine (sim.run(), book_stops=True, transfer='double') ===")
    mat_se = eng.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    mat_am = eng.material_am()
    c_p, _ = eng.wave_speeds(mat_se)

    for label, keep_mode, mu_flr, mu_lid, damp in [
        ("plastic_SE_d0_height", "height", 0.5, 0.5, 0.0),
        ("plastic_SE_d005_height", "height", 0.5, 0.5, 0.05),
        ("plastic_SE_d0_load", "load", 0.5, 0.5, 0.0),
        ("asym_mu_floor0_lid05", "height", 0.0, 0.5, 0.0),
    ]:
        bodies = [eng.Box(lo_um=(0.0, 0.0, 0.0), hi_um=(1.0, 1.0, 1.0), material=0)]
        bed = eng.bed_from_bodies(bodies, materials=(mat_se,), friction=np.array([[0.5]]), box_um=(1.0, 1.0, 1.2), cells_per_um=6, lid_um=1.0)
        sim = sh.ShearEngine(
            bed, contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap",
            mu_floor=mu_flr, mu_lid=mu_lid, transfer="double", damping=damp, book_stops=True,
        )
        v_wall = 0.005 * c_p
        sim.run(150, -v_wall)
        sim.run(100, 0.0)
        fr_pre = sim.frame()
        w_pre = fr_pre["w_lid"] + fr_pre["w_side"] + fr_pre["w_body"]
        d_damp_before = fr_pre["d_damping"]
        # Now shear sideways using sim.run()!
        v_side = 0.003 * c_p
        sim.side_v = (v_side, 0.0)
        if keep_mode == "load":
            p_now = fr_pre["p_lid_gpa"]
            for _ in range(12):
                vl = eng.old.compute_two_stage_servo_velocity(p_now, 0.30, 0.25 * v_wall, 0.5)
                sim.run(25, vl)
                fr_tmp = sim.frame()
                p_now = fr_tmp["p_lid_gpa"]
            fr = fr_tmp
        else:
            sim.run(300, 0.0)
            fr = sim.frame()
        w_tot = fr["w_lid"] + fr["w_side"] + fr["w_body"]
        dw = w_tot - w_pre
        drem = fr["remainder"] - fr_pre["remainder"]
        de = (fr["e_kinetic"] + fr["e_elastic"]) - sim.e_start
        diss = fr["d_plastic"] + fr["d_friction"] + fr["d_slip"] + fr["d_stop"] + fr["d_damping"] + fr["d_rub"]
        rem_indep = w_tot - de - diss
        rem_pct = fr["remainder"] / max(abs(w_tot), 1e-30) * 100.0
        d_damp_delta = fr["d_damping"] - d_damp_before
        print(
            f"  {label:24s}: w_lid={fr['w_lid']:.4e} w_side={fr['w_side']:.4e} d_plast={fr['d_plastic']:.4e} "
            f"d_damp={fr['d_damping']:.3e} rem_pre={fr_pre['remainder']/max(abs(w_pre),1e-30)*100:+.2f}% "
            f"rem_tot={rem_pct:+.2f}% d_rem/dW={drem/max(abs(dw),1e-30)*100:+.2f}% indep_diff={abs(rem_indep-fr['remainder']):.1e}"
        )
        print(
            f"     p_lid={fr['p_lid_gpa']*1e3:.1f} MPa, shear_lid_x={fr['shear_lid_gpa'][0]*1e3:.1f} MPa, "
            f"shear_flr_x={fr['shear_floor_gpa'][0]*1e3:.1f} MPa, slip_lid={fr['slipping_lid']:.3f}, "
            f"slip_flr={fr['slipping_floor']:.3f}, d_damp_during_shear={d_damp_delta:.2e}"
        )

    # 2-body AM sphere on SE layer under rough plates
    bodies2 = [
        eng.Box(lo_um=(0.0, 0.0, 0.0), hi_um=(2.0, 2.0, 0.75), material=1),
        eng.Sphere(centre_um=(1.0, 1.0, 1.25), radius_um=0.50, material=0),
    ]
    bed2 = eng.bed_from_bodies(bodies2, materials=(mat_am, mat_se), friction=np.array([[0.5, 0.5], [0.5, 0.5]]), box_um=(2.0, 2.0, 2.0), cells_per_um=6, lid_um=1.76)
    sim2 = sh.ShearEngine(
        bed2, contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap",
        mu_floor=0.5, mu_lid=0.5, transfer="double", damping=0.05, book_stops=True,
    )
    sim2.run(150, -0.01 * c_p)
    sim2.frame()
    sim2.side_v = (0.004 * c_p, 0.0)
    sim2.run(250, 0.0)
    fr2 = sim2.frame()
    w2 = fr2["w_lid"] + fr2["w_side"] + fr2["w_body"]
    print(
        f"  {'2body_AM_on_SE_shear':24s}: w_lid={fr2['w_lid']:.4e} w_side={fr2['w_side']:.4e} d_plast={fr2['d_plastic']:.4e} "
        f"d_fric={fr2['d_friction']:.4e} d_rub={fr2['d_rub']:.4e} rem={fr2['remainder']:+.3e} ({fr2['remainder']/max(abs(w2),1e-30)*100:+.3f}%)"
    )

    print("\n=== B1-5: Damping shutoff side effect & ShearSchedule keep='load' height-drop strain ===")
    # Show damping=0 during pure vertical compression when side_v=(1e-12, 0) & mu_lid=0, mu_floor=0.5!
    bodies_d = [eng.Box(lo_um=(0.0, 0.0, 0.0), hi_um=(1.0, 1.0, 1.0), material=0)]
    bed_d = eng.bed_from_bodies(bodies_d, materials=(mat_se,), friction=np.array([[0.5]]), box_um=(1.0, 1.0, 1.2), cells_per_um=6, lid_um=1.0)
    sim_d = sh.ShearEngine(
        bed_d, contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap",
        mu_floor=0.5, mu_lid=0.0, transfer="double", damping=0.05, book_stops=True,
    )
    sim_d.side_v = (1e-9 * c_p, 0.0)  # tiny non-zero side_v with frictionless lid!
    sim_d.run(100, -0.005 * c_p)
    fr_d = sim_d.frame()
    print(f"  mu_lid=0.0, mu_floor=0.5, side_v=(1e-9*c_p, 0) during vertical press: d_damping={fr_d['d_damping']:.3e} (SHUT OFF globally!)")

    class DummySim:
        side_program = sh.SideProgram(after=1.0, after_speed=1.0, keep="load")
        side_v = (0.0, 0.0)

    dummy = DummySim()
    sched = sh.ShearSchedule(
        dummy, target_gpa=0.3, v_wall=1.0, dt=0.001, z_lid0=1.0, z_floor=0.0, dx=0.05,
        solid_volume=0.5, box_area=1.0, hold_steps=100, max_unload_steps=100,
        detach_confirm_steps=20, detach_rest_steps=20, substeps=20,
    )
    sched.s["phase"] = "hold"
    sched.s["z"] = 0.80
    sched.s["p_last"] = 0.30
    int_dgamma = 0.0
    z_cur = 0.80
    while sched.shearing:
        n, _ = sched.plan()
        ds = n * 0.001 * 1.0
        z_next = max(0.64, z_cur - 0.25 * ds)
        int_dgamma += ds / (0.5 * (z_cur + z_next))
        z_cur = z_next
        sched.update(z_cur, 0.30, 0.30)
    rep = sched.report()
    print(
        f"  keep='load' height 0.80 -> {z_cur:.3f}: target after=1.000, way={sched.s['way']:.4f}, "
        f"reported shear_after (way/h_final)={rep['shear_after']:.4f}, true int(ds/h(t))={int_dgamma:.4f} "
        f"(diff={(rep['shear_after']-int_dgamma)/int_dgamma*100:+.2f}%)"
    )


def bspline_wall_cap_analytical(off: float) -> float:
    """Continuum quadratic B-spline boundary-flux fraction sum_{k >= k_w} N2(off - k) for lid at k_w + off (off in (-0.5, 0.5])."""
    def N2(s: float) -> float:
        a = abs(s)
        if a < 0.5:
            return 0.75 - a * a
        if a < 1.5:
            return 0.5 * (1.5 - a) ** 2
        return 0.0

    return sum(N2(off - k) for k in range(0, 4))


def apic_discrete_cap(off: float, ppc_1d: int = 2) -> float:
    """Discrete 1D APIC stress-transfer fraction onto held nodes k >= 0 when particles fill (-inf, off] at spacing 1/ppc_1d."""
    def N2(s: float) -> float:
        a = abs(s)
        if a < 0.5:
            return 0.75 - a * a
        if a < 1.5:
            return 0.5 * (1.5 - a) ** 2
        return 0.0

    dz = 1.0 / ppc_1d
    # Particles at z_p = off - (m + 0.5)*dz for m = 0..10
    total = 0.0
    for m in range(12):
        zp = off - (m + 0.5) * dz
        for k in (0, 1, 2):
            d = k - zp
            total += dz * 4.0 * d * N2(d)
    return total


def test_b2_last_cell():
    print("\n=== B2: Analytical B-spline & APIC flux cap vs live ShearEngine last-cell shear limit ===")
    print(f"{'off':>6s} {'cont_N2':>9s} {'APIC_2ppc':>10s} {'cont_top_pt':>12s}")
    for off in (0.45, 0.25, 0.0, -0.25, -0.45):
        print(f"{off:+6.2f} {bspline_wall_cap_analytical(off):9.4f} {apic_discrete_cap(off, 2):10.4f} {bspline_wall_cap_analytical(off - 0.25):12.4f}")

    mat = eng.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    tau_y = mat.sigma_y_gpa / math.sqrt(3.0)
    c_p, _ = eng.wave_speeds(mat)

    print(f"\nLive ShearEngine verification (SE sy=0.426 -> tau_y={tau_y:.5f} GPa, mu=2.0 -> sticking walls, 6c vs 12c):")
    print(f"{'cells':>5s} {'off':>6s} {'lid_cell':>9s} {'p_lid_GPa':>9s} {'tau_lid/ty':>10s} {'tau_flr/ty':>10s} {'slip_lid':>8s} {'slip_flr':>8s}")
    for cells, box_xy in ((6, 1.0), (12, 0.5)):
        dx_um = 1.0 / cells
        # Use 6-cell tall block at 6c (1.0 um) and 12-cell tall block at 12c (1.0 um)
        n_tall = cells
        for off in (0.25, 0.0, -0.25, -0.45):
            h_tgt_um = (n_tall + off) * dx_um
            h_init_um = h_tgt_um + 0.30 * dx_um
            bodies = [eng.Box(lo_um=(0.0, 0.0, 0.0), hi_um=(box_xy, box_xy, h_init_um), material=0)]
            bed = eng.bed_from_bodies(
                bodies, materials=(mat,), friction=np.array([[0.5]]),
                box_um=(box_xy, box_xy, h_init_um + 0.3), cells_per_um=cells, lid_um=h_init_um,
            )
            sim = sh.ShearEngine(
                bed, contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap",
                mu_floor=2.0, mu_lid=2.0, transfer="double", damping=0.05,
            )
            v_w = 0.006 * c_p
            z_tgt = bed.z_floor + h_tgt_um / bed.lx_um
            while sim.z_lid > z_tgt:
                n_st = max(1, min(30, int(math.ceil((sim.z_lid - z_tgt) / (v_w * sim.dt)))))
                sim.run(n_st, -v_w, move=lambda z, v: max(z_tgt, z + v * sim.dt))
            sim.run(100, 0.0)
            sim.frame()
            v_s = 0.004 * c_p
            sim.side_v = (v_s, 0.0)
            n_shear = int(round(0.08 * (h_tgt_um / bed.lx_um) / (v_s * sim.dt)))
            sim.run(n_shear, 0.0)
            sim.frame()
            sim.run(60, 0.0)
            fr = sim.frame()
            lid_c = (sim.z_lid - bed.z_floor) * sim.inv_dx
            print(
                f"{cells:5d} {off:+6.2f} {lid_c:9.3f} {fr['p_lid_gpa']:9.4f} "
                f"{fr['shear_lid_gpa'][0]/tau_y:10.4f} {-fr['shear_floor_gpa'][0]/tau_y:10.4f} "
                f"{fr['slipping_lid']:8.4f} {fr['slipping_floor']:8.4f}"
            )

    print("\nStage-5 operating regime check: p ~ 300 MPa (SE tau_y = 246 MPa), mu_lid = 0.5 vs 1.0 at off = -0.45:")
    cells, box_xy, off = 6, 1.0, -0.45
    dx_um = 1.0 / cells
    h_tgt_um = (cells + off) * dx_um
    h_init_um = h_tgt_um + 0.011  # ~1.2% vertical strain -> ~300 MPa
    for mu_w in (0.5, 1.0):
        bodies = [eng.Box(lo_um=(0.0, 0.0, 0.0), hi_um=(box_xy, box_xy, h_init_um), material=0)]
        bed = eng.bed_from_bodies(
            bodies, materials=(mat,), friction=np.array([[0.5]]),
            box_um=(box_xy, box_xy, h_init_um + 0.3), cells_per_um=cells, lid_um=h_init_um,
        )
        sim = sh.ShearEngine(
            bed, contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap",
            mu_floor=mu_w, mu_lid=mu_w, transfer="double", damping=0.05,
        )
        v_w = 0.005 * c_p
        z_tgt = bed.z_floor + h_tgt_um / bed.lx_um
        while sim.z_lid > z_tgt:
            n_st = max(1, min(20, int(math.ceil((sim.z_lid - z_tgt) / (v_w * sim.dt)))))
            sim.run(n_st, -v_w, move=lambda z, v: max(z_tgt, z + v * sim.dt))
        sim.run(120, 0.0)
        sim.frame()
        v_s = 0.004 * c_p
        sim.side_v = (v_s, 0.0)
        n_shear = int(round(0.08 * (h_tgt_um / bed.lx_um) / (v_s * sim.dt)))
        sim.run(n_shear, 0.0)
        sim.frame()
        sim.run(60, 0.0)
        fr = sim.frame()
        print(
            f"  mu_wall={mu_w:.1f} off=-0.45: p_lid={fr['p_lid_gpa']*1e3:6.1f} MPa | "
            f"mu*p={mu_w*fr['p_lid_gpa']*1e3:6.1f} MPa vs tau_y=246.0 MPa | "
            f"tau_lid={fr['shear_lid_gpa'][0]*1e3:6.1f} MPa (tau_lid/tau_y={fr['shear_lid_gpa'][0]/tau_y:.3f}) | "
            f"slip_lid={fr['slipping_lid']:.3f} bed_shear={fr['bed_shear'][0]:.4f}"
        )


if __name__ == "__main__":
    test_b1_wallnodes()
    test_b1_energy_and_schedule()
    test_b2_last_cell()
