# 인접 분야와 기초 이론

전해질 · 계면 · 장 `se-adjacent` · 논문 41편 · 읽기 카드 41편

> 표면 · 점착 이론, 전도성 고분자 바인더, 수계 전지 등 축 밖에서 참고하는 문헌.

## 장 서문 — 인접 분야의 값은 정의와 조건을 붙여야 옮길 수 있다

*읽기 카드 41편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01*

표면에너지 원전은 기하평균 점착 규칙이 분산 성분끼리만 성립한다고 밝혔지만, 황화물 고체전해질의 성분값은 어느 원전에도 없다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`); Mohammadi-Jam · Waters 2014 (`mohammadijam2014_inverse_gas_chromatography_review`)]

술폰산 고분자 바인더와 수계 전지 논문의 성능과 계산 값은 액체 전해질과 빠진 계산 조건에 묶여 있어, 황화물 고체전지에는 방법 선례로만 옮길 수 있다. [근거: Jung et al. 2026 (`jung2026_pamps_cnt_crosstalk_high_loading_lmb`); Li et al. 2026 (`li2026_li_kinetic_promoter_aqueous_mn_sulfur`); Noh et al. 2026 (`noh2026_pedotpss_peg_swcnt_binder_ultrahigh_loading_lfp`); Zhu et al. 2026 (`zhu2026_zhs_precoverage_quasi_anode_free_zn`)]

궤도 데이터센터 구상은 대부분 일식 전력과 배터리 셀 온도를 비워 두었고, 일식 저장량을 계산한 것은 Turyshev 2026의 두 분석이다. [근거: ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`); Agüera y Arcas et al. 1946 (`arcas2025_suncatcher`); Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]

### 점착일을 무엇으로 재나

점착일을 표면에너지의 기하평균으로 어림하는 규칙은 분산 성분끼리만 성립한다. Fowkes 1964는 γ^d의 기하평균으로 물–Hg 계면 장력을 예측해 실측과 맞췄고, 극성 상호작용은 초과 항으로 따로 남겼다. van Oss et al. 1988은 극성 몫을 Lewis 산·염기 성분의 교차항으로 다뤄, 계면 장력이 음수가 될 수도 있다고 적었다. 그래서 우리 이종기술 논지의 W_ij ≈ 2√(γ_i·γ_j)는 극성 상호작용이 있으면 분산 성분의 기하평균에 극성 항을 더해 다시 써야 한다. 우리 논지의 ΔW = W_AA + W_SS − 2W_AS도 van Oss 꼴에서는 산·염기 항 때문에 음수가 될 수 있다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`)]

황화물 고체전해질의 γ^d는 어느 원전에도 없어, 우리 논지에서는 SE 쪽 측정이 먼저다. LPSCl은 물과 극성 양성자 용매와 반응하므로, 우리는 세 액체 접촉각 대신 IGC, AFM 콜로이드 탐침, Lifshitz–DFT 경로로 γ^LW, γ⁺, γ⁻를 구해야 한다. Mohammadi-Jam · Waters 2014가 정리한 IGC는 탐침 증기의 머무름으로 분말의 분산 성분과 산염기 성분을 잰다. 다만 원문 본문은 석영의 γ^D가 덮임률에 따라 31 mJ m⁻²부터 약 60 mJ m⁻²까지 걸친다고 적어, 덮임률 없는 숫자는 다른 값과 비교할 수 없다. 산·염기 성분도 van Oss et al. 1988에서는 물 기준값에, IGC에서는 탐침 기준값에 묶인 상대 척도다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`); Mohammadi-Jam · Waters 2014 (`mohammadijam2014_inverse_gas_chromatography_review`)]

### 계산 점착값의 기준

계산 점착값은 분산을 넣는 방식에 따라 크게 움직인다. Maurer et al. 2015에서 Ag 위 그래핀의 흡착에너지는 PBE+vdW^surf에 다체 MBD를 얹자 37.5 % 줄었지만, 같은 계에는 비교할 실험값이 없다. 우리 환산으로는 같은 셀에서 vdW^surf와 MBD만 바꿔도 0.16 J/m²가 움직여, 우리 W는 분산 모델 조건부로 적어야 한다. 우리 흑연 층간 계산의 유일한 실험 앵커는 Wang et al. 2015의 자기수축 측정이다. 우리는 AB registry의 W_sep를 이론 σ₀를 더한 합성값 0.39에, registry 면적 평균을 직접 측정한 비정합 값 0.37 J/m²에 대기로 했다. [근거: Maurer et al. 2015 (`maurer2015_mbd_adsorbates_metal_surfaces`); Wang et al. 2015 (`wang2015_graphite_cleavage_energy`)]

