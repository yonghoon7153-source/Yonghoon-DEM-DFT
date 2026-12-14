[AGY 독립 리뷰] COAT3B0R2-HOLD-1214 — 판독 GO (3B0_R2_HOLD 확정 지지 · 3B-1 r2 자동 차단 유지)
요청: docs/reviews/rebuttal_coating3b0r2_hold_request_20261214.md
표지: Antigravity 독립 반박 (Codex verified 아님 · 리뷰 핀 claude/sdcp-dem-manuscript-si-pqwtv8 @ c97008b49036458196b5bf092e01f4923f4402cb · Codex·agy 두 창 병렬 반박 중 agy 반박 창 단독 작성)

> **필수 범위 표지 (원문 그대로 유지)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R2-C1` · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정".

---

## 0. 결론 및 적용 범위

- **결론**: **`판독 GO`** — **`docs/data/coating_stage3b0_r2_20261214/` 의 `3B0_R2_HOLD` 판독 확정 지지 · `3B-1 r2` 자동 차단 유지** (`새 P1 = 0건 · P2 = 4건 · P3 = 3건`).
- **오독 방지 명시**: 여기서 **`판독 GO`** 는 문턱·정의·동결 자산을 0 바이트도 바꾸지 않고 `return_406840/` 원자료에서 도출한 **`3B0_R2_HOLD` 판독(`G3B0-R2-L = False`, `G3B0-R2-NEG = True`, `G3B0-R2-C = False`, 7/7 `COMPLETE`, `3B-1 r2` 진입 차단)** 의 수치·절차 정합성을 승인한다는 뜻이다. **`3B0_R2_PASS` 승인, `G3B0-R2-L` 사후 완화 승인, 또는 `3B-1 r2` 진입 승인이 절대 아니다.**
- **범위**: `docs/data/coating_stage3b0_r2_20261214/` (`README.md` · `recheck_20261214.json` · `return_406840/`), 등록서 `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (v3.2), 실행기 `docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh`, 평가기 `scripts/coating_mpm_stage3b_r2.py`, 계산 코드 `scripts/coating_mpm_stage3b.py` · `scripts/coating_mpm_stage3a.py` · `scripts/coating_mpm_impact_pilot.py` 의 읽기 전용 독립 재계산·대수 증명·잠금 커널 단일 스텝 반례 검증까지. 새 시뮬레이션 런 0건, 문턱·정의·동결 자산 0 바이트 무변경 `[직접 재현]`.
- **핵심 요약**:
  1. **R1 (재계산 전수 일치)**: `return_406840/SHA256SUMS.txt` 9/9 OK, 실행기 21개 코드 핀 21/21 일치, 요약 출처 해시 25/25 일치, 핀 평가기(`ab689901…`) 및 순수 파이썬 독립 재계산이 `recheck_20261214.json` 및 `stage3b0_r2_summary.json` 과 **0.00e+00 오차로 완전 일치**한다 `[직접 재현]`.
  2. **R2 (L 실패 원인 정밀 규명)**: 세 팔의 `sum_pos_subproj` (`1.51e-23`, `1.69e-22`, `6.84e-22`) 는 **100.0% 전량 `sum_pos_blade` 에서만** 발생했으며(`sum_pos_se_se = sum_pos_st1 = sum_pos_st2 = 0.0`, 7/7 팔), `project_top_blade_unilateral` 은 정확한 실수 산술에서 $w_{\text{blade}}^{\text{exact}} \le -\frac{1}{2}m_k v_{\text{close}}^2 < 0$ 으로 절대 양의 에너지를 주입할 수 없다 `[원자료 대조 · 직접 재현]`. 반면 `w_blade = (k_gb - k_ga) - w_b_step` 계산은 $K_{ga} \approx 4.3\times 10^{-6}\text{–}5.9\times 10^{-6}$ (`1 ULP = 8.470e-22`) 전역 합에서 상쇄가 발생해, 잠금 커널 단일 스텝 직접 호출 반례(`PINCH`, $v_{\text{close}} = 10^{-12}\text{–}5.1\times 10^{-11}$)에서 `exact < 0` 인데 IEEE-754 `fl_w_blade = +9.23e-24 .. +2.49e-23` (`0.011–0.029 ULP(k_ga)`) 를 재현한다 `[직접 재현]`. 단, 영수증은 스칼라 총합만 저장하므로 영수증만으로 발생 단계·횟수를 확정할 수 없고 `README §2-1` 의 `max_w_b` 기준 어림(`1.5e-20`)은 기준 에너지가 틀렸다(P2-01).
  3. **R3–R4 (HOLD 유일성 및 C 판독)**: `== 0.0` 은 Stage 3A `tol_proj` (`coating_mpm_stage3a.py:1000–1002`) 에서 Stage 3B v2.3/v3.2 로 의도적으로 강화된 등록 규칙이며, 표지 없는 개정 없이 유일한 판독은 `3B0_R2_HOLD` 다. 설령 `L` 을 사후 개정해도 `G3B0-R2-C` 가 독립적으로 3건(`dt36 P_dwell 5.20%`, `grid P_bar_W d2_rel 10.39% R=0.416`, `grid P_dwell d2_rel 4.76% R=0.277`) 실패해 **`3B0_R2_HOLD` 는 이중으로 잠겨 있다** `[직접 재현]`.
  4. **P2 4건 · P3 3건**: 모두 판정·관문 진릿값·보고 수치를 바꾸지 않는 README 문구·근거 정밀화 및 실행기 원장 기록 항목이므로 **판독 HOLD 사유(P1)는 0건**이다.

---

## 1. 새 지적 목록 (P1 0건 · P2 4건 · P3 3건) 및 고칠 문장 제안

### 1-1. P1 (판정·보고 숫자·주장을 뒤집는 결함)

- **없음 (0건)**. `return_406840/` 원자료, `recheck_20261214.json`, `stage3b0_r2_summary.json` 간 수치·관문·판정 불일치 0건, 동결·봉인 자산 변조 0건, 필수 표지 누락 0건 `[직접 재현]`.

### 1-2. P2 (알려진 한계 · 기록 정밀화 · 원장 등재 대상 — 4건)

#### `COAT3B0R2-P2-01` (R2 · R7) — `README §2-1` 의 `sum_pos_subproj` 원인 귀속 누락, 잘못된 반올림 기준(`max_w_b` vs `k_ga`), 및 영수증 관측 한계 미명시
- **위치**: `docs/data/coating_stage3b0_r2_20261214/README.md` §2-1 L27–28.
- **근거**: `[원자료 대조 · 직접 재현]` (`verify_coat3b0r2_hold.py [S3]·[S4]`).
- **기대값 vs 실제값**:
  - **실제 원자료**: 7팔 전수에서 `sum_pos_se_se = sum_pos_st1 = sum_pos_st2 = 0.0` 이고, 세 실패 팔의 `sum_pos_subproj` **100.0%가 단독으로 `sum_pos_blade`** 에서 발생했다(`C24_DT24_S202: 6.839e-22`, `C36_DT36H_S202: 1.691e-22`, `C36_DT36_S101: 1.512e-23`). 그러나 `README §2-1` 은 `sum_pos_blade` 단독 귀속 사실을 적지 않았다.
  - **반올림 기준 스케일 오류**: `README L28` 은 `max_w_b (6.9e-05–9.7e-05)` 의 1 ULP(`≈ 2.2e-16 × 7e-05 ≈ 1.5e-20`, 정확히는 `math.ulp(6.93e-5) = 1.355e-20`) 와 비교했다. 그러나 `w_blade = (k_gb - k_ga) - w_b_step` (`coating_mpm_stage3b.py:1460`) 의 상쇄 양자(quantum)는 누적 최대 일 `max_w_b` 가 아니라 **그 스텝의 순간 격자 운동에너지 `k_ga`** (`ke_apic_release_start ≈ 4.26e-6..5.64e-6`, `math.ulp(5e-6) = 2^{-70} = 8.470e-22`) 이다. 올바른 기준(`ulp(k_ga)`)으로 보면 `6.84e-22` 는 `0.05 ULP(max_w_b)` 가 아니라 **`0.807 ULP(k_ga)`** (약 16배 더 밀착된 단일 ULP 영역)이다.
  - **영수증 관측 한계 누락**: `arm_receipt.json` 은 누적 스칼라 `sum_pos_blade` 만 저장하고 양수 발생 스텝 수·최대 단일 스텝 값·단계별(`PINCH`/`DWELL`/`RELEASE`/`HOLD_FREE`) 분해를 저장하지 않으므로, 코드 대수 증명만으로 "실제 에너지 주입 배제" 와 "영수증 단독으로 발생 스텝·단계 확정" 을 구분해 적어야 한다.
