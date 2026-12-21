# 코팅 3B-0 r3 도구 v2.5 — 고침 기록 (2026-12-21 · DEVELOPMENT_DATA_ONLY · 판정 아님 · 등록 런 0)

- 범위: v2.4 독립 재확인 (`docs/reviews/coating_stage3b0_r3_run_20261216/v24/recheck_20261221/REPORT.md`) 의 새 P1 둘.  RC4-01 = 원장 `R3RC4-P101` (같이 다시 열린 `R3T-P105` · `R3V23-P104` 의 남은 칸) · RC4-02 = 원장 `R3RC4-P102`.  그 밖 (`R3R2-P203` 나머지 등) 은 손대지 않았다.
- 가지 `tmp/coat-r3-v25-1221` (기반 `048b80800`) · push 없음.  원장 · 클레임 · 진행 기록 · CLAUDE.md · README · 등록 초안 · v24 기록 · 재확인 폴더 = 0 줄.
- 환경: 이 컨테이너 Python 3.13.18 · NumPy 2.5.3 · threadpoolctl 3.8.0 · 서버 0 · 실제 제출 0 (가짜 Slurm) · GPU 0 · 네트워크 0 · OS 신호 0 (신호 = 같은 프로세스 안의 `TerminationSignal`).  스레드 1 · `python3 -B` · `__pycache__` 지움.
- 적색 기록 = `tests_first_red_20261221.md` (시험만 바꾼 커밋 `385e6d34e` 를 v2.4 도구로 돌린 결과).

## 0. 한 줄 요약

RC4-01 고침 · RC4-02 고침 · 가벼운 묶음 120 개 OK (건너뜀 1 = 무거운 test_39) · 변이 25/25 잡힘 (핀 실패 0) · 동결 17 같음 (17/17) · `--check` = `CHECK_OK pins=20` · 무거운 test_39 OK (250.9 s) · 동결 r2 회귀 OK (11 개 · 129.0 s · `USER=tester`).

## 1. 커밋 표

| # | 커밋 | 무엇 | 바뀐 줄 |
|---|---|---|---|
| 1 | `385e6d34e` | 시험 먼저 — test_116 – test_119 (새 반 `TestR3V25PlaceAndKey`) | 시험 +392 / −0 |
| 2 | `ab39ec3a8` | 적색 기록 (v2.4 도구 · 새 시험 함수 4 개 실패 · 하위 실패 67 · 옛 116 통과) | 기록 +34 |
| 3 | `dcbf7ec24` | 옛 기대 하나 바꿈 (test_107 'in step -1' · §5) | 시험 +6 / −2 |
| 4 | `5da001b89` | RC4-01 도구 고침 + 생성기 다시 돌림 (실행기 · 블록) | 도구 +119 / −2 · 실행기 1 줄 · 블록 2 줄 |
| 5 | `397e58124` | RC4-02 도구 고침 + 생성기 다시 돌림 | 도구 +28 / −7 · 실행기 1 줄 · 블록 2 줄 |
| 6 | `f92c33dcc` | 변이 전에 시험 입력 하나 더 (PRE_STEP · 단계별 호출만 3 · §7) | 시험 +3 |
| 7 | (이 기록 커밋) | 이 노트 · `evidence/` · `mutants_v25.py` | 기록만 |

- 실행기 · 블록은 도구 커밋마다 생성기 (`python3 -B scripts/make_coating_stage3b0_r3_block.py` · 인자 없음) 로만 다시 썼다.  기반과의 차이 = 도구 sha256 핀 한 줄 + md5 관문 한 줄뿐 (`git diff 048b80800 HEAD -- r3_run.sh r3_block.txt`).

## 2. 지문 (v2.4 → v2.5)

