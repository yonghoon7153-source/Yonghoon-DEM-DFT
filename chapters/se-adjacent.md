# 인접 분야와 기초 이론

전해질 · 계면 · 장 `se-adjacent` · 논문 42편 · 읽기 카드 42편

> 표면 · 점착 이론, 전도성 고분자 바인더, 수계 전지 등 축 밖에서 참고하는 문헌.

## 장 서문 — 인접 분야의 값은 조건을 붙여야 옮길 수 있다

*읽기 카드 42편을 엮어 쓴 글 · 항목 29개 중 29개 검증 통과 · 2026-12-07 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

표면·점착 이론, 술폰산 고분자 바인더, 우주 전원 문헌은 고체전지 계산과 시험이 빌려 쓰는 값과 틀을 준다. 그러나 카드 대부분은 그 값이 특정 성분, 계산 규약, 시험 조건에 묶여 있어 그대로 옮길 수 없다고 정리한다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`); Mohammadi-Jam · Waters 2014 (`mohammadijam2014_inverse_gas_chromatography_review`); Maurer et al. 2015 (`maurer2015_mbd_adsorbates_metal_surfaces`); Lu et al. 2024 (`lu2024_ligand_channel_ultrafast_li_conduction`); Joe Atkinson 2026 (`nasa_spears_2026`)]

궤도 데이터센터 구상들은 배터리 사양을 비워 두거나 해석식으로만 제시한다. 그래서 일식 동안의 저장 질량과 셀 온도는 아직 열린 문제로 남아 있다. [근거: ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`); Agüera y Arcas et al. 1946 (`arcas2025_suncatcher`); Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]

### 기하평균 규칙의 범위

기하평균 결합 규칙은 총 표면 장력이 아니라 분산 성분에만 성립한다. Fowkes 1964는 분산력만 건너는 계면의 장력을 γ₁₂ = γ₁ + γ₂ − 2√(γ₁^dγ₂^d)로 썼다. 이 식으로 예측한 물–Hg 계면 장력 424.8 ± 4.4는 실측 426–7과 맞았다. Van Oss et al. 1988은 산·염기 성분이 받개와 주개의 교차항을 따르므로 계면 장력이 음수가 될 수 있다고 적었다. 두 원전은 극성 상호작용을 기하평균과 따로 다뤄야 한다는 데서 만난다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`)]

이 틀을 배터리 소재에 쓰려면 성분값이 먼저 필요하지만 두 원전 모두 그 값을 주지 않는다. Fowkes 1964에는 NCM이나 황화물 값이 없고, 검토 측은 실리카 γ^d가 표에 따라 78과 123으로 달라 ±25 % 이상의 불확실을 감안해야 한다고 본다. Van Oss et al. 1988의 산화물·황화물 분류는 검토 측 판단으로 측정값이 아닌 한 문장이다. Mohammadi-Jam·Waters 2014의 IGC는 분말의 분산 성분을 직접 재지만 값이 덮임률에 따라 달라 같은 조건의 값끼리만 비교할 수 있다. LPSCl은 물과 반응하므로 우리는 세 액체 접촉각 대신 IGC, AFM 콜로이드 탐침, Lifshitz–DFT 경로로 성분을 구해야 한다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`); Mohammadi-Jam · Waters 2014 (`mohammadijam2014_inverse_gas_chromatography_review`)]

### 분산 보정과 실험 앵커

같은 Ag(111) 위 그래핀이라도 분산을 다루는 방식에 따라 결합 세기가 크게 달라진다. Maurer et al. 2015는 vdW^surf 위에 MBD를 얹자 결합이 72에서 45 meV/C로 줄고 높이가 3.05에서 3.23 Å로 늘었다고 적었다. Giovannetti et al. 2008은 vdW 보정 없는 LSDA로 Ag 결합에너지 0.043 eV / C 원자와 평형 거리 3.33 Å를 얻었다. 검토 측은 이 LSDA 값을 물리적 점착 크기로 쓰지 말고 약결합군이라는 부류 구분에만 쓰라고 본다. [근거: Giovannetti et al. 2008 (`giovannetti2008_doping_graphene_metal_contacts`); Maurer et al. 2015 (`maurer2015_mbd_adsorbates_metal_surfaces`)]

