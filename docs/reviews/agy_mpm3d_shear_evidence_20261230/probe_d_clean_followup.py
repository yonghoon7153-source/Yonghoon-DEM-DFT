#!/usr/bin/env python3
"""Independent Probe D: Surgical follow-up checks to nail exact clean numbers for:
  D1. B2: Unsaturated extend-Stage-B (longer=True, exact mult-20, servo_mean_frames=5) -> isolates
      PathSchedule.update L725 s['p_last'] EMA reset bug! Both pure PathSchedule & real run_bed!
  D2. A3 (MB30A-P204): p_lid vs p_inside & sum(lid_by_body_gpa) during Stage A & B on composite bed
      (with list_fraction=1.0 so it runs to completion!).
  D3. C1 Case 5b: Direct shared-plate-colour (n_colours=(3,10,1)) load-conservation check at 0.25 GPa.
  D4. C2 clean sweeps:
      (a) mu_plate = 0.1, 0.2, 0.5, 0.8, 1.0 on gently-loaded servo-held 0.30 & 0.10 GPa SE block
      (b) Sparse granular bed ACTUALLY compressed to 0.02, 0.05, 0.10, 0.30 GPa (via fast compaction).
      (c) Small plate contact area (100%, 44%, 25% pillar, single SE sphere) at gentle servo-held 0.30 GPa.
"""
import io
import json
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


def quiet_run_bed(*a, **k):
    with redirect_stdout(io.StringIO()):
        return S.run_bed(*a, **k)


