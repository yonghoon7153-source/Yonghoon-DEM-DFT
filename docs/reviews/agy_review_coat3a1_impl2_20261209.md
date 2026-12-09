[AGY 독립 리뷰] COAT3A1-IMPL2-1209 — GO
요청: docs/reviews/agy_coat3a1_impl2_request_20261209.md
독립성 한정: 실무 = agy 실무 창 (agy/handoff-1209 · AGY_HANDOFF-1209_practice_05.zip) · 반박 = agy 반박 창 (같은 앱 · 다른 창 · Antigravity 표지 · Codex verified 아님 · 원장 표지 agy)

---

## 0. 결론 및 범위

- **최종 판정**: **`GO`** (좁은 재확인 `R1–R6` 범위 · **새 `P1 = 0`, `P2 = 3`, `P3 = 3`** · 추론 강도 `xhigh` · 앞 회차 `COAT3A1-IMPL-1209` HOLD 사유 `P1-01..03` 및 권고 `P2-01..03` · `P3-01..02` **8/8 전부 닫힘**) `[직접 재현 · 원자료 대조]`.
- **승인 범위**:
  - 코팅 Stage 3A-1 `W_ad > 0` 실행기·영수증·판정기(`scripts/coating_mpm_stage3a.py`, `scripts/test_coating_stage3a1_adhesion.py`, `docs/reviews/coating_stage3a1_prereg_draft_20261209.md`) 구현 승인 및 11팔 `hit2` 실행 블록 작성·발사 준비 진입 **GO**.
  - **최종 `hit2` 발사 GO 및 DFT 쪽 사전 알림은 1저자 몫**이며, 본 리뷰는 `hit2` 생산 런 **0 건** · 원격 접속 **0 건** 조건에서 로컬 CPU 단위 시험·12c 전주기 반례·산술 검산만 수행했다 `[직접 재현]`.
- **리뷰 핀 및 바탕 확인**:
  - 바탕 핀: `claude/sdcp-dem-manuscript-si-pqwtv8` 의 afd05b6315a028ad68cbb7a9ecd34b26ff18227c + `AGY_HANDOFF-1209_practice_05.zip` (sha256 930e17049131bfd61704a33f8561c0072b77a471572e16d4ab2cffb151bee8fc, 39개 패치 · `PATCH_IDS.txt` 39/39 일치 · `SHA256SUMS.txt` 129/129 일치 · `files/` 88/88 바이트 일치) 적용 끝 = 리뷰 핀 66408c2a8a56de13b5d78bf757a73a40fe98f832 `[직접 재현 · 원자료 대조]`.
  - 대상 3파일 및 요청서 바이트·해시·위생(`CR=0, BOM=False, bt64=0`) 전량 일치 확인 `[원자료 대조]`.
- **알려진 한계 / 보강 권고 (`P2 = 3`, `P3 = 3` — HOLD 사유 아님)**:
  - 정상 Stage 3A-1 11팔 실행에서 보고 숫자·주장·판정을 바꾸는 새 `P1` 은 0건이다.
  - 다만 (1) 결손 영수증 입력 시 `evaluate_stage3a1_suite` 의 `W0` `inf`/`None` 직렬화 방어(`P2-01`), (2) `evaluate_stage3a1_suite` 전 11팔 스펙 교차 대조 및 `_run_one_worker` 캐시 스킵 `cells`/`mu` 추가 대조(`P2-02`), (3) `12c` 전주기 스윕에서 직접 관측된 상단 `W* = 1e-2` `K_coh ∝ 1/W_ad` 연화에 따른 `legacy_node` 격자 헤일로 소실(`comp_only: 14.91° → 3.16°`, `theta_react: 14.91° → 12.97°`, `−1.94°`) 의 `G1-MONO` 사전 리스크(`P2-03`)를 알려진 한계·보강 권고로 기록한다 `[직접 재현 · 추론]`.

---

## 1. 숫자 교차검증 대조표 (독립 재현 vs 실무 보고)

