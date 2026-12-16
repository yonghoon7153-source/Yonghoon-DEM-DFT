# 코팅 3B-0 r3 도구 v2 — 두 창 증거 다시 돌리기 (2026-12-16 · DEVELOPMENT_DATA_ONLY · 판정 아님)

- 무엇: 두 창 재확인 (COAT3B0R3-TOOL-RECHECK-1216) 의 증거 스크립트를 **v2 도구**로 다시 돌려, 결함 줄이 기대 부류 · 판정으로 바뀌고 나머지 줄은 그대로인지 줄마다 대조한다 (계획 `docs/reviews/coating_stage3b0_r3_tool_v2_plan_20261216.md` §5-5 · §7).
- 대상 지문: 도구 v2 `5e49b91a4` (도구 sha256 `839367a18b3e…` · 실행기 md5 `72a75c3b…` · 생성기 `0899f7bcb2d5…`) + 시험 `8c52c88a8` (시험 sha256 `dbc880d2d502…` · 뒤 커밋 `dc7c6889d` 의 시험 보강 둘 이전 판 — 보강은 하위 시험 두 개를 더할 뿐 아래 출력과 무관).
- 환경: 이 컨테이너 Python 3.11.18 · NumPy 2.4.6 · 수치 스레드 1 · `PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 USER=reviewer` · 서버 접속 0 · 실제 제출 0 (가짜 Slurm 만) · **s404 적분 0** (trace51 · mutant 의 가벼운 시험은 v2 의 test_51 = 동결 코어 대역 · test_51b = s202 · s101 만).
- 실행: Codex 명령록 (판정문 `docs/reviews/codex_review_coat3b0r3_tool_recheck_20261216.md` '실행과 증거') 그대로 — `scope.txt` 사본 (리포 밖 작업 폴더) 에서 `python3 -I -B <증거>/<이름>.py`.  `controls` · `q5_bundle` · `q5_relay` 는 같은 폴더의 `q5_runner.py` 를 불러 와서 `-I` 로는 `ModuleNotFoundError` → Codex 명령록대로 `python3 -B` 로 다시 돌린 값이 아래 표다 (증거 스크립트는 반입 때 모두 읽었다).  mutant 는 v1 변이 목록 (`HEAD` 의 3 회차 판) 을 둔 사본에서 돌렸다 — 4 회차 목록에는 S9 변이가 들어 있어 mutant 의 첫 단언 (`not any(cut == row[2])`) 에서 멈추기 때문.
- 출력: `codex/<이름>.txt` (표준 출력 그대로) · `codex/rc.txt` · `agy/verify_output_v2_adapted.txt` · `agy/adaptation.diff`.

## 1. Codex 프로브 13 + mutant

