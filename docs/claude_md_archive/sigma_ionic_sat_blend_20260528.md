# Stage-E σ_ionic form: SAT-blend ADOPTED — CLAUDE.md 에서 발췌한 전문

> CLAUDE.md 의 컨텍스트 예산을 위해 본문을 옮긴 것.
> 구속력 있는 줄은 CLAUDE.md 에 원문 그대로 남아 있다.
> 발췌: 줄 · 조각 단위 남김 목록 (블록 B 제안 A) 으로 — `scripts/context_budget.py` 는 빈 줄 없는 절을 문단으로 못 나눠 거부했다.

### Stage-E σ_ionic form: SAT-blend ADOPTED; 62:38 ruled out (2026-05-28)
Production fixed Stage-E/physics form is now **SAT-blend** (in
`generate_comparison_plots._sat_baselog`, used by `ionic_fit_stage_e`,
`ionic_perconfig_physics`, the outlier diag, and the global fit corpus):
`σ = C_blend(τ)·σ_grain·(φ_eff)^0.5·CN²·cov^0.5·f_p³`, with composition-
dependent threshold `φc_eff=(1−g010)·0.200 + g010·0.195` and near-0:10
saturation `φ_eff=√((φ−φc_eff)²+(0.040·g010)²)`, `g010=σ(−10·(p−0.5))`,
p=AM_P fraction. C_blend(τ) still refits live; φc_P/φc_S/δ are FROZEN.
- **Validated by nested CV** (`scripts/nested_cv_sat.py`): unbiased LOOCV
  0.9488→0.9532 (+0.0045 ≈ 2.8× noise SE) — real, not selection bias
  (naive full-data LOOCV 0.958 had +0.0046 bias). Replaces bare √(φ−0.19).
- **62:38 / 0:10 outliers are INTRINSIC — do NOT re-try size/GB terms.**
  Nested CV rejected both candidates OVER SAT-blend: log r_SE size Δ=−0.0010,
  sub-µm GB penalty (Cronau-mirror, sigmoid r_SE<0.5µm) Δ=−0.0008 (β=−0.106,
  right sign but sub-noise). Synthetic proves the GB arm WOULD catch a clean
  sub-µm drop (Δ=+0.074), so the real 62:38 3× spread at fixed (62:38, r_SE)
  is NOT a clean deterministic sub-µm effect — packing/stochastic. Only levers
  left: MORE 62:38×packing data, or probabilistic (±band) prediction.
- **Cronau σ_grain factor ADOPTED (2026-05-28).** Per Stage-E itself
  (`run_network_full_corrections.py:88`), σ_grain depends on r_SE: 1.0 ≥0.5µm,
  0.90 at 0.3–0.5, 0.65 at 0.1–0.3, smooth to 0.33 ≤30nm. This is an SE
  MATERIAL property (amorphization at sub-µm), NOT a GB/geometric correction.
  ⛔ 정정 2026-09-25 (`SELF-51`): *"literature factor"* 는 거짓이었다 — 정본 카드 `cronau2022_wet_milling_particle_size_ionic_conductivity`
  로 원문 확인: Cronau 2022 (Li₅.₅PS₄.₅Cl₁.₅ 습식 볼밀링) 에 이 구간값들이 **없고** (최소 입경 ≈1 µm), 그 논문 자신의 데이터는 σ 가
  입경이 아니라 **밀링 손상**을 따른다 (2 h → 50 h 에 입경은 ~1 µm 로 거의 그대로인데 σ 1.73 → 0.36 mS/cm, 본문 값).
  ⇒ Cronau(r_SE) = **출처 없는 모델 가정** (값·동결은 그대로 — 폼을 바꿀지는 저자 결정).  (아래 원문은 이력으로 둔다.)
  Applied as a FIXED literature factor (no fit, no DoF) to the production
  σ_grain: `σ_grain_eff = 3.0 × Cronau(r_SE)` in `_sat_baselog`. LOOCV (frozen
  φc/δ) 0.9579 → 0.9622 (Δ=+0.0043, even with only 1/91 sub-0.5µm in the
  current corpus). This is why every geometric/coverage/size correction TERM
  failed — wrong location: the missing physics was in the σ_grain prefactor,
  not a multiplicative correction term. exp_S scan: 91/91 folds pick 0.5
  (mean-field) — percolation exponent is fine as-is.
- **Excluded case (per-seed sim anomaly, 2026-05-28).** `input_particulate_12_S3`
  filtered from the analysis corpus (`nested_cv_sat._EXCLUDED_NAMES`). At the
  same design point (φ=0.275, CN=3.3, r_SE=1.5µm) the 5 sibling seeds (base, S1,
  S2, S4, S5) cluster σ_act 0.030–0.045 (median 0.038); S3=0.020 is half the
  sibling median → isolated seed anomaly, not a form failure. The audit
  family-check (`scripts/audit_outliers_factors.py`) found it via meta.json
  sibling lookup.  Production form predicted ~0.034 (matching the sibling
  range), so the +74% "outlier" was the case, not the model.
- **POST-Cronau extras ALL rejected; ablation shows form is balanced (2026-05-28).**
  Re-running the residual diagnostic AFTER Cronau adoption surfaced new strong
  signals in the D1/D1.5 62:38 subset (path_hop_area +0.82, se_cn_eff_area +0.80,
  stress_cv −0.82) — but all three failed LOOCV-with-feat (Δ between −0.0015 and
  −0.0019, β≈0) because the strong signal is concentrated in ~4 cases (62:38
  large-SE) and dilutes globally. SAME pattern as the rejected contact-quality
  family. Term-by-term ablation (`section 8` of nested_cv_sat.py) on the full
  base (LOOCV 0.9622) shows: CN²=−0.307, (φ_eff)^0.5=−0.134, cov^0.5=−0.033,
  f_p³=−0.015, C_blend(τ)=−0.0057, Cronau=−0.0043. CN² and the percolation φ
  term carry ~90% of the fit; nothing redundant. ionic σ work is COMPLETE.
- **CONTACT-QUALITY hypothesis ALSO rejected (2026-05-28).** The resid diagnostic
  (`scripts/resid_diag_62_38.py`) showed am_se_cn (AM-SE contact COUNT) corr
  **−0.81** and coverage_AM_S **+0.79** in the 62:38 subset (n=15) — looked like
  the missing physics (contact quality vs quantity). But nested CV rejected ALL
  of: am_se_cn surf-wt ungated (Δ=−0.0015) AND g_010-gated (Δ=−0.0023, WORSE),
  coverage_AM Hertz/physics/Δ% (Δ=−0.0008/−0.0036/−0.0015), r_SE/r_AM size ratio
  (Δ=−0.0008). The −0.81 was small-sample (n=15) overfitting — does NOT
  generalize; gating to 0:10 makes it worse. DO NOT re-try am_se_cn / coverage /
  size-ratio / GB / size terms for 62:38 — the whole contact-quality+size
  hypothesis space is rigorously exhausted. 62:38 is intrinsic; SAT-blend
  (0.9488→0.9532) is the ceiling. Levers: data, or probabilistic ±band.

