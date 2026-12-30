#!/usr/bin/env python3
"""Independent Probe B: B1 (4 arms equivalence + README COMMON audit),
B2 (Resume invariance at every cut point + sneaky-change refusal + edge cases),
B3 (Load sag direction & quantitative Stage 5 preregistration tolerance).
"""
import io
import json
import math
import os
import signal
import sys
import tempfile
from contextlib import redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest import mock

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


def make_toy_bed():
    """Compact composite bed (3 AM + ~14 SE at 4 cells/um) for fast multi-arm & sag tests."""
    mat_am = E.material_am()
    mat_se = E.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    return E.bed_from_packing(
        cells_per_d_se=4, seed=101, lx_um=3.8, ly_um=3.8, lz_um=3.0,
        d_am_um=1.8, n_am_target=3, mu_am_am=0.5, mu_am_se=0.5, mu_se_se=0.5,
        materials=(mat_am, mat_se),
    )


def probe_b1_common_and_four_arms():
    section("B1. README COMMON arithmetic audit & 4-arm equivalence (fresh vs branched)")
    # 1. Audit README COMMON parameters analytically (without running full 8-cell registered bed!)
    mat_am = E.material_am()
    mat_se = E.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    c_p_am = E.wave_speeds(mat_am)[0]
    c_p_se = E.wave_speeds(mat_se)[0]
    # Use a tiny dummy bed with same lx=20, d_se=1, cells_per_d_se=8 to query exact clock()
    clk_a = E.old.compute_3way_physical_clock_schedule(
        am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=8,
        e_se_gpa=mat_se.e_gpa, nu_se=mat_se.nu, e_am_gpa=mat_am.e_gpa, nu_am=mat_am.nu,
        platen_mach=0.01, hold_steps=140000, max_unload_steps=16000,
        detach_frames=20, detach_extra_steps=500, substeps_per_frame=20, dens_gen="lab20261014",
    )
    clk_b = E.old.compute_3way_physical_clock_schedule(
        am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=8,
        e_se_gpa=mat_se.e_gpa, nu_se=mat_se.nu, e_am_gpa=mat_am.e_gpa, nu_am=mat_am.nu,
        platen_mach=0.01, hold_steps=14000, max_unload_steps=16000,
        detach_frames=20, detach_extra_steps=500, substeps_per_frame=20, dens_gen="lab20261014",
    )
    dt = float(min(E.s3d.compute_cfl_dt_3d(m.e_gpa, m.nu, 1.0 / (20 * 8), rho=m.rho, cfl=0.20)["dt"] for m in (mat_am, mat_se)))
    v_wall = clk_a["v_wall"]
    v_slow = 0.25 * v_wall
    v_side = 0.25 * v_wall
    a_steps_eff = clk_a["hold_steps_eff"]
    b_steps_eff = clk_b["hold_steps_eff"]
    firm = mat_am.rho * c_p_am * 10.0 * v_slow / 0.1
    firm_limit = 2 * 40 - 1
    h_max_a_um = a_steps_eff * v_side * dt * 20.0 / 1.0  # for a_shear = 1.0
    h_max_b_um = b_steps_eff * v_side * dt * 20.0 / 0.1  # for b_shear = 0.1
    # Check Rayleigh damping per-step with vs without 3-cell plates (lz=18 um, plate=3/8=0.375 um each -> 2*plate=0.75 um)
    damp_no_plate = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p_se, 18.0 / 20.0, dt)
    damp_with_plate = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p_se, (18.0 + 0.75) / 20.0, dt)
    print("README COMMON audit (cells=8, lx=20 um, sigma_y_se=0.426, mach=0.01, slow_factor=0.25, servo_kp=10, mean=40):")
    print(f"  dt={dt:.6e}, v_wall={v_wall:.6f}, v_slow=v_side={v_slow:.6f}")
    print(f"  a_steps_eff={a_steps_eff} (opt 140000), b_steps_eff={b_steps_eff} (opt 14000)")
    print(f"  firm={firm:.3f} vs SERVO_TOO_FIRM limit (2*40-1)={firm_limit} -> {'OK' if firm < firm_limit else 'REFUSED'}")
    print(f"  STAGE_TOO_SHORT max bed height: Stage A (shear=1.0) <= {h_max_a_um:.3f} um; Stage B (shear=0.1) <= {h_max_b_um:.3f} um")
    print(f"  NOTE: At start (lz=18 um > {h_max_a_um:.2f} um), FRESH Arm 2 from step 0 would be REFUSED by STAGE_TOO_SHORT!")
    print(f"  Rayleigh damp_hold=0.05 per_step: no_plate={damp_no_plate:.6e}, with_plate(H+2*plate)={damp_with_plate:.6e} (ratio={damp_with_plate/damp_no_plate:.4f})")

    # 2. Run all 4 arms on toy bed: compare Arm 2 & 4 branched vs fresh, and inspect settings/damping/colours across all 4 arms!
    bed = make_toy_bed()
    print(f"\nToy composite bed: n_am={bed.info['n_am']}, n_se={bed.info['n_se']}, por0={bed.info['porosity_start']:.4f}, z_lid0-z_floor={(bed.z_lid0-bed.z_floor)*bed.lx_um:.3f} um")
    common = dict(
        target_gpa=0.3, platen_mach=0.02, hold_steps=800, damp_hold=0.05,
        slow_at=0.3, slow_factor=0.25, servo_kp=5.0,
        mu_floor=1.0, mu_lid=1.0, plate_cells=3, state_every_steps=0,
        engine_options=dict(RULES, transfer="double", list_fraction=1.0),
    )
    # Choose a_steps long enough that FRESH Arm 2 is also accepted at z_lid0 so we can test fresh vs branched bit-for-bit!
    side_base = S.PathProgram(a_gpa=0.1, a_steps=3000, a_shear=0.0, b_shear=0.0, speed=0.25, servo_mean_frames=20)
    side_low = replace(side_base, a_shear=0.08)
    side_high = replace(side_base, b_shear=0.03)

    with tempfile.TemporaryDirectory() as d:
        def run_arm(name, mu_plate, side, resume=None, allow_change=None):
            E.start("cpu", threads=1)
            rec = quiet_run_bed(bed, d, name=name, mu_plate=mu_plate, side=side, resume=resume, allow_change=allow_change, **common)
            if rec["status"] != "OK":
                print(f"  [WARN] arm {name} status={rec['status']} exit={rec['exit_code']}")
            return rec

        r_smooth = run_arm("smooth", 0.0, side_base)
        r_rough = run_arm("rough", 1.0, side_base)
        r_low_branch = run_arm("low_br", 1.0, side_low, resume=Path(d) / "rough.part1.state_end_load_A.npz", allow_change="arm 2")
        r_low_fresh = run_arm("low_fr", 1.0, side_low)
        r_high_branch = run_arm("high_br", 1.0, side_high, resume=Path(d) / "rough.part1.state_end_load_B.npz", allow_change="arm 4")
        r_high_fresh = run_arm("high_fr", 1.0, side_high)

        f_low_br = E.read_frames(Path(d) / "low_br.json")
        f_low_fr = E.read_frames(Path(d) / "low_fr.json")
        f_high_br = E.read_frames(Path(d) / "high_br.json")
        f_high_fr = E.read_frames(Path(d) / "high_fr.json")

        # Compare receipt metadata across Arm 1 (smooth) and Arm 3 (rough)
        s1 = r_smooth["parts"][-1]
        s3 = r_rough["parts"][-1]
        diff_keys = [k for k in sorted(set(s1["settings"]) | set(s3["settings"])) if s1["settings"].get(k) != s3["settings"].get(k)]
        print(f"  Arm 1 (smooth) vs Arm 3 (rough) differing settings keys: {diff_keys}")
        print(f"  Arm 1 vs Arm 3 n_colours: {s1['n_colours']} vs {s3['n_colours']}; damping_per_step equal? {s1['damping_per_step'] == s3['damping_per_step']}; v_wall equal? {s1['v_wall'] == s3['v_wall']}")

        # Check bit-for-bit equality: branched vs fresh
        low_eq = (f_low_br == f_low_fr)
        high_eq = (f_high_br == f_high_fr)
        print(f"  Arm 2 (low) branched vs fresh: frames count {len(f_low_br)} vs {len(f_low_fr)}, EXACT EQUAL = {low_eq}")
        print(f"  Arm 4 (high) branched vs fresh: frames count {len(f_high_br)} vs {len(f_high_fr)}, EXACT EQUAL = {high_eq}")
        if not low_eq:
            for idx, (a, b) in enumerate(zip(f_low_br, f_low_fr)):
                if a != b:
                    diffs = {k: (a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)}
                    print(f"    low first diff at frame {idx} (step {a.get('steps')}): {diffs}")
                    break
        if not high_eq:
            for idx, (a, b) in enumerate(zip(f_high_br, f_high_fr)):
                if a != b:
                    diffs = {k: (a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)}
                    print(f"    high first diff at frame {idx} (step {a.get('steps')}): {diffs}")
                    break

        # Print stage summaries & load_B lengths across the 4 arms
        print("\n  4-arm stage summary (toy bed):")
        for tag, rec in [("Arm1 smooth", r_smooth), ("Arm2 low", r_low_branch), ("Arm3 rough", r_rough), ("Arm4 high", r_high_branch)]:
            st = rec["parts"][-1]["schedule"]["stages"]
            fr_all = E.read_frames(Path(d) / f"{rec['name']}.json")
            end_a = [r for r in fr_all if (r.get("stage"), r["phase"]) == ("A", "hold")][-1]
            end_b = [r for r in fr_all if (r.get("stage"), r["phase"]) == ("B", "hold")][-1]
            print(
                f"  {tag:12s}: loadA={st[0]['load_steps']:5d} stA={st[0]['steps']:4d} (p={st[0]['p_mean_gpa']:.4f}, sh={st[0]['shear']:.4f}, porA={end_a['porosity']:.4f}) | "
                f"loadB={st[1]['load_steps']:5d} stB={st[1]['steps']:4d} (p={st[1]['p_mean_gpa']:.4f}, sh={st[1]['shear']:.4f}, porB={end_b['porosity']:.4f}, phiB={end_b['solid_fraction']:.4f})"
            )


