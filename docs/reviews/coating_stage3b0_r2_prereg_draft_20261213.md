# 코팅 2D MPM Stage 3B-0 r2 (7원판 클러스터 · `W_ad = 0` 기준선 개정안 → `3B-1 r2` `W*` 스윕) 사전등록 초안 v3.2 (2026-12-13 · r2 신규 생산 실행 0건)

> **`DEVELOPMENT_DATA_ONLY`** · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `study_scope: STAGE3B_R2_7DISK_CLUSTER_BASELINE_AND_WAD_SWEEP_V3_2`
> **설계 결정 표지**: `S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정`
> **사후 개정 및 v3.2 정정 표지**: 본 Stage 3B-0 r2 (`v3.2`, 방안 `R2-A`) 는 확정 봉인된 Stage 3B-0 v2.3 (`docs/data/coating_stage3b0_20261213/`, `COAT3B0-RES-R2-1213` & `COAT3B0-R2V2-1213` 부분 A **GO** · 공식 판정 **`3B0_HOLD`** 영구 유지) 결과를 본 뒤 작성한 **사후 개정 사전등록 초안**이다. `COAT3B0-R2V2-1213` 에서 이미 `CLOSED` 된 3건(**`B-02`**, **`A-01`**, **`B-03`**) 및 R6 시험 보완 3/3 을 그대로 유지한 채, 유일한 잔여 P1 **`B-01` (동일 반직선 복수 마디의 부동소수 `atan2` 분리 결함)** 을 **부호 보존 정수 격자 기약 반직선 키(`(u/d, v/d)`, `d = gcd(|u|, |v|)`)** 로 원천 종결하고 `P_bar_W` 인쇄 정밀도 한정을 병기한 판본이다. 확정 봉인된 `docs/data/coating_stage3b0_20261213/` (`3B0_HOLD`), 선행 `docs/data/coating_stage3a0_20261207/` (`3A0_HOLD (NOT_MET)`), `docs/data/coating_stage3a1_20261210/` (`3A1_PASS`), `docs/data/coating_stage3a1_supp_20261210/` (`3A1_SUPP_HOLD`), v2.3.2 사전등록서(`docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md`, sha256 43fbf80ab94186aa9c76ae979e6153e4156df042d5776785837d897fd39b450c), 잠긴 Stage 3A 솔버(`scripts/coating_mpm_stage3a.py`, sha256 4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2), Stage 3B v2.3 솔버(`scripts/coating_mpm_stage3b.py`, sha256 b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31), 상류 7핀 소스 및 공유 기록 3종은 **0바이트 무변경으로 영구 보존**한다.
> **값 표지**: [관찰] = 봉인된 Stage 3B-0 v2.3 영수증 직독 / [진단 관찰] = 로컬 `12c/18c` 무변경 커널 진단 실행 / [코드] = 리포 코드 산출 / [추론] = 역학·수치 해석 / [추정] = 봉인 `cpu_cluster` 실측 `ms/step` 기반 어림 / [미확인] = 실물 `W_ad` 단위 환산(`C3-11`) · r2 본 실행 미실측.

---

## 0. 확정 봉인 Stage 3B-0 v2.3 (`3B0_HOLD`) 요약 (`A-01` 정정) 및 `COAT3B-IMPL4-1211` 정정 병기

1. **확정 봉인 Stage 3B-0 v2.3 (`docs/data/coating_stage3b0_20261213/`, `COAT3B0-RES-R2-1213` 부분 A `GO`) [관찰 · 추론]**:
   - 공식 판정 **`3B0_HOLD`** 영구 유지 (2/3 통과: **`G3B0-L` PASS** [7/7 완주, 누적 잔차 `1.60e-14–4.20e-14`, 단위 잔차 `2.68e-17–2.70e-17`, `sum_pos_subproj = 0.0`, `min_j_bn = 0.0`, 원시 `min_am_jn_node = 0.0`, 이탈 `0/49`], **`G3B0-NEG` PASS** [7팔 전체 `49/49` 꼬리 창 분리, `36c s202/s101` `bar_θ_react_total(ε) = 0.0°`], **`G3B0-C` FAIL** → Stage 3B-1 진입 공식 차단).
   - **시점·예외 정밀 구분 (`A-01` 해소)**: `y_b,end = 0.5300` (AM 꼭대기 `0.4000` 위 간극 `0.1300 ≈ 2.17 D_SE`) 에서 ① **`DWELL` 후반 날 평균 하중 `P_dwell = 0.000000`** 은 **7/7 팔** 전원, ② **`DWELL` 종료 시점 AM 호 `L_c_jn_total = 0.0` 및 반응각 `θ_react(DWELL) = 0.0°`** 는 **6/7 팔** (예외 1팔: `S3B0_C24_MU50_DT24_S202` 는 `DWELL` 최종 걸음 `9,176` 에서 원판 `#3` 의 `L_c_jn = 0.00911519`, `θ_react = 3.18667°` 가 잔존한 뒤 `RELEASE` 걸음 `10,531` 에서 분리됨), ③ **`HOLD_FREE` 꼬리 창 분리**는 **7/7 팔 · 49/49 원판** 전원 분리, ④ `RELEASE` 시작 시 `KE/E_tot = 87.75%–92.89%`, `18→24→36c` `I_pinch` `d2_rel = 33.32%` · `P_bar_W` `d2_rel = 31.14%` (부호 반전), `dt36_pair` `I_pinch = 6.73%` (`P_bar_W = 4.78%` PASS), `dt24_pair` `I_pinch = 7.26%` · `P_bar_W = 5.46%` 가 관측되었다 [관찰]. 무구속 3층(2–3–2) 클러스터의 측면 붕괴와 탄성 반발에 의한 이탈 기전 해석은 **[추론]** 으로 한정한다.
2. **`COAT3B-IMPL4-1211` 비차단 P2 보조 설명 정정 병기 (봉인 v2.3.2 원본 0바이트 무변경 유지)**:
   - **`I4-D01` (v2.3.2 L174 정정)**: L174 의 `+0.0428% / +0.0215% / +0.0108%` 는 구식 좌끝점 방식의 곡률 항이며, 동일 궤적 기준 실제 `스칼라 사다리꼴 − 벡터 사다리꼴` (ref 대비) 차이는 **`+0.000008517% (900걸음) / −0.000023728% (1,800걸음) / −0.000013540% (3,600걸음)`** 이다 (`opening4.json` 6/6 일치).
   - **`I4-D02` (v2.3.2 L177 정정)**: L177 에 명시된 부호 `100·(ref − W_v22)/ref` 로 5성분을 합하면 양수 수열 **`+0.092826% / +0.137935% / +0.088513%`** 이며, L177 말미 음수 수열 `−0.092826% / −0.137935% / −0.088513%` 는 부호를 뒤집은 `100·(W_v22/ref − 1)` 이다(구식 좌끝점 비단조 결론은 불변).

---

## 1. 로컬 `12c / 18c` 예비 진단 관찰 (20건 · 잠긴 Stage 3A / Stage 3B 커널 무변경) [진단 관찰]

