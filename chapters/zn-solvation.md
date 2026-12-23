# Zn²⁺ 용매화 · 리간드 교환

Zn 배터리 · 장 `zn-solvation` · 논문 13편 · 읽기 카드 13편

> Zn²⁺ 수화 껍질의 계산, 작용기(COO⁻ · SO₃⁻)가 물을 밀어내는 교환 에너지, 용액 · 고분자 MD.

## 장 서문 — 교환 에너지는 끝 상태와 물 기준을 정해야 비교된다

*읽기 카드 13편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-23*

Zn²⁺ 곁의 물을 COO⁻, –SO₃⁻, 아마이드, 음이온 같은 리간드가 얼마나 밀어내는지가 여기 모인 논문들의 공통 질문이다. [근거: Wang et al. 2018 (`wang2018_zntfsi_litfsi_water_in_salt_solvation_zn_anode`); Wei et al. 2022 (`wei2022_sppb_sulfonated_polyphenylene_coated_zn_anode_desolvation_zn_i2`); Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`); Choi et al. 2026 (`choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn`); Ji et al. 2026 (`ji2026_hydrogel_electrolyte_multiscale_dft_md_review_zn`)]

물 여섯이 팔면체로 둘러싼 수화 껍질은 분극 역장과 신경망 MD가 함께 재현했다. 반면 교환과 탈용매화 에너지는 끝 상태와 물의 기준 상태가 논문마다 달라 대부분 서로 견줄 수 없다. [근거: Wu et al. 2010 (`wu2010_amoeba_polarizable_force_field_md_zn_water`); Cao et al. 2025 (`cao2025_zncl2_neural_network_potential_md_solvation`); Riccardi et al. 2013 (`riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`); Wei et al. 2022 (`wei2022_sppb_sulfonated_polyphenylene_coated_zn_anode_desolvation_zn_i2`); Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`); Qu et al. 2026 (`qu2026_stepwise_desolvation_porous_carbon_zn_edlc`)]

