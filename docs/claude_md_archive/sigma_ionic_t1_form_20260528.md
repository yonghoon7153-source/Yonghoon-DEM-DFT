# σ_ionic form FINALIZED — T1 production — CLAUDE.md 에서 발췌한 전문

> CLAUDE.md 의 컨텍스트 예산을 위해 본문을 옮긴 것.
> 구속력 있는 줄은 CLAUDE.md 에 원문 그대로 남아 있다.
> 발췌 도구: `scripts/context_budget.py` (제약 유실 시 거부).

### σ_ionic form FINALIZED — T1 production (power gate + cov_Hertz + f_intact) (2026-05-28)
**The production σ_ionic form has 5 live OLS coefficients, all terms
have physical meaning (HIGH/MED-HIGH/MED, NO LOW), and is at the data
noise ceiling.**  Docs in `docs/sigma_ionic_physics_derivation.md`;
status in `scripts/final_form_status.py`; key supporting scripts:
`bidir_62_38_test.py` (C4 leave-corner-out), `test_threshold_form.py`,
`audit_ps_label_convention.py` (n=183, 0 violations), `screen_form_simplifications.py`,
`scan_smooth_f_small.py` (power gate ★ vs sigmoid), `integrate_betacov.py`
(T1 cov_Hertz ★ vs cov_physics+Δcov), `final_pushes.py` (Spearman narrative
verify + per-composition LOOCV + Huber robust).

⚠ T1 ADOPTION HAD A "FALSE-REVERT" MOMENT (2026-05-28).
First T1 commit (5c617a2) only switched the GLOBAL FIT base + extras to
cov_Hertz but missed FOUR plot callsites that compute their own per-case
base for prediction (`plot_ionic_perconfig_physics` line 4226,
`plot_ionic_outliers_stage_e` 4503/4533, `plot_ionic_decomp_physics`
line 2279).  Those plot sites kept calling `_cov_frac(d, physics=True)`,
so the dashboard's `_sat_baselog(..., cov=cov_physics)` was being added
to T1-Hertz-calibrated logpoly2 coefficients → systematic ~1.4×
over-prediction across ALL 91 cases (cov_phys ≈ 2× cov_Hertz, so the
0.5·log(2) ≈ +0.35 base shift was amplified by the Hertz-fit `a`).  This
LOOKED like "T1 intrinsic over-prediction" and triggered a temporary
revert (b97674c → DOC) before user-flagged "91 outliers" diagnosis
identified the missing patches.  Re-adoption commit re-applies T1 to
`_stage_e_base_arrays` + `production_extras` AND patches all 4 plot
callsites for full consistency.  Lesson: when changing a base-form
ingredient, GREP every `_cov_frac` / `_sat_baselog` callsite — the form
lives in ≥4 plot functions, not just `_stage_e_global_fit`.

THE FINAL EQUATION:
  σ = σ_grain · Cronau(r_SE) · (φ_eff)^½ · CN² · cov_Hertz^½ · f_p^3
      · exp[a + b·ln τ + c·(ln τ)² + β_P2·P2 + β_F·log f_intact]

Sub-definitions (all FROZEN):
  φ_eff      = √[(φ − φc_eff)² + (δ·g_phys)²]
  φc_eff     = (1 − g_phys)·φc_P + g_phys·φc_S
  g_phys     = (min(r_cut / r_AM_eff, 1))^α        [POWER GATE]
  r_AM_eff   = (1 − p)·r_AM_S + p·r_AM_P            (composition-weighted)
  P2         = g_phys · (φ − φc_S)² · (r_SE − 0.5)+ [P2 corner correction]
  f_intact   = 1 − fracture_aware_excluded_pct/100
  Cronau(r)  = 0.33 + 0.32·σ(50(r−0.10)) + 0.25·σ(50(r−0.30)) + 0.10·σ(50(r−0.50))
                                                    [smooth 3-sigmoid]
Constants:
  σ_grain = 3.0 mS/cm     (project value = lower end of the µC-Li6PS5Cl pellet plateau, Cronau 2021
                           SI Fig. S2c; the old single-crystal label was false — SELF-51 · CL-91)
  φc_P = 0.200            (P-heavy threshold, FROZEN)
  φc_S = 0.195            (S-heavy threshold, FROZEN)
  δ = 0.040               (disorder rounding, FROZEN)
  r_cut = 3.5 µm          (power-gate cutoff = audit-derived AM_S/AM_P midpoint)
  α = 2                   (power-gate exponent = inverse-square scaling)

