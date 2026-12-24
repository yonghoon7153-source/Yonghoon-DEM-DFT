# Zn²⁺ 용매화 · 리간드 교환

Zn 배터리 · 장 `zn-solvation` · 논문 13편 · 읽기 카드 13편

> Zn²⁺ 수화 껍질의 계산, 작용기(COO⁻ · SO₃⁻)가 물을 밀어내는 교환 에너지, 용액 · 고분자 MD.

## 장 서문 — Zn²⁺ 탈용매화 값은 물의 기준과 끝 상태에 달려 있다

*읽기 카드 13편을 엮어 쓴 글 · 항목 29개 중 29개 검증 통과 · 2026-12-24*

Zn²⁺의 수화 껍질에서 COO⁻나 SO₃⁻ 같은 작용기가 물을 밀어내는지, 그 비용을 어떻게 계산하고 비교할지가 이 장의 질문이다. 물 여섯이 팔면체로 둘러싼 껍질은 분극 역장, 양자화학 덩어리 계산, 신경망 퍼텐셜 MD가 모두 재현했다. [근거: Wu et al. 2010 (`wu2010_amoeba_polarizable_force_field_md_zn_water`); Riccardi et al. 2013 (`riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`); Cao et al. 2025 (`cao2025_zncl2_neural_network_potential_md_solvation`)]

