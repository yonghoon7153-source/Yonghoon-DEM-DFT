# 좁은 재확인 요청 (Codex · agy 두 창) — 코팅 Stage 3B-0 r3 등록 초안 v0.3 + C-0 README 보충 (COAT3B0R3-V03-RECHECK-1216)

- 리뷰 핀 = 이 요청서를 담은 커밋 — sha 는 프롬프트에 적음 (가지 `claude/stoic-knuth-NObVQ-backup`).
- **요청 ID** = COAT3B0R3-V03-RECHECK-1216 · **지난 회차** = COAT3B0R3-PREREG-1216 (리뷰 핀 커밋 `a360abd40` · 요청서 `docs/reviews/rebuttal_coat3b0r3_prereg_request_20261216.md` · 판정 `docs/reviews/codex_review_coat3b0r3_prereg_20261216.md` (HOLD · P1 3) · `docs/reviews/agy_review_coat3b0r3_prereg_20261216.md` (HOLD · P1 2 · Antigravity 표지) · 대조표 `docs/reviews/rebuttal_compare_coat3b0r3_20261216.md` (§2 P1 합집합 · §4 FIX-1–5 · §5 Q1–Q3) · 1저자 12-16 *"ㅇㅇ 권고대로 해"*).
- **고친 것** (이 요청서와 같은 커밋 · 문면만 · 결과 0 건 · 새 MPM 런 0): 등록 초안 `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` v0.2 → v0.3 (같은 파일 · 바뀐 것 = 등록 §0-2 표 17 행) · C-0 README `docs/data/coating_stage3b0_c0_diag_20261215/README.md` 끝 '보충 12-16' 절 (15 줄 더함 · 0 줄 지움 · 1저자 Q3).
- **지금 상황**: r3 코드 0 줄 · r3 런 0 건 · s404 MPM 걸음 0.  지난 핀 `a360abd40` 부터 이 핀까지 코팅 쪽 변경 = 위 두 파일 + 이 요청서 + 지난 회차 반입 기록 (두 판정문 · 증거 · 대조표) 뿐이고, 그 밖은 공유 기록 · 설정 (원장 · 진행 기록 · CLAUDE.md 와 거기서 원문 그대로 옮긴 `docs/claude_md_archive/` · AGENTS.md · `.claude/` 설정 · 스킬 · 명령 · 규칙 점검 · 할 수 없는 일 목록 · doc_refs 예외표 · 웹앱 설명 쪽 참조 한 줄) 과 다른 트랙 (수영 Wave 1H · AVI) 이다 · `scripts/coating_*` · `scripts/test_coating_*` 0 줄 · `docs/data/` 는 이 README 15 줄뿐 (그 사이 `scripts/` 변경 = 다른 트랙 Wave 1H 도구 · 시험 둘) — 요청자 확인 = 바탕 `e61f54f08` + 이 커밋 (§3 범위).  이 재확인 (두 창 새 P1 0) 뒤 → 1저자 비준 (등록 §10 Q1–Q14) → 도구 · 시험 먼저 → 두 창 구현 재확인.
- **반박 창** = Codex · agy 두 창에 같은 요청서.  이번 회차의 다른 창 판정문은 열지 않는다 (지난 회차 판정은 배경으로 읽어도 됨) · agy = Antigravity 표지 (Codex verified 아님).
- **표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` (안) · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정" · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)".

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 각 창이 지난 회차에 낸 **P1 이 v0.3 문면으로 닫혔는가** — Codex `R3P-101` · `R3P-102` · `R3P-103` / agy `COAT3B0R3-P1-01` (원장 `R3A-101`) · `COAT3B0R3-P1-02` (원장 `R3A-102`) (각 창은 자기 지적만 · 닫힘 · 부분 · 열림) | 다른 창 지적의 처분 · 대조 (본 세션 몫) |
| **바뀐 문장만** (등록 §0-2 의 자리 · README 보충 절) 이 새 결함을 들였는가 — 판정 · 부류를 뒤집는 작은 반례 · 숫자 · 코드 자리 인용 · 표지 | 바뀌지 않은 절 · 지난 회차에 닫힌 항목 (새 반례가 있을 때만 적어 달라) |
| 고친 P2 · P3 문장이 그 창의 권고 문장 뜻과 맞는가 (원장 ID 별 · §1) | r3 도구 코드 · 시험 (아직 없다 · 다음 회차) · 1저자 비준 · 발사 |
| 원장 번호 없이 같은 자리에 넣은 Codex 판정문 Q 답 문장 (§1 끝 두 표 · §2) 이 판정과 어긋나지 않는가 | r2 판정 (`3B0_R2_HOLD` 그대로) · C-0 진단 판정 (개발 자료 · `verdict: null`) · C-0 원자료 · s404 기하 기록 (지난 회차 두 창 GO) · 서버 판 s404 기하 재현 (발사 전 점검 몫) |

## 1. 지적 → 고친 자리 (원장 ID → v0.3 자리)

v0.2 의 줄 번호는 v0.3 에서 바뀌었다 — 자리는 절 이름으로 적는다.  등록 §0-2 에 같은 표가 있다.

**P1 (두 창이 같은 결함 셋 · 두 창 수정 문장의 합집합 · 대조표 §2)**

| 원장 (바깥 ID) | 창 | 지적 (요지) | v0.3 자리 · 고친 요지 |
|---|---|---|---|
| `R3P-101` (Codex) · `R3A-102` ① (agy `COAT3B0R3-P1-02` ①) | Codex · agy | 전원 이탈 (`COMPLETE_ALL_EXITED`) 정상 완주가 '호출 수 == 걸음 수' 교차 검사로 TECH-도구 | §6-1 'L-A 교차 검사 → 기대 호출 수': s_last = 일곱 원판 모두 이탈이면 그 `exit_step` 의 최댓값 · 아니면 `steps_done` · 단계 [lo, hi] 기대 투영 수 = `max(0, min(hi, s_last) − lo + 1)` · 전체 = s_last (동결 r2 L1259–L1285 와 같은 식) · 마지막 이탈 걸음은 넣고 그 뒤 시계만 가는 걸음은 실호출 · 양수합에서 뺌 · 시계 = 전체 단계표 (정상 완주 상태에서만) · 이탈 원장과 어긋나면 TECH-도구 · 관측 누적 · 최대는 단계 전환에서 다시 0 으로 두지 않음 (Codex Q1) · R7 단계표 예 셋 · §11 대응표 시험 |
| `R3P-102` (Codex) · `R3A-102` ② · `R3A-101` 뒷부분 (agy P1-02 ② · P1-01 ②) | Codex · agy | 시간 만료 · PINCH / DWELL 이탈의 파생 결측이 원래 처분 (TECH-자원 · L FAIL) 보다 앞서 TECH-도구 · 한 걸음 NaN 의 합 비트 대조 실패가 TECH-팔을 덮음 | §6-4 대응표 머리 + 표 아래 **'먼저 가르기'** 1–5 (실행 기록으로 원인 · 마지막 완료 걸음 먼저 · 영수증이 없으면 팔 ID · 시도 · 입력 핀 · 종료 원인 · 자원 중단 = TECH-자원 · PINCH / DWELL 이탈 = L FAIL · 비유한 피연산자 = TECH-팔 · 그 파생 결측과 파생 비교는 행에 대지 않음 · 완주 검사는 `status ∈ {COMPLETE, COMPLETE_ALL_EXITED}` 일 때만 · 남은 독립 사유는 TECH-도구 > TECH-자원 > TECH-팔 > FAIL · 독립 기록 훼손 · 출처 불명 = TECH-도구 우선) · **'예외 귀속'** (`MemoryError` = TECH-자원 · 그 밖 = 예외 자리에서 바깥으로 첫 리포 모듈 · 걸음 루프 뒤 후처리 = TECH-도구) · §6-2 TECH (NEG 의 `n_unobserved` > 0 은 정상 완주 상태에서만) · §6-1 L-A (a) · 식 · 대응표 FAIL · TECH-도구 · TECH-자원 행 · §6-5 · §7 · §11 실행기 기록 · 대응표 시험 |
| `R3P-103` (Codex) · `R3A-101` 앞부분 (agy P1-01 ①) | Codex · agy | 동결 정제기가 `nan` · `±inf` 를 모두 `null` 로 바꾸고 `_verify_finite_gl` 이 키 없음 · `null` · 비유한을 한 사유로 묶어 '같은 비트' 반복 판정이 안 됨 | §6-4 **'정제 전 기록 · null 가르기'** (정제 전 읽기 전용 기록 = 칸 · 사유 코드 · 단계 · 걸음 · 종류 `nan` · `+inf` · `−inf` · 비교에 쓰는 유한값 `float.hex` · 읽는 자리 셋 · `NONFINITE_OR_MISSING_*` · `INVALID_BOOL_*` · r2 부울 셋 (`pinch_dwell_completed` · `adhesion.enabled` · `ke_release_start_sum_consistent`) 을 칸마다 가름 · 정상 null 목록 · 정제 전 기록이 없는 `null` = 미해결 TECH (부류 TECH-도구 · 반복 FAIL 로 추정하지 않음)) · 대응표 TECH-팔 행 ('같은 비트' = 정제 전 기록끼리 · 정상 null · 키 누락 · 증거 소실은 반복 일치 아님) · §11 · §12 적대 점검 3 |

**P2 · P3**

| 원장 (바깥 ID) | 창 · 등급 | 지적 (요지) | v0.3 자리 · 고친 요지 |
|---|---|---|---|
| `R3P-201` · `R3A-202` (agy P2-02) | Codex · agy · P2 | 합 · 횟수 · 최대 · 최대 위치가 같은 걸음 맞바꿈 · C-0 교차 검사 10 → 3 | §6-1 'C-0 교차 검사 10 개 모두 승계' · '양수 건 기록 · 순서' (줄마다 W_b == `cm.blade_work_step` · w_blade == (K_after − K_before) − W_b 비트 · 전체 걸음 엄격 증가) · '이 교차 검사가 잡는 것' · L-A (b) 판정 = 같은 호출 직접 비교 `n_viol_b == 0` 하나 · 비 최댓값 = 기록 보조 · §8-10 · §11 교차 검사 |
| `R3P-202` | Codex · P2 | W_b = 0 · K = 2⁻¹⁸ 에서 (b) 한계 × (1 ± 1e-9) 두 주입이 측정상 같은 값으로 통과 | §11 'L-A 변이' (주입 목표와 측정 순증분을 함께 · 기대는 측정값으로 · 측정값이 문턱 양쪽에 놓이는 경우 · K = 0 대조) |
| `R3P-203` (+ `R3A-205` 의 48c 몫) | Codex · P2 | 사전 측정 예시 ms (532.0 · 356.6 ms 까지 통과) 가 식과 다름 | §4-3 '숫자' (ms = 근삿값 · 판정 = '예측 × 1.5 ≤ 35.75 h' 식 하나 · 경계 531.987… · 356.579… · 643.990… ms · 같은 비율로 느려지면 R9 먼저 · probe36 만이면 R6) · §9 · §10 Q3 · §12 적대 점검 1 · R6 비 표기 1.418 → 1.4174… (참값 1.41748… · 셋째 자리 반올림이면 1.417 · 우리가 같이 고침) |
| `R3P-204` · `R3A-303` (agy P3-03) | Codex P2 · agy P3 | 기하 대조 허용 (엄격 상대 ↔ `test_07` 의 `max(1, \|ref\|)`) · `min_am_jn_node == raw` 표기 · r2 부울 셋 | §4-0 '발사 전 서버 재현' (실수 = 엄격 상대식 · 0 = 정확 일치 · 요약 칸 같음 ≠ 원판별 배치 같음 = 한정 · Codex Q7) · §6-1 식 (동결 r2 L900–L910 식 그대로) · §6-4 FAIL 행 · '정제 전 기록 · null 가르기' (r2 부울 셋) · §11 기하 |
| `R3P-205` · `R3A-205` (agy P2-05) | Codex · agy · P2 | S9 분모 (1 대 1.052 = 5.20 % · 4.94 %) · 기존 두 팔이 재현되면 S9 는 이미 거짓 · 물리 dt 교란 양방향 반례 · S10 · 48c 시간쌍 | §6-7 머리 (대안마다 국소값 + 전체 가상 판정 · 계산 불능 부호 = Codex Q6 · Q11) · 표 (s404 국소값 · 전체 가상 판정 두 칸) · S7 · S9 의 기존 팔 몫 · S9 = s404 분모 · 두 양 × 두 쌍 넷의 AND · S10 (Richardson 동등 · `ga` 3.33 %) · 계산 불가 목록에 48c 시간쌍 · §5-0 표 S10 행 · §5 (b) '이유' (두 명목 dt 결과의 상대차 · Codex Q5) · §8-5 (agy 반례 둘 = 알려진 한계) · §1 · §10 Q11 |
| `R3A-201` (agy P2-01) | agy · P2 | 혼합 TECH 전이의 총 시도 · '환경 바꿔 9 팔' 조건 · 예외 귀속 경계 | §6-4 **'시도 한도'** (같은 핀에서 팔당 실행 둘 · 혼합 전이 포함 · 둘째도 TECH 면 `3B0_R3_TECH_HOLD` · 같은 TECH-팔 반복만 FAIL · 고친 새 핀은 다시 셈 · Codex Q2 와 같은 뜻) · TECH-팔 · TECH-자원 행 · '예외 귀속' · 열람 경계 (환경 바꿔 9 팔 = 같은 환경으로 돌릴 수 없을 때 · 값 열기 전 사유 · 1저자 · 한 번 · 아홉 팔 모두) · §6-5 · §7 |
| `R3A-203` (agy P2-03) | agy · P2 | 18–48c 200 걸음 감싸개 시험이 PINCH 만 돌면 DWELL · RELEASE · HOLD_FREE 분기를 못 봄 | §11 '감싸개 있음 ↔ 없음' (네 단계 각 50 걸음 · 전원 이탈 · 조기 중단 분기 = 합성 영수증 시험) · §6-4 재생 대조 · §9 (50 걸음 뒤 · s404 전용 결함 = [미확인] · Codex Q3) |
| `R3A-204` (agy P2-04) | agy · P2 | 동결 GC-1 의 R = ∞ → `null` · `_rel_pair_strict(NaN, 0.0)` = `ZERO_DENOMINATOR` | §6-3 2 (시간쌍 = 두 값 유한일 때만) · 3 'R 의 `null` · 사유만 있는 출력' (`ord_ok` 참인 출력의 R `null` = ∞ · 원단위로 R 다시 셈 안 함 · 비유한 검사를 동결 함수 전에 · 사유만 있는 출력은 앞 검사가 부류 · Codex Q12) · §6-7 계산 불능 부호 · §11 GC-1 |
| `R3P-301` | Codex · P3 | `0.375 · dt36` 표기 끝자리 (…f12) ↔ D2 · D4 (…f13) · R2 도 1 ULP | §4-1 'dt 표기' (괄호 배수 = 설명용 · 명목 dt 정본 = `dt_CFL(c) × ν` 와 영수증 hex · 단계 dt = 단계 시간 / 걸음 수) |
| `R3P-302` | Codex · P3 | 완화 구간 '1.6775 미만' 이 좁음 · R8 전체를 이미 본 것으로 읽으면 §6-8 과 갈림 | §5 (f) 'R_min 숫자' ([1.677, R(0.5)) = [1.677, 1.677518557547…)) · §6-8 R7 행 (공통 계산 칸) · 표 아래 · §8-12 (R7 = 공통 계산 칸 · R8 = PINCH · DWELL 만) |
| `R3A-301` (agy P3-01) | agy · P3 | s101 압착 깊이 이중 반올림 0.1340 | §4-0 (0.1339 · 원값 0.1339483047) |
| `R3A-302` (agy P3-02) | agy · P3 | C-0 README §2-1 '63 칸' 기준 · §5 한계 셋 빠짐 | C-0 README 끝 '보충 12-16' 1 · 2 (원 문장 무변경) · 등록 §4-3 probe 기계 열쇠 |

**원장 번호 없이 같은 자리에 넣은 것 (Codex 판정문 Q 답의 권고 문장)**

| 출처 | v0.3 자리 · 요지 |
|---|---|
| Codex Q1 | §6-1 '합 · 호출' — 관측 누적 · 최대를 단계 전환에서 다시 0 으로 두지 않고 마지막 실제 호출까지 검사 |
| Codex Q2 | §6-4 '예외 귀속' — 같은 코어 예외의 반복 = 종류 · 모듈 · 단계 · 걸음 · 사유 · '정제 전 기록 · null 가르기' — 원 타입 · 키 먼저 (bool `False` 만 FAIL) · '시도 한도' · 환경 바꿔 9 팔 (R3A-201 과 같은 뜻) |
| Codex Q3 | §9 '재생 대조가 기록만' — 네 단계로 나눠도 50 걸음 뒤 · s404 전용 결함 = [미확인] |
| Codex Q5 | §5 (b) '이유' · §8-5 — 시간쌍 = '두 명목 dt 결과의 상대차 5 % 안' (시간 오차 자체가 아님) |
| Codex Q6 · Q11 | §6-7 — 계산 불능 부호 · 사유 (주판정 보존) · 대안마다 전체 가상 판정 · S7 · S9 의 기존 팔 몫 · S9 최솟값 \|a − b\| / (a + b) = 6.60 % · 18.23 % |
| Codex Q7 | §4-0 — 요약 칸이 같아도 원판별 (ID 순) 배치가 같다는 보증은 아님 (한정만 · 새 기록 없음) |
| Codex Q10 | §5 (e) — '가장 좁은 팔' 에 모집단 (r2 7 팔 안 C24 DT24 1.4e5 배 · C-0 8 팔까지 D4 1.1e5 배) |
| Codex Q12 | §6-3 3 (원단위 R 재계산 금지 · R `null` 은 입력 NaN 과 구별) · C-0 README 보충 3 (D0 한 칸 일치 ≠ 다른 격자 · 시드 재현 · s303 = 당시 계획 이력) |

## 2. 남긴 것 (알려진 한계 · 처분)

| 항목 | 처분 |
|---|---|
| '먼저 가르기' · 정제 전 비유한 기록 · 양수 건 기록 · 실행기 기록 | 문면 요구다 (r3 도구 없음) — 정상 null 목록 · 양수 건 기록의 줄 수 상한 · 동결 정제기를 감싸 읽는 방법 · 실행 기록 꼴은 도구 단계에서 고정하고 시험으로 보인다 (등록 §11 · §12 마지막 점검 12) = Q3 · Q4 |
| 물리 dt 교란 양방향 반례 (R3A-205) | 알려진 한계 (§8-5) · 관문 바꾸지 않음 · S10 은 보고만 (가상 판정표) |
| 요약 칸 대조 ↔ 원판별 배치 (Codex Q7) | 한정 문장만 · 원판 중심 대조는 넣지 않음 (리포에 중심 기록이 없어 새 기록이 필요 · 1저자 결정 몫) = Q6 |
| `ord_ok` 가 참이면서 R 이 `null` 인 GC-1 출력 | 크기 조정 뒤 0 < \|d2\| ≤ 1e-30 ∧ d1 · d2 > 0 ∧ d1_rel ≤ 0.15 일 때뿐이다 — 크기 조정 뒤 값이 O(1) 이라 실제로는 나기 어렵다 [추론] · 덧씌움 규칙은 방어로 둔다 |
| 점근 차수의 증명 (Codex Q4) | 열어 둔다 (§8-4 그대로) |
| 다음 등록 (r4) 의 s404 개별 결과 · 결측 처분 · 앙상블 규칙 (Codex Q6) | r4 등록 몫 (§5 (d) ② 그대로) |
| C-0 README 의 원 문장 (§2-1 · §5) | 고치지 않음 (1저자 Q3) — 보충 절이 뜻을 덧붙임 |

## 3. 요청자가 돌린 것 (요청자 보고 · 이 컨테이너 Python 3.11.18 · NumPy 2.4.6 · 새 MPM 걸음 0)

- §4 의 확인 명령 = rc 0 · 출력 요지: (1) R7 단계표 PINCH 1–54,962 · DWELL 54,963–61,640 · RELEASE 61,641–91,964 · HOLD_FREE 91,965–105,319 · s_last 105,318 → 단계별 [54,962 · 6,678 · 30,324 · 13,354] 합 105,318 · 105,319 → 합 105,319 · 91,964 → HOLD_FREE 0 · 500 → [500 · 0 · 0 · 0] · (2) 동결 정제기 = `nan` · `+inf` · `−inf` · `None` 넷 모두 `null` · `_verify_finite_gl` = 키 없음 · `None` · NaN 셋 모두 `NONFINITE_OR_MISSING_sum_pos_subproj` · `d_pl_sign_ok` 의 `False` · `0` · 문자열 셋 모두 `INVALID_BOOL_d_pl_sign_ok` · `max(nan, 0.0)` = nan · `_rel_pair_strict(NaN, 0.0)` = `ZERO_DENOMINATOR` · GC-1 (0.5, 0.45, 0.45) = R `null` · `ord_ok` 거짓 · (0, 0, 0) = `ZERO_OR_NONFINITE_SCALE` · (3) 경계 R9 531.98723 ms · R6 356.57989 ms · R3 643.99065 ms · v0.2 의 532.0 · 356.6 · 644.0 ms 에서 식 = 35.750858 · 35.752016 · 35.750519 h · (4) S9 최솟값 P_bar_W 6.5954 % · P_dwell 18.2300 % · (5) R(0.5) = 1.677518557547885 · (6) dt_CFL(24)/2 · dt_CFL(48)/2 = …f13 ↔ dt36 × 0.75 · × 0.375 = …f12 · (7) K = 2⁻¹⁸ 두 주입 측정 모두 3.166717376604927e-17 · K = 0 이면 3.166725397985237e-17 · 3.1667253916517857e-17 (한계 3.166725394818511e-17) · (8) 압착 깊이 s101 0.1339483047 · s202 0.1356334926 · s404 0.1335647495 · (9) S10 (s202) d2 1.7657 % · 참 · agy 반례 A 시간쌍 4.40 · 1.34 · 0.58 % · 사다리 R 1.879 · d2 3.19 % · (f2) 참 · B 4.11 · 1.94 · 1.13 % · R 1.606 · d2 2.58 % · 거짓 · (10) R2_REF 77 칸 · 메타 뺀 63 · 어긋남 0 · `env_host` 코어 48 · 팔 영수증 152 · probe 둘 `observer_consistent` 참 · 둘째 건 D3 1.591e-23 · D4 1.528e-23 · (11) (a) 여유 최소 r2 C24 DT24 141,377 배 · C-0 D4 109,936 배.
- 범위 (요청자 확인 = 바탕 커밋 `e61f54f08` 위에서): 이 요청서를 담은 커밋의 변경 = 등록 · C-0 README (15 줄 더함 · 0 줄 지움) · 이 요청서.  지난 핀 `a360abd40` 부터 `e61f54f08` 까지 `scripts/coating_*` · `scripts/test_coating_*` · `docs/data/` 변경 0 — 핀의 부모가 `e61f54f08` 이 아니면 그 사이 커밋은 §4 첫 명령으로 본다.
- 반입 (본 세션 12-16 · 우리 확인): 조수 커밋 (조수 작업 트리 · 부모 `e61f54f08`) 을 본 가지 `4333f23ee` 위에 cherry-pick -x → `bd4729032` · 그 사이 네 커밋 (`e4757a5d3` · `4382ed0e2` · `66c331d20` · `4333f23ee` = CLAUDE.md 정리) 의 변경 = CLAUDE.md · `docs/claude_md_archive/` 10 파일 · relay 스킬 · 진행 기록 · doc_refs 예외표 · 웹앱 설명 쪽 참조 한 줄 — `scripts/` · `docs/data/` 0 줄 (`git diff --name-only e61f54f08 4333f23ee`) · 리뷰 핀 = 그 뒤 원장 커밋 (R3P · R3A 20 건 claimed_fixed · 진행 기록 한 줄 · 이 줄) · 본 가지에서 §4 확인 스크립트 다시 돌림 = rc 0 · 출력 38 줄이 조수 출력과 같음.
- s404 흔적 검색 (아래 명령 · 이 핀) = 13 파일 — 사전 공격 리뷰 · 이 등록 · 지난 요청서 · s404 기하 기록 · 두 창 판정문 · 증거 (agy 스크립트와 그 출력 · Codex `scope.py` 와 그 출력) · 대조표 · 이 요청서 · C-0 README 보충 절 (등록 §4-0 v0.3 덧붙임과 같은 목록) — 모두 등록 · 리뷰 기록 · 기하 검사 (MPM 걸음 0) · 글자 검색뿐.
- `python3 scripts/check_doc_refs.py --quiet` = rc 0.

## 4. 돌릴 명령 (읽기만 · 서버 없이 · 리포 루트에서)

```bash
# 바뀐 범위 — 코팅 코드 0 줄 · docs/data 는 README 끝 15 줄 더함뿐
git diff --stat a360abd40 <핀> -- 'scripts/coating_*' 'scripts/test_coating_*' docs/data docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md
git diff a360abd40 <핀> -- docs/data/coating_stage3b0_c0_diag_20261215/README.md          # 더한 줄만 (끝)
git diff a360abd40 <핀> -- docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md # v0.3 의 바뀐 문장
sha256sum scripts/coating_mpm_stage3a.py scripts/coating_mpm_stage3b.py scripts/coating_mpm_impact_pilot.py scripts/coating_mpm_stage3b_r2.py scripts/coating_mpm_stage3b0_c0_diag.py

