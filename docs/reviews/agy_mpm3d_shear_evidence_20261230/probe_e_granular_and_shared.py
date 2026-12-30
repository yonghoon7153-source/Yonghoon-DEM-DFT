#!/usr/bin/env python3
"""Independent Probe E: Clean granular-bed shear transfer (at true compacted 0.10 & 0.30 GPa)
and shared-plate-colour (n_colours=(3, 13, 1)) load balance at true compacted 0.25 GPa.
"""
import io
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

mat_am = E.material_am()
mat_se = E.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
bed = E.bed_from_packing(
    cells_per_d_se=4, seed=101, lx_um=3.8, ly_um=3.8, lz_um=3.0,
    d_am_um=1.8, n_am_target=3, mu_am_am=0.5, mu_am_se=0.5, mu_se_se=0.5,
    materials=(mat_am, mat_se),
)

print("1) Granular bed (3 AM + 13 SE, mu_plate=1.0, plate_cells=3) shear transfer via PathProgram (0.10 & 0.30 GPa):", flush=True)
with tempfile.TemporaryDirectory() as d:
    side = S.PathProgram(a_gpa=0.1, a_steps=2600, a_shear=0.10, b_shear=0.05, speed=0.25, servo_mean_frames=20)
    E.start("cpu", threads=1)
    with redirect_stdout(io.StringIO()):
        rec = S.run_bed(
            bed, d, name="gran", target_gpa=0.3, platen_mach=0.02,
            hold_steps=1600, damp_hold=0.05, slow_at=0.3, slow_factor=0.25, servo_kp=5.0,
            mu_floor=1.0, mu_lid=1.0, plate_cells=3, mu_plate=1.0, side=side,
            state_every_steps=0, engine_options=dict(RULES, transfer="double", list_fraction=1.0),
        )
    fr = E.read_frames(Path(d) / "gran.json")
    for st in ("A", "B"):
        sub = [r for r in fr if (r.get("stage"), r["phase"]) == (st, "hold")]
        # Start and end of stage
        idx0 = fr.index(sub[0]) - 1
        r0, r1 = fr[idx0], sub[-1]
        d_ls = r1["lid_shear"][0] - r0["lid_shear"][0]
        d_bs = r1["bed_shear"][0] - r0["bed_shear"][0]
        sh_only = [r for r in sub if r["side_v"][0] > 0.0]
        tau_m = np.mean([r["shear_lid_gpa"][0] for r in sh_only])
        p_m = np.mean([r["p_lid_gpa"] for r in sh_only])
        pi_m = np.mean([r["p_inside_gpa"] for r in sh_only])
        print(
            f"  Stage {st}: d_lid_sh={d_ls:.4f}, d_bed_sh={d_bs:.4f}, ratio={d_bs/max(d_ls,1e-30):.4f} | "
            f"active p_lid={p_m:.4f}, p_in={pi_m:.4f}, tau_lid={tau_m:.4f} (tau/p={tau_m/max(p_m,1e-30):.3f}) | "
            f"end phi={r1['solid_fraction']:.4f}, h={r1['lid_height_um']:.3f} um ({r1['lid_height_um']*4:.2f}c)"
        )

    # 2) Load state_end_stage_B into ShearEngine with SHARED plate colour n_colours=(3, 13, 1) and verify body_lid/body_floor sums!
    print("\n2) Shared plate colour (n_colours=(3, 13, 1)) load balance at settled 0.30 GPa (resumed from end_stage_B):", flush=True)
    E.start("cpu", threads=1)
    bed_p = S.with_plates(bed, 3, mu=1.0, lid_v=0.0)
    sim = S.ShearEngine(bed_p, mu_floor=1.0, mu_lid=1.0, n_colours=(3, 13, 1), transfer="double", list_fraction=1.0, damping=0.0, **RULES)
    # Load particle state from gran.part1.state_end_stage_B.npz
    with np.load(Path(d) / "gran.part1.state_end_stage_B.npz", allow_pickle=False) as st:
        st_d = {k: st[k] for k in ("x", "v", "C", "F", "mx", "colour", "host", "sums", "frame", "frame_loads")}
    # Re-assign plate colour to 16 (shared colour) via recolour!
    sim.set_state(st_d)
    sim.recolour()
    c_p, _ = E.wave_speeds(mat_se)
    sim.damping = E.s3d.compute_rayleigh_damp_coeff(0.05, c_p, bed_p.z_lid0 - bed_p.z_floor, sim.dt)
    sim.upright = True
    sim.run(100, 0.0)
    sim.frame()
    sim.run(100, 0.0)
    fr_s = sim.frame()
    rd_s = sim.readings()
    print(
        f"  h={fr_s['lid_height_um']:.3f} um ({fr_s['lid_height_um']*4:.2f}c), plate_colours={sim.colours()[-2:].tolist()}, "
        f"shared_nodes={fr_s['same_colour_nodes']}"
    )
    print(
        f"  p_lid={fr_s['p_lid_gpa']:.4f}, sum_body_lid={fr_s['lid_by_body_gpa'].sum():.4f} "
        f"(err={(fr_s['lid_by_body_gpa'].sum()-fr_s['p_lid_gpa'])/max(fr_s['p_lid_gpa'],1e-30)*100:+.2f}%)"
    )
    print(
        f"  p_flr={fr_s['p_floor_gpa']:.4f}, sum_body_flr={fr_s['floor_by_body_gpa'].sum():.4f} "
        f"(err={(fr_s['floor_by_body_gpa'].sum()-fr_s['p_floor_gpa'])/max(fr_s['p_floor_gpa'],1e-30)*100:+.2f}%)"
    )
    print(f"  p_in={rd_s['p_inside_gpa']:.4f}, phi={rd_s['solid_fraction']:.4f}, plate_entries_zero={bool(np.all(fr_s['lid_by_body_gpa'][-2:]==0) and np.all(fr_s['floor_by_body_gpa'][-2:]==0))}")
print("\nPROBE E COMPLETE.", flush=True)