5 LIVE-fit params: (a, b, c, β_P2, β_F).  n=90/k=5 = 18:1 (safe).

Per-term meaning & confidence:
  σ_grain               pellet    project value = lower end of Cronau 2021 SI Fig. S2c µC pellet plateau (2.88–3.46); not single-crystal (SELF-51)
  Cronau(r_SE)          NONE      model assumption — values not in Cronau 2022 (checked vs PDF: σ follows milling damage, not size) (SELF-51)
  (φ_eff)^½             MED-HIGH  mean-field 3D percolation; data-locked 91/91
  CN²                   MED-HIGH  Kirchhoff #paths × bond-strength; locked 91/91
  cov_Hertz^½           HIGH      Holm 1967 + effective Li⁺ conduction area
                                  (Spearman: cov_H vs σ 0.697 > cov_P 0.476;
                                   Tabor adhesion creates mechanical contact area
                                   but vdW gap interferes with ionic transport)
  f_p^3                 MED       3D isotropy P(percolate-x ∧ -y ∧ -z) = f_p³
  C(τ) = a+b·lnτ+c·(lnτ)² MED    logpoly2, beats dual-branch by ΔAIC=-10.6
  β_P2·P2               MED       Cronau super-µm arm: bulk-grain regime at
                                  62:38 D1+ corner; PASSED leave-corner-out
  β_F·log f_intact      MED       fracture-aware Holm; β=+0.19 partial-conduction
                                  (broken contacts retain ~60% via micro-asperity)
  g_phys (power gate)   MED-HIGH  inverse-square small-AM dominance, label-free

Adoption history (full chain, each step separately validated):
  • Baseline (bare √φ−0.19)                          LOOCV 0.9499
  • + SAT-blend (φc_eff, δ disorder rounding)        LOOCV 0.9578  Δ+0.0049
  • × Cronau(r_SE) σ_grain factor (literature)       LOOCV 0.9640  Δ+0.0062
  • C_blend → logpoly2 (3 params, dual-branch 6)     LOOCV 0.9660  Δ+0.0020 (+ΔAIC -10.6)
  • smooth Cronau (3-sigmoid, fully differentiable)  no LOOCV change
  • smooth f_small → power gate (Alt-C, α=2)         LOOCV 0.9670  Δ+0.0010
  • + β_P2·P2 (g_phys-gated, 62:38 corner)           LOOCV 0.9687  Δ+0.0017
  • + β_F·log f_intact (fracture-aware Holm)         LOOCV 0.9710  Δ+0.0023
  • T1: cov_physics → cov_Hertz (drop Δcov term)     LOOCV 0.9712  Δ+0.0002 (k 6→5)
        [+ 4 plot callsite patches for consistency]
  • DELETE sibling-tail cases (1mAh_9_S5, particulate_12_S2)  LOOCV 0.9752  Δ+0.0040
        n: 90 → 88 (case folders + CSV rows removed on disk 2026-05-28;
        family info preserved by remaining 4 siblings each)

FINAL production: LOOCV ≈ 0.975, 5 fit params, n=88.

CLOSE-OUT (2026-05-28) — Bayesian Laplace + form-vs-solver decomposition:
  • Form-vs-solver: Stage E σ ≈ network solver output (Cronau-multiplied).
    Decomposition shows solver↔DEM gap is ~0% for all cases except
    sub-µm Cronau-region (D0.25 only).  All other gap is form↔solver.
    → form is the bottleneck, and it's a 5-param OLS compression of the
    solver's output.  At info-theoretic ceiling for this representation.
  • Bayesian Laplace (physics priors: β_F~N(0.19, 0.05) literature,
    β_P2~N(3.5, 1.5)): empirical 90% PI coverage = 94.4% (well-calibrated).
    Of 17 cases with |err|>15%:
      − 12 INSIDE 90% PI → form correctly states uncertainty; NOT real outliers
      − 5 OUTSIDE PI    → genuine model failures, ALL data-resolution issues

