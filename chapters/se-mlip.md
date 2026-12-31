# 원자간 퍼텐셜(MLIP) 방법론

전해질 · 계면 · 장 `se-mlip` · 논문 34편 · 읽기 카드 34편

> 범용 MLIP의 정확도와 적용 범위, 미세조정, 불확실도 추정.

## 장 서문 — 범용 MLIP의 정적 오차는 수송 물성을 보증하지 않는다

*읽기 카드 34편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-31*

범용 MLIP은 벌크 평형 근처의 에너지와 힘을 잘 맞힌다. 그러나 장벽, 확산계수, 표면과 계면 에너지에서는 계통 오차를 낸다. [근거: Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Focassio et al. 2025 (`focassio2024_umlip_surfaces_assessment`); Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`)]

수백 개 DFT 구조로 미세조정하면 이 오차가 크게 준다. 대가로 사전학습 영역의 망각이나 단거리 반발벽의 약화가 따를 수 있다. [근거: Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Kim et al. 2026 (`kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl`); Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`); Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`)]

앙상블 불확실도는 학습 분포 안에서만 오차를 따른다. 확산계수 같은 수송계수로 불확실도를 전파하는 이론은 아직 없다. [근거: Kurniawan et al. 2026 (`kurniawan2025_comparative_ensemble_uq_nnip`); Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`); Imbalzano et al. 2020 (`imbalzano2021_committee_uq_md_thermodynamic_averages`)]

### 정적 오차와 물성

평균 힘 오차가 작아도 장벽, 확산, MD 안정성은 따로 틀린다. Zhang et al. 2026에서 MACE-MP-0은 AIMD 시험 세트의 평균 오차가 작았다. 그러나 CI-NEB 상대에너지 RRMSE는 ~22.8 %, Li 확산계수 RRMSE는 ~60.8 %였다. Chang et al. 2026에서는 범용 모델 다섯 종의 형성에너지 MAE가 모두 10 meV/atom 아래여서 모델이 구분되지 않았고, NVT MD에서 비보존 모델 ORB v2와 EqV2만 총에너지가 단조 상승했다. Liu et al. 2026(옵티마이저)에서는 힘 RMSE가 10.2 meV/Å로 더 작은 모델이 그래핀 위 물 MD에서 순간 온도가 치솟았다. Makino et al. 2026은 R²와 RMSE가 내삽 정확도만 재고, 안정한 MD를 보증하는 힘 오차 기준은 없다고 적었다. [근거: Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Chang et al. 2026 (`chang2026_performance_based_mlip_selection_sse`); Liu et al. 2026 (`liu2026_beyond_adam_optimizer_finetuning_mace_lbfgs_refinement`); Makino, …, Takamoto, Shinagawa, Asano, Nakayama 2026 (`makino2026_mlip_battery_materials_review`)]

수송 계산의 결과는 퍼텐셜뿐 아니라 셀 크기와 궤적 조건에도 묶인다. Phuthi et al. 2026은 벌크 확산 평가의 출발점을 2 nm · 0.3 ns로 잡았다. 또 이 하한에 닿는 것이 확산계수의 수렴을 뜻하지는 않는다고 적었다. Zhang et al. 2026에서 LYC 상온 전도도는 대형셀이 ~0.3 mS/cm, 소형셀이 ~2.0 mS/cm로 갈렸다. Deng et al. 2025의 할라이드 순위와 Chang et al. 2026의 Li₆PS₅Cl 전도도는 조건마다 궤적이나 시드 하나에 기대고, Wood et al. 2026의 UMA 원문도 MD 검증을 NVE 에너지 보존의 통과 여부까지만 보였다. [근거: Phuthi et al. 2026 (`phuthi2026_mlip_ssb_perspective`); Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Deng et al. 2025 (`deng2025_mlip_finetune_disordered_multicomponent_sse_liybc_halide`); Chang et al. 2026 (`chang2026_performance_based_mlip_selection_sse`); Wood, Dzamba, Fu, Gao, Shuaibi, Barroso-Luque et al. 2026 (`uma2026_family_of_universal_models_for_atoms`)]

### 연화의 방향