- **재현 명령**:
  ```bash
  python docs/reviews/agy_coating3b0r2_hold_evidence_20261214/verify_coat3b0r2_hold.py
  # [S3]·[S4] 출력 확인: 100% sum_pos_blade, ulp(ke_rel)=8.470e-22, PINCH 반례 fl_w_blade=+9.23e-24..+2.49e-23
  ```
- **고칠 문장 제안** (`README.md` L28 교체):
  > - 원인 귀속 및 크기: 세 팔 모두 `sum_pos_se_se = sum_pos_st1 = sum_pos_st2 = 0.0` 이며 **100% `sum_pos_blade` 에서만** 나왔다 `[원자료 대조]`. `project_top_blade_unilateral` 은 정확한 산술에서 항상 $w_{\text{blade}} \le 0$ 이나, 코드(`w_blade = (k_gb - k_ga) - w_b_step`)는 이동 날(`PINCH`/`RELEASE`) 스텝에서 순간 격자 운동에너지 `k_ga` (`~4.3e-6–5.6e-6`, `1 ULP = 8.47e-22`) 를 전역 차감하므로 `0.018–0.807 ULP(k_ga)` 규모의 배정밀도 상쇄 반올림이 발생할 수 있다 `[직접 재현 · 단일 스텝 반례]`. 다만 현 영수증은 스칼라 누적합만 저장해 양수 발생 스텝 수·단계를 직접 확인할 수 없으므로 `[추정 · 영수증 단독 확정 불가]`, r3 에서 단계별 카운터와 국소 소산 대조를 추가한다. 기존 3B-0 r2 판정을 통과로 바꾸는 것은 결과 뒤 개정이라 표지가 필요하다.

#### `COAT3B0R2-P2-02` (R5) — `s3b0_r2_run.sh` 의 비-네임스페이스 `RUN_DIR` 상속 위험 및 `do_status` 활성 경로 미표시 (원장 등재 필요)
- **위치**: `docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh` L17, L346, L350, L492; `docs/data/coating_stage3b0_r2_20261214/README.md` §1 L13.
- **근거**: `[원자료 대조 · 직접 재현]` (`verify_coat3b0r2_hold.py [S7]`).
- **기대값 vs 실제값**:
  - **실제 코드**: `s3b0_r2_run.sh:17` 은 범용 환경변수 이름 `RUN_DIR` 을 그대로 상속한다(`RUN="${RUN_DIR:-$HOME/coating_stage3b0_r2_run_20261213}"`). 이번 회수 사고에서는 호출한 명령이 `status`(읽기 전용)와 `bundle`(`verify_code_pins` L520 에서 즉시 중단)이었기에 다른 트랙 폴더에 쓰기가 0건이었지만, **만약 `dry-bench` 가 같은 환경에서 호출됐다면 L346 `mkdir -p "$RUN"` 및 L350 `echo "FAIL" > "$RUN/.dry_bench_last_status"` 가 타 트랙 폴더에 파일을 쓸 수 있었다** (`submit`/`run` 도 동일 경로 상속 위험).
  - 또한 `do_status` (`L492`) 출력은 `mode`, `role`, `state`, `arms_done` 만 출력하고 활성 디렉터리 식별자(상대 basename 또는 stage marker 검증 결과)를 출력하지 않아 사용자가 잘못된 `RUN_DIR` 을 보고 있음을 즉시 인지하기 어렵다.
- **재현 명령**:
  ```bash
  python docs/reviews/agy_coating3b0r2_hold_evidence_20261214/verify_coat3b0r2_hold.py
  # [S7] 출력 확인: s3b0_r2_run.sh L17/L346/L350/L492
  ```
- **원장 등재 및 고칠 문장 제안** (`README.md` L13 보강 — 실행기 수정은 동결 기간 외 다음 도구 판에서 처리):
  > - ⚠ 운영 메모 (원장 등재 권장 · 다음 실행기 판 보강 항목): `s3b0_r2_run.sh` L17 이 범용 `RUN_DIR` 환경변수를 상속해 첫 `status` · `bundle` 이 다른 트랙 폴더를 읽었다(이번 호출은 읽기 및 핀 검사 단계에서 멈춰 쓰기 0건 `[요청자 보고 · 코드 대조]`, 다만 `dry-bench` L350 등 쓰기 경로는 오기록 위험이 있어 다음 실행기 판에서 단계 전용 변수명 `S3B0_R2_RUN_DIR` 및 스테이지 마커 검사 도입을 원장에 등재한다) → 변수를 모두 명시해 다시 돌렸다.

#### `COAT3B0R2-P2-03` (R4 · R7) — `README §2-2` 표 머리말 `등록 (≤ 0.05)` 부정확 및 `P_dwell` `GC-1` 실패 사유 모호 표현
- **위치**: `docs/data/coating_stage3b0_r2_20261214/README.md` §2-2 L32, L38–39.
- **근거**: `[원자료 대조 · 직접 재현]` (`recheck_20261214.json:310–355`, `coating_mpm_stage3a.py:1241–1286`, `verify_coat3b0r2_hold.py [S3]·[S6]`).
- **기대값 vs 실제값**:
  - **표 머리말(L32)**: 열 제목이 `등록 (≤ 0.05)` 인데, L38–39 의 `격자 18 → 24 → 36c (GC-1)` 행은 `|d2|/|x3| ≤ 0.05` (`ga_ok`) 만으로 통과하는 규칙이 아니라 `ga_ok ∧ (sat_ok [≤ 2%] ∨ ord_ok [d1·d2>0, R ≥ 0.843, |d1|/|x3| ≤ 15%])` 규칙이다. 실제로 L39 `P_dwell` 은 `d2_rel = 4.76% ≤ 5%` (`ga_ok = True`) 인데도 실패했으므로, 머리말 `등록 (≤ 0.05)` 만 보면 독자가 왜 실패했는지 모순처럼 보인다.
  - **모호 표현(L39)**: `**실패** (포화 · 차수 증명 없음)` 은 한국어 독해상 "`sat_only_no_order_proof` (포화는 됐으나 차수 증명 없음)" 으로 오독될 위험이 크다. 실제 `recheck_20261214.json:347–351` 값은 `ga_ok=true`, **`sat_ok=false` (`4.76% > 2.0%`)**, **`ord_ok=false` (`R = 0.277 < 0.843`, 격자 차가 오히려 3.61배 확대)**, `sat_only_no_order_proof=false` 다.
  - 또한 §2-2 에는 `s202` 격자 사다리에서 `pinched_disk_ids_dwell_end` 가 `[1,3,6]` (18c) → `[3,6]` (24c/36c) 로 바뀌고, `C36_DT36` 의 `P_dwell` (`0.4663`) 만 `dt36` 시간 오차(`−0.0256`)로 내려앉은 핵심 진단 맥락이 빠져 있다.
