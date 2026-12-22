# MPM과 연속체 모형

전극 미세구조 · 공정 · 장 `dem-mpm` · 논문 23편 · 읽기 카드 23편

> 물질점법과 연속체 구성 모형.

## 장 서문 — MPM은 붙는 한 속도장에서 입자별 속도장으로 나아갔다

*읽기 카드 22편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

물질점법(MPM)은 이력 변수를 물질점에 싣고 운동량은 매 걸음 다시 까는 격자에서 풀어, 격자 뒤틀림 없이 변형을 따라간다. [근거: Sulsky · Chen · Schreyer 1994 (`sulsky1994_mpm_particle_method_history_dependent_materials`); de Vaucorbeil, Nguyen, Sinaie, Wu 2020 (`devaucorbeil2020_mpm_after_25_years_review`)]

격자 속도장이 하나뿐인 MPM에서는 닿은 입자가 붙으며, 알갱이별 속도장을 둔 개정은 2D 소성 원판 packing을 연화 없이 고밀도까지 눌렀다. [근거: Sulsky · Chen · Schreyer 1994 (`sulsky1994_mpm_particle_method_history_dependent_materials`); Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`)]

검증은 대부분 2D 동역학과 가상 재료에 머물러, 검토 측은 수치보다 알고리즘과 시험 형식을 가져올 수 있다고 본다. [근거: Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`); Stomakhin et al. 2013 (`stomakhin2013_mpm_snow_elastoplastic`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`); Mohammadhosseinzadeh et al. 2026 (`pycompact2025_dem_mpfem_workflow`)]

### 닿은 입자는 왜 붙나

닿은 입자가 붙는 까닭은 MPM의 격자 노드마다 속도가 하나뿐이라는 데 있다. Sulsky et al. 1994는 한 속도장 덕분에 원판 충돌을 slideline 알고리즘 없이 미끄럼 없는 접촉으로 풀었다. Homel과 Herbold 2017은 손상이나 연화가 있으면 같은 성질이 계면에 인공적인 용접을 만들 수 있다고 적었다. Bardenhagen et al. 2000은 알갱이마다 격자 속도장을 따로 풀고 질량중심 속도장과 노드마다 비교해, 짝 탐색 없이 분리와 Coulomb 미끄럼을 걸었다. Bardenhagen et al. 2001은 2000년 판의 운동학 분리 판정을 고쳐, 수직 견인력이 압축인 동안 접촉을 유지하게 했다. [근거: Sulsky · Chen · Schreyer 1994 (`sulsky1994_mpm_particle_method_history_dependent_materials`); Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`); Bardenhagen, Guilkey 외 4 인 2001 (`bardenhagen2001_mpm_improved_contact_granular_stress_waves`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`); de Vaucorbeil, Nguyen, Sinaie, Wu 2020 (`devaucorbeil2020_mpm_after_25_years_review`)]

알갱이마다 장을 두면 장의 수와 메모리가 걸림돌이 되어, 장을 줄이거나 강체 쪽을 따로 다루는 길이 나왔다. Homel과 Herbold 2017은 손상장 기울기로 노드마다 물질을 두 속도장에만 나눴고, 덧비용은 2D에서 한 속도장 대비 +30–50 %였다. 우리 SE 규모에서 알갱이마다 장을 통째로 두면 약 30 TB지만, 노드당 두 장은 우리 산술로 1.81 GB다. Hu et al. 2018의 CPIC는 강체 표면 양쪽에서만 재료를 가르고, 변형체끼리의 미끄럼과 분리는 단일 속도장으로 남긴다. Singer et al. 2022는 MPM과 DEM을 공유 경계에서만 잇는 약결합으로 우리 후보 A와 같은 물리 짝을 다뤘지만, 검토 측은 그 검증을 고압 준정적 압축의 선례로 보지 않는다. [근거: Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`); Hu et al. 2018 (`hu2018_mls_mpm_cpic_two_way_rigid_coupling`); Singer et al. 2022 (`singer2022_partitioned_mpm_dem_coupling_kratos`)]

### 셀 넘김은 어디서 오나