| 칸 | 실무 보고 / 코드 값 | 독립 재현 값 | 차이 | 허용폭 | 근거 표지 |
|---|---|---|---|---|---|
| `scripts/coating_mpm_stage3a.py` 크기·sha256 | `150,232 B` · e2783fb8...1900a38 | `150,232 B` · e2783fb8...1900a38 | `0 B` · 일치 | 완전 일치 | `[원자료 대조]` |
| `scripts/test_coating_stage3a1_adhesion.py` 크기·sha256 | `26,187 B` · cc57f25e...591399a | `26,187 B` · cc57f25e...591399a | `0 B` · 일치 | 완전 일치 | `[원자료 대조]` |
| `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` 크기·sha256 | `21,095 B` · 05a8f467...5a3a5b54 | `21,095 B` · 05a8f467...5a3a5b54 | `0 B` · 일치 | 완전 일치 | `[원자료 대조]` |
| `scripts/test_coating_stage3a0_amendment_and_contact.py` sha256 (사전등록 L18) | e5cc39a4...571a0a6c | `17,012 B` · e5cc39a4...571a0a6c | `0` · 일치 | 완전 일치 | `[원자료 대조]` |
| 시험 먼저 (`16dc27da0` · 구현 전) `test_coating_stage3a1_adhesion.py` | 13건 중 5 실패 + 1 오류 | `Ran 13 tests -> FAILED (failures=5, errors=1)` | `0` | 완전 일치 | `[직접 재현]` |
| 구현 후 3개 시험 모음 (`-W default`, 스레드 6변수=1) | `13 + 11 + 18 = 42/42 OK`, 경고 `0` | `13/13 + 11/11 + 18/18 = 42/42 OK`, 경고 `0` | `0` | 완전 일치 | `[직접 재현]` |
| `afd05b631` vs HEAD 12c `MU50` 600걸음 `W_ad=0` `final_state_sha256` | d7861746...bc716f57 | d7861746...bc716f57 (`I_pinch = 0.1279093560967886`) | `0 bit` | 비트 일치 | `[직접 재현]` |
| `S3A1_C36_MU50_W1e4_SC05` `n_sub` · `T_coh/dt_eff` (`36c`) | `n_sub = 3` · `26.502382` | `n_sub = 3` · `26.502382` (`dt_diff = 0.00e+00`) | `0.00e+00` | `≤ 1e-12` | `[직접 재현]` |
| `S3A1_C36_MU50_W3e4_SC05` `n_sub` · `T_coh/dt_eff` (`36c`) | `n_sub = 2` · `30.602314` | `n_sub = 2` · `30.602314` (`dt_diff = 0.00e+00`) | `0.00e+00` | `≤ 1e-12` | `[직접 재현]` |
| `S3A1_C36_MU50_W1e3_SC05` `n_sub` · `T_coh/dt_eff` (`36c`) | `n_sub = 1` · `27.935963` | `n_sub = 1` · `27.935963` (`dt_diff = 0.00e+00`) | `0.00e+00` | `≤ 1e-12` | `[직접 재현]` |
| `S3A1_C36_MU50_W3e3_SC05` `n_sub` · `T_coh/dt_eff` (`36c`) | `n_sub = 1` · `48.386508` | `n_sub = 1` · `48.386508` (`dt_diff = 0.00e+00`) | `0.00e+00` | `≤ 1e-12` | `[직접 재현]` |
| `S3A1_C36_MU50_W1e2_SC05` `n_sub` · `T_coh/dt_eff` (`36c`) | `n_sub = 1` · `88.341272` | `n_sub = 1` · `88.341272` (`dt_diff = 0.00e+00`) | `0.00e+00` | `≤ 1e-12` | `[직접 재현]` |
| `S3A1_C36_MU50_W1e3_SC10` `sigma_c` · `n_sub` (`36c` / `12c`) | `0.04` (`1.0 σ_y`) · `n_sub = 2` (`27.935963`) / `12c: 3` | `0.040000` · `36c: 2` (`27.935963`) / `12c: 3` (`23.786616`) | `0.00e+00` | `≤ 1e-12` | `[직접 재현]` |
| `S3A1_C36_MU50_W3e3_SC10` `n_sub` · `T_coh/dt_eff` (`36c`) | `n_sub = 1` · `24.193254` | `n_sub = 1` · `24.193254` (`dt_diff = 0.00e+00`) | `0.00e+00` | `≤ 1e-12` | `[직접 재현]` |
| `S3A1_C18/C24/C24_DT2_MU50_W3e3_SC05` `n_sub` · `T_coh/dt_eff` | `1 / 1 / 1` · `68.261 / 58.971 / 117.943` | `1 / 1 / 1` · `68.260931 / 58.971340 / 117.942680` | `0.00e+00` | `≤ 1e-12` | `[직접 재현]` |
| `S3A1_C36_MU50_W0_SC05` `T_coh_over_dt_eff` (영수증·`--check-stage3a1`) | `None` (`null`) | `None` (`has_inf_nan=False`, `allow_nan=False` 통과) | `0` | 엄격 JSON | `[직접 재현]` |
| `12c` 전주기 `W3e3_SC05` `L_c_theta_hold_free_end` vs `R_AM · rad(θ_end)` | `0.046844260769683406` | `0.046844260769683406` | `0.00e+00` | `≤ 1e-15` | `[직접 재현]` |
| `12c` 전주기 `W3e3_SC05` vs `W3e3_SC10` `|Δθ_end(ε)|` · `|Δθ_med(ε)|` | `≤ 2.0°` (`G1-SIGMA` 문턱) | `0.0369°` · `0.0369°` (`W1e3` 짝 `0.059°`) | — | `≤ 2.0°` | `[직접 재현]` |
| `evaluate_stage3a1_suite` 합성 `W3e3` `Λ_jn` / `Λ_θ` | `0.14400000` / `0.15840000` | `0.14400000` / `0.15840000` | `0.00e+00` | `≤ 1e-15` | `[직접 재현]` |
| `Stage 3A-0 A_C36_MU50_DT36` `Λ_jn / W*` (`e_tot` vs 순수 `U_el`) | `47.26` (사전등록 v2 L81 `U_el`) | `47.2239` (`e_tot_release_start`) vs `47.2629` (`U_el`) | `−0.0823%` | 참고 (`P3-03`) | `[원자료 대조]` |

