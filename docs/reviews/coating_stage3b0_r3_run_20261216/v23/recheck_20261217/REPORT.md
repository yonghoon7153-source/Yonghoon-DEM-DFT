# 코팅 r3 도구 v2.3 독립 재확인 (12-17 · 개발 자료 · 판정 아님)

**결론 — v2.3 이 새로 만든 결함 = P1 0 · P2 0 · P3 3 (RC3-01 · RC3-02 · RC3-04).**  RC2-01 (`R3R2-P201`) 은 이름 붙은 정직 꼴이 모두 닫혔지만 면제가 넓다 (RC3-01).  RC2-02 (`P202`) = 닫힘 · 정직 회귀 0.  RC2-03 (`P203`) = 동작 변화 없음 (알려진 한계 그대로).  RC2-04 (`P301`) = 닫힘.  v1 부터 있던 P3 하나 (RC3-03) 는 README §15-5 2 와 같은 것이고, README 를 읽기 전에 따로 찾았다.
- **RC3-01** (P3): 면제가 신호 영수증 안의 맞물린 칸을 대조하지 않는다.  그래서 정직 실행이 낼 수 없는 신호 영수증도 TECH_RESOURCE · `RERUN_ONCE` 가 된다.  같은 핀의 시도 2 가 깨끗하면 팔이 OK 가 된다 (v2.2 = TECH_TOOL).
- **RC3-02** (P3 · 시험 공백): 새 시험은 면제를 PRE_STEP 신호 기록으로만 시험한다.  실제 신호가 관측기 안에서 남기는 IN_STEP 꼴에서만 면제를 끄는 변이 M55 가 가벼운 시험 95 개 전체에서 살아남는다.
- **RC3-04** (P3 · 문서): README §15 · `docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_rerun/README.md` · `docs/reviews/coating_stage3b0_r3_run_20261216/v23/checks/frozen_blob_compare_v23.txt` 가 체리픽 전 커밋 해시를 적었다.  그 해시는 핀 `117be3532` 의 역사에 없다.
- **RC3-03** (P3 · v1 부터 · v2.3 무관): PINCH 두 목록 사이에서 신호로 끊기면 `report()` 가 ValueError 를 내고 TECH_TOOL 이 된다.

- **대상과 방법**
  - 작업 트리 분리 HEAD `117be3532`.  도구 sha256 `376d6dc4…26a3` 을 확인했고, status 와 `__pycache__` 는 모두 0 이다.
  - 기준 = v2.2 `2c36dde3c` (`1ba3292b…8ced1`).
  - 두 커밋을 `git archive` 로 이 폴더 `copies/v22` · `copies/v23` 에 풀었다 (경로 = `docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_rerun/paths.txt` 의 12 개).  같은 구성을 두 판에 돌렸다.
  - 작업 트리와 본 리포에는 쓰지 않았다.  서버 · GPU · 망은 0 이다.
  - 환경: Python 3.13.18 · 수치 스레드 1 · `python3 -B` · 한 번에 한 프로세스.  신호는 모두 프로세스 안에서 raise 했다 (OS 신호 0).
- **판정 기록**: `out/judgments_before_readme.txt` 에 먼저 적었다 (UTC 14:00:10Z · 14:02Z 에 첫 줄의 시각 표기만 고침).
  - README §15 · `docs/reviews/coating_stage3b0_r3_run_20261216/v23/` 내용 · 커밋 본문은 그 뒤에 읽었다.  읽은 뒤 바뀐 것은 §5 끝에 적었다.
  - 알림: 13:59Z 무렵 동결 blob 대조용 `git diff --name-only` 출력에 `docs/reviews/coating_stage3b0_r3_run_20261216/v23/` 아래 파일 이름 (탐침 p5 · p6 등) 이 보였다.  내용은 열지 않았다.  내 PINCH 탐침 (13:52Z) 은 그보다 먼저다.
