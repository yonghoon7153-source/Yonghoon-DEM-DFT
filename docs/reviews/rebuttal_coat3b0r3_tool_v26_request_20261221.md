# 구현 재확인 요청 (Codex · agy 두 창 · 같은 요청서) — 코팅 Stage 3B-0 r3 도구 v2.4 – v2.6 (COAT3B0R3-TOOL-V26-1221)

- **리뷰 핀** = 이 요청서를 담은 커밋.  sha 는 프롬프트에 적는다 (가지 `claude/sdcp-dem-manuscript-si-pqwtv8` = 지금의 Claude 작업 가지 · 서브 세션).  프롬프트의 `<PIN>` 은 Claude 가 채워 드린다.
- **요청 ID** = COAT3B0R3-TOOL-V26-1221.  **반박 창 = Codex · agy 두 창에 같은 요청서** (1저자 12-21 *"그리고 agy 돌아와서 반박에 agy 써도돼"*).  두 창은 서로의 판정문을 보지 않고 쓴다.  1저자가 두 ZIP 을 함께 반입하면 Claude 가 대조표로 정리한다.
- **지난 회차** = COAT3B0R3-TOOL-V23-1217 (Codex 한 창 · 기준 `edc1aa0b2` · 도구 v2.3 sha256 `376d6dc4…`).  판정 = HOLD (`docs/reviews/codex_review_coat3b0r3_tool_v23_20261217.md` · 새 P1 6 · P2 2 · P3 1) · 증거 `docs/reviews/codex_coat3b0r3_tool_v23_evidence_20261217/`.
- **그 뒤 만든 것** (모두 시험 먼저 · 등록 문면 · 동결 자산 0 줄):
  1. v2.4 묶음 1 (12-18 → 12-20 · v2.4 계획의 A · D · F · H · G 일부)
  2. v2.4 묶음 2 (12-21 · B · C · E · G 의 기록 쪽 시험)
  3. 독립 짧은 재확인 RC4 (조수 · Codex 아님 · 새 P1 2)
  4. v2.5 (12-21 · RC4-01 · RC4-02)
  5. 독립 짧은 재확인 RC5 (조수 · 새 P1 3 + 번호 없는 P3 후보 1)
  6. v2.6 (12-21 · RC5-01 – 03 + P3 · 기록 꼴 검사 하나)
  7. 이 요청 — 1저자 12-21 18:2x *"권고대로"* = v2.6 뒤 내부 재확인 없이 두 창.
