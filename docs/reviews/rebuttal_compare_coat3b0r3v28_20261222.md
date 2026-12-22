# COAT3B0R3-TOOL-V28-1222 두 창 대조표 — Codex HOLD · Antigravity HOLD (2026-12-22)

- **요청** = `docs/reviews/rebuttal_coat3b0r3_tool_v28_request_20261222.md` · 리뷰 핀 `bcd069816` · 대상 = 코팅 Stage 3B-0 r3 도구 v2.7 + v2.8.
- **판정문** = `docs/reviews/codex_review_coat3b0r3_tool_v28_20261222.md` (새 P1 3 · P2 2 · P3 1) · `docs/reviews/agy_review_coat3b0r3_tool_v28_20261222.md` (새 P1 2 · P2 3 · P3 1 · **Antigravity 표지 · Codex verified 아님**).
- **표지 그대로** — `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · r2 `3B0_R2_HOLD` · 등록 런 0 · 두 창 모두 물리 · 판정 계산의 지적 없음.

| 창 | ZIP sha256 | 해시 목록 | stable patch-id | 반입 | 사본 | 위생 |
|---|---|---|---|---|---|---|
| Codex | `f54f11d97c20…` | 31/31 | `8b9046b04206…` 같음 | `795e55dfa` | 27/27 | 0 |
| Antigravity | `86d143f339ae…` | 7/7 | `eba457b2fac4…` 같음 | `882c18c94` | 3/3 | 0 |

## 1. 지난 지적

| 항목 | Codex | Antigravity | 원장 |
|---|---|---|---|
| `R3V6C-*` 11 · 옛 재개방 13 의 남은 칸 · `R3V27-P101` · `P102` | 닫힘 | 핵심 동작 확인 (자기 몫 아님) · `R3V27-*` 닫힘 | verified (Codex) |
| `R3V6A-*` (Antigravity 자기 지적) | — | 8 닫힘 · `P302` 기록만 | claimed_fixed 유지 (Antigravity 닫힘) |
| `CA27-03` · `04` · `06` · `07` · `09` · `10` · `11` | 닫힘 | 닫힘 | verified (Codex) |
| `CA27-01` · `02` · `05` · `08` · `12` | 부분 | 02 부분 · 나머지 닫힘 | claimed_fixed 유지 — 남은 칸 = 아래 새 지적 (v2.9) |
| `CA27-13` | 닫힘 | 부분 (`R3V8A-P102`) | claimed_fixed 유지 — v2.9 에서 고침 |

## 2. 새 지적 (모두 v2.9 = `0c1e11ec4` 에서 고침 · `docs/reviews/coating_stage3b0_r3_run_20261216/v29/notes.md`)

| 묶음 | Codex | Antigravity | 일치 |
|---|---|---|---|
| 훼손된 다른 팔 기록으로 첫 실행 허락 | `R3V8C-P103` (P1) | `R3V8A-P101` (P1 · 일곱 상태) | **둘 다** |
| 빈 시도가 부분 묶음에서 사라짐 | `R3V8C-P102` (P1) | `R3V8A-P203` (P2) | **둘 다** (등급 다름) |
| 겹친 제출 · 남의 결과를 지움 | `R3V8C-P101` (P1) | — | Codex 만 |
| 재현 스크립트가 Python 3.14 에서 진짜 팔을 시작 | — (대역으로 바꿔 돌림) | `R3V8A-P102` (P1) | Antigravity 만 |
| 읽기 · 알림의 작은 구멍 | `R3V8C-P201` · `P202` · `P301` | `R3V8A-P201` · `P202` · `P301` | 서로 다른 자리 |

- ⚠ **관문 시드 사고 (투명 기록)**: Antigravity 가 우리 요청서의 명령 (`attack_replay.sh`) 을 Python 3.14 에서 돌리자 등록 팔 아홉 (관문 시드 s404 일곱 포함) 의 진짜 계산이 시작됐다.  6 분 뒤 강제 종료 · 완주 영수증 0 · 본 값 0 · 임시 폴더는 열지 않고 삭제 (판정문 머리말).  까닭 = 우리 스크립트.  v2.9 에서 어느 Python 이든 대역이 일꾼에게 닿게 고쳤다 (test_163).

## 3. 다음 — ✅ 1저자 12-22 *"둘 다 권고대로"*

- 마지막 좁은 재확인 한 번 (두 창) — HOLD 는 '틀린 판정이 통과한다' 나 '끝난 결과가 사라진다' 만 · 나머지는 한계로 적고 발사 준비로 간다.
