# 반박 리뷰 요청 (Codex · agy 두 창) — 코팅 Stage 3B-0 r3 등록 초안 v0.2 + C-0 진단 원자료 + s404 기하 기록 (COAT3B0R3-PREREG-1216 · v0.2)

- 리뷰 핀 = 이 요청서를 담은 커밋 — sha 는 프롬프트에 적음 (가지 claude/stoic-knuth-NObVQ-backup).

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 반박) | 닫지 않는 것 |
|---|---|
| 등록 v0.2 의 판정 규칙 (L-A · NEG · C-2 · TECH ↔ FAIL · 판정 이름 · 발사 전 사전 측정식 · 관문 시드 규칙) 이 결과 전에 완결됐는가 — 결과를 본 사람이 고를 여지가 남았는가 | r2 판정 (`3B0_R2_HOLD` 그대로 · 다시 채점 없음) · r2 HOLD 봉인 |
| 등록이 내세우는 보장마다 깨지는 작은 반례가 있는가 (아래 Q 마다) | 3B-1 r3 등록 (3B-0 r3 판정 뒤) |
| (a)–(f) 권고가 C-0 전에 쓴 계획 문면 · 결과와 무관한 원칙에서 나왔는가, 이미 본 s202 결과를 따라 골랐는가 · 그 공개 (정직 기록 · 대안별 가상 판정표) 가 충분한가 | r3 도구 코드 · 시험 (아직 없다 · 다음 회차) |
| 숫자 (걸음 · dt · 비용 두 어림 · 사전 측정 숫자 · s202 칸 대입 값 · L-A 여유 배수 · R(p)) 가 원자료로 다시 나오는가 · 표지 ([관찰] · [추정] · [진단] · [미확인]) 가 제자리인가 | C-0 진단의 판정 (개발 자료 · `verdict: null`) |
| C-0 원자료가 README 가 말한 대로인가 · s404 기하 기록이 도구로 다시 나오는가 | 서버 실행 · 발사 · 1저자 비준 · 서버 판에서의 s404 기하 재현 (발사 전 점검 몫) |

## 1. v0.1 → v0.2 바뀐 것 (한 표)

v0.1 = 커밋 `f3c89cc97` (관문 시드 s303).  v0.1 은 내부 독립 사전 공격 리뷰 `docs/reviews/coating_stage3b0_r3_preattack_20261216.md` (커밋 `effc41fb1` · Codex · agy 아님 · P1 1 · P2 9 · P3 14) 를 받았고, 1저자 12-16 *"ㅇㅇ 권고대로"* 뒤 이 v0.2 로 고쳤다.  등록 §0-1 에 같은 표가 근거 자리와 함께 있다.

