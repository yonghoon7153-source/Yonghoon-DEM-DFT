#!/usr/bin/env python3
"""Independent Probe A: Re-verification of all 10 prior items (MPM3D-BASE-1230 -> MPM3D-SHEAR-1230).

Covers:
  - Prior agy attack_b_shear_dev.py re-run (with slipping_* -> at_limit_*)
  - All 10 items from rebuttal_mpm3d_shear_request_20261230.md section 2:
      MB30A-P101, MB30A-P102, MB30A-P204, MB30A-P207/MB30C-P301, MB30A-P208,
      MB30A-P209, MB30C-P101, MB30C-P204, MB30C-P205.
  - Specifically probes untouched-engine workarounds (MB30A-P204, MB30C-P101)
    and SideProgram post-shear damping / work-ledger behavior.
"""
import io
import math
import os
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

os.environ["TI_SKIP_VERSION_CHECK"] = "ON"
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

import numpy as np  # noqa: E402
import suyoung_3d_engine_v2 as E  # noqa: E402
import suyoung_3d_shear_dev as S  # noqa: E402

RULES = dict(contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap")


def section(title):
    print(f"\n{'=' * 78}\n{title}\n{'=' * 78}", flush=True)


def probe_prior_attack_b_rerun():
    """Re-run agy's prior attack_b_shear_dev.py checks on the repaired tool (slipping_* -> at_limit_*)."""
    section("A0. Re-run of prior agy attack_b_shear_dev.py (at_limit_* update)")
    E.start("cpu", threads=1)

    # 1. Node-level: mu_floor=0, mu_lid=0.5 (MB30A-P207 / MB30C-P301)
    wn3 = S.WallNodes(cap_nodes=4, cap_bodies=16, cap_pairs=16, max_sweeps=200, tol=1e-6, mu_floor=0.0, mu_lid=0.5)
    wn3.side[None] = (1.0, 0.0)
    wn3.put([dict(m=[1.0], v=[[0.5, 0.0, -1.0]], n=[], mu=[], allow=[], floor=[0.0])], heaviest_first=True)
    wn3.solve(0.0)
    print(
        f"[MB30A-P207/MB30C-P301] WallNodes mu_floor=0, mu_lid=0.5: "
        f"s_floor={float(wn3.s_floor[None]):.6f}, s_floor_at_limit={float(wn3.s_floor_at_limit[None]):.6f}"
    )

    # Check exact-limit with zero slip vs actual slip vs below-limit
    for label, vx, mu_f in [
        ("below_limit_stick", 0.4, 0.5),
        ("exact_boundary_zero_slip", 0.5, 0.5),
        ("over_limit_sliding", 0.8, 0.5),
    ]:
        wn = S.WallNodes(cap_nodes=4, cap_bodies=16, cap_pairs=16, max_sweeps=200, tol=1e-6, mu_floor=mu_f, mu_lid=0.0)
        wn.put([dict(m=[1.0], v=[[vx, 0.0, -1.0]], n=[], mu=[], allow=[], floor=[0.0])], heaviest_first=True)
        wn.solve(0.0)
        r = wn.get()[0]
        frac = float(wn.s_floor_at_limit[None]) / max(float(wn.s_floor[None]), 1e-30)
        print(
            f"  {label:26s}: v_after_x={r['v'][0,0]:.6f}, |t_f|={np.linalg.norm(r['rub_floor'][0]):.6f}, "
            f"mu*j={mu_f*r['floor'][0]:.6f}, at_limit_floor={frac:.4f}"
        )

    # 2. ShearEngine work ledger + vertical damping + at_limit_floor=None when mu_floor=0
    mat_se = E.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    mat_am = E.material_am()
    c_p, _ = E.wave_speeds(mat_se)

    for label, mu_flr, mu_lid, damp, upright in [
        ("plastic_SE_d0", 0.5, 0.5, 0.0, False),
        ("plastic_SE_d005_side", 0.5, 0.5, 0.05, False),
        ("plastic_SE_d005_upright", 0.5, 0.5, 0.05, True),
        ("asym_mu_floor0_lid05", 0.0, 0.5, 0.0, False),
    ]:
        E.start("cpu", threads=1)
        bed = E.bed_from_bodies(
            [E.Box((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), 0)],
            materials=(mat_se,), friction=np.array([[0.5]]),
            box_um=(1.0, 1.0, 1.2), cells_per_um=6, lid_um=1.0,
        )
        sim = S.ShearEngine(bed, mu_floor=mu_flr, mu_lid=mu_lid, transfer="double", damping=damp, book_stops=True, **RULES)
        sim.upright = upright
        v_wall = 0.005 * c_p
        sim.run(150, -v_wall)
        sim.run(100, 0.0)
        fr_pre = sim.frame()
        w_pre = fr_pre["w_lid"] + fr_pre["w_side"] + fr_pre["w_body"]
        d_damp_before = fr_pre["d_damping"]
        sim.side_v = (0.003 * c_p, 0.0)
        sim.run(300, 0.0)
        fr = sim.frame()
        w_tot = fr["w_lid"] + fr["w_side"] + fr["w_body"]
        dw = w_tot - w_pre
        drem = fr["remainder"] - fr_pre["remainder"]
        print(
            f"  {label:24s}: w_lid={fr['w_lid']:.4e} w_side={fr['w_side']:.4e} d_damp_delta={fr['d_damping']-d_damp_before:+.3e} "
            f"rem_pre={fr_pre['remainder']/max(abs(w_pre),1e-30)*100:+.2f}% "
            f"rem_tot={fr['remainder']/max(abs(w_tot),1e-30)*100:+.2f}% "
            f"drem/dW={drem/max(abs(dw),1e-30)*100:+.2f}% "
            f"at_limit_lid={fr['at_limit_lid']} at_limit_floor={fr['at_limit_floor']}"
        )

    # 3. MB30A-P208: prior counterexample (mu_lid=0, mu_floor=0.5, tiny side_v during vertical press)
    E.start("cpu", threads=1)
    bed_d = E.bed_from_bodies(
        [E.Box((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), 0)],
        materials=(mat_se,), friction=np.array([[0.5]]),
        box_um=(1.0, 1.0, 1.2), cells_per_um=6, lid_um=1.0,
    )
    sim_d = S.ShearEngine(bed_d, mu_floor=0.5, mu_lid=0.0, transfer="double", damping=0.05, book_stops=True, **RULES)
    sim_d.side_v = (1e-9 * c_p, 0.0)
    sim_d.run(100, -0.005 * c_p)
    fr_d = sim_d.frame()
    print(
        f"[MB30A-P208] mu_lid=0, mu_floor=0.5, tiny side_v during vertical press: "
        f"d_damping={fr_d['d_damping']:+.4e} (prior was 0.000e+00!)"
    )

    # 4. MB30A-P209: SideProgram post-shear hold damping book check vs PathProgram upright=True
    for mode, use_upright in [("PathProgram_upright=True", True), ("SideProgram_post_shear_upright=False", False)]:
        E.start("cpu", threads=1)
        bed_r = E.bed_from_bodies(
            [E.Box((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), 0)],
            materials=(mat_se,), friction=np.array([[0.5]]),
            box_um=(1.0, 1.0, 1.2), cells_per_um=6, lid_um=1.0,
        )
        sim_r = S.ShearEngine(bed_r, mu_floor=0.5, mu_lid=0.5, transfer="double", damping=0.0, book_stops=True, **RULES)
        sim_r.run(80, -0.003 * c_p)
        sim_r.damping = 0.01  # realistic per-step damping
        sim_r.upright = use_upright
        sim_r.run(100, 0.0)
        fr0 = sim_r.frame()
        sim_r.run(400, 0.0)
        fr1 = sim_r.frame()
        print(
            f"[MB30A-P209] Rest block 400 damped steps ({mode:36s}): "
            f"d_damp_delta={(fr1['d_damping']-fr0['d_damping']):+.3e}, "
            f"rem_delta={(fr1['remainder']-fr0['remainder']):+.3e} "
            f"({(fr1['remainder']-fr0['remainder'])/max(fr0['e_elastic'],1e-30)*100:+.3f}% of E_el)"
        )

    # 5. MB30A-P209: 2-body AM-on-SE at slow (0.001, 0.002) and fast (0.004) shear speeds with run_bed damping (settled first!)
    for mach_s in (0.001, 0.002, 0.004):
        E.start("cpu", threads=1)
        bodies2 = [
            E.Sphere((0.6, 0.75, 0.5), 0.50, 0),
            E.Sphere((1.85, 0.75, 0.5), 0.50, 1),
        ]
        bed2 = E.bed_from_bodies(bodies2, materials=(mat_am, mat_se), friction=np.full((2, 2), 0.5), box_um=(2.5, 1.5, 1.4), cells_per_um=6, lid_um=1.0)
        sim2 = S.ShearEngine(bed2, mu_floor=1.0, mu_lid=1.0, transfer="double", damping=0.0, book_stops=True, **RULES)
        v_p = 0.005 * c_p
        sim2.run(round(0.10 / bed2.lx_um / (v_p * sim2.dt)), -v_p)
        sim2.damping = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p, bed2.z_lid0 - bed2.z_floor, sim2.dt)
        sim2.upright = True
        sim2.run(200, 0.0)
        fr_b = sim2.frame()
        sim2.side_v = (mach_s * c_p, 0.0)
        while sim2.lid_shear[0] < 0.10:
            sim2.run(20, 0.0)
            fr_e = sim2.frame()
        dw = (fr_e["w_lid"] + fr_e["w_side"]) - (fr_b["w_lid"] + fr_b["w_side"])
        drem = fr_e["remainder"] - fr_b["remainder"]
        w_tot = fr_e["w_lid"] + fr_e["w_side"] + fr_e["w_body"]
        print(
            f"[MB30A-P209] 2-sphere AM+SE run_bed damp, v_side={mach_s:.3f}*c_p: "
            f"rem_pre/W={fr_b['remainder']/max(abs(fr_b['w_lid']),1e-30)*100:+.2f}%, "
            f"rem_tot/W={fr_e['remainder']/max(abs(w_tot),1e-30)*100:+.2f}%, "
            f"drem/dW_shear={drem/max(abs(dw),1e-30)*100:+.2f}%, w_side/W={fr_e['w_side']/max(abs(w_tot),1e-30)*100:.1f}%"
        )


