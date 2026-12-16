# 좁은 재확인 요청 (Codex · agy 두 창) — 코팅 Stage 3B-0 r3 등록 초안 v0.4 (COAT3B0R3-V04-RECHECK-1216)

- 리뷰 핀 = 이 요청서를 담은 커밋 — sha 는 프롬프트에 적음 (가지 `claude/stoic-knuth-NObVQ-backup`).
- **요청 ID** = COAT3B0R3-V04-RECHECK-1216 · **지난 회차** = COAT3B0R3-V03-RECHECK-1216 (리뷰 핀 커밋 `7e31387a6` · 요청서 `docs/reviews/rebuttal_coat3b0r3_v03_recheck_request_20261216.md` · 판정 `docs/reviews/codex_review_coat3b0r3_v03_recheck_20261216.md` (GO · 새 P1 0 · P2 2 · P3 2) · `docs/reviews/agy_review_coat3b0r3_v03_recheck_20261216.md` (등록 v0.3 HOLD · 새 P1 1 · P2 1 · P3 2 · C-0 README 보충 GO · Antigravity 표지) · 대조표 `docs/reviews/rebuttal_compare_coat3b0r3_v03_20261216.md` (§2 새 지적 합집합 · §4 FIX-1–5 · §5 Q1 · Q2) · 1저자 12-16 *"다 권고대로"*).  그 전 회차 = COAT3B0R3-PREREG-1216 (리뷰 핀 `a360abd40` · 두 창 HOLD).
- **고친 것** (이 요청서와 같은 커밋 · 문면만 · 결과 0 건 · 새 MPM 런 0): 등록 초안 `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` v0.3 → v0.4 (같은 파일 · 바뀐 것 = 등록 §0-3 표 10 행 · v0.3 줄 22 줄을 고치고 25 줄을 더함 = §0-3 19 줄 · §11 6 줄).  C-0 README · 원자료 · 동결 자산 · `scripts/` 0 줄.
- **지금 상황**: r3 코드 0 줄 · r3 런 0 건 · s404 MPM 걸음 0.  지난 핀 `7e31387a6` 부터 바탕 `e21f1a447` 까지 코팅 쪽 변경 = 지난 회차 반입 기록 (두 판정문 · 증거 · 대조표) 뿐이고, 그 밖은 공유 기록 · 설정 (원장 · 진행 기록 · CLAUDE.md 와 거기서 원문 그대로 옮긴 `docs/claude_md_archive/` · doc_refs 예외표 · 위키 한 쪽 · 웹앱 설명 쪽 한 쪽 · 옮긴 참조를 따라 고친 설명 줄 셋 (`scripts/delarrard_3d.py` · `scripts/nested_cv_sat.py` · `scripts/porosity_physics_regression.py` 의 docstring · 주석 각 한 줄)) 과 다른 트랙 (수영 Wave 1H · AVI ep04) 이다 · 등록 초안 · C-0 README · `scripts/coating_*` · `scripts/test_coating_*` · `docs/data/` 0 줄 — 요청자 확인 = 바탕 `e21f1a447` + 이 커밋 (§3 범위).  이 재확인 (두 창 새 P1 0) 뒤 → 1저자 비준 (등록 §10 Q1–Q14) → 도구 · 시험 먼저 → 두 창 구현 재확인.
- **반박 창** = Codex · agy 두 창에 같은 요청서.  이번 회차의 다른 창 판정문은 열지 않는다 (지난 회차 판정은 배경으로 읽어도 됨) · agy = Antigravity 표지 (Codex verified 아님).
- **표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` (안) · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정" · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)".

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 각 창이 지난 회차에 낸 **이번 지적이 v0.4 문면으로 닫혔는가** — agy `R3VA-P101` (= COAT3B0R3-V03-P1-01 · `R3A-101` 잔여) / Codex `R3VC-P201` (V03-201) · `R3VC-P202` (V03-202) · `R3VC-P203` (R3P-201 잔여) · `R3VC-P301` (V03-301) · `R3VC-P302` (V03-302) (각 창은 자기 지적만 · 닫힘 · 부분 · 열림) | 다른 창 지적의 처분 · 대조 (본 세션 몫) |
| **바뀐 문장만** (등록 §0-3 의 자리 · 머리 줄 · §10 Q14) 이 새 결함을 들였는가 — 판정 · 부류를 뒤집는 작은 반례 · 숫자 · 코드 자리 인용 · 표지 · §6-4 와 §11 시험 거울의 어긋남 | 바뀌지 않은 절 · 지난 회차들에 닫힌 항목 (새 반례가 있을 때만 적어 달라) |
| 원장 번호 없이 같은 자리에 넣은 Codex Q5 문장 (정상 null 목록의 `ord_ok` 거짓 R) 이 판정문과 어긋나지 않는가 | agy `R3VA-P201` · `R3VA-P301` · `R3VA-P302` 의 닫힘 — 도구 단계 요구로 §11 에 옮겼다 · 닫힘 = r3 도구 구현 재확인 몫 · 이번에는 §11 문장이 그 창의 권고 뜻과 맞는지만 (바뀐 문장) |
| | r3 도구 코드 · 시험 (아직 없다 · 다음 회차) · 1저자 비준 · 발사 · r2 판정 (`3B0_R2_HOLD` 그대로) · C-0 진단 판정 (개발 자료 · `verdict: null`) · C-0 원자료 · C-0 README 보충 (지난 회차 두 창 GO) · s404 기하 기록 · 서버 판 s404 기하 재현 (발사 전 점검 몫) |

## 1. 지적 → 고친 자리 (원장 ID → v0.4 자리)

v0.3 의 줄 번호는 v0.4 에서 바뀌었다 (지난 회차 판정문의 L… 은 v0.3 기준) — 자리는 절 이름으로 적는다.  등록 §0-3 에 같은 표가 있다.

**이번에 닫는 것 (재확인 대조표 §4 FIX-1–4)**

| 원장 (바깥 ID) | 창 · 등급 | 지적 (요지) | v0.4 자리 · 고친 요지 |
|---|---|---|---|
| `R3VA-P101` (agy COAT3B0R3-V03-P1-01) · `R3A-101` 잔여 | agy · P1 | v0.3 §6-4 의 '걸음 루프 뒤 후처리 예외 = TECH-도구' · '`ke_release_start_sum_consistent` 의 bool `False` = TECH-도구' 가 동결 r2 (L215 · L347 · L517 · L593 · L594 · L611 · L612) 와 충돌 — 걸음 도중 비유한의 파생이 TECH-팔 → FAIL 을 TECH-도구로 뒤집음 | **FIX-1** — §6-4 대응표 TECH-도구 행 괄호 (유한한 입력에서 난 것만 · 파생은 TECH-팔) · '먼저 가르기' 3 (파생 목록에 피연산자가 비유한인 `False` · 그 비유한에서 파생된 걸음 루프 뒤 예외 · agy 문장 1) · '예외 귀속' (agy 문장 1 전문 — (ⅰ) r2 L593 · L594 · L611 · L612 의 `TypeError` · (ⅱ) `compute_lc_jn_corrected_lattice` (L581 → L271 → L215) · `compute_pinched_subset_and_lambdas` (L595 → L347) 의 `ValueError` = TECH-팔 · 유한한 입력의 후처리 예외만 TECH-도구 · 감싸개가 정제 전 기록과 예외 직전 입력의 비유한 여부를 함께 남기고 반복 대조는 그 기록 · 예외 사유로) · '정제 전 기록 · null 가르기' (읽는 자리에 '걸음 루프 뒤 후처리로 넘어가는 입력' · `ke_release_start_sum_consistent` 구절 = agy 문장 2: 피연산자 `ke_apic_release_start_per_disk` · `ke_release_start_cluster` 의 정제 전 기록이 모두 유한할 때만 TECH-도구 · 하나라도 비유한이면 TECH-팔) · §11 대응표 시험 한 구절 · §11 v0.4 시험 · §11 영수증 |
| `R3VC-P302` (Codex V03-302) | Codex · P3 | '먼저 가르기' 5 의 괄호 (v0.3 L330) 가 같은 걸음 비유한 좌표로 이탈을 판단할 가능성을 드는데, 걸음 뒤 경로에서 비유한 좌표는 이탈 검사보다 먼저 `ArithmeticError` 를 냄 | **FIX-1** — §6-4 '먼저 가르기' 5 괄호: "합성 기록에 유한 좌표의 이탈과 같은 걸음의 비유한 `w_blade` 가 함께 있어도 TECH-팔" + 근거를 코드대로 (3B L1399–L1400 이 L1567–L1579 보다 먼저 · 차례는 그대로) · §11 v0.4 시험 |
| `R3VC-P201` (Codex V03-201) | Codex · P2 | '환경 바꿔 9 팔' 과 시도 상한이 따로 적용되면 이미 2 회인 팔이 3 회가 됨 | **FIX-2** — §6-4 '시도 한도' 끝 + 열람 경계 '환경을 바꿔 아홉 팔' (환경 교체도 같은 핀의 횟수 · 이미 2 회 돈 팔이 하나라도 있으면 아홉 팔 환경 교체 불가 · 그때 풀리지 않은 TECH = §6-5 `3B0_R3_TECH_HOLD` · 다른 환경의 오류끼리 반복 FAIL 로 묶지 않음 · 같은 환경 불능 · 열람 전 사유 · 1저자 · 한 번 · 아홉 팔 조건은 그대로) · §11 v0.4 시험 |
| `R3VC-P202` (Codex V03-202) | Codex · P2 | 동결 C-0 관측기는 `MemoryError` · `ArithmeticError` 를 모두 내부 오류 1 로 세고 (C-0 L496–L505) r2 잠금 검사는 예외를 `RuntimeError` 로 감쌈 (r2 L398–L403) | **FIX-2** — §6-4 '예외 귀속' (관측 내부 오류로 세기 전에 `MemoryError` 먼저 = TECH-자원 · 포장된 예외의 원인 (원래 종류 · 자리) 을 실행 기록에 보존 · 실제 투영 호출 ↔ 관측용 추가 호출을 나눠 기록) · §11 v0.4 시험 · §11 영수증 |
| `R3VC-P203` (Codex R3P-201 잔여) | Codex · P2 | 걸음 번호를 보존한 채 서로 맞는 값 묶음 (`K_after` 와 `w_blade`) 을 맞바꾸면 줄 산술 · 순서 · 집계 대조가 모두 통과 | **FIX-3** (1저자 Q2 = 한정 문장 · 순서 해시는 넣지 않음) — §6-1 '이 교차 검사가 잡는 것' (판정문 수정안 두 문장 그대로 + 반례 · '독립 계산' → '줄 안에서 다시 셈한 값') · §8-10 (같은 한정 한 줄) |
| `R3VC-P301` (Codex V03-301) | Codex · P3 | S10 문턱 0.05/1.5 ↔ 인쇄값 0.0333 이 갈리는 입력 · S9 의 '어느 s404 값으로도' 가 분모 0 을 덮지 못함 | **FIX-4** — §5-0 표 S10 행 · 표 아래 (0.05/1.5 · 약 3.33 %) · §6-7 S10 (판정은 0.05/1.5 그대로 · 0.0333 으로 끊지 않음 · (1.10332, 1.03332, 1) 예) · S9 ('유한 양수인 어느 s404 값으로도' · s404 분모 0 = 대안 계산 불능 · 그때 비영 압착의 주판정은 FAIL) |

**도구 단계 요구로 §11 에 옮긴 것 (재확인 대조표 §4 FIX-5 · 닫힘 = 구현 재확인 몫)**

| 원장 (바깥 ID) | 창 · 등급 | 지적 (요지) | v0.4 자리 · 요지 |
|---|---|---|---|
| `R3VA-P201` (agy COAT3B0R3-V03-P2-01) | agy · P2 | PINCH 중 NaN 이면 `_exact_pinch_window_stats` 가 `P_bar_W = -1.0` 을 내고 `blade_projection_diag` 집계가 빠짐 | §11 v0.4 시험 셋째 — 정제 전 기록에 PINCH 비유한이 있으면 `P_bar_W*` (값이 −1.0 이든 유한 양수든) 와 빠진 집계를 '먼저 가르기' 3 의 파생 결측으로 읽음 · 합성 하중 시험 둘 (우리가 더 본 것: 앞쪽 창이 유한하면 −1.0 이 아니라 유한 양수가 나온다 · §3) |
| `R3VA-P301` (agy COAT3B0R3-V03-P3-01) | agy · P3 | 동결 `_sanitize_json` 자기 재귀 (3B L156 · L158 · L160) 를 단순히 감싸면 NaN 하나가 세 번 기록 | §11 v0.4 시험 넷째 — 재귀 깊이 0 (맨 위 호출) 에서만 한 번 돌아 기록 · 시험 = 기록 한 줄 |
| `R3VA-P302` (agy COAT3B0R3-V03-P3-02) | agy · P3 | `ord_ok` 참 ∧ R `null` 은 ldexp 정규화 뒤 float64 에서 도달 불가 | §11 v0.4 시험 다섯째 — 덧씌움 규칙은 방어로 그대로 · 그 경로의 단위 시험은 동결 함수 출력 사전을 합성해 넣음 |

**원장 번호 없이 같은 자리에 넣은 것 (Codex 판정문 Q5 의 권고 문장)**

| 출처 | v0.4 자리 · 요지 |
|---|---|
| Codex Q5 | §6-4 '정제 전 기록 · null 가르기' 정상 null 목록 — `ord_ok` 가 거짓인 GC-1 출력의 R (예: (1.01, 1, 1) · (1.03, 1, 1) = 둘 다 R `null` · `ord_ok` 거짓 · 포화 참 · 거짓) · 원단위 R 을 다시 만들거나 `null` 만으로 TECH 를 내지 않음 |

## 2. 남긴 것 (알려진 한계 · 처분)

| 항목 | 처분 |
|---|---|
| agy `R3VA-P201` · `R3VA-P301` · `R3VA-P302` | 도구 단계 요구 (§11) — 이번 v0.4 는 요구 문장만 · 닫힘 = r3 도구 구현 재확인 |
| `R3VC-P203` 의 호출 시점 순서 해시 대조 | 넣지 않음 (1저자 12-16 Q2) — 보장 문장을 한정으로 좁힘 · Codex 판정문대로 이 맞바꿈에서 (a) · (b) 판정과 하중은 바뀌지 않는다 |
| '먼저 가르기' · 정제 전 비유한 기록 · 예외 직전 입력 기록 · 포장 예외 원인 · 실행기 기록 | 문면 요구다 (r3 도구 없음) — 꼴은 도구 단계에서 고정하고 시험으로 보인다 (등록 §11 · §12 마지막 점검 12) |
| 등록 §4-0 의 s404 흔적 셈 (v0.3 덧붙임 · 'v0.3 커밋까지 13 파일') | 고치지 않음 — v0.3 시점 기록이다 · 그 뒤 재확인 판정문 · 증거 · 대조표 · 이 요청서가 더 걸린다 (모두 리뷰 기록 · MPM 걸음 0) |
| 물리 dt 교란 양방향 반례 · 점근 차수 · 요약 칸 대조 ↔ 원판별 배치 · r4 시드 규칙 | 지난 회차와 같음 (등록 §8-5 · §8-4 · §4-0 · §5 (d)) |
| C-0 README 의 원 문장 | 고치지 않음 (지난 회차 두 창 GO · 보충 절만) |

## 3. 요청자가 돌린 것 (요청자 보고 · 이 컨테이너 Python 3.11.18 · NumPy 2.4.6 · 새 MPM 걸음 0)

- §4 의 확인 명령 = rc 0 · 출력 요지: (1) S10 입력 (1.10332, 1.03332, 1) = d2_rel 0.033320 · 0.05/1.5 로 참 · 0.0333 으로 거짓 · `_rel_pair_strict(0.4901, 0.0)` = `ZERO_DENOMINATOR` (S9 의 s404 분모 0 = 계산 불능) · (2) (1.01, 1, 1) = R `None` · `ord_ok` 거짓 · 포화 참 · (1.03, 1, 1) = R `None` · `ord_ok` 거짓 · 포화 거짓 (둘 다 `ga_ok` 참) · (3) 하중 `[0.1, NaN, 0.2]` (걸음 시간 0.1 · W 0.15) = `P_bar_W` −1.0 · 꼬리 NaN · `[0.1, 0.1, 0.1, 0.1, NaN]` = `P_bar_W` 0.10000000000000005 · 꼬리 NaN · (4) L517 꼴 비교 (KE 합 NaN) = bool `False` · (5) `MemoryError` · `ArithmeticError` 모두 `Exception` 의 하위 (C-0 관측기의 `except Exception` 이 둘 다 잡는다).
- 지난 회차 agy 증거 `docs/reviews/agy_coat3b0r3_v03_recheck_evidence_20261216/verify_coat3b0r3_v03_recheck.py` 다시 = rc 0 · 출력 3,338 B · 저장 출력과 바이트 같음 · 표준 오류 0 B (`V03_P1_01_*` 일곱 줄 = r2 후처리 `TypeError` 넷 · L215 · L347 · L517 · `V03_P2_01` · `V03_P3_01` · `V03_P3_02` 한 줄씩).
- 코드 자리 대조 [코드 · 읽기만]: r2 L215 · L271 · L347 · L398–L403 · L517 · L527–L530 · L581 · L593 · L594 · L595 · L611 · L612 · L616–L617 · 3B L156 · L158 · L160 · L1213 · L1399–L1400 · L1567–L1579 · L1671–L1673 · L1920 · `scripts/coating_mpm_cluster_stage2c.py` L326 · C-0 L496–L505 — 등록 v0.4 가 인용한 자리와 같다.
- 범위 (요청자 확인 = 바탕 `e21f1a447` 위에서): 이 요청서를 담은 커밋의 변경 = 등록 초안 (+47 · −22 줄) · 이 요청서.  `git diff --stat 7e31387a6 e21f1a447 -- docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md docs/data/coating_stage3b0_c0_diag_20261215/README.md 'scripts/coating_*' 'scripts/test_coating_*' docs/data` = 빈 출력 (그 사이 등록 · C-0 README · 코팅 코드 · 원자료 0 줄) — 그래서 `git diff 7e31387a6 <핀> -- <등록>` 이 v0.3 → v0.4 그대로다.  핀의 부모가 `e21f1a447` 이 아니면 그 사이 커밋은 §4 첫 명령으로 본다.
- `python3 scripts/check_doc_refs.py --quiet` = rc 0.

## 4. 돌릴 명령 (읽기만 · 서버 없이 · 리포 루트에서)

```bash
# 바뀐 범위 — 코팅 코드 0 줄 · docs/data 0 줄 · 등록 초안만
git diff --stat 7e31387a6 <핀> -- 'scripts/coating_*' 'scripts/test_coating_*' docs/data docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md
git diff 7e31387a6 <핀> -- docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md   # v0.4 의 바뀐 문장 (v0.3 = 지난 핀 그대로)
sha256sum scripts/coating_mpm_stage3a.py scripts/coating_mpm_stage3b.py scripts/coating_mpm_impact_pilot.py scripts/coating_mpm_stage3b_r2.py scripts/coating_mpm_stage3b0_c0_diag.py

