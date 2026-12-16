# 수영 3D Wave 1H 도구 v0.5 고침 증거 (12-16 · W1H-V04-RECHECK-1216 → v0.5)

- **지위**: 조수 작성 · 시험 먼저 · 표지 그대로 (`DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result false` · `stage3_go false` · `three_dimensional_go false`).  14c 결과 열람 0 건 · 서버 접속 0 · 잡 제출 · 취소 0 · 새 시뮬레이션 런 0 · 네트워크 0.
- **근거**: 두 창 판정 (Codex `docs/reviews/codex_review_w1h_v04_recheck_20261216.md` HOLD · agy `docs/reviews/agy_review_w1h_v04_recheck_20261216.md` 조건부 GO · Antigravity 표지) · 대조 · 고침 계획 `docs/reviews/rebuttal_compare_w1hv04_20261216.md` §4 FIX-1–5 · §5 Q1–Q3 (1저자 12-16 *"ㅇㅇ 권고대로해"* — Q1 v0.5 + 두 창 좁은 재확인 → CPU 재실행 · Q2 FIX-1 범위 = 판정에 들어가는 수 전체 · Q3 Python 3.14 test_52 · 파이프 rc 120 도 고침).
- **바탕** = `516f5b264`.  커밋 넷 (제목 앞 낱말): 'Tests first: Wave 1H tool v0.5 …' → 'Wave 1H tool v0.5: …' → 'Registration 8-A A-8: …' → 이 문서 · 스크립트 · 요청서.  반입하면 커밋 번호가 바뀌므로 아래 sha256 으로 확인한다.
- **도구** `scripts/suyoung_3d_wave1h.py` v0.4 `7979f812668d450f91f5f2a7f501f5d9f11db04851f6d65adda868bf40fdd474` → **v0.5 `d073bc51acdb5b17e464c8174a4211434d8b2f3a858af58fe60caa8533dc3af5`** (279 줄 더함 · 25 줄 지움) · 시험 `scripts/test_suyoung_3d_wave1h.py` v0.4 `2916b457…` → 시험 먼저 커밋 `c0a63a6be8c12778537087a662352275dbbad4712c68ef7a73e7f92987c65dee` → 고침 커밋 **`05d3417981dfb21ffb2d72dccf2e413558e45a241ce6cddb36b8ecb05dd55850`** (v0.4 시험 파일 기준 420 줄 더함 · 0 줄 지움) · 계획 sha256 (`--check-w1h`) v0.4 `1e015cef…` → **v0.5 `54b21c27bc3f1f915ea921da15674ae3632e6b987353eaf476380c0dfb52aebc`** (Python 3.10.20 · 3.11.18 · 3.13.18 에서 같음) · 사유 허용 목록 범위 17 · 코드 702 → 723.

## 1. 시험 수

| 도구 판 · 시험 판 | 환경 | 결과 |
|---|---|---|
| v0.4 + 새 시험 (시험 먼저 커밋) | Python 3.11.18 · NumPy 2.4.6 | Ran 64 · 실패 5 (test_55–59) · 오류 0 · 건너뜀 2 (무거운 둘) |
| v0.5 + 시험 (고침 커밋) | Python 3.10.20 · NumPy 1.26.4 (서버 판 · 이 컨테이너의 오프라인 uv 캐시) | Ran 64 · OK · 건너뜀 2 |
| v0.5 + 시험 (고침 커밋) | Python 3.11.18 · NumPy 2.4.6 | Ran 64 · OK · 건너뜀 2 |
| v0.5 + 시험 (고침 커밋) | Python 3.13.18 · NumPy 2.5.3 | Ran 64 · OK · 건너뜀 2 |
| v0.5 `W1H_HEAVY=1` (최종 도구로 한 번 · `-W default`) | Python 3.11.18 · NumPy 2.4.6 | Ran 64 · OK (162.4 s) · 경고 0 |
| 동결 Wave 1G 시험 | 세 환경 | 20/20 |
| `--check-w1h` | 세 환경 | `CHECK_W1H_OK` · `v0.5` · 생산자 핀 참 · 계획 sha256 같음 |
| pyflakes (도구 · 시험 · 이 폴더 스크립트 둘) | Python 3.11.18 | 경고 0 |

