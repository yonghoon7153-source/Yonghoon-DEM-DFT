# Step C — Ag–C ↔ VGCF (CNF) 계면 수직 박리 DEM 작은 상자 설계 메모 (편지 3 반영 · 결과 0건 · 1저자 GO 대기)

- **지위**: 설계 메모 (개발 · **결과 0건 · 작은 상자 본 계산 미실행 · 1저자 GO 뒤 시범 착수**). 요청자 답 · 원고 대조(편지 3)와 Step A · B1 · B2 실측을 반영한 결과 전 설계 문서이다. 요청자 메시지 원문 및 이름은 리포 공개 규율에 따라 싣지 않는다.
- **선행 근거**:
  - Step A 법칙 목록(LAMMPS `granular jkr` · `BPM` 포함): `docs/reviews/dft_carbon_peel_front_20261130/stepA_liggghts_contact_catalog.md`
  - Step B0/B1 LIGGGHTS `hertz + sjkr` 26건: `docs/reviews/dft_carbon_peel_front_20261130/stepB0_twosphere_prereg_predictions.md` · `stepB1_twosphere_results.md` · `stepB1_twosphere_results.csv` · `stepB1_ced_jkr_table.csv`
  - Step B2 LAMMPS `granular jkr` 20건 (`PASS` 8/8): `docs/reviews/dft_carbon_peel_front_20261130/stepB2_lammps_jkr_prereg_predictions.md` · `stepB2_lammps_jkr_results.md` · `stepB2_lammps_jkr_results.csv`
  - 트랙 정본: `docs/adhesion_agc_interlayer_20260923.md` §1 · §3 · §5
  - 원고 기준: Kang et al., *Adv. Energy Mater.* e71816 (2026) (본문 18 + SI 42쪽 · 정본 카드 `litdb/papers/kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode.md`)

---

## 1. 정해진 입력 (원고 대조 · Claude 검산 반영)

| 항목 | 초기 입력 | 근거 | 표지 |
|---|---|---|---|
| **두 층** | 위 **Ag–C** ↔ 아래 **VGCF (CNF)** (그 사이에 Li 가 쌓여 벌어지는 조건 · SE 없음) | 편지 3 / 원고 | — |
| **Ag–C 조성** | 카본블랙(덴카) **69** · Ag **23** · PVDF **8 wt%** (`Ag : 카본블랙 = 1 : 3`) | Kang 2026 표 S4 · p.13 | 원고 값 |
| **Ag–C 두께 · 기공률 · 기공** | 두께 `8 µm` (원고 `7.8 µm`) · 기공률 **`37–40 %`** (겉보기 밀도 `1.25 g/cm³` → `37.1 %` · Claude 검산) · 기공 `≈ 50 nm` | 표 S4 · phase-field 입력 | 기공 크기 = 가정 |
| **VGCF 층 조성** | **CNF 66.7 · SBR 33.3 wt%** (고체 부피의 SBR **`45.9 %`** · Claude 검산) — **요청자 75.2 / 24.8 wt% 는 쓰지 않는다** | Kang 2026 표 S2 · S4 (`2 : 1`) · 정본 카드 244줄 | 원고 값 |
| **VGCF 층 두께 · 기공률 · 기공** | 두께 `35 µm` (압축 시험 시편 · 셀은 `18.5 / 19.6 µm`) · 기공률 **`70 %`** · 기공 `≈ 200 nm` | 표 S2 · p.6 | 기공 크기 = 가정 |
| **입자 크기** | 카본블랙 1차 `D50 = 35 nm` · Ag `D50 = 60 nm` · CNF 지름 = 원고 미기재(SEM 판독 `≈ 0.2–0.5 µm`, `150 nm` 는 다른 제품 규격 → 민감도) · CNF 길이 `> 5 µm` | p.13 · Note S2 · Fig. S8 | CNF 지름 · CB 응집체 분포 = 가정 + 민감도 |
| **밀도 (`g cm⁻³`)** | 카본블랙 **`1.58`** · Ag **`10.49`** · PVDF **`1.79`** · CNF **`1.6`** · SBR **`0.94`** | Kang 2026 표 S2 · S4 | 원고 값 |
| **압력 이력 — 몰드** | Ag–C `450 MPa` → CNF `150 MPa` 라미네이션(계면 형성) → **`20 MPa`** 구동 | p.14 | — |
| **압력 이력 — 파우치** | Ag–C `500 MPa` WIP → CNF 얹고 밀봉(CNF 압착 단계 없음) → **`1 · 2 MPa`** 구동(계면 = 구동압에서만 형성) | p.14 · SI p.38 | — |
| **온도** | **`45 °C`** (결합제 물성 기준) | p.14 | — |
| **독립 대조 표적** | Kang 2026 Fig. S12: `5 MPa` 에서 VGCF 층 변형 **`5.58 %`** · 할선 계수 **`≈ 90 MPa`** (Claude 검산 · 옆 구속 `[미확인]`) | 그림 판독 | **맞추는 입력 아님** (독립 대조만) |
| **박리 · pull-off · 압력별 전도도** | 원고에 없음 → 독립 대조 표적 없음 | — | — |

