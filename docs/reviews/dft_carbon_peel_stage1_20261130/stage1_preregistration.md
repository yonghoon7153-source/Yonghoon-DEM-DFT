# DFT 별건 Stage 1 — Ag–C ↔ VGCF (CNF) 계면 띠 수직 박리 시범 사전등록 (실행 전 잠금)

- **지위**: **사전등록 (실행 전 잠금 · Stage 1 박리 결과 0건)**. 1저자 Stage 1 실행 승인(2026-11-30 밤)에 따라 본 계산 착수 전에 기하·접촉 법칙·물성·압력 이력·평형 기준·후처리 정의·사전 예측 및 판정 기준을 고정한다.
- **선행 근거**:
  - Step A 법칙 목록(LAMMPS `granular jkr` · `BPM`): `docs/reviews/dft_carbon_peel_front_20261130/stepA_liggghts_contact_catalog.md`
  - Step B2 LAMMPS `granular jkr` 2구 20건 (`PASS 8/8`, `γ = W/2` 확인): `docs/reviews/dft_carbon_peel_front_20261130/stepB2_lammps_jkr_results.md`
  - Step B3 LAMMPS `bpm/rotational` 2구 6건 (`PASS 6/6`, `units micro` 확정): `docs/reviews/dft_carbon_peel_front_20261130/stepB3_lammps_bpm_results.md`
  - Step C 설계 메모 (편지 3 v2 반영): `docs/reviews/dft_carbon_peel_design_memo_20261130.md`
  - Stage 0 3,055구 실스케일 배치·비용 시험: `docs/reviews/dft_carbon_peel_front_20261130/stage0_smallbox_dryrun_cost.json`
  - 트랙 정본: `docs/adhesion_agc_interlayer_20260923.md`

---

## 1. 잠금 엔진 · 단위 · 필수 라벨

| 항목 | 잠금 값 | 근거 / 비고 |
|---|---|---|
| 엔진 · 빌드 | LAMMPS `stable_30Sep2026_update1` (상류 핀 `098ffdefa525cabc82272925de02e9884f58c657`), 패키지 `MOLECULE BPM GRANULAR RIGID`, `lmp_serial` | Step B2 · B3 동일 바이너리 |
| 단위계 | **`units micro`** (`µm`, `pg`, `µs`; 힘 `nN`, 응력 `kPa`, `1 MPa = 10³ kPa`, `1 J/m² = 10³ pg/µs²`, `1 MPa·µm = 1 J/m²`) | Step B3에서 확인한 `bond_bpm_rotational.cpp` SI `EPSILON = 1e-10` 전단력 누락 회피 |
| 접촉 법칙 | `pair_style granular` · `jkr <E_in> <eta_n0> <nu> <W/2>` + `tangential mindlin NULL 1.0 0.3` + `damping viscoelastic` | Step B2 실측 `F_pull / (1.5πR*W) = 1.0000` |
| CNF 사슬 결합 | `bond_style bpm/rotational overlay/pair yes smooth no break no` (`atom_style bpm/sphere`, `special_bonds lj/coul 1.0 1.0 1.0`) | Step B3 6/6 통과 · `d = 0.25 µm`, `E_|| = 100 GPa` 오일러-베르누이 빔 환산 |
| 시간간격 | `dt = 5.0e-6 µs` (`5 ps`) | 최소 레일리 시간(`1.206e-4 µs`, Ag 60 nm)의 `0.041×`, CNF 축 진동주기(`1.15e-4 µs`)의 `1/23`, 굽힘 주기의 `1/29` |
| 필수 라벨 1 | **`"결합제 없음"` (`binder = none`)** | VGCF 고체 부피 45.9% SBR · Ag–C 8.9% PVDF 미포함; 결합제 유무에 따른 강도·인성 증감 방향 단정 금지 |
| 필수 라벨 2 | **`LAMMPS jkr 힘 제어 이탈점 절단 (F_pull 1.000× · 고정변위 JKR 일 대비 0.6931×)`** | Step B2 소스·실측 확정 (`pulloff_distance` = `a_F` 절단) |
| 필수 라벨 3 | **CNF `W_CC = 0.332 J/m²` = 이상 흑연 기저면(basal plane) 2체 DFT 고정 입력** | 컵 적층형 CNF 외벽 흑연 가장자리 면 · 비정질 CB · 산소기는 `W` 밖 |

