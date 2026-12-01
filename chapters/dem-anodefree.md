# 무음극 · 리튬 금속 음극

전극 미세구조 · 공정 · 장 `dem-anodefree` · 논문 17편 · 읽기 카드 17편

> 무음극(anode-free) 셀의 Li 석출 · 박리와 공극, 합금 · Ag–C · 탄소 인터레이어, Li 금속의 역학(탄성 · 소성 · 크리프)과 전해질 침투, 적층압.

## 장 서문 — 무음극 셀의 수명은 계면 접촉과 방전 끝 Li 고갈이 정한다

*읽기 카드 17편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01*

무음극 전고체전지는 Li를 맨 집전체 위에 처음 석출하고 방전 끝에 거의 다 벗겨야 해서, 집전체 접촉과 방전 끝의 국부 Li 고갈이 수명을 정한다. [근거: Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`)]

Li 금속은 아주 낮은 응력에서 항복하고 크리프하므로 적층압과 유지 시간으로 계면 접촉을 되살릴 수 있지만, 압력이 크면 Li가 전해질 공극으로 흘러 단락을 부른다. [근거: Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`); Doux et al. 2020 (`doux2020_stack_pressure_assb`); Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`)]

합금 층과 탄소계 층은 석출을 고르게 하거나 석출 위치를 바꾸지만, 그 이득이 층 자체에서 오는지는 셀 하나 수준의 실험과 측정되지 않은 기전에 기대고 있다. [근거: Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`); Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`); Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`)]

### 적층압의 창

적층압은 Li와 고체전해질의 접촉을 지키지만, 지나치면 무른 Li를 전해질 공극으로 밀어 넣는다. Masias et al. 2019는 실온 다결정 Li가 0.73–0.81 MPa에서 항복하고 전위 상승으로 크리프한다고 보고했다. Doux et al. 2020의 Li₆PS₅Cl 대칭셀은 적층압이 높을수록 빨리 단락했고, 5 MPa에서는 1000 h 넘게 단락이 없었다. 원문은 cold-press 펠릿에 남은 공극으로 Li가 creep해 돌출부를 만들고, 그 자리에서 dendrite가 자란다고 해석했다. 압력을 내린 뒤에도 임피던스가 낮게 남자, 원문은 높은 압력으로 접촉을 만들고 낮은 압력으로 운용하는 전략을 내놓았다. [근거: Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`); Doux et al. 2020 (`doux2020_stack_pressure_assb`)]

실용 셀이 걸 수 있는 적층압은 낮고, 운전 중에는 Li 석출이 그 압력을 흔든다. Sandoval et al. 2025의 Perspective는 실용 셀에서 > ~1 MPa를 걸기 어렵다고 적었고, 이 한계는 제조 압착이나 실험실 운전 적층압과 층위가 다른 압력이다. Kang et al. 2026의 셀에서는 양극 면적 용량을 올리자 압력 요동 ΔP가 1.1에서 2.4 MPa로 커졌고, 요동이 가장 큰 셀만 단락했다. 치밀 Ag–C 층에 다공 탄소나노섬유(CNF) 층을 더하면 ΔP가 1.6 MPa까지 내려갔지만, 두 층 가운데 하나만 두면 요동이 줄지 않았다. 검토 측은 ΔP가 스택 압력 위에 얹힌 상대값이고 그 크기를 셀과 틀의 순응이 정한다고 본다. [근거: Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`); Kang et al. 2026 (`kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode`)]

### 박리 끝 공극