def probe_d1_unsaturated_extend_stage_b():
    """Test PathSchedule.update L725 s['p_last'] EMA reset bug when extending Stage B (longer=True)
    under UNSATURATED servo control (exact multiple-of-20 hold_steps_eff!)."""
    section("D1. B2: Unsaturated Stage B extension (longer=True, exact mult-20) -> s['p_last'] EMA reset bug")

    # 1. Pure PathSchedule test (zero Taichi noise, exact arithmetic)
    class FakeSim:
        def __init__(self, prog):
            self.side_program = prog
            self.side_v = (0.0, 0.0)
            self.upright = False
            self.stage = None
            self.frame_steps = 0

    def run_fake(b_steps, state=None):
        prog = S.PathProgram(a_gpa=0.1, a_steps=40, a_shear=0.0, b_shear=0.0, speed=1.0, servo_mean_frames=10)
        sim = FakeSim(prog)
        sch = S.PathSchedule(
            sim, a_steps=40, unit=1.0, fresh=(state is None),
            target_gpa=0.3, v_wall=0.01, dt=0.001, z_lid0=1.0, z_floor=0.0, dx=0.05,
            solid_volume=0.5, box_area=1.0, hold_steps=b_steps, max_unload_steps=100,
            detach_confirm_steps=20, detach_rest_steps=20, substeps=20,
            slow_at=0.3, slow_factor=0.25, servo_kp=2.0, stop_after="hold",
        )
        if state is not None:
            sch.restore(state)
        else:
            # Start directly at beginning of Stage B hold with p_last = 0.30
            sch.s["stages"] = [dict(stage="A", target_gpa=0.1, load_steps=40, steps=40, asked=0.0, shear=0.0, p_mean_gpa=0.1, p_low_gpa=0.1, p_high_gpa=0.1)]
            sch.p.update(sch.halves[1])
            sch.s.update(phase="hold", ended="load", hold=0, p_last=0.30, z=0.80, p_sum=0.0, p_low=None, p_high=None)
        # Feed deterministic oscillating pressure around 0.30 (unsaturated: within +/-10% of 0.30!)
        # At frame 5 (hold=100), feed p_mean = 0.33 (so EMA = ~0.303, whereas RAW = 0.330!)
        p_seq = [0.30, 0.30, 0.30, 0.30, 0.33, 0.30, 0.30, 0.30, 0.30, 0.30]
        trace = []
        while sch.status is None:
            idx = sch.s["hold"] // 20
            n, v = sch.plan()
            p_cur = p_seq[idx]
            trace.append((sch.s["hold"], n, v, sch.s["p_last"]))
            sch.update(0.80 + v * n * 0.001, p_cur, p_cur)
        return trace, sch.dump()

    tr_full, _ = run_fake(200)
    tr_half, st_half = run_fake(100)
    tr_ext, _ = run_fake(200, state=st_half)
    tr_comb = tr_half + tr_ext
    print("  1) Pure PathSchedule (servo_mean_frames=10, servo_kp=2.0, exact mult-20 hold 100 -> 200):")
    print(f"     At step 100 (after frame with p=0.33): straight p_last={tr_full[5][3]:.6f} (EMA) vs resumed p_last={tr_comb[5][3]:.6f} (RAW!)")
    print(f"     Frame 5 lid_v: straight={tr_full[5][2]:+.8f} vs resumed={tr_comb[5][2]:+.8f} (ratio={tr_comb[5][2]/max(abs(tr_full[5][2]),1e-30):+.2f}x!)")
    print(f"     EXACT_EQUAL = {tr_full == tr_comb}")

    # 2. Real run_bed test on 4-cell block with plates, unsaturated servo (kp=0.5, mean=10), exact mult-20!
    E.start("cpu", threads=1)
    mat_se = E.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    bed = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), 0)], materials=(mat_se,), friction=np.array([[0.5]]), box_um=(1.0, 1.0, 1.2), cells_per_um=4, lid_um=1.10)
    bed.info.update(cells_per_d_se=4, d_se_um=1.0)
    bed_p = S.with_plates(bed, 3, mu=1.0, lid_v=0.0)
    h100 = next(h for h in range(80, 200) if S.clock(bed_p, platen_mach=0.005, hold_steps=h)["hold_steps_eff"] == 100)
    h200 = next(h for h in range(160, 400) if S.clock(bed_p, platen_mach=0.005, hold_steps=h)["hold_steps_eff"] == 200)
    side = S.PathProgram(a_gpa=0.1, a_steps=160, a_shear=0.0, b_shear=0.0, speed=0.25, servo_mean_frames=10)
    ask = dict(
        target_gpa=0.3, platen_mach=0.005, damp_hold=0.05,
        slow_at=0.3, slow_factor=0.25, servo_kp=1.0,
        mu_floor=1.0, mu_lid=1.0, plate_cells=3, mu_plate=1.0, side=side,
        state_every_steps=0, engine_options=dict(RULES, transfer="double"),
    )
    with tempfile.TemporaryDirectory() as d:
        E.start("cpu", threads=1)
        r_half = quiet_run_bed(bed, d, name="half", hold_steps=h100, **ask)
        E.start("cpu", threads=1)
        r_full = quiet_run_bed(bed, d, name="full", hold_steps=h200, **ask)
        E.start("cpu", threads=1)
        r_ext = quiet_run_bed(bed, d, name="ext", hold_steps=h200, resume=Path(d) / "half.part1.state_end_stage_B.npz", allow_change="extend B", **ask)
        f_full = E.read_frames(Path(d) / "full.json")
        f_ext = E.read_frames(Path(d) / "ext.json")
        eq = (f_full == f_ext)
        print(f"\n  2) Real run_bed (4-cell block + plates, servo_kp=1.0, servo_mean_frames=10, eff 100->200, opt {h100}->{h200}):")
        print(f"     EXACT_ALL_FRAMES = {eq}")
        if not eq:
            with np.load(Path(d) / "half.part1.state_end_stage_B.npz", allow_pickle=False) as st:
                saved_p_last = json.loads(str(st["schedule"]))["p_last"]
            for idx, (a, b) in enumerate(zip(f_full, f_ext)):
                if a != b:
                    diffs = {k: (a.get(k), b.get(k)) for k in ("steps", "lid_v", "lid_height_um", "p_lid_gpa", "p_inside_gpa", "porosity") if a.get(k) != b.get(k)}
                    print(f"     saved p_last at end_stage_B = {saved_p_last:.6f} (prev frame raw p_lid = {f_full[idx-1]['p_lid_gpa']:.6f})")
                    print(f"     FIRST DIFF at frame {idx} (step {a['steps']}): {diffs}")
                    break
            print(
                f"     Final frame diff: h_full={f_full[-1]['lid_height_um']:.6f} vs h_ext={f_ext[-1]['lid_height_um']:.6f}, "
                f"p_lid={f_full[-1]['p_lid_gpa']:.5f} vs {f_ext[-1]['p_lid_gpa']:.5f}, "
                f"p_mean_B={r_full['parts'][-1]['schedule']['stages'][1]['p_mean_gpa']:.5f} vs {r_ext['parts'][-1]['schedule']['stages'][1]['p_mean_gpa']:.5f}"
            )


