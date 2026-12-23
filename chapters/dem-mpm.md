# MPM과 연속체 모형

전극 미세구조 · 공정 · 장 `dem-mpm` · 논문 23편 · 읽기 카드 23편

> 물질점법과 연속체 구성 모형.

## 장 서문 — 단일 속도장의 붙는 접촉이 MPM 압밀의 관문이다

*읽기 카드 23편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-23*

물질점법(MPM)은 물질점에 이력을 싣고 격자를 매 걸음 되돌려 큰 변형을 푼다. 그러나 격자 속도장이 하나라서 닿은 물체가 미끄럼 없이 붙는다. [근거: Sulsky · Chen · Schreyer 1994 (`sulsky1994_mpm_particle_method_history_dependent_materials`); de Vaucorbeil, Nguyen, Sinaie, Wu 2020 (`devaucorbeil2020_mpm_after_25_years_review`); Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`)]

이 붙음을 풀려고 알갱이별 속도장, 견인력 분리 판정, 손상장 분할, 입자별 격자가 차례로 나왔다. 입자별 격자 MPM은 2D 원판 300개 압밀에서 연화 없이 고밀도에 닿았다. [근거: Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`); Bardenhagen, Guilkey 외 4 인 2001 (`bardenhagen2001_mpm_improved_contact_granular_stress_waves`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`)]

기저 함수와 시간 적분의 선택이 오차와 안정을 좌우한다는 점은 1D와 2D 시험으로 정리됐다. 3D 준정적 압밀과 탈압을 정량 검증한 MPM 계산은 아직 없다. [근거: Bardenhagen, Kober 2004 (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing`); Steffen · Wallstedt · Guilkey · Kirby · Berzins 2008 (`steffen2008_mpm_implementation_choices_gimp_bspline_boundary`); Steffen et al. 2010 (`steffen2010_mpm_space_time_error_balance_moving_mesh`); Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`)]

### 붙는 접촉을 푸는 법

격자 속도장이 하나인 MPM에서 접촉은 따로 알고리즘이 필요 없지만, 붙음으로만 나온다. Sulsky 1994는 이 성질 덕분에 접촉 알고리즘 없이 탄소성 원판 충돌을 풀었다. Bardenhagen et al. 2000은 같은 성질을 한계로 보았다. 그래서 알갱이마다 격자 속도장을 두고 질량중심 속도장과 노드마다 비교해 분리와 Coulomb 마찰을 걸었다. 원판 369개 전단에서 no slip은 큰 소성 변형과 공극을 냈고, μ = 0.3 마찰 미끄럼은 구름과 미끄럼으로 전단을 받아 소성 변형이 적었다. [근거: Sulsky · Chen · Schreyer 1994 (`sulsky1994_mpm_particle_method_history_dependent_materials`); Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`); de Vaucorbeil, Nguyen, Sinaie, Wu 2020 (`devaucorbeil2020_mpm_after_25_years_review`)]

뒤의 연구들은 다중 속도장 접촉의 판정, 저장, 결합 방식을 바꿨다. Bardenhagen et al. 2001은 수직 견인력이 압축인 동안 접촉을 유지하도록 분리 판정을 고치고 안정화 스케일 γ를 더했다. Homel · Herbold 2017은 손상장 기울기로 노드마다 두 속도장만 나눠 알갱이 수와 무관하게 접촉을 다뤘고, 덧비용은 한 속도장 대비 +30–50 %였다. Hu et al. 2018의 CPIC는 강체 표면 양쪽에서만 불연속을 세우고, Singer et al. 2022는 MPM과 DEM을 외곽에서만 잇는다. Nezamabadi et al. 2022는 입자마다 배경격자를 두고 Contact Dynamics로 접촉을 풀었다. [근거: Bardenhagen, Guilkey 외 4 인 2001 (`bardenhagen2001_mpm_improved_contact_granular_stress_waves`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`); Hu et al. 2018 (`hu2018_mls_mpm_cpic_two_way_rigid_coupling`); Singer et al. 2022 (`singer2022_partitioned_mpm_dem_coupling_kratos`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`)]

### 기저 함수와 수렴 차수

