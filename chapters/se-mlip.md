# 원자간 퍼텐셜(MLIP) 방법론

전해질 · 계면 · 장 `se-mlip` · 논문 22편 · 읽기 카드 22편

> 범용 MLIP의 정확도와 적용 범위, 미세조정, 불확실도 추정.

## 장 서문 — 범용 MLIP의 평균 오차는 이동 물성을 보증하지 않는다

*읽기 카드 22편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-06*

여기 모인 논문들의 공통 질문은 범용 MLIP의 낮은 평균 오차가 장벽, 확산계수, 계면 물성의 정확도까지 보증하느냐다. 답은 대체로 부정적이다. 범용 모델은 비평형 배치와 계면 원자에서 틀리고, 정적 지표가 같아도 MD에서는 모델이 갈린다. [근거: Makino, …, Takamoto, Shinagawa, Asano, Nakayama 2026 (`makino2026_mlip_battery_materials_review`); Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); Chang et al. 2026 (`chang2026_performance_based_mlip_selection_sse`); Wang et al. 2026 (`wang2026_umlff_review_softening_forgetting_longrange`)]

수백 개 DFT로 미세조정하면 오차가 줄어든다. 다만 그 검증은 대부분 벌크 계나 다른 MLIP를 기준으로 삼는 데 머문다. [근거: Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`); Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`); Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`); Liu et al. 2026 (`liu2026_finetuning_umlip_tutorial`)]

불확실도 추정은 정적 열역학 평균까지만 이론이 있다. 수송계수로 전파하는 이론은 없고, 앙상블 산포는 외삽 영역에서 오차를 따라가지 못한다. [근거: Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`); Imbalzano et al. 2020 (`imbalzano2021_committee_uq_md_thermodynamic_averages`); Kurniawan et al. 2026 (`kurniawan2025_comparative_ensemble_uq_nnip`); Carrete et al. 2023 (`carrete2023_deep_ensembles_vs_committees`)]

### 평균 오차와 이동 물성

범용 MLIP의 평균 오차는 이온 이동 물성의 오차를 드러내지 못한다. Zhang et al. 2026은 세 고체전해질에서 MACE-MP-0의 힘 RMSE가 0.16 eV/Å였는데도 Li 확산계수 RRMSE가 ~60.8 %였다고 보고했다. Wang et al. 2025는 원인을 평형 근처에 치우친 훈련 분포로 보았다. 같은 논문은 미세조정하지 않은 범용 모델의 LGPS 장벽이 DFT의 1/3 수준이어서 상온 확산이 과대평가된다고 적었다. Makino et al. 2026은 R²와 RMSE가 내삽 정확도만 재고, 안정한 MD를 보증하는 힘 오차 기준은 없다고 정리했다. [근거: Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Makino, …, Takamoto, Shinagawa, Asano, Nakayama 2026 (`makino2026_mlip_battery_materials_review`)]

