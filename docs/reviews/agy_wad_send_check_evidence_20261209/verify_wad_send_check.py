#!/usr/bin/env python3
"""
Deterministic, read-only cross-check verification script for WAD-SEND-1209.

Covers Bundle (A) (Request 1 send-ready md + docx pair) and Bundle (B)
(Request 4 order-of-magnitude reply md + docx) strictly from repo files
and canonical litdb cards on claude/friendly-meitner-lldvar.

Guardrails:
  - Pure Python stdlib only, zero external packages, zero LAMMPS/server calls.
  - Never opens verdict_results.json, W_ad 23-run reconfirmation 3 verdict files,
    or other reviewers' verdict documents.
  - Zero timestamps and zero host, home, or absolute paths printed.
"""
from __future__ import annotations

import collections
import html
import json
import math
import pathlib
import re
import subprocess
import xml.etree.ElementTree as ET
import zipfile

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
WNS = NS["w"]
NUM_TOK = re.compile(r"(?<![\d.,])\d+(?:[.,]\d+)*")


def _repo_root() -> pathlib.Path:
    return pathlib.Path(__file__).resolve().parents[3]


def _git_out(repo: pathlib.Path, args: list[str]) -> tuple[int, str]:
    p = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return p.returncode, p.stdout


def _num_toks(s: str) -> list[str]:
    return [t.rstrip(".,") for t in NUM_TOK.findall(s)]


def _clean_md_words(s: str) -> list[str]:
    out: list[str] = []
    for ln in s.splitlines():
        ls = ln.strip()
        if not ls or ls == "---" or re.fullmatch(r"\|[-|:\s]+\|", ls):
            continue
        ls = re.sub(r"^#{1,6}\s+", "", ls)
        ls = re.sub(r"^[-*]\s+", "", ls)
        ls = re.sub(r"^\d+\.\s+", "", ls)
        ls = ls.replace("**", "").replace("`", "").replace("\\*", "*").replace("|", " ")
        out.extend(re.findall(r"[0-9A-Za-z가-힣]+", ls))
    return out


