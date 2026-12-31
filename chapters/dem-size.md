# SE 입도 효과

전극 미세구조 · 공정 · 장 `dem-size` · 논문 23편 · 읽기 카드 23편

> 전해질 입자 크기와 분포가 충진, 접촉, 전도도에 주는 영향.

## 장 서문 — 작은 SE는 대체로 양극 성능을 높이지만 너무 갈면 이득을 잃는다

*읽기 카드 23편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-31*

고체전해질(SE)의 입자 크기와 분포를 바꾸면 충진, 접촉, 이온 전도가 어떻게 달라지는지가 여기 모인 논문들의 질문이다. [근거: Schlautmann et al. 2023 (`schlautmann2023_se_particle_size_composite_transport`); Lei et al. 2026 (`lei2026_se_particle_size_effects_review`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`)]

무게비를 고정한 복합양극에서는 작은 SE가 공극을 줄이고 첫 방전 용량을 높인다는 답이 세 편에서 겹치지만, 가장 잘게 간 등급이 용량이나 수명에서 뒤진 예도 세 편에서 나왔다. [근거: Schlautmann et al. 2023 (`schlautmann2023_se_particle_size_composite_transport`); Jeong et al. 2024 (`jeong2024_operando_densification_chemomechanics_se_size_composite_cathode`); Lin et al. 2025 (`lin2025_submicron_lpscl_cathode_li_kinetics`); Kim et al. 2026 (`kim2026_catholyte_size_effect_dry_processed_high_loading_nmc811_lpscl`); Chen et al. 2025 (`chen2025_medium_nanosized_lpscl_catholyte_size_ncm811_long_cycle`); Zhang et al. 2026 (`zhang2026_se_particle_size_d50_d90_ratio_lpscl_li_metal_assb`)]

그러나 밀링으로 SE를 줄이면 펠릿 전도도와 분포 폭도 함께 바뀌어, 검토 측은 크기만의 효과를 아직 떼어 내지 못했다고 본다. [근거: Nakamura et al. 2023 (`nakamura2023_sulfide_se_wet_milling_coalescence_dry_coating_ncm`); Lin et al. 2025 (`lin2025_submicron_lpscl_cathode_li_kinetics`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`)]

### 작은 SE가 양극을 돕나

같은 무게비로 섞은 복합양극에서는 SE가 작을수록 공극이 적고 첫 방전 용량이 대체로 컸다. 공극률은 Schlautmann et al. 2023에서 가장 작은 SE가 14.1 %, 가장 큰 SE가 24.3 %였고, Jeong et al. 2024가 micro-CT로 센 기공도 작은 SE 쪽이 11 vol %, 큰 SE 쪽이 16 vol %였다. Lin et al. 2025도 방향이 같지만, 검토 측은 두 기공값이 반복 없이 펠릿 두께만 달라 나온 값이라고 짚는다. 첫 방전 용량도 세 편 모두 작은 SE 쪽이 높았고, NCM90의 몫을 네 가지로 바꾼 Guo et al. 2026에서도 네 조성 모두 가는 쪽이 컸다. 그러나 유리 SE를 쓴 Sakuda et al. 2016과 600 MPa로 누른 무탄소 양극을 100 MPa에서 돌린 Chen et al. 2025에서는 저율 용량에 이득이 없었고, 전류를 올려야 작은 SE가 앞섰다. [근거: Schlautmann et al. 2023 (`schlautmann2023_se_particle_size_composite_transport`); Jeong et al. 2024 (`jeong2024_operando_densification_chemomechanics_se_size_composite_cathode`); Lin et al. 2025 (`lin2025_submicron_lpscl_cathode_li_kinetics`); Guo et al. 2026 (`guo2026_se_particle_size_cam_fraction_coupling_ncm90_lammps_packing`); Sakuda et al. 2016 (`sakuda2016_se_particle_size_electrode_morphology_ncm111_li2s_p2s5_cracking`); Chen et al. 2025 (`chen2025_medium_nanosized_lpscl_catholyte_size_ncm811_long_cycle`)]

