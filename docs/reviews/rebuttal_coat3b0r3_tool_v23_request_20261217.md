# 구현 재확인 요청 (Codex 한 창) — 코팅 Stage 3B-0 r3 도구 v2.3 (COAT3B0R3-TOOL-V23-1217)

- **리뷰 핀** = 이 요청서를 담은 커밋 — sha 는 프롬프트에 적음 (가지 `claude/sdcp-dem-manuscript-si-pqwtv8` = 지금의 Claude 작업 가지 · 서브 세션).  프롬프트의 `<PIN>` 은 Claude 가 채워 드린다.
- **요청 ID** = COAT3B0R3-TOOL-V23-1217 · **반박 창 = Codex 한 창** (1저자 12-16 *"agy 토큰이 없어서 다음부터는 codex만 반박할거야"*) · agy 창이 없으므로 지난 회차의 agy 몫 지적도 이번에는 Codex 가 함께 본다 (Q1).
- **지난 Codex 회차** = COAT3B0R3-TOOL-RECHECK-1216 (리뷰 핀 `ce67ef778` · 도구 v1 sha256 `561f5b62…` · 판정 HOLD = `docs/reviews/codex_review_coat3b0r3_tool_recheck_20261216.md` · 같은 회차 agy = `docs/reviews/agy_review_coat3b0r3_tool_recheck_20261216.md` · 두 창 대조표 = `docs/reviews/rebuttal_compare_coat3b0r3_tool_20261216.md` · 원장 묶음 `R3T-…`).
- **그 뒤 만든 것** (모두 시험 먼저 · 등록 문면 · 동결 자산 0 줄): v2 (12-16 · `R3T-…` 처분) → v2.1 (12-17 · 독립 사전 공격 `R3PA-…` 처분) → v2.2 (12-17 · v2.1 독립 재확인 `R3RC-…` 처분) → v2.3 (12-17 · v2.2 독립 재확인 `R3R2-…` 처분) → v2.3 독립 재확인 (12-17 · 새 원장 `R3R3-…` · 고치지 않음 = 이 판정과 함께 v2.4).  독립 사전 공격 · 재확인 = 고친 사람과 다른 조수 (Codex 아님 · agy 아님).
- **도구 커밋 (바뀐 판정 코드)**: v2 `5e49b91a4` · v2.1 `1a4ef53de` · `3d6520172` · v2.2 `baaaf1084` · `cc10deca2` · `4b64ccce4` · v2.3 `c473c8820`.  시험 · 기록 커밋은 README §12 – §15 머리.
- **지금 상황**: 등록 런 0 건 · 계산 서버 접속 0 · 실제 제출 0 (가짜 Slurm 만) · 관문 시드 s404 MPM 적분 0 (v2 부터 `test_51` 도 적분 0 · README §12-4).  이 재확인 → v2.4 → r2 HOLD 봉인 확인 (등록 Q13) → 발사 전 점검 (서버 s404 기하 재현 · 사전 측정) → 1저자 발사 승인 (등록 §4-4).
- **표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` · 등록 `coating_stage3b0_r3_7disk_baseline_20261216_v1` · study scope `STAGE3B0_R3_7DISK_BASELINE_NU_FIXED_C2` · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정" · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)".
- **설명서** = `docs/reviews/coating_stage3b0_r3_run_20261216/README.md` — 판마다 절 하나 (§12 v2 · §13 v2.1 · §14 v2.2 · §15 v2.3).  절마다 `-1` 표 = 고친 것 ↔ 등록 근거 ↔ 자리 ↔ 닫은 시험 · `-2` 표 = 판정 경로가 바뀌는 곳 (반례 다시 돌리기) · 남긴 것 = §12-8 · §13-6 · §14-5 · §15-5 · 지문 = §15-7.  이 요청서는 그 표를 베끼지 않고 가리킨다.
- **등록** = `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` (v0.4 · 1저자 12-16 비준 · sha256 `e75a0ef7…` · `test_50` 이 지킨다).

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 지난 회차 지적 (`R3T-P101` – `P113` · `P201` – `P205` · `P301` · `P302` = Codex T101 – T111 · T201 – T203 · T301 + agy 몫) 이 v2.3 에서 구현 · 시험으로 닫혔는가 (닫힘 · 부분 · 열림) | 등록 문면 (비준됨 · 바꾸지 않는다 · 문면의 새 결함은 적되 HOLD 사유는 '구현이 문면과 다름' 이 아니면 P2 이하) |
| v2 → v2.3 이 바꾼 판정 경로 (README §12-2 · §13-2 · §14-2 · §15-2) 가 새 결함을 만들었는가 — 정직한 흐름 막기 · 모순 받아들이기 | 등록 런 · 발사 · 서버 기하 재현 · 사전 측정 값 (발사 전 점검 몫) |
| 독립 재확인이 claimed_fixed 로 둔 항목 (`R3PA-…` · `R3RC-…` · `R3R2-…` · `R3R3-P302`) 의 닫힘 | r2 판정 (`3B0_R2_HOLD` 그대로) · C-0 진단 (`verdict: null`) |
| 알려진 한계로 둔 것의 등급 · 처분 (§2 · Q3 · Q4) · 등록 해석 (a) · (c) · (e) (Q5) | 원장 상태 바꾸기 · 진행 기록 · CLAUDE.md (본 세션 몫) |
| v2.4 뒤 필요한 재확인 범위 · 발사 전 점검에서 볼 것 (Q7) | W1H 파일 (`scripts/suyoung_3d_wave1h.py` · `scripts/test_suyoung_3d_wave1h.py` · `docs/data/suyoung_3d_wave1h_12c14c_20261217/`) — 같은 diff 범위에 있으나 다른 트랙 |

## 1. 지적 → 고친 자리 (가리킴)

| 묶음 (원장) | 어디서 나왔나 | 처분 판 | 고친 것 ↔ 자리 ↔ 시험 |
|---|---|---|---|
| `R3T-P101` – `P113` · `P201` – `P205` · `P301` · `P302` (P1 14 · P2 4 · P3 2 · 모두 claimed_fixed) | 지난 회차 두 창 (Codex · agy) | v2 (`5e49b91a4` · 변이 보강 `dc7c6889d`) | README §12-1 · 대조표 `docs/reviews/rebuttal_compare_coat3b0r3_tool_20261216.md` · 고침 계획 `docs/reviews/coating_stage3b0_r3_tool_v2_plan_20261216.md` |
| `R3PA-P101` … `P306` (P1 1 · P2 2 · P3 6) | v2 독립 사전 공격 `docs/reviews/coating_stage3b0_r3_v2_preattack_20261217/REPORT.md` | v2.1 (`1a4ef53de` · `3d6520172`) | README §13-1 · 고치지 않은 셋 = §13-6 |
| `R3RC-P101` … `P306` (N1 – N7 · P1 1 · P2 1 · P3 6) | v2.1 독립 재확인 `docs/reviews/coating_stage3b0_r3_run_20261216/v21/recheck_20261217/REPORT.md` | v2.2 (`baaaf1084` · `cc10deca2` · `4b64ccce4`) | README §14-1 · 고치지 않은 것 = §14-5 |
| `R3R2-P201` · `P202` · `P203` · `P301` (RC2-01 – 04 · P2 3 · P3 1) | v2.2 독립 재확인 `docs/reviews/coating_stage3b0_r3_run_20261216/v22/recheck_20261217/REPORT.md` | v2.3 (`c473c8820`) | README §15-1 · `P203` = 고치지 않음 (§15-5 1) |
| `R3R3-P201` · `P301` · `P302` (RC3-01 · 02 · 04) + RC3-03 = `R3FX-P301` | v2.3 독립 재확인 `docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_20261217/REPORT.md` (반입 기록 = 같은 폴더 `README.md`) | `P302` = 기록만 고침 · `P201` · `P301` = v2.4 (이 판정과 함께) | §2 · Q3 |

- 원장 = `docs/reviews/findings.json` (위 접두어로 찾는다 · 항목마다 `note` 에 판마다 처분 · 재확인 결과).
- 열린 P1 둘 (`R3PA-P101` · `R3RC-P101`) = 이름 붙은 반례는 닫힘 (원장 `note` · 재확인 대조) · 남은 칸 = `R3R2-P202` (v2.3 에서 안전한 두 규칙) · `R3R2-P203` (알려진 한계) — '닫힘 확인 = Codex 한 창' 으로 열어 둠 (Q4).

## 2. 남긴 것 (알려진 한계 · 처분)

| 항목 (원장 · 등급 · 상태) | 요지 | 요청자 처분 |
|---|---|---|
| `R3R3-P201` (P2 · open) | v2.3 신호 면제가 예외 형 (`TerminationSignal` · `KeyboardInterrupt`) 과 코어 결과 없음만 본다 — 정직 실행이 낼 수 없는 신호 영수증 (PRE_STEP + 호출 수 61645 · 자리 어긋남 · 호출 수 없음 · −1 · 10^13 · 위조) 도 v2.2 TECH_TOOL → v2.3 TECH_RESOURCE · `RERUN_ONCE` | 조수 등급 P3 · 세션 P2 (등록 L350 단계를 건너뜀 · 틀린 숫자는 통과 안 함 · 다시 돌린 시도 2 는 제 영수증으로 판정) · v2.4 에서 좁힘 (Q3) |
| `R3R3-P301` (P3 · open) | 신호 시험 (test_89 – 91) 이 모두 PRE_STEP 꼴 · IN_STEP 만 면제를 끄는 변이 M55 가 가벼운 95 에서 동작상 살아남음 | v2.4 같은 묶음 |
| `R3R2-P203` (P2 · open) | 원인 기록 없이 합만 비유한 → TECH-팔 → 두 판 결정론 FAIL | 알려진 한계 (README §15-5 1 · 거꾸로 규칙은 기록 상한 뒤 정직 팔을 거부할 수 있음 [추정]) · Q4 |
| `R3FX-P301` (P3 · open) | PINCH 두 목록 끊김 (`pinch_dts` · `pinch_ps` append 사이 신호) → 호출 2 에서 조용히 틀린 I_pinch · 호출 3 에서 `ValueError` | 범위 밖 · 알려진 한계 (README §15-5 2 · 탐침 `docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_rerun/probe/p5_pinch_lists_cut.py`) · Q4 |
| `R3PA-P302` · `P304` · `P305` · `R3RC-P301` · `P305` · `P306` (P3 · open) | 반복 동일성 = 첫 기록 하나 · 버린 수 합 · 변이 X03 · X17 · X18 · `on_step` 첫머리 MemoryError · 허락 열쇠 4 칸 ↔ FAIL 열쇠 6 칸 · 코어 반환 뒤 r2 예외 | 알려진 한계 (README §13-6 · §14-5) |
| 변이 생존 Z13 (7 · 8 회차) · M20 (v2.2 재확인 목록) | 같은 동작 (README §14-4 · §15-4) | 그대로 |
| 무거운 `test_39` · 동결 r2 회귀 | `test_39` = v2.1 뒤 안 돌림 · r2 회귀 = v2 뒤 안 돌림 (v2.2 · v2.3 은 관측기 · 감싸개 · 워커 무변경 [추론 · AST] · r2 코어 blob 같음) | [미확인] — 돌리면 기록 |
| 환경 | 시험 = Python 3.13.18 · NumPy 2.5.3 (v2.1 부터) · v1 · v2 = 3.11.18 · 2.4.6 · 서버 (r2 · C-0) = 3.10.20 · 1.26.4 | 서버 재현 = 발사 전 점검 몫 |

## 3. 요청자가 돌린 것 (요청자 보고 · 이 컨테이너 · 새 등록 런 0)

| 판 | 시험 (가벼운 · `S3R3_SKIP_HEAVY=1`) | 무거운 · 회귀 | 변이 | 기록 |
|---|---|---|---|---|
| v2 | 71 = 70 통과 + `test_39` 건너뜀 | `test_39` 통과 312.8 s · r2 회귀 11 / 11 | 5 회차 128 / 128 | README §12-5 · §12-6 |
| v2.1 | 79 = 78 + 건너뜀 1 | `test_39` 통과 239.2 s (한 번) | 6 회차 165 / 165 | README §13-3 · §13-5 · §13-7 |
| v2.2 | 89 = 88 + 건너뜀 1 | 안 돌림 | 7 회차 210 / 211 (Z13) | README §14-3 · §14-4 |
| v2.3 | 95 = 94 + 건너뜀 1 · 실패 · 오류 0 | 안 돌림 | 8 회차 242 / 243 (Z13) · v2.2 재확인 목록 M01 – M34 33 / 34 (M20) | README §15-3 · §15-4 · `docs/reviews/coating_stage3b0_r3_run_20261216/v23/checks/light_suite_v23.txt` |

- **시험 먼저**: 판마다 새 시험이 옛 판 도구에서 옳은 이유로 실패한 기록 = `docs/reviews/coating_stage3b0_r3_run_20261216/v2/tests_first_red_20261216.md` · `docs/reviews/coating_stage3b0_r3_run_20261216/v21/tests_first_red_20261217.md` · `docs/reviews/coating_stage3b0_r3_run_20261216/v22/tests_first_red_20261217.md` · `docs/reviews/coating_stage3b0_r3_run_20261216/v23/tests_first_red_20261217.md`.
- **바꾼 옛 시험** (README 판마다 이유): v2 넷 (§12-5) · v2.1 셋 (§13-3) · v2.2 여섯 함수 (기대값 그대로 · 입력을 관측기가 낼 수 있는 꼴로 · §14-3 · 그 밖에 새 `test_86` 하위 하나의 기대값을 구현 중 고침) · v2.3 0 (§15-3).
- **독립 재확인 v2.3** (12-17 · 조수 · Codex 아님): 새 결함 P1 0 · P2 0 · P3 3 + v1 부터 있던 P3 하나 (조수 등급) → 원장 `R3R3-P201` (세션 P2) · `P301` · `P302` · `R3FX-P301` (같은 것 따로 찾음).  세션 직접 재현 = 반례 하네스 셋 × 두 판 6 / 6 출력 바이트 같음 (`docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_20261217/README.md`).
- **도구 출력 (MPM 걸음 0 · 12-17 다시 잼)**: `--plan` = 3,067 B · sha256 `de21184e…` (v1 출력과 바이트 같음 — v2 = v1 · v2.1 = v2 · v2.2 = v2.1 · v2.3 = v2.2) · `--check` = `CHECK_R3_OK` · 3,437 B · `54ef8bb3…` (환경 칸 `python_version` · `numpy_version` · `env_key` 포함 → 기계마다 다름).
- **지문 (v2.3 · README §15-7)**: 도구 `376d6dc41c1770914a0709ea052033e43dd47ab347fd55fd91f0c019f3c726a3` · 실행기 md5 `e44ec1fefeee7e0d5472b6cbc3f0733a` (블록 게이트) · 블록 `cd3b9881…` · 생성기 `0899f7bc…` (v2 부터 같음) · 시험 `87742af0…` (95 개).
- **범위**: 지난 핀 `ce67ef778` 뒤 바뀐 코팅 r3 코드 = 도구 · 생성기 · 시험 · 실행기 · 블록 · 변이 하네스 (그 밖 = 실행 README · 증거 폴더 `v2/` · `v21/` · `v22/` · `v23/` · 리뷰 · 계획 문서 · 원장).  동결 3A · 3B · pilot · r2 · C-0 드라이버 · r2 · C-0 회수 원자료 · 등록 = 차이 0 (아래 명령).

## 4. 돌릴 명령 (읽기 · 짧은 연기 시험만 · 서버 없이 · 리포 루트에서)

```bash
# 범위 — 코팅 r3 판 사이 · 동결 자산 0 줄
git log --oneline ce67ef778..<PIN> -- scripts/coating_mpm_stage3b0_r3.py
git diff --stat ce67ef778 <PIN> -- scripts/coating_mpm_stage3b0_r3.py scripts/make_coating_stage3b0_r3_block.py scripts/test_coating_mpm_stage3b0_r3.py docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt
git diff --stat ce67ef778 <PIN> -- scripts/coating_mpm_stage3a.py scripts/coating_mpm_stage3b.py scripts/coating_mpm_impact_pilot.py scripts/coating_mpm_stage3b_r2.py scripts/coating_mpm_stage3b0_c0_diag.py docs/data/coating_stage3b0_r2_20261214 docs/data/coating_stage3b0_c0_diag_20261215 docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md docs/reviews/coating_stage3b0_c0_diag_20261215 docs/reviews/coating_stage3b0_r2_run_20261213   # 기대 = 빈 출력
sha256sum scripts/coating_mpm_stage3b0_r3.py docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md   # 기대 376d6dc4… · e75a0ef7…

