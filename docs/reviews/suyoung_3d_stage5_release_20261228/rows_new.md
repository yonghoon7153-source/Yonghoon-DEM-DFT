# 근거 지도에 넣을 줄 (제안) — C5 · C6 과, 새 논문 70 편이 건드리는 다른 줄

> 논문 가지 `b8d947f0d`.  줄마다 대는 글은 `quotes_new.tsv` 에 있다.  지도에 이미 있는 말은 되풀이하지 않았다.
> 새 70 편 = 지도의 판 (`0b3c306dd`) 뒤에 들어온 것.  "(예전 논문)" = 그 전부터 서랍에 있었지만 지도에 없던 것.

## 1. C5 · C6 새 글

| 번호 | 우리가 쓰는 것 | 문헌 (값 · 조건 · 논문) | 무시하면 | 판정 · 할 일 |
|---|---|---|---|---|
| C5 | 격자 8 · 12 · 14 칸 (전해질 지름당) · 칸마다 물질점 8 개 · 알갱이 색마다 속도장 · 한 격자점의 접촉을 한꺼번에 품 | 소성 알갱이를 3D 로 누르며 칸을 바꿔 본 논문은 없다.  유한요소 선례 둘도 메시가 하나다: 공 50 개쯤 · 지름당 12.5 요소 (`li2022_mpfem_3d_soft_hard_composite_compaction_vibration_unloading` L73, L74) · 346 알 (`audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface` L285, L287).  틈을 재는 법에 따라 0.01–1.4 칸 일찍 닿고 (`nairn2020_mpm_contact_logistic_regression_normal_separation_xpic` L24), 셋이 만나면 파고듦을 엄밀히 못 막는다 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact` L264).  칸을 줄여도 응력은 2 % 안인데 접촉 넓이는 −23 % 다 (`demirtas2021_mpfem_hollow_sphere_die_compaction` L357, L358) | 12 와 14 는 너무 가깝다: 14 칸에 두 격자 차의 6 배 (1 차) 또는 2.8 배 (2 차) 가 남을 수 있다 [셈].  하중 몫에서 합격한 격자가 접촉 넓이와 되돌아옴에서는 모자란 것도 모른다 | 근거 없음 — 세 점으로 남은 오차를 적고, 접촉 넓이와 되돌아옴은 8 ↔ 12 칸 한 짝에서 따로 잰다 |
| C6 | 놓는 단계: 점착이 없어 접촉이 저절로 떨어짐 · 감쇠 0.05 | 두께를 누른 채와 놓은 뒤로 잰 황화물 복합 양극은 없지만 전도도는 있다: 375 → 50 MPa 에 전자 −44 ~ −48 % · 이온 그대로 (`schubert2026_pressure_dependence_charge_transport_ncm82_lpscl_composite_cathode` L24, L25).  다이 안 두께: 전해질 +1.62 · 활물질 +7.90 % (위 끝 · 불확실 `miss2026_insitu_conductivity_porosity_pressure_compaction` L31, L334) ↔ 다른 활물질 +3.8 · 무른 가루를 섞으면 +2.9 % (`yano2024_eepa_binary_mixture_plasticity_compression_dem` L157).  점착 없이 놓은 2D 계산은 바닥이 갈라졌다 (`zhou2019_mpfem_2d_copper_powder_die_compaction_release` L119) | 0.28 J/m² 는 되돌아옴을 0.72–0.95 배로만 줄여 (`martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L275) "없음" 과 짝지어도 참값을 못 감싼다 | 다름 — 세 팔: 없음 · 0.28 (눌린 면만 · 겪은 압력을 기억) · 끝까지 붙음.  30 · 10 · 3 MPa 와 떨어질 때에서 높이와 옆 압력을 읽고, 속도와 감쇠를 하나씩 바꿔 본다 |

