# 코팅 3B-0 r3 도구 v2.4 묶음 1 — 고친 기록 (2026-12-18 → 12-20 · DEVELOPMENT_DATA_ONLY · 판정 아님)

> **근거**: Codex v2.3 판정 `docs/reviews/codex_review_coat3b0r3_tool_v23_20261217.md` (V23-P101 · P102 · P106 · P201 · P202 · P301 · Q5 · Q6 · Q7) 와 그 증거 `docs/reviews/codex_coat3b0r3_tool_v23_evidence_20261217/` · 비준된 계획 `docs/reviews/coating_stage3b0_r3_tool_v24_plan_20261218.md` (✅ 1저자 12-18 *"v2.4 권고대로"* = §6 Q1–Q4 권고대로 — 계획 L3 · L104 와 README L520 의 기록).  원장 `docs/reviews/findings.json` 은 읽기만 (`R3V23-P101` · `P102` · `P106` · `P201` · `P202` · `P301` · `R3V23-Q701` · 다시 연 `R3T-P107` · `R3PA-P202` · `R3T-P109` · `R3T-P110`).
> **범위 (묶음 1)** = 계획의 A (환경 교체 자격 · Q1 · Q2) · D (회계 · 대기열 상태 정확 읽기) · F (요약 실행 칸 · 열쇠 칸 형식) · H (발사 전 열쇠 중지 줄 · Q4) · G 의 두 경계 (v2.3 L4188 · L4208).  **묶음 2 몫은 건드리지 않음** — `R3V23-P103` · `P104` · `P105` · `R3R3-P201` · `R3RC-P301` · `R3FX-P301` · `R3R2-P203` 의 하위 · L1407 · L2306 · IN_STEP · M55 (기록 분류 경로 · `classify_attempt` · `record_receipt_problems` 무변경 = §5-4).
> **지위**: 등록 런 0 · 서버 접속 0 · 실제 제출 0 (가짜 Slurm 만) · MPM 적분 0 (test_99 = 시험용 대역 코어 · 작은 단계표) · OS 신호 0 · s404 적분 0.  무거운 test_39 · 동결 r2 회귀는 돌리지 않음 (§8 [미확인]).  README 는 고치지 않았다 — §16 은 문서 단계가 이 기록으로 쓴다 (§7 = 대체 표지를 붙일 문장).
> **가지 · 컨테이너**: 임시 가지 `tmp/coat-r3-v24-1218` (기반 `7aa3fb519` = 도구 v2.3 · push 없음).  12-18 의 컨테이너 (Python 3.13.18 · NumPy 2.5.3 · threadpoolctl 3.8.0) 가 12-20 에 다시 시작됐다 — 같은 판의 Python · NumPy · threadpoolctl 이 다시 깔렸고 CPU 모델이 다르다 (`--check` 의 완전 열쇠 sha256 이 두 기계에서 다름 · §5-2).  12-20 의 확인은 모두 이 기계에서 다시 돌렸다.

## 0. 커밋 (차례대로 · 모두 이 가지)

> **본 가지 반입 (12-21 · `cherry-pick -x`)**: 이 기록의 커밋 번호는 본 가지 번호로 바꿔 적었다 (임시 가지 번호는 각 커밋 메시지의 "cherry picked from commit" 줄 · 증거 파일 이름의 번호는 임시 가지 그대로) · 경로는 이 파일 자리 기준으로 고쳤다 (내용 무변경).

| sha | 시각 (UTC) | 제목 | 내용 |
|---|---|---|---|
| `b029f4fd7` | 12-18 08:35 | Coating r3 tool v2.4: tests first for bundle 1 (environment change eligibility, exact accounting states, summary and key forms, check stop, probe boundaries) | 시험 파일만 (test_95 – test_105 · 바꾼 옛 기대 test_69 · 75 · 86 · H 의 호스트 독립 도우미) + 적색 기록 `tests_first_red_b1_20261218.md` |
| `6a0e89dad` | 12-18 08:53 | Coating r3 tool v2.4: one eligibility test for the nine-arm environment change | A (도구) · 실행기 · 블록 핀 줄 · 시험 셋 고침 (test_70 Q2 기대 · test_97 사유 자리 · test_99 대역 자리 = §4-3) |
| `37db5ed10` | 12-18 08:58 | Coating r3 tool v2.4: queue and accounting states read whole and exactly | D (실행기 · 블록 · test_44 와 `_FakeSlurm` 의 응답 꼴) · 도구 무변경 |
| `a12dd87c4` | 12-18 09:05 | Coating r3 tool v2.4: summary run fields and key fields keep their form; check stops on an incomplete key | F (P201 · P202) · H (도구 `--check` · 실행기 check 줄) · 핀 줄 |
| `baf3914f5` | 12-18 09:17 | Coating r3 tool v2.4: key field-form check covers the software key only | P202 를 소프트웨어 열쇠 네 칸으로 좁힘 (§1 F-P202 · 묶음 2 `R3V23-P104` 와 겹침 피함) · 핀 줄 |
| `ac09aaa02` | 12-18 09:36 | Coating r3 tool v2.4: test inputs for three guards the targeted mutants passed (tests only) | 겨눈 변이 1 회차의 생존 셋 (A11 · A13 · D05) 을 잡는 시험 입력 (§6) |
| `19250be2e` | 12-20 21:08 | Coating r3 tool v2.4: test that the environment-change history does not echo a reason in another form (tests only) | test_95 마지막 하위 시험 (§1 A-이력 · 적색 = §4-4) |
| `fbc310f89` | 12-20 21:09 | Coating r3 tool v2.4: environment-change history carries the reason only in its registered form | `_env_change_history` 의 사유 가드 · 핀 줄 |
| (이 커밋) | 12-20 | Coating r3 tool v2.4: bundle 1 notes and evidence | 이 기록 · `b1_evidence/` |

- 도구를 바꾼 커밋 (`6a0e89dad` · `a12dd87c4` · `baf3914f5` · `fbc310f89`) 마다 생성기 `scripts/make_coating_stage3b0_r3_block.py` 를 인자 없이 돌려 실행기 `r3_run.sh` 의 핀 줄 (`PINNED_SHA256`) 과 블록 `r3_block.txt` 를 다시 썼다 (손으로 고친 핀 줄 0 · 생성기 자신 무변경 sha256 `0899f7bc…`).  `37db5ed10` 는 실행기 본문을 바꿔 블록을 다시 썼다.  지금 파일 = 실행기 md5 `5686cdb658aa88394cfa6f786d493ee2` · 블록 32,846 B · 생성기 `--check` (12-20 이 기록 커밋 전) = `CHECK_OK r3_block.txt md5=5686cdb658aa88394cfa6f786d493ee2 pins=20` · rc 0.
- 실행기 핀 시험 (test_41 · 43 – 47 · 59 · 60 · 67 · 69) 은 도구 커밋마다 가벼운 묶음 안에서 통과 (기록 = `b1_evidence/checks/light_suites.txt`: `6a0e89dad` 에서 실패 함수 = 아직 안 고친 test_100 – 104 뿐 · `37db5ed10` = test_102 – 104 뿐 · `a12dd87c4` 뒤 106 OK).  `fbc310f89` 은 커밋 전에 TestR3V24EnvChange 5 개만 (OK · 11.591 s) 돌리고 커밋 직후 가벼운 묶음 세 방식을 모두 돌림 (§5-1 · 통과).

## 1. 고친 것 ↔ 등록 근거 ↔ 자리 ↔ 닫은 시험

등록 근거 = 등록 초안 v0.4 §6-4 (sha256 `e75a0ef7…` · 바이트 그대로): L341 TECH-팔 = "그 팔만 같은 입력 · 같은 환경으로 한 번 다시" · L343 TECH-자원 = "같은 입력으로 한 번 다시" · L345 – L350 먼저 가르기 (L350 = TECH-도구가 가장 앞섬 · 모순 · 원인으로 설명되지 않는 결측) · L357 시도 한도 ("같은 핀에서 팔마다 실행은 많아야 둘" · "**환경 교체도 같은 핀의 횟수에 넣는다** … 그 핀에서 이미 2 회 돈 팔이 하나라도 있으면 아홉 팔 모두를 환경 바꿔 다시 돌릴 수 없다") · L360 – L363 TECH 동안 열람 경계 (L361 "TECH 가 하나라도 있으면 **비교 수치 없이** 판정 · 부류 · 사유 코드 · 팔 ID · 영수증 sha256 만" · L363 아홉 팔 환경 교체 = 같은 환경 불가 시만 · 값을 열기 전에 사유 · 1저자 승인 · r3 안에서 한 번 · 아홉 팔 모두 · 같은 핀 횟수 · "첫 판은 열지 않은 채 sha256 으로 남기고 판정 = 새 판 · 판정 뒤 두 판 모두 보고한다") · L368 열쇠 = Python · NumPy · BLAS 이름 · 판 · BLAS 코어 (threadpoolctl `architecture` · 없으면 '미기록') · CPU 모델.  코드 줄 = v2.4-b1 도구 (`fbc310f89`) · 실행기 [코드 읽기].

