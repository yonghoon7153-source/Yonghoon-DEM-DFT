# Suyoung 3D Wave 1F — 길 `(ii)` 생산자 벽 BC 고침 뒤 `Model 3 (full_mpm)` 8c 기준 재자격 검증 사전등록 v2 (`lab20261014` · `Mach 0.0025`)

- **작성일**: 2026-12-09 (v1 초안 → **v2 1저자 12-09 *"권고대로"* 비준 + `W1E-RII-1209` / `W1F-LRP-1209` / `W1F-V2-1209` / `W1F-TOOLS-1209` 처분 반영**) · **작성**: agy 실무 창 (`agy/handoff-1209` · 바탕 `afd05b631`) · **지위**: **v2 결과 전 등록 — 결과 0 건 · GPU 투입 0 · 서버 실행 0 · 생산자(`w1f_route_ii_bc_v2`) 잠금 · 도구/ibb 블록 `W1F-TOOLS2-1209` 재확인 대기 · 발사 GO 전**
- **비준된 1저자 결정 (`W1F-Q1`–`W1F-Q5` = 모두 *"권고대로"*)**:
  - `W1F-Q1 = (A)` **뚜껑 `(b)` 두 단 속도 + 압력 제어 유지 (`--lid-control two_stage_servo`, 세대 `w1f_route_ii_bc_v2`, 기본 끔)** — `W1E-RII-P2-03` 및 `W1F-LRP-P2-03` 의 이중 클램핑 `Mach^{1/3}` (`1.837×`) 재집중 이론이 `(A)` 선택을 더 강하게 지지.
  - `W1F-Q2 = (가)` ④ 이동 팔 오프셋 **`0.125 0.125 0.0`** (`z = 0.0` · `"z 정렬 시험 안 함"`).
  - `W1F-Q3 = (가)` 선행 GPU 첫 확인 ⓪번 팔 포함 (`legacy` 기본 끔 8c s101 · 보고 전용).
  - `W1F-Q4 = (가)` 보류 ② 피복 · 계면 계층 1 + 계층 2 사후 `.npz` 모듈 (`diagnostic_only`, 관문 비투입 · `W1F-LRP-P2-01` 반영).
  - `W1F-Q5 = 일괄 확정` (`W1F-LRP-P2-02` · `P2-03` · `P3-02` · `P3-03` 반영).
