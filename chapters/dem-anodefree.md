# 무음극 · 리튬 금속 음극

전극 미세구조 · 공정 · 장 `dem-anodefree` · 논문 22편 · 읽기 카드 22편

> 무음극(anode-free) 셀의 Li 석출 · 박리와 공극, 합금 · Ag–C · 탄소 인터레이어, Li 금속의 역학(탄성 · 소성 · 크리프)과 전해질 침투, 적층압.

## 장 서문 — 무음극 셀의 수명은 접촉과 방전 끝 Li 고갈이 정한다

*읽기 카드 22편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-24*

무음극과 Li 금속 음극 셀에서 Li가 어디에 쌓이는지, 박리 끝에 접촉이 어떻게 무너지는지, 적층압과 인터레이어가 그 과정을 어떻게 바꾸는지를 묻는 논문들이 모였다. [근거: Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`); Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Doux et al. 2020 (`doux2020_stack_pressure_assb`)]

운전 적층압은 너무 높으면 Li가 전해질 공극으로 흘러 단락을 앞당기고, 너무 낮으면 접촉을 잃는다는 양쪽 제약이 실험으로 확인되었다. [근거: Doux et al. 2020 (`doux2020_stack_pressure_assb`); Liang et al. 2026 (`liang2026_stacking_pressure_anode_free_ssb_three_electrode_interface_fem`); Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`)]

