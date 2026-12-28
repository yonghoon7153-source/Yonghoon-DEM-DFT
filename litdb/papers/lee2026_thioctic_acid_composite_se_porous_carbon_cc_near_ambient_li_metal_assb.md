<!-- digest 2026-12-21 · 듀엣 세션 (litdb-curator 절차 · 대피 가지 claude/evac-2026-12-16) · status N-197 · 정독 출력 batch_253
     본 카드 (깊이 · 절 꼴) = moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure (B2 · 같은 Nat. Commun. · 낮은 스택압 Li 금속 · Source Data 엑셀 대조).
     크롭 98 장 = 본문 그림 6 + SI 그림 41 + SI 표 6 (도구 53 · 표 6 장은 여백만 다듬음) + 식 25 장 (손 · 본문 식 (1)–(16) 16 장 + SI 식 (S1)–(S14) 9 장 · 여러 줄 식은 한 장) + 근거 문단 20 장 (손 · 본문 15 · SI 5 · 두 단에 걸친 문단 하나는 위 → 아래로 이어 붙임).
     원해상도로 본 것: 본문 그림 6 장 전부 · SI 그림 S12 · S16 · S21 · S28 · 표 S3 · 식 25 장 · 문단 20 장 전부. 나머지 SI 그림 · 표는 모음 그림 (칸 480 px) 으로 패널 · 축 · 캡션이 다 들어갔는지만 봤다 — 그 그림에서 값을 읽을 때는 Source Data 로 확인했다.
     Source Data (`H1_source_data.xlsx` · 81 시트 · 64.7 MB · 1저자가 4 조각으로 보낸 것을 이어 zip 시험 통과) 는 저장소에 싣지 않았다 — 카드 값 대조에만 썼다 (§원문 대조 기록).
     표지: [인쇄] = 원문에 적힌 값 · [SD] = Source Data 엑셀의 값 (그림 판독 대신) · [판독] = 그림 눈금에서 읽은 값 (Source Data 로 확인 못 한 것만) · [카드 산술] = 식을 밝힌 환산 · [카드 해석] = 원문이 말하지 않은 해석 · [미확인] = 원문 전수에 없음 · [다른 카드] = 다른 litdb 카드에서 옮김.
     우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만). -->

# Coupling electrolyte mechanical reinforcement and interfacial stress relaxation for near-ambient sulfide all-solid-state lithium metal batteries — Lee (Hyeongseok), Sung … Lee (Young Joo), Moon, Park (Soojin) (*Nat. Commun.* **2026** · Article in Press) · 열간 가압 중 제자리 중합한 티옥트산 (TA → poly(TA)) 을 Li₆PS₅Cl 에 5 wt% 넣고, Li 음극 집전체를 Ni 박 대신 다공 탄소 천 (PCM) 으로 바꿔 ≤0.3 MPa · 상온에서 NCM811 ‖ Li 전고체 셀을 돌린다

> slug `lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb` · DOI `10.1038/s41467-026-79393-w` · type `exp · 복합 고체전해질 (Li₆PS₅Cl + 제자리 중합 poly(thioctic acid)) · 다공 탄소 천 집전체 · Li 금속 대칭셀 CCD · 임계 면적 용량 (CAC) · 부피 구속 셀 하중 셀 압력 · operando XCT · 나노압입 · Li ‖ NCM811 코인셀 (≤0.3 MPa) + 2D 위상장 (Cahn–Hilliard) · 2D 선형 탄성 FEM (COMSOL) · XCT 형상 확산 FEM · 직렬 스프링 모형 · DEM 0 · DFT 0` · PDF `litdb/inbox/1. Coupling electrolyte mechanical reinforcement and interfacial stress relaxation for near-ambient sulfide all-solid-state lithium metal batteries.pdf` (본문 14 쪽 · Article in Press 판) + SI `litdb/inbox/1. Sup Coupling electrolyte mechanical reinforcement and interfacial stress relaxation for near-ambient sulfide all-solid-state lithium metal batteries.pdf` (62 쪽 · Note 1–4 · 그림 S1–S41 · 표 S1–S6 · 참고문헌 SI 1–53) + Source Data (엑셀 81 시트 · 저장소 밖) · digested `2026-12-21` · status 🟡 (메인 세션 대조 전) · N-197

> elements: Li, P, S, Cl, C, H, O, Ni, Co, Mn, Mg, Zr
> methods: exp — 볼밀 (200 rpm 4 h) · 냉간 150 MPa 3 min → 열간 80 °C · 500 MPa · 1 h · ¹³C{¹H} CP/MAS · ³¹P{¹H} HETCOR · ⁷Li · ³¹P MAS NMR · ⁷Li PFG NMR · S K-edge XANES · 단면 Raman · XPS · MALDI-TOF · EIS (50 MPa) · DC 분극 · LSV · 나노압입 (Hysitron PI-85 · 5000 µN) · 방사광 XCT (PLS-II 6C · 30 keV · 화소 1.3 µm) · 3D XRM (1.2 µm) · SEM/EDX · 부피 구속 셀 하중 셀 (GS load cell) · 코인셀 웨이브 스프링 압력 계산 · 계산 — COMSOL 6.2: 위상장 (Ginzburg–Landau + 이류 Cahn–Hilliard + Butler–Volmer 석출 속도) · 준정적 선형 탄성 (0.3 MPa) · XCT 형상 정상 확산 (굴곡도) · 직렬 스프링 (해석식)

