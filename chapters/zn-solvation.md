# Zn²⁺ 용매화 · 리간드 교환

Zn 배터리 · 장 `zn-solvation` · 논문 13편 · 읽기 카드 13편

> Zn²⁺ 수화 껍질의 계산, 작용기(COO⁻ · SO₃⁻)가 물을 밀어내는 교환 에너지, 용액 · 고분자 MD.

## 장 서문

*아직 없다 — 읽기 카드가 세 편 이상이면 센서가 자정 뒤에 쓴다.*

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
