# COAT3B0R3-V04-RECHECK-1216 두 창 대조표 — Codex GO · agy GO (두 창 새 P1 0) (2026-12-16)

- 요청서 = `docs/reviews/rebuttal_coat3b0r3_v04_recheck_request_20261216.md` · 리뷰 핀 = `b0cc396bd` · 대상 = 등록 초안 v0.4 `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` (문면만 · v0.3 대비 +47/−22) · 지난 대조표 `docs/reviews/rebuttal_compare_coat3b0r3_v03_20261216.md`.
- 판정문: Codex `docs/reviews/codex_review_coat3b0r3_v04_recheck_20261216.md` · agy `docs/reviews/agy_review_coat3b0r3_v04_recheck_20261216.md` (Antigravity 표지 · Codex verified 아님).
- 표지 그대로: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · r3 코드 0 · r3 런 0.

## 0. 반입 (본 세션 · 우리 확인)

| 창 | 판정 | ZIP sha256 | 해시 목록 | stable patch-id | 반입 커밋 | 파일 바이트 |
|---|---|---|---|---|---|---|
| Codex | GO (지난 5/5 닫힘 · 새 P1 0 · P2 1 · P3 2) | `f0f0a329b4b0…` | 16/16 | `918b6527daeb…` = 쪽지 | `d4cd3c869` | 12/12 같음 |
| agy | GO (지난 agy P1 닫힘 · §11 셋 문장 일치 · 새 P1 0 · P2 0 · P3 3) | `15f2e5b711a4…` = 1저자 메시지 | 7/7 | `36e4283e11e2…` = 쪽지 | `be025becf` | 3/3 같음 |

우리 트리 재현 (Python 3.11.18 · NumPy 2.4.6): Codex `request` · `replay` = 출력 바이트 같음 · `cases` = 첫 줄 (판) 만 다름 · agy `verify_coat3b0r3_v04_recheck.py` = 바이트 같음.

## 1. 지난 항목

| 원장 | 처분 |
|---|---|
| R3VC-P201 · P202 · P203 · P301 · P302 (Codex) | Codex 닫힘 → verified |
| R3VA-P101 · R3A-101 (agy P1) | agy 닫힘 + Codex Q1 이 네 갈래 (r2 L593 · 594 · 611 · 612 · L215 · L347 · L517) 를 직접 재현해 규칙 (TECH-팔 · 같은 환경 · 입력 · 기록 · 사유 반복만 FAIL) 을 확인 → verified (Codex 범위 = Q1) |
| R3VA-P201 · P301 · P302 (agy · §11 도구 요구) | agy = 문장 뜻 일치 · 닫힘 판정은 r3 도구 구현 재확인 몫 → open 유지 |

## 2. 새 지적 (모두 비차단)

| # | 창 · 등급 | 요지 | 처분 · 원장 |
|---|---|---|---|
| A | Codex P2 (V04-201) | §11 의 'PINCH 비유한' 을 단계 전체로 읽으면 하중과 무관한 독립 훼손까지 비교에서 빠질 수 있음 · 제안 = "하중 입력의 비유한에서 직접 파생된 창 · 집계만 뺀다 · 걸음 수와 유한한 독립 하중은 계속 대조 · NaN 법선 충격량은 양수 횟수 · 최댓값을 갱신하지 않는다" | 알려진 한계 → r3 도구 단계에서 이 문장으로 시험 · `R3WC-P201` |
| B | Codex P3 (V04-301) | KE 부울은 (1, ±∞) 에서 True — 부울 하나로 유한성을 보증할 수 없음 (처분 같음 · 정제 전 기록으로 식별) | 알려진 한계 · `R3WC-P301` |
| C | Codex P3 (V04-302) · agy P3 (V04-P3-03) | 우리 요청서 §3–4 · v0.4 §0-3 의 'v03 증거 출력 바이트 같음' 은 v0.3 입력 기준 · v0.4 에서는 등록 파일 크기 줄 하나 (130409 → 150178) 가 다름 | 우리 기록 한정 · `R3WC-P302` · `R3WA-P303` |
| D | agy P3 (V04-P3-01) | 동결 r2 잠금 검사의 RuntimeError 는 `__cause__` · `__context__` 가 없음 → r3 는 `_verify_locked_upstream_hashes` 를 읽기 전용으로 감싸 원 예외와 자리를 보존 | 도구 단계 · `R3WA-P301` |
| E | agy P3 (V04-P3-02) | 동결 r2 `math.fsum` 이 극대 유한값 합에서 OverflowError 가능 · `ord_ok` 거짓 GC-1 출력 (1.01,1,1) · (1.03,1,1) 을 §11 GC-1 단위 시험에 | 도구 단계 · `R3WA-P302` |

## 3. 판정
- 두 창 새 P1 0 → **등록 v0.4 를 1저자 비준 (등록 §10 Q1–Q14) 으로 넘긴다**.  새 P2 · P3 는 11-16 실행 우선 규칙대로 알려진 한계 · r3 도구 단계 요구로 적는다 (새 리뷰 회차 없음).
- 다음 = 1저자 비준 → r3 도구 (시험 먼저 · 위 A · D · E 와 §11 요구 포함) → 도구 두 창 리뷰 → 발사 승인 (1저자).
