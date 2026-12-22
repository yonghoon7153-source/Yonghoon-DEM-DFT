# Li–S 전환형 양극

전해질 · 계면 · 장 `se-lis` · 논문 26편 · 읽기 카드 26편

> 황 양극의 반응 기구와 전해질 · 촉매 계면.

## 장 서문 — 셔틀을 막으면 황 전환 속도가 새 병목이 된다

*읽기 카드 23편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-08 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

리튬–황 양극 논문들이 공통으로 묻는 것은 녹는 폴리설파이드의 셔틀을 막으면서 고체 황과 Li₂S의 전환 속도를 지키는 방법이다. [근거: Gadea et al. 2026 (`gadea2026_sse_hce_lhce_wse_lis_review`); Shao et al. 2026 (`shao2026_lis_liquid_quasisolid_allsolid_comparative_review`); Wu et al. 2026 (`wu2026_asslsb_li2s_reaction_mechanisms_engineering_review`); Shen et al. 2026 (`shen2026_thf_cpme_cosolvent_quasi_solid_sulfur_lis`)]

액체 쪽은 중간체를 조금만 녹이는 용매와 첨가제로, 전고체 쪽은 Li₂S 도핑, 혼합전도체 전해질, 양극 혼합 공정이 남긴 계면상으로 전환을 되살리려 했다. [근거: Peng et al. 2026 (`peng2026_er_dn_solvent_screening_csa_methf_lis`); Zhang et al. 2026 (`zhang2026_fpds_siloxane_dip_mediator_quasi_solid_lis`); Hong et al. 2026 (`hong2026_high_valence_cation_lattice_expansion_li2s_cathode`); Wang et al. 2025 (`wang2025_miec_tis2_lps_three_phase_interface_lis_assb`); Cronk et al. 2026 (`cronk2026_lis_cathode_interphase_chemistry`); Lee et al. 2025 (`lee2025_halide_segregation_uhs_mixing_li_chalcogen_assb`)]

셀 성능의 향상은 대체로 실측이 받치지만, 검토 측은 늘어난 용량의 출처와 원인 기구, 계산 장벽에 상당수 단서를 단다. [근거: Zhang et al. 2026 (`zhang2026_fpds_siloxane_dip_mediator_quasi_solid_lis`); Cronk et al. 2026 (`cronk2026_lis_cathode_interphase_chemistry`); Gao et al. 2024 (`gao2024_cu_i_codoped_li2s_redox_kinetics`); Hong et al. 2026 (`hong2026_high_valence_cation_lattice_expansion_li2s_cathode`); Guan et al. 2026 (`guan2026_feco_vs_in2s3_li2s_electrocrystallization`); Wang et al. 2026 (`wang2026_dual_conductivity_li2sexs1x_cathode`)]

### 얼마나 녹일 것인가

액체 전해질에서 폴리설파이드를 덜 녹이면 셔틀은 줄지만 고체 중간체의 전환이 느려질 수 있다. Gadea et al. 2026은 고농도, 국소 고농도, 약용매화 전해질을 비교하며 셔틀을 줄이되 양극 반응에 필요한 만큼은 녹이는 일을 용매화 설계의 과제로 정리했다. Peng et al. 2026은 주개수와 유전율로 용매를 걸러 고른 CSA/MeTHF에서 평균 셔틀 전류가 5 μA cm⁻²로 기준 전해질보다 낮았다고 보고했다. Lai et al. 2026도 기준 용매의 일부를 MtBE로 바꿔 셔틀 전류를 줄였다. Shen et al. 2026은 CPME에 THF를 조금 섞어 Li₂S₆ 용해도를 80 mM[S]로 낮게 둔 채 Li₂S 석출 피크 시간을 4.27 h에서 2.88 h로 줄였다. [근거: Gadea et al. 2026 (`gadea2026_sse_hce_lhce_wse_lis_review`); Peng et al. 2026 (`peng2026_er_dn_solvent_screening_csa_methf_lis`); Liu et al. 2025 (`liu2025_bdts_phase_mediator_cpme_quasi_solid_sulfur_lis`); Lai et al. 2026 (`lai2026_mtbe_moderately_solvating_ether_cosolvent_lis`); Shen et al. 2026 (`shen2026_thf_cpme_cosolvent_quasi_solid_sulfur_lis`)]

