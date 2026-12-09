[AGY 독립 리뷰] W1F-TOOLS-1209 — HOLD
요청: docs/reviews/agy_w1f_tools_request_20261209.md
독립성 한정: 실무 = agy 실무 창 (agy/handoff-1209 · AGY_HANDOFF-1209_practice_04.zip) · 반박 = agy 반박 창 (같은 앱 · 다른 창 · Antigravity 표지 · Codex verified 아님 · 원장 표지 agy)

---

## 0. 결론 및 범위

- **최종 판정**: **`HOLD`** (**새 `P1 = 5`, `P2 = 4`, `P3 = 2`** · 추론 강도 `xhigh` · GPU 생산 런 **0 건** · 원격 접속 **0 건**).
- **범위 분리**:
  - **건전 확인 범위**: 잠긴 생산자 3파일(`scripts/suyoung_3d_am_benchmark.py` sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de · `suyoung_3d_stage4_dev.py` · `additives.py`) 및 Wave 1E 도구 7파일의 **변경 0줄 격리**, `W1ES0-P301` LF 원자적 쓰기(`CR = 0`), `W1ES0-P201` 6종 변조 기본 거부 틀, `T1` 구면 cap 해석식(`diff = 3.73e-17`) · `C1R` 굴림 판정식, `preregistration.md` v2 핵심 문안 정합은 확인됐다 `[직접 재현 · 원자료 대조]`.
  - **`HOLD` 범위 (Wave 1F 도구 고정 및 `ibb` GPU 발사 GO 진입 전면 보류)**: `scripts/suyoung_3d_wave1f.py` 와 `scripts/make_suyoung_3d_wave1f_ibb_block.py` (`w1f_ibb_block.txt`) 가 실제 잠긴 생산자(`76d0cf3a...`)와 **CLI 인자 · 영수증 스키마 · `compute_voxel_metrics_and_tau2` 출력 키 · `SID_SE` 복셀 상 코드 · `ibb` Slurm 정책** 5개 층위에서 전부 어긋나며, 현 상태 그대로 `ibb` 에 올리면 **9팔 전원 0걸음 `argparse` 크래시(`P1-01`)**, 설령 CLI 를 고쳐 돌려도 **모든 실제 생산자 영수증이 `TECH_ERROR` (`P1-02`) 및 `tau2_geom16 = None` (`P1-03`)**, **계층 2 피복·계면 `0.0 / None` (`P1-04`)**, **Slurm 12h 시간초과·재접촉 중도 중단(`P1-05`)** 으로 직결된다 `[직접 재현]`.
- **공통 근본 원인**: `scripts/test_suyoung_3d_wave1f.py` 가 실제 생산자 `suyoung_3d_am_benchmark.py` 의 `argparse` · `RUN_3WAY` 영수증 · `compute_voxel_metrics_and_tau2` 키 · `SID_SE = 6` 과 한 번도 결합 시험을 하지 않고, 도구 작성자가 임의로 만든 `_synthetic_w1f_arm_receipt()` 와 임의 상 코드(`SE = 1`)만 대조해 5건의 치명적 불일치가 단위 시험(`7/7 OK`)을 전부 통과했다 `[원자료 대조]`.
- **HOLD 해제 조건**:
  1. `P1-01..05` 5건 전부 수정(생산자 `76d0cf3a...` 무변경 유지 · `suyoung_3d_wave1f.py` 및 `make_suyoung_3d_wave1f_ibb_block.py` 만 수정).
  2. 단위 시험을 실제 `suyoung_3d_am_benchmark.py` 의 `argparse` 파서, 실제 `RUN_3WAY` 영수증 스키마(바닥 차감 `z_lid_um` · 중첩 `voxel_load.se_grain_ids_valid` · `box_um` · `sigma_se_rel_fv`), 실제 `bm.SID_AM_P = 2` / `bm.SID_SE = 6`, 및 fake-Slurm `check`/`start`/`resume`/재접촉 `rc=1` 계속 진행까지 결합 검증.
  3. `P2-01..04` (`validate_w1f_arm_receipt` 역할 바인딩, `EVAL_W1F_GRID_SHIFT`/`EVAL_W1F_SEEDS`/16오프셋 `.npz`·계층 2 `.npz` 실구동 파이프라인, 스파이크 경계 2전이 보존, `W1ES0-P201` 보강) 반영 뒤 재반박 통과 및 1저자 GPU 발사 GO.

---

## 1. 리뷰 핀 · 대상 파일 해시 · 격리 · 시험 먼저 이력

- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` 의 `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` + `AGY_HANDOFF-1209_practice_04.zip` (`1,629,978 B`, sha256 60ba2c250b0c919a2997b5931e556de81d761a8b41197044f3b905c9a38276da, `SHA256SUMS.txt` 118/118, `PATCH_IDS.txt` 전·후 `stable patch-id` 35/35, `files/` 81/81 바이트 일치) → 리뷰 핀 `b608b7df16127075f5aecdb6e16e5bdd2dc10cf1` (`agy/review-w1f_tools-1209`) `[원자료 대조]`.
- **대상 5파일 + 생산자 3파일 + 요청서 고정 해시 및 위생 (`CR=0, bt64=0, 사적경로=0`)** `[직접 재현]`:
  - `scripts/suyoung_3d_wave1f.py` (`41,267 B`): sha256 b5392fdf25817546c86b33ee4aa4690841bed442962191d4022d7f1b8aa63970 (요청서 일치)
  - `scripts/make_suyoung_3d_wave1f_ibb_block.py` (`10,224 B`): sha256 79d549f8df6a8c729ec447e8c752e7720c061dd37b117a28df7ba5b1ad26d02d (요청서 일치)
  - `scripts/test_suyoung_3d_wave1f.py` (`22,207 B`): sha256 2aae1e7d900d73c70260cd3d3c01b4cdd09d0811a5bb93858a95b3354471ca07 (요청서 일치)
  - `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb_block.txt` (`70,071 B`, md5 23823ed861d0e2f221dc94bc356de303): sha256 e33d1e40af977f3f6e4a39e543618d57247bde06a53dcb86d257067498a342c8 (요청서 일치)
  - `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md` (`38,200 B`): sha256 b4216342294c1607b73fb4f26a9b64c9a370e664be1861627069f446c9ff6e4d (요청서 일치)
  - `docs/reviews/agy_w1f_tools_request_20261209.md` (`4,014 B`): sha256 1b69edd67f8151e0b61e6b7fff16a1069fe86b887e044d0fdb6c4b6c425e30ae
  - 잠긴 생산자 3파일 무변경 확인: `scripts/suyoung_3d_am_benchmark.py` (`275,790 B`, sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de) · `scripts/suyoung_3d_stage4_dev.py` (`90,037 B`, sha256 3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22) · `scripts/additives.py` (`104,659 B`, sha256 e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a).
  - `afd05b631..HEAD` 변경 0줄 확인: `suyoung_3d_stage4_dev.py`, `additives.py`, `mpm3d_compaction.py`, `suyoung_3d_wave1e.py`, `suyoung_3d_wave1e_stage0.py`, `make_suyoung_3d_wave1e_stage0_blocks.py`, `make_suyoung_3d_wave1e_ibb_block.py`.
- **시험 먼저(tests-first) 이력 및 단위 시험** `[직접 재현]`:
  - 구현 직전 커밋(`80d947138`) 클린 희소 복제 실행 → `Ran 7 tests`, **`FAILED (errors=7)`** (요청서 *"구현 전 7/7 오류"* 일치).
  - HEAD 실행(`-W default`, 6 스레드 환경변수 `= 1`): `test_suyoung_3d_wave1f.py` **`7/7 OK`**, `test_suyoung_3d_lid_servo_v2.py` **`6/6 OK`**, `test_suyoung_3d_lid_ramp.py` **`9/9 OK`**, `test_suyoung_3d_bc_fix.py` **`10 ran (6 OK, 4 skipped)`** (전원 경고 **0**). `make_suyoung_3d_wave1f_ibb_block.py --check` `rc=0`, `bash -n w1f_ibb_block.txt` `rc=0`.

---

## 2. 독립 숫자 교차검증 표

| 칸 (항목) | 실무 보고 / 명세 기대값 | 독립 재현 값 | 차이 | 허용폭 | 판정 | 근거 표지 |
|---|---:|---:|---:|---:|---|---|
| `w1f_ibb_block.txt` 크기 · md5 · 린트 (`!`/TAB/CR/`bash -n`) | `70,071 B`, `23823ed8…`, `0/0/0/rc=0` | `70,071 B`, `23823ed8…`, `0/0/0/rc=0` | 0 | 0 | **일치** | 직접 재현 |
| `W1ES0-P201` #1–#6 변조 반례 (`recompute_derived` 전달 시) | `6/6` (세부 `9/9`) `rc=2 REFUSED` | `9/9` `rc=2 REFUSED` (단 비16진수·미전달 시 `rc=0`, `P2-04`) | 0 (`9/9`) | 0 | **부분 일치** | 직접 재현 |
| `T1` 구면 cap (`r_am=3.0, r_se=0.5, d=3.2`) | 해석값 `0.00546875` | `0.005468750000000` (`|diff|=3.73e-17`) | `3.73e-17` | `< 1e-14` | **일치** | 직접 재현 |
| `C1R` 굴림 판정 (`Δτ²=0`, `2e-6`, `3e-6` @ `τ²=2.5`) | `EXACT` / `WITHIN_TOL` / `TECH_ERROR` | `EXACT` / `WITHIN_TOL (8e-7)` / `TECH_ERROR (1.2e-6)` | 0 | `tol=1e-6` | **일치** | 직접 재현 |
| **`build_arm_cli_args` → 실제 생산자 `RUN_3WAY` 파싱 (`P1-01`)** | 9/9 팔 정상 파싱 (`rc != 2`) | **9/9 팔 `rc=2` (`unrecognized arguments: --lx-um/--ly-um/--lz-um/--cells-per-d-se`)** | **9/9 실패** | 0 실패 | **불일치 (P1)** | 직접 재현 |
| **실제 생산자 `w1f_route_ii_bc_v2` 영수증 → `validate_w1f_arm_receipt` (`P1-02`)** | `0` 오류 (`errs=[]`), `w_ext_hold_over_load` 산출 | **`4` 오류** (`se_grain_ids_invalid` + 높이 3건 `+0.500000 µm` 어긋남), `w_ext_hold_over_load = None` | **`+0.500 µm` (`5000×` tol)** | `≤ 1e-4 µm` | **불일치 (P1)** | 직접 재현 |
| **실제 `compute_voxel_metrics_and_tau2` 16건 → `aggregate_tau2_geom16` (`P1-03`)** | `status="OK"`, `n_percolating=16`, `tau2=2.50` | **`status="SCIENTIFIC_HOLD"`, `n_percolating=0`, `tau2=None`** (`sigma_se_rel_fv` vs `sigma_rel`) | **16/16 탈락** | 0 탈락 | **불일치 (P1)** | 직접 재현 |
| **실제 `sid_vox_load` (`SID_AM_P=2`, `SID_SE=6`) → 계층 2 (`P1-04a`)** | `am_se_cnt=1`, `C_end_0=1/6`, `se_se_pairs=1` | **`am_se_cnt=0`, `C_end_0=0.0`, `se_se_pairs=None`** (하드코딩 `SE==1`) | **−100%** | 0 | **불일치 (P1)** | 직접 재현 |
| **계층 2 `periodic_xy=False` 내부 x/z 접촉 (`P1-04b`)** | x접촉 `1`, z접촉 `1 ([0,0,1])` | **x접촉 `0`, z접촉 `3 ([1,1,1])`** (z축 3회 중복) | `−1` / `+2` | 0 | **불일치 (P1)** | 직접 재현 |
| **계층 2 `T7` 평면 `(0,0,1)` 슬랩 `area_coarea` (`P1-04c`)** | `64.0000` (`raw = 64.0`) | **`42.6667`** (고정 `2/3 × raw`) | **−33.3%** | `0%` (평면) | **불일치 (P1)** | 직접 재현 |
| **신규 `$HOME` 에 `w1f_ibb_block.txt` 붙여넣기 실행 (`P1-05`)** | 3 GPU LPT · `--qos=rtx3090-5` · 생산자 적재 경로 | **`CHECK_STOP failures=4`** (`producer sha256 mismatch`), `--qos` 부재, 1 GPU `12h`, `check=True` | 실행 불가 | 실행 가능 | **불일치 (P1)** | 직접 재현 |
| `analyze_lid_spikes_split` 3스파이크(경계 2건 포함) (`P2-03`) | `all = 3`, `s1+s2_tr+s2_st = 3` | **`all = 3`, `s1+s2_tr+s2_st = 1`** (경계 2건 유실) | `−2` 건 | 0 건 | **불일치 (P2)** | 직접 재현 |

---

## 3. 새 `P1` · `P2` · `P3` 목록

### 3-1. 새 `P1` (5건 — 도구 고정 및 `ibb` GPU 발사 **HOLD** 사유)

#### `W1F-TOOLS-P1-01` (`build_arm_cli_args()` 가 생산자에 없는 CLI 인자 4종을 생성 → 9/9 팔 0걸음 `rc=2` 크래시) `[직접 재현]`
- **위치**: `scripts/suyoung_3d_wave1f.py` L186–191 (`--lx-um`, `--ly-um`, `--lz-um`, `--cells-per-d-se`) vs `scripts/suyoung_3d_am_benchmark.py` L5366–5373 (`--lx`, `--ly`, `--lz`, `--cells`), 호출처 `scripts/make_suyoung_3d_wave1f_ibb_block.py` L162 (`w1f_ibb_block.txt` L137).
- **반례**: `w1f.build_arm_cli_args(arm_name, ...)` 출력을 실제 `scripts/suyoung_3d_am_benchmark.py` 에 넘기면 9개 등록 팔(⓪–⑧) 전원이 Taichi 초기화조차 들어가기 전에 `argparse` 오류(`rc = 2`)로 즉시 중단된다.
- **재현 명령**: `python docs/reviews/agy_w1f_tools_evidence_20261209/verify_w1f_tools.py` (`P1_01_CLI_UNRECOGNIZED_ARGS`).
- **기대값 vs 실제값**:
  - 기대값: 9/9 팔이 `suyoung_3d_am_benchmark.py RUN_3WAY` 의 `argparse` 를 오류 없이 통과.
  - 실제값: 9/9 팔 `rc = 2`, `suyoung_3d_am_benchmark.py: error: unrecognized arguments: --lx-um 20.0 --ly-um 20.0 --lz-um 18.0 --cells-per-d-se 8`.
- **해소 조건**: `--lx`, `--ly`, `--lz`, `--cells` 로 수정하고, 단위 시험에서 `build_arm_cli_args()` 9팔 전부를 실제 `suyoung_3d_am_benchmark.py` 파서에 직접 파싱 검증.

#### `W1F-TOOLS-P1-02` (`check_two_stage_servo_heights` 및 `validate_w1f_arm_receipt` 가 실제 생산자 `w1f_route_ii_bc_v2` 영수증을 100% `TECH_ERROR` 로 거부 + `W1FV2-P2-03` QC 영구 `None`) `[직접 재현 · 원자료 대조]`
- **위치**: `scripts/suyoung_3d_wave1f.py` L322–359, L390–391, L461 vs `scripts/suyoung_3d_am_benchmark.py` L1472, L4921, L4977, L5207, L5216, L5220–5221.
- **반례**: 실제 잠긴 생산자(`76d0cf3a...`)는 (1) `trace[load_target].z_lid_um` (L4921), `trace[hold_servo][-1].z_lid_um` (L4977), `z_lid_load_target_um` (L5221) 세 항목을 모두 **바닥면 차감 침대 높이 `(z - z_floor_box) * lx_um`** 로 기록하고, (2) `se_grain_ids_valid` 를 최상위가 아닌 **`receipt["voxel_load"]["se_grain_ids_valid"]`** (L1472) 에 저장하며, (3) `lx_um` 대신 `box_um = [lx, ly, lz]` (L5207), `dx` 대신 `dx_um` (L5216), `voxel_load.z_bed_um` 대신 `voxel_load.vox_grid[2] * dx_um` 및 최상위 `z_bed_load_um` 을 쓰고, (4) `w_ext_hold_servo` 키는 아예 생성하지 않는다. 반면 `suyoung_3d_wave1f.py` 는 `z_floor_box` 를 빼지 않은 `z_at_target_box * lx` · `z_after_load_box * lx` 와 비교해 8c `20 µm` (`z_floor_um = 0.500 µm`) 에서 `tol_um = 1e-4` 의 **5,000배 어긋남**을 일으키고, 최상위 `se_grain_ids_valid` 부재로 4번째 거짓 오류를 내며, `qc["w_ext_hold_over_load"]` 는 영구 `None` 으로 남는다.
- **재현 명령**: `python docs/reviews/agy_w1f_tools_evidence_20261209/verify_w1f_tools.py` (`P1_02_REAL_RECEIPT_REJECTED`).
- **기대값 vs 실제값**:
  - 기대값: 유효한 `w1f_route_ii_bc_v2` 실제 영수증에 `errs = []`, `qc["w_ext_hold_over_load"]` 유한 실수(`trace[hold_servo]` 기반 추정).
  - 실제값: 4건 거짓 오류(`se_grain_ids_invalid`, `target_height_mismatch: 10.700 vs 11.200`, `hold_end_z_lid_mismatch: 10.620 vs 11.120`, `hold_end_trace_mismatch: 10.620 vs 11.120`) + `w_ext_hold_over_load = None`.
- **해소 조건**: (a) `lx = float((receipt.get("box_um") or [20.0])[0])`, `dx = 1.0 / float(receipt["grid"][0])` 사용, (b) `z_tgt_above_um = (z_at_target_box - z_floor_box) * lx`, `z_end_above_um = (z_after_load_box - z_floor_box) * lx` 로 `trace[load_target]`, `trace[hold_servo][-1]`, `z_lid_load_target_um`, `voxel_load["vox_grid"][2] * dx_um` 비교, (c) `se_grain_ids_valid` 를 `receipt["voxel_load"]["se_grain_ids_valid"]` 에서 검사, (d) `w_ext_hold_over_load` 를 `trace[hold_servo]` 의 `p_top_gpa * box_area * (-Δz_lid_box)` 합산으로 계산.

#### `W1F-TOOLS-P1-03` (`aggregate_tau2_geom16()` 이 존재하지 않는 키 `"sigma_rel"` 을 읽어 실제 `compute_voxel_metrics_and_tau2()` 출력 100% 를 비관통 `SCIENTIFIC_HOLD` 처리) `[직접 재현 · 원자료 대조]`
- **위치**: `scripts/suyoung_3d_wave1f.py` L686, L702 (`r.get("sigma_rel", 0.0)`) vs `scripts/suyoung_3d_am_benchmark.py` L1496 (`sigma_se_rel_fv`).
- **반례**: 실제 생산자 `compute_voxel_metrics_and_tau2()` 가 반환하는 딕셔너리의 상대 전도도 키 이름은 **`"sigma_se_rel_fv"`** 이다. `aggregate_tau2_geom16()` 은 `"sigma_rel"` 만 읽어 항상 `0.0` 으로 판정하므로, 16오프셋 전부가 완전히 관통·수렴한 실제 데이터에서도 `n_percolating = 0`, `status = "SCIENTIFIC_HOLD"`, `tau2_geom16 = None` 을 반환해 모든 수송 관문을 거짓 HOLD 시킨다.
- **재현 명령**: `python docs/reviews/agy_w1f_tools_evidence_20261209/verify_w1f_tools.py` (`P1_03_TAU2_KEY_MISMATCH`).
- **기대값 vs 실제값**:
  - 기대값: `status = "OK"`, `n_percolating = 16`, `tau2_geom16 = 2.50`.
  - 실제값: `status = "SCIENTIFIC_HOLD"`, `n_converged = 16`, `n_percolating = 0`, `tau2_geom16 = None`.
- **해소 조건**: 생산자 정본 키 `"sigma_se_rel_fv"` 를 주 키로 읽도록 수정하고, 실제 `bm.compute_voxel_metrics_and_tau2` 출력 딕셔너리를 그대로 통과시키는 결합 단위 시험 추가.

#### `W1F-TOOLS-P1-04` (계층 2 `_extract_am_and_se_faces()` 가 SE 상 코드를 `6` 대신 `1 (SID_AM_S)` 로 하드코딩 + `periodic_xy=False` 에서 z축 3중복 + `T7` 평면 `area_coarea` −33.3% 오차) `[직접 재현 · 원자료 대조]`
- **위치**: `scripts/suyoung_3d_wave1f.py` L757–817, L858–861 vs `scripts/suyoung_3d_am_benchmark.py` L65–68 (`SID_VOID = 0, SID_AM_S = 1, SID_AM_P = 2, SID_SE = 6`).
- **반례 (3중 결함 직접 재현)**:
  1. **상 코드 불일치**: 실제 생산자 `.npz` 의 `sid_vox_load` 는 `SID_AM_P = 2`, **`SID_SE = 6`** (`1` 은 강체 AM 인 `SID_AM_S`!) 을 저장한다. 그러나 `_extract_am_and_se_faces()` 는 `ph == 1` 을 SE 로 하드코딩해, 실제 `full_mpm` 복셀 장을 넣으면 **`has_se = False`, `am_se_face_count = 0`, `C_end_0 = 0.0`, `se_se_pair_count = None`** 으로 모든 피복·계면 수치가 붕괴한다(강체 AM `1` 이 섞이면 AM 을 SE 로 오인!).
  2. **`periodic_xy=False` 축 2 하드코딩**: L780–798 `else:` 분기가 `axis = 0, 1, 2` 모두에 대해 z-슬라이싱(`[:, :, :-1]` / `[:, :, 1:]`)만 수행한다. 따라서 내부 x-접촉 `(3,3,3)↔(4,3,3)` 에서 `am_se_face_count = 0` (기대 `1`), 내부 z-접촉 `(3,3,3)↔(3,3,4)` 에서 `am_se_face_count = 3, dir = [1, 1, 1]` (기대 `1, [0, 0, 1]`) 을 출력한다.
  3. **`T7` 평면 coarea 미구현**: L859 가 `fx, fy, fz` 를 풀고도 쓰지 않고 L861 에서 일괄 `(2/3) * area_raw` 를 반환하므로, 평면 `(0,0,1)` 슬랩(정확 면적 `64.0`)에서 `42.6667` (−33.3% 오차)을 내며 `preregistration.md` §5-2 `T7` (`(1,0,0)/(1,1,0)/(1,1,1)` 계단 보정 검증)을 충족하지 못한다.
- **재현 명령**: `python docs/reviews/agy_w1f_tools_evidence_20261209/verify_w1f_tools.py` (`P1_04A_SID_SE_CODE_MISMATCH`, `P1_04B_NOPER_AXIS_BUG`).
- **해소 조건**: 생산자 상수 `SID_AM_P = 2`, `SID_SE = 6` (`SID_AM_S = 1` 지원 시 명시적 `am_codes`/`se_code` 핀)으로 교체, `periodic_xy=False` 축별 일반 슬라이싱 구현, 평면 `(1,0,0)/(1,1,0)/(1,1,1)` `T7` 법선/coarea 보정(`bm._compute_coarea_contact_metrics` 또는 국소 구배/면 벡터 법선 투영) 구현 및 단위 시험 추가.

#### `W1F-TOOLS-P1-05` (`w1f_ibb_block.txt` / `w1f_job.sh` 가 `ibb` RTX 3090 에서 Wave 1F 9팔을 완주할 수 없는 다중 구조 결함) `[직접 재현 · 원자료 대조]`
- **위치**: `scripts/make_suyoung_3d_wave1f_ibb_block.py` L31–193 및 `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb_block.txt` L7–168 (대조 기준: 실제 성공한 Wave 1E `ibb` 러너 `docs/data/suyoung_3d_wave1e_ibb_20261208/run_wave1e_ibb.sh` · `w1e_ibb.sh` 및 `preregistration.md` L115).
- **반례 (직접 확인된 5개 실행 차단 결함)**:
  1. `do_job` L162 가 `P1-01` 의 깨진 `build_arm_cli_args()` 를 호출 → 0걸음 `rc=2` 크래시.
  2. `#SBATCH --qos=rtx3090-5` 누락 + **단일 GPU (`--gres=gpu:1`, `--cpus-per-task=4`, `--time=12:00:00`)** 로 9팔 전부 직렬 실행: `preregistration.md` L115 가 산정한 고정 높이 기준 총합만 **`25.8–30.9 GPU-h`** (2단 속도 `1.07–1.26×` 반영 시 **`≈ 30–38+ GPU-h` `[추정]`**) 이며 3장 LPT 배치를 약속했으므로, 1 GPU `12h` 는 **약 3–4팔 만에 100% Slurm TIMEOUT** 이다.
  3. `do_job` L162 `subprocess.run(..., check=True)`: `preregistration.md` §3-3 · §6-4 는 반속 팔 ② (`Mach 0.00125`) 등에서 탈압 재접촉(`AM_3WAY_INCOMPLETE`, 생산자 `rc = 1`, 누름 쪽 게이트 유효)이 발생할 수 있음을 명시했다. 그러나 **`check=True`** 때문에 팔 ② 가 `rc = 1` 을 내는 순간 예외로 **잡 전체가 중단돼 팔 ③–⑧ 이 아예 실행되지 않는다** (cf. `run_wave1e_ibb.sh` L17 · L162–172 는 실패/재접촉 시 `done` 표지에 `rc` 만 남기고 다음 팔을 계속 진행).
  4. `do_start` L145 가 `cd "$RUN"` 없이 `sbatch --parsable "$RUN/w1f_job.sh" job` 을 실행하는데 `#SBATCH --output=logs/%x_%j.out` 가 상대 경로여서, `do_check` 안내대로 `$HOME` 에서 실행하면 `$HOME/logs/` 부재로 로그 생성이 실패한다.
  5. 생산자 3파일(`suyoung_3d_am_benchmark.py`, `suyoung_3d_stage4_dev.py`, `additives.py`) 적재/해제 절차가 아예 없어, 새 `$HOME` 에 블록을 붙여넣자마자 `CHECK_STOP failures=4` (`producer or tool sha256 mismatch`) 로 막힌다. 추가로 `W1F_DONE.json` 미생성(죽은 `chk_done`), `U10_UNIT` GPU 점검·`done` 표지·반쪽 출력 `partial/` 격리·`module load cuda/12.1`·`gpu-venv` 버전 핀(`3.10.x / 1.26.4 / 1.7.3`)·`--confirm-first-author-go` 가드·`SHA256SUMS` 생성·로그 `$HOME/$USER` 가림(`w1e_ibb.sh` L297–304)이 모두 빠져 있다.