def probe_b2_resume_all_cuts_and_sneaky():
    section("B2. Resume invariance (every phase + mid-frame shear + frame_steps==n + extend Stage B) & sneaky changes")
    mat_se = E.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    bed = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), 0)], materials=(mat_se,), friction=np.array([[0.5]]), box_um=(1.0, 1.0, 1.2), cells_per_um=4, lid_um=1.10)
    bed.info.update(cells_per_d_se=4, d_se_um=1.0)
    # Choose a_shear & b_shear that end MID-FRAME (not on 20-step boundary) and servo_mean_frames=5!
    side = S.PathProgram(a_gpa=0.1, a_steps=160, a_shear=0.043, b_shear=0.017, speed=1.5, servo_mean_frames=5)
    ask = dict(
        target_gpa=0.25, platen_mach=0.01, hold_steps=120, damp_hold=0.05,
        slow_at=0.3, slow_factor=0.25, servo_kp=2.0,
        mu_floor=1.0, mu_lid=1.0, plate_cells=3, mu_plate=1.0, side=side,
        state_every_steps=0, engine_options=dict(RULES, transfer="double"),
    )

    with tempfile.TemporaryDirectory() as d:
        def go(name, **kw):
            E.start("cpu", threads=1)
            return quiet_run_bed(bed, d, name=name, **{**ask, **kw})

        whole = go("whole")
        rows = E.read_frames(Path(d) / "whole.json")
        # Locate exact step indices of every phase & mid-frame shear end!
        st_a_frames = [r for r in rows if (r.get("stage"), r["phase"]) == ("A", "hold")]
        st_b_frames = [r for r in rows if (r.get("stage"), r["phase"]) == ("B", "hold")]
        load_b_frames = [r for r in rows if (r.get("stage"), r["phase"]) == ("B", "load")]

        # Find which frame in Stage A has shear ending mid-frame (side_v goes to 0 at end of that frame, while lid_shear increased in that frame!)
        mid_end_a = None
        for i in range(1, len(st_a_frames)):
            if st_a_frames[i]["lid_shear"][0] > st_a_frames[i - 1]["lid_shear"][0] and st_a_frames[i]["side_v"][0] == 0.0:
                mid_end_a = st_a_frames[i]
                break
        active_a = next(r for r in st_a_frames if r["side_v"][0] > 0.0)
        post_a = next(r for r in st_a_frames if r["side_v"][0] == 0.0 and r["lid_shear"][0] > 0.0 and r is not mid_end_a)
        active_b = next(r for r in st_b_frames if r["side_v"][0] > 0.0)

        print(f"Reference run: {len(rows)} frames, final step={rows[-1]['steps']}")
        print(f"  Stage A starts after step {st_a_frames[0]['steps']-20}, active shear frame end={active_a['steps']}, mid-frame shear end={mid_end_a['steps'] if mid_end_a else None}, post-shear frame end={post_a['steps']}")
        print(f"  Load B first frame end={load_b_frames[0]['steps']}, Stage B active shear frame end={active_b['steps']}")

        # Test cuts via SIGTERM inside PathSchedule.move at 7 critical positions!
        # Note: in Engine.run, move() runs BEFORE substep(); if os.kill(SIGTERM) runs inside move() when sim.steps == target_step,
        # that step STILL executes (because halt is checked at start of loop), so the loop exits AFTER sim.steps == target_step + 1!
        # Specifically: if a frame has steps [S+1 .. S+20]:
        #   - kill when sim.steps == S+10 -> executes step S+11, exits with frame_steps == 11 (mid-frame)
        #   - kill when sim.steps == S+19 -> executes step S+20, exits loop with frame_steps == 20 AND came=[15] -> frame_steps == n !!
        cuts = [
            ("1_mid_load_A", st_a_frames[0]["steps"] - 27),
            ("2_mid_stageA_active_shear", active_a["steps"] - 11),
            ("3_mid_stageA_shear_end_frame_early", (mid_end_a["steps"] - 18) if mid_end_a else active_a["steps"] - 5),
            ("4_mid_stageA_shear_end_frame_late", (mid_end_a["steps"] - 3) if mid_end_a else active_a["steps"] - 2),
            ("5_mid_stageA_post_shear", post_a["steps"] - 9),
            ("6_mid_load_B", load_b_frames[0]["steps"] - 9),
            ("7_mid_stageB_active_shear", active_b["steps"] - 10),
            ("8_LAST_SUBSTEP_OF_FRAME_stageA_shear", active_a["steps"] - 1),
        ]

        move_orig = S.PathSchedule.move
        for cname, kill_step in cuts:
            fired = [False]
            saved_fsteps = [None]

            def cut_move(sch, z, v, _ks=kill_step, _f=fired, _sf=saved_fsteps):
                if not _f[0] and sch.sim.steps == _ks:
                    _f[0] = True
                    os.kill(os.getpid(), signal.SIGTERM)
                out = move_orig(sch, z, v)
                _sf[0] = sch.sim.frame_steps + 1
                return out

            with mock.patch.object(S.PathSchedule, "move", cut_move):
                r1 = go(cname)
            r2 = go(cname, resume=Path(d) / r1["go_on_from"])
            again = E.read_frames(Path(d) / f"{cname}.json")
            exact = (again == rows)
            first_diff = None
            if not exact:
                for idx, (a, b) in enumerate(zip(rows, again)):
                    if a != b:
                        first_diff = (idx, a.get("steps"), {k: (a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)})
                        break
                if first_diff is None and len(rows) != len(again):
                    first_diff = ("len_mismatch", len(rows), len(again))
            # Check physics equality at final frame too
            phys_keys = ("lid_height_um", "porosity", "solid_fraction", "p_lid_gpa", "p_inside_gpa", "shear_lid_gpa", "lid_shear", "bed_shear", "e_elastic", "d_plastic")
            final_phys_eq = all(rows[-1][k] == again[-1][k] for k in phys_keys)
            print(
                f"  cut {cname:38s}: stopped_step={r1['parts'][-1]['last_step']:4d} (fsteps={saved_fsteps[0]:2d}), "
                f"EXACT_ALL_FRAMES={str(exact):5s}, FINAL_PHYS_EQ={str(final_phys_eq):5s}"
            )
            if first_diff is not None:
                print(f"      FIRST DIFF: frame_idx={first_diff[0]} step={first_diff[1]} -> {first_diff[2]}")

        # Test #9a: EXTENDING Stage B (longer=True) with servo_mean_frames=5!
        # Compare straight hold_steps=200 vs hold_steps=120 resumed to hold_steps=200 (non-multiple-of-20 b_steps_eff=99)!
        r_long_straight = go("long_straight", hold_steps=200)
        f_long_straight = E.read_frames(Path(d) / "long_straight.json")
        r_long_ext = go("long_ext", hold_steps=200, resume=Path(d) / "whole.part1.state_end_stage_B.npz", allow_change="extend B")
        f_long_ext = E.read_frames(Path(d) / "long_ext.json")
        ext_eq = (f_long_straight == f_long_ext)
        print(f"\n  cut 9a_EXTEND_STAGE_B (hold_steps 120->200, non-mult-20 eff=99, mean=5): EXACT_ALL_FRAMES={ext_eq}")
        if not ext_eq:
            for idx, (a, b) in enumerate(zip(f_long_straight, f_long_ext)):
                if a != b:
                    diffs = {k: (a.get(k), b.get(k)) for k in ("steps", "lid_v", "lid_height_um", "p_lid_gpa", "p_inside_gpa", "porosity") if a.get(k) != b.get(k)}
                    print(f"      FIRST DIFF at frame {idx} (step {a['steps']}): {diffs}")
                    break
            print(
                f"      Final frame diff: h_straight={f_long_straight[-1]['lid_height_um']:.6f} vs h_ext={f_long_ext[-1]['lid_height_um']:.6f}, "
                f"p_lid={f_long_straight[-1]['p_lid_gpa']:.5f} vs {f_long_ext[-1]['p_lid_gpa']:.5f}, "
                f"p_mean_B={r_long_straight['parts'][-1]['schedule']['stages'][1]['p_mean_gpa']:.5f} vs {r_long_ext['parts'][-1]['schedule']['stages'][1]['p_mean_gpa']:.5f}"
            )

        # Test #9b: PURE p_last EMA reset bug — choose hold_steps so hold_steps_eff IS an EXACT multiple of 20!
        # Find hold_steps whose hold_steps_eff == 100 and 200 (exact multiples of 20!)
        bed_p = S.with_plates(bed, 3, mu=1.0, lid_v=0.0)
        h100 = next(h for h in range(80, 200) if S.clock(bed_p, platen_mach=0.01, hold_steps=h)["hold_steps_eff"] == 100)
        h200 = next(h for h in range(160, 400) if S.clock(bed_p, platen_mach=0.01, hold_steps=h)["hold_steps_eff"] == 200)
        r_m20_half = go("m20_half", hold_steps=h100)
        r_m20_full = go("m20_full", hold_steps=h200)
        r_m20_ext = go("m20_ext", hold_steps=h200, resume=Path(d) / "m20_half.part1.state_end_stage_B.npz", allow_change="extend B exact mult20")
        f_m20_full = E.read_frames(Path(d) / "m20_full.json")
        f_m20_ext = E.read_frames(Path(d) / "m20_ext.json")
        m20_eq = (f_m20_full == f_m20_ext)
        print(f"  cut 9b_EXTEND_STAGE_B_EXACT_MULT20 (eff 100->200, opt {h100}->{h200}, mean=5): EXACT_ALL_FRAMES={m20_eq}")
        if not m20_eq:
            with np.load(Path(d) / "m20_half.part1.state_end_stage_B.npz", allow_pickle=False) as st:
                saved_p_last = json.loads(str(st["schedule"]))["p_last"]
            for idx, (a, b) in enumerate(zip(f_m20_full, f_m20_ext)):
                if a != b:
                    diffs = {k: (a.get(k), b.get(k)) for k in ("steps", "lid_v", "lid_height_um", "p_lid_gpa", "p_inside_gpa", "porosity") if a.get(k) != b.get(k)}
                    print(f"      saved p_last at end_stage_B (raw last frame p_lid={f_m20_full[idx-1]['p_lid_gpa']:.6f}) = {saved_p_last:.6f}")
                    print(f"      FIRST DIFF at frame {idx} (step {a['steps']}, SAME step count!): {diffs}")
                    break
            print(
                f"      Final frame diff: h_full={f_m20_full[-1]['lid_height_um']:.6f} vs h_ext={f_m20_ext[-1]['lid_height_um']:.6f}, "
                f"p_lid={f_m20_full[-1]['p_lid_gpa']:.5f} vs {f_m20_ext[-1]['p_lid_gpa']:.5f}, "
                f"p_mean_B={r_m20_full['parts'][-1]['schedule']['stages'][1]['p_mean_gpa']:.5f} vs {r_m20_ext['parts'][-1]['schedule']['stages'][1]['p_mean_gpa']:.5f}"
            )

        # Test sneaky config changes WITHOUT --allow-change at end_load_A (and STAGE_IS_OVER WITH --allow-change at end_load_B)
        print("\n  Sneaky-change refusal audit on resume (WITHOUT --allow-change, resuming from end_load_A):")
        st_load_a = Path(d) / "whole.part1.state_end_load_A.npz"
        sneaky_cases = [
            ("mu_floor", dict(mu_floor=0.9)),
            ("mu_lid", dict(mu_lid=0.9)),
            ("mu_plate", dict(mu_plate=0.9)),
            ("plate_cells", dict(plate_cells=2)),
            ("a_gpa", dict(side=replace(side, a_gpa=0.11))),
            ("a_steps", dict(side=replace(side, a_steps=180))),
            ("a_shear", dict(side=replace(side, a_shear=0.05))),
            ("b_shear", dict(side=replace(side, b_shear=0.02))),
            ("stage_speed", dict(side=replace(side, speed=1.6))),
            ("shear_angle", dict(side=replace(side, angle_deg=45.0))),
            ("servo_mean_frames", dict(side=replace(side, servo_mean_frames=6))),
            ("servo_kp", dict(servo_kp=2.5)),
            ("slow_at", dict(slow_at=0.4)),
            ("slow_factor", dict(slow_factor=0.3)),
            ("damp_hold", dict(damp_hold=0.04)),
            ("target_gpa", dict(target_gpa=0.26)),
            ("hold_steps", dict(hold_steps=140)),
            ("platen_mach", dict(platen_mach=0.012)),
            ("transfer", dict(engine_options=dict(RULES, transfer="single"))),
        ]
        n_refused = 0
        for idx, (label, ov) in enumerate(sneaky_cases):
            try:
                go(f"sneaky_{idx}", resume=st_load_a, **ov)
                print(f"    [LEAK!] {label:20s}: ACCEPTED without --allow-change!")
            except E.Refused as exc:
                n_refused += 1
                code = str(exc).split(":")[0]
                print(f"    [OK]    {label:20s}: REFUSED ({code})")
        print(f"  Summary: {n_refused}/{len(sneaky_cases)} sneaky changes refused without --allow-change.")

        # Test finished stage protection WITH --allow-change at end_load_B
        st_load_b = Path(d) / "whole.part1.state_end_load_B.npz"
        print("\n  Finished Stage A protection WITH --allow-change='force' at end_load_B:")
        for idx, (label, ov) in enumerate([
            ("a_gpa", dict(side=replace(side, a_gpa=0.11))),
            ("a_steps", dict(side=replace(side, a_steps=180))),
            ("a_shear", dict(side=replace(side, a_shear=0.05))),
            ("stage_speed (affects B too)", dict(side=replace(side, speed=1.6))),
            ("servo_mean_frames (affects B)", dict(side=replace(side, servo_mean_frames=6))),
            ("mu_plate (affects B)", dict(mu_plate=0.5)),
        ]):
            try:
                go(f"postA_{idx}", resume=st_load_b, allow_change="force", max_frames=1, **ov)
                print(f"    [ALLOWED w/ reason] {label:32s}: accepted (recorded in receipt.changed)")
            except E.Refused as exc:
                print(f"    [REFUSED even w/ reason] {label:27s}: {str(exc).split(':')[0]}")


