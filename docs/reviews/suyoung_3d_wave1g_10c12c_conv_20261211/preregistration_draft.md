# Suyoung 3D Wave 1G — `Model 3 (full_mpm)` `10c ↔ 12c` 수송 수렴 확인 및 `10c` 재자격 사전등록 v2.2 (`w1f_route_ii_bc_v2` · `lab20261014` · `Mach 0.0025`)

- **작성일**: 2026-12-11 (v1 초안 → v2 1저자 *"권고대로"* `W1G-Q1`–`W1G-Q5` 일괄 비준 → v2.1 `W1G-01`–`W1G-07` 반영 → **v2.2 Codex `W1G-PREREG2-1211` `W1G-02` `RLIMIT_AS` 잔여량 차감 정정**) · **작성**: agy 실무 창 (`agy/handoff-1209` · 바탕 `afd05b631`) · **지위**: **v2.2 결과 전 비준본 — 결과 0건 · GPU 투입 0 · 서버 실행 0 · 신규 코드 구현 전 · Codex 초소형 재확인(`W1G-PREREG3-1211`) 대기 · 발사 GO 전**
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`) · 회수 숫자 표지 = **"개발 자료 · `10c ↔ 12c` 수송 수렴 확인 (동일 잠긴 생산자 `w1f_route_ii_bc_v2`)"**
- **사후 설계 표지 (정직한 기록)**: 본 등록 초안은 Wave 1F (`job 402802` · 9팔 · `docs/data/suyoung_3d_wave1f_20261211/README.md` · Codex 독립 반박 `W1F-RES2-1211` **GO**) 의 공식 결과를 **본 뒤** 설계하는 후속 등록이다. Wave 1F 에서 `EVAL_W1F_QS` (**GO/GO**), `EVAL_W1F_SEEDS` (**GO/GO**), `EVAL_W1F_GRID_SHIFT` 역학(**GO**) 및 단일 수평 시프트(`8c ↔ shxy` `rel_τ²_geom16 = 1.070% < 5%`)는 모두 통과했으나, **`8c → 10c` 격자 정련 수송 격차가 `11.711% ≥ 10.0%`** 로 유일한 **`SCIENTIFIC_HOLD`** 가 발생했다. Wave 1G 는 문턱 사후 완화 없이 **`10c ↔ 12c` 구간에서 수송 정련 `< 10%` 성립 여부**를 다중 시드로 먼저 판별하고(Stage 1), 통과 시에만 `10c` 전체 자격 관문(Stage 2)으로 진입한다.
- **선행 근거**:
  - Wave 1F 사전등록 v2: `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md`
  - Wave 1F 확정 봉인 보고서: `docs/data/suyoung_3d_wave1f_20261211/README.md` (`W1F-RES2-1211` GO · `W1F-01..07` 전원 CLOSED)
  - Codex 독립 반박 `W1F-RES-1211` (`R6` 권고: `10c+12c` 비교 시 시드·압력·속도·위상 집계·문턱 사전 고정, 단일 시드 3격자 수렴 비보증 명시) 및 `W1F-RES2-1211` (`GO`)
  - 동결 Wave 1F 도구 계약: `scripts/suyoung_3d_wave1f.py` (`W1F-TOOLS3-1209` GO · `W1ES0-P201/P301` · `W1FV2-P2-01..04`)
- **엄격한 격리 · 불변 자산 (0줄 무변경)**:
  - **잠긴 생산자 3파일 0줄 무변경** (`w1f_route_ii_bc_v2`, 코드 세대 변경 없음):
    - `scripts/suyoung_3d_am_benchmark.py`: sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de
    - `scripts/suyoung_3d_stage4_dev.py`: sha256 3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22
    - `scripts/additives.py`: sha256 e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a
  - Wave 1C · 1D · 1E · **Wave 1F** 봉인 자료·보고서·평가기(`scripts/suyoung_3d_wave1f.py`, sha256 5f69e3a26345e9e5565ef5256740de697a06e5ea7ce3c59a4754aba1105b3a82) · 코팅 Stage 3A/3B · 공유 기록 3종(`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`) **0줄 무변경**.
  - 모든 등록 관문 문턱은 **Wave 1D §5 = Wave 1E §4 = Wave 1F §3-1 그대로** 유지한다(문턱 변경 0건).
  - Wave 1G 평가기·실행 블록(`scripts/suyoung_3d_wave1g.py` 등)은 **신규 파일**로 작성하며(비준·반박 뒤 시험 먼저), 호스트 별칭·계정·IP·개인 경로를 코드와 실행 영수증에 일절 넣지 않는 **비식별 범용 러너**로 구현한다(`W1F-06` 교훈 선제 반영).

---

## 0. 이번 등록이 닫는 것 / 닫지 않는 것

| 닫는 것 (Wave 1G 결과 전 고정 계약) | 닫지 않는 것 |
|---|---|
| 동일 잠긴 생산자(`76d0cf3a...`) 기반 **`10c ↔ 12c` 다중 시드 수송·역학 격자 정련 관문** (Stage 1 · fail-fast) | Wave 1C · 1D · 1E · Wave 1F 공식 판정·숫자·평가기 (0줄 무변경) |
| Stage 1 `GO/GO` 조건부 **`10c` 전체 자격 관문** (`QS`, `0.125 xy` 시프트, 3시드 · Stage 2 · 별도 승인) | 3D 물리 결과 (`physics_result: false`) · `stage3_go: false` · `three_dimensional_go: false` |
| `10c`/`12c` 정확한 격자·입자 수·`dt`·`k_floor`·VRAM·CPU RAM·디스크·시간 예산 사전 고정 | 수직 정렬 (`z_alignment_tested = false`, `sz = 0.0` 고정) · 임의 위상 편향 완전 제거 증명 |
| Stage 1 `SCIENTIFIC_HOLD` 시 즉시 중단 및 입자-해상도 vs 복셀화-해상도 분리 진단 절차 | `12c` 이후 `14c/16c` 자동 확장 · 문턱 사후 완화 · 2D SEM 단면 피복 직접 비교 |
| 비식별 범용 러너(`W1F-06` 예방) · 보고 전용 계층 2 범위 사전 일치(`W1F-05` 예방) · `SE+AM` 바닥 검사(`W1F-TOOLS3-P3-01` 반영) | `scripts/suyoung_3d_wave1g.py` 구현 및 GPU 발사 (1저자 비준 + Codex 사전등록 반박 + 도구 반박 + 별도 발사 GO 뒤) |

---

## 1. 2단계 게이트 구조 및 팔 목록 (Stage 1 우선 → 조건부 Stage 2)

공통 물리·제어 인자 (Wave 1F §2-2 와 100% 동일 · 유일한 안전 상한 조정은 `--max-load-steps 600000`):
- RVE `20 × 20 × 18 µm` · AM 16 (`d_am = 6.0 µm`) · SE 2,555 (`d_se = 1.0 µm`) · `80:20 wt%` · `--am-model full_mpm` · `--dens-gen lab20261014` (`AM 4.85`, `SE 1.64 g/cm³`) · `k_am = 4`, `k_se = 8`, `n_fields = 12` · 목표압 `target_gpa = 0.30 GPa` · `μ_SE_SE = 0.0`, `μ_AM_AM = 0.25`, `μ_AM_SE = 0.25` · `--damp-load-dev 0.0`, `--damp-unload 0.05` · `--voxel-downsample 1` · 물리 시계(`clock_ref_cells_per_d_se = 6`, `hold_steps = 400`, `max_unload_steps = 16000`) · 떨어짐 문턱 `1e-4 GPa` · `--floor-bc k_floor` · `--lid-bc linear` (`lid_ramp_cells = None`) · `--lid-control two_stage_servo` (`lid_slow_trigger_frac = 0.75`, `lid_slow_factor = 0.25`, `lid_servo_kp = 0.5`, `bc_fix_generation = "w1f_route_ii_bc_v2"`) · `--gpu-mem 18.0` · `--max-load-steps 600000` (`W1G-Q3` · 도달 전 궤적 물리 무영향).

### 1-1. Stage 1 — `10c ↔ 12c` 다중 시드 정련 관문 (`EVAL_W1G_REFINE_10C_12C` · 우선 실행 · Fail-Fast)

Codex `W1F-RES-1211` R6 이 지적한 단일 시드 한계를 결과 전에 닫기 위해 **서로 다른 2개 독립 시드(`s101`, `s202`)** 에서 `10c ↔ 12c` 정련을 동시에 검증한다. (`10c s202` 는 Stage 2 3시드 관문에도 그대로 활용되어 낭비 0.)

| # | 팔 이름 | 상태/출처 | cells | Mach | `--grid-origin-shift` | seed | 역할 | GPU 시간 어림 [추정] |
|---|---|---|---:|---:|---|---:|---|---:|
| **G0** | `w1f_m3_mu25_v0025_10c_s101` *(권고 `W1G-Q2=(가)`)* | **Wave 1F 봉인 ③ 읽기 전용 재사용** (SHA-256 3중 핀) | 10 | 0.0025 | `0.0 0.0 0.0` | 101 | `s101` `10c` 기준팔 (Wave 1F ③ · 동일 생산자 `76d0cf3a...`) | `0.0 h` *(신규 재실행 시 ≈ 6.6 h)* |
| **G1** | `w1g_m3_mu25_v0025_12c_s101` | **신규 GPU 실행** | 12 | 0.0025 | `0.0 0.0 0.0` | 101 | **`s101` `10c ↔ 12c` 정련 짝** (+ `6c→8c→10c→12c` 4격자 진단) | ≈ **13.5–15.5 h** *(점추정 13.9 h)* |
| **G2** | `w1g_m3_mu25_v0025_10c_s202` | **신규 GPU 실행** | 10 | 0.0025 | `0.0 0.0 0.0` | 202 | **`s202` `10c` 기준팔** (Stage 1 2nd 시드 + Stage 2 3시드 겸용) | ≈ **8.5–10.0 h** *(점추정 8.7 h)* |
| **G3** | `w1g_m3_mu25_v0025_12c_s202` | **신규 GPU 실행** | 12 | 0.0025 | `0.0 0.0 0.0` | 202 | **`s202` `10c ↔ 12c` 정련 짝** (+ `8c→10c→12c` 3격자 진단) | ≈ **17.5–20.5 h** *(점추정 18.2 h)* |

- **Stage 1 신규 합계**: **신규 3팔 ≈ 40.8 GPU-h** [추정] (`W1G-Q2=(나)` 로 `10c s101` 재실행 시 신규 4팔 ≈ 47.4 GPU-h; 최소 대안 `W1G-Q1=(나)` 1시드 우선 시 신규 1팔 `G1` ≈ 13.9 GPU-h).
- **Wave 1F ③ 읽기 전용 재사용 3중 SHA-256 핀 (`W1G-Q2=(가)`)**:
  - 영수증 `docs/data/suyoung_3d_wave1f_20261211/return_402802/out/w1f_m3_mu25_v0025_10c_s101.json`: sha256 496f5f2cd4890197d59f9794921ae4d7a84de520b9383f913bd972bba0b4e656
  - 16오프셋 집계 `docs/data/suyoung_3d_wave1f_20261211/tau2_geom16_all8.json`: sha256 1c00450fd57b1c37bc6d9d2e0621cab754ad805aff2f3d0a1e9132a7e7323f9e (`tau2_geom16 = 5.5881`, `CV = 0.83%`, `16/16` 관통·수렴)
  - 외부 상태 파일 `w1f_m3_mu25_v0025_10c_s101.npz` (`520,283,381 B`): sha256 0d6edd8d57e9050eb26cf36c4e0f2503fc2c60cc5a796d984e6299f400c1c3a1
  - 재사용 조건 및 **`W1G-03` 역할·실물 결속 계약**:
    - 동일 잠긴 생산자(`76d0cf3a...`, `w1f_route_ii_bc_v2`) · 동일 BC/서보/패킹(`60db4631...`) · `steps_load = 204,560 < 480,000` 이므로 `--max-load-steps` 상한 변경으로 도달 전 계산식이 달라지지 않는다(단, 읽기 전용 재사용은 동일 조건 GPU 반복 분산을 측정하지 않으며 등록 판정은 고정 `G0` 로 계산한다).
    - **유일 행 결속**: `tau2_geom16_all8.json` 에서 `G0` 행을 읽을 때 반드시 복합 키 `(arm == "w1f_m3_mu25_v0025_10c_s101", cells_per_d_se == 10, seed == 101, platen_mach == 0.0025, pack_sha256 == "60db4631...")` 로 정확히 `1` 행(`tau2_geom16 = 5.588107571809236`)만 추출한다(`!= 1` 행이면 `TECH_ERROR`).
    - **`G0` 전용 실물 NPZ 검증 및 서명 증거 생성 필수**: Wave 1F 봉인 `C1R EXACT` 는 **`8c s101` 소유**이며 `10c G0` 의 `C1R` 이 아니다. 따라서 Wave 1G 평가 전 반드시 로컬 아카이브의 **실물 `w1f_m3_mu25_v0025_10c_s101.npz` (`520,283,381 B`)** 를 직접 재해싱해 sha256 0d6edd8d57e9050eb26cf36c4e0f2503fc2c60cc5a796d984e6299f400c1c3a1 및 `load` 상태를 확인하고, **`G0` 자체의 CPU `C1R (+1 dx, +1 dy)` 결과와 `SE`/`AM` 최저점 바닥 검산**을 별도 서명 영수증(`g0_c1r_and_floor_evidence.json`, `W1ES0-P201` 전후 해시 결속)으로 생성·결속한다.
    - **거부 인수시험 (`W1G-03`)**: 8c `C1R` 대입, 다른 팔 행 대입, 실물 `G0` `.npz` 미제공, 또는 3중 SHA-256/`WAVE1F_LABEL` 불일치 중 하나라도 있으면 `rc = 2` (`REFUSED` / `TECH_ERROR`) 로 거부한다.

### 1-2. Stage 2 — `10c` 전체 자격 관문 (조건부 · Stage 1 `GO/GO` 및 별도 1저자 승인 뒤에만 개시)

Stage 1 에서 `EVAL_W1G_REFINE_10C_12C` 가 역학 **GO** · 수송 **GO** 를 모두 달성할 때에만, `8c` 를 대체할 신규 생산 격자로서 `10c` 의 준정적 속도 · 수평 시프트 · 3시드 관문을 닫는다. Stage 1 이 `SCIENTIFIC_HOLD` 이면 Stage 2 는 **실행하지 않는다**(≈ 28.3 GPU-h 즉시 절약).

| # | 팔 이름 | cells | Mach | `--grid-origin-shift` | seed | 역할 (관문) | GPU 시간 어림 [추정] |
|---|---|---:|---:|---|---:|---|---:|
| **G4** | `w1g_m3_mu25_v00125_10c_s101` | 10 | 0.00125 | `0.0 0.0 0.0` | 101 | **`10c` QS 반속 짝** (`EVAL_W1G_QS_10C`: G0 ↔ G4) | ≈ **13.0–15.5 h** *(점추정 13.5 h)* |
| **G5** | `w1g_m3_mu25_v0025_10c_shxy` | 10 | 0.0025 | `0.125 0.125 0.0` | 101 | **`10c` 수평 시프트 짝** (`EVAL_W1G_SHIFT_10C`: G0 ↔ G5 · `z_alignment_tested=false`) | ≈ **6.5–7.5 h** *(점추정 6.6 h)* |
| **G6** | `w1g_m3_mu25_v0025_10c_s303` | 10 | 0.0025 | `0.0 0.0 0.0` | 303 | **`10c` 3번째 시드** (`EVAL_W1G_SEEDS_10C`: G0, G2, G6) | ≈ **8.0–9.5 h** *(점추정 8.2 h)* |

- **Stage 2 신규 합계**: **신규 3팔 ≈ 28.3 GPU-h** [추정].

---

## 2. 잠긴 생산자 직접 계산 기반 `10c` · `12c` 정확 자원 · 메모리 · 걸음 수 예산

아래 격자·입자 수·`k_floor`·`z_floor_box`·`dt`·`hold_steps_eff`·`vram_est`·`pack_sha256` 은 추정치가 아니라 잠긴 생산자 `scripts/suyoung_3d_am_benchmark.py` (`76d0cf3a...`) 의 `prepare_shifted_3way_initial_state` · `compute_3way_physical_clock_schedule` · `resolve_k_floor` · `estimate_vram_bytes` 를 직접 호출해 산출한 **정확 값**이다 (`[직접 산출]`).

### 2-1. 격자 · 입자 · 시계 · VRAM 정확 사양 (`[직접 산출]`)

| 항목 | `10c` (`G0/G2/G4/G5/G6`) | `12c` (`G1/G3`) | 비고 (`12c / 10c` 비) |
|---|---:|---:|---|
| `dx_um` (µm) | `0.100000` | `0.083333` (`1/12`) | `0.8333×` |
| 솔버 격자 `[nx, ny, nz]` (`N_grid`) | `[200, 200, 195]` (`7,800,000`) | `[240, 240, 232]` (`13,363,200`) | `1.713×` |
| `n_points_se` + `n_points_am` = **`n_points_total`** | `10,651,795 + 14,479,360` = **`25,131,155`** | `18,255,475 + 25,020,672` = **`43,276,147`** | `1.722×` |
| 바닥 고정면 `k_floor` · `z_floor_box` | `k_floor = 5` · `z_floor_box = 0.025000` | `k_floor = 6` · `z_floor_box = 0.025000` | `k_floor * dx == 0.025` 정확 일치 (`float32` 바닥 누락 0) |
| `dt` (무차원 박스 시계) | `1.326766e-4` | `1.105638e-4` | 정확히 `10/12` |
| `hold_steps_eff` · `t_hold_phys` (목표 / 실효 `hold*dt`) | `825` · `0.10948748` / `0.10945819` | `990` · `0.10948748` / `0.10945819` | `990/825 = 12/10` → `10c`/`12c` 실효 유지 물리시간 100% 동일 |
| `max_unload_steps_eff` (`v0025` / `v00125`) | `132,035` / `264,071` | `158,442` / — | 물리 탈압 거리 동일 |
| `vram_est` (`pts` + `grid` = **`total`** · 필드 할당 하한) | `2.614 + 2.621` = **`5.234 GB`** (`4.875 GiB`) | `4.501 + 4.490` = **`8.991 GB`** (`8.373 GiB`, `8,990,754,488 B`) | RTX 3090 `24 GiB` (`25.77 GB`) 의 **`34.89%`** (필드 크기 하한 · 런타임 오버헤드 별도 · 실측 전 `[미확인]`) |
| `FV` `maxiter` (`_solve_tau2_fv_numpy` · 행렬 비구성 Jacobi-CG) | `5,000` (`load` 실측 `1,164` · 보고 전용 `unload` 실측 **`4,285`**) | `5,000` (`load` 예상 `~1,350–1,550` · `unload` 선형 외삽 `~5,142` 초과 가능) | `W1G-07`: `3.2×` 여유는 **가압 `load` 상태·해당 시드 한정** · 보고 전용 `unload` 미수렴과 분리 처분 |
| 시드 `pack_sha256` (3시드 전원 `6c..12c` 불변) | `s101` 60db4631a7c5ad7dd25ceee275b4b3ae7f901d59349014d1583edbccf68bb23c<br>`s202` 99f8d3601eb82bd3646490025cf2d06a758e9712cca34eb153d7509fb842ce68<br>`s303` 55ca334789c3980137893007cb19023c52f81aba06ae608e0f86833172b0a6ad | 동일 | 전 해상도 패킹 비트 일치 |

### 2-2. 걸음 수 · 벽시계 · 디스크 · 사후 CPU RAM 예산 (`[추정 · Wave 1F 실측 외삽]`)

Wave 1F RTX 3090 실측(`s101 v0025`: `6c 3,444 s` → `8c 9,597 s` → `10c 23,792 s`, 실측 지수 `p810 = 4.069` · 이론 `c^4` 와 일치; `8c` 시드·속도 비 `s202/s101 = 1.314×`, `s303/s101 = 1.237×`, `v00125/v0025 = 2.038×`):

| 팔 | 예상 `steps_load` | `--max-load-steps` 여유 | 예상 벽시계 (1× RTX 3090) | 예상 `.npz` 크기 | 사후 `vox_load` 격자 (`dx/2` 부셀) |
|---|---:|---:|---:|---:|---|
| **G1** (`12c s101`) | `~247,000` | `600,000` (`2.43×`) | `13.5–15.5 h` (`13.9 h`) | `~896 MB` (`0.83 GiB`) | `~[240, 240, 127]` (`7.32M` · 부셀 `480×480×254`) |
| **G2** (`10c s202`) | `~254,000` | `600,000` (`2.36×`) | `8.5–10.0 h` (`8.7 h`) | `~520 MB` (`0.48 GiB`) | `~[200, 200, 104]` (`4.16M`) |
| **G3** (`12c s202`) | `~307,000` | `600,000` (`1.95×`) | `17.5–20.5 h` (`18.2 h`) | `~896 MB` (`0.83 GiB`) | `~[240, 240, 125]` (`7.20M` · 부셀 `480×480×250`) |
| **G4** (`10c v00125`) | `~412,000` | `600,000` (`1.46×`) | `13.0–15.5 h` (`13.5 h`) | `~520 MB` (`0.48 GiB`) | `~[200, 200, 106]` (`4.24M`) |
| **G5** (`10c shxy`) | `~205,000` | `600,000` (`2.93×`) | `6.5–7.5 h` (`6.6 h`) | `~520 MB` (`0.48 GiB`) | `~[200, 200, 106]` (`4.24M`) |
| **G6** (`10c s303`) | `~242,000` | `600,000` (`2.48×`) | `8.0–9.5 h` (`8.2 h`) | `~520 MB` (`0.48 GiB`) | `~[200, 200, 106]` (`4.24M`) |

- **종료 상한 및 반복 한계 범위 한정 (`W1G-07`)**:
  - `--max-load-steps 600000` 은 가압 프레임 루프의 **안전 상한**(`suyoung_3d_am_benchmark.py` L4819/L4846)이다. Wave 1F 의 `480,000` 대비 여유를 넓힐 뿐(`10c v00125` 외삽 `~411,565` 걸음 대비 `1.46×`, `12c s202` 외삽 `~307,414` 걸음 대비 `1.95×`), 미실측 `12c` 시드·해상도에서 목표 도달이나 조기 절단 회피를 **보증하지 않는다**(`12c` 실측 전 `[미확인]`).
  - `FV maxiter = 5,000` 의 여유(`~3.2×`)는 **압밀 `load` 상태**에만 해당한다(Wave 1F `10c s101` 가압 `1,164` 회 vs **제하 `unload` `4,285` 회**, `8c v00125` 제하 **`4,443` 회**). 따라서 **`load` 상태 FV 미수렴(`fv_converged == False`)은 정식 수송 관문 `TECH_ERROR`**, **보고 전용 `unload` 상태 FV 미수렴은 `UNLOAD_FV_NONCONVERGED_REPORT_ONLY` 표지**로 엄격 분리한다(가압 관문 무효화 금지).
- **GPU 슬럼 배치 및 배정 장치 VRAM 직접 결속 (`W1G-06` · Stage 1 기준)**:
  - **배정 장치 가용량 결속 필수**: 잠긴 생산자의 `s3d.query_gpu_mem_mb()` 는 `nvidia-smi` 첫 행(GPU 0)만 조회하므로, 멀티-GPU 노드에서 2번 이상 장치를 배정받을 때 가용량 오판 위험이 있다. 따라서 Wave 1G 범용 런처는 ① 레인마다 **`CUDA_VISIBLE_DEVICES=<배정_장치>` 를 명시 고정**하고, ② 실행 전 `nvidia-smi --id=<배정_장치> --query-gpu=uuid,memory.total,memory.free --format=csv,noheader,nounits` 로 **실제 배정 장치의 UUID 및 가용 MiB 를 직접 결속·기록**하며, **`12c` 레인 `< 16,384 MiB` (`16 GiB`) / `10c` 레인 `< 10,240 MiB` (`10 GiB`) 이면 제출/실행 전 즉시 거부(`rc = 2, REFUSED_INSUFFICIENT_VRAM`)** 한다.
  - **2-GPU 구성** (`--gres=gpu:rtx3090:2`, `--cpus-per-task=40`, `--mem=96G`, `--time=36:00:00`): `GPU0 = G3 (12c s202, 점추정 18.23 h · 상단 20.5 h)` · `GPU1 = G1 (12c s101, 13.88 h) → G2 (10c s202, 8.68 h) = 점추정 22.56 h · 상단 25.5 h` (`36 h` 예약과 양립).
  - **3-GPU 구성** (`--gres=gpu:rtx3090:3`, `--cpus-per-task=60`, `--mem=128G`, `--time=36:00:00`): 3팔 병렬 점추정 `18.23 h` · 상단 `20.5 h`.
  - *(참고: GPU 작업 `--mem=96G`/`128G` 및 단독 CPU `--mem=64G` 에서 `12c` 전 과정 실제 최대 RSS 는 **`[실측 전 · 미확인]`** 이며, 과거 슬럼 할당 메모리는 최대 RSS 실측 근거로 쓰지 않는다. 첫 완료 팔부터 프로세스 `ru_maxrss` 를 영수증에 기록한다.)*
- **`12c` 사후 CPU 분석 작업별 메모리 하한 및 실행 전 자동 중단 계약 (`W1G-02` 전면 정정)**:
  - 잠긴 생산자 `_compute_coarea_contact_metrics` 는 동시 생존 `float64` 배열 **전체 크기 14개 + z축 1칸 짧은 배열 10개**를 보유하며, `_solve_tau2_fv_numpy` 는 전체 격자 벡터를 저장하는 **행렬 비구성 NumPy Jacobi-CG** 를 사용한다(희소 CSR 아님). 아래 작업별 동시 배열 하한(`actual peak RSS` 는 Python/할당자/CG 작업 벡터 추가분 포함 **`[실측 전 · 미확인]`**)을 기준으로 사전 가용 메모리 거부 계약을 잠근다:

  | 작업 경로 (`1` 프로세스 순차 실행 · 오프셋 간 `gc.collect()`) | 대표 `nz` (`dx/2` 부셀) | Co-Area 동시 배열 하한 | 점군·ID·호출자 포함 총 하한 | **실행 전 필수 가용 RAM 하한 (미달 시 `rc=2` 거부)** | 권장 실행 환경 |
  |---|---|---:|---:|---:|---|
  | `10c` 압밀 16-오프셋 / `C1R` / `r_gb` | `106` (`400×400×212`) | `~6.50 GB` (`6.06 GiB`) | `~7.9 GB` (`7.4 GiB`) | **`≥ 16 GiB` (`17.18 GB`)** | 단독 CPU `--mem=32G` 이상 |
  | `10c` 계층 2 초기+말기 (`seed + end`) | `~180` (`400×400×360`) | `~11.0 GB` (`10.3 GiB`) | `~14.0 GB` (`13.0 GiB`) | **`≥ 28 GiB` (`30.06 GB`)** | 단독 CPU `--mem=64G` 이상 |
  | **`12c` 압밀 16-오프셋 / `C1R` / `r_gb`** | `127` (`480×480×254`) | **`11.218 GB`** (`10.447 GiB`) | **`≥ 13.641 GB`** (`12.704 GiB`) | **`≥ 32 GiB` (`34.36 GB`)** | **단독 CPU `--mem=64G` (`64 GiB`) 또는 `85 GiB` 워크스테이션** |
  | **`12c` 계층 2 초기+말기 (`seed + end`)** | `~216` (`480×480×432`) | **`19.092 GB`** (`17.781 GiB`) | **`≥ 24.044 GB`** (`22.393 GiB`) | **`≥ 48 GiB` (`51.54 GB`)** | **단독 CPU `--mem=64G` (`64 GiB`) 또는 `85 GiB` 워크스테이션** |

  - **사전 가용 메모리 거부 계약 (`REFUSED_INSUFFICIENT_RAM`, fail-closed · `W1G-02` v2.2 완결)**:
    - `24 GB` 를 보편적 안전 기준으로 쓰지 않는다.
    - `suyoung_3d_wave1g.py` 의 모든 `.npz` 후처리 진입점은 배열 할당 전 반드시 아래 4개 잔여 가용량 중 **최솟값 `eff_avail_bytes`** 를 계산한다:
      1. 호스트 `/proc/meminfo` 의 `MemAvailable`
      2. 프로세스 `cgroup` 잔여 가용량(`v2: max(0, memory.max - memory.current)` 또는 `v1: max(0, memory.limit_in_bytes - memory.usage_in_bytes)`)
      3. 유한 시 Slurm 할당 잔여량(`max(0, slurm_limit_bytes - current_process_rss_bytes)`, `SLURM_MEM_PER_NODE` / `SLURM_MEM_PER_CPU * SLURM_CPUS_PER_TASK` 에서 `/proc/self/status` `VmRSS` 차감)
      4. **유한 시 프로세스 주소 공간 소프트 한도 잔여량(`RLIMIT_AS`)**: **`max(0, soft_limit_bytes - current_process_virtual_bytes)`** (`resource.getrlimit(RLIMIT_AS)[0]` 에서 `/proc/self/status` `VmSize` 차감 · 유한 `RLIMIT_AS` 에서 `VmSize` 를 읽지 못하면 fail-closed `rc = 2` 거부)
    - `eff_avail_bytes` 가 위 표의 작업별 필수 하한(`16 / 28 / 32 / 48 GiB`) 미만이면 **단 1바이트의 배열도 할당하지 않고 `rc = 2, status = "REFUSED_INSUFFICIENT_RAM"` 으로 즉시 중단**한다.
    - **필수 계층 2 인수시험 반례 (`W1G-02` 고정 기대값)**: 호스트 `MemAvailable = 80 GiB`, cgroup 잔여 `64 GiB`, Slurm 할당 `64 GiB`, 유한 `RLIMIT_AS` 소프트 한도 `50 GiB`, 현재 프로세스 가상주소 사용량(`VmSize`) `36 GiB` → 주소 공간 잔여량 `max(0, 50 − 36) = 14 GiB`, `eff_avail = min(80, 64, 64, 14) = 14 GiB < 48 GiB` (Co-Area 배열만 `17.781 GiB` 필요) → 배열 할당 전 **`rc = 2`, `status = "REFUSED_INSUFFICIENT_RAM"`** 거부 확인.
  - `.npz` 보관: Stage 1 신규 3팔 `.npz` 합계 약 **`2.312 GB` (`2.153 GiB`)** (재사용 `G0` 별도 사본 포함 시 `+0.520 GB`, Stage 2 포함 신규 6팔 합계 약 `3.873 GB` / `3.607 GiB`; CPU 후처리 시간·임시 사본 공간은 별도 예산) — git 밖에 아카이브하고 `npz_external_manifest.json` 에 SHA-256 · 9종 BC · `SE+AM` 바닥 허용치 검산을 봉인한다(독립 리뷰 기준 원 바이너리 재구성은 `[미확인 · 외부 아카이브]` 경계 유지).

---

## 3. 공식 관문 · 수식 · 문턱 · 실패 규약 (Wave 1F 그대로 · 사후 완화 금지)

모든 비교는 정확 십진(`Decimal`) 엄격 부등호(`<`) 로 판정하며, 주 관문 열·분모는 `W1FV2-P2-02` 1:1 잠금을 계승한다:
- **주 `Φ` 열**: `phi_deformed_j_load` (보조 `phi_at_target` 병기)
- **주 `f_AM` 열**: `f_am_top_hold_end` (보조 `f_am_top_at_target` 병기)
- **주 `τ²` 추정량 및 비관통·`C1R` 정밀도 규약 (`W1G-01` · `W1G-04` 완전 고정)**:
  - `(x, y)` 16-오프셋 `{0, 0.25, 0.5, 0.75}² dx` 기하평균 `τ²_geom16 = exp((1/16) Σ ln τ²_m)`.
  - **`C1R (+1 dx, +1 dy)` 정밀도 명시 (`W1G-04`)**: 잠긴 생산자 `compute_voxel_metrics_and_tau2` 는 `tau2_bulk_fv` 를 소수 4자리(L1459), `phi_se_voxel` 을 소수 5자리(L1475), `sigma_se_rel_fv` 를 소수 6자리(L1496)로 반올림해 저장한다. 따라서 Wave 1G 의 `C1R` 검증은 **① 주 판정(원정밀도 `float64`)**: `suyoung_3d_wave1g.py` 가 `_solve_tau2_fv_numpy` 를 동일 `se_c` 에 직접 호출해 얻은 미반올림 `float64` `phi_se_raw`, `sigma_rel_raw`, `tau2_raw = phi_se_raw / sigma_rel_raw` 에 대해 `rel_tau2_raw <= 1e-6` ∧ `|Δφ_SE_raw| <= 1e-6` 를 검증하고(두 값이 비트 일치할 때만 `EXACT_FULL_F64`, `<= 1e-6` 이면 `WITHIN_TOL_FULL_F64`), **② 보조 기록(영수증 저장 정밀도)**: `4dp/5dp` 영수증 출력 일치(`EXACT_RECEIPT_4DP_5DP`)를 별도 필드로 병기한다(반올림 정밀도 일치를 원정밀도 불변으로 오기하지 않는다).
  - **원점 대조 · 16-오프셋 · `C1R` 상태별 처분표 (`W1G-01` · 복합 오류 우선순위: `TECH_ERROR` > `SCIENTIFIC_HOLD` > `GO`)**:

  | 검사 대상 | 관측 상태 (16-오프셋 / 원점 / `C1R`) | 수치차 기록 | 팔 수송 처분 | 비고 |
  |---|---|---|---|---|
  | **원점 `(0, 0)` CPU vs GPU** | 양쪽 `fv_converged == True` ∧ 양쪽 `se_percolating == True` | `abs_diff = \|cpu − gpu\|` (영수증 `4dp` 기준 `== 0.0` 필수) | `0.0` → 정상 진행 / `!= 0.0` → **`TECH_ERROR`** | 기존 정상 경로 |
  | **원점 `(0, 0)` CPU vs GPU** | 양쪽 `fv_converged == True` ∧ **양쪽 `se_percolating == False`** (`cpu_tau2 = gpu_tau2 = None`) | `abs_diff = null` (`topology_parity = "MATCH_NON_PERCOLATING"`) | **`SCIENTIFIC_HOLD`** (`tau2_geom16 = None` · `TECH_ERROR` 아님!) | `W1G-01` 원점 비관통 정상 일치 |
  | **원점 `(0, 0)` CPU vs GPU** | `cpu_perc != gpu_perc` (관통 여부 불일치) | `abs_diff = null` (`topology_parity = "MISMATCH"`) | **`TECH_ERROR`** | 절대 `SCIENTIFIC_HOLD` 로 하향 금지 |
  | **16-오프셋 집계** | 16/16 `fv_converged == True`, 1개 이상 `se_percolating == False` (원점 포함·미포함 모두) | `tau2_geom16 = null` | **`SCIENTIFIC_HOLD`** | 비관통 오프셋 제외 평균 금지 |
  | **`C1R (+1, +1)` 롤** | 기준·롤 모두 `fv_converged == True` ∧ 양쪽 `se_percolating == True` | `rel_tau2_raw`, `\|Δφ_SE_raw\|` (`float64`) | `<= 1e-6` (`EXACT_FULL_F64` / `WITHIN_TOL_FULL_F64`) → 통과 / 초과 → **`TECH_ERROR`** | `W1G-04` 원정밀도 주 검증 |
  | **`C1R (+1, +1)` 롤** | 기준·롤 모두 `fv_converged == True` ∧ **양쪽 `se_percolating == False`** ∧ `\|Δφ_SE_raw\| <= 1e-6` | `rel_tau2_raw = null`, `status = "SCIENTIFIC_HOLD_NON_PERCOLATING"` | **`SCIENTIFIC_HOLD`** (`TECH_ERROR` 아님!) | `W1G-01` 비관통 롤 정상 일치 |
  | **`C1R (+1, +1)` 롤** | `base_perc != roll_perc` OR `\|Δφ_SE_raw\| > 1e-6` | 불일치 사유 기록 | **`TECH_ERROR`** | 격자 불변성 파손 |
  | **임의 경로 (`load` 상태)** | **어느 1건이라도 `fv_converged == False`** OR 필수 필드 누락/비유한 OR 해시/스키마/바닥 위반 | 오류 사유 기록 | **`TECH_ERROR`** (최우선) | `TECH_ERROR` > `SCIENTIFIC_HOLD` > `GO` |

  - **Stage 1 2시드 종합 판정 및 Stage 2 개시 기대값 표 (`W1G-01` 단위 시험 계약)**:

  | `s101` (`G0↔G1`) 수송 | `s202` (`G2↔G3`) 수송 | 역학 종합 | Stage 1 공식 `transport_verdict` | Stage 2 (`G4/G5/G6`) 개시 자격 |
  |---|---|---|---|---|
  | `GO` (`< 10%`) | `GO` (`< 10%`) | `GO` | **`GO`** | **자격 충족** (별도 1저자 승인 후 개시) |
  | `GO` (`< 10%`) | `SCIENTIFIC_HOLD` (`≥ 10%`) | `GO` | **`SCIENTIFIC_HOLD`** | **차단** (§3-3 CPU 분해 진입) |
  | `GO` (`< 10%`) | `SCIENTIFIC_HOLD` (원점·C1R 비관통 일치) | `GO` | **`SCIENTIFIC_HOLD`** | **차단** (§3-3 `τ²` 차 `null` 기록) |
  | `SCIENTIFIC_HOLD` (비관통 일치) | `SCIENTIFIC_HOLD` (비관통 일치) | `GO` | **`SCIENTIFIC_HOLD`** | **차단** |
  | `GO` 또는 `SCIENTIFIC_HOLD` | `TECH_ERROR` (`fv_converged=False` 또는 관통 불일치) | `TECH_ERROR` | **`TECH_ERROR`** (최우선) | **차단** (기술 결함 수정 전 재평가 금지) |
  | `GO` (`< 10%`) | `GO` (`< 10%`) | `SCIENTIFIC_HOLD` | `GO` (수송) / `SCIENTIFIC_HOLD` (역학) | **차단** (역학·수송 둘 다 `GO` 필수) |
- **상대 `τ²` 차 정의**: `rel_τ²_geom16(A, B) = |τ²_geom16(A) − τ²_geom16(B)| / max(τ²_geom16(A), τ²_geom16(B))`
- **목표 압력 편차**: `at_target` 및 `hold_last25` 상·하판 4값 모두 `|p − target_gpa| / target_gpa < 0.15`
- **짝 압력 동등성**: 등록 비교쌍에 대해 상·하·평균 압력(`at_target`, `hold_last25`) 모두 `|p_A − p_B| / target_gpa < 0.10` (분모 `target_gpa = 0.30 GPa` 고정)
- **운동에너지 상한**: `0 <= KE_AM/W_ext < 0.01`, `0 <= KE_SE/W_ext < 0.01`, `w_ext_load > 0`
- **바닥 허용치 (`W1F-TOOLS3-P3-01` 보강)**: 누름 끝 `.npz` 에서 **SE 와 AM 입자 모두** `min(min(se_pts_load[:, 2]), min(am_pts_load[:, 2])) >= z_floor_box - 0.6 * dx`
- **재접촉 규칙 `(나)`**: Wave 1E §5-3 = Wave 1F §3-3 그대로(`auto_rerun_on_recontact: false`, `RECONTACT_ONLY_INCOMPLETE` 만 누름 쪽 자격 유지 및 탈압 쪽 `UNLOAD_RECONTACT_HOLD` 표지)

### 3-1. Stage 1 공식 관문: `EVAL_W1G_REFINE_10C_12C` (다중 시드 AND 규약)

| 대상 짝 | 역학 문턱 (모두 충족) | 수송 문턱 (모두 충족) |
|---|---|---|
| 시드 1 (`s101`): **G0 (`10c`) ↔ G1 (`12c`)** | 동일 `pack_sha256` · 공통 역학 · 짝 압력 `< 10%` · `\|ΔΦ\| < 0.01` · `\|Δf_AM\| < 0.05` | 양 팔 `16/16` 관통·수렴 · `C1R` 통과 · **`rel_τ²_geom16 < 0.10`** |
| 시드 2 (`s202`): **G2 (`10c`) ↔ G3 (`12c`)** | 동일 `pack_sha256` · 공통 역학 · 짝 압력 `< 10%` · `\|ΔΦ\| < 0.01` · `\|Δf_AM\| < 0.05` | 양 팔 `16/16` 관통·수렴 · `C1R` 통과 · **`rel_τ²_geom16 < 0.10`** |
| **종합 판정 (엄격 AND)** | **2/2 시드 모두 역학 통과** → `mechanical_verdict = GO` (하나라도 실패 → `SCIENTIFIC_HOLD`, 기술 결함 → `TECH_ERROR`) | **2/2 시드 모두 수송 통과** → `transport_verdict = GO` (어느 한 시드라도 `≥ 10.0%` 또는 비관통 → **`SCIENTIFIC_HOLD`** · 시드 평균으로 실패 상쇄 금지!) |

### 3-2. Stage 2 공식 관문 (`10c` 전체 자격 · Stage 1 `GO/GO` 뒤 조건부)

1. **`EVAL_W1G_QS_10C` (G0 `v0025` ↔ G4 `v00125`)**: 동일 `pack_sha256` · `v_wall` 및 `v_slow` 비 `[0.49, 0.51]` · `|Δt_hold_phys|/t_hold_phys <= 0.005` · 짝 압력 `< 10%` · `|ΔΦ| < 0.01` · `|Δf_AM| < 0.05` · **`rel_τ²_geom16 < 0.05`** (`ke_sliding_mixed_flag` `ratio < 3.0` 은 보고 전용).
2. **`EVAL_W1G_SHIFT_10C` (G0 ↔ G5 `(+0.125, +0.125, 0.0) dx`)**: 동일 `pack_sha256` · 짝 압력 `< 10%` · `|ΔΦ| < 0.005` · `|Δf_AM| < 0.03` · **`rel_τ²_geom16 < 0.05`** (`z_alignment_tested = false` 영구 표지).
3. **`EVAL_W1G_SEEDS_10C` (G0 `s101` · G2 `s202` · G6 `s303`)**: 서로 다른 `pack_sha256` 3개 · 3팔 공통 역학 통과 및 3개 등록 비교쌍 압력 동등성 `< 10%` (`mechanical_verdict = GO`) · 3/3 팔 `16/16` 관통·수렴 및 `C1R` 통과 (`transport_verdict = GO`) · 산술 평균/SD/CV% 및 기하평균/기하표준편차 인자 보고.

### 3-3. Stage 1 `SCIENTIFIC_HOLD` 발생 시 사전 고정 대응 규약

- 어느 한 시드라도 `rel_τ²_geom16(10c, 12c) ≥ 10.0%` (또는 비관통) 이면:
  1. 문턱 `10%` 를 사후 완화하지 않고 공식 수송 판정을 **`SCIENTIFIC_HOLD`** 로 봉인한다.
  2. Stage 2 (`G4/G5/G6`) 와 `14c/16c` 추가 GPU 실행을 **즉시 중지**한다.
  3. **경로별 조건부 CPU 분해 진단 (`W1G-05` 정정 · GPU 0 · 보고 전용)**:
     - 이미 확보된 `10c` · `12c` `.npz` 상태 파일에서 **동일 물리 창(`[z_floor_box, z_after_load_box]`), 동일 16개 `(x, y)` 위상, 원래 입자 체적(`pvol_se_box`, `pvol_am_box`)** 으로 `T(입자 격자 p, 복셀 격자 v)` 를 산출한다:
     - 주 경로 3점 `T(10, 10) → T(12, 10) → T(12, 12)` 는 가법적 유일 분해가 아니라 **경로별 조건부 증분** `Δ_pts|v=10 = T(12, 10) − T(10, 10)` 및 `Δ_vox|p=12 = T(12, 12) − T(12, 10)` 을 보고한다.
     - 입자×복셀 상호작용 항까지 평가하려면 반대 교차 투영 **`T(10, 12)` (`10c` 입자 클라우드를 `12c` 복셀 격자 `dx = 0.0833 µm` 로 투영)** 를 보조 4번째 점으로 함께 산출해 `Δ_vox|p=10 = T(10, 12) − T(10, 10)` 및 `Δ_pts|v=12 = T(12, 12) − T(10, 12)` 를 병기한다.
     - **비관통 시 결측 규칙**: 위 4점 중 어느 하나라도 비관통(`tau2_geom16 is None`)이면 각 점의 `(se_percolating, n_percolating, sigma_se_rel_fv, fv_converged)` 만 보고하고 해당 `τ²` 차이 분해 항목은 **`null` (결측)** 로 둔다.

---

## 4. 기술 관문 · 도구 계약 · 보고 전용 진단 범위 (`W1F-05/06` 선제 정합)

- **도구 무결성 (`scripts/suyoung_3d_wave1g.py`, 신규 작성 · 시험 먼저)**:
  - `W1ES0-P201` 6종 거부 계약(`TEST_ONLY*`/`registry_overridden`, 자기 `tool_sha256`, `case_plan_sha256`, `producer_sha256` 3파일, 비공집합 `inputs[]` 전후 해시 + `registry_sha256`, `derived` 원시 재계산 대조) + `W1ES0-P301` (`newline="\n"` LF 고정) + `W1FV2-P2-01..04` (높이 분리 검증, 열·분모 잠금, 서보 인자 핀 + `W_ext(hold)/W_ext(load)` QC, Q2 `Stage 1 / Stage 2 과도 12프레임 / Stage 2 정상` 스파이크 분리 보고).
  - **비식별 범용 러너 (`W1F-06` · Codex P5 보강)**: 실행 스크립트·블록·환경 영수증·반환 아카이브의 **파일 본문, 아카이브 멤버명, 로그 파일, `SHA256SUMS.txt` 파일명 전수**에 클러스터 별칭·호스트명·계정·IP·개인 경로 0건을 강제하고 단위 시험으로 자동 차단한다.
- **보고 전용 진단 (관문 비투입 · `contact_area_role: "diagnostic_only"`, `contact_area_gated: false`)**:
  1. **입계 면저항 `ANALYZE_STATE` (`r_gb`)**: Stage 1 전 4팔(`G0–G3`) × `{r_gb = 0, R_ASR = 3e-6 Ω·m² @ σ_bulk = 0.3, 1.0 S/m}` = 12건 (`10c`: `r_gb = 9.0, 30.0` [참고: `G0` 3건은 Wave 1F `analyze_state_rgb_12cases.json` 에 이미 `5.5474 / 16.7697 / 42.0051` 로 봉인됨]; **`12c`**: `r_gb = 10.8, 36.0`).
  2. **다격자 보조 사다리 (보고 전용)**: `s101` 4격자 (`6c → 8c → 10c → 12c`, Wave 1F ⑦/①/③ + G1) 및 `s202` 3격자 (`8c → 10c → 12c`, Wave 1F ⑤ + G2/G3) 의 증분비 `R` 보고(관문 비투입 · 연속체 수렴 증명 아님).
  3. **계층 1 + 계층 2 피복·계면 (`W1F-Q4` 및 `W1F-05` 사전 일치)**:
     - **수록 항목**: 단일 원점 `(0, 0)` 기준 계층 1 영수증 열 + 계층 2 사후 모듈(`C_seed(0)`, `C_end(0)`, `ΔC`, `A_raw`, `A_coarea`, `SE-SE pairs`, 등가접촉반경 `a_eq/dx` 중앙값).
     - **명시적 미수록 항목 (`W1F-05` 선제 선언)**: 강체 대리 피복(`C_end_rigid_proxy`), 계면/피복률의 16-위상 `CV`(수송 `τ²` 16-위상 `CV` 로 대체 불가), 개별 등가접촉반경 전체 분포는 본 Wave 1G 범위에 포함하지 않는다(문헌 2D SEM 단면 피복과 직접 수치 비교 금지).

---

## 5. 결과 전 진단 참고 (판정 아님 · 결과 뒤 문턱 불변)

- Wave 1F `s101` 3격자(`6c → 8c → 10c`) 실측 `τ²_geom16 = 8.4973 → 6.3294 → 5.5881` (`R = 2.925`) 에 단순 멱법칙(`c^{-p}`)을 맞추면 유효 지수 `p_eff ≈ 3.15` 로 `12c s101` 이 `~5.27` (상대 차 `~5.7%`) 근처로 외삽된다 **`[사전 진단 어림 · 보증 아님]`**.
- 그러나 단일 시드 3격자의 단조 감소와 보조 증분비 `R` 은 연속체 수렴을 보증하지 않으며, 독립 시드 `s202` (`8c` `4.7737` — `s101` 보다 공극 구조·`f_AM` 이 크게 다름) 가 동일한 수렴률을 따를지는 `[미확인]` 이다. 따라서 결과와 무관하게 §3 문턱을 고정 유지한다.

---

## 6. 1저자 비준 기록 — ✅ 1저자 2026-12-11 *"권고대로"* 일괄 비준 완료 (`W1G-Q1`–`W1G-Q5`)

> ✅ **1저자 2026-12-11 *"권고대로"* 일괄 비준 완료** (`v2` → `v2.1` `W1G-01..07` 반영 → **`v2.2` `W1G-02` 유한 `RLIMIT_AS` 잔여량 차감 반영** · Codex 초소형 재확인 `W1G-PREREG3-1211` `GO` 뒤 도구 구현 착수 · GPU 발사는 별도 1저자 승인 대상).

| # | 항목 | 비준 확정안 (`(가)`) | 1저자 비준 (2026-12-11) |
|---|---|---|---|
| **`W1G-Q1`** | **Stage 1 범위** | **(가) 2시드 AND 관문 (`s101` + `s202`, 신규 3팔 `G1/G2/G3` ≈ 40.8 GPU-h)** — Codex R6 단일 시드 한계 해소 + Stage 2 재사용 | ✅ **확정 (`(가)`)** |
| **`W1G-Q2`** | **Wave 1F ③ (`10c s101`) 재사용** | **(가) 3중 SHA-256 핀으로 읽기 전용 재사용 (`0 h`)** — 동일 잠긴 생산자(`76d0cf3a...`) · BC · 서보 · 패킹 | ✅ **확정 (`(가)`)** |
| **`W1G-Q3`** | **`--max-load-steps` 상한** | **(가) 전 신규 팔 `600,000` 고정** (`10c v00125` · `12c s202` 조기 절단 방지 · 궤적 물리 무영향) | ✅ **확정 (`(가)`)** |
| **`W1G-Q4`** | **계층 2 보고 범위 (`W1F-05`)** | **(가) 단일 원점 `(0, 0)` 기준 + 미수록 3항목 명시 유지** (`12c` RAM 절약 · 등록-구현 100% 일치) | ✅ **확정 (`(가)`)** |
| **`W1G-Q5`** | **진행 절차** | **(가) 비준 → Codex 사전등록 반박(`W1G-PREREG-1211`) → `GO` 뒤 시험 먼저 `suyoung_3d_wave1g.py` + 비식별 실행 블록 구현 → 별도 발사 GO** | ✅ **확정 (`(가)`)** |
