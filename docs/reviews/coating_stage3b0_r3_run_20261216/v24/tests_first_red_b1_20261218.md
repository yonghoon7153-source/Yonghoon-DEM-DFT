# 코팅 3B-0 r3 도구 v2.4 묶음 1 — 시험 먼저 적색 기록 (2026-12-18 · DEVELOPMENT_DATA_ONLY · 판정 아님)

- 근거: Codex v2.3 판정 (`docs/reviews/codex_review_coat3b0r3_tool_v23_20261217.md` · V23-P101 · P102 · P106 · P201 · P202 · P301 · Q5 · Q6 · Q7) 과 비준된 v2.4 계획 (`docs/reviews/coating_stage3b0_r3_tool_v24_plan_20261218.md` · 1저자 12-18 *"v2.4 권고대로"* = §6 Q1–Q4 권고대로).  묶음 1 범위 = 계획의 A (환경 교체 자격) · D (회계 응답 정확 읽기) · F (요약 실행 칸 · 열쇠 칸 형식) · H (발사 전 열쇠 중지 줄) · G 의 두 경계 (L4188 · L4208).  묶음 2 몫 (P103 · P104 · P105 · R3R3-P201 · R3RC-P301 · R3FX-P301 · R3R2-P203 · L1407 · L2306 · IN_STEP · M55) 은 건드리지 않았다.
- 이 기록은 **시험 파일만 바꾼 커밋** (도구 · 생성기 · 실행기 · 블록 · 등록 0 줄) 에서 옛 도구 v2.3 으로 새 시험을 돌린 결과다.  v2.3 지문: 도구 sha256 `376d6dc41c17…c726a3` · 실행기 sha256 `aba6c31d573b…c8f179` · 블록 sha256 `cd3b9881d2ab…ec60f73` · 생성기 sha256 `0899f7bcb2d5…b955fe` · 시험 (바꾸기 전) sha256 `87742af09658…8e4423` → 바꾼 뒤 `dbacdc008f8d…1d18d3981` (6,052 줄).
- 환경: 이 컨테이너 Python 3.13.18 · NumPy 2.5.3 · threadpoolctl 3.8.0 · 서버 접속 0 · 실제 제출 0 (가짜 Slurm) · MPM 적분 0 (test_99 = 시험용 대역 코어 · 작은 단계표) · OS 신호 0.
- 돌린 자리: `git archive 7aa3fb519` 사본 (리포 밖) 에 이 커밋의 시험 파일만 넣음.