코팅과 전해질을 바꾼 전지의 수명 향상은 여러 편이 측정했다. 그 원인을 탈용매화로 돌린 설명은 검토 측이 아직 입증되지 않았다고 본다. [근거: Wei et al. 2022 (`wei2022_sppb_sulfonated_polyphenylene_coated_zn_anode_desolvation_zn_i2`); Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`); Guo et al. 2025 (`guo2025_non_coordinating_charge_transfer_desolvation_zn_anode`); Qu et al. 2026 (`qu2026_stepwise_desolvation_porous_carbon_zn_edlc`)]

### 수화 껍질의 재현

물 여섯이 팔면체를 이루는 첫 껍질은 여러 방법이 공통으로 재현했지만 Zn–O 거리는 방법마다 다르다. Wu et al. 2010의 AMOEBA 역장은 전하 이동 항 없이 여섯 배위를 재현했다. 검토 측은 이 계산의 Zn–O 첫 봉우리 1.98 Å가 원문이 인용한 실험값 2.07 Å보다 짧다고 지적한다. 신경망 MD를 쓴 Cao et al. 2025(ZnCl₂)에서는 2.06 Å였고, Riccardi et al. 2013의 물 여섯 기체 구조에서는 2.11 Å였다. [근거: Wu et al. 2010 (`wu2010_amoeba_polarizable_force_field_md_zn_water`); Cao et al. 2025 (`cao2025_zncl2_neural_network_potential_md_solvation`); Riccardi et al. 2013 (`riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`)]

배위 기하가 맞아도 첫 껍질을 채운 원자는 틀릴 수 있다. Melse et al. 2023에서 일부 12-6 모형은 결정 구조에서 Zn²⁺에 붙지 않는 Glu106 카복실기까지 끌어들여 산소 배위수가 1.7에 이르렀다. NB-LiHFE는 VIM-2 첫째 자리를 96.0 % 사면체로 유지했지만 배위하던 히스티딘을 모두 잃었다. Melse et al. 2023은 물 한 분자의 에너지 곡선에 맞춘 새 모형으로도 단백질에서 안정한 배위를 얻지 못했다고 적었다. Wu et al. 2010도 물 하나가 붙을 때와 여럿이 붙을 때 전자 분포가 다르다고 보고 분극과 전체 결합을 따로 맞췄다. [근거: Melse et al. 2023 (`melse2023_zn2_force_field_benchmark_binding_site_md`); Wu et al. 2010 (`wu2010_amoeba_polarizable_force_field_md_zn_water`)]

### 물의 기준 상태

교환 에너지의 크기는 풀려난 물을 어떤 상태로 세느냐에 크게 좌우된다. Riccardi et al. 2013은 물 한 분자가 액체로 나올 때의 농도 보정을 +2.38 kcal/mol로 적었다. 같은 수의 물을 붙인 두 이온의 차이를 구하면 물 덩어리 항과 농도 항이 지워진다. Li et al. 2023의 트리플레이트·물 교환은 물 열두 분자 덩어리를 기준으로 −62.4 kJ/mol이었다. 검토 측은 물 한 분자의 값을 기준으로 쓰면 이 값이 −6.4 kJ/mol로 바뀐다고 계산했다. [근거: Riccardi et al. 2013 (`riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`); Li et al. 2023 (`li2023_eutectic_electrolyte_solvation_anodeless_zn`)]

기준 상태를 적지 않은 교환값은 정량 비교에 쓰기 어렵다. 검토 측은 Wang et al. 2018의 혼합 착물 +0.7 kcal/mol에 풀려난 물의 표준 상태가 없다고 본다. Ji et al. 2026(리뷰)이 인용한 황산 에스터 착물의 4.33 kcal/mol 감소도 표준 상태와 방출된 물의 처리가 명시되지 않았다. 절대 수화 자유 에너지 역시 바깥 물의 모형에 민감해, Riccardi et al. 2013에서 SMD와 PCM1.17의 차이는 18.2 kcal/mol이었다. 우리 교환 반응식에는 액체로 나오는 물마다 농도 보정을 넣고, 전하가 같고 같은 수의 물을 내보내는 리간드끼리 비교해 이 보정을 상쇄시킨다. [근거: Wang et al. 2018 (`wang2018_zntfsi_litfsi_water_in_salt_solvation_zn_anode`); Ji et al. 2026 (`ji2026_hydrogel_electrolyte_multiscale_dft_md_review_zn`); Riccardi et al. 2013 (`riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`)]

### 작용기의 첫 교환

카복실레이트, 아마이드, 황산 에스터가 물 하나를 대신하는 첫 교환은 모두 에너지를 낮춘다고 계산됐다. Choi et al. 2026에서 카복실레이트의 교환 에너지는 −0.44 eV였지만 중성 카복실산기와 하이드록실기는 ±0.1 eV 안이었다. Cao et al. 2025(아라미드)는 PPTA 카보닐의 첫 교환을 −0.15 eV로 계산했다. Ji et al. 2026(리뷰)이 인용한 계산에서도 황산 에스터가 들어간 착물의 자유 에너지가 물만 배위한 착물보다 낮았다. 같은 리뷰가 소개한 Liao 등의 MD에서는 고분자가 첫 수화 껍질 밖에 머물러, 고분자가 첫 껍질에 붙은 DFT 착물과 다른 구조를 다뤘다. [근거: Choi et al. 2026 (`choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn`); Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`); Ji et al. 2026 (`ji2026_hydrogel_electrolyte_multiscale_dft_md_review_zn`)]

맨 이온과 리간드의 결합 세기만으로는 이미 배위한 물을 밀어낼 수 있는지 설명하기 어렵다. Choi et al. 2026에서 맨 Zn²⁺와의 결합 에너지는 카복실레이트가 −4.83 eV, 물이 −2.77 eV로 둘 다 컸다. 같은 논문의 MD에서는 PAA를 이온화하자 첫 껍질의 물이 평균 5.0에서 4.3으로 줄고 고분자 산소가 그 일부를 채웠다. 검토 측은 Choi et al. 2026의 값이 전자 에너지 차이이고 Cao et al. 2025(아라미드)의 값에는 열 보정이 없어 둘 다 자유 에너지로 인용하지 않는다. 우리 PAA 계산의 첫 리간드 교환은 아라미드 결과와 반응꼴이 같지만 계산 수준이 달라 에너지 변화의 방향만 비교한다. [근거: Choi et al. 2026 (`choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn`); Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`)]

### 누적 에너지의 끝점

여러 편이 탈용매화 장벽이라고 부른 값은 끝 상태가 서로 다른 누적 반응 에너지다. Wei et al. 2022는 물 여섯을 떼는 19.1 eV와, –SO₃⁻를 떼는 비용이 빠진 채 물 넷만 떼는 2.5 eV를 비교했다. Cao et al. 2025(아라미드)에서도 7.09 eV는 맨 Zn²⁺까지, −0.66 eV는 Zn(PPTA)₄²⁺까지의 값이다. Qu et al. 2026이 단계별 합과 한꺼번에 뗀 값의 차이를 이득으로 제시한 것도, 검토 측은 출발점과 끝점이 같으면 경로에 무관한 양이라고 본다. 어느 논문도 전이 상태를 찾지 않았으므로 검토 측은 이 값들을 반응 전후의 에너지 차이로 읽는다. [근거: Wei et al. 2022 (`wei2022_sppb_sulfonated_polyphenylene_coated_zn_anode_desolvation_zn_i2`); Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`); Qu et al. 2026 (`qu2026_stepwise_desolvation_porous_carbon_zn_edlc`)]

