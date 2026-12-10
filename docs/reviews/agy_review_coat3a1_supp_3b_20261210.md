[AGY 독립 리뷰] COAT3A1-SUPP-3B-1210 — 부분 A GO (P1=0·P2=2·P3=1) / 부분 B HOLD (P1=4·P2=2·P3=1)
요청: docs/reviews/agy_coat3a1_supp_3b_request_20261210.md
독립성 한정: 실무 = agy 실무 창 (AGY_HANDOFF-1209_practice_11.zip) · 반박 = agy 반박 창 (같은 앱 · 다른 창 · Antigravity 표지 · Codex verified 아님)

---

## 0. 분리 결론 및 범위

| 구분 | 대상 | 판정 | P1 / P2 / P3 | 범위 및 처분 |
|---|---|---|---|---|
| **부분 A** | Stage 3A-1 `36c` 보강 3팔 러너 · 시험 · `hit2` 실행 블록 (`scripts/coating_stage3a1_supp_runner.py`, `scripts/test_coating_stage3a1_supp.py`, `scripts/make_coating_stage3a1_supp_hit2_block.py`, `docs/reviews/coating_stage3a1_supp_hit2_20261210/*`) | **`GO`** | `0 / 2 / 1` | 1저자 발사 GO 및 DFT 사전 알림 뒤 `hit2` 3팔(`W5e4`, `W7e4`, `C36_W3e3_DT2`, ~55 min) 발사 승인. 잠긴 솔버 무변경 · 50/50 시험 통과 · `P3-02/P3-03` 폐쇄 확인. 평가기 `NaN`/`None` 가드(`A-P2-01..02`)는 로컬 `--evaluate-only` 전/후 보강 권고(발사 비차단) |
| **부분 B** | Stage 3B / 3A-2 사전등록 초안 (`docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md`, 결과 0 건) | **`HOLD`** | `4 / 2 / 1` | 비준 및 `T_3B1..T_3B6` 구현 착수 **차단**. AM 중심 `(0.50, 0.220)` vs `x_shift_phys = -0.15` 좌표 충돌(`B-P1-01`), 날 경로·`y_b,end`·창 `W` 전면 미잠금(`B-P1-02`), `θ_react_total(ε)` 수식 및 `G3B1-MONO` 허용폭 미정의(`B-P1-03`), 7원판 부분 `DOMAIN_EXIT` 처리·장부 미정의(`B-P1-04`), `Q5` 걸음 수 `2.04×` 과소 반영(`B-P2-01`)을 v2 초안에서 해소한 뒤 좁은 재확인 필요 |

- **리뷰 핀**: 바탕 `claude/sdcp-dem-manuscript-si-pqwtv8` `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` 위에 `AGY_HANDOFF-1209_practice_11.zip` (`3,500,790 B`, sha256 29a9f3781effe1ab0ddbd4bdb6bb9a02c832ac3d3c8fbf989ab05fb43084b09a, 69 패치 `PATCH_IDS.txt` 69/69 · `files/` 426/426 바이트 일치) 을 `git am --3way` 로 적층한 끝 커밋 `dcd759e2b8cb4e7a717627b62f42d562cfe53e47` (`agy/review-coat3a1_supp_3b-1210`).
- **불변 표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · Stage 3A-0 r3 `3A0_HOLD (NOT_MET)` 영구 보존 · `C3-11` 실물 `W_ad` 환산 `[미확인]` · 신규 본 시뮬레이션 0 건 · 서버(`kgy`/`gabia`/`ibb`/`hit2`) 접속 0 건.
- **근거 표지**: `[직접 재현]` = 본 반박 창이 독립 스크립트·단위 시험·반례로 직접 실행 검증 / `[원자료 대조]` = 코드·초안·JSON·git diff 직접 대조 / `[요청자 보고]` = 요청서·초안 서술 / `[추론]` = 지배식·수치 해석 / `[미확인]` = 미실측.

---

## 1. 독립 숫자 교차검증표

### 1-1. 부분 A — Stage 3A-1 `36c` 보강 3팔 스펙 · 블록 · 비용 대조 `[직접 재현]`

