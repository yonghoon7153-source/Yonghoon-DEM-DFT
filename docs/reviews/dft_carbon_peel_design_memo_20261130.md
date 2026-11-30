# Step C — 탄소 두 장 수직 박리 DEM 작은 상자 설계 메모 틀 (두 갈래 · 결과 0건 · 요청자 답 대기)

- **지위**: 설계 메모 틀 (개발 · **결과 0건 · 작은 상자 본 계산 미실행**). 요청자 답(§7 빈칸)과 B · B2 결과 뒤 Claude · 1저자가 두 갈래 중 하나를 확정하고 별도 결과 전 등록을 거쳐 시범 런을 연다.
- **선행 근거**:
  - Step A 법칙 목록: `docs/reviews/dft_carbon_peel_front_20261130/stepA_liggghts_contact_catalog.md`
  - Step B0/B1 두 구 대조: `docs/reviews/dft_carbon_peel_front_20261130/stepB0_twosphere_prereg_predictions.md` · `stepB1_twosphere_results.md` · `stepB1_twosphere_results.csv` · `stepB1_ced_jkr_table.csv`
  - **Step B2 상태 (완료 · PASS)**: 1저자 GO 뒤 이 PC(WSL)에 상류 LAMMPS `stable_30Sep2026_update1` (상류 핀 `098ffdefa525`, `GRANULAR` · `RIGID` · `MOLECULE`) 직렬·MPI 빌드 완료 후, 사전등록(`stepB2_lammps_jkr_prereg_predictions.md`)을 먼저 봉인하고 20건 두 구 시험(`stepB2_lammps_jkr_results.md` · `stepB2_lammps_jkr_results.csv`)을 실행해 `P1`–`P4` 전항목 통과. **중요 실측 발견**: LAMMPS `GranSubModNormalJKR` 은 $\delta < 0$ 인장 목을 유지하고 $F_{\text{pull}} = 1.5\pi R^* W$ (`1.0000×`) 를 전 크기·강성에서 정확히 재현하나, 이탈점이 힘 제어 지점 $|\delta(a_F)| = 0.48075\,|\delta(a_c)|$ (`F_detach = -1.5πR*W`) 에서 절단되므로 떼는 일은 힘 제어 JKR 대비 **`1.0000×`**, 덧붙임 §2 고정 변위 JKR($a_0 \to a_c$) 대비 **`0.6931×`** (크기·강성·$W$ 무관 상수)이다.
  - 트랙 정본: `docs/adhesion_agc_interlayer_20260923.md` §1 · §3 · §5

---

## 1. 공통 기하 및 경계 조건 (축척 없음 · 실제 입자 크기)

- **실제 입자 크기 유지 (축척 없음)**: JKR 떼는 힘 $F_{\text{pull}} = 1.5\pi R^* W$ 와 접촉 밀도($\propto 1/R^2$) 때문에 조립화(CGF)를 쓰면 면적당 인장응력(`MPa`) 절대값이 왜곡된다. 따라서 작은 상자에서 **실제 입자 크기(축척 1:1)** 로 구성한다.
- **경계 조건**: 면내 `x, y` 는 주기 경계(`p p f`), 수직 `z` 는 비주기 고정 상자. 면내 폭 $L_x, L_y$ 는 최대 입자 지름(또는 VGCF 길이)의 최소 `5–8배` 이상으로 잡아 자기 이미지 간섭을 피한다(확정 치수는 §7 요청자 답 뒤 고정).
- **하부 층 고정**: 아래 층 바닥에서 두께 $h_{\text{fix}} \ge 2\,d_{\max}$ 의 박층 입자(또는 하부 강체 판 + 접합 박층)를 위치 고정해 기준틀을 잡는다.
- **상부 층 잡는 방법 (수직 변위 제어)**: 상부 층 맨 위 두께 $h_{\text{grip}} \ge 2\,d_{\max}$ 의 입자 군을 하나의 강체 그립으로 묶어 일정 속도 $+v$ 로 수직 인장한다. 그립 박층과 두 층 계면 사이에는 완충 두께 $h_{\text{buf}} \ge 3\,d_{\max}$ 를 두어 그립 경계가 계면 응력장을 왜곡하지 않게 한다.
- **형상 표현**: 덴카블랙 = 응집체 구, Ag = 구, VGCF(포함 시) = 다구 강체 사슬(LIGGGHTS `3d5c00f` 및 LAMMPS `granular` 기본 구형 법칙 모두 원통 전용 접촉 법칙 없음).