> **저자**: Hyeongseok Lee (공동 1저자) · Jihun Sung (공동 1저자) · Seongsoo Park · Dokyung Kim · Sangwon Lee · Jae-Hong Lim · Kyungmok Ko · Daiwei Wang · Donghai Wang · **Young Joo Lee\*** · **Janghyuk Moon\*** · **Soojin Park\*** (교신) · POSTECH 화학과 · 배터리공학과 (GIFT) · 포항가속기연구소 · 중앙대 에너지시스템공학부 (Moon · COMSOL 계산) · 기초과학지원연구원 서울센터 (NMR) · 중앙대 화학과 · Southern Methodist University 기계공학과 · *Nat. Commun.* (Article in Press · 권 · 쪽 없음) · 접수 2026-01-22 · 승인 2026-10-15 · CC BY-NC-ND 4.0 [인쇄 p.1 · p.13 · p.14]
> **우리 그룹 아님** (외부 · POSTECH Soojin Park · 중앙대 Janghyuk Moon 연구실 · 2026-12-21 전수조사 표지 — 같은 교신의 `song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb` 와 같은 꼴).
> **이웃 카드 (링크만)**: [`kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode`](kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode.md) (다공 탄소 섬유 층 + operando 하중 셀 + 2D 위상장 · 같은 주제 · **반대 방향의 압력 결과** — §10-⑯) · [`tron2023_lpscl_ccd_ambient_pressure`](tron2023_lpscl_ccd_ambient_pressure.md) (참고 59 · 상압 CCD) · [`beutl2024_round_robin_coin_cell_sulfide_assb`](beutl2024_round_robin_coin_cell_sulfide_assb.md) (참고 52 · 코인셀 조립 단락) · [`ning2023_dendrite_initiation_propagation_li_ssb`](ning2023_dendrite_initiation_propagation_li_ssb.md) (참고 39) · [`porz2017_li_metal_penetration_inorganic_se`](porz2017_li_metal_penetration_inorganic_se.md) (참고 43 · 식 (1) 의 출처 가운데 하나) · [`kasemchainan2019_critical_stripping_current_dendrite_on_plating`](kasemchainan2019_critical_stripping_current_dendrite_on_plating.md) (참고 49) · [`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`](liao2025_interfacial_adhesion_li_plating_carbon_interlayer.md) (참고 10) · [`choi2025_silver_exsolution_argyrodite_anode_free`](choi2025_silver_exsolution_argyrodite_anode_free.md) (참고 53 · 그림 6g 비교점) · [`kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review`](kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review.md) (참고 2) · [`koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md) (참고 18) · [`liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination`](liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination.md) (참고 19) · [`dixit2022_isostatic_pressing_ssb_large_scale_manufacturing_review`](dixit2022_isostatic_pressing_ssb_large_scale_manufacturing_review.md) (참고 22) · [`larson2025_hot_pressing_argyrodite_low_stack_pressure_conductivity`](larson2025_hot_pressing_argyrodite_low_stack_pressure_conductivity.md) (SI 참고 21 · 열간 가압 경도 — §10-⑳) · [`masias2019_li_metal_elastic_plastic_creep_properties`](masias2019_li_metal_elastic_plastic_creep_properties.md) (Li 항복 ≈0.8 MPa · 인용 밖) · 경도 비교 (인용 밖): [`lee2025_heckel_argyrodite_powder_densification_nanoindentation`](lee2025_heckel_argyrodite_powder_densification_nanoindentation.md) · [`papakyriakou2021_mechanical_behavior_inorganic_li_solid_electrolytes_nanoindentation`](papakyriakou2021_mechanical_behavior_inorganic_li_solid_electrolytes_nanoindentation.md) · [`var2026_sulfide_se_mechanical_properties_local_indentation_pellet`](var2026_sulfide_se_mechanical_properties_local_indentation_pellet.md) · 같은 그룹 (Soojin Park) 같은 날 업로드 H2: `song2026_…` (MXene–Si–Ag 이중 씨앗 중간층 · N-198 · 다른 에이전트가 만드는 중 — 카드 이름 [미확인])
> **이 카드에서 실제로 본 그림**: 위 머리 주석 그대로. 그림 값은 거의 전부 Source Data 로 확인한 [SD] 이고, Source Data 가 없는 그림 (XCT · SEM 사진 · 개략도) 의 값만 [판독] 이다.

---

## 0. 결론 먼저 — 이 논문을 어디에 쓰나

황화물 Li 금속 전고체 셀을 **스택압 ≤0.3 MPa · 상온** 에서 돌리려고 저자들은 두 가지를 합친다 [인쇄 p.1–2]. ① **전해질 쪽**: 티옥트산 (TA · 고리 S–S 를 가진 분말 단량체) 을 Li₆PS₅Cl (3 µm · POSCO JK) 에 5 wt% 볼밀로 섞고 150 MPa 냉간 → **80 °C · 500 MPa · 1 h 열간 가압** 중 고리 열림 자기 중합 시켜 poly(TA) 를 만든다. NMR · XANES · Raman · XPS 로 poly(TA) 끝이 PS₄³⁻ 와 **공유 결합 (티오에스터 –C(=O)–PS₄²⁻ · C–S–S–P)** 을 만든다고 해석한다 [인쇄 p.3–4 · SI p.9–16]. 이온전도도는 2.67 → 1.71 mS/cm (5 % · 50 MPa 운전압) 로 내려가지만 [SD 그림 2e], Li ‖ Li 대칭셀 (13 MPa) 이 1 mA/cm² · 1 mAh/cm² 로 **>8000 h (데이터 8300 h)** 버티고 CCD 1.6 → 2.8 mA/cm² 로 오른다 [인쇄 p.4 · SD 그림 3a · 3b]. 나노압입으로는 열간 가압이 맨 LPSCl 을 **2.74 → 5.07 GPa** 로 굳히고 5 % TA 는 **2.61 → 1.78 GPa** 로 무르게 만든다 — 저자 결론은 "강성으로 막는 것이 아니라 응력 완화 (연성)" [인쇄 p.4 · SI p.23]. ② **집전체 쪽**: Ni 박 대신 다공 탄소 천 (PCM) 을 Li 뒤에 대면 0.3 MPa 대칭셀이 1000 h 단락 없이 돌고 (Ni 박은 46 h [SD]), 임계 면적 용량이 0.82 → 5.85 mAh/cm² 로 7 배 넘게 오른다 [인쇄 p.5 · SD 그림 4b]. 두 가지를 합친 Li ‖ NCM811 코인셀 (≈0.3 MPa · 25 °C) 은 1.4 mAh/cm² 0.3 C 300 회 78.8 %, **2.4 mAh/cm² 0.1 C 150 회 73.4 %** 를 낸다 [인쇄 p.8–9 · SD 그림 6d · 6e].

계산은 **위상장 · FEM 셋 + 해석식 하나** 이고 **DEM · DFT 는 없다** (§0-1). 위상장 (이류 Cahn–Hilliard) 은 입계 공극을 따라 Li 가 자라는 2D 그림 (poly(TA) 가 입계 교차점을 막으면 막힘) 이고, 역학 FEM 은 **0.3 MPa 외압의 2D 선형 탄성** — Li 금속에 소성 · 크리프가 없다 (§4-2). 저자가 Discussion 에서 "멱법칙 크리프 모델이 지배한다" 고 쓰지만 **그 크리프 식은 SI 식 (S7) 자리에 S6 이 다시 찍혀 빠져 있다** (§10-⑪).

우리에게 쓸모는 ① **LPSCl 나노압입 경도의 새 상단값** — 냉간 500 MPa 2.74 · 열간 (80 °C · 500 MPa) 5.07 GPa (5 mN · 최대 깊이 533–758 nm [SD S16a]) 는 정본의 LPSCl 경도 묶음 (0.55–1.87 GPa [다른 카드]) 보다 1.5–2.7 배 높다 → 묶음 범위가 0.55–5.07 GPa (9 배) 로 넓어진다. 우리 MPM σ_y (0.30 GPa) · DEM 대조에 쓸 '시편 상태 · 하중 · 깊이 칸' 을 꼭 같이 적어야 할 이유가 하나 더 생긴다 (§7-2) ② **열간 가압 (80 °C · 500 MPa · 1 h) 펠릿의 기하 밀도** — 표 S4 두께 (650 µm) 와 0.12 g · 12 mm 로 맨 LPSCl 1.63 g/cm³ [카드 산술] · 원문은 SI p.30 에서 LPSCl 밀도로 **1.64 g/cm³ 를 "known density" 로 인용 없이** 쓴다 → INDEX.md '1.64 출처 묶음' 의 한 줄 (판정 안 함 · §7-2) ③ **낮은 스택압 Li 금속에서 '집전체 쪽에 빈 곳을 두면 SE 로 가던 Li 가 뒤로 간다'** 는 실험 근거 (operando XCT 기공 · 하중 셀) — 단 하중 셀 압력이 PCM 쪽에서 **더 크게 출렁이고** (Source Data · §3-8), 우리 그룹 kang2026 (CNF 다공층 · 20 MPa) 은 ΔP 가 **줄었다** 고 보고해 방향이 반대다 (§10-⑯). **단 하나도 DEM 입력 수치가 아니다** — 모두 셀 · 펠릿 수준 실험값이다.

### 0-1. ★ DFT / DEM 분류 (사용자 요청 *"dft, dem 잘 분류해서 써줭"*)

| 분류 | 이 논문에 있는 것 | 우리 쪽 자리 | 판정 |
|---|---|---|---|
| **DFT · AIMD · MLIP** | **없음** — 공유 결합 해석은 NMR · XANES · Raman 피크 이동 · XPS 만 (계산 0) · 라만 이동은 조화 진동자 식 (S8) 로 '무거운 P 가 붙으면 S–S 진동수가 내려간다' 고 정성 설명 | — | `comparison_vs_ours.md` 에 행 없음 · §J 없음 |
| **SE 물성 (실험 · 우리 재료와 같은 LPSCl)** | σ_ion 2.67 (0 %) · 2.31 (3 %) · 1.71 (5 %) · 0.85 (10 %) mS/cm (80 °C 500 MPa 1 h · 50 MPa 운전압) [SD 그림 2e] · PFG D 입자 안 4.3×10⁻¹² · 입자 사이 9.9 / 9.7×10⁻¹³ m²/s [인쇄 그림 S12 안] · 전자전도도 (표 S4 · 그림 S23e — 두 곳이 100 배 어긋남 §10-⑧) · 나노압입 H · H/E (§3-5) | SE 축 · `comparison_vs_ours_DEM.md` §C 블록 · INDEX.md | ✅ 소환값 (우리 db 절대값과 섞지 않음) |
| **실험 (주)** | 대칭셀 사이클 · CCD · CPP · CAC · operando XCT · 부피 구속 셀 압력 · 코인셀 전지 · 스택압 0.17–0.50 MPa 계열 | 문헌 소환값 | ✅ |
| **연속체 계산 (부)** | ① 2D 위상장 (COMSOL · 이류 Cahn–Hilliard · ξ = 0 빈 곳 / 1 Li · 석출 속도 = Butler–Volmer) — 입계 공극을 따라 Li 침투 (그림 S21 · S24) ② 2D 준정적 선형 탄성 (0.3 MPa · Li · Ni · PCM · 그림 4d–e) ③ XCT 형상 3D 정상 확산 → 굴곡도 1.13 (표 S3) ④ 직렬 스프링 K_eff (그림 S28) — **물성 값 · 격자 · 경계 조건 대부분 [미확인]** | `comparison_vs_ours_DEM.md` §C 블록 (방법 · 한계만) | ⚠ **DEM · MPM 입력으로 쓰지 않는다** (§7-2) |
| **DEM · MPM · 입자 역학** | **없다** · DEM 한계 · 소성 계산 어려움에 대한 말도 없다 (정독 k · l = 말 없음) · 다만 'Li 를 선형 탄성으로 둔 FEM' 이 Li 항복 (≈0.8 MPa [다른 카드 masias2019]) 을 훨씬 넘는 107 MPa 를 낸다 (§10-⑫) | — (§I 블록 없음 — 점착 · G_c · W 값이 없음 · song2026 §I-41 · palmer2026 §I-42 와 다름 · 2026-12-21 전수조사) | 정독 k · l = 말 없음 |

### 0-2. ★ 고른 의도 대조

고른 의도 = 사용자 12-18 업로드 H1 (같은 메시지의 H2 = 같은 그룹 MXene–Si–Ag 중간층, 다른 에이전트) + 프로토콜의 DFT / DEM 나눠 쓰기 + *"본문 읽고 sup 같은거 누락됐다 싶으면 얘기해줘"* + Source Data 엑셀 (사용자가 4 조각으로 나눠 보냄 · *"이거 주고싶은데 지금 용량이 너무 커서"*) 로 그림 값을 확인해 [판독] 을 줄이는 일 (S8 후보 표 행 없음 · 사용자가 직접 올린 편).

| 의도의 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| 낮은 스택압 (≤0.3 MPa) 황화물 Li 금속 셀의 해법과 근거 | **채움** | 그림 4 · 6 · S26 · S36–S41 · 표 S5–S6 — 0.3 MPa 대칭셀 1000 h · 전지 300 / 150 회 · 0.17–0.50 MPa 계열 (그림 6f · S41) |
| SE 를 '역학적으로 보강' 한다는 주장의 실체 | **채움 (반전 있음)** | 경도는 오히려 내려간다 (5 % TA 열간 1.78 GPa · 맨 5.07) — 저자 결론도 "강성 아님 · 연성 · 응력 완화" [인쇄 p.4 · SI p.23] · 파괴 인성 · 탄성률 직접 측정 0 |
| 계면 응력 완화 (집전체) 의 증거 | **일부** | operando XCT 기공 비 1.042 → 1.027 → 1.034 [SD] · 하중 셀 압력 (그림 4f–g) · 2D FEM 그림 4d–e (재료 값 [미확인]) · SEM 단면 (S30) — 압력 결과는 해석이 갈린다 (§3-8 · §10-⑮ · ⑯) |
| DFT 내용을 가려 적는다 | **없음** | 계산 0 |
| DEM 내용을 가려 적는다 | **일부** | DEM 0 · 연속체 계산 4 종 (방법 · 한계만 · §4-2) · 제작압 (150 / 500 / 200 MPa) → 운전압 (13 / 0.3 MPa) · 펠릿 밀도 · 나노압입 (§7-2) |
| SI 누락 확인 | **채움 (파일 누락 없음)** | 본문이 부르는 그림 S1–S41 · 표 S1–S6 · Note 1–4 가 SI 62 쪽에 다 있다. ⚠ SI **안의** 빠진 것: 식 (S7) 자리에 S6 이 다시 찍혀 크리프 속도 식이 없다 (§10-⑪) · Source Data 시트 이름 'Figure 5f' 는 그림 5h 값 (§원문 대조 기록) |
| Source Data 로 그림 값 확인 | **채움** | 81 시트 가운데 본문 그림 2e · 3a–c · 4a–g · 5a · 5h · 6a–g · SI S10 · S11 · S12 · S16 · S22 · S23 · S26 · S28 · S29 · S33 · S36 · S38 · S40 · S41 을 셈으로 대조 (§원문 대조 기록) |

---

## 1. 한 줄 요약

열간 가압 중 제자리 중합한 poly(TA) (5 wt%) 가 Li₆PS₅Cl 입계 빈 곳을 판 조각으로 메워 Li 크리프 · 균열을 늦추고 (CCD 1.6 → 2.8 mA/cm² · 8000 h 넘는 대칭셀 · 대신 σ_ion 2.67 → 1.71 mS/cm), Li 뒤에 다공 탄소 천을 두어 석출 부피를 집전체 쪽으로 돌리면 ≈0.3 MPa · 상온 Li ‖ NCM811 셀이 2.4 mAh/cm² 로 150 회 73 % 간다 — 계산은 2D 위상장 · 2D 선형 탄성 FEM 으로 그림만 받친다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| H. Lee · J. Sung (공동 1) · S. Park · D. Kim · S. Lee · J.-H. Lim · K. Ko · D. Wang · D. Wang · **Y. J. Lee\*** · **J. Moon\*** · **S. Park\*** | *Nat. Commun.* 2026 (Article in Press · 접수 01-22 · 승인 10-15) | 10.1038/s41467-026-79393-w | Li₆PS₅Cl (3 µm · POSCO JK) + 티옥트산 (Sigma >98 %) · 비교 PEG400 · 왁스 · Li 박 100 µm (Honjo) · Ni 박 (20 µm · Wellcos) · PCM = 탄소 천 · 단결정 NCM811 (SMLAB) + 1 µm LPSCl + VGCF 70 : 28 : 2 + PTFE 3 % 건식 · Mg (10 µm) – LPSCl 1 : 3 (음극 쪽 10 mg) | 실험 (주) + 연속체 계산 (부 · 2D 위상장 · 2D 선형 탄성 · XCT 형상 확산 · 직렬 스프링) |

SI = Note 1 (PFG NMR 다상 맞춤) · Note 2 (코인셀 스프링 하중 → 스택압) · Note 3 (PCM 의 에너지 밀도 손해 계산) · Note 4 (멱법칙 크리프 · 배압) · 그림 S1–S41 · 표 S1 (Raman 띠) · S2 (EIS 맞춤) · S3 (굴곡도 계산 변수) · S4 (전자전도도) · S5 (문헌 비교) · S6 (네 조합 정리) · SI 참고문헌 53 개.

---

## 3. 핵심 수치 (★ 전부 쪽 · 그림 표지 병기)

### 3-1. 제조 · 셀 · 압력 (본문 방법 p.9–10)

| 무엇 | 값 | 위치 |
|---|---|---|
| TA–LPSCl 섞기 | LPSCl + TA 2 g · 55 mL ZrO₂ 단지 · 5 mm 8 개 + 10 mm 8 개 (볼 : 분말 15.5) · 200 rpm 4 h (50 분마다 10 분 쉼) · 손 섞기 10 분 | [인쇄 p.9] · `txt_p9_methods_ta_lpscl_hot_press_500mpa.png` |
| 펠릿 | 0.12 g · ⌀12 mm PEEK 몰드 · **150 MPa 3 min 냉간 → 80 °C · 500 MPa · 1 h 열간** (맨 LPSCl 도 같은 열간) · XCT 셀은 0.03 g · ⌀6 mm | [인쇄 p.9–10] · 그림 S2 (주머니 밀봉 펠릿 틀 + 히터 + 유압 프레스) |
| 중합도 | MALDI-TOF DP < 40 · 미반응 TA 정량 불가 (저자) | [인쇄 p.9] · 그림 S8 |
| 대칭셀 (가압) | Li 100 µm 양면 · 볼트 틀 · **13 MPa** · 1 mA/cm² · 1 mAh/cm² · 25 ± 2 °C · CCD 는 1 mAh/cm² 고정 · 전류 0.1 mA/cm² 씩 [SD 그림 3b: 0.1–3.2 mA/cm²] | [인쇄 p.10] |
| 대칭셀 (코인) | 펠릿 (두께 ≈700 µm) + Li + 집전체 → 몰드에서 꺼내 CR2032 · **≈0.3 MPa** (웨이브 스프링 계산 · 참고 34 · 46 · 52 · 58 · 59) · 0.2 mA/cm² · 0.2 mAh/cm² | [인쇄 p.10] · `txt_p9_coin_cell_0p3mpa_700um.png` · SI Note 2 |
| 'ideal contact' 대칭셀 | Li 를 **50 MPa** 로 눌러 붙인 뒤 0.3 MPa 운전 (그림 4a) | [인쇄 p.5] · `txt_p5_50mpa_attach_0p3mpa_intrusion.png` |
| 전지 | 펠릿 0.12 g 150 MPa → 건식 양극 (1.0 / 1.4 / 2.4 mAh/cm² · 2.4 는 ≈70 µm) + 음극 쪽 Mg–LPSCl 10 mg → 80 °C 500 MPa 1 h → Li 100 µm + PCM 을 **200 MPa** 로 붙임 → CR2032 ≈0.3 MPa · 2.50–4.25 V · 1 C = 200 mAh/g · 25 ± 1 °C | [인쇄 p.10] |
| 재현성 | 구성마다 독립 셀 >5 개 · 그림은 "평균 또는 평균보다 조금 나은" 대표 셀 | [인쇄 p.10] |
| 스택압 계열 | 스페이서 Y = 1.3 / 1.0 / 0.8 / 0.6 mm → 56.2 / 35.5 / 21.7 / 19.7 N → **0.50 / 0.31 / 0.19 / 0.17 MPa** (⌀12 mm) — Y = 0.6 은 원문 식으로 7.9 N · 0.070 MPa [카드 산술 §10-③] | [인쇄 SI p.2] · `eq_S2_S3.png` · `txt_si2_note2_spacer_loads.png` |
| 측정 운전압 | σ_ion · 전자전도도 = **50 MPa** (장비 한계 · 저자) · LSV = 13 MPa · 부피 구속 셀 처음 ≈0.43 MPa (캡션) | [인쇄 p.10 · SI p.31] |

### 3-2. poly(TA) ↔ LPSCl 화학 (그림 2a–d · S3–S10 · 표 S1)

- **NMR** (분석은 '선명하게 보려고' **10 % TA** 시료 [인쇄 p.10]): ¹³C 카복실 C1 183 ppm → 4 ppm 아래쪽 (C1′ · 티오에스터) · C6 62 ppm → 4 ppm 위쪽 (C6′ · 고리 열림 S–S 교환) [인쇄 p.3] · ³¹P{¹H} HETCOR 에서 LPSCl ³¹P 와 고분자 ¹H (C2′/C6′/C8′ · C3′/C5′/C7′) 상관 [인쇄 p.3 · 그림 2c] · ³¹P MAS 83 ppm (PS₄³⁻) 그대로 [인쇄 p.4] · ³¹P{¹H} CP 세기: 왁스 + LPSCl < 냉간 TA + LPSCl < 열간 poly(TA) + LPSCl [인쇄 SI p.13] · ⁷Li MAS: 맨 LPSCl · PEG + LPSCl 은 열간 뒤 Li₂S · Li₃PS₄ · LiCl 흔적, 5 % TA 는 변화 거의 없음 [인쇄 p.4 · 그림 S6].
- **S K-edge XANES**: ≈2477 eV PS₄ 띠가 냉간 TA 섞음에서 청색 이동 (–COOH 의 양성자화 · 분극) → 열간 poly(TA) 에서 원래 자리 쪽으로 돌아옴 = "공유 결합" 해석 [인쇄 p.3 · SI p.9].
- **단면 Raman** (LPSCl 냉간 위에 TA 올려 열처리 · 영역 1–4): ν₁ 426 → 422 cm⁻¹ (LPSCl 쪽 계면) · ν₄ 상대 세기 증가 (PS₄ 비대칭) · S–S 508 → 503 cm⁻¹ (고분자 쪽 계면) · 1600–1800 cm⁻¹ 청색 이동 [인쇄 SI p.10–11 · 표 S1].
- **XPS** (10 % TA): S 2p 163.5 eV (–Sx– / C–S) · P 2p 133.7 eV (P–Sx · 산화 없음) [인쇄 p.4] · 봉우리 면적 (%) — LixP 냉간 1.61 / 2.35 → 열간 6.21 / 3.91 (LPSCl / TA+LPSCl) · Li₂S 5.71 / 13.64 → 16.02 / 10.00 · P–Sx/C–S–P 5.85 / 5.10 → 4.88 / 13.98 · (P–)Sx/C–S(–P) 3.59 / 5.46 → 3.53 / 13.27 [SD S10a–d]. ⚠ 냉간 TA+LPSCl 의 Li₂S 몫 (13.64 %) 이 냉간 맨 LPSCl (5.71 %) 의 2.4 배 [카드 산술] — 본문 "부반응 적음" 은 **열간 뒤 비교** (16.02 ↔ 10.00) 만 말한다.

### 3-3. 이온 · 전자 수송 (그림 2e · S11 · S12 · S22 · S23 · 표 S2–S4)

| 양 | 0 % | 3 % | 5 % | 10 % | 위치 |
|---|---|---|---|---|---|
| σ_ion (mS/cm · 50 MPa 운전압) | **2.67** | 2.31 | **1.71** | 0.85 | [SD 그림 2e · 인쇄 그림 2e] |
| 평균 Li 확산 계수 (그림 2e 오른 축 · 단위 'pm² s⁻¹' 라 적힘) | 2.4 | 2.5 | 2.5 | 2.4 | [SD] — 단위는 10⁻¹² m² s⁻¹ (= µm² s⁻¹) 로 읽어야 그림 S12 의 D 와 맞는다 (§10-⑨) |
| EIS R1 (Ω) | 24.11 | 29.57 | 39.62 | 75.62 | [인쇄 표 S2] |
| PFG 두 성분 | D_in-grain 4.3×10⁻¹² · D_across-grain 9.9×10⁻¹³ (0 %) / 9.7×10⁻¹³ m²/s (10 %) | | | | [인쇄 그림 S12b–c 안] |

- 저자 해석: PFG (µm 규모) 는 거의 같고 EIS (cm 규모) 만 내려간다 → poly(TA) 는 입자 안 수송을 건드리지 않고 거시 경로만 늘린다 [인쇄 SI p.2].
- 굴곡도: XCT (화소 1.3 µm) 형상 위 정상 확산 FEM → **τ = 1.13** (ε = 0.96204 · D_eff 8.5123×10⁻⁷ m²/s · L 0.0112 m · c_i 1000 · c_out 0.076126 mol/m³ · N 0.075997 mol/(m² s)) [인쇄 표 S3] · 식 (S10) τ = (D/D_eff)·ε 에 넣으면 고유 D = 1.0×10⁻⁶ m²/s [카드 산술 · 원문에 D 값 없음] · 전도도 기반 식 (S11): (2.67/1.71) × 0.942 ≈ 1.47 (+47 %) ↔ XCT +13 % [인쇄 SI p.30] — 까닭 셋: 계면 고정이 Li 이동도를 줄임 · XCT 1.3 µm 해상도가 작은 poly(TA) 를 놓침 · 50 MPa 운전압이 σ 를 깎음 [인쇄 SI p.30–31] · ε 0.942 = LPSCl 1.64 · TA 1.4 g/cm³ 로 계산한 부피분율 [카드 산술: (0.95/1.64)/(0.95/1.64 + 0.05/1.4) = 0.942] · ⚠ 같은 시료의 ε 가 표 S3 (0.962) 와 본문 (0.942) 둘이다.
- 전자전도도 (DC 분극 0.2–0.5 V 3 h · 50 MPa): 표 S4 = **5.22×10⁻¹⁰** (맨 · 650 µm) · 5.87×10⁻¹⁰ (5 % · 625 µm) · 1.23×10⁻¹⁰ S/cm (5 % 열간 섞음 · 602 µm) ↔ 그림 S23e Source Data = **52.2 · 58.7 · 12.3 nS/cm** (= 5.22×10⁻⁸ …) — **100 배 어긋남** · 표의 기울기 · 두께 · ⌀12 mm 로 다시 셈 = 1.74 · 1.96 · 0.41×10⁻¹⁰ S/cm [카드 산술] (표는 면적 0.377 cm² 로 나눈 값과 맞는다 — ⌀12 mm 면적 1.131 cm² 의 1/3) (§10-⑧). 세 값 모두 상대 순서 (5 % ≈ 맨 > 열간 섞음 · −76.5 %) 는 같다.

### 3-4. Li 금속 대칭셀 · CCD · CPP (그림 3 · S13–S15)

| 양 | 맨 LPSCl (열간) | 5 % TA (열간) | 위치 |
|---|---|---|---|
| 1 mA/cm² · 1 mAh/cm² · 13 MPa 사이클 | 14 회 뒤 연한 단락 → 단단한 단락 (데이터 100 h) | **>8000 h** (데이터 8300 h · 전압 폭 ±0.10 V 까지 서서히 커짐) | [인쇄 p.4 · SD 그림 3a] |
| CCD (1 mAh/cm² · 13 MPa) | **1.6** mA/cm² | **2.8** mA/cm² (1.75 배 [카드 산술] · 본문 "nearly twice" · SI "≈75 %") | [인쇄 p.4 · 그림 3b · SI p.22] |
| 임계 전류에서의 분극 | 38.94 mV (거의 다 옴 저항) | 137.9 mV = 옴 110 + 석출 27.9 | [SD 그림 3c] |
| CPP (임계 석출 분극) | ≈0 | **27.9 mV** → 식 (1) **σ₀,max ≈ 207 MPa** | [인쇄 p.4] · `eq_1.png` · `txt_p4_cpp_27p9mv_207mpa.png` |
| 냉간 펠릿 CCD | 0.4 | 0.5 mA/cm² | [인쇄 SI p.22 · 그림 S15] |
| 3 % · 10 % TA | 3 % = 단락 (데이터 184.9 h [SD S13a]) · 10 % = 큰 분극 뒤 단락 (데이터 598.9 h [SD S13b]) | | [인쇄 p.4 · SI p.20] |
| 5 % PEG | 첫 사이클도 못 끝냄 (데이터 14.8 h) | | [인쇄 p.4 · 그림 S14 · SD S14] |

- 검산: σ₀ = F·ΔΦ/V_m — V_m(Li) = 6.941/0.534 = 13.0 cm³/mol → 0.0279 V × 96485 / 13.0×10⁻⁶ = **207 MPa** ✓ [카드 산술]. 옴 분극 검산: 5 % TA 2.8 mA/cm² × L/σ = 110 mV → L = 0.067 cm (≈670 µm · 펠릿 두께와 맞음) · 맨 1.6 mA/cm² 면 같은 L 로 40 mV ≈ 38.94 ✓ [카드 산술].
- ⚠ 원문 비교 문장 *"conventional sulfide-based solid electrolytes are reported to withstand only a few MPa"* (참고 41 · Tu 2020) — 207 MPa 는 **분극에서 거꾸로 셈한 이론 상한** 이지 잰 응력이 아니다 (§10-②).

### 3-5. 역학 — 나노압입 (그림 S16 · S17 · 본문 p.4)

| 시료 (500 MPa) | H (GPa) ± SE | H/E ± SE | E = H/(H/E) [카드 산술] |
|---|---|---|---|
| LPSCl 냉간 (3 min) | **2.74** ± 0.31 | 0.0734 ± 0.0025 | 37.4 GPa |
| LPSCl 열간 (80 °C · 1 h) | **5.07** ± 0.79 | 0.0945 ± 0.0076 | 53.6 GPa |
| 5 % TA 냉간 | 2.61 ± 0.29 | 0.0666 ± 0.0036 | 39.2 GPa |
| 5 % TA 열간 | **1.78** ± 0.21 | 0.0562 ± 0.0033 | 31.7 GPa |

[SD S16b · S16c · 인쇄 SI p.23] — Hysitron PI-85 (SEM 안 · Ar) · 사다리꼴 부하 5 s 부하 → 5000 µN 2 s 유지 → 5 s 제하 · 세 곳 · 대표 곡선 최대 하중 4920–4932 µN · 최대 깊이 688 (LPSCl 냉간) · 533 (열간) · 664 (TA 냉간) · 758 nm (TA 열간) · 제하 뒤 깊이 572 · 398 · 543 · 637 nm → 탄성 회복 몫 17 · 25 · 18 · 16 % [SD S16a · 카드 산술] · E 가 감소 탄성률인지 시편 탄성률인지 [미확인].
- 저자 해석: 맨 LPSCl 은 열간 치밀화로 +85 % 경화 · H/E ↑ (취성) · 5 % TA 는 연화 · H/E ↓ (연성) → *"poly(TA) promotes mechanical stress relaxation rather than reinforcement through increased stiffness"* [인쇄 p.4] · `txt_p4_nanoindent_relaxation_not_stiffness.png` · `txt_si23_hardness_h_over_e.png`.
- ⚠ 저자는 'H/E = plasticity index · 클수록 취성' 으로 쓴다 — 문헌에서 H/E 는 탄성 회복 몫 · 마모 저항 지표로도 쓰여 해석 방향은 저자 주장 [카드 해석].
- 다른 카드와 대조 (§10-⑳): LPSCl 경도 정본 묶음 0.55–1.87 GPa [다른 카드 · comparison_vs_ours_DEM §A] 보다 이 논문 냉간 2.74 · 열간 5.07 이 높다. 열간 가압 경화도 larson2025 (냉간 0.72 → 150 °C 열간 0.78 GPa · 100 mN [다른 카드]) 의 +8 % 와 달리 +85 %.

### 3-6. XCT · 단면 (그림 3d–e · S17–S20 · S39)

- 맨 LPSCl: 0.5 mAh/cm² · 1 mA/cm² 3 사이클 뒤 Li 쪽 가까이 균열 (Li 침투) [인쇄 p.4 · 그림 3d · S18 3D 분할] · 5 % TA: 균열 안 보임 · Li | SE 계면 형태 변화만 (S19c 붉은 화살표) · poly(TA) = 판 조각이 **수직으로 늘어선** 노란 덩어리 [인쇄 p.4–5 · 그림 S20 · S17 EDX C 띠].
- 보인 원의 지름 ≈2.8 mm [판독 두 번 — 그림 3d 2.79 · 그림 5b 2.86 mm (눈금 막대 1 mm 기준)] = XCT 시야 높이 2.8 mm [인쇄 p.11] 와 같다 → 원 테두리는 ⌀6 mm 펠릿 가장자리가 아니라 **재구성 영역** 으로 읽는다 [카드 해석] — 그림 속 '가장자리 균열' 을 펠릿 모서리 균열로 읽지 않는다.
- 전지 해체 XRM (맨 + PCM · 30 회 뒤): SE 균열 · 계면 공극 (벌어짐) [인쇄 SI 그림 S39].

### 3-7. 계산 — 위상장 · 역학 FEM · 확산 FEM · 스프링 (그림 4d–e · S21 · S22 · S24 · S28 · 방법 p.11–12)

- **위상장** (그림 S21 · S24): 2D 다각 입자 (≈8 × 8) 사이 입계 = 빈 곳 · 아래 (Li 쪽) 에서 Li (ξ → 1) 가 입계를 따라 1200 → 2400 → 3600 s 에 걸쳐 위로 침투 (맨) · poly(TA) 가 입계 교차점에 있으면 그 갈래가 막힘 ('shielded') · TA 가 모자라면 막지 못한 길로 침투 [인쇄 SI p.29 · p.34].
- **역학 FEM** (그림 4d–e): 2D 폭 15 µm · SE / Li / 집전체 세 층 · 0.3 MPa 외압 · Li|Ni 계면 von Mises **0.215–0.314 MPa (평균 0.268)** · Li|PCM 계면 **0.025–107.2 MPa (평균 2.66 · 441 점 가운데 197 점이 0.5 MPa 넘음)** [SD 그림 4d · 4e · 카드 산술] — 그림 4e 는 세로축을 0.5 MPa 에서 잘라 그 봉우리가 안 보인다 (§10-⑫).
- **확산 FEM** (그림 S22 · 표 S3): XCT 에서 가져온 3D 형상 · 0–60 s 출구 농도 · 평균 흐름 포화 → τ 1.13 (§3-3).
- **직렬 스프링** (그림 S28 · 식 S12–S14): 1/K_eff = Σ1/K_i · K = EA/t · E 가정 NCM 140 (복합 90) · SE 30 · Li 8 · 탄소 300 GPa (Li/C 기공 ≈10 %) · 지그 뺌 → K_eff (V_C : V_Li = 1 : 2) **4.65** ↔ 순수 Li **2.26 GN/m** [인쇄 그림 S28c 안 글] = 2.06 배 [카드 산술] → "그림 4f · 4g 의 두 배 압력 변화를 정량 설명" [인쇄 SI p.39] · 두께 · 면적 [미확인].

### 3-8. PCM 집전체 — CAC · 부피 구속 압력 · 부피 변화 (그림 4a–c · 4f–g · S26–S29)

| 양 | Ni 박 | PCM | 위치 |
|---|---|---|---|
| 0.3 MPa 대칭셀 (5 % TA · 0.2 mA/cm² · 0.2 mAh/cm²) | 단락 (데이터 46.3 h) | **1000 h** 단락 없음 · 전압 폭 ±0.011 V | [인쇄 p.5 · SD 그림 4a] |
| CAC (0.2 mA/cm² · 0.3 MPa · 5 % TA) | **0.82** mAh/cm² (최저 −0.0679 V) | **5.85** (최저 −0.5096 V) | [인쇄 p.5 · SD 그림 4b] |
| '이론 최대 정수압' (그림 4c) | 502.93 MPa | **4086.42 MPa** | [SD 그림 4c] |
| 맨 LPSCl + PCM CAC | — | 2.25 mAh/cm² (−0.053 V) | [인쇄 SI p.36 · SD S26b] |

- 검산 (§10-①): 그림 4c Ni 값은 전체 −0.0679 V × F / 13.0 cm³/mol = 504 MPa ≈ 502.93 ✓ · PCM 값은 −0.5096 V 로 같은 V_m 이면 **3782 MPa** (원문 4086 = V_m 12.03 cm³/mol 이거나 ΔΦ 0.551 V 여야 맞음) [카드 산술] · 두 값 모두 옴 분극을 빼지 않았다 (그림 3c 의 CPP 정의와 다름) [카드 산술: 0.2 mA/cm² × 0.067 cm / 1.71 mS/cm ≈ 8 mV].
- **부피 구속 셀 압력** (Li ‖ NCM811 · 0.1 C · 1.4 mAh/cm² · 5 % TA · 캡션 "0.43 MPa"): 하중 셀 값은 **0.0434 MPa 계단** 으로만 바뀐다 (분해능) [SD · 카드 산술]. 10 h 창 평균 — Ni 박 0.435 → 0.55–0.64 MPa (110 h 동안 ≈+0.2 MPa 누적) · 사이클 폭 0.17–0.26 MPa · PCM 0.39 → 0.26–0.42 MPa (마지막 0.30 MPa · **처음보다 낮게 끝남**) · 사이클 폭 0.22–0.43 MPa [SD 그림 4f · 4g · 카드 산술]. 본문: Ni 는 비가역 누적 · PCM 은 *"gradual decrease and eventual stabilization … near the initially applied stack pressure"* [인쇄 p.7] — 끝값 0.30 은 처음 ≈0.43–0.48 의 63–70 % [카드 산술].
- 두께 게이지 부피 변화 (첫 사이클 · ×10⁸ µm³ mAh⁻¹): Ni 충전 8.588 · 방전 0.026 ↔ PCM 충전 7.737 · 방전 −2.029 [SD S28a] · 참고: Li 금속 석출 부피 = V_m/F = 13.0 cm³/mol ÷ 26.8 Ah/mol = **4.85×10⁸ µm³/mAh** [카드 산술] → 측정 충전 팽창은 그 1.77 (Ni) · 1.60 (PCM) 배 [카드 산술 · 양극 수축 · 공극 · 측정 오차가 섞인 셀 두께 값].
- 평균 전압 (S29c) · IR 강하 (S29d): Ni 0.054 → 0.092 V · PCM 0.040 → 0.056 V (0–5 회) [SD].

### 3-9. operando XCT — PCM 기공 (그림 5 · S31–S35)

- 1 mA/cm² · 0.5 mAh/cm² · 최소 압력 (볼트 틀 · 값 [미확인]) · 상태 1 → 2 (석출) → 3 (벗김) [인쇄 p.7 · 그림 5a].
- Li | SE 계면: 형태 변화 거의 없음 (작업 · 상대 쪽 모두) [인쇄 p.7 · 그림 5b–d · S32].
- **기공 부피 비 (작업 / 상대)**: 1.042 → 1.027 → 1.034 [SD 'Figure 5f' 시트 = 그림 5h] = −1.5 % · +0.7 % [카드 산술] · 2D 분할 기공 면적 분율 8.118 → 7.327 → 9.504 % [SD S33c].
- 기공에 Li 가 찼다 · 다시 비었다 (3D 분할 S34 · S35) [인쇄 p.7 · SI p.45].

### 3-10. Li ‖ NCM811 전지 (그림 6 · S36–S41 · 표 S5)

| 조건 | 결과 | 위치 |
|---|---|---|
| 속도 (0.3 MPa · 면적 용량 [미확인] — 캡션 · 본문에 없음) | 0.1 C 180.1 · 0.2 C 164.4 · 0.3 C 153.5 · 0.5 C 131.4 · 0.75 C 110.9 · 1 C 94.8 → 0.3 C 로 돌아와 **152.4** mAh/g · 101 회 144.1 | [SD 그림 6b · 인쇄 p.7] |
| 1.4 mAh/cm² · 0.3 C · 0.3 MPa | 5 % TA: 1 회 159.6 mAh/g (CE 69.2 %) → 300 회 125.8 = **78.85 %** (본문 78.8 · 그림 78.84) · 맨: 9 회에 단락 | [SD 그림 6d · 인쇄 p.8–9] |
| 맨 전해질 재현 | 다섯 셀 (a–e) 가운데 거의 다 첫 회 단락 · S36f 셀 C 는 0.2–0.4 mAh/g · D 66–70 · E 103–117 (= 그림 6d 의 맨) | [SD S36f · 인쇄 p.9 · SI p.47] |
| **2.4 mAh/cm² · 0.24 mA/cm² (0.1 C) · 0.3 MPa** | 1 회 2.064 mAh/cm² (CE 76 %) → 150 회 1.514 = **73.37 %** · 데이터는 161 회까지 (161 회 71.4 %) | [SD 그림 6e · 인쇄 p.9] |
| 55 °C · 0.3 MPa · 1.25 mA/cm² (0.5 C · 2.5 mAh/cm²) | 2 회 115.7 · 3 회 117.9 · 50 회 112.86 mAh/g — 본문 "초기 115.7 의 95.7 %" = **3 회 기준** (2 회 기준이면 97.5 %) [카드 산술 §10-⑤] | [SD S40b · 인쇄 p.9] |
| 스택압 계열 (2.4 mAh/cm² · 0.24 mA/cm² · 100 회) | 0.17 MPa 73.1 % · 0.19 80.4 · 0.31 82.3 (그림 표지 82.4) · 0.50 88.1 % | [SD 그림 6f · S41] — 0.17 만 **최대 용량 (158.3) 기준** · 나머지는 1 회 기준 (0.17 을 1 회 기준으로 하면 86.0 %) [카드 산술 §10-④] |
| 문헌 비교 (그림 6g · 표 S5) | 이 연구 0.31 MPa 160 회 · 0.17 MPa 100 회 | [SD 그림 6g · 표 S5] — 문헌 점 두 곳이 그림 ↔ 표에서 다름 (§10-⑦) |
| 맨 + PCM 실패 기전 (S38) | 1–17 회 CE ≈96–99 % → 18 회부터 54–91 % (연한 단락) · DRT R1 (입계) ↓ · R3 (음극 전하 이동) ↑ → Stage I Li 크리프 · 벌어짐 · Stage II 연한 단락 | [SD S38a · 인쇄 SI p.49–50] |
| 산화 안정성 | 5 % TA 산화 전류가 맨보다 조금 큼 (poly(TA) S–S) · 환원 쪽 차 없음 | [인쇄 SI p.48 · 그림 S37] |

### 3-11. 결과 — 본문 절별 상세 (원문 순서)

1. **서론 (p.1–2)** — 실용 Li 이온 셀은 <1 MPa 에서 돈다 (참고 5–7) · 낮은 압력 연구는 벗김 접촉 유지에 치중 · NCM 처럼 충전 = Li 석출로 시작하는 셀에서 낮은 압력 석출은 풀리지 않았다 · 대부분 LTO 같은 무변형 음극이나 ≈1 mAh/cm² 로 피했다 · 등방 가압 (참고 22 · 23) 은 자동화 · 비용 부담 → 2 mAh/cm² 넘는 근상압 셀이 과제 [인쇄 p.1–2].
2. **TA 개질 SE (p.2–4)** — 제자리 중합 (분말 단량체라 건식 섞기 가능 · 촉매 없음) · 공유 결합 근거 (NMR · XANES · Raman · XPS) · PEG 는 Li⁺ 용매화로 LPSCl 을 깨는 '강한 상호작용' 대조군 [인쇄 p.3–4].
3. **부반응 · 수송 (p.4)** — 열간 가압 중 맨 LPSCl 의 분해 (Li₂S · LixP) 를 TA 가 줄인다는 해석 · σ_ion 소폭 감소 · D 같음 [인쇄 p.4].
4. **대칭셀 · CCD · CPP · 나노압입 (p.4)** — 8000 h · 2.8 mA/cm² · 27.9 mV → 207 MPa · "정수압 내성이 균열 저항의 서술자" [인쇄 p.4].
5. **XCT · 위상장 (p.4–5)** — 맨: 입자 접촉이 끊겨 균열 → Li 침투 · 5 %: 균열 없음 · 판 조각 poly(TA) 가 입계 빈 곳의 유기 채움재 → 입계를 국소 절연 (전자전도도는 그대로) · 충분한 함량에서만 [인쇄 p.4–5] · `txt_p4_phase_field_flake_insulation.png`.
6. **근상압 셀 (p.5–7)** — 50 MPa 로 붙인 '이상 접촉' Li 도 0.3 MPa 에서 Ni 박이면 크리프 · 단락 → PCM 이면 1000 h · CAC 7 배 · FEM (그림 4d–e) · 부피 구속 압력 (그림 4f–g) · 전압 잡음 (S29) · SEM 단면 (S30: Ni = 거친 계면 · 틈 · PCM = 평평) [인쇄 p.5–7] · `txt_p6_fem_ni_vs_pcm_stress.png` · `txt_p6_operando_pressure_ni_buildup.png` · `txt_p7_pcm_pressure_returns.png`.
7. **operando XCT (p.7)** — PCM 기공이 석출 때 차고 벗김 때 비는 가역 사용 [인쇄 p.7].
8. **전지 (p.7–9)** — 속도 · dQ/dV (H1+M · M · M+H2 · H2+H3 봉우리 · 맨은 흐림 — 두 전극 셀이라 Li 쪽 분극 차이로 읽음) · 300 회 · 2.4 mAh/cm² · 55 °C · 스택압 계열 · 문헌 비교 [인쇄 p.7–9] · `txt_p9_fullcell_retention_pressure_series.png`.
9. **고찰 (p.9)** — 네 조합 (표 S6): 맨 + 평판 = 덴드라이트 · TA + 평판 = 벌어짐 · 불안정 계면 · 맨 + PCM = 기공 쪽 일부 성장 + 미세 균열 (양방향 성장) · TA + PCM = 안정 · 배압 σ_back (빈 곳에서 0) · 이동 경화 (참고 57) [인쇄 p.9 · SI p.4–5] · `txt_p9_discussion_creep_back_stress.png` · `txt_si4_back_stress_kinematic_hardening.png`.
10. **SI Note 3 (PCM 에너지 밀도 손해)** — 흑연 기준 319 Wh/kg · 820 Wh/L (단일 적층) · 평판 Li 20 µm + SUS 10 µm 445 · 1088 · Li@PCM 60 µm (Li 20 + PCM 40 · 기공 50 % 가정) 406 · 881 (평판 Li 대비 −9 % · −19 %) · SUS 빼면 492 · 925 [인쇄 SI p.3–4] — **이 논문 셀의 PCM 실제 두께 · 기공률 [미확인]** (계산은 가정값).

---

## 4. 방법 ★ (본문 p.9–12 · SI)

### 4-1. 실험

- 제조 · 셀은 §3-1 · 측정 장비는 머리 methods 줄 · NMR 은 10 % TA 시료 · XPS 도 10 % TA (방법 p.11) · XANES 는 5 % [인쇄 p.10–11].
- 이온전도도 식 (2) σ = L/(R_b S) · 50 MPa · SUS · EIS 1 MHz–100 mHz · 10 점/decade · 세 번 · DRT (DRTtools · 가우스 정칙화 λ 0.005) [인쇄 p.10] · `eq_2.png`.
- PFG: 자극 에코 · g 1.5–28 T/m 32 단계 · δ 1–2.5 ms · Δ 40–100 ms · 식 (3) Stejskal–Tanner [인쇄 p.10] · `eq_3.png` · 다상 맞춤 식 (S1) `eq_S1.png`.
- 하중 셀: 볼트 (토크 나사) 로 누른 부피 구속 셀 + GS load cell (그림 S27) · 이완 처리 · 평활 · 하중 셀 분해능 [미확인] (Source Data 계단 0.0434 MPa 로 보아 그쯤 [카드 산술]).

### 4-2. 계산 (★ 차원 · 물성 · 격자 · 비용)

| 모델 | 식 · 내용 | 차원 · 형상 | 입력 값 | 검증 |
|---|---|---|---|---|
| 위상장 (COMSOL 6.2) | 식 (4) F = ∫(½ε²\|∇ξ\|² + f(ξ))dV · (5) f = λ/(4ε²)(ξ² − 1)² · (6) λ = 3σε/(2√2) · (7) ∂ξ/∂t + u·∇ξ = ∇·γ∇G · (8) G = λ[−∇²ξ + ξ(ξ² − 1)/ε²] · (9) γ = χε² · (10) χ = U h_max/(3√2 σε) · (11) U = J M_Li/(ρ_Li F) · (12) Butler–Volmer [인쇄 p.11–12] · `eq_4.png`–`eq_12.png` · `txt_p11_fem_comsol_phase_field_intro.png` | 2D (그림 S21 · S24 그림으로) · 입자 ≈8 × 8 다각형 [판독] · 크기 [미확인] | **σ · ε · h_max · J₀ · α · η · u 모두 [미확인]** | 실험과 숫자 대조 0 (그림 비교만) |
| 역학 FEM | 식 (13) σ_ij,j = 0 · (14) Hooke · (15) 등방 Lamé · (16) 작은 변형 · 0.3 MPa 외압 [인쇄 p.12] · `eq_13.png`–`eq_16.png` · `txt_p12_linear_elastic_0p3mpa.png` | 2D · 폭 15 µm [SD] · SE (입계 있음) / Li / 집전체 | **E · ν (Li · Ni · PCM · SE) · 경계 조건 · 격자 · Li 석출 변형을 어떻게 넣었는지 [미확인]** — SI 그림 S28 의 E (SE 30 · Li 8 · C 300 GPa) 가 같은 값인지도 [미확인] | 없음 |
| 확산 FEM | 식 (S9) D_eff = N L/(c_i − c_out) · (S10) τ = (D/D_eff)ε [인쇄 SI p.30] · `eq_S9_S11.png` | 3D · XCT 형상 (5 % TA) | 표 S3 (§3-3) · D = 1.0×10⁻⁶ m²/s [카드 산술 역산] | 전도도 기반 τ 와 13 ↔ 47 % 차 (저자가 까닭 셋을 듦) |
| 직렬 스프링 | 식 (S12)–(S14) `eq_S12.png` · `eq_S13_S14.png` | 0D | E 가정 (§3-7) · 두께 [미확인] | 그림 4f–g 의 '두 배' 와 맞췄다는 주장 |
| 멱법칙 크리프 (Note 4) | 식 (S4)–(S6) σ_eff = σ_stack + σ_plating − σ_back · (S7) = **S6 반복 · 크리프 속도 식 없음** [인쇄 SI p.4–5] · `eq_S4_S5.png` · `eq_S6.png` · `eq_S7.png` | — | A · Q · E 정의만 있고 값 · 식 없음 | 계산에 쓰지 않음 (서술만) |

⛔ **정독 k · l (DEM 한계 · 소성)**: 이 논문은 DEM 을 쓰지 않고 DEM 의 한계도 말하지 않는다 (**말 없음**). Li 금속 · SE 의 소성 · 크리프를 계산에 넣지 않은 이유 · 우회 (선형 탄성으로 둠) 도 말하지 않는다 — Note 4 의 크리프 · 이동 경화는 **서술만** 이다.

---

## 5. Figure set ★ (크롭 98 장 = `litdb/figures/lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb/`)

| 무리 | 파일 | 내용 |
|---|---|---|
| 본문 그림 (도구 · 6) | `fig_1.png`–`fig_6.png` | 1 개념도 · 2 화학 + σ/D · 3 대칭셀 · CCD · CPP · XCT · 4 PCM (사이클 · CAC · 응력 · FEM · 압력) · 5 operando XCT · 6 전지 |
| SI 그림 (도구 · 41) | `fig_S1.png`–`fig_S41.png` | 제조 · NMR · XANES · Raman · XPS · EIS · PFG · 대칭셀 · 나노압입 (S16) · SEM/EDX · XCT · 위상장 (S21 · S24) · 확산 (S22) · 전자전도도 (S23) · SEM 집전체 (S25) · 부피 구속 셀 (S27 · S28) · 전압 · IR (S29) · 단면 (S30) · operando XCT (S31–S35) · 맨 셀 실패 (S36 · S38 · S39) · LSV (S37) · 55 °C (S40) · 스택압 계열 (S41) |
| SI 표 (도구 + 여백만 다듬음 · 6) | `tab_S1.png`–`tab_S6.png` | Raman 띠 · EIS 맞춤 · 굴곡도 변수 · 전자전도도 · 문헌 비교 · 네 조합 |
| 식 (손 · 25) | `eq_1.png`–`eq_16.png` · `eq_S1.png` · `eq_S2_S3.png` · `eq_S4_S5.png` · `eq_S6.png` · `eq_S7.png` · `eq_S8.png` · `eq_S9_S11.png` · `eq_S12.png` · `eq_S13_S14.png` | §4-2 |
| 근거 문단 (손 · 20) | `txt_p1_…` · `txt_p4_…` ×3 · `txt_p5_…` ×2 · `txt_p6_…` ×2 · `txt_p7_…` · `txt_p9_…` ×4 · `txt_p11_…` · `txt_p12_…` · `txt_si2_…` · `txt_si4_…` · `txt_si23_…` · `txt_si30_…` · `txt_si39_…` | 카드가 숫자 · 정의 · 단정의 근거로 인용한 문단만 (figures.json `mpm_note_ko` 에 한 줄 뜻) |

다시 자른 것: 식 3 장 (eq_8 괄호 아래 · eq_S9_S11 · eq_S12 이웃 줄 조각) · 문단 1 장 (txt_p6_fem — 그림 4 캡션이 끼어 두 단 이음 지점을 다시 잡음) · 문단 1 장 (txt_p1 — 초록 폭) · 표 6 장 여백.

---

## 6. Post-processing ★

- Source Data 81 시트를 CSV 로 풀어 (저장소 밖 · 듀엣 컨테이너 임시 자리) 셈으로 대조했다: 사이클 수 · 보유율 기준 회차 · CAC 최저 전압 · 하중 셀 10 h 창 평균 · 폭 · FEM 계면 응력 최대 · 평균 · 전자전도도 단위 (§원문 대조 기록).
- 그림 4d–e 응력 · 그림 4f–g 압력 · 그림 6f 보유율은 [판독] 대신 [SD] 로 적었다.

---

## 7. 우리 대비

### 7-1. 우리 DFT 대비 → `our_dft_baseline.md`

| 항목 | 이 논문 | 우리 | 차이 / 이유 |
|---|---|---|---|
| 계산 | 없음 | — | DFT 값 대조 없음 · §J 없음 |
| σ_ion (LPSCl · 열간 80 °C 500 MPa · 50 MPa 운전압) | 2.67 mS/cm [SD] | 우리 LPSCl MLIP-MD σ (canonical_registry) | **실험 펠릿 (입계 · 운전압 포함) ↔ 벌크 MD** — 같은 표에 넣지 않는다 · 값 이전 없음 |
| PFG D (입자 안 4.3×10⁻¹² m²/s · 실온) | [인쇄 그림 S12] | 우리 MD D | 측정 길이 규모 (µm) · 온도가 달라 대조값으로 등록하지 않는다 |

### 7-2. 우리 DEM · MPM 대비 → `our_dem_baseline.md` (분류 · 옮기지 않는 이유)

| 이 논문 | 우리 DEM / MPM 의 자리 | 판정 |
|---|---|---|
| LPSCl 나노압입 H 2.74 (냉간 500 MPa) · 5.07 GPa (열간 80 °C 500 MPa) · 5 mN · 최대 깊이 533–758 nm [SD] · E = H/(H/E) 37.4 · 53.6 GPa [카드 산술] | MPM σ_y 0.30 GPa · DEM E_eff 1.35 GPa (18 배 연화) · 정본 LPSCl 경도 묶음 0.55–1.87 GPa (comparison_vs_ours_DEM §A papakyriakou · mcgrogan 줄 [다른 카드]) | **값을 옮기지 않는다** — 묶음 상단을 5.07 까지 넓히는 '산포' 근거로만. 같은 LPSCl 경도가 0.55–5.07 GPa (9 배) [카드 산술] — 시편 (냉간 / 열간 · 치밀도) · 하중 (1 / 5 / 8 / 100 mN) · 깊이 칸 없이 σ_y 환산에 쓰지 않는다 · E 53.6 GPa 는 우리 DFT 대조 축 (comparison_vs_ours §C) 에도 넣지 않는다 (펠릿 압입 값) |
| 열간 가압 (80 °C · 500 MPa · 1 h) → 맨 LPSCl 경화 (+85 %) | 우리 단계 4 (순수 SE 가압) · 압밀은 상온 300 MPa | 온간 · 열간 조건은 우리 계획 밖 — **조건 꼬리표만** |
| 펠릿 기하 밀도 (0.12 g · ⌀12 mm · 표 S4 두께) 맨 HP 650 µm → **1.63 g/cm³** · 5 % TA 625 µm → 1.70 · 열간 섞음 602 µm → 1.76 g/cm³ [카드 산술] · 원문 LPSCl 밀도 1.64 (인용 없음 · SI p.30) | 랩 표준 순수 SE 기공률 10–13 % · 진밀도 1.64 g cm⁻³ (고정 · 판정 안 함) | **판정 안 함** — 1.64 로 나누면 맨 99.5 % · 5 % TA 는 자기 혼합 밀도 (1.625 [카드 산술]) 를 넘는다 (§10-⑰) · 두께 측정 상태 · 몰드 밖 지름 [미확인] → INDEX.md 1.64 묶음에 한 줄 (원문이 1.64 를 무인용으로 씀) |
| 운전압 0.17–0.50 MPa (스프링 계산) · 13 MPa (볼트) · 50 MPa (σ 측정) | 단계 6 (탈압 · 운전압) | 0.3 MPa 는 Heckel P_y 138 MPa 의 ≈1/460 [카드 산술] — SE 소성 영역이 아니라 Li 크리프 · 탄성 접촉 영역이라는 읽기 [카드 해석 · moradi2025 카드와 같은 판정] |
| 2D 선형 탄성 FEM (Li 선형 탄성 · 0.3 MPa) → Li\|PCM 계면 von Mises 최대 107 MPa [SD] | 우리 MPM (Li 없음 · 양극 복합층) · R2 (미끄럼 · 분리) | ⛔ **Li 소성 없는 선형 탄성 값** — Li 항복 ≈0.8 MPa [다른 카드 masias2019] 의 130 배 [카드 산술] · 우리 결과 전 대조 항목 아님 · '선형 탄성으로 금속을 두면 날카로운 접촉 모서리에 비물리 응력이 몰린다' 는 함정 예로만 (§9-③) |
| 위상장 Li 침투 (입계 = 빈 곳 · poly(TA) = 막힘) | 우리 계획 밖 (Li 금속) · 단계 7 (눌린 구조의 수송) 과 같은 '입계 연결성' 질문 | 정성 참고 — 입계 교차점 하나를 막으면 침투 갈래가 끊긴다는 그림 (값 없음) |
| XCT 형상 확산 굴곡도 1.13 (해상도 1.3 µm) ↔ 전도도 기반 1.47 | 단계 7 · comparison_vs_ours_DEM §J (굴곡도 정의 묶음) | **정의가 다른 두 τ** (형상 · 기공 분율 곱 ↔ 전도도 비 · 혼합 부피분율) — §J 정의 묶음의 'XCT 해상도가 작은 상을 놓치면 τ 가 작게 나온다' 사례 [카드 해석] |
| 직렬 스프링 K_eff (Li : C = 2 : 1 이면 순수 Li 의 2 배) | 단계 6 의 운전 셀 강성 · 하중 셀 대조 | 방법만 — 같은 부피 변화라도 음극 강성이 크면 하중 셀 압력 폭이 커진다 (압력 폭 ≠ 부피 변화) [인쇄 SI p.39] |

**절대값 전이성 (머리 요약)**: 전이 0 — 경도 · 밀도는 이 논문 시편 (3 µm LPSCl · 0.12 g · ⌀12 mm · 500 MPa · 80 °C) 의 값이고, 응력 · 압력은 셀 · 2D 선형 탄성 모델의 값이다. 우리 DEM (18 배 연화 · E_eff 1.35 GPa) · MPM (E 1.53 · σ_y 0.30 · ν 0.49) 과 같은 표에 넣지 않는다.

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 이 논문이 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0 (기공률 연산자 · 판정 기준) | 1.64 무인용 사용 한 건 · 펠릿 기하 밀도가 그 분모로 ≈100 % 가 되는 예 [카드 산술] | 기공률 측정 0 |
| 단계 1–3 | — | 입자 역학 없음 |
| 단계 4 (순수 SE 가압) | 150 MPa 3 min 냉간 → 80 °C 500 MPa 1 h 열간 · 그 뒤 압입 경도 · σ_ion | 압력–밀도 곡선 · 상온 300 MPa 점 없음 |
| 단계 5 (복합 가압) | 건식 양극 (70 : 28 : 2 + PTFE 3 %) · Li + PCM 200 MPa 붙임 | 복합층 기공 · 두께 변화 없음 |
| 단계 6 (탈압 · 운전압) | ★ 몰드에서 꺼낸 코인셀 운전압 0.17–0.50 MPa 를 스프링 식으로 계산하는 법 (식 S2–S3) · 하중 셀 압력 폭이 음극 강성에 달린다 (직렬 스프링) | 탈압 경로 · 되돌아옴 · 남은 접촉 |
| 단계 7 (눌린 구조의 수송) | 같은 시료 τ 두 정의의 차 (1.13 ↔ 1.47) · XCT 해상도 함정 · 판 조각 고분자가 전자전도도는 안 끊고 Li 침투 길만 끊는 '국소 절연' 그림 | 복합 양극 σ_eff 없음 |
| 후보 D0 · A′-0 · A · A′ · B · C · C′ · M0 | **말 없음** | 접촉 법칙 · 값 없음 |
| U0–U6 | — | — |
| R1–R7 | R7 (파괴) — SE 균열 (XCT · XRM 정성) · H/E 를 취성 지표로 쓰는 저자 해석 | 파괴 인성 · 균열 길이 수치 없음 |
| 결과 전 대조 항목 | (흐름 밖) LPSCl 압입 경도 묶음 상단 5.07 GPa · 열간 경화 +85 % | 견줄 DEM 값 없음 |
| DEM 한계 (k) · 소성이 어려운 이유 (l) | **말 없음** (Li 를 선형 탄성으로 두고 이유를 안 씀) | — |

랩 기준 숫자 (순수 SE 기공률 10–13 % · 진밀도 1.64 g cm⁻³) 와 나란히 놓을 것: 이 논문은 **1.64 를 LPSCl 밀도로 무인용 사용** (부피분율 계산) · 펠릿 기하 밀도 1.63 (맨 · 열간) [카드 산술] — 판정하지 않는다 (랩 표준과 같은 숫자 · 출처 다름).

---

## 9. 적용 인사이트 (행동)

- ① **LPSCl 경도를 쓸 때 '시편 상태 칸' 을 반드시 채운다** — 같은 재료가 냉간 2.74 · 열간 5.07 · 5 % TA 열간 1.78 GPa (이 논문) · 0.55–1.87 GPa (정본 다른 카드) — 9 배 산포. MPM σ_y · DEM 항복 캡을 문헌 H 로 정할 때 하중 · 깊이 · 치밀도 · 열 이력 없이 고르지 않는다.
- ② **코인셀 운전압은 계산값인지 잰 값인지 묻는다** — 이 논문 0.3 MPa 는 스프링 상수 식 계산 (잰 값 아님) 이고, 식대로 다시 셈하면 0.17 MPa 점이 0.07 MPa 다 (§10-③). 단계 6 운전압 시나리오에 문헌 '근상압' 값을 넣을 때 측정법 꼬리표를 붙인다.
- ③ **선형 탄성 금속의 날카로운 접촉 모서리 응력을 그대로 믿지 않는다** — 그림 4e 원자료는 0.3 MPa 외압에서 107 MPa (357 배) 봉우리를 갖는데 그림은 0.5 MPa 에서 잘렸다. 우리 MPM · FEM 결과를 그림으로 낼 때 세로축 자름 · 최대값을 캡션에 적는다.
- ④ **하중 셀 압력 폭을 부피 변화로 바꿔 읽지 않는다** — 직렬 스프링에서 압력 = K_eff·Δh/A 라 음극 강성이 두 배면 같은 Δh 에 폭이 두 배 [인쇄 SI p.39]. kang2026 (CNF · ΔP ↓) 과 이 논문 (PCM · 폭 ↑) 을 나란히 놓을 때 이 점을 먼저 적는다.
- ⑤ **'정수압 상한' 수치 (F·ΔΦ/V_m) 를 SE 강도로 쓰지 않는다** — 207 MPa · 4086 MPa 는 분극에서 거꾸로 셈한 이론 상한이다.

---

## 10. 주의 / 한계 · 원문 비판 (over-claim 방지)

1. **4086 MPa 재현 안 됨**: 본문 −0.51 V (SD −0.5096 V) 와 207 MPa 에 쓴 V_m (13.0 cm³/mol) 이면 3782 MPa · 원문 4086 은 V_m 12.03 이거나 ΔΦ 0.551 V 라야 나온다 [카드 산술] · 그림 4c Ni 502.93 MPa 는 13.0 으로 맞는다 → 두 막대가 다른 V_m (또는 다른 ΔΦ) 을 쓴 것으로 보인다. 또 그림 4c 는 **전체 분극** (옴 몫 ≈8 mV 포함) 이고 그림 3c 의 CPP 는 옴 몫을 뺐다 — 같은 식 (1) 에 다른 ΔΦ 정의.
2. **'이론 정수압' 의 지위**: 207 MPa · 4086 MPa 는 Li 항복 ≈0.8 MPa [다른 카드 masias2019] · SE 파괴보다 몇 자릿수 크다 — 상한식이지 셀 안 응력이 아니다. 본문의 *"conventional … withstand only a few MPa"* 와의 견줌은 같은 양끼리의 비교가 아니다 [카드 해석].
3. **스페이서 하중 산술 (SI Note 2)**: 식 (S2)–(S3) 로 Y = 1.3 / 1.0 / 0.8 은 56.23 / 35.53 / 21.73 N ✓ 이지만 **Y = 0.6 은 7.93 N (0.070 MPa)** 이지 19.7 N (0.17 MPa) 이 아니다 [카드 산술: X = 1.86 − Y = 1.26 mm → 69.009 × 0.14 − 1.7357]. 스프링 상수 69 N/mm 라 0.2 mm 차가 13.8 N 이어야 하는데 원문은 2.0 N 차. → 그림 6f · S41 · 6g 의 '0.17 MPa' 점 [의문] · 그 점의 보유율 해석 (낮은 압력에서 나빠진다) 도 흔들린다.
4. **그림 6f 보유율 기준 섞임**: 0.17 MPa 의 73.1 % 만 최대 용량 (158.3 · 첫 회 134.6 이 낮음) 기준 · 0.19 · 0.31 · 0.50 MPa 는 첫 회 기준 [SD S41 · 카드 산술] · 첫 회 기준이면 0.17 MPa = 86.0 % 로 계열에서 둘째로 높다.
5. **55 °C 95.7 %**: 50 회 112.86 / 3 회 117.9 = 95.7 % 인데 문장의 '초기 115.7' 은 2 회 값 · 2 회 기준이면 97.5 % [SD S40b · 카드 산술].
6. **2.4 mAh/cm² 사이클 수**: 본문 · 그림 6e 문장 150 회 ↔ 데이터 161 회 · 그림 6g · 표 S5 '160 회'.
7. **그림 6g ↔ 표 S5 문헌 값**: Yoon (Science 2025) — 그림 2.5 MPa 60 회 · 0.8 MPa 60 회 ↔ 표 2.5 MPa 150 회 · 0.8 MPa 70 회 · Cen (Nat. Sustain. 2025) — 그림 15 회 ↔ 표 25 회 [SD 그림 6g · 인쇄 표 S5] · 표 S5 의 참고 번호 54–58 은 본문 참고 (13 · 53–56) 와 번호가 어긋난다 (표 S5 54 = 'Na 금속 첨가' = 본문 13 Yoon).
8. **전자전도도 100 배**: 표 S4 5.22×10⁻¹⁰ S/cm ↔ 그림 S23e 52.2 nS/cm (5.22×10⁻⁸) · 표의 기울기 · 두께 · ⌀12 mm 로 다시 셈하면 1.74×10⁻¹⁰ (표는 면적 0.377 cm² 를 쓴 값과 맞음) [카드 산술] — 셋 다 다르다. 상대 비 (−76.5 %) 만 믿는다.
9. **D 단위**: 그림 2e 오른 축 'pm² s⁻¹' 와 값 2.4 → 10⁻²⁴ m²/s 가 되어 그림 S12 의 4.3×10⁻¹² · 9.9×10⁻¹³ m²/s 와 12 자릿수 어긋남 — 10⁻¹² m² s⁻¹ (µm² s⁻¹) 의 오기로 읽는다 [카드 해석].
10. **식 표기**: 식 (3) 설명 *"g is the magnetogyric ratio"* (γ 가 자기회전비 · g 는 기울기 세기) · 식 (7) ∇ 뒤 기호가 ∅ 로 깨짐 (ξ 여야 함) · 식 (4) 기울기 항 계수 ε² 는 식 (8) G 의 λ 와 맞지 않음 (F = λ∫(½\|∇ξ\|² + …) 라야 (8) 이 나옴 [카드 산술]) · 식 (12) J₀ ↔ 본문 i₀ · 식 (13) 본문은 체적력 f_i 를 말하나 식에 없음 · λ 가 혼합 에너지 (식 5–8) 와 Lamé 상수 (식 15) 둘 · 식 (1) σ₀,max 를 "maximum **hydraulic** stress" 로 부름.
11. **SI 식 (S7) 빠짐**: Note 4 의 '정상 크리프 속도' 자리에 (S6) 이 그대로 다시 찍혔고, 뒤 문장은 ε̇_creep · A · Q · R · T · E 를 정의한다 — 멱법칙 크리프 식이 없다 · 본문 Discussion *"governed by a power-law creep model (Supplementary Note 4)"* 의 근거 식이 SI 에 없는 셈 · 계산에도 크리프는 없다 (§4-2).
12. **FEM 입력 · 그림 자름**: 역학 FEM 의 E · ν · 경계 · 격자 [미확인] · 그림 4e 세로축 0–0.5 MPa 인데 원자료 최대 107.22 MPa · 평균 2.66 MPa (Ni 0.268) [SD · 카드 산술] — "PCM 이 국소 응력 완화 영역을 만든다" 는 문장은 **최소값 (0.025 MPa)** 쪽만 본 서술이고 평균 · 최대는 PCM 이 더 크다. Li 를 선형 탄성으로 둔 2D 결과다.
13. **위상장 입력 0**: σ · ε · h_max · J₀ · α · η · 이류 속도 u · 형상 크기 · 시간 규모의 근거 [미확인] · 위상장 식에 역학 결합이 없다 → 그림 S21 · S24 의 'Li creep' 은 크리프 법칙이 아니라 상 성장 그림 [카드 해석].
14. **굴곡도 두 ε · L**: 같은 5 % TA 의 ε 가 표 S3 0.962 ↔ 본문 0.942 · L = 0.0112 m (11.2 mm) 는 XCT 시야 (3.2 × 2.8 mm) · 펠릿 두께 (≈0.7 mm) 보다 크다 [인쇄 표 S3 · p.11] · 맨 LPSCl 의 τ 는 계산하지 않고 1 로 둔 '+13 %' [카드 해석].
15. **하중 셀 압력 해석**: 캡션 "0.43 MPa" ↔ 원자료 첫 값 0.477 · 곧 0.434 · 값이 0.0434 MPa 계단 (분해능이 신호 폭 0.17–0.43 MPa 의 1/4–1/10) · PCM 끝값 0.30 MPa 는 처음보다 30 % 넘게 낮다 — *"stabilization … near the initially applied stack pressure"* 는 과장 [SD · 카드 산술] · 하중 셀 이완 처리 · 지그 강성 [미확인].
16. **다른 카드와 방향이 반대 (고치지 않음)**: 우리 그룹 `kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode` 는 다공 CNF 층 (18.5 µm · 기공 71 %) 이 operando ΔP 를 2.3 → 1.6 MPa 로 **줄인다** (몰드 20 MPa) [다른 카드] — 이 논문은 다공 탄소 (PCM) 쪽 압력 **폭이 Ni 의 두 배** 이고 그것을 스프링 강성으로 설명한다 (처음 압력 ≈0.43 MPa). 처음 압력 (20 ↔ 0.43 MPa) · 셀 (몰드 ↔ 부피 구속) · 탄소 (CNF 층 ↔ 탄소 천) 가 달라 모순으로 판정하지 않는다 — 두 카드를 나란히 쓸 때 이 차이를 먼저 적는다.
17. **펠릿 밀도 산술 (표 S4 두께)**: 0.12 g · ⌀12 mm 로 맨 HP 650 µm = 1.63 g/cm³ · 5 % TA 625 µm = 1.70 g/cm³ — 저자 밀도 (LPSCl 1.64 · TA 1.4) 로 만든 혼합 밀도 1.625 g/cm³ 를 넘는다 [카드 산술] → 두께 (몰드 안 / 밖 · 측정 상태) 나 질량 중 하나가 다르다 [미확인].
18. **XCT 그림의 원**: 그림 3d–e · 5b–d 의 원 지름 ≈2.8 mm [판독 두 번] 은 시야 높이와 같아 재구성 영역으로 보인다 — 캡션 · 방법이 이를 밝히지 않아 '가장자리' 위치를 펠릿 모서리로 오해하기 쉽다 [카드 해석 · 원문 결함은 아님].
19. **NMR · XPS 는 10 % TA**: 핵심 결론 (5 % TA 의 공유 결합) 의 NMR 근거는 10 % 시료 [인쇄 p.10–11] · XANES · 압입 · 전기화학은 5 %.
20. **경도가 정본 최고값보다 높다 · 열간 경화 방향이 larson2025 와 다르다**: 이 논문 2.74 (냉간) · 5.07 (열간) GPa ↔ 정본 LPSCl 0.55–1.87 GPa · larson2025 냉간 0.72 → 150 °C 열간 0.78 GPa (+8 %) [다른 카드] — 하중 (5 mN ↔ 100 mN) · 열간 온도 (80 ↔ 150 °C) · 시편이 다르다 · 판정하지 않고 산포로 적는다.
21. **"nearly twice"**: CCD 2.8/1.6 = 1.75 배 (SI 는 "≈75 %") · *"over seven times"* CAC 5.85/0.82 = 7.1 ✓ [카드 산술].
22. **Source Data 표기**: 시트 'Figure 5f' = 그림 5h 값 · S38a 머리 'mAh cm⁻²' 인데 값은 mAh/g 자릿수 (153.6) · 이미지 그림 (3d–e · 5b–g) 은 시트 없음 (당연).
23. **XPS 냉간 Li₂S**: 냉간 TA + LPSCl 의 Li₂S 몫 13.64 % (맨 냉간 5.71 %) [SD S10b] — 본문은 열간 뒤 비교만 보여 '부반응 적음' 이라 한다.

---

## 11. 인용 가능 문장 (deck/paper 용 — 표지 그대로)

- *"Herein, we demonstrate near-ambient operation (≤ 0.3 MPa, room temperature) of all-solid-state lithium metal batteries through a combined electrolyte–current collector design."* [인쇄 p.1] — `txt_p1_abstract_0p3mpa_2p4mah.png`
- *"The calculated CPP of the bare electrolyte was nearly zero … whereas that of the 5% TA electrolyte reached 27.9 mV. Substituting this value into the equation gives σ0, max ≈ 207 MPa"* [인쇄 p.4] — 이론 상한 (§10-②)
- *"indicating that poly(TA) promotes mechanical stress relaxation rather than reinforcement through increased stiffness"* [인쇄 p.4]
- *"Upon hot pressing, the hardness of bare LPSCl almost doubled from 2.74 to 5.07 GPa … the hardness of 5% TA–LPSCl decreased from 2.61 to 1.78 GPa after hot pressing"* [인쇄 SI p.23] — 5 mN · 세 곳
- *"Mechanical stress generated in the current collectors (PCM and Ni) and lithium metal under an applied external pressure of 0.3 MPa was analyzed based on the quasi-static linear elasticity theory."* [인쇄 p.12] — Li 선형 탄성 한정어
- *"the ionic conductivity was measured under a limited stack pressure (50 MPa) due to our instrumental constraints"* [인쇄 SI p.31]
- *"The stack pressure applied to the cell during cycling was approximately 0.3 MPa"* [인쇄 p.10] — 스프링 계산값 (§10-③)

## 12. [미확인] 목록 (본문 14 쪽 + SI 62 쪽 전수에 없음)

- 역학 FEM 의 재료 값 (E · ν · Li · Ni · PCM · SE) · 경계 조건 · 격자 · Li 석출 변형을 넣은 방법 · 2D 평면 변형인지 평면 응력인지.
- 위상장 입력 (σ · ε · h_max · J₀ · α · η · u) · 영역 크기 · 계산 시간.
- PCM (탄소 천) 의 제품 · 두께 · 기공률 · 섬유 지름 (Note 3 는 가정값 50 % · 40 µm 로 계산).
- 하중 셀 분해능 · 이완 처리 · 지그 강성 · operando XCT 셀의 운전압.
- 나노압입 E 의 정의 (감소 탄성률 / 시편) · 포아송 · 압입자 형상 · 연마.
- 펠릿 밀도 측정 · 두께 측정 상태 · 기공률.
- 크리프 속도 식 (S7 빠짐) 과 그 상수.
- 이온전도도 시편 두께 · 면적 (R1 과 σ 의 연결).

## 13. 참고문헌 — 우리가 더 볼 것 (원문 목록 서지 그대로 + 이유 한 줄 · litdb 에 카드 없음 확인)

- 41. Tu Q., Barroso-Luque, L., Shi, T. & Ceder, G. Electrodeposition and mechanical stability at lithium-solid electrolyte interface during plating in solid-state batteries. *Cell Rep. Phys. Sci.* 1, (2020). — 식 (1) σ₀ = F·ΔΦ/V_m 과 '황화물은 수 MPa' 의 원전 (정독 c · j).
- 42. Duan, J. et al. Solid electrolyte cracking due to lithium filament growth and concept of mechanical reinforcement—an operando study. *Mater. Today* 70, 33–43 (2023). — 식 (1) 의 다른 출처 · '유기 채움재' 보강 개념 (정독 d · m · Lee 원문 p.5 의 말 — 원전의 채움재는 무기 Al₂O₃ 섬유 5 wt%) · 카드 있음 `duan2023_operando_sem_lpscl_cracking_li_filament_al2o3_fiber`.
- 65. Jeon, J., Yoon, G. H., Vegge, T. & Chang, J. H. Phase-field investigation of lithium electrodeposition at different applied overpotentials and operating temperatures. *ACS Appl. Mater. Interfaces* 14, 15275–15286 (2022). — 위상장 식 (4)–(10) 의 원전 (입력 값이 거기 있을 수 있음 · 정독 f).
- 13. Yoon, S. G. et al. Interface morphogenesis with a deformable secondary phase in solid-state lithium batteries. *Science* 388, 1062–1068 (2025). — 0.8 MPa Li–S 전지 · 그림 6g / 표 S5 값 어긋남 확인용.
- 57. Martínez-Pañeda, E. & Fleck, N. A. Crack growth resistance in metallic alloys: the role of isotropic versus kinematic hardening. *J. Appl. Mech.* 85, 111002 (2018). — 배압 · 이동 경화 → 균열 저항 논리의 원전 (정독 l).

(litdb 확인: 위 다섯의 제1 저자 성 · 연도 · 제목 낱말을 `litdb/papers/` 에서 grep — 카드 없음 · 2026-12-21.)

---

## 🔗 관련 카드

- (2026-12-21 전수조사) [`song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb`](song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb.md) — 같은 교신 (POSTECH Soojin Park) · 같은 저압 Li 금속 황화물 묶음 (DEM §I-41) · [`palmer2026_soft_oxyhalide_garnet_hetero_electrolyte_contact_low_pressure_reservoir_free`](palmer2026_soft_oxyhalide_garnet_hetero_electrolyte_contact_low_pressure_reservoir_free.md) — 저압 무저장 전셀 (DEM §I-42).
- 같은 문제 · 반대 방향의 압력 결과: [`kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode`](kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode.md) (§10-⑯).
- 상압 CCD · 코인셀 운전압: [`tron2023_lpscl_ccd_ambient_pressure`](tron2023_lpscl_ccd_ambient_pressure.md) (0.20–0.28 MPa · CCD 0.05–0.2 mA/cm² — 이 논문 0.3 MPa 대칭셀 0.2 mA/cm² 는 그 범위의 위 끝) · [`beutl2024_round_robin_coin_cell_sulfide_assb`](beutl2024_round_robin_coin_cell_sulfide_assb.md).
- 낮은 스택압 Li 금속 · 양극 쪽: [`moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure`](moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure.md) · [`liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination`](liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination.md).
- LPSCl 경도 묶음: [`lee2025_heckel_argyrodite_powder_densification_nanoindentation`](lee2025_heckel_argyrodite_powder_densification_nanoindentation.md) · [`papakyriakou2021_mechanical_behavior_inorganic_li_solid_electrolytes_nanoindentation`](papakyriakou2021_mechanical_behavior_inorganic_li_solid_electrolytes_nanoindentation.md) · [`var2026_sulfide_se_mechanical_properties_local_indentation_pellet`](var2026_sulfide_se_mechanical_properties_local_indentation_pellet.md) · [`larson2025_hot_pressing_argyrodite_low_stack_pressure_conductivity`](larson2025_hot_pressing_argyrodite_low_stack_pressure_conductivity.md).
- Li 금속 역학: [`masias2019_li_metal_elastic_plastic_creep_properties`](masias2019_li_metal_elastic_plastic_creep_properties.md).

## 용어집 (이 카드에서 쓰는 말)

- **TA / poly(TA)**: 티옥트산 (리포산) — 1,2-다이티올레인 고리 (S–S) 와 카복실기 · 열로 고리가 열려 S–S 사슬 중합체가 된다.
- **PCM (porous carbon matrix)**: 이 논문의 다공 탄소 집전체 (방법 p.10 에 "carbon cloth").
- **CPP (critical plating polarization)**: 임계 전류에서 전체 분극 − 옴 분극 (저자 정의 · 그림 3c).
- **CAC (critical areal capacity)**: 한 번 석출로 단락 없이 버틴 면적 용량.
- **σ₀,max**: 식 (1) 의 '이론 최대 정수압' (분극을 Li 몰 부피로 나눈 상한).
- **배압 σ_back**: 크리프 축에서 둘레가 Li 에 거는 반대 응력 (빈 곳 = 0 · SI Note 4).
- **부피 구속 셀 (volume-confined cell)**: 높이를 고정한 셀 · 두께가 늘면 압력이 오른다.

## 🗨️ Q&A 로그 (예상 질문 · 2026-12-21 작성 시점 답)

### Q1 · 2026-12-21 · "이 논문에 DFT 나 DEM 계산이 있나?"
둘 다 없다. 계산은 COMSOL 2D 위상장 · 2D 선형 탄성 · XCT 형상 확산 · 직렬 스프링 해석식이고, 앞의 둘은 입력 값이 원문에 없다 (§4-2 · §12). DFT 축 §J 없음 · DEM 축은 `comparison_vs_ours_DEM.md` §C 블록 하나.

### Q2 · 2026-12-21 · "SI 가 빠진 게 있나?"
파일은 다 있다 (그림 S1–S41 · 표 S1–S6 · Note 1–4). 다만 SI 안의 식 (S7) 이 S6 의 반복이라 크리프 식이 빠졌다 — 원문 자체의 빈칸이라 더 받을 파일이 아니다. 본문이 말하는 Peer review file 은 받지 않았다 (카드에 필요 없음).

### Q3 · 2026-12-21 · "207 MPa · 4086 MPa 를 SE 가 견디는 응력으로 써도 되나?"
안 된다. 분극 ΔΦ 를 Li 몰 부피로 나눈 이론 상한이고, 4086 은 같은 V_m 으로 재현되지 않는다 (3782 MPa [카드 산술]) · Ni 쪽 503 MPa 와 정의 (옴 몫 포함 여부) 도 다르다 (§10-① · ②).

### Q4 · 2026-12-21 · "나노압입 경도 2.74 · 5.07 GPa 를 우리 MPM σ_y · DEM 항복에 쓸 수 있나?"
쓰지 않는다. 정본 LPSCl 경도 0.55–1.87 GPa 와 함께 '같은 재료 9 배 산포' 의 상단 근거일 뿐이다. 5 mN · 최대 깊이 533–758 nm · 500 MPa (냉간 / 80 °C 열간) 시편 값이고 Tabor 환산도 원문에 없다 (§7-2 · §9-①).

### Q5 · 2026-12-21 · "코인셀 0.3 MPa 는 잰 값인가?"
아니다. 웨이브 스프링 제조사 식 (S2) 과 부품 두께 합 (S3) 으로 계산한 값이다. 같은 식으로 0.17 MPa 점을 다시 셈하면 0.07 MPa 가 나온다 (§10-③).

### Q6 · 2026-12-21 · "다공 탄소가 압력을 줄이나 늘리나? (kang2026 과 반대 아닌가)"
이 논문 원자료로는 PCM 쪽 사이클 압력 폭이 Ni 보다 크고 (0.22–0.43 ↔ 0.17–0.26 MPa) 평균은 처음보다 낮게 끝난다. Ni 는 평균이 ≈+0.2 MPa 쌓인다. 저자는 폭이 큰 이유를 '음극 강성 증가 (스프링)' 로 설명한다. kang2026 은 20 MPa 몰드에서 CNF 층이 ΔP 를 줄였다. 처음 압력 · 셀 · 탄소가 달라 모순으로 판정하지 않는다 (§10-⑯).

### Q7 · 2026-12-21 · "열간 펠릿 밀도로 1.64 를 확인할 수 있나?"
못 한다. 표 S4 두께로 셈한 기하 밀도 (맨 1.63 · 5 % TA 1.70 g/cm³) 는 5 % TA 가 자기 혼합 밀도 (1.625) 를 넘어 두께 · 질량 중 하나가 맞지 않는다 (§10-⑰). 원문은 1.64 를 인용 없이 'known density' 로 쓴다 — INDEX.md 1.64 묶음에 한 줄 (판정 안 함).

### Q8 · 2026-12-21 · "위상장 · FEM 을 우리 모델에 가져올 것이 있나?"
식 꼴 (Ginzburg–Landau + 이류 Cahn–Hilliard + Butler–Volmer 석출 속도) 은 참고 65 Jeon 2022 가 원전이고 입력 값은 원문에 없다. 가져올 것은 함정 두 가지 — 선형 탄성 금속 모서리의 비물리 응력 · 그림 세로축 자름 (§9-③).

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-21)

| 그림 · 표 | Source Data 시트 | 확인한 것 | 결과 |
|---|---|---|---|
| 2e | Figure 2e | σ 2.67 · 2.31 · 1.71 · 0.85 mS/cm · D 2.4 · 2.5 · 2.5 · 2.4 ('pm² s⁻¹') | 그림 표지와 같음 · D 단위 의문 (§10-⑨) |
| 3a | Figure 3a | 5 % TA 시간 끝 8299.99 h · 전압 ±0.10 V · 맨 100 h | ">8000 h" ✓ |
| 3b · S15 | Figure 3b · S15 | 전류 0.1 mA/cm² 단계 · 3.2 / 2.0 mA/cm² 까지 | CCD 표지 1.6 · 2.8 · 0.4 · 0.5 (그림 안 글) |
| 3c | Figure 3c | 맨 38.94 · 5 % 옴 110 · 전체 137.9 mV | CPP 27.9 ✓ |
| 4a | Figure 4a | Ni 46.32 h · PCM 1000 h | ✓ |
| 4b · S26b | Figure 4b · S26b | 최저 전압 지점: Ni 0.821 mAh/cm² · −0.0679 V · PCM 5.842 · −0.5096 V · 맨-PCM 2.246 · −0.053 V | CAC 0.82 · 5.85 · 2.25 ✓ |
| 4c | Figure 4c | 502.93 · 4086.42 MPa | 4086 재현 안 됨 (§10-①) |
| 4d · 4e | Figure 4d · 4e | 폭 0–15 µm · Ni 0.215–0.314 (평균 0.268) · PCM 0.025–107.22 (평균 2.66) MPa | 그림 4e 0.5 MPa 에서 잘림 (§10-⑫) |
| 4f · 4g | Figure 4f · 4g | 0.0434 MPa 계단 · 처음 0.477 → 0.434 · Ni 끝 0.564 · PCM 끝 0.303 · 10 h 창 평균 · 폭 | §3-8 · §10-⑮ |
| 5h | **'Figure 5f'** | 1.04207 · 1.02672 · 1.03424 | 시트 이름 오기 |
| 6b | Figure 6b | C 율별 첫 회 · 19 회 152.42 | 본문 152.4 ✓ |
| 6d | Figure 6d | 5 % 300 회 125.84 / 1 회 159.60 = 78.85 % · 맨 9 회 | ✓ |
| 6e | Figure 6e | 150 회 73.37 % · 데이터 161 회 | 150 ↔ 160 ↔ 161 (§10-⑥) |
| 6f · S41 | Figure 6f · S41 | 0.17 MPa 73.1 = 최대 기준 · 나머지 1 회 기준 | §10-④ |
| 6g | Figure 6g | 문헌 여섯 점 | 표 S5 와 둘 다름 (§10-⑦) |
| S10 | S10a–d | XPS 면적 % 네 성분 | §3-2 |
| S16 | S16b · S16c | H · H/E · SE | SI p.23 문장과 같음 |
| S23e | S23e | 52.2 · 58.7 · 12.3 nS/cm | 표 S4 와 100 배 (§10-⑧) |
| S28a | S28a | 8.588 / 0.026 · 7.737 / −2.029 ×10⁸ µm³/mAh | §3-8 |
| S29c · d | S29c · S29d | 평균 전압 · IR 강하 0–5 회 | §3-8 |
| S33c | S33c | 8.118 · 7.327 · 9.504 % | §3-9 |
| S36f · S38a | S36f · S38a | 맨 셀 재현 · CE 하락 18 회 | S38a 단위 머리 오기 (§10-㉒) |
| S40b | S40b | 1 · 2 · 3 · 50 회 | 95.7 % = 3 회 기준 (§10-⑤) |
| 표 S3 | (SI 인쇄) | D_eff = N·L/(c_i − c_out) = 8.512×10⁻⁷ ✓ · D = 1.0×10⁻⁶ 역산 | §3-3 |
| 표 S4 | (SI 인쇄) | 기울기 검산 (2.97 · 3.53 · 0.80 ×10⁻⁹ A/V ✓) · 면적 0.377 cm² | §10-⑧ |
| Note 2 | (SI 인쇄) | 식 S2–S3 로 네 하중 | Y = 0.6 어긋남 (§10-③) |
