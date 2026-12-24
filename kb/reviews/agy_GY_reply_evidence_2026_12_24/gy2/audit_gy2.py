#!/usr/bin/env python3
"""Independent GY-2 verification suite (read-only audit of commit bd1c70d1c).
Outputs structured JSON and text report to /tmp/gy_agy_probe_2/.
Contains zero private paths, hostnames, or account identifiers.
"""
import copy
import hashlib
import itertools
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path("/tmp/gy_agy_bd1c70d1c")
OUT_DIR = Path("/tmp/gy_agy_probe_2")
SANDBOX = OUT_DIR / "sandbox_repo"


def setup_sandbox():
    """Create a minimal sandbox copy of the audited files + git-extracted raw matcher/design."""
    if SANDBOX.exists():
        shutil.rmtree(SANDBOX)
    (SANDBOX / "db/inputs/agc_li_diffusion_2026_12_23").mkdir(parents=True)
    (SANDBOX / "db/properties").mkdir(parents=True)
    (SANDBOX / "db/raw/wad_agc_li_prereg_2026_12_01").mkdir(parents=True)

    for rel in (
        "db/inputs/agc_li_diffusion_2026_12_23/cells_check.py",
        "db/inputs/agc_li_diffusion_2026_12_23/cells_check.json",
        "db/properties/agc_li_diffusion_estimand_2026_12_23.json",
    ):
        shutil.copy2(REPO / rel, SANDBOX / rel)

    for rel in (
        "db/raw/wad_agc_li_prereg_2026_12_01/match.py",
        "db/raw/wad_agc_li_prereg_2026_12_01/design.py",
    ):
        txt = subprocess.check_output(
            ["git", "-C", str(REPO), "show", f"bd1c70d1c:{rel}"],
            text=True,
        )
        (SANDBOX / rel).write_text(txt, encoding="utf-8")


def run_cells_check(flag, cwd=None):
    p = subprocess.run(
        [sys.executable, str(SANDBOX / "db/inputs/agc_li_diffusion_2026_12_23/cells_check.py"), flag],
        capture_output=True,
        text=True,
        cwd=cwd or str(SANDBOX),
    )
    return {"rc": p.returncode, "stdout": p.stdout.strip(), "stderr": p.stderr.strip()}


