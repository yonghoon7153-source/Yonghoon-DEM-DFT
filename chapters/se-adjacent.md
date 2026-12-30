# 인접 분야와 기초 이론

전해질 · 계면 · 장 `se-adjacent` · 논문 44편 · 읽기 카드 44편

> 표면 · 점착 이론, 전도성 고분자 바인더, 수계 전지 등 축 밖에서 참고하는 문헌.

## 장 서문 — 인접 문헌의 숫자는 조건을 붙여야만 옮길 수 있다

*읽기 카드 44편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-30*

고체전지 연구가 축 밖에서 참고하는 문헌은 크게 네 갈래다. 표면 에너지와 점착 이론, 술폰산 고분자 바인더, 우주용 전지의 저온 운용, 궤도 데이터센터의 전력 설계가 그것이다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`); Han et al. 2025 (`han2025_icep_binder_ultrahigh_loading_ncm811`); Penni J. Dalton 2021 (`dalton2021_iss_liion`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`)]

여러 카드에서 검토 측은 원문의 숫자가 몇 가지 조건에 묶여 있다고 본다. 측정 정의, 범함수, 덮임률, 운용 온도가 그런 조건이며, 이를 떼어 내고 옮기면 안 된다는 것이다. [근거: Mohammadi-Jam · Waters 2014 (`mohammadijam2014_inverse_gas_chromatography_review`); Maurer et al. 2015 (`maurer2015_mbd_adsorbates_metal_surfaces`); Spencer et al. 2022 (`spencer2022_review_tco_band_structure_oxides`); Moore et al. 2024 (`moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo`); Gan et al. 2026 (`gan2026_defective_carbon_orr_selectivity_review`); Wu et al. 2026 (`wu2026_tmd_intercalation_engineering_review`)]

궤도 데이터센터 문헌은 대부분 배터리 사양을 밝히지 않는다. 그래서 일식용 저장량과 셀 온도는 아직 각 연구의 가정으로 남아 있다. [근거: ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`); Agüera y Arcas et al. 2026 (`arcas2025_suncatcher`); Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]

### 기하평균은 어디까지

계면 결합을 표면 장력의 기하평균으로 어림하는 규칙은 분산 성분에만 성립한다. Fowkes 1964는 분산 성분 γ^d만 기하평균으로 묶어 물–Hg 계면 장력을 424.8 ± 4.4로 예측했고, 이 값은 실측 426–7과 맞았다. 같은 원문에서 실리카와 물 사이의 극성 초과는 368로, 분산 항보다 훨씬 컸다. Van Oss et al. 1988은 총 표면 장력에 기하평균을 쓰면 유기 액체–물 계면 장력이 실측 1.7–51 mJ/m²와 맞지 않는다고 적고, 산·염기 성분을 교차항으로 다뤘다. 이 틀에서는 계면 장력이 음수가 될 수도 있다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`)]