# 도구 · 블록 (MPM 걸음 0)
python3 -I scripts/coating_mpm_stage3b0_r3.py --plan
python3 -I scripts/coating_mpm_stage3b0_r3.py --check
python3 scripts/make_coating_stage3b0_r3_block.py --check

# 시험 (가벼운 95 = 약 1 – 2 분 · 무거운 test_39 = 약 4 – 6 분 [이 컨테이너 기준])
S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3
python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3.TestR3WrapperBitEqual.test_39_wrapper_bit_equal_18_24_36_48c

# 변이 (필요한 폴더만 리포 밖 빈 임시 폴더에 복사 · 제한 자료 폴더는 복사 목록에 없음 · 243 개 약 5 분 · --only U01,U02 처럼 고를 수 있음)
python3 docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py --dest <리포 밖 빈 임시 폴더>
```

- 반례 하네스 (README §12-7 · §13-2 · §14-2 · §15-2 · 재확인 폴더 `scripts/`) 안의 `<scratch>` · 리포 밖 경로는 네 임시 폴더로 바꿔 돌린다 — 두 판 사본 만드는 법 = `docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_20261217/REPORT.md` §6 (`git archive` + `docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_rerun/paths.txt` 의 12 경로).
- 실행기 시험은 가짜 `sinfo` · `squeue` · `sbatch` · `sacct` 로 돈다 (bash 필요 · 실제 제출 없음).  `--run` 은 시험 안의 대역 워커 말고 돌리지 않는다.

## 5. 질문

| # | 질문 | 자리 |
|---|---|---|
| **Q1** | **지난 회차 지적의 닫힘** — 네 지적 (T101 – T111 · T201 – T203 · T301) 마다 닫힘 · 부분 · 열림.  agy 몫 (`R3T-P112` · `P113` · `P204` · `P205` · `P302`) 도 함께 (판정은 네 것).  특히 T101 (파생 결측 면제의 범위) · T105 (실행 기록 ↔ 영수증 모순) · T107 (시도 · 핀 · 환경 열) · T110 (정식 묶음의 열람 경계) · T111 (s404 적분 0) 이 v2.1 – v2.3 의 바뀐 경로 뒤에도 닫혀 있는가. | README §12-1 · 원장 `R3T-…` |
| **Q2** | **v2 → v2.3 이 바꾼 판정 경로** — 정직한 흐름을 막는 회귀 (TECH-자원 → TECH-도구 · 같은 핀 다시 돌리기 거부) 나 모순을 받아들이는 길 (TECH-도구여야 할 것 → TECH-팔 · 결정론 FAIL · PASS) 이 새로 생겼는가.  특히 v2.1 기록 ↔ 영수증 대조 (`NONFINITE_RECORD_CONTRADICTS_RECEIPT`) · v2.2 걸음 안 사슬 · 관측 · 커널 합 · 잎 대조 · v2.3 신호 면제와 원판별 반환 잎 두 규칙 (`RETURN_RECORD_AT_FINITE_ONLY_LEAF` · `RETURN_RECORD_AT_UNSEPARATED_DISK_LEAF`).  판정 · 부류를 뒤집는 작은 반례. | `record_receipt_problems` · `classify_attempt` · README §13-2 · §14-2 · §15-2 |
| **Q3** | **`R3R3-P201` (신호 면제가 넓음)** — 등급 (세션 P2 · 조수 P3) 이 맞는가, P1 인가.  조수가 제안한 고침 (IN_STEP ∧ `steps_done` = 호출 수 ∧ 자리 일치 · 호출 수 필수 (대신 고르기 없앰) · 단계 calls 합 ∈ {n−1, n} · 잘린 최대 = 그 단계 · `max_at_step` = 단계 시작 + `max_at_phase_step` − 1 · `core_result_raw` null) 이 정직한 신호 흐름을 막지 않는가 — README §15-5 3 (다) 의 '끊긴 때는 확인하지 않는다' (투영 도중 · 호출 수 올리기 전후) 와 맞물려 정직한 PRE_STEP 꼴이 있는가 · 빠진 조건 · 넘친 조건.  `R3R3-P301` (IN_STEP 시험 · M55) 도 같은 묶음. | README §15-1 · §15-5 3 · 재확인 보고 §3 |
| **Q4** | **알려진 한계로 둔 것** — §2 표의 등급과 '알려진 한계' 처분이 맞는가.  특히 `R3FX-P301` (PINCH 두 목록 끊김 · 호출 2 의 조용히 틀린 I_pinch 가 신호 영수증 밖에서 판정에 닿는 길이 있는가) · `R3R2-P203` (거꾸로 규칙을 두지 않은 이유).  열린 P1 둘 (`R3PA-P101` · `R3RC-P101`) 을 닫아도 되는가 (남은 칸 = `R3R2-P203`). | README §13-6 · §14-5 · §15-5 · 원장 |
| **Q5** | **등록 해석 (a) · (c) · (e)** (README §14-5 7 · §15-5 6) — (a) 다시 돌리기의 '같은 환경' = 소프트웨어 열쇠 4 칸 (CPU · 노드 차이 허용) · (c) 다른 소프트웨어 열쇠의 다시 돌리기에서 난 FAIL = 섬 (요약 `env_notes` 표지) · (e) 환경 교체와 도구 수정이 둘 다 필요한 팔 = 일 전 거부 + 안내 (`FIRST_RUN_PIN_NOT_CURRENT`) 가 등록 v0.4 §6-4 와 맞는가. | `rerun_allowed` · `env_change_allowed_now` · `resolve_suite` |
| **Q6** | **시험 · 변이** — 바꾼 옛 시험 (§3) 이 시험을 도구에 맞춰 굽혔는가 (README 이유와 diff 대조) · v2 – v2.3 의 새 검사마다 네가 만든 변이 하나 이상 · 변이 목록 밖에서 새 검사를 빼도 통과하는 곳 · 남은 사각. | README §12-5 · §13-3 · §14-3 · §15-3 · `docs/reviews/coating_stage3b0_r3_run_20261216/mutation/` |
| **Q7** | **발사로 가는 길** — 다음 = 이 판정 → v2.4 (`R3R3-P201` · `P301` + 네 지적 · 시험 먼저) → r2 HOLD 봉인 확인 (등록 Q13) → 발사 전 점검 (서버 s404 기하 재현 · 사전 측정 · `env_key_complete`) → 1저자 발사 승인.  v2.4 뒤 Codex 재확인이 다시 필요한 범위 (전부 · 바뀐 함수만 · 필요 없음) 와 발사 전 점검에서 꼭 볼 것. | README §12-8 9 · §15-5 9 |

## 6. 지킬 것

- 서버에 접속하지 않는다 · 잡을 내거나 취소하지 않는다 · 등록 팔 9 개를 돌리지 않는다 (실행기 `start` · `rerun` · `rerun-env` 는 가짜 Slurm 시험 안에서만).  새 시뮬레이션은 짧은 연기 · 작은 합성 반례만 · s404 적분 0.
- 문턱 · 정의 · 판정 · 숫자 · 팔 · 시드 · dt · 걸음을 바꾸지 않는다.  동결 자산 (잠긴 3A · 3B · pilot · r2 모듈 · r2 · C-0 실행기 · C-0 드라이버 · r2 · C-0 회수 원자료 · 기하 기록 둘 · 비준된 등록 초안) 0 바이트 무변경.
- **열지 말 것** (제한 자료 · 검색 명령 안에서 경로를 뺀다): Rint ② σ `verdict_results.json` · W_ad 23 런 ③ 판정 · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · 트랙 B 12-07 54 런 결과 `docs/data/req03_trackb_pellet_20261207/` · **Stage 2B 결과** `docs/reviews/coating_mpm_cluster_stage2b_20261203/results.md` · 같은 폴더 `results/`.
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 노드 이름 · 서버 별칭 · 개인 이름을 쓰지 않는다.
- HOLD = 보고 숫자나 판정 · 부류가 바뀌는 새 P1 만.  P2 · P3 = 알려진 한계로 적는다 (11-16 실행 우선).

## 7. 돌려받을 것

- 판정문 하나 (경로 = 아래 첫 프롬프트 · 아직 없는 파일): 맨 위 결론 (GO / 조건부 GO / HOLD) 과 그 범위 · 지난 회차 지적마다 닫힘 · 부분 · 열림 · 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값) · Q1 – Q7 답 · 고칠 곳 제안 (코드 · 시험 · README 문장) · 돌린 명령.
- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
- relay 꼴 Claude 인계 ZIP (판정문 · 증거 · 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지).

## 끝. 첫 프롬프트 (1저자가 앱에 붙여넣는 것 · relay 스킬 §5-1 + §5-2 꼴 · `<PIN>` = 이 요청서를 담은 커밋 · Claude 가 채워 드린다)

### Codex 반박 창

```
너는 1저자의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   git fetch origin claude/sdcp-dem-manuscript-si-pqwtv8
   그리고 claude/sdcp-dem-manuscript-si-pqwtv8 의 <PIN> 에서 네 가지 codex/review-coat3b0r3-tool-v23-1217 을 만든다.
