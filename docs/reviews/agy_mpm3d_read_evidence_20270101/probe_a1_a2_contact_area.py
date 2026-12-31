"""Independent adversarial probe for A1 (contact area & coverage) and A2 (brought_back).
DEVELOPMENT_DATA_ONLY. Runs with NumPy + SciPy only; does not touch any target file.
"""
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))
import suyoung_3d_contact_area as A  # noqa: E402


def fibonacci_sphere(n):
    return A.directions(n)


def engine_npts(r, cell, spacing=0.7):
    return max(12, int(math.ceil(4.0 * math.pi * r * r / (spacing * cell) ** 2 - 1e-6)))


def cut_sphere(centre, r, cuts, npts):
    """Push points outside each half-space (n . (p - c) > at) perpendicularly onto the plane."""
    p = r * fibonacci_sphere(npts)
    for axis, at in cuts:
        u = np.asarray(axis, float)
        u = u / np.linalg.norm(u)
        over = np.maximum(p @ u - at, 0.0)
        p = p - over[:, None] * u
    return np.asarray(centre, float) + p


def exact_cap_disc_area(r, at, gap_um, touch_um, flat_other=False):
    """Exact area of the disc of two cut spheres (or sphere against flat wall) including the TOUCH rim."""
    both = 1.0 if flat_other else 0.5
    h = at - both * (touch_um * r / at - gap_um)
    return math.pi * max(0.0, r * r - h * h)


