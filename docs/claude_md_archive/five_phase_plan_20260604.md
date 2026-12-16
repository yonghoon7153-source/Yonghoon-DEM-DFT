# 5-phase plan — CLAUDE.md 에서 발췌한 전문

> CLAUDE.md 의 컨텍스트 예산을 위해 본문을 옮긴 것.
> 구속력 있는 줄은 CLAUDE.md 에 원문 그대로 남아 있다.
> 발췌: 줄 · 조각 단위 남김 목록 (블록 B 제안 A) 으로 — `scripts/context_budget.py` 는 빈 줄 없는 절을 문단으로 못 나눠 거부했다.

### 5-phase plan (agreed order: sequential 1→5)
- **Phase 1 COMPLETE (2026-06-04)** — transport-property triad (σ_ionic / σ_electronic /
  σ_thermal):
  - σ_ionic — DONE 2026-05-28 (LOOCV 0.9752, n=88, 5 params, Bayesian PI
    well-calibrated, 3 isolated outliers documented).
  - σ_electronic — **Stage 22.5 FINAL 2026-06-03** (LOOCV 0.9531, R² 0.9613,
    n_fit=76, **8 LIVE OLS + 2 LOCKED**).  Successor to Stage 22 (12 OLS)
    after full-ablation screen found 4 weak terms (β_v, β_AC, β_fpth,
    β_logrSE) dropped jointly **IMPROVES** LOOCV +0.006 and lifts n/k from
    6.3:1 to **9.5:1**.  See "σ_electronic Stage 22.5 FINALIZED" section
    below for ablation results, EXCL Rounds 5-6, dedup bug fix, and the
    σ_AM(e) UI separation patch.
  - σ_electronic — Stage 21 checkpoint 2026-06-01 (LOOCV 0.9573, R² 0.9712,
    n=86/fit=76, 14 OLS params, σ_ionic-grade).  SUPERSEDED by Stage 22.5
    after corpus expansion (76 → 97) exposed Stage 21 over-fit.
    See "σ_electronic Stage 21 FINALIZED" section below for full derivation,
    coefficients, EXCL justifications, and remaining outlier characterization.
  - σ_electronic — earlier checkpoint 2026-05-29 (LOOCV 0.88, R² 0.92, n=65, 8 params,
    Bayesian PI 98.5% coverage, 1 OUTSIDE-PI outlier).  Production form (SUPERSEDED):
        σ_e = σ_AM · φ_AM^2.83 · f_p_e^1.21
              · exp(-1.01·p_amp + 0.10·log r̄_AM - 0.36·log(T/d_AM))
              · exp[0.05 + 2.19·ln τ - 1.41·(ln τ)²]
        σ_AM = 50 mS/cm (모델 기준값 — 옛 라벨 "literature reference" 는 철회 · 원장 CL-92: 측정 NCM811 4.1–5.2 mS/cm 의 약 10 배)
        → σ_AM_eff(S-heavy single-crystal NCM) ≈ 10 mS/cm   [A1 정정: 소입자 AM_S=single, GB無 → σ_e↑]
        → σ_AM_eff(P-heavy polycrystalline NCM) ≈ 5 mS/cm    [대입자 AM_P=poly, GB감소]
    Stack-up (Stage 0 → 4 progression):
      Stage 0 (σ_ionic-style locked) LOOCV -0.76
      Stage 2 (joint OLS, no phantom filter) +1.22 → 0.46
      + phantom raw-required filter +0.02 → 0.48
      + fallback flag filter (v2) +0.21 → 0.69
      Stage 4 (composition + thickness) +0.07 → 0.76
      + top-5 outlier exclusion +0.12 → 0.88  ← PRODUCTION
    Excluded cases (5 in _EXCLUDED_NAMES_EL):
      input_1mAh_6_S1 (σ=33, family tail), input_8mAh_1 (σ=0.55, anomaly low),
      input_6mAh_real_10 (isolated), input_S_2 (ALSO σ_ionic outlier,
      r_AM_S=4µm borderline), input_particulate_5 (ALSO σ_ionic outlier,
      0:10 r_SE=0.5 corner).  Plus 6 phantom + 99 fallback-flagged auto-filtered.
    Remaining genuine failure (1 case, OUTSIDE Bayesian PI):
      input_1mAh_5_AMS — σ=8.2, form=12.9 (+57%), AM_S-only with unusual
      structural metrics (specific 5_AMS pattern, needs sibling sim to
      confirm if per-seed noise vs systematic).
    Methodology toolkit used (mirrors σ_ionic): electronic_nested_cv.py,
    electronic_audit.py, electronic_fallback_audit.py, electronic_resid_scan.py,
    electronic_outlier_impact.py, electronic_bayesian_laplace.py.
    Ground truth: network solver's `electronic_sigma_full_mScm` (Kirchhoff,
    untouched).  Target chain (raw-required + fallback-flag aware):
      stage_e (Hertz Stage E preferred) → raw → stage_e_physics → physics
      [stage_e_physics rejected if stage_e_source['sigma_e_physics'] = fallback]
    Dashboard UI v7: phantom σ_e / κ rows display '—' when raw missing OR
    fallback flag fired (suppress_phantom_sigma_rows in inject_stage_e_rows).
  - σ_thermal — **Stage T1 FINAL 2026-06-04** (LOOCV 0.9028, R² ≈0.96,
    n_fit=82 after σ_e EXCL applied, 14 features Ridge α=0.05 — refined from
    16 by dropping 2 over-fit terms; A/B/C screen confirmed Ridge irreducible
    vs pure power-law 0.59 / Bruggeman EMT neg-R²).  See
    dedicated "σ_thermal Stage T1 FINALIZED" section below.
- **Phase 1 (grade_engine expose) — DONE** (commit 9785bbf): expose
  grade_engine's ~30 derived metrics (Q_gravimetric, ASR_*, τ_Laplace,
  cycle-stable, 분극 η …) as `grade:<label>` params in the group-compare
  tool. Helpers: `grade_engine.axis_values()` + `map_input_params()`.
- **Phase 2 — single data layer**: per-case unified vector =
  full_metrics ∪ grade-axis ∪ fracture ∪ viewer_aux; make it the single
  source for ML training matrix + plot pool + predict targets. Extend
  `webapp/predictor_engine.py` `load_training_data` to include the
  grade/aux derived targets.
- **Phase 3 — ML predictor learns the full metric set** (design knobs →
  all metrics), per-target CV R².
- **Phase 4 — predicted numbers → 2D image**: add a "targets-only" entry
  point to `scripts/extract_2d_microstructure.py synthesize_microstructure`
  (no atoms.csv needed) so predictor output drives the 2D synth.
- **Phase 5 — layered composite cathode**: per-layer config synth +
  z-stacking with smooth interfaces (synth already does z-bands).

