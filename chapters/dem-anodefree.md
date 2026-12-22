# 무음극 · 리튬 금속 음극

전극 미세구조 · 공정 · 장 `dem-anodefree` · 논문 21편 · 읽기 카드 21편

> 무음극(anode-free) 셀의 Li 석출 · 박리와 공극, 합금 · Ag–C · 탄소 인터레이어, Li 금속의 역학(탄성 · 소성 · 크리프)과 전해질 침투, 적층압.

## 장 서문 — 무음극 셀의 성패는 계면 접촉과 Li 흐름이 가른다

*읽기 카드 18편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-06 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

무음극 셀은 충전 때 Li를 집전체와 고체전해질 사이에 석출시킨다. 방전 끝에는 그 Li를 거의 다 벗겨 내야 한다. [근거: Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`)]

이 과정의 고장은 세 가지로 모인다. 첫째는 낮은 응력에서 흐르는 Li 금속의 성질이고, 둘째는 박리 끝에 접촉이 끊기며 생기는 공극이며, 셋째는 Li가 고체전해질 속으로 들어가는 침투다. [근거: Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`); Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`); Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Kazyak et al. 2020 (`kazyak2020_li_penetration_ceramic_se_operando_microscopy`); Sandoval et al. 2025 (`sandoval2025_operando_xray_tomography_li_growth_stripping_anode_free`)]

적층압과 유지 시간, 합금 층과 탄소 층이 석출을 고르게 하고 공극을 닫는다는 실험이 쌓였다. 그러나 많은 결과가 셀 하나와 조건 하나에서 나와, 기전은 아직 해석 단계에 머문다. [근거: Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`); Sandoval et al. 2025 (`sandoval2025_operando_xray_tomography_li_growth_stripping_anode_free`); Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`); Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`); Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`)]

### 압력과 Li 크리프

적층압은 접촉을 만들지만, 지나치면 Li를 고체전해질 공극으로 밀어 넣는다. Doux et al. 2020은 Li₆PS₅Cl 대칭셀에서 적층압이 높을수록 단락이 빨라졌다고 적었다. 같은 셀이 5 MPa에서는 1000 h 넘게 단락하지 않았다. 원문은 cold-press 펠릿에 남은 공극으로 Li가 creep해 단락이 생긴다고 해석했다. 반대로 압력이 낮으면 계면 저항이 발목을 잡는다. Tron et al. 2023은 상압에 가까운 상용 셀에서 CCD를 0.05–0.10 mA cm⁻²로 적고, 높은 계면 저항을 주된 병목으로 보았다. [근거: Doux et al. 2020 (`doux2020_stack_pressure_assb`); Tron et al. 2023 (`tron2023_lpscl_ccd_ambient_pressure`)]

Shi et al. 2026은 압력의 크기 대신 시간을 변수로 삼았다. 반주기마다 영전류 유지를 넣자 CCD가 커져, 8 MPa에서 5 h 유지한 최고 셀이 4.8 mA/cm²에 이르렀다. 문헌 Li 항복 0.7–0.8 MPa를 넣은 접촉 FEM은 공극이 수 초 안에 닫힌다고 냈지만, 관찰한 닫힘은 수 시간이 걸렸다. 원문은 닫힘을 Li의 Coble 확산 크리프로 해석했다. Masias et al. 2019는 실온 인장 크리프를 전위 상승 율속으로 해석해, 두 논문이 지목한 Li 크리프 기전이 서로 다르다. [근거: Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`); Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`)]

### 박리 끝의 공극

무음극 셀에만 있는 고장은 박리 끝에 Li가 국부적으로 고갈되며 생기는 공극이다. Sandoval et al. 2023은 박리 뒤 맨 Cu의 계면 저항 R₂가 3.5에서 27 Ω cm²로 커졌다고 적었다. 같은 조건에서 Ag 층의 R₂는 사이클마다 1 Ω cm² 미만씩만 늘었다. 원문은 전체 전류가 낮아도 이 공극이 생긴다고 보고, 무음극 고유의 공극이라 불렀다. Sandoval et al. 2025의 Perspective를 검토한 측은 이 기전이 인용 논문 한 편에 기대고 있다고 지적한다. [근거: Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`)]