# s404 흔적 (파일 이름만 · 코팅 경로만 · Stage 2B 결과 제외)
git grep -lE "_S404\b|seed[\"']?[ =:]+404\b|\bs404\b" <핀> -- scripts 'docs/data/coating_*' docs/collab 'docs/reviews/*coat*' ':!docs/reviews/coating_mpm_cluster_stage2b_20261203/results*'

# v0.3 의 숫자 · 동결 함수 동작 (산술 · 저장값 · 기하만 · MPM 걸음 0)
python3 -I - <<'EOF'
import sys, json, math, glob
sys.path.insert(0, 'scripts')
import coating_mpm_stage3a as cm
import coating_mpm_stage3b as s3b
import coating_mpm_stage3b_r2 as r2
import coating_mpm_stage3b0_c0_diag as c0d
R2D = 'docs/data/coating_stage3b0_r2_20261214/return_406840/'
C0D = 'docs/data/coating_stage3b0_c0_diag_20261215/return_412184/'
# (1) R3P-101 · R3A-102: R7 단계표 · s_last 식
bounds, lo = [], 1
for name, n, _dt, _vx, _vy in r2.build_stage3b_r2_phases(0.5 * cm.dt_cfl(36)):
    bounds.append((name, lo, lo + n - 1)); lo += n