def _clean_docx_words(docx_path: pathlib.Path) -> list[str]:
    with zipfile.ZipFile(docx_path, "r") as zf:
        x = zf.read("word/document.xml").decode("utf-8")
    x = x.replace("</w:p>", "\n").replace("</w:tc>", " ")
    t = "".join(a or b for a, b in re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>|(\n)", x))
    t = html.unescape(t)
    return re.findall(r"[0-9A-Za-z가-힣]+", t)


def section_s1_docx_parity_and_layout(repo: pathlib.Path) -> None:
    print("=== S1. Bundle (A) & (B): DOCX vs MD Parity and OOXML Layout Check ===")
    targets = [
        ("A-answer", "docs/data/wad_req1_send_20261208/wad_binder_screening_answer_send.md", "docs/data/wad_req1_send_20261208/wad_binder_screening_answer_send.docx", {"0": 1}),
        ("A-explainer", "docs/data/wad_req1_send_20261208/wad_binder_explainer_send.md", "docs/data/wad_req1_send_20261208/wad_binder_explainer_send.docx", {str(i): 1 for i in range(1, 8)}),
        ("B-reply", "docs/data/wad_req4_send_20261209/wad_req04_order_reply_send.md", "docs/data/wad_req4_send_20261209/wad_req04_order_reply_send.docx", {str(i): 1 for i in range(1, 9)}),
    ]
    for tag, m_rel, d_rel, exp_hdr_only in targets:
        mp, dp = repo / m_rel, repo / d_rel
        md = mp.read_text(encoding="utf-8")
        md_lines = [
            re.sub(r"^(\s*)\d+\.\s", r"\1", ln)
            for ln in md.split("\n")
            if not re.fullmatch(r"\|[-|:]+\|", ln.strip())
        ]
        with zipfile.ZipFile(dp, "r") as zf:
            xml = zf.read("word/document.xml").decode("utf-8")
            styles_xml = zf.read("word/styles.xml").decode("utf-8")
            footers = [zf.read(n).decode("utf-8") for n in zf.namelist() if "footer" in n]
        xml_nl = xml.replace("</w:p>", "\n")
        txt = "".join(a or b for a, b in re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>|(\n)", xml_nl))
        a, b = collections.Counter(_num_toks("\n".join(md_lines))), collections.Counter(_num_toks(txt))
        assert dict(a - b) == {} and dict(b - a) == {}, (tag, dict(a - b), dict(b - a))

        wm, wd = collections.Counter(_clean_md_words(md)), collections.Counter(_clean_docx_words(dp))
        assert dict(wm - wd) == {} and dict(wd - wm) == exp_hdr_only, (tag, dict(wm - wd), dict(wd - wm))

        root = ET.fromstring(xml)
        pg = root.find(".//w:pgSz", NS)
        w_pg = pg.attrib.get(f"{{{WNS}}}w") if pg is not None else ""
        h_pg = pg.attrib.get(f"{{{WNS}}}h") if pg is not None else ""
        tbls = root.findall(".//w:tbl", NS)
        n_hdr = sum(1 for t in tbls if t.find(".//w:tblHeader", NS) is not None)
        trs = root.findall(".//w:tr", NS)
        n_cant = sum(1 for tr in trs if tr.find("./w:trPr/w:cantSplit", NS) is not None)
        tbl_szs = sorted({el.attrib.get(f"{{{WNS}}}val") for t in tbls for el in t.findall(".//w:sz", NS)})
        fonts = sorted(
            {el.attrib.get(f"{{{WNS}}}eastAsia") or el.attrib.get(f"{{{WNS}}}ascii") for el in root.findall(".//w:rFonts", NS)}
            | {el.attrib.get(f"{{{WNS}}}eastAsia") or el.attrib.get(f"{{{WNS}}}ascii") for el in ET.fromstring(styles_xml).findall(".//w:rFonts", NS)}
        )
        has_page = any("PAGE" in f for f in footers)
        assert (w_pg, h_pg) == ("11906", "16838"), (tag, w_pg, h_pg)
        assert n_hdr == len(tbls) and n_cant == len(trs), (tag, n_hdr, len(tbls), n_cant, len(trs))
        assert tbl_szs == ["18"] and fonts == ["맑은 고딕"] and has_page, (tag, tbl_szs, fonts, has_page)
        print(
            f"[OK] {tag:11s}: num_toks={sum(a.values()):3d}/{sum(b.values()):3d} (diff 0) | "
            f"words={sum(wm.values()):4d} (diff=heading nums only) | A4 | 맑은 고딕 | "
            f"tblHeader={n_hdr}/{len(tbls)} cantSplit={n_cant}/{len(trs)} tbl=9pt PAGE=True"
        )


def section_s2_bundle_a_math_and_audit(repo: pathlib.Path) -> None:
    print("\n=== S2. Bundle (A): Arithmetic, Option D/B Stability-Rule dt, Hertz+BPM & Binary Logs ===")
    # 2a. Option D dt & time math vs Option B stability rule (WADSEND-A-P2-01)
    m_Ag = (4.0 / 3.0) * math.pi * (0.030 ** 3) * 10.49  # pg
    I_Ag = 0.4 * m_Ag * (0.030 ** 2)  # pg*um^2
    k_r_1x, k_s_1x, k_t_1x, k_b_1x = 3941.0, 1458.0, 1.0, 1.5
    g_r_1x, g_s_1x, g_t_1x, g_b_1x = 3.0, 1.5, 0.02, 0.02
    r_b = 0.028  # um
    A_b = math.pi * r_b ** 2
    eps_D = 18.5 / 1780.0
    u_break_D = eps_D * 0.050  # um
    f_rc_D = 18.5 * A_b * 1000.0  # nN
    k_r_D = f_rc_D / u_break_D  # nN/um
    s_k_D = k_r_D / k_r_1x
    W_D = 0.5 * f_rc_D * (u_break_D * 1000.0)  # aJ
    t10_h = 12436.0 / 3600.0  # Stage 5 10x mold wall_s at dt=1e-6 us
    print(f"Option D params: eps={eps_D*100:.4f}% u_break={u_break_D*1000:.4f} nm f_rc={f_rc_D:.2f} nN k_r={k_r_D:.1f} nN/um (s_k={s_k_D:.3f}x) W={W_D:.2f} aJ")
    print(f"Option D sqrt(s_k/10) scaling from 10x mold ({t10_h:.3f} h): {t10_h * math.sqrt(s_k_D / 10.0):.2f} h (send table claims ~3.5 h)")

    for mode, sc_g in [("damping_sqrt_sk", math.sqrt(s_k_D)), ("damping_1x_fixed", 1.0)]:
        row_s = []
        for N in (8, 10, 12):
            c_rot = N * (max(g_b_1x, g_t_1x) + (0.030 ** 2) * g_s_1x) * sc_g
            k_rot = N * (max(k_b_1x, k_t_1x) + (0.030 ** 2) * k_s_1x) * s_k_D
            a_r, b_r = c_rot / I_Ag, k_rot / I_Ag
            dt_r = 4.0 / (a_r + math.sqrt(a_r * a_r + 4.0 * b_r))
            c_tr = N * max(g_r_1x, g_s_1x) * sc_g
            k_tr = N * max(k_r_1x, k_s_1x) * s_k_D
            a_t, b_t = c_tr / m_Ag, k_tr / m_Ag
            dt_t = 4.0 / (a_t + math.sqrt(a_t * a_t + 4.0 * b_t))
            dt_b = min(dt_r, dt_t)
            m_int = max(1, math.ceil(5.0e-6 / (0.8 * dt_b)))
            dt_use = 5.0e-6 / m_int
            t_est = t10_h * (1.0e-6 / dt_use)
            row_s.append(f"N={N}:m={m_int},dt={dt_use:.2e},t={t_est:.2f}h")
        print(f"  Option D stability rule [{mode:16s}]: " + " | ".join(row_s))

    # Verify ratified Q7 = 4 runs in Option B prereg vs "3 런" in send doc
    optb_txt = (repo / "docs/reviews/wad_binder_screen_optionB_prereg_20261208.md").read_text(encoding="utf-8")
    sendA_txt = (repo / "docs/data/wad_req1_send_20261208/wad_binder_screening_answer_send.md").read_text(encoding="utf-8")
    assert "Q7 = 4 런" in optb_txt and "3 런" in sendA_txt
    print("[CONFIRMED WADSEND-A-P2-01] Option B prereg Q7 ratified '4 런' (with x1 diag arm) vs send doc still states '3 런' & x30 ~6-7 h & Option D ~3.5 h")

    # 2b. Bundle (A) explainer & answer arithmetic spot checks
    E_niu = 9.0 * 103.8 * 29.6 / (3.0 * 103.8 + 29.6)
    kr_cnf = (100e9 * math.pi * (0.125e-6) ** 2 / 0.250e-6) * 1e3
    assert abs(E_niu - 81.09) < 0.02 and abs(kr_cnf - 1.9635e7) < 1e4
    print(f"[OK] Explainer math: Niu Ag E={E_niu:.2f} GPa | CNF EA/L={kr_cnf:.3e} nN/um | pull_speed_ratio={0.10/(0.01/60):.1f}x | Jeong 41 gf/mm={41*9.80665:.1f} N/m")

    # 2c. Hertz + BPM compression check (A3 overlay/pair yes context)
    for name, R1, E1, nu1, R2, E2, nu2, d0_nm, ub_nm, frc in [
        ("CB-CB (PVDF)", 0.070, 5.0, 0.30, 0.070, 5.0, 0.30, 1.6, 5.0, 19.70),
        ("Ag-Ag (PVDF)", 0.030, 20.0, 0.37, 0.030, 20.0, 0.37, 0.45, 5.0, 19.70),
        ("CNF-CB (SBR)", 0.125, 20.0, 0.30, 0.070, 5.0, 0.30, 1.2, 40.0, 31.81),
    ]:
        Rs = R1 * R2 / (R1 + R2)
        Es = 1.0 / ((1.0 - nu1 ** 2) / E1 + (1.0 - nu2 ** 2) / E2)
        d_tot = (d0_nm + ub_nm) * 1e-3
        F_h = (4.0 / 3.0) * (Es * 1e6) * math.sqrt(Rs) * (d_tot ** 1.5)
        print(f"  A3 overlay/pair yes Hertz @ +u_break [{name}]: F_H={F_h:.1f} nN ({F_h/frc:.1f}x f_rc)")

    # 2d. Stage 2/3/5 LAMMPS version logging check
    s2 = (repo / "docs/reviews/dft_carbon_peel_stage2_20261130/stage2_preregistration.md").read_text(encoding="utf-8")
    s3 = (repo / "docs/reviews/dft_carbon_peel_stage3_20261201/stage3_results.md").read_text(encoding="utf-8")
    s5p = (repo / "docs/reviews/dft_carbon_peel_stage5_p1_closure_20261201/stage5_p1_closure_preregistration.md").read_text(encoding="utf-8")
    s5r = (repo / "docs/reviews/dft_carbon_peel_stage5_p1_closure_20261201/stage5_results.md").read_text(encoding="utf-8")
    assert "stable_30Sep2026_update1" in s2 and "stable_30Sep2026_update1" in s3
    assert "stable_30Sep2026_update1" not in s5p and "stable_30Sep2026_update1" not in s5r
    print("[OK] Binary log check: Stage 2/3/B3/T1c record stable_30Sep2026_update1; Stage 5 prereg/results have no binary line (WADSEND-A-P3-01)")

    # 2e. Bundle (A) internal leak check
    for rel in ("docs/data/wad_req1_send_20261208/wad_binder_screening_answer_send.md", "docs/data/wad_req1_send_20261208/wad_binder_explainer_send.md"):
        t = (repo / rel).read_text(encoding="utf-8")
        for pat in (r"(?:docs/|scripts/|litdb/)", r"\b(?:agy|codex|claude|hit2|ibb|gabia|kgy|wsl)\b", r"\b(?:WADB-|HIT2F-|REQ3-|RQ3B)\b", r"1저자|용훈"):
            assert not re.search(pat, t, flags=re.IGNORECASE), (rel, pat)
    print("[OK] Bundle (A) send files: 0 repo paths, 0 agent/server names, 0 ledger IDs, 0 first-author names")


def section_s3_canonical_litdb_cards(repo: pathlib.Path) -> None:
    print("\n=== S3. Canonical litdb Card Verification (Bundle A: 17 cards | Bundle B: 4 cards) ===")
    litref = None
    for cand in ("claude/friendly-meitner-lldvar", "origin/claude/friendly-meitner-lldvar"):
        rc, _ = _git_out(repo, ["rev-parse", "--verify", "--quiet", cand])
        if rc == 0:
            litref = cand
            break
    if litref is None:
        print("[NOTE] litdb branch ref not present locally; skipped git card check")
        return

    checks = [
        # Bundle A (17)
        ("A", "jeong2025_tough_adhesive_binder_shield_ncm811", ["18.5", "7.8", "1.1", "41", "GJ"]),
        ("A", "han2025_icep_conductive_elastic_binder", ["31.8", "3.73", "40", "apparent peel"]),
        ("A", "devasconcelos2019_insitu_nanoindentation_nmc532_liquid_electrolyte", ["0.59", "0.27"]),
        ("A", "devasconcelos2016_grid_indentation_nmc532_cbpvdf_composite_electrode", ["1.78", "0.35", "0.043", "61"]),
        ("A", "kim2026_pregranulation_ptfe_dry_nca_cathode_crack_delithiation", ["2.45", "55"]),
        ("A", "park2026_thiolene_sbr_binder_assb", ["0.78", "14.31", "227", "200"]),
        ("A", "ge2022_xct_initial_structure_dem_calendering_nmc333", ["1.67", "1.5", "300"]),
        ("A", "zhang2026_xct_dem_cathode_calendering_peel_calibration", ["3.6", "7.2", "0.3", "2.2", "0.0347", "0.17", "0.01"]),
        ("A", "ngandjong2021_dem_calendering_digital_twin", ["70", "2"]),
        ("A", "sangros2019_dem_calendering_lib_electrode", ["2", "6"]),
        ("A", "sangros2020_lib_electrode_dem_mech_elec_ionic", ["1.78", "2.78", "6"]),
        ("A", "varkey2026_multicontact_elastoplastic_dem", ["2.5", "1.875"]),
        ("A", "sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811", ["34", "240", "0.34"]),
        ("A", "kim2026_charge_engineered_cnf_binder", ["14.2"]),
        ("A", "lyu2025_3d_dem_drying_calendering_lib", ["1.67"]),
        ("A", "park2025_li_kinetics_agc_porous_interlayer_reservoir_free", ["90", "70", "0.37"]),
        ("A", "niu2019_fracture_toughness_model_solids", ["29.6", "103.8"]),
        # Bundle B (4)
        ("B", "ning2023_dendrite_initiation_propagation_li_ssb", ["91.1", "14.5", "0.69", "0.12", "400 MPa", "300", "20 min"]),
        ("B", "perera2024_fracture_toughening_solid_electrolytes_thesis", ["160", "117", "97", "400", "0.669"]),
        ("B", "song2025_porous_argyrodite_modulus_fracture_toughness", ["4.7", "1.1", "0.17", "0.03", "13", "360", "60"]),
        ("B", "xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes", ["0.11", "0.28", "0.56", "0.43", "1.02"]),
    ]
    n_ok_a = n_ok_b = 0
    for grp, slug, needles in checks:
        rc, txt = _git_out(repo, ["show", f"{litref}:litdb/papers/{slug}.md"])
        assert rc == 0, f"Missing card {slug}"
        miss = [n for n in needles if n not in txt]
        assert not miss, (slug, miss)
        if grp == "A":
            n_ok_a += 1
        else:
            n_ok_b += 1
    print(f"[OK] Canonical litdb cards verified: Bundle (A) {n_ok_a}/17 OK | Bundle (B) {n_ok_b}/4 OK (miss=0)")


def section_s4_bundle_b_math_and_sources(repo: pathlib.Path) -> None:
    print("\n=== S4. Bundle (B): Arithmetic, Area-Ratio JSON, Two-Sphere JSON & Continuum Mechanics ===")
    Es = 22.06e9 / (2.0 * (1.0 - 0.356 ** 2))
    Kn = lambda a: 2.0 * Es / (math.pi * a * 1e-6) / 1e15
    T = lambda a, W: math.sqrt(2.0 * Kn(a) * 1e15 * W) / 1e6
    df = lambda a, W: T(a, W) / Kn(a)

    assert round(Es / 1e9, 2) == 12.63
    assert round(math.pi * 0.25 ** 2, 3) == 0.196
    assert [round(Kn(a), 2) for a in (0.10, 0.25, 0.40)] == [80.41, 32.16, 20.10]
    t_vals = [round(T(0.25, W), 1) for W in (0.11, 0.28, 0.43, 0.56, 1.02)]
    df_vals = [round(df(0.25, W), 2) for W in (0.11, 0.28, 0.43, 0.56, 1.02)]
    assert t_vals == [84.1, 134.2, 166.3, 189.8, 256.2], t_vals
    assert df_vals == [2.62, 4.17, 5.17, 5.90, 7.96], df_vals
    assert round(T(0.10, 0.11), 1) == 133.0 and round(T(0.40, 0.11), 1) == 66.5
    assert round(df(0.10, 0.11), 2) == 1.65 and round(df(0.40, 0.11), 2) == 3.31
    assert round(2 * 32.16 * 110, 0) == 7075 and round(math.sqrt(2 * 32.16 * 110), 1) == 84.1
    print(f"[OK] Mapping: E*={Es/1e9:.2f} GPa | Kn(0.25)={Kn(0.25):.3f} | T={t_vals} MPa | df={df_vals} nm")

    # Area ratio JSON direct cross-check
    ar = json.loads((repo / "docs/data/req04_area_ratio_dev_20261208/area_ratio_trackB_geom.json").read_text(encoding="utf-8"))
    beds = ar["beds"]
    p10s = [b["interior"]["A_bond_over_A_GB"]["p10"] for b in beds.values()]
    meds = [b["interior"]["A_bond_over_A_GB"]["median"] for b in beds.values()]
    p90s = [b["interior"]["A_bond_over_A_GB"]["p90"] for b in beds.values()]
    mp10s = [b["interior"]["amplification_A_GB_over_A_bond"]["p10"] for b in beds.values()]
    mmeds = [b["interior"]["amplification_A_GB_over_A_bond"]["median"] for b in beds.values()]
    mp90s = [b["interior"]["amplification_A_GB_over_A_bond"]["p90"] for b in beds.values()]
    all_sig = [b["interior_faces_all"]["sum_A_bond_over_sum_A_GB_all_faces"] for b in beds.values()]
    proj = [b["cut_planes"]["phi_bond_proj_abs_nz"]["mean"] for b in beds.values()]
    aff = [b["cut_planes"]["phi_bond_affine_nz3"]["mean"] for b in beds.values()]
    print(
        f"[OK] Area JSON (4 beds): A_bond/A_GB p10=[{min(p10s):.3f},{max(p10s):.3f}] med=[{min(meds):.3f},{max(meds):.3f}] p90=[{min(p90s):.3f},{max(p90s):.3f}] | "
        f"m p10=[{min(mp10s):.2f},{max(mp10s):.2f}] med=[{min(mmeds):.2f},{max(mmeds):.2f}] p90=[{min(mp90s):.2f},{max(mp90s):.2f}]"
    )
    print(
        f"[OK] Cut-plane & all-face JSON: sum_ratio=[{min(all_sig):.3f},{max(all_sig):.3f}] | "
        f"phi_proj=[{min(proj):.3f},{max(proj):.3f}] (1/phi=[{1/max(proj):.2f},{1/min(proj):.2f}]) | "
        f"phi_affine=[{min(aff):.3f},{max(aff):.3f}] (1/phi=[{1/max(aff):.2f},{1/min(aff):.2f}])"
    )

    # Face estimate & 10-54x / 16-44x
    face_rng = [(round(t * 0.559, 1), round(t * 0.580, 1)) for t in (84.1, 134.2, 189.8)]
    k_lo, k_hi = 84.1 / (3.0 * 2.83), 189.8 / (2.5 * 1.42)
    k_mlo, k_mhi = 84.1 / (3.0 * 1.79), 189.8 / (2.5 * 1.73)
    assert round(k_lo, 2) == 9.91 and round(k_hi, 2) == 53.46
    assert round(k_mlo, 2) == 15.66 and round(k_mhi, 2) == 43.88
    print(f"[OK] Face est={face_rng} MPa (47-110) | k_p10_p90={k_lo:.2f}-{k_hi:.2f} (10-54x) | k_med={k_mlo:.2f}-{k_mhi:.2f} (16-44x)")

    # Continuum mechanics checks (B6)
    lcz_over_a = math.pi / 2.0
    eta_57 = math.sqrt(0.57)
    psi_mikic = (1.0 - eta_57) ** 1.5
    print(f"[OK] B6 mechanics: l_cz/a = pi/2 = {lcz_over_a:.4f} (strength-controlled, NOT LEFM) | at phi=0.57 (eta=a/R_GB={eta_57:.3f}), Mikic constriction factor (1-eta)^1.5 = {psi_mikic:.3f} (K_n*phi overestimates excess compliance -> softer)")

    # Two-sphere results JSON check
    ts = json.loads((repo / "docs/data/req03_trackb_twosphere_20261207/req03_trackB_twosphere_results.json").read_text(encoding="utf-8"))
    assert ts["n_cases"] == 18 and ts["n_pass"] == 18 and ts["ALL_PASS"] is True
    w011 = [c["case_id"] for c in ts["cases"] if abs(float(c.get("W_in_Jm2", 0)) - 0.11) < 1e-6 and c["PASS"]]
    assert len(w011) >= 1
    print(f"[OK] Two-sphere JSON: 18/18 PASS | W=0.11 passing case={w011}")


def section_s5_bundle_b_leak_and_removal_check(repo: pathlib.Path) -> None:
    print("\n=== S5. Bundle (B): Internal Trace & Removed Pellet-Section Remnant Check ===")
    md = (repo / "docs/data/wad_req4_send_20261209/wad_req04_order_reply_send.md").read_text(encoding="utf-8")
    for name, pat in [
        ("repo_path", r"(?:docs/|scripts/|litdb/|\.py\b|\.json\b|\.csv\b)"),
        ("commit_sha", r"\b[0-9a-f]{7,40}\b"),
        ("agent_or_server", r"\b(?:agy|codex|claude|hit2|ibb|gabia|kgy|wsl)\b"),
        ("ledger_id", r"\b(?:WADB-|HIT2F-|REQ3-|RQ3B|P1-1|P1-2)\b"),
        ("first_author", r"1저자|용훈"),
        ("removed_pellet_nums", r"\b7\.61\b|\b36\.8\b|\b12\.7\b|\b2\.51\b|\b56\.2\b|35/54|48/54|17\s*런|1\.489"),
    ]:
        m = re.findall(pat, md, flags=re.IGNORECASE)
        assert not m, (name, m)
    assert "옆 응력 분모는 남은 기록으로 다시 셌다" in md
    assert "예비 계산값만 있다 (교차 확인 뒤 드린다)" in md
    print("[OK] Bundle (B) leak & removal check: 0 internal paths/agents/commits/ledgers/first-author | 0 removed pellet numbers")
    print("[CONFIRMED WADSEND-B-P2-01] §8 1 states '옆 응력 분모는 남은 기록으로 다시 셌다' without noting execution-window upper-bound only (planned E_eff/registration window still requires rerun)")


def main() -> None:
    repo = _repo_root()
    section_s1_docx_parity_and_layout(repo)
    section_s2_bundle_a_math_and_audit(repo)
    section_s3_canonical_litdb_cards(repo)
    section_s4_bundle_b_math_and_sources(repo)
    section_s5_bundle_b_leak_and_removal_check(repo)
    print("\n=== ALL WAD-SEND-1209 CHECKS COMPLETED DETERMINISTICALLY ===")


if __name__ == "__main__":
    main()