---

## 2. 공통 실행 순서 (누름 → 평형 → 변위 제어 떼기)

1. **초기 충전 (독립 시드 $n \ge 3$)**: 두 층을 각각 목표 조성·입경 분포로 겹침 없이 삽입하고 중력·저속 정착으로 초기 침대를 만든다.
2. **적층압 / 압착압 $P$ 가압**:
   - **압력 축 분리 (트랙 §5-4)**: 제조 압착압(예: `100–400 MPa` 급)과 운전 적층압(예: 수 `MPa` 급)을 섞지 않고 별도 축으로 둔다. 어느 축부터 시작할지는 **1저자 결정 대기**(운전 적층압 쪽은 문헌 대조 표적 없음).
   - 상부 강체 판(서보 제어)으로 목표 수직 압력 $P$ 를 가해 목표 기공률 또는 압력 평형에 도달시킨다.
3. **평형 기준 (가압 끝 · 떼기 직전)**:
   - (a) 운동에너지 / 탄성 접촉에너지 비 $\le 10^{-4}$ (또는 판 속도 0 유지 구간에서 평균 입자 속력 $< 10^{-3}\,v_{\text{pull}}$),
   - (b) 상부–하부 수직 반력 상대차 $\le 1\%$,
   - (c) 층 사이 접촉 수 변동 $\le 0.5\%$ (연속 확인 창 기준).
4. **변위 제어 수직 떼기 및 준정적 확인**:
   - 그립 층을 $+z$ 방향으로 일정 속도 $v$ 로 인장해 두 층이 완전히 분리(층 사이 접촉 수 0, 법선력 0)될 때까지 진행.
   - **속도 절반 확인 (필수)**: 대표 압력 1개·시드 1개에서 $v$ 와 $v/2$ 를 비교해 $\sigma_{\max}$ 및 $G_{\text{eff}}$ 상대차가 허용폭(예: `≤ 2%`) 안인지 확인(Step B1 `B5` 에서 유한 감쇠 `e=0.5` 의 겉보기 인장력 오차가 $v$ 에 선형 비례함을 확인).

---

## 3. 두 갈래 설계 — (가) LAMMPS `jkr` 길 vs (나)/(다) LIGGGHTS `sjkr` + 배수 라벨 길

- **고정 입력 원칙 (`W` 보정 금지 — 공통)**:
  - `C–C` 두 시나리오: ① DFT 2체 `0.332 J/m²` (registry `0.298–0.350`, 3체 `0.257` 민감도), ② 실험 `0.37 ± 0.01 J/m²` (Wang 2015 · 방법이 섞인 비 라벨). 두 시나리오에서 결론이 갈리면 **「모델 안에서 판별 불가 (점착 입력에 좌우)」** 로 기록.
  - `Ag–C` 기본: 흑연 3층 DFT `0.493 J/m²` (3체 `≈ 0.378` 민감도); 그래핀 `0.449 J/m²` 민감도 열에는 반드시 **「끝점 검사 미통과 · k 미검증」** 라벨을 붙인다.
  - **SE 쌍 제외**: 두 층에 SE(LPSCl)가 포함되면 기존 SE 쌍 보류 합의(H)가 걸린다(본 설계는 탄소 두 층 기준).
- **Q7 선택 기준 (1저자 11-30 밤 결정)**: 두 구 결과(B · B2)를 본 뒤, LAMMPS `jkr` 이 이 PC 에서 돌면 **(가)**, 안 돌면 요청자가 FEM 에서 먼저 맞출 양($\sigma_{\max}$ 또는 $G$)을 듣고 **(나)** 또는 **(다)** 를 Claude · 1저자가 정한다.

### 3-1. 갈래 (가): LAMMPS `pair_style granular` `jkr` 길 (`stable_30Sep2026_update1` 핀 `098ffdefa525` · Step B2 실측 검증 완료)

