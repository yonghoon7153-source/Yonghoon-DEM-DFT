# 코팅 r3 도구 v2.2 독립 재확인 (12-17 · 개발 자료 · 판정 아님)

**결론 — v2.2 가 새로 만든 결함 = P1 0 · P2 0 · P3 2 (RC2-01 · RC2-04).**  N2 · N4 · N5 · N6 · (e) = 닫힘.  N1 = **부분**: 이름 붙은 반례 B1a · B1b · B1c · B2a · B2b · B3 `domain_exit_info` · B4 는 모두 `3B0_R3_TECH_HOLD` · `--verify-out` rc 2 로 닫힘.  다만 같은 부류의 남은 칸 둘 (RC2-02 · RC2-03) 은 아직 묶음 HOLD · rc 0 이다.  둘 다 v2.1 과 결과가 같아 v2.2 가 만든 것은 아니고, 모 항목 (P1) 의 잣대로는 묶음 판정이 바뀐다.  정직 기록 회귀는 0 이다.  `--plan` · `--check` 는 v2.1 과 바이트 같고, 동결 16 개와 등록 초안도 git blob 이 같다.
- **RC2-01** (P3 · v2.2 의 회귀): 관측기 사슬 도중에 신호로 끊기면 TECH_RESOURCE 가 TECH_TOOL 로 바뀐다 → 정직한 다시 돌리기가 거부되고 `--verify-out` 이 rc 2 를 낸다.
- **RC2-04** (P3): 변이가 드러낸 시험 공백 셋.

- 대상: 작업 트리 분리 HEAD `43b065b2f` (도구 sha256 `1ba3292b…8ced1` 확인) ↔ 기준 v2.1 `55fb4ba53` (`22ca8ce1…`).  두 커밋을 `git archive` 로 이 폴더 `copies/v21` · `copies/v22` 에 풀고, 같은 구성을 두 판에 돌렸다.  작업 트리와 본 리포는 무변경 (status 깨끗 · HEAD 그대로).  서버 · GPU · 망 0.  Python 3.13.18 · 수치 스레드 1 · `python3 -B` · 남은 `__pycache__` 0.
- 판정은 `out/judgments_before_readme.txt` 에 먼저 적었다 (UTC 2026-12-17T10:58:57Z · README §14 · `v22/` · 커밋 본문을 읽기 전).  읽은 뒤 바뀐 것은 하나 = §5 끝.
- 아래 재현 명령의 공통 줄 (출력 폴더 = 이 보고가 있는 폴더):
  `O=<이 폴더>; E="PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1"; cd $O/scripts`.  스크립트는 `RC_VER=v21|v22` 로 사본을 고른다 (`scripts/_common.py`).

## 1. 항목 판정