| # | 자리 | v0.1 | v0.2 |
|---|---|---|---|
| 1 | 관문 시드 | s303 (Stage 2B 에서 돎 · 두 초안 작성자가 2B 값을 봄) | **s404** — 404 → 505 → 606 차례로 등록 기하 규칙 첫 통과 (결과 전 규칙) · 12-16 검사 4/4 통과 (MPM 0) · 발사 전 서버 재현 조건 · s303 = 공개 이력 (PA-P203) |
| 2 | 48c 사전 측정 | "C-0 와 같은 규칙" — 글자대로면 C-0 probe 비에서 R9 37.87 h > 36 h | 예측 = 같은 칸 C-0 실측 걸음당 × (새 probe ÷ C-0 probe) × 걸음 · 발사 ⇔ 아홉 팔 × 1.5 ≤ 35.75 h · probe 시드 s202 (PA-P101) |
| 3 | (f) GC-1 | 3A-0 L261 = "p ≥ 0.5" · "C-0 영향 없음" | p ∈ [0.5, 3] · 위 끝은 GC-1 (12-09) 이 뗌 · 24 · 36 · 48c 의 위 끝 R ≤ 4.108 · s202 R 6.97 · 선택지 (f1) (f2) (f3) · "영향 있음" (PA-P201 · P302) |
| 4 | 정직 기록 | 엄격 대안 넷 | 아홉 (여덟이 s202 거짓) + 느슨한 셋 · **대안별 가상 판정표 = 의무 보고** (PA-P202) |
| 5 | TECH | 목록만 | TECH ↔ FAIL 대응표 · 결정론적 반복 = FAIL · 다시 한 번 · 같은 팔 두 번 TECH-자원 (`TIME_LIMIT` 포함) = `TECH_HOLD` (C 설계 안 바꿈) · TECH 동안 판정 · 사유 · 해시만 봄 (PA-P205 · P206) |
| 6 | 재생 대조 | 열쇠 = Python · NumPy · BLAS 판 | + BLAS 코어 · CPU 모델 · 양쪽 기록돼 같을 때만 TECH → 이 등록은 R7 · R8 기록만 · 감싸개 주 검사 = 네 격자 있음 ↔ 없음 시험 (PA-P207) |
| 7 | L-A | "한계보다 큰 주입은 FAIL" · 합만 | "투영 순 에너지 기준" 으로 좁힘 · 걸음 한계 = 날 투영만 · 네 부분 합 각각 · 저장된 합 = 네 부분 합 (PA-P208) |
| 8 | 시드 규칙 | 같은 등록 안 금지 | + 다음 등록은 s404 결과를 시드 집합에 반드시 넣음 (PA-P209) |
| 9 | Stage 2B | 결과 문서를 '읽기만' 으로 보냄 | 등록 (조건) 만 배경 · 결과 = 열지 말 것 (PA-P204) |
| 10 | 그 밖 (P3 · 초안 A) | — | NEG 코드 조건 + `n_unobserved` = TECH · GC-1 세부 (등호 · 1e-30 · ldexp · 덧씌움) · I_pinch 0 허용 · 사유 칸 · W_b 기록 · ULP 비 표지 · R7 r2 실측 7.51 h · 위험 절 · §8 한정 더함 (등록 §0-1 16 행) · `SELF-241` · 변이 고리 자리 · 한 걸음 NaN 시험 · 바탕 = 백업 가지 끝 `d2eaa10bd` · 결정 질문 Q1–Q14 |

## 2. 범위

- **요청 ID** = COAT3B0R3-PREREG-1216 (판 v0.2) · **지난 회차** = COAT3B0R2-HOLD-1214 (요청서 `docs/reviews/rebuttal_coating3b0r2_hold_request_20261214.md` · 판정 `docs/reviews/codex_review_coat3b0r2_hold_20261214.md` · `docs/reviews/agy_review_coating3b0r2_hold_20261214.md` · 대조표 `docs/reviews/rebuttal_compare_coat3b0r2_20261214.md`).
- **대상 (이번 판정)**:
  1. 등록 초안 `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` (v0.2 · 결과 0 건 · 1저자 비준 전).
  2. C-0 진단 원자료 `docs/data/coating_stage3b0_c0_diag_20261215/` (README · `return_412184/` = 팔 영수증 8 · 요약 · 사전 측정 · 환경 · `SHA256SUMS.txt`).
  3. 관문 시드 기하 기록 `docs/reviews/coating_stage3b0_c0_diag_20261215/geom_s404_20261216.json` (이 핀의 새 파일 · C-0 도구로 만든 기하만 · MPM 걸음 0).
