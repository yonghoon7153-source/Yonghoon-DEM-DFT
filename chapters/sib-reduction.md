# 전해질의 환원 · 분해 · 기체

SIB · 소듐 이온전지 · 장 `sib-reduction` · 논문 21편 · 읽기 카드 21편

> 용매와 첨가제(EC · PC · FEC)가 환원되는 전위와 순서, 분해 경로와 장벽, 그때 나오는 기체, 그 계산에 쓰는 범함수 · 용매 모형의 정확도.

## 장 서문 — 소듐 계산에서는 FEC가 먼저 환원되고 용매와 염의 차례는 엇갈린다

*읽기 카드 21편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-31*

소듐 이온전지를 처음 충전하면 전해질이 하드카본 같은 음극에서 전자를 받아 깨지고, 그 산물이 전극을 덮는 막인 고체 전해질 계면(SEI)이 된다. [근거: Kumar et al. 2016 (`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`); Hankins et al. 2024 (`hankins2024_kmc_sei_growth_na_reaction_network`)]

논문들이 묻는 것은 용매인 에틸렌 카보네이트(EC)와 프로필렌 카보네이트(PC), 첨가제인 플루오로에틸렌 카보네이트(FEC), 염인 NaPF₆ 가운데 무엇이 먼저 환원되고 무엇을 남기느냐다. [근거: Kumar et al. 2016 (`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`); Purushotham et al. 2016 (`purushotham2016_fec_dfec_pc_reduction_na_smd_dft`); Hankins et al. 2026 (`hankins2026_edl_autocatalytic_naf_napf6_reduction_kmc`)]

소듐 계산은 FEC가 용매보다 쉽게 전자를 받아 NaF를 남긴다는 데까지는 대체로 일치하지만, EC와 PC의 앞뒤, 염의 환원, 고리가 열리는 장벽의 크기에서는 논문마다 갈린다. [근거: Kumar et al. 2016 (`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`); Purushotham et al. 2016 (`purushotham2016_fec_dfec_pc_reduction_na_smd_dft`); Liu et al. 2017 (`liu2017_ec_pc_vc_es_ps_fec_reduction_na_dft`); Hankins et al. 2024 (`hankins2024_kmc_sei_growth_na_reaction_network`); Alam et al. 2025 (`alam2025_redox_potential_configuration_ensemble_qmmm_electrolyte`); Hankins et al. 2026 (`hankins2026_edl_autocatalytic_naf_napf6_reduction_kmc`)]

### 무엇이 먼저 환원되나

FEC가 용매인 EC나 PC보다 쉽게 전자를 받는다는 데는 계산이 대체로 일치한다. Na⁺ 하나에 분자 하나를 붙여 밀도범함수 이론(DFT)으로 계산한 Kumar 2016에서, 전자가 카보닐(C=O)에 앉은 상태의 환원 자유 에너지는 FEC가 −58.47, EC가 −51.61 kcal/mol로 FEC가 전자를 더 쉽게 받는다. Na⁺를 붙인 Purushotham 2016에서도 검토 측이 표에서 셈하면 FEC의 환원 전위가 PC보다 0.17 V 높아, 전위를 낮추어 갈 때 먼저 환원되는 쪽이다. 리튬 전해질의 Delp 2016에서는 계산과 실험이 모두 FEC를 EC 앞에 놓았다. 다만 리튬 전해질을 계산한 Okuno 2016은 이온 없는 FEC와 Li⁺가 붙은 EC가 전자를 받아 안정해지는 정도가 거의 같아, FEC가 늘 먼저 환원되지는 않는다고 적었다. [근거: Kumar et al. 2016 (`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`); Purushotham et al. 2016 (`purushotham2016_fec_dfec_pc_reduction_na_smd_dft`); Delp et al. 2016 (`delp2016_reduction_oxidation_stability_electrolytes_additives_cv_qc`); Okuno et al. 2016 (`okuno2016_fec_reductive_decomposition_lif_glue_dft`)]

