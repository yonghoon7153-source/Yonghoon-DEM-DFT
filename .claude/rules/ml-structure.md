---
paths:
  - "scripts/ml_*.py"
  - "webapp/structure_predictor.py"
  - "webapp/predictor_engine.py"
  - "scripts/design_performance_dataset.py"
  - "scripts/extract_2d_microstructure.py"
  - "scripts/run_network_full_corrections.py"
  - "docs/digest_model_application_backlog.md"
---

# 설계→구조 ML · 코퍼스 등급 · 로드맵

> 쉬는 트랙의 **지킬 문단** — `CLAUDE.md` (커밋 `8c51b3878` 판 · 12-24) 에서 원문 그대로 옮겼다.  위 `paths` 의 파일을 열면 저절로 뜬다.
> 날짜를 보고 읽는다.  고치면 여기를 고친다 (`CLAUDE.md` 의 표에는 금지 줄만 있다).

### ★ 2026-07-23 세션 = 15 기능 + 5 적대리뷰 + 2 리서치 (docs/session_20260723_progress.md 정본) ★

전문(파생·표·이력) → `docs/claude_md_archive/session_15_features_20260723.md`.  아래는 **구속력 있는 줄만** 원문 그대로:

⚠ 데이터 폴더: 코드=stoic-knuth worktree(dem-web), 데이터=~/Yonghoon-DEM-DFT/webapp/* → WEBAPP_*_FOLDER 연결.

### ★ 2026-07-23 오버나잇 = 필드 프레임 + 첨가제 전면감사 + v3 ML (docs/ml_v3_surrogate_cycling.md 등) ★

전문(파생·표·이력) → `docs/claude_md_archive/overnight_field_frame_additive_audit_v3ml_20260723.md`.  아래는 **구속력 있는 줄만** 원문 그대로 (일부는 줄의 조각):

★교훈: @1V은 σ_e/L 선형외삽(비운전), 논문 절대값 차이=**프레임(바이어스)** 이지 VGCF 아님
(@1C 운전전류=용량×rate=VGCF 무관; @1V만 σ_e∝VGCF 반영).

### ★ 설계→구조 ML 예측기 확정 (2026-08-03, scripts/ml_design_structure.py + webapp/structure_predictor.py) ★

전문(파생·표·이력) → `docs/claude_md_archive/ml_design_structure_predictor_20260803.md`.  아래는 **구속력 있는 줄만** 원문 그대로 (일부는 줄의 조각):

σ 삼중항은 **의도적으로 ML 타깃이 아님** — 스케일링법칙(.975/.953/.90)이 소관이고 ML 은 그
법칙의 **입력(구조)** 만 예측.

**⚠ 곱항은 자유노브 6 개끼리로 제한이 생산 기본값 (free_products=True).**  13 특징 중 7 개가
나머지 6 개의 대수적 함수(예: se_density_proxy=(100−am_pct)/d_se)라 유도량끼리의 곱은 물리적
교호작용이 아니라 다항 재표현.  코퍼스 291 실측 대조(91 곱항 → 21 곱항):
  mpm_plastic_gain nested 0.466→**0.587**, 편향 0.178→**0.032**
  use_porosity_pct 편향 0.124→**0.007** (18배↓) · f_perc 편향 0.085→**0.008** (10배↓)
  손실은 phi_se −0.011 / mpm_dg_mean −0.010 뿐.
⇒ 유도량 곱 70 개는 **정보 없이 후보만 늘려 다중비교 문턱을 올리고 헛적합을 제공하는 과적합
연료**였다.  되돌리려면 --derived-products (대조 전용).  ★DO NOT 되돌리지 말 것.

**★ use_porosity_pct 는 학습·노출 금지 열** — 게이트가 porosity 만 MPM 으로 바꾸고 φ 는 DEM
것을 남겨, 닫힘 잔차 sd 가 ε 자체 sd 의 **78 %** (한 물리상태가 아님).  porosity 는 회귀 말고
**ε = C − φ_SE − φ_AM** 로 계산(raw DEM 닫힘 1.0000±0.0000 = 정확한 항등식 → φ 너머 정보 0).
낮은 R²(0.61 천장)의 원인은 정보부족이 아니라 **작은 차의 오차증폭 17×** (φ 합 0.844 vs
ε sd 0.0486).  띠는 전파-가정이 아니라 학습 때 **측정한** 폴드-밖 잔차 sd 2.98 %p.

**⚠ GPR 경로(predictor_engine)의 CV_R² 는 위 nested 와 같은 척도가 아님** — 커널 6 개 중
최댓값을 전체 데이터로 골라 보고(max-of-6 낙관) + scaler_X/y 를 폴드 나누기 **전에** 적합
(표준화 누수).  나란히 크기 비교 금지.  고치려면 커널선택 중첩 + 스케일러를 폴드 안으로(WSL).

### ★ LIT: Varkey 2026 multi-contact elasto-plastic DEM — frame[5] confirmation + porosity data (2026-06-22) ★

Full record: docs/lit_varkey2026_multicontact_dem.md + docs/data/densification_porosity_db.csv.

전문(파생·표·이력) → `docs/claude_md_archive/lit_varkey2026_multicontact_20260622.md`.  아래는 **구속력 있는 문단만** 원문 그대로:


### ★ LIT: Bazzoun 2026 DEM+FEM+RNM σ_ionic — SAME material/code, frame[4] CROSS-VALIDATION (2026-06-23) ★

전문(파생·표·이력) → `docs/claude_md_archive/lit_bazzoun2026_dem_fem_rnm_20260623.md`.  아래는 **구속력 있는 줄만** 원문 그대로:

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

### ★ Digest→model APPLICATION backlog (안 적용 추적, 2026-06-26 / 현행화 2026-07-15) ★

전문(파생·표·이력) → `docs/claude_md_archive/digest_application_backlog_20260626.md`.  아래는 **구속력 있는 줄만** 원문 그대로 (일부는 줄의 조각):

논문 digest는 다수 완료됐으나 **모델 적용은 별개** — `docs/digest_model_application_backlog.md`가 추적.

⚠ digest 끝났다고 적용 끝 아님 — 이 표 소진까지.
★ 리뷰 규약(2026-07-21 사용자 지시): **백로그 항목 완료 시마다 코드·전기화학·물리 3각 적대 리뷰 필수.**

### Big goal (user's vision)
Given input design numbers → ML predicts the full metric set → draw a 2D
microstructure matching those numbers → eventually stack different
configs as natural LAYERS inside one composite cathode.

### 5-phase plan (agreed order: sequential 1→5)

전문(파생·표·이력) → `docs/claude_md_archive/five_phase_plan_20260604.md`.  아래는 **구속력 있는 줄만** 원문 그대로:

- **Phase 1 COMPLETE (2026-06-04)** — transport-property triad (σ_ionic / σ_electronic /
  σ_thermal):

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