- **재현 명령**: `python docs/reviews/agy_w1f_tools_evidence_20261209/verify_w1f_tools.py` (`P1_05_IBB_BLOCK`) 및 `w1f_tools_repro_summary.txt` §2.5.
- **해소 조건**: 검증된 `run_wave1e_ibb.sh` / `w1e_ibb.sh` 구조(`--qos=rtx3090-5`, `--gres=gpu:rtx3090:3`, 3-GPU LPT 레인 배치, `--time` 실측 여유 반영, `cd "$RUN" && sbatch`, `U10_UNIT`, `rc=1` 재접촉 계속 진행, `done`/`partial/`, `gpu-venv` 버전 핀, 생산자 tarball 해제·검증, 로그 사적경로 가림)를 Wave 1F 로 이식하고 fake-Slurm 으로 `check`/`start`/`resume`/`rc=1` 을 실제 실행 시험.

---

### 3-2. 새 `P2` (4건 — 알려진 한계 / 발사 전 보강 필수)

#### `W1F-TOOLS-P2-01` (`validate_w1f_arm_receipt()` 의 등록 팔 인자 미바인딩 및 `trace=[]` 공허 통과) `[직접 재현]`
- **위치**: `scripts/suyoung_3d_wave1f.py` L329–350, L366–426.
- **반례**: 팔 ① (`w1f_m3_mu25_v0025_8c_s101`) 영수증에 `mu_am_se = 0.0`, `platen_mach = 0.05`, `seed = 999`, `grid_origin_shift_dx = [0.5, 0.5, 0.0]`, `am_model = "hard_rigid"`, `status = "AM_3WAY_INCOMPLETE"` (`recontact_after_detach = False`), `trace = []` 를 넣어도 `validate_w1f_arm_receipt` 가 **`errs = []` (0 오류)** 로 통과시킨다(`verify_w1f_tools.py` `P2_01_UNBOUND_PARAMS_EMPTY_TRACE`). 또한 `state_npz_sha256` 대조와 `v_wall <= 0.01%` 대조(`preregistration.md` §4-1)도 누락됐다.
- **조치 조건**: `spec` 의 `mu_am_se`, `platen_mach`, `cells_per_d_se`, `seed`, `grid_origin_shift_dx`, `am_model`, `box_um`, `n_am`, `target_gpa`, `damp_*`, `v_wall` (`0.01%`), `state_npz_sha256`, 재접촉 규칙 `(나)` (`status == "AM_3WAY_PASS"` 또는 재접촉 단독 `INCOMPLETE`), 및 `t_rows`/`h_rows` 비공집합을 fail-closed 검증.

