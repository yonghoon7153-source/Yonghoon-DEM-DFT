[AGY 독립 리뷰] COAT3A1-IMPL-1209 — HOLD
요청: docs/reviews/agy_coat3a1_impl_request_20261209.md
독립성 한정: 실무 = agy 실무 창 (agy/handoff-1209 · AGY_HANDOFF-1209_practice_04.zip) · 반박 = agy 반박 창 (같은 앱 · 다른 창 · Antigravity 표지 · Codex verified 아님 · 원장 표지 agy)

---

## 0. 결론 및 범위

- **최종 판정**: **`HOLD`** (**새 `P1 = 3`, `P2 = 3`, `P3 = 2`** · 추론 강도 `xhigh` · `hit2` 생산 런 **0 건** · 원격 접속 **0 건**).
- **범위 분리 (중요)**:
  - **부분 A — 점착 물리 커널 (`C3-07`: `compute_boundary_set_and_area`, `compute_cohesive_timestep`, `eval_bilinear_cohesive_step`, `run_1dof_cohesive_pulloff`, `run_single_disk_steps` 점착 적분·확장 장부) + `COAT3A1-R2-P2-01` / `R2-P3-01..02` 처분**: **건전 (`물리 커널 P1 = 0`)** `[직접 재현 · 원자료 대조]`.
    - `W_ad = 0.0` 활성 접촉 `12c MU50` 600걸음이 상류 바탕 핀 `afd05b631` 과 상태 해시·`I_pinch`·`cum_w_b`·`max_Pi` 전 항목 **비트 완전 일치** (`T_AD1`).
    - 1-DOF 심플렉틱 오일러 정확 KE-일/사다리꼴 적분 8개 `36c` 케이스 모두 `|rel_err| <= 0.42% <= 1%`, `D_coh == A_p W_ad` 기계 정밀도(`<= 2.82e-16`), `n_sub = 1` 최악 반례(`+2.77%`, `+10.33%`) 모두 재현 (`T_AD2`).
    - `12c` 전주기(`PINCH → DWELL → RELEASE → HOLD_FREE`, 7개 `W*` / `σ_c` 케이스, `7,000–28,000` 걸음) 독립 탐침에서 확장 장부 항등식 잔차 `<= 1.97e-16`, `max_Pi / max_w_b = 0.000%`, `sum_pos_subproj = 0.0`, `min_j_bn = 0.0`, `SEPARATED → ATTACHED` 전이 및 완전 파단 시 `D_coh == 12 A_p W_ad` (`8.48e-09` vs `8.4823e-09`) 확인.
  - **부분 B — 11팔 `hit2` 실행 블록/발사 준비 (`_run_one_worker` 및 `run_single_disk_steps` 영수증 스키마)**: **`HOLD` (`P1 = 3`)** `[직접 재현]`.
    1. **`COAT3A1-IMPL-P1-01`**: `w_ad == 0.0` 에서 `run_single_disk_steps` L2122 가 raw `float('inf')` 를 `adhesion.T_coh_over_dt_eff` 에 저장 → `_run_one_worker` L2819 `json.dumps(..., allow_nan=False)` 가 `ValueError` 로 **100% 크래시** (Stage 3A-1 음성 대조 팔 `S3A1_C36_MU50_W0_SC05` 및 기존 Stage 3A-0 `--run-all` 단일 원판 36팔 전원 회귀 파손).
    2. **`COAT3A1-IMPL-P1-02`**: `_run_one_worker` L2802–2812 가 `run_single_disk_steps` 호출 시 `sigma_c` 인자를 누락 → `SIGMA_C_PAIR` 2팔(`S3A1_C36_MU50_W1e3_SC10`, `W3e3_SC10`)이 `sigma_c = 0.04 (1.0 σ_y)` 대신 기본값 `0.02 (0.5 σ_y)` 로 사일런트 실행되고 `W1e3_SC10` 은 `n_sub = 2` 대신 `1` 로 실행되어 `SC05` 를 중복 복사 → **`G1-SIGMA` 거짓 통과(`|Δθ_react| = 0°`) 위조 위험**.
    3. **`COAT3A1-IMPL-P1-03`**: `run_single_disk_steps` L2032–2045 · L2182–2185 가 `HOLD_FREE` 끝 `θ_react(ε)` (`ε/2, ε, 2ε`) 를 계산·저장하지 않음 (영수증에는 `DWELL` 끝 `theta_react_dwell_end_deg` 만 존재) → 사전등록 관문 **`G1-SIGMA`, `G1-H`, `G1-MONO` 를 영수증에서 평가 불가능**.
- **HOLD 해제 조건 (좁은 재확인 1회로 닫힘 가능)**:
  - 위 `P1-01..03` 3건(약 15–40줄 외과적 수정) + 해당 3건 회귀 단위 시험 추가(`_run_one_worker` `w_ad=0` JSON 라운드트립, `SC10` `sigma_c`/`n_sub` 전달, `HOLD_FREE` 끝 `θ_react(ε/2, ε, 2ε)` 영수증 기록 — 인장 점착 활성 입자 포함 정의 명시) 완료 시 코드 승인 및 `hit2` 11팔 실행 블록 작성 진입 가능. (`P2-01`, `P2-02` 도 함께 닫으면 11팔 자동 판정기 `G1-LEDGER` / `ATTACHED` 오분류 위험까지 차단 가능.)

