# 원자간 퍼텐셜(MLIP) 방법론

전해질 · 계면 · 장 `se-mlip` · 논문 32편 · 읽기 카드 32편

> 범용 MLIP의 정확도와 적용 범위, 미세조정, 불확실도 추정.

## 장 서문 — 범용 MLIP의 작은 정적 오차는 수송과 계면을 보증하지 않는다

*읽기 카드 32편을 엮어 쓴 글 · 항목 29개 중 29개 검증 통과 · 2026-12-23*

평형 근처 시험셋에서 범용 MLIP가 내는 작은 에너지와 힘 오차가 장벽, 확산계수, 표면, 계면 물성까지 이어지는지가 이 장 논문들이 공유하는 질문이다. 리뷰와 실측 논문 여럿은 정적 RMSE가 내삽 정확도만 잰다고 적었다. [근거: Makino, …, Takamoto, Shinagawa, Asano, Nakayama 2026 (`makino2026_mlip_battery_materials_review`); Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Focassio et al. 2025 (`focassio2024_umlip_surfaces_assessment`); Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`)]

범용 MLIP는 장벽, 표면 에너지, 계면 원자의 힘을 틀렸다. 수백 개 규모의 DFT로 미세조정하면 이 오차가 줄었다. [근거: Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Focassio et al. 2025 (`focassio2024_umlip_surfaces_assessment`); Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`)]

미세조정은 망각과 MD 불안정을 새로 부를 수 있다. 불확실도 전파는 정적 열역학 평균까지만 와 있고 수송계수에는 엄밀한 이론이 없다. [근거: Kim et al. 2026 (`kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl`); Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`); Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`); Imbalzano et al. 2020 (`imbalzano2021_committee_uq_md_thermodynamic_averages`); Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`)]

### 정적 오차와 물성의 간극

평균 오차가 작아도 이온 이동 물성은 크게 틀릴 수 있다. Zhang et al. 2026에서 MACE-MP-0는 세 전해질의 힘 RMSE가 0.16 eV/Å였다. 같은 모델의 CI-NEB 상대에너지 RRMSE는 ~22.8 %, Li 확산계수 RRMSE는 ~60.8 %였다. Wang et al. 2025는 fine-tune하지 않은 범용 모델의 LGPS 장벽이 DFT의 1/3 수준이었다고 적었다. Makino et al. 2026은 안정한 MD를 보증하는 힘 오차 기준이 없다고 정리했다. [근거: Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Makino, …, Takamoto, Shinagawa, Asano, Nakayama 2026 (`makino2026_mlip_battery_materials_review`)]

범용 MLIP가 확산을 어느 쪽으로 틀리는지는 논문마다 다르다. Wang et al. 2025는 범용 모델이 상온 확산을 과대평가한다고 적었다. Alghamdi et al. 2026에서 MACE-MPA-0는 LiF 속 Li의 Ea를 0.22 ± 0.015 eV로 DeePMD 기준 0.24 eV에 가깝게 냈지만, D는 450 K에서 49 % 낮게 냈다. Wang et al. 2026의 힘 투영 기울기는 Li₆PS₅Cl에서 모두 1보다 작고 BaTiO₃에서 모두 1보다 컸다. 원문은 두 시험의 원자 배치와 범함수가 달라 이 차이를 재료 차이만으로 설명할 수 없다고 적었다. 분자 쪽에서도 Kalikadien & Pidko 2026은 UMA의 집계 상관이 높아도 리간드별 에너지 순위가 자주 틀렸다고 보고했다. [근거: Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`); Wang et al. 2026 (`wang2026_umlff_review_softening_forgetting_longrange`); Kalikadien · Pidko 2026 (`kalikadien2026_uma_tm_catalyst_conformer_ranking`)]

### 표면과 계면의 오차

두 표면 벤치마크는 범용 MLIP가 표면 에너지를 대체로 낮게 낸다고 보고했다. Focassio et al. 2025는 단원소 표면에서 MACE의 γ RMSE를 0.4311 J m⁻²로 적었고, 이를 PES 연화와 연결했다. Mehdizadeh & Schindler 2025는 금속 화합물의 비이완 슬랩을 단일점으로 평가했다. 이 조건에서 오차 최저 모델의 MAE는 4.8 meV/Å²였고, 같은 구조를 MPtrj만으로 학습하면 2 – 4배 나빠졌다. UMA-m-1p1-OMAT24에서도 Cl 포함 표면 MAPE는 39.3 %였다. 검토 측은 자료 구성의 효과가 자료 양과 분리되지 않았다고 본다. [근거: Focassio et al. 2025 (`focassio2024_umlip_surfaces_assessment`); Mehdizadeh · Schindler 2025 (`mehdizadeh2025_umlip_cleavage_energy_benchmark`)]

