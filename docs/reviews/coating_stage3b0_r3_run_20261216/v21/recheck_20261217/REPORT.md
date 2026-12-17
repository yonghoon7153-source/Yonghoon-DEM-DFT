# 코팅 r3 도구 v2.1 독립 재확인 (12-17 · 개발 자료 · 판정 아님)

대상 = `179fc7297` (v2.1 · 도구 sha256 `22ca8ce1…`) ↔ `7cc7d0a05` (v2 · `839367a1…`) · 작업 트리 = 분리 HEAD 사본 (추적 파일 무변경 · 커밋 0) · 서버 · Slurm · 망 0.
등급 = 맡긴 정의 (P1 = 묶음 판정이 바뀜 · P2 = 판정 안 바뀌는 틀린 부류 · 빠진 지킴 · P3 = 겉모습 · 시험 · 문서).

## 1. 여섯 지적 판정

| 원장 | 판정 | 확인한 것 | 아직 새는 반례 |
|---|---|---|---|
| PA-P1-01 | **부분 닫힘** | 걸음 자리 · 단계 · 칸 · PINCH/DWELL 모순 · 반환/관측 null 잎 · 사이트 = TECH_TOOL (정직 대조 H1–H7 은 모순 사유 0) | 기록의 결과 사슬은 안 봄 → B1–B4 (§4 N1) = TECH_ARM → 두 판 결정론 FAIL L → 묶음 `3B0_R3_HOLD` · `--verify-out` rc 0 |
| PA-P2-01 | **닫힘** (현실 자리) | 12c 연기 s202 · PINCH 6 걸음: `on_step` 안 `count_nonzero` · `pos_rows.append` · 첫 `_read_e_scale` · `blade_work_step` MemoryError = TECH_RESOURCE (도구 사유 0) | `_stats` (단계 호출 수 +1 전) MemoryError = TECH_TOOL `CROSSCHECK:calls_by_phase…` (N3 · P3) |
| PA-P2-02 | **닫힘** | 다른 소프트웨어 열쇠의 다시 돌리기 = TECH_TOOL `RERUN_ENV_DIFFERS` · `rerun_allowed` · `--run` 지킴 거부 · 같은 환경 PASS/HOLD 정상 | (e) 막다른 길을 `--env-change-check` 가 허락 (N2 · P2) |
| PA-P3-01 | **닫힘** (고친 다섯) | `\n` `\r` `\r\n` 공백 `\u2028` · 전각/아랍 숫자 거부 | `$` 남은 셋 (N4 · P3) |
| PA-P3-03 | **닫힘** (줄 칸) | `n_mass_nodes` −1 · 2**63 · `phase_step` 0 · bool · 7.0 = TECH_TOOL | 형제 칸 `per_phase.*.max_at_phase_step = 7.0` → OK (N5 · P3) |
| PA-P3-06 | **닫힘** | `"X, X"` · `"X,,X"` · `" X ,X"` → rc 2 · 워커 0 · 서로 다른 둘 = 진행 | 없음 |

## 2. 정직한 기록 = 회귀 없음
- 정상 끝: H1 OK · 아홉 깨끗 = `3B0_R3_PASS` rc 0 · 가벼운 시험 79 돌림 OK (건너뜀 1 = test_39) 66.4 s.
- `--plan` v2 = v2.1 바이트 같음 (sha256 `de21184e…`) · `--check` 같음 (`54ef8bb3…` · rc 0 · `CHECK_R3_OK` · 오류 0).
- 정직 TIME_LIMIT 단독 = TECH_RESOURCE · 같은 환경에서 다시 OK = PASS.
- 정직 MemoryError: `on_step` 안 넷 · 루프 전 (코어 · PRE_STEP) · 루프 뒤 (r2 · POST_LOOP) · 코어 NaN 뒤 루프 뒤 = 모두 TECH_RESOURCE.
- 정직 비유한 + 영수증 일치: H2 `P_bar_W` NaN (C) · H3 test_18 꼴 · H5 DWELL 창 + `P_dwell` NaN · H6 RELEASE 셋 + null 합 · H7 `W_b` +inf / `w_blade` −inf + 유한 합 = TECH_ARM · 모순 사유 0 · 두 판 = 결정론 FAIL.
- 같은 환경 다시: TECH_ARM → OK = PASS · 같은 비트 두 번 = HOLD (FAIL C).
- ⚠ 하네스 실수 1 건: `out/cx_observer_v21.txt` 의 BL · AL · AL2 = TECH_TOOL 은 내 하네스가 실행 기록 cause 를 "EXCEPTION" 으로 적은 탓 (워커는 MemoryError → "MEMORY") → 워커 꼴로 다시 = `out/cx_observer_loops_v21.txt` (TECH_RESOURCE).  도구 결과 아님 · 출력은 그대로 둠.