#### `W1F-TOOLS-P2-02` (사전등록 핵심 평가기 및 `.npz` 실구동 파이프라인 미구현) `[직접 재현 · 원자료 대조]`
- **위치**: `scripts/suyoung_3d_wave1f.py` 전체 (`main()` L920–938 포함).
- **내용**: `suyoung_3d_wave1f.py` 는 `evaluate_w1f_qs` 만 구현했고(그 안에서도 `preregistration.md` §3-1 의 KE 감소비·속도 지수 `< 3.0` 표지, `p_mean` 동등성, 누락 키 방어가 빠짐 — 누락 시 `KeyError`), **`EVAL_W1F_GRID_SHIFT`** (①↔③ 10c 정련 · ①↔④ `0.125` 이동 · ⑦ 6c 증분비 `R`), **`EVAL_W1F_SEEDS`** (①·⑤·⑥ 3시드 평균/SD/CV%/로그 `tau2`/서로 다른 `pack_sha256`), **재접촉 규칙 `(나)` (`UNLOAD_RECONTACT_HOLD`)**, **실제 `.npz` → 16오프셋 `compute_voxel_metrics_and_tau2` + `C1R` 굴림 실행기**, **실제 `.npz` + 영수증 + `prepare_shifted_3way_initial_state` 기반 계층 2 씨앗 재생성·래스터화 파이프라인**(참고: `.npz` 에는 `vox_am_gid_load` 가 없고 점 단위 `am_pts_load` + `am_gids` 만 있으므로 사후 래스터화가 필요), 그리고 평가 CLI 서브커맨드가 아직 없다.