| 파일 | v2.4 (`048b80800`) | v2.5 (HEAD) |
|---|---|---|
| 도구 `scripts/coating_mpm_stage3b0_r3.py` | sha256 `18dbea2e7f9ee336…bc85e21f` · 5,207 줄 | sha256 `4002af75c3b0c448…7d1a0aa2` · 5,345 줄 |
| 시험 `scripts/test_coating_mpm_stage3b0_r3.py` | sha256 `c1860e9a0fd6b102…91523b73` · 7,194 줄 | sha256 `ab2c43daa0b4fca2…0451cf5f` · 7,593 줄 |
| 실행기 `r3_run.sh` | sha256 `cfbca3fcc34cf61d…d3584e1f` · md5 `a72d2c5a8df297bd9e1e1a34edf485bd` | sha256 `92256764075572c3…2f8b735cfd` · md5 `044b1a2e255ed696dc9cd1a3738f79ca` |
| 블록 `r3_block.txt` | sha256 `b3873df098ca7599…fa82c753bd` | sha256 `30e9a2b2da2b8daf…fce7f3c8a5` |
| 생성기 `scripts/make_coating_stage3b0_r3_block.py` | sha256 `0899f7bcb2d55c10…31ebb955fe` | 같음 (0 줄) |

- `python3 -B scripts/make_coating_stage3b0_r3_block.py --check` → `CHECK_OK r3_block.txt md5=044b1a2e255ed696dc9cd1a3738f79ca pins=20`.

## 3. 고친 것 ↔ 등록 줄 ↔ 도구 자리 ↔ 닫은 시험

등록 = `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` (고치지 않음).  도구 줄 = v2.5 (HEAD).

### RC4-01 (`R3RC4-P101` · `R3T-P105` · `R3V23-P104` 남은 칸)

| 고친 것 | 등록 줄 | 도구 자리 | 닫은 시험 |
|---|---|---|---|
| 잠긴 코어 IN_STEP 예외의 자리 (단계 · 단계 걸음 · `steps_done`) 를 그 팔 단계표와 대조 (있던 `locate_step` L2261 재사용) — 실행기가 쓸 수 없는 자리 = 독립 기록 훼손 = TECH-도구 | L350 (5 · 독립 기록 훼손 = TECH-도구 · 가장 앞섬) · L351 (예외 귀속 = 종류 · 첫 리포 모듈 · 단계 · 걸음 번호) | `EXCEPTION_PLACE_PREFIX` L2277 · `exception_place_set` L2280 – L2325 · `exception_place_problems` L2328 – L2381 (사유 `EXCEPTION_PLACE_NOT_ON_SCHEDULE:IN_STEP_PLACE` · `:IN_STEP_FORM`) | test_116 (재확인 (가) · (나) 꼴 + 내 꼴) · test_107 (바꾼 기대) |
| 시도 단계 (영수증) 에서 검사 | L350 · L357 (시도 한도 — 같은 핀 다시 돌림) | `classify_attempt` L3277 (예외 부류 다음 · 영수증 경로) | test_116 · test_117 |
| 영수증 없는 실행 기록도 같은 검사 (일꾼의 맨 `MemoryError` 기록 = cause MEMORY 만 면제) | L346 (영수증 없으면 실행 기록) · L350 | `classify_attempt` L3184 (`run_record_problems` 다음) | test_116 'run records only' · test_117 SIGNAL · MEMORY 실행 기록 |
| 같은 부류 · 기록 없는 신호 영수증: PRE_STEP / POST_LOOP 에 자리 칸 · PRE_STEP 에 관측기 호출 ≠ 0 (끝 증거 없음) · 시점 칸 밖 값 · 첫 리포 줄 ≤ 0 | L350 · L351 | `exception_place_problems` (`:PLACE_OUTSIDE_STEP` · `:PRE_STEP_OBSERVER_CALLS` · `:TIMING` · `:FIRST_REPO_LINE`) | test_117 (재확인 (나) PRE_STEP 둘 + 내 꼴) |
| 정직한 끊김은 그대로 TECH-자원 (PRE_STEP 정직 · IN_STEP 정직 · 끝 증거 있는 PRE_STEP) | L343 (TECH-자원) | 비동기 자리 (5) · 끝 증거 두 가지 | test_117 대조 · 탐침 `cuts_any` · `cuts_pos` (v24 = v25 바이트 같음) |
| `record_identity_problems` docstring 끝 문장 고침 ('자리는 여기서 검사하지 않는다' → `exception_place_problems` 가 검사) | — | L2384 docstring | — |

