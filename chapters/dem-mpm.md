# MPM과 연속체 모형

전극 미세구조 · 공정 · 장 `dem-mpm` · 논문 32편 · 읽기 카드 31편

> 물질점법과 연속체 구성 모형.

## 장 서문 — 물질점법은 붙기만 하던 접촉을 분리까지 넓혔고 탈압 검증이 남았다

*읽기 카드 31편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-30*

물질점법(MPM)은 응력과 소성 이력을 물질점에 싣고 운동량은 걸음마다 새로 까는 격자에서 풀어, 격자가 엉키지 않은 채 큰 변형을 따라간다. [근거: Sulsky · Chen · Schreyer 1994 (`sulsky1994_mpm_particle_method_history_dependent_materials`); de Vaucorbeil, Nguyen, Sinaie, Wu 2020 (`devaucorbeil2020_mpm_after_25_years_review`)]

중심 질문은 DEM의 점접촉으로 다룰 수 없을 만큼 눌린 알갱이가 닿고 미끄러지고 떨어지는 과정을 이 방법으로 얼마나 맞게 푸느냐다. [근거: Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`); Nguyen et al. 2017 (`nguyen2017_mpm_bpm_deformable_particle_compaction`); Nairn et al. 2020 (`nairn2020_mpm_contact_logistic_regression_normal_separation_xpic`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`)]

보간 잡음과 접촉 붙음을 줄이는 처방이 나와 2D 원판 묶음은 충전 분율 Φ 0.98까지 눌렸지만, 압력을 빼면서 접촉이 떨어지는 과정은 아직 검증되지 않았다. [근거: Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`); Bardenhagen, Kober 2004 (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing`); Nairn et al. 2020 (`nairn2020_mpm_contact_logistic_regression_normal_separation_xpic`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`); Guilkey et al. 2023 (`guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone`); Nezamabadi · Radjai 2024 (`nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction`)]

### 잡음은 어디서 오나

물질점법의 응력 잡음은 물질점이 격자 셀의 경계를 넘을 때 생긴다. Bardenhagen & Kober 2004는 격자와 물질점을 잇는 보간 함수가 매끈하지 않은 데서 원인을 찾고, 물질점에 영역을 주어 보간을 매끈하게 한 GIMP를 내놓았다. 중력으로 천천히 누른 1D 막대에서 검토 측이 그림에서 읽은 응력의 최대 편차는 기존 MPM이 기둥 무게의 14 %, GIMP가 1.7 %였다. Steffen et al. 2008은 노드에서 내부력을 더할 때 생기는 적분 오차를 따져, 매끈한 보간이 이 오차를 2차로 낮춘다고 보였다. 매끈하게 하는 길이가 입자 폭보다 짧거나 경계 밖 노드에 속도를 처방하면 정확도 차수는 1차로 떨어졌다. [근거: Bardenhagen, Kober 2004 (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing`); Steffen · Wallstedt · Guilkey · Kirby · Berzins 2008 (`steffen2008_mpm_implementation_choices_gimp_bspline_boundary`)]

변형이 커지면 입자 영역을 얼마나 충실히 따라가느냐가 계산의 한계를 정한다. 영역을 직사각형으로 두고 크기만 바꾸는 cpGIMP는 Steffen et al. 2008의 축 정렬 시험에서는 2차로 수렴했지만, Sadeghirad et al. 2011의 휘는 외팔보에서는 회전으로 영역이 줄어 재료가 떨어져 나갔다. Sadeghirad et al. 2011의 CPDI는 영역을 전단과 회전까지 담은 평행사변형으로 실어 날랐고, 다른 세 방법이 끊긴 중력 1000 m/s²의 막대에서도 이어졌다. de Vaucorbeil et al. 2020은 CPDI가 극단적 인장에서도 수치로 끊기지 않는다고 적었지만, 원 논문의 45° 돌린 막대는 축 정렬 계단 배치로 나누자 CPDI로도 끊겼다. 회전체를 단면 하나로 푼 Nairn & Guilkey 2015에서는 축을 넘는 영역을 잘라야 축 근처 입자의 상대 부피가 고르게 나왔다. [근거: Steffen · Wallstedt · Guilkey · Kirby · Berzins 2008 (`steffen2008_mpm_implementation_choices_gimp_bspline_boundary`); Sadeghirad et al. 2011 (`sadeghirad2011_mpm_cpdi_convected_particle_domain_extension_instability`); Nairn · Guilkey 2015 (`nairn2015_mpm_axisymmetric_gimp_cpdi_shape_functions`); de Vaucorbeil, Nguyen, Sinaie, Wu 2020 (`devaucorbeil2020_mpm_after_25_years_review`)]

