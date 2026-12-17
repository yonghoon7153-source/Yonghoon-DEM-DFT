# 코팅 3B-0 r3 도구 v2.1 — 시험 먼저 적색 기록 (2026-12-17 · DEVELOPMENT_DATA_ONLY · 판정 아님)

- 근거: 독립 사전 공격 `docs/reviews/coating_stage3b0_r3_v2_preattack_20261217/REPORT.md` (P1 1 · P2 2 · P3 6) · 1저자 12-17 처분 (권고대로) = v2.1 에서 `R3PA-P101` · `P201` · `P202` · `P301` · `P303` · `P306` 을 고치고 `P302` · `P304` · `P305` 는 고치지 않는다 (README §13 알려진 한계).
- 이 기록은 **시험 파일만 바꾼 커밋** (도구 · 생성기 · 실행기 · 블록 · 등록 0 줄) 에서 옛 도구 v2 로 새 시험을 돌린 결과다.  v2 지문: 도구 sha256 `839367a18b3e…8268` · 실행기 sha256 `9839c217c960…389b1f` · 생성기 sha256 `0899f7bcb2d5…955fe`.
- 환경: 이 컨테이너 Python 3.13.18 · NumPy 2.5.3 (README §12-5 의 컨테이너 3.11.18 · 2.4.6 과 다름) · 서버 접속 0 · 실제 제출 0 (가짜 Slurm 만) · 실제 MPM 적분 = 기존 시험의 연기 (s202 · s101) 뿐 · 새 시험은 적분 0 (`--run` 을 부르는 하위는 워커를 대역으로 바꿈).

명령 (리포 루트):

```bash
S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3
```

결과: **79 개 돌림** = 옛 71 + 새 8 · 통과 70 (옛 가벼운 시험 전부) · 건너뜀 1 (무거운 test_39) · **실패 시험 함수 8 개 = 새 시험 전부 (하위 실패 38 건)** · 오류 0 · 67 s.

## 1. 새 시험 (test_71 – test_78) — v2 에서 실패한 이유