인터레이어가 핵생성 과전압, 석출 위치, 결정립을 바꾼다는 결과는 쌓였다. 그러나 대부분 셀 하나와 조건 하나의 값이고, 기전 설명은 측정보다 해석에 기대고 있다. [근거: Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`); Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`); Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`); Spencer-Jolly et al. 2023 (`spencerjolly2023_ag_graphite_interlayer_operando_xrd`)]

### 적층압은 얼마가 맞나

운전 적층압은 압력 축의 양 끝에서 서로 다른 고장을 낳는다. Doux et al. 2020은 Li₆PS₅Cl 대칭셀에서 압력이 높을수록 Li가 펠릿 공극으로 creep해 단락이 빨라졌다고 보고했다. 같은 연구에서 5 MPa로 운전한 셀은 >1000 h 동안 단락이 없었다. Liang et al. 2026의 무음극 셀에서는 압력을 걸지 않은 셀이 첫 충전 중 단락했고, 가장 높은 압력의 셀은 둘째 충전부터 과충전했다. 원문은 이를 Li 크리프와 침투가 만든 연한 단락으로 읽었다. [근거: Doux et al. 2020 (`doux2020_stack_pressure_assb`); Liang et al. 2026 (`liang2026_stacking_pressure_anode_free_ssb_three_electrode_interface_fem`)]

압력이 어느 계면을 더 돕는지는 비교 기준에 따라 답이 달라진다. Liang et al. 2026은 운전압을 2에서 10 MPa로 올리자 첫 충전 끝 계면 저항이 비율로 음극에서 더 크게 줄었다며, 압력이 주로 음극을 돕는다고 적었다. 검토 측은 같은 원문 값의 절대 감소로는 양극이 더 크고, 비교 숫자가 3 전극 셀 한 쌍에서 나왔다고 본다. 저압을 내세운 Lee et al. 2026과 Song et al. 2026도 제조 단계에서는 각각 500 MPa와 497 MPa로 압착했고, 코인셀 운전압은 실측이 아닌 스프링 계산이나 토크 보정으로 얻은 추정값이다. Tron et al. 2023은 스택압이 비슷한 상용 셀 사이에서도 지그와 Li 표면 상태에 따라 CCD가 크게 흔들린다고 보고했다. [근거: Liang et al. 2026 (`liang2026_stacking_pressure_anode_free_ssb_three_electrode_interface_fem`); Lee et al. 2026 (`lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb`); Song et al. 2026 (`song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb`); Tron et al. 2023 (`tron2023_lpscl_ccd_ambient_pressure`)]

### Li는 어떻게 흐르나

Li 금속은 실온에서 아주 낮은 응력에 항복하고 크리프하지만, 계면의 시간 규모를 정하는 기전은 논문마다 다르게 설명된다. Masias et al. 2019는 실온 다결정 Li의 인장 항복을 0.73–0.81 MPa, 인장 크리프 응력 지수를 6.56으로 쟀고 전위 상승 크리프로 해석했다. Shi et al. 2026은 문헌 항복값이라면 접촉 FEM에서 공극이 수 초 안에 닫혀야 하는데 실제로는 수 시간이 걸렸다고 적었다. 원문은 닫힘을 Li의 Coble 확산 크리프로 해석했고, 검토 측은 이것이 직접 측정 없는 가설이라고 본다. Masias et al. 2019는 실온 한 온도만 재서 활성화 에너지를 얻을 수 없다. [근거: Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`); Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`)]

Li는 전해질의 기존 공극을 채우기도 하고 새 균열을 열며 들어가기도 한다. Doux et al. 2020은 370 MPa로 눌러도 남은 펠릿 공극으로 Li가 creep해 돌출부를 만들고, 그곳에서 dendrite가 자란다고 보았다. Kazyak et al. 2020은 Al-LLZO에서 흔한 침투 형태가 Li로 찬 균열이고 그 성장 속도가 전류에 비례한다고 보고했으며, 원문은 균열 전파가 기계적으로 구동된다고 결론냈다. Sandoval et al. 2025의 operando CT 연구는 굵은 분말 Li₆PS₅Cl 셀에서 Li로 찬 균열이 원래 기공을 채우지 않고 그 옆에서 새로 났다고 적었다. 검토 측은 두 침투 연구의 결론을 각각 셀 하나 수준의 정성 근거와 여러 변수가 함께 바뀐 상관으로 본다. [근거: Doux et al. 2020 (`doux2020_stack_pressure_assb`); Kazyak et al. 2020 (`kazyak2020_li_penetration_ceramic_se_operando_microscopy`); Sandoval et al. 2025 (`sandoval2025_operando_xray_tomography_li_growth_stripping_anode_free`)]

### 합금 박막이 하는 일

Au와 Ag 박막은 핵 과전압 골을 없애고 석출 Li를 고르게 하지만, 층 자체는 막으로 남지 않는다. Sandoval et al. 2023은 Li₆PS₅Cl 반쪽 셀에서 맨 Cu만 18 mV의 핵 과전압을 보였고 Au·Ag 층 셀의 CE가 더 높았다고 적었다. Haslam et al. 2025는 LLZO 위 Li의 높낮이 편차가 ±17.5에서 ±3.5 µm로 줄었다고 적었지만, 검토 측은 대조 셀만 확산 접합해 합금 층 효과와 비접합 효과를 가를 수 없다고 본다. 세 연구는 Au가 Li–Au 입자로 남고 Ag는 Li에 녹는다는 데서 일치한다. 다만 Au 입자의 자리는 Sandoval et al. 2023의 LPSC 셀에서 두 계면에 약 절반씩, Haslam et al. 2025의 LLZO 셀에서 Cu|Li 계면을 따라 남았다고 다르게 적혀 있다. [근거: Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`); Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`)]

석출 Li의 결정립 크기는 층 종류와 층 두께가 함께 정한다. Becker et al. 2026은 평균 결정립 폭이 Ti 위 136 µm에서 Au와 Ag 위 30 µm로 줄었다고 적었다. Becker et al. 2025는 인터레이어 없는 강철 위에서도 면용량을 늘리면 평균 결정립 폭이 16 µm에서 194 µm로 커져, 전류밀도보다 층 두께가 폭을 더 잘 설명한다고 보고했다. Haslam et al. 2025에서는 평균 차가 표준편차 안이어서, 검토 측은 결정립이 작아졌다기보다 분포가 넓어졌다고 써야 한다고 본다. Becker et al. 2026의 박리 시험에서 순수 Li는 결정립이 다시 작아졌지만 합금된 Li는 줄지 않았고, 원문은 이를 미세구조가 얼었다고 해석했다. [근거: Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`); Becker et al. 2025 (`becker2025_li_microstructure_steel_lpscl_anode_free`); Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`)]

### Li는 어디에 쌓이나

탄소를 포함한 인터레이어에서 Li가 SE 쪽에 쌓일지 집전체 쪽에 쌓일지는 계면 점착과 전류가 가른다. Liao et al. 2025는 탄소층/LPSCl 계면 인성 Γ가 ≈10 J m⁻²를 넘으면 Li가 집전체 쪽에만 석출됐다고 보고했다. 검토 측은 Γ가 탄소/PVDF 층 안의 소산을 포함한 실용 인성이고, 문턱을 가두는 측정 구간이 넓다고 본다. Spencer-Jolly et al. 2023은 Ag–흑연층에서 Li가 흑연에 먼저 들어간 뒤 Ag와 화학적으로 합금되고, Li 금속은 인터레이어와 집전체 사이에 생긴다고 적었다. 같은 연구에서 Ag는 CCD를 올리지 않았고, 흑연 단독층과 Ag–흑연층 모두 2.5 mA cm⁻²에서 단락했다. [근거: Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`); Spencer-Jolly et al. 2023 (`spencerjolly2023_ag_graphite_interlayer_operando_xrd`)]