def probe_p101_p204_plates():
    """Verify MB30A-P101 (300 MPa block without vs with plates) & MB30C-P204 (last-cell cap range 0.92-0.50)."""
    section("A1. MB30A-P101 (300 MPa shear with/without plates) & MB30C-P204 (last-cell range)")
    mat = E.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    tau_y = mat.sigma_y_gpa / math.sqrt(3.0)
    c_p, _ = E.wave_speeds(mat)

    print("1) Last-cell shear cap without plates (mu=2.0, sticking walls, off=+0.25.. -0.49):")
    for off in (0.25, 0.0, -0.25, -0.45, -0.49):
        E.start("cpu", threads=1)
        cells, dx_um = 6, 1.0 / 6.0
        h_tgt = (cells + off) * dx_um
        h_init = h_tgt + 0.30 * dx_um
        bed = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (1.0, 1.0, h_init), 0)], materials=(mat,), friction=np.array([[0.5]]), box_um=(1.0, 1.0, h_init + 0.3), cells_per_um=cells, lid_um=h_init)
        sim = S.ShearEngine(bed, mu_floor=2.0, mu_lid=2.0, transfer="double", damping=0.0, **RULES)
        v_w = 0.005 * c_p
        z_tgt = bed.z_floor + h_tgt / bed.lx_um
        while sim.z_lid > z_tgt:
            n_st = max(1, min(20, int(math.ceil((sim.z_lid - z_tgt) / (v_w * sim.dt)))))
            sim.run(n_st, -v_w, move=lambda z, v: max(z_tgt, z + v * sim.dt))
        sim.damping = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p, bed.z_lid0 - bed.z_floor, sim.dt)
        sim.upright = True
        sim.run(100, 0.0)
        sim.frame()
        sim.side_v = (0.0025 * c_p, 0.0)
        sim.run(120, 0.0)
        sim.frame()
        sim.run(60, 0.0)
        fr = sim.frame()
        print(f"  off={off:+5.2f}: tau_lid/tau_y={fr['shear_lid_gpa'][0]/tau_y:.4f}, tau_flr/tau_y={-fr['shear_floor_gpa'][0]/tau_y:.4f}, p_lid={fr['p_lid_gpa']:.3f} GPa")

    print("\n2) 300 MPa SE block (servo-held at 0.30 GPa, mu_wall=1.0, mu_plate=1.0): plate_cells=0 vs plate_cells=3 across off=-0.45, 0.0, +0.25:")
    for pc in (0, 3):
        for off in (-0.45, 0.0, 0.25):
            E.start("cpu", threads=1)
            cells, dx_um = 6, 1.0 / 6.0
            h_tgt = (cells + off) * dx_um
            mu_l, la_l = E.s3d.lame_3d(mat.e_gpa, mat.nu)
            M = la_l + 2.0 * mu_l
            eps_z = 0.30 / M
            h_init = h_tgt / (1.0 - eps_z)
            bed = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (1.0, 1.0, h_init), 0)], materials=(mat,), friction=np.array([[1.0]]), box_um=(1.0, 1.0, h_init + 0.3), cells_per_um=cells, lid_um=h_init)
            if pc:
                bed = S.with_plates(bed, pc, mu=1.0, lid_v=0.0)
            sim = S.ShearEngine(bed, mu_floor=1.0, mu_lid=1.0, transfer="double", damping=0.0, **RULES)
            v_w = 0.002 * c_p
            z_tgt = bed.z_floor + (h_tgt + 2 * pc * dx_um) / bed.lx_um
            while sim.z_lid > z_tgt:
                n_st = max(1, min(10, int(math.ceil((sim.z_lid - z_tgt) / (v_w * sim.dt)))))
                sim.run(n_st, -v_w, move=lambda z, v: max(z_tgt, z + v * sim.dt))
            sim.damping = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p, bed.z_lid0 - bed.z_floor, sim.dt)
            sim.upright = True
            load = 0.30
            for _ in range(15):
                sim.run(20, E.old.compute_two_stage_servo_velocity(load, 0.30, 0.002 * c_p, 0.5))
                load = sim.frame()["p_lid_gpa"]
            v_s = 0.002 * c_p
            sim.side_v = (v_s, 0.0)
            while sim.lid_shear[0] < 0.08:
                sim.run(20, E.old.compute_two_stage_servo_velocity(load, 0.30, 0.002 * c_p, 0.5))
                fr = sim.frame()
                load = fr["p_lid_gpa"]
            ratio = fr["bed_shear"][0] / max(fr["lid_shear"][0], 1e-30)
            print(
                f"  plate_cells={pc} off={off:+5.2f}: p_lid={fr['p_lid_gpa']:.4f} p_in={sim.readings()['p_inside_gpa']:.4f} GPa | "
                f"lid_sh={fr['lid_shear'][0]:.4f} bed_sh={fr['bed_shear'][0]:.4f} ratio={ratio:.4f} | "
                f"tau_lid/tau_y={fr['shear_lid_gpa'][0]/tau_y:.3f} at_limit_lid={fr['at_limit_lid']:.3f}"
            )


