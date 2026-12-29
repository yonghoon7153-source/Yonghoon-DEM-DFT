# 그 밖의 문헌

전극 미세구조 · 공정 · 장 `dem-etc` · 논문 14편 · 읽기 카드 11편

> 위 묶음에 들지 않은 DEM 축 문헌. 저장소 인덱스에서도 '기타'로 남아 있다.

## 장 서문 — 한 지표가 맞아도 분포와 다른 성능은 따로 봐야 한다

*읽기 카드 11편을 엮어 쓴 글 · 항목 29개 중 29개 검증 통과 · 2026-12-23*

저장소에서 '기타'로 남은 열한 편은 대전 DEM, 단섬유 인장, 다공 전극의 반응 분포, 양극 코팅, 우주 실증, 셀 모델 도구, 흐름전지 전극, 입도 역산, 전해질 기계학습, 분리막에 흩어져 있다. [근거: Yoshida et al. 2003 (`yoshida2003_toner_electrostatic_charge_distribution_metal_contact`); Ozkan et al. 2010 (`ozkan2010_vgcnf_mechanical_properties_tensile`); Wang · Tang 2020 (`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`); Choi et al. 2024 (`choi2024_black_zirconia_cathode_coating_charge_diffusion`); Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`); Lee et al. 2026 (`lee2026_eecfp_dnn_electrolyte_ce_lmb`)]

여러 논문에서 되풀이되는 결과는 총량이나 한 지표가 맞아도 분포나 다른 성능까지 맞지는 않는다는 것이다. [근거: Yoshida et al. 2003 (`yoshida2003_toner_electrostatic_charge_distribution_metal_contact`); Wang · Tang 2020 (`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`); Choi et al. 2024 (`choi2024_black_zirconia_cathode_coating_charge_diffusion`); Lee et al. 2026 (`lee2026_eecfp_dnn_electrolyte_ce_lmb`); Park et al. 2026 (`park2026_ceramic_pp_separator`)]

검토 측은 여러 논문의 수치가 잰 계와 조건에 묶여 있다고 본다. 우리 황화물 복합양극 계산에는 수치보다 방법의 뼈대를 가져올 수 있다. [근거: Ozkan et al. 2010 (`ozkan2010_vgcnf_mechanical_properties_tensile`); Choi et al. 2024 (`choi2024_black_zirconia_cathode_coating_charge_diffusion`); Park et al. 2026 (`park2026_ceramic_pp_separator`); Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`); Balasubramanian et al. 2026 (`balasubramanian2026_rfb_electrolyte_kmc_lbm_preprint`)]

### 총량과 분포

총량이 맞는다는 사실은 입자별 분포가 맞는다는 증거가 되지 않는다. Yoshida et al. 2003에서는 벽과의 전달 계수가 토너의 질량당 총전하를, 토너끼리의 전달 계수가 주로 개별 전하분포를 바꾸었다. 검토 측이 그림에서 읽은 30 s의 총전하는 실험에서 약 −9.7 nC/g, 계산에서 약 −9.4 nC/g이다. 토너 간 계수를 낮추자 총전하는 거의 그대로였지만 분포는 측정 분포에 더 가까워졌다. 검토 측은 이 비교를 계수의 유일한 값을 찾은 결과로 보지 않으며, 원문은 분포의 통계적 적합도를 보고하지 않았다. [근거: Yoshida et al. 2003 (`yoshida2003_toner_electrostatic_charge_distribution_metal_contact`)]