| 칸 | 실무 값 (`coating_stage3a1_supp_runner.py` / `README.md`) | 네 값 (독립 순수 산술) | 차이 | 허용폭 / 기준 | 판정 |
|---|---|---|---|---|---|
| 잠긴 솔버 `coating_mpm_stage3a.py` sha256 | 4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2 | 4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2 | `0` | 바이트 완전 일치 | **일치** |
| `W5e4` (`n_sub`, `dt_eff`, `T_coh/dt_eff`) | `2`, `1.497578010986e-4`, `39.51` | `2`, `1.497578010986e-4`, `39.507418` (`δ_c/h = 0.0720`) | `0.0e+00` | `T_coh/dt_eff ≥ 20.0` | **일치** |
| `W7e4` (`n_sub`, `dt_eff`, `T_coh/dt_eff`) | `1`, `2.995156021973e-4`, `23.37` | `1`, `2.995156021973e-4`, `23.372904` (`δ_c/h = 0.1008`) | `0.0e+00` | `T_coh/dt_eff ≥ 20.0` | **일치** |
| `C36_W3e3_DT2` (`n_sub`, `dt_eff`, `T_coh/dt_eff`) | `1`, `1.497578010986e-4`, `96.77` | `1`, `1.497578010986e-4`, `96.773015` (`δ_c/h = 0.4320`) | `0.0e+00` | `T_coh/dt_eff ≥ 20.0` | **일치** |
| `hit2` 3팔 병렬 벽시간 (`WORKERS=3`) | `~55 min`, RAM `< 2 GB` | 봉인 실측 `36c 2×(42k) = 3,064.9 s (51.1 min)`, `1×(21k) = 1,595.7 s (26.6 min)` → `max ≈ 51–55 min` | `0` | 정합 | **일치** |
| `hit2_supp_block.txt` `--check` / 위생 / 가짜 번들 | `pins=20`, `P3-02/P3-03` 폐쇄 | `md5=f1b18d52e9346b62dde6238f3c5e0d34`, `CR/BOM/TAB/!/priv = 0`, `check=0`, `start` 4종 거부(`2,2,2,2`), `sha256sum -c` 5/5 OK, `nproc_count + os_cpu_count` | `0` | 100% 통과 | **일치** |

### 1-2. 부분 B — Stage 3B 7원판 기하 · 위상 · 비용 독립 대조 `[직접 재현 · 원자료 대조]`

| 칸 | 초안 값 (`coating_stage3b_and_3a2_prereg_draft_20261210.md`) | 네 값 (독립 코드·산술 재산출) | 차이 / 결과 | 판정 |
|---|---|---|---|---|
| AM 중심 vs `x_shift_phys = -0.15` | L47 `(0.50, 0.220)` + L49 `Stage 2C B-01` `x_shift_phys = -0.15` | `stage2c.py` L449 `am_center = (0.35, 0.22)`. L47+L49 문자 조합 시 `min_am_gap` **`0.002850 → 0.039462` (`13.85×`)**; `(0.35, 0.22)` 채택 시 `x_span = [0.2402, 0.4272]` 좌우 비대칭 | 좌표 모순 | **불일치 (`B-P1-01`)** |
| 날 `y_b,end` 및 `φ_b = 0` 위상 | L53 "`100 \| grid` 정렬" 만 서술, 수치 0 개 잠금 | `Stage 2C pf=0.40` `y_pinch_end`: `s202 = 0.502080` (위상 `{300: 0.624, 400: 0.832, 600: 0.248}`), `s101 = 0.501069` (`{0.321, 0.428, 0.641}`) — 비정렬. `y_b,end`, `T_dwell`, `T_hold_free`, `W` 수치 0 개 | 미잠금 | **불일치 (`B-P1-02`)** |
| `θ_react_total(ε)` · `G3B1-MONO` 허용폭 | §3-2 3회 사용 (`≤ 3.0°` · 비감소) | 수식 정의 **0 회**, `G3B1-MONO` 각도 허용폭 **0 회** | 미정의 | **불일치 (`B-P1-03`)** |
| 7원판 부분 `DOMAIN_EXIT` 처리 | §1 L40 원판별 3범주 집계만 서술 | `stage2c.py` L1937 은 입자 1개 이탈 시 **전체 시뮬레이션 즉시 중단** (`Stage 2C F` `16/18` 조기 중단). 부분 이탈 시 중단 vs 개별 격리 + `E_exit` 장부 규약 없음 | 미정의 | **불일치 (`B-P1-04`)** |
| `18c / 24c / 36c` `t = 0` AM `1.5h` 헤일로 내 입자 수 | 미고지 (`3B-0` 에 `18/24/36c` 포함) | `s202`: **`18c = 14개 (0.994h)`, `24c = 6개 (1.249h)`, `36c = 0개 (1.794h)`**; `s101`: **`18c = 22개`, `24c = 8개`, `36c = 0개`** | `18/24c` 초기 접촉 | **주의 (`B-P2-02`)** |
| 7원판 `36c` 걸음 수 및 단팔 벽시간 (`ibb`) | §5 L108 `36c`: `3.5–4.5 h`, `DT2 (42,000 걸음)`: `7–9 h`, `W*=1e-4 n_sub=3`: `10–13 h` (`21,000` 걸음 가정) | `s202 h_clust0 = 0.17263` (`2.74×` 단일 원판): `y_b,end = 0.5000` (`42.1%` 압축, `HF=2.0`) 시 **`42,929` 걸음 (`2.04×`)** → `1× = 7.2–9.1 h`, `DT2 (85,858) = 14.5–18.1 h`, **`n_sub=3 (128,787) = 21.7–27.2 h` (`24 h` 초과 위험)**; `y_b,end = 0.5300` (`24.7%`) 에서도 `31,558` 걸음 (`1.50×`), `n_sub=3 = 16.0–20.0 h` | `1.50–2.04×` 과소 추정 | **과소추정 (`B-P2-01`)** |