- **물리 특성 (B2 20건 실측 확정)**: 단일 입력 $\gamma = W/2$ 로 전 크기(`30 nm`–`1 µm`)·강성(`2`–`20 GPa`)에서 **떼는 힘($1.5\pi R^* W$, `1.0000×`)** 과 $\delta < 0$ 인장 목·접촉 형성 이력을 정확히 재현하며 다분산·다상 `CED` 역산이 불필요하다. 단 소스(`gran_sub_mod_normal.cpp:45, 367, 388`)상 접촉 이탈이 힘 제어 지점 $|\delta(a_F)| = 0.7734\,(R^* W^2/E^{*2})^{1/3}$ ($F_{\text{detach}} = -1.5\pi R^* W$) 에서 일어나므로, 접촉당 떼는 일은 힘 제어 JKR($a_0 \to a_F$) 대비 **`1.0000×`**, 덧붙임 §2 고정 변위 JKR($a_0 \to a_c$) 대비 **`0.6931×`** (크기·강성·$W$ 무관 상수)이다 → 산출물에 **`LAMMPS jkr · 힘 제어 이탈점 절단 (F_pull 1.000× · 고정 변위 JKR 일 대비 0.6931× · 힘 제어 JKR 일 대비 1.000×)`** 라벨을 병기한다.
- **선행 조건**: 로컬(WSL) 빌드 및 **Step B2** 20건 검증 완료(계산 서버는 1저자 빌드 스크립트 실행 시 동일 핀 `098ffdefa525` 로 재현).
- **덱 꼴 (B2 실측 검증 완료)**:
  - 단위·입자·경계: `units si` · `atom_style sphere` · `atom_modify map yes` · `boundary p p f` · `comm_modify vel yes` (VGCF 다구 강체 포함 시 `atom_style hybrid sphere molecular`).
  - 접촉 법칙: `pair_style granular` + 쌍별 `pair_coeff i j jkr <E_in> <eta_n0> <nu> <gamma_ij> tangential mindlin NULL <x_t> <mu> damping viscoelastic [rolling sds ...]` (`gamma_ij = W_ij / 2`, 명시적 이종 쌍에서는 `E_in = 2(1-nu^2)E*_ij`; **`damping tsuji`·`coeff_restitution` 은 `allow_cohesion=0` 으로 사용 불가**하므로 `damping viscoelastic` + `v/2` 준정적 확인 사용).
  - 벽 · 판 · 그립:
    - 하부 고정: 하부 박층 입자 `fix setforce 0 0 0` + 초기 속도 0 (또는 하부 `fix wall/gran granular ... zplane`).
    - 가압 판: 상부 평면 벽 `fix wall/gran granular ... zplane` 을 하중 서보 제어(또는 상부 판 강체 군 `fix aveforce`)로 목표 압력 $P$ 까지 가압·평형.
    - 수직 떼기 그립: 평형 후 상부 박층 입자 군을 `fix move linear 0 0 v` (또는 `fix rigid/small` + 속도 부여) 로 변위 제어 인장.
    - VGCF(포함 시): `molecule` 템플릿 + `fix rigid/small molecule`.
  - 출력 수집:
    - 거시 반력: 상부 그립·하부 고정 입자 군의 `fz` 합(`compute reduce sum fz`) → $\sigma = F_n / (L_x L_y)$.
    - 접촉 통계: `compute pair/local` + `compute property/local` (또는 `compute gran/local` 계열) 로 쌍 종류별 접촉 수·접촉 반경·인장 목 상태($\delta < 0$ 포함) 추출 → §5 CSV 스키마와 동일 형식으로 저장.

### 3-2. 갈래 (나) / (다): LIGGGHTS `hertz + sjkr` + 배수 라벨 길 (핀 `3d5c00f` · B1 실측 완료)