계면에서는 총에너지가 맞아도 계면 원자의 힘이 틀린다. Agarwal et al. 2026은 오차가 계면 원자와 계면 수직 성분에 몰린다고 보고했다. 사전학습 영역 밖 원자의 평균 힘 오차는 114 meV/Å, 영역 안은 54 meV/Å였다. 반면 FIRE 미세조정을 제안한 Liu et al. 2026은 Li/Li₆PS₅Cl 구조 전체의 힘 RMSE를 43.02 meV/Å까지 낮췄다. 그러나 개정판 보충자료의 Na/Na₃SbS₄/Na 계면 궤적은 가열 중 ~50 fs 만에 폭주했고, 검토 측은 구조 전체의 평균 오차가 경계 부근의 오차를 가릴 수 있다고 본다. [근거: Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`)]

### 미세조정의 득과 실

수백 개 이하의 DFT로 미세조정하면 장벽과 확산 오차가 줄었다. Zhang et al. 2026에서 200개로 ELoRA 미세조정한 모델의 NEB RRMSE 평균은 7.10 %였다. Wang et al. 2025에서 훈련에 없던 Li₂B₂S₅의 zero-shot 에너지 MAE는 162.65 meV/atom이었고, 20 프레임 fine-tune 후 3.44 meV/atom이 되었다. Deng et al. 2025는 미세조정 후 NaSICON의 Ea가 0.27–0.30 eV로 실험값에 가까워졌다고 적었지만, 전도도 자체는 사전학습 모델이 실험값에 더 가까웠다. Alghamdi et al. 2026의 개선은 DeePMD 기준에 가까워진 것이며, 검토 측은 DFT 참값에 다가갔다고 말할 수 없다고 본다. [근거: Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Deng et al. 2025 (`deng2025_mlip_finetune_disordered_multicomponent_sse_liybc_halide`); Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`)]

미세조정은 표적 밖의 성능을 잃게 할 수 있다. Kim et al. 2026에서 단순 미세조정은 아지로다이트가 아닌 전해질의 확산계수 평균 절대 백분율 오차를 33 %에서 57 %로 키웠다. 옛 자료 복습과 가중치 제약을 결합한 reEWC는 같은 오차를 17 %로 낮췄다. Tompa & Varga-Umbrich 2026은 replay가 없는 방법에서 데이터를 늘릴수록 단거리 반발벽이 무너진 PES 구멍이 늘었다고 보고했다. 이들은 전략 차이보다 파운데이션 품질과 E₀ 초기화가 결과를 먼저 정한다고 적었다. Mazitov et al. 2025에서도 LoRA로 미세조정한 모델은 MAD test 성능이 기저 모델보다 크게 나빠졌다. [근거: Kim et al. 2026 (`kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl`); Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`); Mazitov et al. 2025 (`petmad2026_lightweight_universal_interatomic_potential_mad`)]

### 불확실도의 범위

모델 산포는 분포 안에서 오차의 순위를 매기는 데까지 쓸 수 있다. Carrete et al. 2023은 deep ensemble이 committee를 체계적으로 이기지 못했다고 적었다. 이 논문에서 SrTiO₃ bulk의 committee 불확실도와 오차의 Spearman 상관은 0.90이었다. Agarwal et al. 2026은 여섯 모델 위원회의 표준편차가 힘 오차와 상관했지만 유도량에서는 상관이 약했고, 실제 오차를 과소 추정했다고 보고했다. Kurniawan et al. 2026에서는 네 앙상블 모두 외삽 영역에서 σ가 평탄해지거나 줄었다. Grasselli et al. 2025는 모델 형태가 틀리면 멤버 전원이 같은 오답에 합의해 불확실도가 인위적으로 낮아진다고 적었다. [근거: Carrete et al. 2023 (`carrete2023_deep_ensembles_vs_committees`); Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); Kurniawan et al. 2026 (`kurniawan2025_comparative_ensemble_uq_nnip`); Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`)]

