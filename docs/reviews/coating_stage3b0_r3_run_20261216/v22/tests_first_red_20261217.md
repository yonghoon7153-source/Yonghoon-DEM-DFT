# 코팅 3B-0 r3 도구 v2.2 — 시험 먼저 적색 기록 (2026-12-17 · DEVELOPMENT_DATA_ONLY · 판정 아님)

- 근거: v2.1 독립 재확인 (12-17 · 대상 `179fc7297` · 보고 = 리포 밖 `<scratch>/coat_v21_recheck_out/REPORT.md`) 의 새 지적 N1 (P1) · N2 (P2) · N3–N7 (P3).  범위 = 본 세션이 맡긴 지시 — v2.2 에서 N1 (i)–(iv) · N2 (+ (e) 안내) · N4 · N5 · N6 을 고치고 N3 · N7 · B5 · B3 의 `adhesion.T_coh` · v2.1 §13-6 한계는 고치지 않는다 (README §14 알려진 한계).
- 이 기록은 **시험 파일만 바꾼 커밋** (도구 · 생성기 · 실행기 · 블록 · 등록 0 줄) 에서 옛 도구 v2.1 로 새 시험을 돌린 결과다.  v2.1 지문: 도구 sha256 `22ca8ce1aca4…d7cd9f` · 실행기 sha256 `8b2793d3b80d…111754` · 블록 sha256 `9e811b8aa4d7…dad2da` · 생성기 sha256 `0899f7bcb2d5…955fe` · 시험 (바꾸기 전) sha256 `14fad4a92917…0a1987`.
- 환경: 이 컨테이너 Python 3.13.18 · NumPy 2.5.3 · 서버 접속 0 · 실제 제출 0 · 새 시험은 MPM 적분 0 (`--run` 을 부르는 하위는 워커를 대역으로 바꿈 · 기록기 둘은 기존 가짜 코어 `_fake_core_factory`).

