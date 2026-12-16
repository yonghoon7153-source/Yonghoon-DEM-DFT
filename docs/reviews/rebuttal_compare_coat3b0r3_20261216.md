# COAT3B0R3-PREREG-1216 두 창 대조표 (Codex · agy) — 2026-12-16

- 요청서: `docs/reviews/rebuttal_coat3b0r3_prereg_request_20261216.md` (등록 초안 v0.2 · 리뷰 핀 `a360abd40`)
- Codex 판정문: `docs/reviews/codex_review_coat3b0r3_prereg_20261216.md` (반입 `f46e1869c` · ZIP 426e94e8… · 해시 13/13 · stable patch-id 9ece6142… · 파일 9/9 같음)
- agy 판정문: `docs/reviews/agy_review_coat3b0r3_prereg_20261216.md` (반입 `1639be6d7` · ZIP 013ef97f… · 해시 7/7 · stable patch-id a5c919a3… = 우리 쪽 같음 · 파일 3/3 바이트 같음 · Antigravity 표지 · Codex verified 아님)
- agy 증거 재현 (우리 트리 · Python 3.11.18 · NumPy 2.4.6): `docs/reviews/agy_coat3b0r3_prereg_evidence_20261216/verify_coat3b0r3_prereg.py` 출력 = agy 출력과 환경 줄 하나만 다름 · 작업 트리 변화 없음
- 고정 표지 그대로: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` (안)

## 1. 대상별 판정

| 대상 | Codex | agy | 합친 판정 |
|---|---|---|---|
| 등록 초안 v0.2 | HOLD · 새 P1 3 | HOLD · 새 P1 2 (Codex 셋을 둘로 묶음) | HOLD · P1 은 같은 세 결함 · v0.3 문면 고침 + 좁은 재확인으로 닫을 수 있음 (둘 다 새 MPM 런 0) |
| C-0 원자료 (`docs/data/coating_stage3b0_c0_diag_20261215/`) | 수용 (`C2_CONDITION_MET` 재현) | GO (해시 11/11 · 평가 29/29 · `--verify-out` 참 · 핀 16/16 · R2_REF 77/77) | GO · r2 = `3B0_R2_HOLD` 유지 · C-0 = `diagnostic_only` |
| 관문 시드 `s404` 기하 기록 | 수용 (격자 넷 통과 · `ec23b080…`) | GO (교차 판 바이트 같음 · 규칙 4/4) | GO · 서버 판 (NumPy 1.26.4) 재현 = 발사 전 점검 몫 [미확인] |
| GC-1 (f) 선택 | (f2) 지지 · 점근 차수 증명은 열어 둠 | Q4 닫힘 (알려진 한계 확인) | (f2) 유지 · (b-ii) · (f2) · 새 시드 = 사후 선택이라고 계속 밝힘 |

## 2. P1 대조 (같은 결함 셋)

| 결함 | Codex | agy | 자리 (v0.2) | 두 창 수정안의 합집합 (v0.3 에 넣을 것) |
|---|---|---|---|---|
| ① 전원 이탈 뒤 정상 완주가 관측 호출 수 불일치로 TECH-도구 | R3P-101 | COAT3B0R3-P1-02 ① (`COMPLETE_ALL_EXITED`) | §6-1 L259 | 단계 [lo, hi] 기대 투영 수 = `max(0, min(hi, last_exit_step) − lo + 1)` · 시계는 전체 단계표와 대조 · 이탈 원장과 어긋나면 TECH-도구 |
| ② 중단 원인보다 그 결과로 생긴 결측이 앞섬 (TIME_LIMIT · PINCH/DWELL 이탈) | R3P-102 | COAT3B0R3-P1-02 ② + P1-01 뒷부분 (한 걸음 NaN → 합 비트 대조 실패가 TECH-팔을 덮음) | §6-2 L267 · §6-4 L288–295 · §11 L422 | 실행 기록으로 원인 · 마지막 완료 걸음을 먼저 확인 → 자원 중단 = TECH-자원 · PINCH/DWELL = L FAIL · 그 원인의 파생 결측에 완주 검사 안 함 · 완주 검사 (`n_unobserved` · 걸음 · `T_tot`) 는 `status ∈ {COMPLETE, COMPLETE_ALL_EXITED}` 때만 · 비유한 피연산자 = TECH-팔 먼저 · 파생 합 비교 생략 · 예외 귀속 (`MemoryError` → TECH-자원 · 그 밖 = 호출 스택의 첫 리포 모듈) · 독립 기록 훼손 · 출처 불명 = TECH-도구 우선 |
| ③ 비유한 값이 null 로 정제돼 재시도 신원이 사라짐 | R3P-103 | COAT3B0R3-P1-01 앞부분 (`_sanitize_json` · `NONFINITE_OR_MISSING_*` 한 사유) | §6-4 L289–294 · §11 L420–422 · L457 | 정제 전 읽기 전용 기록 (칸 · 사유 · 단계 · 걸음 · 종류 `nan/+inf/−inf` · 유한값 hex) · `INVALID_BOOL_*` · 비유한 · 결측 분리 (r2 부울 3곳 포함) · 정상 null · 키 누락 · 증거 소실은 반복 일치로 보지 않음 · 정제 전 기록이 없는 칸 = 반복 FAIL 추정 없이 미해결 TECH |

두 창은 재현 방법이 다르다 (Codex = 합성 영수증 · 동결 정제기 · agy = 동결 커널 경로 직접 재현). 결론은 같고 수정안은 서로 겹치며 어긋나는 곳이 없다.

## 3. P2 · P3 대조

| 내용 | Codex | agy | 관계 |
|---|---|---|---|
| 걸음 맞바꿈 반례 · L-A 교차 검사 축소 (C-0 10 → 3) | R3P-201 | COAT3B0R3-P2-02 | 같음 · agy 는 C-0 10 개 전체 승계도 요구 |
| 주입 목표 ↔ 측정 순증분 (W_b=0 · K=2⁻¹⁸) | R3P-202 | — | Codex 만 |
| 48c 예측 ms 예시 ↔ 공식 식 (×1.5 ≤ 35.75 h) | R3P-203 | COAT3B0R3-P2-05 일부 (48c 시간쌍 L345) | 겹침 |
| 상대 허용폭 정의 (상대 10⁻¹² ↔ `max(1,|ref|)`) | R3P-204 | COAT3B0R3-P3-03 (`min_am_jn_node` 1e-12 · r2 부울 3곳) | 같은 부류 · 다른 자리 |
| 가상 판정표 분모 · 두 쌍 동시 통과 (S9) | R3P-205 | COAT3B0R3-P2-05 (S10 `d2_rel ≤ 3.33 %` · 고정 ν 의 물리 dt 교란) | 같은 §6-7 · 다른 반례 |
| dt 배수 표기 (f12 ↔ f13) | R3P-301 | — | Codex 만 |
| 완화 구간 [1.677, 1.67751855755…) · 이미 본 칸 목록 | R3P-302 | (Q9 답과 일치) | Codex 만 |
| TECH 혼합 전이 재실행 상한 · '환경 변경 9 팔 재실행' 조건 · 예외 귀속 | — (Q3 근거에 R9 자원 실패 두 번 = TECH_HOLD) | COAT3B0R3-P2-01 | agy 만 · 뜻 같음 |
| 18–48c 200 걸음 감싸개 시험의 DWELL · RELEASE · HOLD_FREE 사각 | — | COAT3B0R3-P2-03 | agy 만 |
| `_eval_gc1_scale_invariant` R = inf → None · `_rel_pair_strict(NaN, 0.0)` 사유 역전 | — | COAT3B0R3-P2-04 | agy 만 (③ 과 같은 부류) |
| s101 압착 깊이 이중 반올림 0.1340 → 0.1339 (§4-0 L95) | — | COAT3B0R3-P3-01 | agy 만 · 우리 재현 0.1339483047 |
| C-0 README '63 칸' 기준 · 한계 셋 누락 | — | COAT3B0R3-P3-02 | agy 만 · README 보충 몫 |

## 4. v0.3 고침 계획 (안 · 1저자 결정 전)

- FIX-1 (P1 ①) · FIX-2 (P1 ②) · FIX-3 (P1 ③) = 위 §2 의 합집합 문장을 v0.2 의 해당 자리에 넣는다 · 결과 0 건 · MPM 런 0.
- FIX-4 (P2 문면) = R3P-201 · 202 · 203 · 204 · 205 · agy P2-01 · 02 · 03 · 04 · 05 를 문면으로 고친다 (실행 우선 11-16 Q2 = P2 는 HOLD 아님 · 그러나 문면이라 같이 고치는 비용이 작다).
- FIX-5 (P3) = R3P-301 · 302 · agy P3-01 · 03 은 초안에서 · agy P3-02 는 C-0 README 끝에 '보충 12-16' 절 (원 기록은 안 고침).
- 그 뒤 = 두 창 같은 요청서로 좁은 재확인 (P1 셋 닫힘 + 고친 곳만) → 비준 Q1–Q14 → 도구 (시험 먼저).
- 원장: Codex `R3P-101`–`R3P-302` (10) · agy `R3A-101`–`R3A-303` (10) = open (같은 커밋).

## 5. 사용자가 정할 것 — [코팅 r3]

- Q1. v0.3 범위 = P1 셋 + P2 · P3 문면까지 한 번에? — 권고: 예 (문면만 · 런 0). 틀리면: P2 · P3 를 빼면 도구 단계에서 같은 지적으로 한 회차가 더 돌고, 넣으면 재확인 범위가 넓어져 새 지적이 생길 수 있다.
- Q2. 좁은 재확인 = Codex · agy 두 창 같은 요청서? — 권고: 예 (12-14 편성). 틀리면: 한 창만이면 이번처럼 다른 각도로 찾은 결함을 놓칠 수 있다.
- Q3. C-0 README 보충 = 끝에 덧붙이는 절 (원 문장 그대로)? — 권고: 예. 틀리면: 원 문장을 고치면 두 창이 리뷰 핀 `a360abd40` 에서 본 README 와 지금 README 가 달라진다.