무음극 셀에서는 방전 끝에 Li가 고르지 않게 벗겨지며, 전체 전류가 낮아도 계면 공극이 생긴다. Sandoval et al. 2023에서 맨 Cu의 박리 뒤 계면 저항 R₂는 3.5에서 27 Ω cm²로 커졌다. 원문은 박리 끝의 저주파 원호를 접촉 손실이 만든 수축 저항으로 읽고, 이를 무음극 고유의 공극이라 불렀다. Sandoval et al. 2025의 Perspective도 남은 Li 섬으로 전류가 몰려 공극이 커진다고 정리했지만, 검토 측은 이 기전이 한 편의 1차 연구에 기댄다고 본다. LLZO 셀에서도 빠른 탈리는 계면에 공극을 만들었고, Wang et al. 2020에서는 다시 도금하면 단면이 원래 모양으로 돌아왔다. [근거: Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`); Kazyak et al. 2020 (`kazyak2020_li_penetration_ceramic_se_operando_microscopy`); Wang et al. 2020 (`wang2020_lithium_free_insitu_plating_llzo`)]

공극이 자라고 닫히는 기전은 아직 모형과 가설의 단계에 있다. Chatterjee et al. 2025의 Na | NBA 상장 모델에서 박리 중 공극은 가장자리에 몰린 Na 플럭스 때문에 계면을 따라 팬케이크처럼 자라며 가속했다. 검토 측은 계면 폭을 0.5에서 0.7 µm로 넓히기만 해도 공극 크기가 13 % 줄어, 원문이 10 % 이하로 본 결정립계 효과보다 크다고 지적한다. Shi et al. 2026은 Li|Li₆PS₅Cl 대칭셀에서 영전류 유지 동안 계면 공극이 수 시간에 걸쳐 닫히고 CCD가 오른다고 보고했다. 공극이 닫히는 동안 계면 저항 R_SEI+CT도 함께 줄었다. [근거: Chatterjee et al. 2025 (`chatterjee2025_diffuse_interface_metal_anode_void_model`); Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`)]

### Li 침투의 경로

LLZO와 Li₆PS₅Cl 모두에서 Li는 Li로 찬 균열의 꼴로 전해질에 들어갔고, 그 균열은 일부 되돌릴 수 있었다. Kazyak et al. 2020은 in-plane LLZO 셀에서 straight 균열의 성장 속도가 전류에 비례하고, 침투한 Li를 단락 전에 거의 다 되돌려 뺄 수 있음을 보였다. operando CT를 쓴 Sandoval et al. 2025에서는 굵은 분말 셀의 기공+균열 부피가 +73 % 늘었고, 한 주기 뒤에도 새 균열 부피의 ≈ 20 %가 남았다. 두 연구 모두 박리 때 Li로 찬 균열이 끝부터 줄었다. 검토 측은 두 연구 모두 셀 하나 수준의 정량이고, Li로 찬 균열이라는 판정도 정성 관찰이나 기하 정황에 기댄다고 본다. [근거: Kazyak et al. 2020 (`kazyak2020_li_penetration_ceramic_se_operando_microscopy`); Sandoval et al. 2025 (`sandoval2025_operando_xray_tomography_li_growth_stripping_anode_free`)]

전해질 속 기공이 Li의 길인지는 연구마다 다르게 그려진다. Doux et al. 2020은 cold-press 펠릿의 연결 공극으로 Li가 creep해 들어가 dendrite가 자란다고 해석했다. operando CT를 쓴 Sandoval et al. 2025에서는 새 균열이 원래 기공을 채우지 않고 그 옆에서 났지만, 원문은 기공으로 자라는 경로를 배제하지는 않았다. 이 관찰은 연결 기공을 Li 길로 두는 우리 DEM 가정의 반례다. Hamann et al. 2026은 LLZO 시뮬레이션에서 기공을 Li로 채운 다공 계면이 계면 덴드라이트 CCD를 올리지만, 기공률을 올리면 치밀층과의 경계에서 국소 이온전류가 커져 내부 덴드라이트 위험이 는다고 적었다. [근거: Doux et al. 2020 (`doux2020_stack_pressure_assb`); Sandoval et al. 2025 (`sandoval2025_operando_xray_tomography_li_growth_stripping_anode_free`); Hamann et al. 2026 (`hamann2026_llzo_bilayer_porosity_asr_dendrite_ccd`)]

### 인터레이어의 역할