#### `W1F-TOOLS-P2-03` (`analyze_lid_spikes_split()` 가 구간 경계 전이 2건을 유실) `[직접 재현]`
- **위치**: `scripts/suyoung_3d_wave1f.py` L646–663 (`s1_rows`, `s2_tr`, `s2_st` 를 먼저 분할한 뒤 각각 `i = 1..len-1` 차분).
- **반례**: 6행 trace 에 스파이크(`>= 12 MPa`) 3건 중 2건이 정확히 래치 경계(`step 200→220`)와 과도→정상 경계(`step 240→260`)에 놓일 때, `all_load` 는 **`3`** 건인데 `stage1 + stage2_transient + stage2_steady = 1 + 0 + 0 = 1` 로 **2건이 사라진다** (`verify_w1f_tools.py` `P2_03_SPIKE_BOUNDARY_DROP`). 특히 `W1FV2-P2-04` 의 핵심인 래치 직후 급락(`-123 / -85 MPa`) 자체가 바로 `s1_rows[-1] → s2_tr[0]` 경계에 걸려 첫 전이가 유실된다!
- **조치 조건**: 전체 `load_rows` 에서 전이 `(dpts[i], phases[i], step[i])` 를 먼저 계산한 뒤 `step` / 프레임 인덱스로 3구간을 분할해 `s1 + s2_tr + s2_st == all_load` 가 항등적으로 성립하게 수정.