배터리 소재의 표면 에너지는 계산과 측정 모두 비어 있다. Fowkes 1964에는 NCM이나 황화물 값이 없다. Van Oss et al. 1988의 산화물·황화물 분류는 측정값이 아니라고 검토 측은 본다. Kim et al. 2012는 LiNiO₂의 표면 에너지가 모든 면에서 LiCoO₂보다 낮다고 계산했지만, 검토 측은 48 원자 슬랩이 크기에 수렴하지 않아 순위와 방향만 믿을 만하다고 본다. Mohammadi-Jam · Waters 2014의 IGC는 분말의 분산 성분을 재지만 값이 덮임률에 따라 크게 바뀌어, 우리는 NCM과 SE 분말을 같은 기계, 같은 덮임률, 같은 온도에서 재야 판가름 비의 분산 부분을 얻을 수 있다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`); Kim et al. 2012 (`kim2012_lno_lco_surface_energy_morphology_dft`); Mohammadi-Jam · Waters 2014 (`mohammadijam2014_inverse_gas_chromatography_review`)]

### 숫자가 묶인 조건

Ag와 흑연 계면의 점착 크기는 분산을 어떻게 다루느냐에 따라 달라진다. Giovannetti et al. 2008은 LSDA로 Ag를 약결합군으로 나눴지만, 검토 측은 그 에너지가 vdW 보정 없는 값이라 점착 크기로 쓰면 안 된다고 본다. Maurer et al. 2015에서는 그래핀/Ag(111)의 vdW^surf 위에 MBD를 얹자 결합이 72에서 45 meV/C로 줄었고, 이 계에는 실험값이 없다. 실험 앵커는 Wang et al. 2015가 잰 흑연 비정합 벽개에너지 0.37 ± 0.01 J/m²이고, AB 값 0.39 ± 0.02 J/m²는 여기에 이론 σ₀를 더한 합성값이다. 그래서 우리 W는 분산 모델을 조건으로 붙여 적어야 한다. [근거: Giovannetti et al. 2008 (`giovannetti2008_doping_graphene_metal_contacts`); Maurer et al. 2015 (`maurer2015_mbd_adsorbates_metal_surfaces`); Wang et al. 2015 (`wang2015_graphite_cleavage_energy`)]

전자구조 보정값, 대규모 계산, 상용 셀의 진단 지표, 산란 곡선의 차이도 같은 이유로 옮겨 쓰기 어렵다. Moore et al. 2024에서 Ni의 선형 응답 Ueff는 5.258 ± 0.773 eV로 MP 기본값 6.2 eV보다 낮았고, 원문은 국소 투영 방식이 다른 Quantum ESPRESSO에 VASP 값을 옮길 수 없다고 밝혔다. Xu, Zhang et al. 2026은 1,132만 원자 Li/LGPS 계면을 O(N) DFT로 풀었지만, 검토 측은 정확도 검증 수치가 없어 재료 결과의 근거로 인용할 수 없다고 본다. Kim et al. 2027이 액체 전해질 원통형 셀의 충전 끝 저항으로 만든 지표는 10회째 SOH와 r = 0.75로 이어졌지만, 검토 측은 이 값을 다른 셀 설계나 전고체 셀의 기준으로 쓰지 말라고 적었다. 두 산란 곡선을 맞춘 뒤 남는 차이로 상전이를 가린 Yang et al. 2026도 전이가 있는지 이미 아는 시료에서 얻은 결과이고, 그 차이의 문턱값은 정하지 않았다. [근거: Moore et al. 2024 (`moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo`); Xu, Zhang et al. 2026 (`xu2026_xlsdft_linear_scaling_100m_atoms`); Kim et al. 2027 (`kim2027_kinetic_diagnostic_li_plating_electrode_balance_cylindrical_cells`); Yang et al. 2026 (`yang2026_diffpy_morph_model_independent_1d_comparison_pdf_diffraction`)]

### 술폰산 고분자의 몫

술폰산기를 단 고분자가 전극에서 접착과 Li⁺ 수송을 함께 맡는다는 주장이 이어져 왔다. Patil et al. 1987은 술폰산염 곁사슬이 주입 전하를 내부에서 보상하는 자기도핑을 제시했지만, 자기도핑만의 전도도는 10⁻² S/cm였고 검토 측은 이를 예비값으로 본다. Han et al. 2025의 ICEP-8 바인더는 62.4 mg cm⁻² 양극을 균열 없이 작동시켰다. Jung et al. 2026은 PAMPS를 붙인 CNT로 58.4 mg cm⁻²까지 균일하게 캐스팅했고, 분해된 술폰산이 애노드 SEI까지 바꾼다고 적었다. Noh et al. 2026은 PEDOT:PSS/PEG 바인더로 LFP 전극의 비활성 함량을 줄였다. [근거: Patil et al. 1987 (`patil1987_self_doped_conducting_polymers`); Han et al. 2025 (`han2025_icep_binder_ultrahigh_loading_ncm811`); Jung et al. 2026 (`jung2026_pamps_cnt_crosstalk_high_loading_lmb`); Noh et al. 2026 (`noh2026_pedotpss_peg_swcnt_binder_ultrahigh_loading_lfp`)]

이 실험들이 내놓은 분자 수준 수치는 그대로 인용하기 어렵다. Han et al. 2025에서 검토 측은 AN 조각이 PVDF보다 약하게 붙으므로, 조성으로 가중하면 DFT 결론이 뒤집힐 수 있다고 본다. Noh et al. 2026의 −3.62 eV는 스핀과 hole 위치가 정해지지 않은 상태의 값이라고 검토 측은 지적한다. Han et al. 2025와 Jung et al. 2026의 이온전도도는 전해질을 주입한 막에서 잰 값이고, 세 논문 모두 액체 전해질 셀이다. 그래서 우리 SDCP 계산은 이 논문들을 부호 방향과 방법 선례로만 쓴다. [근거: Han et al. 2025 (`han2025_icep_binder_ultrahigh_loading_ncm811`); Jung et al. 2026 (`jung2026_pamps_cnt_crosstalk_high_loading_lmb`); Noh et al. 2026 (`noh2026_pedotpss_peg_swcnt_binder_ultrahigh_loading_lfp`)]

### 저온 성능의 조건

우주용 전지의 저온 실적은 대부분 온도를 관리한 조건에서 나왔다. Dalton 2021이 보고한 ISS 배터리는 셀 히터와 암모니아 냉각 루프로 온도를 조절했다. West et al. 2021의 헬리콥터는 비행 전에 배터리를 약 20 °C로 예열했다. Atkinson 2026이 전한 NASA 전고체 코인셀은 −80 °C에서 작동했지만, −170~+100 °C는 노출 뒤 손상이 없었다고 보고한 범위다. 검토 측은 이 기사에 용량, 출력, 충전 여부가 없어 성능 사양으로 읽지 않는다. [근거: Penni J. Dalton 2021 (`dalton2021_iss_liion`); West et al. 2021 (`perseverance_ingenuity_battery`); Joe Atkinson 2026 (`nasa_spears_2026`)]

액체 전해질의 극저온 기준점은 총 이온전도도와 저율 셀 시험으로 나뉜다. Rustomji et al. 2017의 0.1 M LiTFSI/FM은 −60 °C에서 1.1 mS·cm⁻¹를 보였다. 같은 연구에서 조성이 다른 전지는 C/10에서 상온 방전용량의 60.6%를 냈다. Lu et al. 2024의 FAN 전해질은 −70 °C에서 11.9 mS cm⁻¹를 보였다. 우리 계산이 구한 Li₆PS₅Cl과 Li₅.₄PS₄.₄Cl₁.₆의 리튬 자기확산은 이 총 이온전도도와 다른 물리량이어서, 두 값으로 저온 성능의 순위를 매길 수 없다. [근거: Rustomji et al. 2017 (`rustomji2017_liquefied_gas_electrolytes`); Lu et al. 2024 (`lu2024_ligand_channel_ultrafast_li_conduction`)]

### 궤도에 배터리가 필요한가

궤도 데이터센터 제안들은 일조가 긴 궤도를 골라 일식용 저장을 줄이거나 없애려 한다. Feilden 2024는 큰 배터리 없이 연속 운전할 수 있다고 보았다. Bargatin et al. 2025는 고도 약 1,600 km에서 지구 그림자를 피한다고 전제했다. 검토 측은 두 문서 모두 일식 길이나 비상 전원을 제시하지 않아, 이 설계 의도를 배터리를 싣지 않는다는 사양으로 읽을 수 없다고 본다. Agüera y Arcas et al. 2026과 ASCEND 타당성 조사도 배터리를 다루지 않았지만, 검토 측은 이를 배터리를 배제한 근거로 보지 않는다. [근거: Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Agüera y Arcas et al. 2026 (`arcas2025_suncatcher`); ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`)]

