# 코팅 3B-0 r3 도구 v2.5 — 시험 먼저 적색 기록 (2026-12-21 · DEVELOPMENT_DATA_ONLY · 판정 아님 · 등록 런 0)

- 근거: v2.4 독립 재확인 (`docs/reviews/coating_stage3b0_r3_run_20261216/v24/recheck_20261221/REPORT.md`) 의 RC4-01 (원장 `R3RC4-P101` · 함께 `R3T-P105` · `R3V23-P104` 의 재개방 나머지) · RC4-02 (원장 `R3RC4-P102`).  다른 열린 항목 (`R3R2-P203` 나머지 등) 은 건드리지 않았다.
- 이 기록은 **시험 파일만 바꾼 커밋** `4412c4fbe` (도구 · 생성기 · 실행기 · 블록 · 등록 0 줄) 에서 v2.4 도구로 새 시험을 돌린 결과다.
- 지문 (v2.4 · 바꾸지 않음): 도구 sha256 `18dbea2e7f9e…85e21f` · 실행기 `cfbca3fcc34c…584e1f` · 블록 `b3873df098ca…82c753bd` · 생성기 `0899f7bcb2d5…b955fe`.  시험: 바꾸기 전 `c1860e9a0fd6…523b73` (7,194 줄) → 바꾼 뒤 `19eee2503592…b313a4` (7,586 줄 · +392 / −0 · 옛 시험 0 줄 바뀜).
- 환경: 이 컨테이너 Python 3.13.18 · NumPy 2.5.3 · threadpoolctl 3.8.0 · 서버 접속 0 · 실제 제출 0 (가짜 Slurm) · OS 신호 0 (신호 = 같은 프로세스 안의 `TerminationSignal`) · MPM 적분 0 (합성 영수증 · `--run` 은 일꾼 대역).
- 돌린 자리: 작업 트리 (`tmp/coat-r3-v25-1221`) · 돌린 뒤 `__pycache__` 지움 (실행기 시험의 `-I` 자식이 만든다).