---

## 2. 상자 기하 · 조성 · 접촉 물성 (실제 크기 1:1 · 축척 없음)

- **면내 주기 상자**: `Lx = Ly = 2.0 µm` (`A_app = 4.0 µm²`, `boundary p p f`).
- **하부 VGCF (CNF) 층** (Kang 2026 표 S2·S4: **CNF `66.7` / SBR `33.3 wt%`**, 목표 기공률 `70%` → CNF 고체 부피분율 `(1 - 0.70) × 0.5406 = 0.1622`; 요청자 `75.2/24.8` 미사용):
  - `15`개 주기 교차 CNF 섬유(`5`개 교차 층 `x/y/x/y/x` × 층당 `3`개 섬유, 섬유당 `8`개 구 × `d = 0.25 µm`, 총 **`120` CNF 구 · `120` 주기 `bpm/rotational` 결합**, `H_vgcf_init = 1.50 µm`, 달성 CNF 부피분율 `0.1636`).
  - 면내 방향 분포: 2D 등방 교차(50% `x`, 50% `y`, 층별 무작위 횡 이동·미세 높이 요동, 시드별 독립 생성).
  - CNF `bpm/rotational` 빔 강성 (`d = 0.25 µm`, `L = 0.25 µm`, `E_|| = 100 GPa`, `ν = 0.30`):
    - `k_r = E_|| A / L = 1.963e7 pg/µs²`, `k_s = G A / L = 7.552e6 pg/µs²`, `k_t = G J / L = 5.899e4 pg·µm²/µs²`, `k_b = E_|| I / L = 7.669e4 pg·µm²/µs²`, 감쇠 `γ_n = 180`, `γ_s = 110`, `γ_t = 0.80`, `γ_b = 0.90` (`ζ ≈ 0.25`).
- **상부 Ag–C 층** (Kang 2026 표 S4: **CB `69` / Ag `23` / PVDF `8 wt%`**, `Ag:CB = 1:3` 질량비, 목표 기공률 `38%`, `H_agc_target = 1.20 µm`):
  - CB 응집체 구 `1,797`개 (`d = 0.14 µm`, `ρ = 1.58 g/cm³`, `E = 5 GPa`, `ν = 0.30`) + Ag 구 `1,146`개 (`d = 0.06 µm`, `ρ = 10.49 g/cm³`, `E = 20 GPa`, `ν = 0.37`), 총 **`3,063`구** (`Ag:CB = 0.3333` 정확 일치, `binder = none` 기준 CB+Ag 고체 부피분율 `0.5649`).
  - Ag–C `450 / 500 MPa` 사전 압착 이력은 목표 기공률(`38%`) 직접 배치로 처리하고 `limits_note`에 기록한다(후속 Stage 2 민감도 대상).
- **쌍별 LAMMPS `jkr` 입력표** (`gran_sub_mod_normal.cpp:322-342` `Emix = E_in / (2(1-ν²))` 검증 식 반영 → 이종 쌍 `E_in = 2(1 - ν_ij²) E*`):

| 쌍 `(i, j)` | `E_in` (`GPa`) | `ν_ij` | `E*` (`GPa`) | `W` (`J/m²`) | `γ = W/2` (`micro`) | `eta_n0` (`micro`) | 근거 |
|---|---|---|---|---|---|---|---|
| `1–1` (CNF–CNF) | `20.000` | `0.300` | `10.989` | `0.332` | `166.0` | `1.8e5` | `W` DFT 2체 고정 · `E_perp, η` 가정 `[미확인]` |
| `2–2` (CB–CB) | `5.000` | `0.300` | `2.747` | `0.332` | `166.0` | `2.0e5` | `W` DFT 2체 고정 · `E, η` 가정 `[미확인]` |
| `3–3` (Ag–Ag) | `20.000` | `0.370` | `11.586` | `0.332` | `166.0` | `5.0e5` | 층 내부 소수 접촉 (`0.332` 보수 하한 가정 `[미확인]`, 층간 0건) |
| `1–2` (CNF–CB) | `8.000` | `0.300` | `4.396` | `0.332` | `166.0` | `2.0e5` | `W` DFT 2체 고정 · `E*` 이종 정합 |
| `1–3` (CNF–Ag) | `20.028` | `0.335` | `11.280` | `0.493` | `246.5` | `3.0e5` | `W` DFT 흑연 3층 고정 · `E*` 이종 정합 |
| `2–3` (CB–Ag) | `7.886` | `0.335` | `4.441` | `0.493` | `246.5` | `3.0e5` | `W` DFT 흑연 3층 고정 · `E*` 이종 정합 |

