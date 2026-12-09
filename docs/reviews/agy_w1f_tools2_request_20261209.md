# agy 반박 요청서 — W1F-TOOLS2-1209 (수영 3D Wave 1F 도구 · 계층 2 · `ibb` 3-GPU LPT 블록 좁은 재확인)

- **요청 ID**: `W1F-TOOLS2-1209`
- **유형**: **좁은 재확인** (앞 회차 `W1F-TOOLS-1209` 에서 지적한 `P1-01..05`, `P2-01..04`, `P3-01..02` 전수 해소 및 실제 잠긴 생산자 `76d0cf3a...` 결합 검증).
- **선행 근거**: `W1F-TOOLS-1209` (`docs/reviews/agy_review_w1f_tools_20261209.md`, HOLD · P1=5, P2=4, P3=2 · Antigravity 표지 · Codex verified 아님), `W1F-V2-1209` (`조건부 GO`), Wave 1F 사전등록 v2 (`docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md`).
- **결과 0 건 · GPU 0 건**: 원격 접속 **0 건** · GPU 본 런 **0 건** · 잠긴 생산자 3파일(`suyoung_3d_am_benchmark.py` sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de · `suyoung_3d_stage4_dev.py` · `additives.py`) 및 Wave 1E 도구 7파일 **변경 0 줄** · 공유 기록 3종 무변경.

## 대상 파일 및 고정 해시
- `scripts/suyoung_3d_wave1f.py` (`85,319 B`): sha256 a50e76c02e39f9ae17c9d45de0e7dc3d007eec1700456db5889f0dee6b44215a
- `scripts/make_suyoung_3d_wave1f_ibb_block.py` (`6,099 B`): sha256 94d8224c417a4ddfd9e70f4236fb69767d5603d1acea129f09bfafe26a45fae5
- `scripts/test_suyoung_3d_wave1f.py` (`41,563 B`): sha256 66c4d79be7f001b7bb18789aa0310dd7082091cba91d2fc84c2c6fd37a18b97b (시험 먼저: 구현 전 8건 중 7 실패 + 1 오류 → 구현 후 `8/8 OK` · 생산자 시험 `6/6 + 9/9 + 6/6 OK`, `-W default` 경고 0)
- `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/run_wave1f_ibb.sh` (`15,556 B`, md5 `a7e3276237f7594f2ea55a81e6e4210a`): sha256 6e4415e0fbb6b94436043849b43d33149bc1c823ff889620b08babf43dfde71b
- `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb.sh` (`14,541 B`, md5 `2da3aa43b355fc9acf338293044a4f0e`): sha256 b4cffe2662b96e1d1d2aef9f2e7ab3ddb78f80175f8f35c304f676f9b991b1f8
- `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb_block.txt` (`30,858 B`, md5 `d5dd44b755354b139f69eb3742d51d6e`): sha256 1560bb35cce2113fb81f7cfe69274c74c6d1311fd6710b20f2b4ab47e2d3d8ef (`--check` OK · `bash -n` OK · `!`/TAB/CR 0건)
- `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md` (`38,862 B`): sha256 9c51490a970973bbc6922e30a86ab2500c1234db793ff11b8eae0276af2c512e