print('(1) R7 phases', bounds)
for s_last in (105318, 105319, 91964, 500):
    e = [max(0, min(hi, s_last) - l + 1) for _, l, hi in bounds]
    print('    s_last', s_last, 'per-phase', e, 'total', sum(e))
# (2) R3P-103 · R3A-101 · R3A-303 · R3A-204: 동결 정제기 · 헬퍼 · 동결 함수
print('(2) sanitize', s3b._sanitize_json({'nan': math.nan, '+inf': math.inf, '-inf': -math.inf, 'none': None}))
base = json.load(open(R2D + 'S3B0R2_C18_MU50_DT36_S202/arm_receipt.json'))['ledger_summary']
print('    base pass', s3b._verify_finite_gl(base)['pass'])
for lab, val in (('missing', KeyError), ('None', None), ('NaN', math.nan)):
    d = dict(base)
    if val is KeyError:
        d.pop('sum_pos_subproj')
    else:
        d['sum_pos_subproj'] = val
    print('    sum_pos_subproj', lab, s3b._verify_finite_gl(d)['errors'])
for lab, val in (('False', False), ('0', 0), ('str', 'False')):
    d = dict(base); d['d_pl_sign_ok'] = val
    print('    d_pl_sign_ok', lab, s3b._verify_finite_gl(d)['errors'])
