# 좁은 재확인 요청 (Codex · agy 두 창) — 믹서 문제 · 공백 · 새로움 v2 (MGN-V2-RECHECK-1221)

- 리뷰 핀 = 첫 프롬프트에 적은 커밋 (이 요청서가 들어 있는 커밋 · 가지 claude/sdcp-dem-manuscript-si-pqwtv8)
- **요청 ID** = MGN-V2-RECHECK-1221.
- **대상** = `docs/reviews/mixer_problem_gap_novelty_20261124.md` (v2 · 11-24).  v1 → v2 = 지난 회차 Codex 판정문의 '고칠 문장' 을 그대로 옮긴 것이다 (1저자 11-24 *"다 권고대로"* · v2 머리 · §8 표).
  - v1 → v2 diff: `git diff 80dd72ded 729f2fff7 -- docs/reviews/mixer_problem_gap_novelty_20261124.md`
  - v2 뒤 고친 두 커밋 (같은 날): `4721f770b` (B2-C 판독 표시 · 6 줄 넣고 4 줄 뺌) · `18c0a7ce5` (공저자 줄 한 줄) — `git diff 729f2fff7 <리뷰 핀> -- docs/reviews/mixer_problem_gap_novelty_20261124.md`
- **지난 회차 (Codex 한 창 · 11-24)**: 요청서 `docs/reviews/codex_mixer_gap_novelty_request_20261124.md` · 판정문 `docs/reviews/codex_review_mixer_gap_novelty_20261124.md` (조건부 수용 · P1 4 · P2 3) · 원장 `MGN-01`–`MGN-07` (지금 open).  v0 → v1 내부 반박 (Codex 아님) = `docs/reviews/mixer_problem_gap_novelty_review1_20261124.md`.
- **반박 창** = Codex 반박 · agy 반박 두 창에 같은 요청서를 보낸다.
  - Codex = 자기 지적 (MGN-01–07 · MGN-Q1 · Q3–Q7) 이 v2 로 닫혔는가.
  - agy = 지난 회차를 보지 않았다 → 같은 지적들이 v2 문장으로 닫혔는가를 독립으로 본다 (지난 회차 판정문은 배경으로 읽어도 된다).
  - 이번 회차의 다른 창 판정문은 리포에 있어도 열어 보지 않는다 (독립).  agy 판정에는 Antigravity 표지를 단다 (Codex verified 아님).  두 판정은 Claude 세션이 대조표로 정리한다.
- **표지 (그대로)**: v2 = 결과 0 건 · 새 계산 0 건 · 개발 판단 · 이 서랍 (litdb 정본 카드 67 + 제목 10) 기준 예비 판정.  믹서 B2 = `DEVELOPMENT_DATA_ONLY` · 주 판정 `both_practical_directions = false`.
- **지킬 것**:
  - 새 런 없음 (서버 접속 없음) · 새 값 계산 없음 — 리포 자료 다시 읽기만.  문턱 · 정의 · 판정 · 숫자를 바꾸지 않는다.
  - **열지 말 것** (제한 자료): Rint ② σ `verdict_results.json` · W_ad 23 런 ③ 판정 · `docs/data/req03_trackb_pellet_20261207/` (트랙 B 12-07 54 런 결과) · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · `docs/reviews/coating_mpm_cluster_stage2b_20261203/results*` · Wave 1H 원자료 (`out_w1h/` · `post/` · `post_v07/` · `eval_w1h*.json`).
  - 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 동료 이름을 쓰지 않는다 (문헌의 저자 이름 인용은 그대로 둔다).

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 재확인) | 닫지 않는 것 |
|---|---|
| MGN-01–07 · MGN-Q1 · Q3–Q7 이 v2 의 바뀐 자리 (§1 표) 로 닫혔는가 — 닫힘 · 부분 · 열림 | v2 뒤의 결과 반영 — 믹서 B2 세 시드 결과 (12-09 · 요약 `docs/reviews/mixer_b2_multiseed_20261202/result_summary_20261214.md`) 와 1저자 12-21 원고 방향 결정 (요약 §8 길 1 + 4) 은 v2 에 없다 → 이 재확인 뒤 v3 에서 |
| v2 (와 같은 날 두 커밋) 가 새 결함을 들여왔는가 — 틀린 출처 · 과장 · 한정어 탈락 · 결과를 본 뒤 고를 수 있는 숫자 · 깨진 가리킴 | 이종기술 D3 탐색 팔 등록 (12-21 다시 엶 · 따로 등록) · 원고 문장 · AFM 측정 계획 · 새 런 |
| v2 의 숫자 · 판정이 v1 과 같거나, 바뀐 숫자가 리포 파일에서 다시 얻어지는가 (예 §4 P-0 의 AM–벽 ≈3.16 배 = Codex 실무 쪽지 `a5af8ffe8`) | 원장 상태 (반입 뒤 Claude 세션이 바꾼다) · 서랍 밖 문헌 검색 |

## 1. 지적 → v2 에서 바뀐 자리 (v2 §8 표 그대로)

