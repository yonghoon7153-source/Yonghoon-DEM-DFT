<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `lin2024_solid_electrolyte_pore_arrangement_filament_failure`
본 카드(꼴): chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md [E]. 본문 p.1–7 = 인쇄 2387–2393 (인쇄 쪽 = 2386 + PDF 쪽); SI p.1–11 = 보충 PDF 자체 쪽. 아래 p.는 본문, SI는 별도 표기.
[인쇄] = 본문·SI 문장, 식, 표 또는 그림 안 글자. [판독] = 첨부 크롭의 눈금과 점·선·색 범례를 눈으로 맞춘 근삿값; 판독 오차는 실험 오차가 아니다. [카드 산술] = 출처 값과 식으로 계산. [미확인] = 제공된 본문·SI에서 확인되지 않음. 관측·계산·저자 해석·카드 제안을 구분한다.
첨부로 본 크롭: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_S1.png, fig_S2.png, fig_S3.png, fig_S4.png, fig_S5.png, fig_S6.png, fig_S7.png, fig_S8.png.
안 본 크롭: tab_S1.png. Table S1의 수치는 SI p.1 표의 PDF 글에서 읽음([인쇄]); 크롭 판독이 아니다. 손 크롭·다시 자른 것 없음(크롭은 실행기 몫). -->

# 냉간 일축 성형한 Li₆PS₅Cl에서 미분의 낮은 평균 기공률은 높은 단락 전류를 보장하지 않는다 — 미분·저압 시편의 국소 기공 집중, 고체상 수송 굴곡도 편차와 Li 계면 전류 집중을 XCT·대칭셀·영상 기반 계산으로 연결했지만 파괴 경로나 탈압을 직접 측정한 것은 아니다 — Lin et al. (ACS Energy Letters, 2024)