환원 전위는 반응물과 산물의 자유 에너지 차로 정해지므로(Peljo · Girault 2018), 어디까지를 산물로 세느냐에 따라 차례가 바뀐다. 검토 측은 Na⁺를 붙인 Kumar 2016에서도 고리가 갓 열린 상태까지 재면 EC의 자유 에너지가 FEC보다 낮아져 차례가 뒤집힌다고 지적한다. Na⁺를 붙인 Liu 2017은 유기 이합체를 만드는 전자 하나의 환원을 첨가제 비닐렌 카보네이트(VC), PC, EC 차례로, Na₂CO₃를 만드는 전자 둘의 환원을 그 반대로 적었다. EC와 PC는 차이부터 작아, 이온 없이 계산한 Tasaki 2005에서 0.022 eV에 그치고 소듐 전해질을 계산한 Alam 2025에서도 검토 측이 보기에 표본 오차 안이다. 계산 방법도 차례를 바꾸어, 리튬 전해질의 Delp 2016에서 VC는 파동 함수 방법(G4MP2)으로는 EC보다 먼저, DFT로는 나중에 환원된다. [근거: Peljo · Girault 2018 (`peljo2018_homo_lumo_misconception_electrolyte_redox_window`); Kumar et al. 2016 (`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`); Liu et al. 2017 (`liu2017_ec_pc_vc_es_ps_fec_reduction_na_dft`); Tasaki 2005 (`tasaki2005_carbonate_reduction_li_edc_pdc_dft_md`); Alam et al. 2025 (`alam2025_redox_potential_configuration_ensemble_qmmm_electrolyte`); Delp et al. 2016 (`delp2016_reduction_oxidation_stability_electrolytes_additives_cv_qc`)]

### FEC와 VC는 왜 다른가

소듐 전지를 다룬 Kumar 2016, Purushotham 2016, Liu 2017의 계산에서 FEC는 모두 전자를 받아 깨지며 NaF를 남긴다. Na⁺가 붙은 용매 EC는 다르게 깨져, 고리의 알킬(CH₂) 쪽 C–O가 열리면 Na₂CO₃와 에틸렌(C₂H₄)이, 카보닐 쪽이 열리면 CO가 나온다(Hankins 2024). Purushotham 2016에서 고리를 여는 첫 장벽은 FEC 7.050, PC 11.696, 불소가 하나 더 붙은 DFEC 15.125 kcal/mol이다. 원문은 이 빠른 분해와 NaF를 소듐 전지에서 FEC만 효과가 있는 까닭으로 들었지만, 검토 측은 끊는 결합이 분자마다 달라 장벽의 순서에 유보를 둔다. 리튬 전해질의 Okuno 2016에서는 장벽이 이온의 자리에 달려 있어, Li⁺가 고리 산소 곁에 있을 때는 약 1.8 kcal/mol을 넘으면 F⁻가 나오지만, 카보닐 산소에 있을 때는 에너지가 오르기만 한다. [근거: Kumar et al. 2016 (`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`); Purushotham et al. 2016 (`purushotham2016_fec_dfec_pc_reduction_na_smd_dft`); Liu et al. 2017 (`liu2017_ec_pc_vc_es_ps_fec_reduction_na_dft`); Hankins et al. 2024 (`hankins2024_kmc_sei_growth_na_reaction_network`); Okuno et al. 2016 (`okuno2016_fec_reductive_decomposition_lif_glue_dft`)]

VC도 Kumar 2016의 Na⁺ 계산에서는 EC보다 전자를 쉽게 받지만, 소듐 전지에는 해로웠다. Li et al. 2025가 하드카본 소듐 반쪽 셀에 VC를 2 wt% 넣자 용량이 320.2에서 84.6 mAh/g로 줄었고, 리튬 반쪽 셀에서는 거의 영향이 없었다. 원문은 Na⁺ 곁의 VC가 CO를 내놓고 남긴 산물이 SEI에서 Na⁺를 붙잡는다고 설명했고, Liu 2017은 VC가 무기물보다 유기물을 잘 만드는 것이 까닭일 수 있다고 적었다. 그러나 유기물이 늘 나쁜지는 분명하지 않다. Bouibes 2018의 소듐 전해질 모의는 PC 라디칼 둘이 붙은 유기 이합체가 가장 많은 FEC 1 vol %의 막을 가장 안정하다고 보았고, 검토 측은 그 근거가 약하다고 본다. [근거: Kumar et al. 2016 (`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`); Li et al. 2025 (`li2025_additive_effectiveness_electrostatic_potential_vc_reduction_sib`); Liu et al. 2017 (`liu2017_ec_pc_vc_es_ps_fec_reduction_na_dft`); Bouibes et al. 2018 (`bouibes2018_fec_concentration_sei_film_red_moon_na`)]

