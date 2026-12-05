# 이온 수송 기구와 확산 해석

전해질 · 계면 · 장 `se-transport` · 논문 19편 · 읽기 카드 19편

> Li 이동 경로와 협동 운동, 그리고 MD에서 확산계수와 전도도를 믿을 수 있게 구하는 방법.

## 장 서문 — Li 전도는 경로 연결과 상관이 정하고 MD 값은 흔들린다

*읽기 카드 19편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-05*

Li가 어떤 경로로 움직이는지, 이웃 Li와 얼마나 함께 움직이는지가 첫째 질문이다. MD에서 확산계수와 전도도를 믿을 만하게 뽑는 방법이 둘째 질문이다. [근거: Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`); Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`); Maginn et al. 2019 (`maginn2019_best_practices_transport_selfdiffusivity_viscosity`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`)]

기전 쪽에서는 cage 사이 hop이 dc를 율속하고 음이온 무질서가 그 연결을 연다는 데 계산들이 모인다. [근거: Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`); Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Liang et al. 2025 (`liang2025_quasilayered_argyrodite_li_migration`); Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`)]

상관의 크기와 부호, 그리고 계산 σ와 실측 σ의 거리는 아직 계마다, 연구실마다 갈린다. [근거: Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); D. Cory Lynch 2026 (`lynch2026_greenkubo_mlip_conductivity_thesis`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`); Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`)]

### 병목과 무질서

장거리 전도는 가장 느린 연결 하나가 정한다는 그림이 서로 다른 방법에서 거듭 나온다. Dyre 2004의 random barrier model에서 dc 활성화에너지는 percolation cluster 위의 가장 큰 병목 장벽이다. Rao · Adams 2011은 bond-valence 경로 분석에서 Li₆PS₅X 세 조성 모두 cage 사이 연결이 가장 높은 장벽이라고 보였고, Li₆PS₅Cl의 값은 0.35 eV였다. Liang et al. 2025도 준층상 모델에서 cage 간 hop을 율속 단계로 지목했다. de Klerk et al. 2018은 β-Li₃PS₄에서 bc 면 사이 8d–8d 점프가 율속이며 600 K 장벽이 0.40 ± 0.02 eV라고 적었다. [근거: Dyre 2004 (`dyre2004_hopping_models_ion_conduction_noncrystals`); Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`); Liang et al. 2025 (`liang2025_quasilayered_argyrodite_li_migration`); de Klerk et al. 2018 (`deklerk2018_diffusion_analysis_md_beta_li3ps4`)]

음이온 무질서가 그 병목을 연다는 데는 계산들이 모이지만, 왜 여는지의 설명은 갈린다. Morgan 2021은 500 K AIMD에서 자리반전 50 % 배열만 장거리 확산을 보였고, 정렬 배열에서는 특정 자리 사이 경로가 끊긴다고 적었다. Kim et al. 2024와 Ou et al. 2026도 MTP-MD에서 무질서 배열이 빠르다는 같은 방향을 얻었다. 원인으로 Morgan 2021은 S 쪽 자리 밀림과 기하 좌절을, Ou et al. 2026은 S²⁻와 X⁻의 반경 불일치를, Liang et al. 2025는 Mayer 결합차수를 든다. Jeon et al. 2026은 음이온 정렬 상태로 본 Li₆₊ₓAs₁₋ₓSiₓS₅I에서 무질서 없이 폴리음이온 S의 전하만으로 전도도 상승을 설명한다. [근거: Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`); Liang et al. 2025 (`liang2025_quasilayered_argyrodite_li_migration`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`)]

### 상관과 Haven 비