---

## 2. 새 P1 · P2 · P3 목록

### 부분 A — Stage 3A-1 `36c` 보강 3팔 (`GO` · `P1 = 0, P2 = 2, P3 = 1`)

- **새 P1**: **0 건**. (잠긴 솔버 무변경, 3팔 스펙 산술 오차 `0`, 50/50 단위 시험 경고 0, `hit2` 실행·번들 블록 `P3-02/P3-03` 폐쇄 및 `start` 4종 거부 확인 — 실 `allow_nan=False` 영수증에서 보고 숫자나 판정을 바꾸는 결함 없음.)
- **`SUPP3B-A-P2-01` (`evaluate_stage3a1_supp` `G1-SUPP-LEDGER` `NaN` 우회 및 `None` 미처리 크래시)** `[직접 재현]`
  - **반례**: `scripts/coating_stage3a1_supp_runner.py` L162–174 는 `coating_mpm_stage3a.py` L2762–2774 와 달리 `math.isfinite(...)` 검사를 누락했다. `S3A1_C36_MU50_W5e4_SC05` 의 `dt_eff`, `mu`, 또는 `sigma_c` 를 `float("nan")` 으로 변이시키면 `abs(nan - sp) > tol` 이 `False` 가 되어 **`verdict = "3A1_SUPP_PASS"` (`G1-SUPP-LEDGER = True`, `json.dumps(..., allow_nan=False)` 까지 통과!)** 를 반환한다. `w_ad = float("nan")` 도 `3A1_SUPP_PASS` 를 낸 뒤 직렬화 시 `ValueError` 로 터지며, `min_j_bn = None` (L179) 은 `TypeError`, `separation = None` (L187/L221) 은 `AttributeError` 로 크래시한다.
  - **재현 명령**: `python docs/reviews/agy_coat3a1_supp_3b_evidence_20261210/verify_coat3a1_supp_3b.py` (`[Q2]` `CE_A_P2_01_*`).
  - **기대값 vs 실제값**: 기대 `3A1_SUPP_HOLD` (fail-closed) / 실제 `dt_eff/mu/sigma_c = NaN` 시 `3A1_SUPP_PASS`, `min_j_bn=None` 시 `TypeError`, `separation=None` 시 `AttributeError`.
  - **비차단 사유**: 실 `hit2` 생산 영수증은 잠긴 `coating_mpm_stage3a.py` 가 `allow_nan=False` 로 기록하므로 `hit2` 발사를 막지 않으며, 로컬 `--evaluate-only` 전/후 10줄 가드 보강으로 닫을 수 있다.