---

## 2. 새 P1 · P2 · P3 판정 목록

### 새 P1 (HOLD 차단 사유): **0 건**

### 새 P2 (알려진 한계 및 보강 권고 · 3 건)

#### `COAT3A1-IMPL2-P2-01` — `evaluate_stage3a1_suite` `W0` 결손/None `theta_react_hold_free_end_deg["eps"]` 의 `inf`/`TypeError` 미방어 (`allow_nan=False` 크래시)
- **근거 표지**: `[직접 재현]`
- **위치**: `scripts/coating_mpm_stage3a.py` L2758, L2878 (`--evaluate-stage3a1` L3298 `json.dumps(ev, ..., allow_nan=False)`).
- **반례**:
  - `G1-SIGMA`(L2798) 와 `G1-H`(L2881) 는 결손 시 `None if not math.isfinite(...) else ...` 로 안전하게 직렬화하지만, `G1-NEG` 는 `w0_th = float(r_w0.get("theta_react_hold_free_end_deg", {}).get("eps", math.inf))` 결과를 L2878 `"theta_react_eps_deg": w0_th` 에 그대로 담는다.
  - (a) `S3A1_C36_MU50_W0_SC05` 영수증에 `theta_react_hold_free_end_deg` (또는 `"eps"`) 키가 빠진 경우 `w0_th = inf` 가 반환되어 `json.dumps(ev, allow_nan=False)` (`--evaluate-stage3a1`) 에서 `ValueError: Out of range float values are not JSON compliant: inf` 로 비정상 종료된다.
  - (b) `theta_react_hold_free_end_deg["eps"]` 가 명시적 `None` 인 경우 L2758 에서 `TypeError` 가 발생한다.
- **재현 명령**: `python docs/reviews/agy_coat3a1_impl2_evidence_20261209/verify_coat3a1_impl2.py` (Section 4 `P2_01_W0_MISSING_THETA`, `P2_01_W0_NONE_THETA`).
- **기대값 vs 실제값**:
  - 기대값: 결손/`None` 입력에서도 fail-closed `3A1_HOLD` 와 유효한 JSON (`theta_react_eps_deg: null`) 반환.
  - 실제값: `P2_01_W0_MISSING_THETA: allow_nan_crash=True w0_th=inf`, `P2_01_W0_NONE_THETA: exc=TypeError`.
- **P2 분류 이유**: 현행 `run_single_disk_steps` 가 생성하는 모든 정상 Stage 3A-1 영수증(`COMPLETE` 및 `DOMAIN_EXIT_*` 포함)은 `theta_react_hold_free_end_deg` 를 유한 실수 딕셔너리(`0.0` 초기값)로 항상 기록하므로 정상 실행 결과·판정에는 영향이 없다.