점 질량 MPM의 셀 넘김 잡음은 기저를 매끈하게 하거나 입자 영역을 추적하면 준다. Bardenhagen · Kober 2004는 물질점에 영역을 준 GIMP로 1D 초탄성 막대의 응력 흔들림을 크게 줄였고, 셀당 물질점을 늘려도 MPM 잡음은 줄지 않았다. Steffen et al. 2008은 매끈한 기저가 적분 오차를 O(Δx²)로 낮추지만, 매끈함 길이가 입자 폭보다 짧거나 경계 밖 노드에 Dirichlet을 걸면 1차로 떨어진다고 보였다. Sadeghirad et al. 2011의 CPDI는 입자 영역을 전체 F로 실어 나르며, 2D 자중 막대에서 1000 m/s²에 다른 세 변종이 끊길 때 이어졌다. [근거: Bardenhagen, Kober 2004 (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing`); Steffen · Wallstedt · Guilkey · Kirby · Berzins 2008 (`steffen2008_mpm_implementation_choices_gimp_bspline_boundary`); Sadeghirad et al. 2011 (`sadeghirad2011_mpm_cpdi_convected_particle_domain_extension_instability`)]

이 개선의 근거는 대부분 1D와 2D 탄성 시험이어서 적용 범위가 좁다. 검토 측은 GIMP 시험의 평균 변형률이 2 % 수준이라 큰 압축으로 옮기려면 외삽이 필요하다고 본다. CPDI도 축 정렬 계단 배치에서는 끊기거나 부정확했다. Steffen et al. 2010은 고정 PPC의 노드 적분 오차가 Δt와 무관한 바닥으로 남아, 선형 기저에서는 격자를 조여도 전역 변위 오차가 줄지 않는다고 적었다. de Vaucorbeil et al. 2020은 MPM의 수렴이 비최적이고 매우 고운 격자에서 수렴하지 않는다고 정리했다. [근거: Bardenhagen, Kober 2004 (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing`); Sadeghirad et al. 2011 (`sadeghirad2011_mpm_cpdi_convected_particle_domain_extension_instability`); Steffen et al. 2010 (`steffen2010_mpm_space_time_error_balance_moving_mesh`); de Vaucorbeil, Nguyen, Sinaie, Wu 2020 (`devaucorbeil2020_mpm_after_25_years_review`)]

### 명시냐 암시냐

암시 적분은 정확도와 에너지 거동을 개선하지만, 비용 이득은 이 장의 자료로 서지 않는다. Cummins · Brackbill 2002의 θ 암시 판은 걸음 크기와 무관하게 L2 안정했다. HMX 370 알갱이 전단에서 평균 주응력차는 암시 25.55 MPa, 명시 46.02 MPa였다. Guilkey · Weiss 2003의 암시 MPM은 빌릿 압축에서 FE와 가로 변위 2.1 % 차로 맞았으나 걸음당 계산 시간은 309배였다. 검토 측은 원문 값으로 계산해 이 예에서는 명시 MPM이 끝까지 약 4.3배 빨랐다고 본다. [근거: Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`); Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`)]