끝 상태의 전하와 실험 지표도 해석을 제한한다. Guo et al. 2025는 질소 도핑 탄소 위의 물 떼기 에너지가 음수라고 보고했지만, 검토 측은 Bader 전자 수로 보아 아연의 환원이 섞였다고 해석한다. 전하 이동 저항에서 얻은 활성화 에너지는 Cao et al. 2025(아라미드)에서 29.8 kJ mol⁻¹과 60.9 kJ mol⁻¹, Guo et al. 2025에서 14.6 kJ mol⁻¹과 32.1 kJ mol⁻¹로 코팅 쪽이 낮았다. 검토 측은 이 값에 막 속 이온 이동과 전하 전달이 함께 반영되어 탈용매화 장벽만을 나타내지 않는다고 본다. Li et al. 2023의 70SL은 오히려 대조군보다 활성화 에너지가 높았고, 원문은 표면막이 Zn²⁺ 이동을 늦춘 탓으로 해석했다. [근거: Guo et al. 2025 (`guo2025_non_coordinating_charge_transfer_desolvation_zn_anode`); Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`); Li et al. 2023 (`li2023_eutectic_electrolyte_solvation_anodeless_zn`)]

### 농도와 껍질 조성

진한 전해질에서 음이온이 물 자리를 차지한다는 결과는 논문마다 근거의 강도가 다르다. Cao et al. 2025(ZnCl₂)의 신경망 MD에서는 물 여섯만 붙은 Zn²⁺가 농도와 함께 줄었고, 가장 진한 용액에서는 이웃 Zn²⁺들이 Cl⁻를 공유해 그물을 이뤘다. Ji et al. 2026(ZnCl₂)의 전하 배율 역장에서도 농도를 높이자 첫 껍질의 물이 평균 5.47개에서 2.63개로 줄었다. Wang et al. 2018의 TFSI⁻ 치환은 고온 MD에서 나왔고, 검토 측은 Zn이 없는 진한 리튬염 용액의 적외선 스펙트럼도 거의 겹친다고 짚었다. Li et al. 2023은 XANES가 겹친다는 관찰을 완전 수화로 해석했지만, 검토 측이 읽은 MD의 완전 수화 비율은 술폴레인 전하에 따라 ≈ 13 %와 ≈ 42 %였다. [근거: Cao et al. 2025 (`cao2025_zncl2_neural_network_potential_md_solvation`); Ji et al. 2026 (`ji2026_zncl2_effective_charge_scaling_force_field_md`); Wang et al. 2018 (`wang2018_zntfsi_litfsi_water_in_salt_solvation_zn_anode`); Li et al. 2023 (`li2023_eutectic_electrolyte_solvation_anodeless_zn`)]

껍질 조성이 평형에 이르렀는지는 대부분 확인되지 않았다. Ji et al. 2026(ZnCl₂)에서 검토 측이 어림한 Cl⁻ 체류 시간은 21–39 ns로 묽은 쪽 궤적보다 길다. Cao et al. 2025(ZnCl₂)와 Wu et al. 2010도 껍질을 드나든 교환 횟수를 밝히지 않았다. 전도도가 가장 높은 농도도 엇갈려, 측정은 3.5 m, 신경망 계산은 1.85 m, 전하 배율 역장은 6 m였다. 검토 측은 두 계산 모두 최댓값 부근의 차이가 오차 안에 있어 그 농도를 특정하기 어렵다고 본다. [근거: Ji et al. 2026 (`ji2026_zncl2_effective_charge_scaling_force_field_md`); Cao et al. 2025 (`cao2025_zncl2_neural_network_potential_md_solvation`); Wu et al. 2010 (`wu2010_amoeba_polarizable_force_field_md_zn_water`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 물속 Zn²⁺의 Zn–O 첫 봉우리(AMOEBA) | 1.98 Å | Wu et al. 2010 (`wu2010_amoeba_polarizable_force_field_md_zn_water`) |
| Zn²⁺ 수화 자유 에너지, 계산 vs 실험 | −494.2 vs −493.5 kcal mol⁻¹ | Riccardi et al. 2013 (`riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`) |
| 물 한 분자가 액체로 나올 때 농도 보정 | +2.38 kcal/mol | Riccardi et al. 2013 (`riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`) |
| 수화 Zn²⁺의 물·카복실레이트 교환 | −0.44 eV | Choi et al. 2026 (`choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn`) |
| 트리플레이트 둘을 물로 바꾼 교환(70SL) | −62.4 kJ/mol | Li et al. 2023 (`li2023_eutectic_electrolyte_solvation_anodeless_zn`) |
| 물만 모두 떼는 누적 에너지(맨 Zn²⁺) | 7.09 eV | Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`) |
| 1.85 m ZnCl₂에서 물만 붙은 Zn²⁺ | 57.7 % | Cao et al. 2025 (`cao2025_zncl2_neural_network_potential_md_solvation`) |
| 10 m ZnCl₂의 첫 껍질 물 배위수 | 2.63 ± 0.03 | Ji et al. 2026 (`ji2026_zncl2_effective_charge_scaling_force_field_md`) |

