새 결함 P1 3 · P2 0 · P3 0 (번호 없는 P3 후보 1) · 네 항목 닫힘 3 · 부분 1 · 안 닫힘 0

# 코팅 3B-0 r3 도구 v2.5 — 독립 짧은 재확인 (2026-12-21 · DEVELOPMENT_DATA_ONLY · 판정 아님)

- 검토자는 고친 사람이 아니다.  판정은 고친 쪽 기록 (`docs/reviews/coating_stage3b0_r3_run_20261216/v25/notes.md` · `docs/reviews/coating_stage3b0_r3_run_20261216/v25/tests_first_red_20261221.md` · `v25/evidence/` · v2.5 커밋 본문 · 원장 note) 을 열기 전에 `out/judgments_before_notes.txt` 에 먼저 적었다 (첫 줄 `2026-12-21T08:17:14Z`).  노트를 읽은 뒤의 생각은 §9 에만 적는다.
- 대상 = HEAD `d25228086` (도구 sha256 `4002af75c3b0c448…` 확인).  기준 = v2.4 `048b80800` (도구 sha256 `18dbea2e7f9ee336…`).
- 같은 탐침을 리포 밖 두 사본 (v24 · v25) 에 돌렸다.  사본의 모든 파일 = 두 커밋의 git blob 과 같다 (v24 1,523 / 1,523 · v25 1,525 / 1,525 · `out/copies_check_v24.txt` · `out/copies_check_v25.txt`).  재현 = `README.md`.
- 지위: 등록 런 0 · 서버 0 · GPU 0 · 망 0.  신호 = 같은 프로세스 안 `TerminationSignal` (추적 훅) · 실제 OS 신호는 `unshare -pf --mount-proc` 안 SIGALRM 실험 하나 (자기 프로세스만 · kill 없음).  MPM 적분 = 12 칸 · 씨앗 202 연기 런만 (등록 팔 아님).  Python 3.13.18.
- 근거 줄 = 등록 초안 v0.4 §6-4 (sha256 `e75a0ef7…`): L343 TECH-자원 · L350 독립 기록 훼손 = TECH-도구가 가장 앞섬 · L351 예외 귀속 · L357 시도 한도 · L363 환경 교체 = 같은 환경으로 못 돌릴 때만 · L368 열쇠 칸.  등록 보충 v25 (`docs/reviews/coating_stage3b0_r3_registration_addendum_v25_20261221.md`) 도 판정 대상 (§5).
- 등급 기준 = v2.4 재확인 §4 와 같다: 기록기 (`attribute_exception` · `env_record` · 관측기 · 실행기) 가 쓸 수 없는 값이 **새 가드 · 기존 가드가 읽는 칸**에 있는데 OK · 결정적 FAIL 을 받으면 P1 (L350 = TECH-도구여야 함).  정직한 팔 · 끊김 · 환경 교체가 다른 부류를 받으면 P1.  가드 공백이지만 판정 무변경 = P2.  시험 · 문서 = P3.  판정이 어느 칸에서도 읽지 않는 칸의 훼손은 번호 없이 관찰로 둔다.

## 1. 네 항목 판정

