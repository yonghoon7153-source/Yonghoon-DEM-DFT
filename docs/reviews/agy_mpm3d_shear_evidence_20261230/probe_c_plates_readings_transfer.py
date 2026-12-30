#!/usr/bin/env python3
"""Independent Probe C:
  C1. Plate-excluded readings on known-answer small cases (full block, thin 1-layer slabs,
      2 spheres side-by-side & stacked, multi-grain shared plate colour, local plate indentation,
      and unloading with plates). Checks for > 5% errors (HOLD criterion #4).
  C2. Plate shear transfer ratio (bed_shear / lid_shear) failure modes:
      sparse bed, small contact area (narrow pillars & single sphere), small mu_plate,
      and plate_cells=2 vs 3 vs 4 across sub-cell offsets.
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


def exact_particle_readings(sim):
    """Independent NumPy computation of plate-excluded readings directly from particle arrays."""
    bed = sim.bed
    ng = sim.n_grains
    mask = bed.body < ng
    x = sim.x.to_numpy()[mask]
    F = sim.F.to_numpy()[mask] + np.eye(3, dtype=np.float64)[None, :, :]
    b = bed.body[mask]
    pvol = bed.body_pvol[b]
    low, high = sim.span()
    h = max(high - low, sim.dx)
    z = x[:, 2]
    # Exact solid fraction = sum(pvol * det(F)) / (ly * h)
    dets = np.linalg.det(F)
    phi_exact = float(np.sum(pvol * dets)) / (sim.ly * h)
    # Exact nominal porosity = 1 - sum(pvol) / (ly * h)
    por_exact = 1.0 - float(np.sum(pvol)) / (sim.ly * h)
    # Beyond floor/lid (by material)
    mat_of_p = bed.body_material[b]
    in_band = np.abs(z - 0.5 * (low + high)) <= 0.25 * (high - low)
    # Check Kirchhoff stress tau_zz for particles in band
    load_by_mat = np.zeros(sim.n_mat)
    for m_idx in range(sim.n_mat - 1):
        sel = in_band & (mat_of_p == m_idx)
        if not np.any(sel):
            continue
        mat = bed.materials[m_idx]
        mu_m, la_m = E.s3d.lame_3d(mat.e_gpa, mat.nu)
        U, s, _ = np.linalg.svd(F[sel])
        eps = np.log(np.clip(s, 1e-3, 1e3))
        tr = np.sum(eps, axis=1)
        # U[:, 2, :] is 3rd row of U -> tau_zz = la * tr + 2*mu * sum_k U[2,k]^2 * eps[k]
        tau_zz = la_m * tr + 2.0 * mu_m * np.sum((U[:, 2, :] ** 2) * eps, axis=1)
        load_by_mat[m_idx] = -float(np.sum(pvol[sel] * tau_zz))
    p_in_exact = float(load_by_mat.sum()) / (0.5 * sim.ly * h)
    # Also actual inner gap between plates from plate particle positions!
    p_bot = sim.x.to_numpy()[bed.body == ng][:, 2]
    p_top = sim.x.to_numpy()[bed.body == ng + 1][:, 2]
    # Plate particles start 0.25 dx inside each face
    z_inner_bot = float(p_bot.max()) + 0.25 * sim.dx
    z_inner_top = float(p_top.min()) - 0.25 * sim.dx
    h_actual_um = (z_inner_top - z_inner_bot) * bed.lx_um
    return dict(
        h_nominal_um=h * bed.lx_um,
        h_actual_um=h_actual_um,
        por_exact=por_exact,
        phi_exact=phi_exact,
        p_in_exact=p_in_exact,
        share_exact=load_by_mat / max(float(load_by_mat.sum()), 1e-30),
    )


def probe_c1_known_answers():
    section("C1. Plate-excluded readings on known-answer small cases (HOLD criterion #4: >5% error)")
    mat_se = E.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    mat_am = E.material_am()
    c_p, _ = E.wave_speeds(mat_se)
    mu_se, la_se = E.s3d.lame_3d(mat_se.e_gpa, mat_se.nu)
    M_se = la_se + 2.0 * mu_se

    # Case 1: Full solid SE block (6 cells) + plates (3 cells each) compressed to ~0.30 GPa
    print("1) Solid SE block (6 cells) + 3-cell plates at ~0.30 GPa:")
    E.start("cpu", threads=1)
    bed1 = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), 0)], materials=(mat_se,), friction=np.array([[1.0]]), box_um=(1.0, 1.0, 1.2), cells_per_um=6, lid_um=1.0)
    bed1p = S.with_plates(bed1, 3, mu=1.0, lid_v=0.0)
    sim1 = S.ShearEngine(bed1p, mu_floor=1.0, mu_lid=1.0, transfer="double", damping=0.0, **RULES)
    # Compress by 1% -> ~0.37 GPa (SE elastic)
    v_w = 0.002 * c_p
    sim1.run(int(round(0.01 / (v_w * sim1.dt))), -v_w)
    sim1.damping = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p, bed1p.z_lid0 - bed1p.z_floor, sim1.dt)
    sim1.upright = True
    sim1.run(200, 0.0)
    sim1.frame()  # discard loading+settling ramp
    sim1.run(100, 0.0)
    fr1 = sim1.frame()
    rd1 = sim1.readings()
    ex1 = exact_particle_readings(sim1)
    por_nom = 1.0 - bed1.solid_volume() / (bed1.area * (sim1.span()[1] - sim1.span()[0]))
    print(
        f"  h_tool={fr1['lid_height_um']:.5f} vs h_actual_plate_inner={ex1['h_actual_um']:.5f} um (diff={(fr1['lid_height_um']-ex1['h_actual_um'])/ex1['h_actual_um']*100:+.3f}%)"
    )
    print(
        f"  por_tool={por_nom:.5f} vs ex={ex1['por_exact']:.5f} | phi_tool={rd1['solid_fraction']:.5f} vs ex={ex1['phi_exact']:.5f} (true_geom=1.00000)"
    )
    print(
        f"  p_lid={fr1['p_lid_gpa']:.4f}, p_flr={fr1['p_floor_gpa']:.4f}, p_in={rd1['p_inside_gpa']:.4f} (ex={ex1['p_in_exact']:.4f}), "
        f"sum(lid_by_body)={fr1['lid_by_body_gpa'].sum():.4f}, sum(flr_by_body)={fr1['floor_by_body_gpa'].sum():.4f}"
    )
    print(
        f"  beyond_floor_pct={rd1['beyond_floor_pct'].tolist()}, beyond_lid_pct={rd1['beyond_lid_pct'].tolist()}"
    )

    # Case 2: Thin 1-layer flat SE slabs (2, 3, 4, 5, 6, 8 cells high) with plate_cells=3
    print("\n2) 1-layer flat SE slabs (2, 3, 4, 5, 6, 8 cells high) + 3-cell plates at ~0.30 GPa (pure steady-state frame):")
    for n_h in (2, 3, 4, 5, 6, 8):
        E.start("cpu", threads=1)
        cells, dx_um = 6, 1.0 / 6.0
        h_um = n_h * dx_um
        bed2 = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (1.0, 1.0, h_um), 0)], materials=(mat_se,), friction=np.array([[1.0]]), box_um=(1.0, 1.0, h_um + 0.3), cells_per_um=cells, lid_um=h_um)
        bed2p = S.with_plates(bed2, 3, mu=1.0, lid_v=0.0)
        sim2 = S.ShearEngine(bed2p, mu_floor=1.0, mu_lid=1.0, transfer="double", damping=0.0, **RULES)
        # Compress by ~0.81% of slab + 0.011 cell for plates -> ~0.30 GPa
        dz_box = (0.0081 * h_um + 0.011 * dx_um) / bed2.lx_um
        sim2.run(max(10, int(round(dz_box / (0.002 * c_p * sim2.dt)))), -0.002 * c_p)
        sim2.damping = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p, bed2p.z_lid0 - bed2p.z_floor, sim2.dt)
        sim2.upright = True
        sim2.run(250, 0.0)
        sim2.frame()  # discard loading+settling ramp
        sim2.run(100, 0.0)
        fr2 = sim2.frame()
        rd2 = sim2.readings()
        ex2 = exact_particle_readings(sim2)
        p_in_err = (rd2["p_inside_gpa"] - fr2["p_lid_gpa"]) / max(fr2["p_lid_gpa"], 1e-30) * 100.0
        body_lid_err = (fr2["lid_by_body_gpa"].sum() - fr2["p_lid_gpa"]) / max(fr2["p_lid_gpa"], 1e-30) * 100.0
        body_flr_err = (fr2["floor_by_body_gpa"].sum() - fr2["p_floor_gpa"]) / max(fr2["p_floor_gpa"], 1e-30) * 100.0
        print(
            f"  slab {n_h}c: h={fr2['lid_height_um']:.4f} (act={ex2['h_actual_um']:.4f}, diff={(fr2['lid_height_um']-ex2['h_actual_um'])/ex2['h_actual_um']*100:+.2f}%) | "
            f"phi={rd2['solid_fraction']:.4f} | p_lid={fr2['p_lid_gpa']:.4f} p_in={rd2['p_inside_gpa']:.4f} ({p_in_err:+.2f}%) | "
            f"body_lid={fr2['lid_by_body_gpa'].sum():.4f} ({body_lid_err:+.2f}%) body_flr={fr2['floor_by_body_gpa'].sum():.4f} ({body_flr_err:+.2f}%) | "
            f"beyond=[{rd2['beyond_floor_pct'][0]:.2f}%, {rd2['beyond_lid_pct'][0]:.2f}%]"
        )

    # Case 3: Two spheres (1 AM + 1 SE): (a) side-by-side AND (b) stacked vertically!
    print("\n3) Two spheres (AM + SE) between 3-cell plates: (a) side-by-side, (b) stacked vertically:")
    for cfg_name, bodies3, box3, lid3 in [
        ("side_by_side", [E.Sphere((0.6, 0.75, 0.5), 0.5, 0), E.Sphere((1.85, 0.75, 0.5), 0.5, 1)], (2.5, 1.5, 1.4), 1.0),
        ("stacked_AM_on_SE", [E.Sphere((0.75, 0.75, 1.5), 0.5, 0), E.Sphere((0.75, 0.75, 0.5), 0.5, 1)], (1.5, 1.5, 2.4), 2.0),
    ]:
        E.start("cpu", threads=1)
        bed3 = E.bed_from_bodies(bodies3, materials=(mat_am, mat_se), friction=np.full((2, 2), 0.5), box_um=box3, cells_per_um=6, lid_um=lid3)
        bed3p = S.with_plates(bed3, 3, mu=1.0, lid_v=0.0)
        sim3 = S.ShearEngine(bed3p, mu_floor=1.0, mu_lid=1.0, transfer="double", damping=0.0, **RULES)
        v_w = 0.004 * c_p
        sim3.run(int(round(0.10 / bed3.lx_um / (v_w * sim3.dt))), -v_w)
        sim3.damping = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p, bed3p.z_lid0 - bed3p.z_floor, sim3.dt)
        sim3.upright = True
        sim3.run(250, 0.0)
        sim3.frame()  # discard loading+settling ramp
        sim3.run(100, 0.0)
        fr3 = sim3.frame()
        rd3 = sim3.readings()
        ex3 = exact_particle_readings(sim3)
        am_lid_share = fr3["lid_by_body_gpa"][0] / max(fr3["lid_by_body_gpa"].sum(), 1e-30)
        am_flr_share = fr3["floor_by_body_gpa"][0] / max(fr3["floor_by_body_gpa"].sum(), 1e-30)
        print(
            f"  {cfg_name:18s}: h={fr3['lid_height_um']:.4f} (act={ex3['h_actual_um']:.4f}, diff={(fr3['lid_height_um']-ex3['h_actual_um'])/ex3['h_actual_um']*100:+.2f}%) | "
            f"phi={rd3['solid_fraction']:.5f} (ex={ex3['phi_exact']:.5f})"
        )
        print(
            f"      p_lid={fr3['p_lid_gpa']:.4f}, sum_body_lid={fr3['lid_by_body_gpa'].sum():.4f} (diff={(fr3['lid_by_body_gpa'].sum()-fr3['p_lid_gpa'])/max(fr3['p_lid_gpa'],1e-30)*100:+.2f}%), "
            f"p_flr={fr3['p_floor_gpa']:.4f}, sum_body_flr={fr3['floor_by_body_gpa'].sum():.4f} (diff={(fr3['floor_by_body_gpa'].sum()-fr3['p_floor_gpa'])/max(fr3['p_floor_gpa'],1e-30)*100:+.2f}%)"
        )
        print(
            f"      p_in={rd3['p_inside_gpa']:.4f} (ex={ex3['p_in_exact']:.4f}), share_in={[round(x,4) for x in rd3['share_inside']]}, "
            f"am_lid={am_lid_share:.4f}, am_flr={am_flr_share:.4f}, beyond_lid={[round(x,2) for x in rd3['beyond_lid_pct']]}%"
        )

    # Case 4: Local high-stress AM pillar (11% area -> ~2.7 GPa local contact stress at 0.3 GPa box avg!)
    # Tests plate elastic indentation error on lid_height_um, porosity, solid_fraction, beyond_*_pct, p_inside_gpa!
    print("\n4) High local-stress AM pillar (1/9 box area -> ~2.7 GPa local stress at ~0.3 GPa box avg) between 3-cell plates:")
    E.start("cpu", threads=1)
    # 3x3 um box, 1x1 um AM pillar of height 1.5 um -> area fraction = 1/9
    bed4 = E.bed_from_bodies([E.Box((1.0, 1.0, 0.0), (2.0, 2.0, 1.5), 0)], materials=(mat_am,), friction=np.array([[0.5]]), box_um=(3.0, 3.0, 1.8), cells_per_um=4, lid_um=1.5)
    bed4p = S.with_plates(bed4, 3, mu=1.0, lid_v=0.0)
    sim4 = S.ShearEngine(bed4p, mu_floor=1.0, mu_lid=1.0, transfer="double", damping=0.0, **RULES)
    v_w = 0.002 * c_p
    # Compress slowly with damping + servo until resting at box-avg 0.30 GPa (~2.7 GPa local stress on 1/9-area AM pillar)
    sim4.damping = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p, bed4p.z_lid0 - bed4p.z_floor, sim4.dt)
    sim4.upright = True
    p_ema4 = 0.0
    for _ in range(80):
        vz = E.old.compute_two_stage_servo_velocity(p_ema4, 0.30, v_w, 2.0)
        sim4.run(20, vz)
        fr4 = sim4.frame()
        p_ema4 = p_ema4 + (fr4["p_lid_gpa"] - p_ema4) / 5.0
    sim4.run(200, 0.0)
    sim4.frame()
    sim4.run(100, 0.0)
    fr4 = sim4.frame()
    rd4 = sim4.readings()
    ex4 = exact_particle_readings(sim4)
    # Actual local height of pillar (particles + surface markers + plate surface markers!)
    xp4 = sim4.x.to_numpy()[bed4p.body == 0][:, 2]
    mp4 = sim4.mx.to_numpy()[bed4p.mbody == 0][:, 2]
    m_bot = sim4.mx.to_numpy()[bed4p.mbody == 1][:, 2]
    m_top = sim4.mx.to_numpy()[bed4p.mbody == 2][:, 2]
    h_pillar_pts = (float(xp4.max() - xp4.min()) + 0.5 * sim4.dx) * bed4p.lx_um
    h_pillar_surf = float(mp4.max() - mp4.min()) * bed4p.lx_um
    low4, high4 = sim4.span()
    pen_bot_c = (low4 - float(mp4.min())) * sim4.inv_dx
    pen_top_c = (float(mp4.max()) - high4) * sim4.inv_dx
    print(
        f"  p_lid={fr4['p_lid_gpa']:.4f}, sum_body_lid={fr4['lid_by_body_gpa'].sum():.4f}, p_in={rd4['p_inside_gpa']:.4f} GPa (ratio p_in/p_lid={rd4['p_inside_gpa']/max(fr4['p_lid_gpa'],1e-30):.4f})"
    )
    m_bot_in = m_bot[m_bot > low4 - 1.5 * sim4.dx]
    m_top_in = m_top[m_top < high4 + 1.5 * sim4.dx]
    print(
        f"  h_tool={fr4['lid_height_um']:.4f} um vs h_pillar_surf={h_pillar_surf:.4f} um (diff={(fr4['lid_height_um']-h_pillar_surf)/h_pillar_surf*100:+.2f}%) | "
        f"h_pillar_pts={h_pillar_pts:.4f} um | surf_past_span=[bot:{pen_bot_c:+.3f}c, top:{pen_top_c:+.3f}c] | "
        f"plate_inner_indent=[bot:{(low4-float(m_bot_in.min()))*sim4.inv_dx:+.3f}c, top:{(float(m_top_in.max())-high4)*sim4.inv_dx:+.3f}c] | "
        f"beyond_flr={rd4['beyond_floor_pct'][0]:.2f}%, beyond_lid={rd4['beyond_lid_pct'][0]:.2f}%"
    )

    # Case 5: Multi-grain shared plate colour (n_colours[-1] == 1, as in Stage 5!) + UNLOAD test!
    print("\n5) Multi-grain composite bed with SHARED plate colour (n_colours[-1]=1) + UNLOAD with plates:")
    E.start("cpu", threads=1)
    bed5 = E.bed_from_packing(
        cells_per_d_se=4, seed=101, lx_um=3.2, ly_um=3.2, lz_um=2.8,
        d_am_um=1.4, n_am_target=2, mu_am_am=0.5, mu_am_se=0.5, mu_se_se=0.5,
        materials=(mat_am, mat_se),
    )
    with tempfile.TemporaryDirectory() as d:
        # (a) Default shared plate colour n_colours=(2, 6) -> (2, 6, 1)
        # (b) Explicit 2 plate colours n_colours=(2, 6, 2) for UNLOAD test even if bed height < 5 cells!
        side5 = S.PathProgram(a_gpa=0.1, a_steps=2000, a_shear=0.05, b_shear=0.0, speed=0.25, servo_mean_frames=20)
        for tag5, ncol5 in [("shared_plate_1col", (2, 6)), ("two_plate_2col_unload", (2, 6, 2))]:
            E.start("cpu", threads=1)
            with redirect_stdout(io.StringIO()):
                rec5 = S.run_bed(
                    bed5, d, name=tag5, target_gpa=0.25, platen_mach=0.02,
                    hold_steps=200, damp_hold=0.05, damp_unload=0.05, stop_after="unload",
                    slow_at=0.3, slow_factor=0.25, servo_kp=5.0,
                    mu_floor=1.0, mu_lid=1.0, plate_cells=3, mu_plate=1.0, side=side5,
                    state_every_steps=0, engine_options=dict(RULES, transfer="double", list_fraction=0.5, n_colours=ncol5),
                )
            fr5 = rec5["frames"]
            b5 = [r for r in fr5 if (r.get("stage"), r["phase"]) == ("B", "hold")]
            u5 = [r for r in fr5 if r["phase"] == "unload"]
            print(
                f"  [{tag5}] status={rec5['status']}, exit={rec5['exit_code']}, n_colours={rec5['parts'][-1]['n_colours']}, "
                f"n_frames={len(fr5)}, b_frames={len(b5)}, u_frames={len(u5)}"
            )
            if b5:
                lb = b5[-1]
                print(
                    f"      end_stageB: h={lb['lid_height_um']:.3f} um ({lb['lid_height_um']*4:.2f}c), "
                    f"p_lid={lb['p_lid_gpa']:.4f}, p_in={lb['p_inside_gpa']:.4f}, "
                    f"am_share_lid={lb['am_share_lid']:.4f}, am_share_flr={lb['am_share_floor']:.4f}, am_share_in={lb['am_share_inside']:.4f}"
                )
            if u5:
                print(
                    f"      UNLOAD: detached={rec5['parts'][-1]['schedule']['detached']}, "
                    f"detach_step={rec5['parts'][-1]['schedule']['detach_step']}, "
                    f"recontacts={rec5['parts'][-1]['schedule']['recontacts']}, "
                    f"final_p_lid={u5[-1]['p_lid_gpa']:.6f}, final_p_in={u5[-1]['p_inside_gpa']:.6f}, "
                    f"final_h={u5[-1]['lid_height_um']:.3f} um (start_h={(bed5.z_lid0-bed5.z_floor)*bed5.lx_um:.3f} um)"
                )

    # Also directly check sum(lid_by_body_gpa) vs p_lid_gpa on shared-colour composite bed via ShearEngine!
    E.start("cpu", threads=1)
    # Taller bed (lz=4.0, cells=5 -> ~20 cells tall -> inner height > 10 cells so 1 shared plate colour NEVER collides!)
    bed5t = E.bed_from_packing(
        cells_per_d_se=5, seed=101, lx_um=3.8, ly_um=3.8, lz_um=3.0,
        d_am_um=1.8, n_am_target=3, mu_am_am=0.5, mu_am_se=0.5, mu_se_se=0.5,
        materials=(mat_am, mat_se),
    )
    bed5p = S.with_plates(bed5t, 3, mu=1.0, lid_v=0.0)
    sim5 = S.ShearEngine(bed5p, mu_floor=1.0, mu_lid=1.0, n_colours=(3, 10, 1), transfer="double", damping=0.0, **RULES)
    v_w = 0.02 * c_p
    for _ in range(250):
        sim5.run(20, -v_w)
        fr5s = sim5.frame()
        if fr5s["p_lid_gpa"] >= 0.25:
            break
    sim5.damping = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p, bed5p.z_lid0 - bed5p.z_floor, sim5.dt)
    sim5.upright = True
    sim5.run(200, 0.0)
    sim5.frame()
    sim5.run(100, 0.0)
    fr5s = sim5.frame()
    rd5s = sim5.readings()
    ex5s = exact_particle_readings(sim5)
    print(
        f"  Direct shared-colour check (n_colours=(2,8,1), h={fr5s['lid_height_um']:.3f} um = {fr5s['lid_height_um']*5:.1f}c): "
        f"p_lid={fr5s['p_lid_gpa']:.4f}, sum_body_lid={fr5s['lid_by_body_gpa'].sum():.4f} "
        f"(err={(fr5s['lid_by_body_gpa'].sum()-fr5s['p_lid_gpa'])/max(fr5s['p_lid_gpa'],1e-30)*100:+.2f}%), "
        f"p_flr={fr5s['p_floor_gpa']:.4f}, sum_body_flr={fr5s['floor_by_body_gpa'].sum():.4f} "
        f"(err={(fr5s['floor_by_body_gpa'].sum()-fr5s['p_floor_gpa'])/max(fr5s['p_floor_gpa'],1e-30)*100:+.2f}%)"
    )
    print(
        f"      p_in={rd5s['p_inside_gpa']:.4f} (ex={ex5s['p_in_exact']:.4f}), "
        f"phi={rd5s['solid_fraction']:.5f} (ex={ex5s['phi_exact']:.5f}), "
        f"h_tool={fr5s['lid_height_um']:.4f} (act={ex5s['h_actual_um']:.4f})"
    )


def run_shear_transfer_case(bed_no_plate, plate_cells, mu_plate, target_gpa, shear_gamma=0.06, mu_wall=1.0):
    """Compress bed to target_gpa, hold to settle, then shear by shear_gamma and return transfer metrics."""
    E.start("cpu", threads=1)
    mat_se = next(m for m in bed_no_plate.materials if m.name == "SE")
    c_p, _ = E.wave_speeds(mat_se)
    v_w = 0.008 * c_p
    bed = S.with_plates(bed_no_plate, plate_cells, mu=mu_plate, lid_v=0.0) if plate_cells else bed_no_plate
    sim = S.ShearEngine(bed, mu_floor=mu_wall, mu_lid=mu_wall, transfer="double", damping=0.0, **RULES)
    # Press to target_gpa
    for _ in range(120):
        sim.run(15, -v_w)
        fr = sim.frame()
        if fr["p_lid_gpa"] >= target_gpa:
            break
    # Settle with servo at target_gpa
    sim.damping = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p, bed.z_lid0 - bed.z_floor, sim.dt)
    sim.upright = True
    p_ema = fr["p_lid_gpa"]
    for _ in range(25):
        v_s_z = E.old.compute_two_stage_servo_velocity(p_ema, target_gpa, 0.25 * v_w, 2.0)
        sim.run(15, v_s_z)
        fr = sim.frame()
        p_ema = p_ema + (fr["p_lid_gpa"] - p_ema) / 5.0
    # Zero shear counters before shearing window
    bs0, ls0 = sim.bed_shear[0], sim.lid_shear[0]
    v_side = 0.0015 * c_p
    sim.side_v = (v_side, 0.0)
    low, high = sim.span()
    n_tot = max(40, int(round(shear_gamma * (high - low) / (v_side * sim.dt))))
    n_fr = max(4, n_tot // 20)
    for _ in range(n_fr):
        v_s_z = E.old.compute_two_stage_servo_velocity(p_ema, target_gpa, 0.25 * v_w, 2.0)
        sim.run(20, v_s_z)
        fr = sim.frame()
        p_ema = p_ema + (fr["p_lid_gpa"] - p_ema) / 5.0
    d_bs = sim.bed_shear[0] - bs0
    d_ls = sim.lid_shear[0] - ls0
    rd = sim.readings()
    return dict(
        ratio=d_bs / max(d_ls, 1e-30),
        d_bs=d_bs, d_ls=d_ls,
        p_lid=fr["p_lid_gpa"], p_in=rd["p_inside_gpa"],
        tau_lid=fr["shear_lid_gpa"][0], tau_flr=-fr["shear_floor_gpa"][0],
        at_lim_lid=fr["at_limit_lid"], phi=rd["solid_fraction"],
        h_um=fr["lid_height_um"],
    )


def probe_c2_plate_shear_transfer():
    section("C2. Plate shear transfer (bed_shear / lid_shear) failure regimes")
    mat_se = E.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    mat_am = E.material_am()
    tau_y = mat_se.sigma_y_gpa / math.sqrt(3.0)
    c_p, _ = E.wave_speeds(mat_se)

    # 1. Small mu_plate sweep at 0.30 GPa and 0.10 GPa on solid SE block (6 cells)
    print(f"1) Small mu_plate sweep on solid SE block (tau_y={tau_y:.4f} GPa; stick threshold mu*p >= tau_y -> mu>=0.82 at 0.3 GPa, mu>=2.46 at 0.1 GPa):")
    bed_blk = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), 0)], materials=(mat_se,), friction=np.array([[1.0]]), box_um=(1.0, 1.0, 1.2), cells_per_um=6, lid_um=1.0)
    for p_tgt, mus in [(0.30, (0.1, 0.2, 0.5, 0.8, 1.0)), (0.10, (0.2, 0.5, 1.0))]:
        print(f"  -- target_gpa = {p_tgt:.2f} GPa --")
        for mu_p in mus:
            r = run_shear_transfer_case(bed_blk, plate_cells=3, mu_plate=mu_p, target_gpa=p_tgt)
            print(
                f"    mu_plate={mu_p:3.1f}: ratio={r['ratio']:6.3f} (bed={r['d_bs']:.4f}/lid={r['d_ls']:.4f}) | "
                f"p_lid={r['p_lid']:.3f}, tau_lid={r['tau_lid']:.4f} (mu*p={mu_p*r['p_lid']:.4f}, tau_y={tau_y:.4f})"
            )

    # 2. Small plate contact area: SE pillars of 100%, 50%, 25%, 11% area AND single SE sphere at 0.30 GPa (box avg)
    print("\n2) Small plate contact area (mu_plate=1.0, plate_cells=3, box-avg target=0.30 GPa):")
    area_cases = [
        ("pillar_100pct", [E.Box((0.0, 0.0, 0.0), (1.5, 1.5, 1.0), 0)], (1.5, 1.5, 1.2), 1.0, 4),
        ("pillar_44pct",  [E.Box((0.25, 0.25, 0.0), (1.25, 1.25, 1.0), 0)], (1.5, 1.5, 1.2), 1.0, 4),
        ("pillar_25pct",  [E.Box((0.375, 0.375, 0.0), (1.125, 1.125, 1.0), 0)], (1.5, 1.5, 1.2), 1.0, 4),
        ("single_SE_sphere", [E.Sphere((0.75, 0.75, 0.5), 0.5, 0)], (1.5, 1.5, 1.2), 1.0, 6),
    ]
    for label, bodies, box, lid, c_um in area_cases:
        bed_a = E.bed_from_bodies(bodies, materials=(mat_se,), friction=np.array([[1.0]]), box_um=box, cells_per_um=c_um, lid_um=lid)
        r = run_shear_transfer_case(bed_a, plate_cells=3, mu_plate=1.0, target_gpa=0.30)
        print(
            f"  {label:18s}: ratio={r['ratio']:6.3f} (bed={r['d_bs']:.4f}/lid={r['d_ls']:.4f}) | "
            f"phi={r['phi']:.3f} p_lid={r['p_lid']:.3f} p_in={r['p_in']:.3f} tau_lid={r['tau_lid']:.4f}"
        )

    # 3. Sparse multi-grain bed (compact composite bed at 0.02, 0.05, 0.10, 0.30 GPa)
    print("\n3) Sparse / granular bed (composite toy bed, mu_plate=1.0, plate_cells=3) across 0.02 -> 0.30 GPa:")
    bed_sp = E.bed_from_packing(
        cells_per_d_se=4, seed=101, lx_um=3.8, ly_um=3.8, lz_um=3.0,
        d_am_um=1.8, n_am_target=3, mu_am_am=0.5, mu_am_se=0.5, mu_se_se=0.5,
        materials=(mat_am, mat_se),
    )
    for p_tgt in (0.02, 0.05, 0.10, 0.30):
        r = run_shear_transfer_case(bed_sp, plate_cells=3, mu_plate=1.0, target_gpa=p_tgt, shear_gamma=0.08)
        print(
            f"  target={p_tgt:4.2f} GPa: ratio={r['ratio']:6.3f} (bed={r['d_bs']:.4f}/lid={r['d_ls']:.4f}) | "
            f"phi={r['phi']:.3f} h={r['h_um']:.3f} um p_lid={r['p_lid']:.4f} tau_lid={r['tau_lid']:.4f} tau/p={r['tau_lid']/max(r['p_lid'],1e-30):.3f}"
        )

    # 4. plate_cells = 2 vs 3 vs 4 across sub-cell offsets (-0.45, 0.0, +0.25) at servo-held 300 MPa (solid SE block)
    print("\n4) plate_cells = 2 vs 3 vs 4 across sub-cell offsets (-0.45, 0.0, +0.25) at servo-held 300 MPa:")
    mu_l, la_l = E.s3d.lame_3d(mat_se.e_gpa, mat_se.nu)
    M_se = la_l + 2.0 * mu_l
    for pc in (2, 3, 4):
        for off in (-0.45, 0.0, 0.25):
            E.start("cpu", threads=1)
            cells, dx_um = 6, 1.0 / 6.0
            h_tgt = (cells + off) * dx_um
            h_init = h_tgt / (1.0 - 0.30 / M_se)
            bed_p = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (1.0, 1.0, h_init), 0)], materials=(mat_se,), friction=np.array([[1.0]]), box_um=(1.0, 1.0, h_init + 0.3), cells_per_um=cells, lid_um=h_init)
            bed_pp = S.with_plates(bed_p, pc, mu=1.0, lid_v=0.0)
            sim_p = S.ShearEngine(bed_pp, mu_floor=1.0, mu_lid=1.0, transfer="double", damping=0.0, **RULES)
            v_w = 0.002 * c_p
            z_tgt = bed_pp.z_floor + (h_tgt + 2 * pc * dx_um) / bed_pp.lx_um
            while sim_p.z_lid > z_tgt:
                n_st = max(1, min(10, int(math.ceil((sim_p.z_lid - z_tgt) / (v_w * sim_p.dt)))))
                sim_p.run(n_st, -v_w, move=lambda z, v: max(z_tgt, z + v * sim_p.dt))
            sim_p.damping = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p, bed_pp.z_lid0 - bed_pp.z_floor, sim_p.dt)
            sim_p.upright = True
            load = 0.30
            for _ in range(15):
                sim_p.run(20, E.old.compute_two_stage_servo_velocity(load, 0.30, 0.002 * c_p, 0.5))
                load = sim_p.frame()["p_lid_gpa"]
            v_s = 0.002 * c_p
            sim_p.side_v = (v_s, 0.0)
            while sim_p.lid_shear[0] < 0.08:
                sim_p.run(20, E.old.compute_two_stage_servo_velocity(load, 0.30, 0.002 * c_p, 0.5))
                fr = sim_p.frame()
                load = fr["p_lid_gpa"]
            ratio = fr["bed_shear"][0] / max(fr["lid_shear"][0], 1e-30)
            print(
                f"  plate_cells={pc} off={off:+5.2f}: ratio={ratio:.4f} (bed={fr['bed_shear'][0]:.4f}/lid={fr['lid_shear'][0]:.4f}) | "
                f"p_lid={fr['p_lid_gpa']:.4f}, body_lid={fr['lid_by_body_gpa'][0]:.4f}, tau_lid/tau_y={fr['shear_lid_gpa'][0]/tau_y:.3f}"
            )


if __name__ == "__main__":
    probe_c1_known_answers()
    probe_c2_plate_shear_transfer()
    print("\nPROBE C COMPLETE.", flush=True)
