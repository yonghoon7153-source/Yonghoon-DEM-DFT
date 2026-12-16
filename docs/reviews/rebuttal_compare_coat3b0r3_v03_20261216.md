# COAT3B0R3-V03-RECHECK-1216 두 창 대조표 — Codex GO · agy 등록 HOLD (새 P1 1) / C-0 README 보충 GO (2026-12-16)

- 요청서 = `docs/reviews/rebuttal_coat3b0r3_v03_recheck_request_20261216.md` · 리뷰 핀 = `7e31387a6` (가지 `claude/stoic-knuth-NObVQ-backup`) · 대상 = 등록 초안 v0.3 `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` · C-0 README 끝 '보충 12-16' 절 `docs/data/coating_stage3b0_c0_diag_20261215/README.md` · 지난 회차 대조표 `docs/reviews/rebuttal_compare_coat3b0r3_20261216.md`.
- 판정문: Codex `docs/reviews/codex_review_coat3b0r3_v03_recheck_20261216.md` (증거 `docs/reviews/codex_coat3b0r3_v03_recheck_evidence_20261216/`) · agy `docs/reviews/agy_review_coat3b0r3_v03_recheck_20261216.md` (증거 `docs/reviews/agy_coat3b0r3_v03_recheck_evidence_20261216/` · Antigravity 표지 · Codex verified 아님).
- 표지 그대로: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · r3 코드 0 · r3 런 0 · 새 MPM 걸음 0.

## 0. 반입 (본 세션 · 우리 확인)

| 창 | 판정 | ZIP sha256 | 해시 목록 | stable patch-id | 반입 커밋 | 파일 바이트 |
|---|---|---|---|---|---|---|
| Codex | GO (새 P1 0 · P2 2 · P3 2 · 지난 10 중 9 닫힘 · R3P-201 부분) | `5d910e9aa316…` | 14/14 | `216594e7d45c…` = 쪽지 | `5ad1990bc` | 10/10 같음 |
| agy | 등록 v0.3 HOLD (새 P1 1 · P2 1 · P3 2 · 지난 10 중 9 닫힘 · P1-01 부분) / C-0 README 보충 GO | `8fd72bab7373…` = 1저자 메시지 | 7/7 | `337d508f96b7…` = 쪽지 | `434acafa0` | 3/3 같음 |

우리 트리 재현 (Python 3.11.18 · NumPy 2.4.6 · `python3 -I` · 스레드 1):
- Codex `boundary` · `request` = 출력 바이트 같음 · `records` = 첫 줄 (Python · NumPy 판) 만 다름 · `scope` = `git diff` 출력 sha256 두 줄만 다름 — 원인 = `index` 줄의 해시 약어 길이 (Codex 8 자 · 여기 9 자) · `--abbrev=8` 로 다시 셈 = `4531468a…` · `18a31983…` 로 Codex 값과 같음 [우리 확인].
- agy `verify_coat3b0r3_v03_recheck.py` = rc 0 · 출력 바이트 같음 (3,338 B).

## 1. 지난 회차 항목

| 원장 | 창 | 이번 판정 | 처분 |
|---|---|---|---|
| R3P-101 · 102 · 103 (P1) | Codex | 닫힘 (B1–12 · §6-4 순서 · 정제 전 종류) | verified (Codex · 핀 `7e31387a6`) |
| R3P-202 · 203 · 204 · 205 (P2) · R3P-301 · 302 (P3) | Codex | 닫힘 | verified |
| R3P-201 (P2) | Codex | **부분** — 단독 변조 · 줄 역전은 잡지만, 걸음 번호를 그대로 두고 `K_after` 와 `w` 를 함께 맞바꾸면 줄 대조 · 집계가 모두 통과 (주판정의 합 · 위반 수는 그대로) | verified (범위 = 단독 변조 · 줄 역전 · 합 · 횟수가 달라지는 오류) · 잔여 = 새 `R3VC-P203` |
| R3A-102 · 201–205 · 301–303 | agy | 닫힘 | claimed_fixed 유지 (agy 판정 · Codex verified 아님) |
| R3A-101 (P1) | agy | **부분** — 정제 전 기록 · null 가르기는 닫힘, v0.3 이 새로 박은 §6-4 두 규칙이 동결 r2 와 충돌 | **재개방 (open)** · 잔여 = 새 `R3VA-P101` |