| 항목 | 판정 | 근거 (v2.4 → v2.5) | 재현 (`scripts/` · `out/`) |
|---|---|---|---|
| `R3RC4-P101` (RC4-01) | **부분** | v2.4 재확인 반례 (가) · (나) 전부 PASS / 결정적 FAIL → TECH_TOOL → `3B0_R3_TECH_HOLD` (v2.4 재확인 탐침 셋 · 바뀐 줄 31 · 대조 줄과 상 준비 탐침 `probe4` 5 줄은 같음).  R7 경계 공격: 정직 자리 10 = TECH_ARM (한 번 + 깨끗 = PASS · 두 번 = 결정적 FAIL · (PINCH, None) @ 0 두 번 = 두 판 TECH_HOLD) · 경계 옆 불가능 자리 10 · 상 이름 꼴 6 · 단계 걸음 꼴 4 · `steps_done` 꼴 4 · 첫 줄 꼴 4 · 신호 꼴 밖 2 = v2.4 PASS → v2.5 TECH_TOOL → TECH_HOLD.  **남은 것** = 같은 가드 안 기록기가 쓸 수 없는 꼴 셋: (a) 잠긴 모듈 + 첫 줄 None · (b) `python_cause_type` '' · 공백 · (c) PRE_STEP 관측 계수기 음수 · 상한 초과 · 목록 꼴 → RC5-02 · RC5-01 | `v24rc_exc_place_probe*.py` · `place_attacks_v25.py` · `counter_attacks_v25.py` · `place_attacks_v25_cmp.txt` |
| `R3RC4-P102` (RC4-02) | 닫힘 | 지정 꼴 (끝 · 앞 공백 · `'   '` · '미기록' · numpy 끝 공백) + Python 공백 12 종 (TAB · LF · VT · FF · FS · US · NEL · NBSP · U+3000 · U+2028 · U+2009 · U+1680) · 안쪽 공백 · BLAS 조각 공백 · 빈 조각 · 다른 형 5 · 옛 열쇠 불완전 3 (`'   '` · '미기록' · None) → 사전 허가 false · 실행기 `--run` 가드 거부 · 사후 TECH_HOLD.  세 답이 43 줄 모두 같다.  정말 새 환경 = PASS · 같은 열쇠 = TECH_HOLD (두 판 같음).  ⚠ 같은 공격을 Python 공백이 아닌 글자로 하면 통과한다 = RC5-03.  둘을 한 항목으로 읽으면 이 항목은 '부분' 이다 (읽는 쪽이 정할 것) | `key_attacks_v25.py` · `v24rc_env_key_probe.py` |
| `R3T-P105` | 닫힘 | 남은 칸 (시간표가 가질 수 없는 자리를 두 번 → 결정적 FAIL) = 이제 TECH_HOLD (±5 걸음 · 단계 걸음 30325 · F01–F10 · 상 이름 'NOPE' · PINCH).  v2.4 재확인 22 항목 탐침 46 줄 = 두 판 바이트 같음 (실행 기록 ↔ 영수증 모순 대조 그대로) | `v24rc_exc_place_probe2.py` · `v24rc_probes_items.py` |
| `R3V23-P104` | 닫힘 | 같은 남은 칸 (RC4-01 (가)) 전부 TECH_HOLD.  바꾼 test_107 기대 (단계 걸음 −1 → TECH-도구 `IN_STEP_FORM` · 결정적 FAIL 아님) 는 등록 L350 과 맞다.  ⚠ RC5-01 이 이 항목의 `calls ≤ steps_done` 결속 (L2442) 을 건너뛴다 — 남은 칸으로 볼지 = [해석] (v2.4 재확인은 이 항목의 남은 것을 RC4-01 로만 적었고, 계수기 범위는 `R3T-P102` 쪽이다) | `counter_attacks_v25.py` Q07 |

## 2. 새 결함

세 P1 모두 v2.4 = v2.5 다 (v2.5 가 만든 것 아님 · 고침이 닫지 못한 같은 부류).  모두 손으로 고친 기록에서만 판정이 바뀐다.  정직 경로의 판정은 바뀌지 않는다.  1저자 규칙 (P1 = 숫자 · 주장이 바뀌는 지적) 으로 낮출지는 1저자 몫이다.  이 보고는 v2.4 재확인 §4 기준을 그대로 쓴다.

### RC5-01 [P1] 관측 계수기의 범위 밖 값 · 목록 꼴이 어디서도 TECH-도구가 아니다