오차의 방향은 모델과 계에 따라 갈린다. Alghamdi et al. 2026에서 MACE-MPA-0은 LiF 속 Li의 Ea를 기준에 가깝게 냈다. 그러나 D는 450 K에서 49 % 낮게 냈다. 이 방향은 Wang et al. 2025가 범용 모델에서 본 확산 과대평가와 반대다. Wang et al. 2026은 Li₆PS₅Cl에서 MPtrj 계열 체크포인트의 힘 투영 기울기가 0.63–0.87로 감쇠를 보였지만 BaTiO₃에서는 다섯 모델 모두 1보다 컸다고 적었고, 두 시험의 범함수와 배치가 달라 이 차이를 재료 탓으로만 돌릴 수 없다는 단서를 달았다. [근거: Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`); Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Wang et al. 2026 (`wang2026_umlff_review_softening_forgetting_longrange`)]

### 보존성과 MD 안정성

정적 지표가 비슷한 모델도 MD에서는 힘이 에너지의 기울기인지에 따라 갈린다. Chang et al. 2026에서 다섯 범용 모델의 Li₆PS₅Cl 형성에너지 MAE는 모두 10 meV/atom 아래여서 모델을 가르지 못했다. 같은 논문에서 비보존 모델 ORB v2와 EqV2만 NVT MD의 총에너지가 단조 상승했고, 보존 모델 SevenNet이 선택됐다. Mazitov et al. 2025에서도 힘을 직접 예측하는 head는 BMIM-Cl NVE에서 운동에너지가 폭주했다. Wood et al. 2026이 UMA에 보인 MD 검증은 NVE 에너지 보존의 통과 여부뿐이며, 힘을 직접 예측하는 UMA-L은 이 시험에서 실패했다. [근거: Chang et al. 2026 (`chang2026_performance_based_mlip_selection_sse`); Mazitov et al. 2025 (`petmad2026_lightweight_universal_interatomic_potential_mad`); Wood, Dzamba, Fu, Gao, Shuaibi, Barroso-Luque et al. 2026 (`uma2026_family_of_universal_models_for_atoms`)]

단거리 반발이 무너지는 것도 MD 불안정의 원인으로 지목된다. Zhang et al. 2026은 from scratch 모델이 두 원자가 가까워질 때 잘못 낮은 에너지를 내서 MD가 무너진다고 적었다. 원문은 파인튜닝 모델이 사전학습 모델의 매끄러운 단거리 PES를 물려받아 안정하다고 설명했다. Tompa & Varga-Umbrich 2026에서는 replay 없는 fine-tune이 데이터를 늘릴수록 NaCl의 PES 구멍을 늘렸고, replay 계열은 구멍을 파운데이션 수준 이하로 유지했다. Liu et al. 2026의 FIRE 개정판 SI에서는 파인튜닝이 짧은 거리 반발을 깎아 Li/LPSCl의 S–S 반발벽 높이가 DFT 127.4 eV에 비해 10.6 eV였다. [근거: Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`); Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`)]

### 계면이라는 적용 영역

범용 MLIP은 계면에서 총에너지보다 힘과 안정성 순서를 틀린다. Agarwal et al. 2026은 OMat24로 학습한 여섯 모델을 미세조정 없이 스물네 개 Li 금속/고체 계면에 적용했다. 총에너지 MAE는 < 15 meV/atom으로 대체로 맞았다. 사전학습 자료 밖 환경에 놓인 원자는 평균 힘 오차가 114 meV/Å로, 영역 안 원자의 54 meV/Å보다 컸다. 다중음이온 계면의 안정성 순서는 어느 모델도 다 맞히지 못했다. [근거: Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`)]