명시 쪽에서는 안정 한계 근처의 시간 간격이면 충분하다는 결과가 있다. Steffen et al. 2010은 공간 오차와 시간 오차가 같아지는 균형 시간 간격이 안정 한계보다 훨씬 커서, 안정한 걸음에서는 늘 공간 오차가 지배한다고 보였다. 이 결론은 1D 탄성 막대와 매끈한 제조해에서 나왔다. 암시 쪽도 걸음을 마음대로 키울 수는 없었다. Cummins · Brackbill 2002는 명시 걸음 Δt_exp의 10배를 넘으면 선형 연립식의 조건수가 나빠졌다고 적었다. [근거: Steffen et al. 2010 (`steffen2010_mpm_space_time_error_balance_moving_mesh`); Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`)]

### 탄소성 구성식의 골격

그래픽스 계열 MPM은 변형구배의 곱분해와 return mapping을 공통 골격으로 쓰고 항복면만 바꾼다. Stomakhin et al. 2013은 F = F_E·F_P와 특이값 클램프로 눈의 흐름, 뭉침, 파쇄를 한 구성식으로 그렸다. Klár et al. 2016은 같은 골격에 점착 없는 Drucker-Prager 원뿔을 얹고, Hencky 변형률 공간에서 부피를 보존하며 사영했다. 두 논문 모두 결과가 렌더 프레임이고, 검토 측은 정량 검증이 없다고 본다. Gritton et al. 2017은 CPDI 변종 MPM에 확산을 얹어 규소 나노기둥의 리튬화 한 바퀴를 3D로 풀었지만, 정량 검증은 1D 확산 하나뿐이다. [근거: Stomakhin et al. 2013 (`stomakhin2013_mpm_snow_elastoplastic`); Klár et al. 2016 (`klar2016_dp_sand_animation`); Gritton et al. 2017 (`gritton2017_mpm_chemomechanical_coupling_silicon_anode`)]

우리 코드의 이산화와 구성식은 이 계보에 직접 놓인다. Hu et al. 2018의 MLS-MPM은 형상함수 기울기 없이 노드 힘과 변형구배를 구하고, 우리 Taichi MPM의 한 걸음은 그 여섯 단계를 따른다. 우리는 특이값 클램프 자리에 von Mises J2 항복면 사영을 넣었다. 우리 DPC 실험에서 cap을 더하자 300 MPa 압밀이 11 %에서 0.8 %로 나빠졌다. 검토 측은 그 원인을 거의 비압축인 LPSCl 입자에 부피 수축을 허용한 데서 찾는다. [근거: Hu et al. 2018 (`hu2018_mls_mpm_cpic_two_way_rigid_coupling`); Stomakhin et al. 2013 (`stomakhin2013_mpm_snow_elastoplastic`); Klár et al. 2016 (`klar2016_dp_sand_animation`)]

### 변형 입자 압밀과 기공

변형 입자를 연속체로 풀면 재밍 뒤의 치밀화를 입자 형상 변화가 지배한다는 점에서 2D 계산들이 일치한다. Nguyen et al. 2017과 Nezamabadi et al. 2022는 2D 원판 300개를 일축 압축했다. 두 연구 모두 재밍 상태 Φ0 ≃ 0.8 뒤 배위수 증가가 같은 √ 법칙을 따른다고 적었다. Nezamabadi et al. 2022에서 소성 입자는 탄성 입자보다 낮은 응력으로 공극을 채웠다. 검토 측은 Nguyen et al. 2017의 그림 범례가 서로 반대이고 MPM은 탄성, BPM은 소성이라서, 두 방법의 차이를 표현 방식 탓으로 돌릴 수 없다고 본다. [근거: Nguyen et al. 2017 (`nguyen2017_mpm_bpm_deformable_particle_compaction`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`)]

압밀 끝에 남는 기공 가운데 얼마가 접촉 틈의 산물인지는 정리되지 않았다. Bardenhagen et al. 2005는 탄성 발포체 단위 셀을 공칭 변형률 90 %까지 눌렀고, 완전 치밀화 지점에서도 기공 약 35 %가 남는다고 적었다. 검토 측은 붙는 접촉이 격자 크기의 틈을 가둘 수 있으므로 남은 기공 일부가 해상도 탓일 수 있다고 본다. Guilkey · Weiss 2003은 물질점이 격자 두 칸 떨어져 있어도 접촉이 시작될 수 있다고 적었다. Homel · Herbold 2017은 접촉면이 셀 한 칸까지만 해상되어 알갱이 압밀에서 밀도가 어긋날 수 있다고 경고했다. [근거: Bardenhagen et al. 2005 (`bardenhagen2005_mpm_foam_densification_simulation`); Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 걸음당 CPU 시간 비, 암시 대 명시 빌릿 | 309 | Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`) |
| HMX 370 알갱이 전단 평균 주응력차, 암시 | 25.55 MPa | Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`) |
| 접촉 스케일 γ, 모든 사례 | 0.5 | Bardenhagen, Guilkey 외 4 인 2001 (`bardenhagen2001_mpm_improved_contact_granular_stress_waves`) |
| 손상장 분할 덧비용, 2D 16 스레드 | +30–50 % | Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`) |
| CPDI만 이어진 자중 막대 계단 중력 | 3500 m/s² | Sadeghirad et al. 2011 (`sadeghirad2011_mpm_cpdi_convected_particle_domain_extension_instability`) |
| 2D 소성 원판 압밀의 재밍 충전율 | Φc ≃ 0.8 | Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`) |
| 발포체 완전 치밀화 근처 남는 기공 | 35% | Bardenhagen et al. 2005 (`bardenhagen2005_mpm_foam_densification_simulation`) |
| Fe–Si–Al–P 2000 MPa 상대밀도 편차 | 2.5 % | Mohammadhosseinzadeh et al. 2026 (`pycompact2025_dem_mpfem_workflow`) |

