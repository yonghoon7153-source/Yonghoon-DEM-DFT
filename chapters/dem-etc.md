# 그 밖의 문헌

전극 미세구조 · 공정 · 장 `dem-etc` · 논문 12편 · 읽기 카드 10편

> 위 묶음에 들지 않은 DEM 축 문헌. 저장소 인덱스에서도 '기타'로 남아 있다.

## 장 서문 — 전체 값이 맞아도 분포와 다른 지표는 따로 움직인다

*읽기 카드 10편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01*

전체 값이 측정과 맞을 때 입자별 분포도 정해지는지가 토너 대전과 LFP 입도분포의 다입자 계산을 잇는 질문이다. [근거: Yoshida et al. 2003 (`yoshida2003_toner_electrostatic_charge_distribution_metal_contact`); Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`)]

토너 간 전달 계수는 총전하를 거의 바꾸지 않고 주로 개별 전하분포를 바꿨으며, 전압곡선에서 역산한 LFP 입도분포는 영상과 대조되지 않았다. [근거: Yoshida et al. 2003 (`yoshida2003_toner_electrostatic_charge_distribution_metal_contact`); Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`)]

코팅, 전해질, 분리막 실험에서는 첫 용량, 쿨롱효율, 이온전도가 앞선 쪽이 수명이나 단락 저항에서 뒤처진 경우가 나왔다. [근거: Choi et al. 2024 (`choi2024_black_zirconia_cathode_coating_charge_diffusion`); Lee et al. 2026 (`lee2026_eecfp_dnn_electrolyte_ce_lmb`); Park et al. 2026 (`park2026_ceramic_pp_separator`)]

### 일치가 말하는 것

다입자 계산이 전체 값을 맞혔다는 사실만으로 입자별 분포가 확인되지는 않는다. Yoshida et al. 2003에서 토너 간 전하전달 계수를 낮추자 계산한 질량당 총전하는 거의 그대로였지만 개별 전하분포는 측정에 가까워졌다. 검토 측은 이 분포 비교를 토너 간 계수의 유일한 값을 찾은 결과로 보지 않는다. Eizenhammer et al. 2026은 C/50 반쪽셀 곡선에서 입도분포를 역산했고 그 분포를 영상과 비교하지 않았다. 검토 측은 유일한 검증이 DFN 매개변수 세트와 함께 맞춘 풀셀 전압 적합이라고 본다. [근거: Yoshida et al. 2003 (`yoshida2003_toner_electrostatic_charge_distribution_metal_contact`); Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`)]

지상과 궤도, 예측과 실측의 일치도 비교한 지표와 조건 안에서만 말할 수 있다. Miyazawa et al. 2025는 궤도 팩의 용량 감소폭이 약 2 %로 지상 대조의 약 3 %와 비슷했다고 보고했다. 검토 측은 셀 온도에 따른 용량 차이가 이 열화 신호와 비슷한 크기여서 온도 보정 없이는 정량 일치를 말하기 어렵다고 본다. Lee et al. 2026에서 DNN이 예측한 CE 서열은 실측과 같았지만, 검토 측은 CE 서열과 용량 유지 서열이 다르다고 지적한다. 풀셀 평균 CE가 두 번째로 높았던 DBE:Toluene은 20사이클 만에 80 %로 떨어졌다. [근거: Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`); Lee et al. 2026 (`lee2026_eecfp_dnn_electrolyte_ce_lmb`)]

### 평형전위의 기울기

평형전위 곡선의 기울기가 다공성 양극 안에서 반응이 퍼지는 방식을 정한다. Wang · Tang 2020의 계산에서 LFP 양극은 반응률이 가장 높은 지점이 분리막에서 집전체 쪽으로 이동했고, NMC111 양극은 방전 초기에 두께 전반이 고르게 반응했다. 기울기만 바꾼 가상 양극에서도 곡선이 평탄하면 좁은 반응대가 이동했고 가파르면 두께 전반이 함께 반응했다. 원문은 리튬이 더 들어간 곳의 평형전위가 떨어져 먼저 반응한 곳의 후속 반응이 억제된다고 해석했다. 5 C에서 기울기 1 V 양극의 방전 종료 시 전극 이용률은 0.001 V 양극보다 상대적으로 103% 높았다. [근거: Wang · Tang 2020 (`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`)]