def run_a1_known_shapes():
    print("=" * 72)
    print("A1. KNOWN-ANSWER SHAPES (engine point spacing 0.7 cells vs fine 0.35 cells)")
    print("=" * 72)
    cell = 0.125  # 8 cells/um
    sides = (20.0, 20.0)
    r_se, r_am = 0.5, 3.0
    rest = -0.1 * cell

    # Check Mesh.full inflation factor on engine-resolution SE and AM spheres
    print("\n[A1-0] Mesh.full area inflation factor (applied to flat contact triangles too!):")
    for name, r, cells in [("SE 6c", 0.5, 6), ("SE 8c", 0.5, 8), ("SE 12c", 0.5, 12), ("SE 14c", 0.5, 14),
                           ("AM 2um 6c", 1.0, 6), ("AM 3um 8c", 3.0, 8), ("AM 3um 12c", 3.0, 12)]:
        n = engine_npts(r, 1.0 / cells)
        m = A.Mesh(fibonacci_sphere(n))
        print(f"  {name:12s}: n_pts={n:5d}, mesh.full={m.full:.5f} (+{(m.full - 1)*100:.2f}%)")

    # (i) Sphere pressed onto flat floor (h = R - at): exact flat disc pi*(R^2 - at^2), plus touch rim
    print("\n[A1-1] Sphere pressed onto flat floor (R=0.5 um, 8c, gap=0 vs gap=-0.1c):")
    for spacing in (0.7, 0.35):
        n = engine_npts(r_se, cell, spacing)
        print(f"  -- spacing = {spacing} cells (n_pts={n}, mesh.full={A.Mesh(fibonacci_sphere(n)).full:.4f}) --")
        for flat_frac in (0.05, 0.10, 0.15, 0.20, 0.30):
            at = r_se * (1.0 - flat_frac)
            diam_cells = 2.0 * math.sqrt(r_se ** 2 - at ** 2) / cell
            # Pressed so flat bottom sits at z = 0 (gap=0) and at z = -0.1*cell (gap=-0.1c)
            for gap_label, gap in [("gap=0", 0.0), ("gap=-0.1c", rest)]:
                p = cut_sphere((10.0, 10.0, at + gap), r_se, [((0, 0, -1), at)], n)
                got = A.read(p, np.zeros(n, int), [False], fibonacci_sphere(n), [r_se], sides, cell, floor_um=0.0, lid_um=10.0)
                a_got = got["grains"][0]["touches_floor_um2"]
                a_flat = math.pi * (r_se ** 2 - at ** 2)
                a_rim = exact_cap_disc_area(r_se, at, gap, A.TOUCH * cell, flat_other=True)
                print(f"    flat={flat_frac*100:4.0f}%R (d={diam_cells:4.1f}c) {gap_label:9s}: got={a_got:.5f}, flat_exact={a_flat:.5f} ({(a_got/a_flat-1)*100:+6.2f}%), rim_exact={a_rim:.5f} ({(a_got/a_rim-1)*100:+6.2f}%)")

    # (ii) Two flattened SE spheres pressed together across contact diameters 1.5c to 7c (engine spacing 0.7c)
    print("\n[A1-2] Two flattened SE spheres (R=0.5 um, 8c, engine spacing=0.7c, gap=-0.1c):")
    for cells in (6, 8, 12):
        c_um = 1.0 / cells
        n = engine_npts(r_se, c_um, 0.7)
        print(f"  -- grid {cells}c (n_pts={n}) --")
        for flat_frac in (0.03, 0.05, 0.10, 0.15, 0.20, 0.30):
            at = r_se * (1.0 - flat_frac)
            diam_cells = 2.0 * math.sqrt(r_se ** 2 - at ** 2) / c_um
            g_um = -0.1 * c_um
            p1 = cut_sphere((10.0, 10.0, 5.0 - at - g_um / 2), r_se, [((0, 0, 1), at)], n)
            p2 = cut_sphere((10.0, 10.0, 5.0 + at + g_um / 2), r_se, [((0, 0, -1), at)], n)
            pts = np.vstack([p1, p2])
            body = np.repeat([0, 1], n)
            made = np.vstack([fibonacci_sphere(n), fibonacci_sphere(n)])
            got = A.read(pts, body, [False, False], made, [r_se, r_se], sides, c_um)
            a_got = got["area_um2"]["SE-SE"]
            a_flat = math.pi * (r_se ** 2 - at ** 2)
            a_rim = exact_cap_disc_area(r_se, at, g_um, A.TOUCH * c_um, flat_other=False)
            print(f"    flat={flat_frac*100:4.0f}%R (d={diam_cells:4.1f}c): got={a_got:.5f}, flat={a_flat:.5f} ({(a_got/a_flat-1)*100:+6.2f}%), rim={a_rim:.5f} ({(a_got/a_rim-1)*100:+6.2f}%)")

    # (iii) Very shallow contacts (diameter 0.8c - 3.5c) at 0 gap and -0.1c gap
    print("\n[A1-3] Very shallow contacts (two SE spheres, 8c, gap=0 vs gap=-0.1c, touch=0 vs 0.05):")
    n = engine_npts(r_se, cell, 0.7)
    for flat_frac in (0.01, 0.02, 0.04, 0.06, 0.08):
        at = r_se * (1.0 - flat_frac)
        diam_c = 2.0 * math.sqrt(r_se ** 2 - at ** 2) / cell
        a_flat = math.pi * (r_se ** 2 - at ** 2)
        for g_c in (0.0, -0.1):
            g_um = g_c * cell
            p1 = cut_sphere((10.0, 10.0, 5.0 - at - g_um / 2), r_se, [((0, 0, 1), at)], n)
            p2 = cut_sphere((10.0, 10.0, 5.0 + at + g_um / 2), r_se, [((0, 0, -1), at)], n)
            got = A.read(np.vstack([p1, p2]), np.repeat([0, 1], n), [False, False],
                         np.vstack([fibonacci_sphere(n), fibonacci_sphere(n)]), [r_se, r_se], sides, cell)
            a_got = got["area_um2"]["SE-SE"]
            print(f"    flat={flat_frac*100:3.0f}%R (d={diam_c:4.2f}c) gap={g_c:+.1f}c: contacts={got['contacts']['SE-SE']}, got={a_got:.5f}, flat={a_flat:.5f} (ratio={a_got/a_flat:.3f})")

    # (iv) 3-grain corner (triple junction!): AM grain touching SE grain AND AM/floor right next to each other!
    print("\n[A1-4] 3-grain corner / triple junction (whole-triangle single-partner assignment test):")
    # Construct 3 flattened spheres meeting at a shared 120-deg triple junction line (triangular cluster)
    # Also construct AM grain touching BOTH another AM grain (bottom) and an SE grain (side) sharing a corner edge,
    # with unequal penetration depths so one partner steals triangles from the other!
    for spacing in (0.7, 0.35):
        n_se = engine_npts(r_se, cell, spacing)
        # Equilateral triangle of 3 SE spheres, each flattened on two faces at 60 deg to meet in a triple junction
        d_cc = 0.72  # < 2 * 0.5 = 1.0 -> heavy overlap/flattening so the two contact flats meet at a sharp triple-junction edge!
        c0 = np.array([10.0, 10.0, 5.0])
        c1 = c0 + np.array([d_cc, 0.0, 0.0])
        c2 = c0 + np.array([0.5 * d_cc, math.sqrt(3) / 2 * d_cc, 0.0])
        centres = [c0, c1, c2]
        # Half-plane cuts between each pair with asymmetric gap: pair (0,1) pressed deeper (-0.15c) than pair (0,2) (-0.02c)
        for asym_label, g01, g02, g12 in [("symmetric (-0.1c all)", -0.1*cell, -0.1*cell, -0.1*cell),
                                          ("asymmetric (0-1:-0.2c, 0-2:+0.02c)", -0.2*cell, 0.02*cell, -0.1*cell)]:
            # Exact cut planes from each centre toward neighbours
            shapes = []
            for idx in range(3):
                cuts = []
                for jdx in range(3):
                    if idx == jdx:
                        continue
                    v = centres[jdx] - centres[idx]
                    dist = np.linalg.norm(v)
                    u = v / dist
                    g_pair = {(0,1): g01, (1,0): g01, (0,2): g02, (2,0): g02, (1,2): g12, (2,1): g12}[(idx, jdx)]
                    cuts.append((u, 0.5 * (dist - g_pair)))
                shapes.append(cut_sphere(centres[idx], r_se, cuts, n_se))
            # Check exact flat polygon area of each contact face (circle of radius sqrt(r^2 - at^2) clipped by the other cut plane!)
            # Analytic Monte Carlo area of each flat face on grain 0:
            rng = np.random.default_rng(42)
            # For face (0,1): plane x = 0.5*(d_cc - g01); clipped by plane u02.(p-c0) <= 0.5*(d_cc - g02)
            def exact_clipped_disc(at_self, at_other, cos_ang=0.5, sin_ang=math.sqrt(3)/2):
                # On plane x' = at_self, coordinates (y', z') with y'^2 + z'^2 <= r^2 - at_self^2
                # Constraint: at_self*cos_ang + y'*sin_ang <= at_other => y' <= (at_other - at_self*cos_ang)/sin_ang
                rad = math.sqrt(max(0.0, r_se**2 - at_self**2))
                ymax = (at_other - at_self * cos_ang) / sin_ang
                if ymax >= rad:
                    return math.pi * rad**2
                if ymax <= -rad:
                    return 0.0
                # Integral of 2*sqrt(rad^2 - y^2) from -rad to ymax
                th = math.asin(ymax / rad)
                return rad**2 * (0.5 * math.pi + th + (ymax / rad) * math.sqrt(1 - (ymax / rad)**2))
            at01 = 0.5 * (d_cc - g01)
            at02 = 0.5 * (d_cc - g02)
            at12 = 0.5 * (d_cc - g12)
            ex01 = exact_clipped_disc(at01, at02)
            ex02 = exact_clipped_disc(at02, at01)
            ex12 = exact_clipped_disc(at12, at01)

            pts = np.vstack(shapes)
            body = np.repeat([0, 1, 2], n_se)
            made = np.vstack([fibonacci_sphere(n_se)] * 3)
            got = A.read(pts, body, [True, False, False], made, [r_se]*3, sides, cell)
            pair_map = {(p["a"], p["b"]): p for p in got["pairs"]}
            a01 = pair_map.get((0, 1), {}).get("area_um2", 0.0)
            a02 = pair_map.get((0, 2), {}).get("area_um2", 0.0)
            a12 = pair_map.get((1, 2), {}).get("area_um2", 0.0)
            # Check triangle partner-stealing count on grain 0
            who = got["points"]["partner"]
            corner = got["points"]["corner"]
            tri0 = corner[corner[:, 0] < n_se]
            partners0 = who[tri0]
            mixed_tri = int(np.sum((partners0.min(1) != partners0.max(1)) & (partners0.min(1) >= 0)))
            print(f"  sp={spacing} {asym_label:34s}: A01={a01:.4f} (ex={ex01:.4f}, {(a01/ex01-1)*100:+5.1f}%), A02={a02:.4f} (ex={ex02:.4f}, {(a02/ex02-1)*100:+5.1f}%), A12={a12:.4f} (ex={ex12:.4f}, {(a12/ex12-1)*100:+5.1f}%), mixed_tri_g0={mixed_tri}")

    # (v) Touch threshold sweep on the two REAL beds (0.03 .. 0.10 cells)
    print("\n[A1-5] Touch threshold sweep (0.00, 0.03, 0.04, 0.05, 0.07, 0.10 cells) on BOTH real small beds:")
    bed_dir = REPO / "docs" / "data" / "suyoung_3d_transport_20261231"
    for fname in ("bed_held_300MPa.npz", "bed_opened_50MPa_nothing_tied.npz"):
        with np.load(bed_dir / fname, allow_pickle=False) as z:
            given = dict(points_um=z["points_um"], body=z["body"], is_am=z["is_am"], radius_um=z["radius_um"],
                         sides_um=tuple(float(q) for q in z["sides_um"]), cell_um=float(z["cell_um"]),
                         floor_um=0.0, lid_um=float(z["lid_um"]))
        given["made"] = np.vstack([A.directions(k) for k in np.bincount(given["body"])])
        print(f"  --- {fname} (lid={given['lid_um']:.4f} um, cell={given['cell_um']:.5f} um) ---")
        base = A.read(**given, touch=0.05)
        for t in (0.0, 0.03, 0.04, 0.05, 0.07, 0.10):
            r = A.read(**given, touch=t)
            dcov = (r["coverage"] / base["coverage"] - 1.0) * 100.0
            dse = (r["area_um2"]["SE-SE"] / base["area_um2"]["SE-SE"] - 1.0) * 100.0
            damse = (r["area_um2"]["AM-SE"] / base["area_um2"]["AM-SE"] - 1.0) * 100.0
            print(f"    touch={t:4.2f}c ({t*given['cell_um']*1000:5.1f} nm): cov={100*r['coverage']:6.3f}% ({dcov:+6.2f}%), AM-SE={r['area_um2']['AM-SE']:6.3f} ({damse:+6.2f}%), SE-SE={r['area_um2']['SE-SE']:6.3f} ({dse:+6.2f}%), AM-AM={r['area_um2']['AM-AM']:5.3f}, n_SESE={r['contacts']['SE-SE']}")


