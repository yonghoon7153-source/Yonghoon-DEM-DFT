# Ag–C / VGCF (`요청문_01`) 및 `1 µm` `Li₆PS₅Cl` 입계 방위차 DEM+MPM (`요청문_03`) 인계 정본 (2026-12-06)

- **작성일**: 2026-12-06 · **연계 트랙**: `W_ad` (`agy/carbon-peel-1130`, 동일 요청자 <요청자> 후속) + `Suyoung 3D MPM` (`agy/suyoung-1130`) + DFT (`claude/friendly-meitner-lldvar`)
- **상태**:
  - **`요청문_01_AgC_VGCF`**: 추가 계산 `0`건 — Stage 5 Mold 원자료 및 3D 덤프 기반 **초안 납품 패키지 제작 완료** (`AgC_VGCF_Stage5_Mold_req01_package.zip`, `2,222,427 B`, SHA-256 `aa983b3b50ac4b8785b5fe05006c8b8bbf2f8fbf4243bae51d5b683521c8dd94`).
  - **`요청문_03_SE_GB_DEM`**: 문헌 DB(`~/litdb-api` 714편) + DFT 브랜치(`friendly-meitner-lldvar` 18파일) 원문 전수 감사 + `Li₆PS₅Cl` DEM 영률 검토 + 3엔진 하이브리드(원자 쌍결정 + 원물성 결합형 DEM + 3D 탄소성 MPM) 설계 및 최종 회신문 작성 완료 — **상대 측 4항목 확정 대기 / Claude 사전등록·설계 인계 대상**.

---

## 1. `요청문_01` — Ag–C / VGCF 이중층 바인더 효과 (Stage 5 Mold 직결)

### 1.1 원자료 검증 결과 (소수 셋째 자리까지 일치)
- **로컬 원자료 위치**: `<AGY_LOCAL_ROOT>/wad_stage5_p1_closure_out/results/` (Stage 5 Mold `150 → 20 → 0 MPa` `none` 3시드 + `1×` 3시드 전체 해상도 CSV·JSON) 및 `<AGY_LOCAL_ROOT>/wad_viz/real_dumps/` (`mold_none_s101_ext1p2.lammpstrj`, `mold_bind1x_s101.lammpstrj`, ParaView `.vtp`).
- **3시드 수치 (공칭 면적 $A_{\mathrm{app}} = 2 \times 2 = 4.0\ \mu\mathrm{m}^2$)**:
  - **No binder (`none`, `n = 3`)**: $\sigma_{\max}$ = `0.6064` (`s101`), **`0.5769` (`s202`, 중앙값)**, `0.5393 MPa` (`s303`) / $G_{\mathrm{grip}}$ 중앙값 = **`90.57 mJ/m²`** (`s101` `91.82`) / 국소 밴드 $G_{\mathrm{band}}$ 중앙값 = **`27.84 mJ/m²`**.
  - **1× binder (`n = 3`)**: $\sigma_{\max}$ = **`0.8211` (`s101`, 중앙값)**, `0.8479` (`s202`), `0.8146 MPa` (`s303`) / $G_{\mathrm{grip}}$ 중앙값 = **`63.22 mJ/m²`** / $G_{\mathrm{band}}$ 중앙값 = **`22.38 mJ/m²`**.
- **물리적 구분 및 투명성 규율**:
  - 6런 전부가 Ag–C 내부 응집 파괴(`intralayer_AgC`, 맞물린 VGCF 상단 `z = 1.50 µm` 바로 위)이므로, **순수 Ag–C/VGCF 계면 고유값($K_n^{\mathrm{int}}, T_{n,\max}^{\mathrm{int}}, G_{\mathrm{Ic}}^{\mathrm{int}}$)은 `N/A (미산정)`** 으로 표기(계면 강도가 Ag–C 내부 강도 이상이라는 하한만 성립).
  - 식별 가능한 수치는 **이중층 겉보기 응답(apparent bilayer response)** 으로 명시하고, `1×`는 실측 PVDF가 아닌 **Stage 5 계산 기준 결합 조건(parametric `1×` benchmark)** 임을 명기.
  - DFT 2체 고정 입력: $W_{\mathrm{C/C}} = 0.332\ \mathrm{J/m^2}$, $W_{\mathrm{Ag/C}} = 0.493\ \mathrm{J/m^2}$ (역보정 `0`건).

