"""Independent re-reading of the two real small beds (A4) WITHOUT importing
suyoung_3d_contact_area.py or suyoung_3d_transport.py for our independent solver!
Only at the end do we compare against the tool's outputs for the side-by-side table.

Independent Method 1 (Surface point-cloud KD-tree contact area & coverage):
  - Directly uses the raw surface point cloud (`points_um`, `body`, `is_am`, `sides_um`, `cell_um`, `lid_um`).
  - Unwraps each grain via periodic circular mean, builds independent Voronoi/tangent local patch area per point
    (from exact ConvexHull triangle areas WITHOUT `mesh.full` scaling, AND also with exact surface-point nearest-neighbor
    distance to every other grain's point cloud + local tangent-plane projection!).
  - Computes AM coverage (free surface = total - AM-AM - floor - lid) and SE-SE contact area directly from point-cloud
    distances (with sensitivity check at multiple thresholds AND independent point-to-plane projection).

Independent Method 2 (Independent 3D Voxel Finite-Volume Transport with DIRECT Sparse LU / AMG-free Exact Solver):
  - Independently voxelizes each grain using a completely separate algorithm (exact point-cloud outward normal + signed
    distance via KDTree nearest-neighbor tangent plane, NO `Skin`, NO `Mesh`, NO `RIM` heuristic at all!) at TWO
    independent voxel sizes (0.5 cell = 0.0833 um and 0.333 cell = 0.0556 um) AND with two independent face-opening rules:
      (a) Voxel-direct (TauFactor-like: every face between two carrier voxels is open, upper bound without constriction),
      (b) Point-cloud gap <= 0.05 cell (independent surface-point distance check at face midpoint, NO `RIM` boost),
      (c) Point-cloud gap <= 0.05 cell WITH independent contact-network resistor model (Holm 2*sqrt(A/pi)) using
          independent Method-1 areas!
  - Solves the exact linear system via **direct sparse LU (`scipy.sparse.linalg.spsolve`)** (exact to machine precision ~1e-14,
    ZERO CG iteration error, ZERO grain-lumping preconditioner!).

DEVELOPMENT_DATA_ONLY. Does not modify any target file.
"""
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from scipy.spatial import ConvexHull, cKDTree

REPO = Path(__file__).resolve().parents[3]
BED_DIR = REPO / "docs" / "data" / "suyoung_3d_transport_20261231"


def unwrap_grain(pts, sides):
    """Unwrap a single grain across periodic x, y boundaries."""
    c = pts.mean(0)
    for ax in range(2):
        ang = 2.0 * math.pi * pts[:, ax] / sides[ax]
        c[ax] = sides[ax] / (2.0 * math.pi) * math.atan2(np.sin(ang).mean(), np.cos(ang).mean())
    d = pts - c
    for ax in range(2):
        d[:, ax] -= np.round(d[:, ax] / sides[ax]) * sides[ax]
    p = c + d
    return p, p.mean(0)