계면 미세조정의 효과는 계면을 가로지르는 결합 데이터와 검증 범위에 묶여 있다. Agarwal et al. 2026에서 슬랩 자료만으로 학습하면 힘 오차가 오히려 커졌다. 계면과 슬랩을 함께 넣어야 힘 MAE가 264.9에서 100.7 meV/Å로 줄었다. Liu et al. 2026의 FIRE 레시피는 replay로 여섯 계 모두에서 오차를 줄였지만 Li/Li₆PS₅Cl 힘 RMSE는 43.02 meV/Å에 머물렀고, 검토 측은 계면 정확도가 아직 증명되지 않았다고 본다. Choi et al. 2025는 계면 구성을 DFT로 다시 계산해 학습셋에 더한 SevenNet으로 Cu/비정질 TaₓN 접착을 다뤘지만, 검토 측은 조건당 세 번의 SMD로는 절대값과 미세한 차이를 조심해야 한다고 본다. Phuthi et al. 2026도 대부분의 파운데이션 퍼텐셜이 계면 데이터셋 없이 학습되었다고 적었다. [근거: Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`); Choi et al. 2025 (`choi2025_mlip_cu_taxn_interfacial_adhesion`); Phuthi et al. 2026 (`phuthi2026_mlip_ssb_perspective`)]

### 미세조정의 조건

소량의 DFT 미세조정은 여러 고체전해질에서 이동 물성의 오차를 줄인다. Zhang et al. 2026은 수백 개 DFT로 파인튜닝한 MACE의 NEB RRMSE 평균이 7.10 %로 내려갔다고 보고했다. Wang et al. 2025에서는 훈련에 없던 Li₂B₂S₅의 에너지 MAE가 zero-shot 162.65 meV/atom에서 적은 프레임 fine-tune 뒤 3.44 meV/atom이 되었다. Alghamdi et al. 2026도 소량 fine-tune으로 기준 대비 D 오차가 줄었다고 적었다. 검토 측은 그 개선이 보고된 고온 구간에 한정되고 더 낮은 온도에서는 과대평가로 뒤집힌다고 본다. [근거: Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`); Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`)]

결과를 먼저 정하는 것은 전략보다 출발점과 데이터 구성이라는 보고가 겹친다. Tompa & Varga-Umbrich 2026은 파운데이션 품질, E₀ 초기화, 하이퍼파라미터가 전략 차이보다 영향이 크다고 적었다. Alghamdi et al. 2026에서는 데이터 양보다 bulk와 침입형 구조의 비율이 D의 과대와 과소를 갈랐다. Liu et al. 2026의 튜토리얼에서는 LiGePS에서 고른 최적 설정을 다른 계로 옮기면 이득이 0–4%로 줄었다. 검토 측은 Mazitov et al. 2025의 LoRA 모델이 MAD 기저에서 에너지 기준 3–19배 나빠져 범용성이 사실상 사라진다고 본다. [근거: Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`); Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`); Liu et al. 2026 (`liu2026_finetuning_umlip_tutorial`); Mazitov et al. 2025 (`petmad2026_lightweight_universal_interatomic_potential_mad`)]

### 불확실도는 어디까지

직접 불확실도 공식은 하나의 식으로 묶이지만, 전파는 정적 평균에서 멈춘다. Grasselli et al. 2025는 선형회귀, GPR, 앙상블, D-optimality 외삽등급을 마할라노비스 거리 형태의 식 하나로 정리했다. Imbalzano et al. 2020은 committee 산포를 α로 보정하고 궤적 하나를 재가중해 열역학 평균의 오차를 냈으며, 물에서 α = 2.1이었다. 두 논문 모두 편향보정에 최소 M = 4 멤버가 필요하다고 적었고, Grasselli et al. 2025는 수송계수로 전파하는 엄밀한 이론이 없다고 적었다. 검토 측은 우리 UMA가 비선형 등변 GNN이라 Shapeev 2016의 선형 MTP 같은 설계행렬이 없고, 그래서 D-optimality 형 외삽 지표가 정의될 무대가 없다고 본다. [근거: Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`); Imbalzano et al. 2020 (`imbalzano2021_committee_uq_md_thermodynamic_averages`); Shapeev 2016 (`shapeev2016_moment_tensor_potentials`)]

앙상블 산포는 분포 안에서 오차와 상관하지만 외삽과 크기 해석에서는 믿기 어렵다. Carrete et al. 2023에서 deep ensemble은 committee를 체계적으로 이기지 못했고, SrTiO₃ bulk에서 committee 힘 불확실도와 오차의 Spearman 상관은 0.90이었다. Kurniawan et al. 2026은 다이아몬드 cold curve 같은 분포 밖 프로브에서 네 앙상블 모두 σ가 오차를 따라가지 못하고 오히려 줄었다고 보고했다. Agarwal et al. 2026의 여섯 모델 위원회도 힘 오차와 F r = 0.81로 상관했지만, 검토 측은 위원회 표준편차가 실제 오차를 과소 추정한다고 본다. Wilson et al. 2022의 배치 능동학습에서 검토 측은 그 이득이 정확도가 아니라 시드 간 재현성이라고 본다. [근거: Carrete et al. 2023 (`carrete2023_deep_ensembles_vs_committees`); Kurniawan et al. 2026 (`kurniawan2025_comparative_ensemble_uq_nnip`); Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`); Wilson et al. 2022 (`wilson2022_batch_active_learning_interatomic_potentials`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| MACE-MP-0 Li 확산계수 RRMSE, 세 전해질 | ~60.8 % | Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`) |
| 범용 MLIP 영역 밖 계면 원자 힘 오차 | 114 meV/Å | Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`) |
| Li₆PS₅Cl 형성에너지 MAE 최저(ORB v2) | 4.686 meV/atom | Chang et al. 2026 (`chang2026_performance_based_mlip_selection_sse`) |
| MACE-MPA-0의 LiF 속 D 과소평가 | 450 K 49 % / 500 K 42 % | Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`) |
| Li₂B₂S₅ zero-shot 에너지 MAE | 162.65 meV/atom | Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`) |
| Li/Li₆PS₅Cl 계면 힘 RMSE(FIRE) | 43.02 meV/Å | Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`) |
| CHGNet 힘 투영 기울기, Li₆PS₅Cl | 0.6269 | Wang et al. 2026 (`wang2026_umlff_review_softening_forgetting_longrange`) |
| UMA-S-1.1 WBM 힘 MAE | 62.8 meV/Å | Wood, Dzamba, Fu, Gao, Shuaibi, Barroso-Luque et al. 2026 (`uma2026_family_of_universal_models_for_atoms`) |