### RC4-02 (`R3RC4-P102`)

| 고친 것 | 등록 줄 | 도구 자리 | 닫은 시험 |
|---|---|---|---|
| 자격 열쇠 완전성 = 도구에 있던 규칙 재사용 (새 규칙 없음) | L368 (열쇠 = Python · NumPy · BLAS 이름 · 판 · BLAS 코어 ('미기록' 허용) · CPU 모델) | `software_key_complete` L526 = `env_key_problems` L495 의 네 소프트웨어 칸 판정 그대로 | test_118 (규칙 하위 · 공백 `'   '` · '미기록') |
| 공백 정규화 뒤 같은 열쇠 = 같은 환경 = 자격 없음 | L363 (기록된 열쇠로 돌릴 수 없을 때만) | `software_key_norm` L536 (모든 공백 제거 · BLAS 판 조각 안까지) | test_118 (끝 · 앞 · 안쪽 공백 · BLAS 이름 · BLAS 판 조각) |
| 새 열쇠 · 옛 열쇠 둘 다 완전해야 함 | L363 · L368 ('v2.5 해석' 1) | `env_change_eligibility` L3797 – L3799 → `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` → 둘째 판 팔 TECH-도구 `ENV_CHANGE_NOT_ELIGIBLE_SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` → `3B0_R3_TECH_HOLD` | test_118 (옛 '미기록' + 새 진짜 다른 python) |
| 사전 · 사후 검사 = 한 함수 | L363 | 사후 `env_change_plan` L3826 (recorded=True) · 사전 `env_change_allowed_now` L3973 (recorded=False) → 둘 다 `env_change_eligibility` | test_118 (대역 감시 · v2.4 Q1 그대로) |
| 실행기 `--run` 관문도 같은 함수 | L363 | `run_attempt_problems` L3991 → `env_change_allowed_now` · 실행기 `rerun-env` (`do_rerun_env`) → 도구 `--env-change-check` (L5279 – L5280) → `env_change_allowed_now` | test_119 (가짜 Slurm · 손으로 고친 영수증 = 이 기계 열쇠 + python 판 끝 공백 → 둘 다 rc 2 · 일꾼 0 · 제출 0) |

## 4. 정직한 자리 — 꼴과 잠긴 코어 줄 번호

잠긴 코어 = `scripts/coating_mpm_stage3b.py` (sha256 `b31cb64b7c203875…` · 0 바이트 바뀜).  `attribute_exception` 은 코어 프레임 줄이 걸음 루프 L1209 – L1644 안이면 IN_STEP 으로 보고 `pname` · `ph_step` · `steps_done` 을 그 프레임에서 읽는다 (for 변수는 마지막 값을 지닌다).  `sd` = `steps_done`.  예 = R7 (PINCH 54,962 · DWELL 6,678 · RELEASE 30,324 · HOLD_FREE 13,355).

