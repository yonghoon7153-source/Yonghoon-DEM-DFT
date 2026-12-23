# 무음극 · 리튬 금속 음극

전극 미세구조 · 공정 · 장 `dem-anodefree` · 논문 21편 · 읽기 카드 21편

> 무음극(anode-free) 셀의 Li 석출 · 박리와 공극, 합금 · Ag–C · 탄소 인터레이어, Li 금속의 역학(탄성 · 소성 · 크리프)과 전해질 침투, 적층압.

## 장 서문 — 무음극 Li의 석출과 박리는 압력과 계면이 함께 정한다

*읽기 카드 21편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-23*

이 논문들의 공통 질문은 세 가지다. 무음극 셀과 Li 금속 음극에서 Li가 어디에 쌓이는지, 박리 때 접촉을 어떻게 잃는지, 고체전해질로 언제 파고드는지다. [근거: Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`); Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Kazyak et al. 2020 (`kazyak2020_li_penetration_ceramic_se_operando_microscopy`)]

Li는 아주 낮은 응력에서 항복하고 크리프한다. 그래서 적층압이 높으면 Li가 전해질 공극으로 흘러 단락하고, 낮으면 박리 끝에 공극이 남는다. [근거: Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`); Doux et al. 2020 (`doux2020_stack_pressure_assb`); Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`)]

합금 인터레이어, 탄소층 점착, 다공 집전체가 해법으로 나왔다. 그러나 대부분 셀 하나, 조건 하나의 결과여서 기전은 아직 해석 단계다. [근거: Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`); Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`); Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`); Kang et al. 2026 (`kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode`); Lee et al. 2026 (`lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb`)]

### 적층압과 Li 크리프

적층압은 접촉을 만들지만, 높으면 Li를 전해질 공극으로 밀어 넣는다. Masias et al. 2019는 실온 다결정 Li의 0.2 % offset 인장 항복을 0.73–0.81 MPa로 쟀다. Doux et al. 2020은 Li₆PS₅Cl 펠릿에 남은 공극으로 Li가 creep해 단락한다고 보았다. 이 대칭셀은 5 MPa에서 1000 h 넘게 단락이 없었지만, 25 MPa에서는 약 48 h 만에 단락했다. [근거: Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`); Doux et al. 2020 (`doux2020_stack_pressure_assb`)]

압력의 크기만이 아니라 유지 시간과 양극의 변형도 Li 계면의 접촉을 바꾼다는 보고가 있다. Shi et al. 2026에서는 8 MPa에서 반주기마다 영전류 유지를 넣었고, 이 조건에서 가장 좋은 셀의 CCD가 4.8 mA/cm²였다. 원문은 수 시간에 걸친 계면 공극 닫힘을 Li의 Coble 확산 크리프로 해석했다. 검토 측은 이 해석을 직접 측정이 없는 가설로 본다. Moradi et al. 2025에서는 1 MPa에서 충전 때 수축하는 양극을 쓴 셀만 방전 중 공극 징후를 보이지 않았다. 팽창하는 양극을 쓴 셀은 1 mA/cm²를 넘자 공극 징후를 보였다. [근거: Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`); Moradi et al. 2025 (`moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure`)]

### 석출 위치를 정하는 것