- **재현 명령**:
  ```bash
  python docs/reviews/agy_coating3b0r2_hold_evidence_20261214/verify_coat3b0r2_hold.py
  # [S3] grid_18_24_36.P_dwell 및 [S6] diag_temporal_vs_grid 출력 확인
  ```
- **고칠 문장 제안** (`README.md` L32 및 L39 교체):
  > L32: `| 비교 | 양 | 값 (기준 · 세밀) | 상대 차 | 등록 판정 (dt쌍 ≤ 5% · 격자 GC-1) |`
  > L39: `| 격자 18 → 24 → 36c (GC-1) | P_dwell | d1 −0.0062 · d2 −0.0222 | d2 4.76 % · R 0.277 | **실패** (ga_ok 참 · sat_ok 거짓 [4.76%>2%] · ord_ok 거짓 [R=0.277<0.843, 차 3.61배 확대]) |`

#### `COAT3B0R2-P2-04` (R1 · R5) — `README §2` 의 `summary_consistency.pass = false` 설명 누락 및 `README §3 L45` 의 "봉인 완료" 조기 단정
- **위치**: `docs/data/coating_stage3b0_r2_20261214/README.md` §2 L17–18, §3 L45.
- **근거**: `[원자료 대조 · 직접 재현]` (`recheck_20261214.json:27–32`, `coating_mpm_stage3b_r2.py:1718–1719`, `verify_coat3b0r2_hold.py [S2]·[S7]`).
- **기대값 vs 실제값**:
  - **`summary_consistency.pass = false` 미설명(L18)**: `recheck_20261214.json` 에는 `"summary_consistency": {"pass": false, "errors": ["recomputed_G3B0_R2_L_not_true"]}` 가 기록돼 있는데, `README §2 L18` 은 `다시 계산 = 실행 요약과 같음` 만 적고 왜 `summary_consistency.pass` 가 `false` 인지 밝히지 않았다. 실제로 요약과 재계산 값 사이 불일치는 0건이며(`details_ev_eq_summary = True`), `verify_stage3b0_r2_summary_consistency` (`coating_mpm_stage3b_r2.py:1718–1719`) 가 `G3B0-R2-L != True` 일 때 완전 검증 묶음(`verified_complete`) 반출을 막기 위해 `pass=False` 를 내는 설계 때문이다.
  - **`SELF-232` 조건 조기 단정(L45)**: `README §3 L45` 는 `` `SELF-232` (동결 시험의 주소 접두) = 3B-0 r2 봉인 뒤 다음 도구 판 (1저자 12-14 Q3) — 이 회수로 그 조건이 섰다 `` 라고 적었다. 그러나 이 폴더는 아직 **`class=partial_or_unverified` 회수 + 읽기 전용 재확인 단계**이며, Codex·agy 두 반박과 1저자 공식 봉인 승인 이전이다. "이 회수로 그 조건이 섰다" 는 문구는 회수 직후 상태를 공식 `3B-0 r2 봉인` 완료와 혼동시킨다.
- **재현 명령**:
  ```bash
  python docs/reviews/agy_coating3b0r2_hold_evidence_20261214/verify_coat3b0r2_hold.py
  # [S2] summary_consistency 및 [S7] readme_sec2_explains_summary_consistency_false / readme_has_self232_premature_line 확인
  ```
- **고칠 문장 제안** (`README.md` L18 보강 및 L45 교체):
  > L18 보강: `- **판정 = 3B0_R2_HOLD** (다시 계산 = 실행 요약과 관문·세부 수치 전수 일치 · 단, verify_stage3b0_r2_summary_consistency 는 완전 검증 반출 차단 규칙으로 G3B0-R2-L 거짓 시 summary_consistency.pass = false [recomputed_G3B0_R2_L_not_true] 를 반환함) · 관문 G3B0-R2-L **거짓** · G3B0-R2-NEG 참 · G3B0-R2-C **거짓** · 7 팔 모두 COMPLETE.`
  > L45 교체: `` - `SELF-232` (동결 시험의 주소 접두) = 3B-0 r2 봉인 뒤 다음 도구 판 (1저자 12-14 Q3) — 이 회수로 7팔 원자료는 확보됐으며, 두 독립 반박과 1저자의 3B-0 r2 HOLD 봉인 확정 뒤 진행한다. ``

### 1-3. P3 (표기·완전성 보완 — 3건)

#### `COAT3B0R2-P3-01` (R5 · R7) — `README §1 L11` 의 64자 sha256 백틱 감싸기 및 리포 외 `.tgz` 해시 근거 표지 구분
- **위치**: `docs/data/coating_stage3b0_r2_20261214/README.md` §1 L11.
- **근거**: `[원자료 대조 · 직접 재현]` (`verify_coat3b0r2_hold.py [S7]`).
- **내용**: 64자 sha256 해시가 백틱으로 감싸져 있으며(`bt64_files=['README.md']`), 해당 `.tgz` 아카이브 자체는 리포에 없고 풀어놓은 `return_406840/` 9개 파일과 `SHA256SUMS.txt` 만 리포에 있다. 따라서 리포 내 `SHA256SUMS.txt` 9/9 일치(`[직접 재현]`)와 리포 외 `.tgz` 해시(`[요청자 보고 · 수신 당시 대조]`)를 분리 표기하고 64자 해시의 백틱을 제거하는 편이 위생·출처 규칙에 부합한다.
- **고칠 문장 제안** (`README.md` L11):
  > `  - 등록 회복 경로 bundle-partial = BUNDLED_PARTIAL file=stage3b0_r2_partial_receipt.tgz class=partial_or_unverified verdict=3B0_R2_HOLD arms=7/7 · 리포 외 수신 tgz sha256 2a8ef4cad1bc8de7e8d4a5f1325a8e8a45254eb300429dc20835f2230fa03640 [요청자 보고 · 수신 시 대조] (리포 내 return_406840/ 9개 파일은 SHA256SUMS.txt 전수 대조 가능).`

#### `COAT3B0R2-P3-02` (R7) — `README §2-1` 에 나머지 4팔 잔차 상한 및 전 7팔 `max_Pi = 0.0` · `n_hold_free_jbn_pos = 0` 누락
- **위치**: `docs/data/coating_stage3b0_r2_20261214/README.md` §2-1 L24–27.
- **근거**: `[원자료 대조 · 직접 재현]` (`verify_coat3b0r2_hold.py [S3]`).
- **내용**: 표에는 실패한 3팔의 최대 잔차(`1.61e-13`)만 보이지만, 통과한 4팔 중 `S3B0R2_C36_MU50_DT36_S202` 의 등록 잔차가 `1.92e-13` 으로 전체 7팔 최댓값이다(여전히 등록 한도 `1e-12` 이하). 또한 `max_Pi_over_max_w_b = 0.0` (7/7), `max_registered_step_identity_rel_residual ≤ 5.43e-17` (7/7), `n_hold_free_jbn_pos = 0` (`G3B0-R2-NEG` 두 `36c` 팔)을 함께 적으면 L·NEG 건전성 요약이 완결된다.
- **고칠 문장 제안** (`README.md` L27 끝에 한 문장 추가):
  > `나머지 네 팔은 sum_pos_subproj == 0.0 (전체 7팔 최대 등록 잔차 1.92e-13 ≤ 1e-12 · max_Pi = 0.0 · cum_E_exit = 0.0) 이며, G3B0-R2-NEG 두 36c 팔은 모두 n_attached = 0 · bar_theta = 0.0° · n_hold_free_jbn_pos = 0 이다.`