흑연 계면의 실험 기준은 벽개에너지 측정 하나이며, 그 값도 측정과 이론을 나눠 읽어야 한다. Wang et al. 2015는 자기수축으로 비정합 벽개에너지 0.37 ± 0.01 J/m²를 직접 쟀다. AB 값 0.39 ± 0.02 J/m²는 이론 σ₀를 더한 합성값이다. 우리는 AB registry의 W_sep를 0.39에, registry 면적 평균을 0.37에 대기로 했다. Maurer et al. 2015의 셀에서 분산 모델만 바꿔도 0.16 J/m²가 움직이므로 우리 W는 분산 모델 조건부로 적어야 한다. [근거: Wang et al. 2015 (`wang2015_graphite_cleavage_energy`); Maurer et al. 2015 (`maurer2015_mbd_adsorbates_metal_surfaces`)]

### 술폰산 고분자의 몫

술폰산기를 단 고분자는 Li⁺ 수송과 양극 표면 앵커링을 함께 맡는 성분으로 반복해 쓰인다. Patil et al. 1987은 공유결합된 술폰산염이 주입 전하를 보상하는 자기도핑을 처음 제시했지만 자기도핑만의 전도도는 10⁻² S/cm였다. Han et al. 2025는 AN, AMPS, PEO를 담은 트리블록 바인더로 62.4 mg cm⁻² NCM811 양극을 균열 없이 돌렸다. Jung et al. 2026은 PAMPS를 붙인 CNT로 58.4 mg cm⁻²까지 균일하게 캐스팅했다. 원문은 분해된 술폰산이 애노드로 건너가 SEI까지 바꾼다고 적었다. [근거: Patil et al. 1987 (`patil1987_self_doped_conducting_polymers`); Han et al. 2025 (`han2025_icep_binder_ultrahigh_loading_ncm811`); Jung et al. 2026 (`jung2026_pamps_cnt_crosstalk_high_loading_lmb`)]

보고된 이온전도도는 대부분 전해질을 머금은 막의 값이라 바인더 고유 물성으로 읽을 수 없다. Han et al. 2025의 1.35 × 10⁻⁴ S cm⁻¹는 검토 측 판단으로 함침막의 유효 전도도다. Jung et al. 2026의 PAMPS 필름 6.05 × 10⁻⁴ S/cm는 두께, 면적, 온도, 압력이 적혀 있지 않다. Yu et al. 2026의 Ea 0.23 eV는 EIS 아레니우스 값이어서 우리 MLIP-MD 결정 호핑 값 0.224 eV와 숫자만 비슷하다. 우리 SDCP에는 Patil et al. 1987의 Scheme 1을 이온전도도를 0보다 크게 두는 정성 근거로만 쓰고, 크기는 다른 출처에서 구해야 한다. [근거: Patil et al. 1987 (`patil1987_self_doped_conducting_polymers`); Han et al. 2025 (`han2025_icep_binder_ultrahigh_loading_ncm811`); Jung et al. 2026 (`jung2026_pamps_cnt_crosstalk_high_loading_lmb`); Yu et al. 2026 (`yu2026_pvdf_mos2_anion_solvent_confinement`)]

### 궤도 연산의 저장 전력