- 기록기: 관측기 계수기 = 0 부터 세는 native int (음수 · 10¹² 초과 없음) · `calls_by_phase` = dict.
- 도구: `_counter` (설명글 "None = invalid") 가 None 을 주면 세 자리가 모두 '볼 것 없음' 으로 지나간다.
  - classify 4 단계 (L3294 – L3301): `calls` · `extra_calls` 자신이 None 이어도 `OBSERVER_COUNTERS_INVALID` 가 아니다 (me · ie · um 만 본다 · err_cap 도 None).
  - `record_identity_problems` L2442: `calls is not None` 일 때만 `calls > sd` 를 본다.
  - v2.5 `PRE_STEP_OBSERVER_CALLS` (L2367 – L2373): `_counter(v) not in (None, 0)` 이라 음수 · 상한 초과를 0 처럼 넘긴다 (설명글은 "other than 0").  `calls_by_phase` 가 dict 가 아니면 값을 읽지 않는다.
  - `observer_int_problems` 는 형 (int) 만 본다.
- 재현 (한 줄): R7 IN_STEP 커널 예외 (RELEASE, 5) @ 61645 + `real_projection_calls` −1 를 두 번 → 결정적 FAIL `3B0_R3_HOLD` · verify rc 0 (`counter_attacks_v25.py` Q07).  PRE_STEP 신호 + calls −1 / 10¹²+1 / extra −2 / PINCH −1 (Q02 – Q06) · `calls_by_phase` = `[["PINCH", 5]]` (`place_attacks_v25.py` O07) → TECH_RESOURCE → 한 번 + 깨끗 = PASS.
- 시험 파일에 음수 계수기 · 목록 꼴 `calls_by_phase` 입력이 없다 (시험 파일 grep).
- 고칠 곳 (제안 · 결정 아님): `calls` · `extra_calls` 가 None 이면 `OBSERVER_COUNTERS_INVALID` · `calls_by_phase` 는 dict + 값마다 `_counter` — 세 자리가 함께 닫힌다.

### RC5-02 [P1] 새 자리 가드가 기록기가 쓸 수 없는 두 꼴을 받는다

- (a) 첫 리포 모듈 = 잠긴 코어 + 첫 리포 줄 None.  `_first_repo_frame` (L1399 – L1408) 은 모듈 · 줄 · 함수를 함께 채우거나 함께 None 으로 둔다.  `FIRST_REPO_LINE` (L2354) 은 None 을 늘 받는다 → TECH_ARM → 한 번 + 깨끗 = PASS (같은 경로의 F01 – F10 꼴은 TECH_HOLD).  두 번 = TECH_HOLD (identity 불완전 · fail-closed).  재현: `place_attacks_v25.py` L01.
- (b) `PRE_STEP_OBSERVER_CALLS` 의 끝 증거 면제는 `isinstance(python_cause_type, str)` 이다.  그래서 '' · `'   '` 도 '이어진 원인 있음' 이 된다.  기록기 (L1537) = `type(cause).__name__` 또는 None 이다 (빈 · 공백 이름 없음).  PRE_STEP + 호출 61645 + 기록 없음 (재확인 (나) 꼴) + '' → TECH_RESOURCE → 한 번 + 깨끗 = PASS.  재현: `place_attacks_v25.py` C01 · C02 (int 5 는 TECH_TOOL = C04).
- 한정: (b) 는 기록기가 쓸 수 있는 이름 ('ArithmeticError' = C03) 이면 정직한 이어진 원인 꼴과 가를 수 없다 (보충 §3 의 끝 증거 규칙 그대로 · §5).  (b) 를 고쳐도 막는 것은 '빈 · 공백 이름' 이라는 훼손 하나뿐이다.

### RC5-03 [P1] 환경 교체 열쇠에서 기록기가 쓸 수 없는 글자가 '다른 열쇠' 로 셈해진다