#### `COAT3B0R2-P3-03` (R4 · R7) — `README §2-2 L40` 의 36c 시드 산포 분모 기준 · `P_bar_W` 시드 차 · `I_pinch` 진단 수치 누락
- **위치**: `docs/data/coating_stage3b0_r2_20261214/README.md` §2-2 L40.
- **근거**: `[원자료 대조 · 직접 재현]` (`recheck_20261214.json:215–236, 356–392`, `verify_coat3b0r2_hold.py [S6]`).
- **내용**: 요청서 R4는 "약 37%" 라고 썼는데 이는 `s202` 기준 상대차(`|0.4663 - 0.2931| / 0.4663 = 37.13%`)이며 두 시드 평균 기준으로는 `45.60%` 다. 함께 관측된 36c 시드 `P_bar_W` (`0.4702` vs `0.3928`, `s202` 기준 `16.46%` · 평균 기준 `17.93%`)와 의무 보고 진단인 `I_pinch` (`dt36 15.48%`, `dt24 9.95%`, `grid d2_rel 52.00%`, `R = 0.038`)를 한 줄로 요약하면 본문만으로 진단 전체가 파악된다.
- **고칠 문장 제안** (`README.md` L40 교체):
  > `- 진단 (관문 아님): 36c 두 시드 P_dwell = s202 0.4663 · s101 0.2931 (s202 대비 37.13 % · 평균 대비 45.60 %), P_bar_W = 0.4702 · 0.3928 (s202 대비 16.46 %), I_pinch = 0.5322 · 0.5464 (격자 d2 52.00 % · R 0.038). 창 폭 민감도(P_bar_W_half / P_bar_W / P_bar_W_double)는 recheck_20261214.json 에 전수 기록됨.`

---

## 2. 독립 재계산 대조표 (`return_406840/` 원자료 기준 · `[직접 재현]`)

핀 평가기(`scripts/coating_mpm_stage3b_r2.py`) 호출과 별도로, 원 `arm_receipt.json` 7개에서 순수 파이썬으로 모든 관문 지표를 독립 재계산해 `recheck_20261214.json` 및 `stage3b0_r2_summary.json` 과 비교했다.

| 칸 (지표) | 리포 값 (`recheck` / `summary`) | agy 독립 계산 값 | 차이 | 허용폭 | 판정 |
|---|---|---|---|---|---|
| `return_406840/SHA256SUMS.txt` | 9/9 OK (`README §1`) | 9/9 OK (`bad=[]`) | 0건 | 정확 일치 | 일치 `[직접 재현]` |
| `s3b0_r2_run.sh` 21개 코드 핀 | 21/21 OK (`README §1`) | 21/21 OK (`bad=[]`) | 0건 | 정확 일치 | 일치 `[직접 재현]` |
| `summary` 출처 해시 (25항목) | 25개 기록 | 25/25 리포와 일치 | 0건 | 정확 일치 | 일치 `[직접 재현]` |
| 최종 판정 (`verdict`) | `3B0_R2_HOLD` / `3B0_R2_HOLD` | `3B0_R2_HOLD` | 없음 | 정확 일치 | 일치 `[직접 재현]` |
| 관문 (`L` / `NEG` / `C`) | `False` / `True` / `False` | `False` / `True` / `False` | 없음 | 정확 일치 | 일치 `[직접 재현]` |
| 7팔 상태 (`arm_statuses`) | 7/7 `COMPLETE` | 7/7 `COMPLETE` | 없음 | 정확 일치 | 일치 `[직접 재현]` |
| `summary_consistency` | `pass=False` (`recomputed_G3B0_R2_L_not_true`) | 동일 (`details` 불일치 0건) | 없음 | 정확 일치 | 일치 `[직접 재현]` |
| `3B-1 r2` 선행 차단 (`G3B0-R2-PREREQ`) | 자동 차단 (`README §2`) | `verdict=3B1_R2_HOLD`, `PREREQ=False` | 없음 | 정확 일치 | 일치 `[직접 재현]` |
| `L`: `C24_DT24_S202` `sum_pos_subproj` | `6.83913273381256e-22` | `6.83913273381256e-22` (100% `blade`) | `0.00e+00` | `== 0.0` (등록) | FAIL 일치 `[직접 재현]` |
| `L`: `C36_DT36H_S202` `sum_pos_subproj` | `1.6905358295497317e-22` | `1.6905358295497317e-22` (100% `blade`) | `0.00e+00` | `== 0.0` (등록) | FAIL 일치 `[직접 재현]` |
| `L`: `C36_DT36_S101` `sum_pos_subproj` | `1.5115120276097114e-23` | `1.5115120276097114e-23` (100% `blade`) | `0.00e+00` | `== 0.0` (등록) | FAIL 일치 `[직접 재현]` |
| `L`: 나머지 4팔 `sum_pos_subproj` | 4/4 `0.0` | 4/4 `0.0` | `0.00e+00` | `== 0.0` | PASS 일치 `[직접 재현]` |
| `L`: 7팔 최대 등록 잔차 | `1.921118e-13` (`C36_DT36_S202`) | `1.921118e-13` (실패 3팔 최대 `1.610e-13`) | `0.00e+00` | `≤ 1e-12` | PASS 일치 `[직접 재현]` |
| `NEG`: `36c` 2팔 (`s202`, `s101`) | `att=0, sep=7, ex=0, θ=0.0` | `att=0, sep=7, ex=0, θ=0.0, hf_jbn=0` | `0.00e+00` | `att=0, θ=0` | PASS 일치 `[직접 재현]` |
| `C`: `dt36_pair` `P_bar_W` | `4.056299 %` (`pass=True`) | `4.056299 %` (`pass=True`) | `0.00e+00` | `≤ 5.0 %` | PASS 일치 `[직접 재현]` |
| `C`: `dt36_pair` `P_dwell` | `5.204660 %` (`pass=False`) | `5.204660 %` (`pass=False`) | `0.00e+00` | `≤ 5.0 %` | FAIL 일치 `[직접 재현]` |
| `C`: `dt24_pair` `P_bar_W` | `3.051043 %` (`pass=True`) | `3.051043 %` (`pass=True`) | `0.00e+00` | `≤ 5.0 %` | PASS 일치 `[직접 재현]` |
| `C`: `dt24_pair` `P_dwell` | `3.588994 %` (`pass=True`) | `3.588994 %` (`pass=True`) | `0.00e+00` | `≤ 5.0 %` | PASS 일치 `[직접 재현]` |
| `C`: 격자 `18→24→36c` `P_bar_W` | `d2_rel 10.3930%`, `R=0.416271` (`False`) | `d2_rel 10.3930%`, `R=0.416271` (`False`) | `0.00e+00` | `GC-1` | FAIL 일치 `[직접 재현]` |
| `C`: 격자 `18→24→36c` `P_dwell` | `d2_rel 4.7602%`, `R=0.277303` (`False`) | `d2_rel 4.7602%`, `R=0.277303` (`False`) | `0.00e+00` | `GC-1` | FAIL 일치 `[직접 재현]` |
| 진단: 격자 `18→24→36c` `I_pinch` | `d2_rel 51.9982%`, `R=0.037961` (`False`) | `d2_rel 51.9982%`, `R=0.037961` (`False`) | `0.00e+00` | 비관문 진단 | 일치 `[직접 재현]` |

---

## 3. 질문 R1–R7 항목별 판정 및 답변