---

## 3. 잠금 실행 행렬 (`7`런 + 독립 대조 `1`런)

| `case_id` | 갈래 | 압력 이력 (`방식 B`) | 시드 | `v_pull` (`m/s`) | 목적 |
|---|---|---|---|---|---|
| `S1_pouch1_B_s101` | 파우치 | `1 MPa → 0 MPa → 당김` | `101` | `0.10` | 파우치 기본 시드 1 |
| `S1_pouch1_B_s202` | 파우치 | `1 MPa → 0 MPa → 당김` | `202` | `0.10` | 파우치 기본 시드 2 |
| `S1_pouch1_B_s303` | 파우치 | `1 MPa → 0 MPa → 당김` | `303` | `0.10` | 파우치 기본 시드 3 |
| `S1_mold20_B_s101` | 몰드 | **`150 MPa` (라미네이션) → `20 MPa` → `0 MPa` → 당김** | `101` | `0.10` | 몰드 기본 시드 1 |
| `S1_mold20_B_s202` | 몰드 | **`150 MPa` → `20 MPa` → `0 MPa` → 당김** | `202` | `0.10` | 몰드 기본 시드 2 |
| `S1_mold20_B_s303` | 몰드 | **`150 MPa` → `20 MPa` → `0 MPa` → 당김** | `303` | `0.10` | 몰드 기본 시드 3 |
| `S1_pouch1_B_s101_vhalf` | 파우치 | `1 MPa → 0 MPa → 당김` | `101` | **`0.05`** (`v/2`) | 준정적 속도 절반 확인 |
| `S1_vgcf_5MPa_check` | 독립 대조 | VGCF 단독 `0 → 5 MPa` 단축 압축 (주기 옆 구속) | `101` | — | Kang 2026 Fig. S12 (`5.58%`, `≈ 90 MPa`) **무보정 독립 대조** |

---

## 4. 가압 · 제하 · 당김 절차 및 평형 기준

1. **압축·서보 가압 (Phase 0–1)**: 마찰 없는 평탄 상부 벽(`fix wall/gran ... zplane NULL v_ztop contacts`)으로 `P_form` (`1 MPa` 또는 `150 MPa`)까지 부드럽게 가압·서보 평형, 몰드 갈래는 이어서 `20 MPa` 구동압으로 서보 제하·평형.
2. **무하중 제하 평형 (Phase 2, 방식 B)**: 상부 벽을 침대에서 완전히 떼고(`F_wall = 0`), 배경 점성 감쇠를 순차적으로 끄며 순수 접촉 감쇠만으로 자유 평형에 도달시킨다. 평형 직후(`δ = 0`) 아래 값을 잠가 기록한다:
   - `n_contacts_interlayer_start` (형 `1` ↔ 형 `{2,3}` 활성 JKR 접촉 수), `n_contacts_intralayer_start`,
   - `contact_area_ratio_start = Σ(π a_ij²) / A_app` (`gran_sub_mod_normal.cpp` 정확 JKR 접촉반경 `a(δ)` 식 사용),
   - `residual_overlap_at_zero_nm` (층간 접촉의 평균·최대 겹침 `δ_ij`), 달성 층 두께 및 기공률.