| 항목 | 판정 | 반례 | 기대 | 실제 v2.1 → v2.2 | 재현 · 근거 |
|---|---|---|---|---|---|
| N1 (`R3RC-P101` · P1) | **부분** | R7 B1a (`w_blade` NaN + 관측 · 커널 합 유한) · B1b (+inf) · B1c (외톨이 `K_before`) · B2a (외톨이 RELEASE `j_bn`) · B2b (외톨이 HOLD_FREE `j_bt`) · R8 B3 (`domain_exit_info` core_return 기록) · R3 B4 (관측 기록 `per_phase.HOLD_FREE.max_at_phase_step` · `per_phase.PINCH.ulp_ratio_at_max`) · 각 두 판 | 묶음 `3B0_R3_TECH_HOLD` · TECH_TOOL · rc 2 | `3B0_R3_HOLD` · FAIL L · rc 0 → `3B0_R3_TECH_HOLD` · TECH_TOOL · rc 2 (사유 `W_BLADE_NONFINITE_BUT_{OBSERVED,KERNEL}_SUM_FINITE` · `STEP_CHAIN_NO_W_B` · `STEP_CHAIN_NO_W_BLADE` · `RETURN_RECORD_AT_NON_FLOAT_LEAF` · `OBSERVER_RECORD_AT_NON_VALUE_LEAF`) | 직접 재현 · `cx_v22_chain.py` B 줄 · `cx_suite.py` · `cx_records.py`.  **남은 칸** = RC2-02 · RC2-03 (§3, 묶음 HOLD · rc 0 그대로) |
| N2 (`R3RC-P201` · P2) | 닫힘 | (e) 설정: 아홉 첫 판 = 옛 핀 (R1 TECH_TOOL) · 지금 = 고친 핀 + 새 소프트웨어 열쇠 | 일 전에 거부 + 1저자 안내 | `env_change_allowed_now`: 허락 → 거부 [`FIRST_RUN_PIN_NOT_CURRENT`] + `guide`.  `--env-change-check`: rc 0 → rc 2 (한 줄 · `guide=`).  `rerun_allowed` 힌트: `--env-change-check` → `RERUN_IN_LAST_SOFTWARE_ENV` + 안내.  옛 환경에서 고친 핀 다시 = 허락 (같음) | 직접 재현 · `cx_env.py` e 줄.  정직 대조 (지금 핀의 첫 판 · R7 TIME_LIMIT 또는 TECH_ARM · 새 열쇠): 두 판 모두 허락 · `ENV_CHANGE_ALLOWED` · 교체 판 뒤 PASS rc 0 (`cx_v22_env2.py`) |
| (e) 1저자 결정 | 닫힘 | 위와 같음 · `--run --env-change-reason` 지킴 | 일 전 거부 | `run_attempt_problems`: [] → [`FIRST_RUN_PIN_NOT_CURRENT`] | `cx_env.py` · 변이 M25–M27 (test_83 이 워커 0 · 폴더 0 을 확인) |
| N4 (`R3RC-P302`) | 닫힘 | 정상 null 키 · r2 메시지 끝에 `\n` | 안 맞음 | 맞음 → 안 맞음.  코어 null 키 `"domain_exit_info\n"` · `"Lambda_jn\n"`: OK → TECH_TOOL `NULL_SOURCE_UNKNOWN` | `cx_misc.py` · `cx_extra.py` · 변이 M28–M30 · M34 |
| N5 (`R3RC-P303`) | 닫힘 | `per_phase.PINCH.max_at_phase_step = 7.0` | TECH_TOOL | OK → TECH_TOOL `OBSERVER_INT_TYPE:…`.  `7` = OK 그대로 · `True` = 새 사유 + 옛 사유 | `cx_misc.py` · 변이 M23 · M24 |
| N6 (`R3RC-P304`) | 닫힘 | (c) R7 TECH_ARM → 새 소프트웨어 열쇠에서 FAIL | 표지가 요약 JSON 에 | 요약에 없음 → 팔 항목 `env_notes` = [`RERUN_ENV_DIFFERS_FAIL_STANDS`, `SOFTWARE_KEY_DIFFERS_FROM_SUITE_FAIL_STANDS`].  판정 HOLD · rc 0 그대로 | `cx_env.py` c 줄 · 변이 M31–M33 |

재현:
```
for v in v21 v22; do for s in cx_records cx_suite cx_env cx_misc cx_extra cx_v22_chain cx_v22_env2; do
  env RC_VER=$v $E python3 -B $s.py > ../out/${s}_$v.txt 2> ../out/${s}_$v.err; done; done   # .err 모두 0 B
```

## 2. 정직 기록 · 바이트 · 동결 = 회귀 없음