공극이 자라는 모습은 실험과 모형에서 서로 다른 양으로 보고되었다. Kazyak et al. 2020은 무압력 Al-LLZO 셀을 깊게 탈리하는 동안 커패시턴스가 0.5–0.8 mAh/cm²에서 급락했다고 적었다. 탈리 쪽 단면에서는 공극이 보였다. Wang et al. 2020은 탈리 뒤 단면에 간극이 생겼다가 재도금하면 원래 모양으로 돌아왔다고 적었다. Chatterjee et al. 2025의 Na 상장 모델에서는 가장자리에 몰린 플럭스 때문에 공극이 계면을 따라 가속하며 자랐다. 검토 측은 이 모델에서 계면 폭을 0.5에서 0.7 µm로 넓히기만 해도 공극 크기가 13 % 줄어든다고 지적한다. [근거: Kazyak et al. 2020 (`kazyak2020_li_penetration_ceramic_se_operando_microscopy`); Wang et al. 2020 (`wang2020_lithium_free_insitu_plating_llzo`); Chatterjee et al. 2025 (`chatterjee2025_diffuse_interface_metal_anode_void_model`)]

### 합금 층과 결정립

Au와 Ag 층이 Li 핵 과전압 골을 없애고 석출을 고르게 한다는 점에서 두 실험이 같은 방향을 가리킨다. Sandoval et al. 2023은 LPSC 반쪽 셀의 10 사이클 평균 CE가 Ag 99.06 %, Au 99.12 %였다고 적었다. Haslam et al. 2025는 LLZO 셀에서 Li 높낮이 편차가 ±17.5에서 ±3.5 µm로 줄었다고 적었다. 검토 측은 Haslam et al. 2025가 대조 셀만 확산 접합해, 합금 층의 효과와 비접합의 효과를 가를 수 없다고 본다. Au 입자가 남는 자리도 논문마다 다르다. Sandoval et al. 2023은 두 계면에 약 반씩, Haslam et al. 2025는 Cu|Li 계면을 따라, Becker et al. 2026은 Li 층 속에 흩어져 남았다고 적었다. [근거: Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`); Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`); Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`)]

석출 Li의 결정립은 층 두께와 합금 층에 따라 달라졌다. Becker et al. 2025는 강철 위에서 면용량을 늘리자 평균 결정립 폭이 16 µm에서 194 µm로 커졌다고 적었다. 전류밀도를 바꿨을 때는 폭이 일관되게 줄지 않았다. Becker et al. 2026은 평균 결정립 폭이 Ti 위 136 µm에서 Au와 Ag 위 30 µm로 줄었다고 적었다. Haslam et al. 2025에 대해서는, 검토 측이 평균 차가 표준편차 안에 있어 결정립이 작아졌다기보다 분포가 넓어졌다고 본다. [근거: Becker et al. 2025 (`becker2025_li_microstructure_steel_lpscl_anode_free`); Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`); Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`)]

### 탄소 층과 Ag의 몫

탄소 층에서는 계면 점착이 Li 석출 위치를 정한다는 결과가 나왔다. Liao et al. 2025는 lamination 압을 올리자 탄소/LPSCl 계면 인성 Γ가 9 ± 2에서 41 ± 5 J m⁻²로 올랐다고 적었다. Γ가 ≈10 J m⁻²를 넘으면 Li는 집전체 쪽에만 석출됐다. 검토 측은 Γ가 탄소/PVDF 층 안의 소산까지 포함한 실용 인성이라고 본다. 또 문턱을 가두는 측정점이 성기다고 지적한다. [근거: Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`)]

