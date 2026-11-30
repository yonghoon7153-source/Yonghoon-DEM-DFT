<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `hou2022_mechanofusion_coating_bulk_charging_pathways_ni_rich`
본 카드(꼴) = chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md [E]. 후보 N-127 · 정독 192. 중복 상태는 [F]의 메인 세션 기록에 따름 · 정본 확인 못 함 (API).
쪽 = 본문 PDF p.1–9 ↔ PNAS e2212802119의 1 of 9–9 of 9. SI p.1–17은 PDF 순서(뒤쪽 p.11–17의 하단 인쇄 번호는 1–7). 서지는 본문 p.1, 소속 상세는 p.8, 참고문헌은 p.9 글 층(이 쪽의 별도 크롭·쪽 그림 대조 없음).
[인쇄] = 본문·표·캡션·패널 안 글자. [판독] = 첨부 크롭에서 인접 눈금 사이를 눈으로 보간한 근삿값(오차는 판독 폭이지 시료 오차가 아님). [카드 산술] = 식을 붙인 파생량. [카드 판정] = 관측과 구별한 적용 판단. [미확인] = 받은 본문+SI PDF에 값·절차가 없음. 영상 미열람·정본 미대조는 별도 표시.
첨부로 본 크롭 16장 = fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_S1.png, fig_S2.png, fig_S3.png, fig_S4.png, fig_S5.png, fig_S6.png, fig_S7.png, fig_S8.png, fig_S9.png, fig_S10.png, fig_S11.png.
크롭으로 안 본 3장 = tab_S1.png, tab_S2.png, tab_S3.png. 값은 SI PDF p.14–16 Table S1–S3의 인쇄된 표에서 읽음(곡선 판독 아님). tS1 번호 공백 경고와 달리 Table S1은 SI p.14에 있다.
손 크롭·다시 자른 것 없음(실행기 몫). Movie S1/S2는 미첨부: 본문 p.7과 SI p.17 설명만 확인, 영상 길이·해상도·프레임·로컬 파일과의 대응은 확인하지 않음. -->
# 같은 Ni-rich NMC 분말의 미분으로 이차입자를 건식 자기코팅하면 표면의 고충전 영역이 줄고 내부 균열의 위치가 달라진다 — 초기 용량보다 고전압 반복 충전의 유지율에서 이득이 보이며, 등방 수송 껍질은 관측을 설명하는 FEA 가정이다 — Dong Hou et al. (PNAS 2022)