- 기록기 `env_record` (L743): python = `platform.python_version()` · numpy = `str(np.__version__)` · BLAS 판 = `re.split(r"[.+-]", ver)` 의 조각.
- 도구 `software_key_norm` (L536) = `"".join(s.split())` 은 Python 공백만 지운다.  그래서 아래가 그대로 남아 '바뀐 열쇠' 가 된다: 폭 없는 · 서식 글자 (U+200B · U+FEFF · U+2060 · U+200C · U+200D · U+00AD · U+180E) · 전각 숫자 · 아라비아-인도 숫자 · '.' 이 든 BLAS 조각 (`['1.0']` · 기록기는 '.' 으로 쪼갬) · BLAS 이름 대소문자 ('Synthetic').
- 재현 (한 줄): 첫 판 = R1 TECH_ARM · R3 FAIL (`P_dwell` 0) · 일곱 OK.  옛 영수증 열쇠의 python 판 끝에 U+200B 를 넣고, 같은 기계 (새 열쇠 = 정직한 옛 열쇠) 에서 둘째 판 아홉 OK 를 둔다 → 사전 허가 true · `--run` 가드 통과 · 사후 `3B0_R3_PASS`.  첫 판 R3 FAIL 이 사라진다 (`key_attacks_v25.py` F 줄 · B 8 줄 · C 4 줄 같음 · v2.4 도 같음).
- 보충 §1 은 "모든 공백" 을 지운다고 적는다.  그런데 U+200B 'ZERO WIDTH SPACE' · U+FEFF 'ZERO WIDTH NO-BREAK SPACE' 는 이름이 공백인데도 Python 공백이 아니라 남는다 — 보충 문장대로 읽어도 어긋난다 [해석].
- 한정: 그럴듯한 위조 판 ('3.10.1') 은 어떤 열쇠 규칙으로도 못 막는다 (등록의 한계).  이 결함은 기록기 꼴로 가를 수 있는 글자만 말한다.

### 관찰 (번호 없음)

- P3 후보: 첫 리포 함수 None / 'other' · `locked_core` False (잠긴 모듈) 는 형식 검사가 없다 (`place_attacks_v25.py` L06 – L08 → 한 번 + 깨끗 = PASS · 두 판 같음).  이 칸들은 IN_STEP 판정과 identity (`_IDENTITY_EXCEPTION_KEYS` L2141) 가 읽지 않는다 (`locked_core` = 기록기가 모듈에서 셈 L1536) — 정직한 짝과 같은 판정이다.  L350 을 '어느 칸이든' 으로 읽으면 RC5-02 와 같은 부류다 [해석].
- 허용 자리 집합은 한 시간표에서 실제로 보인 자리보다 넓다 (V1 = 보인 `steps_done` 들에서 비동기 허용 38 · 보인 25).  빈 칸은 다른 시간표 (시간 제한 · 이탈 · 길이 0 상) 에서 보이는 꼴이다 — 정직 판정 무변경 · P2 아님 [해석].

## 3. 새 가드 공격 (작은 반례 · R7 · 다른 여덟 팔 깨끗)