합금 인터레이어는 Li 핵생성 과전압 골을 없애고 석출을 고르게 한다는 데 결과가 모인다. Sandoval et al. 2023은 Cu 위 Au·Ag 100 nm 층이 맨 Cu의 18 mV 핵 과전압 골을 없앴다고 적었다. 셀은 LPSC 셀이다. Haslam et al. 2025는 LLZO 위에서 Li 높낮이 편차가 ±17.5에서 ±3.5 µm로 줄었다고 적었다. 다만 이 연구는 대조 셀만 확산 접합했다. 그래서 검토 측은 이 효과를 합금 층과 비접합이 함께 낸 효과로 본다. 합금 층 자체는 막으로 남지 않는다. Au는 Li–Au 입자로 쪼개지고, Ag는 Li에 녹는다. Spencer-Jolly et al. 2023에서 Ag는 CCD를 올리지 않았다. 원문은 Ag의 효과를 집전체 쪽 석출층을 균일하게 만드는 데로 한정했다. [근거: Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`); Spencer-Jolly et al. 2023 (`spencerjolly2023_ag_graphite_interlayer_operando_xrd`)]

Li가 어느 계면에 쌓이는지는 인터레이어와 고체전해질 사이의 결합 세기에 달려 있다는 결과가 있다. Liao et al. 2025는 탄소층과 Li₆PS₅Cl 사이 계면 인성 Γ가 ≈10 J m⁻²를 넘으면 Li가 집전체 쪽에만 석출된다고 적었다. lamination 압을 올리자 Γ는 9 ± 2에서 41 ± 5 J m⁻²로 올랐다. 검토 측은 Γ를 탄소/PVDF 층 안의 소산을 포함한 실용 인성으로 본다. 또 문턱을 가두는 측정 구간이 넓다고 본다. Song et al. 2026에서는 Ag가 없는 층에서 Li가 전해질 쪽에 쌓였고, Ag를 넣은 층에서는 집전체 쪽에 쌓였다. [근거: Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`); Song et al. 2026 (`song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb`)]

### 공극과 Li 침투

박리 끝의 접촉 손실은 무음극 셀에만 있는 고장으로 정리된다. Sandoval et al. 2023에서 박리 뒤 맨 Cu의 계면 저항 R₂는 3.5에서 27 Ω cm²로 커졌다. Ag 층에서는 조금씩만 늘었다. 원문은 이를 남은 Li 섬에 전류가 몰려 생긴 수축 저항으로 해석했다. 원문은 이 저항이 전체 전류가 낮아도 생긴다고 보았다. Chatterjee et al. 2025는 Na | NBA 상장 모델을 풀었다. 이 모델에서도 공극은 가장자리에 몰린 플럭스 때문에 계면을 따라 팬케이크 꼴로 자랐다. 검토 측은 계면 폭을 조금 넓히기만 해도 공극 크기가 13 % 줄어든다고 지적한다. 검토 측은 이 차이가 결정립계 효과보다 크다고 본다. [근거: Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`); Chatterjee et al. 2025 (`chatterjee2025_diffuse_interface_metal_anode_void_model`)]

Li가 고체전해질 속으로 들어갈 때는 기존 공극을 채우기보다 새 균열을 연다는 관찰이 산화물과 황화물 모두에서 나왔다. Kazyak et al. 2020은 Al-LLZO에서 흔한 침투 형태가 Li로 찬 균열이라고 보고했다. 이 균열은 전류에 비례해 자랐고, 단락 전에는 Li를 되돌려 뺄 수 있었다. Sandoval et al. 2025의 operando CT 연구에서 굵은 분말 Li₆PS₅Cl 셀은 기공 옆에 Li로 찬 새 균열을 냈다. 한 주기 뒤 이 셀의 쿨롱 효율은 79.9 %였다. 검토 측은 두 논문의 근거가 간접적이라고 본다. LLZO 쪽은 기계적 구동의 근거가 정성적이고, CT 쪽은 균열 속이 Li라는 판정을 회색값이 아니라 기하 정황에 기댔다는 것이다. Doux et al. 2020은 이와 달리 Li가 펠릿의 기존 공극으로 creep한다고 해석했다. [근거: Kazyak et al. 2020 (`kazyak2020_li_penetration_ceramic_se_operando_microscopy`); Sandoval et al. 2025 (`sandoval2025_operando_xray_tomography_li_growth_stripping_anode_free`); Doux et al. 2020 (`doux2020_stack_pressure_assb`)]

### 석출 Li의 결정립

석출 Li의 결정립 크기는 전류보다 층 두께와 금속 층의 합금 거동에 더 크게 좌우된다는 결과가 나왔다. Becker et al. 2025는 강철 위에서 전류밀도를 고정하고 면용량을 늘렸다. 이때 평균 결정립 폭은 16 µm에서 194 µm로 커졌다. 면용량을 맞추고 전류만 바꾼 시편들에서는 폭 분포가 서로 겹쳤다. Becker et al. 2026은 Ti 위에서 136 µm이던 평균 폭이 Au와 Ag 층 위에서 30 µm로 줄었다고 보고했다. [근거: Becker et al. 2025 (`becker2025_li_microstructure_steel_lpscl_anode_free`); Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`)]

