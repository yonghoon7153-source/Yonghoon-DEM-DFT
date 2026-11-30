<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `liu2024_grain_level_chemomechanics_composite_cathode_degradation`
본 카드 (꼴) = [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. 후보 N-128 · 정독 193.
쪽 표기: 본문 PDF p.1–18 = 논문 안의 쪽 1–18 (7970은 첫 쪽이 아니라 논문 번호). SI PDF p.1–10 = SI 자체 쪽 1–10.
[인쇄] = 본문·SI의 글, 식, 표, 캡션, 그림에 적힌 숫자. [판독] = 첨부 크롭에서 눈금 사이를 눈으로 보간한 근삿값(원자료나 벡터 추출 아님). [판독 · 쪽 그림 (크롭 아님)] = SI 쪽 영상에서 같은 방식으로 읽은 값. [카드 산술] = 출처 값으로 계산, 식 병기. [미확인] = 받은 본문+SI에 해당 명세 없음. 저장소를 못 본 것은 별도로 ‘대조 보류(API)’라 쓴다.
첨부로 본 크롭: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png. 안 본 크롭: tab_S1.png — 물성은 SI p.8 Table S1 글 층에서 읽음. SI Fig. S1–S8은 SI p.1–7 쪽 그림·캡션으로 확인. 추출기 경고와 달리 본문 Fig. 4, Fig. 7, 보충 Fig. S1–S8이 실제로 있다.
손 크롭·다시 자른 것 없음. 정본 파일 목록, DAMASK 소스, 참고문헌 쪽의 별도 확대 렌더는 이 호출에 제공되지 않았다. -->

# NMC811 결정립의 기저면 Li 확산과 방향별 격자 변형을 결합하면 방전 때도 양극–전해질 계면에 인장이 남고, 입자 외곽의 소성전단은 산소 결핍과 용량 손실의 지표가 된다 — 균열·접촉 분리·스택 가압을 풀지 않은 3D 화학역학 FEM · Chuanlai Liu et al. (Nature Communications, 2024)

> slug `liu2024_grain_level_chemomechanics_composite_cathode_degradation` · DOI `10.1038/s41467-024-52123-w` · type `FEM · 3D 단일 NMC811 이차입자/연속 고체전해질 RVE · 정전류 반응–확산 + 유한변형 결정소성 · 전단 문턱에 의한 산소 결핍상 분류` · PDF `75cb9184-128._Role_of_grain-level_chemo-mechanics_in_composite_cathode_degradation_of_solid-state_lithium_batteries.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Role of grain-level chemo-mechanics in composite cathode degradation of solid-state lithium batteries
> **저자 · 소속**: Chuanlai Liu, Franz Roters & Dierk Raabe — Max Planck Institute for Sustainable Materials, Max-Planck-Str. 1, Düsseldorf 40237, Germany. 교신 c.liu@mpie.de; d.raabe@mpie.de. *Nature Communications* **15**, 7970 (2024), pp. 1–18, DOI 10.1038/s41467-024-52123-w [인쇄 p.1·18].
> **이웃 카드 (링크만)**: [`zhang2026_polymer_electrolyte_modeling_perspective`](zhang2026_polymer_electrolyte_modeling_perspective.md)
> **절대값 전이**: 안 된다 — 전해질에 매립된 입자의 **충방전 중 조성 변형**에 대한 결과다. 분말 가압·탈압 중의 접촉압, 파단 강도, 접촉 상실 면적 또는 기공률로 바꿔 쓸 수 없다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**R7에 쓸 것은 파괴 기준값이 아니라, AM 내부의 결함 위험과 AM–SE 계면의 분리 위험을 서로 다른 장으로 보고하는 방법이다.** 같은 입자라도 외곽에는 Li 농도 구배와 기저면 전단이 집중되고, 계면 인장은 방전율을 낮춰도 남는다. 따라서 용량이 개선됐다는 사실만으로 접촉도 보전됐다고 판정할 수 없다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 입자의 무엇을 실제로 풀었나? | 균일 SE 속 구형 NMC811 한 개. 다결정형은 무작위 배향 일차입자 200개. Li 화학퍼텐셜과 변형장을 풀어 농도·전단·응력을 얻는다. | [인쇄] p.2–3, Fig. 2, 식 (23)–(27) |
| R7에서 무엇을 비교할 수 있나? | 내부는 기저면 슬립의 국소 전단과 표면으로부터의 거리, 외부는 계면 최대주응력의 분포. 산소 결핍상은 방전 후 국소 소성전단 **>0.12**인 영역으로 분류한다. | [인쇄] p.3·5·13, Fig. 3i,j, Fig. 5b,c |
| 접촉을 잃었다는 결과인가? | 아니다. 산화물 SE, 같은 Li 점유율 0.2, 1 C에서 평균 계면응력은 방전 **378 MPa**, 직후 충전 **580 MPa**라고 보고한다. 이것은 계면 인장의 지표이지 열린 틈의 측정값이 아니다. | [인쇄] p.6, Fig. 4f |
| 왜 작은 입자를 논하나? | 작은 입자는 확산거리가 짧다. 저자는 지름 약 8 µm 초과·방전율 1 C 초과 영역에서 활성물질 손실 >10%를 보고한다. 동역학 손실과 비가역 활성물질 손실의 경계선은 같지 않다. | [인쇄] p.7–8·10–11, Fig. 5d–f, Fig. 7a,b |
| 무른 SE는 무엇을 바꾸나? | 황화물에 탄소성을 허용하면 **계면 인장 분포**가 낮은 쪽으로 옮겨가지만 **양극 전단 분포**는 거의 겹친다. 산화물에서는 탄성·탄소성 결과가 거의 겹친다. | [인쇄] p.8–9, Fig. 6c–f |

⛔ **기계적 균열 진전, 접촉면의 실제 분리, 산소 방출 속도는 계산하지 않았다.** 계면응력은 스택 압력이 아니며, 전단 12%는 NMC 파단변형률도 SE 항복변형률도 아니다. 원문에서 *discharge*는 양극의 **리튬 삽입**이지 기계적 탈압이 아니다.

## 0-1. ★ 고른 의도 대조

후보 N-128의 의도: “열화 (R7 쪽) — 고체전지 복합 양극의 결정립 수준 화학역학 계산 (카드에는 제목과 ‘결정립 화학역학’ 한 줄뿐 — 방법 · 값은 원문 확인 필요)”. 가리킨 곳은 `zhang2026_polymer_electrolyte_modeling_perspective` L125 ([F] 기록).

| 의도의 문장·확인 항목 | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| “고체전지 복합 양극의 결정립 수준 화학역학 계산” | **채움** | 기저면 확산, 조성 고유변형, 결정소성, 응력의 화학퍼텐셜 기여를 결합. NMC811/SE, 3D, 298 K, 정전류 [인쇄 p.2–3·12–14; SI p.8]. |
| “열화 (R7 쪽)” | **결함·상 열화는 채움, AM 파괴는 일부** | 결정립별 전단 → 산소 결핍 영역 → 활성물질·동역학 손실. 입계와 AM–SE 계면의 인장응력은 풀지만 균열의 생성·길이·파편 수는 안 푼다 [인쇄 p.3·7–8·13]. |
| 미세구조·경계·충방전·물성 | **보고된 범위 채움** | 구형 이차입자, 무작위 일차립, 입계 비교에서는 요소 두 층. 표면 법선 정유속, 방전 종지 3 V. SI Table S1 전 항목은 §3. 스택 압력, 외곽 기계 경계의 상세, 금형·진밀도 기반 압밀조건은 없음. 누른 채/뺀 뒤 측정 구분은 해당 없음. |
| 공개 코드로 식이 실제 어디 있는지 확인 | **일부** | 공개 태그와 연구 코드의 구분·접근 조건은 p.14–15에서 확인. 소스 본문/줄은 첨부되지 않아 일치·부재의 코드 판정은 보류(§4). |
| 가리킨 카드의 2차 인용 | **주제 일치** | [F]가 전한 한 줄에는 대조할 수치가 없다. 후보 표의 제목 철자 `chemomechanics`는 원제 `chemo-mechanics`와 다르다. L125 자체의 오기라고 단정하지 않는다. |

## 1. 한 줄 요약

결정립마다 다른 방향으로만 Li가 잘 움직이고 서로 다른 방향으로 격자가 늘어나므로, 이차입자의 평균 Li 함량 하나로는 내부 전단도 계면 인장도 정해지지 않는다. 이 논문은 전자를 **구조 열화의 경험적 분류**에, 후자를 **접촉 상실 구동력의 평가**에 썼다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Chuanlai Liu; Franz Roters; Dierk Raabe | *Nature Communications* 15:7970 (2024) | 10.1038/s41467-024-52123-w | Ni-rich LiNi₀.₈Mn₀.₁Co₀.₁O₂ (NMC811); 산화물·황화물·고분자 SE | 결정립 분해 3D 화학역학 FEM; 기존 실험·원자계산을 입력·비교에 사용 |

- 서지·소속 = 본문 첫 쪽. 접수 2024-02-09, 승인 2024-08-23, 온라인 출판 2024-09-12 [인쇄 p.1 쪽 그림]. SI 첫 쪽 소속 표기는 *Max-Planck-Institut für Eisenforschung GmbH* [인쇄 SI p.1].
- 보충 PDF: `96188dfa-128._Sup_Role_of_grain-level_chemo-mechanics_in_composite_cathode_degradation_of_solid-state_lithium_batteries.pdf`. SI p.1–7 = Fig. S1–S8, p.8 = Table S1, p.9–10 = 보충 참고문헌.
- p.1의 **393 Wh kg⁻¹**는 Ni-rich 양극/Li-metal 음극 전지의 *이론적* 비에너지, **7.8%**는 인용된 NMC811 부피 변화다 [인쇄 p.1]. 둘 다 이 RVE로 얻은 셀 성능값이 아니다.

## 3. 핵심 수치

### 3-1. 계산 조건 — 전기화학적 하중과 기계적 하중을 구분한다

| 항목 | 값·정의 | 위치 |
|---|---|---|
| 기하·조직 | 기본 비교는 지름 12 µm NMC811/ Li₆.₆La₃Ta₀.₄Zr₁.₆O₁₂. 구형 이차입자 지름 계열 2, 4, 8, 12 µm; 다결정의 일차립 지름 300 nm–1 µm. 단결정 비교 지름 2–12 µm. 같은 지름의 입자를 여러 개 맞대어 누르지 않는다. | [인쇄] p.3·5, Fig. 4a, Fig. 5d–f, SI Fig. S4 |
| 방위·입계 | 다결정은 무작위 배향 일차립 200개. 입계 수송 비교는 인접 결정립 사이 **요소 두 층**. \(D_{GB}/D_\mathrm{bulk}=0.05,0.1,0.2,1,5,10,20\). 방사 배향과 CT/EBSD 기반 생성은 문헌·전망이지 이 RVE 생성법이 아니다. | [인쇄] p.2–3·9–10, Fig. 6h, SI Fig. S1 |
| Li 점유율 | \(\theta=c_\mathrm{Li}/C_\mathrm{max}\). 각각 방전·충전 계산의 무응력 기준 **0.1·0.9**. 별도로 평균 점유율 **0.1·0.99**를 완전 탈리튬·리튬화 상태로 정의. | [인쇄] p.3–4·12, 식 (1)–(2) 부근 |
| 전류·전압 | \(n\) C는 실용 용량까지 \(1/n\)시간인 율. \(Q=203\) mAh g⁻¹, \(\rho_\mathrm{NMC}=4.78\) g cm⁻³. 표면 평균 전압이 3 V에 이르렀을 때의 방전용량을 \(Q\)로 정규화. 일정한 표면 유속; SE 안의 Li 이동과 집전체까지의 전자망은 풀지 않는다. | [인쇄] p.3–5·12, 식 (4)–(5) |
| 율·이력 | 전압 실험과 비교: 0.1, 0.5, 1, 2 C 대 0.2, 1, 2, 4 mA cm⁻². 크기 스윕: 0.25, 0.5, 1, 2, 5 C. 계면 이력 비교: 1 C로 3 V까지 방전 후 즉시 1 C 충전, 같은 \(\theta=0.2\)에서 비교. | [인쇄] p.5–6, Fig. 4a,e,f; SI Fig. S4 |
| SE 탄소성 민감도 | 기본은 등방 탄성. 별도 J2 비교에서 산화물 항복 2 GPa, 결정성 황화물 450 MPa, 비정질 황화물 200 MPa. 저자가 인용한 압입 문헌 범위는 산화물 2–3 GPa, 황화물 200–450 MPa. | [인쇄] p.8–9, Fig. 6c–f |
| 압밀 조건 | 외부 스택 압력 수치, 가압 경로, 유지 시간, 탈압, 재하, 기공률 측정 상태: [미확인]. Fig. 2a의 bipolar stack은 셀 개념도. Fig. 4·7의 GPa 축은 계산된 **응력**. | p.2–3·6·11–14; SI 전체 |

### 3-2. 물성 전사 — SI p.8 Table S1 **전체**

아래 두 표의 수치·열 순서·상태명은 모두 **[인쇄 · SI p.8 Table S1 글 층]**이다. 출처 번호는 **SI의 번호**다. 코드 예제의 값은 쓰지 않았다.

| 묶음 | 이름 순서 | 값 순서 | 단위·출처 |
|---|---|---|---|
| 화학 자유에너지 | \(k_B,T,F,E_1,E_{11}\) | 8.314; 298; 96485.3; −4.15×10⁵; 3.8×10⁴ | J mol⁻¹ K⁻¹; K; s A mol⁻¹; J mol⁻¹; J mol⁻¹. SI [1,3]. 기호는 \(k_B\)이나 본문도 **몰 기체상수**로 정의(p.12). |
| Li 자리 | \(C_\mathrm{max}\) | 49200 | mol m⁻³, SI [1,3] |
| 확산 | \(D_\mathrm{ref};D_0,D_1,D_2,D_3,D_4,D_5\) | 1×10⁻⁸; −17.94, 202.3, −782.6, 1483, −1362, 473.6 | SI [1,3]. 글 층의 \(D_\mathrm{ref}\) 단위는 `m⁻² s⁻¹`; 차원·그림 축 문제는 §11. |
| \(a,b\)축 격자 변화 | \(\nu^{a,b}_{0,1,2,3,4,5}\) | −6.56×10⁻⁶, 3.143×10⁻³, −4.885×10⁻², 0.2774, −0.3405, 0.1302 | 변형률 함수 계수, SI [1,4,5] |
| \(c\)축 격자 변화 | \(\nu^c_{0,1,2,3,4}\) | −5.157×10⁻², 0.6483, −1.569, 1.512, −0.5208 | 변형률 함수 계수, SI [1,4,5] |
| 기저면 슬립 | \(\dot\gamma_0,n,g_0,g_\infty,a\) | 1×10⁻³, 20, 39, 86, 2.25 | s⁻¹, 무차원, MPa, MPa, 무차원. SI [6] |
| 경화 | \(h_0,h_{\alpha\beta}\) | 75, 1 | 표 글 층에는 양쪽 모두 MPa. 식 (16)과의 단위 대조는 §11. |

| 소재·상태 (표의 표기) | 강성 성분 순서 | 값 (Pa) | SI 출처 |
|---|---|---|---|
| NMC811 lithiated | \(C_{11},C_{33},C_{44},C_{12},C_{13}\) | 1.95×10¹¹, 1.77×10¹¹, 7.41×10¹⁰, 1.34×10¹¹, 1.19×10¹⁰ | [7–9] |
| NMC811 delithiated | 같은 순서 | 2.8×10¹¹, 1.8×10¹⁰, 1.5×10¹⁰, 7.5×10¹⁰, 0.8×10¹⁰ | [8,9] |
| Oxide electrolyte | \(C_{11},C_{12},C_{44}\) | 1.97×10¹¹, 8.03×10¹⁰, 5.81×10¹⁰ | [10,11] |
| Sulfide electrolyte | 같은 순서 | 3.87×10¹⁰, 1.58×10¹⁰, 1.14×10¹⁰ | [12] |
| Polymer electrolyte | 같은 순서 | 1.31×10⁹, 5.35×10⁸, 3.88×10⁸ | [13] |

등방 SE에 한해 \(\lambda=C_{12},\,G=C_{44},\,E=G(3\lambda+2G)/(\lambda+G)\)로 읽으면 산화물 **약 150**, 황화물 **29.4**, 고분자 **1.00 GPa** [카드 산술 · SI Table S1]. Fig. 4f의 가로축에 대응한다. SI [10,11]은 LLZO·titanate 물성 문헌, [12]는 sulfide glasses, [13]은 PVC–PEO계 문헌이다 [인쇄 SI p.9–10]. 이 출처 이름이 모든 계산 SE의 정확한 화학 조성 또는 LPSCl의 물성이라는 뜻은 아니다.

### 3-3. Fig. 3 — 확산, 격자 변화, 전단, 계면 인장은 같은 관측량이 아니다

아래 §3-3–3-6의 **근삿값은 해당 행에 적은 크롭**에서 곡선 중심·점 중심·축 눈금 사이를 선형 보간한 **[판독]**이다. 오차는 읽기 폭이지 반복 계산의 표준편차가 아니다. 색 범위·조건·본문 수치는 [인쇄]로 구분한다.

| 패널 | 읽은 값과 비교 조건 | 읽는 데 쓴 눈금·한계 |
|---|---|---|
| Fig. 3a (p.4) | \(D_\mathrm{Li}\) 모델선은 \(\theta\approx0.1\)에서 약 0.6, 0.2에서 약 3, 0.4 부근 최고 약 15, 0.6에서 약 12, 0.8 이상에서 약 1 이하(그림 세로축 수치). NMR 점들은 중간 농도에서 높고 양 끝 쪽에서 낮다. 본문은 Li 함량 80% 초과에서 두 자릿수 차수 이상 하락한다고 서술 [인쇄 p.5]. | [판독] Δθ=0.2, Δ세로=5, ±0.02·±0.5. 낮은 값들의 **비율**은 이 선형 축에서 정밀 판독 불가. 단위는 §11. |
| Fig. 3b | \(a,b\)는 리튬화하며 최대 2% 증가; \(c\)는 처음 약 4%까지 팽창 후 \(\theta>0.37\)에서 감소해 1.95% [인쇄 p.5·14]. 중간 \(\theta\approx0.6\)에서 \(a\) 약 1.0–1.2%, \(c\) 약 3.3–3.5%; 두 선은 끝부분 \(\theta\approx0.9–1.0\)에서 가까워진다. | [판독] Δθ=0.2, Δ변형=1%p, 약 ±0.03·±0.15%p. |
| Fig. 3c | 막대 높이는 \(C_{11},C_{33},C_{44},C_{12},C_{13}\) 순서에서 **주황** 약 195, 177, 74, 134, 12 GPa, **파랑** 약 280, 18, 15, 75, 8 GPa. **그림 범례**는 파랑=fully lithiated, 주황=fully delithiated [인쇄 Fig. 3c]. SI 표의 상태 배정은 반대(§11). | [판독] 100 GPa 눈금, 막대 끝 약 ±4 GPa. 물성 전사는 그림이 아닌 Table S1 기준. |
| Fig. 3d–g | 등방·상수 물성 방전 / 단결정 방전 / 다결정 방전 / 다결정 충전. 방전 시 Li-rich 외피와 Li-poor 중심; 충전은 농도 대비가 반대. 단결정의 방향성 있는 전단과 달리 다결정은 결정립 주변으로 전단이 집중한다. \(\theta\) 0.1–1, 전단 0–0.2, 최대주응력 0–1.5 GPa는 **색 축** [인쇄 Fig. 3d–g]. | 절단면의 색 끝을 전 체적 최댓값이나 파괴응력으로 사용하지 않는다. |
| Fig. 3h | 1 C 방전선은 \(\theta\approx0.1,\ V\approx4.25\) V에서 출발. 3 V 근방 마지막 \(\theta\): 등방 약 0.88, 단결정 약 0.77, 다결정 약 0.71. 다결정 충전선은 반대 방향으로 \((0.90,\sim3.6\rm\,V)\)에서 \((0.38,\sim4.25\rm\,V)\)로 간다. **등방 대비 정규화 용량 손실 0.12·0.18**(단·다결정)은 저자가 명시한 값 [인쇄 p.5]. | [판독] Δθ=0.2, ΔV=0.3 V, ±0.015·±0.04 V. 가로축은 정규화 용량이 아니라 \(\theta\). |
| Fig. 3i | 1 C·평균 \(\theta=0.5\). **표면에서 안쪽으로**: 단결정 방전 전단 약 0.055 → 0.02(약 2 µm) → 거의 0(6 µm); 다결정 방전 약 0.10 → **0.12(약 1.5 µm에서 최대)** → 0.015; 다결정 충전 첫 점 약 0.14 → 0.06(약 2 µm) → 거의 0. 외곽 우세가 꼭 표면 자체에서 최대라는 뜻은 아니다. | [판독] Δ거리=1 µm, Δ전단=0.04, 약 ±0.2 µm·±0.006. |
| Fig. 3j | 같은 조건, 계면 최대주응력. 분포 중심은 등방 방전 약 0.2, 단결정 방전 약 0.5–0.6, 다결정 방전 약 0.35–0.45, 다결정 충전 약 1.5–1.7 GPa. 충전 분포의 위 수염은 약 3.8 GPa, 아래 수염은 0 아래까지 간다. | [판독] 2 GPa 눈금, 중심 약 ±0.12, 수염 ±0.2 GPa. 수염을 전체 최솟값·최댓값으로 정의한 문구는 없음. |

### 3-4. Fig. 4 — 율·크기에 민감한 용량과, 저율에서도 남는 인장

| 패널 (p.6) | 특징점·계열 | 눈금·판독 오차 |
|---|---|---|
| Fig. 4a | 12 µm 다결정. 0.1/0.5/1/2 C 순서로 **모델**의 3 V 근처 끝 용량 약 0.99/0.86/0.67/0.53, **실험점** 끝은 약 0.98/0.81/0.69/0.49. 시작 전압은 모델 약 4.25 V, 가장 느린 실험은 약 4.5 V. 율 증가에 따른 순서는 같지만 곡선 전체가 일치하지는 않는다. | [판독] 용량 0.2, 전압 0.3 V 눈금; ±0.02·±0.05 V. 실험은 ref. 62 (Tan et al., *Science* 373, 1494–1499 (2021) · 제목 *Carbon-free high-loading silicon anodes enabled by sulfide solid electrolytes* — 모델의 LLZTO 산화물 SE 와 다른 계 [인쇄 p.16]). 벡터 좌표 끝점: 실험 0.97 / 0.81 / 0.68 / 0.48 · 모델 0.1 · 0.5 C 0.99 · 0.86 [메인 세션 대조 2026-11-30]. |
| Fig. 4b | 다결정의 용량 등고선. 지름 2 µm는 5 C까지 고용량 쪽, 약 12 µm·5 C는 약 0.4, 8 µm·5 C는 약 0.55–0.60. 0.90 등고선은 율 증가에 따라 더 작은 지름으로 이동한다. | [판독] 크기 2 µm, 색 0.1, 율 1 C 눈금, 약 ±0.5 µm·±0.04. |
| Fig. 4c | 1 C, 점 하나는 국소 상태. \(\theta\approx0.2,0.6,0.95\)에서 단결정 점군의 전단 상단은 대략 0.02, 0.08–0.10, 0.12; 다결정은 중간 \(\theta\)에서 0.3을 넘는 점이 있고 양 끝에도 넓은 산포가 남는다. 같은 농도만 지정해 다결정 전단을 예측할 수 없다. | [판독] Δθ=0.2, Δ전단=0.1, 점군 가장자리 ±0.02–0.04; 통계적 상한 아님. |
| Fig. 4d 위 | 두 조직 모두 5 C에서 외곽 \(\theta\approx1\), 약 1 µm 안쪽에서 0.45 전후, 중심에서 약 0.1. 1 C는 외곽 약 0.7에서 중심 약 0.13–0.16, 0.25 C는 약 0.5–0.56에서 약 0.25로 간다. 조직 차이보다 율 차이가 큰 평균 농도선. | [판독] 거리 1 µm, 농도 0.5 눈금, ±0.15 µm·±0.03. |
| Fig. 4d 중·하 | 다결정 0.25/1/5 C의 외곽 전단 약 0.06/0.08/0.09; 중심은 약 0.02/0.01/0. 다결정 0.25 C는 중간 거리에도 약 0.05를 유지. 단결정의 같은 율 외곽 약 0.025/0.055/0.09, 중심은 모두 거의 0. 빠른 방전에서는 단결정도 무결함으로 남지 않는다. | [판독] 거리 1 µm, 전단 0.02 눈금, ±0.2 µm·±0.005. |
| Fig. 4e | \(\theta=0.2\), NMC/LLZO. 다결정 0.25·5 C 모두 평균 점 약 0.55 GPa, 수염 약 −1.3~+2.4 GPa. 단결정 평균은 각각 약 0.75·0.85 GPa, 수염 약 −1.3~+2.6 및 −0.7~+3.1 GPa. 저율은 계면 인장 분포를 없애지 않는다. | [판독] 2 GPa 눈금, 평균 ±0.1, 수염 ±0.2 GPa. |
| Fig. 4f | 1 C, \(\theta=0.2\). 가로축 고분자/황화물/산화물 약 1/30/150 GPa. 방전 계면응력은 약 0.04/0.26/0.38 GPa, 충전 시 약 0.04/0.35/0.56 GPa. 산화물 **본문값**은 0.378/0.580 GPa [인쇄 p.6]. 오른쪽 축 벌크 응력은 고분자에서 약 +0.5 GPa, 황화물에서 약 −0.2 GPa, 산화물에서 약 −1.5~−1.8 GPa. | [판독] 가로 40 GPa, 왼쪽 0.2 GPa, 오른쪽 0.8 GPa 눈금; 각각 ±3, ±0.015, ±0.08 GPa. 좌·우 축을 바꾸면 해석도 뒤집힌다. |

### 3-5. Fig. 5 — 산소 결핍상, 활성물질 손실, 동역학 손실

- **메커니즘과 계산의 경계**: Fig. 5a는 전위 주위 격자 변형 → 산소 공공 형성에너지 저하 → 전이금속 이동·spinel/rock-salt 구조라는 해석도다. Fig. 5b의 빨강은 **방전 후 전단이 12%를 넘은 영역**이지 산소 원자를 직접 세어 얻은 상이 아니다 [인쇄 p.3·6–7·13]. 원자계산 ref. 4는 **Li-rich layered oxide**, Fig. 5c의 X선 자료 ref. 5도 Li-rich 계열이다 [인쇄 p.15]. 10% 인장과 12% 소성전단은 서로 다른 변형량이다.
- **Fig. 5c [판독, p.7]**: 세로축은 입자 가장자리로부터의 정규화 거리(0=표면, 1=중심). 거리 약 0/0.2/0.5/1에서 모델 검정선은 위 축 산소 공공 분율 약 30% 이상/15% 안팎/3–5%/0% 근방, X선 표지는 아래 축 Mn³⁺ 분율 약 24–25%/14%/12–13%/12% 근방이다. 눈금은 거리 0.2, 위 축 10%p, 아래 축 4%p; 판독 폭 약 ±0.03, ±2%p, ±0.6%p. 비교 대상은 **깊이 방향 경향**이며, 두 축의 백분율이 같은 양은 아니다. 문턱 선택에 이 분포가 쓰여 독립 검증으로도 볼 수 없다.
- **Fig. 5d–f [판독, p.7]**: 아래 튜플은 지름 **(2, 4, 8, 12 µm)** 순서. 가로축 정수 1 C(패널 e는 2 C), 세로축 d,f 0.1, e 0.05; 점 중심 판독 폭 d,f ±0.01, e ±0.006. 모두 정규화량이다.

| 율 | d: 총 용량 손실 | e: 활성물질 손실 | f: 동역학 손실 |
|---|---|---|---|
| 약 1 C | (0.08, 0.10, 0.21, 0.24) | (0.07–0.08, 0.08, 0.10, 0.11) | (거의 0, 0.025, 0.10, 0.13) |
| 약 2 C | (0.07–0.08, 0.10, 0.21, 0.28) | (0.065, 0.08, 0.10, 0.13) | (거의 0, 0.025, 0.11, 0.16) |
| 5 C | (0.095, 0.16, 0.39, 0.48) | (0.09, 0.13, 0.16, 0.19) | (거의 0, 0.025, 0.23, 0.29) |

[카드 산술 · Fig. 5e,f 판독] 12 µm·5 C에서 \(0.19+0.29\simeq0.48\), 8 µm·5 C에서 \(0.16+0.23\simeq0.39\). 큰 입자의 열화는 **비활성 영역 자체보다 큰 용량 손실**을 일으킬 수 있다는 것이 저자의 경로 차단 해석이다. p.8은 큰 입자의 총손실을 1–5 C에서 0.2–0.4로 요약하지만 가장 큰 지름의 마지막 점은 그보다 높다. → 메인 세션 (PDF 벡터 좌표 · 축 글자 중심으로 눈금 맞춤): d 표 값은 모두 ±0.01 안 (12 µm · 5 C = 0.477). f 는 2 µm ≈0.01, 4 µm ≈0.03 (모든 율), 1 C 의 8 · 12 µm ≈0.11 · 0.14 로 표보다 약 0.01 높다 (판독 폭 경계). e + f 검산: 12 µm · 5 C 0.188 + 0.292 = 0.480 ↔ d 0.477 · 8 µm 0.166 + 0.229 = 0.395 ↔ d 0.392 [메인 세션 대조 2026-11-30].

**실험 표지와 모델선을 분리할 것.** Fig. 5e의 실험은 9/11/16 µm [인쇄 범례]; 저자는 충전율 0.5→6 C에서 활성물질 손실 8.5→16%, 입자 크기 16→11 µm에서 **셀 capacity fading** 22.1→16.6%를 문헌으로 소개한다 [인쇄 p.8]. 실험 손실에는 입계 파괴로 전기적으로 고립된 물질도 포함되고, 셀의 용량 감소에는 Li inventory·plating도 기여할 수 있다. 계산의 방전 후 산소 결핍 분율과의 비교는 **정성적**이다.

### 3-6. Fig. 6–7 — 물성 민감도와 운전 영역

| 패널 | 무엇이 변하고 무엇이 남는가 | 근거·판독법 |
|---|---|---|
| Fig. 6a,b | 1 C, \(\theta=0.5\). 완전 리튬화/탈리튬 강성을 각각 고정해 비교하면 저자 보고 **평균** 전단 0.09→약 0.03 [인쇄 p.8]. 전단 히스토그램 **봉우리 위치**도 약 0.09→0.025(빈도 약 0.065→0.07); 0.25 이상 꼬리는 낮다. 계면응력 봉우리는 두 경우 모두 약 +0.5 GPa(빈도 약 0.16–0.17), 분포는 0 양쪽에 걸친다. | [판독 Fig. 6b, p.9] 전단 0.1, 빈도 0.02; 응력 1 GPa, 빈도 0.05 눈금; 약 ±0.01, ±0.005, ±0.1 GPa. Fig. 6a의 탄성률 색 범위 18–260 GPa [인쇄]. |
| Fig. 6c,d | LLZO 탄성 대 J2(2 GPa). 전단의 기점 0, 봉우리 약 0.09(빈도 약 0.065), 약 0.25 이후 낮은 꼬리까지 거의 겹친다. 계면응력도 약 +0.5 GPa 봉우리(약 0.17), 약 −1~+2 GPa에 걸친 주 분포가 겹친다. | [판독 Fig. 6d] 눈금·오차는 Fig. 6b와 같음. |
| Fig. 6e,f | 황화물 탄성/450 MPa/200 MPa의 NMC 전단 봉우리는 모두 약 0.09(빈도 약 0.10), 0.2 이상은 낮다. 계면응력 봉우리는 순서대로 약 +0.23/0/−0.25 GPa, 빈도는 약 0.22/0.19/0.28. **전해질 항복은 두 분포 중 계면 쪽을 선택적으로 바꾼다.** | [판독 Fig. 6f] 전단 0.1, 계면응력 0.5 GPa, 빈도 0.03 또는 0.1 눈금, 약 ±0.01·±0.06 GPa·±0.015. |
| Fig. 6g,i | \(D_{GB}=0.1D_\mathrm{bulk}\)인 단면에는 뚜렷한 Li-rich 외곽, \(10D_\mathrm{bulk}\)에는 더 균질한 내부. 둘 다 계면 인장 띠가 남는다. | [인쇄] 계수·색 축 Fig. 6g,i. 단면의 픽셀 면적을 체적분율로 세지 않음. |
| Fig. 6h | 1 C 전압–용량선은 약 4.25 V에서 함께 출발해 낮은 \(D_{GB}\) 순으로 먼저 종지에 이른다. \(D_{GB}/D_\mathrm{bulk}\)=0.05/0.1/0.2/1/5/10/20의 마지막 정규화 용량 약 **0.48/0.55/0.62/0.68/0.93/0.96/0.98**. 큰 배수들 사이에는 증가폭이 줄어든다. 저자 서술은 5배로 올리면 용량 20% 증가, 1/5로 내리면 8% 감소 [인쇄 p.10]. | [판독 Fig. 6h] 용량 0.2, 전압 0.4 V 눈금; 마지막 표시점 ±0.015·±0.05 V. 서술 대비는 §11. |
| Fig. 6j | 0.1배/10배의 양극 전단 봉우리 약 0.06/0.04, 높이 약 0.05/0.08, 빠른 입계에서 높은 전단 꼬리가 줄어든다. 계면 최대주응력은 둘 다 약 +0.4~+0.6 GPa에 봉우리, 빈도 약 0.15–0.17. | [판독] 전단 0.1, 응력 1 GPa, 빈도 0.02/0.05 눈금; 약 ±0.01·±0.1 GPa·±0.008. |
| Fig. 7a | 이방 확산에 의한 **동역학 손실 0.1** 경계. 1/2/5 C에서 경계 지름 약 8–9/6/3.7–3.9 µm. 단·다결정 두 선은 가깝다. 작은 지름 쪽이 이 지표의 허용 영역이다. | [판독 p.11] Δ율=1 C, Δ지름=3 µm, 약 ±0.15 C·±0.3 µm. p.10의 9 µm·1 C → 4 µm 미만·5 C, 같은 90% 사용 가능 용량은 저자 요약 [인쇄]. |
| Fig. 7b | **전위 관련 활성물질 손실 10%**의 다결정 경계 지름은 1/2/5 C에서 약 8.3/7.1/2.5 µm. 단결정은 오른쪽 위 별표로 구별되며 다결정과 같은 연속 경계선이 없다. 특히 5 C에서 Fig. 7a의 약 3.8 µm 경계를 두 손실의 공통 경계로 쓰면 안 된다. | [판독 p.11] 같은 눈금·오차. 별표를 미제공 단결정 곡선으로 외삽하지 않음. |
| Fig. 7c | 가로=계면 인장응력, 세로=NMC 벌크 응력. (계면, 벌크) GPa: 고분자 다결정 약 (0.04, +0.4~+0.6), 단결정 (0.02, 0~+0.13); 황화물 다결정 (0.28–0.33, −0.1~−0.2), 단결정 (0.29–0.41, −0.3~−0.4); 산화물 다결정 (0.5–0.57, −1.0~−1.75), 단결정 (0.72–0.93, 약 −1.0). 부드러운 SE가 계면 인장은 낮춰도 양극 벌크 인장을 동시에 최소화하지는 않는다. | [판독 p.11] 가로 0.2, 세로 1 GPa 눈금, 약 ±0.02·±0.08 GPa. 점은 0.25–5 C [인쇄 캡션]; 점마다 특정 율을 역배정할 수 없음. |
| Fig. 7d | a=이방성·수송, b=결함 유발 구조 열화, c=균열·접촉 상실의 개념도. 저자는 산화물–고분자 hybrid를 **제안**한다. | [인쇄 p.10–11] hybrid 자체의 조성별 계산·최적값은 없음. |

### 3-7. SI가 추가로 확인해 주는 것

- **Fig. S1**: 입계층 없는/있는 RVE의 한 쌍 [인쇄 SI p.1]. 형상 생성 도구, seed, 입계층의 물리적 nm 두께는 제시하지 않는다.
- **Fig. S2**: GITT 검정선과 정규용액 맞춤 빨간점. 가로축은 \(\theta\)가 아닌 **\(1-\theta\)**. 가로 0 근처, 0.5, 1 근처의 전압은 약 3.1, 3.85–3.90, 4.4 V [판독 · 쪽 그림 (크롭 아님), SI p.2, 가로 눈금 0.2·세로 0.3 V, ±0.02·±0.05 V]. 동적 방전 곡선의 정확도를 이 평형 맞춤만으로 검증한 것이 아니다.
- **Fig. S3**: 인용 원자계산의 인장 0/2/4/6/8/10% [인쇄 SI p.3]. 막대는 대략 1.07/1.02/0.97/0.91/0.84/0.21 eV [판독 · 쪽 그림 (크롭 아님), 0.3 eV 눈금 사이 막대 끝, ±0.015 eV]. **본문 p.6의 양 끝값은 1.06→0.24 eV [인쇄]**.
- **Fig. S4**: 각 율에서 지름을 바꾼 전압선. 0.25 C에서 지름 12 µm도 종지용량 약 0.94, 1 C에서 약 0.71, 5 C에서 약 0.39; 5 C에서 8/4/2 µm는 약 0.58/0.89/1.0 [판독 · 쪽 그림 (크롭 아님), SI p.3, 용량 눈금 0.2, ±0.03]. **Fig. S5**는 단결정 용량 지도; 0.99/0.90/0.81/0.71/0.61/0.50/0.40 등고선 표기 [인쇄 SI p.4].
- **Fig. S6·S7**: 다결정과 단결정을 같은 지름 12 µm, 평균 \(\theta=0.4\), 0.25/1/5 C에서 비교. 농도, 기저면 전단, 최대주응력, von Mises 응력을 **각기 다른 행**으로 표시. 전단 0–0.15, 최대주응력 0–1.5 GPa, von Mises 0–4 GPa 색 축 [인쇄 SI p.5–6]. 계면 개구 위험을 등가응력 지도로 대체하지 않는다.
- **Fig. S8**: 12 µm, 1 C 방전, \(\theta=0.6\). 기준 형상/실제 변형 형상/변위 **10배 확대** 형상을 분리 [인쇄 SI p.7]. 마지막 열을 실제 입계 틈 크기로 읽지 않는다.

## 4. ★ 방법

### 4-1. RVE와 경계 조건

1. **시편을 누르는 실험이 아니라 계산 영역을 만든다.** 균일한 연속 SE에 NMC811 구 하나를 매립한다. 기본 다결정은 무작위 배향이며, 등방·상수 물성 입자와 이방 단결정을 대조군으로 둔다. 탄소 바인더를 통해 집전체에 연결되어 전기적 중성을 유지한다고 가정한다 [인쇄 p.2–5, Fig. 2c·3d–g]. 결정립 경계를 갖는 것과 **마찰·분리할 수 있는 서로 다른 입자**를 갖는 것은 다르다.
2. **화학 경계**: 반응 표면의 단위 외향 법선 \(\mathbf n\)에 대해 \(R=-\mathbf n\cdot\mathbf j_r\) (4). 일반화 Butler–Volmer 반응을 설명하지만 실제 이 연구의 구동은 정전류, 즉 \(R=nQ\rho V_\mathrm{NMC}/A_\mathrm{NMC}\) (5)의 일정한 표면 유입/유출이다. 전압은 구 표면 전체의 평균 [인쇄 p.12]. SE 수송장·전극 두께 방향 전류 불균일을 푸는 전지 모델이 아니다.
3. **기계 경계**: Li 수송보다 변형 완화가 빠르다고 보아 매 순간 \(\nabla\cdot P=0\). 무응력 조성은 §3-1. RVE 밖의 지정 변위, 주기성, 가해진 외압의 수치가 주어지지 않는다. 약형에 외력이 명시되지 않았다는 이유로 **스택 압력 0 MPa**라고 기록할 수 없다.
4. **실험의 역할**: GITT→무응력 화학퍼텐셜; 고체 NMR hop rate→기저면 확산; operando synchrotron XRD→축별 격자 간격; 압입·제일원리 문헌→탄성·슬립 강도 [인쇄 p.5·14; SI Table S1]. 이 논문이 자체 금형·롤·벽 시편을 만들어 압밀 시험했다는 보고는 없다.

### 4-2. 지배식과 결합 방향

| 식·위치 [인쇄] | 식의 꼴 | 해석 |
|---|---|---|
| (1)–(3), p.12 | \(\psi(c,F)=\psi_\mathrm{chem}(c)+\psi_\mathrm{mech}(c,F)\); \(C_\mathrm{max}\dot\theta=-\nabla\cdot j+R\); \(\nabla\cdot P=0\). | 반응–확산과 역학을 같은 자유에너지에서 연결. \(P\)는 제1 Piola–Kirchhoff 응력. |
| (6)–(8), (28), p.12·14 | \(\psi_\mathrm{chem}/C_\mathrm{max}=k_BT[\theta\ln\theta+(1-\theta)\ln(1-\theta)]+E_1\theta+E_{11}\theta^2\). \(j=-C_\mathrm{max}M\nabla\mu\); \(\mu=k_BT\ln[\theta/(1-\theta)]+E_1+2E_{11}\theta+\mu_\mathrm{mech}\). \(\mu_\mathrm{chem}=-FV_\mathrm{OC}+\mu_\mathrm{Li}^a\). | GITT의 Li-metal 기준 OCV를 응력 없는 정규용액식에 맞춘다. 저자는 Cahn–Hilliard reaction–diffusion이라 부른다. 인쇄 자유에너지에 별도 농도 구배 계수·계면에너지 항이 주어진 것은 아니다. |
| (9)–(12), (32)–(33), p.12–14 | \(F=\nabla\chi=F_eF_cF_p\), \(F_c=I+V_c\); 결정축에서 \(V_c=\mathrm{diag}(\nu^a,\nu^b,\nu^c)\). \(a,b\)축에는 0–5차, \(c\)축에는 0–4차의 계수(Table S1). | 농도에서 축별 변형이 결정된다. **등방 부피 팽창 하나**로 대치하면 인접 결정립 사이의 부정합을 잃는다. 식 (32)의 글 층 둘째 차수 항은 기호가 불명료하므로 계수는 SI 열 이름으로 식별했다. |
| (13)–(15), p.13 | \(\dot F_p=L_pF_p\), \(L_p=\sum_\alpha\dot\gamma^\alpha m^\alpha\otimes n^\alpha\), \(\dot\gamma^\alpha=\dot\gamma_0\lvert\tau^\alpha/g^\alpha\rvert^n\operatorname{sgn}(\tau^\alpha)\). | 기저면 슬립계의 방향과 법선, 분해전단응력으로 국소 슬립률 계산. 개별 전위선을 추적하지 않는다. |
| (16), p.13 | 계 \(\beta=1,2,3\)의 전단률에 \(h_0\lvert1-g^\beta/g_\infty\rvert^a\operatorname{sgn}(1-g^\beta/g_\infty)h_{\alpha\beta}\)를 곱해 \(\dot g^\alpha\)에 기여. \(g_0\)에서 \(g_\infty\)로 접근. | 초기 슬립저항·포화저항·경화율은 서로 다른 양이다. 공개 소스와 대조할 때 전단률의 부호/절댓값과 계간 상호작용까지 확인해야 한다. |
| (17)–(21), p.13 | \(\psi_\mathrm{mech}=\tfrac12 E_e:C:E_e,\ E_e=\tfrac12 F_c^T(F_e^TF_e-I)F_c,\ S=C:E_e,\ P=F_eF_cSF_p^{-T}\). \(\mu_\mathrm{mech}=-(F_cS):(\partial V_c/\partial\theta)/C_\mathrm{max}\). | 조성이 응력을 발생시킬 뿐 아니라 응력과 격자변형의 조성 미분이 \(\mu\)와 유속에 **되먹임**된다. 기준 계산의 \(C\)는 완전 리튬화 값 고정(p.5); \(C(\theta)\)를 매 순간 보간한 계산이 아니다. |
| (22), p.13 | \(E_O[V_O]=E_\mathrm{total}[V_O]-E_\mathrm{total}[P]+\mu_O\); 산소 기준은 기체 O₂. | 공공이 있는/없는 초격자 에너지 차는 **인용 원자계산의 근거**. RVE 각 요소에서 DFT를 반복하지 않는다. 국소 소성전단 >12%를 산소 결핍 분류에 쓴다. |
| (29)–(31), p.14 | \(M=D/(k_BT)\), 결정 좌표에서 \(D=\mathrm{diag}(D_\mathrm{Li},D_\mathrm{Li},0)\), \(D_\mathrm{Li}=D_\mathrm{ref}\exp(\sum_{i=0}^5D_i\theta^i)\). | 기저면 밖 확산을 0으로 두며, 결정 배향에 따라 공간 좌표에서 수송 방향이 달라진다. 전위 self-stress에 의한 별도 pipe diffusion은 없다. |

### 4-3. 수치 풀이, 맞춤, 검증

- **공간·시간 이산화 [인쇄 p.13–14, 식 (23)–(27)]**: 운동량 약형 \(\int_{B_0}\nabla\delta\chi:P\,dx=0\); 수송 약형 \(\int_{B_0}[(\dot\theta-R/C_\mathrm{max})\delta\mu+(M\nabla\mu)\cdot\nabla\delta\mu]\,dx=0\). 조성 대신 **화학퍼텐셜**을 독립장으로 두고 semi-analytical inversion을 쓴다. \(\chi,\mu\)의 FE 형상함수로 절점 잔차 \(R_i^\mathrm{mech},R_i^\mathrm{chem}\)를 만든다. 시간 미분은 backward Euler.
- **비선형·선형 풀이 [인쇄 p.13–14]**: 매 시간 증분에서 두 장을 staggered iteration으로 자기일관되게 갱신. 변형 분해·응력은 two-level iterative predictor–corrector. 역학은 inexact Newton + critical-point secant line search, 수송은 Newton + backtracking line search. 두 Newton 단계 안쪽은 flexible GMRES + smoothed-aggregation algebraic multigrid 전처리. DAMASK v2.0.2에 연구진이 개발한 **PETSc 병렬 유한요소 풀이**다. spectral solver 사용이라는 보고가 아니다.
- **맞춤과 대조를 구분**: \(E_1,E_{11}\)은 OCV, \(D(\theta)\)는 NMR, 축별 \(\nu(\theta)\)는 XRD에 맞춘 함수다. 12% 문턱은 원자계산의 변형 민감도와 **산소 결핍의 공간분포에 대한 맞춤**을 함께 써 선택했다 [인쇄 p.3·13–14]. 별도로 Fig. 4a는 ref. 62의 율별 전압 곡선과 비교한다. Fig. 5e의 여러 문헌 손실은 파괴·사이클 조건까지 같은 검증이 아니다. 전 파라미터를 한 실험에 역추정한 것이 아니다.
- **비용·재현성**: 3D와 일차립 수·입계의 요소 층 수는 보고하지만, 요소·절점 수, \(\Delta t\) 값, 잔차 허용오차, CPU 수·시간·메모리·격자 수렴 결과는 [미확인]. “large-scale parallel”을 계산비용 수치로 바꾸지 않는다.

### 4-4. 이 묶음의 네 질문 (i)–(iv)

| 질문 | 원문이 실제로 뒷받침하는 답 |
|---|---|
| (i) 단단한 구·점접촉 DEM의 한계 문장? | **없음.** DEM을 사용하거나 점접촉 유효범위를 시험하지 않았다. “An in-house large-scale parallel finite element solver, using the PETSc numerical library, was developed to discretize the model and efficiently solve the coupled governing equations” (p.2, 인용번호 생략)는 **FEM 선택**이지 DEM에 대한 비판이 아니다. |
| (ii) 소성·큰 변형의 어려움, 우회·비용? | 저자는 여기서 필요한 이유를 “large volume change induced by Li intercalation in Ni-rich NMC cathodes” (p.2)라고 쓴다. NMC에는 유한변형 결정소성, SE에는 기본 등방 탄성, 별도 시험의 등방 J2 소성을 썼다. 분말의 재배열·마찰·다중 접촉 소성을 넣기 어렵다는 설명이나 연화 DEM 우회는 없다. 비용은 §4-3의 보고 범위까지. |
| (iii) 차원·전이? | “A three-dimensional representative volume element is employed to describe the composite cathode microstructure” (p.2). 그림은 이 3D 물체의 절단·투시 표현. 2D→3D 전이 근거나 보정계수 없음. |
| (iv) 압력을 뺄 때? | **없음.** 원문의 “a constant Li flux into or out of the NMC secondary particle” (p.3)는 전기화학적 삽입·탈리. Fig. 4f의 이력은 전류 방향 전환이지 압력 해제에 따른 springback이 아니다. |

### 공개 코드 대조 (DAMASK v2.0.2 · 태그 커밋 7f0275eb)

**먼저 재현 가능한 것의 범위:** 다음은 *Code availability*의 문장 그대로다(쪽 넘김·행 나눔만 이음, p.14–15).

> The open-source code for DAMASK v2.0.2 version is available at https://github.com/damask-multiphysics/DAMASK/tree/v2.0.2. The specific code used in this study can be accessed at https://git.damask-multiphysics.org (branch: plasticity_chemo_mechanics, commit: a987e05f8241fb1ef7d8ff913769ea09ac2cd1a3) with the permission of Max-Planck-Institut für Eisenforschung GmbH. Access to the repository requires registration via email at damask-CLA@mpie.de and approval of the Contributor Licence Agreement, available at https://damask-multiphysics.org/_static/DAMASK_CLA.pdf.

공개 태그 커밋 `7f0275eb`와 아래 **조사할 파일명**은 [F] 메모 출처다. 이 호출에는 `/home/user/damask-multiphysics/damask`의 소스 글이나 줄 번호가 없다. 따라서 **연구 구현의 지정 위치가 승인 가지라는 사실**과 **개별 식이 공개 태그에 없다는 소스 조사 결과**를 구분한다. 후자는 이번에 확정하지 않았다.

| 원문 식 번호 · 이름 | 공개 태그의 파일 · 줄 | 같음 / 닮음(차이) / 없음의 판정 |
|---|---|---|
| (13)–(16) 기저면 유동·포화 경화 | `src/plastic_phenopowerlaw.f90`; 줄 대조 보류(API) | 포화 접근항, 분해전단의 부호, 슬립률 절댓값, 계간 경화행렬을 대조할 자리. **같음 미판정**. |
| (14), (17)–(20) 슬립계·탄성 대칭 | `src/lattice.f90`, `src/homogenization*.f90`; 줄 미제공 | 결정학적 기저를 표현하는 기능과 NMC 전용 물성은 구별. Table S1의 상수까지 같다는 근거 없음. |
| (2), (7)–(8), (29)–(31) 화학퍼텐셜·이동도·기저면 Li 확산 | `src/hydrogenflux_cahnhilliard.f90`, `src/vacancyflux_cahnhilliard.f90`; 줄 미제공 | [F]상 **형식 비교 후보**는 H·공공 수송이다. Li의 \(D(\theta)\), 표면 반응, 기저면 텐서가 있다는 증거로 쓸 수 없다. |
| (10)–(12), (21), (32)–(33) 조성 변형·응력 기여 | `src/kinematics_hydrogen_strain.f90`, `src/kinematics_vacancy_strain.f90`; 줄 미제공 | 농도→고유변형이라는 **유사성 후보**. NMC 축별 보간·\(\mu_\mathrm{mech}\)까지 같은지 미판정. |
| (23)–(27) 결합장 PETSc FEM | `src/DAMASK_spectral.f90`, `src/spectral_*.f90`; 줄 미제공 | spectral 경로와 연구용 FE 약형은 서로 다른 대상. `PETSc` 문자열이 있다고 이 FEM으로 판정할 수 없다. 연구 코드는 위 승인 가지 지정. |
| (22) 근거의 산소 결핍상 분류 / 기계 손상 | `src/source_damage_*.f90`, `src/damage_*.f90`, `src/kinematics_cleavage_opening.f90`, `src/kinematics_slipplane_opening.f90`; 줄 미제공 | 범용 damage·opening과 연구의 **전단 문턱**은 동의어가 아니다. **논문 모델에는 명시적 균열식 없음**(p.3·8). 공개 태그에서 해당 문턱을 찾았다는 뜻은 아님. |
| 입력 꼴 | `examples/ConfigFiles/*.config`; 줄 미제공 | 모델 입력 형식의 조사 후보일 뿐. 예시의 숫자는 논문값으로 채택하지 않음. |

공개 파일의 실제 줄·변수명·식의 유무는 메인 세션의 읽기 전용 대조 사항이다. 빌드·실행·저장소 변경·git 작업은 하지 않았다. 원자료는 *Data availability*에서 교신저자에게 요청할 수 있다고 한다 [인쇄 p.14].

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.2. 점결함·전위·계면, 입내/입계 및 AM–SE 경계의 스케일 도식 | 반응층, 구조 열화, 균열, 접촉 상실을 구별하는 개념도 |
| Fig. 2 · `fig_2.png` | p.3. bipolar cell → 단위 셀 → 매립 입자 RVE → 확산·전단·산소 결핍 | 실제 계산 영역과 셀 개념도 구분 |
| Fig. 3 · `fig_3.png` | p.4. NMR·XRD·강성, 조직/충방전별 장, 전압, 깊이별 전단, 계면응력 | 물성 상태명 교차검사; 등방 대조군; 응력 분포 |
| Fig. 4 · `fig_4.png` | p.6. 율별 전압 검증, 지름–율 지도, 국소 농도–전단 산포, 조직·SE 강성 비교 | 동일 SOC·이력에서 내부와 계면을 따로 비교 |
| Fig. 5 · `fig_5.png` | p.7. 전단 지도→산소 결핍상 마스크, 깊이별 X선 비교, 총·활성물질·동역학 손실 | 문턱 보정에 쓴 관측량과 검증량의 분리 |
| Fig. 6 · `fig_6.png` | p.9. 양극 강성, SE 항복, 입계 확산 각각의 민감도 | 결과 전 비교할 입력과 출력의 짝 |
| Fig. 7 · `fig_7.png` | p.11. 두 종류의 10% 손실 경계, SE별 벌크–계면 응력, 열화 위치 | 한 개의 “안전 지름”이나 한 개의 최대응력으로 축약하지 않기 |

## 6. Post-processing ★

1. **장과 지지 영역을 함께 저장**: AM 요소의 \(\theta\)와 기저면 전단, AM–SE 계면의 최대주응력, AM 벌크 응력을 구분한다. Fig. 3i·4d는 **가장자리로부터 거리별 평균**, Fig. 4c는 국소 농도–전단 산포, Fig. 3j·4e·6b,d,f,j는 분포다. 거리 bin의 폭·면적/체적 가중 규칙은 [미확인]. Fig. S6·S7의 von Mises 응력은 최대주응력과 별도다.
2. **용량 연산자**: 입자 표면 평균 전압의 3 V 종지에서 얻은 \(Q_\mathrm{dis}/203\ \mathrm{mAh\,g^{-1}}\)가 정규화 용량 [인쇄 p.4·12]. 비교 기준이 다른 Fig. 3h의 **등방 대비 손실**, Fig. 5의 **산소 결핍상 고려 후 손실**, Fig. 7a의 **확산 기인 10% 경계**를 같은 수열처럼 합치지 않는다.
3. **산소 결핍 분류**: 방전 후 국소 소성전단 **>0.12**의 영역을 산소 결핍상으로 표시하고 위치와 분율을 구한다 [인쇄 p.3·13, Fig. 5b]. Fig. 5d의 총손실은 비가역 활성물질 손실과 내부로의 이동이 제한되어 생긴 동역학 손실로 나눈다. 전단을 스칼라로 합산하는 코드 연산, 결핍상 요소에 다시 지정한 수송 계수값은 [미확인]. **문턱 초과 체적 ≠ 균열 체적 ≠ 접촉면적 감소율.**
4. **위치별 검증**: Fig. 5c처럼 평균 분율뿐 아니라 표면→중심의 분포를 같이 둔다. 단, 모델의 산소 공공 지표와 실험의 Mn³⁺ 축을 명기한다. Fig. S8처럼 변위 확대한 형상에는 확대율을 붙인다.
5. **민감도 보고**: SE 항복을 바꿔 계면응력만 변해도 양극 전단을 별도로 표시한다. 입계 확산을 바꿔 용량이 늘어도 계면 인장은 남는지를 표시한다. 논문에는 반복 RVE 사이 산포·신뢰구간이 없다. 한 조직 안의 공간 분포 폭을 반복 실험 오차로 쓰지 않는다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 논문 쪽 비교 항목 | 조건·외부값 | 원문 위치 |
|---|---|---|
| AM 결함과 파괴 | NMC811, 방전 후 기저면 전단 >12% → 산소 결핍상. 명시적 파괴 없음. | [인쇄] p.3·8·13, Fig. 5 |
| SE 항복의 영향 | 1 C, 등방 J2: 산화물 2 GPa, 결정성/비정질 황화물 450/200 MPa. 계면 인장·양극 전단 분포 비교. | [인쇄] p.8–9, Fig. 6c–f |
| 하중 이력 | \(\theta=0.2\), 1 C 방전과 직후 1 C 충전에서 산화물 평균 계면응력 378/580 MPa(본문값). | [인쇄] p.6, Fig. 4f |
| 차원·조건 | 3D 연속 SE에 매립된 입자, 일정 표면 유속. 스택 압력과 압력–기공 곡선 없음. | [인쇄] p.2–3·12, SI Fig. S1 |
| 수송 | \(D_{GB}/D_\mathrm{bulk}=0.05\)–20에 대한 **입내·입계** Li 수송 민감도; **입자 간 접촉망** 수송이 아님. | [인쇄] p.9–10, Fig. 6g–j |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**비교 기준을 섞지 않는다.** 랩 고정 기준은 순수 SE의 300 MPa 기공률 10–13%, LPSCl 진밀도 1.64 g cm⁻³다. 우리 DEM의 18배 연화 \(E_\mathrm{eff}=1.35\) GPa는 재배열·입계 미끄럼·미세 파괴 등 빠진 입상 기전을 포함한 **유효값**이며, Heckel \(P_y=138\) MPa는 재료의 J2 항복응력이 아니다. 우리 MPM 기준 \(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\)도 [B]의 별도 기준이다. 문헌 황화물 0.20/0.45 GPa 사이에 수치상 들어간다는 사실은 **같은 재료·항복 정의에서 검증했다는 증거가 아니다**. DEM·MPM은 각각 실험에만 맞춘다. 독립적으로 맞으면 교차검증, 어긋나면 모델 한계를 정량화한다.

| 계획 이름 | 이 논문이 주는 것 | 못 주는 것·사용 조건 |
|---|---|---|
| 단계 0 · 결과 전 대조 항목 | 결과 전에 **영역, 상태, 통계량**을 지정할 선례: AM 벌크 전단 대 AM–SE 계면 최대주응력, 같은 Li 점유율에서 이력 분리(Fig. 3i,j·4f). | 기공 연산자는 없다. 응력 문턱으로 실제 분리를 대신 정의하지 않는다. |
| 단계 5 · 후보 B | 3D 복합체 안의 AM을 단일 강체가 아니라 배향을 가진 결정립 집합으로 분해하면 내부 장을 얻는 예. | 한 매립 입자의 연속체 FE다. 입자마다 독립 mesh를 둔 마찰 접촉 MPFEM·NSCD 또는 복합 분말 압밀의 검증례가 아니다. |
| 단계 7 · 흐름 밖: 충방전 열화·수송 | 압밀 **후**의 접촉망 수송과, 활성입자로 들어간 뒤의 입계·기저면 수송을 별도로 보고할 근거. Fig. 6h,j에서 용량과 계면 인장의 민감도가 다르다. | 기공 충전, 피복률, SE 퍼콜레이션, 전자망 전도도는 없다. |
| 조건 R6 (간접) | 등방 J2 SE와 탄성 SE를 비교해 응력장 차이를 확인하는 방법(Fig. 6c–f). | 연속 SE의 국소 소성이다. SE 알갱이의 형상 변화·부피 보존 공극 채움을 검증하지 않는다. |
| 조건 R7 (간접) | AM 내부 전단·입계 응력·외곽 집중을 **파괴 전조량**으로 따로 저장할 수 있다. | 산소 결핍 판정은 조성 변형에 대한 경험식. 가압 파쇄, 파편 크기, 파단 임계응력 없음. |
| 분업 | 국소 변형률·응력장이라는 점에서 MPM 쪽과 비교 가능한 **관측량**이 있다. | DEM의 접촉망·퍼콜레이션·Furnas dip·힘 사슬·파괴, MPM의 입자별 공극 채움, 두 모델 공통의 기공·Heckel은 계산하지 않았다. |
| 직접 근거 없음 (묶음) | 단계 1·2·3·4·6; 후보 D0·A′-0·A·A′·C·C′·M0; 단위시험 U0·U1·U2·U3·U4·U5·U6; 조건 R1·R2·R3·R4·R5 | 메모리 산정, 압축 접촉 법칙, 이동 AM의 하중 몫, 입자별 SE 경계, 탈압, 단일 압밀값 보정에 쓸 자료가 없다. |

## 9. 적용 인사이트

- **R7 출력 양식**: AM 내부 변형 지표는 입자 외곽 거리별 평균과 분포로, 계면은 최대주응력 분포와 실제 접촉 유지 면적으로 따로 저장한다. 전자는 Fig. 3i·4d와 견줄 수 있지만 후자의 **면적**은 이 논문이 제공하지 않는다.
- **수송의 병목 분리**: AM–SE 접촉망까지 잘 이어지는가와 AM 내부까지 Li가 도달하는가를 별도 질문으로 둔다. Fig. 6h,j는 입계 확산 개선이 계면 인장의 제거와 동치가 아님을 보여 준다.
- **비교 시점 고정**: 충전/방전 방향과 \(\theta\)를 함께 기록한다(Fig. 4f). 가압/탈압 자료에도 같은 원칙으로 **하중 상태를 별도 열**에 둔다. 두 종류의 이력 자체가 같다는 뜻은 아니다.
- **검증 데이터 분리**: 공간 분포로 문턱을 정했다면 그 분포와의 일치를 검증으로 재사용하지 않는다. 맞춤(GITT·NMR·XRD·산소 결핍 분포), 외부 대조(율별 전압), 해석(접촉 상실 위험)을 결과표의 서로 다른 칸에 둔다.

## 10. 인용 가능 문장

아래 영어는 원문에서 따온 문장 또는 연속된 구절이다. 수치가 있는 문장은 [인쇄]다.

| 용도 | 원문·위치 |
|---|---|
| 연구 질문 | “Understanding the interplay between cathode microstructure, operating conditions, micromechanics of battery materials, and capacity decay remains a challenge.” (p.1) |
| 저자 결론 | “Moreover, contact loss is caused by the micromechanics resulting from the crystalline anisotropy of cathodes and the mechanical properties of solid electrolytes, not just operating conditions.” (p.1; 실제 계산 지표는 최대주응력) |
| 구현 | “The model is implemented in the freeware simulation package DAMASK.” (p.2) |
| RVE | “In this study, an isolated Ni-rich NMC811 polycrystal particle, consisting of 200 randomly oriented primary particles, is embedded in the uniform solid electrolyte.” (p.3) |
| 전자 연결 | “The polycrystalline cathode particle maintains electrical neutrality as it is assumed to be connected to the current collector via the carbon binder of the composite cathode.” (p.3) |
| SE 수송 제외 | “Li-ion transport inside the solid electrolyte is not considered explicitly since we only simulate (dis)charge processes at constant currents.” (p.3) |
| 무응력 상태 | “A Li occupancy fraction of 0.1 or 0.9 in the NMC cathodes is taken as the stress-free state, respectively.” (p.3) |
| 기계 파괴 제외 | “While the present study uses the maximum principal stress distribution to analyse contact mechanics problems, the current model does not explicitly account for mechanical fracture.” (p.3) |
| 열화 분류 | “In this study, material domains with a plastic shear exceeding 12% in cathode particles after discharge are categorised as the oxygen-deficient phase.” (p.3) |
| 용량 정의 | “The normalised capacity is defined as the discharge capacity at the cut-off voltage of 3 V normalised to the practical absolute capacity.” (p.4) |
| NMC 강성 | “The elastic stiffness at a fully lithiated state was used here.” (p.5) |
| 배치 효과 | “This indicates that even primary particles of identical size and orientation will exhibit a degree of dislocation activity that highly depends on their location within the agglomerate.” (p.5) |
| 접촉상실 구동력 | “maximum principle stress distribution on the cathode/solid-electrolyte interface (driving force for contact loss)” (p.5, `principle`은 이 문장의 표기) |
| 저율의 한계 | “Moreover, the comparative analysis under different discharge rates in Fig. 4e reveals that the reduction of the discharge rate is not a solution for alleviating this persistent tensile stress at interfaces.” (p.6) |
| 사이클 이력 | “The NMC cathode was initially discharged at 1 C to a cut-off voltage of 3 V and then immediately charged at 1 C.” (p.6) |
| 문헌 실험과의 한계 | “Since this study does not explicitly consider crack formation, only qualitative comparisons are made between predictions and experimental characterisations.” (p.8) |
| 명시적 균열 없음 | “While this study effectively captures the heterogeneous stress response and crystalline defect formation induced by compositional strains, it does not account for crack formation.” (p.8) |
| 산화물 소성 | “The impact of plastic deformation in oxide electrolytes on the formation of dislocations in cathodes and interfacial stress distribution is negligible (Fig. 6d).” (p.8) |
| 입계 표현 | “In this study, grain boundaries are represented by two layers of elements located between adjacent grains, as shown in Supplementary Fig. S1.” (p.10) |
| 입계 민감도 | “Li diffusivity along grain boundaries is assumed to range from 0.05 to 20 times that in the bulk.” (p.10) |
| 반응 경계 | “Consequently, a constant ionic flux is applied normal to the reactive surface of the secondary particle and is directly related to the current density.” (p.12) |
| 전압 후처리 | “The voltage of the cathode particle is calculated as the average value over the entire surface of the cathode particle.” (p.12) |
| 결합 반복 | “This staggered iteration method allows the solution scheme of each field to be prescribed independently.” (p.14) |
| 원자료 | “Raw data are available from the corresponding authors on request.” (p.14) |

## 11. 주의/한계

**원문 내부 불일치·재현 전 확인할 점**

1. **강성의 상태명이 반대다.** Fig. 3c 파랑(`Fully lithiated`)의 \(C_{11}\) 약 280 GPa, \(C_{33}\) 약 18 GPa [판독 §3-3]는 Table S1의 **delithiated** 행이다. 주황(`Fully delithiated`)의 약 195·177 GPa는 표의 **lithiated** 행이다. [카드 산술] \(2.8\times10^{11}/10^9=280\), \(1.77\times10^{11}/10^9=177\) GPa. p.5의 기준 상태 선택은 명확하지만 실제 입력 파일을 보지 않고 어느 색으로 계산했다고 단정하지 않는다.
2. **확산계수 단위·규모.** Fig. 3a 크롭의 세로축은 `×10⁻¹² cm⁻² s⁻¹`, SI Table S1 글 층은 \(D_\mathrm{ref}=10^{-8}\ {\rm m^{-2}s^{-1}}\). 식 (29)–(31)의 확산계수에 필요한 차원은 길이²/시간이다. **지수 부호만 고쳐 SI 절대값을 입력해도 문제가 풀리지 않는다.** [카드 산술 · 식 (31), SI Table S1] \(\theta=0.5\)면 지수 \(=-17.94+202.3/2-782.6/4+1483/8-1362/16+473.6/32=2.61\), 따라서 \(D=13.6D_\mathrm{ref}\). 그림의 해당 높이는 약 14 **축 단위**다 [판독 §3-3]. 가령 표 수치를 m²/s, 그림 축을 \(10^{-12}\) cm²/s로 가정하면 각각 약 \(1.36\times10^{-7}\)과 \(1.4\times10^{-15}\) m²/s다. 이 가정은 **차이를 보여 주는 시험일 뿐 정정값이 아니다**. SI 표 원판·승인 가지의 단위를 확인할 때까지 절대 확산량 전이 금지.
3. **경화계수 단위.** Table S1 글 층의 \(h_0,h_{\alpha\beta}\)는 모두 MPa지만 식 (16)에서는 두 인자가 곱해진다. [카드 산술] \({\rm s^{-1}}\times{\rm MPa}\times{\rm MPa}={\rm MPa^2\,s^{-1}}\), \(\dot g\)의 MPa s⁻¹와 다르다. 수치 `1`을 무차원 상호작용계수로 사용하는지는 소스 확인 전 미판정이다.
4. **본문 정량 서술과 그림 끝점.** Fig. 6h [판독 §3-6]에서 \(D_{GB}\) 1배→5배의 마지막 표시점 차는 [카드 산술] \(0.93-0.68\simeq0.25\), 상대 변화는 약 37%; 1배→0.2배는 \((0.62-0.68)/0.68\simeq-9\%\). p.10은 각각 **+20%, −8%**라 쓴다. 특히 증가분의 기준·종지점 정의 확인이 필요하다. Fig. 5d도 p.8의 큰 입자 손실 요약 0.2–0.4에 비해 12 µm·5 C점 약 0.48이다. Fig. 4f 산화물 충전 마커 약 0.56 GPa 대 p.6의 0.580 GPa는 작은 판독 차이로 둘 다 남긴다. → 메인 세션: PDF 벡터 좌표로 Fig. 6h 마지막 점 = 0.482 / 0.554 / 0.622 / 0.685 / 0.931 / 0.963 / 0.984 (\(D_{GB}/D_\mathrm{bulk}\) 0.05 → 20) — 1→5 배 +35.9 %, 1→0.2 배 −9.2 % · Fig. 4f 산화물 마커 = 방전 0.384 · 충전 0.556 GPa (본문 0.378 · 0.580) [메인 세션 대조 2026-11-30].
5. **공공 에너지.** p.6은 인장 10%에서 **0.24 eV**, SI Fig. S3 마지막 막대는 약 **0.21±0.015 eV** [판독 · 쪽 그림 (크롭 아님)]. 초기와 말기의 에너지 감소 방향은 같지만 끝값을 하나로 덮어쓰지 않는다.
6. **유속의 면적·단위.** 식 (5)에 \(Q\)를 mAh g⁻¹, \(\rho\)를 g cm⁻³, \(n\)을 h⁻¹로 넣으면 면적당 **전류**다. 식 (2)·(4)의 몰 유속/체적 원천과 같은 단위로 쓰려면 Faraday 환산과 표면 원천의 처리가 필요하다. [카드 산술 · p.12, 지름 12 µm 구] \(V/A=d/6=2\times10^{-4}\) cm, 1 C의 표면 전류 \(203\times4.78\times2\times10^{-4}=0.194\) mA cm⁻², \(=1.94/F\simeq2.01\times10^{-5}\) mol m⁻² s⁻¹. Fig. 4a 실험의 1 C 대응 **2 mA cm⁻²**는 전극 기준 비교값이다. 다른 면적 기준의 숫자를 모순이나 동일 경계조건으로 판정하지 않는다.
7. **그림 참조 번호.** p.3 은 상태 의존 기저면 확산을 ‘(Fig. 3c)’ 로 가리키지만 Fig. 3c 는 강성 막대이고 확산은 Fig. 3a 다 [인쇄 p.3 · p.4 · [메인 세션 대조 2026-11-30]].

**해석 한계.** “전위 형성”은 결정소성 전단으로 표현한다. 개별 전위 밀도·위치·self-stress/pipe diffusion·stacking fault·산소 반응 동역학은 명시적으로 풀지 않는다 [인쇄 p.8–9·13]. 본문이 제시하는 다른 물질의 임계 무전위 크기(예: LiFePO₄ 약 47 nm, p.5)는 NMC811의 임계값이 아니다. 실험 형상 재구성, cohesive zone·spring·continuum damage·phase-field fracture 도입은 전망 [인쇄 p.8·10]. 산화물–고분자 혼합계의 실제 구조나 성능, 장기 사이클 수명을 계산한 논문으로도 인용하지 않는다.

## 12. 참고문헌 — 우리가 더 볼 것

본문 참고문헌 목록의 표기(줄 나눔만 이음). DOI를 목록 밖에서 보충하지 않았다.

- **Ref. 43, p.16** — Singh, A. et al. Microstructure-chemomechanics relations of polycrystalline cathodes in solid-state batteries. Extreme Mech. Lett. 69, 102164 (2024). **이유:** 이 카드에서 빠진 결정립 조직–파괴 연결의 직접 후보.
- **Ref. 46, p.16** — Shanthraj, P., Liu, C., Akbarian, A., Svendsen, B. & Raabe, D. Multi-component chemo-mechanics based on transport relations for the chemical potential. Comput. Methods Appl. Mech. Eng. 365, 113029 (2020). **이유:** 화학퍼텐셜 독립장·결합 수송 수치 절차 원전.
- **Ref. 74, p.16** — Papakyriakou, M. et al. Mechanical behavior of inorganic lithium-conducting solid electrolytes. J. Power Sources 516, 230672 (2021). **이유:** 인용된 SE 항복 물성의 시험 정의·재료 확인.
- **Ref. 75, p.16** — Athanasiou, C.E. et al. Rate-dependent deformation of amorphous sulfide glass electrolytes for solid-state batteries. Cell Rep. Phys. Sci. 3, 100845 (2022). **이유:** 비정질 황화물의 율 의존성 대 이 논문의 단순 J2 입력.
- **Ref. 112, p.17** — Stallard, J. C. et al. Effect of lithiation upon the shear strength of NMC811 single crystals. J. Electrochem. Soc. 169, 040511 (2022). **이유:** 기저면 슬립 강도와 리튬화 상태의 압입 기반 측정.

## 13. [미확인] 목록

- 스택 압력, 외곽 변위·견인·주기 경계의 상세, 외부 압력–변위 경로, 가압 유지·탈압 시점; 금형 지름·충전 높이·롤 지름·벽 시편 재료. 본 계산에는 해당 압밀 장치가 기술되지 않았다.
- NMC 구 외부 RVE의 정확한 한 변·상 체적비, grain tessellation 알고리즘·방위 seed·반복 수, 요소 종류·총수·입계층 물리 두께·mesh 수렴, 시간 간격·허용오차·컴퓨팅 비용.
- 등방·상수 대조 입자의 완전한 입력 세트, 기저면 전단을 열화용 국소 스칼라로 집계하는 구현, 산소 결핍상 지정 후의 국소 이동도, 계면 영역 추출·거리 구간·가중·히스토그램 bin의 상세.
- 파괴인성·응집력·마찰·분리 법칙, 실제 열린 면적·파편 크기, 압력별 기공, 순수 SE 진밀도, 황화물 계산상의 정확한 조성·고분자 배합비, 압입→일축 항복 환산식.
- Table S1/Fig. 3c 중 실제 사용한 상태별 강성 배열 및 확산계수의 물리 단위에 대한 저자 정정. **공개 소스 줄 번호**는 논문에 없는 명세와 별개로 **대조 보류(API)**다.

## 🔗 관련 카드

- [`zhang2026_polymer_electrolyte_modeling_perspective`](zhang2026_polymer_electrolyte_modeling_perspective.md) — [F]가 가리킨 L125의 결정립 화학역학 인용을 본문·SI 기준으로 확장. 대조할 2차 인용 수치는 없었다. → 메인 세션: zhang2026 L125 = 참고 [163] 행 — 제목을 *grain-level chemomechanics* 로 적는다 (원제 *chemo-mechanics*) · 2차 수치 없음 · 역링크 추가 [메인 세션 대조 2026-11-30].
- [F]의 중복 확인 메모: 동일 DOI 검색 0건, `Roters`는 가리킨 카드만, 기존 `liu2024*` 두 장은 다른 논문. **정본 확인 못 함 (API)**. 그 두 장의 저자 동일성·slug·상호 링크는 추정하지 않는다. → 메인 세션: 정본 papers/에 이 논문 중복 카드 없음 (파일 목록 · DOI 10.1038/s41467-024-52123-w · ‘grain-level chemo’ · ‘Roters’ 검색 — 인용 카드 zhang2026 [163] 만 · 다른 `liu2024*` 두 장 (`liu2024_pband_center_sbo_dual_interface` · `liu2024_sc_ni90_sulfur_coating_sulfide_assb`) 은 다른 논문) [메인 세션 대조 2026-11-30].
- [`stallard2022_nmc811_single_crystal_shear_strength_lithiation`](stallard2022_nmc811_single_crystal_shear_strength_lithiation.md) — ref. 112 · SI [6] 원 논문: Table S1 기저면 슬립 \(g_0\) 39 · \(g_\infty\) 86 MPa 의 출처 — 단결정 NMC811 기저면 분해 전단강도가 탈리튬으로 줄어든다는 압입 측정 [메인 세션 연결 2026-11-30].
- [`papakyriakou2021_mechanical_behavior_inorganic_li_solid_electrolytes_nanoindentation`](papakyriakou2021_mechanical_behavior_inorganic_li_solid_electrolytes_nanoindentation.md) — ref. 74 원 논문: SE 항복 입력 (산화물 2–3 GPa · 황화물 200–450 MPa) 의 압입 출처 — 압입 경도와 J2 항복 입력의 정의를 대조할 자리 [메인 세션 연결 2026-11-30].
- [`kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review`](kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review.md) — ref. 2 원 논문 (전고체전지 역학 총설 · NMC 2 차 입자 부피 변화 · 외부 가압) — 서론 맥락 [메인 세션 연결 2026-11-30].
- [`benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode`](benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode.md) — 3D 반쪽 셀 FEM 의 한 방향 결합 (응력 → 확산 되먹임 없음) · 적층압 9 ↔ 68 MPa — 이 논문의 양방향 \(\mu_\mathrm{mech}\) 결합 · 무가압 단일 입자 RVE 와 대조할 짝 [메인 세션 연결 2026-11-30].

<!-- 끝 보고
slug liu2024_grain_level_chemomechanics_composite_cathode_degradation · 카드 약 330줄 · 첨부로 본 크롭 7 / 안 본 크롭 1 · 손/재크롭 0
INDEX_DEM 절 제안: 흐름 밖 열화 — 결정립 화학역학·R7 전조 지표 (압밀/파괴 DEM 아님)
서지: 후보 chemomechanics → 원제 chemo-mechanics; 후보에 없던 DOI 10.1038/s41467-024-52123-w 확인 · queue bib와 일치
핵심: 전단 >12%는 산소 결핍상 분류; 같은 θ=0.2·1 C에서 산화물 계면 평균 378→580 MPa(방전→충전)
카드 문제: Fig. 3c 범례와 Table S1 상태명 반대; 확산·경화 단위, Fig. 6h 상대 증가 및 SI Fig. S3 끝값 확인 필요
남은 [미확인]: 스택 압력·외곽 기계 BC, mesh/비용, 실제 분리·파괴량
못 한 것: 정본 중복·공개 코드 줄 직접 대조, 파일/INDEX/비교 문서 쓰기·커밋·push; 저장소 실행 없음
comparison_vs_ours_DEM: SE 항복 민감도에 대한 계면 인장 분포와 AM 전단 분포를 별도 대조; 압밀 보정값으로 사용 금지
남의 카드에 넣을 줄: [liu2024_grain_level_chemomechanics_composite_cathode_degradation](liu2024_grain_level_chemomechanics_composite_cathode_degradation.md) — NMC811 결정립 전단·계면응력의 원문 FEM 카드
의도 대조: 일부 (결정립 열화는 채움·명시적 AM 파괴 없음·공개 태그 줄 대조 보류)
-->