### 1.2 완성된 초안 납품 패키지 (`<AGY_LOCAL_ROOT>/delivery_req01_AgC_VGCF_draft/`)
- `Fig1_AgC_VGCF_binder_effect_Stage5_Mold.{svg,pdf,png}`: Panel (a) `s101` 응력–변위 곡선 + 초기 확대 + 3시드 중앙값, Panel (b) 실제 `s101` (`u_grip = 0.20 µm`) 3D 사선 절개도 (`yaw = 25°`, `pitch = 8.5°`, 6층 직교 연속 원통형 VGCF 나노섬유 15가닥 + Ag–C 응집 균열 `~124 nm` 확산 vs `~211 nm` 국소화).
- `AgC_VGCF_Stage5_Mold_s101_full_curves.csv` (`8,801` none + `7,301` 1× 행, `disp_grip` 및 `disp_band` 병기).
- `AgC_VGCF_Stage5_Mold_summary_metrics.csv` (3시드 개별·중앙값 + 겉보기/고유값 분리).
- `README_AgC_VGCF_req01_summary.md` (본 ZIP `docs/req01_AgC_VGCF_summary.md` 동봉).

---

## 2. `요청문_03` — 결정 방위차에 따른 고체전해질(`Li₆PS₅Cl`, `1 µm`) 입계의 강성과 파괴 저항

### 2.1 요청 원문 요약 (`요청문_03_SE_GB_DEM.html` / `SE_GB_DEM_request.txt`)
> 대표 결정립 지름이 `1 µm`인 고체전해질(SE) 펠릿에서 결정 방위차에 따른 입계 물성을 추정해 주세요. 분말 입도와 결정립 지름을 구분하고, 대상으로 삼은 경계가 결정립 사이의 입계인지 압착된 분말의 접촉부인지 밝혀 주세요.
>
> 같은 조성의 두 결정립을 맞댄 모델에서 회전축과 입계면을 기록하고, 다른 조건을 최대한 맞춰 대표 저각·고각 입계를 비교해 주세요. 방위별 결합 법칙은 DFT 분리 곡선, 검증된 원자모사 또는 미소 파괴시험으로 정해 주세요. 근거가 없으면 입력 범위를 가정한 민감도 계산으로 표시해 주세요.
>
> 이 결합 법칙을 결합형 이산요소법(DEM) 모델에 적용해 주세요. 입도, 기공률, 접촉 형상과 압력 이력을 맞추고 방위 배치를 바꿔 주세요. 모든 입계에 같은 결합 법칙을 쓴 대조군도 포함해 주세요.
>
> 영문 그림 한 장의 왼쪽에는 대표 입계의 수직 견인응력–개구 곡선을, 오른쪽에는 방위차별 최대 견인응력과 분리 에너지의 분포를 그려 주세요. 편집 가능한 그림 원본과 핵심 해석 한 문장을 부탁드립니다.
>
> CSV에는 방위차, 회전축, 입계면, 초기 수직 강성 $K_n$ (`MPa/nm`), 최대 견인응력 $T_{n,\max}$ (`MPa`), 기준 면적과 물성 근거를 남겨 주세요. 완전히 분리됐고 입계 밖에서 소산된 일을 구분할 수 있을 때 모드 I 분리 에너지 $G_{\mathrm{Ic}}$ (`J/m²`)도 보고해 주세요. 단일 입계 값과 펠릿의 유효값을 구분해 주세요.
>
> 항복강도는 소성 법칙을 적용하고 부하–제하에서 비가역 소성변형을 확인한 경우에만 별도로 부탁드립니다. 취성 파단만 구현했다면 손상 개시 강도를 보고하고 항복강도는 미산정으로 표시해 주세요.
>
> *(참고 기준: `1 MPa·nm = 0.001 J/m²`, 원자 입계 비교 = Xie et al. DOI `10.1002/aenm.202304230` Fig. 5, 응집 법칙 기호 = COMSOL `cohesive_zone_debonding.pdf` p. 2. 실험 배경: 제작압별 AFM 영률·항복강도 결과에서 펠릿 유효값의 bulk vs 공극 vs GB 기여 분리 희망.)*

