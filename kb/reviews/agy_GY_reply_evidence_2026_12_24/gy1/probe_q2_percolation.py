#!/usr/bin/env python3
"""Q2 numerical probe: exact periodic cycle-homology rank (E_perc_1D vs E_perc_2D)
vs naive per-axis wrapping and max(E_a1, E_a2) on anisotropic (110) / interface networks.
Pure Python stdlib.
"""
import math
from collections import deque

KB_EV = 8.617333262e-5
T_298 = 298.15


def vec_rank_2d(vecs):
    """Exact rank of a list of integer 2D winding vectors in Z^2."""
    nonzero = [v for v in vecs if v != (0, 0)]
    if not nonzero:
        return 0, None
    v0 = nonzero[0]
    g = math.gcd(abs(v0[0]), abs(v0[1]))
    prim = (v0[0] // g, v0[1] // g)
    if prim[0] < 0 or (prim[0] == 0 and prim[1] < 0):
        prim = (-prim[0], -prim[1])
    for v in nonzero[1:]:
        det = v0[0] * v[1] - v0[1] * v[0]
        if det != 0:
            return 2, None
    return 1, prim


def homology_percolation_2d(n_nodes, edges):
    """Exact basis-invariant periodic percolation thresholds on a 2D periodic graph.
    edges: list of (u, v, (wx, wy), saddle_eV).
    Returns (E_perc_1D, dir_1D, E_perc_2D).
    """
    unique_energies = sorted(set(e[3] for e in edges))
    e_1d, dir_1d, e_2d = None, None, None

    for thr in unique_energies:
        adj = [[] for _ in range(n_nodes)]
        for idx, (u, v, w, ea) in enumerate(edges):
            if ea <= thr + 1e-12:
                adj[u].append((v, w, idx))
                adj[v].append((u, (-w[0], -w[1]), idx))

        visited = [False] * n_nodes
        max_rank = 0
        best_dir = None
        for start in range(n_nodes):
            if visited[start]:
                continue
            pot = {start: (0, 0)}
            visited[start] = True
            q = deque([start])
            comp_nodes = [start]
            while q:
                u = q.popleft()
                pu = pot[u]
                for v, w, _ in adj[u]:
                    if not visited[v]:
                        visited[v] = True
                        pot[v] = (pu[0] + w[0], pu[1] + w[1])
                        q.append(v)
                        comp_nodes.append(v)
            cycles = []
            for u in comp_nodes:
                pu = pot[u]
                for v, w, _ in adj[u]:
                    pv = pot[v]
                    c = (pu[0] + w[0] - pv[0], pu[1] + w[1] - pv[1])
                    if c != (0, 0):
                        cycles.append(c)
            rk, prim = vec_rank_2d(cycles)
            if rk > max_rank:
                max_rank = rk
                best_dir = prim
        if max_rank >= 1 and e_1d is None:
            e_1d = thr
            dir_1d = best_dir
        if max_rank >= 2 and e_2d is None:
            e_2d = thr
            break
    return e_1d, dir_1d, e_2d


def naive_axis_percolation_2d(n_nodes, edges):
    """Naive per-axis check: lowest E with |cx|>0 and lowest E with |cy|>0.
    BUG: treats a single 1D diagonal channel (1,1) as BOTH axis-1 and axis-2 percolating!
    """
    unique_energies = sorted(set(e[3] for e in edges))
    e_x, e_y = None, None
    for thr in unique_energies:
        adj = [[] for _ in range(n_nodes)]
        for u, v, w, ea in edges:
            if ea <= thr + 1e-12:
                adj[u].append((v, w))
                adj[v].append((u, (-w[0], -w[1])))
        visited = [False] * n_nodes
        has_x, has_y = False, False
        for start in range(n_nodes):
            if visited[start]:
                continue
            pot = {start: (0, 0)}
            visited[start] = True
            q = deque([start])
            comp = [start]
            while q:
                u = q.popleft()
                for v, w in adj[u]:
                    if not visited[v]:
                        visited[v] = True
                        pot[v] = (pot[u][0] + w[0], pot[u][1] + w[1])
                        q.append(v)
                        comp.append(v)
            for u in comp:
                for v, w in adj[u]:
                    cx = pot[u][0] + w[0] - pot[v][0]
                    cy = pot[u][1] + w[1] - pot[v][1]
                    if cx != 0:
                        has_x = True
                    if cy != 0:
                        has_y = True
        if has_x and e_x is None:
            e_x = thr
        if has_y and e_y is None:
            e_y = thr
    return e_x, e_y, (max(e_x, e_y) if (e_x is not None and e_y is not None) else None)


def transform_edges(edges, T):
    """Apply unimodular basis transform T in GL(2,Z) to winding vectors: w_new = T @ w."""
    (t00, t01), (t10, t11) = T
    return [(u, v, (t00 * wx + t01 * wy, t10 * wx + t11 * wy), ea) for u, v, (wx, wy), ea in edges]


def main():
    print("=== Q2 PROBE: 1D vs 2D PERCOLATION & HOMOLOGY BASIS INVARIANCE ===\n")

    # Case A: Anisotropic (110) / striped LiAg(110) or LiC6|Li3Ag(110) channel
    edges_A = [
        (0, 1, (0, 0), 0.12),
        (1, 0, (1, 0), 0.12),
        (0, 0, (0, 1), 0.35),
        (1, 1, (0, 1), 0.35),
    ]
    e1, d1, e2 = homology_percolation_2d(2, edges_A)
    ex, ey, emax = naive_axis_percolation_2d(2, edges_A)
    e_lic6 = 0.285
    rate_ratio = math.exp((e2 - e1) / (KB_EV * T_298))
    print("[Case A] Anisotropic (110) / interface trough (0.12 eV along a1, 0.35 eV across a2)")
    print(f"  Homology exact: E_perc_1D = {e1:.3f} eV (dir {d1}), E_perc_2D = {e2:.3f} eV")
    print(f"  Card 2D max rule reports: {e2:.3f} eV (hides 0.12 eV 1D channel by +{e2 - e1:.3f} eV, {rate_ratio:.0f}x slower @ 298 K)")
    print(f"  Vs LiC6(0001) = {e_lic6:.3f} eV: 1D => alloy/gap FASTER by {e_lic6 - e1:+.3f} eV; 2D max => SLOWER by {e_lic6 - e2:+.3f} eV (ORDER FLIP!)")

    # Case B: Diagonal <111> 1D channel on rectangular (110) cell
    edges_B = [
        (0, 1, (0, 0), 0.10),
        (1, 0, (1, 1), 0.10),
        (1, 0, (1, 0), 0.34),
    ]
    e1b, d1b, e2b = homology_percolation_2d(2, edges_B)
    exb, eyb, emaxb = naive_axis_percolation_2d(2, edges_B)
    print("\n[Case B] Diagonal <111> 1D channel on rectangular (110) cell: winding (1,1) at 0.10 eV, cross-hop at 0.34 eV")
    print(f"  Homology exact  : E_perc_1D = {e1b:.3f} eV (dir {d1b}, rank=1), E_perc_2D = {e2b:.3f} eV (rank=2)")
    print(f"  Naive axis check: E_a1 = {exb:.3f} eV, E_a2 = {eyb:.3f} eV => FALSELY claims 2D max = {emaxb:.3f} eV (error {emaxb - e2b:+.3f} eV!)")

    # Case C: Unimodular basis shear T = [[1, 0], [1, 1]] (det = 1) on Case A
    T = ((1, 0), (1, 1))
    edges_A_sheared = transform_edges(edges_A, T)
    e1s, d1s, e2s = homology_percolation_2d(2, edges_A_sheared)
    exs, eys, emaxs = naive_axis_percolation_2d(2, edges_A_sheared)
    print("\n[Case C] Same lattice as Case A under unimodular cell shear T=[[1,0],[1,1]] (det=1)")
    print(f"  Homology exact  : E_perc_1D = {e1s:.3f} eV (dir {d1s}), E_perc_2D = {e2s:.3f} eV [STRICTLY INVARIANT]")
    print(f"  Naive axis check: E_a1 = {exs:.3f} eV, E_a2 = {eys:.3f} eV => naive 2D max jumps {emax:.3f} -> {emaxs:.3f} eV [BASIS-DEPENDENT BUG!]")

    # Case D: Multi-cell zig-zag glide 1D path (winding (2, 0))
    edges_D = [
        (0, 1, (1, 0), 0.14),
        (1, 0, (1, 0), 0.14),
        (0, 0, (0, 1), 0.29),
    ]
    e1d, d1d, e2d = homology_percolation_2d(2, edges_D)
    print("\n[Case D] 2-cell zig-zag glide channel (winding (2,0) at 0.14 eV, transverse (0,1) at 0.29 eV)")
    print(f"  Homology exact  : E_perc_1D = {e1d:.3f} eV (dir {d1d}), E_perc_2D = {e2d:.3f} eV")


if __name__ == "__main__":
    main()