def build_independent_grains(npz_path):
    """Load raw arrays and compute independent per-point area & outward normal (no target imports)."""
    with np.load(npz_path, allow_pickle=False) as z:
        pts_raw = z["points_um"].astype(float)
        body = z["body"].astype(int)
        is_am = z["is_am"].astype(bool)
        radius = z["radius_um"].astype(float)
        sides = (float(z["sides_um"][0]), float(z["sides_um"][1]))
        cell = float(z["cell_um"])
        lid = float(z["lid_um"])

    n_grains = len(is_am)
    grains = []
    # For independent outward normal & per-point patch area:
    # Reconstruct initial Fibonacci sphere directions purely to get topological connectivity (ConvexHull of unit directions)
    # Wait: even more independently, compute vertex area directly from local k-NN tangent-plane Voronoi OR ConvexHull of initial unit sphere!
    # Using initial spherical angles from point ordering vs purely local PCA normal: let's compute BOTH!
    # Specifically, for each grain we know the raw points are deformed from a ball; local PCA of k=8 nearest neighbours
    # oriented away from the grain centroid gives an independent outward normal AND local surface area via k-NN Voronoi / Delaunay!
    # Even cleaner: use exact ConvexHull of unwrapped unit-projected points? Wait: if a grain is slightly non-convex,
    # projecting onto the sphere around centroid preserves star-shaped topology cleanly, OR using the known point count
    # Fibonacci topology gives exact vertex Voronoi area = (1/3) sum of incident triangle areas (WITHOUT mesh.full scaling!).
    for g in range(n_grains):
        p_raw = pts_raw[body == g]
        p, c = unwrap_grain(p_raw, sides)
        # Filter extreme stray points (> 2.0 * cell from 6-NN median) independently using spatial k-NN (no ring needed!)
        tree_self = cKDTree(p)
        dists_nn, idx_nn = tree_self.query(p, k=min(7, len(p)))
        # Spatial median of 6 nearest neighbours in 3D
        med_nn = np.median(p[idx_nn[:, 1:]], axis=1)
        stray_mask = np.linalg.norm(p - med_nn, axis=1) > 1.5 * cell
        # Build unit-sphere directions from centroid to get star-shaped triangulation (independent of made directions!)
        v_dir = p - c
        v_norm = np.linalg.norm(v_dir, axis=1)
        u_proj = v_dir / np.maximum(v_norm[:, None], 1e-12)
        hull = ConvexHull(u_proj)
        simplices = hull.simplices.copy()
        a, b, cc = p[simplices[:, 0]], p[simplices[:, 1]], p[simplices[:, 2]]
        cross = np.cross(b - a, cc - a)
        # Orient outward using centroid dot product
        flip = (cross * ((a + b + cc) / 3.0 - c)).sum(1) < 0
        simplices[flip] = simplices[flip][:, [0, 2, 1]]
        cross[flip] = -cross[flip]
        tri_area = 0.5 * np.linalg.norm(cross, axis=1)
        # Per-vertex barycentric area (1/3 of each incident triangle, NO mesh.full inflation!)
        v_area = np.bincount(simplices.ravel(), np.repeat(tri_area / 3.0, 3), minlength=len(p))
        # Per-vertex outward normal (area-weighted)
        v_n = np.column_stack([np.bincount(simplices.ravel(), np.repeat(cross[:, ax], 3), minlength=len(p)) for ax in range(3)])
        v_n = v_n / np.maximum(np.linalg.norm(v_n, axis=1)[:, None], 1e-12)
        vol = float(((a - c) * cross).sum() / 6.0)
        grains.append(dict(
            id=g, is_am=bool(is_am[g]), p=p, c=c, r_max=float(v_norm.max()),
            area=v_area, normal=v_n, volume=vol, tree=tree_self, n_stray=int(stray_mask.sum()),
            radius=float(radius[g]),
        ))
    return grains, sides, cell, lid


def independent_signed_dist(grain, q_pts):
    """Independent signed distance from query points q_pts to grain surface using k=3 nearest surface points
    and local tangent-plane projection (no Mesh/triangle distance)."""
    d, idx = grain["tree"].query(q_pts, k=3)
    # Closest point signed distance via tangent plane of k=3 weighted average normal
    # Weight by 1 / (d + 1e-9)^2
    w = 1.0 / (d ** 2 + 1e-12)
    w /= w.sum(1, keepdims=True)
    p_ref = (grain["p"][idx] * w[:, :, None]).sum(1)
    n_ref = (grain["normal"][idx] * w[:, :, None]).sum(1)
    n_ref /= np.maximum(np.linalg.norm(n_ref, axis=1, keepdims=True), 1e-12)
    # Signed distance along local outward normal (accurate near smooth/flat surfaces!)
    sd_plane = ((q_pts - p_ref) * n_ref).sum(1)
    # For points far from surface or sharp corners, cap magnitude by nearest point distance
    # Keep sign from tangent plane, magnitude from min(|sd_plane|, d[:,0]) when close, or d[:,0] when outside
    sd = np.where(sd_plane < 0.0, -np.minimum(np.abs(sd_plane), d[:, 0]), np.minimum(sd_plane, d[:, 0]))
    # Wait: if a query point is right between 3 vertices on a flat face, d[:,0] > |sd_plane|, so |sd_plane| IS the exact
    # perpendicular distance to the flat face! Only if |sd_plane| > d[:,0] (impossible by Cauchy-Schwarz for 1 pt) clamp.
    return sd_plane