| 무엇 | 반례 | v2.4 → v2.5 |
|---|---|---|
| 정직 경계 10 | (PINCH, 1) @ 0 · (PINCH, 1) @ 1 · (PINCH, 54962) @ 54962 · (DWELL, 1) @ 54962 · (DWELL, 54962) @ 54962 · (RELEASE, 6678) @ 61640 · (RELEASE, 1) @ 61640 · (HOLD_FREE, 30324) @ 91964 · (HOLD_FREE, 13355) @ 105319 · (PINCH, None) @ 0 | 두 판 같음: TECH_ARM · 한 번 + 깨끗 = PASS · 두 번 = 결정적 FAIL (마지막 하나만 두 번 = TECH_HOLD · 노트 해석 4 와 같음) |
| 경계 옆 불가능 10 | (PINCH, 54963) @ 54962 · (DWELL, 6679) @ 61640 · (RELEASE, 6678) @ 61641 · (RELEASE, 6677) @ 61640 · (HOLD_FREE, 13356) @ 105319 · (HOLD_FREE, 13355) @ 105320 · TECH-팔 (None, None) @ 0 · TECH-팔 (DWELL, 100) @ 99 · (PINCH, None) @ 1 · (HOLD_FREE, None) @ 91964 | PASS → TECH_TOOL `…:IN_STEP_PLACE` → TECH_HOLD |
| 꼴 | 상 ' RELEASE' · 'release' · +U+200B · 전각 · int · '' / 단계 걸음 5.0 · '5' · False · 10¹³ / `steps_done` None · 61645.0 · '61645' · 10¹²+1 / 첫 줄 True · 1400.0 · '1400' · 10¹²+1 | PASS → TECH_TOOL |
| 신호 | 비동기 꼴 넷 ((None, None) @ 0 · (DWELL, 100) @ 99 · (DWELL, 100) @ 100 · (HOLD_FREE, 5) @ 61645) / 꼴 밖 둘 ((PINCH, 5) @ 61645 · (HOLD_FREE, 13356) @ 105319) | 넷 = 두 판 TECH_RESOURCE → PASS / 둘 = PASS → TECH_TOOL |
| PRE_STEP 관측 | 호출 0 (정직) / 61645.0 · '61645' · True / KE 2 · PINCH 5 / −1 · 목록 꼴 | 정직 PASS / 두 판 TECH_TOOL / PASS → TECH_TOOL / **두 판 PASS (RC5-01)** |
| 이어진 원인 | '' · `'   '` / 'ArithmeticError' / int 5 | **두 판 PASS (RC5-02 b)** / 두 판 PASS (정직 꼴) / PASS → TECH_TOOL |
| 실행 기록만 | 맨 MemoryError cause MEMORY · 신호 PRE_STEP · 신호 IN_STEP (RELEASE, 5) @ 61645 (모두 정직) / 맨 MemoryError cause EXCEPTION · KeyError / 맨 MemoryError + 상 · + 첫 줄 · + 잠긴 모듈 · 신호 IN_STEP (RELEASE, 5) @ 61650 | 두 판 PASS / 두 판 TECH_TOOL / PASS → TECH_TOOL `…:TIMING` · `…:IN_STEP_PLACE` |
| 열쇠 | §1 RC4-02 행 · B (폭 없는 글자 8) · C (숫자 · 대소문자 · 조각) · F (옛 열쇠만 고침) | Python 공백 · 불완전 = PASS → TECH_HOLD / **B · C · F = 두 판 PASS (RC5-03)** · `['1','']` = TECH_HOLD · `['1','0']` (진짜 바뀜) = PASS |

## 4. 정직 회귀

