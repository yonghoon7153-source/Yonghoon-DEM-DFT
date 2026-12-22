# 원자간 퍼텐셜(MLIP) 방법론

전해질 · 계면 · 장 `se-mlip` · 논문 30편 · 읽기 카드 30편

> 범용 MLIP의 정확도와 적용 범위, 미세조정, 불확실도 추정.

## 장 서문 — 범용 MLIP의 정적 오차는 수송과 계면 정확도를 보증하지 않는다

*읽기 카드 24편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-07 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

범용 MLIP을 고체전해질의 이온 수송과 계면에 그대로 써도 되는가, 안 된다면 미세조정과 불확실도 추정으로 어디까지 보강할 수 있는가가 여기 모인 논문들의 공통 질문이다. [근거: Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`); Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`); Phuthi et al. 2026 (`phuthi2026_mlip_ssb_perspective`)]

여러 논문이 같은 결과를 보고했다. 정적 에너지와 힘 오차가 작아도 장벽, 확산계수, 표면 에너지, 계면 원자의 힘은 크게 틀릴 수 있다. 수백 개 수준의 DFT로 미세조정하면 그 오차가 준다. [근거: Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Focassio et al. 2025 (`focassio2024_umlip_surfaces_assessment`); Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`); Makino, …, Takamoto, Shinagawa, Asano, Nakayama 2026 (`makino2026_mlip_battery_materials_review`); Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`)]

남은 한계도 있다. 비교 기준이 다른 MLIP이거나 범용 모델 하나만 시험한 경우가 많다. 확산계수 같은 동역학량으로 불확실도를 전파하는 이론도 아직 없다. [근거: Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`); Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`); Imbalzano et al. 2020 (`imbalzano2021_committee_uq_md_thermodynamic_averages`)]

### 정적 오차와 물성의 간극

평균 에너지와 힘 오차가 작아도 이온 이동 물성은 크게 틀릴 수 있다. Zhang et al. 2026에서 MACE-MP-0의 CI-NEB 상대에너지 RRMSE는 ~22.8 %였고, Li 확산계수 RRMSE는 ~60.8 %였다. Makino et al. 2026은 안정한 MD를 보증하는 힘 오차 기준이 없으며 R²와 RMSE는 내삽 정확도만 잰다고 적었다. Kalikadien & Pidko 2026에서 UMA-s-1.1의 집계 상관은 R² 0.96–0.97이었지만, Mn 착물의 리간드별 순위 신뢰율은 44 %에 그쳤다. [근거: Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Makino, …, Takamoto, Shinagawa, Asano, Nakayama 2026 (`makino2026_mlip_battery_materials_review`); Kalikadien · Pidko 2026 (`kalikadien2026_uma_tm_catalyst_conformer_ranking`)]

정적 오차가 비슷한 모델들도 MD 안정성에서는 갈린다. Chang et al. 2026의 Li₆PS₅Cl 시험에서는 다섯 모델의 형성에너지 MAE가 모두 10 meV/atom 아래여서 서로 구분되지 않았다. 그러나 비보존 모델인 ORB v2와 EqV2만 NVT MD에서 총에너지가 단조 상승했다. Wood et al. 2026이 UMA의 MD 검증으로 보인 것은 NVE 에너지 보존의 통과 여부뿐이며, 힘을 직접 예측하는 UMA-L은 이 시험에서 실패했다. Park et al. 2024의 SevenNet-0도 평형 근처 test set과 비정질 구조 지표로만 검증되어, 검토 측은 고온 정확도를 판정할 실험이 없다고 본다. [근거: Chang et al. 2026 (`chang2026_performance_based_mlip_selection_sse`); Wood, Dzamba, Fu, Gao, Shuaibi, Barroso-Luque et al. 2026 (`uma2026_family_of_universal_models_for_atoms`); Park et al. 2024 (`park2024_sevennet_parallel_gnn_md`)]

### 확산은 과대인가 과소인가