def probe_d2_p204_and_shared_colour():
    """Clean MB30A-P204 (p_inside vs p_lid during Stage A & B) and C1 shared-plate-colour check at 0.25 GPa."""
    section("D2. MB30A-P204 (p_lid vs p_inside on composite bed) & C1 shared-plate-colour load check at 0.25 GPa")
    mat_am = E.material_am()
    mat_se = E.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    c_p, _ = E.wave_speeds(mat_se)
    bed = E.bed_from_packing(
        cells_per_d_se=4, seed=101, lx_um=3.8, ly_um=3.8, lz_um=3.0,
        d_am_um=1.8, n_am_target=3, mu_am_am=0.5, mu_am_se=0.5, mu_se_se=0.5,
        materials=(mat_am, mat_se),
    )
    print(f"Composite bed: n_am={bed.info['n_am']}, n_se={bed.info['n_se']}, por0={bed.info['porosity_start']:.4f}")
    with tempfile.TemporaryDirectory() as d:
        for tag, a_sh in [("no_shear", 0.0), ("shear_0p08", 0.08)]:
            E.start("cpu", threads=1)
            side = S.PathProgram(a_gpa=0.1, a_steps=3000, a_shear=a_sh, b_shear=0.0, speed=0.25, servo_mean_frames=20)
            rec = quiet_run_bed(
                bed, d, name=tag, target_gpa=0.3, platen_mach=0.02,
                hold_steps=600, damp_hold=0.05, slow_at=0.3, slow_factor=0.25, servo_kp=5.0,
                mu_floor=1.0, mu_lid=1.0, plate_cells=3, mu_plate=1.0, side=side,
                state_every_steps=0, engine_options=dict(RULES, transfer="double", list_fraction=1.0),
            )
            print(f"  [{tag}] status={rec['status']}")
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
                    f"    [MB30A-P204] {st_name}: p_lid={pl.mean():.4f}, p_flr={pf.mean():.4f}, p_in={pi.mean():.4f} "
                    f"(p_in - p_lid = {gap_pct:+.2f}% mean, {gap_end:+.2f}% last-10; por_end={sub[-1]['porosity']:.4f})"
                )

    # Direct shared-plate-colour load check at ~0.25 GPa (n_colours=(3, 13, 1) -> SE own, PLATE shared=1!)
    print("\n  Direct shared-plate-colour (n_colours=(3, 13, 1)) load balance check at ~0.25 GPa:")
    E.start("cpu", threads=1)
    bed5p = S.with_plates(bed, 3, mu=1.0, lid_v=0.0)
    sim5 = S.ShearEngine(bed5p, mu_floor=1.0, mu_lid=1.0, n_colours=(3, 13, 1), transfer="double", list_fraction=1.0, damping=0.0, **RULES)
    v_w = 0.02 * c_p
    for _ in range(400):
        sim5.run(20, -v_w)
        fr5s = sim5.frame()
        if fr5s["p_lid_gpa"] >= 0.25:
            break
    sim5.damping = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p, bed5p.z_lid0 - bed5p.z_floor, sim5.dt)
    sim5.upright = True
    p_ema5 = fr5s["p_lid_gpa"]
    for _ in range(30):
        vz = E.old.compute_two_stage_servo_velocity(p_ema5, 0.25, 0.25 * v_w, 5.0)
        sim5.run(20, vz)
        fr5s = sim5.frame()
        p_ema5 += (fr5s["p_lid_gpa"] - p_ema5) / 10.0
    sim5.run(100, 0.0)
    fr5s = sim5.frame()
    rd5s = sim5.readings()
    print(
        f"    h={fr5s['lid_height_um']:.3f} um ({fr5s['lid_height_um']*4:.2f}c), "
        f"p_lid={fr5s['p_lid_gpa']:.4f}, sum_body_lid={fr5s['lid_by_body_gpa'].sum():.4f} "
        f"(err={(fr5s['lid_by_body_gpa'].sum()-fr5s['p_lid_gpa'])/max(fr5s['p_lid_gpa'],1e-30)*100:+.2f}%), "
        f"p_flr={fr5s['p_floor_gpa']:.4f}, sum_body_flr={fr5s['floor_by_body_gpa'].sum():.4f} "
        f"(err={(fr5s['floor_by_body_gpa'].sum()-fr5s['p_floor_gpa'])/max(fr5s['p_floor_gpa'],1e-30)*100:+.2f}%), "
        f"p_in={rd5s['p_inside_gpa']:.4f}, phi={rd5s['solid_fraction']:.4f}"
    )


