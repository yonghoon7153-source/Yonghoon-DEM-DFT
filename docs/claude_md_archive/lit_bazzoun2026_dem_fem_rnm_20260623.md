# LIT: Bazzoun 2026 — CLAUDE.md 에서 발췌한 전문

> CLAUDE.md 의 컨텍스트 예산을 위해 본문을 옮긴 것.
> 구속력 있는 줄은 CLAUDE.md 에 원문 그대로 남아 있다.
> 발췌: 줄 · 조각 단위 남김 목록 (블록 B 제안 A) 으로 — `scripts/context_budget.py` 는 빈 줄 없는 절을 문단으로 못 나눠 거부했다.

### ★ LIT: Bazzoun 2026 DEM+FEM+RNM σ_ionic — SAME material/code, frame[4] CROSS-VALIDATION (2026-06-23) ★
Full record: docs/lit_bazzoun2026_dem_fem_rnm.md + docs/data/bazzoun2026_sigma_ionic.csv +
pdf docs/literature_coverage/pdfs/Bazzoun_2026_*.pdf.  Bazzoun et al., J. Power Sources 661
(2026) 238682 (Mercedes-Benz + Stuttgart).  ★ OPPOSITE role to Varkey: Varkey=frame[1]/[2] gap
our MPM fills; Bazzoun=frame[4] CROSS-VALIDATION of our TRANSPORT side (DEM→Kirchhoff/Holm).
  • SAME as us: Li6PS5Cl SE + NMC811 CAM (POSCO), LIGGGHTS DEM (Hertz spring+damping), and the
    RNM = OUR network solver: contact R=1/(2σ·r_c) (eq8) = Holm 1967, Kirchhoff Σ(φi−φj)/R=0
    (eq12).  E_SE=22.1 GPa (≈ our real 24; E_eff 1.35 is the softened proxy), ν_SE=0.37,
    E_CAM=161.5.  Network descriptors θ_SE(util)/Z_SE-SE(coord)/R̄_SE-SE = our percolation/CN/cov.
  • EXPERIMENTAL ANCHORS we lacked (EIS, full-blocking cell, 400 MPa) — the "missing direct
    validation" CLAUDE.md flagged: σ_eff,ion = 0.137 / 0.101 / 0.065 mS/cm @ f_CAM=70/75/80 wt%
    (vol% CAM:SE 45:53 / 52:46 / 60:38); bulk LPSCl pellet σ=1.02 mS/cm (GB-incl < Cronau single-crystal 3.0 — consistent)
    [⛔ 철회 표지 CL-91 — "단결정" 라벨 거짓 · 3.0 = µC-Li6PS5Cl 펠릿값 (Cronau 2021 SI 그림 S2c)].  Multi-pressure σ-vs-P (RNM, 100→400 MPa, SATURATES @400):
    70% .068→.135 (+98%), 75% .035→.079 (+126%), 80% .008→.031 (+291%, sparsest net gains most).
  • TREND agreement with us (independent): small SE → σ↑ (more contacts/θ/Z; size=packing); CAM↑
    → σ↓; pressure↑ → θ↑ Z↑ R̄↓ → σ↑, saturating ~400 MPa (≈ our Heckel knee P_y=138).
  • THEY lead: experimental EIS validation (compo+pressure) + FEM continuum σ_ionic reference
    (COMSOL; we have no transport-FEM).  RNM≈FEM at f_CAM 70% but UNDER-predicts at 75-80%
    (constriction-only, no field spreading; worst at high CAM: 80% RNM .031 ≪ exp .065) — our
    Stage-E plastic contact-area would partly correct this (compare-study lever).  RNM 32-98× faster
    than FEM (= our solver speed argument).
  • WE lead: σ_e+σ_thermal triad (they ionic-only), Stage-E plastic area, fracture-Holm/Auerbach,
    scaling-law compression (LOOCV 0.97), MPM morphology/void-fill (they sphere-only, no shape).
  • ACTION: (1) adopt their exp σ_eff,ion as our σ_ionic ABSOLUTE validation points (map their
    vol% CAM:SE → our φ_SE first); (2) σ-vs-P ↔ our Heckel/σ-vs-ε; (3) RNM(constriction) vs our
    Stage-E(plastic-area) at same structure = quantify Stage-E contribution; (4) recheck σ_grain
    double-count (their pellet 1.02 vs our Cronau 3.0 + Cronau(r_SE) GB factor).


  • Tier1 ✓ 104→113 after backfilling the 16 Tier3 via
    run_network_full_corrections.py (2026-06-08): 9 of 16 → complete
    (1mAh_8_AMS_S1/S2/S3/S5, 2mAh_real_6/11, 8mAh_real_6/12/13; the latter two
    8mAh got σ_e fracture-reduced 10.5→5.5 / 11.2→3.5).
  • Tier2 ⚠ now 14 = 7 orig (σ_e=None: S_1, particulate_1/4, 1mAh_100_2/3/8,
    1mAh_5_AMP_S2) + 7 new degenerate-channel ("—" correct): σ_e=0 AM-no-perc
    (1mAh_100_4, 1mAh_8_S1/S2/S3/S4), σ_i=0 SE-no-perc (2mAh_real_16,
    8mAh_real_11).  Tier3 ⛔ 0.  Earlier "17 broken" was inflated by archive
    DUPLICATES; real un-fixable = these degenerate-network cases only.
  • ⚠ GOTCHA: webapp reads results/<TIMESTAMP-cid>/; run_network_full_corrections
    matches by leaf name, so the first backfill on readable case-names updated
    only the archive/readable copies (webapp unchanged).  Had to RE-RUN on the
    TIMESTAMP cids (the uploads/ dir names) to update the SERVED copies.