> slug `hou2022_mechanofusion_coating_bulk_charging_pathways_ni_rich` · DOI `10.1073/pnas.2212802119` · type `실험 (건식 자기코팅·화학 탈리튬·액체 반쪽전지·3D XANES-TXM·SXRD) + FEM (2D 단일 다결정 입자 확산–탄성–입계 cohesive zone)` · PDF `03adfd5e-127._Surface_coating_by_mechanofusion_modulates_bulk_charging_pathways_and_battery_performance_of_Ni-rich_layered_cathodes.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Surface coating by mechanofusion modulates bulk charging pathways and battery performance of Ni-rich layered cathodes
> **저자 · 소속**: Dong Houᵃ, Jiaxiu Hanᵇ, Chenxi Gengᶜ, Zhengrui Xuᵃ, Modhi M. AlMarzooqiᵈ, Jin Zhangᵉ, Zhijie Yangᵃ, Jungki Minᵃ, Xianghui Xiaoᶠ, Olaf Borkiewiczᵍ, Kamila Wiaderekᵍ, Yijin Liuᵉ, Kejie Zhaoᵇ, Feng Linᵃ. Hou·Han 공동 기여, Zhao·Lin 교신. ᵃDepartment of Chemistry, Virginia Tech; ᵇSchool of Mechanical Engineering, Purdue University; ᶜDepartment of Physics and Atmosphere Science, Dalhousie University; ᵈChemical and Biomolecular Engineering Department, University of California, Los Angeles; ᵉStanford Synchrotron Radiation Lightsource, SLAC National Accelerator Laboratory; ᶠNational Synchrotron Light Source II, Brookhaven National Laboratory; ᵍAdvanced Photon Source, Argonne National Laboratory. *PNAS* **119**(49), e2212802119 (2022), https://doi.org/10.1073/pnas.2212802119 [인쇄 p.1, 소속 키 p.1·상세 p.8].
> **이웃 카드 (링크만)**: [`pan2026_thesis_rate_capable_energy_dense_cathode_composites`](pan2026_thesis_rate_capable_energy_dense_cathode_composites.md)
> **절대값 전이**: 안 된다 — 여기서 잰 빈 공간은 **탈리튬된 NMC 이차입자 내부**의 균열·공극이고 계산한 손상은 **한 입자 단면의 입계 분리**다. 고체전해질 혼합체의 가압 기공률·접촉 저항·탈압 파괴율과 분모, 하중, 차원이 다르다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**MF ↔ MIX 비교에서 입자 *사이*의 접촉·피복만 측정하면, MF가 활물질 *자체*의 충전 경로를 바꾼 효과를 놓친다.** 이 논문의 유용한 대조군은 타 물질을 섞은 전극이 아니라 같은 소성 분말의 **MF 전 ↔ 후**다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 코팅재 조성 변화 없이도 MF 효과가 있는가? | 작은 NMC와 파편이 큰 NMC에 붙는다. 거친 결정립 표면이 매끈해지고 대표 단면의 층 두께는 **160 ± 20 nm**다. 같은 배치에도 거친 입자가 남는다. | [인쇄] p.2, Fig. 1, Fig. S1 |
| ‘벌크 경로’의 직접 근거는 무엇인가? | Ni K-edge white-line 에너지를 국소 충전 상태(SoC)의 대리량으로 쓰면, 약한 화학 탈리튬 뒤 저-SoC 영역이 미처리 입자에서는 안쪽에, MF 입자에서는 껍질에 모인다. 고-SoC 영역은 MF 벌크에서 더 큰 군집을 이루지만 **표면 껍질에서 차지하는 몫**은 **27.9% → 13.8%**로 작아진다(껍질 두께 가정 **0.16 µm**). | [인쇄] p.4–5, Fig. 3, Fig. S8 |
| 고충전 영역의 재배치와 균열이 함께 바뀌는가? | 약·중간 탈리튬에서 미처리는 표면에서 안으로 난 균열, MF는 중심부에서 합쳐지는 방사형 균열이 두드러진다. 깊은 탈리튬에서는 MF 껍질도 파손된다. 명목 65%에서 입자 내부 공극 부피율은 약 **40% ↔ 26%**다. | 형태 [인쇄] p.3–4, Fig. 2, Fig. S7; 수치 [판독] Fig. 2I, 세로 10%p 눈금, ±2%p |
| 전지에서도 차이가 남는가? | 액체 Li 반쪽전지에서 초기 방전용량은 비슷하고, **1 C·50회 유지율은 85.9 ± 1.2% → 93.0 ± 1.3%**다. 첫 충전 *in situ* 회절에서는 고탈리튬 끝의 초기 대비 \(c\)축 수축이 **2.0% → 0.6%**다. 서로 다른 측정·속도다. | [인쇄] p.5–6 Fig. 4, p.8, Fig. S9–S11 |
| 계산으로 어디까지 설명했나? | 표면 위치별 Li 플럭스를 다르게 주고, MF 껍질에서는 면내와 같은 빠른 확산을 모든 방향에 허용했다. 실측 격자변형을 넣으면 입계 손상이 늦고 작아진다. | [인쇄] p.6–8 Fig. 5, Table S3 |

⛔ **관측한 것은 Li가 지나간 궤적 자체가 아니다.** 산화상태의 공간 분포, 공극 형상, 평균 격자상수와 전지 성능을 측정했다. 등방 Li 이동, 껍질의 압축 구속, 카본블랙 접촉 개선은 그 결과에 대한 설명이다. LPSCl 피복, MF 장치 안에서의 입자 운동, 압분체 기공, MF 대 단순 MIX의 성능차는 측정하지 않았다.

## 0-1. ★ 고른 의도 대조

후보 N-127의 ‘왜’: **“코팅 활물질 믹싱 — 메카노퓨전 코팅이 벌크 충전 경로를 바꾼다는 근거 · pan2026 MF ↔ MIX 설계와 대조”**. 출처 꼬리 = b35 · `pan2026_thesis_rate_capable_energy_dense_cathode_composites` · L466.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| 코팅 활물질 믹싱 | **채움 — 동종 미분을 이용한 건식 후처리** | 소성 NMC 약 45 g만 투입, 3,600 rpm·60 min [인쇄 p.2·8, Fig. 1A]. 외래 guest, 용액 코팅, AM–SE 배합 없음. 장치 접촉압·분말 온도·진밀도는 [미확인]. |
| MF 코팅이 벌크 충전 경로를 바꾼다는 근거 | **채움** | 화학 탈리튬 후 입자별 Ni white-line 극단 voxel의 위치·쌍거리와 균열 형상이 다르고, 전기화학 50회 후 4.5 V에서 회수한 MF 입자의 분포가 더 좁다 [인쇄 p.4–6 Fig. 3–4]. 첫 충전 *in situ* SXRD는 다입자 평균으로 \(a,c\) 변화를 독립 관측 [인쇄 p.6·8]. |
| pan2026 MF ↔ MIX 설계와 대조 | **일부 — 대조 설계에 쓸 근거, 같은 실험은 없음** | 이 논문은 **as-calcined ↔ self-MF**만 비교한다. 고체전해질을 섞거나 입자간 접촉망을 같게 둔 MIX 대조군은 없다. 전극은 비캘린더·액체전해질 저로딩이며 ‘누른 채/뺀 뒤’ 압밀 비교가 아니다 [인쇄 p.2·8]. |
| 가리킨 카드의 2차 인용 대조 | 후보 행에서 확인 가능한 **제목·저자 순서·권·논문 번호 일치**, DOI 보완 | p.1의 DOI는 `10.1073/pnas.2212802119`. L466 본문 전체나 pan의 별도 수치는 미제공이어서 그 줄의 정량 주장까지 대조한 것은 아니다. |

## 1. 한 줄 요약

소성 후 자기코팅은 가공 직후의 미세변형률을 **높이지만**, 충전할 때는 낮은 Ni 산화상태의 표면층을 남기고 격자 수축과 표면 기점 균열을 **줄인다**. ‘처음부터 덜 변형된 분말이어서 오래 간다’는 설명과 구별된다 [인쇄 p.2–7, Fig. 1–5].

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Dong Hou · Jiaxiu Han · Chenxi Geng · Zhengrui Xu · Modhi M. AlMarzooqi · Jin Zhang · Zhijie Yang · Jungki Min · Xianghui Xiao · Olaf Borkiewicz · Kamila Wiaderek · Yijin Liu · Kejie Zhao · Feng Lin | *PNAS* 119(49), e2212802119 (2022); 2022-07-26 접수, 10-11 승인, 12-01 발행 [인쇄 p.1] | `10.1073/pnas.2212802119` [인쇄 p.1] | Ni 약 80%의 다결정 층상 NMC; 실제 양이온비는 Table S2. NMC811 정비율로 치환하지 않는다. | 실험 + FEM. 분말의 화학 탈리튬, Li 반쪽전지 반복 시험, 첫 충전 회절, 단입자 입계손상 모형을 연결 [인쇄 p.1–2·8]. |

SI = supporting text(Note S1·S2), Fig. S1–S11, Table S1–S3, Movie S1–S2 설명, SI 참고문헌 [인쇄 SI p.1–17]. 본문 데이터 가용성 진술은 “All study data are included in the article and/or SI Appendix.” [p.8]이다. 이 진술로 개별 voxel·시계열 원자료나 COMSOL 파일까지 확보됐다고 해석하지 않는다.

## 3. 핵심 수치

이하 **AC = as-calcined**, **MF = MF-coated**. 쌍을 적으면 별도 표시가 없는 한 **AC / MF** 순이다. `%p`는 백분율의 차이다.

### 3-1. 충전 *전* 분말 — 긴 피크 꼬리와 평균 격자를 분리해 읽는다

| 항목 | AC → MF | 근거 |
|---|---|---|
| 표면·배치 | 수백 nm 크기의 결정립이 모인 거친 이차입자 → 표면 평활화·미분/파편 감소, 단면에서 **160 ± 20 nm** 층. 다만 Fig. S1d,e에는 덜 처리된 입자가 섞여 있다. | [인쇄] p.2 Fig. 1B–E, Fig. S1. 단면 패널 지시 불일치 §11 |
| 평균 구조 | 두 분말 모두 층상 \(R\bar3m\). 새 벌크 불순물 피크나 분해 가능한 상전이 없이 MF에서 104 비대칭, 108/110 긴 꼬리. 국소 무질서와 평균 단일상은 양립한다. | [인쇄] p.2–3, Fig. S2–S4 |
| Rietveld 미세변형률 | **0.0914 ± 0.0125% → 0.2114 ± 0.0255%** | [인쇄] p.3. 중앙값 비 `0.2114/0.0914 ≈ 2.31` [카드 산술]. 잔류 응력을 직접 잰 값이 아니다. |
| 초기 \(a,c,V\) | \(a\) **2.87183 → 2.87421 Å**; \(c\) **14.19579 → 14.19591 Å**; \(V\) **117.07880 → 117.27400 Å³**. 상대 변화 **+0.083%, +0.001%, +0.167%**. 주로 \(a\)가 늘었다. | [인쇄] Table S1 (SI p.14), p.3 |
| 단일상 전 패턴 적합 | AC \(wR_p=6.46\%, R_p=4.82\%\); MF \(wR_p=6.70\%, R_p=4.98\%\). | [인쇄] Fig. S4a,b (SI p.6). 전체 적합이 양호하다는 것과 국소 diffuse 신호가 없다는 것은 다르다. |

표면이 비정질에 가깝다는 설명에서 선택영역 전자회절 근거는 **ref. 21 인용**이다(p.3). 이 논문의 Fig. 1이나 SI에는 해당 회절상이 없다.

### 3-2. 얼마나 Li를 뺐는가 — 명목 단계와 ICP-MS 실측

[인쇄] Table S2 (SI p.15), \(\mathrm{Ni+Mn+Co}=1\)로 정규화. 아래 순서는 **Li : Ni : Mn : Co**이며 산소량 측정값이 아니다.

| 화학 탈리튬 명목 | AC | MF | 처음 Li=1 기준 제거율 [카드 산술: \(100(1-x_{\rm Li})\)] |
|---|---|---|---|
| pristine | 1.00 : 0.83 : 0.05 : 0.12 | 1.00 : 0.82 : 0.06 : 0.12 | 0 / 0% |
| mild (~35%) | 0.63 : 0.83 : 0.05 : 0.12 | 0.63 : 0.83 : 0.05 : 0.12 | 37 / 37% |
| medium (~55%) | 0.44 : 0.84 : 0.04 : 0.12 | 0.44 : 0.83 : 0.05 : 0.12 | 56 / 56% |
| deep (~65%) | 0.38 : 0.83 : 0.05 : 0.12 | 0.34 : 0.82 : 0.06 : 0.12 | **62 / 66%** |

특히 deep의 MF가 덜 탈리튬되어 균열이 적었다고 설명할 수 없다. 오히려 배치 평균 잔류 Li는 MF 쪽이 적다. 단, ICP는 **배치**, TXM은 **선택한 입자**이므로 각 입자의 Li 조성을 이 표로 확정하지 않는다.

### 3-3. 입자 내부의 공극과 충전 상태

- **형태:** Fig. 2A–H(p.3)는 왼쪽에 입자 반쪽, 오른쪽에 같은 입자의 내부 빈 공간을 파란색으로 놓았다. pristine MF의 표면 근처 틈은 저자 판독상 *코팅층과 그 밑 결정립 사이의 간극*이다. 약한 탈리튬에서 AC는 표면에 열리는 균열이, MF는 중심부로 모이는 방사형 균열이 두드러진다(Fig. S7 노랑/초록 화살표). 중간 단계 AC에서는 공극이 서로 이어지고, 깊은 단계에서는 두 시료 모두 입자 전역에 균열이 생긴다 [인쇄 p.3–4].
- **부피율:** Fig. 2I의 \(x=\) 명목 탈리튬률, \(y=100V_{\rm internal\ void}/V_{\rm particle}\). [판독 p.3, 가로 20%·세로 10%p 눈금, 기호 중심 보간, 약 ±1–2%p] pristine 둘 다 ≈1–2%; mild ≈9 / 5%; medium ≈22 / 12%; deep ≈40 / 26%. 추세선은 양쪽 다 위로 굽는다. `40−26 ≈ 14%p` [카드 산술, deep의 근삿값]. pristine의 작은 차이는 오차막대와 겹친다. 오차막대가 나타내는 통계와 입자 수는 [미확인].
- **국소 SoC의 정의:** Ni K-edge(~8350 eV) 근방의 voxel별 XANES white-line 적합 에너지. 높은 에너지 = 상대적으로 높은 Ni 산화상태. 입자별 평균 \(\mu\)와 표준편차 \(\sigma\)로 \(E<\mu-2\sigma\), \(E>\mu+2\sigma\)인 voxel을 저/고-SoC 영역으로 표시했다. 저자는 각각 극단 **2.2%**로 설명한다 [인쇄 p.3–4, Fig. 3]. Li 농도의 절대 검량이 아니다.
- **분포의 위치:** mild에서 MF는 낮은 에너지 쪽 꼬리가 길며 저-SoC 영역이 껍질에 남는다. AC의 저-SoC는 중심 쪽에 치우친다. 높은 쪽은 AC에서 흩어지고 MF에서 국소 군집이 커진다. **껍질 부피 중 고-SoC 영역**은 AC **27.9%**, MF **13.8%** [인쇄 p.5, 가정 두께 0.16 µm]; `13.8/27.9 ≈ 0.49` [카드 산술]. 이는 ‘입자 전체의 고-SoC voxel 수가 반감’과 다른 지표다.
- **거리 증거:** RDF는 입자 중심에서 voxel까지의 거리가 아니라 **해당 극단 voxel들 사이의 상대거리**를 본다. 가까운 쌍의 증가는 군집, 낮은 SoC의 먼 쌍 증가는 껍질 반대편에도 낮은 값이 있다는 해석과 맞는다. 비교용 무작위 voxel 배치가 검은 곡선이다 [인쇄 p.5, Fig. 3G,H]. Fig. 3의 실제 패널/캡션 순서는 §11.
- **구별할 두 결과:** 화학 탈리튬 직후에는 MF에서도 국소 불균일과 저에너지 꼬리가 있다. *전기화학 50회 후 4.5 V에서* 회수한 대표 MF 입자들은 AC보다 좁은 분포와 덜 산화된 표면을 보인다 [인쇄 p.5–6 Fig. 4C]. “언제나 모든 위치가 같은 SoC가 된다”는 결과가 아니다.

### 3-4. 셀 응답과 격자 — 초기 용량 증가가 주된 결과가 아니다

| 관측량 | AC / MF | 조건과 위치 |
|---|---|---|
| 반복 셀의 용량 | **166.2 ± 1.6 / 167.1 ± 1.3 mAh g⁻¹** (SI 표현은 *average capacity*). 본문은 초기 방전용량이 comparable하다고 쓴다. | [인쇄] Fig. S10 캡션(SI p.12), p.5. 이 평균을 그림에 나온 특정 셀의 특정 점으로 고정하지 않는다. |
| 50회 용량 유지율 | **85.9 ± 1.2 / 93.0 ± 1.3%**; 차 **+7.1%p** [카드 산술: 93.0−85.9]. | [인쇄] p.5, Fig. 4A,B, Fig. S9–S10; 1 C, 2.5–4.5 V vs Li/Li⁺. 온도 표기 양쪽은 §11. |
| 분말 화학 탈리튬 SXRD | MF mild는 단일 H2, ~55%의 003 shoulder를 H3 출현으로 해석. deep에서는 AC보다 MF의 피크 이동·폭 증가가 작음. | [인쇄] p.3, Fig. S5–S6. 완전한 상전이 억제는 아님. |
| 전지 첫 충전 *in situ* SXRD | 초기 대비 종점 \(c\) 변화 **−2.0 / −0.6%**. 둘 다 중간에는 \(c\)가 **늘었다가** 줄어든다. \(a\)는 초반부터 줄고 끝에서는 두 시료의 감소량이 비슷하다. | [인쇄] p.6, Fig. 4D,E; AMPIX 전지 0.1 C로 4.5 V까지 [p.8]. 종점 수축률은 중간 최대값부터의 감소율이 아니다. |

### 3-5. 정량 그림 판독 장부 — 본문

아래는 **[판독]**. 인쇄된 실험 조건·대표 통계는 위 표를 우선한다. 축에 수치가 없는 정규화 강도·RDF의 절대 높이는 만들지 않았다. 같은 행에서 제시한 오차 폭을 해당 근삿값에 공통 적용한다.

| 패널 · 보간 기준 | 계열별로 읽히는 특징 |
|---|---|
| Fig. 2I p.3 | 두 계열의 시작·중간·끝과 눈금은 §3-3. 꺾임은 특히 명목 55→65% 사이에서 크다. 오차막대를 판독 오차로 사용하지 않았다. |
| Fig. 3E,F p.4, \(x\) 8350·8351·8352 eV 사이 ±0.08 eV | **그림 안 색·행 표지 기준** 위 청록(MF)은 봉우리 ≈8350.85 eV, 색칠한 좌·우 꼬리 경계 ≈8350.3·8351.35 eV; 아래 주황(AC)은 ≈8350.9 eV, 경계 ≈8350.5·8351.35 eV. 봉우리 차이보다 왼쪽 꼬리와 inset의 위치 차이가 뚜렷하다. |
| Fig. 3G,H p.4, 상대거리 0·25·50%(G), 0·50·100%(H), ±4%p | G: 시작점 근처에서 MF의 짧은 거리 어깨(≈5%), 중간 ≈20–25% 부근에서는 무작위 곡선이 두 실측보다 위로 올라가고, 표시 끝 ≈50%에서는 무작위 > MF > AC. H: AC의 큰 단거리 봉우리 ≈15%, MF의 주봉 ≈44%, 먼 거리 작은 봉우리 ≈81%; 무작위 주봉 ≈48–50%, 양 끝에서는 모두 작다. 세로축 a.u., 수치 눈금 없음. |
| Fig. 4A p.5, 가로 10회·왼쪽 50 mAh g⁻¹·오른쪽 10%p 눈금, ±3 mAh g⁻¹·±1%p | 시작 방전용량 둘 다 ≈160–166, 초기 수 회 MF ≈166, 중간(≈25회) ≈149 / 158, 끝 ≈140 / 153 mAh g⁻¹. 빈 기호(효율)는 첫 점 ≈74 / 72%에서 이후 둘 다 ≈99–100%로 접근한다. 용량과 효율은 서로 다른 축. |
| Fig. 4B p.5, 왼쪽 0.2 V·오른쪽 10%p 눈금, ±0.02 V·±1%p | 중간 전압은 시작 ≈3.82 / 3.84 V, ≈25회 ≈3.77 / 3.81 V, 끝 ≈3.73 / 3.79 V. 유지율은 ≈100%에서 ≈25회 ≈90 / 94%, 끝 ≈85 / 92%로 벌어진다. 본문에 인쇄된 반복 통계와 대표 곡선을 구별한다. |
| Fig. 4C p.5, 1 eV 눈금, ±0.1 eV | 50회 후 MF 주봉 ≈8351.1 eV, AC ≈8351.2 eV; ≈8350 eV 왼쪽은 두 분포 모두 작고, ≈8352 eV 너머에서는 AC의 오른쪽 꼬리가 더 오래 남아 ≈8353 eV까지 간다. 서로 다른 색 지도의 높이만으로 voxel 수를 비교할 수 없다. |
| Fig. 4D p.5, 탈리튬 분율 0·0.4·0.8, \(\Delta a\) 0.5%p 눈금, ±0.1%p | 둘 다 0에서 시작; 분율 ≈0.4에서 ≈−1.0 / −0.6%; AC가 먼저 가파르게 줄고 MF가 뒤따라 끝에서 둘 다 ≈−2.0%. |
| Fig. 4E p.5, 같은 가로축 ±0.03, \(\Delta c\) 0.5%p 눈금 ±0.1%p | 초기 0, 양의 최대 ≈+1.65% (AC, 분율 ≈0.53) / +1.6% (MF, ≈0.60), 초기값 재통과 ≈0.70 / 0.78. 이후 음의 끝값은 p.6 [인쇄] 값 사용. |
| Fig. 5C,D p.6, SoC 55% [인쇄 캡션], 농도 색바 0.2·0.4·0.6, 손상 0·0.5·1 | 농도 색은 AC 외주 일부가 낮은 끝 ≈0.2–0.3, 내부는 ≈0.5–0.6; MF 외주가 대체로 중간색 ≈0.35–0.45, 내부 ≈0.5–0.6(색 대응 ±0.05–0.1). 입계 위 진한 선은 농도 아닌 별도의 손상 척도. 농도 색바에 물리 단위 표기가 없어 mol m⁻³로 읽지 않는다. |
| Fig. 5E p.6, 1,000 s·손상 0.2 눈금, ±100 s·±0.04 | AC는 초기에 먼저 상승, MF는 ≈1,000 s까지 거의 0. ≈2,000 s에 AC ≈0.39, MF ≈0.08; ≈3,000 s에 ≈0.59 / 0.34. 각 곡선 마지막은 AC ≈0.62(≈3,300 s), MF ≈0.46(≈4,100 s). **마지막 시각이 다르므로 끝값끼리 같은 시각의 감소율을 계산하지 않는다.** |

### 3-6. 정량 그림 판독 장부 — SI

아래도 **[판독 · 첨부 크롭]**. 회절 곡선은 세로로 이동해 그린 것이 있어 **가로 위치·폭·어깨·잔차** 위주로 읽는다. 강도축은 임의단위이며 절대 강도 눈금이 없다.

| 패널 · 위치 · 눈금 | 특징점 · 비교 |
|---|---|
| Fig. S2, SI p.4 · 전체 \(Q\) 1 Å⁻¹ 간격; 확대 0.05–0.2 Å⁻¹ 간격, 위치 ±0.01–0.03 Å⁻¹ | AC·MF 모두 003 ≈1.33, 101 ≈2.56, 006/102 묶음 ≈2.65–2.68, 104 ≈3.08 Å⁻¹. 높은 \(Q\) 확대에서도 ≈5.1, 5.3, 5.5, 5.9 Å⁻¹ 부근 반사가 두 계열에 대응한다. 피크가 새로 생기는 차이보다 MF 피크 발치가 넓은 것이 특징. |
| Fig. S3a,c,e, SI p.5 · \(2\theta\) 3.20·3.28·3.36°, ±0.005–0.01° | a: 두 계열 104 최대 ≈3.29°, MF는 낮은 각도 ≈3.24° 쪽부터 높은 쪽 ≈3.34°까지 꼬리가 남는다. c: 단일 성분 적합 잔차가 주봉 양옆에서 부호를 바꿈. e: ≈3.28° 중심의 낮고 넓은 diffuse 성분을 더하면 주봉 위치는 거의 그대로이고 양쪽 잔차가 작아진다. |
| Fig. S3b,d,f, SI p.5 · \(2\theta\) 4.5·4.6·4.7·4.8°, ±0.006–0.01° | b: 양쪽 분말의 108·110 최대 ≈4.65°·4.67°, 둘 사이 최소 ≈4.66°. MF는 양 바깥쪽 꼬리가 더 길다. d: 두 좁은 성분만으로는 발치에서 관측점과 이탈; f: ≈4.65–4.66° 중심의 넓은 성분을 더하면 양 발치 잔차가 감소. 다른 결정상의 독립 피크로 동정한 것이 아니다. |
| Fig. S4a,b, SI p.6 · 전체 \(Q\) 1 Å⁻¹ 눈금, ±0.03–0.05 Å⁻¹ | 양쪽에서 가장 큰 003 ≈1.33, 101 ≈2.56, 강한 104 ≈3.08 Å⁻¹를 단일상 계산선이 따른다. 확대 ≈5–8 Å⁻¹에서는 MF 반사 주위에도 작은 잔차가 반복된다. 적합도 수치는 §3-1 [인쇄]. |
| Fig. S5, SI p.7 · 왼쪽 \(Q\) 0.1, 중·오른쪽 0.2 Å⁻¹ 간격, ±0.007–0.02 Å⁻¹ | MF의 인쇄 계열 35·50·55·60·65%. 003 주봉은 이 순서로 ≈1.32·1.30·1.30·1.30·1.31 Å⁻¹, 55–60%에서 오른쪽 ≈1.33–1.34 Å⁻¹ 어깨가 분명하다. 가운데 101은 ≈2.55→2.57, 104는 ≈3.06→3.08 Å⁻¹; 높은 쪽 108/110 쌍은 ≈4.33/4.35에서 ≈4.31/4.39 Å⁻¹로 벌어지고 깊은 단계에서 넓고 낮아진다. 35→65%를 한 개의 피크 평행이동으로 표현할 수 없다. |
| Fig. S6, SI p.8 · 명목 65%, \(Q\) 가운데 2.6·2.7, 오른쪽 4.0·4.2·4.4·4.6 Å⁻¹, ±0.01–0.02 Å⁻¹ | AC·MF의 003 주봉은 모두 ≈1.30, 가운데 ≈2.57·2.68·3.08 Å⁻¹ 부근에 대응 피크. 오른쪽의 ≈3.96·4.31·4.40·4.60 Å⁻¹에서 발치·폭과 약한 위치 차이가 더 잘 보인다. 저자의 비교는 **탈리튬에 따른 이동·폭 증가가 MF에서 작다**는 것; 최종 피크 높이가 모두 크다는 뜻은 아니다. |
| Fig. S8i,j, SI p.10 · white-line 1 eV 간격, ±0.08–0.12 eV | pristine/mild/medium/deep의 주봉은 i(AC) ≈8350.4/8350.8/8351.65/8352.3 eV, j(MF) ≈8350.45/8350.85/8351.6/8352.15 eV. 두 계열 모두 오른쪽으로 이동, pristine은 좁고 깊은 단계는 넓다. mild의 작은 최빈값 차이는 판독 폭 안; ‘모든 단계에서 MF의 최빈값이 낮다’고 판정하지 않는다. a–h의 색 범위 ±2 eV, 길이 막대 5 µm는 [인쇄] 캡션·패널. |
| Fig. S9a, SI p.11 · 50 mAh g⁻¹·0.5 V 눈금, ±3 mAh g⁻¹·±0.04 V | 첫 충전 곡선은 초기 하강 뒤 AC ≈3.89 / MF ≈3.83 V 부근에서 다시 상승, 4.5 V에서 ≈222 / 226 mAh g⁻¹. 방전에서는 중간 구간이 거의 겹치고 2.5 V 끝에서 ≈165 / 160 mAh g⁻¹. 충전 종점과 방전용량을 구별. |
| Fig. S9b,c, SI p.11 · 같은 눈금·오차 | 2→50회에 b(AC)의 방전 끝은 ≈164→145, c(MF)는 ≈167→153 mAh g⁻¹. 충전 끝도 b ≈164→147, c ≈168→154 mAh g⁻¹로 이동한다. 중간 ≈100 mAh g⁻¹ 부근에서 충전·방전 가지가 갈라지고, 말기 방전 무릎과 종점 이동은 AC 쪽이 크다. |
| Fig. S10a,b, SI p.12 · 10회·50 mAh g⁻¹·효율 10%p 눈금, ±3 mAh g⁻¹·±1–2%p | AC 반복 a: 시작 ≈165, 초반 최고 ≈170, 중간 ≈158, 50회 ≈146 mAh g⁻¹. b: 첫 점 ≈180, 다음 ≈167, 중간 ≈155, 끝 ≈143; ≈33회에 낮은 용량·효율 점이 보인다. 두 반복 모두 초기 이후 효율은 대체로 ≈99–100%, b의 국소 저점은 ≈95%. |
| Fig. S10c,d, SI p.12 · 같은 눈금·오차 | MF 반복 c,d의 첫 용량점 ≈177–180, 다음 수 회 ≈165–169, 중간 ≈162–166, 50회 ≈155 / 160 mAh g⁻¹(c / d). 첫 효율은 대략 85–87%, 이후 ≈99–100%에 모이고 후반 일부 점만 낮다. 이 네 패널은 평균 통계 그 자체가 아니라 개별 반복이다. |
| Fig. S11a, SI p.13 · 시간 3 h·탈리튬 30% 눈금, ±0.3 h·±3%p | 처음 (0 h, 0%)에서 거의 직선, ≈3/6/9 h에서 ≈23/45/68%, 끝 ≈10.4 h·78%. |
| Fig. S11b,c, SI p.13 · \(Q\) 0.1 Å⁻¹·시간 3 h 눈금, ±0.005–0.01 Å⁻¹·±0.5 h | 003은 b(AC) ≈1.33에서 시작해 ≈7 h에 ≈1.30–1.31, 끝 ≈1.35 Å⁻¹; c(MF) ≈1.32–1.33 → ≈1.30(≈8 h) → ≈1.33 Å⁻¹. ≈1.25 Å⁻¹의 약한 PTFE 띠는 003 어깨로 세지 않는다. |
| Fig. S11d,e, SI p.13 · 넓은 \(Q\) 지도, 주 구간 눈금 0.5 Å⁻¹, ±0.03–0.05 Å⁻¹ | AC·MF 모두 저각 003 외에 ≈2.6–2.7, ≈3.1, ≈4.3–4.4 Å⁻¹ 반사군을 시간에 따라 추적할 수 있다. 시작·중간·마지막의 003 굴곡은 확대 b,c에서 분해되며 종단 이동은 AC가 크다. 가로축 중간에 생략 구간이 있다. |

## 4. ★ 방법 — 공정, 측정, 계산을 나눠 재현하기

### 4-1. 분말 → 자기코팅 → 화학 탈리튬

1. **출발 분말 [인쇄 p.7–8 Materials Synthesis].** 외부 공급 NMC 수산화물 전구체를 진공 **120°C·12 h** 건조. 손실 보상용 **5% 과량 LiOH**, 산소 유량 **2.0 L min⁻¹**; 실온에서 **5°C min⁻¹**로 **460°C**까지 올려 **2 h**, 같은 속도로 **750°C**까지 올려 **6 h**, 산소 하 자연 냉각.
2. **MF [인쇄 p.2, p.8, Fig. 1A].** “~45 g of as-calcined NMC powders were loaded in a customized MF machine (16), with a spinning speed of 3,600 rpm for 60 min.” 회전 챔버의 벽과 press head 사이에서 원심력·압축·전단이 작용하고 scraper가 벽에서 분말을 떼어내 다음 회전에 재투입한다. 작은 입자·파편이 guest, 큰 입자가 host다. 회전 중 **입자별 접촉 이력이나 힘을 계산한 논문은 아니다**. 저자는 위·아래 분말의 불완전한 접촉을 미코팅 입자의 원인으로 보고 중간 혼합 또는 시간 연장을 제안한다(p.2). 이 논문에서 처방을 바꿔 검증하지는 않았다.
3. **화학 탈리튬 [인쇄 p.8].** 글러브박스에서 acetonitrile 속 **0.1 mol L⁻¹ NO₂BF₄**와 분말을 **24 h** 교반; 산화제 양으로 제거량 제어. 원심분리, 순수 acetonitrile로 **4회** 세척, 진공 **80°C·12 h** 건조. 질산 용해 후 Thermo Electron X-Series ICP-MS. 이는 전지에 전류를 흘린 것이 아니라 **처리 단계가 다른 분말을 따로 회수한 ex situ 실험**이다.

### 4-2. 두 전극 장치와 영상·회절

| 실험 | 재료·장치·치수·측정 상태 [인쇄] |
|---|---|
| 반복 시험용 전극 (p.8) | 활물질:PVDF:acetylene carbon black = **90:5:5**. N-methyl-2-pyrrolidone 슬러리를 carbon-coated Al foil에 도포, **120°C·12 h** 진공 건조, **캘린더링 없음**. 디스크 지름 **10 mm**, 활물질 **4.0 mg cm⁻²**, 집전체 제외 두께 약 **70 µm**. 저로딩을 써 전극 내부 분극 영향을 줄였다. |
| CR2032 반쪽전지 (p.8, Fig. S9–S10) | Ar 글러브박스, O₂·H₂O 각각 **<0.5 ppm**. Li 금속 **두께 450 µm·지름 15.6 mm**, Whatman glass fiber 분리막. **1 mol L⁻¹ LiPF₆**, EC:EMC **3:7 질량비**, **2 wt.% vinylene carbonate**. Wuhan Land, 정전류 **2.5–4.5 V**, **1 C = 200 mAh g⁻¹를 1 h에 충전**. Methods·SI **22°C**, Fig. 4 캡션 **25°C**. 50회 후 **4.5 V 충전 상태**에서 해체, DMC 세척·건조·밀봉 후 ex situ 분석(p.5·8). 해체가 압밀 탈압 시험인 것은 아니다. |
| SEM·3D 영상 (p.3–4·8, SI Note S1 p.2) | LEO (Zeiss) 1550 FE-SEM **5 kV**. Pristine·화학 처리 분말은 모세관에 넣어 **SSRL 6-2c**, cycled 전극 회수 분말은 **NSLS-II 18-ID**에서 Ni K-edge XANES-3DTXM. 여러 각도 투영으로 3D 재구성, 여러 에너지의 볼륨을 정렬. 전자는 TXM-Wizard, 후자는 TXM-Sandbox, MATLAB으로 voxel별 white-line 적합, Amira-Avizo 시각화. |
| *In situ* SXRD (p.8, Fig. S11) | APS **11-ID-C**, \(\lambda=0.1173\) Å (**105.7 keV**), AMPIX 투과 셀. NMC·carbon black·**PTFE** 혼합 pellet, Li 금속, 코인셀과 같은 전해질. Perkin–Elmer 평판 검출기, CeO₂ 보정, **0.1 C로 4.5 V까지** 연속 수집. 코인셀 PVDF 전극과 다르다. |
| *Ex situ* 분말 SXRD (p.8, SI Note S2 p.2) | NSLS-II **28-ID-1**, \(\lambda=0.1665\) Å, Kapton 모세관, **20 s** 수집, Ni 보정. DIOPTAS로 2D→1D 적분. 선택 반사는 MATLAB pseudo-Voigt+다항 배경 최소제곱; *in situ*는 GSAS-II Le Bail(배경·격자·피크), *ex situ* Rietveld는 scale·zero offset·원자 위치·점유율·변위도 정련. |

### 4-3. FEA — 이차입자 *안*의 확산–탄성–입계 분리

**기하와 입력 [인쇄 p.6–8, Fig. 5, Table S3(SI p.16)].** 반지름 **\(r=5\times10^{-6}\) m**인 원의 **1/4 단면**, 무작위 형상·배향의 일차 결정립. 두 대칭면으로 반사해 전 원처럼 그렸다. “For a better visual presentation, the results in the one-quarter model have been expanded to the entire circular domain by a mirror operation.” [p.7] 한 입자 주위의 카본·바인더 접근 차이를 모사하기 위해 표면 호마다 \(J,0.5J,0.1J\) (Methods의 **1 C, 0.5 C, 0.1 C**)를 처방했다. 실제 접촉과 반응에서 플럭스가 계산된 것이 아니다.

| 계산 부분 | 식·값·식의 의미 |
|---|---|
| 확산 | \(\partial_t c=\partial_i(D_{ij}\partial_j c)\), 초기 \(c=C_{\max}=63887\ {\rm mol\,m^{-3}}\). 결정립 \(D_{ab}=2\times10^{-14},\ D_c=2\times10^{-15}\ {\rm m^2s^{-1}}\). MF층 \(D_L=2\times10^{-14}\ {\rm m^2s^{-1}}\) **등방**. “we set an isotropic Li diffusivity in the disordered MF layer which is equal to the Li diffusivity along the ab-plane in the NMC lattice.” [인쇄 p.6·8, Table S3]. 껍질의 독립 확산 측정값이 아니다. |
| 변형·응력 | 소변형 \(\varepsilon_{ij}=(u_{i,j}+u_{j,i})/2=\varepsilon^E_{ij}+\varepsilon^L_{ij}\), 각 축의 \(\varepsilon^L=(l-l_0)/l_0\), \(\sigma_{ij}=C_{ijkl}\varepsilon^E_{kl},\ \sigma_{ij,j}=0\). AC와 MF **각자의 실측** \(a,c\)(SoC)를 입력. \(C_{11},C_{12},C_{13},C_{33},C_{44}\) 순서로 **259, 107, 75, 194, 59 GPa** [인쇄 p.6·8, Table S3]. 단일 등방 Young률 하나가 아니다. |
| 입계 파괴 | Cohesive zone 분리 \(u\)에 대한 손상 \(D=0\) (\(u<u_0\)); \(D=\frac{u_f}{u_f-u_0}(1-u_0/u)\) (\(u_0<u<u_f\)); \(D=1\) (\(u>u_f\)). 인장 세기 \(t_n=\mathbf{200\ MPa}\), 면적당 파괴에너지 \(G_c=\mathbf{2\ J\,m^{-2}}\)(표 명칭 “Fracture toughness”). \(u_0,u_f\) 수치와 Fig. 5E의 공간 집계 가중치는 [미확인]. \(t_n\)은 분말의 압축 항복응력이 아니다. [인쇄 p.8, Table S3] |
| 해법·대조 | COMSOL **5.6**에서 확산·변형·cohesive zone을 동시에 풂 [인쇄 p.8]. 처방한 불균일 접근 하에 껍질이 있으면 둘레 농도 편차가 줄고 손상이 늦어지는 방향을 TXM/전지 관측과 **정성 대조**. 벌크 인장을 평형시키는 껍질 압축이 입계 열림을 억제한다는 것이 저자 해석(p.7). 별도의 적합 목적함수·검증 오차·매개변수별 기여율은 보고하지 않는다. |

따라서 “수송이 빨라져서만 손상이 줄었다”는 단일 원인 검증이 아니다. **껍질 유무·수송 가정과 실측 격자변형 입력이 같이 변한다**. 격자변화 자체를 FEA가 독립 예측했다는 해석도 성립하지 않는다.

### 4-4. 이 묶음의 네 질문

| 질문 | 원문의 범위와 답 |
|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 직접 말했나? | **없음.** DEM 계산·한계 인용문 없음. 실제 명시한 대상은 “We simulate the Li concentration, stress, and intergranular fracture of an NMC polycrystalline particle during charging.” [p.8 FEA]이다. |
| (ii) 소성·큰 변형의 어려움, 우회와 비용? | **소성 문제를 다루지 않는다.** 소변형 탄성 + 측정된 고유변형 + 입계 손상이다. 계산을 줄인 이유는 “A quarter circular is efficient in modeling and sufficient to validate our hypothesis.” [p.8]. 이는 입자 소성 유동의 대안이라는 말이 아니다. 요소·입계 요소 수, 적분 간격, CPU 시간·메모리 [미확인]. |
| (iii) 차원과 전이? | 실험은 투영을 재구성한 **3D**, FEA는 **2D quarter-circle**. “2DTXM is a projection through the entire sample, the depth profile along the beam direction is not available.” [SI Note S1 p.2]는 **측정**의 경고다. 계산 결과를 3D 손상률로 전환하는 규칙·검증은 없다. |
| (iv) 탈압? | **없음.** “The electrodes were dried under vacuum at 120°C for 12 h without calendering.” [p.8] MF 장치의 전단·누름과 충전 중 인장/압축 평형은 성형압을 뺀 뒤의 springback이 아니다. 셀 기능 시험의 방전도 기계적 탈압이 아니다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.2 A 자기코팅 기구, B 거친 AC, C,D 매끈한 MF, E 대표 단면 | 외래 코팅 없이 AM 자체가 바뀌는 출발 상태 |
| Fig. 2 · `fig_2.png` | p.3 A–H 입자/내부 공극 반쪽, I 공극 부피율 | 압분체 전체 공극과 입내 공극의 분모 분리 |
| Fig. 3 · `fig_3.png` | p.4 Ni white-line, 양 끝 voxel 지도와 RDF | 벌크 군집화와 표면 hot spot 비율 분리; 패널 순서 주의 |
| Fig. 4 · `fig_4.png` | p.5 A,B 셀, C 반복 후 입자, D,E 첫 충전 격자상수 | 유지율·국소 분포·평균 변형의 서로 다른 측정 |
| Fig. 5 · `fig_5.png` | p.6 표면 플럭스 구간, 55% SoC에서 농도·입계 손상, 손상 시계열 | 접촉 정도를 표면 접근 차이로 표현하는 대조 계산 |
| Fig. S1 · `fig_S1.png` | SI p.3 배치 SEM, MF에도 거친 입자가 남음 | 대표 단면 두께와 배치 피복률 구별 |
| Fig. S2 · `fig_S2.png` | SI p.4 초기 분말의 전체·확대 SXRD | 평균 층상 구조 유지 |
| Fig. S3 · `fig_S3.png` | SI p.5 104·108/110의 diffuse 성분 전후 적합 | 국소 변형 근거와 파장·각도 대조 |
| Fig. S4 · `fig_S4.png` | SI p.6 단일상 Rietveld와 잔차 | 평균 격자·미세변형률의 근거 |
| Fig. S5 · `fig_S5.png` | SI p.7 MF 화학 탈리튬 단계별 회절 | 중간 003 shoulder와 깊은 단계 피크 폭 |
| Fig. S6 · `fig_S6.png` | SI p.8 명목 deep의 AC/MF 회절 | 실제 잔류 Li가 다른 점을 Table S2와 함께 읽기 |
| Fig. S7 · `fig_S7.png` | SI p.9 mild 대표 입자의 공극 3D 및 2D 절단면 | 표면 기점 대 중심 방사형 균열 비교 |
| Fig. S8 · `fig_S8.png` | SI p.10 탈리튬 단계별 SoC 지도·히스토그램 | 평균 이동과 분포 폭 분리 |
| Fig. S9 · `fig_S9.png` | SI p.11 첫 충·방전, 2→50회 전압–용량 | 초기 성능과 열화 속도 구별 |
| Fig. S10 · `fig_S10.png` | SI p.12 두 재료의 반복 셀 용량·효율 | Fig. 4 대표 곡선을 전체 반복 평균으로 쓰지 않기 |
| Fig. S11 · `fig_S11.png` | SI p.13 첫 충전 중 003·PTFE 및 넓은 \(Q\) 지도 | Fig. 4D,E의 벌크 근거; 바인더 신호 배제 |

**영상의 증거 수준:** Movie S1 = AC, Movie S2 = MF의 **충전 중 Li 농도 및 입계를 따른 파괴의 계산 시계열** [인쇄 본문 p.7, SI p.17]. 실제 파괴를 촬영한 동영상이 아니다. Fig. 5C,D는 인쇄된 계산 스냅숏이며 영상에서 직접 뽑은 프레임으로 등록하지 않는다. 받은 영상 파일 두 편 (`aee578ef-127._Sup2…mp4` · `94644e4d-127._Sup3…mp4`) 은 각각 1920×1080 · 30 fps · 597 프레임 · 약 19.9 s (h264 영상 + AAC 소리 트랙) 다 [메인 세션 대조 2026-11-30 · ffprobe]. 프레임 머리글은 Sup2 = `Time=16 s` · degree of delithiation 약 0.26 % → `Time=3291 s` · 53.9477 %, Sup3 = 20 s · 약 0.33 % → 4102 s · 67.3324 % [판독 · 첫 · 끝 프레임]. 끝 시각이 Fig. 5E 의 AC (≈3,300 s) · MF (≈4,100 s) 곡선 끝과 맞아 Sup2 = Movie S1 (AC), Sup3 = Movie S2 (MF) 로 본다 — 프레임에 재료 이름은 인쇄되어 있지 않다. 화면은 1/4 모델을 거울 반사한 전 원 (축 ±5×10⁻⁶ m) · 농도 색 0.2–1 · 손상 색 0–1. AC 계산은 탈리튬 약 54 % 에서 끝나므로 Fig. 5C 의 ‘SoC 55 %’ (캡션) · ‘~55 %’ (p.7) 는 AC 계산의 끝 무렵이다 [판독 · 카드 해석].

## 6. Post-processing ★

1. **형태 연산자:** 회전 투영을 재구성한 흡수 맵 정규화 → Otsu 이진화(집단 내 분산 최소화; SI Note S1) → 입자 외형과 내부 공극 분리 → `공극 부피 / 해당 이차입자 부피` 및 2D 절단면·3D 렌더(Fig. 2, Fig. S7). pristine MF 표면 밑 간극과 충전 후 생긴 균열을 같은 기원으로 읽지 않는다. TXM에서 개별 결정립 경계는 분해되지 않는다.
2. **화학 연산자:** 에너지마다 동일 입자의 볼륨을 정렬 → voxel마다 Ni XANES 스펙트럼 → 삼각함수와 이차 다항식 조합으로 white-line 위치 적합(p.8) → 입자별 분포·꼬리 voxel 추출 → 저/고-SoC별 쌍거리 RDF를 무작위 분포와 비교(Fig. 3). **쌍거리**, **겉껍질 내 부피분율**, **전체 에너지 히스토그램**은 서로 다른 통계다. RDF bin과 경계 보정·무작위 반복 수는 [미확인].
3. **결정구조 연산자:** 회절상 방사 적분 → 선택 피크 폭·비대칭과 전체 구조 정련을 별도로 평가 → *in situ* Le Bail의 \(a,c\)를 각 재료 초기값 기준 상대변화로 변환(Fig. 4D,E). 초기분말 \(V\) 증가(Table S1), 초기 microstrain(p.3), 충전 중 \(c\) 수축(p.6)은 상호 대체할 수 없다.
4. **모델 대조:** 동일 SoC 단면의 농도 색과 입계 손상 색을 분리해 읽고(Fig. 5C,D), 시계열은 동일 시각 또는 동일 SoC끼리 비교한다(Fig. 5E). 실험과 대조된 것은 **표면 균열 저감·공간 불균일 변화의 방향**이다. FEA의 국소 \(D=1\)을 TXM의 공극 voxel 하나로 치환하는 식은 없다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 조건 · 원문 위치 |
|---|---|
| 공정 입력·출력 | 동종 NMC 약 45 g·3,600 rpm·60 min → 매끈한 층 160 ± 20 nm, 일부 미코팅 [인쇄 p.2·8, Fig. 1, Fig. S1]. 압력·토크 이력 없음. |
| 내부 빈 공간 | 화학 탈리튬 명목 65%, 입자 내부 부피 기준 AC/MF ≈40/26% [판독 Fig. 2I p.3, 세로 눈금 10%p, ±2%p]. |
| 공간적 접근성 | 표면층 0.16 µm 내 high-SoC 27.9/13.8% [인쇄 p.5]; 계산은 \(J,0.5J,0.1J\) prescribed flux [인쇄 p.6–8 Fig. 5B]. |
| AM 파괴 측정과 모형 | TXM 표면 기점/방사형 균열; 단면 입계 cohesive \(t_n=200\) MPa, \(G_c=2\) J m⁻² [인쇄 p.4·8, Fig. S7, Table S3]. 구동력은 격자 고유변형. |
| 전체 셀 성능 | 액체 Li 반쪽전지, 비캘린더, 1 C·50회 유지율 85.9 ± 1.2 / 93.0 ± 1.3% [인쇄 p.5·8]. 고체 복합체 압밀 실험 아님. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 계획의 자리 | 쓸 수 있는 것 | 경계 |
|---|---|---|
| **단계 0** | 입자 내부와 입자 사이의 공극에 별도 마스크·분모를 먼저 정한다. 표면층–결정립 간극을 pristine 기준에 남기고, 충전 후 증가분과 총량을 구별한다(Fig. 2, Fig. S7). | 입자 내부 Otsu 분율을 전극 전체의 질량·진밀도 기반 기공률에 합치지 않는다. |
| **단계 5** (간접), **흐름 밖: 코팅 활물질 믹싱** | MF 후를 같은 매끈한 구 한 종류로 가정하기 전에 미처리·부분 처리 입자 분율을 측정할 이유가 있다(Fig. S1). AM 배치의 표면 상태는 혼합물 충전 *전*에 달라질 수 있다. | 여기서 움직이는 AM의 하중 몫, AM–SE 재밍 혹은 압밀 궤적을 얻지는 못한다. |
| **단계 7; 후보 D0의 접촉망 수송 후처리** | 실제 접촉 면적만 비교하지 말고 접촉된 표면의 위치·비접촉 호 길이를 기록한다. Fig. 5B처럼 표면 접근이 불균일할 때, 껍질에 따른 둘레 재분배 유무를 별도 민감도 시험으로 둔다. | 입자 내 Li 확산이지 SE 접촉망 전도도가 아니다. \(J\) 비는 측정값이 아니며 MF 층 확산계수를 LPSCl에 이식하지 않는다. |
| **R7 (AM 파괴); 후보 B와의 구별** | 파괴 지표에 위치(표면에서 열림 / 중심에서 합쳐짐)와 구동력(압축 하중 / 충전 고유변형)을 함께 표기한다(Fig. 2, Fig. 5, Fig. S7). | 여기서 FEM 요소가 분해하는 것은 **한 AM 안의 결정립**이다. 여러 입자의 접촉 압밀을 푸는 후보 B의 실증은 아니다. |
| **결과 전 대조 항목** | 외래 guest 없이 MF한 같은 AM 대조군을 두고, 최초 용량·50회 유지율뿐 아니라 표면 껍질의 hotspot 분율과 입내 공극의 위치를 별도 출력한다. 이유: 이 논문에서는 초기 용량 차이가 작아도 두 공간 지표가 달랐다(Fig. 2–4). | 다른 전해질·로딩에 유지율 절대값을 맞추지 않는다. |
| **랩 기준·모델 기준** ([B]의 우리 값, 문헌 값 아님) | 랩 고정 기준 = 순수 SE 300 MPa 기공률 10–13%, LPSCl 진밀도 1.64 g cm⁻³. 우리 DEM = 18배 연화 \(E_{\rm eff}=1.35\) GPa, Heckel \(P_y=138\) MPa; MPM = \(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\). **이 논문에는 나란히 놓을 동일 조건 실측값이 없다.** | DEM의 연화는 재배열·입계 미끄럼·미세파괴 등 빠진 기전을 포함한 유효값이다. Table S3의 결정 탄성상수·입계 인장 세기와 물성비를 만들지 않는다. |
| **직접 근거 없음** | 단계 1·2·3·4·6; 후보 A′-0·A·A′·B(입자별 접촉 압밀)·C·C′·M0; U0–U6; R1–R6. | 메모리·해상도, 입자별 속도장, 압력–기공·Heckel, 물성 한 개 적합, SE 소성 형상·탈압 자료 없음. |

분업으로 보면 이 논문은 **AM 내부 수송과 파괴·응력장**을 가졌다. DEM의 입자간 퍼콜레이션·Furnas dip·힘 사슬도, MPM의 SE 소성 형상 변화·부피 보존 공극 채움도 계산하지 않았다. 두 모델은 **각각 실험에만** 맞춘다. 그 뒤 두 예측이 같은 방향이면 교차검증이고, 다르면 같은 실험을 서로 다르게 재현하는 모델 한계의 정량이다.

## 9. 적용 인사이트

- **MF ↔ MIX 비교를 한 단계 나눈다.** 같은 원료에서 `AC → 동일 조성 MIX`, `AM만 MF → 동일 조성 MIX`, `AM과 guest를 함께 MF`를 구별하면 AM 자체 후처리 효과와 이종 접촉 형성 효과를 분리할 수 있다. 가운데 대조군의 필요성은 Fig. 1–4가 뒷받침한다. 세 군 비교 자체는 **카드 제안**이다.
- **피복을 두 숫자로 보고한다.** 단면에서 측정한 층 두께와, 배치 영상에서 피복된 입자/영역의 비율을 따로 낸다. Fig. 1E의 연속층 하나로 Fig. S1d,e의 미처리 입자가 사라지지 않는다.
- **충전 균일성을 한 숫자로 줄이지 않는다.** 각 입자의 분포 폭, 표면 껍질 내 high-SoC 분율, 극단 voxel의 쌍거리 분포를 따로 기록한다. 같은 자료에서도 ‘벌크의 고-SoC 군집은 커짐’과 ‘표면 hotspot은 줄어듦’이 함께 성립한다(Fig. 3).
- **수송 가설을 시험할 때 역학 입력을 고정한 비교를 추가한다.** 동일한 표면 플럭스 지도·동일 격자변형에서 껍질 수송만 바꾼 경우와, 같은 수송에서 격자변형만 바꾼 경우를 분리한다. 원문의 Fig. 5는 두 효과가 함께 작용한 결과다.

## 10. 인용 가능 문장

영어는 원문 발췌다. **관측 문장과 가설 문장을 서로 대신 인용하지 않는다.**

| 위치·성격 | 원문 |
|---|---|
| p.2, 재료 | “Here, we adopted the MF process without foreign guest materials;” |
| p.2, 공정 | “The high compression and shear forces are applied to the particles during each rotation cycle.” |
| p.2, 출발 형상 | “Obvious voids/pinholes and rough surfaces are common features for polycrystalline secondary particles.” |
| p.2, 배치 한계 | “some particles remain uncoated, suggesting that not all the particles in the same batch were processed/smoothed at the same level.” |
| p.2, 저자 원인 해석 | “This is caused by the incomplete contact/interaction of powders at the very top and bottom of the rotation chamber.” |
| p.3, 회절 | “Besides the microstrain, MF leads to slightly increased lattice parameters” |
| p.3, 초기 간극의 해석 | “the identified voids/cracks near the surface in pristine MF-coated NMC are the gap between the coating layer and subsurface grains, not the intrinsic defects on the surface.” |
| p.4, 해상도 한계 | “single grains or the grain boundaries cannot be resolved under the current TXM spatial resolution.” |
| p.4, MF 균열 관측 | “Instead, the most noticeable cracks are radially aligned.” |
| p.4, 보호 한계 | “deep delithiation will ultimately destroy the coating layer” |
| p.4, 측정량 정의 | “The fitted white-line energy from Ni XANES spectra was used as an indicator of the local state of charge (SoC) in the particles.” |
| p.4, 분포 | “For both NMCs, delithiation results in local SoC heterogeneity” |
| p.5, 3D 분포 | “the as-calcined ones show dispersed distribution over the whole particle, while nanodomains are more aggregated in MF-coated ones with larger SoC clusters.” |
| p.5, 껍질 지속 범위 | “the low SoC shell preserves after mild to medium delithiation for MF-coated NMCs, while extreme delithiation will destroy the shell eventually.” |
| p.5, 셀 통계 | “retention after 50 cycles is enhanced from 85.9 ± 1.2% to 93.0 ± 1.3%.” |
| p.6, 회절의 관측 규모 | “In situ SXRD serves as a bulk probe, presenting the statistically averaged behavior of many particles.” |
| p.6, 모델 지위 | “We hypothesize that the MF coating improves the mechanical stability of NMC due to two mechanisms.” |
| p.6, 경계 가정 | “To simulate the variation of Li access at different locations on the NMC particle surface, we prescribe various Li flux boundary conditions shown in Fig. 5B.” |
| p.7, 역학 해석 | “To balance this tension inside particles, the coating layer experiences an overall compressive stress, which reduces the driving force of crack opening along the grain boundaries.” |
| p.7, 후속 공정 과제 | “There is a balance between the rotation speed and processing time for a given thickness of coating layer and uniformity of the coated particles.” |
| p.8, 전극 조건 | “The low-mass loading electrodes were chosen to minimize the impact of electrode polarization and to best reflect the intrinsic material properties.” |
| p.8, 계산 가정 | “We assume that the diffusivity along the c direction is 1/10 of the diffusivity in the ab plane.” |
| p.8, 파괴 법칙 | “We implement the cohesive zone method to simulate the crack generation and propagation.” |
| SI p.2 Note S1, 영상 처리 | “the greyscale absorption mapping is normalized and then binarized using Otsu's thresholding method” |

## 11. 주의/한계

**원문 내부 불일치·표기 점검**

1. **Fig. 1 단면:** p.2 본문은 “a cross-section view in Fig. 1D”라고 하나, 그림과 캡션은 D=표면 확대, **E=단면**이다. **160 ± 20 nm**는 p.2 본문 인쇄값이며 E의 길이 막대에서 다시 계산한 값이 아니다.
2. **Fig. 3 재료 순서:** p.4 본문·캡션은 A=AC, B=MF, E=AC, F=MF 순으로 기술한다. 실제 그림 왼쪽은 **위(A,C) MF-coated / 아래(B,D) As-calcined**, 히스토그램도 **위 E 청록 / 아래 F 주황**이다. Fig. 3H 범례, Fig. 4의 색, Fig. 3 inset의 저-SoC shell/core와 대조하면 그림 안 행 표지가 저자 서술의 *물리적 결과*와 맞는다. 인용 시 재료·색·분포를 적고 패널 글자만으로 지정하지 않는다.
3. **반복 시험 온도:** Fig. 4 캡션 p.5 **25°C**, Methods p.8와 Fig. S9·S10 캡션 **22°C** [인쇄]. `25−22=3°C` [카드 산술]. 실제 제어 온도를 하나로 확정할 수 없다.
4. **각도축과 파장:** 초기 104는 Fig. S2에서 \(Q≈3.08\pm0.02\) Å⁻¹, Fig. S3에서 \(2\theta≈3.29\pm0.01^\circ\) [판독 SI p.4–5, §3-6]. p.8의 *ex situ* 파장 **0.1665 Å**를 넣으면 \(2\arcsin(Q\lambda/4\pi)≈4.68^\circ\), **0.1173 Å**를 넣으면 ≈3.30° [카드 산술]. 두 그림을 **같은 파장의 원시 축**으로 볼 수 없다. SI p.2는 양 빔라인 보정을 언급하지만 해당 패널의 별도 데이터셋/각도 재환산 여부는 밝히지 않는다. 피크 모양 비교는 가능하다.
5. **명목 제거율과 통계 정의:** Fig. 2·S6의 ‘~65%’는 Table S2 기준 62/66%다(§3-2). 근삿값으로 명시돼 있어 조성표 오류는 아니다. Fig. 3의 ‘±2σ 밖 = 각 2.2%’도 임의 분포의 항등식이 아니다. 정규분포라면 `P(Z>2) ≈ 2.28%` [카드 산술]; 원문은 MF 히스토그램의 비대칭을 기술한다(p.4). 재분석 시 실제 선택 voxel 수를 기록해야 한다.
6. **Fig. S10b 가로축 글자**는 `A`이고 다른 반복 패널의 `Cycle #` 또는 `Cycling #`와 다르다 [인쇄 SI p.12]. 캡션과 같은 가로 눈금으로 반복 회차로 읽되, Fig. 4 한 곡선과 Fig. S10 평균을 완전히 같은 값으로 강제하지 않는다.