계산된 Haven 비는 대체로 1보다 작아, tracer 기반 Nernst–Einstein 식이 σ를 과소평가하는 쪽을 가리킨다. Marcolongo · Marzari는 LGPS Car–Parrinello MD에서 골격 역류를 뺀 등방 평균 Haven 비를 0.42로 얻었다. 두 경로의 활성화에너지는 오차 안에서 같아, 원문은 상관이 장벽이 아니라 전치인자에 들어간다고 결론지었다. Lynch 2026은 Li₃.₂₅P₀.₇₅Si₀.₂₅O₄ Allegro MD에서 개별 모델 Haven 비를 0.53 ~ 1.03으로 보고했다. Fang · Jena 2022는 Haven 비의 역수 1.3과 1.5를 냈고, 검토 측은 이를 거의 1로 본다. [근거: Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); D. Cory Lynch 2026 (`lynch2026_greenkubo_mlip_conductivity_thesis`); Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`)]

부호와 크기는 계와 조건에 따라 갈리고, 협동 운동이 보인다는 사실만으로 빠른 전도를 말할 수도 없다. Jeon et al. 2026은 1000 K 단일 궤적에서 x=0의 Haven 비 1.83과 x=0.25–0.75의 0.53–0.77을 내, 조성에 따라 1의 위아래가 뒤집혔다. 액체계를 다룬 Zaby et al. 2026에서는 cross 항이 음수여서 NE가 참 σ를 1.3–2.1× 과대평가했다. argyrodite에서 실측된 Haven 비는 반대 방향이어서 이 결론을 고체전해질에 옮기면 안 된다. Morgan 2021은 확산하지 않는 정렬계에도 협동 운동이 있고, 갈림은 끈 길이 분포의 모양에서 난다고 적었다. [근거: Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`); Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`)]

### 회전 음이온의 몫

클러스터 음이온의 회전이 Li 수송을 이끄는지를 두고 Fang · Jena 2022와 Shin et al. 2026이 엇갈린다. Fang · Jena 2022는 회전이 Li 변위 뒤나 도중에 나타나므로 원인이 아니라 반응이라고 적었다. 같은 논문의 NEB에서 클러스터의 반응 이완은 장벽을 최대 80 % 낮췄다. Shin et al. 2026은 Li₅PS₄(BH₄)₂ AIMD에서 회전을 구속하면 500 K Li 확산계수가 2.0 – 3.0배 줄었다고 보고했다. 같은 논문의 고체 NMR에서 ⁷Li와 ¹¹B의 활성화에너지는 SE-high에서 0.27 vs 0.28 eV로 함께 움직였다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`)]

양쪽 모두 인과를 끝까지 가르지는 못했다. 검토 측은 Fang · Jena 2022의 Fig. 4b에서 오히려 회전이 Li 점프를 앞서고, 회전을 구속한 개입 실험도 없다고 지적한다. 검토 측은 Shin et al. 2026이 회전의 기여는 쟀지만 σ 향상의 주 원인이라는 기여도 분해는 하지 않았다고 본다. PS₄³⁻는 Shin et al. 2026의 AIMD에서 돌지 않았고 ³¹P 활성화에너지도 시료와 무관했다. 반면 Kim et al. 2024는 600 K에서 PS₄를 고정하면 disordered 배열의 D가 −50% 줄었지만 확산 순위는 배열이 정한다고 적었다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`)]

### D와 σ 뽑는 법

단일 궤적의 회귀 오차는 쓸 수 없고, 오차는 독립 궤적이나 관측된 홉 수에서 내야 한다는 데 방법론 논문들이 모인다. Pranami · Lamm 2015는 초기 속도만 다른 두 LJ 궤적이 신뢰구간이 겹치지 않는 MSD를 냈고, MSD 직선 회귀가 정규성과 등분산성을 어긴다고 보였다. He et al. 2018은 AIMD 확산계수의 상대표준편차를 유효 홉 수 N_eff로 쓰고, N_eff 50에서 52 %라고 적었다. Zaby et al. 2026에서 단일 궤적 분할의 표준오차는 1.33–1.52× 과소였다. McCluskey et al. 2025는 MSD 공분산을 해석적으로 모델링하면 궤적 하나로도 GLS급 오차막대를 얻는다고 보였지만, 검토 측은 검증계가 random walk와 확산이 빠른 LLZO뿐이라고 본다. [근거: Pranami · Lamm 2015 (`pranami2015_estimating_error_diffusion_coefficients_md`); He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`); McCluskey et al. 2025 (`mccluskey2025_accurate_diffusion_coefficients_uncertainties`)]