- v2.4 재확인 대조 그대로: locate(`steps_done` + 1) 두 번 = 결정적 FAIL (`v24rc_exc_place_probe.py` · `probe2.py` 대조 줄) · (RELEASE, 6678) @ 61640 · (HOLD_FREE, 30324) @ 91964 두 번 = 결정적 FAIL (`probe4.py` 5 줄 바이트 같음 · K06 · K08) · 정말 새 환경 = PASS · 같은 열쇠 = TECH_HOLD (`env_key_probe.py` · key C1 · C2).
- 완주 팔 · 정직 비유한 런 · 같은 프로세스 끊김: `honest_runs` 10 · `honest_inf2` 7 · `cuts_any` 22 · `cuts_pos` 22 · `probes_items` 46 줄 = 두 판 바이트 같음.  (`honest_runs` 의 +inf 줄 TECH_TOOL = 시험 주입 훅 잎 때문 · v2.4 재확인 §2 와 같음 · 훅 기록 없이 = 결정적 FAIL.)
- 정직 MemoryError (`mem_honest_v25.py`): 걸음 안 꼴 1 · 2 · 3 · 5 = 두 판 같음 (TECH_RESOURCE · 한 번 + 깨끗 = PASS · 두 번 = TECH_HOLD).  불가능 자리 (RELEASE, 30325) @ 61645 = PASS → TECH_TOOL.  실행 기록만 맨 MemoryError (cause MEMORY) = PASS.
- 실제 12 칸 런 12 시간표 (보통 · 길이 0 상 셋 · 시간 제한 셋 · 걸음 뒤 이탈 둘 · RELEASE 전원 떼기 · 걸음 앞 스텐실 이탈 둘) 에서 코어 프레임이 상 루프 [1209, 1644] 줄마다 지닌 상태를 모았다.  자리 가드가 거부한 상태 = 0 (비동기 · 동기 · L1209 – L1211 고리 머리의 동기는 뺌 — 동기 예외가 날 줄이 아니다) (`core_places_trace.py`).  끝까지 자른 정직 신호 11 · 정직 ArithmeticError 3 = 두 판 같은 부류 · 사유 없음.  E15 (L1210 동기 ArithmeticError · 날 수 없는 자리) = v2.5 TECH_TOOL.
- 잠긴 코어 3B 를 직접 다시 읽은 정직 자리 (노트 읽기 전): L1209 바깥 for · L1210 – L1211 `stopped_early` · L1212 – L1224 상 준비 · L1226 안쪽 for · L1227 – L1231 시간 제한 (증가 전) · L1234 – L1248 전원 이탈 (L1235 증가) · L1253 – L1266 스텐실 · L1268 증가 · L1364 투영 · L1400 비유한 raise · L1568 – L1584 걸음 뒤 경계.  바깥 루프에 안쪽 루프 뒤 줄이 없으므로 상 준비 자리 = (다음 상, 앞 상의 마지막 단계 걸음).  v2.5 의 꼴 (1) – (5) 와 맞다.
- POST_LOOP 정직 신호 (추적기 `return out` 줄 · 코어 L1649) = 두 판 TECH_RESOURCE.
- 가벼운 묶음: N00 대조 (사본 · 주석 한 줄 + 생성기 다시 돌림) = 120 개 OK (건너뜀 1 = test_39 · `S3R3_SKIP_HEAVY=1`) · 120.2 s.
- 동결 r2 회귀 (`USER=tester python3 -B -m unittest scripts.test_coating_mpm_stage3b_r2` · 사본) = 11 개 OK · 122.9 s (`out/r2_regression.txt`).  첫 시도는 사본에 r2 등록 문서 둘이 없어 오류 6 (`FileNotFoundError` · 변이 하네스 복사 목록이 r3 용이라서) — 두 문서를 HEAD blob 그대로 사본에 넣고 다시 돌린 결과다.

## 5. 등록 보충 v25 판단

- §1 (공백만 다른 열쇠 = 같은 환경): 도구가 Python 공백에 대해 그대로 한다 (§1 RC4-02 행).  L363 ('기록된 열쇠로 돌릴 수 없을 때만') 과 어긋나지 않는다 — 공백만 다른 열쇠는 기록된 열쇠로 돌릴 수 있다.  다만 '모든 공백' 에 폭 없는 공백 (U+200B · U+FEFF) 이 빠진다 = RC5-03.
- §2 (옛 · 새 열쇠 불완전 = 자격 없음): 도구가 그대로 한다 (E 줄 · `env_key_problems` 의 네 칸 재사용).  L368 과 맞다 (BLAS 코어 · CPU 모델은 소프트웨어 열쇠 밖).  fail-closed 다: 정직한 첫 판이 불완전 열쇠면 환경 교체를 막는데, 이는 `--check` 를 건너뛴 경우뿐이다.
- §3 한계 (정직한 창 (b) → TECH-도구): fail-closed 맞다.  추적으로 흉내 낸 창 (b) 신호 (추적기 L1444) = v2.5 TECH_TOOL `PRE_STEP_OBSERVER_CALLS` · `FIX_TOOL_NEW_PIN` (v2.4 TECH_RESOURCE · RERUN_ONCE).  같은 끊김 한 줄 앞 (L1443 · 코어 진입 전) = 두 판 TECH_RESOURCE (`window_b.py`).  실제 SIGALRM 1,200,000 회 (CPython 3.13.18 · 같은 꼴 감싸개 · 보통 호출 · `*args` 호출 각 600,000) 가운데 창 (b) 에 떨어진 것 = 0 회 (`window_b_cpython.py`) — 창이 열리지 않는다는 증명은 아니다 [관찰].
- §3 의 끝 증거 규칙은 **위조 쪽을 적지 않는다**: PRE_STEP + 호출 61645 + 기록 없음에 기록기가 쓸 수 있는 이름 (`python_cause_type` 'ArithmeticError' = C03) 을 넣으면 정직한 이어진 원인 꼴과 가를 수 없어 TECH-자원 → PASS 가 된다.  기록기가 쓸 수 있는 값의 위조 = 등록의 한계 (RC4-02 의 '3.10.1' 과 같은 부류) 라 결함 번호는 없다.  보충에 위조 쪽 한 줄을 더할지 = 1저자.