전극 안에서도 어디서 반응하는지는 평균 거동만으로 드러나지 않는다. Wang · Tang 2020의 P2D 계산에서는 평형전위 곡선이 평탄하면 좁은 반응대가 이동했고, 가파르면 두께 전반이 함께 반응했다. 검토 측은 농도가 가장 높은 곳과 지금 반응이 가장 빠른 곳을 구별해야 한다고 본다. Eizenhammer et al. 2026은 C/50 반쪽셀 전압 곡선에서 LFP 입도분포를 역산해 모드 반경 34.48 nm를 얻었다. 검토 측은 이 분포가 SEM이나 TEM 영상으로 검증되지 않았다고 본다. [근거: Wang · Tang 2020 (`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`); Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`)]

### 지표 사이의 교환

한 지표에서 앞선 선택이 다른 지표에서 뒤처지는 사례가 여러 계에서 나왔다. Park et al. 2026에서 DB-PP는 이온전도가 가장 높았지만 800 µm Li 연속 도금에서 46 h에 단락됐다. Lee et al. 2026에서 DBE:Toluene은 풀셀 평균 CE 99.88 %로 두 번째였지만 20사이클 만에 80 %로 떨어졌다. Choi et al. 2024에서 첫 방전 용량이 가장 컸던 백색 코팅은 100회 뒤 유지율이 45.2%로 무피복 양극보다 낮았다. [근거: Park et al. 2026 (`park2026_ceramic_pp_separator`); Lee et al. 2026 (`lee2026_eecfp_dnn_electrolyte_ce_lmb`); Choi et al. 2024 (`choi2024_black_zirconia_cathode_coating_charge_diffusion`)]

교환을 다루는 방식은 논문마다 다르다. Park et al. 2026은 스퍼터 Al₂O₃ 초박막으로 기공구조를 그대로 두고 이온전도를 0.982에서 1.254 mS/cm로 올렸으며 단락시간도 늘렸다. Balasubramanian et al. 2026은 탄소펠트에서 표면적이 큰 전극은 δV̄에, 투과율이 큰 전극은 CA에 유리하다고 적었다. Choi et al. 2024는 같은 공정의 백색 코팅을 대조군에 두어 공통된 표면 보호와 코팅 재료에 따른 차이를 나눴다. 방전 펄스의 평균 순간 전압 강하는 백색 코팅 전극이 흑색 코팅 전극의 4.03배였다. [근거: Park et al. 2026 (`park2026_ceramic_pp_separator`); Balasubramanian et al. 2026 (`balasubramanian2026_rfb_electrolyte_kmc_lbm_preprint`); Choi et al. 2024 (`choi2024_black_zirconia_cathode_coating_charge_diffusion`)]

### 맞춘 값과 검증 범위

모델 보정 논문들은 절차가 작동함을 보였지만 실제 전지 예측의 오차는 대부분 보고하지 않았다. Planden et al. 2025의 PyBOP은 합성 자료에 넣은 음극 입자 확산계수 3.3e-14 m²/s와 접점 저항 10 mΩ을 참값 부근에서 되찾았다. 검토 측은 자료를 만든 모델과 맞춘 모델이 같아 실제 전지 예측까지 시험한 것은 아니라고 본다. Raynaud 2025의 BattMo는 수반 계산으로 보정과 형상 최적화를 지원한다고 적었지만 예측 오차와 보정 시간은 싣지 않았다. Eizenhammer et al. 2026은 풀셀 방전을 < 14 mV로 재현했다고 적었지만, 검토 측은 이 검증이 DFN 매개변수 세트와 함께 맞춘 결과라고 본다. [근거: Planden et al. 2025 (`planden2025_pybop_battery_model_parameterisation_design_optimisation`); Raynaud 2025 (`raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox`); Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`)]

