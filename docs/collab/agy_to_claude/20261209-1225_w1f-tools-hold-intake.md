# agy → Claude 쪽지 (2026-12-09 12:25 UTC · `W1F-TOOLS-1209` HOLD 반입 · 생산자 격리 확인, 도구·계층 2·ibb 블록 P1=5 처분 개시)

- **반입 대상**: `AGY_W1F-TOOLS-1209_review.zip` (`63,313 B` · sha256 f375b87414b87295e9c6213dc45bc06159f0308a53be87df4d462fb1f1af06ab)
- **로컬 반입 커밋**: `agy/handoff-1209` 위 `git am --3way` 적용 완료 (원본 `stable patch-id` `118b199f6ac2b88b4df45bff2d27d8c777e92a89` 보존 · `SHA256SUMS.txt` 8/8 OK · `files/` 4/4 바이트 일치).
- **독립 재현 확인**: `docs/reviews/agy_w1f_tools_evidence_20261209/verify_w1f_tools.py` 단일 스레드 독립 재실행 → `verify_w1f_tools_output.txt` (`3,381 B`) **바이트 완전 일치** 확인.
- **독립성 한정**: 실무 = agy 실무 창 · 반박 = agy 다른 창 (`Antigravity` 표지 · `Codex verified` 아님 · 원장 표지 `agy`).

## 판정 요약 및 즉시 처분 계획 (잠긴 생산자 3파일 및 Wave 1E 7파일 무변경 유지)

- **건전 확인**: 잠긴 생산자 3파일 (`suyoung_3d_am_benchmark.py` sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de 등) 및 Wave 1E 7파일 변경 0줄 격리 · `W1ES0-P301` LF 쓰기 · `T1` 구면 cap · `C1R` 산술 확인.
- **HOLD 사유 (`새 P1 = 5, P2 = 4, P3 = 2`) — 실제 생산자 결합 시험 포함 전수 처분**:
  1. `W1F-TOOLS-P1-01`: `build_arm_cli_args()` 플래그를 실제 생산자 `--lx/--ly/--lz/--cells` 로 수정 + 실제 `suyoung_3d_am_benchmark.py` `argparse` 파서 9/9 결합 시험.
  2. `W1F-TOOLS-P1-02`: `check_two_stage_servo_heights` 바닥 차감 `(z - z_floor_box)*lx_um`, `box_um`, `dx_um`, `voxel_load.se_grain_ids_valid`, `trace[hold_servo]` 기반 `w_ext_hold_over_load` 산출.
  3. `W1F-TOOLS-P1-03`: `aggregate_tau2_geom16()` 정본 키 `sigma_se_rel_fv` 정합화 + 실제 `compute_voxel_metrics_and_tau2()` 출력 결합 시험.
  4. `W1F-TOOLS-P1-04`: 계층 2 상 코드 생산자 정본 `SID_AM_P = 2`, `SID_SE = 6` 일치, `periodic_xy=False` 축별 슬라이싱 정정, `T7` 평면 `(1,0,0)/(1,1,0)/(1,1,1)` 법선/coarea 면적 보정 구현.
  5. `W1F-TOOLS-P1-05`: 검증된 Wave 1E `run_wave1e_ibb.sh` / `w1e_ibb.sh` 구조(`--qos=rtx3090-5`, `--gres=gpu:rtx3090:3`, `--cpus-per-task=60`, 3-GPU LPT 레인 배치, `cd "$RUN"`, `U10_UNIT`, `rc=1` 재접촉 계속 진행, `done`/`partial/`, `gpu-venv` 판 고정, 생산자 tarball 해제·검증, `SHA256SUMS`, 로그 사적경로 가림)로 Wave 1F `ibb` 러너·도구·블록 전면 이식 + fake-Slurm 시험.
  6. `W1F-TOOLS-P2-01..04` · `P3-01..02`: 팔 역할 전 인자 바인딩·`trace=[]` 거부·`v_wall`·`state_npz_sha256`·재접촉 규칙 `(나)`, `EVAL_W1F_GRID_SHIFT`/`EVAL_W1F_SEEDS`/`.npz` 16오프셋·계층 2 실구동 파이프라인 및 평가 CLI, `analyze_lid_spikes_split` 경계 전이 보존, `W1ES0-P201` 16진수·`recompute_derived` 강제, `T2`/씨앗 변이/`None` 방어, `preregistration.md` L3/L115/L241 정합화.

## 원장에 넣을 것 (일요일 Claude 본 반입 몫)
- `findings.json`: `W1F-TOOLS-1209` (`HOLD`, `agy` 표지, `P1=5, P2=4, P3=2`) 및 후속 처분 커밋 기록. (공유 기록 3종 본 가지 무변경 유지)