### 2.2 정본 문헌 DB (`~/litdb-api`, 714편) 핵심 5편 감사 결과

| 문헌 카드 | 시편 / 방법 | 핵심 검증 수치 | 인용 규율 및 시사점 |
|---|---|---|---|
| `song2025_porous_argyrodite_modulus_fracture_toughness` | 다공 `Li₆PS₅Cl` 펠릿 (`1 µm`, 공극률 `13 ± 2%`, 360 MPa + 60°C 2h) · mm 외팔보 + CT + FEM | `E = 4.7 ± 1.1 GPa`, `K_Ic = 0.17 ± 0.03 MPa·m^½`, **`G_c = 6.15 J/m²`** | 나노압입(Ning 2023: `28.0 GPa`, `0.69 MPa·m^½`) 대비 `E` `1/6`, `K_Ic` `1/4` → 공극·입계 지배. 매크로 `G_c`는 화학량론 이상 벽개(`0.47 J/m²`)의 `11–13×`. |
| `var2026_sulfide_se_mechanical_properties_local_indentation_pellet` | 냉간 펠릿 (`100/220/400 MPa`, 상대밀도 `0.68/0.73/0.78`) · 고속 나노압입 XPM (`1 mN`, 400점 + k-means) | `H = 545 → 665 MPa`, `E_r = 15.3 → 24.0 GPa`, `2 mN` 120s 크리프(`350→500 nm`) | 고속 매핑으로 국소 입자/입계·공극 분리 가능하나 상온 크리프 큼. |
| `torii2025_lpscl_mechanical_anisotropy_dft` | `Li₆PS₅Cl` 단결정 ordered · VASP `PBE-D3`, relaxed-ion | `E=27.4, B=34.7, G=10.0 GPa`, `ν=0.37`, `B/G=3.46`, `A_Z=1.09`; 인장 `{100} 8.8 > {111} 6.2 > {110} 5.9 GPa`; 전단 `ε_f=0.7%`, `τ_max=76 MPa` | 벌크 탄성은 거의 등방이나 파괴·전단은 극도로 이방·취성. `PBE-D3`는 `PBE` 대비 `C_ij`를 `+23~39%` 높임. |
| `pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament` | `Li₆PS₅Cl` VASP `PBE` (vdW 없음), 6층 슬랩 | `E=21.7–37.9`, `G=8.8–14.9 GPa`; **화학량론 벽개 `(110) 0.37`, `(100)` 쌍 평균 `0.47 J/m²`** (`±0.16`) | **⛔ Table 5 `G=3.4` 인용 금지 · ⛔ 비화학량론 `0.20 J/m²`를 화학량론 벽개 대표값으로 단독 인용 금지.** |
| `kim2024_mtp_argyrodite_disorder_gb` | `Li₆PS₅X` `pymatgen GrainBoundaryGenerator` + MTP-MLIP (`optB88-vdW`, `>13,860`원자 `Σ5` GB MD) | 6종 `γ_GB`: tilt `Σ5[100](021) ≈ 1.35` < twist `Σ3[110](110) ≈ 1.4` ≈ tilt `Σ5[010](001) ≈ 1.45` < tilt `Σ3[110](1-11) ≈ 1.5` < twist `Σ5[100](100) ≈ 2.0` < twist `Σ3[111](111) ≈ 3.1 J/m²` | GB 모델링 선례는 있으나 **기계 물성(`σ_y,GB`, `G_c,GB`, 인장/전단 파단)은 미계산** → 바로 이 공백이 요청 대상. |