---

## 2. 설계 핵심 여덟 가지 (편지 3 §2 반영)

1. **결합제 (`SBR` 45.9 vol% · `PVDF` ≈ 9 vol%)**:
   - VGCF 층 고체 부피의 약 `46 %` 가 `45 °C` 고무상 SBR 이고, Ag–C 층 고체 부피의 약 `9 %` 가 PVDF 이므로 실제 계면 강도와 $G$ 를 결합제 다리가 지배할 수 있다.
   - `W` 만 쓴 DEM 결과에는 모든 표·그림·CSV 에 **`"결합제 없음"` (`binder = none`)** 라벨을 의무 부착하며, 결합제 유무가 강도·인성을 올리는지 내리는지 방향을 단정하지 않는다.
   - 결합제 포함 시나리오(`binder = bonds`)는 Step A 에 등재한 **LAMMPS `BPM` 패키지**(`bond_style bpm/rotational` · `bpm/spring` · `bpm/spring/plastic`, 영구 파단 결합)를 빌드 활성화·소시험 검증한 뒤 추가한다.
2. **크기 · 형상 · 표면 한정 (축척 없음 · 실제 입자 크기 1:1)**:
   - $\sigma_{\max} \propto W/R$ 차수 어림상 조립화(CGF)는 인장응력(`MPa`) 절대값을 왜곡하므로 **실제 입자 크기(축척 1:1)** 를 유지한다.
   - **카본블랙(덴카)**: 1차 입자(`D50 = 35 nm`) 묶음 응집체(다구 강체 `fix rigid/small` 또는 `BPM` 결합 구)로 구성하고, 응집체 크기 분포는 **가정 + 민감도**로 명시한다.
   - **CNF (VGCF)**: 길이(`> 5 µm`)가 작은 상자 폭보다 길므로 **주기 경계(`p p f`)를 가로지르는 긴 섬유**(구 사슬)로 배치하고 면내 방향 분포(등방 2D 평면 랜덤 vs 약한 배향)를 기록한다. CNF 는 컵 적층형(cup-stacked) 구조라 바깥 면에 흑연 가장자리 면(edge plane)이 노출되므로, DFT `C–C` 기준값 `0.332 J/m²` 가 **흑연 기저면(basal plane) 값**이라는 한정어를 반드시 붙인다.