여러 편이 범용 MLIP의 퍼텐셜 에너지면이 무르다고 진단한다. Wang et al. 2025는 미세조정하지 않은 범용 모델의 LGPS 장벽이 DFT의 1/3 수준이라고 적었다. 같은 논문은 이 모델들이 상온 확산을 과대평가한다고 보고했다. Kim et al. 2026은 평형 근처 구조를 주로 배운 모델이 고에너지 구조의 힘을 과소평가하는 현상을 연화라고 부른다. Wang et al. 2026(힘 투영)에서 Li₆PS₅Cl 궤적의 힘 투영 기울기는 SevenNet-0이 0.8438, Orb-v3가 0.9810으로 모두 1보다 작았고, Focassio et al. 2025도 표면 에너지의 과소평가를 이 연화와 연결했다. [근거: Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Kim et al. 2026 (`kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl`); Wang et al. 2026 (`wang2026_umlff_review_softening_forgetting_longrange`); Focassio et al. 2025 (`focassio2024_umlip_surfaces_assessment`)]

오차의 방향은 계와 모델에 따라 뒤집힌다. Alghamdi et al. 2026에서 MACE-MPA-0은 LiF 속 침입형 Li의 Ea를 0.22 ± 0.015 eV로 DeePMD 기준 0.24 eV에 가깝게 냈지만, 450 K 확산계수는 49 % 낮게 냈다. 이 기준은 DFT가 아니라 같은 그룹의 DeePMD 모델이다. Wang et al. 2026(힘 투영)에서 같은 모델들의 BaTiO₃ 힘 투영 기울기는 1.03–1.08로 모두 1보다 컸다. 원문은 두 시험의 범함수와 원자 배치가 달라 이 반전을 재료 차이만으로 설명할 수 없다고 적었다. [근거: Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`); Wang et al. 2026 (`wang2026_umlff_review_softening_forgetting_longrange`); Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`)]

### 미세조정의 득실

적은 DFT 자료로 미세조정하면 장벽과 확산계수 오차가 크게 준다. Zhang et al. 2026에서 수백 개 DFT로 미세조정한 MACE의 NEB RRMSE 평균은 7.10 %, 확산계수 RRMSE 평균은 13.22 %였다. Wang et al. 2025에서 훈련에 없던 Li₂B₂S₅의 에너지 MAE는 스무 프레임 미세조정 뒤 162.65에서 3.44 meV/atom으로 내려갔다. Alghamdi et al. 2026에서는 데이터 양보다 bulk와 침입형 구조의 비율이 확산계수를 갈랐고, Tompa·Varga-Umbrich 2026은 전략 선택보다 파운데이션 품질과 E₀ 초기화가 결과를 먼저 정한다고 적었다. 기반 모형은 얼려 둔 채 그 라벨만으로 작은 퍼텐셜을 새로 학습한 Zhou et al. 2026에서는 전해질의 Li⁺ 활성화 에너지가 DFT 라벨로 학습한 쪽과 평균 0.030 eV 달랐지만, 물의 성질과 상전이 온도는 어느 모형을 교사로 삼느냐에 따라 갈렸다. [근거: Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`); Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`); Zhou et al. 2026 (`zhou2026_fmkd_foundation_model_knowledge_distillation_nep_md`)]

미세조정의 대가는 사전학습 영역의 망각과 단거리 반발벽의 붕괴로 나타난다. Mazitov et al. 2025에서 Li₃PS₄ LoRA 모델의 MAD 에너지 MAE는 129.4로 기저 15.1보다 나빠졌다. Kim et al. 2026과 Tompa·Varga-Umbrich 2026은 옛 자료를 복습하는 replay가 사전학습 성능을 지킨다고 보고했다. Tompa·Varga-Umbrich 2026에서 replay 없는 naive 미세조정은 NaCl의 PES 구멍 비율을 50 GPa에서 34.4%까지 올렸다. 반면 Zhang et al. 2026은 미세조정 모델이 사전학습 모델의 매끄러운 단거리 PES를 물려받아 from scratch 모델보다 MD가 안정하다고 적었다. [근거: Mazitov et al. 2025 (`petmad2026_lightweight_universal_interatomic_potential_mad`); Kim et al. 2026 (`kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl`); Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`); Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`)]

### 표면과 계면의 오차

범용 MLIP의 표면 에너지 오차는 학습 자료에 따라 크게 달라진다. Focassio et al. 2025에서 MP 단원소 표면의 zero-shot γ RMSE는 MACE가 0.4311 J m⁻²로 가장 작았고, 세 모델 모두 대부분 과소평가했다. Mehdizadeh·Schindler 2025에서 OMat24로 학습한 대형 모델은 금속 벽개 에너지 MAE를 4.8 meV/Å²까지 낮췄다. 그러나 UMA-m-1p1-OMAT24의 Cl 포함 표면 MAPE는 39.3 %였다. 원문은 자료 구성이 구조보다 중요하다고 결론지었지만, 검토 측은 자료 양의 효과와 분리되지 않았다고 본다. [근거: Focassio et al. 2025 (`focassio2024_umlip_surfaces_assessment`); Mehdizadeh · Schindler 2025 (`mehdizadeh2025_umlip_cleavage_energy_benchmark`)]