첨가제로 고체 중간체의 전환을 도우면 황의 전환 시점은 당겨지지만, 기전과 용량의 출처는 아직 갈리지 않았다. Liu et al. 2025에서는 BDTS를 넣은 CPME 전지가 방전 초기에 결정 황을 더 빨리 소모했다. Zhang et al. 2026(DIP 첨가제)에서 충전 중 황 결정이 다시 나타나는 시점은 검토 측 판독으로 충전 상태 기준 무첨가 셀 ≈43 %, DIP 첨가 셀 ≈22 %였다. 검토 측은 녹은 중간체가 입자 표면 근처에만 머문다는 Liu et al. 2025의 설명을 측정이 받치지 못한다고 본다. DIP는 단독으로도 가역 용량을 내며, 검토 측이 셈한 DIP 기여 상한은 ≈410 mAh g⁻¹(S)다. [근거: Liu et al. 2025 (`liu2025_bdts_phase_mediator_cpme_quasi_solid_sulfur_lis`); Zhang et al. 2026 (`zhang2026_fpds_siloxane_dip_mediator_quasi_solid_lis`)]

### 전도 경로 만들기

전고체 양극에는 녹는 중간체가 없어 황과 Li₂S에 전자와 Li⁺를 고체 경로로 대 주어야 한다. Wang et al. 2025는 양극 속 전해질을 TiS₂를 녹인 혼합전도체로 바꿔 활성 황 비율을 74.1에서 87.3 %로 늘렸다. Hong et al. 2026의 Zr⁴⁺ 도핑은 Li₂S의 이온 전도도를 7.92×10⁻⁹에서 6.46×10⁻⁷ S cm⁻¹로 올렸다. Wang et al. 2026의 Se 치환, Gao et al. 2024의 Cu⁺와 I⁻ 공도핑, Zhang et al. 2026(PI₃ 양극)의 반응 밀링도 Li₂S 양극의 전도도 상승을 보고했다. Liu et al. 2026은 Li₂S 위에 Li₄SnS₄ 층을 키워 복합 양극 이온전도를 올리고 첫 충전 평탄 전위를 낮췄다. [근거: Wang et al. 2026 (`wang2026_dual_conductivity_li2sexs1x_cathode`); Wang et al. 2025 (`wang2025_miec_tis2_lps_three_phase_interface_lis_assb`); Hong et al. 2026 (`hong2026_high_valence_cation_lattice_expansion_li2s_cathode`); Gao et al. 2024 (`gao2024_cu_i_codoped_li2s_redox_kinetics`); Zhang et al. 2026 (`zhang2026_anode_free_asslsb_li2s_pi3_na_current_collector`); Liu et al. 2026 (`liu2026_li4sns4_mediator_low_barrier_li2s`)]

도핑 효과의 크기와 원인은 둘 다 아직 단정하기 어렵다. Wang et al. 2026의 무도핑 기준선 1.64×10⁻⁶ S cm⁻¹은 다른 Li₂S 기록보다 약 두 자릿수 높고, Hong et al. 2026의 무도핑 값은 7.92×10⁻⁹ S cm⁻¹이다. 무도핑 전자전도도도 Gao et al. 2024의 9.44×10⁻¹⁴에서 Wang et al. 2026의 2.26×10⁻⁹ S cm⁻¹까지 퍼져 있다. 검토 측은 Gao et al. 2024의 공공과 Cu⁺ 매개, Hong et al. 2026의 Li 공공을 직접 잰 측정이 없다고 본다. Wang et al. 2026이 내세운 Se–S 결합도 반형석 격자의 음이온 사이가 멀어 공유결합이 들어설 수 없다고 검토 측은 지적한다. [근거: Wang et al. 2026 (`wang2026_dual_conductivity_li2sexs1x_cathode`); Hong et al. 2026 (`hong2026_high_valence_cation_lattice_expansion_li2s_cathode`); Gao et al. 2024 (`gao2024_cu_i_codoped_li2s_redox_kinetics`)]

### 고체전해질도 반응한다