- **정직 사슬 꼴** (관측기 · 커널이 비유한 읽기 하나에 실제로 쓰는 것 = 그 걸음 사슬 + null 합) — 두 판 같음:
  - A1–A6 = TECH_ARM → 두 판 결정론 FAIL.  A1 = DWELL 창 `j_bn` + `P_dwell` NaN · A2 = RELEASE `j_bt` · A3 = `K_before` · A4 = `K_after` +inf · A5 = RELEASE `j_bn` −inf (`W_b` +inf · `w_blade` −inf · 유한 합) · A6 = 두 걸음.
  - A7 = TECH_RESOURCE.  K 읽기 MemoryError 가 자리와 함께 기록되고, 그 걸음에 외톨이 j.
  - 묶음 H_suite (`K_after` 사슬 + null 합 · 두 판) = HOLD rc 0.
- **실제 12 칸 연기** (s202 · PINCH 6 걸음 · 투영 함수가 호출 3 에서 NaN 을 돌려주게 감쌈 · 상태 무변경):
  - S2 (정직 `j_bt` NaN · 관측기가 직접 쓴 사슬 + 커널 null 합) = 두 판 TECH_ARM · 모순 사유 0.
  - S1 (`j_bn`) = 두 판 TECH_TOOL `LOAD_FIELD_INVALID:P_bar_W*`.  연기가 창보다 짧은 탓이고, v2.1 과 같으며, 사슬 사유는 0 (`cx_v22_smoke.py`).
- **새 비-float 잎 규칙이 정직 기록을 막지 않음**: SEPARATED 원판의 정직한 `separation_com_v` 성분 NaN 기록 경로 = `per_disk_separation[0].separation_com_v[0]` → 규칙에 안 걸림 (`cx_v22_comv.py`).
- **옛 재확인 스크립트 일곱** (`cx_records` · `cx_suite` · `cx_env` · `cx_misc` · `cx_extra` · `cx_observer` · `cx_observer_loops`):
  - v2.2 출력이 고친 사람의 `v22/recheck_rerun/out/` 과 바이트 같다.
  - v2.1 대비 바뀐 줄은 반례 줄뿐이다.  정직 대조 H1–H3 · H6 · H7, 깨끗한 아홉 = PASS rc 0, 정직 반복 = HOLD, C04f = TECH_HOLD, `cx_observer` 의 MemoryError 자리들은 모두 같다.
- **H5** (외톨이 DWELL `j_bn` + 유한 합): TECH_ARM → TECH_TOOL 로 바뀌었지만 회귀가 아니다.  옛 재확인 하네스가 관측기가 낼 수 없는 꼴을 정직 대조로 잡았다.  정직한 꼴 (A1 · 고친 사람의 H5′) 은 두 판 TECH_ARM → FAIL.
- `--plan` 3,067 B (sha256 `de21184e…`) · `--check` 3,437 B (`54ef8bb3…`): rc 0 · stderr 0 B · v2.1 = v2.2 바이트 같음 (두 번 돌림).
- 동결 · 의존 16 + 등록 초안 = **17/17 git blob 같음** (`out/frozen_blob_compare_v22.txt`).  등록 초안 sha256 `e75a0ef7306ec8a6…` 그대로.
- 가벼운 시험 (v22 사본 · `S3R3_SKIP_HEAVY=1`) = 89 돌림 · OK · 건너뜀 1 (test_39) · 67.8 s (`out/light_suite_v22.txt`).  무거운 test_39 와 r2 회귀는 안 돌림.

## 3. 새 지적

### RC2-01 (P3 · v2.2 가 만듦 = v2.1 대비 회귀) — 관측기 사슬 도중에 신호로 끊기면 TECH_TOOL