LFP 평탄부가 서서히 오르는 모양에는 입도분포가 새겨져 있다. Eizenhammer et al. 2026에서는 스피노달 간극이 입자 크기마다 달라 작은 입자가 낮은 전위에서 먼저, 큰 입자가 나중에 분해된다. 원문은 C/50 탈리튬 곡선 하나에 다섯 파라미터를 맞춰 모드 반경 34.48 nm를 얻었다. 검토 측은 절대 크기가 문헌 상수 L_c와 Δμ_gap,∞에 묶여 있어 크기 값을 측정값처럼 인용하기 어렵다고 본다. Wang · Tang 2020이 평탄한 곡선을 좁은 반응대의 조건으로 다뤘다면, Eizenhammer et al. 2026은 평탄부의 기울기를 입도분포의 신호로 읽었다. [근거: Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`); Wang · Tang 2020 (`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`)]

### 엇갈리는 지표

한 성질의 우위가 다른 성질의 우위로 이어지지 않는 예가 재료와 코팅에서 나타난다. Ozkan et al. 2010에서 고온 처리한 탄소 나노섬유 등급(HHT-LD)은 표면 잔사를 제거한 등급(PS)보다 곧게 편 뒤의 평균 축 인장 탄성률이 약 35% 높았다. 그러나 외경 기준 평균 공칭 파단강도는 HHT-LD가 2.35 GPa로 PS의 2.90 GPa보다 낮았다. Choi et al. 2024에서는 첫 방전 용량이 가장 컸던 백색 지르코니아 코팅이 무피복 양극보다도 낮은 용량 유지율을 보였다. 첫 방전 용량이 가장 작았던 흑색 코팅의 유지율은 87.5%로 가장 높았다. [근거: Ozkan et al. 2010 (`ozkan2010_vgcnf_mechanical_properties_tensile`); Choi et al. 2024 (`choi2024_black_zirconia_cathode_coating_charge_diffusion`)]

다공 구조에서는 같은 특성이 한 지표를 돕고 다른 지표를 해쳤다. 미심사 프리프린트인 Balasubramanian et al. 2026의 탄소펠트 계산에서는 섬유가 얇고 밀도가 높을수록 비표면적이 커지고 투과율이 작아졌다. 원문은 표면적이 큰 전극이 평균 초기 전위 감소율 δV̄에, 투과율이 큰 전극이 대류 표면적 CA에 유리하다고 적었다. Park et al. 2026에서는 이온전도가 가장 높은 건식 이축연신 PP 분리막(DB-PP)이 800 µm Li 연속 도금에서 46 h 만에 단락됐다. 원문은 같은 기공연결성이 덴드라이트의 통로가 된다고 보고 이온수송과 단락 저항을 trade-off 관계로 적었다. [근거: Balasubramanian et al. 2026 (`balasubramanian2026_rfb_electrolyte_kmc_lbm_preprint`); Park et al. 2026 (`park2026_ceramic_pp_separator`)]

### 코팅이 바꾼 것

코팅의 효과는 공정이나 기공구조를 그대로 둔 비교에서 가려졌다. Choi et al. 2024는 같은 건식 전단 공정과 질량비로 입힌 백색 지르코니아를 흑색 지르코니아 코팅의 대조군으로 썼다. 이 비교에서 가스 억제는 두 코팅에 공통이었고, 방전 중 순간 전압 강하는 백색 코팅 전극에서 더 컸다. Park et al. 2026의 Al₂O₃ 초박막은 기공구조를 거의 바꾸지 않은 채 이온전도를 0.982에서 1.254 mS/cm로, 단락시간을 46에서 77 h로 늘렸다. 원문은 SEI 원소 비율이 비슷했다는 점을 들어 이 개선을 SEI 화학이 아닌 균질한 Li flux 분포로 설명한다. [근거: Choi et al. 2024 (`choi2024_black_zirconia_cathode_coating_charge_diffusion`); Park et al. 2026 (`park2026_ceramic_pp_separator`)]

코팅의 기전을 받치는 계산은 코팅 내부의 한 경로나 특정 형상에 한정된다. Choi et al. 2024의 계산에서 리튬 이동 장벽은 흑색 모형이 0.8 eV로 백색 모형의 1.4 eV보다 낮았다. 이 경로는 코팅 재료 안에 머물고 코팅과 양극의 경계를 가로지르지 않는다. 검토 측은 두 모형의 결정성과 산소 수가 함께 달라 장벽 차이 전부를 산소 빈자리만의 효과로 돌릴 수 없다고 본다. Cho et al. 2026의 DFT 결합은 monolayer 흡착에서 PAA-GO가 비교 조합보다 강했지만, bilayer intercalation 형상에서는 CMC-GO가 PAA-GO보다 강했다. [근거: Choi et al. 2024 (`choi2024_black_zirconia_cathode_coating_charge_diffusion`); Cho et al. 2026 (`cho2026_eipc_zn_anode_azib`)]

### 우리 계산과의 거리

우리 계산으로 옮길 수 있는 것은 주로 수치가 아니라 방법의 뼈대다. 우리 믹서 DEM에는 Yoshida et al. 2003처럼 벽 충돌과 입자 간 충돌을 구별하고 충돌한 자리에 전하를 남기는 방식을 적용할 수 있다. 고용체이고 반경이 µm 수준인 우리 NCM811에서는 Eizenhammer et al. 2026의 입도분포 역산이 원리적으로 안 된다. 대신 그 층화 역변환 표본은 실측 연속 입도분포를 우리 DEM의 입자 템플릿으로 바꾸는 규약이 될 수 있다. Balasubramanian et al. 2026의 kMC, RBF, LBM 일방 결합은 우리 DEM의 단계 결합과 구조가 같고 되먹임이 없다는 한계도 같다. [근거: Yoshida et al. 2003 (`yoshida2003_toner_electrostatic_charge_distribution_metal_contact`); Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`); Balasubramanian et al. 2026 (`balasubramanian2026_rfb_electrolyte_kmc_lbm_preprint`)]

