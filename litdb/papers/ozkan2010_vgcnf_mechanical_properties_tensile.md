<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `ozkan2010_vgcnf_mechanical_properties_tensile`
본 카드 (꼴) = [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. 쪽 표기 = PDF p.1–6 ↔ Carbon 인쇄 pp.239–244 (인쇄 쪽 = 238 + PDF 쪽). 이 카드의 p.는 PDF 쪽. 받은 SI 없음.
값 표지: [인쇄] = 본문·표·캡션·그림 안 글자, [판독] = 첨부 그림의 점·선을 인접 눈금 사이에서 보간한 근삿값(눈금·오차 병기), [카드 산술] = 식과 입력을 밝힌 계산, [미확인] = 받은 원문에서 확인되지 않는 값. 관측·저자 해석·카드 판정을 구분한다.
첨부로 본 크롭 = fig_1.png (p.2), fig_2.png (p.3), fig_3.png 및 fig_4.png (p.4). 안 본 크롭 = tab_1.png (p.2); 표 값은 PDF p.2 Table 1 글 층에서 읽고 쪽 그림의 인쇄 숫자와 대조했다. 손 크롭·다시 자른 것 없음(크롭은 실행기 몫).
-->
# VGCF 강성 각주의 180·245 GPa는 느슨한 섬유의 초기 강성이 아니라 곧게 편 Pyrograf-III 단섬유의 등급별 인장 탄성률이다 — 열처리하면 탄성률은 오르지만 공칭 파단강도와 그 산포는 줄고, 추가 산화 등급의 탄성률은 보고되지 않았다 — Ozkan · Carbon · 2010

> slug `ozkan2010_vgcnf_mechanical_properties_tensile` · DOI `10.1016/j.carbon.2009.09.011` · type `실험 — 개별 VGCNF의 MEMS 일축 인장·DIC, 2모수 Weibull 강도 분석, SEM 파면·TEM 미세구조` · PDF `6add2d54-126._Mechanical_properties_of_vapor_grown_carbon_nanofibers.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Mechanical properties of vapor grown carbon nanofibers
> **저자 · 소속**: Tanil Ozkanᵃ, Mohammad Naraghiᵇ, Ioannis Chasiotisᵇ,* · ᵃ Mechanical Science and Engineering, University of Illinois at Urbana, Champaign, Urbana, IL 61801, USA · ᵇ Aerospace Engineering, University of Illinois at Urbana, Champaign, Urbana, IL 61801, USA · *교신 chasioti@illinois.edu · *Carbon* **48** (2010) 239–244 · DOI `10.1016/j.carbon.2009.09.011` [인쇄 p.1]
> **이웃 카드 (링크만)**: [`lawrence2008_single_vgcnf_elastic_modulus_morphology`](lawrence2008_single_vgcnf_elastic_modulus_morphology.md)
> **절대값 전이**: 안 된다 — 같은 등급·직선화 조건에서 단섬유 **축 인장** 값을 인용할 수는 있지만, 얽힌 섬유망의 초기 강성, 굽힘·입자 접촉 강성, LPSCl·NCM의 물성 또는 압밀 유효계수로 옮길 수 없다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**리포 SI 각주의 1차 출처는 확인됐다.** 평균 지름 **150 nm**인 개별 VGCNF에서, 초기 굴곡을 인장으로 편 뒤의 탄성률은 **PR-24-XT-PS 180 ± 60 GPa**, **PR-24-XT-HHT-LD 245 ± 52 GPa**다. ‘180–245 GPa’는 전체 시편의 최솟값–최댓값이 아니라 **처리가 다른 두 등급의 평균**을 잇는 표기다 [인쇄 p.1 초록, p.2 Fig. 1·Table 1, p.5 논의].

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 무엇의 강성인가? | Pyrograf-III 단섬유를 양 끝에서 당겨 충분히 곧아진 구간에서 구한 축 인장 탄성률 \(E\). 무하중 형상에서 바로 잰 값이 아니다. | [인쇄] p.1–2 §2, Fig. 1; p.5 |
| 처리와 수치가 어떻게 짝지어지는가? | PS = 약 600 °C에서 표면 합성 잔사를 제거한 등급, HHT-LD = 2800 °C 고온 처리 저밀도 등급. 위 온도는 **전처리 온도**다. HHT-LD-OX에는 강도 결과가 있지만 Table 1의 \(E\) 칸은 ‘–’다. | [인쇄] p.1–2 §2·Table 1 |
| 탄성률이 커지면 파괴도 늦어지는가? | 그렇지 않다. PS → HHT-LD에서 평균 공칭 강도는 2.90 → 2.35 GPa, 특성강도는 3.35 → 2.85 GPa, Weibull 형상모수 \(m\)은 2.4 → 7.3이다. 더 뻣뻣한 등급이 더 낮고 좁은 강도 분포를 보인다. | [인쇄] p.2 Table 1; 분포 p.3 Fig. 2 |
| 어느 단면을 썼는가? | 외경을 기준으로 한 **공칭 강도**다. 중공을 빼고 벽 재료만 기준으로 한 강도와 구별해야 한다. | [인쇄] p.2 §2, p.3 §3 |
| Lawrence의 굽힘값과 왜 구분하는가? | 저자들은 작은 힘으로는 굴곡을 다 펴지 못하는 것이 AFM 굽힘에서 더 낮고 산포가 큰 값이 나온 **가능한 설명**이라고 한다. 동일 섬유의 굽힘·인장 짝시험은 아니다. | [인쇄] p.5, ref [3]; Fig. 1b |

⛔ 이 논문의 SI에서 가져온 값이 아니라 **본문 표를 우리 SI에서 인용**하는 것이다. 가루를 누른 채 또는 압력을 뺀 뒤의 측정, 복합전극의 탄성률·전도도, DEM·MPM 계산은 없다.

## 0-1. ★ 고른 의도 대조

후보 표 N-126의 ‘왜’: “VGCF 강성 입력 · SI 각주 — 리포 문서의 180–245 GPa 출처로 쓰였으나 카드가 ‘웹 검색 기준 · PDF 미확보 그대로 [미확인]’ 으로 남김”. 출처 꼬리 = b33 · `lawrence2008_single_vgcnf_elastic_modulus_morphology` · L315 · L325.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| “리포 문서의 180–245 GPa 출처”를 원문으로 확인 | **채움** | p.1 초록에 180 및 245 GPa, p.2 Table 1과 p.5 논의에 각각 **180 ± 60** 및 **245 ± 52 GPa** [인쇄]. 단일 섬유를 Pt로 고정하고 인장하며, 초기 굴곡을 편 구간을 쓴다. |
| “VGCF 강성 입력”의 물리량·사용 범위를 정함 | **채움 — 등급을 명시한 축 인장 입력에 한함** | p.1–2 §2, Fig. 1b, Table 1. PS와 HHT-LD를 구별한다. OX 수치, 느슨한 망의 초기 기울기, 굽힘 강성, 접촉계수로 쓸 근거는 **없음**. 압밀 압력·탈압 상태·혼합 조성·진밀도는 이 시험의 기준이 아니다. 시험 온도 [미확인]. |
| “SI 각주” 및 가리킨 카드의 2차 인용 대조 | **채움 — 인용 문안 §10** | [F]에 전해진 두 수치의 중심값은 p.2 Table 1과 일치한다. 기존 ‘PDF 미확보’는 당시 확인 상태이지 수치 오류가 아니다. L315·L325의 전문 및 실제 리포 반영 상태는 **정본 확인 못 함 (API)**. |

## 1. 한 줄 요약

고온 처리한 단섬유는 곧게 편 뒤에는 더 뻣뻣했지만 파단강도는 낮고 산포는 작았다. 저자들은 이를 외층 탄소의 흑연화·표면 평활화와 연결하며, 파면에서 관찰한 돌출 원뿔을 내부의 경사진 graphene 층이 서로 미끄러진 흔적으로 해석한다 [인쇄 p.2 Table 1, p.3–5 Figs. 2–4·§3–4].

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Tanil Ozkan; Mohammad Naraghi; Ioannis Chasiotis | *Carbon* 48 (2010) 239–244 | `10.1016/j.carbon.2009.09.011` | Applied Sciences Inc. (Dayton, OH)의 Pyrograf-III VGCNF; PS, HHT-LD, HHT-LD-OX | 실물 단섬유 MEMS 인장, 파괴확률 적합, 전자현미경 관찰 [인쇄 p.1–4] |

- [인쇄 p.1] Received 14 December 2008 · Accepted 3 September 2009 · Available online 11 September 2009. 서지 연도는 권 머리글의 **2010**이다.
- [인쇄 p.1] 초록의 평균 지름은 **150 nm**, 서론의 시험 크기 표현은 “at the scale of 150–200 nm”. 후자를 등급별 실측 지름의 분포 범위로 쓰지 않는다.
- 자료 범위: 본문 p.1–6, 별도 SI 없음. [F]의 DOI grep 결과는 0건이고 후보 표에는 `endo2001`·`lawrence2008`에서 성을 언급한다고 적혀 있다. 직접 파일 목록·제목·제1저자·DOI를 재검색하지 않았으므로 중복 여부는 **정본 확인 못 함 (API)**. → 메인 세션: 정본 papers/에 이 논문 중복 카드 없음 (파일 목록 · DOI 10.1016/j.carbon.2009.09.011 · ‘Ozkan’ 검색 — 인용 카드 endo2001 · lawrence2008 만) [메인 세션 대조 2026-11-30].

## 3. 핵심 수치

### 3-1. Table 1 — 같은 행에서도 탄성률·평균 강도·특성강도·Weibull modulus는 다른 양이다

아래 값은 모두 **[인쇄 p.2 Table 1]**. 강도는 외경 기준 공칭 인장강도다. \(m\)은 무차원 강도분포 형상모수이며 탄성률이 아니다. `±`는 표의 표기 그대로다. p.3·5는 강도 산포를 표준편차로 논의하며, \(E\)의 `±`를 신뢰구간으로 정의하지 않는다.

| 등급 | 처리 [인쇄 p.1–2 §2] | \(E\) (GPa) | 평균 강도 (GPa) | 특성강도 \(\sigma_C\) (GPa), Table 1 | \(m\) |
|---|---|---:|---:|---:|---:|
| PR-24-XT-PS (표기 `PR-24-XT PS`) | as-grown 섬유를 약 600 °C에서 pyrolytic stripping; 표면 polyaromatic hydrocarbon 잔사 제거. 원문에서 *as-fabricated*라 부르는 비교군 | **180 ± 60** | 2.90 ± 1.4 | 3.35 | 2.4 |
| PR-24-XT-HHT-LD | 저밀도 VGCNF의 고온 열처리형, 2800 °C | **245 ± 52** | 2.35 ± 0.4 | 2.85 | 7.3 |
| PR-24-XT-HHT-LD-OX | HHT-LD 표면을 산화해 유기물과의 결합 상호작용 개선을 의도한 등급 | **–** | 2.40 ± 0.6 | 2.75 | 4.4 |

- **PS → HHT-LD:** 저자 요약은 \(E\) 약 **35% 증가**, 강도 **15–20% 감소** [인쇄 p.5]. 표 평균으로 확인하면 \(245/180-1=36.1\%\), 평균 강도 감소 \(1-2.35/2.90=19.0\%\), 특성강도 감소 \(1-2.85/3.35=14.9\%\) [카드 산술, p.2 Table 1]. 강성·강도·강도 산포에 서로 다른 효과가 있다.
- **HHT-LD → HHT-LD-OX:** 특성강도는 \(2.75-2.85=-0.10\) GPa, 표의 평균 강도는 \(2.40-2.35=+0.05\) GPa [카드 산술, p.2 Table 1]. \(m\) 감소와 표준편차 증가는 같은 방향이다. 저자는 표면 산화가 치명적 결함의 평균 크기보다 **크기의 변동**을 키운다고 해석한다 [인쇄 p.3·5]. 이 자료에서 산화가 평균 강도도 낮췄다고 쓸 수는 없다.
- **특성강도 인쇄값이 둘이다.** p.3 본문은 PS/HHT/HHT-OX를 **3.34/2.84/2.74 GPa**로, p.1 초록은 범위를 **2.74–3.34 GPa**로 쓴다 [인쇄]. 표 계열과 본문 계열을 섞지 않는다(§11).

### 3-2. Fig. 1b — 처음부터 탄성률로 읽으면 무엇을 틀리는가

[인쇄 p.2 Fig. 1b] 가로축 Strain **0–0.04**, 눈금 **0.01**; 세로축 Stress **0–4 GPa**, 눈금 **0.5 GPa**. 원문에서 탄성률로 정의한 것은 **채운 원을 적합한 직선의 기울기**다. 그림 속 **\(E=302.5\) GPa**는 이 한 시편의 값이다. 시편 등급, 그 등급 평균에 가까운 예인지, 어느 백분위인지는 [미확인].

| 구간 | 첨부 크롭에서 본 특징점 [판독 p.2 Fig. 1b] | 의미 |
|---|---|---|
| 처음의 작은 점 | \((\varepsilon,\sigma/\mathrm{GPa})\approx(0,0),(0.010,0.03),(0.020,0.18),(0.025,0.50)\) | 처음엔 길이 증가에 비해 응력 증가가 작고, 점차 기울기가 커진다. |
| 직선부 진입 | 약 \((0.029,1.1)\)부터 채운 원 무리가 나타나며 \((0.030,1.4),(0.034,2.6)\) 부근을 지난다. 원 무리에서 아래로 떨어진 점 하나는 약 \((0.0314,0.75)\)다. | 전체 구간을 원점 통과 직선으로 맞추는 것과 그림의 적합은 다르다. 한 점으로 전환 응력·항복점을 정의할 근거는 없다. |
| 관측 끝 | 마지막 원 무리는 \(\varepsilon\approx0.036\), 응력 약 **3.4–3.5 GPa**. 검은 적합선은 점들보다 위로 더 이어진다. | 선의 끝은 측정점이 아니다. 이 변형률에는 처음의 굴곡이 펴지는 구간도 들어 있다. |

판독 방법: 점 또는 점 무리의 중심을 좌우 변형률 눈금, 위아래 응력 눈금 사이에서 선형 보간했다. 가로 대략 ±0.0005, 세로 ±0.05–0.10 GPa; 분산한 개별 점과 직선 중심을 구별한 눈대중 판독이며 원시 DIC 기록은 아니다.

### 3-3. Fig. 2 — 파괴확률 곡선과 실제 점

[인쇄 p.3 Fig. 2] 세로축은 모두 \(P_f\) **0–1**, 눈금 **0.2**. 가로축 Fiber Strength (GPa)는 (a) **0–6**, 눈금 **1**; (b), (c) **1–4**, 눈금 **0.5**다. **패널 간 가로 눈금이 다르므로 화면상 기울기만으로 산포를 비교하면 안 된다.** 사각형은 실험, 청색 실선은 최대우도, 주황 파선은 선형회귀로 구한 Weibull 모수의 곡선이다.

| 패널 | 실험 사각형의 강도 (GPa), 낮은 \(P_f\) → 높은 \(P_f\) [판독] | 두 적합선의 위치·특징 [판독] |
|---|---|---|
| (a) PS | 약 0.95, 1.26, 1.37, 1.68, 2.57, 2.96, 3.14, 3.44, 3.60, 4.65, 4.71, 5.06. 약 **0.95 → 3.44 → 5.06 GPa**에서 \(P_f\approx0.05\to0.63\to0.95\). | 두 선 모두 원점 부근에서 시작. **2 GPa**에서 실선/파선 \(P_f\approx0.25/0.30\), **3 GPa**에서 약 **0.53/0.55**, **3–3.5 GPa** 사이에서 거의 겹친 뒤 순서가 바뀐다. **5 GPa**에서 약 **0.92/0.89**, **6 GPa**에서 약 **0.98/0.96**. 가장 넓게 퍼진 실험점에 대응한다. |
| (b) HHT-LD | 약 1.93, 2.00, 2.20, 2.35, 2.53, 2.67, 2.81, 2.86, 2.99, 3.03, 3.15, 3.31. 약 **1.93 → 2.86 → 3.31 GPa**에서 \(P_f\approx0.05\to0.63\to0.95\). | **1 GPa**에서 둘 다 거의 0, **2 GPa**에서 실선/파선 약 **0.07/0.09**, **2.5 GPa**에서 약 **0.32/0.34**. 중앙부에서 겹치고 **3 GPa**에서 약 **0.77/0.75**, **3.5 GPa**에서 약 **0.99/0.98**로 포화에 가깝다. |
| (c) HHT-LD-OX | 약 1.46, 1.63, 2.06, 2.06, 2.22, 2.24, 2.38, 2.87, 2.91, 3.29, 3.37, 3.45. 약 **1.46 → 2.87 → 3.45 GPa**에서 \(P_f\approx0.05\to0.63\to0.95\). 가로 위치가 거의 같은 두 점도 세로로 분리돼 보인다. | 실선과 파선의 차이는 대부분 판독 오차 안. **1, 2, 2.5, 3, 4 GPa**에서 두 곡선 모두 \(P_f\) 약 **0.01–0.02, 0.2, 0.48, 0.77, 0.99**. (b)와 같은 눈금으로 보면 낮은 강도 쪽까지 실험점이 퍼진다. |

판독 방법·정밀도: 인접한 두 강도 눈금 사이에서 사각형 중심을, 인접한 확률 눈금 사이에서 선의 중심을 보간했다. 가로 오차는 (a) 약 ±0.06 GPa, (b,c) 약 ±0.04 GPa; 세로 약 ±0.02–0.03. 나열한 자릿수는 점을 다시 찾기 위한 것이지 시험 정밀도가 아니다. 패널마다 **보이는 사각형은 12개** [판독, 범례 제외]; 이를 인장 탄성률의 표본 수나 저자가 명시한 전체 시험 횟수로 옮기지 않는다. 특히 (b)의 사각형 중심과 Table 1의 평균 강도 사이에는 판독 오차만으로 설명하기 어려운 차이가 있다(§11).

### 3-4. 문헌 비교의 범위

[인쇄 p.5 §3] 저자들이 비교한 ref [5]의 다수 강도는 **500–1000 MPa**, 지름은 **300–1000 nm**였다. 현 시험 섬유의 평균 지름은 [5]에서 시험한 가장 가는 섬유보다 **50% 작다**는 것이 저자의 비교다. 저자들은 [5]의 지름 의존성을 작은 지름 쪽으로 외삽하면 현 시험의 더 높은 강도와 양립할 수 있다고 썼다. ref [6]에서 인용한 값은 **2.92 GPa**다. 모두 **이 논문이 전한** 선행 값이며, 현 시험에서 지름만 체계적으로 바꾸어 크기 효과 법칙을 검증한 것은 아니다.

## 4. ★ 방법

### 4-1. 시편에서 응력–변형률 곡선까지

| 순서 | 장치·조건·원문 근거 | 무엇을 재며 무엇을 재지 않는가 |
|---|---|---|
| 시편 선택 | [인쇄 p.1–2 §2] 상용 Pyrograf-III 세 등급(§3-1). “The VGCNFs were received in a highly entangled form, from which, individual nanofibers were isolated.” | 얽힌 묶음에서 분리한 **한 가닥**이 시험 대상이다. 섬유망, 섬유–수지 계면 또는 전극 혼합물 시험이 아니다. |
| 고정 | [인쇄 p.2 §2, Fig. 1a] FIB로 **2 µm 두께 Pt 층**을 증착하여 양 끝을 MEMS 그립에 붙였다. Fig. 1a는 두 고정부, 자유 게이지 구간, loadcell을 구별해 표시한다. **60 µm는 축척 막대**다. | “to achieve perfect bonding of the nanofibers to the grips”는 고정의 목적이다. 고정부 미끄럼의 독립 측정값, 각 시편 게이지 길이는 없다. |
| 힘 측정 | [인쇄 p.2 §2] Sandia National Laboratories의 SUMMIT™ 공정 MEMS, **double column polycrystalline silicon loadcell**. 각 로드셀의 스프링 상수를 ref [9]의 추적 가능한 힘 교정법으로 실험 결정했다. | 로드셀 휨으로 섬유 축력을 구한다. 논문은 힘을 직접 읽은 SEM 시험이라고 하지 않는다. |
| 변위 측정 | [인쇄 p.2 §2] **500× 광학 배율** CCD로 로드셀 처짐과 그립 벌어짐을 기록하고 DIC로 처짐과 섬유 신장을 계산했다. 변위 해상도 **약 25 nm**. | “The loadcell deflection and the opening of the grips in each experiment were recorded by a CCD camera at 500× optical magnification.” DIC 해상도는 파단 후 외경 측정의 해상도가 아니다. |
| 단면과 파면 | [인쇄 p.2 §2] 시험마다 파단된 양 끝을 **×200 K 배율 SEM**으로 촬영해 외경과 파괴 양상을 확인했다. 일부는 TEM 또는 SEM으로 내·외경을 모두 얻었다 [인쇄 p.3 §3]. | 외경은 확보했지만 중공 내경은 항상 얻지 못했다. 강도의 분모를 시편마다 실측한 벽 면적으로 통일할 수 없었다. |
| 탄성률·강도 | [인쇄 p.2 Fig. 1b·Eq. (1)·Table 1, p.3 Fig. 2] 굴곡을 다 편 뒤 직선 적합으로 \(E\); 파단 공칭 응력의 등급별 분포에 2모수 Weibull 최대우도 적합. | **장치 교정**, **시편의 기울기 측정**, **파단 통계의 모수 적합**은 서로 다른 단계다. 압밀모델의 물성 피팅은 없다. |

시험 온도·인장 변형률 속도·시편별 게이지 길이·로드셀 스프링 상수의 수치·직선 적합의 공통 시작 하중은 [미확인]. 금형 지름·충전 높이·롤 지름·분말과 접촉하는 벽 재료는 이 단섬유 인장 장치에 해당하지 않는다.

### 4-2. 이 묶음의 네 질문

| 질문 | 원문에서 실제로 한 일과 판정 |
|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 직접 말하는가? | **없음.** p.1 §1의 방법은 “nanoscale tension experiments on individual nanofibers with the aid of Microelectromechanical Systems (MEMS) tools.” 점접촉의 신뢰 범위, 겹침 상한·조밀 접촉 간섭을 다루지 않는다. |
| (ii) 입자 소성·큰 변형의 계산상 난점, 우회·비용은? | **없음.** 실제 수치해법의 대상은 파단 통계다. “The Weibull parameters were computed by the maximum likelihood method where a system of coupled nonlinear equations was solved numerically according to [11].” [p.2 §2] 입자 형상·부피 보존 유동을 푼 것이 아니다. DEM 접촉법칙·요소·격자·입자 수·시간 적분·실행비용 없음. |
| (iii) 2D/3D 및 전이는? | **실물 섬유의 축 인장**, 현미경 사진은 미세구조·파면 영상이다. “Our strength analysis considered only the nanofiber outer diameter.” [p.3 §3] 이는 응력의 **단면 정의**를 말한 것이지 2D 계산을 3D로 전이한 것이 아니다. 차원 전이 주장 없음. |
| (iv) 압력을 뺄 때의 거동은? | **없음.** “The elastic modulus was obtained after significant force was applied to the fibers to straighten them completely as they were wavy in their unloaded state.” [p.2 §2] 여기서 *unloaded state*는 **인장 전**의 굴곡이다. 파단 후 SEM은 파면을 본 것이지 제하 곡선·회복률 측정이 아니다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | (a) Pt 고정 단섬유, 게이지 구간, 로드셀, 축척 60 µm. (b) 초기 완만부 뒤 채운 원의 직선 적합, 그림 속 \(E=302.5\) GPa [인쇄 p.2]. | 장치·기울기 정의를 SI 각주에 연결. **한 곡선**과 **등급 평균** 분리; 정량 판독 §3-2. |
| Fig. 2 · `fig_2.png` | PS, HHT-LD, HHT-LD-OX 순의 공칭 강도–누적 파괴확률; 사각형·최대우도 실선·회귀 파선 [인쇄 p.3]. | 분포 폭, 적합선의 차이와 실험점 확인. 패널별 축 범위 및 표와의 대조 §3-3·11. |
| Fig. 3 · `fig_3.png` | TEM (a) PS: 거친 turbostratic 외층, 경사진 graphene 층, 중공. (b–d) HHT: 얇아진 외층, 흑연화된 환상층과 내부 층의 경계, 연결 루프·쐐기형 불연속, 중공 쪽 말단 루프. 축척 (a,c,d) 5 nm, (b) 10 nm [인쇄 p.4]. | 열처리의 구조 근거. 사진·캡션은 층의 모습과 차이를 보여 주지만 결함 크기분포, 거칠기 통계, 층별 탄성률은 주지 않는다. |
| Fig. 4 · `fig_4.png` | SEM 파면 (a) PS, (b) HHT-LD. 두 파면에 돌출 원뿔이 있고 (b)에는 겹진 층의 윤곽이 선명하다. 축척은 각각 150 nm, 100 nm [인쇄 p.4]. | **관측**은 파단 후 외층 단부와 돌출부. 외층 cleavage와 내부 stacked truncated cone 층간 미끄럼은 형상에 대한 **저자 해석**이다. OX의 별도 파면 패널은 없다. |

## 6. Post-processing ★

1. **힘과 변형률.** 로드셀 처짐에서 교정 상수를 통해 축력을, DIC에서 섬유 신장을 얻는다 [인쇄 p.2 §2]. 공칭 응력의 정의를 식으로 풀면 \(A_{\rm nom}=\pi D_o^2/4,\ \sigma_{\rm nom}=F/A_{\rm nom}\) [카드 산술, p.2–3의 외경 기준]. 외경만 쓰는 이유와 적용 대상이 명시된 것은 **강도**다. 보고된 \(E\)는 저자의 응력–변형률 곡선 기울기 그대로 보존하고, 벽 재료의 \(E\)를 별도로 만들어내지 않는다.
2. **초기 굴곡 분리.** 인장력이 작으면 섬유가 펴지는 변위도 신장에 들어간다. Fig. 1b의 낮은 초기 기울기는 무하중 섬유의 유효 응답이고, 채운 원의 선형부가 저자의 탄성률이다 [인쇄 p.2, p.5]. 저자는 정렬만으로 충분하지 않고 처음의 tortuosity를 제거할 장력이 필요하다고 본다 (원문 p.5 의 *initial tortuosity* = 섬유의 처음 굴곡 · 수송 τ 가 아니며 원문에 τ 식 없음 [메인 세션 대조 2026-11-30]). 모든 섬유에 공통인 변형률 문턱·전환점 검출식은 없다.
3. **중공 보정의 뜻.** 일부 섬유에서 \(D_i\)가 \(D_o\)의 약 **½**, 이 경우 진강도는 공칭값보다 약 **33% 높다** [인쇄 p.3 §3]. 같은 힘에 대해 \(A_{\rm wall}/A_{\rm nom}=1-(D_i/D_o)^2\simeq 0.75\), \(\sigma_{\rm wall}/\sigma_{\rm nom}\simeq 1/0.75=4/3\) [카드 산술]. 저자는 고분자 기지가 중공 내부와 상호작용할 가능성이 작아 복합재 계산에는 외경 기준값이 유용하다고 한다. 모든 시편의 중공비가 같다는 측정은 아니다.
4. **파단 확률.** \(P_f(\sigma)=1-\exp[-(\sigma/\sigma_0)^m]\) [인쇄 p.2 Eq. (1)]. \(\sigma_0\)는 스케일 모수(Table 1의 특성강도 \(\sigma_C\)), \(m\)은 산포를 나타내는 형상모수다. \(\sigma=\sigma_0\)이면 \(P_f=1-e^{-1}\approx0.632\) [카드 산술, Eq. (1)]; 특성강도는 산술평균도 항복강도도 아니다. 저자들은 작은 자료 집합에 최대우도법이 약간 더 잘 맞았으나 선형회귀의 모수도 사실상 비슷했다고 썼다 [인쇄 p.2–3 §3, Fig. 2]. 확률점 위치를 생성한 구체식, 적합 신뢰띠·검정 통계량은 [미확인].
5. **관측에서 해석으로.** Table 1·Fig. 2는 PS 대비 HHT의 높은 \(E\), 낮은 특성강도, 작은 강도 산포를 보여 준다. Fig. 3에서는 PS 표면이 상대적으로 거칠고 HHT에서 외층이 얇아지고 정렬된 모습이 보인다. 저자는 축과 동축인 외층이 균열 개시를 막으며 열처리가 층의 질서와 결함 모집단을 바꾼다고 해석한다. Fig. 4 돌출부 경사와 Fig. 3 내부 층 경사의 유사성이 내부 미끄럼 해석의 근거다 [인쇄 p.3–5]. 균열 개시나 층간 변위를 시험 도중 추적한 것은 아니다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 위치 · 조건 |
|---|---|
| 탄소 단섬유의 축 인장 탄성률 | PS 180 ± 60, HHT-LD 245 ± 52 GPa, HHT-LD-OX ‘–’ [인쇄 p.2 Table 1]. 초기 굴곡을 편 뒤; Fig. 1b의 302.5 GPa는 단일 예다. |
| 탄소 단섬유의 파단 | 등급 순 PS/HHT-LD/HHT-LD-OX: \(m=2.4/7.3/4.4\), \(\sigma_C=3.35/2.85/2.75\) GPa [인쇄 p.2 Table 1], p.3 본문은 각각 0.01 GPa 낮음. 외경 기준, 인장 파단 시점. |
| 비교의 경계 | 단섬유·실물 인장·파단 뒤 영상. 가압 중이나 탈압 후의 전극 형상·기공, 입자 재배열·소성·하중 분담·수송 데이터 없음. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**직접 쓰일 자리는 흐름 밖의 VGCF 강성 각주다.** DEM의 접촉망 수송·퍼콜레이션·충전(Furnas dip)·힘 사슬·파괴와 MPM의 입자 소성 형상·부피 보존 공극 채움·변형률·응력 장 중 이 논문이 계산한 것은 없다. 단섬유의 **파괴 실험**은 있지만 입자 파괴 DEM은 아니며, 양쪽 공통의 기공·Heckel도 없다.

| 이름 | 이 논문이 주는 것 | 못 주는 것 · 사용 조건 |
|---|---|---|
| **흐름 밖: VGCF 강성 입력·SI 각주 / 결과 전 대조 항목** | 단섬유 축 인장 물성을 보고할 때 등급, 직선화 상태, 대표곡선과 평균값의 구별을 한 줄에 남길 수 있다 [인쇄 p.2 Fig. 1·Table 1, p.5]. 탄소 섬유를 별도로 다룰 때만 같은 관측량끼리 견준다. | 저하중에서 굽은 채 작동하는 보강재, 망 전체, 입자–섬유 접촉에 동일한 \(E\)가 작용한다는 검증 없음. |
| **단계 0** (정의 고정의 간접 선례) | 외경 전체와 실제 벽 단면 중 무엇을 분모로 쓰는지 **결과 전에** 정하고, 중공 보정 비교는 따로 보고하는 예다 [인쇄 p.2–3; §6]. | 기공 연산자·밀도 기준을 제공하지 않는다. 섬유 중공을 분말 입자 사이 공극으로 세자는 뜻이 아니다. |
| **단계 7** (조건부, 섬유망을 따로 다룰 경우) | 섬유 방향이 맞는지와 장력이 걸려 섬유가 곧아졌는지를 다른 상태로 기록할 이유가 있다 [인쇄 p.2 Fig. 1b, p.5]. | 피복·접촉수·전자 또는 이온 전도도·퍼콜레이션 임계값은 재지 않았다. |
| **후보 D0** (비교의 경계) | 실물 탄소 섬유의 \(E\)와 빠진 입상 기전을 담는 유효 접촉 강성에 서로 다른 이름을 붙일 근거. 전자는 섬유 인장 실험값이다. | **우리 기준 [B②]**: DEM의 18배 연화, \(E_{\rm eff}=1.35\) GPa는 재배열·입계 미끄럼·미세 파괴를 묶은 유효값이지 물성이 아니다. Heckel \(P_y=138\) MPa도 섬유 인장강도가 아니다. 영률비·강도비로 ‘맞음’을 판정하지 않는다. |
| **랩 기준·MPM과의 대조 자리** | **우리 기준 [B②]**: 순수 SE 기공률 10–13%, LPSCl 진밀도 1.64 g/cm³는 고정. MPM \(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\). | 이 논문에는 나란히 놓을 순수 SE 기공·진밀도·항복값이 없다. DEM과 MPM은 각각 실험에만 맞춘다. 서로의 값이나 이 섬유값에 맞추지 않으며, 일치는 교차검증, 차이는 모델 한계의 정량이다. |
| **나머지 — 단계 1–6; 후보 A′-0·A·A′·B·C·C′·M0; U0–U6; R1–R7** | **직접 근거 없음.** | 접촉 구현·해상도·압밀·탈압·단위시험·AM 파괴 조건을 제공하지 않는다. 파면의 ‘미끄럼’은 섬유 내부 graphene 층에 관한 말이지 AM–SE 접촉 미끄럼 시험이 아니다. |

## 9. 적용 인사이트

- **SI 입력표에 숫자 하나 대신 ‘등급 / 하중 모드 / 상태 / 통계량’을 적는다.** 예: `PR-24-XT-HHT-LD / 단섬유 축 인장 / 직선화 후 / E = 245 ± 52 GPa` [인쇄 p.2 Table 1·Fig. 1]. 사용 재료의 등급이 불명이라면 두 등급을 병기하되 하나를 기본값으로 골랐다고 하지 않는다.
- **망 응답을 검증할 때는 작은 하중과 곧게 편 뒤를 분리한다.** 인장 방향 정렬만 관찰했다면 아직 단섬유 \(E\)가 발현됐다고 판정하지 않는다. Fig. 1b에서 동일 섬유도 구간 선택에 따라 전혀 다른 기울기로 읽힌다 [인쇄 p.2·5].
- **단면을 바꿀 때 힘을 두 번 보정하지 않는다.** 외경 원판 면적에는 공칭 강도, 중공 벽 면적에는 그에 맞춘 강도를 짝지어야 동일 파단력을 뜻한다. \(D_i/D_o\simeq1/2\)는 일부 시편 관찰이지 모든 섬유에 적용할 보정 상수는 아니다 [인쇄 p.3; 카드 산술 §6].
- **파괴 입력표에 평균·특성강도·형상모수를 별도 열로 둔다.** 산화 뒤처럼 특성강도와 표 평균이 서로 다른 방향으로 움직일 수 있다. 인용에는 열 이름과 출처(표/본문)를 붙이고, 보이는 점으로 다시 낸 평균은 별도 판독으로 남긴다 [인쇄 p.2 Table 1, p.3 Fig. 2·본문; §11].

## 10. 인용 가능 문장

**리포 SI용 문안:** “Ozkan 등은 평균 지름 150 nm의 개별 Pyrograf-III VGCNF를 MEMS 인장 장치로 시험하여, 초기 굴곡을 편 뒤의 축 인장 탄성률을 pyrolytically stripped 등급에서 180 ± 60 GPa, 고온 열처리 HHT-LD 등급에서 245 ± 52 GPa로 보고했다. 두 값은 등급별 평균이며 초기 섬유망 강성이 아니다.” [인쇄 p.1 초록, p.2 Fig. 1·Table 1, p.5; 마지막 구별은 카드 판정]

**영문 근거 — 문장별 용도와 위치.**

| 용도 | 인용 |
|---|---|
| MEMS 인장, 크기 [p.1 초록] | “Individual as-fabricated, high temperature heat-treated and graphitized/surface oxidized vapor grown carbon nanofibers (VGCNFs), with average diameter of 150 nm were tested for their elastic modulus and their tensile strength by a MEMS-based mechanical testing platform.” |
| 평균 \(E\)의 두 끝 [p.1 초록] | “The elastic modulus increased from 180 GPa for as-fabricated, to 245 GPa for high temperature heat-treated nanofibers.” |
| 공급처·등급 [p.1 §2] | “Three grades of highly graphitic, Pyrograf-III, carbon nanofibers were obtained from Applied Sciences Inc. (Dayton, OH).” |
| 고정 [p.2 §2] | “Subsequently, individual VGCNFs were attached to the grips of a MEMS-based experimental setup with a 2-µm thick Pt layer deposited with the aid of a Focused Ion Beam (FIB) to achieve perfect bonding of the nanofibers to the grips.” |
| 로드셀 [p.2 §2] | “They incorporated a double column polycrystalline silicon loadcell, as shown in Fig. 1a.” |
| 힘 교정 [p.2 §2] | “In order to calculate the axial force on the fiber, the spring constants of the loadcells were determined experimentally by a new traceable force calibration method described in [9].” |
| 내경 측정 한계 [p.2 §2] | “Although the outer radius was determined accurately, the inner radius was not always possible to measure.” |
| 공칭값 선택 [p.2 §2] | “Thus, the analysis in this paper employs the nominal nanofiber strength using solely the outer fiber diameter.” |
| 저하중 한계 [p.2 §2] | “Therefore, measurements taken at small applied forces do not provide a reliable value for the nanofiber modulus.” |
| 적합 구간 [p.2 Fig. 1 캡션] | “The slope of the linear fit of the data in filled circles is the elastic modulus.” |
| 초기 기울기에 대한 저자 해석 [p.2 Fig. 1 캡션] | “The initial gradual change in the fiber stiffness is due to the fiber waviness in its natural state.” |
| 회귀 대조 [p.3 §3] | “However, linear regression provided virtually the same values for the Weibull parameters.” |
| 분포의 해석 [p.3 §3] | “For two of the three fiber grades, the calculated Weibull moduli were relatively small indicating the presence of a broad spectrum of flaws [12].” |
| 산화 해석의 강도 [p.3 §3] | “A comparison between the characteristic strength of the HHT and the HHT-OX fibers implies a slight or no increase in the average size of the catastrophic flaws.” |
| 단면 관찰 [p.3 §3] | “In general, the diameter of the hollow core was about ½ that of the outer fiber diameter.” |
| 중공 쪽 말단 [p.4 Fig. 3 캡션] | “Loops also form at the interior end of the stacked graphene inner layers during heat treatment.” |
| 표면 관찰 [p.4 Fig. 3 캡션] | “Notice the significantly larger surface roughness of the pyrolytically stripped nanofiber compared to the high temperature heat-treated nanofiber.” |
| 파면과 층간 미끄럼 [p.4 Fig. 4 캡션] | “The fractured fiber profiles show cleavage fracture of the outer turbostratic and sliding of the inner graphene planes of the stacked truncated cone structure of the nanofibers as shown by the remnant protruding cones.” |
| AFM 비교 [p.5 §3] | “The elastic moduli that were obtained in this work (180 ± 60 GPa for pyrolytically stripped and 245 ± 52 GPa for high temperature heat-treated) are higher than those obtained by AFM-based simple bending experiments [3].” |
| 정렬만으로는 부족하다는 저자 해석 [p.5 §3] | “This implies that, even when fully aligned, unless significant stress is applied to VGCNFs to remove their initial tortuosity, these fibers do not contribute to the composite stiffness with their true stiffness.” |
| 강성과 강도의 반대 방향 [p.5 §4] | “Heat-treatment increased the nanofiber elastic modulus from 180 to 245 GPa while the mechanical nanofiber strength was reduced by 15–20%.” |
| 산화 뒤 분포 [p.5 §4] | “The narrow flaw distribution in the graphitized VGCNFs was slightly broadened by the oxidative treatment that affects only the fiber surface.” |

## 11. 주의/한계

- **원문 내부 불일치 — 특성강도의 끝자리.** Table 1의 \(3.35,2.85,2.75\) GPa와 p.3 본문의 \(3.34,2.84,2.74\) GPa는 등급마다 **표 − 본문 = +0.01 GPa**다 [인쇄 p.2–3; 카드 산술]. 초록은 본문 쪽 범위를 따른다. 어느 쪽을 정정값이라고 확정할 원자료가 없다.
- **원문 내부 불일치 — Fig. 2의 실험점과 Table 1 평균 대조.** 범례를 빼고 보이는 사각형 각각이 같은 가중치의 강도 관측 하나라고 놓으면, §3-3 좌표의 산술평균은 PS \(35.39/12\simeq2.95\), HHT-LD \(31.83/12\simeq2.65\), OX \(29.94/12\simeq2.50\) GPa [카드 산술, p.3 Fig. 2 판독]. 표 평균은 각각 **2.90, 2.35, 2.40 GPa** [인쇄 p.2]. 특히 HHT-LD의 차이는 약 **+0.30 GPa**로 가로 판독 폭(약 ±0.04 GPa)보다 크다. **그림에 보이는 점의 평균**과 **인쇄된 표 평균**을 별개로 남긴다. 원자료·표본 대응·점 가림 여부가 확인되지 않으므로 표를 판독값으로 교체하지 않는다.
- **원문 내부 표현 차이 — 산화 뒤 ‘강도 감소’.** p.5의 “marginal additional reduction in the fiber strength after surface oxidation”는 **특성강도**의 변화와 맞지만, Table 1의 **평균 강도**는 약간 오른다(§3-1). 감소 문구에 통계량을 명시해야 한다.
- **\(E\)를 보고한 범위.** 결론은 세 등급의 물성을 포괄해 서술하지만 OX의 \(E\)는 표에 없다. 245 GPa를 OX에 대입하거나 Fig. 1b의 예시 기울기를 제3의 등급 평균으로 추가하지 않는다.
- **측정·해석의 경계.** 파면·미세구조와 인장 결과는 관측이고, 외층의 균열 개시 저항, 열처리에 의한 결함 모집단 변화, AFM 힘 용량이 선행 굽힘값과의 차이를 만든다는 설명은 저자 해석이다. 등급별 결함 크기 직접 계수, 전기·열전도도 측정, 복합재 보강 검증은 없다.
- **통계와 하중 모드.** Eq. (1)은 누적 파괴확률이며 확률밀도 자체가 아니다. 강도는 공칭 인장 파단응력이다. 일축 압축 항복·경도·Heckel 항복압으로 환산할 식, 제하 탄성률 또는 잔류 변형률은 없다.

## 12. 참고문헌 — 우리가 더 볼 것

서지는 원문 목록 표기대로 옮겼다(p.5 [1]–[5], p.6 [6]–[14]). 이 입력에서는 이 두 참고문헌 쪽의 글 층을 사용했으며 별도 쪽 그림으로 숫자를 재대조하지 못했다. → 메인 세션: p.5–6 쪽 렌더로 아래 항목의 권·쪽·해를 대조 — 같음 [메인 세션 대조 2026-11-30].

| 원문 목록 서지 | 볼 이유 |
|---|---|
| [2] Endo M, Kim YA, Hayashi T, Yanagisawa T, Muramatsu H, Ezaka M, et al. Microstructural changes induced in “stacked cup” carbon nanofibers by heat treatment. Carbon 2003;41(10):1941–7. | 열처리·stacked cup 구조 설명의 선행 근거. |
| [3] Lawrence JG, Berhan LM, Nadarajah A. Elastic properties and morphology of individual carbon nanofibers. ACS Nano 2008;2(6):1230–6. | 직접 이웃. Ozkan p.5에서 AFM 굽힘과 대조한다. 인장값의 출처와 굽힘값의 출처를 나눈다. |
| [4] Uchida T, Anderson DP, Minus ML, Kumar S. Morphology and modulus of vapor grown carbon nano fibers. J Mater Sci 2006;41:5851–6. | 형태와 탄성률을 연결할 때 측정법·단면 정의를 원문으로 확인할 대상. |
| [5] Endo M, Kim YA, Hayashi T, Nishimura K, Matusita T, Miyashita K, et al. Vapor-grown carbon fibers (VGCFs): basic properties and their battery applications. Carbon 2001;39(9):1287–97. | p.5의 지름별 선행 강도와 배터리 응용 맥락. |
| [6] Tibbetts GG, McHugh JJ. Mechanical properties of vapor-grown carbon fiber composites with thermoplastic matrices. J Mater Res 1999;14(7):2871–80. | p.5가 인용한 2.92 GPa의 시험 대상·정의 확인. |
| [7] Naraghi M, Chasiotis I, Kahn H, Wen Y, Dzenis Y. Novel method for mechanical characterization of polymeric nanofibers. Rev Scientific Instrum 2007;78(8):085108-1–7. | MEMS·DIC 시험법 출처. |
| [9] Naraghi M, Chasiotis I. Optimization of comb-driven devices for mechanical testing of polymeric nanofibers subjected to large deformations. J Microelectromech System 2009. doi:10.1109/JMEMS.2009.2026944. | p.2가 로드셀 힘 교정의 출처로 지목. 권·쪽은 목록에 없음. |
| [11] McCarty A, Chasiotis I. Description of brittle failure of non-uniform MEMS geometries. Thin Solid Films 2007;515(6):3267–76. | Weibull 최대우도 연립식·작은 표본 확률추정의 출처. |

## 13. [미확인] 목록

- OX 등급의 탄성률, Fig. 1b 시편의 등급·대표성, 등급별 \(E\) 측정 표본 수와 `±`의 상세 정의.
- 시험 온도·습도·변형률 속도, 시편별 게이지 길이·외경·내경, 그립·로드셀 상세 치수 및 스프링 상수, 직선화 판정 하중과 적합 구간 선정 알고리즘.
- 등급별 원시 파단강도, Fig. 2 실험점과 Table 1 평균의 표본 대응, 특성강도 끝자리 차이의 이유, 적합 모수의 불확도.
- 장치에 해당하지 않는 압밀 금형·벽·롤·충전 치수, 입자 소성·접촉 모델 및 계산 비용, 가압·탈압 기공·진밀도 자료는 본문에 없다.

## 🔗 관련 카드

- [`lawrence2008_single_vgcnf_elastic_modulus_morphology`](lawrence2008_single_vgcnf_elastic_modulus_morphology.md) — Ozkan의 ref [3]은 단섬유 AFM 굽힘 비교 대상. 후보 표의 b33 · L315 · L325에 귀속된 **180–245 GPa**는 Ozkan p.2 Table 1의 두 인장 평균과 일치한다. 숫자를 정정할 문제가 아니라 1차 출처·등급·직선화 조건을 보강할 자리다. → 메인 세션: lawrence2008 L315 · L325 는 Ozkan 값을 ‘[미확인]’ · ‘PDF 미확보 그대로’ 로 두었다 — 이 카드로 해소 (역링크 추가) [메인 세션 대조 2026-11-30].
- 동일 제1저자·동년의 별도 카드와 가리킨 카드의 해당 줄 전문은 **정본 확인 못 함 (API)**. 새 이웃 slug를 추정하지 않았다. → 메인 세션: 동일 제1저자 · 동년 카드 없음 (위 §2 메모) [메인 세션 대조 2026-11-30].
- [`endo2001_vgcf_basic_properties_battery_applications`](endo2001_vgcf_basic_properties_battery_applications.md) — ref [5] 원 논문 (*Carbon* 39 (2001) 1287–97): p.5 의 지름별 선행 강도 비교 대상 · VGCF 단섬유 저항률 · 압분체 σ · 인장 물성 — 그 카드 §(④) 가 ‘Ozkan 2010 PDF 미확보’ 로 둔 자리를 이 카드가 채운다 (역링크 추가) [메인 세션 연결 2026-11-30].

<!-- 끝 보고
slug ozkan2010_vgcnf_mechanical_properties_tensile · 카드 약 220줄
크롭: 첨부로 본 4 / 안 본 1 (표 값은 PDF p.2) · 손·재크롭 없음 · INDEX_DEM 절 제안: 흐름 밖 — 탄소 도전재 단섬유 물성·SI 근거
서지: 후보 표의 Ozkan 2010, Carbon 48, 239는 맞음; 첫 쪽으로 공저자·제목·239–244·DOI 보완, queue bib와 충돌 없음
핵심 값: PS 180 ± 60 / HHT-LD 245 ± 52 GPa (직선화 후 축 인장 E); OX E는 ‘–’
카드 문제: 이웃에 전해진 두 중심값 일치; 원문 내부는 특성강도 표–본문 +0.01 GPa, Fig. 2b 가시점 평균과 표 평균 차이, 산화 뒤 평균·특성강도 방향 차이
남은 [미확인]: 시험 속도·온도, 게이지 길이·직선화 기준, 원시 표본 대응
못 한 것: 정본 중복·이웃 줄·참고문헌 쪽 그림 재대조, 파일 쓰기·색인·비교 문서·커밋·push
comparison_vs_ours_DEM: 단섬유 인장 E와 입상 유효 접촉 E는 다른 양; 압밀 수치 비교 없음
이웃에 넣을 줄: [Ozkan 2010 단섬유 인장](ozkan2010_vgcnf_mechanical_properties_tensile.md) — Table 1의 PS/HHT-LD 평균 및 Fig. 1의 직선화 조건
의도 대조: 채움 (두 등급의 단섬유 축 인장값에 한함)
-->
