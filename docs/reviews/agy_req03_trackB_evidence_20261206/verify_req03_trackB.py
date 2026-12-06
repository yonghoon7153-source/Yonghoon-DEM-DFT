#!/usr/bin/env python3
"""
Independent zero-simulation verification & counterexample suite for
REQ03B-1206 (`docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md`).

Pure Python 3 standard library only (no external packages, no network calls,
no simulation steps). Reads repository files via repo-relative paths and
`canepa_li6ps5cl_snapshot.json` (extracted read-only from public GitHub
`caneparesearch/project_grainboundary` @ 1497dd208fdd9e831c1078c0c6b73499a2417a49).
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

EV_A2_TO_JM2 = 16.02176634


def solve_linear_3x3(A: list[list[float]], b: list[float]) -> list[float]:
    """Solve 3x3 linear system Ax = b via Gaussian elimination with pivoting."""
    M = [row[:] + [rhs] for row, rhs in zip(A, b)]
    for col in range(3):
        piv = max(range(col, 3), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        div = M[col][col]
        for j in range(col, 4):
            M[col][j] /= div
        for r in range(3):
            if r != col:
                fac = M[r][col]
                for j in range(col, 4):
                    M[r][j] -= fac * M[col][j]
    return [M[i][3] for i in range(3)]


def main() -> None:
    here = Path(__file__).resolve().parent
    repo = here.parents[2]

    draft_path = repo / "docs" / "reviews" / "w_ad_req03_trackB_prereg_draft_20261206.md"
    b3_script_path = repo / "scripts" / "carbon_peel_twosphere_b3_bpm.py"
    b3_json_path = (
        repo
        / "docs"
        / "reviews"
        / "dft_carbon_peel_front_20261130"
        / "stepB3_lammps_bpm_summary.json"
    )
    snap_path = here / "canepa_li6ps5cl_snapshot.json"

    draft_text = draft_path.read_text(encoding="utf-8")
    b3_code = b3_script_path.read_text(encoding="utf-8")
    b3_summary = json.loads(b3_json_path.read_text(encoding="utf-8"))
    snap = json.loads(snap_path.read_text(encoding="utf-8"))

    print("=========================================================================")
    print("AGY INDEPENDENT VERIFICATION SUITE — REQ03B-1206 (0 simulation steps)")
    print("=========================================================================")
    print(f"Draft lines      : {len(draft_text.splitlines())}")
    print(f"B3 script lines  : {len(b3_code.splitlines())}")
    print(f"B3 summary cases : {len(b3_summary)}")
    print(
        f"Canepa snapshot  : {snap['source_repo']} @ {snap['source_commit_sha'][:12]} "
        f"({snap['n_gb_json']} GB JSONs, {snap['n_gb_cif_present']} GB CIFs)"
    )

    # -------------------------------------------------------------------------
    # SECTION 1: XIE 2024 CRYSTALLOGRAPHY, DISORDER, ISIF, AND CHEMICAL POTENTIALS
    # -------------------------------------------------------------------------
    print("\n[SECTION 1] XIE 2024 TABLE S3 / S4 + PUBLIC REPO CRYSTALLOGRAPHY AUDIT")
    draft_claimed_csl = {
        "110": ("Sigma1", 0.00),
        "010": ("Sigma1", 0.00),
        "111": ("Sigma3", 60.00),
        "02-1": ("Sigma5", 36.87),
        "130": ("Sigma5", 36.87),
        "230": ("Sigma13", 22.62),
        "320": ("Sigma13", 22.62),
        "11-1": ("Sigma3", 60.00),
        "20-1": ("Sigma5", 36.87),
    }

    s3_entries = [e for e in snap["entries"] if e["table_s3"] is not None]
    assert len(s3_entries) == 11, f"Expected 11 Table S3 entries, got {len(s3_entries)}"

    print(
        f"{'name':10s} {'env':6s} {'sig_J':5s} {'gam_J':5s} {'2g-s':5s} {'tabW':4s} "
        f"{'dA%':6s} {'W_Agb':5s} | {'draft_CSL':14s} -> {'TRUE_cub':10s} {'TRUE_CSL':14s} "
        f"{'th_GB':5s} {'C2z':5s} {'Mir':5s} {'Id':5s}"
    )
    mismatched_planes = set()
    mismatched_sigma = set()
    stoich_high_angle = 0
    w_all = []
    w_stoich = []
    for e in s3_entries:
        sig_j = e["sigma_eV_A2"] * EV_A2_TO_JM2
        gam_j = e["gamma_eV_A2"] * EV_A2_TO_JM2
        w_dup = 2.0 * gam_j - sig_j
        tab = e["table_s3"]
        dA_pct = (e["area_gb_A2"] - e["area_slab_A2"]) / e["area_slab_A2"] * 100.0
        w_agb = (
            (2.0 * e["final_energy_slab_eV"] - e["final_energy_gb_eV"])
            / (2.0 * e["area_gb_A2"])
            * EV_A2_TO_JM2
        )
        assert abs(round(sig_j, 2) - tab["sigma_tab"]) <= 0.011
        assert abs(round(gam_j, 2) - tab["gamma_tab"]) <= 0.011
        assert abs(round(w_dup, 2) - tab["W_ad_tab"]) <= 0.011
        w_all.append(tab["W_ad_tab"])
        if tab["env"] == "stoich":
            w_stoich.append(tab["W_ad_tab"])
            if e["true_cubic_sigma_csl"] != 1:
                stoich_high_angle += 1

        xm = e["xie_miller"]
        d_sig, d_th = draft_claimed_csl[xm]
        t_fam = tuple(e["true_cubic_family"])
        t_sig = f"Sigma{e['true_cubic_sigma_csl']}"
        t_th = e["true_cubic_theta_deg"]
        draft_fam = tuple(sorted(abs(int(x)) for x in re.findall(r"-?\d", xm)))
        if t_fam != draft_fam:
            mismatched_planes.add(xm)
        if t_sig != d_sig:
            mismatched_sigma.add(xm)
        rmsd = e["ps4_lo_hi_rmsd"]
        print(
            f"{e['name']:10s} {tab['env']:6s} {sig_j:5.3f} {gam_j:5.3f} {w_dup:5.3f} {tab['W_ad_tab']:4.2f} "
            f"{dA_pct:+5.1f}% {w_agb:5.3f} | {d_sig:7s}({d_th:5.2f}) -> "
            f"{str(t_fam):10s} {t_sig:7s}({t_th:5.2f}) "
            f"{e['gb_P_misorientation_deg']:5.2f} {rmsd['C2z']:5.3f} {rmsd['Mirror_xy']:5.3f} {rmsd['Identity']:5.3f}"
        )

    print(
        f"Table S3 summary: n={len(w_all)}, range=[{min(w_all):.2f}, {max(w_all):.2f}] J/m^2, "
        f"mean_11={sum(w_all)/len(w_all):.6f} (draft 0.477), "
        f"stoich={sorted(w_stoich)}, mean_stoich={sum(w_stoich)/len(w_stoich):.6f} (draft 0.317)"
    )
    print(
        f"P1-01 CHECK: Cubic plane family mismatched = {len(mismatched_planes)}/9 {sorted(mismatched_planes)}; "
        f"CSL Sigma/theta mismatched = {len(mismatched_sigma)}/9 {sorted(mismatched_sigma)}"
    )
    print(
        f"P1-01 CHECK: High-angle (Sigma>1) entries among 3 stoichiometric GBs = "
        f"{stoich_high_angle}/3 (ALL 3 stoichiometric GBs are cubic Sigma1, theta ~ 0 deg!)"
    )

    # Confirm 111_0.45 direct geometry (PS4 |cos(theta_z)|, dz_P, A/P_layer)
    e111 = next(e for e in snap["entries"] if e["name"] == "111_0.45")
    e010 = next(e for e in snap["entries"] if e["name"] == "010_0.25")
    e110 = next(e for e in snap["entries"] if e["name"] == "110_0.47")
    e11m1_r = next(e for e in snap["entries"] if e["name"] == "11-1_0.35")
    e11m1_p = next(e for e in snap["entries"] if e["name"] == "11-1_0.48")
    print(
        "Direct PS4 |cos(theta_z)| proof (ideal cubic {100}=[0.577]*4, "
        "{110}=[0,0,0.816,0.816], {111}=[0.333,0.333,0.333,1.000]):"
    )
    for label, e in [
        ("Xie 111_0.45 (W=0.11, stoich)", e111),
        ("Xie 010_0.25 (W=0.28, stoich)", e010),
        ("Xie 110_0.47 (W=0.56, stoich)", e110),
        ("Xie 11-1_0.48 (W=0.67, S_poor)", e11m1_p),
    ]:
        print(
            f"  {label:32s}: |cos|={e['ps4_abs_cos_theta_z']}, "
            f"dz_P={e['dz_P_A']} A, A/P={e['area_per_P_layer_A2']} A^2, "
            f"Cl(4a,4c)={e['cl_4a_4c_interior']}, S_free(4a,4c)={e['s_free_4a_4c_interior']}"
        )

    # Check disorder & INCAR across all 24 structures
    all_cl_4c = sum(e["cl_4a_4c_interior"][1] for e in snap["entries"])
    all_sf_4a = sum(e["s_free_4a_4c_interior"][0] for e in snap["entries"])
    all_vdw = {e["incar_summary"]["LUSE_VDW"] for e in snap["entries"]}
    all_isif = {(e["incar_summary"]["ISIF_gb"], e["incar_summary"]["ISIF_slab"]) for e in snap["entries"]}
    all_occs = {o for e in snap["entries"] for o in e["occupancies"]}
    max_c2z_rmsd = max(e["ps4_lo_hi_rmsd"]["C2z"] for e in snap["entries"])
    min_mir_rmsd = min(e["ps4_lo_hi_rmsd"]["Mirror_xy"] for e in snap["entries"])
    print(
        f"All 24 JSONs: Cl@4c_count={all_cl_4c}, S_free@4a_count={all_sf_4a} (100% ordered Cl@4a/S@4c), "
        f"occs={all_occs}, LUSE_VDW={all_vdw}, ISIF(gb,slab)={all_isif}"
    )
    print(
        f"All 24 JSONs symmetry op: max PS4 RMSD(C2z)={max_c2z_rmsd:.4f} vs "
        f"min PS4 RMSD(Mirror_xy)={min_mir_rmsd:.4f} -> pure 180-deg twist (C2z), NOT mirror!"
    )

    # Check I5 Xie vs Pustorino realignment on matched cubic planes
    xie_cub110_2g = 2.0 * e111["gamma_eV_A2"] * EV_A2_TO_JM2
    xie_cub100_2g = 2.0 * e110["gamma_eV_A2"] * EV_A2_TO_JM2
    print(
        f"I5 plane-matched check: cubic {{110}} Xie(111_0.45) 2g={xie_cub110_2g:.3f} vs "
        f"Pustorino (110) 0.37 (ratio={xie_cub110_2g/0.37:.2f}x, NOT 2.0x!); "
        f"cubic {{100}} Xie(110_0.47) 2g={xie_cub100_2g:.3f} vs Pustorino (100) pair 0.47-0.53 "
        f"(ratio={xie_cub100_2g/0.47:.2f}-{xie_cub100_2g/0.53:.2f}x)"
    )

    # Solve exact chemical potentials (mu_Li3PS4, mu_Li2S, mu_LiCl) from stoichiometric + 2 non-stoich
    ebulk_vals = []
    for e in [e010, e110, e111]:
        m = re.match(r"\(Li3PS4\)([\d.]+)\(Li2S\)([\d.]+)\(LiCl\)([\d.]+)", e["formula_gb"])
        n_fu = float(m.group(1))
        eb = (e["final_energy_gb_eV"] - 2.0 * e["area_gb_A2"] * e["sigma_eV_A2"]) / n_fu
        ebulk_vals.append(eb)
    E_bulk = sum(ebulk_vals) / len(ebulk_vals)
    print(f"Implied E_bulk(Li6PS5Cl) from 3 stoich GBs = {[round(x, 6) for x in ebulk_vals]} eV/f.u.")

    def parse_abc(formula: str) -> tuple[float, float, float]:
        m = re.match(r"\(Li3PS4\)([\d.]+)\(Li2S\)([\d.]+)\(LiCl\)([\d.]+)", formula)
        assert m is not None
        return float(m.group(1)), float(m.group(2)), float(m.group(3))

    def get_mu(name1: str, name2: str) -> list[float]:
        e1 = next(e for e in snap["entries"] if e["name"] == name1)
        e2 = next(e for e in snap["entries"] if e["name"] == name2)
        a1, b1, c1 = parse_abc(e1["formula_gb"])
        a2, b2, c2 = parse_abc(e2["formula_gb"])
        rhs1 = e1["final_energy_gb_eV"] - 2.0 * e1["area_gb_A2"] * e1["sigma_eV_A2"]
        rhs2 = e2["final_energy_gb_eV"] - 2.0 * e2["area_gb_A2"] * e2["sigma_eV_A2"]
        return solve_linear_3x3([[1.0, 1.0, 1.0], [a1, b1, c1], [a2, b2, c2]], [E_bulk, rhs1, rhs2])

    mu_poor = get_mu("02-1_0.22", "11-1_0.48")
    mu_rich = get_mu("11-1_0.35", "20-1_0.13")
    # Cross-check mu_rich against 130_0.14 (independent 3rd S-rich structure)
    e130r = next(x for x in snap["entries"] if x["name"] == "130_0.14")
    a130, b130, c130 = parse_abc(e130r["formula_gb"])
    sig_130r_check = (e130r["final_energy_gb_eV"] - (a130*mu_rich[0] + b130*mu_rich[1] + c130*mu_rich[2])) / (2.0 * e130r["area_gb_A2"]) * EV_A2_TO_JM2
    res_130r = abs(sig_130r_check - e130r["sigma_eV_A2"] * EV_A2_TO_JM2)
    assert res_130r < 1e-5, f"Residual too large: {res_130r}"
    print(f"Solved mu_poor (Li3PS4, Li2S, LiCl) = {[round(x, 6) for x in mu_poor]} eV (sum={sum(mu_poor):.6f})")
    print(f"Solved mu_rich (Li3PS4, Li2S, LiCl) = {[round(x, 6) for x in mu_rich]} eV (sum={sum(mu_rich):.6f}, 130_0.14 residual={res_130r:.2e})")

    # Verify Q13 root cause on 11-1_0.35 and 11-1_0.48
    for nm in ("11-1_0.35", "11-1_0.48", "130_0.14", "130_0.04"):
        e = next(x for x in snap["entries"] if x["name"] == nm)
        a, b, c = parse_abc(e["formula_gb"])
        sp = (e["final_energy_gb_eV"] - (a * mu_poor[0] + b * mu_poor[1] + c * mu_poor[2])) / (2.0 * e["area_gb_A2"]) * EV_A2_TO_JM2
        sr = (e["final_energy_gb_eV"] - (a * mu_rich[0] + b * mu_rich[1] + c * mu_rich[2])) / (2.0 * e["area_gb_A2"]) * EV_A2_TO_JM2
        w_dup = (2.0 * e["gamma_eV_A2"] - e["sigma_eV_A2"]) * EV_A2_TO_JM2
        print(f"  {nm:10s}: JSON_sig={e['sigma_eV_A2']*EV_A2_TO_JM2:.3f}, sig(S_poor)={sp:.3f}, sig(S_rich)={sr:.3f}, W_ad={w_dup:.3f} J/m^2")

    # Xie Table S4 K_Ic verification
    E_xie, nu_xie = 22.1e9, 0.37
    K_gb_half = math.sqrt((0.5 * E_xie) * 0.11 / (1.0 - nu_xie**2)) / 1e6
    K_gb_full = math.sqrt(E_xie * 0.11 / (1.0 - nu_xie**2)) / 1e6
    K_bulk = math.sqrt(E_xie * 0.43 / (1.0 - nu_xie**2)) / 1e6
    print(
        f"Xie Table S4 (E=22.1 GPa PBEsol, nu=0.37): K_Ic(GB, E/2)={K_gb_half:.5f} (tab 0.038), "
        f"K_Ic(GB, E)={K_gb_full:.5f}, K_Ic(bulk)={K_bulk:.5f} (tab 0.105)"
    )

    # -------------------------------------------------------------------------
    # SECTION 2: MAPPING EQUATIONS (§2-2, §2-3, §5-3) + UNITS + CONTROLS
    # -------------------------------------------------------------------------
    print("\n[SECTION 2] MAPPING EQUATIONS, UNITS, REPRESENTATIVE TABLE & CONTROLS")
    E = 22.06e9
    nu = 0.356
    Estar = E / (2.0 * (1.0 - nu**2))
    print(f"E = 22.06 GPa, nu = 0.356 -> E* = {Estar/1e9:.6f} GPa (draft 12.63)")
    Ws = [0.11, 0.28, 0.43, 0.56, 1.02]
    for a_um in [0.10, 0.25, 0.50]:
        a = a_um * 1e-6
        Ab = math.pi * a**2
        Kn_si = 2.0 * Estar / (math.pi * a)
        Kn_MPa_nm = Kn_si * 1e-15
        row_s = []
        for W in Ws:
            T_MPa = math.sqrt(2.0 * Kn_MPa_nm * (1000.0 * W))
            dc_nm = T_MPa / Kn_MPa_nm
            assert abs(T_MPa - math.sqrt(2.0 * Kn_si * W) / 1e6) < 1e-12
            row_s.append(f"{T_MPa:.1f}/{dc_nm:.2f}")
        print(f"  a={a_um:.2f} um | Ab={Ab*1e12:.4f} um^2 | Kn={Kn_MPa_nm:.2f} MPa/nm | T/dc={row_s}")

    # PBE-D3 (27.4, 0.37) scaling
    E2, nu2 = 27.4e9, 0.37
    Estar2 = E2 / (2.0 * (1.0 - nu2**2))
    r_Kn = Estar2 / Estar
    r_T = math.sqrt(r_Kn)
    Kn2 = 2.0 * Estar2 / (math.pi * 0.25e-6) * 1e-15
    T2 = math.sqrt(2.0 * Kn2 * 430.0)
    print(f"PBE-D3 scaling: Kn x{r_Kn:.4f} (1.257), T x{r_T:.4f} (1.121); a=0.25 W=0.43 -> {Kn2:.2f} MPa/nm, {T2:.1f} MPa")

    # Micro unit conversion example (a=0.25, W=0.43, R=0.5, rho=1.64)
    a_ex = 0.25e-6
    Ab_ex = math.pi * a_ex**2
    kr_ex = 2.0 * Estar * a_ex  # N/m
    Kn_ex = kr_ex / Ab_ex
    T_ex = math.sqrt(2.0 * Kn_ex * 0.43)
    frc_ex = T_ex * Ab_ex
    uc_ex = frc_ex / kr_ex
    Eb_ex = 0.43 * Ab_ex
    R_ex = 0.5e-6
    rho_ex = 1640.0  # kg/m^3
    m_ex = (4.0 / 3.0) * math.pi * R_ex**3 * rho_ex
    print(
        f"Micro ex: Ab={Ab_ex*1e12:.5f} um^2, kr={kr_ex*1e3:.4e} pg/us^2, "
        f"frc={frc_ex*1e9:.4e} nN, uc={uc_ex*1e6:.4e} um, Eb={Eb_ex*1e15:.2f} fJ, m={m_ex*1e15:.4f} pg"
    )

    # LEFM external circular crack check via Irwin compliance G = (P^2/2) dC/dA
    # C(a) = 1/(2 E* a) => dC/da = -1/(2 E* a^2), dA_crack/da = -2 pi a => G = P^2 / (8 pi E* a^3)
    # T_c = P_c / (pi a^2) = sqrt(8 E* W / (pi a)) = sqrt(2) * sqrt(4 E* W / (pi a)) = sqrt(2) * T_n_max^DEM
    T_lefm = math.sqrt(8.0 * Estar * 0.43 / (math.pi * a_ex))
    U_lefm = 0.5 * (T_lefm * Ab_ex) ** 2 / kr_ex
    print(f"LEFM ratio: T_lefm/T_energy = {T_lefm/T_ex:.6f} (sqrt(2)={math.sqrt(2):.6f}), U_lefm/(W*Ab) = {U_lefm/Eb_ex:.6f}")

    # Mindlin ks/kr & GB 1 nm compliance
    ks_kr = 2.0 * (1.0 - nu) / (2.0 - nu)
    c_gb_pct = (2.0 * 1.0) / (math.pi * 250.0 * (1.0 - nu**2)) * 100.0
    print(f"Mindlin ks/kr = {ks_kr:.6f} (0.783), u_sc/u_c = {1/ks_kr:.6f} (1.276), GB 1nm E/2 compliance = {c_gb_pct:.4f}% (0.29%)")

    # C-mean Jensen inequality gap & A2+ solid angle
    w_mean_st = (0.56 + 0.11 + 0.28) / 3.0
    sqrt_w_mean = (math.sqrt(0.56) + math.sqrt(0.11) + math.sqrt(0.28)) / 3.0
    jensen_pct = (math.sqrt(w_mean_st) / sqrt_w_mean - 1.0) * 100.0
    cone30_pct = (1.0 - math.cos(math.radians(30.0))) * 100.0
    cone60_pct = math.cos(math.radians(60.0)) * 100.0
    print(
        f"Control checks: C-mean Jensen gap (sqrt(E[W])/E[sqrt(W)] - 1) = +{jensen_pct:.2f}%; "
        f"A2+ cone(<30 deg)={cone30_pct:.1f}% vs 33.3% {{111}} share, A2- (>60 deg)={cone60_pct:.1f}%"
    )

    # -------------------------------------------------------------------------
    # SECTION 3: KIM2024 DUPRE EXCLUSION & SONG 2025 TARGET CHECK
    # -------------------------------------------------------------------------
    print("\n[SECTION 3] KIM2024 EXCLUSION & SONG 2025 TARGET CHECK")
    kim_min, kim_max = 1.35, 3.1
    xie_sig_min, xie_sig_max = 0.09, 0.54
    xie_2g_max = 2.0 * 0.66
    print(
        f"kim2024/Xie sigma ratio = {kim_min/xie_sig_max:.2f}x - {kim_max/xie_sig_min:.2f}x (draft 2.5-34x); "
        f"max Dupre W = {xie_2g_max:.2f} - {kim_min:.2f} = {xie_2g_max - kim_min:+.2f} J/m^2 (< 0 everywhere)"
    )
    Gc_ps = (0.17e6) ** 2 / 4.7e9
    Gc_pe = (0.17e6) ** 2 * (1.0 - 0.37**2) / 4.7e9
    K_wrong = math.sqrt(E * 6.15 / (1.0 - nu**2)) / 1e6
    print(
        f"Song 2025: Gc(p-stress)={Gc_ps:.4f} (6.15), Gc(p-strain, nu=0.37)={Gc_pe:.4f} (5.31); "
        f"wrongly pairing Gc=6.15 with crystal E=22.06 -> K_Ic={K_wrong:.3f} MPa*m^0.5 ({K_wrong/0.17:.2f}x Song 0.17)"
    )

    # -------------------------------------------------------------------------
    # SECTION 4: B3 CODE AUDIT & §5 TWO-SPHERE GATE COUNTEREXAMPLES (P1-02, P2-04)
    # -------------------------------------------------------------------------
    print("\n[SECTION 4] TWO-SPHERE B3 BENCHMARK & §5 GATE COUNTEREXAMPLES")
    b3_map = {x["case_id"]: x for x in b3_summary}
    for cid, n_steps in [("B3_1_tension_nosmooth", 1000), ("B3_6_tension_v0p5", 2000)]:
        delta = 1.5 / n_steps
        nb = int(math.floor(1.0 / delta))
        f_pred = nb * delta
        w_pred = f_pred**2
        f_meas = b3_map[cid]["F_max_ratio"]
        w_meas = b3_map[cid]["W_break_ratio"]
        print(
            f"  {cid}: nb={nb}, F_pred={f_pred:.15f} vs meas={f_meas:.15f} (|err|={abs(f_pred-f_meas):.2e}), "
            f"W_pred={w_pred:.15f} vs meas={w_meas:.15f} (|err|={abs(w_pred-w_meas):.2e})"
        )
        assert abs(f_pred - f_meas) < 1e-13 and abs(w_pred - w_meas) < 1e-13

    # T4 rounding check
    d4 = 1.5 / 3001
    nb4 = int(math.floor(1.0 / d4))
    f4_exact = nb4 * d4
    w4_exact = f4_exact**2
    print(
        f"  T4 (3001 steps): exact F={f4_exact:.12f} (prose 0.999667, diff={abs(f4_exact-0.999667):.2e} > 1e-9), "
        f"exact W={w4_exact:.12f} (prose 0.999334, diff={abs(w4_exact-0.999334):.2e} > 1e-9)"
    )

    # B3_4 global-vs-local coordinate frame artifact (lines 293-295 of carbon_peel_twosphere_b3_bpm.py)
    assert "fr_last = -last[4]" in b3_code and "fs_last = -last[3]" in b3_code
    b3_4 = b3_map["B3_4_combined_tension_shear"]
    b3_4_proj = 0.5 * (100.0 / 50.0) * (0.4995 / 200.4995)  # (fr/fsc) * sin(alpha)
    print(
        f"  B3_4 global-frame artifact: meas B={b3_4['F_max_ratio']:.6f} (>1!), "
        f"fr*sin(alpha)/fsc = +{b3_4_proj:.5f} (0.49950 + {b3_4_proj:.5f} = {0.49950+b3_4_proj:.5f} vs JSON fs/fsc=0.50199)"
    )
    # T5 (a=0.25, W=0.43, r_s=1)
    uc_nm = uc_ex * 1e9
    usc_nm = uc_nm / ks_kr
    r0_go_nm = 2.0 * math.sqrt(500.0**2 - 250.0**2)
    t5_quad = (0.5 * usc_nm) ** 2 / (2.0 * r0_go_nm * uc_nm)
    t5_proj = 0.5 * 1.0 * (0.5 * usc_nm / r0_go_nm)
    print(
        f"  T5 (r0=866.0 nm): quad dr/uc = {t5_quad:.5e} (draft 1.2e-3), "
        f"global fx proj fr*sin(a)/fsc = {t5_proj:.5e} (larger than quad term!)"
    )

    # P1-02 Counterexample A: T8 free oscillation period (m vs m_red)
    m_red = 0.5 * m_ex
    T_mred_ns = 2.0 * math.pi * math.sqrt(m_red / kr_ex) * 1e9
    T_m1_ns = 2.0 * math.pi * math.sqrt(m_ex / kr_ex) * 1e9
    rel_err_t8 = (T_m1_ns / T_mred_ns - 1.0) * 100.0
    print(
        f"  P1-02A (T8 period): ONLY particle 2 free -> T = 2pi*sqrt(m/kr) = {T_m1_ns:.4f} ns "
        f"vs draft 2pi*sqrt(m_red/kr) = {T_mred_ns:.4f} ns (error = +{rel_err_t8:.2f}% >> +/-1% gate -> FAIL!)"
    )

    # P1-02 Counterexample B: T3 (a=0.5) vs T7 (a >= R rejected at R=0.5)
    has_a_lt_R = "a < R" in draft_text
    has_t3_05 = "a 0.1 · 0.5" in draft_text
    has_t7_ge = "a ≥ R" in draft_text
    r0_at_05 = 2.0 * math.sqrt(max(0.0, 0.5**2 - 0.5**2))
    print(
        f"  P1-02B (T3 vs T7): draft has ('a < R'={has_a_lt_R}, T3 'a 0.1 · 0.5'={has_t3_05}, "
        f"T7 'a >= R'={has_t7_ge}) at R=0.5 um; r0(a=R)={r0_at_05:.1f} um -> mutually unsatisfiable!"
    )

    # -------------------------------------------------------------------------
    # SECTION 5: G-E DOUBLE-COUNTING & SPRINGBACK (P1-03) + G-O GEOMETRY (P2-02)
    # -------------------------------------------------------------------------
    print("\n[SECTION 5] G-E STIFFNESS/SPRINGBACK (P1-03) & G-O MECHANICS (P2-02)")
    # G-E: overlay/pair yes + Hertz + BPM => k_total = 2E*a + 2E*a = 4E*a = 2x k_phys
    Rstar = 0.25e-6
    n_p_rcp = 0.64 / ((4.0 / 3.0) * math.pi * (0.5e-6) ** 3)
    print("  P1-03A (G-E stiffness): overlay/pair yes -> dF/dr = k_Hertz(2E*a) + k_bond(2E*a) = 4E*a = 2.00x physical!")
    for P_MPa in [100, 220, 400]:
        Fc = (P_MPa * 1e6) / (n_p_rcp * 6.0 * 1.0e-6 / 6.0)
        a_H = (3.0 * Fc * Rstar / (4.0 * Estar)) ** (1.0 / 3.0)
        frc_011 = math.sqrt(4.0 * Estar * 0.11 / (math.pi * a_H)) * math.pi * a_H**2
        frc_043 = math.sqrt(4.0 * Estar * 0.43 / (math.pi * a_H)) * math.pi * a_H**2
        print(
            f"  P1-03B (G-E springback @ {P_MPa:3d} MPa): Fc={Fc*1e9:7.0f} nN, a_H={a_H*1e6:.3f} um | "
            f"Fc/frc(W=0.11)={Fc/frc_011:5.1f}x, Fc/frc(W=0.43)={Fc/frc_043:5.1f}x"
        )

    # G-O overlap detonation if Hertz enabled + affine Voigt bound + BPM comparison
    delta0_go = (1.0 - 2.0 * math.sqrt(0.5**2 - 0.25**2)) * 1e-6
    F_hertz_rem = (4.0 / 3.0) * Estar * math.sqrt(Rstar) * ((delta0_go - uc_ex) ** 1.5)
    print(
        f"  P2-02 (G-O @ a=0.25): initial overlap={delta0_go*1e9:.2f} nm vs uc={uc_nm:.2f} nm; "
        f"re-enabling Hertz at break gives {F_hertz_rem*1e9:.0f} nN = {F_hertz_rem/frc_ex:.1f}x frc"
    )
    lam = 1.20
    a_s = 0.5e-6 * math.sqrt(1.0 - 1.0 / lam**2)
    d_s = 2.0 * 0.5e-6 / lam
    n_p_exp = 0.64 / ((4.0 / 3.0) * math.pi * (0.5e-6 / lam) ** 3)
    kn_s = 2.0 * Estar * a_s
    ks_s = ks_kr * kn_s
    for Z in [6, 8, 10]:
        K_aff = n_p_exp * Z * d_s**2 * kn_s / 18.0
        G_aff = n_p_exp * Z * d_s**2 * (kn_s + 1.5 * ks_s) / 30.0
        E_aff = 9.0 * K_aff * G_aff / (3.0 * K_aff + G_aff)
        print(f"  P2-02 (G-O affine Voigt, lam=1.20, a/R={a_s/0.5e-6:.3f}, Z={Z:2d}): E_aff={E_aff/1e9:.2f} GPa (Song 4.7 GPa)")
    Kn_bpm_d = E / (2.0 * math.sqrt(0.5**2 - 0.25**2) * 1e-6) * 1e-15
    Kn_bpm_2R = E / (1.0e-6) * 1e-15
    print(
        f"  Q4 comparison @ a=0.25, R=0.5: Kn_punch={Kn_ex*1e-15:.2f} vs "
        f"Kn_BPM(E/d)={Kn_bpm_d:.2f} ({Kn_bpm_d/(Kn_ex*1e-15):.3f}x) vs "
        f"Kn_BPM(E/2R)={Kn_bpm_2R:.2f} ({Kn_bpm_2R/(Kn_ex*1e-15):.3f}x) MPa/nm"
    )
    print("\nALL INDEPENDENT CHECKS COMPLETED (0 simulation steps).")


if __name__ == "__main__":
    main()
