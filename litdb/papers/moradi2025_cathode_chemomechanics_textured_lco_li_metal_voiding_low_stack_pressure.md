<!-- digest 2026-12-18 · 듀엣 세션 (litdb-curator 절차 · 대피 가지 claude/evac-2026-12-16) · status N-177 · 정독 출력 batch_216
     크롭 51 장 = 본문 그림 6 + SI 그림 23 (S6 은 두 장: fig_S6 = c–e · fig_S6_ab = a–b) + SI 표 2 = 32 장 (그 가운데 16 장은 손 크롭 — 추출기가 그림 2 · 3 을 엉뚱하게 자르고 그림 4 · S17 을 놓치고 표 S1 자리에 그림 S3 을 넣고 표 S2 를 돌아간 쪽째로 잘라서 다시 자름 · figures.json manual_crop 에 쪽 · 상자 기록) + 근거 문단 크롭 19 장 (손 · 본문 16 · SI 캡션 3 · 19 장 전부 다시 열어 첫 줄 · 끝 줄이 온전한지 확인 · 이웃 줄 반쪽은 흰색으로 지움 · 두 단에 걸친 문단 셋은 두 조각을 이어 붙임). 번호 붙은 식은 원문에 없다 (식 크롭 0).
     원해상도로 본 것: 크롭 51 장 전부. 그림 값은 원해상도 판독이다.
     Source Data (원본 xlsx `41467_2025_64358_MOESM3_ESM.xlsx` · 84 시트 · 22 MB · 그 앞에 받은 텍스트 변환본 7.6 MB) 는 저장소에 싣지 않았다 — 카드 값 대조에만 썼다 (§원문 대조 기록).
     표지: [인쇄] = 원문에 적힌 값 · [판독] = 그림 눈금에서 읽은 값 (figure-read ≈) · [카드 산술] = 식을 밝힌 환산 · [추정] · [카드 해석] = 원문이 말하지 않은 해석 · [미확인] = 원문 전수에 없음 · [다른 카드] = 다른 litdb 카드에서 옮김.
     우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만). -->

# Cathode chemomechanics controls Li metal solid-state battery performance under low stack pressures — Moradi, Zahiri, Braun (*Nat. Commun.* **2025**, 16, 9266) · 결 무늬 (texture) 로 LCO 양극의 충전 응력 부호를 +/0/− 로 바꾸고, 1 MPa 같은 낮은 스택압에서는 그 부호가 Li 금속 음극 계면의 공극 (voiding) 을 좌우한다

> slug `moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure` · DOI `10.1038/s41467-025-64358-2` · type `exp · 결 무늬 LCO (전착) · 복합 LCO / NMC 양극 · 하중 센서 축 압력 (60 MPa 고정 틀) · Li 금속 전셀 CCD 지도 (0.2–5 MPa) · 셀 안 EIS (impedance) · Li 계면 접촉 상실 (contact loss · voiding) · 장기 순환 (1 MPa · 실온) · 계산 0` · PDF `litdb/inbox/B2. Cathode chemomechanics controls Li metal solid-state battery performance under low stack pressures.pdf` (본문 13 쪽) + SI `litdb/inbox/B2. Sup Cathode chemomechanics controls Li metal solid-state battery performance under low stack pressures.pdf` (24 쪽 · 절 S1–S10 · 그림 S1–S23 · 표 S1–S2) + Source Data (엑셀 → 텍스트 · 저장소 밖) · digested `2026-12-18` · status 🟡 (메인 세션 대조 전) · N-177

> elements: Li, Co, Ni, Mn, O, In, Y, Cl, P, S, Ti, C
> methods: exp — 축 하중 센서 (Omega LC411-USBH · 72 h 이완 · 석영 원판) · XRD · 극점도 (texture coefficient) · FIB-SEM 단면 · 정전류 순환 · 단계별 전류 CCD · 셀 안 정전류 EIS (등가 회로 맞춤) · 3 전극 셀 (리튬화 In 기준극) · 공초점 레이저 형상 측정

