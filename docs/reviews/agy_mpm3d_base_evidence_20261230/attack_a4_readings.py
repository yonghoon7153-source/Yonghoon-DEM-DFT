"""Attack A4: Live Taichi 1.7.3 verification of Engine v2 readings (porosity, solid_fraction, p_inside, share_inside).

Tests:
  A4-1: Parallel AM + SE columns under rigid smooth lid -> analytical load share, force balance p_inside == p_lid == p_floor,
        and exact match against Stage 4's independent `loads()` formula.
  A4-2: Series AM / SE horizontal layers (AM top, SE bottom) -> uniform vertical stress sig_zz_AM == sig_zz_SE == p_lid,
        share_inside == exact AM volume fraction in [h/4, 3h/4].
  A4-3: Porosity (undeformed V0) vs solid_fraction (deformed V0*detF) and points pushed behind floor/lid (beyond_floor/lid).
  A4-4: Tension edge case (load.min() < 0 -> am_share_inside becomes NaN).
"""
from __future__ import annotations

import math
import os
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", category=RuntimeWarning)
os.environ["TI_SKIP_VERSION_CHECK"] = "ON"

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

import numpy as np  # noqa: E402

import suyoung_3d_engine_v2 as eng  # noqa: E402
import suyoung_3d_stage4_run as st4  # noqa: E402

eng.start(arch="cpu", threads=1)


