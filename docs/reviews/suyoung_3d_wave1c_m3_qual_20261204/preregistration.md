# Suyoung 3D Wave 1C — `Model 3 (full_mpm)` 9-Arm Qualification Pack 사전등록서

- **작성일**: 2026-12-04 · **브랜치**: `agy/suyoung-1130` (직접 부모 `079145410`, Codex R1A-R8 `PRE_GPU_GO` 기준)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `contact_area_role: "diagnostic_only"`
- **선행 근거**:
  - `docs/reviews/suyoung_3d_wave1_p1b_am3way_20261203/r1_remediation_log.md` (Codex R1A-R8 `10/10 CLOSED_PRE_GPU` · `PRE_GPU_GO`)
  - **Wave 1B 실측 GPU 결과** (`f832b80c3` 12팔 RTX 3090 완주, 결과 아카이브 SHA-256 `a60aee956e70c9958431f65cee459f402a60b486834d35eafe7601ce3ed1b854`, `079145410` R1A-R8 오프라인 재감사 완료)
- **금지/격리**: `scripts/mpm3d_compaction.py`, 2D 바이트 고정 파일, `claude/*`, Rint ② 파일 변경 `0`건. Codex `PRE_GPU_GO` 확인 전 GPU 본 실행 금지(`--confirm-pre-gpu-go` 가드 강제).

---

## 1. Wave 1B 실측 판정 요약 (왜 Wave 1C가 `Model 3 full_mpm` 단독 자격 검증으로 전환되는가)

Wave 1B 12팔(RTX 3090 1기, `20×20×18 µm`, `80:20 wt% AM:SE`, `D_AM=6 µm`, `D_SE=1 µm`, `0.30 GPa`, `ζ_load=0.0`, `ds=1`)의 `079145410` 오프라인 전수 재감사 결과, **5개 사전등록 게이트(`SELECT_3WAY` 4쌍 + `GRID_SHIFT` 1건)가 전부 `False(HOLD)`**로 종료되었다.

| 모델 | 대표 팔 (`seed=101`, `6c`) | `p_top / p_bot` @target (GPa) | `Φ_target` | `f_AM_top` | `KE_AM/W_ext` | `KE_SE/W_ext` | `max_ovl%` | `τ²_bulk (load)` | `spr%` | 실행시간 (RTX 3090) | Wave 1B 처분 (등록 3-프레임 `p_top ≥ 0.30 GPa` 규약 기준) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **M1 (`hard_rigid`)** | `mu00 v010 / v005` | `0.537 / 0.833` · `2.479 / 2.645` | `0.66459 / 0.66758` | `0.9165 / 0.9835` | `0.26875 / 0.19434` | `0.01861 / 0.01607` | `0.0001 / 0.0` | **`None` (비관통)** | `10.61 / 13.31` | `254 / 530 s` | **등록 규약 `HOLD` / 미채택** — 전 6팔 비관통, 극심한 압력 초과(`0.42–4.36 GPa`), `KE_AM/W_ext ≥ 0.189` (`19–32×` 초과) |
| **M1 (`hard_rigid`)** | `mu25 v010 / v005` | **`4.053 / 4.192`** · `4.218 / 4.360` | `0.66658 / 0.67040` | `0.9923 / 0.9897` | `0.26749 / 0.18936` | `0.01628 / 0.01497` | `0.0 / 0.0` | **`None` (비관통)** | `10.70 / 14.93` | `263 / 556 s` | **등록 규약 `HOLD` / 미채택** (주의: `p_top=4.05325 GPa` 초과로 동일 `0.30 GPa` 구조 비교 불가) |
| **M2 (`hertz_rigid`)** | `mu00 v010 / v005` | `0.327 / 0.309` · `0.304 / 0.280` | `0.71828 / 0.72224` | `0.6521 / 0.5223` | `0.12150 / 0.05035` | `0.01714 / 0.01123` | `8.78 / 7.78` | `51.12 / 26.58` | `17.80 / 28.12` | `323 / 713 s` | **등록 규약 `HOLD` / 미채택** — AM–AM 과중첩 `7.8–8.8%`, `KE_AM/W_ext ≥ 0.044`, `v005` 제하 재접촉(`1e-4 GPa`) |
| **M2 (`hertz_rigid`)** | `mu25 v010 / v005` | `0.313 / 0.280` · `0.306 / 0.289` | `0.70686 / 0.71781` | `0.6786 / 0.4852` | `0.11149 / 0.04411` | `0.01443 / 0.00925` | `8.11 / 7.77` | `100.47 / 32.64` | `16.18 / 26.12` | `334 / 697 s` | **등록 규약 `HOLD` / 미채택** |
| **M3 (`full_mpm`)** | `mu00 v010` | `0.31082 / 0.27542` (`FB 11.39%`) | `0.68864` | `0.7723` | `0.05073` | **`0.00872 (<0.01)`** | `4.27` | **`61.88`** (`R_ASR=3e-6, σ=0.3`: `188.91`) | `11.29` | **`768 s`** (`4.5 GB VRAM`) | **Wave 1C 단독 자격 검증 대상** (`Mach ≤ 0.005` 준정적 수렴·격자·다중시드 검증) |
| **M3 (`full_mpm`)** | `mu25 v010` | `0.31218 / 0.31013` (`FB 0.66%`) | `0.68705` | `0.7521` | `0.03383` | **`0.00741 (<0.01)`** | `5.20` | **`43.28`** | `11.05` | **`742 s`** (`4.5 GB VRAM`) | **Wave 1C 단독 자격 검증 대상** (`W1C-01` 1-복셀 버그 수정 후 재측정) |