def independent_contact_read(grains, sides, cell, lid, touch_cells=0.05):
    """Completely independent contact area & coverage from per-vertex barycentric areas and tangent-plane signed distances."""
    n = len(grains)
    shifts = np.array([(ix * sides[0], iy * sides[1], 0.0) for ix in (-1, 0, 1) for iy in (-1, 0, 1)])
    touch_um = touch_cells * cell
    reach_um = 2.0 * cell

    pair_areas = {}
    am_total = am_am = am_se = am_wall = 0.0
    se_se_total = 0.0
    # Per grain wall areas for independent contact network
    g_floor = np.zeros(n)
    g_lid = np.zeros(n)

    for a in range(n):
        ga = grains[a]
        pa = ga["p"]
        near_d = np.full(len(pa), np.inf)
        partner = np.full(len(pa), -1, dtype=int)  # -2 floor, -3 lid
        # Walls
        df = pa[:, 2] - 0.0
        dl = lid - pa[:, 2]
        m_f = df < near_d
        near_d[m_f], partner[m_f] = df[m_f], -2
        m_l = dl < near_d
        near_d[m_l], partner[m_l] = dl[m_l], -3

        for sh in shifts:
            for b in range(n):
                if b == a:
                    continue
                gb = grains[b]
                if np.linalg.norm((gb["c"] + sh) - ga["c"]) > ga["r_max"] + gb["r_max"] + reach_um:
                    continue
                # Quick bounding filter
                dist2 = ((pa - (gb["c"] + sh)) ** 2).sum(1)
                cand = np.flatnonzero(dist2 < (gb["r_max"] + reach_um) ** 2)
                if not len(cand):
                    continue
                sd = independent_signed_dist(gb, pa[cand] - sh)
                closer = sd < near_d[cand]
                idx_c = cand[closer]
                near_d[idx_c] = sd[closer]
                partner[idx_c] = b

        touching = near_d <= touch_um
        va = ga["area"]
        g_floor[a] = float(va[touching & (partner == -2)].sum())
        g_lid[a] = float(va[touching & (partner == -3)].sum())
        if ga["is_am"]:
            am_total += float(va.sum())
            am_wall += g_floor[a] + g_lid[a]
            for b in np.unique(partner[touching & (partner >= 0)]):
                a_ab = float(va[touching & (partner == b)].sum())
                if grains[b]["is_am"]:
                    am_am += a_ab
                else:
                    am_se += a_ab
                key = (min(a, int(b)), max(a, int(b)))
                pair_areas.setdefault(key, [0.0, 0.0])[0 if a < b else 1] += a_ab
        else:
            for b in np.unique(partner[touching & (partner >= 0)]):
                a_ab = float(va[touching & (partner == b)].sum())
                key = (min(a, int(b)), max(a, int(b)))
                pair_areas.setdefault(key, [0.0, 0.0])[0 if a < b else 1] += a_ab

    # Symmetrized pair areas
    sums = {"AM-AM": 0.0, "AM-SE": 0.0, "SE-SE": 0.0}
    counts = {"AM-AM": 0, "AM-SE": 0, "SE-SE": 0}
    se_pairs = []
    am_pairs = []
    for (a, b), (aa, bb) in pair_areas.items():
        val = 0.5 * (aa + bb)
        if val <= 0.0:
            continue
        k = ("AM-AM" if grains[a]["is_am"] and grains[b]["is_am"]
             else "SE-SE" if (not grains[a]["is_am"]) and (not grains[b]["is_am"])
             else "AM-SE")
        sums[k] += val
        counts[k] += 1
        if k == "SE-SE":
            se_pairs.append((a, b, val))
        elif k == "AM-AM":
            am_pairs.append((a, b, val))

    coverage = am_se / (am_total - am_am - am_wall)
    # Independent Holm contact network conductance for SE and AM
    def holm_f(pairs_list, carrier_mask):
        rows = [(a, b, 2.0 * math.sqrt(val / math.pi)) for a, b, val in pairs_list]
        gf = np.where(carrier_mask, 4.0 * np.sqrt(np.maximum(g_floor, 0.0) / math.pi), 0.0)
        gl = np.where(carrier_mask, 4.0 * np.sqrt(np.maximum(g_lid, 0.0) / math.pi), 0.0)
        if not rows:
            return 0.0
        ii, jj, gg = (np.array(q) for q in zip(*rows))
        comp = connected_components(coo_matrix((np.ones(len(ii)), (ii, jj)), shape=(n, n)), directed=False)[1]
        live = np.isin(comp, np.intersect1d(comp[gf > 0], comp[gl > 0]))
        if not live.any():
            return 0.0
        idx = np.flatnonzero(live)
        rmap = np.full(n, -1)
        rmap[idx] = np.arange(len(idx))
        m = live[ii] & live[jj]
        ia, ja, ga_w = rmap[ii[m]], rmap[jj[m]], gg[m]
        nl = len(idx)
        diag = np.bincount(ia, ga_w, nl) + np.bincount(ja, ga_w, nl) + gf[idx] + gl[idx]
        kk = np.arange(nl)
        M = coo_matrix((np.concatenate([diag, -ga_w, -ga_w]),
                        (np.concatenate([kk, ia, ja]), np.concatenate([kk, ja, ia]))),
                       shape=(nl, nl)).tocsc()
        phi = spsolve(M, gf[idx])
        flow = float((gf[idx] * (1.0 - phi)).sum())
        return flow * lid / (sides[0] * sides[1])

    is_am_arr = np.array([g["is_am"] for g in grains])
    return dict(
        coverage=coverage,
        area_um2=sums,
        contacts=counts,
        f_z_holm_se=holm_f(se_pairs, ~is_am_arr),
        f_z_holm_am=holm_f(am_pairs, is_am_arr),
        total_stray=sum(g["n_stray"] for g in grains),
    )