| 시험 | 항목 | 하위 실패 | v2 실제 | 기대 (v2.1) |
|---|---|---:|---|---|
| test_71 | R3PA-P101 (단계 기록) | 8 | 단계 기록의 꼴만 보고 자리는 안 봄 → 8 꼴 모두 TECH_ARM (두 번 = 결정론적 FAIL 로 가는 증거): DWELL 단계 3340 을 PINCH 걸음 3 에 적음 (C04a) · 표에 없는 단계 `NOT_A_PHASE` (C04b) · 읽는 자리 여섯 밖 이름 `no_such_field` (C04c) · 단계 길이 밖 + 계획 걸음 밖 (C04d) · PINCH 길이 + 1 (C04e) · 앞 공백 `" PINCH"` (C06) · RELEASE 걸음 = 시작 + 단계 걸음 (하나 넘침) · 일곱 원판이 걸음 91,964 에 다 나간 뒤 HOLD_FREE 걸음 91,965 기록 | TECH_TOOL (`NONFINITE_RECORD_CONTRADICTS_RECEIPT:STEP_*`) · 두 번 = FAIL 아님 |
| test_72 | R3PA-P101 (반환 · 관측 기록) | 9 | 반환 · 관측 기록이 가리키는 저장 값을 안 봄 → TECH_ARM: 코어가 낸 적 없는 키 · 저장 값이 유한한 `P_bar_W` · 저장 값 0 인 `n_attached` · 관측이 낸 적 없는 키 · 관측 값이 유한한 `loads_observed.P_bar_W` · r2 기록 `P_dwell` (저장 값 유한) · DWELL 평균 창 안 `j_bn` 기록 + 관측 `P_dwell` 유한 · PINCH `j_bn` 기록 + 관측 `I_pinch` 유한 · 감싸개 두 반환 자리 밖 사이트 `other:helper` | TECH_TOOL (`…:CORE_RETURN_VALUE_NOT_NULL` · `R2_RETURN_VALUE_NOT_NULL` · `OBSERVER_VALUE_NOT_NULL` · `DWELL_WINDOW_IMPULSE_BUT_P_DWELL_FINITE` · `PINCH_IMPULSE_BUT_I_PINCH_FINITE` · `SITE_NOT_AN_ARM_SANITIZER`) · 두 번 = FAIL 아님 |
| test_73 | R3PA-P101 (묶음 꼴) | 2 | C04f (R7 시도 1 · 2 에 같은 엉뚱한 기록) · C10s (R3 `P_bar_W` · R8 `n_attached` 기록을 시도 1 · 2 에) = `3B0_R3_HOLD` (결정론적 관문 FAIL) · `--verify-out` rc 0 | `3B0_R3_TECH_HOLD` · 그 팔 TECH_TOOL · 요약 검증 통과 · `--verify-out` rc 2 |
| test_74 | R3PA-P201 | 2 | 관측기 `on_step` 안 MemoryError (행의 노드 수 셈) = 카운터만 +1 · 걸음 · 단계 · 자리 기록 없음 (`extra_call_failures` = []) · 그 상태의 영수증 = TECH_TOOL (`EXTRA_CALL_FAILURES_INVALID` · 행 대조) | 기록 `{step 7, PINCH, 7, which on_step, MemoryError}` · TECH_RESOURCE · `RERUN_ONCE` · 같은 핀 재시도 허용 (시도 2) |
| test_75 | R3PA-P202 | 7 | E1 (TIME_LIMIT 첫 판 9 · 팔마다 다른 소프트웨어 열쇠로 홀로 재시도) · E2 (TECH_ARM 첫 판 9 · 같은 꼴) = `3B0_R3_PASS` · E5 의 서 있는 FAIL 에 환경 표지 없음 · `rerun_allowed` · `--run` 지킴 (`run_attempt_problems`) · `--rerun-check` (rc 0 · `RERUN_ALLOWED attempt=2`) · `--run --attempt 2` (rc 0 · 워커 호출) 가 지금 환경 ≠ 첫 판 환경에서도 허용 | E1 · E2 = `3B0_R3_TECH_HOLD` (팔마다 `RERUN_ENV_DIFFERS`) · E5 = FAIL 유지 + `rerun_env_note = RERUN_ENV_DIFFERS_FAIL_STANDS` · 지킴 넷 거부 (`RERUN_ENV_DIFFERS` · 힌트 `--env-change-check` · 폴더 · 워커 0) |
| test_76 | R3PA-P301 | 6 | `$` 가 끝 줄바꿈 앞에서도 맞음: 잡 번호 `"123\n"` = OK · 환경 교체 사유 `"module_upgrade\n"` = OK · `--run` 사유 꼴 통과 · 기록 사이트 `"core_return\n"` 꼴 통과 · `_is_hex64("a"*64 + "\n")` = True · 폴더 `attempt_1\n` 을 시도 1 로 읽음 | 다섯 패턴 끝 = `\Z` → 모두 거부 (TECH_TOOL · `ENV_CHANGE_REASON_FORM` · `NONFINITE_RECORD_INVALID` · False · 매치 없음 · 읽지 않음) |
| test_77 | R3PA-P303 | 3 | 양의 행 `n_mass_nodes = True` · `step = 7.0` · `phase_step = 7.0` = OK | TECH_TOOL (`CROSSCHECK:positive_rows_consistent:ROW_INT_TYPE`) |
| test_78 | R3PA-P306 | 1 | `--run --arms <id>,<id>` = rc 0 · 같은 팔 워커 두 번 · 출력 폴더 생성 | rc 2 · 워커 0 · 폴더 0 · "more than once" |

## 2. v2 에서 통과한 새 하위 (대조 · 지킴 — 반례 아님)

