# 🔋 LITDB — Zn 배터리 축 인덱스

> **이 파일은 `tools/litdb/build_index.py` 가 생성한다 — 손으로 고치지 말 것.**
> 소속 = `litdb/topics.json` 의 slug 항목에 주제 태그 `Zn-battery` (label `Zn 배터리`) · digest 39편 · 생성 2026-12-31
> 트랙 허브 = `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` (채정 · 수계 Zn–I₂ · MOF-808 코팅 셀룰로스 분리막 · 바인더 PVDF → PAA)
> 비교 문서 = `comparison_vs_ours_Zn.md` ('우리 계획과 비교' — 우리 계산은 아직 없다) · 카드 더하는 법 = `litdb/README.md` § Zn 배터리 축

왜 따로 두나 — `INDEX.md` 는 argyrodite SE 축, `INDEX_DEM.md` 는 DEM · MPM 축이다. 수계 Zn 전지의
용매화 · 폴리요오드 · 바인더 문헌은 두 축 어디의 분모에도 맞지 않는다 (사용자 2026-12-21 — 새 축).
문헌 수치는 소환값 — 우리 값과 섞지 않는다.

## MD · 역장 · MLIP (용액 · 고분자 계면) (5편)

| slug | 논문 | 유형 | digest | 그림 |
|---|---|---|---|---|
| `cao2025_zncl2_neural_network_potential_md_solvation` | Resolving the Solvation Structure and Transport Properties of Aqueous Zinc Electrolytes from Salt-in-Water to Water-in-Salt Using Neural Network Potential — Cao (Chuntian) et al. ( | mixed | 2026-12-22 | 🖼 41 |
| `ji2026_hydrogel_electrolyte_multiscale_dft_md_review_zn` | 수계 Zn 금속 전지 하이드로겔 전해질의 다중 척도 계산 리뷰 — DFT · MD · 유한요소로 전도 · 접착 · 탈용매화 · 전착 · 폴리요오드를 읽는 법 — Ji (Zhen · 공동 1), Zhao (Yingliang · 공동 1), Zhang (Xianfu), Wang, Jia, Fang, Zhang (Long ·  | review | 2026-12-22 | 🖼 37 |
| `ji2026_zncl2_effective_charge_scaling_force_field_md` | Concentration-Dependent Solvation Structure, Ion Association and Transport in Aqueous ZnCl₂ Electrolytes: A Self-Consistent Force-Field Study with Effective Charge Scaling — Ji (Da | MD | 2026-12-22 | 🖼 37 |
| `melse2023_zn2_force_field_benchmark_binding_site_md` | Benchmarking biomolecular force field-based Zn²⁺ for mono- and bimetallic ligand binding sites — Melse et al. (J. Comput. Chem. 2023 · 44 · 912–926) — Zn²⁺ 고전 역장 14 가지를 단백질 자리에 넣고  | MD | 2026-12-22 | 🖼 46 |
| `wu2010_amoeba_polarizable_force_field_md_zn_water` | Polarizable Molecular Dynamics Simulation of Zn(II) in Water Using the AMOEBA Force Field — Wu et al. (J. Chem. Theory Comput. 2010 · 6 · 2059–2070) — 물 분자가 이온 곁에서 '휘는' 만큼까지 셈하는 역장 | MD | 2026-12-22 | 🖼 45 |

## 용매화 · 탈용매화 · 리간드 교환 (DFT 방법) (7편)

| slug | 논문 | 유형 | digest | 그림 |
|---|---|---|---|---|
| `cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2` | Skin-like quasi-solid-state electrolytes for spontaneous zinc-ion dehydration toward ultra-stable zinc–iodine batteries — Cao et al. (Energy & Environmental Science, 2025) | mixed | 2026-12-21 | 🖼 68 |
| `guo2025_non_coordinating_charge_transfer_desolvation_zn_anode` | Non-coordinating charge transfer enables ultrafast desolvation of hydrated zinc ions in the outer Helmholtz layer for stable aqueous Zn metal batteries — Guo (Xiuli) et al. (Nation | mixed | 2026-12-22 | 🖼 60 |
| `li2023_eutectic_electrolyte_solvation_anodeless_zn` | Enabling selective zinc-ion intercalation by a eutectic electrolyte for practical anodeless zinc batteries — Li (Chang) et al. (Nature Communications 2023 · 14 · 3067) — 물에 술폴레인을 7 | mixed | 2026-12-22 | 🖼 73 |
| `qu2026_stepwise_desolvation_porous_carbon_zn_edlc` | Stepwise De-solvation and Diffusion Kinetics of Hydrated Zn-ion in Hierarchical Porous Carbon Anode for Improved EDLC Behavior — Qu (Qiang) et al. (Advanced Science 2026 · 13 · e19 | mixed | 2026-12-22 | 🖼 70 |
| `riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg` | Cluster-Continuum Calculations of Hydration Free Energies of Anions and Group 12 Divalent Cations — Riccardi et al. (J. Chem. Theory Comput. 2013 · 9 · 555–569) — 물 몇 개를 원자로 두고 나머지 | DFT | 2026-12-22 | 🖼 61 |
| `wang2018_zntfsi_litfsi_water_in_salt_solvation_zn_anode` | Highly reversible zinc metal anode for aqueous batteries — Wang (Fei) et al. (Nature Materials 2018 · 17 · 543–549) — 소금을 물보다 많이 넣어 (1 m Zn(TFSI)₂ + 20 m LiTFSI) Zn²⁺ 둘레의 물을 음이온으로  | mixed | 2026-12-22 | 🖼 46 |
| `wei2022_sppb_sulfonated_polyphenylene_coated_zn_anode_desolvation_zn_i2` | Enhanced lifetime of the zinc–iodine batteries using hydrocarbon cation-exchange polymer-protected zinc anodes — Wei, Schibli, Chen, Holdcroft (Energy Advances 2022) | mixed | 2026-12-21 | 🖼 39 |

## 폴리요오드 · 요오드종 흡착 · 투과 (14편)

| slug | 논문 | 유형 | digest | 그림 |
|---|---|---|---|---|
| `chen2025_pore_partitioned_mof_i13_polyiodide_capture` | Formation of the Most Iodine-Rich Polyiodide [I₁₃]⁻ in Pore-Partitioned Metal-Organic Frameworks for Efficient Iodine Capture — Chen (Feng-Yu), Lu (Xin-Xin), Luo (Yu-Hui · 교신), Li  | mixed | 2026-12-22 | 🖼 80 |
| `di2025_fluorine_modified_zif_polyiodide_shuttle_zn_i2` | Fluorine Modified Zeolitic Imidazolate Framework Enables Long-Life Zn–I₂ Batteries by Suppression of Polyiodide Shuttle — Di (Haoxiang), An (Yongling), Yang (Jiarui), Luan (Deyan), | mixed | 2026-12-22 | 🖼 60 |
| `kang2025_dynamic_cathode_interlayer_self_discharge_zn_i2` | A dynamic cathode interlayer for ultralow self-discharge and high iodide utilization in zinc–iodine batteries — Kang (Junming · 공동 1저자), Zhang (Jiajia · 공동 1저자), Wan (Wang), Zhai ( | mixed | 2026-12-22 | 🖼 65 |
| `kim2026_mof808_coated_gf_separator_polyiodide_sieve_multielectron_zn_i2` | Multi-electron zinc–iodine batteries stabilized by acid-durable selective framework membranes — Kim (Chaejeong), Do (Kyungrok), Jung (Kyu-Nam), Lee (Jong-Won) (Chem. Eng. J. 2026 · | exp | 2026-12-21 | 🖼 48 |
| `li2024_shuttle_suppression_review_zn_i2` | 수계 Zn–I₂ 전지의 셔틀 억제 리뷰 — 양극 호스트 · 전해질 · 분리막 · Zn 음극 보호 네 갈래 — Li (Mengyao), Wu (Juan), Li (Haoyu), Wang (Yude · 교신) (Materials 2024 · Review) | review | 2026-12-22 | 🖼 45 |
| `li2025_tandem_structured_separator_zn_i2` | An Integrated Tandem-Structured Separator Enables Dual-Enhanced Stable Interfaces for Long-Cycle-Life and High-Areal-Capacity Aqueous Zinc–Iodine Batteries — Li (Siyang), Sun, Zhan | mixed | 2026-12-22 | 🖼 81 |
| `liu2025_tocn_apam_anionic_nanocellulose_separator_zn_i2` | Anionically-Reinforced Nanocellulose Separator Enables Dual Suppression of Zinc Dendrites and Polyiodide Shuttle for Long-Cycle Zn-I₂ Batteries — Liu (Wenhui), Ma, Zhao, Qian, Liu  | exp (+ 보조 DFT — VASP PBE-D2 결합 에너지 4 개 · 진공 · MD 0) | 2026-12-21 | 🖼 50 |
| `meng2026_phase_inversion_binder_ultrathick_zn_iodine` | 상전환 (phase inversion) 으로 만든 1.5 mm 자립 후막 활성탄 양극 (PES–PVP 바인더) + ZnI₂ 전해질 — 양극에 I₂ 를 미리 넣지 않는 Zn–I₂ 전지: 7.5 mAh cm⁻² · 1000 사이클 (38 mA cm⁻²) · −20 °C 에서 7.5 mAh cm⁻² · 3000 사이클 · ≈1 | exp (상전환 phase-inversion 습식 전극 제조 · PES–PVP binder · slurry  | 2026-10-27 | 🖼 44 |
| `wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2` | Electrostatic Confinement of Polyiodides by Cationic Biomass-Binder Toward High-Performance and Sustainable Aqueous Zinc–Iodine Batteries — Wei, Zhang, Liu, Liang, Hou, Du, Huang,  | mixed · exp + 분자 DFT (기체상 덩어리 · Gaussian16 · ESP · 흡착 에너지 ·  | 2026-12-21 | 🖼 52 |
| `yang2020_mof_ionic_sieve_membrane_zn_iodide` | A Metal–Organic Framework as a Multifunctional Ionic Sieve Membrane for Long-Life Aqueous Zinc–Iodide Batteries — Yang (Huijun), Qiao (Yu · 교신), Chang (Zhi), Deng (Han), He (Ping), | exp | 2026-12-22 | 🖼 47 |
| `yang2024_ionic_selective_separator_polyiodide_shuttle_zn_i2` | Ionic Selective Separator Design Enables Long-Life Zinc–Iodine Batteries via Synergistic Anode Stabilization and Polyiodide Shuttle Suppression — Yang (Peng), Zhang (Kai), Liu (Shi | mixed | 2026-12-22 | 🖼 66 |
| `zhang2022_starch_polyiodide_confinement_zn_i2` | Polyiodide Confinement by Starch Enables Shuttle-Free Zn–Iodine Batteries — Zhang (Shao-Jian · 공동 1저자), Hao (Junnan · 공동 1저자), Li (Huan), Zhang (Peng-Fang), Yin (Zu-Wei), Li (Yu-Ya | mixed | 2026-12-22 | 🖼 59 |
| `zhang2026_edta_functionalized_mof_iodine_conversion_zn_i2` | EDTA-Functionalized Metal-Organic Framework With Synergistic Adsorption and Facilitated Iodine Conversion for High-Performance Zinc-Iodine Batteries — Zhang (Yifan), Feng, Luo, Wan | mixed | 2026-12-22 | 🖼 66 |
| `zhu2025_polar_nonpolar_zno_coated_gf_separator_porous_carbon_iodine_host_zn_i2` | Polar-Nonpolar Synergy Toward High-Performance Aqueous Zinc–Iodine Batteries — Zhu, Guan, Zhang, … Ma, Sun (Small 2025) | mixed | 2026-12-21 | 🖼 45 |

## 분리막 · 코팅 · 바인더 (MOF · PAA · PVDF · 셀룰로스) (11편)

| slug | 논문 | 유형 | digest | 그림 |
|---|---|---|---|---|
| `arif2026_mof_zn_halogen_battery_review` | 금속-유기 골격체 (MOF) 를 Zn–할로겐 전지에 쓰는 법 리뷰 — 양극 호스트 · Zn 음극 보호 · 분리막 세 자리 + 특성 분석 · DFT 요약 — Arif, Yan, Mansoor, … Najam (교신), Nazir (교신), Zai (교신), Shah (교신) (Nano-Micro Lett. 2026 · Re | review | 2026-12-22 | 🖼 72 |
| `cho2026_eipc_zn_anode_azib` | Cho 2026 (Energy Storage Materials 89 (2026) 105186, DOI 10.1016/j.ensm.2026.105186) — 전자-이온 폴리머 복합막(EIPC=GO+PAA) + PCET 반응으로 Zn 음극 안정화 (수계 Zn-ion, AZIB) | mixed | 2026-07-28 | — |
| `choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn` | 3D Interconnected Zn-Ion Pathways Through Anionic Nanochannels Surrounding Bacterial Cellulose Nanofibers by Repetitive Interfacial Assembly for Aqueous Zn-Ion Battery Separators — | mixed | 2026-12-21 | 🖼 53 |
| `hu2025_pah_paa_self_assembled_polyelectrolyte_coated_zn_anode` | Self-assembled polyelectrolytes with ion-separation accelerating channels for highly stable Zn-ion batteries — Hu (Xueying) et al. (Nat. Commun. 2025 · 16 · 2316) — Zn 박에 양이온 고분자 P | mixed | 2026-12-22 | 🖼 57 |
| `li2025_paa_functionalized_glass_fiber_separator_zn_anode` | Enhanced reversibility and electrochemical stability of Zn anode in aqueous zinc-ion batteries utilizing zincophilic polyacrylic acid-functionalized glass fiber separators — Li (Su | exp | 2026-12-22 | 🖼 54 |
| `li2025_paa_modified_zn_anode_002_facet` | Bi-Functional Interfacial Modification Enables Highly-Exposed Zn(002) Crystal Facet Towards Durable Zn Metal Batteries — Li (Jingyi) · Zeng (Li) (공동 1저자), Luo (Dan), Du (Dayue), Yu | mixed | 2026-12-22 | 🖼 29 |
| `li2025_pvdf_coated_cosmetic_cotton_separator_zn_anode` | Bifunctional interface engineering of fluorinated cosmetic cotton separators: synergistic Zn²⁺ kinetics and hydrophobic shielding for ultra-stable Zn anodes — Li (Suhong · 공동 1), Q | mixed | 2026-12-31 | 🖼 54 |
| `liu2025_paa_binder_v2o5_cathode_zn` | Polyacrylic Acid Binder Enabling High Areal Capacity V₂O₅·nH₂O Cathode for Aqueous Zinc-Ion Batteries — Liu (Han), Sun (Jie), Sun (Peiyan), Zhao, Ma, Shi, Wang (Yizhan), Wei (Yingj | mixed | 2026-12-22 | 🖼 49 |
| `xu2026_hydroxyl_regulated_cellulose_binder_zn` | Hydroxyl chemistry regulation of cellulose biopolymers for aqueous zinc battery binders — Xu (Rongfu · 공동 1저자), Chen (Ningxin · 공동 1저자), Yuan, Guo, Deng, Chen (En), Yan (교신), Wang  | mixed | 2026-12-22 | 🖼 93 |
| `yang2026_pvdf_modified_glass_fiber_separator_zn_anode` | PVDF-modified glass fiber separators enable uniform Zn²⁺ flux for highly stable aqueous zinc-ion batteries — Yang (Jia), He (Xinyuan), Zhao (Jinxuan), Wang (Wen), Zhu (Wentao), Wei | exp | 2026-12-31 | 🖼 44 |
| `zhao2026_biomass_polymer_binder_review_zn` | 수계 Zn 금속 전지용 바인더 리뷰 — PVDF · PTFE · PAA 와 바이오 고분자 (카라기난 · CMC · 알지네이트 · 갈롤) — Zhao (Yangyi), Chen, Ke, Xu, Zheng (교신), Yuan (교신), Zhao (Weiwei · 교신), Lin (교신) (Int. J. Smart Nano M | review | 2026-12-22 | 🖼 29 |

## 기타 (2편)

| slug | 논문 | 유형 | digest | 그림 |
|---|---|---|---|---|
| `wu2026_dilute_electrolyte_zn_calendar_aging` | Dilute electrolytes for suppressing metal anode corrosion during calendar aging and cycling in aqueous zinc batteries — Wu et al. (Nat. Commun. 2026, Article in Press) | exp (+ 정적 DFT 보조 — MD 0건) | 2026-09-08 | 🖼 36 |
| `zhu2026_zhs_precoverage_quasi_anode_free_zn` | Pre-Coverage of Side Reaction Sites Enables Quasi-Anode-Free Rechargeable Aqueous Zinc Batteries — Zhu et al. (Adv. Funct. Mater. 2026, 36, e23442) | exp (+ 보조 DFT/MD, 방법 미기재) | 2026-09-03 | 🖼 33 |