Haslam et al. 2025는 같은 Au·Ag 층의 효과를 LLZO 위에서 보았고, 결론은 더 약하다. 평균 결정립 폭은 Au 37.8 ± 26.0 µm, Ag 33.6 ± 18.7 µm, 맨 Cu 40.8 ± 8.9 µm였다. 검토 측은 평균 차가 표준편차 안에 들어 결정립 분포가 넓어졌다고까지만 말할 수 있다고 본다. 두 연구 모두 조건마다 셀이 하나다. Becker et al. 2026에서 Bi 위 평균이 크게 나온 것도 결정립 하나에 기댄다고 검토 측은 지적한다. [근거: Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`); Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`)]

### 저압 운전과 압력 요동

운전 적층압을 낮출 때 무엇을 압력으로 부르는지부터 논문마다 다르다. Sandoval et al. 2025의 Perspective는 제조 압착, 실험실 운전 적층압, 실용 한계를 서로 다른 층위로 나눴다. 이 Perspective는 실용 셀에서는 > ~1 MPa를 걸기 어렵다고 적었다. Tron et al. 2023은 스택압이 0.20–0.28 MPa인 상용 셀에서 Li₆PS₅Cl의 CCD를 0.05–0.10 mA cm−2로 적었다. 이 연구에서는 셀 지그와 Li 표면 피막이 CCD 값을 크게 흔들었다. Lee et al. 2026과 Song et al. 2026은 높은 압력으로 압착해 셀을 만든 뒤 코인셀을 저압으로 운전했다. 두 연구 모두 운전 중 압력을 실측하지 않았다. [근거: Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`); Tron et al. 2023 (`tron2023_lpscl_ccd_ambient_pressure`); Lee et al. 2026 (`lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb`); Song et al. 2026 (`song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb`)]

다공층이 석출 Li를 받아 압력 요동을 줄이는지는 결과가 엇갈린다. Kang et al. 2026은 Ag–C층 위에 CNF 20 µm를 더했다. 그러자 몰드 셀의 압력 요동이 2.3에서 1.6 MPa로 줄었다. Lee et al. 2026의 하중 기록을 검토 측이 비교했다. 탄소 천 셀은 평균 압력이 처음보다 낮게 끝났지만, 한 사이클 안의 압력 폭은 니켈박 셀보다 컸다. Song et al. 2026에서도 중간층을 넣은 셀이 더 큰 압력 요동을 보였다. 원문은 이를 접촉이 유지되어 부피 변화가 더 잘 전달된 결과로 해석했다. 검토 측은 하중 셀이 양극과 음극의 변형이 틀에 함께 전달된 값을 잰다고 보고, 이 값을 국소 응력과 구별한다. [근거: Kang et al. 2026 (`kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode`); Lee et al. 2026 (`lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb`); Song et al. 2026 (`song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 실온 다결정 Li 영률, 초음파 | 7.82 GPa | Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`) |
| 실온 Li 0.2 % offset 인장 항복 | 0.73–0.81 MPa | Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`) |
| Li\|LPSCl 대칭셀 5 MPa 무단락 시간 | >1000 h | Doux et al. 2020 (`doux2020_stack_pressure_assb`) |
| 상압 셀 Li₆PS₅Cl CCD | 0.05–0.10 mA cm−2 | Tron et al. 2023 (`tron2023_lpscl_ccd_ambient_pressure`) |
| 탄소/LPSCl 계면 인성, 400 MPa 압착 | 41 ± 5 J m⁻² | Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`) |
| 8 MPa 5 h 영전류 유지 최고 CCD | 4.8 mA/cm² | Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`) |
| Au·Ag 층 위 석출 Li 결정립 폭 | 30 µm | Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`) |
| 굵은 분말 LPSCl 셀 쿨롱 효율 | 79.9 % | Sandoval et al. 2025 (`sandoval2025_operando_xray_tomography_li_growth_stripping_anode_free`) |

### 아직 열린 문제

- Ag 인터레이어가 실제로 무엇을 바꾸는지는 아직 갈린다. Sandoval et al. 2023은 CE와 박리 끝 접촉이 좋아졌다고 보았다. Spencer-Jolly et al. 2023에서는 Ag가 CCD를 올리지 않았다. 합금이 박리 끝에 계면으로 돌아온다는 기전은 박리 뒤 단면 없이 내린 해석이다. Haslam et al. 2025는 합금 층의 효과를 비접합의 효과와 가르지 못했다. [근거: Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Spencer-Jolly et al. 2023 (`spencerjolly2023_ag_graphite_interlayer_operando_xrd`); Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`)]
- 적층압 아래에서 계면 공극을 닫는 Li 변형 기전은 정해지지 않았다. Masias et al. 2019는 실온 한 온도에서만 전위 상승 크리프를 재서 활성화 에너지가 없다. Shi et al. 2026은 고전 소성이라면 공극이 수 초 안에 닫혀야 한다며 Coble 확산 크리프를 제안했다. 검토 측은 이 제안을 자릿수 일치에 기댄 가설로 본다. [근거: Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`); Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`)]
- 하중 셀로 잰 압력 요동이 줄어드는 것이 좋은 신호인지 정해지지 않았다. Kang et al. 2026은 요동 감소를 설계의 이득으로 해석했다. Song et al. 2026은 요동 증가를 접촉 유지의 결과로 해석했다. [근거: Kang et al. 2026 (`kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode`); Song et al. 2026 (`song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb`); Lee et al. 2026 (`lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb`)]
- 우리 쪽 열린 질문이 하나 있다. LLZO에서는 도금이 균열 밑동부터 시작했다. 우리 LPSCl은 Li와 만나 Li₃P를 포함한 계면상을 만들므로, 도금 위치가 균열 끝으로 바뀌는지가 열려 있다. [근거: Kazyak et al. 2020 (`kazyak2020_li_penetration_ceramic_se_operando_microscopy`)]

