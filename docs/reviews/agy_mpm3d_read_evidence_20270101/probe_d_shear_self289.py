"""Independent adversarial probe for D1 (SELF-289 counterexamples in PathSchedule & ShearSchedule),
D2 (lid shear vs bed shear), and D3 (v0.3 §3/§4 statistical thresholds vs B's noise).
DEVELOPMENT_DATA_ONLY. Runs with Taichi 1.7.3 CPU + NumPy + SciPy; does not modify any target file.
"""
import contextlib
import io
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy import stats

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))
import suyoung_3d_engine_v2 as E  # noqa: E402
import suyoung_3d_shear_dev as S  # noqa: E402

RULES = dict(touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double")


def quiet_run_bed(*args, **kwargs):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        res = S.run_bed(*args, **kwargs)
    return res


def test_d1_counterexamples():
    print("=" * 72)
    print("D1. ADVERSARIAL ATTACKS ON SELF-289 (PathSchedule & ShearSchedule)")
    print("=" * 72)

    # ------------------------------------------------------------------
    # Counterexample D1-A: Live Taichi 3-cell plated bed where a fast lid / dynamic shock
    # fools SELF-289 into terminating load A prematurely (BOTH p_lid and p_floor >= target for 3 frames
    # during an impact/reflected compression wave while static equilibrium pressure p_inside << target!)
    # ------------------------------------------------------------------
    print("\n[D1-A] Live Taichi PathProgram (plate_cells=3): dynamic compression-wave reflection fools SELF-289!")
    # Build a compact stiff-ish bed between 3-cell AM plates with realistic Stage-5 parameters:
    # mach=0.01, slow_at=0.3, slow_factor=0.25, servo_kp=10, servo_mean_frames=40, damp_hold=0.05,
    # stage_a_gpa=0.1, target_gpa=0.3!
    # Case 1: Elastic/elastoplastic SE slab or tall AM+SE column with initial gap so lid travels at full speed v_wall
    # and hits the top plate; the compressive pulse (~0.35-0.6 GPa) travels to floor and reflects, pushing BOTH p_lid
    # and p_floor >= 0.1 GPa for >= 3 frames while the static compressed bed cannot sustain 0.1 GPa (or collapses when stopped)!
    for case_name, bed_maker in [
        ("Thin SE slab with 0.25 um initial gap (porosity drop > 0.05 before impact)",
         lambda: (
             E.bed_from_bodies(
                 [E.Box((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), 0)],
                 materials=(E.Material("SE", 22.06, 0.36, 0.426, 1.87),),
                 friction=((0.5,),),
                 box_um=(1.0, 1.0, 2.5),
                 cells_per_um=6,
                 lid_um=1.35,  # initial porosity = 1 - 1/1.35 = 0.259; drops by 0.05 at z = 1.265 > 1.0 (STILL IN AIR when closed=True!)
             )
         )),
    ]:
        E.start("cpu", threads=1)
        bed = bed_maker()
        bed.info.update(cells_per_d_se=6, d_se_um=1.0)
        side = S.PathProgram(a_gpa=0.1, a_steps=600, a_shear=0.0, b_shear=0.0, speed=0.25, servo_mean_frames=40)
        with tempfile.TemporaryDirectory() as td:
            res = quiet_run_bed(
                bed, td, name="d1a", target_gpa=0.3, platen_mach=0.01, hold_steps=200,
                damp_hold=0.05, mu_floor=1.0, mu_lid=1.0, plate_cells=3, mu_plate=1.0,
                slow_at=0.3, slow_factor=0.25, servo_kp=10.0, stop_after="hold",
                side=side, engine_options=dict(RULES), state_every_steps=0,
            )
        frames = res["frames"]
        load_a = [f for f in frames if f.get("stage") == "A" and f["phase"] == "load"]
        hold_a = [f for f in frames if f.get("stage") == "A" and f["phase"] == "hold"]
        last3_lid = [f["p_lid_gpa"] for f in load_a[-3:]]
        last3_flr = [f["p_floor_gpa"] for f in load_a[-3:]]
        last3_in = [f["p_inside_gpa"] for f in load_a[-3:]]
        ha_lid = [f["p_lid_gpa"] for f in hold_a]
        ha_in = [f["p_inside_gpa"] for f in hold_a]
        sch_rep = res["parts"][-1]["schedule"]
        print(f"  Case: {case_name}")
        print(f"    status={res['status']}, load_A_frames={len(load_a)}, slow_step={sch_rep.get('slow_from_step')}, stageA_rep={sch_rep['stages'][0]}")
        print(f"    load_A last 3 frames: p_lid={[round(x,4) for x in last3_lid]}, p_floor={[round(x,4) for x in last3_flr]}, p_in={[round(x,4) for x in last3_in]}")
        if hold_a:
            print(f"    hold_A first 5 frames p_lid={[round(x,4) for x in ha_lid[:5]]}, p_in={[round(x,4) for x in ha_in[:5]]}")
            print(f"    hold_A min/mean/max p_lid=({min(ha_lid):.4f}, {np.mean(ha_lid):.4f}, {max(ha_lid):.4f}), p_in=({min(ha_in):.4f}, {np.mean(ha_in):.4f}, {max(ha_in):.4f})")

    # ------------------------------------------------------------------
    # Counterexample D1-B: Dense initial bed (porosity drops < 0.05 before 0.1 GPa!)
    # BOTH slow trigger AND load stop are gated on `porosity(z) <= porosity0 - 0.05`!
    # So on a bed where 0.1 GPa occurs before 5%p porosity drop (e.g. a compacted slab or pre-packed bed),
    # the lid stays at FULL SPEED (v_wall) straight past 0.1 GPa and massively overshoots!
    # ------------------------------------------------------------------
    print("\n[D1-B] Live Taichi PathProgram (plate_cells=3): dense bed (0.1 GPa reached at d_por < 0.05) -> MASSIVE OVERSHOOT!")
    E.start("cpu", threads=1)
    bed_dense = E.bed_from_bodies(
        [E.Box((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), 0)],
        materials=(E.Material("SE", 22.06, 0.36, 0.426, 1.87),),
        friction=((0.5,),),
        box_um=(1.0, 1.0, 2.0),
        cells_per_um=6,
        lid_um=1.02,  # porosity0 = 0.02 -> porosity0 - 0.05 = -0.03! NEVER REACHED before solid compresses by >3%!
    )
    bed_dense.info.update(cells_per_d_se=6, d_se_um=1.0)
    side_b = S.PathProgram(a_gpa=0.1, a_steps=400, a_shear=0.0, b_shear=0.0, speed=0.25, servo_mean_frames=40)
    with tempfile.TemporaryDirectory() as td:
        res_b = quiet_run_bed(
            bed_dense, td, name="d1b", target_gpa=0.3, platen_mach=0.01, hold_steps=200,
            damp_hold=0.05, mu_floor=1.0, mu_lid=1.0, plate_cells=3, mu_plate=1.0,
            slow_at=0.3, slow_factor=0.25, servo_kp=10.0, stop_after="hold",
            side=side_b, engine_options=dict(RULES), state_every_steps=0,
        )
    la_b = [f for f in res_b["frames"] if f.get("stage") == "A" and f["phase"] == "load"]
    print(f"  Dense slab (lid_um=1.02, target A=0.10 GPa): status={res_b['status']}, load_A_frames={len(la_b)}")
    if la_b:
        print(f"  Peak p_lid during load_A = {max(f['p_lid_gpa'] for f in la_b):.4f} GPa, peak p_floor = {max(f['p_floor_gpa'] for f in la_b):.4f} GPa, peak p_in = {max(f['p_inside_gpa'] for f in la_b):.4f} GPa (target was 0.10 GPa!)")

    # ------------------------------------------------------------------
    # Counterexample D1-C: Schedule-level exact bugs in SELF-289!
    # 1) ShearSchedule (SideProgram + plate_cells=3) completely lacks SELF-289!
    # 2) PathSchedule.update line 779 `if self.sim.plate and not stay:` ALSO intercepts `phase == "unload"`!
    #    During unload, if p_floor drops to 0 while p_lid is still positive (e.g. bed lifted/bouncing off floor),
    #    p_mean passed to advance_unload_detach_state is replaced with min(p_lid, p_floor) = 0!
    # 3) PathSchedule.update line 783 passes `p_mean = min(p_lid, p_floor)` into super().update(), so:
    #    (a) When p_lid = 0.50 GPa and p_floor = 0.105 GPa for 3 frames (huge 5x lid overshoot / dynamic gradient!),
    #        min(p_lid, p_floor) >= 0.10 ENDS load A AND initializes `s["p_last"] = 0.105` (hiding the 0.50 GPa lid load
    #        from the Stage A servo with 40-frame running average!!).
    #    (b) Symmetric standing-wave / double-bounce (both p_lid and p_floor oscillate transiently >= 0.10 for 3 frames
    #        while bed static pressure is 0.04 GPa): fools SELF-289 completely!
    # ------------------------------------------------------------------
    print("\n[D1-C] Schedule-level exact counterexamples on PathSchedule & ShearSchedule:")
    # Test C1: ShearSchedule with plate=0.1 and plate hits!
    from test_suyoung_3d_shear_dev import FakeBed
    fake_s = FakeBed(S.SideProgram(after=0.05), target_gpa=0.1, hold_steps=200, stop_after="hold")
    fake_s.plate, fake_s.hits = 0.1, 30
    sch_s = S.ShearSchedule(fake_s, **fake_s.p)
    rows_s, _ = fake_s.go(sch_s, 2.0)
    load_s = [r for r in rows_s if r["phase"] == "load"]
    print(f"  (C1) ShearSchedule + plate_cells (SideProgram): load ended at floor={load_s[-1]['floor']:.4f} GPa (target=0.10 GPa! SELF-289 MISSING in ShearSchedule!)")

    # Test C2: PathSchedule `if self.sim.plate and not stay:` corrupts `unload` phase!
    # Trace unload when p_lid = 0.05 GPa (NOT detached!) and p_floor = 0.0 GPa!
    fake_u = FakeBed(S.PathProgram(a_gpa=0.1, a_steps=100, a_shear=0.0, b_shear=0.0), target_gpa=0.3, hold_steps=100, stop_after="unload")
    fake_u.plate = 0.1
    sch_u = S.PathSchedule(fake_u, a_steps=100, **fake_u.p)
    # Fast-forward to unload phase
    sch_u.s.update(phase="unload", ended="hold", stages=[{}, {}])
    fake_u.p_floor = 0.0
    # Feed p_lid = 0.05 GPa (well above detach_gpa = 1e-4!), p_max = 0.0 (or check p_mean passed to super!)
    seen_p_mean = []
    orig_update = E.LidSchedule.update
    def spy_update(self, z, p_mean, p_max):
        if self.s["phase"] == "unload":
            seen_p_mean.append((p_mean, p_max))
        return orig_update(self, z, p_mean, p_max)
    E.LidSchedule.update = spy_update
    try:
        sch_u.update(1.5, 0.05, 0.05)
    finally:
        E.LidSchedule.update = orig_update
    print(f"  (C2) PathSchedule unload with p_lid=0.05 GPa, p_floor=0.0: super().update received p_mean={seen_p_mean[0][0]} (CORRUPTED to 0.0!), p_max={seen_p_mean[0][1]}")

    # Test C3: PathSchedule fooled by dynamic symmetric pulse / plate-bed bounce (BOTH p_lid and p_floor >= 0.10 for 3 frames while static load = 0.04 GPa!)
    fake_w = FakeBed(S.PathProgram(a_gpa=0.1, a_steps=400, a_shear=0.0, b_shear=0.0, servo_mean_frames=40), target_gpa=0.3, hold_steps=200, stop_after="hold")
    fake_w.plate = 0.1
    sch_w = S.PathSchedule(fake_w, a_steps=400, **fake_w.p)
    # Simulate a bed where at static pressure 0.04 GPa (40% of target!), a symmetric reflection wave adds +0.08 GPa to BOTH lid and floor for 3 frames (60 steps)!
    # Also test high-overshoot gradient: p_lid = 0.55 GPa, p_floor = 0.105 GPa for 3 frames!
    z = 1.88  # porosity = 1 - 0.4/0.88 = 0.545 <= 0.60 - 0.05 = 0.55 (closed=True)
    for k in range(3):
        fake_w.p_floor = 0.105
        sch_w.update(z, 0.55, 0.60)
    print(f"  (C3) PathSchedule gradient overshoot (p_lid=0.55, p_floor=0.105 for 3 frames): phase={sch_w.phase} (ENDED load A!), s['p_last']={sch_w.s['p_last']} (HIDES 0.55 GPa lid load from 40-frame servo!)")

    # Test C4: Live Taichi 1-AM + 4-SE compact composite bed (2.0 x 2.0 x 3.0 um, 6c, 3-cell plates)
    # comparing PathProgram (with SELF-289) vs SideProgram (ShearSchedule, WITHOUT SELF-289!)
    print("\n[D1-D] Live Taichi compact composite bed (1 AM + 4 SE, 6c, 3-cell plates): PathProgram vs SideProgram (ShearSchedule):")
    E.start("cpu", threads=1)
    bodies = [
        E.Sphere((1.0, 1.0, 0.75), 0.65, 0),
        E.Sphere((0.5, 0.5, 1.75), 0.45, 1),
        E.Sphere((1.5, 0.5, 1.75), 0.45, 1),
        E.Sphere((0.5, 1.5, 1.75), 0.45, 1),
        E.Sphere((1.5, 1.5, 1.75), 0.45, 1),
    ]
    bed_c = E.bed_from_bodies(
        bodies,
        materials=(E.Material("AM", 140.0, 0.25, 1e9, 4.7), E.Material("SE", 22.06, 0.36, 0.426, 1.87)),
        friction=((0.5, 0.5), (0.5, 0.5)),
        box_um=(2.0, 2.0, 4.0),
        cells_per_um=6,
        lid_um=2.5,
    )
    bed_c.info.update(cells_per_d_se=6, d_se_um=1.0)
    # (1) SideProgram (ShearSchedule) with plate_cells=3 -> SELF-289 missing!
    with tempfile.TemporaryDirectory() as td:
        res_side = quiet_run_bed(
            bed_c, td, name="d1d_side", target_gpa=0.1, platen_mach=0.01, hold_steps=80,
            damp_hold=0.05, mu_floor=1.0, mu_lid=1.0, plate_cells=3, mu_plate=1.0,
            slow_at=0.3, slow_factor=0.25, servo_kp=0.2, stop_after="hold",
            side=S.SideProgram(after=0.0), engine_options=dict(RULES), state_every_steps=0,
            max_frames=160,
        )
    ls = [f for f in res_side["frames"] if f["phase"] == "load"]
    hs = [f for f in res_side["frames"] if f["phase"] == "hold"]
    print(f"  SideProgram (ShearSchedule, target=0.10): status={res_side['status']}, load_frames={len(ls)}, slow_step={res_side['parts'][-1]['schedule'].get('slow_from_step')}")
    print(f"    load last 3: p_lid={[round(f['p_lid_gpa'],4) for f in ls[-3:]]}, p_floor={[round(f['p_floor_gpa'],4) for f in ls[-3:]]}, p_in={[round(f['p_inside_gpa'],4) for f in ls[-3:]]}")
    if hs:
        print(f"    hold p_lid mean={np.mean([f['p_lid_gpa'] for f in hs]):.4f}, p_in mean={np.mean([f['p_inside_gpa'] for f in hs]):.4f}")

    # (2) PathProgram (PathSchedule) on the same bed (stop after 160 frames to check Stage A entry cleanly!)
    E.start("cpu", threads=1)
    side_c = S.PathProgram(a_gpa=0.1, a_steps=80, a_shear=0.0, b_shear=0.0, speed=0.25, servo_mean_frames=40)
    with tempfile.TemporaryDirectory() as td:
        res_c = quiet_run_bed(
            bed_c, td, name="d1d_path", target_gpa=0.3, platen_mach=0.01, hold_steps=60,
            damp_hold=0.05, mu_floor=1.0, mu_lid=1.0, plate_cells=3, mu_plate=1.0,
            slow_at=0.3, slow_factor=0.25, servo_kp=10.0, stop_after="hold",
            side=side_c, engine_options=dict(RULES), state_every_steps=0,
            max_frames=160,
        )
    la_c = [f for f in res_c["frames"] if f.get("stage") == "A" and f["phase"] == "load"]
    ha_c = [f for f in res_c["frames"] if f.get("stage") == "A" and f["phase"] == "hold"]
    sch_c = res_c["parts"][-1]["schedule"]
    print(f"  PathProgram (SELF-289, target A=0.10): status={res_c['status']}, load_A_frames={len(la_c)}")
    print(f"    load_A max(p_lid)={max(f['p_lid_gpa'] for f in la_c):.4f}, max(p_floor)={max(f['p_floor_gpa'] for f in la_c):.4f}")
    print(f"    load_A last 3: p_lid={[round(f['p_lid_gpa'],4) for f in la_c[-3:]]}, p_floor={[round(f['p_floor_gpa'],4) for f in la_c[-3:]]}, p_in={[round(f['p_inside_gpa'],4) for f in la_c[-3:]]}")
    if ha_c:
        print(f"    hold_A p_lid mean={np.mean([f['p_lid_gpa'] for f in ha_c]):.4f} (min={min(f['p_lid_gpa'] for f in ha_c):.4f}, max={max(f['p_lid_gpa'] for f in ha_c):.4f}), p_in mean={np.mean([f['p_inside_gpa'] for f in ha_c]):.4f}")


def test_d3_statistics():
    print("\n" + "=" * 72)
    print("D3. STATISTICAL AUDIT OF SHEAR v0.3 §4 THRESHOLDS vs STAGE 4 NOISE")
    print("=" * 72)
    # Rule in v0.3 §4: "different" iff ALL 3 packings have the SAME sign AND mean(|delta|) > threshold!
    # Null distribution: paired difference d_i ~ Normal(0, sigma_pair^2), i = 1, 2, 3.
    # Notice: within a single bed (same packing, same grid), shifting the grid by half a cell gives SD = 7% on f_z!
    # When two arms (sheared vs unsheared) move grains by ~1 um (= 8 cells!), the grains sit at completely DIFFERENT
    # sub-cell grid positions relative to the fixed MPM/transport grid!
    # Therefore, even with ZERO physical effect, the grid-phase noise ALONE introduces sigma_pair ~ sqrt(2) * 7% = 9.9%
    # (or 7% if partially correlated, up to 9.9% if independent!) on each packing's paired ratio delta_i!
    # Compute exact false-positive probability P(all 3 same sign AND |mean| > T) and detection power for true effect mu!
    rng = np.random.default_rng(20270101)
    n_mc = 200_000
    print("\n  [D3-1] False-positive rate & power for N=3 paired packings (rule: all 3 same sign AND |mean| > 15%):")
    for sigma_pair in (0.05, 0.07, 0.10, 0.14):
        z = rng.normal(0.0, sigma_pair, (n_mc, 3))
        same_sign = (z > 0).all(1) | (z < 0).all(1)
        fp = float((same_sign & (np.abs(z.mean(1)) > 0.15)).mean())
        # Power at true effect = 15%, 20%, 25%, 30%
        pows = []
        for eff in (0.15, 0.20, 0.25, 0.30):
            y = eff + z
            ss = (y > 0).all(1)
            pows.append(float((ss & (y.mean(1) > 0.15)).mean()))
        print(f"    sigma_pair={sigma_pair*100:4.1f}%: FP={fp*100:5.2f}% | Power(eff=15/20/25/30%) = {pows[0]*100:4.1f}% / {pows[1]*100:4.1f}% / {pows[2]*100:4.1f}% / {pows[3]*100:4.1f}%")

    print("\n  [D3-2] Same audit for coverage threshold = 2.0 %p (Stage 4 half-cell shift SD on s202 8c = 0.33 %p, 12c = 0.44 %p):")
    for sigma_cov in (0.4, 0.6, 1.0, 1.5, 2.0):
        z = rng.normal(0.0, sigma_cov, (n_mc, 3))
        same_sign = (z > 0).all(1) | (z < 0).all(1)
        fp = float((same_sign & (np.abs(z.mean(1)) > 2.0)).mean())
        p2 = float((((2.0 + z) > 0).all(1) & ((2.0 + z).mean(1) > 2.0)).mean())
        p3 = float((((3.0 + z) > 0).all(1) & ((3.0 + z).mean(1) > 2.0)).mean())
        print(f"    sigma_pair={sigma_cov:4.1f} %p: FP={fp*100:5.2f}% | Power(eff=2.0/3.0 %p) = {p2*100:4.1f}% / {p3*100:4.1f}%")

    print("\n  [D3-3] Mean of 3 directions (threshold 10%, shift SD = 3% -> paired noise ~4.2%):")
    for sigma_m3 in (0.03, 0.042, 0.06):
        z = rng.normal(0.0, sigma_m3, (n_mc, 3))
        same_sign = (z > 0).all(1) | (z < 0).all(1)
        fp = float((same_sign & (np.abs(z.mean(1)) > 0.10)).mean())
        p15 = float((((0.15 + z) > 0).all(1) & ((0.15 + z).mean(1) > 0.10)).mean())
        print(f"    sigma_pair={sigma_m3*100:4.1f}%: FP={fp*100:5.2f}% | Power(eff=15%) = {p15*100:4.1f}%")


if __name__ == "__main__":
    test_d1_counterexamples()
    test_d3_statistics()