원문들은 양극을 섞는 공정이 고체전해질을 분해하거나 재배열해 새 계면상을 남긴다고 보고한다. Cronk et al. 2026은 1-step 밀링이 S 양극에 Li₃PS₄₊ₙ 계면상을, Li₂S 양극에 LPSCl의 LPS-like 분해를 남긴다고 적었지만 계면상의 조성과 전도도는 재지 않았다. Lee et al. 2025는 2000 rpm 혼합으로 LiX를 계면에 편석시켜 실온 고로딩 사이클을 안정하게 만들었다고 보고했다. 검토 측은 Lee et al. 2025의 혼합에서 LPSCl 이온전도도가 0.44에서 0.01 mS cm⁻¹로 떨어져 편석 효과와 SE 손상이 분리되지 않았다고 본다. 우리 실험 쪽 Li₂S 복합양극에서 가장 높은 practical 용량을 낸 Thinky 조건은 LPSCl을 손으로 섞어, 원문 기준으로는 편석 단계를 건너뛴 경로였다. [근거: Cronk et al. 2026 (`cronk2026_lis_cathode_interphase_chemistry`); Lee et al. 2025 (`lee2025_halide_segregation_uhs_mixing_li_chalcogen_assb`)]

양극 안 전자망은 고체전해질을 산화와 환원에 노출하고, 전해질이 겉보기 용량을 내기도 한다. Yu et al. 2025가 방전 없이 직접 충전한 셀에서 전해질 질량당 산화 용량은 카본블랙 숙주가 277.47, 질화탄소 복합 숙주가 46.44 mAh g⁻¹였다. 검토 측은 질화탄소 숙주의 결과를 산화 차단이 아니라 지연으로 읽는다. Cronk et al. 2026에서는 LPSCl/C 단독 전극도 환원 115, 산화 355 mAh g⁻¹를 냈다. Wu et al. 2026은 혼합전도체가 기생반응 위험을 키운다고 경고했고, Wang et al. 2025에서 전자전도가 가장 큰 MIEC30은 계속 퇴화했다. [근거: Wu et al. 2026 (`wu2026_asslsb_li2s_reaction_mechanisms_engineering_review`); Yu et al. 2025 (`yu2025_cng_host_suppress_argyrodite_oxidation_lis`); Cronk et al. 2026 (`cronk2026_lis_cathode_interphase_chemistry`); Wang et al. 2025 (`wang2025_miec_tis2_lps_three_phase_interface_lis_assb`)]

### 장벽이라 부른 값

장벽이나 흡착 세기처럼 읽히는 계산값 상당수는 실제로는 반응 에너지, 결합 서술자, 정전기 인력이다. Guan et al. 2026의 단계 에너지 1.08 eV는 원문도 반응 열역학이라고 적었고, 검토 측 검산으로는 장벽으로 읽으면 평균 대기가 ≈ 50 h여서 실측 석출 피크 1245 s와 맞지 않는다. Wei et al. 2026이 energy barrier로 부른 0.94 eV와 Lin et al. 2026이 옮긴 ΔG 사다리의 율속 값도 검토 측은 장벽이 아닌 단계 반응 자유에너지로 본다. Liu et al. 2026이 말한 낮은 장벽은 바닥상태 결합 서술자에서 추론했을 뿐 NEB나 전이상태 탐색이 없다. Shang et al. 2026의 결합에너지 차이는 유기 연결자가 빠져 전하가 남은 지르코늄 노드에서 나와, 검토 측은 화학적 선호의 근거로 보기 어렵다고 판단한다. [근거: Guan et al. 2026 (`guan2026_feco_vs_in2s3_li2s_electrocrystallization`); Wei et al. 2026 (`wei2026_data_driven_hea_mediator_lis`); Lin et al. 2026 (`lin2026_p_doped_compounds_li_s_review`); Liu et al. 2026 (`liu2026_li4sns4_mediator_low_barrier_li2s`); Shang et al. 2026 (`shang2026_uio66_anion_competition_peo_lis`)]