> slug `lin2024_solid_electrolyte_pore_arrangement_filament_failure` · DOI `10.1021/acsenergylett.4c00744` · type `실험 (순수 LPSCl 냉간 일축 성형·XCT·Li 대칭셀 CCD/EIS) + 3D 영상 기반 유한체적 수송·계면 반응 계산; 압밀 DEM/MPM 아님` · PDF `1129c54f-100._Nonintuitive_role_of_solid_electrolyte_porosity_on_failure.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Nonintuitive Role of Solid Electrolyte Porosity on Failure
> **저자 · 소속**: Lin Lin, Abhinand Ayyaswamy, Yanjie Zheng, Austin Fan, Bairav S. Vishnugopi, Partha P. Mukherjee, and Kelsey B. Hatzell* — 첫 쪽 저자순. 소속은 p.6·SI p.1: Lin·Hatzell = Andlinger Center for Energy and the Environment, Princeton University; Zheng·Hatzell = Department of Mechanical and Aerospace Engineering, Princeton University; Fan = Department of Chemical and Biological Engineering, Princeton University (Princeton, New Jersey 08540, United States); Ayyaswamy·Vishnugopi·Mukherjee = Department of Mechanical Engineering, Purdue University (West Lafayette, Indiana 47907, United States). *교신 Hatzell. **ACS Energy Letters** (인용 머리글 *ACS Energy Lett.*) **9** (2024), **2387–2393**, DOI `10.1021/acsenergylett.4c00744` [인쇄 p.1].
> **이웃 카드 (링크만)**: [`lei2026_se_particle_size_effects_review`](lei2026_se_particle_size_effects_review.md) · [`thompson2026_high_pressure_densification_lps_lpscl_xrd_tomography`](thompson2026_high_pressure_densification_lps_lpscl_xrd_tomography.md)
> **절대값 전이**: 안 된다 — 같은 명목 조성이라도 분말 등급, 영상에서 보이는 기공, 성형 후 측정 상태, Li 접촉·스택압·CCD 절차가 붙은 값이다. 전이할 것은 **같은 연산자로 전체 평균과 국소 편차를 따로 비교하는 방법**이다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**같은 성형압에서는 평균 기공률이 크게 달라도 CCD가 비슷하고, 더 치밀한 시편이 오히려 먼저 단락되는 조건 쌍도 있다.** 이 논문의 가치는 “공극이 많으면 깨진다”는 단일 판정 대신, *어디에 공극이 몰려 고체상 이온 경로와 Li 계면 전류가 불균일해졌는가*를 물을 수 있게 한 데 있다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 열화 — 평균 기공률만으로 파괴 개시 순서를 매길 수 있나? | **fine·100 MPa: 기공 9.5%, CCD 약 0.40** 대 **regular·300 MPa: 기공 15.4%, CCD 약 1.00 mA/cm²**. 더 치밀하지만 더 낮은 전류에서 실패한다. 반면 *각 입도 안에서는* 성형압 증가와 함께 기공률은 낮아지고 CCD 중심값은 오른다. | 기공률 [인쇄] Table S1; CCD [판독] Fig. 2, p.3, §3-1 |
| 평균이 가린 차이를 어디서 찾나? | fine·100 MPa의 두께 방향 기공률 표준편차는 **2.81%p**로 여섯 조건 중 가장 크다. 국소 체적으로 나누면 기공률·방향별 굴곡도에 봉우리가 나타난다. 표면 부근 기울어짐의 영상 인공물 가능성도 있다. | [인쇄] Table S1, p.3–4; [판독] Fig. 3(a), Fig. 4(e,f), Fig. S7 |
| 공극과 계면을 잇는 양은? | XCT로 분할한 **고체상**에서 이온이 흐르게 계산했다. 인가 **1 mA/cm²**, 초기 접촉 **93.06%**에서 fine·100 MPa의 일부 계면에 **2.4 mA/cm²**. 이는 계산 국소값이지 측정 CCD가 아니다. | [인쇄] p.5–6, Fig. 5(d), SI p.7–9 |
| 실제로 본 파괴는? | 대칭셀 전압으로 단락 개시를 검출했다. fine·500 MPa 대표 셀은 **1.2 mA/cm² soft-short**. 저자들은 전류 집중 → stripping 중 불균일 접촉 손실 → 이후 plating에서 필라멘트·단락으로 해석한다. | [인쇄] Fig. S5(f), SI p.4·7, p.5–6 |

⛔ **단락 검출 ≠ 필라멘트의 현장 영상 ≠ 기계적 파괴강도.** 제조 후 기공 영상, 별도 대칭셀 전압, 정적 수송 계산을 연결한 것이다. 공극 간격의 단일 주기, 균열 진전 속도, 파단 응력, 단락을 유일하게 정하는 임계 기공률을 얻은 것이 아니다.

## 0-1. ★ 고른 의도 대조

후보 표 N-100의 의도: **열화 — “공극 ↔ 파괴” (thompson2026) · lei2026은 원 논문 카드 없음으로 적음.**

| 의도의 문장 | 판정 | 원문 위치 · 값 · 조건 · 2차 인용 대조 |
|---|---|---|
| “공극 ↔ 파괴”를 원 논문으로 채운다 | **채움** — 파괴가 대칭셀의 전기적 실패 개시라는 뜻에서 | 순수 Li₆PS₅Cl regular/fine을 **100·300·500 MPa, 3 min** 성형 [인쇄 SI p.6]. Table S1은 제조 후 펠릿의 XCT와 질량·치수 기준 비교(진밀도 수치·정확한 측정 하중·온도 미기재); CCD는 별도로 Li 접합 **20 MPa, 5 min**, 스택 **15 MPa**에서 측정 [인쇄 SI p.7]. Fig. 2의 역전 사례와 Fig. 4–5의 수송 해석이 직접 근거. |
| “공극 ↔ 파괴”가 *공극에서 균열·필라멘트가 자라는 경로를 직접 보았다*는 뜻인가? | **없음** | Fig. S2–S3는 성형 시편의 공극, Fig. 5는 계산 전류, Fig. S5는 전압이다. 필라멘트가 연결 공극·입계를 따라 자란다는 직접 선례는 p.2·6에서 **선행연구**로 인용한다. |
| Thompson의 서지와 Lei의 경유 인용 | **서지 채움 / 정본 상태는 판정 밖** | [F]의 Thompson L225 축약 서지는 원문 p.1의 저자·제목·권·쪽과 맞는다. Lei L279·L244는 [F]에서 “Lin 2024 → thompson2026” 경로로만 제시됨. 대조할 2차 인용 수치가 주어지지 않았다. “원 논문 카드 없음”은 실험 명제가 아니라 당시 큐레이션 메모다. 후속 처리 기록 없음([F]); **정본 확인 못 함 (API)**. |

## 1. 한 줄 요약

입도를 줄이면 LPSCl 펠릿의 평균 기공률은 떨어지지만, 낮은 성형압에서 남은 국소 고기공 영역까지 없어지지는 않는다. 이 영역이 이온을 우회시키고 계면 일부에 전류를 모은다는 계산은, 미분 시편의 낮은 CCD를 **평균 밀도만으로 설명할 수 없는 이유**를 제시한다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Lin Lin · Abhinand Ayyaswamy · Yanjie Zheng · Austin Fan · Bairav S. Vishnugopi · Partha P. Mukherjee · Kelsey B. Hatzell* | *ACS Energy Letters*, Letter, **9** (2024), **2387–2393** | `10.1021/acsenergylett.4c00744` | argyrodite 조성 Li₆PS₅Cl(LPSCl); SI는 공급 분말을 “amorphous LPSCl powders”라 부름. Li 금속 대칭셀; AM 없음 | 성형 실험·XCT·SEM·EIS·계단식 CCD + 3D 유한체적 직접 수치해석 |

[인쇄 p.1] 접수 March 14, 2024 · 수정 April 13 · 승인 April 18 · 출판 April 24. PDF 문서정보의 `nz4c00744 1..7`은 논문 제목이 아니다. SI `678013c7-100._Sup_Nonintuitive_role_of_solid_electrolyte_porosity_on_failure.pdf`의 표지에는 *Non-intuitive role …*로 하이픈이 있지만 정식 제목은 본문 첫 쪽의 **Nonintuitive Role …**이다.

## 3. 핵심 수치

### 3-1. 성형압–기공률–CCD: 표의 값, 반복 셀의 중심값, 대표 한 셀을 분리

아래 성형압과 기공 세 열은 **[인쇄] SI p.1, Table S1**. `SD_z`는 z 위치별 단면 기공률의 표준편차(원표 단위 %, 여기서는 기공률의 %p). 밀도법은 펠릿 **질량·기하 치수**에서 구했다(p.2). `±`의 통계 정의와 사용한 진밀도는 [미확인]. Fig. 2 열만 **[판독] p.3**: x축 기공률 큰 눈금 2%p, y축 CCD 큰 눈금 0.2 mA/cm², 점 중심과 막대 양끝을 선형 판독(중심 약 ±0.02, 끝 약 ±0.03 mA/cm²). x값은 판독하지 않고 Table S1 사용. 마지막 열은 **[인쇄] SI p.4, Fig. S5**의 패널 안 글자다.

| 분말 | 성형압 (MPa) | XCT 기공 (%) | SD_z (%p) | 펠릿 밀도법 기공 (%) | Fig. 2 CCD 중심 (막대 하단–상단), mA/cm² | Fig. S5 대표 셀 CCD, mA/cm² |
|---|---:|---:|---:|---:|---|---|
| regular | 100 | 17.9 | 0.99 | 17 ± 2 | ≈0.33 (0.18–0.48) | 0.4 |
| regular | 300 | 15.4 | 0.92 | 15 ± 2 | ≈1.00 (0.80–1.20) | 1.0 |
| regular | 500 | 13.9 | 1.04 | 11 ± 2 | ≈1.27 (1.12–1.42) | 1.4 |
| fine | 100 | 9.5 | **2.81** | 11 ± 2 | ≈0.40 (0.29–0.51) | 0.4 |
| fine | 300 | 7.6 | 1.08 | 10 ± 2 | ≈1.23 (1.03–1.43) | 1.2 |
| fine | 500 | 6.1 | 0.80 | 4.9 ± 1.5 | ≈1.30 (1.13–1.47) | **1.2, soft-short** |

- **같은 압력 비교**: 100 MPa의 두 시편은 XCT 기공이 **17.9 − 9.5 = 8.4%p** 차이인데 둘 다 CCD가 낮다. 500 MPa에서는 **13.9 − 6.1 = 7.8%p** 차이인데 Fig. 2의 중심은 거의 겹친다 [카드 산술, Table S1·Fig. 2]. *다른 분말 사이에 한 개의 단조 법칙이 성립하지 않는다*는 반례다. 입도 안에서의 압력 효과까지 부정하는 무상관 검정은 아니다.
- CCD 통계는 조건당 **세 셀** [인쇄 p.3·SI p.7]; 막대가 SD인지 SEM인지는 [미확인]. 대표 한 셀의 이산 단락 전류를 Fig. 2의 점으로 대체하지 않는다. 높은 압력에서 fine가 “slightly greater”라는 본문 서술(p.3)은 중심값에 대한 서술이지 유의차 판정이 아니다.

### 3-2. 어떤 공극을 세었나 — Fig. 1, Fig. S1–S4

- [인쇄 p.2·SI p.6·Fig. 1·Fig. S1] 원료는 regular **3–5 µm**, fine **약 1 µm**. SEM 두 장의 스케일바는 각각 **5 µm**. 압축 전 입도 차이는 보이나, 이 두 사진으로 좁은 체적 입도분포나 성형 후 개별 입자 형상을 얻을 수는 없다.
- [인쇄 p.2·SI p.6, 식 (1)] 감쇠가 높은 밝은 상 = LPSCl, 낮은 어두운 상 = 기공. Avizo 분할 후 개별 기공 부피 \(V\)의 구 등가 지름 \(d_{\rm Eq}=(6V/\pi)^{1/3}\). 그림의 빈도 분모는 **검출된 기공 개수**다. regular의 **1–2 µm, 10–12 µm** 두 크기군은 본문 서술; fine는 작은 기공 쪽 한 봉우리가 지배한다. 그림에서 보이는 가장 작은 봉우리는 **0.92 µm** 복셀 한계에 가깝다.
- **[판독] Fig. 1(f,g), p.2**: x 큰 눈금 10 µm, y 0.1, 봉우리와 골의 위치 약 ±1–2 µm·높이 ±0.02. (f) regular의 작은 쪽 봉우리 높이는 압력 **100/300/500 MPa 순 약 0.38/0.25/0.31**; 약 7–9 µm에서 낮아진 뒤 큰 쪽의 넓은 봉우리 높이 약 **0.045/0.075/0.055**, 약 25–30 µm에서 세 곡선 모두 바닥에 가깝다. (g) fine는 세 압력 모두 약 **2 µm 부근 0.40–0.43**, 약 **5 µm에서 0.09–0.15**, 약 **10 µm에서 0.01–0.03**; regular처럼 뚜렷한 두 번째 봉우리는 없다. 선이 겹치는 fine의 압력별 미세 순위는 매기지 않는다.
- [인쇄 SI p.2–3, Fig. S2–S3] **100 µm** 변의 회색 단면과 두 상으로 칠한 정육면체는 *표시용*. regular 영상에는 상대적으로 큰 어두운 영역이 보이고 fine 고압에서는 작고 흩어진 공극이 많다. 이 작은 큐브 하나의 외관으로 전체 연결률을 판정하지 않는다.

**[판독] Fig. S4(a,b), SI p.4** — 압력별로 분석창을 키우면 평균보다 산포가 더 크게 달라진다. 각 점은 **서로 다른 창 세 개의 평균과 SD** [인쇄 캡션]. x 큰 눈금 100 µm, y 2%p; 중심·막대 반폭을 인접 눈금으로 판독(평균 약 ±0.2%p, 반폭 약 ±0.3%p). 왼쪽/가운데/오른쪽은 변 **92 / 약 276 / 460 µm**(양끝 [인쇄] 캡션).

| 패널 · 성형압 | 기공률 평균, 작은/가운데/큰 창 (%) | SD 반폭, 작은 → 큰 창 (%p, 근사) |
|---|---|---|
| (a) regular 100 MPa | 17.4 / 18.1 / 18.3 | 0.9 → 0.7; 중간 창에서 오히려 더 큰 구간도 있음 |
| (a) regular 300 MPa | 14.8 / 15.4 / 15.3 | 2.2 → 0.7 |
| (a) regular 500 MPa | 14.9 / 14.4 / 14.3 | 3.0 → 0.5 |
| (b) fine 100 MPa | 9.0 / 7.6 / 9.3 | **4.1 → 0.7**; 평균도 중간에서 낮아졌다가 회복 |
| (b) fine 300 MPa | 6.7 / 6.6 / 7.4 | 2.2 → 0.6 |
| (b) fine 500 MPa | 7.2 / 6.0 / 6.1 | 1.3 → 0.2 |

큰 창들 사이 평균의 일관성은 높아져도 **한 창 내부의 불균일이 사라진 것은 아니다**. Fig. S4 막대는 Table S1의 `SD_z`도, Fig. 2의 셀 반복 막대도 아니다. p.3은 큰 창 SD를 **∼0.5%**라 요약한다 [인쇄]; 모든 계열에 동일하게 적용할 오차가 아니다.

### 3-3. 단면 평균, 면내 구조인자, 국소 체적은 서로 다른 연산자다

**Fig. 3(a), p.4 [판독]**: 세로 z 큰 눈금 100 µm, 가로 기공분율 0.04. 아래 표는 각 곡선의 하단/중간/상단(\(z\) 약 10/210–230/445 µm; z 약 ±10 µm, 기공분율 약 ±0.003)을 잇는다. 빈 원 regular, 찬 원 fine.

| 성형압 | regular, 아래 → 중간 → 위 | fine, 아래 → 중간 → 위 |
|---|---|---|
| 100 MPa | ≈0.166 → 0.177 → 0.187; 중상부 약 0.198까지 | ≈0.080 → 0.083 → **0.186**; 상승의 대부분이 위 가장자리에 몰림 |
| 300 MPa | ≈0.167 → 0.163 → 0.146; 상부 한때 약 0.14 | ≈0.069 → 0.072 → 0.097; 아래쪽에 약 0.060의 골 |
| 500 MPa | ≈0.125 → 0.147 → 0.152; 아래쪽 약 0.12 | ≈0.054 → 0.057 → 0.090; 내부가 가장 평탄한 편 |

[인쇄 p.3, Fig. 3(b–g)] 구조인자는 고정 \((x,y)\)에서 **z 전체를 따라 센 기공분율과 전체 기공분율의 차이**를 평가한다. 0에 가까울수록 그 열은 전체와 가깝다. **100 × 100 µm²** 시야. 푸리에 산란 구조인자나 기공 간격을 재는 길이가 아니다. [판독] 색 눈금 **0–0.10, 간격 0.02**에서 (b–d) regular는 세 압력 모두 높은 쪽 황색(대략 0.08–0.10) 배경이 넓고, (e–g) fine는 낮은 쪽 적색·주황(대략 0–0.04)이 더 넓다. (b→d), (e→g)에서 낮은 값의 영역이 늘어나는 것이 저자의 해석이다. 색 위치 오차는 약 한 눈금; 시야 평균이나 적색 면적분율은 인쇄되지 않았다. **면내 구조인자가 낮은 것과 fine·100의 상단 z 편차가 큰 것은 양립한다.**

### 3-4. RVE별 공극률과 고체상 굴곡도 — Fig. 4, Fig. S7

[인쇄 p.3–5, Fig. 4(a)] **500³** 점, 복셀 **0.92 µm**, 변 **460 µm** VOI → **4 × 4 × 4 = 64**개, 각 변 **115 µm**. 표시용 100 µm 큐브와 다른 크기다. 본문 요약 굴곡도는 regular **1.17–1.30**, fine **1.05–1.13**이며, fine·100의 굴곡도 SD는 **“4% to 8%”** [인쇄 p.3–4; 백분율 정규화 세부 미기재]. 이 범위는 모든 국소 곡선의 최솟값–최댓값이 아니다.

**[판독] Fig. 4(b,c,e,f)**: x축은 공간 거리 아닌 RVE 번호(표식 1, 16, 32, 48, 64). 선을 블록 번호·y 눈금에 맞춤; 좁은 봉우리 위치 약 ±1블록. (b) y 큰 눈금 4%p, 오차 약 ±0.5%p; (e) 10%p, 약 ±1%p; (c,f) \(\tau_z\) 눈금 0.1, 약 ±0.015.

| 패널 | 100 MPa | 300 MPa | 500 MPa |
|---|---|---|---|
| (b) regular 기공률 | 처음 약 17%, 중후반 약 21% 봉우리, 끝 약 19% | 초반 약 16–17%, 중후반 주로 14–16%, 끝 약 14% | 초반 약 16%에서 11–14%로 하락; 약 33·49번에 약 21%의 좁은 봉우리, 끝 약 11% |
| (c) regular \(\tau_z\) | 처음 약 1.26, 후반 약 1.35–1.38에 이르는 봉우리, 끝 약 1.32 | 초반 약 1.20, 중간 약 1.22, 후반 약 1.17–1.19 | 초반 약 1.20에서 약 1.14로 내려가나 일부 블록에서 약 1.39–1.40, 끝 약 1.16 |
| (e) fine 기공률 | 낮은 블록 약 5–7%, 16·32·48번 부근 약 17–19%, **64번 약 25%** | 처음 약 5–6%, 중간 약 7–8%, 끝 약 10% | 약 5–6%에서 중후반 일부 약 8%, 끝 약 6% |
| (f) fine \(\tau_z\) | 처음 약 1.05, 16번 부근 약 1.16, 끝 약 1.26; 반복되는 국소 봉우리 | 다수 약 1.05–1.09이나 **49번 부근 약 1.35**의 고립 봉우리, 끝 약 1.08 | 처음 약 1.04, 후반 약 1.06–1.08, 끝 약 1.05 |

(d,g)는 압력별 **공극망**의 소체적 렌더링이지, Li⁺가 공극을 타고 흐른다는 뜻이 아니다. 계산에서 공극은 **이온 절연상**이다. RVE 번호가 면의 끝을 돌아가는 순서까지 반영하므로 (e)의 반복 봉우리만으로 물질에 고유한 공간 주기를 정할 수 없다.

**[판독] Fig. S7(a–d), SI p.10**: x축 RVE 번호, y축 \(\tau_x,\tau_y\) 큰 눈금 0.1, 선 중심 약 ±0.01–0.02. 압력별로 면내와 두께방향의 *국소* 예외를 확인할 수 있다.

| 패널 | 100 MPa | 300 MPa | 500 MPa |
|---|---|---|---|
| (a) fine \(\tau_x\) | 처음 ≈1.06, 16번 ≈1.27, 마지막 ≈1.43 | 초반 ≈1.07, 중간 ≈1.09, 끝 ≈1.12 | 초반 ≈1.06, 중간 ≈1.07, 후반 주로 1.07–1.10 |
| (b) fine \(\tau_y\) | 처음 ≈1.06, 16번 ≈1.26, 48번 ≈1.28, 끝 ≈1.43 | 처음 ≈1.07 → 중간 ≈1.09 → 끝 ≈1.13 | 약 1.06–1.08, 후반 봉우리 ≈1.10, 끝 ≈1.08 |
| (c) regular \(\tau_x\) | 초반 ≈1.20, 후반 봉우리 ≈1.26–1.27, 끝 ≈1.24 | 초반 ≈1.19–1.21, 중간 ≈1.18, 끝 ≈1.16 | 초반의 골 ≈1.11, 후반 일부 ≈1.25, 끝 ≈1.12 |
| (d) regular \(\tau_y\) | 초반 ≈1.20, 중후반 ≈1.24–1.28, 끝 ≈1.24 | 초반 ≈1.20, 중간 ≈1.18, 끝 ≈1.17 | 초반의 골 ≈1.12, 후반 일부 ≈1.25, 끝 ≈1.13 |

**무엇이 예외인가:** fine·100은 *평균* \(\tau\)가 가장 크다는 사례가 아니라, 낮은 바탕값 위에 특정 위치의 큰 편차가 남는 사례다. 반대로 regular·500 및 fine·300에도 고립 봉우리가 있다. “고압일수록 모든 블록에서 개선”이라고 쓰지 않는다.

### 3-5. 계산 전류 분포와 계면 반응 편차 — Fig. 5, Fig. S8

[인쇄 p.5, SI p.9] 입력면 RVE **1–16**에 \(J_{\rm app}=1\ {\rm mA/cm^2}\), 반대쪽 \(z=460\ \mu{\rm m}\) 면 RVE **49–64**에 초기 Li 접촉 **93.06%**와 Butler–Volmer 반응. 매끈한 완전 치밀 SE의 기준 평균 **1.07 mA/cm²**는 본문 인쇄값이다(접촉 면적에 나눔). fine·100의 **국소 \(J_{\rm int}=2.4\ {\rm mA/cm^2}\)**도 본문 인쇄값. [카드 산술] \(2.4/1=2.4\)배 인가전류, \(2.4/1.07\simeq2.24\)배 접촉면 기준 평균. 이는 국소 집중비이며, 전하 보존상 모든 접촉점의 전류가 동시에 이 배수로 늘어날 수는 없다.

**Fig. 5(a–f), p.5**: [인쇄] 지도 x,y **0–460 µm**, 블록 경계 간격 **115 µm**. 아래 범례 상한은 그림 글자 [인쇄], 영역 대비는 **[판독]**(색 띠를 각 패널 *자기* 범례에 대조; 약 한 색 눈금 오차). 백색 점 모두를 최댓값으로 세지 않는다.

| 조건 · 패널 | \(j_{\rm int}\) 범례, mA/cm² | 영역별로 보이는 차이 |
|---|---|---|
| regular·100 (a) | 1–2.2, 눈금 0.3 | 좌측의 적색은 낮은 쪽 약 1.3–1.5, 위 가운데·아래 일부 주황 블록은 약 1.5–1.8, 주위보다 밝은 작은 영역이 섞인다. |
| regular·300 (b) | 1–1.8, 눈금 0.2 | 대부분 주황 약 1.3–1.5, 오른쪽 하단 쪽의 밝은 블록은 약 1.5–1.7, 같은 면 안에서도 균일하지 않다. |
| regular·500 (c) | 1–2.2, 눈금 0.3 | 좌상단 한 블록이 황색 약 1.8 이상, 중앙 적색 약 1.3–1.5, 우하단 짙은 영역 약 1.1–1.3. 최대 범례가 (b)보다 낮아지는 것은 아니다. |
| fine·100 (d) | 1–2.4, 눈금 0.35 | 짙은 중앙·좌측 약 1.0–1.35와 아래쪽 주황 블록이 공존하고 **우하단 한 블록에 가장 밝은 영역**. 본문이 이 조건에서 2.4를 보고한다. |
| fine·300 (e) | 1–1.5, 눈금 0.125 | 상부 일부 적색 약 1.15–1.25, 넓은 주황부 약 1.25–1.35, 좌하단 및 오른쪽 일부 황색 약 1.35–1.45. |
| fine·500 (f) | 1–1.5, 눈금 0.125 | 주로 주황 약 1.25–1.35, 아래 가운데 일부가 더 낮고 가장 밝은 영역도 (d)처럼 모서리 블록 전체를 차지하지 않는다. |

**[판독] Fig. S8, SI p.11**: x축 계면 블록 49–64, y축 `reaction heterogeneity`(mA/cm²) **로그축**. 점 사이 꺾임을 10배 눈금 사이에서 읽음(약 ±0.15 decade, 위치 ±1블록). 이는 Fig. 5의 \(j_{\rm int}\) 자체가 아니다. 이 편차 지표의 정확한 집계식은 [미확인].

| 패널 | 100 MPa | 300 MPa | 500 MPa |
|---|---|---|---|
| (a) fine | 49번 약 \(9×10^{-4}\), 초반 골 \(3×10^{-4}\); **60·64번 약 \(4×10^{-2}\)** | 49번 약 \(1.5×10^{-3}\), 50·57번 약 \(3–4×10^{-3}\), 끝 약 \(1.3×10^{-4}\) | 시작 약 \(2×10^{-4}\), 58번 부근 약 \(7×10^{-4}\), 끝 약 \(2×10^{-4}\) |
| (b) regular | 시작 약 \(2.5×10^{-3}\), 초반 봉우리 약 \(1.1×10^{-2}\), 끝 약 \(6×10^{-3}\) | 시작 약 \(2×10^{-3}\), 60번 부근 약 \(9×10^{-3}\), 끝 약 \(10^{-3}\) | 시작 약 \(1.4×10^{-2}\), 57·61번 부근 다시 약 \(10^{-2}\), 끝 약 \(2–3×10^{-3}\) |

따라서 fine·100이 모든 계면점에서 제일 나쁜 것이 아니라 **상위 꼬리가 특정 블록에서 크다**. 저자의 “maximum heterogeneity” 해석(p.5–6)에 맞는 비교다.

### 3-6. 전기화학 원신호 — Fig. S5, Fig. S6

**[판독] Fig. S5(a–f), SI p.4**: 시간 눈금 10 h, 좌측 전압 0.1 V, 우측 인가 전류밀도 1 mA/cm². 아래는 파란 전압선의 대략적 시점(±1–2 h)·크기(±0.01–0.02 V); 단락 전류는 판독 대신 §3-1의 **패널 인쇄값**을 쓴다. 빨간 전류는 계단식으로 증가하며 끝부분 약 ±2 mA/cm² 이상까지 그려진다. 단락 뒤의 빨간 계단은 견딘 전류가 아니다.

| 패널 | 처음 → 전환 부근 → 뒤의 전압 |
|---|---|
| (a) regular·100 | 처음 약 +0.02 V, 첫 역전 뒤 약 −0.03 V, 약 20 h 뒤 +0.06–0.07 V 부근에서 급락; 뒤는 거의 0 V. |
| (b) regular·300 | 처음 약 +0.01 V, 중후반 진폭 약 0.04–0.05 V, 약 45–46 h 뒤 급감해 거의 0 V. |
| (c) regular·500 | 처음 약 +0.01 V, 약 40–50 h 진폭이 약 0.04–0.07 V까지 증가, 약 51–53 h 뒤 작은 잔류 신호. |
| (d) fine·100 | 처음 약 +0.02 V, 약 20 h 뒤 약 +0.05–0.06 V에서 무너짐, 이후 수십 mV 이하의 작은 전압. |
| (e) fine·300 | 처음 약 +0.01 V, 약 45–49 h 진폭 약 0.07–0.09 V, 이후 거의 0 V로 급감. |
| (f) fine·500 | 처음 약 +0.01 V, 약 45–50 h부터 파형 교란, 끝에는 대략 ±0.1–0.2 V의 불규칙 진동. 영구적인 0 V 평탄부가 아닌 **soft-short**로 표기. |

**[판독] Fig. S6, SI p.5**: Nyquist 가로 Re(Z) 20 Ω, 세로 −Im(Z) 10 Ω 큰 눈금. 원의 중심을 따라 읽음(가로 약 ±2–3 Ω, 세로 ±1–2 Ω; 저저항 계열은 중첩). 다음 \((x,y)\)는 **보이는 좌표**이지 등가회로 피팅 결과가 아니다.

| 계열 | 보이는 호·실수축 부근 특징 (Ω) |
|---|---|
| regular·100 | 약 (91,13)에서 (110,8) 쪽으로 내려와 (119,0–1) 부근, 오른쪽 끝 약 (126,2). |
| fine·100 | 약 (111,28), (140,22), (157,0) 부근을 지나 약 (163,2). 다른 조건보다 오른쪽이며 큰 허수 성분을 보인다. |
| regular·300 | 다른 저저항 호와 겹침. 주황 빈 원의 높은 쪽이 대략 (63–66,4), (68–70,2–3)으로 낮아지고 오른쪽 가지는 약 (76–77,2). |
| fine·300 | 약 (52,−13)에서 (61–62,0) 부근으로 오르고, 오른쪽 약 (75–77,2–3). 음의 세로값을 절댓값으로 뒤집지 않았다. |
| regular·500 | 좌측 약 (42,−4), 녹색 빈 원 호의 높은 쪽 약 (55–56,5), 오른쪽 약 (69–70,3). |
| fine·500 | 약 (41,−6)에서 (47–48,0), 오른쪽 녹색 찬 원 약 (61–62,3). |

[인쇄 Fig. S6 캡션] 저자들은 fine·100이 낮은 평균 기공률에도 전체 임피던스가 가장 크고 CCD 경향과 관련될 수 있다고 썼다. **벌크 저항과 Li 계면 저항의 분리 정량은 하지 않았다.**

## 4. ★ 방법

### 4-1. 무엇을 어떤 상태에서 측정했나

1. **분말·금형** [인쇄 SI p.6]: NEI Corporation의 amorphous LPSCl 두 등급, **90 mg**, Ar 글러브박스, 유압 프레스에서 **100/300/500 MPa, 3 min** 냉간 일축 성형. 원문: “The amorphous LPSCl powders were purchased from NEI Corporation.” XCT용 금형 **지름 1/8 inch**. “For X-ray tomography measurements, the pellets were pressed in a pressing die set with 1/8 inch diameter, wrapped with Kapton tape and transferred out of the glove box.” 즉 성형 뒤 포장·이송한 영상이며 **100–500 MPa를 실시간 유지한 in-die XCT가 아니다**. 촬영·치수 측정 때 정확한 잔류압이 0이었다고 명시하지는 않는다.
2. **영상** [인쇄 SI p.6]: regular = Argonne APS **2-BM 싱크로트론**, fine = **benchtop Zeiss Xradia Versa 520**. “The spatial resolution for both experiments are 0.92 µm.” 분할·가시화·개별 기공 부피는 Thermo Scientific Avizo, 구조인자·z 기공률은 자체 Matlab 코드. 3D 전체 VOI와 표시·국소 계산 창을 구분(§3). 장비가 다르므로 동일 복셀 크기가 동일 감쇠 대비·분할 오차까지 보장하지는 않는다.
3. **셀 조립** [인쇄 SI p.7]: “The Li|LPSCl|Li symmetric cells were fabricated within home-made pressure cell sets with 1 cm diameter stainless steel plungers.” Li 포일 **두께 200 µm, 지름 8 mm** → **20 MPa, 5 min** 접합 뒤 지름 **9 mm**. 나사 고정 지그에서 **15 MPa** 스택압. XCT 금형의 지름을 전기화학 셀 지름으로 쓰지 않는다. 스택압은 **SE 제조압이 아니다**.
4. **측정 절차** [인쇄 SI p.7]: Biologic, EIS **7 MHz–1 kHz** 후 Landt로 대칭셀 CCD. “The testing current density started from 0.2 mA/cm², and increased with increments of 0.2 mA/cm² until a short circuit observed.” 고정 면적용량 **2 mAh/cm²**, 조건당 **세 실험**. [카드 산술] 첫 반주기는 \(2/0.2=10\) h; Fig. S5 초반 넓은 계단과 맞는다. 고전류일수록 같은 용량의 반주기는 짧다. 측정 온도 수치, CCD 전압 판정 알고리즘은 [미확인].

### 4-2. 계산식·경계·검증

- **수송상과 격자** [인쇄 SI p.7–8, 식 (2)–(6); p.4–5]: 분할된 3D 입자상에 대해 \(\nabla\cdot(D\nabla C)=0\). \(D_{\rm SE}=1,\ D_{\rm pore}=0\), 고체상에서만 유한체적 이산화, 반복 선형해법 **BiCGSTAB**. “The governing equation is solved only in the solid phase by employing a finite volume discretization and an iterative solver (BiCGSTAB) to solve the linear system of equations.” 측면 무유속, 방향을 바꿔 x,y,z 계산. 플럭스로 \(D_{\rm eff}=D_0\epsilon/\tau\)를 역산한다. **\(\epsilon\)은 여기서 기공률이 아니라 SE 체적분율**. 농도차의 경계 표기는 식과 산문이 어긋난다(§11).
- **규모** [카드 산술; Fig. 4(a)·SI p.6]: \(500^3=125{,}000{,}000\) 복셀/VOI, \(500/4=125\) 복셀/블록 변, \(125^3=1{,}953{,}125\) 복셀/블록. *전체 복셀 수*이지 고체상 미지수 수·입자 수·병렬 코어 수가 아니다. 계산 시간·메모리·잔차 공차·격자 수렴은 [미확인].
- **계면** [인쇄 SI p.9, 식 (7)–(9)]: \(\nabla\cdot(\kappa_{\rm SE}\nabla\phi_{\rm SE})=0\); \(\kappa_{\rm SE}=1.5\ {\rm mS/cm},\ \kappa_{\rm pore}=0\). 입력면 \(-\kappa_{\rm SE}\partial_z\phi_{\rm SE}=I_{\rm app}\), 반대쪽 접촉면에서 \(i_0[\exp(\alpha_a F\eta/RT)-\exp(-\alpha_c F\eta/RT)]\)와 유속 평형, 측면 무유속. “The interfacial reaction currents are evaluated by either taking the gradient of overpotentials at Z = Lz or substituting directly in the Butler-Volmer expression.” 응력·손상·Li 성장 시간적분은 없다.
- **맞춘 대상·대조 수준**: 실험 CCD에 맞춰 접촉·파괴 상수를 역추정한 모델이 아니다. 측정 구조를 입력해 예측한 전류 편차를 CCD·EIS **조건별 경향**과 대조했다. XCT 기공률은 독립적인 펠릿 밀도법과, 창 대표성은 Fig. S4로 점검했다. 계면 각 점의 전류, 균열 위치, 필라멘트 길이를 공간 대응 검증한 자료는 없다.

### 4-3. 이 묶음의 네 질문

| 질문 | 원문 문장 · 위치 | 판정 |
|---|---|---|
| (i) DEM의 단단한 구·점접촉 한계를 직접 말했나? | p.5: “These subvolumes are treated as representative volumetric element blocks where the transport properties are evaluated by solving the Laplace equation based on the pore-particle arrangement in these RVEs.” p.6 ref. (10)은 타 논문의 die-compaction DEM 서지. | **해당 DEM 한계 문장 없음**. 영상 기반 수송의 설명을 점접촉 한계의 인용문으로 바꾸지 않는다. |
| (ii) 소성·큰 변형 계산이 어려운 이유, 우회와 비용은? | p.2: “The presence of two different sizes can enable a greater propensity for particle rearrangement and deformation leading to a denser component.” | 분말 충전의 일반적 설명. 이 논문은 입자 소성의 수치적 난점이나 우회를 검증하지 않고 **이미 눌린 구조를 측정**한다. 접촉법칙·기계 상수 맞춤·입자별 계산 비용 없음. 이 문장이 regular의 *기공* 이봉분포를 이봉 *분말* 혼합 실험으로 만들어 주지도 않는다. |
| (iii) 2D/3D와 전이 | p.2: “Two-dimensional radiographs can be segmented and reconstructed into a three-dimensional image for quantitative volumetric analysis (Figure 1(c)−(e)).” | 2D 투영/단면에서 **3D 구조 재구성**, 3D 수송 계산. 2D 압밀 계산값을 3D에 옮기는 법·검증은 없음. |
| (iv) 탈압·되돌아옴 | SI p.6의 “wrapped with Kapton tape and transferred out of the glove box”; SI p.7의 “to hold a stacking pressure of 15 MPa.” | 성형 뒤 영상과 별도의 하중 하 셀 시험이 있을 뿐, 동일 시편의 하중 중·제거 직후 두께, 되돌림률, 압력 제거 곡선은 없음. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | 입도 모식도, 감쇠 영상 → 공극/SE 분할 → 3D; (f,g) 공극 개수 기준 등가 지름 분포 | 입도와 기공 크기를 구분; 이봉성·검출 하한 (§3-2) |
| Fig. 2 · `fig_2.png` | 기공률–CCD 여섯 점과 막대 | 분말 내 압력 효과와 분말 간 역전의 구분 (§3-1) |
| Fig. 3 · `fig_3.png` | (a) z 기공률, (b–g) 열별 기공률 편차 지도 | 상단 인공물과 벌크 불균일 구분 (§3-3) |
| Fig. 4 · `fig_4.png` | RVE 배치·전류 방향, 블록별 기공률·\(\tau_z\), 공극망 | 평균이 같은지와 국소 봉우리가 남는지를 별도 판정 (§3-4) |
| Fig. 5 · `fig_5.png` | 정전류 조건에서 계산한 Li–SE 계면 \(j_{\rm int}\) | 패널별 색 척도 확인; (d)의 모서리 집중 (§3-5) |
| Fig. S1 · `fig_S1.png` | 두 공급 분말 SEM | regular/fine 구별; 사진만으로 정밀 PSD를 만들지 않음 |
| Fig. S2 · `fig_S2.png` | 여섯 조건의 감쇠 회색 단면 | 분할 전 대비와 장비 차이 점검 |
| Fig. S3 · `fig_S3.png` | 여섯 조건의 분할 입방체 | 표시용 체적과 통계 VOI 구분 |
| Fig. S4 · `fig_S4.png` | 창 크기별 평균·창 간 SD | 대표 체적 검사; 수치 격자 수렴과 구분 |
| Fig. S5 · `fig_S5.png` | 조건별 대표 대칭셀 전압·계단식 전류 | 영구 단락과 soft-short, 단일 셀과 반복 통계 구분 |
| Fig. S6 · `fig_S6.png` | 대칭셀 Nyquist | fine·저압의 높은 전체 임피던스; 벌크 전도도로 단정 금지 |
| Fig. S7 · `fig_S7.png` | 블록별 면내 \(\tau_x,\tau_y\) | 방향과 상위 꼬리 검사 |
| Fig. S8 · `fig_S8.png` | 계면 블록별 반응 불균일, 로그축 | 몇몇 블록이 큰 편차를 차지하는지 점검 |

## 6. Post-processing ★

1. **체적의 분모부터 명시**: 전체 VOI의 \(N_{\rm pore}/N_{\rm voxel}\), z별 단면 기공분율, 고정 \((x,y)\) 열의 기공분율과 전체값 차이, 국소 RVE의 기공분율을 별도 보관한다(p.2–4, Fig. 3–4). 평균 기공이 작아도 면·열·블록 중 어느 연산자를 쓰느냐에 따라 예외 위치가 달라진다. 구조인자의 부호 처리·절댓값 등 구현 세부는 [미확인].
2. **공극 개수와 공극부피를 바꾸지 않는다**: Fig. 1(f,g)의 세로축은 공극 개수 정규화 빈도. 작은 지름 쪽 높은 봉우리는 작은 공극의 *체적분율*이나 *시편 단위부피당 절대 개수*가 아니다. 붙은 공극 분리 규칙과 임계 회색값이 없으므로 분포 재현에는 추가 정보가 필요하다.
3. **통계 단위를 보존**: Table S1 = z방향 단면들 사이 SD; Fig. S4 = 별개 분석창 평균들 사이 SD; Fig. 4·Fig. S7 = 블록별 계산량의 변동; Fig. 2 = 조건별 셀 통계; Fig. S5 = 대표 한 셀. 이 산포들을 한 오차막대로 합치지 않는다.
4. **수송의 분모·경계 보존**: 유효전도 경로는 SE상, 공극은 절연. \(j_{\rm app}\)는 입력면 기준, \(j_{\rm int}\)는 계면의 국소 반응, CCD는 반복 셀의 실패 전류밀도다. Fig. 5 범례는 패널별, Fig. S8은 로그축. 지도와 CCD를 수치가 같은 물리량처럼 빼지 않는다.
5. **공간 좌표를 복원해 검사**: Fig. 4(a)의 블록 번호와 입력·반응면을 보관하고 면내 끝 블록·기울어진 시편 모서리가 극값을 만드는지 검사한다. 전체 VOI와 가장자리 제외 VOI의 결과를 나란히 두는 것은 **카드 제안**이며, 논문이 그 차이를 분리 측정했다는 뜻이 아니다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 문헌값 · 위치 · 조건 |
|---|---|
| 순수 SE의 성형 후 기공 | regular/fine **300 MPa**: XCT **15.4/7.6%**, 밀도법 **15 ± 2 / 10 ± 2%**, z SD **0.92/1.08%p** [인쇄 Table S1]; 압력 유지 중 기공률 아님 |
| 분해능과 창 | **0.92 µm**, 전체 **460 µm** 변, 계산 블록 **115 µm** 변 [인쇄 SI p.6, Fig. 4]; 미검출 미세기공 존재 가능 |
| 구조 → 열화 대조 | fine·100의 XCT 기공 **9.5%**, z SD **2.81%p** [인쇄 Table S1], CCD **약 0.40 mA/cm²** [판독 Fig. 2], 계산 국소 **2.4 mA/cm²** [인쇄 p.5]; 제조압·스택압·계산 전류 구분 |
| 어떤 모델 반쪽인가 | 직접 갖춘 것은 성형된 3D 기공과 고체상 수송·계면 반응. 입자 접촉망 DEM도 소성 유동 MPM도 아님. 힘 사슬·Heckel 기울기·입자 변형률·회복량 없음. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**랩 기준은 고정**: 순수 SE **300 MPa 기공률 10–13%**, LPSCl 진밀도 **1.64 g/cm³**([B], 원문 값 아님). 같은 압력에서 Lin의 XCT는 분말에 따라 기준 양쪽에 놓이고, 밀도법은 또 다르다(§7). 어느 쪽도 랩 기준의 정오 판정이 아니다. Lin은 진밀도 숫자를 주지 않아 그 분모가 같은지도 모른다.

| 이름 | 가져올 것 | 못 주는 것 · 비교 경계 |
|---|---|---|
| **단계 0** | 전역 기공률, 방향별 단면 SD, 국소 체적분포, 분석창 크기, 보이는 최소 기공을 결과 전에 정한다. 같은 성형압에 XCT와 질량법을 병기한 Table S1이 형식의 본이다. | 서로 다른 연산자의 값을 같은 목표값으로 쓰지 않는다. |
| **단계 4** | 순수 SE 성형 후 구조의 **결과 전 대조 항목**: 분말별 압력 순위, 특히 300 MPa에서의 측정법별 값(§7), 작은 창에서 산포가 커지는지(Fig. S4). | 느슨하게 부은 초기 상태, 하중 중 기공률, 측정 항복세기는 없다. 이 논문의 기공률로 모델 재료값을 맞추지 않는다. |
| **단계 7** | 계산 구조를 동일 해상도에서 복셀화한 뒤, 고체상 방향별 \(\tau\)·블록 분포·Li 계면 전류 집중을 별도로 견줄 수 있다. | 순수 SE–Li 계면 결과다. 복합 양극의 AM 피복이나 전자망 결과가 아니다. |
| **후보 D0** | DEM 접촉망 수송의 결과와 XCT 복셀 수송을 *서로 다른 경로 정의*로 비교하는 자리. 평균 기공만 맞고 국소 경로가 다른 경우를 찾을 수 있다. | 우리 DEM의 **18배 연화, \(E_{\rm eff}=1.35\) GPa, Heckel \(P_y=138\) MPa**([B])는 문헌값이 아니다. 유효 연화는 재배열·입계 미끄럼·미세파괴 등 빠진 입상 기전을 묶은 값이지 영률 측정값이 아니다. Lin에는 직접 견줄 접촉강성·Heckel 항복압이 없다. |
| **후보 M0 / 조건 R5** | 압력별 기공 끝점이 있어 균질 평균만 남기는 모델이 놓칠 국소 편차를 보일 수 있다. **모델별 한 개 값은 각자의 실험에만 맞추고** 이 문헌은 사전 지정한 외부 대조에 둔다. | Lin은 압밀모델을 맞추지 않았다. 서로 다른 시편의 성형 후 세 점으로 하중 중 Heckel 법칙을 검증하지 않는다. |
| **U6** | *간접*: 작은 조밀 충전 비교에서 계산 격자를 고정한 채 분석창 크기도 바꿔 창 간 산포를 별도 보고할 근거(Fig. S4). | Fig. S4는 영상 **대표 체적** 실험이지, 지름당 셀 수를 바꾼 MPM **해상도 수렴** 시험이 아니다. |
| **흐름 밖: 열화·수송 검증** | 전역 평균이 낮지만 국소 전류가 높은 fine·100을 반례로 쓴다. \(\tau\) 평균과 계면 전류 상위 꼬리를 함께 보고, CCD와 정성 대조한다. | 전류 집중은 계산, 낮은 CCD는 관측. 필라멘트 경로는 추론. |
| **직접 근거 없음** | **단계 1·2·3·5·6; 후보 A′-0·A·A′·B·C·C′; U0·U1·U2·U3·U4·U5; R1·R2·R3·R4·R6·R7.** | 3D 다물체 메모리, 접촉·분리, AM 하중·파괴, SE 입자별 경계·소성 형상, 탈압 계산 없음. 우리 MPM의 **\(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\)**([B])와 대조할 문헌 역학값도 없다. |

**분업**: DEM은 접촉망 수송·퍼콜레이션·충전(Furnas dip)·힘 사슬·파괴, MPM은 소성 형상·부피 보존 공극 채움·변형률·응력장, 공통은 기공·Heckel이다. 이 논문은 **공통 축 중 기공과, 구조에서 출발한 별도의 수송 계산**만 제공한다. 두 모델을 서로에 맞추지 않는다. 각각 실험에 맞춘 뒤 결과가 같으면 교차검증, 다르면 어떤 국소 구조량에서 차이가 나는지 모델 한계를 정량화한다.

## 9. 적용 인사이트

1. **같은 평균을 통과 조건 하나로 삼지 않는다.** 단계 0·7에서 전체 기공률과 함께 동일 실공간 크기의 블록별 기공률·\(\tau_x,\tau_y,\tau_z\) 분포를 저장한다. fine·100에서는 전체 **9.5%**인데 끝 블록은 **약 25%**다 [인쇄 Table S1; 판독 Fig. 4(e)]. 평균만 보관한 뒤에는 이 차이를 복원할 수 없다.
2. **창 크기와 모서리를 따로 시험한다.** 대표성을 보려는 큰 창과 불균일을 보려는 작은 창의 목적을 나눈다. 끝 블록 포함/제외 민감도를 보고한다. Fig. 3(a)의 상단 급상승을 *전부* 수송 기전으로도, *전부* 인공물로도 단정하지 않는다.
3. **기공망과 이온 경로의 상을 뒤집지 않는다.** 단계 7에서 공극 연결성 지표와 **SE상** 수송 지표를 별도로 계산한다. 절연 공극은 이온을 운반하지 않아도 고체상 통로를 좁혀 전극면 전류를 집중시킬 수 있다(SI 식 (2)–(9), Fig. 5).
4. **전기화학 대조 단위를 사전에 고정한다.** 제조압·스택압·반주기 면적용량, CCD 판정(영구/soft-short), 셀별 값·반복 통계, 계산 국소 전류를 분리한다. Fig. 2와 Fig. S5의 숫자가 달라도 같은 종류의 오차가 아니다.

## 10. 인용 가능 문장

아래는 **원문 영어**다. 수치 문장의 수치도 해당 위치의 [인쇄] 값이다.

| 성격 | 원문 · 위치 |
|---|---|
| 연구 범위 | “Herein, we combine modeling, synchrotron imaging, and electrochemical experiments to systematically understand how densification and processing of solid electrolytes influence filament formation.” (p.1; 영상 장비의 예외는 SI p.6) |
| 초록의 강한 주장 | “The work reveals that the density of pores is not correlated with failure.” (p.1; 카드에서는 *전체 기공률 단독으로 설명 불가*로 한정) |
| 저자의 해석 | “Instead, the periodicity, size, and arrangement of pores is a driver for failure in amorphous solid electrolytes absent of grain boundaries.” (p.1) |
| 저자 해석의 연결고리 | “The microstructure and degree of heterogeneity influences ion-transport pathways and the subsequent nonuniformity in current distribution at the electrode-solid electrolyte interfaces.” (p.2) |
| 분할·검출 한계 | “However, the spatial resolution (0.92 μm in our case) possibly limits the detection and quantification of very small pores, and segmentation based on grayscale attenuation contrast may post ambiguity at some ‘gray’ voxels.” (p.2) |
| 정규화 | “However, it should be noted that the frequency is normalized to the total number of pores identified.” (p.2) |
| 분말별 관측 | “Generally, the solid electrolyte samples pressed from regular particles show porosities from 13.9 to 17.9%, while porosities from fine particles are from 6.1 to 9.5%.” (p.2) |
| CCD 사용 한계 | “Critical current density tests are often used to explore the power performance of the cell but can be highly misleading when used exclusively to understand the power performance and attainable currents.” (p.3) |
| 같은 압력에서의 반례 | “Similar critical current densities are observed for solid electrolytes with vastly different densities.” (p.3) |
| 반복 | “To get reliable critical current density statistics, for each particle size and pressure combination, we have assembled three cells and run the exact same testing.” (p.3) |
| 방향 정의 | “The z-direction of the solid electrolyte represents the driving force direction of densification (e.g., compression).” (p.3) |
| 구조인자 정의 | “The structure factor evaluates the difference of the local porosity at a specific (x,y) position along the whole z-axis compared to the overall porosity throughout the sample, and a number closer to zero corresponds to a more uniform solid electrolyte in the (x,y) plane.” (p.3) |
| 계산–관측 구분 | “This is possibly connected to its anomalous electrochemical behavior, which will be further discussed in the following section.” (p.4, fine·100의 굴곡도 편차) |
| 공극–전류 해석 | “However, the presence of pores and the relative distribution of SE particles affects the electric potential distribution, thus increasing the magnitude of current at the anode−SE interface.” (p.5) |
| 이상화 기준 | “Hypothetically, a 100% dense SE with a smooth surface would result in a mean reaction current of 1.07 mA/cm² at the anode−SE interface proportional to its initial interfacial contact.” (p.5) |
| 접촉 손실 **해석** | “The presence of high reaction currents and heterogeneity implies uneven loss of interfacial contact during stripping and subsequent plating, resulting in unexpected drop of critical current densities.” (p.6; 직접 관측이 아니라 *implies*) |
| 결론의 한정어 | “Our work reveals that solid electrolyte failure via filament propagation is not tied uniquely to the absolute density of pores in a solid electrolyte.” (p.6) |
| 선행연구와 경계 | “Prior work has shown how lithium filaments tend to grow through connected pores or grain boundaries.” (p.6) |
| 영상 처리 | “The reconstructed gray-scale images were segmented, visualized, and analyzed with Thermo Scientific Avizo software.” (SI p.6) |
| 면적 변화 | “Upon pressing, the Li foils consistently expanded to 9 mm in diameter.” (SI p.7) |
| 전도상 | “Hence the pores in the SE are set to zero diffusivity for ions.” (SI p.8) |
| 창의 통계 | “The average and standard deviation for each point is summarized from 3 different subvolumes.” (Fig. S4 캡션, SI p.4) |

**카드용 재서술**: “Lin 등은 성형 LPSCl에서 분말 등급별로는 성형압 증가와 함께 CCD가 높아지지만, 두 등급의 기공률을 하나의 축에 놓으면 CCD가 단조롭게 정렬되지 않음을 보였다. 영상 기반 수송 계산은 국소 기공 편차에 따른 계면 전류 집중을 그 이유로 제시한다.” (p.2–6, Fig. 2–5; 관측과 설명을 분리한 문장)

## 11. 주의/한계

- **원문 내부 불일치 — 확산 경계와 플럭스**: SI p.7 산문은 \(C(0)=0,\ C(L_z)=0\)라고 인쇄했는데 SI p.8 식 (4)는 \([C(L_z)-C(L_0)]/L_z=1/L_z\)를 쓴다. [카드 산술] 산문대로면 \(\Delta C=0-0=0\), 측면 무유속·무소스 문제의 유도 순유속도 0이어서 식 (4)로 유한 \(\tau_z\)를 복원할 수 없다. 식 (4)는 **단위 농도차**를 요구하지만 실제 코드에서 어느 면에 어떤 값을 넣었는지는 미확인. 산문은 \(z=L_z\) 유출을 말하고 식 (3)은 \(z=0\)에서 단면 적분한다. 정상상태에서는 부호 convention에 따라 양쪽 유량이 대응할 수 있으나, 식 (3)의 적분 유량과 식 (4)의 유속밀도를 잇는 단면적 정규화도 명시적이지 않다. SI p.9 측면 표기 `X = Ly` 역시 p.7의 `X = Lx`와 다르다(이 계산은 정육면체).
- **원문 내부 불일치 — 그림 상호참조**: p.3의 창 크기 통계는 “Figure S3”라 적었지만 통계는 **Fig. S4**, S3는 3D 렌더링이다. p.5가 fine·100 MPa의 **2.4 mA/cm²** 설명에서 가리킨 “Figure 5(e)”는 **Fig. 5(d)**가 맞다. (e)는 fine·300 MPa, 범례 상한 **1.5 mA/cm²** [인쇄 Fig. 5].
- **원문 내부 불일치 — 촬영·방향**: 본문은 synchrotron imaging으로 묶지만 fine는 SI p.6상 benchtop이다. p.3은 z를 압축축이라 한 뒤 xy에도 “i.e., compression direction”이라 썼다. Fig. 3–4의 기하에 따라 **z = 두께·압축·통과 방향, xy = 면내**로 읽는다.
- **원문 내부 불일치 — 정량을 과도하게 요약한 문장**: p.3은 300·500 MPa에서 양 분말의 CCD가 **“exceeds 1 mA/cm²”**라 썼으나 regular·300은 Fig. 2 중심 **≈1.00** [판독], Fig. S5(b) 대표값 **1.0** [인쇄]. ‘약 1 이상’이 적절하다. SI p.7은 단락을 볼 때까지 전류를 올린다고 서술하지만 Fig. S5는 개시 뒤의 계단도 표시한다. 마지막 인가전류로 CCD를 정하지 않는다.
- **원문 내부 대조 — 평균과 극값**: p.5는 fine·100의 면내·통과 방향 굴곡도가 모든 압력의 regular를 넘는다고 썼다. Fig. S7의 *일부 면내 봉우리*에는 맞지만, 본문 평균 범위 **fine 1.05–1.13 < regular 1.17–1.30**이고 Fig. 4(f)의 fine·100 \(\tau_z\) 끝 봉우리 **≈1.26**도 Fig. 4(c)의 regular 봉우리 **≈1.4**보다 작다 [인쇄 p.3; 판독 p.4]. 지지되는 결론은 **fine·100의 블록 간 편차**이지 전 방향 절대값의 일괄 역전이 아니다.
- **원문 내부 대조 — “fairly uniform”의 범위**: p.3의 fine 두께 방향 균일성은 내부 단면들에 대체로 맞지만, Table S1에서 fine·100의 `SD_z`는 여섯 조건 중 최대다. “Large deviations observed at the interface for the fine powders (e.g., 400 μm) are likely an artificact of a tilted sample in the X-ray beam” (p.3). 기울기 보정 전후 수치는 없어 극단 블록 전부를 실제 공극 효과로 확정할 수 없다.
- **두 기공 측정법은 가환하지 않는다**: 예컨대 regular·500에서 [카드 산술] **13.9 − 11 = +2.9%p**, fine·300에서 **7.6 − 10 = −2.4%p**(XCT − 밀도법 중심, Table S1). 차이의 부호도 일정하지 않다. p.2의 “agree”를 방법 간 동일성으로 쓰지 않는다. Fig. 1의 압력 따른 작은 기공 “density” 변화도 **개수 정규화 분포**만으로 절대 개수 증가를 입증하지 않는다.
- **기전의 한계**: “periodicity”는 저자 해석 용어다. 특정 반복거리, 연결성의 임계확률, 파괴역학 모수는 보고하지 않았다. p.2–3의 **상대밀도 >95%** 문장은 Diallo 등 ref. (16)의 결과이지 이 논문의 새 임계값이 아니다. 균열·필라멘트가 동일 시편의 같은 고전류 블록으로 진행했다는 관측도 없다. 다른 SE, 결정립계가 있는 전해질, 복합 양극으로의 일반화는 별도 검증 사항이다.

## 12. 참고문헌 — 우리가 더 볼 것

아래는 원 논문의 참고문헌 표기다(목록에 없는 DOI는 보충하지 않음).

- **(10)** Garner, S.; Strong, J.; Zavaliangos, A. Study of the die compaction of powders to high relative densities using the discrete element method. *Powder technology* **2018**, *330*, 357–370. — 조밀 압밀 DEM의 범위·보정은 이 원문에서 확인할 일; Lin의 DEM 결과가 아님.
- **(11)** Kodama, M.; Ohashi, A.; Hirai, S. In situ X-ray computational tomography measurement of single particle behavior of sulfide solid electrolyte under high-pressure compression. *Journal of Power Sources Advances* **2020**, *4*, No. 100019. — 하중 중 단입자 관측과 Lin의 성형 후 영상을 구분할 원문.
- **(16)** Diallo, M. S.; Shi, T.; Zhang, Y.; Peng, X.; Shozib, I.; Wang, Y.; Miara, L. J.; Scott, M. C.; Tu, Q. H.; Ceder, G. Effect of solid-electrolyte pellet density on failure of solid-state batteries. *Nat. Commun.* **2024**, *15*, 858. — 밀도 문턱·기공 연결성에 대한 p.2–3의 선행 근거.
- **(24)** Singh, D. K.; Henss, A.; Mogwitz, B.; Gautam, A.; Horn, J.; Krauskopf, T.; Burkhardt, S.; Sann, J.; Richter, F. H.; Janek, J. Li6PS5Cl microstructure and influence on dendrite growth in solid-state batteries with lithium metal anode. *Cell Reports Physical Science* **2022**, *3*, 101043. — p.2의 상대밀도 비교와 같은 조성의 열화 관측.
- **(27)** Fuchs, T.; Haslam, C. G.; Richter, F. H.; Sakamoto, J.; Janek, J. Evaluating the use of critical current density tests of symmetric lithium transference cells with solid electrolytes. *Adv. Energy Mater.* **2023**, *13*, No. 2302383. — CCD를 달성 가능 출력/고유 파괴강도로 읽는 문제.

## 13. [미확인] 목록

- 밀도법 진밀도 수치·출처, 최종 펠릿 치수·충전 높이, 치수 측정 시 하중·시각, 밀도법 `±`의 정의. XCT용 금형 **지름**과 셀 **스테인리스 플런저**는 있지만 금형 벽 재료·마찰·윤활, 가압 속도·탈압 속도, 스프링백, 시험 온도 수치는 없다. 롤·벽 마찰 시편을 쓴 공정이 아니다.
- 영상의 회색값 임계치, 미세 연결 공극 분리 기준, 시편 기울기 보정 후 결과, 전체 구조인자 코드, 공극 간격의 정량 주기와 관통 연결률. `amorphous` 표기에 대응하는 독립 결정성 측정.
- 셀별 CCD 원자료 전부·Fig. 2 막대 통계 정의·soft-short 전압 판정 기준·전류밀도 환산에 실제 쓴 면적. EIS 등가회로·벌크/계면 저항 분리.
- 확산 양단 실제 코드 경계값, 단면적 정규화, BV의 \(i_0,\alpha_a,\alpha_c,T\) 수치·접촉 마스크 생성법·국소 전류 편차 집계식, 계산 공차·시간·병렬비용. 성형/파괴 DEM·MPM 보정값·입자별 응력·균열 성장·하중 제거 계산은 없다.

## 🔗 관련 카드

- [`thompson2026_high_pressure_densification_lps_lpscl_xrd_tomography`](thompson2026_high_pressure_densification_lps_lpscl_xrd_tomography.md) — [F] b08 L225가 서지와 “공극 ↔ 파괴” 연결의 출처. 이제 인용할 때는 **성형 후 기공–CCD 관측 / 전류 집중 계산 / 파괴 기전 해석**을 나눈다.
- [`lei2026_se_particle_size_effects_review`](lei2026_se_particle_size_effects_review.md) — [F] b10 L279·L244는 Thompson을 거친 안내. 제공된 후보 행에서 확인되는 2차 수치 충돌은 없다. Lei의 당시 카드 부재 메모, 같은 제1저자·연도의 별개 카드 여부 및 DOI 중복은 **정본 확인 못 함 (API)**. [F]의 메인 세션 DOI grep 0건과 `2387` 인용 검색 메모만 전달받았다.
- [`kasemchainan2019_critical_stripping_current_dendrite_on_plating`](kasemchainan2019_critical_stripping_current_dendrite_on_plating.md) — 이 논문 ref (30): 박리 쪽 높은 국소 유속 → voiding · 접촉면 감소의 근거 (p.2) · Li₆PS₅Cl 대칭셀 CCD 해석의 선행 [메인 세션 연결 2026-11-30]
- [`wang2020_lithium_free_insitu_plating_llzo`](wang2020_lithium_free_insitu_plating_llzo.md) — 이 논문 ref (3): 고율 · 장수명 SSB 제조 과제의 배경 (p.1 · 서론 인용만) [메인 세션 연결 2026-11-30]
- [`sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free`](sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free.md) — 이 논문 SI ref 3: 계면 Butler–Volmer 계산의 무유속 경계조건 출처 (SI p.9) [메인 세션 연결 2026-11-30]
- [`doux2020_pressure_effects_sulfide_se_jmca`](doux2020_pressure_effects_sulfide_se_jmca.md) — 같은 재료 축: NEI 순수 Li₆PS₅Cl 펠릿의 성형압 50–370 MPa ↔ 상대밀도 · 이온전도도 (이 논문의 100–500 MPa 성형 후 기공과 대조) [메인 세션 연결 2026-11-30]
- [`korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens`](korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens.md) — 같은 재료 · 방법 축: 순수 NEI Li₆PS₅Cl 을 누른 채 in situ μ-CT + EIS (이 논문은 성형 후 영상) [메인 세션 연결 2026-11-30]
- [`cho2026_pore_network_homogeneity_powder_compacted_se_separator`](cho2026_pore_network_homogeneity_powder_compacted_se_separator.md) — 같은 질문 축: 분말 압축 황화물 SE 분리막에서 더 치밀해도 공극이 뭉쳐 남는 사례 (평균 기공 ≠ 국소 공극 배치) [메인 세션 연결 2026-11-30]
- [`kodama2020_high_pressure_insitu_xct_sulfide_se_voxel_simulation`](kodama2020_high_pressure_insitu_xct_sulfide_se_voxel_simulation.md) — 같은 그룹의 하중 중 황화물 SE XCT · 복셀 σ_ion (J. Power Sources 462, 228160) — ref (11) (J. Power Sources Advances 4, 100019) 과는 다른 논문 · ref (11) 카드 있음 `kodama2020_single_particle_sulfide_se_insitu_xct_contact_ratio_sphericity` [메인 세션 연결 2026-11-30]

<!-- 끝 보고
slug lin2024_solid_electrolyte_pore_arrangement_filament_failure · 카드 약 290줄 · 크롭 첨부로 본 13 / 안 본 1(표는 SI 글) · 손/재크롭 없음
INDEX_DEM 절 제안: 순수 황화물 SE 성형 후 기공·영상 수송·열화 실험 대조 (압밀 DEM 아님)
서지: queue 제목 nz4c00744 1..7·저자 공란 → 첫 쪽 Nonintuitive Role of Solid Electrolyte Porosity on Failure·Lin Lin 외 6인; 후보 표 축약 서지는 일치
핵심: fine·100 MPa XCT 9.5%, SD_z 2.81%p(Table S1); 계산 국소 j_int 2.4 mA/cm²(p.5)
카드 문제: 2차 수치 오류 확인 없음; 원문 SI 확산 경계·Fig. S3/S4·Fig. 5(d/e)·촬영 장비·굴곡도/CCD 서술 주의(§11)
남은 [미확인]: 밀도 기준 진밀도·탈압 회복·확산 경계 실제 코드
못 한 것: 정본 중복/동명 카드 확인·파일/크롭/INDEX/비교 문서 편집·커밋/push (API)
comparison_vs_ours_DEM: 300 MPa regular/fine의 XCT와 질량법을 분리하여 성형 후 외부 대조; 국소 기공·굴곡도 꼬리를 별도 비교
남의 카드에 넣을 줄: [Lin 2024 — 성형 후 LPSCl 기공 분포·CCD·계산 계면 전류](lin2024_solid_electrolyte_pore_arrangement_filament_failure.md) (Thompson·Lei)
의도 대조: 채움 (파괴는 대칭셀 실패 개시, 필라멘트 경로 직접 관측 아님)
-->