셀 넘김 잡음은 물질점이 셀 경계를 넘을 때 매끈하지 않은 보간 함수가 노드 내부력에 불균형을 남겨서 생긴다. Bardenhagen과 Kober 2004는 물질점에 영역을 주는 GIMP로 보간을 매끈하게 해 힘 불균형을 크게 줄였다. 검토 측이 그림에서 읽은 1D 기둥의 첫 셀 넘김 최대 편차는 MPM이 W의 14 %, GIMP가 1.7 %였다. Steffen et al. 2008은 매끈한 기저라도 매끈함 길이가 입자 폭보다 짧으면 적분 오차가 O(Δx)로 돌아가고 계산이 불안정해진다고 보였다. Sadeghirad et al. 2011의 CPDI는 입자 영역을 전체 변형 경사로 실어 날라, 표준 MPM, uGIMP, cpGIMP가 끊긴 자중 막대의 1000 m/s² 계단 중력에도 이어졌다. [근거: Bardenhagen, Kober 2004 (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing`); Steffen · Wallstedt · Guilkey · Kirby · Berzins 2008 (`steffen2008_mpm_implementation_choices_gimp_bspline_boundary`); Sadeghirad et al. 2011 (`sadeghirad2011_mpm_cpdi_convected_particle_domain_extension_instability`)]

같은 기저 함수라도 경계 처리와 좌표계가 수렴과 정확도를 바꾼다. Steffen et al. 2008에서 2차 B-spline은 주기 경계와 경계 수정 Dirichlet에서 O(h²)로 수렴했지만, 경계 밖 ghost node에 Dirichlet을 걸면 O(h)로 떨어졌다. Nairn과 Guilkey 2015는 축대칭 GIMP의 형상 함수를 r로 가중해 다시 유도했고, 축에서 영역을 자른 판만 축 근처 입자의 J를 고르게 냈다. 검토 측은 우리 판과 AM 마스크가 extra node까지 처방 속도를 거는 Dirichlet 부류라, 경계 근처 수렴이 1차로 떨어지고 경계가 최대 3h/2만큼 번질 수 있다고 본다. 우리 MLS-MPM은 Hu et al. 2018의 단계를 따르고, 2차 B-spline은 같아도 힘 식과 입자 속도 전달이 달라 Steffen et al. 2008의 오차 값과 안정 CFL을 다시 잰다. [근거: Steffen · Wallstedt · Guilkey · Kirby · Berzins 2008 (`steffen2008_mpm_implementation_choices_gimp_bspline_boundary`); Nairn · Guilkey 2015 (`nairn2015_mpm_axisymmetric_gimp_cpdi_shape_functions`); Hu et al. 2018 (`hu2018_mls_mpm_cpic_two_way_rigid_coupling`)]

### 암시는 언제 이득인가

암시 적분은 명시 적분보다 안정하고 정확했지만, 걸음당 비용이 커서 이득은 문제에 달려 있다. Cummins와 Brackbill 2002의 θ 암시 판은 걸음 크기와 무관하게 L2 안정했고, 명시 도약의 에너지 증가를 없앴다. Guilkey와 Weiss 2003의 암시 MPM은 동적 빌릿에서 명시보다 70배 넘게 큰 걸음을 썼지만, 걸음당 계산 시간은 309배였다. 검토 측은 Cummins와 Brackbill 2002의 예가 모두 동역학이라, 암시가 준정적에 더 효율적이라는 말을 재지 않은 주장으로 본다. 우리 판 Mach 0.01–0.03에서 암시로 얻는 걸음 수 이득은 42–125배라 걸음당 비용 비에 못 미친다. [근거: Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`); Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`)]

명시 계산에서는 시간 간격을 얼마로 둘지와 준정적 상태를 어떻게 흉내 낼지가 따로 다뤄졌다. Steffen et al. 2010은 공간과 시간 오차가 같아지는 균형 시간 간격이 안정 한계보다 커서, 안정 한계 근처 시간 간격이면 대부분 충분하다고 적었다. Bardenhagen et al. 2005는 판 속도를 종파속의 3 %로 두고 절반 속도 런과 응답이 비슷하다고 판정했지만, 검토 측은 구조가 무너지는 구간의 평균 반력이 두 속도에서 35 % 다르다고 본다. Gritton et al. 2017은 탄성파 시간 간격으로는 10¹¹ 걸음이 필요해 밀도를 인위로 올렸고, 검토 측은 밀도 스케일링 판정을 응력 비교 없는 그림의 눈 대조로 본다. 우리 실측에서는 판 Mach를 바꿔도 기하는 같고 정착 응력만 움직여, 형상만 본 시험은 우리 판 반력 판독의 근거가 되지 못한다. [근거: Bardenhagen et al. 2005 (`bardenhagen2005_mpm_foam_densification_simulation`); Steffen et al. 2010 (`steffen2010_mpm_space_time_error_balance_moving_mesh`); Gritton et al. 2017 (`gritton2017_mpm_chemomechanical_coupling_silicon_anode`)]

### 어떤 구성식과 값을 쓰나

탄소성 MPM 논문들은 F = F_E·F_P 곱분해와 return mapping이라는 골격을 같이 쓰고, 항복면 모양에서 갈린다. Stomakhin et al. 2013은 탄성부 특이값을 임계 구간으로 클램프해 눈을 그렸고, Klár et al. 2016은 점착 없는 Drucker-Prager 원뿔로 사영해 모래 흐름을 재현했다. 우리 MPM은 같은 골격에 von Mises J2 항복면 사영을 넣었다. 우리 DPC 실험에서 cap을 더하면 300 MPa 압밀이 11 %에서 0.8 %로 나빠졌고, 검토 측은 거의 비압축인 LPSCl 입자에 입자 부피 수축을 허용한 탓으로 본다. Klár et al. 2016의 연속체 추상화는 우리 homogenized REV 쪽에 대응해, resolved-grain에는 J2, REV에는 DP와 cap을 쓰는 분업의 근거가 된다. [근거: Stomakhin et al. 2013 (`stomakhin2013_mpm_snow_elastoplastic`); Klár et al. 2016 (`klar2016_dp_sand_animation`)]

재료값은 측정에서 온 것이 드물고, 잰 값도 측정 가정에 묶여 있다. Klár et al. 2016의 씬 영률은 풀이 효율과 암시 안정을 위해 실제 모래값에서 100× 연화한 값이다. Lawrence et al. 2008은 같은 섬유의 굽힘 탄성률과 벽 형태를 짝지어 재어, 탄성률이 6에서 207 GPa까지 퍼진다고 보였다. 검토 측은 그 값이 양단고정과 중공 단면을 가정한 굽힘 겉보기 탄성률이고, 낮은 값은 실제보다 낮게 나왔을 수 있다고 본다. 우리 MPM 압밀 모델이 가정한 VGCF 탄성률 10 GPa는 잰 가닥 거의 모두보다 낮아, Lawrence et al. 2008은 그 값의 출처가 아니라 민감도 창의 근거로만 쓴다. [근거: Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`); Lawrence et al. 2008 (`lawrence2008_single_vgcnf_elastic_modulus_morphology`); Klár et al. 2016 (`klar2016_dp_sand_animation`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`)]

### 압밀 뒤에 남는 기공

변형 입자 packing을 누른 계산에서 재배열 뒤의 치밀화는 입자 형상 변화가 지배했다. Nguyen et al. 2017과 Nezamabadi et al. 2022는 2D 원판에서 충전율 0.8 근처의 재밍 뒤 배위수가 같은 √ 법칙을 따른다고 보였다. Nguyen et al. 2017의 MPM 입자는 탄성뿐이었고, Nezamabadi et al. 2022는 이선형 경화 소성을 넣어 소성 입자가 탄성 입자보다 낮은 응력으로 공극을 채운다고 보였다. Mohammadhosseinzadeh et al. 2026은 DEM 침강 packing의 (x, y, z, r) 표만 입자별 FE로 넘겨 눌렀고, Coarse 분말 상대밀도는 실험 83.3 %, 계산 85.4 %였다. 우리도 DEM에서 같은 (x, y, z, r) 표를 넘기지만, 우리는 300 MPa 압밀이 끝난 뒤에 넘기고 Mohammadhosseinzadeh et al. 2026은 가압 전에 넘긴다. [근거: Nguyen et al. 2017 (`nguyen2017_mpm_bpm_deformable_particle_compaction`); Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`); Mohammadhosseinzadeh et al. 2026 (`pycompact2025_dem_mpfem_workflow`)]

