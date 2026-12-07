# 화학-기계 열화와 계면

전극 미세구조 · 공정 · 장 `dem-degrade` · 논문 49편 · 읽기 카드 49편

> 균열, 박리, 응력에 따른 계면 저항 변화.

## 장 서문 — 사이클 열화는 입계 균열과 계면 화학이 함께 만든다

*읽기 카드 48편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-06 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

전고체 복합양극이 사이클 중 용량을 잃는 경로는 세 갈래로 모인다. 첫째는 활물질 2차입자의 입계 균열, 둘째는 활물질과 고체전해질 사이의 접촉 손실, 셋째는 계면의 화학 분해다. [근거: Parks et al. 2023 (`intergranular_cracking_nmc811_jmca2023`); Wheatcroft et al. 2023 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem`); Shi et al. 2020 (`shi2020_assb_cathode_contact_loss_fib_sem_tomography`); Koerver et al. 2017 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`); Jung et al. 2019 (`jung2019_cathode_electrolyte_chemical_reaction_sulfide_assb`); Yun et al. 2023 (`yun2023_deciphering_degradation_halide_vs_sulfide`)]

입자 강도, 균열 위치, 접촉 손실의 크기는 측정과 모델로 꽤 정해졌다. 그러나 한 셀의 저항 증가를 기계 몫과 화학 몫으로 나눈 연구는 아직 없다. [근거: Dang et al. 2019 (`dang2019_nmc111_secondary_particle_flat_punch_fracture_strength`); Heenan et al. 2020 (`heenan2020_nmc811_calendering_defects_cycling_cracking_multiscale_xct`); Bucci et al. 2018 (`bucci2018_mechanical_instability_interface_delamination`); Gandla et al. 2026 (`gandla2026_layered_cathode_degradation_diagnostics_review`); Koerver et al. 2017 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`)]

압력은 잃은 접촉을 되찾는 수단이면서 활물질 응력을 키우는 원인이기도 하다. 그래서 제조압인지 작동압인지를 가려 읽어야 한다. [근거: Shi et al. 2020 (`shi2020_assb_cathode_contact_loss_fib_sem_tomography`); Ben Hadj Ali et al. 2026 (`benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode`); Park et al. 2026 (`park2026_thiolene_sbr_binder_assb`); Kang et al. 2023 (`kim2023_chemomech_failure_highstrain_anode`)]

### 입자는 어디서 깨지나

NMC 2차입자의 강도는 측정 기하와 전기화학 이력에 따라 크게 달라진다. Wheatcroft et al. 2023은 pristine NMC811 강도를 평판에서 207 ± 49 MPa, 원뿔팁에서 67 ± 21 MPa로 적었다. 같은 논문에서 4.3 V까지 충전한 입자는 11 ± 4 MPa에서 깨졌다. Dang et al. 2019의 NMC111도 첫 탈리튬화 뒤 Weibull 평균 강도가 22 MPa로 떨어졌다. 두 값은 모두 Hiramatsu·Oka 1966의 두 점하중 식에서 나왔지만 계수가 다르다. 검토 측은 두 값을 깨지는 하중으로 바꿔 견주어야 한다고 본다. [근거: Wheatcroft et al. 2023 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem`); Dang et al. 2019 (`dang2019_nmc111_secondary_particle_flat_punch_fracture_strength`); Hiramatsu · Oka 1966 (`hiramatsu1966_tensile_strength_irregular_piece_sphere_point_load`)]

균열은 제조 단계와 충전 단계 두 곳에서 생긴다. Heenan et al. 2020은 운전 전 캘린더링 시트에서 결함 없는 입자를 69.8 %로 셌다. Zhang et al. 2023은 균열 분율이 원분말의 0.12 %에서 압연 뒤 7.13 %로 커진다고 적었다. Parks et al. 2023은 충전 전에 균열이 없던 입자를 충전하자 부피가 평균 +19 % 늘었고, 그 대부분이 중심에서 시작한 입계 균열의 공극이라고 보고했다. 어느 경우든 균열은 주로 입계를 따라 난다. [근거: Heenan et al. 2020 (`heenan2020_nmc811_calendering_defects_cycling_cracking_multiscale_xct`); Zhang et al. 2023 (`zhang2023_pfib_multiscale_imaging_4d_thick_cathode`); Parks et al. 2023 (`intergranular_cracking_nmc811_jmca2023`); Sedlatschek et al. 2026 (`sedlatschek2026_nmc811_grain_boundary_strength_micro_tensile`)]

### 계면은 어떻게 벌어지나