### 촘촘하면 정확한가

셀당 물질점을 늘리는 것이 이로운지는 논문마다 갈린다. Bardenhagen & Kober 2004는 막대 충격에서 물질점을 늘리자 MPM 해가 더 시끄러워졌다며, 적을수록 유리하다고 적었다. Guilkey & Weiss 2003의 암시 계산은 반대로 셀당 입자 2 × 2로는 30 % 압축을 넘어 수렴하지 못했고, 한 방향만 셋으로 늘려도 수렴했다. Steffen et al. 2010은 적분 오차가 셀당 물질점 수의 역수에 비례하므로, 선형 보간에서 이 수를 고정하면 격자를 조여도 변위 오차가 줄지 않는다고 적었다. 앞의 결과는 변형이 작은 막대의 셀 넘김 잡음에서, 뒤의 둘은 큰 압축의 수렴과 적분 오차에서 나와 조건이 다르다. [근거: Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`); Bardenhagen, Kober 2004 (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing`); Steffen et al. 2010 (`steffen2010_mpm_space_time_error_balance_moving_mesh`)]

시간 적분에서는 정확도와 비용이 서로 반대로 간다. Cummins & Brackbill 2002는 알갱이가 부딪힐 때 명시 계산에 쌓이던 거짓 에너지가 암시 계산에서는 사라진다고 보였다. Guilkey & Weiss 2003의 빌릿 압축에서도 암시 해는 유한요소 해와 가로 변위가 2.1–2.5 % 차로 맞아 명시보다 정확했지만, 걸음당 계산 시간은 명시의 309배였다. 원문은 판이 더 느리면 암시가 효율까지 준다고 보았으나, 우리 판 속도에서 얻는 걸음 수 이득은 42–125배라 이 비용에 못 미친다. Steffen et al. 2010은 안정 한계 근처의 명시 걸음이면 대부분 충분하다고 적었지만, 그 근거는 접촉과 소성이 없는 1D 막대다. [근거: Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`); Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`); Steffen et al. 2010 (`steffen2010_mpm_space_time_error_balance_moving_mesh`)]

### 붙은 입자를 떼는 법

격자 속도장이 하나면 닿은 물체는 미끄러지지 않고 붙는다. Sulsky et al. 1994는 이를 이점으로 보고 접촉 알고리즘 없이 탄성 원판의 충돌과 되튐을 풀었지만, Tupek et al. 2021은 충분히 가까워진 물체가 되튀지 못한다고 적었다. Guilkey et al. 2023의 사암에서는 한 속도장 계산의 모듈러스가 실험보다 높았고, 마찰만 두면 낮았으며, 결합을 응집 영역으로 넣으면 실험에 가까웠다. Bardenhagen et al. 2000은 알갱이마다 속도장을 두고 질량중심 속도장과 견주어 분리와 Coulomb 마찰을 넣었고, 원판 369개의 전단에서 붙는 접촉보다 소성 변형이 적게 나왔다. Bardenhagen et al. 2001은 떨어지는 때를 속도만으로 정하지 않고, 수직 견인력이 압축인 동안 접촉을 유지하도록 고쳤다. [근거: Sulsky · Chen · Schreyer 1994 (`sulsky1994_mpm_particle_method_history_dependent_materials`); Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`); Bardenhagen, Guilkey 외 4 인 2001 (`bardenhagen2001_mpm_improved_contact_granular_stress_waves`); Tupek et al. 2021 (`tupek2021_apic_grid_transfer_momentum_preserving_frictional_contact`); Guilkey et al. 2023 (`guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone`)]

알갱이가 많아지면 속도장을 몇 장 두느냐가 쟁점이 된다. Homel & Herbold 2017은 손상이나 표면 표지의 기울기로 노드마다 물질을 두 장에 나누었고, 2D 덧비용은 한 속도장 대비 +30–50 %였다. Nezamabadi & Radjai 2024는 알갱이마다 처음 배치에 고정한 격자를 두고, 접촉은 겉면 물질점끼리 따로 풀었다. 속도장이 하나인 우리 MPM에 알갱이별 장을 통째로 두면 약 30 TB가 들지만, 앞의 방법은 1.81 GB로, 뒤의 방법은 GB 대로 내려온다고 우리는 어림했다. 상대가 강체라면 Hu et al. 2018처럼 격자 한 장에서 표면 양쪽을 가르거나, Singer et al. 2022처럼 DEM으로 풀어 경계에서 힘과 변위만 주고받는 길도 있다. [근거: Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`); Hu et al. 2018 (`hu2018_mls_mpm_cpic_two_way_rigid_coupling`); Singer et al. 2022 (`singer2022_partitioned_mpm_dem_coupling_kratos`); Nezamabadi · Radjai 2024 (`nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction`)]

