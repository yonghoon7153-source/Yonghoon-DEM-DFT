# SE 입도 효과

전극 미세구조 · 공정 · 장 `dem-size` · 논문 19편 · 읽기 카드 19편

> 전해질 입자 크기와 분포가 충진, 접촉, 전도도에 주는 영향.

## 장 서문 — 작은 SE는 양극 공극을 줄이지만 밀링은 SE의 σ를 깎는다

*읽기 카드 17편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

SE를 활물질보다 작게 하면 복합양극의 공극이 줄고 용량이 오른다는 방향은 단면 관찰, 셀 실험, DEM에서 거듭 나왔다. [근거: Sakuda et al. 2016 (`sakuda2016_se_particle_size_electrode_morphology_ncm111_li2s_p2s5_cracking`); Shi et al. 2019 (`shi2019_high_am_loading_particle_size_assb`); Schlautmann et al. 2023 (`schlautmann2023_se_particle_size_composite_transport`); Jeong et al. 2024 (`jeong2024_operando_densification_chemomechanics_se_size_composite_cathode`); Lin et al. 2025 (`lin2025_submicron_lpscl_cathode_li_kinetics`); Zhou et al. 2025 (`tailored_cathode_microstructure_low_pressure_assb`)]

그러나 입도를 줄이는 밀링은 SE 자체의 펠릿 σ도 떨어뜨려, 그런 실험에서는 입도 효과와 밀링 손상이 섞여 있다. [근거: König et al. 2023 (`koenig2023_wet_milling_se_ion_tortuosity_composite_cathode`); Lin et al. 2025 (`lin2025_submicron_lpscl_cathode_li_kinetics`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`)]

입도 분포의 폭은 논문에 따라 득으로도 실로도 읽혀 아직 답이 없다. [근거: König et al. 2023 (`koenig2023_wet_milling_se_ion_tortuosity_composite_cathode`); Cho et al. 2026 (`cho2026_pore_network_homogeneity_powder_compacted_se_separator`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`)]

### 크기비와 배위수

크기가 다른 강체 구를 섞을 때 충진 밀도는 재료보다 크기비가 정한다. McGeary 1961에서 이성분 최대밀도는 직경비 7 근처에서 꺾이고, 그 위에서는 86.0 %로 평탄했다. 꺾이는 위치는 조대 구 셋이 만드는 삼각형 공극의 지름 0.154·d_c로 설명된다. 성분을 넷까지 늘리면 밀도는 95.1 ± 0.3 %에 이른다. 검토 측은 소성변형이 없는 금속 shot의 결과라서 전극 소재에는 크기비와 조성의 추세만 옮길 수 있다고 본다. [근거: McGEARY 1961 (`mcgeary1961_bimodal_sphere_packing`)]

전체 평균 배위수 하나로는 크기가 다른 이웃이 몇 개씩 닿는지 알 수 없다. Pinson et al. 1998은 같은 방법으로 부은 강철구 층에서 전체 평균 배위수가 조성에 둔감하다고 보고했다. 그러나 지름비 1:4에서 두 크기가 같은 고체 부피를 차지한 층을 검토 측이 그림에서 읽으면 이웃 수는 큰 구당 약 43개, 작은 구당 약 5.8개다. 같은 층의 전체 평균 6.428은 수가 더 많은 작은 구 쪽에 가중치가 실린 값이다. 그래서 우리 혼합지표에서 입자 수 분율을 접촉 기회의 분율로 쓰면 이웃이 많은 큰 구의 몫을 작게 잡는다. [근거: 혼합지표의 분모를 정하려면 입자 수와 접촉 끝점 수를 구별해야 한다 · Pinson et al. 1998 (`pinson1998_coordination_number_binary_sphere_mixtures`)]

### 작은 SE가 앞서는 곳