명령 (리포 루트 · 스레드 1):

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3
```

결과: **89 개 돌림** = 옛 79 + 새 10 · 통과 79 (옛 가벼운 시험 78 + 새 test_87) · 건너뜀 1 (무거운 test_39) · **실패 시험 함수 9 개 = 새 test_79 – test_86 · test_88 (하위 실패 55 건)** · 오류 0 · 73 s.

## 1. 새 시험 — v2.1 에서 실패한 이유

| 시험 | 항목 | 하위 실패 | v2.1 실제 | 기대 (v2.2) |
|---|---|---:|---|---|
| test_79 | N1 (i) `w_blade` 기록 ↔ 합 (재확인 B1a · B1b) | 8 | 기록이 만드는 합의 결측을 안 봄 → TECH_ARM (두 번 = 결정론 FAIL 로 가는 증거): B1a 외톨이 `w_blade` NaN (PINCH 9) + 관측 · 커널 합 유한 · B1b 같은 +inf · `K_after` 사슬 + 커널 합 null + 관측 합 유한 · `K_after` 사슬 + 관측 합 NaN + 커널 합 유한 · 커널 `sum_pos_blade` · `cum_D_c` 만 NaN (`sum_pos_subproj` 유한) · 커널 `sum_pos_blade` · `sum_pos_subproj` 만 NaN (`cum_D_c` 유한) · 다른 걸음 (5) 에 자리 기록된 `on_step` MemoryError + 걸음 9 사슬 + 관측 합 유한 (= TECH_RESOURCE) · 코어 예외 영수증 (코어 결과 없음) + 관측 합 0.0 + `w_blade` NaN | TECH_TOOL (`NONFINITE_RECORD_CONTRADICTS_RECEIPT:W_BLADE_NONFINITE_BUT_KERNEL_SUM_FINITE` · `…:W_BLADE_NONFINITE_BUT_OBSERVED_SUM_FINITE`) · 두 번 = FAIL 아님 |
| test_80 | N1 (ii) 한 투영 호출의 기록 사슬 (재확인 B1c · B2a · B2b) | 8 | 사슬을 안 봄 → TECH_ARM: B1c 외톨이 `K_before` (PINCH 9) · B2a 외톨이 RELEASE `j_bn` (단계 걸음 5) · B2b 외톨이 HOLD_FREE `j_bt` (단계 걸음 3) · RELEASE `j_bn` + `w_blade` (W_b 없음) · 외톨이 RELEASE `W_b` +inf · 재확인 H5 글자 그대로 (외톨이 DWELL 창 `j_bn` + 코어 · 관측 `P_dwell` NaN · 합 유한) · 다른 걸음 (61646) 에 자리 기록된 'before' MemoryError + 외톨이 `j_bn` 61645 (= TECH_RESOURCE) · 상한 5,000 목록에서 앞 두 줄을 뺀 목록 (끝 걸음 [`K_before` · `K_after`]) → `record_receipt_problems` = [] | TECH_TOOL (`…:STEP_CHAIN_NO_W_B` · `…:STEP_CHAIN_NO_W_BLADE`) · 두 번 = FAIL 아님 · 상한 안 목록 = `[STEP_CHAIN_NO_W_BLADE]` |
| test_81 | N1 (iii) 관측 기록이 가리키는 잎 (재확인 B4) | 7 | 저장 null 이기만 하면 받음 → TECH_ARM (센 MemoryError 가 있으면 TECH_RESOURCE): HOLD_FREE `max_at_phase_step` · PINCH `ulp_ratio_at_max` (최대 위치의 K_before = 0) · RELEASE `ulp_ratio_at_max` (그 단계 최대 없음) · HOLD_FREE `k_before_at_max` (최대 없음) · KE 비 (코어 틀 못 찾음 = 계산 안 함) · 같은 + 센 MemoryError · DWELL `n_mass_nodes_at_max` + 센 MemoryError | TECH_TOOL (`…:OBSERVER_RECORD_AT_NON_VALUE_LEAF`) · 두 번 = FAIL 아님 |
| test_82 | N1 (iv) 반환 기록이 가리키는 잎 (재확인 B3) | 5 | 정상 null 목록이면 받음 → TECH_ARM: core `domain_exit_info` · r2 `domain_exit_info` · core `per_disk_separation[3].exit_step` · `per_disk_separation[0].exit_phase` · 코어 결과 없는 r2 후처리 예외 영수증 (기록기 실제 실행) 에 `domain_exit_info` 기록을 덧붙임 | TECH_TOOL (`…:RETURN_RECORD_AT_NON_FLOAT_LEAF`) — 코어 결과 없는 영수증에서도 |
| test_83 | N2 (재확인 (e)) | 6 | 아홉 첫 판 = 옛 핀 (R1 TECH_TOOL `FIX_TOOL_NEW_PIN`) · 지금 = 고친 핀 + 새 소프트웨어 열쇠에서: `env_change_allowed_now` = (True, []) · `--env-change-check` rc 0 `ENV_CHANGE_ALLOWED max_attempts_in_pin=0` · `run_attempt_problems(…, 2, "module_upgrade")` = [] · `--run --attempt 2 --env-change-reason module_upgrade` rc 0 · 워커 (대역) 9 번 · `rerun_allowed` 힌트 `--env-change-check` · `--rerun-check` 첫 줄 `RERUN_REFUSED reason=RERUN_ENV_DIFFERS hint=--env-change-check` | 일 전에 거부: 사유 하나 `FIRST_RUN_PIN_NOT_CURRENT` + 안내 (가) · (나) · rc 2 · 워커 0 · `attempt_2` 폴더 0 · 요약 0 · 한 팔 재시도 = `RERUN_ENV_DIFFERS` + 힌트 `RERUN_IN_LAST_SOFTWARE_ENV` + 안내 |
| test_84 | N4 | 9 | `$` 가 끝 줄바꿈 앞에서도 맞음: `_NORMAL_NULL_RE` 다섯 모두 · `normal_null("domain_exit_info\n")` = True · 코어 키 `"domain_exit_info\n": null` = OK · 기록기 (가짜 코어) 가 실제로 낸 r2 L215 `non-finite jn` · r2 L347 `invalid per-disk input at disk 0` 메시지 끝에 줄바꿈 = TECH_ARM (파생으로 읽힘) | `\Z` → 매치 없음 · False · TECH_TOOL (`NULL_SOURCE_UNKNOWN:domain_exit_info\n` · `EXCEPTION_DERIVED_FLAG_NOT_REPRODUCED`) |
| test_85 | N5 | 8 | 정수 값 float 를 받음 = OK: `per_phase.PINCH.{max_at_phase_step · max_at_step · n_mass_nodes_at_max · calls · n_jbn_positive}` · `real_projection_calls` · `extra_observation_calls` · `calls_by_phase.PINCH` | TECH_TOOL (`OBSERVER_INT_TYPE:<자리>`) |
| test_86 | N6 (해석 (c) 표지) | 3 | 요약 JSON 팔 항목에 표지 없음: 재확인 사례 c (R7 TECH_ARM → 다른 소프트웨어 열쇠에서 FAIL = HOLD) · 같은 + R1 벽시계 한도 (TECH 요약) · 유효한 아홉 팔 환경 교체 아래 첫 판 FAIL | 팔 항목 `env_notes` = [`RERUN_ENV_DIFFERS_FAIL_STANDS`, `SOFTWARE_KEY_DIFFERS_FROM_SUITE_FAIL_STANDS`] (둘 다) · [`FIRST_RUN_FAIL_STANDS`] · 요약 검증 통과 · `--verify-out` rc 0 |
| test_88 | N1 묶음 꼴 | 1 | R7 외톨이 `w_blade` (B1a) · R3 관측 기록 `per_phase.HOLD_FREE.max_at_phase_step` (B4) · R8 코어 기록 `domain_exit_info` (B3) 를 시도 1 · 2 에 = `3B0_R3_HOLD` | `3B0_R3_TECH_HOLD` · 세 팔 TECH_TOOL · 요약 검증 통과 · `--verify-out` rc 2 |

## 2. v2.1 에서 통과한 새 하위 (대조 · 지킴 — 반례 아님)

- test_79: H7 (`W_b` +inf · `w_blade` −inf · 유한 합 · max(−inf, 0) = 0) · `K_before` +inf → `w_blade` −inf + `cum_D_c` +inf · H3 (`K_after` 사슬 + null 합) · RELEASE `j_bn` 사슬 + null 합 = TECH_ARM · 두 번 = 결정론 FAIL · 사슬 걸음 자체 (9) 에 자리 기록된 `on_step` MemoryError + 관측 합 유한 = TECH_RESOURCE · 코어 예외 영수증 (최소 관측 · 합 칸 없음) + `K_after` 사슬 = TECH_ARM.
- test_80: RELEASE 온 사슬 + null 합 = TECH_ARM (두 번 = FAIL) · 그 걸음에 자리 기록된 'before' MemoryError + 외톨이 `j_bn` = TECH_RESOURCE · 그 걸음 `on_step` MemoryError + `j_bn` · `W_b` = TECH_RESOURCE · 그 걸음 'after' ValueError + 외톨이 `j_bn` = TECH_TOOL (관측 내부 오류 자기 카운터 · 모순 사유 0) · 자리 없이 센 MemoryError = TECH_RESOURCE · 상한 5,000 목록 그대로 = [] · **실제 관측기** (가짜 투영 10 호출 · NaN · ±inf · K 읽기 MemoryError) 자기 기록 12 줄 ↔ 자기 보고 = 모순 0.
- test_81: ULP 비 +inf (K_before 5e-324 · L-A 도 실패) = TECH_ARM (두 번 = FAIL) · KE 비 NaN (상태 OK) = TECH_ARM · 센 MemoryError + PINCH `ulp_ratio_at_max` 기록 = TECH_RESOURCE.
- test_82: 코어 결과 없는 r2 후처리 예외 영수증 그대로 = TECH_ARM · `adhesion.T_coh` 기록 = TECH_ARM (알려진 한계 · 대조).
- test_83: 설정 (R1 = TECH_TOOL · `FIX_TOOL_NEW_PIN`) · 마지막 소프트웨어 환경 (옛 환경) 에서 R1 다시 = 허락 (시도 2) · 대조: 지금 핀의 아홉 첫 판 (벽시계 한도) + 새 열쇠 = 허락 · 안내 키 없음 · rc 0 `ENV_CHANGE_ALLOWED max_attempts_in_pin=1`.
- test_84: 기록기가 낸 두 메시지 그대로 = TECH_ARM.
- test_85: 관측기 자기 보고 = OK.
- test_86: 깨끗한 아홉 = PASS · 어느 팔 항목에도 `env_notes` 없음.
- test_87 (함수 전체): H1 OK · H2 (`P_bar_W` 코어 · 관측 NaN) · H3 · H5′ (DWELL 창 `j_bn` 사슬 + `P_dwell` NaN + null 합) · H6 (RELEASE `j_bn` 사슬 + null 합) · H7 = TECH_ARM · 두 번 = 결정론 FAIL · DWELL 끝 KE 틀 읽기 MemoryError (자리 없이 셈) = TECH_RESOURCE · 벽시계 한도 (실행 기록만) = TECH_RESOURCE — 모순 사유 0.

## 3. 바꾼 옛 시험 (여섯 함수 · 모두 v2.1 에서 통과 — 새 시험을 넣기 전 같은 명령 79 개 OK · 건너뜀 1 · 80 s)

v2.2 는 한 투영 호출의 원인 → 결과 사슬 (`j` → `W_b` → `w_blade` · `K` → `w_blade` · `w_blade` NaN / +inf → 관측 · 커널 합 null) 을 영수증과 대조한다.  옛 시험의 '정직한 꼴' 입력 가운데 관측기가 낼 수 없는 짝 (외톨이 `K_after` · `j_bn` · `w_blade` 기록 · `cum_D_c` 가 유한한 null 합) 을 정직한 사슬로 바꿨다.  **기대값 (부류 · 사유) 은 한 글자도 안 바꿈.**

- test_26: PINCH 걸음 500 외톨이 `w_blade` NaN (커널 합 유한) → `K_after` 사슬 + null 합 (TECH_ARM 그대로).
- test_30: 하중 비교 고리의 외톨이 PINCH `j_bn` → `j_bn` 사슬 + null 합 · `k_nan` 이 `cum_D_c` 도 null (`cum_D_c -= w_proj`).
- test_53: DWELL 창 하위 넷 (창 밖 + 1 ULP · 창 안 + `P_dwell` NaN · 창 밖 무편집 · agy P1-04a) 의 외톨이 `j_bn` → DWELL 사슬 + null 합 · `k_nan` 같은 고침 · `pinch_load_field_pinch_nan_receipt` · `pinch_nan_control` 의 외톨이 `j_bn` → 사슬 + null 합.
- test_65: 코어 예외 영수증의 외톨이 `K_after` → `K_after` 사슬.
- test_71: 대조 둘 (DWELL 3339 · 모두 나간 뒤 RELEASE 91,964) → 사슬 + null 합.
- test_72: 대조 셋 (DWELL 창 + `P_dwell` NaN · PINCH `j_bn` + `I_pinch` NaN · 센 MemoryError + DWELL 창) → 사슬 + null 합 (`with_null_sums`).

새 도우미 (시험 파일): `null_blade_sums` (커널 `sum_pos_blade` · `sum_pos_subproj` · `cum_D_c` = NaN) · `chain_step` (한 호출의 정직한 기록 사슬) · `_r7_dwell_chain`.