def gentle_shear_transfer(bed_no_plate, mu_plate, target_gpa, shear_gamma=0.08, v_press_mach=0.002, v_side_mach=0.002, ema_n=10, kp=2.0):
    """Gently press bed to target_gpa (no impact overshoot!), settle with EMA servo, then shear."""
    E.start("cpu", threads=1)
    mat_se = next(m for m in bed_no_plate.materials if m.name == "SE")
    c_p, _ = E.wave_speeds(mat_se)
    v_w = v_press_mach * c_p
    bed = S.with_plates(bed_no_plate, 3, mu=mu_plate, lid_v=0.0)
    counts = tuple(int(np.count_nonzero(bed.body_material == i)) for i in range(len(bed.materials)))
    sim = S.ShearEngine(bed, mu_floor=1.0, mu_lid=1.0, n_colours=counts, transfer="double", list_fraction=1.0, damping=0.0, **RULES)
    for _ in range(500):
        sim.run(20, -v_w)
        fr = sim.frame()
        if fr["p_lid_gpa"] >= target_gpa:
            break
    sim.damping = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p, bed.z_lid0 - bed.z_floor, sim.dt)
    sim.upright = True
    load = fr["p_lid_gpa"]
    for _ in range(30):
        sim.run(20, E.old.compute_two_stage_servo_velocity(load, target_gpa, 0.002 * c_p, kp))
        fr = sim.frame()
        load += (fr["p_lid_gpa"] - load) / ema_n
    bs0, ls0 = sim.bed_shear[0], sim.lid_shear[0]
    sim.side_v = (v_side_mach * c_p, 0.0)
    while (sim.lid_shear[0] - ls0) < shear_gamma:
        sim.run(20, E.old.compute_two_stage_servo_velocity(load, target_gpa, 0.002 * c_p, kp))
        fr = sim.frame()
        load += (fr["p_lid_gpa"] - load) / ema_n
    d_bs, d_ls = sim.bed_shear[0] - bs0, sim.lid_shear[0] - ls0
    rd = sim.readings()
    return dict(
        ratio=d_bs / max(d_ls, 1e-30), d_bs=d_bs, d_ls=d_ls,
        p_lid=fr["p_lid_gpa"], p_in=rd["p_inside_gpa"],
        tau_lid=fr["shear_lid_gpa"][0], phi=rd["solid_fraction"],
        h_um=fr["lid_height_um"], at_lim=fr["at_limit_lid"],
    )