> **저자**: Saeed Moradi (1저자) · **Beniamin Zahiri\*** · **Paul V. Braun\*** (교신) · University of Illinois Urbana-Champaign (재료공학 · Materials Research Laboratory · 화공 · 화학 · Beckman Institute) · *Nat. Commun.* **2025**, 16, 9266 · 접수 2025-02-25 · 승인 2025-09-09 · CC BY-NC-ND 4.0 [인쇄 p.1 · p.13]
> **이웃 카드 (링크만)**: [`koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md) (참고 5 · 이 논문의 '음극 0.8–1.5 · NMC 0.1 · LCO 0.15 MPa/(mAh/cm²)' 출처 · 같은 하중 센서 틀) · [`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`](koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate.md) (참고 15) · [`liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination`](liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination.md) (참고 26 · 같은 날 B1 · 양극 쪽 계면 벌어짐) · [`liu2024_grain_level_chemomechanics_composite_cathode_degradation`](liu2024_grain_level_chemomechanics_composite_cathode_degradation.md) (참고 16) · [`kim2023_chemomech_failure_highstrain_anode`](kim2023_chemomech_failure_highstrain_anode.md) (참고 28 = Kang 2023 *ESM* 63 103049 · 음극 변형이 양극 파괴를 앞당김 · 우리 연구실) · [`spencerjolly2021_li_anode_voiding_temperature`](spencerjolly2021_li_anode_voiding_temperature.md) (참고 32) · [`kasemchainan2019_critical_stripping_current_dendrite_on_plating`](kasemchainan2019_critical_stripping_current_dendrite_on_plating.md) (참고 33) · [`tron2023_lpscl_ccd_ambient_pressure`](tron2023_lpscl_ccd_ambient_pressure.md) (참고 43) · [`lee2020_silver_carbon_composite_anode_all_solid_state_li_metal`](lee2020_silver_carbon_composite_anode_all_solid_state_li_metal.md) (참고 48) · [`janek2016_solid_future_battery_development`](janek2016_solid_future_battery_development.md) (참고 1) · [`puls2024_interlab_benchmark_assb_cell_reproducibility_21_groups`](puls2024_interlab_benchmark_assb_cell_reproducibility_21_groups.md) (참고 2) · [`masias2019_li_metal_elastic_plastic_creep_properties`](masias2019_li_metal_elastic_plastic_creep_properties.md) (Li 크리프 · 인용 밖) · [`tailored_cathode_microstructure_low_pressure_assb`](tailored_cathode_microstructure_low_pressure_assb.md) (낮은 압력 복합 양극 · DEM 포함 · 인용 밖) · [`benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode`](benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode.md) (스택압 × 화학-기계 응력 계산판 · 인용 밖) · 이 논문을 인용한 카드: [`li2026_electrochemomechanical_coupling_asslmb_review`](li2026_electrochemomechanical_coupling_asslmb_review.md) (참고 185 · ⚠ L76 값 오류 — §10-12) · [`kang2026_intertwined_electrochemo_mechanical_sulfide_assb_review`](kang2026_intertwined_electrochemo_mechanical_sulfide_assb_review.md) (참고 125)
> **이 카드에서 실제로 본 그림**: 위 머리 주석 그대로 (51 장 전부 원해상도). 그림에서만 읽은 값은 전부 **[판독]** 이다.

---

## 0. 결론 먼저 — 이 논문을 어디에 쓰나

LCO 는 충전 (탈리튬화) 때 c 축으로 ≈+2 % 늘고 ab 면으로 ≈−0.2 % 준다 [판독 그림 1a]. 저자들은 전착 LCO 의 결 방향을 바꿔 **같은 물질로 충전 축 압력의 부호를 바꾼다** — 003 성분이 많은 결 (003-LCO · P-LCO) 은 충전에 **양 (압축 · 셀이 부푼다)**, (110) 결 (110-LCO = N-LCO) 은 **음 (인장 · 셀이 줄어든다)**, 그 사이 Z-LCO 는 ≈0 [인쇄 p.2–3 · 그림 1 · 2g]. 60 MPa 고정 틀에서 잰 크기는 수십 kPa (003-LCO 첫 0.1 C 최대 ≈+111 kPa · 110-LCO ≈−25 ~ −32 kPa · P ≈+35–38 · N ≈−30 ~ −33 kPa [판독]) 로, 음극 Li 금속 몫 (0.8–1.5 MPa/(mAh/cm²) [인쇄 p.1 · 참고 5]) 보다 한 자릿수 작다.

그런데 **스택압을 1 MPa 근처로 낮추면 이 작은 양극 응력이 Li 금속 계면을 가른다** — 저자 셈으로 양극 몫은 0.5 · 2 MPa 스택압의 ≈6 % · 1.5 % [인쇄 p.6]. 같은 Li|LPSC|LIC|LCO 셀에서 P-LCO 는 1 MPa · >1 mA/cm² 에서 방전 중 공극 (전압 급변) 이 나고, N-LCO 는 같은 조건에서 공극 없이 용량만 줄어 CCD 가 '용량 >60 % 감소' 로만 정해진다 [인쇄 p.6 · 그림 3]. 0.2–5 MPa 지도 (그림 3d) 에서 두 양극의 차는 낮은 압력일수록 크고 5 MPa 에서 사라진다 [인쇄 p.6]. 이걸 저자는 가설 (그림 5d) 로 묶는다: 충전에 양 응력인 양극 (**P-CAT** · P-LCO · 복합 LCO) 은 Li 계면에 비순응 (noncompliant) · 음 응력인 양극 (**N-CAT** · N-LCO · 복합 NMC) 은 순응 — 방전 (Li 벗김) 때 '빈 곳 메우는 (void-filling)' 압력을 준다 [인쇄 p.6–7]. 그 결과로 음 응력 NMC622 복합 양극 Li 금속 셀을 **1 MPa · 실온 · 인터레이어 없이** ≈5 mAh/cm² · 1.25 mA/cm² 로 220 회 99 % (≈2 mAh/cm² 는 530 회 98 %) 돌렸다 [인쇄 p.7].

**DFT 는 없다 · DEM 도 없다** (§0-1). 우리에게 쓸모는 ① **'운전 스택압이 낮을수록 양극 부피 변화의 부호가 중요하다'** 는 실험 근거 — 우리 단계 6 (탈압 · 운전압) 시나리오에서 운전압 꼬리표 (0.2–5 MPa · 1 MPa) 와 함께 'AM 이 충전에 줄어드는가 늘어나는가' 를 같이 적어야 할 이유 ② **축 하중 측정의 이완 처리** (400 MPa 20 분 압착 → 60 MPa 걸고 72 h 이완 뒤 측정 · PEEK 대신 석영 원판 · 기준선만 빼고 평활 없음 [인쇄 p.10–11]) — 압력–시간 측정값을 우리 결과와 견줄 때의 실험 조건 체크리스트 ③ 우리 연구실 사이클 입력 (NMC 충전 수축) 과 **같은 부호 쪽 (N-CAT)** 이 낮은 압력에서 유리하다는 문헌 방향 — 단 값은 옮기지 않는다 (§7-2). **단 하나도 DEM 입력 수치가 아니다**: 응력은 셀 전체 축 하중 변화 (60 MPa 틀 · 6 mm 셀) 이고, 공극률 · 접촉 면적 · 두께 변화 수치가 없다.

### 0-1. ★ DFT / DEM 분류 (사용자 요청 *"dft, dem 잘 분류해서 써줭"*)

| 분류 | 이 논문에 있는 것 | 우리 쪽 자리 | 판정 |
|---|---|---|---|
| **DFT · AIMD · MLIP** | **없음** (계산 0) · LCO 격자 변형 (c ≈+2 % · ab ≈−0.2 % [판독 그림 1a]) 은 문헌 실험값을 그림으로 그린 것 (그림 1a · S8 · 참고 18 · 23) · 결정 그림은 VESTA 그림 도구 | — | `comparison_vs_ours.md` 에 행 없음 |
| **SE 물성 (실험)** | Li₃InCl₆ (LIC) · Li₃YCl₆ (LYC) 볼밀 합성 · Li₆PS₅Cl (LPSC · MSE) · 값 측정 없음 (σ · 탄성률 0) | SE 축 | 값 0 → 대조 없음 |
| **실험 (주)** | 축 압력 (60 MPa 틀) · 결 무늬 XRD · 단계별 전류 CCD (0.2–5 MPa) · 셀 안 EIS · 장기 순환 (1 MPa · 26 °C) · 공초점 Li 표면 · FIB-SEM Li/LPSC 단면 | 문헌 소환값 | ✅ 값은 소환값 |
| **DEM 과 닿는 것 (부)** | 제작압 (응력 셀 400 MPa 20 분 · Li 셀 500 MPa 몇 분 · Li 붙임 25 MPa 1 분) → 운전 스택압 0.2–5 MPa (주로 1 MPa) · 양극 응력 부호 · 낮은 압력의 Li 계면 공극 · 하중 센서 이완 처리 · 복합 양극 조성 (LCO : LIC 80 : 20 · NMC : LIC 70 : 30 · 순환용 80 : 18 : 2 · 70 : 27 : 3) | `comparison_vs_ours_DEM.md` §C 한 줄 | ⚠ **DEM 입력으로 쓰지 않는다** (§7-2) |
| **DEM · MPM · FEM 역학 계산** | 없다 · 모델 논문 인용은 Vishnugopi 2023 (참고 39 · 접촉 상실 동역학) 하나인데 '방전 중 공극의 전압 신호' 근거로만 묶어 인용 (p.6) | — | 정독 k · l = 말 없음 |

### 0-2. ★ 고른 의도 대조

고른 의도 = 사용자 12-18 둘째 묶음 2 번 (B2) 업로드 + 프로토콜의 DFT / DEM 나눠 쓰기 + *"본문 읽고 sup 같은거 누락됐다 싶으면 얘기해줘"* (S8 후보 표 행 없음 · 사용자가 직접 올린 편).

| 의도의 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| 양극 화학-기계 응력이 낮은 스택압 Li 금속 SSB 에 주는 몫 | **채움** | 그림 3 (CCD · 지도) · 4 (EIS) · 5 (순환 · 가설) · 6 (복합 양극) · 1 MPa 에서 P ↔ N 차 · 5 MPa 에서 사라짐 [인쇄 p.6] |
| 양극 응력의 부호 · 크기 측정 | **채움 (축 하중 · 60 MPa 틀)** | 그림 1 · 2g · 2h · S4 · S6 · S7 · S22 — 단위 kPa 또는 MPa/(mAh/cm²) · 정규화 일부 [미확인] (§3-4) |
| 공극 (voiding) 의 증거 | **일부 (정성 + 저항)** | 방전 전압 급변 · 고주파 저항의 비가역 상승 (그림 4) · 공초점 Li 표면 높이 (S15) · FIB-SEM 단면 (S16) — 공극 부피 · 접촉 면적 수치 0 |
| DFT 내용을 가려 적는다 | **없음** | 계산 0 |
| DEM 내용을 가려 적는다 | **일부** | 계산 0 · 제작압 / 운전압 · 응력 부호 · 하중 측정법만 (§7-2) — 전부 '입력 아님' |
| SI 누락 확인 | **채움 (누락 없음)** | 본문이 부르는 그림 S1–S23 · 표 S1–S2 · 절 S1–S10 이 SI 24 쪽에 다 있다. Source Data 는 원본 xlsx (84 시트) 를 받아 잘림 없이 끝까지 대조했다 (§원문 대조 기록) |

---

## 1. 한 줄 요약

같은 LCO 를 결 방향만 바꿔 충전 축 응력을 +/0/− (수십 kPa) 로 만든 모델 양극으로, **스택압 <5 MPa 에서는 양극이 충전에 부푸는지 (P-CAT) 줄어드는지 (N-CAT) 가 Li 금속 계면의 공극 · CCD 를 가른다** 는 것을 보이고, 음 응력 NMC 복합 양극으로 1 MPa · 실온 · 인터레이어 없이 5 mAh/cm² 셀을 220 회 99 % 돌렸다 — 기전 (void-filling) 은 가설이다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Moradi · Zahiri\* · Braun\* | *Nat. Commun.* 16, 9266 (2025) | 10.1038/s41467-025-64358-2 | 전착 LCO (Xerion Advanced Battery Corp. · P/Z/N 결) · 분말 LCO (Sigma) · LCO-HV · NMC622 (PC · LiNbO₃ 코팅) · NMC811 (PC · SC) · SC-NMC631 · LIC · LYC (볼밀) · LPSC (MSE) · LTO (MTI) · Li 금속 ≈40 µm / Cu 10 µm | 실험 · 계산 0 |

- 서지 대조: 본문 첫 쪽 · 머리글 (*Nature Communications* (2025) 16:9266) · SI 표지 모두 같은 제목 · 저자 3 명 · DOI [인쇄]. 어긋남 없음.
- Source Data: 본문 *"Source data are provided with this paper"* — 사용자가 먼저 엑셀을 텍스트로 옮긴 파일 (7.6 MB · ≈63 k 줄 · 시트마다 ≈1,000 줄에서 잘림) 을, 뒤에 원본 xlsx (MOESM3 · 84 시트 · 22,050,514 bytes · sha256 5d54fcdf…) 를 줬다 · 둘 다 저장소에 싣지 않았다. 아래 [Source Data] 표지는 원본 xlsx 에서 뽑은 값이다.

---

## 3. 핵심 수치 (★ 전부 쪽 · 그림 표지 병기)

### 3-1. 셀 · 전극 · 압력 (본문 방법 p.8–11)

| 항목 | 값 | 표지 |
|---|---|---|
| 응력 측정 셀 | LTO \| LYC \| LIC \| 양극 · LIC · LYC 10 mg 씩 6 mm 다이 손 압착 → 양극 (6 mm · 1.2 mAh/cm²) 손 압착 → LTO : LYC = 35 : 65 (질량) 상대극 · N/P = 2 · 스테인리스 10 µm 집전체 → **400 MPa 20 분** (*"crucial for minimizing mechanical relaxation during stress measurements"*) | [인쇄 p.8–10] |
| 응력 측정 조건 | 축 하중 센서 Omega LC411-USBH · 금속 틀 · **60 MPa** 로 조임 · 72 h 이완 뒤 측정 시작 · 석영 원판 5 mm 두 장 (PEEK 대신 · 계 이완을 줄이려고) · BINDER 항온기 26 °C (ΔT < 0.05 °C) · 방 ΔT < 0.2 °C · Fityk 기준선 빼기 · 평활 없음 | [인쇄 p.10–11 · `txt_p11_force_sensor_setup.png`] |
| Li 금속 셀 | 10 mm 다이 · LIC 30 mg + LPSC 60 mg 2 층 SE · 양극을 LIC 쪽 · 전체 **500 MPa** (몇 분) · Li ≈40 µm (Cu 10 µm 위) 를 LPSC 에 **25 MPa 1 분** 으로 붙임 · 스택압은 그림마다 (0.2–5 MPa · 주로 1 MPa) | [인쇄 p.10–11] |
| 복합 양극 조성 | 응력용 LCO : LIC = 80 : 20 · 코팅 없는 NMC : LIC = 70 : 30 (탄소 없음) · 순환용 LCO : LIC : CNF = 80 : 18 : 2 · LiNbO₃ 코팅 PC-NMC622 (또는 SC-NMC631) : LPSC : CNF = 70 : 27 : 3 · PTFE ≈0.1 wt% | [인쇄 p.8 · `txt_p8_composite_ratios.png`] |
| 전압 창 | LCO 2.5–4.2 V · NMC 2.5–4.3 V · SC-NMC622 2.5–4.5 V (본문) ↔ 그림 S17 은 SC-NMC631 · 4.3 V 로 시작해 4.5 V 로 바꿈 · NMC622 부피 변화 1.5–1.7 % (4.3 V) · 3–4 % (4.5 V) (참고 5) | [인쇄 p.11 · SI p.16] |
| 온도 | 실온 23–26 °C · 응력 · 전셀 그림 캡션은 26 °C | [인쇄] |
| 전류 환산 | 1 C = 1.2 mA/cm² (0.1 · 0.2 · 0.5 · 1 C = 0.12 · 0.24 · 0.6 · 1.2 mA/cm²) | [인쇄 그림 1 · 4 캡션] |
| CCD 멈춤 기준 | 단락 · 공극 징후가 없으면 용량 20–30 mAh/g 아래에서 멈춤 | [인쇄 p.11 · `txt_p11_ccd_stop_eis_range.png`] |
| EIS | 정전류 순환 중 *"1–500 MHz"* (인쇄 그대로 · ⚠ 오기로 보임 §10) · 10 mV · 10 점/디케이드 · 만충 · 방전 50 % 마다 | [인쇄 p.11] |

### 3-2. 결 방향별 응력 — 003-LCO ↔ 110-LCO (그림 1 · 60 MPa 틀 · 1.2 mAh/cm²)

| 항목 | 값 | 표지 |
|---|---|---|
| LCO 격자 변형 (4.2 V 충전) | c ≈+2 % · ab ≈−0.2 % | [판독 그림 1a] |
| 003-LCO 충전 최대 ΔP | ≈+111 (첫 0.1 C) · ≈+95 (둘째 0.1 C) · ≈+88 / +83 (0.2 C) · ≈+55 / +51 (0.5 C 두 회) · **≈+21 / +19 kPa (1 C 두 회)** | [판독 그림 1c · Source Data 1c 충전 최대 112 · 95 · 87 · 83 · 55 · 51 · 21 · 19 kPa (열 머리 'KPa' 인데 값은 MPa 자릿수) — 앞 판의 '+56 / +51 (0.5 C / 1 C)' 는 0.5 C 두 회를 잘못 나눈 것이라 고침] |
| 003-LCO 둘째 0.1 C | ≈+95 kPa 최대 · 용량 ≈88 mAh/g 에서 | [판독 그림 1d] |
| 110-LCO 충전 최소 ΔP | ≈−25 (첫) · ≈−32 (둘째 0.1 C) · ≈−30 / −29 kPa (0.2 C) | [판독 그림 1e] |
| 110-LCO 둘째 0.1 C | ≈−31 kPa · 용량 ≈122 mAh/g 에서 | [판독 그림 1f] |
| 크기 비 | 본문 *"three-fold larger stress magnitude in 003-LCO vs 110-LCO"* · 판독 95/31 ≈3.1 [카드 산술] | [인쇄 p.2 · `txt_p2_003_vs_110_threefold_80pct.png`] |
| 003-LCO 이용률 | 본문 ≈80 % (첫 충전 용량 기준) → *"underestimated by at least 20%"* · 판독 용량비 88/122 ≈72 % [카드 산술] | [인쇄 p.2 · 판독] |
| 이력 (hysteresis) | 0.1 C 둘째 순환에서 충전 · 방전 압력 경로가 다름 · Li 확산도 비대칭 (참고 Janek) 으로 설명 | [인쇄 p.2] |

### 3-3. 결 무늬 P / Z / N-LCO (그림 2a–g · S1–S5 · 표 S1)

| 항목 | 값 | 표지 |
|---|---|---|
| 세 전극 형태 | 단면 SEM 에서 미세 형태 비슷 (그림 2c–e) · N-LCO = 그림 1 의 110-LCO | [인쇄 그림 2 캡션] |
| 결 계수 TC (표 S1 · I/I_std 기준) | TC003 · TC101 · TC104 · TC110: 분말 1.28 · 1.32 · 0.63 · 0.77 / P 0.7 · 2.49 · 0.08 · 1.36 / Z 0.05 · 2.28 · 0.18 · 1.48 / N 0.01 · 0.7 · 0.01 · 3.28 | [인쇄 SI p.4 표 S1] |
| 세기 비 (표 S1) | I003/I101 · I003/I104 · I003/I110: LCO 표준 5.24 · 1.53 · 5.89 / 분말 5.06 · 3.13 · 9.72 / P 0.14 · 1.26 · 0.3 / Z 0.12 · 0.45 · 0.21 / N 0.03 · 0.73 · 0.01 | [인쇄 SI p.4] |
| 본문 요약 | (003) 몫은 P 가 N 의 **70 배** · (110) 몫은 N 이 P 의 **2 배 넘게** · Z 는 (110) 이 절반 · (003) 은 N 의 5 배 (본문 문장) — 표 S1 TC003 0.7/0.01 = 70 [카드 산술] ✓ | [인쇄 p.2 · `txt_p2_texture_coefficient_70x.png`] |
| 충전 응력 (0.1 C · 둘째) | 본문 *"the maximum negative stress in N-LCO is near 30 KPa which reduces to 5 KPa in Z-LCO"* · *"from −30 KPa for N-LCO to +40 KPa in P-LCO"* ('KPa' 원문 표기) ↔ 판독 P ≈+35–38 · Z ≈0 (±5) · N ≈−30 ~ −33 kPa · 충전 끝 Z 7.55 · P 8.12 · N 8.78 h · Source Data 2g (끝까지): P 최대 +35.9 · Z −5.8 ~ +3.1 · N 최소 −31.4 kPa | [인쇄 p.2 · `txt_p2_plco_zlco_nlco_kpa.png` · 판독 그림 2g (p.4) · Source Data 2g] |
| 그림 S4 (율별) | Z ±5 · P ≈+38–40 kPa | [판독 그림 S4] |
| 충전 상태 XRD (S5) | 원상 · 만충 두 상태의 XRD (결 무늬 전극 셋) | [인쇄 SI 그림 S5 캡션] |

### 3-4. 복합 양극 응력 (그림 2h · S6 · S7 · S22 · 60 MPa 틀)

| 항목 | 값 | 표지 |
|---|---|---|
| 본문 범위 | 양극 응력 절대값은 **0.15 MPa/(mAh/cm²) 안** (음극보다 한 자릿수 작음) · 복합 LCO 는 SOC 30 % 까지 003-LCO 와 비슷 | [인쇄 p.2 · `txt_p2_composite_0p15_range.png`] |
| 충전 끝 (그림 2h · MPa/(mAh/cm²)) | 복합 LCO ≈+0.150 (SOC ≈0.85) · LCO-HV ≈+0.139 (≈0.91) · 003-LCO ≈+0.086 (≈0.78) · P-LCO ≈+0.047 · Z ≈0 · N ≈−0.027 · PC-NMC622 ≈−0.075 · PC-NMC811 ≈−0.09 · SC-NMC811 ≈−0.133 | [판독 그림 2h] |
| kPa 원 그림 (S6 · S22) | 복합 LCO ≈+170 kPa (S6a) · LCO-HV ≈+68 (S6b) · PC-NMC811 ≈−80 (S6c) · SC-NMC811 ≈−74 (S6d) · PC-NMC622 ≈−59 (S6e) · S22: N-LCO ≈−35 · NMC622 ≈−63 kPa | [판독 그림 S6 · S22 · Source Data 끝값 S6a +172 · b +67.6 · c −81.6 · d −73.9 · e −59.1 · S22 −34.9 · −63.4 kPa] |
| 정규화 대조 | 2h 값 × 1.2 mAh/cm²: 복합 LCO 0.18 MPa ≈ S6a 170 kPa ✓ · 003-LCO · N 도 ✓ · 그러나 LCO-HV (0.167 ↔ 68 kPa) · SC-NMC811 (−0.16 ↔ −80 kPa) · P-LCO (0.056 ↔ 35–38 kPa) 은 안 맞음 → 2h 의 정규화 분모 [미확인] | [카드 산술 · 판독] |
| CC-CV 유지 (S7a) | NMC 는 유지 중 계속 수축 (탈리튬화가 이어지는 부피 변화) | [인쇄 SI p.9 · 그림 S7 캡션] |
| ⚠ S7g 축 | ΔP 축 단위 'MPa' 인데 값의 자릿수는 kPa 로 보임 | [판독 · §10] |
| S8 그림 | 변형을 'σ' 로 표기 (c +2 % · 과충전 −1.8 % · ab +0.2 %) — 응력 기호로 변형률을 씀 · ab 부호가 그림 1a (−0.2 %) 와 반대 | [판독 그림 S8 · §10] |

### 3-5. 높은 압력 (60 · 5 MPa) 순환 · LTO 상대극 (그림 S9 · S10 · S20 · S23)

| 항목 | 값 | 표지 |
|---|---|---|
| 60 MPa · 500 회 (0.5 C · LTO) | 본문 *"all positive electrodes perform similarly up to 500 cycles"* · 응력 차는 ≈0.03 MPa 뿐 | [인쇄 p.5 · `txt_p5_60mpa_similar_5mpa_fade.png`] |
| S9 캡션 ↔ 판독 | 캡션 N 70 · Z 75 · P 85 % ↔ 판독 N ≈69 · Z ≈73 · P ≈82 % ↔ Source Data 500 회 N 71.4 · Z 72.1 · P 81.7 % — 캡션의 Z 75 · P 85 는 데이터보다 높고, P 가 ≈10 %p 높은 것은 데이터에서도 같다 (본문 '비슷' 과 어긋남) | [인쇄 SI p.10 · `txt_si10_figS9_caption.png` · 판독 그림 S9 · Source Data S9] |
| 5 MPa (S10) | 본문: 5 MPa 에서 양극 응력 몫은 스택압의 최대 0.6 % 인데 결 무늬와 무관하게 크게 퇴화 | [인쇄 p.5 · `txt_p5_60mpa_similar_5mpa_fade.png`] |
| S10 형성 (0.1 C) | N: 60 MPa ≈104 · 5 MPa ≈96 · P: 60 ≈99 · 5 ≈89 mAh/g | [판독 그림 S10] |
| S10 200 회 | N: 60 MPa ≈82 % · 5 MPa ≈40 % · P: 60 MPa ≈88–90 % · 5 MPa ≈38 % ↔ 캡션 N >80 / 40 · P ≈95 / 40 % (P 60 MPa 캡션 95 ↔ 판독 88–90) · Source Data 200 회: N 60 MPa 81.6 · 5 MPa 40.3 · P 60 MPa 90.3 · 5 MPa 37.8 % | [판독 · 인쇄 SI p.11 · `txt_si11_figS10_caption.png` · Source Data S10] |
| S20 (0.1–15 MPa) | 방전 용량 P 93–112 · N 103–114 · Z 107–113 · 003-LCO ≈58–68 mAh/g · 양극–SE 저항 4.4–8.4 Ω·cm² · 저자: 용량 · 저항 · 양극 종류 사이 뚜렷한 상관 없음 | [판독 그림 S20 · 인쇄 SI p.19 · Source Data S20a: P 93.0–111.7 · N 102.7–113.7 · Z 107–113 · S20b 4.385–8.39] |
| S23d (60 MPa · LTO 형성) | N ≈103 · Z ≈121 · P ≈98 mAh/g | [판독 그림 S23d] |

### 3-6. 단계별 전류 CCD (그림 3 · S11 · S12 · Li|LPSC|LIC|LCO · 26 °C · 1.2 mAh/cm²)

| 항목 | 값 | 표지 |
|---|---|---|
| N-LCO (1 MPa) | 공극 · 단락 없음 · 용량 ≈110 mAh/g (0.2 mA/cm²) → ≈40 (7 mA/cm²) · CCD = 용량 >60 % 감소로 정함 (0.2 C → ≈6 C 율 특성) | [판독 그림 3a · 인쇄 p.6 · `txt_p6_ccd_voiding_map.png` · Source Data 3a 0.2 mA/cm² 방전 110.7 mAh/g] |
| Z-LCO (1 MPa) | ≈118 mAh/g (0.2) · 1.5 · 2 mA/cm² 에서 공극 화살표 | [판독 그림 3b · Source Data 3b 118.1] |
| P-LCO (1 MPa) | ≈83 mAh/g (0.2) · 1.5 · 2 mA/cm² 에서 공극 | [판독 그림 3c · Source Data 3c 83.1] |
| ⚠ 패널 순서 | 캡션은 *"a–c … P-, Z-, and N-LCO"* 인데 그림 표지 (a N-LCO · b Z-LCO · c P-LCO) · 본문 p.6 (*"N-LCO … as Fig. 3a shows"*) · Source Data 시트 머리 (3a N · 3b Z · 3c P) 는 모두 a = N · c = P — 캡션 순서가 거꾸로다 (앞 판 카드는 캡션을 따라 3a / 3c 를 바꿔 적었음 · 고침) | [인쇄 p.5 캡션 · p.6 · 판독 그림 3 · Source Data 3a–c] |
| 본문 | Z · P 는 1 MPa 에서 >1 mA/cm² 로 공극 | [인쇄 p.6] |
| 지도 (그림 3d · 0.2 · 0.5 · 1 · 2 · 5 MPa) | N: 1.5 · 6 · 7 · 7 · 7 mA/cm² · P: 0.6 · 1 · 1.5 · 4 · 7 mA/cm² — 5 MPa 에서 같아짐 | [판독 그림 3d · Source Data 3d 시트와 같은 값 (P 열 머리에 0.2 한 칸이 더 있음) · 인쇄 p.6] |

### 3-7. 셀 안 EIS (그림 4 · S13 · S14 · S21)

| 항목 | 값 | 표지 |
|---|---|---|
| 회로 | 중간 주파수 = 양극–SE · 고주파 = 벌크 및/또는 Li 계면 (S14 등가 회로) | [인쇄 그림 4 캡션] |
| 2 MPa 중간 (4c · Ω·cm² · 0.2 C 충 · 방 1 · 방 2 · 0.5 C … · 2 C … · 4 C …) | P 13 · 16.9 · 23.4 · 12.1 · 13.5 · 17.9 · 9.6 · 16.2 · 13.8 · 9.5 · 14.1 · 11.5 / N 7.7 · 8.8 · 12.4 · 9.6 · 11.1 · 9.9 · 7.5 · 10.6 · 8.2 · 5.7 · 8.1 · 7.5 | [판독 그림 4c] |
| 2 MPa 고주파 (4d) | P 18.1 → 23.8 (18.1 · 18.9 · 20.5 · 19.1 · 19.7 · 22.1 · 19.1 · 21.4 · 21.6 · 20.4 · 22.9 · 23.8) · N ≈16.8–17.5 평평 | [판독 그림 4d] |
| 0.5 MPa 중간 (4e) | N ≈6.8 · 8.3 · 10.5 · 9 · 10 · 9.2 · 6.7 · 9 · 7.2 · 5 · 6.8 · 6.3 **>** P ≈3 · 3.1 · 7.1 · 3.8 · 3.8 · 6.2 · 3 · 4.7 · 4.9 · 4 · 5.3 — 2 MPa 와 순서가 뒤집힘 (본문 언급 없음) | [판독 그림 4e] |
| 0.5 MPa 고주파 (4f) | P 19.8 → 28.8 (4 C 에서 급등 · 19.8 · 19.9 · 20.6 · 20.0 · 20.4 · 20.6 · 20.8 · 21.7 · 23.6 · 28.2 · 28.8) · N 19.0 → 17.8 (줄거나 평평) | [판독 그림 4f] |
| 본문 해석 | 양극 몫은 0.5 · 2 MPa 스택압의 ≈6 % · 1.5 % · Li 음극 몫은 200 % · 50 % · N-LCO 는 2 C (2.4) · 4 C (4.8 mA/cm²) 에서도 공극 없음 · P-LCO 는 0.2 · 0.5 C 에서 고주파 저항 상승이 충전 때 되돌아감 (*"voids are “healed”"*) · 그 위 전류에서 비가역 · 압력이 낮을수록 공극이 많음 | [인쇄 p.6 · `txt_p6_stress_share_healing.png`] |
| 3 전극 (S21 · 리튬화 In 기준극 · 1 MPa) | 작업극–기준극 원호 ≈140 · 155 · 260 Ω·cm² · 40 kHz 표지 | [판독 그림 S21] |

### 3-8. Li 금속 장기 순환 (그림 5 · 6 · S15–S19 · 표 S2 · 1 MPa · 26 °C · 인터레이어 없음)

| 항목 | 값 | 표지 |
|---|---|---|
| 0.4 mA/cm² (그림 5a · b) | 손실 **0.33 %/회** 둘 다 · N ≈100–103 · P ≈92–93 mAh/g · N 17 회 → ≈94.2 % (0.34 %/회 [카드 산술] ✓) · P 는 3 번째 회부터 방전 중 공극 · 7 회에서 멈춤 (판독 6 회 ≈98.2 %) | [인쇄 p.6 · `txt_p6_fig5_cycling_033_86.png` · 판독 그림 5a–b] |
| N-LCO 0.75 mA/cm² (그림 5c) | **100 회 86 %** · 쿨롱 효율 ≈99.5–100 % · Source Data 는 그림 축 (100 회) 너머 **143 회까지** 있다: 100 회 85.3 % · ≈124 회 ≈80 % · 143 회 77.0 % (마지막 쿨롱 효율 22.6 % 는 덜 끝난 회) — 그림 · 본문에 없는 뒷부분 | [인쇄 p.6 · 판독 그림 5c · Source Data 5c] |
| 복합 LCO (그림 6a · S18) | 0.4 mA/cm² ≈1.70 mAh/cm² → 1 mA/cm² ≈1.14 → 0.97–1.05 (13 회 · 줄어듦) · 방전 중 공극 (P-LCO 와 같은 꼴) · S18: 0.4 → 1.64 · 1 mA/cm² 0.89–0.98 | [판독 그림 6a · S18 · Source Data 6a · S18 (앞 판 6a '0.7–1.08' 판독을 고침)] |
| 복합 NMC (그림 6b) | 0.5 mA/cm² ≈1.98 · 1.2 mA/cm² 1.77–1.89 mAh/cm² (≈99 회) — ⚠ 그림 표지 1.2 ↔ 캡션 '1 mA/cm²' · Source Data 시트 머리도 'NMC-1.2 mA/cm2' → 1.2 가 맞고 캡션이 어긋난 쪽 | [판독 그림 6b · 인쇄 캡션 · Source Data 6b] |
| 복합 NMC622 ≈2 mAh/cm² (그림 6c) | **530 회 98 %** · 판독 ≈1.8 mAh/cm² · ≈535 회 · 12.6 mg/cm² (≈143 mAh/g [카드 산술 1.8/12.6 × 1000]) · Source Data 534 회 1.808 → 1.768 mAh/cm² (97.8 %) | [인쇄 p.7 · `txt_p7_nmc_98_99_1000.png` · 판독 그림 6c · Source Data 6c] |
| 복합 NMC622 ≈5 mAh/cm² (그림 6d) | **220 회 99 %** · ≈5 mAh/cm² · 1.25 mA/cm² · 판독 ≈5.0 mAh/cm² · ≈223 회 · 200 회 근처 ≈4.5 로 한 번 떨어짐 · 33.1 mg/cm² (≈151 mAh/g [카드 산술]) · Source Data: 그림 끝 223 회 4.99 (첫 5.06 의 98.5 %) — ⚠ 그 뒤에 회차 칸이 빈 용량 47 줄이 더 있고 쿨롱 효율 열 224–268 회와 줄이 맞는다: 4.92 → ≈4.5 (≈236 회) → ≈3.0 (≈260) → 2.86 mAh/cm² (≈268 · 처음의 ≈57 %) — 그림 · 본문 (220 회 99 %) 에 없는 뒷부분 · 왜 뺐는지 [미확인] | [인쇄 p.7 · 판독 그림 6d · Source Data 6d] |
| SC-NMC631 (S17) | 13.1 mg/cm² · 1.2 mA/cm² · 1 MPa · 26 °C · 4.3 V 창에서 ≈1.5 mAh/cm² → ≈70 회에 4.5 V 로 바꿔 ≈1.7 · **1000 회 99 %** (본문) | [인쇄 p.7 · 판독 그림 S17] |
| Li 표면 (S15 공초점) | 높이 차 P ≈8 µm ↔ N ≈2.5 µm (Source Data: P −3.7 ~ +8.3 · N −1.8 ~ +2.9 µm) | [판독 그림 S15c · Source Data S15c] |
| Li/LPSC 단면 (S16) | N-LCO 공극 없음 · 복합 NMC622 공극 없음 · P-LCO / 복합 LCO 공극 (정성) | [인쇄 SI 그림 S16 캡션] |
| 재현 (S19) | PC-NMC622 셀 6 개 3 mAh/cm² · 0.8 mA/cm² 방전 157–163 mAh/g · LCO 곡선 15 개 93–109 mAh/g | [판독 그림 S19e–f · Source Data S19e–f] |
| 표 S2 (<5 MPa 문헌 · 압력 / 온도 / mAh/cm² / 회 / 유지 % / 인터레이어 / 양극) | 1 / 60 / 2.2 / 350 / 82.4 / LNI–Mg / NMC811 · 2 / 80 / 3 / 50 / 65 / N/A / NMC811* · 4 / 60 / 6.8 / 1000 / 89 / Ag-C / NMC91 · 2.5 / 80 / 7.2 / 40 / 80 / Mg-Bi / NMC811 · 2.5 / 60 / 1 / 100 / 55 / Li₂NH-Mg / NMC622 · 2.5 / 60 / 2.7 / 100 / 70 / Li₂NH-Mg / NMC622 · 5 / 55 / 1.36 / 2800 / 75 / SiG / NMC83 · **이 연구 1 / 26 / 2 / 500 / 99 · 1 / 26 / 5 / 100 / 99 / NMC622** · 각주 *"Li-In alloy is used in this study without an interlayer"* (= NMC811* 줄의 참고 9) | [인쇄 SI 표 S2] |

### 3-9. 결과 — 본문 절별 상세 (원문 순서 · 그림 실독 포함)

**① 서론 (p.1–2)** — 축 하중 측정이 화학-기계의 흔한 관측 수단이라 하고 (참고 5 · 6), 음극 (Li 포함) 0.8–1.5 · NMC 최대 0.1 (음) · LCO 최대 0.15 MPa/(mAh/cm²) (양) 을 Koerver 2018 에서 옮긴다 [`txt_p1_electrode_stress_ranges.png`]. 핵심 논리: *"a negligible <0.1% pressure change under a 100 MPa stack pressure becomes a significant 10% pressure change in a 1 MPa stack pressure cell"* [`txt_p2_low_pressure_10pct.png`]. 양극 화학-기계를 흔히 양극 쪽 계면 문제로만 보는데, Li 금속 계면에도 미친다는 것이 질문.

**② 이방 응력 (p.2 · 그림 1 은 p.3)** — 003-LCO (c 축이 기판에 수직 → 충전 팽창이 축 방향) 는 양 · 110-LCO 는 음. 크기 비 3 배는 c · ab 변형 차로 기대된다고 한다. 003-LCO 의 낮은 용량은 계면 결 방향 탓 (자기 그룹 참고 19). 판독: 1 C 로 갈수록 최대 압력이 줄어 (≈+111 → 1 C ≈+20 kPa) 용량 감소와 같이 간다 [판독 그림 1c · Source Data 1c].

**③ 결 무늬 조절 (p.2 · 그림 2 는 p.4 · S1–S5)** — 미세 형태가 같은 세 전극 (단면 SEM) 의 XRD 세기 · TC 로 P (003 많음) · Z · N (110 많음) 을 확인 · 역극점도에서 N 은 003 면이 없음. 충전 응력 P +40 · Z 5 · N −30 kPa (본문 숫자 · 판독은 §3-3).

**④ 복합 양극 (p.2–3 · 그림 2h 는 p.4 · S6 · S7)** — 분말 LCO 복합은 양 · 모든 NMC 복합은 음. 절대값 0.15 MPa/(mAh/cm²) 안. 복합 LCO 는 SOC 30 % 까지 003-LCO 와 같은 꼴 → 분말 입자 가운데 003 성분이 초기 응력을 정한다는 해석 [인쇄 p.2].

**⑤ 높은 압력에서 결 무늬는 순환 수명과 무관 (p.4–5 · S9 · S10)** — 60 MPa · LTO 상대극에서 500 회까지 '비슷' (응력 차 ≈0.03 MPa) · 5 MPa 에서는 결 무늬와 무관하게 퇴화 (양극–SE 계면 접촉 손실 탓으로 둠). ⚠ S9 · S10 캡션 숫자와 판독 차 (§3-5).

**⑥ 낮은 압력 Li 금속 전셀 CCD (p.5–6 · 그림 3 은 p.5 · S11 · S12)** — 단락 또는 공극으로 CCD 를 정하는데 N-LCO 는 어느 쪽도 없어 용량 >60 % 감소로 정했다. Z · P 는 1 MPa 에서 >1 mA/cm² 공극. 지도: 압력이 5 MPa 로 오르면 양극 효과가 줄어 두 양극의 CCD 가 같아진다.

**⑦ EIS 로 본 공극 (p.6 · 그림 4 는 p.7 · S13 · S14)** — P-LCO 의 고주파 저항이 방전 중 오르고 낮은 전류에서는 충전에 되돌아감 ('healing') · 높은 전류에서 비가역. 0.5 MPa 가 2 MPa 보다 공극이 많다. 양극 몫 6 % · 1.5 % (스택압 대비) · Li 몫 200 % · 50 % [인쇄 p.6]. ⚠ 0.5 MPa 중간 주파수 저항이 N > P 로 뒤집힌 것은 다루지 않는다 (§10).

**⑧ 순환과 가설 (p.6–7 · 그림 5 는 p.9)** — 0.4 mA/cm² 둘 다 0.33 %/회 · P 는 3 번째 회부터 공극 · 7 회에서 멈춤 · N 은 0.75 mA/cm² 100 회 86 %. 가설 (그림 5d): 스택압 <5 MPa 에서 P-CAT 는 Li 도금 · 벗김에 비순응, N-CAT 는 순응 — N-CAT 가 도금 때 Li 분포를 고르게 하고 벗김 때 'void-filling' 압력을 준다 [`txt_p6_pcat_ncat_hypothesis.png`].

**⑨ 복합 양극 Li 금속 셀 (p.6–7 · 그림 6 은 p.10 · S16–S18 · 표 S2)** — 복합 LCO 는 P-LCO 처럼 방전 중 공극 · 복합 NMC 는 98 % / 530 회 · 99 % / 220 회 · ≈5 mAh/cm² · 1.25 mA/cm² · 1 MPa · SC-NMC 99 % / 1000 회 (S17) · 모두 실온 (흔한 55–80 °C 와 대비) [`txt_p7_nmc_98_99_1000.png`].

**⑩ 결론 (p.7–8)** — 양극 화학-기계를 낮은 스택압 SSB 설계 변수로 삼자는 제언 · 정량 모델 · 다른 SE 로의 일반화는 없다.

---

## 4. 방법 ★ (본문 p.8–11 · SI)

- **재료**: LIC · LYC 볼밀 합성 (자기 그룹 문헌 방법 · 참고 19) · LPSC (MSE · 99.9 %) · LTO (MTI · 50 °C 12 h 진공 건조) · Li (MTI · ≈40 µm / Cu 10 µm) · 전착 LCO (Xerion · 참고 19 · 49–51 방법) · 분말 LCO (Sigma) · NMC (MSE) [인쇄 p.8].
- **분석**: XRD 분말 모드 D8 ADVANCE · 극점도 (LCO 표준 ICSD PDF 51182) · FIB-SEM Thermo Scios 2 (Pt 2–3 µm 보호층) · 공초점 Keyence VK-X1000 (수직 분해 20 nm · 20× · NA 0.46 · 50 줄 평균 · 6 mm) [인쇄 p.8].
- **응력 셀 · Li 셀 · 조성**: §3-1 표.
- **CCD · EIS · 순환**: §3-1 표 · EIS 는 개회로 상태에서.
- **하중 측정의 이완 처리** (우리에게 가장 쓸모): ① 제작 400 MPa 20 분 ② 60 MPa 로 걸고 72 h 이완 뒤 시작 ③ 석영 원판 (PEEK 대신 — PEEK 이 문헌 관행이라 적음) ④ 항온 26 °C ± 0.05 °C ⑤ 기준선만 빼고 평활 없음 [인쇄 p.10–11 · `txt_p11_force_sensor_setup.png`].
- **재현**: S19 — Li 박 압연 · Cu 붙임 · LPSC 펠릿 표면 · 셀 6 개 용량 산포 (§3-8).

## 5. Figure set ★ (크롭 51 장 = `litdb/figures/moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure/`)

| 파일 | 내용 | 비고 |
|---|---|---|
| `fig_1.png` | LCO 격자 변형 · 결 방향 그림 · 003 / 110-LCO 율별 축 압력 (c–f) | 판독 §3-2 |
| `fig_2.png` | a–b 결 방향 · 응력 부호 그림 · c–e 단면 SEM · f XRD · g 0.1 C 전압 + ΔP–시간 (P/Z/N) · h 복합 · 치밀 전극의 ΔP/(mAh/cm²)–SOC 곡선 (막대 그림 아님) | 손 크롭 (p.4) · 판독 §3-3 · §3-4 |
| `fig_3.png` | P/Z/N 단계 전류 충방전 (1 MPa) · 3d 공극 지도 | 손 크롭 (p.5) · §3-6 |
| `fig_4.png` | N/P EIS · 4c–f 저항 | 추출기가 놓쳐 손 크롭 · §3-7 |
| `fig_5.png` | 0.4 mA/cm² 순환 · N 0.75 mA/cm² · 5d 가설 그림 | §3-8 |
| `fig_6.png` | 복합 LCO · NMC · 장기 순환 (≈2 · 5 mAh/cm²) | 손 크롭 (p.10) · §3-8 |
| `fig_S1.png` – `fig_S5.png` · `tab_S1.png` | 결정 · 미세 구조 · 결 무늬 · 극 투영 · 율별 응력 · 만충 XRD · TC 표 | S1 · S3 · S4 · 표 S1 손 크롭 |
| `fig_S6_ab.png` · `fig_S6.png` | 복합 LCO · LCO-HV (a–b) / NMC811 · 622 (c–e) 축 압력 | S6 가 두 쪽에 걸쳐 둘로 자름 |
| `fig_S7.png` · `fig_S8.png` | CC-CV · 율 · SE 분해 응력 / 이방 부피 변화 그림 | §3-4 ⚠ |
| `fig_S9.png` · `fig_S10.png` | 60 MPa 500 회 / 5 · 60 MPa 형성 · 200 회 | S9 손 크롭 · §3-5 |
| `fig_S11.png` – `fig_S14.png` | N · P 단계 전류 (압력별) · 셀 안 임피던스 · 등가 회로 | S14 손 크롭 |
| `fig_S15.png` – `fig_S18.png` | 공초점 Li · FIB-SEM Li/LPSC · SC-NMC631 1000 회 · 복합 LCO | S15 · S16 · S18 손 · S17 은 추출기가 놓쳐 손 크롭 |
| `fig_S19.png` – `fig_S23.png` · `tab_S2.png` | 재현 · 압력별 용량 · 3 전극 · LTO 응력 · 형성 / <5 MPa 문헌 표 | 표 S2 는 돌아간 쪽 → 손 크롭 |
| `txt_*.png` (19) | 근거 문단 (§11 에 파일 이름) | 첫 · 끝 줄 확인 |

## 6. Post-processing ★

- 축 압력: 기준선 빼기 (Fityk) · 평활 없음 [인쇄 p.11] — 우리 쪽에서 쓸 '이완 · 기준선' 기준.
- 응력 정규화: 본문 · 그림 2h 는 MPa/(mAh/cm²) 로 나눴다고 하나 일부 곡선의 끝값은 1.2 mAh/cm² 로 나눈 값과 안 맞는다 (§3-4) → 분모 (실제 충전 용량인지 공칭 적재인지) [미확인].
- EIS: 등가 회로 S14 로 맞춤 · 중간 / 고주파 저항만 그림 4c–f 에 냄.
- 순환 그림은 형성 사이클을 뺀 값 (*"Cycling data shown excludes the initial formation cycle"*) · 형성은 S23.

---

## 7. 우리 대비

### 7-1. 우리 DFT 대비 → `our_dft_baseline.md`

| 항목 | 이 논문 | 우리 | 차이 / 이유 |
|---|---|---|---|
| 계산 | 없음 | — | DFT 값 대조 없음 |
| SE | LIC · LYC (할라이드) · LPSC (상용) — 물성 측정 0 | 우리 LPSCl MLIP-MD σ (canonical_registry) | 대조할 값이 없다 |
| LCO 격자 변형 | c ≈+2 % · ab ≈−0.2 % [판독 그림 1a] (문헌 그림) | — | 우리 DFT 축에 LCO 변형 계산 없음 · 옮기지 않는다 |

### 7-2. 우리 DEM · MPM 대비 → `our_dem_baseline.md` (분류 · 옮기지 않는 이유)

| 이 논문 | 우리 DEM / MPM 의 자리 | 판정 |
|---|---|---|
| 제작 400 MPa 20 분 (응력 셀) · 500 MPa (Li 셀) → 운전 0.2–5 MPa (주로 1 MPa) | 우리 단계 5 (복합 가압) → 단계 6 (탈압 · 운전압) | **같은 꼴의 이력** — 탈압 경로 · 두께 · 기공률 측정이 없다 → 조건 꼬리표만 |
| 운전 1 MPa 에서 양극 응력 부호가 Li 계면을 가름 · 5 MPa 에서 사라짐 | 단계 6 운전압 범위 · 우리 Heckel P_y 138 MPa · MPM σ_y 0.30 GPa | **차수만**: 1 MPa 는 Heckel P_y 의 ≈1/140 [카드 산술] — 이 영역은 SE 소성이 아니라 탄성 접촉 · Li 크리프의 영역이라는 읽기 [카드 해석] |
| 축 응력 수십 kPa (60 MPa 틀 · 6 mm 셀 · 1.2 mAh/cm²) | DEM 사이클 장부의 양극 부피 변화 입력 (`--dv-pct 5.1` · `--cycle-dv-sc −0.051` · `--cycle-dv-poly +0.059 × 0.30` — koerver2018 카드 §7-2 [다른 카드] · 스크립트는 이 저장소에 없음) | **값을 옮기지 않는다** — 셀 전체 하중 변화 (틀 강성 · 상대극 · SE 이완이 섞임) 이지 입자 부피 변화가 아니다. 방향만: 우리 NMC 입력이 '충전 수축' 쪽이면 이 논문의 N-CAT 쪽과 같은 부호 [카드 해석] |
| 복합 조성 LCO : LIC 80 : 20 · NMC : LIC 70 : 30 (응력) · 70 : 27 : 3 (순환) | 우리 복합 조성 축 | 적재 · 두께 · 기공률 없음 → 대조값 아님 |
| Li 계면 공극 (정성 · 고주파 저항 · Li 표면 높이 P ≈8 ↔ N ≈2.5 µm [판독]) | 우리 계획 밖 (Li 금속 음극) · R2 (미끄럼 · 분리) 의 다른 계면 | 양극 복합층 압밀과 다른 계면 → 정성 참고만 |
| 하중 측정 이완 처리 (72 h · 석영 · 400 MPa 20 분) | 결과 전 대조 항목 — 실험 압력–시간 곡선을 우리 결과와 견줄 때 그 실험이 이완을 어떻게 뺐는지 먼저 확인 | ✅ 방법으로 가져온다 (값 아님) |
| 순수 SE 기공률 · 진밀도 | 랩 표준 순수 SE 기공률 10–13 % · 진밀도 1.64 g cm⁻³ | 이 논문엔 **기공률 · 밀도 측정 0** |

**절대값 전이성 (머리 요약)**: 전이 0 — 응력 값은 60 MPa 고정 틀 · 이 셀 꾸림의 셀 축 하중이고, CCD · 수명은 이 적재 · 이 SE 2 층 (LIC | LPSC) · 26 °C · Li 40 µm 의 값이다. 우리 DEM (18 배 연화 · E_eff 1.35 GPa) 이 내는 응력과 같은 표에 넣지 않는다 (koerver2018 카드: 고유변형 응력은 σ ∝ K 라 DEM 연화 강성으로는 크게 작게 나온다 [다른 카드]).

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 이 논문이 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0 (기공률 연산자 · 판정 기준) | — | 공극 · 기공 수치 0 |
| 단계 1–3 (MPM 메모리 · 2D 코드 · 접촉 표현 시험) | — | 입자 역학 계산 없음 |
| 단계 4 (순수 SE 가압) | LPSC 60 mg · 10 mm · 500 MPa 한 점 (Li 셀 SE 층) | 압력–밀도 곡선 · 두께 없음 |
| 단계 5 (복합 가압) | 응력 셀 400 MPa 20 분 (이완을 줄이려고 길게 누름) · 조성 | 압밀 곡선 · 기공률 없음 |
| 단계 6 (탈압 · 운전압) | ★ 운전압 0.2–5 MPa 에서 양극 부피 변화 **부호** 가 Li 계면 성능을 가른다 · 5 MPa 에서 그 차가 사라진다 [인쇄 p.6] · '<0.1 % → 10 %' 논리 (100 MPa 에서 <0.1 % 인 압력 변화가 1 MPa 에서는 10 %) [인쇄 p.2] | 탈압 경로 · 탈압 뒤 남는 접촉 · 양극 복합층 안의 응력 분포 |
| 단계 7 (눌린 구조의 수송) | — (저항은 셀 EIS) | 복합 전극 σ_ion,eff · tortuosity 없음 |
| 후보 D0 · A′-0 · A · A′ · B · C · C′ · M0 | **말 없음** | 접촉 법칙 · 값 없음 |
| U0–U6 | — | — |
| R1–R7 | R4 (탈압 · 되돌아옴) 의 조건 꼬리표 정도 · R7 (AM 파괴) 근거 아님 (PC-NMC622 를 4.3 V 로 묶은 이유로 미세 균열을 말할 뿐) | — |
| 결과 전 대조 항목 | 하중 측정 이완 처리 체크리스트 (§4) | 견줄 수치 없음 |
| DEM 한계 (k) · 소성이 어려운 이유 (l) | **말 없음** | — |

랩 기준 숫자 (순수 SE 기공률 10–13 % · 진밀도 1.64 g cm⁻³) 와 견줄 값이 이 논문엔 **없다**.

---

## 9. 적용 인사이트 (행동)

- ① **단계 6 시나리오에 '운전압' 과 'AM 부피 변화 부호' 를 짝으로 적는다** — 1 MPa 에서 같은 크기의 응력이라도 양 (팽창) 인지 음 (수축) 인지가 Li 계면을 가른다는 실험 [인쇄 p.6]. 우리 NMC 입력은 수축 쪽.
- ② **압력–시간 실험값을 견줄 때 이완 처리를 먼저 묻는다** — 제작 압착 시간 · 이완 대기 (72 h) · 절연판 재질 (석영 ↔ PEEK) · 평활 여부 [인쇄 p.10–11]. 이 넷이 없는 kPa 단위 응력은 결과 전 대조 항목에 넣지 않는다.
- ③ **'MPa/(mAh/cm²)' 를 옮길 때 분모를 확인한다** — 이 논문 그림 2h 는 일부 곡선의 끝값이 1.2 mAh/cm² 로 나눈 값과 안 맞는다 (§3-4).
- ④ 사이클 장부의 양극 ΔV 를 '압력' 으로 바꿔 말할 때 이 논문의 kPa 를 근거로 쓰지 않는다 — 셀 하중 (틀 강성 포함) 이다. 그 자리는 koerver2018 카드의 부분 몰 부피 · 격자 변화가 맞다 [다른 카드].

---

## 10. 주의 / 한계 · 원문 비판 (over-claim 방지)

1. **기전은 가설**: 'void-filling' · '순응' 은 상관 (CCD · EIS · Li 표면 · 단면) 으로 받친 해석이고, 셀 안 국부 응력 · Li 크리프 속도와의 정량 연결은 없다.
2. **세 전극이 결 무늬만 다른가**: 단면 SEM 이 '비슷' 하다는 근거 · 용량 차 (P ≈83 ↔ N ≈110 mAh/g [판독 그림 3]) 가 커서 전류 밀도 대비 실제 Li 이동량도 다르다 — CCD 비교에 섞인다.
3. **S9 · S10 캡션 ↔ 그림**: S9 캡션 70 / 75 / 85 % ↔ 판독 ≈69 / 73 / 82 % · 본문 '비슷' 과 달리 P 가 10 %p 넘게 높음 · S10 P 60 MPa 캡션 95 % ↔ 판독 ≈88–90 %.
4. **이용률 80 % ↔ 72 %**: 본문은 003-LCO 이용률 ≈80 % · 판독 용량비 88/122 ≈72 % [카드 산술].
5. **그림 2h 정규화** (§3-4) — 일부 곡선의 끝값이 1.2 mAh/cm² 정규화와 안 맞음.
6. **오기 · 표기**: 'KPa' (p.2 본문 · 그림 1 · 2 축) · EIS *"1–500 MHz"* (전기화학 EIS 범위로 보기 어렵다 · mHz–MHz 를 뜻했을 것 [추정]) · SI 글의 'Fig. 3 (e and f)' 는 그림 S7e · f · S7g ΔP 축 'MPa' (값은 kPa 자릿수) · S8 은 변형률을 'σ' 로 · ab 부호 반대 · 그림 S15 'Hieght' · 'Lentgh' · 그림 6 'Capcity'. · 본문 p.7 *"(Fig. 6b, c) with a capacity retention of 98% and 99% over 530 and 220 cycles"* 의 그림 번호는 한 칸 밀렸다 — 캡션 · 그림에서 530 회 (≈2 mAh/cm²) 는 **6c**, 220 회 (≈5 mAh/cm²) 는 **6d** 이고 6b 는 1–100 회 전압 곡선이다 [인쇄 p.7 · p.10 캡션 · 판독 그림 6]. 이 카드는 캡션 기준 (6c · 6d) 으로 적는다.
7. **조성 · 전류 어긋남**: SI 그림 S18 캡션 70 : 27 : 3 (LCO : SE : 탄소) ↔ 본문 LCO 순환용 80 : 18 : 2 · 그림 6b 표지 1.2 mA/cm² ↔ 캡션 1 mA/cm² (Source Data 도 1.2) · 그림 3 캡션의 a–c 순서 (P · Z · N) ↔ 그림 · 본문 · Source Data (N · Z · P).
8. **NMC 이름 · 창**: 본문 방법 'SC-NMC622 2.5–4.5 V' ↔ 그림 S17 'SC-NMC631' · 4.3 V 로 시작해 4.5 V 로 바꿈.
9. **표 S2 ↔ 본문**: 표 S2 '이 연구 2 mAh 500 회 99 % · 5 mAh 100 회 99 %' ↔ 본문 530 회 98 % · 220 회 99 %.
10. **003-LCO 말**: 본문 p.2 *"003-LCO (003 c-axis parallel to the substrate, c-LCO), and 110-LCO (ab-planes parallel to the substrate, ab-LCO)"* · SI 그림 S1 캡션도 같은 말 — 그런데 충전 팽창 (c 축) 이 축 방향 압력 (양) 으로 나오려면 c 축이 기판에 수직이어야 하고, 그림 1b · 2a 도 그렇게 그려진다 [판독] → '(003) 면이 기판과 나란' 을 뜻한 낱말 혼동으로 읽는다 [카드 해석].
11. **Source Data (원본 xlsx 로 확인)**: ① 4e · 4f 시트의 P-LCO / N-LCO 표지가 그림과 바뀌어 있다 — 원본 xlsx 에서도 같으니 변환 실수가 아니다 (그림이 본문과 맞음). ② 단위 머리 어긋남: 1c · 1e 'KPa' 인데 값은 MPa 자릿수 · 1f 'MPa' 인데 값은 kPa · 2h 가로축 머리 'Capacity (mAh/g)' 인데 값은 SOC 비율 (≤0.9) · 2h 열 이름 없음. ③ 그림에 없는 데이터: 5c 는 143 회 (77 %) 까지 · 6d 는 223 회 뒤 ≈268 회까지 용량이 ≈57 % 로 떨어지는 47 줄 (회차 칸 빔) · 1e 는 그림 가로축 (≈58 h) 밖 62–72 h 두 회. ④ S9 캡션 Z 75 · P 85 % ↔ 데이터 72.1 · 81.7 % · S10 캡션 P 95 % ↔ 데이터 90.3 %. 앞 판의 '시트마다 ≈1,000 줄에서 잘림' 은 텍스트 변환본만의 문제였다.
12. **이 논문을 인용한 다른 카드의 오류** (고치지 않음 · 보고만): `li2026_electrochemomechanical_coupling_asslmb_review` L76 *"003-LCO 충전 +≈40 kPa (압축) ↔ 110-LCO −≈30 kPa"* — +40 kPa 는 **P-LCO** (본문 p.2) 이고 003-LCO 는 ≈+95–111 kPa [판독 그림 1] · *"200 사이클 > 99 %"* 는 본문 220 회 99 %. (12-18 검수 확인: 이 줄은 Batteries 2026 리뷰 카드 [2026-10-13 작성] 의 것이고, 같은 날 만든 Mater. Chem. Front. 리뷰 카드 `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` 는 Moradi 를 참고 8 로 서론에서만 인용해 이 값을 쓰지 않는다. Batteries 리뷰 PDF 가 업로드 폴더에 없어 리뷰 본문이 틀렸는지 카드가 틀렸는지는 [미확인].)
13. **일반화 범위**: SE 는 LIC | LPSC 2 층 하나 · 26 °C · Li 40 µm · 셀 지름 10 mm. 다른 SE · 두께 · 온도에서의 문턱 (5 MPa) 은 말하지 않는다.

## 11. 인용 가능 문장 (deck/paper 용 — 표지 그대로)

- *"Here we show positive electrode (cathode) chemomechanical stress is also critical at commercially relevant low (e.g., <1 MPa) stack pressures."* [인쇄 p.1 · `txt_p1_abstract.png`]
- *"most negative electrodes including Li metal generate a 0.8–1.5 MPa/(mAh/cm2) pressure during a charge step … Li(Ni,Mn,Co)O2 (NMC) generates up to 0.1 MPa/(mAh/cm2) (negative stress, shrinkage) and LiCoO2 (LCO) up to 0.15 MPa/(mAh/cm2) (positive stress, expansion)"* [인쇄 p.1 · `txt_p1_electrode_stress_ranges.png`]
- *"a negligible <0.1% pressure change under a 100 MPa stack pressure becomes a significant 10% pressure change in a 1 MPa stack pressure cell."* [인쇄 p.2 · `txt_p2_low_pressure_10pct.png`]
- *"The net pressure effect is positive (compressive) in 003-LCO and negative (tensile) in the case of 110-LCO during charge. The three-fold larger stress magnitude in 003-LCO vs 110-LCO is expected considering the difference in the c-axis and ab-plane strains."* [인쇄 p.2 · `txt_p2_003_vs_110_threefold_80pct.png`]
- *"the absolute stress generated by positive electrodes remains within a 0.15 MPa/(mAh/cm2) range, an order of magnitude smaller than negative electrodes"* [인쇄 p.2 · `txt_p2_composite_0p15_range.png`]
- *"under a relatively high stack pressure, 60 MPa, all positive electrodes perform similarly up to 500 cycles"* [인쇄 p.5 · `txt_p5_60mpa_similar_5mpa_fade.png`] — ⚠ 그림 S9 캡션은 70 / 75 / 85 % (§10-3)
- *"as stack pressures increase towards 5 MPa, positive electrode chemomechanical effects decrease with both positive electrodes showing similar CCDs at 5 MPa."* [인쇄 p.6 · `txt_p6_ccd_voiding_map.png`]
- *"Under 0.5 and 2 MPa, the contribution of positive electrode chemomechanical stress to changes in stack pressure is near 6% and 1.5%, respectively"* [인쇄 p.6 · `txt_p6_stress_share_healing.png`]
- *"P-CAT denotes positive electrodes exhibiting positive stress during charge (delithiation), such as P-LCO and composite LCOs, whereas N-CAT refers to positive electrodes with negative stress during delithiation, such as N-LCO and composite NMCs."* [인쇄 p.6 · `txt_p6_pcat_ncat_hypothesis.png`]
- *"The negative stress NMC composite electrode cycles well at high current density (Fig. 6b, c) with a capacity retention of 98% and 99% over 530 and 220 cycles respectively"* [인쇄 p.7 · `txt_p7_nmc_98_99_1000.png`]
- *"all pressure measurements started after a 72-h relaxation period to achieve near-zero relaxation. Additionally, two fused quartz discs … were used as insulators (instead of PEEK …)"* [인쇄 p.11 · `txt_p11_force_sensor_setup.png`]
- 근거 문단 크롭 나머지: `txt_p2_texture_coefficient_70x.png` (TC 70 배) · `txt_p2_plco_zlco_nlco_kpa.png` (+40 · 5 · −30 KPa) · `txt_p6_fig5_cycling_033_86.png` (0.33 %/회 · 86 %) · `txt_p8_composite_ratios.png` (조성) · `txt_p11_ccd_stop_eis_range.png` (CCD 멈춤 · EIS 범위) · `txt_si10_figS9_caption.png` · `txt_si11_figS10_caption.png` · `txt_si17_figS18_caption.png` (캡션 대조).
- ⛔ 인용 금지: kPa 응력 값을 입자 부피 변화 · 우리 DEM 응력과 같은 표에 · 'void-filling' 을 증명된 기전으로 · S9 '비슷' 을 캡션 숫자 없이 · 그림 2h 값을 분모 확인 없이.

## 12. [미확인] 목록 (본문 13 쪽 + SI 24 쪽 전수에 없음)

- 그림 2h 정규화 분모 (실제 충전 용량인지 공칭 적재인지).
- 반복 셀 수 · 오차 (S19 외 CCD · 응력 실험).
- 운전 스택압을 거는 방법 (Li 셀의 500 MPa → 1 MPa 전환 · 틀 강성 · 순환 중 압력 기록).
- 양극 층 두께 · 기공률 · SE 층 두께.
- Li 계면 공극 부피 · 접촉 면적 수치.
- 0.5 MPa 중간 주파수 저항이 N > P 로 뒤집힌 까닭.
- 5c 뒷부분 (143 회 77 %) · 6d 뒷부분 (≈268 회 ≈57 %) 을 그림 · 본문에서 뺀 까닭.

## 13. 참고문헌 — 우리가 더 볼 것 (원문 목록 서지 그대로 + 이유 한 줄 · litdb 에 카드 없음 확인)

- 6. Zhang, W. et al. (Electro)chemical expansion during cycling: monitoring the pressure changes in operating solid-state lithium batteries. *J. Mater. Chem. A* 5, 9929–9936 (2017). — 축 하중 측정의 원전 하나 (다른 카드 속 인용뿐 · 카드 없음).
- 46. Gao, X. et al. Solid-state lithium battery cathodes operating at low pressures. *Joule* 6, 636–646 (2022). — 낮은 압력 양극의 직접 선행 (B1 Liu 2023 과 같은 그룹 · 카드 없음).
- 36. Haslam, C. G. et al. Evaluating pressure-dependent discharge behavior of foil versus in situ plated lithium metal anodes in solid-state batteries. *Adv. Energy Mater.* https://doi.org/10.1002/aenm.202403614 (2024). — 압력별 Li 벗김 (litdb 의 haslam2025 는 다른 논문).
- 39. Vishnugopi, B. S. et al. Asymmetric contact loss dynamics during plating and stripping in solid-state batteries. *Adv. Energy Mater.* 13, 2203671 (2023). — 접촉 상실 동역학 모델 · 카드 없음.
- 22. Gu, J., Liang, Z., Shi, J. & Yang, Y. Electrochemo-mechanical stresses and their measurements in sulfide-based all-solid-state batteries: a review. *Adv. Energy Mater.* 13, 2203153 (2023). — 응력 측정 리뷰 · 카드 없음.
- 19. Zahiri, B. et al. Revealing the role of the cathode–electrolyte interface on solid-state batteries. *Nat. Mater.* 20, 1392–1400 (2021). — 같은 그룹 전착 LCO 계면 · 카드 없음.

## 🔗 관련 카드

- 원전 · 같은 측정 틀: [`koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md) (참고 5 · 음극 0.8–1.5 · NMC 0.1 · LCO 0.15 MPa/(mAh/cm²) 의 출처 · 부분 몰 부피) · [`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`](koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate.md) (참고 15 · NCM 수축 → 양극–SE 접촉 상실)
- 낮은 운전압 · 양극 쪽: [`liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination`](liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination.md) (참고 26 · 운전압 0.1–50 MPa 양극 계면 벌어짐) · [`tailored_cathode_microstructure_low_pressure_assb`](tailored_cathode_microstructure_low_pressure_assb.md) (낮은 압력 복합 양극 · DEM) · [`benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode`](benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode.md) (스택압 × 화학-기계 응력 계산)
- Li 음극 공극 · CCD: [`spencerjolly2021_li_anode_voiding_temperature`](spencerjolly2021_li_anode_voiding_temperature.md) (참고 32) · [`kasemchainan2019_critical_stripping_current_dendrite_on_plating`](kasemchainan2019_critical_stripping_current_dendrite_on_plating.md) (참고 33) · [`tron2023_lpscl_ccd_ambient_pressure`](tron2023_lpscl_ccd_ambient_pressure.md) (참고 43) · [`masias2019_li_metal_elastic_plastic_creep_properties`](masias2019_li_metal_elastic_plastic_creep_properties.md) (Li 크리프)
- 이 논문을 인용한 리뷰: [`li2026_electrochemomechanical_coupling_asslmb_review`](li2026_electrochemomechanical_coupling_asslmb_review.md) (참고 185 · ⚠ L76 값 §10-12) · [`li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review`](li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review.md) (참고 8 · 서론 인용만) · [`kang2026_intertwined_electrochemo_mechanical_sulfide_assb_review`](kang2026_intertwined_electrochemo_mechanical_sulfide_assb_review.md) (참고 125)
- 우리 연구실: [`kim2023_chemomech_failure_highstrain_anode`](kim2023_chemomech_failure_highstrain_anode.md) (참고 28)