def run_and_check(label: str, bodies: list, box_um: tuple, lid_um: float, target_eps: float, cells: int = 8, damping: float = 0.0005):
    mats = (eng.material_am(), eng.material_se(sigma_y_gpa=0.426))
    fric = np.array([[0.0, 0.0], [0.0, 0.0]])
    bed = eng.bed_from_bodies(bodies, materials=mats, friction=fric, box_um=box_um, cells_per_um=cells, lid_um=lid_um)
    e = eng.Engine(bed, contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double", damping=damping)
    c_p, _ = eng.wave_speeds(mats[1])
    v_lid = 0.005 * c_p
    h_tgt = lid_um * (1.0 - target_eps)
    z_tgt = bed.z_floor + h_tgt / bed.lx_um
    while e.z_lid > z_tgt:
        n_st = max(1, min(40, int(math.ceil((e.z_lid - z_tgt) / (v_lid * e.dt)))))
        e.run(n_st, -v_lid, move=lambda z, v: max(z_tgt, z + v * e.dt))
    e.frame()
    e.run(300, 0.0)
    fr = e.frame()
    rd = e.readings()
    por = 1.0 - bed.solid_volume() / (e.ly * max(e.z_lid - bed.z_floor, e.dx))
    # Cross-check with Stage 4 independent float64 `loads()` formula
    x_um = e._um(e.x.to_numpy())
    F1 = e.F.to_numpy()
    h_cur = (e.z_lid - bed.z_floor) * bed.lx_um
    bed.info["n_am"] = int(np.sum(bed.body_material == 0))
    tbl = st4.loads(bed, x_um[:, 2], F1, h_cur)
    sh_st4, p_st4 = st4.share_of(tbl, bed.lx_um * bed.ly_um)
    am_vol_band_V0 = st4.am_volume_share(tbl)
    # Also compute deformed volume share in band [h/4, 3h/4] (exact equilibrium share when sig_zz is uniform!)
    in_band = (x_um[:, 2] >= 0.25 * h_cur) & (x_um[:, 2] <= 0.75 * h_cur)
    Js = np.linalg.det(F1[in_band].astype(np.float64) + np.eye(3))
    vcur = bed.body_pvol[bed.body[in_band]] * Js
    is_am = bed.body_material[bed.body[in_band]] == 0
    am_vol_band_Vcur = float(vcur[is_am].sum() / max(vcur.sum(), 1e-30))
    am_lid = float(fr["lid_by_body_gpa"][bed.body_material == 0].sum() / max(fr["p_lid_gpa"], 1e-30))
    am_flr = float(fr["floor_by_body_gpa"][bed.body_material == 0].sum() / max(fr["p_floor_gpa"], 1e-30))
    return e, fr, rd, por, am_lid, am_flr, tbl, sh_st4, p_st4, am_vol_band_V0, am_vol_band_Vcur, h_cur


def main() -> None:
    print("=== A4-1: Parallel AM (1/2 area) + SE (1/2 area) columns under smooth rigid lid ===")
    bodies_par = [
        eng.Box(lo_um=(0.1, 0.1, 0.0), hi_um=(0.9, 0.9, 1.0), material=0),
        eng.Box(lo_um=(1.1, 0.1, 0.0), hi_um=(1.9, 0.9, 1.0), material=1),
    ]
    e1, fr1, rd1, por1, aml1, amf1, tbl1, sh4_1, p4_1, vsh1_0, vsh1_c, h1 = run_and_check("parallel_elastic", bodies_par, (2.0, 1.0, 1.2), 1.0, target_eps=0.004, cells=10, damping=0.0005)
    ex_par = 140.0 / (140.0 + 22.06)
    print(
        f"  Elastic (eps=0.004, damp=5e-4): p_lid={fr1['p_lid_gpa']*1e3:.2f}, p_floor={fr1['p_floor_gpa']*1e3:.2f}, "
        f"p_inside={rd1['p_inside_gpa']*1e3:.2f}, p_st4={p4_1*1e3:.2f} MPa"
    )
    print(
        f"  AM share: engine={rd1['share_inside'][0]:.6f}, st4_loads={sh4_1:.6f}, lid={aml1:.6f}, "
        f"floor={amf1:.6f}, analytical(unconfined)={ex_par:.6f} (diff={(rd1['share_inside'][0]-ex_par)*100:+.3f}%p)"
    )
    print(
        f"  porosity={por1*100:.4f}%, solid_fraction={rd1['solid_fraction']*100:.4f}%, "
        f"sum={(por1+rd1['solid_fraction'])*100:.4f}% (100 - sum = {(1 - por1 - rd1['solid_fraction'])*100:+.4f}%p)"
    )
    print(f"  behind_um3={tbl1['behind_um3']} (beyond_floor={rd1['beyond_floor_pct'].tolist()}, beyond_lid={rd1['beyond_lid_pct'].tolist()})")

    print("\n=== A4-2: Series AM (top half) / SE (bottom half) layers (uniform vertical stress) ===")
    bodies_ser = [
        eng.Box(lo_um=(0.0, 0.0, 0.0), hi_um=(1.0, 1.0, 0.6), material=1),
        eng.Box(lo_um=(0.0, 0.0, 0.6), hi_um=(1.0, 1.0, 1.2), material=0),
    ]
    for dmp in (0.0005, 0.05):
        e2, fr2, rd2, por2, aml2, amf2, tbl2, sh4_2, p4_2, vsh2_0, vsh2_c, h2 = run_and_check("series_layers", bodies_ser, (1.0, 1.0, 1.4), 1.2, target_eps=0.05, cells=10, damping=dmp)
        print(
            f"  Series (eps=0.05, damp={dmp}): p_lid={fr2['p_lid_gpa']*1e3:.2f}, p_floor={fr2['p_floor_gpa']*1e3:.2f}, "
            f"p_inside={rd2['p_inside_gpa']*1e3:.2f}, p_lid/p_in={fr2['p_lid_gpa']/rd2['p_inside_gpa']:.5f} [1/(1+d)={1/(1+dmp):.5f}]"
        )
        if dmp == 0.0005:
            print(
                f"    AM share_inside={rd2['share_inside'][0]:.6f}, st4_loads={sh4_2:.6f} | "
                f"deformed_vol_share_Vcur={vsh2_c:.6f} (diff={(rd2['share_inside'][0]-vsh2_c)*100:+.3f}%p) vs "
                f"undeformed_st4_am_volume_share_V0={vsh2_0:.6f} (diff={(rd2['share_inside'][0]-vsh2_0)*100:+.3f}%p)"
            )
            print(
                f"    porosity={por2*100:.4f}%, solid_fraction={rd2['solid_fraction']*100:.4f}%, "
                f"sum={(por2+rd2['solid_fraction'])*100:.4f}% | behind_um3={tbl2['behind_um3']}"
            )

    print("\n=== A4-3: Porosity (undeformed V0) vs solid_fraction (deformed V0*detF) under compression ===")
    mat_el = eng.material_se(sigma_y_gpa=10.0)
    b_full = [eng.Box(lo_um=(0.0, 0.0, 0.0), hi_um=(1.0, 1.0, 1.0), material=0)]
    bed_f = eng.bed_from_bodies(b_full, materials=(mat_el,), friction=np.array([[0.0]]), box_um=(1.0, 1.0, 1.2), cells_per_um=8, lid_um=1.0)
    ef = eng.Engine(bed_f, contact_rule="simultaneous", touch_rule="none", wall_touch_rule="none", transfer="double", damping=0.05)
    c_p, _ = eng.wave_speeds(mat_el)
    v_lid = 0.01 * c_p
    for _ in range(150):
        ef.z_lid -= v_lid * ef.dt
        ef.substep(-v_lid)
    rdf = ef.readings()
    porf = 1.0 - bed_f.solid_volume() / (ef.ly * (ef.z_lid - bed_f.z_floor))
    print(
        f"  Compressed full solid block (h={(ef.z_lid-bed_f.z_floor)*bed_f.lx_um:.4f} um): "
        f"porosity={porf*100:+.4f}% (NEGATIVE because V0 > A*h!), "
        f"solid_fraction={rdf['solid_fraction']*100:.4f}% (matches ~100% because J=h/h0!)"
    )

    print("\n=== A4-4: Tension edge case (one material in net vertical tension -> share_inside becomes NaN) ===")
    bodies_t = [
        eng.Box(lo_um=(0.1, 0.1, 0.0), hi_um=(0.9, 0.9, 1.0), material=0),
        eng.Box(lo_um=(1.1, 0.1, 0.0), hi_um=(1.9, 0.9, 1.0), material=1),
    ]
    mats = (eng.material_am(), eng.material_se(sigma_y_gpa=10.0))
    bed_t = eng.bed_from_bodies(bodies_t, materials=mats, friction=np.zeros((2, 2)), box_um=(2.0, 1.0, 1.2), cells_per_um=8, lid_um=1.0)
    et = eng.Engine(bed_t, contact_rule="simultaneous", touch_rule="none", wall_touch_rule="none", transfer="double")
    H_t = np.zeros((len(bed_t.x), 3, 3), dtype=np.float32)
    H_t[bed_t.body == 0, 2, 2] = -0.01
    H_t[bed_t.body == 1, 2, 2] = +0.002
    et.F.from_numpy(H_t)
    rdt = et.readings()
    print(f"  AM compressed (-1%), SE stretched (+0.2%): p_inside={rdt['p_inside_gpa']*1e3:.2f} MPa, share_inside={rdt['share_inside'].tolist()}")


if __name__ == "__main__":
    main()