가장 작은 SE가 늘 가장 좋지는 않았고, 무엇이 먼저 나빠지는지도 논문마다 달랐다. Kim et al. 2026의 nano 등급은 시험한 모든 전류에서 용량이 가장 컸지만 100회를 마치기 전에 고장 났고, 유지율은 중간인 2–3 µm 등급이 92.6 %로 가장 높았다. 같은 Li₆PS₅Cl을 0–60분 간 Zhang et al. 2026에서는 36분 등급이 0.5–5C 용량과 수명에서 가장 좋았고 60분 등급은 용량과 첫 쿨롱 효율, 수명이 함께 떨어졌지만, Chen et al. 2025의 0.25 µm 분말은 0.49 µm보다 용량만 조금 낮고 100회 유지율은 비슷했다. 세 원문은 까닭을 각각 뭉친 구조, 줄어든 D90과 첫 충전의 상전이, 낮아진 전도도로 들었지만, 검토 측은 어느 것도 자료로 가려지지 않는다고 본다. 작동압도 답을 바꿔, Zhou et al. 2025에서는 30 MPa에서 작던 유지율 격차가 2 MPa에서 미세한 SE 85.6 %, 거친 SE 63.3 %로 벌어졌다. [근거: Kim et al. 2026 (`kim2026_catholyte_size_effect_dry_processed_high_loading_nmc811_lpscl`); Zhang et al. 2026 (`zhang2026_se_particle_size_d50_d90_ratio_lpscl_li_metal_assb`); Chen et al. 2025 (`chen2025_medium_nanosized_lpscl_catholyte_size_ncm811_long_cycle`); Zhou et al. 2025 (`tailored_cathode_microstructure_low_pressure_assb`)]

### 펠릿 전도도와 입도

순수 SE 펠릿의 전도도가 입도를 따르는지는 논문마다 답이 다르다. 체로 나눈 Li₆PS₅Cl을 쓴 Yadav et al. 2021과 누르는 중에 잰 Faka et al. 2026에서는 큰 입자가 더 치밀했고 전도도도 높았다. t-Li₇SiPS₈을 쓴 Schneider et al. 2023에서는 더 치밀한 작은 분율의 최대 σ가 4.1 mS/cm로 큰 분율의 5.7 mS/cm보다 낮았다. 다만 압력을 빼 0.01 GPa에 이르면 두 분율의 순서가 뒤집혔다. Schlautmann et al. 2023은 Faka et al. 2026과 D50 구성이 같은 Li₆PS₅Cl을 성형한 뒤에 쟀고, 입도에 따른 차이가 없다고 보았다. [근거: Yadav et al. 2021 (`yadav2021_lpscl_sieved_psd_impedance_tortuosity`); Schlautmann et al. 2023 (`schlautmann2023_se_particle_size_composite_transport`); Schneider et al. 2023 (`schneider2023_particle_size_pressure_transport`); Faka et al. 2026 (`faka2026_particle_size_consolidation_strain_lpscl`)]