Ag가 하는 일은 단락 억제보다 석출층을 고르게 하는 쪽으로 좁혀진다. Spencer-Jolly et al. 2023은 Li가 흑연에 먼저 들어간 뒤 Ag와 화학적으로 합금된다고 보였다. 흑연 단독층과 Ag–흑연층은 같은 전류에서 단락했다. Kang et al. 2026은 Ag–C만 둔 셀의 압력 요동 ΔP가 2.3 MPa로 Li 금속 셀의 2.4 MPa와 거의 같았다고 적었다. 다공 CNF 층 20 µm를 더하자 ΔP는 1.6 MPa로 내려갔다. [근거: Spencer-Jolly et al. 2023 (`spencerjolly2023_ag_graphite_interlayer_operando_xrd`); Kang et al. 2026 (`kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode`)]

### Li가 SE에 드는 길

Li가 고체전해질에 들어가는 길을 두고 두 해석이 엇갈린다. 하나는 기존 공극으로 흐른다는 해석이고, 다른 하나는 새 균열을 연다는 관찰이다. Doux et al. 2020은 상대밀도 82.1 %의 LPSCl 펠릿에서 Li가 입자 사이 공극으로 creep해 돌출부를 만든다고 해석했다. Sandoval et al. 2025의 operando CT에서는 굵은 분말 셀의 Li가 원래 기공을 채우지 않고 그 옆에 새 균열을 냈다. 다만 원문은 Li가 원래 기공으로 자라는 경우를 배제하지 않았다. Kazyak et al. 2020도 Al-LLZO에서 흔한 침투 형태가 Li로 찬 균열이라고 적었다. 검토 측은 두 연구의 균열 해석에 모두 단서를 단다. CT의 'Li로 찬 균열'은 기하 정황으로 추론한 것이고, Kazyak et al. 2020의 기계적 구동 근거는 정성적이라는 것이다. [근거: Doux et al. 2020 (`doux2020_stack_pressure_assb`); Sandoval et al. 2025 (`sandoval2025_operando_xray_tomography_li_growth_stripping_anode_free`); Kazyak et al. 2020 (`kazyak2020_li_penetration_ceramic_se_operando_microscopy`)]

같은 전해질에서도 분말에 따라 침투 양상이 갈렸다. Sandoval et al. 2025의 고운 분말 셀은 0.5 mA cm⁻²에서 평평한 Li 막을 쌓다가, 고전류에서 가장자리 필라멘트로 단락했다. 굵은 분말 셀은 한 주기 뒤 쿨롱 효율이 79.9 %였고, 새 균열 부피의 ≈ 20 %가 남았다. 검토 측은 세 셀이 분말 출처, 입도, 두께, 인터레이어를 함께 바꿨으므로 이 결과를 상관으로만 본다. Hamann et al. 2026의 LLZO 시뮬레이션은 다공 계면이 계면 과전압을 낮춰 CCD를 올린다고 적었다. 반면 다공층과 치밀층의 경계에서는 국소 이온전류가 커졌다. 이 결과에는 실험 대조가 없다. [근거: Sandoval et al. 2025 (`sandoval2025_operando_xray_tomography_li_growth_stripping_anode_free`); Hamann et al. 2026 (`hamann2026_llzo_bilayer_porosity_asr_dendrite_ccd`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 실온 다결정 Li 영률(초음파) | 7.82 GPa | Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`) |
| 실온 Li 0.2 % offset 인장 항복 | 0.73–0.81 MPa | Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`) |
| 실온 Li 인장 크리프 응력 지수 | n = 6.56 | Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`) |
| LPSCl Li 대칭셀 5 MPa 무단락 시간 | >1000 h | Doux et al. 2020 (`doux2020_stack_pressure_assb`) |
| 상압 셀 Li₆PS₅Cl CCD | 0.05–0.10 mA cm⁻² | Tron et al. 2023 (`tron2023_lpscl_ccd_ambient_pressure`) |
| 8 MPa·5 h 유지 최고 CCD | 4.8 mA/cm² | Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`) |
| 탄소/LPSCl 인성(400 MPa 압착) | 41 ± 5 J m⁻² | Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`) |
| Au·Ag 층 위 석출 Li 결정립 폭 | 30 µm | Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`) |