print('    max(nan, 0.0)', max(math.nan, 0.0), '| rel_pair(NaN, 0.0)', r2._rel_pair_strict(math.nan, 0.0)['reason'])
g = r2._eval_gc1_scale_invariant(0.5, 0.45, 0.45)
print('    gc1(0.5,0.45,0.45) R', g['R'], 'ord_ok', g['ord_ok'], '| gc1(0,0,0)', r2._eval_gc1_scale_invariant(0.0, 0.0, 0.0).get('reason'))
# (3) R3P-203: §4-3 경계와 v0.2 의 ms 에서 식
ms = {p.split('/')[-2].split('_')[1]: json.load(open(p))['ms_per_step'] for p in sorted(glob.glob(C0D + 'C0D_*/diag_receipt.json'))}
db = json.load(open(C0D + 'c0d_dry_bench.json'))
VB = 0.017616606585441105; T = [0.145 / VB, 1.0, 0.08 / VB, 2.0]; d36 = float.fromhex('0x1.3a109b750f4b7p-12')
n = lambda c, nu: sum(math.ceil(t / (d36 * 36 / c * nu)) for t in T)
for a, c, nu, m, pc, old in (('R9', 48, .5, ms['D4'], 48, 532.0), ('R6', 36, .25, ms['D3'], 36, 356.6), ('R3', 36, .5, ms['D7'], 36, 644.0)):
    h = m * n(c, nu) / 3.6e6; p0 = db['probe%d' % pc]['ms_per_step']; lim = p0 * 35.75 / (1.5 * h)
    print('(3)', a, 'boundary %.5f ms ratio %.5f | at %.1f ms: 1.5x = %.6f h' % (lim, lim / p0, old, 1.5 * h * old / p0))