범용 모델이 확산계수를 어느 방향으로 틀리는지는 논문마다 다르다. Wang et al. 2025는 범용 MLIP이 비평형 상태를 덜 배워 장벽을 낮게 내고 상온 확산을 과대평가한다고 적었다. Makino et al. 2026도 범용 MLIP이 활성화에너지를 과소평가하는 경향이 있다고 적었다. 반대로 Alghamdi et al. 2026에서 MACE-MPA-0은 LiF 속 침입형 Li의 D를 450 K에서 49 % 낮게 냈다. 검토 측은 이 연구의 fine-tuned 모델이 450 K에서 기준과 맞은 것을 지수앞인자와 장벽항이 서로 상쇄한 결과로 보며, 423 K 아래에서는 과대평가로 뒤집힌다고 본다. [근거: Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Makino, …, Takamoto, Shinagawa, Asano, Nakayama 2026 (`makino2026_mlip_battery_materials_review`); Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`)]

힘 감쇠(softening) 역시 체크포인트와 시험셋에 따라 나타나기도 하고 사라지기도 한다. Wang et al. 2026은 Li₆PS₅Cl에서 MPtrj 계열 체크포인트의 힘 투영 기울기가 0.63–0.87로 1보다 작았다고 보고했다. 같은 다섯 모델을 BaTiO₃에 대면 기울기가 모두 1보다 컸다. 검토 측은 감쇠와 비감쇠의 대비가 사실상 MPtrj 학습 대 대규모 비평형 데이터 학습의 대비와 겹친다고 본다. Focassio et al. 2025는 범용 MLIP이 표면 에너지를 대부분 낮게 예측한다는 결과를 PES 연화와 연결했다. [근거: Wang et al. 2026 (`wang2026_umlff_review_softening_forgetting_longrange`); Focassio et al. 2025 (`focassio2024_umlip_surfaces_assessment`)]

### 표면과 계면의 적용 범위

범용 MLIP은 표면에서 오차가 커지고, 그 오차는 대체로 과소평가 쪽으로 치우친다. Focassio et al. 2025에서 단원소 표면 γ RMSE는 가장 나은 MACE도 0.4311 J m⁻²였다. Mehdizadeh & Schindler 2025에서는 OMat24로 학습한 대형 모델이 금속 벽개 에너지를 MAE 4.8 meV/Å²까지 맞혔다. 같은 연구에서 UMA-m-1p1-OMAT24는 Cl 포함 표면에서 MAPE 39.3 %를 냈다. 두 벤치마크는 단원소 표면과 금속 표면만 다뤄 이온성 황화물 표면은 시험하지 않았다. [근거: Focassio et al. 2025 (`focassio2024_umlip_surfaces_assessment`); Mehdizadeh · Schindler 2025 (`mehdizadeh2025_umlip_cleavage_energy_benchmark`)]

계면에서는 총에너지보다 계면 원자의 힘과 안정성 순서가 틀린다. Agarwal et al. 2026의 Li 금속 계면에서 총에너지 MAE는 < 15 meV/atom이었지만, 적용 영역 밖 원자의 평균 힘 오차는 114 meV/Å였다. 다중음이온 계면의 W_adh 순서는 어느 모델도 다 맞히지 못했다. Liu et al. 2026(FIRE)은 replay 미세조정으로 Li/Li₆PS₅Cl의 힘 RMSE를 43.02 meV/Å까지 낮췄지만, 개정판 SI의 Na|Na₃SbS₄|Na 계면 MD에서는 미세조정 모델이 폭주했다. Choi et al. 2025는 계면 구성을 두 단계로 학습한 전용 SevenNet을 썼고, 계면 궤적에서 에너지에는 일정한 offset이 있었지만 힘은 DFT와 맞았다. [근거: Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`); Choi et al. 2025 (`choi2025_mlip_cu_taxn_interfacial_adhesion`)]

### 미세조정은 무엇을 고치나

