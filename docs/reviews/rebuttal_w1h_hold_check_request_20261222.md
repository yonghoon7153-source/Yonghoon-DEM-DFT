# 두 창 짧은 검토 요청 (Codex · agy 같은 요청서) — W1H s202 유지 구간 확인 등록 (W1HHC-1222)

- **리뷰 핀** = 이 요청서를 담은 커밋 (가지 `claude/stoic-knuth-NObVQ-backup` · sha 는 프롬프트에).  발송 = 1저자.
- **요청 ID** = W1HHC-1222 · 두 창은 서로의 판정문을 보지 않는다 · agy 판정 = Antigravity 표지.
- **대상** = 등록 `docs/reviews/suyoung_3d_w1h_hold_check_20261222/registration.md` (한 쪽) · 도구 `scripts/suyoung_3d_w1h_hold_check.py` · 시험 `scripts/test_suyoung_3d_w1h_hold_check.py` (11).
- **계기** = 지난 회차 W1HFD-V1-1221 (두 창 HOLD) → 진단 v2 → 독립 공격 검토 '돌릴 값어치가 없다' (`docs/reviews/suyoung_3d_w1h_fam_diag_20261221/v2_preattack/REPORT.md`) → 1저자 12-22 = 원인 진단을 멈추고 작은 확인 하나만.  지난 회차 지적 `WFD1C-*` · `WFD1A-*` 의 닫힘은 묻지 않는다 (그 설계를 쓰지 않는다).

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 읽는 것 · 규칙 셋의 차례 · 답마다 말하는 것과 말하지 않는 것이 결과 전에 하나로 고정됐는가 | W1H 판정 · 문턱 · 원인 진단 · 새 계산 |
| 도구가 등록 글과 같은가 · 관문에 걸리면 숫자를 하나도 찍지 않는가 | 답이 나온 뒤의 다음 등록 |

## 질문

- **Q1** — 한 입력에 답이 하나인가 · 문턱 옆 (0.05 · 0.0081) 에서 글과 도구가 같은가 (§2 · `answer` · `knife`).
- **Q2** — 여섯 시각이 유지의 30 % 부터 끝까지를 정말 대표하는가 (꺾이는 곳을 빠뜨리지 않았는가 · §1 · `TIMES` · `at`).
- **Q3** — 답마다의 '말하는 것' 이 재료보다 센가.  특히 `THROUGHOUT` 과 `MOVES` 의 문장 · 후보 칸.
- **Q4** — 관문 (지문 · 걸음 · 끝 값 · 4 자리) 에 구멍이 있어 다른 자료로 답이 나올 수 있는가 · 오류 문구에 숫자가 새는가.
- **Q5** — §4 의 '알던 것' 기록이 충분한가 (본 세션이 전에 영수증을 연 적이 있다는 [미확인] 을 포함해).

## 지킬 것

- ⛔ **결과 눈가림**: `docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783/` · `docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/` · Wave 1F 회수 폴더를 **열지 않는다** (`git show` · 검색으로도).  도구를 진짜 영수증에 돌리지 않는다 — 시험과 합성 입력만.
- 그 밖에 열지 않는 자료: `**/verdict_results.json` · `docs/data/req03_trackb_pellet_20261207/` · `docs/data/req03_trackb_rerun_20261209/legacy_compare_counts.json` · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · `docs/reviews/coating_mpm_cluster_stage2b_20261203/results*`.  `docs/data` · `docs/reviews` 를 통째로 재귀 검색하지 않는다.
- 서버 접속 0 · 리포는 공개 (주소 · 계정 · 홈 경로 · 이름 금지) · 돌린 Python 판을 적는다.
- HOLD = 답이나 주장이 바뀌는 새 P1 만.  P2 · P3 = 한계로 적고 그대로 간다.

## 돌려받을 것

- 판정문 (결론 · Q1–Q5 · 새 지적 (번호 · 등급 · 반례 · 재현 명령) · 돌린 명령) — 아직 없는 파일 (이름만): docs/reviews/codex_review_w1hhc_20261222.md · docs/reviews/agy_review_w1hhc_20261222.md · 증거 = docs/reviews/<리뷰어>_w1hhc_evidence_20261222/.
- ZIP (relay 꼴) = `CODEX_W1HHC-1222_review.zip` · `AGY_W1HHC-1222_review.zip` · REVIEW.md 첫 줄 = [CODEX 독립 리뷰] W1HHC-1222 — <판정> (agy = [AGY 독립 리뷰] …) · 둘째 줄 = 요청: `docs/reviews/rebuttal_w1h_hold_check_request_20261222.md`.

요청자가 돌린 것: 시험 11 통과 (Python 3.8.20 · 3.11.18 · 3.13.18) · 규칙을 시험에서 따로 써서 문턱 옆 38,416 + 무작위 4,000 입력에서 도구와 같음 · 진짜 영수증에는 돌리지 않음.