**인과와 외삽의 한계**

- Fig. 2–3은 단계별 **대표 입자의 ex situ 단면·볼륨**이다. 동일 입자의 균열 전파를 실시간 추적한 것이 아니며, ‘표면에서 시작했다’는 결론은 형태와 처리 단계 비교에 근거한다. Fig. S7은 축척을 맞춘 입자 크기 비교용 그림도 아니다.
- 표면 Ni의 낮은 상대 산화상태는 관측이다. **전해질 부반응 억제**, **등방 고속 Li 수송**, **카본블랙과 접촉 개선에 따른 전도 향상**은 저자 해석이며 부반응률·껍질 확산계수·접촉저항을 각각 직접 측정하지 않았다.
- Fig. 5의 균일 코팅층과 실제 배치의 부분 미코팅(Fig. S1)은 다르다. 또 \(a,c\) 곡선을 모델에 **넣었으므로** 같은 곡선의 재현을 독립 검증으로 셀 수 없다.
- 저자는 장기에는 이웃 입자 상호작용도 중요하며 두 시료의 집단 거동이 비슷할 수 있다고 **추측**한다(p.7, ref. 39). 장기 접촉망을 추적한 결과가 아니다. 회전 속도와 처리 시간 사이의 교환관계, 산업 적용성도 이 한 공정점에서 정량 입증한 것이 아니다.