def probe_d3_clean_c2_sweeps():
    """Clean C2 sweeps: mu_plate (0.30 & 0.10 GPa), contact area, and actually-compressed sparse granular bed."""
    section("D3. Clean C2 sweeps (mu_plate, small contact area, compressed granular bed)")
    mat_se = E.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    mat_am = E.material_am()
    tau_y = mat_se.sigma_y_gpa / math.sqrt(3.0)

    print("1) Clean mu_plate sweep on gently-loaded 6-cell SE block (tau_y=0.2460 GPa):")
    bed_blk = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), 0)], materials=(mat_se,), friction=np.array([[1.0]]), box_um=(1.0, 1.0, 1.2), cells_per_um=6, lid_um=1.0)
    for p_tgt, mus in [(0.30, (0.1, 0.2, 0.5, 0.8, 1.0)), (0.10, (0.2, 0.5, 1.0))]:
        print(f"  -- target = {p_tgt:.2f} GPa --")
        for mu_p in mus:
            r = gentle_shear_transfer(bed_blk, mu_p, p_tgt, shear_gamma=0.08, v_press_mach=0.002, v_side_mach=0.002)
            print(
                f"    mu_plate={mu_p:3.1f}: ratio={r['ratio']:6.3f} (bed={r['d_bs']:.4f}/lid={r['d_ls']:.4f}) | "
                f"p_lid={r['p_lid']:.3f}, tau_lid={r['tau_lid']:.4f} (mu*p={mu_p*r['p_lid']:.4f}, tau_y={tau_y:.4f})"
            )

    print("\n2) Clean small plate contact area (mu_plate=1.0, gentle press to 0.30 GPa box avg):")
    for label, bodies, box, lid, c_um in [
        ("pillar_100pct", [E.Box((0.0, 0.0, 0.0), (1.5, 1.5, 1.0), 0)], (1.5, 1.5, 1.2), 1.0, 4),
        ("pillar_44pct",  [E.Box((0.25, 0.25, 0.0), (1.25, 1.25, 1.0), 0)], (1.5, 1.5, 1.2), 1.0, 4),
        ("pillar_25pct",  [E.Box((0.375, 0.375, 0.0), (1.125, 1.125, 1.0), 0)], (1.5, 1.5, 1.2), 1.0, 4),
        ("single_SE_sphere", [E.Sphere((0.75, 0.75, 0.5), 0.5, 0)], (1.5, 1.5, 1.2), 1.0, 6),
    ]:
        bed_a = E.bed_from_bodies(bodies, materials=(mat_se,), friction=np.array([[1.0]]), box_um=box, cells_per_um=c_um, lid_um=lid)
        r = gentle_shear_transfer(bed_a, 1.0, 0.30, shear_gamma=0.08, v_press_mach=0.004, v_side_mach=0.002)
        print(
            f"  {label:18s}: ratio={r['ratio']:6.3f} (bed={r['d_bs']:.4f}/lid={r['d_ls']:.4f}) | "
            f"phi={r['phi']:.3f} p_lid={r['p_lid']:.3f} p_in={r['p_in']:.3f} tau_lid={r['tau_lid']:.4f}"
        )

    print("\n3) Clean granular bed (3 AM + 13 SE, mu_plate=1.0, plate_cells=3) compressed to 0.02, 0.05, 0.10, 0.30 GPa:")
    bed_sp = E.bed_from_packing(
        cells_per_d_se=4, seed=101, lx_um=3.8, ly_um=3.8, lz_um=3.0,
        d_am_um=1.8, n_am_target=3, mu_am_am=0.5, mu_am_se=0.5, mu_se_se=0.5,
        materials=(mat_am, mat_se),
    )
    for p_tgt in (0.02, 0.05, 0.10, 0.30):
        r = gentle_shear_transfer(bed_sp, 1.0, p_tgt, shear_gamma=0.08, v_press_mach=0.02, v_side_mach=0.004)
        print(
            f"  target={p_tgt:4.2f} GPa: ratio={r['ratio']:6.3f} (bed={r['d_bs']:.4f}/lid={r['d_ls']:.4f}) | "
            f"phi={r['phi']:.3f} h={r['h_um']:.3f} um p_lid={r['p_lid']:.4f} p_in={r['p_in']:.4f} tau_lid={r['tau_lid']:.4f} tau/p={r['tau_lid']/max(r['p_lid'],1e-30):.3f}"
        )


if __name__ == "__main__":
    probe_d1_unsaturated_extend_stage_b()
    probe_d2_p204_and_shared_colour()
    probe_d3_clean_c2_sweeps()
    print("\nPROBE D COMPLETE.", flush=True)