### 1-1. 압입 깊이(`y_b,end`) 스윕 (`12c`, `s202`, `PINCH+DWELL`)

| 조건 (`y_b,end` · AM 꼭대기 간극) | `I_pinch` | `P_bar_W` | `P_dwell` | `L_c_jn_total` (원시) | `θ_react(DWELL, ε)` | `KE/E_tot` (`enable_ledger=True`) | `res` (누적) | 비고 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `0.530` (`0.130 = 2.17 D_SE` · v2.3) | `0.14674` | `0.14108` | `0.00000` | `0.02736` | `9.73°` | (v2.3 `36c`: `91.41%`) | — | 완전 이완·반발 |
| `0.500` (`0.100 = 1.67 D_SE`) | `0.22138` | `0.15679` | `0.00532` | `0.00000` | `0.00°` | — | — | 이완 |
| `0.480` (`0.080 = 1.33 D_SE`) | `0.48856` | `0.31195` | `0.00000` | `0.00000` | `0.00°` | — | — | 이완 |
| `0.460` (`0.060 = 1.00 D_SE`) | `0.50087` | `0.31155` | `0.05266` | `0.04495` | `15.72°` | — | — | 하중 유지 개시 경계 |
| `0.450` (`0.050 = 0.83 D_SE`) | `0.63815` | `0.31206` | `0.34434` | `0.05703` | `30.80°` | `46.43%` | `3.16e-14` | 하중 유지 (`T_dwell=2`: `P_dw=0.34305`) |
| **`0.440` (`0.040 = 0.67 D_SE` · Stage 3A 동일)** | **`0.93132`** | **`0.53462`** | **`0.47365`** | **`0.08773`** | **`34.32°`** | **`42.68%`** | **`3.38e-14`** | **양 시드 비영 하중 유지 (`φ_b = 0` 전원 만족)** |

### 1-2. `y_b,end = 0.440 / y_rel_end = 0.520` 전주기 및 `Δt` · 격자(`12c→18c`) · 속도(`0.5 V_B`) 예비 진단 [진단 관찰]

| 예비 진단 사례 | 격자 / `dt` / `v_b` | `I_pinch` | `P_bar_W` | `P_dwell` | `L_c_jn_total` (원시) | `θ_rt_dw` | 전체 `KE/E_tot` | `θ_tail` · `sep/att/ex` | `res` (누적) | 참고: `U_el > 1e-6` 원판 수 *(§2-3 `S_pinched` 와 별개)* |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---|
| `FULL_Y044_R052_s202` | `12c` / `dt(12)` / `1.0 V_B` | `0.93132` | `0.53462` | `0.47365` | `0.08773` | `34.32°` | `42.68%` | `0.00°` · `7/0/0` | `6.56e-14` | 2개 (`#3, #6` · Codex `diag12` 일치: 마디 `11, 14`개, 선택부 `KE/(KE+U_el)=0.01420%`, `HOLD_FREE` 날 반력 `0/2,226`) |
| `FULL_Y044_R052_s101` | `12c` / `dt(12)` / `1.0 V_B` | `0.82501` | `0.52684` | `0.52511` | `0.10124` | `53.13°` | `35.34%` | `0.00°` · `7/0/0` | `3.25e-14` | 3개 (`#3, #5, #6`) |
| `Y044_12c_DT18_s202` | `12c` / `dt(18)` / `1.0 V_B` | `1.06043` | `0.52733` | `0.47258` | `0.09203` | `41.62°` | `42.48%` | (PD) | `2.19e-14` | 2개 (`#3, #6`) |
| `Y044_12c_DT12H_s202` | `12c` / `dt(12)/2` / `1.0 V_B` | `1.10115` | `0.55944` | `0.49679` | `0.09195` | `37.91°` | `41.02%` | (PD) | `1.71e-14` | 2개 (`#3, #6`) |
| `Y044_12c_DT36_s202` | `12c` / `dt(36)` / `1.0 V_B` | `1.16076` | `0.58386` | `0.49699` | `0.08895` | `40.92°` | `40.33%` | (PD) | `2.87e-14` | 2개 (`#3, #6`) |
| `Y044_18c_DT18_s202` | `18c` / `dt(18)` / `1.0 V_B` | `0.73795` | `0.51570` | `0.49978` | `0.09245` | `35.88°` | `38.16%` | (PD) | `3.17e-14` | 2개 (`#3, #6`) |
| `Y044_12c_v050_s202` | `12c` / `dt(12)` / `0.5 V_B` | `1.09841` | `0.52482` | `0.49420` | `0.08689` | `39.43°` | `15.03%` | (PD) | `4.12e-14` | 2개 (`#3, #6`) |

### 1-3. 예비 진단 해석 범위 한정 (`B-03` 해소) 및 사후 개정 `G3B0-R2-C1` 근거 [진단 관찰 · 추론]

1. **예비 진단과 정식 수렴·준정적 평형의 엄격 구분 (`B-03`)**:
   - **선택부 vs 클러스터 전체**: `12c s202` 단기 진단(`FULL_Y044_R052_s202`)에서 접촉 선택 원판 2개(`#3, #6`)만의 운동에너지 비는 `KE/(KE + U_el) = 0.01420%`, `DWELL` 후반 557표본 날 하중 변동계수 `CV = 0.8592%`, `HOLD_FREE` 양의 날 충격량 `0 / 2,226` 걸음으로 선택부의 하중 유지가 관찰되었으나, **클러스터 전체 `KE/E_tot = 42.68%`** 로 봉인 `README §4` 가 언급한 클러스터 전체 `KE/E_tot ≪ 1%` 준정적 평형은 **입증되지 않았다**(다른 시드·격자의 `HOLD_FREE` 날 무재접촉 역시 본 1건으로 일반 확정하지 않는다). 본 개정안은 **압착 하중 지표(`P_bar_W`, `P_dwell`)의 수치 수렴**과 **클러스터 전체 준정적 평형**을 엄격히 구분하며, 사후 새 `KE` 합격 문턱을 추가하지 않는다.
   - **시점이 다른 세 지표의 의미 한정**: `P_bar_W` (`PINCH` 중 창 최댓값), `P_dwell` (`DWELL` 후반 평균), `L_c_jn_corrected_total` (`DWELL` 최종 걸음) 은 서로 다른 시점의 관측량이므로 세 값이 모두 양수라는 사실만으로 동일 시각 양면 정적 평형을 단정하지 않는다.
   - **동일 `dt` 예비 비교 수치 정밀화**: `12c DT12/2 (0.49679) → 12c DT36 (0.49699)` 의 `P_dwell` 차는 `0.04%` 이나 `12c DT36 → 18c DT18 (0.49978)` 차 `0.56%` 는 격자와 `dt` 가 동시에 변한 참고치다. **동일 `dt(18)` 짝** (`12c DT18` → `18c DT18`) 에서 후자 분모 기준 상대차는 `P_dwell` **`5.44%`** (`0.47258 → 0.49978`, 표 인쇄값 산출 `5.442%`), `P_bar_W` **`약 2.26%`** (표 인쇄값 `0.52733 → 0.51570` 직접 반올림 `2.255% → 2.26%`; 반올림 오차 범위 `2.253%–2.257%`, 원정밀도 미확인), `L_c_jn` **`0.45%`** (`0.09203 → 0.09245`) 이며, `12c` 는 정식 `18c → 24c → 36c` 사다리 밖의 예비 진단이므로 정식 수렴 입증(또는 실패 판정)에 사용하지 않는다.
