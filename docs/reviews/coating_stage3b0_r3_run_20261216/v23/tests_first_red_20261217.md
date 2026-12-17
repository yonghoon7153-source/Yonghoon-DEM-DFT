# 코팅 3B-0 r3 도구 v2.3 — 시험 먼저 적색 기록 (2026-12-17 · DEVELOPMENT_DATA_ONLY · 판정 아님)

- 근거: v2.2 독립 재확인 (12-17 · 대상 = v2.2 도구 sha256 `1ba3292b…8ced1` · 보고 = `docs/reviews/coating_stage3b0_r3_run_20261216/v22/recheck_20261217/REPORT.md`) 의 새 지적 RC2-01 · RC2-02 · RC2-04 (본 세션 원장 이름 R3R2-P201 · P202 · P301).  범위 = 본 세션이 맡긴 지시 — v2.3 에서 P201 (신호로 끊긴 마지막 투영 호출) · P202 (안전한 두 규칙만) · P301 (시험 공백 셋) 을 고치고, R3R2-P203 (RC2-03 · 원인 기록 없이 합만 비유한) · N3 · N7 · B5 · `adhesion.T_coh` 는 고치지 않는다 (README §15 알려진 한계).
- 이 기록은 **시험 파일만 바꾼 커밋** (도구 · 생성기 · 실행기 · 블록 · 등록 0 줄) 에서 옛 도구 v2.2 로 새 시험을 돌린 결과다.  v2.2 지문: 도구 sha256 `1ba3292b7f69…e8ced1` · 실행기 sha256 `05cd57c57875…43670e` · 블록 sha256 `3f03ccc2cf5a…3a30f0` · 생성기 sha256 `0899f7bcb2d5…b955fe` · 시험 (바꾸기 전) sha256 `b870aa59e7a8…a87cd`.
- 환경: 이 컨테이너 Python 3.13.18 · NumPy 2.5.3 · 서버 접속 0 · 실제 제출 0 · 새 시험은 MPM 적분 0 (실제 관측기 `R3Observer` 를 가짜 투영 · 작은 단계표 (PINCH 3 · DWELL 2 · RELEASE 3 · HOLD_FREE 2) 로 부름 · 신호는 프로세스 안에서 `TerminationSignal` 을 raise — OS 신호 0).
- 바꾼 옛 시험 0 · 새 도우미만 더함 (§3).