- v0.4 에서 새 시험이 실패한 이유 (각자 첫 반례): test_55 = 14c 수신 원문 `ke_am_over_wext_target = -1e-324` 가 `GO/GO` (기대 `TECH_ERROR`) · test_56 = API `Decimal('-1e-400')` 이 `GO/GO` · test_57 = `RUN_TAU2_16 --out .` 가 rc 1 · traceback · test_58 = 3.14 꼴 argparse 에서 `ValueError` 가 `main()` 밖으로 · test_59 = 상세 기록 글 `'Decimal'`.  test_55 · test_56 의 하위 사례는 하나씩 따로 v0.4 에서 돌려 모두 결함이 재현됨을 봤다 (리포 밖 관찰 · `GO/GO` 이거나 원문과 반대 HOLD · `10**400` 은 API 밖으로 `OverflowError`).
- 고침 커밋의 시험 변경 = 새 test_55–59 안과 모듈 설명뿐 (§4 의 보탬 넷) — v0.4 시험 파일 기준 지운 줄 0.

## 2. 고침 ↔ 시험 ↔ 원장

| # | 원장 (바깥 ID) | v0.5 | 시험 |
|---|---|---|---|
| FIX-1 | W1HHC-P101 (Codex H4-P101 · P1) · W1HHA-P201 (agy W1HV04-P2-01) | 모든 JSON 입력의 **모든 수** 를 float 전에 원문 십진값으로 (`raw_number_errors_w1h` · 십진 쌍둥이) — 일반 규칙: 원문 값 = 그것이 되는 float64 의 최단 표기 값 (말단 0 · 지수 표기 = 같은 값) · 어기면 `raw_number_underflow` (0 아닌 원문이 ±0.0) · `raw_number_out_of_range` (float64 범위 밖) · `raw_number_not_float64` (그 밖 · 2^53 넘는 정수 포함) · 저장 자릿수 규칙: 등록 관문 칸 아홉 (`WAVE1H_GATE_STORAGE_DIGITS` · Φ · 압력 넷 5 · f_AM 4 · KE 둘 6 · W_ext 8 · 생산자 5266–5274 · 5294–5296 · 5349–5350 행) = `raw_storage_off_precision:<칸>` · 관통 · 수렴 행 = v0.4 규칙 그대로.  CLI = 그 파일을 받지 않음 (숫자를 만들지 않음).  API = `Decimal` · 정수 같은 규칙 · `Fraction` = `raw_number_type` · float = 최단 표기로 자릿수 · 어긋난 짝은 더 가지 않음 (동결 함수 호출 없음 · 비교 수치 없음 · 상세에도 없음) · 12c 결속도 두 t16 에 같은 규칙 먼저 | test_55 (CLI · Codex 반례 · agy 반례 · 일반 칸 · 정수 · 12c 재계산 · 정확한 0 · 생산자 꼴 대조) · test_56 (API · 결속 · 수가 아닌 값) |
| FIX-2 | W1HHC-P201 (Codex H4-P201) · W1HHA-P202 (agy W1HV04-P2-02) | `--out` 이름이 없으면 (`.` · `/` · `''` · `..`) 계산 · 경로 연산 전에 `output_write_failed:output_path_without_name` · rc 2 · 아무것도 쓰지 않음 · 실패 기록 뒤 쓰기가 실패한 흐름 (stdout · 같은 깨진 파이프의 stderr) 을 null 장치로 돌려 종료 단계 flush 가 다시 실패하지 않음 (rc 2 · 120 아님) · `main()` 이 돌아가기 전 stdout 을 한 번 더 flush · 이름 없는 입력 경로 = 없는 입력 · 예외 이름 목록에 `BrokenPipeError` | test_57 (세 명령 × 이름 없는 경로 · 닫힌 파이프 넷 · 이름 없는 입력) |
| FIX-3 | W1HHA-P203 (agy W1HV04-P2-03) | 인자 해석기를 색 끔으로 (argparse 에 그 스위치가 있으면 · 실행 중 argparse 에서 읽음 · 판 검사 없음) · 해석기 만들기 · 인자 읽기도 `main()` 의 보호 안 (실패 = 같은 고정 코드 기록 · 단계 `CLI`) | test_58 (3.14 꼴 argparse 흉내 · 스위치를 따르는 꼴 / 따르지 않는 꼴) |
| FIX-4 | W1HHC-P301 (Codex H4-P301) · W1HHA-P301 · W1HHA-P302 (agy P3-01 · P3-02) | `PARTIAL_NPZ_NOT_CHECKED` 설명 = Codex Q1 문안 (요청서 · 등록 A-8 · `_cli_eval` 설명) · 상세 기록의 `Decimal` = 제 글 (`'4.5900'`) · 12c 재계산에 `w1h_window` 가 있으면 규칙 = `own_window_each_arm` 정확히 (아니면 `recomputed_w1h_window_rule_not_own`) | test_59 |
| FIX-5 | SELF-244 (우리 기록) | v0.4 증거 §5 의 경계 셈을 포괄 경계까지 다시 — 이 폴더 `count_boundaries.py` (§6) | (증거 스크립트) |