# (4) R3P-205 · Codex Q11: S9 최솟값 (s404 분모 · 두 쌍)
s = json.load(open(C0D + 'c0_diag_summary.json'))
t2 = {(r['cells'], r['nu_exact']): r for r in s['table_s202']}
t1 = {(r['cells'], r['nu_exact']): r for r in s['table_s101']}
for q in ('P_bar_W', 'P_dwell'):
    a, b = t2[(36, '1/2')][q], t1[(36, '1/2')][q]
    print('(4) S9 min', q, '%.4f %%' % (100 * abs(a - b) / (a + b)))
# (5) R3P-302: R(0.5) (6:4:3)
print('(5) R(0.5) 6:4:3 = %.15f' % ((6 ** .5 - 4 ** .5) / (4 ** .5 - 3 ** .5)))
# (6) R3P-301: dt hex
for c, mult in ((24, .75), (48, .375)):
    print('(6)', c, 'dt_CFL/2', (0.5 * cm.dt_cfl(c)).hex(), '| dt36 x', mult, (mult * cm.dt_cfl(36)).hex())
# (7) R3P-202: 양자화 (W_b = 0)
L = 1e-12 * 7 * cm.U_REF
for K in (2.0 ** -18, 0.0):
    print('(7) K', K, [repr((K + L * f) - K) for f in (1 + 1e-9, 1 - 1e-9)], 'limit', repr(L))