### 법선과 틈이 답을 가른다

속도장을 나누어도 접촉 법선이 틀리면 답이 크게 어긋난다. Nairn 2013의 겹이음에서는 자유 끝의 법선이 틀리자 계면이 덜 미끄러졌고, 그림에서 읽은 강성은 해석해의 8.6배까지 커졌다. Lemiale et al. 2010은 크게 변형된 덩이보다 강체 벽 쪽 기울기를 10배 우선해, 유한요소에 가까운 변형 모양을 얻었다고 적었다. Nairn et al. 2020은 노드 둘레의 물질점을 로지스틱 회귀로 갈라 법선을 정했고, 두 블록을 20 % 단축할 때 응력 오차가 1 % 안이라고 적었다. 앞의 처방은 멈춘 강체 벽에서만 시험했고, 뒤의 처방은 굽은 알갱이끼리의 접촉을 정답과 견주지 않았다. [근거: Lemiale · Nairn · Hurmane 2010 (`lemiale2010_mpm_ecap_large_plastic_strain_sharp_corner_contact_normals`); Nairn 2013 (`nairn2013_mpm_imperfect_interfaces_multimaterial_traction_normals`); Nairn et al. 2020 (`nairn2020_mpm_contact_logistic_regression_normal_separation_xpic`)]

격자에서 판정한 접촉은 재료가 닿기 전에 걸려 틈을 남긴다. Guilkey & Weiss 2003은 물질점이 격자 두 칸 떨어져 있어도 접촉이 시작될 수 있다고 적었고, Homel & Herbold 2017은 이런 틈 때문에 알갱이 압밀의 밀도가 어긋날 수 있다고 적었다. Bardenhagen et al. 2005의 발포체에는 완전 치밀화 지점에서도 기공 약 35 %가 남았는데, 검토 측은 일부가 붙는 접촉이 가둔 격자 크기의 틈일 수 있다고 본다. Lemiale et al. 2010은 위치 차가 0.8 칸보다 작을 때만 닿았다고 보았지만, Nairn et al. 2020은 고정값 하나로는 모든 자리에 맞지 않는다고 적었다. Tupek et al. 2021은 속도 기울기까지 함께 보내는 APIC로 격자 전달을 바꾸자 보이는 틈이 사라졌다고 적었으나, 그림으로 판정한 것이고 까닭도 분명하지 않다. [근거: Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`); Bardenhagen et al. 2005 (`bardenhagen2005_mpm_foam_densification_simulation`); Lemiale · Nairn · Hurmane 2010 (`lemiale2010_mpm_ecap_large_plastic_strain_sharp_corner_contact_normals`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`); Nairn et al. 2020 (`nairn2020_mpm_contact_logistic_regression_normal_separation_xpic`); Tupek et al. 2021 (`tupek2021_apic_grid_transfer_momentum_preserving_frictional_contact`)]