수화된 Zn²⁺에서 물을 음전하 작용기로 바꾸는 교환은 여러 계산에서 유리하게 나왔다. 검토 측은 풀려난 물의 기준 상태와 마지막에 남는 화학종이 논문마다 달라 값끼리 견줄 수 없는 경우가 많다고 본다. [근거: Wei et al. 2022 (`wei2022_sppb_sulfonated_polyphenylene_coated_zn_anode_desolvation_zn_i2`); Li et al. 2023 (`li2023_eutectic_electrolyte_solvation_anodeless_zn`); Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`); Guo et al. 2025 (`guo2025_non_coordinating_charge_transfer_desolvation_zn_anode`); Choi et al. 2026 (`choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn`); Qu et al. 2026 (`qu2026_stepwise_desolvation_porous_carbon_zn_edlc`)]

### 모형이 껍질을 맞추나

배위수와 기하가 맞아도 Zn–O 거리나 배위 원자까지 맞는 것은 아니다. Wu et al. 2010의 AMOEBA 역장은 전하 이동 항 없이 물 여섯의 팔면체 껍질을 재현했다. 검토 측은 계산한 Zn–O 첫 봉우리 1.98 Å가 원문이 인용한 실험값 2.07 Å보다 짧다고 지적한다. Melse et al. 2023에서 NB-Merz와 NB-LiCM은 결정 구조에서 첫 껍질 밖에 있는 Glu106의 카복실기를 끌어들여 산소 배위수가 평균 1.7이었다. NB-LiHFE는 VIM-2의 첫째 자리를 96.0 % 사면체로 분류했지만 히스티딘은 모두 떨어지고 물과 수산화 이온이 그 자리를 채웠다. [근거: Wu et al. 2010 (`wu2010_amoeba_polarizable_force_field_md_zn_water`); Melse et al. 2023 (`melse2023_zn2_force_field_benchmark_binding_site_md`)]

전하를 줄이는 방식과 이온 짝의 매개변수가 이온쌍 결과를 바꾼다. Ji et al. 2026의 ZnCl₂ 역장 연구에서 전하 배율이 0.75일 때 전하만 줄인 모형에서는 접촉쌍이 거의 사라졌고, Zn–Cl 전용 σ를 쓴 모형에서는 Zn²⁺의 41.7 %가 접촉쌍을 이뤘다. 검토 측은 그림 범례에 두 모형의 물 모델이 SPC와 SPC/E로 달리 적혀 있어 이 차이를 전용 σ 하나로 돌릴 수 없다고 본다. Melse et al. 2023의 ECC-Nikitin에서도 전하 배율을 적용하는 위치만 바꾸자 Glu106의 산소 배위수가 달라졌다. 우리는 Cao et al. 2025의 신경망 MD가 얻은 용액의 Zn–O 거리 2.06 Å를 [Zn(H₂O)₆]²⁺ 이완 구조의 비교 기준으로 쓸 수 있다. [근거: Ji et al. 2026 (`ji2026_zncl2_effective_charge_scaling_force_field_md`); Melse et al. 2023 (`melse2023_zn2_force_field_benchmark_binding_site_md`); Cao et al. 2025 (`cao2025_zncl2_neural_network_potential_md_solvation`)]

### 물의 기준 상태

Zn²⁺ 수화 자유 에너지의 절대값은 바깥 물을 나타내는 연속체 모형에 민감하다. Riccardi et al. 2013에서 물 여섯 개를 붙인 같은 덩어리라도 SMD와 PCM1.17의 수화 자유 에너지 차이는 18.2 kcal/mol이었다. 반면 같은 수의 물을 붙인 두 이온의 차이를 구하면 물 덩어리 항과 농도 항이 모두 지워진다. 물 한 분자가 액체로 나올 때의 농도 보정은 +2.38 kcal/mol이다. 우리 바인더 비교에서도 전하가 같고 같은 수의 물을 내보내는 리간드끼리만 이 보정이 상쇄되므로, 단자리 결합과 킬레이트 결합을 견줄 때는 기준을 명시한다. [근거: Riccardi et al. 2013 (`riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`); Li et al. 2023 (`li2023_eutectic_electrolyte_solvation_anodeless_zn`)]

기준 상태가 적히지 않은 교환값은 정량 기준이 되지 못한다. Li et al. 2023은 트리플레이트 둘을 물로 바꾸는 교환 자유 에너지를 물 열두 분자 덩어리의 분자당 값을 기준으로 −62.4 kJ/mol로 보고했다. 검토 측은 표준 상태를 맞추지 않고 물 한 분자의 값으로만 바꾸면 −6.4 kJ/mol이 된다고 계산했고, 물이 들어가는 쪽이 유리하다는 부호는 같았다. 검토 측은 Wang et al. 2018의 혼합 착물 값 +0.7 kcal/mol도 풀려난 물의 표준 상태가 표에 없어 다른 교환 반응의 기준으로 쓸 수 없다고 본다. Ji et al. 2026의 하이드로겔 리뷰가 인용한 황산 에스터 치환 착물의 자유 에너지 감소폭 4.33 kcal/mol에도 같은 지적이 붙었다. [근거: Li et al. 2023 (`li2023_eutectic_electrolyte_solvation_anodeless_zn`); Wang et al. 2018 (`wang2018_zntfsi_litfsi_water_in_salt_solvation_zn_anode`); Ji et al. 2026 (`ji2026_hydrogel_electrolyte_multiscale_dft_md_review_zn`)]

### 물을 떼는 비용

수화된 Zn²⁺에서 물 하나를 작용기로 바꾸는 첫 교환은 음전하 작용기에서 유리하게 나왔다. Choi et al. 2026에서 물 하나를 카복실레이트로 바꾸는 교환 에너지는 −0.44 eV였고, 중성 카복실산기와 하이드록실기는 모두 ±0.1 eV 안이었다. Cao et al. 2025의 아라미드 전해질 연구에서 물 하나가 PPTA로 바뀌는 첫 교환 에너지는 −0.15 eV였다. 검토 측은 두 값 모두 열과 엔트로피를 반영한 자유 에너지가 아니라고 본다. 우리 PAA 계산은 Choi et al. 2026과 같은 정의로 값을 대조하고, PPTA와는 계산 수준이 달라 에너지 변화의 방향만 비교한다. [근거: Choi et al. 2026 (`choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn`); Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`)]