### 아직 열린 문제

- 첫 물 하나를 떼는 자유 에너지는 부호조차 정해지지 않았다. 검토 측이 Riccardi et al. 2013의 공개 자료로 계산한 값은 SMD에서 −0.32 eV, PCM_UFF에서 +0.09 eV였다. 용매 안에서 구조를 다시 최적화하면 이 값이 얼마나 달라질지는 확인되지 않았다. [근거: Riccardi et al. 2013 (`riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`)]
- 물이 떨어지거나 리간드가 자리를 떠나는 전이 상태를 계산한 논문은 없다. Choi et al. 2026은 교환이 가장 유리했던 Al³⁺에서 전도도가 낮았던 결과를 강한 결합 탓으로 해석했지만, 검토 측은 장벽을 계산한 것이 아니라고 지적한다. [근거: Choi et al. 2026 (`choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn`); Wei et al. 2022 (`wei2022_sppb_sulfonated_polyphenylene_coated_zn_anode_desolvation_zn_i2`); Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`); Qu et al. 2026 (`qu2026_stepwise_desolvation_porous_carbon_zn_edlc`)]
- 카복실레이트가 산소 하나로 붙을 때와 둘로 붙을 때의 에너지 차이는 알려지지 않았다. 단자리 결합과 킬레이트 결합은 빠져나오는 물의 수가 달라 물 기준이 상쇄되지 않는다. [근거: Choi et al. 2026 (`choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn`); Li et al. 2023 (`li2023_eutectic_electrolyte_solvation_anodeless_zn`)]
- 진한 ZnCl₂ 용액의 껍질 조성이 평형값인지, 전도도가 어느 농도에서 가장 높은지는 계산끼리, 계산과 측정 사이에서 엇갈린다. [근거: Cao et al. 2025 (`cao2025_zncl2_neural_network_potential_md_solvation`); Ji et al. 2026 (`ji2026_zncl2_effective_charge_scaling_force_field_md`)]

### 먼저 읽을 논문

1. Riccardi et al. 2013 (`riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`) — 물의 농도 기준과 같은 수의 물로 차이를 구하는 원리가 이후 모든 교환값을 읽는 틀이 된다.
2. Wu et al. 2010 (`wu2010_amoeba_polarizable_force_field_md_zn_water`) — 물 하나와 물 여럿에서 분극과 전하 이동이 어떻게 다른지, 역장이 수화 껍질의 어디까지 맞추는지를 보여 준다.
3. Choi et al. 2026 (`choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn`) — 수화된 Zn²⁺에서 카복실레이트와 중성 카복실산기의 교환을 같은 정의로 비교한 가장 직접적인 계산이다.
4. Cao et al. 2025 (`cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2`) — 단계별 교환 에너지와 끝점이 다른 누적 에너지가 한 논문 안에 함께 있어 두 양을 구분하는 연습이 된다.
5. Ji et al. 2026 (`ji2026_zncl2_effective_charge_scaling_force_field_md`) — 전하 배율, 짝 매개변수, 체류 시간이 껍질 조성 해석을 어떻게 제한하는지 드러낸다.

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