## 6. 변이 (리포 밖 사본 · 변이마다 생성기로 핀 다시 씀)

결과 = **10 / 10 잡힘** (관련 시험 9 · 가벼운 묶음 1) · 생성기 rc 0 (전부) · 핀 시험 실패 0 · N00 대조 = 120 개 OK.  사본은 끝난 뒤 HEAD 와 바이트 같음 (도구 · 시험 · 실행기 · 블록 sha256 확인).

| 변이 | 지운 · 약하게 한 것 | 잡은 시험 | 이유 (단언) |
|---|---|---|---|
| V01 | `IN_STEP_PLACE` 검사 | 116 · 117 | `'TECH_ARM' != 'TECH_TOOL'` |
| V02 | `PRE_STEP_OBSERVER_CALLS` | 117 | `'TECH_RESOURCE' != 'TECH_TOOL'` |
| V03 | `PLACE_OUTSIDE_STEP` | 117 | `'TECH_RESOURCE' != 'TECH_TOOL'` |
| V04 | `FIRST_REPO_LINE` | 116 (묶음에서 · 하위 4) | `'TECH_ARM' != 'TECH_TOOL'` — 내 관련 시험 목록이 117 만 적어 묶음까지 갔다 (줄 꼴 입력은 test_116 에 있음) |
| V05 | `TIMING` | 117 | `'TECH_RESOURCE' != 'TECH_TOOL'` |
| V06 | 실행 기록 경로의 자리 검사 | 117 | `'TECH_RESOURCE' != 'TECH_TOOL'` |
| V07 | TECH-팔에도 비동기 꼴 (5) 허용 | 116 | `'TECH_ARM' != 'TECH_TOOL'` |
| V08 | 꼴 (3) · (4) 버림 (정직 쪽) | 116 | `['TECH_TOOL', 'TECH_TOOL'] != ['TECH_ARM', 'TECH_ARM']` (정직 대조 실패) |
| V09 | 옛 열쇠 완전성 | 118 | 사전 허가 `True is not False` |
| V10 | 공백 정규화 지움 | 118 · 119 | 사전 허가 `True is not False` |

- 세 P1 을 막는 시험은 없다 (변이로 잡을 대상이 아니라 입력이 없다 — §2).

## 7. 동결 17 · 핀

- 동결 17 (`docs/reviews/coating_stage3b0_r3_run_20261216/v23/checks/frozen_blob_compare_v23.txt` 목록): `7aa3fb519` blob = HEAD blob = 작업 파일 blob = 목록 blob → **17 / 17 같음** (`out/frozen17.txt`).
- 생성기 `python3 -B scripts/make_coating_stage3b0_r3_block.py --check` → `CHECK_OK r3_block.txt md5=044b1a2e255ed696dc9cd1a3738f79ca pins=20` (rc 0 · `out/maker_check.txt`).
- `check_doc_refs` (이 폴더를 더한 작업 트리) = 지시서가 예고한 sparse 한 줄 (`doc_refs_sha_exceptions.tsv` → stage 2B `results.md`) 만 · 통과로 본다 (`out/check_doc_refs.txt`).
- 지문 (HEAD): 도구 `4002af75c3b0c448…` · 시험 `ab2c43daa0b4fca2…` · 실행기 `92256764075572c3…` · 블록 `30e9a2b2da2b8daf…` · 생성기 `0899f7bcb2d55c10…` (v2.4 와 같음).

## 8. [미확인] · [추정]