### 염 NaPF₆도 깨지나

염에서 NaF가 나오는지는 같은 연구진의 두 논문이 반대로 적었다. 둘 다 DFT 계산을 바탕으로 짠 반응 목록을 넣고, 하드카본의 첫 충전에서 막이 자라는 과정을 속도에 비례하는 확률로 흉내 낸 동역학 몬테카를로(kMC) 모의다. Hankins 2024에서는 NaPF₆가 분해되지 않아 막이 거의 Na₂CO₃였고, Hankins 2026에서는 안쪽이 Na₂CO₃, 바깥쪽이 NaF인 두 층이 나왔다. 염이 첫 전자를 받는 단계의 전위는 앞 논문이 Na/Na⁺ 기준 −1.649 V였고, 뒤 논문은 Na⁺를 함께 받는 다른 반응을 골라 −0.36 V로 높였다. 검토 측은 두 결과가 모두 입력한 값에 달려 있지만, NaPF₆가 전자 둘을 받아 PF₃와 NaF로 깨지는 길 자체는 남는다고 본다. [근거: Hankins et al. 2024 (`hankins2024_kmc_sei_growth_na_reaction_network`); Hankins et al. 2026 (`hankins2026_edl_autocatalytic_naf_napf6_reduction_kmc`)]

리튬 쪽 계산에서 PF₆⁻는 양이온과 짝을 지으면 환원되기 쉬워진다. 리튬 전해질을 계산한 Wu 2023에서 PF₆⁻의 환원 전위는 홀로 있으면 Li⁺/Li⁰ 기준 −0.65 V이고, LiPF₆가 되면 1.08 V다. Delp 2016도 LiPF₆ 이온쌍 둘이 붙은 덩어리의 계산값이 Li/Li⁺ 기준 1.61 V로 잰 값 약 1.7 V와 맞는다고 적었고, 두 값은 모두 EC보다 높다. 소듐 전해질의 Alam 2025는 용매가 PF₆⁻보다 전자를 쉽게 받는다고 계산했지만, 전자를 받은 뒤 구조를 다시 최적화하지 않은 값이다. 같은 연구의 리튬 전해질에서는 구조를 최적화하자 PF₆⁻가 F⁻를 잃으며 전자를 받기가 훨씬 쉬워졌고, 검토 측은 그래서 구조를 고정한 값만 보고 NaPF₆를 환원 후보에서 빼면 안 된다고 본다. [근거: Wu et al. 2023 (`wu2023_edl_multicomponent_electrolyte_reduction_sei_li`); Delp et al. 2016 (`delp2016_reduction_oxidation_stability_electrolytes_additives_cv_qc`); Alam et al. 2025 (`alam2025_redox_potential_configuration_ensemble_qmmm_electrolyte`)]

### 기체는 무엇을 말하나

하드카본에서 EC가 깨질 때 소듐 셀과 리튬 셀은 같은 기체를 낸다. EC만 용매로 쓴 Rapp · Gasteiger 2026에서 두 셀은 모두 C₂H₄, CO, H₂를 냈고, C₂H₄가 CO보다 많았다. C₂H₄와 CO가 나오기 시작한 셀 전압은 소듐 셀이 Na 금속 대비 ∼0.5 V, 리튬 셀이 Li 금속 대비 ∼0.8 V다. 원문은 이 차를 두 금속의 표준 전위 차로 읽어 속도를 정하는 단계가 양이온에 의존하지 않음을 시사한다고 적었고, 검토 측은 기준 전극이 없어 이 해석이 0.1 V까지만 받쳐진다고 본다. 반대로 Kumar 2016은 고리 열림 장벽을 리튬 쪽 문헌값과 견주어 Na⁺에 붙은 EC가 더 쉽게 분해된다고 적었지만, 검토 측은 전자의 상태와 전위 눈금을 맞추면 그 근거가 약해진다고 본다. [근거: Rapp · Gasteiger 2026 (`rapp2026_hard_carbon_gassing_lithiation_sodiation_oems`); Kumar et al. 2016 (`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`)]