2. **3층 무구속 붕괴 과도 구간(`I_pinch`)의 구조적 민감도와 사후 개정 `G3B0-R2-C1`**:
   - 동일 `dt(18)` 짝에서 `I_pinch = ∫_PINCH P(t) dt` 는 `12c (1.06043) → 18c (0.73795)` 로 **`−30.4%`** 급락하고 `12c` `dt` 축소(`1× → 1/3×`)에 `+24.6%` 움직였다. 볼록 AM 위 무구속 3층(2–3–2) 7원판 탑이 `y = 0.585 → 0.460` 구간에서 측면 좌굴·이탈할 때 4중 직렬 접촉 헤일로(`~1.5h`)와 `SE–SE` 마찰 미끄러짐 시점 차이가 전체 적분에 실리기 때문이다 [추론].
   - **`C3-09` 대비 사후 개정 명시**: `C3-09` 원안이 `I_pinch` 와 `P_bar_W` 양쪽 수렴을 요구했음을 명시하고, 본 `R2-A` 는 Stage 2B/2C 7원판 기하 연속성을 보존하는 대신 **`G3B0-R2-C` 주 수렴 관문을 `P_bar_W` 와 `P_dwell` 2종(`+` 보정 호 길이·지지 방향 수 기반 비영 압착 강제)으로 사후 개정(`posthoc_amendment: true`, `amendment_id: "G3B0-R2-C1"`)** 하며, **`I_pinch` 는 전 7팔에서 유한·비음수 의무 산출하되 3층 붕괴 과도 진단(`I_pinch_collapse_diag`)으로 분리 보고**한다.

---

## 2. 불변 아키텍처 · 기하 · 날 경로 · 걸음 수 · 보정 접촉 지지(`B-01`) 및 `Λ` 수식 잠금 [코드]

### 2-1. 무변경 래퍼 아키텍처 및 비침습 관측 경로 (봉인 v2.3 provenance 22/22 영구 보존)