복합양극에서는 SE를 활물질보다 작게 하라는 방향이 단면 관찰과 DEM에서 함께 나온다. Sakuda et al. 2016은 SE d50을 NCM보다 작은 3.8 µm로 줄이자 NCM이 SE 기지에 고르게 흩어지고 균열이 줄었다고 적었다. Shi et al. 2019의 DEM에서는 로딩이 높을수록 완전 이용에 필요한 크기비 λ = D̄_CAM/D̄_SE가 커져, 75 wt%에서 98 % 이용률에는 λ_min=2.1이 필요했다. Zhou et al. 2025의 DEM에서도 LPSC와 닿은 CAM의 비율은 모든 overlap 기준에서 미세 LPSC 쪽이 높았다. 두 DEM의 이용률은 이온 경로의 연결이나 LPSC와의 접촉만 센 값이다. [근거: Sakuda et al. 2016 (`sakuda2016_se_particle_size_electrode_morphology_ncm111_li2s_p2s5_cracking`); Shi et al. 2019 (`shi2019_high_am_loading_particle_size_assb`); Zhou et al. 2025 (`tailored_cathode_microstructure_low_pressure_assb`)]

실측한 공극, 리튬화, 용량도 탄소 유무와 작동압이 다른 조건에서 작은 SE 쪽을 가리켰다. Schlautmann et al. 2023의 무탄소 복합체에서 공극률은 가장 작은 SE에서 14.1 %, 가장 큰 SE에서 24.3 %였다. Jeong et al. 2024의 operando EDXRD에서는 큰 SE 쪽의 두께 방향 리튬화가 더 고르지 않았다. Lin et al. 2025의 밀링 Li₆PS₅Cl은 펠릿 σ가 낮았는데도 복합양극의 용량과 수명을 올렸다. Zhou et al. 2025는 작동압을 30 MPa에서 2 MPa로 낮추면 미세 LPSC의 수명 이점이 커진다고 보고했다. [근거: Schlautmann et al. 2023 (`schlautmann2023_se_particle_size_composite_transport`); Jeong et al. 2024 (`jeong2024_operando_densification_chemomechanics_se_size_composite_cathode`); Lin et al. 2025 (`lin2025_submicron_lpscl_cathode_li_kinetics`); Zhou et al. 2025 (`tailored_cathode_microstructure_low_pressure_assb`)]

### 펠릿 σ와 밀링 손상

순수 SE 펠릿에서 입도가 σ를 어떻게 바꾸는지는 논문마다 답이 갈린다. Ghanshyam et al. 2021과 Faka et al. 2026은 입경만 다른 같은 원료의 Li₆PS₅Cl에서 큰 입경 쪽이 더 치밀하고 σ도 높다고 보고했다. Li₆PS₅Cl과 구조가 다른 t-Li₇SiPS₈에서는 더 치밀한 작은 분율의 최대 σ가 4.1 mS/cm로 큰 분율의 5.7 mS/cm보다 낮아, Schneider et al. 2023은 상대밀도를 σ의 약한 descriptor로 보았다. 반면 Schlautmann et al. 2023은 네 입도의 순수 Li₆PS₅Cl 펠릿 전도도 차이를 측정과 시료의 불확도 안으로 보았다. Schlautmann et al. 2023과 Faka et al. 2026은 중앙 입경이 같은 네 분말을 썼지만, Faka et al. 2026은 0.1에서 1.5 GPa까지 누르는 셀 안에서 임피던스를 쟀다. [근거: Ghanshyam et al. 2021 (`yadav2021_lpscl_sieved_psd_impedance_tortuosity`); Schlautmann et al. 2023 (`schlautmann2023_se_particle_size_composite_transport`); Schneider et al. 2023 (`schneider2023_particle_size_pressure_transport`); Faka et al. 2026 (`faka2026_particle_size_consolidation_strain_lpscl`)]