궤도 데이터센터 구상들은 일조가 긴 궤도를 근거로 배터리를 줄이거나 언급하지 않지만, 배터리를 싣지 않는다는 사양을 제시한 문헌은 없다. Feilden 2024는 새벽·황혼 궤도에서 큰 배터리 없이 연산을 이어간다고 보았다. Bargatin et al. 2025는 고도 약 1,600 km에서 지구 그림자를 피한다고 전제했다. 검토 측은 두 문헌 모두 일식 길이나 비상 전력 이력이 없어 저장 생략을 설계 의도로만 본다. Agüera y Arcas et al. 1946과 ASCEND 타당성 조사도 일식 동안의 전력 공급 방식이나 배터리 정격을 밝히지 않았다. [근거: Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Agüera y Arcas et al. 1946 (`arcas2025_suncatcher`); ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`)]

저장 질량을 계산으로 낸 것은 Turyshev 2026의 두 논문이며, 둘은 다른 일식 조건을 쓴다. 정비 논문은 35 분 일식 동안 총부하 1.25 MW를 유지하려면 0.729 MWh가 필요하다고 계산했다. 이 조건에서 중복 장치를 뺀 배터리 시스템 질량은 4.9–9.7 t/MW다. 경제성 논문은 고일조 예에서 식 시간을 0 h로 두었고, 검토 측은 550 km 최장 식에서 0.742 MWh를 검산했다. 우리 임무 모델은 유지할 부하를 먼저 정하고 그 부하를 식 시간에 걸쳐 적분해 배터리 에너지를 구한다. [근거: Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`); ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`)]

### 저온 운용의 입증 범위

우주 전원 문헌에서 구동한 온도와 노출만 견딘 온도는 따로 보고된다. Atkinson 2026의 기사에 따르면 NASA 전고체 코인셀은 −60~+80 °C에서 양호하게 작동했고 −80 °C에서도 작동했다. 같은 기사에서 −170~+100 °C는 노출 뒤 손상이 없었던 범위이지 구동 범위가 아니다. Dalton 2021의 -40 to +60 °C도 발사부터 활성화까지의 비작동 온도 요구다. West et al. 2021의 헬리콥터는 비행 전에 배터리를 약 20 °C로 예열했다. [근거: Joe Atkinson 2026 (`nasa_spears_2026`); Penni J. Dalton 2021 (`dalton2021_iss_liion`); West et al. 2021 (`perseverance_ingenuity_battery`)]

궤도 실적과 지상 수명 시험도 조건이 달라 사이클 수만으로 비교할 수 없다. Bowens et al. 2017은 비행 배터리가 ≈4,800회의 궤도 충방전을 거쳤다고 보고했고, Dalton 2021은 2019-10-09까지 약 16,000 사이클을 적었다. 검토 측은 지상 LSE134 셀의 29,600회에 방전 깊이, 온도, 충전 끝 전압이 없다고 본다. 저온 액체 전해질에는 Rustomji et al. 2017의 −60 °C C/10 시험 60.6%와 Lu et al. 2024의 −70 °C 11.9 mS cm⁻¹가 있지만, 어느 쪽도 전고체전지와 같은 조건에서 비교한 결과가 아니다. [근거: Bowens, Dalton, North & Balcer 2017 (`bowens2017_iss_liion_startup_cycling`); Penni J. Dalton 2021 (`dalton2021_iss_liion`); Rustomji et al. 2017 (`rustomji2017_liquefied_gas_electrolytes`); Lu et al. 2024 (`lu2024_ligand_channel_ultrafast_li_conduction`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 물–Hg 계면 장력 예측(분산 성분) | 424.8 ± 4.4 | Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`) |
| 석영 γ_S^D, 5 % 덮임 IGC | 52.76 (Schultz) / 52.61 (Dorris–Gray) mJ/m² | Mohammadi-Jam · Waters 2014 (`mohammadijam2014_inverse_gas_chromatography_review`) |
| 흑연 비정합 벽개에너지, 대기 중 | 0.37 ± 0.01 J/m² | Wang et al. 2015 (`wang2015_graphite_cleavage_energy`) |
| 그래핀/Ag(111) 결합, PBE+MBD | 45 meV per C atom at 3.23 Å | Maurer et al. 2015 (`maurer2015_mbd_adsorbates_metal_surfaces`) |
| ICEP-8 이중적층 파우치 에너지밀도 | 377.6 Wh kg_cell⁻¹ | Han et al. 2025 (`han2025_icep_binder_ultrahigh_loading_ncm811`) |
| 1.3 M LiFSI/FAN 저온 전도도 | 11.9 mS cm⁻¹, −70 °C | Lu et al. 2024 (`lu2024_ligand_channel_ultrafast_li_conduction`) |
| 전고체 코인셀 작동 최저 온도 | −80 °C | Joe Atkinson 2026 (`nasa_spears_2026`) |
| 35 분 일식용 배터리 시스템 질량 | 4.9–9.7 t/MW | Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`) |

### 아직 열린 문제

- 황화물 고체전해질의 분산 성분과 산·염기 성분은 어느 카드에도 없다. Kim et al. 2012의 청정 표면 값으로 판가름 비를 구하면 0.31 문턱 위에 있어, 우리는 청정 표면 DFT로 SE–SE 응집 가설을 세울 수 없다고 본다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`); Mohammadi-Jam · Waters 2014 (`mohammadijam2014_inverse_gas_chromatography_review`); Kim et al. 2012 (`kim2012_lno_lco_surface_energy_morphology_dft`)]
- 궤도 데이터센터 문헌은 방열판과 연산 칩의 온도만 제시하고 배터리 셀의 온도와 압력은 제시하지 않는다. 우리 고체전지 계산의 경계조건을 이 문헌들에서 가져올 수 없다. [근거: Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Chen et al. 2026 (`chen2026_hot_ai_cold_space_thermal_scheduling`)]
- 전고체 셀이 −80 °C에서 충전할 수 있는지, 극온 노출 뒤 성능이 얼마나 회복되는지는 확인되지 않았다. SPEARS 셀은 전해질 조성이 알려지지 않아 우리 Li₅.₄PS₄.₄Cl₁.₆의 확산 경향을 셀 구동으로 검증할 수 없다. [근거: Joe Atkinson 2026 (`nasa_spears_2026`); West et al. 2021 (`perseverance_ingenuity_battery`)]
- 실험 논문이 계산으로 내세운 기구 가운데 일부는 장벽이나 계산 조건이 빠져 아직 검증되지 않았다. Li et al. 2026은 Li⁺가 산화환원 장벽을 낮춘다고 썼지만 검토 측은 계산된 장벽이 없다고 보고, Zhu et al. 2026의 DFT와 MD는 계산 방법이 본문에 없다. [근거: Li et al. 2026 (`li2026_li_kinetic_promoter_aqueous_mn_sulfur`); Zhu et al. 2026 (`zhu2026_zhs_precoverage_quasi_anode_free_zn`)]