- **재현 명령의 공통 줄** (출력 폴더 = 이 보고가 있는 폴더 · 스크립트의 `BASE` 줄이 이 폴더를 가리킴): `O=<이 폴더>; E="PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1"; cd $O/scripts`.  사본은 `RC_VER=v22|v23` 로 고른다.

## 1. 항목 판정

| 항목 | 판정 | 반례 | 기대 | 실제 v2.2 → v2.3 | 재현 · 근거 |
|---|---|---|---|---|---|
| RC2-01 (`R3R2-P201`) | **닫힘 (정직 꼴)** · 넓음 = RC3-01 | 12c 연기 S3 · S4 · S5 · S8.  R7 예외 영수증 두 꼴 (외톨이 `j_bn` · 온 사슬 + 관측 합 유한).  묶음 두 꼴.  내 정직 꼴: A0 (IN_STEP · `steps_done` = 호출 수 = 61645) · A7 (`KeyboardInterrupt`) · C2 (외톨이 `w_blade` +inf + 유한 합) · D0 (잘린 최대의 ULP 비) · E3 (PINCH 외톨이 `j_bn` + null `I_pinch`) | TECH-자원 · `RERUN_ONCE` · 다시 허락 | 모두 TECH_TOOL · `FIX_TOOL_NEW_PIN` (묶음 rc 2 · 다시 거부) → TECH_RESOURCE · `RERUN_ONCE` (묶음 `--verify-out` rc 0 · 시도 2 허락).  대조 S0 FAIL · S1 TECH_TOOL (`LOAD_FIELD_INVALID`) · S2 TECH_ARM · S7 TECH_RESOURCE = 두 판 같음 | `cx_v22_smoke.py` · `cx_v22_rc01_suite.py` · `cx_v23_attack.py` (A0 · A7 · C2 · D0 · E3) |
| RC2-01 넓이 공격 | 경계는 지킴 · 넓음 = RC3-01 | 앞 걸음 결함 (A5 · C4).  신호 아닌 예외 (A6: SystemExit · GeneratorExit · ArithmeticError · 워커 MemoryError).  호출 수 형 틀림 (B3).  호출 수가 훨씬 뒤 (B5).  PINCH · DWELL 충격 (E1 · E2).  코어 결과 옆 신호 = 변이 M37 | TECH-도구 그대로 | 두 판 TECH_TOOL (B3 · E1 · E2 는 사슬 사유만 빠지고 제 사유 `OBSERVER_INT_TYPE` · `PINCH_IMPULSE_BUT_I_PINCH_FINITE` · `DWELL_WINDOW_IMPULSE_BUT_P_DWELL_FINITE` 로 남음) | `cx_v23_attack.py` · 변이 M37 (test_89 가 잡음) |
| RC2-02 (`R3R2-P202`) | **닫힘** · 정직 회귀 0 | C1: ATTACHED 원판 0 의 core `separation_ke` · `separation_time` 기록.  C2 묶음 | TECH-도구 | `separation_ke`: TECH_ARM → 두 판 결정론 FAIL → TECH_TOOL `RETURN_RECORD_AT_UNSEPARATED_DISK_LEAF`.  `separation_time`: 같은 길 → `RETURN_RECORD_AT_FINITE_ONLY_LEAF`.  C2: `3B0_R3_HOLD` rc 0 → `3B0_R3_TECH_HOLD` rc 2 | `cx_v22_chain.py` · 정직 대조 = §2 |
| RC2-03 (`R3R2-P203`) | **변화 없음** (알려진 한계) | F3–F6 · F4s · B6 | (고치지 않음) | 줄 바이트 같음.  F3 · F4 · F5 = TECH_ARM → 결정론 FAIL · F4s · B6 = 묶음 HOLD rc 0 | `cx_v22_chain.py` |
| RC2-04 (`R3R2-P301`) | **닫힘** | 변이 M14 · M15 · M17 | 옳은 이유로 잡힘 | 생존 → test_94 가 잡음 (§4) | `mut_run.py` |

