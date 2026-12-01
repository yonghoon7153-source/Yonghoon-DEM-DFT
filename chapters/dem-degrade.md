# 화학-기계 열화와 계면

전극 미세구조 · 공정 · 장 `dem-degrade` · 논문 48편 · 읽기 카드 48편

> 균열, 박리, 응력에 따른 계면 저항 변화.

## 장 서문 — 부피 변화와 분해가 맞물려 계면 저항을 키운다

*읽기 카드 48편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01*

충방전 중 활물질과 음극의 부피 변화는 단단한 고체전해질 속에서 응력이 되고, 비탄성 흐름으로 풀리지 못한 응력은 계면 박리와 균열로 이어진다. [근거: Kalnaus et al. 2023 (`kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review`); Li et al. 2026 (`li2026_electrochemomechanical_coupling_asslmb_review`); Kang et al. 2023 (`kim2023_chemomech_failure_highstrain_anode`); Bucci et al. 2018 (`bucci2018_mechanical_instability_interface_delamination`)]

황화물 복합양극의 사이클 시험에서 크게 자란 것은 대개 양극 계면 저항이었고, 전해질 쪽 이온 저항은 거의 그대로이거나 조금 늘었다. [근거: Kang et al. 2023 (`kim2023_chemomech_failure_highstrain_anode`); Kang et al. 2025 (`kang2025_toughened_bimodal_nca_lzo`); Wang et al. 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`); Yun et al. 2023 (`yun2023_deciphering_degradation_halide_vs_sulfide`)]

Gandla et al. 2026은 임피던스 증가를 기계 몫과 화학 몫으로 한 셀 안에서 나눈 연구가 아직 없다고 적었다. [근거: Gandla et al. 2026 (`gandla2026_layered_cathode_degradation_diagnostics_review`)]

### 벌어지는 계면

활물질과 고체전해질의 계면은 작은 부피 변화에도 벌어진다. Bucci et al. 2018의 해석 모델에서는 대부분의 물성 조합이 부피 ~7.5 % 변화에서 박리를 시작했다. 검토 측은 Bucci et al. 2018의 등고선을 측정값이 아닌 설계맵으로 본다. Koerver et al. 2017은 첫 충전 뒤 활물질 입자 둘레를 따라 전해질과의 경계가 벌어진 것을 SEM으로 보였고, 원문은 틈의 원인을 탈리튬화 때의 격자 수축에서 찾았다. Shi et al. 2020의 복합양극에서는 공극률이 순환 전 2.87 vol%에서 50회 후 9.50 vol%로 늘었다. [근거: Bucci et al. 2018 (`bucci2018_mechanical_instability_interface_delamination`); Koerver et al. 2017 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`); Shi et al. 2020 (`shi2020_assb_cathode_contact_loss_fib_sem_tomography`)]

같은 면적을 잃어도 손실이 한쪽에 몰리면 수송이 더 나빠진다는 결과가 계산에서 나왔다. Bucci et al. 2018은 연속된 박리가 면적의 50 %일 때 평균 FPT가 ×2.75 늘고, 같은 면적이라도 흩어진 박리면 효과가 훨씬 작다고 적었다. Lee et al. 2025의 단입자 계산에서는 피복률이 같아도 접촉이 한쪽에 몰린 입자가 1,211 s, 고르게 퍼진 입자가 1,480 s에 표면 급수축 기준에 닿았다. Shi et al. 2020도 접촉 손실이 입자 한쪽에 몰리면 리튬이 남은 전해질 접점까지 더 멀리 가야 한다고 해석했다. 검토 측은 Lee et al. 2025의 전극 실험에서 전해질 입도를 바꾸면 피복 면적과 분포가 함께 달라져, 배치만의 효과는 실험으로 가를 수 없다고 본다. [근거: Bucci et al. 2018 (`bucci2018_mechanical_instability_interface_delamination`); Lee et al. 2025 (`lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model`); Shi et al. 2020 (`shi2020_assb_cathode_contact_loss_fib_sem_tomography`)]

### 입자 균열의 시점

