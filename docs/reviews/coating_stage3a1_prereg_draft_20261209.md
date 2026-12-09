# 코팅 2D MPM Stage 3A-0 사후 개정 · 폴백 `GS-1(1b)` 확정 · Stage 3A-1 사전등록 v2 (2026-12-09 · 결과 0 건)

> **`[결과 전 개정 v2 · 2026-12-09 · COAT3A1-1209 (HOLD) 처분 · 1저자 "권고대로" 경로 (A)]`**: 독립 반박 `COAT3A1-1209` (`docs/reviews/agy_review_coat3a1_20261209.md`, P1=2 · P2=4 · P3=3 · Antigravity 판정 · Codex verified 아님) 에서 ① `COAT3A1-P1-01` (`particle_am` 미투영 `affine` 응력 누설 · `P_dwell −77.8%~−82.5%` · `U_el −61.0%~−71.3%`) 과 ② `COAT3A1-P1-02` (3A-1 `C3-07` `dt ≤ T_coh / 20` 모순 · `18c` `ω·dt = 2.017` 발산 · `s_p` vs `A_p` 충돌) 가 직접 재현됐다. 1저자 12-09 *"권고대로"* 결정에 따라 결과 0 건 상태에서 다음을 확정·개정한다:
> 1. **Part 1 `particle_am` 6팔 확인 런 중단·격리 (`QUARANTINED_COAT3A1_P1_01`)** 및 **폴백 `GS-1(1b)` (`legacy_node` · `MU50` 36c 한정 · `MU00` 제외)** 채택 (`--run-contact-cal` 기본 `rc=2` 거부 · `--evaluate-posthoc --adopt-gs1-1b-fallback` → `READY_STAGE3A1_MU50_36C_GS1_1B`, 원 r3 `3A0_HOLD` 영구 보존).
> 2. **Part 0 `P2-01` · `P2-02` · `P2-04` 시험 먼저 보강 완료** (`11/11 OK` + r3 `18/18 OK`, 경고 0).
> 3. **Part 2 Stage 3A-1 `C3-07` 전면 개정 (`COAT3A1-P1-02` · `P2-03` 해소)**: `s_p = V_p/(0.5h)` 삭제 및 정수 4-이웃 결손 집합 `∂Ω_0` 단일 `A_p = 2π R_SE / N_∂Ω0` 고정, `dt_eff = min(dt_CFL(c), T_coh / 20)` (정수 `n_sub = ceil(20 * dt_CFL / T_coh)`) 전 팔 의무화, `A_p` 33.33% 신장 한계(`+8.33%~+12.38%`) 명시, 시험 목록 `T_AD1..T_AD7` 로 확장.

- **작성일**: 2026-12-09 (v1 초안 → **v2 개정**) · **작성**: agy 실무 (`agy/handoff-1209`, 바탕 핀 afd05b631) · **근거**: `docs/reviews/coating_stage3a0_disposition_20261209.md` · `docs/reviews/agy_review_coat3a1_20261209.md` (`COAT3A1-1209` · Antigravity 표지 · Codex verified 아님) · `docs/reviews/coating_stage3a0_prereg_draft_20261206.md` (r3).
- **표지 (모든 산출물 공통)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `study_scope: STAGE3A1_SINGLE_DISK_WAD_SWEEP_V2_GS1_1B`.
- **실행 상태**: 새 생산 시뮬레이션 **0 건** · `hit2` 접속 **0 건** · `W_ad > 0` 점착 물리 커널(`C3-07`, `T_AD1..T_AD7`) 및 `COAT3A1-IMPL2-1209` (**GO** · P1=0, P2=3, P3=3) 후속 보강(`P2-01..02`, `P3-01..02`) 완료 · 11팔 `hit2` 실행 블록 준비 완료 (최종 발사 GO 및 DFT 사전 알림은 1저자 몫) · 공유 기록 3 종 (`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`) 무변경.
- **원 규칙 (r3) 판정 영구 보존**: Stage 3A-0 r3 공식 판정 **`3A0_HOLD (G-E0, G-C, G-S)`** 는 **`NOT_MET`** 으로 영구 보존하며 소급 변경하지 않는다. Part 0 의 문턱·정의 개정은 모두 **`POST_HOC_AMENDMENT`** 표지를 단다.
- **값 표지**: [관찰] = 적재된 Stage 3A-0 40팔 영수증 직접 계산 / [코드] = `scripts/coating_mpm_stage3a.py` · 단위 시험 직접 확인 / [추론] = 지배식·수치 해석 / [추정] = 시간·비용 어림 / [미확인] = 미실측.

