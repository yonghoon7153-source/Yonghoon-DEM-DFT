# COAT3B0R3-TOOL-RECHECK-1216 두 창 대조표 — Codex HOLD · agy HOLD (2026-12-16)

- **요청 ID** = COAT3B0R3-TOOL-RECHECK-1216 · 요청서 = `docs/reviews/rebuttal_coat3b0r3_tool_recheck_request_20261216.md` · **리뷰 핀** = `ce67ef778` (가지 `claude/stoic-knuth-NObVQ-backup`) · 두 창 모두 이 핀에서 리뷰.
- **대상** (리뷰 핀 그대로 · 반입 바탕에서도 같은 바이트): 도구 `scripts/coating_mpm_stage3b0_r3.py` (sha256 `561f5b621bec…`) · 시험 `scripts/test_coating_mpm_stage3b0_r3.py` (52 개 · sha256 `32ce4f2485cc…`) · 실행기 `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` (sha256 `7153523f3559…` · 블록 md5 게이트 `512f04d5…`) · 블록 `docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt` (sha256 `e1194d917aac…`) · 생성기 `--check` = `CHECK_OK` (핀 18) · 등록 v0.4 `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` (비준 · sha256 `e75a0ef7306e…` · 무변경).
- **판정문**: Codex `docs/reviews/codex_review_coat3b0r3_tool_recheck_20261216.md` (HOLD · 새 P1 11 · P2 3 · P3 1) · 증거 `docs/reviews/codex_coat3b0r3_tool_recheck_evidence_20261216/` (44 파일) / agy `docs/reviews/agy_review_coat3b0r3_tool_recheck_20261216.md` (HOLD · 새 P1 4 · P2 6 · P3 2 · **Antigravity 표지 · Codex verified 아님**) · 증거 `docs/reviews/agy_coat3b0r3_tool_recheck_evidence_20261216/` (스크립트 + 출력).
- **표지 그대로**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` · 등록 `coating_stage3b0_r3_7disk_baseline_20261216_v1` · study scope `STAGE3B0_R3_7DISK_BASELINE_NU_FIXED_C2` · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정" · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)".
- **쓴 사람** = 조수 (본 세션 검토 전 · 1저자 비준 전).  원장 `docs/reviews/findings.json` · 진행 기록 · CLAUDE.md 는 고치지 않았다 (§3 = 본 세션이 적을 제안).  이 대조에서 바꾼 것 = 우리 기록의 정정 표지 셋 (T111 · 커밋 `f8b5a0483` · §2-2) 뿐 — 도구 · 시험 · 등록 · 실행기 · 블록 · 동결 자산 · 원자료 0 바이트 · 등록 런 0 · 계산 서버 접속 0 · 잡 0.
- **앞으로의 편성**: agy 는 이 회차 뒤 토큰이 없다 (1저자 12-16 *"agy 토큰이 없어서 다음부터는 codex만 반박할거야"*) → v2 재확인 = Codex 한 창 (§4 · 계획 §7).

## 0. 두 창 반입 · 재현 (조수 · 12-16)

| 창 | 판정 | ZIP sha256 | 해시 목록 | stable patch-id | 반입 커밋 | 파일 바이트 |
|---|---|---|---|---|---|---|
| Codex | HOLD (R3WC-P201 부분 · 새 P1 11 · P2 3 · P3 1) | `fc876890f753…` (본 세션 확인) | 48/48 | `9a894b76808a…` = 쪽지 = 반입 커밋에서 다시 셈 | `468c4ab36` (본 가지 끝 `00e9dd19b` 위 `git am --3way`) | files/ 44/44 같음 · REVIEW.md = 판정문 |
| agy | HOLD (지난 agy 다섯: 부분 1 · 닫힘 4 · 새 P1 4 · P2 6 · P3 2) | `f67bd722b6d9…` (본 세션 확인) | 7/7 | `df49e13ed4cc…` = 쪽지 = 반입 커밋에서 다시 셈 | `110465cf7` (T111 정정 커밋 `f8b5a0483` 위 · 도착 순서 때문 · 새 파일 셋만이라 충돌 없음) | files/ 3/3 같음 · REVIEW.md = 판정문 |

- **바탕 차이** [직접 재현]: 리뷰 핀 `ce67ef778` → 반입 바탕 `00e9dd19b` 사이 본 가지 커밋은 코팅 r3 도구 · 생성기 · 시험 · 실행 폴더를 바꾸지 않았다 (`git diff --stat ce67ef778 00e9dd19b -- scripts/coating_mpm_stage3b0_r3.py scripts/make_coating_stage3b0_r3_block.py scripts/test_coating_mpm_stage3b0_r3.py docs/reviews/coating_stage3b0_r3_run_20261216` = 빈 출력 · 그 사이 바뀐 52 파일은 모두 코팅 r3 밖).
- **본 세션 반입 메모**: 조수는 `00e9dd19b` 위에서 일했다 — 본 세션이 네 커밋을 본 가지 끝 `4934665d8` 위로 cherry-pick 했다 (`468c4ab36` Codex 반입 · `f8b5a0483` T111 표지 · `110465cf7` agy 반입 · `c8e20bb4f` 이 문서 · 계획). 사이 커밋 (W1H-V06 반입 · 반박 편성 기록) 은 코팅 r3 도구 · 시험 · 등록과 무관 · 두 반입 커밋의 stable patch-id 는 cherry-pick 뒤에도 쪽지와 같다 (`9a894b76808a…` · `df49e13ed4cc…`).
- **우리 환경** = 이 컨테이너 Python 3.11.18 · NumPy 2.4.6 (Codex = 3.12.3 · 2.5.5 · agy = 3.14.10 · 2.5.4) · 수치 스레드 1.  서버 접속 · 실제 제출 0 — 이 컨테이너에는 `sbatch` · `squeue` · `sacct` · `sinfo` · `scancel` · `srun` 이 없다 (`command -v` 빈 출력) · 실행기 시험 · 두 창 프로브는 임시 폴더의 가짜 명령만 쓴다 (`q5_runner.py` 가 `shutil.which` 로 가짜 bin 을 단언 · 시험 · agy 스크립트의 `_FakeSlurm`) [원자료 대조].  받은 스크립트는 돌리기 전에 모두 읽었다 (네트워크 · 리포 밖 삭제 · 실제 제출 없음).

**Codex 증거 재현** (판정문 '실행과 증거' 명령록대로 · 작업 폴더 (리포 밖) 의 `scope.txt` 사본 (tree) · 적색 사본 (red) · `pins.py` 만 리포 루트 · `PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 USER=reviewer`):

| # | 무엇 | 우리 결과 [직접 재현] | 증거와 대조 |
|---|---|---|---|
| C1 | `pins.py` | rc 0 | `pins.txt` **바이트 같음** |
| C2 | `bash -n` 실행기 · 블록 | 통과 | (증거 없음) |
| C3 | 도구 `--plan` (`-I`) | rc 0 | `plan.log` **바이트 같음** |
| C4 | 도구 `--check` (`-I`) | rc 0 · `CHECK_R3_OK` | `check.log` = 환경 칸 셋 (Python · NumPy · BLAS 판) 만 다름 · 핀 · 팔 · 기하 · 오류 칸 같음 |
| C5 | 생성기 `--check` | rc 0 · `CHECK_OK` 핀 18 | `generator.log` **바이트 같음** |
| C6 | 적색 (시험 먼저 커밋 `7f5d20522` 의 시험 · 도구 없는 사본) | rc 1 · 52 실패 (오류 51 · 실패 1) | `red.log` = 임시 경로 · 표준 라이브러리 줄 번호 · 걸린 시간만 다름 (정규화 뒤 0 줄 차이) |
| C7 | 가벼운 시험 — **test_51 뺌** (`-k test_0 -k test_1 -k test_2 -k test_3 -k test_4 -k test_50 -k test_52`) | rc 0 · 51 개 (50 통과 · test_39 건너뜀) · 59.9 s | `light.log` 에서 test_51 두 줄과 그 `--verify-out` 출력 15 줄을 빼면 같다 · 다른 곳 하나 = test_42 의 `DeprecationWarning` 이 3.11 에서는 나지 않음 (T301) |
| C8 | 무거운 test_39 (18 · 24 · 36 · 48c × 200 걸음 · s202) | rc 0 · 276.6 s | `heavy.log` = 걸린 시간만 다름 |
| C9 | `counts.py` (C6 · C7 · C8 의 로그로) | rc 0 | light 두 줄만 다름 (`['51']` ↔ `['52']` · 축소 거부 0 ↔ 7 = test_51 뺌 · warnings `[]` ↔ `DeprecationWarning`) |
| C10 | 프로브 13 (`edges` · `observer` · `phase` · `restore` · `derive_probe` · `resolve_probe` · `gates` · `controls` · `q5_runner` · `q5_bundle` · `q5_relay` · `smoke` · `trace51`) | 13/13 rc 0 · stderr 0 바이트 | **13/13 바이트 같음** |
| C11 | `mutant.py` (S9 변이) — 한 곳 바꾼 사본: 변이 사본의 가벼운 시험에서 test_51 뺌 | rc 0 | 첫 두 줄 **바이트 같음** · 셋째 줄 = `cases ['51']` ↔ `['52']` 만 다름 (rc 0 · `OK (skipped=1)`) |
| C12 | 변이 실행기 `docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py` | **49/49 잡힘** · 기준 시험 35 개 통과 | `mutations.log` = 걸린 시간 칸만 다름 (51 줄 · 결과 칸 같음) |
| C13 | test_51 본 실행 | **안 돌림 (일부러 · 아래)** | `trace51.py` (워커 풀 앞에서 멈춤 · 적분 0) 바이트 같음 + 시험 L2148–2182 정적 대조 |

**agy 증거 재현** (판정문 명령 그대로 · 리포 루트 · `python3 -I` · `USER=reviewer` · 수치 스레드 1):

| # | 무엇 | 우리 결과 [직접 재현] | 증거와 대조 |
|---|---|---|---|
| A1 | `python3 -I docs/reviews/agy_coat3b0r3_tool_recheck_evidence_20261216/verify_coat3b0r3_tool_recheck.py` 두 번 | rc 0 · stderr 0 바이트 · 13 s · RUN1 == RUN2 | `verify_coat3b0r3_tool_recheck_output.txt` (4,993 바이트) **바이트 같음** |
| A2 | 동결 r2 회귀 `USER=root python3 -m unittest scripts.test_coating_mpm_stage3b_r2` (agy 명령 8) | rc 0 · 11/11 · 118 s | agy 11/11 (77.8 s) 와 같음 |
| A3 | agy 새 변이 N01–N07 을 **가벼운 시험 (test_51 뺌)** 에 (agy 명령 7 의 꼴 · 우리 스크립트 · 작업 폴더 (리포 밖) 사본 · 변이 정의는 agy 스크립트에서 읽기만) | **7/7 생존** — 변이마다 51 개 돌림 (50 통과 · test_39 건너뜀 · 약 50 s) · 생성기 rc 0 | agy = 가벼운 52 개에서 7/7 생존 · A1 의 §5 = 표적 시험에서 7/7 생존 (바이트 같음) |
| A4 | agy 명령 3–6 (도구 `--plan` · `--check` · 생성기 · 가벼운 시험 · test_39 · 변이 49) | Codex 재현 C3–C12 와 같은 명령이라 따로 안 돌림 | agy 값 (`--plan` 걸음 합 1,035,634 · `CHECK_R3_OK` · 핀 18 · 49/49) 과 C3–C12 일치 |

- **집계**: Codex 쪽 = 바이트 같음 16 (C1 · C3 · C5 · 프로브 13) · 환경 · 경로 · 시간만 다름 4 (C4 · C6 · C8 · C12) · 우리가 test_51 을 뺀 것 때문에만 다름 3 (C7 · C9 · C11) · 일부러 안 돌림 1 (C13).  agy 쪽 = 바이트 같음 1 (A1 · 출력 61 줄) · 같은 결과 2 (A2 · A3) · 따로 안 돌림 1 (A4 = C 와 같은 명령).  **두 창 어느 쪽에서도 값 · 판정 · 부류가 다른 곳 0**.  유일한 비환경 차이 후보 = T301 경고 (3.12 에서만 · 3.11 · 3.14 에는 없음 [추론 · tarfile 필터 기본값의 판 차이]).
- **test_51 을 일부러 안 돌린 이유**: T111 — test_51 을 한 번 돌리면 s404 7 팔이 팔당 5 걸음 (합 35 걸음) 더 적분된다.  등록의 '발사 전 s404 MPM 0' 을 어디까지로 읽을지 1저자가 정하기 전 (§5 Q1) 이라 반입 재현에서 그 이력을 늘리지 않았다.  본 세션이 돌리기로 하면 명령 한 줄이다 (`S3R3_SKIP_HEAVY=1 python3 -m unittest -v scripts.test_coating_mpm_stage3b0_r3.TestR3RunPath` · 그때 §2-3 이력에 한 회 더).  agy 스크립트 A1 은 test_51 을 부르지 않는다 (§5 의 표적 시험 이름에 없음 · 12c s202 연기 둘 = 0 걸음) [원자료 대조].

## 1. 지난 회차 항목 (12-16 `claimed_fixed` 여섯)

| 원장 | 창 · 등급 | Codex 판정 | agy 판정 | 처분 제안 |
|---|---|---|---|---|
| `R3WC-P201` | Codex · P2 | **부분** (Q1) — 닫힌 쪽: test_30 의 PINCH K_after 만 NaN 이면 독립 P_bar_W 1 ULP 편집 = TECH_TOOL · j_bn 유한 양수 넷 + NaN 하나면 호출 5 · 양수 4 · 최대 4e−7 (NaN 이 횟수 · 최댓값을 갱신 안 함) · 남은 것 = T101 | (Codex 항목 · 판정 안 함) · agy P1-04 가 같은 문장과 충돌한다고 적음 | **재개방** · `R3T-P101` 과 함께 닫음 |
| `R3VA-P201` | agy · P2 | 판정 없음 (Codex 는 자기 지적만 · 판정문 L6) | **부분** — PINCH NaN 의 `P_bar_W` −1.0 · 0.10000000000000005 → TECH_ARM 핵심 동작 확인 · 면제 과잉이 P1-04 로 남음 | **재개방** (부분) · `R3T-P101` 과 함께 닫음 |
| `R3VA-P301` | agy · P3 | 판정 없음 · 간접 = Q4 `restore.py` 되돌림 6/6 (`_sanitize_json` 자리 포함) | **닫힘** — 깊이 0 에서만 기록 · NaN · +inf · −inf 세 건 · 반환 불변 (A1 §2 · 바이트 같음) | `claimed_fixed` 유지 + agy 닫힘 표지 (Codex verified 아님) → v2 재확인에서 Codex 가 닫게 함 |
| `R3VA-P302` | agy · P3 | Q2 "ord 참 · R null 의 무한대 … 는 test_32 로 확인했다" [Codex 직접 재현 · 항목 판정 꼴은 아님] | **닫힘** — 합성 사전으로 `open_pass` 참 · `cap_pass` 거짓 · `R_infinite` 참 (A1 §2) | **verified 제안** — 기본 규칙 (agy 닫힘 = `claimed_fixed` 유지) 의 예외: Codex Q2 가 같은 동작을 직접 재현했다 (범위 = `gc1_overlay` 의 `ord_ok` 참 ∧ R `null` = ∞) · 본 세션 결정 (§5 Q6) |
| `R3WA-P301` | agy · P3 | 판정 없음 · 간접 = Q4 되돌림 6/6 (`_verify_locked_upstream_hashes` 자리 포함) | **닫힘** — 원 예외 종류 · 첫 리포 모듈 · 줄 보존 · `MemoryError` → TECH_RESOURCE · `ValueError` → TECH_TOOL · 되돌림 참 (A1 §2) | `claimed_fixed` 유지 + agy 닫힘 표지 → v2 재확인 |
| `R3WA-P302` | agy · P3 | 반쪽 = Q2 "ord 거짓의 포화 처리는 test_32 로 확인" · 넘침 쪽 (r2 L626 `math.fsum`) 은 따로 말 안 함 | **닫힘** — `safe_fsum([1e308, 1e308])` = (None, OVERFLOW) · (1.01, 1, 1) 통과 · (1.03, 1, 1) 실패 · test_25 (A1 §2) | `claimed_fixed` 유지 + agy 닫힘 표지 → v2 재확인 (넘침 쪽만 Codex 에 묻기) |

- 관련 `SELF`: `SELF-241` (open · P3 · C-0 실행기 status) — r3 실행기의 고침은 Codex Q5 "조회 실패를 가르지 못했다" (T109) · agy Q5 = `sacct -P` 긴 상태 추출은 맞음 (조회 실패 경우는 안 봄) → open 유지 · `R3T-P109` 와 같이.  `SELF-239` (open · P3 · C-0 생성기 gzip 시각) — r3 판은 두 창 모두 중립 · 재현 확인 (Codex Q5 · agy Q5) · C-0 생성기 자체 (동결) 는 그대로 → 본 세션 판단.

## 2. 새 지적 대조

표지: [직접 재현] = §0 의 우리 실행 · [원자료 대조] = 코드 · 등록을 우리가 읽음 (줄 = 리뷰 핀의 `scripts/coating_mpm_stage3b0_r3.py` · 따로 적은 곳 빼고) · [추론] · [미확인].  모든 반례는 합성 영수증 · 짧은 시험 (합성 PASS 는 연구 결과가 아니다).  같은 결함을 두 창이 다른 번호로 낸 것은 한 줄 · 등급이 갈리면 높은 쪽 + 이유.

### 2-1. 대조표

| 묶음 ID | Codex | agy | 등급 | 요지 (반례 → 실제 · 기대) | 우리 재현 | 처분 |
|---|---|---|---|---|---|---|
| **R3T-P101** | T101 (P1) | P1-04 (P1) | P1 | **파생 결측 면제가 넘친다** — DWELL 평균 밖 (앞 절반) j_bn NaN 이 P_dwell 비교를 통째로 뺌 (Codex: 관측 P_dwell +1 ULP · agy: core P_dwell 999 → TECH_ARM · 같은 사본 두 번 = FAIL · 기대 TECH_TOOL) · 한 단계의 걸음 비유한이 다른 단계 양수 합 · 횟수 대조까지 뺌 (Codex: DWELL NaN + PINCH 편집 · agy: PINCH NaN + DWELL 999) · agy 만: PINCH NaN 이면 `P_bar_W` 키 없음 · 문자열 · 부울도 TECH_ARM · `nf_top` 상위 키 묶기 (`blade_projection_diag` 의 +inf 가 `dwell_second_half_diag` 훼손을 · `adhesion.max_E_coh` NaN 이 `adhesion.enabled = True` 를 가림) | 같음 — Codex `observer.txt` · `phase.txt` · agy A1 `P1-04a`–`e` 바이트 같음 · L1883–1885 · L1949–1950 · L2022–2028 · `row_problems` 의 `skip_totals` 전역 [원자료 대조] | 받아들임 — 등록 §6-4 '먼저 가르기' 3 ("원인이 낸 기록이 아닌 대조 … 유한한 합의 비트 … 는 그대로 댄다") · 5 (키 누락 · 형 오류 = TECH-도구) 를 구현이 어김 · `R3WC-P201` · `R3VA-P201` 재개방과 함께 |
| **R3T-P102** | T102 (P1) | P1-03 (P1) | P1 | **불가능한 카운터 · 줄 잘림 수를 받아들임** — `n_viol_b = −1` → 팔 OK · PASS · `--verify-out` rc 0 (같은 요약의 `judge_la` b.pass = 거짓) · 양수 행을 지우고 `positive_rows_dropped` = 1 또는 −1 (상한 미도달) · 단계 합계 999 로 바꿔도 OK · 양수 행이 있는데 `max_at_phase_step = null` → PASS (Codex) · `memory_errors = −1` → TECH_RESOURCE (agy) · 기대 = 모두 TECH_TOOL | 같음 — Codex `gates.txt` · agy A1 `P1-03a`–`c` 바이트 같음 · L2004–2010 (`nvb > 0` 만 FAIL) · L1572–1596 (dropped ≠ 0 이면 합계 대조 건너뜀) · L1898–1902 (`if me:` 가 −1 을 참으로) [원자료 대조] · agy 판정문의 'POS_ROW_CAP = 500' 은 오기 (코드 L148 = 10000 · Codex '상한 10,000') — 결론은 같음 | 받아들임 — 기록 결함 = TECH-도구 (등록 §6-4) |
| **R3T-P103** | T103 (P1) | — | P1 | **관측기 보조 예외의 귀속** — 마지막 DWELL KE 프레임 읽기의 MemoryError · ArithmeticError 가 카운터에 안 잡혀 OK (기대 TECH_RESOURCE · TECH_TOOL) · 양수 행 한 건의 앞 · 뒤 보조 KE 호출 MemoryError → 그 행이 관측 합에서 빠져 TECH_TOOL · 새 핀 (기대 TECH_RESOURCE · 한 번 재시도) | 같음 — Codex `observer.txt` B · C 바이트 같음 · L994–1010 (except 가 `ke_status` 만) · 보조 호출이 None 이면 `on_step` 이 w 집계 전에 돌아감 [원자료 대조] | 받아들임 — 등록 '예외 귀속' (MemoryError = 어디서 났든 TECH-자원 · 관측 내부 오류 = TECH-도구) |
| **R3T-P104** | T104 (P1) | — | P1 | **후처리 예외를 공존하는 비유한의 파생으로 귀속** — 동결 r2 L347 에서 d0 의 u = −0.01 (유한 · 등록 밖 입력) 과 d6 의 KE NaN 이 함께 있으면 d0 에서 먼저 멈췄는데 `derived = true` → TECH_ARM (기대 TECH_TOOL) | 같음 — Codex `derive_probe.txt` 1–3 행 바이트 같음 · L1259–1263 (입력에 비유한이 하나라도 있고 예외가 났으면 파생) [원자료 대조] | 받아들임 — 등록 '예외 귀속' (유한 입력의 후처리 예외 = TECH-도구) · agy P1-02 와는 다른 결함 (그쪽 = 원인이 확인된 뒤의 관문 집계) |
| **R3T-P105** | T105 (P1) | P3-02 앞쪽 (P3) | P1 (높은 쪽 — 실행 기록 열쇠만 다른 완결 팔이 PASS = 부류가 바뀜) | **실행 기록 ↔ 영수증의 신원 · 표지 · 열쇠 · 원인 · 코드 지문** — 영수증 없는 R1 에 원인만 TIME_LIMIT 인 기록 · R2 의 기록이 R1 의 TECH_RESOURCE 로 인정되고 재시도 뒤 PASS · 완결 팔에서 실행 기록만 `physics_result = true` · 환경 열쇠 불일치 (agy 도 같은 구멍: `_check_identity` 가 두 열쇠를 대조 안 함) · NORMAL + MemoryError · 영수증 도구 SHA 0 · 양쪽 입력 핀 0 → 모두 PASS (기대 TECH_TOOL) | 같음 — Codex `resolve_probe.txt` 4–10 · 13 행 (정상 대조 1–3 행도) 바이트 같음 · L1825–1846 · L1863–1872 · L1732–1771 [원자료 대조] | 받아들임 — 등록 '먼저 가르기' 1 (실행 기록 최소값) · 5 (독립 기록 훼손 = TECH-도구) |
| **R3T-P106** | T106 (P1) | P2-05 ③ (P2) | P1 (높은 쪽 — 증거가 빠진 반복이 과학 HOLD 로 확정 = 판정이 바뀜) | **반복 FAIL 의 증거 완전성** — 같은 P_bar_W NaN 두 번에서 `kind` 또는 환경 열쇠를 지워도 FAIL (agy: `env_key = None` 두 번 = FAIL · `json.dumps(None)` 같음) · 정제 전 기록 삭제 · 실행 기록 예외 종류만 바꿔도 FAIL (기대 TECH_TOOL) · 반대로 영수증 없는 완전한 같은 코어 예외 실행 기록 둘은 TECH_ARM (기대 FAIL) | 같음 — Codex `resolve_probe.txt` 14–18 · `derive_probe.txt` 4–6 · agy A1 `P2-05` (`env_none_2x=FAIL`) 바이트 같음 · L2171–2178 · L1696–1710 [원자료 대조] | 받아들임 — 등록 '정상 null · 키 누락 · 정제 전 기록 없음 = 반복 일치 아님' · 예외 반복 = 종류 · 모듈 · 단계 · 걸음 · 사유 (영수증 없으면 실행 기록) |
| **R3T-P107** | T107 (P1) | P2-05 ① ② ④ (P2) | P1 (높은 쪽 — 한 팔 환경 교체 · 옛 핀 FAIL 뒤 새 핀 OK 가 PASS = 판정이 바뀜) | **시도 · 핀 · 환경 열을 묶음 전체로 안 봄** — 첫 R1 TECH_ARM 뒤 그 팔만 새 환경으로 성공 = PASS (기대 TECH) · 승인된 아홉 팔 교체 합성에서 8 팔이 `RERUN_WITHOUT_TECH` (기대 새 판 판정) · 시도 2 단독 · 시도 3 단독 = PASS (Codex) · 기록 없는 시도 1 + 시도 2 OK = OK · 옛 핀 FAIL + 새 핀 OK = OK · 핀을 고친 뒤 TIME_LIMIT 이면 `rerun_allowed` = 시도 3 인데 실행기 · `--run` 이 3 을 거부 (교착) (agy) | 같음 — Codex `resolve_probe.txt` 11–12 · 19–21 · agy A1 `P2-05` 바이트 같음 · L2136–2178 · L2193–2200 · 실행기 `[ "$att" = "2" ]` · `--run` 의 `attempt not in (1, 2)` [원자료 대조] | 받아들임 — 등록 '시도 한도' · 'TECH 동안 열람 경계' (환경 교체 = 아홉 팔 · 승인 · 한 번 · 판정 = 새 판 · 새 핀 = TECH-도구 고침 뒤에만) · 현장 승인 자체는 코드가 못 봄 [미확인] (§5 Q5) |
| **R3T-P108** | T108 (P1) | P2-01 (P2) | P1 (높은 쪽 — 등록 §4-3 식이 막는 발사가 제출됨) | **사전 측정 기록을 다른 발사 조건에 재사용** — 32 GB 기록으로 1 GB 시작 (1.8 > 0.8 · 기대 차단 · 실제 rc 0 · 가짜 제출 1 · `--mem=1G`) · 1 워커 기록 · 2 걸음 기록 · 시드 404 · 다른 등록명 기록도 통과 (Codex) · RSS 4 GB 2 걸음 1 워커 기록으로 9 워커 32 GB 시작 = 제출 1 · `do_rerun` 이 `slurm_checks` · 드라이버 `--check` 를 건너뜀 (agy) | 같음 — Codex `q5_runner.txt` 1–5 · `edges.txt` read_probe 네 줄 · agy A1 `P2-01` 바이트 같음 · L2928–2944 (저장된 워커 · 메모리 · 걸음으로 다시 셈 · 등록명 · 시드 안 봄) [원자료 대조] | 받아들임 — 등록 §4-3 '발사 ⇔ 식 하나' (잡 메모리 · 200 걸음 · s202 · 9 워커) |
| **R3T-P109** | T109 (P1) | — (agy Q5 = 긴 상태 추출은 맞음 · 조회 실패는 안 봄) | P1 | **실패한 회계 조회의 부분 출력** — 영수증 없이 STARTED · `squeue` rc 1 · `sacct` rc 1 인데 출력에 TIMEOUT 한 줄 → 기록됨 → TECH_RESOURCE · 재시도 허용 · 가짜 제출 1 (기대 TECH_TOOL · 거부) | 같음 — Codex `q5_runner.txt` 6–9 바이트 같음 · 실행기 `job_state` 가 `sacct` 종료 코드를 관 뒤에서 잃음 · `load_accounting` 은 줄 꼴만 봄 [원자료 대조] | 받아들임 — `SELF-241` 고침의 남은 반쪽 |
| **R3T-P110** | T110 (P1) | P2-03 (P2) | P1 (높은 쪽 — TECH 동안 비교 수치가 정식 묶음으로 나감 = 등록 열람 경계 위반) | **정식 묶음이 판정 · TECH 열람 경계를 보존 안 함** — 정상 9 팔 + 미등록 빈 폴더 = TECH (`UNEXPECTED_ARM_FOLDER`) 인데 정식 묶음 rc 0 · `verified_complete` · 그 폴더가 빠져 복원 뒤 PASS (Codex) · TECH 요약에 옛 gates · 비교값 0.06234 (Codex) · `details` · `hypothetical_table` (agy) 을 더해도 `verify_summary` 참 · 정식 묶음 rc 0 | 같음 — Codex `q5_bundle.txt` · `gates.txt` 끝 세 줄 · agy A1 `P2-03` 바이트 같음 · L2993–3010 (등록 팔 폴더의 두 파일만 담음) · L2745–2751 (남는 칸을 안 봄) [원자료 대조] | 받아들임 — 등록 'TECH 동안 열람 경계' · `SELF-240` 교훈 |
| **R3T-P111** | T111 (P1) | — | P1 | **'발사 전 s404 MPM 0 걸음' 기록과 공식 시험의 어긋남** — 공식 `test_51` 이 R1–R6 · R9 (모두 s404) 를 각 2 + 1 + 1 + 1 걸음 · COMPLETE 로 적분 (시험 1 회당 35 걸음) · 등록 본 런 0 · s404 결과를 보고 시드를 고른 근거 없음 | 같음 — Codex `trace51.txt` 바이트 같음 · 시험 L2148–2182 [원자료 대조] · test_51 본 실행은 일부러 안 돌림 (§0) | 받아들임 — **우리 기록 결함** (본 세션 SELF 따로) · agy 판정문 L10 도 같은 문장 ("s404 MPM 걸음 0") 인데 agy 명령 4 · 7 도 test_51 을 포함한다 [agy 명령록에서 읽음 · 추론] · 정정 자리 = §2-2 · 이력 = §2-3 |
| **R3T-P112** | — | P1-01 (P1) | P1 | **필수 키 누락이 공허한 참으로 FAIL** — `_FAIL_L_IF_FINITE` 의 `for f in fields if f in core` 가 없는 키를 걸러 `all([])` = 참 · 완주 영수증에서 `min_j_bn` · `min_am_jn_node` · `min_am_jn_node_raw` 키를 지우면 FAIL (L) · 9 팔 = `3B0_R3_HOLD` (기대 TECH_TOOL · `3B0_R3_TECH_HOLD`) | 같음 — agy A1 `P1-01` 다섯 줄 바이트 같음 · L2033–2039 · `_null_scan` 은 값 None 만 봄 [원자료 대조] | 받아들임 — 등록 §6-4 TECH-도구 ("키 없음") |
| **R3T-P113** | — | P1-02 (P1) + P3-02 뒤쪽 (P3) | P1 | **확인된 조기 이탈 · 결정론적 L FAIL 뒤 관문 집계** — R7 `DOMAIN_EXIT_PINCH` → 사유 `GATE_FAIL_L` + **`GATE_FAIL_NEG`** · R3 `DOMAIN_EXIT_PINCH` · R3 걸음 도중 예외 두 번 (결정론적 FAIL) → `GATE_FAIL_L` + **`GATE_FAIL_C`** (C 사다리 칸에 `tech_class: TECH_TOOL`) · `details.L.<팔>.gate_L = True` 인데 부류 FAIL · S7 (L-C) 팔 값이 '계산 불능' 대신 거짓 (agy P3-02) · 판정 (HOLD) 은 같고 **관문 사유가 틀림** | 같음 — agy A1 `P1-02a`–`c` 바이트 같음 · 조기 이탈 때 `l_ok` 를 안 내림 (L1923–1932) · `evaluate_r3` 의 NEG 검사 (L2632) 가 계산 안 한 `NEG = None` 을 실패로 읽음 · 파생 결측 칸 (None) 이 그대로 `c_rules_eval` 로 감 (L2645) · S7 칸 (L2612) [원자료 대조] | 받아들임 — 등록 '먼저 가르기' 3 ("그 원인으로 비거나 잘린 관문 칸 (예: PINCH 이탈 팔의 C · NEG 칸) 은 '계산 불능 · 원인' 으로 적고") · NEG 를 실패로 적으면 W_ad = 0 음성 대조가 실패했다는 거짓 보고 [추론] |
| **R3T-P201** | T201 (P2) | — | P2 | **배포본 ↔ 리포 재생 참조 차이** — README §5 대로 18 파일 코드 묶음 (배포본) 과 고정 리포에서 같은 회수본 검증: 배포본 rc 0 · 리포 rc 2 (`summary_field:replay` 만) · 둘 다 RECORD_ONLY · PASS | 같음 — Codex `q5_relay.txt` 바이트 같음 | 받아들임 · **같이 고침 권고** — 판정은 같지만 실제 회수 9 단계 (리포 `--verify-out`) 가 참조 차이만으로 늘 rc 2 로 멈추는 길 [추론 · 같은 꼴] |
| **R3T-P202** | T202 (P2) | P2-06 (P2) | P2 | **변이 생존 = 시험 구멍** — S9 네 쌍 AND 에서 s202 만 뺀 변이가 가벼운 시험 통과 (Codex) · 변이 목록 밖 N01 (S10 0.05/1.5 → 0.0333) · N02 (재생 TECH 승격 해제) · **N03 (NEG 조건 전체 = 참)** · N04 (`n_pinched_dwell_end < 1` 해제) · N05 (`I_pinch < 0` 해제) · N06 (`_FAIL_L_IF_FINITE` 해제) · N07 (`do_rerun` 핀 가드 해제) 가 모두 생존 (agy) | 같음 — Codex C11 · agy A1 §5 (표적 시험) 바이트 같음 · A3 = 가벼운 시험 (test_51 뺌) 에서 N01–N07 **7/7 생존** | 받아들임 · 같이 고침 (시험 · 변이 표만 · 주판정 무관) |
| **R3T-P203** | T203 (P2) | (지적 없음 · Q3 (i) = "합당") | P2 | **'잠긴 코어' 열거** — 등록 = 3A · 3B · pilot · r2 · 구현 = 동결 런타임 Python 15 개 · 12c NaN 두 번 모두 동결 재료 갱신 모듈 (`scripts/dem_suyoung_sf2d_dev.py`) 의 PINCH 중 ValueError · 해석은 합리적 (Codex) · 합당 (agy) · 문면 동치 미확인 · 시험 기대값이 구현 목록 (test_11 독립성 약함) | 같음 — Codex `smoke.txt` 바이트 같음 · L184 [원자료 대조] | 부분 — 해석 유지 제안 (§5 Q4 · 두 창 모두 반대 안 함) · README + 독립 목록 시험 |
| **R3T-P204** | — | P2-02 (P2) | P2 | **정상 복구를 정식 묶음이 거부** — R9 시도 1 = OOM 무영수증 (실행 기록 STARTED + 회계 OUT_OF_MEMORY) · 시도 2 = 정상 → `3B0_R3_PASS` · `--verify-out` rc 0 인데 `make_bundle(partial=False)` rc 2 (`incomplete:…S404`) | 같음 — agy A1 `P2-02` 바이트 같음 · L3010–3013 (모든 시도에 영수증 · 실행 기록 요구) [원자료 대조] | 받아들임 · 같이 고침 (R3T-P110 과 같은 함수) |
| **R3T-P205** | — | P2-04 (P2) | P2 (agy) · 부류가 바뀌는 꼴이라 Codex T103 기준이면 P1 — 본 세션 결정 | **0 걸음 조기 중단의 e_scale** — 12c `run_smoke(limit_s = 0)` = 0 걸음 TIME_LIMIT · `e_scale_status = NOT_READ` → `CROSSCHECK:e_scale_matches_ledger` → TECH_TOOL (기대 TECH_RESOURCE) · 0 걸음 걸음 전 `DOMAIN_EXIT_PINCH` 도 같은 길 (agy 서술 · 출력엔 TIME_LIMIT 만) | 같음 — agy A1 `P2-04` 바이트 같음 · L1951–1952 · L1626 [원자료 대조] | 받아들임 · 같이 고침 |
| **R3T-P301** | T301 (P3) | — | P3 | test_42 의 tar 풀기 필터 미명시 → 3.12 에서 `DeprecationWarning` (3.14 기본값 변화 예고) | 다름 (환경) — 3.11 에서는 경고 없음 (C7 · C9) | 받아들임 · 같이 고침 (`filter="data"` 명시) |
| **R3T-P302** | — | P3-01 (P3) | P3 | 실행기가 드라이버를 `-I` 없이 부름 (`--check` · `--read-probe` · `--dry-bench` · `--rerun-check` · `--make-bundle`) · 잡 번호를 `tr -cd '0-9'` 로 읽어 다중 클러스터 `--parsable` 출력 (`번호;클러스터`) 이면 숫자가 붙을 위험 | 같음 [원자료 대조 · 실행기 L319 · L347 · L349 · L423 · L495 · L624 · L627 · status 의 `tr -cd '0-9'`] · 다중 클러스터 출력 꼴은 [미확인] | 받아들임 · 같이 고침 |

- **번호 없는 관찰** (기록만): Codex Q2 — `make_summary` 안 예외 주입 때 이전 요약이 사라짐 (선삭제 → 재게시 공백) = 설계 의도 (실패 경로에 옛 PASS 가 남지 않게 · README §2) · 작업자 단계 중단 때 무공백 게시 보장 = [미확인] (두 창 모두 미확인).  Codex Q6 — 변이마다 전 시험을 돌리지 않음 · M20 오류 종료 · R05 생성기 거부.  agy Q6 · Codex Q6 — 시험 고침 7 · 변이 보강 5 · test_44 는 두 창 모두 '정당한 교정' (도구를 숨기려 시험을 굽힌 정황 없음) · Codex 는 test_11 의 독립성 약화를 따로 적음 (→ R3T-P203).
- **두 창의 겹침 · 갈림 요약**: 같은 결함을 둘 다 낸 것 = 8 묶음 (P1 일곱 = P101 · P102 · P105 · P106 · P107 · P108 · P110 · P2 하나 = P202) · Codex 만 = 7 (P103 · P104 · P109 · P111 · P201 · P203 · P301) · agy 만 = 5 (P112 · P113 · P204 · P205 · P302) · 합 20 = P1 13 · P2 5 · P3 2.  Codex 15 개 · agy 12 개가 모두 한 묶음에 들어갔다 (agy P2-05 는 ③ → P106 · ① ② ④ → P107 · agy P3-02 는 앞쪽 → P105 · 뒤쪽 → P113 으로 나눔).  등급이 갈린 다섯 (P105 · P106 · P107 · P108 · P110) 은 모두 Codex 의 P1 을 따른다 — 이유 = 그 반례가 팔 부류 · 판정 · 발사 · 열람 경계를 바꾼다.

### 2-2. R3T-P111 (T111) — '발사 전 s404 MPM 0 걸음' 문장 자리

| 파일 · 행 | 원문 (요지) | 처분 |
|---|---|---|
| `docs/reviews/rebuttal_coat3b0r3_tool_recheck_request_20261216.md` L6 | "관문 시드 s404 MPM 걸음 0." | **정정 표지 붙임** (커밋 `f8b5a0483` · 원문 그대로 · 바로 뒤에 "⚠ 정정 12-16 (Codex T111 · 원문은 그대로 둠) — 등록 9 팔 본 런 0 건. 공식 시험 `test_51` 은 s404 7 팔에도 팔당 5 걸음의 축소 단계를 실행했다 (시험 1 회당 합 35 걸음 · 결과 판정에 쓰지 않음). 발사용 사전 측정 시드 = s202.") |
| `docs/reviews/coating_stage3b0_r3_run_20261216/README.md` L6 ('지위') | "이 컨테이너에서 돈 MPM 은 연기 시험 (…) 뿐 … 관문 시드 s404 는 기하 검사만 (MPM 걸음 0)." | **정정 표지 붙임** (같은 커밋 · 연기 목록에서 test_51 의 등록 팔 축소 단계가 빠졌던 것도 적음) |
| 같은 README L58 (§4 probe) | "시드 s202 (s404 는 발사 전 MPM 0)" | **정정 표지 붙임** (같은 커밋) |
| `scripts/test_coating_mpm_stage3b0_r3.py` L10–L11 (머리 docstring) | "the s404 arms are never stepped" | **이번에 안 고침** — 시험은 v2 시험 먼저 커밋에서만 바꾼다 (그때 같은 꼴 정정 표지 + test_51 고침) |
| `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` L3 · L187 · L415 · L501 | 발사 전 s404 MPM 걸음 0 (기하 검사만) · probe 에 쓰지 않음 · 기하 기록만 | **안 고침** — 비준 문면 · sha256 핀 (시험 `test_50` · `e75a0ef7306e…`) · 이 표 + 본 세션 SELF 가 정정을 대신 · 문구의 범위 = 1저자 (§5 Q1) |
| `docs/reviews/agy_review_coat3b0r3_tool_recheck_20261216.md` L10 | "등록 팔 9개 미실행 (s404 MPM 걸음 0)" | **안 고침** — 받은 판정문 (바이트 그대로) · 이 표에만 적음 |

- 등록 L130 (기하 검사 적용 · MPM 걸음 0) · L141 ('코팅 경로에서 계산된 적 없음' 의 검색 근거) 은 그 날짜의 검사 · 검색 기록이고 그때는 참이었다 (r3 도구 · 시험이 생기기 전) [추론] → 정정 대상 아님.  요청서 L62 · 도구 도움말의 `--check` · `--geom-check` 'MPM 걸음 0' 은 그 명령 자체의 걸음 수라 참 [원자료 대조].

### 2-3. s404 짧은 적분 이력 (R3T-P111 · 기록)

- 매 실행 = s404 7 팔 × 팔당 5 걸음 (PINCH 2 · DWELL 1 · RELEASE 1 · HOLD_FREE 1 · 등록 격자 18 · 24 · 36 · 48c) = **35 걸음** · 로그에 관문 값 없음 (`test_51` 이 단언) · 요약은 시험 임시 폴더 (끝나면 지워짐) · `--verify-out` 이 축소 영수증을 등록 밖으로 거부 (rc 2) [원자료 대조 · `trace51.txt`].
- 실행 횟수 — **적어도 12 회** [추론 · 아래 기록에서 셈]: 요청자 (본 세션) ≥ 2 (README §7 · 요청서 §3 에 도구 뒤 가벼운 시험 통과가 두 번 적힘 · 정확한 횟수 기록 없음 [미확인]) · Codex = 2 (명령록의 가벼운 시험 1 + `mutant.py` 의 사본 가벼운 시험 1) · agy ≥ 8 (명령 4 = 가벼운 시험 1 · 명령 7 = 새 변이 7 개 각각 가벼운 52 개) · 이 반입 재현 = 0.
- 변이 실행기 (49 개) 와 agy 스크립트 (A1) 는 test_51 을 돌리지 않는다 — 변이 표 · agy §5 의 시험 이름에 없다 [직접 재현 · 변이 표를 AST 로 셈 · 원자료 대조].
- 등록 본 런 = 0 · 계산 서버 · 잡 = 0 · s404 결과로 시드를 고른 근거는 없다 (Codex T111 · 우리도 같은 판단 [추론]).

## 3. 원장 제안 (본 세션이 적는다 · ID 꼴 `^[A-Z][A-Z0-9]{0,4}-[A-Za-z0-9]{1,4}$` · `R3T` = 이번 회차 접두 · 원장에 지금 없음)

| ID 제안 | 등급 | external_id 제안 | 제목 (짧게) | 상태 |
|---|---|---|---|---|
| `R3T-P101` | P1 | T101 (Codex) · COAT3B0R3-TOOL-P1-04 (agy) | 파생 결측 면제가 평균 창 · 단계 · 하위 경로 밖까지 넘침 (형 오류 · 키 누락 포함) | open |
| `R3T-P102` | P1 | T102 (Codex) · COAT3B0R3-TOOL-P1-03 (agy) | 음수 · 불가능한 관측 카운터 · 줄 잘림 수 · 최대 위치 null 을 받아들임 | open |
| `R3T-P103` | P1 | T103 (Codex) | KE 프레임 읽기 예외 무집계 · 보조 KE MemoryError 가 TECH_TOOL 로 올라감 | open |
| `R3T-P104` | P1 | T104 (Codex) | 후처리 예외를 공존하는 비유한의 파생으로 귀속 (원인 대조 없음) | open |
| `R3T-P105` | P1 | T105 (Codex) · COAT3B0R3-TOOL-P3-02 앞쪽 (agy) | 실행 기록 ↔ 영수증의 신원 · 표지 · 열쇠 · 원인 · 코드 지문 모순을 받아들임 | open |
| `R3T-P106` | P1 | T106 (Codex) · COAT3B0R3-TOOL-P2-05 ③ (agy) | 증거가 빠진 반복을 FAIL 로 · 완전한 실행 기록 예외 반복은 FAIL 로 못 봄 | open |
| `R3T-P107` | P1 | T107 (Codex) · COAT3B0R3-TOOL-P2-05 ① ② ④ (agy) | 시도 · 핀 · 환경 열을 묶음 전체로 안 봄 (한 팔 교체 PASS · 아홉 팔 교체 거부 · 옛 핀 FAIL 뒤 새 핀 · 시도 번호 교착) | open |
| `R3T-P108` | P1 | T108 (Codex) · COAT3B0R3-TOOL-P2-01 (agy) | 사전 측정 기록을 다른 발사 조건에 재사용 · rerun 검사 생략 | open |
| `R3T-P109` | P1 | T109 (Codex) | 실패한 회계 조회의 부분 출력으로 TECH_RESOURCE · 재시도 제출 | open |
| `R3T-P110` | P1 | T110 (Codex) · COAT3B0R3-TOOL-P2-03 (agy) | 정식 묶음 · 요약 검증이 미등록 폴더 · TECH 칸 경계를 보존 안 함 | open |
| `R3T-P111` | P1 | T111 (Codex) | 공식 시험 test_51 이 s404 7 팔을 팔당 5 걸음 적분 — '발사 전 s404 MPM 0' 기록과 어긋남 | open (기록 정정 표지 = `f8b5a0483` · 시험 · 등록 처분 = v2 · Q1) |
| `R3T-P112` | P1 | COAT3B0R3-TOOL-P1-01 (agy) | 필수 키 누락 (`min_j_bn` · `min_am_jn_node*`) 이 공허한 참으로 FAIL | open |
| `R3T-P113` | P1 | COAT3B0R3-TOOL-P1-02 (agy) · COAT3B0R3-TOOL-P3-02 뒤쪽 (agy) | 조기 이탈 · 결정론적 L FAIL 뒤 NEG · C 거짓 실패 사유 · `gate_L` 모순 · S7 '계산 불능' 아님 | open |
| `R3T-P201` | P2 | T201 (Codex) | 배포본 ↔ 리포 재생 참조 차이로 리포 `--verify-out` rc 2 | open |
| `R3T-P202` | P2 | T202 (Codex) · COAT3B0R3-TOOL-P2-06 (agy) | 변이 생존 = 시험 구멍 (S9 AND · N01–N07) | open |
| `R3T-P203` | P2 | T203 (Codex) | '잠긴 코어' 등록 열거 넷 ↔ 도구 15 의 문면 동치 미확인 · 시험 기대값 = 구현 목록 | open |
| `R3T-P204` | P2 | COAT3B0R3-TOOL-P2-02 (agy) | 정상 복구 (OOM 무영수증 시도 1 + 시도 2 OK) 를 정식 묶음이 거부 | open |
| `R3T-P205` | P2 (본 세션이 P1 로 올릴지 결정) | COAT3B0R3-TOOL-P2-04 (agy) | 0 걸음 조기 중단의 e_scale NOT_READ → TECH_TOOL (기대 TECH_RESOURCE) | open |
| `R3T-P301` | P3 | T301 (Codex) | test_42 tar 풀기 필터 미명시 (3.12 경고) | open |
| `R3T-P302` | P3 | COAT3B0R3-TOOL-P3-01 (agy) | 실행기가 드라이버를 `-I` 없이 부름 · 다중 클러스터 잡 번호 파싱 | open |

- 지난 항목 = §1 (`R3WC-P201` · `R3VA-P201` 재개방 · `R3VA-P302` verified 제안 · `R3VA-P301` · `R3WA-P301` · `R3WA-P302` = `claimed_fixed` 유지 + agy 닫힘 표지 · `SELF-241` open 유지).
- **SELF (새 · 번호는 본 세션)** — 제목 제안: "코팅 r3 README · 요청서 · 시험 머리가 '발사 전 s404 MPM 0 걸음' 으로 적었으나 공식 시험 test_51 이 s404 7 팔을 팔당 5 걸음 축소 단계로 적분 (시험 1 회당 35 걸음 · 적어도 12 회 · 등록 본 런 0) — 우리 기록 결함 (Codex T111)" · 원장 최댓값은 지금 `SELF-245` [직접 재현 · 원장 읽기만].

## 4. 도구 v2 계획 요약

- 계획 = `docs/reviews/coating_stage3b0_r3_tool_v2_plan_20261216.md` (초안 · 1저자 비준 전).  범위 = 위 P1 13 · P2 5 · P3 2 + 재개방 둘 · 한 판 (시험 먼저 → 도구 · 실행기 · 생성기 · 블록 · README → 변이 4 회차 (N01–N07 · S9 넷 · 새 검사마다 하나) → 내부 사전 공격 → **Codex 한 창 좁은 재확인**).
- 바꾸지 않는 것 = 비준 등록 문면 · 문턱 · 정의 · 팔 9 · 시드 · dt 비트 · 걸음 · 동결 자산 · 판정 우선순위 · 이름.  고침이 바꾸는 판정 경로는 모두 등록 §4-3 · §6-4 문면의 구현이다 [추론 · 계획 §6 표 · §5 Q3 로 확인].
- T108–T110 (묶음 R3T-P108 · P109 · P110 · P201 · P204) 의 재확인 = 같은 가짜 큐로 **배포본 (코드 묶음 풀기) → 회수 (영수증 묶음) → 고정 리포 (`--verify-out` · `--evaluate-only`)** 순서를 시험 하나로 끝까지 돌려 "완료 묶음은 복원 뒤에도 부류와 값 공개 범위가 같다" 를 단언 (계획 §3).
- s404: v2 부터 시험은 s404 를 적분하지 않는다 (test_51 = 등록 팔 9 배선은 무적분 대역 · 실제 짧은 적분은 대조 시드 R7 s202 · R8 s101 만 · s404 적분 가드) · 지난 이력은 그대로 기록 (§2-3).

## 5. 사용자가 정할 것 (같은 표 = 계획 §8)

**[코팅 Stage 3B-0 r3 도구]**

| Q | 질문 | 권고 (한 줄) | 틀리면 무엇이 깨지나 (한 줄) |
|---|---|---|---|
| **Q1** | 등록 '발사 전 s404 MPM 0 걸음' 을 어디까지로 읽나 (R3T-P111) | s404 그대로 · '등록 본 런 · probe 기준 0 걸음' 으로 읽고, 시험의 축소 적분 이력 (회당 35 걸음 · 적어도 12 회 · 값 안 찍힘 · 축소 영수증 거부 · 등록 본 런 0) 은 대조표 · SELF 에 적는다 · v2 부터 시험은 s404 를 적분하지 않음 · 등록 문면은 안 고침 | 1저자가 이 적분이 '결과 전 시드' 라는 근거를 흔든다고 보면, 관문 시드를 바꾸는 새 사후 개정 (등록 v0.5 · 새 기하 검사 · 재확인) 없이 발사하면 결과 전 시험의 뜻을 잃는다 |
| **Q2** | v2 범위 | P1 13 + P2 5 + P3 2 를 한 판 (시험 먼저) 으로 · R3T-P203 = README + 독립 목록 시험 · R3T-P205 는 P1 로 올려 같이 (부류가 바뀌는 꼴) | P1 만 고치면 리포 `--verify-out` 이 회수 9 단계에서 늘 멈추는 길 (P201) · 정상 복구 묶음 거부 (P204) · 살아남는 변이 (P202) 가 발사 뒤에 드러나고, 나눠 고치면 재확인 회차가 는다 |
| **Q3** | 고침이 바꾸는 판정 경로 (계획 §6 표) 를 등록 §4-3 · §6-4 문면의 구현으로 보고 등록 개정 (사후 개정 표지) 없이 가나 | 예 — 문턱 · 정의 · 팔 · 시드 · dt · 걸음 · 우선순위 무변경 · 바뀌는 것은 등록이 이미 적은 TECH ↔ FAIL 가르기 · '계산 불능' 표기 · 열람 경계의 구현 (불가능한 계수 = TECH_TOOL · 옛 핀 FAIL 은 새 핀 판으로 덮지 않음 포함) | 등록 개정이 필요했다고 나중에 보면 결과 뒤 '판정 규칙이 바뀌었다' 는 반론에 답이 없다 (지금은 결과 전이라 개정해도 값 무관) |
| **Q4** | '잠긴 코어' 를 동결 런타임 15 개 (등록 열거 넷 + 그 넷이 부르는 동결 모듈) 로 읽는 것을 결과 전에 확정하나 (R3T-P203) | 예 — Codex '합리적' · agy '합당' · 걸음 도중 동결 재료 갱신 ValueError = TECH_ARM · README 와 독립 목록 시험에 적음 | 넷만으로 읽어야 했다면 재료 모듈의 걸음 도중 예외는 TECH_TOOL (도구 고침 · FAIL 로 안 감) 이어야 하고, 결과 뒤 바꾸면 사후 개정이 된다 |
| **Q5** | 아홉 팔 환경 교체 판정 (R3T-P107) 을 v2 에서 구현하나 | 최소 구현 — 아홉 팔 모두 같은 새 완전 열쇠 · 같은 사유 · 같은 핀의 시도 2 일 때만 새 판으로 판정 (첫 판 sha256 보존) · 한 팔만 = TECH_TOOL · 승인은 실행기 확인 인자 꼴 (승인 자체는 코드가 못 봄) | 구현하면 표면이 늘어 재확인 반례가 더 나올 수 있고, 막아 두면 서버 판이 바뀐 때 r3 가 도구 고침 회차 (새 핀 · 재확인) 를 한 번 더 거친다 |
| **Q6** | 지난 항목 처리와 재확인 꼴 | `R3VA-P302` = verified (두 창 직접 재현) · `R3VA-P301` · `R3WA-P301` · `R3WA-P302` = `claimed_fixed` 유지 + agy 닫힘 표지 → v2 Codex 재확인에서 닫기 · `R3WC-P201` · `R3VA-P201` 재개방 · 재확인 = Codex 한 창 좁은 범위 (같은 요청서 꼴 · 두 창 증거 프로브의 '기대 = 실제' 가 1 차 기준) · 보내기 전 내부 사전 공격 한 번 (독립 조수 · diff 만) | agy 가 없는데 agy 닫힘 셋을 아무도 다시 안 보면 `claimed_fixed` 로 남은 채 발사하고, 재확인을 건너뛰면 이번 꼴 (판정 · 부류 · 재시도 권한 · 발사 · 열람 경계가 바뀜) 의 반례가 남은 채 등록 런 판정이 난다 |

- **본 세션 원장 처리 (12-16)** — 새 R3T 20 = open (R3T-P205 = P2 로 적고 P1 올림은 Q2 결정 뒤) · `R3WC-P201` · `R3VA-P201` = 재개방 · `R3VA-P302` 는 Q6 권고 (verified) 와 달리 **claimed_fixed 유지** (원장 규칙: agy 닫힘 = claimed_fixed · Codex Q2 의 같은 동작 재현은 메모로만 · v2 Codex 재확인에서 verified 로) · `R3VA-P301` · `R3WA-P301` · `R3WA-P302` = claimed_fixed 유지 + agy 닫힘 메모 · `SELF-241` open 유지 + T109 메모 · 새 `SELF-246` (T111 기록 결함 · P2 · open).