재현:
```
for v in v22 v23; do for s in cx_records cx_suite cx_env cx_misc cx_extra cx_observer cx_observer_loops cx_v22_chain \
  cx_v22_smoke cx_v22_rc01_suite cx_v22_env2 cx_v22_comv cx_v22_m20probe cx_v23_attack cx_v23_pinch_pair; do
  env RC_VER=$v $E python3 -B $s.py > ../out/${s}_$v.txt 2> ../out/${s}_$v.err; done; done     # .err 모두 0 B
```

## 2. 정직 기록 · 바이트 · 동결 = 회귀 없음

- **RC2-02 정직 대조** (두 판 같음 · `cx_v23_attack.py` H):
  - 합성 R7 코어의 원판 범주는 일곱 모두 SEPARATED 이다.
  - SEPARATED 원판 2 의 `separation_ke` NaN · `separation_com_v[0]` NaN · `[1]` NaN · `separation_ke` +inf 는 모두 TECH_ARM (모순 사유 0) 이고, 두 판이면 결정론 FAIL 이다.
  - r2_return 단위 = [] 이다.
- **커널 읽기** (`scripts/coating_mpm_stage3b.py` · 무변경):
  - `separation_time = float(sim_time)` 이다 (L1613).  `sim_time` 은 0.0 (L1005) 에서 시작해 고정 dt 만 더한다 (L1236 · L1269).  그래서 늘 유한하다.
  - 분리 칸은 그 원판의 분리 사건에서만 채운다 (L1607–L1616).  DOMAIN_EXIT 와 else 갈래 (ATTACHED · UNOBSERVED · 사건 없는 SEPARATED) 는 다섯 칸 모두 리터럴 None 이다 (L1748–L1784).
  - `separation_` 으로 시작하는 키는 정확히 다섯이다 (`step` · `phase` · `time` · `com_v` · `ke`).  그래서 새 정규식이 다른 칸을 잡지 않는다.
  - ⇒ 정직 경로로 두 새 규칙에 걸리는 꼴을 찾지 못했다.
- **두 규칙의 경계**: 코어 결과 없는 영수증의 `separation_ke` 기록은 범주를 몰라 TECH_ARM 으로 남는다 (README §15-5 5 (나)).  이 꼴은 정직하게도 생긴다.  코어가 돌아온 뒤 r2 후처리에서 예외가 나면 정제 기록에 core_return 기록이 남고 코어 결과는 없다.
- **하네스 13 개 × 두 판**: 모두 rc 0 · `.err` 0 B.
  - 두 판 사이에 바뀐 줄은 의도한 줄뿐이다: `cx_v22_chain` 4 줄 (C1 둘 · C2 · `# VER`) · `cx_v22_smoke` 7 줄 (S3 · S4 · S5 · S8 · R7 둘 · `# VER`) · `cx_v22_rc01_suite` 3 줄 · `cx_v22_env2` 1 줄 (`# VER`).  나머지 아홉은 0 줄이다.
  - 내 v2.3 출력 13 개는 고친 사람의 `docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_rerun/out/*_v23.txt` 와 **13/13 바이트 같다**.
  - 내 PINCH 탐침 출력은 두 판 같다 (`# VER` 줄만 다름).