3. **압력 이력 두 갈래 (몰드 vs 파우치 — 150 MPa 라미네이션 필수 경로)**:
   - **몰드 갈래**: 계면이 반드시 **`150 MPa` 라미네이션**을 거쳐 형성된 뒤 **`20 MPa`** 구동압으로 내려온 상태다(`20 MPa` 에서 바로 만든 계면이면 파우치와 같은 꼴이 되므로 금지):
     - 몰드 **방식 B (`mode = B`, 기본)**: **`150 MPa` (라미네이션 형성) → `20 MPa` (구동압 평형) → `0 MPa` (제하 · 잔류 겹침·접촉 수 기록) → 당김**.
     - 몰드 **방식 A (`mode = A`)**: **`150 MPa` (라미네이션 형성) → `20 MPa` (구동압 평형) → (`20 MPa` 를 건 채) 당김**.
   - **파우치 갈래**: CNF 압착 없이 **`1 · 2 MPa`** 구동압에서만 계면이 형성된 상태(방식 B = `1/2 MPa → 0 MPa → 당김`, 방식 A = `1/2 MPa → (1/2 MPa 건 채) 당김`).
   - **Ag–C 사전 압착(`450` / `500 MPa`) 처리**: 기본 시범에서는 Ag–C 층을 목표 기공률 **`37–40 %`** 침대로 직접 생성하고 `450` / `500 MPa` 사전 압착 이력은 메타·한계 줄에 기록한다(필요 시 후속 민감도에서 Ag–C 단독 `450/500 MPa` 사전 가압 팔을 별도 비교).
4. **당김 방식 A vs B (기본 = 방식 B)**:
   - **방식 A (`mode = A`)**: 구동압 $P$ 를 건 평형 상태에서 바로 변위 제어 수직 인장(응력 $\sigma$ 가 $-P$ 에서 출발해 `0` 을 지나 인장 `+` 로 전개).
   - **방식 B (`mode = B`, 기본)**: 목표 형성압/구동압 $P$ 로 눌러 평형에 이른 뒤 수직 하중을 `0` 까지 풀고(제하), **그때 남은 겹침 · 층 사이 접촉 수 · 실접촉 면적 비를 기록한 뒤** `0` 에서 출발해 변위 제어 수직 인장(FEM 계면 응집 요소 CZM 은 $\sigma = 0, \delta = 0$ 에서 출발하므로 FEM 대조 기본값).
5. **상자 크기 · 계면 띠 기반 초기 강성 $K$**:
   - **계면 띠 상자 권고**: 전체 전극 두께(`8 + 35 µm`) 대신 **계면 위아래 각 `1–2 µm`** 두께의 계면 띠(면내 `L_x, L_y` 는 주기 경계 `p p f`, 먼 쪽 경계 = 하부 고정 박층 및 상부 강체 그립 판)로 구성해 입자 수·시간 비용을 통제한다.
   - **분리변위 $\delta$ 및 초기 강성 $K$ 정의**: 층 몸체의 탄성 순응(bulk compliance)은 FEM 몫이므로, 계면 위아래 각각 입자 지름 몇 개 두께의 **계면 띠(interface band)** 평균 변위 차를 $\delta = \bar{z}_{\text{top-band}} - \bar{z}_{\text{bot-band}} - \delta_{\text{ref}}$ 로 정의한다. 초기 선형 구간(맞춘 구간 `[δ_fit_lo, δ_fit_hi]` 를 요약표에 명시)의 기울기 $K = \mathrm{d}\sigma/\mathrm{d}\delta$ (`MPa/µm`) 를 추출한다.
6. **선형 감소형(bilinear / linear-softening) CZM 맞춤**:
   - DEM 곡선에서 추출한 $\sigma_{\max}$, $K$, $G_{\text{DEM}} = \int_{\sigma > 0} \sigma\,\mathrm{d}\delta$ 로부터 선형 감소형 CZM 매개변수를 함께 산출한다:
     - 탄성 끝 변위: $\delta_0 = \sigma_{\max} / K$
     - 완전 파단 변위 $\delta_f$ **두 정의** 병기(`delta_f_def`):
       1. `energy_matched`: $\delta_{f,G} = 2\,G_{\text{DEM}} / \sigma_{\max}$ → $G_{\text{CZM}} = \frac{1}{2}\sigma_{\max}\delta_{f,G} = G_{\text{DEM}}$ (`G_CZM / G_DEM = 1.0`)
       2. `full_detach`: $\delta_{f,\text{full}} = \delta_{\text{full}}$ (DEM 층 사이 접촉 수 `0` 도달 변위) → $G_{\text{CZM}} = \frac{1}{2}\sigma_{\max}\delta_{\text{full}}$, 비 $G_{\text{CZM}} / G_{\text{DEM}}$ 함께 보고.