Au와 Ag 층은 Li 핵 과전압 골을 없애고 석출 Li를 고르게 하지만, 층 자체는 막으로 남지 않는다. Sandoval et al. 2023의 LPSC 반쪽 셀에서 10 사이클 평균 CE는 Ag 99.06 %, Au 99.12 %였다. Ag는 세 편 모두에서 Li에 녹는다고 보고되었지만, Au 입자가 남는 자리는 서로 다르게 적혔다. Sandoval et al. 2023은 Li–Au 입자가 Cu–Li 계면과 Li–전해질 계면에 약 절반씩 남는다고 적었고, Haslam et al. 2025는 LLZO 위에서 Li₁₅Au₄ 입자가 Cu|Li 계면을 따라 남는다고 보았다. Ti 위에 층을 둔 Becker et al. 2026은 Li₁₅Au₄ 입자가 Li 층에 흩어져 입계를 붙잡는다고 해석했다. [근거: Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`); Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`)]

탄소계 층을 둔 셀에서 Li가 집전체 쪽에 쌓이는지는 층과 고체전해질의 붙음에 따라 갈렸다. Liao et al. 2025는 탄소 층과 LPSCl 계면의 인성 Γ가 ≈10 J m⁻²를 넘으면 Li가 집전체 쪽에만 석출된다고 결론지었다. Kang et al. 2026에서도 다공 CNF 층만 둔 셀은 Li가 LPSCl과 CNF 사이에 층으로 모였고, 원문은 그 까닭을 황화물 고체 전해질과 CNF 층의 접촉 부족으로 들었다. Spencer-Jolly et al. 2023의 Ag–흑연 층에서는 Li가 흑연에 먼저 들어간 뒤 Ag와 화학적으로 합금되고, 남는 Li 금속은 인터레이어와 집전체 사이에 생겼다. 다만 Ag는 단락 전류를 올리지 않아, 60 °C에서 흑연 단독층과 Ag–흑연층 모두 2.0 mA cm⁻²에서 안정하고 2.5 mA cm⁻²에서 단락했다. [근거: Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`); Kang et al. 2026 (`kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode`); Spencer-Jolly et al. 2023 (`spencerjolly2023_ag_graphite_interlayer_operando_xrd`)]

### 결정립을 정하는 것

석출 Li의 결정립 폭을 정하는 변수로 층 두께와 금속 층의 합금 거동이 제시되었다. Becker et al. 2025는 강철 위에서 면용량을 늘리자 평균 결정립 폭이 16 µm에서 194 µm로 커졌지만, 전류밀도를 바꿔도 폭은 일관되게 줄지 않았다고 보고했다. 원문은 입계 면적을 줄이는 성장이 층 두께를 결정립 폭의 척도로 만든다고 해석했다. Becker et al. 2026에서는 Ti 위 136 µm이던 평균 결정립 폭이 Au와 Ag 층 위에서 30 µm로 줄었다. 반면 LLZO 위에서 잰 Haslam et al. 2025에서는 평균 차가 표준편차 안이어서, 검토 측은 이를 결정립 감소가 아니라 분포 확대로 읽는다. [근거: Becker et al. 2025 (`becker2025_li_microstructure_steel_lpscl_anode_free`); Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`); Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`)]

박리는 순수 Li와 합금된 Li의 결정립에 반대로 작용했다. Becker et al. 2026에서 Ti와 Bi 위 순수 Li는 박리 뒤 결정립이 다시 작아졌지만, Au와 Ag 위 Li는 평균 폭이 오히려 늘어 원문은 미세구조가 얼었다고 해석했다. Ag 층으로 10번 사이클하자 결정립이 잘게 쪼개졌고, 박리 가능량은 도금량의 90–95 %였다. 검토 측은 조건당 셀과 단면이 하나뿐이라 Au와 Ag의 미세화만 단단하다고 본다. 같은 면용량에서도 인터레이어가 피복 면적만 늘리면 층이 얇아져 결정립이 작아질 수 있어, 우리 금속 인터레이어 비교에서는 실제 리튬 층 두께를 맞춘 뒤 결정립 폭을 견줄 수 있다. [근거: Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`); Becker et al. 2025 (`becker2025_li_microstructure_steel_lpscl_anode_free`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 실온 다결정 Li의 인장 항복 응력 | 0.73–0.81 MPa | Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`) |
| Li₆PS₅Cl 대칭셀 5 MPa 무단락 시간 | >1000 h | Doux et al. 2020 (`doux2020_stack_pressure_assb`) |
| LPSCl 무음극 셀 부피 에너지밀도 | 1,435 Wh l⁻¹ | Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`) |
| LPSC 셀 합금 층 10 사이클 평균 CE | Ag 99.06 %, Au 99.12 % | Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`) |
| 탄소 층과 LPSCl 계면의 석출 위치 문턱 Γ | ≈10 J m⁻² | Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`) |
| Au와 Ag 층 위 석출 Li 평균 결정립 폭 | 30 µm | Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`) |
| 양극 면적 용량별 스택 압력 요동 ΔP | 1.1 / 1.8 / 2.4 MPa | Kang et al. 2026 (`kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode`) |
| Li\|LPSCl 8 MPa, 5 h 유지 최고 CCD | 4.8 mA/cm² | Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`) |

