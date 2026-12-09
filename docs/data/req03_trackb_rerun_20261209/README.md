# 요청문 03 트랙 B 1 단계 재실행 (54 주 + 2 보조 무감쇠) — 봉인 및 §9 평가 보고 (2026-12-09)

> **`DEVELOPMENT_DATA_ONLY`** · **사전등록**: `docs/reviews/req03b_rerun_registration_20261209.md` (v2 · 1저자 12-09 발사 GO) · **사전 검증**: `REQ03B-RR2-1209` (`GO` · `docs/reviews/agy_review_req03b_rr2_20261209.md`)
> **요청자 문장 유보 (등록 §9)**: 본 보고서는 등록 §9 순서(1 → 2 → 3 → 4 → 5)에 따른 내부 봉인·평가 기록이다. **요청자(DFT) 전달 문장은 1저자 검토 및 독립 숫자 교차검증(`REQ03B-EVAL-1209`) 뒤에만 작성한다.**
> **보관 분담 (Q10)**: 리포에는 원 덤프(`bond*.dump`, `pos*.dump`, `trace.txt` 등)를 뺀 영수증 묶음 `rr_receipt.tgz` 내용(`out/`, 266 파일)만 봉인하며, 원 덤프는 실행 원 기계(WSL)에 보관한다.

---

## 0. 봉인 무결성 및 실행 경위

- **실행 기계 (Q1 폴백 적용)**: `ibb` 에서 고정 LAMMPS 바이너리(sha256 228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67) 점검 시 `ibb` glibc `2.28` vs 바이너리 요구 `GLIBC_2.38` 불일치로 `lmp_without_BPM_package` fail-closed 차단 → 등록 Q1 (1저자 12-09 *"권고대로"*) 에 따라 **동일 바이너리가 도는 원 기계 (`original_wsl_q1`, `Intel(R) Core(TM) i7-14700KF`, Python 3.11.18, NumPy 2.4.6)** 에서 등록 러너(sha256 e28abed0f3db94354dd0bd57ee64b8032a8c6a43c3ca2f3ea3bad3e0f5c7a2f4) 무변경 그대로 실행.
- **봉인 원본 아카이브**: `rr_receipt.tgz` (`434,205 B` · sha256 40b05c044181558af3fad786663c049bc87df638de50f470398fa6b9f729b63d) → `out/` (`266` 파일 바이트 무변경 추출 · 개인/경로/서버 위생 위반 `0` 건 · CR `0` 건).
- **체크섬 목록**: `SHA256SUMS.txt` (`out/` 266 파일 + `legacy_compare_counts.json` + `README.md` 전량 수록).

---

## §9 단계 1. 기술 점검 (값 아님 — 먼저 열람)

- **열람 파일**: `out/JOB_FINISHED`, `out/registered/RERUN_DONE.json`, `out/registered/node_env.json`, `out/registered/dt_pin_check.json`, `out/registered/determinism_check.json`, `out/fixture/grammar_fixture_result.json`, `out/fixture_no_engpot/grammar_fixture_result.json`, `out/raw/*/SHA256SUMS` (56 개).

| 항목 | 실측 결과 [관찰] | 판정 |
|---|---|---|
| 완료 표지 (`JOB_FINISHED`) | `wsl_q1 rc=0` | **PASS** |
| `RERUN_DONE.json` (sha256 71d31f80fb39dba57a2bdc37ce1231e5736ca358f766060be1554c7a080eb2a3) | 주 `54 / 54`, 보조 `2 / 2`, 실패 `0`, `engpot_recorded = false` (`upstream_single_pbc_bug`) | **PASS** |
| `raw/*/SHA256SUMS` 개수 | `56 / 56` (주 54 + 보조 2) | **PASS** |
| `dt_pin_check.json` (`flat_punch`) | `div = 200`, `dt = 7.806751 ps`, `fluct = 4.691046e-4`, `fluct_diff = 0.0` (`bitwise_equal = True`) | **PASS** |
| `dt_pin_check.json` (`bpm_E_over_d`) | `div = 200`, `dt = 8.208629 ps`, `fluct = 4.603193e-4`, `fluct_diff = 0.0` (`bitwise_equal = True`) | **PASS** |
| `determinism_check.json` (2 쌍 · 7 파일) | `SENS_LEFM_A1 == SENS_W2p0_A1`, `SENS_LEFM_Cmean == SENS_W2p0_Cmean` 전원 `identical` | **PASS** |
| 문법 점검 `fixture` (`with_engpot=True`) | `status = technical_failure`, `engpot_status = pbc_corrupt` (`step0_max = 1.352878e9 fJ`, `sum = 9.470149e10 fJ`, `trace_pe0 = 0.0`, `more_rows = 0`) | **예상 차단 (P1-01)** |
| 문법 점검 `fixture_no_engpot` (Q3 폴백) | `status = ok`, `engpot_status = missing`, `eeff_window = ok`, `lateral_reg = ok` | **PASS (Q3 폴백)** |