| 항목 | 고친 것 | 등록 근거 | 자리 (v2.4-b1) | 닫은 시험 |
|---|---|---|---|---|
| **A** `R3V23-P101` (다시 연 `R3T-P107`) | **자격 함수 하나** `env_change_eligibility` — 사전 허가 (`--env-change-check` · `env_change_allowed_now` · `--run` 가드 · `rerun_allowed` 의 안내) 와 사후 판정 (`env_change_plan` → `resolve_suite`) 이 같은 함수 · 같은 조건 (§2).  자격 없는 두 번째 판 = 이력 위반 → 두 번째 판 (또는 사유) 이 있는 팔마다 TECH-도구 `ENV_CHANGE_NOT_ELIGIBLE_<코드>` (오류 목록 `env_change_errors`) · PASS 불가 | L357 · L363 · L350 | `env_change_eligibility` L3197–L3291 · `env_change_plan` L3294–L3304 · `env_change_allowed_now` L3442–L3454 · `resolve_suite` L3336–L3385 (자격 없음 L3357–L3361) · `_err_code` L3191–L3194 · `ENV_CHANGE_TOOL_GUIDE` L3396 | test_95 · test_97 · (test_69 · test_86 기대 고침) |
| **A** `R3V23-P102` · Q1 (다시 연 `R3PA-P202`) | **승인된 아홉 팔 교체 = 새 판으로 판정** — 아홉 팔 모두 시도 2 로만 판정 (v2.3 의 '옛 판 FAIL 을 고름' 제거) · 새 판에 풀리지 않은 TECH 가 하나라도 있으면 `3B0_R3_TECH_HOLD` (비교 수치 없음 · `next_action` = `CLOSED_TECH_HOLD` · 세 번째 실행 없음) · 소수 열쇠 규칙은 새 판끼리만 봄 (옛 FAIL 이 새 판 팔을 TECH-도구로 만들지 않음) · 옛 판은 판정 동안 영수증 sha256 만 (`first_attempt_receipt_sha256`) | L363 "판정 = 새 판" · L357 · L361 | `_resolve_env_change` L3307–L3314 · `resolve_suite` L3355–L3356 · 소수 열쇠 L3371–L3382 | test_96 |
| **A-이력** (L363 "판정 뒤 두 판 모두 보고") | **요약의 이력 절** `environment_change` (판정 · TECH 두 요약 모두) = `eligible` · `reason` · 자격 없음이면 `errors` (코드 12 개까지) · 자격 있음이면 `old_run` = 팔마다 `tag` · 옛 판 `class` · 옛 영수증 sha256.  판정은 이 절을 읽지 않는다 (만든 뒤에 붙임).  v2.2 의 `env_notes` (N6 · FAIL 이 섰다는 표지) 는 표지를 만들던 세 자리가 Q1 · Q2 로 모두 사라져 함께 뺌.  **사유는 등록 꼴 (`_REASON_RE`) 일 때만** 싣는다 — 손으로 고친 다른 꼴 (실행기 · `--run` 은 폴더 전에 거부) 은 `null` (TECH 요약 = 코드만 · 기록 글 아님) · 12-20 `19250be2e` → `fbc310f89` | L363 · L361 | `_env_change_history` L3830–L3847 · `_tech_summary` L3850–L3884 (L3882–L3883) · `evaluate_r3` L3913 (TECH) · L4030–L4031 (판정) | test_95 (마지막 하위 시험) · test_96 |
| **Q2** (Codex Q5 (c)) | **자격 있는 교체 없이 다른 소프트웨어 열쇠 = TECH-도구 (OK · FAIL 모두)** — 한 팔 다시 돌리기의 열쇠가 첫 판과 다름 → `RERUN_ENV_DIFFERS` (v2.3 = FAIL 이면 서 있음 + `RERUN_ENV_DIFFERS_FAIL_STANDS`) · 판정 시도들 가운데 소수 열쇠의 팔 → `SOFTWARE_KEY_DIFFERS_FROM_SUITE` (v2.3 = FAIL 예외 + `…_FAIL_STANDS`).  CPU 모델 · BLAS 코어만 다름 = v2.3 규칙 그대로 (네 칸 = 다시 돌리기 허가 최소 · 결정론 FAIL = 여섯 칸 같음 · Codex Q5 (a)) | L341 · L343 · L350 · L363 | `_resolve_pin_block` L3067–L3102 (L3082–L3086) · `resolve_suite` 소수 열쇠 L3371–L3382 | test_98 · (test_70 · 75 · 86 기대 고침) |
| **D** `R3V23-P106` (다시 연 `R3T-P109`) | **상태 칸을 통째로 · 정확히** — 새 `exact_state`: 끝의 `\|` 하나만 떼고 실행기의 알려진 상태 목록 (`known_state`) 과 정확히 같을 때만 · Slurm 의 `CANCELLED by <숫자>` (끝 `\|` 있거나 없거나) = CANCELLED · 그 밖 (`TIMEOUT2\|` · `TIMEOUT\|9` · `T1IMEOUT` · `TIMEOUT OTHER` · 소문자 · 공백) = 상태 아님 → 회계 기록 없음 → 기존 `ACCOUNTING_UNKNOWN_STATE` 길 (TECH-자원 허가 없음 · 도구 = TECH-도구).  sacct 는 응답 첫 줄 전체 (v2.3 = 첫 낱말을 `tr -cd 'A-Z_'` 로 거름).  squeue 상태 (v2.3 L644 · 회계를 물을지 정하므로 판정에 들어감) 도 같은 규칙 · 비지 않은 줄이 하나일 때만 → 아니면 `SQUEUE_UNKNOWN_STATE` (기록 · 허가 없음).  탐침 상태 `pr` (v2.3 L732) 은 **표시 전용** — `start` 가 날 표지를 재현한 탐침 결정과 정확히 비교하고 다르면 거부 (L482–L493) → 거름 그대로 두고 주석 · 시험으로 증명 | L343 · L347 · L350 | 실행기 `known_state` L176–L183 · `exact_state` L189–L209 (설명 L185–L188) · `job_state` L667–L724 (squeue L669–L682 · sacct L684–L716) · `do_status` 의 `pr` L769–L770 · `do_start` 표지 비교 L482–L493 | test_100 · test_101 · (test_44 응답 꼴 고침) |
| **F** `R3V23-P201` (다시 연 `R3T-P110`) | **요약 실행 칸 세 개의 쓴 꼴** — `wall_s` = 음 아닌 int · `env` = `env_record()` 칸 11 개 정확히 · 칸마다 형 (`thread_env` 칸 · `blas_lapack` 의 `name` · `version_parts`) · `code_sha256` = 정확히 `{files, frozen_pins_ok}` (`files` 열쇠 = 런타임 파일 · 값 = sha256 또는 null) · 없으면 허용 · 그 밖 (아래 · 자리에 `gates` · 다른 칸 · 다른 형) = `summary_run_field:<칸>` → 검증 실패 · `--verify-out` rc 2 · 정식 묶음 rc 2.  자동으로 쓴 정직한 요약 (TECH · PASS · 승인된 교체) 은 그대로 통과 (`make_summary` 무변경 — v2.3 도 `wall_s` 를 int 로 씀) | L361 · L362 | `ENV_RECORD_FIELDS` L4104–L4105 · `summary_run_field_problems` L4108–L4149 · `verify_summary` L4152–L4163 | test_102 |
| **F** `R3V23-P202` | **열쇠 칸 형식을 집합 · 표에 넣기 전에** — 소프트웨어 열쇠 네 칸 (Python · NumPy · BLAS 이름 = 글자 또는 null · BLAS 판 = 글자 목록 또는 null) 이 꼴이 아니면 `software_key()` = None (해시 안 되는 튜플이 생기지 않음) · 그 팔 TECH-도구 `ENV_KEY_FIELD_FORM` → 구조화된 `3B0_R3_TECH_HOLD` (v2.3 = `TypeError` · rc 1).  BLAS 코어 · CPU 모델의 형은 묶음 2 `R3V23-P104` 몫 (집합 · 표에 들어가지 않고 JSON 글로 비교됨) — 12-18 `baf3914f5` 에서 좁힘 (넓은 판은 Codex `records.py` 의 `cpu_model=False` 줄을 바꿨다 = P104 의 하위) | L350 · L368 | `env_key_fields_wellformed` L474–L491 · `software_key` L513–L522 · `resolve_suite` L3365–L3366 | test_103 |
| **H** `R3V23-Q701` · Q4 | **발사 전 중지 줄** — `--check` 가 만든 환경 기록의 열쇠 여섯 칸 (`ENV_KEY_FIELDS` L176) 중 빠짐 · 빈 · '미기록' · 다른 형이 있으면 `ENV_KEY_INCOMPLETE:<칸들>` · 상태 `CHECK_R3_STOP_ENV_KEY` (그것만이 오류일 때 · 아니면 `CHECK_R3_FAIL`) · rc 2.  실행기 check 줄은 거부 때 상태와 칸 이름을 한 줄로 (`FAIL driver --check (rc=2 BAD CHECK_R3_STOP_ENV_KEY ENV_KEY_INCOMPLETE:blas_core)` 꼴 [코드 읽기] · test_104 는 `FAIL driver --check` 와 `ENV_KEY_INCOMPLETE:blas_core` 를 단언).  완전한 열쇠의 출력은 v2.3 과 바이트 같음 (새 칸 없음 · §5-2).  Codex 첫 실행에서 실패한 test_11 · 17 · 23 · 58 · 65 는 시험 안에서 환경 기록을 채워 호스트의 threadpoolctl 와 무관하게 함 (`@_with_complete_env`) · 실행기 시험은 `-I` 자식이 BLAS 코어를 기록하는 해석기 (`_key_py`) | L368 · 계획 Q4 | `env_key_problems` L494–L510 · `cmd_check` L4586–L4637 · 실행기 `driver_check` L289–L301 | test_104 · (test_42 · 실행기 시험 도우미) |
| **G** `R3V23-P301` 의 둘 (v2.3 L4188 · L4208) | **시험만** — 발사 쪽 탐침 읽기 (`read_probe --for-launch`) 가 int 아닌 씨앗 (202.0 · True · "202" · None · 202.5 · [202]) 과 양수 아닌 · 유한 아닌 작업 메모리 (−32 · −0.5 · 0 · −0 · NaN · ±inf) 를 `FAIL` 로 거부함을 고정 (대조 32 GB = `LAUNCH_OK`).  도구 동작은 v2.3 부터 맞음 — Codex 의 두 돌연변이 (`surv4188.out` · `surv4208.out`) 를 잡는 시험이 없었다.  v2.4-b1 의 같은 줄 = L4353 · L4373 (`read_probe` L4340–L4381 무변경).  나머지 두 경계 (L1407 · L2306) 는 묶음 2 | 등록 §4-3 발사 전 규칙 (탐침) | `read_probe` (무변경) | test_105 |
| **Q7-1** 두 판 원시 기록 | **바꿀 것 없음 · 증명만** — 실행기의 아홉 팔 교체 = `--run --arms all --attempt 2 --env-change-reason <사유>` → 각 팔 `attempt_1` 옆에 `attempt_2` · 작업자는 있는 시도 폴더를 거부 (`REFUSED_EXISTS`) · 실행기에 시도 폴더를 지우거나 옮기는 줄 없음 (`rm` · `mv` = 회계 파일 `job_accounting.txt.new` → `job_accounting.txt` 뿐 · L737 · L756) [코드 읽기] · 묶음에 두 판 파일 모두 | L363 "판정 뒤 두 판 모두 보고" · Codex Q7-1 | `_run_one_worker` · 실행기 `do_rerun_env` L594–L665 (무변경) | test_99 (v2.3 도 통과 · 적색 기록 §2) |

