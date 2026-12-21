# 코팅 3B-0 r3 도구 v2.6 — 시험 먼저 적색 기록 (2026-12-21 · DEVELOPMENT_DATA_ONLY · 판정 아님 · 등록 런 0)

- 근거: v2.5 독립 재확인 (`docs/reviews/coating_stage3b0_r3_run_20261216/v25/recheck_20261221/REPORT.md` §2) 의 RC5-01 (원장 `R3RC5-P101` · 관찰기 세는 칸) · RC5-02 (`R3RC5-P102` · 예외 기록의 첫 리포 틀 · 이어진 원인 이름) · RC5-03 (`R3RC5-P103` · 환경 열쇠 글자) · 같은 보고 첫 관찰의 P3 (첫 리포 함수 None · 'other' · `locked_core` 꼴 = 탐침 L06–L08).  다른 열린 항목은 건드리지 않았다.
- 이 기록은 **시험 파일만 바꾼 커밋** `8a95fd50c` (도구 · 생성기 · 실행기 · 블록 · 등록 0 줄) 에서 v2.5 도구로 새 시험을 돌린 결과다.
- 지문 (v2.5 · 바꾸지 않음): 도구 sha256 `4002af75c3b0…1a0aa2` (5,345 줄) · 실행기 `922567640755…735cfd` · 블록 `30e9a2b2da2b…f3c8a5` · 생성기 `0899f7bcb2d5…b955fe`.  시험: 바꾸기 전 `ab2c43daa0b4…51cf5f` (7,593 줄) → 바꾼 뒤 `26ce0704d2cb…befd90` (8,353 줄 · +764 / −4 · 옛 시험 바뀐 자리 = §3 넷).
- 환경: 이 컨테이너 Python 3.13.18 · NumPy 2.5.3 · threadpoolctl 3.8.0 · 서버 접속 0 · 실제 제출 0 (가짜 Slurm) · OS 신호 0 · MPM 적분 0 (합성 영수증 · `--run` 은 일꾼 대역).
- 돌린 자리: 작업 트리 밖 사본 (`git archive` 로 꺼낸 `44bd559f3` 의 도구 · 시험 · 등록 · r2 · C-0 · 수영 드라이버 경로 + 커밋 `8a95fd50c` 의 시험 파일).  사본 = `git archive 8a95fd50c` 같은 경로와 `diff -rq` 같음 (`__pycache__` 뺌) · 사본의 도구 sha256 = 위 v2.5 도구 · 시험 sha256 = 위 바꾼 뒤 시험.  작업 트리에서 돌리지 않은 까닭 = 작업 트리에는 이미 v2.6 도구 고침이 (커밋 전) 놓여 있었다.