물을 모두 떼는 누적값은 마지막에 남는 화학종이 달라 서로 견줄 수 없다는 것이 검토 측의 공통된 판단이다. Wei et al. 2022의 19.1 eV는 맨 Zn²⁺로 끝나고, 2.5 eV는 –SO₃⁻를 뗄 비용이 빠진 중성 [Zn(RSO₃)₂]로 끝난다. Cao et al. 2025의 아라미드 전해질 연구에서도 7.09 eV는 맨 Zn²⁺까지, −0.66 eV는 Zn(PPTA)₄²⁺까지의 값이다. 검토 측은 Guo et al. 2025에서 물을 다 뗀 아연의 Bader 전자 수가 중성 아연에 가까워 음의 에너지에 아연의 환원이 섞였다고 해석한다. Qu et al. 2026이 단계별 합과 한꺼번에 뗀 값을 견준 것도, 검토 측은 끝점이 같으면 경로와 무관하고 다르면 다른 반응의 비용이며 전이 상태 계산이 없다고 본다. [근거: Wei et al. 2022 (`wei2022_sppb_sulfonated_polyphenylene_coated_zn_anode_desolvation_zn_i2`); Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`); Guo et al. 2025 (`guo2025_non_coordinating_charge_transfer_desolvation_zn_anode`); Qu et al. 2026 (`qu2026_stepwise_desolvation_porous_carbon_zn_edlc`)]

### 농도와 음이온

진한 용액에서는 음이온이 Zn²⁺ 첫 껍질에서 물의 자리를 차지한다. Cao et al. 2025의 신경망 MD에서 물 여섯 개만 붙은 Zn²⁺의 비율은 1.05 m의 76.36 %에서 30 m의 3.37 %로 줄었고, 30 m에서는 이웃한 Zn²⁺들이 Cl⁻를 공유해 그물을 이뤘다. Ji et al. 2026의 ZnCl₂ 역장 연구에서도 10 m에서 Zn²⁺당 물은 2.63 ± 0.03개, Cl⁻는 2.20 ± 0.02개였다. 두 연구는 방법이 다르지만 농도가 높을수록 물이 줄고 Cl⁻가 늘어난다는 경향은 같다. [근거: Cao et al. 2025 (`cao2025_zncl2_neural_network_potential_md_solvation`); Ji et al. 2026 (`ji2026_zncl2_effective_charge_scaling_force_field_md`)]

분광의 일치는 Zn²⁺ 껍질 조성을 직접 보여 주지 않는다. Wang et al. 2018에서 가장 진한 조성의 첫 껍질을 TFSI⁻ 산소가 대부분 차지한다는 결과는 상온 측정이 아니라 고온 분자 동역학에서 나왔고, 검토 측은 Zn 없는 진한 리튬염 수용액의 적외선 스펙트럼이 거의 겹친다고 짚었다. Li et al. 2023은 네 조성의 XANES가 겹친다는 점을 물 여섯 껍질이 유지되는 근거로 보았다. 검토 측이 그림에서 읽은 70SL의 완전 수화 비율은 술폴레인 전하를 그대로 쓰면 ≈ 13 %, 0.8배로 줄이면 ≈ 42 %였다. 검토 측은 이 전하를 X선 측정과 DFT에 맞춰 정했으므로 MD를 독립 검증으로 보지 않는다. [근거: Wang et al. 2018 (`wang2018_zntfsi_litfsi_water_in_salt_solvation_zn_anode`); Li et al. 2023 (`li2023_eutectic_electrolyte_solvation_anodeless_zn`)]

### 측정과 해석 사이

전하 이동 저항에서 구한 활성화 에너지는 탈용매화 장벽과 같지 않다. Cao et al. 2025의 아라미드 전해질 연구는 준고체 전해질의 29.8 kJ mol⁻¹와 액체 전해질의 60.9 kJ mol⁻¹ 차이를 PPTA가 탈용매화를 돕는 근거로 해석했다. Guo et al. 2025에서도 활성화 에너지는 맨 아연의 32.1 kJ mol⁻¹에서 NC-Nafion 코팅의 14.6 kJ mol⁻¹로 낮아졌다. 검토 측은 이 저항에 막 속 이온 이동과 전하 전달이 함께 반영된다고 본다. Li et al. 2023과 Choi et al. 2026에 대해서도 검토 측은 전하 이동 저항의 변화만으로 물을 떼는 장벽을 말할 수 없다고 지적한다. [근거: Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`); Guo et al. 2025 (`guo2025_non_coordinating_charge_transfer_desolvation_zn_anode`); Li et al. 2023 (`li2023_eutectic_electrolyte_solvation_anodeless_zn`); Choi et al. 2026 (`choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn`)]