2. 시작 전에 CLAUDE.md 와 .claude/skills/relay/SKILL.md 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = claude/sdcp-dem-manuscript-si-pqwtv8 (리뷰 핀 <PIN>) · 동결 가지 = claude/stoic-knuth-NObVQ (= d4c18ecea) · 최신 인계 = docs/handoff_to_subsession_20261217.md.
   이 가지들과 claude/stoic-knuth-NObVQ-backup · claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋). 결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 계산 서버 (CPU 큐 · GPU) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.

할 일 = 구현 재확인 (반박 리뷰 · Codex 한 창). 요청서 docs/reviews/rebuttal_coat3b0r3_tool_v23_request_20261217.md
(요청 ID COAT3B0R3-TOOL-V23-1217 · 리뷰 핀 = claude/sdcp-dem-manuscript-si-pqwtv8 의 <PIN>) 를 읽고,
고친 사람의 설명이 아니라 diff · 시험 출력 · 네가 직접 만든 작은 반례 · 네가 만든 변이로 판정한다.
범위 = 요청서 §0 — ① 지난 회차 (COAT3B0R3-TOOL-RECHECK-1216 · 리뷰 핀 ce67ef778) 지적 R3T-… 가 도구 v2.3 (sha256 376d6dc4…) 에서 닫혔는가 (네 지적 + agy 몫 · agy 창은 지금 없다)
② v2 → v2.3 이 바꾼 판정 경로가 새 결함을 만들었는가 (정직한 흐름 막기 · 모순 받아들이기)
③ 알려진 한계 · 등록 해석 (a) (c) (e) · R3R3-P201 고침 방향 (요청서 §2 · Q3 – Q5)
④ v2.4 뒤 필요한 재확인 범위 · 발사 전 점검에서 볼 것 (Q7).
설명서 = docs/reviews/coating_stage3b0_r3_run_20261216/README.md §12 – §15 · 등록 = docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md (v0.4 · 비준됨).
지난 회차 네 판정문 docs/reviews/codex_review_coat3b0r3_tool_recheck_20261216.md 는 배경으로 읽어도 된다.
판정문 하나 = docs/reviews/codex_review_coat3b0r3_tool_v23_20261217.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위
  - 지난 회차 지적마다 닫힘 · 부분 · 열림
  - 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값)
  - 요청서 Q1 – Q7 답 · 닫힌 항목 · 닫지 않은 것 · 네가 돌린 명령
증거는 docs/reviews/codex_coat3b0r3_tool_v23_evidence_20261217/ 에 바이트 그대로 둔다.
열지 말 것 = 요청서 §6 의 제한 자료 — 검색 명령 안에서 경로를 뺀다.
ZIP 이름 = CODEX_COAT3B0R3-TOOL-V23-1217_review.zip · 그 안 REVIEW.md 첫 줄 = [CODEX 독립 리뷰] COAT3B0R3-TOOL-V23-1217 — <판정> · 둘째 줄 = 요청: docs/reviews/rebuttal_coat3b0r3_tool_v23_request_20261217.md.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. 요청서가 정한 범위만 본다.
HOLD = 보고 숫자나 판정 · 부류가 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch <PIN>..codex/review-coat3b0r3-tool-v23-1217) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```