밀링으로 SE를 작게 하면 펠릿 σ도 떨어지고, 복합체의 수송 지표는 그 기준 σ의 변화를 함께 담는다. König et al. 2023의 습식 밀링은 SE가 적은 조성에서 복합 양극의 τ_eff를 35.4에서 8.0으로 낮췄지만, 순수 SE 펠릿 σ도 4.43에서 1.09 mS/cm로 낮췄다. 검토 측은 τ_eff가 SE마다 자기 펠릿 σ로 나눈 상대값이어서 그 하락의 대부분이 기준 σ의 하락에서 온다고 본다. Lin et al. 2025와 Yano et al. 2026의 습식 볼밀도 Li₆PS₅Cl 펠릿 σ를 떨어뜨렸다. 큰 체 등급이 이긴 Ghanshyam et al. 2021의 복합체 σ 이득도 검토 측은 대부분 펠릿 σ 차가 넘어온 것으로 본다. [근거: König et al. 2023 (`koenig2023_wet_milling_se_ion_tortuosity_composite_cathode`); Lin et al. 2025 (`lin2025_submicron_lpscl_cathode_li_kinetics`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`); Ghanshyam et al. 2021 (`yadav2021_lpscl_sieved_psd_impedance_tortuosity`)]

### 분포 폭은 득인가 실인가

복합양극의 이온 경로에 넓은 분포가 나은지 좁은 분포가 나은지는 두 논문이 반대로 읽었다. König et al. 2023은 크기와 함께 분포도 좁아진 습식 밀링 SE가 복합 양극 안에서 더 고르게 퍼져 이온 수송의 협착을 줄였을 것이라고 적었다. Yano et al. 2026은 좁은 PSD의 볼밀 분말이 늘수록 τ_eff가 2.15에서 6.72로 오르자, 넓은 PSD의 큰 입자가 입계 수를 줄이는 fast-track이 된다고 결론지었다. 같은 조성의 DEM에서 기하 τ는 1.14–1.17로 거의 평평했고, 늘어난 것은 경로당 입자 수였다. 검토 측은 볼밀 분율 하나를 바꿀 때 중앙 입경, 밀링 손상, 응집, 상대밀도가 함께 움직여 이를 PSD 폭 단독 효과로 읽을 수 없다고 본다. [근거: König et al. 2023 (`koenig2023_wet_milling_se_ion_tortuosity_composite_cathode`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`)]

분리막과 압밀에서는 넓은 분포가 공극이나 응력의 불균일을 남긴다는 보고가 나왔다. Cho et al. 2026의 넓은 PSD 펠릿은 440 MPa에서 가장 치밀했지만, FIB-SEM으로 본 국소 공극은 덩어리로 뭉쳤다. 그 분리막을 쓴 Sn 음극 전셀의 용량 유지율은 63.1 %로, 좁은 PSD 분리막의 94.6 %보다 낮았다. Faka et al. 2026의 DEM은 압밀 중 격자 변형의 원인을 작은 크기가 아니라 크기 불균일로 돌렸다. 검토 측은 Cho et al. 2026의 비교도 중앙 입경, PSD 폭, 기공이 함께 바뀌어 차이를 PSD 폭 하나로 돌릴 수 없다고 본다. [근거: Cho et al. 2026 (`cho2026_pore_network_homogeneity_powder_compacted_se_separator`); Faka et al. 2026 (`faka2026_particle_size_consolidation_strain_lpscl`)]

### 계산과 실험의 간극