일식을 그대로 두었을 때의 저장 부담은 Turyshev 2026의 두 논문이 계산했다. 운용·정비 논문은 35 분 일식에서 배터리 시스템 질량을 4.9–9.7 t/MW로 잡았다. 같은 논문은 6 년마다 전량 교체할 때 교체분을 0.8–1.6 t/(MW·yr)로 계산했다. 경제성 논문을 두고 검토 측은 550 km 최장 식에서 배터리가 0.742 MWh를 전달해야 한다고 검산했다. 우리 임무 모델은 이처럼 유지할 부하를 식 시간에 걸쳐 적분해 배터리 에너지를 구하되, 어떤 작업을 궤도에 남길지부터 정해 부하를 좁힌다. [근거: Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`); ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`); Rajiv Thummala & Gregory Falco 2025 (`thummala2025_when_compute_2512_17054`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 물–Hg 계면 장력 예측(분산 성분) | 424.8 ± 4.4 | Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`) |
| 흑연 비정합 벽개에너지(대기 중) | 0.37 ± 0.01 J/m² | Wang et al. 2015 (`wang2015_graphite_cleavage_energy`) |
| 그래핀/Ag(111) 결합, PBE+MBD | 45 meV per C atom at 3.23 Å | Maurer et al. 2015 (`maurer2015_mbd_adsorbates_metal_surfaces`) |
| Ni-d의 MP 기본 Ueff | 6.2 eV | Moore et al. 2024 (`moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo`) |
| ICEP-8 양극 최고 로딩 면적용량 | 12.5 mAh cm⁻² | Han et al. 2025 (`han2025_icep_binder_ultrahigh_loading_ncm811`) |
| FAN 전해질 −70 °C 총 이온전도도 | 11.9 mS cm⁻¹, −70 °C | Lu et al. 2024 (`lu2024_ligand_channel_ultrafast_li_conduction`) |
| NASA 전고체 셀 작동 최저 온도 | −80 °C | Joe Atkinson 2026 (`nasa_spears_2026`) |
| 35분 일식 배터리 시스템 질량 | 4.9–9.7 t/MW | Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`) |

