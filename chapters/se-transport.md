# 이온 수송 기구와 확산 해석

전해질 · 계면 · 장 `se-transport` · 논문 26편 · 읽기 카드 26편

> Li 이동 경로와 협동 운동, 그리고 MD에서 확산계수와 전도도를 믿을 수 있게 구하는 방법.

## 장 서문 — 무질서가 Li 경로를 잇고, 전도도 값은 통계가 흔든다

*읽기 카드 20편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-07 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

고체전해질에서 Li가 어떤 경로로 움직이고 몇 개가 함께 움직이는지가 첫 질문이다. MD에서 확산계수와 전도도를 믿을 만하게 뽑는 방법이 둘째 질문이다. [근거: Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`); Pranami · Lamm 2015 (`pranami2015_estimating_error_diffusion_coefficients_md`); Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`)]

기전 쪽에서는 cage 사이 hop이 dc 전도를 율속하고, 음이온 자리 무질서가 그 경로를 이어 준다는 그림이 여러 방법에서 거듭 나왔다. [근거: Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`); Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Liang et al. 2025 (`liang2025_quasilayered_argyrodite_li_migration`); Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`)]

반면 Haven 비의 크기와 부호, 회전 음이온의 인과, 전도도 절대값은 아직 흔들린다. 이 값들은 단일 궤적이나 단일 배열에 기댄 경우가 많다. [근거: Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); D. Cory Lynch 2026 (`lynch2026_greenkubo_mlip_conductivity_thesis`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`); Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`)]

### NE 식은 맞는가

tracer 확산계수를 Nernst–Einstein 식에 넣는 관행은 이온 사이 상관을 버린다. 그렇게 생기는 오차의 방향은 계마다 반대로 나왔다. Marcolongo · Marzari는 LGPS에서 골격 역류를 뺀 Haven 비가 등방 평균 0.42, c축 0.36이어서 NE 식이 σ를 과소평가한다고 적었다. Zaby et al. 2026은 이온액체와 LiFSI/DME에서 cross 항이 음수여서 NE가 참 전도도를 1.3–2.1× 과대평가했다고 적었다. 검토 측은 Zaby et al. 2026의 과대 결론을 argyrodite로 옮길 수 없다고 본다. 실측 Haven 비가 반대 부호라는 것이 그 이유다. [근거: Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`)]

argyrodite와 그 이웃 계에서 보고된 Haven 비는 값이 흩어져 있고 통계 근거도 얇다. Fang · Jena 2022는 클러스터 치환 계에서 Haven 비의 역수 두 값만 온도와 오차 없이 적었고, 검토 측은 이를 거의 1로 본다. Jeon et al. 2026은 1000 K 단일 궤적에서 x>0의 Haven 비를 0.53–0.77로 냈다. 검토 측은 x=0의 집단 MSD가 확산 거동이 아니라고 읽는다. Lynch 2026은 산화물 Li₃.₂₅P₀.₇₅Si₀.₂₅O₄에서 개별 모델의 Haven 비가 0.53 ~ 1.03이라 tracer 근사가 불충분하다고 적었고, de Klerk et al. 2018은 Haven 비를 1로 가정만 했다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); D. Cory Lynch 2026 (`lynch2026_greenkubo_mlip_conductivity_thesis`); de Klerk et al. 2018 (`deklerk2018_diffusion_analysis_md_beta_li3ps4`)]

### 무엇이 경로를 잇나

dc 전도를 정하는 것은 cage 안 hop이 아니라 cage 사이 연결이라는 점에 여러 논문이 모인다. Rao · Adams 2011은 bond-valence 분석에서 Li₆PS₅Cl의 cage 간 연결이 0.35 eV로 가장 높은 장벽이라고 적었다. Morgan 2021은 500 K AIMD에서 자리반전 50 % 배열만 장거리 확산을 보였다고 적었다. 정렬 배열에서는 특정 자리 사이 전이가 끊겨 Li가 닫힌 궤도에 갇혔다. Kim et al. 2024의 MTP도 ordered는 느리고 disordered는 빠른 경향을 재현했고, 두 쪽의 σ는 3–4자릿수 벌어졌다. de Klerk et al. 2018은 β-Li₃PS₄에서 bc 면 사이 8d–8d 점프가 율속이고, Li 공공이 이 점프를 연다고 적었다. [근거: Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`); Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); de Klerk et al. 2018 (`deklerk2018_diffusion_analysis_md_beta_li3ps4`)]

