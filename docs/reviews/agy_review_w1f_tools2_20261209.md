[AGY 독립 리뷰] W1F-TOOLS2-1209 — HOLD
요청: docs/reviews/agy_w1f_tools2_request_20261209.md
독립성 한정: 실무 = agy 실무 창 (agy/handoff-1209 · AGY_HANDOFF-1209_practice_06.zip) · 반박 = agy 반박 창 (같은 앱 · 다른 창 · Antigravity 표지 · Codex verified 아님 · 원장 표지 agy)

---

## 0. 결론 및 범위

- **최종 판정**: **`HOLD`** (좁은 재확인 `R1–R8` 범위 · **새 `P1 = 2`, `P2 = 2`, `P3 = 1`** · 추론 강도 `xhigh` · GPU 본 런 **0 건** · 원격 접속 **0 건**) `[직접 재현 · 원자료 대조]`.
- **범위 분리 (핵심)**:
  - **부분 A — `ibb` 3-GPU LPT 실행 블록 (`run_wave1f_ibb.sh` · `w1f_ibb.sh` · `w1f_ibb_block.txt` · `make_suyoung_3d_wave1f_ibb_block.py`) + 9팔 생산자 CLI (`build_arm_cli_args`) + 잠긴 생산자·Wave 1E 격리 (`R1`, `R5`, `R7`)**: **`P1 = 0` — 건전 (변경 불필요)** `[직접 재현 · 원자료 대조]`.
    - 앞 회차 `W1F-TOOLS-P1-01` 과 `W1F-TOOLS-P1-05` 가 완벽히 해소됐다: `run_wave1f_ibb.sh` 와 `build_arm_cli_args()` 9팔 전부가 실제 잠긴 생산자 `scripts/suyoung_3d_am_benchmark.py` (`76d0cf3a...`) 의 `RUN_3WAY` `argparse` · `validate_bc_modes`/`validate_lid_control` 을 `rc = 0` · 인자 차이 `0` 건으로 통과했고, fake-Slurm 독립 검증에서 `--qos=rtx3090-5` · `--gres=gpu:rtx3090:3` · `--cpus-per-task=60` · `--time=24:00:00` · 3-GPU LPT 레인(`GPU0: ②→⑥→⑦`, `GPU1: ③→①→⓪`, `GPU2: ⑧→⑤→④`) · `U10_UNIT` · GPU/CPU 쿼터 거부 · Arm ② `rc=1` 재접촉 계속 진행 · `done`/`partial/` 격리·재개 · `SHA256SUMS` 검증 · `collect` `$HOME`/`$USER` 가림(`leaks = 0`) · Wave 1E 실측 기반 `max_load_steps = 480,000` (`Arm ②` 예측 `317,620`, `1.51×` 여유)이 모두 확인됐다.
    - 잠긴 생산자 3파일(`suyoung_3d_am_benchmark.py`, `suyoung_3d_stage4_dev.py`, `additives.py`), Wave 1E 7파일, 공유 기록 3종 변경 **0 줄** 확인.
  - **부분 B — 사후 분석·평가 도구 (`scripts/suyoung_3d_wave1f.py` 고정 — `R6`, `R8` 범위)**: **`HOLD` (`새 P1 = 2`, `P2 = 2`, `P3 = 1`)** `[직접 재현]`.
    - 앞 회차 `W1F-TOOLS-P1-01..05` 5건 전부와 `P2-01, P2-03, P2-04, P3-01, P3-02` 는 닫혔으나, `P2-02` 를 구현하며 새로 들어온 코드에서 **실제 생산자 결합 시 100% 크래시/보고 주장 오판으로 직결되는 새 P1 2건**이 직접 재현됐다:
      1. **`W1F-TOOLS2-P1-01`**: `compute_layer2_from_npz()` (CLI `COMPUTE_LAYER2`) 가 실제 `bm.prepare_shifted_3way_initial_state()` 반환 딕셔너리에 **존재하지 않는 키 6종**(`se_gids`, `am_gids`, `am_centers_init_um`, `am_centers_box`, `am_radii_box`, `am_pts_box`)을 참조해 실제 생산자 `.npz` + 영수증 입력에서 **100% `KeyError: 'se_gids'` 로 즉시 크래시**하고(`test_suyoung_3d_wave1f.py` 가 `compute_layer2_from_npz` 를 한 번도 호출하지 않아 누락됨), `_rasterize_am_gids_to_vox()` 도 주기 경계 가로지르는 AM 구의 중심·거리를 비주기로 계산해 실제 `lab20261014` 3시드(`wrap_x = 5`, `wrap_y = 3–5` / 16구)에서 오배정한다.
      2. **`W1F-TOOLS2-P1-02`**: `evaluate_w1f_qs()` L893 이 `ke_am_reduction_ratio < 3.0` (Wave 1E `suyoung_3d_wave1e.py` L128/L827 원 규칙) 대신 **`ke_am_speed_exponent = log2(ratio) < 3.0`** 을 비교해, 물리적으로 완전히 이상적인 관성 스케일링(`KE ∝ v²`, `ratio = 4.0`, `exponent = 2.0`) 짝에서도 보고 표지 **`ke_sliding_mixed_flag = True`** 를 거짓 출력한다.