집전체 쪽에 다공 공간을 두어 석출 Li를 받는 설계는 단락과 압력 요동을 다르게 바꾼다. Kang et al. 2026은 Ag–C층 위에 20 µm CNF층을 더하자 몰드 셀의 압력 요동이 2.3에서 1.6 MPa로 줄었다고 보고했다. Lee et al. 2026은 탄소 천의 기공이 석출 때 메워지고 박리 때 비는 것을 단층촬영으로 보였지만, 검토 측 비교로는 한 사이클 안의 압력 폭이 니켈박보다 오히려 컸다. Song et al. 2026에서도 중간층을 넣은 셀의 압력 요동이 더 컸고, 원문은 접촉이 유지되어 음극 부피 변화가 하중 셀에 더 잘 전달된 결과로 해석했다. 검토 측은 하중 셀의 요동이 셀 전체의 변형이 틀에 함께 전달된 결과라서, 그 크기만으로 국소 응력이나 접촉 개선을 말할 수 없다고 본다. [근거: Kang et al. 2026 (`kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode`); Lee et al. 2026 (`lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb`); Song et al. 2026 (`song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb`)]

### 박리 끝 공극

무음극 셀에서는 전체 전류가 낮아도 박리 끝에 Li가 국부적으로 고갈되어 공극이 생긴다. Sandoval et al. 2023은 박리 뒤 맨 Cu의 계면 저항 R₂가 3.5에서 27 Ω cm²로 커졌고, Ag 층은 사이클마다 1 Ω cm² 미만씩만 늘었다고 적었다. 원문은 이를 기하학적 고갈이 만든 무음극 고유의 공극이라 불렀다. Sandoval et al. 2025의 Perspective는 이 기전을 무음극 고유의 고장으로 정리했고, 검토 측은 그 근거가 한 편에 기대어 독립 재현이 필요하다고 본다. [근거: Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`)]

공극의 성장과 닫힘은 서로 다른 계와 방법으로 다뤄졌다. Chatterjee et al. 2025의 Na 상장 모델은 공극이 가장자리 플럭스 집중으로 계면을 따라 팬케이크 꼴로 자란다고 보였지만, 검토 측은 계면 폭만 바꿔도 결정립계 효과보다 결과가 크게 바뀐다고 지적한다. Shi et al. 2026은 Li₆PS₅Cl 대칭셀에서 영전류 유지 동안 공극이 수 시간에 걸쳐 닫히며 CCD가 올랐다고 보고했다. Moradi et al. 2025는 1 MPa에서 충전 때 수축하는 양극을 쓴 셀만 방전 중 공극 징후를 보이지 않았다고 적었고, 방전 때 팽창하는 양극이 빈 자리를 메운다는 가설을 냈다. 검토 측은 이 가설을 리튬의 변형 속도와 정량적으로 잇는 국부 응력 측정이 없다고 지적한다. [근거: Chatterjee et al. 2025 (`chatterjee2025_diffuse_interface_metal_anode_void_model`); Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`); Moradi et al. 2025 (`moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 실온 다결정 Li 영률(초음파) | 7.82 GPa | Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`) |
| 실온 Li 0.2 % offset 인장 항복 | 0.73–0.81 MPa | Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`) |
| 5 MPa Li 대칭셀 무단락 시간 | >1000 h | Doux et al. 2020 (`doux2020_stack_pressure_assb`) |
| 상압 셀 Li₆PS₅Cl CCD 범위 | 0.05–0.10 mA cm−2 | Tron et al. 2023 (`tron2023_lpscl_ccd_ambient_pressure`) |
| 탄소/LPSCl 인성, 400 MPa 압착 | 41 ± 5 J m⁻² | Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`) |
| Au·Ag 층 위 Li 평균 결정립 폭 | 30 µm | Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`) |
| 8 MPa 5 h 유지 최고 셀 CCD | 4.8 mA/cm² | Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`) |
| Ag–C 위 CNF 두께별 압력 요동 | 2.3 / 2.0 / 1.6 MPa | Kang et al. 2026 (`kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode`) |

