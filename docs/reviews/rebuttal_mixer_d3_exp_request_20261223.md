# 두 창 반박 요청 (Codex · agy 같은 요청서) — 믹서 D3 실험 요청문 초안 (MXD3-EXPREQ-1223)

- **리뷰 핀** = 이 요청서를 담은 커밋 (sha 는 프롬프트에 적는다 · 가지 `claude/stoic-knuth-NObVQ-backup`).  발송 = 1저자.
- **요청 ID** = MXD3-EXPREQ-1223.  **두 창에 같은 요청서.**  이번 회차의 다른 창 판정문은 리포에 있어도 열지 않는다.  agy 판정 = Antigravity 표지 (Codex verified 아님).
- **대상** = 보낼 글 `docs/reviews/mixer_d3_experiment_request_20261223/request.md` 와 그림 (`fig_request.png` · `fig_request.csv` · `make_fig.py`).  숫자의 근거표 = 같은 폴더 `README.md`.
- **읽는 사람** = 실험을 승인하실 분과 재실 분.  우리 기록을 읽지 않는다 → 글은 그것만으로 읽혀야 한다.
- **배경** = 등록 `docs/reviews/mixer_d3_exploration_arm_prereg_draft_v3_20261221.md` §6 (쓸 수 있는 문장 · 금지 목록) · §8-1 Q7 (이 글은 두 창이 본다) · 측정 설계 `docs/reviews/mixer_d3_se_flowability_anchor_design_v2_20261023.md` · 측정 절차 초안 `docs/reviews/mixer_d3_measurement_sop_draft_20261104.md` · 힘 비의 산술 `docs/hetero_thesis.md` §2.

## 0. 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 이 글을 밖으로 보내도 되는가 — 숫자가 맞는가 · 등록이 허락한 만큼만 말하는가 · 부탁하는 측정이 그 물음에 답하는가 | 측정 절차 확정 (장비를 정한 뒤 따로) · DEM 보정 등록 · 새 런 · 지도의 나머지 12 칸 · B2 판정 (그대로) · 원고 문장 |

## 1. 질문 (답마다 P1 · P2 · P3)

- **A1 숫자** — 글과 그림의 모든 숫자가 근거 파일과 같은가 (`docs/data/mixer_d3_r1b3_readout_436522_20261223/out/readout.json` · B1 `docs/reviews/mixer_b1_pair_return_20261122/readback.json` · B2 `docs/reviews/mixer_b2_pair_return_20261124/b2_u_c_contacts.json` · `docs/data/mixer_b2_readout_400600_20261209/README.md` §3).
- **A2 넘친 말** — 등록 §6 이 금지한 뜻으로 읽힐 문장이 있는가 (코팅 효과의 크기 · 인과 · 세 점 사이의 선 · 실제 물성 · 시드 하나로 한 일반화).  §3 의 '다음 일' 표도 본다.
- **A3 빠진 한정** — §4 에 있어야 할 것이 빠졌거나, 있는 것이 실제보다 약하게 적혔는가.  21 배의 세 번 되풀이 (n = 3 · 두 방향 판정 불성립) 가 옳게 적혔는가.
- **B1 측정이 답하는가** — A (Hausner 비 + 동적 안식각) 의 결과로 가로축의 자리를 정할 수 있는가, B (같은 탐침의 떼는 힘 비) 의 결과로 두 가정을 가를 수 있는가.  **그렇지 않은 작은 반례**를 찾는다: 예 = 두 시험이 모두 같은 값을 내는데 뭉치는 세기가 다른 분말 · 거칠기 때문에 비가 뒤집히는 표면 · 비가 0.3 도 1.0 도 아닌 값.
- **B2 결과 표** — §3 의 네 줄이 나올 수 있는 결과를 다 덮는가.  '다음 일' 이 틀린 줄이 있는가 (예: A 와 B 의 순서).  A 를 먼저 하자는 권고가 틀리면 무엇을 잃는가.
- **B3 처음 읽는 사람** — 승인하실 분이 되물을 것 세 가지 · 뜻이 안 통하는 낱말 · 빼도 되는 문장.

## 2. 요청자가 확인한 것

| 무엇 | 결과 | 표지 |
|---|---|---|
| 판독 산술 검사 `docs/data/mixer_d3_r1b3_readout_436522_20261223/recompute_check.py` | 문제 0 | 직접 재현 (요청자 · 덤프는 서버에만 있어 다시 세지 못했다) |
| 그림 값 `fig_request.csv` | 세 판독 파일에서 읽어 만든다 (손으로 적은 값 없음) | 직접 재현 (요청자) |
| 0.3 · 0.56 · 0.63 | √0.10 · 1/1.8 · 1/1.6 | 추론 (요청자 · 산술) |

다시 돌리는 법 (리포 루트 · 서버 0):

```bash
python3 -I docs/data/mixer_d3_r1b3_readout_436522_20261223/recompute_check.py
python3 docs/reviews/mixer_d3_experiment_request_20261223/make_fig.py
```

## 3. 알려진 한계 (새 지적으로 세지 않아도 된다)

- 0.2 배와 212 배는 시드 하나다.  212 배 칸의 동적 겹침 (δ/r ≤ 1 %) 은 도구가 없어 재지 못했다.
- 측정값을 그대로 가로축에 놓지 못한다 (같은 시험의 DEM 이 더 필요하다).  그 등록은 아직 없다.
- 장비 · 시료 · 사람 · 일정은 빈칸이다 (1저자와 승인하실 분).

## 4. HOLD 규칙

- **P1** = 틀린 숫자 · 등록이 금지한 뜻 · 부탁한 측정으로는 물음에 답할 수 없음.  P1 이 있으면 HOLD.
- **P2** = 보내기 전에 고치면 좋은 것 · **P3** = 말투 · 낱말.  P2 · P3 은 요청자가 고치고 다시 묻지 않는다.

## 5. 지킬 것

- 새 런 · 서버 접속 0.  `docs/data` · `docs/reviews` 를 통째로 재귀 검색하지 않는다.
- **열지 않는다** (검색에서도 뺀다 · `git show` 로도): `docs/reviews/w_ad_req04_order_estimate_20261208.md` · `docs/data/req03_trackb_pellet_20261207/` · `docs/data/req03_trackb_rerun_20261209/legacy_compare_counts.json` · 요청3 현황 `docs/reviews/w_ad_req03_status_20261208.md` 의 결과 행 · `**/verdict_results.json` · `docs/reviews/coating_mpm_cluster_stage2b_20261203/results*` · Wave 1H · 1G · 1F · 1E 회수 폴더.
- 리포는 공개다: 주소 · 계정 · 개인 경로 · 사람 이름 · 메일을 쓰지 않는다.

## 6. 돌려받을 것

- **판정문** 하나 — 맨 위 결론 (GO / 조건부 GO / HOLD) · A1–A3 · B1–B3 답 · 새 지적 (번호 · 등급 · 근거 · 고칠 문장 그대로).  아직 없는 파일 (이름만): Codex = docs/reviews/codex_review_mxd3_expreq_20261223.md · agy = docs/reviews/agy_review_mxd3_expreq_20261223.md.
- **증거** (바이트 그대로 · 있으면): Codex = docs/reviews/codex_mxd3_expreq_evidence_20261223/ · agy = docs/reviews/agy_mxd3_expreq_evidence_20261223/.