| 꼴 | 자리 | 코어 줄 | 예 (R7) |
|---|---|---|---|
| (1) 걸음 n 의 증가 전 | `locate(sd + 1)` | L1226 (`ph_step` 묶임) 뒤 — L1227 – L1231 시간 한도 · L1233 – L1235 모두 나감 가지의 증가 전 · L1252 – L1266 걸음 전 스텐실 (L1266 맨 `raise`) · L1268 `steps_done += 1` 전 | (RELEASE, 6) @ 61645 · (RELEASE, 5) @ 61644 |
| (2) 걸음 n 의 증가 뒤 | `locate(sd)` | L1235 / L1268 뒤 — 투영 L1364 · 비유한 `raise` L1400 · 걸음 끝까지 | (RELEASE, 5) @ 61645 |
| (3) 뒤 단계의 준비 줄 | (새 단계, 앞 단계 길이) @ 앞 단계 끝 — 단계 걸음이 새 단계 길이보다 클 수 있다 | L1209 풀기 – L1224 (L1212 – L1218 RELEASE 준비 · L1219 – L1223 HOLD_FREE 준비 · L1224) | (RELEASE, 6678) @ 61640 · (HOLD_FREE, 30324) @ 91964 (> HOLD_FREE 길이 13,355) |
| (4) 첫 단계 준비 줄 | (첫 단계, None) @ 0 (`ph_step` 아직 없음) | L1209 – L1224 첫 바퀴 | (PINCH, None) @ 0 |
| (5) 비동기만 (신호 · `MemoryError` · TECH-팔 부류가 아닌 예외) | 고리 머리 첫 풀기 전 (None, None) @ 0 · 조기 중단 (시간 한도 L1227 – L1231 · 이탈 L1252 – L1265 / L1567 – L1579) 뒤 다음 단계 풀기 ~ `if stopped_early: break` 사이 = (다음 단계, 멈춘 걸음의 `ph_step`) | L1209 · L1210 – L1211 | (None, None) @ 0 · (HOLD_FREE, 5) @ 61644 |

- TECH-팔 부류 (코어 안 동기 예외) = (1) – (4) 만.  그 밖 부류 = (1) – (5).
- 단계표가 (이름, 길이 ≥ 0) 목록이 아니면 자리 0 개 (fail-closed).
- 길이 0 단계: 앞 단계의 마지막 `ph_step` 이 그대로 간다 (`last` 는 길이 ≥ 1 단계만 갱신).

## 5. 바꾼 옛 기대

- test_107 (L6405) 하위 "Codex 'in step -1'" (커밋 `dcbf7ec24`):
  - v2.4 기대: 시도 1 = TECH-팔 · 마지막 = TECH-도구 `REPEAT_EVIDENCE_INCOMPLETE` (결정적 FAIL 아님).
  - v2.5 기대: 시도 1 = TECH-도구 (`EXCEPTION_PLACE_NOT_ON_SCHEDULE:IN_STEP_FORM`) · 마지막 = (TECH-도구, 결정적 FAIL 아님) · `TECH_TOOL_RERUN_IN_SAME_PIN`.
  - 이유: 단계 걸음 −1 은 실행기가 쓸 수 없는 자리 = 독립 기록 훼손 (L350) → TECH-도구.  여전히 FAIL 이 아니다 (옛 시험의 뜻 = 'FAIL 이 아니다' 는 그대로).
  - v2.4 도구로 이 하위를 돌리면 `'TECH_ARM' != 'TECH_TOOL'` 로 실패한다 (사본에서 확인).
- 그 밖 옛 기대 0 줄.

## 6. 재확인 탐침 v2.4 → v2.5 (`evidence/probe_verdicts_v24_v25.txt` · 원 출력 `evidence/probes/`)

- 사본: v24 = `git archive 048b80800` (도구 `18dbea2e…`) · v25 = `git archive 397e58124` (도구 `4002af75…` · 시험만 다른 `f92c33dcc` 와 도구 · 실행기 같음).  탐침 = `docs/reviews/coating_stage3b0_r3_run_20261216/v24/recheck_20261221/scripts/` 의 `<탐침>.py` · 같은 폴더 `run_in.sh` 로 (RC_COPIES = `<scratch>/v25_work/rc_copies` · RC_TMP = `<scratch>/v25_work/rc_tmp`).
- 바뀜 36 줄 · 같음 14 줄 · `cuts_any` · `cuts_pos` = 각 22 줄 바이트 같음.