활물질과 고체전해질 사이의 접촉은 사이클 중 줄어들고, 그 손실의 일부는 압력으로 되돌릴 수 있다. Koerver et al. 2017은 첫 충전 뒤 NCM-811 입자 둘레에서 전해질과의 경계가 벌어진 것을 보았고, 원문은 이를 충전 중 격자 수축과 연결했다. Shi et al. 2020에서 복합양극 공극률은 순환 전 2.87 vol%에서 50회 후 9.50 vol%로 늘었다. 같은 셀에 300 MPa를 다시 가하자 방전용량이 약 80 mAh g⁻¹까지 돌아왔다. 검토 측은 이 결과가 셀 전체의 전기화학 회복일 뿐, 양극 접촉면이 복원된 것을 본 것은 아니라고 본다. [근거: Koerver et al. 2017 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`); Shi et al. 2020 (`shi2020_assb_cathode_contact_loss_fib_sem_tomography`)]

박리가 언제 시작되고 얼마나 해로운지는 주로 모델이 답했다. Bucci et al. 2018의 해석 모델은 박리 면적이 같더라도 연속된 박리가 흩어진 박리보다 평균 FPT를 훨씬 크게 늘린다고 적었다. Lee et al. 2025는 피복률이 같아도 접촉이 몰린 경우 표면 급수축이 1,211 s에, 고르게 퍼진 경우 1,480 s에 시작된다고 계산했다. 실제 전극에서 2C 100사이클 뒤 평균 둘레 피복률은 작은 LPSCl을 쓴 쪽이 78.8%, 큰 LPSCl을 쓴 쪽이 57.2%였다. 두 결과는 접촉의 양뿐 아니라 배치도 계면을 좌우한다는 쪽을 가리킨다. 다만 실제 박리 시각은 어느 쪽도 측정하지 않았다. [근거: Bucci et al. 2018 (`bucci2018_mechanical_instability_interface_delamination`); Lee et al. 2025 (`lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model`)]

### 기계냐 화학이냐

저항을 성분별로 나눈 실험들은 대개 이온망보다 계면 쪽 저항이 크게 자란다고 보고한다. Kang et al. 2023에서 Li-In 셀의 양극 계면저항 R_int는 28.8에서 170.4 Ω·cm²로 커졌지만, 이온저항은 거의 그대로였다. Wang et al. 2026의 건식 후막 양극에서도 계면 전하이동 저항 R_ct2가 83.8에서 939.7 Ω cm²로 커졌고, 분리막 벌크 저항은 거의 변하지 않았다. 그런데 원인 해석은 두 논문이 갈린다. Kang et al. 2023은 음극 부피변화가 동적 접촉과 NCA 입계 균열을 부른다고 보았고, Wang et al. 2026은 사후 SEM에서 박리가 보이지 않았다며 계면 화학분해를 원인으로 꼽았다. 검토 측은 Wang et al. 2026에서 접촉이 안정했다는 관측이 한 사이클 안에서만 성립한다고 본다. [근거: Kang et al. 2023 (`kim2023_chemomech_failure_highstrain_anode`); Wang et al. 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`)]

