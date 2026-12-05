# 인접 분야와 기초 이론

전해질 · 계면 · 장 `se-adjacent` · 논문 42편 · 읽기 카드 42편

> 표면 · 점착 이론, 전도성 고분자 바인더, 수계 전지 등 축 밖에서 참고하는 문헌.

## 장 서문 — 기하평균 규칙과 일식용 저장 생략은 조건부로만 성립한다

*읽기 카드 42편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-05*

표면·점착 이론 쪽에서는 표면 장력의 기하평균 규칙이 분산 성분에만 성립하고, 극성 몫은 받개와 주개의 교차항으로 따로 다뤄야 한다는 데까지 원전이 와 있다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`)]

궤도 데이터센터 문헌은 일조가 긴 궤도를 골라 일식용 저장을 줄이려 한다. 배터리 없이 운용해도 된다고 입증한 자료는 아직 없다. [근거: Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`); Agüera y Arcas et al. 1946 (`arcas2025_suncatcher`); ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`)]

전도성 바인더와 전해질 문헌은 대부분 액체계나 수계 결과다. 그래서 황화물 고체전지로는 값이 아니라 방법만 옮길 수 있다. [근거: Jung et al. 2026 (`jung2026_pamps_cnt_crosstalk_high_loading_lmb`); Noh et al. 2026 (`noh2026_pedotpss_peg_swcnt_binder_ultrahigh_loading_lfp`); Yu et al. 2026 (`yu2026_pvdf_mos2_anion_solvent_confinement`); Li et al. 2026 (`li2026_li_kinetic_promoter_aqueous_mn_sulfur`)]

### 표면 에너지의 성분 분해

표면 장력을 기하평균으로 엮는 규칙은 원전에서 분산 성분에만 성립한다. Fowkes 1964는 Hg의 γ^d를 200 ± 7, 물의 γ^d를 21.8 ± 0.7로 정했다. 두 값으로 예측한 물–Hg 계면 장력 424.8 ± 4.4는 실측 426–7과 맞았다. 산화물과 물 사이에서는 극성 초과 항이 분산 항보다 훨씬 커서 기하평균만으로 설명되지 않았다. Van Oss et al. 1988은 극성 몫을 받개 γ⁺와 주개 γ⁻의 교차항으로 다뤘고, 이 꼴에서는 계면 장력이 음수가 될 수 있다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`)]