## 용어집 (이 카드에서 쓰는 말)

| 말 | 뜻 (이 논문 기준) |
|---|---|
| 결 무늬 (texture) · TC | 전착 LCO 결정립의 우선 방향. TC (texture coefficient) = XRD 봉우리 (면적) 세기로 계산한 반사별 결 계수 (표 S1 · 계산법은 참고 19 · 흔한 Harris 꼴로 보임 [카드 해석]) |
| 003-LCO · 110-LCO | (003) 성분이 많은 결 (충전에 축 방향 팽창 → 양 응력) · (110) 결 (ab 면 수축 → 음 응력) — 그림 1 |
| P- · Z- · N-LCO | 충전 축 응력이 양 · ≈0 · 음인 결 무늬 전착 LCO (N-LCO = 110-LCO) — 그림 2 |
| P-CAT · N-CAT | 충전 (탈리튬화) 에 양 응력 / 음 응력을 내는 양극 일반 (P-LCO · 복합 LCO / N-LCO · 복합 NMC) — 그림 5d 가설 |
| ΔP · MPa/(mAh/cm²) | 60 MPa 고정 틀의 셀 축 하중 변화 · 그것을 면적 용량으로 나눈 값 (분모 [미확인] §3-4) |
| CCD (critical current density) | 단계별 전류에서 공극 · 단락이 나는 전류. N-LCO 는 '용량 >60 % 감소' 로 대신 정함 |
| 공극 (voiding) · healing | Li 벗김 (방전) 중 Li–SE 계면에 빈 곳이 생기는 것 (전압 급변 · 고주파 저항 상승) · 낮은 전류에서 다음 충전 때 그 저항이 되돌아가는 것 |
| LIC · LYC · LPSC | Li₃InCl₆ · Li₃YCl₆ (할라이드 SE) · Li₆PS₅Cl (황화물 SE · Li 쪽) |
| 스택압 (stack pressure) | 운전 중 셀에 거는 외부 압력 (0.2–5 MPa · 주로 1 MPa) — 제작 압착 (400 · 500 MPa) 과 다르다 |