- **고정 범위 라벨 (제안)**: `DEVELOPMENT_DATA_ONLY / WAVE1F_M3_8C_ROUTE_II_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `contact_area_role: "diagnostic_only"` · 회수 숫자 표지 = **"개발 자료 · 새 코드 세대 (길 (ii) 벽 BC 고침)"**
- **사후 설계 표지 (정직한 기록)**: 이 등록 초안은 Wave 1E 공식 회수(`SCIENTIFIC_HOLD`), agy 판정 `W1E-HOLD-1208` (`W1EH-P101` 바닥 · `W1EH-P102` 뚜껑), 단계 0 CPU 분해(`docs/data/suyoung_3d_wave1e_stage0_20261209/README.md` · 행 4 `ROUTE_I_OR_II_FIRST_AUTHOR`), 1저자 12-09 길 `(ii)` 결정 및 뚜껑 `(a′)` 단계 1 CPU 비교(`lidramp_stage1_report_20261209.md`)를 **본 뒤** 설계하는 새 코드 세대 등록이다.
- **선행 근거**:
  - Wave 1E 사전등록 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/preregistration.md` (팔 구조 · 문턱 · 재접촉 규칙 `(나)` · 물리 시계)
  - HOLD 뒤 계획 v2 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/plan_after_hold_v2_20261208.md` (§2 · §4 Q7(가) · §5-1–§5-3)
  - 길 `(ii)` 생산자 고침 보고 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/README.md` (§1–§11 · §10 Q1–Q12 · §10-1 1저자 *"다 권고대로"*)
  - 뚜껑 `(a′)` 단계 1 CPU 비교 보고 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/lidramp_stage1_report_20261209.md` (`lidramp_stage1_20261209.json` · `lidramp_local_bitcheck_20261209.json`)
  - 독립 반박 판정 2건 (Antigravity 판정 · Codex verified 아님): `docs/reviews/agy_review_route_ii_producer_20261209.md` (`W1E-RII-1209` · 조건부 GO · P1=0, P2=3, P3=3) · `docs/reviews/agy_review_w1f_lidramp_20261209.md` (`W1F-LRP-1209` · 조건부 GO · P1=0, P2=3, P3=3)
  - 보류 ② 피복 · 계면 흡수 근거: `CLAUDE.md` ★ 12-09 의도적 보류 목록 ② · 설계 메모 `docs/reviews/mpm_coverage_interface_design_memo_20261103.md` (§4-1 · §4-3 Q1–Q8 1저자 11-04 권고대로 · §5-1)
  - 원장 미결 도구 계약: `W1ES0-P201` (무결성 거부 검사 6종) · `W1ES0-P301` (`newline="\n"` 고정) (`docs/reviews/agy_review_w1e_s0_20261209.md`)
- **금지 · 격리**:
  - Wave 1C · 1D · 1E 자료, README, 평가기, 판정, 숫자는 **단 한 줄도 바꾸거나 재판정하지 않는다**.
  - 모든 등록 관문 문턱(QS · 정련 · 이동 · 짝 압력 · 목표 압력 · KE)은 **Wave 1D §5 = Wave 1E §4 그대로** 유지한다 (문턱 변경 0 건).
  - 옛 Wave 1C · 1D · 1E 팔 재사용 **0 건** (Q12 · 새 코드 세대 격리).
  - `scripts/mpm3d_compaction.py` · 2D 바이트 고정 파일 · Rint ② 파일 · `scripts/additives.py` 무변경.

---

## 0. 이번 등록이 닫는 것 / 닫지 않는 것

| 닫는 것 (Wave 1F 결과 전 고정 계약) | 닫지 않는 것 |
|---|---|
| 길 `(ii)` 새 코드 세대(`bc_fix_generation`) 의 바닥 BC (`--floor-bc k_floor`) 및 뚜껑 BC 결정 관문(Q1) | Wave 1C · 1D · 1E 공식 판정 · 숫자 · 평가기 (`scripts/suyoung_3d_wave1e*.py` 그대로) |
| 팔 목록 (선행 GPU 첫 확인 0번 + 본 관문 ①–⑥ + 보고 전용 ⑦–⑧) · `(x, y)` 만 이동(`"z 정렬 시험 안 함"`) | 12c 생산자 런 (Q9 · 다음 등록 후보) · z 방향 비정수 정렬 시험 |
| 16 오프셋 기하평균 `τ²` 주 추정량 · 비관통 HOLD 규칙 · Q4(`0.5`) vs Q5(`0.125`) 이동 오프셋 정합 | 3D 물리 결과 (`physics_result: false`) · `three_dimensional_go: false` |
| Q7 팔별 기술 관문 + 새 Wave 1F 도구의 `W1ES0-P201` (6종 무결성 거부) · `W1ES0-P301` (`newline="\n"`) 계약 | 탈압 규약(springback) 자체 개정 (Wave 1E Q7 그대로 · 탈압 쪽 보고 전용) |
| 보류 ② 피복 · 계면 보고 지표 (계층 1 영수증 + 계층 2 사후 `.npz` 기준 셋 `C_rigid/C_seed/C_end` · `ΔC` · SE–SE census · `diagnostic_only`) | STEP3 이온 막 솔브 (`r_gb` 물리 값 확정 · 보류 ② Q7) · 50kg D1–D3 별도 재구현 |
| 결과 전 예상 (방향만 · Q11) · 1저자 최종 확인 질문 (`W1F-Q1`–`W1F-Q5`) | Wave 1F 도구 코드 구현 및 GPU 발사 (1저자 비준 + `W1F-Q1` 뚜껑 확정 + 반박 리뷰 뒤) |

---

## 1. 새 코드 세대 · 벽 BC 계약 (길 `(ii)`)

### 1-1. 바닥 BC (고정 · `W1EH-P101` 해소 경로)

- **인자**: `--floor-bc k_floor` (기본값 `legacy` 는 옛 Wave 1E 커널 바이트 보존 · Wave 1F 본 팔 ①–⑧ 은 모두 `k_floor` 사용).
- **계약**: 호스트 정수 `k_floor = z_floor_base_cells + sz` 로 커널 정수 비교 `k <= k_floor` 를 수행하여 float32 바닥 누락(6c 면 2 vs 명목 3 · 12c 면 5 vs 명목 6)을 원천 제거한다. 호스트 단언 `k_floor * dx == z_floor_box` 로 실제 고정면 = 복셀 창 아래끝 = Φ 분모 = `z_bed` 보고 기준을 일치시킨다.
- **거부 (fail-closed · `v2` 정정 `W1E-RII-P2-01` / `W1F-LRP-P2-02`)**:
  - 현재 v1 생산자 (`452af29b...`) 에서 비정수 `sz` 는 `validate_bc_modes` 가 패킹 · Taichi 전 `ValueError` / CLI `rc = 2` 로 거부하나, `k_floor < 2` (예: `4c · sz = -1`) 는 `validate_bc_modes` 를 통과해 `import taichi` · 패킹 뒤 L3967 `resolve_k_floor` 에서 미포착 `ValueError` (CLI `rc = 1`) 로 종료된다 `[직접 재현]`.
  - **v2 구현 의무 (`w1f_route_ii_bc_v2`)**: `validate_bc_modes(..., cells_per_d_se=..., z_floor_base_cells=...)` 에 `k_floor < 2` 사전 검사를 넣어 비정수 `sz` 와 `k_floor < 2` **둘 다 패킹 · Taichi 진입 전 `ValueError` / CLI `rc = 2` 로 차단**하고, `4c · sz = -1` 회귀 단위 시험을 시험 먼저 추가한다.

### 1-2. 뚜껑 BC — **1저자 12-09 비준 확정: `(A)` 뚜껑 `(b)` (`--lid-control two_stage_servo`, 세대 `w1f_route_ii_bc_v2`)**

- 단계 1 `(a′)` CPU 7팔 비교(`lidramp_stage1_report_20261209.md`)에서 조건부 §11-5 규칙 판독은 **`A_PRIME_NO_REMOVAL` (0/4 후보)** 였고, 독립 반박 `W1E-RII-1209` (`P2-03`) 및 `W1F-LRP-1209` (`P2-03`) 가 이중 클램핑 이론상 `R2S` 도 `Mach 0.015 → 0.0025` 감속 시 90% 위상 폭이 **`1.837×` (`0.2278 → 0.1240 dx`, `Mach^{1/3}`) 좁아져 위상 집중이 오히려 날카로워짐**을 독립 실증했다.
- 이에 따라 1저자 12-09 *"권고대로"* 결정으로 **`W1F-Q1 = (A)` 뚜껑 `(b)`** 를 채택하며, **코드 구현 전에 아래 수학 · 제어 · `EVAL_W1F_QS` 계약을 결과 전 잠금한다**:
  1. **직교 분리 설계 (기본 끔 = 100% 비회귀)**:
     - 공간 벽 커널: `--floor-bc k_floor` · `--lid-bc linear` (`W = 1` 선형 가중, 계단 0 · 기존 v1 커널 그대로).
     - 시간 뚜껑 제어 (신규 인자, 기본 끔): `--lid-control {constant_v_fixed_hold, two_stage_servo}` (기본값 `constant_v_fixed_hold` → Wave 1E `legacy` 및 `v1` `(a)`/`(a′)` 와 CPU 1 스레드 바이트 100% 일치).
     - 새 코드 세대 표지: `bc_fix_generation = "w1f_route_ii_bc_v2"` (`--lid-control two_stage_servo` 일 때만; 기존 `v1` 인자 조합은 `w1f_route_ii_bc_v1` 유지).
  2. **2단 속도 가압 (Stage 1 → Stage 2 단방향 래치)**:
     - Stage 1 (빠른 접근): 명목 속도 `v_wall` (`Mach 0.0025`; 반속 QS 짝 ② 는 `Mach 0.00125`) 로 하강.
     - Stage 2 (저속 접근 · 단방향 래치): `por_fr <= por0 - 0.05` ∧ 프레임 평균 `p_top >= lid_slow_trigger_frac * target_gpa` (고정 기본값 `lid_slow_trigger_frac = 0.75`, 즉 `0.30 GPa` 목표 시 `0.225 GPa`) 를 처음 넘으면 단방향 래치로 **`v_slow = lid_slow_factor * v_wall`** (`lid_slow_factor = 0.25`, 즉 `v/4`) 로 전환해 목표 도달 (연속 3 프레임 `p_top >= target_gpa`, 기존 Wave 1E 판정식 그대로) 까지 가압한다.
     - **QS 속도비 보존**: Stage 1 (`v_wall`) 과 Stage 2 (`0.25 * v_wall`) 모두 `platen_mach` 에 정확히 선형 비례하므로, 반속 팔 ② (`Mach 0.00125`) 는 두 구간 모두 기준 팔 ① (`Mach 0.0025`) 의 **정확히 `0.50×`** 를 유지한다 (`v_wall` 비 및 `v_slow` 비 모두 `[0.49, 0.51]`).
  3. **압력 제어 유지 (Stage 3 · 서보 유지 · `EVAL_W1F_QS` 유지 시간 식 잠금)**:
     - **물리 유지 시간 고정 (`EVAL_W1F_QS` 잠금)**: 유지 총 물리 시간 `t_hold_phys = hold_steps_eff * dt` 는 기존 물리 시계(`clock_ref_cells_per_d_se = 6`) 그대로 고정하며, `EVAL_W1F_QS` 의 유지 시간 검사는 **`|t_hold_phys(①) − t_hold_phys(②)| / t_hold_phys(①) <= 0.5%`** (동일 물리 시계 · `<= 0.5%`) 로 잠근다.
     - **호스트 결정적 비례 서보 (GPU 추가 atomic 0)**: 유지 단계의 각 프레임(`n_sub_h` 부분 걸음, `sub_n` 단위)마다 직전 프레임 평균 위판 압력 `p_top_prev` 로 다음 프레임 뚜껑 속도를 호스트에서 갱신한다:
       - `err = (target_gpa - p_top_prev) / target_gpa`
       - `v_servo = clip(-lid_servo_kp * err * v_slow, -v_slow, +v_slow)` (고정 기본값 `lid_servo_kp = 0.5`, 최대 서보 속도 `|v_servo| <= v_slow = 0.25 * v_wall`; `z_lid` 는 `z_floor_box + 3 * dx` 아래로 내려가지 않으며 상한 `z_lid_init` 안).
       - `w_ext_load` 에는 유지 구간 부호 있는 일 `p_top_frame * box_area * (-v_servo * dt * n_sub_h)` 를 합산해 `KE / W_ext` 에너지 일관성을 유지한다.
     - **유지 끝 측정 · 수렴 관문**: 유지 마지막 25% 프레임 평균 `p_top_hold_last25`, `p_bot_hold_last25`, `hold_pressure_rel_err_end = |p_top_hold_last25 - target_gpa| / target_gpa` 및 유지 끝 뚜껑 높이 `z_after_load = z_lid` (`z_bed_load_um` · `vox_load` · `.npz` 는 유지 끝 `z_after_load` 기준!) 를 영수증에 기록한다. 목표 압력 편차 `< 15%` 및 짝 압력 동등성 `< 10%` 문턱은 Wave 1E 그대로 적용한다.
     - **참고 (규약 변화 표지)**: 유지 규약이 고정 높이 → 압력 제어 유지로 바뀌므로 `τ²` 측정 상태가 Wave 1E 와 다르며, Wave 1E 숫자와 섞지 않는다.
  4. **구현 · 검증 관문 (GPU 발사 전 필수 · `W1FV2-P2-04` 실측 정합)**:
     - 시험 먼저 (실패 재현 → 구현 → 통과: `k_floor < 2` 사전 `rc=2` 거부 · `.npz` `floor_plane_box` 1:1 정렬 · `two_stage_servo` 단방향 래치/서보 속도 상한/유지 물리시간 일치 · 기본 끔 1 스레드 CPU 비트 증명 `legacy == 66c2349de` · `v1 == 452af29b`) → 작은 CPU 침대(`2.5 × 2.5 × 3.0 µm` · 8c) 검증 완료: 실무 `Mach 0.015 / 0.0075` (`w1f_v2_lid_servo_cpu_check_20261209.json`) + 독립 반박 `W1F-V2-1209` 생산 속도 프로브 `Mach 0.0025` (`B3_m0025`: `FB = 0.00%`, `hold_err = 7.68% < 15%`, `KE_AM/W_ext = 3.8e-5`, `lid_spikes >= 8 MPa = 0` · `taichi_cpu_repro_summary.txt`) → `M6` (`R` · 순열 `p`) 및 Stage 1 / Stage 2 (과도·정상) 분리 진단은 `scripts/suyoung_3d_wave1f.py` 사후 Q2 진단 모듈에서 산출 (`W1FV2-P2-04`).

### 1-3. 생산자 · 도구 핀 격리 (Q10 · Q12)

- **확정 `w1f_route_ii_bc_v2` 생산자 파일 SHA-256 (`two_stage_servo` + `W1E-RII-P2-01/02` 구현 및 1 스레드 CPU 비트 증명 완료 · `stage4_dev` · `additives` 무변경)**:
  - `scripts/suyoung_3d_am_benchmark.py`: 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de *(v1 기준 452af29b167ca9c5a64759c18519d91b115749c3469ca3ab4f8dbac9524e0e3a 대비 `legacy` 및 `v1` 600걸음 1 스레드 CPU 영수증·`.npz` 바이트 완전 일치 확인 · 근거 `w1f_v2_lid_servo_cpu_check_20261209.json`)*
  - `scripts/suyoung_3d_stage4_dev.py`: 3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22
  - `scripts/additives.py`: e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a
- **Wave 1E 도구 무변경 (Q10)**: `scripts/suyoung_3d_wave1e.py` · `scripts/suyoung_3d_wave1e_stage0.py` · `scripts/make_suyoung_3d_wave1e_stage0_blocks.py` 와 그 시험은 Wave 1E 세대(`66c2349de`) 기록 보존을 위해 손대지 않는다. Wave 1F 실행기 · 평가기 · 16오프셋 후처리기 · ibb 블록 생성기는 **새 파일(`scripts/suyoung_3d_wave1f.py` 등)** 로 작성해 Wave 1F 최종 생산자 SHA-256 에 핀한다 (시험 먼저).
- **재사용 금지 (Q12)**: 새 코드 세대이므로 Wave 1C · 1D · 1E 의 어떤 팔도 관문 비교에 재사용하지 않는다.

---

## 2. 팔 목록 · GPU 첫 확인 · 시간 어림 (Q3 · Q4 · Q8 · Q9 · Q12)

### 2-1. 선행 GPU 첫 확인 팔 (0번 · Q8 · 보고 전용)

| # | 팔 이름 (제안) | 벽 BC | μ_AM_SE | Mach | cells | shift | seed | 역할 | 어림 [추정] |
|---:|---|---|---:|---:|---:|---|---:|---|---|
| ⓪ | `w1f_gpu_bitcheck_legacy_8c_s101` | `floor_bc=legacy`, `lid_bc=legacy` (두 고침 끔) | 0.25 | 0.0025 | 8 | `(0.0, 0.0, 0.0)` | 101 | **GPU 첫 확인 (Q8 · 보고 전용)** — 새 생산자 기본 끔 경로가 GPU(CUDA) 에서 Wave 1E ① 영수증 대비 같은 입력 GPU 재실행 폭(`τ²` 0.004–1.63 % · 진단 S3) 안인지 확인 | ≈ 2.3–2.9 GPU-h [추정] |

- CPU 1 스레드 비트 증명(`bitproof_bcfix.py` · `lidramp_bitcheck.py`)은 GPU atomic 비결정성을 덮지 못하므로, ⓪ 번 팔을 본 관문과 분리된 보고 전용 확인으로 둔다.

### 2-2. 본 관문 팔 ①–⑥ 및 보고 전용 팔 ⑦–⑧ (Q3 · Q4 · Q9)

공통 조건(Wave 1E §2-5 그대로): RVE `20 × 20 × 18 µm` · AM 16 · SE 2,555 · `80:20 wt%` · `--am-model full_mpm` · `--dens-gen lab20261014` (AM 4.85 · SE 1.64 g/cm³ = 랩 표준값 · 진밀도 미확인) · `k_am 4` · `k_se 8` · `n_fields 12` · 목표 `0.30 GPa` · `--damp-load-dev 0.0` · `--damp-unload 0.05` · `--voxel-downsample 1` · `--max-load-steps 480000` · `--save-state .npz` · 물리 시계 (`clock_ref_cells_per_d_se = 6`) · 떨어짐 문턱 `1e-4 GPa` · `--floor-bc k_floor` · 뚜껑 BC = `W1F-Q1` 확정값.

| # | 팔 이름 (제안) | μ_AM_SE | Mach | cells | `--grid-origin-shift` | seed | 역할 | 어림 [추정 · 고정 높이 기준] |
|---:|---|---:|---:|---:|---|---:|---|---|
| ① | `w1f_m3_mu25_v0025_8c_s101` | 0.25 | 0.0025 | 8 | `0.0 0.0 0.0` | 101 | **주 기준팔** (QS `v` · 정련 · 이동 · 시드 101) | ≈ 2.35 h |
| ② | `w1f_m3_mu25_v00125_8c_s101` | 0.25 | 0.00125 | 8 | `0.0 0.0 0.0` | 101 | **QS 반속 짝** | ≈ 5.4–7.0 h |
| ③ | `w1f_m3_mu25_v0025_10c_s101` | 0.25 | 0.0025 | 10 | `0.0 0.0 0.0` | 101 | **8c → 10c 정련** | ≈ 5.3–5.9 h |
| ④ | `w1f_m3_mu25_v0025_8c_shxy` | 0.25 | 0.0025 | 8 | **`0.125 0.125 0.0`** *(1저자 확정 · `W1F-Q2`)* | 101 | **8c `(x, y)` 이동 관문** (`"z 정렬 시험 안 함"` 표지) | ≈ 2.45 h |
| ⑤ | `w1f_m3_mu25_v0025_8c_s202` | 0.25 | 0.0025 | 8 | `0.0 0.0 0.0` | 202 | **3 시드 (s202)** | ≈ 2.46 h |
| ⑥ | `w1f_m3_mu25_v0025_8c_s303` | 0.25 | 0.0025 | 8 | `0.0 0.0 0.0` | 303 | **3 시드 (s303)** | ≈ 2.32 h |
| ⑦ | `w1f_m3_mu25_v0025_6c_s101` | 0.25 | 0.0025 | 6 | `0.0 0.0 0.0` | 101 | **보고 전용 6c** (바닥 `k=3` 교정 뒤 첫 깨끗한 6c→8c→10c 증분비 `R`) | ≈ 0.81 h |
| ⑧ | `w1f_m3_mu00_v0025_8c_s101` | 0.00 | 0.0025 | 8 | `0.0 0.0 0.0` | 101 | **보고 전용 μ=0** (8c 마찰 기준) | ≈ 2.53 h |

- **Q4 vs Q5 이동 오프셋 정합 지적 (`W1F-Q2`)**:
  - `bcfix_route_ii_20261209/README.md` §10 Q4 문안은 `--grid-origin-shift 0.5 0.5 0.0` 을, §10 Q5 문안은 `계획 v2 Q5 (가) (16 오프셋 기하평균 · 이동 0.125 dx)` 를 병기했다.
  - 16 오프셋 격자 `{0, 0.25, 0.5, 0.75}² dx` 위에서 `(0.5, 0.5)` 이동은 16 오프셋 격자 자기 자신으로 매핑되므로(주기 이동 불변), 복셀 위상 불변성까지 어긋나게 시험하려면 `plan_after_hold_v2_20261208.md` §4 Q7(가) 의 **`0.125 0.125 0.0`** 이 수학적으로 정합하다.
  - **권고 (`W1F-Q2`)**: Q5 (16 오프셋 기하평균) 를 주 추정량으로 쓰므로 ④ 이동 인자를 **`0.125 0.125 0.0`** 으로 맞춘다 (`z = 0.0` 고정 · `"z 정렬 시험 안 함"` · 정수 `sz = 1` 팔 제외 = Q4 그대로).
- **12c 제외 (Q9)**: 바닥 고침으로 12c 가 가능해졌으나 한 팔 ≈ 12.6 h [추정] 비용으로 이번 등록에는 넣지 않고 다음 등록 후보로 둔다.
- **기계 · 시간 어림 (`v2` 보완 `W1F-LRP-P3-03` · `W1F-TOOLS-P1-05` · `P3-02` 확정 잠금)**: `ibb` RTX 3090 (`--qos=rtx3090-5`, `--gres=gpu:rtx3090:3`, `--cpus-per-task=60`, `--time=24:00:00`, 1노드 3장 · 제출 시점 `sinfo` · `squeue` 확인 필수). 고정 높이 기준 본 8팔 ≈ 23.5–28 GPU-h + ⓪번 팔 ≈ 2.3–2.9 GPU-h (2단 서보 `1.07–1.26×` 최악 반영 시 총 ≈ 30–38+ GPU-h [추정]). 3-GPU LPT 레인 배치(`run_wave1f_ibb.sh` · `w1f_ibb.sh` 잠금): **GPU0 = ②→⑥→⑦** (최악 ≈ 12.7 h), **GPU1 = ③→①→⓪** (최악 ≈ 12.8 h), **GPU2 = ⑧→⑤→④** (최악 ≈ 9.4 h) — `--time=24:00:00` 으로 ≈ 2× 여유 확보.
- **사후 `ANALYZE_STATE` (입계 면저항 · 보고 전용)**: ① ② ③ ④ `.npz` × `{r_gb = 0, R_ASR = 3e-6 Ω·m² @ σ_bulk 0.3, 1.0 S/m}` = 12건 (Wave 1E §3 그대로).

---

## 3. 관문 · 문턱 · `τ²` 주 추정량 · 재접촉 규칙 (Q5 · Q6)

### 3-1. 관문 문턱 (Wave 1D §5 = Wave 1E §4 그대로 · 변경 0 건 · 정확 십진 엄격 `<` · `W1FV2-P2-02` 열·분모 1:1 잠금)

- **`W1FV2-P2-02` 결과 전 1:1 잠금 (평가기 `scripts/suyoung_3d_wave1f.py` 고정)**:
  - **주 관문 `Φ` 열**: **`phi_deformed_j_load`** (`voxel_load` · `τ²_geom16` 과 유지 끝 시점 일치 · 보조 열 `phi_at_target` 는 보고 전용으로 항상 병기).
  - **주 관문 `f_AM` 열**: **`f_am_top_hold_end`** (보조 열 `f_am_top_at_target` 는 보고 전용으로 항상 병기).
  - **목표 압력 편차 `< 15%` 적용 대상**: **`at_target` (`p_top_at_target_gpa`, `p_bot_at_target_gpa`) 및 `hold_last25` (`p_top_hold_last25_gpa`, `p_bot_hold_last25_gpa`) 양쪽 모두** `|p − target_gpa| / target_gpa < 0.15`.
  - **짝 압력 동등성 `< 10%` 분모**: **`target_gpa` (`0.30 GPa`) 로 단일 고정** (`|p_A − p_B| / target_gpa < 0.10`, 개별 팔 압력 분모 사용 금지).
  - **높이 교차검증 분리 (`W1FV2-P2-01` · `W1F-TOOLS-P1-02`)**: `suyoung_3d_wave1f.py` 는 레거시 `_extract_load_target_height_interval_um` 을 호출하지 않고 바닥면 차감 높이 기준 목표 도달(`[trace[load_target][-1].z_lid_um, (z_at_target_box - z_floor_box) * lx_um]`)과 유지 끝(`[trace[hold_servo][-1].z_lid_um, (z_after_load_box - z_floor_box) * lx_um, z_lid_load_target_um, voxel_load.vox_grid[2] * dx_um, npz.z_after_load]`) 높이를 분리 검증한다.
  - **서보 인자 엄격 핀 (`W1FV2-P2-03`)**: 본 팔 ①–⑧ 전부 `lid_control == "two_stage_servo"`, `lid_servo_kp == 0.5`, `lid_slow_trigger_frac == 0.75`, `lid_slow_factor == 0.25`, `floor_bc == "k_floor"`, `lid_bc == "linear"`, `lid_ramp_cells is None`, `w_ext_load > 0` 을 강제하고 `W_ext(hold_servo) / W_ext(load)` · `hold_servo_max_abs_v_over_vslow` 를 진단 QC 로 보고한다.

1. **`EVAL_W1F_QS` (① ↔ ②)**: `|ΔΦ| < 0.01` · `|Δf_AM| < 0.05` · `rel_tau2 < 0.05` · 속도비 `[0.49, 0.51]` (Stage 1 `v_wall` · Stage 2 `v_slow` 모두) · 같은 충전 · 물리 유지 시간 `|t_hold_phys(①) − t_hold_phys(②)| / t_hold_phys(①) <= 0.5%` (§1-2.3 잠금) · KE 감소비 및 속도 지수 보고 (`< 3.0` 시 미끄러짐 섞임 표지).
2. **`EVAL_W1F_GRID_SHIFT`**:
   - 정련 (① ↔ ③): `|ΔΦ| < 0.01` · `|Δf_AM| < 0.05` · `rel_tau2 < 0.10`.
   - 이동 (① ↔ ④ · `(x, y)` 만 `0.125 0.125 0.0`): `|ΔΦ| < 0.005` · `|Δf_AM| < 0.03` · `rel_tau2 < 0.05` · 8c `dx` 이동 진단 표지 (`shift_d_phi >= 0.005` ∧ `0.35 <= |Δh/dx_8| <= 0.65` → 표지만; 참고 `v2` `W1F-LRP-P3-03`: 이 표지는 Wave 1E `sz = 0.5` 바닥 오프셋 진단을 계승한 것이며 `sz = 0.0` 에서는 과거 바닥 오프셋 원인이 없음을 병기).
   - 보고 전용 ⑦ (6c): 세 수준 증분 (`6c → 8c → 10c`) 및 `R = |d68| / |d810|` 보고 (문턱 없음 · 게이트 비투입).
3. **`EVAL_W1F_SEEDS` (① · ⑤ · ⑥)**: 평균 · SD · CV% · `tau2` 로그 통계 · 서로 다른 `pack_sha256` 셋 · 짝마다 압력 동등성 `< 10%` (`p_top` · `p_bot` · `p_mean`).
4. **기계 공통**: `0 <= KE_AM/W_ext < 0.01` · `0 <= KE_SE/W_ext < 0.01` · `reached_target` · 목표 압력 편차 `< 15%` · 비교 짝 압력 동등성 `< 10%` · 3 프레임 목표 판정 (Wave 1E §4 그대로).
5. **수송 분리 게시**: 기계 판정 (`mechanical_verdict`) ↔ 수송 판정 (`transport_verdict`) 분리 게시 · 둘 다 닫혀도 `three_dimensional_go: false`.

### 3-2. `τ²` 주 추정량 (Q5 · 결과 전 고정)

- **주 추정량**: 각 팔의 유지 끝 `load` 상태 `.npz` 에 대해 `(x, y)` 면 안 주기 이동 `(δx, δy) ∈ {0, 0.25, 0.5, 0.75}² dx` **16 오프셋** 에서 `compute_voxel_metrics_and_tau2` 를 실행해 얻은 `tau2_bulk_fv` 의 **기하평균** `τ²_geom16 = exp((1/16) Σ ln τ²_m)`.
- **비관통 fail-closed 규칙 (계획 v2 §4 Q7(가))**: 16 오프셋 중 **단 하나라도** 비관통(`se_percolating == false` 또는 `σ_rel == 0`) 이거나 FV 미수렴(`fv_converged == false`) 이면 그 팔의 `τ²_geom16` 는 **정의되지 않음 (`None`)** 으로 두고, 해당 팔이 포함된 모든 수송 관문을 **`SCIENTIFIC_HOLD` (미수렴이면 `TECH_ERROR`)** 처리한다 (비관통 오프셋을 평균에서 제외하지 않는다).
- **병기 (보고 전용)**: 단일 원점 `(0, 0)` 의 `τ²_single`, 16 오프셋 `CV%` · `min/max`, 그리고 `mean(φ_SE) / mean(σ_rel)` 비를 함께 보고한다.
- **1칸 굴림 자기 시험 (`C1R` · `v2` 보완 `W1F-LRP-P3-03`)**: ① 팔에 대해 `(1, 1)` 칸 주기 굴림 동치(`roll_check`)를 필수 기술 검증으로 포함하며, `EXACT` 또는 `WITHIN_TOL` (`|Δτ²|/τ² <= 1e-6`, `|Δφ_SE| <= 1e-6`) 일 때만 통과(불일치 시 `TECH_ERROR`)로 판정한다.

### 3-3. 재접촉 규칙 (Wave 1E §5-3 `(나)` 그대로)

- 엄격 탐지 · 문턱(`1e-4 GPa`) · `status` 유지 · 오직 `'재접촉만 있는 INCOMPLETE'` 1종만 누름 쪽 게이트 자격을 유지하고 탈압 쪽 관측량(`springback_pct`, `phi_after_unload_bed`, `z_bed_unload_um`, `voxel_unload.*`) 은 `UNLOAD_RECONTACT_HOLD` 표지 · 그 밖의 `AM_3WAY_INCOMPLETE` 또는 내부 불일치 = `TECH_ERROR` · 재접촉 자동 재실행 금지 (`auto_rerun_on_recontact: false`).

---

## 4. 기술 관문 (Q7 · Q2) 및 새 Wave 1F 도구 무결성 계약 (`W1ES0-P201` · `W1ES0-P301`)

### 4-1. 팔별 기술 관문 (Q7 · 하나라도 어긋나면 해당 팔 `TECH_ERROR` · 판정 없음)

| 항목 | 검사 조건 (fail-closed) |
|---|---|
| BC 세대 · 모드 표지 | 본 팔 ①–⑧: 영수증 `bc_fix_generation` == 등록 세대 · `floor_bc == "k_floor"` · `lid_bc` (및 경사/압력유지 키) == `W1F-Q1` 확정값. 선행 ⓪번 팔: BC 키 부재(`legacy` 기본 끔). |
| 바닥 고정면 정합 | `floor_plane_k == z_floor_base_cells + sz` (정수) · `floor_plane_box == z_floor_box` (영수증 6자리 반올림 일치) · 비정수 `sz` 거부. |
| `.npz` BC 표지 정합 (`v2` 정정 `W1E-RII-P2-02` / `W1F-LRP-P2-02`) | 상태 `.npz` 에 동일 BC 표지 멤버 존재. 세대별 정밀 매핑: `v1` `(a)` (`k_floor+linear`) = 영수증 **5키** vs `.npz` **4멤버** (`floor_plane_box` 는 영수증 전용) · `v1` `(a′)` (`R2S` 등 경사 켬) = 영수증 **7키** vs `.npz` **6멤버** (`+ lid_ramp_cells, lid_ramp_shape`) · `legacy+linear` = 영수증 `floor_plane_k = None` vs `.npz` `floor_plane_k = -1` (`int32` sentinel). **`v2` (`w1f_route_ii_bc_v2` · `two_stage_servo`) 구현 시 `.npz` 에 `floor_plane_box` 및 `lid_control` 키도 함께 저장해 영수증과 1:1 일치시킨다** (`legacy` 및 `v1` 멤버는 무변경). |
| 바닥 투과 금지 | 누름 뒤 최저 물질점 `z_min >= z_floor_box - 0.6 * dx` (`.npz` 입자 좌표로 사후 검증 · 바닥 누락 방지). |
| Wave 1E 공통 기술 검증 | Wave 1F 라벨 · `physics_result/stage3_go/three_dimensional_go == false` · `dens_gen == "lab20261014"` · `n_se == 2555` · `voxel_load.downsample_used == 1` (`W1DE-P201` 고침) · `state_npz_sha256` 일치 · `v_wall` `<= 0.01%` · `0 <= KE` · `nonfinite_count == 0` · `fv_converged` · `se_grain_ids_valid` · 등록 역할 1:1. |
| **Q2 사후 표지 뚜껑 위상 진단 (`v2` 정정 `W1E-RII-P2-03` / `W1F-LRP-P2-03` / `W1FV2-P2-04` · 보고 전용)** | `suyoung_3d_wave1f.py` 가 가압 trace 를 **`Stage 1` · `Stage 2 (래치 직후 과도 창)` · `Stage 2 (정상 구간)`** 으로 분리 집계해(`W1FV2-P2-04` 래치 4× 감속 반동과 격자면 통과 분리), 등록 b3(첫 ¼ 몰림 · 단측 `n ≥ 4`, `binom_tail < 0.01`), 어느 ¼ 칸이든 몰림(`4 × binom_tail < 0.01`, 실효 최소 건수 `n ≥ 5`), 및 **M6 위상 벡터 `R` · 순열 `p`** 를 사후 진단 보고 열로 함께 기록한다 (판정 문턱 아님 · 사후 표지). |

### 4-2. 새 Wave 1F 도구 필수 무결성 계약 (`W1ES0-P201` 6종 거부 + `W1ES0-P301` LF 고정)

새로 작성할 Wave 1F 도구(`scripts/suyoung_3d_wave1f.py` · 16오프셋 후처리기 · 보고 생성기 · ibb 블록 생성기)는 **시험 먼저** 아래 7개 불변식을 모두 통과해야 한다:

1. **[`W1ES0-P201` #1 · 시험 전용 영수증 거부]**: `label` 이 `TEST_ONLY*` 이거나 `registry_overridden == True` 인 영수증이 보고/평가에 들어오면 `rc = 2, status = "REFUSED"` 로 즉시 거부.
2. **[`W1ES0-P201` #2 · 자기 도구 SHA-256 직접 대조]**: 영수증 간 `tool_sha256` 일치만 보지 않고, **실행 중인 도구 파일 자체의 `sha256_file(__file__)` 와 직접 대조**하여 양측이 동시에 변조된 영수증도 거부.
3. **[`W1ES0-P201` #3 · `case_plan_sha256` 직접 대조]**: 영수증의 `case_plan_sha256` 을 등록된 팔/오프셋 계획의 재계산 해시와 직접 대조하여 불일치 시 거부.
4. **[`W1ES0-P201` #4 · `producer_sha256` 3파일 직접 대조]**: `producer_ok` 불리언을 신뢰하지 않고 영수증의 `producer_sha256` 딕셔너리 3항목(`suyoung_3d_am_benchmark.py`, `suyoung_3d_stage4_dev.py`, `additives.py`)을 등록 상수 `WAVE1F_PRODUCER_SHA256` 과 직접 대조하여 불일치 시 거부.
5. **[`W1ES0-P201` #5 · 입력 전후 SHA-256 · 비공집합 · `registry_sha256` 직접 대조 (`v2` 보강 `W1F-LRP-P3-02`)]**: `inputs[]` 가 **비공집합이며 등록된 기대 입력 개수·역할 목록과 1:1 일치**하는지 먼저 확인(공허 `all([]) == True` 차단)한 뒤, 전 항목에 대해 `sha256 == sha256_expected == sha256_after` 및 `sha256_ok == True` 를 대조하고, `registry_sha256` 도 재계산해 대조하여 불일치 시 거부.
6. **[`W1ES0-P201` #6 · `derived` 복사 금지 · 원 `results[]` 직접 재계산]**: 보고 생성기(`derive_report` / `EVAL`)가 영수증 안 사전 계산 `derived` 를 복사하지 않고 원 `results[]` / 원 팔 영수증에서 모든 파생 지표 · 짝 비교 · 시드 통계를 **직접 재계산**하며, 영수증 `derived` 와 불일치 시 `rc = 2, status = "REFUSED"` 로 거부.
7. **[`W1ES0-P301` · `newline="\n"` 고정]**: 모든 JSON · CSV · 텍스트 원자적 쓰기 함수(`_write_json_atomic` 등)에 `encoding="utf-8", newline="\n"` 을 명시하고, Windows/Linux 모두 CRLF 0 줄을 단위 시험으로 강제한다.

- **단위 시험 요건**: 위 #1–#6 각각에 대해 **변조 반례 6/6 이 `rc = 2, status = "REFUSED"` 를 내는지** 검증하는 회귀 시험 + #7 CRLF=0 시험을 도구 구현 전에 먼저 작성한다.

---

## 5. 보류 ② 흡수 — 피복 · 계면 보고 지표 (`diagnostic_only` · 관문 비투입)

- **근거**: `CLAUDE.md` ★ 12-09 의도적 보류 ② (*"Ⓑ 피복 · 계면 설계 구현 = 따로 하지 않음 · 보고할 피복 · 계면 지표는 Wave 1F 등록에 넣음"*) · 설계 메모 `docs/reviews/mpm_coverage_interface_design_memo_20261103.md` (§4-1 · §4-3 Q1–Q8 1저자 11-04 *"ㅇㅇ 권고대로"* · §5-1).
- **엄격한 역할 격리 (R6-A01 계승)**: 아래 모든 피복 · 계면 지표는 **`contact_area_role: "diagnostic_only"`, `contact_area_gated: false`** 로 고정한다. 관문 문턱은 없으며 기계/수송 GO/HOLD 판정에 절대 넣지 않는다.

### 5-1. 계층 1 — 생산자 영수증 기본 출력 (추가 생산자 변경 0)

모든 Wave 1F 팔의 `voxel_load` (및 보고 전용 `voxel_unload`) 에 이미 기록되는 아래 열을 요약 표에 정리해 보고한다 (`scripts/suyoung_3d_am_benchmark.py:1368–1384`):
- `a_real_over_a_am` (= `a_real_physical_over_a_am`, coarea 법선 보정 AM–SE 접촉 분율) · `a_real_um2` (= `a_real_physical_um2`)
- `a_real_voxel_adj_over_a_am` · `a_real_voxel_adj_um2` (6-이웃 복셀 면 인접 대조치)
- `am_se_face_dir_um2` · `am_se_voxel_face_dir_um2` (x · y · z 축별 접촉 면적 이방성)
- `phi_se_voxel` · `phi_am_voxel` · `eps_voxel` · `eps_z_10bins`

### 5-2. 계층 2 — 사후 `.npz` CPU 피복 · 계면 보고 모듈 (`W1F-Q4` 확정 · `v2` 정정 `W1F-LRP-P2-01` · 생산자 무변경 · 시험 먼저)

설계 메모 `mpm_coverage_interface_design_memo_20261103.md` §4-1 · Q1–Q8 의 핵심 계약을 **생산자를 수정하지 않는 사후 CPU 분석 도구**로 산출한다. **`[v2 정정 · W1F-LRP-P2-01]`** 생산자 `.npz` 는 유지 끝 `load` 및 `ul` 상태만 저장하며 초기 씨앗 좌표와 충전 재생성 인자 6종(`d_se_um`, `am_wt_frac`, `n_am_target`, `d_am_um`, `am_clear_um`, `se_clear_um`)을 담지 않으므로, **사후 계층 2 모듈은 (상태 `.npz` + 짝 영수증 JSON + 등록 팔 표) 세 입력을 함께 받아** `prepare_shifted_3way_initial_state` 로 초기 씨앗 상태를 결정적으로 재생성하고, **`pack_sha256` · `n_pts_se` · `n_pts_am` · `z_floor_box` · `am_centers_init_um` 전 항목이 일치하지 않으면 fail-closed (`rc = 2, REFUSED`) 로 거부**한다:

| 보고 열 묶음 | 정의 (설계 메모 §4-1 · Q1–Q8 · `full_mpm` 정밀화 준수) | 해소하는 기존 결함 |
|---|---|---|
| **피복 주 값 `C(0)` 기준 셋 (`full_mpm` 정의 고정)** | 분모 = **AM 자유 표면** (AM–AM 가림/공유면 제외 · `x, y` 최소 영상 · `z` 비주기) · 간격 `b = 0` (닿음): **`C_rigid(0)`** (재생성 초기 AM–SE 강체 구면 해석 cap) · **`C_seed(0)`** (재생성 초기 씨앗의 동일 복셀 래스터 `sid_vox_seed`) · **`C_end(0)`** (유지 끝 `load` 상태의 **변형 `full_mpm` 복셀 장 `sid_vox_load`** 기준 AM\|SE 접촉 분율 — AM 자유 표면 = `am_gids` 기반 AM–AM 공유면을 제외한 AM 복셀 외면; 보조 대조치로 강체 근사 구 `am_centers_load_box`/`am_radii_box` 기반 `C_end_rigid_proxy(0)` 병기) | `MPMC-01` (닿음 정의) · `O2` (자유 표면 분모) · `MPMC-03` (`x, y` 주기) · `W1F-LRP-P2-01` (`full_mpm` 변형 AM 정의) |
| **소성 증가분 · 이산화 치우침** | **`ΔC = C_end(0) − C_seed(0)`** (MPM 소성 감싸기 고유 몫) · **`bias_seed = C_seed(0) − C_rigid(0)`** (이산화 치우침) 를 항상 나란히 병기 | `MPMC-02` (씨앗 치우침 분리) |
| **보조 근접 띠 (선택)** | 필요 시 `hertz` · `tabor` 명칭을 폐기하고 **`near_b_<µm>`** (예: `near_b_1dx`) 로 격자 폭 `dx` 와 함께 병기 | `O1` (격자 유산 명칭 충돌) |
| **AM\|SE · SE–SE 계면 census** | 실제 `.npz` 멤버 **`se_gids`** (점 단위) 및 **`vox_se_gid_load` / `vox_se_gid_ul`** (복셀 단위 · `max <= 2^31 − 1` 인 `n_se = 2,555` 에서 `int32` 저장, 그 이상 `int64` · R1-03 불변 할당) 기반으로 이웃 셀 면 집합 `F_AM_SE` · `F_SE_SE(i,j)` 추출 → `A_raw = \|F\|·dx²`, 법선/coarea 보정 면적 `A_n`, 접촉 쌍 수, 등가 접촉 반경 비 `a_eq/dx` 분포, 16개 `(x, y)` 오프셋에서의 피복 · 계면 `CV%` 보고 (**기하 census 전용 · 막 솔브 없음** = Q7 준수) | `VX4` (Voronoi 공극 과대 배제) · `G2` (계단 면적 병기) · `W1F-LRP-P2-01` (실 멤버명 · dtype 정정) |
| **결손 상 표지** | 침대에 존재하지 않는 상(예: 단일 AM 시 빈 상)은 `0.0` 이 아닌 **`null` (`None`)** 로 기록 | `WEB-10` |

- **사후 모듈 필수 단위 시험 (설계 메모 §5-1 준용 · `v2` 보강 `W1F-LRP-P2-01` · 실제 `.npz` 열람 전 통과 필수)**:
  - `T1` (AM–SE 구면 cap 손풀이 일치) · `T2` (`h` 사다리 치우침 검증) · `T4` (`x, y` 반상자 주기 이동 불변) · `T5` (`z` 비주기 판별) · `T7` (`(1,0,0)/(1,1,0)/(1,1,1)` 계단 보정 확인) · `T8` (공극 너머 거짓 계면 0) · `T12` (무변형 끝 상태 `ΔC == 0`) · **`T13` (씨앗 재생성 가드: `pack_sha256` · 점 수 · `z_floor_box` · `am_centers_init_um` 불일치 및 `se_gids` 순열 변조 거부)** · `T14` (없는 상 `None`) + 변이 시험(가림 제외 끔 · 주기 끔 · 씨앗 빼기 끔 각각 실패 확인).
- **문헌 대조 한정어**: 본 3D 구면 접촉 피복 `C(0)` 및 `a_real_over_a_am` 은 문헌의 2D SEM 단면 피복과 다른 물리량이며, 2D 단면 · 해상도 띠를 맞추기 전에는 나란히 수치 비교하지 않는다.

---

## 6. 결과 전 예상 (Q11 · 판정 아님 · 결과 뒤 문턱 불변)

1. **SEEDS 아래판 짝 동등성 (Q11)**: 작은 CPU 침대에서 선형 뚜껑이 목표 판정 시 두 판 압력 차를 크게 줄였으므로(`0.180 → 0.015 GPa`, 출처 `lidramp_stage1_20261209.json`: `L0 |0.33966 − 0.15993| = 0.17973 GPa → A1 |0.30916 − 0.32401| = 0.01485 GPa` · `W1F-LRP-P3-03`), Wave 1F 에서는 **SEEDS 아래판 짝 동등성이 좋아지는 방향**으로 예상한다 — 단, 크기는 적지 않는다 `[추정]`.
2. **6c → 8c → 10c 세 수준 수렴**: `k_floor` 로 6c 의 `−1.00 dx` 바닥 오프셋이 제거되어 처음으로 동일 바닥 정의의 세 수준 증분비 `R` 을 얻는다. 방향 · 크기 예측은 고정하지 않는다 `[미확인]`.
3. **`(x, y)` 이동 관문 (① ↔ ④)**: 바닥 창 오프셋 몫(`−0.2085`, 단계 0) 이 제거되고 16 오프셋 기하평균으로 복셀 위상 요동(`CV ≈ 1.0–1.3%`) 이 완화되나, 단계 0 에서 지배적이었던 동역학 몫(`−0.3008`) 이 뚜껑 고침(`W1F-Q1`) 뒤 문턱 `rel_tau2 < 0.05` 안으로 들어올지는 `[미확인]`.
4. **재접촉**: `Mach 0.00125` 반속 팔 ② 에서 탈압 재접촉이 여전히 발생할 수 있으나, 규칙 `(나)` 에 따라 누름 쪽 QS 관문은 정상 판정되고 탈압 쪽만 `UNLOAD_RECONTACT_HOLD` 표지가 붙는다.

---

## 7. 1저자 확인 질문 — ✅ 1저자 12-09 *"권고대로"* 일괄 비준 완료 (`W1F-Q1`–`W1F-Q5`)

> ✅ **1저자 12-09 *"권고대로"* 비준 완료** (`W1E-RII-1209` 및 `W1F-LRP-1209` 조건부 GO 의 P2 · P3 지적 사항을 본 v2 에 전수 반영).

| Q | 항목 | 권고안 | 1저자 답 (12-09) |
|---|---|---|---|
| **W1F-Q1** | **뚜껑 BC** | `(A)` 뚜껑 `(b)` 두 단 속도 + 압력 유지 (`--lid-control two_stage_servo`, 세대 `w1f_route_ii_bc_v2`) | ✅ **확정 (`(A)` 뚜껑 `(b)`)** — §1-2 규약 · `EVAL_W1F_QS` 유지시간 식 잠금 |
| **W1F-Q2** | **④ 이동 팔 오프셋** | `(가)` **`0.125 0.125 0.0`** (16 오프셋 격자와 어긋난 반-오프셋 · `"z 정렬 시험 안 함"`) | ✅ **확정 (`0.125 0.125 0.0`)** |
| **W1F-Q3** | **GPU 첫 확인 0번 팔** | `(가)` 포함 (`legacy` 8c ① 1팔 · ≈ 2.3–2.9 GPU-h · 보고 전용) | ✅ **확정 (포함)** |
| **W1F-Q4** | **보류 ② 피복 · 계면 보고 범위** | `(가)` 계층 1 + 계층 2 사후 `.npz` 모듈 (`diagnostic_only`, `W1F-LRP-P2-01` 정정 반영) | ✅ **확정 (계층 1+2 · `diagnostic_only`)** |
| **W1F-Q5** | **나머지 README §10 항목** | Q2 (`n ≥ 5` 정정) · Q3 · Q5 · Q6 · Q7 (`v2` `.npz` 정렬) · Q9 · Q10 (`W1ES0-P201`/`P301`) · Q11 · Q12 | ✅ **일괄 확정** |

---

## 8. 실행 순서 (v2 비준 뒤 · 결과 0 건 유지)

1. ✅ 1저자 `W1F-Q1`–`W1F-Q5` 결정 + `W1E-RII-1209` · `W1F-LRP-1209` 반박 판정 반입 및 v2 등록 반영 완료.
2. ✅ **생산자 고정 (`practice_03` + `W1F-V2-1209` 조건부 GO)**: `w1f_route_ii_bc_v2` (sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de) 구현 · CPU 1 스레드 비트 증명(`legacy == 66c2349de`, `v1 == 452af29b`) · 소형 침대 검증(실무 `Mach 0.015 / 0.0075` + 반박 `Mach 0.0025` `B3_m0025`) 완료.
3. ✅ **Wave 1F 새 도구 (`practice_04` → `W1F-TOOLS-1209` HOLD 처분 `practice_06`)**: `scripts/suyoung_3d_wave1f.py` · `run_wave1f_ibb.sh` · `w1f_ibb.sh` · `scripts/make_suyoung_3d_wave1f_ibb_block.py` · `w1f_ibb_block.txt` (실제 잠긴 생산자 `76d0cf3a...` `argparse` 9/9 · 바닥 차감 영수증 스키마 · `sigma_se_rel_fv` 16오프셋 · 계층 2 `SID_SE=6` 및 `T1/T2/T4/T5/T7/T8/T12/T13/T14` · `EVAL_W1F_QS`/`GRID_SHIFT`/`SEEDS` · 3-GPU LPT `ibb` 블록 fake-Slurm 검증 완료) → `agy 반박 창` (`W1F-TOOLS2-1209`) 재확인 대기.
4. 1저자 발사 GO (본 등록 끝에 날짜 · 말씀 한 줄 추가 — 문턱 · 규칙 변경 없음).
5. `ibb` RTX 3090 제출 (`sinfo` · `squeue` 확인 · 0번 GPU 확인 + 본 8팔) → 회수 · 평가 · `agy 반박 창` 숫자 교차검증 → 1저자 판정.