#### `COAT3A1-IMPL2-P2-02` — `evaluate_stage3a1_suite` 전 11팔 스펙 교차 검증 미포괄 및 `_run_one_worker` 캐시 스킵 `cells`/`mu` 미대조
- **근거 표지**: `[직접 재현]`
- **위치**: `scripts/coating_mpm_stage3a.py` L2776–2781 (`evaluate_stage3a1_suite`), L3055–3060 (`_run_one_worker`).
- **반례**:
  - (a) `evaluate_stage3a1_suite` 는 `G1-SIGMA` 4팔의 `sigma_c` 만 `spec_by_id` 와 대조하고, 나머지 7팔과 `w_ad`, `cells`, `mu`, `contact_mode`, `n_sub`, `dt_eff` 는 대조하지 않는다. `S3A1_C24_MU50_W3e3_SC05` 에 `cells=36, contact_mode="particle_am"`, `S3A1_C36_MU50_W1e2_SC05` 에 `w_ad=0.0, mu=0.0`, `S3A1_C36_MU50_W1e4_SC05` 에 `adhesion.n_sub=1` 을 넣은 위조 11팔 묶음이 `verdict=3A1_PASS` (전 5관문 `True`) 로 통과한다.
  - (b) `_run_one_worker` 캐시 스킵(L3055–3060)은 `w_ad`, `sigma_c`, `contact_mode`, `n_sub` 불일치를 정확히 거부(`rejected=True`)하지만, 동일 `arm_id` 아래 `cells`(18 vs 캐시 12) 또는 `mu`(0.0 vs 캐시 0.5) 가 바뀐 경우 `false_skip=True` 로 재사용한다.
- **재현 명령**: `python docs/reviews/agy_coat3a1_impl2_evidence_20261209/verify_coat3a1_impl2.py` (Section 2 `R2_CACHE_MISMATCH`, Section 4 `P2_02_FORGED_RECEIPTS`).
- **기대값 vs 실제값**:
  - 기대값: `evaluate_stage3a1_suite` 는 전 11팔의 `w_ad/sigma_c/cells/mu/contact_mode/n_sub` 스펙 일치를 검증하고, 캐시 스킵도 `cells/mu/dt_eff` 를 함께 대조.
  - 실제값: `P2_02_FORGED_RECEIPTS: verdict=3A1_PASS all_gates=True`; `R2_CACHE_MISMATCH cells/mu: rejected=False false_skip=True`.
- **P2 분류 이유**: `--run-stage3a1` 은 새 `--out` 디렉터리에 고유 `arm_id` 별 스펙으로 실행되며, 실행 직후 `_run_one_worker` L3121–3130 에서 `w_ad/sigma_c/contact_mode/n_sub/dt_eff` 불일치를 fail-closed `RuntimeError` 로 차단한다. 따라서 정상 `hit2` 실행의 숫자·판정은 안전하다.

#### `COAT3A1-IMPL2-P2-03` — 상단 `W* = 1e-2` 에서 고정 `σ_c` 점착 강성 연화(`K_coh ∝ 1/W_ad`)로 인한 `HOLD_FREE` `theta_react` 비단조 하락 리스크 (`12c` 직접 재현)
- **근거 표지**: `[직접 재현 · 추론]`
- **관측 사실 (`12c` 전주기 8팔 스윕)**:
  - `W0_SC05`: `SEPARATED`, `theta_react_end(eps) = 0.00°`, `comp_only = 0.00°`
  - `W1e4_SC05`: `SEPARATED`, `theta_react_end(eps) = 0.00°`, `cum_D_coh = 8.482e-9` (전 접촉 입자 파단)
  - `W3e4_SC05`: `ATTACHED`, `theta_react_end = (14.86°, 14.86°, 16.21°)`, `comp_only = 14.86°`, `theta_gap(eps) = 16.45°`
  - `W1e3_SC05`: `ATTACHED`, `theta_react_end = (14.90°, 14.90°, 16.24°)`, `comp_only = 14.90°`, `theta_gap(eps) = 17.90°`
  - `W3e3_SC05`: `ATTACHED`, `theta_react_end = (14.91°, 14.91°, 16.21°)`, `comp_only = 14.91°`, `theta_gap(eps) = 17.88°`, `cum_D_coh = 6.666e-9`
  - `W1e2_SC05`: `ATTACHED`, **`theta_react_end = (12.97°, 12.97°, 12.97°)`**, **`comp_only = 3.16°`**, `theta_gap(eps) = 17.86°`, **`cum_D_coh = 0.000`** (`ruptured_particles_end = 0`)!
  - `W3e3 → W1e2` 변화량: **`−1.94°`** (`eps_half`, `eps`), **`−3.24°`** (`eps_double`) → `12c` 에서는 `G1-MONO` 허용폭(`−1.0°`) 초과.