**구현 결정 (선택 · 이유)**:
1. 자격 함수는 하나 · 인자 `recorded` 로 두 때를 가른다: 사전 (`recorded=False`) = 첫 판만 있음 · 새 열쇠 = 지금 환경 (`--env-change-check` 의 경우 시험이 환경 기록을 바꿔 넣음) · 시도 한도 (`plan_env_change_rerun` 무변경) 를 먼저 · 사후 (`recorded=True`) = 시도 1 · 2 · 새 열쇠 = 시도 2 들의 열쇠 · 바꾼 핀 = 시도 2 들의 한 핀.  조건 차례와 코드는 §2.
2. 옛 판 평가는 **옛 판 아홉 시도만으로** (`evaluate_r3({팔: [시도 1]})`) — 판정 · 사유 코드만 읽는다 (TECH 판정은 비교 수치를 내지 않음 · L361).  사전에는 v2.3 과 같은 입력 (첫 판뿐) 이고, 사후에는 두 번째 판을 빼고 본다 (v2.3 사후 검사에는 TECH · TOOL · 시도 한도 조건이 없었다).  옛 판 기록에 사유가 있으면 평가를 건너뜀 (`REASON_ON_FIRST_RUN` 이 이미 막음 · 평가가 이 함수를 다시 부르는 고리 방지).
3. `FIRST_RUN_PIN_NOT_CURRENT` (옛 판이 바꾼 핀 밖) 이면 그 뒤 조건을 보지 않고 `RERUN_ENV_GUIDE` 로 돌아감 (그 앞 조건의 코드는 함께 남음) — 옛 핀의 판은 이 교체의 '옛 판' 이 아니다 (Codex Q5 (e) · 새 핀 절차가 먼저).  현 핀의 TECH-도구는 `OLD_RUN_TECH_TOOL` + `ENV_CHANGE_TOOL_GUIDE` ("TECH-도구 = 환경 교체가 아니라 도구를 고친 새 핀이 먼저 · 그 뒤 " + `RERUN_ENV_GUIDE`).
4. 자격 없는 두 번째 판의 팔 = `_as_tool(resolve_arm(결과), "ENV_CHANGE_NOT_ELIGIBLE_<첫 오류 코드>")` — 팔의 원래 풀이 (핀 블록) 위에 TECH-도구를 얹는다 (사유 목록 맨 앞 · 원래 사유는 뒤에 남음).  `<코드>` = 첫 오류의 `:` 앞 (예 `REASON_MISSING:R1` → `REASON_MISSING`).  두 번째 판이 없는 팔은 원래 풀이 그대로 (묶음 판정은 TECH 가 있으므로 TECH_HOLD).
5. 승인 자체는 실행기 확인 인자 (`--confirm-env-change`) 꼴이고 코드는 승인을 못 본다 — 함수 설명글 넷 (`env_change_eligibility` · `env_change_plan` · `env_change_allowed_now` · 실행기 주석) 에 그대로 적음.
6. `_resolve_env_change` 의 `first_attempt_class` 칸은 뺌 — v2.3 에서도 쓰기만 하고 읽는 자리가 없었다 (v2.3 L3199 [코드 읽기]) · 옛 판 부류는 이력 절 `old_run` 으로만 보고.
7. D 의 상태 목록은 실행기의 기존 `known_state` 그대로 (새 상태를 더하지 않음) · '미확인 상태' 의 길도 기존 `ACCOUNTING_UNKNOWN_STATE` (v2.3 에서 빈 낱말이 되던 꼴이 쓰던 길) — 도구는 회계 기록 없이 시간 · 자원 원인을 받지 않으므로 TECH-도구 (Codex 기대 "미확인 상태, TECH_TOOL, 허가 없음").

## 2. 자격 함수 `env_change_eligibility` — 조건 (정확히) · 경계

**조건 (이 차례 · 하나라도 걸리면 `eligible = false` · 오류 코드는 12 개까지)**:

| # | 조건 | 사전 (`recorded=False`) | 사후 (`recorded=True`) | 코드 |
|---|---|---|---|---|
| (1) | 시도 한도 L357: 아홉 팔 모두 첫 판이 있고, 이 핀에서 두 번 돈 팔이 없다 | 검사 (`plan_env_change_rerun` · 무변경) | — (2) 가 같은 것을 구조로 봄 | `AN_ARM_HAS_NO_FIRST_ATTEMPT …` · `AN_ARM_ALREADY_RAN_TWICE_IN_THIS_PIN …` (안내 글 붙음) |
| (2) | 옛 판 = 아홉 팔의 시도 1 뿐 | 팔마다 시도 번호 = [1] | 팔마다 시도 번호 = [1, 2] | `NOT_ONLY_FIRST_RUN:<팔>` · `ATTEMPTS_NOT_ONE_AND_TWO:<팔>` |
| (2′) | 아홉 팔 밖 폴더 없음 | 검사 | 검사 | `UNEXPECTED_ARM_FOLDER` |
| (3) | 바꾼 핀 = 하나 | 지금 핀 (`pin` 또는 `code_pin()`) | 시도 2 아홉의 핀이 하나 (hex64) | `PINS_DIFFER` (사후) |
| (4) | 옛 판이 바꾼 핀 안 | 검사 → 걸리면 여기서 멈춤 + `RERUN_ENV_GUIDE` | 같음 | `FIRST_RUN_PIN_NOT_CURRENT` |
| (5) | 시도 1 에 사유 없음 · (사후) 시도 2 마다 같은 등록 꼴 사유 (`_REASON_RE` L185 = `^[A-Za-z0-9_.-]{1,80}\Z`) | 시도 1 | 시도 1 · 2 | `REASON_ON_FIRST_RUN:<팔>` · `REASON_MISSING:<팔>` · `REASONS_DIFFER` |
| (6) | 옛 판 소프트웨어 열쇠 하나 · 새 열쇠 하나 · 새 열쇠 완전 (네 칸 모두 비지 않음) · 옛 열쇠와 다름 | 새 = 지금 환경 (`new_key` 또는 `env_key(env_record())`) | 새 = 시도 2 아홉의 열쇠 | `SOFTWARE_KEYS_NOT_ONE` · `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` |
| (7) | 옛 판만으로 평가 = `3B0_R3_TECH_HOLD` (풀리지 않은 TECH · PASS · HOLD 뒤 아님) 이고 그 사유에 TECH-도구 없음 | 검사 (아홉 시도 1 이 다 있고 사유가 없을 때) | 같음 | `OLD_RUN_NOT_TECH` · `OLD_RUN_TECH_TOOL` (+ `ENV_CHANGE_TOOL_GUIDE`) · `EVALUATION_ERROR:<형>` |

**경계 (무엇이 이 함수 밖인가)**:
- 승인 (1저자) = 코드 밖 · 실행기 확인 인자.  "같은 환경으로 다시 돌릴 수 없음" (L363 의 전제) 도 코드가 못 본다 — 사유 글이 그 기록.
- 옛 판 열쇠의 **완전성은 요구하지 않음** (하나이기만 하면 됨 · v2.3 과 같음) — 새 열쇠만 완전해야 함.
- CPU 모델 · BLAS 코어만 다름 = 소프트웨어 열쇠 같음 → 이 함수의 대상이 아님 · 한 팔 다시 돌리기가 허가됨 (v2.3 규칙 · Codex Q5 (a)) · 같은 비트 두 번이어도 여섯 칸이 다르면 결정론 FAIL 아님 (`_resolve_pin_block` · 무변경 = test_98 대조).
- 교체가 기록된 뒤에는 한 팔 다시 돌리기 없음 (`rerun_allowed` 의 `ENVIRONMENT_CHANGE_RECORDED` · 무변경) — 새 판에 TECH 가 남으면 `CLOSED_TECH_HOLD` (L357 "세 번째 실행 없이 `3B0_R3_TECH_HOLD` 로 닫고 1저자").
- 새 핀이 옛 FAIL 을 덮지 않는 규칙 (`pin_note = FAIL_STANDS_A_NEW_PIN_DOES_NOT_OVERWRITE_A_RESULT` · `resolve_arm` 무변경) 은 그대로 — Q1 이 버린 것은 **환경 교체 안의** 첫 판 FAIL 읽기뿐.
- `rerun_allowed` (함수 본문 v2.3 과 바이트 같음) 의 안내 (`--env-change-check` 또는 `RERUN_IN_LAST_SOFTWARE_ENV` + 안내) 는 이 함수의 사전 답을 따른다 → 옛 판에 TECH-도구가 있으면 이제 '마지막 환경에서' 안내로 감.

**코드 대응 (v2.3 → v2.4)**:

| v2.3 | v2.4 |
|---|---|
| 사전 `SUITE_NOT_TECH` (묶음 전체 평가) | `OLD_RUN_NOT_TECH` (옛 판 아홉 시도만) |
| (없음 · 현 핀 TECH-도구 첫 판도 허가) | `OLD_RUN_TECH_TOOL` + `ENV_CHANGE_TOOL_GUIDE` |
| (없음) | `REASON_ON_FIRST_RUN:<팔>` · `UNEXPECTED_ARM_FOLDER` |
| 사전 열쇠 여러 개도 `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` 하나로 | 옛 열쇠 여러 개 = `SOFTWARE_KEYS_NOT_ONE` |
| 사후 `NEW_SOFTWARE_KEY_NOT_COMPLETE_OR_UNCHANGED` | `SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` (사전과 같은 코드) |
| 사후 팔 사유 `ENV_CHANGE_INVALID` | `ENV_CHANGE_NOT_ELIGIBLE_<코드>` |
| 사후 검사에 TECH · TOOL · 시도 한도 조건 없음 | (2) · (7) 이 사후에도 |
| 사전 `FIRST_RUN_PIN_NOT_CURRENT` 뒤에도 다른 검사 계속 | 거기서 멈춤 (안내 `RERUN_ENV_GUIDE` 그대로) |