---

## Part 0. Stage 3A-0 r3 사후 개정 (`E0-1`, `GS-1`, `GC-1` · `P2-01/02/04` 보강 완료)

- **구현**: `scripts/coating_mpm_stage3a.py` (sha256 4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2) · **시험 먼저**: `scripts/test_coating_stage3a0_amendment_and_contact.py` (sha256 e5cc39a405efa4afb53f06a9d5d4680cb7138f34d86d4a253ca2c3ef571a0a6c, 고치기 전 4 실패/오류 → 고친 뒤 **11/11 OK**) + `scripts/test_coating_stage3a1_adhesion.py` (sha256 939bcc3bb66a977d61d580ed65a8b3f3a3d285b3388bc12f73c1cf7d67b3cb72, **14/14 OK**) + 기존 r3 `test_coating_mpm_stage3a.py` T1–T19 **18/18 OK** (전원 `43/43 OK`, 경고 0).
- **v2 보강 항목 (`COAT3A1-P2-01` · `P2-02` · `P2-04`)**:
  - `GC-1` (`evaluate_gc_ladder_posthoc`): `ord_ok` 시 1단계 도약 `|d₁|/|x₃| ≤ 15%` 상한 추가(`(0.000, 0.955, 1.000)` 거부), 포화 전용 통과(`sat_only_no_order_proof`) 및 `R < 1` 진단(`r_below_one_diag`) 필드를 명시해 "`sat = 2.0%` 통과는 점근 수렴 차수 증명이 아니라 2% 유계 편차 수용" 임을 기록.
  - `E0-1` (`evaluate_ge0_posthoc_e01`): `E0` 4팔 `max_Pi/E0 ≤ 3.0%`, 전 7팔 `max_identity_rel_residual ≤ 1e-12`, `E0t` 4배 축소 실질 감쇠비 `max_Pi(DT10)/max_Pi(DT025) ≥ 2.5` (실측 `4.434`) 를 필수 검사로 추가.
  - 라우팅 & 격리 (`evaluate_stage3a0_posthoc_amendment` · `evaluate_contact_cal_6arms`): `MU00` 이 `FAIL` 이면 `HOLD_POSTHOC` 로 분기, `CONTACT_CAL_PASS` 에 전 6팔 `status == "COMPLETE"` 필수 추가, `--run-contact-cal` 기본 `rc = 2` 거부(`QUARANTINED_COAT3A1_P1_01`), `--adopt-gs1-1b-fallback` 으로 `READY_STAGE3A1_MU50_36C_GS1_1B` 출력 (`legacy_node` 무변경 · 비트 일치 보존).
- **원자료 대조 결과 (`--evaluate-posthoc --adopt-gs1-1b-fallback --out docs/data/coating_stage3a0_20261207`)** [관찰]:

| 관문 | 원 r3 판정 (영구 보존) | 사후 개정 판정 (`POST_HOC_AMENDMENT`) | 핵심 근거 [관찰 · 코드] |
|---|---|---|---|
| `G-R` · `G-L` · `G-A` · `G-B` · `G-θ` | **PASS (5/8)** | **PASS (무변경)** | 7원판 회귀 `trace_sha256` 2/2 비트 일치 · 항등식 잔차 `≤ 1.11e-16` · `max_Pi = 0.0` (접촉 팔) · 꼬리 창 반력 노드 0 |
| `G-E0` (`E0-1`) | **`NOT_MET`** | **`PASS_POSTHOC`** | 소성 0 (`7/7`) · 부호 (`7/7`) · 항등식 `≤ 1.11e-16` (`7/7`) · `E0` `max_Pi/E0 ≤ 2.40% ≤ 3.0%` (`4/4`) · `E0t` `max_Pi/E0` 단조 감소 (`3.55% → 1.69% → 0.80%`, 감쇠비 `4.434 ≥ 2.5`) · FFT 주기 (`+0.085%`) |
| `G-S` (`GS-1`) | **`FAIL` (`MU50`) / `O(h)_OFFSET` (`MU00`)** | **`MU50`: `PASS_OH_CONVERGENT` / `MU00`: 제외 (`O(h)_OFFSET`)** | `MU50` (`−0.215 → −0.147 → −0.052h`, `|Δθ|=0°`) `o(h)` 수렴 통과. `MU00` (`−0.313h`) 은 Stage 3A-1 에서 제외 (알려진 한계) |
| `G-C` (`GC-1`) | **`NOT_MET`** | **적분 하중 3 종 `PASS` (`sat`/`ord`) / `L_c^jn` 격자 `FAIL` (알려진 한계)** | 적분 하중 12/12 통과 (`0.26%–2.23%`, `dt` 사다리는 `sat_only_no_order_proof=True` 명시). **C3-13 반례 2 종 및 95.5% 1단계 도약 반례 모두 FAIL 단언**. `L_c^jn` 격자 수축(`−12.10%` @ `MU50`)은 알려진 한계로 기록하고 3A-1 `Λ` 는 `L_c^jn` · `L_c^θ` 병기 |
| **종합** | **`3A0_HOLD (G-E0, G-C, G-S)`** | **`READY_STAGE3A1_MU50_36C_GS1_1B`** | 1저자 12-09 *"권고대로"* 폴백 `GS-1(1b)` (`legacy_node` · `MU50` 36c 한정) 채택 · `particle_am` 격리 |

---

## Part 1. Pre-3A-1 `particle_am` 6팔 확인 런 — ⛔ 격리 (`QUARANTINED_COAT3A1_P1_01`) 및 폴백 `GS-1(1b)` 확정

- **격리 사유 (`COAT3A1-P1-01`)**: `particle_am` 은 격자 AM 투영(`st1`/`st2`)을 건너뛰고 미투영 `gv` 로 만든 `affine` (`C_p`) 을 `f_trial = (I + dt·C_p)@F` 에 그대로 넘겨 `12c PINCH+DWELL` 에서 `P_dwell` 이 −77.84%~−82.46%, `U_el_rel` 이 −61.0%~−71.3% 붕괴하고 격자 정련(`dt/h²`) 시 악화된다 (`docs/reviews/agy_review_coat3a1_20261209.md`).
- **처분 (1저자 12-09 *"권고대로"* 경로 (A))**:
  1. `particle_am` 6팔 확인 런은 발사하지 않고 **중단·격리**한다 (`--run-contact-cal` 기본 `rc = 2` 차단).
  2. 사전 등록된 폴백 **`GS-1(1b)` (`contact_mode = "legacy_node"` · `MU50` 36c 기준 한정 · `MU00` 제외)** 로 Stage 3A-1 에 진입한다 (`legacy_node` 는 `P1-01` 무영향 · `12c` 활성 접촉 600걸음 및 `T1–T19` 18/18 비트 불변 확인 완료).
  3. 추후 `MU00` 점착이 필요해지면 별도 2차 접촉 개정(격자 정합 AM 투영 또는 `affine` 재투영 + `12c PINCH+DWELL` 평형 회귀 시험 + 재검증)을 새 사전등록으로 수행한다.

---

## Part 2. Stage 3A-1 본 등록 v2 (`W_ad > 0` · `GS-1(1b)` `legacy_node` `MU50` 36c 기준 · 결과 0 건)

> **진입 선행 조건**: (1) ✅ Part 0/1 폴백 `GS-1(1b)` (`legacy_node` · `MU50` 36c 한정) 1저자 확정 + (2) 본 v2 에 대한 `COAT3A1-R2-1209` 좁은 재확인 통과 + (3) `T_AD1..T_AD7` 시험 먼저 구현·통과 + (4) 1저자 `hit2` 실행 GO (DFT 쪽 사전 알림 포함).