- **배경 (Step B1 실측 확정)**: LIGGGHTS `hertz + sjkr` 은 $\delta > 0$ 한정 교차원 면적 점착이라 단일 `CED` 로 힘과 일을 동시에 JKR 에 맞출 수 없다(힘 맞춤 시 접촉당 일 **`2.2541×`** 과대, 일 맞춤 시 힘 **`0.6141×`** 축소 `[Claude 산술 · 확인 전]`; B1 `lmp_serial` 실측: `1 µm, E=20 GPa` 힘 맞춤 `2.2421×`, `0.1 µm, E=20 GPa` 일 맞춤 힘 `0.6097×`, 나노입자 `30 nm, E=2 GPa` 유한 겹침 시 `1.4919×`). 또한 `hooke/hysteresis + sjkr` 은 누른 깊이에 따라 힘 `4.4–11.3×`, 일 `8.0–50.9×` 폭증하므로 **반드시 탄성 `hertz` 법선만 사용**한다.
- **공통 덱 꼴 (LIGGGHTS-PUBLIC `3d5c00f`)**:
  - 단위·입자·경계: `units si` · `atom_style granular` · `boundary p p f`.
  - 접촉 법칙: `pair_style gran model hertz tangential history cohesion sjkr [rolling_model epsd2]` (`tangential_reduce off` 기본값 유지; `sjkr2` 2배 면적 혼용 금지).
  - 쌍·입경별 `cohesionEnergyDensity`: 다분산·다상 혼합 시 쌍·입경 조합마다 `Acont(r)` 정밀 수치 적분(`scripts/carbon_peel_twosphere_b1.py`)으로 역산하며, 무하중 겹침비 $\delta_{\text{eq}}/R^*$ 천장(예: `≤ 10%`)을 사전 검사.
  - 벽 · 판 · 그립:
    - 하부 고정: 하부 박층 입자 `fix move linear 0 0 0` (또는 하부 평면 `fix wall/gran` + 접합 박층).
    - 가압 판: 상부 평면 메시 `fix mesh/surface/stress` (`planar`, 서보 `servo` 모드) 또는 `fix wall/gran` 으로 목표 압력 $P$ 가압·평형.
    - 수직 떼기 그립: 평형 후 상부 박층 입자 군 `fix move linear 0 0 v` (그립-계면 완충 $h_{\text{buf}} \ge 3\,d_{\max}$).
    - VGCF(포함 시): `fix multisphere`.
  - 출력 수집:
    - 거시 반력: 상부 그립·하부 고정 입자 군의 `fz` 합(`compute reduce sum fz`) 및 필요 시 메시 반력 → $\sigma = F_n / (L_x L_y)$.
    - 접촉 통계: `compute pair/gran/local id pos force contactArea delta` 로 쌍 종류별 접촉 수·접촉 면적 합·배위수 추출 → §5 CSV 스키마와 동일 형식으로 저장.
- **하위 갈래 선택 (요청자 FEM 우선 비교량에 따라 분기)**:
  - **(나) 힘 맞춤 (`force_matched`) + `G_eff` 배수 라벨** — 요청자가 FEM 에서 **최대 인장응력 ($\sigma_{\max}$)** 을 먼저 맞출 때:
    - 각 쌍의 `CED` 를 $F_{\text{pull}} = 1.5\pi R^* W$ 에 맞춘다.
    - 출력 $G_{\text{eff}}$ 및 표·그림에 **`sjkr 힘 맞춤 · 단일 접촉 일 JKR 대비 ×2.2541 (Claude 산술 · 확인 전 · 유한 겹침 실측 1.49–2.24× · 접촉망 근사 라벨)`** 을 반드시 병기한다.
  - **(다) 일 맞춤 (`work_matched`) + `σ_max` 배수 라벨** — 요청자가 FEM 에서 **유효 박리 에너지 ($G$)** 를 먼저 맞출 때:
    - 각 쌍의 `CED` 를 무하중 평형→이탈점 JKR 떼는 일 $W_{\text{sep,JKR}}$ 에 맞춘다.
    - 출력 $\sigma_{\max}$ 및 표·그림에 **`sjkr 일 맞춤 · 단일 접촉 힘 JKR 대비 ×0.6141 (Claude 산술 · 확인 전 · 유한 겹침 실측 0.56–0.61× · 접촉망 근사 라벨)`** 을 반드시 병기한다.
  - **배수 라벨의 물리적 한계**: 접촉망의 거시 $G_{\text{eff}}$ 는 개별 접촉 일의 단순 합이 아니라 네트워크 탄성 에너지 저장·재배열·마찰·감쇠를 포함하므로, 위 배수(`2.2541` / `0.6141`)는 단일 접촉 기준의 **근사 라벨**로만 읽는다.

### 3-3. 두 갈래 요약 비교