- test_71: DWELL 평균 창 밖 (단계 걸음 3339) 기록 = TECH_ARM · 두 번 = 결정론적 FAIL · 모두 나간 뒤 RELEASE 마지막 호출 걸음 91,964 기록 = TECH_ARM.
- test_72: 동결 가정 AST (코어 반환 사전 74 키 ↔ r2 자기 키 14 + `pin_info` 9 키 교집합 0 · `dict(res)` + `update` 한 번 · 첨자 저장 0 · 정제 호출 코어 1 · r2 1) · 코어 · 관측 `P_bar_W` 가 함께 NaN · DWELL 창 기록 + 코어 · 관측 `P_dwell` NaN · PINCH `j_bn` 기록 + 관측 `I_pinch` NaN (test_30 꼴) · MemoryError 를 센 관측기의 DWELL 창 기록 (= TECH_RESOURCE) · 실제 기록기 둘 (`kp_cur` NaN 완주 · `L_c_theta_total` NaN r2 후처리 TypeError) 에서 모순 사유 0.
- test_73: 깨끗한 9 팔 = PASS · `--verify-out` rc 0.
- test_74: 단계 호출 수 + 1 · 기록이 DWELL 걸음을 가리킴 = TECH_TOOL (v2 · v2.1 모두).
- test_75: 아홉 팔 환경 교체 (사유 · 같은 핀) = PASS · 같은 소프트웨어 열쇠 재시도 = PASS · E5 = FAIL · HOLD · 같은 열쇠의 재시도 허용 · 아홉 팔 교체 길 (`run_attempt_problems(…, "module_upgrade")` = []).
- test_77: 관측기 자기 행 = OK.

## 3. 바꾼 옛 시험 (세 곳 · 모두 v2 에서 통과 · `TestR3V2DerivedScope` · `RunRecord` · `Sequence` · `Forms` 4/4 · 5.9 s)

- test_53 하위 "DWELL NaN inside the window + the same edit": 창 안 DWELL 기록 옆에 **유한한** 관측 `P_dwell` 을 둔 영수증은 관측기가 만들 수 없는 짝이다 (창 평균이 NaN 이 된다 — 같은 시험 위쪽 `dwell_p(3340)` 이 그것을 본다).  v2.1 은 그 짝을 기록 ↔ 영수증 모순 (TECH_TOOL) 으로 가르므로, 하위는 정직한 꼴 (코어 · 관측 `P_dwell` 이 함께 NaN · 기대 TECH_ARM 그대로) 로 바꾸고 옛 꼴은 test_72 의 TOOL 사례로 옮겼다.
- `_v2_suite`: 재시도 허락을 묶음 첫 판의 환경 (기본 = 옛 합성 환경) 에서 묻도록 `env_record` 를 그 계산 동안만 바꿈 (v2 는 재시도 허락에서 환경을 안 봐 결과 그대로).
- test_59 하위 "old-pin TECH_TOOL, new-pin TIME_LIMIT": 실행기 하위 프로세스가 이 인터프리터의 환경에서 재시도를 묻으므로, 디스크의 시도들을 그 환경으로 적음 (기대값 그대로 · 시도 3 허용).

## 4. 보강 — 변이 6 회차가 드러낸 것 (test_74 하위 6 개 추가 · 시험 파일만 바꾼 커밋)

변이 6 회차 첫 실행 (v2.1 가드마다 변이 34 개 · README §13-5) 에서 살아남은 둘 = 시험이 그 줄을 못 봄: `on_step` 의 내부 오류 (MemoryError 아닌 예외) 자리 기록 · 줄 상한에 닿은 뒤 잃은 줄의 범위 (kept + dropped ∈ [count − 잃은 수, count]).  변이를 짜다 하나 더 찾음 — 구현 커밋의 `on_step` 면제가 **그 단계의 줄 수 · 최대 위치 대조를 통째로 뺐다** (상한 아래).  등록 먼저 가르기 3 은 "원인이 낸 기록이 아닌 대조는 그대로 댄다" 이고, `on_step` 실패 한 번이 잃는 줄은 많아야 그 걸음 하나다 (단계 수 · 합이 먼저 오르고 줄 쓰기 · 최대 갱신이 뒤).  그래서 잃은 줄 기록 하나가 설명하는 것은 그 단계의 빠진 줄 하나 · 그 단계에 남은 줄이 있으면 최대 위치는 있어야 한다.

명령 (리포 루트 · 구현 커밋의 도구 그대로):

```bash
S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3.TestR3V21ObserverOnStep
```

결과 (구현 커밋 도구): 1 개 돌림 · **하위 실패 2** · 0.3 s.