### R1. `return_406840/` 재계산 일치 및 요약 대조
- **판정**: **완전 일치 (P1 없음 · P2-04 1건 [README 설명 보완])**.
- **근거 `[직접 재현]`**:
  - 핀 평가기 `evaluate_stage3b0_r2_suite` (`scripts/coating_mpm_stage3b_r2.py`, sha256 ab689901ba368029b46a0361c4f23953e4b2e87e43859efc3e6432331de84c33) 를 `return_406840/` 7팔 영수증에 읽기 전용으로 직접 실행한 결과, `verdict = 3B0_R2_HOLD`, `gates = {G3B0-R2-L: False, G3B0-R2-NEG: True, G3B0-R2-C: False}`, 7팔 `arm_statuses = COMPLETE`, 그리고 `details` 딕셔너리 전체가 `recheck_20261214.json` 및 `return_406840/stage3b0_r2_summary.json` 과 **0.00e+00 오차로 완전 일치**했다(`details_ev_eq_recheck = True`, `details_ev_eq_summary = True`).
  - `verify_stage3b0_r2_summary_consistency` 가 `{"pass": false, "errors": ["recomputed_G3B0_R2_L_not_true"]}` 를 반환하는 것은 요약과 재계산의 수치 불일치 때문이 아니라, `coating_mpm_stage3b_r2.py:1718–1719` 가 `G3B0-R2-L != True` 인 결과를 `verified_complete` 묶음으로 반출하지 못하게 강제 차단하기 때문이다(P2-04 참조).
  - 추가로 `evaluate_stage3b1_r2_suite` 경로의 `G3B0-R2-PREREQ` 를 확인해 `3B-1 r2` 진입이 `verdict=3B1_R2_HOLD, G3B0-R2-PREREQ=False` 로 자동 차단됨을 직접 확인했다.

### R2. L 의 세 값(`1.51e-23`–`6.84e-22`)의 반올림 크기 검증, 실제 에너지 주입 배제 가능성, 및 추가 점검 대상
- **판정**: **코드 대수 수준에서는 실제 에너지 주입 배제 가능 + IEEE-754 전역 운동에너지 상쇄 반올림 크기와 정합하나, 현 영수증 스칼라만으로는 스텝·단계별 확정이 불가 (P1 없음 · P2-01)**.
- **1) 원자료 귀속 `[원자료 대조]`**:
  - 7팔 모두 `sum_pos_se_se = sum_pos_st1 = sum_pos_st2 = 0.0` 이다.
  - 실패한 3팔의 양수 합은 **100.0% 단독으로 `sum_pos_blade`** 에서 발생했다:
    - `S3B0R2_C24_MU50_DT24_S202`: `sum_pos_blade = 6.839133e-22` (이동 날 접촉 스텝 `17,272` 회, `ke_rel = 5.6406e-06`, `1 ULP(ke_rel) = 8.470e-22`, 비율 **`0.8074 ULP`**)
    - `S3B0R2_C36_MU50_DT36H_S202`: `sum_pos_blade = 1.690536e-22` (이동 날 접촉 스텝 `45,120` 회, `ke_rel = 5.0914e-06`, `1 ULP(ke_rel) = 8.470e-22`, 비율 **`0.1996 ULP`**)
    - `S3B0R2_C36_MU50_DT36_S101`: `sum_pos_blade = 1.511512e-23` (이동 날 접촉 스텝 `18,672` 회, `ke_rel = 4.2569e-06`, `1 ULP(ke_rel) = 8.470e-22`, 비율 **`0.0178 ULP`**)
- **2) 정확한 실수 산술에서의 비주입(소산) 증명 `[원자료 대조 · 추론]`**:
  - 잠금 커널 `project_top_blade_unilateral` (`scripts/coating_mpm_impact_pilot.py:181–212`) 과 `blade_work_step` (`scripts/coating_mpm_stage3a.py:579–581`) 에서 충돌 마디 $k$ ($m_k > 0$, $\text{allow}_k = \max(y_b - y_k, 0)/dt \ge 0$, $v_{\text{close},k} = (v_{y,k} - v_{y,b}) - \text{allow}_k > 0$) 마다 $v_{y,k}' = v_{y,b} + \text{allow}_k$, $j_{n,k} = m_k v_{\text{close},k} > 0$, 그리고 접선 쿨롱 마찰 충격량 $j_{t,k} = -\alpha_k m_k (v_{x,k} - v_{x,b})$ ($\alpha_k \in [0, 1]$) 이 적용된다.
  - 각 충돌 마디의 운동에너지 변화에서 날 일 $W_{b,k} = j_{t,k} v_{x,b} - j_{n,k} v_{y,b}$ 를 빼면 정확한 실수 산술에서:
    $$w_{\text{blade}}^{\text{exact}} = \sum_{k \in \text{hit}} \left[ -m_k v_{\text{close},k}\left(\text{allow}_k + \frac{1}{2}v_{\text{close},k}\right) - \alpha_k\left(1 - \frac{\alpha_k}{2}\right) m_k (v_{x,k} - v_{x,b})^2 \right] \le -\frac{1}{2}\sum_{k \in \text{hit}} m_k v_{\text{close},k}^2 < 0$$
  - 따라서 **이 연산자 자체는 정확한 산술에서 어떤 입력에 대해서도 양의 에너지를 주입할 수 없다.**
- **3) 왜 `sum_pos_blade` 에서만 IEEE-754 양수가 나오며 크기가 `1e-23`–`6.8e-22` 인가 `[직접 재현]`**:
  - 정지 벽 투영(`st1`, `st2`, 및 $v_{y,b} = v_{x,b} = 0$ 인 `DWELL`)에서는 외부 일 항 $W_{b,\text{step}} = 0$ 이고 모든 충돌 마디의 $|v_k'|^2 \le |v_k|^2$ 가 항별로 단조 감소하므로, IEEE-754 비음수 덧셈의 단조성에 의해 $K_{\text{after}} \le K_{\text{before}}$ 가 부동소수에서도 보존된다(`st1 = st2 = 0.0` 7/7 팔, `DWELL` 0/10 반례). *(참고: `se_se` 투영은 쌍별 운동량 교환이라 항별 단조성 보장은 없으나 이번 7팔에서는 모두 `0.0` 이었다.)*
  - 반면 이동 날 구간(`PINCH`: $v_{y,b} = -V_b$, `RELEASE`: $v_{y,b} = +V_b$)에서는 `w_blade = (k_gb - k_ga) - w_b_step` (`coating_mpm_stage3b.py:1460`) 가 전체 격자 운동에너지 합 $K_{ga} \approx 5\times 10^{-6}$ (`1 ULP = 8.470e-22`) 의 두 전역 합을 뺀 뒤 스칼라 `w_b_step` 을 다시 뺀다. 스침 접촉($v_{\text{close}} \sim 10^{-12}\text{–}10^{-10}$)에서 진정한 소산은 $-O(10^{-30}\text{–}10^{-24})$ 에 불과하지만 `k_gb - k_ga` 는 $\pm 0.5\,\text{ULP}(K_{ga}) \approx \pm 4.24\times 10^{-22}$ 단위로 양자화되므로, **단일 스텝에서 최대 $+4.2\times 10^{-22}$ 수준의 양수 반올림 잔차가 생길 수 있다.**
  - **잠금 커널 직접 호출 반례 `[직접 재현]`**: `k_ga = 5.064e-6` (`1 ULP = 8.470e-22`) 배경 위에 잠금 `pilot.project_top_blade_unilateral` + `cm.grid_ke` + `cm.blade_work_step` 을 `PINCH` ($v_{y,b} = -0.017617$) 로 1스텝 호출한 결과, `vc = 1.0e-12, 1.5e-12, 5.1e-11` 에서 `exact_w_blade = -5.00e-30, -1.12e-29, -1.30e-26 < 0` 인데 IEEE-754 **`fl_w_blade = +1.70e-23, +2.49e-23, +9.23e-24` (`0.011–0.029 ULP(k_ga)`)** 가 4/10 케이스에서 직접 재현되었다(`DWELL` 은 0/10).
  - **README 기준 스케일 오류(P2-01)**: 따라서 비교 기준은 `README L28` 이 쓴 `max_w_b` (`~7e-5`, `1 ULP = 1.36e-20`) 가 아니라 순간 `k_ga` (`~5e-6`, `1 ULP = 8.47e-22`) 이다.