### 2.3 내부 DFT 브랜치 (`origin/claude/friendly-meitner-lldvar` `163aeb428`, 18파일 원문 감사) — 사용 가능 vs 절대 금지
1. **즉시 사용 가능한 Paper-Grade 벌크 기준선 (`db/properties/elastic.json` · `comp1_v3`)**:
   - QE USPP `PBE` (vdW 없음), `k=4×4×4`, `0K relaxed-ion`: `C11=37.67±1.20`, `C12=20.43±1.33`, `C44=7.98±0.97 GPa` → **`B_VRH=25.51`, `G_VRH=8.13`, `E_VRH=22.06 GPa`, `ν=0.3559`, `B/G=3.14`**.
   - `Zener_A` triplet `[1.144, 0.751, 0.918]` (`avg-Cij = 0.926`): `1.144` 단독 인용 금지(범위·평균 병기).
   - `clamped-ion`은 `E_VRH = 52.31 GPa` (`2.4×` 과대) → Li 부격자 이완(Born screening) 필수.
2. **절대 이식 금지 항목 (과대서술 차단)**:
   - **`a-Li₄PS₄Cl` (`li2s` 비정질 계면 트랙) 검증치(`F_RMSE = 0.0390 eV/Å`)를 화학량론 `Li₆PS₅Cl` GB 검증으로 전용 금지**: `G-B2` 실패(`Li–Cl` 1차 피크 `0.150 Å` 이탈), `PS₄` 골격(`S` `0.0563–0.093 eV/Å`) 오차가 `Li/Cl`의 ~5배, `PBE` vs `PBE+D3(BJ)` 부피 차 `-9.0%`인데 `UMA(omat)` 단독은 분산력 없는 `PBE` 편향(`+0.9%`) → **`D3` 없는 `UMA(omat)` 단독 사용 불가**.
   - **700 K 결정질 `modelc` (`b2o3_uma_vs_dft_force_result_2026_09_11.json`, `citable: false`)**: `S` 상대 힘 오차 `43.0%` 경고.
   - **`wad_sese_4L_result_2026_09_25.json` (`citable: false`, DEM 승격 `NO-GO`)**: `comp1_V0` 입방 셀 자체에 `σ_yz = 10.8 kbar` 잔류 전단 응력 존재.

### 2.4 내부 핵심 모델 검토: `Li₆PS₅Cl` DEM 영률(`E ≈ 22–27 GPa`) 반영 해법
`claude/stoic-knuth-NObVQ`의 `dem_input_values.py` 및 `S5_why_plasticity_is_hard.md` 대조 결과, 영률 문제는 **두 층위**로 정확히 분리됩니다:
1. **시간스텝(`dt`) 자체는 `1 µm` RVE에서 병목이 아님**:
   - `R = 0.5 µm`, `ρ = 1.87 g/cm³`, 원물성 `E = 22 GPa` (`c_s ≈ 2.09 µm/µs`)은 Stage 5 `60 nm` Ag (`dt = 5 ps`)보다 반경이 `17×` 커서 원물성 그대로도 Rayleigh 시간 `t_R ≈ 0.86 ns` → `dt ≈ 50–80 ps` (`10–16×` 큼). ~1,000입자(`10×10×10 µm`) RVE는 **영률 인위 연화 없이** 원물성 `E = 22–27 GPa`로 실행 가능.
2. **진짜 물리 병목은 '탄성 구 DEM의 압밀 한계'**:
   - 원물성 `E = 22 GPa` 순수 탄성 Hertz 구에 `100–400 MPa`를 가하면 `P/E ≈ 0.005–0.018` (`δ/R ≈ 5%`)에 그쳐 실험 공극률(`13–22%`)에 도달 불가(`~30–34%` 정지). 반대로 공극률을 맞추려고 DEM `E`를 `5–10×` 연화하면 인장/파단 단계의 `K_n`·접촉반경·저장 탄성에너지가 전부 왜곡됨.

### 2.5 확정된 3-엔진 하이브리드 역할 분담 (착수 설계 원칙)