- **`SUPP3B-A-P2-02` (`G1-BRACKET` `cat_mono` 의 미지/누락 `outcome_category` 허용)** `[직접 재현]`
  - **반례**: `coating_stage3a1_supp_runner.py` L224–229 는 `"ATTACHED"` 가 나타난 뒤에만 역전을 검사하고 유효 범주 집합 `{"SEPARATED", "DOMAIN_EXIT", "ATTACHED"}` 소속을 확인하지 않는다. `W5e4` 의 `outcome_category = None` (또는 임의 오타 문자열) 으로 넣으면 `G1-BRACKET = True` 및 **`verdict = "3A1_SUPP_PASS"` (`crit_w = [0.0005, 0.0007]`)** 로 통과한다(`G1-DT36` L199 도 `cat_b in valid_cats` 확인 없음).
  - **재현 명령**: `python docs/reviews/agy_coat3a1_supp_3b_evidence_20261210/verify_coat3a1_supp_3b.py` (`[Q2]` `CE_A_P2_02_cat_None`).
  - **기대값 vs 실제값**: 기대 `G1-BRACKET = False`, `3A1_SUPP_HOLD` / 실제 `G1-BRACKET = True`, `3A1_SUPP_PASS`.
- **`SUPP3B-A-P3-01` (`PENDING_BASE_EVAL` 주석 대비 독립 `G1-SUPP-LEDGER` 생략)** `[원자료 대조 · 직접 재현]`
  - **근거**: `coating_stage3a1_supp_runner.py` L358 주석은 `"record 3-arm ledger/spec + deferred base comparison"` 이라고 적었으나, L359–369 는 `base_dir` 부재 시 `G1-SUPP-LEDGER` 를 실행·기록하지 않고 `lambda_dual` 과 `arm_statuses` 만 기록한다(`has_gates = False`). 실제 로컬 `--evaluate-only --base-dir docs/data/coating_stage3a1_20261210` 에서 `G1-SUPP-LEDGER` 가 정상 실행되므로 치명적이지 않으나 주석 정정 또는 독립 `G1-SUPP-LEDGER` 미리보기 추가를 권고한다.

### 부분 B — Stage 3B / 3A-2 사전등록 초안 (`HOLD` · `P1 = 4, P2 = 2, P3 = 1`)

- **`SUPP3B-B-P1-01` (AM 중심 `(0.50, 0.220)` vs `Stage 2C B-01` `x_shift_phys = -0.15` 좌표 모순)** `[직접 재현 · 원자료 대조]`
  - **반례**: 초안 §2 L47 은 `AM 중심 (0.50, 0.220)` 을 잠그고, L49 는 동시에 `Stage 2C B-01` `s202` 좌표 + `x_shift_phys = -0.15` 를 잠근다. 그러나 `scripts/coating_mpm_cluster_stage2c.py` L449 에서 `x_shift_phys = -0.15` 는 `am_center` 자체를 `(0.35, 0.22)` 로 이동시킨다. L47 + L49 를 문자 그대로 결합하면 7원판이 AM 꼭대기에서 `−0.15` (`2.5 D_SE`) 어긋나 `min_am_gap` 이 `0.002850` 에서 **`0.039462` (`13.85×`)** 로 폭증하며, 반대로 `am_center = (0.35, 0.22)` 를 쓰면 L47 이 틀리고 순수 수직 경로(`3B-Q3`)에서 상자 좌우 여백이 `[0.2402, 0.5728]` 로 비대칭이 되어 `DOMAIN_EXIT` 좌측 편향을 만든다.
  - **재현 명령**: `python docs/reviews/agy_coat3a1_supp_3b_evidence_20261210/verify_coat3a1_supp_3b.py` (`[Q4]` `CE_B_P1_01_AM_vs_xshift`).
  - **기대값 vs 실제값**: 기대 순수 수직 `3B-0/3B-1` 은 `x_shift_phys = 0.0`, `am_center = (0.50, 0.220)` 대칭 배치(`x_span = [0.3902, 0.5772]`, `min_am_gap = 0.002850`) / 실제 L47–L49 상호 모순.