- C5 에서 내린 것: 8–32 칸이 흔하다 · 물체 둘까지만 유도됐다 · 경계 처리로 1 차로 떨어진다 는 세 줄 (cummins · bardenhagen · steffen).  작은 침대의 8 · 12 · 16 칸 값 (0.928 · 0.923 · 0.921) 은 단계 ④ 등록 글에 있다.
- C6 에서 내린 것: 찬 펠릿 굽힘 13.3–18.0 MPa (W3 에 이미 있음) · 재료가 다르고 한쪽이 소성이면 떨어지는 때가 다르다는 줄 (`bardenhagen2001_mpm_improved_contact_granular_stress_waves` L22 → 엔진 시험 넷째로).

## 2. 함께 고쳐야 말이 맞는 줄 (어긋남)

| 지도 줄 | 지금 글 | 바꿀 글 | 자리 |
|---|---|---|---|
| **T6** | "복합 전극을 눌렀다 빼며 잰 것은 없음" | **이제 있다**: 375 MPa 로 누른 NCM82 : Li₆PS₅Cl 을 빼지 않고 50 · 2 MPa 로 내리면 전자 0.52–0.56 · 0.13–0.31 배, 이온 0.99–1.06 · 0.58–0.86 배.  풀었다가 50 MPa 를 다시 걸면 전자 −67 ~ −76 % · 이온 −15 ~ −23 %.  어느 길인지 늘 적는다 | `schubert2026_pressure_dependence_charge_transport_ncm82_lpscl_composite_cathode` L24, L25, L84, L174, L176, L178, L180, L184, L186, L188, L190 |
| **§7 단계 ⑤ 줄** | 전해질 +1.62 % · 활물질 +7.90 % 하나 | ① 두께: 전해질 +1.62 · 활물질 +3.8 · 4 쯤 · 7.90 % (불확실) · NCM + 무른 가루 +2.9–3.8 % ② 전도도의 비 (내림 길): 위 줄 ③ 남은 옆 압력 ÷ 꼭대기 0.10–0.12 (정제) ④ 놓은 뒤 단면의 기공 11.8–14.9 % (375 MPa · 70 : 30) | `miss2026_insitu_conductivity_porosity_pressure_compaction` L31, L334 · `yano2024_eepa_binary_mixture_plasticity_compression_dem` L157 (예전 논문) · `horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties` L188 (예전) · `zunker2025_dem_large_deformation_compaction` L86 (예전) · `schubert2026_pressure_dependence_charge_transport_ncm82_lpscl_composite_cathode` L105 |
| **§7 단계 ⑤ 의 "조심할 것"** | "복합체가 둘 사이라는 보장은 없다" | 그대로 두되 덧붙임: 섞은 약 가루 셋은 모두 두 끝 사이였다 ↔ 단단한 구를 30 vol% 넘게 섞은 계산은 1.19 배까지 넘었다 | `berkenkemper2023_compressibility_descriptors_binary_mixtures_deformation` L124, L125, L126 (예전) · `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L32 |
| **W2 · W3** | 입계 에너지 0.11–0.56 J/m² 를 "아래 한계" 로 부름 | 더 센 말이 된다: 같은 값을 눌린 구 더미의 식에 넣으면 놓은 뒤 당김 세기가 0.3–7 MPa 뿐이라 잰 굽힘 13.3–18.0 MPa 에 못 미친다 → 실물의 붙음은 이보다 세다는 쪽이다 [풀이 · 식의 유효 범위 가장자리] | `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L275 · `perera2024_fracture_toughening_solid_electrolytes_thesis` L108 |
| **M1** | 전해질끼리 점착력 ÷ 무게 = 0.21 · 21 · 212 | 실제 1 µm 알갱이면 10⁴–10⁶ 자리다 (표면 에너지를 가정한 셈 · 두 편) → 우리 축은 "키운 알갱이의 값" 이라는 표지를 늘 단다.  본드 수의 정의가 떼는 힘 ÷ 무게라는 것 (÷ 6.75) 은 굳어졌다 | `khala2023_dry_powder_coating_regime_map_stokes_bond_dem` L22 · `tripathi2027_contact_models_fine_powder_adhesion_bond_number_review` L23 · `castellanos2005_interparticle_forces_bulk_behaviour_dry_fine_powders_review` L21 |