청정 표면 DFT 값은 계산 규약을 붙여야 쓸 수 있다. 검토 측은 Giovannetti et al. 2008이 금속 위 그래핀의 약결합을 LSDA 하나로 논하며 범함수 민감도를 다루지 않은 것을 가장 큰 약점으로 본다. Kim et al. 2012의 LiNiO₂ 표면 에너지는 모든 면에서 LiCoO₂보다 낮았지만, 검토 측은 48 원자 슬랩이 크기에 수렴하지 않아 값보다 순위와 방향만 믿을 만하다고 본다. Kim et al. 2012의 값을 우리 이종기술 논지에 대면 Ni 끝 조성의 가장 낮은 청정 γ를 LPSCl 면당 γ로 나눠도 비가 0.31 문턱 위에 있어, 청정 표면 DFT로는 SE–SE 응집 가설이 서지 않는다. 우리 W_ad 슬랩 계산은 원자 수가 아니라 두께로 수렴시키고, 극성면 쌍극자 처리와 화학퍼텐셜을 함께 명시해야 한다. [근거: Giovannetti et al. 2008 (`giovannetti2008_doping_graphene_metal_contacts`); Kim et al. 2012 (`kim2012_lno_lco_surface_energy_morphology_dft`)]

### 술폰산 바인더의 몫

술폰산기를 단 고분자는 상대이온을 골격에 묶거나 바인더에 Li⁺ 경로와 접착을 함께 주는 데 쓰였다. Patil et al. 1987은 술폰산염을 골격에 공유결합해 상대이온이 내부에서 전하를 보상하는 자기도핑 개념을 처음 제시했다. 자기도핑만의 전도도는 10⁻² S/cm였고 높은 값은 외부 도판트를 넣어야 나와, 같은 논문은 우리 SDCP 계산의 σ_e = 250 S/cm를 지지하지 않는다. Han et al. 2025는 AMPS의 SO₃H에 Li⁺ 전도와 양극 수소결합을 맡긴 트리블록 바인더로 62.4 mg cm⁻² 양극을 균열 없이 작동시켰다. Jung et al. 2026은 CNT에 붙인 PAMPS의 술폰산이 분해돼 나온 HSO₃⁻가 애노드로 건너가 SEI까지 바꾼다고 적었다. [근거: Patil et al. 1987 (`patil1987_self_doped_conducting_polymers`); Han et al. 2025 (`han2025_icep_binder_ultrahigh_loading_ncm811`); Jung et al. 2026 (`jung2026_pamps_cnt_crosstalk_high_loading_lmb`)]

Jung et al. 2026과 Noh et al. 2026의 셀 성능은 액체 전해질에서 나온 값이라 황화물 고체전지의 값으로 옮길 수 없다. 고로딩이라는 말도 같지 않아, 검토 측은 Noh et al. 2026의 ultra-high-loading이 면적 로딩이 아니라 활물질 분율을 뜻한다고 본다. 막 이온전도도는 Han et al. 2025와 Jung et al. 2026 모두 전해질을 주입한 막에서 잰 값이고, 검토 측은 Han et al. 2025의 값을 바인더 고유 값으로 보지 않는다. Han et al. 2025와 Noh et al. 2026의 DFT 결합에너지도 검토 측은 기준 상태가 정해지지 않은 값으로 본다. 그래서 우리 SDCP는 술폰산이 불소계 대조군보다 깊다는 부호 방향만 공유하고, Noh et al. 2026은 doped 구성의 방법 선례로만 인용한다. [근거: Han et al. 2025 (`han2025_icep_binder_ultrahigh_loading_ncm811`); Jung et al. 2026 (`jung2026_pamps_cnt_crosstalk_high_loading_lmb`); Noh et al. 2026 (`noh2026_pedotpss_peg_swcnt_binder_ultrahigh_loading_lfp`)]

### 계산 근거와 빌린 숫자

