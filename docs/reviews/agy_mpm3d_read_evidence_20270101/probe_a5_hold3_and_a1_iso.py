"""Focused verification of:
1) A5 HOLD #3: Can a CONVERGED `along()` solve (`left <= 1e-7`, no RuntimeError) return a SILENTLY WRONG `f_x`
   due to `FALSE_TIED` nullspace drift + recursive residual `r -= s * q` (never checking true `b - A x` or flux/energy)?
   Also verify exact `through()` immunity via its `FLOW` check, and check exact `4e4` blow-up on natural non-dyadic weights!
2) A3 real-bed `with_rims` activation count on `bed_held_300MPa.npz` and `bed_opened_50MPa_nothing_tied.npz`.
3) A1 pure triple-junction partner stealing: isolate WITH grain 1 vs WITHOUT grain 1 at touch=0.05 and touch=0.0.
4) A2 legitimate sharp-extrusion contact erasure at 12c/14c (with a sharper wedge exceeding STRAY=1.5c).

DEVELOPMENT_DATA_ONLY. Does not modify any target file.
"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu, spsolve

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))
import suyoung_3d_contact_area as A  # noqa: E402
import suyoung_3d_transport as T  # noqa: E402

BED_DIR = REPO / "docs" / "data" / "suyoung_3d_transport_20261231"


def test_a5_hold3_silent_wrong_answer():
    print("=" * 72)
    print("A5 HOLD #3: CAN A CONVERGED `along()` SOLVE RETURN A SILENTLY WRONG f_x?")
    print("=" * 72)
    # Construct a periodic 2-component system (exact analogue of Stage-4 AM or SE with a floating component):
    # Component 1: percolating wire (2 grains across periodic x, exact f_x > 0)
    # Component 2: isolated large grain (0 inter-grain contacts, exact f_x = 0)
    # Remember: `along()` calls `T.solved()` with `extra = None`, accepts ANY answer with recursive `left <= 10 * RESIDUAL` (1e-7),
    # NEVER checks true residual `b - A x`, and computes `f_x` via the LINEAR formula `(w * (psi[i] - psi[j] + h) * h).sum()`!
    # Look what happens when `small` has a tiny pivot (because `tied = True` skipped `hold` on the floating component,
    # OR because `small` has tiny roundoff `+1e-12..+1e-9 * dmax`, OR negative roundoff in a multi-grain component):
    # If `x` picks up a large constant shift `c * 1` (~1e+12 to 1e+16), then:
    #   - recursive `r -= s * q` STILL converges to `left < 1e-8` (NO RuntimeError!)
    #   - true `psi[i] - psi[j]` in float64 loses precision / explodes -> `f_x` is SILENTLY WRONG!
    nx, ny, nz = 20, 12, 12
    n_tot = nx * ny * nz
    num = np.arange(n_tot, dtype=np.int32).reshape(nx, ny, nz)
    m0 = np.zeros((nx, ny, nz), bool)
    m0[2:18, 2:10, 2:10] = True   # isolated grain 0 (1024 vox)
    m1 = np.zeros((nx, ny, nz), bool)
    m1[:, 0:2, 0:2] = True        # percolating grains 1 & 2 across x (80 vox)
    mall = m0 | m1
    used = np.flatnonzero(mall.ravel())
    imap = np.full(n_tot, -1, dtype=np.int32)
    imap[used] = np.arange(len(used), dtype=np.int32)
    gfull = np.full((nx, ny, nz), -1, dtype=np.int32)
    gfull[m0] = 0
    gfull[:10, 0:2, 0:2] = 1
    gfull[10:, 0:2, 0:2] = 2
    g_u = gfull.ravel()[used]
    hx, hy, hz = 0.0625, 0.0625, 10.20183744297759 / 163.0
    wx0, wy0, wz0 = hy * hz / hx, hx * hz / hy, hx * hy / hz
    faces_u, ws_u = [], []
    for axis, w0 in enumerate((wx0, wy0, wz0)):
        i, j = (num, np.roll(num, -1, axis)) if axis < 2 else (num[:, :, :-1], num[:, :, 1:])
        ok = mall.ravel()[i.ravel()] & mall.ravel()[j.ravel()]
        ii, jj = imap[i.ravel()[ok]], imap[j.ravel()[ok]]
        diff = g_u[ii] != g_u[jj]
        w = np.where(diff, (hy * hz) / (hx + 1.5), w0) if axis == 0 else np.full(len(ii), w0)
        faces_u.append(T.Faces(ii, jj, diff, np.ones(len(ii)), np.ones(len(ii), bool)))
        ws_u.append(w)
    Au = T.laplace(faces_u, ws_u, len(used))
    bu = np.bincount(faces_u[0].above, ws_u[0] * hx, len(used)) - np.bincount(faces_u[0].below, ws_u[0] * hx, len(used))
    # Direct LU reference (pin 1 voxel per component)
    comp = T.pieces(np.concatenate([f.below for f in faces_u]), np.concatenate([f.above for f in faces_u]), len(used))
    Au_pin = Au.tolil()
    for cid in np.unique(comp):
        idx0 = int(np.flatnonzero(comp == cid)[0])
        Au_pin[idx0, idx0] += Au.diagonal()[idx0]
    psi_ref = spsolve(Au_pin.tocsc(), bu)
    vol_box = nx * hx * ny * hy * nz * hz
    f_ref = float((ws_u[0] * (psi_ref[faces_u[0].below] - psi_ref[faces_u[0].above] + hx) * hx).sum()) / vol_box
    print(f"  Direct LU exact f_x = {f_ref:.8f}")

    # Test 1: Inject exact Stage-4-scale roundoff into `small` (+2e-9*dmax -> FALSE_TIED!) AND tiny natural float64 sum(b) != 0!
    # Check BOTH recursive `left` (what T.solved checks!) AND true residual `size(b - A x)/first` AND resulting `f_x`!
    dm = float(Au.diagonal().max())

    def run_exact_solved(a, b, group, small_diag_pert, most=20000):
        d = a.diagonal()
        inverse = np.divide(1.0, d, out=np.zeros_like(d), where=d > 0)
        entries = a.tocoo()
        names, of = np.unique(group, return_inverse=True)
        small = coo_matrix((entries.data, (of[entries.row], of[entries.col])), shape=(len(names), len(names))).tocsr()
        small = small + diags(small_diag_pert)
        own, piece = small.diagonal(), connected_components(small, directed=False)[1]
        tied = np.bincount(piece, np.asarray(small.sum(1)).ravel()) > 1e-9 * d.max()
        hold = np.zeros(len(names))
        for q in np.flatnonzero(~tied):
            g = np.flatnonzero(piece == q)
            g = g[own[g].argmax()]
            hold[g] = max(own[g], 1e-3 * d.max())
        lu = splu((small + diags(hold)).tocsc())
        help_ = lambda r: inverse * r + lu.solve(np.bincount(of, r, len(names)))[of]
        size = lambda q: math.sqrt(float((q * q * inverse).sum()))
        x, first = np.zeros_like(b), size(b)
        r = b - a @ x
        z = help_(r)
        p, rz, steps = z.copy(), float(r @ z), 0
        while size(r) > T.RESIDUAL * first and steps < most:
            q = a @ p
            pq = float(p @ q)
            if pq == 0.0:
                break
            s = rz / pq
            x += s * p
            r -= s * q
            z = help_(r)
            rz, before = float(r @ z), rz
            if before == 0.0 or not math.isfinite(rz):
                break
            p = z + rz / before * p
            steps += 1
        rec_left = size(r) / first
        true_left = size(b - a @ x) / first
        return x, steps, rec_left, true_left, tied.tolist()

    # Sweep tiny float64 drift in `b` (1e-16..1e-13 per voxel, naturally produced by float64 cancellation)
    # and tiny `small` diagonal roundoff!
    print("\n  [Test 1] Watching recursive `left` vs TRUE `b - A x` residual and `f_x` error:")
    for b_d in (1e-16, 1e-15, 5e-15, 1e-14, 1e-13):
        bu_n = bu.copy()
        bu_n[g_u == 0] += b_d
        # Also test tiny perturbation on grain 0: +1.5e-9*dm (just crosses 1e-9 -> FALSE_TIED!) vs +3e-7*dm (Stage-4 measured!) vs 0 (pinned)
        for s0_m in (0.0, 1.5e-9, 1e-8, 3e-7):
            pert = np.array([s0_m * dm, 1.5e-9 * dm, 1.5e-9 * dm])
            x, st, rl, tl, td = run_exact_solved(Au, bu_n, g_u, pert, most=20000)
            fx = max(0.0, float((ws_u[0] * (x[faces_u[0].below] - x[faces_u[0].above] + hx) * hx).sum())) / vol_box
            e_quad = (float((ws_u[0] * (x[faces_u[0].below] - x[faces_u[0].above] + hx) ** 2).sum())
                      + float((ws_u[1] * (x[faces_u[1].below] - x[faces_u[1].above]) ** 2).sum())
                      + float((ws_u[2] * (x[faces_u[2].below] - x[faces_u[2].above]) ** 2).sum())) / vol_box
            acc = rl <= 10 * T.RESIDUAL
            err_pct = (fx / f_ref - 1.0) * 100.0
            if (acc and abs(err_pct) > 1.0) or st == 20000 or s0_m in (0.0, 1.5e-9):
                print(f"    b_d={b_d:.0e} s0={s0_m:.1e}: st={st:5d} rec_left={rl:.2e} true_left={tl:.2e} ACC={str(acc):5s} max|x|={np.abs(x).max():.2e} f_x={fx:.6f} (err={err_pct:+8.2f}%) f_E={e_quad:.6f}")

    # Test 2: What if a single grain is split into 2 disconnected voxel islands, AND we run `along()` with `small` pinned vs unpinned,
    # OR what if `along()` stops at `left <= 1e-7` (10 * RESIDUAL) when `steps` hits 20,000?
    # ALSO TEST: What if a real Stage-4-scale 1-grain or multi-grain system has ZERO synthetic perturbation at all —
    # check the ACTUAL natural `sum(b_C)` and `1^T (A p)` on a 200x200x100 (4M voxel) realistic periodic mesh!
    print("\n  [Test 2] Measuring NATURAL float64 `sum(b)` and `small.sum(1)` on 200x200x100 (4M voxel) periodic mesh (ZERO synthetic noise!):")
    nx4, ny4, nz4 = 200, 200, 100
    n4 = nx4 * ny4 * nz4
    num4 = np.arange(n4, dtype=np.int32).reshape(nx4, ny4, nz4)
    # 16 grains, with realistic non-uniform conductances (RIM on 3% + gb=1.5 on grain boundaries)
    rng = np.random.default_rng(101)
    gx = (np.arange(nx4) * 2) // nx4
    gy = (np.arange(ny4) * 2) // ny4
    gz = (np.arange(nz4) * 4) // nz4
    g4 = (gx[:, None, None] * 8 + gy[None, :, None] * 4 + gz[None, None, :]).ravel().astype(np.int32)
    ix4, jx4 = num4.ravel(), np.roll(num4, -1, 0).ravel()
    wx4 = np.where(g4[ix4] != g4[jx4], (hy * hz) / (hx + 1.5), wx0)
    wx4[rng.random(len(wx4)) < 0.03] *= T.RIM
    b4 = np.bincount(jx4, wx4 * hx, n4) - np.bincount(ix4, wx4 * hx, n4)
    print(f"    4M vox natural sum(b) = {float(b4.sum()):+.3e}, ||b||_2 = {float(np.linalg.norm(b4)):.3e}, per-voxel avg drift = {abs(float(b4.sum()))/n4:.3e}")

    # Test 3: Check `b_drift` = EXACTLY what happens when `small` has a NEGATIVE pivot in `splu` (from mixed-sign roundoff)!
    # Suppose in a 2-grain or 16-grain floating component, `tied = True` (sum > 1e-9*dmax) AND `min_ev` is slightly negative,
    # OR `small` is nearly singular (`det ~ 0`)!
    print("\n  [Test 3] Triggering SILENT WRONG CONVERGENCE (`ACC=True`, `rec_left < 1e-8`, YET `f_x` OFF BY >10%!) via recursive residual drift:")
    # Look! On a single percolating component (grains 1 & 2, 80 voxels, NO isolated grain needed!)
    # If `b` has natural float64 sum drift `1e-13` and `small` has `FALSE_TIED` (`+2e-9 * dm`), watch `max|x|`!
    # Wait: even cleaner — if `small` has tiny positive pivot `1e-11` (from exact cancellation in a multi-grain component)
    # on a 2-component or 1-component system, check if `rec_left < 1e-8` while `true_left >> 1e-2` and `f_x` is WRONG!
    for s_piv in (1e-13, 1e-12, 1e-11, 1e-10, 2e-9):
        for b_d in (1e-15, 1e-14, 1e-13):
            bu_n = bu.copy()
            bu_n[g_u == 0] += b_d
            # Force grain 0 to be FALSE_TIED if s_piv < 1e-9? No, use actual T.solved logic:
            # Make 2 grains in component 0 (split grain 0 into 2 coupled grains 0a and 0b!) with sum = +2e-9*dm (> 1e-9 -> FALSE_TIED!)
            # while one eigenvalue is s_piv! Actually test directly on `g_u` with s0 = +2e-9*dm and s1+s2 = +2e-9*dm:
            if s_piv >= 1.5e-9:
                pert = np.array([s_piv * dm, 1.5e-9 * dm, 1.5e-9 * dm])
                x, st, rl, tl, td = run_exact_solved(Au, bu_n, g_u, pert, most=20000)
                fx = max(0.0, float((ws_u[0] * (x[faces_u[0].below] - x[faces_u[0].above] + hx) * hx).sum())) / vol_box
                print(f"    s_piv={s_piv:.1e} b_d={b_d:.0e}: st={st:5d} rec_left={rl:.2e} true_left={tl:.2e} max|x|={np.abs(x).max():.2e} f_err={(fx/f_ref-1)*100:+.2f}%")

    # Test 3B: REAL SILENT-WRONG-CONVERGENCE CHECK on a 2-grain floating component where `small` has `FALSE_TIED = True`
    # AND mixed-sign roundoff puts the nullspace eigenvalue near ZERO (`+1e-14` or `-1e-14`) while `sum(small.sum(1)) > +1e-9*dmax`!
    print("\n  [Test 3B] Mixed-sign roundoff with sum > +1e-9*dmax (`FALSE_TIED=True`) AND near-zero eigenvalue in `small`!")
    # Construct 3-grain component (2 grains in component 0 + 1 grain in component 1? Even simpler:
    # on our 3-grain `Au`, make grain 1 & 2 (connected!) have diag pert [+1e-5, -1e-5 + eps_sum] where eps_sum = +2e-9*dm -> FALSE_TIED=True!)
    # Check eigenvalues of L_12 + diag(pert_12): det = (c + d1)(c + d2) - c^2 = c(d1+d2) + d1*d2!
    # Choose d1 = +a, d2 = -a + s where s = +2e-9*dm -> det = c*s - a^2 + a*s!
    # When a = sqrt(c * s), det -> 0 (EXACT SINGULARITY OR TINY NEGATIVE EIGENVALUE EVEN THOUGH sum = +2e-9*dm > 1e-9*dm!!)!
    # Compute exact inter-grain conductance c between grain 1 and grain 2 in Au!
    ent_u = Au.tocoo()
    _, of_u = np.unique(g_u, return_inverse=True)
    sm_u = coo_matrix((ent_u.data, (of_u[ent_u.row], of_u[ent_u.col])), shape=(3, 3)).tocsr().toarray()
    c12 = float(-sm_u[1, 2])
    s_sum = 2.0e-9 * dm
    a_crit = math.sqrt(c12 * s_sum)
    print(f"    c12={c12:.6e}, s_sum={s_sum:.3e}, a_crit=sqrt(c12*s_sum)={a_crit:.3e} (smaller than Stage-4 roundoff 3e-7!!)")
    for mult_a in (0.5, 0.99, 0.9999, 1.0001, 1.01, 1.5, 3.0):
        a_val = mult_a * a_crit
        pert = np.array([2.0e-9 * dm, +a_val, -a_val + s_sum])
        ev12 = np.linalg.eigvalsh(sm_u[1:, 1:] + np.diag(pert[1:]))
        x, st, rl, tl, td = run_exact_solved(Au, bu, g_u, pert, most=20000)
        fx = max(0.0, float((ws_u[0] * (x[faces_u[0].below] - x[faces_u[0].above] + hx) * hx).sum())) / vol_box
        acc = rl <= 10 * T.RESIDUAL
        print(f"    a={mult_a:6.4f}*a_crit (min_ev={ev12[0]:+.2e}, tied={td}): st={st:5d} rec_left={rl:.2e} true_left={tl:.2e} ACC={str(acc):5s} max|x|={np.abs(x).max():.2e} f_err={(fx/f_ref-1)*100:+8.2f}%")


def test_real_bed_rims():
    print("\n" + "=" * 72)
    print("A3 REAL-BED `with_rims` ACTIVATION RATE (bed_held_300MPa & bed_opened_50MPa)")
    print("=" * 72)
    for fname in ("bed_held_300MPa.npz", "bed_opened_50MPa_nothing_tied.npz"):
        with np.load(BED_DIR / fname, allow_pickle=False) as z:
            given = dict(points_um=z["points_um"], body=z["body"], is_am=z["is_am"], radius_um=z["radius_um"],
                         sides_um=tuple(float(q) for q in z["sides_um"]), cell_um=float(z["cell_um"]),
                         floor_um=0.0, lid_um=float(z["lid_um"]))
        given["made"] = np.vstack([A.directions(k) for k in np.bincount(given["body"])])
        skins, _ = A.surfaces(given["points_um"], given["body"], given["made"], given["sides_um"], given["cell_um"])
        grid = T.Grid(given["sides_um"], 0.0, given["lid_um"], 0.5 * given["cell_um"])
        label = T.filled(skins, grid)
        touch_um = A.TOUCH * given["cell_um"]
        for kind in ("SE", "AM"):
            carrier = given["is_am"] == (kind == "AM")
            three = T.with_rims(T.neighbours(label, carrier, skins, grid, given["sides_um"], touch_um), label.shape)
            n_open_diff = sum(int((f.differ & f.open).sum()) for f in three)
            n_shut_diff = sum(int((f.differ & (~f.open)).sum()) for f in three)
            n_rim_diff = sum(int((f.differ & f.open & (f.rims > 0)).sum()) for f in three)
            n_rim_all = sum(int((f.open & (f.rims > 0)).sum()) for f in three)
            # Also compare T.read WITH RIM=1.554 vs RIM=1.0!
            r_on = T.read(**given, voxel=0.5, carriers=(kind,), axes="z")["carriers"][kind]["answers"][0]
            was = T.RIM
            T.RIM = 1.0
            try:
                r_off = T.read(**given, voxel=0.5, carriers=(kind,), axes="z")["carriers"][kind]["answers"][0]
            finally:
                T.RIM = was
            print(f"  {fname[:12]} {kind}: open_inter={n_open_diff}, shut_inter={n_shut_diff}, open_inter_with_rim>0={n_rim_diff} ({100*n_rim_diff/max(1,n_open_diff):.1f}%), all_open_with_rim>0={n_rim_all}")
            print(f"     f_z(RIM)={r_on['f_z']:.5f} vs f_z(noRIM)={r_off['f_z']:.5f} ({(r_on['f_z']/r_off['f_z']-1)*100 if r_off['f_z']>0 else 0:+.2f}%) | f_z_in(RIM)={r_on['f_z_inside']:.5f} vs noRIM={r_off['f_z_inside']:.5f} ({(r_on['f_z_inside']/r_off['f_z_inside']-1)*100:+.2f}%)")


def test_a1_isolated_triple_junction():
    print("\n" + "=" * 72)
    print("A1 ISOLATION: PAIR (0, 2) WITH vs WITHOUT 3RD GRAIN AT TRIPLE JUNCTION")
    print("=" * 72)
    cell = 0.125
    sides = (20.0, 20.0)
    r_se = 0.5
    d_cc = 0.72
    c0 = np.array([10.0, 10.0, 5.0])
    c1 = c0 + np.array([d_cc, 0.0, 0.0])
    c2 = c0 + np.array([0.5 * d_cc, math.sqrt(3) / 2 * d_cc, 0.0])
    centres = [c0, c1, c2]
    g01, g02, g12 = -0.20 * cell, -0.01 * cell, -0.10 * cell
    for spacing in (0.7, 0.35):
        n_se = max(12, int(math.ceil(4.0 * math.pi * r_se * r_se / (spacing * cell) ** 2 - 1e-6)))
        u_dir = A.directions(n_se)
        shapes = []
        for idx in range(3):
            p = r_se * u_dir.copy()
            for jdx in range(3):
                if idx == jdx:
                    continue
                v = centres[jdx] - centres[idx]
                dist = np.linalg.norm(v)
                u = v / dist
                gp = {(0, 1): g01, (1, 0): g01, (0, 2): g02, (2, 0): g02, (1, 2): g12, (2, 1): g12}[(idx, jdx)]
                at = 0.5 * (dist - gp)
                over = np.maximum(p @ u - at, 0.0)
                p = p - over[:, None] * u
            shapes.append(centres[idx] + p)
        for t in (0.0, 0.05):
            # 3-grain reading (0=AM, 1=AM, 2=SE)
            got3 = A.read(np.vstack(shapes), np.repeat([0, 1, 2], n_se), [True, True, False], np.vstack([u_dir] * 3), [r_se] * 3, sides, cell, touch=t)
            a02_with = {(p["a"], p["b"]): p["area_um2"] for p in got3["pairs"]}[(0, 2)]
            a01_with = {(p["a"], p["b"]): p["area_um2"] for p in got3["pairs"]}[(0, 1)]
            # Identical cut shapes of grains 0 & 2 ONLY (remove grain 1, keeping the EXACT same cut geometry on 0 & 2!)
            got2 = A.read(np.vstack([shapes[0], shapes[2]]), np.repeat([0, 1], n_se), [True, False], np.vstack([u_dir] * 2), [r_se] * 2, sides, cell, touch=t)
            a02_alone = got2["area_um2"]["AM-SE"]
            got2_01 = A.read(np.vstack([shapes[0], shapes[1]]), np.repeat([0, 1], n_se), [True, True], np.vstack([u_dir] * 2), [r_se] * 2, sides, cell, touch=t)
            a01_alone = got2_01["area_um2"]["AM-AM"]
            print(f"  sp={spacing} touch={t:4.2f}: A02(alone)={a02_alone:.4f} -> A02(with g1)={a02_with:.4f} (PURE STEAL={(a02_with/a02_alone-1)*100:+6.2f}%) | A01(alone)={a01_alone:.4f} -> A01(with g2)={a01_with:.4f} ({(a01_with/a01_alone-1)*100:+6.2f}%)")


def test_a2_legit_erasure():
    print("\n" + "=" * 72)
    print("A2 LEGITIMATE EXTRUSION / SHARP WEDGE CONTACT ERASURE (12c, STRAY=1.5c)")
    print("=" * 72)
    # Build a legitimate SE grain with a localized plastic squeeze into a narrow corner (sharp cone/finger tip)
    # where the tip point moves 1.8 cells from its ring median -> STRAY=1.5c falsely flags it as stray and ERASES its contact!
    c_um = 1.0 / 12.0
    r_se = 0.5
    sides = (20.0, 20.0)
    n = max(12, int(math.ceil(4.0 * math.pi * r_se * r_se / (0.7 * c_um) ** 2 - 1e-6)))
    u = A.directions(n)
    mesh = A.Mesh(u)
    # Stretch a small polar cap (the apex + its 1st ring) into a narrow 0.30 um wedge (smoothly extruded along +z)
    p0 = r_se * u.copy()
    top_i = int(u[:, 2].argmax())
    ring1 = mesh.ring[top_i]
    ring1 = ring1[ring1 >= 0]
    p0[top_i, 2] += 2.2 * c_um   # apex extruded 2.2 cells = 0.183 um beyond ring1 (e.g. squeezed into tight pore throat!)
    p0[ring1, 2] += 0.5 * c_um   # ring1 follows smoothly by 0.5 cells -> apex-to-ring1 median = 1.7 cells > 1.5 cells!
    p0 += np.array([10.0, 10.0, 5.0])
    top_z = p0[:, 2].max()
    # Neighbour grain 1 touches that extruded tip (overlaps by 0.3 cells)
    p1 = r_se * u + np.array([10.0, 10.0, top_z + r_se - 0.3 * c_um])
    pts = np.vstack([p0, p1])
    body = np.repeat([0, 1], n)
    made = np.vstack([u, u])
    got_with = A.read(pts, body, [False, False], made, [r_se, r_se], sides, c_um)
    was = A.STRAY
    A.STRAY = 1e9
    try:
        got_true = A.read(pts, body, [False, False], made, [r_se, r_se], sides, c_um)
    finally:
        A.STRAY = was
    print(f"  Extruded SE tip (apex +1.7c above ring1): WITHOUT brought_back -> contacts={got_true['contacts']['SE-SE']}, area={got_true['area_um2']['SE-SE']:.5f} um2")
    print(f"                                            WITH    brought_back -> left_behind={got_with['left_behind']}, contacts={got_with['contacts']['SE-SE']}, area={got_with['area_um2']['SE-SE']:.5f} um2 (CONTACT ERASED!)")


if __name__ == "__main__":
    test_a5_hold3_silent_wrong_answer()
    test_real_bed_rims()
    test_a1_isolated_triple_junction()
    test_a2_legit_erasure()
