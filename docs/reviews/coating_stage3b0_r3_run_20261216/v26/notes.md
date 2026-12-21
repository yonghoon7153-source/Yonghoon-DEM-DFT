# 코팅 3B-0 r3 도구 v2.6 — 고침 기록 (2026-12-21 · DEVELOPMENT_DATA_ONLY · 판정 아님 · 등록 런 0)

- 범위: v2.5 독립 재확인 (`docs/reviews/coating_stage3b0_r3_run_20261216/v25/recheck_20261221/REPORT.md` §2) 의 새 P1 셋 + 같은 보고 '관찰' 의 P3 후보 하나.  RC5-01 = 원장 `R3RC5-P101` · RC5-02 = `R3RC5-P102` · RC5-03 = `R3RC5-P103` · P3 = 첫 리포 함수 None · 'other' · `locked_core` 꼴 (탐침 L06 – L08).  같은 보고 §1 이 `R3RC4-P101` 의 '남은 것' 으로 적은 세 꼴 ((a) 잠긴 모듈 + 첫 줄 None · (b) 원인 이름 '' · 공백 · (c) PRE_STEP 세는 칸 음수 · 상한 초과 · 목록) 은 RC5-02 · RC5-01 그대로다 (§3).  그 밖 (`R3R2-P203` 나머지 · v2.5 기록 §10 한계) 은 손대지 않았다.
- 원칙 (브리프 §0): 가드 · 판정 코드가 읽는 기록 칸은 기록기가 실제로 쓸 수 있는 꼴 · 범위 · 글자만 받는다.  그 밖 꼴은 어디서 읽든 TECH-도구 (등록 L350 = 독립 기록 훼손) 이고 사유가 칸 이름을 단다.  기록기 코드가 정본이다 — 규칙마다 쓰개 줄 (줄 번호 + 함수 + 줄 글) 을 표로 인용하고, 시험 test_125 가 그 인용을 도구 파일에서 다시 읽는다 (쓰개 줄이 움직이거나 바뀌면 시험이 실패한다).
- 가지 `tmp/coat-r3-v26-1221` (기반 `44bd559f3`) · push 없음.  원장 · 클레임 · 진행 기록 · CLAUDE.md · README · 등록 초안 · 등록 보충 v25 · v25 기록 · 재확인 폴더 = 0 줄.
- 환경: 이 컨테이너 Python 3.13.18 · NumPy 2.5.3 · threadpoolctl 3.8.0 · 서버 0 · 실제 제출 0 (가짜 Slurm) · GPU 0 · 네트워크 0 · OS 신호 0 (신호 = 같은 프로세스 안의 `TerminationSignal`).  스레드 1 · `python3 -B` · `__pycache__` 지움.
- 적색 기록 = `tests_first_red_20261221.md` (시험만 바꾼 커밋 `ea9af8a7d` 를 v2.5 도구로 돌린 결과 · 줄마다 첫 예외 줄 = `evidence/tests_first_red_failures_v25.txt`).  그 기록의 '관찰기' = 이 노트의 '관측기' (`R3Observer`).
- 브리프대로 내부 재확인 없이 바로 두 창 (Codex · agy) 에 간다.  그래서 `evidence/` 만으로 다시 돌릴 수 있게 했다 — 명령 = §8 · 한 번에 다시 만들기 = `evidence/scripts/run_evidence.sh` (출력과 커밋된 파일을 바이트 대조).

## 0. 한 줄 요약

RC5-01 · RC5-02 · RC5-03 · P3 = 기록 꼴 검사 하나 (`record_form_problems` · 칸 → 규칙표 `RECORD_FORM_RULES` · 쓰개 줄표 `RECORD_WRITER_LINES`) 로 고침 · 적색 = 하위 실패 114 + 오류 3 (시험 함수 8) → 가벼운 묶음 127 개 OK (건너뜀 1 = 무거운 test_39) · 변이 59 개 중 58 잡힘 (살아남음 = 대조 N00 하나 · 핀 실패 0) · 동결 17 같음 (17/17) · `--check` = `CHECK_OK pins=20` · 무거운 test_39 OK · 동결 r2 회귀 11 개 OK.

탐침 (§6 · 줄 대조표 `evidence/probe_verdicts_v25_v26.txt`) — 브리프 §2 의 '바뀐 줄 = §1 줄만' 에 대해 바뀐 줄을 모두 적는다:

| 묶음 | 바뀐 줄 | 그 밖 |
|---|---|---|
| 정직 회귀 (브리프 §2 목록) | `probes_items` 의 'P102 real_projection_calls -1' 한 줄 = 사유만 (v2.4 재확인 항목 P102 의 손으로 만든 calls −1 공격 줄 · 판정 TECH_TOOL · `FIX_TOOL_NEW_PIN` 그대로) | `honest_runs` 10 · `honest_inf2` 7 · `cuts_any` 22 · `cuts_pos` 22 · `exc_place_probe4` 5 · `mem_honest` 18 (M01 – M06) = 바이트 같음 · `probes_items` 나머지 45 줄 같음 |
| 탐침 셋 (`counter_attacks` · `place_attacks` · `key_attacks`) | 부류 34 = §1 줄 33 (Q02 – Q07 × 2 · L01 × 2 · L06 · L07 · L08 · O07 · C01 · C02 · key B × 8 · C × 4 · F × 1) + 같은 입력 줄 O05 (PRE_STEP calls −1 = Q02) · 사유만 4 = 이미 TECH_TOOL 인 줄 O02 · O03 · O04 (`PRE_STEP_OBSERVER_CALLS` 더함) · C04 (원인 int 5 · `PYTHON_CAUSE_TYPE` 더함) | 대조 (Q01 · Q08 · key A × 16 · C1 · C2 · C `['1','']` · C `['1','0']` · D · E · F NBSP · place 의 그 밖 줄) = 같음 |
| 그 밖 탐침 | `exc_place_probe3` 부류 1 = 세는 칸 없는 영수증 (시험 도우미 `calls=None`) 의 '정직' 줄 (§9 해석 1) · 사유만 2 (같은 `calls=None` 꼴 · 이미 TECH_TOOL) | `exc_place_probe` 25 · `exc_place_probe2` 10 · `env_key_probe` 7 = 바이트 같음 |

합계 = 부류 35 · 사유만 7.  그 밖에 `counter_attacks` · `place_attacks` 의 주석 · 글 줄 12 가 바뀐다 = 탐침이 찍는 `exception_place_problems` 사유 목록 (`codes [] → ['PRE_STEP_OBSERVER_CALLS']` · `['FIRST_REPO_FRAME']` 등 · 같은 줄의 `classify_exception` 부류는 그대로).

## 1. 커밋 표

| # | 커밋 | 무엇 | 바뀐 줄 |
|---|---|---|---|
| 1 | `ea9af8a7d` | 시험 먼저 — test_120 – test_126 (새 반 `TestR3V26RecordForm`) + 옛 시험 넷 (§5) | 시험 +764 / −4 |
| 2 | `ac233fb5b` | 적색 기록 (v2.5 도구 · 127 개 돌림 · 하위 실패 114 + 오류 3 · 대조 32 통과) | 기록 +48 |
| 3 | `6f7d9692e` | 도구 고침 (꼴 검사 하나 · 세는 칸 세 자리 · 예외 꼴 · 열쇠 글자) + 생성기 다시 돌림 (실행기 · 블록) | 도구 +260 / −6 · 실행기 1 줄 · 블록 2 줄 |
| 4 | `91e34a43f` | 첫 변이 돌림 뒤 시험 입력 둘 더 (K03 · W28 · §7) — 도구 · 실행기 · 블록 0 줄 | 시험 +17 |
| 5 | (이 기록 커밋) | 이 노트 · `evidence/` · `mutants_v26.py` | 기록만 |