---

## §9 단계 2. 같은 궤적 대조 (등록 §4 · 칸마다 수만 열람)

- **실행 명령**: `python scripts/req03_trackb_pellet_runner.py --out-dir docs/data/req03_trackb_rerun_20261209/out --compare-legacy-csv docs/data/req03_trackb_pellet_20261207/req03_trackB_pellet.csv --legacy-csv-sha256 <12-07_csv_sha256>`
- **저장 영수증**: `legacy_compare_counts.json`
- **결과 [관찰]**:
  - **`LEGACY COMPARE runs=54 missing=0 runs_with_diff=0 fields_with_diff=0`** (`all_same = true`, 제외 열 = `elapsed_s` 1 개, 비교 열 66 개 × 54 런 = **3,564 / 3,564 칸 차이 0**).
- **해석 (등록 §4 · Q7)**: **"같은 궤적 확인 — 12-07 54 런의 등록 정의 다시 셈"** 으로 확정.

---

## §9 단계 3. 등록 횡 판정 (`lateral_reg` · 침대 부피 · 고정 2 MPa · 최소 3 걸음 · `E_eff` 창)

- **열람 파일**: `out/registered/<run_id>.json` (`lateral_reg`, `lateral_sensitivity` — 주 54 + 보조 2).

### 3-1. 주 54 런 및 보조 2 런 주 판정 요약 [관찰]

| 구분 | `unmet` (> 1 %) | `met` (≤ 1 %) | `N/A` (< 3 걸음) | 비고 |
|---|---:|---:|---:|---|
| **주 54 런 (`lateral_reg`)** | **50** | **3** | **1** | `unmet` 50 런 전부 `max_at_phase = pre`, `max_ratio = 0.011853–0.025575` (중앙 `0.021433`) |
| **보조 2 런 (`AUX_zeta0`)** | **2** | 0 | 0 | 두 런 모두 `max_ratio = 0.022581` (step `120`, `pre`, `steps_checked = 6`) |

- **`met` 3 런 상세**:
  - `SENS_KnEd_A1`: `max_ratio = 0.008315` (step `140`, `post`, `steps_checked = 3`, `n_rows_over_tol = 0`)
  - `SENS_KnEd_Cmean`: `max_ratio = 0.008315` (step `140`, `post`, `steps_checked = 3`, `n_rows_over_tol = 0`)
  - `SENS_unload_Cmean`: `max_ratio = 0.001425` (step `2040`, `pre`, `steps_checked = 91`, `n_rows_over_tol = 0`)
- **`N/A` 1 런 상세**:
  - `SENS_Box2x_A1`: `reason = fewer_checked_steps_than_registered` (`steps_checked = 1 < 3`, `rows_in_window = 13`, `E_eff_GPa_H_eff = 12.9856` — 초기 첫 파단으로 `E_eff` 창이 7 점으로 단축되어 `|σ_zz| ≥ 2 MPa` 충족 걸음이 1 걸음뿐).

### 3-2. 횡 QC 민감도 5 축 (주 54 런 · 보고 전용) [관찰]