#### `W1F-TOOLS-P2-04` (`W1ES0-P201` #5/#6 경계 허점 및 `test_07` fake-Slurm 시험 미구현) `[직접 재현 · 원자료 대조]`
- **위치**: `scripts/suyoung_3d_wave1f.py` L248, L288; `scripts/test_suyoung_3d_wave1f.py` L12, L444–465.
- **내용**: (a) `verify_w1f_receipt_integrity` 의 `recompute_derived` 기본값이 `None` 이어서 호출자가 콜백을 빠뜨리면 #6 검사 없이 `rc = 0` 통과하고, #5 가 `len(s0) == 64` 만 검사해 비16진수 `"z"*64` 도 통과시킨다(`verify_w1f_tools.py` `P2_04_nonhex_no_recomp_rc=0`); (b) `test_suyoung_3d_wave1f.py` L12 독스트링은 *"fake-Slurm dry check/start/double-start refusal"* 을 표방하나 `test_07` 에는 fake-Slurm 실행이 전혀 없다.

---

### 3-3. 새 `P3` (2건 — 경미 방어·문서 정합)

#### `W1F-TOOLS-P3-01` (계층 2 `T2` 시험·씨앗 빼기 변이 누락 및 `verify_layer2_seed_guard` `None` 예외) `[원자료 대조]`
- **위치**: `scripts/test_suyoung_3d_wave1f.py` L11, L353–443; `scripts/suyoung_3d_wave1f.py` L909.
- **내용**: `preregistration.md` §5-2 L209 와 `test_06` 독스트링이 약속한 `T2` (`h` 사다리 치우침 검증) 와 *"씨앗 빼기 끔"* 변이 시험이 `test_06` 에 없으며, `verify_layer2_seed_guard` L909 는 `z_floor_box = None` 입력 시 `rc = 2, REFUSED` 대신 `TypeError` 를 낸다.