무질서가 경로를 여는 이유는 논문마다 다른 언어로 설명된다. Dyre 2004는 넓은 장벽 분포에서 percolation cluster 위의 가장 큰 병목 장벽이 dc 활성화에너지를 정한다고 보였다. Ishikawa et al. 2025는 무질서 rock-salt에서 운반이온 자리가 침투망을 이루는 x 0.2 부근에서 전도도가 급등한다고 적었다. 기전의 원인으로 Morgan 2021은 S 쪽 자리 밀림과 기하 좌절을 들었고, Liang et al. 2025는 Cl–Li 결합차수가 S–Li보다 작다는 점을, Ou et al. 2026은 S²⁻와 X⁻의 반경 불일치를 들었다. 검토 측은 Dyre 2004와 Ishikawa et al. 2025에서 수치가 아니라 개념만 결정질 재료로 옮길 수 있다고 본다. [근거: Dyre 2004 (`dyre2004_hopping_models_ion_conduction_noncrystals`); Ishikawa et al. 2025 (`ishikawa2025_site_percolation_cooperative_ion_conduction`); Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Liang et al. 2025 (`liang2025_quasilayered_argyrodite_li_migration`); Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`)]

### 협동과 회전의 인과

협동 운동이 관측됐다는 것만으로는 빠른 확산을 설명하지 못한다. Morgan 2021은 확산하지 않는 정렬계에도 협동 운동이 있다고 적었다. 두 경우를 가르는 것은 끈 길이 분포가 닫힌 고리인지 열린 끈인지다. Jeon et al. 2026은 Si 치환에서 협동에 참여하는 Li 수와 지속시간은 x에 거의 무관하고, 케이지간 점프 빈도만 늘어난다고 적었다. 검토 측은 Jeon et al. 2026이 사건을 묶는 기준을 공개하지 않아 이 수치를 재현할 수 없다고 본다. [근거: Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`)]

다원자 음이온의 회전이 Li 도약을 이끄는지를 두고 두 논문이 엇갈린다. Fang · Jena 2022는 회전이 Li 변위 뒤나 도중에 나타나므로 원인이 아니라 반응이라고 적었다. Shin et al. 2026은 BH₄⁻ 회전을 구속한 AIMD에서 D가 2.0 – 3.0배 줄었고, Li hop 31건 중 28건이 큰 회전과 함께 일어났다고 적었다. 검토 측은 Fang · Jena 2022의 판정이 상호상관이나 개입 실험 없이 시계열을 눈으로 본 데 기댄다고 본다. Shin et al. 2026에 대해서도 검토 측은 회전이 σ 향상의 주 원인인지가 기여도 분해 없이 측정되지 않았다고 본다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`)]

### D의 오차는 어디서

MSD 직선 적합이 주는 오차막대는 믿을 수 없고, 오차는 독립 궤적 사이 산포에서 내야 한다는 데 방법론 논문들이 모인다. Pranami · Lamm 2015는 초기 속도만 다른 두 LJ 궤적이 95 % CI가 겹치지 않는 MSD를 냈다고 보였다. Zaby et al. 2026은 한 궤적을 토막 내 얻은 표준오차가 1.33–1.52× 과소였다고 적었다. Maginn et al. 2019는 복제 런 부트스트랩을 권하며, 이 방법이 N_reps ≥ 20일 때 가장 신뢰할 만하다고 적었다. McCluskey et al. 2025는 해석적 공분산 Σ′과 베이지안 회귀를 쓰면 궤적 하나로도 오차막대를 얻는다고 적었다. 검토 측은 그 검증계가 random walk와 700 K LLZO뿐이라고 본다. [근거: Pranami · Lamm 2015 (`pranami2015_estimating_error_diffusion_coefficients_md`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`); Maginn et al. 2019 (`maginn2019_best_practices_transport_selfdiffusivity_viscosity`); McCluskey et al. 2025 (`mccluskey2025_accurate_diffusion_coefficients_uncertainties`)]