수치는 잰 조건에 묶여 있어 우리 황화물 복합양극 계산에 그대로 들어가지 않는다. Ozkan et al. 2010의 탄성률은 곧게 편 단섬유의 축 인장값이어서, 입자 재배열과 입계 미끄럼, 미세 파괴를 묶어 나타내는 우리 DEM의 유효 접촉 강성을 이 값에 맞추지 않는다. 검토 측은 Wang · Tang 2020과 Park et al. 2026의 이온전도도가 액체를 머금은 전극이나 분리막의 값이라 고체 복합양극으로 옮길 수 없다고 본다. Choi et al. 2024의 광학 갭과 리튬 이동 장벽은 우리 압밀 계산에서 눌린 입자 사이의 접촉저항이나 역학 상수로 넣을 근거가 없다. Miyazawa et al. 2025는 Li₆PS₅X의 X를 밝히지 않아 우리 계산의 Li₆PS₅Cl과 같은 조성이라고 단정할 수 없다. [근거: Ozkan et al. 2010 (`ozkan2010_vgcnf_mechanical_properties_tensile`); Wang · Tang 2020 (`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`); Park et al. 2026 (`park2026_ceramic_pp_separator`); Choi et al. 2024 (`choi2024_black_zirconia_cathode_coating_charge_diffusion`); Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 토너 30 s 질량당 총전하 실험값(그림 판독) | 약 −9.7 nC/g | Yoshida et al. 2003 (`yoshida2003_toner_electrostatic_charge_distribution_metal_contact`) |
| HHT-LD 단섬유 축 인장 탄성률(직선화 후) | 245 ± 52 GPa | Ozkan et al. 2010 (`ozkan2010_vgcnf_mechanical_properties_tensile`) |
| 기울기 1 V 양극의 5 C 이용률 상대 증가 | 103% | Wang · Tang 2020 (`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`) |
| 흑색 코팅 NMC811의 100회 뒤 유지율 | 87.5% | Choi et al. 2024 (`choi2024_black_zirconia_cathode_coating_charge_diffusion`) |
| ISS 궤도 팩의 노출 기간과 사이클 | 434일 · 562 사이클 | Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`) |
| LFP 역산 입도분포 모드 반경(C/50) | 34.48 nm | Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`) |
| MeTHF:TTE 전해질 Li–Cu 실측 CE | 99.72 % | Lee et al. 2026 (`lee2026_eecfp_dnn_electrolyte_ce_lmb`) |
| C-DB-PP 단락시간(800 µm Li 도금) | 77 h | Park et al. 2026 (`park2026_ceramic_pp_separator`) |