### 아직 열린 문제

- 황화물 고체전해질의 γ^d와 산·염기 성분은 어느 카드에도 측정값이 없다. LPSCl은 물과 극성 양성자 용매와 반응해 세 액체 접촉각 경로를 쓸 수 없다. IGC로 재려면 극성 탐침의 반응성과 글로브박스 충전부터 시험해야 한다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`); Mohammadi-Jam · Waters 2014 (`mohammadijam2014_inverse_gas_chromatography_review`)]
- 궤도 데이터센터가 일식과 비상 상황에 대비해 배터리를 얼마나 실을지는 아직 정해지지 않았다. 셀이 어느 온도에 머물지도 정해지지 않았다. 제시된 온도는 연산 칩, 냉각수, 방열면의 값이고 배터리 셀의 값이 아니다. [근거: Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Chen et al. 2026 (`chen2026_hot_ai_cold_space_thermal_scheduling`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]
- 전고체 셀이 월야에서 상시 보온을 줄일 수 있는지는 확인되지 않았다. Atkinson 2026의 기사에는 예열 에너지와 체류 시간이 없다. Van Velson et al. 2024의 열스위치 시험도 월야 전체의 무가열 생존이나 배터리 재시동을 입증하지 않는다. [근거: Joe Atkinson 2026 (`nasa_spears_2026`); Van Velson et al. 2024 (`ttu_ices_lunar_night`)]
- Gao et al. 2023에서는 어느 양극이 감마선에 강한지가 비교 기준에 따라 뒤집힌다. 유지율 차이로 보면 NCM811의 손실이 가장 작다. 상대 감소율로 보면 LFP의 손실이 가장 작다. 이 결과는 황화물 전고체전지가 더 강하다는 증거도 아니다. [근거: Gao et al. 2023 (`gao2023_gamma_radiation_li_metal_battery_component_degradation`)]

### 먼저 읽을 논문

1. Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`) — 기하평균 결합 규칙의 원전으로, 이 규칙이 분산 성분에만 해당한다는 출발점을 준다.
2. Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`) — 극성 상호작용을 산·염기 교차항으로 다루어 계면 장력이 음수가 될 수 있음을 보인다.
3. Wang et al. 2015 (`wang2015_graphite_cleavage_energy`) — 흑연 점착 계산을 대조할 유일한 실험 앵커이며, 측정값과 합성값을 구분하는 법을 보여 준다.
4. Penni J. Dalton 2021 (`dalton2021_iss_liion`) — 우주용 리튬이온 배터리의 셀 격리, 열 차단, 온도 제어 기준선을 한 번에 정리한다.
5. Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`) — 식 시간과 부하로 배터리 에너지와 질량을 구하는 계산 틀을 가장 명시적으로 적었다.