### 2-1. 점착 법칙 (`C3-07`, `C3-17` 준수 · `v2` 개정 `COAT3A1-P1-02` · `P2-03` 해소)

- **배경 접촉 연산자 (고정)**: `contact_mode = "legacy_node"`, `μ = 0.50` (`MU50`, 36c 기준 `δ_eq = −0.052h ≤ 0.1h`, `|Δθ| = 0°`). `MU00` 은 `O(h)_OFFSET` 한계로 제외한다.
- **작용 자리 · 거리**: 입자 단위 해석 AM 표면 거리 `δ_p = |x_p − X_AM| − R_AM − 0.25 h` (노드 탐색 띠에 묶지 않음 · `h` 무관). 법선 `n_p` 는 AM 해석 외향 법선.
- **날–SE 점착**: **`0` 고정 (`C3-17`)** — 등록 개정 없이 0 이 아닌 날 점착 금지.
- **금지 사항 (`C3-07`)**: "충격량 > σ_c · A · dt 까지 붙음" 꼴의 충격량 상한식 금지.
- **단일 경계 집합 `∂Ω_0` 및 점착 면적 `A_p` (`COAT3A1-P1-02` 충돌 해소 — `s_p = V_p/(0.5h)` 삭제)**:
  - `seed_single_disk_r3` 의 초기 2×2 입자 정수 격자 인덱스 `(ix, iy)` 에서 4-이웃(`(ix±1, iy)`, `(ix, iy±1)`) 중 하나 이상이 원판 집합 밖에 있는 **정수 4-이웃 결손 외곽 1층 집합 `∂Ω_0`** 을 유일한 경계 집합으로 정의한다 (`N_∂Ω0 = 100 / 132 / 200` @ `18 / 24 / 36c`).
  - `p ∈ ∂Ω_0` 인 입자만 유일 면적 **`A_p = 2π R_SE / N_∂Ω0`** (`1.884956e-3 / 1.427997e-3 / 9.424778e-4` @ `18 / 24 / 36c`) 을 보유하고, 내부 입자(`p ∉ ∂Ω_0`)는 `A_p = 0` 으로 고정해 `Σ A_p == 2π R_SE` 가 `h` 와 무관하게 기계 정밀도로 불변이다.
  - **알려진 한계 (`COAT3A1-P2-03` · 정량 기록)**: 33.33% 압축(`H = 0.040`) 시 2D 둘레는 초기 원(`0.188496`) 대비 스타디움 `+8.33%`, 타원 `+12.38%` 신장하므로 고정 `A_p` 는 압축 후 접촉 계면의 실제 점착 일 적분을 약 `8–13%` (국부 신장 포함 시 더 큼 `[추론]`) 과소 계상한다. 본 100× 무차원 `W*` 전이 스윕에서는 이 체계 한계를 명시한 채 고정 `A_p` 를 유지한다.
- **법선 정칙화 이중선형(bilinear) 비가역 손상 법칙 (`3A1-Q1`)**:
  - **입자별 비가역 손상 변수 `D_p ∈ [0, 1]`** (초기 `0` · 하중 접촉 이력에 따라 활성화된 입자만 점착 형성: `COAT3A1-R2-P3-01` 반영 — `GS-1(1b)` `legacy_node` 에서는 경계 입자 `p ∈ ∂Ω_0` 의 단일 조건 **`contacted_p = True` iff 과거 어느 걸음에서 `δ_p ≤ 0` 진입** 으로 고정한다; 즉 **접촉 이력이 없는 원거리 경계 입자는 절대 인력을 받지 않는다!**).
  - 정칙화 탄성–연화 이중선형 견인력 `T_n(δ_p, D_p)` (인장 `δ_p > 0` 에서만 `−n_p` 방향 인력):
    - 최대 개구량 이력 `δ_{max,p} = max_{τ ≤ t} δ_p(τ)` (접촉 활성화 이후).
    - 피크 개구량 `δ_0 = α_b · δ_c` (`α_b = 0.2` 고정), 완전 파단 개구량 `δ_c = 2 W_ad / σ_c` (`∫_0^{δ_c} T_n dδ_p = ½ σ_c δ_c = W_ad` 정확!).
    - 단조 인장 시: `0 < δ_p ≤ δ_0` → `T_n = σ_c (δ_p / δ_0)` (탄성); `δ_0 < δ_p < δ_c` → `T_n = σ_c (δ_c − δ_p) / (δ_c − δ_0)` (선형 연화); `δ_p ≥ δ_c` → `T_n = 0`, `D_p = 1` (영구 파단 · 재치유 없음, `3A1-Q4`).
    - 제하 시 (`δ_p < δ_{max,p}`): 원점 지향 선형 제하 `T_n = (1 − D_p) K_coh δ_p` (가역 탄성 에너지 `E_coh = Σ A_p · ½ (1 − D_p) K_coh δ_p²` + 비가역 점착 소산 `D_coh ≥ 0` 이 장부에 정확히 분리 계상!).
