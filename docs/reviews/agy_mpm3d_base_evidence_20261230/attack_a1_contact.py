"""Attack A1: Live Taichi 1.7.3 adversarial tests on NodeSystem.solve() & Engine contact.

Tests:
  A1-1: Hand-solvable 2-body stick / slip / separating / gap allowance
  A1-2: 3-body coaxial pinch AM(M) - SE(m) - AM(M) for M/m = 1 .. 1e5
  A1-3: 2-body + rigid floor pinch AM(M) pushing SE(m) onto floor for M/m = 1 .. 1e5
  A1-4: 3-body oblique frictional pinch AM(M) - SE(m) - AM(M) (complementarity, Coulomb cone, momentum, energy)
  A1-5: Single body touching BOTH floor AND lid simultaneously (closed_form L618 bug)
  A1-6: Dynamic real Engine composite 3-body pinches (thin SE film between AM slabs + 4-body AM-SE-AM spheres
        touching floor & lid) comparing default max_sweeps=200 vs converged max_sweeps=5000!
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

eng.start(arch="cpu", threads=1)


def check_node_laws(node_in: dict, res: dict, v_lid: float = 0.0) -> dict:
    """Independently compute exact complementarity & Coulomb violations."""
    m = np.asarray(node_in["m"], dtype=np.float64)
    v0 = np.asarray(node_in["v"], dtype=np.float64)
    v = np.asarray(res["v"], dtype=np.float64)
    lam = np.asarray(res["lam"], dtype=np.float64)
    tau = np.asarray(res["tau"], dtype=np.float64)
    n_bodies = len(m)

    max_pen = 0.0
    max_comp = 0.0
    max_cone = 0.0
    max_tang_err = 0.0

    pairs = [(i, j) for i in range(n_bodies) for j in range(i + 1, n_bodies)]
    for p, (i, j) in enumerate(pairs):
        allow = float(node_in["allow"][p])
        if allow > 0.5 * eng.NO_CONTACT:
            continue
        nv = np.asarray(node_in["n"][p], dtype=np.float64)
        mu = float(node_in["mu"][p])
        rel = v[i] - v[j]
        vn = float(np.dot(rel, nv))
        pen = max(0.0, vn - allow)
        max_pen = max(max_pen, pen)
        if lam[p] > 0.0:
            max_comp = max(max_comp, abs(vn - allow))
        tn = float(np.linalg.norm(tau[p]))
        max_cone = max(max_cone, max(0.0, tn - mu * lam[p]))
        vt = rel - vn * nv
        if mu > 0.0 and lam[p] > 0.0:
            if tn < mu * lam[p] * (1.0 - 1e-6):
                max_tang_err = max(max_tang_err, float(np.linalg.norm(vt)))
            elif float(np.linalg.norm(vt)) > 1e-9 and tn > 1e-12:
                cos_ang = float(np.dot(tau[p], vt) / (tn * np.linalg.norm(vt)))
                max_tang_err = max(max_tang_err, max(0.0, 1.0 - cos_ang))

    if "floor" in node_in:
        gf = np.asarray(node_in["floor"], dtype=np.float64)
        for i in range(n_bodies):
            pen = max(0.0, -(v[i, 2] + gf[i]))
            max_pen = max(max_pen, pen)
            if res["floor"][i] > 0.0:
                max_comp = max(max_comp, abs(v[i, 2] + gf[i]))
    if "lid" in node_in:
        share, gl = float(node_in["lid"][0]), np.asarray(node_in["lid"][1], dtype=np.float64)
        if share > 0.0 and share >= 1.0 - 1e-9:
            for i in range(n_bodies):
                pen = max(0.0, v[i, 2] - (v_lid + gl[i]))
                max_pen = max(max_pen, pen)
                if res["lid"][i] > 0.0:
                    max_comp = max(max_comp, abs(v[i, 2] - (v_lid + gl[i])))

    ke0 = 0.5 * float(np.sum(m * np.sum(v0 * v0, axis=1)))
    ke1 = 0.5 * float(np.sum(m * np.sum(v * v, axis=1)))
    dp = np.sum(m[:, None] * (v - v0), axis=0)
    return dict(
        max_pen=max_pen, max_comp=max_comp, max_cone=max_cone,
        max_tang_err=max_tang_err, dKE=ke1 - ke0, ke0=ke0, dp_norm=float(np.linalg.norm(dp)),
    )


def run_node_case(node_in: dict, v_lid: float = 0.0, heaviest_first: bool = True, max_sweeps: int = 200):
    ns = eng.NodeSystem(cap_nodes=4, cap_bodies=16, cap_pairs=16, max_sweeps=max_sweeps, tol=1e-6)
    ns.put([node_in], heaviest_first=heaviest_first)
    ns.solve(float(v_lid))
    res = ns.get()[0]
    tot = ns.totals()
    laws = check_node_laws(node_in, res, v_lid=v_lid)
    return res, tot, laws


def run_composite_pinch(label: str, bed: eng.Bed, z_stop_um: float, v_wall: float, max_sweeps: int):
    e = eng.Engine(
        bed, contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap",
        transfer="double", damping=0.05, max_sweeps=max_sweeps,
    )
    z_stop = bed.z_floor + z_stop_um / bed.lx_um
    max_ratio_2 = 0.0
    max_ratio_3 = 0.0
    n_unsolved_tot = 0
    n_iter_tot = 0
    n_nodes3_tot = 0
    worst_chg = 0.0
    worst_pen_3 = 0.0

    while e.z_lid > z_stop:
        n_st = max(1, min(30, int(math.ceil((e.z_lid - z_stop) / (v_wall * e.dt)))))
        e.run(n_st, -v_wall, move=lambda z, v: max(z_stop, z + v * e.dt))
        ns = e.ns
        nq = int(ns.n_q[None])
        n_unsolved_tot += int(ns.s_unsolved[None])
        n_iter_tot += int(ns.s_iterated[None])
        worst_chg = max(worst_chg, float(ns.s_worst[None]))
        if nq > 0:
            qb0 = ns.q_b0.to_numpy()[:nq]
            qnb = ns.q_nb.to_numpy()[:nq]
            qp0 = ns.q_p0.to_numpy()[:nq]
            qfl = ns.q_floor.to_numpy()[:nq]
            qld = ns.q_lid.to_numpy()[:nq]
            bm = ns.b_m.to_numpy()[:int(ns.n_b[None])]
            bv = ns.b_v.to_numpy()[:int(ns.n_b[None])]
            pn = ns.p_n.to_numpy()[:int(ns.n_p[None])]
            pal = ns.p_allow.to_numpy()[:int(ns.n_p[None])]
            for q in range(nq):
                nb = int(qnb[q])
                if nb >= 2:
                    ms = bm[qb0[q]:qb0[q] + nb]
                    r = float(ms.max() / max(float(ms.min()), 1e-30))
                    max_ratio_2 = max(max_ratio_2, r)
                    if nb >= 3 or (nb >= 2 and (qfl[q] == 1 or qld[q] > 0.0)):
                        n_nodes3_tot += 1
                        max_ratio_3 = max(max_ratio_3, r)
                        p = int(qp0[q])
                        for a in range(nb):
                            for b in range(a + 1, nb):
                                if pal[p] < 0.5 * eng.NO_CONTACT:
                                    vn = float(np.dot(bv[qb0[q] + a] - bv[qb0[q] + b], pn[p]))
                                    pen = max(0.0, vn - float(pal[p]))
                                    worst_pen_3 = max(worst_pen_3, pen)
                                p += 1
        e.frame()
    # Settle cleanly at fixed height
    e.run(200, 0.0)
    fr = e.frame()
    rd = e.readings()
    x_um = e._um(e.x.to_numpy())
    # Measure minimum AM-AM gap & SE z-span if 3-body stack
    se_z = x_um[bed.body_material[bed.body] == 1, 2]
    se_thick = float(se_z.max() - se_z.min()) if len(se_z) else 0.0
    print(
        f"  {label:24s} (max_sw={max_sweeps:4d}): p_lid={fr['p_lid_gpa']*1e3:7.2f} p_flr={fr['p_floor_gpa']*1e3:7.2f} "
        f"p_in={rd['p_inside_gpa']*1e3:7.2f} MPa | am_sh={rd['share_inside'][0]:.4f} | se_dz={se_thick:.4f} um | "
        f"3b_nodes={n_nodes3_tot:5d} iter={n_iter_tot:5d} unslv={n_unsolved_tot:4d} "
        f"maxM/m(3b)={max_ratio_3:8.1f} w_chg={worst_chg:.2e} rem={fr['remainder']:+.2e}"
    )
    return fr, rd, n_unsolved_tot


def main() -> None:
    print("=== A1-1: Hand-solvable 2-body stick, slip, separating, gap allowance ===")
    for label, v0, v1, mu, allow in [
        ("head_on_stick", [0.0, 0.0, 1.0], [0.0, 0.0, -1.0], 0.5, 0.0),
        ("oblique_stick", [0.4, 0.0, 1.0], [-0.4, 0.0, -1.0], 0.5, 0.0),
        ("oblique_slip", [2.0, 0.0, 1.0], [-2.0, 0.0, -1.0], 0.5, 0.0),
        ("separating", [0.0, 0.0, -1.0], [0.0, 0.0, 1.0], 0.5, 0.0),
        ("with_gap_0.5", [0.0, 0.0, 1.0], [0.0, 0.0, -1.0], 0.5, 0.5),
    ]:
        nd = dict(m=[1.0, 1.0], v=[v0, v1], n=[[0.0, 0.0, 1.0]], mu=[mu], allow=[allow])
        res, tot, laws = run_node_case(nd)
        print(
            f"  {label:15s}: lam={res['lam'][0]:.6f} |tau|={np.linalg.norm(res['tau'][0]):.6f} "
            f"pen={laws['max_pen']:.2e} comp={laws['max_comp']:.2e} cone={laws['max_cone']:.2e} "
            f"|dp|={laws['dp_norm']:.2e} dKE={laws['dKE']:+.6f} sw={res['sweeps']} unslv={tot['unsolved']}"
        )

    print("\n=== A1-2: 3-body coaxial pinch AM(M) - SE(m) - AM(M) across mass ratio M/m ===")
    print("Exact analytical solution: v_AM0 = v_SE = v_AM2 = 0, lam_01 = lam_12 = M, lam_02 = 0, pen = 0")
    print(f"{'M/m':>9s} {'sw':>4s} {'unslv':>5s} {'solved':>6s} {'lam01/M':>9s} {'lam12/M':>9s} {'v_AM0':>9s} {'v_SE':>9s} {'v_AM2':>9s} {'max_pen':>9s} {'chg':>9s}")
    for ratio in (1.0, 10.0, 50.0, 100.0, 300.0, 1000.0, 3000.0, 10000.0, 30000.0, 100000.0):
        M, m = ratio, 1.0
        nd = dict(
            m=[M, m, M],
            v=[[0.0, 0.0, 1.0], [0.0, 0.0, 0.0], [0.0, 0.0, -1.0]],
            n=[[0.0, 0.0, 1.0], [0.0, 0.0, 1.0], [0.0, 0.0, 1.0]],
            mu=[0.5, 0.5, 0.5],
            allow=[0.0, eng.NO_CONTACT, 0.0],
        )
        res, tot, laws = run_node_case(nd, heaviest_first=True)
        v = res["v"]
        print(
            f"{ratio:9.0f} {res['sweeps']:4d} {tot['unsolved']:5d} {str(res['solved']):>6s} "
            f"{res['lam'][0]/M:9.6f} {res['lam'][2]/M:9.6f} {v[0,2]:+9.6f} {v[1,2]:+9.6f} {v[2,2]:+9.6f} "
            f"{laws['max_pen']:9.3e} {res['change']:9.2e}"
        )

    print("\n=== A1-2b: Same 3-body pinch when AM0-AM2 pair IS active at the shared node (allow=0 vs allow=0.5) ===")
    for allow_02 in (0.0, 0.2, 0.5, 1.0):
        M, m = 10000.0, 1.0
        nd = dict(
            m=[M, m, M],
            v=[[0.0, 0.0, 1.0], [0.0, 0.0, 0.0], [0.0, 0.0, -1.0]],
            n=[[0.0, 0.0, 1.0], [0.0, 0.0, 1.0], [0.0, 0.0, 1.0]],
            mu=[0.5, 0.5, 0.5],
            allow=[0.0, allow_02, 0.0],
        )
        res, tot, laws = run_node_case(nd, heaviest_first=True)
        print(
            f"  M/m=10000 allow_02={allow_02:.1f}: sw={res['sweeps']:3d} unslv={tot['unsolved']} "
            f"lam01/M={res['lam'][0]/M:.5f} lam02/M={res['lam'][1]/M:.5f} lam12/M={res['lam'][2]/M:.5f} "
            f"v_AM0={res['v'][0,2]:+.5f} max_pen={laws['max_pen']:.3e}"
        )

    print("\n=== A1-3: 2-body + rigid floor pinch AM(M) pushing SE(m) onto floor (v=-1) ===")
    print("Exact analytical solution: v_SE = v_AM = 0, lam_pair = M, b_floor_SE = M + m, pen = 0")
    print(f"{'M/m':>9s} {'sw':>4s} {'unslv':>5s} {'lam_p/M':>9s} {'flr/(M+m)':>10s} {'v_SE':>9s} {'v_AM':>9s} {'max_pen':>9s} {'chg':>9s}")
    for ratio in (1.0, 10.0, 100.0, 300.0, 1000.0, 3000.0, 10000.0, 30000.0, 100000.0):
        M, m = ratio, 1.0
        nd = dict(
            m=[m, M],
            v=[[0.0, 0.0, -1.0], [0.0, 0.0, -1.0]],
            n=[[0.0, 0.0, 1.0]],
            mu=[0.5],
            allow=[0.0],
            floor=[0.0, 100.0],
        )
        res, tot, laws = run_node_case(nd, heaviest_first=True)
        print(
            f"{ratio:9.0f} {res['sweeps']:4d} {tot['unsolved']:5d} "
            f"{res['lam'][0]/M:9.6f} {res['floor'][0]/(M+m):10.6f} "
            f"{res['v'][0,2]:+9.6f} {res['v'][1,2]:+9.6f} {laws['max_pen']:9.3e} {res['change']:9.2e}"
        )

    print("\n=== A1-4: 3-body oblique frictional pinch AM(M) - SE(m) - AM(M) ===")
    print("Exact solution: v_SE=(0,0,0), lam01=lam12=M, |tau|=0.5M, v_AM0=(+0.3,0,0), v_AM2=(-0.3,0,0)")
    for ratio in (1.0, 10.0, 100.0, 1000.0, 10000.0):
        M, m = ratio, 1.0
        nd = dict(
            m=[M, m, M],
            v=[[0.8, 0.0, 1.0], [0.0, 0.0, 0.0], [-0.8, 0.0, -1.0]],
            n=[[0.0, 0.0, 1.0], [0.0, 0.0, 1.0], [0.0, 0.0, 1.0]],
            mu=[0.5, 0.5, 0.5],
            allow=[0.0, eng.NO_CONTACT, 0.0],
        )
        res, tot, laws = run_node_case(nd, heaviest_first=True)
        tau0 = float(np.linalg.norm(res["tau"][0]))
        print(
            f"  M/m={ratio:6.0f}: sw={res['sweeps']:3d} unslv={tot['unsolved']} lam01/M={res['lam'][0]/M:.5f} "
            f"tau0/0.5M={tau0/(0.5*M):.5f} v_AM0=({res['v'][0,0]:+.4f},{res['v'][0,2]:+.4f}) "
            f"cone={laws['max_cone']:.2e} tang={laws['max_tang_err']:.2e} |dp|={laws['dp_norm']:.2e} dKE={laws['dKE']:+.3e}"
        )

    print("\n=== A1-5: Single body touching BOTH floor AND lid simultaneously (closed_form L618 bug) ===")
    nd_fl = dict(m=[1.0], v=[[0.0, 0.0, 0.0]], n=[], mu=[], allow=[], floor=[0.0], lid=(1.0, [0.0]))
    res_fl, tot_fl, laws_fl = run_node_case(nd_fl, v_lid=-1.0)
    print(
        f"  1-body floor+lid (v_lid=-1.0): sw={res_fl['sweeps']} unslv={tot_fl['unsolved']} solved={res_fl['solved']} "
        f"v_z={res_fl['v'][0,2]:+.6f} (violates floor v_z>=0!) floor_imp={res_fl['floor'][0]:.6f} "
        f"lid_imp={res_fl['lid'][0]:.6f} max_pen={laws_fl['max_pen']:.6f}"
    )

    print("\n=== A1-6: Dynamic real Engine composite 3-body pinches (max_sweeps=200 vs 5000) ===")
    mats = (eng.material_am(), eng.material_se(sigma_y_gpa=0.426))
    fric = np.array([[0.5, 0.5], [0.5, 0.5]])
    c_p_se, _ = eng.wave_speeds(mats[1])

    # Case 6a: Thin 2-cell (0.25 um) SE film sandwiched between two AM blocks (0.75 um each) at 8 cells/um!
    # Because SE film is 2 cells thick (< 3-cell B-spline overlap of AM0 + AM2), EVERY node across the film is a TRUE 3-body AM-SE-AM node!
    bodies_film = [
        eng.Box(lo_um=(0.0, 0.0, 0.00), hi_um=(1.0, 1.0, 0.75), material=0),
        eng.Box(lo_um=(0.0, 0.0, 0.75), hi_um=(1.0, 1.0, 1.00), material=1),
        eng.Box(lo_um=(0.0, 0.0, 1.00), hi_um=(1.0, 1.0, 1.75), material=0),
    ]
    bed_film = eng.bed_from_bodies(bodies_film, materials=mats, friction=fric, box_um=(1.0, 1.0, 2.0), cells_per_um=8, lid_um=1.75)
    f200_a, r200_a, _ = run_composite_pinch("AM-SE(2cell)-AM film", bed_film, z_stop_um=1.68, v_wall=0.01 * c_p_se, max_sweeps=200)
    f5k_a, r5k_a, _ = run_composite_pinch("AM-SE(2cell)-AM film", bed_film, z_stop_um=1.68, v_wall=0.01 * c_p_se, max_sweeps=5000)
    print(
        f"    -> delta(200 vs 5000): p_lid={(f200_a['p_lid_gpa']-f5k_a['p_lid_gpa'])/max(f5k_a['p_lid_gpa'],1e-12)*100:+.3f}%, "
        f"p_in={(r200_a['p_inside_gpa']-r5k_a['p_inside_gpa'])/max(r5k_a['p_inside_gpa'],1e-12)*100:+.3f}%, "
        f"am_sh={(r200_a['share_inside'][0]-r5k_a['share_inside'][0])*100:+.3f}%p"
    )

    # Case 6b: Thin 0.75-cell SE layer on rigid floor pressed directly by heavy AM block (TRUE 2-body + floor pinch!)
    bodies_flr = [
        eng.Box(lo_um=(0.0, 0.0, 0.00), hi_um=(1.0, 1.0, 0.09375), material=1),
        eng.Box(lo_um=(0.0, 0.0, 0.09375), hi_um=(1.0, 1.0, 1.09375), material=0),
    ]
    bed_flr = eng.bed_from_bodies(bodies_flr, materials=mats, friction=fric, box_um=(1.0, 1.0, 1.375), cells_per_um=8, lid_um=1.09375)
    f200_b, r200_b, _ = run_composite_pinch("AM-on-SE(0.75c)-floor", bed_flr, z_stop_um=1.04, v_wall=0.01 * c_p_se, max_sweeps=200)
    f5k_b, r5k_b, _ = run_composite_pinch("AM-on-SE(0.75c)-floor", bed_flr, z_stop_um=1.04, v_wall=0.01 * c_p_se, max_sweeps=5000)
    print(
        f"    -> delta(200 vs 5000): p_lid={(f200_b['p_lid_gpa']-f5k_b['p_lid_gpa'])/max(f5k_b['p_lid_gpa'],1e-12)*100:+.3f}%, "
        f"p_flr={(f200_b['p_floor_gpa']-f5k_b['p_floor_gpa'])/max(f5k_b['p_floor_gpa'],1e-12)*100:+.3f}%, "
        f"p_in={(r200_b['p_inside_gpa']-r5k_b['p_inside_gpa'])/max(r5k_b['p_inside_gpa'],1e-12)*100:+.3f}%"
    )

    # Case 6c: Packed 4-sphere composite mini-bed (2 AM + 2 SE spheres) squeezed into tight multi-body contact!
    bodies_4 = [
        eng.Sphere(centre_um=(0.75, 0.75, 0.60), radius_um=0.60, material=0),  # AM bottom-left
        eng.Sphere(centre_um=(1.75, 0.75, 0.50), radius_um=0.50, material=1),  # SE bottom-right
        eng.Sphere(centre_um=(1.25, 0.75, 1.42), radius_um=0.45, material=1),  # SE middle-pinched
        eng.Sphere(centre_um=(1.15, 0.75, 2.35), radius_um=0.60, material=0),  # AM top
    ]
    bed_4 = eng.bed_from_bodies(bodies_4, materials=mats, friction=fric, box_um=(2.5, 1.5, 3.25), cells_per_um=8, lid_um=2.95)
    f200_c, r200_c, _ = run_composite_pinch("4-sphere AM+SE pinch", bed_4, z_stop_um=2.20, v_wall=0.02 * c_p_se, max_sweeps=200)
    f5k_c, r5k_c, _ = run_composite_pinch("4-sphere AM+SE pinch", bed_4, z_stop_um=2.20, v_wall=0.02 * c_p_se, max_sweeps=5000)
    print(
        f"    -> delta(200 vs 5000): p_lid={(f200_c['p_lid_gpa']-f5k_c['p_lid_gpa'])/max(f5k_c['p_lid_gpa'],1e-12)*100:+.3f}%, "
        f"p_in={(r200_c['p_inside_gpa']-r5k_c['p_inside_gpa'])/max(r5k_c['p_inside_gpa'],1e-12)*100:+.3f}%, "
        f"am_sh={(r200_c['share_inside'][0]-r5k_c['share_inside'][0])*100:+.3f}%p"
    )


if __name__ == "__main__":
    main()