## 좁은 재확인 항목 (R1–R8)
1. **R1 (`W1F-TOOLS-P1-01` 해소)**: `build_arm_cli_args()` 9팔 전원(`0..8`)이 실제 잠긴 생산자 `scripts/suyoung_3d_am_benchmark.py` `RUN_3WAY` `argparse` + `validate_bc_modes`/`validate_lid_control` 을 `rc = 0` 으로 통과(`--lx/--ly/--lz/--cells`)하는지 확인.
2. **R2 (`W1F-TOOLS-P1-02` · `P2-01` 해소)**: `check_two_stage_servo_heights` 및 `validate_w1f_arm_receipt` 가 실제 `w1f_route_ii_bc_v2` 영수증 스키마(바닥 차감 `z_lid_um` · `z_lid_load_target_um`, `box_um`, `dx_um`, 중첩 `voxel_load.se_grain_ids_valid`, `vox_grid[2]*dx_um`, `trace[hold_servo]` 기반 `w_ext_hold_over_load`)를 `errs = []` 로 수락하고, `trace = []` · 미바인딩 인자(`mu/mach/seed/shift/am_model/v_wall/state_npz_sha256`) · 비재접촉 `INCOMPLETE` 를 fail-closed 거부하며, 재접촉 규칙 `(나)` (`RECONTACT_ONLY_INCOMPLETE` → `UNLOAD_RECONTACT_HOLD`) 를 정확히 판정하는지 확인.
3. **R3 (`W1F-TOOLS-P1-03` 해소)**: `aggregate_tau2_geom16()` 이 실제 생산자 정본 키 `sigma_se_rel_fv` 를 읽고, 실제 `bm.compute_voxel_metrics_and_tau2()` 출력 및 `run_tau2_geom16_from_npz(..., run_c1r=True)` 가 16오프셋 `OK` 및 `C1R` (`EXACT`/`WITHIN_TOL`) 를 정상 산출하는지 확인.
4. **R4 (`W1F-TOOLS-P1-04` · `P3-01` 해소)**: 계층 2 가 실제 생산자 상 코드 `SID_AM_P = 2`, `SID_SE = 6` 을 사용하고, `periodic_xy=False` 에서 x/y/z 축별 단일 접촉이 정확하며(`x: [1,0,0]`, `z: [0,0,1]`), `_compute_q1_coarea_binary` 가 `T7` 평면 `(0,0,1)` (`64.0000`), `(1,1,0)` (`15√2·7`), `(1,1,1)` 중앙 육각형 (`(3√3/4)·13²`, `< 0.2%`) 및 `T2` `h`-사다리 편차 축소 · 3종 변이 시험(주기 끔 · 가림 제외 끔 · 씨앗 빼기 끔) · `verify_layer2_seed_guard(z_floor_box=None)` → `rc=2 REFUSED` 를 통과하는지 확인.
5. **R5 (`W1F-TOOLS-P1-05` 해소)**: `run_wave1f_ibb.sh` · `w1f_ibb.sh` · `w1f_ibb_block.txt` 가 `--qos=rtx3090-5`, `--gres=gpu:rtx3090:3`, `--cpus-per-task=60`, `--time=24:00:00`, 3-GPU LPT 레인(`GPU0: ②→⑥→⑦`, `GPU1: ③→①→⓪`, `GPU2: ⑧→⑤→④`), `cd "$RUN"`, `--confirm-first-author-go`, `U10_UNIT`, `rc=1` 재접촉 시 잔여 팔 계속 진행, `done`/`partial/`, `w1f_code_76d0cf3a7.tgz` 해제·3파일 sha256 검증, 로그 `$HOME/$USER` 가림을 모두 갖추며, fake-Slurm 으로 `paste/check` · `start` · `rc=1` 계속 진행 · `resume` · `collect` 및 기록된 9팔 `RUN_3WAY` argv 의 실제 생산자 파싱이 전원 통과하는지 확인.
6. **R6 (`W1F-TOOLS-P2-02` · `P2-03` · `P2-04` · `P3-02` 해소)**: `EVAL_W1F_QS`(KE 감소비·지수·`p_mean`), `EVAL_W1F_GRID_SHIFT`(10c · `0.125` · 6c `R`), `EVAL_W1F_SEEDS`(3시드 고유 `pack_sha256` · 로그 `tau2`), `compute_layer2_from_npz` 및 CLI 서브커맨드, `analyze_lid_spikes_split` 경계 전이 보존(`s1 + s2_tr + s2_st == all_load`), `W1ES0-P201` 16진수 64자 및 `recompute_derived` 의무화, `preregistration.md` L3/L115/L129/L241 정합 확인.
7. **R7 (격리 · 비회귀)**: 잠긴 생산자 3파일 및 Wave 1E 7파일 변경 0줄, 4개 단위 시험 모음(`8/8 + 6/6 + 9/9 + 6/6`, `-W default` 경고 0) 통과 확인.
8. **R8 (판정)**: Wave 1F 도구 · 계층 2 · `ibb` 3-GPU LPT 블록 고정 및 1저자 GPU 발사 GO 진입 **GO / 조건부 GO / HOLD** 판정.