## 2. 새 지적 — 합집합

| # | 창 · 등급 | 요지 | 원장 |
|---|---|---|---|
| A | agy · **P1** (V03-P1-01) | v0.3 §6-4 의 ① "잠긴 코어의 걸음 루프 뒤 후처리 예외 = TECH-도구" 와 ② "`ke_release_start_sum_consistent` 의 False = TECH-도구" 가 동결 `scripts/coating_mpm_stage3b_r2.py` 와 충돌 — 걸음 도중 비유한이 생기면 동결 정제기가 `None` 으로 바꾼 칸에서 `float(None)` TypeError (L593 · L594 · L611 · L612), `compute_lc_jn_corrected_lattice` ValueError (L215), `compute_pinched_subset_and_lambdas` ValueError (L347), L517 의 False 가 나서 결정론적 TECH-팔 → FAIL 이 TECH-도구 ("도구를 고친다 · FAIL 로 바꾸지 않는다") 로 뒤집힘 · 고칠 문장 = agy 판정문 §2 의 §6-4 보충 두 문장 | `R3VA-P101` |
| B | Codex · P2 (V03-201) | 환경 바꿔 9 팔 규칙과 시도 상한이 따로 놀아, 이미 2 회인 팔이 환경 교체로 3 회가 됨 · 고칠 문장 = "환경 교체도 같은 핀의 횟수에 넣는다 …" | `R3VC-P201` |
| C | Codex · P2 (V03-202) | 동결 C-0 관측기는 `MemoryError` 와 `ArithmeticError` 를 모두 내부 오류 1 로 세고, r2 잠금 검사는 예외를 RuntimeError 로 감싼다 → 자원 ↔ 도구 가르기가 원인을 잃음 · 고칠 문장 = "관측 내부 오류로 세기 전에 MemoryError 를 구별 · 포장된 예외의 원인 보존 · 실제 투영 호출과 추가 관측 호출 분리" | `R3VC-P202` |
| D | Codex · P2 (R3P-201 잔여) | 걸음 번호를 보존한 채 서로 맞는 값 묶음을 맞바꾸면 줄 대조로 못 잡음 · 고칠 문장 = 한정 ("번호를 보존한 채 서로 일관된 값 묶음을 교환한 경우의 검출은 보장하지 않는다") 또는 호출 시점 순서 해시 대조 | `R3VC-P203` |
| E | agy · P2 (V03-P2-01) | PINCH 중 NaN 이면 동결 `_exact_pinch_window_stats` 가 `P_bar_W = -1.0` (유한 음수) 를 내고 `blade_projection_diag` 집계가 빠짐 → 감싸개가 이 값을 파생 결측으로 읽어야 함 (도구 단계) | `R3VA-P201` |
| F | Codex · P3 (V03-301) | S10 문턱은 0.05/1.5 (약 3.33 %) · 인쇄값 0.0333 과 판정이 갈리는 입력 있음 · S9 분모 0 = 대안 계산 불능 (비영 압착의 주판정은 FAIL) | `R3VC-P301` |
| G | Codex · P3 (V03-302) | 같은 걸음에 유한 좌표의 이탈과 비유한 `w_blade` 가 함께 있으면 TECH-팔 (§6-4 괄호 문구 보강) | `R3VC-P302` |
| H | agy · P3 (V03-P3-01) | 동결 `s3b._sanitize_json` 자기 재귀 (L156 · L158 · L160) 를 단순히 감싸면 NaN 하나가 세 번 기록 → 재귀 깊이 0 에서만 기록 (도구 단계) | `R3VA-P301` |
| I | agy · P3 (V03-P3-02) | `ldexp` 정규화 뒤 `ord_ok == True ∧ R is None` 은 float64 에서 도달 불가 (방어 규칙은 무해) → 단위 시험은 합성 출력으로 (도구 단계) | `R3VA-P302` |
| (보탬) | Codex Q5 | 정상 null 목록에 `ord_ok` 거짓인 R null 도 넣는다 · 원단위 R 을 다시 만들거나 null 만으로 TECH 를 내지 않는다 | (원장 번호 없음 · v0.4 에 넣음) |