## 12. 참고문헌 — 우리가 더 볼 것

본문 p.9 참고문헌 목록의 서지. DOI가 목록에 없는 항목에 외부 정보를 보충하지 않았다.

- **15.** L. Zheng, C. Wei, M. D. L. Garayt, J. MacInnis, M. N. Obrovac, Spherically smooth cathode particles by mechanofusion processing. J. Electrochem. Soc. 166, A2924–A2927 (2019). — 동종 미분 소비·평활화 선례.
- **16.** C. Geng et al., A low-cost instrument for dry particle fusion coating of advanced electrode material particles at the laboratory scale. J. Electrochem. Soc. 167, 110509 (2020). — 본문이 생략한 실험실 장치 설계.
- **21.** L. Zheng, T. D. Hatchard, M. N. Obrovac, A high-quality mechanofusion coating for enhancing lithium-ion battery cathode material performance. MRS Commun. 9, 245–250 (2019). — 표면의 비정질성에 대한 p.3의 원 인용.
- **36.** R. Xu, L. S. de Vasconcelos, J. Shi, J. Li, K. Zhao, Disintegration of meatball electrodes for LiNixMnyCozO2 cathode materials. Exp. Mech. 58, 549–559 (2018). — 입계손상 모형의 세부 절차.
- **37.** S. Li et al., Mutual modulation between surface chemistry and bulk microstructure within secondary particles of nickel-rich layered oxides. Nat. Commun. 11, 4433 (2020). — 표면 화학과 입자 내부 미세구조의 상호작용.
- **39.** J. Li et al., Dynamics of particle network in composite battery cathodes. Science 376, 517–521 (2022). — 개별 입자 특성과 이웃 입자 상호작용을 나눠 읽을 근거.