## 3. 좁혀지는 줄

| 지도 줄 | 무엇이 좁혀지나 | 자리 |
|---|---|---|
| **P7** (속도 · 유지) | "실험보다 10⁸ 배 짧은 유지" 의 크기를 적을 수 있다: 속도 25 배에 기공 1 %p 쯤, 1,200 배에 2 %p 쯤 (셈 · 뒤는 외삽).  오래 두면 0–3.6 %p.  첫 압밀의 속도를 바꾼 실험은 아직 없고, 상온 첫 1 분을 잰 것도 없다.  **놓는 속도**는 상관이 있을 수 있다: 살짝 다시 눌렀다 천천히 빼면 전도도 1.60, 빨리 빼면 1.05 mS/cm | `vazquezmercado2026_granular_creep_strain_rate_lpscl_separator_dem_xct` L19, L27, L29, L431 · `perrenot2024_amorphous_li3ps4_room_temperature_sintering_pressure_hold_time_fibsem` L102 · `hayashi2026_wip_holding_time_ncm111_lpscl_cathode_void_xct_eis` L267 |
| **P3** (항복 · 시간 의존 없음) | 황화물 유리의 유동 응력은 속도 열 배에 5–11 % 만 바뀐다 → 시간 항을 빼는 대가는 크지 않다.  응력이 풀리는 것을 잰 시험은 없다 | `herbert2024_oxysulfide_glass_se_nanoindentation_length_scale_rate_creep` L25 · `athanasiou2022_sulfide_glass_rate_dependent_viscoplastic_indentation` L27 |
| **P2** (탄성률 22.06) | 같은 재료의 펠릿을 소리로 잰 값 21.3 GPa (454 MPa 로 누르고 뺀 뒤 · 밀도 안 적힘).  기공이 있는 펠릿이니 고체는 이보다 높을 것이다 [풀이].  β-Li₃PS₄ 는 상대밀도 58 → 80 % 에 4.5 → 12.1 GPa 로 뛴다.  **놓는 단계에서는 이 값이 되돌아옴에 바로 걸린다** (강성은 탄성률이 정하고 항복과 무관) | `kim2025_halogen_rich_argyrodite_42_compositions_elastic_modulus_map` L28, L64 · `baranowski2016_li3ps4_nanoindentation_ultrasonic_modulus_porous_pellet` L40 · `martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem` L27 |
| **C4** (하중 몫) | 같은 침대가 세는 법만으로 0.10 · 0.37 · 0.60 이 된다 → 알갱이 안 평균 응력으로 센다고 적고, 세 접촉 종류의 몫을 함께 적는다.  접촉마다 같은 힘이라면 단단한–단단한 몫은 0.004–0.06 뿐이다 (고체의 73 vol% 가 활물질일 때 · 셈).  복합 양극을 잰 새 논문도 하중 몫은 "숫자 없음" | `sufian2021_gap_graded_dem_stress_partition_fine_coarse_fabric` L29, L31, L34 · `storakers1999_viscoplastic_compaction_composite_powders_constraint_factor` L30 · `schubert2026_pressure_dependence_charge_transport_ncm82_lpscl_composite_cathode` L109 |
| **C5** (위 글 밖) | 2D 탄성 원판 400 개에서는 겉면 점을 지름당 18 개에서 20 개로 늘려도 응력이 같다 (0.147) — 소성 · 놓기 · 3D 는 없다 | `nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction` L28, L105 |
| **P4** (전해질끼리 마찰) | 마찰의 몫은 상대밀도 0.82–0.88 에서 크고 0.95 에서 거의 사라진다 (2D · 마찰 0 이면 드는 응력이 0.12–0.65 배 → 0.93–0.99 배) → 우리 표적 (0.885) 은 마찰이 아직 듣는 자리다 | `procopio2005_mpfem_2d_multiaxial_compaction_loose_to_high_density` L28 |
| **D1** (강성을 18 배 낮춤) | 놓기에서는 낮춘 강성이 바로 되돌아옴의 배수가 된다: 부착이 없으면 접촉 압력 ÷ 탄성률에 비례하고, 탄성률은 누름이 아니라 뺌만 바꾼다.  접촉을 따로 보는 식의 벽 응력은 상대밀도 0.85 까지 | `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L24 · `gonzalez2019_loading_unloading_contact_law_bonding_strength_die_compaction` L20, L26 · `harthong2012_contact_impingement_elastic_plastic_spheres_high_density_dem_mpfem` L27 · `thornton2017_elastic_plastic_normal_contact_models_adhesion_restitution` L18 |
| **D3** (누른 채 ↔ 뺀 뒤) | 소성 구 계산도 같은 크기다: 놓으면 기공 +1.1–3.3 %p | `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L26 |
| **D4** (접촉 면적) | 황화물 가루층 속 한 알갱이의 닿은 몫이 누르는 동안 6.0 → 34.9 % 로 는다 (16.5 → 94.1 MPa · CT · 정의가 거칠고 알갱이 둘) → 압력에 따른 접촉 면적을 견줄 실측 하나 | `kodama2020_single_particle_sulfide_se_insitu_xct_contact_ratio_sphericity` L28 |
| **M5** (점착 닻) | 둘째 탐침 자료가 생겼다: Li₆PS₅Cl 펠릿 겉을 떼는 힘 22 nN (가운데값) — 탐침 재질과 누른 힘이 없어 **입력으로는 못 쓴다** | `dixit2022_afm_adhesion_lps_lpscl_pellet_polymer_composite_surfaces` L19, L23 |
| **T2c** (입계 · 계면 저항) | 활물질–전해질의 순수 접촉 저항은 여전히 없다.  코팅이 양극 쪽 저항을 2.7 배 (670 → 250) 에서 스무 배 (715 → 35 Ω·cm²) 까지 줄인 두 예 (다른 전해질).  Na 계의 입계 계산은 옮길 수 없다 | `machida2012_zro2_coated_nmc111_amorphous_li3ps4_cycling_impedance` L27 · `ohta2006_li4ti5o12_buffer_coated_licoo2_thickness_interfacial_resistance_rate` L25 · `dawson2019_grain_boundaries_na3ps4_na3po4_polycrystal_md` L31 |
| **T4b** (VGCF) | 섬유가 거의 다 이어지는 함량이 3 wt% 쯤 (다른 전해질) | `randau2021_carbon_additive_morphology_vgcf_alumina_coated_microwire_composite_cathode` L23 |