## 3. 판정 경로가 바뀌는 곳 (v2.3 → v2.4-b1 · Codex 증거 스크립트 다시 돌리기)

Codex 증거 스크립트를 두 사본 (`git archive 7aa3fb519` = v2.3 · `git archive fbc310f89` = v2.4-b1 · 둘 다 리포 밖) 의 루트에서 `PYTHONPATH=. python3 -B -W default <스크립트>` (수치 스레드 1) 로 돌림.  출력 = `b1_evidence/codex_rerun/v23/` · `v24/` · 줄 차이 전부 = `b1_evidence/codex_rerun/diff_v23_v24.txt`.

- **v2.3 사본의 출력 = Codex 가 커밋한 `.out` 과 바이트 같음**: environment · surface · reeval · records · sums · signals · cuts · edges · history (history.py 는 핀 `edc1aa0b2` 의 git 객체만 읽음 → 작업 트리에서 한 번 · Codex `history.out` 과 같음).
- **stats.py 는 돌리지 않음** — Codex 의 로컬 실행 기록 (`check.json` · `check2.json` · `light.log` · `r2.log` · `bootstrap.log`) 을 읽는데 증거 폴더에 없다 · Codex 실행 메타데이터만 출력 (도구 판정 없음).
- **cuts.py · edges.py 는 v2.3 줄 번호로 도구를 고친다** — v2.4 에서는 그 줄이 옮겨져, 고치지 않은 cuts 는 다른 줄을 추적하고 (줄 옮김 산물: 11 줄 중 10 줄 바뀜 · 출력의 `"line"` 칸이 v2.3 번호) edges 는 자기 assert 에서 멈춘다 (rc 1 · stderr 577 B · 리포 밖 경로를 `<scratch>` 로 바꾼 사본 = `b1_evidence/codex_rerun/v24/edges.err` 485 B).  그래서 같은 내용의 줄을 찾아 쓰는 사본 `b1_evidence/codex_rerun/adapted/` (`linemap.py` = difflib 'equal' 줄만 · `edges_adapted.py` · `cuts_adapted.py` · 환경 변수 `S3R3_OLD_TOOL` = v2.3 도구) 을 만들어 두 판에서 돌렸다 — 두 판 출력이 v2.3 출력과 바이트 같음 (줄 대응 = `b1_evidence/codex_rerun/line_map.txt`: 4188 → 4353 · 4208 → 4373 · 1407 → 1447 · 2306 → 2346 · 1004 → 1044 …).  'actual' 칸은 바이트 비교 그대로.
- **바뀐 출력은 세 스크립트뿐** — environment (7 줄) · surface (7 줄) · reeval (1 줄).  records · sums · signals · cuts (줄 대응) · edges (줄 대응) = 바이트 같음.  12-18 (ac09aaa02 사본) · 12-20 (ac09aaa02 · fbc310f89 사본) 의 같은 스크립트 출력도 서로 바이트 같다.

| 반례 (스크립트 · 줄 이름) | v2.3 | v2.4-b1 | 근거 |
|---|---|---|---|
| environment `old_FAIL_then_OK` (승인 교체 · 옛 R1 TECH_ARM · 옛 R3 FAIL → 새 R3 OK) | `R3picked 1` · R3 FAIL · `3B0_R3_HOLD` | `R3picked 2` · 아홉 OK · `evaluate_only [0, "3B0_R3_PASS"]` · PASS | Q1 |
| environment `old_FAIL_then_TECH_ARM` · `…_TECH_RESOURCE` · `…_TECH_TOOL` | `R3picked 1` · R3 FAIL · HOLD · `gates true` | `R3picked 2` · R3 = TECH_ARM / TECH_RESOURCE / TECH_TOOL · `3B0_R3_TECH_HOLD` · `gates false` | Q1 · L361 |
| environment `five_old_FAIL` (옛 FAIL 다섯 · 새 판 정상) | 소수 열쇠 규칙으로 TECH_TOOL 넷 + FAIL 다섯 · TECH_HOLD | 아홉 OK · PASS | Q1 · Q2 |
| environment `old_C_HOLD_no_TECH` (옛 판 모두 OK · 과학 HOLD + 같은 핀 다른 열쇠 두 번째 판) | 허가 거부 `["SUITE_NOT_TECH"]` 인데 평가는 `plan true` · PASS | 허가 거부 `["OLD_RUN_NOT_TECH"]` · `plan false` · 아홉 TECH_TOOL · TECH_HOLD (`--verify-out [0, true]`) | V23-P101 |
| environment `old_TECH_TOOL_same_pin` | 허가 `true` · PASS | 허가 `false` `["OLD_RUN_TECH_TOOL"]` · `plan false` · 아홉 TECH_TOOL · TECH_HOLD | V23-P101 · Q5 (e) |
| environment `valid` (정상 교체) | PASS | 같음 (줄 바이트 같음) | — |
| surface `TIMEOUT2\|` · `TIMEOUT\|9` · `T1IMEOUT` · `TIMEOUT OTHER` | `allowed true` · TECH_RESOURCE · `state "TIMEOUT"` | `allowed false` · TECH_TOOL · `state null` · `submitted 0` | V23-P106 |
| surface 정직한 `TIMEOUT\|` (sacct rc 0 · rc 1) · `clean` · `gates` | — | 줄 바이트 같음 (rc 0 = TECH_RESOURCE 허가 · rc 1 = 거부) | — |
| surface `wall_s` · `env` · `code_sha256` (아래에 `gates`) | `bundle 0` · `inside true` · `BUNDLED` · `verified true` | `bundle 2` · `inside false` · `STOP` · `verified false` | V23-P201 |
| reeval `env{}` (`env_key.python_version = {}`) | `error "TypeError"` · rc 1 · 판정 없음 | rc 0 · `3B0_R3_TECH_HOLD` | V23-P202 |
| reeval `reason{}` · `reasonbad reason!` · `labelTrue` | TECH_HOLD | 줄 바이트 같음 | — |
| edges (줄 대응) `4188` · `4208` | `{"actual": "FAIL", "mutant": "LAUNCH_OK"}` | 같음 — 고침은 시험: test_105 가 두 돌연변이를 잡음 (겨눈 변이 G01 · G02 · §6) | V23-P301 |

바뀐 줄 그대로 (`b1_evidence/codex_rerun/diff_v23_v24.txt` 에서):