적은 DFT 데이터로 미세조정하면 장벽과 확산 오차가 줄어든다는 보고가 여러 계에서 나왔다. Zhang et al. 2026에서는 약 200개 DFT로 미세조정한 뒤 NEB RRMSE 평균이 7.10 %로 내려갔다. Wang et al. 2025에서는 훈련에 없던 Li₂B₂S₅의 에너지 MAE가 20 프레임 fine-tune 뒤 3.44 meV/atom이 되었다. Alghamdi et al. 2026에서는 데이터 양보다 bulk 구조와 침입형 구조의 비율이 D를 갈랐다. 반면 Mazitov et al. 2025의 PET-MAD는 미세조정 없이도 Li₃PS₄ 이온전도도를 전용 모델과 거의 같게 냈고, 검토 측이 계산한 β 상의 σ 비 중앙값은 0.96이다. [근거: Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`); Mazitov et al. 2025 (`petmad2026_lightweight_universal_interatomic_potential_mad`)]

미세조정의 대가는 사전학습 분포의 망각과 단거리 반발벽의 붕괴이며, 이 손상은 replay가 줄인다. Tompa & Varga-Umbrich 2026에서 replay 없는 naive fine-tune은 NaCl의 50 GPa 조건에서 PES 구멍 비율을 9.4에서 34.4%로 키웠고, multihead와 pseudolabel replay는 파운데이션 수준 이하에 머물렀다. Liu et al. 2026(FIRE)의 개정판 SI에서는 Li/LPSCl의 S–S 벽 높이가 DFT 127.4 eV에 비해 파인튜닝 모델에서 10.6 eV로 낮았다. Mazitov et al. 2025의 LoRA 모델은 Li₃PS₄에서 기저 모델보다 정확했지만, MAD test 성능은 크게 나빠졌다. Liu et al. 2026(튜토리얼)은 fine-tuning이 일반화를 유지한다고 적었으나, 검토 측은 원래 파운데이션의 테스트셋으로 되돌려 평가한 표가 없다고 지적한다. [근거: Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`); Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`); Mazitov et al. 2025 (`petmad2026_lightweight_universal_interatomic_potential_mad`); Liu et al. 2026 (`liu2026_finetuning_umlip_tutorial`)]

### 불확실도는 어디까지 재나

앙상블과 committee의 산포는 분포 안에서는 오차를 따르지만, 분포 밖에서는 오차를 과소 추정한다. Carrete et al. 2023에서 SrTiO₃ bulk의 committee 힘 불확실도와 오차의 Spearman 상관은 0.90이었다. 같은 연구에서 deep ensemble은 committee를 체계적으로 이기지 못했다. Kurniawan et al. 2026의 탄소 NNIP에서는 네 가지 앙상블 모두 다이아몬드 cold curve에서 σ가 평탄해지거나 줄었다. Agarwal et al. 2026도 위원회 표준편차가 실제 오차를 과소 추정한다고 적었다. Grasselli et al. 2025는 모델 형태가 틀리면 멤버 전원이 같은 틀린 예측에 합의해 불확실도가 인위적으로 낮아진다고 정리했다. [근거: Carrete et al. 2023 (`carrete2023_deep_ensembles_vs_committees`); Kurniawan et al. 2026 (`kurniawan2025_comparative_ensemble_uq_nnip`); Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`)]