def run_a2_brought_back():
    print("\n" + "=" * 72)
    print("A2. brought_back (STRAY = 1.5 cells) ADVERSARIAL COUNTEREXAMPLES")
    print("=" * 72)
    cell = 0.125  # 8 cells/um
    sides = (20.0, 20.0)
    r_se = 0.5

    # (i) Check max neighbour-median deviation on BOTH real small beds!
    print("\n[A2-1] Actual neighbour-median deviations on the two real small beds:")
    bed_dir = REPO / "docs" / "data" / "suyoung_3d_transport_20261231"
    for fname in ("bed_held_300MPa.npz", "bed_opened_50MPa_nothing_tied.npz"):
        with np.load(bed_dir / fname, allow_pickle=False) as z:
            pts, body, cell_um = z["points_um"], z["body"], float(z["cell_um"])
            sides_um = tuple(float(q) for q in z["sides_um"])
        made = np.vstack([A.directions(k) for k in np.bincount(body)])
        first = np.append(np.flatnonzero(np.diff(body, prepend=-1)), len(body))
        devs = []
        for a, b in zip(first[:-1], first[1:]):
            m = A.Mesh(made[a:b])
            place, _ = A.in_one_piece(pts[a:b], sides_um)
            dev = np.linalg.norm(place - A.median_around(place, m.ring), axis=1) / cell_um
            devs.append(dev)
        all_dev = np.concatenate(devs)
        over = all_dev[all_dev > A.STRAY]
        print(f"  {fname}: n_pts={len(all_dev)}, p99={np.percentile(all_dev, 99):.3f}c, p99.9={np.percentile(all_dev, 99.9):.3f}c, max={all_dev.max():.3f}c, >1.5c count={len(over)} (values: {np.sort(over)[-10:].round(2) if len(over) else []})")

    # (ii) Legitimate severely deformed grain (e.g. extruded neck / sharp wedge / large plastic stretch)
    print("\n[A2-2] Counterexample 1: Legitimate extruded / sharply deformed SE grain triggers brought_back!")
    for cells in (8, 12, 14):
        c_um = 1.0 / cells
        n = engine_npts(r_se, c_um, 0.7)
        u = fibonacci_sphere(n)
        # Smooth, volume-preserving-ish plastic extrusion into a pore throat (e.g. z-stretch near a pole)
        # Take a sharp Gaussian bump / finger extruded into a pore of radius ~0.25 um, length 0.35 um
        # Note: in MPM plastic flow into a sharp pore corner between 3 AM spheres, a surface point on a stretched tip
        # has large local principal stretch lambda_1 ~ 3-4!
        for stretch_tip in (0.20, 0.30, 0.40, 0.50):
            # Smooth C^inf bulge along +z: r(theta) = R * (1 + s * exp(-((1 - cos(theta))/0.06)^2)) with equatorial shrink to keep volume ~ 1
            t = np.exp(-((1.0 - u[:, 2]) / 0.08) ** 2)
            p = r_se * u.copy()
            p[:, 2] += stretch_tip * t
            # Rescale x, y slightly so volume stays ~ 1.0 of ball
            mesh = A.Mesh(u)
            vol0 = A.Skin(p, p.mean(0), mesh).volume / (4 / 3 * math.pi * r_se ** 3)
            p = p / (vol0 ** (1 / 3))
            p_abs = p + np.array([10.0, 10.0, 5.0])
            back, gone = A.brought_back(p_abs, mesh.ring, A.STRAY * c_um)
            max_dev = np.linalg.norm(p_abs - A.median_around(p_abs, mesh.ring), axis=1).max() / c_um
            if gone.any() or stretch_tip == 0.40:
                print(f"  grid={cells:2d}c (cell={c_um:.4f} um), bulge={stretch_tip:.2f} um: max_dev={max_dev:.2f}c, moved={int(gone.sum())} pts (legitimate smooth surface!)")

    # (iii) Counterexample 2: A brought_back point ERASES a real contact (tip pulled back out of contact!)
    print("\n[A2-3] Counterexample 2: brought_back ERASES a real contact on an extruded tip touching a neighbour!")
    c_um = 1.0 / 12  # 12 cells/um (Stage 4 grid)
    n = engine_npts(r_se, c_um, 0.7)
    u = fibonacci_sphere(n)
    # Grain 0 has a legitimate smooth narrow protrusion along +z that reaches z = 5.0 + 0.85 um, touching grain 1!
    t = np.exp(-((1.0 - u[:, 2]) / 0.05) ** 2)
    p0 = r_se * u.copy()
    p0[:, 2] += 0.35 * t
    mesh = A.Mesh(u)
    vol0 = A.Skin(p0, p0.mean(0), mesh).volume / (4 / 3 * math.pi * r_se ** 3)
    p0 = p0 / (vol0 ** (1 / 3)) + np.array([10.0, 10.0, 5.0])
    top_z = p0[:, 2].max()
    # Grain 1 sits right on top of the protrusion (0.1c overlap)
    p1 = r_se * u + np.array([10.0, 10.0, top_z + r_se - 0.1 * c_um])
    pts = np.vstack([p0, p1])
    body = np.repeat([0, 1], n)
    made = np.vstack([u, u])
    # With STRAY = 1.5 (current tool) vs STRAY = 1e9 (no brought_back, ground truth of these exact points)
    got_with = A.read(pts, body, [False, False], made, [r_se, r_se], sides, c_um)
    was_stray = A.STRAY
    try:
        A.STRAY = 1e9
        got_true = A.read(pts, body, [False, False], made, [r_se, r_se], sides, c_um)
    finally:
        A.STRAY = was_stray
    print(f"  Protrusion contact (12c): WITHOUT brought_back -> contacts={got_true['contacts']['SE-SE']}, area={got_true['area_um2']['SE-SE']:.5f} um2")
    print(f"                            WITH    brought_back -> left_behind={got_with['left_behind']}, contacts={got_with['contacts']['SE-SE']}, area={got_with['area_um2']['SE-SE']:.5f} um2")

    # (iv) Counterexample 3: A brought_back point CREATES a FAKE contact (e.g. a stray point on a concave/dented surface pulled onto a chord that penetrates another grain!)
    print("\n[A2-4] Counterexample 3: brought_back CREATES a FAKE contact (stray point on a concave dent pulled across chord into neighbour)!")
    # Grain 0 has a legitimate concave indentation of depth 0.25 um (wrapped around a small neighbour or pore),
    # and ONE point inside the dent is left behind (e.g. moved far away).
    # When brought_back averages its ring neighbours, OR when a patch of points on a curved cap strays and is replaced by flat chord average,
    # Wait: even simpler! Grain 0 has a real concave pocket around grain 1 (gap = 0.04 um = 0.48c > 0.05c, NO contact!).
    # One point at the bottom of the pocket is left behind (or a few adjacent points). Averaging its ring pulls the vertex
    # OUTWARD across the concave pocket straight INTO grain 1 -> creates a FAKE contact!
    n = engine_npts(r_se, c_um, 0.7)
    u = fibonacci_sphere(n)
    # Create a smooth concave dimple on +z pole of grain 0: push points near +z INWARD toward centre
    dimple = np.exp(-((1.0 - u[:, 2]) / 0.15) ** 2)
    p0 = r_se * u.copy()
    p0[:, 2] -= 0.22 * dimple
    p0 = p0 + np.array([10.0, 10.0, 5.0])
    # Place grain 1 hovering INSIDE the dimple with a clear gap of 0.03 um = 0.36c (strictly NO contact!)
    z_bot_dimple = p0[u[:, 2].argmax(), 2]
    # Find minimum distance from dimple to a sphere centred at (10, 10, z1) of radius r_se
    # Use a smaller sphere r_small = 0.20 um nested inside the dimple without touching!
    # Wait: to keep radius_um realistic, use r_am = 1.5 um with dimple wrapping r_se = 0.5 um!
    r_big = 1.5
    n_big = engine_npts(r_big, c_um, 0.7)
    u_big = fibonacci_sphere(n_big)
    # Make a spherical cap indentation on top of r_big so grain 1 (r_se=0.5) sits inside with gap = 0.04 um (0.48c)
    c_big = np.array([10.0, 10.0, 5.0])
    c_small = np.array([10.0, 10.0, 5.0 + r_big + 0.15])  # overlaps unindented sphere by 0.35 um
    p_big = c_big + r_big * u_big
    vec = p_big - c_small
    dist = np.linalg.norm(vec, axis=1)
    # Push all points of p_big within r_se + 0.035 um of c_small radially away from c_small to r_se + 0.035 um!
    gap_clear = 0.035  # 0.42 cells at 12c -> strictly NO contact!
    too_close = dist < (r_se + gap_clear)
    p_big[too_close] = c_small + (r_se + gap_clear) * (vec[too_close] / dist[too_close, None])
    p_small = c_small + r_se * u
    # Clean reading (zero stray points):
    pts_clean = np.vstack([p_big, p_small])
    body_cs = np.concatenate([np.zeros(n_big, int), np.ones(n, int)])
    made_cs = np.vstack([u_big, u])
    got_clean = A.read(pts_clean, body_cs, [True, False], made_cs, [r_big, r_se], sides, c_um)
    # Now leave behind a cluster of 15 points at the bottom of the concave pocket (just like MPM losing a patch of surface markers!)
    pts_stray = pts_clean.copy()
    pocket_idx = np.argsort(dist)[:15]
    pts_stray[pocket_idx] = np.array([10.0, 10.0, 12.0])  # left behind above the lid!
    got_stray = A.read(pts_stray, body_cs, [True, False], made_cs, [r_big, r_se], sides, c_um)
    print(f"  Concave pocket (true gap=0.42c, NO contact): clean -> left_behind={got_clean['left_behind']}, AM-SE contacts={got_clean['contacts']['AM-SE']}, area={got_clean['area_um2']['AM-SE']:.5f}, cov={100*got_clean['coverage']:.3f}%")
    print(f"  After 15 pocket points stray & brought_back: stray -> left_behind={got_stray['left_behind']}, AM-SE contacts={got_stray['contacts']['AM-SE']}, area={got_stray['area_um2']['AM-SE']:.5f}, cov={100*got_stray['coverage']:.3f}% (FAKE CONTACT CREATED!)")

    # (v) Counterexample 4: Iterative cascading failure / ValueError NOT_READ or second-pass drift in stage4_areas
    # Check what happens when surfaces() is called TWICE (as in suyoung_3d_stage4_areas.py L69 + A.read() L231!)
    print("\n[A2-5] Double-call check (suyoung_3d_stage4_areas.py calls A.surfaces() AND THEN A.read() calls A.surfaces() again!):")
    skins1, lb1 = A.surfaces(pts_stray, body_cs, made_cs, sides, c_um)
    pts_after1 = np.vstack([q.place for q in skins1])
    skins2, lb2 = A.surfaces(pts_after1, body_cs, made_cs, sides, c_um)
    print(f"  1st A.surfaces() left_behind={lb1}, 2nd A.surfaces() on repaired points left_behind={lb2}")


if __name__ == "__main__":
    run_a1_known_shapes()
    run_a2_brought_back()