| 탐침 | v2.4 → v2.5 |
|---|---|
| `exc_place_probe` (재확인 (가)) | 단계 걸음 −1 · 0 · True · steps_done −1 · True · 10¹³ · 첫 리포 줄 0 · −5 · 단계 NOPE · 다른 단계 PINCH: 한 번 + 깨끗한 시도 2 = PASS → `3B0_R3_TECH_HOLD` (시도 1 TECH-도구) · 두 번 = HOLD (NOPE · PINCH 는 결정적 FAIL) 또는 TECH_HOLD → `3B0_R3_TECH_HOLD` (모두 TECH-도구).  REF 신호 단계 걸음 −1: PASS → TECH_HOLD (`PLACE_OUTSIDE_STEP`).  대조 (정직 · 단계 걸음 6) = 그대로 (두 번 결정적 FAIL `3B0_R3_HOLD` · 한 번 + 깨끗 PASS) |
| `exc_place_probe2` (재확인 (가)) | 대조 locate(sd+1) = 그대로 (두 번 결정적 FAIL · 한 번 PASS).  자리 5 걸음 뒤 · 5 걸음 앞 · RELEASE 길이 + 1: 두 번 HOLD → TECH_HOLD · 한 번 PASS → TECH_HOLD |
| `exc_place_probe3` (재확인 (나)) | REF 도구 결함 = 그대로 TECH_HOLD · 정직 PRE_STEP 신호 = 그대로 PASS.  PRE_STEP + (RELEASE, 5) @ 61645: PASS → TECH_HOLD.  PRE_STEP + 단계 걸음 −1: PASS → TECH_HOLD.  PRE_STEP + 호출 61645 · 기록 없음: 한 번 PASS → TECH_HOLD · 두 번 TECH_HOLD (자원) → TECH_HOLD (도구) |
| `exc_place_probe4` (준비 자리 대조) | 그대로 — (RELEASE, 6678) @ DWELL 끝 · (HOLD_FREE, 30324) @ RELEASE 끝: 두 번 결정적 FAIL · 한 번 PASS |
| `env_key_probe` (RC4-02) | 진짜 새 환경 = 그대로 PASS · 같은 환경 = 그대로 TECH_HOLD.  python 끝 공백 · 앞 공백 · `'   '` · '미기록' · numpy 끝 공백: PASS → TECH_HOLD (사전 검사 거부 `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` · verified True) |
| `cuts_any` · `cuts_pos` (실제 12 칸 짧은 런의 정직한 같은 프로세스 끊김) | 바이트 같음 — 정직한 IN_STEP 신호는 그대로 TECH-자원 RERUN_ONCE · 도구 사유 0 |

## 7. 변이 결과 (`evidence/mutants_v25.jsonl` · 스크립트 `mutants_v25.py`)

- 방법: r3 변이 도구 (`docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py` 의 `_copy_tree` · `_env` · `_clear_pyc` · `_maker`) 로 스크래치 사본을 만들고, 변이마다 도구 한 곳을 지우거나 약하게 한 뒤 사본에서 생성기를 다시 돌린다 (실행기 핀이 변이 도구를 따라가므로 핀 검사가 판가름하지 않는다).  test_107 · 116 · 117 (RC4-01) 또는 test_118 · 119 (RC4-02) 를 돌리고 사본을 바이트 그대로 되돌린다.
- 기준 (변이 없음) = 5 개 OK.  결과 = **25 / 25 잡힘** · 살아남음 0 · 못 걸음 0 · 생성기 rc 0 (전부) · 핀 실패 줄 0 (전부).  잡힌 이유 = 모두 노린 하위 시험의 부류 · 사유 단언 (아래).
- 처음 돌림에서 하나가 남지 않도록 변이 전에 입력 하나를 더했다 (커밋 `f92c33dcc` · PRE_STEP · 호출 0 · KE 읽기 0 · PINCH 단계별 호출 3 — V05 를 잡는 입력 · v2.4 에서 두 하위가 `TECH_RESOURCE != TECH_TOOL` 로 실패).
- 핀 줄 필터 고침: 첫 돌림의 필터가 'PINCH' · 통과 줄 'OK code sha256 pins: 20/20 matched' 까지 잡아 칸이 시끄러웠다 (핀 시험 실패는 0).  실패 줄만 잡게 고친 뒤 새 빈 폴더로 한 번 더 돌린 것이 증거 파일이다 (25 / 25 같음).