### 핵심 결론 및 범위 한정 (`W1C-R1-04` · `W1C-R1-07`)
1. **Wave 1B 결과의 정확한 범위 한정**: Wave 1B는 기존 3-프레임 `p_top ≥ 0.30 GPa` 정지 규칙 하에서 5개 게이트가 전원 `HOLD`로 종료되었음을 보였다. 특히 M1(`hard_rigid`)은 `s101·μ=0.25·Mach 0.010`의 목표 도달 행에서 상판 **`4.05325 GPa`**(하판 `4.19156 GPa`)까지 과도하게 초과하고 유지 종료 시 `0.02140 GPa`로 붕괴한 반면, M3(`full_mpm`)은 **`0.31218 / 0.31013 GPa`**(힘 평형 편차 `0.66%`, `μ=0`에서는 `0.31082 / 0.27542 GPa`, `11.39%`)에 도달했다. 따라서 Wave 1B 기록만으로 "동일 `0.30 GPa` 압력에서의 M1 물리적 실격"을 단정하지 않으며 기존 `SELECT_3WAY`의 `HOLD` 처분을 유지한다. 대신 참조 변형 가능 모델인 **M3 (`full_mpm`)** 자체가 RTX 3090에서 팔당 **12.4–12.8분 · 4.5 GB VRAM**으로 실용적이고 목표 압력(`+3.6% ~ +4.1%`)·`KE_SE/W_ext < 0.01`·SE 관통(`τ²=43.28–61.88`)·구형 유지(`mean_aspect_ratio=0.995`)를 보였으므로, Wave 1C는 **M3 단독 준정적·격자·다중시드 자격 검증**을 수행한다.
2. **마찰 조건별 `Mach²` 외삽치 (`W1C-R1-07` · 실측 전 참고치)**: `KE_AM/W_ext ∝ Mach²` 가정 하에서 `Mach=0.005`의 단순 외삽치는 `μ=0.25`에서 `0.033829 / 4 = 0.008457 < 0.01`, **`μ=0.0`에서 `0.050728 / 4 = 0.012682 > 0.01`**(여전히 문턱 초과 가능)이며, `Mach=0.0025`에서는 각각 `~0.002114`, `~0.003171`이다. 실제 반속 자격 충족 여부는 본 Wave 1C 실측으로 판정하며 사전 단정하지 않는다.

---

## 2. Wave 1B 실측에서 확인된 2건의 코드 결함 및 Wave 1C 수정 (`W1C-01` · `W1C-02`)