- **4) 코드만으로 배제 못하는 부분과 반드시 추가로 봐야 할 것**:
  - `arm_receipt.json` 은 누적 스칼라 `sum_pos_blade` 하나만 기록하므로, 영수증만으로는 `6.84e-22` 가 `PINCH`/`RELEASE` 의 소수 스침 스텝에서 나왔는지, 아니면 `DWELL`/`HOLD_FREE` 등 예상 외 구간이나 BLAS/리덕션 이상에서 나왔는지 **사후 확정할 수 없다** `[원자료 대조]`.
  - **추가 점검·계측 항목 (r3 사전등록 반영 권장)**:
    1. 스텝 단위 진단 카운터 영수증 추가: `n_pos_blade_steps`, `max_pos_blade_step`, `pos_blade_by_phase` (`PINCH`/`DWELL`/`RELEASE`/`HOLD_FREE`), `max_pos_blade_over_ulp_kga`.
    2. 국소 마디 소산식 병행 계산: $w_{\text{blade,local}} = \sum_{k\in\text{hit}} [-m_k v_{\text{close},k}(\text{allow}_k + \frac{1}{2}v_{\text{close},k}) - \alpha_k(1-\frac{\alpha_k}{2})m_k(v_{x,k}-v_{x,b})^2]$ 를 계산해 (a) 물리 비주입 판정은 상쇄 없는 `w_blade_local <= 0.0` 으로 엄격 검증하고, (b) 전역 장부와의 일치 `|w_blade_global - w_blade_local| <= C * ulp(k_ga)` 및 전체 항등식 잔차 `≤ 1e-12` 를 별도 검증하는 구조.

### R3. 등록 '정확히 0' 의 의도성 및 표지 없는 개정 없이 유일한 판독이 HOLD 인가
- **판정**: **예 — 의도적 강화 선택이었으며, 표지 없는 개정 없이 유일한 판독은 `3B0_R2_HOLD` (P1 없음)**.
- **근거 `[원자료 대조 · 직접 재현]`**:
  - Stage 3A (`scripts/coating_mpm_stage3a.py:1000–1002`) 에는 `tol_proj = (1e-12 * U_REF) if is_arm_b else (1e-9 * max_wb)` (`6.93e-14..9.67e-14`, 이번 관측값의 약 $1.4\times 10^8\text{–}4.6\times 10^9$ 배) 허용폭이 실제로 있었다.
  - Stage 3B v2.3 (`docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md`, `scripts/coating_mpm_stage3b.py:2229–2230`) 에서 이를 의도적으로 `vals["sum_pos_subproj"] != 0.0` 으로 강화했고, 선행 봉인 자료 `coating_stage3a1_20261210` (`11/11` 팔 `== 0.0`) 및 `coating_stage3b0_20261213` (`7/7` 팔 `== 0.0`) 에서 실제로 전부 `0.0` 이 나와 v3.2 등록서(`coating_stage3b0_r2_prereg_draft_20261213.md:133–134`) 도 `엄격 sum_pos_subproj == 0.0 · 문턱 0 완화` 를 명시 계승했다 `[직접 재현]`.
  - 따라서 등록 문면과 핀 평가기 기준에서 표지 없는 개정 없이 도출 가능한 판독은 **`3B0_R2_HOLD` 하나뿐**이다.
  - 더 중요하게, 설령 사후 개정 표지를 붙여 `G3B0-R2-L` 을 통과로 바꾸더라도 **`G3B0-R2-C` 가 독립적으로 3건 실패**하므로 최종 판정은 여전히 `3B0_R2_HOLD` 다(이중 잠금).

### R4. `G3B0-R2-C` 등록 정의 준수 여부 및 36c 시드 산포(약 37%) 하에서의 진단적 한계
- **판정**: **등록 `GC-1` · `dt` 쌍 정의대로 정확히 판독됨(P1 없음 · P2-03, P3-03); 진단 관점에서 7원판 무구속 좌굴 구조는 단일 시드 C 관문이 수치 수렴과 이산 좌굴·시드 산포를 깔끔히 가르기 어렵다**.
- **1) 등록 정의 대조 `[직접 재현]`**:
  - `dt36_pair` (`P_dwell`: `base=0.466285`, `fine=0.491886`, `|fine-base|/|fine| = 5.2047% > 5.0%` → **FAIL**; `P_bar_W`: `4.0563% ≤ 5.0%` → PASS).
  - `dt24_pair` (`P_bar_W 3.0510%`, `P_dwell 3.5890%` → 모두 PASS).
  - `grid_18_24_36` (`GC-1`, `coating_mpm_stage3a.py:1241–1286`):
    - `P_bar_W`: `x = [0.5394, 0.5191, 0.4702]`, `d1 = -0.0203`, `d2 = -0.0489` (`|d2|` 가 `|d1|` 의 2.40배로 확대), `d2_rel = 10.3930% > 5%` (`ga_ok=False`), `sat_ok=False`, `R = 0.4163 < 0.843` (`ord_ok=False`) → **FAIL**.
    - `P_dwell`: `x = [0.4946, 0.4885, 0.4663]`, `d1 = -0.0062`, `d2 = -0.0222` (`|d2|` 가 `|d1|` 의 3.61배로 확대), `d2_rel = 4.7602% ≤ 5%` (`ga_ok=True`) 이나 `sat_ok=False` (`4.76% > 2%`) 및 `ord_ok=False` (`R = 0.2773 < 0.843`) → **FAIL**.
    - 비관문 진단 `I_pinch`: `x = [0.7985, 0.8090, 0.5322]`, `d2_rel = 51.9982%`, `R = 0.0380` → `GC-1` FAIL 기록 정상.
- **2) 시드 산포 vs 수치 수렴 분별력 (`[진단 관찰 · 원자료 대조 · 추론]`, 등록 판정 변경 아님)**:
  - 36c 두 시드 차는 `P_dwell` 에서 `s202=0.4663` vs `s101=0.2931` (`s202` 기준 **37.13%**, 평균 기준 **45.60%**), `P_bar_W` 에서 `0.4702` vs `0.3928` (`s202` 기준 **16.46%**) 로 `dt`/격자 차(`3–10%`)를 크게 상회한다.
  - 물론 `C` 사다리 자체는 동일 고정 시드(`s202`)에서 돌므로 서로 다른 시드 사이의 초기 배치 산포가 `s202` 사다리 내부에 직접 섞이는 것은 아니다. **그러나 `s202` 단일 시드 내부에서도 7원판 3층 무구속 클러스터(`KE_cluster = 41.59%–54.00%`)의 좌굴·이탈 궤적이 격자와 시간 간격에 민감해 `pinched_disk_ids_dwell_end` 자체가 이산 전환을 일으킨다**:
    - `C18_DT36_S202`: `[1, 3, 6]` (`n=3`, `KE_pinched = 5.70%`)
    - `C24_DT24_S202`: `[3, 5, 6]` (`n=3`, `KE_pinched = 15.39%`)
    - `C24_DT36 / C24_DT24H / C36_DT36 / C36_DT36H (S202)`: `[3, 6]` (`n=2`, `KE_pinched = 0.01%–0.32%`)
    - `C36_DT36_S101`: `[3, 5, 6]` (`n=3`, `KE_pinched = 6.93%`)
  - 게다가 `s202` 의 `P_dwell` 값 분포를 보면 `C18_DT36 (0.4946)`, `C24_DT36 (0.4885)`, `C24_DT24H (0.4955)`, **`C36_DT36H (0.4919)`** 네 팔은 `0.488–0.496` 의 좁은 띠(0.7% 이내)에 모이고 **오직 `C36_DT36 (0.4663)` 만 `dt36` 시간 오차로 `−0.0256` (`5.20%`) 내려앉았다** (`|dt36_shift| = 0.0256 > |grid_d2| = 0.0222`). 즉, **36c 의 시간 적분 오차와 18c→24c 의 `pinched_disk_ids` 이산 전환이 `18→24→36c` 격자 사다리에 동시 혼입**돼 있어, 현 7원판 무구속·단일 시드·`dt_CFL(36)` 기준 설계에서는 `C` 관문이 매끄러운 $O(h^p)/O(\Delta t^q)$ 수치 수렴과 이산 좌굴 궤적 민감도를 깨끗이 가르기 어렵다 `[직접 재현 · 추론]`.