- **`--plan` · `--check`**: 3,067 B (`de21184e…`) · 3,437 B (`54ef8bb3…`) · rc 0 · stderr 0 B · v2.2 = v2.3 바이트 같음.
- **동결 · 의존 16 + 등록 초안** = 17/17 git blob 같음 (`2c36dde3c` ↔ `117be3532` · `out/frozen_blob_compare_v23.txt`).
- **§15-7 지문** (도구 · 실행기 sha256 + md5 `e44ec1fe…` · 블록 · 생성기 · 시험 파일 `87742af0…` · 변이 하네스) = 내 사본과 모두 같음.
- **가벼운 시험** (v23 사본 · `S3R3_SKIP_HEAVY=1`): 95 돌림 · OK · 건너뜀 1 · 74.0 s (`out/light_suite_v23.txt`).  이 실행이 사본 안에 `__pycache__` 둘을 만들었다 (하위 프로세스로 추정 · 내 사본만).  지웠고, 지금 0 이다.
- **시험 먼저 확인**: 최종 시험 파일을 v2.2 도구 사본에서 새 열 셋만 돌렸다 (`out/red_v23tests_on_v22tool.txt` · 사본 지움 · 0.548 s).
  - 6 돌림 · 하위 실패 24 (test_89 8 · test_90 4 · test_91 2 · test_92 9 · test_93 1).
  - test_94 는 통과한다 (v2.2 동작을 지키는 시험이라 맞다).

## 3. 새 지적

### RC3-01 (P3 · v2.3 이 만듦) — 면제가 신호 영수증 안의 맞물린 칸을 대조하지 않는다

- **면제 조건 (코드 읽기 · `signal_cut_step` · `record_receipt_problems`)**: 예외 형이 `TerminationSignal` · `KeyboardInterrupt` 이고, 코어 결과가 dict 가 아니어야 한다.  그것뿐이다.
  - 잘린 걸음 = `real_projection_calls` 이다.  `_counter` 가 None 을 주면 (없음 · bool · 음수 · 10^12 초과) 가장 큰 걸음 기록으로 대신한다.
  - 예외 기록의 자리 (`timing` · `steps_done` · `phase` · `phase_step`) 는 보지 않는다.
  - 잘린 최대는 `max_at_step` = 잘린 걸음인지만 본다.
- **v2.2 TECH_TOOL → v2.3 TECH_RESOURCE · `RERUN_ONCE` 가 된 꼴** (모두 + 잘린 걸음 61645 의 외톨이 `j_bn` 등 · `cx_v23_attack.py`):

  | 칸 | 꼴 | README 에 있나 |
  |---|---|---|
  | A2 · A3 | POST_LOOP · IN_STEP `steps_done` = 호출 수 + 1 (끝난 호출의 결함 기록) | 있음 — §15-5 3 (다) "끊긴 때는 확인하지 않는다" |
  | C1 | 잘린 걸음의 외톨이 `w_blade` NaN + 유한 관측 합 | 있음 — §15-5 3 (나) |
  | A1 | PRE_STEP 인데 호출 수 61645.  정직 PRE_STEP = 커널 루프 (L1209–L1644) 전 = 호출 수 0 | 없음 |
  | A4 | 예외 `phase` · `phase_step` (PINCH 9) ↔ 잘린 걸음 (RELEASE 5) 어긋남 | 없음 |
  | B1 · B2 | `real_projection_calls` 없음 · −1 · 10^13 → 어디서도 안 걸리고 대신 고르기로 감.  정직 보고는 늘 정수를 가진다 (`run_r3_arm` 이 try 밖에서 `report()`) | 없음 (§15-1 결정 3 = 없을 때 대신 고르기를 고의로 둠) |
  | B4 | 호출 수를 앞 결함 걸음 61643 으로 위조.  단계별 calls 합 61645 · 예외 `steps_done` 61645 와 어긋나는데 그 결함이 면제됨 | 없음 |
  | D1 · D2 · D3 | PINCH 최대의 `max_at_step` = RELEASE 걸음 · 두 단계가 같은 잘린 걸음 · `max_at_phase_step` 1 ↔ `max_at_step` 61645 | 없음 |
  | F1 · F2 | `core_result_raw` = 문자열 · 빈 목록 (null 도 dict 도 아님) | 없음 |