| 변이 | 지운 · 약하게 한 것 | 실패 하위 | 잡힌 이유 (단언) |
|---|---|---:|---|
| V01 | `FIRST_REPO_LINE` | 4 | 첫 리포 줄 0 · −5: `TECH_ARM != TECH_TOOL` |
| V02 | `TIMING` | 2 | 시점 'WHENEVER': `TECH_RESOURCE != TECH_TOOL` |
| V03 | `PLACE_OUTSIDE_STEP` | 8 | PRE_STEP + (RELEASE, 5) @ 61645 (재확인 (나)) 등: `TECH_RESOURCE != TECH_TOOL` |
| V04 | `PRE_STEP_OBSERVER_CALLS` | 6 | PRE_STEP + 호출 61645 · 기록 없음 (재확인 (나)) 등 |
| V05 | 위 검사의 단계별 호출 읽기 | 2 | PINCH 단계별 호출 3 입력 |
| V06 | 위 검사의 KE 읽기 칸 | 2 | KE 읽기 2 입력 |
| V07 | `IN_STEP_FORM` (자리 검사만 남김) | 3 | 정확한 사유 단언 (`…:IN_STEP_FORM` 없음 · `…:IN_STEP_PLACE` 만) · test_107 바꾼 기대 |
| V08 | `IN_STEP_PLACE` | 20 | 재확인 (가) 꼴 전부: `TECH_ARM != TECH_TOOL` |
| V09 | TECH-팔 엄격 자리 버림 (모두 비동기 자리) | 4 | (None, None) @ 0 · (HOLD_FREE, 5) @ 61644 의 TECH-팔 입력 |
| V10 | 신호의 비동기 자리 버림 | 4 | 정직 대조 실패 (`TECH_TOOL != TECH_RESOURCE`) |
| V11 | 꼴 (1) 버림 | 8 | 정직 대조 실패 |
| V12 | 꼴 (2) 버림 | 6 | 정직 대조 실패 (실행 기록 대조 포함) |
| V13 | 꼴 (3) · (4) 버림 | 7 | 준비 자리 대조 실패 |
| V14 | 꼴 (5) 다음 단계 버림 | 2 | 대조 (HOLD_FREE, 5) @ 61644 실패 |
| V15 | 꼴 (5) 고리 머리 버림 | 2 | 대조 (None, None) @ 0 실패 |
| V16 | 영수증 경로 호출 지움 | 51 | 영수증 입력 전부 |
| V17 | 실행 기록 경로 호출 지움 | 6 | 실행 기록만 입력 |
| V18 | 맨 `MemoryError` 실행 기록 면제 지움 | 2 | 정직 대조 실패 |
| V19 | 끝 증거 (이어진 원인) 버림 | 2 | 정직 대조 실패 |
| V20 | 끝 증거 (코어 반환 기록) 버림 | 3 | 정직 대조 실패 + test_107 대조 |
| K01 | `software_key_complete` 를 v2.4 규칙으로 (`env_key_problems` 재사용 끊음) | 4 | `'   '` · '미기록' · 옛 '미기록' · 규칙 하위 |
| K02 | 옛 열쇠 완전성 지움 | 1 | 옛 '미기록' + 새 진짜 다른 python |
| K03 | 공백 정규화 지움 (v2.4 의 정규화 없는 비교) | 9 | test_118 공백 꼴 + test_119 실행기 둘 (rc 0 · 일꾼 9 → 기대 rc 2) |
| K04 | 정규화를 앞뒤 공백만으로 | 1 | python 판 안쪽 공백 |
| K05 | BLAS 판 조각 안으로 안 들어감 | 1 | BLAS 판 조각 끝 공백 |

## 8. 돌린 검사

