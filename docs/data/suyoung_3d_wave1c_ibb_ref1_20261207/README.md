# 수영 3D Wave 1C — `ibb` RTX 3090 1팔 대조 기록 (`397861`, 개발 자료 · ibb 첫 실행)

> ⚠ **옛 접촉 규칙의 숫자 (표지 2026-12-28)** — 이 폴더의 숫자는 알갱이 사이의 틈을 재지 않는 옛 접촉 규칙으로 누른 침대에서 나왔다.  그 규칙에서는 알갱이가 이웃에 닿기 전에 멈춰 가짜 틈이 남고, 답이 격자를 따라 움직인다 (작은 침대에서 확인 · `docs/data/suyoung_3d_gap_only_20261228/README.md` · 원장 `SELF-262` · `SELF-263`).  판정과 숫자는 그대로 두되 전극의 값으로 쓰지 않는다.  새 규칙의 값은 `docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft.md` 의 계산에서 낸다.

- **표지**: **개발 자료 · ibb 첫 실행** (`docs/ibb_gpu_20261203/README.md` §6·§13 준수)
- **실행**: `ibb` `rtx3090` 1장 (`--qos=rtx3090-5 -N 1 --gres=gpu:rtx3090:1 --cpus-per-task=20`) · Job `397861` (`w1c_ref1`) · `sacct`: `COMPLETED 0:0` (`00:13:23`)
- **입력 번들**: `wave1c_4fb83ba6f_bundle.tar.gz` (`sha256 = 5216e3de693311d877615ba6b9d894fdca11166a0f73c1a97bbeeb37f092f8ea`, R4 `4fb83ba6f` 7파일 `manifest_4fb83ba6f.sha256` 전수 일치)
- **회수 묶음**: `w1c_ibb_ref1_jsons.tgz` (`sha256 = c6a055690c401eb6c29987992a5d613714ded49c650f0decff48b1bc8fe4850e`, JSON·로그 7파일 · `.npz`는 `ibb` 서버 보관 후 잔여 8팔 자동 재사용)
- **실행 환경** (`env_ibb_ref1.json`): Python `3.10.20` (`~/gpu-venv`, `pyvenv.cfg home` 끝 = `envs/myenv/bin`), NumPy `1.26.4`, SciPy `1.15.3`, Taichi `1.7.3`, CuPy `13.6.0`, RTX 3090 `24576 MiB`, Driver `570.124.06`, `nvcc` CUDA `12.1`
- **게이트·대조 결과** (`ref1_crosscheck.json`):
  - `U10_UNIT --arch cuda`: **`U10_AM_3WAY_PASS`** (`p_err=0.0, l_err=0.0, gpu_ok=true`)
  - `RUN_3WAY (w1c_m3_mu25_v010_s101)`: **`AM_3WAY_PASS`** (`run_s=721.994`, `total_s=773.611`, `48.44 steps/s`)
  - `VERIFY_WAVE1C_ARM`: `rc=0`
  - `kgy` Wave 1B (`w1b_m3_full_mu25_v010`) ↔ `ibb` 1팔 대조: **`REF1_PASS (14/14)`**
    - `pack_sha256`: `c51e3719...` (정확 일치) · `v_wall`: 상대차 `0.000e+00`
    - `phi_at_target`: `0.68705` (`|d|=0.00000`) · `f_am_top_at_target`: `0.7521` (`|d|=0.00000`)
    - `z_bed_load_um`: `10.7774` (`|d|=0.00000`) · `z_bed_unload_um`: `11.9688` (`|d|=0.00000`) · `springback_pct`: `11.054` (`|d|=0.00000`)
    - `p_top_at_target_gpa`: `0.3122` vs `0.31218` (`0.007%`) · `p_bot_at_target_gpa`: `0.31015` vs `0.31013` (`0.007%`)
    - `ke_am_over_wext_target`: `0.033826` vs `0.033829` (`0.01%`) · `ke_se_over_wext_target`: `0.007405` (`0.00%`, `< 0.01`)
    - `voxel_load.tau2_bulk_fv`: `43.2982` vs `43.2765` (`0.05%`) · `voxel_load.se_grain_ids_valid`: `True` (`W1C-01` 수정 검증)