- **반례**: 관측기 `on_step` 이 비유한 `j_bn` 을 `_nf` 로 적은 뒤, `W_b` · `w_blade` 기록이나 `sum_pos_blade += max(w, 0)` 전에 SIGTERM 이 온다 (`_raise_term` → `TerminationSignal` · L4307).
- **기대**: 등록 L343 대로 TECH-자원 (신호) · `RERUN_ONCE` · 같은 환경 다시 허락.  v2.1 은 이렇게 낸다.
- **실제 v2.2 — 실제 12 칸 연기**:
  - S3 (`j_bn` 기록 뒤) · S8 (`blade_work_step` 입구 · `j_bn` 기록 뒤) = TECH_TOOL `STEP_CHAIN_NO_W_B` + `STEP_CHAIN_NO_W_BLADE`.
  - S4 (`W_b` 기록 뒤) = `STEP_CHAIN_NO_W_BLADE`.
  - S5 (`w_blade` 기록 뒤 · 합 갱신 전) = `W_BLADE_NONFINITE_BUT_OBSERVED_SUM_FINITE`.
  - 대조 S7 (같은 자리에 신호 · 유한 j) = 두 판 TECH_RESOURCE.
- **실제 v2.2 — 팔 · 묶음** (`cx_v22_rc01_suite.py` · R7 시도 1 = 연기 예외 영수증 + 실행 기록 `SIGNAL`):
  - v2.1 = TECH_RESOURCE · `RERUN_ONCE` · `--verify-out` rc 0 · 같은 환경 다시 허락 (시도 2).
  - v2.2 = TECH_TOOL · `FIX_TOOL_NEW_PIN` · rc 2 · 다시 거부 `NEXT_ACTION_FIX_TOOL_NEW_PIN`.
  - 묶음 판정은 두 판 모두 `3B0_R3_TECH_HOLD`.
- **원인 [코드 읽기]**:
  - 신호는 BaseException 이다.  관측기 감싸개는 MemoryError · Exception 만 잡는다 (L1012–1021).  신호는 감싸개를 지나 `run_r3_arm` 에서 잡힌다 (L1598).
  - 그래서 신호는 센 오류도 자리 기록도 아니다.  `observer_steps_located` (L2149) 는 '모두 자리 앎' 을 내고, 그 걸음은 면제되지 않는다.
  - 상한 끝 걸음 면제 (L2270) 는 기록이 5,000 일 때만이다.
- **노출과 등급**:
  - 비유한 읽기가 있는 걸음의 사슬 구간 (짧은 구간) 에 신호가 떨어질 때만 생긴다.  기록 상한을 넘긴 뒤의 걸음은 기록이 없어 무해하다 [추론].
  - 드물기 때문에 N3 선례 (드문 틀린 부류) 를 따라 P3 로 둔다.
  - 단, 맡긴 질문 '정직한 끊김을 막는가' 에 해당한다 (재실행 거부 · rc 2).  부류 규약만 보면 P2 다.
- **변형 [추론 · 재현 안 함]**: 최대 갱신 블록 (L1091–) 도중의 신호.
- **고침 방향 [제안]**:
  - 예외 영수증의 예외가 `TerminationSignal` · `KeyboardInterrupt` 이면, 마지막 관측 호출의 걸음을 잘린 걸음으로 면제한다 (관측 합 대조 포함).
  - 그 영수증의 관측기를 '깨끗' 으로 보지 않는다.
- **근거**: 직접 재현 · 코드 읽기.  신호는 프로세스 안에서 `drv.TerminationSignal` 을 raise 해서 만들었다 (OS 신호 · kill 0 → `unshare` 불필요).
- **재현**: `for v in v21 v22; do env RC_VER=$v $E python3 -B cx_v22_smoke.py; env RC_VER=$v $E python3 -B cx_v22_rc01_suite.py; done`

### RC2-02 (N1 의 남은 칸 · v2.1 부터 · 모 항목 P1 잣대) — 구성상 null 인 per-disk float 잎을 가리키는 반환 기록

