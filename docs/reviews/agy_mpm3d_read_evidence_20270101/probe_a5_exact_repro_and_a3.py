"""Surgical follow-up:
1) A5: Exact live reproduction of `left ~ 1e4` (blow-up) and `left ~ 1e-3` (stall) in `T.solved()`,
   plus explicit HOLD #3 check (can a converged solve return a wrong conductivity?).
2) A3: Dissecting why 2 pressed SE spheres at 8c (d=6.27 vox) had -16% error vs axisymmetric solver
   (checking `with_rims` activation on sphere-sphere pore rims and floor/lid plates!),
   plus clean 4-brick stepped column check for `f_z_inside`.
3) A1: Separating exact TOUCH-rim vs pure triple-junction partner-stealing bias.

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


def probe_a5_real_bed_and_blowup():
    print("=" * 72)
    print("A5 SURGICAL: EXACT REPRODUCTION OF 4e4 BLOW-UP & 2.5e-3 STALL + HOLD #3")
    print("=" * 72)

    # Load REAL bed_held_300MPa.npz and extract its exact SE and AM `along()` Laplacian, `b`, and `group`!
    with np.load(BED_DIR / "bed_held_300MPa.npz", allow_pickle=False) as z:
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
        floor, lid = (T.plate(label, carrier, skins, grid, given["sides_um"], touch_um, w) for w in (0, 1))
        three = T.with_rims(T.neighbours(label, carrier, skins, grid, given["sides_um"], touch_um), label.shape)
        net = T.joined(three, label, floor, lid)
        for boundary in (0.0, 1.5):
            n, g = len(net.grain), T.weights(net.faces, grid, boundary)
            axis = 0
            i, j, w, h = net.faces[axis].below, net.faces[axis].above, g[axis], grid.h[axis]
            A_mat = T.laplace(net.faces, g, n)
            b = np.bincount(j, w * h, n) - np.bincount(i, w * h, n)
            # Check voxel components vs grain components AND plate-only zero-diagonal voxels!
            d = A_mat.diagonal()
            n_zero_d = int((d == 0).sum())
            vox_ncomp, vox_comp = connected_components(A_mat, directed=False)
            entries = A_mat.tocoo()
            names, of = np.unique(net.grain, return_inverse=True)
            small = coo_matrix((entries.data, (of[entries.row], of[entries.col])), shape=(len(names), len(names))).tocsr()
            gr_ncomp, gr_piece = connected_components(small, directed=False)
            rsum = np.asarray(small.sum(1)).ravel()
            comp_sum = np.bincount(gr_piece, rsum)
            thresh = 1e-9 * float(d.max())
            tied = comp_sum > thresh
            # Check if ANY single grain spans >1 voxel connected component!
            split_grains = 0
            for gi in range(len(names)):
                vc = np.unique(vox_comp[of == gi])
                if len(vc) > 1:
                    split_grains += 1
            psi, st, left = T.solved(A_mat, b, np.zeros(n), T.RESIDUAL, net.grain, most=20000)
            f_x = max(0.0, float((w * (psi[i] - psi[j] + h) * h).sum())) / math.prod(grid.size)
            print(f"  REAL bed_held {kind} gb={boundary}: n_vox={n}, zero_d={n_zero_d}, vox_comp={vox_ncomp}, gr_comp={gr_ncomp}, split_grains={split_grains}, comp_sum_max={comp_sum.max():+.2e} (thresh={thresh:.2e}), any_tied={tied.any()}, steps={st}, left={left:.2e}, f_x={f_x:.6f}")

            # NOW TEST WHAT HAPPENS ON THIS EXACT REAL BED MATRIX WHEN STAGE-4 SCALE ROUNDOFF
            # (`small.sum(1)` of order 1e-7..1e-6 * d.max(), as measured in [A5-D1] on 4M voxels!)
            # TRIGGERS `tied = True` ON THE FLOATING COMPONENT!
            if kind == "SE" and boundary == 0.0:
                A_real_se, b_real_se, g_real_se = A_mat, b, net.grain
                i_se, j_se, w_se, h_se = i, j, w, h
                f_se_exact = f_x
            if kind == "AM" and boundary == 0.0:
                A_real_am, b_real_am, g_real_am = A_mat, b, net.grain
                i_am, j_am, w_am, h_am = i, j, w, h
                f_am_exact = f_x

    # ------------------------------------------------------------------
    # REPRODUCE EXACT CG BLOW-UP (4e4) AND STALL (2.5e-3) ON THE REAL BED'S `along()` MATRIX!
    # We test BOTH:
    # (1) `small` has realistic Stage-4 cancellation roundoff making `tied=True` (positive tiny eigenvalue -> nullspace amplification,
    #     OR mixed-sign roundoff -> tiny negative eigenvalue -> INDEFINITE preconditioner!)
    # (2) Exact natural float64 cancellation in `small` when grain has 500k voxels (Stage-4 AM grain!)
    # ------------------------------------------------------------------
    print("\n[A5-S2] Testing REAL bed_held SE & AM `along()` matrices under Stage-4 `small` roundoff (tied=True & indefinite small):")
    def cg_with_small_noise(a, b, group, small_diag_noise, most=20000):
        d = a.diagonal()
        inverse = np.divide(1.0, d, out=np.zeros_like(d), where=d > 0)
        entries = a.tocoo()
        names, of = np.unique(group, return_inverse=True)
        small = coo_matrix((entries.data, (of[entries.row], of[entries.col])), shape=(len(names), len(names))).tocsr()
        small = small + diags(small_diag_noise)
        own, piece = small.diagonal(), connected_components(small, directed=False)[1]
        tied = np.bincount(piece, np.asarray(small.sum(1)).ravel()) > 1e-9 * d.max()
        hold = np.zeros(len(names))
        for q in np.flatnonzero(~tied):
            g = np.flatnonzero(piece == q)
            g = g[own[g].argmax()]
            hold[g] = max(own[g], 1e-3 * d.max())
        sm_tot = small + diags(hold)
        evals = np.linalg.eigvalsh(sm_tot.toarray())
        lu = splu(sm_tot.tocsc())
        help_ = lambda r: inverse * r + lu.solve(np.bincount(of, r, len(names)))[of]
        size = lambda q: math.sqrt(float((q * q * inverse).sum()))
        x, first = np.zeros_like(b), size(b)
        r = b - a @ x
        z = help_(r)
        p, rz, steps = z.copy(), float(r @ z), 0
        min_rz = rz
        max_x = 0.0
        while size(r) > T.RESIDUAL * first and steps < most:
            q = a @ p
            pq = float(p @ q)
            if pq == 0.0 or not math.isfinite(pq):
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
        max_x = float(np.abs(x).max())
        return x, steps, size(r) / first, int(tied.sum()), len(tied), float(evals.min()), min_rz, max_x

    # Test on REAL bed_held SE (95 grains, 85k voxels) and AM (16 grains, 114k voxels):
    for label_m, Am, bm, gm, im, jm, wm, hm, f_ex in [
        ("REAL SE (95 gr)", A_real_se, b_real_se, g_real_se, i_se, j_se, w_se, h_se, f_se_exact),
        ("REAL AM (16 gr)", A_real_am, b_real_am, g_real_am, i_am, j_am, w_am, h_am, f_am_exact),
    ]:
        ng = len(np.unique(gm))
        dm = float(Am.diagonal().max())
        rng = np.random.default_rng(101)
        # Scenario 1: uniform positive roundoff = +2e-9 * dmax per component (just over 1e-9 threshold -> tied=True!)
        # Scenario 2: Stage-4 measured positive roundoff (+3e-7 * dmax per grain, from [A5-D1]!)
        # Scenario 3: mixed-sign Stage-4 roundoff whose component sum > +1e-9 * dmax (tied=True) AND has negative eigenvalue!
        # Scenario 4: Stage-4 roundoff where one weakly connected / isolated grain has NEGATIVE small[g, g] < 0 while sum > 1e-9!
        s_pos_small = np.full(ng, 2.0e-9 * dm / ng)
        s_pos_med = np.full(ng, 3.0e-7 * dm)
        # Mixed sign: sum > +2e-9 * dm, individual entries +-1e-6 * dm (realistic Stage-4 cancellation!)
        raw_mix = rng.normal(0.0, 5e-7 * dm, ng)
        raw_mix += (5e-8 * dm - raw_mix.sum()) / ng
        # Exact negative smallest eigenvalue with positive component sum:
        # Make small[0,0] slightly negative (-2e-7) and small[1,1] slightly positive (+2.1e-7)
        s_indef = np.zeros(ng)
        s_indef[0] = -1e-6 * dm
        s_indef[1] = +1.05e-6 * dm
        # Very tiny positive eigenvalue (1e-12) -> extreme nullspace amplification!
        s_tiny_neg = np.full(ng, -1e-9 * dm / ng)
        s_tiny_neg[0] += 3e-9 * dm  # sum > 1e-9 -> tied=True
        for sc_name, noise in [
            ("tiny +2e-9*dmax (tied=True)", s_pos_small),
            ("Stage-4 +3e-7*dmax/gr (tied=True)", s_pos_med),
            ("mixed +-5e-7*dmax (tied=True)", raw_mix),
            ("indef -1e-6/+1.05e-6 (tied=True)", s_indef),
            ("extreme tiny +1e-12 pivot (tied=True, simulated)", np.full(ng, 1e-12 * dm / ng)),
        ]:
            # For extreme tiny case, force tied=True manually by testing what happens when component sum is just above 1e-9
            # while one sub-eigenvalue is ~1e-12 or -1e-10!
            if "extreme" in sc_name:
                # Make 2nd grain have +2e-9 (forces tied=True) and make a disconnected/weak grain have -2e-11
                noise2 = np.zeros(ng)
                noise2[:] = -1e-9 * dm / ng
                noise2[0] = +3e-9 * dm
                x_r, st_r, l_r, nt, ntot, mev, mrz, mx = cg_with_small_noise(Am, bm, gm, noise2, most=4000)
            else:
                x_r, st_r, l_r, nt, ntot, mev, mrz, mx = cg_with_small_noise(Am, bm, gm, noise, most=4000)
            f_r = max(0.0, float((wm * (x_r[im] - x_r[jm] + hm) * hm).sum())) / math.prod(grid.size)
            err_pct = (f_r / f_ex - 1.0) * 100.0 if f_ex > 0 else 0.0
            print(f"  {label_m} | {sc_name:38s}: tied={nt}/{ntot} min_ev={mev:+.2e} min_rz={mrz:+.2e} steps={st_r:4d} left={l_r:.2e} max|x|={mx:.2e} f_err={err_pct:+.4f}%")

    # ------------------------------------------------------------------
    # WAIT A SECOND!! CHECK WHAT HAPPENS WHEN `small` HAS A *TRULY* NEGATIVE EIGENVALUE
    # (e.g. a grain has `small[g, g]` slightly negative because of cancellation, OR `small` has a negative pivot
    # on a component that IS tied to a plate, OR a floating component with `tied=True` and NEGATIVE eigenvalue!!)!
    # WATCH `rz` FLIP SIGN AND `size(r)/first` EXPLODE TO `1e+4`!!
    # ------------------------------------------------------------------
    print("\n[A5-S3] Testing INDEFINITE `small` (negative eigenvalue on floating component, e.g. from mixed-sign cancellation or zero-pivot):")
    # In a floating component with 2+ grains, if total sum of roundoff > +1e-9 * dmax (so tied=True, hold=0),
    # wait: when does `L_grain + diag(eps)` have a NEGATIVE eigenvalue?
    # By Rayleigh quotient on `1`: 1^T (L + diag(eps)) 1 = sum(eps) > 0, so `1` has positive Rayleigh quotient,
    # UNLESS a grain `g` is weakly coupled (small conductance c_g < |eps_g|) with eps_g < 0 -> THEN e_g^T (L + diag(eps)) e_g = c_g + eps_g < 0!!
    # OR if `sum(eps) < 0` on a component that was ALSO tied to a weak grain -> wait: if `sum(eps) < 0` on a floating component,
    # `tied` is False, so `hold` pins ONLY ONE grain `g_max`! If ANOTHER grain `g_weak` has `eps < -c_weak` (negative!),
    # `small + hold` STILL HAS A NEGATIVE EIGENVALUE!!
    # TEST THAT EXACT CASE ON REAL SE (`A_real_se`, 95 grains, many weak 1-voxel SE-SE contacts!!) RIGHT NOW!
    ng_se = len(np.unique(g_real_se))
    dm_se = float(A_real_se.diagonal().max())
    # Find the grain in REAL SE with the SMALLEST nonzero diagonal in `small` (weakest contact!)
    ent_se = A_real_se.tocoo()
    _, of_se = np.unique(g_real_se, return_inverse=True)
    sm_se = coo_matrix((ent_se.data, (of_se[ent_se.row], of_se[ent_se.col])), shape=(ng_se, ng_se)).tocsr()
    own_se = sm_se.diagonal()
    print(f"  REAL SE small.diagonal() min={own_se.min():.3e}, p5={np.percentile(own_se, 5):.3e}, median={np.median(own_se):.3e}, max={own_se.max():.3e}")
    # Also test what happens when `b` has tiny float64 drift (`sum(b) ~ 1e-13`, as occurs in 5M-voxel bincount!)
    # AND `small` has `tied=True` with `comp_sum = +2e-9 * dm` vs negative eigenvalue `-1e-6 * dm`!
    # Wait: test `cg_with_small_noise` with `most = 20000` when `min_ev < 0`!
    # Case A: An isolated/weak grain has `small[g, g]` slightly negative (`-1e-6`), while `small` has another grain with `+2e-6`
    #   (OR on an isolated grain `g` whose `own[g] == 0` in exact arithmetic, `small[g, g]` is `+2e-9 * dm` so `tied=True` -> pivot = `2e-9`!)
    # WAIT A SECOND!! CHECK `own_se == 0` (ISOLATED GRAINS WITH 0 INTER-GRAIN CONTACTS IN `net`!)!
    # Look at `REAL bed_held`: are there isolated SE or AM grains (`own == 0`)?!
    print(f"  REAL SE grains with own <= 1e-12: {int((own_se <= 1e-12).sum())}/{ng_se}")
    ent_am = A_real_am.tocoo()
    _, of_am = np.unique(g_real_am, return_inverse=True)
    sm_am = coo_matrix((ent_am.data, (of_am[ent_am.row], of_am[ent_am.col])), shape=(len(np.unique(g_real_am)), len(np.unique(g_real_am)))).tocsr()
    own_am = sm_am.diagonal()
    print(f"  REAL AM small.diagonal() min={own_am.min():.3e}, max={own_am.max():.3e}, count(<=1e-12)={int((own_am <= 1e-12).sum())}")

    # TEST CASE X (BOMBSHELL!!):
    # What if in `along()`, there is an ISOLATED AM GRAIN (0 contacts to other AM grains, 500,000 voxels — remember in Stage 4,
    # AM has only 16 grains and `AM f_x = 0` on half the beds, meaning AM grains are ISOLATED or in small clusters!!),
    # AND its 500,000-voxel float64 sum `small[g, g]` is `+3e-7` (EXACTLY WHAT WE MEASURED IN `[A5-D1]` FOR 250k VOXELS: `+3.15e-7`!!),
    # SO `tied[q]` IS `True` AND `hold[g] = 0`!!
    # NOW WHAT IF ITS `small[g, g]` IS **`-1e-11`** vs **`+2e-9`**?!
    # Wait: if `small[g, g] = +2e-9 * dm` on an isolated grain `g` (which has `1^T b_g = 0` up to float64 `1e-14`),
    # let's run CG for 20,000 steps on an isolated grain (or 2-component AM system: 1 percolating + 1 isolated grain!)
    # with `small[g, g] = +2e-9 * dm` AND realistic `1e-14` float64 b-roundoff!!
    print("\n[A5-S4] TESTING ISOLATED AM GRAIN WITH `FALSE_TIED` (`small[g,g] = +2e-9..+3e-7`) + REALISTIC FLOAT64 `b` ROUNDOFF!")
    # Build 2-grain system: grain 0 = isolated 16x16x16 cube (non-percolating!), grain 1 = 16x4x4 periodic wire (percolating!)
    nx, ny, nz = 20, 20, 20
    n_tot = nx * ny * nz
    num = np.arange(n_tot, dtype=np.int32).reshape(nx, ny, nz)
    m0 = np.zeros((nx, ny, nz), bool)
    m0[2:18, 2:18, 2:18] = True  # isolated grain 0 (4096 vox)
    m1 = np.zeros((nx, ny, nz), bool)
    m1[:, 0:2, 0:2] = True       # percolating grain 1 (80 vox)
    mall = m0 | m1
    used = np.flatnonzero(mall.ravel())
    imap = np.full(n_tot, -1, dtype=np.int32)
    imap[used] = np.arange(len(used), dtype=np.int32)
    gfull = np.full((nx, ny, nz), -1, dtype=np.int32)
    gfull[m0] = 0
    gfull[m1] = 1
    g_u = gfull.ravel()[used]
    hx, hy, hz = 0.0625, 0.0625, 10.20183744297759 / 163.0
    wx0, wy0, wz0 = hy * hz / hx, hx * hz / hy, hx * hy / hz
    faces_u, ws_u = [], []
    for axis, w0 in enumerate((wx0, wy0, wz0)):
        i, j = (num, np.roll(num, -1, axis)) if axis < 2 else (num[:, :, :-1], num[:, :, 1:])
        ok = mall.ravel()[i.ravel()] & mall.ravel()[j.ravel()]
        ii, jj = imap[i.ravel()[ok]], imap[j.ravel()[ok]]
        faces_u.append(T.Faces(ii, jj))
        ws_u.append(np.full(len(ii), w0))
    Au = T.laplace(faces_u, ws_u, len(used))
    bu = np.bincount(faces_u[0].above, ws_u[0] * hx, len(used)) - np.bincount(faces_u[0].below, ws_u[0] * hx, len(used))
    dm_u = float(Au.diagonal().max())
    # Exact reference f_x (only wire conducts: 2*2 / (20*20) = 0.01)
    f_u_ref = (2 * 2) / (20.0 * 20.0)
    # Add realistic float64 b-sum error of 1e-13 on grain 0 (as happens when summing 500k non-dyadic w*h!)
    rng_u = np.random.default_rng(1)
    for b_err_scale in (0.0, 1e-14, 1e-12):
        bu_n = bu.copy()
        if b_err_scale > 0:
            bu_n[g_u == 0] += b_err_scale  # net sum(b_g0) = 4096 * b_err_scale (tiny float64 drift!)
        for s00_mult in (0.0, 2e-9, 1e-7, -1e-6):
            # Note: s00 = -1e-6 -> tied=False -> pinned by hold; s00 = +2e-9 -> tied=True -> UNPINNED!
            x_u, st_u, l_u, nt_u, ntot_u, mev_u, mrz_u, mx_u = cg_with_small_noise(Au, bu_n, g_u, np.array([s00_mult * dm_u, 2e-9 * dm_u]), most=20000)
            f_u = max(0.0, float((ws_u[0] * (x_u[faces_u[0].below] - x_u[faces_u[0].above] + hx) * hx).sum())) / (nx * hx * ny * hy * nz * hz)
            print(f"  b_drift={b_err_scale:.0e}, s00={s00_mult:+.0e}*dmax: tied={nt_u}/{ntot_u}, steps={st_u:5d}, left={l_u:.3e}, max|x|={mx_u:.2e}, f_x={f_u:.6f} (ref={f_u_ref:.6f}, err={(f_u/f_u_ref-1)*100:+.2f}%)")

    # ------------------------------------------------------------------
    # WAIT A SECOND!! CHECK ONE MORE THING THAT CAN GIVE `left = 4e4` AND `2.5e-3` WITH ZERO SYNTHETIC `b` DRIFT!!
    # WHAT ABOUT `through()` OR `along()` WHEN `small` HAS A *NEGATIVE* EIGENVALUE ON A TIED OR UNTIED COMPONENT?!
    # Test explicitly on `A_real_se` with an artificially negative eigenvalue `-1e-3 * dm` (or `-1e-5 * dm`, wait:
    # if a grain has a 1-voxel neck `w_neck` with `boundary_um = 1.5`: what is `w_neck`?
    # `w_neck = h^2 / (h + 1.5) = 0.0625^2 / 1.5625 = 0.0025`! What if `w_neck` is `1e-3` and roundoff is `-1e-6`? Still positive!)
    # WAIT: WHAT IF A GRAIN IN `net` HAS *ZERO* INTER-GRAIN CONTACTS AND `small[g, g]` IS NEGATIVE?! No, `tied=False` adds `hold`.
    # WAIT: WHAT IF A COMPONENT IN `small` HAS 2 GRAINS CONNECTED BY A *TINY* NECK `w_neck`, AND `tied=True` ONLY BECAUSE OF ROUNDOFF,
    # SO `small` HAS EIGENVALUE `+1e-10` WHILE `b` HAS ZERO-SUM ROUNDOFF `1e-14`?! Look at the line above when `b_drift = 1e-14` or `1e-12`!
    # ------------------------------------------------------------------


def probe_a3_sphere_and_stepped():
    print("\n" + "=" * 72)
    print("A3 SURGICAL: WHY 2 PRESSED SE SPHERES (8c, d=6.27 vox) HAD -16% ERROR")
    print("=" * 72)
    from test_suyoung_3d_transport import of_a_cut_ball, ball, brick, bed, one

    c_um = 1.0 / 8.0
    rest = -0.1 * c_um
    for flat_frac in (0.04, 0.08, 0.16, 0.25):
        at = 0.5 * (1.0 - flat_frac)
        d_vox = 2.0 * math.sqrt(0.25 - at ** 2) / (0.5 * c_um)
        want = 0.5 * of_a_cut_ball(0.5, at, n=250)
        stack = [
            ball((0.8, 0.8, at), 0.5, (((0, 0, 1), at - rest / 2), ((0, 0, -1), at + 0.002)), many=4000),
            ball((0.8, 0.8, 3 * at), 0.5, (((0, 0, 1), at + 0.002), ((0, 0, -1), at - rest / 2)), many=4000),
        ]
        p, body = np.vstack(stack), np.repeat([0, 1], [len(q) for q in stack])
        made = np.vstack([A.directions(len(q)) for q in stack])
        skins, _ = A.surfaces(p, body, made, (1.6, 1.6), c_um)
        grid = T.Grid((1.6, 1.6), 0.0, 4 * at, 0.5 * c_um)
        lab = T.filled(skins, grid)
        floor_v, lid_v = (T.plate(lab, np.array([True, True]), skins, grid, (1.6, 1.6), A.TOUCH * c_um, w) for w in (0, 1))
        three = T.with_rims(T.neighbours(lab, np.array([True, True]), skins, grid, (1.6, 1.6), A.TOUCH * c_um), lab.shape)
        # Count rims on z-faces at the midplane!
        z_diff = three[2].differ
        z_open_diff = z_diff & three[2].open
        z_shut_diff = z_diff & (~three[2].open)
        rims_at_neck = three[2].rims[z_open_diff]
        n_rim_pos = int((rims_at_neck > 0).sum())
        # Compare with RIM=1.554 vs RIM=1.0!
        ans_rim = T.read(p, body, np.array([False, False]), made, np.array([0.5, 0.5]), (1.6, 1.6), c_um, 0.0, 4 * at, voxel=0.5, carriers=("SE",))
        g_rim = ans_rim["carriers"]["SE"]["answers"][0]["f_z"] * 1.6 ** 2 / (4 * at)
        was = T.RIM
        T.RIM = 1.0
        try:
            ans_no = T.read(p, body, np.array([False, False]), made, np.array([0.5, 0.5]), (1.6, 1.6), c_um, 0.0, 4 * at, voxel=0.5, carriers=("SE",))
        finally:
            T.RIM = was
        g_no = ans_no["carriers"]["SE"]["answers"][0]["f_z"] * 1.6 ** 2 / (4 * at)
        # Check floor & lid contact voxel count vs exact disc area!
        a_ex = math.pi * (0.25 - at ** 2)
        a_fl = len(floor_v) * grid.face[2]
        a_ld = len(lid_v) * grid.face[2]
        a_nk = int(z_open_diff.sum()) * grid.face[2]
        print(f"  8c flat={flat_frac*100:2.0f}%R (d={d_vox:5.2f} vox): A_fl/ex={a_fl/a_ex:.3f}, A_nk/ex={a_nk/a_ex:.3f}, A_ld/ex={a_ld/a_ex:.3f}")
        print(f"     neck_open={int(z_open_diff.sum())}, neck_shut={int(z_shut_diff.sum())}, neck_faces_with_rim>0={n_rim_pos} | G(RIM)={g_rim:.5f} ({(g_rim/want-1)*100:+6.2f}%), G(noRIM)={g_no:.5f} ({(g_no/want-1)*100:+6.2f}%), ref={want:.5f}")

    # Also test 2 spheres with `rest = 0` vs `rest = -0.1c` AND check a SINGLE cut sphere (floor-to-lid only!)
    # to separate floor/lid missing-RIM error from sphere-sphere missing-RIM error!
    print("\n  Separating floor/lid constriction error vs sphere-sphere neck error (8c flat=8%R, d=6.27 vox):")
    at = 0.5 * (1.0 - 0.08)
    want_1 = of_a_cut_ball(0.5, at, n=250)
    one_ball = [ball((0.8, 0.8, at), 0.5, (((0, 0, 1), at + 0.002), ((0, 0, -1), at + 0.002)), many=4000)]
    p1 = one_ball[0]
    ans1 = T.read(p1, np.zeros(len(p1), int), np.array([False]), A.directions(len(p1)), np.array([0.5]), (1.6, 1.6), c_um, 0.0, 2 * at, voxel=0.5, carriers=("SE",))
    g1 = ans1["carriers"]["SE"]["answers"][0]["f_z"] * 1.6 ** 2 / (2 * at)
    print(f"  SINGLE cut sphere (floor & lid ONLY, no grain-grain neck, d=6.27 vox): G_got={g1:.5f}, ref={want_1:.5f}, err={(g1/want_1-1)*100:+.2f}%!")

    # Also test clean 4-brick stepped column for f_z_inside (avoiding 2x2 single-grain periodic wrap!)
    print("\n[A3-S2] Clean stepped column (4 bricks per end slab so no periodic self-wrap) for f_z vs f_z_inside vs f_z_inner:")
    d_ov = 0.00625
    bot_slabs = [brick((x - d_ov, y - d_ov, -0.002), (x + 1 + d_ov, y + 1 + d_ov, 0.500 + d_ov), many=5000) for x in (0, 1) for y in (0, 1)]
    mid_col = [brick((0.5, 0.5, 0.500 - d_ov), (1.5, 1.5, 1.500 + d_ov), many=8000)]
    top_slabs = [brick((x - d_ov, y - d_ov, 1.500 - d_ov), (x + 1 + d_ov, y + 1 + d_ov, 2.002), many=5000) for x in (0, 1) for y in (0, 1)]
    ans_step = bed(bot_slabs + mid_col + top_slabs, ["SE"] * 9, (2.0, 2.0), 2.0, carriers=("SE",))
    a_st = one(ans_step)
    print(f"  Clean stepped column (ends A=1.0, middle half A=0.25): f_z={a_st['f_z']:.4f}, f_z_inside={a_st['f_z_inside']:.4f} (exact 0.2500), f_z_inner={a_st['f_z_inner']:.4f}, part_inside={ans_step['carriers']['SE']['part_inside']:.4f}")


def probe_a1_triple_junction_exact():
    print("\n" + "=" * 72)
    print("A1 SURGICAL: PURE TRIPLE-JUNCTION PARTNER STEALING (EXACT GAP=0, TOUCH=0)")
    print("=" * 72)
    # Set gap01 = -0.15c, gap02 = -0.01c, touch = 0.0 (so NO touch-rim inflation at all!)
    # Compare exact clipped-disc areas (with exact penetration depth) vs A.read(touch=0.0)!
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
        # Measure exact area of pair (0,1) and (0,2) with touch=0.0 (and also check AM=0, SE=1, AM=2 so stealing changes AM COVERAGE!)
        # If grain 0 = AM, grain 1 = AM (deep -0.2c), grain 2 = SE (shallow -0.01c):
        # AM-AM steals triangles from AM-SE right at the triple junction -> lowers AM coverage!
        pts = np.vstack(shapes)
        body = np.repeat([0, 1, 2], n_se)
        made = np.vstack([u_dir] * 3)
        # Compare 3-grain vs 2-grain isolated (0,2) with exact same cut geometry!
        got3 = A.read(pts, body, [True, True, False], made, [r_se] * 3, sides, cell, touch=0.0)
        # Reference: evaluate exact area of flat face (0,2) by Monte Carlo on the plane!
        at01 = 0.5 * (d_cc - g01)
        at02 = 0.5 * (d_cc - g02)
        rad02 = math.sqrt(r_se ** 2 - at02 ** 2)
        ymax02 = (at01 - at02 * 0.5) / (math.sqrt(3) / 2)
        th02 = math.asin(min(1.0, max(-1.0, ymax02 / rad02)))
        ex02 = rad02 ** 2 * (0.5 * math.pi + th02 + (ymax02 / rad02) * math.sqrt(max(0.0, 1 - (ymax02 / rad02) ** 2)))
        pm = {(p["a"], p["b"]): p for p in got3["pairs"]}
        p02 = pm[(0, 2)]
        print(f"  sp={spacing} (touch=0.0, g01=-0.20c AM-AM, g02=-0.01c AM-SE): A02_mean={p02['area_um2']:.4f} (side0_on_AM={p02['area_a_um2']:.4f}, side2_on_SE={p02['area_b_um2']:.4f}), exact_flat={ex02:.4f}, err_mean={(p02['area_um2']/ex02-1)*100:+.1f}%, err_AM_side={(p02['area_a_um2']/ex02-1)*100:+.1f}%")


if __name__ == "__main__":
    probe_a5_real_bed_and_blowup()
    probe_a3_sphere_and_stepped()
    probe_a1_triple_junction_exact()