- **읽기만 (배경 · 바꾸지 않음)**: 처분 계획 `docs/reviews/coating_3b0r2_hold_disposition_plan_20261215.md` · C-0 도구 README `docs/reviews/coating_stage3b0_c0_diag_20261215/README.md` (같은 폴더 = 실행기 · 블록 · s303 기하 기록) · r2 등록 `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (v3.2) · r2 회수 `docs/data/coating_stage3b0_r2_20261214/` · 3A-0 등록 `docs/reviews/coating_stage3a0_prereg_draft_20261206.md` (L261) · **Stage 2B 는 등록만** `docs/reviews/coating_mpm_cluster_stage2b_20261203/preregistration.md` (s303 이 다른 조건으로 돈 곳 · 조건 · 시드 목록만) · 사전 공격 리뷰 `docs/reviews/coating_stage3b0_r3_preattack_20261216.md` (v0.1 → v0.2 의 까닭 · 내부 리뷰라 독립 판정의 근거로 쓰지 말 것) · 따로 쓴 초안 A `docs/reviews/coating_stage3b0_r3_registration_draft_20261216_altA.md` · `docs/reviews/rebuttal_coat3b0r3_prereg_request_20261216_altA.md` (기록) · 코드 `scripts/coating_mpm_stage3a.py` · `scripts/coating_mpm_stage3b.py` · `scripts/coating_mpm_impact_pilot.py` · `scripts/coating_mpm_stage3b_r2.py` · `scripts/coating_mpm_stage3b0_c0_diag.py` · `scripts/coating_mpm_cluster_stage2b.py` (시드 생성기).
- **지금 상황**: 1저자 12-15 처분 계획 §9 Q1–Q7 *"다 권고대로"* → C-0 진단 (잡 412184 · 개발 자료 · 리뷰 없이 돈 블록) 회수 · 리포 평가기 재확인 → 진단 전 규칙 출력 `C2_CONDITION_MET` (P_bar_W 36 → 48c 상대 차 0.017657 ≤ 0.05) → 1저자 12-16 *"r3 등록도 권고대로 진행해"* → v0.1 → 사전 공격 리뷰 → 1저자 12-16 *"ㅇㅇ 권고대로"* → 이 v0.2.  **r3 코드 0 줄 · r3 런 0 건 · s404 MPM 걸음 0.**  이 반박 (두 창 P1 0) 과 1저자 비준 뒤에 도구 · 시험 (계획 §10 단계 3) 으로 간다.
- **반박 창** = Codex 반박 · agy 반박 두 창에 같은 요청서.  이번 회차의 다른 창 판정문은 리포에 있어도 열어 보지 않는다 (독립 · 지난 회차 판정은 배경으로 읽어도 된다).  agy 판정에는 Antigravity 표지를 단다 (Codex verified 아님).  두 판정은 본 세션이 대조표로 정리한다.
- **표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` (안) · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정" · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)".

## 3. 보아 줄 것 (질문 · 보장마다 작은 반례를 부탁한다)