- **메커니즘 분석 `[직접 재현 · 추론]`**:
  - 코드 오류가 아니라 비준된 사전등록 v2 (`C3-07` 고정 `σ_c = 0.5 σ_y` + §2-3 `compressive_am_nodes_union_active_cohesive_particles`) 의 물리·이산화 상호작용이다.
  - 고정 `σ_c` 에서 `W_ad` 가 3.33× 커지면 점착 스프링 강성 `K_coh = 2.5 σ_c² / W_ad` 가 3.33× 부드러워져(`δ_0`: `1.44e-4 → 4.80e-4`) `HOLD_FREE` 중 원판 가장자리가 미소 상승(`D_coh = 0`, 완전 탄성 유지)하면서 `legacy_node` 압축 격자 노드(`cutoff = R_AM + 1.5h`, B-spline 헤일로 포함)가 꺼지고(`comp_only: 14.91° → 3.16°`), 지지 집합이 격자 헤일로가 없는 `∂Ω_0` 경계 입자 위치(`12.97°`)로 좁아진다.
- **재현 명령**: `python docs/reviews/agy_coat3a1_impl2_evidence_20261209/verify_coat3a1_impl2.py` (Section 3 `FULL12C W3e3_SC05` vs `FULL12C W1e2_SC05`).
- **`36c` 영향 및 권고**: `36c` (`h = 1/600`, `h/R_AM = 0.53°`) 에서는 격자 헤일로 폭이 `12c` (`1.59°`) 의 `1/3` 로 줄어들므로 `36c W1e2` 가 `1.0°` 이내로 수렴할지 초과할지는 본 런 전 `[미확인]` 이다. **발사 전에 `G1-MONO` 문턱(`1.0°`)을 임의로 완화하지 않고 그대로 잠그되**, `hit2` 회수 뒤 `W1e2` 에서 동일 패턴(`comp_only` 급감 · `theta_gap` 불변 · `cum_D_coh = 0`)이 관측되면 영수증에 이미 함께 기록된 `theta_react_hold_free_end_comp_only_deg` · `theta_gap_hold_free_end_deg` · `adhesion.cum_D_coh` 로 원인을 구분 판독할 것을 사전 고지한다.

---

### 새 P3 (경미한 개선 권고 · 3 건)

#### `COAT3A1-IMPL2-P3-01` — `G1-MONO` 범주 단조성 미검사
- **근거 표지**: `[직접 재현]` · `scripts/coating_mpm_stage3a.py` L2833–2835.
- **반례**: `W1e4 = ATTACHED (0.5°)` → `W3e4 = SEPARATED (0.0°)` → `W1e3 = ATTACHED (10.0°)` 인 합성 묶음에서 `|Δθ| = −0.5° ≥ −1.0°` 및 `any(ATTACHED)` 를 만족해 `G1-MONO = True`, `3A1_PASS` 를 반환한다 (`P3_01_CAT_FLIP_MONO`).
- **재현 명령**: `verify_coat3a1_impl2.py` Section 4 `P3_01_CAT_FLIP_MONO`.

#### `COAT3A1-IMPL2-P3-02` — `eval_bilinear_cohesive_step` / `_bilinear_traction_only` 의 `NaN` 미차단
- **근거 표지**: `[직접 재현]` · `scripts/coating_mpm_stage3a.py` L341–348, L372–379.
- **반례**: `w_ad < 0` 및 `sigma_c <= 0` 은 명시적 `ValueError` 로 차단되나(`COAT3A1-IMPL-P3-01` 닫힘), `w_ad = float("nan")` 또는 `sigma_c = float("nan")` 은 비교 연산이 `False` 가 되어 `ValueError` 없이 `t_n = [nan], e_coh = nan, d_coh = nan` 을 전파한다 (`not math.isfinite(...)` 1줄 추가 권고).
- **재현 명령**: `verify_coat3a1_impl2.py` Section 5 `GUARD step_wad_nan`, `GUARD step_sc_nan`.

