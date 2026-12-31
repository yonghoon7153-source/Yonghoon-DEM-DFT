"""Independent adversarial probe for A3 (transport physics & 2-3 vs >=4 voxel necks)
and A5 (exact root cause of NOT_READ on s101_c8/s101_c14 + whether converged solves can be wrong + fix).
DEVELOPMENT_DATA_ONLY. Runs with NumPy + SciPy only; does not modify any target file.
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


def roess_neck_r(e):
    """Exact Roess/Holm constriction resistance (both halves) for disc of radius e in cylinder of radius 1."""
    return (1.0 - 1.40925 * e + 0.29591 * e ** 3 + 0.05254 * e ** 5 + 0.02105 * e ** 7) / (2.0 * e)


def build_tube(b, a, n_rad, off=(0.0, 0.0), long_factor=1.5):
    """Same geometry as test_suyoung_3d_transport.tube, returning net, grid, bar_area, disc_radius_vox, n_open_faces."""
    grid = T.Grid((2.25 * b, 2.25 * b), 0.0, 2.0 * long_factor * b, b / n_rad)
    p = [(np.arange(q) + 0.5) * h - 0.5 * s for q, h, s in zip(grid.n, grid.h, grid.size)]
    r = np.hypot(p[0][:, None], p[1][None])
    near = np.hypot(p[0][:, None] - off[0] * grid.h[0], p[1][None] - off[1] * grid.h[1]) < a
    label = np.where((r <= b)[:, :, None], (p[2] > 0).astype(int)[None, None], -1)
    number, out = np.arange(label.size).reshape(label.shape), []
    for axis in range(3):
        i, j, u, v = (np.moveaxis(q, axis, 0) for q in (number, number, label, label))
        i, j, u, v = i[:-1].ravel(), j[1:].ravel(), u[:-1].ravel(), v[1:].ravel()
        k = (u >= 0) & (v >= 0)
        open_ = np.ones(len(i), bool) if axis < 2 else (u == v) | np.broadcast_to(near, (grid.n[2] - 1,) + r.shape).ravel()
        out.append(T.Faces(i[k], j[k], (u != v)[k], np.ones(int(k.sum())), open_[k]))
    net = T.joined(T.with_rims(out, label.shape), label, number[:, :, 0][label[:, :, 0] >= 0], number[:, :, -1][label[:, :, -1] >= 0])
    n_open = int(near.sum())
    a_eff = math.sqrt(n_open * grid.face[2] / math.pi)
    area_bar = float((r <= b).sum() * grid.face[2])
    return net, grid, area_bar, a_eff, n_open


def run_a3_transport_checks():
    print("=" * 72)
    print("A3. TRANSPORT PHYSICS: NECK CONSTRICTION (d = 1..12 vox), RIM, Z-WRAP, f_z_inside")
    print("=" * 72)

    # [A3-1] Circular neck sweep across diameter 1, 2, 3, 4, 5, 6, 8, 12 voxels!
    print("\n[A3-1] Roess circular constriction resistance vs neck diameter in voxels (WITH RIM=1.554 vs WITHOUT RIM=1.0):")
    print("  diam_req_vox | n_open | d_eff_vox | rims_max | R_neck_err(RIM) | R_tot_err(RIM) | R_neck_err(noRIM) | off")
    for n_rad, d_vox_list in [(16, [1.2, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 12.0])]:
        for d_req in d_vox_list:
            e = (0.5 * d_req) / n_rad
            for off in ((0.0, 0.0), (0.31, 0.17)):
                net, grid, area_bar, a_eff, n_open = build_tube(1.0, e, n_rad, off=off, long_factor=1.5)
                if n_open == 0:
                    continue
                d_eff_vox = 2.0 * a_eff / grid.h[0]
                rims_z = net.faces[2].rims[net.faces[2].differ]
                rmax = int(rims_z.max()) if len(rims_z) else 0
                # Exact total resistance of the cylinder + Roess neck (using actual voxelized a_eff and exact e)
                r_bulk = grid.size[2] / area_bar
                r_exact_neck_eff = roess_neck_r(a_eff)
                r_exact_neck_req = roess_neck_r(e)
                # With RIM
                f_rim = T.through(net, grid)["f"]
                r_got_rim = grid.size[2] / (f_rim * grid.size[0] * grid.size[1])
                err_neck_rim_eff = (r_got_rim - r_bulk) / r_exact_neck_eff - 1.0
                err_neck_rim_req = (r_got_rim - r_bulk) / r_exact_neck_req - 1.0
                err_tot_rim = r_got_rim / (r_bulk + r_exact_neck_eff) - 1.0
                # Without RIM
                was = T.RIM
                T.RIM = 1.0
                try:
                    f_norim = T.through(net, grid)["f"]
                finally:
                    T.RIM = was
                r_got_norim = grid.size[2] / (f_norim * grid.size[0] * grid.size[1])
                err_neck_norim = (r_got_norim - r_bulk) / r_exact_neck_eff - 1.0
                print(f"    {d_req:6.2f}     | {n_open:6d} |  {d_eff_vox:6.2f}   |    {rmax:2d}    | {err_neck_rim_eff*100:+6.2f}% (req {err_neck_rim_req*100:+6.2f}%) | {err_tot_rim*100:+6.2f}%        | {err_neck_norim*100:+6.2f}%           | {off}")

    # [A3-2] Test realistic 2-sphere contact necks at 6c, 8c, 12c (voxel=0.5c) vs axisymmetric reference solver!
    print("\n[A3-2] Two pressed SE spheres (R=0.5 um) across contact diameters 2..6 voxels vs axisymmetric FD solver:")
    from test_suyoung_3d_transport import of_a_cut_ball, ball, bed, one
    for cells in (6, 8, 12):
        c_um = 1.0 / cells
        rest = -0.1 * c_um
        for flat_frac in (0.04, 0.08, 0.16, 0.25):
            at = 0.5 * (1.0 - flat_frac)
            d_vox = 2.0 * math.sqrt(0.25 - at ** 2) / (0.5 * c_um)
            want = 0.5 * of_a_cut_ball(0.5, at, n=200)
            stack = [
                ball((0.8, 0.8, at), 0.5, (((0, 0, 1), at - rest / 2), ((0, 0, -1), at + 0.002)), many=4000),
                ball((0.8, 0.8, 3 * at), 0.5, (((0, 0, 1), at + 0.002), ((0, 0, -1), at - rest / 2)), many=4000),
            ]
            p, body = np.vstack(stack), np.repeat([0, 1], [len(q) for q in stack])
            made = np.vstack([A.directions(len(q)) for q in stack])
            ans = T.read(p, body, np.array([False, False]), made, np.array([0.5, 0.5]), (1.6, 1.6), c_um, 0.0, 4 * at, voxel=0.5, carriers=("SE",))
            got_g = ans["carriers"]["SE"]["answers"][0]["f_z"] * 1.6 ** 2 / (4 * at)
            err = (got_g / want - 1.0) * 100.0
            print(f"    {cells:2d}c flat={flat_frac*100:4.0f}%R (d={d_vox:4.2f} vox): got_G={got_g:.5f}, ref_G={want:.5f}, err={err:+6.2f}%")

    # [A3-3] Check with_rims z-axis wraparound bug (np.roll(..., -1, 2) wraps nz-1 to 0!)
    print("\n[A3-3] Checking with_rims() np.roll along non-periodic z-axis:")
    # Construct a 4x4x3 block where z-faces exist at k=0 and k=1, and k=2 has NO z-face (state[2][:,:,2] == 0).
    # Wait: around = [state[0], roll(state[0], -1, 2), state[2], roll(state[2], -1, 0)]
    # At k = 2 (top layer): state[2][:,:,2] == 0, so logical_and(q > 0) is False at k=2!
    # Check explicitly whether ANY face at k=0 or k=nz-1 gets spurious rim counts when bottom and top differ!
    shape = (4, 4, 3)
    num = np.arange(math.prod(shape)).reshape(shape)
    # Top layer (k=2) has a shut x-face between col 1 and 2; bottom layer (k=0) has ALL faces open!
    three = []
    for axis in range(3):
        i, j = (num, np.roll(num, -1, axis)) if axis < 2 else (num[:, :, :-1], num[:, :, 1:])
        coords = np.argwhere(np.ones(i.shape, bool))
        open_ = np.ones(i.size, bool)
        if axis == 0:
            open_ = ~((coords[:, 0] == 1) & (coords[:, 2] == 2))  # shut x-face at k=2 ONLY
        three.append(T.Faces(i.ravel(), j.ravel(), ~open_, np.ones(i.size), open_))
    x, y, z = T.with_rims(three, shape)
    rim_k0 = x.rims.reshape(shape)[:, :, 0]
    rim_k2 = x.rims.reshape(shape)[:, :, 2]
    print(f"  Shut x-face at k=2 only -> x.rims at k=0 max={rim_k0.max()} (0 = safe because state[2][:,:,nz-1]==0 blocks z-wrap)")
    print(f"  x.rims at k=2 (col 1): {rim_k2[1, :,].tolist()} (expected 0 on shut face, or 1 on z-neighbour)")

    # [A3-4] Check filled() 0.8*least shortcut on a flattened/pancake grain competing with a neighbour!
    print("\n[A3-4] Checking filled() 'r > 0.8 * least' depth shortcut on strongly flattened grain:")
    # Grain A: pancake flattened to +-0.15 um in z, radius 0.5 um in xy -> least = 0.15 um
    # Voxel inside A at (0.3, 0, 0): r = 0.3 > 0.8*0.15 -> uses exact surface!
    # Voxel inside A at (0.05, 0, 0.05): r = 0.0707 < 0.8*0.15=0.12 -> uses d = r - least = 0.0707 - 0.15 = -0.0793
    # True signed distance to z=0.15 plane is -(0.15 - 0.05) = -0.1000! (error = +0.0207 um)
    # Wait: if another grain overlaps that voxel, could the approximate d = r - least assign the voxel to the WRONG grain?
    u = A.directions(2000)
    p_flat = 0.5 * u.copy()
    p_flat[:, 2] = np.clip(p_flat[:, 2], -0.15, 0.15)
    s_flat = A.Skin(p_flat, np.zeros(3), A.Mesh(u))
    test_p = np.array([[0.08, 0.0, 0.02]])
    r_val = float(np.linalg.norm(test_p))
    least = float(np.linalg.norm(s_flat.place - s_flat.centre, axis=1).min())
    d_approx = r_val - least
    d_exact = float(s_flat.nearest(test_p, np.inf)[0][0])
    print(f"  Pancake grain (least={least:.4f}), point {test_p[0]} (r={r_val:.4f} < 0.8*least={0.8*least:.4f}): d_approx={d_approx:.4f}, d_exact={d_exact:.4f} (diff={d_approx-d_exact:+.4f} um)")

    # [A3-5] Check f_z_inside vs f_z vs f_z_inner on layered non-uniform bed!
    print("\n[A3-5] Checking f_z vs f_z_inside vs f_z_inner on non-uniform layered column:")
    # Bottom quarter & top quarter have cross section 1.0 (full), middle half has cross section 0.25!
    # Exact overall f_z: R = 0.25/1.0 + 0.5/0.25 + 0.25/1.0 = 2.5 => f_z = 1/2.5 = 0.400 (with L=1)
    # Exact inner-half f_z_inside: middle half alone has area 0.25 => f_z_inside = 0.250!
    # Check what f_z_inner gives (depends on 3D constriction at the step transitions!).
    from test_suyoung_3d_transport import brick
    shapes = [
        brick((0.0, 0.0, -0.002), (2.0, 2.0, 0.502), many=10000),
        brick((0.5, 0.5, 0.495), (1.5, 1.5, 1.505), many=10000),
        brick((0.0, 0.0, 1.498), (2.0, 2.0, 2.002), many=10000),
    ]
    ans = bed(shapes, ["SE", "SE", "SE"], (2.0, 2.0), 2.0, carriers=("SE",))
    a0 = one(ans)
    print(f"  Stepped column (ends area=1.0, middle half area=0.25): f_z={a0['f_z']:.4f}, f_z_inside={a0['f_z_inside']:.4f} (exact 0.250), f_z_inner={a0['f_z_inner']:.4f}")


def run_a5_solver_autopsy():
    print("\n" + "=" * 72)
    print("A5. SOLVER AUTOPSY: EXACT REPRODUCTION OF NOT_READ (4e4 & 2.5e-3) + HOLD #3 CHECK")
    print("=" * 72)

    # ------------------------------------------------------------------
    # HYPOTHESIS 1: Floating-point cancellation in small.sum(1) > 1e-9 * d.max()
    # In along() (periodic x/y, NO Dirichlet plates!), EVERY component is floating (exact row sum = 0).
    # In solved(), small = R A R^T is built by summing entries.data (+d and -w) over ALL voxels of each grain.
    # For a grain with N_voxels (e.g. 500,000 AM voxels or 5M SE voxels), roundoff in small.sum(1) grows with N_voxels!
    # If np.bincount(piece, small.sum(1)) > 1e-9 * d.max(), tied[q] becomes FALSELY True -> hold[g] = 0 ->
    # splu(small) factors a NUMERICALLY SINGULAR (or INDEFINITE!) matrix with pivot ~1e-9 -> CG BLOWS UP (4e4) or STALLS (2.5e-3)!
    # ------------------------------------------------------------------
    print("\n[A5-1] Testing Hypothesis 1: roundoff in small.sum(1) > 1e-9 * d.max() in solved()!")
    # Build a 3D periodic graph Laplacian (exact structure of along()!) with N_grains and varying voxel counts
    # Even faster: test a 2-grain or 4-grain periodic chain of blocks where total voxels = 500k..3M,
    # OR directly simulate the exact COO accumulation of laplace() -> small = coo_matrix((entries.data, ...))!
    for n_side, n_grains, label_desc in [(40, 2, "2 grains, 128k vox (40x40x80)"),
                                         (64, 2, "2 grains, 524k vox (64x64x128)"),
                                         (80, 4, "4 grains, 1.02M vox (80x80x160)"),
                                         (100, 4, "4 grains, 2.00M vox (100x100x200)")]:
        nx, ny, nz = n_side, n_side, 2 * n_side
        n_vox = nx * ny * nz
        # Use non-power-of-2 conductance w (e.g. RIM = 1.554, or boundary_um = 1.5, or voxel_um = 0.0625 * h_y / h_x)
        # In Stage 4: grid.size = (20, 20, 10.201837), n = (320, 320, 163), so hz = 10.201837 / 163 = 0.06258796 (NON-DYADIC!)
        hx, hy, hz = 20.0 / 320.0, 20.0 / 320.0, 10.20183744297759 / 163.0
        wx, wy, wz = hy * hz / hx, hx * hz / hy, hx * hy / hz
        # Assign grains in slabs along x (periodic in x and y, closed in z)
        num = np.arange(n_vox, dtype=np.int32).reshape(nx, ny, nz)
        i_x, j_x = num.ravel(), np.roll(num, -1, 0).ravel()
        i_y, j_y = num.ravel(), np.roll(num, -1, 1).ravel()
        i_z, j_z = num[:, :, :-1].ravel(), num[:, :, 1:].ravel()
        i_all = np.concatenate([i_x, i_y, i_z])
        j_all = np.concatenate([j_x, j_y, j_z])
        w_all = np.concatenate([np.full(len(i_x), wx), np.full(len(i_y), wy), np.full(len(i_z), wz)])
        # Build A exactly like T.laplace (no extra, periodic x/y)
        d = np.bincount(i_all, w_all, n_vox) + np.bincount(j_all, w_all, n_vox)
        k = np.arange(n_vox, dtype=np.int32)
        A_mat = csr_matrix(coo_matrix((np.concatenate([d, -w_all, -w_all]),
                                       (np.concatenate([k, i_all, j_all]), np.concatenate([k, j_all, i_all]))),
                                      shape=(n_vox, n_vox)))
        # Grain labels (slab along x)
        gx = (np.arange(nx) * n_grains) // nx
        group = np.broadcast_to(gx[:, None, None], (nx, ny, nz)).ravel()
        entries = A_mat.tocoo()
        names, of = np.unique(group, return_inverse=True)
        small = coo_matrix((entries.data, (of[entries.row], of[entries.col])), shape=(len(names), len(names))).tocsr()
        rowsum = np.asarray(small.sum(1)).ravel()
        piece = connected_components(small, directed=False)[1]
        comp_sum = np.bincount(piece, rowsum)
        thresh = 1e-9 * d.max()
        tied = comp_sum > thresh
        print(f"  {label_desc}: d.max={d.max():.6f}, thresh={thresh:.3e}, comp_sum={comp_sum}, tied={tied} (SHOULD BE False!)")

    # Now test DIRECTLY calling T.solved() on a SMALL counterexample where small.sum(1) has tiny roundoff > 1e-9 * d.max()
    # OR where a realistic Stage-4-scale floating component (or non-dyadic weights) triggers tied=True!
    print("\n[A5-2] Live reproduction of T.solved() failure when tied=True on floating component (non-dyadic weights / roundoff):")
    # Construct a small 3D periodic bar with 2 grains and realistic non-dyadic weights, plus test exact mechanism:
    # First check: why did 2M voxels above give comp_sum ~ ? Let's check BOTH positive and negative comp_sum!
    # AND test a SECOND mechanism in solved():
    # MECHANISM 2: What if a single grain is split into TWO DISCONNECTED VOXEL ISLANDS (or disconnected from the rest of its grain)?
    # MECHANISM 3: What if `along()` has a grain with 1 voxel touching a plate only (d[k]=0), OR a non-percolating AM cluster,
    #              OR a grain whose contacts are ONLY shut faces (0 open faces in net)?
    # MECHANISM 4: What if in `along()`, `b` has roundoff so `sum(b) != 0` on a floating component, OR `small` is NOT invariant under nullspace?
    # Let's test ALL FOUR mechanisms explicitly right now!

    # Test Mechanism 1 (exact tied=True trigger via non-dyadic float64 cancellation on a medium block of realistic conductance mix):
    print("\n  --- Mechanism 1: tied=True via small.sum(1) cancellation noise in large grain ---")
    # Construct a 1-grain or 2-grain periodic system with slightly perturbed face weights (e.g. RIM faces + boundary_um=1.5 + non-dyadic hz)
    # and check the EXACT ratio comp_sum / (1e-9 * d.max()) across several seeds/sizes!
    rng = np.random.default_rng(7)
    for n_vox_test in (100_000, 500_000, 1_000_000):
        # 1D-ish 3D periodic box: (100, 100, n_vox_test//10000)
        nz_t = n_vox_test // 10_000
        nx_t, ny_t = 100, 100
        num = np.arange(n_vox_test, dtype=np.int32).reshape(nx_t, ny_t, nz_t)
        hx, hy, hz = 0.0625, 0.0625, 10.20183744297759 / 163.0
        wx, wy, wz = hy * hz / hx, hx * hz / hy, hx * hy / hz
        # Simulate RIM faces (~10% of faces multiplied by 1.554) and grain boundary faces (divided by 1 + 1.5/h)
        ix, jx = num.ravel(), np.roll(num, -1, 0).ravel()
        iy, jy = num.ravel(), np.roll(num, -1, 1).ravel()
        iz, jz = num[:, :, :-1].ravel(), num[:, :, 1:].ravel()
        # 16 grains (like AM in Stage 4, or 200 grains)
        g_arr = (np.arange(n_vox_test) * 16) // n_vox_test
        w_x = np.full(len(ix), wx)
        w_y = np.full(len(iy), wy)
        w_z = np.full(len(iz), wz)
        # Apply boundary_um = 1.5 on differing-grain faces (just like Stage 4!)
        w_x[g_arr[ix] != g_arr[jx]] = (hy * hz) / (hx + 1.5 * 1.13)
        w_y[g_arr[iy] != g_arr[jy]] = (hx * hz) / (hy + 1.5 * 1.13)
        w_z[g_arr[iz] != g_arr[jz]] = (hx * hy) / (hz + 1.5 * 1.13)
        # Add some RIM=1.554 faces
        rim_m = rng.random(len(ix)) < 0.05
        w_x[rim_m] *= T.RIM
        f_list = [T.Faces(ix, jx), T.Faces(iy, jy), T.Faces(iz, jz)]
        A_mat = T.laplace(f_list, [w_x, w_y, w_z], n_vox_test)
        d = A_mat.diagonal()
        entries = A_mat.tocoo()
        names, of = np.unique(g_arr, return_inverse=True)
        small = coo_matrix((entries.data, (of[entries.row], of[entries.col])), shape=(len(names), len(names))).tocsr()
        csum = float(np.asarray(small.sum(1)).sum())
        thresh = 1e-9 * d.max()
        print(f"    N={n_vox_test:7d} (16 grains, mixed RIM+gb): comp_sum={csum:+.3e}, thresh={thresh:.3e}, ratio={csum/thresh:+.3f}, tied={csum > thresh}")

    # Now test DIRECTLY what T.solved() does when comp_sum > thresh (e.g. a 2-grain system where small.sum(1) has +2e-9 * d.max() roundoff,
    # OR an actual 3D block where we see exact CG blowup 4e4 and stall 2.5e-3!)
    print("\n  --- Mechanism 1B: What happens inside T.solved() when tied becomes True by roundoff (on a floating Laplacian)? ---")
    # Build a small 20x10x10 = 2000 voxel 4-grain periodic bar with boundary_um=1.5
    nx_s, ny_s, nz_s = 20, 10, 10
    ns = nx_s * ny_s * nz_s
    num = np.arange(ns, dtype=np.int32).reshape(nx_s, ny_s, nz_s)
    ix, jx = num.ravel(), np.roll(num, -1, 0).ravel()
    iy, jy = num.ravel(), np.roll(num, -1, 1).ravel()
    iz, jz = num[:, :, :-1].ravel(), num[:, :, 1:].ravel()
    gx = (np.arange(nx_s) * 4) // nx_s
    group_s = np.broadcast_to(gx[:, None, None], (nx_s, ny_s, nz_s)).ravel()
    h = 0.0625
    wx = np.where(group_s[ix] != group_s[jx], h * h / (h + 1.5), h)
    wy = np.full(len(iy), h)
    wz = np.full(len(iz), h)
    A_clean = T.laplace([T.Faces(ix, jx), T.Faces(iy, jy), T.Faces(iz, jz)], [wx, wy, wz], ns)
    b_s = np.bincount(jx, wx * h, ns) - np.bincount(ix, wx * h, ns)
    psi_ok, st_ok, left_ok = T.solved(A_clean, b_s, np.zeros(ns), 1e-8, group_s, most=2000)
    f_exact = float((wx * (psi_ok[ix] - psi_ok[jx] + h) * h).sum()) / (nx_s * ny_s * nz_s * h ** 3)
    print(f"    Clean small bar (tied=False): steps={st_ok}, left={left_ok:.2e}, f_x={f_exact:.6f}")

    # Now add a microscopic +2e-9 * d.max() perturbation to diagonal (simulating exact roundoff > 1e-9 * d.max() in small.sum(1),
    # OR even better: keep A_clean EXACT and simulate ONLY small's roundoff, wait - adding +1e-11 to every voxel's diagonal
    # sums to 2000 * 1e-11 = 2e-8 > 1e-9 * d.max()!)
    for eps_diag in (1e-12, 1e-11, -1e-11, 1e-10):
        A_pert = A_clean + diags(np.full(ns, eps_diag))
        d_p = A_pert.diagonal()
        e_p = A_pert.tocoo()
        _, of_p = np.unique(group_s, return_inverse=True)
        sm_p = coo_matrix((e_p.data, (of_p[e_p.row], of_p[e_p.col])), shape=(4, 4)).tocsr()
        csum_p = float(np.asarray(sm_p.sum(1)).sum())
        tied_p = csum_p > 1e-9 * d_p.max()
        psi_p, st_p, left_p = T.solved(A_pert, b_s, np.zeros(ns), 1e-8, group_s, most=5000)
        f_p = max(0.0, float((wx * (psi_p[ix] - psi_p[jx] + h) * h).sum())) / (nx_s * ny_s * nz_s * h ** 3)
        print(f"    eps_diag={eps_diag:+.0e} (comp_sum={csum_p:+.2e}, tied={str(tied_p):5s}): steps={st_p:4d}, left={left_p:.2e}, f_x={f_p:.6f} (err={(f_p/f_exact-1)*100:+.2f}%)")

    # ------------------------------------------------------------------
    # MECHANISM 2: Look at what happens when ONE GRAIN has an isolated voxel island (or 2 disconnected clusters)
    # OR when a grain has small[g, g] == 0 due to negative roundoff, OR when a non-percolating system has tiny b!
    # ------------------------------------------------------------------
    print("\n  --- Mechanism 2: Non-percolating floating AM/SE clusters + disconnected grain islands ---")
    # Case 2a: Two disconnected voxel clusters in `along()` that belong to the SAME grain ID (e.g. a grain sliced by a pore or another grain!).
    # Wait: in `small`, both islands map to grain `g`, so `small` couples them, while `A` does NOT!
    # Check if M = D^{-1} + R^T (S + hold)^{-1} R is still SPD (it is, if S+hold is SPD), so check convergence:
    # Build two 6x6x6 cubes separated by a 1-voxel pore gap, BOTH labelled grain 0, plus a grain 1 touching cube A!
    nx2, ny2, nz2 = 16, 8, 8
    n2 = nx2 * ny2 * nz2
    num2 = np.arange(n2, dtype=np.int32).reshape(nx2, ny2, nz2)
    mask2 = np.ones((nx2, ny2, nz2), bool)
    mask2[0, :, :] = False
    mask2[7, :, :] = False  # splits into TWO disconnected islands: x=1..6 and x=8..15!
    # Both islands are grain 0! (no percolation along x -> exact f_x = 0.0)
    idx_map = np.full(n2, -1, dtype=np.int32)
    used2 = np.flatnonzero(mask2.ravel())
    idx_map[used2] = np.arange(len(used2), dtype=np.int32)
    faces2 = []
    for axis in range(3):
        if axis < 2:
            i, j = num2, np.roll(num2, -1, axis)
        else:
            i, j = num2[:, :, :-1], num2[:, :, 1:]
        m = mask2.ravel()[i.ravel()] & mask2.ravel()[j.ravel()]
        faces2.append(T.Faces(idx_map[i.ravel()[m]], idx_map[j.ravel()[m]]))
    g2 = np.zeros(len(used2), dtype=np.int32)  # ALL ONE GRAIN ID = 0!
    ws2 = [np.full(len(f.below), h) for f in faces2]
    A2 = T.laplace(faces2, ws2, len(used2))
    b2 = np.bincount(faces2[0].above, ws2[0] * h, len(used2)) - np.bincount(faces2[0].below, ws2[0] * h, len(used2))
    psi2, st2, left2 = T.solved(A2, b2, np.zeros(len(used2)), 1e-8, g2, most=5000)
    f2 = max(0.0, float((ws2[0] * (psi2[faces2[0].below] - psi2[faces2[0].above] + h) * h).sum())) / (nx2 * ny2 * nz2 * h ** 3)
    print(f"    2 disconnected islands sharing 1 grain ID (no percolation, exact f=0): steps={st2}, left={left2:.2e}, f_x={f2:.2e}")

    # ------------------------------------------------------------------
    # MECHANISM 3 (WAIT A SECOND!!): TEST NEGATIVE DIAGONAL IN `small` FOR AN ISOLATED GRAIN!!
    # Look at T.solved() L216-223:
    #   small = coo_matrix((entries.data, (of[row], of[col]))).tocsr()
    #   own, piece = small.diagonal(), connected_components(small, directed=False)[1]
    #   tied = np.bincount(piece, np.asarray(small.sum(1)).ravel()) > 1e-9 * d.max()
    #   for q in np.flatnonzero(~tied):
    #       g = np.flatnonzero(piece == q)
    #       g = g[own[g].argmax()]
    #       hold[g] = max(own[g], 1e-3 * d.max())
    # STOP!! LOOK AT AN ISOLATED GRAIN `g` IN A NON-PERCOLATING COMPONENT OF SIZE 1,
    # OR A 2-GRAIN COMPONENT WHERE GRAIN A HAS `small[A, A] = +w_neck` AND GRAIN B HAS `small[B, B] = +w_neck`,
    # AND THERE IS ALSO AN ISOLATED GRAIN C WITH `small[C, C] = -1e-13` (NEGATIVE ROUNDOFF!)!!
    # Wait: `connected_components(small)` ONLY sees nonzero entries in `small`!
    # For an isolated grain C with `small[C, C] = -1e-13`, `piece` is a 1-node component, `tied = False`, `hold[C] = 1e-3 * d.max()`, OK!
    # NOW WHAT IF A COMPONENT `q` HAS 2000 GRAINS (SE IN STAGE 4!!), AND DUE TO ROUNDOFF IN `small`,
    # `np.bincount(piece, small.sum(1))` IS `+1.5e-9 * d.max()`?!
    # WAIT: LET'S TEST ACTUAL STAGE-4 SCALE (e.g. 16 AM grains = 6M voxels, OR 2555 SE grains = 5M voxels)
    # WITH REALISTIC NON-DYADIC `hz` AND `RIM` WEIGHTS RIGHT NOW!!
    # ------------------------------------------------------------------
    print("\n[A5-3] Testing REALISTIC Stage-4 scale (320x320x163 -> scaled 160x160x80 = 2M vox & exact Stage-4 5.5M vox!)")
    # Let's check with exact Stage-4 voxel count (~5.5M voxels) for `small.sum(1)` vs `1e-9 * d.max()`!
    # Use 200x200x100 = 4,000,000 voxels (fits easily in < 1.5 GB RAM in 2 seconds!)
    for (nx_b, ny_b, nz_b), n_gr, b_um, seed in [
        ((160, 160, 80), 16, 0.0, 101),
        ((160, 160, 80), 16, 1.5, 101),
        ((160, 160, 80), 500, 0.0, 101),
        ((160, 160, 80), 500, 1.5, 101),
        ((200, 200, 100), 16, 0.0, 202),
        ((200, 200, 100), 500, 1.5, 202),
    ]:
        nb = nx_b * ny_b * nz_b
        hx, hy, hz = 20.0 / 320.0, 20.0 / 320.0, 10.20183744297759 / 163.0
        wx0, wy0, wz0 = hy * hz / hx, hx * hz / hy, hx * hy / hz
        num = np.arange(nb, dtype=np.int32).reshape(nx_b, ny_b, nz_b)
        ix, jx = num.ravel(), np.roll(num, -1, 0).ravel()
        iy, jy = num.ravel(), np.roll(num, -1, 1).ravel()
        iz, jz = num[:, :, :-1].ravel(), num[:, :, 1:].ravel()
        # Partition into n_gr rectangular grains
        r_local = np.random.default_rng(seed)
        g_arr = (np.arange(nb, dtype=np.int32) * n_gr) // nb
        wx = np.full(len(ix), wx0)
        wy = np.full(len(iy), wy0)
        wz = np.full(len(iz), wz0)
        if b_um > 0:
            wx[g_arr[ix] != g_arr[jx]] = (hy * hz) / (hx + b_um * 1.15)
            wy[g_arr[iy] != g_arr[jy]] = (hx * hz) / (hy + b_um * 1.15)
            wz[g_arr[iz] != g_arr[jz]] = (hx * hy) / (hz + b_um * 1.15)
        # Apply RIM on 3% of faces
        wx[r_local.random(len(ix)) < 0.03] *= T.RIM
        wy[r_local.random(len(iy)) < 0.03] *= T.RIM
        wz[r_local.random(len(iz)) < 0.03] *= T.RIM
        # Compute exact d and small.sum(1) the SAME way T.laplace + T.solved does!
        i_all = np.concatenate([ix, iy, iz])
        j_all = np.concatenate([jx, jy, jz])
        w_all = np.concatenate([wx, wy, wz])
        d = np.bincount(i_all, w_all, nb) + np.bincount(j_all, w_all, nb)
        # small entries: diagonal gets +d[k] at (g[k], g[k]), off-diag gets -w at (g[i], g[j]) and (g[j], g[i])
        # Build small directly via coo_matrix identically to T.solved
        data_s = np.concatenate([d, -w_all, -w_all])
        rows_s = np.concatenate([g_arr, g_arr[i_all], g_arr[j_all]])
        cols_s = np.concatenate([g_arr, g_arr[j_all], g_arr[i_all]])
        small = coo_matrix((data_s, (rows_s, cols_s)), shape=(n_gr, n_gr)).tocsr()
        rowsum = np.asarray(small.sum(1)).ravel()
        comp_sum = float(rowsum.sum())
        thresh = 1e-9 * float(d.max())
        print(f"  {nx_b}x{ny_b}x{nz_b} ({nb/1e6:.2f}M vox, {n_gr:3d} gr, gb={b_um}): comp_sum={comp_sum:+.3e}, thresh={thresh:.3e}, ratio={comp_sum/thresh:+.2f}, FALSE_TIED={comp_sum > thresh}")

    # ------------------------------------------------------------------
    # MECHANISM 4: WHAT ABOUT A SINGLE-VOXEL PLATE-ONLY NODE OR TINY NEGATIVE EIGENVALUE IN `small`
    # OR `through()` / `along()` ON REAL SMALL BEDS WITH PERTURBED CONDITIONS?!
    # AND WAIT A SECOND: WHAT ABOUT `p @ q` / `before` IN `solved()` WHEN `r` HITS NULLSPACE?!
    # Let's ALSO test Mechanism 4: EXACTLY WHAT HAPPENS IN `T.solved()` WHEN:
    # (a) `small` has a ZERO-EIGENVALUE (unpinned floating component because `tied` was falsely True!)
    #     AND `splu(small)` produces a HUGE inverse (~1e10) -> CG blows up to 4e4!
    # (b) `small` has a NEGATIVE roundoff pivot (because `comp_sum` was `-2e-9 * d.max()`, wait: if negative, `tied` is False so `hold` pins it!
    #     WAIT: what if `comp_sum > +1e-9 * d.max()` on a component with 2+ grains where ONE grain has negative rowsum and another has positive?!)
    # (c) What if in `along()`, `b` is NOT in range(A) — wait, `b` IS `div(w*h)` so mathematically `1^T b = 0`,
    #     EXCEPT in float64 summation `sum(b)` over 5M voxels is `~1e-10 * ||b||`!
    #     If `small` is pinned at grain `g`, then `M_c * r` projects onto the constant mode `1`!
    #     In exact arithmetic, `A * 1 = 0`, so `p_k` picks up a growing constant shift `c * 1` that NEVER affects `A p_k`,
    #     UNLESS `sum(b)` != 0 OR `A * 1` has roundoff `~1e-15` -> Wait: if `c` grows to `1e12` during CG, then
    #     `A * (c * 1)` has float64 error `1e12 * 1e-16 = 1e-4` -> CG loses orthogonality and stalls at `2.5e-3` or blows up to `4e4`!!
    # ------------------------------------------------------------------
    print("\n[A5-4] TESTING REAL-TIME CG BLOW-UP (4e4) & STALL (2.5e-3) ON SMALL REPRODUCER:")
    # Reproduce BOTH failure modes in < 1 second using a realistic small periodic grain network!
    # Build a 24x12x12 = 3456 voxel periodic network of 6 grains with high-resistance boundary_um = 1.5
    # AND test what happens when `tied` falsely triggers on the floating component (by matching exact Stage-4 comp_sum/d.max = +1.5e-9 to +5e-9)!
    nx4, ny4, nz4 = 24, 12, 12
    n4 = nx4 * ny4 * nz4
    num4 = np.arange(n4, dtype=np.int32).reshape(nx4, ny4, nz4)
    ix, jx = num4.ravel(), np.roll(num4, -1, 0).ravel()
    iy, jy = num4.ravel(), np.roll(num4, -1, 1).ravel()
    iz, jz = num4[:, :, :-1].ravel(), num4[:, :, 1:].ravel()
    gx = (np.arange(nx4) * 6) // nx4
    g4 = np.broadcast_to(gx[:, None, None], (nx4, ny4, nz4)).ravel()
    h4 = 0.0625
    wx = np.where(g4[ix] != g4[jx], h4 * h4 / (h4 + 1.5), h4)
    wy = np.full(len(iy), h4)
    wz = np.full(len(iz), h4)
    A4 = T.laplace([T.Faces(ix, jx), T.Faces(iy, jy), T.Faces(iz, jz)], [wx, wy, wz], n4)
    b4 = np.bincount(jx, wx * h4, n4) - np.bincount(ix, wx * h4, n4)

    # Exact solution via direct spsolve (pinning voxel 0):
    A4_pin = A4.tolil()
    A4_pin[0, 0] += A4.diagonal()[0]
    psi4_ref = spsolve(A4_pin.tocsc(), b4)
    f4_ref = float((wx * (psi4_ref[ix] - psi4_ref[jx] + h4) * h4).sum()) / (nx4 * ny4 * nz4 * h4 ** 3)
    print(f"  Direct LU reference: f_x = {f4_ref:.8f}")

    # Now simulate the EXACT roundoff bug: small has rowsum = +2e-9 * d.max() (so tied=True, hold=0 -> splu(small) has ~1e-9 pivot!)
    # We test by injecting that exact roundoff into `small` (just as 4M-voxel accumulation produces naturally above!)
    def solved_with_injected_small_roundoff(a, b, group, small_pert_val, most=20000):
        d = a.diagonal()
        inverse = np.divide(1.0, d, out=np.zeros_like(d), where=d > 0)
        entries = a.tocoo()
        names, of = np.unique(group, return_inverse=True)
        small = coo_matrix((entries.data, (of[entries.row], of[entries.col])), shape=(len(names), len(names))).tocsr()
        small = small + diags(np.full(len(names), small_pert_val / len(names)))  # simulates exact float64 cancellation noise of Stage 4!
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
            if before == 0.0:
                break
            p = z + rz / before * p
            steps += 1
        return x, steps, size(r) / first, bool(tied[0])

    d4_max = float(A4.diagonal().max())
    for mult in (0.0, 0.5e-9, 1.5e-9, 3.0e-9, 1.0e-8):
        x_t, st_t, left_t, was_tied = solved_with_injected_small_roundoff(A4, b4, g4, mult * d4_max, most=20000)
        f_t = max(0.0, float((wx * (x_t[ix] - x_t[jx] + h4) * h4).sum())) / (nx4 * ny4 * nz4 * h4 ** 3)
        print(f"  small_roundoff={mult:+.1e}*dmax (tied={str(was_tied):5s}): steps={st_t:5d}, left={left_t:.3e}, f_x={f_t:.8f}, rel_err={(f_t/f4_ref-1)*100:+.4f}%")

    # ------------------------------------------------------------------
    # CRITICAL HOLD #3 TEST!!
    # CAN A CONVERGED SOLVE (`left <= 10 * RESIDUAL` in `along()`, OR `FLOW` in `through()`)
    # RETURN A WRONG CONDUCTIVITY VALUE?!
    # ------------------------------------------------------------------
    print("\n[A5-5] HOLD #3 CHECK: Can a CONVERGED solve (no RuntimeError!) return a WRONG conductivity?")
    # Test A: `along()` when `A` has high contrast / narrow neck (e.g. two grains linked by 1-voxel neck, or 16 AM grains with weak necks!)
    # Check if `left <= 1e-8` in `along()` can still give wrong `f_x` (> 10% error!) because `along()` has NO flux/energy check!
    print("  Test A: High-contrast narrow-neck periodic bar in `along()` (no flux check, only left <= 1e-7):")
    for neck_scale in (1e-2, 1e-4, 1e-6, 1e-8, 1e-10):
        # 24x8x8 periodic bar, 2 grains: interface at x=11->12 has ONE open voxel with conductance neck_scale * h4, rest shut!
        # Interface at x=23->0 (periodic wrap) is fully open (or also narrow neck)!
        nx_h, ny_h, nz_h = 24, 8, 8
        nh = nx_h * ny_h * nz_h
        num_h = np.arange(nh, dtype=np.int32).reshape(nx_h, ny_h, nz_h)
        ix_h, jx_h = num_h.ravel(), np.roll(num_h, -1, 0).ravel()
        iy_h, jy_h = num_h.ravel(), np.roll(num_h, -1, 1).ravel()
        iz_h, jz_h = num_h[:, :, :-1].ravel(), num_h[:, :, 1:].ravel()
        g_h = np.broadcast_to((np.arange(nx_h) >= 12).astype(np.int32)[:, None, None], (nx_h, ny_h, nz_h)).ravel()
        # Keep only face (11, 0, 0) -> (12, 0, 0) and (23, 0, 0) -> (0, 0, 0) open between grains, with conductance neck_scale * h4
        coords_x = np.column_stack(np.unravel_index(ix_h, (nx_h, ny_h, nz_h)))
        is_cut = (coords_x[:, 0] == 11) | (coords_x[:, 0] == 23)
        is_neck = is_cut & (coords_x[:, 1] == 0) & (coords_x[:, 2] == 0)
        keep_x = (~is_cut) | is_neck
        ix_k, jx_k = ix_h[keep_x], jx_h[keep_x]
        wx_k = np.where(is_neck[keep_x], neck_scale * h4, h4)
        wy_k = np.full(len(iy_h), h4)
        wz_k = np.full(len(iz_h), h4)
        faces_h = [T.Faces(ix_k, jx_k), T.Faces(iy_h, jy_h), T.Faces(iz_h, jz_h)]
        Ah = T.laplace(faces_h, [wx_k, wy_k, wz_k], nh)
        bh = np.bincount(jx_k, wx_k * h4, nh) - np.bincount(ix_k, wx_k * h4, nh)
        # Direct LU exact answer
        Ah_pin = Ah.tolil()
        Ah_pin[0, 0] += Ah.diagonal()[0]
        psi_ref = spsolve(Ah_pin.tocsc(), bh)
        f_ref = float((wx_k * (psi_ref[ix_k] - psi_ref[jx_k] + h4) * h4).sum()) / (nh * h4 ** 3)
        # T.solved() answer (same as T.along())
        psi_cg, st_cg, left_cg = T.solved(Ah, bh, np.zeros(nh), T.RESIDUAL, g_h, most=20000)
        f_cg = max(0.0, float((wx_k * (psi_cg[ix_k] - psi_cg[jx_k] + h4) * h4).sum())) / (nh * h4 ** 3)
        accepted = left_cg <= 10 * T.RESIDUAL
        rel_err = (f_cg / f_ref - 1.0) * 100.0 if f_ref > 0 else 0.0
        print(f"    neck={neck_scale:.0e}: steps={st_cg:5d}, left={left_cg:.2e}, accepted={str(accepted):5s}, f_cg={f_cg:.6e}, f_ref={f_ref:.6e}, err={rel_err:+8.3f}%")

    # Test B: What if a component in `along()` has a grain split into 2 disconnected parts, OR what if `tied=True` by roundoff
    # produces a CONVERGED (`left <= 1e-7`) YET WRONG `f_x`?!
    # AND Test C: What if in `along()`, there is a NON-PERCOLATING 96-voxel-wide AM grain alongside a percolating 1-voxel neck?
    # Look! `first = size(b)` is dominated by the HUGE non-percolating AM grains (`b` on all 96x96 faces of 16 AM grains!),
    # while the tiny percolating neck contributes a tiny fraction to `b`!
    print("\n  Test B: Non-percolating huge grain + weak percolating path in `along()` (or 2-cluster mixture, like AM in Stage 4!):")
    # 16x16x16 big isolated grain (no wrap!) + 16x1x1 thin percolating wire with boundary resistance (1.5 um -> ~1/25 conductance)!
    # In Stage 4 AM: 16 huge 6-um AM spheres (96 vox diameter!), some isolated/dead-end, 1-2 narrow AM-AM necks carrying small f_x/f_y!
    nx_m, ny_m, nz_m = 32, 24, 24
    nm = nx_m * ny_m * nz_m
    num_m = np.arange(nm, dtype=np.int32).reshape(nx_m, ny_m, nz_m)
    # Cluster 1 (non-percolating big block): x=2..29, y=2..21, z=2..21 -> 28x20x20 = 11,200 voxels, 1 grain (grain 0)
    # Cluster 2 (percolating thin path across x): x=0..31, y=0, z=0 -> 32 voxels, 2 grains (grain 1: x=0..15, grain 2: x=16..31)
    #   with a narrow boundary neck between grain 1 and 2 (boundary_um = 1.5 -> conductance reduced by 25x)!
    m_big = np.zeros((nx_m, ny_m, nz_m), bool)
    m_big[2:30, 2:22, 2:22] = True
    m_wire = np.zeros((nx_m, ny_m, nz_m), bool)
    m_wire[:, 0, 0] = True
    m_all = m_big | m_wire
    used_m = np.flatnonzero(m_all.ravel())
    imap = np.full(nm, -1, dtype=np.int32)
    imap[used_m] = np.arange(len(used_m), dtype=np.int32)
    g_full = np.full((nx_m, ny_m, nz_m), -1, dtype=np.int32)
    g_full[m_big] = 0
    g_full[:16, 0, 0] = 1
    g_full[16:, 0, 0] = 2
    g_m = g_full.ravel()[used_m]
    faces_m, ws_m = [], []
    for axis in range(3):
        if axis < 2:
            i, j = num_m, np.roll(num_m, -1, axis)
        else:
            i, j = num_m[:, :, :-1], num_m[:, :, 1:]
        ok = m_all.ravel()[i.ravel()] & m_all.ravel()[j.ravel()]
        ii, jj = imap[i.ravel()[ok]], imap[j.ravel()[ok]]
        diff = g_m[ii] != g_m[jj]
        w = np.where(diff, h4 * h4 / (h4 + 1.5), h4)
        faces_m.append(T.Faces(ii, jj, diff, np.ones(len(ii)), np.ones(len(ii), bool)))
        ws_m.append(w)
    Am = T.laplace(faces_m, ws_m, len(used_m))
    bm = np.bincount(faces_m[0].above, ws_m[0] * h4, len(used_m)) - np.bincount(faces_m[0].below, ws_m[0] * h4, len(used_m))
    # Direct LU reference (pin 1 voxel in each of the 2 connected components!)
    comp_m = T.pieces(np.concatenate([f.below for f in faces_m]), np.concatenate([f.above for f in faces_m]), len(used_m))
    Am_pin = Am.tolil()
    for c_id in np.unique(comp_m):
        idx0 = int(np.flatnonzero(comp_m == c_id)[0])
        Am_pin[idx0, idx0] += Am.diagonal()[idx0]
    psi_m_ref = spsolve(Am_pin.tocsc(), bm)
    f_m_ref = float((ws_m[0] * (psi_m_ref[faces_m[0].below] - psi_m_ref[faces_m[0].above] + h4) * h4).sum()) / (nm * h4 ** 3)
    # T.solved() answer
    psi_m_cg, st_m, left_m = T.solved(Am, bm, np.zeros(len(used_m)), T.RESIDUAL, g_m, most=20000)
    f_m_cg = max(0.0, float((ws_m[0] * (psi_m_cg[faces_m[0].below] - psi_m_cg[faces_m[0].above] + h4) * h4).sum())) / (nm * h4 ** 3)
    # Also test WITH small roundoff bug (tied=True on big grain 0!)
    psi_m_bug, st_mb, left_mb, tied_mb = solved_with_injected_small_roundoff(Am, bm, g_m, 2e-9 * float(Am.diagonal().max()), most=20000)
    f_m_bug = max(0.0, float((ws_m[0] * (psi_m_bug[faces_m[0].below] - psi_m_bug[faces_m[0].above] + h4) * h4).sum())) / (nm * h4 ** 3)
    print(f"    Reference f_x = {f_m_ref:.8e}")
    print(f"    T.solved (clean): steps={st_m}, left={left_m:.2e}, f_x={f_m_cg:.8e}, rel_err={(f_m_cg/f_m_ref-1)*100:+.4f}%")
    print(f"    T.solved (tied=True roundoff): steps={st_mb}, left={left_mb:.2e}, f_x={f_m_bug:.8e}, rel_err={(f_m_bug/f_m_ref-1)*100:+.4f}%")

    # Test C: Check `f_x` on `along()` when a NON-PERCOLATING block has `left <= 1e-7` vs `f_x = 0`!
    # Wait: what if `f_x` is evaluated with the linear formula `w * (psi[i] - psi[j] + h) * h` vs quadratic energy `sum w * (psi[i]-psi[j]+h)^2`?
    # LOOK AT `along()` LINE 305:
    #   f = max(0.0, float((w * (psi[i] - psi[j] + h) * h).sum())) / math.prod(grid.size)
    # HOLD ON!! THAT IS THE FIRST-ORDER LINEAR FORMULA `b^T psi + sum w h^2`, NOT THE SECOND-ORDER ENERGY FORMULA!!
    # Check error scaling: if `psi = psi* + e`, then:
    #   Linear flux: sum w (psi_i - psi_j + h) h = sum w (psi*_i - psi*_j + h) h - b^T e  (FIRST-ORDER ERROR in e!!)
    #   Energy flux: sum_{all faces} w (psi_i - psi_j + h_axis)^2 = E(psi*) + e^T A e      (SECOND-ORDER ERROR in e!!)
    # TEST THIS RIGHT NOW!!
    print("\n  Test C: First-order flux error in `along()` vs second-order energy error (and `left <= 1e-7` convergence error!):")
    # Take the non-percolating big block ONLY (true f_x = 0.0!) and also with a thin percolating wire:
    # What if `T.solved()` stops at `size(r) <= 1e-8 * first` on a high-aspect-ratio non-percolating cluster (like 96-voxel AM sphere)?
    for Lx in (32, 64, 96):
        # Single non-percolating 1D-thick rod of length Lx (1 grain, exact f_x = 0.0!)
        n_r = Lx * 4 * 4
        num_r = np.arange(n_r, dtype=np.int32).reshape(Lx, 4, 4)
        # Non-periodic in x (gap between Lx-1 and 0!)
        ix_r, jx_r = num_r[:-1, :, :].ravel(), num_r[1:, :, :].ravel()
        iy_r, jy_r = num_r.ravel(), np.roll(num_r, -1, 1).ravel()
        iz_r, jz_r = num_r[:, :, :-1].ravel(), num_r[:, :, 1:].ravel()
        gr = np.zeros(n_r, dtype=np.int32)
        wr = [np.full(len(ix_r), h4), np.full(len(iy_r), h4), np.full(len(iz_r), h4)]
        Ar = T.laplace([T.Faces(ix_r, jx_r), T.Faces(iy_r, jy_r), T.Faces(iz_r, jz_r)], wr, n_r)
        br = np.bincount(jx_r, wr[0] * h4, n_r) - np.bincount(ix_r, wr[0] * h4, n_r)
        psi_r, st_r, left_r = T.solved(Ar, br, np.zeros(n_r), T.RESIDUAL, gr, most=20000)
        f_lin = float((wr[0] * (psi_r[ix_r] - psi_r[jx_r] + h4) * h4).sum()) / ((Lx + 2) * 4 * 4 * h4 ** 3)
        # Second-order energy formula:
        e_quad = (float((wr[0] * (psi_r[ix_r] - psi_r[jx_r] + h4) ** 2).sum())
                  + float((wr[1] * (psi_r[iy_r] - psi_r[jy_r]) ** 2).sum())
                  + float((wr[2] * (psi_r[iz_r] - psi_r[jz_r]) ** 2).sum())) / ((Lx + 2) * 4 * 4 * h4 ** 3)
        print(f"    Non-percolating rod Lx={Lx:2d} (exact f=0): steps={st_r:4d}, left={left_r:.2e}, f_along_linear={f_lin:+.3e}, f_energy={e_quad:.3e}")

    # Test D: EXACTLY TEST `solved_fixed()` (explicitly passing `tied` from plate/Dirichlet presence + building `small`
    # with exact inter-grain faces ONLY so intra-grain cancellation NEVER enters `small`!)
    print("\n[A5-6] Verifying CLEAN FIX prototype: build `small` from inter-grain faces + explicit Dirichlet `extra` only!")
    def solved_fixed(a, b, start, residual, group, extra=None, most=20000):
        """Fix: (1) build coarse matrix ONLY from off-diagonal inter-grain faces + explicit Dirichlet `extra`
        (ZERO intra-grain +d/-w cancellation!), (2) detect tied components strictly from `extra > 0` (never roundoff of small.sum(1)),
        (3) guard pq <= 0 / rz <= 0, and (4) optionally project out nullspace drift."""
        d = a.diagonal()
        inverse = np.divide(1.0, d, out=np.zeros_like(d), where=d > 0)
        names, of = np.unique(group, return_inverse=True)
        # Extract strictly off-diagonal entries of `a` connecting DIFFERENT grains -> exact non-positive off-diagonals!
        entries = a.tocoo()
        r_g, c_g = of[entries.row], of[entries.col]
        inter = (r_g != c_g) & (entries.data != 0.0)
        # Sum inter-grain conductances (-entries.data > 0) cleanly with ZERO intra-grain cancellation!
        w_inter = -entries.data[inter]
        ri, ci = r_g[inter], c_g[inter]
        diag_small = np.bincount(ri, w_inter, len(names))
        if extra is not None:
            tied_g = np.bincount(of, extra, len(names))
            diag_small = diag_small + tied_g
        else:
            tied_g = np.zeros(len(names))
        k_g = np.arange(len(names))
        small = coo_matrix((np.concatenate([diag_small, -w_inter]),
                            (np.concatenate([k_g, ri]), np.concatenate([k_g, ci]))),
                           shape=(len(names), len(names))).tocsr()
        own, piece = small.diagonal(), connected_components(small, directed=False)[1]
        tied = np.bincount(piece, tied_g) > 0.0
        hold = np.zeros(len(names))
        for q in np.flatnonzero(~tied):
            g = np.flatnonzero(piece == q)
            g = g[own[g].argmax()]
            hold[g] = max(own[g], 1e-3 * d.max())
        lu = splu((small + diags(hold)).tocsc())
        help_ = lambda r: inverse * r + lu.solve(np.bincount(of, r, len(names)))[of]
        size = lambda q: math.sqrt(float((q * q * inverse).sum()))
        x, first = start.copy(), size(b)
        if first == 0.0:
            return np.zeros_like(b), 0, 0.0
        r = b - a @ x
        z = help_(r)
        p, rz, steps = z.copy(), float(r @ z), 0
        while size(r) > residual * first and steps < most:
            q = a @ p
            pq = float(p @ q)
            if pq <= 0.0:
                break
            s = rz / pq
            x += s * p
            r -= s * q
            z = help_(r)
            rz, before = float(r @ z), rz
            if before <= 0.0:
                break
            p = z + rz / before * p
            steps += 1
        return x, steps, size(r) / first

    # Verify solved_fixed on A4 (with zero error!) and on the 2-cluster mixture Am!
    x_fix4, st_f4, left_f4 = solved_fixed(A4, b4, np.zeros(n4), T.RESIDUAL, g4, extra=None)
    f_fix4 = max(0.0, float((wx * (x_fix4[ix] - x_fix4[jx] + h4) * h4).sum())) / (nx4 * ny4 * nz4 * h4 ** 3)
    x_fixm, st_fm, left_fm = solved_fixed(Am, bm, np.zeros(len(used_m)), T.RESIDUAL, g_m, extra=None)
    f_fixm = max(0.0, float((ws_m[0] * (x_fixm[faces_m[0].below] - x_fixm[faces_m[0].above] + h4) * h4).sum())) / (nm * h4 ** 3)
    print(f"  solved_fixed on A4: steps={st_f4}, left={left_f4:.2e}, f_x={f_fix4:.8f} (err={(f_fix4/f4_ref-1)*100:+.5f}%)")
    print(f"  solved_fixed on Am: steps={st_fm}, left={left_fm:.2e}, f_x={f_fixm:.8e} (err={(f_fixm/f_m_ref-1)*100:+.5f}%)")


if __name__ == "__main__":
    run_a3_transport_checks()
    run_a5_solver_autopsy()
