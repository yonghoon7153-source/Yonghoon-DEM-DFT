<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `rosner2026_sulfide_se_dry_film_electrochemical_stability`
본 카드(꼴): chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md [E]. 본문 PDF p.1–17 = e18517 (1 of 17)–(17 of 17); 통권 연속 쪽수가 아니다. SI p.1–12는 별도 PDF의 쪽수.
[인쇄] = 본문·표·캡션·그림 안 글자. [판독] = 첨부 크롭에서 눈금 사이를 보간한 근삿값(±는 읽기 폭이지 실험 표준편차가 아님). [판독 · 쪽 그림 (크롭 아님)] = PDF 쪽 그림의 판독. [카드 산술] = 표시한 식에 의한 계산. [미확인] = 받은 본문+SI에 해당 정보 없음. 저자 해석과 카드의 적용 제안은 실측값과 구분한다.
첨부로 본 크롭 24: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png, fig_8.png, fig_9.png, fig_10.png, fig_11.png, fig_S1.png, fig_S2.png, fig_S3.png, fig_S4.png, fig_S5.png, fig_S6.png, fig_S7.png, fig_S10.png, fig_S12.png, fig_S13.png, fig_S14.png, fig_S19.png, fig_S20.png.
별도 크롭으로 안 본 10: fig_S8.png, fig_S9.png(잔류 입자 EDX·F 분포: 본문 p.6, SI p.5–6); fig_S11.png(SUS 잔류물: 본문 p.9, SI p.7); fig_S15.png, fig_S16.png, fig_S17.png, fig_S18.png, fig_S21.png(파우치 표면·단면·압력·산화층·기하: 본문 p.12–15, SI p.9–11의 글·쪽 그림); tab_1.png, tab_S1.png(각각 본문 p.7, SI p.12 표의 글로 전사). SI 쪽 그림의 인쇄 글자는 따로 출처를 밝힌다.
손 크롭·다시 자른 것 없음(크롭은 실행기 몫). 파일·정본·이웃 카드 직접 열람 없음. -->

# Li₆PS₅Cl 분리막에서 같은 PTFE 함량이라도 접기를 늘리면 막은 강해지지만 저전위에서 전자전도와 Li 소모가 커진다 — 최소 섬유화·저함량 막을 쓴 Si 파우치의 1300회 후 82.1%는 1C 운전 용량이 아니라 C/50 점검 용량이다 — Rosner et al. (Advanced Functional Materials, 2026)