```text
-old_FAIL_then_OK {"R3": ["FAIL", "OK"], "R3picked": 1, "allowed": true, "before": "3B0_R3_TECH_HOLD", "classes": ["OK", "OK", "FAIL", "OK", "OK", "OK", "OK", "OK", "OK"], "errors": [], "evaluate_only": [0, "3B0_R3_HOLD"], "gates": true, "plan": true, "verdict": "3B0_R3_HOLD", "verified": true, "verify_out": [0, true]}
+old_FAIL_then_OK {"R3": ["FAIL", "OK"], "R3picked": 2, "allowed": true, "before": "3B0_R3_TECH_HOLD", "classes": ["OK", "OK", "OK", "OK", "OK", "OK", "OK", "OK", "OK"], "errors": [], "evaluate_only": [0, "3B0_R3_PASS"], "gates": true, "plan": true, "verdict": "3B0_R3_PASS", "verified": true, "verify_out": [0, true]}
-old_FAIL_then_TECH_ARM {"R3": ["FAIL", "TECH_ARM"], "R3picked": 1, "allowed": true, "before": "3B0_R3_TECH_HOLD", "classes": ["OK", "OK", "FAIL", "OK", "OK", "OK", "OK", "OK", "OK"], "errors": [], "evaluate_only": [0, "3B0_R3_HOLD"], "gates": true, "plan": true, "verdict": "3B0_R3_HOLD", "verified": true, "verify_out": [0, true]}
+old_FAIL_then_TECH_ARM {"R3": ["FAIL", "TECH_ARM"], "R3picked": 2, "allowed": true, "before": "3B0_R3_TECH_HOLD", "classes": ["OK", "OK", "TECH_ARM", "OK", "OK", "OK", "OK", "OK", "OK"], "errors": [], "evaluate_only": [0, "3B0_R3_TECH_HOLD"], "gates": false, "plan": true, "verdict": "3B0_R3_TECH_HOLD", "verified": true, "verify_out": [0, true]}
-old_FAIL_then_TECH_RESOURCE {"R3": ["FAIL", "TECH_RESOURCE"], "R3picked": 1, "allowed": true, "before": "3B0_R3_TECH_HOLD", "classes": ["OK", "OK", "FAIL", "OK", "OK", "OK", "OK", "OK", "OK"], "errors": [], "evaluate_only": [0, "3B0_R3_HOLD"], "gates": true, "plan": true, "verdict": "3B0_R3_HOLD", "verified": true, "verify_out": [0, true]}
+old_FAIL_then_TECH_RESOURCE {"R3": ["FAIL", "TECH_RESOURCE"], "R3picked": 2, "allowed": true, "before": "3B0_R3_TECH_HOLD", "classes": ["OK", "OK", "TECH_RESOURCE", "OK", "OK", "OK", "OK", "OK", "OK"], "errors": [], "evaluate_only": [0, "3B0_R3_TECH_HOLD"], "gates": false, "plan": true, "verdict": "3B0_R3_TECH_HOLD", "verified": true, "verify_out": [0, true]}
-old_FAIL_then_TECH_TOOL {"R3": ["FAIL", "TECH_TOOL"], "R3picked": 1, "allowed": true, "before": "3B0_R3_TECH_HOLD", "classes": ["OK", "OK", "FAIL", "OK", "OK", "OK", "OK", "OK", "OK"], "errors": [], "evaluate_only": [0, "3B0_R3_HOLD"], "gates": true, "plan": true, "verdict": "3B0_R3_HOLD", "verified": true, "verify_out": [2, false]}
+old_FAIL_then_TECH_TOOL {"R3": ["FAIL", "TECH_TOOL"], "R3picked": 2, "allowed": true, "before": "3B0_R3_TECH_HOLD", "classes": ["OK", "OK", "TECH_TOOL", "OK", "OK", "OK", "OK", "OK", "OK"], "errors": [], "evaluate_only": [0, "3B0_R3_TECH_HOLD"], "gates": false, "plan": true, "verdict": "3B0_R3_TECH_HOLD", "verified": true, "verify_out": [2, false]}
-five_old_FAIL {"R3": ["FAIL", "OK"], "R3picked": 1, "allowed": true, "before": "3B0_R3_TECH_HOLD", "classes": ["TECH_TOOL", "FAIL", "FAIL", "FAIL", "FAIL", "FAIL", "TECH_TOOL", "TECH_TOOL", "TECH_TOOL"], "errors": [], "evaluate_only": [0, "3B0_R3_TECH_HOLD"], "gates": false, "plan": true, "verdict": "3B0_R3_TECH_HOLD", "verified": true, "verify_out": [0, true]}
+five_old_FAIL {"R3": ["FAIL", "OK"], "R3picked": 2, "allowed": true, "before": "3B0_R3_TECH_HOLD", "classes": ["OK", "OK", "OK", "OK", "OK", "OK", "OK", "OK", "OK"], "errors": [], "evaluate_only": [0, "3B0_R3_PASS"], "gates": true, "plan": true, "verdict": "3B0_R3_PASS", "verified": true, "verify_out": [0, true]}
-old_C_HOLD_no_TECH {"R3": ["OK", "OK"], "R3picked": 2, "allowed": false, "before": "3B0_R3_HOLD", "classes": ["OK", "OK", "OK", "OK", "OK", "OK", "OK", "OK", "OK"], "errors": ["SUITE_NOT_TECH"], "evaluate_only": [0, "3B0_R3_PASS"], "gates": true, "plan": true, "verdict": "3B0_R3_PASS", "verified": true, "verify_out": [0, true]}
+old_C_HOLD_no_TECH {"R3": ["OK", "OK"], "R3picked": 2, "allowed": false, "before": "3B0_R3_HOLD", "classes": ["TECH_TOOL", "TECH_TOOL", "TECH_TOOL", "TECH_TOOL", "TECH_TOOL", "TECH_TOOL", "TECH_TOOL", "TECH_TOOL", "TECH_TOOL"], "errors": ["OLD_RUN_NOT_TECH"], "evaluate_only": [0, "3B0_R3_TECH_HOLD"], "gates": false, "plan": false, "verdict": "3B0_R3_TECH_HOLD", "verified": true, "verify_out": [0, true]}
-old_TECH_TOOL_same_pin {"R3": ["TECH_TOOL", "OK"], "R3picked": 2, "allowed": true, "before": "3B0_R3_TECH_HOLD", "classes": ["OK", "OK", "OK", "OK", "OK", "OK", "OK", "OK", "OK"], "errors": [], "evaluate_only": [0, "3B0_R3_PASS"], "gates": true, "plan": true, "verdict": "3B0_R3_PASS", "verified": true, "verify_out": [2, false]}
+old_TECH_TOOL_same_pin {"R3": ["TECH_TOOL", "OK"], "R3picked": 2, "allowed": false, "before": "3B0_R3_TECH_HOLD", "classes": ["TECH_TOOL", "TECH_TOOL", "TECH_TOOL", "TECH_TOOL", "TECH_TOOL", "TECH_TOOL", "TECH_TOOL", "TECH_TOOL", "TECH_TOOL"], "errors": ["OLD_RUN_TECH_TOOL"], "evaluate_only": [0, "3B0_R3_TECH_HOLD"], "gates": false, "plan": false, "verdict": "3B0_R3_TECH_HOLD", "verified": true, "verify_out": [2, false]}
-TIMEOUT2| {"allowed": true, "cls": "TECH_RESOURCE", "sacct_rc": 0, "state": "TIMEOUT", "status": 0, "submitted": 0}
-TIMEOUT|9 {"allowed": true, "cls": "TECH_RESOURCE", "sacct_rc": 0, "state": "TIMEOUT", "status": 0, "submitted": 0}
-T1IMEOUT {"allowed": true, "cls": "TECH_RESOURCE", "sacct_rc": 0, "state": "TIMEOUT", "status": 0, "submitted": 0}
-TIMEOUT OTHER {"allowed": true, "cls": "TECH_RESOURCE", "sacct_rc": 0, "state": "TIMEOUT", "status": 0, "submitted": 0}
+TIMEOUT2| {"allowed": false, "cls": "TECH_TOOL", "sacct_rc": 0, "state": null, "status": 0, "submitted": 0}
+TIMEOUT|9 {"allowed": false, "cls": "TECH_TOOL", "sacct_rc": 0, "state": null, "status": 0, "submitted": 0}
+T1IMEOUT {"allowed": false, "cls": "TECH_TOOL", "sacct_rc": 0, "state": null, "status": 0, "submitted": 0}
+TIMEOUT OTHER {"allowed": false, "cls": "TECH_TOOL", "sacct_rc": 0, "state": null, "status": 0, "submitted": 0}
-wall_s {"bundle": 0, "inside": true, "msg": "BUNDLED", "verdict": "3B0_R3_TECH_HOLD", "verified": true}
-env {"bundle": 0, "inside": true, "msg": "BUNDLED", "verdict": "3B0_R3_TECH_HOLD", "verified": true}
-code_sha256 {"bundle": 0, "inside": true, "msg": "BUNDLED", "verdict": "3B0_R3_TECH_HOLD", "verified": true}
+wall_s {"bundle": 2, "inside": false, "msg": "STOP", "verdict": "3B0_R3_TECH_HOLD", "verified": false}
+env {"bundle": 2, "inside": false, "msg": "STOP", "verdict": "3B0_R3_TECH_HOLD", "verified": false}
+code_sha256 {"bundle": 2, "inside": false, "msg": "STOP", "verdict": "3B0_R3_TECH_HOLD", "verified": false}
-env{} {"after": {"error": "TypeError", "gates": false, "rc": 1, "verdict": null}, "before": {"error": "", "gates": true, "rc": 0, "verdict": "3B0_R3_PASS"}}
+env{} {"after": {"error": "", "gates": false, "rc": 0, "verdict": "3B0_R3_TECH_HOLD"}, "before": {"error": "", "gates": true, "rc": 0, "verdict": "3B0_R3_PASS"}}
```

- **`old_FAIL_then_TECH_TOOL` · `old_TECH_TOOL_same_pin` 의 `verify_out [2, false]` 는 두 판에서 같다** — 원인 = 영수증 이름표 검사 (`physics_result` 를 참으로 위조한 영수증 · `S3B0R3_C36_MU50_DT36H_S404:attempt_2:LABEL:physics_result` / `attempt_1`) · v2.4 와 무관 (`b1_evidence/codex_rerun/verify_out_cause.txt` · `b1_evidence/codex_rerun/adapted/why_verify3.py`).
- **탐침 둘 (리포 밖에서 만든 반례 · `b1_evidence/probes/`)**: ① 승인 교체 (옛 R1 TECH_ARM · 옛 R3 FAIL) — 새 R3 OK 면 판정 PASS · 팔마다 마지막 시도 2 · 이력 `old_run` 부류 = R1 TECH_ARM · R3 FAIL · 나머지 OK · 새 R3 TECH_ARM 이면 TECH_HOLD · 요약 칸에 `gates` · `details` · `replay` · `hypothetical_table` 없음 (`history_section.txt`) · ② 시도 2 아홉에 손으로 고친 사유 (`'bad reason!'` · `'P_dwell 0.123 x 45'`) — ac09aaa02 사본 = 이력 `reason` 에 `"bad reason!"` · `"P_dwell # x 45"` 가 실림 · fbc310f89 사본 = `null` (둘 다 `eligible false` · 오류 `REASON_MISSING:R1` … `R9` · TECH_HOLD) (`reason_echo.txt`).

## 4. 바꾼 옛 시험 기대 (비준 결정별) · 시험 도우미 · 내 고침

### 4-1 바꾼 기대 (그 밖의 옛 기대는 하나도 바꾸지 않음)