기체만으로는 막에 무엇이 남았는지 정하지 못한다. Sharma 2026의 소듐 반쪽 셀에서 EC와 다이메틸 카보네이트(DMC)를 섞은 전해질은 에터 용매 diglyme보다 C₂H₄를 훨씬 많이 냈다. 그러나 검토 측이 셈하면 이 C₂H₄가 설명하는 전하는 첫 사이클 비가역 전하의 1.5 %에 그친다. CO를 Rapp · Gasteiger 2026은 EC에서, Sharma 2026은 DMC에서 온 것으로 보아 출처도 엇갈린다. PC의 기체를 잰 것은 이 장의 카드 가운데 Stottmeister 2024 하나이고, 소듐 금속을 NaClO₄/PC에 1 주 담근 셀에서 프로펜과 CO, 아주 약한 프로필렌 옥사이드(PO) 신호가 나왔다. [근거: Sharma et al. 2026 (`sharma2026_realtime_gas_evolution_sei_chip_ec_ms_sib`); Rapp · Gasteiger 2026 (`rapp2026_hard_carbon_gassing_lithiation_sodiation_oems`); Stottmeister et al. 2024 (`stottmeister2024_propylene_oxide_formation_alkali_metal_gas`)]

### 계산값은 얼마나 맞나

전자 하나를 받은 분자의 고리가 열리는 장벽은 같은 Na⁺ 덩어리에서도 논문마다 크게 다르다. EC의 장벽은 Kumar 2016에서 4.50, Hankins 2024에서 14.25 kcal/mol이고, VC의 장벽은 Kumar 2016에서 1.13, Liu 2017에서 15.65 kcal/mol이다. 세 논문은 DFT의 어림식인 범함수가 서로 다르고, Liu 2017의 값은 용매를 넣지 않은 기체의 것이다. 전자가 용매에 앉았는지도 분명하지 않다. Kumar 2016의 EC 장벽은 전자가 EC가 아니라 Na에 앉은 상태에서 잰 것이고, 검토 측은 Liu 2017의 EC와 VC도 그런 상태로 읽는다. [근거: Kumar et al. 2016 (`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`); Hankins et al. 2024 (`hankins2024_kmc_sei_growth_na_reaction_network`); Liu et al. 2017 (`liu2017_ec_pc_vc_es_ps_fec_reduction_na_dft`)]

