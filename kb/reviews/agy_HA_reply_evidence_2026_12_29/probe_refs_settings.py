#!/usr/bin/env python3
"""
Exact audit of 3b_계산_설정_봉인 (L125-128) vs b2o3_site_dft_stage2_read_2026_12_22.json,
b2o3_site_dft_estimand_2026_11_23.json, b2o3_site_dft_closed_2026_12_24.json,
nd_q123_closed_2026_11_03.json, and repository CIF structures (li3ps4_mp-985583, li7ps6_mp-1211324).
"""
import json
import math
import os
import re
import numpy as np

BASE = os.environ.get("HA_REPO_DIR", ".")
OUT_JSON = os.path.join(os.environ.get("HA_OUT_DIR", "."), "probe_refs_settings_results.json")


def load_json(rel):
    with open(os.path.join(BASE, rel)) as f:
        return json.load(f)


def parse_cif_cell(path):
    """Parse a, b, c, alpha, beta, gamma and atom count from a standard CIF."""
    txt = open(path).read()
    vals = {}
    for key in ["_cell_length_a", "_cell_length_b", "_cell_length_c",
                "_cell_angle_alpha", "_cell_angle_beta", "_cell_angle_gamma",
                "_cell_volume"]:
        m = re.search(rf"{key}\s+([0-9.eE+-]+)", txt)
        if m:
            vals[key] = float(m.group(1))
    a = vals["_cell_length_a"]
    b = vals["_cell_length_b"]
    c = vals["_cell_length_c"]
    al = math.radians(vals["_cell_angle_alpha"])
    be = math.radians(vals["_cell_angle_beta"])
    ga = math.radians(vals["_cell_angle_gamma"])
    # Build cell matrix
    ax = [a, 0.0, 0.0]
    bx = [b * math.cos(ga), b * math.sin(ga), 0.0]
    cx0 = c * math.cos(be)
    cx1 = c * (math.cos(al) - math.cos(be) * math.cos(ga)) / math.sin(ga)
    cx2 = math.sqrt(max(0.0, c * c - cx0 * cx0 - cx1 * cx1))
    cell = np.array([ax, bx, [cx0, cx1, cx2]], dtype=float)
    vol = abs(float(np.linalg.det(cell)))
    vals["computed_volume"] = vol
    vals["cell"] = cell
    # Formula/species line if present
    m_f = re.search(r"_chemical_formula_sum\s+'([^']+)'", txt)
    vals["formula"] = m_f.group(1) if m_f else ""
    m_z = re.search(r"_cell_formula_units_Z\s+([0-9]+)", txt)
    vals["Z"] = int(m_z.group(1)) if m_z else None
    return vals


def k_grid_stats(cell, kmesh, shift=(0, 0, 0)):
    """Compute k*L, k*d_hkl, dk (1/A), and irreducible nk under nosym + time-reversal."""
    cell = np.asarray(cell, dtype=float)
    kmesh = tuple(int(x) for x in kmesh)
    shift = tuple(int(x) for x in shift)
    # Reciprocal vectors (2*pi * inv(cell).T)
    B = 2.0 * math.pi * np.linalg.inv(cell).T
    L = [float(np.linalg.norm(cell[i])) for i in range(3)]
    b_len = [float(np.linalg.norm(B[i])) for i in range(3)]
    d_hkl = [2.0 * math.pi / bl for bl in b_len]
    kL = [kmesh[i] * L[i] for i in range(3)]
    kd = [kmesh[i] * d_hkl[i] for i in range(3)]
    dk = [b_len[i] / kmesh[i] for i in range(3)]
    # Count irreducible k-points under time-reversal only (nosym=.true.)
    # QE Monkhorst-Pack grid: k_i = (n_i + 0.5*s_i) / N_i mod 1
    pts = []
    for n0 in range(kmesh[0]):
        for n1 in range(kmesh[1]):
            for n2 in range(kmesh[2]):
                k = ((n0 + 0.5 * shift[0]) / kmesh[0] % 1.0,
                     (n1 + 0.5 * shift[1]) / kmesh[1] % 1.0,
                     (n2 + 0.5 * shift[2]) / kmesh[2] % 1.0)
                pts.append(k)
    n_trim = 0
    for k in pts:
        # TRIM iff 2*k_i is integer for all i
        if all(abs((2.0 * ki) - round(2.0 * ki)) < 1e-9 for ki in k):
            n_trim += 1
    n_tot = len(pts)
    nk_tr = n_trim + (n_tot - n_trim) // 2
    return {
        "kmesh": list(kmesh), "shift": list(shift),
        "L_A": [round(x, 4) for x in L],
        "d_hkl_A": [round(x, 4) for x in d_hkl],
        "kL_A": [round(x, 2) for x in kL],
        "kd_A": [round(x, 2) for x in kd],
        "dk_invA": [round(x, 4) for x in dk],
        "n_tot": n_tot, "n_trim": n_trim, "nk_nosym_TR": nk_tr,
    }