- **`SUPP3B-B-P1-02` (날 경로·`y_b,end`·단계 길이·창 `W` 수치 0 개 잠금 및 `Stage 2C` `pinch_frac` 의 `φ_b = 0` 위배)** `[직접 재현 · 원자료 대조]`
  - **반례**: 초안 §2 L53 은 `y_b,end` 를 `100 | grid` 마디에 맞춰 `φ_b = 0` (`C3R2-S3`) 을 지킨다고 적었으나, `y_blade0`, `y_b,end`, `u_pinch`, `T_dwell`, `y_rel_end`, `T_hold_free`, 창 폭 `W` 중 **단 하나도 수치를 잠그지 않았다**. `Stage 2C` 의 `pinch_frac = 0.40` 을 그대로 쓰면 `s202` `y_pinch_end = 0.502080` (격자 위상 `18/24/36c = 0.624 / 0.832 / 0.248`), `s101` `0.501069` (`0.321 / 0.428 / 0.641`) 로 전부 비마디(`φ_b ≠ 0`)가 되어 `COAT3A0-R2-P1-01` 이 재발한다. `y_b,end = 0.5000` (또는 `0.5200`/`0.5300`) 등 구체 수치와 `T_dwell`, `T_hold_free`, `W` (`W/2, 2W` 포함) 를 결과 전에 확정해야 한다.
  - **재현 명령**: `python docs/reviews/agy_coat3a1_supp_3b_evidence_20261210/verify_coat3a1_supp_3b.py` (`[Q4]` `CE_B_P1_02_*`).
  - **기대값 vs 실제값**: 기대 모든 날·단계 수치 결과 전 잠금 및 `φ_b = 0` / 실제 잠긴 수치 0 개 (`numeric_y_b_end=False`, `numeric_T_dwell=False`, `numeric_T_hold_free=False`).
- **`SUPP3B-B-P1-03` (`G3B1-SIGMA`/`G3B1-DT36`/`G3B1-MONO` 의 `θ_react_total(ε)` 수식·`G3B1-MONO` 허용폭·7원판 `Λ` 정의 미확정)** `[원자료 대조 · 직접 재현]`
  - **반례**: §3-2 L87–89 는 `θ_react_total(ε)` 로 `3B-1` 의 3개 관문을 직접 판정(`≤ 3.0°` · 비감소)하지만, 초안 전체에 `θ_react_total = ...` 수식 정의가 0 회이며 `G3B1-MONO` 의 각도 허용폭(`0°` vs `1.0°`)도 누락됐다. 7원판에서 `θ_max − θ_min` (이격 원판 사이 빈 호까지 포함), 점유 각측도 `Σ_occupied Δθ`, 원판별 합 `Σ_d θ_react,d` 는 서로 다른 양이며, 7원판 `Λ_jn / Λ_θ` 의 분자(`L_c` 합집합 vs 합) · 분모(클러스터 총 `e_tot_release_start` vs 최하단 원판 에너지) 도 미정의다.
  - **재현 명령**: `python docs/reviews/agy_coat3a1_supp_3b_evidence_20261210/verify_coat3a1_supp_3b.py` (`[Q4]` `CE_B_P1_03_theta_react_total`).
  - **기대값 vs 실제값**: 기대 판정 관측량 및 허용폭 100% 사전 정의 / 실제 `occurrences=3, has_formula_def=False, G3B1_MONO_has_deg_tol=False`.
- **`SUPP3B-B-P1-04` (7원판 부분 `DOMAIN_EXIT` 시 전체 중단 vs 개별 격리 및 에너지 장부 정산 규약 부재)** `[원자료 대조 · 직접 재현 · 추론]`
  - **반례**: `scripts/coating_mpm_cluster_stage2c.py` L1933–1946 은 입자 1개라도 `[0.5h, 1 − 0.5h)` 를 벗어나면 **전체 시뮬레이션을 즉시 중단(`stopped_early = True`)** 하며, 실제로 Stage 2C `F` 팔 `16/18` 이 조기 중단됐다. 7원판 `3B-0 / 3B-1` 에서 상부 비부착 원판 1개가 `RELEASE` 나 초기 `HOLD_FREE` 중 상자를 나가면, 전체 중단 방식으로는 잔여 부착 원판의 `HOLD_FREE` `5 T_1` 꼬리 창(`G3B0-NEG`) 및 `n_attached / θ_react_total` (`G3B1-*`) 을 측정할 수 없다. 반대로 이탈 원판만 개별 동결·제거하고 잔여 원판을 계속 적분하려면 에너지 장부(`id_res ≤ 1e-12`) 에 이탈 에너지 항 `E_exit` 을 정식 도입해야 하며, `G3B0-C` 의 `pinch+dwell` 완주 필수 조건도 명시해야 한다.
  - **재현 명령**: `python docs/reviews/agy_coat3a1_supp_3b_evidence_20261210/verify_coat3a1_supp_3b.py` (`[Q4]` `CE_B_P1_04_partial_exit`).
  - **기대값 vs 실제값**: 기대 다원판 부분 이탈 규약 + `E_exit` 장부식 사전 잠금 / 실제 `prereg_has_partial_exit_rule=False`.