# (8) R3A-301: 압착 깊이 (기하만 · MPM 걸음 0)
for sd in (101, 202, 404):
    y = c0d.geom_report(seeds=(sd,), cells=(18,))['entries'][0]['y_top0']
    print('(8) s%d y_top0 %.10f depth %.10f' % (sd, y, y - 0.44))
# (9) R3A-205: S10 (s202) · agy 반례 둘
g = r2._eval_gc1_scale_invariant(*[t2[(c, '1/2')]['P_bar_W'] for c in (24, 36, 48)])
print('(9) S10 s202 d2 %.4f %% ga3.33 %s' % (100 * g['d2_rel'], abs(g['d2']) <= (0.05 / 1.5) * abs(g['x'][2])))
for name, sp, amp, pw in (('A', (0.500, 0.489, 0.478), 0.06, 3), ('B', (0.625, 0.583333, 0.5625), -0.06, 2)):
    half = [sp[i] + amp * ((36 / c) * 0.5) ** pw for i, c in enumerate((24, 36, 48))]
    quart = [sp[i] + amp * ((36 / c) * 0.25) ** pw for i, c in enumerate((24, 36, 48))]
    gg = r2._eval_gc1_scale_invariant(*half)
    f2 = gg['ga_ok'] and (gg['sat_ok'] or (gg['ord_ok'] and (gg['R'] is None or gg['R'] >= 1.677)))
    print('    ', name, 'pairs %', ['%.2f' % (100 * abs(quart[i] - half[i]) / abs(quart[i])) for i in range(3)], 'ladder R %.3f d2 %.2f %% f2 %s' % (gg['R'], 100 * gg['d2_rel'], f2))
# (10) R3A-302: 63 칸 · 기계 칸 · 둘째 건
tot = nonmeta = bad = 0
for aid, ref in c0d.R2_REF.items():
    rec = json.load(open(R2D + aid + '/arm_receipt.json'))
    for k, want in ref.items():
        if k in ('nu_exact', 'dt_hex'):
            continue
        tot += 1; nonmeta += k not in ('cells', 'seed')
        got = rec.get(k)
        bad += not ((isinstance(want, float) and isinstance(got, float) and got.hex() == want.hex()) or (not isinstance(want, float) and got == want))
print('(10) R2_REF cells', tot, 'non-meta', nonmeta, 'mismatch', bad)
print('     env_host cpus', json.load(open(C0D + 'env_host.json'))['os_cpu_count'], '| arm cpus', sorted({json.load(open(p))['env']['os_cpu_count'] for p in glob.glob(C0D + 'C0D_*/diag_receipt.json')}))
print('     probes observer_consistent', db['probe36']['observer_consistent'], db['probe48']['observer_consistent'])
for p in sorted(glob.glob(C0D + 'C0D_*/diag_receipt.json')):
    b = json.load(open(p))['observer']['blade_positive_work_by_phase']['PINCH']
    if b['n_w_blade_positive'] > 1:
        print('     second event', p.split('/')[-2].split('_')[1], 'n', b['n_w_blade_positive'], 'sum-max %.3e' % (b['sum_w_blade_positive'] - b['max_w_blade_positive']))
# (11) Codex Q10: (a) 여유
for lab, paths, key in (('r2', R2D + 'S3B0R2_*/arm_receipt.json', 'ledger_summary'), ('C-0', C0D + 'C0D_*/diag_receipt.json', 'ledger_pinch_dwell')):
    best = None
    for p in sorted(glob.glob(paths)):
        lp = json.load(open(p))[key]
        if lp['sum_pos_subproj'] > 0:
            mg = 1e-12 * max(lp['max_w_b'], 7 * cm.U_REF) / lp['sum_pos_subproj']
            cand = (mg, p.split('/')[-2])
            best = cand if best is None else min(best, cand)
    print('(11)', lab, 'tightest (a) margin %.0f' % best[0], best[1])