- **판정 코드가 바뀐 커밋**: 도구 v2.4 `6a0e89dad` · `a12dd87c4` · `baf3914f5` · `fbc310f89` · `b6372caf4` · `15c4e0a93` · `d72e5a2d6` · 실행기만 v2.4 `37db5ed10` (대기열 · 회계 상태를 통째로 · 정확히 읽기 · 도구 파일 무변경) · 도구 v2.5 `5da001b89` · `397e58124` · 도구 v2.6 `6f7d9692e`.  시험 · 기록 커밋은 판마다 기록의 커밋 표에 있다 (예: `59b26291f` = 묶음 2 시험 먼저).
- **판마다 기록**: v2.4 `docs/reviews/coating_stage3b0_r3_run_20261216/v24/b1_notes.md` · `docs/reviews/coating_stage3b0_r3_run_20261216/v24/b2_notes.md` · v2.5 `docs/reviews/coating_stage3b0_r3_run_20261216/v25/notes.md` · v2.6 `docs/reviews/coating_stage3b0_r3_run_20261216/v26/notes.md` · 독립 재확인 `docs/reviews/coating_stage3b0_r3_run_20261216/v24/recheck_20261221/REPORT.md` · `docs/reviews/coating_stage3b0_r3_run_20261216/v25/recheck_20261221/REPORT.md`.
- **등록** = `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` (v0.4 · 1저자 12-16 비준 · sha256 `e75a0ef7…` · 시험이 지킨다).  보충 = `docs/reviews/coating_stage3b0_r3_registration_addendum_v25_20261221.md` (1저자 12-21 Q5 · 두 문장 + 해석 3 = 한계).
- **지금 상황**: 등록 런 0 건 · 계산 서버 접속 0 · 실제 제출 0 (가짜 Slurm 만) · GPU 0.
- **표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` · 등록 `coating_stage3b0_r3_7disk_baseline_20261216_v1` · study scope `STAGE3B0_R3_7DISK_BASELINE_NU_FIXED_C2` · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정" · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)".

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| v2.3 판정 지적 (`R3V23-P101` – `P106` · `P201` · `P202` · `P301` · `Q701`) 과 같은 회차 처분 (`R3R3-P201` · `R3R3-P301` · `R3FX-P301`) 이 v2.4 – v2.6 에서 구현 · 시험으로 닫혔는가 (닫힘 · 부분 · 열림) | 등록 문면 (비준됨 · 바꾸지 않는다 · 보충 v25 의 두 문장만 Q2 에서 본다) |
| 독립 재확인 두 번의 지적 (`R3RC4-P101` · `P102` · `R3RC5-P101` – `P103` · `R3RC5-P301`) 의 닫힘 | 등록 런 · 발사 · 서버 재현 · 사전 측정 값 |
| 열린 채 남은 항목 가운데 남은 칸이 위 지적으로 옮겨 간 것 (`R3T-P107` · `P109` · `P110` · `R3PA-P202` · `P302` · `P304`) 의 처분 (§2) | r2 판정 (`3B0_R2_HOLD` 그대로) · C-0 진단 |
| v2.4 – v2.6 이 바꾼 판정 경로가 새 결함을 만들었는가 — 정직한 흐름을 막는가 (거짓 TECH) · 모순을 받아들이는가 | 원장 상태 바꾸기 · 진행 기록 · CLAUDE.md (본 세션 몫) |
| 알려진 한계의 등급 (§2 · Q3) · 서버 판 Python 에서 같게 도는가 (Q4) · 다음 단계 범위 (Q5) | 같은 diff 범위의 다른 트랙 파일 (W_ad · 수영 · 믹서) |

## 1. 지적 → 고친 자리 (원장 sha · 기록)

| 원장 항목 | 어디서 나왔나 | 고친 판 · 커밋 (원장 `claimed_fixed_sha`) | 기록 |
|---|---|---|---|
| `R3V23-P101` · `P102` (P1) | v2.3 판정 | v2.4 묶음 1 · `6a0e89dad` | v24/b1_notes.md |
| `R3V23-P201` · `P202` · `Q701` (P2) | v2.3 판정 | v2.4 묶음 1 · `a12dd87c4` | v24/b1_notes.md |
| `R3V23-P106` (P1) | v2.3 판정 | v2.4 · `37db5ed10` | v24/b1_notes.md |
| `R3V23-P103` · `P105` (P1) | v2.3 판정 | v2.4 묶음 2 · `b6372caf4` | v24/b2_notes.md |
| `R3V23-P104` (P1) | v2.3 판정 | v2.5 · `5da001b89` (+ v2.6 메모) | v25/notes.md |
| `R3V23-P301` · `R3R3-P301` (P3) | v2.3 판정 · v2.3 재확인 | v2.4 묶음 2 · `59b26291f` | v24/b2_notes.md |
| `R3R3-P201` (P1) · `R3FX-P301` (P2) | v2.3 재확인 · 판정 Q3 | v2.4 묶음 2 · `15c4e0a93` | v24/b2_notes.md |
| `R3RC4-P101` (P1) | v2.4 재확인 (RC4-01) | v2.5 `5da001b89` (이름 붙은 반례) + v2.6 `6f7d9692e` (남은 칸 = RC5-02 · RC5-01) | v25/notes.md · v26/notes.md |
| `R3RC4-P102` (P1) | v2.4 재확인 (RC4-02) | v2.5 · `397e58124` (+ v2.6 메모 = RC5-03) | v25/notes.md |
| `R3RC5-P101` · `P102` · `P103` (P1) · `R3RC5-P301` (P3) | v2.5 재확인 (RC5-01 – 03 · '관찰' P3 후보) | v2.6 · `6f7d9692e` (시험 입력 `91e34a43f`) | v26/notes.md §1 – §5 |

- 원장 = `docs/reviews/findings.json` (위 번호로 찾는다 · 항목마다 `note` 에 판마다 처분 · 재확인 결과).
- 원장의 '메모' (`R3V23-P104` · `R3T-P102` · `R3RC4-P102`) = v2.5 재확인 보고의 [해석] (RC5-01 · RC5-03 이 그 항목의 남은 칸이다) 을 받으면 v2.6 이 그 칸도 닫는다는 뜻이다 — 그 해석이 맞는지도 본다.

## 2. 남긴 것 (알려진 한계 · 열린 항목 · 처분)

| 항목 | 요지 | 요청자 처분 |
|---|---|---|
| v2.6 한정 (v26/notes.md §10 · §11) | 기록기가 쓸 수 있는 이름 (예 `ArithmeticError`) 은 정직한 이어진 원인과 가를 수 없다 · 그럴듯한 위조 판 (`3.10.1`) 은 못 막는다 · 잠기지 않은 파일의 첫 리포 함수는 이름 꼴만 · 모듈 경로는 빈 아닌 문자열인지만 · 판 글자는 대소문자까지 정확 비교 · BLAS 코어 · CPU 모델 범위 밖 · 다른 열쇠 읽는 곳 (도구 L3846 · L4148 · L4210) 은 '같음' 비교만 · 공백만 다른 두 열쇠의 사유에 칸 이름 없음 · 관측기의 다른 세는 칸 (`per_phase.<상>.calls` · `n_viol_b` 등) 은 꼴 표 밖 · 이름에 ZWNJ · ZWJ 가 붙어도 식별자로 받음 | 알려진 한계 (Q3) |
| `R3T-P107` · `P109` · `P110` (P1 · open) | v2.3 판정에서 부분 → 재개방 · 남은 칸 = `R3V23-P101` · `P102` · `P106` · `P201` (원장 note) | 그 항목들이 v2.4 에서 닫혔다면 같이 닫힘으로 볼 수 있는지 판정 |
| `R3PA-P202` (P2 · open) | 팔별 다시 돌리기의 환경 · 남은 칸 = 등록 해석 Q5 (c) · 1저자 12-18 Q2 = 허가 없이 다른 환경에서 다시 돈 단일 팔 OK · FAIL 모두 이력 위반 (v2.4 묶음 A) | 닫힘 판정 |
| `R3PA-P302` · `P304` (P2 · open) | 반복 동일성 = 첫 비유한 기록 하나 · 출처별 버림 수 (v2.4 묶음 2 E `d72e5a2d6` = 원천별 버림 수 · 첫 버림 자리를 기록만 더함 · 판정 무변경) | 닫힘 · 한계 판정 |
| `R3PA-P305` · `R3RC-P305` · `P306` · `R3WC-P301` · `P302` · `R3WA-P303` (P3 · open) | 지난 회차들의 알려진 한계 · 기록 한정 | 그대로 (새 증거가 있으면 적는다) |
| 변이 생존 | v2.4 묶음 2 마지막 = M56 · M57 (같은 뜻 · v24/b2_notes.md §6) · v2.6 = 대조 N00 만 | 그대로 |
| 환경 | 시험 · 탐침 · 변이 = 이 컨테이너 Python 3.13.18 · NumPy 2.5.3 · 계산 서버 = Python 3.10.20 · NumPy 1.26.4 (r2 회수 `docs/data/coating_stage3b0_r2_20261214/return_406840/env_host.json` 의 판 칸) · 서버에서 v2.6 을 돌린 적 없음 | Q4 |

## 3. 요청자가 돌린 것 (요청자 보고 · 이 컨테이너 · 새 등록 런 0)

| 판 | 가벼운 시험 (`S3R3_SKIP_HEAVY=1`) | 무거운 `test_39` · 동결 r2 회귀 | 변이 | 기록 |
|---|---|---|---|---|
| v2.4 묶음 1 | 106 OK (건너뜀 1) | 안 돌림 [미확인] | 마지막 35 / 35 | v24/b1_notes.md §5 · §6 |
| v2.4 묶음 2 | 116 OK (건너뜀 1) | `test_39` OK · r2 = `USER` 없이 실패 5 → `USER` 주고 다시 (기록 §5-3) | 마지막 89 / 91 (M56 · M57) | v24/b2_notes.md §5 · §6 |
| v2.5 | 120 OK (건너뜀 1) | `test_39` OK · r2 11 OK | 25 / 25 | v25/notes.md |
| v2.6 | 127 OK (건너뜀 1) | `test_39` OK · r2 11 OK | 58 / 59 (생존 = 대조 N00) | v26/notes.md §7 · §8 |

- **시험 먼저**: 판마다 새 시험이 옛 판 도구에서 옳은 이유로 실패한 기록 = v24/tests_first_red_b1_20261218.md · v24/tests_first_red_b2_20261221.md · v25/tests_first_red_20261221.md · v26/tests_first_red_20261221.md (모두 `docs/reviews/coating_stage3b0_r3_run_20261216/` 아래).
- **v2.6 탐침 · 정직 회귀**: v26/notes.md §0 표 · v26/evidence/probe_verdicts_v25_v26.txt — 바뀐 줄 = 부류 35 · 사유만 7.  정직 회귀 묶음 가운데 `probes_items` 한 줄 ('P102 real_projection_calls -1' · 손으로 만든 공격 줄 · 판정 TECH_TOOL 그대로 · 사유 하나가 앞에 붙음) 만 다르다.  `exc_place_probe3` 의 'PRE_STEP signal, honest' 줄은 PASS → TECH_HOLD (영수증 `calls=None` · 노트 §9 해석 1 · Q1).
- **독립 짧은 재확인** (조수 · Codex 아님): RC4 = 새 P1 2 · 22 항목 닫힘 19 · 부분 3 · RC5 = 새 P1 3 · 번호 없는 P3 후보 1 · 네 항목 닫힘 3 · 부분 1.
- **세션 재현 (반입 뒤 · 12-21 21:10 KST)**: 반입 트리 (`1111c2ef1` 위 · 기록 안 커밋 번호만 바꾼 상태) 에서 `run_evidence.sh <빈 폴더> probes probes_final labels light r2 frozen check` = SAME 46 줄 (탐침 출력 28 + 줄 대조표 1 · 최종 시험 파일로 다시 돈 출력 14 + 사본 대조 1 · 변이 표지 대조 1 (시험 시간 빼고) · 동결 대조 1 (HEAD 줄 빼고)) · DIFF 0 · 가벼운 묶음 OK (건너뜀 1) · r2 OK · `CHECK_OK r3_block.txt md5=7467fae41dd19ff84f52952da505466f pins=20` · rc 0 · Python 3.13.18 · NumPy 2.5.3.  변이 (`mutation`) · 무거운 `test_39` (`heavy`) 는 세션이 다시 돌리지 않았다 (조수 기록 그대로).
- 조수 가지 커밋 번호 → 반입 커밋 번호: 반입 커밋 메시지의 `(cherry picked from commit …)` 줄.  v2.6 기록 안의 번호는 반입 번호로 바꿨다 (내용 같음 · 보관 경로 차이 = README · v25 노트 두 줄뿐).

## 4. 물을 것

- **Q1 (거짓 TECH)** — v2.6 기록 꼴 검사가 정직한 실행 기록을 TECH 로 만드는 길이 있는가.  특히 `exc_place_probe3` 'PRE_STEP signal, honest' (세는 칸 없는 영수증 `calls=None` → TECH_HOLD): 정직한 일꾼이 그 꼴을 쓸 수 있는가 (노트 §9 해석 1).
- **Q2 (등록 문장)** — 보충 v25 의 두 문장 + v2.6 조수 제안 셋 (노트 §12): ① 등록 L350 에 '기록기가 쓸 수 없는 꼴 · 범위 · 글자 = 독립 기록 훼손 = TECH-도구' 예시 ② L363 에 '대소문자만 다른 BLAS 이름' · '쓸 수 없는 글자가 든 열쇠 = 환경 교체 자격 없음' ③ 공백만 다른 두 열쇠의 사유를 칸 이름 붙은 사유로 바꿀지 (도구 v2.7) 문장으로 적을지.  넣을지 · 문장 · 등급.
- **Q3 (한계 등급)** — §2 의 한계가 알려진 한계 (P2 · P3) 로 충분한가, 아니면 판정 · 발사를 막는 P1 인가.
- **Q4 (서버 판)** — v2.6 의 이름 · 글자 검사 (`str.isidentifier` · NFKC · 서식 글자 · 전각) 와 v2.4 – v2.5 의 열쇠 규칙이 서버 Python 3.10 (유니코드 판이 다름) 에서 정직한 이름 · 열쇠를 다르게 판정하는 경우가 있는가.
- **Q5 (다음 범위)** — 이 회차 뒤 차례 = r2 HOLD 봉인 확인 (등록 Q13) → 발사 전 점검.  v2.7 이 필요하면 무엇을 다시 봐야 하는가.

## 5. 다시 돌리는 법 (리포 루트 · 스레드 1 · `python3 -B` · 무거운 일은 하나씩)

```bash
bash docs/reviews/coating_stage3b0_r3_run_20261216/v26/evidence/scripts/run_evidence.sh <리포 밖 빈 폴더>          # 전부 (probes probes_final mutation labels light r2 heavy frozen check)
bash docs/reviews/coating_stage3b0_r3_run_20261216/v26/evidence/scripts/run_evidence.sh <리포 밖 빈 폴더> probes    # 단계 하나
S3R3_SKIP_HEAVY=1 USER=tester python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3                         # 가벼운 묶음
USER=tester python3 -B -m unittest scripts.test_coating_mpm_stage3b_r2                                            # 동결 r2 회귀 (USER 필요 · v24/b2_notes.md §5-3)
python3 -B scripts/make_coating_stage3b0_r3_block.py --check                                                      # 생성기 핀
```

- 출력은 커밋된 파일과 바이트 대조된다 (변이는 초 · 시험 시간을 빼고 대조).  `__pycache__` 는 돌린 뒤 지운다.

## 6. 지킬 것

- 판정문 (아직 없는 파일) = docs/reviews/codex_review_coat3b0r3_tool_v26_20261221.md · docs/reviews/agy_review_coat3b0r3_tool_v26_20261221.md · 증거 = docs/reviews/<리뷰어>_coat3b0r3_tool_v26_evidence_20261221/ (바이트 그대로).
- 열지 않는 자료: Rint `verdict_results.json` · W_ad 23 런 ③ 판정 · `docs/data/req03_trackb_pellet_20261207/` · `docs/data/req03_trackb_rerun_20261209/legacy_compare_counts.json` · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · `docs/reviews/coating_mpm_cluster_stage2b_20261203/results*` · Wave 1H · Wave 1G 회수 폴더 (`docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783/` · `docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/`).  `docs/data` · `docs/reviews` 를 통째로 재귀 검색하지 않는다.
- 서버 접속 · 잡 발사 0 · 리포는 공개 (주소 · 계정 · 홈 경로 · 이름 금지).  HOLD = 보고 숫자 · 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로).