| # | 질문 | 자리 |
|---|---|---|
| **Q1** | **L-A** — 좁힌 보장: "투영 순 에너지 기준으로, 날 투영 한 걸음의 양수분이 (b) 한계를 넘거나 네 투영의 양수분 합이 (a) 한계를 넘으면 FAIL · δ = 0 은 PASS".  깨지는 반례가 있는가 — ① 걸음마다 한계 아래로 잘게 나눈 주입 ② 같은 투영 안 한 마디 주입 < 다른 마디 소산 (등록 §8-9 가 이것을 정확히 말하나) ③ 날 밖 세 투영의 주입 ④ 단계 경계 · 마지막 걸음 ⑤ 두 걸음 값이 맞바뀐 기록 (합 같음).  네 부분 합 검사 (유한 · ≥ 0 · 저장된 합 = 네 부분 합 · 커널 순서 비트) 의 TECH-도구 대응이 맞는가.  r2 를 다시 채점하지 않는다는 선이 문서에서 지켜지는가. | 등록 §6-1 · §8-9 · §5 (e) · §11 |
| **Q2** | **TECH ↔ FAIL 대응표** — 결과를 본 사람이 판정을 바꿀 길이 남았는가 (작은 합성 시나리오로): 정직한 부호 `False` (헬퍼는 없음 · bool 아님과 같은 `INVALID_BOOL_*` 를 낸다) · NaN 관문 값 (한 번 · 같은 비트로 두 번) · 잠긴 코어 (걸음 전 · 걸음 도중) ↔ r3 코드 예외 · 표에 없는 사유 · 같은 팔 두 번 TECH-자원 (R9 의 `TIME_LIMIT` · C-1 · C-3 로 안 바꿈) · 환경을 바꾼 아홉 팔 다시 · TECH 동안 열람 경계 (판정 · 부류 · 사유 · 해시만) · `TECH_HOLD` 뒤 나머지 팔 값을 언제 여나.  부류 가르기가 사람 재량 없이 되는가. | 등록 §6-4 · §6-5 · §7 |
| **Q3** | **재생 대조 · 감싸개 검사** — 새 열쇠 규칙에서 이 등록의 R7 · R8 재생은 '기록만' 이 된다 (기준 영수증에 BLAS 코어 · CPU 모델이 없음).  감싸개가 격자 속도를 한 ULP 바꾸고 KE 를 같은 함수로 다시 재는 결함을 '감싸개 있음 ↔ 없음 비트 같음 (12c + 18 · 24 · 36 · 48c 각 200 걸음)' 시험이 잡는가 · 48c 에서만 나는 결함 · 같은 함수 (`cm.grid_ke`) 를 쓰는 교차 검사의 사각 (§8-10) 이 정직하게 적혔나. | 등록 §6-4 · §8-10 · §11 |
| **Q4** | **(f) GC-1 R 창** — 고친 인용 (3A-0 L261 = p ∈ [0.5, 3] · 위 끝 = GC-1 12-09 이 뗌 · d₁ ≤ 15 % = `COAT3A1-P2-01`) 이 맞는가.  R(p) 식이 이 사다리 (h ∝ 1/c · 6 : 4 : 3) 에 맞는가.  (f2) 권고 (R ≥ 1.677 · 위 끝 없음) 와 그 이유가 서는가 · 이미 본 s202 (R 6.97 · 겉보기 p ≈ 4.4 · (f3) 이면 거짓) 공개가 충분한가.  (f2) 를 통과하는 비수렴 꼴 · (f2) 가 거부하는 정직한 수렴 꼴의 작은 반례.  1.677 (= p ≥ 0.4991) 로 끊는 방향. | 등록 §5 (f) · §6-3 · §8-4 · §8-6 |
| **Q5** | **(b) 시간쌍** — 보장: "시간쌍 관문 = 그 양의 사다리 칸마다 (P_bar_W 24 · 36c · P_dwell 18 · 24 · 36c) · 48c 는 36c 쌍으로 대신 · 18c P_bar_W 시간 오차는 C-2 의 P_bar_W 판정을 바꾸지 못한다".  반례가 있는가.  48c 를 36c 쌍으로 대신하는 가정이 깨지는 꼴 (s202 P_dwell 시간쌍 2.17 → 1.68 → 2.92 % 처럼 단조가 아닐 때) · ν 고정 사다리 칸끼리 물리 dt 가 달라 (36 → 48c = dt36/2 ↔ 0.375 · dt36) 시간쌍은 모두 통과하는데 GC-1 이 갈리는 세 점. | 등록 §5 (b) · §6-3 · §8-5 |
| **Q6** | **(a) · (c) · (d) · (e) · 시드 규칙** — 계획 문면 · r2 지위로 정한 넷이 결과 전 규칙으로 정직한가.  '보고만' 칸 · 가상 판정표가 판정에 새어 드는 길이 있는가.  시드 규칙 (같은 등록 안 금지 · 다음 등록은 s404 결과를 시드 집합에 반드시 넣음 · 늘리면 앙상블 규칙을 결과 전에) 에 빈틈이 있는가. | 등록 §5 · §6-6 · §6-7 |
| **Q7** | **관문 시드 s404** — 고르는 규칙 (404 → 505 → 606 · 등록 기하 규칙 첫 통과 · 결과 전) 이 결과 고르기 길을 닫는가 · 기하 기록이 도구로 다시 나오는가 (§4 명령) · 코팅 경로에 s404 계산 흔적이 정말 없는가 (§4 명령 · 2B 결과 · 제한 자료 제외) · 발사 전 서버 재현 조건 (규칙 4/4 + 칸마다 상대 1e-12 · 어긋나면 1저자 · 505 로 저절로 넘기지 않음) 으로 충분한가. | 등록 §4-0 · §6-8 |
| **Q8** | **발사 전 사전 측정식 (PA-P101)** — 예측 = 같은 칸 C-0 실측 걸음당 (둘이면 큰 쪽) × (새 probe ÷ C-0 probe · R9 = 48c · 나머지 = 36c) × r3 걸음 · 발사 ⇔ 아홉 팔 모두 × 1.5 ≤ 35.75 h ∧ 메모리 · probe 시드 s202.  식이 정의되지 않는 칸 · 결과를 본 뒤 고를 여지 (probe 를 여러 번 돌려 좋은 값 고르기 등) 가 있는가 · 숫자 (비 1 이면 R9 30.50 h · probe48 ≤ 532.0 ms · C-0 의 '358.73 ms 고정' 식이면 37.87 h) 가 맞는가. | 등록 §4-3 · §4-2 |
| **Q9** | **이미 본 칸 / 결과 전 칸** — 결과 전 = s404 일곱 팔 (L · C) + R8 의 RELEASE · HOLD_FREE (L · NEG) 가 맞는가.  r2 · v2.3 · C-0 · 진단 영수증이 r3 판정에 새어 드는 길 (재생 기준 영수증은 sha256 핀으로만 읽고 관문 입력으로는 받지 않는다는 문장 포함). | 등록 §6-8 · §6-4 |
| **Q10** | **숫자** — 걸음 9/9 · dt 비트 (C-0 영수증 hex) · 비용 두 어림 · R7 r2 실측 7.51 h · R9 20.33 h · 48c 시간쌍 34.6–40.7 h · §5-0 표 · L-A 여유 배수 (5.4e4 – 1.1e5 · 1.4e5) · R(p) 값 · 사전 측정 숫자가 원자료로 다시 나오는가.  [추정] · [진단] · [미확인] 표지가 제자리인가. | 등록 §4 · §5-0 · §5 (e) · §12 |
| **Q11** | **정직 기록 · 가상 판정표** — 권고 묶음은 s202 칸에서 모두 참이고 엄격한 대안 아홉 가운데 여덟이 거짓이다 (W/2 만 참).  빠진 엄격 대안이 있는가.  가상 판정표 (S1–S9 · L1–L3) 가 'r3 판정이 너그러운 고르기 (또는 우리가 더한 엄격) 하나에 기대는지' 를 보이기에 충분한가 · 판정에 새지 않는가.  이 무늬를 '결과 맞춤' 으로 볼 근거가 있다면 어느 권고를 바꿔야 하는가 (대안 하나씩 · 그때 s404 판정의 뜻). | 등록 §1 · §5-0 · §6-7 |
| **Q12** | **C-0 원자료 · 코드 ↔ 문면** — C-0 README §2 의 재확인 (평가 칸 29 · 교차 검사 10 × 8 팔 · D0 비트 재생 · `C2_CONDITION_MET`) 과 §3-6 의 '가장 큰 날 양수 건 = 그 걸음 K_before 의 한 ULP − W_b (4/4)' 산술.  등록의 식 문장과 코드 (`_verify_finite_gl` · `evaluate_gc_ladder_posthoc` · `_eval_gc1_scale_invariant` · `_rel_pair_strict` · r2 NEG 절) 가 다른 곳 — 등호 · 허용 (GC-1 = 덧붙임 없음 · 시간쌍 = +1e-12) · 0 분모 · 비유한 · ≤ 0 · ldexp · \|d2\| ≤ 1e-30.  README §5 의 한계 밖에 빠진 것. | C-0 README · 등록 §6 |