명령 (리포 루트 · 스레드 1):

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3
```

결과: **95 개 돌림** = 옛 89 + 새 6 · 통과 89 (옛 가벼운 시험 88 + 새 test_94) · 건너뜀 1 (무거운 test_39) · **실패 시험 함수 5 개 = 새 test_89 – test_93 (하위 실패 23 건)** · 오류 0 · 67.5 s (벽시계 67.8 s).  새 열만 (`TestR3V23SignalCut` · `TestR3V23PerDiskLeaves` · `TestR3V23LeafGaps`) = 6 돌림 · 하위 실패 23 · 0.6 s.

## 1. 새 시험 — v2.2 에서 실패한 이유

| 시험 | 항목 | 하위 실패 | v2.2 실제 | 기대 (v2.3) |
|---|---|---:|---|---|
| test_89 | P201 (재확인 RC2-01) 합성 영수증 — 예외 = `TerminationSignal` (또는 `KeyboardInterrupt`) · 코어 결과 없음 · 실행 기록 원인 `SIGNAL` · R7 마지막 호출 = RELEASE 단계 걸음 5 (전역 61,645) | 8 | TECH_TOOL · `FIX_TOOL_NEW_PIN`: S3 외톨이 `j_bn` (`STEP_CHAIN_NO_W_B` · `STEP_CHAIN_NO_W_BLADE`) · S4 `j_bn` + `W_b` (`…NO_W_BLADE`) · S5 온 사슬 + 관측 합 0.0 (`W_BLADE_NONFINITE_BUT_OBSERVED_SUM_FINITE`) · 외톨이 `K_before` +inf (`…NO_W_BLADE`) · 외톨이 `w_blade` +inf + 관측 합 유한 (`…OBSERVED_SUM_FINITE`) · 실제 호출 수 없는 보고 (마지막 기록 걸음 61,645 의 외톨이 `j_bn` · 앞 걸음 61,643 의 `K_after` 사슬은 읽음) · `KeyboardInterrupt` + 외톨이 `j_bn` · PINCH `ulp_ratio_at_max` 기록 (최대 위치 = 잘린 걸음 54,962 · `k_before_at_max` 0.0 · `OBSERVER_RECORD_AT_NON_VALUE_LEAF`) | TECH_RESOURCE · 모순 사유 0 · `RERUN_ONCE` |
| test_90 | P201 실제 관측기 (가짜 투영 10 호출 · 호출 2 에서 신호) | 4 | 자기 기록 ↔ 자기 보고 (신호 예외 · 코어 결과 없음) = S3 (`j_bn` 기록 뒤) [`…NO_W_B`, `…NO_W_BLADE`] · S4 (`W_b` 기록 뒤) [`…NO_W_BLADE`] · S5 (`w_blade` 기록 뒤 · 합 갱신 전) [`…OBSERVED_SUM_FINITE`] · 최대 갱신 도중 (`float(W_b)` 에서 신호 · `k_before_at_max` 0.0 은 이미 씀 · 호출 1 의 ULP 비 +inf 남음 · 재확인 '변형') [`OBSERVER_RECORD_AT_NON_VALUE_LEAF`] | [] (같은 기록을 예외 없음 · 커널 `ArithmeticError` 로 주면 v2.2 사유 그대로 — 이 하위 단언은 첫 단언에서 멈춰 v2.2 에서는 닿지 않음) |
| test_91 | P201 묶음 꼴 (재확인 `cx_v22_rc01_suite`) — R7 시도 1 = 신호 영수증 · 다른 여덟 팔 깨끗 | 2 | 외톨이 `j_bn` · 온 사슬 + 관측 합 유한 둘 다: R7 TECH_TOOL · `FIX_TOOL_NEW_PIN` (묶음 `3B0_R3_TECH_HOLD`) | `3B0_R3_TECH_HOLD` · R7 TECH_RESOURCE · `RERUN_ONCE` · 나머지 여덟 OK · 요약 검증 통과 · `--verify-out` rc 0 · 같은 환경 다시 허락 (시도 2) |
| test_92 | P202 (재확인 RC2-02) 원판별 반환 잎 | 8 | TECH_ARM (두 판 = 결정론 FAIL 로 가는 길): ATTACHED 원판 0 의 core `separation_ke` · core `separation_time` · r2 `separation_ke` · r2 `separation_time` · SEPARATED 원판 2 의 `separation_time` NaN 과 그 기록 · 단위: DOMAIN_EXIT 원판 3 · UNOBSERVED 원판 4 의 `separation_ke` · r2 `separation_time` 기록 = [] · 코어 결과 없는 예외 영수증 (기록기 실제 실행 · `L_c_theta_total` NaN → 후처리 `TypeError`) + `separation_time` 기록 = TECH_ARM | TECH_TOOL (`…:RETURN_RECORD_AT_UNSEPARATED_DISK_LEAF` · `…:RETURN_RECORD_AT_FINITE_ONLY_LEAF`) · 두 번 = FAIL 아님 · 단위 = [사유 하나] · 코어 결과 없어도 `separation_time` (경로만으로) |
| test_93 | P202 묶음 꼴 (재확인 `cx_v22_chain` C2) — R7 core `separation_ke` · R3 r2 `separation_time` (ATTACHED 원판 0) 시도 1 · 2 | 1 | `3B0_R3_HOLD` (`GATE_FAIL_L`) | `3B0_R3_TECH_HOLD` · 두 팔 TECH_TOOL · 요약 검증 통과 · `--verify-out` rc 2 |

## 2. v2.2 에서 통과한 새 하위 (대조 · 지킴 — 반례 아님)

- test_89 '그대로 TECH-도구' 12 (v2.3 에서도 같아야 함 = 면제의 경계): 마지막 호출 하나 앞 걸음의 외톨이 `j_bn` (실제 호출 수 61,646) · 마지막 호출의 `j_bn` + `w_blade` (`W_b` 없음 = 한 호출 사슬의 앞부분이 아님) · 앞 걸음 `w_blade` NaN 사슬 + 관측 합 유한 · 커널 `ArithmeticError` (신호 아님) + 외톨이 `j_bn` · 관측기 밖 `MemoryError` (신호 아님 · 마지막 `on_step` 은 끝남) + 외톨이 `j_bn` · PINCH ULP 비 기록인데 최대 위치 = 앞 걸음 2 · 최대 걸음 = 잘린 걸음인데 `max_at_phase_step` 없음 · KE 비 기록 (상태 `NOT_REACHED` · 비와 상태는 같이 씀) · B4 HOLD_FREE `max_at_phase_step` · B3 `domain_exit_info` · DWELL 창 첫 걸음 (3,340) 의 `j_bn` 사슬 + 관측 `P_dwell` 유한 (`DWELL_WINDOW_IMPULSE_BUT_P_DWELL_FINITE` · 관측기는 기록 전에 `dwell_ps` 에 넣음) · 코어 결과 옆의 신호 예외 기록 (모든 걸음이 끝남) + 외톨이 HOLD_FREE `j_bt`.
- test_92: 단위 대조 (SEPARATED 원판의 저장 null `separation_ke` 와 그 기록 = []) · 경계 (코어 결과 없는 예외 영수증 + `separation_ke` 기록 = TECH_ARM — 범주를 모름 · §15-5 알려진 한계) · 대조 둘 (SEPARATED 원판 `separation_com_v[0]` NaN · `separation_ke` NaN = TECH_ARM · 두 판 결정론 FAIL).
- test_94 (함수 전체 · P301 = 재확인 RC2-04 의 시험 공백 셋 · 도구 동작은 v2.2 부터 맞음): M14 대조 = 실제 관측기의 `ratio_max_b` +inf (w 1e-15 · 에너지 눈금 5e-324 · `la_b_ratio` 넘침) 과 그 기록 = 잎 참 · [] · M15 = HOLD_FREE (양수 `j_bn` 0) `max_jbn` NaN 기록 = [`OBSERVER_RECORD_AT_NON_VALUE_LEAF`] · PINCH 대조 = [] · M17 = DWELL 호출 3,339 (창 첫 걸음 3,340 전) 의 `P_dwell` 기록 = 잎 거짓 · [`…NON_VALUE_LEAF`] · 3,340 = 참 · [].

## 3. 새 도우미 (시험 파일)

- `_v23_signal_ex` (raise 한 `TerminationSignal` · `KeyboardInterrupt` 를 팔 실행기처럼 `attribute_exception(…, core_returned=False)` 로 기록) · `_v23_kernel_ex` (잠긴 코어의 RELEASE 예외 기록 · 신호 아님) · `_v23_exc_receipt` (코어 결과 없는 예외 영수증 + 최소 관측 + 실행 기록 · 원인 = 상태에서) · `_v23_phase_max` · `_v23_obs_rec` · `_SigFloat` (`float()` 에서 신호를 내는 float) · `_v23_real_obs` (실제 관측기 · 호출 2 에서 지정한 기록 뒤 신호 · 최대 갱신 꼴) · `_v23_attached` (원판 하나를 ATTACHED 로 · 커널처럼 분리 · 이탈 칸 None).
- 실제 관측기 신호 자리 = 감싸개 `_nf` 를 바꿔 지정한 칸의 기록 뒤에 raise (처리기가 다음 검사점에서 도는 꼴) · 최대 갱신 꼴 = `blade_work_step` 이 호출 2 에서 `_SigFloat` 를 돌려 `st["w_b_at_max"] = float(w_b)` 에서 raise.