## 4. 굳어지는 줄

| 지도 줄 | 무엇이 받쳐지나 | 자리 |
|---|---|---|
| **W4** (손상은 방전 뒤의 충전에서) | 벗기는 동안 전해질은 압축이라 금이 안 가고, 도금할 때 당겨져 금이 간다고 푼 모형 · 도금 중에 난 균열을 바로 본 논문 둘 | `wang2023_phase_field_void_mediated_cracking_li_penetration` L27, L28 · `ning2021_plating_induced_cracking_spallation_transverse_lpscl_xct` L4 · `duan2023_operando_sem_lpscl_cracking_li_filament_al2o3_fiber` L28 |
| **C1** (활물질 골격) | 무른 알갱이보다 2–3 배 큰 단단한 알갱이는 고체의 0.36–0.38 부터 벽에서 벽까지 이어진다.  우리는 0.57 [셈] 이라 넘는다 (크기비 6 은 자료 밖 · 하중을 셈한 것은 아님) | `bouvard1991_percolation_coordination_binary_powder_mixture_size_ratio` L4, L48 |
| **C2** (활물질 강도) | 평판으로 부순 세기가 하나 더: 216 ± 73 · 223 ± 53 MPa (힘 ÷ 지름² 이면 1.12 배) — 우리 알갱이의 330 보다 여전히 작다.  성형압에 깨졌다는 직접 증거는 없다 | `cunez2026_secondary_nmc_fracture_strength_fabrication_pressure_cfd_dem` L23, L25, L30 |
| **M3** (떼는 힘을 지킴) | 강성은 떼는 힘을 1.33 배 안에서만 바꾼다 (눌리지 않은 탄성 접촉에서만) | `tripathi2027_contact_models_fine_powder_adhesion_bond_number_review` L26, L72 |
| **T3** (수송 굴곡도의 정의) | 같은 식을 쓰고, 영상에 안 보이는 탄소–바인더가 값을 1.42–1.81 배로 키운다고 셈한 논문 | `usseglioviretta2018_tortuosity_factor_xct_cbd_correction_macromodel_blocking_electrolyte` L22 |
| **W2** (입계 에너지의 띠) | 다른 황화물 (β-Li₃PS₄) 의 벽개 값도 두 면으로 0.64 J/m² 라 같은 띠 (0.11–1.02) 안이다 (원자 계산) | `lepley2013_li3ps4_li3po4_surface_energy_li_interface_first_principles` L23 |
| **P1** (전해질 기공) | 300 MPa 안팎의 다른 황화물 둘도 크게 갈린다: 유리 10.8 % (분모 1.88) ↔ 결정 20 % (분모 1.87 · 뺀 뒤) | `diallo2024_lps_pellet_density_li_filament_percolating_pores` L28 · `baranowski2016_li3ps4_nanoindentation_ultrasonic_modulus_porous_pellet` L99 |