전도도가 가장 높은 농도를 계산이 재현했는지는 확인되지 않았다. Cao et al. 2025의 신경망 MD에서 계산 전도도는 1.85 m에서 가장 높았지만 측정 전도도는 3.5 m에서 가장 높았다. 검토 측은 묽은 쪽 계산점들의 오차 막대가 겹쳐 최대 농도를 특정하기 어렵다고 본다. Ji et al. 2026의 ZnCl₂ 역장 연구는 계산한 네 농도 중 6 m에서 전도도가 가장 높았으나, 검토 측은 3 m와 6 m의 차이가 오차 안에 있어 측정 최댓값을 재현했다고 볼 수 없다고 판단했다. [근거: Cao et al. 2025 (`cao2025_zncl2_neural_network_potential_md_solvation`); Ji et al. 2026 (`ji2026_zncl2_effective_charge_scaling_force_field_md`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| AMOEBA로 계산한 물속 Zn–O 첫 봉우리 | 1.98 Å | Wu et al. 2010 (`wu2010_amoeba_polarizable_force_field_md_zn_water`) |
| Zn²⁺ 수화 자유 에너지(물 열 개, SMD) | −494.2 kcal mol⁻¹ | Riccardi et al. 2013 (`riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`) |
| 물 한 분자가 액체로 나올 때 농도 보정 | +2.38 kcal/mol | Riccardi et al. 2013 (`riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`) |
| 수화 Zn²⁺의 물·카복실레이트 교환 에너지 | −0.44 eV | Choi et al. 2026 (`choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn`) |
| 물을 PPTA로 바꾸는 단계별 교환 에너지 | −0.15 · −0.43 · −1.00 · −0.40 eV | Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`) |
| 트리플레이트 둘을 물로 바꾸는 교환(덩어리 기준) | −62.4 kJ/mol | Li et al. 2023 (`li2023_eutectic_electrolyte_solvation_anodeless_zn`) |
| 10 m ZnCl₂에서 Zn²⁺당 물 배위수 | 2.63 ± 0.03 | Ji et al. 2026 (`ji2026_zncl2_effective_charge_scaling_force_field_md`) |
| 1.85 m ZnCl₂에서 물만 붙은 Zn²⁺ 비율 | 57.7 % | Cao et al. 2025 (`cao2025_zncl2_neural_network_potential_md_solvation`) |

### 아직 열린 문제

- 물 여섯이 붙은 Zn²⁺에서 첫 물 하나를 떼는 자유 에너지는 부호조차 정해지지 않았다. 검토 측이 Riccardi et al. 2013의 공개 자료로 계산한 값은 SMD에서 −0.32 eV, PCM_UFF에서 +0.09 eV였다. 첫 껍질만 있는 모형에는 빠져나온 물이 둘째 껍질에서 맺을 수소결합이 없고, 용매 안에서 구조를 다시 최적화한 결과도 없다. [근거: Riccardi et al. 2013 (`riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`)]
- MD가 보고한 껍질 조성이 평형값인지는 대부분 확인되지 않았다. 검토 측이 어림한 Cl⁻ 체류 시간은 21–39 ns로, Ji et al. 2026의 ZnCl₂ 역장 연구에서 묽은 쪽 20 ns 궤적보다 길다. Cao et al. 2025의 신경망 MD는 Cl⁻가 껍질을 드나든 횟수를 제시하지 않았고, Wu et al. 2010도 첫 껍질 물의 실제 교환 횟수를 밝히지 않았다. 검토 측은 Wang et al. 2018에서도 평균 배위수가 일정해졌다는 사실만으로 껍질 조성이 평형에 이르렀다고 볼 수 없다고 지적했다. [근거: Ji et al. 2026 (`ji2026_zncl2_effective_charge_scaling_force_field_md`); Cao et al. 2025 (`cao2025_zncl2_neural_network_potential_md_solvation`); Wu et al. 2010 (`wu2010_amoeba_polarizable_force_field_md_zn_water`); Wang et al. 2018 (`wang2018_zntfsi_litfsi_water_in_salt_solvation_zn_anode`)]
- 물 여섯을 두른 Zn²⁺에서 물을 모두 떼는 비용은 논문마다 크게 다르게 보고됐다. Wei et al. 2022는 19.1 eV, Cao et al. 2025의 아라미드 전해질 연구는 7.09 eV, Qu et al. 2026은 한꺼번에 떼는 경로로 21.52 eV를 적었다. 검토 측은 Guo et al. 2025의 15.36 eV를 진공에 홀로 놓인 수화 이온에서 물을 모두 떼는 값으로 읽는다. 용매 모형이나 떨어진 물의 기준 상태가 명시되지 않은 경우가 있어 이 차이의 원인은 카드만으로 가릴 수 없다. [근거: Wei et al. 2022 (`wei2022_sppb_sulfonated_polyphenylene_coated_zn_anode_desolvation_zn_i2`); Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`); Qu et al. 2026 (`qu2026_stepwise_desolvation_porous_carbon_zn_edlc`); Guo et al. 2025 (`guo2025_non_coordinating_charge_transfer_desolvation_zn_anode`)]
- 고분자 카복실기가 실제로 Zn²⁺ 첫 껍질에 들어오는지, 들어오면 산소 하나로 붙는지 둘로 붙는지는 정해지지 않았다. Choi et al. 2026의 MD에서 이온화한 PAA를 넣자 첫 껍질의 물은 평균 4.3개였고 PAA 산소는 평균 0.7개였으나, 검토 측은 작용기마다 한 구조만 계산해 결합 방식의 차이를 알 수 없다고 본다. Ji et al. 2026의 하이드로겔 리뷰가 소개한 Liao 등의 MD에서는 고분자가 첫 수화 껍질 밖에 머물렀다. Melse et al. 2023에서 일부 12-6 모형이 붙지 않아야 할 카복실기까지 끌어들였으므로, 우리는 NB-LiIOD와 12-6-4 모형을 견줘 COO⁻ 배위 경향이 역장을 바꿔도 남는지 확인할 수 있다. [근거: Choi et al. 2026 (`choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn`); Ji et al. 2026 (`ji2026_hydrogel_electrolyte_multiscale_dft_md_review_zn`); Melse et al. 2023 (`melse2023_zn2_force_field_benchmark_binding_site_md`)]