- `scripts/coating_mpm_stage3a.py` (`4a06dcd7...`), `scripts/coating_mpm_stage3b.py` (`b31cb64b...`), `scripts/test_coating_mpm_stage3b.py` (`d5420c35...`), `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` (`43fbf80a...`), 상류 7핀 소스 및 봉인 4개 데이터 트리는 **0바이트 무변경** 유지.
- `COAT3B0-R2V3-1213` **GO** 이후 구현될 Stage 3B r2 전용 모듈 **`scripts/coating_mpm_stage3b_r2.py`** 는:
  1. 실행 전 잠긴 `scripts/coating_mpm_stage3a.py` (`4a06dcd7...`) 및 `scripts/coating_mpm_stage3b.py` (`b31cb64b...`) 의 **SHA-256 핀 일치를 검증**한다(불일치 시 즉시 `TECH_HOLD` 거부).
  2. 격리 워커 프로세스 내에서 잠긴 `coating_mpm_stage3b._run_multifield_7disk_core` 를 **`phases = build_stage3b_r2_phases(dt_eff)`**, **`y_blade0 = Y_BLADE0 = 0.5850`**, **`y_b_end_snap = Y_B_END_R2 = 0.4400`** (`custom_phases` 의 `y_snap=None` 에 의존하지 않고 명시 전달) 로 호출한다.
  3. **잠긴 파일 0바이트 무변경 비침습 관측 경로 (`B-01` & R6 보완 #3)**: 코어 호출 스코프 안에서 (a) 원판별 관측 레코드를 사전에 `n_pos=0, n_dir=0, L_c_jn_corrected=0.0` 으로 초기화한 뒤 `cm.compute_lc_jn` 에 비변형 래퍼를 걸어 `coating_mpm_stage3b.py:1555` (`DWELL` 최종 걸음 `pname == "DWELL"` · `ph_step == n_ph` 호출만 선별해 L1686 후반 누적 호출과 분리하고, 호출 프레임의 `d_orig` · `g` · 정수 마디 번호 `node[fm_d]` · `xy[fm_d]` · `jn_d` 를 그대로 복사 포착 — 양의 `J` 가 없어 L1555 가 호출되지 않은 원판은 초기값 `0` / `0.0` 유지) 하되 **반환값은 원래 `cm.compute_lc_jn` 결과를 1비트도 바꾸지 않고 그대로 전달**해 코어 상태·원시 영수증 호 길이를 불변으로 유지하고, (b) `pilot.project_top_blade_unilateral` (`coating_mpm_stage3b.py:1364`, G2P 직전) 에 비변형 래퍼를 걸어 `RELEASE` 첫 걸음(`pname == "RELEASE"` · `ph_step == 1`) 의 원판별 `ke_apic_release_start_per_disk[0..6]` (합이 `kp_cur` 와 일치함을 교차 검증) 과 전 단계(특히 `HOLD_FREE`) 의 양의 날 법선 충격량 횟수 `n_hold_free_jbn_pos` 및 최댓값 `max_hold_free_jbn` 을 포착하되 **반환값은 원래 투영 결과를 그대로 전달**한다.
  4. **r2 전용 단계표 검증기 `_verify_arm_spec_and_ledger_r2`**: 잠긴 `coating_mpm_stage3b.py:2284,2319` 의 구 시간표(`34,656` 걸음 / `T_tot = 10.3794`)를 그대로 쓰지 않고, 장부 검증은 공용 동결 헬퍼 `coating_mpm_stage3b._verify_finite_gl` 에 위임하되 단계 경계·걸음 수·이탈/분리 시각(`TIME_STEP_FP_TOL = 1e-9`)·`sim_time` (`T_TOTAL_STAGE3B_R2 = 15.772039774`) 은 반드시 **`build_stage3b_r2_phases(dt_eff)`** 로 검증해 v2.3 영수증과의 상호 오입력을 차단한다.
- 배경 접촉(`legacy_node`, `μ = 0.50`), `SE–SE` 중심선 법선(`com_centerline`, `μ = 0.50`, 응집 `= 0`), 날–SE 점착 `= 0` (`C3-17`), 측면 무구속(`C3-15`), `C3-11` 무차원 `W*` (`실물 환산 [미확인]`), `IM07-Q1` 재비준 2D 벡터 변위 사다리꼴 점착 일(`3B-1 r2`), 및 부분 `DOMAIN_EXIT` 개별 원판 격리 + `ΔE_exit,d = KE_apic,d + U_el,d + E_coh,d` 규약은 v2.3.2 와 **100% 동일하게 계승**한다.

### 2-2. 기하 (`t = 0` 헤일로 0 불변) 및 잠긴 r2 순수 수직 날 경로 (`R2-A`, `1.0 V_B`) [코드]

- **AM · 7원판 초기 기하**: v2.3.2 §2-1 과 완전 동일 (`am_center = (0.50, 0.220)`, `R_AM = 0.18`, `x_shift_phys = 0.0`, `Δy_lift = +0.0030`, `s202`: `y_top0 = 0.575633`, `h_clust0 = 0.175633`, `s101`: `y_top0 = 0.573948`, `h_clust0 = 0.173948`, `18/24/36c` 전원 `t = 0` AM/날 `1.5h` 헤일로 입자 `0` 개 · 최소 간극 `1.8812h` / `3.0600h`).
- **단계별 걸음 수 규칙 (`V2-B02` 계승)**: 각 단계 `k ∈ {PINCH, DWELL, RELEASE, HOLD_FREE}` 마다 `n_k = ceil(T_k / dt_eff)`, `dt_k = T_k / n_k`, 총 걸음 수 `= Σ_k n_k`.

| 매개변수 | v2.3 (봉인 · `3B0_HOLD`) | r2 잠금 수치 (`v3.2`, `R2-A`) | 물리 · 격자 검증 근거 [코드 · `COAT3B0-RES-R2-1213` R4 일치] |
|---|---|---|---|
| `y_blade0` | `0.5850` | **`0.5850`** | `18/24/36c` `s202/s101` 전원 `t = 0` 날 헤일로 입자 `0` 개 (`18c` `175.5` — 시작 위치이며 끝점 정렬 대상 아님) |
| `y_b,end` | `0.5300` | **`0.4400`** | `g = 300: 132.0`, `g = 400: 176.0`, `g = 600: 264.0` (**`φ_b = 0.000000` 전원 정확 마디** · Stage 3A 동일 높이 · AM 꼭대기 간극 `0.0400 = 0.667 D_SE` · 공칭 압축률 `77.2253%` [`s202`] / `77.0047%` [`s101`]) |
| `u_pinch` · `T_pinch` | `0.0550` · `3.122054167` | **`0.1450`** · **`8.230870077`** | `v_b = V_B = 0.017616606585441105` (`Mach = 0.030`, Stage 3A 동일) |
| `T_dwell` | `1.000000` | **`1.000000`** | `y_blade = 0.4400` 고정 (`max_abs_y_blade_err_dwell == 0.0`, `y_b_end_snap = 0.4400` 명시 전달) |
| `y_rel_end` · `u_rel` · `T_rel` | `0.6050` · `0.0750` · `4.257346591` | **`0.5200`** · **`0.0800`** · **`4.541169698`** | `g = 300: 156.0`, `g = 400: 208.0`, `g = 600: 312.0` 정렬 · AM 꼭대기 위 `0.1200 = 2.0 D_SE` 이격 (`HOLD_FREE` 날 반력 `n_hold_free_jbn_pos` · `max_hold_free_jbn` 직접 계측 의무) |
| `T_hold_free` | `2.000000` | **`2.000000`** | `48.05 T_1` · 꼬리 판정 창 `= 5 T_1 = 0.20809495321598235` |
| `T_tot` | `10.379400759` | **`15.772039774`** | 4단계 합 (`15.7720397744448`) |
| 단계별 걸음 수 | `DT36: 34,656`, `DT36/2: 69,310`, `DT24: 23,105`, `DT24/2: 46,208`, `DT36/3: 103,965` | **`DT36: 52,660`** (`27,481+3,339+15,162+6,678`), **`DT36/2: 105,319`** (`54,962+6,678+30,324+13,355`), **`DT24: 35,107`** (`18,321+2,226+10,108+4,452`), **`DT24/2: 70,213`** (`36,641+4,452+20,216+8,904`), 조건부 **`DT36/3: 157,978`** (`82,442+10,017+45,486+20,033`) | 5종 시간표 순차 가산 `sim_time += dt_ph` 대 상별 재계산 최대 누적 반올림 오차 **`3.767653e-11`** (`DT36/3`) → **`TIME_STEP_FP_TOL = 1e-9`** (`26.54×` 여유, R4 직접 재현 일치) |
| `C3-09` 창 폭 `W` | `10 T_1 = 0.41618991` | **`10 T_1 = 0.41618991`** (불변) | 필수 민감도 `W/2 = 0.20809495` (`P_bar_W_half`) · `2W = 0.83237981` (`P_bar_W_double`) 전 팔 보고 |

### 2-3. 단일점 · 동일 반직선 반올림 원천 제거(`B-01` 정수 격자 기약 키 폐쇄) · `S_pinched` · `Λ` 수식 잠금

잠긴 `coating_mpm_stage3a.py:727–741` (`compute_lc_jn`) 는 단일 접촉 마디에서 `(J·s)/J` 의 1-ULP 어긋남으로 `1.50e-18..6.01e-18 > 0.0` 을 낼 뿐 아니라, 부동소수 `atan2(x_i − 0.50, y_i − 0.220)` 기반 집합 비교도 `g = 300` 대각 반직선 `(187,103)·(188,104)` (`(37,37)·(38,38)`) 처럼 수학적으로 동일한 반직선 위 복수 마디를 서로 다른 극각으로 갈라 `6.92e-17` 의 허위 양수 폭을 낼 수 있다 (`COAT3B0-R2V2-1213` `B-01` 직접 재현). 임의의 길이·각도 하한을 일절 도입하지 않고 부동소수 반올림 결함을 원천 제거하기 위해, 모든 Stage 3B r2 영수증은 §2-1 비침습 관측 경로에서 포착한 **`DWELL` 최종 걸음 원판별 양의 AM 반력 마디 집합 `{(xy_k, J_k) : J_k > 0.0}`** (및 `node_ids`) 로부터 **정수 격자 기약 반직선 키**로 다음을 계산·분리 보존한다:

1. **정수 격자 기약 반직선 키 기반 지지 방향 수 `n_distinct_am_dir_dwell_end_per_disk[d]` 및 보정 호 길이 `L_c_jn_corrected_per_disk[d]`**:
   - **격자 및 좌표 검증**: 등록 격자 `g` 는 모두 `50` 의 양의 배수(`12c: 200`, `18c: 300`, `24c: 400`, `36c: 600`; `isinstance(g, int) and not isinstance(g, bool) and g > 0 and g % 50 == 0` 불만족 시 즉시 `ValueError` / `TECH_HOLD`) 이며, AM 중심 `(0.50, 0.220) = (1/2, 11/50)` 의 정수 격자 좌표는 정확히 **`(i_c, j_c) = (g // 2, (11 * g) // 50)`** 이다. 입력 `xy` · `J` 는 모두 유한 실수(`J_k >= 0.0`) 여야 하며 위반 시 즉시 거부한다.
   - **정수 마디 번호 복원 및 기약 반직선 묶음**: 양의 반력 마디(`J_k > 0.0`) 각각에 대해 `i_k = int(round(x_k * g))`, `j_k = int(round(y_k * g))` 를 구해 `0 <= i_k <= g`, `0 <= j_k <= g`, `|x_k * g − i_k| <= 1e-9`, `|y_k * g − j_k| <= 1e-9` (관측기가 정수 `node_ids` 를 함께 전달한 경우 `(i_k, j_k) == divmod(int(node_id), g + 1)` 정확 일치) 를 검증하고(비격자 좌표 즉시 `ValueError` / `TECH_HOLD`), 정수 변위 **`u_k = i_k − g // 2`**, **`v_k = j_k − (11 * g) // 50`** 및 **`d_k = math.gcd(abs(u_k), abs(v_k))`** 를 계산한다.
     - **`d_k == 0`** (`(u_k, v_k) == (0, 0)`, AM 중심 위 양의 반력 마디 — 방향 미정) 은 묵살하지 않고 즉시 **`ValueError` (`TECH_HOLD`)** 로 거부한다.
     - **`d_k > 0`** 이면 부호를 보존한 **기약 정수 반직선 키 `dir_key_k = (u_k // d_k, v_k // d_k)`** 를 산출해 동일 키별로 반력을 정확 합산한다: **`J_group[key] = math.fsum(J_k for k with dir_key_k == key)`**.
   - **지지 방향 수 및 순서 불변 대표각**: `keys = sorted(J_group.keys())` (입력 배열 순열에 완전히 불변), **`n_dir_d = len(keys)`** (`n_distinct_am_dir_dwell_end_per_disk[d]`), **`n_pos_nodes_d = count(J_k > 0.0)`** (`n_pos_am_nodes_dwell_end_per_disk[d]`) 를 기록한다. (단일 마디 `n_pos=1`, 축 방향 동일 반직선 복수 마디, 비축 대각 동일 반직선 복수 마디 `(187,103)·(188,104) → (1,1)` 모두 정확히 `n_dir_d = 1 < 2` 로 묶인다.)
   - **판정용 보정 호 길이 `L_c_jn_corrected_per_disk[d]`**:
     - **`n_dir_d < 2`** 이면 **`L_c_jn_corrected_per_disk[d] = 0.0`** (임의 길이·각도 문턱 없이 수학적으로 정확한 `0.0`).
     - **`n_dir_d ≥ 2`** 이면 각 기약 키 `(p_m, q_m) ∈ keys` 의 대표 극각 **`φ_m = math.atan2(p_m, q_m)`** (`cm.compute_lc_jn` 의 `atan2(x − x_c, y − y_c)` 축 순서와 일치하며 `i/g − 0.50` 뺄셈 반올림 없음) 을 구하고, 기준 방향 `φ_0 = φ_0` (`keys[0]`) 을 뺀 원형 접힘 **`Δφ_m = math.atan2(math.sin(φ_m − φ_0), math.cos(φ_m − φ_0))`** · **`Δs_m = R_AM · Δφ_m`** 로 중심화해 `J_tot = math.fsum(J_group[k] for k in keys)`, `Δs_mean = math.fsum(J_m · Δs_m) / J_tot`, `var_s = math.fsum(J_m · (Δs_m − Δs_mean)²) / J_tot` 로 **`L_c_jn_corrected_per_disk[d] = math.sqrt(max(0.0, 12.0 · var_s))`** 를 산출한다.
   - **원시 · 지지 · 보정 3종 분리 보존**:
     - 원시(잠긴 코어 무변경 출력): `L_c_jn_per_disk_raw` (`= L_c_jn_per_disk`), `L_c_jn_total_raw` (`= L_c_jn_total`).
     - 지지 방향 수: `n_pos_am_nodes_dwell_end_per_disk[0..6]`, **`n_distinct_am_dir_dwell_end_per_disk[0..6]`**.
     - 보정(판정·분모 기준): **`L_c_jn_corrected_per_disk[0..6]`**, **`L_c_jn_corrected_total = Σ_{d=0..6} L_c_jn_corrected_per_disk[d]`**.
2. **보정 호 기반 압착 원판 부분집합 `S_pinched` 및 탄성 분모 · 보조 `Λ` 재산출**:
   - **`S_pinched = { d ∈ {0..6} : n_distinct_am_dir_dwell_end_per_disk[d] >= 2 and L_c_jn_corrected_per_disk[d] > 0.0 }`**
   - `pinched_disk_ids_dwell_end = sorted(S_pinched)`, `n_pinched_dwell_end = len(S_pinched)`
   - `u_el_pinched_release_start = Σ_{d ∈ S_pinched} u_el_release_start_per_disk[d]`
   - `u_el_total_release_start_cluster = Σ_{d=0..6} u_el_release_start_per_disk[d]`
   - `ke_apic_release_start_per_disk[0..6]` · `ke_pinched_release_start = Σ_{d ∈ S_pinched} ke_apic_release_start_per_disk[d]` · `ke_over_e_tot_pinched_release_start = ke_pinched / (ke_pinched + u_el_pinched)` (`None` if 분모 `≤ 0.0`)
   - **`Lambda_jn_pinched_el = (W_ad · L_c_jn_corrected_total) / u_el_pinched_release_start`** (`S_pinched == ∅` 또는 `u_el_pinched_release_start ≤ 0.0` 이면 `None`; 양의 분모에서 `W_ad == 0.0` 이면 수치 `0.0`)
   - **`Lambda_theta_pinched_el = (W_ad · L_c_theta_total) / u_el_pinched_release_start`** *(분자 `L_c_theta_total = R_AM · θ_react_total_dwell_end(ε) · π / 180` 은 클러스터 전체 AM 반응각 점유 호 길이임을 명시; `S_pinched == ∅` 또는 `u_el_pinched_release_start ≤ 0.0` 이면 `None`; 양의 분모에서 `W_ad == 0.0` 이면 수치 `0.0`)*
   - *(기존 v2.3 클러스터 전체 키 `e_tot_release_start_cluster`, `ke_over_e_tot_release_start`, `Lambda_jn`, `Lambda_theta` 도 함께 보존하며, `S_pinched` 및 `L_c_jn_corrected_total` · `u_el_pinched_release_start` 의 영수증 내부 일관성을 r2 검증기가 매 팔 재검산해 불일치 영수증을 거부한다.)*
3. **`HOLD_FREE` 날 재접촉 독립 진단 키 (R6 보완 #3)**:
   - `blade_projection_diag`: 단계별 `{steps, n_jbn_positive, max_jbn}` — 특히 `HOLD_FREE` 의 `n_hold_free_jbn_pos` 와 `max_hold_free_jbn` 을 직접 기록해 AM 분리(`G3B0-R2-NEG`)와 독립적으로 날 재접촉 여부를 관측한다.

---

## 3. 단계별 팔 행렬 · 관문 · 통과 기준

### 3-1. Stage 3B-0 r2 — 7원판 `W_ad = 0` 기준선 수렴 + 이탈 진단 (7 팔 · `STAGE3B0_R2_REGISTRATION = "coating_stage3b0_r2_7disk_baseline_20261213_v3_2"`)

| # | 팔 ID | `c` (`grid`) | `dt` | `seed` | `μ` | 단계별 걸음 수 | `cpu_cluster` 어림 [추정 · 상한 아님] | 역할 |
|---:|---|---:|---|---:|---:|---:|---:|---|
| 1 | `S3B0R2_C18_MU50_DT36_S202` | 18 (300) | `dt_CFL(36)` | 202 | 0.50 | `52,660` | `1.85 h` | 격자 사다리 (`dt` 고정 · `C3-03`) |
| 2 | `S3B0R2_C24_MU50_DT36_S202` | 24 (400) | `dt_CFL(36)` | 202 | 0.50 | `52,660` | `2.82 h` | 격자 사다리 (`dt` 고정) |
| 3 | `S3B0R2_C36_MU50_DT36_S202` | 36 (600) | `dt_CFL(36)` | 202 | 0.50 | `52,660` | `5.86 h` | 격자 사다리 + `36c s202` 기준팔 (`W* = 0` 음성 대조) |
| 4 | `S3B0R2_C24_MU50_DT24_S202` | 24 (400) | `dt_CFL(24)` | 202 | 0.50 | `35,107` | `1.88 h` | `dt` 사다리 (`24c` 고정 · `1×`) |
| 5 | `S3B0R2_C24_MU50_DT24H_S202` | 24 (400) | `dt_CFL(24)/2` | 202 | 0.50 | `70,213` | `3.75 h` | `dt` 사다리 (`24c` 고정 · `½×`) |
| 6 | `S3B0R2_C36_MU50_DT36H_S202` | 36 (600) | `dt_CFL(36)/2` | 202 | 0.50 | `105,319` | **`11.72 h`** | **`COAT3A1-RES-P2-01` 단독 `36c DT2` 확인 팔** |
| 7 | `S3B0R2_C36_MU50_DT36_S101` | 36 (600) | `dt_CFL(36)` | 101 | 0.50 | `52,660` | `5.86 h` | **`3B-1 r2` `s101` 팔용 `W* = 0` 음성·기하 대조** |

- **Stage 3B-0 r2 관문 (`evaluate_stage3b0_r2_suite`)**:
  - **`G3B0-R2-L` (확장 에너지 장부 + `E_exit` · 7/7 · `B-02` 정확 식 고정 · 문턱 0 완화)**:
    - 공용 동결 헬퍼 **`coating_mpm_stage3b._verify_finite_gl` (`scripts/coating_mpm_stage3b.py:2241–2249`)** 의 판정을 그대로 따른다: 전 7팔 `PINCH+DWELL` 무이탈 완주, 각 잔차 `0.0 ≤ max_identity_rel_residual, max_registered_step_identity_rel_residual, max_registered_cum_identity_rel_residual, max_registered_identity_rel_residual ≤ 1e-12`, 그리고 종합 잔차 `a = max_registered_identity_rel_residual` 와 성분 최댓값 `m = max(step, cum)` 의 **양방향 상대 일치식 `|a − m| ≤ 1e-12 · max(|a|, |m|)`** (`m ± 8e-16` 변조 양방향 거부, `m · (1 + 1e-13)` 수용, `m · (1 + 2e-12)` 거부), `max_Pi ≤ 0.01 max W_b`, 엄격 `sum_pos_subproj == 0.0`, `d_xfer_sign_ok`, `d_pl_sign_ok`, `min_j_bn ≥ 0`, 원시 `min_am_jn_node == min_am_jn_node_raw ≥ 0`.
    - r2 전용 `_verify_arm_spec_and_ledger_r2` 로 `build_stage3b_r2_phases(dt_eff)` 의 5종 단계 경계·걸음 수·`T_TOTAL_STAGE3B_R2` (`TIME_STEP_FP_TOL = 1e-9`) 및 `IM-02` 이탈·분리 자료형·교차 정합성, 그리고 §2-3 `L_c_jn_corrected_*` · `S_pinched` · `u_el_pinched_release_start` 내부 일관성을 전수 검증한다.
  - **`G3B0-R2-NEG` (`W_ad = 0` 음성 대조 · `36c s202` & `s101` · 문턱 0 완화)**: v2.3.2 `G3B0-NEG` 와 100% 동일 — 두 `36c W* = 0` 팔 모두 `HOLD_FREE` 꼬리 창(`5 T_1`)에서 7원판 개별 `am_jn_tot_d == 0` (`n_attached == 0`), `bar_θ_react_total(ε) == 0.0°`, 7원판별 3범주(`SEPARATED / DOMAIN_EXIT`) 전수 기록.
  - **`G3B0-R2-C` (정적 압착 하중 수렴 · 사후 개정 `posthoc_amendment: true`, `amendment_id: "G3B0-R2-C1"` · `B-01` 보정 호 기준)**:
    1. **비영 압착 필수 (단일점 1-ULP 반올림 및 영하중 우회 차단)**: 전 7팔 모두 **`P_bar_W > 0.0`**, **`P_dwell > 0.0`**, **`L_c_jn_corrected_total > 0.0`**, 및 **`n_pinched_dwell_end >= 1`** (유한 실수/정수) 이어야 한다. 어느 한 팔이라도 단일점(`n_dir_d < 2` → `L_c_jn_corrected_per_disk[d] = 0.0`)만 남아 `n_pinched_dwell_end == 0` 또는 `L_c_jn_corrected_total == 0.0` 이면 즉시 FAIL.
    2. **주 수렴 관문 2종 (`P_bar_W`, `P_dwell`)**:
       - `dt36_pair` (`S3B0R2_C36_MU50_DT36_S202` vs `DT36H`): `|x_DT2 − x_base| / |x_DT2| ≤ 0.05 + 1e-12`,
       - `dt24_pair` (`S3B0R2_C24_MU50_DT24_S202` vs `DT24H`): `|x_DT24H − x_DT24| / |x_DT24H| ≤ 0.05 + 1e-12`,
       - 격자 사다리 `18c → 24c → 36c` (`DT36` 고정): `GC-1` 통과(`|d₂|/|x₃| ≤ 5%`, 포화 바닥 `2.0%`, `ord_ok` 시 `R ≥ 0.843` · `|d₁|/|x₃| ≤ 15%`).
    3. **`C3-09` 창 폭 민감도 의무 보고**: 전 7팔 `P_bar_W_half`, `P_bar_W`, `P_bar_W_double` 모두 유한 양수 보고 필수.
    4. **`I_pinch` 3층 붕괴 과도 진단 (비관문 · 의무 보고)**: 전 7팔 `I_pinch` 유한·`≥ 0.0` 검증 및 `dt36_pair` · `dt24_pair` · `18c→24c→36c` 비교치를 `details["G3B0-R2-C"]["I_pinch_collapse_diag"]` 에 의무 기록(분모 `== 0.0` 으로 비율 미정의 시 예외 없이 `rel_diff = None` 과 `reason = "ZERO_DENOMINATOR"` 기록; 음수/비유한 `I_pinch` 는 FAIL).
  - **공식 판정 분기**: **`3B0_R2_PASS ⇔ G3B0-R2-L ∧ G3B0-R2-NEG ∧ G3B0-R2-C`**. 셋 중 하나라도 실패하면 **`3B0_R2_HOLD`** 로 `3B-1 r2` 진입을 자동 차단(`G3B0-R2-PREREQ`)하며, 실패 경로에서 기존 `PASS` 요약이 절대 잔존하지 않도록 원자적으로 덮어쓴다(`IM-03`).

### 3-2. Stage 3B-1 r2 — 7원판 `W_ad > 0` (`W*` `100×` 스윕 · `36c` 고정 · 9 팔 + 조건부 1팔 · `3B0_R2_PASS` + 1저자 별도 승인 뒤 진입)

| # | 팔 ID | `W*` | `σ_c/σ_y` | `seed` | `dt_base` | `n_sub` | `T_coh/dt_eff` | 단계별 부스텝 | `cpu_cluster` 어림 [추정 · 상한 아님] | 역할 |
|---:|---|---:|---:|---:|---|---:|---:|---:|---:|---|
| 1 | `S3B1R2_C36_MU50_W3e4_SC05_S202` | `3e-4` | 0.5 | 202 | `dt_CFL(36)` | `2` | `30.60` | `105,319` | `11.72 h` | 주 `100×` 스윕 하단 |
| 2 | `S3B1R2_C36_MU50_W1e3_SC05_S202` | `1e-3` | 0.5 | 202 | `dt_CFL(36)` | `1` | `27.94` | `52,660` | `5.86 h` | 주 `100×` 스윕 |
| 3 | `S3B1R2_C36_MU50_W3e3_SC05_S202` | `3e-3` | 0.5 | 202 | `dt_CFL(36)` | `1` | `48.39` | `52,660` | `5.86 h` | 주 `100×` 스윕 (중심 기준) |
| 4 | `S3B1R2_C36_MU50_W1e2_SC05_S202` | `1e-2` | 0.5 | 202 | `dt_CFL(36)` | `1` | `88.34` | `52,660` | `5.86 h` | 주 `100×` 스윕 |
| 5 | `S3B1R2_C36_MU50_W3e2_SC05_S202` | `3e-2` | 0.5 | 202 | `dt_CFL(36)` | `1` | `153.01` | `52,660` | `5.86 h` | 주 `100×` 스윕 상단 |
| 6 | `S3B1R2_C36_MU50_W1e3_SC10_S202` | `1e-3` | 1.0 | 202 | `dt_CFL(36)` | `2` | `27.94` | `105,319` | `11.72 h` | `σ_c` `2×` 둔감성 짝 (`C3-07`) |
| 7 | `S3B1R2_C36_MU50_W3e3_SC10_S202` | `3e-3` | 1.0 | 202 | `dt_CFL(36)` | `1` | `24.19` | `52,660` | `5.86 h` | `σ_c` `2×` 둔감성 짝 (`C3-07`) |
| 8 | `S3B1R2_C36_MU50_W3e3_SC05_S101` | `3e-3` | 0.5 | 101 | `dt_CFL(36)` | `1` | `48.39` | `52,660` | `5.86 h` | 다중 배치 시드 확인 (`3B-0 r2` `s101` 대조) |
| 9 | `S3B1R2_C36_MU50_W3e3_SC05_S202_DT2` | `3e-3` | 0.5 | 202 | `dt_CFL(36)/2` | `1` | `96.77` | `105,319` | `11.72 h` | **`COAT3A1-RES-P2-01` 단독 `36c DT2` 확인** |
| 조건부 | `S3B1R2_C36_MU50_W1e4_SC05_S202` | `1e-4` | 0.5 | 202 | `dt_CFL(36)` | `3` | `26.50` | `157,978` | `17.57 h` | `#1` 부착 잔존 시에만 추가 (`3B-1b r2`) |

- **3B-1 r2 관문**: v2.3.2 §3-2 (`G3B0-R2-PREREQ` [선행 `3B-0 r2` 7팔 재검증 `3B0_R2_PASS` 강제], `G3B1-LEDGER`, `G3B1-SIGMA` `≤ 3.0°`, `G3B1-DT36` `≤ 3.0°`, `G3B1-MONO` 허용폭 `1.0°` + `n_attached` 비감소 + 전이 관측) 및 `IM07-Q1` 재비준 2D 벡터 변위 사다리꼴 점착 일 공식을 그대로 계승한다.

---

## 4. 구현 전 단위 시험 계획 (`T_3B0R2_1..T_3B0R2_6` · 시험 먼저 · R6 보완 3건 전면 반영)

1. **`T_3B0R2_1` (잠금 무변경 & r2 기하·마디·5종 시간표 검증)**: `coating_mpm_stage3a.py` · `coating_mpm_stage3b.py` · v2.3.2 사전등록서 해시 무변경 단언, `y_b,end = 0.4400` 및 `y_rel_end = 0.5200` 의 `18/24/36c` `φ_b == 0.0`, `t = 0` AM/날 헤일로 입자 `0` 개, 5종 단계별 걸음 수(`52,660 / 105,319 / 35,107 / 70,213 / 157,978`) 및 최대 순차 누적 시각 오차 `≤ 1e-10 < TIME_STEP_FP_TOL = 1e-9` 단언.
2. **`T_3B0R2_2` (`B-01` 정수 격자 기약 반직선 반례 & `G3B0-R2-C` 경계·영하중·`I_pinch` 진단 검증)**:
   - 단일 접촉 마디(`n_pos=1, n_dir=1` — 원시 `compute_lc_jn ≈ 1.50e-18` 반올림 발생 마디 포함), 축 방향 동일 반직선 2마디(`g=300: (150,119),(150,120)`), **비축 대각 동일 반직선 2마디(`g=300: (187,103),(188,104) → (1,1)`, `g=400: (250,138),(251,139)`, `g=600: (224,208),(225,207)` — 부동소수 `atan2` 가 `6.92e-17` 을 내는 반례 포함)** 모두 **`n_dir=1`, `L_c_jn_corrected=0.0`, `n_pinched=0`, 합성 `G3B0-R2-C` FAIL** 로 차단됨을 검증.
   - 실제 2방향 양성 대조(`g=300: (151,119),(152,119)`, 반대 반직선 `(151,66),(149,66)`), 입력 순열 불변성, **비축 동일 반직선 원판(`U_el=3e-6`) + 실제 2방향 원판(`U_el=1e-6`) 혼합 시 정확 분모 `u_el_pinched = 1e-6` (`Lambda_theta_pinched_el` 4배 왜곡 차단)**, 및 **중심 변위 `(0,0)` (`J > 0`) · 비격자 좌표 · `g % 50 != 0` · 음수/비유한 `J` 명시 거부(`ValueError` / `TECH_HOLD`)** 를 검증.
   - 빈 집합(`S_pinched == ∅`), `u_el_pinched == 0.0`, 양의 분모 + `W_ad == 0.0` (수치 `0.0`), 및 `pinched_disk_ids` / `n_pinched` / `L_c_jn_corrected_total` / `u_el_pinched` 중 하나라도 불일치하게 변조된 영수증 거부 검증.
   - `P_bar_W` · `P_dwell` · 3창(`W/2, W, 2W`) 중 어느 하나라도 `0` 또는 비유한이면 `3B0_R2_HOLD` 거부, 시간쌍 `5.0%` 통과 vs `5.0001%` 실패, `I_pinch` 만 `30%` 변할 때 `G3B0-R2-C` 통과 + 진단 기록, `I_pinch == 0.0` 일 때 `rel_diff = None` + `ZERO_DENOMINATOR` 사유 기록, `I_pinch < 0` 또는 `NaN` 거부, 및 봉인 v2.3 영수증 입력 시 `3B0_R2_HOLD` 거부 확인.
3. **`T_3B0R2_3` (비침습 관측 래퍼 실가동 · `DWELL` 끝 vs `HOLD_FREE` 날 반력 독립 기록)**:
   - `12c` 단기 r2 실행(`y_b_end_snap = 0.4400` 명시)에서 원시 `L_c_jn_per_disk_raw`, 지지 방향 수 `n_distinct_am_dir_dwell_end_per_disk`, 보정 `L_c_jn_corrected_per_disk`, `ke_apic_release_start_per_disk`, `n_pinched_dwell_end ≥ 1`, `res ≤ 1e-12`, 및 **`blade_projection_diag` (`DWELL` 끝과 `HOLD_FREE` 를 분리해 `n_hold_free_jbn_pos` · `max_hold_free_jbn` 직접 기록 — AM 분리로 날 무재접촉을 대체 판정하지 않음)** 확인.
4. **`T_3B0R2_4` (`B-02` 양방향 상대식 · r2 시간표 검증 · `IM-02/03/05/06` 계승)**:
   - 공용 `_verify_finite_gl` 기준 **`m ± 8e-16` 양방향 FAIL**, **`m · (1 + 1e-13)` PASS**, **`m · (1 + 2e-12)` FAIL** 검증.
   - `_verify_arm_spec_and_ledger_r2` 가 r2 5종 단계 경계와 `T_TOTAL_STAGE3B_R2` 를 강제하고 v2.3 (`34,656`-step / `T_tot = 10.3794`) 영수증의 상호 오입력을 거부하며, `−0.20·Δt` 변조·문자열 속도·`OverflowError` 거부, 예외/손상 JSON 시 기존 `PASS` 원자적 `3B0_R2_HOLD` 교체, `3B0_R2_HOLD` 시 `3B-1 r2` 진입 차단(`rc=2`) 확인.
5. **`T_3B0R2_5` (비식별 r2 실행 블록 위생 · 압축 전후 변조 거부 · 가짜 Slurm/로컬 E2E)**: `s3b0_r2_run.sh` / `s3b0_r2_block.txt` `SYNC_OK`, 별칭/경로/`!`/TAB/CR/BOM 0건, 압축 전후 `physics_result=true` / `gates` 변조 거부, 중립 소유자 `0:0`, 자기제외 `SHA256SUMS.txt` `sha256sum -c` 통과.
6. **`T_3B0R2_6` (기존 94개 코팅 회귀 비회귀)**: 기존 코팅 10개 모듈 **94/94 PASS** (`-W default`, 경고 0건) 유지.

---

## 5. 계산 비용 및 자원 배치 계획 (봉인 `cpu_cluster` 실측 속도 기준 · 참고 어림)

- **봉인 Stage 3B-0 (`docs/data/coating_stage3b0_20261213/`) 실측 최악 속도 [관찰]**: `18c: 126.741 ms/step`, `24c: 192.488 ms/step`, `36c: 400.478 ms/step`.
- **Stage 3B-0 r2 (7팔, 7워커 병렬) 참고 어림 [추정 · 상한 아님]**: 합 `33.73` 코어·시간, 최장팔 `S3B0R2_C36_MU50_DT36H_S202` (`105,319` 걸음) **`~11.72 h`** (`--time=36:00:00` 대비 `3.07×` 여유), 나머지 6팔 `1.85–5.86 h`. *(점착 계산·병렬 경합 추가 비용은 미실측이므로 실제 벽시간 상한으로 쓰지 않으며, `V2-B02` 2단계 `dry-bench` 실측을 본 발사 전 의무화한다.)*
- **배치 후보**: 유휴 `cpu_cluster` (`--time=36:00:00`, 7워커) 또는 유휴 `cpu_workstation` (7워커). 실제 본 발사는 `COAT3B0-R2V3-1213` **GO** → `T_3B0R2_1..6` 시험 우선 구현·독립 검증 → 1저자 명시 발사 승인 및 DFT 통지 확인 후에만 진행한다.

---

## 6. 1저자 비준 기록 (`3B0-R2-Q1..Q4` · 2026-12-13 · v3.2 `B-01` 정수 격자 기약 반직선 마감)

| Q | 항목 | 비준 내용 |
|---|---|---|
| **`3B0-R2-Q1`** | 개정 경로 | **방안 `R2-A` 확정**: 기존 2–3–2 7원판 기하 연속성 유지 + `y_b,end = 0.4400 / y_rel_end = 0.5200` (`φ_b = 0`) + **`G3B0-R2-C` 주 관문 `P_bar_W` · `P_dwell` 2종 사후 개정(`+` 보정 호 길이 `L_c_jn_corrected_total > 0` · `n_pinched_dwell_end ≥ 1` 강제) · `I_pinch` 3층 붕괴 진단 분리** |
| **`3B0-R2-Q2`** | 날 속도 | **`1.0 V_B` (`Mach = 0.030`, Stage 3A 동일)** — 최장팔 `36c DT2 = 105,319` 걸음(`~11.72 h` 어림, `36 h` 대비 `3.07×`) |
| **`3B0-R2-Q3`** | 보정 지지 `S_pinched` · `Λ` 병기 | 잠긴 `coating_mpm_stage3a/3b.py` 0바이트 비침습 관측으로 **정수 격자 기약 반직선 키 `(u/d, v/d)` (`d = gcd(|u|,|v|)`, `(0,0)` 거부) 기반 `n_dir_d < 2 → 0.0` 및 중심화 분산 `L_c_jn_corrected_per_disk`** 산출 → 원시/지지/보정 3종 분리 보존 및 보정값 기준 `S_pinched` · `U_el_pinched` · `Lambda_*_pinched_el` 재산출 (`B-01` 폐쇄) |
| **`3B0-R2-Q4`** | 진행 순서 | Codex 초소형 재확인 **`COAT3B0-R2V3-1213`** (`B-01` 정수 격자 기약 반직선 종결 확인) **GO** → `T_3B0R2_1..6` 시험 먼저 구현 → 1저자 별도 발사 승인 후 `3B-0 r2` 투입 |