## 4. 돌릴 명령 (읽기만 · 서버 없이 · 리포 루트에서)

```bash
# C-0 원자료 — 해시 · 재평가 (넷 다 출력만 · 파일을 쓰지 않는다)
( cd docs/data/coating_stage3b0_c0_diag_20261215/return_412184 && sha256sum -c SHA256SUMS.txt )
python3 -I scripts/coating_mpm_stage3b0_c0_diag.py --evaluate-only --out docs/data/coating_stage3b0_c0_diag_20261215/return_412184 --arm-set with_d4
python3 -I scripts/coating_mpm_stage3b0_c0_diag.py --verify-out --out docs/data/coating_stage3b0_c0_diag_20261215/return_412184 --arm-set with_d4
python3 -I scripts/coating_mpm_stage3b0_c0_diag.py --read-dry-bench docs/data/coating_stage3b0_c0_diag_20261215/return_412184/c0d_dry_bench.json

# 동결 코드 지문 · 이 핀의 변경 범위 (scripts · docs/data 는 0 줄이어야)
sha256sum scripts/coating_mpm_stage3a.py scripts/coating_mpm_stage3b.py scripts/coating_mpm_impact_pilot.py scripts/coating_mpm_stage3b_r2.py scripts/coating_mpm_stage3b0_c0_diag.py
git diff --stat <핀>^ <핀> -- scripts docs/data
git diff --stat <핀>^ <핀>

# 계획 문면 · C-0 시각 (결과 전 근거)
git log --format='%h %ad %s' --date=iso -- docs/reviews/coating_3b0r2_hold_disposition_plan_20261215.md docs/reviews/coating_stage3b0_c0_diag_20261215/README.md docs/data/coating_stage3b0_c0_diag_20261215/README.md
git show 658818e74:docs/reviews/coating_3b0r2_hold_disposition_plan_20261215.md | grep -n "격자마다 시간쌍\|시간 검사는 36c 쌍으로\|P_dwell 은 C-1 그대로"

# 관문 시드 기하 (MPM 걸음 0 · 파일을 쓰지 않음) — 도구 출력 = 기록 (바이트) · 규칙 4/4
python3 -I -c "
import sys, json; sys.path.insert(0, 'scripts'); import coating_mpm_stage3b0_c0_diag as d
for sd, f in ((404, 'geom_s404_20261216.json'), (303, 'geom_s303_20261215.json')):
    r = d.geom_report(seeds=(sd,), cells=(18, 24, 36, 48))
    t = open('docs/reviews/coating_stage3b0_c0_diag_20261215/' + f, encoding='utf-8').read()
    print(sd, 'byte_equal', json.dumps(r, indent=2, ensure_ascii=False, allow_nan=False) + '\n' == t, 'rule_pass', r['all_registered_grid_rule_pass'])
"

# s404 계산 흔적 (파일 이름만 · 코팅 경로만 · Stage 2B 결과 제외)
git grep -lE "_S404\b|seed[\"']?[ =:]+404\b|\bs404\b" <핀> -- scripts 'docs/data/coating_*' docs/collab 'docs/reviews/*coat*' ':!docs/reviews/coating_mpm_cluster_stage2b_20261203/results*'

# (f) R(p) 두 간격 — R(0.5) · R(3) · p → 0 극한
python3 -I -c "import math; R=lambda c,p:(c[0]**-p-c[1]**-p)/(c[1]**-p-c[2]**-p); [print(c, 'R(0.5)=%.6f'%R(c,0.5), 'R(3)=%.6f'%R(c,3), 'R(p->0)=%.6f'%(math.log(c[1]/c[0])/math.log(c[2]/c[1]))) for c in ((18,24,36),(24,36,48))]"

# 걸음 수 (네 단계 합 · r2 단계표 식) — 9 팔 + 48c ν 1/4
python3 -I -c "import math; VB=0.017616606585441105; T=[0.145/VB,1.0,0.08/VB,2.0]; d36=float.fromhex('0x1.3a109b750f4b7p-12'); [print(c,nu,sum(math.ceil(t/(d36*36/c*nu)) for t in T)) for c,nu in ((18,.5),(24,.5),(36,.5),(18,.25),(24,.25),(36,.25),(48,.5),(48,.25))]"

# 등록 §5-0 — s202 칸에 r3 규칙 · 대안 대입 (진단 · 판정 아님 · 동결 GC-1 출력에 R 창 덧씌움)
python3 -I - <<'EOF'
import sys, json, glob
sys.path.insert(0, 'scripts')
import coating_mpm_stage3b_r2 as r2
s = json.load(open('docs/data/coating_stage3b0_c0_diag_20261215/return_412184/c0_diag_summary.json'))
t = {}
for r in s['table_s202']:
    t.setdefault((r['cells'], r['nu_exact']), r)
def lad(q, cells, rmin, rmax=None):
    g = r2._eval_gc1_scale_invariant(*[t[(c, '1/2')][q] for c in cells])   # 동결 GC-1 (R >= 0.843 · d1 <= 15 %)
    ordr = g['ord_ok'] and g['R'] >= rmin and (rmax is None or g['R'] <= rmax)
    ok = g['ga_ok'] and (g['sat_ok'] or ordr)
    return 'd1 %.2f%% d2 %.2f%% R %.2f -> %s' % (100 * g['d1_rel'], 100 * g['d2_rel'], g['R'], ok)
def pair(q, c):
    p = r2._rel_pair_strict(t[(c, '1/2')][q], t[(c, '1/4')][q])
    return '%.2f%% -> %s' % (100 * p['rel_diff'], p['pass'])
print('관문 P_bar_W 24-36-48 R>=1.677       ', lad('P_bar_W', (24, 36, 48), 1.677))
print('f1    P_bar_W 24-36-48 R>=0.843       ', lad('P_bar_W', (24, 36, 48), 0.843))
print('f3    P_bar_W 24-36-48 R in [1.677,4.108]', lad('P_bar_W', (24, 36, 48), 1.677, 4.108))
print('관문 P_dwell 18-24-36 R>=0.843        ', lad('P_dwell', (18, 24, 36), 0.843))
for c in (18, 24, 36):
    print('pair', c, 'P_bar_W', pair('P_bar_W', c), '| P_dwell', pair('P_dwell', c),
          '| W/2', pair('P_bar_W_half', c), '| 2W', pair('P_bar_W_double', c))
print('a3    P_dwell 24-36-48 R>=1.677       ', lad('P_dwell', (24, 36, 48), 1.677))
print('c2    2W 24-36-48 R>=1.677            ', lad('P_bar_W_double', (24, 36, 48), 1.677))
print('c3    W/2 24-36-48 R>=1.677           ', lad('P_bar_W_half', (24, 36, 48), 1.677))
print('C-1   P_bar_W 18-24-36 R>=0.843       ', lad('P_bar_W', (18, 24, 36), 0.843))
for q in ('P_bar_W', 'P_dwell'):
    g = r2._eval_gc1_scale_invariant(*[t[(c, '1/4')][q] for c in (18, 24, 36)])
    print('nu1/4', q, '18-24-36 d2 %.2f%% -> %s' % (100 * g['d2_rel'], g['pass']))
pos = lambda paths, key: [p.split('/')[-2] for p in sorted(glob.glob(paths)) if json.load(open(p))[key]['sum_pos_subproj'] > 0.0]
print('L-C r2 양수 팔 ', pos('docs/data/coating_stage3b0_r2_20261214/return_406840/S3B0R2_*/arm_receipt.json', 'ledger_summary'))
print('L-C C-0 양수 팔', pos('docs/data/coating_stage3b0_c0_diag_20261215/return_412184/C0D_*/diag_receipt.json', 'ledger_pinch_dwell'))
EOF

# 등록 §4-3 — 사전 측정식의 숫자 (새 probe 비 = 1 일 때 · 산술)
python3 -I - <<'EOF'
import json, math
b = 'docs/data/coating_stage3b0_c0_diag_20261215/return_412184/'
ms = {d.split('_')[1]: json.load(open(b + d + '/diag_receipt.json'))['ms_per_step'] for d in (
    'C0D_D0_C18_DT36_S202', 'C0D_D1_C18_DT36H_S202', 'C0D_D2_C24_DT24Q_S202', 'C0D_D3_C36_DT36Q_S202',
    'C0D_D4_C48_DT48H_S202', 'C0D_D5_C18_DT36_S101', 'C0D_D6_C24_DT24H_S101', 'C0D_D7_C36_DT36H_S101')}
db = json.load(open(b + 'c0d_dry_bench.json'))
VB = 0.017616606585441105; T = [0.145 / VB, 1.0, 0.08 / VB, 2.0]; d36 = float.fromhex('0x1.3a109b750f4b7p-12')
n = lambda c, nu: sum(math.ceil(t / (d36 * 36 / c * nu)) for t in T)
arms = [('R1', 18, .5, max(ms['D0'], ms['D5']), 36), ('R2', 24, .5, ms['D6'], 36), ('R3', 36, .5, ms['D7'], 36),
        ('R4', 18, .25, ms['D1'], 36), ('R5', 24, .25, ms['D2'], 36), ('R6', 36, .25, ms['D3'], 36),
        ('R7', 36, .5, ms['D7'], 36), ('R8', 36, .5, ms['D7'], 36), ('R9', 48, .5, ms['D4'], 48)]
for a, c, nu, m, pc in arms:
    h = m * n(c, nu) / 3.6e6
    p0 = db['probe%d' % pc]['ms_per_step']
    print(a, n(c, nu), 'ratio1 %.2f h  x1.5 %.2f h  launch if probe%d <= %.1f ms (C-0 probe %.1f ms)' % (h, 1.5 * h, pc, p0 * 35.75 / (1.5 * h), p0))
r9 = db['ratio_48_over_36'] * db['anchor_ms_per_step_36c'] * n(48, .5) / 3.6e6
print('C-0 anchor form R9: %.2f h  x1.5 %.2f h' % (r9, 1.5 * r9))
EOF
```

