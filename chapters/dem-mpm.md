# MPM과 연속체 모형

전극 미세구조 · 공정 · 장 `dem-mpm` · 논문 30편 · 읽기 카드 30편

> 물질점법과 연속체 구성 모형.

## 장 서문 — MPM 접촉은 단일 속도장의 붙음에서 출발한다

*읽기 카드 25편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-24 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

격자 속도장이 하나인 물질점법(MPM)은 따로 접촉 알고리즘을 두지 않고도 충돌을 푼다. 대신 닿은 물체를 미끄럼 없이 붙인다. [근거: Sulsky · Chen · Schreyer 1994 (`sulsky1994_mpm_particle_method_history_dependent_materials`); Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`); de Vaucorbeil, Nguyen, Sinaie, Wu 2020 (`devaucorbeil2020_mpm_after_25_years_review`)]

이 붙음을 푸는 방법은 여러 갈래로 나왔다. 알갱이별 속도장, 견인력 분리 판정, 손상장 기울기 분할, 입자별 격자가 그것이고, 2D 동역학 시험과 2D 원판 압밀까지 시연됐다. [근거: Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`); Bardenhagen, Guilkey 외 4 인 2001 (`bardenhagen2001_mpm_improved_contact_granular_stress_waves`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`)]

보간과 시간 적분의 오차는 기저 함수, 경계 처리, 시간 간격 선택으로 상당 부분 설명된다. 그러나 3D, 소성, 준정적 압밀, 제하에서의 정량 검증은 아직 비어 있다. [근거: Bardenhagen, Kober 2004 (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing`); Steffen · Wallstedt · Guilkey · Kirby · Berzins 2008 (`steffen2008_mpm_implementation_choices_gimp_bspline_boundary`); Steffen et al. 2010 (`steffen2010_mpm_space_time_error_balance_moving_mesh`); Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`); Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`)]

### 붙음과 분리 판정

격자 속도장이 하나인 MPM에서 닿은 물체는 미끄럼 없이 붙는다. Sulsky et al. 1994는 이 성질 덕분에 slideline 알고리즘 없이 탄성 원판과 탄소성 원판의 충돌을 풀었다. Bardenhagen et al. 2000은 같은 성질을 한계로 보았다. 그래서 알갱이마다 격자 속도장을 따로 풀고, 이를 질량중심 속도장과 노드마다 견주어 분리와 Coulomb 미끄럼을 넣었다. 원판 369개 전단에서 no slip과 μ = 0.3 마찰 미끄럼은 전혀 다른 변형을 냈다. [근거: Sulsky · Chen · Schreyer 1994 (`sulsky1994_mpm_particle_method_history_dependent_materials`); Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`)]

후속 연구는 분리 판정과 속도장 개수를 서로 다르게 다뤘다. Bardenhagen et al. 2001은 수직 견인력이 압축인 동안 접촉을 유지하도록 고쳤다. 또 작은 격자 질량에서 보정을 줄이는 γ = 0.5를 모든 사례에 썼다. Homel·Herbold 2017은 손상장 기울기로 노드마다 물질을 두 속도장에 나눠, 알갱이 수와 상관없이 접촉을 걸었다. Nairn et al. 2018은 붙이는 운동량의 접선 성분을 마찰 법칙대로 잘라 어떤 법칙이든 넣을 수 있게 했지만, 부착을 넣으려면 노드마다 접촉 넓이가 필요했다. Hu et al. 2018의 CPIC는 강체 표면 양쪽에서만 재료를 가르며, 변형체끼리는 여전히 단일 속도장으로 남는다. [근거: Bardenhagen, Guilkey 외 4 인 2001 (`bardenhagen2001_mpm_improved_contact_granular_stress_waves`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`); Nairn et al. 2018 (`nairn2018_mpm_generalized_contact_adhesion_frictional_heating`); Hu et al. 2018 (`hu2018_mls_mpm_cpic_two_way_rigid_coupling`)]

### 접촉 틈과 기공