- **뒤 경로 (G)**: 시도 1 (A1 · B2 · A3) 뒤에 같은 핀의 깨끗한 시도 2 가 오는 경우.
  - v2.2 = 팔 TECH_TOOL (`TECH_TOOL_RERUN_IN_SAME_PIN`) · `FIX_TOOL_NEW_PIN`.
  - v2.3 = 시도 1 TECH_RESOURCE → **팔 OK** (시도 2 가 섬).
  - 시도 2 의 숫자는 제 영수증으로 따로 판정되므로 틀린 숫자는 통과하지 않는다.  등록 L350 (모순 → TECH-도구 · 도구 고침 + 새 핀) 이 요구하는 단계가 건너뛰어진다.
- **등급**: P3 이다.  손상되었거나 서로 어긋난 신호 영수증이 있어야 생기고, 숫자는 안 바뀐다.  부류 규약 (L350) 만 보면 P2 로 읽을 수도 있다 (판단 = 본 세션).
- **고침 방향 [제안 · 코드 읽기 · 정직 흐름은 막지 않는다고 봄]**: 면제를 정직한 "호출 안 끊김" 하나로 좁힌다.
  1. 조건: `timing` = IN_STEP 이고, `steps_done` = `real_projection_calls` 이고, `phase` · `phase_step` = 그 호출의 자리.  근거: 커널 L1268 `steps_done += 1` → L1364 투영 감싸개 → 감싸개 L1006 `real_calls += 1` → `on_step` 이므로, 끊긴 호출 안에서는 두 수가 같다.
  2. 호출 수는 있어야 하고 정수 · 0 이상 · 계획 걸음 이하여야 한다.  대신 고르기는 없앤다.
  3. 단계별 calls 합 ∈ {호출 수 − 1, 호출 수} 여야 한다.  감싸개의 `real_calls += 1` 와 `on_step` 의 `st["calls"] += 1` 사이에서 끊길 수 있기 때문이다.
  4. 잘린 최대는 잘린 걸음이 든 단계의 것만 받고, `max_at_step` = 그 단계 시작 + `max_at_phase_step` − 1 이어야 한다.
  5. `core_result_raw` 는 null 이어야 한다.
  - README §15-5 3 (다) 의 정직 꼴 (`steps_done` = 호출 수 + 1 · POST_LOOP · 루프 뒤) 에서는 잘린 걸음의 기록이 온전한 사슬이다.  그래서 면제 없이 v2.2 규칙만으로 통과한다 [추론 · 코드 읽기].

### RC3-02 (P3 · v2.3 이 만듦 · 시험 공백) — 면제의 정직 꼴 (IN_STEP) 이 시험에 없다

- **사실**: 새 시험의 신호 기록은 모두 PRE_STEP · `steps_done` None 이다.
  - test_89 · test_91 은 `_v23_signal_ex` 를 시험 모듈 안에서 raise 하므로 커널 틀이 없다.
  - test_90 은 실제 관측기를 쓰지만 가짜 루프에서 부르므로 역시 커널 틀이 없다.
  - 이 기록을 호출 수 61645 와 짝지으면 정직 실행이 낼 수 없는 영수증이 된다 (RC3-01 A1).
  - 실제 신호가 남기는 꼴 (IN_STEP · `steps_done` = 호출 수) 은 리포 밖 재확인 하네스 `cx_v22_smoke` (실제 12c 커널) 에만 있다.
- **변이로 확인** (`scripts/extra_mut_timing.py` · `out/extra_mut_timing.txt` · `out/extra_mut_neutral.txt`):
  - M55 (`timing` = IN_STEP 이면 면제 끔): 가벼운 시험 95 개에서 실패 12 · 10 함수.  주석 한 줄만 바꾼 중립 변이 M57 의 실패 (도구 sha256 을 핀으로 대는 시험 10 함수 · 12 건) 와 **같은 집합**이다 ⇒ 동작으로는 **살아남는다**.
  - 대조 M56 (`timing` = PRE_STEP 이면 면제 끔) 은 test_89 · test_90 · test_91 이 잡는다 (14 건).