## 13. [미확인] 목록

- MF 챔버 지름·높이·벽/press head 재질·간극·투입층 높이, 토크·일·분말 온도·접촉압 이력, 처리 중 충돌 수, 속도–시간별 두께 지도. 압밀용 금형·롤 치수나 언로딩 곡선도 없다.
- 실제 입도분포 수치, 평균 층 두께를 낸 단면 수·샘플링, 전체 입자 중 미코팅 비율, AM 진밀도 및 질량 기준 전극 기공률.
- TXM voxel 크기·실효 해상도의 숫자, 대표 입자 선정/배치 평균과의 거리, 공극률 오차막대의 정의, 표면 껍질 마스크 구현, RDF 정규화·bin·실제 꼬리 voxel 수.
- FEA의 요소 수·수렴·시간 간격·wall time, 모델 코팅층 두께의 명시값, plane stress/strain 선택, 계면 분리 길이와 손상 집계식, 독립 물성 검량·교차검증 오차.
- 직접 잰 껍질 \(D_L\), 접촉 전도도, 부반응률, LPSCl 계면·고체 복합체 가압/탈압 결과.
- **미열람(원문 부재와 별개):** 영상 2편의 파일 메타데이터·프레임, pan L466의 실제 주변 문맥, 관련 카드들의 정본 내용. → 메인 세션: 영상 메타데이터 · 첫 · 끝 프레임 = §5 영상 문단 · pan L466 = 참고문헌 행 (§🔗) · 관련 카드 = §🔗 [메인 세션 대조 2026-11-30].

