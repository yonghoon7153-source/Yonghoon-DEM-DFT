# `W_ad` 후속 보강 팩 사전등록서 (`Track 7C` 12런 · `Track 6C` 8런 · `Track 8B1_EXT` 3런 = 총 23런)

- **작성일**: 2026-12-04 · **브랜치**: `agy/carbon-peel-1130` · **상태**: `PREREGISTERED` (신규 본 실행 `0`건 · 현장 제출 `0`건)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`
- **선행 정본 및 감사 근거**:
  - `docs/reviews/dft_carbon_peel_stage7b_multiseed_20261203/results.md` (Stage 7B `Round 3G GO`, `R2-7B01..04` 정정 반영)
  - `docs/reviews/dft_carbon_peel_stage8_followup_20261201/stage6b_and_b1_v025_results.md` (Stage 6B `R2-6B01..03` · Stage 8 B1 `R2-B101..03` 공식 처분 `STRUCTURAL_HOLD_FINAL`)
  - 선행 독립 사전설계 심사 지적 **`C-01` / `Q-C1`** 및 공통 재개·게시 규약 **`X-01`**
- **불변 물성·입력 경계**: 결합제 없음(`binder = none`), DFT 2체 기저면 고정 입력(`W_CC = 0.332 J/m²`, `W_AgC = 0.493 J/m²`, `45 °C` 가정 `[미확인]`, `W` 역보정 `0`건, `W_ad ≠ G_DEM`), `2×2 µm` (`A_app = 4.0 µm²`) 1:1 상자, LAMMPS `pair_style granular` (`jkr`, 힘 제어 절단 `0.6931×`) + `bond_style bpm/rotational`, 경질 Hertz 상한 `P_form ≤ 150.0 MPa` (`mdr` 배제), 정확 접촉 면적식 `a² = δ·R*` (`compute_exact_contact_metrics`, `abs(fn) > 1e-12`, `method="nearest"`).

---

## 0. 3개 트랙 엄격 격리 원칙 (`C-01` / `Q-C1` · `R2-B101`)

본 팩은 1회의 `20 CPU` 슬롯 배치에서 **물리 모델·목적·처분 지위가 서로 다른 3개 독립 트랙(총 `23`런)** 을 실행한다. 세 트랙은 **코드·영수증·평가기·보고서에서 완전히 분리**되며, 트랙 간 교차 비율(특히 `Track 6C`와 `Track 7C`를 시드 번호만으로 짝지은 비율) 생성을 원천 금지한다.

| 트랙 ID | 실행 수 | 물리 모델 / 기하 | 그립 규칙 | 연구 지위 (`study_status`) | 핵심 질문 |
|---|---:|---|---|---|---|
| **`TRACK_7C_BRIDGE`** | **12** | 중력 부직포 VGCF (`3,059`구, `136` 비파단 본드, `E_CNF=20 GPa`, `E_CB=5 GPa`) | 전 팔 통일 **`z_p95`** (`ngrip ≥ 300`, `max_disp=1.40 µm`) | `DEVELOPMENT_DATA_ONLY` | 동일 시드·동일 `z_p95` 그립·동일 비절단 규칙 아래 `P_fab ∈ {20, 25, 30, 35} MPa`의 단조 전환 및 폭 `5 MPa` 관측 구간 확정 가능 여부 |
| **`TRACK_6C_MULTISEED`** | **8** | 교차 적층 VGCF (`3,063`구, `148` 파단형 BPM 본드 = `t1 120 + t2 28`, `E_CNF=10 GPa`, `E_CB=5 GPa`) | Stage 6B `s101` 동일 **`max-z`** + `STATE_GRIP` (`ngrip ≥ 100`) | `DEVELOPMENT_DATA_ONLY` | `s202/s303`에서 명시된 **4개 조건**(`pouch 1×`, `mold 1×/2×/4×`)의 5시점 원표식·덤프 기반 파단 재현성 및 동일 시드 파우치 대비 강도비 확인 |
| **`TRACK_8B1_EXT`** *(별도 탐색)* | **3** | 중력 부직포 VGCF (`3,059`구, `E_CNF=20 GPa`) · Mode II `free-z` 및 45° `mix45` | 통일 **`z_p95`** (`ngrip ≥ 300`) | **`EXPLORATORY_POST_STRUCTURAL_HOLD`** (`prereg_b1_disposition = STRUCTURAL_HOLD_FINAL`) | ① `mix45 mold20 s101 v=0.05`의 `max_disp=1.60 µm` 절단 해소, ② `mold20 mode2_freez v=0.025`의 `s202/s303` 3시드 속도 민감도 탐색 (정식 B1 재개방 아님) |

> **왜 `Track 7C`를 `25·30 MPa` 6런만이 아니라 `{20, 25, 30, 35} MPa` 12런으로 등록하는가 (`C-01` 핵심 보완)**:
> 선행 Stage 7/7B의 `20 MPa` 및 `35 MPa`는 구형 `max-z` 그립을 사용했고 `20 MPa s101`은 `max_disp=0.80 µm`에서 꼬리가 절단(`truncated=True`)되었으며 `20 MPa s202`는 `f_up = 0.80224`로 `0.80` 경계에 걸쳤다. `25·30 MPa`만 `z_p95`로 추가하면 `20↔25` 및 `30↔35` 경계에서 **그립 방법·절단 규칙이 불일치**해 `C-01` 규약상 폭 `5 MPa` 구간을 주장할 수 없다. `20·35 MPa × 3시드` `z_p95` 기준점 6런을 함께 실행하면 ① 전 4점(`20, 25, 30, 35 MPa`) × 3시드가 **100% 동일 `z_p95` 그립·동일 `max_disp=1.40 µm`·동일 코드/바이너리**로 자급 완결되고, ② `20 MPa s101` 절단이 해소되며, ③ `20 CPU` 동시 스케줄에서 최장 팔(`Track 8B1_EXT`) 내부 유휴 코어를 사용하는 구성이므로 추가 벽시계 시간은 **`0`시간 `[스케줄 추정치 · 현장 실측 전 미확인]`** 으로 예상된다.

---

## 1. `TRACK_7C_BRIDGE` — `P_fab ∈ {20, 25, 30, 35} MPa × 3시드` (`12`런)

### 1.1 실행 매트릭스 (`12`런)
- **시드**: `s101`, `s202`, `s303` (각 시드의 중력 침강 부직포 VGCF 매트 사용; `s101`은 정본 `docs/reviews/dft_carbon_peel_stage6_bonus_20261201/_settled_nonwoven_cnf_s101.json` SHA-256 `0a1bb939dc0a3850cad38ff9fd4428ba2b6acbd9eb7a1ab8e4514ceb70253693` 고정 검증, `s202/s303`은 실행 시 `s6.gravity_settle_nonwoven_cnf`로 결정적 침강 또는 사전 캐시 로드 후 SHA-256을 영수증에 결속).
- **압착·제하·박리 조건**: 단일 성형압 `P_fab ∈ {20.0, 25.0, 30.0, 35.0} MPa` (`err_tol = 0.05` 서보 홀드) → Mode B 명목 `0.0 MPa` 제하(`v_p = 0.40`, `gentle_unload = False`) → `z_p95` 상부 그립(`[z_p95 - 0.25, z_p95 + 0.15]`, **`ngrip ≥ 300`** LAMMPS + Python 이중 강제) → Mode I 박리(`v_pull = 0.10 m/s`, `max_disp_um = 1.40`, `f_stop_nN = 8.0`, `peak_thr_nN ∈ {70, 80, 85, 85}`).
- **케이스 ID**: `S7C_plam{20,25,30,35}_B_s{101,202,303}_p95` (`12`개).

### 1.2 필수 연속 관측량 및 압력 기록 (`C-01` · `R2-7B04`)
모든 `7C` 팔 영수증은 이진 분류 외에 아래 연속 관측량과 실제 도달압을 원정밀도로 보존한다:
1. `P_fab_target_MPa`, `P_fab_actual_MPa = 0.5*(Ptop_form + Pbot_form)`, `Ptop_form_MPa`, `Pbot_form_MPa`, `P_fab_rel_err_pct`, `P_unload_nominal_MPa = 0.0`, `Pbot_after_unload_MPa` (`STATE_ZERO.Pbot`), `ke_after_unload`.
2. `frac_agc_moved_up` (`f_up`), `frac_cnf_stayed_bot` (`f_cnf_dn`), `interfacial_contact_loss_frac = (n_inter_start - n_inter_end) / max(n_inter_start, 1)`, `n_contacts_interlayer_start`, `n_contacts_interlayer_end`.
3. `sigma_max_MPa`, `end_sigma_MPa`, `end_sigma_over_sigma_max_pct`, `G_dem_J_m2`, `G_dem_grip_J_m2`, `action_reaction_diff_peak_pct`, `truncated`.
4. `n_top_grip`, `z_p95_eq_um`, `z_raw_max_eq_um`, `z_grip_cut_um`, `z_grip_hi_um`, `grip_method = "z_p95_binary_search_ngrip_ge_300"`.
5. `exact_dR_peak_comp` (`A_real_over_A_app_exact_dR`, `p95_delta_over_R_all`, `max_delta_over_R_all`, `n_inter`), `exact_dR_step0`.

### 1.3 팔 유효성·회색구간·폭 `5 MPa` 관측 구간 판정 규칙 (사전 잠금, `BOUNDARY_EPS = 1e-12`)
1. **팔 유효성 (`arm_valid_for_bracket`)**: 아래 5항목 전부 충족 시에만 유효:
   - 원시 파일 전수 검증 통과(`raw_verified == True`),
   - `dup_steps == 0`, `non_monotonic_steps == 0`, `nonfinite_count == 0`,
   - `n_top_grip >= 300`,
   - 비절단(`sigma_max_MPa > 0` 및 `abs(end_sigma_MPa) < 0.01 * sigma_max_MPa`, 즉 `truncated == False`),
   - 실제 도달압 허용 범위: `|P_fab_actual_MPa - P_fab_target_MPa| / P_fab_target_MPa <= 0.055 + 1e-12` 및 `|P_fab_actual_MPa - P_fab_target_MPa| <= 2.0 MPa` (인접 `5 MPa` 관측점의 실측압 역전·중첩 방지).
2. **명시적 회색구간(`GREY_ZONE`) 포함 4분류 (`strict_c01_class`)**:
   원 Stage 5/7 분류 경계 `f_up = 0.80` 주위에 대칭 완충폭 **`±0.02` (`[0.78, 0.82]`)** 를 사전 잠금한다:
   - **`HIGH_FUP_CLEAN`**: `f_cnf_dn >= 0.80 - eps` AND `f_up > 0.82 + eps` AND `break_location in {"interlayer", "mixed"}`
   - **`GREY_ZONE_NEAR_0p80`**: `f_cnf_dn >= 0.80 - eps` AND `0.78 - eps <= f_up <= 0.82 + eps` *(예: 선행 `20 MPa s202`의 `0.80224`는 자동으로 회색구간 분류)*
   - **`GREY_ZONE_MIXED_INTERLAYER_AGC`**: `f_cnf_dn >= 0.80 - eps` AND `f_up < 0.78 - eps` AND `break_location == "mixed_interlayer_AgC"` (`inter_lost >= 0.50`)
   - **`INTRALAYER_AGC_CLEAN`**: `f_cnf_dn >= 0.80 - eps` AND `f_up < 0.78 - eps` AND `break_location == "intralayer_AgC"`
   - **`OTHER_OR_VGCF_FAILURE`**: `f_cnf_dn < 0.80 - eps` 또는 기타 미분류
3. **시드별 단조성 및 폭 `5 MPa` 관측 구간 규칙**:
   각 시드 `s ∈ {101, 202, 303}`의 4점 `[20, 25, 30, 35] MPa`에 대해:
   - 4점 중 1점이라도 `arm_valid_for_bracket == False`이거나 실측 도달압이 단조 증가하지 않으면 → **`INCOMPLETE_OR_INVALID_LADDER`** (구간 `null`).
   - `OTHER_OR_VGCF_FAILURE`가 존재하거나, 압력이 증가하는데 계층(`HIGH_FUP_CLEAN → GREY_ZONE_* → INTRALAYER_AGC_CLEAN`)이 역전되면 → **`NON_MONOTONE_OR_UNCLASSIFIABLE`** (구간 `null`).
   - 4점 전부 `HIGH_FUP_CLEAN`이면 **`ALL_HIGH_IN_TESTED_RANGE`**, 전부 `INTRALAYER_AGC_CLEAN`이면 **`ALL_LOW_IN_TESTED_RANGE`** (시험 구간 `[20, 35] MPa` 밖의 거동은 미관측, 구간 `null`).
   - 동일 시드 4점이 서로 다른 `lammps_bin_sha256`에서 산출된 경우 **`MIXED_LAMMPS_BINARY_IN_LADDER`** (구간 `null`).
   - 그 외 경우, 가장 높은 `HIGH_FUP_CLEAN` 압력을 `P_lo`, 가장 낮은 `INTRALAYER_AGC_CLEAN` 압력을 `P_hi`라 할 때:
     - `P_lo` 또는 `P_hi`가 부재(양 끝점이 회색구간)이면 → **`UNBRACKETED_GREY_ZONE_ENDPOINT`** (구간 `null`).
     - **`P_hi - P_lo == 5.0 MPa`** (인접 두 관측점에서 깨끗하게 갈림) → **`STRICT_5MPa_BRACKET_QUALIFIED`**:
       - 명목 관측 구간 `[P_lo, P_hi]` (폭 `5.0 MPa`, 구간 반폭 `2.5 MPa`), 실측 도달압 구간 `[P_actual(P_lo), P_actual(P_hi)]`.
       - **해석 규약 강제**: `±2.5 MPa`는 **오직 인접 두 관측점 사이의 폭 `5 MPa` 관측 구간 반폭(bracketing interval half-width)** 이며, 통계적 추정 오차나 신뢰구간(CI)이 아니다.
     - **`P_hi - P_lo > 5.0 MPa`** (내부 회색구간 포함, 폭 `10` 또는 `15 MPa`) → **`WIDENED_BRACKET_DUE_TO_GREY_ZONE`**, `strict_5mpa_bracket_achieved = False`.
   - 3시드 결과를 하나의 가짜 `±2.5 MPa` 신뢰구간으로 합치지 않는다. 시드별 구간을 개별 보존하고, 3시드 모두 유효 구간을 가질 때만 시드 포괄범위 `[min(P_lo), max(P_hi)]`를 병기한다.

---

## 2. `TRACK_6C_MULTISEED` — `s202, s303 × 4개 명시 조건` (`8`런)

### 2.1 반복할 정확한 4개 조건 명명 (`8`런) 및 `s101` 이력 보존
기존 Stage 6B (`s101` 6조건) 전체를 2시드 반복하면 `12`런이다. 본 팩은 다중 시드 핵심 질문(① `1×` 몰드 성형 구간 결합 파단 및 `intralayer_VGCF` 붕괴 재현, ② `2×/4×`에서 `intralayer_AgC` 모드 복귀·파단 감소, ③ 동일 시드 파우치 `1×` 분모 대비 강도비)에 필요한 **정확한 4개 조건**을 `s202`, `s303`에 반복한다(`4 × 2 = 8`런; `8×` 포화 대조 및 `t2only_4x` 단독 분리 대조는 `s101` 진단 기록으로 유지하고 본 8런 범위에서 제외한다):

| 조건 태그 | `case_id` (`sd ∈ {202, 303}`) | 분기 (`P_form → P_oper → 0`) | `t1 / t2` 파단 배수 (`t2 F_cr`) | `max_disp_um` | 역할 |
|---|---|---|---|---:|---|
| `pouch_1x` | `S6C_fcr1x_pouch1_s{sd}` | Pouch `1 → 1 → 0 MPa` | `1.0× / 1.0×` (`1,200 nN`) | `0.80` | **동일 시드 분모** 대조 (`s202`는 `s202`로만, `s303`은 `s303`으로만 나눈다) |
| `mold_1x` | `S6C_fcr1x_mold20_s{sd}` | Mold `150 → 20 → 0 MPa` | `1.0× / 1.0×` (`1,200 nN`) | `1.20` | 성형 구간 결합 파단 및 `intralayer_VGCF` 붕괴 다중시드 검증 |
| `mold_2x` | `S6C_fcr2x_all_mold20_s{sd}` | Mold `150 → 20 → 0 MPa` | `2.0× / 2.0×` (`2,400 nN`) | `1.20` | 전체 파단 임계 `2×` 회복 검증 |
| `mold_4x` | `S6C_fcr4x_all_mold20_s{sd}` | Mold `150 → 20 → 0 MPa` | `4.0× / 4.0×` (`4,800 nN`) | `1.20` | 전체 파단 임계 `4×` 무파단 포화 및 동일 시드 파우치 대비 강도비 검증 |

- **고정 물성 및 `s101` 프로토콜 정합**: `s1.build_stage1_bed(seed=sd, include_agc=True)` (`3,063`구, 초기 `148`본드 = `type 1` 섬유내 `120` + `type 2` 교차 `28`, `E_CNF=10.0 GPa`, `E_CB=5.0 GPa`, 탄성 강성 `B1_STIFF`/`B2_STIFF` 및 감쇠 `B1_DAMP`/`B2_DAMP` 불변). `s6b.build_stage6b_peel_deck`과 동일한 `max-z` 그립 및 박리 정지 기준(`f_stop = 10/5 nN`)을 유지하고, 물리에 무영향인 `STATE_GRIP ngrip=${ngrip_top}` 출력 및 `ngrip < 100` 즉시 실패 가드만 추가한다.
- **선행 `s101` 보고 이력 보존 (`C-01` 필수)**: 평가기 출력의 `historical_s101_record`에 기존 Stage 6(`43`개 파단) 대 Stage 6B(`40`개 파단, `S6B-P1 HOLD`, `1× mold` 마감응력 `1.088%` 절단), 엄격 `> 2.0×` 문턱 미달(`4×/8× = 1.990141× < 2.0×`), 그리고 보관 아카이브의 독립 엔진 카운터 `[미확인]` 한계를 원문 그대로 보존한다.

### 2.2 5시점 원 상태 표식·유형별 덤프·마감응력·절단 보존 규칙 (`R2-6B03` / `3E-W02` / `3F-W01`)
- 모든 `6C` 팔은 5개 시점(`init`, `after_form`, `after_oper`, `after_unload`, `end_peel`)의 `bonds_<stage>.dump`와 LAMMPS 원 출력 `engine_state_markers.txt` (`STATE_BONDS_*`, `STATE_FORM`, `STATE_OPER`, `STATE_ZERO`, `STATE_GRIP`)를 함께 아카이빙한다.
- **재개 및 오프라인 판독 결측 거부 규약**:
  - 5개 시점 중 단 1개라도 `bonds_<stage>.dump`가 누락·0바이트·절단·중복·오형식이거나, `STATE_BONDS_<STAGE>` 원 표식이 누락·비정수·상충·덤프와 불일치하면 `s6b.analyze_bond_stages`는 `dump_matches_lammps = None/False`, 해당 전이 및 `vgcf_bond_stats`는 **`None`(결측)** 으로 남긴다(절대 `len(bset)`이나 캐시 숫자로 대체하지 않는다).
  - `RUN_ALL` 재개 경로에서는 5시점 표식 또는 덤프가 빠진 영수증을 **즉시 비검증으로 거부**(`_preserved_incomplete/` 격리 후 재실행)하며, `ANALYZE_ONLY` 경로에서는 해당 팔의 결합 감사·통계를 **`None`/비검증**으로 표시하고 검증 집계에서 제외한다.
- **마감응력·절단 및 원정밀도 강도비 처분 (`W23-03` · `R2-A/B`)**: 모든 `6C` 팔에 원시 문자열 `F_top_max_nN_raw_str` 및 원정밀도 `F_top_max_nN_exact`·`A_app_um2_exact`, `end_sigma_MPa`, `closing_stress_pct = 100 * |end_sigma_MPa| / sigma_max_MPa`, `truncated = (|end_sigma_MPa| >= 0.01 * sigma_max_MPa)`를 보존하며, 검증기는 영수증 원시 피크의 **허용폭 0 완전 일치**를 확인하고 재계산된 원시 `Decimal` 값을 채점기에 직접 전달한다. 동일 시드 파우치 분모가 절단되거나 비검증·엔진 불일치이면 해당 시드 강도비는 `null`로 두고, `mold` 팔이 절단(`truncated=True`)되면 `G_dem_J_m2_untruncated = null`과 `G_dem_J_m2_observed`를 분리 표기한다. `2×/4×`의 엄격 `> 2.0×` 강도 문턱은 표시 반올림 전 원정밀도 피크 힘(`Decimal(F_mold) > 2 * Decimal(F_pouch)`, 동일 면적 기준)으로 먼저 채점하고, 양쪽 비절단(`truncated == False`) 및 동일 엔진 바이너리를 요구한다.

---

## 3. `TRACK_8B1_EXT` — Stage 8 B1 탐색 보강 (`3`런 · `7C/6C`와 완전 별개)

- **공식 처분 불변 (`R2-B101`)**: 선행 Stage 8 B1 본런의 공식 사전등록 처분은 **`STRUCTURAL_HOLD_FINAL`** 으로 이미 종결되었다. 아래 3런은 전량 **`study_status = "EXPLORATORY_POST_STRUCTURAL_HOLD"`**, **`prereg_b1_disposition = "STRUCTURAL_HOLD_FINAL"`** 로 강제 태깅되며, 어떤 결과가 나와도 정식 B1 본런 재개방을 선언하지 않는다.
- **실행 매트릭스 (`3`런, 전 팔 `z_p95` 그립 `ngrip ≥ 300`, `E_CNF=20 GPa` 부직포 VGCF)**:
  1. `S8_mix45_mold20_s101_v0p05_p95_ext`: `mix45`, Mold `150→20→0 MPa`, `s101`, `v=0.05 m/s`, **`max_disp_um = 1.60`** (기존 `1.20 µm`에서 유일하게 `truncated=True`, `end_T_eff=0.02096 MPa`로 `FAIL`한 팔의 완전 분리 확인).
  2. `S8_mode2_freez_mold20_s202_v0p025_p95`: `mode2_freez`, Mold `150→20→0 MPa`, `s202`, `v=0.025 m/s`, `max_disp_um = 0.80` (기존 `s101 v=0.025`와 함께 `mold20 mode2_freez` 3시드 속도 민감도 확인).
  3. `S8_mode2_freez_mold20_s303_v0p025_p95`: `mode2_freez`, Mold `150→20→0 MPa`, `s303`, `v=0.025 m/s`, `max_disp_um = 0.80`.
- **검증 및 해석 경계 (`R2-B102` · `W23-04` · `W23-07` · `R2-C/E`)**: `s8.parse_shear_trace`의 엄격 9열 검사(`dup_steps == 0`, `has_nonfinite == False`, `has_malformed == False`)와 더불어, 전 행 운동학 검증(`mode2_freez` 전 행 `ux` 및 자유 `z` 허용, `mix45` 전 행 `ux` 및 `uz` 동시 대조), `mode2_freez` 등록 행정 전체(`6,400,000`걸음 · `0.80 µm` · `32,001`행) 도달, `mix45` 등록 조기 정지 조건 충족 또는 상한(`1.60 µm` · `6,400,000`걸음) 완주를 강제한다. `STATE_GRIP` (`ngrip ≥ 300`) 및 `STATE_DONE`의 4개 표식(`ux`, `uz`, `Fx`, `Fz`) 모두를 마지막 원시 행과 직접 대조한다. 오프라인 과거 `v=0.05` 속도 비교 시에는 시드·방식·속도·하중 경로·그립·완주 행수·유한성·엄격 64/16자리 16진 엔진 SHA·파싱 가능한 ISO-8601 UTC 시각 및 현재 팔 엔진과의 전체 길이 일치를 모두 검증하며, 하나라도 불일치·미확인 시 `peer_valid=false` 및 두 속도 변화율은 `null`로 둔다. 속도 비교 시 `Δτ_max`와 함께 `ΔG_II,excess` 및 `max|σ_zz|/τ_max`를 병기하며, 준정적 극한 도달이나 단독 기전 귀속을 주장하지 않는다.

---

## 4. 재개·게시·잠금·자원 예산 규약 (`X-01` 및 `ibb` 20 CPU 실행 계획)

1. **OS 커널 배타 잠금**: `RUN_ALL`과 `ANALYZE_ONLY` 모두 출력 폴더의 `.wad_followup_pack.lock`에 OS 커널 배타 잠금(`fcntl.flock` / `msvcrt.locking`, 잠금 파일 삭제 금지)을 전체 읽기→검증→게시 구간 동안 보유한다. 활성 잠금 보유 중 동시 실행은 즉시 `rc=1`로 차단하고, 소유자 비정상 종료(`os._exit`) 후에는 OS 자동 해제로 즉시 복구된다.
2. **불변 `spec_sha256`·정착 매니페스트·상대 주기 기하 지문·하단 그립 재계산·연속 주기 중복 차단·시드별 정착 출처·바이너리 신원·격리 전 세대 퇴역 및 원시 파일↔영수증 전수 대조 (`W23-01/02/05/06`, `R2-A/B/D/F`, `R3-01/02`, `R4-01/02/03`, `R6-01`)**: 모든 팔 영수증은 스크립트 SHA-256·사양·초기 기하 다이제스트를 결속한 `spec_sha256`, 개행 없는 정확 64자리 16진 활성 자격 `lammps_bin_sha256`, 정착 캐시 `nw_settled_sha256` 및 순수 엔진입력 기하 지문 `nw_settled_geom_sha256`을 기록한다. 반입·재개·오프라인 전 경로에서 저장 좌표로부터 생산기와 동일한 `(z, atom_id)` 오름차순 규약으로 최하단 24개 원자 ID(`compute_canonical_bot_grip_ids`)를 직접 재계산해 `bot_grip_ids` 완전 일치를 강제하고, `nw_settled_geom_sha256`은 원 좌표에서 먼저 1번 원자 앵커를 빼고 정확 십진 `[0, Lx)×[0, Ly)` 주기 셀로 접은 **뒤** 상대좌표 `(dx, dy, z)`를 `1e-6 µm` (`ROUND_HALF_EVEN`)로 반올림해 계산하며, 나아가 `bot_grip_ids`·교차결합 목록과 무관하게 순수 주기 원자 좌표만으로 비교하는 연속 최소상 주기 거리(`max_periodic_rel_coord_diff_um < 1e-4 µm`) 검사까지 이중 적용해 정본 `s101` 또는 타 시드의 중복 기하를 신규 반입·재개·오프라인 판독 전부에서 차단한다(재료 물성 `diam`/`rho` 및 `[0, Lx)×[0, Ly)` 기본 주기 셀 범위는 별도 대조). `nw_cache_manifest.json`은 `s101`에만 `CANONICAL_AUDITED_STAGE6_S101` 출처를 허용하고, `s202/s303`에는 `SETTLED_LIVE_WITH_QUALIFIED_LMP` 또는 `IMPORTED_MANIFEST_VERIFIED_CACHE` 출처와 **정확 64자리 16진 정착 엔진 `lammps_bin_sha256`** 을 온라인·오프라인(`analyze-only`) 모두에서 결측 대체 없이 강제하며 팔 영수증의 엔진 SHA와 대조한다. `RUN_ALL` 재개 시 먼저 읽기 전용 검증을 수행하고, 미완료·비검증 팔이나 잔존 `.staging`이 하나라도 발견되면 **첫 팔 격리·이동 전에** 최상위 정식·오프라인 및 **모든 부분 트랙(`wad_followup_subset_*`)** 과거 게시물을 `_superseded_published/`로 일괄 퇴역시킨 뒤 현재 검증 집합과 일치하는 `IN_PROGRESS_INCOMPLETE` 세대를 원자 게시하고, 예외 중단 시 `FAILED_ABORTED`로, 정상 완료 시 외래 부분 게시물을 정리한 최종 세대로 교체해 반환 아카이브에 낡은 완료 판정이 잔존·공존하지 않도록 보장한다. 재개와 `ANALYZE_ONLY` 양쪽에서 `pull_trace`(청크 경계 중복은 **전 물리열 `Decimal` 완전 일치** 1회만 허용, 미세 상충 및 비청크 중복 전면 거부, 전 행 `time_us`/`disp_grip_um` 운동학 및 LAMMPS 청크별 조기정지 상태머신(`dg ≥ 0.25 µm`, `peak_seen=1`, 2청크 연속 `|F_top| < f_stop`) 또는 `max_disp` 상한 완주 강제), `peel_curve`/`shear_trace`, `engine_state_markers.txt`, `atoms_key_endpoints`(양 프레임 ID 유일성·동일 집합·동일 타입·생성 bed 총원 `3,059`/`3,063` 및 덤프 시각 일치), `pairs_step0`/`pairs_end`/`pairs_peak_comp`, 그리고 `6C`의 5시점 `bonds_*.dump`로부터 모든 핵심 수치를 직접 재계산해 영수증과 대조한다. 재개 시 이전 엔진 바이너리 팔은 `_preserved_prior_engine/`에 보존하되 새 엔진 검증 세트와 섞지 않는다.
3. **고유 스테이징→검증→원자 게시 및 오프라인 격리**: 각 팔은 `.staging/<case_id>.<pid>.<uuid>/`에서 자체 검증 통과 후에만 `arms/<case_id>/`로 원자 이동한다. `ANALYZE_ONLY`는 본 실행 요약(`wad_followup_summary.json`)을 덮어쓰지 않고 `wad_followup_offline_analysis.json`에만 기록하며, 선택적 과거 아카이브(`--prior-archive`) 로더는 입력 순서 무관·동일 바이트 멱등·상충 바이트 즉시 `rc=1` 거부(산출물 `0`건)로 동작한다.
4. **대상 머신 `lmp_serial` 자격 확인 (`--qualify-lmp`, `W23-09`)**: 실행 전 `0` 본스텝 사전 점검(5원자·비퇴화 3원자 강체 삼각형 + 1개 파단형 BPM 결합)에서 `lmp_serial` 바이너리 SHA-256·버전, 필수 스타일(`units micro`, `atom_style bpm/sphere`, `pair_style granular jkr`, `bond_style bpm/rotational`, `fix wall/gran`, `fix rigid/nve`, `compute property/local btype batom1 batom2`), 그리고 `STATE_QUAL_BONDS` 표식의 엄격 정수값(`1`)과 덤프 일치를 현장 확인한다.
5. **`ibb` 20 CPU 자원 예산 (`--partition=cpu`, `--time=10:00:00`, `--limit-s 30600`, `W23-08`)**:
   - 최장 팔 우선 스케줄링 (`[스케줄 추정치 · 현장 실측 전 미확인]`): `Track 8B1_EXT` 3런(선행 `ibb` 유사 조건 `18,211–22,666 s`, `mix45_ext 1.60` 추정 `~6.0–6.7 h`) → `Track 6C` 몰드 6런(추정 `~1.7–2.3 h`) → `Track 7C` 12런(추정 `~1.3–1.8 h`) → `Track 6C` 파우치 2런(추정 `~0.8 h`).
   - `20` 워커 동시 실행 시 예상 벽시계 시간은 **`6.3–6.8 h` `[스케줄 추정치 · 현장 실측 전 미확인]`** 이며, 정착 단계와 본 팔 실행 모두에 동일한 전역 마감시각(`--limit-s = 30600 s = 8.5 h`, Slurm `10.0 h` 마감 전 `1.5 h` 아카이브 여유)을 전달한다. 시간 초과(`rc=2`) 시에도 이미 완료·검증된 팔을 보존해 부분 회수한다.
   - 실행 스크립트는 `--confirm-design-go` 가드를 요구하며, Codex 사전 심사 **`DESIGN_GO`** 전에는 현장 제출을 금지한다.