## 3. 판정 · 우리 처분

- 두 창 결론이 갈렸다: Codex = GO · agy = 등록 v0.3 HOLD (A = P1) / C-0 README 보충 GO (두 창 같음).
- **우리 처분 (권고) = HOLD — 등록 v0.4 (문면만) → 두 창 좁은 재확인**.  A 는 판정 부류 (TECH-팔 → FAIL ↔ TECH-도구) 를 뒤집으므로 HOLD 규칙의 P1 이다.  고침은 문장 보충뿐이다 (새 MPM 런 0 · r3 코드 0 · 문턱 · 식 · 팔 · 시드 · dt · 걸음 무변경).

## 4. v0.4 고침 계획 (문면만)

| FIX | 닫는 것 | 내용 |
|---|---|---|
| FIX-1 | A (`R3VA-P101` · `R3A-101`) | §6-4 '먼저 가르기' 3 · '예외 귀속' · 대응표 TECH-도구 행 괄호 = agy 판정문 §2 의 문장 1 (걸음 도중 비유한에서 파생된 걸음 루프 뒤 예외 = TECH-팔 · 감싸개가 정제 전 기록과 예외 직전 입력의 비유한 여부를 함께 남김) · '정제 전 기록 · null 가르기' 의 `ke_release_start_sum_consistent` 구절 = 문장 2 (피연산자가 모두 유한할 때만 TECH-도구) · G (V03-302) 의 같은 걸음 문장을 같은 자리에 |
| FIX-2 | B · C | §6-4 '시도 한도' · '환경 바꿔 9 팔' 에 Codex 문장 (환경 교체도 같은 핀 횟수) · '예외 귀속' 에 Codex 문장 (MemoryError 먼저 구별 · 포장 예외 원인 보존 · 실제 투영 ↔ 추가 관측 호출 분리) |
| FIX-3 | D | §6-1 'L-A 교차 검사' 의 보장 문장을 Codex 한정 문장으로 좁힘 (Q2 = 1저자 · 순서 해시를 도구 요구로 둘지) |
| FIX-4 | F · Q5 | §6-7 · §5-0 의 S10 문턱 = 0.05/1.5 로 쓰고 S9 분모 0 = 계산 불능 · §6-4 정상 null 목록에 `ord_ok` 거짓 R null |
| FIX-5 | E · H · I | §11 (도구 · 시험 먼저) 에 도구 단계 요구로: `P_bar_W = -1.0` 파생 결측 읽기 · 정제 기록 = 재귀 깊이 0 에서만 · `ord_ok ∧ R null` 은 합성 출력 단위 시험 |

순서 = 1저자 → v0.4 (조수 · 문면만) → 두 창 좁은 재확인 (COAT3B0R3-V04-RECHECK) → 두 창 새 P1 0 → 1저자 비준 (등록 §10 Q1–Q14) → r3 도구 (시험 먼저).

## 5. 1저자 결정 (본 세션 보고에 같은 질문)

| Q | 질문 | 권고 | 틀리면 |
|---|---|---|---|
| Q1 | v0.4 (FIX-1–5 · 문면만) 를 만들고 두 창 좁은 재확인 | 예 | 안 고치고 비준하면, 걸음 도중 NaN 이 반복돼도 FAIL 이 아니라 '도구를 고친다' 로 분류되어 같은 실패를 계속 다시 돌리게 된다 |
| Q2 | R3P-201 잔여 (D) = 한정 문장으로 좁힘 (순서 해시는 넣지 않음) | 한정 문장 | 해시까지 넣으면 r3 도구 일이 늘고 · 주판정 (합 · 위반 수) 은 어차피 바뀌지 않는다 |