범함수만 바꾸어도 장벽은 크게 흩어진다. Debnath 2023이 리튬 덩어리 Li⁺–EC의 고리 열림을 범함수 열일곱으로 계산하자 3.01–17.15 kcal/mol이 나왔고, 기준으로 삼은 정밀한 파동 함수 방법 CCSD(T)의 값은 12.84 kcal/mol이었다. 이중 혼성(double hybrid) 범함수는 Debnath 2023에서 가장 좋은 무리에 들었지만, 이온 없는 용매의 산화·환원 전위를 견준 Zhang 2022에서는 혼성 범함수보다 덜 맞았다. 용매를 넣는 법도 값을 움직여, 이온 없는 EC 덩어리를 계산한 Eilmes 2022에서 환원 전위를 어림하는 두 값(전자 친화도와 가장 낮은 빈 궤도 LUMO의 에너지)은 진공에서 약 1 eV 벌어졌다. 둘레를 유전율로 나타낸 연속 용매로 감싸야 두 값이 가까워졌다. [근거: Debnath et al. 2023 (`debnath2023_ccsdt_li_ec_decomposition_reaction_energy_functional_benchmark`); Zhang et al. 2022 (`zhang2022_redox20_li_battery_solvent_redox_potential_functional_benchmark`); Eilmes et al. 2022 (`eilmes2022_explicit_hybrid_solvent_ec_reduction_potential`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Na⁺ 곁 FEC와 PC의 환원 전위 차(검토 측 셈) | +0.17 V | Purushotham et al. 2016 (`purushotham2016_fec_dfec_pc_reduction_na_smd_dft`) |
| NaPF₆ 첫 전자 전위, Na/Na⁺ 기준 | −1.649 V | Hankins et al. 2024 (`hankins2024_kmc_sei_growth_na_reaction_network`) |
| NaPF₆+Na⁺ 첫 전자 전위, Na/Na⁺ 기준 | −0.36 V | Hankins et al. 2026 (`hankins2026_edl_autocatalytic_naf_napf6_reduction_kmc`) |
| C₂H₄·CO 시작 셀 전압, 소듐(Na 금속 대비) | ∼0.5 V | Rapp · Gasteiger 2026 (`rapp2026_hard_carbon_gassing_lithiation_sodiation_oems`) |
| C₂H₄·CO 시작 셀 전압, 리튬(Li 금속 대비) | ∼0.8 V | Rapp · Gasteiger 2026 (`rapp2026_hard_carbon_gassing_lithiation_sodiation_oems`) |
| Na⁺–EC 고리 열림 장벽, B3PW91 | 4.50 kcal/mol | Kumar et al. 2016 (`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`) |
| Na⁺–EC 열림 장벽, M06-2X(kcal/mol) | 14.25 | Hankins et al. 2024 (`hankins2024_kmc_sei_growth_na_reaction_network`) |
| Li⁺–EC 고리 열림 장벽, 범함수 열일곱 | 3.01–17.15 kcal/mol | Debnath et al. 2023 (`debnath2023_ccsdt_li_ec_decomposition_reaction_energy_functional_benchmark`) |

### 아직 열린 문제

- 소듐 전해질에서 용매가 환원되기 시작하는 전위를 따로 잰 값이 이 장의 카드 가운데 없다. Moshkovich 2001은 PC의 환원을 리튬, 소듐, 포타슘 염을 묶어 Ag 줄 기준 −1.5 V 아래라고만 적고 이온마다의 개시는 주지 않았다. Rapp · Gasteiger 2026과 Sharma 2026의 전압은 기준 전극이 없는 셀 전압이다. 그래서 리튬 전해질의 Delp 2016처럼 계산한 전위를 잰 전위와 맞대는 일이 소듐에서는 비어 있다. [근거: Moshkovich et al. 2001 (`moshkovich2001_li_na_k_salt_pc_reduction_window_gold_eqcm_ftir`); Rapp · Gasteiger 2026 (`rapp2026_hard_carbon_gassing_lithiation_sodiation_oems`); Sharma et al. 2026 (`sharma2026_realtime_gas_evolution_sei_chip_ec_ms_sib`); Delp et al. 2016 (`delp2016_reduction_oxidation_stability_electrolytes_additives_cv_qc`)]
- Na⁺가 붙은 용매의 DFT 값을 더 정밀한 파동 함수 계산과 맞대 본 자료도 이 장의 카드 가운데 없다. Debnath 2023의 기준은 Li⁺가 붙은 용매, Zhang 2022의 기준은 이온 없는 용매의 것이고, 검토 측은 그 오차를 Na⁺로 옮길 수 없다고 본다. 우리 계산은 Na⁺와 용매 하나로 된 덩어리 몇 단계를 정밀한 파동 함수 방법인 DLPNO-CCSD(T)로 직접 맞대 볼 계획이며, 계산값은 아직 없다. [근거: Debnath et al. 2023 (`debnath2023_ccsdt_li_ec_decomposition_reaction_energy_functional_benchmark`); Zhang et al. 2022 (`zhang2022_redox20_li_battery_solvent_redox_potential_functional_benchmark`); Kumar et al. 2016 (`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`)]
- 전극이 소듐 전해질의 환원을 어떻게 바꾸는지도 가려지지 않았다. 그래핀 조각을 넣은 Kim 2026의 소듐 계산에서는 전자가 PC가 아니라 탄소에 앉았고, PC의 분해는 소듐이 하나면 에너지 오르막, 둘이면 대체로 내리막이었다. 전극 앞에 이온이 모인 전기 이중층을 넣은 Hankins 2026에는 이중층을 끈 대조 계산이 없다. 리튬 전해질을 계산한 Wu 2023에서는 전극의 음전하가 커질수록 그 앞에 Li⁺가 붙은 덩어리가 늘어 평균 환원 전위가 올랐다. [근거: Kim et al. 2026 (`kim2026_pc_reduction_defective_hard_carbon_na_dft`); Hankins et al. 2026 (`hankins2026_edl_autocatalytic_naf_napf6_reduction_kmc`); Wu et al. 2023 (`wu2023_edl_multicomponent_electrolyte_reduction_sei_li`)]
- FEC를 넣은 소듐 셀의 기체를 잰 실험이 이 장의 카드 가운데 없다. 기체를 잰 소듐 셀은 EC, EC와 DMC, diglyme, PC로 만든 전해질뿐이다. Na⁺ 곁을 계산한 Kumar 2016은 FEC가 NaF와 함께 CO₂를 내는 갈래가 CO를 내는 갈래보다 유리하다고 보았다. 리튬 전해질을 계산한 Okuno 2016은 FEC에서 CO₂가 나오면 전자 하나, CO가 나오면 전자 둘의 환원이라고 가늠했다. [근거: Rapp · Gasteiger 2026 (`rapp2026_hard_carbon_gassing_lithiation_sodiation_oems`); Sharma et al. 2026 (`sharma2026_realtime_gas_evolution_sei_chip_ec_ms_sib`); Stottmeister et al. 2024 (`stottmeister2024_propylene_oxide_formation_alkali_metal_gas`); Kumar et al. 2016 (`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`); Okuno et al. 2016 (`okuno2016_fec_reductive_decomposition_lif_glue_dft`)]

### 먼저 읽을 논문

1. Peljo · Girault 2018 (`peljo2018_homo_lumo_misconception_electrolyte_redox_window`) — 환원 전위가 분자 궤도의 높이가 아니라 반응의 자유 에너지 차라는 점을 네 쪽으로 정리해, 뒤의 계산들이 무엇을 재는지 알고 읽게 한다.
2. Kumar et al. 2016 (`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`) — EC, VC, FEC를 Na⁺ 곁에서 한 방법으로 계산해, 전자가 앉는 자리와 끊기는 결합과 산물을 한 번에 비교할 수 있다.
3. Debnath et al. 2023 (`debnath2023_ccsdt_li_ec_decomposition_reaction_energy_functional_benchmark`) — Li⁺가 붙은 EC의 계산이지만, 같은 장벽이 범함수에 따라 얼마나 흩어지는지를 보여 주어 다른 논문의 장벽을 읽는 잣대가 된다.
4. Hankins et al. 2026 (`hankins2026_edl_autocatalytic_naf_napf6_reduction_kmc`) — 염 NaPF₆가 깨지는 길을 넣으면 막의 조성이 어떻게 바뀌는지 보여 주며, 결론이 반대인 같은 연구진의 앞 논문과 이어 읽으면 뒤집힌 까닭이 드러난다.
5. Rapp · Gasteiger 2026 (`rapp2026_hard_carbon_gassing_lithiation_sodiation_oems`) — 같은 하드카본을 소듐 셀과 리튬 셀에 넣고 기체를 비교한 실험이라, 계산한 분해 길을 맞대 볼 측정값을 준다.

## 이 장의 논문 (21편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `moshkovich2001_li_na_k_salt_pc_reduction_window_gold_eqcm_ftir` | Moshkovich et al. 2001 | Investigation of the Electrochemical Windows of Aprotic Alkali Metal (Li, Na, K) Salt Solutions | PC 환원은 리튬, 소듐, 포타슘 염을 묶어 Ag 줄 기준 −1.5 V 아래로만 적혔고, 1 M 소듐은 전자 1 mol마다 남는 질량이 리튬보다 작았다. |
| `tasaki2005_carbonate_reduction_li_edc_pdc_dft_md` | Tasaki 2005 | Solvent Decompositions and Physical Properties of Decomposition Compounds in Li-Ion Battery Electrolytes Studied by DFT Calculations and Molecular Dynamics Simulations | 고리형 카보네이트는 사슬형보다 쉽게 환원되고, 에틸렌 카보네이트(EC)와 프로필렌 카보네이트(PC)는 환원 에너지가 아니라 분해물인 리튬 염의 성질에서 갈린다. |
| `delp2016_reduction_oxidation_stability_electrolytes_additives_cv_qc` | Delp et al. 2016 | Importance of Reduction and Oxidation Stability of High Voltage Electrolytes and Additives | Li⁺가 붙은 덩어리로 계산한 환원 전위는 LiPF₆와 LiDFOB에서 잰 값과 맞고, FEC는 계산과 실험 모두 EC보다 먼저 환원된다. |
| `kumar2016_ec_vc_fec_reduction_na_ion_sei_dft` | Kumar et al. 2016 | Fundamental Mechanisms of Solvent Decomposition Involved in Solid-Electrolyte Interphase Formation in Sodium Ion Batteries | 연속 용매 계산에서 Na⁺에 붙은 분자가 전자를 받는 자유 에너지는 FEC, VC, EC 순으로 낮고, EC의 고리는 4.50 kcal/mol 장벽으로 열린다. |
| `okuno2016_fec_reductive_decomposition_lif_glue_dft` | Okuno et al. 2016 | Decomposition of the fluoroethylene carbonate additive and the glue effect of lithium fluoride products for the solid electrolyte interphase: an ab initio study | 리튬 전해질에서 전자 하나를 받은 FEC는 카보닐 쪽 C–O와 C–F가 함께 끊겨 F⁻를 내고, Li⁺가 고리 산소 곁이면 장벽은 약 1.8 kcal/mol이다. |
| `purushotham2016_fec_dfec_pc_reduction_na_smd_dft` | Purushotham et al. 2016 | Additive effect of fluoroethylene and difluoroethylene carbonates for the solid electrolyte interphase film formation in sodium-ion batteries: a quantum chemical study | 소듐 이온 하나가 붙은 분자가 전자를 받으면 FEC는 PC보다 낮은 장벽으로, DFEC는 더 높은 장벽으로 고리가 열린다. |
| `liu2017_ec_pc_vc_es_ps_fec_reduction_na_dft` | Liu et al. 2017 | Density Functional Theory Research into the Reduction Mechanism for the Solvent/Additive in a Sodium‐Ion Battery | B3LYP 계산에서 EC, PC, VC는 Na₂CO₃를, FEC는 NaF를 내지만 ES와 PS는 고리가 쉽게 열려도 Na₂SO₃까지 가기 어렵다. |
| `bouibes2018_fec_concentration_sei_film_red_moon_na` | Bouibes et al. 2018 | Concentration Effect of Fluoroethylene Carbonate on the Formation of Solid Electrolyte Interphase Layer in Sodium-Ion Batteries | 미리 넣은 다섯 반응만 일어나는 소듐 전해질 모의에서 유기 이합체는 FEC 1 vol %에서 가장 많고, 더 넣으면 줄면서 NaF가 는다. |
| `peljo2018_homo_lumo_misconception_electrolyte_redox_window` | Peljo · Girault 2018 | Electrochemical potential window of battery electrolytes: the HOMO–LUMO misconception | 산화·환원 전위는 반응물과 산물의 자유 에너지 차로 정해지므로, 분자 하나의 HOMO와 LUMO 간격은 전해질의 전위 창이 아니다. |
| `eilmes2022_explicit_hybrid_solvent_ec_reduction_potential` | Eilmes et al. 2022 | Explicit and Hybrid Solvent Models for Estimates of Parameters Relevant to the Reduction Potential of Ethylene Carbonate | 연속 용매로 감싼 EC 덩어리는 −EA와 LUMO 에너지가 무한 크기 외삽에서 −1.90과 −1.94 eV로 모이지만, 진공에서는 약 1 eV 벌어진 채다. |
| `zhang2022_redox20_li_battery_solvent_redox_potential_functional_benchmark` | Zhang et al. 2022 | Accurate redox potentials for solvents in Li‐metal batteries and assessment of density functionals | 이온이 없는 용매 분자 열 개의 산화·환원 전위에서, 범함수 35개 가운데 M08-HX가 평균 오차 0.20 V로 정밀 계산값에 가장 가까웠다. |
| `debnath2023_ccsdt_li_ec_decomposition_reaction_energy_functional_benchmark` | Debnath et al. 2023 | Accurate Quantum Chemical Reaction Energies for Lithium-Mediated Electrolyte Decomposition and Evaluation of Density Functional Approximations | Li⁺–EC 분해를 CCSD(T)와 견주면 M06-2X-D3와 CAM-B3LYP-D3가 가깝고 PBE-D3와 meta-GGA는 고리 열림 장벽을 크게 낮게 본다. |
| `wu2023_edl_multicomponent_electrolyte_reduction_sei_li` | Wu et al. 2023 | Effect of the Electric Double Layer (EDL) in Multicomponent Electrolyte Reduction and Solid Electrolyte Interphase (SEI) Formation in Lithium Batteries | 카보네이트 리튬 전해질에서는 그래핀의 음전하가 커질수록 그 앞에 Li⁺가 붙은 덩어리가 늘어 이중층의 평균 환원 전위가 오른다. |
| `hankins2024_kmc_sei_growth_na_reaction_network` | Hankins et al. 2024 | Insights on SEI Growth and Properties in Na‐Ion Batteries via Physically Driven Kinetic Monte Carlo Model | 소듐 SEI는 넣어 준 반응 목록 안에서 거의 Na₂CO₃로 자라고, 두께는 용매 비보다 SEI의 전자 전도도와 충전 속도에 크게 걸린다. |
| `stottmeister2024_propylene_oxide_formation_alkali_metal_gas` | Stottmeister et al. 2024 | Unraveling Propylene Oxide Formation in Alkali Metal Batteries | 소듐 금속을 NaClO₄/PC에 1 주 담그면 프로필렌 옥사이드가 아주 약한 신호로 잡히며, NaCl 위에서 고리가 닫혀 생긴다는 경로는 아직 제안이다. |
| `alam2025_redox_potential_configuration_ensemble_qmmm_electrolyte` | Alam et al. 2025 | Predicting Electrolyte Redox Potential Trends through Long-Range Electrostatics and Configuration Ensembles: Insights from MD and QM/MM Simulations | 구조를 고정한 QM/MM 계산에서 소듐 전해질의 용매는 PF₆⁻와 BF₄⁻보다 전자를 쉽게 받고, EC와 PC의 앞뒤는 갈리지 않는다. |
| `li2025_additive_effectiveness_electrostatic_potential_vc_reduction_sib` | Li et al. 2025 | A Miss Is as Good as a Mile: Prediction of Additive Effectiveness in Sodium-Ion Batteries Based on Electrostatic Potential | 환원된 첨가제의 정전기 퍼텐셜이 Na⁺ 곁과 Li⁺ 곁에서 비슷한지로 가른 판정이 네 분자에서 셀 결과와 맞았고, 그 가운데 미리 판정한 것은 하나다. |
| `hankins2026_edl_autocatalytic_naf_napf6_reduction_kmc` | Hankins et al. 2026 | The Electrical Double Layer and Autocatalytic NaF formation in Sodium Ion Batteries | 소듐 전지에서 NaPF₆가 전자 둘을 받아 PF₃와 NaF로 깨지는 길을 SEI 성장 모형에 넣자, 안쪽은 Na₂CO₃, 바깥쪽은 NaF인 층이 나왔다. |
| `kim2026_pc_reduction_defective_hard_carbon_na_dft` | Kim et al. 2026 | First-principles study of solvation effects on propylene carbonate reduction on defective hard carbon, for advanced sodium-ion battery anodes | 소듐과 함께 그래핀 조각에 붙은 프로필렌 카보네이트(PC)의 분해는 1전자 길에서 모두 오르막이고, 2전자 길에서는 이중 빈자리만 빼고 뚜렷한 내리막이다. |
| `rapp2026_hard_carbon_gassing_lithiation_sodiation_oems` | Rapp · Gasteiger 2026 | Comparing the Gassing of Hard Carbon During Lithiation and Sodiation via a Novel Two-Compartment Online Electrochemical Mass Spectrometry Cell for Sodium-Ion Batteries | 하드카본이 내는 기체의 종류는 소듐 셀과 리튬 셀이 같고, C₂H₄와 CO의 시작 셀 전압은 소듐 쪽이 두 금속의 표준 전위 차와 비슷한 약 0.3 V만큼 낮다. |
| `sharma2026_realtime_gas_evolution_sei_chip_ec_ms_sib` | Sharma et al. 2026 | Real-time gas evolution analysis of SEI formation in sodium-ion batteries using chip based electrochemistry mass spectrometry | 소듐 반쪽 셀에서 EC:DMC는 C₂H₄를 가장 많이 냈고 diglyme은 기체를 적게 냈지만, 막이 무엇으로 되어 있는지는 기체에서 짐작한 것이다. |