### 아직 열린 문제

- 입자별 분포를 정하는 계수와 크기가 측정에서 하나로 정해지는지는 아직 답이 없다. 검토 측은 토너 분포 비교를 토너 간 계수의 유일한 값을 찾은 결과로 보지 않는다. LFP 입도분포의 절대 크기는 문헌 상수 L_c와 Δμ_gap,∞에 묶여 있다. [근거: Yoshida et al. 2003 (`yoshida2003_toner_electrostatic_charge_distribution_metal_contact`); Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`)]
- 저전류 NMC811에서 반응이 집전체 쪽에서 시작한 뒤 중앙에서 계속 가장 빠르다는 관측을 평형전위 피드백만으로 설명할 수 있는지는 열려 있다. 검토 측은 Wang · Tang 2020의 반쪽전지 계산이 이 관측을 입증하지 않는다고 본다. 우리 계산에서 기울기를 바꿔도 중앙 피크의 위치와 폭, 수명이 그대로라면 이 가설은 약해진다. [근거: Wang · Tang 2020 (`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`)]
- 지상 시험으로 궤도 수명을 정량 추정할 수 있는지는 정해지지 않았다. 궤도에서 시험한 팩은 하나였고 오차막대도 없었다. 달의 낮과 밤을 모사한 충방전에서 용량이 줄어든 원인은 원문이 사후 분석 과제로 남겼다. [근거: Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`)]
- 탄소펠트의 표면적과 투과율이 서로 다른 지표를 좌우한다는 경향은 실험으로 검증되지 않았다. 원문은 옴 효과와 양방향 결합이 빠졌다고 인정했고, 우리 DEM의 단계 결합에도 되먹임이 없다는 같은 한계가 있다. [근거: Balasubramanian et al. 2026 (`balasubramanian2026_rfb_electrolyte_kmc_lbm_preprint`)]

### 먼저 읽을 논문

