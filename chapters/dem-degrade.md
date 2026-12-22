# 화학-기계 열화와 계면

전극 미세구조 · 공정 · 장 `dem-degrade` · 논문 53편 · 읽기 카드 53편

> 균열, 박리, 응력에 따른 계면 저항 변화.

## 장 서문 — 사이클 열화는 접촉 손실과 계면 분해가 얽혀 일어난다

*읽기 카드 49편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-07 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

고체전지 복합양극이 사이클 중 성능을 잃는 경로로 활물질과 고체전해질의 접촉 손실, 입자 균열, 계면 화학분해가 함께 보고된다. [근거: Koerver et al. 2017 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`); Bucci et al. 2018 (`bucci2018_mechanical_instability_interface_delamination`); Shi et al. 2020 (`shi2020_assb_cathode_contact_loss_fib_sem_tomography`); Parks et al. 2023 (`intergranular_cracking_nmc811_jmca2023`); Yun et al. 2023 (`yun2023_deciphering_degradation_halide_vs_sulfide`)]

무엇이 언제 일어나는지는 영상과 임피던스 분해로 꽤 드러났다. 그러나 저항 증가에서 기계 몫과 화학 몫을 한 셀 안에서 나눈 연구는 아직 없다. [근거: Koerver et al. 2017 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`); Gandla et al. 2026 (`gandla2026_layered_cathode_degradation_diagnostics_review`); Wang et al. 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`)]

입자와 전해질의 강도, 인성 값은 측정 규약과 스케일에 따라 크게 달라 모델 입력으로 옮기기 전에 조건부터 맞춰야 한다. [근거: Hiramatsu · Oka 1966 (`hiramatsu1966_tensile_strength_irregular_piece_sphere_point_load`); Wheatcroft et al. 2023 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem`); Song et al. 2025 (`song2025_porous_argyrodite_modulus_fracture_toughness`)]

### 접촉은 어떻게 사라지나

충전 중 활물질이 수축하면 고체전해질이 빈자리를 메우지 못해 입자 둘레에 틈이 생긴다. Koerver et al. 2017은 첫 충전 뒤 NCM-811 입자 둘레가 벌어진 모습을 SEM으로 보였다. 원문은 이 틈을 활물질의 격자 수축과 연결했다. Bucci et al. 2018의 해석 모델은 대부분의 물성 조합에서 부피 ~7.5 % 변화면 박리가 시작된다고 예측했다. 원문은 식에 입자 크기가 없어 입자를 작게 해서는 개시를 막을 수 없다고 적었다. [근거: Koerver et al. 2017 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`); Bucci et al. 2018 (`bucci2018_mechanical_instability_interface_delamination`)]

손실된 접촉의 양뿐 아니라 그 손실이 놓인 자리도 성능을 가른다. Shi et al. 2020에서 복합양극 공극은 순환 전 2.87 vol%에서 50회 후 9.50 vol%로 늘었고, 입자 곁의 공극이 판상 균열로 이어졌다. 원문은 접촉 손실이 입자 한쪽에 몰리면 리튬이 남은 접점까지 더 멀리 가야 한다고 해석했다. Lee et al. 2025는 단입자 계산에서 접촉이 한쪽에 몰리면 급수축이 더 일찍 온다고 보였다. 실제 전극에서는 작은 LPSCl을 쓴 쪽의 사이클 후 평균 둘레 피복률이 78.8%로 큰 LPSCl의 57.2%보다 높았다. [근거: Shi et al. 2020 (`shi2020_assb_cathode_contact_loss_fib_sem_tomography`); Lee et al. 2025 (`lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model`)]

### 저항은 어디서 커지나

임피던스를 전송선 모형이나 DRT로 나눈 연구들은 대개 이온저항보다 계면저항이 크게 자란다고 보고한다. Yun et al. 2023에서 LPSCl 양극의 R_int는 341.7에서 982.3 Ω·cm²로 커졌다. Wang et al. 2026의 건식 후막 양극에서도 R_ct2가 83.8에서 939.7 Ω cm²로 커졌다. 이 양극에서 한 사이클 안의 입자 간 접촉 피크 D1은 안정했고, 원문은 열화를 계면 화학분해로 설명했다. 검토 측은 D1 안정이 한 사이클 안에서만 성립한다고 본다. [근거: Yun et al. 2023 (`yun2023_deciphering_degradation_halide_vs_sulfide`); Wang et al. 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`)]