#### `W1F-TOOLS-P3-02` (`preregistration.md` L3 지위 문구 · L115 LPT 약속 · L241 `T1..T14` 내부 불일치) `[원자료 대조]`
- **위치**: `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md` L3, L115, L241.
- **내용**: L240–241 은 `practice_03` 생산자와 `practice_04` 도구/`w1f_ibb_block.txt` 완료를 적었으나 L3 상단 지위는 여전히 *"뚜껑 (b) 구현 및 발사 GO 전"* 으로 남아 있고, L115 는 *"LPT 3장 카드 배치 ... ibb 블록 생성기에서 잠근다"* 고 약속했으나 실제 `w1f_ibb_block.txt` 는 1 GPU 직렬이다.

---

## 4. 요청서 질문 (`Q1–Q7`) 개별 답변

1. **Q1 (`W1ES0-P201` 6종 거부 · `W1ES0-P301` LF)**: **LF 닫힘 · 6종 거부 기본 틀 동작 (`P2-04` 경계 보강 필요)** `[직접 재현]`.
   - `recompute_derived` 전달 시 #1–#6 (세부 9종) 변조 반례 전부 `rc = 2, REFUSED` 직접 확인, `write_json_atomic`/`write_text_atomic` `CR = 0` 확인. 단 `recompute_derived=None` 기본 우회 및 비16진수 64자 허용은 `P2-04` 로 보강 필요.
2. **Q2 (`W1FV2-P2-01` 높이 분리 검증)**: **미충족 (`HOLD` · `P1-02`)** `[직접 재현 · 원자료 대조]`.
   - 레거시 `_extract_load_target_height_interval_um` 미호출 자체는 확인됐으나, 실제 생산자(`76d0cf3a...`)가 `trace.z_lid_um` 과 `z_lid_load_target_um` 을 `(z - z_floor_box) * lx_um` 으로 저장하는 것과 달리 `check_two_stage_servo_heights` 가 `z_floor_box` 를 빼지 않아 **실제 영수증 100% 가 `+0.500 µm` 높이 불일치로 실패**하고, `trace = []` 는 반대로 공허 통과(`P2-01`)한다.
3. **Q3 (`W1FV2-P2-02` · `P2-03` 관문 열/분모 잠금 및 엄격 핀)**: **문서·`EVAL_W1F_QS` 기본 식은 잠겼으나 실영수증 연동 불가 (`HOLD` · `P1-02`, `P2-02`)** `[직접 재현 · 원자료 대조]`.
   - `WAVE1F_GATE_KEYS` (`phi_deformed_j_load`, `f_am_top_hold_end`, `target_gpa`, `at_target`+`hold_last25` `< 15%`), `WAVE1F_PINNED_SERVO` (`kp=0.5 / trigger=0.75 / factor=0.25 / k_floor / linear / no-ramp`), `w_ext_load > 0` 선언은 정합하다. 그러나 실제 영수증에서 `se_grain_ids_valid` 위치 불일치(`P1-02`), `w_ext_hold_servo` 키 부재로 QC 항상 `None` (`P1-02`), `GRID_SHIFT`/`SEEDS`/KE 감소비 미구현(`P2-02`)이 남았다.
4. **Q4 (`W1FV2-P2-04` Q2 분리 진단 및 등록 정합)**: **등록 정합 완료 · 분리 집계 경계 전이 유실 보완 필요 (`P2-03`)** `[직접 재현 · 원자료 대조]`.
   - `preregistration.md` v2 L72 (`B3_m0025` 보강), L122–130, L165, L240–241 정합 및 `M6` (`R`, 순열 `p`) 구현은 확인. 단 `analyze_lid_spikes_split` 이 래치 경계·과도→정상 경계 2전이를 떨어뜨리는 버그(`P2-03`, `3 → 1`)를 수정해야 한다.
5. **Q5 (16오프셋 `τ²_geom16` · `C1R` · 계층 2 피복/계면)**: **미충족 (`HOLD` · `P1-03`, `P1-04`, `P2-02`)** `[직접 재현 · 원자료 대조]`.
   - 합성 데이터 기준 `SCIENTIFIC_HOLD`/`TECH_ERROR` 분기, `T1` (`3.73e-17`), `C1R` (`tol=1e-6`), `diagnostic_only`/`contact_area_gated=False` 는 동작하나, 실제 생산자 키 `sigma_se_rel_fv` 불일치로 `tau2_geom16` 100% 실패(`P1-03`), 실제 상 코드 `SID_SE = 6` vs `1` 불일치·`periodic_xy=False` z축 3중복·`T7` 평면 `2/3` 오차(`P1-04`), `.npz` 실구동 파이프라인 미구현(`P2-02`)이 확인됐다.