- [미확인] 무거운 test_39 (돌리지 않음 · 노트 = OK 250.9 s).
- [미확인] 계산 서버 Python 판 (이 컨테이너 3.13.18 만).
- [추정] CPython 이 창 (b) 에서 신호를 넘겨주는지 (3.13.18 에서 0 / 1,200,000 · 다른 판은 안 돌림).
- [추정] threadpoolctl 의 BLAS 이름은 소문자다 (RC5-03 의 대소문자 줄 근거 · 코드 · 문서 확인 안 함).
- [해석] RC5-01 을 `R3V23-P104` 또는 `R3T-P102` 의 남은 칸으로 볼지.  RC5-03 을 `R3RC4-P102` 의 남은 칸으로 볼지.

## 9. 노트를 읽은 뒤 (판정 무변경)

- 노트 §10 '한계' 는 "첫 리포 줄은 None 또는 ≥ 1 인지만 본다" · "IN_STEP 관측 칸은 호출 ≤ steps_done 으로만 묶인다" 를 적는다.  하지만 (a) 모듈 ↔ 줄 짝 (기록기는 함께 채우거나 함께 None) · (b) '' · 공백 원인 이름 · RC5-01 의 범위 밖 값이 결속 자체를 건너뛰는 것은 적지 않았다.  등록 보충에도 없다 → RC5-01 · RC5-02 등급 그대로.
- 노트 §7 변이 25 개는 공백 정규화 (K03 – K05) 를 보지만 폭 없는 글자 입력은 없다 → RC5-03 그대로.
- 노트 §9 해석 3 (끝 증거 = 코어 반환 기록 또는 이어진 원인) 은 내 §5 와 같다.  위조 쪽은 노트에도 없다.
- 노트 §8 가벼운 묶음 120 OK = 내 N00 대조와 같다.  노트 §6 탐침 결과 (바뀜 36 줄) = 내 수와 같다 (자리 탐침 31 + 열쇠 탐침 `env_key_probe` 5).
- 내 셈 정정 (판정 무변경): 판정 파일의 열쇠 줄 '세 답 45/45' 는 셈 실수다 — `key_attacks_v25` 출력 = 43 줄 (대조 2 · A 16 · B 8 · C 6 · D 5 · E 4 · F 2) · 세 답 43 / 43 같음.  판정 파일의 'v2.4 재확인 반례 (가) · (나)' 근거 줄은 그대로다.
- 노트를 읽은 뒤 더한 것 (노트 때문이 아니라 내 출력을 다시 읽다가): RC5-01 에 `calls_by_phase` 목록 꼴 (O07) 을 넣었다 (판정 파일에는 없던 입력 이름 · 등급 무변경) · 정직 MemoryError 탐침 (`mem_honest_v25.py`) · v2.4 재확인 22 항목 탐침 (`v24rc_probes_items.py`) · 사본 blob 대조 · 동결 r2 회귀를 돌렸다.

## 10. 범위 · 지킨 것

- 재귀 검색 범위: 리포 안 재귀 검색 = 이 결과 폴더 하나 (내 출력 · 공개 전 개인 정보 · `__pycache__` · 파일 종류 확인) 뿐.  그 밖 리포 안 grep = 이름 붙인 파일만 (도구 · 시험 · r2 시험 · 등록 초안 · 보충 · 노트 · v24 재확인 보고) · 목록 조회 = `git ls-tree` · `git ls-files <이름 붙인 폴더>` · `git status --ignored`.  `find` 는 리포 밖 스크래치 사본 두 개 (파일 blob 대조 · 금지 이름 확인 · 내용은 hash 만) 에만 썼다.  `check_doc_refs` 실행은 지시서가 예고한 것.  금지 자료 0 열람.
- 원장 · 클레임 · 진행 기록 · CLAUDE.md · README · 등록 초안 · v24 · v25 기록 = 0 줄 (이 폴더만 새로 씀).  `check_all.sh` · `--ban-sweep` 안 돌림.  push 0.
- `__pycache__` = 작업 트리 0 (`git status --ignored`).  사본의 `__pycache__` 는 지웠다.