1. **`W1C-01` (B-spline $N_2$ 표면 돌출 1-복셀 `se_grain_ids_valid=False` 결함)**:
   - **원인**: `w1b_m3_full_mu25_v010` (`load`, `238,285` SE 복셀 중 정확히 `1`개 `[64, 4, 64]`) 및 `w1b_m1_hard_mu00_v010` (`unload`, `233,232` 중 `1`개)에서 3D 2차 B-spline $N_2$ 서브셀 스플래팅으로 `occ_se >= 0.5`가 되어 `vox == SID_SE`로 분류되었으나, 해당 조대 `floor` 빈 안에 SE 입자 중심이 `0`개여서 `vox_se_gid == -1`로 남았다(최근접 SE 입자 10개 및 유효 26-이웃 3개 모두 grain `145`). 이로 인해 `oracle_se_grain_ids_invalid` 및 `R_ASR > 0` 실행 거부가 발생했다.
   - **수정**: `compute_voxel_metrics_and_tau2()`에서 기존 `cnt_se > 0` 복셀은 일절 건드리지 않고, 잔여 `(vox == SID_SE) & (vox_se_gid < 0)` 복셀에 대해서만 `_deposit_bspline2_sub_occ()`와 동일한 분리형 3D B-spline $N_2$ 가중치를 grain ID별로 정렬 합산(`math.fsum(sorted(...))`)한 뒤 **정확히 최대 가중치(`w == max_w`)를 갖는 ID 중 최소 grain ID**를 부여한다(`W1C-R1-06`: 근사 동률 폭 제거, 완전 순열 불변). 보완 개수는 `n_se_vox_gid_bspline_filled`로 투명 기록한다. 기존 `R1-03` 실패-닫힘 검증(`se_grain_ids_pts=None`, 음수 grain ID, `_solve_tau2_fv_numpy`의 음수 활성 SE 복셀 거부)은 그대로 보존한다.
2. **`W1C-02` (`8c` vs `6c` 물리 유지시간 `0.75×` 축소 결함)**:
   - **원인**: `run_am_3way_benchmark()`가 `hold_time_phys_target`, `unload_travel_box_cap`, `detach_confirm_phys_target`, `detach_stab_phys_target`를 현재 격자 `dx` 기준 `dt_se_ref`로 계산해, `8c`에서 물리 유지시간이 `0.109487 → 0.082116` (`0.75×`)으로 축소되어 `grid_refinement_hold_time_mismatch`를 유발했다.
   - **수정**: 순수 NumPy 헬퍼 `compute_3way_physical_clock_schedule()`를 도입해 실제 적분 시간 간격 `dt`는 현재 격자 `dx`의 CFL을 유지하되, 물리 유지/제하/이탈 목표 시간은 고정 `clock_ref_cells_per_d_se = 6` 기준 `dt_clock_ref`로 통일한다(`6c`는 기존과 비트 일치, `6c/8c/12c` 및 전 3모델이 동일한 `t_hold_phys_target = 0.109487` 공유).

---

## 3. Wave 1C 사전등록 9-Arm 매트릭스 (`Model 3 full_mpm` 단독 자격 검증)

모든 9팔은 공통적으로 `--am-model full_mpm`, `--damp-load-dev 0.0`, `--voxel-downsample 1`, `--max-load-steps 240000`, `--save-state .npz`를 강제한다(`20×20×18 µm`, `80:20 wt%`, `D_AM=6 µm`, `D_SE=1 µm`, `0.30 GPa`, `k_am=4`, `k_se=8`, `n_fields=12`).