- **고침 방향 [제안]**: test_89–91 에 IN_STEP 꼴 (기록 dict 를 직접 만듦 · `steps_done` = 호출 수 · `phase` · `phase_step` = 그 자리) 을 더한다.  RC3-01 을 좁히면 지금의 PRE_STEP 입력은 '그대로 TECH-도구' 쪽으로 옮긴다.

### RC3-03 (P3 · v1 부터 · README §15-5 2 와 같음 · 따로 찾음) — PINCH 두 목록 사이 신호

- **반례** (`cx_v23_pinch_pair.py` · 실제 `R3Observer` · 작은 단계표 · 가짜 투영): `pinch_dts.append` 바로 뒤 (호출 3) 에 신호를 넣었다.
  - 목록 길이가 [3, 2] 가 된다.
  - `report()` 가 ValueError (shapes (2,) (3,)) 를 낸다.
  - 워커의 except Exception 영수증 = TECH_TOOL (`EXCEPTION:ValueError:PRE_STEP` · `OBSERVER_MISSING`) · `FIX_TOOL_NEW_PIN`.  예외의 첫 리포 모듈은 `scripts/coating_mpm_cluster_stage2c.py` 이고, 신호 원인은 사라진다.
  - 대조 (`pinch_ps.append` 뒤) = TECH_RESOURCE.
  - 두 판 같다.
- **README 가 더 넓다**: 호출 1 = `I_pinch` 0.0 · 호출 2 = 조용한 broadcast 로 틀린 `I_pinch` 138.888… (신호 영수증이라 판정 칸에 안 닿음).  고침 = 관측기 변경 (새 핀) 이라 범위 밖이라는 처분에 동의한다.
- **닿는지 [추정 · 미확인]**: CPython 이 두 `append` 사이 검사점에서 처리기를 부르는지에 달렸다.
  - 3.10 은 메서드 호출 뒤에 검사한다.
  - 3.11 이후 특수화된 리스트 append 명령은 검사하지 않는 것으로 기억한다 (특수화 전 · 해제 뒤에는 열림).
  - 서버 Python 판은 [미확인] 이다.

### RC3-04 (P3 · 문서 · v2.3 커밋 ③) — 체리픽 전 커밋 해시

- **README §15 머리**: ① `cf83d9398` · ② `59b2e2be2` 로 적었다.
- **`docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_rerun/README.md`**: `v23` = `59b2e2be2` 로 적었고, 다시 돌리는 법도 `git archive … 59b2e2be2` 이다.
- **`docs/reviews/coating_stage3b0_r3_run_20261216/v23/checks/frozen_blob_compare_v23.txt`**: "HEAD at the time = 59b2e2be2" 로 적었다.
- **핀 `117be3532` 의 역사**: ① = `b610834ef` · ② = `c473c8820` 이다.  커밋 글 끝의 "cherry picked from" 줄이 옛 해시를 가리킨다.
  - 도구 · 시험 · 실행기 · 블록 blob 은 두 쌍이 같다.
  - 옛 둘은 `117be3532` 의 조상이 아니다.  이 컨테이너의 원격 추적 가지에도 없고, 로컬 임시 가지에만 있다.
  - ⇒ 그 가지가 사라지면 다시 돌리는 법이 깨진다.
- **고침 [제안]**: 해시를 바꾸거나 대응 한 줄을 더한다.

## 4. 변이

- **재확인 목록 M01–M34** (`scripts/mut_run.py` · 사본마다 새로 · 끝나면 지움 · 대상 = V22 열 열 + V23 열 셋): 대조 OK.
  - **33/34 잡힘** · 생존 M20 (v2.2 재확인과 같은 동작).
  - 변이마다 rc 와 실패 함수 목록이 고친 사람의 `docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_rerun/out/mutations_v23.json` 과 34/34 같다.
  - M14 · M15 · M17 은 이제 test_94 만 잡는다.  셋 다 옳은 이유다:
    - M14: "M14 control … ratio_max_b +inf" 하위 · `False is not True`.
    - M15: "HOLD_FREE max_jbn NaN" 하위 · `[] != ['OBSERVER_RECORD_AT_NON_VALUE_LEAF']`.
    - M17: "P_dwell record with 3339 DWELL calls" 하위 · `True is not False`.