재료가 실제로 닿기 전에 접촉이 시작되면서 틈이 남는다는 점은 여러 논문이 짚었다. 다만 그 틈의 크기는 논문마다 다르게 적혔다. Guilkey·Weiss 2003은 두 물체의 정보가 공통 노드로 보간되면 접촉이 일어나므로, 물질점이 격자 두 칸 떨어져 있어도 접촉이 시작될 수 있다고 적었다. Homel·Herbold 2017은 접촉면이 셀 한 칸까지만 해상되어 틈이 남는다고 적었다. 그 결과 알갱이 압밀에서 연속체 밀도가 입자 밀도와 어긋날 수 있다고 덧붙였다. Sulsky et al. 1994에서 상호작용이 약 한 셀 앞에서 시작된다는 판단은 원문의 주장이 아니라 검토 측이 그림을 읽은 해석이다. [근거: Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`); Sulsky · Chen · Schreyer 1994 (`sulsky1994_mpm_particle_method_history_dependent_materials`)]

틈을 줄이는 단서는 전달 방식에서 나왔지만, 그 근거는 그림 판정에 그친다. Tupek et al. 2021은 PIC 대신 APIC로 전달하자 두 블록이 눈에 보이는 틈 없이 붙었다고 적었다. 그 까닭은 아직 분명하지 않다고 원문은 덧붙였다. 검토 측은 우리 MPM처럼 변형까지 격자에서 얻는 경우에는 이 틈 0을 그대로 옮길 수 없다고 본다. 검토 측은 Bardenhagen et al. 2005에서 남은 기공 약 35 % 가운데 일부도 붙는 접촉이 가둔 격자 크기 틈 탓일 수 있다고 본다. [근거: Tupek et al. 2021 (`tupek2021_apic_grid_transfer_momentum_preserving_frictional_contact`); Bardenhagen et al. 2005 (`bardenhagen2005_mpm_foam_densification_simulation`)]

### 셀 넘김과 수렴

물질점이 셀 경계를 넘을 때 생기는 응력 잡음은 두 방향의 처방으로 줄었다. 하나는 보간을 매끈하게 하는 것이고, 다른 하나는 입자 영역을 변형에 맞춰 실어 나르는 것이다. Bardenhagen·Kober 2004는 입자 특성 함수 χ_p를 둔 GIMP로 1D 초탄성 막대의 잡음을 크게 줄였다. 같은 시험에서 MPM은 셀당 물질점을 늘려도 잡음이 줄지 않았다. Sadeghirad et al. 2011의 CPDI는 입자 영역을 전체 F로 실어 날라, 1000 m/s²의 자중 막대에서 다른 세 변종이 끊길 때도 계산이 이어졌다. 그러나 45° 돌린 막대를 계단 배치로 나눈 경우에는 CPDI도 계산을 끝내지 못했다. [근거: Bardenhagen, Kober 2004 (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing`); Sadeghirad et al. 2011 (`sadeghirad2011_mpm_cpdi_convected_particle_domain_extension_instability`)]

수렴 차수는 기저와 경계 처리가 정한다. 이 대목에서 원문과 검토 측의 판독이 갈리는 곳이 있다. Steffen et al. 2008은 매끈한 기저가 적분 오차를 O(Δx²)로 낮춘다고 적었다. 다만 경계 밖 extra node에 Dirichlet 조건을 걸면 2차 B-spline도 O(h)로 떨어진다고 했다. Steffen et al. 2010은 2차 B-spline을 2차 수렴으로 적었지만, 검토 측은 standard MPM의 공간 수렴 기울기를 고운 끝에서 1.6–1.7로 읽는다. 검토 측은 Sadeghirad et al. 2011의 수렴 그림도 오차 노름 정의 때문에 RMS 차수보다 기울기가 약 1.5 커 보인다고 본다. de Vaucorbeil et al. 2020은 MPM의 수렴이 비최적이며 매우 고운 격자에서는 수렴하지 않는다는 점을 한계로 적었다. [근거: Steffen · Wallstedt · Guilkey · Kirby · Berzins 2008 (`steffen2008_mpm_implementation_choices_gimp_bspline_boundary`); Steffen et al. 2010 (`steffen2010_mpm_space_time_error_balance_moving_mesh`); Sadeghirad et al. 2011 (`sadeghirad2011_mpm_cpdi_convected_particle_domain_extension_instability`); de Vaucorbeil, Nguyen, Sinaie, Wu 2020 (`devaucorbeil2020_mpm_after_25_years_review`)]

### 시간 적분과 비용

암시 MPM이 명시보다 정확하다는 점에서는 두 논문이 일치한다. 그러나 비용은 한 논문만 쟀다. Cummins·Brackbill 2002는 θ 암시 판이 걸음 크기와 무관하게 L2 안정하다고 보였다. HMX 알갱이 370개 전단에서 평균 주응력차는 암시가 25.55 MPa, 명시가 46.02 MPa였다. 이 논문에는 CPU 시간과 걸음 수가 없어, 검토 측은 비용 손익을 셀 수 없다고 본다. Guilkey·Weiss 2003은 빌릿 압축에서 암시 MPM이 FE와 2.1 % 차로 맞았지만, 걸음당 계산 시간이 309배 든다고 적었다. [근거: Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`); Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`)]