7. **점착 규칙 (Q7 + 요청자 $\sigma_{\max}$ 우선 + Step B1/B2 실측 반영)**:
   - **고정 입력 원칙 (`W` 보정 금지)**: `C–C` 기준 `0.332 J/m²` (DFT 2체 기저면 · registry `0.298–0.350`, 3체 `0.257` 민감도) · 실험 `0.37 ± 0.01 J/m²` (Wang 2015 · 방법이 섞인 비 라벨) · `Ag–C` 기준 `0.493 J/m²` (흑연 3층, 3체 `≈ 0.378` 민감도; 그래핀 `0.449` 민감도 시 **「끝점 검사 미통과 · k 미검증」**). 두 `C–C` 시나리오 결론이 갈리면 **「모델 안에서 판별 불가 (점착 입력에 좌우)」**. 결합제·실물 표면(비정질 카본블랙·산소기·CNF 가장자리 면)은 `W` 밖.
   - **엔진 두 갈래 (B2 실측 확정)**:
     - **갈래 (가) — LAMMPS `pair_style granular` `jkr` (우선 · 이 PC WSL 빌드 + B2 20건 PASS 완료)**: 단일 입력 $\gamma = W/2$ 로 전 크기(`30 nm`–`1 µm`)·강성(`2`–`20 GPa`)에서 최대 인장력 $1.5\pi R^* W$ (**`1.0000×`**) 와 $\delta < 0$ 인장 목·접촉 이력을 정확히 재현하며 다분산 `CED` 역산이 불필요하다. 단 소스상 힘 제어 이탈점($|\delta(a_F)| = 0.48075\,|\delta(a_c)|$, $F_{\text{detach}} = -1.5\pi R^* W$) 절단이므로 접촉당 떼는 일은 힘 제어 JKR 대비 **`1.0000×`**, 덧붙임 §2 고정 변위 JKR($a_0 \to a_c$) 대비 **`0.6931×`** (크기·강성·$W$ 무관 상수) → 산출물에 **`LAMMPS jkr · 힘 제어 이탈점 절단 (F_pull 1.000× · 고정 변위 JKR 일 대비 0.6931×)`** 라벨을 붙인다.
     - **갈래 (나) — LIGGGHTS `hertz + sjkr` 힘 맞춤 + `G` `×2.25` 라벨 (예비 · 요청자 $\sigma_{\max}$ 우선)**: LAMMPS 구동이 불가능한 환경일 때만 사용. 각 쌍·입경별 `Acont(r)` 정밀 적분으로 `CED` 를 $F_{\text{pull}} = 1.5\pi R^* W$ 에 맞추고(연질 나노입자 $\delta_{\text{eq}}/R^* \le 10\%$ 사전 검사 · `hooke/hysteresis` 금지), $G_{\text{DEM}}$ 에 **`접촉 하나 일 ×2.2541 (힘 맞춤 · Claude 산술 · 확인 전 · 유한 겹침 실측 1.49–2.24× · 접촉망 근사 라벨)`** 을 붙인다.
8. **조건 표 및 첫 단계 시범 제안 (실행은 1저자 GO 뒤)**:
   - 전체 조건 축: `구동압 (몰드 20 · 파우치 1 · 2 MPa)` × `방식 (A · B)` × `시나리오 (W = 0.332 · 0.37 · 결합제 없음 · 있음)` × `강성 E 두 값` × `독립 시드 (n ≥ 3)`.
   - **첫 단계 시범 제안 (넓히는 순서 = 1저자 결정)**:
     - **Stage 1 (최소 검증 묶음 · 7런)**: `{파우치 1 MPa (1 → 0 → 당김), 몰드 20 MPa (150 → 20 → 0 → 당김)}` × `방식 B` × `W = 0.332` (`Ag–C 0.493`, LAMMPS `jkr` 점착 칸 `γ = W/2` 입력 — B2 20건 실측 `F_pull = 1.5πR*W` 확인 완료) × `결합제 없음` × `독립 시드 3개` (`6`런) + 대표 조건 1건(`파우치 1 MPa, 시드 1`)의 **속도 절반 (`v/2`) 준정적 확인** (`1`런).
     - Stage 2(후속, 1저자 승인 뒤): `W = 0.37` 시나리오 비교 · 파우치 `2 MPa` · 방식 A 대조 · 강성 $E$ 민감도 · `BPM` 결합제 포함(`binder = bonds`) 팔 확장.
   - **독립 검증 체크 (보정 금지)**: VGCF 층 단독 `5 MPa` 압축 변형률·할선 계수를 Kang 2026 Fig. S12 (`5.58 %`, `≈ 90 MPa`, 옆 구속 `[미확인]`) 와 독립 대조해 보고만 한다(맞추는 입력으로 쓰지 않음).