| # | 팔 이름 (`name`) | `μ_AM_SE` | `platen_mach` | `cells` | `shift_dx` | `seed` | 예상 `VRAM` | 예상 시간 `[스케줄 추정치 · 현장 실측 전 미확인]` | 역할 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `w1c_m3_mu25_v010_s101` | `0.25` | `0.010` | `6` | `0.0` | `101` | `~4.5 GB` | `~12.5 min` | `W1C-01/02` 적용 기준선 + Wave 1B 재현 대조 (`v010→v005` 수렴 궤적) |
| 2 | `w1c_m3_mu25_v005_s101` | `0.25` | `0.005` | `6` | `0.0` | `101` | `~4.5 GB` | `~25 min` | **핵심 기준팔** (준정적 `v`, 격자/이동 `base`, 3시드 `s101`) |
| 3 | `w1c_m3_mu25_v0025_s101` | `0.25` | `0.0025` | `6` | `0.0` | `101` | `~4.5 GB` | `~49 min` | **`μ=0.25` 반속 준정적 수렴 짝** (`EVAL_M3_QS`) |
| 4 | `w1c_m3_mu00_v005_s101` | `0.0` | `0.005` | `6` | `0.0` | `101` | `~4.5 GB` | `~25 min` | `μ=0.0` 마찰 민감도 기준 (`v`) |
| 5 | `w1c_m3_mu00_v0025_s101` | `0.0` | `0.0025` | `6` | `0.0` | `101` | `~4.5 GB` | `~49 min` | **`μ=0.0` 반속 준정적 수렴 짝** (`EVAL_M3_QS`) |
| 6 | `w1c_m3_mu25_v005_6c_sh05` | `0.25` | `0.005` | `6` | `0.5` | `101` | `~4.5 GB` | `~25 min` | **`0.5 dx` 원점 이동 불변성 대조** (`EVAL_GRID_SHIFT`) |
| 7 | `w1c_m3_mu25_v005_8c` | `0.25` | `0.005` | `8` | `0.0` | `101` | `~9–11 GB` | `~77 min` | **`6c → 8c` 격자 정련 + `R_ASR` 면저항 격자 불변성 대조** (`EVAL_GRID_SHIFT`) |
| 8 | `w1c_m3_mu25_v005_s202` | `0.25` | `0.005` | `6` | `0.0` | `202` | `~4.5 GB` | `~25 min` | **다중 시드 분산** (`EVAL_M3_SEEDS`, `pack_sha256` 독립) |
| 9 | `w1c_m3_mu25_v005_s303` | `0.25` | `0.005` | `6` | `0.0` | `303` | `~4.5 GB` | `~25 min` | **다중 시드 분산** (`EVAL_M3_SEEDS`, `pack_sha256` 독립) |

- **총 예상 벽시계 시간 (1× RTX 3090 순차)**: 약 **`5.2 h` `[스케줄 추정치 · 현장 실측 전 미확인]`** (체크포인트 스킵으로 재개 안전).

---

## 4. 사전 잠금 합격 게이트, 물리 상태·실측 압력 규약 및 사후 분석 규칙 (FAIL-CLOSED)

모든 자동 평가 CLI는 `scripts/suyoung_3d_am_benchmark.py`에서 실패-닫힘(fail-closed)으로 수행한다. `a_real_over_a_am`은 전 게이트에서 **`contact_area_role = "diagnostic_only"`** (`contact_area_gated = False`)로 유지하며 선정·합격 판정에 사용하지 않는다.

### 4.0 관측 시점 분리, 등록 역할 결속 및 실측 압력 동등성 규약 (`W1C-R1-01`~`05`)
- **두 물리 관측 시점의 명시적 분리**:
  1. **목표 압력 도달 시점 (`load_target` — 3프레임 연속 `p_top >= target_gpa`, 가압판 높이 `z_after_load`)**: `phi_at_target`, `f_am_top_at_target`, `p_top_at_target_gpa`, `p_bot_at_target_gpa`, `force_balance_rel_at_target`, `ke_am_over_wext_target`, `ke_se_over_wext_target`를 기록한다.
  2. **고정 높이 유지 종료 시점 (`z = z_after_load`에서 `t_hold_phys ≈ 0.109487` 유지 후 `.npz` `"load"` 상태로 저장)**: `p_top_hold_end_gpa`, `p_bot_hold_end_gpa`, `f_am_top_hold_end` 및 복셀화·수송량(`voxel_load.tau2_bulk_fv`, `se_percolating`, `se_grain_ids_valid`, 진단 전용 `a_real_over_a_am`)을 기록한다.