def audit_sublattices_and_matcher():
    sys.path.insert(0, str(SANDBOX / "db/raw/wad_agc_li_prereg_2026_12_01"))
    sys.path.insert(0, str(SANDBOX / "db/inputs/agc_li_diffusion_2026_12_23"))
    import match as M
    import cells_check as CC

    # 1. Mathematical proof check of sublattices(n) vs sigma_1(n) and left-GL(2,Z) equivalence
    def sigma1(n):
        return sum(d for d in range(1, n + 1) if n % d == 0)

    def row_hnf(mat):
        """Exact canonical row-HNF [[a,0],[b,d]] with a,d>0, 0<=b<a via Euclidean algorithm (GL(2,Z) left ops)."""
        A = np.array(mat, dtype=int).copy()
        # Make A[0,1] == 0 using Euclidean algorithm on column 1
        while A[0, 1] != 0:
            if A[1, 1] == 0:
                A[[0, 1]] = A[[1, 0]]
                break
            q = A[0, 1] // A[1, 1]
            # Python floor division can stall if signs differ; use abs-reducing step
            if abs(A[0, 1]) >= abs(A[1, 1]):
                q = int(round(A[0, 1] / A[1, 1]))
                if q == 0:
                    q = 1 if (A[0, 1] * A[1, 1] > 0) else -1
                A[0] = A[0] - q * A[1]
            else:
                A[[0, 1]] = A[[1, 0]]
        if A[0, 0] < 0:
            A[0] = -A[0]
        if A[1, 1] < 0:
            A[1] = -A[1]
        a, d = int(A[0, 0]), int(A[1, 1])
        b = int(A[1, 0]) % a
        return (a, b, d)

    hnf_check = {"n_max": 60, "all_match_sigma1": True, "all_unique": True, "old_hnf2_missing_examples": {}}
    for n in range(1, 61):
        subs = CC.sublattices(n)
        canon = [row_hnf(H) for H in subs]
        if len(subs) != sigma1(n) or len(set(canon)) != sigma1(n):
            hnf_check["all_match_sigma1"] = False
            hnf_check["all_unique"] = False
        if n in (2, 3, 4, 5, 6, 7, 8, 9, 12, 16, 20):
            old_subs = M.hnf2(n)
            old_canon = set(row_hnf(H) for H in old_subs)
            hnf_check["old_hnf2_missing_examples"][str(n)] = {
                "sigma1": sigma1(n),
                "old_raw_len": len(old_subs),
                "old_unique_len": len(old_canon),
                "missing": sigma1(n) - len(old_canon),
                "duplicates": len(old_subs) - len(old_canon),
            }

    # Verify against brute-force enumeration of integer matrices in [-6, 6]^4 with |det| = n (n=1..12)
    brute_ok = True
    for n in range(1, 13):
        expected = set(row_hnf(H) for H in CC.sublattices(n))
        found_pos = set()
        found_neg = set()
        for a, b, c, d in itertools.product(range(-5, 6), repeat=4):
            det = a * d - b * c
            if det == n:
                found_pos.add(row_hnf([[a, b], [c, d]]))
            elif det == -n:
                found_neg.add(row_hnf([[a, b], [c, d]]))
        if not (found_pos.issubset(expected) and found_neg.issubset(expected)):
            brute_ok = False
        if n <= 5 and (found_pos != expected or found_neg != expected):
            brute_ok = False
    hnf_check["brute_force_gl2z_verified"] = brute_ok

    # 2. Audit lagrange() aspect-ratio bug in match.py
    lagrange_aspect_bugs = []
    # Re-use ms from lagrange_aspect_bugs? We also collect cells_check contact_uma directly from ms_by_pair
    ms_by_pair = {}
    for name, phase, a, face in [
        ("LiC6|Li3Ag(110)", "Li3Ag", 3.202, "110"),
        ("LiC6|Li3Ag(111)", "Li3Ag", 3.202, "111"),
        ("LiC12|LiAg(110)", "LiAg", 3.17, "110"),
        ("LiC12|LiAg(111)", "LiAg", 3.17, "111"),
        ("LiC6|Li(110)", "Li", 3.43, "110"),
        ("LiC6|Li(111)", "Li", 3.43, "111"),
    ]:
        lat, per, dz = CC.plane(phase, a, face)
        keep, M.hnf2 = M.hnf2, CC.sublattices
        try:
            sp = M.reduced_supercells(CC.hexl(CC.A_LIC6), 20, max_aspect=2.6)
            sl = M.reduced_supercells(lat, 60, max_aspect=2.6)
            bad_p = [
                (n, round(max(np.linalg.norm(V[:, 0]) / np.linalg.norm(V[:, 1]),
                              np.linalg.norm(V[:, 1]) / np.linalg.norm(V[:, 0])), 3))
                for n, H, V in sp
                if max(np.linalg.norm(V[:, 0]) / np.linalg.norm(V[:, 1]),
                       np.linalg.norm(V[:, 1]) / np.linalg.norm(V[:, 0])) > 2.6 + 1e-9
            ]
            bad_l = [
                (n, round(max(np.linalg.norm(V[:, 0]) / np.linalg.norm(V[:, 1]),
                              np.linalg.norm(V[:, 1]) / np.linalg.norm(V[:, 0])), 3))
                for n, H, V in sl
                if max(np.linalg.norm(V[:, 0]) / np.linalg.norm(V[:, 1]),
                       np.linalg.norm(V[:, 1]) / np.linalg.norm(V[:, 0])) > 2.6 + 1e-9
            ]
            ms = M.match(CC.hexl(CC.A_LIC6), lat, NP=20, NL=60, max_eps=0.03, max_area=0.09, max_aspect=2.6)
            ms_by_pair[name] = ms
            bad_matches = []
            for r in ms:
                if r["area_A2"] <= 330.0:
                    l1, l2 = r["len_A"]
                    asp = max(l1 / l2, l2 / l1)
                    if asp > 2.6 + 1e-6:
                        bad_matches.append({"area": r["area_A2"], "strain": r["max_eps_pct"], "len_A": r["len_A"], "aspect": round(asp, 3)})
            lagrange_aspect_bugs.append({
                "pair": name,
                "partner_aspect_leaks": len(bad_p),
                "partner_max_leaked_aspect": max((x[1] for x in bad_p), default=0.0),
                "alloy_aspect_leaks": len(bad_l),
                "alloy_max_leaked_aspect": max((x[1] for x in bad_l), default=0.0),
                "matched_cells_violating_max_aspect_2p6": bad_matches[:5],
                "n_matched_cells_violating_max_aspect": len(bad_matches),
            })
        finally:
            M.hnf2 = keep

    # 3. Exact independent Minkowski/Gauss matcher with FULL GL(2,Z) relabelings (both chiralities, unimodular |entry|<=2)
    def minkowski_reduce(v1, v2):
        """Canonical 2D Lagrange-Gauss reduction: |v1| <= |v2|, 0 <= v1@v2 <= |v1|^2/2.
        Returns (v1, v2, chirality_sign) WITHOUT swapping v1,v2 to preserve |v1| <= |v2|."""
        v1, v2 = np.array(v1, float), np.array(v2, float)
        for _ in range(200):
            if np.dot(v1, v1) > np.dot(v2, v2):
                v1, v2 = v2, v1
            m = round(np.dot(v1, v2) / np.dot(v1, v1))
            if m == 0:
                break
            v2 = v2 - m * v1
        if np.dot(v1, v2) < 0:
            v2 = -v2
        if np.dot(v1, v1) > np.dot(v2, v2):
            v1, v2 = v2, v1
        det = v1[0] * v2[1] - v1[1] * v2[0]
        return v1, v2, (1 if det > 0 else -1)

    # Vectorized exact search using all GL(2,Z) matrices with |entry| <= 2 (mod +/-I since (-V)^T(-V)=V^T V)
    GL2_SMALL = []
    seen_gl2 = set()
    for a, b, c, d in itertools.product(range(-2, 3), repeat=4):
        if abs(a * d - b * c) == 1:
            t = (a, b, c, d)
            nt = (-a, -b, -c, -d)
            if nt not in seen_gl2:
                seen_gl2.add(t)
                GL2_SMALL.append(np.array([[a, b], [c, d]], dtype=float))
    GL2_ARR = np.array(GL2_SMALL)  # (K, 2, 2)
    GL2_DET = np.linalg.det(GL2_ARR)

    def exact_search(P, L, NP, NL, max_eps, max_area_A2, max_aspect=None):
        """Exact coincidence search over ALL sublattices up to NP, NL and ALL GL(2,Z) near-reduced maps."""
        def enum_sub(B, nmax, cap_area=None):
            out = []
            A0 = abs(float(np.linalg.det(B)))
            for n in range(1, nmax + 1):
                if cap_area is not None and n * A0 > cap_area + 1e-6:
                    continue
                seen = set()
                for H in CC.sublattices(n):
                    S = H @ B.T
                    v1, v2, sgn = minkowski_reduce(S[0], S[1])
                    l1, l2 = float(np.linalg.norm(v1)), float(np.linalg.norm(v2))
                    if max_aspect is not None and l2 / l1 > max_aspect + 1e-9:
                        continue
                    key = (round(l1, 5), round(l2, 5), round(float(np.dot(v1, v2)), 5), sgn)
                    if key in seen:
                        continue
                    seen.add(key)
                    V = np.column_stack([v1, v2])
                    out.append((n, H, V, l2 / l1, abs(float(np.linalg.det(V))), sgn))
            return out

        area_tol = (1.0 + max_eps) ** 2 - 1.0 + 0.01
        sp = enum_sub(P, NP, cap_area=max_area_A2)
        sl = enum_sub(L, NL, cap_area=max_area_A2 * (1.0 + area_tol + 0.02))
        sl_pre = [(nL, HL, U, aspL, A_L, sgnL, np.linalg.inv(U)) for nL, HL, U, aspL, A_L, sgnL in sl]
        results = []
        for nP, HP, V, aspP, A_P, sgnP in sp:
            # Batch over all compatible U in sl_pre
            compat = [x for x in sl_pre if abs(A_P / x[4] - 1.0) <= area_tol]
            if not compat:
                continue
            V_all = np.einsum("ij,kjl->kil", V, GL2_ARR)
            G_all = np.einsum("kji,kjl->kil", V_all, V_all)  # (K, 2, 2)
            det_V_all = sgnP * GL2_DET  # (K,)
            Ui_arr = np.array([x[6] for x in compat])  # (M, 2, 2)
            # S2[m, k] = Ui[m]^T @ G_all[k] @ Ui[m]
            S2 = np.einsum("mji,kjl,mln->mkin", Ui_arr, G_all, Ui_arr)
            a = S2[:, :, 0, 0]
            d = S2[:, :, 1, 1]
            b = 0.5 * (S2[:, :, 0, 1] + S2[:, :, 1, 0])
            tr = a + d
            disc = np.sqrt(np.maximum(0.0, (a - d) ** 2 + 4.0 * b * b))
            lmin = 0.5 * (tr - disc)
            lmax = 0.5 * (tr + disc)
            valid = lmin > 0
            e1 = np.sqrt(np.where(valid, lmin, 1.0)) - 1.0
            e2 = np.sqrt(np.where(valid, lmax, 1.0)) - 1.0
            m_all = np.where(valid, np.maximum(np.abs(e1), np.abs(e2)), 999.0)
            best_any = None
            best_pos = None
            min_idx = np.unravel_index(int(np.argmin(m_all)), m_all.shape)
            if m_all[min_idx] <= max_eps:
                mi, ki = min_idx
                nL, HL, U, aspL, A_L, sgnL, _ = compat[mi]
                ratio = A_P / A_L - 1.0
                det_map = float(det_V_all[ki] * sgnL)
                best_any = (float(m_all[mi, ki]), abs(ratio), nL, round(A_P, 2),
                            round(100 * float(m_all[mi, ki]), 3),
                            [round(100 * float(e1[mi, ki]), 3), round(100 * float(e2[mi, ki]), 3)],
                            round(aspP, 3), "proper" if det_map > 0 else "mirror",
                            HP.tolist(), HL.tolist())
                # Proper-only best
                sgnL_arr = np.array([x[5] for x in compat])[:, None]
                proper_mask = valid & ((sgnL_arr * det_V_all[None, :]) > 0)
                if np.any(proper_mask):
                    mp = np.where(proper_mask, m_all, 999.0)
                    pi, pk = np.unravel_index(int(np.argmin(mp)), mp.shape)
                    if mp[pi, pk] <= max_eps:
                        nLp, HLp, _, _, A_Lp, _, _ = compat[pi]
                        best_pos = (float(mp[pi, pk]), abs(A_P / A_Lp - 1.0), nLp, round(A_P, 2),
                                    round(100 * float(mp[pi, pk]), 3),
                                    [round(100 * float(e1[pi, pk]), 3), round(100 * float(e2[pi, pk]), 3)],
                                    round(aspP, 3), "proper", HP.tolist(), HLp.tolist())
                results.append({"nP": nP, "area_A2": round(A_P, 2), "aspect_P": round(aspP, 3),
                                "best_any": best_any, "best_proper": best_pos})
        results.sort(key=lambda x: (x["area_A2"], x["best_any"][0]))
        return results

    # Compare exact search vs cells_check.contact_uma (max_eps=3%, area<=330)
    uma_comparison = {}
    dft_small_search = {}
    for name, phase, a, face, c_li_per_np, c_sheets in [
        ("LiC6|Li3Ag(110)", "Li3Ag", 3.202, "110", 2, 3),
        ("LiC6|Li3Ag(111)", "Li3Ag", 3.202, "111", 2, 3),
        ("LiC12|LiAg(110)", "LiAg", 3.17, "110", 1, 3),
        ("LiC12|LiAg(111)", "LiAg", 3.17, "111", 1, 3),
        ("LiC6|Li(110)", "Li", 3.43, "110", 2, 3),
        ("LiC6|Li(111)", "Li", 3.43, "111", 2, 3),
    ]:
        lat, per, dz = CC.plane(phase, a, face)
        npl = max(5, int(round(9.0 / dz)) + 1)
        orig_rows = [
            {"area_A2": round(float(r["area_A2"]), 1), "strain_pct": round(float(r["max_eps_pct"]), 2),
             "atoms": int(r["nP"] * (3 * 6 + 2) + r["nLi_per_layer"] * per * npl), "alloy_planes": npl}
            for r in ms_by_pair[name] if r["area_A2"] <= 330.0
        ]
        orig = []
        if orig_rows:
            sm = min(orig_rows, key=lambda x: (x["atoms"], x["strain_pct"]))
            ls = min(orig_rows, key=lambda x: (x["strain_pct"], x["atoms"]))
            orig = [sm] if sm == ls else [sm, ls]
        # Exact UMA search (with proper max_aspect=2.6 AND without aspect cap to see if anything was missed/leaked)
        ex_uma_strict = exact_search(CC.hexl(CC.A_LIC6), lat, NP=22, NL=65, max_eps=0.03, max_area_A2=330.0, max_aspect=2.6)
        ex_uma_noasp = exact_search(CC.hexl(CC.A_LIC6), lat, NP=22, NL=65, max_eps=0.03, max_area_A2=330.0, max_aspect=None)

        def summarize_uma(rows):
            if not rows:
                return []
            items = []
            for r in rows:
                b = r["best_any"]
                nL = b[2]
                atoms_card_formula = int(r["nP"] * (3 * 6 + 2) + nL * per * npl)
                atoms_true = int(r["nP"] * (c_sheets * 6 + c_li_per_np) + nL * per * npl)
                items.append({
                    "nP": r["nP"], "nL": nL, "area_A2": round(r["area_A2"], 1),
                    "strain_pct": round(b[4], 2), "eps_pct": b[5],
                    "aspect_P": r["aspect_P"], "atoms_card_formula": atoms_card_formula,
                    "atoms_true": atoms_true, "alloy_planes": npl, "orient": b[7],
                })
            small = min(items, key=lambda x: (x["atoms_card_formula"], x["strain_pct"]))
            least = min(items, key=lambda x: (x["strain_pct"], x["atoms_card_formula"]))
            return [small] if small == least else [small, least]

        uma_comparison[name] = {
            "cells_check_uma": orig,
            "exact_strict_aspect2p6": summarize_uma(ex_uma_strict),
            "exact_no_aspect_cap": summarize_uma(ex_uma_noasp),
        }

        # Exact SMALL DFT search (up to 6% strain, area <= 130 A^2, max_aspect <= 3.0)
        import design as D
        ex_dft = exact_search(CC.hexl(CC.A_LIC6), lat, NP=8, NL=24, max_eps=0.06, max_area_A2=135.0, max_aspect=3.0)
        dft_cands = []
        for r in ex_dft:
            b = r["best_any"]
            nP, nL = r["nP"], b[2]
            # Choose stoichiometric plane count >= 5 (for 110) or multiple of 4 (Li3Ag 111) or even (LiAg 111)
            if phase == "Li3Ag" and face == "111":
                npl_dft = 8  # or 12
                c_li_al, c_ag_al = nL * 6, nL * 2
                npl_dft_12 = 12
            elif phase == "Li3Ag" and face == "110":
                npl_dft = 5  # 5 planes * 4 atoms = 20 atoms per nL (15 Li, 5 Ag)
                c_li_al, c_ag_al = nL * 15, nL * 5
            elif phase == "LiAg" and face == "111":
                npl_dft = 12
                c_li_al, c_ag_al = nL * 6, nL * 6
            elif phase == "LiAg" and face == "110":
                npl_dft = 5  # 5 planes * 2 atoms = 10 atoms per nL (5 Li, 5 Ag)
                c_li_al, c_ag_al = nL * 5, nL * 5
            elif phase == "Li" and face == "110":
                npl_dft = 5
                c_li_al, c_ag_al = nL * 5, 0
            else:
                npl_dft = 10
                c_li_al, c_ag_al = nL * 10, 0
            # Carbon: 3 sheets (7.4 A for LiC6, 7.06 A for LiC12) + 2.5 A gap + (npl_dft-1)*dz + 15 A vac
            h_c = 7.4 if c_li_per_np == 2 else 7.06
            vol = r["area_A2"] * (h_c + 2.5 + (npl_dft - 1) * dz + 15.0)
            comp = {"C": nP * 18, "Li": nP * c_li_per_np + c_li_al + 1}
            if c_ag_al > 0:
                comp["Ag"] = c_ag_al
            mem = D.mem_GB(comp, vol)
            if mem["gpu_gabia_GB"] <= 22.0:
                dft_cands.append({
                    "nP": nP, "nL": nL, "area_A2": round(r["area_A2"], 1),
                    "strain_pct": round(b[4], 2), "eps_pct": b[5],
                    "aspect_P": r["aspect_P"], "npl_dft": npl_dft,
                    "atoms": mem["nat"], "nelec": mem["nelec"],
                    "V_A3": mem["V_A3"], "gpu_est_GB": mem["gpu_gabia_GB"],
                    "orient": b[7],
                })
        dft_cands.sort(key=lambda x: (x["strain_pct"], x["gpu_est_GB"]))
        dft_small_search[name] = dft_cands[:8]

    return {
        "hnf_check": hnf_check,
        "lagrange_aspect_bugs": lagrange_aspect_bugs,
        "uma_comparison": uma_comparison,
        "dft_small_search_under_22GB": dft_small_search,
    }


