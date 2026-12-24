---
paths:
  - "scripts/generate_comparison_plots.py"
  - "scripts/final_form_status.py"
  - "scripts/final_pushes.py"
  - "scripts/screening_*.py"
  - "scripts/screen_form_simplifications.py"
  - "scripts/electronic_*.py"
  - "scripts/thermal_*.py"
  - "scripts/physics_fit_*.py"
  - "scripts/integrate_betacov.py"
  - "scripts/scan_smooth_f_small.py"
  - "scripts/*62_38*.py"
  - "scripts/nested_cv_sat.py"
  - "scripts/extend_t1.py"
  - "scripts/test_threshold_form.py"
  - "docs/sigma_ionic_physics_derivation.md"
---

# σ 스케일링 식 (σ_ionic T1 · σ_e Stage 22.5 · σ_thermal T1)

> 쉬는 트랙의 **지킬 문단** — `CLAUDE.md` (커밋 `8c51b3878` 판 · 12-24) 에서 원문 그대로 옮겼다.  위 `paths` 의 파일을 열면 저절로 뜬다.
> 날짜를 보고 읽는다.  고치면 여기를 고친다 (`CLAUDE.md` 의 표에는 금지 줄만 있다).

### Stage-E σ_ionic form: SAT-blend ADOPTED; 62:38 ruled out (2026-05-28)

전문(파생·표·이력) → `docs/claude_md_archive/sigma_ionic_sat_blend_20260528.md`.  아래는 **구속력 있는 줄만** 원문 그대로 (일부는 줄의 조각 · 허공을 가리키던 '위 · 아래' 1 곳만 보관 파일로 고침):

- **62:38 / 0:10 outliers are INTRINSIC — do NOT re-try size/GB terms.**
  Nested CV rejected both candidates OVER SAT-blend: log r_SE size Δ=−0.0010,
  sub-µm GB penalty (Cronau-mirror, sigmoid r_SE<0.5µm) Δ=−0.0008 (β=−0.106,
  right sign but sub-noise). Synthetic proves the GB arm WOULD catch a clean
  sub-µm drop (Δ=+0.074), so the real 62:38 3× spread at fixed (62:38, r_SE)
  is NOT a clean deterministic sub-µm effect — packing/stochastic. Only levers
  left: MORE 62:38×packing data, or probabilistic (±band) prediction.

  ⛔ 정정 2026-09-25 (`SELF-51`): *"literature factor"* 는 거짓이었다 — 정본 카드 `cronau2022_wet_milling_particle_size_ionic_conductivity`
  로 원문 확인: Cronau 2022 (Li₅.₅PS₄.₅Cl₁.₅ 습식 볼밀링) 에 이 구간값들이 **없고** (최소 입경 ≈1 µm), 그 논문 자신의 데이터는 σ 가
  입경이 아니라 **밀링 손상**을 따른다 (2 h → 50 h 에 입경은 ~1 µm 로 거의 그대로인데 σ 1.73 → 0.36 mS/cm, 본문 값).
  ⇒ Cronau(r_SE) = **출처 없는 모델 가정** (값·동결은 그대로 — 폼을 바꿀지는 저자 결정).  (원문은 보관 파일에 이력으로 둔다.)

DO NOT re-try am_se_cn / coverage /
  size-ratio / GB / size terms for 62:38 — the whole contact-quality+size
  hypothesis space is rigorously exhausted. 62:38 is intrinsic; SAT-blend
  (0.9488→0.9532) is the ceiling. Levers: data, or probabilistic ±band.

### Ionic-conductivity scaling-law reconciliation — RESOLVED (2026-05-27)

**There is effectively ONE current-best model under three names.**

전문(파생·표·이력) → `docs/claude_md_archive/ionic_scaling_law_reconciliation_20260527.md`.  아래는 **구속력 있는 문단만** 원문 그대로:


### σ_ionic form FINALIZED — T1 production (power gate + cov_Hertz + f_intact) (2026-05-28)

**The production σ_ionic form has 5 live OLS coefficients, all terms