def probe_p102_p205_schedules():
    """Verify MB30A-P102 (ShearSchedule & PathSchedule shear integral) & MB30C-P205 (no extra step after shear ends)."""
    section("A2. MB30A-P102 (height-drop shear integral) & MB30C-P205 (post-shear height change)")

    class DummySim:
        side_program = S.SideProgram(after=1.0, after_speed=1.0, keep="load")
        side_v = (0.0, 0.0)
        frame_steps = 0

    dummy = DummySim()
    sched = S.ShearSchedule(
        dummy, target_gpa=0.3, v_wall=1.0, dt=0.001, z_lid0=1.0, z_floor=0.0, dx=0.05,
        solid_volume=0.5, box_area=1.0, hold_steps=100, max_unload_steps=100,
        detach_confirm_steps=20, detach_rest_steps=20, substeps=20,
    )
    sched.s["phase"] = "hold"
    sched.s["z"] = 0.80
    sched.s["p_last"] = 0.30
    int_dgamma, z_cur = 0.0, 0.80
    while sched.shearing:
        n, _ = sched.plan()
        ds = n * 0.001 * 1.0
        z_next = max(0.64, z_cur - 0.25 * ds)
        int_dgamma += ds / (0.5 * (z_cur + z_next))
        z_cur = z_next
        sched.update(z_cur, 0.30, 0.30)
    rep = sched.report()
    print(
        f"[MB30A-P102] ShearSchedule height 0.80 -> {z_cur:.3f}: target=1.000, "
        f"reported shear_after={rep['shear_after']:.6f}, true int(ds/h)={int_dgamma:.6f}, "
        f"rel_err={(rep['shear_after']-int_dgamma)/int_dgamma*100:+.4f}% (prior was +11.6%!)"
    )

    # MB30C-P205: after shearing finishes, now increase/decrease height during remaining hold -> must NOT re-trigger shearing!
    extra_steps = 0
    for z_test in (0.60, 0.70, 0.90, 0.55):
        n, v = sched.plan()
        sched.move(z_test, v)
        if any(dummy.side_v):
            extra_steps += 1
        sched.update(z_test, 0.30, 0.30)
    print(f"[MB30C-P205] ShearSchedule after sheared=True across varying z: sheared={sched.s['sheared']}, extra_sideways_frames={extra_steps}")

    # Same check on PathSchedule
    class DummyPathSim:
        side_program = S.PathProgram(a_gpa=0.1, a_steps=400, a_shear=0.20, b_shear=0.0, speed=1.0)
        side_v = (0.0, 0.0)
        upright = False
        stage = None
        frame_steps = 0

    psim = DummyPathSim()
    psch = S.PathSchedule(
        psim, a_steps=400, unit=1.0, fresh=True,
        target_gpa=0.3, v_wall=1.0, dt=0.001, z_lid0=1.0, z_floor=0.0, dx=0.05,
        solid_volume=0.5, box_area=1.0, hold_steps=200, max_unload_steps=100,
        detach_confirm_steps=20, detach_rest_steps=20, substeps=20,
    )
    psch.s["phase"] = "hold"
    psch.s["z"] = 0.80
    psch.s["p_last"] = 0.10
    z_cur, post_shear_side_steps = 0.80, 0
    while psch.s["phase"] == "hold" and len(psch.s["stages"]) == 0:
        n, v = psch.plan()
        was_sheared = psch.s["sheared"]
        psim.frame_steps = 0
        for st in range(n):
            psim.frame_steps = st
            psch.move(z_cur, v)
            if was_sheared and any(psim.side_v):
                post_shear_side_steps += 1
        # Simulate height fluctuating up and down after shear finishes
        z_cur = (0.85 if (psch.s["hold"] // 20) % 2 == 0 else 0.65) if was_sheared else max(0.64, z_cur - 0.005)
        psch.update(z_cur, 0.10, 0.10)
    st_a = psch.report()["stages"][0]
    print(
        f"[MB30C-P205] PathSchedule stage A: asked={st_a['asked']:.4f}, got={st_a['shear']:.6f}, "
        f"post_shear_side_steps_under_z_swing={post_shear_side_steps}"
    )


def quiet_run_bed(*a, **k):
    with redirect_stdout(io.StringIO()):
        return S.run_bed(*a, **k)


def probe_untouched_engine_workarounds():
    """Probe the two untouched engine items (MB30A-P204 and MB30C-P101) under Stage-5 conditions."""
    section("A3. Untouched engine workarounds: MB30A-P204 (damping & p_inside vs p_lid) & MB30C-P101 (half-cell jump)")
    mat_se = E.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    mat_am = E.material_am()
    c_p, _ = E.wave_speeds(mat_se)

    # MB30A-P204: On a compacting bed with plates + PathProgram (damp_hold=0.05),
    # compare p_lid_gpa (which the SERVO reads!) vs p_inside_gpa (which the receipt/analysis reads!)
    E.start("cpu", threads=1)
    bed = E.bed_from_packing(
        cells_per_d_se=4, seed=101, lx_um=3.8, ly_um=3.8, lz_um=3.0,
        d_am_um=1.8, n_am_target=3, mu_am_am=0.5, mu_am_se=0.5, mu_se_se=0.5,
        materials=(mat_am, mat_se),
    )
    print(f"Compact composite bed: n_am={bed.info['n_am']}, n_se={bed.info['n_se']}, por0={bed.info['porosity_start']:.4f}")
    with tempfile.TemporaryDirectory() as d:
        # Run two small arms: no shear vs shear at 0.1 GPa with damp_hold=0.05
        for tag, a_sh in [("no_shear", 0.0), ("shear_0p1", 0.1)]:
            E.start("cpu", threads=1)
            side = S.PathProgram(a_gpa=0.1, a_steps=3000, a_shear=a_sh, b_shear=0.0, speed=0.25, servo_mean_frames=20)
            rec = quiet_run_bed(
                bed, d, name=tag, target_gpa=0.3, platen_mach=0.02,
                hold_steps=400, damp_hold=0.05, slow_at=0.3, slow_factor=0.25, servo_kp=5.0,
                mu_floor=1.0, mu_lid=1.0, plate_cells=3, mu_plate=1.0, side=side,
                state_every_steps=0, engine_options=dict(RULES, transfer="double", list_fraction=1.0),
            )
            frames = rec["frames"]
            a_fr = [r for r in frames if (r.get("stage"), r["phase"]) == ("A", "hold")]
            b_fr = [r for r in frames if (r.get("stage"), r["phase"]) == ("B", "hold")]
            for st_name, sub in [("Stage A (0.1 GPa)", a_fr), ("Stage B (0.3 GPa)", b_fr)]:
                pl = np.array([r["p_lid_gpa"] for r in sub])
                pf = np.array([r["p_floor_gpa"] for r in sub])
                pi = np.array([r["p_inside_gpa"] for r in sub])
                gap_pct = (pi.mean() - pl.mean()) / max(pl.mean(), 1e-30) * 100.0
                gap_end = (pi[-10:].mean() - pl[-10:].mean()) / max(pl[-10:].mean(), 1e-30) * 100.0
                print(
                    f"[MB30A-P204] {tag:10s} {st_name}: "
                    f"mean p_lid={pl.mean():.4f}, p_floor={pf.mean():.4f}, p_inside={pi.mean():.4f} "
                    f"(p_in - p_lid = {gap_pct:+.2f}% mean, {gap_end:+.2f}% last-10)"
                )

    # MB30C-P101: Half-cell jump with plates under load control (PathProgram servo) vs height control
    print("\n[MB30C-P101] Flat 8-cell SE slab WITH plates (plate_cells=3) crossing half-cell boundary:")
    mu_l, la_l = E.s3d.lame_3d(mat_se.e_gpa, mat_se.nu)
    M_se = la_l + 2.0 * mu_l
    mu_p, la_p = E.s3d.lame_3d(mat_am.e_gpa, mat_am.nu)
    M_am = la_p + 2.0 * mu_p
    for label, h_init_cells in [("above_half_target", 8.60), ("below_half_target", 8.50)]:
        E.start("cpu", threads=1)
        cells, dx_um = 8, 1.0 / 8.0
        h_init = h_init_cells * dx_um
        bed_l = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (0.5, 0.5, h_init), 0)], materials=(mat_se,), friction=np.array([[0.5]]), box_um=(0.5, 0.5, h_init + 0.3), cells_per_um=cells, lid_um=h_init + 0.06 * h_init)
        bed_l.info.update(cells_per_d_se=cells, d_se_um=1.0)
        with tempfile.TemporaryDirectory() as d:
            side = S.PathProgram(a_gpa=0.1, a_steps=300, a_shear=0.0, b_shear=0.0, speed=0.25, servo_mean_frames=10)
            rec = quiet_run_bed(
                bed_l, d, name="slab", target_gpa=0.3, platen_mach=0.005,
                hold_steps=300, damp_hold=0.05, slow_at=0.3, slow_factor=0.25, servo_kp=2.0,
                mu_floor=1.0, mu_lid=1.0, plate_cells=3, mu_plate=1.0, side=side,
                state_every_steps=0, engine_options=dict(RULES, transfer="double"),
            )
            b_fr = [r for r in rec["frames"] if (r.get("stage"), r["phase"]) == ("B", "hold")]
            r_end = b_fr[-1]
            h_exact_um = h_init * math.exp(-0.30 / M_se) - (6.0 * dx_um) * (0.30 / M_am)
            h_exact_bed_only = h_init * math.exp(-0.30 / M_se)
            lid_wall_cell = (r_end["lid_height_um"] / dx_um) + 6.0
            print(
                f"  {label:18s}: h_init={h_init_cells:.2f}c, end lid_wall_z-floor={lid_wall_cell:.4f}c (frac={lid_wall_cell%1:.4f}) | "
                f"h_read={r_end['lid_height_um']:.5f} um vs exact_bed={h_exact_bed_only:.5f} um "
                f"(err={(r_end['lid_height_um']-h_exact_bed_only)/dx_um:+.4f}c, incl_plate_err={(r_end['lid_height_um']-h_exact_um)/dx_um:+.4f}c) | "
                f"p_lid={r_end['p_lid_gpa']:.4f}, p_in={r_end['p_inside_gpa']:.4f} GPa"
            )

    # Also test dynamic crossing of a half-cell plane WITH plates during height-sweep
    print("\n[MB30C-P101] Dynamic crossing of half-cell (k+0.5) WITH plates during slow height-sweep:")
    E.start("cpu", threads=1)
    cells, dx_um = 6, 1.0 / 6.0
    h_init = 6.56 * dx_um
    bed_c = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (1.0, 1.0, h_init), 0)], materials=(mat_se,), friction=np.array([[1.0]]), box_um=(1.0, 1.0, h_init + 0.3), cells_per_um=cells, lid_um=h_init)
    bed_c = S.with_plates(bed_c, 3, mu=1.0, lid_v=0.0)
    sim_c = S.ShearEngine(bed_c, mu_floor=1.0, mu_lid=1.0, transfer="double", damping=0.0, **RULES)
    v_w = 0.002 * c_p
    sim_c.damping = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p, bed_c.z_lid0 - bed_c.z_floor, sim_c.dt)
    sim_c.upright = True
    for _ in range(18):
        sim_c.run(20, -v_w)
        fr = sim_c.frame()
        rd = sim_c.readings()
        zc = (sim_c.z_lid - bed_c.z_floor) * sim_c.inv_dx
        print(f"  z_wall_c={zc:7.4f} (frac={zc%1:.4f}): p_lid={fr['p_lid_gpa']:.4f} GPa, p_inside={rd['p_inside_gpa']:.4f} GPa, ratio={fr['p_lid_gpa']/max(rd['p_inside_gpa'],1e-30):.4f}")


if __name__ == "__main__":
    probe_prior_attack_b_rerun()
    probe_p101_p204_plates()
    probe_p102_p205_schedules()
    probe_untouched_engine_workarounds()
    print("\nPROBE A COMPLETE.", flush=True)