- **반례**: 원판 0 을 ATTACHED 로 만든다 (`per_disk_tail_am_jn_max[0]` = 1e-6 · 분리 칸 모두 None · 대조 C0 = FAIL `NEG_CONDITION` 만).  그 위에 core_return 기록 `per_disk_separation[0].separation_ke` 또는 `.separation_time` 을 둔다.
- **기대**: TECH-도구.  정직한 NaN 과 가를 수 있다 [원자료 대조 · 커널 줄]:
  - 분리 칸은 커널이 SEPARATED 사건에서만 채운다 (L1609–1616).  다른 범주는 None 이다 (L1757–1781).  r2 검증기도 None 이 아니면 오류로 본다 (L2517–2522).
  - `separation_time` = `float(sim_time)` 이고, `sim_time` 은 등록 단계표의 고정 dt 의 합이다 (L1209 · L1236 · L1269).  그래서 비유한이 될 수 없다.
- **실제**:
  - 두 판 모두 TECH_ARM → 두 판 결정론 FAIL.  묶음 (R7 두 판) = `3B0_R3_HOLD` · rc 0.
  - 같은 원판의 `separation_step` · `separation_com_v` 기록은 v2.2 에서 TECH_TOOL 이다 (고친 범위).
- **재현**: `cx_v22_chain.py` C1 · C2 줄 (두 판) · 직접 재현.
- **처분 [제안]**: 둘 중 하나.
  - 비-float 규칙에 '범주가 SEPARATED 가 아닌 원판의 `separation_*` 기록' 과 '`separation_time` 기록' 을 더한다.
  - 또는 `T_coh` 처럼 알려진 한계로 적는다.

### RC2-03 (N1 의 남은 칸 · v2.1 부터) — 거꾸로 방향: 원인 기록 없이 합만 비유한

- **반례** (R7 · 두 판):
  - (가) 관측 `sum_pos_blade_observed` NaN · 커널 합 유한 · 걸음 기록 없음 (F3).
  - (나) 커널 합 셋 NaN (정제 기록 포함) · 관측 합 유한 · 걸음 기록 없음 (F4).  커널 `sum_pos_blade` 만 NaN (F5).
  - (다) 위쪽 기록 없는 외톨이 `w_blade` NaN + null 합 (B6).
- **기대**: TECH-도구 [코드 읽기]:
  - 두 합의 비유한은 같은 호출의 `w_blade` NaN · +inf 에서만 나온다.  관측기는 그 값을 합 갱신 전에 기록한다 (L1080–1082).
  - NaN `w_blade` 는 유한 피연산자의 넘침으로 생기지 않는다 (inf − inf 가 필요하다).
  - 정직 가능 대조: 커널 `cum_D_c` 만 NaN (F6 · 부분 투영 항의 −inf 로 가능) → TECH_ARM 이 맞다.
- **실제**: (가) · (나) = TECH_ARM → 두 판 결정론 FAIL.  (다) = 묶음 HOLD rc 0.  v2.1 = v2.2.
- **재현**: `cx_v22_chain.py` F3–F6 · B6 줄 · 직접 재현.
- **고친 사람 README 와의 관계**:
  - (다) 는 §14-5 6 (가) · (나) 의 경계로 적혀 있다.  다만 '유한 피연산자의 넘침' 이유는 ±inf 에만 맞는다.
  - (가) · (나) 는 적혀 있지 않다.

### RC2-04 (P3 · 시험) — 변이가 남긴 시험 공백 셋 (도구 동작은 맞음)

- **M14** (ANY 잎 목록에서 `ratio_max_b` 를 뺌 = 정직 기록을 거부하는 쪽) — 정직 대조가 없다.  `ratio_max_b` 기록은 정직하게 나올 수 있다: `la_b_ratio` 가 아주 작은 e_scale 에서 +inf 로 넘친다 (L863–868 · L1088–1090).
- **M15** (`max_jbn` 을 양수 `j_bn` 0 개에서도 받음) — 나쁜 쪽 입력이 없다.  내 단위 반례 D1 은 v2.2 가 잡는다.
- **M17** (`P_dwell` 을 DWELL 첫 호출부터 받음) — 창 첫 걸음 전의 기록 입력이 없다.

(관찰 · 지적 아님) S1 의 `LOAD_FIELD_INVALID` 는 연기 길이 탓이고 v2.1 과 같다.