### 아직 열린 문제

- 합금 층의 이득이 층 자체에서 오는지는 가려지지 않았다. 검토 측은 Haslam et al. 2025가 대조 셀만 확산 접합해 합금 층의 효과와 접합 여부가 함께 바뀌었다고 본다. Sandoval et al. 2023의 합금이 박리 끝에 계면으로 돌아온다는 기전도 검토 측은 박리 뒤 단면 없이 내린 해석으로 본다. Becker et al. 2026의 미세구조가 얼었다는 가설도 10 mAh cm⁻²만 도금한 Au와 Ag 시료가 없어 직접 시험되지 않았다. [근거: Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`); Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`)]
- 공극을 닫는 Li 변형의 기전은 정해지지 않았다. Masias et al. 2019는 벌크 인장 크리프를 전위 상승으로 해석했지만, 실온 한 온도만 재 활성화 에너지가 없다. Shi et al. 2026의 접촉 FEM은 Li의 고전 소성이라면 공극이 수 초 안에 닫힌다고 내, 관찰된 수 시간 규모와 맞지 않았다. 원문은 닫힘을 Coble 확산 크리프로 해석했지만, 검토 측은 SEI 경화와 Coble 지배를 직접 측정 없는 가설로 본다. [근거: Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`); Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`)]
- Li 친화성과 점착의 잣대가 맞춰지지 않았다. Sandoval et al. 2025의 Perspective는 계산이 친Li로 본 Cu₂O가 Li와 만나 잘 젖지 않는 Li₂O로 바뀐다고 적었다. Wang et al. 2020의 박리 점착 1–10 J m⁻²는 상한이고 Liao et al. 2025의 Γ는 소산이 섞인 실용 인성이라 W_ad와 견주지 않는다. Wang et al. 2020이 0으로 둔 두 점착 항은 우리 DFT가 낼 수 있다. [근거: Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`); Wang et al. 2020 (`wang2020_lithium_free_insitu_plating_llzo`); Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`)]
- LLZO에서 얻은 결과가 Li와 반응하는 Li₆PS₅Cl에서도 성립하는지는 열려 있다. Kazyak et al. 2020의 LLZO에서는 도금이 균열 밑동부터 일어나, 원문은 균열 벽을 전자 통로가 아니라고 보았다. Li₃P를 포함한 계면상이 생기는 우리 LPSCl에서 도금 위치가 균열 끝으로 바뀌는지는 우리 쪽 열린 질문이다. Wang et al. 2020의 CE가 원리상 100 %라는 주장도 LPSCl에는 성립하지 않는다. [근거: Kazyak et al. 2020 (`kazyak2020_li_penetration_ceramic_se_operando_microscopy`); Wang et al. 2020 (`wang2020_lithium_free_insitu_plating_llzo`)]