- 실행기 · 블록은 도구 커밋에서 생성기 (`python3 -B scripts/make_coating_stage3b0_r3_block.py` · 인자 없음) 로만 다시 썼다.  기반과의 차이 = 도구 sha256 핀 한 줄 + md5 관문 한 줄뿐 (`evidence/changed_files_v26.txt`).  시험 파일은 실행기 핀에 없다 → 커밋 4 뒤에 생성기를 다시 돌릴 일이 없다 (`--check` 그대로 · §8).

## 2. 지문 (v2.5 → v2.6)

| 파일 | v2.5 (`44bd559f3`) | v2.6 (`91e34a43f`) |
|---|---|---|
| 도구 `scripts/coating_mpm_stage3b0_r3.py` | sha256 `4002af75c3b0c448…9d1a0aa2` · 5,345 줄 | sha256 `cd40cfbb2a60b910…c5375b27` · 5,599 줄 (`6f7d9692e` 와 같음) |
| 시험 `scripts/test_coating_mpm_stage3b0_r3.py` | sha256 `ab2c43daa0b4fca2…0451cf5f` · 7,593 줄 | sha256 `e69fb6dab460acca…81bb7eda` · 8,370 줄 (`ea9af8a7d` = `6f7d9692e` 은 `26ce0704d2cb09cc…4bbefd90` · 8,353 줄) |
| 실행기 `r3_run.sh` | sha256 `92256764075572c3…8b735cfd` · md5 `044b1a2e255ed696dc9cd1a3738f79ca` | sha256 `0f6c693d2e644334…134f1bee` · md5 `7467fae41dd19ff84f52952da505466f` |
| 블록 `r3_block.txt` | sha256 `30e9a2b2da2b8daf…e7f3c8a5` | sha256 `09b728b0b0455335…7462428c` |
| 생성기 `scripts/make_coating_stage3b0_r3_block.py` | sha256 `0899f7bcb2d55c10…ebb955fe` | 같음 (0 줄) |

- 전체 sha256 = `evidence/changed_files_v26.txt`.  `python3 -B scripts/make_coating_stage3b0_r3_block.py --check` → `CHECK_OK r3_block.txt md5=7467fae41dd19ff84f52952da505466f pins=20`.
- (참고) v2.5 기록 §2 의 도구 v2.5 줄임 꼴 `…7d1a0aa2` 는 손으로 줄이다 틀린 것이다 (전체 sha256 끝 8 글자 = `9d1a0aa2`).  v25 기록은 고치지 않았다.

## 3. 고친 것 ↔ 등록 줄 ↔ 도구 자리 ↔ 닫은 시험

등록 = `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` (sha256 `e75a0ef7…` · 고치지 않음).  도구 줄 = v2.6 (HEAD).  L1555 위 줄은 v2.5 와 같다.

### RC5-01 (`R3RC5-P101` · 관측기 세는 칸)

| 고친 것 | 등록 줄 | 도구 자리 | 닫은 시험 |
|---|---|---|---|
| classify 4 단계: 세는 칸 셋 (`real_projection_calls` · `extra_observation_calls` · `calls_by_phase`) 을 꼴 검사 · 칸마다 이름 붙은 사유 `OBSERVER_COUNTERS_INVALID:<칸>` (TECH-도구).  v2.5 는 `calls` 가 `_counter` 에서 None 이면 오류 상한만 꺼졌다 | L350 (독립 기록 훼손 = TECH-도구 · 가장 앞섬) | `classify_attempt` 4 단계 L3550 | test_120 (전체 런) · test_121 (4 단계 다섯 꼴) |
| IN_STEP 결속 (calls ≤ steps_done): calls 가 기록기 꼴이 아니면 건너뛰지 않고 `OBSERVER_COUNTERS_INVALID:real_projection_calls` (identity 사유 → `NONFINITE_RECORD_IDENTITY:OBSERVER_COUNTERS_INVALID:real_projection_calls`) | L350 · L351 | `record_identity_problems` L2688 – L2689 | test_120 Q07 (두 번 = v2.5 결정적 FAIL) · test_121 결속 여섯 꼴 |
| PRE_STEP 가드: 기록기 꼴이 아닌 세는 칸 = '0 아님' (v2.5 는 −1 · 10¹²+1 · 목록 꼴을 0 처럼 넘김) | L350 · L343 (정직한 끊김은 그대로 TECH-자원) | `exception_place_problems` L2613 (`:PRE_STEP_OBSERVER_CALLS`) | test_117 (옮긴 줄) · test_120 Q02 – Q06 · O07 · test_121 가드 열셋 꼴 |
| 세 자리가 같은 한 함수를 부른다 | — | `record_form_problems` L1741 (규칙 `counter` · `counter_table`) | test_126 (대역 감시 · 부른 함수 이름) |

### RC5-02 (`R3RC5-P102` · 예외 기록) · P3 (같은 보고 '관찰')

| 고친 것 | 등록 줄 | 도구 자리 | 닫은 시험 |
|---|---|---|---|
| 첫 리포 틀: 모듈 · 줄 · 함수 셋 다 채움 (모듈 = 빈 아닌 str) 또는 셋 다 None | L350 · L351 (예외 귀속 = 종류 · 첫 리포 모듈 · 단계 · 걸음) | `_rf_frame` L1686 → `EXCEPTION_PLACE_NOT_ON_SCHEDULE:FIRST_REPO_FRAME` | test_122 L01 · L06 (함수 None) · 모듈 None 인데 줄 · 함수 |
| 이어진 원인 이름: None 또는 `type(cause).__name__` 꼴 (NFKC 식별자 · 빈 · 공백 · 서식 글자 · 전각 없음) | L350 · L351 | `_rf_type_name` L1709 · `_name_form` L1670 → `:PYTHON_CAUSE_TYPE` | test_122 C01 · C02 · IN_STEP 원인 '' · 'Arithmetic Error' · 'ArithmeticError' + ZWSP · 전각 'Ａrithmetic…' (대조 C03 'ArithmeticError' = TECH-자원 그대로) |
| P3: 첫 리포 함수 = 그 모듈의 코드 객체 이름 (잠긴 파일 = 그 파일에 실제로 있는 이름 · 그 밖 = 이름 꼴 또는 합성 이름) | L350 ('어느 칸이든' 읽기 · 재확인 보고의 [해석]) | `_rf_code_name` L1693 · `module_code_names` L1647 → `:FIRST_REPO_FUNCTION` | test_122 L07 · 'grid_ke' (3A 이름) · test_126 (합성 이름 줄 · 91e34a43f) |
| P3: `locked_core` = 정확히 `first_repo_module in LOCKED_CORE_FILES` (칸 없음 = 모듈 없는 맨 MemoryError 기록뿐) | L350 | `_rf_locked_core` L1702 → `:LOCKED_CORE` | test_122 L08 · 칸 없음 · 잠금 아닌 모듈에 True |
| 같은 꼴 검사를 일꾼의 맨 MemoryError 실행 기록에도 (그 기록에 함수 · locked_core True · 원인 '' 가 있으면 TECH-도구) | L346 (영수증 없으면 실행 기록) · L350 | `exception_place_problems` L2601 (맨 기록) · L2603 (그 밖 기록) | test_122 맨 기록 셋 |
| `classify_exception`: 모듈이 str 가 아니면 잠긴 파일 아님 (v2.5 = `TypeError: unhashable type: 'list'`) | — | L1555 | test_122 모듈 `['x']` |

### RC5-03 (`R3RC5-P103` · 환경 열쇠 글자)

