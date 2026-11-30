<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `walther2020_carbon_additive_decomposition_thiophosphate_cathode`
본 카드(꼴): chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md [E]. 이 카드는 입자역학 계산이 아니라 계면 열화 실험 카드다.
쪽: 본문 PDF p.1–14 = 인쇄 6123–6136(인쇄 쪽 = 6122 + PDF 쪽). SI p.1–19 = 인쇄 S-1–S-19. 이하 p.는 본문 PDF, S-는 SI 쪽.
값 표지: [인쇄] 본문·표·캡션·그림 글자, [판독] 첨부 크롭에서 눈금 사이를 보간한 근삿값(오차는 그림 읽기 오차이지 실험 표준편차가 아님), [카드 산술] 식을 적은 재계산, [미확인] 받은 본문+SI에 값/설명 없음. [저자 해석]과 [카드 제안]은 관측값과 구별한다.
첨부로 본 크롭 16장: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png, fig_S1.png, fig_S2.png, fig_S3.png, fig_S4.png, fig_S5.png, fig_S6.png, fig_S7.png, fig_S8.png, fig_S9.png.
안 본 개별 크롭: tab_S1.png, tab_S2.png. 값은 SI S-15 Table 1, S-16 Table 2의 PDF 표 글자로 읽음([인쇄]); 아래에서는 각각 Table S1, Table S2로 가리킨다. 손 크롭·다시 자른 것 없음(크롭은 실행기 몫).
-->
# VGCF는 NCM622를 전자망에 더 연결하지만 전위를 가한 VGCF–β-Li₃PS₄ 접촉 자체도 분해 자리다 — NCM 없는 대조 전극의 CV·XPS, 복합 양극의 긴 황 사슬 조각, 62회 뒤 뒤집힌 용량 이득을 함께 읽어야 한다 — Walther et al. (Chemistry of Materials, 2020)