- **§3 9팔 역할·절대 판 속도·범위 라벨 결속 (`W1C-R1-02` · `W1C-R2-C/E` · `W1C-R3-03`)**: Wave 1C 공개 평가 CLI(`EVAL_M3_QS`, `EVAL_GRID_SHIFT`, `EVAL_M3_SEEDS`, `VERIFY_WAVE1C_ARM`)는 모든 입력 영수증이 `am_model == "full_mpm"`, `voxel_load.am_vox_source == "deformed_mpm_points"`, `k_am == 4`, `k_se == 8`, `n_fields == 12`, `box_um == [20, 20, 18]`, `d_am_um == 6.0`, `d_se_um == 1.0`, `target_gpa == 0.30`, `damp_load_dev_zeta == 0.0`, `damp_unload_zeta == 0.05`, 각 역할에 등록된 `(seed, mu_am_se, platen_mach, cells_per_d_se, grid_origin_shift_dx)`, `compute_3way_physical_clock_schedule()`로 재계산한 **등록 절대 판 속도 `v_wall` (`<= 0.01%`)**, 그리고 생산자 정준 범위 라벨(**`label == "DEVELOPMENT_DATA_ONLY / WAVE1_AM_3WAY"`**, `physics_result == false`, `stage3_go == false`, `three_dimensional_go == false`)과 일치해야 수용한다. 배포 런처는 `--strict-arm-names`와 명시적 `--pair-role`로 §3 팔 이름까지 1:1 결속한다.
- **실측 압력 허용 대역 및 팔간 동등성 게이트 (`W1C-R1-04` · `W1C-R2-D`)**:
  - 팔별 목표 압력 정확도(정확 십진 엄격 `<`, trace 일치는 정확 십진 닫힌 경계 `<= 2e-5 GPa`): `p_top_at_target_gpa >= target_gpa`, `|p_top_at_target_gpa - target_gpa| / target_gpa < 0.15`, `|p_bot_at_target_gpa - target_gpa| / target_gpa < 0.15`, 그리고 `trace`의 `phase == "load_target"` 행과 정확 십진 `<= 2e-5 GPa` 일치.
  - 비교 팔간 실측 압력 동등성(정확 십진 엄격 `<`): `|p_top_A - p_top_B| / target_gpa < 0.10`, `|p_bot_A - p_bot_B| / target_gpa < 0.10`, `|p_mean_A - p_mean_B| / target_gpa < 0.10` (`p_mean = 0.5*(p_top+p_bot)`).
  - 초과 시 처분: 어느 팔·쌍이든 위 대역을 초과하면 즉시 **`HOLD`**(`rc=1`, 다중시드는 `summary=null`)로 거부하며 동일 압력 수렴·분산을 주장하지 않는다.
- **에너지 비 하한·상한 및 정준 SHA-256 (`W1C-R1-03`·`05`)**: AM·SE 각각 유한한 **`0 <= KE/W_ext < 0.01`**(음수 거부 → 기술 오류), `pack_sha256`은 **정준 소문자 64자리 16진(`\A[0-9a-f]{64}\Z`)** 및 32바이트 다이제스트 비교를 강제한다(대문자 변형·중복 모두 거부).
- **런처 완결·NPZ 해시 결속·수송/스프링백 정합·기술 오류/과학 HOLD 분리 규약 (`W1C-R1-01` · `W1C-R2-A/B` · `W1C-R3-01/02`)**: `run_am_3way_benchmark()`는 `.npz` 파일을 닫은 직후 파일 SHA-256(`state_npz_sha256`)을 영수증에 기록하고 `.npz` 내부에 `arm_name`, `mu_am_se`, `platen_mach`, `cells_per_d_se`, `z_after_load`, `z_floor_box`, `z_bed_ul_um`, `dx`, `lx_um/ly_um/lz_um`를 저장한다. `run_wave1c_kgy.sh`는 `VERIFY_WAVE1C_ARM`(JSON·NPZ 판독성·`state_npz_sha256` 일치·등록 역할·절대 `v_wall`·`z_after_load`·NPZ `z_bed_ul_um`↔영수증 `z_bed_unload_um` 일치(`<= 6e-5 µm`)·저장 높이 기반 `springback_pct` 반올림 허용구간 재계산·관통 시 유한 양수 `tau2_bulk_fv > 0` 및 정상 비관통 시 `tau2_bulk_fv == null`·`trace.load_target` 일치·범위 라벨·완결성)이 통과한 경우에만 스킵하며, 미검증 파일은 `_corrupt_prior/`로 이동 후 재실행한다. 모든 공개 평가기는 실패 사유를 `technical_error_reasons`(결측·형식·역할·속도·라벨·음수 KE·관통 팔의 `tau2 <= 0`·비관통 팔의 비널 `tau2`·스프링백-높이 불일치 등)와 `scientific_hold_reasons`(유효 측정의 물리·수렴 문턱 미달, 정상 수렴 비관통 `se_percolating == false` & `tau2_bulk_fv == null` 포함)로 구조화해 `outcome_class ∈ {"GO", "SCIENTIFIC_HOLD", "TECH_ERROR"}`를 게시하며, `VERIFY_WAVE1C_EVAL`은 `TECH_ERROR`를 즉시 기술 실패(`rc=1`)로 전파해 `wave1c_run_status.json`에 `PARTIAL_FAILED`·`rc=1`을 기록하고, 정상 측정 기반 과학적 `HOLD`만 `COMPLETE 9/9`·`rc=0`에 보존한다.