이차입자 균열이 제조 단계에서 이미 생기는지는 연구마다 답이 갈린다. 액체전지용 압연 전극에서 Zhang et al. 2023은 NMC 대비 균열 비율이 원분말 0.12 %에서 압연 전극 7.13 %로 커졌다고 보고했다. Heenan et al. 2020이 운전 전 두 시트에서 센 결함 없는 입자는 69.8 %와 65.8 %였고, 검토 측은 결함이 캘린더링에서 왔다는 결론을 추정으로 본다. 반면 Kang et al. 2025는 황화물 전고체 펠릿을 만든 직후의 단면에 균열이 없었다고 적었다. 검토 측은 Heenan et al. 2020의 결함 비율을 일축 압밀이나 전고체 복합 양극에 그대로 옮길 수 없다고 본다. [근거: Zhang et al. 2023 (`zhang2023_pfib_multiscale_imaging_4d_thick_cathode`); Heenan et al. 2020 (`heenan2020_nmc811_calendering_defects_cycling_cracking_multiscale_xct`); Kang et al. 2025 (`kang2025_toughened_bimodal_nca_lzo`)]

충전은 다결정 이차입자를 입계를 따라 약하게 만들고 깨뜨린다. Dang et al. 2019가 평판으로 누른 이차입자의 Weibull 평균 강도는 pristine 188 MPa에서 첫 탈리튬화 뒤 22 MPa로 떨어졌다. Parks et al. 2023은 같은 이차입자를 충전 전후로 찍었고, 원문은 평균 +19 % 늘어난 입자 부피의 대부분이 입계 균열의 공극 때문이라고 적었다. 다만 Dang et al. 2019와 Parks et al. 2023의 충전 시료는 모두 액체 전해질 셀에서 나왔다. 전고체 셀에서 다결정과 단결정을 견준 Jung et al. 2023에서는 사이클 뒤 다결정에만 입계 균열이 퍼졌다. [근거: Dang et al. 2019 (`dang2019_nmc111_secondary_particle_flat_punch_fracture_strength`); Parks et al. 2023 (`intergranular_cracking_nmc811_jmca2023`); Jung et al. 2023 (`jung2023_single_crystal_ncm_morphology`)]

### 강도와 인성의 규약