계면에서는 총에너지보다 계면 원자의 힘이 먼저 틀린다. Agarwal et al. 2026에서 여섯 모델의 총에너지 MAE는 < 15 meV/atom이었지만, 힘 오차는 계면 원자와 계면 수직 성분에 몰렸다. 사전학습 자료의 적용 영역 밖 원자의 평균 힘 오차는 114 meV/Å로 영역 안의 54 meV/Å보다 컸다. Liu et al. 2026(FIRE)에서 미세조정 모델은 구조 전체의 힘 오차를 줄였지만, Na/Na₃SbS₄/Na 계면 궤적은 가열 초기에 폭주했다. 검토 측은 원자 대부분이 벌크 환경에 있어 구조 전체의 힘 오차가 경계 부근 오차를 가릴 수 있다고 본다. [근거: Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`)]

### 불확실도의 한계

앙상블 산포는 학습 분포 안에서만 오차를 따른다. Carrete et al. 2023에서 deep ensemble은 committee를 체계적으로 이기지 못했고, SrTiO₃ bulk에서 committee의 불확실도와 오차의 Spearman 상관은 0.90이었다. Kurniawan et al. 2026에서는 네 앙상블 모두 분포 밖 cold curve에서 σ가 평탄해지거나 줄었고, 검토 측은 특징공간 PCA만 분포 밖을 잡았다고 본다. Agarwal et al. 2026의 여섯 모델 위원회에서 표준편차와 힘 오차의 상관은 F r = 0.81이었지만, 검토 측은 위원회 표준편차가 실제 오차를 과소 추정한다고 본다. Carrete et al. 2023의 결론도 불확실도를 같은 퍼텐셜 안의 순위로만 쓰고 신뢰구간으로 읽지 말라는 것이다. 위원회 대신 DFT와의 에너지 차를 직접 예측한 You et al. 2026의 모형도 비정질에서는 R²가 0.051에 그쳐, 상황마다 라벨 50개로 다시 맞춰야 했다. [근거: Carrete et al. 2023 (`carrete2023_deep_ensembles_vs_committees`); Kurniawan et al. 2026 (`kurniawan2025_comparative_ensemble_uq_nnip`); Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); You et al. 2026 (`you2026_scenario_adaptive_training_set_mlip_li2zrcl6_deepmd`)]

불확실도를 관측량으로 옮기는 이론은 정적 열역학 평균에서 멈춰 있다. Imbalzano et al. 2020은 보정한 committee 산포를 재가중과 선형화로 g(r)과 융점 같은 정적 평균까지 전파했고, 액체 물에서 보정계수는 α = 2.1이었다. Grasselli et al. 2025는 직접 불확실도 공식이 모두 마할라노비스 거리의 변형이라고 정리했고, 편향보정 캘리브레이션에 최소 M = 4 멤버가 필요하다고 적었다. 같은 리뷰는 수송계수에는 엄밀한 전파 이론이 없고 여러 궤적을 돌리는 무차별 방식뿐이라고 적었다. Wilson et al. 2022의 배치 능동학습도 검토 측 판단으로는 더 정확한 퍼텐셜이 아니라 시드 사이에서 더 재현적인 퍼텐셜을 만들었다. 거꾸로 You et al. 2026의 고르기는 에너지 RMSE를 다른 여섯 방법보다 크게 낮췄지만 되풀이 산포는 싣지 않았다. [근거: Imbalzano et al. 2020 (`imbalzano2021_committee_uq_md_thermodynamic_averages`); Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`); Wilson et al. 2022 (`wilson2022_batch_active_learning_interatomic_potentials`); You et al. 2026 (`you2026_scenario_adaptive_training_set_mlip_li2zrcl6_deepmd`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| MACE-MP-0 Li 확산계수 RRMSE(세 계) | ~60.8 % | Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`) |
| 미세조정 후 확산계수 RRMSE 평균 | 13.22 % | Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`) |
| MACE-MPA-0 D 과소평가(LiF) | 450 K 49 % / 500 K 42 % | Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`) |
| SevenNet-0 힘 투영 기울기(Li₆PS₅Cl) | 0.8438 (고힘 0.8740) | Wang et al. 2026 (`wang2026_umlff_review_softening_forgetting_longrange`) |
| zero-shot 표면 γ RMSE(MP 단원소) | MACE 0.4311 · CHGNet 0.5247 · M3GNet 0.7075 J m⁻² | Focassio et al. 2025 (`focassio2024_umlip_surfaces_assessment`) |
| 적용 영역 밖 계면 원자 힘 오차 | 114 meV/Å | Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`) |
| naive 미세조정 RSS 구멍 비율(NaCl) | 34.4% | Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`) |
| reEWC D 오차(비아지로다이트 전해질) | 0 / 17 % | Kim et al. 2026 (`kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl`) |

### 아직 열린 문제

- 범용 MLIP이 이온 확산을 과대평가하는지 과소평가하는지는 카드끼리 엇갈린다. Wang et al. 2025는 과대평가를, Alghamdi et al. 2026은 과소평가를 보고했고, 두 편은 기준 계산과 계가 다르다. 어느 편도 UMA를 시험하지 않았고, Wood et al. 2026의 UMA 원문에는 확산계수 검증이 없다. [근거: Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`); Wood, Dzamba, Fu, Gao, Shuaibi, Barroso-Luque et al. 2026 (`uma2026_family_of_universal_models_for_atoms`)]
- 수송계수에 모델 불확실도를 붙이는 방법은 아직 없다. Imbalzano et al. 2020과 Grasselli et al. 2025의 전파는 정적 평균까지이고, 우리 보고량 D_rel도 전파 이론이 없는 자리에 놓인다. [근거: Imbalzano et al. 2020 (`imbalzano2021_committee_uq_md_thermodynamic_averages`); Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`)]
- 황화물 전해질 계면과 다중음이온 계면의 정확도는 시험되지 않았거나 실패했다. Agarwal et al. 2026에서 다중음이온 계면의 안정성 순서를 다 맞힌 모델은 없었고, Li₆PS₅Cl 같은 황화인산염 계면은 시험 범위 밖이었다. Liu et al. 2026(FIRE)은 계면층만의 힘 오차와 접착일을 제시하지 않았다. [근거: Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`)]
- 미세조정의 이득이 다른 아키텍처와 사전학습 분포로 일반화되는지는 열려 있다. Tompa·Varga-Umbrich 2026의 실험은 모두 MACE이고, Liu et al. 2026(튜토리얼)은 사전학습 분포의 성능 유지를 재지 않았다. Kim et al. 2026은 방법마다 미세조정을 한 번만 했다. [근거: Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`); Liu et al. 2026 (`liu2026_finetuning_umlip_tutorial`); Kim et al. 2026 (`kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl`)]

### 먼저 읽을 논문

1. Makino, …, Takamoto, Shinagawa, Asano, Nakayama 2026 (`makino2026_mlip_battery_materials_review`) — 배터리 MLIP의 분류 격자와 정적 오차의 한계를 한 번에 정리해 장 전체의 지도가 된다.
2. Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`) — 범용 모델의 장벽과 확산 오차를 수치로 보이고 소량 미세조정으로 고치는 과정을 한 편에 담았다.
3. Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`) — UMA를 포함한 범용 모델을 계면에 적용해 힘 오차가 어디에 몰리는지 보인다.
4. Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`) — Li₆PS₅Cl을 포함해 미세조정 전략, 파운데이션 품질, 망각을 함께 비교한다.
5. Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`) — 불확실도 공식을 하나로 묶고 수송계수 전파가 비어 있다는 판정선을 준다.

## 이 장의 논문 (34편)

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
| `you2026_scenario_adaptive_training_set_mlip_li2zrcl6_deepmd` | You et al. 2026 | Scenario-Adaptive Learning Enables Generalizable Machine-Learning Potential across Complex Solid-State Electrolytes | 퍼텐셜이 크게 틀릴 구조를 예측해 200 라벨을 더하면, 다른 여섯 고르기로 더한 것보다 에너지, 힘, 비리얼 오차가 모두 작다. |
| `zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill` | Zhang et al. 2026 | Constructing machine learning interatomic potentials with minimum amount of ab initio data | 범용 MLIP는 평균 오차가 작아도 장벽과 확산계수를 크게 틀리며, 약 200개 DFT 파인튜닝과 NEP 증류로 이를 고칠 수 있다. |
| `zhou2026_fmkd_foundation_model_knowledge_distillation_nep_md` | Zhou et al. 2026 | Foundation-model knowledge distillation for high-throughput molecular dynamics across materials and interfaces | 교사로 삼은 기반 모형의 라벨만으로 학습한 퍼텐셜은 전해질의 Li⁺ 확산에서 DFT로 학습한 것에 가깝지만, 물과 상전이에서는 교사에 따라 답이 갈린다. |