## 4. 변이 (내 목록 34 개 · 고친 사람 목록과 따로)

- **하네스**: `scripts/mut_run.py`.  변이마다 `copies/v22` 의 새 사본 (`mut/<id>` · 끝나면 지움) 에서 새 시험 열 test_79–88 을 돌렸다.  대조 OK · 60.7 s · 결과 `out/mutations_v22.{json,txt}`.
- **잡힘 30/34** — 모두 옳은 이유 (실패한 하위 이름이 끈 지킴을 가리킨다):

  | 변이 | 끈 지킴 | 잡은 시험 |
  |---|---|---|
  | M01 · M02 · M06–M10 | 사슬 | test_80 |
  | M03–M05 · M11–M13 | 합 | test_79 (M12 는 test_87 도) |
  | M16 · M18 · M19 | 관측 잎 | test_81 |
  | M21 · M22 | 반환 잎 | test_82 |
  | M23 · M24 | N5 | test_85 |
  | M25–M27 | N2 | test_83 |
  | M28–M30 · M34 | N4 | test_84 |
  | M31–M33 | N6 | test_86 |

- **생존 4**:
  - M14 · M15 · M17 = RC2-04.
  - M20 (`domain_exit_info` 아래 경로 규칙을 뺌) = **같은 동작**.  아래 경로 기록은 `CORE_RETURN_VALUE_NOT_NULL` 로 여전히 TECH_TOOL 이고 사유 코드만 다르다 (`cx_v22_m20probe.py` · 규칙은 그 프로세스 안에서만 바꿈).
- **시험 먼저 확인**: 최종 시험 파일을 v2.1 도구 사본에서 새 열만 돌렸다 → 하위 실패 57 · 실패 함수 9 (test_79–86 · test_88) · 오류 0 · test_87 (정직 대조) 통과 · 1.3 s (`out/red_v22tests_on_v21tool.txt`).

## 5. README §14 · `v22/` · 커밋 본문 대조 (판정 뒤에 읽음)

**같은 것**
- 가벼운 시험 89 · OK · 건너뜀 1 (README 69 s · 내 67.8 s).
- `--plan` 3,067 B · `--check` 3,437 B · v2.1 과 바이트 같음.
- 동결 16/16 (내 17/17 = 16 + 등록 초안).
- 도구 · 등록 sha256.
- 반례 스크립트 8 · rc 0:
  - 일곱은 내 사본의 출력이 `v22/recheck_rerun/out/` 과 바이트 같다.
  - `cx_v22_added.py` 는 내 사본 안에서 다시 돌려 바이트 같다.
  - §14-2 의 v2.1 → v2.2 줄 차이 표가 내 출력과 맞는다.
- 커밋 본문 다섯이 README 와 맞는다.

**숫자 차이 (설명됨)**
- **시험 먼저**: README = 하위 실패 55 (커밋 ① 의 시험) ↔ 내 57 (최종 시험 파일).  커밋 ⑤ 가 더한 하위 둘 (test_80 KE 틀 읽기 · test_85 bool) 로 설명된다.
- **변이**: README 210/211 (생존 Z13 = 같은 동작 · 코드 읽기로 받아들임) ↔ 내 30/34.  목록이 다르다.  내 생존 셋은 README 목록에 같은 꼴이 없다:
  - Z20 은 ANY 를 '모두 받음' 으로 넓히는 쪽이다.
  - Z19 는 최대 위치가 None 인 쪽이다.
  - Z22 는 `domain_exit_info` 규칙을 통째로 끈다.
  - ⇒ "210/211" 이 이 셋의 공백을 덮지 않는다.