적합창 선택과 관측 홉 수도 오차를 키운다. He et al. 2018은 오차를 R²가 아니라 유효 홉 수 N_eff로 정해 RSD = 3.43/√N_eff + 0.04로 썼고, 창 하한을 MSD 0.5a²로 두었다. 검토 측은 이 식이 홉 통계만 담은 바닥이며, 큰 N_eff에서는 낙관적이라고 본다. Maginn et al. 2019는 확산 구간을 정할 객관적 방법이 없으니 고른 구간과 그 선택이 만드는 변동폭을 보고하라고 요구했다. Zaby et al. 2026은 MSD 후반부를 고정해 적합하면 집단 σ가 자동 창보다 최대 2.8× 낮아진다고 적었다. [근거: He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`); Maginn et al. 2019 (`maginn2019_best_practices_transport_selfdiffusivity_viscosity`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`)]

### 계산과 실험의 거리

실험 전도도 자체가 측정 조건에 따라 크게 흩어진다. 그래서 계산값을 견줄 기준점이 하나로 정해지지 않는다. Ohno et al. 2020에서 같은 배치 Li₆PS₅Cl을 여덟 데이터셋이 재자 σ₂₅가 0.44–2.98 mS cm⁻¹로 흩어졌다. 검토 측 재계산으로 변동계수는 σ 50 %, Ea 9 %다. 원문 SI는 측정 중 가압을 산포의 주 원인 가운데 하나로 해석했다. 검토 측은 여덟 연구실로는 그 인과를 가를 수 없다고 본다. [근거: Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`)]

계산 σ의 절대값은 functional, 외삽, 보정식에 따라 크게 움직이므로 경향만 옮길 수 있다. Kim et al. 2024에서는 같은 스냅샷으로 functional만 바꿨는데 σ80%bulk가 optB88-vdw 2.46, PBE-D3(BJ) 0.55로 갈렸다. 검토 측은 결정화도 보정이 경험식이라고 본다. 검토 측은 Fang · Jena 2022의 177 (41) mS/cm도 실험 예측으로 읽을 수 없다고 본다. 같은 방법 계보가 양론 Li₆PS₅Cl의 전도도를 실험보다 훨씬 낮게 낸다는 것이 근거다. Ou et al. 2026은 입계 효과가 µm 입도에서 거의 사라진다고 적었다. 검토 측은 그 입계 D가 GB 폭 2.5 nm 가정에서 역산한 값이라고 본다. [근거: Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| LGPS Haven 비 등방 평균(재규격화 후) | 0.42 | Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`) |
| 같은 배치 Li₆PS₅Cl σ₂₅ 범위 | 0.44–2.98 mS cm⁻¹ | Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`) |
| AIMD D 상대표준편차 경험식 계수 | A = 3.43, B = 0.04 | He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`) |
| 액체계에서 NE 전도도 과대 배율 | 1.3–2.1× | Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`) |
| 단일 궤적 분할의 표준오차 과소 | 1.33–1.52× | Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`) |
| BH₄⁻ 회전 구속 시 Li D 감소 | 2.0 – 3.0배 | Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`) |
| 무질서 Li₆PS₅Cl 입계/벌크 D, 300 K | 0.44× | Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`) |
| 결정질 Li₆PS₅Cl 전도도(임피던스) | 1.9 × 10⁻³ S/cm | Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`) |

### 아직 열린 문제

- argyrodite의 Haven 비가 1보다 작은지는 정해지지 않았다. Marcolongo · Marzari의 값은 LGPS 한 계에서 나왔고, Jeon et al. 2026과 Fang · Jena 2022의 값은 단일 궤적이거나 오차가 없다. 검토 측은 Langevin 열욕이 늦게 쌓이는 교차상관을 감쇠시켜 우리 gen1 H_R 0.84가 1 쪽으로 치우쳤을 수 있다고 보고, NVE 생산 세그먼트로 확인하자고 제안한다. [근거: Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`)]
- BH₄⁻ 같은 회전 음이온이 Li 도약의 원인인지 반응인지가 엇갈린다. Fang · Jena 2022는 반응이라고 적었고, Shin et al. 2026은 회전 구속 시 D가 줄었다고 적었다. 기여도를 나눈 측정은 두 논문 어디에도 없다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`)]
- 무질서 배열 자체가 만드는 산포는 거의 재지 않았다. Morgan 2021과 Ishikawa et al. 2025는 배열 하나만 썼다. Kim et al. 2024의 random 셀은 4c-Cl 평균 점유율이 42.6%로 실험 70%와 어긋난다. 우리 시드는 초기 속도와 Langevin 잡음만 바꾸므로 무질서 배열의 분산은 0으로 취급된다. [근거: Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Ishikawa et al. 2025 (`ishikawa2025_site_percolation_cooperative_ion_conduction`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Pranami · Lamm 2015 (`pranami2015_estimating_error_diffusion_coefficients_md`)]
- 입계가 Li 확산을 얼마나 늦추는지는 모델 가정에 매여 있다. Kim et al. 2024는 단일 Σ5 입계에서 core D가 bulk의 약 0.3배라고 적었지만, Li 축적이 10 ns에서도 수렴하지 않았다. Ou et al. 2026의 0.44×는 GB 폭을 1.5 nm로 잡으면 0.18이 된다고 검토 측은 계산했다. [근거: Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`)]