# 지난 회차 agy 증거 (동결 함수 동작 · 출력은 저장본과 바이트 같아야 한다)
python3 -I -u docs/reviews/agy_coat3b0r3_v03_recheck_evidence_20261216/verify_coat3b0r3_v03_recheck.py

# v0.4 에 더한 값 (산술 · 동결 순수 함수만 · MPM 걸음 0)
python3 -I - <<'EOF'
import sys, math
sys.path.insert(0, 'scripts')
import coating_mpm_stage3a as cm
import coating_mpm_stage3b as s3b
import coating_mpm_stage3b_r2 as r2
# (1) R3VC-P301: S10 문턱 0.05/1.5 ↔ 인쇄값 0.0333 · S9 분모 0
g = r2._eval_gc1_scale_invariant(1.10332, 1.03332, 1.0)
lim = abs(g['x'][2])
print('(1) S10 d2_rel %.6f | 0.05/1.5 %s | 0.0333 %s' % (g['d2_rel'], abs(g['d2']) <= (0.05 / 1.5) * lim, abs(g['d2']) <= 0.0333 * lim))
print('    S9 s404=0 denominator', r2._rel_pair_strict(0.4901, 0.0)['reason'])
# (2) Codex Q5: ord_ok 거짓인 R null (정상 null)
for x in ((1.01, 1.0, 1.0), (1.03, 1.0, 1.0)):
    g = r2._eval_gc1_scale_invariant(*x)
    print('(2)', x, 'R', g['R'], 'ord_ok', g['ord_ok'], 'sat_ok', g['sat_ok'], 'ga_ok', g['ga_ok'])