### 아직 열린 문제

- 확산계수 같은 수송계수에 모델 불확실도를 붙이는 방법은 아직 없다. Grasselli et al. 2025는 스펙트럼과 수송계수의 전파 이론이 없다고 적었고, Imbalzano et al. 2020의 재가중은 정적 배위평균만 다룬다. 우리가 지금 낼 수 있는 D 오차막대는 시드와 블록의 통계 오차막대이고 총 불확실도가 아니다. [근거: Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`); Imbalzano et al. 2020 (`imbalzano2021_committee_uq_md_thermodynamic_averages`)]
- 미세조정이 참값에 다가가는지는 기준의 문제로 남는다. Alghamdi et al. 2026의 기준은 같은 그룹의 DeePMD 모델이고, Mazitov et al. 2025의 비교는 PBEsol 참조 대비다. 검토 측 판단으로 Wang et al. 2025의 전도도는 다섯 계 중 네 계에서 실험보다 높다. Liu et al. 2026의 FIRE 전도도와 EIS의 일치는 Haven 비를 곱하는 선택에 기댄다. [근거: Alghamdi et al. 2026 (`alghamdi2026_finetuning_strategies_li_diffusion_mace`); Mazitov et al. 2025 (`petmad2026_lightweight_universal_interatomic_potential_mad`); Wang et al. 2025 (`wang2025_pretrained_deep_potential_sulfide_sse`); Liu et al. 2026 (`liu2026_ai_ready_finetuning_solid_solid_interfaces`)]
- 계면 오차의 원인은 아직 가려지지 않았다. 검토 측은 Agarwal et al. 2026의 다중음이온과 단일 음이온 구분이 Li와 접할 때 열역학적으로 안정한지와 완전히 겹친다고 본다. 그래서 결합의 복잡도와 반응 직전 계면의 희소성 중 어느 쪽이 원인인지 가를 수 없다. 시험된 계면에는 Li₆PS₅Cl 같은 황화인산염과 양극 쪽 계면이 없다. [근거: Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`)]
- UMA 자체의 동역학 검증은 비어 있다. Wood et al. 2026에는 확산계수와 이온전도도 결과가 없고, 1.1 버전 omat task의 이원자 곡선 병리는 부록에만 있다. Kalikadien & Pidko 2026은 UMA-s-1.1이 집계 R² 0.96–0.97을 내면서도 Mn 착물의 순위 신뢰율은 Mn 44 %라고 보고했지만, 이는 omol task의 single-point 결과다. Chang et al. 2026과 Wang et al. 2026은 UMA를 시험하지 않았다. [근거: Wood, Dzamba, Fu, Gao, Shuaibi, Barroso-Luque et al. 2026 (`uma2026_family_of_universal_models_for_atoms`); Kalikadien · Pidko 2026 (`kalikadien2026_uma_tm_catalyst_conformer_ranking`); Chang et al. 2026 (`chang2026_performance_based_mlip_selection_sse`); Wang et al. 2026 (`wang2026_umlff_review_softening_forgetting_longrange`)]

### 먼저 읽을 논문

1. Makino, …, Takamoto, Shinagawa, Asano, Nakayama 2026 (`makino2026_mlip_battery_materials_review`) — MLIP 분류 격자와 정적 오차가 내삽 정확도만 잰다는 장 전체의 전제를 한 번에 잡아 준다.
2. Zhang et al. 2026 (`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`) — 평균 오차와 장벽, 확산계수 오차의 격차를 수치로 보이고 미세조정과 증류까지 한 편에서 다룬다.
3. Agarwal et al. 2026 (`agarwal2026_umlip_applicability_domain_ssb_interfaces`) — 우리가 쓰는 UMA를 포함한 범용 모델을 계면에서 채점하고 적용 영역과 위원회 산포를 함께 따진다.
4. Tompa & Varga-Umbrich 2026 (`tompa2026_finetuning_mlip_foundation_strategies`) — 미세조정 결과를 정하는 전제(파운데이션 품질, E₀, replay)를 정리해 나머지 미세조정 논문을 읽는 기준이 된다.
5. Grasselli et al. 2025 (`grasselli2025_uncertainty_era_ml_atomistic`) — 불확실도 공식과 캘리브레이션, 전파의 한계를 한 어휘로 묶어 UQ 논문들을 견줄 틀을 준다.