EOF
```

- 요청자 환경 = Python 3.11.18 · NumPy 2.4.6 (컨테이너).  위 명령은 저장값 · 산술 · 동결 순수 함수 · 기하 (`geom_report` · MPM 걸음 0) 만 쓴다.  지난 회차 두 창의 증거 스크립트 (`docs/reviews/agy_coat3b0r3_prereg_evidence_20261216/verify_coat3b0r3_prereg.py` · `docs/reviews/codex_coat3b0r3_prereg_evidence_20261216/` 의 넷) 는 v0.2 를 대상으로 쓴 것이다 — 다시 돌려도 되지만 v0.2 의 줄 번호 · 문면을 가리키는 줄은 v0.3 에서 바뀌었다.

## 5. 질문

| # | 질문 | 자리 |
|---|---|---|
| **Q1** | **P1 ① (Codex `R3P-101` · agy `COAT3B0R3-P1-02` ①)** — '기대 호출 수' (s_last = 일곱 원판 모두 이탈이면 그 `exit_step` 의 최댓값 · 아니면 `steps_done` · 단계 기대 = `max(0, min(hi, s_last) − lo + 1)` · 시계 = 전체 단계표 (정상 완주 상태에서만) · 이탈 원장 어긋남 = TECH-도구) 로 전원 이탈 정상 완주가 TECH-도구로 가는 길이 닫혔는가.  가장자리: 마지막 걸음 이탈 · RELEASE 끝 이탈 · 일곱이 모두 나간 뒤의 `TIME_LIMIT` (s_last = `last_exit_step` < `steps_done`) · 걸음 전 경로 `DOMAIN_EXIT_*` (`exit_step` = `steps_done` + 1) 에서 s_last = `steps_done` 이 맞는가. | 등록 §6-1 · §6-2 · §11 |
| **Q2** | **P1 ② (Codex `R3P-102` · agy P1-02 ② · P1-01 ②)** — '먼저 가르기' 1–5 가 사람 재량 없이 한 부류를 내는가 · 확인된 원인의 파생만 빼고 독립 기록 훼손은 그대로 TECH-도구로 남는가.  반례 후보: PINCH 이탈 + 독립 기록 훼손 · `TIME_LIMIT` 앞 걸음의 NaN · 같은 걸음의 NaN 과 이탈 · 영수증 없는 강제 종료 · 걸음 전 경로의 `DOMAIN_EXIT_RELEASE` · 걸음 루프 뒤 후처리 예외. | 등록 §6-4 · §6-2 · §6-5 · §7 |
| **Q3** | **P1 ③ (Codex `R3P-103` · agy P1-01 ①)** — 정제 전 읽기 전용 기록 + null 가르기 + '같은 비트' = 정제 전 기록끼리 로 결정론적 반복 FAIL 이 서는가.  Codex 가 고를 수 있다고 한 '정제 전 기록이 없는 칸 = 미해결 TECH (반복 FAIL 추정 없음)' 를 택했다 (부류 TECH-도구 · 남으면 `TECH_HOLD`) — 받아들일 만한가.  읽는 자리 셋 (관측기 같은 호출 값 · 관측기가 따로 셈한 하중 다섯 · 동결 정제기로 들어가는 값) 으로 모자라는 칸이 있는가.  r2 부울 셋의 가르기가 맞는가. | 등록 §6-4 · §11 |
| **Q4** | **시도 한도 (agy `R3A-201` · Codex Q2)** — 같은 핀에서 팔당 실행 둘 (혼합 전이 포함) · 둘째도 TECH 면 `TECH_HOLD` · 같은 TECH-팔 반복만 FAIL · 도구를 고친 새 핀은 다시 센다 — 세 번째 실행을 임의로 여는 길이 남았는가.  '환경 바꿔 9 팔' 조건 · 예외 귀속 (첫 리포 모듈 · `MemoryError` · 걸음 루프 뒤 후처리 = TECH-도구) 이 서는가. | 등록 §6-4 · §6-5 · §7 |
| **Q5** | **P2 · P3 문장** — 원장 ID 별로 고친 문장이 그 창의 권고 뜻과 맞는가 (§1 표).  특히 양수 건 기록 (줄마다 W_b · w_blade 다시 셈 · 걸음 순) 이 `R3P-201` 의 맞바꿈을 잡는가 · 측정 순증분 시험 (`R3P-202`) · ms 근삿값과 식 (`R3P-203` · R6 비 1.418 → 1.4174…) · 엄격 상대식 (`R3P-204`) · S9 · S10 · 전체 가상 판정 (`R3P-205` · `R3A-205`) · R `null` = ∞ 덧씌움 (`R3A-204`) · `min_am_jn_node` 식 (`R3A-303`) · 완화 구간 · 공통 계산 칸 (`R3P-302`) · dt 표기 (`R3P-301`) · 압착 깊이 (`R3A-301`). | 등록 §0-2 · §4 · §5 · §6 · §8 · §11 |
| **Q6** | **원장 번호 없이 넣은 것** — Codex Q1 · Q2 · Q3 · Q5 · Q6 · Q7 · Q10 · Q11 · Q12 의 문장 (§1 끝 표) 이 판정문 뜻과 어긋나는 곳이 있는가.  Q7 (원판 중심 대조) 은 한정 문장만 넣고 새 기록은 만들지 않았다 — 그것으로 되는가. | 등록 §4-0 · §5 · §6 · §9 · C-0 README 보충 3 |
| **Q7** | **C-0 README 보충** — '63 칸' 셈 · 빠진 한계 셋 · Codex Q12 의 두 줄이 원자료 · 코드와 맞는가 · 원 문장을 두고 끝에 덧붙이는 꼴로 충분한가.  (나) 의 '사전 측정과 팔 계산은 다른 기계 꼴에서 돌았을 수 있다' 를 [추론] 으로 둔 것이 맞는가. | `docs/data/coating_stage3b0_c0_diag_20261215/README.md` 끝 절 |

## 6. 지킬 것

- 서버에 접속하지 않는다 · 잡을 내거나 취소하지 않는다 · 새 시뮬레이션 런 없음 (읽기 · 산술 · 기하만 · 작은 합성 반례만).  r3 도구는 아직 없다 — 만들지 않는다.
- 문턱 · 정의 · 판정 · 숫자를 바꾸지 않는다.  동결 자산 (잠긴 3A · 3B · pilot · r2 모듈 · r2 실행기 · C-0 드라이버 · 실행기 · r2 · C-0 회수 원자료 · 기하 기록 둘) 0 바이트 무변경.
- **열지 말 것** (제한 자료 · 검색 명령 안에서 경로를 뺀다): Rint ② σ `verdict_results.json` · W_ad 23 런 ③ 판정 · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · 트랙 B 12-07 54 런 결과 `docs/data/req03_trackb_pellet_20261207/` · 수영 3D Wave 1H 14c 결과 · **Stage 2B 결과** `docs/reviews/coating_mpm_cluster_stage2b_20261203/results.md` · 같은 폴더 `results/`.
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 노드 이름 · 서버 별칭 · 개인 이름을 쓰지 않는다.
- HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만.  P2 · P3 = 알려진 한계로 적는다 (11-16 실행 우선).

## 7. 돌려받을 것

- 판정문 하나: 맨 위 결론 (GO / 조건부 GO / HOLD) 과 그 범위 · 지난 회차 자기 지적마다 닫힘 · 부분 · 열림 · 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값) · Q1–Q7 답 · 고칠 문장 제안 · 돌린 명령.
- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
- relay 꼴 Claude 인계 ZIP (판정문 · 증거 · 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지).

## 끝. 첫 프롬프트 (1저자가 앱에 붙여넣는 것 · relay 스킬 §5-1 + §5-2 꼴 · `<PIN>` = 이 요청서를 담은 커밋 · Claude 가 채워 드린다)

### Codex 반박 창

```
너는 1저자 (용훈) 의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   git fetch origin claude/stoic-knuth-NObVQ-backup
   그리고 claude/stoic-knuth-NObVQ-backup 의 <PIN> 에서 네 가지 codex/review-coat3b0r3-v03-1216 을 만든다.