### 압밀을 어디까지 풀었나

2D 원판 묶음을 높은 충전 분율까지 누르면 자리바꿈보다 입자의 모양 변화가 치밀화를 이끌고, Nezamabadi et al. 2022에서는 소성 원판이 탄성 원판보다 낮은 응력으로 공극을 채웠다. 재배열이 끝나는 재밍 뒤에 배위수가 느는 꼴은 엇갈려, Nguyen et al. 2017과 Nezamabadi et al. 2022는 지수 0.5의 거듭제곱 하나로 맞췄고 Nezamabadi & Radjai 2024는 Φ 0.87 위에서 직선으로 바뀐다고 적었다. 마찰의 몫도 달라, Nguyen et al. 2017은 Φ에 영향이 없다고 적었지만 Nezamabadi & Radjai 2024에서는 마찰이 클수록 재밍이 일찍 왔다. 세 편의 Φ는 모두 2D 넓이 분율이라 3D 기공률로 옮길 수 없다. 모래와 고무를 본뜬 탄성 원판을 겉면 물질점끼리 스프링으로 닿게 한 Shi et al. 2025에서는 고무가 많을수록 누르는 힘이 작았지만, 검증은 재료가 하나인 문제로만 했다. [근거: Nguyen et al. 2017 (`nguyen2017_mpm_bpm_deformable_particle_compaction`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`); Nezamabadi · Radjai 2024 (`nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction`); Shi et al. 2025 (`shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial`)]

알갱이 하나를 푸는 계산과 알갱이 묶음을 푸는 계산은 맞는 구성식이 다르다. Stomakhin et al. 2013은 눈을, Klár et al. 2016은 모래를 알갱이로 나누지 않고 한 연속체로 보았다. Quach et al. 2025는 연속체 모형만으로는 결합이 끊어지는 변화를 담기 어렵다고 보고, 물질점마다 붙인 DEM 셀에서 응력을 얻었다. 우리가 모래 구성식을 원형으로 한 Drucker-Prager와 cap을 LPSCl 알갱이 하나하나에 넣자 압밀이 나빠졌고, 검토 측은 거의 비압축인 입자에 부피 수축을 허용한 탓으로 본다. 그래서 우리는 알갱이에는 부피가 변하지 않는 J2를, 균질화한 REV에는 Drucker-Prager와 cap을 나눠 쓴다. [근거: Stomakhin et al. 2013 (`stomakhin2013_mpm_snow_elastoplastic`); Klár et al. 2016 (`klar2016_dp_sand_animation`); Quach et al. 2025 (`quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 초탄성 빌릿 압축, 암시 대 명시 걸음당 시간 비 | 309배 | Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`) |
| 탄성 자중 막대, CPDI 외 세 방법이 끊긴 중력 | 1000 m/s² | Sadeghirad et al. 2011 (`sadeghirad2011_mpm_cpdi_convected_particle_domain_extension_instability`) |
| 2D 파쇄 계산, 두 속도장의 덧비용(한 장 대비) | +30–50 % | Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`) |
| 겹이음 강성, 법선 오류 때 해석해 대비(그림 판독) | 8.6배 | Nairn 2013 (`nairn2013_mpm_imperfect_interfaces_multimaterial_traction_normals`) |
| 탄성 발포체, 완전 치밀화 지점에 남은 기공 | 약 35 % | Bardenhagen et al. 2005 (`bardenhagen2005_mpm_foam_densification_simulation`) |
| 소성 원판 300개, 재밍 충전 분율(2D 넓이) | Φc ≃ 0.8 | Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`) |
| 탄성 원판 400개, 최종 충전 분율(2D 넓이) | Φ 0.98 | Nezamabadi · Radjai 2024 (`nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction`) |
| 금속 분말 2000 MPa, 상대밀도 편차(상대값) | 최대 2.5 % | Mohammadhosseinzadeh et al. 2026 (`pycompact2025_dem_mpfem_workflow`) |

### 아직 열린 문제

- 압력을 빼면서 입자 사이가 떨어지는 과정은 아직 검증되지 않았다. Nezamabadi et al. 2022의 소성 원판 압밀에는 제하가 없다. Guilkey et al. 2023이 압력을 내린 시험은 결합이 끊기지 않는 조건이었고, 결합이 끊어지는 시험은 압력을 올리기만 했다. Nairn et al. 2018의 부착에는 이력이 없어, 부착을 이기고 미끄러진 면도 힘이 줄면 다시 붙는다. 누른 뒤 빼면서 끊어지는 계산은 우리가 처음 해야 할 몫이다. [근거: Nairn et al. 2018 (`nairn2018_mpm_generalized_contact_adhesion_frictional_heating`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`); Guilkey et al. 2023 (`guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone`)]
- 한 노드에 물체가 셋 이상 모이는 접촉은 아직 어림으로 푼다. Bardenhagen et al. 2001과 Cummins & Brackbill 2002는 둘까지로 가정했다. Nairn 2013과 Nairn et al. 2020은 나머지를 한 덩이로 묶었는데, 이 어림은 운동량을 정확히 보존하지 않는다. Homel & Herbold 2017도 장이 셋 이상이면 쌍별 힘이 침투를 엄밀히 막지 못한다고 적었고, 이 경우의 정량 시험은 싣지 않았다. [근거: Bardenhagen, Guilkey 외 4 인 2001 (`bardenhagen2001_mpm_improved_contact_granular_stress_waves`); Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`); Nairn 2013 (`nairn2013_mpm_imperfect_interfaces_multimaterial_traction_normals`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`); Nairn et al. 2020 (`nairn2020_mpm_contact_logistic_regression_normal_separation_xpic`)]
- 명시 계산이 준정적에 이르렀는지 가를 기준이 서 있지 않다. Bardenhagen et al. 2005는 판 속도를 절반으로 줄여도 응답이 비슷하다고 판정했지만, 검토 측은 구조가 무너지는 구간의 평균 반력이 35 % 다르다고 본다. Gritton et al. 2017은 밀도를 인위로 올린 계산끼리 차이가 작다고 판정했지만, 검토 측은 그림의 눈 대조일 뿐 응력 비교가 없다고 본다. 우리 실측에서는 판 속도를 바꿔도 기하는 같고 정착 응력만 움직여, 형상만으로는 반력을 판정할 수 없다. [근거: Bardenhagen et al. 2005 (`bardenhagen2005_mpm_foam_densification_simulation`); Gritton et al. 2017 (`gritton2017_mpm_chemomechanical_coupling_silicon_anode`)]
- 압밀 응력과 밀도를 맞춰 볼 기준도 아직 없다. Nezamabadi & Radjai 2024의 σ/E는 같은 Φ에서 같은 그룹 앞 논문의 0.36–0.64배다. 검토 측은 이 논문이 압밀에 쓴 해상도가 접촉을 시험한 범위 밖이라고 보며, Nezamabadi et al. 2022에도 수렴 시험이 없다고 지적한다. 실험 밀도와 견준 Mohammadhosseinzadeh et al. 2026은 입자별 유한요소 계산이고, 검토 측은 그 실험이 같은 그룹의 선행 연구라 외부 검증이 아니라고 본다. [근거: Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`); Nezamabadi · Radjai 2024 (`nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction`); Mohammadhosseinzadeh et al. 2026 (`pycompact2025_dem_mpfem_workflow`)]

### 먼저 읽을 논문

1. Sulsky · Chen · Schreyer 1994 (`sulsky1994_mpm_particle_method_history_dependent_materials`) — 물질점이 이력을 싣고 격자를 걸음마다 새로 까는 뼈대와, 속도장 하나에서 생기는 붙음이 여기서 시작한다.
2. Bardenhagen, Kober 2004 (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing`) — 셀 넘김 잡음의 원인과 영역을 둔 보간의 효과를 1D 막대로 따져, 뒤에 나온 보간 변종을 읽는 바탕이 된다.
3. Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`) — 알갱이별 속도장을 질량중심 속도장과 견주는 접촉의 기본형이어서, 뒤의 접촉 논문을 읽는 출발점이 된다.
4. Nairn et al. 2020 (`nairn2020_mpm_contact_logistic_regression_normal_separation_xpic`) — 속도장을 나눈 뒤에도 남는 법선과 틈의 오차를 따로 떼어 시험해, 접촉이 어디서 틀리는지 알 수 있다.
5. Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`) — 소성 입자를 입자별 격자로 눌러, 압밀에서 무엇이 풀렸고 무엇이 빠졌는지 알 수 있다.