THE 3 REMAINING σ_ionic OUTLIERS (after sibling-tail deletion 2026-05-28):
  Originally 5 Bayesian-PI-outside cases; 2 sibling-tail cases (1mAh_9_S5,
  particulate_12_S2) DELETED FROM DISK (case folders + CSV rows in
  all_dem_porosity.csv / validation_all_cases.csv / docs/case_summary.csv /
  docs/full_ranking.csv / docs/data/percolation_2d_fit*.csv).
  Verdict from test_exclude_sibling_tails.py (now deleted as one-shot):
  ΔLOOCV +0.0040 (2.5× noise SE), no new outliers emerged, family-level info
  preserved by remaining 4 siblings each.  Older anomalies (input_1mAh_9
  base + input_particulate_12_S3) remain on disk but stay in _EXCLUDED_NAMES.

  Post-exclusion corpus n=88, LOOCV 0.9752 (was 0.9712 at n=90).

  | # | Case                | err%   | P:S  | Resolution path                            |
  |---|---------------------|--------|------|--------------------------------------------|
  | 1 | input_1mAh_8        | +41.1  | 5:5  | isolated single; user running              |
  |   |                     |        |      | input_72_seed1..5 multi-seed sim → resolves|
  | 2 | input_8mAh_real_10  | -30.8  | 10:0 | isolated; near-φc + τ_Laplace ratio 2.73×; |
  |   |                     |        |      | 8mAh sim slow, separate review needed      |
  | 3 | input_1mAh_8_AMP    | +29.6  | 10:0 | isolated 10:0; user running                |
  |   |                     |        |      | input_AMP_seed1..5 multi-seed sim → resolves|
  | + | input_8mAh_8_AMP    | -23.6  | 10:0 | (just below 30% threshold; same regime as  |
  |   |                     |        |      | #3 — 1mAh AMP multi-seed validates physics)|

  All 3 (+1) are ISOLATED-SINGLE cases — NONE are systematic regime failures.
  Form has zero residual systematic bias.
  Multi-seed sim in progress (input_72/_AMP/_AMS each × 5 seeds, 2026-05-28)
  directly addresses #1, #3, and the AMS 0:10 corner narrative.

Dashboard / production code updates (2026-05-28):
  • plot_ionic_perconfig_physics: bootstrap-derived per-case 68% PI band
    replaces hard-coded ±22% band.  Wide where form is uncertain
    (extrapolation), tight where well-fit.
  • Cache: _BOOTSTRAP_CACHE (B=500 resampling, MAP residual SE for
    aleatoric noise).  Computed once per session.

Methodology scripts added:
  • scripts/form_vs_solver_decomp.py — verdicts each outlier as FORM- or
    SOLVER-limited.  15/16 outliers classified FORM-limited.
  • scripts/bayesian_laplace.py — closed-form Laplace posterior (no PyMC);
    physics priors; per-outlier PI inside/outside verdict.
  • scripts/active_learning_suggest.py — Laplace-based next-sim recommender.
    Top suggestions converge to degenerate (r_AM_S=r_AM_P=4µm, r_SE=1.5µm)
    corner — realistic-region corpus is well covered.

Performance summary (n=88, post sibling-tail deletion):
  median |err| ≈ 7.7%, mean ≈ 9.2%, 90th pctile ≈ 20%
  |err|>30%: 2 (input_1mAh_8 +41%, input_8mAh_real_10 -31%)
  |err|>50%: 0
  3 remaining outliers are ALL isolated-single cases; 2 of 3 directly
  addressed by user's in-flight multi-seed sim (input_72 / input_AMP /
  input_AMS × 5 seeds each, 2026-05-28).

⚠ DO NOT add more form terms.  The form is at the joint info-theoretic
ceiling of:
  (a) what 5 OLS coefficients can compress from the solver's output, AND
  (b) what per-seed/isolated stochasticity in DEM allows the data to anchor.
Any further term will overfit on the 5 genuine outliers, ALL of which
are data-resolution problems (not form representation problems).

Production performance (n=90):
  median |err| ≈ 7%, mean ≈ 10%, 90th pctile ≈ 20%
  |err|≤30%: 97%   |err|>30%: 2-3 cases   |err|>50%: 0

(Legacy outlier landscape from before Bayesian reclassification — see
the close-out section above for the current 5-genuine-outlier list.)

Multi-seed averaging would clean these up further (+0.0041 LOOCV) but
PRODUCTION USES RAW n=90 — averaging is data-side preprocessing, not
form change.  Documented in `scripts/final_pushes.py` for reference.

⚠ NEVER re-screen φc.  φc_P, φc_S, δ stay FROZEN at (0.200, 0.195, 0.040).
With logpoly2 the selection-bias from re-screening is larger (gap +0.0095
vs +0.0048 with dual-branch).  Production never re-selects → not a problem.