### R5. 회복 경로 · 핀 · 위생 · 표지 · 운영 사고 감사 및 원장 등재 결함
- **판정**: **회복 절차·핀 21/21·해시 9/9·필수 표지 54/54·개인정보 위생 모두 정상; 단, 원장에 올려야 할 운영/문서 결함 2건(`P2-02`, `P2-04`) + 경미 표기 1건(`P3-01`) 식별**.
- **확인 내역 `[직접 재현]`**:
  1. **회복 경로**: `bundle` 이 `BAD:recomputed_G3B0_R2_L_not_true` 로 정당 거부 → 등록 회복 경로 `bundle-partial` (`class=partial_or_unverified`, `verdict=3B0_R2_HOLD`, `arms=7/7`) 로 무손실 회수됨.
  2. **핀 및 해시**: `return_406840/SHA256SUMS.txt` 9/9 OK, `s3b0_r2_run.sh` 21개 핀 21/21 OK, `stage3b0_r2_summary.json` 25개 출처 해시 25/25 OK. *(리포 외 `.tgz` 파일 자체의 sha256 `2a8ef4ca…` 는 리포 밖에 있어 `[요청자 보고]` 로 구분 표기 권고 — P3-01.)*
  3. **위생 및 필수 표지**: 9개 JSON × 6개 필수 표지(`DEVELOPMENT_DATA_ONLY`, `physics_result: false`, `stage3_go: false`, `three_dimensional_go: false`, `posthoc_amendment: true`, `amendment_id: G3B0-R2-C1`) `54/54` 무결. 폴더 내 12개 파일 `CR=0`, `BOM=0`, 개인 경로·호스트·IP·계정 유출 `0건` (단, `README.md` L11 백틱 64-hex 1건 — P3-01).
  4. **원장 등재 대상 결함**:
     - **`P2-02` (운영 사고 근본 원인)**: `s3b0_r2_run.sh:17` 의 비-네임스페이스 `RUN_DIR` 상속은 `status`/`bundle` 에서는 쓰기 0건이었으나 `dry-bench` (`L350`) 등 쓰기 명령에서는 타 트랙 폴더 오염 위험이 있으며 `do_status` (`L492`) 에 활성 폴더 식별이 없다. **결함 원장에 반드시 등재**해 다음 실행기 판에서 단계 전용 변수(`S3B0_R2_RUN_DIR`)와 마커 검사를 넣어야 한다.
     - **`P2-04` (`README §3 L45` `SELF-232`)**: 공식 봉인 이전인 회수·재확인 상태를 `3B-0 r2 봉인` 완료로 단정한 문구를 수정해야 한다.

### R6. 결과를 본 뒤 완화하지 않는 다음 길의 선택지와 위험 (결정 아님 · 1저자 설계 참고용)

> 아래 5개 선택지는 문턱 사후 완화를 배제한 상태에서 1저자·실무가 다음 설계(r3)를 검토할 때 비교할 수 있는 선택지와 위험 목록이며, **반박 창의 결정이 아니다.**

| 선택지 | 핵심 내용 (전부 결과 전 r3 사전등록 조건) | 기대 효과 | 주요 위험 · 한계 |
|---|---|---|---|
| **A. `HOLD` 유지 + r3 `L` 계측·검증 구조 개선** | 현 `3B0_R2_HOLD` 를 그대로 봉인 유지. r3 사전등록에서 (1) 국소 마디 소산 $w_{\text{blade,local}} \le 0$ 엄격 검사, (2) 전역·국소 일치 `\|w_blade_global - w_blade_local\| ≤ C·ulp(k_ga)` + 단계별 양수 카운터, (3) 전역 항등식 잔차 `≤ 1e-12` 를 결과 전 근거와 함께 등록. | 물리적 에너지 비주입(`≤ 0`)을 **완화 없이** 오히려 더 정확히 검증하면서 $O(10^{-6})$ 전역 합 상쇄 거짓 실패를 원천 제거. | `G3B0-R2-C` 실패(시간·격자 비수렴)는 해결하지 못하므로 단독으로 `PASS` 를 주지 못함. 코어 또는 래퍼 변경 시 신규 회귀·코드 핀 재봉인 필요. |
| **B. `dt` 기준 상향 (`dt_CFL(36)/2` 기준화)** | `C36_DT36` 의 `P_dwell` 만 `−5.20%` 떨어진 진단(`[S6]`)을 반영해, r3 의 기준 시간 간격을 `dt_CFL(36)/2` 로 낮추고 `dt` 확인 쌍을 `dt/2 vs dt/4` (또는 `dt` 감축 계수 축소)로 재등록. | `36c` 시간 오차가 `dt36` 쌍과 `18→24→36c` 격자 사다리를 동시에 오염시키던 요인 제거 가능성 높음 `[추론]`. | 36c 기준 런 비용이 ~2배(`~12 h`), `dt/4` 확인 팔은 ~4배(`~23 h`)로 증가. 또한 `18c→24c` 의 `pinched_disk_ids` 이산 전환(`[1,3,6]→[3,6]`) 자체는 남을 수 있음. |
| **C. 7원판 무구속 좌굴/시드 산포에 대응한 기하 또는 앙상블 재설계** | (C-1) 다중 시드(`n ≥ 3–5`) 앙상블 평균/분포 기반 수렴 기준을 결과 전 등록, 또는 (C-2) 3층 무구속 좌굴에 의한 `pinched_disk_ids` 전환을 줄이는 물리적 구속/초기 배치 재설계. | 37% 시드 산포와 이산 좌굴 전환이 단일 시드 격자 사다리를 교란하는 근본 문제에 직접 대응. | (C-1) 계산 비용이 시드 수에 비례해 증가하고, 앙상블 평균이 개별 궤적 불일치를 가릴 위험. (C-2) 기존 v2.3/v3.2 와 문제 설정이 달라져 이전 단계와 직접 비교 연속성 저하. |
| **D. 격자 해상도 상향 (`24→36→48c` 또는 `54c`)** | `18c` 의 거친 접촉 해상도(`[1,3,6]` 3원판 집힘)를 버리고 더 조밀한 격자 사다리에서 `GC-1` 재시험. | `18c` 특유의 이산 접촉 전환 회피 가능성. | 48c/54c CPU 비용 급증(시간 스텝·입자 수 동시 증가). 36c→48c 구간에서도 무구속 좌굴 전환이 재발하면 비용만 쓰고 다시 `R < 1` HOLD 위험. |
| **E. (비권장 · 대조용) 현 `3B0-R2` 결과에 사후 개정 표지로 `L` 만 재판정** | 기존 `return_406840/` 에 `posthoc_amendment: true` 를 붙여 `L` 만 `ulp(k_ga)` 허용으로 재분류. | `L` 실패가 물리 에너지 주입이 아님을 기록으로 남길 수 있음. | **`G3B0-R2-C` 실패 3건이 독립적으로 살아 있어 판정은 여전히 `3B0_R2_HOLD`** 임. `C` 까지 사후 완화하는 것은 명백한 결과 기반 문턱 완화로 금지 대상. |