수계 전지 논문의 계산 서술자는 대부분 절대값으로 인용할 수 없다. Wu et al. 2026의 Zn 전해질 연구는 Zn²⁺에 배위된 물의 O–H 약화를 근거로 염을 묽게 했지만, 검토 측은 계산이 단일 배열의 ΔE이고 1 M 용매 모델이라 희석 효과를 직접 다루지 못한다고 본다. Li et al. 2026은 Li⁺가 S–S를 약화시켜 수계 Mn–S 전지의 반응을 촉진한다고 해석했지만, 검토 측은 장벽을 낮춘다는 주장을 받칠 장벽 계산이 없다고 본다. Zhu et al. 2026은 DFT와 MD의 코드와 범함수를 적지 않아, ΔG 절대값은 인용할 수 없고 순서만 쓸 수 있다. 검토 측은 Gan et al. 2026의 ORR 리뷰가 최적 ΔG*OOH에 4.22와 3.52 eV 두 규약을 섞어 썼다고 보며, 둘의 차 0.70 eV는 O₂/H₂O₂ 평형전위와 같다. [근거: Gan et al. 2026 (`gan2026_defective_carbon_orr_selectivity_review`); Li et al. 2026 (`li2026_li_kinetic_promoter_aqueous_mn_sulfur`); Wu et al. 2026 (`wu2026_dilute_electrolyte_zn_calendar_aging`); Zhu et al. 2026 (`zhu2026_zhs_precoverage_quasi_anode_free_zn`)]

숫자가 우리 값과 비슷해도 같은 양이 아니면 대조할 수 없다. Yu et al. 2026의 Ea 0.23 eV는 EIS 아레니우스 값이고 우리 0.224 eV는 MLIP-MD 결정 호핑 값이라, 숫자가 비슷한 것이 가장 큰 인용 사고 위험이다. Wu et al. 2026의 TMD 리뷰가 인용한 Zn²⁺ 확산장벽도 같은 값이지만, 캐리어와 호스트, 방법이 모두 달라 우리 값과 가까운 것은 우연이다. Jung et al. 2026의 PAMPS 필름 0.605 mS/cm와 우리 역산값 0.62 mS/cm의 일치도 검증으로 쓰지 않는다. Liu et al. 2013의 메탄 흡착 자유에너지도 kJ/mol 단위의 다른 계 값이라, 우리 Li 이동 장벽과 같은 표에 놓지 않는다. [근거: Liu et al. 2013 (`liu2013_cage_methane_adsorption_hydrate_nucleation`); Jung et al. 2026 (`jung2026_pamps_cnt_crosstalk_high_loading_lmb`); Wu et al. 2026 (`wu2026_tmd_intercalation_engineering_review`); Yu et al. 2026 (`yu2026_pvdf_mos2_anion_solvent_confinement`)]

### 궤도와 저온의 전지 조건