- **시간 적분 안정 조건 잠금 (`COAT3A1-P1-02` · `COAT3A1-R2-P2-01` · `R2-P3-02` 해소 — 모든 등록 팔에서 전역 `dt_eff ≤ T_coh / 20` 강제)**:
  - 점착 강성 `K_coh = σ_c / δ_0 = 2.5 σ_c² / W_ad` 에 의한 경계 입자 고유 주기 `T_coh = 2π √(m_p / (A_p K_coh))` (`A_p = 2π R_SE / N_∂Ω0` 기준) 에 대해, **모든 `W_ad > 0` 팔은 단일 전역 정수 분할 시간 간격을 의무 적용**한다 (`COAT3A1-R2-P3-02` 단일 고정):
    - **`n_sub = max(1, ceil(20 * dt_CFL(c) / T_coh))`**, **`dt_eff = dt_CFL(c) / n_sub ≤ T_coh / 20`** (`G1-LEDGER` 단순성을 위해 전역 단축으로 단일 고정; 실행 전 `T_coh / dt_eff ≥ 20.0` 을 fail-closed 단언).
  - **등록 팔별 `n_sub` 및 1-DOF 풀오프 일 오차 대조표 (`36c` · `dt_CFL(36) = 2.995156e-4` · 심플렉틱 오일러 정확 KE-일/사다리꼴 적분 `Σ T_n(d_k)·½(v_k + v_{k+1}) dt_eff`, `COAT3A1-R2-P2-01` 정정 반영)**:
    - `σ_c / σ_y = 0.5`: `W* = 1e-4` → **`n_sub = 3`** (`T_coh/dt_eff = 26.50`, KE-일 오차 **`+0.12%`**, 미분할 `n_sub = 1` 은 `+2.77%` 실패), `3e-4` → **`n_sub = 2`** (`30.60`, **`+0.03%`**), `1e-3 / 3e-3 / 1e-2` → **`n_sub = 1`** (`27.94 / 48.39 / 88.34`).
    - `σ_c / σ_y = 1.0` (둔감성 짝): `W* = 1e-3` → **`n_sub = 2`** (`27.94`, **`+0.19%`**), `3e-3` → **`n_sub = 1`** (`24.19`); 최악 시험 점 `1e-4` → **`n_sub = 5`** (`22.09`, **`+0.42%`**, 미분할 `n_sub = 1` 은 `+10.33%` 실패). *(주: 직전 초안의 `+0.31% · +0.19% · +0.19% · +0.60%` 는 `dt/50` 좌끝점 적분 값의 오인용이었으므로 `COAT3A1-R2-P2-01` 에 따라 실제 `dt_eff` 심플렉틱 오일러 KE-일 값으로 정정함.)*
    - `18c / 24c` 격자 검증 팔(`W* = 3e-3`, `σ_c/σ_y = 0.5`): `dt_CFL(36)` 고정 시 `T_coh/dt ≥ 48`, 격자별 `dt_CFL(c)` 사용 시에도 `n_sub` 공식이 `ω_coh·dt_eff ≤ π/10 ≈ 0.314 ≪ 2.0` 을 자동 보장한다.

### 2-2. 무차원수 스윕 · `Λ` 정의 · 문구 금지 (`C3-11`, `C3-12`, `C3R1-P302`)