- **내 v2.3 변이 M35–M54 = 20/20 잡힘**.  실패 하위가 끈 지킴을 가리킨다.

  | 변이 | 끈 지킴 | 잡은 시험 |
  |---|---|---|
  | M35 · M36 | 신호 형 (MemoryError 를 신호로 · KeyboardInterrupt 를 신호 아님으로) | test_89 |
  | M37 · M38 | 코어 결과 옆 면제 · 앞부분 조건 (`j` + `w_blade` − `W_b`) | test_89 |
  | M39 | 잘린 걸음을 사슬에서 안 뺌 | test_89 · test_90 · test_91 |
  | M40 · M41 · M42 | 잘린 최대 ULP (모든 단계 · 잎 가드 없음 · 깨끗 가드) | test_89 (M42 는 test_90 도) |
  | M43 · M44 · M45 | 잘린 걸음 고르기 (대신 고르기 없음 · 첫 걸음 · 호출 수 무시) | test_89 (M45 는 test_90 도) |
  | M46 · M47 | 두 규칙 끔 | test_92 · test_93 |
  | M48–M54 | 범주 · 성분 · 경로 · core 전용 | test_92 |

  전체 걸린 시간: 대조 + 54 변이 = 126.0 s (`out/mutations_v23.{json,txt}`).
- **추가 M55–M57** (RC3-02): M55 = 동작상 생존 · M56 = 잡힘 · M57 = 중립 대조 (가벼운 시험 95 개 · 각 약 50 s).

## 5. README §15 · `docs/reviews/coating_stage3b0_r3_run_20261216/v23/` · 커밋 본문 대조 (판정 뒤에 읽음)

**같은 것**
- `--plan` · `--check` 바이트와 sha256 · 동결 17/17 · §15-7 지문 · 가벼운 시험 95 (OK · 건너뜀 1).  시간은 README 66.0–68.9 s ↔ 내 74.0 s.
- §15-2 표가 내 줄 차이와 맞는다 (줄 수 4 · 7 · 3 · 1 도 같음).  하네스 v2.3 출력 13/13 바이트 같음.
- 시험 먼저: README "최종 시험 파일을 v2.2 도구에서 = 하위 실패 24" = 내 24.
  - 커밋 ① 판의 23 과의 차이는 U28 입력 하나다 (README §15-3).
- 재확인 변이 33/34 (M20) · M14 · M15 · M17 의 이유 문구가 같다.
- 커밋 본문 셋이 README 와 맞는다.

**같은 결론에 따로 닿은 것**
- PINCH 두 목록 끊김 (RC3-03 = §15-5 2): 내 탐침이 README 를 읽기 전 (13:52Z) 이다.
- 잘린 걸음의 외톨이 `w_blade` NaN 면제 (§15-5 3 (나)).
- 코어 결과 없는 `separation_ke` = TECH_ARM 경계 (§15-5 5 (나)).

**동의하지 않는 점**
1. §15-1 결정 3 · test_89 하위 "호출 수 없는 보고 = 가장 큰 걸음 기록".
   - 정직 신호 영수증의 관측 보고는 늘 정수 호출 수를 가진다 (`report()` 는 try 밖).
   - 그래서 없음 · 음수 · 넘침은 신호로 설명되지 않는 결측이다 → L350 TECH-도구 쪽이 맞다고 본다 (RC3-01 B1 · B2).
2. §15-5 3 (다) 는 "끊긴 때를 확인하지 않는" 이유를 정직한 시각 차이로만 든다.
   - 같은 무확인이 정직 실행이 못 내는 꼴도 받는다: PRE_STEP + 호출 수 > 0 · phase 어긋남 · 위조 호출 수 · 단계 밖 최대 · 비-dict 코어 결과 (RC3-01).
   - 그리고 다시 돌린 판이 깨끗하면 팔 OK 가 된다.  §15-5 3 (다) 의 "결정론 결함은 다시 돌린 판에서 드러난다" 는 결정론일 때만 맞다.