분말의 성분 값은 측정 경로와 기준에 묶여 있다. van Oss 틀의 γ⁺와 γ⁻는 물의 두 값을 모두 25.5 mJ/m²로 놓은 상대 척도다. Mohammadi-Jam and Waters 2014의 역기체크로마토그래피(IGC)는 5 % 덮임 석영에서 Schultz법 52.76, Dorris–Gray법 52.61 mJ/m²의 γ_S^D를 주었다. 같은 석영이라도 γ^D는 덮임률에 강하게 의존해서, 덮임률 없는 단일 값은 다른 값과 비교할 수 없다. 우리는 LPSCl이 물과 극성 양성자 용매와 반응하므로 세 액체 접촉각 대신 IGC, AFM 콜로이드 탐침, Lifshitz–DFT 경로로 성분을 구해야 한다. [근거: Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`); Mohammadi-Jam · Waters 2014 (`mohammadijam2014_inverse_gas_chromatography_review`)]

### 점착 기준값의 조건

흑연 층간 점착에는 직접 측정한 실험 기준이 하나 있다. Wang et al. 2015는 비정합 쌍결정의 벽개에너지를 0.37 ± 0.01 J/m²로 쟀다. 이 값은 22–198 °C와 16–54° 범위에서 거의 변하지 않았다. 이상 AB 값 0.39 ± 0.02 J/m²는 측정값에 이론 σ₀를 더한 합성값이다. 우리는 AB registry의 W_sep를 0.39에, registry 면적 평균 W_inc를 순수 측정값 0.37에 대기로 했다. [근거: Wang et al. 2015 (`wang2015_graphite_cleavage_energy`)]

Ag 위 그래핀의 결합 세기는 분산을 어떻게 다루느냐에 따라 크게 갈린다. Giovannetti et al. 2008은 vdW 보정 없는 LSDA로 Ag(111) 위 그래핀의 결합에너지를 0.043 eV/C로 얻었다. Maurer et al. 2015는 pairwise vdW^surf 위에 MBD를 얹어 결합을 72에서 45 meV/C로 줄였다. 그래핀/Ag(111)에는 실험값이 없어 어느 계산이 맞는지 가릴 기준이 없다. 우리 환산으로는 같은 셀에서 vdW^surf와 MBD만 바꿔도 0.16 J/m²가 움직이므로, 우리 W는 분산 모델 조건부로 적어야 한다. [근거: Giovannetti et al. 2008 (`giovannetti2008_doping_graphene_metal_contacts`); Maurer et al. 2015 (`maurer2015_mbd_adsorbates_metal_surfaces`)]

### 술폰산 고분자 바인더

술폰산 고분자의 전자전도도는 원전에서 근거가 얇다. Patil et al. 1987은 술폰산염을 골격에 묶은 자기도핑 폴리티오펜을 처음 제시했다. 외부 도판트 없는 as-cast 필름은 10⁻² S/cm였고, 외부 도판트를 넣어야 10 S/cm 수준에 이르렀다. 원문 스스로 이 전도도 측정을 preliminary라고 불렀다. 우리 계산은 SDCP 상에 σ_e = 250 S/cm를 쓰는데, 이 논문은 그 값을 지지하지 않는다. [근거: Patil et al. 1987 (`patil1987_self_doped_conducting_polymers`)]

술폰산기가 양극 표면에 강하게 붙는다는 근래의 DFT 값은 기준 상태가 흔들린다. Han et al. 2025는 AMPS 조각이 PVDF보다 NCM811 (001)에 강하게 붙는다고 적었지만, 검토 측은 AN 비중으로 가중하면 결론이 뒤집힐 수 있다고 본다. Noh et al. 2026은 PSS 배향이 LFP (010)에 −3.62 eV로 붙는다고 적었지만, 검토 측은 스핀과 hole 위치가 없어 어느 상태의 값인지 정해지지 않았다고 본다. Jung et al. 2026과 Noh et al. 2026은 액체 전해질 셀 결과여서 황화물 고체전지 값으로 옮길 수 없다. 우리는 Han et al. 2025와 불소계 대조군보다 술폰산이 깊다는 부호 방향만 공유한다. [근거: Han et al. 2025 (`han2025_icep_binder_ultrahigh_loading_ncm811`); Noh et al. 2026 (`noh2026_pedotpss_peg_swcnt_binder_ultrahigh_loading_lfp`); Jung et al. 2026 (`jung2026_pamps_cnt_crosstalk_high_loading_lmb`)]

### 궤도 연산의 저장 부하

궤도 데이터센터 문헌은 일조가 긴 궤도를 골라 일식용 저장을 줄인다는 데서 대체로 일치한다. Feilden 2024는 새벽·황혼 태양동기궤도의 태양전지 이용률을 > 95 %로 잡고 큰 배터리 없이 연산을 이어갈 수 있다고 보았다. Bargatin et al. 2025는 고도 약 1,600 km 궤도로 지구 그림자를 피한다고 전제했다. 검토 측은 설계 의도와 탑재 사양을, 연속 일조와 무정전 전력 공급을 구분한다. Agüera y Arcas et al. 1946과 ASCEND 타당성 조사의 공개자료에도 일식 동안의 전력 공급 방식이나 배터리 정격이 나오지 않는다. [근거: Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Agüera y Arcas et al. 1946 (`arcas2025_suncatcher`); ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`)]