## 5. 건드리지 않는 것

- 새 70 편 가운데 리튬 쪽 빈 곳을 다룬 일곱 (agier 2022 · barai 2024 · yan 2022 · zhao 2022 상장 · roach 2025 · lewis 2021 · lee 2021) 은 W4 의 뜻을 바꾸지 않는다.  양극 쪽에 옮길 값은 없다고 한 편이 스스로 적는다 (`zhao2022_phase_field_void_evolution_li_llzo_creep_stack_pressure` L31).
- 계면 화학 · 코팅 (auvergniot 2017 · banerjee 2019 · tang 2018 · tan 2019 · zhang 2017 · zhang 2018 · ohta 2007 · ito 2014) 과 가루 코팅 (chen 2008 · yang 2005 · duong 2004 · nakamura 2023 · hayakawa 2022 겉모양) 은 지도의 값이나 판정을 바꾸지 않는다.
- 그 밖의 아홉: diaz 2024 (잰 것은 세기가 아니라 리튬이 미는 힘) · dixit 2020 (LPS 균열 CT) · lin 2025 (산화물 상장 모형) · zhao 2022 입자 (반응으로 부풀어 깨짐 — 누를 때의 문턱이 아님) · sammis 1986 (다이 안 누르기에는 안 옮겨짐) · koerber 2024 (바인더 시트) · kim 2024 LGPS (압입의 되돌아옴 — 펠릿의 것이 아님) · meyer 2026 (흑연 + PTFE 시트) · lemiale 2010 (하중을 내린 계산 없음).
- 단계 5 근거 글에만 쓴 여섯: guilkey 2023 · nairn 2013 · lundkvist 2024 · perrenot 2023 · so 2025 · yamamoto 2020.
- **읽은 깊이** — 이 절의 처음 두 무리 (스무 편) 와 '굳어지는 줄' 의 여러 편은 제목과 결론 표, 그리고 댄 줄만 보았다.  지도에 옮기기 전에 그 줄의 앞뒤를 한 번 더 읽는다.