## 이 장의 논문 (32편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `sulsky1994_mpm_particle_method_history_dependent_materials` | Sulsky · Chen · Schreyer 1994 | A particle method for history-dependent materials | 소성 변형률과 경화 변수는 물질점이 끝까지 싣고 운동량은 매 걸음 다시 까는 격자에서 다루어, 재격자화와 접촉 알고리즘 없이 2D 탄소성 충돌을 푼다. |
| `bardenhagen2000_mpm_granular_multibody_frictional_contact` | Bardenhagen, Brackbill & Sulsky 2000 | The material-point method for granular materials | 알갱이별 격자 속도장을 공통 질량중심장과 비교하면 짝 탐색 없이 분리와 Coulomb 미끄럼이 되고, 전단 변형 양상이 크게 달라진다. |
| `bardenhagen2001_mpm_improved_contact_granular_stress_waves` | Bardenhagen, Guilkey 외 4인 2001 | An improved contact algorithm for the material point method and application to stress propagation in granular material | 수직 견인력이 압축인 동안 접촉을 유지하고 작은 격자 질량에서 보정을 줄인 MPM 접촉이 3D 구 해석해와 광탄성 무늬를 정성적으로 재현한다. |
| `cummins2002_implicit_mpm_granular_newton_krylov` | Cummins · Brackbill 2002 | An Implicit Particle-in-Cell Method for Granular Materials | θ 암시 판과 행렬 없는 Newton–Krylov로 푼 입상체 MPM은 걸음 크기와 무관하게 L2 안정하고 명시 도약의 에너지 증가를 없앤다. |
| `guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison` | Guilkey · Weiss 2003 | Implicit time integration for the material point method: Quantitative and algorithmic comparisons with the finite element method | 격자 변위 증분을 Newton으로 푸는 암시 MPM은 빌릿 압축에서 FE와 2.1–2.5 % 차로 맞지만 걸음당 계산 시간이 309배 든다. |
| `bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing` | Bardenhagen, Kober 2004 | The generalized interpolation material point method | 원문은 셀 넘김 잡음 때문에 물질점 방법(MPM)을 무한소 변형에만 쓰고, 유한 변형에는 더 매끈한 GIMP 보간을 쓰라고 결론짓는다. |
| `bardenhagen2005_mpm_foam_densification_simulation` | Bardenhagen et al. 2005 | Insight into the physics of foam densification via numerical simulation | 입자 기법 GIMP로 탄성 발포체 단위 셀을 공칭 변형률 90 %까지 누르자, 비압축 기준의 완전 치밀화 지점에서도 기공 약 35 %가 남았다. |
| `lawrence2008_single_vgcnf_elastic_modulus_morphology` | Lawrence et al. 2008 | Elastic Properties and Morphology of Individual Carbon Nanofibers | 같은 섬유의 굽힘 탄성률과 벽 형태를 짝지어 재면 값이 6에서 207 GPa까지 퍼지고, 외벽 비율과 벽 두께가 이를 가른다. |
| `steffen2008_mpm_implementation_choices_gimp_bspline_boundary` | Steffen · Wallstedt · Guilkey · Kirby · Berzins 2008 | Examination and analysis of implementation choices within the material point method MPM | 매끈한 기저는 적분 오차를 2차로 낮추지만, 매끈함 길이가 입자 폭보다 짧거나 경계 밖 노드에 Dirichlet을 걸면 1차로 떨어진다. |
| `lemiale2010_mpm_ecap_large_plastic_strain_sharp_corner_contact_normals` | Lemiale · Nairn · Hurmane 2010 | Material point method simulation of equal channel angular pressing involving large plastic strain and contact through sharp corners | 원문은 날카로운 모서리에서 물질점법(MPM) 접촉이 틀린 주된 까닭을 법선에서 찾았고, 강체 벽 쪽 법선을 우선해 유한요소에 가까운 모양을 얻었다. |
| `steffen2010_mpm_space_time_error_balance_moving_mesh` | Steffen et al. 2010 | Decoupling and balancing of space and time errors in the material point method (MPM) | 명시 물질점법(MPM)에서 공간과 시간 오차가 같아지는 시간 간격은 안정 한계보다 훨씬 커서, 안정 한계 근처 시간 간격이면 충분하다. |
| `sadeghirad2011_mpm_cpdi_convected_particle_domain_extension_instability` | Sadeghirad et al. 2011 | A convected particle domain interpolation technique to extend applicability of the material point method for problems involving massive deformations | 입자 영역을 전체 F로 평행사변형으로 실어 나르는 CPDI는 2D 자중 막대에서 다른 세 MPM 변종이 끊긴 하중에도 이어졌다. |
| `nairn2013_mpm_imperfect_interfaces_multimaterial_traction_normals` | Nairn 2013 | Modeling Imperfect Interfaces in the Material Point Method using Multimaterial Methods | 계면 견인력을 물질점법(MPM) 노드에 내부 힘으로 더하면 탄성 계면이 정답에 가깝게 풀리지만, 법선이 틀리면 계면이 실제보다 훨씬 뻣뻣해진다. |
| `stomakhin2013_mpm_snow_elastoplastic` | Stomakhin et al. 2013 | A material point method for snow simulation | F = F_E·F_P 곱분해와 특이값 클램프 return mapping을 쓴 MPM이 하나의 구성식으로 눈의 흐름, 뭉침, 파쇄를 재현한다. |
| `nairn2015_mpm_axisymmetric_gimp_cpdi_shape_functions` | Nairn · Guilkey 2015 | Axisymmetric form of the generalized interpolation material point method | GIMP를 원통 좌표로 다시 유도하면 r 가중 형상 함수와 후프 항이 생기고, 축에서 영역을 잘라야 축 근처 입자의 J가 고르게 나온다. |
| `klar2016_dp_sand_animation` | Klár et al. 2016 | Drucker-prager elastoplasticity for sand animation | 점착 없는 Drucker-Prager 원뿔을 Hencky 변형률 공간에서 부피를 보존하며 사영하면 MPM으로 모래의 흐름과 붕괴를 재현할 수 있다. |
| `gritton2017_mpm_chemomechanical_coupling_silicon_anode` | Gritton et al. 2017 | Using the material point method to model chemical/mechanical coupling in the deformation of a silicon anode | MPM 입자에 리튬 농도를 싣고 밀도를 인위로 올려 규소 나노기둥의 리튬화와 탈리튬화를 3D로 풀었다. |
| `homel2017_mpm_field_gradient_partitioning_fracture_self_contact` | Homel · Herbold 2017 | Field‐gradient partitioning for fracture and frictional contact in the material point method | 손상장 기울기로 노드마다 물질을 두 속도장에 나누면 알갱이 수와 무관하게 파괴 뒤 마찰 접촉과 자기 접촉을 다룰 수 있다. |
| `nguyen2017_mpm_bpm_deformable_particle_compaction` | Nguyen et al. 2017 | Compaction of granular materials composed of deformable particles | 2D 무른 입자 압밀에서 형상 변화가 치밀화를 지배하고, 마찰 영향은 작으며, 배위수는 두 방법 모두 (Φ−Φ0)^0.5를 따른다. |
| `hu2018_mls_mpm_cpic_two_way_rigid_coupling` | Hu et al. 2018 | A moving least squares material point method with displacement discontinuity and two-way rigid body coupling | MLS-MPM은 APIC의 C_p로 힘과 변형구배를 구해 전달을 약 두 배 빠르게 하고, CPIC는 격자 한 장에서 강체 표면 양쪽 재료를 따로 움직이게 한다. |
| `nairn2018_mpm_generalized_contact_adhesion_frictional_heating` | Nairn et al. 2018 | Generalized contact and improved frictional heating in the material point method | 붙임 운동량의 접선 성분을 마찰 법칙으로 잘라 어떤 법칙이든 넣지만, 부착을 넣으면 노드마다 접촉 넓이가 필요하다. |
| `devaucorbeil2020_mpm_after_25_years_review` | de Vaucorbeil, Nguyen, Sinaie, Wu 2020 | Material point method after 25 years: Theory, implementation, and applications | MPM 25년을 정리한 첫 종합 리뷰로, 변종, 접촉, 파괴, 응용, 코드, 타 방법과의 비교를 한 틀에 묶었다. |
| `nairn2020_mpm_contact_logistic_regression_normal_separation_xpic` | Nairn et al. 2020 | New material point method contact algorithms for improved accuracy, large-deformation problems, and proper null-space filtering | 노드 둘레 물질점을 로지스틱 회귀로 갈라 접촉 법선과 틈을 정하면 평평한 면의 닿는 때와 큰 압축의 계면 오차가 준다. |
| `tupek2021_apic_grid_transfer_momentum_preserving_frictional_contact` | Tupek et al. 2021 | A momentum preserving frictional contact algorithm based on affine particle-in-cell grid transfers | 경계 절점 속도를 APIC로 격자에 보냈다 되받아 접촉을 걸면 보이는 틈 없이 붙고 각운동량이 지켜지며, 같은 전달을 한 번 더 걸면 떨어진다. |
| `nezamabadi2022_mpm_cd_plastic_particle_compaction` | Nezamabadi et al. 2022 | Modelling the compaction of plastic particle packings | 입자별 격자와 Contact Dynamics를 쓴 2D MPM에서 소성 원판은 탄성보다 낮은 응력으로 공극을 채우고, 재밍 뒤는 다공 연속체식이 따라간다. |
| `singer2022_partitioned_mpm_dem_coupling_kratos` | Singer et al. 2022 | A partitioned material point method and discrete element method coupling scheme | MPM과 DEM을 블랙박스로 두고 외곽에서 힘과 변위만 주고받는 약결합이 빔 충격과 블록 전도를 맞췄다. |
| `guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone` | Guilkey et al. 2023 | Cohesive zones to model bonding in granular material with the material point method | 벌칙 접촉 MPM에 끊기는 응집 영역을 얹으면 원판 묶음의 뻣뻣함과 강도가 결합 매개변수로 조절되지만, 탈압하며 끊는 계산은 없다. |
| `nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction` | Nezamabadi · Radjai 2024 | Explicit total Lagrangian material point method with implicit frictional-contact model for soft granular materials | 양해법 총 라그랑주 MPM에 겉면 물질점끼리의 접촉 동역학을 붙여 2D 탄성 원판 400개를 Φ 0.98까지 눌렀다. |
| `quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse` | Quach et al. 2025 | Exploring inertial effects in the flow of granular media: Double-scale approach MPM×DEM | 기둥과 입자의 관성을 함께 고려한 모형은 붕괴 중 기둥이 약해지는 거동을 입자 결합이 잇따라 끊어지는 과정으로 설명했다. |
| `shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial` | Shi et al. 2025 | Numerical Investigation of Mechanical Response of Sand‐Rubber Mixture by Material Point Method | 고무를 늘리면 누르는 힘은 줄고 전체 배위수는 거의 그대로이며 접촉 방향이 고르게 되지만, 섞음의 숫자는 검증되지 않았다. |
| `feng2026_deformable_particle_dem_critical_review_kinematic_classification` | Feng 2026 | Modelling deformable particles in the discrete element method: A critical review and perspectives | (카드 없음) |
| `pycompact2025_dem_mpfem_workflow` | Mohammadhosseinzadeh et al. 2026 | PyCompact: An integrated workflow for discrete element method–multi-particle finite element method for powder compaction simulation | LIGGGHTS 침강 packing의 (x, y, z, r) 표만 OpenRadioss MPFEM으로 넘겨 압축과 제하를 다시 풀었고, 상대밀도 편차는 최대 2.5 %였다. |