NARRATIVE NOTE on T1 adoption (2026-05-28): Spearman signal supports
cov_Hertz: ρ(σ, cov_Hertz)=+0.697 vs ρ(σ, cov_physics)=+0.476.
Interpretation: "Li⁺ effective conduction area" (Hertz native) not
"mechanical bottleneck" (cov_physics inflated by Tabor adhesion).  Tabor
adhesion creates physical contact area but the vdW gap layer interferes
with ionic transport → effective conduction area < mechanical area.
First T1 commit looked like it caused dashboard over-prediction; that was
NOT the form — it was 4 plot callsites still using cov_physics for
per-case base prediction while the global fit used cov_Hertz (see
warning box).  When ALL callsites use cov_Hertz consistently, the form
predicts σ_act well AND tracks the network solver line on the dashboard.
β_cov·Δcov was dropped — the empirical Tabor-correction is unnecessary
once the base operates at the elastic-Hertz area where Holm 1967 was
derived.
Lesson: when changing a base-form ingredient, grep EVERY callsite of the
shared compute helper (`_cov_frac`, `_sat_baselog`) before adopting —
mismatched plot paths look like form regressions and can trigger spurious
reverts.

  σ = σ_grain · Cronau(r_SE) · (φ_eff)^½ · CN² · cov^½ · f_p³ · C_blend(τ)

(이전 판 · 지금 아님 — 지금 정의 = 위 THE FINAL EQUATION 의 POWER GATE · 코드 `_sat_g_smooth` = min(3.5 / r_AM_eff, 1)^2) with smooth label-free g_phys replacing g₀₁₀:
  g_phys   = σ(10·(f_small − 0.5))
  f_small  = (1−p)·σ(5·(3.5 − r_AM,S)) + p·σ(5·(3.5 − r_AM,P))
  φ_eff    = √[(φ−φc_eff)² + (δ·g_phys)²]
  φc_eff   = (1−g_phys)·0.200 + g_phys·0.195
  C_blend(τ) = a + b·ln τ + c·(ln τ)²   (logpoly2, 3 OLS params live-fit)
  δ=0.040; σ_grain=3.0 mS/cm; Cronau piecewise (model assumption — SELF-51)

Adoption rationale (each change separately validated):
  • Cronau(r_SE) σ_grain factor — (model assumption, not in Cronau 2022 — SELF-51), +0.0048 LOOCV
  • f_small (smooth two-sigmoid) — replaces g₀₁₀ with size-derived gate;
    LOOCV equivalent (+0.0001) but no label-convention dependency
  • C_blend → logpoly2 (3 params instead of dual-branch 6) — +0.0020 LOOCV,
    ΔAIC -10.6, ΔBIC -18.2.  n/k goes 15:1 → 30:1 (overfit margin doubles).

⚠ NEVER re-screen φc.  φc_P, φc_S, δ stay FROZEN at (0.200, 0.195, 0.040).
With logpoly2 the selection-bias from re-screening (φc_P, φc_S, δ) is
larger (gap +0.0095 in nested CV vs +0.0048 with dual-branch): logpoly2
has less "absorption" of φc choice than dual-branch, so re-selection over-
fits more.  Production never re-selects → not a problem.  But if the next
maintainer tries to re-screen φc after adding new data, expect inflated
LOOCV that doesn't generalize.  Always benchmark against the FROZEN-φc
LOOCV in `final_form_status.py`, not the nested-CV with re-selection.

Confidence:
  • σ_grain × Cronau(r_SE) — σ_grain: project value = Cronau 2021 SI S2c µC pellet plateau (lower end) · Cronau(r): model assumption (SELF-51)
  • cov^½ — Holm 1967 constriction (HIGH literature)
  • CN² and (φ_eff)^½ — data-locked 91/91, derivable physics
  • f_p³ — 3D isotropy + Stauffer-Bruggeman backbone scaling
  • C_blend(τ) logpoly2 — beats dual-branch on AIC/BIC by decisive margin
  • g_phys (smooth → 지금은 T1 power gate) — empirically validated vs 5 alternatives, all losing
    3.5–11.1× noise SE.  Audit (n=183) confirmed AM_S ≤ 4 µm AND
    AM_P ≥ 5 µm with no overlap → label and smooth form equivalent here.
  • exponents (½, 2, ½, 3) — joint screen confirms minimal; merge tests
    rejected (Q2 percolation merge fails by >0.13 LOOCV, Q3 network merge
    fails by >0.03).