- 요청자 환경 = Python 3.11.18 · NumPy 2.4.6 (컨테이너).  요청자 결과 (요청자 보고 · 12-16): `SHA256SUMS.txt` 11/11 OK · `--evaluate-only` = 요약과 평가 칸 29 개 같음 · `--verify-out` = `pass: true` · `--read-dry-bench` = `OK_D4_IN` · 동결 코드 핀 = C-0 요약 16/16 · 기하 = `404 byte_equal True rule_pass True` · `303 byte_equal True rule_pass True` · 흔적 검색 = 사전 공격 리뷰 · 이 핀의 등록 · 요청서 · s404 기하 기록뿐 (이 핀 앞에서는 사전 공격 리뷰 한 파일) · R(0.5) = 0.843039 · 1.677519 · R(3) = 1.947368 · 4.108108 · 걸음 = 52,660 · 70,213 · 105,319 · 105,319 · 140,425 · 210,635 · 140,425 · 280,848 · §5-0 대입 = 등록 §5-0 표와 같음 · 사전 측정 = R9 `ratio1 20.33 h  x1.5 30.50 h  launch if probe48 <= 532.0 ms` · R6 `<= 356.6 ms` · C-0 꼴 R9 `25.25 h  x1.5 37.87 h`.
- C-0 서버 판 = Python 3.10.20 · NumPy 1.26.4 (r2 와 같음) — 평가 · 산술은 저장된 값만 쓰므로 판 차이로 갈리지 않을 것으로 본다 [추론].  s404 기하는 생성기 난수를 다시 돌리므로 판 차이가 날 수 있다 [미확인] — 서버 재현은 발사 전 점검 몫 (등록 §4-0).  갈리는 곳이 있으면 짚어 달라.