- **`SUPP3B-B-P2-01` (`Q5` 7원판 `36c` 걸음 수 `1.50–2.04×` 과소 반영 및 `W* = 1e-4 n_sub = 3` 의 `ibb 24 h` 초과 위험)** `[직접 재현 · 추론]`
  - **반례**: §5 L108 은 단일 원판(`H_DISC = 0.063`)의 `21,000` 걸음(`DT2 = 42,000` 걸음)을 그대로 7원판(`s202 h_clust0 = 0.17263 = 2.74×`)에 적용해 `36c = 3.5–4.5 h`, `DT2 = 7–9 h`, `n_sub = 3 = 10–13 h` 로 어림했다. 실제 `s202` 수직 경로(`T_dwell = 1.0`, `T_hold_free = 2.0`) 는 `y_b,end = 0.5000` (`42.1%` 압축) 에서 **`42,929` 걸음 (`2.04×`)**, `DT2 = 85,858` 걸음, `n_sub = 3 = 128,787` 걸음이며, 초안 자체의 `8–10×` 걸음당 비용을 적용해도 `1× = 7.2–9.1 h`, `DT2 = 14.5–18.1 h`, **`n_sub = 3 = 21.7–27.2 h` (`ibb 24 h` 한도 초과 위험)** 다. (`y_b,end = 0.5300` `24.7%` 압축에서도 `31,558` 걸음 `1.50×`, `n_sub = 3 = 16.0–20.0 h`.) 게다가 `hit2 ↔ ibb` 코어 속도 비 `[미확인]` 과 다중 워커 메모리 대역폭 경합이 더해진다. v2 에서 확정된 `y_b,end` 걸음 수로 예산을 다시 계산하고, `ibb` 30걸음 건식 실측을 선행하며, 보강 3팔에서 `W* ≤ 5e-4` 분리가 확인되면 `3B-1` `100×` 스윕을 `{3e-4, 1e-3, 3e-3, 1e-2, 3e-2}` (`max n_sub = 2`) 로 조정하는 방안도 검토할 가치가 있다.
- **`SUPP3B-B-P2-02` (`18c/24c` `t = 0` AM `1.5h` 헤일로 초기 겹침 · `C3-09` 창 폭 감도 누락 · `s101` `3B-0` 대조 부재)** `[직접 재현 · 원자료 대조]`
  - **반례**: `s202` (`min_am_gap = 0.00285`) 와 `s101` (`0.00300`) 에 3A-0 정수 시딩을 적용하면 `t = 0` 에서 이미 AM `1.5h` 접촉 컷오프 안에 `18c` **14개(`0.994h`) / 22개(`0.990h`)**, `24c` **6개(`1.249h`) / 8개(`1.249h`)** 입자가 들어가(`36c` 는 `0개`, `1.794h`/`1.839h`), `3B-0` `18/24c` 의 `max_Pi < 0` 및 초기 접촉 위상 차가 생긴다. 또한 `G3B0-C` L74 에 `C3-09` 필수 항목인 창 폭 `W/2, 2W` 감도 보고가 빠졌고, `3B-1` 에 `s101` 팔이 들어가지만 `3B-0` 에 `s101 W* = 0` 기준 팔이 없다.
- **`SUPP3B-B-P3-01` (`T_3B1` 회귀 시험 호환 모드 명세 및 `C3-07` `3-5/3-6` 계승 명시 보완)** `[원자료 대조]`
  - **근거**: `T_3B1` L95 의 Stage 2C `F` 12c 100걸음 비트 일치는 Stage 3B 생산 설정(정수 시딩 + `DWELL`)이 아니라 Stage 2C 호환 시딩·경로 입력에 Stage 3B `W_ad = 0` 스텝 커널을 호출하는 시험임을 명시하고, `C3-07` 의 `3-5` 인장 안정 및 `3-6` SE–SE 법선 오차(`≤ 5°`) 의 7원판 적용/면제 여부를 v2 에 적어야 한다.

---

## 3. 필수 질문 (`Q1–Q6`) 요약 답변