습식 밀링으로 SE를 줄인 네 편에서는 펠릿 전도도가 함께 떨어졌다. König et al. 2023의 SE는 4.43에서 1.09 mS/cm로, 볼밀로 줄인 Chen et al. 2025의 Li₆PS₅Cl도 5.9에서 0.6 mS/cm까지 낮아졌다. Lin et al. 2025와 Yano et al. 2026의 Li₆PS₅Cl, Nakamura et al. 2023의 Li₃PS₄도 방향이 같다. Ohsaki et al. 2021은 합성한 Li₃PS₄를 분쇄하지 않고 원료 Li₂S를 먼저 줄여 입자를 93 ± 34 nm까지 작게 했다. 이 분말의 이온전도도는 10⁻⁴ S/cm 대에 머물렀지만, 측정 온도와 펠릿 밀도가 원문에 없다. [근거: Ohsaki et al. 2021 (`ohsaki2021_liquid_phase_shaking_li3ps4_size_control_fine_li2s`); König et al. 2023 (`koenig2023_wet_milling_se_ion_tortuosity_composite_cathode`); Nakamura et al. 2023 (`nakamura2023_sulfide_se_wet_milling_coalescence_dry_coating_ncm`); Lin et al. 2025 (`lin2025_submicron_lpscl_cathode_li_kinetics`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`); Chen et al. 2025 (`chen2025_medium_nanosized_lpscl_catholyte_size_ncm811_long_cycle`)]

### 이온 경로를 정하는 것

SE를 작게 할 때 양극의 유효 이온 전도도가 오르는지는 대체로 펠릿 전도도가 유지됐는지를 따랐지만, 어긋난 예도 있다. 작은 SE의 펠릿 전도도가 그대로였던 Schlautmann et al. 2023에서는 0.165에서 0.254 mS cm⁻¹로 올랐다. 습식 밀링한 SE를 쓴 König et al. 2023에서는 SE가 가장 적은 조성의 값이 거의 그대로라고 검토 측이 계산했고, 작은 쪽 펠릿의 전도도가 낮았던 Yadav et al. 2021과 Yano et al. 2026에서는 양극의 값도 작은 쪽이 낮았다. 검토 측은 Yadav et al. 2021에서 큰 SE가 얻은 이득의 대부분이 펠릿 전도도 차이에서 넘어온 것이라고 본다. 그러나 Guo et al. 2026에서는 가는 분말의 펠릿 전도도가 낮은데도 네 조성 가운데 셋에서 양극의 이온 전도도가 가는 쪽이 높았다. [근거: Yadav et al. 2021 (`yadav2021_lpscl_sieved_psd_impedance_tortuosity`); König et al. 2023 (`koenig2023_wet_milling_se_ion_tortuosity_composite_cathode`); Schlautmann et al. 2023 (`schlautmann2023_se_particle_size_composite_transport`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`); Guo et al. 2026 (`guo2026_se_particle_size_cam_fraction_coupling_ncm90_lammps_packing`)]

입도를 바꿀 때 경로의 연결, 굴곡, 입자 수가 함께 움직이지는 않는다. SE 경로로 이어진 활물질(CAM)만 세는 Shi et al. 2019의 이산요소법(DEM) 계산에서는 로딩이 높을수록 완전 이용에 필요한 CAM 대 SE 크기비가 커졌다. Zhou et al. 2025의 FIB-SEM 재구성에서는 SE를 잘게 하자 SE 상의 굴곡도(tortuosity)가 1.84에서 1.21로 낮아졌지만, 2D 단면 한 곳씩을 셈한 Kim et al. 2026에서는 중간 크기의 굴곡도가 가장 낮았다. 반면 Yano et al. 2026의 DEM에서는 볼밀 분말이 늘어도 기하 굴곡도가 거의 평평했고, 경로당 입자 수만 평균 20.5에서 26.3으로 늘었다. 산화물 SE와 흑연을 다룬 Park et al. 2020의 가상 전극에서는 원기둥형 SE가 접촉면적을 잃고도 경로를 이어 율특성이 가장 좋았다. [근거: Shi et al. 2019 (`shi2019_high_am_loading_particle_size_assb`); Park et al. 2020 (`park2020_dimension_controlled_se_percolation_contact_area`); Zhou et al. 2025 (`tailored_cathode_microstructure_low_pressure_assb`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`); Kim et al. 2026 (`kim2026_catholyte_size_effect_dry_processed_high_loading_nmc811_lpscl`)]

### 넓은 분포의 득실

크기가 섞인 입자는 더 치밀하게 쌓이지만 공극과 응력은 고르지 않게 남는다. McGeary 1961은 진동으로 채운 금속 구에서 직경비가 7을 넘어야 미세 구가 조대 구의 간극을 채운다고 보였다. Cho et al. 2026에서도 같은 압력으로 누른 SE 펠릿 가운데 분포가 넓은 쪽의 평균 기공이 1.73 ± 0.32 %로 좁은 쪽의 6.19 ± 0.46 %보다 낮았다. 그러나 넓은 쪽은 공극이 덩어리로 뭉쳤고, 이 분말로 만든 분리막은 전셀에서 깨졌다. Faka et al. 2026의 DEM은 압축 뒤 격자 변형의 원인을 작은 크기가 아닌 크기 불균일로 돌렸다. [근거: McGeary 1961 (`mcgeary1961_bimodal_sphere_packing`); Cho et al. 2026 (`cho2026_pore_network_homogeneity_powder_compacted_se_separator`); Faka et al. 2026 (`faka2026_particle_size_consolidation_strain_lpscl`)]

좁은 분포가 이온 수송에 이로운지는 두 논문의 결과가 반대다. König et al. 2023에서는 습식 밀링으로 분포가 좁아지자 임피던스로 낸 굴곡도 τ_eff가 35.4에서 8.0으로 내려갔다. Yano et al. 2026에서는 분포가 좁은 볼밀 분말이 늘수록 τ_eff가 2.15에서 6.72로 올랐다. 두 값은 정의가 달라, Yano et al. 2026의 식은 König et al. 2023과 같은 꼴에 제곱근을 씌운 것이고, 검토 측은 두 결과 모두에 밀링한 SE의 펠릿 전도도 하락이 섞여 있다고 본다. 셀에서는 Zhang et al. 2026이 D50이 거의 같아도 D90이 다르면 용량이 갈리는 것을 보고, SE의 크기를 D50 하나로 정할 수 없다고 적었다. [근거: König et al. 2023 (`koenig2023_wet_milling_se_ion_tortuosity_composite_cathode`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`); Zhang et al. 2026 (`zhang2026_se_particle_size_d50_d90_ratio_lpscl_li_metal_assb`)]