| 항목 | 갈래 (가) LAMMPS `jkr` | 갈래 (나) LIGGGHTS `sjkr` 힘 맞춤 | 갈래 (다) LIGGGHTS `sjkr` 일 맞춤 |
|---|---|---|---|
| 접촉 법칙 | `pair_style granular` `jkr` (`δ < 0` 목 포함) | `hertz + sjkr` (`δ > 0` 한정) | `hertz + sjkr` (`δ > 0` 한정) |
| 단일 접촉 힘 / 일 | **힘 = `1.000×` JKR · 일 = `1.000×` 힘제어 JKR (`0.693×` 고정변위 JKR)** [B2 실측] | 힘 = JKR · 일 ≈ `2.25×` JKR | 일 = JKR · 힘 ≈ `0.61×` JKR |
| 필수 라벨 | `"바인더 없음"` + **`LAMMPS jkr 힘 제어 이탈점 절단 (고정변위 일 0.693×)`** | 위 + **`G_eff` 에 `×2.25` 근사 라벨** | 위 + **`σ_max` 에 `×0.61` 근사 라벨** |
| 벽 · 판 · 그립 | `fix wall/gran granular` · `fix move`/`rigid` | `fix mesh/surface/stress` · `fix move` | `fix mesh/surface/stress` · `fix move` |
| VGCF 다구 강체 | `molecule` + `fix rigid/small molecule` | `fix multisphere` | `fix multisphere` |
| 착수 선행 조건 | **로컬 WSL 빌드 + Step B2 PASS 완료** | 로컬 `3d5c00f` 즉시 가능 (B1 완료) | 로컬 `3d5c00f` 즉시 가능 (B1 완료) |
| 적용 시점 (Q7) | 이 PC 에서 LAMMPS `jkr` 구동 시 **우선 선택** | (가) 불가 & FEM 우선량 = **$\sigma_{\max}$** | (가) 불가 & FEM 우선량 = **$G$** |

---

## 4. 강성 $E$ 민감도 · 바인더 표지 · 해석 한정

- **강성 $E$ 두 값 민감도**: 실제 급(`E_high`, 탄소/VGCF 기준)과 낮춘 값(`E_low`) 두 수준을 비교한다. 단 Step B1 `B2` 에서 `30 nm, E = 2 GPa` 일 때 무하중 겹침만으로 $\delta_{\text{eq}}/R^* \approx 60\%$ 에 도달했으므로, $E_{\text{low}}$ 는 $\delta_{\text{eq}}/R^*$ 천장을 넘지 않는 범위에서 결과 전 고정한다.
- **바인더 표지**: LIGGGHTS-PUBLIC `3d5c00f` 에 입자 파단 결합(`bond/gran`)이 없으므로(Step A), 결합 모델을 새로 넣지 않는 한 두 갈래 모두 모든 산출물·표·그림에 **`"바인더 없음"`** 표지를 의무 부착한다.
- **용어·해석 경계**:
  - $W_{\text{ad}}$ (DFT 입력) 와 $G_{\text{eff}}$ (DEM 인장 곡선 넓이) 를 같은 이름으로 부르지 않는다.
  - $G_{\text{eff}}$ 는 탄성 + 점착(+ 감쇠·마찰) 만의 값이며 소성·바인더 소산이 빠져 있고, 강성 연화나 `sjkr` 일 과대 때문에 실험 박리 인성의 하한을 보장하지 않는다.
  - 끊김 위치(`interlayer` vs `intralayer`) 는 $W$ 비만으로 단정하지 않고 쌍별 곡률 $R^*$ · 배위수 효과를 함께 보고한다.

---

## 5. 출력 사양 (DFT 편지 §2 꼴 · 두 갈래 공통 CSV 스키마)

1. **응력–분리변위 곡선 CSV (`peel_curve_<case>_seed<k>.csv`)**:
   - `step, time_s, disp_m, Fn_N, sigma_Pa, n_contacts_interlayer, n_contacts_intralayer, contact_area_ratio_interlayer, coord_num_interlayer, coord_num_intralayer`
   - 정의: $\sigma = F_n / A_{\text{nom}}$ ($A_{\text{nom}} = L_x L_y$, **인장 `+`**).
2. **케이스 요약 CSV (`peel_summary.csv`)**:
   - `case_id, seed, branch_id, engine, normal_model, mapping_mode, mismatch_label, binder_label, pressure_axis, P_Pa, W_scenario, W_Jm2, W_label, E_Pa, velocity_mps, sigma_first_break_Pa, sigma_max_Pa, disp_at_sigma_max_m, disp_full_detach_m, G_eff_Jm2, G_eff_over_W, break_location, n_contacts_interlayer_at_P, contact_area_ratio_at_P, coord_num_at_P, vel_half_rel_diff_pct`
   - 다중 시드($n \ge 3$) 집계표는 각 지표의 **중앙값 및 범위(min–max)** 를 함께 출력.