> slug `walther2020_carbon_additive_decomposition_thiophosphate_cathode` · DOI `10.1021/acs.chemmater.0c01825` · type `실험 · 펠릿형 ASSB · VGCF 유무 장기 사이클 · NCM 없는 CV 대조 · 사후 XPS 및 표면/깊이/FIB 측벽 ToF-SIMS` · PDF `9e800b46-106._Influence_of_carbon_additives_on_the_decomposition_pathways_in_cathodes_of_lithium_thiophosphate-based_all-solid-state_batteries.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Influence of Carbon Additives on the Decomposition Pathways in Cathodes of Lithium Thiophosphate-Based All-Solid-State Batteries
> **저자 · 소속**: Felix Walther, Simon Randau, Yannik Schneider, Joachim Sann, Marcus Rohnke\*, Felix H. Richter\*, Wolfgang G. Zeier\*, and Jürgen Janek\* (p.1; \* 교신). Institute of Physical Chemistry and Center for Materials Research (LaMa), Justus Liebig University Giessen, D-35392 Giessen, Germany (p.12; SI S-1에 두 소속 병기). *Chemistry of Materials* **32** (2020) 6123–6136 · DOI `10.1021/acs.chemmater.0c01825`.
> **이웃 카드 (링크만)**: [`schmitt2026_chemomech_stability_dry_cathode_separator_sheets`](schmitt2026_chemomech_stability_dry_cathode_separator_sheets.md)
> **절대값 전이**: 안 된다 — β-Li₃PS₄·특정 탄소섬유·가압 운전 펠릿의 전기화학 및 사후 분해 신호다. LPSCl의 분해 속도, 무하중 접촉면적, 접촉저항 또는 압밀 물성은 측정하지 않았다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**#30의 “탄소–SE 계면이 반응성”이라는 문장에 쓸 원전이다.** 결정적 비교는 탄소를 넣은 완전 셀에서 열화가 커졌다는 사실만이 아니다. **활물질을 아예 뺀 VGCF/β-Li₃PS₄ 전극에서도** 전위를 훑으면 전류가 흐르고 사후 S 2p의 산화 성분이 커졌다(Fig. S4–S5). 따라서 더 많은 NCM 입자가 전자적으로 연결된 효과만으로는 모든 관측을 설명할 수 없다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 탄소는 단지 전자 통로인가? | NCM 없는 이성분 전극에서 전위 인가 전후를 비교했다. 산화 황 신호는 증가하고 P 신호 변화는 상대적으로 작다. 저자는 **탄소와 닿은 SE의 분해**, 주로 polysulfide 형성으로 해석한다. | [인쇄] p.6–7, S-8–10, Fig. S4–S5 |
| 그 반응이 복합 양극에서 중요한가? | 사후분석에 쓴 셀의 첫 방전은 VGCF 무/유 **98/144 mAh g_NCM⁻¹**. 첨가 셀은 **62회 뒤** 기준 아래로 내려가며 평균 쿨롱 효율도 **99.5/98.9%**(무/유)다. | [인쇄] p.4–5, Fig. 1 |
| 어느 생성물이 어디에 보이는가? | 두 조성 모두 PO₂⁻·PO₃⁻가 늘고, 특히 NCM 둘레에 모인다. 탄소 첨가 시 표면의 긴 Sₓ⁻ 조각이 두드러진다. 반면 SO₂⁻·SO₃⁻는 무첨가에서 사이클 후 증가하고 첨가 시 약해진다. 탄소가 **모든** 분해 신호를 함께 키운 것이 아니다. | [인쇄] p.7–11, Fig. 4–5, Fig. S6–S7 |
| 모델에서 무엇을 구별해야 하는가? | 집전체–SE, AM–SE, 탄소–SE 접촉을 구별한다. 탄소를 넣으면 마지막 접촉이 생길 뿐 아니라 전자망에 연결된 AM–SE 접촉도 달라진다. | [인쇄] Fig. 6, p.9–12; [카드 제안] §8–9 |

⛔ **한정어**: “전위를 가한 VGCF–β-Li₃PS₄에서”가 빠지면 근거보다 넓은 주장이다. 단순 혼합 직후의 변화는 작고, 작동 셀에서 각 계면이 담당한 전하·생성물의 몫은 분리 정량하지 않았다. 탄소 원소가 소모됐다는 증명도 아니다.

## 0-1. ★ 고른 의도 대조

후보 표 N-106의 의도: *계면 (탄소–SE 분해) — “★ ‘탄소–SE 계면이 반응성’ 의 근거 원전 · #30 앵커 후보로 읽을 1 순위”*. 출처 꼬리: b27 · `schmitt2026_chemomech_stability_dry_cathode_separator_sheets` · L419.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| “‘탄소–SE 계면이 반응성’의 근거 원전” | **채움** | Fig. S4–S5, S-8–10: 같은 VGCF:SE 질량비를 유지하고 **NCM만 제외**. 이성분 전극 중 VGCF **9.1 mass-%**, In 상대전극, **1 mV s⁻¹**, OCV → **5.5 → 0 V vs In/InLi**. 약 **380 MPa** 성형, 약 **50 MPa** 유지 중 CV; XPS는 CV 전후 사후 측정. “Overall, the data shows that decomposition reactions occur at the VGCF/SE interface, which seems to be mainly dominated by the formation of polysulfides.” [인쇄 S-10] |
| “#30 앵커 후보” | **채움 — 계면의 존재에 한함** | 실사용에 더 가까운 비교는 NCM622:β-Li₃PS₄ **70:30 질량비**(탄소 넣기 전), 무첨가 ↔ 명목 **3 wt % VGCF**, **25 °C**, **2.6–4.3 V vs Li⁺/Li**, 약 **50 MPa** 유지, **100회 후 충전 상태**에서 분해한 펠릿이다 [인쇄 p.2, 4–5]. Fig. 6의 (iii)가 이 논문의 기여라고 명시돼 있다. 단, 대조 CV의 전위창·기준전극은 이 셀과 다르다. |
| 가리킨 카드의 2차 인용 대조 | **제공 범위에서 일치** | [F]의 저자·제목·학술지·권·쪽 및 “탄소–SE 분해”는 p.1, p.7, S-10과 맞는다. L419 주변의 전체 문장이나 다른 정량 인용은 제공되지 않아 대조할 수 없다. → 메인 세션: 그 카드 L419 전문 = 서지 + ‘카드 없음 — ★ “탄소–SE 계면이 반응성” 의 근거 원전 · #30 앵커 후보로 읽을 1 순위’뿐이고 정량 인용은 없다 — 서지는 p.1과 같다 [메인 세션 대조 2026-11-30]. 이 원전이 입증하는 것은 **반응 가능성과 생성물 경향**이지 면적당 반응률이 아니다. |

압력은 전기화학 시험의 조건이다. 사후 분석 시료는 셀을 케이싱에서 꺼내 얻었다(Li 위 Cu foil은 그 추출을 돕는 기계적 지지, p.2). 운전 압력하 실시간 계면 측정도, 탈압량 측정도 아니다. 진밀도를 분모로 쓴 결과는 없다.

## 1. 한 줄 요약

VGCF를 넣으면 초기에는 더 많은 NCM이 작동하고 부반응 전하도 용량에 섞일 수 있지만, 장기적으로는 SE 분해가 더 진행된다. 이를 분명하게 한 방법은 **첨가/무첨가 셀의 비교, NCM 없는 전극의 전후 비교, 표면과 내부의 비교**를 서로 다른 질문에 쓴 것이다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Felix Walther · Simon Randau · Yannik Schneider · Joachim Sann · Marcus Rohnke · Felix H. Richter · Wolfgang G. Zeier · Jürgen Janek | *Chem. Mater.* 32 (2020) 6123–6136 | 10.1021/acs.chemmater.0c01825 | LiNi₀.₆Co₀.₂Mn₀.₂O₂(NCM622), β-Li₃PS₄, vapor-grown carbon fibers(VGCF), Li 금속; 별도 In 대조 셀 | 전기화학 실험 + 사후 XPS/ToF-SIMS + 반응 경로 가설. DEM·MPM·FEM 아님 |

[인쇄 p.1] 접수 2020-04-29, 수정·발행 2020-07-01. 대상 논문 식별자는 PDF 문서정보의 `cm0c01825 1..14`가 아니라 p.1의 정식 원제·DOI를 따른다. p.12: BASF SE 연구 지원, 저자 신고 경쟁 이해관계 없음.

## 3. 핵심 수치

### 3-1. 기준 셀과 전위를 가한 대조 전극은 무엇이 다른가

| 항목 | 복합 양극 | 탄소–SE 반응 확인용 | 표지 · 위치 |
|---|---|---|---|
| 전자·이온 접촉 | NCM:SE **70:30 질량**, **47:53 부피**. 이 혼합물 **100 mg**에 VGCF **3.0 mg** 추가 또는 미첨가. 최종 **2.9 wt %**를 본문에서 **3 wt %**라 부름 | 같은 VGCF:SE 비, NCM 없음. **9.1 mass-%**는 이성분 기준. 농도 최적화 시험이 아님 | [인쇄] p.2, S-8 |
| 재료·형상 | SE 벌크 이온전도도 **1.2×10⁻⁴ S cm⁻¹**. 철 없는 VGCF 비표면적 **24 m² g⁻¹**, 지름 **100 nm**, 길이 **20–200 µm**. 초기 NCM은 여러 일차입자가 모인 구상 이차입자 | 동일 계열 SE·섬유. 활물질에서 공급될 산소와 전이금속이 없음 | [인쇄] p.2, Fig. S1, S-8 |
| 적층·가압 | SE 분말 **60 mg** 위에 양극 복합물 **10 mg**; **30 kN, 약 380 MPa, 3 min** 성형 → Li 배치 → 운전 약 **50 MPa** | SE **30 mg** 위에 VGCF/SE **30 mg**, 같은 성형 하중·시간, 약 **50 MPa** 유지 | [인쇄] p.2, S-8 |
| 전기화학 | Li 상대, 명목 **0.1C**, **25 °C**, **2.6–4.3 V vs Li⁺/Li**. 면전류 표기 불일치는 §11. 처음과 장기 결과를 비교 | In이 상대·기준을 겸하는 2전극, **1 mV s⁻¹**, 첫 산화 주사 OCV → **5.5 V**, 역주사 **0 V vs In/InLi** 후 OCV. 그림 범례는 **1–3회**(글과 다름 — §11). 이 CV의 온도는 따로 명시되지 않음 | [인쇄] p.2, Fig. 1, S-8, Fig. S4 |
| 관찰 시점 | 무사이클 ↔ **100회 후 충전 상태** 해체 | CV 전 ↔ 후 XPS | [인쇄] p.5, S-9–10 |

[카드 산술 · p.2, S-8] 질량 분모 확인: \(3/(100+3)=2.91\%\), \(3/(30+3)=9.09\%\). 두 값은 **같은 탄소:SE 비**를 뜻한다. 저자가 별도로 시험한 **3.8 wt %**는 NCM 포함 양극이고, 이성분 CV의 조성이 아니다 [인쇄 p.5, Fig. S2].

### 3-2. 전지 성능 — 대표 두 셀은 반복 범위의 하단

- **첫 방전** [인쇄 p.4–5, Fig. 1]: 반복 셀 범위가 무첨가 **98–128**, 첨가 **144–155 mAh g_NCM⁻¹**. 사후분석용은 각각 **98**, **144**로 두 그룹 모두 범위의 하단이다. 두 범위는 겹치지 않지만, Fig. 1B는 집단 평균·표준편차 곡선이 아니다. [카드 산술] 선택 쌍의 초기 차이는 \(144-98=46\) mAh g_NCM⁻¹.
- **첫 충전** [인쇄 p.5, Fig. 1A, Fig. S2]: **3 wt %에서 201**, **3.8 wt %에서 227 mAh g_NCM⁻¹**. 후자는 저자가 둔 NCM 기준 **200 mAh g⁻¹**의 **114%**. 기준 초과와 충전 초반의 더 완만한 기울기는 NCM 이외의 전하 기여를 지지한다. 이 차이를 그대로 “탄소–SE 분해 용량”이라고 빼낼 수는 없다.
- **장기** [인쇄 p.5, Fig. 1B]: **62회 뒤** 첨가 셀이 무첨가 셀 아래. 평균 CE 무첨가 **99.5%**, 첨가 **98.9%**. 저자는 VGCF 첨가가 더 큰 비가역성을 동반한다고 해석한다. 첫 회 CE 하나의 대소와 장기 평균 대소는 다르다.
- **Fig. 1A 전압–용량 판독** [판독 p.3]: 공통 용량 축 큰 눈금 **50 mAh g_NCM⁻¹**, 작은 눈금 약 **10**, 선 끝 오차 약 **±2–3 mAh g_NCM⁻¹**. 무첨가 첫 충전 종점은 100–150 사이 **≈139**; 100회째 충·방전 종점은 모두 **≈90**. 첨가 100회째 두 종점은 50 바로 오른쪽 **≈57–58**. 첫 회 충·방전 가지가 만나는 위치는 무첨가 **≈30**에서 **≈3.80 V**(그 왼쪽 ≈18 부근의 교차는 100회째 회색 두 곡선), 첨가 **≈55–60**에서 **≈3.8 V**(전압 판독 ±0.03 V). 100회째 첨가 셀의 방전 말단은 첫 회와 달리 50 부근에서 이미 급락한다. [카드 산술] 선택 셀의 대략적인 방전 유지율은 무첨가 \(90/98≈92\%\), 첨가 \(57/144≈40\%\); 판독 종점에 따른 약 ±3%p, 반복 평균 아님.
- **Fig. 1B 사이클별 판독** [판독 p.3]: 가로 큰 눈금 **20회**, 용량 큰 눈금 **40 mAh g_NCM⁻¹**. 방전 계열은 **20/40/60/80/100회**에서 무첨가 대략 **100/100/96/94/90**, 첨가 **132/115/99/77/57**(점 두께·중첩 포함 약 ±3 mAh g_NCM⁻¹). 역전 전후를 제외하고 충·방전 점은 같은 조성 내에서 대체로 겹친다. 위 CE 축은 **절단축**이며 첫 회는 70·72% 사이에서 무/유 **≈70.3/71.6%**(±0.2%p); 이후 무첨가는 대부분 100% 가까이, 첨가는 98–100%에 더 넓게 분포한다. 첨가 계열 **≈51회에 ≈96.8%**, **≈87회에 ≈101%**인 점도 있다(가까운 2%p 눈금 사이, ±0.3%p·±1회).
- **Fig. S2** [판독 S-4]: 가로 눈금 **40 mAh g⁻¹**, 세로 **0.3 V**, 오차 약 ±2–3 mAh g⁻¹·±0.03 V. 3.8% 첨가 첫 충전은 초반 **≈3.7 V**에서 완만하게 올라가 200 기준선을 **≈4.15 V**에서 가로지르고, 방전은 160 바로 왼쪽 **≈158 mAh g⁻¹**에서 끝난다. 무첨가의 충전 종점은 **≈139**로 기준선에 못 미친다. 첨가량을 더 올린 장기 사이클 자료는 없다.

### 3-3. NCM 없는 대조 — #30을 지탱하는 두 장의 그림

**Fig. S4의 전류와 Fig. S5의 화학 변화를 짝으로 쓴다.** S-8: “The aim of the experiment was to test whether an applied potential leads to decomposition reactions at the VGCF/SE interface.” 전류만 있으면 반응 종을 모른다. 반대로 완전 셀의 XPS만 있으면 NCM의 전자 연결성이 달라진 영향을 배제하지 못한다.

| 증거 | 읽은 것 | 읽을 수 없는 것 |
|---|---|---|
| Fig. S4, CV | [판독 S-9] 전압 눈금 **1 V**, 전류 **0.3 mA**, 피크 읽기 약 **±0.05–0.1 V, ±0.02–0.04 mA**. 첫 산화의 큰 둥근 최대 **≈3.2 V, +0.79 mA**, 높은 전압 끝에서도 **≈+0.34 mA**. 뒤 두 회에는 첫째 큰 봉우리 대신 **≈2.05 V, +0.41 mA**, **≈2.5 V, +0.2 mA**, **≈3.1–3.2 V, +0.18 mA** 부근의 특징이 겹친다. 저전압 끝에서 환원 전류 **약 −0.7 mA**. 모두 **vs In/InLi** | 피크 전압은 분해 개시전압이 아니다. 전류 단위는 mA이지 mA cm⁻²가 아니다. 이 전위를 Li 금속 셀 그림 위에 그대로 포갤 수 없다. |
| Fig. S5, S 2p | [인쇄 S-9–10] CV 뒤 높은 결합에너지 쪽 산화 황 성분 증가. CV 뒤 모양은 본문 Fig. 2의 **무첨가·사이클 후** 양극의 S 2p와 비슷하다고 비교한다. [판독] 주 봉우리는 전후 **≈162 eV**, 왼쪽 **≈163–164 eV** 어깨가 커지고 더 높은 에너지 쪽 꼬리가 남는다(눈금 2 eV, ±0.2–0.3 eV). | PS₄³⁻ 자체의 스핀–궤도 이중선도 있다. 어깨 전체를 단일 polysulfide로 치환하지 않는다. 무전위 단순 접촉 때 생긴 특정 황 화합물은 입증하지 못했다. |
| Fig. S5, P 2p·O 1s | [판독 S-10] P 주 봉우리 **≈132 eV**, **≈133 eV** 쪽 어깨가 소폭 증가(눈금 2 eV, ±0.2 eV). O는 **≈531–532 eV** 봉우리와 **≈533 eV** 쪽 어깨(눈금 3 eV, ±0.3 eV). [인쇄 S-10] NCM 있는 양극과 달리 P 2p의 **~134.0 eV 성분 미관측**. | P₂Sₙ/Li₃PO₄가 겹친다. VGCF 표면 산소 작용기·물 잔류물이 소량 인산염의 공급원이라는 것은 **저자 해석**. 각 스펙트럼은 자기 최댓값 정규화라서 피크 높이만으로 절대 산소량을 비교할 수 없다. |

대조가 배제하는 것은 **NCM이 있어야만 일어나는 반응**이라는 설명이다. 대조 셀에도 집전체가 있고 넓은 전위창을 썼다. 완전 셀에서 생긴 모든 polysulfide가 섬유 표면에서만 생겼다거나, 대조 CV 전하량이 완전 셀의 탄소 기여분과 같다는 실험은 아니다.

### 3-4. 완전 셀의 XPS — 황 산화 분율과 사슬 길이 해석은 다른 층위다

[인쇄 p.5–6, Fig. 2] 세척 뒤 β-Li₃PS₄ 기준의 PS₄³⁻는 S 2p **161.7 eV**, P 2p **132.0 eV**. S의 낮은 에너지 성분은 Li₂S 잔류물, 높은 에너지 어깨는 \(S^{ox,1},S^{ox,2}\) 두 이중선으로 표현했다. **종 두 개를 각각 동정한 것이 아니다.** P의 **133.0 eV** 성분에는 인산염 및 P–S 종을 함께 고려한다. 미사이클 시료끼리의 차이는 XPS 검출한계에 가깝다.

**Fig. 2B–C 판독** [판독 p.4]: B의 큰 눈금 **20%p**에서 막대 높이를 보간(약 ±1–2%p); C의 큰 눈금 **20%p, 0.3 eV**(약 ±1–2%p, ±0.03 eV). 순서는 그림 범례와 같다. 원문이 직접 준 수치는 [인쇄]로 표시했다.

| 시편 | 산화 황 두 성분 \(S^{ox,2}/S^{ox,1}\) · PS₄³⁻ · 잔류 S²⁻ (S 2p 면적 %) | 산화 성분 합에 대응하는 두 피팅 위치의 평균 |
|---|---|---|
| β-Li₃PS₄ 기준 | ≈2–3/10 · 86 · 1–2 | ≈12%, 162.90 eV |
| 무첨가, 미사이클 | ≈4/13 · 82 · 1 | ≈17%, 162.95 eV |
| 무첨가, 사이클 후 | ≈11/16 · 73 · 0–1 | ≈26–27%, 163.06 eV |
| VGCF, 미사이클 | ≈6/14–15 · 79 · 1 | ≈20%, 163.01 eV |
| VGCF, 사이클 후 | ≈34/26 · 40 · 거의 0; 합 **거의 60%** [인쇄 p.5] | ≈163.44 eV. 오른쪽 원소 황 데이터베이스 표지(평균 ≈163.85, 중앙값 ≈164.0 eV) 쪽으로 접근 |

[판독 Fig. 2A, p.4] 가로 눈금 S·P **2 eV**, 넓은 최대 위치 오차 약 ±0.2–0.3 eV. 미사이클·무첨가 사이클 후에는 S의 낮은 에너지 쪽 주봉이 남고, VGCF 사이클 후에는 전체 S 최대가 **≈163.3 eV** 쪽으로 옮겨가며 **≈162 eV**에 어깨가 남는다. 같은 시료의 P 전체 최대도 **≈133.4 eV** 부근, 미사이클은 **≈132 eV** 부근이다. 이는 각 피팅 성분의 고유 위치 변화와 같은 뜻이 아니다.

**P 2p — 사이클 뒤 인산염 쪽 증가** [인쇄 p.6, Fig. 2A]: 사이클 뒤 높은 결합에너지 쪽 신호가 크게 는다. 저자는 이를 P₂Sₙ·Li₃PO₄(같은 결합에너지 범위, 초록 성분)와 전이금속 인산염(Ni₃(PO₄)₂·Mn₃(PO₄)₂ 등; 본문의 “red signal” = 그림의 POₓ 성분, 그림에서는 주황색으로 보임)으로 귀속하고 “Using VGCF significantly increases the fraction of such species.”라고 쓴다. 미사이클 두 양극의 133.0 eV 성분은 기준보다 조금 커질 뿐이며(XPS 검출한계 부근), 저자는 단순 NCM/SE 접촉의 Li₃PO₄로 본다. P 쪽에는 Fig. 2B 같은 면적 막대가 없어 이 증가는 숫자로 주어지지 않는다. 결론은 “phosphate formation was dominant—Li₃PO₄ and transition metal phosphates seem reasonable” [인쇄 p.12]이고, p.11은 도전재 사용 여부와 무관하게 인산염 형성이 지배적이라고 쓴다.

[저자 해석 p.5, 10–11] 더 긴 –[S]ₙ– 안에서는 내부의 중성에 가까운 S 비중이 커져 평균 결합에너지가 S⁰ 방향으로 간다. **60%는 세척된 시료의 S 2p 피팅 면적분율**이지, 전체 SE의 60 mass-% 분해·원소 황 60% 생성·평균 사슬 길이 \(n\)의 측정값이 아니다. 긴 Sₓ⁻ 조각이 독립적인 근거다(§3-5).

**Fig. S3 보완** [인쇄 S-5–7]: 기준 SE의 인산염 귀속 성분 P:O 신호비 **1.0:4.2**, 전체 O **6.1 at %**. O 1s의 NCM 격자 산소 **529.4 eV**는 사이클 후 약해져 VGCF 시료에서는 거의 보이지 않는다. 저자는 표면 감도 때문에 대략 **~10 nm** 규모 층이면 기판 신호가 잘 안 보인다고 설명한다. **층 두께 직접 측정이 아니다.** [판독 Fig. S3] O의 격자 어깨와 달리 **≈531.3** 주봉과 **≈532.7 eV** 어깨는 남는다(3 eV 눈금, ±0.3 eV). Li 1s는 다섯 시편 모두 **≈55.6 eV** 부근 최대, 약한 저에너지 쪽 신호·잡음에 비해 계열 차이가 작다(2 eV 눈금, ±0.3 eV). C 1s 최대는 기준/무첨가 두 시편이 **≈285 eV** 부근, VGCF 미사이클 **≈284.6**, 사이클 후 **≈285.4 eV**(3 eV 눈금, ±0.3 eV). [저자 해석 S-6] 표면 전위구배가 C 1s 상대 이동을 일으킬 수 있어 이를 새 탄소 화학종의 증거로 쓰지 않는다.

### 3-5. 표면과 깊이의 ToF-SIMS — 탄소를 넣으면 황의 분해 경로가 달라진다

아래 \(m/z\)는 **회색 분석창·피크를 가까운 두 눈금 사이에서 읽은 대략의 위치** [판독 Fig. 3–4, S6–S7]다. 이 그림들의 세로축은 \(I/I_\mathrm{total}\)이며 **숫자 눈금이 없다**. 같은 조각에서의 미사이클 → 사이클 후, 무첨가 ↔ VGCF 높이와 산포를 읽는다. 서로 다른 조각의 피크 높이로 물질의 몰수를 비교하지 않는다. 검정/회색 = 무첨가 전/후, 짙은/밝은 파랑 = VGCF 전/후. 표면 시료당 **서로 다른 다섯 위치**의 스펙트럼 [인쇄 p.3, Fig. 3, Fig. S7]이지 셀 다섯 개가 아니다.

| 그림·패널 | 위치 판독·눈금 | 계열별 특징과 증거의 범위 |
|---|---|---|
| Fig. 3 탄소 | C₂⁻ **≈24.00**, C₃⁻ **≈36.00**; 0.01 간격, ±0.001–0.002 | 두 패널 모두 창 중심의 좁은 최대. 미사이클 짙은 파랑·검정은 높고, 회색은 낮아지며, 밝은 파랑은 가장 낮은 군으로 모인다. [저자 해석 p.7] VGCF 위 반응층이 분석 빔에서 기판을 가린다. 탄소 없는 시료의 탄소 신호는 **주로 흡착 탄화수소 같은 불순물**에서 온다. |
| Fig. 3 NCM | NiO₂⁻ **≈89.92–89.93**, MnO₂⁻ **≈86.93**; 0.01 간격, ±0.002–0.003 | 두 창에서 VGCF 사이클 후 신호가 바닥 가까이 모인다. 무첨가 사이클 후 회색은 작은 신호부터 높은 봉우리까지 위치 편차가 크다. 고질량 쪽 급상승 전체를 표적 피크에 포함하면 안 된다. 더 많은 NCM 입자가 연결되어 고르게 피복됐다는 해석과 맞으나 연결 입자 수를 센 것은 아니다. |
| Fig. 3 전이금속–황 | NiS⁻ **≈89.904**(창 89.900–89.908), NiS₂⁻ **≈121.88**, NiSO⁻ **≈105.90**; 간격 0.01–0.02, ±0.002–0.004 | 미사이클 검정에 뚜렷한 창 내 신호가 있고 사이클 후 일관된 증가는 없다. 밝은 파랑 NiS⁻·NiSO⁻는 매우 약하고 NiS₂⁻에 약한 잔신호가 남는다. 분석 중 충돌 혼합으로도 나올 수 있다. 금속 황화물·인화물 안정상의 축적 증거가 아니다. |
| Fig. 4 인산염 | PS⁻ **≈62.945** 옆 PO₂⁻ **≈62.964**, PSO⁻ **≈78.94** 옆 PO₃⁻ **≈78.96**; 간격 0.02–0.03, ±0.002–0.004 | 두 PO 창은 검정·짙은 파랑보다 회색·밝은 파랑이 높고 PS⁻는 반대. 회색에서 매우 높은 위치도 있어 표면의 모든 PO 신호가 “탄소 유 > 무”인 것은 아니다. P–S 음이온 격자 손상과 인산염 형성이 함께 나타난다. |
| Fig. 4 S⁻·SO⁻ | **≈31.972**, **≈47.97**; 간격 0.01, ±0.002 | S⁻는 밝은 파랑이 높다. SO⁻는 독립된 깨끗한 꼭짓점이 아니라 이웃 봉우리의 **어깨**이며 회색의 위치 편차가 크다. 황 산소화물의 방향은 다음 두 분리창으로 확인하는 편이 낫다. |
| Fig. 4 S₂⁻/SO₂⁻, S₂O⁻/SO₃⁻ | **≈63.944/63.962**, **≈79.94/79.96**; 간격 0.02, ±0.002–0.003 | 같은 명목 질량이라도 다른 봉우리다. VGCF 사이클 후 S₂⁻는 크고 SO₂⁻ 쪽은 거의 바닥. 무첨가 사이클 후에는 SO₂⁻와 특히 SO₃⁻에 별도 봉우리가 선다. VGCF의 SOₓ⁻는 미사이클보다도 약하다 [인쇄 p.8]. SOₓ⁻만 보면 첨가 셀이 덜 열화됐다고 오독하게 된다. |
| Fig. 4 S₃⁻·S₄⁻ | **≈95.92**, **≈127.89**; 간격 약 0.03–0.04, ±0.003–0.005 | 두 창 모두 미사이클 두 계열은 낮고 비슷하며, 무첨가 후는 작게 증가, VGCF 후는 다섯 위치 모두 큰 봉우리 군. Fig. 2의 산화 어깨와 독립적으로 S–S 사슬을 지지한다. |
| Fig. S7 표면 Li⁻·S₃O⁻ | **≈7.017**, **≈111.914**; 간격 0.005, 0.02, 각각 ±0.0005, ±0.003 | Li⁻는 두 미사이클 군이 높고 무첨가 후는 편차가 크며 VGCF 후는 낮고 좁게 모인다. 해체 시 충전 상태와 맞는다. S₃O⁻는 반대로 첨가 후가 가장 크고 무첨가 후가 중간이다. Li⁻ 세기를 절대 탈리튬량으로 환산하지 않는다. |
| Fig. S7 표면 S₆⁻·S₈⁻ | **≈191.82**(창 191.81–191.83), **≈255.76**(창 255.73–255.80); 눈금 0.03, 0.1, 오차 약 ±0.005, ±0.01 | 미사이클과 무첨가 후 신호는 작고 일부 겹친다. 첨가 후는 두 창 모두 뚜렷한 최대, 특히 S₈⁻의 대비가 크다. 저자가 말하는 직접 검출은 **긴 Sₓ⁻ 조각**이며 Li₂S₈ 단일상이나 S₈ 결정의 동정이 아니다. |
| Fig. S6 깊이 스펙트럼 | PO₂⁻/PO₃⁻ **≈62.964/78.96**, S₂⁻/SO₂⁻ **≈63.944/63.962**, S₂O⁻/SO₃⁻ **≈79.94/79.96**, S₃O⁻ **≈111.914**; 0.02 안팎 눈금, ±0.002–0.004 | PO₂⁻·PO₃⁻는 밝은 파랑 > 회색 > 미사이클 군, PS⁻는 두 사이클 후 군에서 감소. S₂⁻·S₂O⁻·S₃O⁻는 두 조성 모두 사이클 뒤 증가 경향이고 밝은 파랑이 가장 높다(S-11 “with and without VGCF”). SO₃⁻의 별도 최대는 무첨가 후가 두드러진다. 가로축이 **깊이가 아니라 \(m/z\)**인 깊이 분석 예시다. Cs⁺ 충격 때문에 S₆⁻·S₈⁻는 여기서 검출되지 않았다 [인쇄 S-11–12]. |

[인쇄 p.8, 10–11] 황산염/아황산염에는 산소원이 필요하다. 저자는 산화물 NCM 부근을 유력하게 보며, VGCF 시료에서는 polysulfide가 주된 황계 생성물이라고 해석한다. 미사이클 기준 시료에서도 보이는 약한 SOₓ⁻ 신호(Li₂SO₄로 추정)는 ToF-SIMS에만 잡히고 XPS S 2p 검출한계 아래라, 저자가 그 양을 **~ppm 범위**로 추정했을 뿐 표준물질로 보정한 농도가 아니다 [인쇄 p.8]. **Li₂Sₙ, P₂Sₙ, (Li₃PS₄)₂Sₙ은 구별하지 못했다.**

### 3-6. 내부 위치와 ROI — Fig. 5의 빨강은 ‘탄소 위의 모든 분해층’이 아니다

[인쇄 Fig. 5, p.8–9] **45° FIB 측벽**의 파랑 = NiO₂⁻(NCM), 초록 = C₂⁻(주로 VGCF), 빨강 = **PO₂⁻와 PO₃⁻ 영상의 곱**. 미사이클에도 국소 빨강이 조금 있고, 사이클 후 양쪽 조성 모두 파란 입자 둘레에 빨강이 두드러진다. 분포가 주는 강한 결론은 **인산염이 주로 NCM–SE 경계에 모인다**는 것이다. 섬유 계면의 주된 황 생성물을 빨강으로 촬영한 것이 아니다. 우측 “SE image”는 *secondary electron* 영상이며 전해질 농도 영상이 아니다.

| 측벽 ROI · 0 → 100회 | 무첨가 TC/pixel | VGCF TC/pixel | 표에 인쇄된 증가 배수(무/유) |
|---|---:|---:|---:|
| PO₂⁻·PO₃⁻ | 0.004 → 0.017 | 0.004 → 0.014 | **4.6 / 3.8** [인쇄 Table S1, S-15] |
| S₃⁻ | 1.3×10⁻² → 1.4×10⁻² | 1.4×10⁻² → 2.3×10⁻² | **1.1 / 1.7** [인쇄 Table S2A, S-16] |
| S₃⁻·S₄⁻ | 1.1×10⁻⁴ → 1.3×10⁻⁴ | 1.4×10⁻⁴ → 2.2×10⁻⁴ | **1.2 / 1.6** [인쇄 Table S2B, S-16] |

- [인쇄 S-14–16] 총 이온 영상 정규화, 신호 문턱 **5–100%**, 문턱 안 총계(TC)를 **그 ROI의 픽셀 수**로 나눔. Table S1의 무첨가 TC/픽셀 원자료는 **129.6/35,856 → 3,114/187,140**, 첨가는 **268.4/71,078 → 2,490/175,676**. [카드 산술] 표의 배수는 반올림된 TC/픽셀끼리의 나눗셈(0.017/0.004 = 4.25 · 0.014/0.004 = 3.50)보다 원자료 비 (3114/187140)/(129.6/35856) = 4.60 · (2490/175676)/(268.4/71078) = 3.75와 맞는다.
- [인쇄 Fig. S8, S-15] 절차 도해의 coverage **109,837/1,048,576 pixels**. [카드 산술] \(109837/1048576≈10.5\%\)는 **그 예시 영상의 문턱 통과 비율**이다. AM 피복률도 기공률도 아니다. 이 픽셀 수는 Table S1의 어느 시료와도 맞지 않는다(§11). [판독] 오른쪽 예시 ROI 스펙트럼은 \(m/z\) **0–100**에 주요 봉우리(대략 **30, 60, 80** 근처)가 몰리고 **100–300**은 낮다(큰 눈금 100, 시각 판독 약 ±5–10; 세로 숫자 없음). 이 도해로 새 화합물을 지정하지 않는다.
- **배수의 분모에 주의**: PO 영상은 두 조성 모두 사이클 전후 증가하지만, **선택 ROI 픽셀당 증가 배수**는 무첨가 쪽이 더 크다. [카드 추론] 이것은 깊이 스펙트럼 Fig. S6에서 첨가 시료의 PO 피크가 더 높다는 사실과 모순되지 않는다. 전자는 조건별 ROI 조건부 평균, 후자는 다른 분석 부피의 총 이온 대비 세기다.
- [인쇄 S-14] FIB와 손상층 세척은 긴 사슬을 쪼갠다. 측벽에서는 \(x>4\) Sₓ⁻를 확실히 분리하지 못했고 SOₓ⁻는 약하고 질량 간섭이 커서 ROI 위치 판정이 불충분했다. S₃⁻ 계열의 작은 증가 배수는 표면 증거의 **보완**이다.

### 3-7. 저자의 반응 모식도 — 어디까지가 가설인가

Fig. 6(p.9)은 **기원별 분류**, Fig. 7(p.10)과 Fig. S9(S-17)는 **충전 중 NCM–SE 반응**의 가능한 화학량론이다. 서로 목적이 다르다.

- Fig. 6의 출처 각주: (i) 집전체–SE는 Koerver et al. (2017, ref 17), (ii) NCM–SE는 Walther et al. (2019, ref 19), **(iii) VGCF–SE는 “This work.”** 세 반응이 근접한 위치에서 겹친다는 그림이지, 같은 생성량이나 층 두께로 각각 측정했다는 그림이 아니다.
- Fig. 7은 탈리튬되는 LiMO₂, 중간생성물 MS, 사슬형 황의 조합을 가정한다. 한 예는 **Li₃PS₄ + 4 LiMO₂ → Li₃PO₄ + MSO₄ + 3 MS + 4 Li⁺ + 4 e⁻** [인쇄 Fig. 7]. MS가 이어서 산화되어 sulfate와 rock-salt-like 산화물이 생기는 경우도 제시했다. **NiS⁻ 미량 신호는 MS 중간체의 실증이 아니다.**
- Fig. S9는 MS 없이 rock-salt-like \( \mathrm{Li}_{1-x}MO\)가 직접 생겨도 관측 생성물군을 설명할 수 있다는 대안. 저자는 계산 선행연구에 비추어 MS 경유를 선호하지만 실험으로 양쪽을 판별하지 못했다. Fig. 7·Fig. S9의 녹색 “mixture of”는 가능한 여러 사슬 길이를 남겨 둔 표기다. 두 그림 모두 **탄소–SE 계면의 속도식이 아니며** S⁰ 비생성은 식을 세울 때의 가정이다.

## 4. ★ 방법

### 4-1. 시편·기하·운전

1. **재료 준비** [인쇄 p.2, Fig. S1]: BASF SE 제공 NCM622 및 β-Li₃PS₄. NCM·VGCF는 Büchi furnace에서 **200 °C overnight** 건조. 보관 Ar 글러브박스 **O₂ <0.1 ppm, H₂O <0.1 ppm**. 혼합은 agate mortar로 손으로 **15 min**, 셀 조립용 혼합물 매일 새로 준비. Fig. S1의 SE는 불규칙한 각진/층상 파편, NCM은 여러 크기의 둥근 이차입자와 거친 일차입자 표면(A–D 축척 **10/4/10/3 µm** [인쇄]). 입도분포 수치나 DEM용 구 반경 목록이 아니다. “For cell assembly, the composite mixture was prepared fresh daily.”
2. **셀** [인쇄 p.2]: 자체 제작 펠릿 케이싱, PEEK 내통 **내경 10 mm**, 바닥 stainless steel stamp. SE 수동 예비압축 → 복합 양극 분말 고르게 분배 → 두 층 일축 가압. “This powder stack was then compressed uniaxially at 30 kN (∼380 MPa) for 3 min.” 이후 **두께 120 µm, 지름 9 mm**의 표면을 기계 연마한 Li foil. Li와 스테인리스 집전체 사이 Cu foil은 시료 추출 시 펠릿의 기계적 지지를 위해 넣었다. 양극에 Cu 코팅을 한 것이 아니다. “An external frame is used around the cell casing during all electrochemical tests, applying a constant pressure of ∼50 MPa.” [카드 산술] \(30000\,\mathrm N/[\pi(5\,\mathrm{mm})^2]≈382\,\mathrm{MPa}\), 성형 조건과 맞는다.
3. **전기화학** [인쇄 p.2, 5]: 초기 VMP-300 Biologic, 이후 장기 MACCOR. EIS 전 **10 min OCV**, **7 MHz–1 Hz**, **10 mV** 정현파. EIS를 가능하게 한 시험 절차는 있으나 계면 세 곳 각각의 임피던스 피팅값은 없다. “For analysis, the ASSBs were disassembled in the charged state of the cell.” 따라서 분광 관측은 충·방전 중 평균 조성이 아니다.
4. **CV 대조** [인쇄 S-8]: 같은 케이싱·두 steel stamps, **지름 8 mm** In foil을 상대전극으로 써서 CE/SE 계면의 분해를 배제하려 했다(“to exclude decomposition reactions at the CE/SE interface”). VMP-300 및 SP-150 Biologic, 주사 조건 §3-1. “Due to the 2-point cell set-up, the anode also acts as reference electrode.” CV의 인가 범위와 완전 셀 전압을 별개의 조건으로 기록한다.
5. **기하의 공백**: 분말 초기 충전 높이·성형 후 각 층 두께·밀도, Cu foil 두께, 압력 제거 전후 치수와 해체 후 대기시간 [미확인]. 롤·벽 마찰 시편을 쓰는 시험은 아니다.

### 4-2. XPS·ToF-SIMS — 집전체 맞닿은 표면을 내부의 대표로 삼지 않는 절차

| 측정 | 장치·조건 [인쇄 p.2–4, S-5–7, S-11–14] | 왜 필요한가 |
|---|---|---|
| XPS | Ar transfer vessel → PHI5000 Versa Probe II, 단색 Al Kα **1486.6 eV**, **50 W, 15 kV**, 빔 지름 **200 µm**. Ar⁺ **0.5 kV**, **0.5 µA 설정**, **2×2 mm²** 스퍼터, 이중 빔 전하 중화. 신호가 더 바뀌지 않은 **~240 s**에서 비교. 기준 시료도 같은 방식으로 처리 | “We assume that at this point the influence of the current collector is minimized, and the signals represent the bulk of the cathode composite.” (p.5) 세척으로 집전체 영향이 **작아진다**는 조작적 정의. XPS가 펠릿 전체를 투과하는 것이 아니다. |
| 정적 표면 SIMS | Leica EM VCT500으로 Ar 이송 → TOF.SIMS 5, 음이온 모드, **25 keV Bi₃⁺**, bunched mode. **150×150 µm², 256×256 pixels, 60 µs**, 종료 dose **1.00×10¹² ions cm⁻²**, S⁻에서 \(m/\Delta m>5000\) | “We measured five mass spectra per sample in different areas on the surface of the composite cathodes to ensure reproducibility of the results and to discuss their reliability.” (p.3) 낮은 파편화로 긴 S 사슬에 유리. 단, 집전체 맞닿은 표면에는 세 계면 기여가 겹친다. |
| 깊이 SIMS | 비인터레이스, 분석 **~0.4–0.5 pA, 60 µs**, **150×150 µm², 256×256, 2 shots/pixel, 5 frames**, S⁻에서 \(m/\Delta m>6600\). 스퍼터 **2 keV Cs⁺, ~150 nA**, **400×400 µm², 450 frames/step**, 전하 보상 전자 조사 **1 s** | 내부 조성 변화의 방향을 확인. Cs⁺로 긴 사슬이 쪼개지므로 깊이에서 긴 조각이 안 나오는 것을 내부 무반응으로 해석하지 않는다. |
| FIB 측벽 SIMS | **30 keV 단원자 Ga**, **45°** 측벽, 크레이터 **100×80 µm²**, 밀링 **512×512**, FoV **150×150 µm²**, aperture **700 µm**, dwell **180 ms/pixel**(인쇄 그대로; [카드 산술] 512×512 픽셀을 한 번 훑으면 180 ms × 262,144 ≈ 13.1 h). 같은 장치에서 DC 빔으로 손상층 세척 후 fast imaging **~0.2 pA, 60 µs**, **125×125 µm²**, **1024×1024, 1 shot/pixel, 50 frames** | 명목 최상 가로 해상도 **122 nm**, 결과 설명에서는 **~150 nm**. 지형·초점 높이로 실제 해상도는 나빠진다. “However, because of the topographic effects and height differences, this value should be considered as the maximum resolution under ideal conditions.” (p.3) |
| 피팅·소프트웨어 | SIMS SurfaceLab **7.0**, XPS CasaXPS **2.3.22**, Shirley 배경·GL(30), 면적비·FWHM·스핀–궤도 분리 제약. 통과 에너지 S/P/O/C **23.50 eV**, Li **29.35 eV**. 기준 SE의 adventitious C를 **284.8 eV**에 맞춘 뒤 복합물은 SE의 S 2p 주성분에 맞춤 | 모든 복합물의 탄소 오염 피크를 고정하면 표면 전위차가 벌크 피크의 가짜 이동으로 바뀔 수 있다. “An energy calibration in relation to the signal of adventitious carbon would have led to a systematic shift of the bulk signals.” (S-6) |

### 4-3. 압밀 계산을 읽을 때의 네 질문

| 질문 | 원문 대조 |
|---|---|
| (i) 단단한 구 DEM·점접촉의 한계를 직접 말했나? | **아니다.** 그런 문장이나 겹침 한계가 없다. 연구 범위는 “we use a combination of the analytical methods XPS and ToF-SIMS” (p.2)이다. |
| (ii) 입자 소성·큰 변형의 계산 난점, 우회·비용은? | **없다.** 실제 압분 성형을 했을 뿐 입자 계산·접촉 법칙·재료값 보정·시간 적분·계산 비용은 없다. Fig. 7은 화학 반응식 조합이지 압축 계산이 아니다. |
| (iii) 2D/3D와 전이는? | **실물은 3차원 펠릿**, Fig. 5는 기울어진 **측벽의 2차원 이온 영상**. “A direct comparison of the secondary ion images and the corresponding signal intensities is not possible since the FIB cut planes reveal scattering of features such as different number of NCM622 particles and different NCM622/SE area ratios within the analysis area.” (S-14) 절단면 차이를 완화했을 뿐 3D 접촉면적·공극·연결성을 복원하지 않았다. 2D→3D 환산에 대한 검증 없음. |
| (iv) 압력을 뺄 때? | **거동 측정 없음.** “After compacting the pellet, we added the lithium metal anode.” (p.2) 성형, 유지압 운전, 충전 상태 해체는 구별되지만 탈압 곡선·잔류 변형·되돌아옴은 없다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.3, 첫 회/100회 전압–용량, 용량·CE 시계열 | 첫 방전 향상과 장기 역전을 같은 기준으로 대조 |
| Fig. 2 · `fig_2.png` | p.4, 세척 후 S/P XPS, 성분 면적, 산화 황 평균 위치 | S 2p 면적분율과 물질 분해율 구별 |
| Fig. 3 · `fig_3.png` | p.6, 표면 C·NCM·Ni–S 조각의 위치별 스펙트럼 | 피복에 따른 신호 차폐, 금속 황화물 단정 방지 |
| Fig. 4 · `fig_4.png` | p.7, 표면 POₓ⁻·SOₓ⁻·Sₓ⁻ | 산소 함유 황 조각과 다황 조각의 반대 경향 |
| Fig. 5 · `fig_5.png` | p.8, FIB 측벽의 C₂⁻/NiO₂⁻/PO₂⁻·PO₃⁻ | 실제로 국소화한 **인산염**과 추론한 계면을 구별 |
| Fig. 6 · `fig_6.png` | p.9, 세 계면 및 겹침 도식 | #30의 개념도; (iii)의 증거는 Fig. S4–S5와 함께 |
| Fig. 7 · `fig_7.png` | p.10, MS 중간체를 둔 충전 반응식 후보 | 관측 생성물과 가정한 반응 경로 분리 |
| Fig. S1 · `fig_S1.png` | S-3, SE 파편·NCM 이차입자의 SEM | 구상 AM과 불규칙 SE의 출발 형상 참고 |
| Fig. S2 · `fig_S2.png` | S-4, 더 높은 VGCF 함량의 첫 충·방전 | 전하 증가가 AM 이용률 증가만은 아닐 가능성 |
| Fig. S3 · `fig_S3.png` | S-7, O/Li/C XPS | NCM 격자 O 감쇠와 표면 전위 보정 함정 |
| Fig. S4 · `fig_S4.png` | S-9, NCM 없는 VGCF/SE의 CV | 탄소측 전기화학 반응 대조 |
| Fig. S5 · `fig_S5.png` | S-10, 같은 조성의 CV 전후 XPS | #30의 우선 인용 그림; 산화 황 증가 |
| Fig. S6 · `fig_S6.png` | S-12, 깊이 분석 스펙트럼 | 표면 경향의 내부 확인·스퍼터 파편화 주의 |
| Fig. S7 · `fig_S7.png` | S-13, Li⁻·S₃O⁻·S₆⁻·S₈⁻ 표면 스펙트럼 | 긴 황 사슬을 지지하는 표면 측정 |
| Fig. S8 · `fig_S8.png` | S-15, 곱 영상 → 문턱 ROI → 스펙트럼 | 절단면 비교 연산자·분모 보고 양식 |
| Fig. S9 · `fig_S9.png` | S-17, rock-salt-like 상 직접 생성 가설 | 같은 사후 관측을 설명하는 대안 경로 |

## 6. Post-processing ★

1. **순서를 고정한다**: 동일 조성에서 미사이클/사이클 후를 먼저 비교 → 같은 사이클 상태에서 탄소 유/무를 비교 → NCM 없는 CV 전후로 NCM 접촉 증가라는 대안 설명을 검사. 무사이클 β-Li₃PS₄ 자체에도 작은 산화 성분이 있어 검출 자체를 전부 사이클 생성분이라 할 수 없다(p.5–8, S-5–10).
2. **XPS의 분모**: Fig. 2A·Fig. S5는 스펙트럼별 최대 높이 정규화. Fig. 2B는 한 S 2p 스펙트럼의 **피팅 면적/총 S 2p 면적**. Fig. 2C의 가로축은 두 산화 성분 면적 합, 세로축은 그 **두 결합에너지 위치의 평균**이다. 평균 사슬 길이의 눈금이 아니다. “The signals Sᵒˣ,¹ and Sᵒˣ,²”에 해당하는 성분은 연속적인 종 분포를 단순화한 것이다(p.5).
3. **SIMS의 분모와 위치**: 스펙트럼은 총 이온 신호 정규화. “In this context it must be noted that SIMS is a semiquantitative method that does not allow direct conclusions on the absolute concentration from the signal intensity.” (p.7) 평균 매트릭스가 비슷할 때의 반정량 비교다. Fig. 3–4의 원래 노출면, Fig. S6의 스퍼터 영역, Fig. 5의 내부 측벽을 하나의 시료 부피처럼 합산하지 않는다.
4. **측벽 ROI 연산**(S-14–16): 조각 영상을 곱해 양쪽 이온이 함께 검출되는 위치를 강조하고, 총 이온 영상으로 지형에 따른 공통 신호 감소를 완화한다. 이 영상에 문턱 → 선택 픽셀 수 \(N_\mathrm{ROI}\)와 총계 추출 → \(TC/N_\mathrm{ROI}\) → 동일 조성 내 전후 배수. “Multiplying both secondary ion images minimizes the influence of mass interference and helps to achieve more reliable results.” (S-14) 모든 이온의 높이 의존 감쇠가 비슷하다는 가정이며, 문턱 선택이 면적·분모를 바꾼다.
5. **상호 검증**: 긴 사슬은 저손상 표면 SIMS에서, 내부 인산염의 위치는 측벽 영상에서, 산화 상태 차이는 세척 XPS에서, **NCM이 필요조건인지**는 이성분 대조에서 각각 따로 판단한다. 피복 때문에 바탕 신호가 줄어든 것을 입자 자체가 사라졌다는 뜻으로 읽지 않는다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 원문 위치 · 조건 |
|---|---|
| 성형과 시험압 | [인쇄 p.2] 펠릿 일축 약 380 MPa·3 min → 전기화학 운전 약 50 MPa. 후자는 탈압 평형점이 아니다. |
| 출발 재료·형상 | [인쇄 p.2, Fig. S1] NCM622:β-Li₃PS₄ = 70:30 질량, 47:53 부피(탄소 추가 전). VGCF 지름 100 nm, 길이 20–200 µm. |
| 연결성과 반응의 외부 관측 | [인쇄 p.4–5, 7, S-8–10] 초기 방전 98 ↔ 144 mAh g_NCM⁻¹, 무/유 VGCF; NCM 없는 전극의 CV 전후 산화 황 증가. 연결성 자체의 정량값은 없음. |
| 열화 위치 관측 | [인쇄 Fig. 5, Fig. S8, Table S1–S2] 측벽 ROI의 인산염 및 황 조각 신호 비교. 측벽은 3D 접촉망이 아니며, 100회 후 충전·해체 상태다. |
| 기공·소성·접촉저항 | [미확인] 압력별 기공, 접촉별 힘, 탈압량, 전기/이온 접촉저항 절대값. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 계획의 자리 | 바로 쓸 것 | 못 주는 것·조건 차이 |
|---|---|---|
| **단계 0 · 결과 전 대조 항목** | 영상 비교에 앞서 **시료 상태, 절단면, 조각 신호, 문턱, 분모**를 적는 절차. “전체 면에서의 신호”와 “활성 ROI 한 픽셀당 신호”는 서로 다른 질문이다(Fig. 5, Fig. S8, Table S1). | 기공을 판정한 영상이 아니다. 5% 문턱을 기공률 연산자에 복사할 근거는 없다. |
| **단계 5** | 펠릿 조성과 성형·유지압의 분리를 실험 비교표에 기입(§3-1). 장섬유를 추가하면 단순 AM–SE 이원 접촉 문제와 달라진다는 경계 조건. | 압축 중 AM의 운동, 하중 분담, SE 소성 유동, 치밀화 결과는 없다. |
| **단계 7 · 후보 D0의 접촉망 후처리** | 연결된 AM 비율과 **전자망에 연결된 AM–SE 접촉**, **탄소–SE 접촉**, **집전체–SE 접촉**을 별도 출력하는 근거. Fig. 6·Fig. S4–S5. 접촉 수와 접근 가능한 면적이 서로 다르면 둘 다 보고할 수 있다 [카드 제안]. | 전류망·퍼콜레이션을 계산하거나 탄소별 접촉면적을 잰 논문이 아니다. CV로 단위면적 반응률·계면저항을 정할 수 없다. |
| **흐름 밖: #30 계면 열화·실험 대조** | 탄소를 바꾼 완전 셀만 비교하지 말고, **NCM을 뺀 같은 탄소:SE 질량비 대조**를 두어 전자 연결성 효과와 탄소측 분해를 구별. 사후 표면·깊이 및 전위 이력을 함께 보고한다. | VGCF/β-Li₃PS₄에서 얻은 방향을 다른 탄소, 코팅 AM, LPSCl, 건식 시트 전체에 일반화하지 않는다. |
| **랩 기준 · DEM/MPM 비교** | 랩 기준은 순수 LPSCl 기공률 **10–13%**, 진밀도 **1.64 g cm⁻³** 고정([B] ②); 이 논문에서 나란히 둘 **동일 정의 값은 없다**. 우리 DEM의 **18배 연화·E_eff 1.35 GPa·Heckel P_y 138 MPa**, MPM의 **E 1.53 GPa·σ_y 0.30 GPa·ν 0.49**는 [B] ②의 별도 모델 기준이다. | DEM 연화는 재배열·입계 미끄럼·미세 파괴 등 빠진 입상 기전을 묶은 유효값이지 재료 영률이 아니다. 본문 성형압과 항복값을 같은 물성처럼 비교하지 않는다. |
| **직접 근거 없음** | 단계 1–4·6; 후보 A′-0·A·A′·B·C·C′·M0; U0–U6; R1–R7. 후보 D0 자체의 점접촉 법칙 평가도 없음. | 장 수·해상도·접촉 회귀·보정값 수·하중분담·마찰/분리·SE 입자경계·되돌아옴·형상 변형·AM 파괴를 검증하지 않았다. |

**분업 판단**: DEM 쪽 접촉망 수송·퍼콜레이션에는 *계면 종류를 나눌 이유*를 주지만 수송·충전(Furnas dip)·힘 사슬·파괴 계산은 없다. MPM 쪽 입자 형상·부피보존 공극 채움·변형률·응력장도, 양쪽 공통 기공·Heckel도 없다. 두 모델은 각각 실험에만 맞추고 서로에게 맞추지 않는다. 결과가 맞으면 교차검증, 어긋나면 모델 한계의 정량이다. 이 카드의 사이클 수·분광 배수는 그 보정 대상이 아니다.

## 9. 적용 인사이트

1. **#30에 인용할 짝을 고른다.** 한 장만 남기면 Fig. S5, 그 실험 조건을 설명할 때 Fig. S4·S-8, 복합 양극 안의 의미를 그릴 때 Fig. 6을 붙인다. Fig. 5의 빨간 테두리만 붙여 “탄소–SE가 반응했다”고 하지 않는다.
2. **접촉망의 이득과 열화 가능 면적을 별도 지표로 둔다.** [카드 제안] 첫 전자 연결 AM 비율과 함께 전위 접근이 가능한 탄소–SE 접촉을 출력한다. 연결 AM이 늘면 **AM측 반응 자리도 늘 수 있어**, 초기 용량만으로 최적 탄소량을 정하지 않는다. 명목 3 wt %는 저자가 도전재의 영향을 강하게 드러내고 분석 검출한계를 넘는 생성물 농도를 얻으려고 고른 조성이다(p.4).
3. **사후 대조에는 음성·양성 신호를 같이 쓴다.** 동일 충전 상태, 같은 표면 처리, 위치 반복을 확보하고 PS⁻ 감소·POₓ⁻ 증가·긴 Sₓ⁻ 증가와 SOₓ⁻의 반대 방향을 함께 확인한다. 신호가 없는 측벽에서 화합물 부재를 선언하기 전 스퍼터 파편화와 질량 간섭을 확인한다.
4. **한 사건을 네 가지 분모로 바꾸지 않는다.** NCM 질량당 전하, S 2p 내부 면적%, 총 이온 대비 신호, ROI 한 픽셀당 계수는 서로 환산되지 않는다. 특히 ROI 배수로 반응층 두께나 전지 수명을 피팅하지 않는다.

## 10. 인용 가능 문장

아래는 이 논문에서 직접 쓸 수 있는 영어 원문이다. 페이지는 인쇄 쪽으로 환산할 수 있게 머리에 대응을 적었다.

| 용도 | 원문 | 위치·해석 범위 |
|---|---|---|
| 왜 대조가 필요한가 | “From an analytical perspective, the separation of the different, partly significantly overlapping degradation mechanisms in composite cathodes and the identification of the decomposition products are extremely challenging.” | p.2, 위치가 겹치는 분석 문제 |
| 표면만 볼 때 | “Conclusions based on such measurements easily lead to misinterpretations.” | p.2, 집전체 접촉면 전역 분석에 대한 말 |
| 탄소의 기하 | “The fiberlike structure (diameter: 100 nm; length: 20−200 μm) makes it possible to bridge large distances and thus contact particles electronically over a wider space.” | p.2, 형상 선택의 이유 |
| 높은 첨가량을 쓴 이유 | “We have chosen a VGCF mass fraction of 3 wt % to enable a strong influence of the conductive additive and to provide sufficient product concentrations for reliable analytical investigations (concerning the detection limits of the analytical methods).” | p.4, 최적량 제안이 아님 |
| 직접 관측한 역전 | “After 62 cycles, the specific capacity of the ASSB with VGCF falls below the value of the reference.” | p.5, Fig. 1의 셀 |
| 중첩 원인 | “Indeed, a higher utilization of active material corresponds to more reaction sites (more reactive NCM/SE interfaces), resulting in more reaction products.” | p.6, 저자 해석 |
| 대조 실험의 조성 | “The VGCF/SE ratio of the composite is analogous to the composite cathode with VGCF.” | p.6, 같은 것은 두 성분의 **비** |
| 탄소 계면의 원문 결론 | “Overall, we conclude that strong decomposition reactions (mainly polysulfide formation) occur at the VGCF/SE interface.” | p.7, #30 인용 |
| 기여의 크기에 붙인 한정 | “Therefore, the increase in decomposition products in XP spectra by using VGCF can be in part attributed to decomposition reactions in the VGCF/SE interfacial region.” | p.7, **in part** |
| 미사이클 신호 한계 | “However, because of the low concentrations and thus small signal changes, we cannot uniquely prove the origin of these sulfur signals here.” | p.9, 단순 접촉 |
| 산소원의 제약 | “The sulfate/sulfite formation inevitably requires an oxygen source.” | p.10, 경로 선택 |
| 황 생성물 구조 한계 | “The exact structure of the polysulfides cannot be clarified here since the detection is based on long-chain -[S]n- units.” | p.11, 조각과 모화합물 구별 |
| P 생성물의 위치 | “However, since the oxygen source on the VGCF surface is limited, the phosphate signals are dominated by the NCM/SE interfacial reaction.” | p.11, 저자의 기원 해석 |
| 금속 황화물 한계 | “Our XPS and ToF-SIMS data do not provide clear evidence for the formation of transition metal sulfides and phosphides.” | p.7, Fig. 3 |
| 가설식의 지위 | “We want to emphasize here that we do not aim to postulate specific stoichiometries but rather give an indication for the complex interfacial reactions.” | p.11, Fig. 7 |
| 시간에 따른 변화 | “Rather, the composition of the respective degradation layer can change dynamically—the redox activity of the decomposition products is only one example in this context.” | p.10, 고정된 단일 층을 가정하지 않음 |
| 설계 원칙 | “Overall, this work shows that all interfaces in the composite cathode must be independently addressed to prevent thiophosphate-based solid electrolytes from decomposition reactions.” | p.12, AM 코팅만으로 충분하다고 쓰지 않음 |
| 이성분 전극의 사전 상태 | “Although the data indicate the formation of species in the binding energy range of polysulfides, we cannot prove this here.” | S-9, **CV 전**의 작은 신호 |
| 측벽 SOₓ⁻ 한계 | “Therefore, it was not possible to get further insights about the location of sulfate/sulfite formation with ToF-SIMS measurements on FIB crater sidewalls in this study.” | S-14, 검출과 공간 귀속 구별 |

**보고서용 한국어 문장**: “Walther 등은 NCM을 제외한 VGCF/β-Li₃PS₄ 전극에서도 전위 주사 뒤 산화 황 성분이 증가함을 보여, 복합 양극의 탄소–전해질 접촉이 전자전도 통로인 동시에 전해질 분해가 일어날 수 있는 자리임을 뒷받침했다. 다만 작동 양극에서 이 경로가 차지하는 정량적 몫은 분리하지 않았다.” (p.6–7, Fig. S4–S5)

## 11. 주의/한계

- **원문 내부 불일치 — C-rate와 면전류가 열 배 다르다.** p.2, 5는 **0.1C = 1.78 mA cm⁻²**, p.2는 loading **8.9 mg cm⁻²**, p.5는 기준 용량 **200 mAh g⁻¹**로 인쇄한다. [카드 산술] 면용량 \(0.0089\times200=1.78\ \mathrm{mAh\,cm^{-2}}\); 이 기준에서 **0.1C의 면전류는 0.178 mA cm⁻²**이고, 인쇄 면전류는 1C에 해당한다. Fig. 1B에도 **0.1 C**라고 쓰여 있다. 어느 설정이 실제 인가값인지는 독립 확인되지 않는다. 재현에는 두 표기를 함께 남긴다.
- **원문 내부 불일치 — 활물질 식 표기.** Fig. 1·Fig. S2 캡션 등의 셀 약식은 `LiNi₀.₆Co₀.₂Mn₀.₂/β-Li₃PS₄`처럼 산소 아래첨자를 생략한다. p.1 초록·p.2 Materials·p.11–12 결론의 재료는 **LiNi₀.₆Co₀.₂Mn₀.₂O₂**다. 서로 다른 AM 시편을 뜻하지 않는다.
- **원문 내부 불일치 — Fig. S9 첫 두 식의 \(x\) 적용 범위.** [카드 산술 · Fig. S9, S-17] 첫 줄 Li 원자 수는 좌변 \(6y+7\), 우변 \(3+4(1-x)+4+6y=6y+7+4(1-x)\). 둘째 줄은 좌변 \(3\times3+16=25\), 우변 \(3+3\times2+16(1-x)+16=25+16(1-x)\). **인쇄 계수 그대로면 두 줄은 \(x=1\)에서만** Li 보존. 위의 “can be partially lithiated”를 모든 줄의 임의 \(x\)로 적용할 수 없다. 뒤의 \(x\) 의존 계수가 있는 식과 구별한다. 이 검산은 측정 결과나 저자의 특정 \(x\) 추정이 아니다.
- **원문 내부 불일치 — CV 주기 수.** S-8은 OCV → **5.5 V** → **0 V vs In/InLi** 뒤 OCV 단계, 즉 한 번의 왕복만 서술하는데 Fig. S4 범례는 **1st · 2nd · 3rd cycle** 세 주기다 [인쇄 S-8 · S-9]. Fig. S5의 ‘CV 뒤’가 몇 주기 뒤인지는 [미확인].
- **원문 내부 불일치 — Fig. S8 예시의 픽셀 수.** Fig. S8의 coverage **109,837/1,048,576 pixels**(1,048,576 = 1024², 측벽 fast imaging 격자)는 Table S1 네 시료의 픽셀 수(35,856 · 187,140 · 71,078 · 175,676) 어느 것과도 같지 않다 [인쇄 S-15]. [카드 추론 · 영상 대조] 예시의 RGB 영상은 Fig. 5의 ‘with VGCF · 100 cycles’와 같은 시야로 보이며, 그렇다면 같은 시료의 표 값 175,676과도 다르다. SI는 예시 시료 이름도, 차이의 이유(정규화 · 문턱 차이 등)도 적지 않는다.
- **본문과 SI의 위치 주장은 강도가 다르다.** p.8, 10은 약한 SOₓ⁻ 신호·산소원에 근거해 주로 NCM–SE 부근 생성으로 설명하지만 S-14는 측벽 SOₓ⁻의 약한 신호·강한 질량 간섭 때문에 위치를 더 밝힐 수 없다고 명시한다. **POₓ⁻의 NCM 둘레 영상과 동급의 SOₓ⁻ 위치 지도는 없다.**
- **대조의 외삽**: NCM 없는 CV는 넓은 전위창·다른 상대전극을 사용한다. 완전 셀의 더 큰 분해량은 탄소–SE 반응과 더 많은 AM–SE 반응의 합일 수 있다. 단순 건조 접촉만으로 심한 분해가 있었다거나, 모든 전도성 탄소가 같은 수명 저하를 일으킨다고 하지 않는다.
- **진짜 관측과 인과**: 관측은 첨가 셀의 더 큰 초기 용량, 더 큰 장기 감소, 분광 조성의 차이다. 높은 AM 이용률 및 redox-active 분해물의 용량 기여, 분해층이 Li⁺ 수송을 더 막는다는 설명은 [저자 해석 p.5, 9]. 이용률·부반응 전하·수송 저항을 각각 독립 측정해 닫힌 수지를 낸 것은 아니다.
- **측정 인공물·통계**: XPS 결합에너지 중첩, 스퍼터 세척 효과, SIMS 매트릭스 의존 이온화, 충돌 혼합, 측벽 단면 선택·초점·파편화가 남는다. 장기 결과는 선택 셀 비교이며 압력·첨가량 전체를 스캔한 수명 통계가 아니다.

## 12. 참고문헌 — 우리가 더 볼 것

아래 서지는 본문 참고문헌 p.13–14 및 해당 SI 목록 S-18–19 기준이다. 이 카드의 결과와 선행연구의 결과를 섞지 않는다.

- **(13)** Zhang, W.; Leichtweiß, T.; Culver, S. P.; Koerver, R.; Das, D.; Weber, D. A.; Zeier, W. G.; Janek, J. The Detrimental Effects of Carbon Additives in Li₁₀GeP₂S₁₂-Based Solid-State Batteries. *ACS Appl. Mater. Interfaces* **2017**, *9* (41), 35888–35896. — 다른 황화물계에서 탄소 효과를 비교할 원전.
- **(15)** Strauss, F.; Stepien, D.; Maibach, J.; Pfaffmann, L.; Indris, S.; Hartmann, P.; Brezesinski, T. Influence of Electronically Conductive Additives on the Cycling Performance of Argyrodite-Based All-Solid-State Batteries. *RSC Adv.* **2020**, *10* (2), 1114–1119. — 탄소 종류별 차이; VGCF 결과의 일반화 점검.
- **(17)** Koerver, R.; Walther, F.; Aygün, I.; Sann, J.; Dietrich, C.; Zeier, W. G.; Janek, J. Redox-Active Cathode Interphases in Solid-State Batteries. *J. Mater. Chem. A* **2017**, *5* (43), 22750–22760. — Fig. 6(i) 및 분해물의 전하 기여.
- **(18)** Dewald, G. F.; Ohno, S.; Kraft, M. A.; Koerver, R.; Till, P.; Vargas-Barbosa, N. M.; Janek, J.; Zeier, W. G. Experimental Assessment of the Practical Oxidative Stability of Lithium Thiophosphate Solid Electrolytes. *Chem. Mater.* **2019**, *31* (20), 8328–8337. — 탄소/SE 전극에서 보는 실용 산화 안정성의 실험 비교.
- **(19)** Walther, F.; Koerver, R.; Fuchs, T.; Ohno, S.; Sann, J.; Rohnke, M.; Zeier, W. G.; Janek, J. Visualization of the Interfacial Decomposition of Composite Cathodes in Argyrodite-Based All-Solid-State Batteries Using Time-of-Flight Secondary-Ion Mass Spectrometry. *Chem. Mater.* **2019**, *31* (10), 3745–3755. DOI `10.1021/acs.chemmater.9b00770` (SI ref 6). — Fig. 6(ii); argyrodite 내부 NCM 계면의 공간 분석. 이번 β-Li₃PS₄ 논문과 구별.
- **(38)** Park, S. W.; Oh, G.; Park, J.; Ha, Y.; Lee, S.; Yoon, S. Y.; Kim, B. G. Graphitic Hollow Nanocarbon as a Promising Conducting Agent for Solid-State Lithium Batteries. *Small* **2019**, *15* (18), 1900235. DOI `10.1002/smll.201900235` (SI ref 10). — 탄소 표면 작용기와 부반응을 따져 볼 근거.

## 13. [미확인] 목록

- 실제 인가 면전류의 독립 기록 및 0.1C 환산의 별도 기준. 장기 반복 셀 수·개별 전체 수명 곡선·62회 역전의 셀 간 분산.
- 계면별 반응 전하량, 절대 분해물 농도, 실제 층 두께 분포·성장률, 반응면적, 탄소측/AM측 계면저항. Sₓ⁻ 모화합물 및 사슬 길이 분포의 정량.
- 같은 조건의 집전체 단독 바탕 CV 및 세 계면 반응 속도를 따로 추정하는 측정. 대조 CV 온도 명시값.
- 충전 높이, 두께·기공률 대 압력, 진밀도 실측값, 탈압 후 복원, 응력–변형률·항복·크리프, 힘 사슬, 3D 접촉면적. 어떤 것도 Fig. 5의 색 면적으로 대체하지 않는다.
- SOC별·사이클별 *in situ* 화학종 시계열이나 전이금속 황화물 중간체의 직접 확인. 사후 스냅숏으로 고유 반응 순서를 정할 수 없다.

## 🔗 관련 카드

- [`schmitt2026_chemomech_stability_dry_cathode_separator_sheets`](schmitt2026_chemomech_stability_dry_cathode_separator_sheets.md) — b27 L419에서 가리킨 원전. 보강할 근거는 Fig. S4–S5의 **NCM 없는** 대조이며 Fig. 6은 요약 도식이다. → 메인 세션: 그 카드 L419 = 참고 49 (서지 일치 · 정량 인용 없음) [메인 세션 대조 2026-11-30].
- [`strauss2020_conductive_additive_argyrodite_ssb_cycling`](strauss2020_conductive_additive_argyrodite_ssb_cycling.md) — 이 논문 ref (15): 여러 도전재 가운데 입자형 Super C65에서만 이득을 본 argyrodite 셀로 서론에 든다(p.1–2). 같은 1 wt%에서 C65 ↔ Ketjenblack · CNF를 바꾼 그 카드의 비교는 이 논문의 VGCF 결과를 다른 탄소로 옮기기 전에 견줄 짝 [메인 세션 연결 2026-11-30]
- [`strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation`](strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation.md) — 이 논문 ref (11): 탄소 없는 NCM622 : β-Li₃PS₄ = 7 : 3 질량 복합체의 CAM 입경별 용량 · 전자 퍼콜레이션(서론 refs 9–12, p.1) — 이 논문의 무첨가 기준 셀과 같은 두 재료 · 같은 질량비라 ‘VGCF가 NCM을 더 연결한다’는 몫을 견줄 기준 [메인 세션 연결 2026-11-30]
- [`jung2019_cathode_electrolyte_chemical_reaction_sulfide_assb`](jung2019_cathode_electrolyte_chemical_reaction_sulfide_assb.md) — 이 논문 ref (41): 비코팅 NCM–황화물 단순 접촉의 큰 XPS 변화를 보고한 연구. 이 논문은 단순 접촉으로 전이금속 황화물이 생긴다는 뚜렷한 증거를 찾지 못했다고 쓰고, 그 보고가 스퍼터 세척 전 표면 스펙트럼에 기대어 에너지 보정이 틀렸을 가능성을 배제할 수 없다고 쓴다(p.10; 감사의 글 p.12) [메인 세션 연결 2026-11-30]
- [`xiao2019_cathode_coating_screening`](xiao2019_cathode_coating_screening.md) — 이 논문 ref (30): 완전 리튬화 NCM/Li₃PS₄ 단순 접촉만으로 Li₃PO₄가 생긴다는 계산 예측 — 미사이클 양극의 P 2p 133.0 eV 소폭 증가 해석(p.6)과 Fig. 7 반응식의 가정(refs 30 · 42 · 43, p.10–11)에 쓰인다 [메인 세션 연결 2026-11-30]
- [`hayakawa2023_dry_coated_composite_particles_conductive_additives_ab_vgcf`](hayakawa2023_dry_coated_composite_particles_conductive_additives_ab_vgcf.md) — NCM523@Li₆PS₅Cl 복합 입자에 AB · VGCF를 넣으면 충전 초기 3.6 V 도달까지 10–15 mAh g⁻¹가 더 든다(그 카드 L130; 그 카드 refs [26] [27] = 이 논문 refs (14) (13)의 LGPS–탄소 부반응 논문) — 이 논문 p.5 · Fig. S2의 충전 초반 완만한 기울기 · NCM 기준 초과 충전과 같은 쪽 관측 (참고문헌 밖) [메인 세션 연결 2026-11-30]
- [`rosner2026_sulfide_se_dry_film_electrochemical_stability`](rosner2026_sulfide_se_dry_film_electrochemical_stability.md) — 탄소 섬유를 섞은 SE 전극(85 % SE + 12 % CNF + 3 % PTFE)의 CV로 SE 분해 신호를 키운 시험(그 카드 L72) — 이 논문 Fig. S4의 VGCF/SE CV와 같은 ‘탄소로 반응 자리를 늘린’ 설계이나 그쪽은 Li 기준 환원 쪽을 본다 (참고문헌 밖) [메인 세션 연결 2026-11-30]
- 중복·동년 Walther 카드: **정본 확인 못 함 (API)**. [F]의 메인 세션 기록은 DOI grep 0건, `6123` 검색은 인용·다른 번호 일치로 분류했다. 제공된 2차 서지에서 틀린 값은 발견되지 않았다. 별도 Walther 2019는 이 논문의 ref 19이며 동년 논문이 아니다. → 메인 세션: 정본 papers/에 이 논문 중복 카드 없음 · 같은 해 Walther 카드 없음 (파일 목록 · DOI `10.1021/acs.chemmater.0c01825` · ‘6123’ · ‘Walther’ 검색 — 인용 카드 schmitt2026 L419 만; Walther 2019 (ref 19)는 카드 없음) [메인 세션 대조 2026-11-30].

<!-- 끝 보고
slug: walther2020_carbon_additive_decomposition_thiophosphate_cathode · 카드 323줄 · 크롭 첨부로 본 16 / 안 본 2(표 값은 SI 글자)
INDEX_DEM 절 제안: 흐름 밖 — 복합 양극 수송·탄소–SE 계면 열화 (#30)
서지: 후보 행 일치; queue PDF Title ‘cm0c01825 1..14’는 문서정보라 p.1 정식 제목 채택
핵심: 첫 방전 무/유 98/144 mAh g_NCM⁻¹ · 62회 뒤 역전 · 첨가 후 산화 황 S 2p 면적 거의 60% [p.4–5]
카드 문제: 2차 서지 차이 없음(제공 범위); 원문 면전류 환산·캡션 O₂ 생략·Fig. S9 첫 두 식 x 제약
남은 [미확인]: 계면별 전하/저항 · 실제 인가 면전류 · 압력별 기공/탈압량
못 한 것: 정본·동년 카드 재검색, 파일·INDEX·비교문서 반영, 커밋·push (API)
comparison_vs_ours_DEM: 탄소–SE와 전자 연결 AM–SE 접촉을 분리 출력할 근거; 기계 물성 전이 없음
남의 카드에 넣을 줄: [walther2020_carbon_additive_decomposition_thiophosphate_cathode](walther2020_carbon_additive_decomposition_thiophosphate_cathode.md) — NCM 없는 VGCF/β-Li₃PS₄ CV 전후 XPS로 본 탄소측 SE 분해 (Fig. S4–S5).
의도 대조: 채움 (전위를 가한 VGCF–β-Li₃PS₄에 한함)
-->
- 🔗 인용 원 논문 카드 [메인 세션 연결 2026-11-30]: [`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`](koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate.md) — 계면상 형성 (XPS) + 화학–역학 용량 감소 원 논문 (NCM811 · β-Li3PS4)