| 고친 것 | 등록 줄 | 도구 자리 | 닫은 시험 |
|---|---|---|---|
| 소프트웨어 열쇠 네 칸 = `env_record` 가 쓰는 글자 · 꼴만 (공백 지운 뒤 읽음).  폭 없는 · 서식 글자 · 전각 · 다른 숫자 체계 · BLAS 조각 안 '.' · '+' · '-' = 기록 훼손 → 환경 교체 자격 없음 `SOFTWARE_KEY_FORM:<old\|new>.<칸>` → 둘째 판 팔 TECH-도구 `ENV_CHANGE_NOT_ELIGIBLE_SOFTWARE_KEY_FORM` (`_err_code` L3956 = 첫 오류의 앞 대문자 토막 · 전체 오류 목록 = 팔 기록의 `env_change_errors` L4138) → `3B0_R3_TECH_HOLD` | L363 · L368 · L350 | `software_key_change_problems` L1772 · `env_change_eligibility` (6) L4053 (v2.5 규칙 다음) | test_123 (사후 여섯 · 사전 열다섯) |
| BLAS 이름 대소문자만 다름 = 같은 환경 → `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` | L363 | 같은 함수 (BLAS 이름을 소문자로 접어 비교) | test_123 C 'Synthetic' · 옛 'SYNTHETIC' · test_124 |
| 사전 · 사후 · 실행기 `--run` 관문 = 같은 한 함수 (v2.5 길 그대로) | L363 | `env_change_plan` L4070 (사후) · `env_change_allowed_now` L4219 (사전) · `run_attempt_problems` L4234 · 실행기 `rerun-env` → `--env-change-check` → 모두 `env_change_eligibility` | test_124 (`--run` · `--env-change-check` 둘 다 rc 2 · 일꾼 0 · 제출 0) |

- 인용 표류: test_125 — 규칙표의 쓰개 줄 인용 (줄 번호 · 그 줄을 품은 가장 안쪽 def / class · `strip()` 뒤 줄 글) 이 도구 파일의 그 줄과 같다 (35 하위).

## 4. 칸 → 규칙 (쓰개 줄 = v2.6 줄 · 함수)

| 기록 | 칸 | 규칙 | 받는 꼴 | 쓰개 줄 | 읽는 곳 → 사유 |
|---|---|---|---|---|---|
| 관측기 보고 | `real_projection_calls` | `counter` | 있음 · native int 0 ≤ v ≤ 10¹² (bool · float · 문자열 아님) | L1002 `R3Observer.__init__` (0) · L1074 `R3Observer.wrap._r3_blade_observer` (+= 1) · L1261 `R3Observer.report` · L1924 `run_r3_arm` (`rep = obs.report(core)` — try / finally 뒤 · 늘 돈다) · L1841 `build_receipt` (`"observer": report,`) · L5353 `_run_one_worker` (보고 없는 길 = 관측기 None → `OBSERVER_MISSING`) | classify 4 단계 → `OBSERVER_COUNTERS_INVALID:<칸>` · IN_STEP 결속 → `…:real_projection_calls` · PRE_STEP 가드 → `:PRE_STEP_OBSERVER_CALLS` |
| 관측기 보고 | `extra_observation_calls` | `counter` | 같음 | L1003 (0) · L1055 `R3Observer._extra` (+= 1) · L1262 · L1924 · L1841 · L5353 | classify 4 단계 · PRE_STEP 가드 |
| 관측기 보고 | `calls_by_phase` | `counter_table` | dict · 열쇠 = str (상 이름) · 값 = 위 `counter` | L1097 `R3Observer._stats` (0) · L1126 `R3Observer.on_step` (+= 1) · L1259 · L1263 `report` · L1924 · L1841 · L5353 | classify 4 단계 · PRE_STEP 가드 |
| 예외 기록 | 첫 리포 틀 (모듈 · 줄 · 함수) | `frame` | 셋 다 채움 (모듈 = 빈 아닌 str · 줄 자신의 꼴 = v2.5 `FIRST_REPO_LINE`) 또는 셋 다 None | L1407 · L1408 `_first_repo_frame` · L5349 `_run_one_worker` (맨 MemoryError 기록 = 모듈 None · 줄 · 함수 칸 없음) | `exception_place_problems` → `:FIRST_REPO_FRAME` |
| 예외 기록 | `first_repo_function` | `code_name` | 잠긴 파일 = `module_code_names(파일)` (`<module>` · def · async def · class 이름 · 그 파일에 있는 lambda · 생성기 식 · 내포의 합성 이름) · 그 밖 = NFKC 식별자 꼴 또는 합성 이름 여섯 · None = `frame` 이 가른다 | L1407 (`fr.f_code.co_name`) | → `:FIRST_REPO_FUNCTION` |
| 예외 기록 | `locked_core` | `locked_core` | 정확히 `first_repo_module in LOCKED_CORE_FILES` (bool) · 칸 없음 = 모듈 None 일 때만 | L1536 `attribute_exception` · L5349 | → `:LOCKED_CORE` |
| 예외 기록 | `python_cause_type` | `type_name` | None 또는 NFKC 식별자 꼴 | L1537 `attribute_exception` (`type(cause).__name__`) | → `:PYTHON_CAUSE_TYPE` |
| 소프트웨어 열쇠 (공백 지운 뒤) | `python_version` | `python_version` | ASCII 글자 · 숫자 · '_' · '.' · '+' 만 (CPython `platform._sys_version_parser` = `[\w.+]+` + `re.ASCII` · 3.13.18 에서 확인) | L759 `env_record` (`platform.python_version()`) | `env_change_eligibility` (6) → `SOFTWARE_KEY_FORM:<old\|new>.python_version` |
| 같음 | `numpy_version` | `numpy_version` | ASCII 글자 · 숫자 · '.' · '+' · '!' · '_' · '-' 만 [추정 · PEP 440 판 글] | L761 `env_record` (`str(np.__version__)`) | → `…numpy_version` |
| 같음 | `blas_name` | `blas_name` | ASCII 글자 · 숫자 · '.' · '_' · '+' · '-' 만 [추정 · NumPy meson 빌드 의존 이름] · 대소문자만 다르면 같은 환경 | L754 `env_record` (`np.show_config(mode="dicts")` 의 Build Dependencies) · L781 `env_key` | → `…blas_name` · 대소문자만 = `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` |
| 같음 | `blas_version` | `blas_parts` | 빈 아닌 목록 · 조각마다 빈 아닌 · 보이는 ASCII 에서 '.' · '+' · '-' 뺌 | L753 · L754 `env_record` (`re.split(r"[.+-]", ver)` · `if p`) · L782 `env_key` | → `…blas_version` |

- 규칙표에 칸이 있는 기록이 표가 아니면 (dict 아님) 그 기록의 칸 모두가 문제다 (`record_form_problems` L1741).
- 정규식은 `\d` · `\w` 를 쓰지 않고 ASCII 꼴을 적었다 (`\d` · `\w` 는 다른 숫자 체계 · 글자를 받는다).

## 5. 바꾼 옛 기대 (넷 · 쓰개 줄 근거 · 적색 기록 §3 과 같음)

| 시험 | 바꾼 것 | 쓰개 근거 | v2.5 결과 |
|---|---|---|---|
| test_117 | 정직 줄 "PRE_STEP signal, calls not reported" → 거부 줄 (사유 `PRE_STEP_OBSERVER_CALLS`) · docstring 한 문장 | `R3Observer.report` L1259 – L1263 이 세는 칸 셋을 **모든** 보고에 쓴다 · `run_r3_arm` 은 늘 `rep = obs.report(core)` (L1924) · `build_receipt` `"observer": report,` (L1841) · 보고 없는 길 = 일꾼 `build_receipt(spec, None, None, …)` (L5353) = 관측기 None → `OBSERVER_MISSING` ⇒ 세는 칸 없는 관측기 = 쓰개가 쓸 수 없는 꼴 | 옮긴 줄 두 하위 적색 |
| test_58 | 대역 `same_ex` 에 `first_repo_function` 채움 | `_first_repo_frame` L1407 / L1408 | 9 하위 통과 |
| test_65 | 관측기 대역에 세는 칸 셋 (3 · 6 · `{"PINCH": 3}`) | `report` L1261 – L1263 | 3 하위 통과 |
| test_79 | 같음 | 같음 | 15 하위 통과 |