- **1저자 의사결정 참고 (범위 분리)**: 실제 `ibb` GPU 런(`run_wave1f_ibb.sh`)은 `scripts/suyoung_3d_wave1f.py` 를 호출하지 않고 잠긴 생산자(`76d0cf3a...`)만 직접 실행한다. 따라서 ① `suyoung_3d_wave1f.py` P1 2건(≈ 20줄 + 실 `compute_layer2_from_npz` 시험 1건, `ibb` 블록 무변경)을 먼저 고쳐 도구까지 일괄 고정한 뒤 발사할지, ② `P1 = 0` 확인된 `ibb` 블록을 먼저 발사 GO 하고 GPU 계산 중 사후 도구만 패치·재검증할지는 1저자 몫이다. 본 반박 판정은 요청서 `R8` 의 *"Wave 1F 도구 · 계층 2 · ibb 블록 고정"* 전체 범위 기준 새 `P1 = 2` 이므로 **`HOLD`** 를 유지한다.

---

## 1. 리뷰 핀 · 대상 파일 해시 · 격리 · 시험 먼저 이력

- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` 의 afd05b6315a028ad68cbb7a9ecd34b26ff18227c + `AGY_HANDOFF-1209_practice_06.zip` (`1,913,008 B`, sha256 4a66055f4191480a78cd240a90277e1f22132f81fcb9517f27ddeac1e36581a3, `SHA256SUMS.txt` 149/149 OK, `PATCH_IDS.txt` 적용 전·후 `stable patch-id` 46/46 일치, `files/` 101/101 바이트 일치) 적용 끝 = 리뷰 핀 34fca4f6a3ce9563042b47417a6bbc9982bdd95d (`agy/review-w1f_tools2-1209`) `[원자료 대조]`.
- **대상 7파일 + 요청서 + 잠긴 생산자 3파일 고정 해시·위생 (`CR=0, BOM=False, bt64=0` 전량 일치)** `[원자료 대조]`:
  - `scripts/suyoung_3d_wave1f.py` (`85,319 B`): sha256 a50e76c02e39f9ae17c9d45de0e7dc3d007eec1700456db5889f0dee6b44215a
  - `scripts/make_suyoung_3d_wave1f_ibb_block.py` (`6,099 B`): sha256 94d8224c417a4ddfd9e70f4236fb69767d5603d1acea129f09bfafe26a45fae5
  - `scripts/test_suyoung_3d_wave1f.py` (`41,563 B`): sha256 66c4d79be7f001b7bb18789aa0310dd7082091cba91d2fc84c2c6fd37a18b97b
  - `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/run_wave1f_ibb.sh` (`15,556 B`, md5 `a7e3276237f7594f2ea55a81e6e4210a`): sha256 6e4415e0fbb6b94436043849b43d33149bc1c823ff889620b08babf43dfde71b
  - `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb.sh` (`14,541 B`, md5 `2da3aa43b355fc9acf338293044a4f0e`): sha256 b4cffe2662b96e1d1d2aef9f2e7ab3ddb78f80175f8f35c304f676f9b991b1f8
  - `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb_block.txt` (`30,858 B`, md5 `d5dd44b755354b139f69eb3742d51d6e`): sha256 1560bb35cce2113fb81f7cfe69274c74c6d1311fd6710b20f2b4ab47e2d3d8ef
  - `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md` (`38,862 B`): sha256 9c51490a970973bbc6922e30a86ab2500c1234db793ff11b8eae0276af2c512e
  - `docs/reviews/agy_w1f_tools2_request_20261209.md` (`5,710 B`): sha256 a38888040982c8903dcc6ebb5ef2fe75468a54123f39490d82ff27184ab1d983
  - 잠긴 생산자 3파일 무변경: `suyoung_3d_am_benchmark.py` (76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de), `suyoung_3d_stage4_dev.py` (3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22), `additives.py` (e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a).
- **시험 먼저(tests-first) 및 4개 단위 시험 모음 (`-W default`, 스레드 6변수=1)** `[직접 재현]`:
  - 구현 전 커밋 `87b47c14d`: `Ran 8 tests -> FAILED (failures=7, errors=1)` (요청서 *"8건 중 7 실패 + 1 오류"* 정확 일치).
  - HEAD 실행: `test_suyoung_3d_wave1f.py` **`8/8 OK`**, `test_suyoung_3d_lid_servo_v2.py` **`6/6 OK`**, `test_suyoung_3d_lid_ramp.py` **`9/9 OK`**, `test_suyoung_3d_bc_fix.py` **`10 ran (6 OK, 4 skipped)`** (전원 경고 **0**).

---

## 2. 독립 숫자 교차검증 대조표

| 칸 | 실무 보고 / 명세 기대값 | 독립 재현 값 | 차이 | 허용폭 | 판정 | 근거 표지 |
|---|---|---|---|---|---|---|
| 대상 7파일 + 생산자 3파일 크기·md5·sha256 | 요청서 명시값 일치 | 10/10 완전 일치 (`CR=0, bt64=0`) | `0` | 완전 일치 | **일치** | `[원자료 대조]` |
| 시험 먼저 (`87b47c14d`) → HEAD 4시험 모음 | `7실패+1오류` → `8+6+9+6 OK`, 경고 0 | `failures=7, errors=1` → `8+6+9+6 OK (4 skip)`, 경고 0 | `0` | 완전 일치 | **일치** | `[직접 재현]` |
| `build_arm_cli_args()` vs `run_wave1f_ibb.sh` vs 실제 `bm.main()` | 9/9 `rc=0`, 인자 일치 | 9/9 `rc_sh=0`, `rc_py=0`, `kw_diffs=0` | `0` | `0` | **일치** | `[직접 재현]` |
| `w1f_ibb_block.txt` `--check` · `bash -n` · 린트 · fake-Slurm | `rc=0`, `0/0/0`, 9팔/3레인/`rc=1` 계속/`leaks=0` | `check=0, bash_n=0, 0/0/0`, `calls=9, ALL_RECEIPTS, rc0=8, nz=1, sha=0, resume+1, leaks=0` | `0` | `0` | **일치** | `[직접 재현]` |
| Wave 1E 실측 기반 `Arm ②` 2단 서보 `steps_load` vs `480,000` | `≤ 480,000` | `w1e_sl=288,880 (tail 9,580) → est_2stage=317,620` (`+162,380` 여유) | — | `< 480,000` | **충족** | `[원자료 대조]` |
| 실제 Wave 1E `8c` 영수증(Arm ⓪) + `w1f_v2` 영수증 검증 | `errs=[]`, `w_ext_hold_over_load > 0` | `arm0 errs=[]`, `a1/a2 errs=[]`, `w_ext_hold_over_load = 0.026844` | `0` | `0` 오류 | **일치** | `[직접 재현]` |
| 실제 `bm.compute_voxel_metrics_and_tau2()` → `tau2_geom16` & `C1R` | `OK`, `n_perc=16`, `C1R EXACT/WITHIN_TOL` | `has_key=True`, `OK`, `n_perc=16`, `diff=0.00e+00`, `c1r=EXACT` | `0.00e+00` | `≤ 1e-6` | **일치** | `[직접 재현]` |
| 계층 2 `SID_AM_P/SID_SE` · `periodic_xy=False` x/z 축 | `2/6` · `x=[1,0,0]`, `C=1/6`, `z=[0,0,1]` | `2/6` · `x=[1,0,0]`, `C=0.166667`, `se_pairs=1`, `z=[0,0,1]` | `0` | `0` | **일치** | `[직접 재현]` |
| 계층 2 `T7` 평면 `(0,0,1)` · `(1,1,0)` · `(1,1,1)` coarea | `64.0` · `148.492` · `219.537 (<0.2%)` | `64.0000 (+0.00%)` · `143.5427 (−3.33%)` · `219.1044 (−0.1972%)` | `0 / −3.33% / −0.20%` | `< 5% / < 0.2%` | **일치 (`P2-02`)** | `[직접 재현]` |
| **`compute_layer2_from_npz()` 실 생산자 `.npz` 실행 (`P1-01a`)** | `rc=0, status="OK"`, `C_end_0/C_seed_0` 산출 | **`KeyError: 'se_gids'` 즉시 크래시** (`init_st` 부재 키 **6종**) | **100% 실패** | 0 오류 | **불일치 (P1)** | `[직접 재현]` |
| **`_rasterize_am_gids_to_vox()` 주기 경계 AM 구 배정 (`P1-01b`)** | 래핑 복셀 `(19,10,5)` → `gid = 0` | **`actual = 1`** (오배정; 실 3시드 `wrap_x=5, wrap_y=3–5`) | **오배정** | 0 오배정 | **불일치 (P1)** | `[직접 재현]` |
| **`evaluate_w1f_qs()` 이상적 `KE ∝ v²` 짝 `ke_sliding_mixed_flag` (`P1-02`)** | `ratio = 4.0 ≥ 3.0` → **`False`** | `ratio = 4.0000, exp = 2.0000` → **`True`** (`exp < 3.0` 오비교) | **표지 반전** | `False` | **불일치 (P1)** | `[직접 재현]` |
| `EVAL_W1F_GRID_SHIFT(a1,a1,a1)` · `EVAL_W1F_QS(arm8,a2)` (`P2-01`) | 역할 불일치 `TECH_ERROR` | **`GO`, `tech=[]`** | 미차단 | `TECH_ERROR` | **불일치 (P2)** | `[직접 재현]` |

---

## 3. 새 `P1` · `P2` · `P3` 목록

### 3-1. 새 `P1` (2건 — `scripts/suyoung_3d_wave1f.py` 도구 고정 **HOLD** 사유)

#### `W1F-TOOLS2-P1-01` (`compute_layer2_from_npz()` 가 `bm.prepare_shifted_3way_initial_state()` 에 없는 6개 키를 참조해 100% `KeyError` 크래시 + `_rasterize_am_gids_to_vox()` 주기 경계 AM grain ID 오배정) `[직접 재현 · 원자료 대조]`
- **위치**: `scripts/suyoung_3d_wave1f.py` L1728–1772 (`compute_layer2_from_npz`), L1670–1680 (`_rasterize_am_gids_to_vox`).
- **반례 (2중 결함 직접 재현)**:
  1. **6개 키 불일치 크래시 (`P1-01a`)**: 실제 잠긴 생산자 `bm.prepare_shifted_3way_initial_state()` 와 `bm.save_benchmark_state_npz()` 로 생성한 정상 `.npz` + 영수증 JSON 을 `w1f.compute_layer2_from_npz(npz_p, rec_p)` (또는 CLI `COMPUTE_LAYER2`) 에 입력하면 L1728 에서 즉시 **`KeyError: 'se_gids'`** 로 크래시한다. 실제 `init_st` 에는 다음 6개 키가 모두 존재하지 않는다:
     - `init_st["se_gids"]` (L1728, L1739, L1766) → 정본 키: `init_st["se_gid_pts"]`
     - `init_st.get("am_gids")` / `init_st["am_gids"]` (L1740, L1764, L1772) → 정본 키: `init_st["am_gid_pts"]`
     - `init_st["am_centers_init_um"]` (L1743) → 정본 키: `init_st["pack"]["am_centers_um"]`
     - `init_st["am_centers_box"]` (L1754) → 정본 키: `init_st["am_c_box_init"]`
     - `init_st["am_radii_box"]` (L1755) → 정본 키: `init_st["am_r_box"]`
     - `init_st.get("am_pts_box")` / `init_st["am_pts_box"]` (L1763, L1772) → 정본 슬라이스: `init_st["pts_all"][:init_st["n_pts_am"]]`
     - `test_suyoung_3d_wave1f.py` 가 `compute_layer2_from_npz()` 를 단 한 번도 호출하지 않아 `8/8 OK` 를 그대로 통과했다.
  2. **주기 경계 AM grain ID 오배정 (`P1-01b`)**: `_rasterize_am_gids_to_vox()` L1676–1678 은 비주기 산술평균 `np.mean(pts[gids == g], axis=0)` 과 비주기 거리 `np.sum((ctrs - m_xyz[row_idx]) ** 2, axis=1)` 로 미히트 AM 복셀에 `gid` 를 배정한다. 실제 등록 시드 `101 / 202 / 303` (`lab20261014`, 16 AM 구) 은 모두 **`wrap_x = 5`, `wrap_y = 4 / 5 / 3`** 개의 AM 구가 주기 경계를 가로지르며, 경계 걸친 AM 구 0 (`x = 0.025, 0.925`) 과 중앙 구 1 (`x = 0.525`) 반례에서 미히트 복셀 `(19, 10, 5)` (`x = 0.975`) 이 `gid = 0` 대신 **`gid = 1`** 로 오배정돼 `exclude_am_am=True` 가 단일 구 내부에 가짜 AM–AM 경계를 생성하고 `C_end_0`/`C_seed_0`/`delta_C` 를 왜곡한다.
- **재현 명령**: `python docs/reviews/agy_w1f_tools2_evidence_20261209/verify_w1f_tools2.py` (Section 5 `P1_01A_LAYER2_FROM_NPZ_CRASH`, `P1_01B_RASTERIZE_WRAP_BUG`, `PACK_SEED_101/202/303`).
- **기대값 vs 실제값**:
  - 기대값: `compute_layer2_from_npz` 가 실 생산자 `.npz` + 영수증에서 `rc = 0, status = "OK"` 및 `C_end_0/C_seed_0/delta_C` 산출; 래핑 복셀 `(19,10,5)` → `gid = 0`.
  - 실제값: `KeyError:'se_gids'` (부재 키 6종); 래핑 복셀 `(19,10,5)` → `gid = 1`.
- **해소 조건**: (a) `compute_layer2_from_npz` 의 6개 키를 정본 `init_st` 키(`se_gid_pts`, `am_gid_pts`, `pack["am_centers_um"]`, `am_c_box_init`, `am_r_box`, `pts_all[:n_pts_am]`)로 교정, (b) `_rasterize_am_gids_to_vox` 의 중심 계산과 거리 비교를 주기 `x, y` 최소상 규약(예: 생산자 `bm.mic_delta_xy` 또는 원형 평균 `atan2(sin, cos)` + 주기 거리, `am_centers_box` 직접 활용 가능)으로 수정, (c) 실제 `bm.prepare_shifted_3way_initial_state` + `bm.save_benchmark_state_npz` + `compute_layer2_from_npz` (주기 래핑 AM 포함) 결합 단위 시험 추가.

#### `W1F-TOOLS2-P1-02` (`evaluate_w1f_qs()` L893 이 `ke_sliding_mixed_flag` 를 KE 감소비 `< 3.0` 대신 속도 지수 `log2(ratio) < 3.0` 으로 판정 → 모든 이상적 `KE ∝ v²` 짝을 거짓 미끄러짐 섞임 표지) `[직접 재현 · 원자료 대조]`
- **위치**: `scripts/suyoung_3d_wave1f.py` L886–893 vs 상류 정본 `scripts/suyoung_3d_wave1e.py` L128, L825–827 및 `preregistration.md` L132.
- **반례**:
  - 상류 Wave 1E(`suyoung_3d_wave1e.py` L128/L827) 는 `ke_sliding_ratio = "3.0"`, `sliding = bool(ke_ratio < 3.0)` 으로 **KE 감소비**가 `3.0` 미만(즉 속도 지수 `log2(3) ≈ 1.585` 미만)일 때만 미끄러짐 섞임을 표지한다(속도를 절반으로 줄였을 때 순수 관성 스케일링 `KE ∝ v²` 의 이론 감소비가 `4.0`, 지수가 `2.0` 이기 때문).
  - 반면 `suyoung_3d_wave1f.py` L893 은 `sliding_flag = bool((ke_am_exp is not None and ke_am_exp < 3.0) or (ke_se_exp is not None and ke_se_exp < 3.0))` 로 **지수**를 `3.0` 과 비교해 `ratio >= 2³ = 8.0` (`KE ∝ v³` 이상!) 이 아니면 무조건 `True` 를 낸다.
  - `test_suyoung_3d_wave1f.py` `test_04` 의 자체 이상적 `v²` 짝(`arm1 = 4.0e-5`, `arm2 = 1.0e-5`, `ke_am_reduction_ratio = 4.0`, `ke_am_speed_exponent = 2.0`)을 `evaluate_w1f_qs(a1, a2)` 에 넣어도 `ke_sliding_mixed_flag = True` 가 반환된다.
- **재현 명령**: `python docs/reviews/agy_w1f_tools2_evidence_20261209/verify_w1f_tools2.py` (Section 3 `P1_02_KE_SLIDING_FLAG_BUG`).
- **기대값 vs 실제값**:
  - 기대값: `ke_am_reduction_ratio = 4.0000`, `ke_am_speed_exponent = 2.0000` → **`ke_sliding_mixed_flag = False`** (`ke_am_ratio < 3.0` / `ke_se_ratio < 3.0` 기준).
  - 실제값: **`ke_sliding_mixed_flag = True`**.
- **해소 조건**: L893 을 `ke_am_ratio < 3.0` / `ke_se_ratio < 3.0` 으로 수정하고, 단위 시험에서 `ratio = 4.0 (v²)` → `False`, `ratio = 2.5 (< 3.0)` → `True` 양쪽 경계를 단언.

---

### 3-2. 새 `P2` (2건 — 알려진 한계 및 보강 권고)

#### `W1F-TOOLS2-P2-01` (`evaluate_w1f_grid_shift()` · `evaluate_w1f_qs()` 의 팔 이름/역할 바인딩 및 `arm7_6c` 검증 누락) `[직접 재현]`
- **위치**: `scripts/suyoung_3d_wave1f.py` L824–834, L937–953, L1001.
- **반례**:
  - `evaluate_w1f_grid_shift(a1, a1, a1)` (동일 8c 영수증 3중복 전달) → **`mechanical_verdict = "GO", transport_verdict = "GO", tech_reasons = []`**.
  - `evaluate_w1f_qs(arm8_mu00, arm2_mu25)` (무마찰 Arm ⑧ 을 Arm ① 자리에 대입) → **`mechanical_verdict = "GO", transport_verdict = "GO", tech_reasons = []`**.
  - `evaluate_w1f_grid_shift(a1, a3, a4, arm7_6c=a7_TEST_ONLY)` (`label="TEST_ONLY_FAKE"` 인 Arm ⑦ 전달) → `validate_w1f_arm_receipt(arm7_6c)` 미호출로 그대로 `report_only_6c_R` 계산 및 `GO`.
- **재현 명령**: `verify_w1f_tools2.py` Section 3 `P2_01_ROLE_BINDING`.
- **권고**: `evaluate_w1f_qs` 는 `arm1["name"] == "w1f_m3_mu25_v0025_8c_s101"` · `arm2["name"] == "w1f_m3_mu25_v00125_8c_s101"`, `evaluate_w1f_grid_shift` 는 `arm1_8c / arm3_10c / arm4_shxy` 기대 이름 3종 일치 및 선택 `arm7_6c` 의 이름·`validate_w1f_arm_receipt` 검사를 추가.

#### `W1F-TOOLS2-P2-02` (`_compute_q1_coarea_binary` 의 `T7` `(1,1,0)` `−3.33%` 경계 오차 및 `T2` 곡면 구 `h`-사다리 비단조성 `+10.91% → +5.29% → +6.52%`) `[직접 재현 · 추론]`
- **위치**: `scripts/suyoung_3d_wave1f.py` L1435–1477.
- **관측**: `T7` 평면 `(0,0,1)` `64.0000 (+0.0000%)` 및 `(1,1,1)` `219.1044 (−0.1972%)` 은 매우 정확하나, 비주기 `(1,1,0)` (`16×16×8`) 은 `143.5427` vs `148.4924` (`−3.3333%`), 구면 `R = 3.0` (`10³` 격자 `N = 12 → 24 → 36`) 은 **`+10.91% → +5.29% → +6.52%`** 로 이진 `{0, 1}` 장의 Q1 유한차분 coarea 고유의 `~5–6%` 곡면 점근 편차를 보인다(`test_07` 은 `N=12, 24` 두 점만 비교). `contact_area_role = "diagnostic_only"`, `contact_area_gated = False` 범위에서 알려진 정량 한계로 명시한다.
- **재현 명령**: `verify_w1f_tools2.py` Section 5 `T7_COAREA`, `T2_SPHERE_P2_02`.

---

### 3-3. 새 `P3` (1건 — 경미 보강)

#### `W1F-TOOLS2-P3-01` (CLI `EVAL_W1F_*` 의 `.npz` 바닥 투과 교차검증 인자 부재 및 `run_tau2_geom16_from_npz` 비관통 `C1R` 상태 표기) `[원자료 대조]`
- **위치**: `scripts/suyoung_3d_wave1f.py` L1393–1401, L1816–1843.
- **내용**: CLI `EVAL_W1F_QS/GRID_SHIFT/SEEDS` 는 영수증 JSON 경로만 받아 `validate_w1f_arm_receipt` 에 `npz_z_after_load`/`npz_z_min_box`/`npz_path` 를 넘기지 못한다(라이브러리 직접 호출 시에는 지원). 또한 `run_tau2_geom16_from_npz(..., run_c1r=True)` 에서 비관통 상태일 때 `agg["status"]` 는 `SCIENTIFIC_HOLD` 인데 `c1r_roll["status"]` 는 `TECH_ERROR` 로 기록된다(비관통과 미수렴 분리 표기 권고).

---

## 4. 좁은 재확인 항목 `R1–R8` 별 답

| 항목 | 판정 | 핵심 검증 근거 |
|---|---|---|
| **R1** (`W1F-TOOLS-P1-01`) | **PASS (닫힘)** | `build_arm_cli_args()` 9팔 전부가 실제 `suyoung_3d_am_benchmark.py` `RUN_3WAY` `argparse` + `validate_bc_modes`/`validate_lid_control` 을 `rc = 0` (`--lx/--ly/--lz/--cells`) 으로 통과하고 `run_wave1f_ibb.sh` 9팔과 인자 차이 `0` 건 확인 `[직접 재현]`. |
| **R2** (`W1F-TOOLS-P1-02` · `P2-01`) | **PASS (닫힘)** | 바닥 차감 높이, `box_um`, `dx_um`, 중첩 `voxel_load.se_grain_ids_valid`, `vox_grid[2]*dx_um`, `trace[hold_servo]` 기반 `w_ext_hold_over_load = 0.026844` 수락(`errs=[]`), 실제 Wave 1E 영수증(Arm ⓪) `errs=[]`, `trace=[]`·미바인딩 인자 9종 변조 거부, 재접촉 규칙 `(나)` (`RECONTACT_ONLY_INCOMPLETE` → `UNLOAD_RECONTACT_HOLD`) 정확 판정 확인 `[직접 재현]`. |
| **R3** (`W1F-TOOLS-P1-03`) | **PASS (닫힘)** | `aggregate_tau2_geom16()` 이 실제 정본 키 `sigma_se_rel_fv` 를 읽고, 실제 `bm.compute_voxel_metrics_and_tau2()` 출력 및 `run_tau2_geom16_from_npz(..., run_c1r=True)` 가 16오프셋 `OK` (`diff = 0.00e+00`) 및 `C1R = EXACT` 산출 확인 `[직접 재현]`. |
| **R4** (`W1F-TOOLS-P1-04` · `P3-01`) | **PASS (단위 커널 닫힘 · `.npz` 래퍼 `P1-01` 별도 HOLD)** | `SID_AM_P = 2`, `SID_SE = 6` 일치, `periodic_xy=False` x/z 단일 접촉(`x:[1,0,0]`, `C=1/6`, `z:[0,0,1]`) 정확, `T7` `(0,0,1)` `64.0000` · `(1,1,0)` `−3.33%` · `(1,1,1)` `−0.1972%` (`< 0.2%`) · `T2` (`N=12/24/36`, `P2-02`) · 3변이 · `verify_layer2_seed_guard(z_floor_box=None)` → `rc=2 REFUSED` 통과 확인. 단 실제 `.npz` 호출 래퍼 `compute_layer2_from_npz` / `_rasterize_am_gids_to_vox` 는 **`W1F-TOOLS2-P1-01`** 으로 `R6` 에서 HOLD `[직접 재현]`. |
| **R5** (`W1F-TOOLS-P1-05`) | **PASS (닫힘)** | `run_wave1f_ibb.sh` · `w1f_ibb.sh` · `w1f_ibb_block.txt` 의 `--qos=rtx3090-5`, `--gres=gpu:rtx3090:3`, `--cpus-per-task=60`, `--time=24:00:00`, 3-GPU LPT 레인, `cd "$RUN"`, `--confirm-first-author-go`, `U10_UNIT`, `rc=1` 계속 진행, `done`/`partial/`, `w1f_code_76d0cf3a7.tgz` 생성·해제·3/3 sha256, `SHA256SUMS`, 로그 `$HOME/$USER` 가림(`leaks = 0`), Wave 1E 실측 기반 `max_load_steps = 480,000` 여유(`1.51×`) 및 독립 fake-Slurm 7단계 전량 통과 `[직접 재현 · 원자료 대조]`. |
| **R6** (`P2-02` · `P2-03` · `P2-04` · `P3-02`) | **부분 (HOLD · `P1-01`, `P1-02`)** | `analyze_lid_spikes_split` 경계 보존(`3 == 1+1+1`, `P2-03`), `W1ES0-P201` 16진수 64자·`recompute_derived` 의무화(`P2-04`), `preregistration.md` L3/L115/L129/L241 정합(`P3-02`), `EVAL_W1F_GRID_SHIFT`/`EVAL_W1F_SEEDS` 기본 틀은 닫힘. 그러나 **`compute_layer2_from_npz` 6키 `KeyError` 크래시 + `_rasterize_am_gids_to_vox` 주기 래핑 오배정 (`W1F-TOOLS2-P1-01`)** 및 **`EVAL_W1F_QS` `ke_sliding_mixed_flag` 지수 `< 3.0` 오비교 (`W1F-TOOLS2-P1-02`)** 로 미해소 (`P2-01` 역할 바인딩 보강도 권고) `[직접 재현]`. |
| **R7** (격리 · 비회귀) | **PASS (닫힘)** | 잠긴 생산자 3파일, Wave 1E 7파일, 공유 기록 3종 변경 **0 줄** + 4개 시험 모음(`8/8 + 6/6 + 9/9 + 6/6 [4 skip]`, `-W default` 경고 0) 통과 `[직접 재현 · 원자료 대조]`. |
| **R8** (판정) | **`HOLD` (`ibb` 블록 `P1=0` · 사후 도구 `P1=2`)** | `suyoung_3d_wave1f.py` `W1F-TOOLS2-P1-01` · `P1-02` 해소 전까지 Wave 1F 도구 고정 보류 (`ibb` 3-GPU LPT 블록은 `P1 = 0` 건전) `[직접 재현]`. |

---

## 5. 앞 회차 (`W1F-TOOLS-1209`) 11개 항목별 닫힘 대조

| 앞 회차 항목 | 상태 | 검증 근거 |
|---|---|---|
| `W1F-TOOLS-P1-01` (CLI 4인자 불일치) | **닫힘** | `build_arm_cli_args()` 9/9 `bm.main()` `rc=0` · `run_wave1f_ibb.sh` 와 `kw_diffs=0` `[직접 재현]` |
| `W1F-TOOLS-P1-02` (실 영수증 스키마 불일치) | **닫힘** | 바닥 차감 높이·중첩 `voxel_load.se_grain_ids_valid`·`w_ext_hold_over_load` 산출·실 W1E Arm 0 `errs=[]` `[직접 재현]` |
| `W1F-TOOLS-P1-03` (`tau2_geom16` 키 불일치) | **닫힘** | `sigma_se_rel_fv` 정본 키 + 실 `bm.compute_voxel_metrics_and_tau2()` & `C1R=EXACT` `[직접 재현]` |
| `W1F-TOOLS-P1-04` (계층 2 `SID_SE=6` · 비주기 축 · `T7`) | **닫힘** | `SID_AM_P=2, SID_SE=6` · x/z 비주기 축 정확 · `T7` `(001)/(110)/(111)` coarea 통과 (`P2-02` 한계 병기) `[직접 재현]` |
| `W1F-TOOLS-P1-05` (`ibb` 3-GPU LPT 블록) | **닫힘** | 3-GPU LPT · `--qos=rtx3090-5` · `24h` · `rc=1` 계속 · `done`/`partial/` · 코드 묶음 · 가림 · fake-Slurm 7/7 통과 `[직접 재현]` |
| `W1F-TOOLS-P2-01` (인자 바인딩 · `trace=[]` · 재접촉 `(나)`) | **닫힘** | 9종 변조 거부 + 재접촉 `(나)` `UNLOAD_RECONTACT_HOLD` 확인 `[직접 재현]` |
| `W1F-TOOLS-P2-02` (평가기 · `.npz` 파이프라인) | **부분 (새 `P1-01`, `P1-02`)** | `run_tau2_geom16_from_npz` · `GRID_SHIFT` · `SEEDS` 구현 완료; **`compute_layer2_from_npz` 6키 크래시 (`P1-01`)** 및 **`EVAL_W1F_QS` `ke_sliding_mixed_flag` (`P1-02`)** 미해소 (`P2-01` 병기) `[직접 재현]` |
| `W1F-TOOLS-P2-03` (스파이크 경계 2전이 유실) | **닫힘** | `all_load = 3 == 1 + 1 + 1` 경계 보존 확인 `[직접 재현]` |
| `W1F-TOOLS-P2-04` (`W1ES0-P201` 보강 · fake-Slurm 시험) | **닫힘** | `recompute_derived=None` 및 비16진수 `"z"*64` `rc=2` 거부 + `test_08` fake-Slurm 구현 `[직접 재현]` |
| `W1F-TOOLS-P3-01` (`T2` · 씨앗 변이 · `z_floor_box=None`) | **닫힘** | `test_07` 에 `T2` · 3변이 반영 및 `verify_layer2_seed_guard(z_floor_box=None)` → `rc=2 REFUSED` `[직접 재현]` |
| `W1F-TOOLS-P3-02` (`preregistration.md` L3/L115/L129/L241) | **닫힘** | 4곳 모두 정합 확인 (`PREREG_ALIGN 4/4 True`) `[원자료 대조]` |

---

## 6. 값 열람 범위 · 실행 명령 · 증거 해시

- **값 열람 범위**:
  - **열람·실행함**: `AGY_HANDOFF-1209_practice_06.zip` 46패치 diff, 요청서 `docs/reviews/agy_w1f_tools2_request_20261209.md`, 본인 앞 판정문 `docs/reviews/agy_review_w1f_tools_20261209.md`, 대상 7파일(`suyoung_3d_wave1f.py`, `make_suyoung_3d_wave1f_ibb_block.py`, `test_suyoung_3d_wave1f.py`, `run_wave1f_ibb.sh`, `w1f_ibb.sh`, `w1f_ibb_block.txt`, `preregistration.md`), 잠긴 생산자 `scripts/suyoung_3d_am_benchmark.py` (읽기·단위 결합만), 상류 공개 `scripts/suyoung_3d_wave1e.py` (KE `< 3.0` 원 규칙 대조), 기존 공개 Wave 1E `docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/out/w1e_*.json` (`steps_load` 상한 및 Arm ⓪ 스키마 대조용), 기존 CPU 점검 `w1f_v2_lid_servo_cpu_check_20261209.json`.
  - **열람·실행 안 함**: GPU 본 런 **0 건**, `ibb`/`kgy`/`gabia`/`hit2` 원격 접속 **0 건**, `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 값, 타 리뷰어 판정문 일체 **미열람**.