3. **그립 · 계면 띠 정의 및 변위 제어 당김 (Phase 3)**:
   - 하부 그립(`bot_grip`): 바닥 1층 CNF 섬유(`layer 0`, `z_init < 0.35 µm`, 3개 섬유 24구)를 `fix move linear 0 0 0` 고정(하부 벽 해제 → `F_bot = +Σ fz(bot_grip)`로 순수 내부 반력 계측).
   - 상부 그립(`top_grip`): 제하 평형 시 Ag–C 최상단 `0.25 µm` 이내 자유 입자를 `fix move linear 0 0 +v_pull` 이동(`F_top = -Σ fz(top_grip)` → `σ = F_top / A_app`, 인장 `+`).
   - 계면 띠(`top_band`, `bot_band`): 제하 평형 층간 접촉 평균 높이 `z_int` 기준, `top_band` = `[z_int - 0.30, z_int + 0.45] µm` 내 비그립 Ag–C 입자, `bot_band` = `[z_int - 0.55, z_int + 0.30] µm` 내 비그립 CNF 구. 분리변위 `δ = (z̄_top_band - z̄_bot_band) - (z̄_top_band,0 - z̄_bot_band,0)`.
   - 종료 조건: `n_contacts_interlayer == 0` 및 `|σ| < 0.005 σ_max` 연속 충족 또는 최대 당김 `0.45 µm` 도달.
4. **후처리 (편지 3 §5 그대로)**:
   - 초기 강성 `K = dσ/dδ` (`MPa/µm`): 피크 이전 선형 구간 `[0.10 σ_max, 0.50 σ_max]` 최소제곱 기울기(`K_fit_range_um` 명시).
   - `G_DEM = ∫_{σ>0, δ≥0} σ(δ) dδ` (`1 MPa·µm = 1 J/m²`).
   - 선형 감소형 CZM: `δ_0 = σ_max / K`, 그리고 `delta_f_def` 두 정의 병기(`energy_matched`: `δ_f = 2 G_DEM / σ_max`, `G_CZM = G_DEM`; `full_detach`: `δ_f = δ_full`, `G_CZM = 0.5 σ_max δ_full`, 비 `G_CZM / G_DEM` 보고).
   - `break_location`: `interlayer` (층간 분리 >80%), `intralayer_AgC`, `intralayer_VGCF`, `mixed` 분류.

---

## 5. 사전 예측 및 건전성 기준 (실행 전 잠금)

| ID | 사전 예측 / 기준 | 근거 |
|---|---|---|
| **P1** | `binder = none` 파우치(`1 MPa`) 기준 `σ_max` 차수 `~0.3 – 3 MPa`, `G_DEM` 차수 `~0.01 – 0.3 J/m²` (`G_DEM / W_CC < 1`) | 단일 `CB–CNF` `F_jkr = 70.2 nN` × `70%` 다공 VGCF 접촉 밀도(`~5–30 µm⁻²`); 실접촉 면적비 `<< 1` |
| **P2** | **몰드(`150 → 20 → 0`) > 파우치(`1 → 0`)**: 몰드 갈래의 `n_contacts_interlayer_start`, `contact_area_ratio_start`, `σ_max` 가 파우치 갈래 중앙값 대비 뚜렷이 큼 (`> 1.2×`) | `150 MPa` 라미네이션이 Ag–C 입자를 VGCF 기공·섬유 표면에 깊게 밀착시켜 제하 후에도 JKR 점착 접촉이 잔류 |
| **P3** | **준정적·평형 기준**: (a) `v` vs `v/2` 상대차 `|σ_max(v) - σ_max(v/2)| / σ_max(v/2) ≤ 10%` (목표 `≤ 5%`), (b) 피크 부근 작용-반작용 상대차 `|F_top - F_bot| / max(F_top, F_bot) ≤ 2%`, (c) 제하 끝 평형 운동에너지비 `KE / PE ≤ 10⁻³` (목표 `≤ 10⁻⁴`) | `v_pull / c_s ≈ 5.6×10⁻⁵`, 점성/JKR 힘 비 `< 1%` |
| **P4** | **Fig. S12 독립 대조 (보정 금지)**: `binder = none` (SBR 45.9 vol% 미포함) · 주기 옆 구속 VGCF 매트의 `5 MPa` 변형률·할선 계수는 원고 Fig. S12 (`5.58%`, `≈ 90 MPa`, 옆 구속 `[미확인]`)와 차이가 날 수 있으며, 보정 없이 정직하게 보고 | 편지 3 §1 "맞추는 입력 아님" 원칙 |