- **`Q1` (부분 A — 잠긴 솔버 · 시험 먼저 · 3팔 스펙)**: **통과** `[직접 재현 · 원자료 대조]`. `coating_mpm_stage3a.py` sha256 `4a06dcd7...` 0 바이트 변경; `012ce08c7` 커밋에 구현 파일·블록이 없어 시험 먼저 실패 확인(`dd7b88d10` 에서 `test_05` `filter="data"` 1줄만 경고 제거); 5개 코팅 테스트 스위트 **50/50 OK (`-W default` 경고 0)**; 3팔 `n_sub = (2, 1, 1)`, `dt_eff`, `T_coh/dt_eff = (39.507418, 23.372904, 96.773015 ≥ 20.0)` 순수 산술 오차 `0`. 무변경 대상(`CLAUDE.md`, `findings.json`, `session_20260923_progress.md`, `coating_stage3a0_20261207/`, `coating_stage3a1_hit2_20261209/`, `practice_10` 이후 `coating_stage3a1_20261210/`) 모두 무변경(`aace53e70` 은 `practice_10` 에서 `COAT3A1-RES-P3-01` README 합계 정정만 수행, 원 JSON 13개 무변경).
- **`Q2` (부분 A — `evaluate_stage3a1_supp` fail-closed)**: **실 생산 발사 비차단 (`A-P2-01..02`, `A-P3-01` 기록)** `[직접 재현]`. 정상/변이(`DT2 > 3°`, 역전, `n_sub` 불일치, `theta_react = NaN`) 및 `--evaluate-only` (`PENDING_BASE_EVAL` → 로컬 `3A1_SUPP_PASS`) 정상 동작. 단, `G1-SUPP-LEDGER` 의 `dt_eff/mu/sigma_c/w_ad = NaN` 우회 및 `min_j_bn/separation = None` 크래시(`A-P2-01`), `G1-BRACKET` 의 `outcome_category = None` 통과(`A-P2-02`), `PENDING_BASE_EVAL` 주석 대비 독립 장부 미출력(`A-P3-01`) 확인 → 로컬 평가 전/후 보강 권고.
- **`Q3` (부분 A — `P3-02/P3-03` 폐쇄 · `hit2` 블록 안전성)**: **완전 통과** `[직접 재현]`. `--check` (`md5=f1b18d52e9346b62dde6238f3c5e0d34`, `pins=20`), `bash -n`, `CR/BOM/TAB/!/priv = 0`, 20파일 `--make-code-tgz` → `check` RC=0 → `start` 4종 거부(RC=2) → `status` → `bundle` 추출 `SHA256SUMS.txt` 자기 해시 제외 및 **`sha256sum -c` 5/5 100% 통과 (`COAT3A1-RES-P3-02` 폐쇄)**, `env_hit2.json` `nproc_count + os_cpu_count` 병기(**`COAT3A1-RES-P3-03` 폐쇄**).
- **`Q4` (부분 B — Stage 3B/3A-2 로드맵·기하·수식)**: **`HOLD` (`B-P1-01..04`, `B-P2-02`, `B-P3-01`)** `[직접 재현 · 원자료 대조]`. 상위 규약(`C3-08` 경로 A, `DEVELOPMENT_DATA_ONLY`, `3A0_HOLD` 영구 보존, `C3-11` 금지 표현 0, `COAT3A1-RES-P2-01` 36c 고정 + DT2 취지)은 정확히 반영했으나, 실행 계약 수준에서 4건의 P1(`AM (0.50)` vs `x_shift=-0.15`, 날 경로/수치 미잠금, `θ_react_total`/허용폭 미정의, 다원판 부분 `DOMAIN_EXIT` 중단·장부 규약 미정의) 이 열려 있다.
- **`Q5` (부분 B — 비용·자원 어림)**: **부분 A 정합 / 부분 B `1.50–2.04×` 과소추정 (`B-P2-01`)** `[직접 재현 · 원자료 대조]`. `hit2` 보강 3팔 `~55 min` 은 봉인 실측(`51.1 min`)과 정합. 반면 Stage 3B `ibb` 어림은 단일 원판 `21,000` 걸음을 7원판에 그대로 대입해 실제 `42,929` 걸음(`y_b,end = 0.5000`) 을 `2.04×` 과소 추정했으며, `W* = 1e-4 n_sub = 3` (`128,787` 걸음) 은 `21.7–27.2 h` 로 `ibb 24 h` 한도 초과 위험이 있다. (`Stage 2B` `F/S` 는 `43.52 vs 43.16 ms/step = 1.008×` 로 희소 노드 기반 RAM `< 0.5 GB`/팔 어림은 타당.)
- **`Q6` (분리 종합 판정)**: **부분 A `GO` (`P1=0, P2=2, P3=1`) / 부분 B `HOLD` (`P1=4, P2=2, P3=1`)**.