**동의하지 않는 점**
1. §14-5 8 "[추론] 정직한 관측기가 B1–B4 꼴을 낼 수 없다" — 신호로 끊기면 정직한 관측기가 B2a 꼴 (외톨이 `j_bn`) 과 B1a 꼴 (`w_blade` NaN + 유한 관측 합) 을 실제로 낸다 (S3 · S5) → RC2-01.  §14-1 결정 2 와 §14-5 6 (라) 는 관측기 오류 (MemoryError · Exception) 만 다루고 신호는 다루지 않는다.
2. §14-1 결정 4 · §14-5 4 "float 정상 null 잎은 정직한 NaN 과 겉이 같아 못 가름" — `adhesion.T_coh` 에는 맞다.  그러나 per-disk `separation_time` (늘 유한) 과 SEPARATED 가 아닌 원판의 `separation_ke` (구성상 None) 에는 맞지 않는다 → RC2-02.
3. 거꾸로 방향 (합만 비유한 · 원인 기록 없음) 은 §14-5 에 없다 → RC2-03 (가) · (나).
4. H5 처분 (§14-1 결정 1) 에는 동의한다 — 내 판정 전 기록과 같다.

**판정 바뀜 1 건**: RC2-04 를 판정 전에는 "변이 생존 넷" 으로 적었다.  README 를 읽은 뒤 M20 을 직접 탐침해 같은 동작임을 확인하고 셋으로 줄였다.  README 때문이 아니라 탐침 결과 때문이다.  나머지 판정은 그대로다.

## 6. 돌린 명령 (모두 리포 밖 · 한 번에 하나 · `.err` 모두 0 B)

```
WT=<작업 트리>; mkdir -p $O/copies/v21 $O/copies/v22
for c in 55fb4ba53:v21 43b065b2f:v22; do git -C $WT archive ${c%:*} scripts docs/reviews/coating_stage3b0_r3_run_20261216 \
  docs/data/coating_stage3b0_c0_diag_20261215 docs/data/coating_stage3b0_r2_20261214 docs/data/coating_stage3b0_20261213 \
  | tar -x -C $O/copies/${c#*:}; done
for v in v21 v22; do cd $O/copies/$v; env $E python3 -B scripts/coating_mpm_stage3b0_r3.py --plan > $O/out/plan_$v.json
  env $E python3 -B scripts/coating_mpm_stage3b0_r3.py --check > $O/out/check_$v.json; done        # rc 0 · 바이트 같음
cd $O/copies/v22 && env S3R3_SKIP_HEAVY=1 $E python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3   # 89 OK skip 1
cd $O/scripts
for v in v21 v22; do for s in cx_records cx_suite cx_env cx_misc cx_extra cx_observer cx_observer_loops \
  cx_v22_chain cx_v22_smoke cx_v22_rc01_suite cx_v22_env2 cx_v22_comv; do env RC_VER=$v $E python3 -B $s.py > ../out/${s}_$v.txt; done; done
env RC_VER=v22 $E python3 -B cx_v22_m20probe.py > ../out/cx_v22_m20probe_v22.txt
env $E python3 -B mut_run.py                                     # 34 변이 · 새 사본마다 · out/mutations_v22.*
# 시험 먼저: copies/v21 사본 + v22 시험 파일 → 새 열 test_79–88 만 (out/red_v22tests_on_v21tool.txt · 사본 지움)
# 고친 사람 스크립트: env $E python3 -B $O/copies/v22/docs/reviews/coating_stage3b0_r3_run_20261216/v22/recheck_rerun/cx_v22_added.py
# 동결: git -C $WT 의 blob 해시를 55fb4ba53 · 43b065b2f · HEAD 에서 대조 (out/frozen_blob_compare_v22.txt)
```

- 걸린 시간: 가벼운 시험 67.8 s · 변이 60.7 s · 연기 스크립트 각 2 s 안쪽.
- 돌리지 않은 것: 무거운 test_39 · r2 회귀 · `check_all.sh` · `--ban-sweep`.
- 열지 않은 것: 금지 목록 경로.
- 원장 · 진행 기록 · CLAUDE.md 는 쓰지 않았다.