같은 계면저항 증가를 기계 쪽으로 읽는 연구도 있어 해석이 갈린다. Kang et al. 2023은 음극만 Li-In으로 바꾼 셀에서 R_int가 28.8에서 170.4 Ω·cm²로 오르고 NCA 입계 균열이 생겼다고 보고했다. 원문은 그 원인을 음극이 양극에 전달한 응력으로 보았다. Gandla et al. 2026 총설은 균열이 만든 접촉 손실이 용량 감소를 지배한다고 판정했다. 반대로 Jung et al. 2019는 전위 없이 숙성만 해도 베어 NCM의 입계 이온 저항이 389 Ω 늘었다고 보였고, Koerver et al. 2017의 검토 측은 양극측 저항만으로 두 원인의 몫을 나눌 수 없다고 본다. [근거: Kang et al. 2023 (`kim2023_chemomech_failure_highstrain_anode`); Gandla et al. 2026 (`gandla2026_layered_cathode_degradation_diagnostics_review`); Jung et al. 2019 (`jung2019_cathode_electrolyte_chemical_reaction_sulfide_assb`); Koerver et al. 2017 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`)]

### 활물질은 얼마나 약한가

다결정 Ni-rich 2차입자는 입계를 따라 깨지고, 첫 충전만으로도 강도가 크게 떨어진다. Dang et al. 2019에서 NMC111 2차입자의 Weibull 평균 강도는 pristine 188 MPa에서 첫 탈리튬화 뒤 22 MPa로 떨어졌다. Wheatcroft et al. 2023은 NMC811 강도가 평판에서 207 ± 49 MPa, 원뿔팁에서 67 ± 21 MPa로 접촉 기하에 따라 갈린다고 보고했다. 두 강도는 Hiramatsu and Oka 1966의 강도 식을 서로 다른 계수로 쓴 명목값이다. 검토 측은 계수를 맞춘 뒤에야 두 값을 견줄 수 있다고 본다. [근거: Dang et al. 2019 (`dang2019_nmc111_secondary_particle_flat_punch_fracture_strength`); Wheatcroft et al. 2023 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem`); Hiramatsu · Oka 1966 (`hiramatsu1966_tensile_strength_irregular_piece_sphere_point_load`)]

충전 중 균열은 격자 변형과 입계 응력에서 시작하지만, 제조 단계의 결함과 섞여 있다. Parks et al. 2023은 같은 입자를 충전 전후로 찍었고, 2차입자 부피가 평균 +19 % 늘어난 몫의 대부분이 입계 균열 공극이었다. Heenan et al. 2020은 사이클 전 캘린더링 시트에서도 결함 없는 입자가 Material 1에서 69.8 %에 그쳤다고 보고했다. Jung et al. 2023에서는 입계가 없는 단결정 NCM이 ASSB 150 사이클 유지율 84.9 %로 다결정의 65.6 %보다 높았고 균열도 적었다. [근거: Parks et al. 2023 (`intergranular_cracking_nmc811_jmca2023`); Heenan et al. 2020 (`heenan2020_nmc811_calendering_defects_cycling_cracking_multiscale_xct`); Jung et al. 2023 (`jung2023_single_crystal_ncm_morphology`)]

### 파괴 물성의 스케일 차

Li₆PS₅Cl의 영률과 파괴인성은 측정 스케일과 시편 밀도에 따라 크게 달라진다. Song et al. 2025는 다공 펠릿의 mm 시편에서 E 4.7 ± 1.1 GPa, K_Ic 0.17 ± 0.03 MPa·m^½를 얻었고, 원문은 이 값이 나노압입 문헌값보다 크게 낮다고 적었다. Perera 2024는 SPS로 조밀화한 Li₆PS₅Cl에서 K_IC 0.669 ± 0.033 MPa m^0.5를 쟀다. Xie et al. 2024의 입계 K_Ic 0.038 MPa√m은 문헌 탄성값과 입계 E 감소 가정을 넣은 파생값이라 계산된 인성으로 인용할 수 없다. [근거: Song et al. 2025 (`song2025_porous_argyrodite_modulus_fracture_toughness`); Perera 2024 (`perera2024_fracture_toughening_solid_electrolytes_thesis`); Xie et al. 2024 (`xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes`)]

활물질의 인성도 무엇을 어떻게 쟀느냐에 따라 범위가 넓다. Xu et al. 2017에서 NMC532 이차입자의 계면 파괴인성은 0.102 ± 0.03 MPa·m^½로 소결 펠릿 0.309 ± 0.04 MPa·m^½의 약 3분의 1이었다. Stallard et al. 2022 리뷰는 강도 자료에서 다결정 NMC333의 K_IC를 0.05–0.3 MPa·m^½로 추정했고, 검토 측은 이를 결함 크기 가정에 기댄 범위로 본다. Sedlatschek et al. 2026은 NMC811 입계를 직접 당겨 특성강도 745 MPa를 얻었지만, 시편은 셋뿐이다. [근거: Xu et al. 2017 (`xu2017_nmc532_nanoindentation_modulus_hardness_toughness`); Stallard et al. 2022 (`stallard2022_cathode_mechanical_properties_review`); Sedlatschek et al. 2026 (`sedlatschek2026_nmc811_grain_boundary_strength_micro_tensile`)]