#### `COAT3A1-IMPL2-P3-03` — `evaluate_stage3a1_suite` `Λ` 분모(`e_tot_release_start`) vs 사전등록 v2 L81 문구(`U_el`) 의 `0.082%` 미세 차이
- **근거 표지**: `[원자료 대조]` · `scripts/coating_mpm_stage3a.py` L2842 vs `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` L81.
- **대조**: Stage 3A-0 `A_C36_MU50_DT36` 영수증에서 `ke_release_start / e_tot_release_start = 8.234887e-4` (`0.0823%`) 로 `Λ_jn / W* = 47.2239` (`e_tot`) vs `47.2629` (순수 `U_el = e_tot − ke`). 12c 에서는 `< 1e-4` 로 모든 관문·주장에 영향 없는 미세 차이다 (`P3_03_3A0_36C_BASE`).

---

## 3. 좁은 재확인 항목 `R1–R6` 별 답

| 항목 | 판정 | 핵심 검증 근거 |
|---|---|---|
| **R1** (`COAT3A1-IMPL-P1-01`) | **PASS (닫힘)** | `run_single_disk_steps` (`w_ad == 0.0`) 에서 `adhesion.T_coh = None`, `adhesion.T_coh_over_dt_eff = None` 직렬화 확인; `_run_one_worker` 가 Stage 3A-1 `W0` (`V_W0_12C`) 및 Stage 3A-0 기본 스펙(`V_3A0_12C`) 모두 `allow_nan=False` 크래시 없이 기록·재로드 완료; `--check-stage3a1` stdout 에 `Infinity`/`NaN` 부재(`has_inf_nan=False`) 확인 `[직접 재현]`. |
| **R2** (`COAT3A1-IMPL-P1-02`) | **PASS (닫힘)** | `_run_one_worker` 가 `sigma_c`, `registration`, `study_scope` 를 전달해 `SC10` (`V_SC10_12C`) 이 `sigma_c = 0.040000 (1.0 σ_y)`, `12c n_sub = 3` (`36c` 스펙 `n_sub = 2`, 11팔 전량 독립 산술 `dt_diff = 0.00e+00`) 으로 실행됨을 확인; `n_sub` 불일치 주입(`V_BAD_NSUB`) 시 `RuntimeError` fail-closed 차단 및 영수증 미기록(`receipt_written=False`) 확인; 캐시 스킵은 `sigma_c/w_ad/contact_mode/n_sub` 불일치 4/4 거부 확인 (`cells/mu` 미대조는 `P2-02` 로 기록) `[직접 재현]`. |
| **R3** (`COAT3A1-IMPL-P1-03` · `P2-01`) | **PASS (닫힘)** | `12c` 전주기 실 실행(`W0`, `W3e3_SC05/SC10`, `W1e2` + 8팔 스윕)에서 `theta_react_hold_free_end_deg`, `theta_gap_hold_free_end_deg`, `theta_react_hold_free_end_comp_only_deg`, `L_c_theta_hold_free_end` (`R_AM·rad(θ)` 와 `≤ 6.94e-18` 일치), `L_c_jn_hold_free_end` 및 꼬리 창 `last ceil(5 T_1 / dt_HF)` 중앙값 4종이 모두 기록되고 지지 집합 정의(`compressive_am_nodes_union_active_cohesive_particles`)가 사전등록 v2 §2-3 과 정확 일치함 확인. `classify_separation_from_history` 는 순수 인장 부착·미파단 영교차 `ATTACHED`, 전파단 `SEPARATED`, 레거시 키 부재 Stage 3A-0 딕셔너리 `SEPARATED` (100% 하위 호환 + T6 통과), `DOMAIN_EXIT_HOLD_FREE` `DOMAIN_EXIT` 5/5 정확 판정 확인 (`W1e2` 비단조 리스크는 `P2-03` 으로 사전 고지) `[직접 재현 · 원자료 대조]`. |
| **R4** (`COAT3A1-IMPL-P2-02` · `P2-03`) | **PASS (닫힘)** | `evaluate_gate_gl` 은 `d_coh_sign_ok=False`, `cum_D_coh=-1e-6`, `id_res=1.01e-12`, `id_res=NaN` 4/4 FAIL 차단 확인; `W_ad > 0` 및 Stage 3A-1 `W0` 스펙은 `STAGE3A1_REGISTRATION`/`STAGE3A1_STUDY_SCOPE`, Stage 3A-0 기본 실행은 `REGISTRATION`/`STUDY_SCOPE` 보존 확인; `evaluate_stage3a1_suite` 및 `--evaluate-stage3a1` 이 빈 디렉터리 `3A1_HOLD(missing=11)`, 11팔 통과 `3A1_PASS`, `SC10` 위조 차단 `3A1_HOLD(G1-SIGMA=False)`, 전 `SEPARATED` `3A1_EXTEND_UPPER_SWEEP_NEEDED`, 이중 `Λ_jn`/`Λ_θ` 정확 산술(`diff=0.00e+00`) 수행 확인; `test_T_AD1` 의 `afd05b631` 해시 d7861746...bc716f57 고정 및 12c 전주기 실 실행 시험 확인 (결손/위조 방어 보강은 `P2-01/P2-02`, `P3-01` 로 기록) `[직접 재현]`. |
| **R5** (`COAT3A1-IMPL-P3-01` · `P3-02` · 비회귀) | **PASS (닫힘)** | `eval_bilinear_cohesive_step` · `_bilinear_traction_only` `w_ad < 0` · `sigma_c <= 0` 5/5 `ValueError` 확인 (`NaN` 은 `P3-02`); `CODE_FILES_TO_HASH` 10파일(`--check-stage3a1` `n_code_hashes=10`) 및 사전등록 v2 L10/L18/§2-3 정합 4/4 확인; `afd05b631` 원판 12c 600걸음 해시·`I_pinch` 비트 완전 일치 + 3개 시험 모음 `13+11+18 = 42/42 OK` (`-W default` 경고 0) + 시험 먼저 `16dc27da0` `5 실패 + 1 오류` 재현 확인 `[직접 재현 · 원자료 대조]`. |
| **R6** (종합 판정) | **`GO`** | Stage 3A-1 `W_ad > 0` 코드 구현 승인 및 11팔 `hit2` 실행 블록 작성·발사 준비 진입 **GO** (`P1 = 0`). 최종 `hit2` 발사 GO 및 DFT 쪽 사전 알림은 1저자 결정 몫 `[직접 재현]`. |