| 하위 (test_74) | 구현 커밋 도구 | 기대 |
|---|---|---|
| `on_step` 내부 오류 (`ValueError`) 도 자리 기록 · 그 영수증 = TECH_TOOL | 통과 | 같음 (변이 Y16 을 잡는 하위) |
| 단계 수 3 · 줄 2 · 잃은 줄 기록 1 = TECH_RESOURCE | 통과 | 같음 |
| 단계 수 3 · 줄 1 (둘 빠짐) · 기록 1 | **TECH_RESOURCE (실패)** | TECH_TOOL (`ROW_COUNT`) |
| 단계 수 2 · 줄 1 · 기록 1 · 최대 위치 없음 (남은 줄이 있는데) | **TECH_RESOURCE (실패)** | TECH_TOOL (`ROW_MAX_POSITION_MISSING`) |
| 줄 상한 · kept + dropped = count − 1 · 기록 1 = TECH_RESOURCE | 통과 | 같음 (변이 Y20 을 잡는 하위) |
| 줄 상한 · kept + dropped = count − 2 · 기록 1 = TECH_TOOL | 통과 | 같음 |

옛 하위 넷 (자리 기록 · 그 영수증 = TECH_RESOURCE · 호출 수 하나 많음 · 기록이 DWELL 걸음을 가리킴) 은 그대로 통과.

## 5. 보강 2 — 변이 6 회차 첫 전체 실행이 드러낸 것 (test_53 하위 3 · test_59 하위 1 · 시험 파일만 바꾼 커밋 · 어느 도구에서도 적색 아님)

첫 전체 실행 (변이 165 · 최종 도구 · 이 보강 전 시험 · `docs/reviews/coating_stage3b0_r3_run_20261216/mutation/mutation_results_round6_first_20261217.jsonl`) 에서 살아남은 둘 = **V04** · **V21** (v2 목록).  둘 다 시험의 합성 입력을 v2.1 대조가 먼저 잡아, 변이가 끈 v2 검사 하나를 시험이 가르지 못한 것이다 (도구 결함 아님 · v2 의 변이 4 회차 N07 · V06 · W19 와 같은 꼴).

- V04 (PINCH 비유한이 하중 칸 '없음 · 문자열 · bool' 을 면제 — 하중 칸 두 검사 끔): test_53 의 그 하위는 관측 `I_pinch` 가 유한한 채 PINCH `j_bn` 기록을 둔다 → v2.1 `PINCH_IMPULSE_BUT_I_PINCH_FINITE` 가 TECH_TOOL 을 낸다.
- V21 (외톨이 소프트웨어 환경 팔을 받음 — 묶음 단위 검사 끔): test_59 의 그 하위는 TECH_ARM 뒤 새 환경에서 다시 돈 팔이다 → v2.1 `RERUN_ENV_DIFFERS` 가 TECH_TOOL 을 낸다.

보강 = 그 검사만 볼 수 있는 입력 하나씩 (옛 하위는 그대로 둠 · 기대값은 같은 TECH_TOOL).

| 시험 | 새 하위 | 최종 도구 | v2 도구 | 변이 |
|---|---|---|---|---|
| test_53 | `pinch_load_field_pinch_nan_receipt` = 코어 · 관측기가 낼 수 있는 PINCH 비유한 영수증 (코어 · 관측 `I_pinch` NaN · 관측 `P_bar_W` 는 자기 유한값) + 코어 `P_bar_W` 없음 / `"CORRUPT"` / `True` → TECH_TOOL · 사유 `CORE_KEY_MISSING:P_bar_W` 또는 `LOAD_FIELD_TYPE:P_bar_W` · v2.1 모순 사유 없음 | 통과 | 통과 | V04 = 셋 모두 실패 (`TECH_ARM` ≠ `TECH_TOOL`) |
| test_59 | "one arm whose only run is in a new software environment (no rerun)" = 다시 돌리기 없이 첫 판만 새 소프트웨어 환경인 외톨이 팔 → TECH_TOOL (`SOFTWARE_KEY_DIFFERS_FROM_SUITE`) · 나머지 여덟 OK · 묶음 `3B0_R3_TECH_HOLD` | 통과 | 통과 | V21 = 실패 (`('OK', '3B0_R3_PASS')`) |

- v2 도구 확인 = 리포 밖 사본 (변이 하네스의 사본 꼴) 에 v2 의 드라이버 · 실행기 · 블록을 놓고 이 시험 파일로 `test_53` · `test_59` 를 돌림 (2 개 · OK · 2.4 s).
- 보강 뒤 변이 6 회차 전체 = 165 / 165 잡힘 (`docs/reviews/coating_stage3b0_r3_run_20261216/mutation/mutation_results_round6_20261217.jsonl` · README §13-5).