---

## 3. 접촉 물성 표 (편지 3 §3 · `litdb` 원문 확인 카드만 `'문헌'`, 나머지 `'가정 [미확인]'`)

> **출처 규율**: `'문헌'` 표지는 리포 내 원문 PDF 확인 완료 정본 `litdb` 카드(`status ✅`) 및 원고(Kang 2026) · 고정 DFT 입력에 한하며, 그 외 미확인 물성은 서지를 추정하지 않고 **`가정 [미확인]`** 과 민감도 범위로 명시한다.

| 재료 · 쌍 | 매개변수 | 초기값 / 기준값 | 근거 (`문헌` · `측정` · `가정`) | 민감도 (`봄` · `안 봄` · 범위) |
|---|---|---|---|---|
| **카본블랙 (덴카 1차 · 응집체)** | 밀도 $\rho$ | `1.58 g/cm³` | **문헌** (Kang 2026 표 S4) | 안 봄 (고정) |
| 카본블랙 | 1차 `D50` / 응집체 크기 | 1차 `35 nm` / 응집체 `150–300 nm` | 1차 = **문헌** (Kang 2026 p.13) · 응집체 분포 = **가정 [미확인]** | **봄** (응집체 `D_agg = 100–350 nm`) |
| 카본블랙 | 탄성률 $E$, 포아송비 $\nu$ | 기준 `5 GPa` (연화 `2 GPa`), $\nu = 0.30$ | **가정 [미확인]** (참고 `litdb` 타계 CBD: `sangros2020_dem_electrical_conductive_paths_assb.md` CB `5 GPa`, `ngandjong2021_dem_calendering_digital_twin.md` CBD `2 GPa, ν=0.3`, `lyu2025_3d_dem_drying_calendering_lib.md` CBD `0.65 GPa, ν=0.2`) | **봄** (`E = 2` vs `20 GPa`, $\delta_{\text{eq}}/R^*$ 확인) |
| 카본블랙 | 마찰 $\mu$, 구름 $\mu_r$, 감쇠 $\eta_{n0}$ | $\mu = 0.3$, $\mu_r = 0.05$, 준정적 저감쇠 | **가정 [미확인]** (참고 `litdb` 타계 CBD: `lyu2025` $\mu=0.1, \mu_r=0.01$; `ngandjong2021` $\mu=0.001$) | **봄** ($\mu \in [0.1, 0.5]$, `v` vs `v/2`) |
| **CNF (VGCF)** | 밀도 $\rho$ | `1.6 g/cm³` | **문헌** (Kang 2026 표 S2) | 안 봄 (고정) |
| CNF | 지름 $d_{\text{CNF}}$, 길이 $L$ | $d = 0.20\text{–}0.35\ \mu\text{m}$, $L > 5\ \mu\text{m}$ | 길이 = **문헌** (Kang 2026 Note S2) · 지름 = **가정 [미확인]** (SEM 판독 `0.2–0.5 µm`, `150 nm` 는 타 제품 규격) | **봄** (`d = 150, 250, 400 nm`) |
| CNF | 축 탄성률 $E_{\parallel}$, $\nu$ | $E_{\parallel} = 100\ \text{GPa}$, $\nu = 0.30$ | **문헌** (원장 `CL-93`, `scripts/mpm3d_compaction.py:146-157`, 정본 카드 Endo 2001 `110–310 GPa` / Lawrence 2008) | **봄** (연화 `10–20 GPa` vs `100 GPa`) |
| CNF | 횡 탄성률 $E_{\perp}$, 마찰 $\mu$, 구름 $\mu_r$ | $E_{\perp} = 10\text{–}20\ \text{GPa}$, $\mu = 0.3$, $\mu_r = 0.05$ | **가정 [미확인]** | **봄** (`E_perp = 2–20 GPa`, $\mu \in [0.1, 0.5]$) |
| CNF (구 사슬 결합) | `bpm/rotational` 결합 강성·굽힘 강도 | 축 $E_{\parallel}$ 기반 빔 환산 / 파단 변형률 `1–5%` | **가정 [미확인]** (CNF 단일 굽힘 파단 `litdb` 카드 없음) | **봄** (`10×` 굽힘 강성 · 파단/비파단) |
| **Ag 입자** | 밀도 $\rho$, 크기 `D50` | `10.49 g/cm³`, `D50 = 60 nm` | **문헌** (Kang 2026 표 S4 · p.13) | 안 봄 (고정) |
| Ag 입자 | 탄성률 $E$, 포아송비 $\nu$, $\mu$, $\mu_r$ | $E = 20\ \text{GPa}$ (연화) / 실물급 `70–80 GPa`, $\nu = 0.37$, $\mu = 0.3$ | **가정 [미확인]** (리포 내 Ag 단입자 `litdb` 카드 미등재) | **봄** (`E = 2` vs `20` vs `75 GPa`) |
| **PVDF (`45 °C`)** | 밀도 $\rho$ | `1.79 g/cm³` | **문헌** (Kang 2026 표 S4) | 안 봄 (고정) |
| PVDF (`45 °C`) | 탄성률 $E$, $\nu$, 인장강도 | `E ~ 0.5–1.5 GPa`, $\nu = 0.35$, 인장 `~5–10 MPa` | **가정 [미확인]** (`45 °C` 카드 없음; 참고 상온 `litdb`: `han2025_icep_conductive_elastic_binder.md` Fig. 1a digitized PVDF 상온 인장 피크 `≈ 9 MPa` 조기파단) | **봄** (`binder = none` vs `bonds`, `0.3×–3×`) |
| **SBR (`45 °C` 고무)** | 밀도 $\rho$ | `0.94 g/cm³` | **문헌** (Kang 2026 표 S2) | 안 봄 (고정) |
| SBR (`45 °C` 고무) | 탄성률 $E$, $\nu$, 인장강도·신율 | `E ~ 1–20 MPa`, $\nu = 0.45\text{–}0.49$, 연성 파단 | **가정 [미확인]** (`45 °C` 고무상 SBR `litdb` 카드 없음) | **봄** (`E = 1–20 MPa`, 파단 변형률 범위) |
| **쌍: C–C** (CB–CB, CB–CNF, CNF–CNF) | 점착일 $W$ (`γ = W/2`) | 기준 **`0.332 J/m²`** (DFT 2체 기저면) · 시나리오 **`0.37 J/m²`** (Wang 2015) · 3체 `0.257` | **문헌/DFT 고정 입력** (`docs/adhesion_agc_interlayer_20260923.md`, 보정 금지) | **봄** (`0.332` vs `0.370`, 3체 `0.257`; CNF 가장자리 면은 `W` 밖 한정) |
| **쌍: C–Ag** (CB–Ag, CNF–Ag) | 점착일 $W$ (`γ = W/2`) | 기준 **`0.493 J/m²`** (흑연 3층 DFT) · 3체 `≈ 0.378` · 그래핀 `0.449` **「끝점 검사 미통과 · k 미검증」** | **문헌/DFT 고정 입력** (`docs/adhesion_agc_interlayer_20260923.md`, 보정 금지) | **봄** (`0.493` vs `0.378`, `0.449` 미검증 라벨) |
| **쌍: C–결합제 · 결합제–결합제** | 결합 강성 $S_n, S_t$ · 파단 강도 $\sigma_b, \tau_b$ | `binder = none` (1차 시범 미포함) / `binder = bonds` 시 `BPM` 다리 | **가정 [미확인]** (참고 상온 타계 `litdb` 척도: `sangros2019` PVDF+CB `S_n = 6×10¹² N/m³`, 파단 `2×10¹³ N/m²`; `varkey2026` SBR+CB `S_n = 2.5×10¹³`, `S_t = 1.875×10¹³ N/m³` — **`45 °C` 에 직접 전이 금지**) | **봄** (Stage 2 `BPM` 활성화 후 강도 `0.1×–10×` 민감도) |