def main():
    ha = load_json("db/properties/cascade_metal_site_dft_estimand_2026_12_29.json")
    b2_read = load_json("db/properties/b2o3_site_dft_stage2_read_2026_12_22.json")
    b2_est = load_json("db/properties/b2o3_site_dft_estimand_2026_11_23.json")
    b2_closed = load_json("db/properties/b2o3_site_dft_closed_2026_12_24.json")
    b2_verdict = load_json("db/properties/b2o3_site_dft_stage2_verdict_2026_12_22.json")
    nd_closed = load_json("db/properties/nd_q123_closed_2026_11_03.json")
    nd_read = load_json("db/properties/ndo_site_dft_v0_readout_2026_10_23.json")
    y_pref = load_json("db/properties/y_site_preference_dft_2026_09_07.json")

    print("=== 1. b2o3_site_dft_stage2_read_2026_12_22.json REFERENCE PHASES & SETTINGS ===")
    print("HA 3b_계산_설정_봉인:")
    for k, v in ha["3b_계산_설정_봉인"].items():
        print(f"  {k}: {v}")
    print("\nb2o3 estimand 4_DFT_사다리 설정:")
    print(f"  설정: {b2_est['4_DFT_사다리_결과_보기_전에']['설정']}")
    print(f"  k:    {b2_est['4_DFT_사다리_결과_보기_전에']['k']}")
    print(f"  기준상: {b2_est['2_재는_양']['기준상']}")
    print(f"  개정4 믹싱: {b2_est['⏩_개정_4_2026_11_28_결과_전']['바뀌는_것']['⑥ 믹싱']}")

    print("\nb2o3 stage2_read references:")
    ref_map = {}
    for r in b2_read["references"]:
        ref_map[r["name"]] = r
        print(f"  {r['name']:18s}: n_fu={r['n_fu']}, k={r['k']}, nk={r['nk']:2d}, V={r['V_A3']:8.4f} A^3 (V/fu={r['V_A3']/r['n_fu']:7.4f}), "
              f"P={r['P_GPa']:+.4f} GPa, final_conv_thr={r['final_conv_thr']}, "
              f"final-last_bfgs={r['final_minus_last_bfgs_meV_per_atom']:+.5f} meV/at, E/fu={r['E_eV_per_fu']:.6f} eV")

    print("\nb2o3 Li3PS4 polymorph ordering (PBE):")
    for k, v in b2_read["reference_used"]["Li3PS4_above_lowest_eV_per_fu"].items():
        print(f"  {k:18s}: +{v:.6f} eV/f.u. (+{v/8*1000:.3f} meV/atom)")

    print("\n=== 2. K-POINT GRID & RECIPROCAL DENSITY AUDIT (nosym + time-reversal) ===")
    # (a) comp1 52-atom cubic cell
    a_comp1 = 10.055095635733188
    cell_comp1 = np.diag([a_comp1, a_comp1, a_comp1])
    k_comp1_222s = k_grid_stats(cell_comp1, (2, 2, 2), (1, 1, 1))
    k_comp1_222u = k_grid_stats(cell_comp1, (2, 2, 2), (0, 0, 0))
    k_comp1_333u = k_grid_stats(cell_comp1, (3, 3, 3), (0, 0, 0))
    k_comp1_333s = k_grid_stats(cell_comp1, (3, 3, 3), (1, 1, 1))
    # (b) Li2S mp-1153 primitive FCC cell at V = 46.48145903 A^3
    V_li2s = ref_map["Li2S_mp-1153"]["V_A3"]
    a_li2s_conv = (4.0 * V_li2s) ** (1.0 / 3.0)
    cell_li2s_prim = 0.5 * a_li2s_conv * np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], dtype=float)
    assert abs(abs(np.linalg.det(cell_li2s_prim)) - V_li2s) < 1e-8
    k_li2s_444u = k_grid_stats(cell_li2s_prim, (4, 4, 4), (0, 0, 0))
    k_li2s_444s = k_grid_stats(cell_li2s_prim, (4, 4, 4), (1, 1, 1))
    # (c) Li3PS4 mp-985583 from repo CIF and scaled to b2o3 vc-relax V = 664.4139 A^3
    cif_lps = parse_cif_cell(os.path.join(BASE, "db/structures/li3ps4_mp-985583.cif"))
    scale_lps = (ref_map["Li3PS4_mp-985583"]["V_A3"] / cif_lps["computed_volume"]) ** (1.0 / 3.0)
    cell_lps_vcrelax = cif_lps["cell"] * scale_lps
    k_lps_322u = k_grid_stats(cell_lps_vcrelax, (3, 2, 2), (0, 0, 0))
    k_lps_322s = k_grid_stats(cell_lps_vcrelax, (3, 2, 2), (1, 1, 1))
    # (d) b2o3 doped cell: V0 = 2436.330003 A^3, cellpar 7.007, 7.007, 70.07, 60 deg (scaled)
    # Build rhombohedral/hexagonal 60-deg cell matching 7.007, 7.007, 70.07? Wait: 7.007*7.007*sin(60)*70.07 = 2980 vs 2436.33 (rhombohedral angle 60,60,60? Let's check!)
    al60 = math.radians(60.0)
    v_rhom_raw = 7.007 * 7.007 * 70.07 * math.sqrt(1 - 3 * math.cos(al60)**2 + 2 * math.cos(al60)**3)
    # Wait: for hexagonal (90,90,60) with a=7.007, b=7.007, c=70.07 -> sin(60) = 0.866 -> 2980; for (60,60,60) -> sqrt(1/2) = 0.7071 -> 2433.66 A^3!!
    # EXACT MATCH!! 7.007*7.007*70.07*sqrt(0.5) = 2433.66 A^3 -> scaled to 2436.33 A^3!
    s_b2 = (2436.330003077836 / v_rhom_raw) ** (1.0 / 3.0)
    a_b2, c_b2 = 7.007 * s_b2, 70.07 * s_b2
    cx0 = c_b2 * math.cos(al60)
    cx1 = c_b2 * (math.cos(al60) - math.cos(al60)**2) / math.sin(al60)
    cx2 = math.sqrt(c_b2**2 - cx0**2 - cx1**2)
    cell_b2 = np.array([[a_b2, 0, 0], [a_b2 * math.cos(al60), a_b2 * math.sin(al60), 0], [cx0, cx1, cx2]])
    k_b2_331u = k_grid_stats(cell_b2, (3, 3, 1), (0, 0, 0))
    k_b2_441u = k_grid_stats(cell_b2, (4, 4, 1), (0, 0, 0))

    rows = [
        ("comp1/doped 2x2x2 shifted (HA L125)", k_comp1_222s, 4),
        ("comp1/doped 2x2x2 unshifted (ref)",   k_comp1_222u, None),
        ("comp1/doped 3x3x3 unshifted (HA ⑤)",  k_comp1_333u, None),
        ("comp1/doped 3x3x3 shifted (HA ⑤)",    k_comp1_333s, None),
        ("Li2S mp-1153 4x4x4 unshifted (b2o3)", k_li2s_444u, ref_map["Li2S_mp-1153"]["nk"]),
        ("Li2S mp-1153 4x4x4 shifted (check)",  k_li2s_444s, None),
        ("Li3PS4 mp-985583 3x2x2 unshifted",    k_lps_322u, ref_map["Li3PS4_mp-985583"]["nk"]),
        ("b2o3 doped 3x3x1 unshifted (k_main)", k_b2_331u, b2_read["relaxed"][0]["nk"]),
        ("b2o3 doped 4x4x1 unshifted (kprobe)", k_b2_441u, b2_verdict["kprobe"]["rows"][0]["nk"]),
    ]
    for name, st, obs_nk in rows:
        match_str = "" if obs_nk is None else f" [b2o3 obs nk={obs_nk}: {'EXACT MATCH' if obs_nk==st['nk_nosym_TR'] else 'MISMATCH'}]"
        print(f"  {name:38s}: nk={st['nk_nosym_TR']:2d} (trim={st['n_trim']}), k*L={st['kL_A']}, k*d={st['kd_A']}, dk={st['dk_invA']} 1/A{match_str}")

    print("\n=== 3. REPO CIF CELL VOLUMES vs DFT RELAXED VOLUMES (vc-relax / fixed-cell CHECK!) ===")
    print(f"  li3ps4_mp-985583.cif: a={cif_lps['_cell_length_a']:.5f}, b={cif_lps['_cell_length_b']:.5f}, c={cif_lps['_cell_length_c']:.5f} A, "
          f"V_cif={cif_lps['computed_volume']:.4f} A^3 ({cif_lps['computed_volume']/4:.4f}/fu) vs b2o3 vc-relax V={ref_map['Li3PS4_mp-985583']['V_A3']:.4f} A^3 "
          f"(diff={(ref_map['Li3PS4_mp-985583']['V_A3']/cif_lps['computed_volume']-1)*100:+.2f}%)")
    cif_l7 = parse_cif_cell(os.path.join(BASE, "db/structures/li7ps6_mp-1211324_Pna21.cif"))
    print(f"  li7ps6_mp-1211324_Pna21.cif: a={cif_l7['_cell_length_a']:.5f}, b={cif_l7['_cell_length_b']:.5f}, c={cif_l7['_cell_length_c']:.5f} A, "
          f"V_cif={cif_l7['computed_volume']:.4f} A^3, Z={cif_l7['Z']}, formula='{cif_l7['formula']}'")
    V_comp1 = a_comp1 ** 3
    V_l7_4fu = cif_l7["computed_volume"] if cif_l7["computed_volume"] > 700 else cif_l7["computed_volume"] * 4
    dV_l7 = V_l7_4fu - V_comp1
    print(f"  Li7PS6 4 f.u. MP PBE volume ({V_l7_4fu:.2f} A^3) vs comp1 fixed cell ({V_comp1:.2f} A^3): dV = {dV_l7:+.2f} A^3 ({dV_l7/V_comp1*100:+.2f}%)")
    print(f"    -> Estimated pressure of 56-atom Li7PS6 forced into comp1 cell: P ~ {21.7*dV_l7/V_comp1:+.2f} .. {32.5*dV_l7/V_comp1:+.2f} GPa")
    # Also check: what is dV for raw li3ps4_mp-985583.cif vs b2o3 vc-relax?
    dV_lps_pct = (ref_map["Li3PS4_mp-985583"]["V_A3"] / cif_lps["computed_volume"] - 1.0) * 100.0
    print(f"    -> If shaken beta-Li3PS4 (L127) uses raw MP CIF cell instead of b2o3 vc-relax cell (no vc-relax!), dV = {dV_lps_pct:+.2f}% -> P ~ {25.0*dV_lps_pct/100:+.2f} GPa!")

    print("\n=== 4. CROSS-REFERENCE VERIFICATION (L16-18, L61, L256, L638) ===")
    # Check B2O3 closed
    print(f"  b2o3_site_dft_closed (L16): verdict='{b2_closed['1_확정']['판정']}', D_eV_per_B={b2_closed['1_확정']['D_eV_per_B']}, sign='{b2_closed['1_확정']['부호']}'")
    # Check exact arithmetic of b2o3 D_k331 from stage2_read!
    E_BP = [r["E_eV"] for r in b2_read["relaxed"] if r["name"] == "BMP_00_OB"][0]
    E_BLi = [r["E_eV"] for r in b2_read["relaxed"] if r["name"] == "BMLi_01_OB"][0]
    E_Li2S = b2_read["reference_used"]["E_eV_per_fu"]["Li2S"]
    E_Li3PS4 = b2_read["reference_used"]["E_eV_per_fu"]["Li3PS4"]
    # Reaction: [B-Li] + 8 Li2S -> [B-P] + 2 Li3PS4 (for 2 B!) -> D per B = ([E(B-P) + 2 E(Li3PS4)] - [E(B-Li) + 8 E(Li2S)]) / 2
    D_b2o3_recalc = ((E_BP + 2 * E_Li3PS4) - (E_BLi + 8 * E_Li2S)) / 2.0
    print(f"  Recomputed b2o3 D_eV_per_B = {D_b2o3_recalc:.12f} (reported {b2_read['D_k331'][0]['D_eV_per_B']:.12f}, diff={abs(D_b2o3_recalc - b2_read['D_k331'][0]['D_eV_per_B']):.2e})")
    # Check Nd closed & readout
    print(f"  nd_q123_closed (L17): Q1='{nd_closed['2_허용_서술_이대로만']['Q1_자리']}'")
    print(f"  ndo_site_dft_v0_readout: dG_site = {nd_read['dopants']['Nd']['dG_site_eV_per_dopant']:+.6f} eV/Nd, refs Li2S={nd_read['refs_eV_per_fu']['Li2S']:.10f} (identical to b2o3 to {abs(nd_read['refs_eV_per_fu']['Li2S']-E_Li2S):.2e} eV!), Li3PS4={nd_read['refs_eV_per_fu']['Li3PS4']:.10f} (diff from b2o3={nd_read['refs_eV_per_fu']['Li3PS4']-E_Li3PS4:+.6f} eV)")
    # Check L638 arithmetic: Nd 0 K (+0.49 eV) + (-0.18 temp - 0.25 func = -0.43 eV) = +0.06 eV!
    nd_shifted = nd_read["dopants"]["Nd"]["dG_site_eV_per_dopant"] - 0.18 - 0.25
    print(f"  L638 check: Nd 0K (+{nd_read['dopants']['Nd']['dG_site_eV_per_dopant']:.3f} eV) + (-0.18 temp - 0.25 func) = {nd_shifted:+.3f} eV (near 0, inside ③; caveat: Nd was Nd2O3+LPSCl1.6 at x=0.40, NOT pure Li6PS5Cl!)")
    # Check Y prior
    print(f"  y_site_preference_dft (L18): delta_G_per_Y = {y_pref['3_계산']['값']['delta_G_per_Y_eV']:+.4f} eV/Y (LPSC-YO, with O!)")
    # Check reaction sign consistency across B, Nd, Y, HA:
    # HA L61: D(M) = E(M_P) + E(Li3PS4) - E(M_Li) - 4*E(Li2S), D > 0 => Li site lower
    # B2O3: D = [E(B-P) + 2*E(Li3PS4) - E(B-Li) - 8*E(Li2S)] / 2, D < 0 => P site lower (identical sign!)
    # Nd: dG = [E(MP) - E(MLi) + 2*E(Li3PS4) - 8*E(Li2S)] / 2 = +0.49 => Li site lower (identical sign!)
    # Y: dG = [E(P_4b) - E(Li_24g) + 2*E(Li3PS4) - 8*E(Li2S)] / 2 = +1.878 => Li site lower (identical sign!)
    print("  Reaction & sign consistency across HA / B / Nd / Y: ALL IDENTICAL (D = E(M_P) + E(Li3PS4) - E(M_Li) - 4*E(Li2S) per M; D > 0 => Li-site favored).")

    # Check if any repo JSON mentions GBRV pseudopotential filenames for Zn, Ge, Al, Ga, In, Y, La
    print("\n=== 5. PSEUDOPOTENTIAL VERSION CHECK (GBRV v1.4 CLAIM IN L126) ===")
    pp_hits = set()
    for root, _, files in os.walk(os.path.join(BASE, "db/properties")):
        for fn in files:
            if not fn.endswith(".json"):
                continue
            fp = os.path.join(root, fn)
            try:
                txt = open(fp, errors="ignore").read()
            except Exception:
                continue
            for m in re.findall(r"[A-Za-z0-9_.-]+\.UPF", txt):
                pp_hits.add(m)
    print(f"  All UPF filenames referenced anywhere in db/properties/*.json ({len(pp_hits)}):")
    for u in sorted(pp_hits):
        print(f"    {u}")

    out = {
        "k_grids": {name: st for name, st, _ in rows},
        "li3ps4_cif_vs_vcrelax": {
            "V_cif": round(cif_lps["computed_volume"], 4),
            "V_b2o3_vcrelax": round(ref_map["Li3PS4_mp-985583"]["V_A3"], 4),
            "dV_pct": round(dV_lps_pct, 3),
        },
        "li7ps6_cif_vs_comp1": {
            "V_cif_4fu": round(V_l7_4fu, 4),
            "V_comp1": round(V_comp1, 4),
            "dV_A3": round(dV_l7, 3),
            "dV_pct": round(dV_l7 / V_comp1 * 100.0, 3),
        },
        "cross_refs": {
            "b2o3_D_eV_per_B": round(D_b2o3_recalc, 6),
            "nd_D_eV_per_Nd": round(nd_read["dopants"]["Nd"]["dG_site_eV_per_dopant"], 6),
            "nd_plus_temp_func_eV": round(nd_shifted, 4),
            "y_D_eV_per_Y": round(y_pref["3_계산"]["값"]["delta_G_per_Y_eV"], 4),
        },
        "upf_files_in_repo": sorted(pp_hits),
    }
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved JSON summary to {OUT_JSON}")


if __name__ == "__main__":
    main()