## 3. FIX-1 전수 목록 — 판정 함수가 읽는 수 (코드에서 따라감)

- 만든 법: 이 폴더 `trace_gate_reads.py` — 조립된 네 평가 입력 (봉인 12c 수신 + 봉인 12c t16 · 시험 고정물 14c 수신 + t16) · 봉인 12c t16 · 12c 재계산을 dict / list 하위 클래스로 감싸 판정 함수가 꺼내는 수 (와 `==` / `!=` 로 통째 비교되는 묶음) 를 읽는 함수와 함께 기록 · GO · 기계 HOLD · 비관통 세 사례 · v0.5 입구 검사 자신은 기록에서 뺌.  출력 = `trace_gate_reads_output.txt` (두 번 돌려 같음 · 수치 없음): 12c 수신 + t16 88 경로 · 14c 수신 + t16 94 · 12c 재계산 20 · 봉인 12c t16 17.
- 코드는 이 목록에 기대지 않는다 — 입력 파일 (CLI) · 기록 (API) 의 모든 수에 일반 규칙을 건다 (목록에서 빠진 칸이 있어도 잡힌다).  아래 표 = 그 가운데 판정 함수가 실제로 읽는 칸과 그 칸에 걸리는 규칙.

| 입력 | 칸 (`[]` = 목록 원소) | 읽는 판정 함수 · 관문 | v0.5 원문 규칙 |
|---|---|---|---|
| 수신 (12c 봉인 · 14c) | `phi_deformed_j_load` | `_eval_pair_w1h` (\|ΔΦ\| < 0.01) · 필수 칸 | 저장 5 자리 + 일반 |
| 〃 | `f_am_top_hold_end` | `_eval_pair_w1h` (\|Δf_AM\| < 0.05) · 필수 칸 | 4 + 일반 |
| 〃 | `p_top_at_target_gpa` · `p_bot_at_target_gpa` · `p_top_hold_last25_gpa` · `p_bot_hold_last25_gpa` | `_check_arm_mechanical` (목표 대비 < 0.15) · `_pair_pressure_parity` (짝 < 0.10 · 짝 평균) · 필수 칸 | 5 + 일반 |
| 〃 | `ke_am_over_wext_target` · `ke_se_over_wext_target` | `_check_arm_mechanical` (0 ≤ x < 0.01) · 필수 칸 | 6 + 일반 |
| 〃 | `w_ext_load` | 수신 검증 (> 0) · 필수 칸 · qc | 8 + 일반 |
| 〃 | `target_gpa` | 압력 분모 · `target_gpa_mismatch` · 짝 공통 · 필수 칸 | 일반 (생산자가 반올림하지 않음) |
| 〃 | `v_wall` · `mu_am_se` · `platen_mach` · `damp_load_dev_zeta` · `damp_unload_zeta` · `box_um[]` · `grid_origin_shift_dx[]` · `hold_servo_max_abs_v_over_vslow` · `floor_plane_box` · `floor_plane_k` · `z_floor_box` · `z_after_load_box` · `z_at_target_box` · `z_floor_um` · `z_lid_load_target_um` · `dx_um` · `grid[]` · `trace[].z_lid_um` · `load_target_nz_expected` · `cells_per_d_se` · `seed` · `n_am` · `n_se` · `nonfinite_count` · `recontact_event_count` | `validate_w1g_arm_receipt` · `validate_w1h_new_arm_receipt` · `check_two_stage_servo_heights_w1g` · `check_own_window_w1h` · `check_registered_grid_w1h` · `check_layers_w1h` · `classify_w1g_arm_completion` | 일반 |
| 〃 | `mu_se_se` · `mu_am_am` · `d_am_um` · `d_se_um` · `e_se_gpa` · `nu_se` · `e_am_gpa` · `nu_am` · `k_am` · `k_se` · `n_fields` · `am_wt_actual` · `beta_pos` · `rho_am_rel` · `sigma_y_se_gpa` · `dt_clock_ref` · `dens_g_cm3.*` · `se_vol_frac_target` · `se_vol_frac_realized` · `lid_slow_trigger_frac` · `lid_slow_factor` · `lid_servo_kp` | `check_registered_constants_w1h` · `check_pair_common_w1h` (12c ↔ 14c `==`) | 일반 |
| 〃 | `voxel_load.{tau2_bulk_fv, phi_se_voxel, sigma_se_rel_fv}` | 행 규칙 · 원점 짝 (`evaluate_origin_cpu_gpu_parity`) | 행 4 · 5 · 6 (v0.4) + 일반 |
| 〃 | `voxel_load.{dx_um, vox_grid[], tau_grid[], downsample_used}` | 등록 격자 · 층 · 수신 검증 | 일반 |
| 〃 | `trace[].p_top_gpa` | `_estimate_w_ext_hold_servo` (qc 보고 · 관문 아님) | 일반 |
| t16 (14c · 12c 봉인 · 수신에 붙여 읽음) | `offsets[].{tau2_bulk_fv, phi_se_voxel, sigma_se_rel_fv}` | 행 규칙 · `aggregate_tau2_geom16_w1g` · `_tau2_pair_rel_w1g` (수송 곱) · 원점 짝 | 행 4 · 5 · 6 (v0.4) + 일반 |
| 〃 | `offsets[].{ox_dx, oy_dx}` · `n_offsets` · `n_converged` · `n_percolating` · `tau2_geom16` · `vox_nx` · `vox_ny` · `window_box[]` · `r_gb` · `origin_parity.abs_diff` · `c1r_roll.{rel_tau2_raw, abs_phi_raw, tol}` | 집계 재계산 · 제 창 · 등록 격자 · 층 · `_validate_c1r_roll_record` (EXACT = 0 · WITHIN_TOL ≤ tol · 0 < tol ≤ 1e-6) | 일반 |
| t16 (14c 만) | `rc` · `w1h_provenance.input_npz.{bytes, bytes_after}` · `w1h_window.{window_box[], nx, nz_used}` | `check_t16_provenance_w1h` · `check_window_chain_w1h` · 층 | 일반 |
| 12c 재계산 t16 · 봉인 12c t16 (결속) | `n_offsets` · `n_converged` · `n_percolating` · `tau2_geom16` · `tau2_single` · `window_box[]` · `vox_nx` · `vox_ny` · `r_gb` · `offsets[].{ox_dx, oy_dx, tau2_bulk_fv, sigma_se_rel_fv, phi_se_voxel}` (봉인 ↔ 재계산 `==`) · `c1r_roll.{rel_tau2_raw, abs_phi_raw, tol}` · (재계산만) `rc` · `w1h_provenance.input_npz.{bytes, bytes_after}` | `check_reuse_binding_w1h` · `check_t16_provenance_w1h` · `_validate_c1r_roll_record` | 일반 (CLI 재계산 파일은 행 규칙도) · 봉인 = sha256 핀 위에 일반 |