---

## 4. 앞 회차 (`COAT3A1-IMPL-1209`) 항목별 닫힘 대조

| 앞 회차 항목 | 상태 | 검증 근거 |
|---|---|---|
| `COAT3A1-IMPL-P1-01` (`W_ad=0` `inf` JSON 크래시) | **닫힘** | `adhesion.T_coh` / `T_coh_over_dt_eff = None`, `_run_one_worker` `allow_nan=False` `V_W0_12C` · `V_3A0_12C` 통과 `[직접 재현]` |
| `COAT3A1-IMPL-P1-02` (`sigma_c` 미전달 · `SC10` 무효화) | **닫힘** | `_run_one_worker` `sigma_c/registration/study_scope` 전달 + `V_SC10_12C` `sigma_c=0.04, n_sub=3` + `RuntimeError` 차단 + 캐시 스킵 4항목 검증 `[직접 재현]` |
| `COAT3A1-IMPL-P1-03` (`HOLD_FREE` `theta_react` 미계산) | **닫힘** | `theta_react_hold_free_end_deg`, `*_tail_median_deg`, `*_comp_only_deg`, `L_c_theta/jn_hold_free_*`, 지지 집합 정의 영수증·사전등록 정합 `[직접 재현]` |
| `COAT3A1-IMPL-P2-01` (순수 인장 부착 `SEPARATED` 오분류) | **닫힘** | `post_dwell_history` 3필드 + `classify_separation_from_history` 5종 반례 통과 + Stage 3A-0 하위 호환 `[직접 재현]` |
| `COAT3A1-IMPL-P2-02` (`evaluate_gate_gl` 확장 · 3A-1 판정기 · 스코프 라벨) | **닫힘** | `evaluate_gate_gl` 4종 FAIL 차단 + `evaluate_stage3a1_suite` / `--evaluate-stage3a1` / `--run-stage3a1` 구현 + `STAGE3A1_REGISTRATION` 분리 `[직접 재현]` |
| `COAT3A1-IMPL-P2-03` (`T_AD1` 비순환 고정 · 12c 전주기 시험) | **닫힘** | `afd05b631` 해시 d7861746...bc716f57 직접 고정 및 12c 전주기(`ATTACHED`/`SEPARATED`) 실 실행 시험 확인 `[직접 재현]` |
| `COAT3A1-IMPL-P3-01` (`w_ad < 0`, `sigma_c <= 0` 무음 반환) | **닫힘** | 5개 잘못된 입력 모두 `ValueError` 발생 확인 `[직접 재현]` |
| `COAT3A1-IMPL-P3-02` (`CODE_FILES_TO_HASH` · 사전등록 L10/L18 정합) | **닫힘** | `CODE_FILES_TO_HASH` 10파일 + 사전등록 v2 L10/L18/§2-3 및 해시 전량 일치 `[원자료 대조]` |

