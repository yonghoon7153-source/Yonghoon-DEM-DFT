# [AGY 독립 리뷰] COAT3B0R3-PREREG-1216 — 등록 초안 v0.2 HOLD / C-0 원자료 · s404 기하 기록 GO

- **표지**: Antigravity 독립 반박 (Codex verified 아님 · 리뷰 핀 `claude/stoic-knuth-NObVQ-backup @ a360abd40`)
- **요청서**: `docs/reviews/rebuttal_coat3b0r3_prereg_request_20261216.md` (COAT3B0R3-PREREG-1216 · v0.2)
- **검토 대상**:
  1. 등록 초안 v0.2 `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` → **`HOLD`** (새 P1 2건 — 동결 커널과의 충돌로 판정/부류가 역전됨 · 문면 개정만으로 종결 가능 · 추가 MPM 런 0건)
  2. C-0 진단 원자료 `docs/data/coating_stage3b0_c0_diag_20261215/` (README · `return_412184/`) → **`GO`** (P1 0건 · 해시 · 평가 · 재생 · 산술 · 위생 일치)
  3. 관문 시드 기하 기록 `docs/reviews/coating_stage3b0_c0_diag_20261215/geom_s404_20261216.json` → **`GO`** (P1 0건 · 교차 판 바이트 재현 · 규칙 4/4 통과 · 코팅 경로 기존 계산 0건 · 서버 판 재현은 발사 전 점검 몫)