- 커밋 4 (`91e34a43f`) 는 새 시험 test_123 · test_126 에 입력만 더했다 (§7) — 옛 기대 0 줄.

## 6. 탐침 v2.5 → v2.6 (`evidence/probe_verdicts_v25_v26.txt` · 원 출력 `evidence/probes/`)

- 사본: v2.5 = `git archive 44bd559f3` (도구 `4002af75…`) · v2.6 = `git archive 6f7d9692e` (도구 `cd40cfbb…`).  탐침 = 재확인 폴더 `v25/recheck_20261221/scripts/` 의 14 개를 그 폴더 `run_in.sh` 로 (사본 경로 = 재확인 `copies_check.sh` 의 경로).  v2.5 출력 = 재확인 `out/` 파일과 바이트 같음.  stderr 차이 = 사본 경로가 든 RuntimeWarning 줄뿐 (경로를 지우면 같음).
- 탐침은 시험 파일 (`scripts/test_coating_mpm_stage3b0_r3.py`) 의 도우미를 import 한다.  커밋 4 의 시험 파일로도 다시 돌려 14 개 출력이 `6f7d9692e` 사본 출력과 바이트 같음을 확인했다 (`evidence/probes_final_copy_v26.txt`).
- `exc_place_probe3` 은 시도 1 도구 사유와 끝 사유를 앞 둘만 찍는다 (`res[0]["tech_reasons_tool"][:2]` · `[:2]`) — 그 탐침의 줄 대조는 앞 둘로만 한 것이다.  `key_attacks` 는 사후 판정 · 부류만 찍고 사후 사유는 찍지 않는다 (사후 사유 = test_123 이 단언).
- 합계: 탐침 14 · 바이트 같음 9 · 부류가 바뀐 줄 35 · 사유만 바뀐 줄 7 · 주석 · 글 줄 12.

| 탐침 | v2.5 → v2.6 |
|---|---|
| `counter_attacks` (RC5-01) | Q02 – Q07 × (한 번 + 깨끗 · 두 번) = 12 줄: PRE_STEP Q02 – Q06 = TECH_RESOURCE / PASS → TECH_TOOL / `3B0_R3_TECH_HOLD` (사유 `…:PRE_STEP_OBSERVER_CALLS` + `OBSERVER_COUNTERS_INVALID:<칸>` · verify rc 2) · IN_STEP Q07 (calls −1) = 한 번 PASS · 두 번 결정적 FAIL `3B0_R3_HOLD` → 둘 다 TECH_HOLD (`NONFINITE_RECORD_IDENTITY:OBSERVER_COUNTERS_INVALID:real_projection_calls`).  대조 Q01 (호출 0) · Q08 (정직 61645) = 그대로 |
| `place_attacks` (RC5-02 · P3) | 부류 9 줄: L01 × 2 (`FIRST_REPO_FRAME`) · L06 (함수 None → `FIRST_REPO_FRAME`) · L07 (`FIRST_REPO_FUNCTION`) · L08 (`LOCKED_CORE`) · O05 (PRE_STEP calls −1 = Q02 와 같은 입력) · O07 (`calls_by_phase` 목록) · C01 · C02 (`PYTHON_CAUSE_TYPE`) — 한 번 + 깨끗: v2.5 = 시도 1 TECH_ARM (L 줄) · TECH_RESOURCE (O · C 줄) · `3B0_R3_PASS` → v2.6 = 시도 1 TECH_TOOL · `3B0_R3_TECH_HOLD` · verify rc 2 · L01 두 번: v2.5 도 `3B0_R3_TECH_HOLD` (시도 TECH_ARM × 2 · verify rc 0) → v2.6 시도 TECH_TOOL × 2 · rc 2.  사유만 4 줄: O02 · O03 · O04 (이미 TECH_TOOL · `PRE_STEP_OBSERVER_CALLS` 더함) · C04 (원인 int 5 · `PYTHON_CAUSE_TYPE` 더함).  C03 ('ArithmeticError' · 쓰개가 쓸 수 있는 이름) 과 F 줄 · 그 밖 = 그대로 |
| `key_attacks` (RC5-03) | 부류 13 줄: B × 8 (python 끝 서식 · 폭 없는 글자 일곱 · BLAS 조각 + ZWSP) · C × 4 (전각 숫자 · 아라비아-인도 숫자 · 조각 `['1.0']` · BLAS 이름 'Synthetic' (대소문자만 → `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE`)) · F (옛 python + ZWSP · 새 = 정직한 옛 열쇠): v2.5 = 사전 `[True, []]` · 사후 `3B0_R3_PASS` · 가드 통과 → v2.6 = 사전 `[False, ['SOFTWARE_KEY_FORM:<old\|new>.<칸>']]` ('Synthetic' = `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE`) · 사후 `3B0_R3_TECH_HOLD` (`['TECH_TOOL']` · 도구 사유 = `ENV_CHANGE_NOT_ELIGIBLE_SOFTWARE_KEY_FORM` / `…_SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE`) · `--run` 가드 = 사전과 같은 사유.  그대로: A × 16 (v2.5 공백 줄) · C1 · C2 (진짜 새 환경 = PASS) · C `['1','']` · C `['1','0']` · D × 5 · E × 4 · F NBSP |
| `exc_place_probe3` (v2.4 재확인 (나)) | 부류 1 줄: "PRE_STEP signal, honest \| then clean" = PASS → TECH_HOLD.  원인 = 이 탐침의 영수증은 시험 도우미가 `calls=None` 으로 만들어 관측기에 세는 칸이 **없다** (쓰개가 쓸 수 없는 꼴 · §5 test_117 과 같은 근거).  v2.4 재확인이 '정직' 이라 부른 것은 신호 자리이고 관측기가 아니다.  사유만 2 줄 (이미 TECH_TOOL `PLACE_OUTSIDE_STEP` · 같은 `calls=None` 꼴에 `PRE_STEP_OBSERVER_CALLS` 더함) |
| `probes_items` (v2.4 재확인 22 항목) | 사유만 1 줄: P102 `real_projection_calls` −1 = 이미 TECH_TOOL · `OBSERVER_COUNTERS_INVALID:real_projection_calls` 가 앞에 붙음 |
| 바이트 같음 (정직 회귀) | `exc_place_probe` 25 · `exc_place_probe2` 10 · `exc_place_probe4` 5 · `env_key_probe` 7 · `honest_runs` 10 · `honest_inf2` 7 · `cuts_any` 22 · `cuts_pos` 22 · `mem_honest` 18 (M01 – M06) |

- 브리프 §2 의 정직 회귀 목록 (honest_runs 10 · honest_inf2 7 · cuts 22 + 22 · probes_items 46 · probe4 5 · M01–M05) 가운데 `probes_items` 는 바이트 같음이 아니다 — 바뀐 1 줄은 손으로 고친 'P102 real_projection_calls -1' 이고 판정 (TECH_TOOL · `FIX_TOOL_NEW_PIN`) 은 같다.  나머지 45 줄 바이트 같음.  `mem_honest` 는 M01 – M06 (18 줄) 모두 바이트 같음.