### 먼저 읽을 논문

1. Riccardi et al. 2013 (`riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`) — 열역학 고리와 물의 농도 기준을 정리해, 다른 논문의 교환 에너지를 읽을 때 무엇을 확인해야 하는지 알려 준다.
2. Wu et al. 2010 (`wu2010_amoeba_polarizable_force_field_md_zn_water`) — 물 하나와 물 여섯의 결합이 왜 다른지, 역장을 Zn–O 거리로도 검증해야 하는 이유를 보여 준다.
3. Choi et al. 2026 (`choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn`) — 수화된 Zn²⁺에서 물 하나를 카복실레이트로 바꾸는 정의를 제시해 우리 PAA 계산과 같은 정의로 대조할 수 있다.
4. Wei et al. 2022 (`wei2022_sppb_sulfonated_polyphenylene_coated_zn_anode_desolvation_zn_i2`) — 끝 상태가 다른 두 탈용매화 값을 견준 사례로, 이 장 전체에 되풀이되는 검토 측 비판의 틀을 익힐 수 있다.
5. Ji et al. 2026 (`ji2026_zncl2_effective_charge_scaling_force_field_md`) — 전하 배율, 짝 매개변수, 체류 시간이 MD 껍질 조성의 해석을 어떻게 제한하는지 보여 준다.

