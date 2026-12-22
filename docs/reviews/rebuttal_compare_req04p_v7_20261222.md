# REQ04P-V7-1222 두 창 대조표 — Codex HOLD · Antigravity GO (2026-12-22)

- **요청** = `docs/reviews/rebuttal_req04p_v7_request_20261222.md` · 리뷰 핀 `a70064b38` · 대상 = 펠릿 등록 초안 v7 · 정확 개수 모듈 `scripts/req04_weak_boundary.py` · 시험 101.
- **판정문** = `docs/reviews/codex_review_req04p_v7_20261222.md` (새 P1 3 · P2 4 · P3 3) · `docs/reviews/agy_review_req04p_v7_20261222.md` (P1 0 · P2 4 · P3 1 · **Antigravity 표지 · Codex verified 아님**).
- **갈린 것** = Codex 의 P1 셋을 Antigravity 는 보지 못했다 (통과 근거에 그 입력이 없음).  셋 다 우리 쪽에서 재현된다 → **반례를 든 쪽을 따른다 = HOLD** · v7.1 로 고친다.

| 창 | ZIP sha256 | 해시 목록 | stable patch-id | 반입 | 사본 | 우리 재현 |
|---|---|---|---|---|---|---|
| Codex | `d4412006a07b…` | 18/18 | `b50f7fbdcb59…` 같음 | `aa75d1b7c` | 14/14 | 판 표기 · 합의 끝자리 한 줄 말고 같음 (3.11.18) |
| Antigravity | `43985fa7e71d…` | 7/7 | `cf062aa6043c…` 같음 | `d6919de5f` | 3/3 | 출력 같음 (3.14.6) |

## 지난 지적

| 묶음 | Codex | Antigravity | 원장 |
|---|---|---|---|
| Codex 자기 몫 13 | 닫힘 10 · 부분 3 (`R4V6C-P102` · `P104` · `P107`) | 범위 밖 | 닫힘 = verified (Codex) · 부분 = claimed_fixed 유지 |
| Antigravity 자기 몫 10 | — | 닫힘 10 | claimed_fixed 유지 (Antigravity 닫힘) |
| `PA4-05` · `07` · `PA7-01`–`17` | 닫힘 14 · 부분 5 (`PA7-01` · `02` · `04` · `07` · `09`) | 닫힘 17 · 부분 2 (`PA7-03` · `07`) | 어느 쪽이든 부분인 여섯 = claimed_fixed 유지 · 나머지 13 = verified (Codex) |

## 새 지적 → v7.1 (계획 `docs/reviews/w_ad_req04_pellet_v71_fix_plan_20261222.md`)

- 겹친 자리: 상쇄되거나 가려진 면의 누락 (`R4V7C-P203` · `R4V7A-P203`).  나머지는 서로 다른 자리다.