일식이 있는 궤도의 배터리 질량은 설계값으로만 계산되어 있다. Turyshev 2026의 정비 논문은 총부하를 일식 내내 유지하려면 배터리가 전력 분배망에 0.729 MWh를 전달해야 한다고 계산했다. 이때 고장 대비 중복 장치를 뺀 배터리 시스템 질량은 4.9–9.7 t/MW다. 같은 저자의 경제성 논문은 고일조 예에서 식 저장분을 두지 않았지만, 검토 측은 최장 식에서 전부하를 유지하면 0.742 MWh가 필요하다고 검산했다. 검토 측은 정비 논문의 시스템 specific energy 가정에 출처가 제시되지 않았다고 지적한다. [근거: Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`)]

### 우주 전지의 온도 실적

궤도와 행성 표면에서 쓰인 리튬이온 전지는 능동 온도 관리 아래에서 실적을 냈다. Bowens et al. 2017에 따르면 국제우주정거장의 첫 두 채널이 정거장 부하로 낸 평균 용량은 110.2 Ah와 112.0 Ah로 시동 예측을 조금 웃돌았다. Dalton 2021은 셀 히터와 암모니아 냉각 루프로 온도를 조절했다고 적었고, 검토 측이 대표 그래프에서 읽은 셀 온도는 약 17.1–22.5 °C다. 검토 측은 이 값을 장기 운용 범위나 외부 환경 온도로 읽을 수 없다고 본다. West et al. 2021의 화성 헬리콥터도 비행 전에 배터리를 약 20 °C로 예열했다. [근거: Bowens, Dalton, North & Balcer 2017 (`bowens2017_iss_liion_startup_cycling`); Penni J. Dalton 2021 (`dalton2021_iss_liion`); West et al. 2021 (`perseverance_ingenuity_battery`)]

더 낮은 온도를 다룬 결과들은 무엇을 쟀는지가 서로 다르다. Atkinson 2026의 기사에서 전고체 코인셀은 −80 °C에서 다소 낮은 성능으로 작동했고, −170~+100 °C는 노출 뒤 손상이 없었다고 보고한 범위다. Rustomji et al. 2017의 액화가스 전지는 −60 °C에서 저율로 충방전해 상온 방전용량의 60.6%를 냈다. Lu et al. 2024의 극저온 전도도는 두 평판 사이에서 잰 총 이온전도도이고, 장기 무감쇠는 더 높은 온도의 파우치 결과다. 검토 측은 SPEARS 기사가 충전과 방전을 구분하지 않아 −80 °C 충전 가능 여부를 결론지을 수 없다고 본다. [근거: Joe Atkinson 2026 (`nasa_spears_2026`); Rustomji et al. 2017 (`rustomji2017_liquefied_gas_electrolytes`); Lu et al. 2024 (`lu2024_ligand_channel_ultrafast_li_conduction`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Hg의 분산 성분 γ^d | 200 ± 7 | Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`) |
| 석영 γ_S^D, 5 % 덮임 IGC | 52.76 (Schultz) / 52.61 (Dorris–Gray) mJ/m² | Mohammadi-Jam · Waters 2014 (`mohammadijam2014_inverse_gas_chromatography_review`) |
| 흑연 비정합 벽개에너지, 대기 중 | 0.37 ± 0.01 J/m² | Wang et al. 2015 (`wang2015_graphite_cleavage_energy`) |
| 그래핀/Ag(111) 결합, PBE+MBD | 45 meV per C atom at 3.23 Å | Maurer et al. 2015 (`maurer2015_mbd_adsorbates_metal_surfaces`) |
| 자기도핑 폴리티오펜 as-cast 전도도 | 10⁻² S/cm | Patil et al. 1987 (`patil1987_self_doped_conducting_polymers`) |
| 전부하 일식용 배터리 시스템 질량 | 4.9–9.7 t/MW | Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`) |
| ISS 리튬이온 채널별 초기 평균 용량 | 110.2 / 112.0 Ah | Bowens, Dalton, North & Balcer 2017 (`bowens2017_iss_liion_startup_cycling`) |
| 전고체 코인셀 작동 보고 최저 온도 | −80 °C | Joe Atkinson 2026 (`nasa_spears_2026`) |

### 아직 열린 문제

- 황화물 전해질의 표면 에너지 성분은 어느 카드에도 측정값이 없다. Fowkes 1964, Van Oss et al. 1988, Mohammadi-Jam and Waters 2014 모두 배터리 소재나 공기 민감 황화물의 값을 싣지 않았다. Kim et al. 2012의 LiNiO₂ 표면 에너지는 크기에 대해 수렴하지 않은 슬랩 값이어서, 검토 측은 값보다 순위와 방향만 믿을 만하다고 본다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`); Mohammadi-Jam · Waters 2014 (`mohammadijam2014_inverse_gas_chromatography_review`); Kim et al. 2012 (`kim2012_lno_lco_surface_energy_morphology_dft`)]
- Ag와 탄소 계면의 결합 세기를 채점할 실험 기준이 비어 있다. 그래핀/Ag(111)에는 실험값이 없고, LSDA 값과 MBD 값은 분산 처리가 달라 나란히 놓을 수 없다. Wang et al. 2015에는 D3 계열 행이 없어 PBE+D3(BJ)를 채점하는 데 쓸 수 없다. [근거: Giovannetti et al. 2008 (`giovannetti2008_doping_graphene_metal_contacts`); Maurer et al. 2015 (`maurer2015_mbd_adsorbates_metal_surfaces`); Wang et al. 2015 (`wang2015_graphite_cleavage_energy`)]
- 궤도 연산에서 배터리가 일식 동안 감당할 부하는 아직 정해지지 않았다. Turyshev 2026의 정비 논문은 일식 중 연산 부하를 낮췄을 때의 배터리 질량을 계산하지 않았다. van Berkel 2026을 바탕으로 우리는 독립 추론에서 미룰 수 있는 요청의 양과 동기식 학습에서 기다리는 위성의 전력부터 알아야 한다. Chen et al. 2026과 Thummala and Falco 2025가 다룬 온도와 열 여유는 연산 칩의 값이라 배터리 셀 온도가 아니다. [근거: Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`); Kees van Berkel 2026 (`vanberkel2026_interconnect_bottlenecks`); Chen et al. 2026 (`chen2026_hot_ai_cold_space_thermal_scheduling`); Rajiv Thummala & Gregory Falco 2025 (`thummala2025_when_compute_2512_17054`)]
- 극저온에 오래 머문 뒤의 회복은 어느 카드에서도 입증되지 않았다. Atkinson 2026의 기사에는 달의 밤 내내 셀을 극저온에 둔 시험 기록이 없다. Van Velson et al. 2024의 재시험에서 히터 차단 구간은 눈금 판독으로 약 33 h여서, 검토 측은 336 h 무가열 생존을 입증하지 않는다고 본다. JEIO TECH 챔버 사양도 5 °C 미만의 연속 운전 허용 시간을 명시하지 않아 장기 저온 방치의 근거가 되지 못한다. [근거: Joe Atkinson 2026 (`nasa_spears_2026`); Van Velson et al. 2024 (`ttu_ices_lunar_night`); JEIO TECH TC3-ME-065 온도 챔버 공식 사양 — JEIO … (`jeio_tc3_me_065`)]

### 먼저 읽을 논문

1. Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`) — 기하평균 규칙이 총 γ가 아니라 분산 성분에 대한 것임을 원전에서 확인할 수 있다.
2. Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`) — 극성 몫을 교차항으로 다루는 틀과 음의 계면 장력 가능성을 함께 정리한다.
3. Wang et al. 2015 (`wang2015_graphite_cleavage_energy`) — 흑연 점착 계산을 대조할 유일한 직접 측정 기준과 그 합성값의 구분을 보여 준다.
4. Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`) — 연산 부하에서 일식 에너지와 저장 질량을 구하는 절차를 가장 체계적으로 적었다.
5. Penni J. Dalton 2021 (`dalton2021_iss_liion`) — 우주정거장 배터리의 셀 격리, 열 차단, 온도 제어 방식이 비교 기준 사례가 된다.