### 먼저 읽을 논문

1. Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`) — 무음극 셀의 추가 과제와 압력의 세 층위를 정리한 Perspective라 다른 논문들의 위치를 먼저 잡아 준다.
2. Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`) — 뒤의 논문들이 기대는 Li 항복과 크리프 값의 원전이다.
3. Doux et al. 2020 (`doux2020_stack_pressure_assb`) — 적층압이 Li creep과 단락을 어떻게 잇는지 LPSCl에서 실험으로 정한 기준점이다.
4. Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`) — LPSC 무음극 셀에서 합금 층의 효과와 박리 끝 접촉 손실을 함께 다뤄 인터레이어 논문들의 출발점이 된다.
5. Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`) — Li 석출 위치를 계면 인성이라는 정량 역학 값과 연결했다.

## 이 장의 논문 (21편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `masias2019_li_metal_elastic_plastic_creep_properties` | Masias et al. 2019 | Elastic, plastic, and creep mechanical properties of lithium metal | 실온 다결정 Li은 E 7.82 GPa, 항복 0.73–0.81 MPa이고, 인장 크리프 지수 6.56의 전위 상승 크리프를 보인다. |
| `doux2020_stack_pressure_assb` | Doux et al. 2020 | Stack Pressure Considerations for Room‐Temperature All‐Solid‐State Lithium Metal Batteries | LPSCl 펠릿에 남은 공극으로 Li가 creep해 단락이 생기므로, 작동 적층압은 5 MPa가 최적이다. |
| `kazyak2020_li_penetration_ceramic_se_operando_microscopy` | Kazyak et al. 2020 | Li Penetration in Ceramic Solid Electrolytes: Operando Microscopy Analysis of Morphology, Propagation, and Reversibility | in-plane operando 관찰에서 Li 침투는 네 형태로 나뉘었고, 흔한 형태는 Li로 찬 균열로 전류에 비례해 자라며 단락 전 되돌려 뺄 수 있었다. |
| `wang2020_lithium_free_insitu_plating_llzo` | Wang et al. 2020 | Enabling “lithium-free” manufacturing of pure lithium metal solid-state batteries through in situ plating | 확산 접합한 집전체와 LLZO 사이에 Li 5 mAh cm⁻²를 손상 없이 도금할 수 있고, Li는 소수 핵이 옆으로 자라 합체한다. |
| `sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free` | Sandoval et al. 2023 | Structural and electrochemical evolution of alloy interfacial layers in anode-free solid-state batteries | Cu 위 Au·Ag 100 nm 층은 LPSC 무음극 셀에서 Li를 고르게 쌓고 박리 끝 접촉 손실을 줄이지만, 층 자체는 막으로 남지 않는다. |
| `spencerjolly2023_ag_graphite_interlayer_operando_xrd` | Spencer-Jolly et al. 2023 | Structural changes in the silver-carbon composite anode interlayer of solid-state batteries | Li는 흑연에 먼저 들어간 뒤 Ag와 화학적으로 합금되며, Ag는 CCD를 올리지 않고 집전체 쪽 석출층을 균일하게 만든다. |
| `tron2023_lpscl_ccd_ambient_pressure` | Tron et al. 2023 | Critical Current Density Measurements of Argyrodite Li₆PS₅Cl Solid Electrolyte at Ambient Pressure | 스택압 0.20–0.28 MPa의 상용 셀에서 Li₆PS₅Cl의 CCD는 낮고, 셀 지그와 Li 표면 상태가 값을 크게 흔든다. |
| `becker2025_li_microstructure_steel_lpscl_anode_free` | Becker et al. 2025 | Microstructure of Lithium Metal Electrodeposited at the Steel\|Li₆PS₅Cl Interface in “Anode‐Free” Solid‐State Batteries | 강철과 Li₆PS₅Cl 사이에 석출된 리튬의 최종 결정립 폭은 전류밀도보다 실제 리튬 층 두께가 더 잘 설명했다. |
| `chatterjee2025_diffuse_interface_metal_anode_void_model` | Chatterjee et al. 2025 | A Diffuse-Interface Model for Predicting the Evolution of Metallic Negative Electrodes and Interfacial Voids in Solid-State Batteries with Homogeneous and Polycrystalline Solid Electrolyte Separators | Na \| NBA 상장 모델에서 공극은 가장자리 Na 플럭스 집중으로 계면을 따라 자라고, SE 결정립계 전도도의 영향은 작다. |
| `haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free` | Haslam et al. 2025 | The Effect of Alloying Interlayers on Lithium Anode Morphology and Microstructure in “Anode-Free” Solid-State Batteries | 접합 안 한 Cu와 Au·Ag 100 nm 층 조합은 LLZO 위 Li를 단락 없이 고르게 도금했지만 합금 층만의 효과로 가를 수는 없다. |
| `liao2025_interfacial_adhesion_li_plating_carbon_interlayer` | Liao et al. 2025 | Effects of Interfacial Adhesion on Lithium Plating Location in Solid‐State Batteries with Carbon Interlayers | 탄소 인터레이어와 LPSCl 계면의 인성이 ≈10 J m⁻²를 넘으면 Li가 집전체 쪽에만 석출된다 |
| `moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure` | Moradi et al. 2025 | Cathode chemomechanics controls Li metal solid-state battery performance under low stack pressures | 1 MPa에서 충전 때 팽창하는 양극을 쓴 셀은 방전 중 리튬 계면에 공극을 보였지만, 수축하는 양극을 쓴 셀에서는 공극이 보이지 않았다. |
| `sandoval2025_electro_chemo_mechanics_anode_free_ssb` | Sandoval et al. 2025 | Electro-chemo-mechanics of anode-free solid-state batteries | 무음극 전고체전지에서는 CC 접촉과 방전 끝 국부 Li 고갈이 수명을 정하고, 인터레이어가 저압 운전의 핵심 레버로 제시된다. |
| `sandoval2025_operando_xray_tomography_li_growth_stripping_anode_free` | Sandoval et al. 2025 | Visualizing diverse lithium growth and stripping behaviors in anode-free solid-state batteries with operando X-ray tomography | 굵은 분말의 고분극 셀은 Li로 찬 균열을 계면 전체에 키웠다. 고운 분말의 저분극 셀은 평평한 Li 막을 쌓다가 고전류에서 가장자리 필라멘트로 단락했다. |
| `becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free` | Becker et al. 2026 | Microstructure of electrodeposited lithium and its evolution during cycling when using metal interlayers in “anode-free” solid-state batteries | Au와 Ag 층은 석출 Li 결정립을 잘게 하고, 박리하면 순수 Li는 다시 작아지지만 합금된 Li는 미세구조가 얼어 있다. |
| `choi2026_elastomeric_li_metal_anode` | Choi et al. 2026 | High‐Performance Elastomeric Lithium Metal Anodes Enabled by a Lithiophilic Monolayer‐Assembled Nano‐Crumpled Micro‐Concave Architecture | 부드러운 PDMS 집전체에 이중 주름 구조와 TREN 단분자층을 더하면 Li 핵생성 과전위가 낮아지고 덴드라이트가 억제된다. |
| `hamann2026_llzo_bilayer_porosity_asr_dendrite_ccd` | Hamann et al. 2026 | Effects of LLZO Microstructure Porosity, LLZO/Li‐Metal Interfacial Polarization Resistance, and Applied Areal Current Density on Li‐Metal Dendrite Formation in LLZO Bilayer Symmetric Cells | 다공 계면은 계면 과전압을 낮춰 CCD를 올리지만, 이중층 경계의 국소 이온전류 증폭은 내부 덴드라이트 위험을 키운다. |
| `kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode` | Kang et al. 2026 | Stress‐Regulated Li Plating in Hybrid Ag–Carbon/Carbon Nanofiber Anodes for Durable All‐Solid‐State Batteries | 은·탄소층에 20 µm 탄소나노섬유층을 더하자 몰드 셀의 충방전 압력 요동이 2.3에서 1.6 MPa로 줄었다. |
| `lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb` | Lee et al. 2026 | Coupling electrolyte mechanical reinforcement and interfacial stress relaxation for near-ambient sulfide all-solid-state lithium metal batteries | 고분자로 전해질 입계를 메우고 리튬 뒤에 다공 탄소 천을 댄 대칭셀은 상온 0.3 MPa에서 1000 h 동안 단락되지 않았다. |
| `shi2026_argyrodite_stack_pressure_viscoplastic_deformation` | Shi et al. 2026 | Stack pressure effects and viscoplastic deformation in argyrodite solid-state electrolyte | 영전류 유지가 수 시간에 걸쳐 Li\|Li₆PS₅Cl 계면 공극을 닫아 CCD를 높이며, 원문은 이를 Li 확산 크리프로 해석한다. |
| `song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb` | Song et al. 2026 | Chemomechanically Adaptive MXene–Si–Ag Dual‐Seed Interlayer Enabling Low‐Pressure Sulfide all‐Solid‐State Batteries | 운전압을 ≈0.21 MPa로 추정한 코인셀에서 이중 씨앗 층은 첫 쿨롱 효율을 72.1 %에서 82.7 %로 높였다. |
