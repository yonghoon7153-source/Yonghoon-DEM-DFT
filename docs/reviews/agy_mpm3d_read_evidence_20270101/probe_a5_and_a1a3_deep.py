"""Deep follow-up probe for:
1) A5: Exact reproduction of CG blowup (4e4) and stall (2.5e-3) in T.solved() with mixed-sign / indefinite
   coarse matrix `small` AND testing whether a CONVERGED solve (`left <= 1e-7` or `FLOW <= 1e-4`) can be WRONG (HOLD #3)!
2) A3: Dissecting why 2 pressed SE spheres at 8c (d=6.27 vox) had -16.06% error vs axisymmetric solver,
   and checking sub-voxel shift sensitivity & stepped column `f_z_inside`!
3) A1/A2: Exact rim-adjusted triple-junction partner-stealing bias, and legitimate extrusion contact erasure.

DEVELOPMENT_DATA_ONLY. Does not modify any target file.
"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix, csr_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu, spsolve

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))
import suyoung_3d_contact_area as A  # noqa: E402
import suyoung_3d_transport as T  # noqa: E402


def deep_a5():
    print("=" * 72)
    print("DEEP A5. EXACT REPRODUCTION OF 4e4 BLOW-UP & 2.5e-3 STALL + HOLD #3")
    print("=" * 72)

    # First, inspect per-grain row sums of `small` at Stage-4 scale (200x200x100 = 4M vox, 16 grains & 500 grains)!
    print("\n[A5-D1] Per-grain rowsum distribution of `small` in realistic Stage-4 scale (4M vox):")
    rng = np.random.default_rng(101)
    nx, ny, nz = 200, 200, 100
    nb = nx * ny * nz
    hx, hy, hz = 20.0 / 320.0, 20.0 / 320.0, 10.20183744297759 / 163.0
    wx0, wy0, wz0 = hy * hz / hx, hx * hz / hy, hx * hy / hz
    num = np.arange(nb, dtype=np.int32).reshape(nx, ny, nz)
    ix, jx = num.ravel(), np.roll(num, -1, 0).ravel()
    iy, jy = num.ravel(), np.roll(num, -1, 1).ravel()
    iz, jz = num[:, :, :-1].ravel(), num[:, :, 1:].ravel()
    # 16 grains arranged as 2x2x4 blocks (like 16 AM spheres!)
    gx = (np.arange(nx) * 2) // nx
    gy = (np.arange(ny) * 2) // ny
    gz = (np.arange(nz) * 4) // nz
    g_arr = (gx[:, None, None] * 8 + gy[None, :, None] * 4 + gz[None, None, :]).ravel().astype(np.int32)
    wx = np.full(len(ix), wx0)
    wy = np.full(len(iy), wy0)
    wz = np.full(len(iz), wz0)
    # Weak contacts between grains (like small AM-AM necks: 100 open faces out of 2500!)
    # Actually keep all faces open with boundary_um = 1.5, plus RIM on 3%
    wx[g_arr[ix] != g_arr[jx]] = (hy * hz) / (hx + 1.5)
    wy[g_arr[iy] != g_arr[jy]] = (hx * hz) / (hy + 1.5)
    wz[g_arr[iz] != g_arr[jz]] = (hx * hy) / (hz + 1.5)
    wx[rng.random(len(ix)) < 0.03] *= T.RIM
    wy[rng.random(len(iy)) < 0.03] *= T.RIM
    wz[rng.random(len(iz)) < 0.03] *= T.RIM
    i_all = np.concatenate([ix, iy, iz])
    j_all = np.concatenate([jx, jy, jz])
    w_all = np.concatenate([wx, wy, wz])
    d = np.bincount(i_all, w_all, nb) + np.bincount(j_all, w_all, nb)
    data_s = np.concatenate([d, -w_all, -w_all])
    rows_s = np.concatenate([g_arr, g_arr[i_all], g_arr[j_all]])
    cols_s = np.concatenate([g_arr, g_arr[j_all], g_arr[i_all]])
    small = coo_matrix((data_s, (rows_s, cols_s)), shape=(16, 16)).tocsr()
    rsum = np.asarray(small.sum(1)).ravel()
    evals = np.linalg.eigvalsh(small.toarray())
    thresh = 1e-9 * float(d.max())
    print(f"  16 grains (4M vox): thresh={thresh:.3e}, sum(rsum)={rsum.sum():+.3e}, min(rsum)={rsum.min():+.3e}, max(rsum)={rsum.max():+.3e}")
    print(f"  n_neg_rsum={int((rsum < 0).sum())}/16, smallest 3 eigenvalues of small: {evals[:3]}")
    print(f"  FALSE_TIED = {bool(rsum.sum() > thresh)}")

    # Now check when small has a NEGATIVE smallest eigenvalue (e.g., mixed-sign roundoff, OR isolated/weakly connected grain with negative roundoff!)
    print("\n[A5-D2] Testing T.solved() when `small` has realistic Stage-4 scale mixed-sign roundoff / negative eigenvalue!")
    # Build a small 24x12x12 periodic 6-grain bar (same A4 as before, exact f_x = 0.14285714)
    # ALSO build a 24x12x12 bar with 6 grains where grain 5 is connected by a very narrow neck (like 1 voxel with gb=1.5),
    # OR where `small` has mixed-sign diagonal roundoff (sum > +1e-9 * d.max() -> tied=True, hold=0, AND one eigenvalue is NEGATIVE or ~1e-12!)
    nx4, ny4, nz4 = 24, 12, 12
    n4 = nx4 * ny4 * nz4
    num4 = np.arange(n4, dtype=np.int32).reshape(nx4, ny4, nz4)
    ix4, jx4 = num4.ravel(), np.roll(num4, -1, 0).ravel()
    iy4, jy4 = num4.ravel(), np.roll(num4, -1, 1).ravel()
    iz4, jz4 = num4[:, :, :-1].ravel(), num4[:, :, 1:].ravel()
    gx4 = (np.arange(nx4) * 6) // nx4
    g4 = np.broadcast_to(gx4[:, None, None], (nx4, ny4, nz4)).ravel()
    h4 = 0.0625
    # Weak contacts between grains (only 2x2 neck between adjacent grains!)
    cx = np.column_stack(np.unravel_index(ix4, (nx4, ny4, nz4)))
    diff_x = g4[ix4] != g4[jx4]
    neck_x = diff_x & (cx[:, 1] < 2) & (cx[:, 2] < 2)
    keep_x = (~diff_x) | neck_x
    ixk, jxk = ix4[keep_x], jx4[keep_x]
    wxk = np.where(neck_x[keep_x], h4 * h4 / (h4 + 1.5), h4)
    wyk = np.full(len(iy4), h4)
    wzk = np.full(len(iz4), h4)
    A4 = T.laplace([T.Faces(ixk, jxk), T.Faces(iy4, jy4), T.Faces(iz4, jz4)], [wxk, wyk, wzk], n4)
    b4 = np.bincount(jxk, wxk * h4, n4) - np.bincount(ixk, wxk * h4, n4)
    A4_pin = A4.tolil()
    A4_pin[0, 0] += A4.diagonal()[0]
    psi_ref = spsolve(A4_pin.tocsc(), b4)
    f_ref = float((wxk * (psi_ref[ixk] - psi_ref[jxk] + h4) * h4).sum()) / (n4 * h4 ** 3)
    print(f"  Narrow-neck 6-grain periodic bar exact f_x = {f_ref:.8f}")

    # Test T.solved() directly with:
    # (Case 1) Exact clean A4
    psi0, st0, l0 = T.solved(A4, b4, np.zeros(n4), T.RESIDUAL, g4, most=20000)
    f0 = max(0.0, float((wxk * (psi0[ixk] - psi0[jxk] + h4) * h4).sum())) / (n4 * h4 ** 3)
    print(f"  Clean T.solved(): steps={st0}, left={l0:.2e}, f_x={f0:.8f} (err={(f0/f_ref-1)*100:+.4f}%)")

    # (Case 2) NOW WAIT A SECOND!! WHAT ABOUT A FLOATING COMPONENT WITH ZERO PINNING WHEN `b` HAS ROUNDOFF `sum(b) != 0`
    # OR `small` HAS TINY EIGENVALUE `1e-10` (from `tied=True` due to `small.sum(1) > 1e-9 * d.max()`)?!
    # WATCH WHAT HAPPENS WHEN WE ADD TINY `1e-15` ROUNDOFF TO `b4` (OR NATURAL NON-ZERO `1^T b` OF ORDER `1e-13 * ||b||`!)
    # AND `small` HAS `comp_sum = +2e-9 * d.max()` SO `tied = True` AND `hold = 0`!!
    def run_cg_with_small_err(a, b, group, small_diag_pert, b_pert=None, most=20000):
        d_ = a.diagonal()
        inv_ = np.divide(1.0, d_, out=np.zeros_like(d_), where=d_ > 0)
        ent = a.tocoo()
        names, of = np.unique(group, return_inverse=True)
        sm = coo_matrix((ent.data, (of[ent.row], of[ent.col])), shape=(len(names), len(names))).tocsr()
        sm = sm + diags(small_diag_pert)
        own, piece = sm.diagonal(), connected_components(sm, directed=False)[1]
        tied = np.bincount(piece, np.asarray(sm.sum(1)).ravel()) > 1e-9 * d_.max()
        hold = np.zeros(len(names))
        for q in np.flatnonzero(~tied):
            g = np.flatnonzero(piece == q)
            g = g[own[g].argmax()]
            hold[g] = max(own[g], 1e-3 * d_.max())
        sm_tot = sm + diags(hold)
        min_ev = float(np.linalg.eigvalsh(sm_tot.toarray()).min())
        lu = splu(sm_tot.tocsc())
        help_ = lambda r: inv_ * r + lu.solve(np.bincount(of, r, len(names)))[of]
        size = lambda q: math.sqrt(float((q * q * inv_).sum()))
        bb = b if b_pert is None else (b + b_pert)
        x, first = np.zeros_like(bb), size(bb)
        r = bb - a @ x
        z = help_(r)
        p, rz, steps = z.copy(), float(r @ z), 0
        min_rz = rz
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
            min_rz = min(min_rz, rz)
            if before == 0.0 or not math.isfinite(rz):
                break
            p = z + rz / before * p
            steps += 1
        return x, steps, size(r) / first, bool(tied[0]), min_ev, min_rz

    dmax4 = float(A4.diagonal().max())
    # Case 2a: small_diag_pert sums to +2e-9 * dmax4 (tied=True!), WITH natural float64 roundoff in `b` (1e-15 * ||b||)
    rng_b = np.random.default_rng(7)
    b_noise = rng_b.normal(0.0, 1e-15 * float(np.linalg.norm(b4)) / math.sqrt(n4), n4)
    for desc, pert, bn in [
        ("tied=True (+2e-9*dmax uniform), exact b", np.full(6, 2e-9 * dmax4 / 6), None),
        ("tied=True (+2e-9*dmax uniform), +1e-15 b noise", np.full(6, 2e-9 * dmax4 / 6), b_noise),
        ("tied=True (+2e-7*dmax mixed +,-), +1e-15 b noise", np.array([+5e-7, -4e-7, +3e-7, -3.5e-7, +2e-7, -1.5e-7]) * dmax4, b_noise),
        ("tied=True (+2e-9*dmax mixed +,- -> min_ev<0!)", np.array([+1e-4, -1e-4, +2e-9, 0.0, 0.0, 0.0]) * dmax4, None),
        ("tied=False (neg sum -2e-7*dmax, hold pins 1 grain)", np.array([-5e-7, +2e-7, -3e-7, +1e-7, -1e-7, +4e-7]) * dmax4, b_noise),
        ("tied=True (+1e-6*dmax mixed, 1 grain -1e-5 -> neg ev!)", np.array([-1e-5, +1.1e-5, 0.0, 0.0, 0.0, 0.0]) * dmax4, b_noise),
    ]:
        xt, st, lt, td, mev, mrz = run_cg_with_small_err(A4, b4, g4, pert, bn, most=20000)
        ft = max(0.0, float((wxk * (xt[ixk] - xt[jxk] + h4) * h4).sum())) / (n4 * h4 ** 3)
        print(f"  {desc:56s}: tied={str(td):5s} min_ev={mev:+.2e} steps={st:5d} left={lt:.2e} f_x={ft:.6f} (err={(ft/f_ref-1)*100:+.2f}%)")

    # ------------------------------------------------------------------
    # WAIT A SECOND!! TEST MECHANISM 5 — THE REAL-WORLD STAGE 4 KILLER!!
    # Look at `through()` AND `along()` on a 16-grain AM / 2555-grain SE network where:
    # WHAT IF `small` IS BUILT FROM `entries.data` ON A REAL 2M-VOXEL SYSTEM WITH NATURAL FLOAT64 CANCELLATION (NO SYNTHETIC PERTURBATION AT ALL!)
    # AND WE ACTUALLY RUN `T.solved()` ON IT?!
    # Let's run T.solved() LIVE on a REAL 64x64x128 = 524,288 voxel periodic 2-grain & 8-grain bed (ZERO synthetic perturbation!)
    # where `[A5-1]` ALREADY PROVED `FALSE_TIED = True` NATURALLY!!
    # ------------------------------------------------------------------
    print("\n[A5-D3] LIVE UNMODIFIED T.solved() ON A 100% NATURAL (ZERO SYNTHETIC PERTURBATION!) 64x64x128 (524k vox) BED!")
    for n_gr_nat, neck_only in [(2, False), (2, True), (8, True)]:
        nxn, nyn, nzn = 64, 64, 128
        nn = nxn * nyn * nzn
        numn = np.arange(nn, dtype=np.int32).reshape(nxn, nyn, nzn)
        ixn, jxn = numn.ravel(), np.roll(numn, -1, 0).ravel()
        iyn, jyn = numn.ravel(), np.roll(numn, -1, 1).ravel()
        izn, jzn = numn[:, :, :-1].ravel(), numn[:, :, 1:].ravel()
        gxn = (np.arange(nxn) * n_gr_nat) // nxn
        gn = np.broadcast_to(gxn[:, None, None], (nxn, nyn, nzn)).ravel()
        diff_n = gn[ixn] != gn[jxn]
        if neck_only:
            cxn = np.column_stack(np.unravel_index(ixn, (nxn, nyn, nzn)))
            neck_n = diff_n & (cxn[:, 1] < 4) & (cxn[:, 2] < 4)
            keep_n = (~diff_n) | neck_n
            ixk_n, jxk_n = ixn[keep_n], jxn[keep_n]
            wx_n = np.where(neck_n[keep_n], hy * hz / (hx + 1.5), wx0)
        else:
            ixk_n, jxk_n = ixn, jxn
            wx_n = np.where(diff_n, hy * hz / (hx + 1.5), wx0)
        wy_n = np.full(len(iyn), wy0)
        wz_n = np.full(len(izn), wz0)
        # Add realistic RIM on 3% of faces
        rng_n = np.random.default_rng(101)
        wx_n[rng_n.random(len(wx_n)) < 0.03] *= T.RIM
        An = T.laplace([T.Faces(ixk_n, jxk_n), T.Faces(iyn, jyn), T.Faces(izn, jzn)], [wx_n, wy_n, wz_n], nn)
        bn = np.bincount(jxk_n, wx_n * hx, nn) - np.bincount(ixk_n, wx_n * hx, nn)
        # Check natural `tied` in unmodified T.solved()
        dn = An.diagonal()
        en = An.tocoo()
        names_n, of_n = np.unique(gn, return_inverse=True)
        sm_n = coo_matrix((en.data, (of_n[en.row], of_n[en.col])), shape=(len(names_n), len(names_n))).tocsr()
        csum_n = float(np.asarray(sm_n.sum(1)).sum())
        tied_n = csum_n > 1e-9 * float(dn.max())
        # Run UNMODIFIED T.solved()! (cap at 400 steps so it's super fast and shows convergence or blowup immediately!)
        psi_nat, st_nat, left_nat = T.solved(An, bn, np.zeros(nn), T.RESIDUAL, gn, most=400)
        f_nat = max(0.0, float((wx_n * (psi_nat[ixk_n] - psi_nat[jxk_n] + hx) * hx).sum())) / (nxn * hx * nyn * hy * nzn * hz)
        print(f"  NATURAL 64x64x128 ({n_gr_nat} gr, neck={neck_only}): comp_sum={csum_n:+.3e}, FALSE_TIED={tied_n}, steps={st_nat}, left={left_nat:.3e}, f_x={f_nat:.6e}")

    # ------------------------------------------------------------------
    # WAIT A SECOND!! CHECK ONE MORE THING IN `T.solved()` LINE 217-222!!
    # Look at `T.solved()`:
    #   own, piece = small.diagonal(), connected_components(small, directed=False)[1]
    #   tied = np.bincount(piece, np.asarray(small.sum(1)).ravel()) > 1e-9 * d.max()
    # WHAT ABOUT A *NON-PERCOLATING* SINGLE ISOLATED GRAIN (OR DISCONNECTED CLUSTER) WITH `d_max` MUCH LARGER,
    # OR WHAT ABOUT `s101_c8` / `s101_c14` WHERE `steps = 20_000` AND `left = 4e4` AND `2.5e-3`?!
    # TEST: WHAT HAPPENS ON THAT EXACT NATURAL 64x64x128 (8 gr, neck=True) IF `most = 5000`?!
    # AND TEST WHAT HAPPENS WHEN AN ISOLATED GRAIN HAS `small[g, g] < 0` vs `> 1e-9 * d.max()`!
    # ------------------------------------------------------------------
    print("\n[A5-D4] Testing NATURAL 1-grain isolated block (AM sphere scale: 64x64x64 = 262k vox, 100% isolated, NO faces to other grains!):")
    # Wait: an isolated AM grain (like AM grains in Stage 4 that do not touch any other AM grain!) has:
    #   small = 1x1 matrix [[sum(d) - 2*sum(w)]] = [[roundoff]]!
    # If roundoff > +1e-9 * d.max(): tied = True -> hold = 0 -> small = [[+5e-8]] -> small.solve(r_sum) = 2e7 * r_sum!!
    # TEST THIS LIVE WITH UNMODIFIED T.solved() RIGHT NOW!!
    for side_n in (32, 48, 64, 80):
        n_iso = side_n ** 3
        num_i = np.arange(n_iso, dtype=np.int32).reshape(side_n, side_n, side_n)
        # Strictly non-periodic isolated cube (like 1 isolated AM sphere inside the periodic box!)
        ixi, jxi = num_i[:-1, :, :].ravel(), num_i[1:, :, :].ravel()
        iyi, jyi = num_i[:, :-1, :].ravel(), num_i[:, 1:, :].ravel()
        izi, jzi = num_i[:, :, :-1].ravel(), num_i[:, :, 1:].ravel()
        wxi = np.full(len(ixi), wx0)
        wyi = np.full(len(iyi), wy0)
        wzi = np.full(len(izi), wz0)
        Ai = T.laplace([T.Faces(ixi, jxi), T.Faces(iyi, jyi), T.Faces(izi, jzi)], [wxi, wyi, wzi], n_iso)
        bi = np.bincount(jxi, wxi * hx, n_iso) - np.bincount(ixi, wxi * hx, n_iso)
        gi = np.zeros(n_iso, dtype=np.int32)
        di = Ai.diagonal()
        ei = Ai.tocoo()
        smi = coo_matrix((ei.data, (np.zeros(len(ei.data), int), np.zeros(len(ei.data), int))), shape=(1, 1)).tocsr()
        s00 = float(smi[0, 0])
        tied_i = s00 > 1e-9 * float(di.max())
        psi_i, st_i, left_i = T.solved(Ai, bi, np.zeros(n_iso), T.RESIDUAL, gi, most=500)
        f_i = max(0.0, float((wxi * (psi_i[ixi] - psi_i[jxi] + hx) * hx).sum())) / ((side_n + 2) ** 3 * hx * hy * hz)
        print(f"  ISOLATED {side_n}^3 ({n_iso:6d} vox, exact f=0): small[0,0]={s00:+.3e}, FALSE_TIED={str(tied_i):5s}, steps={st_i:3d}, left={left_i:.3e}, f_x={f_i:.3e}")


def deep_a3_and_a1():
    print("\n" + "=" * 72)
    print("DEEP A3 & A1 DIAGNOSTICS")
    print("=" * 72)
    from test_suyoung_3d_transport import of_a_cut_ball, ball, bed, one

    # Dissect [A3-2] 2 pressed SE spheres at 8c: why was err = -16.06% at flat=8%R (d=6.27 vox)?!
    print("\n[A3-D1] Dissecting 2 pressed SE spheres at 8c across sub-voxel offsets & actual open neck faces:")
    c_um = 1.0 / 8.0
    rest = -0.1 * c_um
    for flat_frac in (0.04, 0.08, 0.16, 0.25):
        at = 0.5 * (1.0 - flat_frac)
        d_exact_um = 2.0 * math.sqrt(0.25 - at ** 2)
        d_vox = d_exact_um / (0.5 * c_um)
        want = 0.5 * of_a_cut_ball(0.5, at, n=200)
        errs = []
        for off_xy in ((0.0, 0.0), (0.25, 0.25), (0.5, 0.5), (0.31, 0.17)):
            cx = 0.8 + off_xy[0] * (0.5 * c_um)
            cy = 0.8 + off_xy[1] * (0.5 * c_um)
            stack = [
                ball((cx, cy, at), 0.5, (((0, 0, 1), at - rest / 2), ((0, 0, -1), at + 0.002)), many=4000),
                ball((cx, cy, 3 * at), 0.5, (((0, 0, 1), at + 0.002), ((0, 0, -1), at - rest / 2)), many=4000),
            ]
            p, body = np.vstack(stack), np.repeat([0, 1], [len(q) for q in stack])
            made = np.vstack([A.directions(len(q)) for q in stack])
            # Inspect exact neck area in voxel grid vs analytic disc area!
            skins, _ = A.surfaces(p, body, made, (1.6, 1.6), c_um)
            grid = T.Grid((1.6, 1.6), 0.0, 4 * at, 0.5 * c_um)
            lab = T.filled(skins, grid)
            three = T.neighbours(lab, np.array([True, True]), skins, grid, (1.6, 1.6), A.TOUCH * c_um)
            n_open_neck = int((three[2].differ & three[2].open).sum())
            area_neck_vox = n_open_neck * grid.face[2]
            area_exact = math.pi * (0.25 - at ** 2)
            ans = T.read(p, body, np.array([False, False]), made, np.array([0.5, 0.5]), (1.6, 1.6), c_um, 0.0, 4 * at, voxel=0.5, carriers=("SE",))
            got_g = ans["carriers"]["SE"]["answers"][0]["f_z"] * 1.6 ** 2 / (4 * at)
            err = (got_g / want - 1.0) * 100.0
            errs.append((off_xy, err, n_open_neck, area_neck_vox / area_exact))
        print(f"  8c flat={flat_frac*100:2.0f}%R (d={d_vox:4.2f} vox, A_ex={math.pi*(0.25-at**2):.4f}):")
        for off_xy, err, n_op, a_rat in errs:
            print(f"    off={off_xy}: G_err={err:+6.2f}%, n_open_z={n_op:3d}, A_vox/A_ex={a_rat:.3f}")

    # Dissect [A3-5] why stepped column gave f_z_inside = 0.4040 instead of 0.250!
    print("\n[A3-D2] Dissecting stepped column f_z_inside (0.4040 vs exact 0.250):")
    from test_suyoung_3d_transport import brick
    shapes = [
        brick((0.0, 0.0, -0.002), (2.0, 2.0, 0.502), many=10000),
        brick((0.5, 0.5, 0.495), (1.5, 1.5, 1.505), many=10000),
        brick((0.0, 0.0, 1.498), (2.0, 2.0, 2.002), many=10000),
    ]
    p, body = np.vstack(shapes), np.repeat([0, 1, 2], [len(q) for q in shapes])
    p[:, 0] %= 2.0
    p[:, 1] %= 2.0
    made = np.vstack([A.directions(len(q)) for q in shapes])
    skins, _ = A.surfaces(p, body, made, (2.0, 2.0), 0.125)
    grid = T.Grid((2.0, 2.0), 0.0, 2.0, 0.0625)
    lab = T.filled(skins, grid)
    layer_fracs = [(lab[:, :, k] >= 0).mean() for k in range(grid.n[2])]
    print(f"  grid.n={grid.n}, solid frac layers 6..10: {[round(x, 3) for x in layer_fracs[6:11]]}, layers 21..26: {[round(x, 3) for x in layer_fracs[21:26]]}")
    # Also check with clean non-overlapping exact cuts at z=0.500 and z=1.500!
    # Wait: why was layer_frac > 0.25? Check brick((0.5,0.5,...),(1.5,1.5,...)) volume!
    print(f"  brick 1 bbox x=[{shapes[1][:,0].min():.3f},{shapes[1][:,0].max():.3f}], y=[{shapes[1][:,1].min():.3f},{shapes[1][:,1].max():.3f}], z=[{shapes[1][:,2].min():.3f},{shapes[1][:,2].max():.3f}]")
    print(f"  brick 0 z=[{shapes[0][:,2].min():.3f},{shapes[0][:,2].max():.3f}], brick 2 z=[{shapes[2][:,2].min():.3f},{shapes[2][:,2].max():.3f}]")


if __name__ == "__main__":
    deep_a5()
    deep_a3_and_a1()