1. **준정적 속도 반감 게이트 (`EVAL_M3_QS`)**:
   - 등록 대상 쌍: 주 게이트 `primary_mu25 = (w1c_m3_mu25_v005_s101, w1c_m3_mu25_v0025_s101)` 및 `primary_mu00 = (w1c_m3_mu00_v005_s101, w1c_m3_mu00_v0025_s101)` · 별도 보조 진단 역할 `aux_mu25_v010_v005 = (w1c_m3_mu25_v010_s101, w1c_m3_mu25_v005_s101)`.
   - 양 팔 공통 QC: 위 §4.0 결속·실측 압력 대역/동등성 + `u4_real_load_verified == True`, `nonfinite_count == 0`, `detached == True`, `detach_stabilization_complete == True`, `recontact_after_detach == False`, **`0 <= KE_AM/W_ext < 0.01`**, **`0 <= KE_SE/W_ext < 0.01`**, `fv_converged == True`, `se_percolating == True`, `se_grain_ids_valid == True`, `ds == 1`, `damp_load_dev_zeta == 0.0`, 동일 `pack_sha256`/시드/물성/격자/유지시간(`<= 0.5%`), 속도비 `∈ [0.49, 0.51]` (`platen_mach` 및 `v_wall` 정확 십진 검증).
   - 정량 엄격 십진 `<` 문턱: `|ΔΦ| < 0.01`, `|Δf_AM| < 0.05`, `|τ²(v) - τ²(v/2)| / τ²(v/2) < 0.05`.
2. **격자 정련(`6c → 8c`) 및 `0.5 dx` 원점 이동 게이트 (`EVAL_GRID_SHIFT`)**:
   - 대상 3팔(§3 역할 고정): `base = w1c_m3_mu25_v005_s101`, `refined = w1c_m3_mu25_v005_8c`, `shifted = w1c_m3_mu25_v005_6c_sh05`.
   - §4.0 등록 역할·필드 구성(`4/8/12`)·변형 점군 원천·실측 압력 동등성 + 기존 R1A-R8 `evaluate_grid_and_shift_sensitivity` 전수 규칙 적용(`6c→8c`: `|ΔΦ| < 0.01, |Δf_AM| < 0.05, rel_τ² < 0.10`; `0.5 dx`: `|ΔΦ| < 0.005, |Δf_AM| < 0.03, rel_τ² < 0.05`; 공통 바닥 교차·정확 `ROUND_HALF_EVEN` 층 환산·유지시간 `<= 0.5%`).
3. **3-시드 분산 보고 (`EVAL_M3_SEEDS`)**:
   - 대상 3팔(§3 역할 고정): `w1c_m3_mu25_v005_s{101,202,303}` (`Mach=0.005, μ=0.25, 6c, shift=0, full_mpm, 4/8/12`).
   - 3개의 상이한 시드(`101, 202, 303`) 및 정준 소문자 64-hex 다이제스트 기준 3개의 상이한 `pack_sha256`, 전 3팔 §4.0 공통 QC·실측 압력 동등성·물리/격자/속도/유지시간 일치를 검증한 뒤에만 `Φ`, `f_AM_top`, `τ²_bulk_fv`, `springback_pct`, `KE/W_ext`, 및 `a_real_over_a_am_diagnostic_only`의 평균/표본표준편차/최소/최대/CV%를 게시한다(1건이라도 위반 시 `m3_multiseed_valid = False`, `summary = null`).
4. **입계 면저항(`R_ASR`) 분리 사후 검증 (`ANALYZE_STATE`)**:
   - `w1c_m3_mu25_v005_s101.npz`, `w1c_m3_mu25_v005_8c.npz`, `w1c_m3_mu25_v005_6c_sh05.npz`, `w1c_m3_mu25_v0025_s101.npz`, `w1c_m3_mu00_v005_s101.npz`에 대해 `r_gb = 0`, `R_ASR = 3e-6 Ω·m²` (`σ_bulk = 0.3 S/m` 및 `1.0 S/m`)를 실행해 동일 `R_ASR` 기준 `6c` vs `8c`의 입계 저항 포함 `τ²` 격자 민감도를 기록한다.