MSD 적합창은 값을 크게 흔들지만 객관적 기준은 없다. Maginn et al. 2019는 중간 구간을 정하는 객관적 방법을 모른다며 선택 방법과 그 변동폭을 보고하라고 요구했다. He et al. 2018은 하한을 MSD 0.5a², 상한을 0.7 t_tot 안쪽으로 두었고, 검토 측은 이 상한을 보수적 포락선으로 본다. Zaby et al. 2026에서 MSD 후반부 고정 적합은 σ를 최대 2.8× 낮게 만들었다. Lynch 2026은 같은 궤적에서 tracer는 수렴했지만 고온 full 전도도는 수렴하지 않았다고 적었다. [근거: Maginn et al. 2019 (`maginn2019_best_practices_transport_selfdiffusivity_viscosity`); He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`); D. Cory Lynch 2026 (`lynch2026_greenkubo_mlip_conductivity_thesis`)]

### 계산값과 실측값

실측 전도도 자체가 연구실마다 넓게 흩어져 계산값을 맞댈 기준이 흔들린다. Ohno et al. 2020에서 같은 배치 Li₆PS₅Cl의 σ₂₅는 여덟 데이터셋에서 0.44–2.98 mS cm⁻¹로 퍼졌다. Ea는 0.342–0.456 eV로 훨씬 덜 흩어졌다. 최댓값은 측정 중 315 MPa로 누른 연구실에서 나왔지만, 압력이 원인이라는 것은 SI의 해석이고 검토 측은 여덟 연구실로는 인과를 가를 수 없다고 본다. [근거: Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`)]

계산 σ의 절대값은 functional, 보정식, 입계 처리에 따라 크게 달라진다. Kim et al. 2024에서는 같은 스냅샷으로 학습한 MTP라도 optB88-vdw가 실험과 맞는 2.46을, PBE-D3(BJ)가 0.55를 냈다. Fang · Jena 2022와 같은 방법 계보는 양론 Li₆PS₅Cl을 실험보다 훨씬 낮게 보아, 검토 측은 클러스터 계 σ 절대값을 실험 예측으로 읽지 말라고 한다. Ou et al. 2026은 무질서 Li₆PS₅Cl에서 300 K 입계가 D를 0.44×로 줄이지만 µm 입도에서는 그 효과가 거의 사라진다고 적었다. 검토 측은 이 비가 GB 폭 2.5 nm 가정에 매인 역산값이라고 본다. [근거: Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| LGPS Haven 비, 등방 평균 | 0.42 | Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`) |
| Li₆PS₅Cl BV cage 간 장벽 | 0.35 eV | Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`) |
| 같은 배치 Li₆PS₅Cl의 연구실 간 σ₂₅ | 0.44–2.98 mS cm⁻¹ | Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`) |
| 산화물 MLIP-MD 모델별 Haven 비 | 0.53 ~ 1.03 | D. Cory Lynch 2026 (`lynch2026_greenkubo_mlip_conductivity_thesis`) |
| AIMD D의 RSD, N_eff 50 | 52 % | He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`) |
| 액체계 NE의 σ 과대평가 배율 | 1.3–2.1× | Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`) |
| BH₄⁻ 회전 구속 시 Li D 감소 | 2.0 – 3.0배 | Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`) |
| 무질서 Li₆PS₅Cl 입계/벌크 D, 300 K | 0.44× | Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`) |

### 아직 열린 문제

- 아지로다이트에서 Haven 비의 크기와 부호는 정해지지 않았다. 값은 LGPS 한 계, 클러스터 치환 두 계, Li₆₊ₓAs₁₋ₓSiₓS₅I의 1000 K 단일 궤적에서만 나왔고, Fang · Jena 2022는 Cl 계 값을 보고하지 않았다. [근거: Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`)]
- BH₄⁻ 회전이 σ 향상의 주 원인인지, Li 운동에 대한 반응인지는 Fang · Jena 2022와 Shin et al. 2026 사이에서 갈린 채 남아 있다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`)]
- 열욕이 늦게 쌓이는 교차상관을 지우는지는 확인되지 않았다. Maginn et al. 2019는 Langevin 같은 속도 무작위화 열욕을 강하게 걸면 D가 극적으로 낮아진다고 적었다. 검토 측은 이 때문에 우리 gen1 H_R 0.84가 1 쪽으로 치우쳤을 수 있다고 보고, box331에서 NVE 생산 세그먼트로 확인하자고 제안한다. [근거: Maginn et al. 2019 (`maginn2019_best_practices_transport_selfdiffusivity_viscosity`); Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`)]
- 무질서 배열을 바꿨을 때의 산포는 어느 기전 논문도 재지 않았다. Morgan 2021, Fang · Jena 2022, Ishikawa et al. 2025는 배열을 하나씩만 썼고, Pranami · Lamm 2015의 절차는 초기 속도만 바꾸므로 배열에서 오는 분산을 잡지 못한다. [근거: Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Ishikawa et al. 2025 (`ishikawa2025_site_percolation_cooperative_ion_conduction`); Pranami · Lamm 2015 (`pranami2015_estimating_error_diffusion_coefficients_md`)]