불확실도 전파는 정적 평균에서 멈춰 있다. Imbalzano et al. 2020은 보정한 committee 산포를 재가중과 선형화로 열역학 평균까지 전파했고, 물에서 보정계수 α = 2.1을 얻었다. 이 편향보정은 멤버가 최소 M = 4 있어야 성립한다. Grasselli et al. 2025는 스펙트럼과 수송계수에는 엄밀한 전파 이론이 없고 여러 궤적을 돌리는 무차별 방식뿐이라고 적었다. 같은 리뷰는 D-optimality의 외삽등급 γ와 능동학습 기준도 마할라노비스 거리 형태로 귀착된다고 정리했다. [근거: Imbalzano et al. 2020 (`imbalzano2021_committee_uq_md_thermodynamic_averages`); Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`)]

### 보존성과 계산 규모

정적 지표가 구분하지 못한 모델을 MD 에너지 보존성이 갈랐다. Chang et al. 2026에서 범용 MLIP 다섯 종의 Li₆PS₅Cl 계열 형성에너지 MAE는 모두 10 meV/atom 아래였다. 그러나 NVT MD에서는 비보존 모델 ORB v2와 EqV2만 총에너지가 단조 상승했다. Wood et al. 2026이 UMA에 대해 보인 MD 검증은 NVE 에너지 보존의 통과 여부뿐이며, 확산계수나 이온전도도 결과는 없다. 옵티마이저를 비교한 Liu et al. 2026에서는 힘 RMSE가 10.2 meV/Å로 더 작은 모델이 그래핀 위 물의 MD에서 순간 온도가 치솟았다. [근거: Chang et al. 2026 (`chang2026_performance_based_mlip_selection_sse`); Wood, Dzamba, Fu, Gao, Shuaibi, Barroso-Luque et al. 2026 (`uma2026_family_of_universal_models_for_atoms`); Liu et al. 2026 (`liu2026_beyond_adam_optimizer_finetuning_mace_lbfgs_refinement`)]

GNN 포텐셜의 계산 규모는 커졌지만, 이를 확인한 실험은 실행 방식 사이의 일치까지다. Park et al. 2024는 층마다 통신을 반복해 32-GPU 약스케일링에서 80 %↑ 효율을 얻었다. Yoo & Ju 2026에서 기존 텐서곱 가속 방식의 단계 시간은 JET-MLIPs의 1.5–5.9×였다. 검토 측은 이 논문의 Li₆PS₅Cl 확산계수 대조가 모델의 전도도 예측을 검증하지는 않는다고 본다. Phuthi et al. 2026은 벌크 확산 평가의 하한을 2 nm · 0.3 ns로, 계면 수송 평가의 하한을 15 nm/50 ns로 잡았다. [근거: Park et al. 2024 (`park2024_sevennet_parallel_gnn_md`); Jaekyun Yoo, Suyeon Ju 2026 (`yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md`); Phuthi et al. 2026 (`phuthi2026_mlip_ssb_perspective`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| MACE-MP-0 Li 확산계수 RRMSE, 세 전해질 | ~60.8 % | Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`) |
| 200개 파인튜닝 후 NEB RRMSE 평균 | 7.10 % | Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`) |
| MACE-MPA-0 D 과소평가, LiF 속 Li | 450 K 49 % / 500 K 42 % | Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`) |
| 단원소 표면 zero-shot γ RMSE | MACE 0.4311 · CHGNet 0.5247 · M3GNet 0.7075 J m⁻² | Focassio et al. 2025 (`focassio2024_umlip_surfaces_assessment`) |
| UMA-m Cl 포함 금속 표면 MAPE | 39.3 % | Mehdizadeh · Schindler 2025 (`mehdizadeh2025_umlip_cleavage_energy_benchmark`) |
| Li 금속 계면 영역 밖 원자 힘 오차 | 114 meV/Å | Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`) |
| reEWC 비아지로다이트 확산 MPE/MAPE | 0 / 17 % | Kim et al. 2026 (`kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl`) |

### 아직 열린 문제

- 범용 MLIP가 확산을 과대평가하는지 과소평가하는지가 갈린다. Wang et al. 2025는 상온 확산이 과대평가된다고 보았다. Alghamdi et al. 2026은 D가 낮게 나왔다고 보고했다. Mazitov et al. 2025는 범용 PET-MAD의 Li₃PS₄ 전도도가 전용 모델과 거의 같았다고 적었다. 시험한 모델, 학습 자료, 기준이 모두 달라 어느 조건에서 어느 방향이 나오는지는 정해지지 않았다. [근거: Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`); Mazitov et al. 2025 (`petmad2026_lightweight_universal_interatomic_potential_mad`); Wang et al. 2026 (`wang2026_umlff_review_softening_forgetting_longrange`)]
- 확산계수 같은 수송계수에 모델 불확실도를 전파하는 엄밀한 방법은 없다. 정적 재가중 방법은 동역학량을 다루지 않는다. 외삽 영역에서는 앙상블 σ 자체가 오차를 따라가지 못한다. [근거: Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`); Imbalzano et al. 2020 (`imbalzano2021_committee_uq_md_thermodynamic_averages`); Kurniawan et al. 2026 (`kurniawan2025_comparative_ensemble_uq_nnip`)]
- 계면 정확도를 어떤 지표로 판정할지가 비어 있다. 구조 전체의 힘 RMSE가 낮은 미세조정 모델도 계면 궤적에서 폭주했다. 다중음이온 계면의 안정성 순서는 어느 범용 모델도 다 맞히지 못했다. 액체 전해질 계면의 결합 모델에서도 결합이 끊어지는 구간의 힘은 검증되지 않았다. [근거: Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`); Hu, Liu, Fu … Yan, Yu, Xu 2026 (`hu2026_facto_acks2_charge_density_mlip_reactive_electrode_electrolyte_interface`)]
- 데이터가 충분할 때 미세조정이 처음부터 학습하기보다 나은지는 엇갈린다. 검토 측은 튜토리얼 Liu et al. 2026에서 데이터가 75–100%이면 scratch가 힘 오차에서 앞선다고 읽었다. Tompa & Varga-Umbrich 2026은 좁은 표적 하나에는 naive fine-tune이 가장 정확하다고 적었다. Zhang et al. 2026에서는 처음부터 학습한 모델의 MD가 무너졌다. [근거: Liu et al. 2026 (`liu2026_finetuning_umlip_tutorial`); Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`); Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Kim et al. 2026 (`kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl`)]

### 먼저 읽을 논문

1. Makino, …, Takamoto, Shinagawa, Asano, Nakayama 2026 (`makino2026_mlip_battery_materials_review`) — MLIP 분류 격자와 정적 RMSE의 한계를 정리한 리뷰라서 장 전체의 어휘를 먼저 잡아 준다.
2. Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`) — 평균 오차와 장벽, 확산 오차의 간극, 그리고 소량 미세조정의 효과를 한 논문에서 정량으로 보인다.
3. Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`) — UMA를 포함한 범용 모델 여섯 종이 고체 계면에서 어디서 틀리는지 보여 준다.
4. Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`) — Li₆PS₅Cl을 포함한 계에서 미세조정 전략, E₀ 초기화, 망각을 함께 비교한다.
5. Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`) — 앙상블, 능동학습, 전파의 범위를 한 식으로 묶어 불확실도 논문들을 읽을 틀을 준다.

## 이 장의 논문 (32편)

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
| `qu2026_chi0_empirical_scaling_laws_graph_free_mlip` | Qu, Kreiman et al. 2026 | χ0: Empirical Laws Guide Atomistic Modeling at Scale | 스케일링 법칙으로 키운 그래프 없는 트랜스포머 χ0는 분자와 촉매에서 UMA를 앞서지만, 무기 고체에서는 칸마다 이기고 진다. |
| `solovykh2026_mtp_pimd_ipi_active_learning_nqe_lih_si_thermal_expansion` | Solovykh et al. 2026 | Path-integral molecular dynamics with actively-trained and universal machine learning force fields | 같은 퍼텐셜을 써도 핵의 양자 운동을 포함하자 LiH의 열팽창은 실험에 가까워졌고 고전 계산이 놓친 Si의 저온 수축도 나타났다. |
| `tompa2026_finetuning_mlip_foundation_strategies` | Tompa & Varga-Umbrich 2026 | Fine-tuning MLIP foundation models: strategies for accuracy and transferability | 전략 선택보다 파운데이션 품질, E₀ 초기화, 안정적 학습이 먼저이고, 넓게 쓸 모델에서는 replay만 견고성을 지켰다. |
| `uma2026_family_of_universal_models_for_atoms` | Wood, Dzamba, Fu, Gao, Shuaibi, Barroso-Luque et al. 2026 | UMA: A Family of Universal Models for Atoms | MoLE로 활성 파라미터를 묶은 범용 MLIP 계열은 재료 벤치마크에서 최고 수준이지만, MD 검증은 에너지 보존까지다. |
| `wang2026_domain_oriented_universal_machine_learning_potential` | Wang et al. 2026 | Domain oriented universal machine learning potential enables fast exploration of chemical space of battery electrolytes | 전해질로 도메인을 좁힌 DeePMD 퍼텐셜이 전도도 최대 농도는 재현했지만, 절대값과 저온 수렴은 약하다. |
| `wang2026_umlff_review_softening_forgetting_longrange` | Wang et al. 2026 | Universal machine learning force fields for materials simulation: from model construction to complex-system applications | 범용성은 힘장이 다룰 수 있는 화학·구조의 범위를 뜻하며, 확산이나 포논을 얼마나 잘 예측하는지는 해당 물성으로 따로 검증해야 한다. |
| `yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md` | Jaekyun Yoo, Suyeon Ju 2026 | Accelerating Equivariant Interatomic Potentials for Molecular Dynamics through Radial Tabulation and Kernel Fusion | 거리별 가중치를 표에서 읽고 합성곱 연산을 묶자 기존 모델의 힘 오차 수준을 유지하면서 계산 시간과 메모리 사용량이 줄었다. |
| `zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill` | Zhang et al. 2026 | Constructing machine learning interatomic potentials with minimum amount of ab initio data | 범용 MLIP는 평균 오차가 작아도 장벽과 확산계수를 크게 틀리며, 약 200개 DFT 파인튜닝과 NEP 증류로 이를 고칠 수 있다. |