### 아직 열린 문제

- 계면 공극을 닫는 Li 변형이 전위 상승 크리프인지 Coble 확산 크리프인지는 정해지지 않았다. 실온 한 온도의 측정만 있어 활성화 에너지가 없고, 확산 크리프 해석은 직접 측정 없는 가설로 남아 있다. [근거: Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`); Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`)]
- 인터레이어의 이득이 합금 층 자체에서 오는지는 분리되지 않았다. 집전체 접합 여부, 분말과 두께, Si 함량과 전류율이 함께 바뀐 비교가 많고 조건당 셀이 하나인 경우가 대부분이다. [근거: Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`); Sandoval et al. 2025 (`sandoval2025_operando_xray_tomography_li_growth_stripping_anode_free`); Song et al. 2026 (`song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb`); Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`)]
- Li 석출 위치를 가르는 계면 인성 문턱이 정확히 어디인지, 그리고 전류가 높아질 때 그 문턱이 유지되는지는 열려 있다. 문턱은 두 탄소계의 성근 측정점에서 요약되었고, 고율에서는 흑연 삽입 속도가 단락 전류를 정한다는 보고가 따로 있다. [근거: Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`); Spencer-Jolly et al. 2023 (`spencerjolly2023_ag_graphite_interlayer_operando_xrd`)]
- 저압 운전 결과의 압력은 대부분 추정값이라 셀 사이 비교의 기준이 없다. 스프링 계산과 토크 보정값이 서로 다르고 순환 중 실측이 없으며, 같은 스택압에서도 지그에 따라 CCD가 크게 달라졌다. [근거: Lee et al. 2026 (`lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb`); Song et al. 2026 (`song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb`); Tron et al. 2023 (`tron2023_lpscl_ccd_ambient_pressure`); Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`)]

### 먼저 읽을 논문

1. Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`) — 무음극 셀의 추가 과제와 압력 층위, 인터레이어를 한 틀로 정리해 나머지 논문의 위치를 잡아 준다.
2. Doux et al. 2020 (`doux2020_stack_pressure_assb`) — 적층압이 Li creep과 단락을 어떻게 바꾸는지를 LPSCl에서 압력을 실측하며 보인 출발점이다.
3. Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`) — 공극과 침투 논의에서 반복해 인용되는 Li 금속의 탄성, 항복, 크리프 값의 원전이다.
4. Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`) — LPSC 무음극 셀에서 Au·Ag 층의 효과와 박리 끝 고유 공극 개념을 함께 다룬다.
5. Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`) — 계면 점착을 정량해 Li 석출 위치와 잇는 유일한 측정이라 탄소 인터레이어 논의의 기준이 된다.

## 이 장의 논문 (22편)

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
| `liang2026_stacking_pressure_anode_free_ssb_three_electrode_interface_fem` | Liang et al. 2026 | Stacking Pressure‐Driven Interfacial Dynamics in Anode‐Free Solid‐State Lithium Batteries | 적층 압력을 2에서 10 MPa로 올리면 두 계면이 모두 좋아지고 음극의 상대 감소가 크지만, 그 결론은 상대 비율과 셀 한 쌍에 기댄다. |
| `shi2026_argyrodite_stack_pressure_viscoplastic_deformation` | Shi et al. 2026 | Stack pressure effects and viscoplastic deformation in argyrodite solid-state electrolyte | 영전류 유지가 수 시간에 걸쳐 Li\|Li₆PS₅Cl 계면 공극을 닫아 CCD를 높이며, 원문은 이를 Li 확산 크리프로 해석한다. |
| `song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb` | Song et al. 2026 | Chemomechanically Adaptive MXene–Si–Ag Dual‐Seed Interlayer Enabling Low‐Pressure Sulfide all‐Solid‐State Batteries | 운전압을 ≈0.21 MPa로 추정한 코인셀에서 이중 씨앗 층은 첫 쿨롱 효율을 72.1 %에서 82.7 %로 높였다. |