| 프로브 | v1 줄 → v2 줄 | 같은 줄 | 바뀐 줄 (v1 번호) | v2 에서 무엇이 됐나 (기대 = v2 판정) | 원장 |
|---|---|---:|---|---|---|
| `edges` | 28 → 28 | 26 | 16 · 17 | `read_probe` 시드 404 · 다른 등록명 = `LAUNCH_OK` → **`FAIL`** | R3T-P108 |
| `observer` | 21 → 21 | 17 | 9 · 13 · 17 · 18 | DWELL 평균 창 밖 (단계 걸음 1 · 3,339) NaN + P_dwell 1 ULP = TECH_ARM → **TECH_TOOL** (`CROSSCHECK:P_dwell_bit_equal`) · 창 안 3,340 은 그대로 TECH_ARM · KE 프레임 읽기 MemoryError / ArithmeticError = OK → **TECH_RESOURCE / TECH_TOOL** (계수 1) | P101 · P103 |
| `phase` | 9 → 9 | 7 | 7 · 8 | DWELL NaN + PINCH 단계 합 · 횟수 편집 = TECH_ARM → **TECH_TOOL** (`ROW_SUM` · `ROW_COUNT`) | P101 |
| `restore` | 4 → 4 | 4 | — | 감싸개 되돌림 · 호출 수 그대로 (바이트 같음) | — |
| `derive_probe` | 6 → 6 | 3 | 3 · 5 · 6 | 원판 0 유한 무효 + 원판 6 NaN = 파생 → **파생 아님 · TECH_TOOL** · 정제 전 기록 삭제 · 실행 기록 예외 종류만 다름 = 반복 FAIL → **TECH_TOOL** (`EXCEPTION_DERIVED_FLAG_NOT_REPRODUCED` · `RUN_RECORD_RECEIPT_EXCEPTION`) | P104 · P106 |
| `resolve_probe` | 21 → 21 | 6 | 4–13 · 16–19 · 21 | 원인만 있는 기록 · 다른 팔 기록 (+회복) · 표지 · 열쇠 · 도구 SHA · 양쪽 핀 · NORMAL+예외 · 시도 2 단독 · 시도 3 → **TECH_TOOL · TECH_HOLD** · `kind` · 열쇠를 지운 반복 → **TECH_TOOL** · 영수증 없는 같은 코어 예외 둘 → **FAIL · HOLD** · 한 팔만 새 환경 → 판정 **TECH_HOLD** (아래 주 1) · 승인 아홉 팔 교체 → **PASS** (`RERUN_WITHOUT_TECH` 0) | P105 · P106 · P107 |
| `gates` | 21 → 19 (rc 1) | 12 | 2 · 7–9 · 14 · 16–17 · (20–21 없음) | `n_viol_b` −1 · 잘림 1 · −1 · 최대 위치 null · 계수 넘침 = OK / FAIL → **TECH_TOOL** · 디스크 위 같은 두 경우 = PASS + 비교 칸 → **TECH_HOLD · 비교 칸 없음** · TECH 요약 + 옛 칸 묶음 → **묶음 거부 rc 2** → 프로브가 없는 압축 파일을 열다 `FileNotFoundError` (그래서 20–21 줄 없음 · 같은 경우 = 시험 `test_62` · 마지막 줄의 원자 요약 = `test_35`) | P102 · P110 |
| `controls` | 4 → 4 | 4 | — | 대조 넷 그대로 (바이트 같음) | — |
| `q5_runner` | 9 → 9 | 3 | 3–6 · 8–9 | 기록과 다른 시작 조건 (1 GB · 1 워커 · 2 걸음) = 제출 → **rc 2 · 제출 0** · 회계 rc 1 = `SQUEUE_ERROR` / `TIMEOUT` 기록 · 재시도 → **`ACCOUNTING_QUERY_FAILED_RC_1` · 기록 안 함 · TECH_TOOL · 재시도 거부 · 제출 0** | P108 · P109 |
| `q5_bundle` | 2 → 2 | 1 | 2 | 미등록 빈 폴더 묶음 = 묶음 rc 0 · 복원 뒤 PASS → **묶음 rc 2** | P110 |
| `q5_relay` | 7 → 7 | 3 | 1 · 4–6 | 코드 묶음 18 파일 · 재생 기준 없음 · 리포 검증 rc 2 → **20 파일 · 재생 기준 둘 실음 · 리포 검증 rc 0 · 기준 찾음** | P201 |
| `smoke` | 3 → 3 | 3 | — | test_11 연기 (s202) 그대로 (바이트 같음) | — |
| `trace51` | 11 → 15 (rc 1) | 0 | 1–11 | v1 = 워커 풀 앞에서 멈추며 s404 7 팔 × 5 걸음 예정을 찍음 → v2 의 test_51 은 워커 1 · 같은 프로세스 · 동결 코어 대역이라 풀을 거치지 않음 → `assert len(before) == 9` 실패 · 대신 test_51 의 `--verify-out` 출력 (축소 영수증 거부 · 기대 rc 2) 이 찍힘 · 적분 0 | P111 |
| `mutant` | 3 → 3 (rc 1) | 2 | 3 | S9 변이 (s202 쌍을 AND 에서 뺌) 사본의 가벼운 시험 = `OK (skipped=1)` 52 개 → **`FAILED (failures=2, skipped=1)` 71 개** = 변이가 잡힘 (test_68) → 스크립트의 마지막 단언 실패 | P202 |

- 주 1 (`resolve_probe` 19 줄): 프로브는 `resolve_arm` (팔 혼자) 의 부류를 찍는다 → v2 에서도 `OK`.  한 팔만 다른 소프트웨어 환경이라는 판단은 아홉 팔을 함께 보는 `resolve_suite` 몫이고, 요약의 그 팔 부류 = TECH_TOOL · 판정 = **TECH_HOLD** (기대와 같음).  (`resolve_arm` 은 팔 혼자의 시도 · 핀 규칙만 본다.)
- 바뀐 줄은 모두 대조표 `docs/reviews/rebuttal_compare_coat3b0r3_tool_20261216.md` 의 '기대' 칸으로 바뀌었고, 바뀌지 않은 줄 (대조 · 정상 경로) 은 바이트가 같다.

## 2. agy 검증 스크립트

- 원본 `docs/reviews/agy_coat3b0r3_tool_recheck_evidence_20261216/verify_coat3b0r3_tool_recheck.py` 를 v2 에 그대로 돌리면 (`python3 -I` · 리포 루트) 23 줄째에서 `KeyError: 'gates'` 로 멈춘다 — P1-01 묶음이 이제 기대대로 **TECH_HOLD** 이고, TECH 요약에는 관문 칸이 없다 (`SELF-240` · v1 부터의 규칙).  그래서 리포 밖 사본에서 **출력 안전만** 고쳐 돌렸다: 요약 칸 읽기 `['gates']` 등을 `.get(...)` 으로 (TECH 면 `None` · `NO_REPORT_ONLY_IN_TECH_SUMMARY`) · 변이 절의 `assert orig.count(old) == 1` 을 'v1 글이 v2 에 없음 = 적용 안 됨' 출력으로 · `ra_7c['next_attempt']` 을 `.get` + 거부 사유로 · 리포 경로 지정 한 줄.  입력 · 판정 논리 0 줄 (`agy/adaptation.diff` · 경로는 `<repo>` 로 가림).
- 결과: rc 0 · `ALL_CHECKS_COMPLETED` · **61 줄 중 같은 줄 32 · 바뀐 줄 29**:

| v1 줄 | 무엇 | v2 |
|---|---|---|
| 6 · 7 · 9 | 도구 sha256 · 실행기 md5 · 생성기 핀 수 | 새 지문 (`839367a18b3e…` · `72a75c3b…` · 핀 20) — 기대된 변화 |
| 19–23 | P1-01 필수 키 없음 넷 · 묶음 | FAIL · HOLD → **TECH_TOOL · TECH_HOLD** |
| 24–26 | P1-02a–c 조기 이탈 · 결정론적 L FAIL | 사유 `GATE_FAIL_L` 에 NEG · C 가 더 붙음 → **`GATE_FAIL_L` 만** · NEG · C 관문 = 계산 불능 (`None`) · `gate_L` = 거짓 · C 칸 = `NOT_COMPUTABLE` + 원인 (`TECH_TOOL` 표지 없음) |
| 27–30 | P1-03a–c 카운터 · 잘림 | PASS · TECH_RESOURCE · OK → **TECH_TOOL** (TECH 요약 = `report_only` 없음) |
| 31–37 | P1-04a–e 파생 범위 | TECH_ARM (반복 FAIL) → **TECH_TOOL** (반복도 TECH_TOOL) |
| 40 | P2-01 사전 측정 결속 | 시작 rc 0 · 제출 1 → **rc 2 · 제출 0** |
| 41 | P2-02 OOM 복구 묶음 | 정식 묶음 거부 → **rc 0 · verified_complete** |
| 42 | P2-03 TECH 요약 잉여 칸 | 검증 통과 · 묶음 rc 0 → **검증 거짓 · 묶음 rc 2** |
| 43 | P2-04 0 걸음 TIME_LIMIT | TECH_TOOL → **TECH_RESOURCE** |
| 44 | P2-05 시도 · 핀 · 환경 | `OK · OK · FAIL · 3` → **`TECH_TOOL · FAIL · TECH_TOOL · None`** — 마지막 칸: agy 입력의 옛 핀이 문자열 `OLD_PIN` (64 자리 아님 · 영수증 파일 지문과 안 맞음) 이라 v2 는 '증명 안 된 옛 핀' (`OLDER_PIN_NOT_VERIFIED` → `CLOSED_TECH_HOLD`) 으로 재시도를 거부한다.  증명된 옛 핀 (파일 지문과 맞는 핀) 은 다음 시도 = 폴더 최댓값 + 1 로 허용 (시험 `test_59` 의 agy ④ = `3` · `test_70` = `2`) |
| 52 · 53 | 변이 N06 · N07 | v1 글 (`_FAIL_L_IF_FINITE` 줄 · 재시도 핀 줄) 이 v2 에 없음 → 적용 안 됨.  v2 글로 옮긴 N06 · N07 은 하네스 4 · 5 회차에 있다 (5 회차 = 잡힘) |

- 같은 줄 가운데 47–51 (N01–N05) = agy 의 **표적 시험 목록** (test_32 · 33 · 34 · 37 · 19 · 30 · 15 · 16) 으로는 여전히 살아남는다 — 그 시험들은 v1 시험이다.  v2 의 `test_68` 이 이 다섯을 잡는다 (하네스 4 · 5 회차 N01–N05 = 잡힘).
- 같은 줄 54–61 (`sacct -P` · S10 경계) = 그대로.

## 3. 변이 하네스 (참고 · 같은 v2 판)

- 4 회차 (`mutation/mutation_results_round4_20261216.jsonl`): 128 개 = 옛 49 (v2 글로 옮긴 일곱 포함) + Codex S9 + agy N01–N07 + R3T 항목별 V01–V42 + v2 검사별 W01–W29 → 잡힘 125 · 살아남음 3 (N07 · V06 · W19 — 각각 두 번째 층이 같은 입력을 잡아 시험이 그 검사 하나를 가르지 못함).
- 시험 보강 (`dc7c6889d` · 도구 무변경): test_60 에 실행기 핀만 보는 변조 (실린 재생 기준) · test_70 에 TECH-도구로 닫힌 핀으로 되돌아가기 (엇갈림 규칙만 봄) · V06 을 두 층 모두 끄는 변이로.
- 5 회차 (`mutation/mutation_results_round5_20261216.jsonl` · 최종): **128 / 128 잡힘** · 적용 안 됨 0.