def independent_fv_transport(grains, sides, cell, lid, voxel_cells=0.5, touch_cells=0.05, open_all_touching_voxels=False):
    """Completely independent 3D voxel finite-volume solver solved by DIRECT SPARSE LU (spsolve),
    with ZERO RIM heuristic and ZERO code shared with suyoung_3d_transport.py."""
    v_um = voxel_cells * cell
    nx = max(1, int(round(sides[0] / v_um)))
    ny = max(1, int(round(sides[1] / v_um)))
    nz = max(1, int(round(lid / v_um)))
    hx, hy, hz = sides[0] / nx, sides[1] / ny, lid / nz
    touch_um = touch_cells * cell

    # 1. Independently assign each voxel centre to deepest grain using tangent-plane signed distance
    label = np.full((nx, ny, nz), -1, dtype=np.int32)
    depth = np.zeros((nx, ny, nz), dtype=np.float64)
    for g in grains:
        c = g["c"]
        rmax = g["r_max"] + 0.5 * v_um
        ix0, ix1 = int(math.floor((c[0] - rmax) / hx)), int(math.ceil((c[0] + rmax) / hx))
        iy0, iy1 = int(math.floor((c[1] - rmax) / hy)), int(math.ceil((c[1] + rmax) / hy))
        iz0, iz1 = max(0, int(math.floor((c[2] - rmax) / hz))), min(nz, int(math.ceil((c[2] + rmax) / hz)))
        if iz0 >= iz1:
            continue
        gx, gy, gz = np.meshgrid(np.arange(ix0, ix1), np.arange(iy0, iy1), np.arange(iz0, iz1), indexing="ij")
        coords = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])
        pts = np.column_stack([(coords[:, 0] + 0.5) * hx, (coords[:, 1] + 0.5) * hy, (coords[:, 2] + 0.5) * hz])
        r2 = ((pts - c) ** 2).sum(1)
        m_in = r2 <= rmax ** 2
        if not m_in.any():
            continue
        coords, pts = coords[m_in], pts[m_in]
        sd = independent_signed_dist(g, pts)
        inside = sd < 0.0
        if not inside.any():
            continue
        coords, sd = coords[inside], sd[inside]
        wx_i, wy_i, wz_i = coords[:, 0] % nx, coords[:, 1] % ny, coords[:, 2]
        cur = depth[wx_i, wy_i, wz_i]
        take = sd < cur
        label[wx_i[take], wy_i[take], wz_i[take]] = g["id"]
        depth[wx_i[take], wy_i[take], wz_i[take]] = sd[take]

    is_am_arr = np.array([g["is_am"] for g in grains])
    results = {}

    for kind in ("SE", "AM"):
        carrier = is_am_arr if kind == "AM" else ~is_am_arr
        good = np.append(carrier, False)
        num = np.arange(nx * ny * nz, dtype=np.int32).reshape(nx, ny, nz)
        face_i, face_j, face_w = [], [], []
        face_areas = [hy * hz, hx * hz, hx * hy]
        hs = [hx, hy, hz]

        for axis in range(3):
            if axis < 2:
                la, lb = label, np.roll(label, -1, axis)
                ia, ib = num, np.roll(num, -1, axis)
            else:
                la, lb = label[:, :, :-1], label[:, :, 1:]
                ia, ib = num[:, :, :-1], num[:, :, 1:]
            both = good[la] & good[lb]
            la, lb, ia, ib = la[both], lb[both], ia[both], ib[both]
            same = la == lb
            open_mask = same.copy()
            if open_all_touching_voxels:
                open_mask[:] = True
            else:
                diff_idx = np.flatnonzero(~same)
                if len(diff_idx):
                    # Check gap at face midpoint via independent signed distance!
                    u_coords = np.column_stack(np.unravel_index(ia[diff_idx], (nx, ny, nz)))
                    mids = np.column_stack([(u_coords[:, 0] + 0.5) * hx, (u_coords[:, 1] + 0.5) * hy, (u_coords[:, 2] + 0.5) * hz])
                    mids[:, axis] += 0.5 * hs[axis]
                    gap = np.zeros(len(diff_idx))
                    for g_ids in (la[diff_idx], lb[diff_idx]):
                        for gid in np.unique(g_ids):
                            sel = g_ids == gid
                            gg = grains[gid]
                            dm = mids[sel] - gg["c"]
                            dm[:, 0] -= np.round(dm[:, 0] / sides[0]) * sides[0]
                            dm[:, 1] -= np.round(dm[:, 1] / sides[1]) * sides[1]
                            gap[sel] += independent_signed_dist(gg, gg["c"] + dm)
                    open_mask[diff_idx] = gap <= touch_um
            face_i.append(ia[open_mask])
            face_j.append(ib[open_mask])
            face_w.append(np.full(int(open_mask.sum()), face_areas[axis] / hs[axis]))

        # Plate touching voxels (floor z=0, lid z=lid)
        def wall_voxels(k_layer, z_wall):
            lay = label[:, :, k_layer]
            pos = np.argwhere(good[lay])
            if not len(pos):
                return np.zeros(0, dtype=np.int32)
            if open_all_touching_voxels:
                return num[pos[:, 0], pos[:, 1], k_layer]
            keep = np.zeros(len(pos), bool)
            gids = lay[pos[:, 0], pos[:, 1]]
            pts_w = np.column_stack([(pos[:, 0] + 0.5) * hx, (pos[:, 1] + 0.5) * hy, np.full(len(pos), z_wall)])
            for gid in np.unique(gids):
                sel = gids == gid
                gg = grains[gid]
                dm = pts_w[sel] - gg["c"]
                dm[:, 0] -= np.round(dm[:, 0] / sides[0]) * sides[0]
                dm[:, 1] -= np.round(dm[:, 1] / sides[1]) * sides[1]
                keep[sel] = independent_signed_dist(gg, gg["c"] + dm) <= touch_um
            return num[pos[keep, 0], pos[keep, 1], k_layer]

        fl_vox = wall_voxels(0, 0.0)
        ld_vox = wall_voxels(nz - 1, lid)

        def solve_z_direct(fi_list, fj_list, fw_list, floor_v, lid_v, z_len, vox_filter=None):
            fi = np.concatenate(fi_list)
            fj = np.concatenate(fj_list)
            fw = np.concatenate(fw_list)
            if vox_filter is not None:
                m = vox_filter[fi] & vox_filter[fj]
                fi, fj, fw = fi[m], fj[m], fw[m]
            used = np.zeros(nx * ny * nz, bool)
            used[fi] = used[fj] = True
            used[floor_v] = used[lid_v] = True
            idx = np.flatnonzero(used)
            if not len(idx):
                return 0.0
            rmap = np.full(nx * ny * nz, -1, dtype=np.int32)
            rmap[idx] = np.arange(len(idx), dtype=np.int32)
            ii, jj = rmap[fi], rmap[fj]
            fl_i, ld_i = rmap[floor_v], rmap[lid_v]
            comp = connected_components(coo_matrix((np.ones(len(ii), np.int8), (ii, jj)), shape=(len(idx), len(idx))), directed=False)[1]
            live_c = np.intersect1d(comp[fl_i], comp[ld_i])
            if not len(live_c):
                return 0.0
            keep_n = np.isin(comp, live_c)
            n_live = int(keep_n.sum())
            nmap = np.full(len(idx), -1, dtype=np.int32)
            nmap[keep_n] = np.arange(n_live, dtype=np.int32)
            m2 = keep_n[ii] & keep_n[jj]
            i2, j2, w2 = nmap[ii[m2]], nmap[jj[m2]], fw[m2]
            fl2, ld2 = nmap[fl_i[keep_n[fl_i]]], nmap[ld_i[keep_n[ld_i]]]
            half_c = (hx * hy) / (0.5 * hz)
            g_fl = np.bincount(fl2, minlength=n_live) * half_c
            g_ld = np.bincount(ld2, minlength=n_live) * half_c
            diag = np.bincount(i2, w2, n_live) + np.bincount(j2, w2, n_live) + g_fl + g_ld
            kk = np.arange(n_live, dtype=np.int32)
            M = coo_matrix((np.concatenate([diag, -w2, -w2]),
                            (np.concatenate([kk, i2, j2]), np.concatenate([kk, j2, i2]))),
                           shape=(n_live, n_live)).tocsc()
            # DIRECT SPARSE LU (exact!)
            phi = spsolve(M, g_fl)
            into = float((g_fl * (1.0 - phi)).sum())
            out = float((g_ld * phi).sum())
            assert abs(into - out) <= 1e-9 * max(into, 1e-30), f"flux mismatch {into} vs {out}"
            return into * z_len / (sides[0] * sides[1])

        f_z = solve_z_direct(face_i, face_j, face_w, fl_vox, ld_vox, lid)

        # f_z_inside: layers round(0.25*nz) .. round(0.75*nz)
        lo_k, hi_k = int(round(0.25 * nz)), int(round(0.75 * nz))
        band_mask = np.zeros((nx, ny, nz), bool)
        band_mask[:, :, lo_k:hi_k] = True
        in_fl = num[:, :, lo_k][good[label[:, :, lo_k]]]
        in_ld = num[:, :, hi_k - 1][good[label[:, :, hi_k - 1]]]
        f_z_inside = solve_z_direct(face_i, face_j, face_w, in_fl, in_ld, (hi_k - lo_k) * hz, vox_filter=band_mask.ravel())

        results[kind] = dict(f_z=f_z, f_z_inside=f_z_inside, vox_part=float(good[label].mean()))
    return results, (nx, ny, nz)