| 판정문 ID | 등급 | v2 에서 바뀐 곳 |
|---|---|---|
| MGN-Q1 | — | §1-3 새로움 문장 = 대체 문장 그대로 · 네 고리의 지위 (④ = 후속 가설) |
| MGN-01 | P1 | §3 ① (b) — 0.316 = 가정한 접착일 비 · 측정 힘 비에서 γ 비를 유일하게 환산 못 함 · §5 금지 문장 |
| MGN-02 | P1 | §4 P-a · 판정 지표 — 공동 주지표 = 군집 몫 + AM 순간 접촉 몫 · 피복 면적 = 보조 |
| MGN-03 | P1 | §4 P-b — 거시 혼합 상 부재 ≠ 국소 지표의 비 둔감 · 따로 시험 |
| MGN-04 | P2 | §1-3 · §2 · §5 — '처음' · '시험된 적 없음' 의 주어 = 이 자료군 (Figueroa 2009 상태도) · 외부 검색어 |
| MGN-05 | P2 | §3 ③ (e) · §4 P-c · §5 — 목표 · 제약 · 사전 대조 없이는 맞교환만 · 프레임 부착 ≠ 회수 손실 |
| MGN-06 | P2 | §3 ④ · §6-2 · §5 — 재구성군에 대한 조건부 예측 · 청정 계면 모형의 경향 |
| MGN-07 | P1 | §2 G1 · G2 · §5 — Yeokyung Lee 2026 = 역학 특성이 함께 변함 · 저자 제안 (W_ad 가 정함 철회) |
| MGN-Q3 · Q4 · Q5 · Q6 · Q7 | — | §3 ② AFM 설계 · 명목 힘 정의 · §3 ③ (f) 거친 입자 상사 · §4 P-0 한정 (AM–벽 ≈3.16 배) · §3-1 두 지표 함께 증가 · §5 새 금지 문장 셋 |

## 2. 질문 (판정마다 P1 · P2 · P3)

범위 = Y1 · Y2 · Y3 뿐이다.  Y4 는 같은 날 두 커밋에 대고 묻는 세부 질문이다 (범위를 넓히지 않는다).

| # | 질문 | 자리 |
|---|---|---|
| Y1 | §1 표의 지적마다 닫힘 · 부분 · 열림 — v2 의 바뀐 자리를 가리켜 | v2 §1-3 · §2 · §3 · §4 · §5 · §6-2 |
| Y2 | v2 가 새 결함을 들여왔는가 — 틀린 출처 · 과장 · 한정어 탈락 · 결과를 본 뒤 고를 수 있는 숫자 · 깨진 가리킴 | v1 → v2 diff |
| Y3 | v2 의 숫자 · 판정이 v1 과 같은가 · 바뀌거나 새로 든 숫자가 리포 파일에서 다시 얻어지는가 | v1 → v2 diff · 가리킨 파일 |
| Y4 | 같은 날 두 커밋 (`4721f770b` · `18c0a7ce5`) 이 v2 의 고친 문장을 되돌리거나 한정어를 떼었는가 | `git diff 729f2fff7 <리뷰 핀>` |

## 3. HOLD 규칙

- HOLD = 보고한 숫자나 주장을 바꾸는 **새 P1** 에만 쓴다.
- '부분' 이면 남은 몫을 P2 · P3 로 적는다 — 그 몫이 보고 숫자 · 주장을 바꾸는 P1 일 때만 HOLD.
- P2 · P3 = 알려진 한계 — 원장에 적고 그대로 간다 (1저자 11-16 실행 우선 규칙).
- 범위 밖 지적 (B2 세 시드 결과 반영 · D3 · 원고 · 새 설계) 은 따로 적어 주면 원장에 올린다.

## 4. 돌려받을 것

- **판정문** (지적마다 닫힘 · 부분 · 열림 + 새 지적 P1 · P2 · P3 + 고칠 문장 제안 · 전체 GO / HOLD):
  - Codex = docs/reviews/codex_review_mgn_v2_recheck_20261221.md
  - agy = docs/reviews/agy_review_mgn_v2_recheck_20261221.md (Antigravity 표지)
- **증거** (있으면 · 바이트 그대로 · 다시 읽기 스크립트와 출력): Codex = docs/reviews/codex_mgn_v2_recheck_evidence_20261221/ · agy = docs/reviews/agy_mgn_v2_recheck_evidence_20261221/
- **ZIP** (relay 꼴 인계 ZIP — 판정문 · 증거 커밋의 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋)):
  - Codex = `CODEX_MGN-V2-RECHECK-1221_review.zip` · agy = `AGY_MGN-V2-RECHECK-1221_review.zip`
  - 그 안 REVIEW.md 첫 줄 = [CODEX 독립 리뷰] MGN-V2-RECHECK-1221 — <판정> (agy = [AGY 독립 리뷰] …) · 둘째 줄 = 요청: `docs/reviews/rebuttal_mgn_v2_recheck_request_20261221.md`.
- 가지 = `codex/review-mgn-v2-1221` · `agy/review-mgn-v2-1221` (로컬만 · push 없음).
- 새 런 · 새 값 계산은 하지 않는다 (리포 자료로 다시 읽기만).