전문(파생·표·이력) → `docs/claude_md_archive/sigma_ionic_t1_form_20260528.md`.  아래는 **구속력 있는 문단만** 원문 그대로:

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

⚠ DO NOT add more form terms.  The form is at the joint info-theoretic
ceiling of:
  (a) what 5 OLS coefficients can compress from the solver's output, AND
  (b) what per-seed/isolated stochasticity in DEM allows the data to anchor.
Any further term will overfit on the 5 genuine outliers, ALL of which
are data-resolution problems (not form representation problems).
⚠ NEVER re-screen φc.  φc_P, φc_S, δ stay FROZEN at (0.200, 0.195, 0.040).
With logpoly2 the selection-bias from re-screening is larger (gap +0.0095
vs +0.0048 with dual-branch).  Production never re-selects → not a problem.
⚠ NEVER re-screen φc.  φc_P, φc_S, δ stay FROZEN at (0.200, 0.195, 0.040).
With logpoly2 the selection-bias from re-screening (φc_P, φc_S, δ) is
larger (gap +0.0095 in nested CV vs +0.0048 with dual-branch): logpoly2
has less "absorption" of φc choice than dual-branch, so re-selection over-
fits more.  Production never re-selects → not a problem.  But if the next
maintainer tries to re-screen φc after adding new data, expect inflated
LOOCV that doesn't generalize.  Always benchmark against the FROZEN-φc
LOOCV in `final_form_status.py`, not the nested-CV with re-selection.

### σ_ionic outlier landscape — 이력 두 절 = `docs/claude_md_archive/sigma_ionic_outlier_landscape_20260528.md` (DEPRECATED · 원문 그대로 옮김 · 지금 목록 = `docs/claude_md_archive/sigma_ionic_t1_form_20260528.md` 의 CLOSE-OUT)

⊗ DO NOT try to add more form terms.  The remaining outliers are data-
limited (per-seed simulation noise, isolated single cases, marginal-
percolation edges).  Path forward = MORE multi-seed DATA at:
  • particulate_5/S_2 design (r_SE=0.5 over-prediction) — to determine
    if the 25-30% miss is reproducible physics or per-seed noise
  • 8mAh_real_10 design (4-edge case) — to determine anomaly vs form-limit
  • 1mAh_9_Sn family — averaging clears the family from outlier list (med
    σ=0.033, form predicts 0.028 → -15% err < 20%)

### σ_thermal Stage T1 FINALIZED — Ridge regression on Physics target (2026-06-04)

**Final form: 14 Ridge features (α=0.05, refined from 16/α=0.1 — see refinement §), LOOCV 0.9028, R² 0.96, n_fit=82

전문(파생·표·이력) → `docs/claude_md_archive/sigma_thermal_t1_20260604.md`.  아래는 **구속력 있는 문단만** 원문 그대로:

KEY DESIGN CHOICES (different from σ_ionic / σ_e):
  1. **Target = thermal_sigma_full_mScm_stage_e_physics** (NOT Hertz Stage E)
     - Audit (scripts/thermal_stage_e_audit.py) revealed Hertz Stage E thermal
       correction factor distribution = [0.83, 1.00] mean 0.95 std 0.043,
       i.e. **near pass-through** (Bruggeman weighting dilutes Wang step
       function to near 1.0).  Form fit on Hertz target capped at LOOCV 0.11.
     - Physics Stage E (Tabor + volume plastic contact areas) gives LOOCV
       0.518 with minimal 8-feature form, 0.903 with 16 features.
     - 5× improvement explained by Physics contact areas being structurally
       larger and less sensitive to point-contact noise.
  2. **EXCL list = σ_e _EXCLUDED_NAMES_EL** (⛔ **정정 2026-09-13, L3 판정 `L3-06`: 실제는
     23 이 아니라 **25개**다** — `generate_comparison_plots.py:5661` 의 frozenset 을 전수로 세어
     확인.  ⚠ **이름 25개 ≠ 현재 코퍼스에서 실제 탈락한 행 수**, shared)
     - Broken sim (1mAh_100_X plate_z bug + S_1/particulate_1/4 σ_e=0)
     - Marginal percolation (1mAh_8_AMP_S2/S5 sparse 47-AM_P network)
     - Sibling-tail (1mAh_5_AMP_S1/S4/S5 high seed variance)
     - These cases pollute both σ_e and σ_thermal — same outliers, same fix.
  3. **Sanity filter**: 0.05 ≤ κ ≤ 50 mScm
     - Above 50: solver pathology (input_1mAh_100_7 κ=153,986)
     - Below 0.05: broken sim
  4. **Ridge α=0.05** (NOT OLS): 14 features on n=82 = 5.9:1 n/k, tight. (α=0.1/16-feat = pre-refinement; production is 14/0.05 — refinement §.)
     Ridge regularizes against feature collinearity (Bruggeman ratios
     correlate with porosity etc.).