- **실행 명령** (스레드 6변수 = 1 · 로컬 CPU 전용):
  1. 4개 시험 모음 (`-W default`): `python -W default -m unittest -v scripts/test_suyoung_3d_{wave1f,lid_servo_v2,lid_ramp,bc_fix}.py` (`8/8 + 6/6 + 9/9 + 6/6 [4 skip]`, 경고 `0`).
  2. 시험 먼저 (`87b47c14d`) 확인: `git archive 87b47c14d` 추출 후 `unittest` → `FAILED (failures=7, errors=1)`.
  3. 결정론적 독립 검증 2회 연속 실행 (`RUN1 == RUN2` 바이트 완전 일치): `python docs/reviews/agy_w1f_tools2_evidence_20261209/verify_w1f_tools2.py`.
- **증거 파일 (`docs/reviews/agy_w1f_tools2_evidence_20261209/`)**:
  - `verify_w1f_tools2.py` (`30,025 B`): sha256 3939fd3bd278055d06bdf0dd6a52781321f74d36b4fb41556c7fd35f93561668
  - `verify_w1f_tools2_output.txt` (`4,304 B`, 2회 실행 바이트 일치): sha256 fd5520e1c691a4cadaaffe6d5ea2cba3cf939676f643f53110e4043b6bb7a179
  - `w1f_tools2_tests_and_iso_record.txt` (`3,260 B`): sha256 80794640ae9df70a55db18d44f6f1bdb1c5f43b28c50439385247bf4007ba57c