## 🗨️ Q&A 로그 (예상 질문 · 2026-12-18 작성 시점 답)

### Q1 · 2026-12-18 · "이 논문에 DFT 나 DEM 계산이 있나?"
**없다.** 계산 0. LCO 격자 변형 (c +2 % · ab −0.2 %) 은 문헌 실험값을 그린 것이고 결정 그림은 VESTA 로 그렸다. 그래서 `comparison_vs_ours.md` (DFT) 에는 행이 없고 `comparison_vs_ours_DEM.md` §C 에 '입력 아님' 한 줄만 둔다.

### Q2 · 2026-12-18 · "SI 가 빠진 게 있나?"
**없다.** 본문이 부르는 그림 S1–S23 · 표 S1–S2 · 절 S1–S10 이 SI 24 쪽에 다 있다. Source Data 는 원본 xlsx 를 받아 끝까지 대조했다 — 4e · 4f 시트의 P / N 표지 바뀜은 원본에서도 같고, 5c · 6d 는 그림 축 너머 데이터가 더 있다 (§10-11).

### Q3 · 2026-12-18 · "양극 응력 +40 kPa · −30 kPa 를 우리 DEM 응력과 견줄 수 있나?"
**아니다.** 60 MPa 고정 틀에 넣은 6 mm 셀의 축 하중 변화다 — 틀 · 상대극 (LTO) · SE 이완이 다 섞인 셀 값이지 입자 응력이 아니다. 우리 DEM 은 연화 강성이라 고유변형 응력을 작게 낸다 (koerver2018 카드 [다른 카드]). 방향 (부호) 만 쓴다.

