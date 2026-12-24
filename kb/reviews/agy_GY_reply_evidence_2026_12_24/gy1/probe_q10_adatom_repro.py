#!/usr/bin/env python3
"""Q10 reproduction probe for P0 defects in tools/neb_diffusion/adatom_diffusion.py.
Faithfully reproduces the exact algorithms at:
  - lines 67-78   (pbc_xy_dist: 2D only, ignores z)
  - lines 148-200 (stage_sites: relaxes slab+adatom, then DISCARDS relaxed substrate when writing site_*.xyz!)
  - lines 205-211 (hop_pairs: a<b loop yields 0 hops on 1-site unit cell; no periodic image vector)
  - lines 245-290 (stage_neb: fixed corrupted endpoints vs relaxed interior -> artificial valley & wrong barrier!)
  - line 355      (stage_drag: non-MIC linear interpolation across cell boundary!)
Pure stdlib Python (zero MLIP/DFT).
"""
import math


def pbc_xy_dist_exact(p, q, Lx, Ly):
    dx = p[0] - q[0]
    dy = p[1] - q[1]
    dx -= Lx * round(dx / Lx)
    dy -= Ly * round(dy / Ly)
    return math.hypot(dx, dy)


A_LAT = 2.5
LX, LY = 5.0, 5.0
V0 = 0.25
K_SUB = 4.0
G_MIN = 1.10
G_TS = 0.60


def g_of_x(x):
    c = 0.5 * (1.0 + math.cos(2.0 * math.pi * x / A_LAT))
    return G_TS + (G_MIN - G_TS) * c


def energy(x, u):
    v_ads = 0.5 * V0 * (1.0 - math.cos(2.0 * math.pi * x / A_LAT))
    return v_ads + 0.5 * K_SUB * u * u - g_of_x(x) * u


def u_relaxed(x):
    return g_of_x(x) / K_SUB


def main():
    print("=== Q10 REPRODUCTION OF P0 DEFECTS IN adatom_diffusion.py ===\n")

    x_a, x_b = 0.0, A_LAT
    u_a_true = u_relaxed(x_a)
    e_a_true = energy(x_a, u_a_true)
    e_ts_true = energy(0.5 * A_LAT, u_relaxed(0.5 * A_LAT))
    true_barrier = e_ts_true - e_a_true

    u_a_buggy = 0.0
    e_a_buggy = energy(x_a, u_a_buggy)

    n_img = 7
    xs = [x_a + (x_b - x_a) * i / (n_img - 1) for i in range(n_img)]
    es_true_neb = [energy(x, u_relaxed(x)) for x in xs]
    es_buggy_neb = [e_a_buggy] + [energy(x, u_relaxed(x)) for x in xs[1:-1]] + [e_a_buggy]

    rel_true = [e - es_true_neb[0] for e in es_true_neb]
    rel_buggy = [e - es_buggy_neb[0] for e in es_buggy_neb]
    barr_true = max(rel_true) - rel_true[0]
    barr_buggy = max(rel_buggy) - rel_buggy[0]
    interior_min_buggy = min(rel_buggy[1:-1])
    valley_buggy = interior_min_buggy < min(rel_buggy[0], rel_buggy[-1]) - 0.01

    print("[REPRO BUG 1 - P0] adatom_diffusion.py:196-200 discards relaxed substrate in site_*.xyz:")
    print(f"  True relaxed site energy (saved in sites.json) : {e_a_true:+.4f} eV (u* = {u_a_true:.3f} A)")
    print(f"  Written site_0.xyz energy (bare slab u=0!)     : {e_a_buggy:+.4f} eV (MISMATCH = {e_a_buggy - e_a_true:+.4f} eV!)")
    print(f"  True NEB rel profile (7 img) : {[round(v, 4) for v in rel_true]} -> barrier = {barr_true:.4f} eV")
    print(f"  Buggy NEB rel profile (7 img): {[round(v, 4) for v in rel_buggy]} -> barrier = {barr_buggy:.4f} eV (ERROR = {barr_buggy - barr_true:+.4f} eV!)")
    print(f"  Buggy NEB interior_min = {interior_min_buggy:+.4f} eV => FALSE VALLEY FLAG = {valley_buggy}!\n")

    site_surface = [1.25, 1.25, 14.5]
    site_subsurf = [1.30, 1.20, 11.8]
    d_xy = pbc_xy_dist_exact(site_surface, site_subsurf, LX, LY)
    d_3d = math.sqrt(d_xy**2 + (site_surface[2] - site_subsurf[2])**2)
    tol = 0.6
    print("[REPRO BUG 2 - P0] adatom_diffusion.py:67-78,167 clusters by 2D xy distance ONLY:")
    print("  Site 1 (surface/top-wall z=14.5 A) vs Site 2 (subsurface/bottom-wall z=11.8 A):")
    print(f"  pbc_xy_dist = {d_xy:.3f} A < cluster_tol ({tol} A) => MERGED INTO ONE SITE despite 3D dist = {d_3d:.3f} A (dz = 2.70 A)!\n")

    sites_1 = [{"site_id": 0, "pos": [0.0, 0.0, 14.5], "E_eV": -100.0}]
    hop_pairs = []
    for a in range(len(sites_1)):
        for b in range(a + 1, len(sites_1)):
            hop_pairs.append((a, b))
    print("[REPRO BUG 3 - P0] adatom_diffusion.py:205-211 hop_pairs on 1-unique-site cell:")
    print(f"  len(sites) = {len(sites_1)} => hop_pairs = {hop_pairs} (ZERO candidate hops; cannot represent periodic self-hop 0 -> 0 + a_1!)\n")

    posA = [0.2, 2.5, 14.5]
    posB = [4.8, 2.5, 14.5]
    mic_d = pbc_xy_dist_exact(posA, posB, LX, LY)
    drag_mid = [0.5 * posA[0] + 0.5 * posB[0], 0.5 * posA[1] + 0.5 * posB[1]]
    drag_raw_d = math.hypot(posB[0] - posA[0], posB[1] - posA[1])
    print("[REPRO BUG 4 - P1] adatom_diffusion.py:349,355 stage_drag ignores PBC/MIC:")
    print(f"  posA={posA[:2]}, posB={posB[:2]} in Lx={LX} A cell:")
    print(f"  True MIC distance = {mic_d:.2f} A (midpoint at x=0.0/5.0 A), but stage_drag drags distance = {drag_raw_d:.2f} A through x={drag_mid[0]:.2f} A (wrong side of cell)!")


if __name__ == "__main__":
    main()