## 5. 지킬 것

- 서버에 접속하지 않는다 · 잡을 내거나 취소하지 않는다 · 새 시뮬레이션 런 없음 (읽기 · 산술 · 기하만 · 작은 합성 반례만).  r3 도구는 아직 없다 — 만들지 않는다.
- 문턱 · 정의 · 판정 · 숫자를 바꾸지 않는다.  동결 자산 (잠긴 3A · 3B · pilot · r2 모듈 · r2 실행기 · C-0 드라이버 · 실행기 · r2 · C-0 회수 원자료 · 기하 기록 둘) 0 바이트 무변경.
- **열지 말 것** (제한 자료 · 검색 대상에서도 뺀다):
  - Rint ② σ `verdict_results.json` · W_ad 23 런 ③ 판정 · `docs/reviews/w_ad_req04_order_estimate_20261208.md`.
  - 트랙 B 12-07 54 런 결과 `docs/data/req03_trackb_pellet_20261207/`.
  - 수영 3D Wave 1H 14c 결과 (GPU 팔 · 결과 전 열람 경계).
  - **Stage 2B 결과** `docs/reviews/coating_mpm_cluster_stage2b_20261203/results.md` · 같은 폴더 `results/` (s303 의 다른 조건 값 — 2B 는 등록만 배경으로 읽는다).
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 노드 이름 · 서버 별칭 · 개인 이름을 쓰지 않는다.
- HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만.  P2 · P3 = 알려진 한계로 적는다 (11-16 실행 우선).

## 6. 돌려받을 것

- 판정문 하나: 맨 위 결론 (GO / 조건부 GO / HOLD) 과 그 범위 · 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값) · Q1–Q12 답 · 고칠 문장 제안 · 돌린 명령.
- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
- relay 꼴 Claude 인계 ZIP (판정문 · 증거 · 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지).