SE 입도를 다룬 DEM이 실험 밀도를 재현하는지는 아직 확인되지 않았다. Shi et al. 2019와 Faka et al. 2026은 LIGGGHTS에서 SE 탄성률 18.5 GPa을 연화 없이 썼고, 검토 측은 두 논문 모두 DEM 밀도나 porosity를 보고하지 않았다고 짚는다. Yano et al. 2026은 영률 21 GPa을 연화 없이 쓴 DEM에서 상대밀도가 실험과 같은 방향으로 줄었지만 변화 폭은 훨씬 작다고 적었다. Schneider et al. 2023의 DEM은 실험 펠릿 두께를 받아 구 배열을 만들었으므로, 검토 측은 그 일치를 압밀 예측이 아니라 기하의 검증으로 본다. 우리 DEM은 E_eff를 1.35 GPa로 연화해 써서, 같은 LIGGGHTS라도 입력 철학이 반대인 대조가 된다. [근거: Shi et al. 2019 (`shi2019_high_am_loading_particle_size_assb`); Faka et al. 2026 (`faka2026_particle_size_consolidation_strain_lpscl`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`); Schneider et al. 2023 (`schneider2023_particle_size_pressure_transport`)]

접촉 저항을 넣지 않은 복셀 계산은 전도의 상한 쪽을 낸다고 검토 측은 본다. Schlautmann et al. 2023의 GeoDict는 작은 SE일수록 전자 전도도가 높다고 예측했지만, 실측 σ_el,eff는 0.301에서 0.406 mS cm⁻¹ 사이로 거의 평평했다. Schneider et al. 2023의 FV도 입계 저항이 없는 균질상이었고, 저압 영역에서 σ 추세를 실험보다 높게 냈다. Park et al. 2020의 가상 전극도 접촉을 겹친 복셀의 융합으로 처리해 계면 저항 항이 없다. 우리 복셀 FV도 접촉 항이 없는 같은 가지에 있어, 두 실험 대조는 그 가지가 상한이라는 우리 예측과 부호가 맞는다. [근거: Schlautmann et al. 2023 (`schlautmann2023_se_particle_size_composite_transport`); Schneider et al. 2023 (`schneider2023_particle_size_pressure_transport`); Park et al. 2020 (`park2020_dimension_controlled_se_percolation_contact_area`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 강체 구 이성분 최대밀도 (직경비 7 이상) | 86.0 % | McGEARY 1961 (`mcgeary1961_bimodal_sphere_packing`) |
| DEM 98 % 이용 최소 λ (NMC 75 wt%) | λ_min=2.1 | Shi et al. 2019 (`shi2019_high_am_loading_particle_size_assb`) |
| NCM811 복합체 이온 σ (SE 4 µm) | 0.254 mS cm⁻¹ | Schlautmann et al. 2023 (`schlautmann2023_se_particle_size_composite_transport`) |
| Li₆PS₅Cl 펠릿 σ (50–150 µm 등급) | 1.46 × 10⁻³ S·cm⁻¹ | Ghanshyam et al. 2021 (`yadav2021_lpscl_sieved_psd_impedance_tortuosity`) |
| 습식 밀링 Li₆PS₅Cl 펠릿 σ (25 °C) | 1.51 mS cm⁻¹ | Lin et al. 2025 (`lin2025_submicron_lpscl_cathode_li_kinetics`) |
| LWM SE 양극 τ_eff (ε_SE 0.237) | 8.0 | König et al. 2023 (`koenig2023_wet_milling_se_ion_tortuosity_composite_cathode`) |
| 미세 LPSC 2 MPa 100 사이클 유지율 | 85.6 % | Zhou et al. 2025 (`tailored_cathode_microstructure_low_pressure_assb`) |
| 넓은 PSD 분리막 펠릿 기공 (440 MPa) | 1.73 ± 0.32 % | Cho et al. 2026 (`cho2026_pore_network_homogeneity_powder_compacted_se_separator`) |

### 아직 열린 문제

- 밀링으로 SE를 작게 만든 실험에서는 입도 효과와 밀링 손상이 아직 갈라지지 않았다. 검토 측은 Lin et al. 2025에 같은 크기의 손상 없는 대조군이 없다고 짚는다. Lei et al. 2026은 밀링한 SE의 σ 하락이 입도 감소와 부분 비정질화만으로 설명되지 않는다고 정리했다. 분쇄 없이 입도를 줄인 Ohsaki et al. 2021의 93 nm LPS는 재료가 Li₃PS₄이고 σ의 측정 조건이 빠져 있다. [근거: Lin et al. 2025 (`lin2025_submicron_lpscl_cathode_li_kinetics`); König et al. 2023 (`koenig2023_wet_milling_se_ion_tortuosity_composite_cathode`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`); Lei et al. 2026 (`lei2026_se_particle_size_effects_review`); Ohsaki et al. 2021 (`ohsaki2021_liquid_phase_shaking_li3ps4_size_control_fine_li2s`)]
- 이온 수송과 분리막 신뢰성 모두에서 분포 폭의 효과는 아직 다른 변수와 섞여 있다. Yano et al. 2026과 Cho et al. 2026의 비교에서는 중앙 입경이 분포 폭과 함께 바뀌었다. Cho et al. 2026이 같은 중앙 입경으로 만든 3D 구조 비교는 그 입력을 검토 측이 확인되지 않은 것으로 둔다. 우리 단분산 대리 입도도 같은 D50에서 거친 꼬리가 만드는 직렬 접촉 수 감소를 담지 못한다. [근거: Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`); Cho et al. 2026 (`cho2026_pore_network_homogeneity_powder_compacted_se_separator`)]
- SE를 활물질보다 얼마나 작게 해야 하는지의 문턱은 정해지지 않았다. Sakuda et al. 2016의 네 조합은 d50 비가 0.72와 1.70 사이에 점이 없어, 검토 측은 규칙이 말하는 문턱이 실제로 어디인지 정할 수 없다고 본다. Shi et al. 2019의 모델에서는 필요한 λ가 로딩과 함께 커지고, 85 wt%에서는 λ를 키워도 θ가 ≈20 %에 그쳤다. 이 모델을 받친 셀 실험도 저율 한 전류와 조건당 셀 하나에 기댄다. [근거: Sakuda et al. 2016 (`sakuda2016_se_particle_size_electrode_morphology_ncm111_li2s_p2s5_cracking`); Shi et al. 2019 (`shi2019_high_am_loading_particle_size_assb`)]
- 활물질을 덮는 접촉과 이어진 이온 경로 가운데 무엇이 성능을 정하는지는 아직 갈리지 않았다. Zhou et al. 2025는 DEM에서 LPSC와 닿은 CAM 비율이 실험의 첫 사이클 용량 우위와 상관한다고 적었다. Park et al. 2020의 흑연 음극 가상 전극에서 원기둥형 LLZO-Ta는 접촉면적이 250 nm 구형의 약 1/3로 줄어도 유효 이온전도도가 훨씬 커서 율특성이 가장 좋았다. 검토 측은 이 결론을 계면 저항이 없는 모형 안의 민감도로 본다. [근거: Zhou et al. 2025 (`tailored_cathode_microstructure_low_pressure_assb`); Park et al. 2020 (`park2020_dimension_controlled_se_percolation_contact_area`)]

### 먼저 읽을 논문

1. Lei et al. 2026 (`lei2026_se_particle_size_effects_review`) — 작은 SE와 큰 SE가 각각 앞서는 물성을 다섯 가지로 묶어 장 전체의 절충을 먼저 보여 주며, 수치는 모두 다른 논문에서 옮긴 값이다.
2. Schlautmann et al. 2023 (`schlautmann2023_se_particle_size_composite_transport`) — 순수 SE의 전도도와 구조가 입도에 따라 변하지 않음을 먼저 보인 뒤 복합체를 견줘, 복합체의 차이를 미세구조로 돌릴 수 있게 한다.
3. Shi et al. 2019 (`shi2019_high_am_loading_particle_size_assb`) — 우리와 같은 LIGGGHTS DEM으로 CAM 이용률이 로딩과 크기비 λ에 함께 달린다는 것을 보이고 셀 실험과 견줬다.
4. König et al. 2023 (`koenig2023_wet_milling_se_ion_tortuosity_composite_cathode`) — τ_eff 하락과 기준 펠릿 σ 하락이 한 논문에 함께 실려, 복합체 τ를 기준 σ와 나눠 읽어야 하는 이유가 드러난다.
5. Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`) — DEM 기하 τ와 경로당 입자 수를 실험 τ_eff와 맞대어, 분포 폭 쟁점을 우리 접촉망이 민감하게 반응하는 입자 수와 잇는다.