1. Yoshida et al. 2003 (`yoshida2003_toner_electrostatic_charge_distribution_metal_contact`) — DEM 계산을 질량당 총전하와 개별 전하분포 두 층에서 측정과 대조해 전체 값의 일치가 무엇을 말하는지 가장 직접 보여 준다.
2. Wang · Tang 2020 (`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`) — 평형전위 곡선의 기울기만 바꾼 대조로 반응 분포의 원인을 가려, 우리 계산에서 실측 곡선과 평탄화한 곡선을 견주는 설계로 이어진다.
3. Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`) — 입도분포를 다입자모델에 넣는 표본 방법과 그 검증의 한계를 함께 보여 우리 DEM의 입자 템플릿 논의로 이어진다.
4. Balasubramanian et al. 2026 (`balasubramanian2026_rfb_electrolyte_kmc_lbm_preprint`) — 미심사 프리프린트이지만 kMC, RBF, LBM 일방 결합이 우리 DEM의 단계 결합과 구조가 같아 결합 가정이 깨지는 곳을 표시하는 방법을 참고할 수 있다.
5. Choi et al. 2024 (`choi2024_black_zirconia_cathode_coating_charge_diffusion`) — 같은 공정으로 입힌 백색 코팅을 대조군으로 둔 설계가 가스 억제와 분극 감소를 따로 평가하는 틀을 보여 준다.

## 이 장의 논문 (12편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `yoshida2003_toner_electrostatic_charge_distribution_metal_contact` | Yoshida et al. 2003 | Estimation of electrostatic charge distribution of flowing toner particles in contact with metals | 토너 간 전하전달 계수를 낮추자 계산한 질량당 총전하는 거의 그대로였지만 개별 입자의 전하분포는 실험에 가까워졌다. |
| `ozkan2010_vgcnf_mechanical_properties_tensile` | Ozkan et al. 2010 | Mechanical properties of vapor grown carbon nanofibers | 고온 처리 등급은 표면 잔사를 제거한 등급보다 곧게 편 뒤의 축 인장 탄성률이 높았지만, 평균 공칭 파단강도는 낮고 강도의 산포도 작았다. |
| `wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode` | Wang · Tang 2020 | Thermodynamic Origin of Reaction Non-Uniformity in Battery Porous Electrodes and Its Mitigation | 초기 충전 상태가 고르면 전자와 이온의 수송 저항 차이가 먼저 반응할 면을 정하고, 이후에는 먼저 반응한 곳의 평형전위 하락이 반응률 차이를 줄인다. |
| `choi2024_black_zirconia_cathode_coating_charge_diffusion` | Choi et al. 2024 | A black zirconia cathode coating layer enabling facile charge diffusion and surface lattice stabilization for lithium-ion batteries | 액계 반쪽전지에서 두 지르코니아 코팅 모두 가스 방출을 줄였지만, 흑색 코팅은 백색 코팅보다 방전 중 전압 강하가 작고 용량 유지율이 높았다. |
| `miyazawa2025_iss_assb_demo` | Miyazawa et al. 2025 | Space Demonstration of All-Solid-State Lithium-Ion Batteries Aboard the International Space Station | 히터로 온도를 유지한 궤도 팩은 용량 손실이 작았지만, 지상에서 달의 낮과 밤을 모사한 충방전에서는 용량이 뚜렷이 줄었다. |
| `balasubramanian2026_rfb_electrolyte_kmc_lbm_preprint` | Balasubramanian et al. 2026 | Insights into Electrolyte Effects on Interfacial Kinetics and Transport in Porous Redox Flow Battery Electrodes: A Multiparadigm Modelling Study | MV 농도를 높이면 이중층 동역학은 좋아지지만 기공 수송은 나빠지고, 전극 표면적과 투과율은 서로 다른 지표를 좌우한다. |
| `cho2026_eipc_zn_anode_azib` | Cho et al. 2026 | Electronic-ionic polymer composite with proton-coupled electron transfer reaction: From low N/P ratio to high zinc utilization for aqueous zinc ion batteries | GO와 PAA 복합막을 Zn 음극에 입히면 PCET로 탈용매가 쉬워지고, 002 배향 도금으로 낮은 N/P 파우치셀까지 버틴다. |
| `eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell` | Eizenhammer et al. 2026 | Determining the Particle Size Distribution of an LiFePO₄ Electrode for Full-Cell Many-Particle Modeling | 입자 크기마다 다른 스피노달 간극 덕분에 C/50 반쪽셀 곡선에서 LFP 입도분포를 읽고, 그 분포로 풀셀 전압을 재현했다. |
| `lee2026_eecfp_dnn_electrolyte_ce_lmb` | Lee et al. 2026 | Interpretable enhanced-ECFP-guided deep learning for rational electrolyte design and Coulombic efficiency prediction in lithium metal batteries | 농도 가중 분자지문으로 학습한 DNN을 SHAP으로 해석해 얻은 규칙대로 조합한 전해질이 Li–Cu CE 99.72 %를 냈다. |
| `park2026_ceramic_pp_separator` | Park et al. 2026 | Ultra-thin ceramic-coated dry-biaxially stretched polypropylene separator achieving balanced ionic transport and short-circuit resistance in lithium metal batteries | 건식 이축연신 PP 분리막에 스퍼터 Al₂O₃ 초박막을 입히면 기공구조는 그대로 두고 이온전도와 단락 저항이 함께 오른다. |
| `tarasevich2026_random_nanowire_network_2d_quasi3d_conductivity` | Tarasevich · Eserkepov 2026 | Electrical conductivity of a random nanowire network: Comparison of two-dimensional and quasi-three-dimensional models | (카드 없음) |
| `xu2026_dem_cnt_polymer_composite_conductivity` | Xu et al. 2026 | The discrete-element-method application for the numerical investigation of the carbon nanotube-based polymer composite | (카드 없음) |