---

## 4. 엔진별 덱 꼴 요약 (갈래 (가) 우선 · 갈래 (나) 예비)

| 항목 | **갈래 (가) LAMMPS `granular jkr` (우선 · B2 PASS)** | 갈래 (나) LIGGGHTS `hertz + sjkr` 힘 맞춤 (예비 · B1 완료) |
|---|---|---|
| 접촉 법칙 | **`units micro` (`µm, pg, µs` 필수 — `BPM` SI `EPSILON=1e-10` 함정 회피)** · `pair_style granular` · `jkr <E_in> <eta_n0> <nu> <W/2>` + `mindlin` + `damping viscoelastic` (`tsuji`/`cor` 불가) | `pair_style gran model hertz tangential history cohesion sjkr` (`tangential_reduce off`, `sjkr2`·`hooke/hysteresis` 금지) |
| 단일 접촉 힘 / 일 | 힘 **`1.000×` JKR** · $\delta < 0$ 목 · 일 **`1.000×` 힘제어 JKR (`0.6931×` 고정변위 JKR)** | 힘 `1.000×` (나노 연질 시 저하 주의) · 일 **`2.2541×` 고정변위 JKR** |
| 벽 · 판 · 그립 | `fix wall/gran granular` · `fix move linear` / `fix rigid/small` | `fix mesh/surface/stress` (`planar`) · `fix move linear` |
| CNF 사슬 · 결합제 다리 | **`BPM` (`bond_style bpm/rotational overlay/pair yes` + `atom_style bpm/sphere` + `fix nve/bpm/sphere`, Step B3 6/6 PASS)** 로 CNF 구 사슬 및 Stage 2 결합제 다리 표현 | `fix multisphere` (`bond/gran` 없음 → 결합제 다리 불가) |
| 필수 라벨 | `"결합제 없음"`(1차) + **`LAMMPS jkr 힘 제어 이탈점 절단 (고정변위 일 0.6931×)`** | `"결합제 없음"` + **`sjkr 힘 맞춤 · 단일 접촉 일 ×2.2541 근사 라벨`** |

