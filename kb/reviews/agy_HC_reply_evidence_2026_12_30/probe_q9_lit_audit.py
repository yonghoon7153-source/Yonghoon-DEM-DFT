#!/usr/bin/env python3
"""Q9 programmatic and content audit of all 11 extracted litdb/papers/*.md notes
against every citation and inline quote in stage1_prereg and stage2_prereg.

NOTE: Audits repository digest notes in litdb/papers/*.md (extracted to /tmp/hc_agy_litdb/),
NOT original publisher PDFs.
"""

import glob
import json
import os
import re

LIT = os.environ.get("HC_LIT_DIR", "litdb/papers")
REPO = os.environ.get("HC_REPO_DIR", ".")
S1P = f"{REPO}/db/properties/li2s_cathode_doping_stage1_prereg_2026_12_28.json"
S2P = f"{REPO}/db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json"


def read_lines(slug):
    p = f"{LIT}/{slug}.md"
    return open(p, encoding="utf-8").read().splitlines()


def find_pattern(lines, pat):
    return [(i + 1, ln) for i, ln in enumerate(lines) if re.search(pat, ln)]


def main():
    print("=" * 80)
    print("Q9 LITERATURE CITATION & QUOTE AUDIT (REPO litdb/papers/*.md NOTES ONLY)")
    print("Scope note: Audited repository notes (litdb/papers/*.md), NOT original PDFs.")
    print("=" * 80)

    s1 = json.load(open(S1P, encoding="utf-8"))
    s2 = json.load(open(S2P, encoding="utf-8"))

    # ------------------------------------------------------------------
    # PART 1: PROGRAMMATIC VERIFICATION OF ALL INLINE QUOTES
    # ------------------------------------------------------------------
    print("\n" + "=" * 80)
    print("PART 1: PROGRAMMATIC AUDIT OF EVERY INLINE QUOTE (slug / line / text)")
    print("=" * 80)
    n_quotes = 0
    n_exact = 0
    for pname, doc in (("stage1_prereg", s1), ("stage2_prereg", s2)):
        for ridx, row in enumerate(doc["근거_논문"]["표"]):
            for q in row.get("인용", []):
                n_quotes += 1
                slug, lno, qtxt = q["slug"], q["줄"], q["글"]
                lines = read_lines(slug)
                actual = lines[lno - 1] if 1 <= lno <= len(lines) else "<OUT_OF_RANGE>"
                exact = qtxt in actual
                if exact:
                    n_exact += 1
                print(f"\n  [{pname} row {ridx}] {slug}.md:L{lno} -> EXACT_MATCH={exact}")
                print(f"    Quoted : {qtxt}")
                print(f"    Actual : {actual}")
    print(f"\n  Summary: {n_exact}/{n_quotes} inline quotes match exact file and line number verbatim.")

    # Verify every slug referenced anywhere in stage1_prereg & stage2_prereg exists in /tmp/hc_agy_litdb
    print("\n[SLUG COVERAGE CHECK]")
    cited_slugs = set()
    for doc in (s1, s2):
        for row in doc["근거_논문"]["표"]:
            cited_slugs.update(row.get("논문", []))
            for q in row.get("인용", []):
                cited_slugs.add(q["slug"])
        for m in re.findall(r"`([a-z0-9_]+)`", doc["근거_논문"].get("어긋나는_논문", "")):
            cited_slugs.add(m)
    avail_slugs = {os.path.basename(p)[:-3] for p in glob.glob(f"{LIT}/*.md")}
    print(f"  Cited slugs ({len(cited_slugs)}): {sorted(cited_slugs)}")
    print(f"  Available in /tmp/hc_agy_litdb ({len(avail_slugs)}): {sorted(avail_slugs)}")
    print(f"  Missing from extracted litdb: {sorted(cited_slugs - avail_slugs) or 'NONE'}")

    # ------------------------------------------------------------------
    # PART 2: DEEP CONTENT AUDIT OF ALL 11 CITED NOTES
    # ------------------------------------------------------------------
    print("\n" + "=" * 80)
    print("PART 2: DEEP CONTENT & CLAIM-FIDELITY AUDIT OF ALL 11 LITDB NOTES")
    print("=" * 80)

    def check_paper(idx, slug, prereg_refs, checks, verdict, details):
        lines = read_lines(slug)
        print(f"\n[{idx:2d}] {slug}.md ({len(lines)} lines) | Cited in: {prereg_refs}")
        print(f"     AUDIT VERDICT: {verdict}")
        for desc, pat in checks:
            hits = find_pattern(lines, pat)
            lnums = [h[0] for h in hits[:5]]
            sample = hits[0][1].strip()[:140] if hits else "<NOT FOUND>"
            print(f"     - Verify [{desc}]: hits={lnums} | {sample}")
        for d in details:
            print(f"     * {d}")

    check_paper(
        1, "sjolin2023_accelerated_workflow_antiperovskite_sse",
        "stage2_prereg:L66,L71,L79-82,L111",
        [
            ("S-NEB method = static CHGCAR NEB + 2 unrelaxed SCF SPs", r"neither of which are re-relaxed|정적 원자가 전하밀도"),
            ("Empirical scaling w_S = 0.470 = 1/2.13, range 1.36-3.31", r"w_S = 0\.470|1\.36 – 3\.31"),
            ("Table 1 MAE/SD/MRE (73/96 meV, Mg 171 meV)", r"Mg₃BA|전체 \(28종\)"),
            ("Rank drop #1 Li3SI -> #6 under S-NEB", r"최대 순위 이동|Li₃SI"),
            ("Step 6 still runs full CI-NEB on all 10 top candidates", r"검증층, 탈락 없음"),
        ],
        "OVERSTRETCHED PRECEDENT (P1) — Quote exact, but method analogy in stage2_prereg:L66/L71 is invalid",
        [
            "stage2_prereg:L66 cites sjolin2023 as '범위 안' precedent for UMA-relaxed saddle SP + DFT-relaxed endpoints.",
            "In fact, sjolin2023 S-NEB (L177-193) NEVER used MLIP saddles or relaxed endpoints: it ran NEB on frozen unit-cell CHGCAR, "
            "evaluated 2 UNRELAXED 2x2x2 SCF SPs, and multiplied by empirical fudge factor w_S = 0.470 (~1/2.13) to absorb missing relaxation.",
            "Key caveats in sjolin2023.md omitted from L66: SD = 96 meV (nearly 2x Stage-2's 0.05 eV tie band), Mg2+ MAE = 171 meV (divalent fails), "
            "and CI-NEB #1 winner Li3SI dropped 5 ranks to #6 under S-NEB (L90); moreover sjolin2023 STILL ran full CI-NEB (Step 6, L171) as final verification.",
            "stage2_prereg:L111 ('어긋나는_논문') candidly notes the 2.13x ratio and 2.4x spread, which partially mitigates L66, but '범위 안' in L71 overstates support."
        ]
    )

    check_paper(
        2, "ahn2026_cej_agno3_pvp_li3n_anodefree",
        "stage2_prereg:L66,L71,L73-77,L96",
        [
            ("Banner: internal unpublished manuscript (NOT external literature)", r"이건 외부 문헌이 아니라"),
            ("P0-2: Methods §4.6 omitted QE SP step", r"P0-2|Methods §4\.6 의 LiC₆ 서술이 반쪽"),
            ("0.241 eV (UMA-oc20) -> 0.2866 eV (img3) / 0.28968 (spline overshoot)", r"0\.241 eV|스플라인 최대|0\.2866"),
            ("Full DFT CI-NEB validation on LiC6?", r"DFT CI-NEB|full DFT NEB|끝난 DFT NEB"),
        ],
        "CIRCULAR SELF-CITATION (P1) — Unpublished internal manuscript, unvalidated against full DFT NEB, different estimator",
        [
            "ahn2026.md:L10 explicitly banners this as an internal unpublished manuscript (CEJ submission, DOI n/a, L3/L57), NOT peer-reviewed external literature.",
            "Zero full DFT CI-NEB validation exists in ahn2026.md: it only compared UMA-oc20 CI-NEB (0.241 eV) to QE SP on all 7 UMA images (0.2866 eV img3; "
            "reported 0.290 eV is a spline overshoot at xi=0.4100, L479-483). Citing it as '범위 안' method precedent (L66/L71) is circular.",
            "Moreover, ahn2026 used SP-vs-SP across all 7 UMA images (cancelling endpoint relaxation), on a 2D metallic/graphitic LiC6 surface with UMA-oc20 — "
            "not Stage-2's E_DFT(sad_UMA) - E_DFT(end_DFT) in bulk insulating Li2S with UMA-s-1p1(omat).",
            "Using 0.241 -> 0.287/0.290 eV in L96 to motivate DFT re-checking of UMA barriers is fair (noting 0.290 is spline max vs 0.2866 calculated img3)."
        ]
    )

    check_paper(
        3, "qu2026_chi0_empirical_scaling_laws_graph_free_mlip",
        "stage2_prereg:L96,L102-108",
        [
            ("Preprint status (arXiv:2612.35451v1, unreviewed)", r"미심사|2612\.35451v1"),
            ("Zero solid-electrolyte / ionic-diffusion benchmarks", r"고체 전해질 증거는 0"),
            ("Table 3 catalysis barriers (UMA-S-1.2.1 = 57.6 meV, 24 reactions, p=0.0065)", r"57\.6|p = 0\.0065"),
            ("Alkali halide r > 8 A long-range electrostatic failure of UMA-S (23.9 kcal/mol!)", r"알칼리 할라이드 r > 8"),
        ],
        "PARTIAL DOMAIN MISMATCH & QUOTE CONTEXT (P2) — Quote exact; p=0.0065 is chi0 vs UMA, not UMA vs DFT",
        [
            "Unreviewed arXiv preprint (L11) with ZERO solid-electrolyte or bulk ionic-diffusion data (L29).",
            "stage2_prereg:L96 accurately specifies '표면 반응 24 개의 장벽' and 'UMA-S-1.2.1 (우리 것은 1.1)', which is transparent.",
            "However, quoting 'p = 0.0065' (L106) right under UMA-vs-DFT error can confuse readers: p = 0.0065 is the paired permutation test of chi0 vs UMA-S-1.2.1 (Table 3, L183), not UMA vs DFT.",
            "Bonus Q3 cross-link: qu2026.md:L202 reports that for alkali halides at r > 8 A, UMA-S-1.2.1 has MAE = 23.9 kcal/mol (~1.04 eV) vs chi0's 2.04 kcal/mol — "
            "directly corroborating UMA's lack of long-range 1/r Coulomb physics highlighted in Q3!"
        ]
    )

    check_paper(
        4, "hong2026_high_valence_cation_lattice_expansion_li2s_cathode",
        "stage1_prereg:L72-85,L88-98,L148-149",
        [
            ("L491 quoted line (digest editorial synthesis + 1200x arithmetic)", r"E2 \(도펀트–공공 결합\) 가 카드의 결정적 양이다"),
            ("Uncompensated metallic n-type DFT cell (E_F in Zr-d band)", r"금속성 / 전자가 남는 셀"),
            ("Zr 8c site assumed in Rietveld, not determined", r"Zr site was assumed"),
            ("Lattice expansion contradiction (5.71->5.78 A vs ~0-0.2% internal XRD)", r"네 증거가 서로 안 맞는다"),
        ],
        "ACCURATE CITATION (minor note: L491 quote is internal digest synthesis, not primary Hong text)",
        [
            "stage1_prereg accurately cites hong2026's uncompensated electron DFT cell (L90, L96, L148) and labels '~1200x' as 'digest 의 셈' (L74).",
            "Minor provenance note: the inline quote at stage1_prereg:L81-83 ('E2 (도펀트–공공 결합) 가 카드의 결정적 양이다.') is the digest author's own §6 commentary (L491), not a quote from Hong et al."
        ]
    )

    check_paper(
        5, "zhang2026_anode_free_asslsb_li2s_pi3_na_current_collector",
        "stage1_prereg:L148",
        [
            ("XRD: LiI appears, Li2S peaks broaden/weaken, NO peak shift -> non-solid-solution", r"이동 없음 → 고용체 아님"),
            ("Reaction-derived nanocrystalline Li2S + LiI + ~62% amorphous thiophosphate", r"비정질 기여"),
        ],
        "ACCURATE CITATION",
        [
            "stage1_prereg:L148 accurately cites zhang2026's non-solid-solution XRD reading (zero Li2S peak shift, in situ LiI + amorphous thiophosphate, L67/L84-85)."
        ]
    )

    check_paper(
        6, "pan2023_li2s_pi3_cation_anion_dual_doping_li_vacancy_tof_neutron_conductivity",
        "stage1_prereg:L90,L148",
        [
            ("TOF neutron Rietveld V_Li = 0.017 - 0.044", r"0\.017|0\.044"),
            ("P3+ on 8c constrained model (single free variable g_I, ~29% of nominal)", r"단위포 양전하|녹아 든 PI₃ 는 명목의"),
            ("Superlinear sigma ~ (V_Li)^6.2 (digest arithmetic)", r"공공\)\^≈6\.2|약 \*\*6 제곱"),
        ],
        "ACCURATE CITATION (minor note: ~6th power is digest arithmetic, not stated by Pan et al.)",
        [
            "stage1_prereg:L90 & L148 accurately capture V_Li = 0.017-0.044 (L70-73), P3+ refinement vs Stage-1's P5+ (L56, L75), and ~6th power superlinear conductivity scaling (L45, L96).",
            "Note: V_Li^~6.2 is [카드 산술] from Table S1 + Fig. 1d (L96), and Table S1's g_Li = g_S constraint means only 1 free occupancy variable (g_I) was refined while ~71% of PI3 is unaccounted for (L75-76)."
        ]
    )

    check_paper(
        7, "miura2025_li2s_cus_disordered_antifluorite_cu_dual_site",
        "stage1_prereg:L130-137,L148",
        [
            ("SXRD+ND Rietveld: 8c 0.106 : 4b 0.054 per S (~1/3 in 4b)", r"Cu 의 1/3 이 팔면체"),
            ("DFT: 8c-only (7.81% tet, 0% oct) lowest in both dilute (+1.6 eV) and solid-solution", r"팔면체 0\) ≈ −7\.7|팔면체 − 사면체 ≈ \*\*"),
        ],
        "ACCURATE CITATION",
        [
            "stage1_prereg:L132, L148 accurately cites Miura 2025's split between diffraction refinement (~1/3 Cu on 4b, L90) and DFT (8c-only lowest by +1.6 eV dilute / -7.7 meV/at solid solution, L120, L126)."
        ]
    )

    check_paper(
        8, "panahianjand2017_li2s_superionic_phase_transition_defect_thermo_aimd",
        "stage1_prereg:L100-115",
        [
            ("L51 quote: 3x3x3 supercell (324 atoms [digest arithmetic])", r"결함 형성 에너지 — 3×3×3 초격자"),
            ("Uses static dielectric eps_s ~ 10 for charged-defect electrostatic correction!", r"ε_s ≈ \*\*10\*\*|상호작용 보정 \(ε_s ≈ 10\)"),
        ],
        "ACCURATE CITATION WITH IMPORTANT Q3 CAVEAT (324 atoms is digest inference; paper itself corrected electrostatics even at 324 atoms!)",
        [
            "Inline quote at stage1_prereg:L111-113 matches L51 verbatim.",
            "Caveat 1: panahianjand2017.md:L51 explicitly notes '324' is [카드 산술] (assuming conventional 12-atom cell; the paper wrote only '3x3x3').",
            "Caveat 2 (direct Q3 relevance): panahianjand2017 (L71, L105) applied finite-size electrostatic interaction corrections with eps_s ~ 10 EVEN IN A 324-ATOM SUPERCELL (4x larger than Stage-2's 81-atom cell!)."
        ]
    )

    check_paper(
        9, "gao2024_cu_i_codoped_li2s_redox_kinetics",
        "stage1_prereg:L118-127",
        [
            ("Li2S barrier = 1.71 eV -> Cu/I 0.60 eV; cell/vacancy/charge omitted", r"1\.71.*0\.6|보고량 정의 불충분"),
        ],
        "ACCURATE CITATION",
        [
            "stage1_prereg:L120 accurately cites Gao 2024's 1.71 eV Li2S CI-NEB barrier and missing cell/vacancy/charge definitions (L43, L125)."
        ]
    )

    check_paper(
        10, "wang2026_dual_conductivity_li2sexs1x_cathode",
        "stage1_prereg:L118-127 (and estimand G2 500 C / 773 K)",
        [
            ("Li2S barrier = 0.42 eV -> Se 0.22 eV; cell/vacancy/charge omitted; path label contradiction", r"0\.42 eV|공공이 있는지 · 전하가 있는지도 없다"),
        ],
        "ACCURATE CITATION",
        [
            "stage1_prereg:L120 accurately cites Wang 2026's 0.42 eV barrier and missing vacancy/charge definitions (L252-254; note digest L253 infers a 96-atom 2x2x2 conventional cell from Fig. 4c, though not stated in text)."
        ]
    )

    check_paper(
        11, "agarwal2026_umlip_applicability_domain_ssb_interfaces",
        "stage1_prereg:L61-70",
        [
            ("Unreviewed ChemRxiv preprint (instruction to label as unreviewed preprint!)", r"미심사 프리프린트"),
            ("UMA MAE < 10 meV/atom across 6 interfaces (avg 3.9, Li2S/Li 5.2, LiCl/Li 8.2)", r"\*\*UMA\*\* \| \*\*1\.3\*\* \| \*\*5\.2\*\*"),
            ("UMA force error 42.8 (Li2S/Li) to 92.4 (LiPON/Li) meV/A, avg 64.5 meV/A", r"\*\*UMA\*\* \| \*\*35\.7\*\*"),
        ],
        "MOSTLY ACCURATE, MINOR OMISSION (P2) — Omitted 'unreviewed preprint' tag required by agarwal2026.md:L56",
        [
            "stage1_prereg:L63 accurately quotes UMA interface energy MAE < 10 meV/atom (max 8.2 at LiCl/Li, avg 3.9 meV/atom, L154; overall < 5 meV/atom, L140) and rightly notes it is NOT doped Li2S bulk (L68).",
            "Minor P2 omission: agarwal2026.md:L56 explicitly instructs '인용할 때 미심사 프리프린트 를 같이 적는다' (ChemRxiv 2026, unreviewed), which stage1_prereg:L63 omitted."
        ]
    )


if __name__ == "__main__":
    main()