## 7. 변이 결과 (`evidence/mutants_v26.jsonl` · 스크립트 `mutants_v26.py` · 첫 돌림 `evidence/mutants_v26_run1.jsonl`)

- 방법: r3 변이 도구 (`docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py` 의 `_copy_tree` · `_env` · `_clear_pyc` · `_maker` · `_test_ids`) 로 스크래치 사본을 만들고, 변이마다 도구 한 곳을 바꾼 뒤 사본에서 생성기를 다시 돌린다 (실행기 핀이 변이 도구를 따라가므로 핀 검사가 판가름하지 않는다).  노린 시험만 돌리고 사본을 바이트 그대로 되돌린다.
- 목록: V01 – V20 · K01 – K05 = v2.5 목록 그대로 (`docs/reviews/coating_stage3b0_r3_run_20261216/v25/mutants_v25.py` 와 같은 옛 글 · 새 글 · v2.6 도구에서도 대상 글이 한 번씩 나온다) · N00 = 한 줄 중립 주석 (대조 · 살아남아야 함) · W01 – W33 = v2.6 꼴 검사 (규칙 · 세 자리 · 열쇠 검사를 하나씩 지우거나 약하게 · 또는 쓰개보다 엄격하게 = 정직 대조가 실패해야 함).  W 와 N 은 한 줄을 한 줄로 바꾼다 — 쓰개 줄 번호가 그대로라 인용 표류 시험 test_125 가 W 를 잡을 수 없다 (잡히면 따로 적게 했다 · 0 건).
- 기준 (변이 없음) = 12 개 OK.  **최종 = 59 개 중 58 잡힘** · 살아남음 = N00 하나 (대조) · 못 걸음 0 · 생성기 rc 0 (전부) · 핀 실패 줄 0 (전부) · W 의 실패에 test_125 0 건.
- 첫 돌림 (커밋 3 도구 · 시험 = 커밋 3) = 56 잡힘 · 살아남음 K03 · N00 · W28.
  - K03 (v2.5 공백 정규화 지움 = 날 비교): v2.6 의 열쇠 꼴 검사가 같은 입력을 거부해서 판정이 같았다.  가르는 입력은 하나뿐 — 공백을 지우면 같고 둘 다 쓸 수 없는 글자를 가진 두 열쇠: v2.6 = v2.5 사유 `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` 하나 (v2.5 규칙이 먼저 · test_118 이 불완전 열쇠에 이미 박은 차례) · K03 = 꼴 사유.  test_123 에 그 하위를 더하고 (커밋 4) K 변이가 test_123 · test_124 도 돌게 했다 (`T02K`).
  - W28 (잠긴 파일의 lambda · 생성기 식 · 내포 이름을 버림): 잠긴 파일의 합성 이름을 쓰는 입력이 없었다.  test_126 에 '3B 의 `<genexpr>`' (받음) · '3A 의 `<lambda>`' (받음) · '3B 의 `<lambda>`' (3B 에 lambda 없음 → 거부) 줄과 `module_code_names` 단언을 더했다 (커밋 4).
- 수 차이 (v25 기록 ↔ v26 기록 · 이름 대조 = `evidence/mutant_labels_v25_v26.txt` · 스크립트 `evidence/scripts/mutant_labels_v25_v26.py`).  기록은 실패 하위 이름을 앞 12 (v25) · 16 (v26) 개만 남겨, 잘린 V08 · V16 은 `git archive 44bd559f3` · `91e34a43f` 사본에서 같은 변이를 다시 돌려 이름을 모두 대조했다:
  - V02 2 → 1: v25 에만 test_117 [twice: signal timing 'WHENEVER'] · V03 8 → 6: v25 에만 test_117 [twice: PRE_STEP signal + phase step -1] · [twice: PRE_STEP signal + place (RELEASE, 5) @ 61645 (recheck (나))].  이 'twice' 셋은 모두 시험 도우미 `calls=None` (세는 칸 없는 영수증) 이라 v2.6 에서는 노린 가드를 지워도 `PRE_STEP_OBSERVER_CALLS` · `OBSERVER_COUNTERS_INVALID` 로 두 시도가 TECH_TOOL 이고, 'twice' 하위는 부류만 단언한다 (`_rejected` L7263 – L7268).  사유를 단언하는 'once' 하위는 그대로 실패한다 = 변이는 여전히 잡힌다.
  - V04 6 → 7: v26 에만 test_117 의 옮긴 줄 [once + clean attempt 2: PRE_STEP signal, calls not reported …] (§5).
  - V16 51 → 49: v25 에만 위 'twice' 셋 · v26 에만 V04 의 옮긴 줄 하나 (−3 + 1).  V08 20 = 20: 이름까지 같음.
  - K03 9 → 1: v25 에만 test_118 공백 줄 일곱 + test_119 둘 (v2.6 꼴 검사가 같은 입력을 거부해 판정이 같다) · v26 에만 test_123 모서리 하위 (위 '첫 돌림' 의 K03).
  - 그 밖 V · K 19 개 = 이름까지 같음.
- 관찰: v2.6 에서 v2.5 열쇠 변이 K01 · K02 · K04 · K05 는 **사유 단언으로만** 잡힌다 (v2.6 꼴 검사가 같은 입력을 `SOFTWARE_KEY_FORM:…` 으로 거부 — 판정은 같음) · K03 은 모서리 하위로만.  즉 v2.5 열쇠 규칙 줄은 판정으로는 v2.6 꼴 검사에 덮인다 (사유 차례가 그 줄을 박는다).