불확실도를 관측량으로 전파하는 방법은 정적 열역학 평균까지만 와 있다. Imbalzano et al. 2020은 보정한 committee 산포를 궤적 하나의 재가중으로 열역학 평균까지 전파했고, 물에서 보정계수 α = 2.1을 얻었다. Grasselli et al. 2025는 편향보정 캘리브레이션에 최소 M = 4 멤버가 필요하고, 수송계수에는 엄밀한 전파 이론이 없다고 적었다. Wilson et al. 2022는 앙상블 산포와 특징공간 거리를 섞은 점수로 능동학습 배치를 골랐다. 검토 측은 그 이득을 정확도가 아니라 시드 간 재현성의 근거로 본다. [근거: Imbalzano et al. 2020 (`imbalzano2021_committee_uq_md_thermodynamic_averages`); Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`); Wilson et al. 2022 (`wilson2022_batch_active_learning_interatomic_potentials`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| MACE-MP-0 Li 확산계수 RRMSE, 세 전해질 | ~60.8 % | Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`) |
| MACE-MPA-0의 LiF 속 Li D 과소평가 | 450 K 49 % / 500 K 42 % | Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`) |
| 범용 MLIP 3종 단원소 표면 γ RMSE | MACE 0.4311 · CHGNet 0.5247 · M3GNet 0.7075 J m⁻² | Focassio et al. 2025 (`focassio2024_umlip_surfaces_assessment`) |
| UMA-m Cl 포함 금속 표면 MAPE | 39.3 % | Mehdizadeh · Schindler 2025 (`mehdizadeh2025_umlip_cleavage_energy_benchmark`) |
| Li 금속 계면 영역 밖 원자 힘 오차 | 114 meV/Å | Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`) |
| CHGNet Li₆PS₅Cl 힘 투영 기울기 | 0.6269 | Wang et al. 2026 (`wang2026_umlff_review_softening_forgetting_longrange`) |
| Li/Li₆PS₅Cl FIRE 힘 RMSE | 43.02 meV/Å | Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`) |
| SrTiO₃ committee 불확실도-오차 상관 | 0.90 | Carrete et al. 2023 (`carrete2023_deep_ensembles_vs_committees`) |

### 아직 열린 문제

- 범용 모델이 확산계수를 과대평가하는지 과소평가하는지는 카드끼리 엇갈린다. Wang et al. 2025는 황화물에서 과대평가를, Alghamdi et al. 2026은 LiF에서 과소평가를 보고했다. 두 연구는 계, 기준, 모델이 모두 다르다. Zhang et al. 2026은 오차 크기만 RRMSE로 냈다. [근거: Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`); Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`)]
- 확산계수와 이온전도도에 모델 불확실도를 붙이는 방법은 아직 없다. 검토 측은 Imbalzano et al. 2020의 정적 재가중으로는 궤적의 시간상관을 복원할 수 없다고 본다. Grasselli et al. 2025는 수송계수에 여러 궤적을 돌리는 무차별 방식밖에 없다고 적었다. [근거: Imbalzano et al. 2020 (`imbalzano2021_committee_uq_md_thermodynamic_averages`); Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`)]
- UMA 계열의 장벽과 확산 정확도를 기준 계산과 직접 견준 카드는 없다. Wood et al. 2026에는 확산계수나 이온전도도 검증이 없다. Agarwal et al. 2026의 동역학 결과는 기준 없이 모델끼리 비교한 것이다. Mehdizadeh & Schindler 2025는 UMA-m을 금속 표면의 단일점 계산으로만 평가했다. [근거: Wood, Dzamba, Fu, Gao, Shuaibi, Barroso-Luque et al. 2026 (`uma2026_family_of_universal_models_for_atoms`); Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); Mehdizadeh · Schindler 2025 (`mehdizadeh2025_umlip_cleavage_energy_benchmark`)]
- 미세조정이 사전학습 분포의 일반화를 해치는지도 엇갈린다. Liu et al. 2026(튜토리얼)은 일반화가 유지된다고 적었다. Tompa & Varga-Umbrich 2026은 naive fine-tune이 OMat test set 성능을 자릿수 단위로 떨어뜨린다고 보고했다. Liu et al. 2026(FIRE)에서는 미세조정이 단거리 반발벽을 깎았다. [근거: Liu et al. 2026 (`liu2026_finetuning_umlip_tutorial`); Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`); Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`)]

### 먼저 읽을 논문

1. Makino, …, Takamoto, Shinagawa, Asano, Nakayama 2026 (`makino2026_mlip_battery_materials_review`) — 배터리 MLIP의 분류 격자와 정적 오차가 내삽 정확도만 잰다는 문제 설정을 한 번에 잡아 준다.
2. Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`) — 평균 오차는 작아도 장벽과 확산이 틀린다는 점을 숫자로 보이고, 소량 미세조정으로 고치는 과정까지 한 논문에 담았다.
3. Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`) — 고체전지 계면에서 범용 MLIP의 적용 영역이 어디서 끝나는지를 여러 모델로 시험했다.
4. Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`) — Li₆PS₅Cl을 포함한 계에서 미세조정 전략, E₀ 초기화, replay와 망각의 관계를 비교했다.
5. Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`) — 앙상블, GPR, 능동학습 지표를 한 식으로 묶어 불확실도 논문들을 읽을 어휘와 판정선을 준다.