# (3) R3VA-P201: PINCH 하중 NaN → 창 최대 평균은 NaN 이 아님
for ps in ([0.1, math.nan, 0.2], [0.1, 0.1, 0.1, 0.1, math.nan]):
    o = s3b.s2c._exact_pinch_window_stats([0.1] * len(ps), ps, 0.15)
    print('(3)', ps, 'P_bar_W', o['max_p_blade_window_mean_over_sy'], 'tail', o['p_blade_pinch_tail_mean_over_sy'])
# (4) R3VA-P101 갈래 2: L517 꼴 비교는 비유한에서 bool False (None 아님)
ke_sum, kp = math.nan, 1.0
flag = bool(abs(ke_sum - kp) <= 1e-12 * max(1.0, abs(kp)))
print('(4) L517-form', flag, type(flag).__name__)
# (5) R3VC-P202: C-0 관측기의 except Exception 은 MemoryError 도 잡는다
print('(5) MemoryError is Exception', issubclass(MemoryError, Exception), '| ArithmeticError is Exception', issubclass(ArithmeticError, Exception))
EOF
```

- 요청자 환경 = Python 3.11.18 · NumPy 2.4.6 (컨테이너).  위 명령은 저장값 · 산술 · 동결 순수 함수만 쓴다.  지난 회차 두 창의 증거 (`docs/reviews/agy_coat3b0r3_v03_recheck_evidence_20261216/` · `docs/reviews/codex_coat3b0r3_v03_recheck_evidence_20261216/`) 는 v0.3 을 대상으로 쓴 것이다 — 다시 돌려도 되지만 v0.3 의 줄 번호 · 문면을 가리키는 줄은 v0.4 에서 바뀌었다.

## 5. 질문

| # | 질문 | 자리 |
|---|---|---|
| **Q1** | **agy `R3VA-P101`** — 네 갈래 반례 (r2 L593 · L594 · L611 · L612 의 `TypeError` · L215 · L347 의 `ValueError` · L517 의 `False`) 가 v0.4 문장으로 모두 TECH-팔 (같은 입력 두 번이면 FAIL) 로 가는가 · 유한한 입력의 후처리 예외와 피연산자가 모두 유한한 `False` 만 TECH-도구로 남는가 · 읽는 자리에 더한 '걸음 루프 뒤 후처리로 넘어가는 입력' 으로 모자라는 칸이 있는가. | 등록 §6-4 · §11 |
| **Q2** | **Codex `R3VC-P201` · `R3VC-P202`** — 환경 교체 문장 ('시도 한도' · 열람 경계) 으로 세 번째 실행 길이 닫혔는가 · '예외 귀속' 의 `MemoryError` 먼저 · 포장 예외 원인 · 실제 투영 ↔ 추가 관측 분리 문장이 판정문 뜻과 맞는가. | 등록 §6-4 · §11 |
| **Q3** | **Codex `R3VC-P203`** — §6-1 · §8-10 의 한정 문장이 판정문 수정안과 맞는가 (순서 해시는 넣지 않음 · 1저자 Q2) · 이 한정 아래 주판정 (합 · 위반 수) 을 바꾸는 남은 반례가 있는가. | 등록 §6-1 · §8-10 |
| **Q4** | **Codex `R3VC-P301` · `R3VC-P302` · Q5** — S10 0.05/1.5 · S9 '유한 양수인 어느 s404 값' · 분모 0 = 계산 불능 · 정상 null 의 `ord_ok` 거짓 R · '먼저 가르기' 5 괄호 (걸음 뒤 경로의 `ArithmeticError` 근거) 가 판정문 뜻과 맞는가. | 등록 §5-0 · §6-4 · §6-7 |
| **Q5** | **agy `R3VA-P201` · `P301` · `P302` (§11 로 옮김)** — 도구 단계 요구 셋의 문장이 권고 뜻과 맞는가 · 우리가 더 본 것 (앞쪽 창이 유한하면 `P_bar_W` 가 −1.0 이 아니라 유한 양수 → 값이 아니라 정제 전 기록으로 가름) 이 맞는가. | 등록 §11 |
| **Q6** | **두 창** — 바뀐 문장 (§0-3 의 자리 · 머리 줄 · §10 Q14) 이 판정 · 부류를 뒤집는 새 결함을 들였는가 · §6-4 와 §11 시험 거울이 서로 어긋나는 곳이 있는가. | 등록 §0-3 |

## 6. 지킬 것

- 서버에 접속하지 않는다 · 잡을 내거나 취소하지 않는다 · 새 시뮬레이션 런 없음 (읽기 · 산술 · 기하만 · 작은 합성 반례만).  r3 도구는 아직 없다 — 만들지 않는다.
- 문턱 · 정의 · 판정 · 숫자를 바꾸지 않는다.  동결 자산 (잠긴 3A · 3B · pilot · r2 모듈 · r2 실행기 · C-0 드라이버 · 실행기 · r2 · C-0 회수 원자료 · 기하 기록 둘) 0 바이트 무변경.
- **열지 말 것** (제한 자료 · 검색 명령 안에서 경로를 뺀다): Rint ② σ `verdict_results.json` · W_ad 23 런 ③ 판정 · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · 트랙 B 12-07 54 런 결과 `docs/data/req03_trackb_pellet_20261207/` · 수영 3D Wave 1H 14c 결과 · **Stage 2B 결과** `docs/reviews/coating_mpm_cluster_stage2b_20261203/results.md` · 같은 폴더 `results/`.
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 노드 이름 · 서버 별칭 · 개인 이름을 쓰지 않는다.
- HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만.  P2 · P3 = 알려진 한계로 적는다 (11-16 실행 우선).

## 7. 돌려받을 것

- 판정문 하나: 맨 위 결론 (GO / 조건부 GO / HOLD) 과 그 범위 · 지난 회차 자기 지적마다 닫힘 · 부분 · 열림 · 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값) · Q1–Q6 답 · 고칠 문장 제안 · 돌린 명령.
- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
- relay 꼴 Claude 인계 ZIP (판정문 · 증거 · 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지).

## 끝. 첫 프롬프트 (1저자가 앱에 붙여넣는 것 · relay 스킬 §5-1 + §5-2 꼴 · `<PIN>` = 이 요청서를 담은 커밋 · Claude 가 채워 드린다)

### Codex 반박 창

```
너는 1저자 (용훈) 의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   git fetch origin claude/stoic-knuth-NObVQ-backup
   그리고 claude/stoic-knuth-NObVQ-backup 의 <PIN> 에서 네 가지 codex/review-coat3b0r3-v04-1216 을 만든다.