실증 시험과 다패러다임 계산에서도 비교의 기준점이 쟁점이다. Miyazawa et al. 2025는 궤도 팩의 용량 감소가 약 2 %로 지상 대조의 약 3 %와 비슷했다고 보고했다. 검토 측은 궤도 팩의 첫 측정값이 원문이 기준으로 삼은 회차의 값보다 낮았다고 지적한다. 궤도 팩의 기본 특성 시험에서 셀 온도에 따른 용량 차이는 ≈ 2.4 %였고, 검토 측은 온도 보정 없이 정량 일치를 말하기 어렵다고 본다. Balasubramanian et al. 2026은 실험 검증 없이 kMC 결과를 LBM에 일방으로 결합했고, 검토 측은 그림이 본문 서술과 어긋나는 예외를 세 곳 짚었다. [근거: Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`); Balasubramanian et al. 2026 (`balasubramanian2026_rfb_electrolyte_kmc_lbm_preprint`)]

### 다른 계의 값

여러 논문의 값은 잰 계와 조건에 묶여 있어 우리 복합양극 계산에 그대로 들어가지 않는다. Ozkan et al. 2010의 축 인장 탄성률은 곧게 편 단섬유에서 PS 180 ± 60 GPa, HHT-LD 245 ± 52 GPa였다. 우리 DEM의 유효 접촉 강성은 입자 재배열과 입계 미끄럼, 미세 파괴를 묶어 나타내므로 단섬유 인장값에 맞추지 않는다. Choi et al. 2024의 광학 갭이나 원자 이동 장벽은 우리 압밀 계산에서 눌린 입자 사이의 접촉저항이나 역학 상수로 넣을 근거가 없다. Park et al. 2026의 이온전도도는 액체전해질을 머금은 고분자 분리막의 값이라 고체전해질 접촉망의 σ_ionic과 이름만 같고 물리가 다르다. [근거: Ozkan et al. 2010 (`ozkan2010_vgcnf_mechanical_properties_tensile`); Choi et al. 2024 (`choi2024_black_zirconia_cathode_coating_charge_diffusion`); Park et al. 2026 (`park2026_ceramic_pp_separator`)]

전극 반응과 셀 모델의 계산도 액체 전해질을 바탕으로 한다. Wang · Tang 2020의 유효 이온전도도는 액체가 기공을 채운 양극의 값이라 검토 측은 고체 복합 양극에 옮길 수 없다고 본다. Planden et al. 2025에서 맞춘 접점 저항은 고체 전해질의 입자 접촉이나 적층압 효과를 검증한 값이 아니다. Raynaud 2025의 BattMo도 액체 전해질용 DFN이 바탕이라 입자 접촉 저항이나 적층압을 다룬다는 근거가 되지 않는다. Miyazawa et al. 2025는 Li₆PS₅X의 X를 밝히지 않아 우리 계산의 Li₆PS₅Cl과 같은 조성이라고 단정할 수 없다. [근거: Wang · Tang 2020 (`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`); Planden et al. 2025 (`planden2025_pybop_battery_model_parameterisation_design_optimisation`); Raynaud 2025 (`raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox`); Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`)]

### 옮길 수 있는 방법