---

## 4. 닫힌 항목 · 열려 있는 항목

- **닫힌 항목**: `COAT3A1-RES-P3-01` (`aace53e70` `README.md` L71 정정 확인), `COAT3A1-RES-P3-02` (`s3a1_supp_hit2.sh` L299 자기 해시 제외 + `test_05` `sha256sum -c` 검증 확인), `COAT3A1-RES-P3-03` (`env_hit2.json` `nproc_count` + `os_cpu_count` 확인) `[직접 재현]`.
- **열려 있는 항목**: `COAT3A1-RES-P2-01` (부분 A `hit2` 본 실행 결과로 실측 판정 예정), `SUPP3B-A-P2-01..02`, `SUPP3B-A-P3-01` (부분 A 평가기 하드닝, 발사 비차단), **`SUPP3B-B-P1-01..04`**, `SUPP3B-B-P2-01..02`, `SUPP3B-B-P3-01` (부분 B Stage 3B 사전등록 v2 필수 개정 항목).

---

## 5. 값 열람 범위 및 실행 명령 기록

- **열람한 파일**: `docs/reviews/agy_coat3a1_supp_3b_request_20261210.md`, `scripts/coating_stage3a1_supp_runner.py`, `scripts/test_coating_stage3a1_supp.py`, `scripts/make_coating_stage3a1_supp_hit2_block.py`, `docs/reviews/coating_stage3a1_supp_hit2_20261210/{s3a1_supp_hit2.sh, hit2_supp_block.txt, README.md}`, `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md`, `scripts/coating_mpm_cluster_stage2c.py`, `scripts/coating_mpm_cluster_stage2b.py`, `docs/reviews/coating_stage3a0_prereg_draft_20261206.md`, `docs/reviews/coating_mpm_cluster_stage2c_20261204/preregistration.md`, `docs/reviews/agy_master_handoff_20261206/claude_reviews_1206/coating_stage3_REVIEW.md` (§3–§6 공식 로드맵), `docs/reviews/agy_master_handoff_20261206/results_summaries/{stage2c_run_status.json, stage2c_offline_analysis.json}`, `docs/reviews/coating_mpm_cluster_stage2b_20261203/results/arm_receipts/*.json`, `docs/data/coating_stage3a1_20261210/S3A1_*/arm_receipt.json`, `CLAUDE.md`, `.claude/skills/relay/SKILL.md`.
- **열지 않은 파일 (엄격 미열람)**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 강도/에너지 값, 본 요청에 대한 타 리뷰어 판정문.
- **실행한 명령 및 결정론적 증거**:
  1. `git am --3way` (69 패치 적층 · `PATCH_IDS.txt` 69/69 · `files/` 426/426 바이트 일치 · `HEAD = dcd759e2b8cb4e7a717627b62f42d562cfe53e47`).
  2. `git show --stat aace53e70 012ce08c7 dd7b88d10 a99b7b094 dcd759e2b`, `git ls-tree --name-only 012ce08c7`, `git diff --stat afd05b631..HEAD` / `463411141..HEAD` 무변경 확인.
  3. `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 python -W default -m unittest scripts/test_coating_stage3a1_supp.py scripts/test_coating_stage3a1_adhesion.py scripts/test_coating_stage3a0_amendment_and_contact.py scripts/test_coating_stage3a1_hit2_block.py scripts/test_coating_mpm_stage3a.py -v` — **50 / 50 OK** (경고 0).
  4. `python docs/reviews/agy_coat3a1_supp_3b_evidence_20261210/verify_coat3a1_supp_3b.py` — **2회 연속 실행 바이트 완전 동일** (`3,541 B`, sha256 c547dadd057d2eb83e06bc3bb67273ab9b990c99fb7f072c33ffa870ab4c173d → `docs/reviews/agy_coat3a1_supp_3b_evidence_20261210/verify_coat3a1_supp_3b_output.txt` 보존).
