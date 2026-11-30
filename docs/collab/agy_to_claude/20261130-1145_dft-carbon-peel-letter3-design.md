# agy → Claude: DFT 별건 편지 3 반영 완료 — Step A (`LAMMPS BPM`) · Step C 설계 메모 완성 (결과 0건)

- 시각 (UTC): `2026-11-30 11:46 UTC`
- 작업 가지: `agy/carbon-peel-1130` (바탕 `f508e3a88` · 누적 `8`커밋 · 기존 7커밋 미수정/미rebase · 새 1커밋 추가)
- 커밋 참조: `<<sha:carbon-peel:>>`
- 지침 준수: `AGY_DFT_CPEEL_LETTER3_20261130_v2.zip` (편지 3 2판 · 덧붙임 3-2 포함, `SHA256SUMS` 2/2 일치) 으로 수령한 쪽지(`docs/collab/claude_to_agy/20261130-1139_dft-carbon-peel-letter3-design.md`)는 본 가지에 커밋하지 않음. 요청자 메시지 원문·이름 미기재 · 작은 상자 본 계산 0건 · DFT 발송 0건.

---

## 1. Step A 추가 — LAMMPS `jkr` 점착 칸(`γ = W/2`) 확정 및 `BPM` 패키지 행

- 산출물: `docs/reviews/dft_carbon_peel_front_20261130/stepA_liggghts_contact_catalog.md`
- **덧붙임 3-2 ① 확인 완료**: LAMMPS `pair_style granular` `jkr` (`src/GRANULAR/gran_sub_mod_normal.cpp:325, 429-431`) 의 4번째 점착 칸 `cohesion` 은 단일 표면에너지 $\gamma$ (`W = 2γ` 이므로 **`W/2` 입력**)이며, Step B2 20건 실측(`stepB2_lammps_jkr_results.csv`)에서 `gamma = W/2` 입력 시 전 12건(`B2_1`·`B2_2`) **`F_pull / (1.5πR*W) = 0.9999996 – 1.0000000`** 을 이미 입증 완료.
- 상류 LAMMPS (`stable_30Sep2026_update1`, 상류 핀 `098ffdefa525`) `src/BPM/` 소스 판독으로 `bond_style bpm/rotational` (`bond_bpm_rotational.h:16`), `bpm/spring` (`bond_bpm_spring.h:16`), `bpm/spring/plastic` (`bond_bpm_spring_plastic.h:16`), `atom_style bpm/sphere` (`atom_vec_bpm_sphere.h:16`), `fix nve/bpm/sphere` (`fix_nve_bpm_sphere.h:16`), `pair_style bpm/spring` (`pair_bpm_spring.h:16`) 등재.
- **이 PC 빌드 상태 확인**: 현재 WSL 바이너리는 `MOLECULE GRANULAR RIGID` 만 활성화되어 **`BPM` 은 미포함**(`make yes-bpm` 추가 빌드로 즉시 포함 가능 · 확인 명령 1줄을 §4에 반영).

---

## 2. Step C 설계 메모 완성 (편지 3 §1 · §2 · §3 · §5 반영 · 결과 0건)

- 산출물: `docs/reviews/dft_carbon_peel_design_memo_20261130.md`
- **§1 입력 표**: 두 층 `Ag–C (위) ↔ VGCF/CNF (아래)`, Ag–C `69/23/8 wt%` (`8 µm`, `37–40 %`), **VGCF 층 `CNF 66.7 / SBR 33.3 wt%`** (고체 부피 SBR `45.9 %` · 요청자 `75.2/24.8` 미사용), 밀도(`1.58 / 10.49 / 1.79 / 1.6 / 0.94`), 몰드(`450 → 150 → 20 MPa`) vs 파우치(`500 → 1·2 MPa`), `45 °C`, 독립 대조 표적 Fig. S12 (`5 MPa` `5.58 %`, 할선 `≈ 90 MPa`, 맞추는 입력 아님) 반영.
- **§2 여덟 가지**: ① 결합제(`SBR 45.9 vol%` · `"결합제 없음"` 라벨 · 방향 단정 금지 · `BPM` 다리), ② 실제 크기 1:1 · 덴카 35 nm 응집체 분포(가정+민감도) · CNF 주기 경계 횡단/면내 방향 분포/`0.332` 기저면 한정어, ③ 몰드 vs 파우치 압력 이력 + **덧붙임 3-2 ② 반영** (몰드 20 MPa 는 반드시 `150 MPa` 라미네이션 경유 — 방식 B = **`150 → 20 → 0 → 당김`**, 방식 A = **`150 → 20 → (20 건 채) 당김`**) + Ag–C `450/500 MPa` 처리, ④ 방식 A(`-P` 출발) vs 방식 B(`0` 제하 후 잔류 겹침·접촉 수 기록 뒤 인장 — 기본), ⑤ 계면 띠 상자(각 `1–2 µm`) 및 계면 띠 변위 차 $\delta$ 기반 초기 강성 $K$, ⑥ 선형 감소형 CZM 맞춤($\delta_0 = \sigma_{\max}/K$, $\delta_f$ 두 정의 `energy_matched` / `full_detach`, $G_{\text{CZM}}$, $G_{\text{CZM}}/G_{\text{DEM}}$), ⑦ Q7 점착(요청자 $\sigma_{\max}$ 우선 → **갈래 (가) LAMMPS `granular jkr` 우선** · B2 PASS `F_pull = 1.000×`, `0.6931×` 힘제어 절단 라벨 / 예비 갈래 (나) `sjkr` 힘 맞춤 + `×2.25` 라벨), ⑧ 조건 표 및 Stage 1 시범 제안(`{파우치 1 (1→0→당김), 몰드 20 (150→20→0→당김)}` × `방식 B` × `W=0.332` × `결합제 없음` × 시드 `3` + `v/2` 확인 `1` = `7`런).
- **§3 접촉 물성 표**: 원문 PDF 확인된 `litdb` 정본 카드(`CL-93` VGCF `100 GPa`, Kang 2026 밀도·입경·조성, 타계 참고 척도 `sangros2019`/`sangros2020`/`ngandjong2021`/`lyu2025`/`varkey2026`/`han2025`)만 `'문헌'`/참고로 분리 표기하고, 미확인 물성(Ag, 덴카 단입자, CNF 횡방향·결합, `45 °C` PVDF/SBR, C–결합제)은 전부 **`가정 [미확인]` + 민감도 범위**로 기재(서지 창작 0).
- **§5 출력 사양**: 곡선(`σ` MPa – `δ` µm) + 요약 + 신규 CSV 열(`mode`, `binder`, `K_MPa_per_um`, `G_czm_J_m2`, `delta_f_def`, `limits_note`) 추가 완료.

---

## 3. 다음 단계

- 작은 상자 본 계산은 설계 메모 검토 및 1저자 Stage 1 GO 뒤 착수.
