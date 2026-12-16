[AGY 독립 리뷰] COAT3B0R3-V04-RECHECK-1216 — 등록 초안 v0.4 GO (새 P1 0건 · 새 P2 0건 · 새 P3 3건 · 기존 agy P1 닫힘 · §11 이관 3건 문장 일치)
요청: docs/reviews/rebuttal_coat3b0r3_v04_recheck_request_20261216.md
표지: Antigravity 독립 반박 (Codex verified 아님 · 리뷰 핀 claude/stoic-knuth-NObVQ-backup @ b0cc396bd7c748f9ac20b864c930e886a5fa813c)

> **보존 표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` (안) · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정" · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)".
> **작업 경계**: 새 MPM 시뮬레이션 런 0건 · r3 코드 작성 0줄 · 동결 자산 0바이트 무변경 · 계산 서버 접속/잡 발사/취소 0건 · 이번 회차 Codex 판정문 및 요청서 §6 제한 자료 미열람 · 로컬 가지 `agy/review-coat3b0r3-v04-1216` 전용 (push 없음).
> **증거 스크립트 및 출력**: `docs/reviews/agy_coat3b0r3_v04_recheck_evidence_20261216/verify_coat3b0r3_v04_recheck.py` · `verify_coat3b0r3_v04_recheck_output.txt` (Python 3.14.10 · NumPy 2.5.4 · 2회 연속 실행 `RUN1 == RUN2` 바이트 일치 · `1,600 B` · stderr `0 B`).

---

## 0. 결론과 범위

| 대상 | 판정 | 근거 요약 |
|---|---|---|
| **코팅 Stage 3B-0 r3 등록 초안 v0.4** (`docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md`, `7e31387a6..b0cc396bd`, `+47/-22` 줄) | **GO** | **새 P1 = 0건 · 새 P2 = 0건 · 새 P3 = 3건 (비차단 · 알려진 한계 / 도구 단계 구현 참고)**. 지난 회차 agy 유일 차단 지적 `COAT3B0R3-V03-P1-01` (원장 `R3VA-P101` · `R3A-101` 잔여) 의 4갈래가 §6-4 대응표·'먼저 가르기' 3·'예외 귀속'·'정제 전 기록 · null 가르기' 및 §11 시험 거울로 빠짐없이 닫혔다 `[직접 재현 · 원자료 대조]`. §11 도구 단계 요구로 이관된 3건(`V03-P2-01` · `P3-01` · `P3-02`) 문장도 권고 뜻과 일치한다(닫힘 판정은 r3 도구 구현 재확인 몫). 다른 바뀐 문장(`R3VC-P201`–`P203`, `P301`–`P302`, Codex Q5 정상 null) 에서도 판정·부류를 뒤집는 새 결함이나 §6-4 ↔ §11 어긋남이 없다 `[직접 재현]`. 1저자 비준(등록 §10 Q1–Q14) 및 r3 도구·시험 구현 단계 진입 가능 (비준·GO 결정은 1저자 몫). |
| **C-0 진단 README · 원자료 · 동결 코팅 코드 5종** | **무변경 유지 (범위 외 · 지난 회차 GO 보존)** | `7e31387a6..b0cc396bd` 에서 `scripts/coating_*` · `scripts/test_coating_*` · `docs/data/` 변경 0줄 · 동결 5스크립트 SHA-256 5/5 일치 `[직접 재현]`. |

---

## 1. 지난 회차 agy 지적 4건 판정 (`COAT3B0R3-V03-RECHECK-1216` → v0.4)

| 지난 회차 ID (원장 ID) | 등급 | 판정 | v0.4 자리 및 검증 근거 |
|---|---|---|---|
| `COAT3B0R3-V03-P1-01` (`R3VA-P101` · `R3A-101` 잔여) | P1 | **닫힘** | ① §6-4 대응표 `TECH-도구` 행 괄호를 *"유한한 입력에서 난 것만"* 으로 한정하고 파생 예외를 `TECH-팔` 로 명시. ② '먼저 가르기' 3 및 '예외 귀속' 에 (ⅰ) `r2` L593·L594·L611·L612 `float(None)` `TypeError`, (ⅱ) `compute_lc_jn_corrected_lattice` (`r2` L581 → L271 → L215 `ValueError: non-finite …`) 및 `compute_pinched_subset_and_lambdas` (`r2` L595 → L347 `ValueError: invalid per-disk input …`) 을 명시적으로 `TECH-팔` 로 귀속하고 유한 입력 후처리 예외만 `TECH-도구` 로 유지. ③ '정제 전 기록 · null 가르기' 읽는 자리에 '걸음 루프 뒤 동결 r2 후처리로 넘어가는 입력' 을 추가하고, `ke_release_start_sum_consistent` 의 `bool False` 를 피연산자(`ke_apic_release_start_per_disk` · `ke_release_start_cluster` 의 정제 전 기록)가 모두 유한할 때만 `TECH-도구`, 비유한이 있으면 `TECH-팔` 로 고정. ④ 동결 `r2` 0바이트 무변경 상태에서 모듈 전역 읽기 전용 훅으로 예외 직전 입력 비유한 포착 시 트레이스백 최내부 프레임이 여전히 `coating_mpm_stage3b_r2.py` (L215/L347) 에 남음을 확인(`R3VA_P101_HOOK_FEASIBILITY`) `[직접 재현]`. ⑤ §11 대응표 시험 · v0.4 시험 · 영수증 요구에 4갈래 모두 거울 반영 `[원자료 대조]`. |
| `COAT3B0R3-V03-P2-01` (`R3VA-P201`) | P2 | **문장 뜻 일치 (§11 이관 · 닫힘은 구현 재확인 몫)** | §11 v0.4 시험 셋째에서 `[0.1, NaN, 0.2]` (`P_bar_W = -1.0`) 뿐 아니라 요청자가 추가 발굴한 `[0.1, 0.1, 0.1, 0.1, NaN]` (앞쪽 창이 유한해 `P_bar_W = 0.10000000000000005` 유한 양수 · 꼬리 `NaN`) 까지 함께 검증하고, 값이 −1.0 이든 유한 양수든 정제 전 기록의 PINCH 비유한으로 '먼저 가르기' 3 의 파생 결측으로 읽도록 강화했다(`REQ4_3_PINCH_NAN`) `[직접 재현 · 원자료 대조]`. |
| `COAT3B0R3-V03-P3-01` (`R3VA-P301`) | P3 | **문장 뜻 일치 (§11 이관 · 닫힘은 구현 재확인 몫)** | §11 v0.4 시험 넷째에서 동결 `s3b._sanitize_json` 자기 재귀(L156/L158/L160) 를 정확히 인용하고, 재귀 깊이 0(최상위 호출) 에서만 트리를 1회 순회해 `{"a": [NaN]}` 에 기록 1줄이 남는 시험을 요구했다 `[직접 재현 · 원자료 대조]`. |
| `COAT3B0R3-V03-P3-02` (`R3VA-P302`) | P3 | **문장 뜻 일치 (§11 이관 · 닫힘은 구현 재확인 몫)** | §11 v0.4 시험 다섯째에서 float64 도달 불가 근거(`|x3| ≥ 0.5/1.15`, `ulp ≈ 5.55e-17 ≫ 1e-30`) 를 적고 §6-3 방어 덧씌움 유지 + 동결 함수 출력 사전 합성 단위 시험을 요구했다 `[직접 재현 · 원자료 대조]`. |

---

## 2. 새 P1 · P2 · P3

- **새 P1 (차단)**: **없음 (0건)**.
- **새 P2 (비차단)**: **없음 (0건)**.
- **새 P3 (비차단 · 알려진 한계 / 도구 단계 구현 참고, 3건)**:

### [P3 · 비차단] `COAT3B0R3-V04-P3-01`: 동결 `r2` L398–L403 잠금 검사 `RuntimeError` 는 `__cause__` 와 `__context__` 가 둘 다 `None` `[직접 재현]`
- **근거**: v0.4 §6-4 '예외 귀속' 과 §11 은 `r2` L398–L403 의 잠금 검사 `RuntimeError` 포장에 대해 *"원인 (원래 예외의 종류 · 자리) 도 실행 기록에 보존한다"* 및 *"`MemoryError` = 어디서 났든 `TECH-자원`"* 을 요구한다. 그러나 동결 `scripts/coating_mpm_stage3b_r2.py` L400–L403 은 `except Exception as exc:` 블록을 빠져나온 뒤 L403 에서 `raise RuntimeError(...)` 를 실행하므로, `r2._verify_locked_upstream_hashes` 에서 `MemoryError` 가 발생해도 바깥 `RuntimeError` 의 `exc.__cause__` 와 `exc.__context__` 가 **둘 다 `None`** 이다(메시지 문자열 `lock_check_exception:MemoryError` 에만 종류가 남고 자리는 남지 않는다).
- **재현 명령**: `python3 -u docs/reviews/agy_coat3b0r3_v04_recheck_evidence_20261216/verify_coat3b0r3_v04_recheck.py` (`V04_P3_01_R2_L403_WRAP`).
- **기대값과 실제값**: 기대(단순 체인 조회 가정 시) = `__cause__` 또는 `__context__` 에 원 예외 존재; 실제 = `exc=RuntimeError cause=None context=None has_mem_str=True`.
- **권고 (도구 단계)**: 등록 문면 자체는 모순이 없으므로 무변경 유지. r3 도구 구현 시 바깥 `RuntimeError` 의 `__cause__`/`__context__` 를 읽지 말고 `r2._verify_locked_upstream_hashes` 를 읽기 전용으로 감싸 원 예외(`MemoryError` 포함)와 트레이스백 자리를 실행 기록에 보존할 것.

### [P3 · 비차단] `COAT3B0R3-V04-P3-02`: 동결 `r2` L319 · L626 `math.fsum` 의 극대 유한값 `OverflowError` 경계 및 §11 GC-1 `ord_ok` 거짓 정상 null 시험 추가 권고 `[직접 재현]`
- **근거**:
  1. 동결 `r2` L319 (`compute_lc_jn_corrected_lattice`) 및 L626 (`dwell_second_half_diag.jbn_sum`) 의 `math.fsum` 은 `NaN` · `+inf` 에서는 예외를 내지 않고 L629 `_sanitize_json` 까지 정상 전파하지만(`nan_prop=True`, `inf_prop=True`), 극대 유한값(`[1e308, 1e308]`) 합에서는 걸음 루프 뒤 `OverflowError` 를 낸다(`V04_P3_02_FSUM`). 현실적 비유한 경로는 아니며 비차단 한계다.
  2. §6-4 정상 null 목록(Codex Q5) 에 추가된 `ord_ok` 거짓 GC-1 출력 `(1.01, 1.0, 1.0)` (포화 참) · `(1.03, 1.0, 1.0)` (포화 거짓) 의 `R = None` (`REQ4_2_Q5_NORMAL_NULL`) 이 §11 GC-1 시험 항목에 명시적 예로 적혀 있지 않다(§11 대응표 시험의 일반 '정상 null' 문구에 포함됨).
- **재현 명령**: `verify_coat3b0r3_v04_recheck.py` (`V04_P3_02_FSUM`, `REQ4_2_Q5_NORMAL_NULL`).
- **권고 (도구 단계)**: r3 도구 단위 시험의 GC-1 정상 null 케이스에 `(1.01, 1.0, 1.0)` · `(1.03, 1.0, 1.0)` 을 함께 포함하고, 필요 시 `r2` L319/L626 `OverflowError` 는 비정상 수치 폭주 경계로 인지할 것.

### [P3 · 비차단] `COAT3B0R3-V04-P3-03`: 요청서 §3·§4 및 등록 §0-3 'v0.4 작성 기록' 의 `v03` 증거 재실행 '바이트 같음' 시점 표기 `[직접 재현]`
- **근거**: 요청서 §3·§4 및 v0.4 §0-3 'v0.4 작성 기록' 은 `docs/reviews/agy_coat3b0r3_v03_recheck_evidence_20261216/verify_coat3b0r3_v03_recheck.py` 재실행 결과를 *"출력 3,338 B · 저장 출력과 바이트 같음"* 으로 기재했다. 그러나 이 스크립트 96행은 작업 트리의 등록 초안 파일 바이트 수를 출력하므로, v0.4 편집 전 바탕(`e21f1a447`, `130,409 B`) 에서는 저장 출력과 바이트 일치하지만 리뷰 핀 `b0cc396bd` (v0.4, `150,178 B`) 에서 돌리면 `rc=0 · 3,338 B · stderr 0 B` 및 52/53줄 바이트 일치·**13번째 줄만 `bytes=130409` → `bytes=150178` 로 달라진다**.
- **재현 명령**: `verify_coat3b0r3_v04_recheck.py` (`V03_EVIDENCE_REPLAY_OK`).
- **기대값과 실제값**: 기대(요청서 §4 주석 기준) = 53/53줄 바이트 일치; 실제(`b0cc396bd`) = 52/53줄 일치, 13번째 줄 등록 파일 크기만 `130409 → 150178` (동결 함수·산술·반례 출력 전 줄 바이트 일치). 등록 숫자나 판정에 영향 없는 작성 시점 기록 차이므로 비차단.

---

## 3. 요청서 §4 범위 · 동결 핀 · 인용 줄 · 산술 독립 교차검증

| 항목 | 요청자 보고 (요청서 §3) | agy 독립 재현 (`verify_coat3b0r3_v04_recheck.py`) | 일치 |
|---|---|---|---|
| 동결 5스크립트 SHA-256 (`3a`·`3b`·`pilot`·`r2`·`c0_diag`) | 0 바이트 무변경 | 5/5 핀 일치 (`4a06dcd79bce` · `b31cb64b7c20` · `793931b45c6b` · `ab689901ba36` · `d3bd6cedc796`) `[직접 재현]` | 일치 |
| `7e31387a6..b0cc396bd` 코팅 코드·데이터·등록 diff | 코드·`docs/data` 0줄 · 등록 `+47/-22` 줄만 | `47/22` 등록 1파일만, `CR=0` · `BOM=0` · `150,178 B` `[직접 재현]` | 일치 |
| `check_doc_refs.py --quiet` | rc 0 | `rc=0` `[직접 재현]` | 일치 |
| v0.4 인용 동결 코드 줄 24건 (`r2`·`3B`·`2C`·`C-0`) | 인용 자리 일치 | 24/24 줄 내용 정확 일치 (`CITED_FROZEN_LINES_VERIFIED`) `[직접 재현]` | 일치 |
| `verify_coat3b0r3_v03_recheck.py` 재실행 | rc 0 · `3,338 B` · 바이트 같음 (바탕 시점) | `rc=0` · `3,338 B` · 52/53줄 일치 (`diff_line=13`: `130409 → 150178`, P3-03 기록) `[직접 재현]` | 시점 차이 외 일치 |
| §4 (1) S10 `(1.10332, 1.03332, 1)` · S9 `s404=0` | `d2_rel 0.033320` · `0.05/1.5` 참 · `0.0333` 거짓 · `ZERO_DENOMINATOR` | 완전 일치 (+ 음수 `s404=-1.0` 시 `rel_diff=1.4901 > 0.05` 확인) `[직접 재현]` | 일치 |
| §4 (2) Codex Q5 정상 null `(1.01,1,1)` · `(1.03,1,1)` | 둘 다 `R=None` · `ord=False` · `ga=True` · `sat=True/False` | 완전 일치 `[직접 재현]` | 일치 |
| §4 (3) PINCH NaN `[0.1,NaN,0.2]` · `[0.1,0.1,0.1,0.1,NaN]` | `P_bar_W = -1.0` · `0.10000000000000005` · 꼬리 `NaN` | 완전 일치 `[직접 재현]` | 일치 |
| §4 (4) L517 꼴 비교 (`ke_sum` 또는 `kp` 비유한) | `bool False` | `ke_sum=nan` · `kp=nan` · 유한 불일치 셋 모두 `bool False` `[직접 재현]` | 일치 |
| §4 (5) `MemoryError` · `ArithmeticError` 계층 | 둘 다 `Exception` 하위 | 완전 일치 (+ `r2` L403 `cause=None, context=None` 확인, P3-01) `[직접 재현]` | 일치 |

---

## 4. 요청서 Q1–Q6 답

| # | 판정 | 답 및 근거 |
|---|---|---|
| **Q1** | **닫힘** | `R3VA-P101` 네 갈래 반례(`r2` L593/594/611/612 `TypeError`, L215 `ValueError`, L347 `ValueError`, L517 `bool False`) 가 v0.4 §6-4 와 §11 로 모두 `TECH-팔` (같은 입력·환경 2회 반복 시 `FAIL`) 로 귀속되고, 유한한 입력의 후처리 예외와 피연산자가 모두 유한한 `False` 만 `TECH-도구` 로 남는다 `[직접 재현 · 원자료 대조]`. 읽는 자리에 추가된 '걸음 루프 뒤 동결 r2 후처리로 넘어가는 입력' 도 `r2` L581(`compute_lc_jn_corrected_lattice`) · L595(`compute_pinched_subset_and_lambdas`) 모듈 전역 읽기 전용 훅으로 동결 코드 0바이트 무변경 구현이 가능하고 트레이스백 최내부 프레임도 동결 `r2` 에 남는다(`R3VA_P101_HOOK_FEASIBILITY`) `[직접 재현]`. (`r2` L319/L626 `math.fsum` 의 `> 1e308` 극대 유한값 `OverflowError` 만 비차단 P3-02 로 기록.) |
| **Q2** | **닫힘** | `R3VC-P201`: §6-4 '시도 한도' 와 열람 경계에 '환경 교체도 같은 핀 횟수에 포함 · 이미 2회 돈 팔이 하나라도 있으면 아홉 팔 환경 교체 불가(`3B0_R3_TECH_HOLD`) · 다른 환경 오류끼리 반복 FAIL 로 묶지 않음' 이 쌍으로 고정되어 세 번째 실행 경로가 완전히 닫혔다 `[원자료 대조]`. `R3VC-P202`: '예외 귀속' 의 `MemoryError` 우선(`TECH-자원`) · 포장 예외 원인 보존 · 실제 투영 ↔ 관측용 추가 호출 분리가 명확히 들어갔고 §11 거울과도 일치한다 `[직접 재현 · 원자료 대조]`. (단 `r2` L403 은 `__cause__/__context__ = None` 이므로 도구 단계에서 `_verify_locked_upstream_hashes` 를 직접 감싸야 함 → P3-01.) |
| **Q3** | **닫힘** | `R3VC-P203`: §6-1 '이 교차 검사가 잡는 것' 과 §8-10 이 보장 범위를 *"번호 역전과 줄 안 산술 모순"* 으로 정확히 좁히고, 번호를 보존한 일관 값 묶음(`K_after`, `w_blade`) 맞바꿈의 비검출을 명시했다(순서 해시 미도입 = 1저자 Q2). 독립 검증(`R3VC_P203_SWAP_VERIFIED`: `k0 = 2⁻²²`, `2⁻⁷⁴`/`2⁻⁷³`/`2⁻⁷²`) 에서도 이 맞바꿈은 줄 산술·순서·횟수·최대·최대 위치·비트 합을 모두 보존하며 L-A (a)/(b) 주판정과 하중을 바꾸지 않는다 `[직접 재현]`. |
| **Q4** | **닫힘** | `R3VC-P301`: S10 `0.05/1.5` (약 3.33%, `(1.10332, 1.03332, 1)` 에서 `0.05/1.5` 참 ↔ `0.0333` 거짓) 와 S9 *"유한 양수인 어느 s404 값으로도 거짓 · 분모 0 = 대안 계산 불능(주판정은 비영 압착 FAIL)"* 모두 산술 일치(음수 `s404` 도 상대차 `> 100%` 로 거짓) `[직접 재현]`. `Codex Q5`: `ord_ok` 거짓 GC-1 출력의 `R = null` (`(1.01, 1, 1)` 포화 참 · `(1.03, 1, 1)` 포화 거짓) 을 정상 null 목록에 추가해 포화 PASS·정상 FAIL 이 미해결 `TECH-도구` 로 오분류되는 길을 막았다 `[직접 재현]`. `R3VC-P302`: '먼저 가르기' 5 괄호의 `3B` L1399–L1400 (`ArithmeticError`) 선행 근거와 합성 기록 `w_blade = NaN` + 유한 이탈 → `TECH-팔` 규정이 동결 `3B` 코드와 일치한다 `[직접 재현]`. |
| **Q5** | **일치 (§11 이관)** | `R3VA-P201` · `P301` · `P302` 세 도구 단계 요구 모두 지난 회차 agy 권고 뜻과 일치한다 `[원자료 대조]`. 특히 요청자가 추가로 찾아 반영한 앞쪽 창 유한 시 양수 `P_bar_W = 0.10000000000000005` (`[0.1, 0.1, 0.1, 0.1, NaN]`, 꼬리 `NaN`) 반례도 직접 재현됐으며, `P_bar_W` 값 자체가 아니라 정제 전 기록의 PINCH 비유한으로 '먼저 가르기' 3 파생 결측을 가르는 방향이 정확하다 `[직접 재현]`. |
| **Q6** | **새 P1 없음 (일치)** | 바뀐 문장(§0-3 표·작성 기록, 머리 상태/판/1저자 결정, §5-0, §6-1, §6-4, §6-7, §8-10, §10 Q14, §11) 전체에서 판정·부류를 뒤집는 새 결함은 없다 `[직접 재현 · 원자료 대조]`. §6-4 와 §11 시험 거울은 FIX-1 · FIX-2 모두 1:1 정합하며(단 `Codex Q5` 정상 null 두 예는 도구 단계 §11 GC-1 단위 시험에 함께 넣으면 좋음 → P3-02), 요청서/작성 기록의 `v03` 증거 재실행 '바이트 같음' 시점 차이는 비차단 P3-03 으로 기록했다. |

---

## 5. 닫힌 항목 · 닫지 않은 것 · 제한 자료 미열람 · 돌린 명령

- **닫힌 항목**: 지난 회차 agy 차단 지적 `COAT3B0R3-V03-P1-01` (`R3VA-P101` · `R3A-101` 잔여), 요청서 §4 범위·동결 5스크립트 해시·인용 코드 줄 24건·`check_doc_refs.py`·산술 `(1)`–`(5)`, Q1–Q6 전체, v0.4 등록 초안 문면 (`GO`).
- **닫지 않은 것 (이번 범위 밖 / 도구 구현 단계 이관)**:
  - §11 이관 도구 단계 요구 3건(`R3VA-P201` · `P301` · `P302`) 및 이번 비차단 참고 3건(`COAT3B0R3-V04-P3-01`–`P3-03`) — r3 도구·시험 구현 및 두 창 구현 재확인 몫.
  - 1저자 비준(등록 §10 Q1–Q14), r2 HOLD 봉인 확인, 서버 판 s404 기하 재현, 발사 승인.
- **제한 자료 미열람 확인**: Rint ② σ `verdict_results.json`, W_ad 23런 ③ 판정, `docs/reviews/w_ad_req04_order_estimate_20261208.md`, `docs/data/req03_trackb_pellet_20261207/`, 수영 3D Wave 1H 14c 결과, Stage 2B `results.md`/`results/`, 이번 회차 Codex 판정문 — 모두 0회 열람.
- **돌린 명령 (읽기·산술·합성 반례만, 새 MPM 런 0)**:
  1. `git fetch origin claude/stoic-knuth-NObVQ-backup` · `git checkout -b agy/review-coat3b0r3-v04-1216 b0cc396bd7c748f9ac20b864c930e886a5fa813c`
  2. `git diff 7e31387a6 b0cc396bd -- docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md`
  3. `python3 -u docs/reviews/agy_coat3b0r3_v04_recheck_evidence_20261216/verify_coat3b0r3_v04_recheck.py` (2회 연속 실행, `rc=0`, `stderr=0 B`, `RUN1 == RUN2` 바이트 일치, `1,600 B` 출력 저장; 내부에서 `check_doc_refs.py --quiet` `rc=0` 및 `verify_coat3b0r3_v03_recheck.py` 재실행 포함)