궤도 데이터센터 구상은 대부분 일식 동안의 전력을 정하지 않아 배터리 사양이 비어 있다. Bargatin et al. 2025는 고도 약 1,600 km의 새벽–황혼 태양동기궤도에서 지구 그림자를 피한다고 전제해 일식용 저장을 생략했다. Feilden 2024는 큰 배터리 없이 연속 운전한다는 설계 의도를 밝혔지만, 검토 측은 백서에 궤도 고도와 일식 길이가 없다고 짚는다. 일식을 넣어 계산한 Turyshev 2026의 정비 분석은 35 분 일식 동안 총부하를 유지하는 배터리 시스템 질량을 중복 장치를 빼고 4.9–9.7 t/MW로 잡았다. 구상들이 제시한 온도는 연산기나 방열판의 값이어서, 우리 고체전지 계산의 셀 경계조건은 궤도 구상 문헌에서 가져올 수 없다. [근거: ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`); Agüera y Arcas et al. 1946 (`arcas2025_suncatcher`); Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]

우주용 전지의 저온 성능은 작동한 온도와 노출 뒤 손상이 없던 온도를 갈라 읽어야 한다. Atkinson 2026이 전한 NASA 전고체 코인셀은 −80 °C에서도 다소 낮은 성능으로 작동했지만, 더 넓은 범위의 결과는 구동 성능이 아니라 노출 뒤 상태다. Dalton 2021이 적은 ISS 배터리의 온도 범위도 발사부터 활성화까지의 비작동 요구이지 저온 충방전 결과가 아니다. West et al. 2021의 헬리콥터는 실제 비행 전에 배터리를 약 20 °C로 예열했고, 검토 측은 화성 비행 성공이 외기 온도에서의 방전 성능까지 보여 주지 않는다고 본다. Rustomji et al. 2017의 액화가스 전지도 −60 °C에서 C/10으로 충방전할 때만 용량을 냈고, 율속을 높이자 용량이 거의 사라졌다. [근거: Rustomji et al. 2017 (`rustomji2017_liquefied_gas_electrolytes`); Penni J. Dalton 2021 (`dalton2021_iss_liion`); West et al. 2021 (`perseverance_ingenuity_battery`); Joe Atkinson 2026 (`nasa_spears_2026`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 물의 분산 성분 γ^d, 탄화수소 계면 장력 | 21.8 ± 0.7 mJ/m² | Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`) |
| 흑연 비정합 벽개에너지, 대기 중 측정 | 0.37 ± 0.01 J/m² | Wang et al. 2015 (`wang2015_graphite_cleavage_energy`) |
| 그래핀/Ag(111) 결합, PBE+MBD | 45 meV per C atom at 3.23 Å | Maurer et al. 2015 (`maurer2015_mbd_adsorbates_metal_surfaces`) |
| 자기도핑 폴리티오펜 필름 전도도 | 10⁻² S/cm | Patil et al. 1987 (`patil1987_self_doped_conducting_polymers`) |
| PAMPS 자립필름 이온전도도, 전해질 주입 후 | 6.05 × 10⁻⁴ S/cm | Jung et al. 2026 (`jung2026_pamps_cnt_crosstalk_high_loading_lmb`) |
| 희석 Zn 전해질의 24 h 보관 손실 | 1.5 % | Wu et al. 2026 (`wu2026_dilute_electrolyte_zn_calendar_aging`) |
| 35 분 일식 전부하 배터리 시스템 질량 | 4.9–9.7 t/MW | Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`) |
| 전고체 코인셀 작동 최저 온도 | −80 °C | Joe Atkinson 2026 (`nasa_spears_2026`) |

### 아직 열린 문제

- 황화물 고체전해질의 γ^d, γ⁺, γ⁻는 아직 잰 값이 없다. 우리는 IGC로 잴 때 n-알칸부터 재고, 극성 탐침의 반응성과 글로브박스 칼럼 충전, 미분말 압력 강하, 사전 가열의 영향을 먼저 시험해야 한다고 본다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`); Mohammadi-Jam · Waters 2014 (`mohammadijam2014_inverse_gas_chromatography_review`)]
- Hamaker 상수와 분산 표면에너지를 잇는 비례 계수가 두 원전에서 다르다. Fowkes 1964는 6πr₁₁²를 1.44 × 10⁻¹⁴로, van Oss et al. 1988은 A_ii/γ_i^LW를 (1.88 ± 0.19) × 10⁻¹⁴ cm²로 적어, Fowkes 식으로 낸 우리 γ_NMC^d 환산을 어느 계수에 맞출지 정해지지 않았다. [근거: Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`); Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`)]
- 궤도 데이터센터의 일식 중 부하와 배터리 셀 온도는 아직 정해지지 않았다. Turyshev 2026의 정비 분석은 일식 중 연산 부하를 낮췄을 때의 배터리 질량을 계산하지 않았고, 검토 측은 시스템 specific energy 75–150 Wh/kg의 출처가 제시되지 않았다고 지적한다. [근거: Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]
- 전고체 셀이 극저온 노출 뒤 성능을 얼마나 회복하는지는 정량으로 확인되지 않았다. Atkinson 2026은 극온 체류시간과 반복 횟수, 손상 판정법을 제시하지 않았고, Van Velson et al. 2024의 열스위치 재시험도 336 h 무가열 생존을 입증하지 않았다. [근거: Van Velson et al. 2024 (`ttu_ices_lunar_night`); Joe Atkinson 2026 (`nasa_spears_2026`)]

### 먼저 읽을 논문

1. Fowkes 1964 (`fowkes1964_attractive_forces_interfaces_dispersion`) — 분산 성분 기하평균 규칙의 원전이라, 우리 점착 논지의 식이 어디까지 맞는지 먼저 가늠할 수 있다.
2. Van Oss et al. 1988 (`vanoss1988_lifshitz_vdw_acid_base_interfacial`) — 극성 몫을 산·염기 교차항으로 다루는 틀과 접촉각 측정의 기준 가정을 함께 보여 준다.
3. Wang et al. 2015 (`wang2015_graphite_cleavage_energy`) — 우리 흑연 층간 계산을 대어 볼 유일한 실험 앵커다.
4. Patil et al. 1987 (`patil1987_self_doped_conducting_polymers`) — 자기도핑 개념의 원전이지만, 보고된 전도도가 우리 SDCP 계산의 σ_e를 지지하지 않는다는 점을 확인할 수 있다.
5. Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`) — 식 동안 유지할 부하에서 배터리가 전달할 에너지와 셀 질량을 구하는 절차를 보여 준다.

## 이 장의 논문 (41편)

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