| 변이 | 바꾼 것 | 실패 하위 | 시험 | 잡힌 이유 (단언) |
|---|---|---:|---|---|
| V01 – V20 | v2.5 RC4-01 목록 그대로 (대상 · 글 = v2.5 기록 §7) | 4 · 1 · 6 · 7 · 2 · 2 · 3 · 20 · 4 · 4 · 8 · 6 · 7 · 2 · 2 · 49 · 6 · 2 · 2 · 3 | test_107 · 116 · 117 | v2.5 와 같은 부류 · 사유 단언 (v25 기록과 수가 다른 넷 V02 · V03 · V04 · V16 = 위 '수 차이') |
| K01 | `software_key_complete` 를 v2.4 규칙으로 | 4 | test_118 | `'   '` · '미기록' · 옛 '미기록': `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` 없음 (`SOFTWARE_KEY_FORM:…` 만) |
| K02 | 옛 열쇠 완전성 지움 | 1 | test_118 | 옛 '미기록' + 새 진짜 다른 python: 같은 사유 단언 |
| K03 | 공백 정규화 지움 (날 비교) | 1 | test_123 | 공백 지우면 같고 둘 다 ZWSP: `['SOFTWARE_KEY_FORM:old.python_version', 'SOFTWARE_KEY_FORM:new.python_version'] != ['SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE']` |
| K04 | 정규화 = 앞뒤 공백만 | 1 | test_118 | python 판 안쪽 공백: 같은 사유 단언 |
| K05 | BLAS 판 조각 안으로 안 들어감 | 1 | test_118 | BLAS 조각 끝 공백: 같은 사유 단언 |
| N00 | 한 줄 중립 주석 (대조) | 0 | — | 살아남음 (기대대로) |
| W01 | classify 4 단계 꼴 검사 지움 | 42 | test_120 · 121 · 126 | `OBSERVER_COUNTERS_INVALID:real_projection_calls` 없음 |
| W02 | IN_STEP 결속의 꼴 검사 지움 | 14 | test_120 · 121 | Q07 등: `NONFINITE_RECORD_IDENTITY:OBSERVER_COUNTERS_INVALID:real_projection_calls` 없음 |
| W03 | PRE_STEP 가드 꼴 검사 지움 (날 `!= 0` 만) | 12 | test_120 · 121 · 126 | O07 · calls 0.0: `…:PRE_STEP_OBSERVER_CALLS` 없음 |
| W04 | PRE_STEP 가드를 v2.5 로 (다른 꼴 = 0) | 35 | test_117 · 120 · 121 · 126 | test_117 옮긴 줄 · Q02 등: `PRE_STEP_OBSERVER_CALLS` 없음 |
| W05 | 세는 칸 규칙: 상한 버림 | 7 | test_120 · 121 · 126 | 10¹²+1: `OBSERVER_COUNTERS_INVALID:real_projection_calls` 없음 |
| W06 | 세는 칸 규칙: 칸 없음 받음 | 12 | test_120 · 121 · 126 | 칸 없음 꼴: 같은 사유 없음 |
| W07 | `calls_by_phase`: dict 아닌 표 받음 | 14 | test_120 · 121 · 126 | O07: `TECH_RESOURCE != TECH_TOOL` |
| W08 | `calls_by_phase`: 열쇠 str 꼴 버림 | 2 | test_121 · 126 | 메모리 안 정수 열쇠 5: `[] != ['PRE_STEP_OBSERVER_CALLS']` |
| W30 | 세는 칸 규칙 엄격: 0 거부 | 23 | test_117 · 120 · 121 · 122 · 126 | 정직 대조 (PRE_STEP 호출 0): `TECH_TOOL != TECH_RESOURCE` |
| W09 | 틀 규칙: 일부만 채운 틀 받음 | 12 | test_122 · 126 | L01 · L06: `TECH_ARM != TECH_TOOL` |
| W29 | 틀 규칙 엄격: 셋 다 None 거부 | 4 | test_117 · 122 · 126 | 정직 대조 (맨 MemoryError 실행 기록): `TECH_TOOL != TECH_RESOURCE` |
| W10 | 함수 규칙: 잠긴 파일의 코드 객체 이름 버림 (이름 꼴만) | 8 | test_122 · 126 | L07 'other' · 'grid_ke': `TECH_ARM != TECH_TOOL` |
| W11 | 함수 규칙: 잠기지 않은 파일의 이름 꼴 버림 | 2 | test_126 | '<nope>' · 'a b': `[] != ['first_repo_function']` |
| W27 | 함수 규칙 엄격: 잠기지 않은 파일의 합성 이름 거부 | 3 | test_122 · 126 | 정직 대조 (시험 파일 lambda · 생성기 식): `['FIRST_REPO_FUNCTION'] != []` |
| W28 | 함수 규칙 엄격: 잠긴 파일의 합성 이름 버림 | 3 | test_126 | 3B `<genexpr>` · 3A `<lambda>`: `['first_repo_function'] != []` · `module_code_names` 단언 |
| W12 | `locked_core`: 값을 모듈에 묶지 않음 | 9 | test_122 · 126 | L08 · 잠금 아닌 모듈 True: `TECH_ARM != TECH_TOOL` |
| W13 | `locked_core`: 모듈 옆 칸 없음 받음 | 1 | test_122 | `TECH_ARM != TECH_TOOL` |
| W31 | `locked_core` 엄격: 맨 MemoryError 기록 거부 | 4 | test_117 · 122 · 126 | 정직 대조 (맨 기록): `TECH_TOOL != TECH_RESOURCE` |
| W14 | 원인 이름: 아무 문자열 받음 | 15 | test_122 · 126 | '' · C01: `TECH_ARM` / `TECH_RESOURCE != TECH_TOOL` |
| W32 | 원인 이름 엄격: None 거부 | 69 | test_117 · 120 · 121 · 122 · 126 | 정직 대조 다수: `TECH_TOOL != TECH_RESOURCE` |
| W15 | 이름 꼴: NFKC 검사 버림 | 2 | test_122 · 126 | 전각 'Ａrithmetic…': `TECH_RESOURCE != TECH_TOOL` |
| W16 | 예외 자리: 꼴 검사 호출 지움 (시점 있는 기록) | 26 | test_122 · 126 | L01 · L06 등: `TECH_ARM != TECH_TOOL` |
| W17 | 예외 자리: 맨 MemoryError 기록의 꼴 검사 지움 | 3 | test_122 | 맨 기록 + 함수 'x' · locked_core True · 원인 '': `TECH_RESOURCE != TECH_TOOL` |
| W18 | `classify_exception` 의 str 아닌 모듈 가드 지움 | 1 | test_122 | 모듈 `['x']`: `TypeError: unhashable type: 'list'` |
| W26 | `record_form_problems`: 표 아닌 기록 통과 | 3 | test_126 | `[] != ['real_projection_calls', …]` |
| W19 | 환경 교체: 열쇠 꼴 검사 지움 | 25 | test_123 · 124 | B · F · C: 허가 true · `--run` 일꾼 9 |
| W20 | 환경 교체: BLAS 이름 대소문자 그대로 비교 | 5 | test_123 · 124 · 126 | 'Synthetic' · 'SYNTHETIC': 허가 true · `--run` 일꾼 9 |
| W33 | 환경 교체: 접은 열쇠 같음 판정 지움 | 6 | test_123 · 124 · 126 | 같음 |
| W21 | python 규칙: 유니코드 `\w` (`re.ASCII` 없는 platform 꼴) | 3 | test_123 | 전각 · 아라비아-인도 · 위첨자 3: 허가 true |
| W23 | numpy 규칙: 공백 아닌 아무 글 | 2 | test_123 | numpy + ZWSP · 전각: 허가 true |
| W24 | BLAS 이름 규칙: 공백 아닌 아무 글 | 2 | test_123 | BLAS 이름 + ZWSP · 전각: 허가 true |
| W22 | BLAS 조각 규칙: '.' · '+' · '-' 받음 | 3 | test_123 | `['1.0']` · `['1+0']` · `['1-0']`: 허가 true |
| W25 | 열쇠 꼴을 공백 지우기 전에 읽음 (v2.5 보다 엄격) | 1 | test_123 | 정직 대조 (옛 python 끝 공백 + 진짜 새 python): 허가 false (`SOFTWARE_KEY_FORM:old.python_version`) |

## 8. 돌린 검사 (다시 돌리는 명령 = 맨 아래)

| 검사 | 결과 |
|---|---|
| 가벼운 묶음 `S3R3_SKIP_HEAVY=1 USER=tester python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3` (최종 `91e34a43f`) | 127 개 돌림 · OK (건너뜀 1 = test_39) · 117.9 s (벽시계 1 m 58.3 s) · 시험 `e69fb6dab460acca…` · 도구 `cd40cfbb2a60b910…` (`light_tests_v26.txt`) |
| 무거운 test_39 (`TestR3WrapperBitEqual.test_39_wrapper_bit_equal_18_24_36_48c` · 최종 도구 · 한 번) | OK · 235.8 s (벽시계 3 m 56.1 s · `heavy_test39_v26.txt`) |
| 동결 r2 회귀 `USER=tester python3 -B -m unittest scripts.test_coating_mpm_stage3b_r2` | 11 개 OK · 108.4 s (벽시계 1 m 48.5 s · `r2_regression_v26.txt`) |
| 생성기 `--check` (최종 트리) | `CHECK_OK r3_block.txt md5=7467fae41dd19ff84f52952da505466f pins=20` · rc 0 (`maker_check_v26.txt`) |
| 동결 17 (`7aa3fb519` = `44bd559f3` = HEAD = 작업 파일 = 목록 sha256 · `frozen_blob_compare_v26.txt`) | 17 / 17 같음 · `git diff --stat 44bd559f3 HEAD` (17 경로) = 0 줄 · 등록 보충 v25 같음 (blob `e4c85156…` · sha256 `b8978be7…`) · 등록 sha256 `e75a0ef7…` |
| 탐침 14 (v2.5 사본 · v2.6 사본 · 최종 시험 파일 사본) | §6 · `run_evidence.sh` `probes` 다시 돌림 = 출력 28 / 28 바이트 같음 · 줄 대조표 같음 · stderr 14 / 14 같음 (사본 경로 바꾼 뒤) · `probes_final` = `91e34a43f` 사본 14 / 14 바이트 같음 (`probes_final_copy_v26.txt`) |
| 변이 수 차이 (§7) | `labels` 다시 돌림 = `mutant_labels_v25_v26.txt` 와 같음 (시험 시간 빼고) |
| 변이 | §7 (58 / 59 · 살아남음 = 대조 N00) |
| 잠긴 코어 · r2 · 3A · 봉인 자료 | 0 바이트 (이 가지의 바뀐 파일 = 도구 · 시험 · 실행기 · 블록 · v26 기록뿐) |
| `__pycache__` | 실행기 시험의 `-I` 자식이 만든 두 폴더를 돌릴 때마다 지움 · 커밋 때 0 |