6. **Q6 (`w1f_ibb_block.txt` 및 격리)**: **격리·구문 린트 통과, `ibb` 실행 블록 자체는 불가 (`HOLD` · `P1-01`, `P1-05`)** `[직접 재현 · 원자료 대조]`.
   - `--check` 일치, `bash -n` 통과, `!`/TAB/CR `0`, 4파일 sha256 핀, `sinfo`/`squeue`/`watch -n 30`/`two_stage_servo`/`0.125 0.125 0.0` 문자열 및 생산자·Wave 1E 변경 0줄은 확인. 그러나 실제 실행 시 9팔 전부 `argparse` `rc=2` 크래시(`P1-01`) + `--qos=rtx3090-5` 부재·1 GPU `12h` 9팔 직렬 시간초과·`check=True` 재접촉 전체 중단·`cd "$RUN"` 누락·생산자 적재 부재(`P1-05`)로 `ibb` 발사 불가.
7. **Q7 (판정)**: **`HOLD`** `[직접 재현]` — 위 `P1-01..05` 5건 해소 및 실제 생산자 결합 단위 시험 통과 전까지 Wave 1F 도구 고정 및 1저자 GPU 발사 GO 진입을 보류한다.

---

## 5. 앞 회차 닫힌 항목 · 닫지 않은 것

| 항목 ID | 앞 회차 출처 | 이번 판정 | 근거 |
|---|---|---|---|
| `W1ES0-P301` | `W1E-S0-1209` | **닫힘** | `write_text_atomic`/`write_json_atomic` `newline="\n"`, 전 파일 `CR = 0` `[직접 재현]` |
| `W1ES0-P201` | `W1E-S0-1209` | **부분** | 6종(9세부) 변조 거부 동작; `recompute_derived=None` 기본 우회·비16진수 64자 허용은 `P2-04` `[직접 재현]` |
| `W1FV2-P2-01` | `W1F-V2-1209` | **열림** | `z_floor_box` 미차감으로 실제 생산자 영수증 100% 거짓 `TECH_ERROR` (`P1-02`) `[직접 재현]` |
| `W1FV2-P2-02` | `W1F-V2-1209` | **부분** | v2 문서 및 `EVAL_W1F_QS` 열/분모 잠금 완료; 실영수증 거부(`P1-02`)·`tau2` 키(`P1-03`)·`GRID_SHIFT`/`SEEDS` 미구현(`P2-02`) `[직접 재현]` |
| `W1FV2-P2-03` | `W1F-V2-1209` | **부분** | 서보 6키 핀·`w_ext_load > 0` 구현; `w_ext_hold_servo` 미존재로 QC 영구 `None` (`P1-02`) `[직접 재현]` |
| `W1FV2-P2-04` | `W1F-V2-1209` | **부분** | v2 등록 L72/L165 정합·`M6` 구현; 경계 2전이 유실(`P2-03`) `[직접 재현]` |
| `W1F-LRP-P2-01` | `W1F-LRP-1209` | **열림** | `SID_SE=6` vs `1` 불일치·`periodic_xy=False` z축 3중복·`T7` 오차(`P1-04`) 및 `.npz` 씨앗 재생성 파이프라인 미구현(`P2-02`) `[직접 재현]` |
| 이번 신설 `W1F-TOOLS-P1-01..05` | `W1F-TOOLS-1209` | **열림 (HOLD)** | 도구 고정 및 GPU 발사 GO 전 필수 해소 5건 `[직접 재현]` |

---

## 6. 값 열람 범위 · 실행 명령 · 증거 파일

- **값 열람 범위**:
  - **열람·실행함**: `AGY_HANDOFF-1209_practice_04.zip` 35패치 diff, `scripts/suyoung_3d_wave1f.py`, `scripts/make_suyoung_3d_wave1f_ibb_block.py`, `scripts/test_suyoung_3d_wave1f.py`, `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/{preregistration.md,w1f_ibb_block.txt,w1f_v2_lid_servo_cpu_check_20261209.json}`, `docs/reviews/agy_w1f_tools_request_20261209.md`, 본인 앞 판정문 `docs/reviews/agy_review_w1f_v2_20261209.md`, 잠긴 생산자 `scripts/suyoung_3d_am_benchmark.py` (CLI·영수증·`.npz`·`SID_*` 대조), 기존 공개 Wave 1E `ibb` 러너 `docs/data/suyoung_3d_wave1e_ibb_20261208/{run_wave1e_ibb.sh,w1e_ibb.sh}` 및 `scripts/make_suyoung_3d_wave1e*{.py}`.
  - **열람·실행 안 함**: GPU 생산 런 **0 건**, `ibb`·`kgy`·`gabia`·`hit2` 원격 접속 **0 건**, Rint σ (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 값, 타 리뷰어 판정문 일체 **미열람**.
- **실행 명령** (6개 스레드 환경변수 `= 1`, 로컬 CPU Python):
  1. `python -W default docs/reviews/agy_w1f_tools_evidence_20261209/verify_w1f_tools.py` (2회 연속 실행 바이트 완전 일치 `RUN1 == RUN2`)
  2. `python -W default scripts/make_suyoung_3d_wave1f_ibb_block.py --check` 및 `bash -n docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb_block.txt`
  3. 클린 희소 복제에서 `80d947138` 시험 먼저 실행(`FAILED (errors=7)`) 및 격리된 임시 `$HOME` 에서 `bash w1f_ibb_block.txt` 실행(`CHECK_STOP failures=4`)
- **증거 파일 (`docs/reviews/agy_w1f_tools_evidence_20261209/`)**:
  - `verify_w1f_tools.py` (`20,794 B`): sha256 762bcb966d461b76e75214c44d406c649fad89c11c2423968851a8703628ccd7
  - `verify_w1f_tools_output.txt` (`3,381 B`): sha256 3340ddcb50fec7ff2e46d14a83dcaff221dcbf379485ab267d2fe05d6b74ddd1
  - `w1f_tools_repro_summary.txt` (`4,369 B`): sha256 d58e6ddaa3afead40f7c802fe40061dfa2fa93e8fa3cae985f66cd987bdbf4f7