| 검사 | 결과 |
|---|---|
| 가벼운 묶음 `S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3` (최종 시험 파일) | 120 개 돌림 · OK (건너뜀 1 = test_39) · 118.0 s · 시험 sha256 `ab2c43daa0b4fca2…` · 도구 `4002af75c3b0c448…` |
| 새 반만 (RC4-01 뒤 · RC4-02 전) | test_116 · 117 통과 · test_118 · 119 의 하위 13 실패 (RC4-02 전 기대대로) |
| 무거운 test_39 (`TestR3WrapperBitEqual.test_39_wrapper_bit_equal_18_24_36_48c` · 최종 도구 · 한 번) | OK · 250.9 s |
| 동결 r2 회귀 `USER=tester python3 -B -m unittest scripts.test_coating_mpm_stage3b_r2` | 11 개 OK · 129.0 s |
| 생성기 `--check` | `CHECK_OK r3_block.txt md5=044b1a2e255ed696dc9cd1a3738f79ca pins=20` |
| 동결 17 (`7aa3fb519` ↔ HEAD · `evidence/frozen_blob_compare_v25.txt`) | 17 / 17 같음 (blob · 작업 파일 · 목록 sha256) · `git diff --stat 7aa3fb519 HEAD` (17 경로) = 0 줄 |
| 잠긴 코어 · r2 · 3A · 봉인 자료 | 0 바이트 (이 가지의 바뀐 파일 = 도구 · 시험 · 실행기 · 블록 · v25 기록뿐) |
| `__pycache__` | 실행기 시험의 `-I` 자식이 만든 것을 돌릴 때마다 지움 · 커밋 때 0 |

## 9. 'v2.5 해석' (등록 문장에서 바로 나오지 않음 · 두 창이 볼 것)

1. 옛 열쇠도 완전해야 자격이 있다 (옛 열쇠 '미기록' · 공백 = 자격 없음).  L363 은 '기록된 열쇠로 돌릴 수 없을 때' 만 말한다 — 기록된 열쇠가 불완전하면 '바뀌었다' 를 확인할 수 없어 자격 없음으로 읽었다.
2. 공백 정규화 = 모든 공백 제거 (안쪽 포함 · BLAS 판 조각 안까지).  정규화 뒤 같으면 같은 환경.
3. PRE_STEP 에 관측기 호출 ≠ 0 이면 끝 증거 (코어 반환 기록 또는 이어진 원인 `python_cause_type`) 가 있어야 TECH-자원.  없으면 TECH-도구.  정직한 창 (b) (코어가 돌아온 뒤 · 코어 추적기 표시 전에 온 신호 · 비유한 반환 잎 없음 = 반환 기록 없음) 영수증도 TECH-도구가 된다 — 그 결과는 fail-closed `3B0_R3_TECH_HOLD` 이고 틀린 PASS / FAIL 은 아니다.  위조 꼴 (61645) 과 가를 수 없는 이유 = `san.sites` 가 영수증에 없다.
4. 꼴 (4) (첫 준비 (첫 단계, None) @ 0) 이 두 번이면 `REPEAT_EVIDENCE_INCOMPLETE` (v2.4 와 같음 · 바꾸지 않음).
5. 신호 · `MemoryError` · TECH-도구 부류 예외 = 넓은 자리 (꼴 1 – 5) · TECH-팔 부류 = 좁은 자리 (꼴 1 – 4).
6. 맨 `MemoryError` 면제는 cause MEMORY 인 실행 기록에만 (영수증 경로에는 없음).

## 10. 한계 (닫지 않은 것)