2. 시작 전에 CLAUDE.md 와 .claude/skills/relay/SKILL.md 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = claude/stoic-knuth-NObVQ-backup (리뷰 핀 <PIN>) · 본 가지 = claude/stoic-knuth-NObVQ · 최신 인계 = docs/handoff_return_to_stoic_knuth_20261214.md.
   이 가지들과 claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋). 결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 서버 (kgy · gabia · ibb) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.

할 일 = 좁은 재확인 (반박 리뷰). 요청서 docs/reviews/rebuttal_coat3b0r3_v03_recheck_request_20261216.md
(요청 ID COAT3B0R3-V03-RECHECK-1216 · 리뷰 핀 = claude/stoic-knuth-NObVQ-backup 의 <PIN>) 를 읽고,
고친 사람의 설명이 아니라 diff · 출력 · 네가 직접 만든 작은 반례로 판정한다.
범위 = 요청서 §0 · §1 — 지난 회차 네 지적 (R3P-101 · R3P-102 · R3P-103 · R3P-201 – R3P-205 · R3P-301 · R3P-302) 이 닫혔는가 + 바뀐 문장만.
지난 회차 네 판정문 docs/reviews/codex_review_coat3b0r3_prereg_20261216.md 은 배경으로 읽어도 된다.
판정문 하나 = docs/reviews/codex_review_coat3b0r3_v03_recheck_20261216.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위
  - 지난 회차 네 지적마다 닫힘 · 부분 · 열림
  - 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값)
  - 요청서 Q1–Q7 답 · 닫힌 항목 · 닫지 않은 것 · 네가 돌린 명령
증거는 docs/reviews/codex_coat3b0r3_v03_recheck_evidence_20261216/ 에 바이트 그대로 둔다.
이번 회차 agy 판정문이 리포에 있어도 열어 보지 않는다.
열지 말 것 = 요청서 §6 의 제한 자료 — 검색 명령 안에서 경로를 뺀다.
ZIP 이름 = CODEX_COAT3B0R3-V03-RECHECK-1216_review.zip · 그 안 REVIEW.md 첫 줄 = [CODEX 독립 리뷰] COAT3B0R3-V03-RECHECK-1216 — <판정> · 둘째 줄 = 요청: docs/reviews/rebuttal_coat3b0r3_v03_recheck_request_20261216.md.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. '좁은 재확인' 이니 요청서가 정한 범위만 본다.
HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch <PIN>..codex/review-coat3b0r3-v03-1216) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```

### agy 반박 창

```
너는 1저자 (용훈) 의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   git fetch origin claude/stoic-knuth-NObVQ-backup
   그리고 claude/stoic-knuth-NObVQ-backup 의 <PIN> 에서 네 가지 agy/review-coat3b0r3-v03-1216 을 만든다.
2. 시작 전에 CLAUDE.md 와 .claude/skills/relay/SKILL.md 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = claude/stoic-knuth-NObVQ-backup (리뷰 핀 <PIN>) · 본 가지 = claude/stoic-knuth-NObVQ · 최신 인계 = docs/handoff_return_to_stoic_knuth_20261214.md.
   이 가지들과 claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋). 결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 서버 (kgy · gabia · ibb) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.

할 일 = 좁은 재확인 (반박 리뷰). 요청서 docs/reviews/rebuttal_coat3b0r3_v03_recheck_request_20261216.md
(요청 ID COAT3B0R3-V03-RECHECK-1216 · 리뷰 핀 = claude/stoic-knuth-NObVQ-backup 의 <PIN>) 를 읽고,
고친 사람의 설명이 아니라 diff · 출력 · 네가 직접 만든 작은 반례로 판정한다.
범위 = 요청서 §0 · §1 — 지난 회차 네 지적 (COAT3B0R3-P1-01 · P1-02 · P2-01 – P2-05 · P3-01 – P3-03) 이 닫혔는가 + 바뀐 문장만.
지난 회차 네 판정문 docs/reviews/agy_review_coat3b0r3_prereg_20261216.md 과 증거 스크립트는 배경으로 읽어도 된다.
판정문 하나 = docs/reviews/agy_review_coat3b0r3_v03_recheck_20261216.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위
  - 지난 회차 네 지적마다 닫힘 · 부분 · 열림
  - 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값)
  - 요청서 Q1–Q7 답 · 닫힌 항목 · 닫지 않은 것 · 네가 돌린 명령
증거는 docs/reviews/agy_coat3b0r3_v03_recheck_evidence_20261216/ 에 바이트 그대로 둔다.
이번 회차 Codex 판정문이 리포에 있어도 열어 보지 않는다. 판정문 머리에 Antigravity 표지를 단다 (Codex verified 아님).
열지 말 것 = 요청서 §6 의 제한 자료 — 검색 명령 안에서 경로를 뺀다.
ZIP 이름 = AGY_COAT3B0R3-V03-RECHECK-1216_review.zip · 그 안 REVIEW.md 첫 줄 = [AGY 독립 리뷰] COAT3B0R3-V03-RECHECK-1216 — <판정> · 둘째 줄 = 요청: docs/reviews/rebuttal_coat3b0r3_v03_recheck_request_20261216.md.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. '좁은 재확인' 이니 요청서가 정한 범위만 본다.
HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch <PIN>..agy/review-coat3b0r3-v03-1216) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```