## 이 장의 논문 (30편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `shapeev2016_moment_tensor_potentials` | Shapeev 2016 | Moment Tensor Potentials: A Class of Systematically Improvable Interatomic Potentials | 모멘트 텐서 축약 기저는 불변 다항식을 스팬하고 계수에 선형이어서, 텅스텐에서 GAP과 같은 힘 정확도를 훨씬 적은 기저와 짧은 시간으로 낸다. |
| `imbalzano2021_committee_uq_md_thermodynamic_averages` | Imbalzano et al. 2020 | Uncertainty estimation by committee models for molecular dynamics and thermodynamic averages | 보정한 committee 산포를 재가중과 선형화로 정적 열역학 평균까지 전파하고, 오차를 관측량 항과 퍼텐셜 항으로 나눈다. |
| `wilson2022_batch_active_learning_interatomic_potentials` | Wilson et al. 2022 | Batch active learning for accelerating the development of interatomic potentials | greedy 조건부 배치 능동학습은 평균 오차보다 시드 간 재현성을 크게 바꿔, 121개 계수가 약 2,000 구조에서 수렴했다. |
| `carrete2023_deep_ensembles_vs_committees` | Carrete et al. 2023 | Deep ensembles vs committees for uncertainty estimation in neural-network force fields: Comparison and application to active learning | deep ensemble은 같은 양을 잴 때 committee를 체계적으로 이기지 못했고, 학습 데이터 품질이 섞였을 때만 우위를 보였다. |
| `park2024_sevennet_parallel_gnn_md` | Park et al. 2024 | Scalable Parallel Algorithm for Graph Neural Network Interatomic Potentials in Molecular Dynamics Simulations | 통신 반경을 컷오프로 묶고 층마다 통신을 반복해 등변 GNN 포텐셜을 LAMMPS 다중 GPU MD로 확장했다. |
| `choi2025_mlip_cu_taxn_interfacial_adhesion` | Choi et al. 2025 | Atomistic Insights into Cu/Amorphous-Ta x N Interfacial Adhesion via Machine Learning Interatomic Potentials: Effects of Stoichiometry and Interface Construction | MLIP 기반 SMD와 Jarzynski 환산으로 Ta가 많고 섞임이 큰 계면일수록 Cu 접착이 강해짐을 보였다. |
| `deng2025_mlip_finetune_disordered_multicomponent_sse_liybc_halide` | Deng et al. 2025 | Accelerating the discovery of disordered multi-component solid-state electrolytes using machine learning interatomic potentials | 조성마다 궤적 하나로 비교한 800 K 이온 전도도는 Li₃In₀.₅Y₀.₅Br₃Cl₃가 0.62 S/cm로 가장 높았다. |
| `focassio2024_umlip_surfaces_assessment` | Focassio et al. 2025 | Performance Assessment of Universal Machine Learning Interatomic Potentials: Challenges and Directions for Materials’ Surfaces | 공개 범용 MLIP 세 개는 단원소 표면 에너지를 대부분 과소평가하고, 소량 미세조정으로 전문 모델 수준까지 오차가 준다. |
| `grasselli2025_uncertainty_era_ml_atomistic` | Grasselli et al. 2025 | Uncertainty in the era of machine learning for atomistic modeling | MLIP 불확실도 정량화를 식 하나로 묶고, 수송계수 같은 시간의존 관측량으로의 전파 이론은 아직 없다고 정리한 Perspective다. |
| `mehdizadeh2025_umlip_cleavage_energy_benchmark` | Mehdizadeh · Schindler 2025 | Surface stability modeling with universal machine learning interatomic potentials: a comprehensive cleavage energy benchmarking study | OMat24로 학습한 대형 범용 MLIP는 금속 표면 벽개 에너지를 MAPE 5.2 – 6.3 %로 맞혔고, 같은 구조를 MPtrj만으로 학습하면 2 – 4배 나빠졌다. |
| `petmad2026_lightweight_universal_interatomic_potential_mad` | Mazitov et al. 2025 | PET-MAD as a lightweight universal interatomic potential for advanced materials modeling | 95,595 구조로 학습한 PET-MAD는 대형 범용 모델과 대등하고 관측량은 전용 모델과 거의 같지만, 융점과 전이 같은 자유에너지 양은 어긋난다. |
| `wang2025_pretrained_deep_potential_sulfide_sse` | Wang et al. 2025 | A pre-trained deep potential model for sulfide solid electrolytes with broad coverage and high accuracy | 황화물 전해질의 비평형 구조까지 DPA-2에 학습시키면 범용 MLIP의 장벽 과소평가와 확산 과대평가가 크게 준다. |
| `agarwal2026_umlip_applicability_domain_ssb_interfaces` | Agarwal et al. 2026 | Applicability Domain of Universal Machine Learning Interatomic Potentials at Solid-State Battery Interfaces | 사전학습 범용 MLIP은 단일 음이온 계면의 정성 스크리닝까지만 쓸 수 있고, 다중음이온 계면에는 계면 전용 자료가 필요하다. |
| `alghamdi2026_finetuning_strategies_li_diffusion_mace` | Alghamdi et al. 2026 | Comparing fine-tuning strategies for machine learning force fields in lithium-ion diffusion | 파운데이션 MACE는 LiF 속 Li의 Ea를 맞히지만 D는 크게 낮게 낸다. 소량 fine-tune이 그 오차를 줄이며, 결과는 데이터 조성이 좌우한다. |
| `chang2026_performance_based_mlip_selection_sse` | Chang et al. 2026 | Performance-Based Selection of Machine Learning Interatomic Potentials for Studying Solid-State Electrolytes | 정적 형성에너지 오차로는 범용 MLIP 다섯 종이 구분되지 않았고, MD 에너지 드리프트가 보존 모델 SevenNet을 고르게 했다. |
| `hu2026_facto_acks2_charge_density_mlip_reactive_electrode_electrolyte_interface` | Hu, Liu, Fu … Yan, Yu, Xu 2026 | FACTO-ACKS2: A charge-density-informed machine learning interatomic potential for reactive electrode-electrolyte interfaces | 원자별 전하를 정답으로 주지 않고도 음극과 액체 전해질의 계면에서 기준 계산의 에너지, 힘, 평활 전하밀도를 함께 재현했다. |
| `kalikadien2026_uma_tm_catalyst_conformer_ranking` | Kalikadien · Pidko 2026 | Performance of Meta’s Universal Model for Atoms across the Conformational and Configurational Space of Diverse Transition-Metal Catalysts | UMA-s-1.1은 DFT와 R² 0.96–0.97로 맞지만 리간드별 순위 신뢰율은 44–84 %에 그친다. |
| `kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl` | Kim et al. 2026 | An efficient forgetting-aware fine-tuning framework for pretrained universal machine-learning interatomic potentials | 옛 자료 복습과 가중치 제약을 결합한 reEWC는 사전학습 표본의 손실을 원래 수준으로 유지하면서 고온 Li 확산계수 오차를 줄였다. |
| `kurniawan2025_comparative_ensemble_uq_nnip` | Kurniawan et al. 2026 | Comparative study of ensemble-based uncertainty quantification methods for neural network interatomic potentials | 네 가지 앙상블 모두 분포 안에서는 σ가 오차와 상관하지만, 외삽 영역에서는 σ가 평탄해지거나 감소한다. |
| `liu2026_ai_ready_finetuning_solid_solid_interfaces` | Liu et al. 2026 | An AI-Ready Fine-Tuning Framework for Accurate Machine-Learning Interatomic Potentials in Solid–Solid Battery Interfaces | 대표 구조와 사전학습 자료를 함께 쓴 모델은 단순 미세조정보다 힘 오차가 작았지만, 개정판 보충자료의 Na 계면 모사는 가열 중 폭주했다. |
| `liu2026_beyond_adam_optimizer_finetuning_mace_lbfgs_refinement` | Liu et al. 2026 | Beyond Adam: disentangling optimizer effects in the fine-tuning of atomistic foundation models | 같은 3BPA 분자에서 ScheduleFree의 힘 오차는 MACE에서는 Adam보다 작았지만 NequIP에서는 더 컸다. |
| `liu2026_finetuning_umlip_tutorial` | Liu et al. 2026 | Fine-tuning universal machine-learned interatomic potentials: A Tutorial on methods and applications | 세 MACE 파운데이션은 같은 하이퍼파라미터로 fine-tune해도 비슷한 정확도에 이르지만, 최적 설정은 계마다 다르다. |
| `makino2026_mlip_battery_materials_review` | Makino, …, Takamoto, Shinagawa, Asano, Nakayama 2026 | Machine-Learned Interatomic Potentials for Battery Materials: From Fundamental Methodology to Emerging Applications in Electrodes, Electrolytes, and Interfaces | 배터리 MLIP을 두 축으로 분류하고 147편을 정리했다. 정적 RMSE는 내삽 정확도만 잰다고 적었다. |
| `phuthi2026_mlip_ssb_perspective` | Phuthi et al. 2026 | Machine Learning Interatomic Potentials for Modeling Solid-State Batteries | 범용 퍼텐셜로 먼저 탐색하되, 정량 결론은 제일원리 계산이나 검증된 맞춤형·미세조정 퍼텐셜에 근거해야 한다. |
| `solovykh2026_mtp_pimd_ipi_active_learning_nqe_lih_si_thermal_expansion` | Solovykh et al. 2026 | Path-integral molecular dynamics with actively-trained and universal machine learning force fields | 같은 퍼텐셜을 써도 핵의 양자 운동을 포함하자 LiH의 열팽창은 실험에 가까워졌고 고전 계산이 놓친 Si의 저온 수축도 나타났다. |
| `tompa2026_finetuning_mlip_foundation_strategies` | Tompa & Varga-Umbrich 2026 | Fine-tuning MLIP foundation models: strategies for accuracy and transferability | 전략 선택보다 파운데이션 품질, E₀ 초기화, 안정적 학습이 먼저이고, 넓게 쓸 모델에서는 replay만 견고성을 지켰다. |
| `uma2026_family_of_universal_models_for_atoms` | Wood, Dzamba, Fu, Gao, Shuaibi, Barroso-Luque et al. 2026 | UMA: A Family of Universal Models for Atoms | MoLE로 활성 파라미터를 묶은 범용 MLIP 계열은 재료 벤치마크에서 최고 수준이지만, MD 검증은 에너지 보존까지다. |
| `wang2026_umlff_review_softening_forgetting_longrange` | Wang et al. 2026 | Universal machine learning force fields for materials simulation: from model construction to complex-system applications | 범용성은 힘장이 다룰 수 있는 화학·구조의 범위를 뜻하며, 확산이나 포논을 얼마나 잘 예측하는지는 해당 물성으로 따로 검증해야 한다. |
| `yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md` | Jaekyun Yoo, Suyeon Ju 2026 | Accelerating Equivariant Interatomic Potentials for Molecular Dynamics through Radial Tabulation and Kernel Fusion | 거리별 가중치를 표에서 읽고 합성곱 연산을 묶자 기존 모델의 힘 오차 수준을 유지하면서 계산 시간과 메모리 사용량이 줄었다. |
| `zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill` | Zhang et al. 2026 | Constructing machine learning interatomic potentials with minimum amount of ab initio data | 범용 MLIP는 평균 오차가 작아도 장벽과 확산계수를 크게 틀리며, 약 200개 DFT 파인튜닝과 NEP 증류로 이를 고칠 수 있다. |