## 이 장의 논문 (44편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `ascend_horizon` |  | ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND 컨소시엄 (EU Horizon Europe) | 유럽의 우주 데이터센터 타당성 조사는 궤도에서 조립할 발전·방열 구조를 제시했지만 배터리 탑재 여부는 밝히지 않았다. |
| `jeio_tc3_me_065` |  | JEIO TECH TC3-ME-065 온도 챔버 공식 사양 — JEIO TECH | TC3-ME-065의 공칭 범위는 −20~100 °C지만 5 °C 미만의 연속 운전 허용 시간은 운전 환경에 따라 달라질 수 있다. |
| `fowkes1964_attractive_forces_interfaces_dispersion` | Fowkes 1964 | ATTRACTIVE FORCES AT INTERFACES | 계면을 건너는 인력이 분산력뿐이면 γ₁₂ = γ₁ + γ₂ − 2√(γ₁^dγ₂^d)이고, 극성 상호작용은 따로 초과 항으로 남는다. |
| `patil1987_self_doped_conducting_polymers` | Patil et al. 1987 | Self-doped conducting polymers | 공유결합된 술폰산염이 주입 전하를 내부에서 보상하는 자기도핑 개념과 첫 수용성 전도성 고분자를 제시했으나 전도도는 예비값이다. |
| `vanoss1988_lifshitz_vdw_acid_base_interfacial` | Van Oss et al. 1988 | Interfacial Lifshitz-van der Waals and polar interactions in macroscopic systems | 표면 장력을 LW 성분과 산·염기 성분으로 나누면 극성 상호작용은 교차항을 따르고, 계면 장력은 음수가 될 수도 있다. |
| `giovannetti2008_doping_graphene_metal_contacts` | Giovannetti et al. 2008 | Doping Graphene with Metal Contacts | 약하게 붙는 금속도 그래핀을 도핑하며, 교환 반발 전위계단 때문에 n/p 교차가 W_M ≈ 5.4 eV로 밀린다. |
| `kim2012_lno_lco_surface_energy_morphology_dft` | Kim et al. 2012 | First-principles and experimental investigation of the morphology of layer-structured LiNiO2 and LiCoO2 | 같은 48 원자 슬랩 GGA+U 계산에서 LiNiO₂의 표면 에너지는 모든 면에서 LiCoO₂보다 낮고, 원문은 이를 작은 1차입자의 원인으로 제안한다. |
| `liu2013_cage_methane_adsorption_hydrate_nucleation` | Liu et al. 2013 | Effects of cage type and adsorption face on the cage–methane adsorption interaction: Implications for hydrate nucleation studies | 물 cage의 면이 클수록 메탄 흡착이 세지고, 7각형 이상 면에서는 흡착 대신 통과가 일어난다. |
| `baseden2014_dft_by_hand_helium_atom` | Baseden · Tye 2014 | Introduction to Density Functional Theory: Calculations by Hand on the Helium Atom | He 손계산에서 HF와 Xα-DFT는 교환 한 항만 다르다. 그 근사가 자기반발을 남겨 궤도가 부풀고 에너지가 높아진다. |
| `mohammadijam2014_inverse_gas_chromatography_review` | Mohammadi-Jam · Waters 2014 | Inverse gas chromatography applications: A review | IGC는 탐침 증기의 머무름으로 분말의 분산 성분과 산염기 성분을 재며, 값은 덮임률을 밝혀야 비교할 수 있다. |
| `maurer2015_mbd_adsorbates_metal_surfaces` | Maurer et al. 2015 | Many-body dispersion effects in the binding of adsorbates on metal surfaces | vdW^surf 위에 MBD를 얹으면 Ag(111) 위 세 흡착계의 결합이 약해지고 높이가 늘어, 실험이 있는 두 계에서 일치가 좋아진다. |
| `wang2015_graphite_cleavage_energy` | Wang et al. 2015 | Measurement of the cleavage energy of graphite | 자기수축 측정으로 흑연 비정합 벽개에너지 0.37 J/m²를 직접 얻었고, AB 값 0.39는 이론을 더한 합성값이다. |
| `bowens2017_iss_liion_startup_cycling` | Bowens, Dalton, North & Balcer 2017 | International Space Station Lithium-Ion Battery Start-Up and Cycling | 국제우주정거장(ISS)의 첫 두 리튬이온 전력 채널은 셀당 충전 끝 전압을 3.95 V로 두고 ≈4,800회의 궤도 충방전을 거쳤다. |
| `nasa_jsc20793_revD` | NASA Johnson Space Center, JSC-20793 Rev D 2017 | Crewed Space Vehicle Battery Safety Requirements | JSC-20793 Rev D의 등록 기록은 전지 내부와 주변의 설계 조치뿐 아니라 전지를 안전하게 취급하고 사용할 수 있다는 입증도 규격의 목적으로 명시한다. |
| `rustomji2017_liquefied_gas_electrolytes` | Rustomji et al. 2017 | Liquefied gas electrolytes for electrochemical energy storage devices | 가압 액화가스 전해액을 쓴 리튬 금속 전지는 −60 °C에서 C/10으로 충전과 방전을 모두 수행해 +25 °C 방전용량의 60.6%를 냈다. |
| `dalton2021_iss_liion` | Penni J. Dalton 2021 | International Space Station Lithium-Ion Battery Safety Considerations | 과충전·과방전·과열에는 두 고장이 겹쳐도 보호하는 제어를 적용했고, 셀 내부 단락에는 결함 선별과 물리적 봉쇄로 대비했다. |
| `perseverance_ingenuity_battery` | West et al. 2021 | Battery System Design, Testing, and Operation for the Mars Perseverance Rover and Ingenuity Helicopter | 로버 전지는 −20 °C 방전에서 용량 기준을 넘었고, 헬리콥터는 비행 전에 전지를 약 20 °C로 예열했다. |
| `spencer2022_review_tco_band_structure_oxides` | Spencer et al. 2022 | A review of band structure and material properties of transparent conducting and semiconducting oxides: Ga2O3, Al2O3, In2O3, ZnO, SnO2, CdO, NiO, CuO, and Sc2O3 | 아홉 가지 산화물의 물성을 문헌에서 모아 보니 bandgap과 절연파괴장은 측정 정의, 시료, 도핑에 따라 크게 갈렸다. |
| `gao2023_gamma_radiation_li_metal_battery_component_degradation` | Gao et al. 2023 | Radiation effects on lithium metal batteries | 20 kGy의 감마선을 쬔 셀은 대조군보다 용량 유지율이 낮았고, 부품별 시험에서는 전해질만 조사한 셀의 감소폭이 가장 컸다. |
| `whitten2023_ups_practical_best_practices` | Whitten 2023 | Ultraviolet photoelectron spectroscopy: Practical aspects and best practices | UPS에서 일함수는 바이어스를 건 SECO에서, VBM과 IE는 가전자대 onset 외삽에서 읽고, 신뢰도는 표면 청정과 대전 진단이 가른다. |
| `feilden2024_starcloud_train_ai_in_space` | Feilden 2024 | Why we should train AI in space | 햇빛이 거의 끊기지 않는 궤도에서 큰 배터리 없이 학습 전력을 대고, 연산에서 생긴 열은 방열판으로 내보낸다는 구상이다. |
| `lu2024_ligand_channel_ultrafast_li_conduction` | Lu et al. 2024 | Ligand-channel-enabled ultrafast Li-ion conduction | 1.3 M LiFSI/FAN은 −70 °C에서 11.9 mS cm⁻¹를 보였고, 흑연‖NMC811 파우치는 −65 °C에서 0.62 Ah를 냈다. |
| `moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo` | Moore et al. 2024 | High-throughput determination of Hubbard U and Hund J values for transition metal oxides via the linear response formalism | Ni의 유효 보정값은 산화물마다 다르며, 6.2 eV는 선형 응답 결과가 아니라 Materials Project의 기본값이다. |
| `mulks2024_hard_soft_electrons_holes` | Mulks 2024 | Hard and soft electrons and holes | 같은 기하에서 전자 하나와 둘을 넣고 뺀 밀도의 2차 차분으로 분자의 hard 자리와 soft 자리를 부호 하나로 가린다. 다만 정량 예측자는 아니다. |
| `ttu_ices_lunar_night` | Van Velson et al. 2024 | Thermal Switch Development for Small Rover Lunar Night Survival | 벨로즈 간격을 넓힌 열진공 재시험에서 냉각판이 −150 °C 아래로 식어도 프레임과 벨로즈는 약 −15 °C에 머물렀다. |
| `bargatin2025_tether_2512_09044` | Bargatin et al. 2025 | Tether-Based Architecture for Solar-Powered Orbital AI Data Centers | 지구 그림자를 피하는 궤도를 택해 일식용 저장을 생략하고, 각 노드에서 만든 태양광 전력을 그 자리에서 추론에 쓴다는 구상이다. |
| `han2025_icep_binder_ultrahigh_loading_ncm811` | Han et al. 2025 | Ionically Conductive Elastic Polymer Binder for Ultrahigh Loading Electrode in High‐Energy‐Density Lithium Batteries | 세 기능을 한 트리블록에 담은 ICEP 바인더로 62.4 mg cm⁻² 양극이 균열 없이 돌고 파우치 377.6 Wh kg_cell⁻¹를 냈다. |
| `thummala2025_when_compute_2512_17054` | Rajiv Thummala & Gregory Falco 2025 | When to compute in space | 가상 침입 탐지에서는 궤도 데이터센터가 근소하게 앞섰고, 가상 인공지능 학습에서는 지상 데이터센터가 앞섰다. |
| `arcas2025_suncatcher` | Agüera y Arcas et al. 2026 | Toward a future space-based, highly scalable AI infrastructure system design | 태양광 위성을 가까운 편대로 묶으면 상용 광송수신기로 링크당 ~10 Tbps의 연산망을 구성할 수 있다는 계산이다. |
| `chen2026_hot_ai_cold_space_thermal_scheduling` | Chen et al. 2026 | Hot AI in Cold Space: Thermal-Crosstalk-Aware Scheduling for Sustainable Orbital AI Clusters | 잘 식는 노드에 일을 더 주자 가장 뜨거운 칩의 반복 평균 온도는 낮아졌지만, 연산 이용률은 위성 편대보다 액체 냉각 구조에서 더 크게 올랐다. |
| `gan2026_defective_carbon_orr_selectivity_review` | Gan et al. 2026 | Unraveling the Catalytic Mechanisms of Defective Carbons for Selective 2e⁻/4e⁻ Oxygen Reduction: From Intrinsic Defects to Synergies with Heteroatoms and Single-Metal Atoms | ORR 경로는 결함 밀도나 도펀트 하나로 정해지지 않는다. 결함 정체, 기하, 배위가 만든 전자구조가 *OOH의 O–O 결합 보존 여부를 정한다. |
| `jung2026_pamps_cnt_crosstalk_high_loading_lmb` | Jung et al. 2026 | Enhanced Kinetics and Dual‐Interfacial Stability in High‐Areal‐Loading Electrodes for Lithium Metal Batteries via Crosstalk‐Active Polymer‐Functionalized Carbon Nanotubes | PAMPS 그래프팅 CNT는 고로딩 캐소드를 가능하게 하고, 분해된 술폰산이 애노드 SEI까지 바꿔 양쪽 계면을 안정화한다. |
| `kim2026_electrolyte_interfacial_reactivity_alloying_anode_pulverization` | Kim et al. 2026 | Electrolyte Interfacial Reactivity Regulates Alloying Anode Pulverization | 같은 NaPF₆ 염에서 EC/PC는 Bi 음극을 nm 크기로 미분화시켜 10 사이클 안에 무너뜨리고, TEGDME는 수명을 지킨다. |
| `li2026_li_kinetic_promoter_aqueous_mn_sulfur` | Li et al. 2026 | Activating Aqueous Multivalent Metal–Sulfur Electrochemistry via Kinetic Promoter | 1 m MnCl₂에 LiCl 20 m을 더하면 황 양극이 고율에서 큰 용량을 내지만, 장벽을 낮춘다는 DFT 근거는 간접적이다. |
| `nasa_spears_2026` | Joe Atkinson 2026 | NASA Develops Batteries to Power Humanity’s Return to Moon | 미국 항공우주국(NASA)은 −170 °C 노출 뒤에도 셀에 손상이 없었다며 상시 보온 대신 사용 전 예열을 제안했다. |
| `noh2026_pedotpss_peg_swcnt_binder_ultrahigh_loading_lfp` | Noh et al. 2026 | Enabling ultra-high-loading LiFePO4 cathodes via a conductive binder architecture with minimized inactive content | PPP 바인더 하나로 비활성 함량을 4 wt%로 줄였고, SWCNT와 탄소 코팅 Al을 더해 1 wt%에서도 8 C 동작을 보였다. |
| `turyshev2026a_space_ai_dc_physics` | Slava G. Turyshev 2026 | Orbital Data Centers: Spacecraft Constraints and Economic Viability | 그림자 통과가 없는 고일조 설계에서도 연산 부하 1 MW를 유지하려면 태양전지판 5,640 m²와 350 K 방열판 2,500 m²가 필요하다. |
| `turyshev2026b_orbital_ai_dc_eclipse_battery` | Turyshev 2026 | Operations, Maintenance, and Industrial Scaling of MW-Class Orbital Data Centers | 연속 운전이 목표라면 고일조 궤도의 이점은 처음 싣는 배터리뿐 아니라 이후 보급할 교체분까지 줄이는 데 있다. |
| `vanberkel2026_interconnect_bottlenecks` | Kees van Berkel 2026 | The Cost and Network Limits of Space-Based AI Compute | 위성 안에서 끝나는 추론은 지상 랙과 같은 성능 상한을 가질 수 있지만, 토러스로 연결한 군집의 학습은 위성 간 대역폭에 막힌다. |
| `wu2026_tmd_intercalation_engineering_review` | Wu et al. 2026 | Recent progress in intercalation engineering of transition metal dichalcogenides for energy storage and conversion | 층상 TMD 삽입 공학을 113편 인용으로 정리한 리뷰이며, 인용된 계산값은 조건이 빠져 그대로 옮겨 쓸 수 없다. |
| `xu2026_xlsdft_linear_scaling_100m_atoms` | Xu, Zhang et al. 2026 | Extreme-Scale Linear-Scaling Kohn-Sham DFT at 100 Million Atoms: Bridging Quantum Simulations and Experiments | 밀도행렬 근시안성으로 KS-DFT를 O(N)으로 만들어 2억 원자 Si와 1,132만 원자 Li/LGPS 계면을 풀었지만 정확도 검증은 없다. |
| `yang2026_diffpy_morph_model_independent_1d_comparison_pdf_diffraction` | Yang et al. 2026 | diffpy.morph: Python tools for model-independent comparisons between sets of one-dimensional functions | 열팽창과 열 번짐을 걷어 내면 세 시료 중 전이가 있는 IrTe₂만 차이가 크게 남고, 그것이 상전이라는 해석은 앞 연구의 구조 모형이 확인해 주었다. |
| `yu2026_pvdf_mos2_anion_solvent_confinement` | Yu et al. 2026 | Composite Polymer Electrolytes With Hierarchical Confinement of Anions and Solvents for Stable Solid‐State Li Metal Batteries | MoS₂ 필러 7.5 wt%는 PVDF 막의 전도도와 Li 금속 계면 안정성을 함께 높였지만, 이를 받치는 계산은 약하다. |
| `kim2027_kinetic_diagnostic_li_plating_electrode_balance_cylindrical_cells` | Kim et al. 2027 | Kinetic diagnostic framework for early-life screening of Li-ion batteries prone to Li-plating-induced deterioration in health | Li 석출 위험을 가리려고 처음에 잰 충전 끝 저항 신호는 10회째 건강 상태(SOH)와 이어지지만, 처음 용량이 더 세게 이어진다. |