다시 돌리기 (작업 트리 루트 · `<scratch>` = 리포 밖 빈 폴더 · 무거운 일은 하나씩 · 스레드 1):

```bash
bash docs/reviews/coating_stage3b0_r3_run_20261216/v26/evidence/scripts/run_evidence.sh <scratch>          # 전부 (probes probes_final mutation labels light r2 heavy frozen check)
bash docs/reviews/coating_stage3b0_r3_run_20261216/v26/evidence/scripts/run_evidence.sh <scratch> probes    # 단계 하나만
```

- `probes` = 두 사본 (`git archive 44bd559f3` · `6f7d9692e`) 에서 탐침 14 개 → 출력마다 `evidence/probes/` 와 바이트 대조 → 줄 대조표를 `probe_verdicts_v25_v26.txt` 와 바이트 대조.
- `probes_final` = 최종 커밋 `91e34a43f` 사본에서 같은 14 개 → `probes/<탐침>_v26.txt` 와 바이트 대조 → `probes_final_copy_v26.txt` 와 바이트 대조.
- `mutation` = 59 개 (≈ 15 분) → 변이마다 (id · 결과 · 실패 시험 · 실패 하위 수) 를 `mutants_v26.jsonl` 과 대조 (초는 돌 때마다 다르다).
- `labels` = §7 의 수 차이 (≈ 1 분) → `mutant_labels_v25_v26.txt` 와 대조 (시험 시간 빼고).
- `light` · `r2` · `heavy` = 위 표의 명령 (출력 = `<scratch>/out/`) · `frozen` = `frozen17_v26.sh` 를 커밋된 파일과 대조 (`# HEAD` 줄 빼고) · `check` = 생성기 `--check`.

## 9. 'v2.6 해석' (등록 문장에서 바로 나오지 않음 · 두 창이 볼 것)

1. 세는 칸이 없는 관측기 = 쓰개가 쓸 수 없는 꼴 = TECH-도구.  `report()` 는 세 칸을 늘 쓰고 (L1259 – L1263) 보고가 없는 길은 관측기 자체가 None (L5353 → `OBSERVER_MISSING`) 이다.  그래서 v2.4 재확인 probe3 의 '정직' 줄 (시험 도우미 `calls=None` 영수증) 과 test_117 의 옛 정직 줄이 TECH-도구가 된다 — 신호 자리는 정직하지만 그 영수증의 관측기는 쓰개 꼴이 아니다.  실제 런의 정직한 끊김 (`cuts_any` · `cuts_pos` · `honest_runs` · `mem_honest`) 은 바이트 같음.
2. 열쇠 꼴 검사는 v2.5 규칙 **다음** 이다.  불완전 열쇠 · 공백만 다른 열쇠는 쓸 수 없는 글자가 함께 있어도 v2.5 사유 `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` 하나만 받는다 (test_118 의 차례 그대로 · 어느 쪽이든 거부).  꼴 사유 `SOFTWARE_KEY_FORM:…` 은 v2.5 규칙이 지나보낸 열쇠에만 붙는다.
3. 열쇠 꼴은 공백을 지운 뒤 읽는다 (v2.5 해석 2 와 같은 줄 = 공백만 다른 열쇠는 같은 환경).  그래서 '정직한 옛 열쇠 + 끝 공백 + 진짜 새 python' 은 그대로 허가다 (W25 대조).
4. BLAS 이름은 대소문자만 다르면 같은 환경이다 (브리프).  판 (python · numpy · BLAS 조각) 은 대소문자까지 정확히 비교한다.
5. 첫 리포 함수 None 은 틀 규칙이 가른다 (L06 → `FIRST_REPO_FRAME` · `FIRST_REPO_FUNCTION` 아님).
6. 합성 이름: 잠긴 파일 (`LOCKED_CORE_FILES` 15 개) 은 그 파일에 실제로 있는 합성 이름만 받는다 — `module_code_names` 가 그 파일을 `ast` 로 읽어 모은다 (3B = `<module>` · `<genexpr>` · `<listcomp>` · `<dictcomp>` · `<setcomp>` · lambda 없음 · 3A = `<module>` · `<lambda>` · `<genexpr>` · `<listcomp>` · `<dictcomp>`).  파일을 못 읽으면 이름 없음 (fail-closed).  잠기지 않은 파일은 합성 이름 여섯을 모두 받는다.  Python ≥ 3.12 는 내포를 따로 함수로 만들지 않아 (PEP 709) `<listcomp>` 같은 틀이 생기지 않지만, 3.10 / 3.11 기계를 위해 받아 둔다 [해석].
7. PRE_STEP + 원인 '' · 공백: 가드의 끝 증거 면제는 v2.5 대로 `isinstance(python_cause_type, str)` 이고, 꼴 사유 `PYTHON_CAUSE_TYPE` 가 따로 붙는다 (C01 · C02 = `PYTHON_CAUSE_TYPE` 하나 · TECH-도구).  원인 int 5 (C04) 는 두 사유.
8. 맨 MemoryError 실행 기록 (일꾼 L5349) 은 줄 · 함수 · `locked_core` · 원인 칸이 없다 = 쓰개 꼴.  그 기록에 함수 · `locked_core` True · 원인 '' 가 있으면 TECH-도구 (v2.5 는 TECH-자원).

## 10. 한계 (닫지 않은 것)