### 아직 열린 문제

- 3D 준정적 고압 압밀과 탈압을 다중 속도장 MPM으로 풀어 정량 검증한 결과는 없다. 알갱이별 접촉 논문들에는 압밀 계산이 없고, 입자별 격자 MPM은 2D 원판에 머물며 비용과 확장성 정보가 없다. 검토 측은 Singer et al. 2022의 결합도 고압 준정적 압축의 선례가 아니라고 본다. [근거: Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`); Bardenhagen, Guilkey 외 4 인 2001 (`bardenhagen2001_mpm_improved_contact_granular_stress_waves`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`); Singer et al. 2022 (`singer2022_partitioned_mpm_dem_coupling_kratos`)]
- 한 접촉 노드에 물체가 셋 이상 모일 때의 정확도는 시험되지 않았다. Bardenhagen et al. 2001과 Cummins · Brackbill 2002는 노드당 물체 둘 이하를 가정했다. Homel · Herbold 2017은 장이 셋 이상이면 쌍별 힘이 침투를 엄밀히 막지 못한다고 적었다. [근거: Bardenhagen, Guilkey 외 4 인 2001 (`bardenhagen2001_mpm_improved_contact_granular_stress_waves`); Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`)]
- 준정적 문제에서 암시 적분이 더 싸다는 주장은 엇갈린다. Guilkey · Weiss 2003은 더 단단한 재료나 느린 판 속도라면 암시가 효율과 정확도를 함께 준다고 적었다. 검토 측은 그 예에서 명시가 더 빨랐다고 계산했고, Cummins · Brackbill 2002에는 CPU 시간이 적혀 있지 않다. [근거: Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`); Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`)]
- 압밀 뒤 남는 기공과 셀 크기 접촉 틈의 몫을 가르는 해상도 수렴 시험이 없다. Bardenhagen et al. 2005에는 격자 수렴 시험이 인쇄돼 있지 않고, Nezamabadi et al. 2022의 높은 Φ 불일치도 검토 측은 해상도 탓으로 의심만 한다. [근거: Bardenhagen et al. 2005 (`bardenhagen2005_mpm_foam_densification_simulation`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`)]

### 먼저 읽을 논문