## 이 장의 논문 (22편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `shapeev2016_moment_tensor_potentials` | Shapeev 2016 | Moment Tensor Potentials: A Class of Systematically Improvable Interatomic Potentials | 모멘트 텐서 축약 기저는 불변 다항식을 스팬하고 계수에 선형이어서, 텅스텐에서 GAP과 같은 힘 정확도를 훨씬 적은 기저와 짧은 시간으로 낸다. |
| `imbalzano2021_committee_uq_md_thermodynamic_averages` | Imbalzano et al. 2020 | Uncertainty estimation by committee models for molecular dynamics and thermodynamic averages | 보정한 committee 산포를 재가중과 선형화로 정적 열역학 평균까지 전파하고, 오차를 관측량 항과 퍼텐셜 항으로 나눈다. |
| `wilson2022_batch_active_learning_interatomic_potentials` | Wilson et al. 2022 | Batch active learning for accelerating the development of interatomic potentials | greedy 조건부 배치 능동학습은 평균 오차보다 시드 간 재현성을 크게 바꿔, 121개 계수가 약 2,000 구조에서 수렴했다. |
| `carrete2023_deep_ensembles_vs_committees` | Carrete et al. 2023 | Deep ensembles vs committees for uncertainty estimation in neural-network force fields: Comparison and application to active learning | deep ensemble은 같은 양을 잴 때 committee를 체계적으로 이기지 못했고, 학습 데이터 품질이 섞였을 때만 우위를 보였다. |
| `park2024_sevennet_parallel_gnn_md` | Park et al. 2024 | Scalable Parallel Algorithm for Graph Neural Network Interatomic Potentials in Molecular Dynamics Simulations | 통신 반경을 컷오프로 묶고 층마다 통신을 반복해 등변 GNN 포텐셜을 LAMMPS 다중 GPU MD로 확장했다. |
| `choi2025_mlip_cu_taxn_interfacial_adhesion` | Choi et al. 2025 | Atomistic Insights into Cu/Amorphous-Ta x N Interfacial Adhesion via Machine Learning Interatomic Potentials: Effects of Stoichiometry and Interface Construction | MLIP 기반 SMD와 Jarzynski 환산으로 Ta가 많고 섞임이 큰 계면일수록 Cu 접착이 강해짐을 보였다. |
| `grasselli2025_uncertainty_era_ml_atomistic` | Grasselli et al. 2025 | Uncertainty in the era of machine learning for atomistic modeling | MLIP 불확실도 정량화를 식 하나로 묶고, 수송계수 같은 시간의존 관측량으로의 전파 이론은 아직 없다고 정리한 Perspective다. |
| `petmad2026_lightweight_universal_interatomic_potential_mad` | Mazitov et al. 2025 | PET-MAD as a lightweight universal interatomic potential for advanced materials modeling | 범용 PET-MAD는 Li₃PS₄ 이온전도도를 포함한 여섯 사례에서 전용 모델과 가까운 관측량을 낸다. |
| `wang2025_pretrained_deep_potential_sulfide_sse` | Wang et al. 2025 | A pre-trained deep potential model for sulfide solid electrolytes with broad coverage and high accuracy | 황화물 전해질의 비평형 구조까지 DPA-2에 학습시키면 범용 MLIP의 장벽 과소평가와 확산 과대평가가 크게 준다. |
| `agarwal2026_umlip_applicability_domain_ssb_interfaces` | Agarwal et al. 2026 | Applicability Domain of Universal Machine Learning Interatomic Potentials at Solid-State Battery Interfaces | 사전학습 범용 MLIP은 단일 음이온 계면의 정성 스크리닝까지만 쓸 수 있고, 다중음이온 계면에는 계면 전용 자료가 필요하다. |
| `alghamdi2026_finetuning_strategies_li_diffusion_mace` | Alghamdi et al. 2026 | Comparing fine-tuning strategies for machine learning force fields in lithium-ion diffusion | 파운데이션 MACE는 LiF 속 Li의 Ea를 맞히지만 D는 크게 낮게 낸다. 소량 fine-tune이 그 오차를 줄이며, 결과는 데이터 조성이 좌우한다. |
| `chang2026_performance_based_mlip_selection_sse` | Chang et al. 2026 | Performance-Based Selection of Machine Learning Interatomic Potentials for Studying Solid-State Electrolytes | 정적 형성에너지 오차로는 범용 MLIP 다섯 종이 구분되지 않았고, MD 에너지 드리프트가 보존 모델 SevenNet을 고르게 했다. |
| `kalikadien2026_uma_tm_catalyst_conformer_ranking` | Kalikadien · Pidko 2026 | Performance of Meta’s Universal Model for Atoms across the Conformational and Configurational Space of Diverse Transition-Metal Catalysts | UMA-s-1.1은 DFT와 R² 0.96–0.97로 맞지만 리간드별 순위 신뢰율은 44–84 %에 그친다. |
| `kurniawan2025_comparative_ensemble_uq_nnip` | Kurniawan et al. 2026 | Comparative study of ensemble-based uncertainty quantification methods for neural network interatomic potentials | 네 가지 앙상블 모두 분포 안에서는 σ가 오차와 상관하지만, 외삽 영역에서는 σ가 평탄해지거나 감소한다. |
| `liu2026_ai_ready_finetuning_solid_solid_interfaces` | Liu et al. 2026 | An AI-Ready Fine-Tuning Framework for Accurate Machine-Learning Interatomic Potentials in Solid–Solid Battery Interfaces | replay를 더한 파인튜닝은 여섯 계 모두에서 오차를 줄였지만, 검증은 벌크 물성뿐이고 계면 정확도는 보이지 못했다. |
| `liu2026_finetuning_umlip_tutorial` | Liu et al. 2026 | Fine-tuning universal machine-learned interatomic potentials: A Tutorial on methods and applications | MACE 파운데이션 세 종을 같은 레시피로 미세조정하면 여러 계에서 오차가 줄지만, 최적 설정은 계마다 다르다. |
| `makino2026_mlip_battery_materials_review` | Makino, …, Takamoto, Shinagawa, Asano, Nakayama 2026 | Machine-Learned Interatomic Potentials for Battery Materials: From Fundamental Methodology to Emerging Applications in Electrodes, Electrolytes, and Interfaces | 배터리 MLIP을 두 축으로 분류하고 147편을 정리했다. 정적 RMSE는 내삽 정확도만 잰다고 적었다. |
| `phuthi2026_mlip_ssb_perspective` | Phuthi et al. 2026 | Machine Learning Interatomic Potentials for Modeling Solid-State Batteries | 파운데이션 퍼텐셜은 먼저 써 볼 도구이고, 설득력 있는 주장은 ab initio나 검증된 custom/fine-tuned MLIP에 기대야 한다. |
| `tompa2026_finetuning_mlip_foundation_strategies` | Tompa & Varga-Umbrich 2026 | Fine-tuning MLIP foundation models: strategies for accuracy and transferability | 전략 선택보다 파운데이션 품질, E₀ 초기화, 안정적 학습이 먼저이고, 넓게 쓸 모델에서는 replay만 견고성을 지켰다. |
| `uma2026_family_of_universal_models_for_atoms` | Wood, Dzamba, Fu, Gao, Shuaibi, Barroso-Luque et al. 2026 | UMA: A Family of Universal Models for Atoms | MoLE로 활성 파라미터를 묶은 범용 MLIP 계열은 재료 벤치마크에서 최고 수준이지만, MD 검증은 에너지 보존까지다. |
| `wang2026_umlff_review_softening_forgetting_longrange` | Wang et al. 2026 | Universal machine learning force fields for materials simulation: from model construction to complex-system applications | 범용 MLFF의 신뢰성은 과제마다 그 관측량으로 따로 검증해야 하고, Li₆PS₅Cl에서 본 힘 감쇠는 일반적 결과가 아니다. |
| `zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill` | Zhang et al. 2026 | Constructing machine learning interatomic potentials with minimum amount of ab initio data | 범용 MLIP는 평균 오차가 작아도 장벽과 확산계수를 크게 틀리며, 약 200개 DFT 파인튜닝과 NEP 증류로 이를 고칠 수 있다. |