- 기록기가 쓸 수 있는 이름 (예 'ArithmeticError') 은 정직한 이어진 원인과 가를 수 없다 (C03 · 등록 보충 v25 §3 의 끝 증거 규칙 그대로).  RC5-02 (b) 고침이 막는 것은 쓸 수 없는 이름 ('' · 공백 · 서식 글자 · 전각 · int 등) 뿐이다.
- 그럴듯한 위조 판 ('3.10.1') 은 어떤 열쇠 규칙으로도 못 막는다 (등록의 한계 · RC5-03 고침은 기록기 꼴로 가를 수 있는 글자만 막는다).
- 첫 리포 함수는 '그 모듈에 있는 이름' 인지만 본다 — 같은 파일의 다른 줄에 있는 진짜 함수 이름이면 지난다 (줄과 함수를 묶지 않음 · v2.5 의 '줄은 None 또는 ≥ 1' 그대로).
- 잠기지 않은 파일의 함수 이름은 꼴만 본다 (그 파일에 실제로 있는 이름인지 보지 않음).  모듈 경로는 '빈 아닌 str' 만 본다 (경로 글자 · 리포 안 파일인지 보지 않음).
- 판 글자의 대소문자 (python · numpy · BLAS 조각) 는 정확히 비교한다 — 대소문자만 다른 판은 '다른 열쇠' 다 (기록기 꼴 안의 글자라 꼴 검사로 가를 수 없음).
- BLAS 코어 · CPU 모델 = 범위 밖 (v2.4 Q4 의 `--check` 멈춤 줄 그대로).
- 다른 열쇠 읽는 곳 (다시 돈 판 환경 `RERUN_ENV_DIFFERS` L3846 · 최종 열쇠 묶음 L4148 · 다시 돌림 허가 L4210) 은 꼴 검사 없이 '같음' 으로만 비교한다.  쓸 수 없는 글자는 그곳에서 '다름' 으로 읽혀 거부 쪽이다 [해석] — 판정을 PASS 쪽으로 바꾸는 길은 환경 교체 자격뿐이라 거기만 막았다.
- 공백을 지우면 같은 두 열쇠의 모서리 사유 (`SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE`) 는 칸 이름을 달지 않는다 (해석 2).
- `calls_by_phase` 의 열쇠가 그 팔의 상 이름인지는 이 검사에서 보지 않는다 (str 인지만 · 상별 호출 대조는 v2.4 `CROSSCHECK:calls_by_phase_match_expected` 몫) [해석].
- IN_STEP 기록의 관측기 칸은 여전히 'calls ≤ steps_done' 으로만 묶인다 (v2.4 그대로 · v2.6 은 그 결속을 꼴 밖 값이 건너뛰지 못하게만 했다).
- 관측기 보고의 그 밖 세는 칸 (`per_phase.<상>.calls` · `n_jbn_positive` · `n_w_blade_positive` · `pos_rows_dropped` · `n_viol_b` 등) 은 꼴 표에 넣지 않았다 (브리프 §1 = 세 칸).  v2.4 재확인 항목 P102 의 꼴 밖 값은 v2.5 에서 이미 TECH_TOOL 이고 v2.6 에서 바이트 같다 (`probes_items`) — 다만 사유가 칸 이름을 다는지는 칸마다 다르다 (예 'P102 PINCH calls -1' · 'P102 PINCH n_jbn_positive -5' = `CROSSCHECK:blade_steps_match_r2_diag` · 'P102 n_viol_b -1' = `LA_B_COUNTER_INVALID`) [관찰 · 브리프 §0 의 '사유 코드는 칸 이름이 보이게' 를 이 칸들에 넓힐지 = 세션].
- `R3R2-P203` 나머지 · v2.5 기록 §10 의 한계는 손대지 않았다.
- 두 창 (Codex · agy) 검토 전 · 내부 독립 재확인 없음 (브리프) · 이 기계에서만 돌림.

## 11. [미확인] · [추정]

- [미확인] 계산 서버의 Python 판 (탐침 · 시험 · 변이 = 이 컨테이너 3.13.18 뿐).  `platform._sys_version_parser` 의 `re.ASCII` 는 3.13.18 에서만 확인했다.
- [미확인] v2.6 의 Codex · agy 검토 (아직 없음).  무거운 test_39 · r2 회귀는 이 기계에서만.
- [추정] numpy 판 정규식 (PEP 440 판 글) · BLAS 이름 정규식 (NumPy meson 빌드 의존 이름) — 기록기가 이 밖의 글자를 쓰는 NumPy 빌드가 있으면 정직한 환경 교체가 TECH-도구가 된다 (fail-closed).
- [관찰 · 이 기계 3.13.18] ZWNJ · ZWJ (U+200C · U+200D) 가 붙은 이름은 `str.isidentifier()` 가 받고 NFKC 로도 같다 ('KeyError' + U+200C · U+200D) → 이름 꼴 검사를 지난다.  `class KeyError\u200c(Exception)` (U+200C 를 실제 글자로 넣은 소스) 를 `class` 문으로 컴파일해 `__name__` 이 그 이름인 것도 확인했다 = 기록기가 쓸 수 있는 꼴이라 막지 않았다.  다른 판의 식별자 규칙은 [추정].
- [추정] Python 3.14 이상의 새 합성 코드 이름 (예 지연 주석 함수) 이 잠긴 파일 틀에 나오면 `FIRST_REPO_FUNCTION` (TECH-도구 · fail-closed).
- [추정] 잠긴 코어 · r2 · 3A 가 식별자 꼴이 아닌 이름의 예외 클래스를 동적으로 만들지 않는다 (만들면 그 정직한 이어진 원인이 TECH-도구 · fail-closed).

## 12. 등록 문장 질문 (고치지 않음 · 보고에만)

등록 문서 (sha256 `e75a0ef7…` · 시험 파일 L110 의 동결 핀) 와 등록 보충 v25 (`docs/reviews/coating_stage3b0_r3_registration_addendum_v25_20261221.md` · 브리프 §3 의 동결 자산 · 동결 17 목록 밖이라 `frozen_blob_compare_v26.txt` 에 따로 한 줄) 는 둘 다 바이트 그대로다.  적는다면 새 보충 (v26 · 세션 → 1저자) 에:

1. L350 에 '기록기가 쓸 수 없는 꼴 · 범위 · 글자 (예: 음수 · 상한 초과 세는 칸 · 세는 칸 없는 관측기 · 일부만 채운 첫 리포 틀 · 빈 원인 이름 · 열쇠의 폭 없는 · 서식 · 전각 글자) = 독립 기록 훼손 = TECH-도구' 를 적을까?
2. L363 에 '대소문자만 다른 BLAS 이름 = 같은 환경' · '열쇠에 기록기가 쓸 수 없는 글자가 있으면 환경 교체 자격 없음 (바뀐 환경으로 셈하지 않음)' 을 적을까?  등록 보충 v25 §1 의 '모든 공백' 은 Python 공백 (`str.split`) 이다 — U+200B 같은 이름만 공백인 글자는 이제 공백이 아니라 기록 훼손으로 거부된다 (재확인 보고 RC5-03 의 [해석] 처분).
3. 공백만 다른 두 열쇠의 모서리 (해석 2) 도 칸 이름을 단 사유로 바꿀까 (도구 변경 = v2.7) 아니면 지금 차례 (v2.5 사유 먼저) 를 적을까?

## 13. 다음 (세션 몫)

- 원장 · 두 창 요청서 = 세션 (이 노트는 원장을 고치지 않는다).  제안 (모두 claimed_fixed = Codex · agy 재검증 전):
  - `R3RC5-P101` (P1 · RC5-01) → claimed_fixed `6f7d9692e` (시험 핀 `91e34a43f` · test_120 · 121 · 126).
  - `R3RC5-P102` (P1 · RC5-02) → claimed_fixed `6f7d9692e` (test_122) · 한정 = 기록기가 쓸 수 있는 이름 (예 'ArithmeticError') 은 정직한 이어진 원인과 가를 수 없다.
  - `R3RC5-P103` (P1 · RC5-03) → claimed_fixed `6f7d9692e` (test_123 · 124) · 한정 = 그럴듯한 위조 판 ('3.10.1') 은 못 막는다.
  - 번호 없는 P3 후보 (재확인 보고 '관찰' 첫 줄 · L06 – L08) → 같은 커밋 (test_122 · 126) · 원장 번호는 세션이 정한다.
  - `R3RC4-P101` (44bd559f3 에서 open 으로 되돌림) → 재확인 보고 §1 의 '남은 것' (a) · (b) · (c) = RC5-02 · RC5-01 이라 같은 커밋으로 claimed_fixed.
  - 재확인 보고 [해석] 줄 (RC5-01 = `R3V23-P104` (calls ≤ steps_done 결속) 또는 `R3T-P102` 의 남은 칸 · RC5-03 = `R3RC4-P102` 의 남은 칸) — 그렇게 읽기로 하면 같은 커밋이 그 남은 칸을 닫는다 (메모 한 줄).