명시 계산에서는 안정 한계 근처의 시간 간격이면 충분하다는 결론이 나왔다. 준정적 조건을 흉내 내는 장치도 함께 쓰였다. Steffen et al. 2010은 공간 오차와 시간 오차가 같아지는 균형 시간 간격이 안정 한계보다 훨씬 크다고 적었다. 그래서 안정한 간격에서는 늘 공간 오차가 지배했다. Bardenhagen et al. 2005는 판 속도를 종파속의 3 %로 두어 준정적을 흉내 냈다. 검토 측은 절반 속도 대조에서 구조가 무너지는 구간의 평균 반력이 35 % 다르다고 본다. Gritton et al. 2017은 확산과 탄성파의 시간 척도 차를 메우려고 밀도를 인위로 올렸고, 그 영향이 정성적으로 작다고 판정했다. [근거: Steffen et al. 2010 (`steffen2010_mpm_space_time_error_balance_moving_mesh`); Bardenhagen et al. 2005 (`bardenhagen2005_mpm_foam_densification_simulation`); Gritton et al. 2017 (`gritton2017_mpm_chemomechanical_coupling_silicon_anode`)]

### 압밀 모형과 구성식

입자를 변형체로 풀면 점접촉 법칙이 깨지는 큰 변형 구간을 다룰 수 있다. Nguyen et al. 2017과 Nezamabadi et al. 2022는 2D 원판 300개를 입자별 MPM과 Contact Dynamics로 눌렀다. 두 논문 모두 재밍 뒤에는 형상 변화가 압밀을 지배하고, 배위수 증가가 제곱근 꼴을 따른다고 적었다. Nezamabadi et al. 2022에서 소성 입자는 탄성 입자보다 낮은 응력으로 공극을 채웠다. Nguyen et al. 2017에서는 MPM 입자가 탄성, BPM 입자가 소성이었다. 그래서 검토 측은 두 방법의 차이를 표현 방식 탓으로만 돌릴 수 없다고 본다. [근거: Nguyen et al. 2017 (`nguyen2017_mpm_bpm_deformable_particle_compaction`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`)]

탄소성 구성식은 변형구배 곱분해와 return mapping이라는 공통 골격을 따른다. 그러나 이 갈래의 검증은 정성적인 수준에 머문다. Stomakhin et al. 2013은 F = F_E·F_P 곱분해와 특이값 클램프로 눈의 흐름, 뭉침, 파쇄를 하나의 구성식으로 그렸다. Klár et al. 2016은 같은 골격에 점착 없는 Drucker-Prager 원뿔을 얹고, Hencky 변형률 공간에서 부피를 보존하며 사영했다. 검토 측은 두 논문 모두 정량 검증이 없다고 본다. 우리는 특이값 클램프 자리에 von Mises J2 항복면 사영을 넣었고, LPSCl 입자에서 DPC cap 시도가 실패해 등적 J2로 옮겼다. [근거: Stomakhin et al. 2013 (`stomakhin2013_mpm_snow_elastoplastic`); Klár et al. 2016 (`klar2016_dp_sand_animation`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 2D HMX 근사 원판 전단의 알갱이 수 | 369개 | Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`) |
| 개선 접촉의 안정화 스케일 | γ = 0.5 | Bardenhagen, Guilkey 외 4 인 2001 (`bardenhagen2001_mpm_improved_contact_granular_stress_waves`) |
| 걸음당 CPU 시간 비, 암시 대 명시 | 309 | Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`) |
| 발포체 완전 치밀화 근처 남는 기공 | 35% | Bardenhagen et al. 2005 (`bardenhagen2005_mpm_foam_densification_simulation`) |
| 2차 B-spline 경계 기하 오차 최대 | 3h/2 | Steffen · Wallstedt · Guilkey · Kirby · Berzins 2008 (`steffen2008_mpm_implementation_choices_gimp_bspline_boundary`) |
| 기울기 분할의 SF 대비 덧비용(2D) | +30–50 % | Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`) |
| 2D 소성 원판 압밀의 재밍 점 | Φc ≃ 0.8 | Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`) |
| Coarse 분말 계산 상대밀도(제하 후) | 85.4 % | Mohammadhosseinzadeh et al. 2026 (`pycompact2025_dem_mpfem_workflow`) |

### 아직 열린 문제

- 한 노드에 셋 이상의 물체가 만나는 조밀한 계면에서 접촉이 어떻게 동작하는지는 정량 시험이 없다. Bardenhagen et al. 2001은 분석 범위를 접촉 노드당 물체 둘 이하로 좁혔다. Cummins·Brackbill 2002도 한 노드에서 동시에 닿는 알갱이를 둘까지로 가정했다. Homel·Herbold 2017은 장이 셋 이상이면 침투를 엄밀히 막지 못한다고 적었다. [근거: Bardenhagen, Guilkey 외 4 인 2001 (`bardenhagen2001_mpm_improved_contact_granular_stress_waves`); Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`)]
- MPM 접촉의 제하와 이력은 거의 계산되지 않았다. Nairn et al. 2018의 부착에는 이력이 없어, 부착을 이겨 미끄러져도 힘이 줄면 다시 붙는다. 인장 부착 세기 N_a는 식만 제시됐고 계산은 없다. Nezamabadi et al. 2022에도 제하 계산이 없다. 제하까지 푼 Mohammadhosseinzadeh et al. 2026은 MPM이 아니라 입자별 FE를 썼다. [근거: Nairn et al. 2018 (`nairn2018_mpm_generalized_contact_adhesion_frictional_heating`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`); Mohammadhosseinzadeh et al. 2026 (`pycompact2025_dem_mpfem_workflow`)]
- 준정적 압밀에서 암시 적분이 명시보다 싼지는 정해지지 않았다. Guilkey·Weiss 2003은 더 단단한 재료나 더 느린 판 속도라면 암시가 유리하다고 보았다. 그러나 검토 측은 원문 값으로 계산하면 그 예에서는 명시가 약 4.3배 빨랐다고 본다. Cummins·Brackbill 2002는 비용 자체를 재지 않았다. [근거: Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`); Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`)]
- DEM과 연속체를 잇는 방식은 세 갈래로 나뉘며, 어느 쪽도 고압 준정적 압밀의 선례가 되지 못한다. Singer et al. 2022는 공유 경계에서만 힘과 변위를 주고받는 약결합을 썼다. 검토 측은 이 검증이 동역학과 낮은 응력에 머문다고 본다. Quach et al. 2025는 물질점마다 입자 셀을 두었다. 셀의 최소 치수가 입경에 가까워지자 기둥이 멈추기 전에 계산을 끝냈다. Mohammadhosseinzadeh et al. 2026은 가압 전 packing의 기하만 한 번 넘겼다. [근거: Singer et al. 2022 (`singer2022_partitioned_mpm_dem_coupling_kratos`); Quach et al. 2025 (`quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse`); Mohammadhosseinzadeh et al. 2026 (`pycompact2025_dem_mpfem_workflow`)]

### 먼저 읽을 논문

1. Sulsky · Chen · Schreyer 1994 (`sulsky1994_mpm_particle_method_history_dependent_materials`) — 이후 모든 논문이 기대는 물질점 이력과 단일 속도장 no-slip 접촉의 원형이 이 논문에 있다.
2. Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`) — 알갱이별 속도장과 질량중심 비교라는 접촉 알고리즘의 기준을 세워, 뒤의 접촉 논문들을 읽는 기준점이 된다.
3. Bardenhagen, Kober 2004 (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing`) — 셀 넘김 잡음의 기전과 GIMP 보간을 처음 정리해, 뒤의 기저 선택과 CPDI 논의의 출발점이 된다.
4. Steffen · Wallstedt · Guilkey · Kirby · Berzins 2008 (`steffen2008_mpm_implementation_choices_gimp_bspline_boundary`) — 기저 함수, 매끈함 길이, 경계 처리가 수렴 차수와 안정을 어떻게 바꾸는지를 한 틀로 묶어 보여 준다.
5. Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`) — 입자별 격자 MPM으로 소성 원판을 고밀도까지 압밀한 선례로, 접촉 표현과 압밀 결과를 이어 준다.

## 이 장의 논문 (30편)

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
| `nairn2013_mpm_imperfect_interfaces_multimaterial_traction_normals` | A. Nairn 2013 | Modeling Imperfect Interfaces in the Material Point Method using Multimaterial Methods | 계면 견인력을 물질점법(MPM) 노드에 내부 힘으로 더하면 탄성 계면이 정답에 가깝게 풀리지만, 법선이 틀리면 계면이 실제보다 훨씬 뻣뻣해진다. |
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
| `pycompact2025_dem_mpfem_workflow` | Mohammadhosseinzadeh et al. 2026 | PyCompact: An integrated workflow for discrete element method–multi-particle finite element method for powder compaction simulation | LIGGGHTS 침강 packing의 (x, y, z, r) 표만 OpenRadioss MPFEM으로 넘겨 압축과 제하를 다시 풀었고, 상대밀도 편차는 최대 2.5 %였다. |