### 모델과 평균이 놓치는 것

입자 사이 저항을 넣지 않은 계산은 실측과 어긋나는 곳이 있다. Schlautmann et al. 2023의 GeoDict 계산은 SE가 작을수록 전자 전도가 높다고 예측했지만 실측은 거의 평평했다. Schneider et al. 2023이 DEM 배열로 계산한 σ는 저압에서 실험보다 높았고, 원문은 완전 구 가정을 까닭으로 들었다. Yano et al. 2026은 경로의 입자 수에 비례하는 항을 더했지만, 볼밀 분말이 가장 많은 조성에서 2.54에 그쳐 실험 τ_eff인 6.72에 못 미쳤다. 전자 전도를 높게 낸 Schlautmann et al. 2023의 결과는 접촉 항이 없는 우리 복셀 계산이 상한이라는 예측과 부호가 맞는다. [근거: Schlautmann et al. 2023 (`schlautmann2023_se_particle_size_composite_transport`); Schneider et al. 2023 (`schneider2023_particle_size_pressure_transport`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`)]

전체 평균은 크기별로 갈린 접촉과 응력을 가린다. Pinson et al. 1998의 강철구 층에서는 전체 평균 배위수가 6.29 부근에 머무는 동안 큰 구 하나에 닿는 작은 구가 수십 개까지 늘었다. 간극 등급 흙을 다룬 Sufian et al. 2021의 DEM에서는 가는 입자가 지는 응력 몫이 크기비, 밀도, 전단에 따라 달라졌고, 하나로 정해진 문턱 분율은 없었다. 검토 측은 이 평균 배위수를 가압 뒤의 목표값으로 쓸 수 없고, 응력 몫의 크기도 다른 계로 옮기지 않는다고 본다. 우리 혼합지표에서도 입자 수 분율을 접촉 기회의 분율로 쓰면 이웃이 많은 큰 구의 몫을 작게 잡는다. [근거: 혼합지표의 분모를 정하려면 입자 수와 접촉 끝점 수를 구별해야 한다 · Pinson et al. 1998 (`pinson1998_coordination_number_binary_sphere_mixtures`); Sufian et al. 2021 (`sufian2021_gap_graded_dem_stress_partition_fine_coarse_fabric`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 강체 구 이성분 최대밀도, 직경비 7 이상 | 86.0 % | McGeary 1961 (`mcgeary1961_bimodal_sphere_packing`) |
| 98 % 이용률 최소 크기비, CAM 75 wt% | λ_min=2.1 | Shi et al. 2019 (`shi2019_high_am_loading_particle_size_assb`) |
| 무탄소 NCM811 양극 σ_ion, SE 4 µm | 0.254 mS cm⁻¹ | Schlautmann et al. 2023 (`schlautmann2023_se_particle_size_composite_transport`) |
| NCM811 양극 무하중 기공, 작은 대 큰 SE | 11 vs 16 vol % | Jeong et al. 2024 (`jeong2024_operando_densification_chemomechanics_se_size_composite_cathode`) |
| 습식 밀링 Li₆PS₅Cl 펠릿 σ, 25 °C | 1.51 mS cm⁻¹ | Lin et al. 2025 (`lin2025_submicron_lpscl_cathode_li_kinetics`) |
| 미세 SE 양극 100 사이클 유지율, 2 MPa | 85.6 % | Zhou et al. 2025 (`tailored_cathode_microstructure_low_pressure_assb`) |
| 넓은 분포 SE 펠릿 기공, 440 MPa | 1.73 ± 0.32 % | Cho et al. 2026 (`cho2026_pore_network_homogeneity_powder_compacted_se_separator`) |
| 40 µm Li₆PS₅Cl 상대밀도 100 % 압력 | 1 GPa | Faka et al. 2026 (`faka2026_particle_size_consolidation_strain_lpscl`) |

### 아직 열린 문제

- SE 분포 폭만의 효과는 아직 떼어 내지 못했다. Yano et al. 2026은 넓은 분포의 큰 입자가 경로의 입계 수를 줄인다고 해석했고, König et al. 2023은 좁은 분포가 SE를 고르게 퍼뜨렸을 것이라고 적었다. 검토 측은 Yano et al. 2026과 Cho et al. 2026에서 D50과 치밀한 정도도 함께 바뀌어 폭의 몫을 가를 수 없다고 본다. 우리 접촉망으로는 같은 D50에서 폭만 바꾼 packing을 비교하는 시험을 제안할 수 있다. [근거: König et al. 2023 (`koenig2023_wet_milling_se_ion_tortuosity_composite_cathode`); Cho et al. 2026 (`cho2026_pore_network_homogeneity_powder_compacted_se_separator`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`)]
- 작은 SE나 밀링한 SE의 펠릿 전도도가 낮은 까닭은 아직 가려지지 않았다. Schneider et al. 2023과 Nakamura et al. 2023은 입계 저항을, Lin et al. 2025는 표면 결함과 원자 무질서를 들었다. Lei et al. 2026은 불순물과 분해도 기여할 수 있다고 적었다. 검토 측은 Schneider et al. 2023의 EIS가 입계 반원을 따로 보지 않았다고 지적한다. [근거: Nakamura et al. 2023 (`nakamura2023_sulfide_se_wet_milling_coalescence_dry_coating_ncm`); Schneider et al. 2023 (`schneider2023_particle_size_pressure_transport`); Lin et al. 2025 (`lin2025_submicron_lpscl_cathode_li_kinetics`); Lei et al. 2026 (`lei2026_se_particle_size_effects_review`)]
- 활물질 비율에 따라 SE 입경과 기공의 관계가 뒤집히는지는 아직 답이 없다. 우리 DEM에서는 활물질 62 wt%와 82 wt% 사이에서 방향이 뒤집힌다. 작은 SE가 기공을 줄인 Jeong et al. 2024의 70 wt% 결과는 그 구간 안의 실측 한 점이다. König et al. 2023에서는 잰 세 조성 모두 습식 밀링한 SE 쪽의 공극이 낮았다. [근거: Sakuda et al. 2016 (`sakuda2016_se_particle_size_electrode_morphology_ncm111_li2s_p2s5_cracking`); König et al. 2023 (`koenig2023_wet_milling_se_ion_tortuosity_composite_cathode`); Jeong et al. 2024 (`jeong2024_operando_densification_chemomechanics_se_size_composite_cathode`)]
- DEM이 입도별 치밀화를 스스로 재현하는지는 확인되지 않았다. Schneider et al. 2023의 DEM은 펠릿 두께를 실험에서 받았고, Shi et al. 2019와 Faka et al. 2026의 DEM은 공극이나 밀도를 보고하지 않았다. Yano et al. 2026의 DEM 상대밀도는 실험과 방향이 같지만 변화 폭이 훨씬 작았다. Shi et al. 2019와 Faka et al. 2026은 SE 영률을 18.5 GPa 그대로 썼고, 우리는 1.35 GPa로 연화해 쓴다. [근거: Shi et al. 2019 (`shi2019_high_am_loading_particle_size_assb`); Schneider et al. 2023 (`schneider2023_particle_size_pressure_transport`); Faka et al. 2026 (`faka2026_particle_size_consolidation_strain_lpscl`); Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`)]

### 먼저 읽을 논문

1. Schlautmann et al. 2023 (`schlautmann2023_se_particle_size_composite_transport`) — 같은 Li₆PS₅Cl의 입도만 바꿔 펠릿, 공극, 이온과 전자 전도, 용량을 함께 재서 나머지 논문을 견줄 바탕이 된다.
2. Shi et al. 2019 (`shi2019_high_am_loading_particle_size_assb`) — CAM 로딩과 크기비가 활물질 이용률을 함께 정한다는 틀을 DEM과 셀 실험으로 보인다.
3. König et al. 2023 (`koenig2023_wet_milling_se_ion_tortuosity_composite_cathode`) — τ_eff와 펠릿 전도도가 함께 떨어진 사례여서 굴곡도와 절대 전도도를 갈라 읽는 법을 익힐 수 있다.
4. Yano et al. 2026 (`yano2026_se_psd_width_ionic_tortuosity_dem`) — 볼밀 분말이 이온 전도를 낮춘 반대 사례이고, 경로당 입자 수가 우리 접촉망의 수송 지표와 바로 이어진다.
5. Cho et al. 2026 (`cho2026_pore_network_homogeneity_powder_compacted_se_separator`) — 평균 기공과 국소 공극이 반대로 나온 사례여서 평균값 하나로 펠릿을 판단할 때의 한계를 보여 준다.

## 이 장의 논문 (23편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `mcgeary1961_bimodal_sphere_packing` | McGeary 1961 | Mechanical Packing of Spherical Particles | 진동으로 채운 강체 구의 packing density는 재료보다 크기비가 정하고, 직경비가 7을 넘어야 미세 구가 조대 구의 간극을 채운다. |
| `pinson1998_coordination_number_binary_sphere_mixtures` | 혼합지표의 분모를 정하려면 입자 수와 접촉 끝점 수를 구별해야 한다 · Pinson et al. 1998 | Coordination number of binary mixtures of spheres | 같은 방법으로 부은 강철구 층에서 전체 평균 배위수는 6.29 부근에 머물렀지만, 큰 구 하나에 닿는 작은 구는 수십 개까지 늘었다. |
| `sakuda2016_se_particle_size_electrode_morphology_ncm111_li2s_p2s5_cracking` | Sakuda et al. 2016 | Electrode morphology in all-solid-state lithium secondary batteries consisting of LiNi1/3Co1/3Mn1/3O2 and Li2S-P2S5 solid electrolytes | 같은 무게비에서 SE 입경을 NCM 입경보다 작게 하면 짧은 건식 혼합만으로 NCM이 SE 기지에 고르게 흩어지고 균열이 줄며 고율 용량이 커진다. |
| `shi2019_high_am_loading_particle_size_assb` | Shi et al. 2019 | High Active Material Loading in All‐Solid‐State Battery Electrode via Particle Size Optimization | 양극 이용률은 CAM 로딩과 입자 크기비 λ에 함께 달리고, 고로딩에서는 SE를 CAM보다 작게 하는 것이 가장 결정적이다. |
| `park2020_dimension_controlled_se_percolation_contact_area` | Park et al. 2020 | Dimension-controlled solid oxide electrolytes for all-solid-state electrodes: Percolation pathways, specific contact area, and effective ionic conductivity | 흑연 음극 가상 전극에서 1D 원기둥 LLZO-Ta는 접촉면적을 잃는 대신 유효 이온전도도를 크게 높여 가장 좋은 성능을 낸다. |
| `ohsaki2021_liquid_phase_shaking_li3ps4_size_control_fine_li2s` | Ohsaki et al. 2021 | Size control of sulfide-based solid electrolyte particles through liquid-phase synthesis | 액상 진탕 합성에서 원료 Li₂S를 미리 줄이면 LPS가 93 nm까지 작아지고, 이온전도도는 10⁻⁴ S/cm 대에 머문다. |
| `sufian2021_gap_graded_dem_stress_partition_fine_coarse_fabric` | Sufian et al. 2021 | Influence of Fabric on Stress Distribution in Gap-Graded Soil | 간극 등급 흙의 DEM에서 가는 입자가 지는 응력 몫은 하나의 문턱 분율로 정해지지 않는다. 그 자리는 크기비, 밀도, 전단에 따라 달라진다. |
| `yadav2021_lpscl_sieved_psd_impedance_tortuosity` | Yadav et al. 2021 | Impact of Sulfide-based Solid Electrolyte Particle Size Distribution on the Electrochemistry of ASSB via Impedance Study | 같은 Li₆PS₅Cl을 체로 나누면 50–150 µm 등급이 순수 SE와 복합양극 모두에서 이온 전도가 높고 굴곡도가 낮았다. |
| `koenig2023_wet_milling_se_ion_tortuosity_composite_cathode` | König et al. 2023 | Mitigating the Ion Transport Tortuosity in Composite Cathodes of All-Solid-State Batteries by Wet Milling of the Solid Electrolyte Particles | SE를 습식으로 더 갈자 복합 양극의 τ_eff는 35.4에서 8.0으로 내려갔지만 순수 SE 펠릿 σ도 4.43에서 1.09 mS/cm로 떨어졌다. |
| `nakamura2023_sulfide_se_wet_milling_coalescence_dry_coating_ncm` | Nakamura et al. 2023 | Wet Milling of Sulfide Solid Electrolyte Powder for All-Solid-State Batteries and Its Application to Dry Coating of Cathode Active Material with Solid Electrolyte | 비정질 Li₃PS₄를 습식으로 갈면 가늘어지면서 합일도 일어나고, NCM 건식 코팅에는 D50 3.4 µm 가루가 가장 고르게 덮었다. |
| `schlautmann2023_se_particle_size_composite_transport` | Schlautmann et al. 2023 | Impact of the Solid Electrolyte Particle Size Distribution in Sulfide‐Based Solid‐State Battery Composites | Li₆PS₅Cl 입도를 줄이면 무탄소 NCM811 복합양극의 공극이 줄어 이온전도와 용량이 오르지만, 전자전도는 거의 그대로다. |
| `schneider2023_particle_size_pressure_transport` | Schneider et al. 2023 | Effect of Particle Size and Pressure on the Transport Properties of the Fast Ion Conductor t ‐Li₇ SiPS₈ | t-Li₇SiPS₈ 펠릿의 σ는 저압에서 입자 재배열과 접촉으로 오르고 고압에서 격자 압축으로 내려가며, 상대밀도보다 입경 분포가 σ를 더 잘 가른다. |
| `jeong2024_operando_densification_chemomechanics_se_size_composite_cathode` | Jeong et al. 2024 | Operando Investigation on the Role of Densification and Chemo‐Mechanics on Solid‐State Cathodes | 고체전해질 입자를 3–5 µm에서 ≈1 µm로 줄이면 무하중 기공이 줄고 두께 방향 리튬화가 고르며 수명이 늘어난다. |
| `chen2025_medium_nanosized_lpscl_catholyte_size_ncm811_long_cycle` | Chen et al. 2025 | Long Cycle Life All-Solid-State Batteries Enabled by Medium Nanosized Catholytes | 탄소 없는 NCM811 양극에서 전해질을 0.49 µm로 줄이면 센 전류의 용량과 수명이 좋아지지만, 0.25 µm까지 줄이면 용량이 4 % 쯤 준다. |
| `lin2025_submicron_lpscl_cathode_li_kinetics` | Lin et al. 2025 | Sub-micrometer Li₆PS₅Cl regulated cathodic Li kinetics in sulfide based all-solid-state batteries | 습식 밀링으로 D50 2.34 µm가 된 Li₆PS₅Cl은 펠릿 전도도가 떨어져도 NCM811 복합양극의 기공, 용량, 수명을 개선했다. |
| `tailored_cathode_microstructure_low_pressure_assb` | Zhou et al. 2025 | Tailored Cathode Composite Microstructure Enables Long Cycle Life at Low Pressure for All-Solid-State Batteries | LPSC를 ~1 µm로 잘게 만들면 NCM811을 고르게 덮어 2 MPa 작동압에서도 100 사이클 뒤 85.6 %를 유지한다. |
| `cho2026_pore_network_homogeneity_powder_compacted_se_separator` | Cho et al. 2026 | Pore-network homogeneity for mechanically reliable powder-compacted solid-electrolyte separators | 넓은 PSD 분말은 펠릿을 더 치밀하게 만들지만 공극을 뭉쳐 남기고, Sn 음극 전셀에서 그 분리막이 깨진다. |
| `faka2026_particle_size_consolidation_strain_lpscl` | Faka et al. 2026 | How Particle Size Affects Consolidation Behavior, Strain and Properties of Li₆PS₅Cl Fast Ionic Conductors | 같은 Li₆PS₅Cl에서 큰 입자는 약 1 GPa에서 상대밀도 100 %에 닿고, 작은 입자는 1.5 GPa에서도 95 %에 머물며, 변형은 크기 불균일에서 온다. |
| `guo2026_se_particle_size_cam_fraction_coupling_ncm90_lammps_packing` | Guo et al. 2026 | Particle Size and Composition Coupling Determine the Interfacial Stability in Sulfide All-Solid-State Battery Composite Cathodes | 가는 Li₆PS₅Cl은 복합 양극의 이온 전도도와 첫 용량을 높이고 전자 전도도를 낮추지만, 입자 크기와 수명을 잇는 자료는 없다. |
| `kim2026_catholyte_size_effect_dry_processed_high_loading_nmc811_lpscl` | Kim et al. 2026 | Dry‐Processed, High‐Loading NMC811 Cathodes for Sulfide Solid‐State Batteries: Catholyte Size Effects | 양극에 섞는 Li₆PS₅Cl을 nano 등급까지 줄이면 모든 시험 전류에서 용량이 가장 크지만, 100회 유지율은 2–3 µm 등급이 92.6 %로 가장 높다. |
| `lei2026_se_particle_size_effects_review` | Lei et al. 2026 | Review of Particle Size Effects of Solid Electrolytes in All-Solid-State Batteries | 작은 SE는 충진, 접촉, 기계 강도에 유리하고 큰 SE는 이온전도와 화학 안정성에 유리하다. 모든 수치는 2차 인용이다. |
| `yano2026_se_psd_width_ionic_tortuosity_dem` | Yano et al. 2026 | Effect of size distribution of solid electrolyte on tortuosity of ionic conductive paths: A combined experimental and simulation study | 거친 꼬리가 있는 원 분말 LPSCl은 볼밀 분말보다 복합양극 이온 전도도가 높았다. DEM 기하 τ는 거의 그대로였고 경로당 입자 수만 늘었다. |
| `zhang2026_se_particle_size_d50_d90_ratio_lpscl_li_metal_assb` | Zhang et al. 2026 | Tailoring Sulfide Particle Size for All‐Solid‐State Lithium Metal Batteries | Li₆PS₅Cl을 36분 분쇄한 등급이 0.5–5C 용량과 수명에서 가장 좋고, 60분까지 더 갈면 용량과 첫 효율, 수명이 모두 그보다 못하다. |