> slug `rosner2026_sulfide_se_dry_film_electrochemical_stability` · DOI `10.1002/adfm.202518517` · type `실험 · 황화물 건식 분리막 · PTFE 섬유화/인장 · 이온/전자전도 · Li 적정/정전위 유지 · XPS/ToF-SIMS · col-Si 전고체 파우치` · PDF `50c05736-108._Analysis_of_the_Electrochemical_Stability_of_Sulfide_Solid_Electrolyte_Dry_Films_for_Improved_Dry_Processed_Solid_State_Batteries.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Analysis of the Electrochemical Stability of Sulfide Solid Electrolyte Dry Films for Improved Dry-Processed Solid-State Batteries
> **저자 · 소속**: Maria Rosner, Sahin Cangaz, Felix Hippauf, Susanne Dörfler\*, Burak Aktekin, Thomas Meyer, Anja Henss, Thomas Abendroth, Holger Althues, Jürgen Janek, and Stefan Kaskel. Rosner·Cangaz·Hippauf·Dörfler·Abendroth·Althues·Kaskel: Department Chemical Surface and Battery Technology, Fraunhofer Institute for Material and Beam Technology (IWS), Winterbergstraße 28, 01277 Dresden, Germany. Rosner·Kaskel 겸속: Chair of Inorganic Chemistry I, TUD Dresden University of Technology, 01062 Dresden, Germany. Aktekin·Janek: Institute of Physical Chemistry and Center for Materials Research, Justus-Liebig-Universität Giessen, D-35392 Giessen, Germany. Meyer·Henss: Institute of Experimental Physics I and Center for Materials Research, Justus-Liebig-Universität Giessen, D-35392 Giessen, Germany. \*교신 susanne.doerfler@iws.fraunhofer.de. *Advanced Functional Materials* **36** (2026) e18517 · DOI `10.1002/adfm.202518517` [인쇄 p.1].
> **이웃 카드 (링크만)**: [`schmitt2026_chemomech_stability_dry_cathode_separator_sheets`](schmitt2026_chemomech_stability_dry_cathode_separator_sheets.md)
> **절대값 전이**: 안 된다 — 전도·전하량은 막 두께, PTFE의 표면 노출, 전극, 전위 이력에 종속되고 인장값은 복합막 값이다. 순수 SE 입자의 항복이나 복합 양극의 압밀 물성이 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

§8-3 분리막 PTFE 환원의 다음 근거는 **환원 피크의 존재보다, 같은 0.5 wt.% PTFE로 만든 두 막에서 접기만 달리했을 때 인장강도와 저전위 안정성이 반대 방향으로 움직인 비교**다 [인쇄 p.5–10, Fig. 3–8, Table 1; SI p.4, Fig. S6; SI p.12, Table S1].

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 공정이 바인더 양과 별도로 작용하나? | 표준막(s-DF, 2–3회 접기)과 과섬유화막(f-DF, 약 35회)은 벌크 조성이 같다. 평균 인장강도는 약 0.01 → 0.07 MPa, 미사용 표면 F 원자분율은 약 5 → 15 at.%다. | [인쇄] p.5–6, 10, Fig. 3, 4, 8F; Fig. S6 |
| 어떤 전하가 더 소모되나? | SUS에 Li를 적정한 200 h 평균은 무바인더 펠릿 / s-DF / f-DF 순서로 **42 / 200 / 1044 µAh cm⁻²**. 같은 SUS를 0.1 V vs Li⁺/Li에 유지하면 **58 / 147 / 490 µAh cm⁻²**. | [인쇄] p.8–9, Fig. 6; Table S1 |
| PTFE와 SE의 분해를 어떻게 구별하나? | f-DF의 전해질 쪽에서 –CF₂– 감소와 LiF 출현은 바인더 환원 근거다. Li₂S는 무바인더에서도 생기는 황화물 분해 신호다. f-DF에서는 전극을 떼어 낸 **막 쪽에도** Li₂S가 두드러진다. | [인쇄] p.9–10, Fig. 7, 8 |
| Si에서의 성공은 무슨 뜻인가? | 0.25 wt.%·표준 접기의 pc-DF와 기둥형 Si를 결합했다. 60 °C 복제 셀의 ICE 92.4/92.2%, 1C 100회 평균 CE 99.7%. 별도 30 °C 장기 시험의 1300회 후 **C/50** 점검 용량 82.1%; 같은 그림의 **1C** 운전점은 세로축 약 23%. | [인쇄] p.12–13, Fig. 10A,B; [판독] Fig. 10B, 20–40% 눈금 ±2%p |
| 압밀 모델에 직접 넣을 값인가? | 조립 압력과 운전 압력은 있지만 기공률–압력 곡선, 입자 항복, 탈압 복원량, 접촉 법칙은 없다. 가져올 것은 수송·계면 시험의 비교 설계다. | [인쇄] p.14–15, Fig. S10; [미확인] 본문·SI |

⛔ **분리막이 전기화학적으로 불활성이라는 논문이 아니다.** 0.1 V의 강판은 Si 자체가 아니며, 적정 전하 전부가 PTFE 환원 전하도 아니다. ‘섬유를 따라 반응이 전파된다’는 설명은 전도·표면분석·전하량을 함께 설명하는 저자 해석이지 막 전 두께에서 반응 전선을 촬영한 결과가 아니다.

## 0-1. ★ 고른 의도 대조

후보 N-108의 의도: **건식막 · 계면 — “건식 SE 막의 전기화학 안정성 (§8-3 분리막 PTFE 환원의 다음 독서)”**. 출처 꼬리: b27 · `schmitt2026_chemomech_stability_dry_cathode_separator_sheets` · L413.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| 건식 SE 막의 전기화학 안정성 | **채움** | 결정질 Li₆PS₅Cl, 90 °C 양방향 접기·롤링; 펠릿/표준막/과섬유화막을 SUS 쪽에 둔 셀에서 25 °C, 약 25 MPa 유지 중 적정 또는 정전위 시험. 조립 때의 360 MPa와 구분. 200 h 값은 Table S1의 평균. 진밀도 정규화가 아니라 전극 면적당 전하량 [인쇄 p.5, 8–9, 14–15; Fig. S10; Table S1]. |
| §8-3 분리막 PTFE 환원의 다음 독서 | **채움** | 3 wt.% PTFE + 12 wt.% CNF의 검출용 막에서 첫 환원 피크 약 1.1 V; 무 CNF·0.5 wt.%에서도 1 V 아래 비가역 피크. 0 V까지 주사한 뒤 f-DF의 전자전도도 1.3×10⁻⁴ S cm⁻¹. 시험 뒤 분리·이송한 표면 XPS에서 LiF 확인. 파우치 양면의 F 미검출은 별도 결과 [인쇄 p.3–4, 7, 10, 13–15; Fig. 2A, S1, 8E, 11B; Table 1]. |
| 가리킨 카드의 2차 인용 | **서지 대조 가능, 그 밖의 본문 대조 불가** | 제공된 L413 유래 표기는 *36 (2025) e18517*. 원문 p.1은 **36 (2026) e18517**, p.16은 **Published online: October 9, 2025** [인쇄]. L413 전문·별도 수치 인용은 제공되지 않았다. 후보표의 ‘온전’은 서지 요소의 존재이지 권 연도의 원문 일치 판정이 아니다. |

## 1. 한 줄 요약

Li⁺를 잘 통하게 얇게 만든 막이라도 전자를 막는 능력은 별개다. 취급에 필요한 만큼만 PTFE를 섬유화한 막은 과도하게 접은 동조성 막보다 약하지만 저전위에서 Li를 훨씬 덜 소모했고, 저함량 표준막을 쓴 col-Si 셀은 빠른 충방전 용량이 감소하는 동안에도 저율에서 상당한 용량을 회수했다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Maria Rosner et al.; 교신 Susanne Dörfler (전원·소속은 머리) | *Adv. Funct. Mater.* **36**, e18517 (2026), 본문 17쪽; 온라인 2025-10-09 | `10.1002/adfm.202518517` | Li₆PS₅Cl(LPSCl)·PTFE 분리막, 기둥형 Si 또는 Li 금속 음극, Ni-rich NMC 건식 양극 | 물리 시편 실험. 전기화학, 기계시험, 분리면 분석, 파우치 셀. 입자 계산 없음. |

[인쇄 p.1, 4–5, 14, 16; SI p.1] 접수 2025-07-18, 수정 2025-09-22. SI 별도 12쪽. 데이터는 교신저자에게 합리적 요청 시 제공(p.16); 개별 셀의 원시 시계열이 첨부된 것은 아니다.

## 3. 핵심 수치

### 3-1. ‘섬유화 정도’의 실험적 의미

| 시료 | 무엇을 같게/다르게 했나 | 관측 |
|---|---|---|
| SE pellet | PTFE 0%, 분말 압성형 | 전해질 자체의 환원·계면층 형성 기준. ‘0 전하’ 기준이 아님. |
| s-DF | PTFE 0.5 wt.%, 취급 가능한 표준 접기 2–3회 | 각진 SE 입자 사이로 섬유가 드물게 보이고, 표면 공동에 미섬유화 PTFE 일차 입자가 남는다. |
| f-DF | PTFE 0.5 wt.%, 접기 약 35회 | 약 1–5 µm SE 입자를 두께 <100 nm의 섬유망이 잇는다. 핀셋으로 아래를 잡아도 막이 서 있다. SE 제거 후에는 굵기가 다른 분지 섬유가 남는다. |
| pc-DF | PTFE 0.25 wt.%, 표준 접기 | 파우치용 자립막. **s-DF 대 f-DF**가 함량 고정 대조이고, **pc-DF 파우치 대 SUS/s-DF**는 전극·처리·함량이 함께 다른 비교다. |

[인쇄 p.5–6, 12–15; Fig. 3, 4, S7] Fig. 4A,B는 원래 막 표면(스케일 바 2 µm), C,D는 SE를 물에 녹여 분리한 바인더(5 µm). s-DF 분리망의 큰 덩어리는 원래 막에서 그대로 관측되지 않았다. 소수성 일차 입자가 물 처리 중 뭉쳤을 가능성이 있다(p.6). Fig. S7의 스케일 바는 1 µm. SI p.5 설명대로 높은 EDX 가속전압에서 가는 섬유 손상 가능성이 있어, EDX는 주로 남은 덩어리가 SE가 아니라 F-rich PTFE인지 확인하는 데 썼다.

**기계시험.** 평균 강도 s/f 약 **0.01/0.07 MPa** [인쇄 p.5]. Fig. S6 대표 표시 궤적 [판독, SI p.4; 가로 5% 변형률, 세로 0.02 MPa 간격, ±1%p·±0.003 MPa]: s는 약 5%에서 0.006 MPa, 10–14%에서 약 0.010 MPa로 끝난다. f는 약 8%의 산포 구간, 15%에서 약 0.06 MPa를 거쳐 25–30%에서 약 0.078–0.080 MPa에 이른다. 평균 약 7배는 **막 전체 인장강도비** [카드 산술: 0.07/0.01, p.5]; LPSCl 압축 항복비가 아니다. 유형당 다섯 시편(p.15) 중 Fig. S6 궤적이 몇 번째인지, 평균에 가장 가까운지 [미확인].

### 3-2. 이온 수송, 환원 피크, 실험실 전지 — 다른 시험을 한 축으로 합치지 않는다

- **이온 수송** [인쇄 p.4, 15, Fig. S2]: 25 °C에서 펠릿 약 400 µm, s-DF 약 120 µm. 이온전도도 **3.0/2.6 mS cm⁻¹**, 면적당 컨덕턴스 **60/220 mS cm⁻²**(펠릿/막). 두께당 성능은 약간 낮아도 얇은 막의 면적당 저항은 작다. [카드 산술] 보고한 컨덕턴스의 역수는 **16.7/4.55 Ω cm²**. [판독 Fig. S2, SI p.2] 왼축 간격 1 mS cm⁻¹에서 펠릿 막대는 약 2.9±0.05, 오른축 50 mS cm⁻² 눈금에서 두 컨덕턴스 오차막대 반폭은 각각 약 6±2; 오차막대의 통계 정의 [미확인]. 전자전도도와는 단위의 접두사부터 다르다.
- **환원을 잘 보이게 한 셀** [인쇄 p.3–4, 15, Fig. 2A]: Li | SE | (85% SE + 12% CNF + 3% PTFE) | Ni, 0.1 mV s⁻¹, OCV 약 2.3 V에서 환원 방향으로 출발, 그림의 전체 창 0–5 V vs Li⁺/Li. 첫 주사 약 1.1 V 피크는 역주사에 대응 산화 피크가 없고 둘째 주사에서도 사라진다. [판독 Fig. 2A, 1 V·0.4 mA cm⁻² 눈금, ±0.04 V·±0.04 mA cm⁻²] 첫 피크 바닥 약 −1.0 mA cm⁻²; 둘째 곡선은 0 V 부근에서 약 −0.4와 +0.29 mA cm⁻², 2–5 V에서는 거의 0. 저자는 0 V의 가역 신호를 CNF에 귀속한다. **1.1 V는 이 조성·속도의 피크**이지 무탄소 분리막의 열역학적 안정 한계가 아니다.
- **검출 증폭 없는 막** [판독 Fig. S1, SI p.2, 가로 1 V·세로 0.02 mA cm⁻², ±0.04 V·±0.001 mA cm⁻²]: Li | 0.5 wt.% PTFE 막 | steel의 두 첫 주사에서 넓은 최소가 모두 약 0.83 V이고 빨강 약 −0.018, 검정 약 −0.016 mA cm⁻². 0 V 끝 약 −0.009, 돌아오는 높은 전위 구간은 0 부근. 주사 속도는 그림 안과 본문 p.4에 **0.5 mV s⁻¹**, SI 캡션에 **0.5 V s⁻¹** [인쇄, §11]. 약한 신호를 ‘반응 없음’으로 분류할 수 없다.
- **col-Si | s-DF | NMC** [인쇄 p.3–4, Fig. 2B]: 약 200 µm 막, n/p=1.4, 2.5–4.25 V. 첫 충전 0.07, 이후 0.15 mA cm⁻²와 정전위 마무리; 방전 0.07/0.45/0.75/1.5 mA cm⁻². 첫 방전 **190**, 최고율에서 **154 mAh g_NMC⁻¹**. [판독 Fig. 2B, 40 mAh g⁻¹·0.4 V 눈금, 용량 ±3 mAh g⁻¹] 중간 방전 끝 약 178/170, 첫 점선 충전 끝 약 243, 뒤 세 충전 끝 약 212/195/187. **분말 비교는 이전 연구 [4]의 곡선**: 약 600 µm 층의 첫 방전 197 [인쇄 p.4]. Fig. S3에서 중간 두 방전 끝 약 176/168, 최고율 약 151, 첫 충전 끝 약 230 mAh g_NMC⁻¹ [판독, SI p.3, 40 눈금 ±3]. 두꺼운 층의 단기 율시험만으로 얇은 막의 장기 단락을 배제하지 못한다.
- **왜 0.1 V인가** [인쇄 p.4, Fig. S4, SI p.3]: 이전 연구 [4] 기반 3전극 첫 충전, n/p=1.3. 풀셀 4.15 V 종지에서 Si 약 0.1 V vs Li⁺/Li. [판독 Fig. S4, 절단된 세로축: 아래 0.2 V, 위 0.4 V, 가로 50 mAh g⁻¹; ±0.02/0.04 V·±4 mAh g⁻¹] 초기 Si가 급락 후 약 0.26 V까지 올라갔다가 용량 약 100에서 약 0.18–0.20 V로 내려온다. 끝 용량 약 230에서 양극 약 4.24 V; 검정 풀셀 전압은 초기 약 3.3 V에서 상승. Si 전위는 접촉면적에 의존하며 사이클 내내 0.1 V인 것이 아니다.
- **Li 금속은 다른 결과** [인쇄 p.4; SI p.4, Fig. S5]: 같은 30 µm Li, 같은 3.0 mAh cm⁻² 양극(NCM/SE/C=86.6/13/0.4), 압축 전 약 750 µm SE층, 조립 300 MPa. 대칭 충·방전 0.05–0.5 mA cm⁻²에서 분말/막 ICE **92.1/80.4%**. [판독 Fig. S5A,B, 가로 40 mAh g⁻¹, ±4 mAh g⁻¹] 방전 종점은 분말이 0.05에서 약 210, 0.1에서 198, 나머지 0.2–0.5에서 약 162–178; 막은 각각 약 178, 139, 약 90–105로 내려간다. 높은 세 전류의 분리폭이 작은 곳은 순위를 단정하지 않는다. 저자는 막 사용 시 초기 미세단락을 보고한다(p.4). 그림의 낮은 용량 자체가 단락 위치의 영상 증거는 아니다.

### 3-3. 전자 누설과 전하 소모 — 동일 조성 대조의 정량 중심

| 시료 | 초기 σₑ (S cm⁻¹) | 0 V까지 왕복 주사 뒤 σₑ (S cm⁻¹) | 0.1 V 정전위 200 h 평균 (µAh cm⁻²) | CTTA 200 h 평균 (µAh cm⁻²) |
|---|---:|---:|---:|---:|
| SE powder | 5.0×10⁻¹⁰ | 2.3×10⁻⁹ | 58 | 42 |
| s-DF | 2.5×10⁻⁹ | 5.3×10⁻⁹ | 147 | 200 |
| f-DF | 1.9×10⁻⁶ | 1.3×10⁻⁴ | 490 | 1044 |

왼쪽 두 열 [인쇄 p.7, Table 1; CA 바이어스 0.5 V vs OCV, Li를 댄 셀]; 오른쪽 두 열 [인쇄 SI p.12, Table S1; SUS 작업전극·In/InLi 대극, Fig. 6, S10]. **왼쪽의 cyclic voltammetry와 오른쪽의 CV(constant voltage)는 다른 조작이다.** ‘초기’ σₑ도 Li와 접촉하고 OCV 휴지 후 잰 값이지 금속 Li를 만나지 않은 분말의 고유 물성이 아니다.

- [카드 산술, Table 1] 주사 후/전 비는 펠릿 2.3×10⁻⁹/(5.0×10⁻¹⁰)=4.6, s 약 2.1, f 약 68. 주사 후 f/s는 1.3×10⁻⁴/(5.3×10⁻⁹) ≈ **2.45×10⁴**. f는 주사 전에도 s의 약 760배. 단순히 ‘PTFE가 전도성 첨가제’라는 뜻이 아니다.
- [판독 Fig. 5A,B, p.7] A의 가로 0.1 V 간격, 세로 1–10–100 MΩ **로그 보간**(약 ±10%): 바이어스 0.1/0.2/0.3/0.4/0.5 V에서 s-DF 초기 저항 약 5.8/9.5/13/15/16 MΩ, 주사 뒤 약 1.3/3.0/4.7/6.3/7.6 MΩ. B의 시간 5 h, 전위 0.5 V 간격(±0.4 h, ±0.05 V): OCV 약 2.05→1.84 V, 첫 CA 계단 끝 약 2.34 V, 약 18.4 h에 주사의 최저 0 V [인쇄 p.7], OCV 부근으로 복귀한 뒤 같은 방향 계단을 반복한다. A의 0.5 V는 B의 최저전위가 아니다.
- **CTTA**(coulometric titration time analysis): SUS에 소량의 Li를 석출하고 전류를 끈다. Li가 남아 있으면 전위가 Li 금속 부근에 머물고, 부반응으로 소비되면 상승하므로 다음 적정을 건다. 펠릿 대조에서 누적 전하가 대략 √시간에 선형; 평면 계면·argyrodite 완전 분해를 가정한 저자의 SEI 두께 추산은 200 h 약 380 nm [인쇄 p.8]. 현미경으로 잰 f-DF 침투 깊이가 아니다.
- [판독 Fig. 6A,B, p.8; x는 √t 배치의 50/100/150/200 h 표시점, y는 100 µAh cm⁻² 간격, ±8–15 µAh cm⁻²] A 약 50 h에 분말/s/f가 약 15–20/120–130/500; f는 얼마 뒤 상단 밖, 200 h 끝값을 이 패널에서 읽을 수 없다. 200 h 표시 곡선에서 분말 약 46, s 약 168. B 약 50 h에는 약 25/75/430, 100 h에는 약 40/90/470, 200 h에는 약 64/117/485. f는 B에서는 일찍 평탄해지지만 A에서는 관측 범위를 넘어선다. **위 표의 평균과 이 곡선 끝점을 바꿔 쓰지 않는다.** 어느 반복을 그렸는지는 명시되지 않았다.
- [인쇄 SI p.6, Fig. S10] 펠릿의 Li 적정 사이 휴지 시간이 길어진다. [판독 Fig. S10, 가로 주패널 100 h·삽도 2 h, 세로 주패널 1 V·삽도 0.05 V, ±5 h·±0.05 V, 삽도 ±0.01 V] 초기 삽도는 0 V 주변에서 약 +0.05~+0.06 V에 이르는 반복 펄스, 주패널 약 100 h에서 펄스 바닥 약 −0.4 V, 약 400 h에서는 약 −0.5 V; 마지막 두 펄스 간격 약 50 h. **바닥의 음전위는 통전 시 과전위**, ‘CTTA 내내 고정한 전위’가 아니다.
- [카드 산술, Table S1] f/s 누적 전하비는 CTTA **1044/200=5.22**, 정전위 **490/147=3.33**. 무바인더를 빼면 CTTA 초과분 s/f=158/1002 µAh cm⁻². 이 차에도 **분해된 바인더 주변에서 추가로 생긴 SEI**의 전하가 들어갈 수 있다. p.8의 ‘약 5%/약 25%’ [인쇄]는 **가정한** 4 mAh cm⁻² 양극 용량에 대한 s/f의 200 h 총 CTTA 전하 환산이다(200/4000, 1044/4000). 파우치에서 직접 계량한 Li 재고 손실률이 아니다.

### 3-4. 계면의 어느 면을 보았나 — XPS와 ToF-SIMS의 역할

[인쇄 p.9–12, Fig. 7–9] 미사용 기준은 압성형 펠릿 표면. 처리 뒤에는 SUS를 떼어낸 **SUS-side와 SE-side가 원래 같은 계면의 서로 다른 파단면**이다. XPS는 두 면, 제시된 ToF-SIMS는 기준과 직접 비교 가능한 **펠릿 쪽만**이다.

| 증거 | 직접 관측 | 해석의 범위 |
|---|---|---|
| Fig. 8A–C, S 2p [인쇄 p.9–10; 판독 p.10, 가로 2 eV 간격 ±0.2 eV] | 기준 3종에 P–Sₙ–P/PS₄³⁻ 관련 약 163/161 eV; 약 160 eV Li₂S 성분은 작다. 펠릿(A), s(B)는 CTTA·정전위 모두 SUS 쪽의 약 160 eV 성분이 지배적이고 SE 쪽은 기준에 가깝다. f(C)는 SUS 쪽 변화와 함께 **두 처리 모두 SE 쪽** 약 160 eV 어깨도 자란다. | 미사용 PTFE와 SE의 단순 혼합만으로 큰 황 화학상태 변화는 보이지 않는다. 시험 뒤에는 Li₂S-rich SEI가 주로 금속에 붙고 f에서는 SE 안쪽까지 반응했다는 해석. 정규화 S 2p 피크 높이로 두께를 재지는 않았다. |
| Fig. 8D–F, F 1s·원소비 [인쇄 p.10; 판독 Fig. 8, 3 eV·10 at.% 눈금, ±0.3 eV·±2 at.%p] | –CF₂– 약 690 eV. D(s)는 기준 피크가 작고 처리 뒤 더 약함. E(f)는 기준 피크가 크고 SE-side에는 약 685 eV LiF 성분; CTTA에서 LiF/–CF₂– 상대비가 더 크고 약 688 eV에 추가 신호. F 막대는 기준 분말 거의 0, s 약 5, f 약 15 at.%; 처리 후 f의 SUS 양면 조건은 각각 수 at.% 이하, SE-side도 대략 3–6 at.%로 기준보다 낮다. | 미사용 막의 **표면** F 차이는 벌크 PTFE 증가가 아니라 노출 차이. 688 eV는 부분 환원 **가능성**. Li-rich·F-deficient 피막이 원래 바인더 신호를 가릴 수 있다. |
| Fig. S12a–e [판독 SI p.7, 정규화·오프셋, 가로 대눈금 각각 약 1/2/3/2/2 eV, 위치 ±0.3–0.5 eV] | a: 기준·SE 쪽 P 2p 약 131.5–133 eV의 봉우리, SUS 쪽은 약하고 잡음이 큼. b: 약 198–200 eV 이중 구조가 기준·SE 쪽에 남음. c: 공통 C 1s 약 285, 작은 어깨 약 289, f 기준 약 292 eV 부근 약한 성분. d: O 1s 약 531–532 eV에 넓은 봉우리. e: 약 55 eV LPSCl 쪽에서 SUS 쪽은 약 54 eV Li₂S/Li₂O 표시 쪽으로 무게가 이동. | P 결핍은 S 2p 결과를 보강한다. 저자는 LiCl과 LPSCl의 Cl 결합에너지가 가까워 b로 양자를 분리하지 않는다(p.9). 세로 절대 눈금이 없어 시편 간 절대 피크량을 복원할 수 없다. |
| Fig. 9A,B, 기준 [판독 p.11, F⁻ m/z 18.99–19.01, 세로 0.2 간격, 그림의 ×10⁵ 척도에서 ±0.03; F₂⁻ ±0.01] | 100×100 µm² 지도에서 s는 국소 최대·최소, f는 밝은 범위가 넓다. F⁻ 높이 분말/s/f 약 0.09/0.50/1.43; m/z 약 38의 F₂⁻는 거의 바닥/약 0.02/약 0.12. | 같은 측정 조건·비슷한 매트릭스에서 수율의 **상대 비교**. F⁻ 지도 자체는 LiF 화학상 지도나 섬유의 3D 연결도 지도가 아니다. |
| Fig. 9C,D, 처리 뒤 [판독 p.11, 같은 척도 ±0.03; F₂⁻ 삽도 0.01 눈금 ±0.003] | C: 정전위 후 f의 F⁻ 약 0.50, s 약 0.24; F₂⁻ 각각 약 0.023/0.009. D: s 기준/CTTA/정전위 F⁻ 약 0.50/0.33/0.24, F₂⁻ 약 0.023/0.016/0.009. | s의 두 처리는 모두 기준보다 낮다. ‘비슷한 감소 방향’은 ‘같은 신호 높이’나 ‘같은 전하량’이 아니다. |
| Fig. S13, S14 [판독 SI p.8] | S13 색축 0–50, 10 간격(±5): 분말은 대부분 낮은 강도, s는 y 약 20–25 µm 띠에 약 40–50의 밝은 점, f는 중간~높은 강도가 더 넓게 분포. S14의 CF⁻(m/z 약 31)/LiO₂⁻(약 39) 피크: 기준 분말은 모두 작고 s 약 0.3/2.6, f 약 0.9/6.6; 정전위 뒤 s 약 0.13/1.0, f 약 0.3/2.6; s-CTTA 약 0.17/1.4(×10³ 표시 척도, 주축 2 간격 ±0.2, CF⁻ 삽도 ±0.04). | 다른 파편에서도 기준 f > s, 처리 후 감소. LiO₂⁻ 파편 강도를 그 이름의 독립 벌크 상 분율로 환산하지 않는다. |
| Fig. S20 [인쇄 SI p.11; 판독 같은 그림] | 0.1 V, 200 h s-DF의 5개 위치. F⁻ 최대 약 (2.0–3.1)×10⁴ cps(1×10⁴ 눈금, ±0.1×10⁴). 확대 CF⁻ 약 (0.10–0.18), F₂⁻ 약 (0.7–1.2), LiO₂⁻ 약 (0.7–1.2)×10³ cps(삽도 간격 각각 0.2/1/1, ±0.03/0.1/0.1). 각 주봉 위치는 다섯 색에서 거의 겹친다. | 위치별 세기 산포는 있다. 다섯 spot은 서로 다른 셀 다섯 개가 아니다. |

**반응 사슬의 증거 수준.** (관측) 동일 함량에서 f의 섬유가 조밀하고 표면 F가 많으며, 처리 후 LiF·Li₂S·σₑ·누적 전하가 함께 커진다. (저자 해석, p.7–10) PTFE 탈불소화 → LiF와 전도성 탄소 잔류 → LPSCl의 이온 경로에 전자 경로가 더해짐 → 섬유를 따라 반응 가능 면적이 커져 SE 분해가 계속됨. (한계) 이 시료에서 탄소의 sp² 분율, 섬유 한 가닥의 전도도, 막 두께 방향의 반응 속도를 따로 결정하지 않았다. p.7의 반대 면 흑변은 **Lee et al. [27]의 5 wt.%** 선례이지 여기의 0.5 wt.% f-DF 사진이 아니다.

### 3-5. 파우치 — 형성 효율·운전 용량·저율 점검 용량을 분리

| 항목 | 조건과 결과 |
|---|---|
| 설계 | col-Si 약 2.8, NMC 약 2.3 mAh cm⁻², n/p 약 1.2. pc-DF **160 µm**, 0.25 wt.% PTFE·최소 접기; 양극막 약 100 µm·0.3 wt.% PTFE. 조립 등방압 360 MPa. 30 µm급 분리막은 목표 예이지 이 파우치 막의 두께가 아니다 [인쇄 p.4, 12–15]. |
| 형성·고온 시험 | 60 °C, 스택 5 MPa, 2.0–4.15 V. 첫 형성 0.07 mA cm⁻², 복제 셀 ICE **92.4%, 92.2%**. 초기 C/40–3C 율시험의 고율 방전 **144 mAh g_NMC⁻¹**, 이후 1C 100회 평균 CE **99.7%** [인쇄 p.12–13, Fig. 10A]. [판독 Fig. 10A, 50 mAh g⁻¹·50회 눈금, ±4 mAh g⁻¹·±2회] 두 셀 모두 초기 저율 약 210, 율시험 뒤 1C 진입 약 165, 약 100회에 140–145, 도시 끝 약 133–136 mAh g⁻¹. CE가 1에 가깝다는 말은 방전용량이 일정하다는 말이 아니다. |
| 장기 시험 | Fig. 10B 표기 **30 °C·5 MPa·2.0–4.15 V·대칭 1C**, 100회마다 C/50 점검. **1300회 뒤 82.1%는 점검 곡선** [인쇄 p.12–13]. [판독 Fig. 10B, 200회·20%p 눈금, ±2%p] 저율 점검은 초반 100 → 약 100회에 94 → 약 600회에 90 → 끝 82.1% [끝값 인쇄]. 같은 세로축에서 연속 1C 운전점은 초기 율시험 후 약 70 → 약 500회에 48 → 약 1000회에 32 → 끝 약 23%. ‘초기 1C 용량 대비 23%’라는 별도 정규화는 아니다. |
| 슬러리 분리막 대조 | 30 °C·5 MPa·1C(3 mA cm⁻²), 2.0–4.15 V [인쇄 Fig. S19, SI p.10]. [판독, 200회·40 mAh g⁻¹ 눈금, ±4 mAh g⁻¹] 건식/슬러리 연속 운전은 초기에 약 140/75, 슬러리가 약 150–200회에 110 내외로 상승, 약 400회에 두 곡선이 105–110 부근에서 교차, 1000회 부근 약 65–70/82–85. 위로 떨어져 있는 저율 점들은 말기에 약 175/150. 저자의 결론은 공통 전극·계면 과정도 용량 감소에 중요할 수 있다는 것(p.13); 두 곡선이 같거나 PTFE 기여가 0이라는 뜻은 아니다. |
| 장기 구조·화학 | Fig. 10C–E(5 µm 바)에서 초기 미세 기둥, 1회 후 갈라진 군집, 1300회 후 거칠고 불규칙한 기둥 군집. Fig. 11A: Si 기준은 S 신호가 거의 없고, SE-side는 161–163 eV LPSCl 성분이 강하며 Si-side는 약 160 eV Li₂S가 뚜렷하다 [판독 p.13, 가로 2 eV 간격 ±0.2 eV]. Fig. 11B: s-DF 기준 약 690 eV 피크, 실제 파우치 양쪽에는 약 690와 685 eV에서 식별되는 PTFE·LiF 피크가 없다 [인쇄 p.13–14; 판독 3 eV 간격 ±0.3 eV]. 낮은 PTFE 함량, 성긴 표면 섬유, SEI에 의한 차폐가 검출을 제한한다. |

저자는 col-Si의 주로 길이 방향인 팽창, SE와 접하는 외표면, Cu와의 부착, 비교적 얇은 자연 SiOₓ(약 10 nm, p.13)를 유리한 조건으로 든다. **Si가 Li보다 약 0.1 V 높아서 전부 해결된다는 설명은 지지하지 않는다.** SUS에서 두 전위의 분해 생성물 차이는 작지만 실제 Li·Si 풀셀 성능 차이는 크다. 전위, 전극 역학, 섬유 접촉, 함량 각각의 독립 기여율을 수치로 분리한 실험은 아니다.

## 4. ★ 방법

### 4-1. 제조·장치·하중 경계

- **분리막** [인쇄 p.5, 14]: NEI Corporation 결정질 Li₆PS₅Cl, 유화중합 PTFE 미분말(공급 분말 입도 300–700 µm, 연화점 320–330 °C, 분자량 10⁷–10⁸ g mol⁻¹). 90 °C 가열 막자사발에서 혼합·전단 1 min 후 flake를 펴고 접어 핫플레이트에서 매번 90° 회전하고 다시 민다. “As biaxial fibrillation is beneficial to obtain a dispersed fiber network, the film was rotated each time by 90° between folding and rolling out.” (p.5) 공급분말 크기, SEM의 서브마이크론 PTFE 일차 입자, 섬유 두께는 서로 다른 길이다. 준비 환경 Ar, H₂O·O₂ 각각 <0.1 ppm. 롤 지름·간극 이력·속도·선하중은 주지 않는다.
- **전극** [인쇄 p.4, 14–15]: 자력 스퍼터링으로 거친 Cu(18 µm) 위에 col-Si를 성장시켜 음극 바인더를 쓰지 않는다. 실험실 Si 기둥 약 7 µm, Si 담지량 약 1.3 mg cm⁻², 파우치용 약 1.0 mg cm⁻²(용량 표기 차이 §11). 양극은 Ni-rich NMC에 Li₂O–ZrO₂(LZO) 코팅. 2-propanol/lithium methoxide/zirconium(IV)tetrapropoxide 200:2:1 몰비, 1 h 교반, 50 °C 감압 증발, 공기 중 350 °C 1 h. 복합분말 수동 혼합 30 min, PTFE 0.3 wt.% 첨가, 가열 혼합·롤링. p.14의 성분 나열은 NMC, conductive carbon additive, Li₆PS₅Cl 뒤에 질량비 **63:35:2**를 적는다. 이를 임의로 순서를 바꾼 배합표로 쓰지 않는다. Fig. S5의 Li 셀 양극 배합은 따로 명시돼 있다.
- **적정·정전위용 반쪽전지** [인쇄 p.8, 14–15, Fig. 6A, S10]: In/InLi | 분말 SE(약 400 µm 완충층) | 시험막 | SUS. 분말만 쓰는 대조도 있다. 완충층은 시험막이 In/InLi와 직접 반응하는 것을 피한다. SUS 444 원판 두께 10 µm·지름 13 mm; 분말만 150 mg 또는 지름 13 mm 막과 위 분말을 합쳐 약 150 mg. SUS/SE를 360 MPa, 30 s로 먼저 누르고 In(100 µm, 지름 13 mm), Li(30 µm, 지름 11 mm)를 얹어 55 MPa, 30 s; In/Li 비 3.4±0.3. 바깥 강철 케이스를 3.5 N m로 조여 약 25 MPa, 이후 5 h 재조임. 시편 지름은 알려져 있으나 금형 내경·충전 높이·벽 마찰값은 없다.
- **실험실 풀셀·파우치** [인쇄 p.14–15; SI p.11 쪽 그림의 Fig. S21 내 글자]: 지름 13 mm Si/200 µm s-DF/NMC를 360 MPa로 누르고 약 25 MPa에서 실험실 운전. 파우치는 거친 Cu/col-Si/pc-DF/건식 양극/프라이머 처리 Al(12 µm)을 봉지에 밀봉 후 등방압 360 MPa. SI 도식 XS format **24×24 mm**는 포맷 표기이며 유효 반응 면적 실측값과 동일하다고 가정하지 않는다. Fig. 10의 스택 운전 압력과 방법절의 별도 기재는 §11.
- **인장·현미경** [인쇄 p.15; Fig. 4, S6, S7]: 2.5 kN Zwicki(ZwickRöll), 300 mm min⁻¹, I형 외형 7 cm×1 cm, 두께 250 µm, 유형당 5개. 관측은 JSM-6060 SEM/EDX, IB-19520CCP로 단면 준비 후 SEM, JEM-2100 TEM 200 kV. 인장 시편·EIS용 막·실험실 셀·파우치 막 두께를 하나의 값으로 합치지 않는다.

### 4-2. 전기화학 측정과 분석 절차

1. **이온 수송**: carbon-primered Al | 펠릿 또는 막 | carbon-primered Al 대칭셀, VSP-300, 25 °C, 진폭 10 mV, 0.1 Hz–1 MHz, EC-Lab [인쇄 p.15]. 이 EIS 시편의 독립 스택압 [미확인].
2. **전자 수송**: Li와 금속 전극 사이에서 OCV 휴지 후 0.1–0.5 V의 0.1 V 간격 **OCV 기준 바이어스**, 단계당 90 min 전류의 끝값으로 저항을 평가. OCV ↔ 0 V vs Li⁺/Li의 0.5 mV s⁻¹ 주사 뒤 CA 반복 [인쇄 p.7, 15, Fig. 5]. 그림과 방법절의 금속 명칭은 §11. 반응 피크를 강조한 Ni/CNF 셀(Fig. 2A)과 분리한다.
3. **CTTA·정전위**: 25 °C, 5 h 휴지 뒤 10 µA로 **단계당 1 µAh**를 석출, 전위를 열어 두고 소진 시 재적정, 방법절에 약 300 h 반복 [인쇄 p.8, 15]. 한 통전은 [카드 산술] 1 µAh/10 µA=0.1 h=6 min. ‘1 µAh cm⁻²면 Li 약 5 nm’는 면적 정규화한 환산 예(p.8)이며 펄스 한 번이 항상 그 두께라는 뜻은 아니다. 정전위 실험은 같은 스택의 SUS를 −0.52 V vs In/InLi, 즉 +0.1 V vs Li⁺/Li에 유지. Fig. S20은 **200 h** 처리로 명시, p.14의 장시간 비교 문장은 CV **300 h**, Table S1은 두 시험 모두 **200 h 시점** 평균이다.
4. **표면분석** [인쇄 p.9–11, 15]: Ar에서 셀을 열고 이중 밀봉하여 이송, 두 파단면을 보존. XPS 기준 펠릿도 360 MPa로 압성형. Versa Probe IV, 빔 지름 200 µm, 50 W, 15 kV, Al-Kα(원문 표기 1487.6 eV), dual-beam 전하보상, C 1s 284.8 eV 기준. 세정·스퍼터 없이 Casa XPS, Shirley 배경, GL30 피팅. ToF-SIMS M6, LEICA EM VCT500 Ar 이송, 분석실 <2.7×10⁻⁹ mbar, 음이온 모드, Bi₃⁺ 30 kV, 0.252 pA, 주기 100 µs, 100×100 µm²/128×128 pixels, random acquisition, dose 한도 1×10¹² cm⁻², 시료당 5점, SurfaceLab 7.3. 분석 깊이는 XPS 대략 <10 nm, ToF-SIMS 약 1 nm(p.10). 해체 **후** 표면이지 가압 중 원위치 분석이 아니다.

### 4-3. 이 묶음의 네 질문 (i)–(iv)

| 질문 | 원문과 경계 |
|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 직접 말했나? | **아니오. 인용할 DEM 한계 문장 없음.** 이 연구의 대상은 “Different solid electrolyte dry films (SE DF) were prepared by varying the preparation procedure and subsequently characterized with respect to their binder structure.” (p.2)이다. |
| (ii) 입자 소성·큰 변형의 계산 난점, 우회·비용은? | 소성 계산이나 접촉 법칙을 쓰지 않았다. 구분할 실험 설계는 “To differentiate between the mechanical and electrochemical effects of Li and Si anodes, an anode-free setup was chosen using a stainless steel counter electrode, which was polarized to different anode potentials.” (p.7)이다. **전극 전위를 실험적으로 분리한 것**이지 입자 형상 계산 우회가 아니다. 격자·요소·계산 입자·시간·맞춘 기계 물성 없음. |
| (iii) 2D/3D와 전이? | 실제 입체 셀, SEM 단면·표면, 2D 이온 지도. “On the anode side, the col-Si provides a 2D interface with the SE-layer, as reported by Cangaz et al.” (p.13) 여기서 2D는 복합입자 음극의 내부 3D 접면과 대비되는 **접면 기하**. 2D 압밀 계산도 3D로 옮기는 규칙도 없다. |
| (iv) 탈압 거동? | “Current collectors (stainless steel) were removed from the solid electrolyte pellet carefully” (p.15)는 표면분석 시편 준비다. 조립 가압, 낮은 스택압에서 운전, 해체 후 관찰을 구분했지만 되돌아오는 높이·기공·압력–변위 이력은 측정하지 않았다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | 공정 → SUS에서 Li 적정/0.1 V 유지 → 표면분석 → 파우치 | 전위 대조와 전극 소재 대조 분리 |
| Fig. 2 · `fig_2.png` | 증폭용 막의 첫 환원 피크와 col-Si 실험실 셀 방전율 | 반응 검출과 사용 가능성의 다른 기준 |
| Fig. 3 · `fig_3.png` | 펠릿·pc·s·f의 배합, 접기, 핀셋 사진 | 함량 고정 대조쌍 선정 |
| Fig. 4 · `fig_4.png` | 원래 표면 A,B와 SE를 제거한 바인더 C,D | 분리망 응집을 원래 조직과 구분 |
| Fig. 5 · `fig_5.png` | CA 저항과 OCV/CA/주사/CA 이력 | 바이어스와 환원 종지전위 구분 |
| Fig. 6 · `fig_6.png` | √시간 축의 누적 전하와 이중층 셀 | 무바인더 배경 및 평균표와 대조 |
| Fig. 7 · `fig_7.png` | 시험 시료·처리·분리면의 대응 | XPS의 양면, ToF-SIMS의 제시 면 특정 |
| Fig. 8 · `fig_8.png` | S 2p·F 1s·표면 원자분율 | LPSCl 환원과 PTFE 환원 지표 분리 |
| Fig. 9 · `fig_9.png` | 기준 F⁻ 지도와 처리 전후 파편 스펙트럼 | 같은 함량에서 다른 노출 확인 |
| Fig. 10 · `fig_10.png` | 고온 복제 셀, 장기 1C/점검, Si 단면 | ICE·CE·점검 유지율의 분모와 온도 |
| Fig. 11 · `fig_11.png` | 파우치 Si쪽/SE쪽과 미사용 기준 XPS | F 미검출 해석 한계 |
| Fig. S1 · `fig_S1.png` | 무 CNF 표준막 두 개의 첫 주사 | 검출용 CNF가 없어도 나타나는 환원 |
| Fig. S2 · `fig_S2.png` | 이온전도도와 면적당 컨덕턴스 이중축 | 재료·두께 효과 구별 |
| Fig. S3 · `fig_S3.png` | 이전 연구의 분말 기준 Si 풀셀 | 동시 제조 대조가 아님을 명시 |
| Fig. S4 · `fig_S4.png` | 이전 3전극 시험의 Si·양극·셀 전위 | 0.1 V 모사의 근거·범위 |
| Fig. S5 · `fig_S5.png` | 같은 Li·양극으로 분말/막 비교 | 금속 Li에 대한 별도 경고 |
| Fig. S6 · `fig_S6.png` | 인장 응력–변형률 | 강도 최대화와 환원 억제의 상충 |
| Fig. S7 · `fig_S7.png` | 잔류 구형 일차 입자와 분지 섬유 | 섬유화가 전부/전무가 아님 |
| Fig. S10 · `fig_S10.png` | 단계별 가압과 펠릿 CTTA 펄스열 | 성형압·운전압·OCV 구분 |
| Fig. S12 · `fig_S12.png` | P·Cl·C·O·Li 정규화 XPS | P 부족 및 Cl 화학상 분리 한계 |
| Fig. S13 · `fig_S13.png` | 정전위 처리 뒤 F⁻ 지도 | 국소 밝은 점과 넓은 노출 구별 |
| Fig. S14 · `fig_S14.png` | CF⁻·LiO₂⁻ 스펙트럼 | 단일 파편에만 기대지 않는 경향 확인 |
| Fig. S19 · `fig_S19.png` | 건식/슬러리 분리막 파우치 장기 대조 | 분리막 하나로 용량 감소 전부를 설명하지 않기 |
| Fig. S20 · `fig_S20.png` | s-DF 한 시료 다섯 spot의 파편 세기 | 공간 반복과 셀 반복 구분 |

## 6. Post-processing ★

- **측정에서 σ까지:** CA 마지막 전류로 바이어스/전류의 저항을 정한다(p.15). [카드 산술·정의] 두께 \(L\), 면적 \(A\)이면 \(\sigma=L/(RA)\), 면적당 컨덕턴스 \(G_A=1/(RA)=\sigma/L\). 비교할 때는 이온/전자, 전위 이력, 두께를 함께 보존한다. 바이어스에 따라 저항이 달라지는 Fig. 5에서 서로 다른 바이어스의 값을 섞지 않는다.
- **전하 적산:** CTTA는 완료한 펄스 수×단계 전하를 면적으로 나눈 양, 정전위는 전류의 시간 적분을 면적으로 나눈 양이다(p.8, 15). **곡선 모양은 Fig. 6, 200 h 평균은 Table S1.** f-DF CTTA 선이 축 밖에 나갔다고 최대값을 세로축 끝으로 자르지 않는다. 전도성 분해물이 생기면 Li 석출이 SUS 표면에만 국한되지 않을 수 있다(p.9).
- **표면 정량:** S 2p는 정규화 피팅 성분을 같은 패널 안에서, F 1s는 비정규화한 기준/잔류 –CF₂–/LiF를 같은 분리면 조건에서 읽는다. F⁻/F₂⁻는 SIMS 파편 수율; XPS at.%나 벌크 wt.%로 바꾸지 않는다. SEM은 원래 표면/SE 제거망/순환 후 단면을 구분한다. 조사 면적·정보 깊이와 시편 거칠기가 다르므로 ‘표면 F 3배’를 ‘반응 면적 정확히 3배’로 치환하지 않는다.
- **셀 성능:** ICE는 첫 충·방전 효율, CE는 해당 사이클 효율, 점검 용량은 느린 전류로 다시 꺼낸 용량이다. 온도·율·점검 시점·분모를 분리해 보고한다. 저자의 과전압 증가 설명과 분극이 어느 전극에서 발생했는지 정량 분해하는 일은 별개다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 위치 · 조건 |
|---|---|
| 성형과 운전 | 반쪽전지 SE 360 MPa → In/Li 추가 55 MPa → 약 25 MPa 유지 [인쇄 p.14–15, Fig. S10]. Fig. 10 파우치는 조립 360 MPa와 시험 5 MPa를 구별 [인쇄 p.12–15]. |
| 수송 관측량 | 25 °C, s-DF 약 120 µm의 σᵢ 2.6 mS cm⁻¹, 면적당 220 mS cm⁻² [인쇄 p.4, Fig. S2]. 저전위 전후 σₑ는 별도 CA [인쇄 Table 1]. |
| 계면·취급성 | 같은 0.5 wt.%에서 s/f 평균 인장강도 약 0.01/0.07 MPa, 표면 F 약 5/15 at.%, CTTA 200 h 평균 200/1044 µAh cm⁻² [인쇄 p.5, 8, 10; Table S1]. |
| 부재 | 기공–압력, 탈압률, Heckel, 입자 형상 진화장, 힘 사슬, 계산 접촉망 없음. 기계·수송 비교표에는 실험의 정의와 조건만 남긴다. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 결과 전에 정해 둘 대조 항목 | 적용 한계 |
|---|---|---|
| 단계 0 · 결과 전 대조 항목 | 기공 연산자 자체는 없지만, **제조압/운전압/해체 후 관찰**을 각기 다른 상태로 저장하는 규칙을 가져온다(Fig. 7, S10). 수송은 두께와 정규화, 전하는 무바인더 대조를 먼저 정한다. | 나중에 유리한 율의 용량이나 유리한 면의 신호를 골라서는 안 된다. |
| 단계 7 · 후보 D0 (간접) | 구조에서 수송을 읽을 때 SE의 이온 통로와 **열화 후 생길 수 있는** 전자 누설 통로를 구별한다. 형상·피복 지표는 총 PTFE 질량과 음극에 노출된 PTFE를 구분한다(Fig. 4, 8–9; Table 1). | 접촉망 수송·퍼콜레이션은 DEM 쪽 질문이지만 이 논문은 망을 계산하지 않는다. 초기 PTFE 접촉을 곧 전도성 접촉으로 놓을 증거도 없다. |
| 흐름 밖: 건식 분리막의 취급성과 계면 열화 | 같은 함량의 s/f를 쌍으로 두고 인장–표면 F–200 h 전하의 순서를 함께 본다. 슬러리/건식과 Li/Si 시험은 별도 층위로 보존한다. | 양극 AM–SE 접촉이나 단입자 강도에 전이하지 않는다. |
| 랩 기준·분업 | **우리 기준([B], 문헌값 아님)**: 순수 SE 300 MPa 기공률 10–13%, LPSCl 진밀도 1.64 g cm⁻³는 고정. DEM 18배 연화, \(E_\mathrm{eff}=1.35\) GPa, Heckel \(P_y=138\) MPa; MPM \(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\). 이 논문에는 이들과 조건·정의가 맞는 측정이 없다. | DEM 유효 연화는 재배열·입계 미끄럼·미세파괴를 묶은 값이지 물성이 아니다. DEM의 충전/Furnas dip·힘 사슬·파괴와 MPM의 부피보존 소성 형상·변형률·응력장은 모두 미측정. 양쪽 공통인 기공·Heckel도 없음. 각 모델은 각자 실험에만 맞춘다. 모델 간 일치는 교차검증, 차이는 모델 한계의 정량이다. |
| **직접 근거 없음** | 단계 1·2·3·4·5·6; 후보 A′-0·A·A′·B·C·C′·M0; U0·U1·U2·U3·U4·U5·U6; R1·R2·R3·R4·R5·R6·R7 | 실제 복합 양극을 눌러 조립했어도 AM 하중 몫, 다물체 미끄럼/분리, SE 입계 기억·소성, 탈압 복원, AM 파괴, 모델 식별성·해상도를 측정하거나 계산하지 않았다. |

## 9. 적용 인사이트

1. **조성만 같은 표준막 하나로 계면 수명을 대표시키지 않는다.** 같은 함량에서 최소 접기와 과접기를 나누고, 인장·시험 전 표면 F·시험 후 누적 전하를 같은 시료 계열에 대응시킨다. 강도 이득이 전자 차단 손실을 동반할 수 있음을 검출하는 설계다(Fig. 3, 4, 8; Table S1).
2. **금속 Li가 있는 시간과 Si 전위에 머문 시간을 구분한다.** 무바인더/표준/과접기 × 적정/정전위의 대조표를 먼저 정한다. CTTA가 주는 것은 총 Li 소모, LiF가 주는 것은 바인더 환원의 화학적 증거다. 둘을 동일한 양으로 간주하지 않는다(Fig. 6–8).
3. **해체할 때 마주 보던 두 면을 짝지어 남긴다.** 같은 S 2p라도 SUS 쪽만 보면 모든 막의 Li₂S가 강해 보이고, 막 쪽을 봐야 과접기 시료의 차이가 드러난다. F 미검출은 낮은 함량과 피막 차폐 가능성을 함께 기록한다(Fig. 7, 8, 11).
4. **파우치 수명 지표를 두 줄로 고정한다.** 운전율에서 얻은 용량과 저율 점검 용량을 같은 축에 다른 표식으로 보고하고, 온도가 다른 ICE를 가져와 붙이지 않는다. Fig. 10B의 두 궤적은 같은 ‘1300회 수명’이 서로 다른 물음을 답한다는 예다.

## 10. 인용 가능 문장

아래는 원문의 문장 또는 연속 구절이다. **측정·설계**, **저자의 귀속**, **제한**을 구분해 인용한다.

| 용도 | 영어 원문 | 위치 |
|---|---|---|
| 설계 | “Shearing the mixture leads to a successive fibrillation of PTFE particles, and these fibers form a binder network that holds the SE particles in place and allows the processing of SE as a film.” | p.3 |
| 검출 조건 | “The magnitude of the PTFE reduction peak is partially related to the sample composition” | p.4 |
| 검출 해석 | “The presence of the CNF results in the reversible peak observed at 0 V versus Li⁺/Li.” | p.4 |
| 압력 한계 | “In cell setups with a uniaxial compression step during assembly, thick SE pellets are beneficial, as thin layers can be affected strongly by any pressure inhomogeneity.” | p.4 |
| 율시험 한계 | “Thick separators usually conceal any occurring degradation reactions, and the effects of potential dendrite formation emerge delayed.” | p.4 |
| 대조 공정 | “For the manual fabrication, the number of calender loops is equivalent to the number of times the film was folded and rolled out.” | p.5 |
| 파우치 설계 | “For long-term testing of DFs in pouch cells, a PTFE content of 0.25 wt.% was chosen (pc-DF).” | p.5 |
| 시편 준비의 한계 | “such agglomerates of non-fibrillated PTFE particles were only detected in the isolated PTFE network and not in the actual s-DF” | p.5–6 |
| 관측→해석 | “The electron microscopy results provide evidence that the extensive folding of the f-DF leads to a high degree of fibrillation, while in the s-DF a large proportion of PTFE remains as non-fibrillated particles in the film.” | p.6 |
| 소모 해석 | “The marked difference between s-DF and f-DF during CTTA testing can be attributed to the difference in PTFE fibrillation between the two films (as they have the same composition).” | p.8 |
| 전위 모사 한계 | “It should be noted that while such CV measurements are useful to study the isolated influence of electrode potential, they cannot capture the full complexity of redox reactivity between actual silicon anodes and the SE.” | p.8 |
| 적정 위치 한계 | “the Li plating is not necessarily limited to the SUS/SE interface during the testing if electronically conductive decomposition products are formed.” | p.9 |
| 분리면 | “The presence of the strong Li₂S peaks and P-deficiency at the SUS-side indicates that the SEI preferentially adheres to the SUS-side, while the SE-side signals are similar to the reference.” | p.9 |
| XPS 직접 근거 | “For f-DF, LiF signals (Figure 8E) are visible on the SE-side after electrochemical testing, while the peak intensities corresponding to PTFE decrease, confirming the decomposition of PTFE and the formation of LiF as a decomposition product.” | p.10 |
| XPS 지표 범위 | “The ratio of the LiF signal intensity versus the PTFE (─CF₂) signal intensity can provide a measure for the degree of PTFE degradation at the sample surface.” | p.10 |
| SIMS 비교 면 | “To allow a direct comparison between the reference samples (only pellets, no SUS-side) and cycled samples, all presented ToF-SIMS results are from the pellet-side.” | p.11 |
| 전극 역학 해석 | “Instead, the mechanical properties of the anode materials appear to play a more decisive role in determining cell performance.” | p.12 |
| 점검 조건 | “Furthermore, a check-up cycle was performed every 100 cycles at symmetric C/50.” | p.13 |
| 점검 결과 | “After 1300 cycles at 1C the check-up capacity remained at 82%.” | p.13 |
| 운전 결과·귀속 | “However, a steady capacity loss was observed at 1C, which can be attributed to a slow increase in overvoltage with time.” | p.13 |
| 미검출 한계 | “The combination of decreased PTFE content in the pc-DF and low fibrillation makes it challenging to detect related F signals, especially as the SEI will largely mask signals coming from underlying PTFE.” | p.14 |
| 분석 상태 | “The spectra reported in this study represent the surface state after sample preparation without any surface cleaning/sputtering.” | p.15 |
| 반복의 단위 | “To ensure reproducibility, each sample was characterized at five distinct spots.” | p.15 |

## 11. 주의/한계

**원문 내부 불일치 및 수치가 가리키는 대상의 차이** — 아래의 불일치를 임의의 단일 프로토콜로 고치지 않는다.

| 위치 | 양쪽 표기와 대조 | 카드 처리 |
|---|---|---|
| p.7 본문 ↔ Table 1 | s-DF 초기 σₑ가 분말보다 “20-fold higher” ↔ 표는 2.5×10⁻⁹/5.0×10⁻¹⁰=**5.0배** [카드 산술]. 펠릿의 주사 전후도 표로는 4.6배, 본문 표현은 fourfold. | 비교값은 Table 1 원수치. |
| Fig. S1 캡션 ↔ 그림 안·p.4 | 0.5 V s⁻¹ ↔ 0.5 mV s⁻¹ [인쇄]. [카드 산술] 0.5/(0.5×10⁻³)=1000. | 그림 안과 본문이 일치하는 조건을 표시하되 캡션도 보존. |
| Fig. 5·p.7 ↔ p.15 CA 방법 | Li/DF/**SUS**·steel foil ↔ **Ni** electrode [인쇄]. p.7–8·SI에서 SUS를 counter라고도 하나 반쪽전지 방법(p.14)은 SUS=WE, In/InLi=CE/RE. | 전류가 흐르는 **장소·스택**으로 식별. CA 금속의 최종 정체는 확정하지 않음. |
| p.15 CTTA/CV ↔ Fig. S10 설명 | p.15에는 In/InLi 쪽에 “−0.62 V vs Li⁺/Li”라는 표기가 있지만 같은 쪽 정전위 환산은 −0.52 V vs In/InLi = +0.10 V vs Li⁺/Li. [카드 산술] 후자로부터 기준전위는 +0.10−(−0.52)=**+0.62 V**. 다음 적정 문턱 −0.56 V vs 기준은 이 환산으로 +0.06 V; SI 설명은 +0.05 V. SI 설명의 양쪽 금속 Li 이상화와 실제 In/InLi 도식도 구분. | 적정 전압의 기준과 부호를 병기. ‘0 V 단계’는 석출 Li가 있는 휴지 구간의 뜻. |
| p.4·Fig. S2 | 펠릿 약 400 µm, 3.0 mS cm⁻¹, 60 mS cm⁻². [카드 산술] 3.0/0.040=75 mS cm⁻²; 보고한 두 전도값으로 역산한 두께는 3.0/60=0.050 cm. 막은 2.6/0.012≈217로 보고값 220과 가깝다. | 펠릿 두께는 근사 표기; 동일 개별 시편의 정밀 치수·평균 방식 부재. 하나의 값으로 다른 값을 덮어쓰지 않는다. |
| p.4, 12, 14–15 Si 담지량 | 파우치용 재료 설명 1.0 mg cm⁻²↔3.5 mAh cm⁻², 조립·결과는 2.8 mAh cm⁻². 실험실은 약 4.4/4.5/4.6 mAh cm⁻²로 표기가 다르다. [카드 산술] 2.8/2.3≈1.22로 보고 n/p=1.2와 부합하고 3.5/2.3≈1.52. | 파우치 셀 비교에는 그 셀 조립·결과의 용량 사용. 명목/실사용 용량 차이의 원인 [미확인]. |
| Fig. 10B·§2.3 ↔ §4 p.15 | 장기 그림·결과는 30 °C, **5 MPa·1300회**. 방법의 pouch testing은 30 °C, **25 MPa**, 율시험 0.5/1/3/5/10 mA cm⁻² 각 3회 후 **3 mA cm⁻² 1000회**, 100회마다 0.06 mA cm⁻². Fig. S19는 **5 MPa, 1000회** 비교. [카드 산술] 3/0.06=50이나 3/2.3≈1.30 h⁻¹(조립 양극 명목용량 기준). | Fig. 10의 결과는 패널 표기, 방법절은 별도 기재로 유지. 모든 셀이 같은 압력·1C 기준용량이었다고 추정하지 않는다. |
| Fig. 6 ↔ Table S1 | 200 h s-DF CTTA 그림 약 168±8, 정전위 약 117±8 µAh cm⁻² [판독, §3-3], 표 평균 200/147 [인쇄]. | 종점과 평균의 차이이지 곧 오류는 아니다. 평균의 반복수·분산은 미제공. |
| p.12 ‘entirely dry-processed’ ↔ p.14 | p.12에는 셀/성분 제조에 용매를 쓰지 않았다는 문장. 전극·분리막 **필름화와 조립**은 건식이지만 LZO 전구체 코팅에는 2-propanol 등과 증발 공정이 적혀 있다. p.4, 14 양극 식은 `LiNi₀.₉C₀.₀₅Mn₀.₀₅O₂`로 인쇄, 명칭은 Nickel Manganese Cobalt oxide. | 소재 합성 전체의 무용매성이나 인쇄 화학식의 C를 독립 확인된 Co 화학량론으로 인용하지 않는다. |
| p.13–14 파우치 XPS 본문 ↔ 캡션 | S 2p·F 1s를 Figure 10A/B로 가리키는 본문과 달리 해당 스펙트럼은 **Fig. 11A,B**. | 스펙트럼은 실제 패널 번호 인용. |

**해석 한계:** 전위가 조금 높은 SUS 정전위 시험에서도 막은 열화한다. 파우치와 SUS 시료의 상대 피크비에는 분리면 접착, 거칠기, 바인더 양, 전위·시간 이력이 모두 관여한다. 미검출 신호로 반응량 상한을 계산할 검출한계는 없다. 또한 두꺼운 펠릿·실험실 막에서 단락이 늦다는 관측을 초박막에서의 안전성으로 외삽할 수 없다(p.4). Fig. 10의 파우치도 산업 목표 두께의 실증이 아니다.

## 12. 참고문헌 — 우리가 더 볼 것

목록 서지에는 제목·DOI가 인쇄되지 않아 보충하지 않는다. 아래는 본문 p.16–17의 목록 및 해당 쪽 그림 대조.

- [27] D. J. Lee, J. Jang, J.-P. Lee, J. Wu, Y.-T. Chen, J. Holoubek, K. Yu, S.-Y. Ham, Y. Jeon, T.-H. Kim, J. B. Lee, M.-S. Song, Y. S. Meng, Z. Chen, Adv Funct Materials 2023, 33, 2301341. — 접기·섬유화 방향·함량과 Li 접촉 뒤 반대면 변화의 원출처.
- [46] B. Aktekin, L. M. Riegger, S.-K. Otto, T. Fuchs, A. Henss, J. Janek, Nat. Commun. 2023, 14, 6946. — CTTA 펄스량과 √시간 계면층 기준의 원출처.
- [4] S. Cangaz, F. Hippauf, F. S. Reuter, S. Doerfler, T. Abendroth, H. Althues, S. Kaskel, Adv. Energy Mater. 2020, 10, 2001320. — 분말 SE/col-Si 기준 곡선과 3전극 전위가 어느 셀에서 나왔는지 확인할 원문.
- [40] J. Li, Y. Li, S. Zhang, T. Liu, D. Li, L. Ci, ACS Appl. Mater. Interfaces 2022, 14, 55727. — Li/PTFE 접촉 후 전도 경로와 부동태화 해석의 선행 근거.

## 13. [미확인] 목록

- 순수 분말·복합 양극의 진밀도, 압력별 기공률·누른 채/뺀 뒤 밀도 쌍, 탈압 높이 변화, 입자 압축 항복·크리프, 힘 분담.
- 금형 내경·분말 충전 높이·벽 접촉 물성, 롤 지름·간극·속도 이력, EIS 시편별 정확한 두께·측정 압력.
- 3D 바인더망의 연결도·실접촉 면적, 반응 깊이 분포, 파우치 F 검출한계, 누적 전하 중 PTFE 직접 환원과 추가 SE 환원의 개별 몫.
- Table S1의 셀별 반복수·산포와 Fig. 6의 시료 선정 기준, 파우치 프로토콜 표기 차이를 해소할 셀별 원자료.
- DEM/MPM/FE 접촉 법칙, 격자·해상도·계산 비용. 정본 파일·동저자 동년 카드의 존재 여부는 **정본 확인 못 함 (API)** → 메인 세션: 정본에 이 논문 중복 카드 없음(파일 목록 · DOI · 제1 저자) [메인 세션 대조 2026-11-30].

## 🔗 관련 카드

- [`schmitt2026_chemomech_stability_dry_cathode_separator_sheets`](schmitt2026_chemomech_stability_dry_cathode_separator_sheets.md) — b27 L413에서 이어지는 §8-3 분리막 환원 근거. **서지 주의:** 제공된 2차 서지의 2025는 온라인 해에 해당하며 권 36의 첫 쪽 표기는 2026. 서지 외 카드 문장 불일치는 확인할 수 없다.
- 중복 근거는 [F]의 메인 세션 기록(DOI grep 0건, 후보표에는 schmitt·heck의 e18517 인용만)까지다. 독립 목록 확인·남의 카드 수정 없음.
- 정본 papers/에 이 논문 중복 카드 없음(파일 목록 · DOI `10.1002/adfm.202518517` · ‘Rosner’ 검색 — 인용 카드 schmitt2026 L413 · heck2026 L306 만) [메인 세션 대조 2026-11-30]
- [`lee2023_dry_processed_sse_film_ptfe_fibrillation_bilayer`](lee2023_dry_processed_sse_film_ptfe_fibrillation_bilayer.md) — 이 논문 ref 27: PTFE 함량 · 섬유화 방향 · 접기 수가 막의 성질을 정한다는 선행(p.2 · p.5)과 5 wt% 막이 Li 와 닿은 뒤 반대면까지 번진 반응(p.7) — 같은 LPSCl–PTFE 건식 분리막의 누설 경로 원출처 [메인 세션 연결 2026-11-30]
- [`hippauf2019_dry_film_ptfe_sulfide_cathode_sheet`](hippauf2019_dry_film_ptfe_sulfide_cathode_sheet.md) — 이 논문 ref 25: 같은 IWS 그룹의 PTFE 건식 양극 시트 — 얇은 SE 시트의 확장 제조(p.2)와 양극 LZO 코팅 sol-gel 방법의 출처(p.13 · p.14) [메인 세션 연결 2026-11-30]
- [`zhang2021_dry_ptfe_calendered_30um_sulfide_se_membrane`](zhang2021_dry_ptfe_calendered_30um_sulfide_se_membrane.md) — 이 논문 ref 31: 30 µm 미만 · 1 mS cm⁻¹ 넘는 자립 황화물 SE 막의 실험실 보고 예와 PTFE 환원 탈불소화의 근거 묶음(p.2) [메인 세션 연결 2026-11-30]
- [`wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode`](wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode.md) — 이 논문 ref 48: Li 와 닿은 PTFE 가 탈불소화돼 LiF 와 전도성 탄소를 남긴다는 근거(p.7–8) — 건식 흑연 음극의 PTFE 환원 [메인 세션 연결 2026-11-30]
- [`kato2016_high_power_assb_lsipscl_superionic`](kato2016_high_power_assb_lsipscl_superionic.md) — 이 논문 ref 6: 상온 최대 25 mS cm⁻¹ 의 황화물 SE 이온전도도(refs 6–7 · p.1) [메인 세션 연결 2026-11-30]
- [`sakuda2013_sulfide_mechanical_property`](sakuda2013_sulfide_mechanical_property.md) — 이 논문 ref 8: 황화물 SE 의 연성 — 상온 가압으로 전극과 밀착된 계면을 얻는다는 근거(refs 8–9 · p.1) [메인 세션 연결 2026-11-30]
- [`lee2020_silver_carbon_composite_anode_all_solid_state_li_metal`](lee2020_silver_carbon_composite_anode_all_solid_state_li_metal.md) — 이 논문 ref 59: 양극 LZO 코팅으로 열화를 줄인 선행(refs 25 · 59 · p.13) — Ag–C 음극 전고체 Li 금속 셀 [메인 세션 연결 2026-11-30]
- [`heck2026_densification_sulfide_se_binder_scalable`](heck2026_densification_sulfide_se_binder_scalable.md) — 이 논문을 [72]로 인용(그 카드 L306 · PTFE 건식 SE 막 안정성) — HNBR 바인더 슬러리 분리막의 일축 치밀화 [메인 세션 연결 2026-11-30]

<!-- 끝 보고
slug rosner2026_sulfide_se_dry_film_electrochemical_stability · 카드 약 270줄 · 첨부로 본 크롭 24 / 안 본 크롭 10 · 손/재크롭 없음
INDEX_DEM 절 제안: §8-3 건식막·분리막 PTFE 환원 / 흐름 밖 계면·수송 실험
서지: 후보/L413 유래 36 (2025) → 첫 쪽 36 (2026) e18517, 온라인 2025-10-09. queue Subject·DOI 일치, 저자는 첫 쪽 11인 확인.
핵심: 0.5 wt.% s/f의 200 h CTTA 200/1044 µAh cm⁻²; 0 V 주사 후 σₑ 5.3×10⁻⁹/1.3×10⁻⁴ S cm⁻¹; 1300회 후 82.1%는 C/50 점검.
카드 문제: L413 유래 권 연도; 원문 내부 표/본문 배수·S1 속도·CA 금속·CTTA 기준부호·파우치 압력/횟수 등 §11.
남은 미확인: 기공/탈압, 계면 반응 깊이·전하 분담, 반복별 원자료.
못 한 것: 정본 확인 못 함 (API); 파일·명령·크롭·INDEX·비교문서·커밋·push 작업 없음.
comparison_vs_ours_DEM: 단계 7에서 이온 면적 컨덕턴스/환원 후 전자전도 및 측정 상태를 구분하는 외부 대조. 압밀 피팅값 없음.
남의 카드에 넣을 줄: [rosner2026_sulfide_se_dry_film_electrochemical_stability](rosner2026_sulfide_se_dry_film_electrochemical_stability.md) — §8-3 PTFE 환원: 함량 고정 섬유화 대조, CTTA 및 양면 XPS.
의도 대조: 채움
-->