- **금지 문구 (`C3-11`)**: **"DFT 앵커" 문구 전면 금지.** 실물 `W_ad` 연결은 실측 뒤.
- **참고선 표기 (`C3-11`)**: `Li₆PS₅Cl` 벽개 에너지 `0.37–0.47 J/m²` 는 `[미확인]` 참고선으로만 적으며, 본 스윕의 물리 단위 환산은 `[미확인]` 으로 둔다.
- **무차원 점착수 `W*` 스윕 (`≥ 2 자릿수 = 100×`)**:
  - 정의: `W* = W_ad / (σ_y · D_SE)` (모델 단위 `σ_y = 0.04`, `D_SE = 0.06`, `σ_y · D_SE = 2.4e-3`).
  - **주 스윕 6 점 (`3A1-Q2`, `MU50` 36c)**: `W* ∈ {0 (음성 대조), 1e-4, 3e-4, 1e-3, 3e-3, 1e-2}` (`100×` 범위 · 2 자릿수 충족).
    - 기준 `U_el` 산술 근거 [관찰 · Stage 3A-0 `A_C36_MU50_DT36`]: `RELEASE` 시작 탄성 에너지 `U_el = 2.498e-6`, 접촉 길이 `L_c^jn = 0.04920` → `Λ = W_ad · L_c / U_el = 47.26 · W*` → `W* ∈ [1e-4, 1e-2]` 는 **`Λ ∈ [0.0047, 0.473]` (분리 → 부분 부착 → 완전 부착 전이 구간 예상 [추정])** 을 포괄!
    - 만약 `W* = 1e-2` 에서도 전원 `SEPARATED` 이면 사전 등록된 1 회 상단 확장 `{3e-2, 1e-1}` (`Λ ≈ 1.42–4.73`) 만 허용 (`3A1-Q2`).
- **`Λ` 의 접촉 길이 `L_c` 인계 규칙 (`C3R1-P302` · `C3-12` · `GC-1(2b)`)**:
  - 주 정의 = **`L_c^jn`** (연속 충격량 2 차 모멘트). `L_c^jn` 의 `−12.10%` 격자 수축은 알려진 한계로 기록하고, 모든 팔에서 **`L_c^θ / L_c^jn`** 비와 두 정의 기반 **`Λ_jn` · `Λ_θ`** 구간을 병기 보고한다.
- **강도 둔감성 짝 (`C3-07`)**: 대표 전이점 `W* ∈ {1e-3, 3e-3}` 에서 기준 `σ_c / σ_y = 0.5` (`δ_c = 2 W_ad / σ_c`) 와 **`2×` 쌍 `σ_c / σ_y = 1.0` (`δ_c/2`, `W*=1e-3` 에서 `n_sub = 2` 자동 적용)** 를 비교해 결과 범주(`ATTACHED`/`SEPARATED`)와 잔류 `θ_react(ε)` 차(`≤ 2°`) 를 확인.
- **격자 · `dt` 수렴 점 검증**: 대표 전이점 `W* = 3e-3` 에서 `18/24/36c` 격자 3 점과 `24c dt / dt/2` 쌍으로 점착 포함 `h`/`dt` 독립성 확인 (`C3-07`, `dt_eff ≤ T_coh/20` 자동 충족).

### 2-3. 결과 범주 · 관문 · 점착 단위 시험 7 종 (`T_AD1..T_AD7` · `v2` 보강 `COAT3A1-P2-03`)

