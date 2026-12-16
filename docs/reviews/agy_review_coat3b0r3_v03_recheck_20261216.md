[AGY 독립 리뷰] COAT3B0R3-V03-RECHECK-1216 — 등록 초안 v0.3 HOLD (새 P1 1건 · 기존 P1-01 부분 · 나머지 9건 닫힘 · §6-4 보충으로 즉시 종결 가능) / C-0 README 보충 GO
요청: docs/reviews/rebuttal_coat3b0r3_v03_recheck_request_20261216.md
표지: Antigravity 독립 반박 (Codex verified 아님 · 리뷰 핀 claude/stoic-knuth-NObVQ-backup @ 7e31387a6182e237e2b3d037970704b3dd774055)

> **보존 표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` (안) · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정" · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)".
> **작업 경계**: 새 MPM 시뮬레이션 런 0건 · r3 코드 작성 0줄 · 동결 자산 0바이트 무변경 · 계산 서버 접속/잡 발사/취소 0건 · 이번 회차 다른 창 판정문 및 요청서 §6 제한 자료 미열람 · 로컬 가지 `agy/review-coat3b0r3-v03-1216` 전용 (push 없음).
> **증거 스크립트 및 출력**: `docs/reviews/agy_coat3b0r3_v03_recheck_evidence_20261216/verify_coat3b0r3_v03_recheck.py` · `verify_coat3b0r3_v03_recheck_output.txt` (Python 3.14.10 · NumPy 2.5.4 · 2회 연속 실행 `RUN1 == RUN2` 바이트 일치 · stderr 0 B).

---

## 0. 결론과 범위

| 대상 | 판정 | 근거 요약 |
|---|---|---|
| **코팅 Stage 3B-0 r3 등록 초안 v0.3** (`docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md`, `a360abd40..7e31387a6`) | **HOLD** | **새 P1 1건 (`COAT3B0R3-V03-P1-01`)** — 기존 `COAT3B0R3-P1-01` 이 **부분** 닫힘에 그침 (`P1-02`, `P2-01`–`P2-05`, `P3-01`–`P3-03` 총 **9/10 닫힘**). v0.3 §6-4 가 새로 고정한 *"잠긴 코어의 걸음 루프가 끝난 뒤 후처리 예외 = `TECH-도구`"* (예시 `compute_lc_jn_corrected_lattice` 포함) 및 *"`ke_release_start_sum_consistent` 의 `bool False` = `TECH-도구`"* 규칙이 동결 `scripts/coating_mpm_stage3b_r2.py` (L215 · L347 · L517 · L593 · L594 · L611 · L612) 와 정면 충돌해, **걸음 도중 발생한 비유한(`NaN`/`±inf`)으로 인한 결정론적 `TECH-팔 → FAIL` 을 `TECH-도구`("도구를 고친다 · FAIL 로 바꾸지 않는다") 로 역전**시킨다 `[직접 재현]`. 새 P2 1건 · 새 P3 2건은 알려진 한계(비차단). **§6-4 두 문장 보충만으로 즉시 종결 가능** (새 MPM 런 0 · r3 코드 0줄이라 비준·구현 전 문면에서 닫아야 함). |
| **C-0 진단 README 보충 12-16** (`docs/data/coating_stage3b0_c0_diag_20261215/README.md`, `+15/-0` 줄) | **GO** | 새 P1 0건 · 원 문장 0줄 변경 · `COAT3B0R3-P3-02` (`R3A-302`) 및 Codex Q12 보충 두 줄 모두 원자료(`return_412184/`, `return_406840/`) 및 동결 코드와 100% 일치 `[직접 재현 · 원자료 대조]`. |

---

## 1. 지난 회차 agy 지적 10건 닫힘 판정 (`COAT3B0R3-PREREG-1216` → v0.3)

| 지난 회차 ID (원장 ID) | 등급 | 판정 | v0.3 자리 및 검증 근거 |
|---|---|---|---|
| `COAT3B0R3-P1-01` (`R3A-101`) | P1 | **부분** | §6-1 L-A(a) 비유한 시 저장합 비트 비교 제외, §6-4 '정제 전 기록 · null 가르기'(정제 전 읽기 전용 기록, `NONFINITE_OR_MISSING_*`/`INVALID_BOOL_*` 분리, 미해결 `null` = `TECH-도구` · 반복 FAIL 추정 금지) 는 잘 닫혔다 `[원자료 대조]`. 그러나 v0.3 §6-4 가 새로 도입한 (1) '걸음 루프 뒤 후처리 예외 = `TECH-도구`' 와 (2) '`ke_release_start_sum_consistent` 의 `bool False` = `TECH-도구`' 규칙이 동결 `r2` L215/L347/L517/L593–612 와 충돌해 **걸음 도중 비유한(`TECH-팔 → FAIL`)이 다시 `TECH-도구`로 뒤집히는 경로가 남아 있다** → 새 P1 `COAT3B0R3-V03-P1-01` `[직접 재현]`. |
| `COAT3B0R3-P1-02` (`R3A-102`) | P1 | **닫힘** | §6-1 '기대 호출 수' (`s_last = max(exit_step)` 전원 이탈 시, 아니면 `steps_done`; 단계 기대 `max(0, min(hi, s_last) - lo + 1)`; R7 단계표 `105318`/`105319`/`91964`/`500`/`0` 모두 산술 일치), §6-2 NEG `n_unobserved > 0` 의 완주 상태 한정, §6-4 '먼저 가르기' 1–5 (확인된 `TIME_LIMIT` → `TECH-자원`, `DOMAIN_EXIT_PINCH`/`DWELL` → L FAIL, 파생 결측 제외, 완주 검사는 `COMPLETE`/`COMPLETE_ALL_EXITED` 만, 독립 기록 훼손 우선) 로 전원 이탈·조기 중단 경로가 모두 닫혔다 `[직접 재현]`. |
| `COAT3B0R3-P2-01` (`R3A-201`) | P2 | **닫힘** | §6-4 '시도 한도'(같은 핀에서 팔당 최대 2회, 혼합 전이 포함, 둘째도 TECH 면 `3B0_R3_TECH_HOLD`, 고친 새 핀만 다시 셈), '환경 바꿔 9 팔' 요건(같은 환경 불가 시·열람 전 사유·1저자·1회·9팔 전부), '예외 귀속'(`MemoryError` = `TECH-자원`, 첫 리포 모듈) 이 명문화됐다 `[원자료 대조]`. (단, 후처리 예외 귀속의 동결 `r2` 비유한 파생 경계는 `COAT3B0R3-V03-P1-01` 로 분리.) |
| `COAT3B0R3-P2-02` (`R3A-202`) | P2 | **닫힘** | §6-1 에 C-0 교차 검사 10개 전부 승계, 양수 건 기록 줄마다 `W_b`·`w_blade` 재계산 및 엄격 걸음 증가, L-A(b) 판정 술어 = 같은 호출 안 직접 비교 `n_viol_b == 0` 하나(비 최댓값은 기록 보조) 가 명시됐다 `[원자료 대조]`. |
| `COAT3B0R3-P2-03` (`R3A-203`) | P2 | **닫힘** | §6-4 재생 대조·§9·§11 에서 18–48c 200걸음 감싸개 시험을 네 단계 각 50걸음으로 분할하고, 전원 이탈·조기 중단은 합성 영수증 시험, 50걸음 뒤·s404 전용 결함은 `[미확인]` 으로 명시했다 `[원자료 대조]`. |
| `COAT3B0R3-P2-04` (`R3A-204`) | P2 | **닫힘** | §6-3 2–3 에서 비유한 검사를 동결 함수(`_rel_pair_strict`, `_eval_gc1_scale_invariant`) 호출 앞으로 당기고, `ord_ok` 참인 출력의 `R = null` 을 `∞` 로 해석(원단위 재계산 금지), 사유만 있는 출력은 앞 검사가 부류를 정하도록 고정했다 `[직접 재현]`. |
| `COAT3B0R3-P2-05` (`R3A-205`) | P2 | **닫힘** | §5-0·§6-7 에 S10(Richardson 동등 `ga` 3.33%, s202 `d2=1.7657%` 참) 및 계산 불가 목록에 48c 시간쌍 추가, §5(b)·§8-5 에 agy 양방향 물리 `dt` 반례 A/B 수치 검증 및 알려진 한계 명시 `[직접 재현]`. |
| `COAT3B0R3-P3-01` (`R3A-301`) | P3 | **닫힘** | §4-0 s101 압착 깊이 `0.1340` → `0.1339` (원값 `0.5739483047 - 0.44 = 0.1339483047` 직반올림) 정정 확인 `[직접 재현]`. |
| `COAT3B0R3-P3-02` (`R3A-302`) | P3 | **닫힘** | C-0 README 끝 '보충 12-16' 1·2 (`R2_REF` `77/63` 칸 정의·`ms_per_step` 포함, 한계 (가)(나)(다) 셋) + 등록 §4-3 probe 기계 열쇠 추가 확인 `[직접 재현 · 원자료 대조]`. |
| `COAT3B0R3-P3-03` (`R3A-303`) | P3 | **닫힘** | §6-1 `min_am_jn_node` 식을 동결 `r2` L900–L910(`0` 정확 일치 또는 양수 상대 `1e-12`) 으로 정정하고, §6-4 에 r2 부울 셋 3행을 추가했다 `[원자료 대조]`. (단, 셋 중 `ke_release_start_sum_consistent` 의 비유한 파생 `False` 경계는 `COAT3B0R3-V03-P1-01` 로 분리.) |

---

## 2. 새 P1 · P2 · P3 (반례 · 재현 명령 · 기대값과 실제값 · 고칠 문장 제안)

### [P1 · HOLD] `COAT3B0R3-V03-P1-01`: 동결 `r2` 후처리 비유한 파생 예외(L215 · L347 · L593–612) 및 `ke_release_start_sum_consistent = False`(L517) 가 `TECH-팔 → FAIL` 을 `TECH-도구` 로 역전 `[직접 재현]`

- **어긋나는 v0.3 문장**:
  - §6-4 대응표 `TECH-도구` 행 및 '예외 귀속': *"잠긴 코어의 걸음 루프가 끝난 뒤 후처리 예외 (예: 보정 호 `compute_lc_jn_corrected_lattice` · R3A-201) = TECH-도구"*.
  - §6-4 '정제 전 기록 · null 가르기': *"`ke_release_start_sum_consistent` 의 bool `False` = TECH-도구 (관측 짝 어긋남)"*.
  - §6-4 '먼저 가르기' 3 및 5: 파생 비교 제외 목록에 위 두 경로가 빠져 있으며, 남은 사유는 `TECH-도구 > TECH-자원 > TECH-팔 > FAIL` 로 우선순위를 적용한다.
- **실제 동결 코드 반례 4갈래 (`scripts/coating_mpm_stage3b_r2.py`, 동결 해시 `ab689901ba36`)**:
  1. **갈래 1A — v0.3 이 `TECH-도구` 예시로 직접 든 `compute_lc_jn_corrected_lattice` (L581 → L271 → L215)**: DWELL 마지막 걸음에 어떤 원판의 AM 법선 충격량 `jn_d` 에 양수 유한값과 `NaN` 이 함께 있으면 (`jn_d = [0.01, nan]`), 동결 `s3b` L1554 `np.any(jn_d > 0.0)` 은 `True` 이고 `cm.compute_lc_jn` 은 `NaN` 을 무시해 **유한값 `0.0`** 을 반환한 채 걸음 루프를 끝낸다. 직후 동결 `r2` L581 이 걸음 도중 포착한 `dwell_end_obs[d]` 로 `compute_lc_jn_corrected_lattice` 를 호출하면 L271 `_validate_strict_real_array` → L215 가 **`ValueError('non-finite jn')`** 를 걸음 루프 **뒤**에 던져 영수증 없이 종료한다. (같은 경로는 `xy_c` 비유한에도 `ValueError('non-finite xy')` 로 작동한다.)
  2. **갈래 1B — `r2` L593 · L594 · L611 · L612 (`TypeError: float(None)`)**: 걸음 도중 수치 발산으로 `u_el_release_start_per_disk`, `L_c_theta_total`, `L_c_jn_per_disk`, `L_c_jn_total` 중 하나가 `NaN`/`±inf` 가 되면, 동결 `s3b._run_multifield_7disk_core` L1956 `_sanitize_json` 이 이를 `None` 으로 치환한다(정제 전 기록에는 비유한이 기록됨). 직후 동결 `r2.run_stage3b_r2_cluster_arm` 이 걸음 루프 **뒤** L593 / L594 / L611 / L612 에서 `float(None)` 을 실행해 **`TypeError: float() argument must be a string or a real number, not 'NoneType'`** 로 크래시한다.
  3. **갈래 1C — `compute_pinched_subset_and_lambdas` (L595 → L345–347)**: RELEASE 첫 걸음(L515)에 포착된 `ke_release_per_disk[d]` 가 `NaN`/`±inf` 이면, 걸음 루프 **뒤** `r2` L595 → L347 이 **`ValueError('invalid per-disk input at disk <d>')`** 로 크래시한다.
  4. **갈래 2 — `r2` L517 (`ke_release_start_sum_consistent = False`)**: RELEASE 첫 걸음에 `ke_sum` 또는 `kp_cur` 가 `NaN`/`±inf` 이면 동결 `r2` L517 `bool(abs(ke_sum - kp_cur_l) <= 1e-12 * max(1.0, abs(kp_cur_l)))` 이 Python **`bool False`** 를 낸다(`None` 아님). v0.3 '정제 전 기록 · null 가르기' 는 피연산자 유한 조건 없이 이 `False` 를 무조건 `TECH-도구` 로 분류해 `TECH-팔` 을 덮어쓴다.
- **재현 명령**:
  ```bash
  python3 -u docs/reviews/agy_coat3b0r3_v03_recheck_evidence_20261216/verify_coat3b0r3_v03_recheck.py
  ```
- **기대값과 실제값**:
  - **기대**: 걸음 도중 수치 비유한(`NaN`/`±inf`) 에서 파생된 동결 `r2` 후처리 예외(`ValueError`/`TypeError`) 및 `ke_release_start_sum_consistent = False` 는 모두 **`TECH-팔`** 로 분류되어 같은 입력·환경 1회 재실행 후 결정론적 반복 시 **관문 `FAIL` (`3B0_R3_HOLD`)** 로 확정되어야 한다.
  - **실제 (v0.3 문면 그대로 적용 시)**:
    - `V03_P1_01_R2_CRASH`: 4칸(`u_el_release_start_per_disk[1]=nan`, `L_c_theta_total=nan`, `L_c_jn_per_disk[0]=inf`, `L_c_jn_total=-inf`) 모두 정제 전 기록 1건 뒤 `coating_mpm_stage3b_r2.py` L593/L594/L611/L612 에서 후처리 `TypeError` 발생 → v0.3 규칙상 **`TECH-도구`** 가 `TECH-팔` 을 덮음.
    - `V03_P1_01_1A_LC_CORR_NAN`: `cm.compute_lc_jn` = 유한 `0.0` 이지만 `compute_lc_jn_corrected_lattice` 가 `coating_mpm_stage3b_r2.py:L215` 에서 `ValueError('non-finite jn')` 발생 → v0.3 규칙상 **`TECH-도구`**.
    - `V03_P1_01_1C_PINCHED_KE_NAN`: `compute_pinched_subset_and_lambdas` 가 `coating_mpm_stage3b_r2.py:L347` 에서 `ValueError('invalid per-disk input at disk 1')` 발생 → v0.3 규칙상 **`TECH-도구`**.
    - `V03_P1_01_2_KE_CONS_NAN`: `ke_sum=nan` 에서 `ke_release_start_sum_consistent = False` (`type=bool`) → v0.3 규칙상 **`TECH-도구`**.
    - 결과적으로 결정론적 팔 수치 발산이 **"도구를 고친다 · FAIL 로 바꾸지 않는다" (`TECH-도구`)** 로 뒤집혀 판정이 `3B0_R3_HOLD` 대신 무한 도구 수정·`TECH_HOLD` 경로로 이탈한다.
- **고칠 문장 제안 (v0.3 §6-4 최소 보충 2곳)**:
  1. §6-4 '먼저 가르기' 3 및 '예외 귀속' (및 대응표 `TECH-도구` 행 괄호 보완):
     > *"잠긴 코어의 걸음 루프가 끝난 뒤 동결 `r2` 후처리에서 난 예외라 하더라도, 걸음 도중 생긴 비유한 값에서 파생된 것 — (ⅰ) 정제 전 기록에 비유한이 기록된 칸(`u_el_release_start_per_disk` · `L_c_theta_total` · `L_c_jn_per_disk` · `L_c_jn_total`)이 동결 정제기에서 `None` 으로 바뀌어 난 `r2` L593 · L594 · L611 · L612 의 `TypeError`, (ⅱ) 걸음 도중 포착된 `dwell_end_obs` (`xy`/`jn`) 또는 `ke_release_per_disk` 의 비유한이 넘어가 난 `compute_lc_jn_corrected_lattice` (`ValueError: non-finite …`) · `compute_pinched_subset_and_lambdas` (`ValueError: invalid per-disk input …`) 예외 — 은 도구 결함이 아니라 그 비유한의 파생으로 `TECH-팔` 로 분류한다(r3 감싸개가 정제 전 기록과 예외 직전 입력 비유한 여부를 함께 남기고, 반복 대조는 그 비유한 기록·예외 사유로 한다). 유한한 입력에서 난 후처리 예외(예: 격자 좌표 불일치·정수형 오류 등)만 `TECH-도구` 다."*
  2. §6-4 '정제 전 기록 · null 가르기' 의 `ke_release_start_sum_consistent` 구절:
     > *"`ke_release_start_sum_consistent` 의 bool `False` = 피연산자(`ke_apic_release_start_per_disk` · `ke_release_start_cluster` · 정제 전 기록)가 모두 유한할 때만 `TECH-도구` (관측 짝 어긋남) · 어느 하나라도 비유한이면 파생 비교라 `TECH-팔` 이 앞선다."*

---

### [P2 · 알려진 한계 · 비차단] `COAT3B0R3-V03-P2-01`: `PINCH` 중 `NaN` 시 동결 `_exact_pinch_window_stats` 가 `P_bar_W = -1.0`(유한 음수)을 반환하고 `blade_projection_diag` 집계가 누락됨 `[직접 재현]`

- **근거**: 동결 `s3b.s2c._exact_pinch_window_stats([0.1, 0.1, 0.1], [0.1, nan, 0.2], 0.15)` 는 `max_p_blade_window_mean_over_sy = -1.0` (유한 음수, `NaN`/`None` 아님) 과 `p_blade_pinch_tail_mean_over_sy = nan` 을 반환한다. 또한 동결 `r2` L527–530 의 `blade_diag["PINCH"]` 는 `nan > 0.0 == False` 라 `n_jbn_positive`/`max_jbn` 갱신을 건너뛴다.
- **재현 명령**: `verify_coat3b0r3_v03_recheck.py` 의 `V03_P2_01_PINCH_STATS_NAN`.
- **기대값과 실제값**: 기대 = `P_bar_W` 가 `NaN` 또는 `None` 으로 표시되어 `TECH-팔` 직접 감지; 실제 = `P_bar_W = -1.0` (유한 음수), `tail = nan`. 단, 같은 걸음의 `I_pinch` 와 관측기 `j_bn` 이 정제 전 기록에 `nan` 을 남기고 `TECH-팔 > FAIL` 이 적용되므로 주판정은 뒤집히지 않는다 `[직접 재현 · 추론]`.
- **권고 (도구 단계)**: r3 평가기가 `P_bar_W = -1.0` 을 유한 비영 압착 실패(`FAIL`)로 단독 오독하거나 `blade_projection_diag` 의 `NaN` 누락을 교차 검사 `TECH-도구` 로 승격하지 않도록, §6-4 '먼저 가르기' 3 (비유한 `j_bn` 의 파생 칸 제외) 을 `P_bar_W*` 및 `blade_projection_diag` 에도 일관 적용하고 시험에 넣는다.

---

### [P3 · 알려진 한계 · 비차단] `COAT3B0R3-V03-P3-01`: 동결 `s3b._sanitize_json` 자기 재귀(L156 · L158 · L160)로 단순 감싸기 시 단일 `NaN` 3회 중복 기록 `[직접 재현]`

- **근거**: `scripts/coating_mpm_stage3b.py` `_sanitize_json` 은 `dict`/`list`/`tuple` 원소마다 모듈 전역 이름 `_sanitize_json` 을 재귀 호출한다. 모듈 속성을 단순 래핑하면 `{"a": [nan]}` 의 단일 `NaN` 이 3회(`V03_P3_01_SANITIZE_RECURSION single_nan_naive_hits=3`) 중복 기록된다.
- **권고 (도구 단계)**: §6-4 정제 전 읽기 전용 기록을 구현할 때 재귀 깊이 `depth == 0` (최상위 호출) 에서만 트리를 1회 순회·기록하도록 고정한다.

---

### [P3 · 알려진 한계 · 비차단] `COAT3B0R3-V03-P3-02`: `ord_ok == True ∧ R is None` 은 `ldexp` 정규화 뒤 IEEE-754 float64 에서 수학적으로 도달 불가 `[직접 재현 · 추론]`

- **근거**: 요청서 §2 와 등록 §6-3 은 `ord_ok == True ∧ R is None` 을 `∞` 로 읽는 방어 규칙을 둔다. `r2._eval_gc1_scale_invariant` 가 `max(|x1|, |x2|, |x3|) ∈ [0.5, 1.0)` 으로 `ldexp` 정규화한 뒤 `d1_rel = |x2 - x1| / |x3| ≤ 0.15` 와 `d1 · d2 > 0` 을 만족하려면 `|x3| ≥ 0.5 / 1.15 ≈ 0.434783` 이어야 하며, 이 구간에서 인접 float64 간격은 `ulp(0.5 / 1.15) = 2⁻⁵⁴ ≈ 5.551e-17 ≫ 1e-30` 이므로 `0 < |d2| ≤ 1e-30` 은 float64 에서 존재할 수 없다 (`V03_P3_02_GC1_ORD_R_NONE_UNREACHABLE`).
- **권고**: 방어 규칙 자체는 수학적으로 정합·무해하므로 유지해도 되며, 도구 단계 단위 시험에서 `ord_ok == True ∧ R is None` 경로를 검증할 때는 동결 함수 출력 사전의 합성 주입으로 시험함을 명시하면 된다.

---

## 3. 요청서 §4 범위 · 동결 핀 · 산술 독립 교차검증

| 항목 | 요청자 보고 (요청서 §3) | agy 독립 재현 (`verify_coat3b0r3_v03_recheck.py`) | 일치 |
|---|---|---|---|
| 동결 5스크립트 SHA-256 (`3a`·`3b`·`pilot`·`r2`·`c0_diag`) | 0 바이트 무변경 | 5/5 핀 일치 (`4a06dcd79bce` · `b31cb64b7c20` · `793931b45c6b` · `ab689901ba36` · `d3bd6cedc796`) `[직접 재현]` | 일치 |
| `a360abd40..7e31387a6` 코팅 코드·데이터 diff | 코드 0줄 · `docs/data` = C-0 README `+15/-0` | `15/0` C-0 README, `122/74` 등록 v0.3 (총 2파일) `[직접 재현]` | 일치 |
| `s404` 흔적 (`git grep`, Stage 2B 결과 제외) | 13 파일 (등록·리뷰·기하·검색만, MPM 0) | 정확히 13 파일 `[직접 재현]` | 일치 |
| `check_doc_refs.py --quiet` · 대상 LF/BOM 위생 | rc 0 | `rc=0`, 대상 2파일 `CR=0` · `BOM=0` `[직접 재현]` | 일치 |
| §4 (1) R7 단계표 · `s_last` (`105318`/`105319`/`91964`/`500`/`0`) | 합 `105318`/`105319`/`91964`/`500` | 완전 일치 (+ `s_last=0` 걸음 1 전 이탈 검증) `[직접 재현]` | 일치 |
| §4 (2) 동결 정제기·`_verify_finite_gl`·`_rel_pair_strict`·GC-1 | `null` 치환·혼합·`ZERO_DENOMINATOR`·`R=None` | 완전 일치 `[직접 재현]` | 일치 |
| §4 (3) 사전 측정 경계 R9/R6/R3 및 구 ms 대입 | `531.98723`/`356.57989`/`643.99065` ms (`>35.75 h`) | `531.98723`/`356.57989`/`643.99065` ms, 구값 `35.750858`/`35.752016`/`35.750519` h `[직접 재현]` | 일치 |
| §4 (4) S9 전역 최솟값 `|a-b|/(a+b)` | `6.5954%` · `18.2300%` | `6.5954%` · `18.2300%` (`s*=(a+b)/2` 에서 달성 확인) `[직접 재현]` | 일치 |
| §4 (5) `R(0.5)` (6:4:3) | `1.677518557547885` | `1.677518557547885` `[직접 재현]` | 일치 |
| §4 (6) `dt` hex 1 ULP 차 (24c · 48c) | `…f13` ↔ `…f12` | 24c · 48c 모두 1 ULP 확인 `[직접 재현]` | 일치 |
| §4 (7) `W_b=0` 양자화 (`K=2⁻¹⁸` vs `K=0`) | `2⁻¹⁸` 둘 다 통과 · `K=0` 분기 | 완전 일치 `[직접 재현]` | 일치 |
| §4 (8) 압착 깊이 s101/s202/s404 (`geom_report` 18c) | `0.1339483047` · `0.1356334926` · `0.1335647495` | 완전 일치 (`round4` = `0.1339` · `0.1356` · `0.1336`) `[직접 재현]` | 일치 |
| §4 (9) S10 (s202) · agy 반례 A/B | `1.7657%` 참 · A `f2=True` · B `f2=False` | 완전 일치 `[직접 재현]` | 일치 |
| §4 (10) `R2_REF` `77/63` · `env_host`/팔 코어 · 둘째 건 | `77/63` 어긋남 0 · `48`/`[152]` · D3 `1.591e-23`/D4 `1.528e-23` | 완전 일치 (`probe` 에 `env`/`os_cpu_count` 없음 확인) `[직접 재현]` | 일치 |
| §4 (11) L-A (a) 최소 여유 (r2 · C-0) | `141,377` 배 (`C24_DT24`) · `109,936` 배 (`D4`) | 완전 일치 `[직접 재현]` | 일치 |

---

## 4. 요청서 Q1–Q7 답

| # | 판정 | 답 및 근거 |
|---|---|---|
| **Q1** | **닫힘** | `s_last` 식과 단계 기대 `max(0, min(hi, s_last) - lo + 1)`, 정상 완주 상태에서만 시계 대조, 이탈 원장 불일치 시 `TECH-도구` 로 전원 이탈 정상 완주 오분류 경로가 완전히 닫혔다. 가장자리 4건(마지막 걸음 `105319`, RELEASE 끝 `91964`, 전원 이탈 뒤 `TIME_LIMIT` 의 `s_last = last_exit_step < steps_done`, 걸음 전 `DOMAIN_EXIT_*` 의 `exit_step = steps_done + 1` → `s_last = steps_done`, 걸음 1 포함 `s_last = 0`) 모두 동결 `s3b` L1226–1265·L1567–1579 및 `r2` L1259–1285 와 일치한다 `[직접 재현 · 원자료 대조]`. |
| **Q2** | **부분 (P1)** | 6개 반례 후보 중 앞 5건(PINCH 이탈 + 독립 기록 훼손 → `TECH-도구`, `TIME_LIMIT` 앞 걸음 NaN → `TECH-자원 > TECH-팔`, 같은 걸음 NaN+이탈 → `TECH-팔`, 영수증 없는 강제 종료 → 실행 기록 `TECH-자원`/미기록 `TECH-도구`, 걸음 전 `DOMAIN_EXIT_RELEASE` → `TECH-도구`) 은 결정론적으로 한 부류를 낸다 `[원자료 대조]`. 그러나 6번째 후보(**걸음 루프 뒤 후처리 예외**) 에서 동결 `r2` L215/L347/L593–612 가 걸음 도중 `NaN`/`±inf` 입력으로 후처리 예외를 던지고, `r2` L517 이 `NaN` 에서 `ke_release_start_sum_consistent = False` 를 내 `TECH-팔` 을 `TECH-도구` 로 역전시킨다 → **`COAT3B0R3-V03-P1-01`** `[직접 재현]`. |
| **Q3** | **부분 (P1)** | 정제 전 읽기 전용 기록 + null 가르기 + 정제 전 기록끼리 반복 대조 + 출처 불명 `null` 의 '미해결 TECH (`TECH-도구`, 반복 FAIL 추정 없음)' 선택은 타당하다 `[원자료 대조]`. 다만 ① 읽는 자리 셋(관측기 호출 값·하중 다섯·동결 정제기 입력)만으로는 `dwell_end_obs`(`xy`/`jn`) 및 `ke_release_per_disk` 가 동결 `r2` L581/L595 후처리 예외로 직행하는 경로를 놓칠 수 있고, ② r2 부울 셋 중 `ke_release_start_sum_consistent` 의 `bool False` 에 피연산자 유한 조건이 빠져 `NaN` 시 `TECH-도구` 로 역전된다(`COAT3B0R3-V03-P1-01`) `[직접 재현]`. 또한 PINCH `NaN` 시 `P_bar_W = -1.0` (`P2-01`) 과 `_sanitize_json` 재귀 깊이 0 기록(`P3-01`) 을 도구 단계에 반영해야 한다 `[직접 재현]`. |
| **Q4** | **부분 (P1 연동)** | 시도 한도(같은 핀에서 팔당 최대 2회·혼합 전이 포함·둘째도 TECH 면 `3B0_R3_TECH_HOLD`, 세 번째 실행 경로 없음, 고친 새 핀만 재계수) 및 '환경 바꿔 9 팔' 조건은 닫혔다 `[원자료 대조]`. 예외 귀속도 `MemoryError`·첫 리포 모듈·걸음 전 규칙은 서지만, '걸음 루프 뒤 후처리 예외 = `TECH-도구`' 에 `COAT3B0R3-V03-P1-01` 의 비유한 파생 예외 조항을 추가해야 완결된다 `[직접 재현]`. |
| **Q5** | **닫힘** | 원장 P2·P3 문면 전부(`R3P-201`–`205`, `R3A-202`–`205`, `R3P-301`–`302`, `R3A-301`–`303`) 가 권고 뜻과 일치하며 독립 산술·코드 대조 통과: 양수 건 줄별 `W_b`/`w_blade` 재계산·엄격 걸음 증가가 `2⁻⁷⁴`/`2⁻⁷³` 맞바꿈을 잡고, `K=2⁻¹⁸` vs `K=0` 측정 순증분 시험, 사전 측정 경계식·R6 비 `1.4174…`, 기하 엄격 상대식, S9·S10·전체 가상 판정, R `null` = `∞` 덧씌움, `min_am_jn_node` 식, 완화 구간 `[1.677, R(0.5))`, R7/R8 이미 본 칸 범위, `dt` 1 ULP hex 정본, s101 깊이 `0.1339` 모두 확인됐다 `[직접 재현 · 원자료 대조]`. |
| **Q6** | **닫힘** | Codex Q1/Q2/Q3/Q5/Q6/Q7/Q10/Q11/Q12 문장 모두 산술·코드와 어긋나지 않는다(`S9` 전역 최솟값 `|a-b|/(a+b)` 는 `s*=(a+b)/2` 에서 엄밀 달성, `(a)` 최소 여유 r2 `141,377`배·C-0 `109,936`배 일치) `[직접 재현]`. Q7(원판 중심 대조) 은 현재 리포에 중심 기록이 없으므로 요약 칸 대조 한정을 명시한 현 문면으로 적절하며(원판 중심 기록 도입 여부는 1저자 결정 몫), 본 문면에서 결함이 없다 `[원자료 대조]`. |
| **Q7** | **GO (닫힘)** | C-0 README 끝 '보충 12-16' 절 (`+15/-0` 줄, 원 문장 무변경) 은 `R2_REF` `77/63` 칸(`ms_per_step` 포함, 어긋남 0), 빠진 한계 셋((가) `_probe_ok` 의 `observer_consistent` 미검사 및 실제 `true/true`, (나) `env_host` `48` vs 팔 `152`·probe 기계 칸 부재, (다) D3/D4 둘째 건 `1.591e-23`/`1.528e-23` 미확인), Codex Q12 두 줄 모두 원자료·코드와 100% 일치한다 `[직접 재현 · 원자료 대조]`. (나) 의 '다른 기계 꼴에서 돌았을 수 있다' 를 `[추론 · 기록 없음]` 으로 둔 표지도 정확하며 원 문장 보존 + 끝 보충 형식으로 충분하다. |

---

## 5. 닫힌 항목 · 닫지 않은 것 · 제한 자료 미열람 · 돌린 명령

- **닫힌 항목**: 지난 회차 agy 지적 9건(`COAT3B0R3-P1-02`, `P2-01`–`P2-05`, `P3-01`–`P3-03`), 요청서 §4 범위·동결 핀·`s404` 13파일·`check_doc_refs`·산술 `(1)`–`(11)`, Q1·Q5·Q6·Q7, C-0 README 보충 12-16 (`GO`).
- **닫지 않은 것**:
  - **차단 (HOLD)**: `COAT3B0R3-V03-P1-01` (`COAT3B0R3-P1-01` 잔여 부분 — 동결 `r2` 후처리 비유한 파생 예외 L215/L347/L593–612 및 `r2` L517 `ke_release_start_sum_consistent = False` 의 `TECH-도구` 역전). §6-4 두 문장 보충 후 즉시 재확인·종결 가능.
  - **알려진 한계 (비차단 · 도구 단계 반영)**: `COAT3B0R3-V03-P2-01` (`P_bar_W = -1.0`), `COAT3B0R3-V03-P3-01` (`_sanitize_json` 재귀 깊이 0), `COAT3B0R3-V03-P3-02` (`ord_ok ∧ R is None` 합성 시험).
  - **이번 범위 밖**: r3 도구 코드·시험 구현, 1저자 비준(§10 Q1–Q14), r2 HOLD 봉인, 서버 판 s404 기하 재현, 발사.
- **제한 자료 미열람 확인**: Rint ② σ `verdict_results.json`, W_ad 23런 ③ 판정, `docs/reviews/w_ad_req04_order_estimate_20261208.md`, `docs/data/req03_trackb_pellet_20261207/`, 수영 3D Wave 1H 14c 결과, Stage 2B `results.md`/`results/`, 이번 회차 Codex 판정문 — 모두 0회 열람.
- **돌린 명령 (읽기·산술·기하·합성 반례만, 새 MPM 런 0)**:
  1. `git fetch origin claude/stoic-knuth-NObVQ-backup` · `git checkout -b agy/review-coat3b0r3-v03-1216 7e31387a6182e237e2b3d037970704b3dd774055`
  2. `git diff a360abd40 7e31387a6 -- docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md docs/data/coating_stage3b0_c0_diag_20261215/README.md`
  3. `python3 -u docs/reviews/agy_coat3b0r3_v03_recheck_evidence_20261216/verify_coat3b0r3_v03_recheck.py` (2회 연속 실행, `rc=0`, `stderr=0 B`, `RUN1 == RUN2` 바이트 일치, `3,338 B` 출력 저장)
  4. `python3 -I scripts/check_doc_refs.py --quiet` (`rc=0`, 위 스크립트 내부 실행)