---

## 6. 비용 어림 식 (요청자 치수 수신 뒤 대입)

- **입자 수**:
  $$N \approx \frac{(1 - \phi)\,L_x L_y (H_1 + H_2)}{\sum_k f_{V,k}\frac{4}{3}\pi R_k^3}$$
- **레일리 시간간격**:
  $$\Delta t = \alpha_{\text{dt}}\,\min_k \frac{\pi R_k \sqrt{\rho_k / G_k}}{0.1631\nu_k + 0.8766}, \quad G_k = \frac{E_k}{2(1+\nu_k)}, \quad \alpha_{\text{dt}} \in [0.1, 0.2]$$
  - 참고 수치 (`R_min = 0.03 µm`, `E = 20 GPa`, `ν = 0.30`, `ρ = 2,000 kg/m³`): $\Delta t_{\text{Rayleigh}} \approx 5.2 \times 10^{-11}\ \text{s}$, $\alpha_{\text{dt}} = 0.1$ 시 $\Delta t \approx 5.2 \times 10^{-12}\ \text{s}$.
- **떼기 스텝 수 및 총 벽시계 시간**:
  $$N_{\text{step,peel}} = \left\lceil\frac{d_{\text{detach}}}{v\,\Delta t}\right\rceil, \qquad T_{\text{wall}} \approx \frac{N\cdot\left(N_{\text{step,press}} + N_{\text{step,eq}} + N_{\text{step,peel}}\right)}{\mathcal{P}(N_{\text{core}})}$$
  (여기서 $\mathcal{P}(N_{\text{core}})$ 는 대상 기계·엔진의 입자·스텝/초 처리율; 대표 조건의 $v/2$ 확인 런은 $N_{\text{step,peel}}$ 이 `2배`).

---

## 7. 빈칸 목록 (요청자 답 + 1저자 · Claude 결정 대기)

| # | 빈칸 항목 | 누구의 답이 필요한가 | 현재 상태 |
|---|---|---|---|
| **Q-R1** | 어느 두 층인가 (예: 카본블랙–카본블랙 / Ag–C – VGCF 호스트 / 기타; SE 포함 여부) | 요청자 | `[미확인]` |
| **Q-R2** | 각 층 두께 ($H_1, H_2$), 목표 기공률 ($\phi$), 조성(중량/부피비) | 요청자 | `[미확인]` |
| **Q-R3** | 입자 크기 분포($R_k$) 및 형상(덴카블랙 응집체 지름, VGCF 지름·길이, Ag 지름) | 요청자 | `[미확인]` |
| **Q-R4** | 층별 탄성률($E_k$)·포아송비($\nu_k$)·밀도($\rho_k$)·마찰/구름/반발계수 선호 기준 | 요청자 | `[미확인]` |
| **Q-R5** | FEM 과 직접 대조할 정의 ($\sigma$ 기준 면적, $G_{\text{eff}}$ 적분 끝점, 변위 원점, 제조압 vs 운전압, **우선 비교량 $\sigma_{\max}$ vs $G$**) 및 실험 대조 유무 | 요청자 | `[미확인]` |
| **Q-R6** | 바인더 포함 여부 (`"바인더 없음"` 표지 수용 vs 새 결합 법칙 필요) | 요청자 · 1저자 | `[미확인]` |
| **Q-A1** | 압력 축 순서 (제조 압착압 `100–400 MPa` 먼저 vs 운전 적층압 수 `MPa` 먼저, 트랙 §5-4) | 1저자 | 대기 |
| **Q-A2** | 갈래 (가) LAMMPS `granular jkr` (B2 PASS · `0.6931×` 힘제어 절단 라벨) vs 갈래 (나)/(다) LIGGGHTS `sjkr` 최종 확정 | 1저자 · Claude | 대기 (로컬 WSL LAMMPS 빌드 + B2 PASS 완료) |
| **Q-A3** | 실행 기계 및 자원 배정 (로컬 PC 직렬/병렬 vs 계산 서버 CPU; DFT 이완 공용 서버 GPU 미사용 · CPU 코어 `1–2`개 여유 원칙) | 1저자 | 대기 |