화학 반응만으로도, 그리고 전해질의 종류에 따라서도 열화를 주도하는 성분이 바뀐다. Jung et al. 2019는 전위를 걸지 않고 SOC 0에 두기만 해도 40 h 뒤 베어 NCM의 입계 이온 저항이 389 Ω 늘고, LiNbO₃ 코팅 NCM은 21 Ω 느는 데 그쳤다고 적었다. Yun et al. 2023에서는 LPSCl 양극의 계면 저항과 할라이드 LIC 양극의 이온수송 저항이 각각 주로 커졌고, 원문은 LIC 쪽 원인을 가압 균열로 보았다. Kang et al. 2026은 분해가 균열을 부르고, 균열로 새로 드러난 표면이 다시 분해되는 되먹임 고리로 두 과정을 묶었다. Koerver et al. 2017은 두 몫을 따로 측정하지 않았고, Gandla et al. 2026은 한 셀의 임피던스 성장을 기계 몫과 화학 몫으로 나눈 연구가 아직 없다고 적었다. [근거: Jung et al. 2019 (`jung2019_cathode_electrolyte_chemical_reaction_sulfide_assb`); Yun et al. 2023 (`yun2023_deciphering_degradation_halide_vs_sulfide`); Kang et al. 2026 (`kang2026_intertwined_electrochemo_mechanical_sulfide_assb_review`); Koerver et al. 2017 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`); Gandla et al. 2026 (`gandla2026_layered_cathode_degradation_diagnostics_review`)]

### 압력의 두 얼굴

작동압은 계면 접촉을 지키는 대신 활물질 응력을 키운다. Taghikhani et al. 2025의 2D 모형에서는 적층압이 계면 균열을 줄였다. 검토 측이 그림에서 읽은 충전 용량은 무압일 때 150.7, 40 MPa일 때 185.7 mAh g⁻¹였다. Ben Hadj Ali et al. 2026의 한 방향 결합 3D 모델에서는 68 MPa가 반쪽 셀의 팽창을 줄이는 대신 AM 평균 응력을 키웠다. Kang et al. 2023과 Kang et al. 2025는 사이클 중 확산 유발 응력이 GPa급이어서 수백 MPa 수준의 압력보다 훨씬 크다고 보았다. 검토 측은 이 결론을 사이클 중 균열에만 한정해 읽는다. [근거: Taghikhani et al. 2025 (`taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode`); Ben Hadj Ali et al. 2026 (`benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode`); Kang et al. 2023 (`kim2023_chemomech_failure_highstrain_anode`); Kang et al. 2025 (`kang2025_toughened_bimodal_nca_lzo`)]

제조압과 낮은 작동압은 서로 다른 축으로 읽어야 한다. So et al. 2021의 연성 입자 DEM에서는 제조압이 높을수록 Si 팽창에 따른 SE 균열과 영구 전도도 감소가 작았다. Alabdali et al.의 DEM은 등방 저압 압밀이 단축 고압 압밀과 비슷한 전도도를 내면서도 입자 응력을 크게 낮춘다고 적었다. Park et al. 2026에서는 0.3 MPa로 작동할 때 가교 SBR 바인더가 접착 강화형보다 용량과 수명을 더 개선했다. Jun et al. 2026의 전도성 바인더도 5 MPa에서는 PVDF를 앞섰지만, 70 MPa에서는 순위가 뒤집혔다. [근거: So, Inoue, Hirate, Nunoshita, Ishikawa, Tsuge 2021 (`so2021_dem_fabrication_degradation_ductile_particles`); Alabdali et al. (`dem_mechanical_stresses_ssb_electrode_cycling`); Park et al. 2026 (`park2026_thiolene_sbr_binder_assb`); Jun et al. 2026 (`jun2026_ppma_econductive_binder_si_lowpressure_assb`)]

### 물성값은 척도를 탄다

고체전해질의 영률과 파괴 물성은 측정 척도에 따라 크게 달라진다. Song et al. 2025가 다공 Li₆PS₅Cl 펠릿을 mm 크기 시편으로 잰 영률은 4.7 ± 1.1 GPa로, 같은 재료의 나노압입 문헌값 28.0 GPa보다 훨씬 낮았다. Xie et al. 2024의 DFT는 Li₆PS₅Cl의 입계 분리 일이 bulk 벽개 에너지보다 낮을 수 있다고 보았다. 다만 이 논문의 파괴 인성은 문헌 탄성값과 가정을 넣어 얻은 파생값이다. 검토 측은 Li et al. 2026의 총설이 4.7 GPa를 치밀체 값들과 부류 표시 없이 한 표에 섞었다고 본다. [근거: Song et al. 2025 (`song2025_porous_argyrodite_modulus_fracture_toughness`); Xie et al. 2024 (`xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes`); Li et al. 2026 (`li2026_electrochemomechanical_coupling_asslmb_review`)]

모델이 입력하는 파괴에너지는 같은 뿌리에서 나온 경우가 많다. Bucci et al. 2017은 팽창 7.5 % 미만과 SE 파괴에너지 4 J/m² 이상을 함께 만족하면 균열이 억제된다고 적었는데, 이 모델의 G_c 추정은 glassy Li₂S-P₂S₅ 값에서 환산한 것이다. 검토 측은 Taghikhani et al. 2025가 쓴 LPSC G_c 2.785 J m⁻²도 Li₂S–P₂S₅ 유리의 파괴 인성에서 온 값이라고 본다. 활물질 쪽 사정도 비슷하다. Stallard et al. 2022의 다결정 NMC333 K_IC 0.05–0.3 MPa·m^½은 결함 크기를 결정립의 절반으로 가정해 강도에서 거꾸로 계산한 범위다. [근거: Bucci et al. 2017 (`bucci2017_chemomech_failure_assb_cycling_czm`); Taghikhani et al. 2025 (`taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode`); Stallard et al. 2022 (`stallard2022_cathode_mechanical_properties_review`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| NMC811 pristine 평판 명목강도 | 207 ± 49 MPa | Wheatcroft et al. 2023 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem`) |
| NMC111 pristine Weibull 평균 강도 | 188 MPa | Dang et al. 2019 (`dang2019_nmc111_secondary_particle_flat_punch_fracture_strength`) |
| NMC811 입계 특성강도, 미세인장 | 745 MPa | Sedlatschek et al. 2026 (`sedlatschek2026_nmc811_grain_boundary_strength_micro_tensile`) |
| NMC811 충전 뒤 2차입자 부피 증가 | +19 % | Parks et al. 2023 (`intergranular_cracking_nmc811_jmca2023`) |
| 복합양극 공극률, 순환 전·10회·50회 | 2.87 / 3.23 / 9.50 vol% | Shi et al. 2020 (`shi2020_assb_cathode_contact_loss_fib_sem_tomography`) |
| 건식 후막 양극 R_ct2, 50 사이클 | 939.7 Ω cm² | Wang et al. 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`) |
| 다공 Li₆PS₅Cl 펠릿 벌크 영률 | 4.7 ± 1.1 GPa | Song et al. 2025 (`song2025_porous_argyrodite_modulus_fracture_toughness`) |
| SE 균열 방지 AM 팽창 임계(모델) | ΔV ≤ 7.5 % | Bucci et al. 2017 (`bucci2017_chemomech_failure_assb_cycling_czm`) |

### 아직 열린 문제

- 셀 저항 증가 가운데 접촉 손실과 계면 분해가 각각 얼마를 차지하는지는 아직 나뉘지 않았다. Kang et al. 2023은 입계 균열과 동적 접촉을, Wang et al. 2026은 화학분해를 원인으로 꼽아 해석이 갈린다. [근거: Gandla et al. 2026 (`gandla2026_layered_cathode_degradation_diagnostics_review`); Koerver et al. 2017 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`); Kang et al. 2023 (`kim2023_chemomech_failure_highstrain_anode`); Wang et al. 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`)]
- 고체전해질이 무를수록 유리한지를 두고 모델들이 엇갈린다. Bucci et al. 2017은 compliant SE가 사이클 중 더 잘 깨진다고 보았다. Bucci et al. 2018은 무른 SE가 박리 개시를 늦추지만 핵생성 뒤 전파는 불안정하게 만든다고 적었다. 반면 Li et al. 2026이 정리한 Farzanian 모형은 E < 20 GPa인 황화물이 결함을 억제한다고 보았다. [근거: Bucci et al. 2017 (`bucci2017_chemomech_failure_assb_cycling_czm`); Bucci et al. 2018 (`bucci2018_mechanical_instability_interface_delamination`); Li et al. 2026 (`li2026_electrochemomechanical_coupling_asslmb_review`)]
- 응력이 전기화학에 미치는 크기는 모델마다 자릿수가 다르다. Sun et al. 2026의 2D 모형은 기계 과전압이 방전 상태에서 ≈ −100 mV에 이른다고 적었다. Ben Hadj Ali et al. 2026의 3D 양방향 결합 모델에서 검토 측이 읽은 평균 과전압 차는 약 2.3 mV다. 검토 측은 두 값이 ≈50배 차이 나며, Sun et al. 2026에는 기계 결합만 끈 대조 계산이 없다고 본다. [근거: Sun et al. 2026 (`sun2026_ssb_interface_electromechanical_gaps_account`); Ben Hadj Ali et al. 2026 (`benhadjali2026_fully_coupled_chemomech_stress_3d_assb_cathode`)]
- 입자 강도와 균열 측정의 대부분은 액체 전해질 반쪽셀 이력을 거친 입자에서 나왔다. 고체전해질 안에서 사이클한 입자에 같은 값을 쓸 수 있는지는 확인되지 않았다. Jung et al. 2023은 ASSB에서 단결정이 다결정보다 덜 깨진다는 방향을 보였지만, 균열 정도는 정성 비교에 그친다. [근거: Dang et al. 2019 (`dang2019_nmc111_secondary_particle_flat_punch_fracture_strength`); Wheatcroft et al. 2023 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem`); Xu et al. 2017 (`xu2017_nmc532_nanoindentation_modulus_hardness_toughness`); Parks et al. 2023 (`intergranular_cracking_nmc811_jmca2023`); Jung et al. 2023 (`jung2023_single_crystal_ncm_morphology`)]