- **평형 기준 (가압 끝 · 제하 끝 공통)**: (a) 운동에너지 / 탄성 접촉에너지 비 $\le 10^{-4}$ (평균 입자 속력 $< 10^{-3}\,v_{\text{pull}}$), (b) 상·하 반력 상대차 $\le 1\%$, (c) 층 사이 접촉 수 변동 $\le 0.5\%$.

---

## 5. 출력 사양 (편지 3 §5 반영 · CSV 스키마)

1. **전 구간 응력–분리변위 곡선 CSV (`peel_curve_<case>_seed<k>.csv`)**:
   - `step, time_s, disp_band_um, disp_grip_um, Fn_N, sigma_MPa, n_contacts_interlayer, n_contacts_intralayer, contact_area_ratio_interlayer, coord_num_interlayer, coord_num_intralayer`
   - 정의: $\sigma = F_n / A_{\text{app}}$ (`MPa`, 겉보기 계면 면적 $A_{\text{app}} = L_x L_y$, **인장 `+`**), $\delta = \text{disp\_band\_um}$ (`µm`, 계면 띠 위아래 평균 변위 차).
2. **케이스 요약 CSV (`peel_summary.csv`)**:
   - `case_id, seed, branch_id, engine, pressure_branch, P_form_MPa, P_oper_MPa, mode, binder, W_scenario, W_CC_Jm2, W_AgC_Jm2, W_label, E_CB_GPa, E_CNF_GPa, velocity_mps, sigma_first_MPa, sigma_max_MPa, delta_at_max_um, delta_full_um, K_MPa_per_um, K_fit_range_um, G_dem_J_m2, G_dem_over_W, delta_0_um, delta_f_def, delta_f_um, G_czm_J_m2, G_czm_over_G_dem, break_location, n_contacts_interlayer_start, contact_area_ratio_start, residual_overlap_at_zero_nm, vel_half_rel_diff_pct, limits_note`
   - **필수 신규 열 확인**: `mode` (`A|B`) · `binder` (`none|bonds`) · `K_MPa_per_um` · `G_czm_J_m2` · `delta_f_def` (`energy_matched|full_detach`) · `limits_note` (결합제 · 축척 · 강성 · 섬유 방향/가장자리 면 · `0.6931×` 또는 `2.25×` 라벨 · 실물 표면 한계 줄).
   - 다중 시드($n \ge 3$) 집계표는 중앙값 및 범위(`min–max`)를 병기한다.