- 목록 밖 (수가 아님 · JSON 아님): 상태 파일 `.npz` 메타 (이진 · 별도 정수 · 유한 검사) · 문자열 · 참거짓.  `VERIFY_REUSE` 가 읽는 봉인 12c 칸 (`r_gb` · `rc` · `tau2_geom16` 핀 대조) 은 sha256 핀 파일이다.
- 일반 규칙만 거는 칸에서 원문 ↔ float 판정이 갈리지 않는 까닭: 통과한 토큰의 원문 십진값 = 그 float 의 최단 표기 값이다.  동결 함수가 `_dec` (= `Decimal(str(float(v)))`) 로 읽는 관문은 원문 값 그대로를 보고, float 산술로 읽는 관문 (허용폭 · `isclose`) 은 생산자가 쓴 바로 그 float 를 본다 (정상 생산자 출력과 같은 계산).
- 생산자는 위치 · 높이 칸 (`z_after_load_box` 6 자리 · `dx_um` 5 자리 …) 도 반올림해 쓰지만 그 자릿수 규칙은 걸지 않았다 (§9) — 일반 규칙 위에서는 원문 ↔ float 판정 차이가 생기지 않는다 (윗 줄).

## 4. 변이 시험 (새 검사 하나씩 끄기 · 리포 밖 거울 사본 · 매번 새 사본)