- **결과 범주 (`C3-14` · `COAT3A1-IMPL-P2-01` 반영)**: 모든 팔을 **`ATTACHED` / `SEPARATED` / `DOMAIN_EXIT`** 3 범주로 집계 (이탈을 결측으로 빼지 않음). `W_ad > 0` 에서는 압축 AM 충격량(`am_jn_sum == 0`)뿐만 아니라 활성 점착 입자(`active_coh_particles == 0`), 점착 에너지(`e_coh == 0`), 미파단 결합(`intact_bonded_particles == 0`)이 모두 0 일 때만 비접촉(`SEPARATED`)으로 판정해 순수 인장 부착의 `SEPARATED` 오분류를 차단한다.
- **`HOLD_FREE` 반응각 `θ_react(ε/2, ε, 2ε)` 정의 (`COAT3A1-IMPL-P1-03` 반영)**: `HOLD_FREE` 끝(`theta_react_hold_free_end_deg`) 및 꼬리 창 `last ceil(5 T_1 / dt_HF)` 중앙값(`theta_react_hold_free_tail_median_deg`)은 **압축 AM 반력 노드(`jn > 0`) ∪ 활성 인장 점착 경계 입자(`T_n > 0`, 가중치 `A_p T_n dt_ph`) 합집합 (`compressive_am_nodes_union_active_cohesive_particles`)** 을 지지 집합으로 산출하며, 압축 전용(`theta_react_hold_free_end_comp_only_deg`)과 `L_c^jn`/`L_c^θ` 를 영수증에 병기한다 (`W_ad = 0` 에서는 압축 전용과 항등).
- **Stage 3A-1 관문 (`evaluate_stage3a1_suite`)**:
  - `G1-NEG` (`W* = 0` 음성 대조): `HOLD_FREE` 꼬리 창 (`5 T_1`) 반력 0 (`SEPARATED` 또는 `DOMAIN_EXIT` · `theta_react_hold_free_end_deg["eps"] == 0`).
  - `G1-LEDGER` (`G-L` 확장): `E_kin + E_el + E_coh + D_pl + D_xfer + D_coh + D_c − W_b − E(0) − R_t = 0` 항등식 잔차 `≤ 1e-12`, `D_coh ≥ 0` (`d_coh_sign_ok == True`), 인위 에너지 생성 `Π ≤ 0.01 max W_b`, `min_j_bn ≥ 0`.
  - `G1-SIGMA` (`σ_c` 둔감): 동일 `W*` 에서 `σ_c` `2×` 변경 시(영수증 `sigma_c` 실측 일치 검증 포함) `ATTACHED`/`SEPARATED` 범주 일치 및 `|Δθ_react_hold_free_end_deg["eps"]| ≤ 2°`.
  - `G1-H` (`h` 독립성): `W* = 3e-3` 에서 `24c ↔ 36c` 범주 일치 및 `|Δθ_react_hold_free_end_deg["eps"]| ≤ 3°` · `δ_c` 의 `h` 독립 확인.
  - `G1-MONO` (`W*` 단조성): `W*` 증가에 따라 `theta_react_hold_free_end_deg` (`ε/2, ε, 2ε`) 비감소(오차 1° 이내 · 발사 전 문턱 잠금 유지), 범주 단조성(`ATTACHED` 이후 `SEPARATED`/`DOMAIN_EXIT` 역전 금지, `COAT3A1-IMPL2-P3-01`), 및 분리 → 부착 전이 관측. *(사전 리스크 고지 `COAT3A1-IMPL2-P2-03`: 12c 전주기에서 상단 `W* = 1e-2` 는 `K_coh ∝ 1/W_ad` 연화로 압축 격자 헤일로가 꺼지며 `comp_only` 가 하락할 수 있으므로, 36c 회수 뒤 `theta_react_hold_free_end_comp_only_deg` · `theta_gap_hold_free_end_deg` · `adhesion.cum_D_coh` 로 원인을 구분 판독하되 문턱 `1.0°` 는 사전에 완화하지 않는다.)*