| 시험 · 하위 (v2.4 이름) | v2.3 기대 | v2.4 기대 | 바꾼 결정 | 커밋 |
|---|---|---|---|---|
| test_69 `v2.4 (Q1 · R3V23-P101): an old run without TECH (all OK but a first-run FAIL) is no eligible change` (옛 이름 `a first-run FAIL stands over the environment change (never overwritten)`) | R3 FAIL · HOLD | R3 TECH_TOOL · TECH_HOLD · 아홉 팔 모두 TECH_TOOL | Q1 + A 자격 (옛 판 = OK 여덟 + R3 FAIL = TECH 없음) | `b029f4fd7` |
| test_70 `v2.4 (Q2 · R3V23-P102): a lone FAIL in another software environment = TECH-tool` (옛 이름 `a lone FAIL in another software environment stands`) | R3 FAIL · HOLD | R3 TECH_TOOL · TECH_HOLD · 요약 팔 사유에 `SOFTWARE_KEY_DIFFERS_FROM_SUITE` | Q2 (A 커밋 중 드러남 · 적색 기록 밖) | `6a0e89dad` |
| test_75 E5 `E5 (v2.4 Q2): a FAIL in the other environment without an eligible change = TECH-tool` (옛 이름 `E5 control: a FAIL in the other environment stands (never turned into TECH)`) | R1 FAIL · HOLD | R1 TECH_TOOL · TECH_HOLD | Q2 | `b029f4fd7` |
| test_75 E5 `E5 (v2.4 Q2): RERUN_ENV_DIFFERS, no environment note` (옛 이름 `E5: the standing FAIL carries the environment note`) | `rerun_env_note = RERUN_ENV_DIFFERS_FAIL_STANDS` | 사유에 `RERUN_ENV_DIFFERS` · `env_note` · `rerun_env_note` · `env_change_note` 모두 None | Q2 | `b029f4fd7` |
| test_86 `v2.4 Q2: R7 TECH-arm, then a FAIL in another software key = TECH-tool, no notes` (옛 이름 `recheck (c): R7 TECH-arm, then a FAIL in another software key = HOLD, notes in the summary`) | HOLD · R7 FAIL · `env_notes` = [`RERUN_ENV_DIFFERS_FAIL_STANDS`, `SOFTWARE_KEY_DIFFERS_FROM_SUITE_FAIL_STANDS`] | TECH_HOLD · R7 TECH_TOOL (`RERUN_ENV_DIFFERS`) · `env_notes` 없음 | Q2 (Codex Q6 "V23-P102로 대체 시험 필요" → test_95 · 96 · 98) | `b029f4fd7` |
| test_86 `v2.4 Q2: the same with R1 ended by the wall limit = TECH summary, no notes` (옛 이름 `the same with R1 ended by the wall limit = TECH summary, the notes kept`) | TECH · 같은 메모 둘 | TECH · R7 TECH_TOOL · 메모 없음 | Q2 | `b029f4fd7` |
| test_86 `v2.4 Q1: a first-run FAIL beside an old run without TECH: no eligible change, TECH-tool` (옛 이름 `a first-run FAIL standing over a valid nine-arm environment change: its note in the summary`) | R3 FAIL · HOLD · `env_notes` = [`FIRST_RUN_FAIL_STANDS`, `SOFTWARE_KEY_DIFFERS_FROM_SUITE_FAIL_STANDS`] | R3 TECH_TOOL (첫 사유 `ENV_CHANGE_NOT_ELIGIBLE_OLD_RUN_NOT_TECH`) · TECH_HOLD · 메모 없음 | Q1 + A 자격 (옛 판 = OK 여덟 + R3 FAIL · TECH 없음) | `b029f4fd7` |
| test_44 · `_FakeSlurm` 기본 sacct 응답 | `COMPLETED 0:0` · `OUT_OF_MEMORY 0:125` (첫 낱말로 읽힘) | `COMPLETED` · `OUT_OF_MEMORY` (한 칸 `-P` 응답) + 하위 `st1b`: `COMPLETED 0:0` = `state=ACCOUNTING_UNKNOWN_STATE` · 회계 파일 없음 · 기대 상태는 그대로 | D 입력 꼴 (두 낱말 응답 = Codex `TIMEOUT OTHER` 와 같은 미확인 상태) | `37db5ed10` |

- test_75 · test_86 설명글에 v2.4 읽기를 덧붙임 · 함수 이름은 이력을 잇기 위해 그대로 (`test_86_fail_stands_notes_reach_the_summary` 의 대조 `nine clean arms = PASS, no env_notes` 그대로).

### 4-2 H 의 호스트 독립 (기대 무변경)

- `@_with_complete_env` (L356): test_11 · 17 · 23 · 58 · 65 — 이 호스트의 환경 기록에 빠진 열쇠 칸 (BLAS 코어 · CPU 모델 · BLAS 이름 / 판) 만 합성 값으로 채워 같은 프로세스에서 돌림 (열쇠가 완전한 호스트에서는 기록 그대로).
- 실행기 시험 (`TestR3Runner._env` · `_renv`) 과 test_42 의 `--check` 자식 = `_key_py()` (L2447) — 이 해석기의 `-I` 자식이 BLAS 코어를 기록하면 이 해석기 · 아니면 pip 없는 일회용 venv 의 자기 site-packages 에 대역 threadpoolctl (`_fixture_py("core")` · `_TPC_STUBS`) · 일회용 폴더는 `tearDownModule` 이 지움.  이 컨테이너 (threadpoolctl 있음) 에서는 `_key_py()` = 지금 해석기.

### 4-3 시험 먼저 뒤 내 고침 (도구 커밋에서 · 이유)

- test_97 (`6a0e89dad`): 자격 없음의 `ENV_CHANGE_NOT_ELIGIBLE_` 사유를 '맨 앞' 이 아니라 '어느 자리' 로 — 소수 열쇠이기도 한 팔은 묶음 열쇠 규칙이 마지막에 돌아 `SOFTWARE_KEY_DIFFERS_FROM_SUITE` 를 앞에 붙인다 (v2.3 과 같은 차례).
- test_99 (`6a0e89dad`): 대역 코어 · 작은 단계표를 작업자 안에서만 — 일 전 허가는 실제 단계표로 옛 판을 읽는다 (실행기가 그러듯).
- ac09aaa02: 겨눈 변이 1 회차의 생존 셋을 잡는 입력 (§6).
- 19250be2e → fbc310f89 (12-20 · 재개 뒤 스스로 찾음): v2.4 의 이력 절이 시도 2 의 손으로 고친 사유를 TECH 요약에 그대로 싣고 있었다 (v2.3 TECH 요약에는 `environment_change` 자체가 없었으므로 v2.4 에서 새로 생긴 노출) — 시험 먼저: ac09aaa02 도구에서 `FAILED (failures=1)` · 1 개 5.556 s · `AssertionError: (False, 'P_dwell # x 45') != (False, None)` → 가드 뒤 TestR3V24EnvChange 5 개 OK (11.591 s).

### 4-4 시험 먼저 적색 (요약 · 전문 = `tests_first_red_b1_20261218.md`)

- `b029f4fd7` 시험 파일 + v2.3 도구: 106 개 (옛 95 + 새 11) · 건너뜀 1 · 실패 함수 12 (새 9 + 바꾼 옛 3: test_69 · 75 · 86) · 하위 실패 109 · 하위 오류 23 · 127.0 s.  새 시험 중 v2.3 에서 이미 통과 = test_99 (두 판 원시 기록) · test_105 (G 경계 · 코드는 맞고 시험이 없었다).
- `19250be2e` (test_95 마지막 하위) + ac09aaa02 도구: 실패 1 (위 4-3).

## 5. 확인 (이 컨테이너 12-20 · Python 3.13.18 · NumPy 2.5.3 · threadpoolctl 3.8.0 · 수치 스레드 1 · `python3 -B` · 한 번에 하나)

### 5-1 가벼운 묶음 (`S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3`)

| 판 | 방식 | 결과 | 시간 |
|---|---|---|---|
| v2.4-b1 (`fbc310f89` · 작업 트리) | 보통 | 106 개 OK (건너뜀 1 = test_39) | 100.653 s (벽시계 101.0) |
| v2.4-b1 | threadpoolctl 가림 ① `PYTHONPATH` 대역 (`threadpoolctl.py` = `raise ImportError("hidden for test")` · 자식이 물려받음) | 106 개 OK (건너뜀 1) | 101.929 s (102.2) |
| v2.4-b1 | threadpoolctl 가림 ② 시스템 site-packages 없는 venv (threadpoolctl 없음) | 106 개 OK (건너뜀 1) | 98.638 s (98.9) |
| v2.3 (`git archive 7aa3fb519`) | 보통 | 95 개 OK (건너뜀 1) | 73.001 s (73.2) |
| v2.3 | 가림 ① | **실패 5** (test_11 · 17 · 23 · 58 · 65 = Codex 첫 실행과 같은 다섯) · 건너뜀 1 | 76.686 s (76.9) |

- 대역이 실제로 가리는지: `PYTHONPATH=<대역> python3 -c "import threadpoolctl"` → `ImportError: hidden for test` · venv → `ModuleNotFoundError`.  test_104 는 같은 가림을 같은 프로세스 · `PYTHONPATH` 자식 · 가린 해석기의 `-I` 자식 (실행기 check) 세 자리에서 단언한다.
- 모든 기록 (v2.3 · v2.4) 의 표준 출력에 기존 시험이 찍는 검증 JSON 둘이 있다 — 두 판에서 sha256 같음 (실패 아님).
- 12-18 (다시 시작 전 · 다른 기계) 의 같은 묶음 = `b1_evidence/checks/light_suites.txt` 아래쪽.

### 5-2 `--plan` · `--check` (사본 루트 · `b1_evidence/checks/plan_check.txt`)

- `--plan`: v2.3 = v2.4-b1 · rc 0 · **3,067 B · sha256 `de21184edebca0b532ed352890885cc3b4633bc778eb0e48726315c6ea64899a`** (바이트 같음).
- `--check` 완전한 열쇠: v2.3 = v2.4-b1 · rc 0 · 3,437 B · `54ef8bb34eb92d02a271d5a98a61fe0e730c846b3d0ef721278e67f814b6b342` · `CHECK_R3_OK` (= README L390 · L494 (§14) · L525 · L618 (§15) 가 v2.1 · v2.2 · v2.3 출력으로 적은 3,437 B `54ef8bb3…` 와 같은 sha256 — 이 기계).
- `--check` threadpoolctl 가림 (대역 = venv 바이트 같음): v2.3 rc 0 · 3,432 B · `1e81862393c644091443a275b3030664cc4de6c9cda361edf97b1e5f2c473068` · `CHECK_R3_OK` (`env_key_complete false`) → **v2.4-b1 rc 2 · 3,480 B · `4c4f51ac1e61a835001366c20c950cb087f51cee5f7a8af6cbb37753c75a17e5` · `CHECK_R3_STOP_ENV_KEY` · `errors = ["ENV_KEY_INCOMPLETE:blas_core"]`** — 두 판 차이 = `"status"` 줄과 `"errors"` 뿐 (H 만).
- 12-18 의 다른 기계 (CPU 모델 다름): 완전 열쇠 v2.3 = v2.4-b1 = 3,437 B `38cfd8b6…` · 가림 v2.3 3,432 B `06c957a7…` · v2.4-b1 3,480 B `b05dc4ef…` (같은 두 줄 차이).  fbc310f89 사본의 출력은 같은 날 ac09aaa02 사본의 출력과 바이트 같다.

### 5-3 동결 17 · 등록 · 생성기

- 동결 · 의존 16 + 등록 초안 = **17/17 git blob 같음** (`7aa3fb519` = HEAD `fbc310f89` = 작업 파일 · `b1_evidence/checks/frozen17.txt`) · 등록 초안 sha256 `e75a0ef7…` · 생성기 sha256 `0899f7bc…` 무변경 · `--check` = `CHECK_OK … pins=20`.