이차입자 강도 값은 시험 기하와 강도식 규약에 따라 크게 달라진다. Dang et al. 2019의 188 MPa는 Hiramatsu · Oka 1966의 강도식 규약을 따른 Weibull 평균이다. 검토 측은 Dang et al. 2019의 값을 계수가 다른 Wheatcroft et al. 2023의 규약으로 옮기면 210.9 MPa가 되어, 같은 논문의 평판 강도 207 ± 49 MPa와 거의 같다고 본다. Wheatcroft et al. 2023에서는 같은 pristine 입자군을 원뿔-구형 팁으로 누르면 67 ± 21 MPa에서 깨졌다. Sedlatschek et al. 2026이 이차입자 속에서 깎은 미세인장 시편의 입계 강도는 입자를 통째로 누른 강도보다 높았고, 원문은 강도 차이의 이유로 삼축성, 표면 거칠기, 크기 효과를 들었다. [근거: Dang et al. 2019 (`dang2019_nmc111_secondary_particle_flat_punch_fracture_strength`); Hiramatsu · Oka 1966 (`hiramatsu1966_tensile_strength_irregular_piece_sphere_point_load`); Wheatcroft et al. 2023 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem`); Sedlatschek et al. 2026 (`sedlatschek2026_nmc811_grain_boundary_strength_micro_tensile`)]

파괴인성과 영률도 무엇을 어느 크기에서 쟀는지에 따라 크게 다르다. Xu et al. 2017에서는 나노압입으로 잰 이차입자의 계면 파괴인성이 같은 분말 소결 펠릿보다 크게 낮았고, 원문은 원인을 일차입자 사이의 약한 계면으로 본다. Song et al. 2025가 mm 시편을 굽혀 잰 다공 Li₆PS₅Cl의 영률은 4.7 ± 1.1 GPa로, 나노압입 문헌값 28.0 GPa보다 훨씬 낮았다. 우리 파괴 분류의 K_IC_AM_P 0.3은 Xu et al. 2017의 소결 펠릿 값과 같고 Stallard et al. 2022가 결함 크기를 가정해 역산한 범위의 상한과 같아, 분류가 덜 깨지는 쪽으로 치우칠 수 있다. 우리 DEM과 MPM의 연화 모듈러스는 압밀을 맞추려 낮춘 프록시라 Song et al. 2025의 벌크 영률과 같은 물리량이 아니다. [근거: Xu et al. 2017 (`xu2017_nmc532_nanoindentation_modulus_hardness_toughness`); Song et al. 2025 (`song2025_porous_argyrodite_modulus_fracture_toughness`); Stallard et al. 2022 (`stallard2022_cathode_mechanical_properties_review`)]

### 화학과 기계의 몫

계면 분해는 전위를 걸기 전에도, 활물질이 없는 탄소 접촉에서도 일어난다. Jung et al. 2019는 전위 없이 40 h 두기만 해도 베어 NCM과 argyrodite 펠릿의 입계 이온 저항이 389 Ω 늘었고, LiNbO₃ 코팅 NCM은 21 Ω 늘었다고 보고했다. 검토 측은 Jung et al. 2019의 이온 저항이 고주파 결합에서 적합으로만 정해진 값이라 모형 의존이 크다고 본다. Walther et al. 2020은 활물질을 뺀 대조 전극에서도 전위를 가하면 산화 황 성분이 커진다는 결과를 탄소섬유와 맞닿은 β-Li₃PS₄의 분해로 해석했다. Strauss et al. 2020에서는 Ketjenblack 양극의 사이클 후 계면저항 R₃가 가장 컸지만, 검토 측은 어느 분해물이 R₃의 얼마를 차지하는지 알 수 없다고 본다. [근거: Jung et al. 2019 (`jung2019_cathode_electrolyte_chemical_reaction_sulfide_assb`); Walther et al. 2020 (`walther2020_carbon_additive_decomposition_thiophosphate_cathode`); Strauss et al. 2020 (`strauss2020_conductive_additive_argyrodite_ssb_cycling`)]

한 셀에서는 분해와 기계 손상이 함께 나타나 두 몫이 섞인다. Koerver et al. 2017의 양극에는 첫 충전 뒤 전해질 산화 흔적과 입자 둘레의 틈이 함께 나타났고, 검토 측은 양극측 저항만으로 두 원인의 몫을 나눌 수 없다고 본다. Yun et al. 2023은 활물질 균열을 배제하려고 단결정 NCM을 쓰고 전해질만 바꿔, LPSCl 쪽은 계면 저항이, Li₃InCl₆ 쪽은 이온수송 저항이 크게 자랐다고 보고했다. 같은 논문에서 Li₃InCl₆ 펠릿은 250 MPa를 240 h 유지하자 이온전도도가 1.2에서 0.6 mS/cm로 줄고 미세 균열이 생겼다. Kang et al. 2026의 총설은 분해가 취약화와 파괴를 낳고 드러난 새 표면이 다시 분해되는 되먹임 고리가 셀 열화를 이끈다고 정리했다. [근거: Koerver et al. 2017 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`); Yun et al. 2023 (`yun2023_deciphering_degradation_halide_vs_sulfide`); Kang et al. 2026 (`kang2026_intertwined_electrochemo_mechanical_sulfide_assb_review`)]

### 압력의 양면

압력이 계면 손실을 되돌리거나 줄인다는 근거는 주로 셀 용량과 모델에서 나왔다. Shi et al. 2020은 용량이 급락한 셀을 300 MPa로 다시 누르자 다음 방전용량이 약 80 mAh g⁻¹까지 돌아왔다고 보고했다. 검토 측은 셀의 전기화학적 회복과 양극 접촉면의 복원을 구별한다. Taghikhani et al. 2025의 이차원 모형에서도 적층압은 계면 균열을 줄였고, 검토 측은 5 MPa와 40 MPa의 곡선이 겹치는 것을 들어 압력 응답을 문턱형으로 읽는다. Tian · Qi 2017은 거칠어진 박막 계면의 접촉을 더 높은 압력으로 되찾는 계산을 냈지만, 검토 측은 계산의 압력 숫자가 인쇄된 식의 꼴에 묶여 있다고 본다. [근거: Shi et al. 2020 (`shi2020_assb_cathode_contact_loss_fib_sem_tomography`); Taghikhani et al. 2025 (`taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode`); Tian · Qi 2017 (`tian2017_contact_area_loss_assb_simulation`)]