수치 대신 방법의 뼈대를 가져올 수 있는 논문이 여럿 있다. Yoshida et al. 2003처럼 벽 충돌과 입자 간 충돌을 구별하고 충돌한 자리에 전하를 남기는 방식은 우리 믹서 DEM에 적용할 수 있다. Eizenhammer et al. 2026의 층화 역변환 표본은 실측 연속 PSD를 우리 DEM의 K개 입자 템플릿으로 바꾸는 규약이 될 수 있다. 다만 우리 NCM811은 고용체이고 반경이 µm 수준이라 그 역산 자체는 원리적으로 안 된다. Balasubramanian et al. 2026의 kMC, RBF, LBM 일방 결합은 우리 DEM 단계 결합과 구조가 같고 되먹임이 없다는 한계도 같다. [근거: Yoshida et al. 2003 (`yoshida2003_toner_electrostatic_charge_distribution_metal_contact`); Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`); Balasubramanian et al. 2026 (`balasubramanian2026_rfb_electrolyte_kmc_lbm_preprint`)]

계산 설계와 데이터 해석의 틀도 빌릴 수 있다. Wang · Tang 2020을 따라 우리 계산에서 유효 이온·전자 전도도와 방전 전류를 고정한 채 실측 평형전위 곡선과 평탄화한 곡선이 내는 반응 폭을 비교할 수 있다. 기울기를 바꿔도 저전류 중앙 피크의 위치와 폭, 수명이 그대로라면 평형전위 피드백만으로 설명한다는 가설은 약해진다. Lee et al. 2026에서 Linear 모델은 train RMSE 0.16에서 test 3.05로 무너졌다. 우리 47-dopant cascade 결과는 표본이 이보다 작으므로 트리 기반 모델과 교차검증에 SHAP을 얹는 것이 현실적이다. [근거: Wang · Tang 2020 (`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`); Lee et al. 2026 (`lee2026_eecfp_dnn_electrolyte_ce_lmb`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| HHT-LD 단섬유 축 인장 탄성률 | 245 ± 52 GPa | Ozkan et al. 2010 (`ozkan2010_vgcnf_mechanical_properties_tensile`) |
| 가상 양극 5 C 이용률 상대 증가 | 103% | Wang · Tang 2020 (`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`) |
| 흑색 코팅 양극 100회 유지율(4.3 V) | 87.5% | Choi et al. 2024 (`choi2024_black_zirconia_cathode_coating_charge_diffusion`) |
| 황화물 단셀 120 °C 2100 h 보관 유지율 | 81 % | Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`) |
| PyBOP 설계 후 질량당 방전 에너지 | 381.9 Wh/kg | Planden et al. 2025 (`planden2025_pybop_battery_model_parameterisation_design_optimisation`) |
| LFP 역산 PSD 모드 반경(C/50) | 34.48 nm | Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`) |
| MeTHF:TTE Li–Cu 실측 Aurbach CE | 99.72 % | Lee et al. 2026 (`lee2026_eecfp_dnn_electrolyte_ce_lmb`) |
| C-DB-PP 단락시간(800 µm Li‖Cu) | 77 h | Park et al. 2026 (`park2026_ceramic_pp_separator`) |

### 아직 열린 문제

- 저전류 NMC811에서 반응이 집전체 쪽에서 시작한 뒤 중앙에서 계속 가장 빠르다는 관측은 아직 설명되지 않았다. 검토 측은 Wang · Tang 2020의 반쪽전지 계산이 이 관측을 입증하지 않는다고 보며, 같은 시간창의 깊이별 농도 변화량으로 피크 궤적을 추적해야 한다고 본다. [근거: Wang · Tang 2020 (`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`)]
- Yoshida et al. 2003에서 표면 자리 수에 따른 차이가 작았다는 결과는 PP의 질량당 총전하에 한정된다. 입자별 전하분포나 표면 전하 무늬가 수렴하는지는 검토되지 않았고, 토너 간 전달 계수의 유일한 값도 정해지지 않았다. [근거: Yoshida et al. 2003 (`yoshida2003_toner_electrostatic_charge_distribution_metal_contact`)]
- Miyazawa et al. 2025의 달 낮밤 모사 시험에서 용량이 뚜렷이 줄어든 원인은 사후 분석 과제로 남았다. 원문은 12 사이클 뒤 용량이 첫 회의 70 %를 넘었다고 보고했지만, 검토 측은 그림 판독으로는 ≈ 69–70 %라 확인하기 어렵다고 본다. [근거: Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`)]
- Eizenhammer et al. 2026의 역산 입도분포는 절대 크기가 문헌 상수 L_c와 Δμ_gap,∞에 묶여 있다. 검토 측은 반경 불확도가 원문의 < 5 %가 아니라 −8.7 / +10.5 %라고 본다. [근거: Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`)]

### 먼저 읽을 논문

1. Wang · Tang 2020 (`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`) — 반응이 전극 두께 어디서 일어나는지를 평형전위 곡선과 수송 저항으로 나눠 설명해 우리 NCM811 관측과 바로 대조된다.
2. Yoshida et al. 2003 (`yoshida2003_toner_electrostatic_charge_distribution_metal_contact`) — 벽 충돌과 입자 간 충돌을 나눈 DEM 구성과 총량과 분포의 차이를 함께 보여 주는 이 장의 유일한 DEM 논문이다.
3. Eizenhammer et al. 2026 (`eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`) — 실측 입도분포를 대표입자 표본으로 바꾸는 규약과 입자 수 수렴 점검이 우리 DEM 템플릿에 옮길 방법의 뼈대다.
4. Planden et al. 2025 (`planden2025_pybop_battery_model_parameterisation_design_optimisation`) — 합성 자료로 보정 절차를 검증하는 방식과 그 한계가 뒤의 BattMo, 입도 역산 논문의 검증 범위를 읽는 기준이 된다.

## 이 장의 논문 (14편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `yoshida2003_toner_electrostatic_charge_distribution_metal_contact` | Yoshida et al. 2003 | Estimation of electrostatic charge distribution of flowing toner particles in contact with metals | 토너 간 전하전달 계수를 낮추자 계산한 질량당 총전하는 거의 그대로였지만 개별 입자의 전하분포는 실험에 가까워졌다. |
| `ozkan2010_vgcnf_mechanical_properties_tensile` | Ozkan et al. 2010 | Mechanical properties of vapor grown carbon nanofibers | 고온 처리 등급은 표면 잔사를 제거한 등급보다 곧게 편 뒤의 축 인장 탄성률이 높았지만, 평균 공칭 파단강도는 낮고 강도의 산포도 작았다. |
| `wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode` | Wang · Tang 2020 | Thermodynamic Origin of Reaction Non-Uniformity in Battery Porous Electrodes and Its Mitigation | 초기 충전 상태가 고르면 전자와 이온의 수송 저항 차이가 먼저 반응할 면을 정하고, 이후에는 먼저 반응한 곳의 평형전위 하락이 반응률 차이를 줄인다. |
| `choi2024_black_zirconia_cathode_coating_charge_diffusion` | Choi et al. 2024 | A black zirconia cathode coating layer enabling facile charge diffusion and surface lattice stabilization for lithium-ion batteries | 액계 반쪽전지에서 두 지르코니아 코팅 모두 가스 방출을 줄였지만, 흑색 코팅은 백색 코팅보다 방전 중 전압 강하가 작고 용량 유지율이 높았다. |
| `miyazawa2025_iss_assb_demo` | Miyazawa et al. 2025 | Space Demonstration of All-Solid-State Lithium-Ion Batteries Aboard the International Space Station | 히터로 온도를 유지한 궤도 팩은 용량 손실이 작았지만, 지상에서 달의 낮과 밤을 모사한 충방전에서는 용량이 뚜렷이 줄었다. |
| `planden2025_pybop_battery_model_parameterisation_design_optimisation` | Planden et al. 2025 | PyBOP: A Python package for battery model optimisation and parameterisation | PyBOP은 합성 전압 자료에서 확산계수와 접점 저항을 되찾고, 같은 탐색 틀로 질량당 방전 에너지가 더 큰 양극 설계를 찾았다. |
| `raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox` | Raynaud 2025 | BattMo - Battery Modelling Toolbox | BattMo는 계산 그래프로 전기화학과 열을 연결하고, 실험에 맞춘 매개변수 보정과 셀 형상 최적화를 한 틀에서 지원한다. |
| `balasubramanian2026_rfb_electrolyte_kmc_lbm_preprint` | Balasubramanian et al. 2026 | Insights into Electrolyte Effects on Interfacial Kinetics and Transport in Porous Redox Flow Battery Electrodes: A Multiparadigm Modelling Study | MV 농도를 높이면 이중층 동역학은 좋아지지만 기공 수송은 나빠지고, 전극 표면적과 투과율은 서로 다른 지표를 좌우한다. |
| `eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell` | Eizenhammer et al. 2026 | Determining the Particle Size Distribution of an LiFePO₄ Electrode for Full-Cell Many-Particle Modeling | 입자 크기마다 다른 스피노달 간극 덕분에 C/50 반쪽셀 곡선에서 LFP 입도분포를 읽고, 그 분포로 풀셀 전압을 재현했다. |
| `hoffknecht2026_na_s_solid_state_operando_stack_pressure_eis_radiography` | Hoffknecht et al. 2026 | Operando Pressure Monitoring, EIS, and X‐Ray Imaging of Solid‐State Sodium‐Sulfur Batteries — Insights into Chemo‐Mechanical Degradation Mechanisms | (카드 없음) |
| `lee2026_eecfp_dnn_electrolyte_ce_lmb` | Lee et al. 2026 | Interpretable enhanced-ECFP-guided deep learning for rational electrolyte design and Coulombic efficiency prediction in lithium metal batteries | 농도 가중 분자지문으로 학습한 DNN을 SHAP으로 해석해 얻은 규칙대로 조합한 전해질이 Li–Cu CE 99.72 %를 냈다. |
| `lee2026_mixing_sequence_cam_se_carbon_microenvironment_composite_cathode` | Lee et al. 2026 | Microenvironments between cathode active materials and solid electrolytes for all-solid-state batteries | (카드 없음) |
| `park2026_ceramic_pp_separator` | Park et al. 2026 | Ultra-thin ceramic-coated dry-biaxially stretched polypropylene separator achieving balanced ionic transport and short-circuit resistance in lithium metal batteries | 건식 이축연신 PP 분리막에 스퍼터 Al₂O₃ 초박막을 입히면 기공구조는 그대로 두고 이온전도와 단락 저항이 함께 오른다. |
| `yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration` | Yoshitomi et al. 2026 | Numerical Analysis of Consolidation and Agglomerate Disintegration Behavior of Bimodal-Sized Particles Under Compression and Shear Application | (카드 없음) |