## 3. 알려진 한계 — 나빠졌나
- PA-P3-02 (첫 기록 동일성): **아니오** — `compute_identity` 차이 0 줄 · C09 는 내가 다시 돌리지 않음 [미확인 · README §13-2 = 같음].
- PA-P3-04 (`nonfinite_dropped` · 5,000 자름): **아니오** — `build_receipt` · `run_r3_arm` 차이 0 줄.
- PA-P3-05 (X03 · X17 · X18): **아니오** [변이 직접 안 돌림 · 미확인] — 새 시험에 `REASONS_DIFFER` · `_load_value_ok` 가지만 가르는 것 없음 (grep) · README §13-6 3 과 같음.

## 4. 새 지적
**N1 (P1 — 주 정의: 묶음 TECH_HOLD → HOLD · 원 P101 과 같은 잣대 · 괄호 예시만 보면 P2) — 정제 전 기록의 원인 · 결과 사슬을 영수증과 대조하지 않음.**
- B1a: R7 `nf_step("w_blade","PINCH",9,9)` (nan) + 관측 · 커널 합 유한.  기대 = TECH_TOOL (정직 관측기는 `sum_pos_blade += max(w, 0.0)` 에서 max(nan,0)=nan · max(inf,0)=inf → 합이 null · 도구 L1081) · 실제 = TECH_ARM `NONFINITE:step:w_blade` → 두 판 FAIL L → 묶음 HOLD · rc 0 (L2582 는 `w_nf` 면 합 비트 대조를 빼기만 하고 null 을 요구하지 않음).  B1b (+inf) 같음.
- B1c `K_before` nan 단독 · B2a RELEASE `j_bn` nan 단독 (`W_b` · `w_blade` 기록 없음 · 추가 호출 실패 0) · B2b HOLD_FREE `j_bt` nan 단독 → 같은 TECH_ARM → FAIL L.  정직 관측기는 `w = (k_after − k_before) − w_b` 로 `w_blade` (j 면 `W_b` 도) 기록 + null 합을 같이 낸다 (L1070–1081 · k None 예외 제외) [j → W_b 는 추정].
- B4: 관측 보고에서 원래 null 인 잎 (`per_phase.HOLD_FREE.max_at_phase_step` = 양수 걸음 없음 · `per_phase.PINCH.ulp_ratio_at_max`) 을 가리키는 observer 기록 단독 → TECH_ARM → FAIL · 묶음 (R3) HOLD rc 0.
- B3 (README §13-6 5 에 적힘): 정상 null 잎 `domain_exit_info` · `adhesion.T_coh` 를 가리키는 core_return 기록 → FAIL · 묶음 (R8) HOLD rc 0.  `T_coh` 는 정직 NaN 과 겉이 같아 못 가름 · `domain_exit_info` (dict 또는 None) 는 float 기록이 정직하게 나올 수 없어 가를 수 있음 [추정].
- 대조: v2.1 이 잡는 C04f 꼴 = `3B0_R3_TECH_HOLD` · rc 2.  정직 기록이 B1–B4 를 낼 수 없다 = [추정 · 코드 읽기].
- 고침 방향 [제안]: `w_blade` nan/+inf 기록 ⇒ 관측 `sum_pos_blade_observed` · 커널 합 null 요구 · `K_*` / `j_*` 기록 ⇒ 같은 걸음 `w_blade` 기록 요구 · 관측 기록 ⇒ 양수 걸음 있는 단계의 잎만.
- B5 (P3 · 구조 한계): 코어 반환 뒤 r2 예외 (`core_result_raw` 저장 없음) 면 core_return 기록 경로를 대조할 곳이 없다 — `no_such_key` 덧붙임 받음 · `I_pinch` 앞에 붙이면 동일성 첫 기록이 바뀜 (TECH_ARM 그대로).