- **구현 전 시험 먼저 (`T_AD1..T_AD7` · `COAT3A1-P1-02` · `P2-03` 반영)**:
  - `T_AD1`: `W_ad = 0` 무동작 (`legacy_node` 기존 `W_ad = 0` 600걸음 활성 접촉 상태 해시 비트 일치).
  - `T_AD2`: 단일 경계 입자 심플렉틱 오일러 동적 풀오프 정확 KE-일/사다리꼴 적분 `Σ T_n(d_k)·½(v_k + v_{k+1}) dt_eff == W_ad` (상대 오차 `≤ 1%` · `COAT3A1-R2-P2-01` 명시, 단순 좌끝점 적분 미사용) 및 `δ_p ≥ δ_c` 영구 파단 — **최악 끝단 `(W* = 1e-4, σ_c/σ_y ∈ {0.5, 1.0})` 에서 `dt_eff = dt_CFL / n_sub ≤ T_coh / 20` 단언 및 `n_sub = 1` 미분할 시 KE-일 오차 > 1% 실패 반례 확인 포함**.
  - `T_AD3`: 부분 손상 제하–재부하 사이클에서 `ΔD_p ≥ 0` · `D_coh ≥ 0` (에너지 생성 0).
  - `T_AD4`: **실제 접촉 활성 상태(`active_coh_particles > 0` 및 `E_coh > 0` 또는 `D_coh > 0` 필수 단언 — 무접촉 공극 거짓 통과 차단)** 의 단일 원판 `W_ad > 0` 에서 확장 장부 항등식 잔차 `≤ 1e-12` 및 `sum_pos_subproj == 0`.
  - `T_AD5`: 정수 4-이웃 결손 경계 집합 `∂Ω_0` (`N_∂Ω0 = 100/132/200` @ `18/24/36c`) 의 총 표면적 `Σ A_p == 2π R_SE` (기계 정밀도 일치 · 내부 입자 `A_p = 0`).
  - `T_AD6`: 날–SE 점착 0 확인 (날 후퇴 시 상향 인장 충격량 `j_bn < 0` 절대 발생 안 함).
  - **`T_AD7` (v2 신규)**: 미접촉 원거리 경계 입자(`contacted_p == False`, `0 < δ_p < δ_c`) 에 인력 `T_n == 0` 엄격 단언.

### 2-4. 3A-1 확정 팔 수 (`GS-1(1b)` `MU50` 한정) 및 비용 어림 [추정]

- `MU50` (`36c` 기준 `W*` 6 점, `W*=1e-4` `n_sub=3`, `W*=3e-4` `n_sub=2`) = 6 + `σ_c` 2× 쌍 2 (`W*=1e-3` `n_sub=2`, `W*=3e-3` `n_sub=1`) + 격자/dt 검증 3 (`18/24c`, `24c dt/2`) = **11 팔** (`MU00` 제외).
- 예상 벽시간 (`hit2` 6–10 동시 · `n_sub` 2–3× 반영) ≈ **1.5–2.5 h** [추정] · RAM `< 8 GB` (`hit2` 80 GB 한도 안 · 발사 전 DFT 알림 및 `free -g` 필수).

---

## Part 3. 1저자 결정 항목 — ✅ 1저자 12-09 *"권고대로"* 일괄 확정

| Q | 항목 | 확정 내용 (1저자 12-09 *"권고대로"*) |
|---|---|---|
| **COAT-PATH** | `COAT3A1-1209` HOLD 처분 | ✅ **경로 (A)**: `particle_am` 6팔 중단·격리 (`QUARANTINED_COAT3A1_P1_01`) · 폴백 **`GS-1(1b)`** (`legacy_node` · `MU50` 36c 한정) 확정 |
| **3A1-Q1** | 점착 형상 | ✅ **(가) 정칙화 이중선형 (`α_b = 0.2`)** + 정수 4-이웃 `∂Ω_0` 단일 `A_p` + `dt_eff = dt_CFL / n_sub ≤ T_coh / 20` |
| **3A1-Q2** | `W*` 스윕 격자점 | ✅ **(가) `{0, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2}`** (`100×`, 미전이 시 1 회 `{3e-2, 1e-1}` 확장) |
| **3A1-Q3** | 기준 점착 강도 `σ_c / σ_y` | ✅ **(가) `0.5` (둔감성 짝 `1.0`)** — 전 팔 `n_sub = ceil(20 * dt_CFL / T_coh)` 로 `dt_eff ≤ T_coh / 20` 충족 |
| **3A1-Q4** | 파단 입자 재접촉 시 재치유 | ✅ **(가) 재치유 없음 (`D_p` 비가역 영구)** |
| **3A1-Q5** | 다음 순서 | ✅ `COAT3A1-R2-1209` 좁은 재확인 → `T_AD1..T_AD7` 시험 먼저 구현 → 1저자 `hit2` 발사 GO (DFT 사전 알림 포함) |