### 5-4 함수 · 모듈 대조 (AST · `b1_evidence/checks/fn_compare.txt` · 스크립트 `b1_evidence/checks/fn_compare2.py`)

- **본문 바이트 같음** (v2.3 ↔ v2.4-b1): `rerun_allowed` · `replay_compare` · `make_summary` · `read_probe` · `classify_attempt` · `record_receipt_problems` · `resolve_arm` · `plan_env_change_rerun` · `run_attempt_problems`.
- 바뀐 함수 10: `_resolve_env_change` · `_resolve_pin_block` · `_tech_summary` · `cmd_check` · `env_change_allowed_now` · `env_change_plan` · `evaluate_r3` · `resolve_suite` · `software_key` · `verify_summary` · 뺀 함수 1: `_env_notes` · 더한 함수 6: `_env_change_history` · `_err_code` · `env_change_eligibility` · `env_key_fields_wellformed` · `env_key_problems` · `summary_run_field_problems`.
- 모듈 대입 140 → 141 (바뀐 식 0 · 뺌 `_ENV_NOTE_KEYS` · 더함 `ENV_CHANGE_TOOL_GUIDE` · `ENV_RECORD_FIELDS`) · 최상위 함수 + 클래스 165 → 170.

### 5-5 작업 트리

- `__pycache__` 없음 (실행기 시험의 `-I` 자식은 `PYTHONDONTWRITEBYTECODE` 를 무시해 `scripts/` · `docs/reviews/suyoung_next_registrations_20261125/driver/` 에 만든다 → 돌릴 때마다 지움) · push 없음.

## 6. 겨눈 변이 (작은 하네스 · 리포 밖 사본 · 9 회차 전체는 나중)

하네스 = `b1_evidence/mutants/mut_b1.py` (리포의 `docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py` 의 사본 복사 · 블록 생성 · 시험 실행 도우미를 씀 · 바꿀 글은 파일에 정확히 한 번 있어야 함 · 변이마다 생성기로 핀을 다시 쓰고 겨눈 시험만 돌림 · 끝나면 바이트 그대로 되돌림).

| 회차 | 대상 | 결과 |
|---|---|---|
| 1 (12-18) | baf3914f5 의 시험 · 변이 34 | **31/34** 잡힘 · 생존 셋: **A11** (사전 허가가 시도 한도 거부를 무시) — 같은 입력을 구조 검사 (`NOT_ONLY_FIRST_RUN`) 가 거부해 결과가 같았고, 시험이 한도의 이름을 보지 않았다 · **A13** (`UNEXPECTED_ARM_FOLDER` 뺌) — 아홉 팔 밖 폴더 입력이 없었다 · **D05** (squeue 여러 줄 받음) — 여러 줄 입력이 없었다 |
| 2 · 3 (12-18) | 시험 고침 중 | 2 회차 A13 · D05 잡힘 · A11 남음 → 3 회차 (한도 코드 이름 단언 `AN_ARM_ALREADY_RAN_TWICE_IN_THIS_PIN` · `AN_ARM_HAS_NO_FIRST_ATTEMPT`) A11 · A13 잡힘 → `ac09aaa02` 로 커밋 (test_97 아홉 팔 밖 폴더 하위 시험 · test_101 `RUNNING\nRUNNING` · `RUNNING\nPENDING`) |
| 마지막 (12-18 09:43 · 12-20 다시 시작 뒤 · ac09aaa02) | 변이 34 | **34/34** (두 번 돌림 · (id · 잡힘 · rc · maker_rc) 모두 같음 · 시간 칸만 다름) |
| **마지막 (12-20 · HEAD `fbc310f89`)** | 변이 35 (+ A17) | **35/35** · 기준 = 겨눈 시험 13 개 OK (24.4 s) · ac09aaa02 회차와 (id · 잡힘 · rc · 첫 실패 하위 시험 이름) 34 개 같음 |

변이 목록 (잡은 시험): A01 사후가 자격 함수를 건너뜀 · A02 옛 FAIL 고름 되살림 (v2.3) · A03 소수 열쇠 FAIL 서 있음 (v2.3 · +test_70) · A04 핀 블록 다른 열쇠 FAIL 서 있음 (v2.3 · +test_75 · 86) · A05 `OLD_RUN_NOT_TECH` 뺌 · A06 `OLD_RUN_TECH_TOOL` 뺌 · A07 시도 구조 (1 / 1 · 2) 안 봄 · A08 옛 판 다른 핀 받음 · A09 열쇠 안 바뀜 받음 · A10 사유 둘 받음 · A11 사전 시도 한도 거부 무시 · A12 자격 없음인데 TECH-도구 아님 · A13 아홉 팔 밖 폴더 안 봄 · A14 첫 판 사유 받음 · A15 시도 2 핀 여럿 받음 · A16 TECH 요약 이력 절 뺌 · **A17 이력에 사유를 꼴 상관없이 실음 (ac09aaa02 동작)** — A01–A17 = test_95 – 98 · D01 sacct `tr -cd` (v2.3) · D02 squeue `tr -cd` (v2.3) · D03 `exact_state` 가 대문자 뒤를 버림 · D04 `CANCELLED by <숫자 아님>` 받음 · D05 squeue 여러 줄 받음 — test_100 · 101 · F01 검증이 실행 칸 꼴을 안 봄 · F02 `env` 다른 칸 받음 · F03 `code_sha256` 다른 칸 받음 · F04 `wall_s` 아무 수 · F05 `resolve_suite` 가 꼴 틀린 칸 표시 안 함 · F06 `software_key` 칸 꼴 안 봄 (해시 안 되는 값이 집합에) — test_102 · 103 · H01 `--check` 가 열쇠 무시 (v2.3) · H02 '미기록' 받음 · H03 다른 형 받음 · H04 실행기 거부 줄에 칸 이름 없음 · H05 중지 상태 없음 (일반 FAIL) — test_104 · G01 Codex L4188 (`is not int` → `not in (float,int)`) · G02 Codex L4208 (`float(…)` → `abs(float(…))`) — test_105.  결과 = `mutants/results_*.jsonl` (회차마다).

## 7. README 에서 '대체됨' 표지를 붙일 문장 (문서 단계 몫 · 줄 = 지금 README)

| 줄 | 절 | 대체할 부분 | 대체 근거 |
|---|---|---|---|
| L178 | §12-1 `R3T-P107` 행 | "한 팔만 다르면 그 팔 TECH-도구 · 단 FAIL 은 서 있음" 의 '단 FAIL 은 서 있음' · 아홉 팔 교체의 "첫 판 FAIL 은 서 있음" (같은 행의 새 핀 "옛 FAIL 은 서 있음" 은 **그대로**) · '(Q5 최소)' 조건에 v2.4 가 더한 것 = 옛 판만의 TECH · TECH-도구 없음 · 시도 한도 · 첫 판 사유 없음 · 아홉 팔 밖 폴더 없음 (이 기록 §2) | Q2 · Q1 · V23-P101 |
| L215 | §12-2 행 | "다른 소프트웨어 환경의 단독 FAIL · 첫 판 FAIL 뒤 환경 교체 → FAIL 유지" | Q2 · Q1 |
| L246 | §12-8 1 | 끝의 "발사 전 `--check` 의 `env_key_complete` 로 본다" → v2.4 = 중지 상태 `CHECK_R3_STOP_ENV_KEY` (시도마다 완전성을 요구하지 않는 본문은 그대로) | Q4 (H) |
| L248 | §12-8 3 | 전부 ("환경 교체에서 첫 판 FAIL · 다른 소프트웨어 환경의 단독 FAIL 은 서 있다 … 보수 읽기") — 승인 = 실행기 확인 인자 문장은 그대로 | Q1 · Q2 |
| L277 | §13-1 `R3PA-P202` 행 | "그 판이 FAIL 이면 FAIL 은 서 있고 … `RERUN_ENV_DIFFERS_FAIL_STANDS`" · "FAIL 이 서 있는 것 = §12-8 3 과 같은 보수 읽기" | Q2 |
| L305 | §13-2 E5 행 | FAIL 서 있음 + `…_FAIL_STANDS` 표지 | Q2 |
| L339 | §13-5 Y22–Y26 | "FAIL 서 있음 · 표지" (변이 이력 · 역사 표지) | Q2 |
| L352 | §13-6 6 | 마지막 문장 "다른 환경에서 난 FAIL 이 서 있다는 표지는 …" · "길이 없다" 앞에 v2.4 의 `OLD_RUN_TECH_TOOL` + `ENV_CHANGE_TOOL_GUIDE` 를 덧붙임 ("TECH-자원 다시 돌리기에도 걸린다" 는 그대로) | Q2 · Codex Q5 (e) |
| L405 | §14-1 N6 행 | `env_notes` (요약 표지) 전부 | Q1 · Q2 |
| L414 | §14-1 구현 결정 7 | `env_notes` 에 관한 부분 (`pin_note` 는 그대로 남음) | Q1 · Q2 |
| L434 | §14-2 (c) 행 | `env_notes = [RERUN_ENV_DIFFERS_FAIL_STANDS, SOFTWARE_KEY_DIFFERS_FROM_SUITE_FAIL_STANDS]` · HOLD | Q2 |
| L446 | §14-3 test_86 메모 | 기대 세 개 (`FIRST_RUN_FAIL_STANDS` · `…_FAIL_STANDS`) → §4-1 의 v2.4 기대 | Q1 · Q2 · Codex Q6 |
| L467 | §14-4 Z43–Z46 | 첫 판 FAIL 표지 (변이 이력 · 역사 표지) | Q1 |
| L478 | §14-5 5 | 둘째 문장 "`env_notes` 에 있음 (N6)" | Q1 · Q2 |
| L479 | §14-5 6 (자) | "`pin_note` 는 `env_notes` 밖" (env_notes 없어짐) | Q1 · Q2 |
| L482 | §14-5 7 (c) | 전부 (FAIL 이 섬) → Q2 = TECH-도구 (OK · FAIL 모두) | Q2 · Codex Q5 (c) |
| L483 | §14-5 7 (e) | "등록에 길 없음 = 1저자 몫" → v2.4 = 현 핀 TECH-도구 `OLD_RUN_TECH_TOOL` + `ENV_CHANGE_TOOL_GUIDE` (새 핀 먼저) · 옛 핀 `FIRST_RUN_PIN_NOT_CURRENT` + `RERUN_ENV_GUIDE` | Codex Q5 (e) |
| L481 | §14-5 7 (a) | **바꾸지 않음** — Codex Q5 (a) 가 확인 (네 칸 = 다시 돌리기 허가 최소 · 여섯 칸 = 결정론 FAIL) | — |
| L607 | §15-5 6 | (c) "FAIL 이 섬 (요약 `env_notes` 표지)" · (e) 부분 → 위와 같이 · (a) 그대로 | Q2 · Codex Q5 (c) · (e) |