## 이 장의 논문 (19편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `mcgeary1961_bimodal_sphere_packing` | McGEARY 1961 | Mechanical Packing of Spherical Particles | 진동으로 채운 강체 구의 packing density는 재료보다 크기비가 정하고, 직경비가 7을 넘어야 미세 구가 조대 구의 간극을 채운다. |
| `pinson1998_coordination_number_binary_sphere_mixtures` | 혼합지표의 분모를 정하려면 입자 수와 접촉 끝점 수를 구별해야 한다 · Pinson et al. 1998 | Coordination number of binary mixtures of spheres | 같은 방법으로 부은 강철구 층에서 전체 평균 배위수는 6.29 부근에 머물렀지만, 큰 구 하나에 닿는 작은 구는 수십 개까지 늘었다. |
| `sakuda2016_se_particle_size_electrode_morphology_ncm111_li2s_p2s5_cracking` | Sakuda et al. 2016 | Electrode morphology in all-solid-state lithium secondary batteries consisting of LiNi1/3Co1/3Mn1/3O2 and Li2S-P2S5 solid electrolytes | 같은 무게비에서 SE 입경을 NCM 입경보다 작게 하면 짧은 건식 혼합만으로 NCM이 SE 기지에 고르게 흩어지고 균열이 줄며 고율 용량이 커진다. |
| `shi2019_high_am_loading_particle_size_assb` | Shi et al. 2019 | High Active Material Loading in All‐Solid‐State Battery Electrode via Particle Size Optimization | 양극 이용률은 CAM 로딩과 입자 크기비 λ에 함께 달리고, 고로딩에서는 SE를 CAM보다 작게 하는 것이 가장 결정적이다. |
| `park2020_dimension_controlled_se_percolation_contact_area` | Park et al. 2020 | Dimension-controlled solid oxide electrolytes for all-solid-state electrodes: Percolation pathways, specific contact area, and effective ionic conductivity | 흑연 음극 가상 전극에서 1D 원기둥 LLZO-Ta는 접촉면적을 잃는 대신 유효 이온전도도를 크게 높여 가장 좋은 성능을 낸다. |
| `ohsaki2021_liquid_phase_shaking_li3ps4_size_control_fine_li2s` | Ohsaki et al. 2021 | Size control of sulfide-based solid electrolyte particles through liquid-phase synthesis | 액상 진탕 합성에서 원료 Li₂S를 미리 줄이면 LPS가 93 nm까지 작아지고, 이온전도도는 10⁻⁴ S/cm 대에 머문다. |
| `sufian2021_gap_graded_dem_stress_partition_fine_coarse_fabric` | Sufian et al. 2021 | Influence of Fabric on Stress Distribution in Gap-Graded Soil | 간극 등급 흙의 DEM에서 가는 입자가 지는 응력 몫은 하나의 문턱 분율로 정해지지 않는다. 그 자리는 크기비, 밀도, 전단에 따라 달라진다. |
| `yadav2021_lpscl_sieved_psd_impedance_tortuosity` | Ghanshyam et al. 2021 | Impact of Sulfide-based Solid Electrolyte Particle Size Distribution on the Electrochemistry of ASSB via Impedance Study | 같은 Li₆PS₅Cl을 체로 나누면 50–150 µm 등급이 순수 SE와 복합양극 모두에서 이온 전도가 높고 굴곡도가 낮았다. |
| `koenig2023_wet_milling_se_ion_tortuosity_composite_cathode` | König et al. 2023 | Mitigating the Ion Transport Tortuosity in Composite Cathodes of All-Solid-State Batteries by Wet Milling of the Solid Electrolyte Particles | SE를 습식으로 더 갈자 복합 양극의 τ_eff는 35.4에서 8.0으로 내려갔지만 순수 SE 펠릿 σ도 4.43에서 1.09 mS/cm로 떨어졌다. |
| `nakamura2023_sulfide_se_wet_milling_coalescence_dry_coating_ncm` | Nakamura et al. 2023 | Wet Milling of Sulfide Solid Electrolyte Powder for All-Solid-State Batteries and Its Application to Dry Coating of Cathode Active Material with Solid Electrolyte | 비정질 Li₃PS₄를 습식으로 갈면 가늘어지면서 합일도 일어나고, NCM 건식 코팅에는 D50 3.4 µm 가루가 가장 고르게 덮었다. |
| `schlautmann2023_se_particle_size_composite_transport` | Schlautmann et al. 2023 | Impact of the Solid Electrolyte Particle Size Distribution in Sulfide‐Based Solid‐State Battery Composites | Li₆PS₅Cl 입도를 줄이면 무탄소 NCM811 복합양극의 공극이 줄어 이온전도와 용량이 오르지만, 전자전도는 거의 그대로다. |
| `schneider2023_particle_size_pressure_transport` | Schneider et al. 2023 | Effect of Particle Size and Pressure on the Transport Properties of the Fast Ion Conductor t ‐Li₇ SiPS₈ | t-Li₇SiPS₈ 펠릿의 σ는 저압에서 입자 재배열과 접촉으로 오르고 고압에서 격자 압축으로 내려가며, 상대밀도보다 입경 분포가 σ를 더 잘 가른다. |
| `jeong2024_operando_densification_chemomechanics_se_size_composite_cathode` | Jeong et al. 2024 | Operando Investigation on the Role of Densification and Chemo‐Mechanics on Solid‐State Cathodes | 고체전해질 입자를 3–5 µm에서 ≈1 µm로 줄이면 무하중 기공이 줄고 두께 방향 리튬화가 고르며 수명이 늘어난다. |
| `lin2025_submicron_lpscl_cathode_li_kinetics` | Lin et al. 2025 | Sub-micrometer Li₆PS₅Cl regulated cathodic Li kinetics in sulfide based all-solid-state batteries | 습식 밀링으로 D50 2.34 µm가 된 Li₆PS₅Cl은 펠릿 전도도가 떨어져도 NCM811 복합양극의 기공, 용량, 수명을 개선했다. |
| `tailored_cathode_microstructure_low_pressure_assb` | Zhou et al. 2025 | Tailored Cathode Composite Microstructure Enables Long Cycle Life at Low Pressure for All-Solid-State Batteries | LPSC를 ~1 µm로 잘게 만들면 NCM811을 고르게 덮어 2 MPa 작동압에서도 100 사이클 뒤 85.6 %를 유지한다. |
| `cho2026_pore_network_homogeneity_powder_compacted_se_separator` | Cho et al. 2026 | Pore-network homogeneity for mechanically reliable powder-compacted solid-electrolyte separators | 넓은 PSD 분말은 펠릿을 더 치밀하게 만들지만 공극을 뭉쳐 남기고, Sn 음극 전셀에서 그 분리막이 깨진다. |
| `faka2026_particle_size_consolidation_strain_lpscl` | Faka et al. 2026 | How Particle Size Affects Consolidation Behavior, Strain and Properties of Li₆PS₅Cl Fast Ionic Conductors | 같은 Li₆PS₅Cl에서 큰 입자는 약 1 GPa에서 상대밀도 100 %에 닿고, 작은 입자는 1.5 GPa에서도 95 %에 머물며, 변형은 크기 불균일에서 온다. |
| `lei2026_se_particle_size_effects_review` | Lei et al. 2026 | Review of Particle Size Effects of Solid Electrolytes in All-Solid-State Batteries | 작은 SE는 충진, 접촉, 기계 강도에 유리하고 큰 SE는 이온전도와 화학 안정성에 유리하다. 모든 수치는 2차 인용이다. |
| `yano2026_se_psd_width_ionic_tortuosity_dem` | Yano et al. 2026 | Effect of size distribution of solid electrolyte on tortuosity of ionic conductive paths: A combined experimental and simulation study | 거친 꼬리가 있는 원 분말 LPSCl은 볼밀 분말보다 복합양극 이온 전도도가 높았다. DEM 기하 τ는 거의 그대로였고 경로당 입자 수만 늘었다. |