## 이 장의 논문 (42편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `ascend_horizon` |  | ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND 컨소시엄 (EU Horizon Europe) | 유럽의 우주 데이터센터 타당성 조사는 궤도에서 조립할 발전·방열 구조를 제시했지만 배터리 탑재 여부는 밝히지 않았다. |
| `jeio_tc3_me_065` |  | JEIO TECH TC3-ME-065 온도 챔버 공식 사양 — JEIO TECH | TC3-ME-065의 공칭 범위는 −20~100 °C지만 5 °C 미만의 연속 운전 허용 시간은 운전 환경에 따라 달라질 수 있다. |
| `arcas2025_suncatcher` | Agüera y Arcas et al. 1946 | Toward a future space-based, highly scalable AI infrastructure system design | 태양광 위성을 가까운 편대로 묶으면 상용 광송수신기로 링크당 ~10 Tbps의 연산망을 구성할 수 있다는 계산이다. |
| `fowkes1964_attractive_forces_interfaces_dispersion` | Fowkes 1964 | ATTRACTIVE FORCES AT INTERFACES | 계면을 건너는 인력이 분산력뿐이면 γ₁₂ = γ₁ + γ₂ − 2√(γ₁^dγ₂^d)이고, 극성 상호작용은 따로 초과 항으로 남는다. |
| `patil1987_self_doped_conducting_polymers` | Patil et al. 1987 | Self-doped conducting polymers | 알킬술폰산염 곁사슬 폴리티오펜으로 자기도핑 개념과 수용성 전도성 고분자를 처음 제시했지만, 전도도는 예비값에 그친다. |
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
| `whitten2023_ups_practical_best_practices` | Whitten 2023 | Ultraviolet photoelectron spectroscopy: Practical aspects and best practices | UPS 스펙트럼은 쉽게 얻지만, 의미 있게 얻으려면 표면 청정과 대전 제거, 시료 바이어스가 핵심이다. |
| `feilden2024_starcloud_train_ai_in_space` | Feilden 2024 | Why we should train AI in space | 햇빛이 거의 끊기지 않는 궤도에서 큰 배터리 없이 학습 전력을 대고, 연산에서 생긴 열은 방열판으로 내보낸다는 구상이다. |
| `lu2024_ligand_channel_ultrafast_li_conduction` | Lu et al. 2024 | Ligand-channel-enabled ultrafast Li-ion conduction | 1.3 M LiFSI/FAN은 −70 °C에서 11.9 mS cm⁻¹를 보였고, 흑연‖NMC811 파우치는 −65 °C에서 0.62 Ah를 냈다. |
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
| `wu2026_dilute_electrolyte_zn_calendar_aging` | Wu et al. 2026 | Dilute electrolytes for suppressing metal anode corrosion during calendar aging and cycling in aqueous zinc batteries | Zn²⁺ 배위 물을 부식의 주범으로 보고 ZnSO₄를 0.1 M로 낮춘 뒤 첨가제로 보완해 보관 손실과 사이클 열화를 함께 줄였다. |
| `wu2026_tmd_intercalation_engineering_review` | Wu et al. 2026 | Recent progress in intercalation engineering of transition metal dichalcogenides for energy storage and conversion | 층상 TMD 삽입 공학을 113편 인용으로 정리한 리뷰이며, 인용된 계산값은 조건이 빠져 그대로 옮겨 쓸 수 없다. |
| `xu2026_xlsdft_linear_scaling_100m_atoms` | Xu, Zhang et al. 2026 | Extreme-Scale Linear-Scaling Kohn-Sham DFT at 100 Million Atoms: Bridging Quantum Simulations and Experiments | 밀도행렬 근시안성으로 KS-DFT를 O(N)으로 만들어 2억 원자 Si와 1,132만 원자 Li/LGPS 계면을 풀었지만 정확도 검증은 없다. |
| `yu2026_pvdf_mos2_anion_solvent_confinement` | Yu et al. 2026 | Composite Polymer Electrolytes With Hierarchical Confinement of Anions and Solvents for Stable Solid‐State Li Metal Batteries | MoS₂ 필러 7.5 wt%는 PVDF 막의 전도도와 Li 금속 계면 안정성을 함께 높였지만, 이를 받치는 계산은 약하다. |
| `zhu2026_zhs_precoverage_quasi_anode_free_zn` | Zhu et al. 2026 | Pre‐Coverage of Side Reaction Sites Enables Quasi‐Anode‐Free Rechargeable Aqueous Zinc Batteries | 고전류 예비순환으로 탄소 기판의 HER 활성자리를 ZHS로 미리 덮으면 Zn 도금/탈리 평균 CE가 99.94 %까지 오른다. |