- **닫지 않은 앞 회차 항목**: **0 건**.
- **신규 알려진 한계 / 선택적 보강 권고**: `COAT3A1-IMPL2-P2-01..03`, `COAT3A1-IMPL2-P3-01..03` (모두 `hit2` 실행 블록 작성·발사 준비 진입을 막지 않는 P2/P3).

---

## 5. 값 열람 범위 및 독립성·보안 준수 기록

- **열람한 자료**:
  - 요청서 `docs/reviews/agy_coat3a1_impl2_request_20261209.md`, 사전등록 v2 `docs/reviews/coating_stage3a1_prereg_draft_20261209.md`, 앞 회차 본인 판정문 `docs/reviews/agy_review_coat3a1_impl_20261209.md`.
  - 코드·시험: `scripts/coating_mpm_stage3a.py`, `scripts/test_coating_stage3a1_adhesion.py`, `scripts/test_coating_stage3a0_amendment_and_contact.py`, `scripts/test_coating_mpm_stage3a.py`, `scripts/coating_mpm_impact_pilot.py` (`project_disk_se_contact`).
  - 기확정 Stage 3A-0 공개 원자료: `docs/data/coating_stage3a0_20261207/A_C36_MU50_DT36/arm_receipt.json` (1건, `ke_release_start` / `e_tot_release_start` 대조용).
- **열람하지 않은 자료 (엄격 차단)**:
  - `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 값, 타 리뷰어의 판정문 일체 미열람.
  - `hit2`/`kgy`/`gabia`/`ibb` 원격 접속 **0 건**, `hit2` 생산 11팔 실행 **0 건**, 공유 기록 3종 무변경.

---

## 6. 실행한 명령 및 증거 해시

### 주요 실행 명령 (스레드 6변수 = 1 · 로컬 CPU 전용)
1. 3개 단위 시험 모음 (`-W default`):
   - `python -W default -m unittest -v scripts/test_coating_stage3a1_adhesion.py` (`13/13 OK`, 경고 `0`)
   - `python -W default -m unittest -v scripts/test_coating_stage3a0_amendment_and_contact.py` (`11/11 OK`, 경고 `0`)
   - `python -W default -m unittest -v scripts/test_coating_mpm_stage3a.py` (`18/18 OK`, 경고 `0`)
2. 시험 먼저 (`16dc27da0`) 검증: `git archive 16dc27da0 scripts docs/reviews docs/data/coating_stage3a0_20261207` 추출 후 `python -W default -m unittest -v scripts/test_coating_stage3a1_adhesion.py` (`FAILED (failures=5, errors=1)`).
3. 상류 `afd05b631` 비트 비회귀 대조: `git archive afd05b6315a028ad68cbb7a9ecd34b26ff18227c scripts docs/reviews` 추출 후 12c `MU50` 600걸음 `W_ad=0` 실행 (`final_state_sha256` = d786174641f064e41834d12bc2b2d3920d3fd570bc2404d079bc38b7bc716f57, `I_pinch = 0.1279093560967886` 비트 일치).
4. 결정론적 독립 검증 스크립트 2회 연속 실행 (`RUN1 == RUN2` 바이트 완전 일치):
   - `python docs/reviews/agy_coat3a1_impl2_evidence_20261209/verify_coat3a1_impl2.py`

### 증거 파일 목록 (`docs/reviews/agy_coat3a1_impl2_evidence_20261209/`)
- `docs/reviews/agy_coat3a1_impl2_evidence_20261209/verify_coat3a1_impl2.py` (`22,922 B`): sha256 afc8ca6c8e4627ee7b691f1b6733f4914fe154ab41dc2613f1542bcb99ed1cf4
- `docs/reviews/agy_coat3a1_impl2_evidence_20261209/verify_coat3a1_impl2_output.txt` (`7,069 B`, 2회 실행 바이트 일치): sha256 8f3378f002148d45829e97633a404ab19d1e7f19a8eb534fa661dae9d3d6922a
- `docs/reviews/agy_coat3a1_impl2_evidence_20261209/impl2_tests_and_sweep_record.txt` (`3,822 B`): sha256 8b0aee26916eed4b7e88364f9d97c8cb213240a4dae73438b93fc779f664f890