2. 시작 전에 CLAUDE.md 와 .claude/skills/relay/SKILL.md 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = claude/stoic-knuth-NObVQ-backup (리뷰 핀 <PIN>) · 본 가지 = claude/stoic-knuth-NObVQ · 최신 인계 = docs/handoff_return_to_stoic_knuth_20261214.md.
   이 가지들과 claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋). 결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 서버 (kgy · gabia · ibb) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.

할 일 = 좁은 재확인 (반박 리뷰). 요청서 docs/reviews/rebuttal_coat3b0r3_v04_recheck_request_20261216.md
(요청 ID COAT3B0R3-V04-RECHECK-1216 · 리뷰 핀 = claude/stoic-knuth-NObVQ-backup 의 <PIN>) 를 읽고,
고친 사람의 설명이 아니라 diff · 출력 · 네가 직접 만든 작은 반례로 판정한다.
범위 = 요청서 §0 · §1 — 지난 회차 네 지적 (R3VC-P201 · R3VC-P202 · R3VC-P203 · R3VC-P301 · R3VC-P302 = 네 판정문의 V03-201 · V03-202 · R3P-201 잔여 · V03-301 · V03-302) 이 닫혔는가 + 바뀐 문장만.
지난 회차 네 판정문 docs/reviews/codex_review_coat3b0r3_v03_recheck_20261216.md 은 배경으로 읽어도 된다.
판정문 하나 = docs/reviews/codex_review_coat3b0r3_v04_recheck_20261216.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위
  - 지난 회차 네 지적마다 닫힘 · 부분 · 열림
  - 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값)
  - 요청서 Q1–Q6 답 · 닫힌 항목 · 닫지 않은 것 · 네가 돌린 명령