**N2 (P2 · 빠진 지킴) — (e) 막다른 길을 `--env-change-check` 가 허락으로 안내.**
- 설정: 아홉 첫 판 = 옛 핀 · R1 TECH_TOOL (`observer_internal_errors` → `FIX_TOOL_NEW_PIN`) · 지금 = 고친 핀 + 새 소프트웨어 열쇠.
- `rerun_allowed` (새 환경) = 거부 `RERUN_ENV_DIFFERS` · 힌트 `--env-change-check` → `env_change_allowed_now` = allowed True (`max_attempts_in_pin` 0) · CLI rc 0 `ENV_CHANGE_ALLOWED` · `run_attempt_problems` = [] → 아홉 팔 교체 뒤 = 아홉 모두 TECH_TOOL (`ENV_CHANGE_INVALID` · `NEW_PIN_WITHOUT_TECH_TOOL` · 계획 오류 `PINS_DIFFER` — OK 였던 8 팔 포함) → TECH_HOLD · "r3 안에서 한 번" 소진.
- 기대 = 첫 판 핀 ≠ 지금 핀이면 일 전에 거부 · 실제 = 허락.  판정은 어차피 TECH_HOLD → P2.  지킴 빠짐은 v2 부터 · v2.1 힌트가 그리로 보냄.  (옛 환경이 남아 있으면 길 있음: 옛 환경 · 고친 핀 시도 2 허락.)

**N3 (P3)** `on_step` 첫머리 (`_stats` · 호출 수 +1 전) MemoryError = TECH_TOOL — 등록 L343 "`MemoryError` 포함 — 어디서 났든)" 과 어긋남 · README §13-6 4 가 적음 · 작은 할당이라 드묾 [추정].
**N4 (P3)** `$` 남은 셋: `_NORMAL_NULL_RE` (L267–272) = 코어 키 `"domain_exit_info\n": null` → OK (모르는 null 키는 `NULL_SOURCE_UNKNOWN`) — 다만 코어 키 집합 자체를 안 봄 (`"foo": 1.0` → OK) 이라 판정 영향 없음 · `_PER_DISK_MSG` / `_LATTICE_MSG` (L1372–1373) = `"invalid per-disk input at disk 3\n"` 일치 True → 고친 메시지가 '파생' (TECH_ARM) 으로 읽힐 길 [끝-끝 미확인].
**N5 (P3)** `per_phase.PINCH.max_at_phase_step = 7.0` → OK (True 는 TECH_TOOL) — `_int` 가 정수 값 float 를 받음.
**N6 (P3 · 보고)** 다른 소프트웨어 열쇠의 다시 돌리기: FAIL 은 서고 OK 는 TECH_TOOL (비대칭) · 표지는 `resolve_suite` 팔 결과에만 · 요약 JSON 에 없음 (rc 0).
**N7 (P3 · 관찰)** CPU 만 다른 다시 돌리기 = 허락 · 같은 비트 TECH_ARM 두 번 = TECH_HOLD (결정론 FAIL 은 6 칸 열쇠) — 허락 대조 (4 칸) ↔ FAIL 대조 (6 칸) 열쇠가 다름 · OS · 모듈은 열쇠에도 기록에도 없음 (`system` 만).