### 아직 열린 문제

- 실온 Li 크리프의 기전은 정해지지 않았다. Masias et al. 2019는 실온 한 점만 재 활성화 에너지를 얻지 못했다. Shi et al. 2026이 내세운 Coble 확산 크리프는 검토 측이 직접 측정 없는 가설로 본다. [근거: Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`); Shi et al. 2026 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation`)]
- Li와 집전체, Li와 고체전해질 사이의 열역학 점착은 비어 있다. Wang et al. 2020의 박리 점착 1–10 J m⁻²는 원문 스스로 상한이라 했다. Liao et al. 2025의 Γ는 소산을 포함한 실용 인성이다. Wang et al. 2020이 0으로 둔 Li–CC, Li–SE 점착 두 항은 우리 DFT가 낼 수 있는 항이다. [근거: Wang et al. 2020 (`wang2020_lithium_free_insitu_plating_llzo`); Liao et al. 2025 (`liao2025_interfacial_adhesion_li_plating_carbon_interlayer`)]
- 합금 층이 결정립을 잘게 하는지는 두께, 덮임, 접합 조건과 섞여 있다. Becker et al. 2026은 전류 밀도를 어느 면적으로 나눴는지 적지 않았다. Haslam et al. 2025는 접합 유무가 함께 바뀌었다. 입계가 많은 얇은 층에서 Li를 더 많이 빼낼 수 있는지도 검증되지 않았다고 검토 측은 본다. [근거: Becker et al. 2026 (`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`); Haslam et al. 2025 (`haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free`); Becker et al. 2025 (`becker2025_li_microstructure_steel_lpscl_anode_free`)]
- LLZO에서 얻은 침투와 도금 결과가 LPSCl에 얼마나 들어맞는지는 열려 있다. Wang et al. 2020의 CE가 원리상 100 %라는 주장은 Li 금속에서 환원되는 LPSCl에는 성립하지 않는다. 도금 위치가 균열 끝으로 바뀌는지는 Kazyak et al. 2020이 남긴 우리 쪽 열린 질문이다. [근거: Wang et al. 2020 (`wang2020_lithium_free_insitu_plating_llzo`); Kazyak et al. 2020 (`kazyak2020_li_penetration_ceramic_se_operando_microscopy`); Hamann et al. 2026 (`hamann2026_llzo_bilayer_porosity_asr_dendrite_ccd`)]

### 먼저 읽을 논문

1. Sandoval et al. 2025 (`sandoval2025_electro_chemo_mechanics_anode_free_ssb`) — 무음극 셀의 세 과제, 압력의 세 층위, 인터레이어를 한 번에 정리한 Perspective라 지도 구실을 한다.
2. Masias et al. 2019 (`masias2019_li_metal_elastic_plastic_creep_properties`) — 다른 논문들이 인용하는 Li 금속의 탄성, 항복, 크리프 값의 원전이다.
3. Doux et al. 2020 (`doux2020_stack_pressure_assb`) — 적층압이 Li creep과 단락을 정한다는 출발점을 LPSCl에서 실험으로 세웠다.
4. Sandoval et al. 2023 (`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`) — LPSC 무음극 셀에서 합금 층의 효과와 박리 끝 접촉 손실을 함께 다뤄 뒤의 인터레이어 논문들과 견줄 기준이 된다.
5. Sandoval et al. 2025 (`sandoval2025_operando_xray_tomography_li_growth_stripping_anode_free`) — LPSCl 셀의 석출과 박리를 3D로 보여 줘, 공극과 균열의 엇갈림을 읽는 근거가 된다.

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