---

## 6. 비용 어림 식 (계면 띠 상자 기준 · 시범 전 대입)

- **입자 수**: $N \approx \sum_{\text{layer} \in \{\text{Ag-C},\ \text{VGCF}\}} \frac{(1 - \phi_{\text{layer}})\,L_x L_y H_{\text{band,layer}}}{\sum_k f_{V,k}\frac{4}{3}\pi R_k^3}$
  - 참고 어림(계면 띠 `L_x = L_y = 2 µm`, 각 층 `H_band = 1.5 µm`, Ag–C `φ = 0.38` 응집체 `D_agg = 150 nm` + Ag `60 nm`, VGCF `φ = 0.70` 구 사슬 `d = 250 nm`): `N ≈ 10⁴–10⁵` 입자 수준 `[추정]`.
- **레일리 시간간격**: $\Delta t = \alpha_{\text{dt}}\,\min_k \frac{\pi R_k \sqrt{\rho_k / G_k}}{0.1631\nu_k + 0.8766}$ (`R_min = 30 nm`, `E = 20 GPa`, `ν = 0.30`, `ρ = 1,580–10,490 kg/m³` 시 $\Delta t_{\text{Rayleigh}} \approx 5\text{–}12 \times 10^{-11}\ \text{s}$ → $\Delta t \approx 5\text{–}10 \times 10^{-12}\ \text{s}$).
- **벽시계 시간**: $T_{\text{wall}} \approx N\,(N_{\text{press}} + N_{\text{unload}} + N_{\text{eq}} + N_{\text{peel}}) / \mathcal{P}(N_{\text{core}})$ (`v/2` 확인 런은 $N_{\text{peel}}$ 이 2배).

---

## 7. 착수 전 1저자 결정 항목 (Stage 1 GO 체크리스트)

| # | 항목 | 제안 | 상태 |
|---|---|---|---|
| **D-1** | 접촉 엔진 확정 | **갈래 (가) LAMMPS `granular jkr`** (WSL 빌드 + B2 PASS 완료; `0.6931×` 힘제어 절단 라벨 병기) | 1저자 · Claude 확정 대기 |
| **D-2** | Stage 1 범위 (`7`런) | `{파우치 1 MPa (1→0→당김), 몰드 20 MPa (150→20→0→당김)}` × `방식 B` × `W=0.332` (`Ag–C 0.493`, `γ=W/2`) × `결합제 없음` × 시드 `3` + `v/2` 확인 `1` | 1저자 GO 대기 |
| **D-3** | Ag–C `450/500 MPa` 사전 압착 처리 | 1차 시범은 목표 기공률(`37–40 %`) 직접 생성 + 이력 기록 (실제 `450/500 MPa` 사전 압착은 후속 민감도) | 1저자 확인 대기 |
| **D-4** | `BPM` 패키지 추가 빌드 시점 | Stage 1(`binder=none`) 완료 뒤 Stage 2(`binder=bonds`) 착수 전 `make yes-bpm` 활성화 + 2구 결합 파단 검증 | 1저자 GO 대기 |
| **D-5** | 실행 기계 및 자원 배정 | 로컬 PC(WSL MPI) vs 계산 서버 CPU (DFT 이완 공용 서버 GPU 미사용 · CPU 코어 `1–2`개 여유 원칙) | 1저자 확인 대기 |
