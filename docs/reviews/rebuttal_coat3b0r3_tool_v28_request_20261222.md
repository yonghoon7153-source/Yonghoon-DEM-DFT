# 두 창 좁은 재확인 요청 (Codex · agy 같은 요청서) — 코팅 Stage 3B-0 r3 도구 v2.7 + v2.8 (COAT3B0R3-TOOL-V28-1222)

- **리뷰 핀** = 이 요청서를 담은 커밋.  sha 는 프롬프트에 적는다 (가지 `claude/stoic-knuth-NObVQ-backup` = 지금의 Claude 작업 가지가 낮에 올라가는 자리).  발송 = 1저자.
- **요청 ID** = COAT3B0R3-TOOL-V28-1222.  **반박 창 = Codex · agy 두 창에 같은 요청서.**  두 창은 서로의 판정문을 보지 않고 쓴다.  agy 판정 = Antigravity 표지.  1저자가 두 ZIP 을 함께 반입하면 Claude 가 대조표로 정리한다.
- **지난 회차** = COAT3B0R3-TOOL-V26-1221 (리뷰 핀 `721925b66` · 둘 다 HOLD · 새 P1 8 + 4) — Codex 판정문 `docs/reviews/codex_review_coat3b0r3_tool_v26_20261221.md` = 원장 `R3V6C-*` 11 · agy 판정문 `docs/reviews/agy_review_coat3b0r3_tool_v26_20261221.md` = 원장 `R3V6A-*` 9 · 대조표 `docs/reviews/rebuttal_compare_coat3b0r3v26_20261222.md` (1저자 12-22 *"권고대로 진행"*).
- **대상** = 도구 `scripts/coating_mpm_stage3b0_r3.py` · 실행기 `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` · 블록 · 시험 `scripts/test_coating_mpm_stage3b0_r3.py` · 등록 보충 `docs/reviews/coating_stage3b0_r3_registration_addendum_v27_20261222.md` · 기록 `docs/reviews/coating_stage3b0_r3_run_20261216/v27/notes.md` · `docs/reviews/coating_stage3b0_r3_run_20261216/v28/notes.md`.
- **커밋**: 시험 먼저 `84bb88fde` → 적색 기록 `6c18cc542` → 도구 · 실행기 · 보충 `44830ffc0` → 시험 입력 `9abec903d` → 도구 `e1ffeba7a` → 기록 `f2e4df723` · 합침 `3af234451` → 독립 공격 검토 (조수 · 고친 사람 아님 · `docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/REPORT.md` · `CA27-01`–`13` · 고친 뒤 보내기) `8bfa922ea` → v2.8: 시험 먼저 `8cfe1ae0b` → 적색 `cf4150182` → 도구 · 실행기 · 블록 · 보충 고침 `d7b1ee7fa` → 기록 `ac09703fa` · 합침 `8674f970b`.
- **등록** = `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` (v0.4 · 1저자 12-16 비준 · sha256 `e75a0ef7…` · 시험이 지킨다 · 바꾸지 않는다).
- **지금 상황**: 등록 런 0 건 · 서버 접속 0 · 실제 제출 0 (가짜 Slurm 만).
- **표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` · r2 = `3B0_R2_HOLD`.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| ① 정직한 실행 · 운영에서 날 수 있는 셋 — `R3V6C-P102` (핀 경계) · `P107` (회계 조회) · `P108` (DWELL 표본) | **기록과 해시를 함께 고치거나 함께 지운 것** — 이 방법으로 알 수 없다 (범위 밖 · 아래 §3) |
| ② 기록을 쓴 뒤 고친 아홉 — 칸마다의 꼴 검사를 더하지 않고, 쓰는 순간의 sha256 하나로 막는다 | 등록 문면 · 팔 · 시드 · dt · 걸음 · 문턱 · 판정 이름 (바뀐 것 0) |
| ③ P2 · P3 (`R3V6C-P201` · `P202` · `P301` · `R3V6A-P201`–`P203` · `P301`) · 정직한 길에서 새로 찾은 둘 (`R3V27-P101` · `P102`) · 독립 공격 검토의 열셋 (`CA27-01`–`13` = v2.8) | 보충 v27 §4 의 여덟 읽기를 받을지 (1저자 확인 대기 · 어긋남만 Q4 에서 본다) · 등록 런 · 발사 · 서버 재현 · 사전 측정 값 |
| ④ 옛 재개방 13 의 남은 칸 (원장 note 끝의 '남은 칸') | r2 판정 · C-0 진단 · 같은 범위의 다른 트랙 파일 |

## 1. 질문

- **Q1 (닫힘)** — 자기 지적이 닫혔는가 (닫힘 · 부분 · 열림).  자리 = v2.7 노트 §3 · v2.8 노트 §3 (지적 → 고침 → 도구 줄 → 시험).  `R3V6C-P102` · `P107` 은 v2.8 에서 남은 칸 (`CA27-06` · `CA27-01` · `10`) 까지 고쳤다.
- **Q2 (정직한 길)** — 해시 묶음이 정직한 실행을 틀리게 막는 길이 있는가: 끊김 · SIGTERM · 메모리 · 디스크 · 시간 만료 · 일꾼 여럿 · 재실행 · 새 핀 · 환경 교체 · 묶음 · 다른 폴더로 옮긴 뒤 평가 (v2.7 노트 §4 · `AttemptWriter` · `record_binding` · `read_attempt_files`).  v2.8 이 더한 길 셋 — 제출마다의 회계 사본 (`--accounting`) · 시도를 남기지 않은 제출을 다시 냄 (`submission_over`) · 시작 못 한 팔의 첫 실행 (`first_run_refusal`) — 이 두 번 돌리거나 허락 없이 돌리는 구멍을 만들지 않았는가.
- **Q3 (읽는 길)** — 기록을 읽는 모든 길 (`--run` · `--evaluate-only` · `--verify-out` · `--rerun-check` · `--env-change-check` · 묶음 둘) 이 해시를 보는가 · 쓴 뒤 고친 기록이 그대로 지나가는 자리가 남았는가.
- **Q4 (보충 v27)** — 두 창 문안을 합친 문장 (§1 · §2) 과 쓰는 순간 묶음 (§3) 이 등록 L346 · L350 · L363 과 어긋나지 않는가 · §4 표 여덟 줄이 적은 등록 줄 번호가 맞는가, 빠진 어긋남이 있는가.
- **Q5 (다음)** — 이 회차 뒤 차례 = r2 HOLD 봉인 확인 (등록 Q13) → 서버 `--check` · 사전 측정 → 1저자 발사 승인.  이 차례를 막는 것이 남았는가.

## 2. 요청자가 돌린 것

| 무엇 | 결과 | 표지 |
|---|---|---|
| 가벼운 묶음 155 — 합친 트리 `8674f970b` · Python 3.10.20 · NumPy 1.26.4 (서버와 비슷한 판) | 통과 (건너뜀 1 = 무거운 test_39) | 직접 재현 (요청자) |
| 운영자 무작위 걸음 25 × 25 (`docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/operator_walk.py` · 진짜 실행기 + 가짜 Slurm) · 공격 반례 다시 (`docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/attack_replay.sh`) | 어긋남 0 · 공격 반례 출력 13 파일 모두 커밋된 것과 바이트 같음 | 직접 재현 (요청자) |
| v2.7 증거 단계 다시 돌림 (`docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/run_evidence.sh` 의 nine · kill · bad_write · disk · honest · probes · check · frozen) | 28 파일 중 26 바이트 같음 · 나머지 둘은 프로세스 번호와 HEAD 이름 줄만 다름 | 직접 재현 (요청자) |
| v2.8 가벼운 묶음 3.13.18 · 동결 r2 회귀 11 · 새 변이 71 중 69 (생존 = 대조 둘) · v2.7 의 무거운 test_39 (v2.8 은 관측기 · 감싸개를 안 건드려 다시 안 돌림) | 통과 | 요청자 보고 (만든 조수) |
| 독립 공격 검토 (v2.7 대상) | 쓴 뒤 고친 기록 290/290 멈춤 · 저장 실패 3,264 조합에서 거짓 경보 0 · 물리 바뀐 자리 0 · 새 지적 13 → v2.8 에서 고침 | 요청자 보고 (다른 조수) |

## 3. 두 창의 옛 탐침을 이 판에 돌릴 때 · 관문 시드

- 지난 회차 탐침 가운데 **기록을 시험 도우미나 글로 새로 쓰는 것**은 이 판에서 뜻이 달라진다.  `docs/reviews/codex_coat3b0r3_tool_v26_evidence_20261221/records.py` 는 훼손된 내용을 도구의 쓰개로 쓰므로 (= 기록과 해시를 함께 만든 것) v2.6 과 같은 판정이 나온다 — 결함이 아니라 범위 밖이다.  agy 탐침은 기록을 글로 써서 해시가 없으므로 정직한 대조까지 멈춘다.
- 쓴 뒤 고친 꼴을 보려면: `docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/nine_edits.py` (도구로 쓴 뒤 디스크에서 고침 · v2.6 = 0/32 멈춤 · v2.7 = 32/32).  옛 탐침을 그대로 쓰려면: `docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/probe_shim.py <탐침>` (글로 쓰는 기록을 도구의 쓰개로 보냄).
- 공격 검토의 `a16` 은 대역 기록에 잡 번호가 없어 그대로는 아직 거부된다 — 잡 번호를 넣은 `a16j` 로 본다 (`docs/reviews/coating_stage3b0_r3_run_20261216/v28/notes.md` §7).
- ⛔ **관문 시드 s404 를 진짜 코어로 적분하지 않는다** (1저자 12-16).  우리가 v2.7 작업에서 이것을 어겼다 (`CA27-13` · 12c · 140 걸음 · 등록 칸 아님 · 여덟 번) — 커밋 `f2e4df723` 의 출력 두 파일에 하중 값 하나가 있다.  열어 보지 않아도 되고, 판정에 쓰지 않는다.

## 4. HOLD 규칙

- HOLD = 보고할 숫자나 주장을 바꾸는 **새 P1** 에만 쓴다.
- 등급 제안 (요청자 · 다르게 보면 까닭을 적는다): 정직한 실행이 틀리게 버려지거나 틀린 결과가 받아들여지면 P1 · 기록과 해시를 함께 고쳐야만 나오는 것은 범위 밖 (한계로 적음) · 손으로 고친 회계 파일 · 사전 측정 기록 · 요약 = P2 이하.
- P2 · P3 = 알려진 한계로 원장에 적고 그대로 간다 (1저자 11-16 실행 우선 규칙).

## 5. 다시 돌리는 법 (리포 루트 · 스레드 1 · `python3 -B` · 무거운 일은 하나씩)

```bash
V=docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts
python3 -B $V/operator_walk.py 25 25 7                                                            # 무작위 운영 (진짜 실행기 · 가짜 Slurm)
W=<리포 밖 빈 폴더> PYB=<python> bash $V/attack_replay.sh                                          # 공격 반례 다시
S3R3_SKIP_HEAVY=1 USER=tester python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3         # 가벼운 묶음 155 · 약 5 분
python3 -B scripts/make_coating_stage3b0_r3_block.py --check                                      # 생성기 핀 20
```

## 6. 지킬 것 · 돌려받을 것

- **열지 않는다** (`git show` 로도): Rint `verdict_results.json` · W_ad 23 런 ③ 판정 · `docs/data/req03_trackb_pellet_20261207/` · `docs/data/req03_trackb_rerun_20261209/legacy_compare_counts.json` · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · `docs/reviews/coating_mpm_cluster_stage2b_20261203/results*` · Wave 1H · 1G · 1F 회수 폴더.  `docs/data` · `docs/reviews` 를 통째로 재귀 검색하지 않는다.
- 서버 접속 · 잡 발사 0 · 리포는 공개 (주소 · 계정 · 홈 경로 · 이름 금지).
- **돌린 판을 적는다** (Python · NumPy).  agy = 지난 회차 판정표에 없던 Python · 유니코드 판 표기를 넣는다 (이름 · 글자 검사는 판에 따라 갈린다 · 지난 회차 47 행은 3.13 이상에서만 재현됐고, P301 의 ZWNJ 예는 서버 판 3.10.20 에서 거부 쪽이었다).
- **판정문** — 맨 위 결론 (GO / 조건부 GO / HOLD) 과 범위 · Q1 닫힘 · 부분 · 열림 · Q2–Q5 답 · 새 지적 (번호 · 등급 · 반례 · 재현 명령 · 기대와 실제) · 돌린 명령.  아직 없는 파일 (이름만): Codex = docs/reviews/codex_review_coat3b0r3_tool_v28_20261222.md · agy = docs/reviews/agy_review_coat3b0r3_tool_v28_20261222.md (Antigravity 표지) · 증거 = docs/reviews/<리뷰어>_coat3b0r3_tool_v28_evidence_20261222/ (바이트 그대로).
- **ZIP** (relay 꼴 — 패치 · stable patch-id · 사본 · sha256 목록 · 쪽지): `CODEX_COAT3B0R3-TOOL-V28-1222_review.zip` · `AGY_COAT3B0R3-TOOL-V28-1222_review.zip` · 그 안 REVIEW.md 첫 줄 = [CODEX 독립 리뷰] COAT3B0R3-TOOL-V28-1222 — <판정> (agy = [AGY 독립 리뷰] …) · 둘째 줄 = 요청: `docs/reviews/rebuttal_coat3b0r3_tool_v28_request_20261222.md`.
- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
