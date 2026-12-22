# 두 창 마지막 좁은 재확인 요청 (Codex · agy 같은 요청서) — 코팅 Stage 3B-0 r3 도구 v2.9 + v2.9.1 + v2.9.2 (COAT3B0R3-TOOL-V291-1222)

- **리뷰 핀** = 이 요청서를 담은 커밋.  sha 는 프롬프트에 적는다 (가지 `claude/stoic-knuth-NObVQ-backup`).  발송 = 1저자.
- **요청 ID** = COAT3B0R3-TOOL-V291-1222.  반박 창 = Codex · agy 두 창에 같은 요청서.  서로의 판정문을 보지 않고 쓴다.  agy 판정 = Antigravity 표지.
- **마지막 회차다** — 1저자 12-22 *"둘 다 권고대로"*: 이 확인 뒤에는 발사 준비로 간다.  **HOLD = '틀린 판정이 통과한다' 나 '끝난 결과가 사라진다' (또는 다시 꺼낼 길이 없다) 를 반례로 보인 것만.**  나머지는 등급과 함께 한계로 적는다.
- **지난 회차** = COAT3B0R3-TOOL-V28-1222 (리뷰 핀 `bcd069816` · 둘 다 HOLD) — Codex 판정문 `docs/reviews/codex_review_coat3b0r3_tool_v28_20261222.md` = 원장 `R3V8C-*` 6 · agy 판정문 `docs/reviews/agy_review_coat3b0r3_tool_v28_20261222.md` = 원장 `R3V8A-*` 6 · 대조표 `docs/reviews/rebuttal_compare_coat3b0r3v28_20261222.md`.
- **대상** = 도구 `scripts/coating_mpm_stage3b0_r3.py` · 실행기 `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` · 블록 · 시험 `scripts/test_coating_mpm_stage3b0_r3.py` · 등록 보충 `docs/reviews/coating_stage3b0_r3_registration_addendum_v27_20261222.md` · 기록 `docs/reviews/coating_stage3b0_r3_run_20261216/v29/notes.md` · `docs/reviews/coating_stage3b0_r3_run_20261216/v291/notes.md` · `docs/reviews/coating_stage3b0_r3_run_20261216/v292/notes.md`.
- **커밋**: v2.9 = 시험 먼저 `959bdefbf` → 고침 `0c1e11ec4` → 기록 `5b459260d` · 합침 `567b8f538` → 내부 공격 검토 (고치지 않은 조수 · 틀린 판정 0 · 막히는 길 여덟 `CA29-01`–`08` · `docs/reviews/coating_stage3b0_r3_run_20261216/v29/attack_20261222/REPORT.md`) → v2.9.1 = 시험 먼저 `314fadc66` → 고침 `0e14e2afa` → 기록 `5ae7baa69` → 고치지 않은 다른 조수의 짧은 확인 (틀린 판정 · 두 번 계산 · 잃는 끝난 결과 0 · 정직하게 끊긴 팔이 재실행을 잃는 좁은 길 둘 `CK291-01` · `02` · `docs/reviews/coating_stage3b0_r3_run_20261216/v292/check_20261222/REPORT.md`) → v2.9.2 (실행기만) = 시험 먼저 `9bd8a814d` → 고침 `56d93e07f`.
- **등록** = `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` (v0.4 · sha256 `e75a0ef7…` · 바꾸지 않는다).  등록 런 0 · 서버 접속 0 · 실제 제출 0 (가짜 Slurm 만).
- **표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` · r2 = `3B0_R2_HOLD`.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| ① 지난 회차의 열둘 (`R3V8C-*` · `R3V8A-*`) = v2.9 | 등록 문면 · 팔 · 시드 · dt · 걸음 · 문턱 · 판정 계산 (바뀐 것 0) |
| ② 내부 공격 검토의 여덟 (`CA29-*`) = v2.9.1 — 큰 바뀜 하나: **제출된 작업이 맨 먼저 자기 번호를 그 제출의 표지에 적고, 못 적으면 아무것도 계산하지 않는다** (`--mark`) | 기록과 해시를 함께 고치거나 함께 지운 것 (범위 밖) · 손으로 고친 회계 파일 |
| ③ 짧은 확인의 둘 (`CK291-*`) = v2.9.2 — 시작한 작업의 번호를 다른 명령이 치우지 않는다 | 진짜 Slurm · 진짜 결과 파일 시스템에서의 재현 (서버 `--check` · 사전 측정의 몫) · 발사 · r2 판정 |
| ④ 부분으로 남았던 `CA27-01` · `02` · `05` · `08` · `12` 의 남은 칸 | |

## 1. 질문

- **Q1 (닫힘)** — 지난 회차의 자기 지적이 닫혔는가 (닫힘 · 부분 · 열림).  자리 = v2.9 노트 · v2.9.1 노트 §2 · v2.9.2 노트 §1.
- **Q2 (틀린 판정)** — v2.9 · v2.9.1 · v2.9.2 가 더한 길 (첫 실행 허가의 온전한 기록 조건 · 작업의 번호 적기 · 막 시작하는 팔을 2 분까지 다시 봄 · 시작을 되돌리기 · 옛 번호만 치우기) 때문에 틀린 판정이 통과하거나, 한 시도가 두 번 계산되거나, 허락 없는 시도가 계산되는 길이 있는가.
- **Q3 (잃는 결과)** — 정직한 운영 (끊김 · 응답 없는 제출 · 디스크 참 · 시간 만료 · 함께 시작 · 겹친 명령) 뒤에, 끝난 결과나 정직하게 끊긴 결과를 `summary` · `bundle` · `bundle-partial` · 허락된 한 번의 재실행으로 다시 꺼낼 수 없는 길이 있는가.
- **Q4 (다음)** — 뒤 차례 = r2 HOLD 봉인 확인 (등록 Q13) → 서버 `--check` · 사전 측정 → 1저자 발사 승인.  이 차례를 막는 것이 남았는가.

## 2. 요청자가 돌린 것

| 무엇 | 결과 | 표지 |
|---|---|---|
| 가벼운 묶음 180 (v2.9.2 `56d93e07f`) · Python 3.10.20 · NumPy 1.26.4 (서버와 비슷한 판) / 3.14.6 · NumPy 2.5.3 | 둘 다 실패 0 (180 개 중 1 개 = 무거운 test_39 는 건너뜀) | 직접 재현 (요청자) |
| 내부 공격 검토의 재현 스크립트를 v2.9.1 에서 · 짧은 확인의 재현 셋을 v2.9.1 과 v2.9.2 에서 | 여덟 지적 모두 고쳐진 대로 · 둘은 v2.9.1 에서 재현되고 v2.9.2 에서 재실행이 허락됨 | 직접 재현 (요청자) |
| 걸음마다 끊고 `release` (발사 87 · 한 팔 88 · 아홉 팔 89 자리 등) · 작업이 끝난 뒤에야 `release` (264 자리) | 정리되지 않은 곳 0 (옛 도구 = 67 자리 중 13 · 9) | 요청자 보고 (만든 조수) |
| 변이 55 · 번호 적기의 모든 끼어들기를 센 모형 · 진짜 프로세스 경쟁 1,000 번 | 55 잡음 · 어긋남 0 | 요청자 보고 (만든 조수) |
| 고치지 않은 다른 조수의 짧은 확인 (Q2 · Q3 만 · v2.9.1) | 틀린 판정 0 · 두 번 계산 0 · 잃는 끝난 결과 0 · 끊긴 팔이 재실행을 잃는 길 2 (P3) → v2.9.2 에서 고침 | 요청자 보고 (다른 조수) |
| 그 조수의 탐색을 v2.9.2 에서 다시 | 실행기 3–5 개를 한 걸음씩 섞기 101 번 · 멈춰 세우기 29 자리 — 어긋남 0 | 직접 재현 (요청자) |
| 새 가드의 변이 | 여섯 모두 시험이 잡음 · 대조 하나는 통과 (v2.9.1 의 변이 55 는 만든 조수가 v2.9.1 에서 돌림) | 직접 재현 (요청자) |

## 3. 알고 있는 한계 (이미 적은 것 — 새 지적으로 세지 않아도 된다)

- 진짜 `sbatch` 가 시간 초과 뒤 늦게 만드는 작업 · 결과 파일 시스템의 하드 링크 · `mkdir` 응답을 잃고 '이미 있다' 로 돌아오는 경우 (빈 폴더가 남아 그 팔이 닫히고 로그가 이름을 적는다 → 1저자가 손으로) = 서버에서 확인하지 못함.
- `--rerun-check` 는 기다리지 않는다 (작업 자신의 문지기는 기다린다) · 시작 창에서 죽은 일꾼 뒤의 첫 실행은 2 분 기다린 뒤 거부된다 · 두 작업이 같은 1/1000 초에 끝나면 요약 한 번이 실패할 수 있다 (`summary` 로 다시 씀).
- 다른 로그인 노드에서 늦게 돌아온 명령은 작업을 하나 더 제출할 수 있다 — 그 작업은 아무것도 계산하지 않고 그렇게 말한다 · 네트워크 파일 시스템에서 막 생긴 시도 폴더가 로그인 노드에 늦게 보이는 경우는 돌려 보지 못했다 (v2.9.2 노트 §3).

## 4. 다시 돌리는 법 (리포 루트 · 스레드 1 · 무거운 일은 하나씩)

```bash
S3R3_SKIP_HEAVY=1 USER=tester python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3      # 가벼운 묶음 180 · 약 6 분 이상
python3 -B scripts/make_coating_stage3b0_r3_block.py --check                                   # 핀 20
ls docs/reviews/coating_stage3b0_r3_run_20261216/v29/attack_20261222/s                         # 공격 재현 (env.sh 의 A29 · PY 를 먼저)
ls docs/reviews/coating_stage3b0_r3_run_20261216/v291/evidence/scripts                         # 새로 쓴 재현 · 경쟁 · 모형
ls docs/reviews/coating_stage3b0_r3_run_20261216/v292/check_20261222/s                       # 짧은 확인의 재현 · 탐색 (env.sh 를 먼저)
```

- ⛔ **관문 시드 s404 를 진짜 코어로 적분하지 않는다.**  팔은 시험의 대역 (`_v27_arm`) 으로만 돌린다.  실행기가 만든 배치 파일을 진짜 파이썬으로 돌리지 않는다 (등록 팔이 시작된다).  시작 방식이 `forkserver` · `spawn` 인 파이썬 (3.14 등) 에서는 대역이 풀 일꾼에 닿지 않으므로 시험의 도우미를 그대로 쓴다.  커밋 `f2e4df723` 의 출력 두 파일은 열지 않는다.

## 5. 지킬 것 · 돌려받을 것

- **열지 않는다** (`git show` 로도): Rint `verdict_results.json` · W_ad 23 런 ③ 판정 · `docs/data/req03_trackb_pellet_20261207/` · `docs/data/req03_trackb_rerun_20261209/legacy_compare_counts.json` · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · `docs/reviews/coating_mpm_cluster_stage2b_20261203/results*` · Wave 1H · 1G · 1F 회수 폴더.  `docs/data` · `docs/reviews` 를 통째로 재귀 검색하지 않는다.
- 서버 접속 · 잡 발사 0 · 리포는 공개 (주소 · 계정 · 홈 경로 · 이름 금지) · **돌린 판을 적는다** (Python · NumPy).
- **판정문** — 맨 위 결론 (GO / 조건부 GO / HOLD) 과 범위 · Q1 닫힘 · 부분 · 열림 · Q2–Q4 답 · 새 지적 (번호 · 등급 · 반례 · 재현 명령 · 기대와 실제).  아직 없는 파일 (이름만): Codex = docs/reviews/codex_review_coat3b0r3_tool_v291_20261222.md · agy = docs/reviews/agy_review_coat3b0r3_tool_v291_20261222.md · 증거 = docs/reviews/<리뷰어>_coat3b0r3_tool_v291_evidence_20261222/.
- **ZIP** (relay 꼴): `CODEX_COAT3B0R3-TOOL-V291-1222_review.zip` · `AGY_COAT3B0R3-TOOL-V291-1222_review.zip` · REVIEW.md 첫 줄 = [CODEX 독립 리뷰] COAT3B0R3-TOOL-V291-1222 — <판정> (agy = [AGY 독립 리뷰] …) · 둘째 줄 = 요청: `docs/reviews/rebuttal_coat3b0r3_tool_v291_request_20261222.md`.
- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