### 먼저 읽을 논문

1. Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`) — 기하평균 규칙이 분산 성분에만 해당한다는 원전이어서 점착 논지의 출발점이 된다.
2. Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`) — 극성 성분을 받개와 주개로 나누고 음의 계면 장력을 설명해 Fowkes 틀의 한계를 보여 준다.
3. Wang et al. 2015 (`wang2015_graphite_cleavage_energy`) — 흑연 계면 계산을 대조할 유일한 실험 앵커이며 측정값과 합성값을 구분하는 법을 보여 준다.
4. Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`) — 일식 부하에서 배터리 에너지와 질량을 구하는 해석식이 가장 구체적으로 적혀 있다.
5. Joe Atkinson 2026 (`nasa_spears_2026`) — 전고체 셀의 구동 온도와 노출 온도를 구분해 읽어야 하는 이유를 짧게 보여 준다.

## 이 장의 논문 (42편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `ascend_horizon` |  | ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND 컨소시엄 (EU Horizon Europe) | 유럽의 우주 데이터센터 타당성 조사는 궤도에서 조립할 발전·방열 구조를 제시했지만 배터리 탑재 여부는 밝히지 않았다. |
| `jeio_tc3_me_065` |  | JEIO TECH TC3-ME-065 온도 챔버 공식 사양 — JEIO TECH | TC3-ME-065의 공칭 범위는 −20~100 °C지만 5 °C 미만의 연속 운전 허용 시간은 운전 환경에 따라 달라질 수 있다. |
| `arcas2025_suncatcher` | Agüera y Arcas et al. 1946 | Toward a future space-based, highly scalable AI infrastructure system design | 태양광 위성을 가까운 편대로 묶으면 상용 광송수신기로 링크당 ~10 Tbps의 연산망을 구성할 수 있다는 계산이다. |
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
| `yu2026_pvdf_mos2_anion_solvent_confinement` | Yu et al. 2026 | Composite Polymer Electrolytes With Hierarchical Confinement of Anions and Solvents for Stable Solid‐State Li Metal Batteries | MoS₂ 필러 7.5 wt%는 PVDF 막의 전도도와 Li 금속 계면 안정성을 함께 높였지만, 이를 받치는 계산은 약하다. |