## 이 장의 논문 (13편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `wu2010_amoeba_polarizable_force_field_md_zn_water` | Wu et al. 2010 | Polarizable Molecular Dynamics Simulation of Zn(II) in Water Using the AMOEBA Force Field | 물 하나의 분극 에너지와 전체 결합 에너지를 구분해 맞춘 역장은 별도의 전하 이동 항 없이도 Zn²⁺의 여섯 배위 수화 구조를 재현했다. |
| `riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg` | Riccardi et al. 2013 | Cluster-Continuum Calculations of Hydration Free Energies of Anions and Group 12 Divalent Cations | 두 이온에 같은 수의 물을 붙이면 물 자체의 항은 차이에서 지워지지만, Zn²⁺의 절대 수화 자유 에너지는 바깥 물의 모형에 민감하다. |
| `wang2018_zntfsi_litfsi_water_in_salt_solvation_zn_anode` | Wang et al. 2018 | Highly reversible zinc metal anode for aqueous batteries | 원문은 아연 전착·용출의 쿨롱 효율이 99.7 %를 넘은 이유를 진한 전해질에서 음이온이 Zn²⁺ 곁의 물을 대신한 데서 찾았다. |
| `wei2022_sppb_sulfonated_polyphenylene_coated_zn_anode_desolvation_zn_i2` | Wei et al. 2022 | Enhanced lifetime of the zinc–iodine batteries using hydrocarbon cation-exchange polymer-protected zinc anodes | 고분자막은 삼요오드화 이온의 이동을 줄였고, 막을 입힌 아연 대칭 전지는 >400 h 동안 단락되지 않았다. |
| `li2023_eutectic_electrolyte_solvation_anodeless_zn` | Li et al. 2023 | Enabling selective zinc-ion intercalation by a eutectic electrolyte for practical anodeless zinc batteries | 술폴레인·물 전해질에서 Zn²⁺ 삽입은 첫 방전 전하의 95 %를 설명했고, 무음극 전지는 100회 뒤 용량의 85 %를 유지했다. |
| `melse2023_zn2_force_field_benchmark_binding_site_md` | Melse et al. 2023 | Benchmarking biomolecular force field‐based Zn²⁺ for mono‐ and bimetallic ligand binding sites | 보통의 12-6 역장은 단백질 속 Zn²⁺에 배위한 히스티딘 질소를 놓치고 그 자리를 물이나 카복실 산소로 채우는 경향을 보였다. |
| `cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2` | Cao et al. 2025 | Skin-like quasi-solid-state electrolytes for spontaneous zinc-ion dehydration toward ultra-stable zinc–iodine batteries | 수화된 Zn²⁺에서 물 하나가 아라미드로 바뀌는 첫 교환의 계산 에너지는 −0.15 eV다. |
| `cao2025_zncl2_neural_network_potential_md_solvation` | Cao et al. 2025 | Resolving the Solvation Structure and Transport Properties of Aqueous Zinc Electrolytes from Salt-in-Water to Water-in-Salt Using Neural Network Potential | 같은 농도에서도 Zn²⁺ 껍질의 조성은 다양하며, 30 m에서는 이웃한 Zn²⁺들이 Cl⁻를 공유해 그물을 이룬다. |
| `guo2025_non_coordinating_charge_transfer_desolvation_zn_anode` | Guo et al. 2025 | Non-coordinating charge transfer enables ultrafast desolvation of hydrated zinc ions in the outer Helmholtz layer for stable aqueous Zn metal batteries | Nafion에 순수 탄소 대신 질소 도핑 탄소를 섞자 아연 대칭 셀의 수명이 늘고 전하 이동 저항이 낮아졌다. |
| `choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn` | Choi et al. 2026 | 3D Interconnected Zn‐Ion Pathways Through Anionic Nanochannels Surrounding Bacterial Cellulose Nanofibers by Repetitive Interfacial Assembly for Aqueous Zn‐Ion Battery Separators | 계산에서 Zn²⁺ 곁의 물을 카복실레이트로 바꾸면 에너지가 낮아졌지만, 중성 카복실산기로 바꾸면 거의 달라지지 않았다. |
| `ji2026_hydrogel_electrolyte_multiscale_dft_md_review_zn` | Ji et al. 2026 | Multiscale Computational Insights for Hydrogel Electrolytes in Aqueous Zinc Metal Batteries | 결합 에너지는 이온이 겔에 붙은 상태의 안정성을, 확산 계수와 이동 장벽은 이온이 얼마나 쉽게 움직이는지를 설명한다. |
| `ji2026_zncl2_effective_charge_scaling_force_field_md` | Ji et al. 2026 | Concentration-Dependent Solvation Structure, Ion Association and Transport in Aqueous ZnCl₂ Electrolytes: A Self-Consistent Force- Field Study with Effective Charge Scaling | 원문은 묽은 용액에서 이온 전하만 줄이면 거의 사라졌던 Zn–Cl 접촉쌍이 두 이온의 접근을 덜 막은 모형에서는 남았다고 보고했다. |
| `qu2026_stepwise_desolvation_porous_carbon_zn_edlc` | Qu et al. 2026 | Stepwise De‐solvation and Diffusion Kinetics of Hydrated Zn‐ion in Hierarchical Porous Carbon Anode for Improved EDLC Behavior | 은을 담지한 탄소의 용량과 유지율이 높았고, 원문은 크기가 다른 기공에서 아연 이온이 물을 차례로 잃기 때문이라고 설명한다. |