- 1 회 (첫 v0.5 초안 · 변이 25): 23 잡힘.  못 잡은 둘 = M03 API `Decimal` 이 float64 범위 밖 (`raw_number_out_of_range`) · M20 `main()` 의 마지막 flush (argparse 도움말이 깨진 파이프 버퍼에 남는 경우).  → 'mutation-test addition' 둘 (test_56 `Decimal('1E+400')` · test_57 명령 없음 + 닫힌 파이프).
- 2 회 (25): 25 잡힘.
- 같은 부류 보강 (stdout 만이 아니라 쓰기가 실패한 흐름 모두를 null 장치로 — stdout · stderr 가 같은 깨진 파이프일 때 v0.4 와 첫 초안 = rc 120) + 'same-class addition' (test_57) → 3 회 (변이 26 · M17 새 꼴 + M26 stdout 만 끄기): 26 잡힘.
- 회귀 하나 (Codex 지난지난 회차 `verify.py` 를 v0.5 초안에 다시 돌려 찾음 · §5-2): 관문 칸에 목록 · 사전 (`[]` · `{}`) 이 오면 저장 자릿수 규칙이 수가 아닌 값을 읽어 `raw_storage_off_precision` 으로 일찍 거부 → 사유 `required_field:<칸>` 이 사라짐 (판정은 그대로 `TECH_ERROR`).  고침 = 자릿수 규칙은 수만 읽음 + 'regression addition' (test_56 · None · True · 글 · NaN · inf · `[]` · `{}`) → 4 회 (최종 도구 · 변이 27 · M27 = 그 고침 끄기): 27 잡힘.

| 변이 | 잡은 시험 (4 회) |
|---|---|
| M01 `Decimal` 언더플로 · M02 `Decimal` 최단 표기 · M05 정수 규칙 · M06 정수 넘침 · M08 관문 자릿수 · M09 목록 안 수 · M24 정수 자릿수 보호 | test_55 · test_56 |
| M03 `Decimal` 범위 밖 · M04 `Decimal` NaN · M07 `Fraction` · M10 중첩 사전 안 수 · M12 API 짝 검사 · M13 API 짝이 계속 감 · M14 결속 수 검사 · M27 자릿수 규칙이 수만 | test_56 |
| M11 CLI 입구의 수 검사 | test_55 |
| M15 재계산 창 규칙 · M21 상세 기록 `Decimal` | test_59 |
| M16 출력 이름 · M17 실패 흐름 잠재우기 · M26 stdout 만 잠재우기 · M20 마지막 flush · M22 이름 없는 입력 · M23 `BrokenPipeError` 이름 | test_57 |
| M18 argparse 색 · M19 `main()` 보호 | test_58 |
| M25 정확한 0 을 언더플로로 | test_17 · 44 · 49 · 50 · 52 · 55 · 56 · 58 |

## 5. 두 창 증거 스크립트를 v0.5 에 다시 돌림 (사본은 리포 밖 · 원 출력은 커밋하지 않음)

### 5-1. 이번 회차 (W1H-V04-RECHECK-1216)

| 스크립트 | 그대로 | 사본 (고친 곳) | v0.5 결과 |
|---|---|---|---|
| Codex `probe.py` (최종 도구) | rc 1 — mechanical 둘째 토큰 `-3e-324` 에서 멈춤 (v0.4 동작 `rc==0` 을 단언 · 이제 rc 2 `TECH`) | v0.4 동작을 단언한 세 줄만 지움 (관찰 기록은 그대로) | rc 0 · 113 기록 · mechanical 70 = 원문 ↔ float 뒤집힘 20 모두 `TECH` · 생산자 꼴이 아닌 토큰 16 `TECH` (1e-19 어긋남 · f_AM 5 자리) · 받아들인 34 는 원문 판정과 같음 (어긋남 0) · source_row 30 = rc 2 (사유에 `raw_number_not_float64` 더해짐 · 사본의 행 단언 통과) · api 6 = 사본 단언 통과 (유효 → 두 시드 수송 · 무효 → s202 만) · path: `--out .` · `''` → rc 2 `output_write_failed:output_path_without_name` · traceback 0 · pipe = `PYTHONUNBUFFERED` 없이 rc 2 · 종료 단계 예외 없음 |
| Codex `boundary.py` | (판 낱말 `v0.4` 고정 → 첫 공개 검사에서 멈춤) | 공개 낱말 `v0.4` → `v0.5` | rc 0 · 51 행 · 49 행 같음 · 다른 둘 = 13 (코드 702 → 723) · 46 (`4.5899999999999998` 사유에 `raw_number_not_float64` 더해짐 · 여전히 `TECH/TECH`) |
| Codex `sweep.py` · `integer_check.py` · `audit.py` | rc 0 · 저장 출력 (`posix/sweep.stdout` · `integer.stdout` · `audit.stdout`) 과 바이트 같음 | — | HEAD 도구를 읽지 않는 산술 · 저장 관찰 · 고정 커밋 대조라 그대로 (경계 924 정상 대조 = 산술 · 그대로) |
| agy `verify_w1h_v04_recheck.py` | rc 1 — S0 지문 (v0.4 도구 sha) 에서 멈춤 | 지문 둘 · 판 낱말 · 계획 sha · 허용 목록 크기 702 → 723 · v0.4 결함을 단언한 줄들 → 출력 | rc 0 · `VERIFY_W1H_V04_RECHECK_ALL_OK` · P2-01 CLI 여섯 · API 하나 = 모두 rc 2 / `TECH_ERROR` (대조 `-1e-300` 도 이제 `TECH` — 300 자리 > KE 저장 6 자리) · 큰 4 자리 토큰 = 입구에서 `raw_number_not_float64` (v0.4 = `row_storage_inconsistent`) · P2-02 넷 = rc 2 고정 코드 · traceback 0 · P2-03 (3.11) rc 2 · P3-01 `'4.59'` · P3-02 `TECH_ERROR` |