1. de Vaucorbeil, Nguyen, Sinaie, Wu 2020 (`devaucorbeil2020_mpm_after_25_years_review`) — MPM의 변종, 접촉, 파괴, 한계를 한 틀에 묶은 리뷰여서 나머지 논문의 자리를 먼저 잡아 준다.
2. Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`) — 단일 속도장의 붙음을 다중 속도장으로 푸는 접촉 알고리즘의 출발점이고, 뒤의 접촉 논문들이 모두 이것을 고친다.
3. Bardenhagen, Kober 2004 (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing`) — 셀 넘김 잡음의 기전과 GIMP 보간을 세운 논문이라 기저와 수렴 갈래를 읽는 기준이 된다.
4. Hu et al. 2018 (`hu2018_mls_mpm_cpic_two_way_rigid_coupling`) — 우리 Taichi MPM의 한 걸음이 따르는 MLS-MPM 이산화의 원전이다.
5. Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`) — 접촉 표현을 바꾼 MPM이 연화 없이 소성 원판을 고밀도로 압밀한 선례여서 압밀 갈래의 기준점이다.

## 이 장의 논문 (23편)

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
| `steffen2010_mpm_space_time_error_balance_moving_mesh` | Steffen et al. 2010 | Decoupling and balancing of space and time errors in the material point method (MPM) | 명시 물질점법(MPM)에서 공간과 시간 오차가 같아지는 시간 간격은 안정 한계보다 훨씬 커서, 안정 한계 근처 시간 간격이면 충분하다. |
| `sadeghirad2011_mpm_cpdi_convected_particle_domain_extension_instability` | Sadeghirad et al. 2011 | A convected particle domain interpolation technique to extend applicability of the material point method for problems involving massive deformations | 입자 영역을 전체 F로 평행사변형으로 실어 나르는 CPDI는 2D 자중 막대에서 다른 세 MPM 변종이 끊긴 하중에도 이어졌다. |
| `stomakhin2013_mpm_snow_elastoplastic` | Stomakhin et al. 2013 | A material point method for snow simulation | F = F_E·F_P 곱분해와 특이값 클램프 return mapping을 쓴 MPM이 하나의 구성식으로 눈의 흐름, 뭉침, 파쇄를 재현한다. |
| `nairn2015_mpm_axisymmetric_gimp_cpdi_shape_functions` | Nairn · Guilkey 2015 | Axisymmetric form of the generalized interpolation material point method | GIMP를 원통 좌표로 다시 유도하면 r 가중 형상 함수와 후프 항이 생기고, 축에서 영역을 잘라야 축 근처 입자의 J가 고르게 나온다. |
| `klar2016_dp_sand_animation` | Klár et al. 2016 | Drucker-prager elastoplasticity for sand animation | 점착 없는 Drucker-Prager 원뿔을 Hencky 변형률 공간에서 부피를 보존하며 사영하면 MPM으로 모래의 흐름과 붕괴를 재현할 수 있다. |
| `gritton2017_mpm_chemomechanical_coupling_silicon_anode` | Gritton et al. 2017 | Using the material point method to model chemical/mechanical coupling in the deformation of a silicon anode | MPM 입자에 리튬 농도를 싣고 밀도를 인위로 올려 규소 나노기둥의 리튬화와 탈리튬화를 3D로 풀었다. |
| `homel2017_mpm_field_gradient_partitioning_fracture_self_contact` | Homel · Herbold 2017 | Field‐gradient partitioning for fracture and frictional contact in the material point method | 손상장 기울기로 노드마다 물질을 두 속도장에 나누면 알갱이 수와 무관하게 파괴 뒤 마찰 접촉과 자기 접촉을 다룰 수 있다. |
| `nguyen2017_mpm_bpm_deformable_particle_compaction` | Nguyen et al. 2017 | Compaction of granular materials composed of deformable particles | 2D 무른 입자 압밀에서 형상 변화가 치밀화를 지배하고, 마찰 영향은 작으며, 배위수는 두 방법 모두 (Φ−Φ0)^0.5를 따른다. |
| `hu2018_mls_mpm_cpic_two_way_rigid_coupling` | Hu et al. 2018 | A moving least squares material point method with displacement discontinuity and two-way rigid body coupling | MLS-MPM은 APIC의 C_p로 힘과 변형구배를 구해 전달을 약 두 배 빠르게 하고, CPIC는 격자 한 장에서 강체 표면 양쪽 재료를 따로 움직이게 한다. |
| `devaucorbeil2020_mpm_after_25_years_review` | de Vaucorbeil, Nguyen, Sinaie, Wu 2020 | Material point method after 25 years: Theory, implementation, and applications | MPM 25년을 정리한 첫 종합 리뷰로, 변종, 접촉, 파괴, 응용, 코드, 타 방법과의 비교를 한 틀에 묶었다. |
| `nezamabadi2022_mpm_cd_plastic_particle_compaction` | Nezamabadi et al. 2022 | Modelling the compaction of plastic particle packings | 입자별 격자와 Contact Dynamics를 쓴 2D MPM에서 소성 원판은 탄성보다 낮은 응력으로 공극을 채우고, 재밍 뒤는 다공 연속체식이 따라간다. |
| `singer2022_partitioned_mpm_dem_coupling_kratos` | Singer et al. 2022 | A partitioned material point method and discrete element method coupling scheme | MPM과 DEM을 블랙박스로 두고 외곽에서 힘과 변위만 주고받는 약결합이 빔 충격과 블록 전도를 맞췄다. |
| `quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse` | Quach et al. 2025 | Exploring inertial effects in the flow of granular media: Double-scale approach MPM×DEM | 기둥과 입자의 관성을 함께 고려한 모형은 붕괴 중 기둥이 약해지는 거동을 입자 결합이 잇따라 끊어지는 과정으로 설명했다. |
| `pycompact2025_dem_mpfem_workflow` | Mohammadhosseinzadeh et al. 2026 | PyCompact: An integrated workflow for discrete element method–multi-particle finite element method for powder compaction simulation | LIGGGHTS 침강 packing의 (x, y, z, r) 표만 OpenRadioss MPFEM으로 넘겨 압축과 제하를 다시 풀었고, 상대밀도 편차는 최대 2.5 %였다. |