- **종합 조합 관점 `[추론]`**: `A` (국소 소산 + 단계별 카운터) 와 `B` (`dt` 기준 강화) 는 **문턱 완화 없이** 이번 406840 원자료가 드러낸 두 기술적 병목(`L` 의 `ulp(k_ga)` 상쇄, `C` 의 `C36_DT36` 시간 오차 `−5.20%`)을 직접 겨냥하며, `C`/`D` 여부는 `B` 하에서 `24c/36c` `pinched_disk_ids` 안정성과 계산 예산을 1저자가 함께 저울질할 설계 결정이다.

### R7. README 의 숫자 · 단위 · 표현 오류 및 과장 점검
- **검증 완료 항목 (정확함 `[직접 재현]`)**:
  - `README §1`: 잡 `406840`, 7/7 `COMPLETE`, `bundle` 거부 사유 `BAD:recomputed_G3B0_R2_L_not_true`, `bundle-partial` 상태 및 `SHA256SUMS.txt` 9/9 일치, 21/21 코드 핀 일치. *(참고: 클러스터 `sacct` 경과 `07:30:37` · 종료 시각 `12-14 05:31 KST` 는 리포 파일에 없는 화면 정보이므로 `[요청자 보고]` 로 구분됨.)*
  - `README §2`: `3B0_R2_HOLD`, 관문 3종 진릿값, 3개 실패 팔의 `sum_pos_subproj` 반올림 표기(`1.69e-22`, `1.51e-23`, `6.84e-22`) 및 실패 3팔 잔차(`1.61e-13`, `1.46e-13`, `9.36e-14`), `dt36`/`dt24`/격자 `d1`·`d2`·상대차·`R` 유효숫자 표기 모두 원자료와 일치.
- **수정 필요 항목 (모두 §1에 P2/P3 및 `고칠 문장 제안` 으로 구체화)**:
  1. `P2-01` (L28): `100% sum_pos_blade` 누락 · `max_w_b` (`1.5e-20`) 기준 오류(`→ ulp(k_ga) = 8.47e-22`) · `'반올림 크기로 보인다 [추정]'` 에 영수증 스칼라 한계 명시 필요.
  2. `P2-02` (L13): 운영 사고가 단순 1회 실수가 아니라 실행기 `RUN_DIR` 상속(`dry-bench` 쓰기 위험) 구조 문제임을 원장 연계 표기.
  3. `P2-03` (L32, L39): 표 머리말 `등록 (≤ 0.05)` 부정확 및 `**실패** (포화 · 차수 증명 없음)` 의 `sat_ok=False` 오독 소지.
  4. `P2-04` (L18, L45): `summary_consistency.pass=false` 사유 누락 및 `SELF-232` 의 "이 회수로 그 조건이 섰다" 조기 단정.
  5. `P3-01` (L11): 64자 sha256 백틱 제거 및 리포 외 `.tgz` 해시 `[요청자 보고]` 구분.
  6. `P3-02` (L27): 전체 7팔 최대 잔차(`1.92e-13`), `max_Pi=0.0`, `n_hold_free_jbn_pos=0` 보완.
  7. `P3-03` (L40): 36c 시드 산포 분모 기준(`37.13%` vs `45.60%`), `P_bar_W` 시드 차(`16.46%`), `I_pinch` 진단 수치 보완.

---

## 4. 닫힌 항목 · 닫지 않은 것

| 구분 | 항목 |
|---|---|
| **닫힌 항목 (이번 반박)** | ① `return_406840/` 9/9 해시·21/21 코드 핀·25/25 출처 해시·54/54 필수 표지·개인정보 위생 검증 `[직접 재현]`. ② 핀 평가기 + 순수 파이썬 독립 재계산으로 `3B0_R2_HOLD` (`L=False`, `NEG=True`, `C=False`, 7/7 `COMPLETE`, `3B-1 r2` 자동 차단) 0.00e+00 오차 검증 `[직접 재현]`. ③ `sum_pos_subproj` 3건이 100% `sum_pos_blade` 이며 `project_top_blade_unilateral` 의 정확한 실수 비주입 증명 + `ulp(k_ga)=8.470e-22` 잠금 커널 1스텝 반올림 반례 확인 + 영수증 스칼라 한계 규명 `[직접 재현]`. ④ `== 0.0` 의 의도성(3A `tol_proj` 대조) 및 표지 없는 개정 없이 `HOLD` 유일성 확인 `[원자료 대조]`. ⑤ `G3B0-R2-C` 등록 정의 일치 확인 + `36c` 시드 산포(37.13%) · `pinched_disk_ids` 이산 전환 · `C36_DT36` 시간 오차 진단 `[직접 재현]`. ⑥ `s3b0_r2_run.sh` `RUN_DIR` 상속 위험(`P2-02`) 및 README 정밀화 6건(`P2-01,03,04`, `P3-01,02,03`) 식별 및 교체 문장 제시. |
| **닫지 않은 것 (범위 밖 · 1저자 결정)** | ① 다음 설계(r3) 선택지(A–D) 결정 및 사전등록 작성. ② `G3B0-R2-L` 의 r3 새 측정식/허용 규칙 등록 여부(결과 전 근거 필요; 기존 3B-0 r2 사후 완화 아님). ③ `3B-1 r2` 진입 승인(등록상 자동 차단 유지). ④ Codex 반박 창 결과와의 교차 대조 및 1저자 공식 `3B-0 r2 HOLD` 봉인 확정(그 뒤 `SELF-232` 진행). ⑤ 클러스터 `sacct` 경과시간·종료시각 및 리포 외 `.tgz` 아카이브 자체 해시 검증(리포 밖 원천 `[요청자 보고]`). |

---

## 5. 값 열람 범위 기록 및 실행 명령

- **열람한 자료 (요청 범위 내 읽기 전용)**:
  - `docs/reviews/rebuttal_coating3b0r2_hold_request_20261214.md`
  - `docs/data/coating_stage3b0_r2_20261214/` (`README.md`, `recheck_20261214.json`, `return_406840/` 9개 파일 및 `SHA256SUMS.txt`)
  - `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (v3.2), `docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh`
  - `scripts/coating_mpm_stage3b_r2.py`, `scripts/coating_mpm_stage3b.py`, `scripts/coating_mpm_stage3a.py`, `scripts/coating_mpm_impact_pilot.py`
  - 선행 봉인 자료 `docs/data/coating_stage3a1_20261210/` (11팔 `sum_pos_subproj` 필드만) · `docs/data/coating_stage3b0_20261213/` (7팔 `sum_pos_subproj` 필드만)
- **열람하지 않은 제한 자료 (0건 열람)**:
  - Codex 또는 다른 리뷰어의 판정문: **미열람**
  - `Rint σ` (`verdict_results.json`): **미열람**
  - `W_ad` 23런 재확정 ③ 판정 지표: **미열람**
  - 트랙 B 12-07 54런 팔별 결과값: **미열람**
  - 외부 서버 접속 · 잡 발사/취소 · 신규 MPM 시뮬레이션 실행: **0건**
- **재현 스크립트 및 증거**:
  - `docs/reviews/agy_coating3b0r2_hold_evidence_20261214/verify_coat3b0r2_hold.py`
  - `docs/reviews/agy_coating3b0r2_hold_evidence_20261214/verify_coat3b0r2_hold_output.txt` (2회 연속 실행 바이트 동일성 `RUN1 == RUN2`, 9,075 B 확인 `[직접 재현]`)
- **돌린 명령 (리포 루트 기준)**:
  ```bash
  git checkout -b agy/review-coat3b0r2-1214 c97008b49036458196b5bf092e01f4923f4402cb
  python docs/reviews/agy_coating3b0r2_hold_evidence_20261214/verify_coat3b0r2_hold.py
  # 2회 연속 실행해 stdout 바이트 동일성(RUN1 == RUN2) 확인 후 verify_coat3b0r2_hold_output.txt 저장
  ```