### 5-2. 지난 회차들 (회귀 확인)

| 스크립트 | v0.5 결과 |
|---|---|
| Codex `docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py` (고치지 않고 그대로) | rc 0 · 27 행 모두 `docs/reviews/codex_w1h_fix2_recheck_evidence_20261216/posix/legacy.stdout` 과 같음.  ⚠ 첫 v0.5 초안에서는 `required_fields` 단언에서 멈췄다 (§4 회귀 · 고침 뒤 같음) |
| Codex `docs/reviews/codex_w1h_fix2_recheck_evidence_20261216/boundary.py` (사본: 공개 낱말 `v0.3` → `v0.5` + `PARTIAL_NPZ_NOT_CHECKED`) | rc 0 · 51 행 · v0.3 출력과 다른 행 = 2 · 13 · 45 · 46 · 49 · 51 (v0.4 증거 README §4-1 과 같은 여섯 행 · 같은 방향) |
| agy `docs/reviews/agy_w1h_fix2_recheck_evidence_20261216/verify_w1h_fix2_recheck.py` (사본: 지문 · 판 낱말 · 계획 sha · 허용 목록 723 · S3 두 단언 → 출력) | rc 0 · `VERIFY_W1H_FIX2_RECHECK_ALL_OK` · 무작위 25,000 `round(raw, d)` 오거부 0 · S3 = 둘 다 `TECH_ERROR` |

## 6. 경계 셈 다시 (FIX-5 · SELF-244)

- v0.4 증거 README §5 의 *"기계 관문 경계 44 곳 … float `GO` · 원문 `HOLD` 0"* 은 엄격 `<` 경계만 셌다 (포괄 하한 `0 ≤ KE` 넷 누락).  다시 센 것 = 이 폴더 `count_boundaries.py` (두 봉인 12c 수신을 기준 · 도구의 v0.5 입구 함수로 토큰마다 받아들임 / 거부 · 원문 판정과 float 판정을 정확한 유리수로) · 출력 `count_boundaries_output.txt` (두 번 돌려 같음):

| 절 | 무엇 | 결과 |
|---|---|---|
| A | 기계 관문 경계 = 시드당 24 (엄격 22 + 포괄 2) · 두 시드 **48** (엄격 44 + 포괄 4) · 경계마다 1e-20 간격 원문 4,089 개 + 포괄 하한마다 특수 토큰 13 | 토큰 196,324 · 원문 ↔ float 뒤집힘 43,240 (엄격 쪽 원문 `GO` → float `HOLD` 43,228 = Codex `sweep.py` 의 43,228 · 포괄 쪽 원문 `HOLD` → float `GO` 12 = Codex 의 12) · v0.5 가 받아들인 토큰 64 · **받아들인 뒤집힘 0** · 거부 196,260 |
| B | 생산자 꼴 토큰 (`json.dumps(round(v, 저장 자릿수))` · 경계마다 21) | 1,008 (엄격 924 + 포괄 84) · **모두 받아들임** · 뒤집힘 0 |
| C | 포괄 기술 경계 7 (agy: `r_gb == 0` · C1R EXACT `== 0` · WITHIN_TOL `0 ≤ x` · `x ≤ tol` · `0 < tol` · `tol ≤ 1e-6` · 원점 `abs_diff == 0`) | 토큰 28,692 · 뒤집힘 22 · **받아들인 뒤집힘 0** · 거부 44 |
| D | 두 창이 든 반례 9 | 모두 거부 |