def probe_b3_load_sag_direction():
    section("B3. Load sag direction & sensitivity on composite bed (0.1 GPa Stage A -> 0.3 GPa Stage B)")
    bed = make_toy_bed()
    common = dict(
        target_gpa=0.3, platen_mach=0.02, hold_steps=400, damp_hold=0.05,
        slow_at=0.3, slow_factor=0.25,
        mu_floor=1.0, mu_lid=1.0, plate_cells=3, mu_plate=1.0, state_every_steps=0,
        engine_options=dict(RULES, transfer="double", list_fraction=1.0),
    )
    # Run rough once to get shared end_load_A, then sweep Stage A speed & servo_kp at fixed a_shear=0.12
    # (and fixed total stage A duration = 4500 steps so slower shear 0.5x v_slow still fits inside stage A!)
    with tempfile.TemporaryDirectory() as d:
        base_side = S.PathProgram(a_gpa=0.1, a_steps=4500, a_shear=0.0, b_shear=0.0, speed=0.25, servo_mean_frames=20)
        E.start("cpu", threads=1)
        r0 = quiet_run_bed(bed, d, name="ref0", servo_kp=5.0, side=base_side, **common)
        st_a0 = Path(d) / "ref0.part1.state_end_load_A.npz"
        f0 = E.read_frames(Path(d) / "ref0.json")
        a0 = [r for r in f0 if (r.get("stage"), r["phase"]) == ("A", "hold")]
        b0 = [r for r in f0 if (r.get("stage"), r["phase"]) == ("B", "hold")]
        print(
            f"  {'no_shear (kp=5)':26s}: pA_lid={np.mean([r['p_lid_gpa'] for r in a0]):.4f} pA_in={np.mean([r['p_inside_gpa'] for r in a0]):.4f} "
            f"porA_end={a0[-1]['porosity']:.4f} phiA_end={a0[-1]['solid_fraction']:.4f} | "
            f"loadB={r0['parts'][-1]['schedule']['stages'][1]['load_steps']:4d} porB_end={b0[-1]['porosity']:.4f} phiB_end={b0[-1]['solid_fraction']:.4f}"
        )

        # Sweep shear speed (relative to v_slow=0.25*v_wall: 4x, 2x, 1x, 0.5x) and firmer servo (kp=10, mean=40)
        configs = [
            ("sh=0.12 spd=4x_slow kp=5", 1.00, 5.0, 20),
            ("sh=0.12 spd=2x_slow kp=5", 0.50, 5.0, 20),
            ("sh=0.12 spd=1x_slow kp=5", 0.25, 5.0, 20),
            ("sh=0.12 spd=0.5x_slow kp=5", 0.125, 5.0, 20),
            ("sh=0.12 spd=1x_slow kp=10m40", 0.25, 10.0, 40),
            ("sh=0.12 spd=0.5x kp=10m40", 0.125, 10.0, 40),
        ]
        for idx, (label, spd, kp, mf) in enumerate(configs):
            E.start("cpu", threads=1)
            sd = S.PathProgram(a_gpa=0.1, a_steps=4500, a_shear=0.12, b_shear=0.0, speed=spd, servo_mean_frames=mf)
            rr = quiet_run_bed(bed, d, name=f"sag_{idx}", servo_kp=kp, side=sd, resume=st_a0, allow_change="sag sweep", **common)
            ff = E.read_frames(Path(d) / f"sag_{idx}.json")
            af = [r for r in ff if (r.get("stage"), r["phase"]) == ("A", "hold")]
            bf = [r for r in ff if (r.get("stage"), r["phase"]) == ("B", "hold")]
            # Also mean pressure ONLY during active shearing frames vs entire Stage A
            sh_fr = [r for r in af if r["side_v"][0] > 0.0]
            p_sh = np.mean([r["p_lid_gpa"] for r in sh_fr]) if sh_fr else float("nan")
            pi_sh = np.mean([r["p_inside_gpa"] for r in sh_fr]) if sh_fr else float("nan")
            stA = rr["parts"][-1]["schedule"]["stages"][0]
            stB = rr["parts"][-1]["schedule"]["stages"][1]
            print(
                f"  {label:26s}: pA_lid={stA['p_mean_gpa']:.4f} (active={p_sh:.4f}, in={pi_sh:.4f}, low={stA['p_low_gpa']:.4f}) "
                f"porA_end={af[-1]['porosity']:.4f} phiA_end={af[-1]['solid_fraction']:.4f} | "
                f"loadB={stB['load_steps']:4d} porB_end={bf[-1]['porosity']:.4f} phiB_end={bf[-1]['solid_fraction']:.4f}"
            )


if __name__ == "__main__":
    probe_b2_resume_all_cuts_and_sneaky()
    probe_b1_common_and_four_arms()
    probe_b3_load_sag_direction()
    print("\nPROBE B COMPLETE.", flush=True)