| 민감도 축 | `unmet` (> 1 %) | `met` (≤ 1 %) | `N/A` (`null`) |
|---|---:|---:|---:|
| `floor_1MPa` | 53 | 1 | 0 |
| `floor_3MPa` | 49 | 2 | 3 |
| `post_rows_only` | 48 | 6 | 0 |
| `pre_rows_only` | 51 | 3 | 0 |
| `box_basis` | 50 | 4 | 0 |

- **판독**: 1 단계 12-07 동역학(`ctrl_volume = box`, `vz_lin_height = H_eff`)에서는 침대 부피 기준 횡응력 비가 `1.2–2.6 %` 로 등록 1 % 문턱을 소폭 초과하는 런이 50/54 이며, 5 종 민감도(1 / 3 MPa · pre / post · box) 모두에서 경향이 일관된다. 횡 제어 1 % 충족을 위한 동역학 변경(`ctrl_volume = bed`, `vz_lin_height = H_free`)은 등록 Q11 에 따라 2 단계 별도 등록으로 분리한다.

---

## §9 단계 4. 나머지 등록 지표 (`E_eff` 3 높이 · 압축 파단 · 완전 분리 · 장부 · 판독 4 종)

- **열람 파일**: `out/registered/<run_id>.json` 및 `out/req03_trackB_pellet_summary.json`.

### 4-1. 유효 탄성률 `E_eff` 세 높이 및 배치 불변성 [관찰]

| 높이 정의 | `std36` (36 런) 범위 (중앙값) | 전 54 런 범위 (중앙값) | 비고 |
|---|---|---|---|
| **`H_free` (주 높이 · Q5)** | **`11.2692–11.4367` (`11.4130`) GPa** | `9.6457–14.0926` (`11.4130`) GPa | 자유 게이지 길이 기준 |
| `H_eff` | `12.5623–12.7469` (`12.7180`) GPa | `10.7524–15.7096` (`12.6866`) GPa | 12-07 원 CSV `E_eff_GPa` 기준 |
| `H_c2c` | `12.2804–12.4480` (`12.3911`) GPa | `10.5112–15.3571` (`12.3813`) GPa | 상·하 그립 중심간 거리 기준 |

- **구현 불변성 (`E_eff_invariance_seed101_rel_spread`)**: **`0.0` (`PASS ≤ 0.5 %`)** — `S101` 동일 기하 6 배치(`Cmean_A1`, `Cbulk`, `A1_a1`, `A2plus_a1`, `A2minus_a1`, `A3_a1`) 완전 일치.

### 4-2. 압축 파단 (`compression_reg` · 100 걸음 `bond100.dump`) [관찰]

- **`first_break_compression` (주 54 런)**: **`0 / 54`** (12-07 400 걸음 간격의 `17 / 54` 거짓 압축 첫 파단 완전히 해소; 보조 2 런도 **`0 / 2`**).
- `reappearing_bonds`: **`0 / 54`** (보조 `0 / 2`).
- `frac_broken_compression` (주 54 런): `0.006369–0.198381` (중앙값 `0.079624`; 보조 2 런 `0.178444`, `0.189474`).

### 4-3. 완전 분리 (`separation_reg`) 및 에너지 장부 (`ledger_reg`) [관찰]

- **주 54 런**:
  - `separation_reg`: `ok = 32 / 54`, `N/A = 22 / 54`.
  - `G_GB_reg_Jm2`: `None` (54/54, `G_GB_reg_reason = upstream_single_pbc_bug` — `REQ03B-RR-P1-01` 안 A).
  - 주 감쇠 분리 32 런 `G_release_from_pe_Jm2` (보고 전용 · 감쇠 손실 포함): `0.3844–1.7084 J/m²` (중앙값 `0.7546 J/m²`).
- **보조 무감쇠 `AUX_zeta0` 2 런 (고스트 이미지 `compute pe` 기반 직접 총 파단 방출 에너지 `E_release_from_pe = W_ext − ΔKE − ΔPE`)**:

| 보조 런 (`ζ = 0`) | 분리 step | `W_ext` (fJ) | `W_z` / `W_lat` (fJ) | `ΔKE` (fJ) | `ΔPE` (fJ) | `E_release` (fJ) | **`G_release_from_pe` (J/m²)** | `E_free` (GPa) | `σ_peak` (MPa) |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `AUX_zeta0_S101_A1_a1` | 28,700 | 64,736.71 | 65,362.39 / −625.68 | 12,599.00 | 10,936.63 | 41,201.09 | **0.3858** | 11.1914 | 27.5932 |
| `AUX_zeta0_S101_Cmean_A1` | 8,000 | 88,274.50 | 88,633.83 / −359.32 | 16,376.23 | 14,361.20 | 57,537.08 | **0.5387** | 11.1914 | 39.4328 |

### 4-4. 판독 4 시점 (`readouts_reg` · 200 걸음 `posfine.dump` · `omitted_repulsion_class`, 주 54 런) [관찰]

| 시점 | `none` | `qualified` | `pure_bond_network` | `N/A` |
|---|---:|---:|---:|---:|
| `sigma_init` | 49 | 5 | 0 | 0 |
| `sigma_peak` | 19 | 27 | 8 | 0 |
| `separation` | 0 | 0 | 32 | 22 |
| `unload_end` | 1 | 0 | 0 | 53 |

---

## §9 단계 5. 강도 값 (주 JSON · §4 대조 "같음" → 12-07 과 0-diff 동일)

- **열람 파일**: `out/<run_id>.json` (`sigma_peak_MPa`).

| 군 (주 54 런 중) | n | `σ_peak` 범위 (MPa) | 중앙값 (MPa) |
|---|---:|---:|---:|
| `std36` 전체 | 36 | `23.9180–49.8283` | `36.9108` |
| `std36` `A1_a1` | 3 | `27.9756–29.0033` | `28.6036` |
| `std36` `A1` 전체 (`a1/a2/a3`) | 9 | `27.9756–29.0033` | `28.2931` |
| `std36` `Cmean_A1` | 3 | `38.9026–41.3487` | `39.9558` |
| `std36` `Cmean_A3` | 3 | `47.2509–49.8283` | `48.9734` |
| `std36` `Cbulk` | 3 | `44.8335–47.5215` | `46.6458` |
| `std36` `A3` (`a1/a2`) | 6 | `36.3720–37.3973` | `36.9108` |
| 전 54 런 | 54 | `20.0765–56.2343` | `36.8064` |

- **`lateral_reg == met` 3 런 & `N/A` 1 런 강도**:
  - `SENS_KnEd_A1` (`met`): `σ_peak = 25.0551 MPa`, `E_free = 9.6457 GPa`
  - `SENS_KnEd_Cmean` (`met`): `σ_peak = 36.3640 MPa`, `E_free = 9.6457 GPa`
  - `SENS_unload_Cmean` (`met`): `σ_peak = 33.7070 MPa`, `E_free = 11.3527 GPa`
  - `SENS_Box2x_A1` (`N/A`): `σ_peak = 27.4121 MPa`, `E_free = 12.3397 GPa`

---

## 알려진 한계 및 다음 단계

1. **횡응력 제어 미충족 (50/54)**: 1 단계 12-07 동역학에서 침대 부피 기준 횡응력 비는 `1.2–2.6 %` 로 등록 1 % 문턱을 소폭 상회한다. 1 % 충족을 위한 2 단계(`ctrl_volume = bed`, `vz_lin_height = H_free`) 진행 여부는 1저자 결정 몫(Q11).
2. **`G_GB_reg = N/A (upstream_single_pbc_bug)`**: 고정 LAMMPS `BondBPMRotational::single()` 주기 경계 버그로 결합 단위 `engpot` 을 제외했고, 대신 무감쇠 보조 2 런의 고스트 이미지 `compute pe` 총 파단 방출 에너지 `G_release_from_pe = 0.3858 / 0.5387 J/m²` 를 직접 확보했다.
3. **다음 절차**: 독립 숫자 교차검증 요청서 `docs/reviews/agy_req03b_eval_request_20261209.md` (`REQ03B-EVAL-1209`) 반박 통과 + 1저자 검토 뒤에만 요청자(DFT) 회신 문장 작성.