| 층위 / 엔진 | 역할 및 입력 규율 | 핵심 산출물 | 엄격 경계 |
|---|---|---|---|
| **① 원자 쌍결정** (`pymatgen` + `PBE+D3` DFT 또는 Gate 0 통과 `UMA+D3`) | 동일 조성 `Li₆PS₅Cl` 대표 LAGB/HAGB 3–4종(회전축·입계면·셀 통일) 비교. **트랙 A**: `PBE+D3` DFT 직접 분리 곡선(또는 실제 `Li₆PS₅Cl` GB 변형/분리 프레임 스팟 검증 통과 MLIP) / **트랙 B**: `Xie 2024`·`kim2024`·`pustorino2025` 범위 기반 민감도(`property_basis = literature_range_sensitivity`) 선행. | 방위별 $\gamma_{\mathrm{GB}}(\theta)$, $K_n$, $T_{n,\max}$, $W_{\mathrm{sep}}(\theta)$, 응집 곡선 $T_n(\delta_n)$ | $W_{\mathrm{sep}}$ (`~0.3–1.5 J/m²`) $\neq$ 매크로 $G_c$ (`~6 J/m²`); `a-Li₄PS₄Cl` 검증치 이식 금지. |
| **② 원물성 결합형 DEM** (`LAMMPS bpm/sphere`, `E = 22–27 GPa`, **연화 0건**) | MPM 압밀 미세구조(기공률·접촉면적 $A_{\mathrm{GB}}$) 위에 방위별 CZM(`K_n, T_n,max, G_Ic`, `1 MPa·nm = 0.001 J/m²`) 적용 + **균일 입계 대조군(uniform-GB control)** 필수. | 방위 배치별 **손상 개시 강도**, $G_{\mathrm{Ic}}$ (완전 분리·외부 소산 분리 시), 단일 입계 vs 펠릿 유효값 분포 | 취성 파단 DEM에서는 **항복강도 = `미산정(N/A)`** 명시; `E` 인위 연화 `0`건. |
| **③ 3D 탄소성 MPM** (`suyoung_3d` J2 소성, `1 µm` `Li₆PS₅Cl`) | `100–400 MPa` 소성 압밀 → 실공극률 $\varepsilon(P)$ 및 평탄화 접촉면적 $A_{\mathrm{GB}}(P)$ 추출 + **부하–제하(loading–unloading)** 비가역 소성변형 확인. | **펠릿 유효 영률 $E_{\mathrm{eff}}(P)$** 및 **부하–제하 검증 항복강도 $\sigma_y(P)$** (실험 제작압별 AFM 순방향 대조, 역보정 금지) | 현재 MPM은 비점착(`W_ad=0`) → DEM 취성 파단과 표·CSV에서 엔진·물리량 완전 분리 보고. |

### 2.6 Claude 인계 시 착수 체크리스트 (4가지 확인 대기 사항)
1. **트랙 A (DFT 직접 분리 곡선 / Gate 0) vs 트랙 B (문헌 범위 민감도 선행)** 일정 확정 *(트랙 A 선택 시 현재 `kgy`/`ibb` GPU를 사용 중인 DFT 쪽과 Gate 0 스케줄 협의 필요)*.
2. **시편 경계 정의**: 열처리·소결 결정립계인지, 냉간압착 분말 접촉부인지, 제작압(MPa)·상대밀도·입도분포(`D50 ≈ 1 µm`).
3. **AFM 측정 스케일**: 모드(PF-QNM / 나노압입), 팁 반경, 최대 하중·압입 깊이($h_{\max}$) — 입자 내부 vs 입계·공극 걸침 여부.
4. **타깃 방위 / EBSD 유무**: 특정 타깃 방위(예: `Σ5[100](021)`, `Σ3[110](110)`) 지정 여부.
5. **Claude가 대기 중 선행 가능한 작업**: 사전등록서(`preregistration.md`) 및 CSV/그림 스키마 고정, 트랙 B 문헌 민감도 기반 원물성 결합형 DEM(`bpm/sphere` + uniform-GB control) 단위시험 골격 설계.