- **고친 문장 (이 범위로만)**: "기계 관문 경계 48 곳 (엄격 44 · 포괄 4) 과 포괄 기술 경계 7 곳 주변 원문 토큰 225,016 개 — v0.5 입구 규칙을 통과한 토큰 가운데 원문 판정 ≠ float 판정 0 · 생산자 꼴 경계 토큰 1,008 개 모두 통과".  그 0 은 규칙에서 바로 나온다 (통과 = 원문 값이 float64 최단 표기 값과 같음 → 판정이 읽는 값 = 원문 값) — 산술 확인이지 독립 증명이 아니다.  짝 평균 압력 관문 둘은 두 판 관문에 묶여 따로 세지 않았다 (두 판이 통과하면 평균도 통과 · Codex 판정문 §1 산술).
- 잠긴 생산자 · 동결 1G 의 정상 float64 직렬화는 이런 반례 토큰을 내지 않는다는 두 창의 판단은 그대로 [추론] — v0.5 는 그 전제에 기대지 않는다.

## 7. 요청 밖 확인 (리포 밖 · 커밋하지 않은 스크립트)

- 봉인 · 생산자 출력 전수: `docs/data/suyoung_3d_wave1*` 의 JSON 133 개를 도구의 v0.5 입구 함수 (`load_json_strict_twin_w1h` · `raw_number_errors_w1h` · `raw_rows_off_precision_w1h`) 로 = 거부 0 (생산자 수신 47 개는 관문 저장 자릿수 규칙까지 · t16 6 · 그 밖 80) · 그 안의 실수 토큰 300,028 · 정수 41,854 (가장 큰 476,764,889,088 < 2^53).
- 정상 경계 전체 CLI: 생산자 꼴 경계 토큰 1,008 개를 14c 수신에 넣어 `EVAL_W1H` 전체를 v0.4 와 v0.5 로 각각 = 출력 바이트 같음 (엄격 924: `GO/GO` 280 · 기계 HOLD 644 = Codex 정상 대조 924 의 280 · 644 · 포괄 84: `GO/GO` 44 · 기계 HOLD 40 · `TECH` 0) · v0.5 쪽 = 최종 도구 (처음 초안으로 돌린 것과도 같음).
- 서버 판 재현: Python 3.10.20 · NumPy 1.26.4 를 이 컨테이너의 오프라인 uv 캐시에서 (설치 · 네트워크 없음) — 빠른 시험 64 (건너뜀 2) · 1G 20/20 · 계획 sha256 같음 (지난 회차 기록 *"서버 판은 이 컨테이너에 없다"* 를 이번에 고침).
- ⚠ 대조표 §0 의 *"파이프 rc 120 은 판 의존"* 은 판이 아니라 **출력 버퍼링** 의존이다: 이 컨테이너가 `PYTHONUNBUFFERED=1` 을 걸어 둬 stdout 이 버퍼 없이 써지면 v0.4 도 rc 2, 그 변수를 빼면 v0.4 가 3.11.18 · 3.13.18 모두 rc 120 + `Exception ignored` (Codex 3.12.3 과 같은 꼴).  test_57 은 그 변수를 빼고 돈다.
- Python 3.14 는 이 컨테이너에 없다 — FIX-3 은 3.14 의 argparse 동작을 흉내 낸 test_58 로만 확인했다 [3.14 실제 실행 = 미확인].
- 스스로 만든 작은 반례 (입구 함수에 직접): 받아들임 = `0` · `-0` · `-0.0` · `0e999999999999999999` · `0.000000` · `74861e-5` · `7.4861E-1` · `0.748610000000` · `0.30000000000000004` (17 자리 생산자 표기) · `5e-324` · `1.7976931348623157e308` · `1e22` · `10000000000000000000000` · `9007199254740992` / 거부 = `0.10000000000000001` · `4.9406564584124654e-324` · `9007199254740993` · `1e-400` · `-2e-324` · `0.748610000001` (Φ 6 자리) · `0.0104430001` (W_ext 10 자리) · `0.30000000000000001` (`target_gpa`) · `1e400` (로더 `json_nonfinite_value`) · `0e-99999999999999999999` (로더 `json_decimal_out_of_range` · §9).