명령 (사본 루트 · 스레드 1):

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3
```

결과: **127 개 돌림** = v2.5 의 120 + 새 7 (test_120 – test_126) · 건너뜀 1 (무거운 test_39) · **실패 시험 함수 8 개** (새 7 + 옮긴 줄이 있는 옛 test_117) · 하위 실패 114 · 오류 3 (하위 하나 + 시험 둘) · 131.6 s.  옛 119 (test_117 뺌) 는 모두 그대로 통과 (+ 건너뜀 1).

## 1. 새 시험 — v2.5 도구에서 실패한 이유

| 시험 | 항목 | 하위 실패 | v2.5 실제 (단언이 본 값) | 기대 (v2.6) |
|---|---|---:|---|---|
| test_117 (옛) | §3 의 옮긴 줄 — PRE_STEP 신호 · 세는 칸 미보고 | 2 | 한 번 + 깨끗한 시도 2: `TECH_RESOURCE` · 두 번: `['TECH_RESOURCE', 'TECH_RESOURCE']` | TECH_TOOL `EXCEPTION_PLACE_NOT_ON_SCHEDULE:PRE_STEP_OBSERVER_CALLS` → `TECH_TOOL_RERUN_IN_SAME_PIN` · `3B0_R3_TECH_HOLD` |
| test_120 | RC5-01 세는 칸 · 전체 런: 재확인 Q02–Q06 · O07 (PRE_STEP) · Q07 (IN_STEP) + 내 꼴 (cap + 1 · True · 0.0 · False · 세 칸 하나씩 없음 · 셋 다 없음 · IN_STEP 의 목록 · 음수 KE 읽기 · 음수 상별 호출 · 칸 없음) | 36 | PRE_STEP 꼴 = `TECH_RESOURCE` (11 건 · 두 번 6 건) · IN_STEP 꼴 = `TECH_ARM` (8 건 · 두 번 8 건) · 이미 잡히던 형 꼴 = `OBSERVER_INT_TYPE:<칸>` 만 (이름 붙은 `OBSERVER_COUNTERS_INVALID:<칸>` 없음 · 3 건) | 시도 1 = TECH_TOOL `OBSERVER_COUNTERS_INVALID:<칸>` (PRE_STEP 은 함께 `…:PRE_STEP_OBSERVER_CALLS`) → `TECH_TOOL_RERUN_IN_SAME_PIN` · 결정적 FAIL 아님 · `3B0_R3_TECH_HOLD` · `--verify-out` rc 2 |
| test_121 | RC5-01 한 검사 · 세 자리 단위: IN_STEP 결속 (calls ≤ steps_done) 여섯 꼴 · PRE_STEP 가드 열셋 꼴 · classify 4 단계 다섯 꼴 | 24 | 결속: `[]` (6 건 · −1 · cap + 1 · 7.0 · '7' · True · 없음) · 가드: `[]` (13 건 · 메모리 안 정수 열쇠 5 포함) · 4 단계: 이름 없는 `CROSSCHECK:calls_match_expected` (real −1 · real 없음 · 2 건) · `OK` (KE 읽기 cap + 1 · 1 건) · `CROSSCHECK:calls_by_phase_match_expected` (+ PINCH True 는 `OBSERVER_INT_TYPE:calls_by_phase.PINCH` · 목록 · 2 건) | 결속 = `OBSERVER_COUNTERS_INVALID:real_projection_calls` · 가드 = `['PRE_STEP_OBSERVER_CALLS']` · 4 단계 = `OBSERVER_COUNTERS_INVALID:<칸>` |
| test_122 | RC5-02 · P3: 재확인 L01 · C01 · C02 + L06–L08 + 내 꼴 (함수 '' · 앞 공백 · ZWSP · 정수 5 · 3B 에 없는 3A 이름 'grid_ke' · 모듈 None 인데 줄 · 함수 있음 · locked_core 1 · locked_core 없음 · IN_STEP 의 원인 '' · 'Arithmetic Error' · 이름 + ZWSP · 전각 · 잠금 아닌 모듈에 locked_core True · 일꾼 맨 MemoryError 기록에 함수 · locked_core · 원인 '') · 모듈 `['x']` | 27 + 오류 1 | IN_STEP 꼴 (L01 · L06 · L07 · L08 · 함수 꼴 다섯 · locked_core 1 · 없음 · 원인 '') = `TECH_ARM` (12 건 · 두 번 5 건) · PRE_STEP · 맨 기록 꼴 (C01 · C02 · 원인 꼴 셋 · 잠금 아닌 모듈 locked_core True · 맨 MemoryError 기록 셋) = `TECH_RESOURCE` (9 건) · 모듈 None 인데 줄 · 함수 있음 = 팔 사유 `EXCEPTION:ArithmeticError:IN_STEP` 만 (1 건) · 모듈 `['x']` = v2.5 `classify_exception` (L1555) `TypeError: unhashable type: 'list'` (오류 1) | TECH_TOOL `EXCEPTION_PLACE_NOT_ON_SCHEDULE:<칸>` (`FIRST_REPO_FRAME` · `FIRST_REPO_FUNCTION` · `LOCKED_CORE` · `PYTHON_CAUSE_TYPE`) → `TECH_TOOL_RERUN_IN_SAME_PIN` · `3B0_R3_TECH_HOLD` · 모듈 `['x']` 도 예외 없이 같은 TECH_TOOL |
| test_123 | RC5-03 열쇠 글자 · 전체 런 (사후) 여섯 + 사전 허가 열다섯: 재확인 B (ZWSP) · C (전각 · 아라비아-인도 숫자 · BLAS 조각 `['1.0']` · BLAS 이름 'Synthetic' 대소문자만) · F (옛 python + ZWSP · 새 = 정직한 옛 열쇠) + 내 꼴 (BOM · WJ · ZWNJ · ZWJ · SHY · MVS · BLAS 조각 + ZWSP · 위첨자 3 · 조각 `['1+0']` · `['1-0']` · numpy + ZWSP · BLAS 이름 + ZWSP · 전각 BLAS 이름 · 옛 BLAS 이름 'SYNTHETIC' + 새 = 정직한 옛 열쇠 · 옛 numpy 전각 + 진짜 새 python) | 21 | 모두 `{'allowed': True, 'errors': [], 'max_attempts_in_pin': 1}` (21 건) | 거부 · 사유 `SOFTWARE_KEY_FORM:<old\|new>.<칸>` (대소문자만 다른 BLAS 이름 = `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE`) · 사후 = 둘째 판 아홉 팔 TECH_TOOL `ENV_CHANGE_NOT_ELIGIBLE_<사유>` · `3B0_R3_TECH_HOLD` |
| test_124 | RC5-03 실행 경로: 옛 열쇠 + ZWSP · 옛 BLAS 이름 대문자 각각 `--run --env-change-reason` · `--env-change-check` | 4 | `--run`: `(0, [아홉 팔 ID], [])` (일꾼 9 개 시작 · 2 건) · `--env-change-check`: rc 0 `ENV_CHANGE_ALLOWED max_attempts_in_pin=1` (2 건) | 둘 다 일 시작 전 거부 (rc 2 · 일꾼 0) |
| test_125 | 인용 표류: 규칙표가 인용하는 쓰개 줄 (줄 번호 · 함수 · 줄 글) 이 도구 파일의 그 줄과 같다 | 오류 1 | `AttributeError: … no attribute 'RECORD_WRITER_LINES'` | 35 하위 통과 |
| test_126 | `record_form_problems` 단위 + 세 자리가 그 한 함수를 부른다 (대역 감시 · 부른 함수 이름) | 오류 1 | `AttributeError: … no attribute 'record_form_problems'` | 54 하위 통과 |

(하위 실패 114 = 2 + 36 + 24 + 27 + 21 + 4 · 오류 3 = test_122 하위 1 + test_125 + test_126.)

## 2. v2.5 에서 이미 통과한 것 (정직한 대조 · 경계 — 고친 뒤에도 그대로여야 하는 것) — 32 하위

- test_120 (8): Q01 PRE_STEP 호출 0 (한 번 = TECH_RESOURCE RERUN_ONCE · 한 번 + 깨끗한 시도 2 = PASS) · PRE_STEP · 코어가 던진 뒤 (`python_cause_type` 'ArithmeticError') 호출 61645 (같은 두 하위) · Q08 IN_STEP 커널 호출 61645 (= 걸음 수 · 두 번 = 결정적 FAIL · 한 번 + 깨끗한 = PASS) · IN_STEP 커널 호출 61644 (같은 두 하위).
- test_121 (7): 결속 대조 = 정직한 호출 61645 · 호출 61646 (걸음 수 위) 은 v2.4 사유 그대로 · PRE_STEP 영수증은 결속 없음 (가드가 읽는다) · 가드 대조 = 0 셋 · 이어진 원인 뒤 호출 61645 · 코어 반환 기록 뒤 호출 61645 · 4 단계 대조 = 정직한 완전 영수증.
- test_122 (8): 커널 기록 두 번 = 결정적 FAIL · 한 번 + 깨끗한 = PASS · C03 PRE_STEP 호출 61645 + 'ArithmeticError' (등록 한정: 쓰개가 쓸 수 있는 이름) · 일꾼의 PRE_STEP 신호 기록 호출 0 · MEMORY 실행 기록 (영수증 없음 · 일꾼의 맨 기록) · 쓰개 자신의 기록 넷 (`attribute_exception` 으로 만든 3A `grid_ke` · 시험 파일 lambda · 생성기 식 · 이어진 원인) = 자리 문제 0.
- test_123 (8): 진짜 새 python 3.11.0 · 진짜 새 BLAS 조각 `['1', '0']` (재확인 C 대조) · Python 3.10 / OpenBLAS-64 열쇠 꼴 → Python 3.13 / scipy-openblas 열쇠 꼴 · 새 numpy 1.26.1 · 새 BLAS 이름 'openblas64' · 새 python '3.13.0+' (가지에서 빌드한 CPython) · 새 numpy '2.1.0.dev0+git20240101.abc1234' · 옛 python 끝 공백 + 진짜 새 python = 모두 허가.
- test_124 (1): 쓰개 꼴의 다른 환경에서 돈 첫 판 + `--env-change-check` = 허가.
- 바꾼 옛 시험 기대 셋 (§3 의 test_58 · test_65 · test_79 의 채운 대역) 도 v2.5 에서 통과 (9 · 3 · 15 하위).

## 3. 바꾼 옛 시험 기대 (넷 · 쓰개 줄 근거)

| 시험 | 바꾼 것 | 쓰개 근거 (v2.5 줄 · v2.6 줄) | v2.5 결과 |
|---|---|---|---|
| test_117 | 정직한 줄 "PRE_STEP signal, calls not reported" → 거부 줄 (사유 `PRE_STEP_OBSERVER_CALLS`) · docstring 한 문장 | `R3Observer.report` L1259–1263 (두 판 같은 줄) 이 세는 칸 셋을 **모든** 영수증에 쓴다 · `run_r3_arm` 은 늘 `rep = obs.report(core)` (v2.5 L1695 · v2.6 L1924) · `build_receipt` `"observer": report,` (v2.5 L1612 · v2.6 L1841) · 보고가 없는 길 = 일꾼 `build_receipt(spec, None, None, …)` (v2.5 L5099 · v2.6 L5353) = 관찰기 None → `OBSERVER_MISSING` ⇒ 세는 칸 없는 관찰기 = 쓰개가 쓸 수 없는 꼴 | 옮긴 줄 = §1 의 test_117 두 하위 (적색) |
| test_58 | 대역 `same_ex` 에 `first_repo_function` 채움 | `_first_repo_frame` L1407 (모듈 · 줄 · 함수 함께) / L1408 (셋 다 None) | 9 하위 통과 |
| test_65 | 관찰기 대역에 세는 칸 셋 (3 · 6 · `{"PINCH": 3}`) | `report` L1261–1263 | 3 하위 통과 |
| test_79 | 같음 | 같음 | 15 하위 통과 |