명령 (사본 루트 · 스레드 1):

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3
```

결과: **106 개 돌림** = 옛 95 + 새 11 (test_95 – test_105) · 건너뜀 1 (무거운 test_39) · **실패 시험 함수 12 개** (새 9 + 바꾼 옛 3) · 하위 실패 109 · 하위 오류 23 · 127.0 s (벽시계 2 m 7.5 s).  통과 = 옛 91 (+ 건너뜀 1) + 새 2 (test_99 · test_105).

## 1. 새 시험 — v2.3 에서 실패한 이유

| 시험 | 항목 | 하위 실패 (오류 포함) | v2.3 실제 | 기대 (v2.4) |
|---|---|---:|---|---|
| test_95 | A · V23-P101 (Codex `old_C_HOLD_no_TECH` · `old_TECH_TOOL_same_pin` + 첫 판 R3 FAIL 나머지 OK) × 새 R3 ∈ {OK · FAIL · TECH_ARM · TECH_RESOURCE · TECH_TOOL} | 15 / 15 | 허가 사유 `SUITE_NOT_TECH` · TECH_TOOL 첫 판은 허가 · 평가는 `ENV_CHANGE_*` 없이 판정 (PASS 가능) | 허가 거부 (`OLD_RUN_NOT_TECH` · `OLD_RUN_TECH_TOOL`) · 둘째 판 있는 팔 전부 TECH_TOOL `ENV_CHANGE_NOT_ELIGIBLE_<코드>` · 허가 → 기록 로드 → 평가 → `--evaluate-only` → 검증 · `--verify-out` → 정식 묶음 (또는 부분 묶음) 이 같은 `3B0_R3_TECH_HOLD` · 두 판 원시 파일 묶음에 보존 · 요약 `environment_change` = `eligible false` · 사유 · 오류 |
| test_96 | A · V23-P102 · Q1 (승인된 교체 · 옛 R1 TECH_ARM) × 옛 R3 FAIL × 새 R3 다섯 · 대조 (옛 R3 OK) · 옛 FAIL 다섯 | 8 / 8 | 옛 R3 FAIL 을 골라 HOLD · 소수 열쇠 규칙이 새 판 팔을 TECH_TOOL 로 · 요약 `environment_change` = `{valid, reason}` 뿐 | 새 판 9 팔로만 판정 (OK → PASS · FAIL → HOLD · TECH 셋 → TECH_HOLD 비교값 없음) · 옛 판 = 요약의 이력 절 `environment_change.old_run` (팔별 부류 · 첫 영수증 sha256) · 같은 새 판이면 옛 R3 가 FAIL 이든 OK 이든 판정 · 문턱 · 팔 항목이 같다 (판정이 이력을 읽지 않음) |
| test_97 | A · 자격 함수 하나 (사전 · 사후 같은 코드) | 13 / 15 | 사전 = `SUITE_NOT_TECH` · `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` · 사후 = `PINS_DIFFER` · `NEW_SOFTWARE_KEY_NOT_COMPLETE_OR_UNCHANGED` · 팔 사유 `ENV_CHANGE_INVALID` | 조건마다 같은 코드 (`OLD_RUN_NOT_TECH` · `OLD_RUN_TECH_TOOL` · `FIRST_RUN_PIN_NOT_CURRENT` · `REASON_ON_FIRST_RUN:<팔>` · `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` · `SOFTWARE_KEYS_NOT_ONE` · `REASON_MISSING:<팔>` · `REASONS_DIFFER` · `PINS_DIFFER` · `ATTEMPTS_NOT_ONE_AND_TWO:<팔>` · `NOT_ONLY_FIRST_RUN:<팔>`) · 팔 사유 `ENV_CHANGE_NOT_ELIGIBLE_<코드>` |
| test_98 | Q2 (Codex Q5 (c)) 다른 소프트웨어 열쇠 · 자격 있는 교체 없음 | 2 / 13 | 단일 팔 재실행 FAIL = `RERUN_ENV_DIFFERS_FAIL_STANDS` 로 HOLD · 소수 열쇠 단일 판 FAIL = `SOFTWARE_KEY_DIFFERS_FROM_SUITE_FAIL_STANDS` 로 HOLD | OK · FAIL 모두 TECH_TOOL (`RERUN_ENV_DIFFERS` · `SOFTWARE_KEY_DIFFERS_FROM_SUITE`) · 환경 메모 없음 |
| test_100 | D · V23-P106 · R3T-P109 sacct 상태 칸 | 16 / 24 | `TIMEOUT2\|` · `TIMEOUT\|9` · `T1IMEOUT` · `TIMEOUT OTHER` · `\|TIMEOUT` · 공백 붙은 꼴 · `CANCELLED by x1` 등이 `TIMEOUT` / `CANCELLED` 로 기록 → TECH_RESOURCE · 재실행 허가 | 미확인 상태 = 기록 없음 · TECH_TOOL · 허가 없음 · 실행기 `rerun` 거부 · 제출 0 |
| test_101 | D squeue 상태 (판정에 들어감: 회계를 읽을지) | 6 / 10 | `RUN1NING` · `RUNNING2` · `PENDING\|7` 을 대기열 안으로 · `123` · `running` 은 걸러져 빈 값 → 회계 읽고 TIMEOUT 기록 | `state=SQUEUE_UNKNOWN_STATE` · 기록 없음 · 허가 없음 |
| test_102 | F · V23-P201 · R3T-P110 요약 실행 칸 세 개 | 34 / 41 | `wall_s` · `env` · `code_sha256` 아래 (또는 자리에) `gates` · 다른 칸 · 다른 형이 검증 통과 · 정식 묶음 rc 0 | 검증 실패 · `--verify-out` rc 2 · 정식 묶음 rc 2 |
| test_103 | F · V23-P202 열쇠 칸 형식 | 9 / 9 | 표 · 목록 값 = `TypeError` (rc 1) · 숫자 · 글자 BLAS 판 = `ENV_KEY_FIELD_FORM` 사유 없음 | `--evaluate-only` rc 0 · `3B0_R3_TECH_HOLD` · 팔 TECH_TOOL `ENV_KEY_FIELD_FORM` · 허가 경로 예외 없음 |
| test_104 | H · R3V23-Q701 · Q4 발사 전 중지 줄 | 23 / 25 | `env_key_problems` 없음 (오류) · 열쇠 미완성이어도 `CHECK_R3_OK` rc 0 · 실행기 check 통과 | 칸 이름을 담은 `ENV_KEY_INCOMPLETE:<칸>` · 상태 `CHECK_R3_STOP_ENV_KEY` · rc 2 · 실행기 check 거부 (같은 프로세스 · `PYTHONPATH` 대역 자식 · threadpoolctl 를 가린 해석기의 `-I` 자식) |

## 2. v2.3 에서 이미 통과한 것 (정직한 대조 · 증거 · 경계)

- test_99 (Codex Q7-1 두 판 원시 기록 보존): 대역 코어로 `--run --attempt 2 --env-change-reason` → attempt_1 파일 18 개 바이트 그대로 · attempt_2 18 개 · 작업자는 있는 시도 폴더를 거부 (`REFUSED_EXISTS`) · 부분 묶음에 두 판 모두.  **v2.3 도 이미 지킨다** (바꿀 것 없음).
- test_105 (G · V23-P301 L4188 · L4208): 실수 씨앗 (202.0 · True · "202" · None · 202.5 · [202]) 과 양수 아닌 · 유한 아닌 작업 메모리 (−32 · −0.5 · 0 · −0 · NaN · ±inf) → `FAIL`, 대조 32 GB = `LAUNCH_OK`.  **v2.3 코드는 맞다** — 시험이 없어서 두 돌연변이가 살아남았다.  이 시험은 돌연변이를 잡는 고정 시험이다 (§ 돌연변이 확인 = 도구 커밋 뒤 기록).
- test_97: `control: eligible` · `R7 ran twice in the pin before the change` (사전 `NOT_ONLY_FIRST_RUN:R7` = v2.3 과 같은 코드).
- test_98: 다른 열쇠 OK 두 경우 (v2.3 도 TECH_TOOL) · 허가 거부 · 정직한 대조 전부 — 같은 환경 TECH_ARM 두 번 같은 비트 = 결정적 FAIL · 같은 환경 벽시간 한도 → 한 번 재실행 OK = PASS · CPU 모델만 다름 / BLAS 코어만 다름 = 재실행 허가 · 같은 비트 두 번이어도 FAIL 아님 (여섯 칸 규칙 · Codex Q5 (a)).
- test_100: 정직한 꼴 다섯 (`TIMEOUT|` · `TIMEOUT` · `CANCELLED by 1234|` · `CANCELLED by 1234` · `OUT_OF_MEMORY|`) · 회계 rc 1 · 두 줄 · `TIME_OUT` (v2.3 도 미확인 상태).
- test_101: `RUNNING` 대조 · 빈 squeue 응답 대조 · 탐침 표지 표시 전용 증명 둘 (`L1AUNCH_OK` 표지는 상태 줄에 `probe=LAUNCH_OK` 로 걸러져 보이나 start 는 날 표지를 그대로 비교해 거부 · 정확한 표지는 한 번 제출).
- test_102: 자동으로 쓴 정직한 요약 (TECH · PASS · 승인된 교체) 은 검증 · `--verify-out` 0 · 정식 묶음 0 · 실행 칸 없는 요약도 통과 · 맨 위 `gates` 는 v2.3 도 거부.
- test_104: 완전한 열쇠의 `--check` = `CHECK_R3_OK` · 칸 집합 v2.3 그대로 · 실행기 check 대조 (BLAS 코어를 알려 주는 대역 해석기) 통과.

## 3. 바꾼 옛 시험 기대 (비준 결정별)

| 시험 · 하위 | v2.3 기대 | v2.4 기대 | 바꾼 결정 |
|---|---|---|---|
| test_69 `a first-run FAIL stands over the environment change (never overwritten)` → 이름 `v2.4 (Q1 · R3V23-P101): an old run without TECH …` | R3 FAIL · HOLD | 아홉 팔 TECH_TOOL · TECH_HOLD (같은 입력: 옛 판 = OK 여덟 + R3 FAIL = TECH 없음) | Q1 (첫 판 FAIL 은 서 있다 읽기 폐기) + A 자격 (옛 판 미해결 TECH 필요) |
| test_75 E5 `a FAIL in the other environment stands (never turned into TECH)` | R1 FAIL · HOLD | R1 TECH_TOOL · TECH_HOLD | Q2 |
| test_75 E5 `the standing FAIL carries the environment note` | `rerun_env_note = RERUN_ENV_DIFFERS_FAIL_STANDS` | 사유 `RERUN_ENV_DIFFERS` · 환경 메모 없음 | Q2 |
| test_86 `recheck (c): R7 TECH-arm, then a FAIL in another software key` | HOLD · R7 FAIL · `env_notes` 둘 | TECH_HOLD · R7 TECH_TOOL `RERUN_ENV_DIFFERS` · `env_notes` 없음 | Q2 |
| test_86 `the same with R1 ended by the wall limit` | TECH · 메모 둘 유지 | TECH · R7 TECH_TOOL · 메모 없음 | Q2 |
| test_86 `a first-run FAIL standing over a valid nine-arm environment change` | R3 FAIL · HOLD · `["FIRST_RUN_FAIL_STANDS", "SOFTWARE_KEY_DIFFERS_FROM_SUITE_FAIL_STANDS"]` | R3 TECH_TOOL (첫 사유 `ENV_CHANGE_NOT_ELIGIBLE_OLD_RUN_NOT_TECH`) · TECH_HOLD · 메모 없음 | Q1 + A 자격 |

- test_75 · test_86 설명글 (docstring) 에 v2.4 읽기를 덧붙였다.  test_86 의 대조 (`nine clean arms = PASS, no env_notes`) 는 그대로.  함수 이름은 이력을 잇기 위해 그대로 둔다.
- 그 밖의 옛 기대는 하나도 바꾸지 않았다.

## 4. 시험 도우미 (H 의 호스트 독립)

- `_complete_env` · `_with_complete_env`: test_11 · 17 · 23 · 58 · 65 를 이 호스트의 환경 기록에 빠진 열쇠 칸 (BLAS 코어 · CPU 모델 · BLAS 이름 / 판) 만 합성 값으로 채운 기록으로 돌린다 (같은 프로세스 · 열쇠가 완전한 호스트에서는 기록 그대로).  Codex 의 첫 실행 (threadpoolctl 없음) 에서 이 다섯이 `REPEAT_EVIDENCE_INCOMPLETE` 로 실패했다.
- `_key_py` · `_fixture_py`: 실행기는 드라이버를 `-I` 로 부르고 (`PYTHONPATH` 무시), v2.4 의 `--check` 는 열쇠 미완성에서 멈춘다 — 실행기 시험에는 `-I` 자식이 BLAS 코어를 기록하는 해석기를 준다 (이 해석기가 그러면 그대로 · 아니면 pip 없는 일회용 venv 의 자기 site-packages 에 대역 threadpoolctl).  `'absent'` 대역은 threadpoolctl 를 가린다 (test_104).  일회용 폴더는 `tearDownModule` 이 지운다.
- 이 컨테이너 (threadpoolctl 있음) 에서는 `_key_py()` = 지금 해석기 → 옛 실행기 시험의 동작은 바뀌지 않는다.  threadpoolctl 를 가린 실행 두 가지 (PYTHONPATH 대역 · 시스템 site-packages 없는 venv) 는 도구 커밋 뒤 기록한다.
