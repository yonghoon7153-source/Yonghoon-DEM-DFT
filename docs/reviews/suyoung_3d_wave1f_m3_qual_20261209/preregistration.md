# Suyoung 3D Wave 1F — 길 `(ii)` 생산자 벽 BC 고침 뒤 `Model 3 (full_mpm)` 8c 기준 재자격 검증 사전등록 초안 (`lab20261014` · `Mach 0.0025`)

- **작성일**: 2026-12-09 · **작성**: agy 실무 창 (가지 `agy/handoff-1209` · 바탕 `afd05b631`) · **지위**: **초안 — 결과 0 건 · GPU 투입 0 · 서버 실행 0 · 1저자 비준 및 뚜껑 BC 확정 전**
- **고정 범위 라벨 (제안)**: `DEVELOPMENT_DATA_ONLY / WAVE1F_M3_8C_ROUTE_II_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `contact_area_role: "diagnostic_only"` · 회수 숫자 표지 = **"개발 자료 · 새 코드 세대 (길 (ii) 벽 BC 고침)"**
- **사후 설계 표지 (정직한 기록)**: 이 등록 초안은 Wave 1E 공식 회수(`SCIENTIFIC_HOLD`), agy 판정 `W1E-HOLD-1208` (`W1EH-P101` 바닥 · `W1EH-P102` 뚜껑), 단계 0 CPU 분해(`docs/data/suyoung_3d_wave1e_stage0_20261209/README.md` · 행 4 `ROUTE_I_OR_II_FIRST_AUTHOR`), 1저자 12-09 길 `(ii)` 결정 및 뚜껑 `(a′)` 단계 1 CPU 비교(`lidramp_stage1_report_20261209.md`)를 **본 뒤** 설계하는 새 코드 세대 등록이다.
- **선행 근거**:
  - Wave 1E 사전등록 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/preregistration.md` (팔 구조 · 문턱 · 재접촉 규칙 `(나)` · 물리 시계)
  - HOLD 뒤 계획 v2 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/plan_after_hold_v2_20261208.md` (§2 · §4 Q7(가) · §5-1–§5-3)
  - 길 `(ii)` 생산자 고침 보고 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/README.md` (§1–§11 · §10 Q1–Q12 · §10-1 1저자 *"다 권고대로"*)
  - 뚜껑 `(a′)` 단계 1 CPU 비교 보고 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/lidramp_stage1_report_20261209.md` (`lidramp_stage1_20261209.json` · `lidramp_local_bitcheck_20261209.json`)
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
- **거부 (fail-closed)**: 비정수 `sz` 및 `k_floor < 2` 는 패킹 · Taichi 초기화 전 `ValueError` / CLI `rc = 2` 로 즉시 거부한다.

### 1-2. 뚜껑 BC — **비준 전 1저자 결정 관문 (`W1F-Q1`)**

- 단계 1 `(a′)` CPU 7팔 비교(`lidramp_stage1_report_20261209.md`)에서 도구 공식 출력은 `TECH_HOLD` (교차-CPU 0.01 MPa = 1 ULP 차 · 동일 기계 `D0 · D1 · D2 · G3` 100% 바이트 일치), 조건부 §11-5 규칙 판독은 **`A_PRIME_NO_REMOVAL` (0/4 후보)** 였다.
  - `R15L · R2L · R1S` 는 H-on 예측대로 위상만 옮기며 `M1` · `R` 이 악화되었고, `R2S` (`W=2 smoothstep`) 만 `M1` 을 `14.19 → 9.06 MPa` (`≥12 MPa` 0건) 로 줄였으나 `M6 R = 0.2249 · perm_p = 0.0002 < 0.01` 로 약한 위상 잠김이 남았다.
- 이에 따라 본 초안은 **뚜껑 BC 를 `W1F-Q1` 로 명시적 개방**하며, **1저자 `W1F-Q1` 확정 전에는 Wave 1F 생산자 최종 SHA-256 핀과 GPU 발사를 잠그지 않는다**:
  - **`(A)` 뚜껑 `(b)` 두 단 속도 + 압력 제어 유지 [권고 · README §10-1 / §11-5 사전 규칙 그대로]**:
    - 구현 절차: 새 인자(기본 끔)로 목표 근방 감속 + 압력 제어 유지 구현 → 시험 먼저(실패 재현 → 통과) → CPU 1 스레드 비트 증명(기본 끔 = Wave 1E 바이트 일치 · `k_floor` 단독 일치) → `bc_fix_generation` 새 표지(예: `w1f_route_ii_bc_v2`) 부여 → 최종 생산자 SHA-256 을 본 등록에 기입 후 1저자 GO.
    - 주의: 유지 규약이 고정 높이 → 압력 유지로 바뀌므로 `τ²` 측정 상태가 Wave 1E 와 다르며, 본 초안 §3 의 유지 관련 기술 검사를 압력 유지 규약에 맞게 결과 전 갱신한다.
  - **`(B)` `R2S` (`--lid-bc linear --lid-ramp-cells 2.0 --lid-ramp-shape smoothstep`) 채택**:
    - 현재 생산자(sha256 452af29b167ca9c5a64759c18519d91b115749c3469ca3ab4f8dbac9524e0e3a · `bc_fix_generation = w1f_route_ii_bc_v1`) 그대로 사용 · 고정 높이 유지 규약 보존.
    - 단, `R2S` 의 잔여 M6 위상 잠김(`perm_p = 0.0002`, 작은 CPU 침대 Mach 0.015)을 등록 한계로 명시하고 `W1EH-P102` 완전 해소로 주장하지 않는다.
  - **`(C)` `R2S` `Mach 0.0025` 작은 CPU 확인 런(단계 2) 먼저 실행 뒤 `(A)/(B)` 결정**:
    - 1저자 명시 GO 뒤 연구실 PC CPU 에서 `A1_M0025` · `R2S_M0025` 2팔 (~30–50분 [추정]) 확인 후 `(A)` 또는 `(B)` 확정.

### 1-3. 생산자 · 도구 핀 격리 (Q10 · Q12)

- **현재 기준 파일 SHA-256 (뚜껑 `(B)` 선택 시 최종 핀 · `(A)` 선택 시 구현 뒤 갱신)**:
  - `scripts/suyoung_3d_am_benchmark.py`: 452af29b167ca9c5a64759c18519d91b115749c3469ca3ab4f8dbac9524e0e3a *(뚜껑 `(b)` 구현 시 갱신 대상)*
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
| ④ | `w1f_m3_mu25_v0025_8c_shxy` | 0.25 | 0.0025 | 8 | **`0.125 0.125 0.0`** *(권고 · `W1F-Q2`)* 또는 `0.5 0.5 0.0` | 101 | **8c `(x, y)` 이동 관문** (`"z 정렬 시험 안 함"` 표지) | ≈ 2.45 h |
| ⑤ | `w1f_m3_mu25_v0025_8c_s202` | 0.25 | 0.0025 | 8 | `0.0 0.0 0.0` | 202 | **3 시드 (s202)** | ≈ 2.46 h |
| ⑥ | `w1f_m3_mu25_v0025_8c_s303` | 0.25 | 0.0025 | 8 | `0.0 0.0 0.0` | 303 | **3 시드 (s303)** | ≈ 2.32 h |
| ⑦ | `w1f_m3_mu25_v0025_6c_s101` | 0.25 | 0.0025 | 6 | `0.0 0.0 0.0` | 101 | **보고 전용 6c** (바닥 `k=3` 교정 뒤 첫 깨끗한 6c→8c→10c 증분비 `R`) | ≈ 0.81 h |
| ⑧ | `w1f_m3_mu00_v0025_8c_s101` | 0.00 | 0.0025 | 8 | `0.0 0.0 0.0` | 101 | **보고 전용 μ=0** (8c 마찰 기준) | ≈ 2.53 h |

- **Q4 vs Q5 이동 오프셋 정합 지적 (`W1F-Q2`)**:
  - `bcfix_route_ii_20261209/README.md` §10 Q4 문안은 `--grid-origin-shift 0.5 0.5 0.0` 을, §10 Q5 문안은 `계획 v2 Q5 (가) (16 오프셋 기하평균 · 이동 0.125 dx)` 를 병기했다.
  - 16 오프셋 격자 `{0, 0.25, 0.5, 0.75}² dx` 위에서 `(0.5, 0.5)` 이동은 16 오프셋 격자 자기 자신으로 매핑되므로(주기 이동 불변), 복셀 위상 불변성까지 어긋나게 시험하려면 `plan_after_hold_v2_20261208.md` §4 Q7(가) 의 **`0.125 0.125 0.0`** 이 수학적으로 정합하다.
  - **권고 (`W1F-Q2`)**: Q5 (16 오프셋 기하평균) 를 주 추정량으로 쓰므로 ④ 이동 인자를 **`0.125 0.125 0.0`** 으로 맞춘다 (`z = 0.0` 고정 · `"z 정렬 시험 안 함"` · 정수 `sz = 1` 팔 제외 = Q4 그대로).
- **12c 제외 (Q9)**: 바닥 고침으로 12c 가 가능해졌으나 한 팔 ≈ 12.6 h [추정] 비용으로 이번 등록에는 넣지 않고 다음 등록 후보로 둔다.
- **기계 · 시간 어림**: `ibb` RTX 3090 (제출 시점 `sinfo` · `squeue` 확인 필수 · 3장 기준 본 8팔 ≈ 23.5–28 GPU-h · 벽시계 ≈ 8.5–10 h + ⓪번 팔 ≈ 2.3–2.9 GPU-h [추정 · 뚜껑 `(b)` 채택 시 두 단 속도/압력 유지 추가 시간은 구현 뒤 재산정]).
- **사후 `ANALYZE_STATE` (입계 면저항 · 보고 전용)**: ① ② ③ ④ `.npz` × `{r_gb = 0, R_ASR = 3e-6 Ω·m² @ σ_bulk 0.3, 1.0 S/m}` = 12건 (Wave 1E §3 그대로).

---

## 3. 관문 · 문턱 · `τ²` 주 추정량 · 재접촉 규칙 (Q5 · Q6)

### 3-1. 관문 문턱 (Wave 1D §5 = Wave 1E §4 그대로 · 변경 0 건 · 정확 십진 엄격 `<`)

1. **`EVAL_W1F_QS` (① ↔ ②)**: `|ΔΦ| < 0.01` · `|Δf_AM| < 0.05` · `rel_tau2 < 0.05` · 속도비 `[0.49, 0.51]` · 같은 충전 · 유지 시간 `<= 0.5%` (뚜껑 `(b)` 압력 유지 채택 시 유지 시간 검사 규약만 구현 전 별도 명시) · KE 감소비 및 속도 지수 보고 (`< 3.0` 시 미끄러짐 섞임 표지).
2. **`EVAL_W1F_GRID_SHIFT`**:
   - 정련 (① ↔ ③): `|ΔΦ| < 0.01` · `|Δf_AM| < 0.05` · `rel_tau2 < 0.10`.
   - 이동 (① ↔ ④ · `(x, y)` 만): `|ΔΦ| < 0.005` · `|Δf_AM| < 0.03` · `rel_tau2 < 0.05` · 8c `dx` 이동 진단 표지 (`shift_d_phi >= 0.005` ∧ `0.35 <= |Δh/dx_8| <= 0.65` → 표지만).
   - 보고 전용 ⑦ (6c): 세 수준 증분 (`6c → 8c → 10c`) 및 `R = |d68| / |d810|` 보고 (문턱 없음 · 게이트 비투입).
3. **`EVAL_W1F_SEEDS` (① · ⑤ · ⑥)**: 평균 · SD · CV% · `tau2` 로그 통계 · 서로 다른 `pack_sha256` 셋 · 짝마다 압력 동등성 `< 10%` (`p_top` · `p_bot` · `p_mean`).
4. **기계 공통**: `0 <= KE_AM/W_ext < 0.01` · `0 <= KE_SE/W_ext < 0.01` · `reached_target` · 목표 압력 편차 `< 15%` · 비교 짝 압력 동등성 `< 10%` · 3 프레임 목표 판정 (Wave 1E §4 그대로).
5. **수송 분리 게시**: 기계 판정 (`mechanical_verdict`) ↔ 수송 판정 (`transport_verdict`) 분리 게시 · 둘 다 닫혀도 `three_dimensional_go: false`.

### 3-2. `τ²` 주 추정량 (Q5 · 결과 전 고정)

- **주 추정량**: 각 팔의 유지 끝 `load` 상태 `.npz` 에 대해 `(x, y)` 면 안 주기 이동 `(δx, δy) ∈ {0, 0.25, 0.5, 0.75}² dx` **16 오프셋** 에서 `compute_voxel_metrics_and_tau2` 를 실행해 얻은 `tau2_bulk_fv` 의 **기하평균** `τ²_geom16 = exp((1/16) Σ ln τ²_m)`.
- **비관통 fail-closed 규칙 (계획 v2 §4 Q7(가))**: 16 오프셋 중 **단 하나라도** 비관통(`se_percolating == false` 또는 `σ_rel == 0`) 이거나 FV 미수렴(`fv_converged == false`) 이면 그 팔의 `τ²_geom16` 는 **정의되지 않음 (`None`)** 으로 두고, 해당 팔이 포함된 모든 수송 관문을 **`SCIENTIFIC_HOLD` (미수렴이면 `TECH_ERROR`)** 처리한다 (비관통 오프셋을 평균에서 제외하지 않는다).
- **병기 (보고 전용)**: 단일 원점 `(0, 0)` 의 `τ²_single`, 16 오프셋 `CV%` · `min/max`, 그리고 `mean(φ_SE) / mean(σ_rel)` 비를 함께 보고한다.
- **1칸 굴림 자기 시험 (`C1R`)**: ① 팔에 대해 `(1, 1)` 칸 주기 굴림 동치(`roll_check`)를 필수 기술 검증으로 포함한다.

### 3-3. 재접촉 규칙 (Wave 1E §5-3 `(나)` 그대로)

- 엄격 탐지 · 문턱(`1e-4 GPa`) · `status` 유지 · 오직 `'재접촉만 있는 INCOMPLETE'` 1종만 누름 쪽 게이트 자격을 유지하고 탈압 쪽 관측량(`springback_pct`, `phi_after_unload_bed`, `z_bed_unload_um`, `voxel_unload.*`) 은 `UNLOAD_RECONTACT_HOLD` 표지 · 그 밖의 `AM_3WAY_INCOMPLETE` 또는 내부 불일치 = `TECH_ERROR` · 재접촉 자동 재실행 금지 (`auto_rerun_on_recontact: false`).

---

## 4. 기술 관문 (Q7 · Q2) 및 새 Wave 1F 도구 무결성 계약 (`W1ES0-P201` · `W1ES0-P301`)

### 4-1. 팔별 기술 관문 (Q7 · 하나라도 어긋나면 해당 팔 `TECH_ERROR` · 판정 없음)

| 항목 | 검사 조건 (fail-closed) |
|---|---|
| BC 세대 · 모드 표지 | 본 팔 ①–⑧: 영수증 `bc_fix_generation` == 등록 세대 · `floor_bc == "k_floor"` · `lid_bc` (및 경사/압력유지 키) == `W1F-Q1` 확정값. 선행 ⓪번 팔: BC 키 부재(`legacy` 기본 끔). |
| 바닥 고정면 정합 | `floor_plane_k == z_floor_base_cells + sz` (정수) · `floor_plane_box == z_floor_box` (영수증 6자리 반올림 일치) · 비정수 `sz` 거부. |
| `.npz` BC 표지 정합 | 상태 `.npz` 에 동일 BC 표지 멤버 존재 (참고: 영수증 키 5개 vs `.npz` 멤버 4개 — `floor_plane_box` 는 영수증 전용임을 코드 · 문서에 정밀 명기). |
| 바닥 투과 금지 | 누름 뒤 최저 물질점 `z_min >= z_floor_box - 0.6 * dx` (`.npz` 입자 좌표로 사후 검증 · 바닥 누락 방지). |
| Wave 1E 공통 기술 검증 | Wave 1F 라벨 · `physics_result/stage3_go/three_dimensional_go == false` · `dens_gen == "lab20261014"` · `n_se == 2555` · `voxel_load.downsample_used == 1` (`W1DE-P201` 고침) · `state_npz_sha256` 일치 · `v_wall` `<= 0.01%` · `0 <= KE` · `nonfinite_count == 0` · `fv_converged` · `se_grain_ids_valid` · 등록 역할 1:1. |
| **Q2 사후 표지 뚜껑 위상 진단 (보고 전용)** | 각 팔의 가압 trace 에 대해 등록 b3(첫 ¼ 몰림) 외에 **어느 ¼ 칸이든 몰림 (`4 × binom_tail < 0.01`, `n ≥ 4`, 4 · 8 MPa)** 과 **M6 위상 벡터 `R` · 순열 `p`** 를 사후 진단 보고 열로 함께 기록한다 (판정 문턱 아님 · 사후 표지). |

### 4-2. 새 Wave 1F 도구 필수 무결성 계약 (`W1ES0-P201` 6종 거부 + `W1ES0-P301` LF 고정)

새로 작성할 Wave 1F 도구(`scripts/suyoung_3d_wave1f.py` · 16오프셋 후처리기 · 보고 생성기 · ibb 블록 생성기)는 **시험 먼저** 아래 7개 불변식을 모두 통과해야 한다:

1. **[`W1ES0-P201` #1 · 시험 전용 영수증 거부]**: `label` 이 `TEST_ONLY*` 이거나 `registry_overridden == True` 인 영수증이 보고/평가에 들어오면 `rc = 2, status = "REFUSED"` 로 즉시 거부.
2. **[`W1ES0-P201` #2 · 자기 도구 SHA-256 직접 대조]**: 영수증 간 `tool_sha256` 일치만 보지 않고, **실행 중인 도구 파일 자체의 `sha256_file(__file__)` 와 직접 대조**하여 양측이 동시에 변조된 영수증도 거부.
3. **[`W1ES0-P201` #3 · `case_plan_sha256` 직접 대조]**: 영수증의 `case_plan_sha256` 을 등록된 팔/오프셋 계획의 재계산 해시와 직접 대조하여 불일치 시 거부.
4. **[`W1ES0-P201` #4 · `producer_sha256` 3파일 직접 대조]**: `producer_ok` 불리언을 신뢰하지 않고 영수증의 `producer_sha256` 딕셔너리 3항목(`suyoung_3d_am_benchmark.py`, `suyoung_3d_stage4_dev.py`, `additives.py`)을 등록 상수 `WAVE1F_PRODUCER_SHA256` 과 직접 대조하여 불일치 시 거부.
5. **[`W1ES0-P201` #5 · 입력 전후 SHA-256 직접 대조]**: `inputs[]` 전 항목에 대해 `sha256 == sha256_expected == sha256_after` 및 `sha256_ok == True` 를 직접 대조하여 불일치 시 거부.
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

### 5-2. 계층 2 — 사후 `.npz` CPU 피복 · 계면 보고 모듈 (`W1F-Q4` 권고 · 생산자 무변경 · 시험 먼저)

설계 메모 `mpm_coverage_interface_design_memo_20261103.md` §4-1 · Q1–Q8 의 핵심 계약을 **생산자를 수정하지 않는 사후 CPU 분석 도구**로 Wave 1F `.npz` 상태(초기 씨앗 상태 + 유지 끝 `load` 상태)에 적용해 다음 보고 열을 산출한다:

| 보고 열 묶음 | 정의 (설계 메모 §4-1 · Q1–Q8 준수) | 해소하는 기존 결함 |
|---|---|---|
| **피복 주 값 `C(0)` 기준 셋** | 분모 = **AM 자유 표면** (AM–AM 가림 제외 · `x, y` 최소 영상 · `z` 비주기) · 간격 `b = 0` (닿음): **`C_rigid(0)`** (초기 AM–SE 구면 해석 cap) · **`C_seed(0)`** (동일 함수의 씨앗 래스터) · **`C_end(0)`** (유지 끝 `load` 상태 AM\|SE 접촉 분율) | `MPMC-01` (닿음 정의) · `O2` (자유 표면 분모) · `MPMC-03` (`x, y` 주기) |
| **소성 증가분 · 이산화 치우침** | **`ΔC = C_end(0) − C_seed(0)`** (MPM 소성 감싸기 고유 몫) · **`bias_seed = C_seed(0) − C_rigid(0)`** (이산화 치우침) 를 항상 나란히 병기 | `MPMC-02` (씨앗 치우침 분리) |
| **보조 근접 띠 (선택)** | 필요 시 `hertz` · `tabor` 명칭을 폐기하고 **`near_b_<µm>`** (예: `near_b_1dx`) 로 격자 폭 `dx` 와 함께 병기 | `O1` (격자 유산 명칭 충돌) |
| **AM\|SE · SE–SE 계면 census** | `.npz` 의 `se_grain_id` (R1-03 int64 불변 할당) 기반으로 이웃 셀 면 집합 `F_AM_SE` · `F_SE_SE(i,j)` 추출 → `A_raw = \|F\|·dx²`, 법선/coarea 보정 면적 `A_n`, 접촉 쌍 수, 등가 접촉 반경 비 `a_eq/dx` 분포, 16개 `(x, y)` 오프셋에서의 피복 · 계면 `CV%` 보고 (**기하 census 전용 · 막 솔브 없음** = Q7 준수) | `VX4` (Voronoi 공극 과대 배제) · `G2` (계단 면적 병기) |
| **결손 상 표지** | 침대에 존재하지 않는 상(예: 단일 AM 시 빈 상)은 `0.0` 이 아닌 **`null` (`None`)** 로 기록 | `WEB-10` |

- **사후 모듈 필수 단위 시험 (설계 메모 §5-1 준용 · 실제 `.npz` 열람 전 통과 필수)**:
  - `T1` (AM–SE 구면 cap 손풀이 일치) · `T4` (`x, y` 반상자 주기 이동 불변) · `T5` (`z` 비주기 판별) · `T7` (`(1,0,0)/(1,1,0)/(1,1,1)` 계단 보정 확인) · `T12` (무변형 끝 상태 `ΔC == 0`) · `T14` (없는 상 `None`) + 변이 시험(가림 제외 끔 · 주기 끔 · 씨앗 빼기 끔 각각 실패 확인).
- **문헌 대조 한정어**: 본 3D 구면 접촉 피복 `C(0)` 및 `a_real_over_a_am` 은 문헌의 2D SEM 단면 피복과 다른 물리량이며, 2D 단면 · 해상도 띠를 맞추기 전에는 나란히 수치 비교하지 않는다.

---

## 6. 결과 전 예상 (Q11 · 판정 아님 · 결과 뒤 문턱 불변)

1. **SEEDS 아래판 짝 동등성 (Q11)**: 작은 CPU 침대에서 선형 뚜껑이 목표 판정 시 두 판 압력 차를 크게 줄였으므로(`0.180 → 0.015 GPa`), Wave 1F 에서는 **SEEDS 아래판 짝 동등성이 좋아지는 방향**으로 예상한다 — 단, 크기는 적지 않는다 `[추정]`.
2. **6c → 8c → 10c 세 수준 수렴**: `k_floor` 로 6c 의 `−1.00 dx` 바닥 오프셋이 제거되어 처음으로 동일 바닥 정의의 세 수준 증분비 `R` 을 얻는다. 방향 · 크기 예측은 고정하지 않는다 `[미확인]`.
3. **`(x, y)` 이동 관문 (① ↔ ④)**: 바닥 창 오프셋 몫(`−0.2085`, 단계 0) 이 제거되고 16 오프셋 기하평균으로 복셀 위상 요동(`CV ≈ 1.0–1.3%`) 이 완화되나, 단계 0 에서 지배적이었던 동역학 몫(`−0.3008`) 이 뚜껑 고침(`W1F-Q1`) 뒤 문턱 `rel_tau2 < 0.05` 안으로 들어올지는 `[미확인]`.
4. **재접촉**: `Mach 0.00125` 반속 팔 ② 에서 탈압 재접촉이 여전히 발생할 수 있으나, 규칙 `(나)` 에 따라 누름 쪽 QS 관문은 정상 판정되고 탈압 쪽만 `UNLOAD_RECONTACT_HOLD` 표지가 붙는다.

---

## 7. 1저자 확인 질문 (Wave 1F 비준 전 · `W1F-Q1`–`W1F-Q5`)

> `bcfix_route_ii_20261209/README.md` §10-1 에서 1저자께서는 Q2–Q12 를 *"Wave 1F 등록 초안에 한꺼번에 넣고 그때 확인"* 하도록 지시하셨습니다. 아래 다섯 질문에 답해 주시면 그 확정안으로 Wave 1F 도구(시험 먼저)와 ibb 블록을 작성하겠습니다.

| Q | 항목 | 선택지 | 권고 (한 줄) |
|---|---|---|---|
| **W1F-Q1** | **뚜껑 BC (핵심 · `(a′)` 단계 1 뒤)** | `(A)` 뚜껑 `(b)` 두 단 속도 + 압력 유지 구현 (시험 먼저 · 비트 증명 뒤 발사) / `(B)` `R2S` (`W=2 smoothstep` · 고정 높이 유지 · 잔여 M6 약잠김 한계 표지) / `(C)` `R2S` `Mach 0.0025` CPU 확인 런 먼저 (~30–50분) | **`(A)` 뚜껑 `(b)`** (사전 규칙 README §11-5 그대로; 고정 높이 유지를 지키고 싶으시면 `(C)` 뒤 `(B)` 검토) |
| **W1F-Q2** | **④ 이동 팔 오프셋 정합 (README §10 Q4 vs Q5)** | `(가)` **`0.125 0.125 0.0`** (16 오프셋 격자와 어긋난 반-오프셋 · plan v2 §4 Q7(가)) / `(나)` `0.5 0.5 0.0` (둘 다 `z=0` · `"z 정렬 시험 안 함"`) | **`(가)` `0.125 0.125 0.0`** (16 오프셋 주 추정량과 수학적 정합) |
| **W1F-Q3** | **GPU 첫 확인 0번 팔 (Q8)** | `(가)` 포함 (`legacy` 8c ① 1팔 · ≈ 2.3–2.9 GPU-h · 보고 전용) / `(나)` 생략 | **`(가)` 포함** (CPU 비트 증명이 못 덮는 GPU 경로 첫 확인) |
| **W1F-Q4** | **보류 ② 피복 · 계면 보고 범위** | `(가)` 계층 1(영수증 기본) + 계층 2(사후 `.npz` `C_rigid/C_seed/C_end` · `ΔC` · SE–SE census · 생산자 무변경 · `diagnostic_only`) / `(나)` 계층 1만 | **`(가)` 계층 1+2 함께** (보류 ② 설계 메모 Q1–Q8 을 생산자 무변경 CPU 사후 모듈로 깔끔히 흡수) |
| **W1F-Q5** | **나머지 README §10 항목 일괄 확정** | Q2 (어느 ¼ 몰림 + M6 사후 표지) · Q3 (Wave 1E 꼴 8팔 · Mach 0.0025) · Q5 (16 오프셋 기하평균 · 비관통 HOLD) · Q6 (문턱 무변경) · Q7 (기술 관문) · Q9 (12c 제외) · Q10 (Wave 1E 도구 유지 · Wave 1F 새 도구 + `W1ES0-P201`/`P301`) · Q11 (방향만 예상) · Q12 (재사용 0) | **전부 권고대로 일괄 확정** |

---

## 8. 실행 순서 (비준 뒤 · 결과 0 건 유지)

1. 1저자 `W1F-Q1`–`W1F-Q5` 결정 + `agy 반박 창` (`W1F-LRP-1209`) 반박 리뷰 수령 · 처분.
2. `W1F-Q1 = (A)` 인 경우: 뚜껑 `(b)` 구현 (시험 먼저 → CPU 1 스레드 비트 증명 → `agy 반박 창` 확인 → 본 등록 최종 생산자 SHA-256 기입).
3. Wave 1F 새 도구 (`scripts/suyoung_3d_wave1f.py` · 16오프셋 + 계층 2 피복/계면 사후 모듈 · ibb 블록 생성기) 구현 — **시험 먼저** (`W1ES0-P201` 6종 변조 반례 거부 · `W1ES0-P301` LF 고정 · 피복/계면 `T1/T4/T5/T7/T12/T14` · Slurm 흉내 건식 시험).
4. 1저자 발사 GO (본 등록 끝에 날짜 · 말씀 한 줄 추가 — 문턱 · 규칙 변경 없음).
5. `ibb` RTX 3090 제출 (`sinfo` · `squeue` 확인 · 0번 GPU 확인 + 본 8팔) → 회수 · 평가 · `agy 반박 창` 숫자 교차검증 → 1저자 판정.