## 🔗 관련 카드

- [`pan2026_thesis_rate_capable_energy_dense_cathode_composites`](pan2026_thesis_rate_capable_energy_dense_cathode_composites.md) — N-127의 출처 꼬리 L466. MF ↔ MIX를 해석할 때 AM만 자기코팅한 대조군을 제시할 근거. 제공된 후보 서지와 상충하는 2차 수치는 확인되지 않았으며, 해당 카드 전문은 미대조. → 메인 세션: pan L466 = 참고 [102] 행 (*Proc. Natl. Acad. Sci. U.S.A.* 119 (2022) e2212802119 · ‘카드 없음 — 메카노퓨전 코팅이 벌크 충전 경로를 바꿈’) — 서지 일치 · 2차 수치 없음 · 역링크 추가 [메인 세션 대조 2026-11-30].
- [`kim2023_mechanofusion_ncm811_lpscl_core_shell_intimate_contact`](kim2023_mechanofusion_ncm811_lpscl_core_shell_intimate_contact.md) — [F] 지정 이웃. 이종 NCM–LPSCl 접촉과 여기의 동종 NMC 자기코팅 구별.
- [`kissel2026_mechanofusion_derived_cathode_composite_microstructures_scalable`](kissel2026_mechanofusion_derived_cathode_composite_microstructures_scalable.md) — [F] 지정 이웃. 복합체 미세구조와 단일 AM 내부 충전 경로의 비교 자리. 정본 확인 못 함 (API). → 메인 세션: 정본에 있음 (Hosokawa MF · 단결정 NCM82 위 Li₃InCl₆ 껍질 · 3.45 MPa 공극률 · DEM) [메인 세션 대조 2026-11-30].
- [`pfeffer2001_dry_particle_coating_engineered_particulates`](pfeffer2001_dry_particle_coating_engineered_particulates.md) — ref. 18 원 논문: MF 가 건식 코팅 · 정렬 혼합에서 나왔다는 p.1–2 서술의 출처 (host–guest 를 기계력으로 붙이는 장치 총설) [메인 세션 연결 2026-11-30].
- [`chen2004_mechanofusion_dry_coating_dem_2d_host_scraper_inner_piece_collision_frequency`](chen2004_mechanofusion_dry_coating_dem_2d_host_scraper_inner_piece_collision_frequency.md) · [`dave2003_dry_coating_dem_mechanofusion_hybridizer_maic_three_devices`](dave2003_dry_coating_dem_mechanofusion_hybridizer_maic_three_devices.md) — 같은 꼴의 MF 장치 (회전 챔버 · 누름 조각 · 긁개) 를 DEM 으로 푼 2D 계산 — 이 논문이 재지 않은 장치 안 충돌 · 힘 이력 (§13 [미확인]) 의 자리 [메인 세션 연결 2026-11-30].
- 정본 중복 확인 [메인 세션 대조 2026-11-30]: papers/ 파일 목록 · DOI 10.1073/pnas.2212802119 · 제목 검색 — 이 논문의 카드는 없었다 (인용 카드 = pan2026 [102] 만).