### Q4 · 2026-12-18 · "우리 단계 6 운전압에 '1 MPa' 나 '5 MPa' 를 넣어도 되나?"
**시나리오 꼬리표로만.** 1 MPa 는 이 논문 순환 조건이고, 5 MPa 는 양극 부호 효과가 사라지는 지점이다 [인쇄 p.6]. 이 값은 Li 금속 음극 · LIC | LPSC · 26 °C 의 것이라 우리 양극 복합층 계산의 검증값이 아니다. 우리 Heckel P_y 138 MPa 의 ≈1/140 [카드 산술] 이라 SE 소성 영역도 아니다.

### Q5 · 2026-12-18 · "양극 응력이 Li 공극을 만든다는 건 증명인가?"
**가설이다.** 저자 스스로 *"hypothesis"* (그림 5d) 라 부른다. 근거는 CCD 지도 · 고주파 저항 · Li 표면 높이 · 단면의 상관이고, 셀 안 국부 응력이나 Li 크리프와의 정량 연결은 없다. P · N 전극의 용량 차 (≈83 ↔ ≈110 mAh/g [판독]) 도 섞인다.

### Q6 · 2026-12-18 · "li2026 리뷰 카드의 Moradi 줄을 믿어도 되나?"
**두 군데 틀렸다.** L76 의 '003-LCO +≈40 kPa' 는 P-LCO 값이고 (003-LCO 는 ≈+95–111 kPa [판독]), '200 사이클 > 99 %' 는 본문 220 회 99 % 다. 남의 카드 (Batteries 2026 리뷰 · 10-13 작성) 라 고치지 않고 보고만 한다. 리뷰 본문 자체가 그렇게 적었는지는 리뷰 PDF 가 없어 [미확인]. (같은 성씨의 Mater. Chem. Front. 리뷰 카드 `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` 에는 이 값이 없다.)