### 먼저 읽을 논문

1. Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`) — tracer 확산계수와 전하 확산계수를 가르는 정의와 Haven 비 규약이 이후 상관 논의의 출발점이다.
2. Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`) — cage 안 hop과 cage 간 hop의 위계를 처음 세운 출처라서 기전 논문들의 어휘를 먼저 익힐 수 있다.
3. Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`) — 음이온 무질서가 왜 장거리 확산을 여는지를 자리 전이와 끈 분석으로 보여 주는 기전의 중심 논문이다.
4. He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`) — AIMD 확산계수의 적합창과 통계 오차를 홉 수로 정리해, 다른 논문의 숫자를 얼마나 믿을지 판단하는 기준을 준다.
5. Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`) — 같은 시료의 실측 전도도가 연구실마다 얼마나 흩어지는지 알아야 계산값과 실험값의 비교를 읽을 수 있다.

## 이 장의 논문 (19편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `marcolongo_ionic_correlations_failure_nernst_einstein` | Marcolongo · Marzari | Ionic correlations and failure of Nernst-Einstein relation in solid-state electrolytes | LGPS에서 Li끼리의 속도 상관으로 D_σ가 D_tr보다 커서 tracer 기반 NE 식은 σ를 과소평가하지만 Ea는 두 경로가 같다. |
| `dyre2004_hopping_models_ion_conduction_noncrystals` | Dyre 2004 | Hopping models for ion conduction in noncrystals | 장벽만 무질서한 random barrier model 하나로 무질서 고체 이온 전도의 네 가지 보편 사실이 percolation에서 함께 설명된다. |
| `rao2011_argyrodite_se_studies_bvse` | Rao · Adams 2011 | Studies of lithium argyrodite solid electrolytes for all‐solid‐state batteries | 짧은 밀링과 어닐로 만든 Li₆PS₅Cl, Li₆PS₅Br은 10⁻³ S/cm급이고 I만 3–4 자릿수 낮으며, dc 전도는 cage 간 hop이 율속한다. |
| `pranami2015_estimating_error_diffusion_coefficients_md` | Pranami · Lamm 2015 | Estimating Error in Diffusion Coefficients Derived from Molecular Dynamics Simulations | MSD 회귀가 주는 오차는 가정 위반으로 무효다. 겹치지 않는 시간원점과 여러 독립 시뮬레이션의 D 표본으로 t-분포 신뢰구간을 내야 한다. |
| `deklerk2018_diffusion_analysis_md_beta_li3ps4` | de Klerk et al. 2018 | Analysis of Diffusion in Solid-State Electrolytes through MD Simulations, Improvement of the Li-Ion Conductivity in β-Li3PS4 as an Example | MD 궤적 하나에서 점프별 활성화에너지를 뽑아 β-Li₃PS₄의 율속 점프를 찾았고, Li 공공으로 그 점프를 여는 처방을 냈다. |
| `he2018_statistical_variances_diffusional_aimd` | He et al. 2018 | Statistical variances of diffusional properties from ab initio molecular dynamics simulations | AIMD 확산계수의 상대표준편차는 적합의 R²가 아니라 유효 홉 수 N_eff가 정하며, RSD = 3.43/√N_eff + 0.04로 쓸 수 있다. |
| `maginn2019_best_practices_transport_selfdiffusivity_viscosity` | Maginn et al. 2019 | Best Practices for Computing Transport Properties 1. Self-Diffusivity and Viscosity from Equilibrium Molecular Dynamics [Article v1.0] | D와 η의 EMD 계산은 표집 설계, 복제 부트스트랩, 적합 구간 선택의 보고를 갖출 때 재현 가능해진다. |
| `ohno2020_interlab_ionic_conductivity_argyrodite` | Ohno et al. 2020 | How Certain Are the Reported Ionic Conductivities of Thiophosphate-Based Solid Electrolytes? An Interlaboratory Study | 한 배치를 여덟 데이터셋이 재자 Li₆PS₅Cl의 σ₂₅는 0.44–2.98 mS cm⁻¹로 흩어졌고 Ea는 훨씬 덜 흩어졌다. |
| `morgan2021_anion_disorder_superionic_mechanism_li6ps5x` | Morgan 2021 | Mechanistic Origin of Superionic Lithium Diffusion in Anion-Disordered Li₆PS₅X Argyrodites | Li₆PS₅X의 빠른 Li 확산은 할로겐 종류가 아니라 4a·4c 자리의 S/X 무질서에서 온다고 원문은 적었다. |
| `fang2022_argyrodite_transport_beyond_paddlewheel` | Fang · Jena 2022 | Argyrodite-type advanced lithium conductors and transport mechanisms beyond paddle-wheel effect | SH⁻·BH₄⁻를 할로겐 자리에 넣은 argyrodite의 고전도는 paddle-wheel이 아니라 Li–Li 릴레이와 클러스터의 반응 이완에서 온다고 원문은 주장한다. |
| `kim2024_mtp_argyrodite_disorder_gb` | Kim et al. 2024 | Highly reliable and large-scale simulations of promising argyrodite solid-state electrolytes using a machine-learned moment tensor potential | optB88-vdw로 학습한 MTP가 자리 무질서에 따른 전도도를 재현했고, 입계에서는 Li이 정전기적으로 쌓여 확산이 느려진다. |
| `ishikawa2025_site_percolation_cooperative_ion_conduction` | Ishikawa et al. 2025 | Cooperative ion conduction enabled by site percolation in random substitutional crystals | 무질서 치환 결정의 장거리 이온전도는 운반이온 자리 침투망 위의 협동 밀어내기가 맡고, 그 문턱은 격자의 site-percolation 임계와 같다. |
| `liang2025_quasilayered_argyrodite_li_migration` | Liang et al. 2025 | Unraveling Lithium‐Ion Migration Mechanisms in Novel Quasi‐Layered Argyrodite Solid Electrolyte for All‐Solid‐State Battery | 4a/4c 음이온 자리 50% 무질서가 만든 준층상 골격에서 약하게 결합한 4c 할라이드가 Li를 놓아주어 층별로 다른 전도가 생긴다. |
| `mccluskey2025_accurate_diffusion_coefficients_uncertainties` | McCluskey et al. 2025 | Accurate Estimation of Diffusion Coefficients and their Uncertainties from Computer Simulation | 자유확산의 해석적 공분산 Σ′과 베이지안 회귀를 쓰면 복제 궤적 없이 GLS급 정밀도의 D*와 오차막대를 얻는다. |
| `jeon2026_concerted_li_motion_argyrodite_assi` | Jeon et al. 2026 | Unraveling the concerted motion of Li ions in argyrodite Li 6+ x As 1− x Si x S₅I solid electrolytes | Si가 폴리음이온 S를 전자 부화시켜 케이지간 협동 점프 빈도를 높이고, 협동의 양상은 조성과 무관하다. |
| `lynch2026_greenkubo_mlip_conductivity_thesis` | D. Cory Lynch 2026 | A Computational Investigation of Solid Electrolyte Materials Using First Principles and Machine Learning Methodologies | Allegro MLIP-MD로 full Green-Kubo 전도도를 구하니 Haven 비가 1보다 작았고, tracer 근사만으로는 부족했다. |
| `ou2026_microstructural_multiscale_fast_ion_transport` | Ou et al. 2026 | Microstructural insights into fast ion transport in solid electrolytes via multiscale modeling | 아지로다이트 입계는 느린 질서 Li₆PS₅I의 확산을 크게 높이고 빠른 무질서 Li₆PS₅Cl은 조금 늦추며, µm 입도에서는 그 효과가 거의 사라진다. |
| `shin2026_bh4_reorientation_li_transport_li6ps5x` | Shin et al. 2026 | Enhancing Li⁺ Ion Transport via Dynamic Coupling With Borohydride Reorientation in Li₆PS₅X Argyrodites | Li₆PS₅X의 4a·4d 자리에 넣은 BH₄⁻의 회전이 Li⁺ 수송에 기여함을 NMR과 AIMD로 보였으나, 주 원인인지는 가려지지 않았다. |
| `zaby2026_reliable_conductivity_estimates_md` | Zaby et al. 2026 | Lessons Learned on Obtaining Reliable Conductivity Estimates From Molecular Dynamics Simulations | Nernst–Einstein은 집단 σ를 과대평가하고, 단일 궤적 분할은 오차를, MSD 후반부 적합은 값을 과소평가한다. |