완전 치밀화 근처에서 남는 기공의 일부는 MPM 접촉이 셀 크기로만 해상되는 데서 올 수 있다. Bardenhagen et al. 2005에서 탄성 발포체는 비압축 기준의 완전 치밀화 지점에서도 기공 약 35 %가 남았고, 원문은 뼈대가 서로 걸려 기공이 갇힌다고 적었다. 검토 측은 붙는 접촉이 격자 크기의 틈을 가둘 수 있어 남은 기공 일부가 해상도 탓일 수 있다고 본다. 틈의 크기는 Homel과 Herbold 2017에서 셀 한 칸, Guilkey와 Weiss 2003에서 격자 두 칸으로 적혀 있다. 검토 측은 Sulsky et al. 1994의 그림에서도 상호작용이 재료가 닿기 약 한 셀 앞에서 시작된다고 읽고, 우리 기공과 피복 판정에서 셀보다 작은 틈을 열림으로 세지 않아야 한다고 본다. [근거: Sulsky · Chen · Schreyer 1994 (`sulsky1994_mpm_particle_method_history_dependent_materials`); Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`); Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`); Bardenhagen et al. 2005 (`bardenhagen2005_mpm_foam_densification_simulation`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 탄성 발포체 완전 치밀화 근처 남는 기공 | 35 % | Bardenhagen et al. 2005 (`bardenhagen2005_mpm_foam_densification_simulation`) |
| 2D 소성 원판 packing 재밍 충전율 | Φc ≃ 0.8 | Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`) |
| 동적 빌릿 암시 대 명시 걸음당 시간 비 | 309배 | Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`) |
| 손상장 분할 덧비용(2D, 16 스레드) | +30–50 % | Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`) |
| CPDI만 이어진 자중 막대 계단 중력 | 3500 m/s² | Sadeghirad et al. 2011 (`sadeghirad2011_mpm_cpdi_convected_particle_domain_extension_instability`) |
| 2차 B-spline 경계 기하 오차 최대 | 3h/2 | Steffen · Wallstedt · Guilkey · Kirby · Berzins 2008 (`steffen2008_mpm_implementation_choices_gimp_bspline_boundary`) |
| Pyrograf III 단섬유 굽힘 탄성률 범위 | 6 to 207 GPa | Lawrence et al. 2008 (`lawrence2008_single_vgcnf_elastic_modulus_morphology`) |
| Coarse 분말 계산 상대밀도(2000 MPa) | 85.4 % | Mohammadhosseinzadeh et al. 2026 (`pycompact2025_dem_mpfem_workflow`) |

### 아직 열린 문제

- MPM 접촉 틈이 압밀 기공을 얼마나 키우는지 잰 논문이 없다. 검토 측은 셀 크기만 한 틈이 압밀 기공률을 올리는 계통 오차일 수 있다고 보고, Homel과 Herbold 2017은 알갱이 압밀에서 연속체 밀도가 입자 밀도와 어긋날 수 있다고 적었다. [근거: Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`); Bardenhagen et al. 2005 (`bardenhagen2005_mpm_foam_densification_simulation`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`)]
- 조밀한 다입자 계면과 소성 계면의 제하는 보장되지 않는다. 접촉 노드당 물체를 Bardenhagen et al. 2001은 둘 이하로, Cummins와 Brackbill 2002는 둘까지로 두었고, Homel과 Herbold 2017은 장이 셋 이상이면 침투를 엄밀히 막지 못한다고 적었다. [근거: Bardenhagen, Guilkey 외 4 인 2001 (`bardenhagen2001_mpm_improved_contact_granular_stress_waves`); Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`); Homel · Herbold 2017 (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`)]
- 준정적 압밀에서 암시가 명시보다 싼지는 정해지지 않았다. Cummins와 Brackbill 2002에는 CPU 시간이 없고, 검토 측은 Guilkey와 Weiss 2003의 걸음당 비용 비 309를 코드, 문제 크기, 풀이기에 묶인 값으로 본다. [근거: Cummins · Brackbill 2002 (`cummins2002_implicit_mpm_granular_newton_krylov`); Guilkey · Weiss 2003 (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison`)]
- 우리 격자 사다리가 수렴하지 않는 원인은 가려지지 않았다. Steffen et al. 2010이 적은 셀당 물질점 수 고정의 적분 오차 바닥이 후보이고, Bardenhagen과 Kober 2004에서도 MPM 오차는 어느 셀 크기 아래에서 다시 커졌다. [근거: Bardenhagen, Kober 2004 (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing`); Steffen et al. 2010 (`steffen2010_mpm_space_time_error_balance_moving_mesh`)]

### 먼저 읽을 논문

1. de Vaucorbeil, Nguyen, Sinaie, Wu 2020 (`devaucorbeil2020_mpm_after_25_years_review`) — 변종, 접촉, 파괴, 응용을 한 틀로 묶은 리뷰라 나머지 논문이 놓일 자리를 먼저 잡아 준다.
2. Sulsky · Chen · Schreyer 1994 (`sulsky1994_mpm_particle_method_history_dependent_materials`) — 물질점에 이력을 싣는 구조와 한 속도장의 미끄럼 없는 접촉이 처음 나오는 출발점이다.
3. Bardenhagen, Brackbill & Sulsky 2000 (`bardenhagen2000_mpm_granular_multibody_frictional_contact`) — 알갱이별 속도장을 질량중심장과 비교하는 접촉의 원형이고, 우리 단일 속도장 MPM은 이 알고리즘을 넣기 전 기준선이다.
4. Bardenhagen, Kober 2004 (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing`) — 셀 넘김 잡음의 기전과 GIMP 틀을 세워, 뒤의 B-spline, CPDI, 축대칭 논문을 읽는 기준이 된다.
5. Nezamabadi et al. 2022 (`nezamabadi2022_mpm_cd_plastic_particle_compaction`) — 접촉 표현을 바꾼 MPM이 연화 없이 2D 소성 원판을 고밀도까지 누른 선례로, 우리 후보 A′의 실현 가능성을 받친다.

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