### 압력은 득인가 실인가

모델들은 적층압이 계면 분리를 줄인다는 방향에서는 대체로 같지만, 그 대가는 다르게 그린다. Taghikhani et al. 2025의 2D phase-field 모형에서는 적층압이 계면 균열을 줄여 충전 용량을 지켰고, 검토 측은 효과가 0 MPa와 5 MPa 사이에서 거의 다 나타나는 문턱형으로 읽는다. Ben Hadj Ali et al. 2026의 한 방향 결합 3D 모델에서는 68 MPa가 두께 팽창을 줄이는 대신 활물질 응력을 키웠다. Kang et al. 2023과 Kang et al. 2025는 확산 유발 응력이 GPa급이어서 수백 MPa 압력은 사이클 중 균열에 기여가 작다고 보았다. Kalnaus et al. 2023 총설은 외부 압력이 양극 안에 국소 고전단 영역을 만들어 균열을 더 낼 수 있다고 적었다. [근거: Taghikhani et al. 2025 (`taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode`); Ben Hadj Ali et al. 2026 (`benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode`); Kang et al. 2023 (`kim2023_chemomech_failure_highstrain_anode`); Kang et al. 2025 (`kang2025_toughened_bimodal_nca_lzo`); Kalnaus et al. 2023 (`kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review`)]