### 먼저 읽을 논문

1. Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`) — D_tr와 D_σ, Haven 비, 골격 역류 보정의 정의를 먼저 잡아야 이후 논문들의 Haven 비 값을 같은 말로 읽을 수 있다.
2. He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`) — AIMD 확산계수의 오차를 유효 홉 수로 가늠하는 기준을 주어 다른 논문의 D와 Ea가 얼마나 단단한지 판단할 잣대가 된다.
3. Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`) — 독립 replica, 자동 적합창, NE와 집단 전도도의 차이를 한 논문에서 함께 보여 방법론 갈래의 교훈을 요약한다.
4. Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`) — 음이온 무질서가 경로를 잇는 기전과 협동 운동의 판별 기준을 자리 전이 수준에서 보여 준다.
5. Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`) — 같은 시료의 실험 전도도가 얼마나 흩어지는지 알아야 계산값과 실험값의 비교를 조심스럽게 읽을 수 있다.

## 이 장의 논문 (26편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `marcolongo_ionic_correlations_failure_nernst_einstein` | Marcolongo · Marzari | Ionic correlations and failure of Nernst-Einstein relation in solid-state electrolytes | LGPS에서 Li끼리의 속도 상관으로 D_σ가 D_tr보다 커서 tracer 기반 NE 식은 σ를 과소평가하지만 Ea는 두 경로가 같다. |
| `dyre2004_hopping_models_ion_conduction_noncrystals` | Dyre 2004 | Hopping models for ion conduction in noncrystals | 장벽만 무질서한 random barrier model 하나로 무질서 고체 이온 전도의 네 가지 보편 사실이 percolation에서 함께 설명된다. |
| `rao2011_argyrodite_se_studies_bvse` | Rao · Adams 2011 | Studies of lithium argyrodite solid electrolytes for all‐solid‐state batteries | 짧은 밀링과 어닐로 만든 Li₆PS₅Cl, Li₆PS₅Br은 10⁻³ S/cm급이고 I만 3–4 자릿수 낮으며, dc 전도는 cage 간 hop이 율속한다. |
| `pranami2015_estimating_error_diffusion_coefficients_md` | Pranami · Lamm 2015 | Estimating Error in Diffusion Coefficients Derived from Molecular Dynamics Simulations | MSD 직선 적합이 주는 오차는 무효이고, D의 오차는 여러 독립 시뮬레이션의 D 표본에서 t-신뢰구간으로 낸다. |
| `panahianjand2017_li2s_superionic_phase_transition_defect_thermo_aimd` | Jand et al. 2017 | Theoretical study of superionic phase transition in Li2S | 원문은 벌크 Li₂S의 초이온 전이를 확산 속도의 급증보다 틈새 자리를 거쳐 전하를 나르는 Li의 증가로 설명한다. |
| `deklerk2018_diffusion_analysis_md_beta_li3ps4` | de Klerk et al. 2018 | Analysis of Diffusion in Solid-State Electrolytes through MD Simulations, Improvement of the Li-Ion Conductivity in β-Li3PS4 as an Example | MD 궤적 하나에서 점프별 활성화에너지를 뽑아 β-Li₃PS₄의 율속 점프를 찾았고, Li 공공으로 그 점프를 여는 처방을 냈다. |
| `he2018_statistical_variances_diffusional_aimd` | He et al. 2018 | Statistical variances of diffusional properties from ab initio molecular dynamics simulations | AIMD 확산계수의 상대표준편차는 적합의 R²가 아니라 유효 홉 수 N_eff가 정하며, RSD = 3.43/√N_eff + 0.04로 쓸 수 있다. |
| `maginn2019_best_practices_transport_selfdiffusivity_viscosity` | Maginn et al. 2019 | Best Practices for Computing Transport Properties 1. Self-Diffusivity and Viscosity from Equilibrium Molecular Dynamics [Article v1.0] | D와 η의 EMD 계산은 표집 설계, 복제 부트스트랩, 적합 구간 선택의 보고를 갖출 때 재현 가능해진다. |
| `ohno2020_interlab_ionic_conductivity_argyrodite` | Ohno et al. 2020 | How Certain Are the Reported Ionic Conductivities of Thiophosphate-Based Solid Electrolytes? An Interlaboratory Study | 한 배치를 여덟 데이터셋이 재자 Li₆PS₅Cl의 σ₂₅는 0.44–2.98 mS cm⁻¹로 흩어졌고 Ea는 훨씬 덜 흩어졌다. |
| `morgan2021_anion_disorder_superionic_mechanism_li6ps5x` | Morgan 2021 | Mechanistic Origin of Superionic Lithium Diffusion in Anion-Disordered Li₆PS₅X Argyrodites | Li₆PS₅X의 빠른 Li 확산은 할로겐 종류가 아니라 4a·4c 자리의 S/X 무질서에서 온다고 원문은 적었다. |
| `fang2022_argyrodite_transport_beyond_paddlewheel` | Fang · Jena 2022 | Argyrodite-type advanced lithium conductors and transport mechanisms beyond paddle-wheel effect | SH⁻·BH₄⁻를 할로겐 자리에 넣은 argyrodite의 고전도는 paddle-wheel이 아니라 Li–Li 릴레이와 클러스터의 반응 이완에서 온다고 원문은 주장한다. |
| `huang2022_li2sis3_anomalous_conductivity_bvse` | Huang et al. 2022 | Anomalously High Ionic Conductivity of Li₂SiS₃ -Type Conductors | 고립 edge-shared 이량체로 된 n-Li₂SiS₃는 298 K에서 2.4 mS/cm로, 사슬형 e 상보다 3자릿수 높다. |
| `kim2024_mtp_argyrodite_disorder_gb` | Kim et al. 2024 | Highly reliable and large-scale simulations of promising argyrodite solid-state electrolytes using a machine-learned moment tensor potential | optB88-vdw로 학습한 MTP가 자리 무질서에 따른 전도도를 재현했고, 입계에서는 Li이 정전기적으로 쌓여 확산이 느려진다. |
| `ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning` | Ou et al. 2024 | Atomistic modeling of bulk and grain boundary diffusion in solid electrolyte Li 6 PS 5 Cl using machine-learning interatomic potentials | Li₆PS₅Cl의 300 K 외삽값에서 리튬은 세 입계 모두에서 질서 벌크보다 빠르게, 50 % 무질서 벌크보다 느리게 확산했다. |
| `ishikawa2025_site_percolation_cooperative_ion_conduction` | Ishikawa et al. 2025 | Cooperative ion conduction enabled by site percolation in random substitutional crystals | 무질서 치환 결정의 장거리 이온전도는 운반이온 자리 침투망 위의 협동 밀어내기가 맡고, 그 문턱은 격자의 site-percolation 임계와 같다. |
| `ko2025_lgps_isovalent_cation_substitution_paddlewheel_mlmd` | Ko et al. 2025 | Li-ion transport kinetics of Li10GeP2S12 solid electrolyte and its response to isovalent cation substitutions: Density functional theory and machine-learning-assisted molecular dynamics study | 계산에서 Li₁₀GeP₂S₁₂(LGPS)의 Ge를 C나 Pb로 바꾸자 사면체 회전각과 리튬의 삼중 도약 비율, 확산계수가 함께 커졌다. |
| `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` | Li et al. 2025 | Mechanistic insights into temperature effects for ionic conductivity in Li 6 PS 5 Cl | 온도별 격자를 쓰면 고온의 Li 확산계수는 고정 격자 결과와 비슷하지만, 저온에서는 Li가 이웃 케이지로 건너가기 어려워진다. |
| `liang2025_quasilayered_argyrodite_li_migration` | Liang et al. 2025 | Unraveling Lithium‐Ion Migration Mechanisms in Novel Quasi‐Layered Argyrodite Solid Electrolyte for All‐Solid‐State Battery | 4a/4c 음이온 자리 50% 무질서가 만든 준층상 골격에서 약하게 결합한 4c 할라이드가 Li를 놓아주어 층별로 다른 전도가 생긴다. |
| `mccluskey2025_accurate_diffusion_coefficients_uncertainties` | McCluskey et al. 2025 | Accurate Estimation of Diffusion Coefficients and their Uncertainties from Computer Simulation | 자유확산의 해석적 공분산 Σ′과 베이지안 회귀를 쓰면 복제 궤적 없이 GLS급 정밀도의 D*와 오차막대를 얻는다. |
| `jeon2026_concerted_li_motion_argyrodite_assi` | Jeon et al. 2026 | Unraveling the concerted motion of Li ions in argyrodite Li 6+ x As 1− x Si x S₅I solid electrolytes | Si가 폴리음이온 S를 전자 부화시켜 케이지간 협동 점프 빈도를 높이고, 협동의 양상은 조성과 무관하다. |
| `lynch2026_greenkubo_mlip_conductivity_thesis` | D. Cory Lynch 2026 | A Computational Investigation of Solid Electrolyte Materials Using First Principles and Machine Learning Methodologies | Allegro MLIP-MD로 full Green-Kubo 전도도를 구하니 Haven 비가 1보다 작았고, tracer 근사만으로는 부족했다. |
| `ou2026_microstructural_multiscale_fast_ion_transport` | Ou et al. 2026 | Microstructural insights into fast ion transport in solid electrolytes via multiscale modeling | 300 K에서 50 % 무질서 Li₆PS₅Cl의 입계는 벌크보다 느리지만, 치밀한 다결정의 입도가 1 µm이면 확산 손실은 0.7 %다. |
| `shin2026_bh4_reorientation_li_transport_li6ps5x` | Shin et al. 2026 | Enhancing Li⁺ Ion Transport via Dynamic Coupling With Borohydride Reorientation in Li₆PS₅X Argyrodites | Li₆PS₅X의 4a·4d 자리에 넣은 BH₄⁻의 회전이 Li⁺ 수송에 기여함을 NMR과 AIMD로 보였으나, 주 원인인지는 가려지지 않았다. |
| `yoo2026_halogen_doped_li7p3s11_mlmd_dopant_migration_polyhedral_dynamics` | Yoo et al. 2026 | Resolving conflicting interpretations of ionic conductivity in halogen-doped Li₇P₃S₁₁ solid electrolytes: atomistic insights from Li and polyhedral dynamics | 원문은 Li 빈자리를 따라 이동하는 할로젠이 주변 다면체를 바꾸면서 Li가 확산할 경로를 연다고 해석한다. |
| `zaby2026_reliable_conductivity_estimates_md` | Zaby et al. 2026 | Lessons Learned on Obtaining Reliable Conductivity Estimates From Molecular Dynamics Simulations | 전도도는 집단 물성이다. NE 근사나 단일 궤적 대신 독립 replica 여러 개와 자동 확산영역 검출로 구해야 값과 오차가 맞는다. |
| `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` | Gao et al. 2027 | Mechanical strain-regulated lithium-ion transport in argyrodite Li6PS5Cl solid electrolyte: A first-principles study | 무치환 셀에 +2 % 이중축 인장을 가했을 때 리튬 교환 횟수는 비슷했지만 추적 확산계수는 ac면 조건이 ab면 조건의 1.364배였다. |