## 8. 잠긴 파일 · 바뀐 파일

- 잠긴 생산자 3 · 동결 1G = 바탕과 sha256 같음: `suyoung_3d_am_benchmark.py` `76d0cf3a…` · `suyoung_3d_stage4_dev.py` `3556aa8f…` · `additives.py` `e2278250…` · `suyoung_3d_wave1g.py` `2ed364ec…`.
- 바뀐 파일 (바탕 `516f5b264` 부터) = 도구 (279 줄 더함 · 25 줄 지움) · 시험 (420 줄 더함 · 0 줄 지움) · 등록 (2 줄 더함 · 0 줄 지움 · A-8) · 이 폴더 (README · 스크립트 둘 · 출력 둘) · 요청서뿐.  `docs/data/` 변경 0.
- 지난 리뷰 핀 `e61f54f08` 부터 바탕까지 `scripts/` 변경 = 다른 트랙의 설명 글 세 줄 (`c933f4971` · `delarrard_3d.py` 모듈 설명 · `nested_cv_sat.py` · `porosity_physics_regression.py` 주석 · 참조 경로만 · 실행 코드 무변경) · `docs/data/` 변경 = 코팅 C-0 README 보충 (`bd4729032` · 15 줄 더함) — 이 요청 밖.  등록 파일은 그 사이 무변경.
- v0.5 7 줄 manifest (블록이 만들 것): 생산자 3 · 1G 도구 = 위 값 · 도구 `d073bc51…` · 봉인 t16 `bf77851d…` (s101) · `5b82d2e6…` (s202) — v0.4 manifest 와 도구 한 줄만 다르다.

## 9. 남긴 것 · 한계

- 저장 자릿수 규칙 = 등록 관문 칸 아홉 + 관통 · 수렴 행 (4 · 5 · 6) 에만.  생산자가 반올림해 쓰는 다른 칸 (`z_after_load_box` · `z_at_target_box` 6 · `dx_um` 5 · `floor_plane_box` 6 · `voxel_load.dx_um` 6 …) 에는 일반 규칙만 — 거기서는 원문 ↔ float 판정이 갈리지 않는다 (§3) · 그 칸들의 자릿수 규칙은 시험 고정물 (반올림하지 않은 높이) 과 맞지 않아 이번에 걸지 않았다.
- `0e-99999999999999999999` 처럼 십진 범위를 넘는 지수로 쓴 0 은 값이 0 이어도 로더가 거부한다 (`json_decimal_out_of_range` · v0.4 규칙 그대로) — 생산자는 `0.0` 으로 쓴다.
- API: 원문 검사를 못 넘은 기록의 짝은 동결 함수를 부르지 않으므로 다른 기술 사유 (수신 검증 등) 는 그 짝에 붙지 않는다 (CLI 에서 거부된 파일과 같은 꼴) · 그 짝은 상태 파일을 읽지 않아 `check_scope = PARTIAL_NPZ_NOT_CHECKED`.  `float32` 같은 NumPy 실수는 그 float64 값으로 읽는다.
- `PARTIAL_NPZ_NOT_CHECKED` 설명 = Codex 판정문 Q1 문안: "평가 원본이 빠지면 해당 짝의 상태 검사를 건너뛴다. 재계산본만 거부한 경우 봉인본으로 검사를 계속하되 결속 실패로 두 관문 모두 TECH 처리한다." (재계산만 거부 = `check_scope FULL`).
- 12c 재계산에 `w1h_window` 가 없으면 v0.4 처럼 읽는다 (봉인 Stage 1 t16 과 시험 고정물에 그 기록이 없다 · 창 양 끝 · 16 오프셋은 봉인 t16 과 칸마다 대조) · 있으면 규칙 이름을 본다.
- 출력 쓰기 실패 = rc 2 · 이미 있던 같은 경로의 옛 파일은 지우지 않는다 (A-6 · A-7 · A-8 = 실행마다 새 폴더 `post_v05/`).  stdout · stderr 가 함께 깨지면 아무 기록도 남지 않고 rc 2 만 남는다.
- 무거운 시험은 Python 3.11.18 에서 한 번.  실제 14c 상태 파일 · GPU / CUDA · 서버 블록 v0.5 (리포 밖) = [미확인] · VRAM 문구 (W1HPA-P201) · Windows 이식 (W1HPC-P203) = 지난 처분 그대로.