명령 (작업 트리 루트 · 스레드 1):

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3
```

결과: **120 개 돌림** = v2.4 의 116 + 새 4 (test_116 – test_119) · 건너뜀 1 (무거운 test_39) · **실패 시험 함수 4 개 (모두 새 것)** · 하위 실패 67 · 오류 0 · 114.6 s.  옛 116 은 모두 그대로 통과 (+ 건너뜀 1).

## 1. 새 시험 — v2.4 도구에서 실패한 이유

| 시험 | 항목 | 하위 실패 | v2.4 실제 (단언이 본 값) | 기대 (v2.5) |
|---|---|---:|---|---|
| test_116 | RC4-01 TECH-팔 자리 · 재확인 (가) 다섯 + (나) 의 꼴 + 내 꼴 셋 (첫 준비 (PINCH, None) @ 5 · 고리 머리 (None, None) @ 0 · 조기 중단 뒤 고리 머리 (HOLD_FREE, 5) @ 61644) + 같은 꼴의 실행 기록만 (영수증 없음) | 34 / 34 (나쁜 꼴 17 × 두 하위) | 한 번 + 깨끗한 시도 2: 시도 1 = `TECH_ARM` (17 건) · 두 번: 시도 = `['TECH_ARM', 'TECH_ARM']` (17 건) | 시도 1 = TECH_TOOL `EXCEPTION_PLACE_NOT_ON_SCHEDULE:<코드>` → `TECH_TOOL_RERUN_IN_SAME_PIN` · 결정적 FAIL 아님 · `3B0_R3_TECH_HOLD` |
| test_117 | RC4-01 신호 · 쓰개 꼴 (기록 없는 영수증 · 실행 기록) · 재확인 (나) PRE_STEP 둘 + 내 꼴 여덟 (PRE_STEP 단계 걸음 −1 · PRE_STEP 호출 0 · KE 읽기 2 · POST_LOOP 자리 칸 · IN_STEP 신호 (RELEASE, 5) @ 61650 · IN_STEP 단계 걸음 True · timing `WHENEVER` · SIGNAL 실행 기록의 PRE_STEP 자리 · MEMORY 실행 기록의 `steps_done` 없는 IN_STEP) | 20 / 20 (나쁜 꼴 10 × 두 하위) | 시도 1 = `TECH_RESOURCE` (10 건) · 두 번: `['TECH_RESOURCE', 'TECH_RESOURCE']` (10 건) | 같음 (TECH_TOOL · `3B0_R3_TECH_HOLD`) |
| test_118 | RC4-02 자격 열쇠 · 재확인 꼴 다섯 + 내 꼴 다섯 (python 판 안쪽 공백 · BLAS 이름 끝 공백 · BLAS 판 조각 끝 공백 · 옛 열쇠 끝 공백 + 새 = 벗긴 옛 열쇠 · 옛 열쇠 '미기록' + 새 = 진짜 다른 python) + 규칙 하위 하나 | 11 / 11 | 사전 허가 `{'allowed': True, 'errors': []}` (10 건) · `software_key_complete` 가 python `'   '` 를 완전으로 (규칙 하위) | 사전 = 거부 `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` · 사후 = 둘째 판 아홉 팔 TECH_TOOL `ENV_CHANGE_NOT_ELIGIBLE_SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` · `3B0_R3_TECH_HOLD` · 열쇠 규칙 = `env_key_problems` (네 소프트웨어 칸) |
| test_119 | RC4-02 실행 경로 (재확인 [미확인] 칸): 첫 판 열쇠 = 이 기계 열쇠 + python 판 끝 공백 (손으로 고친 영수증) | 2 / 2 | `--run --env-change-reason`: rc 0 · 일꾼 9 개 시작 (`(0, [아홉 팔 ID])`) · 실행기 `rerun-env` (가짜 Slurm): rc 0 · `SUBMITTED_ENV_CHANGE job_id=999123` | 둘 다 일 시작 전 거부 (rc 2 · 일꾼 0 · 제출 0 · 사유 `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE`) |

## 2. v2.4 에서 이미 통과한 것 (정직한 대조 · 경계 — 고친 뒤에도 그대로여야 하는 것)

- test_116 대조: 정직한 자리 여섯 — 증가 뒤 (RELEASE, 5) @ 61645 · 증가 전 (RELEASE, 6) @ 61645 · (RELEASE, 5) @ 61644 · RELEASE 준비 (RELEASE, 6678) @ 61640 · HOLD_FREE 준비 (HOLD_FREE, 30324) @ 91964 (단계 걸음 > 그 상 길이 13,355) · 첫 걸음 (PINCH, 1) @ 0 = 두 번 결정적 FAIL (`3B0_R3_HOLD`) · 한 번 + 깨끗한 시도 2 = `3B0_R3_PASS`.  첫 준비 (PINCH, None) @ 0 = TECH_ARM · 두 번 = `REPEAT_EVIDENCE_INCOMPLETE` (결정적 FAIL 아님 · 단계 걸음 null 은 완전한 증거가 아니다).  정직한 실행 기록 (영수증 없음) 두 번 = 결정적 FAIL.  R7 단계표 = PINCH 54,962 · DWELL 6,678 · RELEASE 30,324 · HOLD_FREE 13,355.
- test_117 대조 (정직한 끊김 = TECH_RESOURCE · RERUN_ONCE · 한 번 + 깨끗한 시도 2 = PASS): PRE_STEP 신호 호출 0 · 호출 미보고 · 코어 예외를 다루던 중 신호 (`python_cause_type`) 호출 61645 · 코어가 돌아온 뒤 신호 (코어 반환 기록) 모든 호출 · IN_STEP 신호 증가 전 (RELEASE, 6) @ 61645 · 걸음 61645 의 호출 안 (RELEASE, 5) @ 61645 호출 61644 · RELEASE 준비 (RELEASE, 6678) @ 61640 · 첫 준비 (PINCH, None) @ 0 · 첫 풀기 전 고리 머리 (None, None) @ 0 · 조기 중단 뒤 다음 고리 머리 (HOLD_FREE, 5) @ 61644 · SIGNAL 실행 기록 (일꾼의 PRE_STEP 기록) · MEMORY 실행 기록 (일꾼의 빈 기록).
- test_118 대조: 같은 열쇠 = 거부 (v2.4 도 거부) · 진짜 새 환경 (python 3.11.0) = 허가 · `3B0_R3_PASS` · 옛 열쇠 끝 공백 + 새 열쇠 진짜 다른 python = 허가 · PASS.  사전 (recorded=False) · 사후 (recorded=True) 가 모두 `env_change_eligibility` 한 함수를 거친다 (대역 감시 · v2.4 Q1 그대로).

## 3. 바꾼 옛 시험 기대

없음 (옛 시험 0 줄 바뀜).