- **보존 표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` (안) · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정" · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)"
- **독립성 · 경계**: r3 도구 코드 0줄 · r3 런 0건 · 새 MPM 걸음 0 · 동결 자산 0바이트 무변경 · 계산 서버 미접속 · 다른 창 판정문 및 내부 사전 공격 리뷰 (`coating_stage3b0_r3_preattack_20261216.md`) 미열람 · 제한 자료 (`Rint σ`, `W_ad` 23런 ③, `w_ad_req04_order_estimate_20261208.md`, 트랙 B 12-07 54런 결과, Wave 1H 14c 결과, Stage 2B `results.md`/`results/`) 전부 미열람.
- **근거 표지**: `[직접 재현]` · `[원자료 대조]` · `[요청자 보고]` · `[추론]` · `[미확인]`
- **증거 번들**: `docs/reviews/agy_coat3b0r3_prereg_evidence_20261216/verify_coat3b0r3_prereg.py` · `verify_coat3b0r3_prereg_output.txt` (`RUN1 == RUN2` 바이트 동일 `[직접 재현]`)

---

## 1. 결론 요약 및 범위

| 대상 | 결론 | 근거 요약 |
|---|---|---|
| 등록 초안 v0.2 (`coating_stage3b0_r3_registration_draft_20261216.md`) | **HOLD** | 동결 커널 (`coating_mpm_stage3b.py`, `coating_mpm_stage3b_r2.py`) 과 §6-1 · §6-4 규칙 사이에 판정/부류를 뒤집는 **새 P1 2건** (`COAT3B0R3-P1-01`, `COAT3B0R3-P1-02`) 이 확인됨 `[직접 재현]`. 둘 다 v0.3 문면 보강(각 3–4문장)과 좁은 재확인으로 닫을 수 있으며 r3 도구 작성 · 1저자 비준 전에 반드시 닫아야 함. |
| C-0 진단 원자료 (`docs/data/coating_stage3b0_c0_diag_20261215/`) | **GO** | `SHA256SUMS.txt` 11/11 OK · `--evaluate-only` 29/29 일치 · `--verify-out` `pass: true` · `--read-dry-bench` `OK_D4_IN` · 동결 코드 핀 16/16 · `D0` 2+9칸 비트 일치 · `R2_REF` 77/77 (비메타 63/63) 비트 일치 · 교차 검사 80/80 · `ULP(K_before) - W_b` 4/4 비트 일치 · `C2_CONDITION_MET` (`0.0176571371985662`) 재현 `[직접 재현 · 원자료 대조]`. |
| 기하 기록 (`geom_s404_20261216.json`) | **GO** | 교차 판 (Python 3.14.10 · NumPy 2.5.4) 에서 `geom_report` 바이트 동일 (`sha12=ec23b080cfdf`) · `all_registered_grid_rule_pass: true` · 코팅 경로 기존 `s404` 계산 0건 확인 `[직접 재현 · 원자료 대조]`. 서버 판 (NumPy 1.26.4) 재현은 발사 전 점검 몫 `[미확인]`. |

---

## 2. 새 결함 목록 (P1 · P2 · P3)

### 2-1. P1 (차단 — 등록 v0.3 개정 및 좁은 재확인 전 비준 · 도구 구현 보류)

#### `COAT3B0R3-P1-01` — `NaN`/`±inf` 직렬화 소실 및 `TECH-도구 > TECH-팔` 우선순위 충돌 (`TECH-팔 → 결정론적 FAIL` 경로 붕괴) `[직접 재현]`

- **자리**: 등록 §6-1 L256 · L259, §6-4 L288–290 · L294, §11 L420 · L422 ↔ 동결 코드 `scripts/coating_mpm_stage3b.py` L142–161 (`_sanitize_json`) · L1497 · L1808 · L1956 · L2208–2213 (`_verify_finite_gl`), `scripts/coating_mpm_stage3b_r2.py` L103–112 (`_load_json_strict`) · L629, `scripts/coating_mpm_stage3b0_c0_diag.py` L293–299 (`_bit_eq`) · L546.
- **반례 (2 갈래)**:
  1. **직렬화 소실 (`NaN`/`+inf`/`-inf` → `None`)**: r3 는 동결 `r2.run_stage3b_r2_cluster_arm` 을 무변경 호출한다 (§3 L73). 그러나 동결 `_run_multifield_7disk_core` (L1956) 와 `run_stage3b_r2_cluster_arm` (L629) 모두 반환 직전 `_sanitize_json` 을 호출해 **모든 `NaN`, `+inf`, `-inf` 를 `None` (`null`) 으로 치환**한다. 엄격 JSON (`allow_nan=False` · `_load_json_strict`) 은 디스크에 `NaN`/`Infinity` 토큰 자체를 허용하지 않는다. 게다가 `_verify_finite_gl` L2208–2213 은 키 누락 (`TECH-도구`) 과 `NaN`/`None` (`TECH-팔`) 에 동일한 `NONFINITE_OR_MISSING_{k}` 오류를 내고 L2221 에서 조기 반환한다 (초안 §6-4 L288 은 L2215–2218 의 `INVALID_BOOL_*` 만 짚고 L2208–2213 과 `_sanitize_json` 은 놓침). 그 결과 영수증에서 `NaN` · `+inf` · `-inf` · 정상 `None` (예: `dwell_ps` 가 비었을 때 L1674 `p_dwell = None`) · 키 누락을 구별할 수 없고, §6-4 L289 가 요구하는 **"같은 비트 (`float.hex` · NaN 끼리 같음)"** 재실행 대조가 불가능하다.
  2. **우선순위 역전 (`TECH-도구 > TECH-팔` 이 한 걸음 `NaN` 을 납치)**: §11 L420 이 요구하는 `한 걸음 NaN → TECH-팔` 시나리오에서 한 걸음의 `w_blade = float('nan')` 가 발생하면:
     - 파이썬 `max(float('nan'), 0.0)` 는 `nan` 을 반환하므로 커널 (L1497 · L1808) 의 `sum_pos_blade` 와 `sum_pos_subproj` 가 모두 `nan` 이 되고, `_sanitize_json` 뒤 `None` 으로 바뀐다.
     - 관측기 (C-0 `c0_diag.py` L546 꼴) 의 `sum_pos_blade` 도 `nan` 이 된다.
     - 이때 §6-1 L256 (`저장된 sum_pos_subproj == ((se_se + st1) + blade) + st2` 비트 일치) 와 L259 (`obs.sum_pos_blade == core.sum_pos_blade` 비트 일치) 은 `c0d._bit_eq(nan, nan) == False` · `c0d._bit_eq(nan, None) == False` 로 **모두 거짓 (`TECH-도구`)** 이 된다.
     - §6-4 L294 우선순위 **`TECH-도구 > TECH-자원 > TECH-팔 > FAIL`** 에 따라 팔 계산의 결정론적 `NaN` 이 **`TECH-도구` ("도구를 고친다 · FAIL 로 바꾸지 않는다")** 로 오분류되어, §6-4 L289 가 보장하는 **`TECH-팔` → 1회 재실행 → 결정론적 `FAIL` (`3B0_R3_HOLD`)** 경로에 영원히 도달하지 못한다.
- **재현 명령**:
  ```bash
  python3 -I docs/reviews/agy_coat3b0r3_prereg_evidence_20261216/verify_coat3b0r3_prereg.py
  ```
- **기대값 vs 실제값**:
  - 기대값 (§6-4 L289 · §11 L420): `w_blade = NaN` 1걸음 주입 또는 관문/장부 `NaN`/`±inf` → `TECH-팔` 분류 → 1회 재실행에서 동일 `float.hex` (`NaN` 포함) 반복 시 `FAIL` (`3B0_R3_HOLD`) 확정.
  - 실제값 (`verify_coat3b0r3_prereg_output.txt` `[6] P1-01`): `max(nan,0.0)=nan`, `_sanitize_json` 이 `{sum_pos_blade, sum_pos_subproj, pos_inf, neg_inf}` 4칸 전부 `None` 으로 소실 (`sanitize_all_none=True`), `bit_eq(nan,nan)=False`, `bit_eq(nan,None)=False`, `_verify_finite_gl` 가 누락·`NaN`·`None` 셋 모두에 동일 오류 `['NONFINITE_OR_MISSING_sum_pos_subproj']` 반환 → `TECH-도구` 가 `TECH-팔` 을 덮어써 `FAIL` 확정 불가.
- **고칠 문장 제안**: §6-1 · §6-4 에 (i) 관측기/r3 래퍼가 `_sanitize_json` 이전 비유한 발생을 별도 엄격 JSON 표지 (예: `nonfinite_events`: `kind ∈ {"nan", "+inf", "-inf"}`, `field`, `phase`, `step`) 로 보존하고, 동결 코어 반환의 `null` 은 "정상 `COMPLETE` 영수증 + 키 존재 + 비유한 표지 또는 관측기 비유한 = `TECH-팔`, 키 누락/형 오류/비정상 누락 = `TECH-도구`" 로 `_verify_finite_gl` 의 `NONFINITE_OR_MISSING_*` 를 `INVALID_BOOL_*` 와 함께 분리할 것, (ii) **네 부분 합 또는 관측 `w_blade` 중 비유한 (`TECH-팔`) 이 있으면 비트 일치 합 검사 및 `sum_pos_blade` 교차 검사 실패를 `TECH-도구` 로 승격하지 않는다**는 예외 조항을 결과 전에 명시한다.

#### `COAT3B0R3-P1-02` — 동결 커널의 정상 이탈 2경로 (`COMPLETE_ALL_EXITED` · `DOMAIN_EXIT_PINCH`/`DWELL`)가 §6-1 · §6-4 규칙에서 `TECH-도구`로 역전됨 `[직접 재현]`

- **자리**: 등록 §6-1 L255 · L259 · L260, §6-2 L267, §6-4 L288 · L290 · L294 ↔ 동결 코드 `scripts/coating_mpm_stage3b.py` L92 (`VALID_3B_COMPLETE_STATUSES`) · L1234–1249 (`if not active_disk_ids: ... continue`) · L1568–1580 (`DOMAIN_EXIT_PINCH`/`DWELL`) · L1674 (`p_dwell = None`) · L1723–1736 (`n_unobserved`), `scripts/coating_mpm_stage3b_r2.py` L1280–1284.
- **반례 (2 갈래)**:
  1. **반례 A — 정상 `PASS` 경로 `COMPLETE_ALL_EXITED` 가 거짓 `TECH-도구` 로 차단됨**:
     - 7원판이 `RELEASE` 또는 `HOLD_FREE` 도중 (예: 36c `ν = 1/2` 105,319걸음 중 step 80,000, `RELEASE` 구간 61,641–91,964) 모두 도메인을 이탈하면, 동결 커널 `coating_mpm_stage3b.py` L1234–1249 는 이후 모든 걸음에서 `project_top_blade_unilateral` (L1364) 을 건너뛰고 `steps_done` 만 `105,319` 까지 증가시켜 정상 완주 상태 `status = "COMPLETE_ALL_EXITED"` 를 반환한다 (r2 평가기 `coating_mpm_stage3b_r2.py` L1280–1284 도 이 단축을 공식 허용함).
     - 따라서 `steps_done == 105,319` 인데 관측기 호출 수는 `observer.calls == 80,000` (`!= 105,319`), `calls_by_phase["RELEASE"] == 18,360` (`!= 30,324`), `calls_by_phase["HOLD_FREE"] == 0` (`!= 13,355`) 이 된다.
     - C-0 은 `PINCH + DWELL` 만 돌아 이 경로가 없었으나 r3 는 4단계 전체를 돈다. 등록 §6-1 L259 (**"관측 호출 수 == 걸음 수 · 단계별 호출 수 == 단계 걸음 수 · 어긋나면 TECH-도구"**) 를 그대로 적용하면 완전히 정상인 `COMPLETE_ALL_EXITED` 팔이 `PASS` 대신 **`TECH-도구` → `3B0_R3_TECH_HOLD`** 로 뒤집힌다.
  2. **반례 B — 정상 `FAIL` 경로 `DOMAIN_EXIT_PINCH`/`DWELL` 이 `TECH-도구` 로 납치됨**:
     - `PINCH` (예: step 500) 또는 `DWELL` 중 원판이 이탈하면 동결 커널 L1570–1579 는 `status = "DOMAIN_EXIT_PINCH"` (또는 `"DOMAIN_EXIT_DWELL"`), `pinch_dwell_completed = False` 로 루프를 즉시 중단한다.
     - 그 결과 동결 커널이 정상적으로 생성하는 영수증에는 필연적으로 ① `steps_done = 500 != 105,319` 및 `sim_time < T_tot`, ② `tail_window_steps == 0` → L1729–1736 **`n_unobserved = 6` (`> 0`)**, ③ `P_dwell = None` (L1674), ④ `calls_by_phase != 단계 걸음 수` 네 가지가 동반된다.
     - 등록 §6-4 L288 은 `PINCH + DWELL 중 이탈` 을 **`바로 FAIL`** (`3B0_R3_HOLD`) 로 정하지만, L290 은 위 ①–④ 를 모두 **`TECH-도구`** 로 정하고 L294 우선순위가 **`TECH-도구 > FAIL`** 이므로, 정직한 물리/수치 실패 `DOMAIN_EXIT_PINCH`/`DWELL` 이 **`FAIL` (`3B0_R3_HOLD`) 대신 `TECH-도구` ("FAIL 로 바꾸지 않는다")** 로 역전된다.
- **재현 명령**:
  ```bash
  python3 -I docs/reviews/agy_coat3b0r3_prereg_evidence_20261216/verify_coat3b0r3_prereg.py
  ```
- **기대값 vs 실제값**:
  - 기대값: `COMPLETE_ALL_EXITED` (모든 관문 충족 시) → `PASS` (`3B0_R3_PASS`), `DOMAIN_EXIT_PINCH`/`DWELL` → `FAIL` (`3B0_R3_HOLD`, §6-4 L288).
  - 실제값 (`verify_coat3b0r3_prereg_output.txt` `[6] P1-02A/B`): `COMPLETE_ALL_EXITED@step=80000` 에서 `obs_calls=80000 != planned=105319`, `obs_REL=18360/30324`, `obs_HF=0/13355` 로 §6-1 L259 위반 (`TECH-도구`); `DOMAIN_EXIT_PINCH@step=500` 에서 `steps_done=500/105319`, `n_unobserved=6`, `P_dwell=None`, `obs_PINCH=500/54962` 로 §6-4 L290 `TECH-도구` 가 L288 `FAIL` 을 덮어씀.
- **고칠 문장 제안**:
  - §6-1 L259: `COMPLETE_ALL_EXITED` 일 때 `RELEASE` · `HOLD_FREE` 의 기대 관측 호출 수는 동결 r2 L1280–1283 과 동일하게 `max(0, min(s_hi, last_exit_step) - s_lo + 1)` 로, 전체 기대 호출 수는 `last_exit_step` 으로 정의한다.
  - §6-2 L267 · §6-4 L288 · L290: 영수증이 정상적인 `status ∈ {"DOMAIN_EXIT_PINCH", "DOMAIN_EXIT_DWELL"}` 이고 `pinch_dwell_completed == False` · `domain_exit_info` 가 유효하며 `exit_step` 까지의 관측 호출 수 · `sum_pos_blade` 가 일치하면, 그 조기 중단의 필연 결과 (`steps_done < planned_steps`, `sim_time < T_tot`, `n_unobserved > 0`, `P_dwell == None`, 미실행 단계 호출 수 0) 를 `TECH-도구` 로 분류하지 않고 **L 관문 `FAIL` (`PINCH + DWELL 중 이탈`)** 로 확정한다. 반대로 `status ∈ {"COMPLETE", "COMPLETE_ALL_EXITED"}` 인데 `n_unobserved > 0` 또는 `steps_done != planned_steps` 일 때만 `TECH-도구` 다. (`status == "TIME_LIMIT"` 도 동일하게 `TECH-자원` 이 우선하며 조기 중단 파생 필드를 `TECH-도구` 로 승격하지 않는다.)

---

### 2-2. P2 (비차단 — 도구 구현 전 문면 보강 권고 / 알려진 한계)

#### `COAT3B0R3-P2-01` — `TECH` 혼합 전이 재실행 상한 · '환경 변경 9팔 재실행' 발동 조건 · 예외 귀속 경계 미명시 `[추론 · 원자료 대조]`
- **자리**: 등록 §6-4 L289–294 · L300, §6-5 L311.
- **내용**:
  1. §6-4 L289 (`TECH-팔` 1회) 와 L291 (`TECH-자원` 1회) 만 각각 적혀 있어, 한 팔이 1차 `TECH-자원` → 2차 `TECH-팔` (또는 역순) 로 부류가 바뀔 때 팔당 총 재실행 상한 (예: 총 1회 vs 부류별 1회) 이 닫혀 있지 않다.
  2. §6-4 L289 *"다시 돈 판이 다른 TECH-팔이면 더 돌리지 않고 1저자"* 를 §6-5 L311 과 맞춰 *"더 돌리지 않고 `3B0_R3_TECH_HOLD` 로 닫고 1저자"* 로 못 박아야 결과 뒤 재량 오독이 없다.
  3. §6-4 L300 *"환경을 바꿔 아홉 팔을 다시 돌려야 하면"* 의 허용 사유(예: 클러스터 OS/모듈 교체로 동일 환경 재실행 불가 시, 결과 전 1저자 승인 1회 한도)가 §6-4 대응표 어디에도 없다.
  4. 예외 분류 경계 3건: (a) 잠긴 코어 걸음 도중 `MemoryError` → `TECH-자원` 우선 (L294 일치), (b) `numpy`/C 확장 내부 예외 시 최내부 파이썬 프레임이 아니라 호출 스택 상 첫 리포 모듈 (잠긴 코어 vs r3 코드) 로 귀속, (c) 걸음 루프 **이후** 후처리 (`compute_lc_jn_corrected_lattice` 등, `steps_done == planned_steps`) 예외의 귀속을 명시할 것.

#### `COAT3B0R3-P2-02` — L-A 교차 검사 축소 (10 → 3) 및 걸음 맞바꿈 반례 미차단 `[직접 재현 · 원자료 대조]`
- **자리**: 등록 §6-1 L257 · L259, §11 L421 ↔ C-0 `scripts/coating_mpm_stage3b0_c0_diag.py` L130–141 (`CONSISTENCY_KEYS` 10개).
- **반례**: 두 걸음의 `w_blade` 기록이 맞바뀌어 `w_blade = 5.0e-17` (원래 `|W_b| = 0`, `E_scale` 바닥 한계 `3.17e-17` 초과 → `FAIL`) 이 `|W_b| = 1.0e-4` 걸음 (한계 `1.0e-16`) 에 배정되면 `sum_pos_blade` 합 · `calls` · `calls_by_phase` 는 모두 일치하지만 L-A (b) 를 거짓 통과한다 (`verify_coat3b0r3_prereg_output.txt` `[6] Q1_LA`: `swap_5e-17_onto_Wb1e-4_passes=True`).
- **권고**: §6-1 L259 는 C-0 의 교차 검사 10개 (`dt_matches_phase`, `blade_velocity_matches_phase`, `blade_steps_match_r2_diag`, `P_bar_W*`/`P_dwell`/`I_pinch` 비트 일치 포함) 전체를 r3 로 승계하고, §11 L421 의 열린 질문 (*"잡히는지"*) 대신 `max_at_phase_step` 단계 경계 및 `(j_bn, W_b)` 일관성 검사를 명시할 것. 아울러 L-A (b) 의 판정 술어가 직접 비교 `max(w_blade, 0) <= 1e-12 * max(|W_b|, E_scale)` (`n_viol_b == 0`) 단일 기준이며 `비 최댓값` 은 기록 보조임을 명시해 1-ULP 경계 불일치를 원천 차단할 것.

#### `COAT3B0R3-P2-03` — 18–48c 200걸음 감싸개 있음↔없음 시험의 `DWELL` · `RELEASE` · `HOLD_FREE` 사각지대 `[추론 · 원자료 대조]`
- **자리**: 등록 §6-4 L307, §9 L395, §11 L428.
- **내용**: C-0 `probe` 처럼 200걸음을 `PINCH` 전용으로만 돌리면 `DWELL` (`c0_diag.py` L561–564 `elif name == "DWELL"`), `RELEASE` (`r2` L505 `pname == "RELEASE" and ph_step == 1`), `HOLD_FREE`, `COMPLETE_ALL_EXITED` 분기에서만 발현하는 18–48c 감싸개 결함을 전혀 잡지 못한다.
- **권고**: §11 L428 의 `18 · 24 · 36 · 48c 각 200 걸음` 시험을 **4단계 분할 (예: 각 단계 50걸음, 클러스터 꼭대기 시작)** 으로 명시할 것.

#### `COAT3B0R3-P2-04` — 동결 `_eval_gc1_scale_invariant` 의 `R = inf → None` 치환 및 `_rel_pair_strict(NaN, 0.0)` 사유 역전 `[직접 재현]`
- **자리**: 등록 §6-3 L276–277 ↔ 동결 `scripts/coating_mpm_stage3b_r2.py` L1434 (`_sanitize_json`) · L1468–1469 (`_rel_pair_strict`).
- **반례**:
  1. `x = (0.5, 0.45, 0.45)` (`x1, x2, x3 > 0`, `|d2| = 0 ≤ 1e-30`) 를 동결 `r2._eval_gc1_scale_invariant` 에 넣으면 `evaluate_gc_ladder_posthoc` 의 `math.inf` 가 L1434 `_sanitize_json` 에서 **`R: None`** 으로 바뀐다 (`verify_coat3b0r3_prereg_output.txt` `[6] P2-04`). 등록 §6-3 L276 문면 (`|d2| ≤ 1e-30 이면 ∞`) 만 보고 r3 덧씌움·가상 판정표(`S6`)·서식 출력이 `R is None` 검사 없이 `R >= R_min` 또는 `%.2f` 를 호출하면 `TypeError` (`TECH-도구`) 가 발생한다.
  2. `r2._rel_pair_strict(float('nan'), 0.0)` 는 `fb = NaN` (`TECH-팔`) 인데도 L1469 의 삼항식 순서 때문에 `reason: "ZERO_DENOMINATOR"` (`FAIL`) 를 반환한다.
- **권고**: §6-3 L276 에 `_eval_gc1_scale_invariant` 반환값의 `R = None` (원래 `∞`) 처리와 TECH-팔 비유한 검사의 `_rel_pair_strict` 선행을 명시할 것.

#### `COAT3B0R3-P2-05` — 고정 `ν` 사다리의 물리 `dt` 교란 양방향 반례 및 가상 판정표 `S10` · 48c 시간쌍 보강 `[직접 재현]`
- **자리**: 등록 §5 (b), §6-7 L330–345, §8-5, §8-6.
- **반례 (`verify_coat3b0r3_prereg_output.txt` `[6] P2-05A/B`)**:
  - **거짓 PASS**: 공간-only 비수렴 수열 `(0.500, 0.489, 0.478)` (`R = 1.000`, `f2 = False`) 에 시간 오차 `+0.06 · ((36/c)·ν)³` 를 더하면 시간쌍 24c `4.40%` · 36c `1.34%` · 48c `0.58%` 가 **모두 PASS** 이면서 `ν = 1/2` 사다리 `(0.525312, 0.496500, 0.481164)` 가 `d1 = 5.99%`, `d2 = 3.19%`, `R = 1.879` 로 **`f2 = True`**.
  - **거짓 FAIL**: 공간-only 정확 1차 수렴 `(0.625, 0.583333, 0.5625)` (`R = 2.000`, `f2 = True`) 에 시간 오차 `−0.06 · ((36/c)·ν)²` 를 더하면 시간쌍 24c `4.11%` · 36c `1.94%` · 48c `1.13%` 가 **모두 PASS** 이면서 `ν = 1/2` 사다리가 `d2 = 2.58%` (> 2%), `R = 1.606` (< 1.677) 로 **`f2 = False`**.
- **권고**: 알려진 한계 (§8-5) 로 유지하되, §6-7 가상 판정표에 §8-6 의 Richardson 동등 허용폭 (`24→36→48c` 에서 `d2_rel ≤ 3.33%`, `p = 1` 기준 `5% / 1.5`) 행 `S10` 을 추가하고, L345 계산 불가 목록에 `48c 시간쌍 (ν 1/2 ↔ 1/4)` 를 명시할 것.

---

### 2-3. P3 (경미 · 문면 정정 · C-0 README 보강)

#### `COAT3B0R3-P3-01` — 등록 §4-0 L95 `s101` 압착 깊이 이중 반올림 오기 (`0.1340` → `0.1339`) `[직접 재현]`
- `y_top0(s101) = 0.5739483047` (`geom_report`), `y_b,end = 0.4400` → `y_top0 − y_b,end = 0.1339483047` → 소수 넷째 자리 반올림은 **`0.1339`** (초안 L95 는 5자리 반올림 `0.57395 − 0.44 = 0.13395` 를 다시 반올림해 `0.1340` 기재). `s404` (`0.1336`) · `s202` (`0.1356`) 은 일치.

#### `COAT3B0R3-P3-02` — C-0 README §2-1 '63 칸' 기준 및 §5 한계 누락 3건 `[직접 재현 · 원자료 대조]`
1. C-0 README §2-1 L31 의 `r2 참조 상수 63 칸`: `c0_diag.py` `R2_REF` 7팔 × 11 직접 대조 칸 = 77칸이며 메타 (`cells · seed`) 2칸을 뺀 9칸 × 7팔 = 63칸이다 (`77/77` 전부 비트 일치 확인). 산정 기준 한 줄을 덧붙이면 명확하다.
2. C-0 README §5 에 빠진 3건:
   - C-0 `_probe_ok` (`c0_diag.py` L1252–1277) 가 실제로는 `observer_consistent == True` 를 검사하지 않음 (실제 C-0 probe 둘은 `True`, r3 §4-3 L144 에서 명시적으로 보강됨).
   - `env_host.json` (`os_cpu_count: 48`, 제출 셸) ↔ 팔 영수증 `env` (`os_cpu_count: 152`, 계산 노드) 차이 — `dry-bench` 와 본 런이 서로 다른 노드 군에서 실행됨 (r3 사전 측정의 `probe` 노드 차이 불확실성과 직결).
   - `D3` (`n_pos=2`, 2번째 건 `1.591e-23`) · `D4` (`n_pos=2`, 2번째 건 `1.528e-23`) 는 `max_event` 만 기록되어 `ULP(K_before) - W_b` 검증은 4/4 최대 건 (전체 6건 중 4건) 에 한정됨 `[미확인]`.

#### `COAT3B0R3-P3-03` — `min_am_jn_node == min_am_jn_node_raw` 허용폭 및 `r2` 부울 헬퍼 3곳 `[원자료 대조]`
- §6-1 L255 는 `min_am_jn_node == min_am_jn_node_raw ≥ 0` 로 적으나 실제 동결 `r2` L907–908 은 `0.0` 일 때만 정확 `==`, `> 0.0` 일 때는 상대 `1e-12` 허용.
- `r2` L778 (`pinch_dwell_completed`), L835 (`adhesion.enabled`), L1146 (`ke_release_start_sum_consistent`) 도 `False` 와 누락/비부울을 단일 오류로 묶으므로 도구 단계에서 `INVALID_BOOL_*` 와 함께 분리할 것.

---

## 3. 질문 Q1–Q12 상세 답변

| Q | 판정 | 핵심 근거 및 반례 |
|---|---|---|
| **Q1 (L-A)** | **부분 (P1-01 · P1-02 · P2-02)** | 5개 반례 검증 `[직접 재현]`: ① 잘게 나눈 주입: `4 × 2.6e-17` (각 `< lim_b = 3.17e-17`) 는 합 `1.04e-16 > lim_a = 1.0e-16` 로 (a) 가 차단, `Σ ≤ 1e-12 · e_ref` 는 통과 (§8-9 바닥 공개 적정); ② 한 마디 `+1e-10` 주입 + 다른 마디 `−2e-10` 소산 → 순값 `−1e-10` 통과 (§8-9 정확히 기술); ③ `SE–SE` 단일 걸음 `5e-17` (`> lim_b`, `≤ lim_a`) → (b) 는 날 전용이라 통과 (§8-9 공개); ④ 정상 단계 경계는 커널·관측기 동일 처리이나 **`COMPLETE_ALL_EXITED` 에서 호출 수 불일치 → `P1-02`**; ⑤ 두 걸음 `w_blade` 맞바꿈 (`5e-17` 을 `|W_b| = 1e-4` 걸음에 배정) → 합 일치하며 (b) 통과 → **`P2-02`**. 네 부분 합 순서 `((se_se+st1)+blade)+st2` 는 커널 L1808 일치하나 비유한 시 `TECH-도구 > TECH-팔` 충돌 → **`P1-01`**. r2 무재채점 선은 일관 유지 `[원자료 대조]`. |
| **Q2 (TECH ↔ FAIL)** | **열림 (P1-01 · P1-02 · P2-01)** | `INVALID_BOOL_*` 분리 · 표 밖 사유=`TECH-도구` · R9 두 번 `TIME_LIMIT` → `3B0_R3_TECH_HOLD` (C-1/C-3 전환 금지) · TECH 동안 열람 경계 · `TECH_HOLD` 뒤 값 봉인은 구조적으로 건전 `[원자료 대조]`. 그러나 ① 동결 `_sanitize_json` 의 `NaN`/`±inf` → `None` 소실 + `NONFINITE_OR_MISSING_*` 미분리 + `TECH-도구 > TECH-팔` 역전 (**`P1-01`**), ② `DOMAIN_EXIT_PINCH`/`DWELL` (`FAIL`) 과 `COMPLETE_ALL_EXITED` (`PASS`) 가 `TECH-도구` 로 역전 (**`P1-02`**), ③ 혼합 TECH 재실행 상한 및 L300 '환경 변경 9팔 재실행' 발동 조건 미명시 (**`P2-01`**) 를 닫아야 사람 재량 없는 완결 상태 기계가 됨 `[직접 재현 · 추론]`. |
| **Q3 (재생 대조 · 감싸개)** | **부분 (P2-03)** | `r2` 영수증 `env` 부재 (`r2_receipt_has_env=False`) · C-0 `D7` `env` 에 BLAS 코어·CPU 모델 부재 (`d0_has_cpu_model=False`, `d0_blas_keys=['name','version_parts']`) 확인 → R7/R8 재생은 실제로 '기록만' `[원자료 대조]`. 감싸개가 `gv` 를 1 ULP 바꾸고 `cm.grid_ke` 로 다시 재는 결함은 `PINCH` 1–200걸음에 발현하면 있음↔없음 시험이 잡으나, `DWELL`/`RELEASE`/`HOLD_FREE` 분기 결함은 PINCH 전용 200걸음 시험이 못 잡음 (**`P2-03`**) `[추론]`. 48c 늦은 걸음 사각 (§9 L395) 과 `cm.grid_ke` 자체 결함 사각 (§8-10) 은 정직하게 기술됨. |
| **Q4 ((f) GC-1 R 창)** | **닫힘 (알려진 한계 확인)** | 3A-0 등록 L261 (`p ∈ [0.5, 3]`, `GC_R_GRID = (0.843, 1.947)`), GC-1 커밋 `3fde4e512` (12-09 16:34 +0900 · 위 끝 제거), `COAT3A1-P2-01` 커밋 `ddaec68f0` (12-09 17:52 +0900 · `d1_rel ≤ 15%`) 모두 원문·커밋 일치 `[원자료 대조]`. `R(p)` 식 (6:4:3) 정확: `R(0.5)=1.677519`, `R(3)=4.108108`, `R(0+)=1.409421`, `p(1.677)=0.499117` (`p(0.843)=-1.505128` on 24–48c) `[직접 재현]`. 반례 `[직접 재현]`: ① 비수렴 계단-평평 `(0.55, 0.49, 0.4899)` (`R = 600`) 는 `(f2)` 통과 · `(f3)` 실패; ② 정직한 느린 수렴 `p = 0.45` (`R = 1.6484`) 및 정직한 빠른 수렴 `p = 2.5` (`d1 = 15.40% > 15%`, `d2 = 4.50%`, `R = 3.42`) 는 `(f2)` 거부; ③ 끊기 띠 `p = 0.4995` (`R = 1.677225`) 는 `1.677` 통과 · `R(0.5)` 실패. `(f2)` 권고는 12-09 GC-1 효력 유지 + `S6` 의무 보고 + §8-4 점근 차수 부인으로 정당화됨. |
| **Q5 ((b) 시간쌍)** | **닫힘 (P2-05 한계 보강)** | 18c `P_bar_W` 는 C-2 `P_bar_W` 사다리 (24–48c) 에 없고 비영 압착 (`> 0`) 에만 들어가므로 18c `P_bar_W` 시간 오차가 0 이하로 부호를 뒤집지 않는 한 C-2 `P_bar_W` 판정을 바꾸지 못함 `[추론]`. 반면 ① 48c 시간쌍 비단조 반례 (18/24/36c ≤ 3% 통과, 48c = 8.5% 미관측) 와 ② 모든 시간쌍 ≤ 5% 통과 하에서도 물리 `dt` 차이 (`0.75 : 0.50 : 0.375 dt36`) 가 GC-1 을 거짓 PASS (`R: 1.000 → 1.879`) 및 거짓 FAIL (`R: 2.000 → 1.606`) 양방향으로 뒤집는 구체 반례를 직접 구성함 (**`P2-05`**) `[직접 재현]`. |
| **Q6 ((a)(c)(d)(e) · 시드 규칙)** | **닫힘** | 첫 계획 커밋 `658818e74` (12-15 08:41 UTC, C-0 발사 `bbb1e2723` 12:13 UTC 전) L175·L176·L180 에 세 핵심 문장 존재 직접 확인 `[원자료 대조]`. `(a1)(c1)(d1)(e1)` 는 결과 전 계획/r2 지위와 정합. 보고만 칸 · 가상 판정표의 판정 격리는 §11 시험 요구로 고정됨. 시드 규칙 ①·② (같은 등록 내 교체 금지 + 다음 등록 시드 집합에 `s404` 필수 포함 + 앙상블 규칙 결과 전 확정) 는 등록 간 시드 고르기를 실질적으로 닫음 (단 `r4` 에서 가중/중앙값 규칙이 `s404` 실패를 희석할 여지는 `r4` 결과 전 반박 몫 `[추론]`). |
| **Q7 (관문 시드 `s404`)** | **닫힘 (`GO`)** | `404 → 505 → 606` 결과 전 순서 고정 · 첫 통과 선택 규칙이 시드 고르기를 닫음. Python 3.14.10 · NumPy 2.5.4 교차 판에서 `geom_s404_20261216.json` (`sha12=ec23b080cfdf`) · `geom_s303_20261215.json` (`sha12=902560d805b7`) 모두 `byte_equal=True`, `rule_pass=True` 4/4 직접 재현 `[직접 재현]`. 코팅 경로 `git grep` 결과 기존 계산 흔적 0건 (사전 공격 리뷰 예시 + 이 핀 문서 3건만) `[원자료 대조]`. Stage 2B 등록 (`preregistration.md` L14–16) 시드 목록 = `{s101, s202, s303}` 확인 `[원자료 대조]`. 발사 전 서버 재현 실패 시 505 자동 전환 금지 · 1저자 에스컬레이션 조건 적정 (서버 NumPy 1.26.4 재현은 발사 전 점검 몫 `[미확인]`). |
| **Q8 (사전 측정식 PA-P101)** | **닫힘** | 9팔 전부 예측식 정의 완료 (`R1` 은 D0/D5 중 큰 쪽 D5 `124.04 ms`, 나머지 8팔은 C-0 유일 칸, `probe` 는 `s202` · 1회 실행 고정) `[원자료 대조]`. 숫자 전부 일치 `[직접 재현]`: `R9 = 20.3350 h` (`×1.5 = 30.5024 h`, `probe48 ≤ 531.99 → 532.0 ms`, `1.1720×`), `R6 = 16.8138 h` (`×1.5 = 25.2207 h`, `probe36 ≤ 356.58 → 356.6 ms`, `1.4175×`), `R3/R7/R8 = 9.3099 h` (`probe36 ≤ 643.99 → 644.0 ms`, `2.5600×`), 9팔 합 `81.8930` 코어시간, 메모리 `1.2862 → 1.29 GB`, C-0 앵커식 `R9 = 25.2485 h` (`×1.5 = 37.8728 → 37.87 h`). C-0 `_probe_ok` 가 빠뜨린 `observer_consistent == True` 를 r3 §4-3 L144 가 명시적으로 추가함. (주의: C-0 `dry-bench` 는 48코어 제출 노드, 본 런은 152코어 계산 노드에서 실행되었음 → **`P3-02`**, 여유 `1.5×` 유지 권고 타당.) |
| **Q9 (이미 본 칸 / 결과 전 칸)** | **닫힘** | 결과 전 = `s404` 7팔 (`R1–R6, R9`: L · C 전부) + `R8` 의 `RELEASE · HOLD_FREE` (L · NEG) 일치 `[원자료 대조]`. `R7` 은 r2 `DT36H_S202` 와 동일 입력, `R8` PINCH+DWELL 은 C-0 `D7` 과 동일 입력. r2/v2.3/C-0 영수증의 관문 유입 차단은 `study_scope` 상이 문자열 (§0 머리) + `sha256` 핀 재생 전용 및 관문 입력 시 `TECH-도구` (§6-4 L290 · L304) 로 명확히 봉쇄됨. |
| **Q10 (숫자 · 표지)** | **닫힘 (P3-01 경미 1건)** | 걸음 8조합 `[52660, 70213, 105319, 105319, 140425, 210635, 140425, 280848]`, `dt_hex` 7/7 비트 일치, `R7` r2 실측 `7.5087 → 7.51 h`, `R9` `20.33 h`, 48c 시간쌍 `34.57–40.67 → 34.6–40.7 h`, §5-0 표 15행, L-A 여유 배수 (`5.35e4–1.09e5` ≈ `5.4e4–1.1e5`, r2 최소 `1.414e5 → 1.4e5`), `R(p)`, Richardson 비 (`1.4528`, `1.5000`), 사전 측정 숫자 전부 원자료·산술 재현 일치 `[직접 재현]`. 유일한 오기: §4-0 L95 `s101` 압착 깊이 `0.1340` → 실제 **`0.1339`** (**`P3-01`**). `[관찰]` · `[추정]` · `[진단]` · `[미확인]` 표지 제자리 확인. |
| **Q11 (정직 기록 · 가상 판정표)** | **닫힘 (P2-05 `S10` 권고)** | `s202` 에서 권고 묶음 전체 참 · 엄격 대안 9중 8 거짓 (`S4` W/2 만 참) 100% 일치 `[직접 재현]`. 4/6 권고 (`a1, c1, d1, e1`) 가 C-0 이전 계획/r2 규칙이고, `(f2)` 는 r2·C-0 이전 12-09 GC-1 의 위 끝 제거를 유지하며 하한만 `0.843 → 1.677` 로 강화했으므로, 미접촉 관문 시드 `s404` + 코드 자동 산출 가상 판정표 (`S1–S9, L1–L3`) 결합은 정당화됨 (결과 맞춤 P1 아님). 단 `(b-ii)` 는 C-0 이후 원칙이라 `s202` 통과 쪽과 일치하므로, 1저자가 시간쌍 완화 인상을 완전히 없애려면 추가 런 0건인 `(b-iii)` 선택 가능 (결정 = 1저자 몫). §8-6 대응 `S10` (`24→36→48c` `d2_rel ≤ 3.33%`) 추가 및 L345 에 48c 시간쌍 명시 권고 (**`P2-05`**). |
| **Q12 (C-0 원자료 · 코드 ↔ 문면)** | **원자료 GO / 코드 대조 P1-01 · P1-02 · P2-04 · P3-02 · P3-03** | C-0 원자료 재확인 전부 통과: `SHA256SUMS.txt` 11/11, `--evaluate-only` 29/29, `--verify-out` `pass: true`, `--read-dry-bench` `OK_D4_IN`, 교차 검사 80/80, `D0` 2+9칸 비트 일치, `R2_REF` 77/77 (비메타 63/63) 비트 일치, `C2_CONDITION_MET` (`0.0176571371985662`), `ULP(K_before) - W_b` 4/4 최대 건 비트 일치 `[직접 재현 · 원자료 대조]`. 코드 ↔ 문면 불일치 5건 발견: `_sanitize_json` + `NONFINITE_OR_MISSING_*` (**`P1-01`**), `COMPLETE_ALL_EXITED` + `DOMAIN_EXIT_PINCH`/`DWELL` (**`P1-02`**), `_eval_gc1_scale_invariant` `R = None` + `_rel_pair_strict(NaN, 0.0)` (**`P2-04`**), `min_am_jn_node` `1e-12` 허용 + `r2` 부울 3곳 (**`P3-03`**), C-0 README §5 누락 3건 (**`P3-02`**). |

---

## 4. 고칠 문장 제안 (v0.2 → v0.3 최소 개정안)

1. **§6-1 L256 · L259 (`P1-01`, `P1-02`, `P2-02`)**:
   - L256 끝에 추가: *"단, 네 부분 합 중 어느 하나라도 비유한(또는 관측기 비유한 표지)이면 `TECH-팔` 로 분류하며, 이 경우 `sum_pos_subproj` 비트 일치 검사 실패를 `TECH-도구` 로 승격하지 않는다."*
   - L259 교체: *"L-A 교차 검사 (어긋나면 TECH-도구; 단 비유한 표지가 있는 `TECH-팔` 또는 정상 조기 중단 `DOMAIN_EXIT_PINCH`/`DWELL` · `TIME_LIMIT` 의 미실행 단계는 제외): C-0 의 교차 검사 10개 전체 + `COMPLETE_ALL_EXITED` 일 때 `RELEASE` · `HOLD_FREE` 기대 호출 수 = `max(0, min(s_hi, last_exit_step) - s_lo + 1)` (동결 r2 L1280–1283) 및 전체 기대 호출 수 = `last_exit_step`."*
2. **§6-4 L288–291 · L294 · L300 (`P1-01`, `P1-02`, `P2-01`)**:
   - L288 (`FAIL`): *"`_verify_finite_gl` 의 `INVALID_BOOL_*` · `NONFINITE_OR_MISSING_*` 및 r2 부울 3곳 (`pinch_dwell_completed`, `adhesion.enabled`, `ke_release_start_sum_consistent`) 을 r3 평가기가 분리한다. 정상적인 `DOMAIN_EXIT_PINCH`/`DWELL` (`pinch_dwell_completed == False`, `exit_step` 까지 관측 일관) 의 필연 파생 값 (`steps_done < planned_steps`, `sim_time < T_tot`, `n_unobserved > 0`, `P_dwell == None`) 은 `TECH-도구` 로 승격하지 않고 바로 `FAIL` 로 확정한다."*
   - L289 (`TECH-팔`): *"동결 코어가 `_sanitize_json` 으로 비유한을 `None` 치환하므로, r3 관측기/래퍼는 비유한 발생을 엄격 JSON `nonfinite_events` (`kind ∈ {"nan","+inf","-inf"}`, `field`, `phase`, `step`) 로 별도 기록해 `float.hex`/종류 재실행 대조에 쓴다. 다시 돈 판이 다른 `TECH-팔` 이거나 한 팔의 총 TECH 재실행이 1회를 넘으면 (혼합 TECH 전이 포함) 더 돌리지 않고 `3B0_R3_TECH_HOLD` 로 닫고 1저자에게 올린다."*
   - L290 (`TECH-도구`): *"`n_unobserved > 0` · 걸음 수 · `T_tot` 어긋남은 `status ∈ {"COMPLETE", "COMPLETE_ALL_EXITED"}` 일 때만 `TECH-도구` 다. 예외 귀속은 `MemoryError` → `TECH-자원` 우선, 그 밖은 호출 스택의 첫 리포 모듈 (잠긴 코어 걸음 도중 = `TECH-팔`, 걸음 전 · 걸음 루프 이후 후처리 · r3 코드 = `TECH-도구`) 로 정한다."*
   - L300: *"환경 변경 9팔 재실행은 클러스터 OS/모듈 교체 등으로 동일 환경 재실행이 불가할 때 결과 전 1저자 승인 1회에 한해 허용한다."*
3. **§6-3 L276 (`P2-04`)**: *"동결 `_eval_gc1_scale_invariant` 는 `_sanitize_json` 을 거쳐 `|d2| ≤ 1e-30 ∧ |d1| > 0` 일 때 `R = None` 을 반환하므로, r3 덧씌움과 가상 판정표는 `ord_ok` · `R is not None` 방어를 두고 TECH-팔 비유한 검사를 `_rel_pair_strict` 호출 전에 선행한다."*
4. **§4-0 L95 (`P3-01`)**: `s101 0.1340` → `s101 0.1339`.
5. **§6-7 L330–345 (`P2-05`)** · **§11 L428 (`P2-03`)**: `S10` (`24→36→48c` `d2_rel ≤ 3.33%`) 추가 · L345 에 `48c 시간쌍` 명시 · §11 L428 의 200걸음 시험을 4단계 분할(예: 각 50걸음)로 명시.

---

## 5. 닫힌 항목 · 닫지 않은 것 · 돌린 명령

### 닫힌 항목 (이 회차 검증 완료)
- C-0 원자료 `return_412184/` 11/11 해시, 29/29 평가 재현, `--verify-out`, `--read-dry-bench`, `D0` 재생, `R2_REF` 77/77, 교차 검사 80/80, `ULP - W_b` 4/4, `C2_CONDITION_MET` (`GO`).
- `geom_s404_20261216.json` · `geom_s303_20261215.json` 교차 판 바이트 재현, 규칙 4/4, 코팅 경로 `s404` 흔적 0건 (`GO`).
- 등록 v0.2 전체 숫자 교차검증 (걸음 · `dt_hex` · 비용 · 사전 측정식 · `R(p)` · §5-0 15행 · L-A 여유 배수) 및 동결 코드 핀 16/16 · `scripts`/`docs/data` 무변경 확인.
- Q1–Q12 전수 반례 검증 및 2개 P1 · 5개 P2 · 3개 P3 확정.

### 닫지 않은 것 (이 회차 범위 밖 / 다음 단계)
- 등록 초안 v0.3 개정 및 `COAT3B0R3-P1-01` · `COAT3B0R3-P1-02` 종결 좁은 재확인.
- 1저자 비준 (§10 Q1–Q14), r2 HOLD 봉인 확인, r3 도구 코드 및 시험 구현 · 구현 재확인, 서버 판 `s404` 기하 재현 및 발사 전 사전 측정, 3B-1 r3 등록.

### 돌린 명령 (읽기 전용 · 서버 미접속 · 새 MPM 걸음 0)
```bash
# 통합 결정론 검증 및 반례 스크립트 2회 실행 (RUN1 == RUN2 바이트 일치)
python3 -I docs/reviews/agy_coat3b0r3_prereg_evidence_20261216/verify_coat3b0r3_prereg.py > /tmp/coat3b0r3_run1.txt
python3 -I docs/reviews/agy_coat3b0r3_prereg_evidence_20261216/verify_coat3b0r3_prereg.py > /tmp/coat3b0r3_run2.txt
cmp -s /tmp/coat3b0r3_run1.txt /tmp/coat3b0r3_run2.txt
```
(위 스크립트 내부에서 요청서 §4 의 `sha256sum -c SHA256SUMS.txt`, `--evaluate-only`, `--verify-out`, `--read-dry-bench`, 동결 코드 해시 16/16, `git diff --stat`, `git show 658818e74`, `geom_report` `s404`/`s303`, `git grep` `s404`, `R(p)`, 걸음 수, `dt_hex`, §4-3 사전 측정식, §5-0 전체 대입, P1-01/P1-02/P2/P3 반례를 일괄 실행함.)
