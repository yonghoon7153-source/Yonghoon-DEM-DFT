#!/usr/bin/env python3
"""2D coincidence-lattice matcher (scratch, no DFT) for the W_ad Ag-C|Li prereg.

Method (Zur & McGill 1984 style, metric form):
  * every sublattice of the partner surface lattice P with index nP <= NP (Hermite normal form, rows = new vectors)
    and every sublattice of the Li-side lattice L with index nL <= NL is reduced (Lagrange-Gauss);
  * a pair matches if the Li supercell can be mapped onto the partner supercell by a pure in-plane strain
    (any rotation allowed): right stretch S^2 = U^-T G_V U^-1 with G_V the partner Gram matrix and U the Li basis;
    principal strains = sqrt(eig(S^2)) - 1, area strain = det(V)/det(U) - 1;
  * equivalent reduced bases are covered by trying (v1, v2), (v2, -v1)... i.e. all 4 orientation-preserving
    relabelings of the partner basis (and v2 -> v2 - v1 type for 60/120 deg lattices via reduction tolerance).
The partner lattice is fixed; the Li side carries the strain (card: soft side).
"""
import math
import numpy as np


def hnf2(n):
    out = []
    for a in range(1, n + 1):
        if n % a:
            continue
        d = n // a
        for b in range(d):
            out.append(np.array([[a, 0], [b, d]]))
    return out


def lagrange(v1, v2):
    v1, v2 = np.array(v1, float), np.array(v2, float)
    for _ in range(100):
        if v1 @ v1 > v2 @ v2:
            v1, v2 = v2, v1
        m = round((v1 @ v2) / (v1 @ v1))
        if m == 0:
            break
        v2 = v2 - m * v1
    if v1 @ v2 < 0:
        v2 = -v2
    if v1[0] * v2[1] - v1[1] * v2[0] < 0:
        v1, v2 = v2, v1
        if v1 @ v2 < 0:
            v2 = -v2
    return v1, v2


def reduced_supercells(B, nmax, max_aspect=4.0):
    """B: 2x2, columns = primitive vectors. -> list of (n, H, V(2x2 columns))"""
    out = []
    for n in range(1, nmax + 1):
        seen = set()
        for H in hnf2(n):
            S = H @ B.T                      # rows = supercell vectors
            v1, v2 = lagrange(S[0], S[1])
            key = (round(float(np.linalg.norm(v1)), 3), round(float(np.linalg.norm(v2)), 3), round(float(abs(v1 @ v2)), 2))
            if key in seen:
                continue
            seen.add(key)
            if np.linalg.norm(v2) / np.linalg.norm(v1) > max_aspect:
                continue
            out.append((n, H, np.column_stack([v1, v2])))
    return out


def relabelings(V):
    v1, v2 = V[:, 0], V[:, 1]
    cands = [(v1, v2), (v2, -v1), (-v1, -v2), (-v2, v1), (v1, v2 - v1), (v1 - v2, v1), (v2, v2 - v1), (v1 + v2, v2), (v1, v1 + v2)]
    out = []
    for a, b in cands:
        if a[0] * b[1] - a[1] * b[0] > 0:
            out.append(np.column_stack([a, b]))
    return out


def stretch(V, U):
    Ui = np.linalg.inv(U)
    G = V.T @ V
    S2 = Ui.T @ G @ Ui
    w = np.linalg.eigvalsh(0.5 * (S2 + S2.T))
    if (w <= 0).any():
        return None
    return np.sqrt(w) - 1.0


def match(P, L, NP=8, NL=60, max_eps=0.030, max_area=0.060, max_aspect=4.0):
    AP, AL = abs(np.linalg.det(P)), abs(np.linalg.det(L))
    sp = reduced_supercells(P, NP, max_aspect)
    sl = reduced_supercells(L, NL, max_aspect)
    res = []
    for nP, HP, V in sp:
        A = abs(np.linalg.det(V))
        best = None
        for nL, HL, U in sl:
            ratio = A / abs(np.linalg.det(U)) - 1.0
            if abs(ratio) > max_area:
                continue
            for Vr in relabelings(V):
                e = stretch(Vr, U)
                if e is None:
                    continue
                m = float(np.max(np.abs(e)))
                if m <= max_eps and (best is None or (m, abs(ratio)) < (best[0], abs(best[1]))):
                    best = (m, ratio, nL, HL, U, Vr, e)
        if best:
            m, ratio, nL, HL, U, Vr, e = best
            res.append({"nP": nP, "HNF_P": HP.tolist(), "V_A": Vr.T.round(4).tolist(), "_U": U, "_Vr": Vr,
                        "len_A": [round(float(np.linalg.norm(Vr[:, 0])), 4), round(float(np.linalg.norm(Vr[:, 1])), 4)],
                        "gamma_deg": round(math.degrees(math.acos(float(Vr[:, 0] @ Vr[:, 1]) / (np.linalg.norm(Vr[:, 0]) * np.linalg.norm(Vr[:, 1])))), 2),
                        "area_A2": round(A, 3), "nLi_per_layer": int(nL), "HNF_Li": HL.tolist(),
                        "eps_principal_pct": [round(100 * float(x), 3) for x in e], "area_strain_pct": round(100 * ratio, 3),
                        "max_eps_pct": round(100 * m, 3)})
    res.sort(key=lambda r: (r["area_A2"], r["max_eps_pct"]))
    return res


def li110(a):
    # bcc (110): x || [001], y || [1-10]; primitive a1 = a[001] = (a, 0), a2 = a/2[1,-1,1] -> (a/2, a/sqrt2)
    return np.array([[a, a / 2.0], [0.0, a / math.sqrt(2)]])


def li100(a):
    return np.array([[a, 0.0], [0.0, a]])


def li111(a):
    s = a * math.sqrt(2)
    return np.array([[s, s / 2.0], [0.0, s * math.sqrt(3) / 2.0]])


def hexl(a):
    return np.array([[a, a / 2.0], [0.0, a * math.sqrt(3) / 2.0]])


def sq(a):
    return np.array([[a, 0.0], [0.0, a]])


def rect(a, b):
    return np.array([[a, 0.0], [0.0, b]])