- IN_STEP 기록의 관측기 칸은 '호출 ≤ steps_done' 으로만 묶인다 (v2.4 `record_identity_problems` 그대로).
- 첫 리포 줄 · 예외 메시지 (예: L1400 의 "step=") 는 자리에 묶지 않았다 (줄이 None 또는 ≥ 1 인지만 본다).
- `R3R2-P203` 나머지는 손대지 않았다.
- 공백만 다른 열쇠를 가진 옛 런들 = `SOFTWARE_KEYS_NOT_ONE` (정규화 없는 집합 · fail-closed · 자격 없음 쪽).
- 그 밖의 정규화 없는 소프트웨어 열쇠 비교 (다시 돈 판 환경 다름 `RERUN_ENV_DIFFERS` (L3597 부근) · 묶음 다수결 (L3894 부근) · 다시 돌림 계획 (L3956 부근)) 은 정규화하지 않았다.  손으로 고친 공백은 자격 검사에서 막힌다 — 범위 밖.
- 두 창 (Codex · agy) 검토 전 · 이 기계에서만 돌림.

## 11. [미확인] · [추정]

- [미확인] 계산 서버의 Python 판 (탐침 · 시험 = 이 컨테이너 3.13.18 뿐).
- [미확인] v2.5 의 Codex · agy 검토 (아직 없음).
- [미확인] 무거운 test_39 · r2 회귀는 이 기계에서만.
- [추정] CPython 이 창 (b) (코어 반환 뒤 · 추적기 표시 전) · (None, None) @ 0 · 꼴 (5) 자리에서 신호를 넘겨줄 수 있는지 (평가 차단 지점이 3.8 – 3.10 과 3.13 에서 다르다).  도구는 (None, None) @ 0 · 꼴 (5) 를 정직 자리로 받고 (받지 않으면 정직한 끊김이 TECH-도구가 될 수 있어서), 창 (b) 는 끝 증거가 없으면 TECH-도구로 둔다 (해석 3 · fail-closed).

## 12. 등록 문장 질문 (고치지 않음 · 보고에만)

> ✅ 1저자 12-21 16:3x *"권고대로"* (세션 Q5) — 1 = 두 문장을 적는다 · 2 = 해석 3 은 한계로 적는다 · v2.6 없음.  등록 문서는 시험 L110 의 동결 핀 (sha256 `e75a0ef7…`) 이라 본문 대신 등록 보충 `docs/reviews/coating_stage3b0_r3_registration_addendum_v25_20261221.md` 에 적었다 (세션 · 등록 파일 바이트 그대로).

1. L363 · L368 에 '공백만 다른 열쇠 = 같은 환경' · '옛 열쇠가 불완전하면 자격 없음' 을 적을까?
2. PRE_STEP 끝 증거 규칙 (해석 3) 을 등록에 적을까, 아니면 도구가 `san.sites` 를 영수증에 남기게 할까 (v2.6 도구 변경)?

## 13. 독립 짧은 재확인 12-21 (세션 반입 · 이 노트를 쓴 사람 아님)

- 판정문 `recheck_20261221/REPORT.md` · 재현 명령 `recheck_20261221/README.md` · 반입 `6b0d4c414` (조수 가지 `tmp/coat-r3-v25-rc-1221` 의 커밋을 cherry-pick -x · 판정 = 노트 읽기 전).
- 새 P1 셋 = `R3RC5-P101` · `R3RC5-P102` · `R3RC5-P103` (원장 · open) — 셋 다 v2.4 = v2.5 (같은 부류가 덜 닫힘) · 손으로 고친 기록에서만 판정이 바뀜 · 정직 경로 판정 바이트 같음.
- 지난 네 항목 = `R3RC4-P102` · `R3T-P105` · `R3V23-P104` 닫힘 · `R3RC4-P101` 부분 (→ open · claimed_fixed_sha 유지).
- 세션 재현 (반입 전 · 리포 밖 사본 · 같은 탐침) = `counter_attacks_v25` · `place_attacks_v25` · `key_attacks_v25` 세 출력이 `recheck_20261221/out/*_v25_v25.txt` 와 바이트 같음.
- 처분 = ✅ 1저자 12-21 18:2x *"권고대로"* = v2.6 기록 꼴 검사 하나 (조수 · 시험 먼저) → 내부 재확인 없이 두 창.