장벽으로 계산하거나 제시한 값도 측정과 견주면 차수가 맞지 않는다. Wang et al. 2026의 DFT 장벽은 200 meV 줄었지만, 측정 σ_ion 비를 모두 장벽 차로 돌려도 27.6 meV다. Gao et al. 2024의 1.71 eV는 저율 충전 동안 Li 홉이 한 번도 일어나지 않는 크기라 맨 Li₂S 셀이 낸 용량과 맞지 않는다고 검토 측은 셈했다. Wu et al. 2026이 탈리튬 장벽 감소로 옮긴 값들도 장벽으로 읽으면 수 시간 충전 반응과 맞지 않아, 검토 측은 기준상태가 적히지 않은 열역학 추출에너지로 읽는다. Luo et al. 2026이 옮긴 분리막의 Li⁺ 이동 장벽은 상온 열에너지와 비슷한 크기라 활성화 장벽으로 읽을 수 없다고 검토 측은 본다. [근거: Wang et al. 2026 (`wang2026_dual_conductivity_li2sexs1x_cathode`); Gao et al. 2024 (`gao2024_cu_i_codoped_li2s_redox_kinetics`); Wu et al. 2026 (`wu2026_asslsb_li2s_reaction_mechanisms_engineering_review`); Luo et al. 2026 (`luo2026_lis_separator_crystal_engineering_review`)]

### 압력과 실용 지표

전고체 Li–S 셀에서 압력은 접촉을 지키는 대신 무게를 더한다. Shao et al. 2026은 황이 Li₂S로 바뀔 때 부피가 80 % 늘어 삼상계면이 끊길 수 있고, 가압 부품의 무게가 중량 에너지 밀도의 이점을 줄인다고 적었다. NASA의 기술 소개서는 파우치 밖 유체로 사방에서 고르게 누르는 케이스를 제시했지만 실제 가압값과 용기·유체의 질량은 공개하지 않았다. Zhang et al. 2026(PI₃ 양극)의 Na 집전체 무음극 셀은 압력을 낮추면 수명이 줄어, 명목 1 MPa 셀의 300 사이클 유지율이 70.54 %였다. Wu et al. 2026은 Li–S 셀의 저압 연구가 제한적이라 Si, LFP, NCM 전고체 연구에서 원리를 가져왔다고 적었다. [근거: Shao et al. 2026 (`shao2026_lis_liquid_quasisolid_allsolid_comparative_review`); NASA Technology Transfer, LEW-TOPS-167 … (`nasa_sabers_patents`); Zhang et al. 2026 (`zhang2026_anode_free_asslsb_li2s_pi3_na_current_collector`); Wu et al. 2026 (`wu2026_asslsb_li2s_reaction_mechanisms_engineering_review`)]