### 먼저 읽을 논문

1. Gandla et al. 2026 (`gandla2026_layered_cathode_degradation_diagnostics_review`) — 진단 신호, 기전, 완화책을 한 사슬로 엮고 기계 몫과 화학 몫이 나뉘지 않았다는 공백을 적어, 장 전체의 지도 역할을 한다.
2. Wheatcroft et al. 2023 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem`) — 입자 강도가 접촉 기하와 충전 상태에 따라 어떻게 달라지는지를 한 실험에서 보여 주고, 강도 규약 문제도 함께 드러낸다.
3. Shi et al. 2020 (`shi2020_assb_cathode_contact_loss_fib_sem_tomography`) — 공극 증가, 접촉 손실 면적, 재가압 회복을 한 계에서 측정해 접촉 손실 논의의 실험 기준점이 된다.
4. Kang et al. 2023 (`kim2023_chemomech_failure_highstrain_anode`) — 음극만 바꾼 비교와 TLM 저항 분해로 기계 응력과 계면 열화가 얽히는 방식을 보여 준다.
5. Bucci et al. 2018 (`bucci2018_mechanical_instability_interface_delamination`) — 박리 개시 임계와 박리 배치의 효과를 해석식 설계맵으로 정리해, 뒤의 계산 논문들을 읽을 틀을 준다.

## 이 장의 논문 (49편)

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
| `li2026_electrochemomechanical_coupling_asslmb_review` | Li et al. 2026 | Electro-Chemo-Mechanical Coupling in All-Solid-State Lithium Metal Batteries: From Stress Generation to Failure Mitigation | 전고체 리튬금속전지의 응력 출처, 전기화학 영향, 파괴 양식, 측정법, 완화 전략을 축척별로 묶은 총설이다. |
| `park2026_thiolene_sbr_binder_assb` | Park et al. 2026 | Multi‐Faceted Binder Enhancement via Slurry‐Applicable Thiol‐Ene Click Chemistry for Low‐Pressure‐Operable All‐Solid‐State Batteries | 0.3 MPa 작동에서 thiol-ene로 가교한 SBR 바인더가 접착 강화형보다 용량과 수명을 크게 개선했다. |
| `rosner2026_sulfide_se_dry_film_electrochemical_stability` | Rosner et al. 2026 | Analysis of the Electrochemical Stability of Sulfide Solid Electrolyte Dry Films for Improved Dry‐Processed Solid‐State Batteries | 바인더 함량이 같은 Li₆PS₅Cl 분리막은 접기를 늘리자 인장강도가 높아진 대신 저전위에서 전자 누설과 리튬 소모가 커졌다. |
| `sedlatschek2026_nmc811_grain_boundary_strength_micro_tensile` | Sedlatschek et al. 2026 | Characterization of the grain boundary strength of polycrystalline NMC811 using in situ micro tensile tests | 다결정 NMC811 2차입자 안에서 깎은 미세인장 시편으로 입계 강도와 인장 영률을 처음 쟀고, 파괴는 입계를 따른 취성이었다. |
| `sun2026_ssb_interface_electromechanical_gaps_account` | Sun et al. 2026 | Critical Gaps in Understanding Solid-State Battery Interfaces from an Electromechanical Perspective | 고체 계면의 국소 응력이 평형 전위와 반응 속도를 바꾸므로 전기화학 이론에 응력을 넣자는 요약이며, 응력 귀속은 분리 검증되지 않았다. |
| `tabakovic2026_mechanical_stress_eis_ica_drt_dfn` | Tabakovic 2026 | Impact of Mechanical Stress on Electrochemical Impedance Spectra and Incremental Capacity of the Lithium-Ion Battery | 응력 결합 DFN 시뮬레이션에서 정수압은 ICA 피크를 저전압 쪽으로 평행 이동시키고, EIS 변화의 부호를 SoC에 따라 바꾼다. |
| `vanpeene2026_4d_nano_holotomography_dvc_graphite_silicon_chemomechanics` | Vanpeene et al. 2026 | Four-dimensional X-ray nano-holotomography reveals multiscale chemomechanics in composite graphite–silicon battery electrodes | 첫 화성 사이클에서 흑연–Si 음극은 두께 방향으로 크게 부푼다. 입자의 활성은 깊이보다 빠른 기공 경로와의 거리가 더 강하게 가른다. |
| `wang2026_dryprocess_thick_cathode_failure_ncm94` | Wang et al. 2026 | Failure mechanisms of dry-processed thick cathodes in sulfide solid-state batteries: a mechanistic investigation | 건식 후막 양극의 열화는 입자 간 접촉이 아니라 양극 계면의 화학분해와 전하이동 저항 증가에서 온다. |