증거는 docs/reviews/codex_coat3b0r3_v04_recheck_evidence_20261216/ 에 바이트 그대로 둔다.
이번 회차 agy 판정문이 리포에 있어도 열어 보지 않는다.
열지 말 것 = 요청서 §6 의 제한 자료 — 검색 명령 안에서 경로를 뺀다.
ZIP 이름 = CODEX_COAT3B0R3-V04-RECHECK-1216_review.zip · 그 안 REVIEW.md 첫 줄 = [CODEX 독립 리뷰] COAT3B0R3-V04-RECHECK-1216 — <판정> · 둘째 줄 = 요청: docs/reviews/rebuttal_coat3b0r3_v04_recheck_request_20261216.md.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. '좁은 재확인' 이니 요청서가 정한 범위만 본다.
HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch <PIN>..codex/review-coat3b0r3-v04-1216) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```

### agy 반박 창

```
너는 1저자 (용훈) 의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   git fetch origin claude/stoic-knuth-NObVQ-backup
   그리고 claude/stoic-knuth-NObVQ-backup 의 <PIN> 에서 네 가지 agy/review-coat3b0r3-v04-1216 을 만든다.
2. 시작 전에 CLAUDE.md 와 .claude/skills/relay/SKILL.md 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = claude/stoic-knuth-NObVQ-backup (리뷰 핀 <PIN>) · 본 가지 = claude/stoic-knuth-NObVQ · 최신 인계 = docs/handoff_return_to_stoic_knuth_20261214.md.
   이 가지들과 claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋). 결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 서버 (kgy · gabia · ibb) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.

