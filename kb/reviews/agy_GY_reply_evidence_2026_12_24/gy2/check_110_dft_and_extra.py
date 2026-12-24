#!/usr/bin/env python3
"""Quick supplementary check: (110) small DFT candidates with 2-sheet / wider strain,
and exact Stage 2 DFT single-point / saddle-relaxation accounting."""
import itertools
import json
import math
import sys
from pathlib import Path
import numpy as np

SANDBOX = Path("/tmp/gy_agy_probe_2/sandbox_repo")
sys.path.insert(0, str(SANDBOX / "db/raw/wad_agc_li_prereg_2026_12_01"))
sys.path.insert(0, str(SANDBOX / "db/inputs/agc_li_diffusion_2026_12_23"))
import cells_check as CC
import design as D

GL2 = []
seen = set()
for a, b, c, d in itertools.product(range(-2, 3), repeat=4):
    if abs(a * d - b * c) == 1 and (-a, -b, -c, -d) not in seen:
        seen.add((a, b, c, d))
        GL2.append(np.array([[a, b], [c, d]], float))
GL2_ARR = np.array(GL2)


def mink(v1, v2):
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
    if v1 @ v1 > v2 @ v2:
        v1, v2 = v2, v1
    return v1, v2


def scan_110(name, phase, a, c_li_per_np, max_eps=0.08, max_area=180.0):
    lat, per, dz = CC.plane(phase, a, "110")
    P = CC.hexl(CC.A_LIC6)
    AP, AL = abs(np.linalg.det(P)), abs(np.linalg.det(lat))
    sp, sl = [], []
    for n in range(1, 13):
        if n * AP > max_area + 1e-6:
            continue
        s = set()
        for H in CC.sublattices(n):
            S = H @ P.T
            v1, v2 = mink(S[0], S[1])
            l1, l2 = np.linalg.norm(v1), np.linalg.norm(v2)
            if l2 / l1 > 3.0:
                continue
            k = (round(l1, 4), round(l2, 4), round(v1 @ v2, 4))
            if k not in s:
                s.add(k)
                sp.append((n, np.column_stack([v1, v2]), l2 / l1, n * AP))
    for n in range(1, 25):
        if n * AL > max_area * 1.2:
            continue
        s = set()
        for H in CC.sublattices(n):
            S = H @ lat.T
            v1, v2 = mink(S[0], S[1])
            l1, l2 = np.linalg.norm(v1), np.linalg.norm(v2)
            if l2 / l1 > 3.5:
                continue
            k = (round(l1, 4), round(l2, 4), round(v1 @ v2, 4))
            if k not in s:
                s.add(k)
                U = np.column_stack([v1, v2])
                sl.append((n, U, np.linalg.inv(U), n * AL))
    out = []
    for nP, V, aspP, A_P in sp:
        compat = [x for x in sl if abs(A_P / x[3] - 1.0) <= 0.18]
        if not compat:
            continue
        V_all = np.einsum("ij,kjl->kil", V, GL2_ARR)
        G_all = np.einsum("kji,kjl->kil", V_all, V_all)
        Ui = np.array([x[2] for x in compat])
        S2 = np.einsum("mji,kjl,mln->mkin", Ui, G_all, Ui)
        aa, dd = S2[:, :, 0, 0], S2[:, :, 1, 1]
        bb = 0.5 * (S2[:, :, 0, 1] + S2[:, :, 1, 0])
        tr = aa + dd
        disc = np.sqrt(np.maximum(0.0, (aa - dd) ** 2 + 4 * bb * bb))
        lmin, lmax = 0.5 * (tr - disc), 0.5 * (tr + disc)
        valid = lmin > 0
        e1 = np.sqrt(np.where(valid, lmin, 1.0)) - 1.0
        e2 = np.sqrt(np.where(valid, lmax, 1.0)) - 1.0
        m_all = np.where(valid, np.maximum(np.abs(e1), np.abs(e2)), 999.0)
        mi, ki = np.unravel_index(int(np.argmin(m_all)), m_all.shape)
        if m_all[mi, ki] <= max_eps:
            nL = compat[mi][0]
            # Evaluate BOTH 2-sheet/4-plane and 3-sheet/5-plane memory!
            cands = {}
            for cs, npl in ((2, 4), (3, 5)):
                h_c = (3.7 if c_li_per_np == 2 else 3.53) * (cs - 1)
                vol = A_P * (h_c + 2.5 + (npl - 1) * dz + 15.0)
                c_li_c = nP * (cs - 1 if c_li_per_np == 2 else 1)
                if phase == "Li3Ag":
                    comp = {"C": nP * 6 * cs, "Li": c_li_c + nL * 3 * npl + 1, "Ag": nL * 1 * npl}
                elif phase == "LiAg":
                    comp = {"C": nP * 6 * cs, "Li": c_li_c + nL * 1 * npl + 1, "Ag": nL * 1 * npl}
                else:
                    comp = {"C": nP * 6 * cs, "Li": c_li_c + nL * 1 * npl + 1}
                m = D.mem_GB(comp, vol)
                cands[f"{cs}L_{npl}pl"] = {"atoms": m["nat"], "nelec": m["nelec"], "GB": m["gpu_gabia_GB"]}
            out.append({
                "nP": nP, "nL": nL, "area_A2": round(A_P, 1), "aspect_P": round(aspP, 2),
                "strain_pct": round(100 * float(m_all[mi, ki]), 2),
                "eps_pct": [round(100 * float(e1[mi, ki]), 2), round(100 * float(e2[mi, ki]), 2)],
                **cands,
            })
    out.sort(key=lambda x: (x["strain_pct"], x["area_A2"]))
    return out[:6]


res = {
    "LiC6|Li3Ag(110)_up_to_8pct": scan_110("LiC6|Li3Ag(110)", "Li3Ag", 3.202, 2, max_eps=0.08, max_area=160.0),
    "LiC12|LiAg(110)_up_to_8pct": scan_110("LiC12|LiAg(110)", "LiAg", 3.17, 1, max_eps=0.08, max_area=160.0),
    "LiC6|Li(110)_up_to_8pct": scan_110("LiC6|Li(110)", "Li", 3.43, 2, max_eps=0.08, max_area=160.0),
}
Path("/tmp/gy_agy_probe_2/check_110_dft.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
print(json.dumps(res, indent=2))