### 먼저 읽을 논문

1. Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`) — 무음극 셀의 첫 석출 조건, 방전 끝 공극, 인터레이어를 한 틀로 묶은 Perspective라 장 전체의 쟁점을 먼저 잡을 수 있다.
2. Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`) — Li 금속의 탄성, 항복, 크리프를 같은 Li 묶음에서 잰 원전이라 뒤 논문들의 크리프 논의를 읽는 기준이 된다.
3. Doux et al. 2020 (`doux2020_stack_pressure_assb`) — 적층압이 접촉과 단락을 함께 바꾼다는 딜레마를 Li₆PS₅Cl 셀에서 압력을 재며 보여 준다.
4. Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`) — Li₆PS₅Cl 무음극 셀에서 합금 층의 효과와 박리 끝 공극을 함께 다뤄 인터레이어 논문들을 읽는 출발점이 된다.
5. Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`) — Li 석출 위치를 박리 인성이라는 계면 역학 값과 이어 점착 논의의 기준점이 된다.

## 이 장의 논문 (17편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `masias2019_li_metal_elastic_plastic_creep_properties` | Masias et al. 2019 | Elastic, plastic, and creep mechanical properties of lithium metal | 실온 다결정 Li은 E 7.82 GPa, 항복 0.73–0.81 MPa이고, 인장 크리프 지수 6.56의 전위 상승 크리프를 보인다. |
| `doux2020_stack_pressure_assb` | Doux et al. 2020 | Stack Pressure Considerations for Room‐Temperature All‐Solid‐State Lithium Metal Batteries | LPSCl 펠릿에 남은 공극으로 Li가 creep해 단락이 생기므로, 작동 적층압은 5 MPa가 최적이다. |
| `kazyak2020_li_penetration_ceramic_se_operando_microscopy` | Kazyak et al. 2020 | Li Penetration in Ceramic Solid Electrolytes: Operando Microscopy Analysis of Morphology, Propagation, and Reversibility | in-plane operando 관찰에서 Li 침투는 네 형태로 나뉘었고, 흔한 형태는 Li로 찬 균열로 전류에 비례해 자라며 단락 전 되돌려 뺄 수 있었다. |
| `wang2020_lithium_free_insitu_plating_llzo` | Wang et al. 2020 | Enabling “lithium-free” manufacturing of pure lithium metal solid-state batteries through in situ plating | 확산 접합한 집전체와 LLZO 사이에 Li 5 mAh cm⁻²를 손상 없이 도금할 수 있고, Li는 소수 핵이 옆으로 자라 합체한다. |
| `sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free` | Sandoval et al. 2023 | Structural and electrochemical evolution of alloy interfacial layers in anode-free solid-state batteries | Cu 위 Au·Ag 100 nm 층은 LPSC 무음극 셀에서 Li를 고르게 쌓고 박리 끝 접촉 손실을 줄이지만, 층 자체는 막으로 남지 않는다. |
| `spencerjolly2023_ag_graphite_interlayer_operando_xrd` | Spencer-Jolly et al. 2023 | Structural changes in the silver-carbon composite anode interlayer of solid-state batteries | Li는 흑연에 먼저 들어간 뒤 Ag와 화학적으로 합금되며, Ag는 CCD를 올리지 않고 집전체 쪽 석출층을 균일하게 만든다. |
| `becker2025_li_microstructure_steel_lpscl_anode_free` | Becker et al. 2025 | Microstructure of Lithium Metal Electrodeposited at the Steel\|Li₆PS₅Cl Interface in “Anode‐Free” Solid‐State Batteries | 강철과 Li₆PS₅Cl 사이에 석출된 리튬의 최종 결정립 폭은 전류밀도보다 실제 리튬 층 두께가 더 잘 설명했다. |
| `chatterjee2025_diffuse_interface_metal_anode_void_model` | Chatterjee et al. 2025 | A Diffuse-Interface Model for Predicting the Evolution of Metallic Negative Electrodes and Interfacial Voids in Solid-State Batteries with Homogeneous and Polycrystalline Solid Electrolyte Separators | Na \| NBA 상장 모델에서 공극은 가장자리 Na 플럭스 집중으로 계면을 따라 자라고, SE 결정립계 전도도의 영향은 작다. |
| `haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free` | Haslam et al. 2025 | The Effect of Alloying Interlayers on Lithium Anode Morphology and Microstructure in “Anode-Free” Solid-State Batteries | 접합 안 한 Cu와 Au·Ag 100 nm 층 조합은 LLZO 위 Li를 단락 없이 고르게 도금했지만 합금 층만의 효과로 가를 수는 없다. |
| `liao2025_interfacial_adhesion_li_plating_carbon_interlayer` | Liao et al. 2025 | Effects of Interfacial Adhesion on Lithium Plating Location in Solid‐State Batteries with Carbon Interlayers | 탄소 인터레이어와 LPSCl 계면의 인성이 ≈10 J m⁻²를 넘으면 Li가 집전체 쪽에만 석출된다 |
| `sandoval2025_electro_chemo_mechanics_anode_free_ssb` | Sandoval et al. 2025 | Electro-chemo-mechanics of anode-free solid-state batteries | 무음극 전고체전지에서는 CC 접촉과 방전 끝 국부 Li 고갈이 수명을 정하고, 인터레이어가 저압 운전의 핵심 레버로 제시된다. |
| `sandoval2025_operando_xray_tomography_li_growth_stripping_anode_free` | Sandoval et al. 2025 | Visualizing diverse lithium growth and stripping behaviors in anode-free solid-state batteries with operando X-ray tomography | 굵은 분말의 고분극 셀은 Li로 찬 균열을 계면 전체에 키웠다. 고운 분말의 저분극 셀은 평평한 Li 막을 쌓다가 고전류에서 가장자리 필라멘트로 단락했다. |
| `becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free` | Becker et al. 2026 | Microstructure of electrodeposited lithium and its evolution during cycling when using metal interlayers in “anode-free” solid-state batteries | Au와 Ag 층은 석출 Li 결정립을 잘게 하고, 박리하면 순수 Li는 다시 작아지지만 합금된 Li는 미세구조가 얼어 있다. |
| `choi2026_elastomeric_li_metal_anode` | Choi et al. 2026 | High‐Performance Elastomeric Lithium Metal Anodes Enabled by a Lithiophilic Monolayer‐Assembled Nano‐Crumpled Micro‐Concave Architecture | 부드러운 PDMS 집전체에 이중 주름 구조와 TREN 단분자층을 더하면 Li 핵생성 과전위가 낮아지고 덴드라이트가 억제된다. |
| `hamann2026_llzo_bilayer_porosity_asr_dendrite_ccd` | Hamann et al. 2026 | Effects of LLZO Microstructure Porosity, LLZO/Li‐Metal Interfacial Polarization Resistance, and Applied Areal Current Density on Li‐Metal Dendrite Formation in LLZO Bilayer Symmetric Cells | 다공 계면은 계면 과전압을 낮춰 CCD를 올리지만, 이중층 경계의 국소 이온전류 증폭은 내부 덴드라이트 위험을 키운다. |
| `kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode` | Kang et al. 2026 | Stress‐Regulated Li Plating in Hybrid Ag–Carbon/Carbon Nanofiber Anodes for Durable All‐Solid‐State Batteries | 치밀 Ag–C 층에 다공 탄소나노섬유 층을 더하면 Li 석출이 만드는 스택 압력 요동이 줄고 고적재 셀의 수명이 는다. |
| `shi2026_argyrodite_stack_pressure_viscoplastic_deformation` | Shi et al. 2026 | Stack pressure effects and viscoplastic deformation in argyrodite solid-state electrolyte | 영전류 유지가 수 시간에 걸쳐 Li\|Li₆PS₅Cl 계면 공극을 닫아 CCD를 높이며, 원문은 이를 Li 확산 크리프로 해석한다. |