할 일 = 좁은 재확인 (반박 리뷰). 요청서 docs/reviews/rebuttal_coat3b0r3_v04_recheck_request_20261216.md
(요청 ID COAT3B0R3-V04-RECHECK-1216 · 리뷰 핀 = claude/stoic-knuth-NObVQ-backup 의 <PIN>) 를 읽고,
고친 사람의 설명이 아니라 diff · 출력 · 네가 직접 만든 작은 반례로 판정한다.
범위 = 요청서 §0 · §1 — 지난 회차 네 지적 (COAT3B0R3-V03-P1-01 · 그리고 §11 도구 단계 요구로 옮긴 V03-P2-01 · V03-P3-01 · V03-P3-02 는 문장 뜻만) 이 닫혔는가 + 바뀐 문장만.
지난 회차 네 판정문 docs/reviews/agy_review_coat3b0r3_v03_recheck_20261216.md 과 증거 스크립트는 배경으로 읽어도 된다.
판정문 하나 = docs/reviews/agy_review_coat3b0r3_v04_recheck_20261216.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위
  - 지난 회차 네 지적마다 닫힘 · 부분 · 열림
  - 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값)
  - 요청서 Q1–Q6 답 · 닫힌 항목 · 닫지 않은 것 · 네가 돌린 명령
증거는 docs/reviews/agy_coat3b0r3_v04_recheck_evidence_20261216/ 에 바이트 그대로 둔다.
이번 회차 Codex 판정문이 리포에 있어도 열어 보지 않는다. 판정문 머리에 Antigravity 표지를 단다 (Codex verified 아님).
열지 말 것 = 요청서 §6 의 제한 자료 — 검색 명령 안에서 경로를 뺀다.
ZIP 이름 = AGY_COAT3B0R3-V04-RECHECK-1216_review.zip · 그 안 REVIEW.md 첫 줄 = [AGY 독립 리뷰] COAT3B0R3-V04-RECHECK-1216 — <판정> · 둘째 줄 = 요청: docs/reviews/rebuttal_coat3b0r3_v04_recheck_request_20261216.md.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. '좁은 재확인' 이니 요청서가 정한 범위만 본다.
HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch <PIN>..agy/review-coat3b0r3-v04-1216) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```