3. 새 시험이 면제를 PRE_STEP 기록으로만 시험한다 (RC3-02).  README §15-3 · §15-4 의 "가드마다 변이 하나 이상" 은 IN_STEP 꼴을 덮지 않는다.
4. README §15 머리 · `docs/reviews/coating_stage3b0_r3_run_20261216/v23/` 둘의 커밋 해시 (RC3-04).

**읽은 뒤 바뀐 판단**
1. 판정 기록에서 X (정직 불가) 로 적은 A2 (POST_LOOP) · A3 (`steps_done` = 호출 수 + 1) 는 README §15-5 3 (다) 를 읽고 다시 보았다.  커널 · 감싸개 차례로 보면 정직하게 생기는 시각이다 (끝난 호출 + 그 호출의 결함 기록).
   - 그래서 RC3-01 의 "README 에 없음" 칸에서 뺐다.
   - A1 은 PRE_STEP 판정이 커널 루프 전 (L1209 앞) 일 때만이라는 것을 `attribute_exception` · `core_loop_lines` = (1209, 1644) 로 확인했다.  그래서 X 로 남긴다.
2. 판정 기록의 [제안] "단계별 calls 합 = 호출 수" 는 감싸개 차례 (L1006 → `st["calls"] += 1`) 를 다시 읽고 "{호출 수 − 1, 호출 수}" 로 고쳤다 (README 때문이 아님).
3. 판정 기록의 RC3-02 (PINCH) 는 RC3-03 으로 번호를 옮겼다 (README 에 이미 있음).
4. RC3-02 (시험 공백) 와 RC3-04 (해시) 는 읽은 뒤 새로 더했다.  RC3-02 는 판정 기록 끝의 관찰을 변이로 확인한 것이다.
5. 나머지 판정은 그대로다.

## 6. 돌린 명령 (모두 리포 밖 · 한 번에 하나 · `.err` 모두 0 B)

```
WT=<작업 트리>; R=docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_rerun
for c in 2c36dde3c:v22 117be3532:v23; do mkdir -p $O/copies/${c#*:}
  git -C $WT archive ${c%:*} $(git -C $WT show 117be3532:$R/paths.txt) | tar -x -C $O/copies/${c#*:}; done
for v in v22 v23; do cd $O/copies/$v; env $E python3 -B scripts/coating_mpm_stage3b0_r3.py --plan > $O/out/plan_$v.json
  env $E python3 -B scripts/coating_mpm_stage3b0_r3.py --check > $O/out/check_$v.json; done          # rc 0 · 바이트 같음
cd $O/copies/v23 && env S3R3_SKIP_HEAVY=1 $E python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3   # 95 OK skip 1
cd $O/scripts    # §1 의 하네스 15 개 × 두 판
env $E python3 -B mut_run.py              # M01–M54 · out/mutations_v23.*
env $E python3 -B extra_mut_timing.py     # M55 · M56 → out/extra_mut_timing.txt (M57 = run_neutral() → out/extra_mut_neutral.txt)
# 시험 먼저: copies/v22 사본 + v23 시험 파일 → 새 열 셋만 (out/red_v23tests_on_v22tool.txt · 사본 지움)
# 동결: git -C $WT 의 blob 을 2c36dde3c · 117be3532 에서 대조 (out/frozen_blob_compare_v23.txt)
```

- 돌리지 않은 것: 무거운 test_39 · r2 회귀 · s404 적분 · 서버 · `check_all.sh` · `--ban-sweep`.
- 열지 않은 것: 금지 목록 경로 · 다른 scratch 폴더 (`coat_v23_out` 등).
- 원장 · 진행 기록 · CLAUDE.md 는 쓰지 않았다.