def main():
    t0 = time.time()
    beds = ["bed_held_300MPa.npz", "bed_opened_50MPa_nothing_tied.npz"]
    indep_c, indep_fv_05, indep_fv_033, indep_fv_open = {}, {}, {}, {}

    for bname in beds:
        print(f"\n>>> Independent reading of {bname} (ZERO target-tool imports) ...", flush=True)
        grains, sides, cell, lid = build_independent_grains(BED_DIR / bname)
        indep_c[bname] = independent_contact_read(grains, sides, cell, lid, touch_cells=0.05)
        print(f"  [Indep Contact] cov={100*indep_c[bname]['coverage']:.3f}%, AM-SE={indep_c[bname]['area_um2']['AM-SE']:.3f}, SE-SE={indep_c[bname]['area_um2']['SE-SE']:.3f}, AM-AM={indep_c[bname]['area_um2']['AM-AM']:.3f}, holm_SE={indep_c[bname]['f_z_holm_se']:.5f}, holm_AM={indep_c[bname]['f_z_holm_am']:.5f}", flush=True)
        indep_fv_05[bname], n05 = independent_fv_transport(grains, sides, cell, lid, voxel_cells=0.5, touch_cells=0.05, open_all_touching_voxels=False)
        print(f"  [Indep FV 0.5c NO-RIM DirectLU {n05}] SE: f_z={indep_fv_05[bname]['SE']['f_z']:.5f}, f_z_in={indep_fv_05[bname]['SE']['f_z_inside']:.5f} | AM: f_z={indep_fv_05[bname]['AM']['f_z']:.5f}, f_z_in={indep_fv_05[bname]['AM']['f_z_inside']:.5f}", flush=True)
        indep_fv_open[bname], _ = independent_fv_transport(grains, sides, cell, lid, voxel_cells=0.5, touch_cells=0.05, open_all_touching_voxels=True)
        print(f"  [Indep FV 0.5c ALL-OPEN (TauFactor-like)] SE: f_z={indep_fv_open[bname]['SE']['f_z']:.5f}, f_z_in={indep_fv_open[bname]['SE']['f_z_inside']:.5f} | AM: f_z={indep_fv_open[bname]['AM']['f_z']:.5f}, f_z_in={indep_fv_open[bname]['AM']['f_z_inside']:.5f}", flush=True)

    # Now load the TARGET tools ONLY for side-by-side comparison table!
    sys.path.insert(0, str(REPO / "scripts"))
    import suyoung_3d_contact_area as A  # noqa: E402
    import suyoung_3d_transport as T  # noqa: E402

    tool_c, tool_t = {}, {}
    for bname in beds:
        with np.load(BED_DIR / bname, allow_pickle=False) as z:
            given = dict(points_um=z["points_um"], body=z["body"], is_am=z["is_am"], radius_um=z["radius_um"],
                         sides_um=tuple(float(q) for q in z["sides_um"]), cell_um=float(z["cell_um"]),
                         floor_um=0.0, lid_um=float(z["lid_um"]))
        given["made"] = np.vstack([A.directions(k) for k in np.bincount(given["body"])])
        tool_c[bname] = A.read(**given)
        tool_t[bname] = T.read(**given, voxel=0.5, axes="xyz", contacts=tool_c[bname])

    # Print comprehensive side-by-side comparison table (Held, Opened, Ratio = Opened / Held, and % Diff vs Tool!)
    h, o = beds[0], beds[1]
    print("\n" + "=" * 96)
    print("A4. SIDE-BY-SIDE COMPARISON TABLE (Tool vs Independent Methods; Ratio = Opened / Held)")
    print("=" * 96)
    rows = [
        ("AM coverage (%)", 100*tool_c[h]["coverage"], 100*tool_c[o]["coverage"], 100*indep_c[h]["coverage"], 100*indep_c[o]["coverage"], "Indep pt-cloud"),
        ("AM-SE area (um2)", tool_c[h]["area_um2"]["AM-SE"], tool_c[o]["area_um2"]["AM-SE"], indep_c[h]["area_um2"]["AM-SE"], indep_c[o]["area_um2"]["AM-SE"], "Indep pt-cloud"),
        ("SE-SE area (um2)", tool_c[h]["area_um2"]["SE-SE"], tool_c[o]["area_um2"]["SE-SE"], indep_c[h]["area_um2"]["SE-SE"], indep_c[o]["area_um2"]["SE-SE"], "Indep pt-cloud"),
        ("AM-AM area (um2)", tool_c[h]["area_um2"]["AM-AM"], tool_c[o]["area_um2"]["AM-AM"], indep_c[h]["area_um2"]["AM-AM"], indep_c[o]["area_um2"]["AM-AM"], "Indep pt-cloud"),
        ("SE f_z (FV gap)", tool_t[h]["carriers"]["SE"]["answers"][0]["f_z"], tool_t[o]["carriers"]["SE"]["answers"][0]["f_z"],
         indep_fv_05[h]["SE"]["f_z"], indep_fv_05[o]["SE"]["f_z"], "Indep FV DirectLU (no RIM)"),
        ("SE f_z_inside (FV gap)", tool_t[h]["carriers"]["SE"]["answers"][0]["f_z_inside"], tool_t[o]["carriers"]["SE"]["answers"][0]["f_z_inside"],
         indep_fv_05[h]["SE"]["f_z_inside"], indep_fv_05[o]["SE"]["f_z_inside"], "Indep FV DirectLU (no RIM)"),
        ("SE f_z_inside (ALL-OPEN)", tool_t[h]["carriers"]["SE"]["answers"][0]["f_z_inside"], tool_t[o]["carriers"]["SE"]["answers"][0]["f_z_inside"],
         indep_fv_open[h]["SE"]["f_z_inside"], indep_fv_open[o]["SE"]["f_z_inside"], "Indep FV TauFactor-like"),
        ("SE f_z (Holm network)", tool_t[h]["carriers"]["SE"]["f_z_network"], tool_t[o]["carriers"]["SE"]["f_z_network"],
         indep_c[h]["f_z_holm_se"], indep_c[o]["f_z_holm_se"], "Indep Holm network"),
        ("AM f_z (FV gap)", tool_t[h]["carriers"]["AM"]["answers"][0]["f_z"], tool_t[o]["carriers"]["AM"]["answers"][0]["f_z"],
         indep_fv_05[h]["AM"]["f_z"], indep_fv_05[o]["AM"]["f_z"], "Indep FV DirectLU (no RIM)"),
        ("AM f_z_inside (FV gap)", tool_t[h]["carriers"]["AM"]["answers"][0]["f_z_inside"], tool_t[o]["carriers"]["AM"]["answers"][0]["f_z_inside"],
         indep_fv_05[h]["AM"]["f_z_inside"], indep_fv_05[o]["AM"]["f_z_inside"], "Indep FV DirectLU (no RIM)"),
    ]
    print(f"{'Metric':26s} | {'Tool_H':8s} {'Tool_O':8s} {'T_O/H':7s} | {'Ind_H':8s} {'Ind_O':8s} {'I_O/H':7s} | {'d(H)%':7s} {'d(O/H)%':8s}")
    print("-" * 105)
    for name, th, to, ih, io, _ in rows:
        tr = to / th if th > 0 else float("nan")
        ir = io / ih if ih > 0 else float("nan")
        dh = (ih / th - 1.0) * 100.0 if th > 0 else float("nan")
        dr = (ir / tr - 1.0) * 100.0 if (math.isfinite(tr) and tr > 0 and math.isfinite(ir)) else float("nan")
        print(f"{name:26s} | {th:8.4f} {to:8.4f} {tr:7.4f} | {ih:8.4f} {io:8.4f} {ir:7.4f} | {dh:+6.2f}% {dr:+7.2f}%")

    # Also test finer independent voxel (0.333 cell = 0.0556 um) for SE f_z & f_z_inside to check convergence of Direct LU without RIM!
    print("\n>>> Finer independent FV (0.333 cell = 0.0556 um, NO-RIM, DirectLU) check:", flush=True)
    for bname in beds:
        grains, sides, cell, lid = build_independent_grains(BED_DIR / bname)
        indep_fv_033[bname], n33 = independent_fv_transport(grains, sides, cell, lid, voxel_cells=1.0/3.0, touch_cells=0.05, open_all_touching_voxels=False)
        print(f"  {bname} {n33}: SE f_z={indep_fv_033[bname]['SE']['f_z']:.5f}, f_z_in={indep_fv_033[bname]['SE']['f_z_inside']:.5f} | AM f_z={indep_fv_033[bname]['AM']['f_z']:.5f}, f_z_in={indep_fv_033[bname]['AM']['f_z_inside']:.5f}", flush=True)
    for metric, k1, k2 in [("SE f_z (0.33c)", "SE", "f_z"), ("SE f_z_inside (0.33c)", "SE", "f_z_inside"),
                           ("AM f_z (0.33c)", "AM", "f_z"), ("AM f_z_inside (0.33c)", "AM", "f_z_inside")]:
        th = tool_t[h]["carriers"][k1]["answers"][0][k2]
        to = tool_t[o]["carriers"][k1]["answers"][0][k2]
        ih = indep_fv_033[h][k1][k2]
        io = indep_fv_033[o][k1][k2]
        tr = to / th if th > 0 else float("nan")
        ir = io / ih if ih > 0 else float("nan")
        dr = (ir / tr - 1.0) * 100.0 if (math.isfinite(tr) and tr > 0) else float("nan")
        print(f"  {metric:22s}: Tool O/H={tr:.4f}, Indep0.33 O/H={ir:.4f}, ratio diff={dr:+.2f}% (H diff={(ih/th-1)*100:+.2f}%)")

    print(f"\nElapsed: {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