## 5. (a)–(e) — 등록 §6-4 근거 (줄 번호 = 등록 초안 파일)
- **(a) 소프트웨어 열쇠만 · CPU/노드 허용**: 지지 = L363 "(계산 서버의 OS · 모듈 · Python · NumPy · BLAS 판이 바뀌어 기록된 열쇠로 돌릴 수 없음)" — 환경 교체 사유에 CPU 없음.  반대 읽기 = L368 "열쇠 = Python · NumPy · BLAS 이름 · 판 · **BLAS 코어** … · **CPU 모델**" (L341 "같은 환경" 을 이 열쇠로 읽으면 CPU 도 같아야).  둘 다 읽힘 · 도구 = 앞 읽기 + FAIL 은 6 칸 (N7) · L363 의 OS · 모듈은 기록 안 됨.
- **(b) TECH-자원 단독 다시에도 같은 환경 검사**: L343 "그 팔만 같은 입력으로 **한 번** 다시" 는 환경을 말하지 않아 이 줄만으론 약함.  지지 = L363 "환경을 바꿔 아홉 팔을 다시 돌리는 것은 같은 환경으로 다시 돌릴 수 없을 때 … 만 … 일부 팔이 아니라 아홉 팔 모두" + L357 "환경 교체도 같은 핀의 횟수에 넣는다" → 더 엄격한 읽기로 지지됨.  결과: 정직 TIME_LIMIT 뒤 모듈이 바뀐 서버에서 한 팔 다시 = v2 PASS → v2.1 TECH_HOLD (의도된 변화).
- **(c) 다른 환경 다시의 FAIL = FAIL · 표지는 팔 결과만**: §6-4 가 직접 안 정함.  가까운 근거 = L358 "결과를 본 사람이 FAIL 을 TECH 로 (또는 거꾸로) 옮기지 않는다" · L357 "다른 환경에서 난 오류끼리는 같은 TECH-팔의 반복 (FAIL) 으로 묶지 않는다" (결정론 FAIL 만 막음).  반대 = L350 "실행 기록과 영수증의 모순 · 원인으로 설명되지 않는 결측" … TECH-도구 우선 — 등록 밖 한 팔 환경 교체를 그 부류로 보면 TECH-도구.  요약 표 미표지는 등록 요구 없음 → N6 (P3).
- **(d) `--arms` 중복 = rc 2**: L357 "같은 도구 판 (같은 핀) 에서 팔마다 실행은 많아야 둘이다" — 한 `--run` 안 같은 팔 두 작업 = 한 시도 번호를 둘이 다툼.  확인 rc 2 · 워커 0 → 지지.
- **(e) 환경 교체 + 도구 수정 둘 다 필요한 팔 = 길 없음**: L357 "TECH-도구로 도구를 고친 새 판 (새 핀 …) 은 그 판에서 다시 센다 — 실행 수를 늘리는 길은 이 하나" · L363 "r3 안에서 한 번 · … 아홉 팔 모두" — 둘을 잇는 문장 없음 → 등록에도 길 없음 = 1저자 몫.  도구 = TECH_HOLD + N2 오도.

## 6. 범위 · 동결
- `git diff --name-only 7cc7d0a05 179fc7297` = 37 파일 · 모두 도구 · 시험 · `docs/reviews/coating_stage3b0_r3_run_20261216/` 안 · 등록 초안 차이 없음.
- 동결 · 의존 16 파일 blob 같음 (DIFF 0): `coating_mpm_stage3b.py` blob `4155caeb…` (sha256 `b31cb64b…`) · `coating_mpm_stage3b_r2.py` blob `5084718f…` (sha256 `ab689901…`).
- 시험 diff 지운 줄 8 = 바뀐 옛 시험 셋 (`_v2_suite` 다시 허락을 첫 판 환경 mock 아래로 · DWELL 창 하위를 정직 꼴로 · 옛 핀 TECH_TOOL / 새 핀 TIME_LIMIT 하위를 지금 환경으로) · 지운 하위 0.

## 7. README §13 대조 (판단 뒤 읽음)
- 같음: N3 (§13-6 4) · (a)(b)(c)(e) 해석 (§13-6 6) · B3 (§13-6 5) · 지운 줄 = 바뀐 옛 시험 (§13-3).
- README 에 없음: N1 의 B1 · B2 · B4 (결과 사슬) · B5 · N2 (`--env-change-check` 허락) · N4 · N5 · N7.

## 8. 돌린 명령 (모두 `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1` · `python3 -B` · 한 번에 하나)
- `git -C <사본> show 7cc7d0a05:scripts/coating_mpm_stage3b0_r3.py > v2_tool/…` (읽기만)
- `python3 -B scripts/run_tool_ver.py {v2|v21} --plan` · `… --check` → `out/plan_*.json` · `out/check_*.json`
- `git -C <사본> diff --name-only 7cc7d0a05 179fc7297` · `git -C <사본> ls-tree` blob 대조 → `out/frozen_list.txt` · `out/frozen_blob_compare.txt`
- `cd scripts && python3 -B cx_records_v21.py` · `cx_suite_v21.py` · `cx_observer_v21.py` · `cx_observer_loops_v21.py` · `cx_env_v21.py` · `cx_misc_v21.py` · `cx_extra_v21.py` → `out/cx_*.txt`
- 사본에서 `S3R3_SKIP_HEAVY=1 … python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3` → `out/light_suite.txt` (test_39 안 돌림)
- 시험 하위 프로세스가 만든 `__pycache__` 둘 지움 → `git status --short --ignored` 빈 출력.