실용 적층압 영역에서는 바인더가 접촉을 지키는 수단으로 시험되고 있다. Gandla et al. 2026은 실용 기준 ≤2 MPa에서 장기 검증된 코팅이 없다고 적었다. Park et al. 2026은 0.3 MPa에서 가교 SBR이 접착 강화형보다 용량과 수명을 크게 개선했다고 보고했지만, 70 MPa에서는 바인더 차이가 작았다. Jun et al. 2026의 전도성 바인더도 5 MPa 부근에서만 PVDF를 앞섰고, 70 MPa에서는 순위가 뒤집혔다. [근거: Gandla et al. 2026 (`gandla2026_layered_cathode_degradation_diagnostics_review`); Park et al. 2026 (`park2026_thiolene_sbr_binder_assb`); Jun et al. 2026 (`jun2026_ppma_econductive_binder_si_lowpressure_assb`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| NMC111 2차입자 pristine 평균 강도 | 188 MPa | Dang et al. 2019 (`dang2019_nmc111_secondary_particle_flat_punch_fracture_strength`) |
| NMC811 2차입자 평판 명목강도 | 207 ± 49 MPa | Wheatcroft et al. 2023 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem`) |
| 박리 개시 부피변화(해석 모델) | ~7.5 % | Bucci et al. 2018 (`bucci2018_mechanical_instability_interface_delamination`) |
| NMC 복합양극 공극(순환 전·10회·50회) | 2.87 / 3.23 / 9.50 vol% | Shi et al. 2020 (`shi2020_assb_cathode_contact_loss_fib_sem_tomography`) |
| NMC811 2차입자 충전 부피팽창 평균 | +19 % | Parks et al. 2023 (`intergranular_cracking_nmc811_jmca2023`) |
| NCM-LPSCl 사이클 후 계면 저항 | 982.3 Ω·cm² | Yun et al. 2023 (`yun2023_deciphering_degradation_halide_vs_sulfide`) |
| 건식 후막 양극 R_ct2, 50 사이클 | 939.7 Ω cm² | Wang et al. 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`) |
| 다공 Li₆PS₅Cl 벌크 파괴인성 | 0.17 ± 0.03 MPa·m^½ | Song et al. 2025 (`song2025_porous_argyrodite_modulus_fracture_toughness`) |

### 아직 열린 문제

- 저항 증가에서 기계 몫과 화학 몫을 한 셀 안에서 나눈 연구는 아직 없다. Gandla et al. 2026은 균열이 만든 접촉 손실을, Wang et al. 2026은 계면 화학분해를 주된 원인으로 보아 결론이 갈린다. [근거: Gandla et al. 2026 (`gandla2026_layered_cathode_degradation_diagnostics_review`); Wang et al. 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`); Koerver et al. 2017 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`)]
- 적층압이 사이클 균열을 줄이는지 키우는지는 정해지지 않았다. Taghikhani et al. 2025의 모형에서는 압력이 계면 균열을 줄였지만, Pei et al. 2025의 산화물 모델에서는 음극이 더 뜨거울 때 압력을 높이자 균열 면적이 커졌고 Kalnaus et al. 2023은 외부 압력이 균열을 더 낼 수 있다고 적었다. [근거: Taghikhani et al. 2025 (`taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode`); Pei et al. 2025 (`pei2025_assb_abnormal_thermal_crack_dendrite`); Kalnaus et al. 2023 (`kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review`); Ben Hadj Ali et al. 2026 (`benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode`)]
- 순환한 활물질의 강도와 인성 값은 대부분 액체 전해질 반쪽셀에서 얻은 것이라 황화물 전고체 조건의 값은 비어 있다. [근거: Dang et al. 2019 (`dang2019_nmc111_secondary_particle_flat_punch_fracture_strength`); Wheatcroft et al. 2023 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem`); Xu et al. 2017 (`xu2017_nmc532_nanoindentation_modulus_hardness_toughness`); Parks et al. 2023 (`intergranular_cracking_nmc811_jmca2023`)]
- Li₆PS₅Cl의 영률은 다공 벌크 4.7 GPa, FEM 입력 22.1 GPa, 국소 FS 32.8 GPa, 조밀 압입 37.8 ± 0.8 GPa로 퍼져 있어 모델에 넣을 값의 부류가 정해지지 않았다. [근거: Song et al. 2025 (`song2025_porous_argyrodite_modulus_fracture_toughness`); Kang et al. 2023 (`kim2023_chemomech_failure_highstrain_anode`); Yun et al. 2023 (`yun2023_deciphering_degradation_halide_vs_sulfide`); Perera 2024 (`perera2024_fracture_toughening_solid_electrolytes_thesis`)]

### 먼저 읽을 논문

1. Koerver et al. 2017 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`) — 계면 반응의 흔적과 입자 둘레 틈이 같은 양극에 함께 나타나 이 장의 쟁점이 여기서 출발한다.
2. Bucci et al. 2018 (`bucci2018_mechanical_instability_interface_delamination`) — 박리가 시작되는 조건을 닫힌 식으로 주어 이후 실험과 모델이 기준선으로 삼는다.
3. Shi et al. 2020 (`shi2020_assb_cathode_contact_loss_fib_sem_tomography`) — 공극과 접촉 손실을 3D로 세고 재가압으로 용량 일부가 돌아옴을 보인 실측이다.
4. Yun et al. 2023 (`yun2023_deciphering_degradation_halide_vs_sulfide`) — 전해질 종류에 따라 계면 반응과 이온수송 중 지배 인자가 바뀌는 대조를 보여 준다.
5. Wheatcroft et al. 2023 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem`) — 입자 강도가 접촉 기하와 충전 상태에 따라 얼마나 변하는지와 강도 규약 문제를 함께 보여 준다.

## 이 장의 논문 (53편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `dem_mechanical_stresses_ssb_electrode_cycling` | Alabdali et al. | Understanding mechanical stresses upon solid-state battery electrode cycling using discrete element method | 황화물 복합양극에서 등방 1–5 MPa 압밀은 단축 375 MPa와 비슷한 전도도를 내면서 입자 응력을 크게 낮추고, 사이클 중 응력은 AM과 SE 사이를 오간다. |
| `hiramatsu1966_tensile_strength_irregular_piece_sphere_point_load` | Hiramatsu · Oka 1966 | Determination of the tensile strength of rock by a compression test of an irregular test piece | 불규칙 암석 시편을 두 점으로 눌러 깨는 하중에 0.9를 곱하고 하중점 거리의 제곱으로 나누면 원판 시험과 거의 같은 정확도로 인장강도가 나온다. |
| `bucci2017_chemomech_failure_assb_cycling_czm` | Bucci et al. 2017 | Modeling of internal mechanical failure of all-solid-state batteries during electrochemical cycling, and implications for battery design | 전극입자 팽창이 7.5 % 미만이고 SE의 G_c가 4 J/m² 이상이면 균열이 억제되며, compliant SE일수록 더 잘 깨진다. |
| `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate` | Koerver et al. 2017 | Capacity Fade in Solid-State Batteries: Interphase Formation and Chemomechanical Processes in Nickel-Rich Layered Oxide Cathodes and Lithium Thiophosphate Solid Electrolytes | β-Li₃PS₄를 쓴 복합 양극의 유효 계면저항은 첫 충전에서 약 140 Ω 늘었고 그 증가분은 다음 방전에도 대부분 남았다. |
| `tian2017_contact_area_loss_assb_simulation` | Tian · Qi 2017 | Simulation of the Effect of Contact Area Loss in All-Solid-State Li-Ion Batteries | 박막 셀에서 용량 손실은 접촉 손실을 거의 그대로 따르고, 거칠어진 계면은 20에서 60 MPa로 압력을 올리면 접촉 70 %를 되찾는다고 계산했다. |
| `xu2017_nmc532_nanoindentation_modulus_hardness_toughness` | Xu et al. 2017 | Mechanical and Structural Degradation of LiNixMnyCozO₂Cathode in Li-Ion Batteries: An Experimental Study | NMC532 이차입자의 E, H, 계면 K_c는 소결 펠릿보다 낮고, 탈리튬화와 사이클을 거치며 함께 떨어진다. |
| `bucci2018_mechanical_instability_interface_delamination` | Bucci et al. 2018 | Mechanical instability of electrode-electrolyte interfaces in solid-state batteries | 대부분의 물성 조합에서 부피 ~7.5 % 변화면 계면 박리가 시작되고, 무른 SE와 큰 계면에너지만 25 %까지 견딘다. |
| `koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb` | Koerver et al. 2018 | Chemo-mechanical expansion of lithium electrode materials – on the route to mechanically optimized all-solid-state batteries | 전극 재료의 부피 변화는 구속된 고체전지에 응력을 만들고, 충전 때 줄어드는 양극과 늘어나는 양극을 섞으면 그 응력 변화가 거의 사라진다. |
| `dang2019_nmc111_secondary_particle_flat_punch_fracture_strength` | Dang et al. 2019 | Communication—Fracture Behavior of Single LiNi 0.33 Mn 0.33 Co 0.33 O₂ Particles Studied by Flat Punch Indentation | 평판 압입으로 잰 NMC111 2차입자의 Weibull 평균 강도는 pristine 188 MPa에서 첫 탈리튬화 뒤 22 MPa로 떨어진다. |
| `jung2019_cathode_electrolyte_chemical_reaction_sulfide_assb` | Jung et al. 2019 | Understanding the effects of chemical reactions at the cathode–electrolyte interface in sulfide based all-solid-state batteries | 전위 없이 SOC 0에서 두기만 해도 베어 NCM과 argyrodite 계면에 반응 산물과 균열이 생겨 입계 이온 저항이 크게 늘고, LiNbO₃ 코팅이 이를 억제한다. |
| `heenan2020_nmc811_calendering_defects_cycling_cracking_multiscale_xct` | Heenan et al. 2020 | Identifying the Origins of Microstructural Defects Such as Cracking within Ni‐Rich NMC811 Cathode Particles for Lithium‐Ion Batteries | NMC811 2차입자 균열은 시트 제조에서 이미 시작되고, 사이클 중에는 1차입자 경계의 분리로 커진다고 원문은 결론짓는다. |
| `shi2020_assb_cathode_contact_loss_fib_sem_tomography` | Shi et al. 2020 | Characterization of mechanical degradation in an all-solid-state battery cathode | 후기에는 양극 입자 곁에서 이어진 균열이 보였고, 재가압 시험에서는 급락한 방전용량이 약 80 mAh g⁻¹까지 돌아왔다. |
| `strauss2020_conductive_additive_argyrodite_ssb_cycling` | Strauss et al. 2020 | Influence of electronically conductive additives on the cycling performance of argyrodite-based all-solid-state batteries | Super C65 양극은 무첨가보다 방전용량이 컸지만, Ketjenblack 양극은 첫 쿨롱 효율이 낮고 사이클 후 계면저항이 가장 컸다. |
| `walther2020_carbon_additive_decomposition_thiophosphate_cathode` | Walther et al. 2020 | Influence of Carbon Additives on the Decomposition Pathways in Cathodes of Lithium Thiophosphate-Based All-Solid-State Batteries | 탄소섬유를 넣으면 첫 방전 용량은 커지지만, 전위를 가하면 활물질이 없어도 섬유에 닿은 β-Li₃PS₄가 분해될 수 있다. |
| `so2021_dem_fabrication_degradation_ductile_particles` | So, Inoue, Hirate, Nunoshita, Ishikawa, Tsuge 2021 | Simulation of Fabrication and Degradation of All-Solid-State Batteries with Ductile Particles | 연성 입자 DEM으로 보면 사이클 중 SE 전도도 손실은 균열이 키운 굴곡도가 지배하고, 높은 제조압이 그 손실을 줄인다. |
| `stallard2022_cathode_mechanical_properties_review` | Stallard et al. 2022 | Mechanical properties of cathode materials for lithium-ion batteries | 양극재 E·H는 압흔/결정립 비가 0.1을 넘으면 입계 파쇄로 떨어지고, 강도 자료로 본 다결정 NMC333의 K_IC는 0.05–0.3 MPa·m^½로 추정된다. |
| `intergranular_cracking_nmc811_jmca2023` | Parks et al. 2023 | Direct observations of electrochemically induced intergranular cracking in polycrystalline NMC811 particles | 4.5 V 충전 전후 같은 NMC811 입자를 비교하자 입계 균열이 생겼고 입자 부피 증가는 대부분 균열 공극 때문이었다 |
| `jung2023_single_crystal_ncm_morphology` | Jung et al. 2023 | Customizing the morphology and microstructure of single-crystalline Ni-rich layered cathode materials for all-solid-state batteries | 단결정 NCM은 입계와 내부 공극이 없어 ASSB에서 고율 용량과 사이클 수명이 다결정보다 높고 균열도 억제된다. |
| `kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review` | Kalnaus et al. 2023 | Solid-state batteries: The critical role of mechanics | 전고체전지의 응력은 비탄성 변형으로 풀리지 못하면 파괴로 풀리므로, 탄성 변형 구배를 줄이고 파괴 없는 응력 해소 기전을 켜는 것이 설계 과제다. |
| `kim2023_chemomech_failure_highstrain_anode` | Kang et al. 2023 | Chemo-mechanical failure of solid composite cathodes accelerated by high-strain anodes in all-solid-state batteries | Li-In 음극의 부피변화가 양극 안에 동적 접촉과 계면 불균일을 만들고, 그 결과 NCA 입계 균열과 용량 급락이 일어난다. |
| `liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination` | Liu et al. 2023 | The effect of volume change and stack pressure on solid‐state battery cathodes | 30회 충전 용량 유지율은 팽창하는 Nb₂O₅가 2–50 MPa에서 96 %, 부피 변화가 거의 없는 Li₄Ti₅O₁₂가 0.1 MPa에서 100 %였다. |
| `wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem` | Wheatcroft et al. 2023 | Fracture Testing of Lithium‐Ion Battery Cathode Secondary Particles in‐situ inside the Scanning Electron Microscope | 다결정 NMC811 2차입자는 입계를 따라 쪼개지고, 접촉이 날카로울수록, 사이클과 충전이 진행될수록 낮은 하중에서 깨진다. |
| `yun2023_deciphering_degradation_halide_vs_sulfide` | Yun et al. 2023 | Deciphering the critical degradation factors of solid composite electrodes with halide electrolytes: Interfacial reaction versus ionic transport | 황화물 LPSCl 양극은 계면 interphase 때문에, 할라이드 LIC 양극은 가압 균열로 인한 이온수송 손실 때문에 열화한다. |
| `zhang2023_pfib_multiscale_imaging_4d_thick_cathode` | Zhang et al. 2023 | Coupling of multiscale imaging analysis and computational modeling for understanding thick cathode degradation mechanisms | NMC811 후막에서 분리막 쪽 CEI가 두꺼워 두께방향 리튬화가 불균일해지고, 이것이 균열과 NMC와 CBD 사이 접촉 손실로 이어진다. |
| `lin2024_solid_electrolyte_pore_arrangement_filament_failure` | Lin et al. 2024 | Nonintuitive Role of Solid Electrolyte Porosity on Failure | 영상 기반 계산은 치밀한 미분 시편이 낮은 전류밀도에서 단락된 이유로 불균일한 기공 배치에 따른 계면 전류 집중을 제시한다. |
| `liu2024_grain_level_chemomechanics_composite_cathode_degradation` | Liu et al. 2024 | Role of grain-level chemo-mechanics in composite cathode degradation of solid-state lithium batteries | 방전을 늦추면 양극 입자 안팎의 리튬 농도 차이는 줄지만, 고체전해질과 맞닿은 면의 인장응력은 사라지지 않는다. |
| `perera2024_fracture_toughening_solid_electrolytes_thesis` | Perera 2024 | Fracture Processes and Toughening Mechanisms in Solid-State Electrolytes | 공기 노출 없이 잰 조밀 Li₆PS₅Cl의 K_IC는 0.669 MPa m^0.5이고, CSZ 15 % 복합에서 0.834 MPa m^0.5로 오른다. |
| `wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode` | Wei et al. 2024 | Removing electrochemical constraints on polytetrafluoroethylene as dry-process binder for high-loading graphite anodes | 액체 반전지의 첫 리튬화에서 폴리테트라플루오로에틸렌(PTFE)이 환원되지만, 흑연을 폴리에틸렌옥사이드(PEO)로 먼저 피복하면 환원이 줄어든다. |
| `xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes` | Xie et al. 2024 | Effects of Grain Boundaries and Surfaces on Electronic and Mechanical Properties of Solid Electrolytes | 11개 고체전해질의 쌍정 입계 분리 일은 bulk 벽개 에너지보다 낮을 수 있고, Li₆PS₅Cl은 입계 파괴 인성 추정값이 가장 낮다. |
| `jeong2025_tough_adhesive_binder_shield_ncm811` | Jeong et al. 2025 | A Tough, Adhesive, and Protective Binder Shield for Stabilizing High‐Nickel Cathodes in Lithium‐Ion Batteries | PVDF에 PAA를 붙이고 PEI로 가교한 바인더만 접착과 인성이 함께 올라 PVDF보다 오래 버텼다. |
| `kang2025_toughened_bimodal_nca_lzo` | Kang et al. 2025 | Toughened Bimodal Cathodes for All-Solid-State Batteries via Controlled Interfacial Heterogeneity | bimodal NCA는 packing 이득을 주지만 큰 입자의 입계 균열로 수명이 줄고, LZO 코팅이 그 균열을 막는다. |
| `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model` | Lee et al. 2025 | Alleviating kinetical delamination induced by localized cathode contact via electrochemo-mechanical modeling in all-solid-state batteries | 접촉을 고르게 나눈 단입자 계산에서는 국소 급수축이 늦었고, 작은 전해질 입자를 쓴 전극에서는 충방전 뒤 양극 입자 둘레에 접촉이 더 많이 남았다. |
| `pei2025_assb_abnormal_thermal_crack_dendrite` | Pei et al. 2025 | All-solid-state battery safety in abnormal thermal situations: Crack propagation and lithium dendrite growth | 음극이 양극보다 뜨거운 산화물 전해질 모델에서는 적층압을 가하지 않아도 음극 계면의 초기 결함에서 균열이 자랐다. |
| `song2025_porous_argyrodite_modulus_fracture_toughness` | Song et al. 2025 | Investigation of the Mechanical Properties of Porous Argyrodite Sulfide Electrolytes for All-Solid-State Batteries | mm 시편 굽힘과 CT 시험으로 잰 다공 Li₆PS₅Cl의 E는 4.7 ± 1.1 GPa, K_Ic는 0.17 ± 0.03 MPa·m^½로 나노압입값보다 훨씬 낮다. |
| `taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode` | Taghikhani et al. 2025 | Modeling coupled electro-chemo-mechanical phenomena within all-solid-state battery composite cathodes | 2D 모형에서 적층압은 압축 응력으로 활물질과 고체 전해질 사이 계면 균열을 줄여 충전 용량을 지킨다. |
| `benhadjali2026_fully_coupled_chemomech_stress_3d_assb_cathode` | Ben Hadj Ali et al. 2026 | Fully coupled mechano-electrochemical modeling of 3D-resolved microstructures for solid state batteries manufactured by wet processing | 응력 되먹임을 넣으면 평균 과전압이 조금 커지고 집전체 면 응력은 충전 끝에 인장으로 뒤집히나, 실험 대조는 전압 곡선뿐이다. |
| `benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode` | Ben Hadj Ali et al. 2026 | A New Three‐Dimensional Microstructure‐Resolved Model to Assess Mechanical Stress in Solid‐State Battery Electrodes | 한 방향 결합 3D 모의에서 느린 방전일수록 반쪽 셀이 더 부풀고, 68 MPa 적층압은 팽창을 줄이는 대신 활물질 응력을 키운다. |
| `gandla2026_layered_cathode_degradation_diagnostics_review` | Gandla et al. 2026 | Decoding Multiscale Degradation of Layered Cathodes in All‐Solid‐State Lithium Batteries: An Advanced Diagnostics‐Driven Framework | 층상 양극 고체전지의 용량 감소는 균열이 만든 접촉 손실이 지배하며, 실용 압력과 하중에서 검증된 완화책은 아직 없다. |
| `hong2026_sulfide_cathode_binder_digitaltwin` | Hong et al. 2026 | Unveiling degradation mechanisms of sulfide-based composite cathodes supported by digital-twin modeling: Dry binder versus wet binder | NBR은 활물질 계면을 넓게 덮어 Li⁺ 경로를 끊고 void와 LPSCl 분해를 키우며, PTFE는 좁게 모여 경로를 보존한다. |
| `jun2026_ppma_econductive_binder_si_lowpressure_assb` | Jun et al. 2026 | Electron-conductive binder for silicon negative electrode enabling low-pressure all-solid-state batteries | 저압 Si 음극은 탈리튬화 때 전자 연결망이 끊겨 열화하고, 전도성 바인더 PPMA가 이를 막는다 |
| `kang2026_intertwined_electrochemo_mechanical_sulfide_assb_review` | Kang et al. 2026 | Intertwined nature of electrochemical reactions and mechanical instability in sulfide-based all-solid-state batteries | 황화물 ASSB의 계면 안정성은 화학 passivation과 기계 보강을 함께 다룰 때 얻어진다고 정리한 리뷰다. |
| `lee2026_microcrack_tolerant_bilayer_cathode_chemomech_fastcharging` | Lee et al. 2026 | Model-informed design of microcrack-tolerant cathodes for fast-charging lithium-ion batteries | 3C 충전 응력과 균열은 분리막 쪽 큰 다결정 입자에 몰린다. 10 µm 소형 단결정 상층이 이를 낮춰 사이클 유지율을 높였다. |
| `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | Li et al. 2026 | Chemo-mechanical challenges in solid-state batteries: from atomistic origins to macroscopic failure | 접촉이 줄면 남은 접점에 전류가 몰리므로, 적층압은 크기뿐 아니라 하중이 몰리는 위치와 압력 이력까지 고려해 조절해야 한다. |
| `li2026_electrochemomechanical_coupling_asslmb_review` | Li et al. 2026 | Electro-Chemo-Mechanical Coupling in All-Solid-State Lithium Metal Batteries: From Stress Generation to Failure Mitigation | 전고체 리튬금속전지에서는 고체전해질이 전극의 부피 변화를 구속하면서 응력이 생기고, 그 응력이 다시 계면 접촉과 반응을 바꾼다. |
| `park2026_thiolene_sbr_binder_assb` | Park et al. 2026 | Multi‐Faceted Binder Enhancement via Slurry‐Applicable Thiol‐Ene Click Chemistry for Low‐Pressure‐Operable All‐Solid‐State Batteries | 0.3 MPa 작동에서 thiol-ene로 가교한 SBR 바인더가 접착 강화형보다 용량과 수명을 크게 개선했다. |
| `rosner2026_sulfide_se_dry_film_electrochemical_stability` | Rosner et al. 2026 | Analysis of the Electrochemical Stability of Sulfide Solid Electrolyte Dry Films for Improved Dry‐Processed Solid‐State Batteries | 바인더 함량이 같은 Li₆PS₅Cl 분리막은 접기를 늘리자 인장강도가 높아진 대신 저전위에서 전자 누설과 리튬 소모가 커졌다. |
| `sedlatschek2026_nmc811_grain_boundary_strength_micro_tensile` | Sedlatschek et al. 2026 | Characterization of the grain boundary strength of polycrystalline NMC811 using in situ micro tensile tests | 다결정 NMC811 2차입자 안에서 깎은 미세인장 시편으로 입계 강도와 인장 영률을 처음 쟀고, 파괴는 입계를 따른 취성이었다. |
| `sun2026_ssb_interface_electromechanical_gaps_account` | Sun et al. 2026 | Critical Gaps in Understanding Solid-State Battery Interfaces from an Electromechanical Perspective | 고체 계면의 국소 응력이 평형 전위와 반응 속도를 바꾸므로 전기화학 이론에 응력을 넣자는 요약이며, 응력 귀속은 분리 검증되지 않았다. |
| `tabakovic2026_mechanical_stress_eis_ica_drt_dfn` | Tabakovic 2026 | Impact of Mechanical Stress on Electrochemical Impedance Spectra and Incremental Capacity of the Lithium-Ion Battery | 응력 결합 DFN 시뮬레이션에서 정수압은 ICA 피크를 저전압 쪽으로 평행 이동시키고, EIS 변화의 부호를 SoC에 따라 바꾼다. |
| `vanpeene2026_4d_nano_holotomography_dvc_graphite_silicon_chemomechanics` | Vanpeene et al. 2026 | Four-dimensional X-ray nano-holotomography reveals multiscale chemomechanics in composite graphite–silicon battery electrodes | 첫 화성 사이클에서 흑연–Si 음극은 두께 방향으로 크게 부푼다. 입자의 활성은 깊이보다 빠른 기공 경로와의 거리가 더 강하게 가른다. |
| `wang2026_dryprocess_thick_cathode_failure_ncm94` | Wang et al. 2026 | Failure mechanisms of dry-processed thick cathodes in sulfide solid-state batteries: a mechanistic investigation | 건식 후막 양극의 열화는 입자 간 접촉이 아니라 양극 계면의 화학분해와 전하이동 저항 증가에서 온다. |
| `hu2027_stochastic_gamma_random_field_czm_interface_decohesion_nmc811_lpscl_cathode_stress_degradation` | Hu et al. 2027 | A physics-based model explaining stress-induced degradation in composite cathode for all-solid-state batteries | NMC811 입자 둘레의 박리만 열화 원인으로 둔 모형이 계면 매개변수를 맞춘 두 반쪽 셀의 평균적인 방전 용량 감소를 재현했다. |
| `kong2027_phase_field_multi_mechanism_chemomech_damage_nmc811_lpscl_cathode_viscoplastic_interface` | Kong et al. 2027 | Phase-field analysis of multi-mechanism chemo-mechanical damage in dry-processed sulfide solid-state battery cathodes | 첫 사이클 모의에서 정전압 충전 중에 자란 계면 균열은 방전 때 반응할 자리를 줄여 남은 계면의 전류 밀도와 분극을 높였다. |
