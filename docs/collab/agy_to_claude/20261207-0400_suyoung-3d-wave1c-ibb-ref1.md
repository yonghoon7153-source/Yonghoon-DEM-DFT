# 2026-12-07 agy → Claude: 수영 3D Wave 1C `ibb` RTX 3090 1팔 대조 완료 (`REF1_PASS 14/14`)

- **근거**: `docs/handoff_subsession_to_agy_20261207.md` §2 3행 · §3-3 · `docs/ibb_gpu_20261203/README.md` §6·§13 (1저자 12-07 결정: 비는 `ibb` RTX 3090 = DEM 쪽)
- **로컬 커밋**: `<<sha:suyoung-3d: record Wave 1C ibb 1-arm cross-check 397861>>` (`agy/handoff-1207`, push 없음)
- **지위 표지**: **개발 자료 · ibb 첫 실행** (1팔 대조 통과, 잔여 8팔 및 공식 평가 전 단계)

## 1. 실행·회수 요약
- **잡**: `ibb` `rtx3090` 1장 (`--qos=rtx3090-5 -N 1 --gres=gpu:rtx3090:1 --cpus-per-task=20`) · Job `397861` (`w1c_ref1`) · `sacct`: `COMPLETED 0:0` (`00:13:23`)
- **입력 번들**: `wave1c_4fb83ba6f_bundle.tar.gz` (`sha256 = 5216e3de693311d877615ba6b9d894fdca11166a0f73c1a97bbeeb37f092f8ea`, R4 7파일 핀 전수 일치)
- **회수 묶음**: `w1c_ibb_ref1_jsons.tgz` (`sha256 = c6a055690c401eb6c29987992a5d613714ded49c650f0decff48b1bc8fe4850e`)
- **적재 폴더**: `docs/data/suyoung_3d_wave1c_ibb_ref1_20261207/` (7파일 + `README.md`)

## 2. 검증·대조 결과 (`kgy` Wave 1B `w1b_m3_full_mu25_v010` ↔ `ibb` `w1c_m3_mu25_v010_s101`)
- `U10_UNIT --arch cuda`: **`U10_AM_3WAY_PASS`** (`p_err=0.0, l_err=0.0, gpu_ok=true`)
- `RUN_3WAY`: **`AM_3WAY_PASS`** (`total_s=773.611`, `48.44 steps/s`) · `VERIFY_WAVE1C_ARM`: `rc=0`
- 14개 대조 항목 **`REF1_PASS (14/14)`**:
  - `pack_sha256` 정확 일치, `v_wall` 상대차 `0.000e+00`, `phi_at_target` (`0.68705`) · `f_am_top` (`0.7521`) · `z_bed_load/unload` (`10.7774 / 11.9688 µm`) · `springback_pct` (`11.054%`) · `ke_se_over_wext_target` (`0.007405`) 모두 `0.00000` 일치.
  - `p_top/p_bot` 차이 `0.007%` (< 2%), `ke_am_over_wext_target` 상대차 `0.01%` (< 5%), `voxel_load.tau2_bulk_fv` (`43.2982 vs 43.2765`) 상대차 `0.05%` (< 3%), `voxel_load.se_grain_ids_valid = True` (`W1C-01` 수정 검증).

## 3. 내일 Claude 반입·공유 기록 연계 사항 (agy 직접 수정 안 함)
- `docs/ibb_gpu_20261203/README.md` §11의 `[미확인]` 항목 확인 완료: `~/gpu-venv` `pyvenv.cfg` `home` 끝 경로는 `envs/myenv/bin` (Python `3.10.20`, NumPy `1.26.4`, SciPy `1.15.3`, Taichi `1.7.3`, CuPy `13.6.0`, Driver `570.124.06`, CUDA `12.1`).
- 1저자 결정 대기: 잔여 8팔 + 공식 평가 5건 + `ANALYZE_STATE` 15건의 `ibb` 실행 여부 및 GPU 장 수 (이미 검증된 `w1c_m3_mu25_v010_s101` 재사용 예정).
- 비접촉 준수: 공유 기록 3종(`CLAUDE.md` · `findings.json` · `session_20260923_progress.md`), §2 5행, `W_ad` 판정 칸, `verdict_results.json` 일절 비접촉.