압력을 높이는 것이 사이클 손상을 늘 줄이지는 않는다. Ben Hadj Ali et al. 2026의 한 방향 결합 모의에서는 적층압을 9 MPa에서 68 MPa로 올리자 반쪽 셀 팽창은 줄고 활물질 평균 응력은 커졌다. Kalnaus et al. 2023은 균열의 영향을 지우려 외부 압력을 거는 관행이 양극 안에 국소 고전단 영역을 만들어 균열을 더 낼 수 있다고 적었다. Kang et al. 2023은 확산 유발 응력이 GPa급이라 수백 MPa의 적층압보다 훨씬 크다고 보았고, 검토 측은 압력의 균열 기여가 작다는 말을 사이클 중 균열에 한정한다. 검토 측은 같은 논문의 보충 그림에서 100 MPa 작동압 셀이 300 사이클 안정했던 것을 들어, 낮은 작동압이 음극 strain 전달을 줄였다고 해석한다. [근거: Ben Hadj Ali et al. 2026 (`benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode`); Kalnaus et al. 2023 (`kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review`); Kang et al. 2023 (`kim2023_chemomech_failure_highstrain_anode`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 계면 박리 개시 부피변화, 대부분 물성 조합 | ~7.5 % | Bucci et al. 2018 (`bucci2018_mechanical_instability_interface_delamination`) |
| NMC 복합양극 공극률, 50회 후 | 9.50 vol% | Shi et al. 2020 (`shi2020_assb_cathode_contact_loss_fib_sem_tomography`) |
| 베어 NCM 입계 이온 저항 증가, 40 h 숙성 | 389 Ω | Jung et al. 2019 (`jung2019_cathode_electrolyte_chemical_reaction_sulfide_assb`) |
| Li₃InCl₆ 전도도, 250 MPa 유지 뒤 | 0.6 mS/cm | Yun et al. 2023 (`yun2023_deciphering_degradation_halide_vs_sulfide`) |
| NMC811 원뿔팁 강도, 4.3 V 충전 상태 | 11 ± 4 MPa | Wheatcroft et al. 2023 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem`) |
| NMC811 입계 특성강도, 미세인장 세 시편 | 745 MPa | Sedlatschek et al. 2026 (`sedlatschek2026_nmc811_grain_boundary_strength_micro_tensile`) |
| 다공 Li₆PS₅Cl 벌크 영률, 외팔보 굽힘 | 4.7 ± 1.1 GPa | Song et al. 2025 (`song2025_porous_argyrodite_modulus_fracture_toughness`) |
| 건식 후막 양극 계면 R_ct2, 50회 뒤 | 939.7 Ω cm² | Wang et al. 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`) |

### 아직 열린 문제

- 고체전해질이 무를수록 유리한지는 모델마다 다르다. Bucci et al. 2017에서는 compliant SE가 전해질 안에서 더 잘 깨졌고, Bucci et al. 2018에서는 무른 SE가 계면 박리의 개시를 늦추되 전파를 불안정하게 했다. Li et al. 2026이 옮긴 Farzanian 모형은 무른 황화물이 결함을 억제한다고 보였다. [근거: Bucci et al. 2017 (`bucci2017_chemomech_failure_assb_cycling_czm`); Bucci et al. 2018 (`bucci2018_mechanical_instability_interface_delamination`); Li et al. 2026 (`li2026_electrochemomechanical_coupling_asslmb_review`)]
- 응력이 전기화학을 얼마나 바꾸는지는 크기부터 엇갈린다. Ben Hadj Ali et al. 2026의 양방향 결합 계산에서 검토 측이 읽은 과전압 차는 약 2.3 mV였지만, Sun et al. 2026의 R2D 모형은 기계 과전압을 ±100–110 mV로 냈다. 검토 측은 Sun et al. 2026에 기계만 끈 대조가 없다고 짚는다. [근거: Ben Hadj Ali et al. 2026 (`benhadjali2026_fully_coupled_chemomech_stress_3d_assb_cathode`); Sun et al. 2026 (`sun2026_ssb_interface_electromechanical_gaps_account`)]
- 충전 중 입계 약화가 언제 시작되는지는 정해지지 않았다. Parks et al. 2023의 phase-field 계산에서는 ~4 V에서 균열이 생기고 c-격자가 급격히 수축하는 4.1 V 이상에서 손상이 급상승했다. Wheatcroft et al. 2023은 가장 큰 강도 하락이 c 축 수축 이전인 3.4 V와 3.9 V 사이에 있었다고 보고했다. 둘 다 액체 전해질 셀 결과다. [근거: Parks et al. 2023 (`intergranular_cracking_nmc811_jmca2023`); Wheatcroft et al. 2023 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem`)]
- 실용 압력에서 계면을 지키는 방법은 아직 검증되지 않았다. Gandla et al. 2026은 ≤2 MPa와 높은 하중에서 장기 검증된 코팅이 없다고 적었다. Park et al. 2026과 Jun et al. 2026의 바인더는 저압에서 이점을 보였지만 70 MPa에서는 차이가 작아지거나 뒤집혔다. [근거: Gandla et al. 2026 (`gandla2026_layered_cathode_degradation_diagnostics_review`); Park et al. 2026 (`park2026_thiolene_sbr_binder_assb`); Jun et al. 2026 (`jun2026_ppma_econductive_binder_si_lowpressure_assb`)]

### 먼저 읽을 논문

1. Kalnaus et al. 2023 (`kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review`) — 응력의 출처, 해소 기전, 파괴로 이어지는 틀을 정리한 총설이라 뒤의 논문을 읽을 기준을 준다.
2. Koerver et al. 2017 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`) — 같은 양극에서 전해질 산화 흔적과 입자 둘레의 틈을 함께 보고해, 화학과 기계의 몫이 왜 섞이는지 보여 준다.
3. Bucci et al. 2018 (`bucci2018_mechanical_instability_interface_delamination`) — 계면 박리의 개시 조건과 박리 배치가 수송에 주는 영향을 닫힌형 식과 설계맵으로 정리했다.
4. Parks et al. 2023 (`intergranular_cracking_nmc811_jmca2023`) — 같은 이차입자를 충전 전후로 찍어, 충전만으로 생긴 입계 균열을 제조 균열과 처음 갈랐다고 원문이 적은 연구다.
5. Kang et al. 2025 (`kang2025_toughened_bimodal_nca_lzo`) — 우리 연구실 자체 논문으로, 우리 DEM과 MPM이 따라가야 할 실험 추세의 기준점이다.

## 이 장의 논문 (48편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `dem_mechanical_stresses_ssb_electrode_cycling` | Alabdali et al. | Understanding mechanical stresses upon solid-state battery electrode cycling using discrete element method | 황화물 복합양극에서 등방 1–5 MPa 압밀은 단축 375 MPa와 비슷한 전도도를 내면서 입자 응력을 크게 낮추고, 사이클 중 응력은 AM과 SE 사이를 오간다. |
| `hiramatsu1966_tensile_strength_irregular_piece_sphere_point_load` | Hiramatsu · Oka 1966 | Determination of the tensile strength of rock by a compression test of an irregular test piece | 불규칙 암석 시편을 두 점으로 눌러 깨는 하중에 0.9를 곱하고 하중점 거리의 제곱으로 나누면 원판 시험과 거의 같은 정확도로 인장강도가 나온다. |
| `bucci2017_chemomech_failure_assb_cycling_czm` | Bucci et al. 2017 | Modeling of internal mechanical failure of all-solid-state batteries during electrochemical cycling, and implications for battery design | 전극입자 팽창이 7.5 % 미만이고 SE 파괴에너지가 4 J/m² 이상이면 사이클 균열이 억제되며, compliant SE는 오히려 더 잘 깨진다. |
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
| `tron2023_lpscl_ccd_ambient_pressure` | Tron et al. 2023 | Critical Current Density Measurements of Argyrodite Li₆PS₅Cl Solid Electrolyte at Ambient Pressure | 스택압 0.20–0.28 MPa의 상용 셀에서 Li₆PS₅Cl의 CCD는 낮고, 셀 지그와 Li 표면이 그 값을 크게 흔든다. |
| `wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem` | Wheatcroft et al. 2023 | Fracture Testing of Lithium‐Ion Battery Cathode Secondary Particles in‐situ inside the Scanning Electron Microscope | 다결정 NMC811 2차입자는 입계를 따라 쪼개지고, 접촉이 날카로울수록, 사이클과 충전이 진행될수록 낮은 하중에서 깨진다. |
| `yun2023_deciphering_degradation_halide_vs_sulfide` | Yun et al. 2023 | Deciphering the critical degradation factors of solid composite electrodes with halide electrolytes: Interfacial reaction versus ionic transport | 황화물 LPSCl 양극은 계면 interphase 때문에, 할라이드 LIC 양극은 가압 균열로 인한 이온수송 손실 때문에 열화한다. |
| `zhang2023_pfib_multiscale_imaging_4d_thick_cathode` | Zhang et al. 2023 | Coupling of multiscale imaging analysis and computational modeling for understanding thick cathode degradation mechanisms | NMC811 후막에서 분리막 쪽 CEI가 두꺼워 두께방향 리튬화가 불균일해지고, 이것이 균열과 NMC와 CBD 사이 접촉 손실로 이어진다. |
| `lin2024_solid_electrolyte_pore_arrangement_filament_failure` | Lin et al. 2024 | Nonintuitive Role of Solid Electrolyte Porosity on Failure | 영상 기반 계산은 치밀한 미분 시편이 낮은 전류밀도에서 단락된 이유로 불균일한 기공 배치에 따른 계면 전류 집중을 제시한다. |
| `liu2024_grain_level_chemomechanics_composite_cathode_degradation` | Liu et al. 2024 | Role of grain-level chemo-mechanics in composite cathode degradation of solid-state lithium batteries | 방전을 늦추면 양극 입자 안팎의 리튬 농도 차이는 줄지만, 고체전해질과 맞닿은 면의 인장응력은 사라지지 않는다. |
| `wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode` | Wei et al. 2024 | Removing electrochemical constraints on polytetrafluoroethylene as dry-process binder for high-loading graphite anodes | 액체 반전지의 첫 리튬화에서 폴리테트라플루오로에틸렌(PTFE)이 환원되지만, 흑연을 폴리에틸렌옥사이드(PEO)로 먼저 피복하면 환원이 줄어든다. |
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
| `li2026_electrochemomechanical_coupling_asslmb_review` | Li et al. 2026 | Electro-Chemo-Mechanical Coupling in All-Solid-State Lithium Metal Batteries: From Stress Generation to Failure Mitigation | 전고체 리튬금속전지의 응력 출처, 전기화학 영향, 파괴 양식, 측정법, 완화 전략을 축척별로 묶은 총설이다. |
| `park2026_thiolene_sbr_binder_assb` | Park et al. 2026 | Multi‐Faceted Binder Enhancement via Slurry‐Applicable Thiol‐Ene Click Chemistry for Low‐Pressure‐Operable All‐Solid‐State Batteries | 0.3 MPa 작동에서 thiol-ene로 가교한 SBR 바인더가 접착 강화형보다 용량과 수명을 크게 개선했다. |
| `rosner2026_sulfide_se_dry_film_electrochemical_stability` | Rosner et al. 2026 | Analysis of the Electrochemical Stability of Sulfide Solid Electrolyte Dry Films for Improved Dry‐Processed Solid‐State Batteries | 바인더 함량이 같은 Li₆PS₅Cl 분리막은 접기를 늘리자 인장강도가 높아진 대신 저전위에서 전자 누설과 리튬 소모가 커졌다. |
| `sedlatschek2026_nmc811_grain_boundary_strength_micro_tensile` | Sedlatschek et al. 2026 | Characterization of the grain boundary strength of polycrystalline NMC811 using in situ micro tensile tests | 다결정 NMC811 2차입자 안에서 깎은 미세인장 시편으로 입계 강도와 인장 영률을 처음 쟀고, 파괴는 입계를 따른 취성이었다. |
| `sun2026_ssb_interface_electromechanical_gaps_account` | Sun et al. 2026 | Critical Gaps in Understanding Solid-State Battery Interfaces from an Electromechanical Perspective | 고체 계면의 국소 응력이 평형 전위와 반응 속도를 바꾸므로 전기화학 이론에 응력을 넣자는 요약이며, 응력 귀속은 분리 검증되지 않았다. |
| `tabakovic2026_mechanical_stress_eis_ica_drt_dfn` | Tabakovic 2026 | Impact of Mechanical Stress on Electrochemical Impedance Spectra and Incremental Capacity of the Lithium-Ion Battery | 응력 결합 DFN 시뮬레이션에서 정수압은 ICA 피크를 저전압 쪽으로 평행 이동시키고, EIS 변화의 부호를 SoC에 따라 바꾼다. |
| `vanpeene2026_4d_nano_holotomography_dvc_graphite_silicon_chemomechanics` | Vanpeene et al. 2026 | Four-dimensional X-ray nano-holotomography reveals multiscale chemomechanics in composite graphite–silicon battery electrodes | 첫 화성 사이클에서 흑연–Si 음극은 두께 방향으로 크게 부푼다. 입자의 활성은 깊이보다 빠른 기공 경로와의 거리가 더 강하게 가른다. |
| `wang2026_dryprocess_thick_cathode_failure_ncm94` | Wang et al. 2026 | Failure mechanisms of dry-processed thick cathodes in sulfide solid-state batteries: a mechanistic investigation | 건식 후막 양극의 열화는 입자 간 접촉이 아니라 양극 계면의 화학분해와 전하이동 저항 증가에서 온다. |