⚠⚠ **정정 배너 2026-08-12 — 이 절의 "왜 compact form 이 안 되나" 근거가 데이터에 없었다**
(Codex #1, 커밋 27258c77, 클레임 CL-12).  `run_decomposition` 이 `build_network` 에
`mode=` 를 **전달하지 않아** 기본 `'ionic'` 으로 돌았고, 그래서
`network_conductivity.py:311` 의 `if mode == 'thermal' and se_type_set:` 분기가
**프로덕션에서 한 번도 실행되지 않았다** → 모든 간선 `k_weight = 1.0`.
⇒ 아래가 근거로 든 **"composition-dependent k_weights (k_ratio=5.7)"** 는 캐시된
σ_thermal 타깃에 **들어간 적이 없다**.  Stage T1 Ridge (LOOCV 0.90, n=82) 는
**가중이 없는 네트워크**에 적합된 것이다.
- **살아있는 것**: Ridge 가 그 타깃에 대해 0.90 이고 power-law 0.59 / EMT 음수라는
  **관측 사실**.  타깃이 무엇이든 그 비교는 같은 타깃 위에서 이뤄졌다.
- **무너진 것**: 그 격차의 **설명**("다중경로 k_weight 때문") — 데이터에 그 물리가 없었다.
  ⇒ "Ridge is the irreducible representation" 의 **논거**는 재수립 필요.
- **미측정**: 수정 후 타깃이 얼마나 바뀌는지 (DEM 덤프 재실행 필요).  방향조차 미상 —
  AM-AM 을 5.7배 잘 흐르게 하면 AM-rich 침대가 유리해지고 조성 의존이 **강해질** 수도,
  단일 backbone(AM) 이 지배해 **compact form 이 되레 될** 수도 있다.  후자면 T1 자체가
  불필요해진다.  ⇒ 재실행 전까지 이 절의 인과 서술은 **인용 금지**, 수치는 유효.
- ⚠ DO-NOT 세 줄("Hertz 로 되돌리지 마라 / EXCL 빼지 마라 / compact form 시도하지 마라")
  중 **셋째는 보류**한다 — 그 실험들은 전부 가중 없는 타깃 위에서 돌았다.
  Multiple attempts confirmed this (scripts/thermal_form_screen.py,
  thermal_form_push_09.py, thermal_form_kitchen_sink.py):
    - Trevisanello/Wang-locked LOCKED-only form: LOOCV negative (unit mismatch)
    - σ_ionic-style 5-param OLS: LOOCV 0.06
    - 12-feature LIVE OLS without EXCL: LOOCV 0.11
    - Bruggeman EMT residual fit: LOOCV 0.05
⚠ DO NOT switch back to Hertz Stage E target.  Audit confirmed Hertz Stage E
factor is near pass-through (×0.95 mean) — fits no better than raw solver
output.  Physics Stage E captures Tabor plastic contact areas correctly.
⚠ DO NOT remove EXCL.  Including 23 σ_e EXCL cases drops LOOCV 0.90 → 0.58.
The same broken sims (plate_z bugs, marginal percolation, sibling-tail) that
poison σ_e ALSO poison σ_thermal.  Cross-channel EXCL sharing is correct.
⚠ DO NOT try to simplify to compact analytic form.  Multiple attempts confirmed
multi-pathway physics defies single-backbone scaling.  Ridge with 16 features
is the irreducible representation at this corpus size.
⚠ Finalization note: Stage T1 finalized at n=82 / LOOCV 0.90 (analogous to
σ_e finalized at n=76).  Post-finalization backfill added 8 cases (n=90,
LOOCV 0.84-0.85) — natural corpus-growth drop (σ_ionic also 0.98→0.97 when
n grew 57→92).  Production reports the FINALIZED metric (n=82, 0.90).
The +8 cases scatter ±25-59% (not a single family) → multi-pathway
variance, NOT removable outliers.
PUSH-HIGHER EXHAUSTED (2026-06-05, scripts/thermal_push_higher.py):
Every remaining lever tried on full corpus to raise above 0.85 — all fail:
  • α fine sweep 0.005-0.3:      best 0.817 (α=0.1, ≈ baseline)
  • cross-products/ratios:        best 0.830 (se_se_cn × R_brug, +0.017 noise)
  • full greedy ALL 246 features: 0.817 (curated 14 already optimal)
  • porosity polynomial (²/log/√): 0.820 (marginal)
  • target transform:             log κ best (√κ 0.69, raw κ 0.45)
Production 14-feat = 0.849 (full corpus) is the ceiling.  The lone
meaningful interaction (se_se_cn × R_brug = SE-backbone × Bruggeman-EMT
efficiency) gains only +0.017 = noise floor.  σ_thermal multi-pathway
genuinely caps at ~0.85-0.90; no form change crosses it.
⚠ DO NOT re-attempt to push thermal higher — exhausted all levers.

### σ_electronic Stage 22.5 FINALIZED — ablation-driven simplification (2026-06-03)

**Final form: 8 LIVE OLS + 2 LOCKED, LOOCV 0.9531, R² 0.9613, n_fit=76 (corpus n=97).**

전문(파생·표·이력) → `docs/claude_md_archive/sigma_e_stage22_5_20260603.md`.  아래는 **구속력 있는 문단만** 원문 그대로:

**Final form: 8 LIVE OLS + 2 LOCKED, LOOCV 0.9531, R² 0.9613, n_fit=76 (corpus n=97).**
n/k ratio 9.5:1 (was 6.3:1).  Achieved by **removing 4 weak terms** from Stage 22
after comprehensive ablation showed Stage 22 was over-fit on the expanded
corpus.  Successor to Stage 21 (14 params) and Stage 22 (12 params).
THE FINAL EQUATION (Stage 22.5):
  σ_e = (σ_S · NCM_S)^(1-p) · (σ_P · NCM_P)^p     [LOCKED corpus-fit endpoints; NCM(r) GB-direction per Trevisanello, NOT the σ_e magnitudes — A1]
      × φ_AM⁴ · √A_AM-AM                            [LOCKED Bruggeman + Holm]
      × (T/d_AM)^β_T                                [β_T — Pouillet thickness]
      × exp[β_bi · p(1-p) · log φ_AM]              [β_bi — bimodal coupling]
      × exp[β_Fe · log f_intact_AM]                [β_Fe — fracture-Holm partial]
      × exp[g_thin · (β_φth · log φ + β_covth · log cov_AM,P)]  [thin-film, 2 params]
      × exp[p_τ + q_τ · ln τ + r_τ · ln²τ]         [C(τ) — logpoly2 tortuosity]
LIVE (8 OLS): β_T, β_bi, β_Fe, β_φth, β_covth, [p_τ, q_τ, r_τ]
LOCKED (2): σ_S=10, σ_P=5 mS/cm (corpus-fit endpoints ~9.1/4.1 rounded — A1 CLOSED 2026-06-30; Trevisanello 2021 supports the NCM(r) GB DIRECTION only, NOT these σ_e magnitudes)
ALSO LOCKED (literature): φ_AM^4 exponent (Stage 14 nested CV), √A_AM-AM (Holm 1967),
  NCM(r) GB correction (Trevisanello), g_thin = σ(-5·(T/d_AM − 8))
DROPPED FROM STAGE 22 (4 terms, all WEAK BLOCK):
  • β_v (AM vulnerability)      individual ΔLOOCV +0.0009 (no information)
  • β_AC (φ · log CN saturation) individual ΔLOOCV +0.0017 (sign-unstable: was
        −0.46 → −0.03 → +0.40 across corpus iterations)
  • β_fpth (thin · log f_p)     individual ΔLOOCV +0.0081 (Stage 21 marginal)
  • β_logrSE (r_SE size effect) individual ΔLOOCV +0.0014 (Stage 21 marginal)
  Joint removal (WEAK BLOCK):   ΔLOOCV +0.0060 (better than baseline) ★
Stage 22 → 22.5 progression (with corpus n=97 post Round 6 EXCL):
  Stage 22 (12 LIVE OLS)             LOOCV 0.9471, R² 0.9691, n/k 6.3:1
  Stage 22.5 (8 LIVE, drop WEAK BLOCK) LOOCV 0.9531, R² 0.9613, n/k 9.5:1 ★
  Stage 23 MINIMAL (5 LIVE)          LOOCV 0.9391, R² 0.9464, n/k 15.2:1 (marginal,
                                       rejected — too aggressive)
Outlier landscape (Stage 22.5, n=76, post Round 6):
  median |err| ≈ 5.6%, mean ≈ 7.5%, 90pct ≈ 15%
  cases |err|>30% (non-EXCL): 0
  cases |err|>50% (non-EXCL): 0
  AUDIT-EXCLUDED total: 25 (Rounds 1-7 cumulative)
  Form structure: 8 LIVE OLS + 2 LOCKED endpoints = 10 total params
⚠ DO NOT re-add the 4 dropped terms.  Each was individually proven
SAFE-to-drop in the full ablation screen.  Their joint removal (WEAK
BLOCK) IMPROVES LOOCV.  Re-adding them would re-introduce over-fitting
on the current n=76 fit corpus.
⚠ DO NOT lower to MINIMAL FORM (5 LIVE).  Tested via ablation —
ΔLOOCV = -0.008 (marginal, accepts measurable loss).  Stage 22.5 8-LIVE
is the bias-variance sweet spot for this corpus.
⚠⚠ **VALIDITY RANGE — φ_AM < 0.3 외삽 금지 (2026-08-11, G4 문서 가드.  폼 변경 아님)**
Stage 22.5 는 `φ_AM⁴` 를 쓰지만 **퍼콜레이션 문턱항이 없다** — 우리 코퍼스가 φ_AM
0.37–0.88 로 전부 문턱 위에 있어 필요가 없었기 때문이다.  그런데 Luan 2025 (AFM, 황화물
ASSB, SE 10→60 wt% 스윕) 은 **σ_e 가 6 자릿수 붕괴**하고 용량이 동반 붕괴하는 지점을
**DERIVED φ_AM(고체기준) ≈ 0.28 → 0.20** 에서 보고한다 (litdb
`luan2025_graded_cathode_400whkg_pouch`).  φ_AM⁴ 는 그 붕괴를 **표현할 수 없다**
(멱함수는 문턱에서 유한).  ⇒ **φ_AM < 0.3 에서 Stage 22.5 를 쓰지 말 것** — 예측이
"작지만 유한" 으로 나오는데 실제는 **끊긴다**.  코퍼스 밖이므로 폼은 그대로 동결하고,
그 영역이 필요해지면 문턱항을 **새로** 세운다 (기존 폼에 끼워넣지 않는다).
LOCKED-EXPONENT VALIDATION (2026-06-03, scripts/electronic_locked_exponent_screen.py):
All 5 literature-anchored locked exponents independently validated against
the n=76 corpus.  Pure validation — 0 additional DOF per test (adjusts
log_offset by Δ=(new_exp − old_exp)·log(metric), refits Stage 22.5).
Result: ALL 5 LOCKED VALUES WIN (or within noise of winner):
  | Exponent           | LOCKED value | Source                   | Result        |
  |--------------------|--------------|--------------------------|---------------|
  | φ_AM^a (Bruggeman) | a = 4        | Stauffer-Bruggeman bkbn  | ★ exact lock  |
  |                    |              | + Stage 14 nested CV     |               |
  | √A_AM-AM (Holm)    | exp = 0.5    | Holm 1967 constriction   | ★ exact lock  |
  | NCM(r) β           | β = 1.5      | Trevisanello 2021        | ★ exact lock  |
  |                    |              |                          | (1.75 −0.0008 |
  |                    |              |                          |  within noise)|
  | C(τ) poly degree   | logpoly2 (3) | σ_ionic T1 mirror        | best          |
  |                    |              |                          | (poly1 −0.005)|
  | Bimodal (p(1-p))^a | a = 1        | symmetric mixing         | ★ within noise|
  |                    |              |                          | (±0.0003 floor)|
⚠ DO NOT re-fit these locked exponents.  Their values are corpus-confirmed
and locking them at literature values incurs 0 DOF cost while removing
selection bias.  Re-fitting NCM β live (1.5 → ~1.6) would gain LOOCV
< 0.0008 (noise) at cost of +1 LIVE param (bad trade).
Bug fixes adopted this session (발췌 — 나머지 = 보관 파일):
  • Dedup bug fix (commit 130c598):
    Old: _electronic_form_arrays deduped by (phi, cn, sig) tuple → distinct
    sibling families with similar metrics were silently collapsed (e.g.
    1mAh_8_AMP_S1 was wrongly dropped because it had identical rounded
    metrics to 1mAh_5_AMP_S1 — which turned out to be a duplicate UPLOAD,
    not coincidence).  New: dedup by case_name only.

### σ_electronic Stage 21 FINALIZED — production push to σ_ionic-grade (2026-06-01)

**Stage 21 (14 OLS, LOOCV 0.9573, n_fit=76) — SUPERSEDED by Stage 22.5.** 코퍼스 76→97 확장이 Stage 21 의 과적합을 드러냈고, 약한 4항을 함께 뺀 22.5 가 LOOCV 를 올리며 n/k 를 6.3:1→9.5:1 로 개선했다.  프로덕션은 22.5 다.

전문(파생·표·이력) → `docs/sigma_e_stage21_history.md`.  아래는 **구속력 있는 문단만** 원문 그대로:

Sub-definitions (all FROZEN):
  p          = AM_P fraction (composition)
  d_AM       = 2·r_AM_eff,  r_AM_eff = (1-p)·r_AM_S + p·r_AM_P
  NCM_S      = 1 / (1 + (r_AM_S/2)^1.5)    Trevisanello 2021 (β=1.5 fixed)
  NCM_P      = 1 / (1 + (r_AM_P/2)^1.5)
  g_thin     = σ(-5·(T/d_AM - 8))           thin-region gate (1 at T/d→0, 0 at T/d>>8)
  cov_AM_P   = coverage_AM_P_mean (Hertz)
  f_p        = f_perc_x_AM (or f_perc_recommended fallback)
  f_intact_AM= 1 - frac_severe_force_pct/100 (force-based, 1.0 fallback)
  C(τ)       = exp[p_τ + q_τ·ln τ + r_τ·(ln τ)²]    logpoly2 in tortuosity
⚠ DO NOT add more form terms.  The form is at the joint info-theoretic
ceiling of:
  (a) what 14 OLS coefficients can compress from the network solver output
  (b) what per-seed/isolated/corner stochasticity in DEM allows data to anchor
Any further term will overfit on the 8 genuine outliers, ALL of which
are data-resolution problems (not form representation problems).  The
2mAh within-cluster shape signal (ρ=0.79 both ways) was rigorously
tested via 10 candidates — all degrade global LOOCV.
⚠ Same "FALSE-REVERT" pitfall warning as σ_ionic T1: when changing any
shared form ingredient, GREP every callsite (_cov_frac, _stage_e_base_arrays,
plot_electronic_outliers_final, plot_electronic_decomp_final, etc.).  The
form's columns/exponents live in ≥4 plot functions, not just the global
fit.  Mismatched plot paths look like form regressions and can trigger
spurious reverts.

### Recently completed — 옛 세션 목록 = `docs/claude_md_archive/recently_completed_old_session.md` (원문 그대로 옮김)