에너지 밀도는 질량 기준과 측정 시점이 논문마다 달라 바로 견줄 수 없다. Guan et al. 2026의 파우치는 포장과 탭을 넣은 기준으로 370.9, 뺀 기준으로 434.62 Wh kg⁻¹다. Shen et al. 2026의 434 Wh kg⁻¹는 포장을 뺀 셀 한 개의 첫 사이클 값이다. 셀 전체 질량 기준인 Peng et al. 2026의 파우치 에너지 밀도도 열다섯째 사이클에는 첫 사이클보다 낮아졌다. Gadea et al. 2026은 황을 많이 담고 전해액과 리튬을 제한한 시제품 평가를 권고했지만, 검토 측은 사례별 전해액 부피와 담지량 표가 없어 권고 기준으로 세 설계를 견줄 수 없다고 본다. [근거: Guan et al. 2026 (`guan2026_feco_vs_in2s3_li2s_electrocrystallization`); Shen et al. 2026 (`shen2026_thf_cpme_cosolvent_quasi_solid_sulfur_lis`); Peng et al. 2026 (`peng2026_er_dn_solvent_screening_csa_methf_lis`); Gadea et al. 2026 (`gadea2026_sse_hce_lhce_wse_lis_review`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 실록산계 혼합 전해액의 Li₂S₆ 용해도 | 14.5 mM[S] | Zhang et al. 2026 (`zhang2026_fpds_siloxane_dip_mediator_quasi_solid_lis`) |
| Li₂S 석출 피크 시간(THF 혼합 대 CPME) | 2.88 vs 4.27 h | Shen et al. 2026 (`shen2026_thf_cpme_cosolvent_quasi_solid_sulfur_lis`) |
| MIEC30 전자전도도(25 °C, DC 분극) | 6.52×10⁻³ S cm⁻¹ | Wang et al. 2025 (`wang2025_miec_tis2_lps_three_phase_interface_lis_assb`) |
| Zr 도핑 Li₂S 이온 전도도(ZLS-0.2) | 6.46×10⁻⁷ S cm⁻¹ | Hong et al. 2026 (`hong2026_high_valence_cation_lattice_expansion_li2s_cathode`) |
| 2000 rpm 5 h 처리 뒤 LPSCl 이온전도도 | 0.01 mS cm⁻¹ | Lee et al. 2025 (`lee2025_halide_segregation_uhs_mixing_li_chalcogen_assb`) |
| 1-step 밀링 뒤 Li₂S 양극 XANES 조성 | LPSCl 33.2 / LPS 31.2 / Li₂S 35.6 wt% | Cronk et al. 2026 (`cronk2026_lis_cathode_interphase_chemistry`) |
| 질화탄소 숙주 전해질 산화 용량(4.1 V) | 46.44 mAh g⁻¹ | Yu et al. 2025 (`yu2025_cng_host_suppress_argyrodite_oxidation_lis`) |
| 명목 1 MPa 완전셀 300 사이클 유지율 | 70.54 % | Zhang et al. 2026 (`zhang2026_anode_free_asslsb_li2s_pi3_na_current_collector`) |

### 아직 열린 문제

- 반응 표면에서만 중간체를 녹인다는 설계가 실제로 표면에 한정되는지는 측정되지 않았다. Liu et al. 2025는 표면 근처 농도를 따로 재지 않았고, Shen et al. 2026은 같은 전도도의 대조 전해질을 셀 시험에 넣지 않았다. [근거: Liu et al. 2025 (`liu2025_bdts_phase_mediator_cpme_quasi_solid_sulfur_lis`); Shen et al. 2026 (`shen2026_thf_cpme_cosolvent_quasi_solid_sulfur_lis`)]
- 늘어난 용량에서 황, 고체전해질, 첨가제의 몫을 가르는 대조가 대부분 없다. Lee et al. 2025의 SE 기여 15 %는 검토 측이 보기에 S 완전 이용을 가정한 잔차이고, Zhang et al. 2026(PI₃ 양극)의 첫 충전은 이론용량 1166 mAh g⁻¹을 넘으며, DIP 셀에는 황 없는 탄소 전극 대조가 없다. [근거: Lee et al. 2025 (`lee2025_halide_segregation_uhs_mixing_li_chalcogen_assb`); Zhang et al. 2026 (`zhang2026_anode_free_asslsb_li2s_pi3_na_current_collector`); Zhang et al. 2026 (`zhang2026_fpds_siloxane_dip_mediator_quasi_solid_lis`)]
- Li₂S 도핑에서 공공이 도펀트에 붙잡혀 있는지는 열린 질문이다. 검토 측 셈으로 Hong et al. 2026의 명목 공공이 모두 자유롭다면 이온 전도도가 측정의 약 1200배여야 하며, 우리 Li₂S 도핑 계산은 도펀트와 공공의 결합 에너지를 결정적인 양으로 본다. [근거: Hong et al. 2026 (`hong2026_high_valence_cation_lattice_expansion_li2s_cathode`)]
- 황화물 전해질이 충전 중 실제로 얼마나 산화되는지는 정해지지 않았다. 우리 계산의 Li₆PS₅Cl 산화 분해 개시는 2.256 V로 리튬황 충전 끝 전압 2.8–3.0 V보다 낮지만, 분해가 가능해지는 전위일 뿐이어서 산화량을 판단하려면 숙주 접촉, 분해 산물, 부동태를 따로 살펴야 한다. [근거: Shao et al. 2026 (`shao2026_lis_liquid_quasisolid_allsolid_comparative_review`); Yu et al. 2025 (`yu2025_cng_host_suppress_argyrodite_oxidation_lis`)]

### 먼저 읽을 논문

1. Wu et al. 2026 (`wu2026_asslsb_li2s_reaction_mechanisms_engineering_review`) — 고체로 바꿀 때 황 전환이 계면 한정, 수송 결합 반응이 된다는 틀과 전해질 분해의 세 분류를 먼저 잡아 준다.
2. Gadea et al. 2026 (`gadea2026_sse_hce_lhce_wse_lis_review`) — 고농도, 국소 고농도, 약용매화 설계와 셔틀 억제의 대가를 정리해 액체 쪽 논문을 읽는 기준이 된다.
3. Cronk et al. 2026 (`cronk2026_lis_cathode_interphase_chemistry`) — 같은 밀링이 S와 Li₂S 양극에 다른 계면을 남기는 과정을 보이고, 조성이 우리 prereg 지정점과 같아 실험 대조가 직접 가능하다.
4. Yu et al. 2025 (`yu2025_cng_host_suppress_argyrodite_oxidation_lis`) — 전해질 질량당 산화 용량을 직접 재는 방법과, 지연과 차단을 가르는 검토 측 판단을 함께 보여 준다.
5. Hong et al. 2026 (`hong2026_high_valence_cation_lattice_expansion_li2s_cathode`) — Li₂S 도핑의 수송값 상승은 받쳐지지만 원인 사슬이 어디서 끊기는지를 검토 측 판정과 함께 보여 준다.

## 이 장의 논문 (26편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `nasa_sabers_patents` |  | NASA Technology Transfer, LEW-TOPS-167 · LEW-TOPS-187 | 질량당 에너지 >500 Wh/kg은 전지 개발팀의 달성 보고이고, 기술성숙도 TRL 4는 별도로 공개한 가압 케이스의 등급이다. |
| `pan2023_li2s_pi3_cation_anion_dual_doping_li_vacancy_tof_neutron_conductivity` | Pan et al. 2023 | Improving the electrochemical performance of Li₂S cathodes based on point defect control with cation/anion dual doping | PI₃ 함량이 높을수록 리튬 공공 분율의 추정값과 펠렛 전도도는 함께 높아졌지만, 용량이 가장 큰 조성은 방전 속도에 따라 달랐다. |
| `gao2024_cu_i_codoped_li2s_redox_kinetics` | Gao et al. 2024 | Activating Redox Kinetics of Li₂S via Cu⁺ , I − Co‐Doping Toward High‐Performance All‐Solid‐State Lithium Sulfide‐Based Batteries | Cu⁺, I⁻ 공도핑은 Li₂S 양극의 상온 용량과 전자전도도를 크게 올리지만, 검토 측은 그 기구가 측정으로 확인되지 않았다고 본다. |
| `lee2025_halide_segregation_uhs_mixing_li_chalcogen_assb` | Lee et al. 2025 | Halide segregation to boost all-solid-state lithium-chalcogen batteries | 할로겐 아지로다이트를 칼코겐, 탄소와 2000 rpm으로 함께 섞으면 계면에 LiX 나노상이 생기고 실온 고로딩 사이클이 안정해진다. |
| `liu2025_bdts_phase_mediator_cpme_quasi_solid_sulfur_lis` | Liu et al. 2025 | Surface-localized phase mediation accelerates quasi-solid-state reaction kinetics in sulfur batteries | 폴리설파이드가 거의 녹지 않는 액체 전해질에서도 분자 첨가제로 방전 초기의 황 전환을 앞당길 수 있다. |
| `miura2025_li2s_cus_disordered_antifluorite_cu_dual_site` | Miura et al. 2025 | Disorder in the Antifluorite Sulfide Cathode: Li 1.7 Cu 0.15 S₂ | 회절 정련은 Cu의 이중 자리 점유를 제안했지만, 계산에서는 Cu를 사면체에만 둔 배치의 자유에너지가 가장 낮았다. |
| `wang2025_miec_tis2_lps_three_phase_interface_lis_assb` | Wang et al. 2025 | Overcoming the conversion reaction limitation at three-phase interfaces using mixed conductors towards energy-dense solid-state Li–S batteries | TiS₂를 녹인 Li–Ti–P–S 혼합전도체를 양극 전해질로 쓰면 황–전해질 이상계면도 반응해 활성 황과 Li₂S 전환도가 오른다. |
| `yu2025_cng_host_suppress_argyrodite_oxidation_lis` | Yu et al. 2025 | Suppressing argyrodite oxidation by tuning the host structure for high-areal-capacity all-solid-state lithium–sulfur batteries | 4.1 V까지 직접 충전했을 때 전해질 산화 용량은 카본블랙 숙주에서 질화탄소 복합 숙주보다 약 6배 컸다. |
| `cronk2026_lis_cathode_interphase_chemistry` | Cronk et al. 2026 | A highly utilized and practical lithium-sulfur positive electrode enabled in all-solid-state batteries | 1-step 고에너지 밀링은 S 양극에 Li₃PS₄₊ₙ 계면상을, Li₂S 양극에 LPSCl의 LPS-like 분해를 남기지만 계면상의 조성과 전도도는 재지 않았다. |
| `gadea2026_sse_hce_lhce_wse_lis_review` | Gadea et al. 2026 | Design strategies and future directions of sparingly solvating electrolytes for lithium-sulfur batteries | 액체 리튬–황 전지의 용매화 설계는 황 중간체가 음극으로 넘어가는 셔틀을 줄이되 양극 반응에 필요한 만큼은 녹이는 일이다. |
| `guan2026_feco_vs_in2s3_li2s_electrocrystallization` | Guan et al. 2026 | Fe/Co codoping and sulfur-vacancy engineering regulating Li2S electrocrystallization in practical lithium-sulfur pouch cells | Fe/Co 공동 도핑과 S 공공을 넣은 In₂S₃ 촉매는 Li₂S 석출을 빠르게 했고, Ah 급 Li–S 파우치에서 370.9 Wh kg⁻¹에 이르렀다. |
| `hong2026_high_valence_cation_lattice_expansion_li2s_cathode` | Hong et al. 2026 | High‐Valence‐Cation‐Induced Lattice Expansion for Activating Li₂S Cathode in All‐Solid‐State Lithium‐Sulfur Batteries | Zr 도핑으로 Li₂S의 이온 전도도는 약 80배, 전자 전도도는 10³배 넘게 올랐지만, 검토 측은 격자 팽창과 공공이라는 원인 설명은 약하다고 본다. |
| `kim2026_ligand_modified_zif_n_interstitial_co_nc_lis` | Kim et al. 2026 | Ligand‐Modified ZIF Enables Interstitial Engineering for Core‐to‐Interface Electronic Modulation in Lithium–Sulfur Batteries | 원문은 코발트 안의 질소가 바깥 탄소 껍질의 전하 분포를 바꿔 액체 리튬–황 전지의 다황화리튬 전환을 돕는다고 해석했다. |
| `lai2026_mtbe_moderately_solvating_ether_cosolvent_lis` | Lai et al. 2026 | Modulating Li⁺ and Polysulfide Solvation with Low‐Density Moderately Solvating Electrolytes for Lithium–Sulfur Batteries | 메틸 tert-부틸 에테르(MtBE)를 섞자 전해질의 이온전도도는 낮아졌지만 리튬 회수 효율은 높아지고 셔틀 전류는 줄었다. |
| `lin2026_p_doped_compounds_li_s_review` | Lin et al. 2026 | Research on the preparation and application of multifunctional P-doped compounds in lithium–sulfur batteries | 액체 Li–S 전지의 P 도핑 사례를 흡착, 촉매, 전도의 틀로 묶었지만 화학 근거와 재수록 그림이 본문과 어긋나는 곳이 많다. |
| `liu2026_li4sns4_mediator_low_barrier_li2s` | Liu et al. 2026 | Lithium Thiostannate Molecular Mediator Enables Interfacial Electronic Reconstruction for Low‐Barrier Li₂S Chemistry | Li₄SnS₄ 층은 Li₂S의 첫 충전 전위를 낮춘다. 다만 장벽 저하는 결합 서술자에서 추론했을 뿐 계산하지 않았다. |
| `luo2026_lis_separator_crystal_engineering_review` | Luo et al. 2026 | Tailoring Lithium–Sulfur Battery Separators via Crystal Engineering: From Fundamental Modulation to Multidimensional Synergy | 결정공학으로 만든 분리막 코팅은 사이클과 전해질 변화 속에 진화하므로 분리막 고유 지표를 상태의 함수로 재야 한다. |
| `peng2026_er_dn_solvent_screening_csa_methf_lis` | Peng et al. 2026 | Rational Electrolyte Solvent Screening for Practical Lithium–Sulfur Batteries | CSA/MeTHF는 기준 전해질보다 셔틀 전류가 낮았고, 같은 전압에서 황화리튬(Li₂S)이 더 오래, 더 많이 석출됐다. |
| `shang2026_uio66_anion_competition_peo_lis` | Shang et al. 2026 | Dynamic anion competition induced charge reconstruction toward accelerated ion migration and sulfur conversion kinetics in solid-state Lithium-sulfur batteries | 60 °C에서 섬유망 복합막의 이온 전도도는 기본막보다 높았지만, UiO-66이 없는 섬유망 대조막과는 비슷했다. |
| `shao2026_lis_liquid_quasisolid_allsolid_comparative_review` | Shao et al. 2026 | Contemporary Trends in Lithium‐Sulfur Battery Design: A Comparative Review of Liquid, Quasi‐Solid, and All‐Solid‐State Architectures and Mechanisms | 황 중간체의 용해를 억제하는 설계와 녹은 중간체의 이동을 제한하는 설계는 모두 셔틀을 줄이지만 작동 원리는 다르다. |
| `shen2026_thf_cpme_cosolvent_quasi_solid_sulfur_lis` | Shen et al. 2026 | Interacting Cosolvents-Regulated Solvation for Rapid Quasi-Solid–State Sulfur Reactions in Li–S Batteries | CPME/THF 22:3 전해질은 Li₂S₆ 용해도를 낮게 묶은 채 전도도와 Li₂S·S₈ 석출 속도를 올리지만, 분자 기전의 계산 근거는 얇다. |
| `wang2026_dual_conductivity_li2sexs1x_cathode` | Wang et al. 2026 | Dual‐Conductivity Optimization Toward High‐Rate and Ultralong Life All‐Solid‐State Lithium‐Sulfur Batteries | Se 20 % 치환 Li₂S는 상온 이온과 전자 전도도, 사이클 수명이 올랐지만 Se–S 결합과 DFT 장벽 기전은 측정과 맞지 않는다. |
| `wei2026_data_driven_hea_mediator_lis` | Wei et al. 2026 | Data-Driven Atomic Interplay Modulation Enables Dual-Functional High-Entropy Alloy Mediator for Li–S Batteries | DOS 적분 지표로 V와 Mn을 더한 6원소 합금 중간층이 Li–S 셀 성능을 높였다고 보고하지만, 기전 계산은 서로 맞지 않는다. |
| `wu2026_asslsb_li2s_reaction_mechanisms_engineering_review` | Wu et al. 2026 | Toward practical all-solid-state lithium–sulfur batteries: from reaction mechanisms to engineering strategies | 황의 전환을 늘리려면 이온과 전자가 함께 닿는 면을 넓혀야 하지만, 용량 증가만으로는 황과 전해질 중 어느 쪽이 반응했는지 알 수 없다. |
| `zhang2026_anode_free_asslsb_li2s_pi3_na_current_collector` | Zhang et al. 2026 | Stable and Low‐Pressure Anode‐Free All‐Solid‐State Li–S Batteries Enabled by Reaction‐Derived Nanocrystalline‐Amorphous Li₂S Cathodes and Deformable Sodium Current Collectors | PI₃로 재구성한 Li₂S 양극과 변형 가능한 Na 집전체를 짝지으면 4 MPa 이하에서도 무음극 전고체 Li–S 셀이 수백 사이클 돈다. |
| `zhang2026_fpds_siloxane_dip_mediator_quasi_solid_lis` | Zhang et al. 2026 | Synergistic Electrolyte Solvation and Mediation Engineering for Quasi-Solid-State Sulfur Electrochemistry | 황 중간체가 잘 녹지 않는 액체 전해액은 셔틀을 억제했고, 유기황 첨가제는 충전 중 황 결정이 다시 나타나는 시점을 앞당겼다. |