<!-- 끝 보고
slug hou2022_mechanofusion_coating_bulk_charging_pathways_ni_rich · 카드 약 260줄 · 크롭 첨부로 본 16 / 안 본 3(표는 SI에서 읽음).
INDEX_DEM 절 제안: 흐름 밖 — 코팅 활물질 믹싱 / AM 내부 수송·파괴(실험+FEM, DEM 아님).
서지: 후보 표의 빠진 DOI 10.1073/pnas.2212802119, 119(49) e2212802119를 p.1에서 확인; queue 서지와 실질 차이 없음.
핵심: 층 160 ± 20 nm(p.2), 표면층 고-SoC 27.9→13.8%(p.5), 50회 유지율 85.9 ± 1.2→93.0 ± 1.3%(p.5) [인쇄].
카드 문제: 원문 내부 Fig. 1D/E, Fig. 3 행·캡션, 시험 온도 22/25°C, S3 각도축/Methods 파장, S10b 축; pan L466 전문 미대조.
남은 [미확인]: 배치 피복률·장치 접촉압, 실제 껍질 확산계수, 입계손상 집계·FE 수렴.
못 한 것: 정본 검색·파일 쓰기·영상 메타데이터/정지화면·figures.json·커밋 등 실행 작업.
comparison_vs_ours_DEM: 입내 공극과 입자간 기공의 분모, 충전 고유변형과 압밀 파괴의 구동력 분리.
남의 카드에 넣을 줄(pan2026·kim2023·kissel2026): 🔗 [Hou 2022 — 이종 guest 없는 AM 자기코팅과 벌크 충전 경로](hou2022_mechanofusion_coating_bulk_charging_pathways_ni_rich.md)
의도 대조: 일부 (벌크 경로 근거 채움 · 직접 MF ↔ MIX 실험 없음)
-->