---

## 1. 리뷰 핀 · 대상 파일 해시 · 시험 먼저 이력

- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` 의 `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` + `AGY_HANDOFF-1209_practice_04.zip` (`1,629,978 B`, sha256 60ba2c250b0c919a2997b5931e556de81d761a8b41197044f3b905c9a38276da, `SHA256SUMS.txt` 118/118, `PATCH_IDS.txt` 전·후 `stable patch-id` 35/35, `files/` 81/81 바이트 완전 일치) → 리뷰 핀 `b608b7df16127075f5aecdb6e16e5bdd2dc10cf1` (`agy/review-coat3a1_impl-1209`) `[원자료 대조]`.
- **대상 파일 고정 해시 및 위생 확인 (`CR=0, bt64=0, 사적경로=0`)** `[직접 재현]`:
  - `scripts/coating_mpm_stage3a.py` (`131,696 B`): sha256 499d701443a429587ae5838135eb608ea52eb5224e5785f5037ca449029a77c5 (요청서 일치)
  - `scripts/test_coating_stage3a1_adhesion.py` (`12,835 B`): sha256 2f7314b208b873f0bd646a2b33717e6f26ecba998a5b0b6ce55790afd37e80e2 (요청서 일치)
  - `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` (`19,706 B`): sha256 4f5a071bbb6633ae701549058ba15ea2aa1cbda36b064a600832f5e751ce4979 (요청서 일치)
  - `docs/reviews/agy_coat3a1_impl_request_20261209.md` (`3,547 B`): sha256 d1b8e34436f1675db094f3a13dc7be72b6d7bb8c76122a1a8f8e1e0d258759ed
- **시험 먼저(tests-first) 이력 독립 검증** `[직접 재현]`:
  - 구현 직전 커밋(`test_coating_stage3a1_adhesion.py` 단독 추가 커밋)을 클린 희소 복제에서 실행 → **`Ran 8 tests` · `FAILED (failures=1, errors=7)`** (요청서 보고 *"구현 전 1 실패 + 7 오류"* 일치).
  - 리뷰 핀 HEAD 에서 3개 시험 모음 `-W default` (6개 스레드 환경변수 `= 1`) 실행 → `test_coating_stage3a1_adhesion.py` **`8/8 OK`**, `test_coating_stage3a0_amendment_and_contact.py` **`11/11 OK`**, `test_coating_mpm_stage3a.py` **`18/18 OK`** (전원 경고 **0**).

---

## 2. 독립 숫자 교차검증 표

| 칸 (항목) | 실무 보고 / 명세 값 | 독립 재현 값 | 차이 | 허용폭 | 판정 | 근거 표지 |
|---|---:|---:|---:|---:|---|---|
| `T_AD1` `12c MU50` 600걸음 (`W_ad=0`) vs `afd05b631` `final_state_sha256` | 비트 완전 일치 | `d7861746…716f57` (`exact_match=True`, `I_pinch=0.127909356097`) | 0 bit | 0 bit | **일치** | 직접 재현 |
| `T_AD5` `N_∂Ω0` (`18 / 24 / 36c`) | `100 / 132 / 200` | `100 / 132 / 200` (`n_pts = 1020 / 1804 / 4060`) | 0 | 0 | **일치** | 직접 재현 |
| `T_AD5` `|Σ A_p − 2π R_SE| / (2π R_SE)` (`18/24/36c`) | `< 1e-14` | `0.00e+00 / 0.00e+00 / 0.00e+00` | 0 | `< 1e-14` | **일치** | 직접 재현 |
| `T_AD2` `36c W*=1e-4, sc=0.5` (`n_sub`, `T/dt`, `ke_eff`, `ke_n1`) | `3`, `26.50`, `+0.12%`, `+2.77%` | `3`, `26.50`, `+0.12%`, `+2.77%` (`dcoh_rel=0.00e+00`) | 0.00%p | `≤ 1%` (`n1 > 1%`) | **일치** | 직접 재현 |
| `T_AD2` `36c W*=3e-4, sc=0.5` (`n_sub`, `T/dt`, `ke_eff`) | `2`, `30.60`, `+0.03%` | `2`, `30.60`, `+0.03%` (`ke_n1=+0.92%`, `dcoh_rel=0.00e+00`) | 0.00%p | `≤ 1%` | **일치** | 직접 재현 |
| `T_AD2` `36c W*=1e-3, sc=0.5` (`n_sub`, `T/dt`, `ke_eff`) | `1`, `27.94`, `≤ 1%` | `1`, `27.94`, `+0.10%` (`dcoh_rel=0.00e+00`) | 0.00 | `≤ 1%` | **일치** | 직접 재현 |
| `T_AD2` `36c W*=3e-3, sc=0.5` (`n_sub`, `T/dt`, `ke_eff`) | `1`, `48.39`, `≤ 1%` | `1`, `48.39`, `+0.03%` (`dcoh_rel=1.18e-16`) | 0.00 | `≤ 1%` | **일치** | 직접 재현 |
| `T_AD2` `36c W*=1e-2, sc=0.5` (`n_sub`, `T/dt`, `ke_eff`) | `1`, `88.34`, `≤ 1%` | `1`, `88.34`, `+0.00%` (`dcoh_rel=2.82e-16`) | 0.00 | `≤ 1%` | **일치** | 직접 재현 |
| `T_AD2` `36c W*=1e-3, sc=1.0` (`n_sub`, `T/dt`, `ke_eff`) | `2`, `27.94`, `+0.19%` | `2`, `27.94`, `+0.19%` (`ke_n1=+1.07%`, `dcoh_rel=1.76e-16`) | 0.00%p | `≤ 1%` | **일치** | 직접 재현 |
| `T_AD2` `36c W*=3e-3, sc=1.0` (`n_sub`, `T/dt`, `ke_eff`) | `1`, `24.19`, `≤ 1%` | `1`, `24.19`, `+0.32%` (`dcoh_rel=1.18e-16`) | 0.00 | `≤ 1%` | **일치** | 직접 재현 |
| `T_AD2` `36c W*=1e-4, sc=1.0` (`n_sub`, `T/dt`, `ke_eff`, `ke_n1`) | `5`, `22.09`, `+0.42%`, `+10.33%` | `5`, `22.09`, `+0.42%`, `+10.33%` (`dcoh_rel=2.21e-16`) | 0.00%p | `≤ 1%` (`n1 > 1%`) | **일치** | 직접 재현 |
| `T_AD3` 부분손상 제하–재부하 `|D_coh − A_p W_ad|/(A_p W_ad)` | 기계 정밀도 (`< 1e-14`) | `1.72e-16` (`final_D=1.0`, `post_Tn=0.0`) | 0 | `< 1e-14` | **일치** | 직접 재현 |
| `T_AD7` 미접촉 경계 입자 `max|T_n|`, `E_coh`, `D_coh` | `0.0 / 0.0 / 0.0` | `0.0 / 0.0 / 0.0` | 0 | `0.0` | **일치** | 직접 재현 |
| `12c` 전주기 7팔(`W*=0..1e-2`, `sc=0.5/1.0`) `id_res`, `Pi/Wb`, `min_j_bn` | `≤ 1e-12`, `≤ 1%`, `≥ 0` | `1.06e-16..1.97e-16`, `0.000%`, `0.0` (`SEPARATED → ATTACHED`) | — | `≤ 1e-12` / `≤ 1%` / `≥ 0` | **일치** | 직접 재현 |
| `12c` 전주기 `W*=1e-4` 완전파단(12/12) `cum_D_coh` vs `12 A_p W_ad` | `8.4823e-09` (해석값) | `8.48e-09` (`N_b=64, A_p=2.945243e-03`) | `< 1e-14` rel | `< 1e-12` | **일치** | 직접 재현 |
| `--check-stage3a1` 11팔 `min(T_coh / dt_eff)` | `≥ 20.0` | `24.193` (`W3e3_SC10`), 전 11팔 `legacy_node`, `mu=0.5` | — | `≥ 20.0` | **일치** | 직접 재현 |
| **`_run_one_worker` `w_ad=0.0` JSON 영수증 (`P1-01`)** | 정상 JSON 저장 | **`ValueError: Out of range float values are not JSON compliant: inf`** | **크래시** | 0 예외 | **불일치 (P1)** | 직접 재현 |
| **`_run_one_worker` `W1e3_SC10` 실행 `sigma_c`, `n_sub` (`P1-02`)** | `0.04 (1.0 σ_y)`, `36c n_sub=2` (`12c: 3`) | **`0.02 (0.5 σ_y)`, `36c n_sub=1` (`12c: 2`)** | **`−50%` σ_c, `−1` n_sub** | 0 | **불일치 (P1)** | 직접 재현 |
| **`run_single_disk_steps` 영수증 `HOLD_FREE` 끝 `θ_react(ε)` (`P1-03`)** | `ε/2, ε, 2ε` 3값 기록 (관문 `G1-SIGMA/H/MONO`) | **키 부재 (`theta_react_dwell_end_deg` 만 존재)** | **누락** | 필수 필드 | **불일치 (P1)** | 직접 재현 |

---

## 3. 새 `P1` · `P2` · `P3` 목록

### 3-1. 새 `P1` (3건 — `hit2` 11팔 실행·판정 **HOLD** 사유)

#### `COAT3A1-IMPL-P1-01` (`w_ad == 0.0` 런 영수증 `float('inf')` JSON 직렬화 100% 크래시) `[직접 재현]`
- **위치**: `scripts/coating_mpm_stage3a.py` L2122 (`"T_coh_over_dt_eff": float(ts_coh["T_coh_over_dt_eff"])`) 및 L2819 (`json.dumps(res, ..., allow_nan=False)`).
- **반례**: `w_ad == 0.0` 일 때 `compute_cohesive_timestep` 이 `T_coh = math.inf`, `T_coh_over_dt_eff = math.inf` 를 반환한다. 바로 윗줄 L2121 (`T_coh`) 과 `--check-stage3a1` L2948 은 `None if not math.isfinite(...)` 로 방어했으나, **L2122 만 방어를 누락**해 raw `float('inf')` 를 `res["adhesion"]["T_coh_over_dt_eff"]` 에 기록한다. 결과적으로 `_run_one_worker` 가 `allow_nan=False` 로 영수증을 쓰는 순간 **모든 `w_ad == 0.0` 런이 예외로 중단**된다 — Stage 3A-1 음성 대조 팔 `S3A1_C36_MU50_W0_SC05` 뿐만 아니라 기존 Stage 3A-0 `--run-all` 의 단일 원판 36팔까지 전원 회귀 파손된다.
- **재현 명령**: `python docs/reviews/agy_coat3a1_impl_evidence_20261209/verify_coat3a1_impl.py` (`P1_01_WAD0_INF_CRASH`) 및 `full_cycle_12c_probe_summary.txt` §3 (`_run_one_worker` 직접 호출).
- **기대값 vs 실제값**:
  - 기대값: `res["adhesion"]["T_coh_over_dt_eff"] is None`, `json.dumps(res, allow_nan=False)` 및 `_run_one_worker` 정상 `arm_receipt.json` 기록.
  - 실제값: `res["adhesion"]["T_coh_over_dt_eff"] == inf`, `_run_one_worker` 실행 시 `ValueError: Out of range float values are not JSON compliant: inf`.
- **해소 조건**: L2122 에 `None if not math.isfinite(float(ts_coh["T_coh_over_dt_eff"])) else float(ts_coh["T_coh_over_dt_eff"])` 적용 + `_run_one_worker` `w_ad=0.0` 영수증 라운드트립 단위 시험 추가.

#### `COAT3A1-IMPL-P1-02` (`_run_one_worker` 가 `sigma_c` 를 미전달 → `SIGMA_C_PAIR` 2팔 사일런트 위조) `[직접 재현]`
- **위치**: `scripts/coating_mpm_stage3a.py` L2802–2812 (`_run_one_worker` 의 `run_single_disk_steps(...)` 호출부).
- **반례**: `build_stage3a1_specs()` 는 `S3A1_C36_MU50_W1e3_SC10` (`sigma_c = 0.04`, `n_sub = 2`) 과 `S3A1_C36_MU50_W3e3_SC10` (`sigma_c = 0.04`, `n_sub = 1`) 을 올바르게 생성하지만, `_run_one_worker` L2802–2812 가 `w_ad=float(spec.get("w_ad", 0.0))` 만 넘기고 **`sigma_c` 를 아예 전달하지 않는다**. 따라서 `run_single_disk_steps` 가 기본값 `SIGMA_C_DEFAULT = 0.02 (= 0.5 σ_y)` 로 덮어쓰며, `W1e3_SC10` 의 `n_sub` 도 `2` 가 아닌 `1` 로 실행된다. 즉 `hit2` 에서 11팔을 돌리면 `SC10` 두 팔이 `SC05` 두 팔과 **비트 동일하게 중복 실행**되어, 강도 둔감성 관문 **`G1-SIGMA` (`|Δθ_react| ≤ 2°`) 가 물리 검증 없이 자동으로 `0.00°` 거짓 통과**된다.
- **재현 명령**: `python docs/reviews/agy_coat3a1_impl_evidence_20261209/verify_coat3a1_impl.py` (`P1_02_WORKER_DROPS_SIGMA_C`) 및 `full_cycle_12c_probe_summary.txt` §3 (`_run_one_worker` 실 영수증 대조).
- **기대값 vs 실제값**:
  - 기대값: `S3A1_C36_MU50_W1e3_SC10` 전달 `sigma_c = 0.04` (`sigma_c_over_sigma_y = 1.0`), `36c n_sub = 2` (`12c n_sub = 3`).
  - 실제값: `_run_one_worker` 소스 내 `sigma_c=` 0건, 실제 저장 영수증 `sigma_c = 0.02` (`sigma_c_over_sigma_y = 0.5`), `36c n_sub = 1` (`12c n_sub = 2`).
- **해소 조건**: `_run_one_worker` L2808 직후 `sigma_c=float(spec.get("sigma_c", SIGMA_C_DEFAULT))` 추가 + `spec` 의 `sigma_c`/`n_sub`/`dt_eff` 와 영수증 일치 단언(fail-closed) 및 단위 시험 추가.

#### `COAT3A1-IMPL-P1-03` (`HOLD_FREE` 끝 `θ_react(ε/2, ε, 2ε)` 미계산·미기록 → `G1-SIGMA`/`G1-H`/`G1-MONO` 평가 불가) `[직접 재현 · 원자료 대조]`
- **위치**: `scripts/coating_mpm_stage3a.py` L1809, L2032–2045, L2182–2188; 사전등록 v2 `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` §2-3 L94–96.
- **반례**: 사전등록 v2 §2-3 은 Stage 3A-1 핵심 판정 관문 3종을 **`HOLD_FREE` 끝 `θ_react(ε)`** 로 정의한다: `G1-SIGMA` (`|Δθ_react(ε)| ≤ 2°`), `G1-H` (`|Δθ_react(ε)| ≤ 3°`), `G1-MONO` (`W*` 증가 시 `HOLD_FREE` 끝 `θ_react(ε)` (`ε/2, ε, 2ε`) 비감소). 그러나 `run_single_disk_steps` 는 L1809 에서 `HOLD_FREE` 매 걸음 `jn1`/`jn2` 를 계산하고도 **즉시 폐기**하며, L2036–2044 의 `hold_free_theta_gap_deg` (단일 `ε` 기하 간극각) 조차 L2130–2188 영수증 `res` 에 저장하지 않는다. 결과적으로 영수증에 남는 각도는 `DWELL` 끝(날이 누르고 있는 시점)의 `theta_react_dwell_end_deg` · `theta_gap_dwell_end_deg` 뿐이며, `hit2` 11팔을 완주해도 **3개 관문(`G1-SIGMA`, `G1-H`, `G1-MONO`)을 영수증에서 산출할 수 없다**.
- **재현 명령**: `python docs/reviews/agy_coat3a1_impl_evidence_20261209/verify_coat3a1_impl.py` (`P1_03_MISSING_HOLD_FREE_THETA_REACT`).
- **기대값 vs 실제값**:
  - 기대값: `HOLD_FREE` 끝(또는 꼬리 창)에서 `θ_react` (및 `ε/2, ε, 2ε` 민감도 `θ_gap` · `θ_react`) 와 `L_c^jn`, `L_c^θ` 가 영수증에 저장.
  - 실제값: 영수증 내 `theta`/`hold_free` 관련 키 = `['L_c_theta', 'theta_gap_dwell_end_deg', 'theta_react_dwell_end_deg']` (`has_hold_free_theta_react = False`).
- **해소 조건**: `HOLD_FREE` 끝(또는 사전등록 꼬리 창 `5 T_1` 합의)의 `θ_react` 및 `ε/2, ε, 2ε` 민감도 값을 영수증에 명시 기록 — 특히 `W_ad > 0` 인장 부착 상태에서는 압축 반력 노드(`jn > 0`)뿐 아니라 **인장 점착 활성 경계 입자(`T_n > 0`)를 포함**할지 여부를 사전등록 v2/코드에 명시 고정 (`P2-01` 연계).

---

### 3-2. 새 `P2` (3건 — 알려진 한계 / 발사 전 보강 권고)

#### `COAT3A1-IMPL-P2-01` (`classify_separation_from_history` 가 압축 충격량 `am_jn_sum == 0` 만 검사 → 순수 인장 부착을 `SEPARATED` 오분류 가능) `[직접 재현]`
- **위치**: `scripts/coating_mpm_stage3a.py` L868–882 (`classify_separation_from_history`) 및 L2021–2029 (`post_dwell_history`).
- **반례**: L874 는 `post_dwell_steps` 끝에서 `am_jn_sum == 0.0` (압축 AM 노드 충격량만 합산) 인 꼬리 구간이 1걸음이라도 존재하면 무조건 `SEPARATED` 로 분류한다. `W_ad > 0` 에서는 원판이 탄성 반동으로 미세하게 들려 압축 접촉이 잠깐 끊겨도 **활성 점착 입자(`active_coh_particles > 0`, `E_coh > 0`)가 원판을 붙잡고 있는 순수 인장 부착 상태**가 물리적으로 발생하며, 마지막 걸음이 그 위상에 걸리면 `ATTACHED` 원판이 `SEPARATED` 로 오분류된다. (본 리뷰 `12c` 7팔에서는 마침 마지막 걸음에 압축 접촉이 남아 `W* >= 3e-4` 가 `ATTACHED` 로 분류됐으나, `36c` 및 전이 구간에서 위상 의존 오분류 위험이 열려 있다.)
- **재현 명령**: `verify_coat3a1_impl.py` (`P2_01_PURE_TENSION_SEPARATED_FALSE_POS`: 마지막 1걸음 `am_jn_sum = 0.0` 합성 이력 → `outcome = SEPARATED`, `sep_step = 3`).
- **권고 조치**: `post_dwell_history` 에 `active_coh_particles` (및 `E_coh`) 를 추가하고, `W_ad > 0` 에서는 `am_jn_sum == 0.0 and active_coh_particles == 0` 을 비접촉 조건으로 사용 (꼬리 창 `5 T_1` 연속 무접촉 확인과 정합).

#### `COAT3A1-IMPL-P2-02` (`evaluate_gate_gl` 가 `G1-LEDGER` 점착 조건 미검사 · `W_ad > 0` 영수증 메타데이터 Stage 3A-0 고정 · `--run-stage3a1` 미구현) `[직접 재현 · 원자료 대조]`
- **위치**: `scripts/coating_mpm_stage3a.py` L976–995 (`evaluate_gate_gl`), L2130–2133 (`res["registration"]`/`res["study_scope"]`), L2869–3040 (`main`).
- **반례**: `evaluate_gate_gl` 는 `d_coh_sign_ok = False`, `cum_D_coh = -1.0`, `max_identity_rel_residual = 0.5` 인 명백한 `G1-LEDGER` 위반 장부에도 **`pass = True`** 를 반환한다 (`verify_coat3a1_impl.py` `P2_02_GL_AND_SCOPE` 직접 재현). 또한 `w_ad > 0` 런 영수증이 여전히 `registration = "coating_stage3a0_r3_20261207"`, `study_scope = "STAGE3A0_SINGLE_DISK_WAD0_BASELINE"` 을 찍으며, `--run-stage3a1` / `evaluate_stage3a1_suite` CLI 경로는 아직 구현되지 않았다.
- **권고 조치**: `evaluate_gate_gl` 에 `d_coh_sign_ok` 및 `max_identity_rel_residual <= 1e-12` 검사 추가(또는 `evaluate_stage3a1_suite` 신설 시 `G1-LEDGER` 엄격 적용), `w_ad > 0` 또는 Stage 3A-1 실행 시 `STAGE3A1_REGISTRATION` / `STAGE3A1_STUDY_SCOPE` 표지 사용.

#### `COAT3A1-IMPL-P2-03` (`test_T_AD1` 순환 대조 · `test_T_AD4`/`T_AD6` 중반 `PINCH` 절단 — 전주기 `RELEASE`/`HOLD_FREE` 미시험) `[원자료 대조]`
- **위치**: `scripts/test_coating_stage3a1_adhesion.py` L31–60 (`test_T_AD1`), L134–163 (`test_T_AD4`), L177–192 (`test_T_AD6`).
- **내용**:
  - `test_T_AD1` 은 HEAD 의 `w_ad=0` 와 HEAD 의 `w_ad=0, sigma_c=0.5*SIGMA_Y` 만 비교하므로 상류 `afd05b631` 회귀를 스스로 잡지 못한다 (본 리뷰 `verify_coat3a1_impl.py` 가 실제 `afd05b631` 체크아웃 대비 비트 일치를 독립 확인해 `d7861746…716f57` 로 검증 완료).
  - `test_T_AD4` (900걸음) 와 `test_T_AD6` (600걸음) 은 `12c Arm A` 의 `PINCH` 구간(날 하강 중)만 실행하고 `DWELL → RELEASE(날 후퇴) → HOLD_FREE` 에 도달하지 않는다 — 특히 `T_AD6` 의 설명 *"날 후퇴 시 상향 인장 충격량 `j_bn < 0` 절대 발생 안 함"* 은 600걸음만으로는 미검증 상태다 (본 리뷰 독립 `12c` 전주기 7팔 `7,000–28,000` 걸음 탐침에서는 전 구간 `min_j_bn == 0.0` 으로 실제 확인).
- **권고 조치**: `test_T_AD1` 에 `afd05b631` 기준 해시(sha256 d786174641f064e41834d12bc2b2d3920d3fd570bc2404d079bc38b7bc716f57) 고정 단언 추가, `test_T_AD4`/`T_AD6` 또는 별도 테스트에 `12c` 짧은 `RELEASE` 포함 전주기(`W*=3e-3`) 검증 추가.

---

### 3-3. 새 `P3` (2건 — 방어 코딩·문서 정합)

#### `COAT3A1-IMPL-P3-01` (`eval_bilinear_cohesive_step` 의 `sigma_c <= 0` / `w_ad < 0` 입력 검증 부재) `[직접 재현]`
- **위치**: `scripts/coating_mpm_stage3a.py` L1616–1647 (`eval_bilinear_cohesive_step`).
- **내용**: `w_ad > 0, sigma_c = 0.0` 입력 시 명시적 `ValueError` 대신 `ZeroDivisionError` 발생 (`verify_coat3a1_impl.py` `P3_01_SIGMA_C_ZERO`). `run_1dof_cohesive_pulloff` 는 매 걸음 `eval_bilinear_cohesive_step` 을 2회 호출하나 수학적 보존(`D_coh == A_p W_ad`, 오차 `≤ 2.82e-16`)에는 영향 없음.

#### `COAT3A1-IMPL-P3-02` (사전등록 v2 L10/L18 구 문구·구 해시 잔존 및 `CODE_FILES_TO_HASH` 누락) `[원자료 대조 · 직접 재현]`
- **위치**: `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` L10 (*"`W_ad > 0` 점착 코드 미구현"*), L18 (구 `coating_mpm_stage3a.py` sha256 22f63743cb78ed93f8ca25635385f3a78b1cab02f64610dafc5294bd1316eb88), `scripts/coating_mpm_stage3a.py` `CODE_FILES_TO_HASH` (L63–71).
- **내용**: 구현 반영 뒤 v2 문서 L10·L18 이 갱신되지 않았고, `collect_provenance` 의 `CODE_FILES_TO_HASH` 가 `test_coating_stage3a1_adhesion.py`, `test_coating_stage3a0_amendment_and_contact.py`, `coating_stage3a1_prereg_draft_20261209.md` 를 해시 목록에 포함하지 않아 영수증 출처 기록이 불완전하다.

---

## 4. 요청서 질문 (`Q1–Q6`) 개별 답변

1. **Q1 (`COAT3A1-R2-P2-01` · `R2-P3-01..02` 닫힘)**: **닫힘 확인** `[직접 재현 · 원자료 대조]`.
   - 초안 v2 L70–71 의 4숫자(`+0.12% · +0.03% · +0.19% · +0.42%`)가 실제 `dt_eff` 심플렉틱 오일러 정확 KE-일/사다리꼴 값과 0.00%p 일치하며, L69·L99 에 `Σ T_n(d_k)·½(v_k + v_{k+1}) dt_eff` 식이 명시됨 (`COAT3A1-R2-P2-01` 닫힘).
   - `legacy_node` 의 `contacted_p` 가 L1861·L1886 에서 `coh_bmask & (delta_c <= 0.0)` 단일 조건으로 고정됨 (`COAT3A1-R2-P3-01` 닫힘).
   - 전역 `dt_eff = dt_CFL / n_sub`, `--check-contact-cal` 의 `particle_am_status = "QUARANTINED_COAT3A1_P1_01"`, `evaluate_contact_cal_6arms({})` 의 `CONTACT_CAL_HOLD` (`missing_arms = 6`) 반환 모두 직접 재현 (`COAT3A1-R2-P3-02` 닫힘).
2. **Q2 (`T_AD1` 비회귀 및 `T_AD5` 경계 집합)**: **물리 비회귀·경계 집합 확인** (단 `test_T_AD1` 자체의 순환 비교는 `P2-03` 기록) `[직접 재현]`.
   - 상류 `afd05b631` 클린 희소 체크아웃 대비 `12c MU50` 600걸음 (`W_ad = 0.0`) 실행 결과 `final_state_sha256` (`d7861746…716f57`), `I_pinch` (`0.127909356097`), `cum_w_b` (`5.407989131890e-06`), `max_Pi` (`0.0`) **비트 완전 일치**.
   - `compute_boundary_set_and_area(18/24/36)` → `N_∂Ω0 = 100 / 132 / 200`, `|Σ A_p − 2π R_SE| / (2π R_SE) = 0.00e+00 < 1e-14`, 내부 입자 `A_p == 0.0`.
3. **Q3 (`T_AD2` · `T_AD3` · `T_AD7` 점착 법칙 건전성)**: **건전 확인** (`P3-01` 입력 검증 부재만 경미) `[직접 재현]`.
   - `run_1dof_cohesive_pulloff` `36c` 8개 케이스 전수에서 `dt_eff` 시 `|rel_err_ke_work| = 0.00%..+0.42% <= 1%`, `D_coh_per_area == W_ad` (`<= 2.82e-16`), `n_sub = 1` 최악 반례 `W*=1e-4` 에서 `+2.77%` (`sc=0.5`) · `+10.33%` (`sc=1.0`) 실패 재현.
   - `eval_bilinear_cohesive_step` 부분 손상 제하–재부하에서 `ΔD_p >= 0`, `ΔD_coh >= 0`, 파단 뒤 재치유 `0` (`D=1.0, T_n=0.0`), 누적 `D_coh == A_p W_ad` (상대오차 `1.72e-16`).
   - 미접촉 경계 입자(`contacted_p == False`, `0 < δ_p < δ_c`) 에서 `T_n == 0.0, E_coh == 0.0, D_coh == 0.0` 엄격 성립.
4. **Q4 (`T_AD4` · `T_AD6` 활성 접촉 MPM 확장 장부 및 날 점착 0)**: **건전 확인** (단 테스트 단축은 `P2-03` 기록) `[직접 재현]`.
   - `test_T_AD4` (900걸음) 뿐 아니라 독립 `12c` 전주기(`PINCH → DWELL → RELEASE → HOLD_FREE`, `W* ∈ {0, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2}`, `sc ∈ {0.5, 1.0}`, `7,000–28,000` 걸음) 7팔 및 `18c` 1200걸음에서 `active_coh_particles_max = 2..8 > 0`, `max_E_coh + cum_D_coh > 0`, `max_identity_rel_residual = 1.05e-16..1.97e-16 <= 1e-12`, `sum_pos_st1 = sum_pos_blade = sum_pos_st2 = 0.0`, `max_Pi / max_w_b = 0.000%`, `d_coh_sign_ok = True`, `min_j_bn = 0.0` (날 후퇴 포함 상향 인장 0) 직접 확인.
5. **Q5 (`build_stage3a1_specs` · `--check-stage3a1` 및 잠재 결함 탐색)**: **`build_stage3a1_specs` / `--check-stage3a1` 스펙은 충족하나, 실행기·영수증 층에서 치명적 결함 3건(`P1-01..03`) 및 분류·관문 결함 2건(`P2-01..02`) 발견** `[직접 재현]`.
   - 11팔 스펙 전부 `contact_mode = "legacy_node"`, `mu = 0.5`, `min(T_coh / dt_eff) = 24.193 >= 20.0` 충족.
   - 그러나 `_run_one_worker` 와 `run_single_disk_steps` 연결부에서 `P1-01` (`w_ad=0` `inf` JSON 크래시), `P1-02` (`sigma_c` 미전달 사일런트 덮어쓰기), `P1-03` (`HOLD_FREE` 끝 `θ_react` 미기록) 가 직접 재현됨.
6. **Q6 (최종 판정)**: **`HOLD`** `[직접 재현]`.
   - 점착 물리 커널 자체(`C3-07`)는 수치·물리·장부 보존 면에서 건전하나, 위 3건 `P1` 은 11팔 `hit2` 실행 시 **음성 대조 팔 크래시 + `G1-SIGMA` 거짓 통과 위조 + `G1-SIGMA/H/MONO` 평가 불능** 으로 보고 숫자와 판정을 직접 바꾸므로, 3건 패치 및 좁은 재확인 통과 전에는 11팔 실행 블록 작성·발사 진입을 **HOLD** 한다.

---

## 5. 앞 회차 닫힌 항목 · 닫지 않은 것

- **닫힌 항목 (앞 회차 `COAT3A1-R2-1209`)**:
  - `COAT3A1-R2-P2-01` (초안 v2 L70–71 1-DOF 오차 4숫자 정정 및 `T_AD2` 정확 KE-일 식 명시): **닫힘** `[직접 재현 · 원자료 대조]`.
  - `COAT3A1-R2-P3-01` (`legacy_node` `contacted_p` 단일 조건 `δ_p ≤ 0` 고정): **닫힘** `[직접 재현 · 원자료 대조]`.
  - `COAT3A1-R2-P3-02` (전역 `dt_eff` 고정, `--check-contact-cal` 격리 표지, `evaluate_contact_cal_6arms` 키 누락 `CONTACT_CAL_HOLD`): **닫힘** `[직접 재현]`.
- **유지 확인 (앞 회차 `COAT3A1-1209`)**:
  - `COAT3A1-P1-01` (`particle_am` 격리 `QUARANTINED_COAT3A1_P1_01` 유지), `COAT3A1-P1-02` (`∂Ω_0` 단일 `A_p` 및 `dt_eff ≤ T_coh/20` 구현 반영): **유지·닫힘** `[직접 재현]`.
- **닫지 않은 것 (이번 회차 신설 / 영구 한계)**:
  - **필수 선행 (`HOLD` 해제 조건)**: `COAT3A1-IMPL-P1-01`, `COAT3A1-IMPL-P1-02`, `COAT3A1-IMPL-P1-03`.
  - **권고 보강 / 알려진 한계**: `COAT3A1-IMPL-P2-01..03`, `COAT3A1-IMPL-P3-01..02`, Stage 3A-0 원 `3A0_HOLD` 영구 보존, `MU00` 제외(`O(h)_OFFSET`), 고정 `A_p` 33.33% 압축 둘레 신장 `8–13%` 체계 한계(`COAT3A1-P2-03`).

---

## 6. 값 열람 범위 · 실행 명령 · 증거 파일

- **값 열람 범위**:
  - **열람·실행함**: 상류 핀 `afd05b631` 및 `AGY_HANDOFF-1209_practice_04.zip` 35패치 diff, `scripts/coating_mpm_stage3a.py`, `scripts/test_coating_stage3a1_adhesion.py`, `scripts/test_coating_stage3a0_amendment_and_contact.py`, `scripts/test_coating_mpm_stage3a.py`, `docs/reviews/coating_stage3a1_prereg_draft_20261209.md`, `docs/reviews/agy_coat3a1_impl_request_20261209.md`, 본인 앞 판정문 `docs/reviews/agy_review_coat3a1_r2_20261209.md`, 로컬 CPU 단위 시험 및 `12c`/`18c` 진단 반례.
  - **열람·실행 안 함**: `hit2`·`ibb`·`kgy`·`gabia` 원격 서버 접속 **0 건**, 11팔 `36c` 본 런 **0 건**, Rint σ (`verdict_results.json`), 트랙 B 12-07 54런 강도/에너지 값, `W_ad` 23런 재확정 ③ 판정 지표, 타 리뷰어 판정문 일체 **미열람**.
- **실행 명령** (6개 스레드 환경변수 `= 1`, 로컬 CPU Python):
  1. `python -W default docs/reviews/agy_coat3a1_impl_evidence_20261209/verify_coat3a1_impl.py` (2회 연속 실행 바이트 완전 일치 `RUN1 == RUN2`)
  2. `python -W default scripts/coating_mpm_stage3a.py --check-stage3a1 --allow-no-git`
  3. 클린 희소 복제에서 `test_coating_stage3a1_adhesion.py` 구현 전 커밋 실행 (`FAILED (failures=1, errors=7)`) 및 `afd05b631` 대비 `12c MU50` 600걸음 비트 대조
  4. 로컬 CPU `12c` 전주기 7팔(`W* ∈ {0, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2}`, `sc ∈ {0.5, 1.0}`), `18c` 1200걸음, `_run_one_worker` `P1-01`/`P1-02` 실 호출 반례 실행
- **증거 파일 (`docs/reviews/agy_coat3a1_impl_evidence_20261209/`)**:
  - `verify_coat3a1_impl.py` (`17,878 B`): sha256 5c4379856c307746e1ffa8a71889448501247ee5a2b046c84e20ee70c8831ab8
  - `verify_coat3a1_impl_output.txt` (`4,444 B`): sha256 ba09a7cf339fb7c8a889314975580e9b50383fb3b6f16f96d35254174e2615d3
  - `full_cycle_12c_probe_summary.txt` (`4,814 B`): sha256 c22f5bdccc1313bae39124e3ecec542e8569c5926b212a6970526dd70501e804