- 판마다의 `CHECK_R3_OK` 기록 (L231 · L363 · L494 · L618) 은 역사 그대로 (그 판의 출력).
- §7 시험 수 머리 (v2.3: 95 개) 에 v2.4-b1 = 106 개 (옛 95 + 새 11) 를 더할 자리.

## 8. 범위 밖처럼 보이는 두 덩어리 (맡긴 쪽 질문)

git diff 의 덩어리 머리 (`@@ … @@ def …`) 는 **그 덩어리 앞에 있는 가장 가까운 `def`** 를 적는다 — 덩어리 안의 함수가 아니다.

| 덩어리 (`git diff 7aa3fb519 fbc310f89`) | 머리에 적힌 함수 | 실제로 바뀐 것 | 필요한가 |
|---|---|---|---|
| `@@ -3321,35 +3441,16 @@ def rerun_allowed` ("약 20 줄 줄어듦") | `rerun_allowed` (덩어리 바로 앞에서 끝남 · v2.3 L3279–L3319) | **`env_change_allowed_now`** 의 본문 — v2.3 L3322–L3353 (32 줄 · 자기 검사) → v2.4 L3442–L3454 (13 줄) = `env_change_eligibility(…, recorded=False)` 부름 하나 (설명글 다시 씀) | **필요 · 그대로 둔다** — A 의 "자격 함수 하나를 사전 · 사후가 같이 부른다" 그 자체 (Codex "사전과 사후에 같은 함수로") |
| `@@ -3722,18 +3823,31 @@ def replay_compare` | `replay_compare` (덩어리 바로 앞에서 끝남 · v2.3 L3692–L3718) | v2.2 N6 의 `_ENV_NOTE_KEYS` · `_env_notes` (v2.3 L3728 · L3731–L3733) 를 빼고 **`_env_change_history`** (v2.4 L3830–L3847) 를 더함 · `_tech_summary` 머리에 `history` 인자 | **필요 · 그대로 둔다** — `env_notes` 를 만들던 세 자리 (v2.3 L3046 `rerun_env_note` · L3201 `env_change_note` · L3263 `env_note`) 가 Q1 · Q2 로 모두 사라져 남은 읽기 함수는 죽은 코드 · 이력 절은 L363 "판정 뒤 두 판 모두 보고" 와 맡긴 일의 "옛 판 부류를 판정이 읽지 않는 이력 절에" 를 실현 |

- **`rerun_allowed` · `replay_compare` 자체는 바뀌지 않았다** — AST 본문 sha256 이 두 판에서 같음 (`98fa3a793bf1` · `6abbb4e648f0` · §5-4).
- 그 결과 요약 꼴이 바뀐다: `environment_change` `{valid, reason}` (판정 요약만) → `{eligible, reason, errors | old_run}` (판정 · TECH 두 요약) · 팔 표의 `env_notes` 없어짐.

## 9. 알려진 한계 · [미확인]

1. **실제 Slurm 응답 꼴 [미확인]** — 이 컨테이너에서 `sacct -n -X -P -o State` · `squeue -h -o %T` 를 돌릴 수 없다.  `-P` 는 끝 `|` 를 붙이지 않을 것 [추정] (`-p` 면 붙음) → 둘 다 받음.  두 낱말 응답 (예 v2.3 가짜의 `COMPLETED 0:0`) 은 이제 미확인 상태 = TECH-도구 · 허가 없음 (닫힌 쪽).  발사 전 점검에서 실제 응답 한 줄을 볼 것.
2. **계산 서버의 threadpoolctl [미확인]** — 없으면 v2.4 `--check` 는 `CHECK_R3_STOP_ENV_KEY` (`ENV_KEY_INCOMPLETE:blas_core`) 로 멈추고 실행기 check 가 거부한다.  깔지 말지는 발사 전 점검에서 정한다 (이 묶음의 일 아님).
3. **무거운 test_39 · 동결 r2 회귀 = 돌리지 않음 [미확인]** — 투영 · 보고 · 워커 코드를 건드리지 않았다 (`classify_attempt` · `record_receipt_problems` · `read_probe` · `replay_compare` · `make_summary` 본문 같음 · §5-4).
4. 승인 (1저자) 과 "같은 환경으로 다시 돌릴 수 없음" 은 코드가 못 본다 — 실행기 확인 인자 · 사유 글이 기록.
5. 이력 절의 `reason` 은 `_norm_reason` 꼴 (소수 꼴 → `#`) — 등록 꼴 사유도 예: `numpy2.5.3` → `numpy#.3` · `python3.12_to_3.13` → `python#_to_#` [코드 읽기 · 손 계산 확인].  원문은 각 시도의 실행 기록에 그대로 · 검증은 같은 꼴끼리라 통과.  v2.3 의 판정 요약 (PASS · HOLD) 은 원문을 실었다 — 보고 칸뿐 (판정 무관) · 바꿀지는 문서 단계 · 1저자.
6. BLAS 코어 · CPU 모델의 기록 형 검사는 묶음 2 `R3V23-P104` 몫 (F-P202 는 소프트웨어 네 칸만) · `env` 의 자유 글 칸 (`machine` · `system` 등) 은 형만 본다 (내용은 안 봄).
7. 실행기의 작업 번호 읽기 (`tr -cd '0-9'` · L739 · L749) 는 실행기 자신이 제출 때 `clean_job_id` 로 검사해 쓴 파일을 다시 읽는 것 — D 범위 밖 (그대로).  그 밖 `tr -cd`: L563 시도 숫자 (`is_safe_uint` 로 다시 검사) · L619 사유 (날 값과 비교 · 다르면 STOP) · L683 squeue 오류 글 (표시) · L770 탐침 상태 (표시 전용 · §1 D).
8. `--check` 출력은 기계마다 다르다 (CPU 모델 · BLAS 코어) — 판 사이 비교는 같은 기계에서만 (§5-2).
9. 자격 판정의 옛 판 평가는 옛 판의 부류 · 사유 코드를 읽는다 (값은 TECH 판정이라 나오지 않음) — "첫 판은 열지 않은 채" (L363) 를 '값을 열지 않음' 으로 읽음 [추론] · v2.3 의 `SUITE_NOT_TECH` 도 같은 평가를 했다.

## 10. 증거 파일 (`b1_evidence/` · 작은 글 파일만 · 절대 경로 없음)

- `b1_evidence/codex_rerun/v23/*.out` · `b1_evidence/codex_rerun/v24/*.out` (+ `v24/edges.err` 의 리포 밖 경로 = `<scratch>` · `v24/history_worktree.out`) · `b1_evidence/codex_rerun/diff_v23_v24.txt` (실행 요약 · Codex `.out` 대조 · 같음 / 다름 목록 · 줄 차이) · `b1_evidence/codex_rerun/line_map.txt` · `b1_evidence/codex_rerun/verify_out_cause.txt` · `b1_evidence/codex_rerun/adapted/` (`linemap.py` · `edges_adapted.py` · `cuts_adapted.py` · `why_verify3.py`).
- `probes/` (`history_section.txt` · `reason_echo.txt` · 스크립트 둘).
- `b1_evidence/checks/` (`light_suites.txt` · `plan_check.txt` · `frozen17.txt` · `fn_compare.txt` · `fn_compare2.py`).
- `mutants/` (`mut_b1.py` · `results_round1_20261218.jsonl` · `results_round2_20261218.jsonl` · `results_round3_20261218.jsonl` · `results_final_66264f8f8_20261220.jsonl` · `results_final_b476c3d71_20261220.jsonl`).

## 11. 지문 (v2.3 `7aa3fb519` → v2.4-b1 `fbc310f89`)

| 파일 | v2.3 sha256 | v2.4-b1 sha256 | 크기 |
|---|---|---|---|
| 도구 `scripts/coating_mpm_stage3b0_r3.py` | `376d6dc41c1770914a0709ea052033e43dd47ab347fd55fd91f0c019f3c726a3` | `f35ab0298a35e69ce859e3174fd0ac2d7c3a30fe87b69e85423404c5fc0a67cc` | 4,651 → 4,822 줄 |
| 시험 `scripts/test_coating_mpm_stage3b0_r3.py` | `87742af0965843c3e5732260cc4de3abfd7164e27d6f46026b888942728e4423` | `25187311db208cdeaf83bc9821b856e78fdba0f1e305243c32591650b95f132d` | 5,112 → 6,110 줄 |
| 실행기 `r3_run.sh` | `aba6c31d573b1024ab0284649511c75b65154cf912edeca1233b30ae71c8f179` (md5 digest `e44ec1fefeee7e0d5472b6cbc3f0733a`) | `8049cefda1256a8b9029a0de9109c84073c5eed1266a45ef558768b0e3096ea0` (md5 digest `5686cdb658aa88394cfa6f786d493ee2`) | 777 → 815 줄 |
| 블록 `r3_block.txt` | `cd3b9881d2ab7fb7095af750010ef7b8988c53b75cdeb5dad577fe5edec60f73` | `6e01f5808bf81565484c0350c31ff27a2f16f01c352914aeb41cc093afe5e72a` | 30,920 → 32,846 B |
| 생성기 `scripts/make_coating_stage3b0_r3_block.py` | `0899f7bcb2d55c10ec965d4200e44d9a90f2998ba8950499bfc16031ebb955fe` | 같음 | — |
| 등록 초안 | `e75a0ef7306ec8a6aaafc5c7b96d23af5feb494959925a87ef2a9bfadeba0039` | 같음 | — |