def audit_memory_and_budget():
    sys.path.insert(0, str(SANDBOX / "db/raw/wad_agc_li_prereg_2026_12_01"))
    sys.path.insert(0, str(SANDBOX / "db/inputs/agc_li_diffusion_2026_12_23"))
    import design as D
    import cells_check as CC

    # 1. Check reference 2L|2L cell: C128 Li1 (card) vs actual 2L h-BN | 2L graphene + Li (C64 B32 N32 Li1)
    area_4x4 = math.sqrt(3) / 2 * (4 * 2.466) ** 2
    vol_ref = area_4x4 * 28.0
    ref_card_52 = D.mem_GB({"C": 128, "Li": 1}, vol_ref, ecut=52.0)
    ref_card_60 = D.mem_GB({"C": 128, "Li": 1}, vol_ref, ecut=60.0)
    # Estimate actual h-BN|graphene 2L|2L (C64 B32 N32 Li1): B (Z=3, NH~8), N (Z=5, NH~8) in USPP
    # Use same formula as design.py with B/N added
    def mem_GB_BN(comp, V_A3, ecut=52.0, ecutrho_ratio=10.0):
        # design.py scales both ngm and npw by (ecut/52)^1.5 (implicitly ecutrho = 10*ecut)
        # Allow custom ecutrho_ratio (e.g. 60/480 -> ratio 8!)
        s_pw = (ecut / 52.0) ** 1.5
        s_rho = ((ecut * ecutrho_ratio) / 520.0) ** 1.5
        ZV = dict(D.ZV, B=3, N=5)
        NH = dict(D.NH, B=8, N=8)
        US = set(D.US) | {"B", "N"}
        ngm = 1351.0 * V_A3 * s_rho
        npw = 42.7 * V_A3 * s_pw
        nel = sum(ZV[e] * n for e, n in comp.items())
        nbnd = int(max(1.2 * nel / 2, nel / 2 + 4))
        nbeta = sum(NH[e] * n for e, n in comp.items())
        dense = max([(NH[e] * (NH[e] + 1) // 2 + n) for e, n in comp.items() if e in US] or [0])
        model = 16.0 * (ngm * (dense + 137) + npw * (nbeta + nbnd)) / 1e9
        cpu = 1.15 * model
        return {"nat": sum(comp.values()), "nelec": nel, "nbnd": nbnd, "dense": dense,
                "V_A3": round(V_A3, 1), "model_GB": round(model, 1),
                "cpu_est_GB": round(cpu, 1), "gpu_gabia_GB": round(1.15 * cpu, 1)}

    ref_hbn_52_520 = mem_GB_BN({"C": 64, "B": 32, "N": 32, "Li": 1}, vol_ref, ecut=52.0, ecutrho_ratio=10.0)
    ref_hbn_60_480 = mem_GB_BN({"C": 64, "B": 32, "N": 32, "Li": 1}, vol_ref, ecut=60.0, ecutrho_ratio=8.0)

    # 2. Check Poisson expansion + gap widening sensitivity on the 3 largest DFT contact cells
    d = 2 * CC.A_LIC6
    hexa = math.sqrt(3) / 2 * d * d
    # LiC6 | Li3Ag(111) 2x2 · 3 sheets · 12 planes + Li: -5.04% biaxial strain
    # Unstrained dz = 6.404 / (4*sqrt(3)) = 0.9243 A
    # Volume-conserving Poisson expansion: dz_strained = 0.9243 / (1 - 0.0504)^2 = 1.0249 A (nu~0.34 -> 1 + 2*0.34/(1-0.34)*0.0504 = 1.052 -> dz = 0.972 A)
    # Gap with interstitial Li: ~3.5 - 4.0 A instead of 2.5 A
    sens_lic6_li3ag = {}
    for label, dz_al, gap in [
        ("card_baseline (dz=0.95, gap=2.5)", 0.95, 2.5),
        ("elastic_nu0p34 (dz=0.972, gap=3.5)", 0.972, 3.5),
        ("vol_conserving (dz=1.025, gap=3.5)", 1.025, 3.5),
        ("vol_conserving_widegap (dz=1.025, gap=4.0)", 1.025, 4.0),
    ]:
        vol = hexa * (7.4 + gap + 11 * dz_al + 15.0)
        sens_lic6_li3ag[label] = D.mem_GB({"C": 72, "Li": 45, "Ag": 12}, vol)

    # 3. Check odd electron counts across all 14 DFT cells
    fresh = CC.build()
    odd_elec = [(c["cell"], c["atoms"], c["electrons"]) for c in fresh["dft_cells"] if c["electrons"] % 2 == 1]
    even_elec = [(c["cell"], c["atoms"], c["electrons"]) for c in fresh["dft_cells"] if c["electrons"] % 2 == 0]

    # 4. Check k-grid required for k_spacing = 0.20 A^-1 on DFT cells
    # 2x2 LiC6 hex: a = 8.60 A -> |b1| = 2*pi / (a * sqrt(3)/2) = 0.8436 A^-1 -> ceil(0.8436 / 0.20) = 5 -> 5x5x1 (or round -> 4x4x1)
    b_lic6_2x2 = 2 * math.pi / (2 * CC.A_LIC6 * math.sqrt(3) / 2)
    b_graph_4x4 = 2 * math.pi / (4 * 2.466 * math.sqrt(3) / 2)
    k_checks = {
        "LiC6_2x2_b_invA": round(b_lic6_2x2, 4),
        "LiC6_2x2_nk_ceil_at_0p20": math.ceil(b_lic6_2x2 / 0.20),
        "LiC6_2x2_nk_round_at_0p20": round(b_lic6_2x2 / 0.20),
        "graphite_4x4_b_invA": round(b_graph_4x4, 4),
        "graphite_4x4_nk_ceil_at_0p20": math.ceil(b_graph_4x4 / 0.20),
    }

    # 5. Check card_sha256 in decisions.json
    dec = json.loads((REPO / "db/governance/decisions.json").read_text(encoding="utf-8"))
    d_entry = [x for x in dec["decisions"] if x.get("id") == "D-2026-12-23-agc-li-diffusion"][0]
    actual_sha = hashlib.sha256((REPO / "db/properties/agc_li_diffusion_estimand_2026_12_23.json").read_bytes()).hexdigest()

    # 6. Check Stage 1 & Stage 2 GPU-h budget arithmetic
    st1 = fresh["stage1_gpu_h_estimate"]
    # True atoms for contacts if LiC12 uses 19 instead of 20 atoms/nP
    # Check Stage 1 with 2nd carrier MD + Hessian + other face A3
    t_contacts = [CC.step_s(fresh["contact_cells_uma"][k][0]["atoms"]) for k in ("LiC6|Li3Ag(110)", "LiC12|LiAg(110)", "LiC6|Li(110)")]
    md_2nd_carrier_h = sum(5e4 * t / 3600 for t in t_contacts) + 3 * 5e4 * CC.step_s(120) / 3600  # 3 contacts + 3 alloy surfaces
    # Stage 2: 50 * 2.5 + 4 * 12 = 173 h -> 12 h / 2.5 h = 4.8 SCF steps per saddle relaxation!
    return {
        "memory_ref_card_C128Li1_52_520": ref_card_52,
        "memory_ref_card_C128Li1_60_480_as_60_600": ref_card_60,
        "memory_ref_actual_hBN_graphene_52_520": ref_hbn_52_520,
        "memory_ref_actual_hBN_graphene_60_480": ref_hbn_60_480,
        "poisson_gap_sensitivity_LiC6_Li3Ag111_129at": sens_lic6_li3ag,
        "odd_electron_dft_cells_count": len(odd_elec),
        "even_electron_dft_cells_count": len(even_elec),
        "odd_electron_dft_cells": odd_elec,
        "k_grid_checks": k_checks,
        "decision_card_sha256_match": (d_entry["card_sha256"] == actual_sha),
        "decision_card_sha256_recorded": d_entry["card_sha256"],
        "decision_card_sha256_actual": actual_sha,
        "stage1_exact_sum": round(sum(v for k, v in st1.items() if k != "total"), 2),
        "stage1_reported": st1,
        "stage1_omitted_2nd_carrier_md_h": round(md_2nd_carrier_h, 1),
        "stage2_scf_steps_per_12h_saddle_relax": round(12.0 / 2.5, 2),
    }


def run_mutation_tests():
    """Run 15 genuine CLI mutation tests on cells_check.py --check in parallel isolated sandboxes."""
    from concurrent.futures import ThreadPoolExecutor

    card_rel = "db/properties/agc_li_diffusion_estimand_2026_12_23.json"
    json_rel = "db/inputs/agc_li_diffusion_2026_12_23/cells_check.json"
    orig_card_txt = (SANDBOX / card_rel).read_text(encoding="utf-8")
    orig_json_txt = (SANDBOX / json_rel).read_text(encoding="utf-8")

    # Define (name, new_card_txt, new_json_txt)
    cases = []
    cases.append(("0_baseline_unmodified", orig_card_txt, orig_json_txt))
    cases.append(("1_prose_dft_strain_mutated_to_99p9", orig_card_txt.replace("-5.04 %", "-99.9 %"), orig_json_txt))
    cases.append(("2_prose_silver_share_and_maxwell_mutated",
                  orig_card_txt.replace("17.1 %", "88.8 %").replace("1.62 배", "9.99 배").replace("1.2–1.6 배", "5.0–9.0 배"),
                  orig_json_txt))
    cases.append(("3_prose_budget_mutated_to_999h",
                  orig_card_txt.replace("1 단계 어림 87 h", "1 단계 어림 999 h").replace("= 173 h", "= 999 h"),
                  orig_json_txt))

    d4 = json.loads(orig_card_txt)
    d4["machine_checks"]["T_K"] = 600.0
    d4["machine_checks"]["order_min_eV"] = 0.5
    cases.append(("4_machine_checks_T_K_600_and_order_min_0p5", json.dumps(d4, ensure_ascii=False, indent=1), orig_json_txt))

    d5 = json.loads(orig_card_txt)
    d5["machine_checks"]["cost_cap_gpu_h"]["total"] = 10
    cases.append(("5_machine_checks_cost_cap_total_10_inconsistent", json.dumps(d5, ensure_ascii=False, indent=1), orig_json_txt))

    cases.append(("6_duplicate_json_key_in_card_from_cells_check",
                  orig_card_txt.replace('"stage1_gpu_h_estimate": 87.0',
                                        '"stage1_gpu_h_estimate": 999.0,\n   "stage1_gpu_h_estimate": 87.0'),
                  orig_json_txt))
    cases.append(("7_duplicate_json_key_in_cells_check_json",
                  orig_card_txt,
                  orig_json_txt.replace('"total": 87.0', '"total": 999.0,\n  "total": 87.0')))

    d8 = json.loads(orig_card_txt)
    d8["machine_checks"]["from_cells_check"]["stage1_gpu_h_estimate"] = 88.0
    cases.append(("8_from_cells_check_stage1_mutated_88", json.dumps(d8, ensure_ascii=False, indent=1), orig_json_txt))

    j9 = json.loads(orig_json_txt)
    j9["dft_cells"][0]["atoms"] = 999
    cases.append(("9_cells_check_json_dft_atom_mutated", orig_card_txt, json.dumps(j9, ensure_ascii=False, indent=1)))

    j10 = json.loads(orig_json_txt)
    j10["energies_computed"] = False
    cases.append(("10a_stored_0_mutated_to_False_in_cells_check_json", orig_card_txt, json.dumps(j10, ensure_ascii=False, indent=1)))

    d11 = json.loads(orig_card_txt)
    del d11["machine_checks"]["strain_max_pct"]
    cases.append(("11_delete_strain_max_pct_in_card", json.dumps(d11, ensure_ascii=False, indent=1), orig_json_txt))

    d12 = json.loads(orig_card_txt)
    d12["machine_checks"]["strain_max_pct"]["uma"] = 2.5
    cases.append(("12_lower_strain_max_pct_uma_to_2p5", json.dumps(d12, ensure_ascii=False, indent=1), orig_json_txt))

    d13 = json.loads(orig_card_txt)
    d13["machine_checks"]["dft"]["gpu_est_max_GB"] = 21.0
    cases.append(("13_lower_gpu_est_max_GB_to_21p0", json.dumps(d13, ensure_ascii=False, indent=1), orig_json_txt))

    d14 = json.loads(orig_card_txt)
    d14["machine_checks"]["controls"]["metal_hops_eV"]["v_Ag"] = 9.99
    cases.append(("14_mutate_controls_metal_hops", json.dumps(d14, ensure_ascii=False, indent=1), orig_json_txt))

    def run_one(args):
        idx, name, ctxt, jtxt = args
        sdir = OUT_DIR / f"_mut_{idx}"
        if sdir.exists():
            shutil.rmtree(sdir)
        shutil.copytree(SANDBOX, sdir)
        (sdir / card_rel).write_text(ctxt, encoding="utf-8")
        (sdir / json_rel).write_text(jtxt, encoding="utf-8")
        p = subprocess.run(
            [sys.executable, str(sdir / "db/inputs/agc_li_diffusion_2026_12_23/cells_check.py"), "--check"],
            capture_output=True, text=True, cwd=str(sdir),
        )
        shutil.rmtree(sdir)
        return {"mutation": name, "rc": p.returncode, "caught": p.returncode != 0, "stdout": p.stdout.strip()[:180]}

    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(run_one, [(i, n, c, j) for i, (n, c, j) in enumerate(cases)]))

    sys.path.insert(0, str(SANDBOX / "db/inputs/agc_li_diffusion_2026_12_23"))
    import cells_check as CC
    bool_hole = {
        "diff(0, False)": CC.diff(0, False),
        "diff(False, 0)": CC.diff(False, 0),
        "diff(1, True)": CC.diff(1, True),
        "diff(True, 1)": CC.diff(True, 1),
    }
    return {"mutation_tests": results, "diff_bool_asymmetry": bool_hole}


def audit_q7_silver_fraction_and_hs():
    S3 = math.sqrt(3.0)
    M_AG, M_C, NA = 107.868, 12.011, 0.602214
    V_C = {
        "graphite": S3 / 2 * 2.461 ** 2 * 6.708 / 4,
        "LiC12": S3 / 2 * 4.288 ** 2 * 7.065 / 12,
        "LiC6": S3 / 2 * 4.305 ** 2 * 3.706 / 6,
    }
    # Alloy volume per Ag atom (A^3/Ag)
    # Include gamma phases from ko2025 Table S1 (measured XRD):
    # gamma3-Li9Ag4 (I-43m, 52 atoms = 36 Li + 16 Ag): a = 9.588 A -> V/Ag = 9.588^3 / 16
    # gamma2-Li10Ag3 (I-43m, 52 atoms = 40 Li + 12 Ag): a = 9.679 A -> V/Ag = 9.679^3 / 12
    # gamma1-Li12Ag (I-43m, 52 atoms = 48 Li + 4 Ag): a = 9.87 A -> V/Ag = 9.87^3 / 4
    # xie2024 Table 2 R=17.7 for gamma1 (x=0.94 -> ~Li15.7Ag)
    V_AG = {
        "Ag": 4.0857 ** 3 / 4,
        "LiAg": 3.17 ** 3,
        "Li9Ag4_gamma3": 9.588 ** 3 / 16,
        "Li3Ag": 6.404 ** 3 / 4,
        "Li10Ag3_gamma2": 9.679 ** 3 / 12,
        "Li12Ag_gamma1": 9.87 ** 3 / 4,
    }

    def f_solid(r_c_per_ag, alloy, carbon, rho_c=1.9, expand_c=True, pvdf_wt_of_total=0.0):
        # 1 g Ag, r g C, pvdf_g = (1+r) * w / (1-w)
        n_ag = 1.0 / M_AG  # mol Ag
        n_c = r_c_per_ag / M_C  # mol C
        v_ag_cc = n_ag * V_AG[alloy] * NA
        exp_factor = (V_C[carbon] / V_C["graphite"]) if expand_c else 1.0
        v_c_cc = (r_c_per_ag / rho_c) * exp_factor
        v_pvdf_cc = ((1.0 + r_c_per_ag) * pvdf_wt_of_total / (1.0 - pvdf_wt_of_total)) / 1.78 if pvdf_wt_of_total > 0 else 0.0
        return v_ag_cc / (v_ag_cc + v_c_cc + v_pvdf_cc)

    def maxwell(f):
        return (1.0 + 2.0 * f) / (1.0 - f)

    def hs_bounds(k1, k2, f2):
        lo, hi, f_hi = (k1, k2, f2) if k1 < k2 else (k2, k1, 1 - f2)
        f_lo = 1 - f_hi
        low = lo + f_hi / (1.0 / (hi - lo) + f_lo / (3.0 * lo)) if f_hi > 0 else lo
        up = hi + f_lo / (1.0 / (lo - hi) + f_hi / (3.0 * hi)) if f_lo > 0 else hi
        return low, up

    # 1. Exact reproduction of card table
    card_table = {}
    for name, r in (("1:9", 9.0), ("1:3", 3.0), ("1:1", 1.0)):
        card_table[name] = {}
        for st, al, ca in (("start", "Ag", "graphite"), ("mid", "LiAg", "LiC12"), ("end", "Li3Ag", "LiC6")):
            f = f_solid(r, al, ca, rho_c=1.9, expand_c=True, pvdf_wt_of_total=0.0)
            card_table[name][st] = {"f": round(f, 4), "maxwell": round(maxwell(f), 3)}

    # 2. Sensitivity at Ag:C = 1:3 (density, PVDF, no-expansion CB, gamma phases, porosity 29%)
    sens_1to3 = {
        "card_baseline_CB1p9_noPVDF": {
            st: {"f": round(f_solid(3.0, al, ca, 1.9, True, 0.0), 4),
                 "maxwell": round(maxwell(f_solid(3.0, al, ca, 1.9, True, 0.0)), 2)}
            for st, al, ca in (("start", "Ag", "graphite"), ("mid", "LiAg", "LiC12"), ("end", "Li3Ag", "LiC6"))
        },
        "CB1p8_5wtPVDF_park2025": {
            st: {"f": round(f_solid(3.0, al, ca, 1.8, True, 0.038), 4),
                 "maxwell": round(maxwell(f_solid(3.0, al, ca, 1.8, True, 0.038)), 2)}
            for st, al, ca in (("start", "Ag", "graphite"), ("mid", "LiAg", "LiC12"), ("end", "Li3Ag", "LiC6"))
        },
        "CB1p9_no_C_expansion": {
            st: {"f": round(f_solid(3.0, al, ca, 1.9, False, 0.0), 4),
                 "maxwell": round(maxwell(f_solid(3.0, al, ca, 1.9, False, 0.0)), 2)}
            for st, al, ca in (("start", "Ag", "graphite"), ("mid", "LiAg", "LiC12"), ("end", "Li3Ag", "LiC6"))
        },
        "graphite_2p267_10wtPVDF_spencerjolly2023": {
            st: {"f": round(f_solid(3.0, al, ca, 2.267, True, 0.10), 4),
                 "maxwell": round(maxwell(f_solid(3.0, al, ca, 2.267, True, 0.10)), 2)}
            for st, al, ca in (("start", "Ag", "graphite"), ("mid", "LiAg", "LiC12"), ("end", "Li3Ag", "LiC6"))
        },
        "graphite_2p267_noPVDF": {
            st: {"f": round(f_solid(3.0, al, ca, 2.267, True, 0.0), 4),
                 "maxwell": round(maxwell(f_solid(3.0, al, ca, 2.267, True, 0.0)), 2)}
            for st, al, ca in (("start", "Ag", "graphite"), ("mid", "LiAg", "LiC12"), ("end", "Li3Ag", "LiC6"))
        },
        "gamma_phases_CB1p9_LiC6": {
            al: {"V_per_Ag_A3": round(V_AG[al], 2),
                 "V_ratio_vs_Ag": round(V_AG[al] / V_AG["Ag"], 2),
                 "f_1to3": round(f_solid(3.0, al, "LiC6", 1.9, True, 0.0), 4),
                 "maxwell_1to3": round(maxwell(f_solid(3.0, al, "LiC6", 1.9, True, 0.0)), 2)}
            for al in ("LiAg", "Li9Ag4_gamma3", "Li3Ag", "Li10Ag3_gamma2", "Li12Ag_gamma1")
        },
        "porous_29pct_electrode_vol_share_start": round(f_solid(3.0, "Ag", "graphite", 1.9, True, 0.038) * (1 - 0.292), 4),
    }

    # 3. Hashin-Shtrikman upper & lower bounds vs contrast ratio R = k_alloy / k_C at f = 0.171 (1:3 end)
    f_end = f_solid(3.0, "Li3Ag", "LiC6", 1.9, True, 0.0)
    hs_sweep = []
    for dQ_eV in (0.05, 0.10, 0.15, 0.20, 0.30, 0.40):
        R = math.exp(dQ_eV / (8.617333262e-5 * 298.15))
        lo, up = hs_bounds(1.0, R, f_end)
        hs_sweep.append({
            "dQ_eV": dQ_eV,
            "R_kalloy_over_kC": round(R, 1),
            "HS_lower": round(lo, 3),
            "HS_upper": round(up, 1),
            "upper_over_lower": round(up / lo, 1),
            "asymptote_2f_over_3mf_times_R": round((2 * f_end / (3 - f_end)) * R, 1),
        })

    # 4. Park 2025 GITT dimensionless parameter check: tau / (L^2 / D)
    L_cm = 7.2e-4
    tau_s = 120.0
    D_ceil = 4.0 * L_cm ** 2 / (math.pi * tau_s)
    park_gitt = {}
    for label, D_val in [("C_only", 4.45e-10), ("Ag_200nm", 1.59e-9), ("Ag_50nm", 3.14e-9)]:
        t_diff = L_cm ** 2 / D_val
        park_gitt[label] = {
            "D_cm2_s": D_val,
            "ratio_vs_C": round(D_val / 4.45e-10, 2),
            "L2_over_D_s": round(t_diff, 1),
            "tau_over_L2_D": round(tau_s / t_diff, 3),
            "D_over_GITT_ceiling": round(D_val / D_ceil, 3),
        }

    return {
        "V_C_A3_per_C": {k: round(v, 3) for k, v in V_C.items()},
        "V_AG_A3_per_Ag": {k: round(v, 3) for k, v in V_AG.items()},
        "card_table_reproduced": card_table,
        "sensitivity_1to3": sens_1to3,
        "HS_bounds_divergence_at_f_0p171": hs_sweep,
        "park2025_GITT_ceiling_cm2_s": D_ceil,
        "park2025_GITT_check": park_gitt,
    }


def audit_q3_phase_thermodynamics():
    ladder = json.loads((REPO / "db/properties/sdi_agc_ag2s_ladder_2026_11_16.json").read_text(encoding="utf-8"))
    ag_prof = ladder["results"]["Ag"]["profile"]
    # Extract exact voltage windows of each MP Li-Ag phase:
    # Profile is sorted by ascending V_vs_Li (decreasing evolution_Li):
    # At V between prof[k].V and prof[k+1].V, phase is prof[k+1]? Let's verify using grand potential!
    # Wait: reaction "Ag + x Li -> phase" occurs at dmu_Li = -V.
    # Let's check stability intervals directly:
    # From Ag (x=0) at V > 0.5919 -> LiAg3 (x=1/3) for 0.3694 < V < 0.5919 -> LiAg (x=1) for 0.1396 < V < 0.3694
    # -> Li8Ag5 (x=1.6) for 0.0720 < V < 0.1396 -> Li3Ag (x=3.0) for 0.0 <= V < 0.0720.
    windows = [
        {"phase": "Ag (fcc)", "x_Li_per_Ag": 0.0, "V_min": 0.5919, "V_max": None},
        {"phase": "LiAg3", "x_Li_per_Ag": round(1 / 3, 4), "V_min": 0.3694, "V_max": 0.5919},
        {"phase": "LiAg (B2)", "x_Li_per_Ag": 1.0, "V_min": 0.1396, "V_max": 0.3694},
        {"phase": "Li8Ag5 (gamma-brass)", "x_Li_per_Ag": 1.6, "V_min": 0.0720, "V_max": 0.1396},
        {"phase": "Li3Ag (D03)", "x_Li_per_Ag": 3.0, "V_min": 0.0, "V_max": 0.0720},
    ]
    # Compute Li uptake driving force on LiAg in card's "mid" window [0.072, 0.140] V:
    # LiAg + 0.6 Li -> 0.2 Li8Ag5 happens at V = 0.1396 V
    # Per added Li, dG = -(0.1396 - V) eV/Li
    driving = {
        "LiAg_to_Li8Ag5_at_0p072V_eV_per_Li": round(-(0.1396 - 0.0720), 4),
        "LiAg_to_Li8Ag5_at_0p105V_eV_per_Li": round(-(0.1396 - 0.1050), 4),
        "LiAg_to_Li8Ag5_at_0p140V_eV_per_Li": round(-(0.1396 - 0.1400), 4),
        "LiAg_to_Li3Ag_avg_voltage_V": round((0.6 * 0.1396 + 1.4 * 0.0720) / 2.0, 4),
    }
    return {"mp_ag_profile_raw": ag_prof, "mp_phase_windows_V": windows, "liag_metastability_in_mid_window": driving}


def main():
    import time
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    setup_sandbox()
    print(f"[{time.time()-t0:.2f}s] sandbox ready", flush=True)
    c1 = run_cells_check("--check")
    c2 = run_cells_check("--selftest")
    print(f"[{time.time()-t0:.2f}s] cells_check done", flush=True)
    s1 = audit_sublattices_and_matcher()
    print(f"[{time.time()-t0:.2f}s] matcher done", flush=True)
    s2 = audit_memory_and_budget()
    print(f"[{time.time()-t0:.2f}s] memory/budget done", flush=True)
    s3 = run_mutation_tests()
    print(f"[{time.time()-t0:.2f}s] mutation done", flush=True)
    s4 = audit_q7_silver_fraction_and_hs()
    s5 = audit_q3_phase_thermodynamics()
    print(f"[{time.time()-t0:.2f}s] q7/q3 done", flush=True)
    report = {
        "cells_check_check": c1,
        "cells_check_selftest": c2,
        "sublattices_and_matcher": s1,
        "memory_and_budget": s2,
        "mutation_tests": s3,
        "q7_silver_fraction_and_hs": s4,
        "q3_phase_thermodynamics": s5,
    }
    out_file = OUT_DIR / "audit_gy2_report.json"
    out_file.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_file}")
    print("cells_check --check:", report["cells_check_check"])
    print("cells_check --selftest rc:", report["cells_check_selftest"]["rc"])
    print("hnf_check:", json.dumps(report["sublattices_and_matcher"]["hnf_check"], indent=2))
    print("lagrange_aspect_bugs:", json.dumps(report["sublattices_and_matcher"]["lagrange_aspect_bugs"], indent=2))
    print("uma_comparison:", json.dumps(report["sublattices_and_matcher"]["uma_comparison"], indent=2))
    print("dft_small_search_under_22GB:", json.dumps(report["sublattices_and_matcher"]["dft_small_search_under_22GB"], indent=2))
    print("memory_and_budget:", json.dumps(report["memory_and_budget"], indent=2))
    print("mutation_tests:", json.dumps(report["mutation_tests"], indent=2))
    print("q7_silver_fraction_and_hs:", json.dumps(report["q7_silver_fraction_and_hs"], indent=2))
    print("q3_phase_thermodynamics:", json.dumps(report["q3_phase_thermodynamics"], indent=2))


if __name__ == "__main__":
    main()