### Q7 · 2026-12-18 · "0.5 MPa 에서 N-LCO 의 양극–SE 저항이 P-LCO 보다 큰 건 왜인가?"
**원문이 말하지 않는다.** 2 MPa 에서는 P > N (그림 4c) 인데 0.5 MPa 에서는 N > P (그림 4e) 로 뒤집힌다 [판독]. 저자는 고주파 저항 (Li 계면) 만 논의한다. N-CAT 가 충전에 수축해 양극–SE 접촉을 잃는 몫일 수 있다는 해석은 [추정] 이다.

### Q8 · 2026-12-18 · "우리 NMC 복합 양극도 N-CAT 인가?"
**부호는 같은 쪽일 수 있다.** 이 논문에서 복합 NMC (PC-622 · PC-811 · SC-811) 는 모두 충전에 음 응력이다 [판독 그림 2h · S6]. 그러나 SE (LIC 70 : 30 · 탄소 없음) · 틀 · 적재가 우리와 다르고, 양극–SE 계면에서는 수축이 오히려 접촉 상실 쪽 (koerver2017 · B1 liu2023) 이다 — '음극에 좋고 양극 계면에 나쁨' 의 맞교환을 같이 적는다 [카드 해석].

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-18)

- 서지: 본문 p.1 · 머리글 · SI 표지 — 제목 · 저자 · 권호 · DOI 일치 · 1저자 이름 Saeed Moradi.
- 표 S1 · 표 S2 값을 크롭에서 다시 읽음 (인쇄 그대로) · TC003 비 0.7/0.01 = 70 [카드 산술] 이 본문 '70 배' 와 맞음.
- 본문 응력 문장 (+40 · 5 · −30 KPa) ↔ 그림 2g 판독 ↔ Source Data 2g (원본 xlsx · 끝까지): P +35.9 · Z −5.8 ~ +3.1 · N −31.4 kPa · 충전 끝 8.12 · 7.55 · 8.78 h.
- 그림 3d 판독 ↔ Source Data 3d 시트 — 값 10 개 모두 같음.
- 그림 2h × 1.2 mAh/cm² ↔ S6 kPa 대조 (§3-4 · 일부 불일치).
- 그림 4c–f 판독 ↔ Source Data 4c–f (4c · 4d 값 같음 · 4e · 4f 표지 바뀜은 원본 xlsx 에서도 같음 · 그림과 본문은 일치).
- **원본 Source Data xlsx 전 시트 대조 (12-18 · `41467_2025_64358_MOESM3_ESM.xlsx` · 84 시트 · sha256 5d54fcdf…e7e6f)**: 1c (1 C 행 고침) · 1d · 1e · 1f · 2g · 2h · 3a–d (그림 3 캡션 순서 어긋남 발견 · 카드 3a / 3c 고침) · 4c–f · 5b · 5c (143 회까지) · 6a (판독 고침) · 6b (1.2 mA/cm²) · 6c · 6d (뒤 47 줄) · S6 · S9 · S10 · S15c · S17 · S18 · S19e–f · S20 · S22 · S23d. 4c · 4d · 5b · 6c · S17 · S18 · S23d 는 카드 값 그대로.
- S9 · S10 캡션 ↔ 그림 판독 (§10-3).
- S18 캡션 조성 ↔ 본문 방법 · 그림 6b 표지 ↔ 캡션 · 표 S2 ↔ 본문 순환 수 대조.
- SI 그림 S1–S23 · 표 S1–S2 전수 · 본문 인용 그림 번호 모두 SI 안에 있음.
- 근거 문단 크롭 19 장을 다시 열어 첫 줄 · 끝 줄 확인 · 이웃 줄 반쪽 지움 · 두 단 걸친 문단 셋 이어 붙임.
- Source Data 텍스트 (7.6 MB) · 원본 xlsx (22 MB) 는 저장소에 싣지 않음 (값만 뽑아 카드에 적음).
