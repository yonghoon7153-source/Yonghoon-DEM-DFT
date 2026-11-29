<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `klingele2015_fib_sem_tomography_artifacts_transport_parameters`
본 카드 (꼴) = [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. 대상 = 후보 표 N-123, 정독 188.
쪽 표기 = PDF p.1–8 ↔ Journal of Power Sources 인쇄 pp.852–859 (인쇄 쪽 = 851 + PDF 쪽). 이하 p.는 PDF 쪽. SI 없음.
[인쇄] = 본문·표·캡션·그림 안 글자에 적힌 값. [판독] = 첨부 크롭의 점 중심을 인접 축 눈금 사이에서 눈으로 보간한 근삿값(눈금·판독 폭은 §3). [카드 산술] = 출처 값으로 계산, 식 병기. [카드 판정]·[제안] = 논문 결과와 구별할 해석·활용. [미확인] = 받은 논문 전체에 기재 없음. 저장소 확인 불가는 이 표지 대신 ‘정본 확인 못 함 (API)’으로 적음.
첨부로 본 크롭 = fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png. 안 본 크롭 = tab_1.png (Table 1의 수치는 p.7 PDF 표 글 층으로 읽음). 손 크롭·다시 자른 것 없음(크롭은 실행기 몫). -->

# 고체 체적분율이 그대로여도 복셀 전도도는 틀릴 수 있다 — 구형 다공체의 FIB-SEM 절편 간격이 만드는 가짜 방향성, 가상 촉매층에서 절편 법선 전도도 +51%, 등방 해상도로 되짚는 보정의 조건과 한계 — Klingele · Journal of Power Sources · 2015

> slug `klingele2015_fib_sem_tomography_artifacts_transport_parameters` · DOI `10.1016/j.jpowsour.2014.11.053` · type `3D 가상 기준 구조와 수치 절편 실험 · 이진 복셀 전도/확산/형태 계산 · 기존 PEMFC 촉매층 FIB-SEMt 자료에 보정 적용 (DEM·MPM 아님)` · PDF `cdd23c7f-123._Quantification_of_artifacts_in_scanning_electron_microscopy_tomography_Improving_the_reliability_of_calculated_transport_parameters_in_energy_applications_such_as_fuel_cell_and_battery_electr.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Quantification of artifacts in scanning electron microscopy tomography: Improving the reliability of calculated transport parameters in energy applications such as fuel cell and battery electrodes
> **저자 · 소속**: Matthias Klingeleᵃ,* · Roland Zengerleᵃ,ᵇ · Simon Thieleᵃ,ᶜ — ᵃ Laboratory for MEMS Applications, IMTEK Department of Microsystems Engineering, University of Freiburg, Georges-Koehler-Allee 103, 79110 Freiburg, Germany; ᵇ BIOSS – Centre for Biological Signalling Studies, University Freiburg, 79104 Freiburg, Germany; ᶜ FIT, University of Freiburg, Stefan-Meier-Straße 21, 79104 Freiburg, Germany. *Journal of Power Sources* **275** (2015) 852–859 · DOI `10.1016/j.jpowsour.2014.11.053` [인쇄 p.1].
> **이웃 카드 (링크만)**: [`park2019_electrode_design_methodology_assb_3d`](park2019_electrode_design_methodology_assb_3d.md)
> **절대값 전이**: 안 된다 — 무작위 구로 만든 고체/기공 이진 구조의 벌크값 대비 전도도·확산도와 특정 절편 연산의 편향이다. 압밀된 LPSCl–NCM의 이온/전자 전도도, 계면저항, 입자 접촉 법칙 또는 보편 오차율은 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**단계 7에서 영상과 계산의 전도도를 견주려면, 같은 구조에서 절편 법선의 표본 간격만 바꾸어 방향별 전도도를 다시 풀어야 한다.** 고체량과 연결된 고체의 양이 비슷하게 남아도, 사이 절편에서 사라지거나 복제된 가느다란 전도 경로 때문에 전도도와 그 방향 차이는 크게 달라질 수 있다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 어떤 오차를 분리했나? | 고체 전체가 연결된 기준 구조에서 매 n번째 단면만 남기고 그 단면으로 사이를 채운다. 같은 수송 계산을 전후에 시행하므로 차이의 원인은 여기서는 **절편 간격**이다. 입력 영상의 정렬·분할·열손상을 동시에 바꾼 결과가 아니다. | [인쇄] p.2–3 §2, Fig. 1–2 |
| 체적분율이 맞으면 전도도도 맞나? | SVF(solid volume fraction)는 대체로 유지되고 새로 고립된 고체는 최악에도 **전체 부피의 3% 미만**이었다. 그럼에도 모사 촉매층(입경 60 nm, SVF 40%, 절편 15 nm)에서 **σ_z 약 +51%, σ_x 약 +26%**, Laplace 확산도 z 성분 약 −4%, Knudsen 확산도 약 −14%였다. | [인쇄] p.1 초록, p.3 §3.1, p.5–6 §3.2–3.3, p.8 §5; Fig. 3–5 |
| 보정할 수 있는가? | 같은 영상의 원래 간격·두 배·세 배 간격에서 σ를 각각 구해 이차식으로 맞추고, z 해상도가 면내 해상도와 같은 지점으로 되짚는다. σ의 시작 조건 \(d_c/d_s\le1/3\); 가상 기준값 대비 **평균 편차** \(q_z=1.6\%, q_x=1.2\%\). | [인쇄] p.6 Fig. 7a, p.7 §4.2–4.3, Table 1 |
| 실제 영상에서 입증된 것은? | 기존 촉매층 자료(입경 65 nm, 절편 13.6 nm, 비 0.21)에서도 재조대화에 따른 방향별 추세가 나타났다. 다만 실제 미절단 참값을 잰 실험은 아니다. 절편 간격 불확도 1 nm를 고려한 사례의 최대 전도도 오차 추정은 z 18%, x 6%로 모사 예보다 작았다. | [인쇄] p.7–8 §4.4, Fig. 7b |

⛔ **한정어**: 여기서 z는 **SEM 단면에 수직인 절편 누적 방향**이지 프레스 축으로 정의된 방향이 아니다. “등방으로 보정”한다는 말도 **해상도**를 같게 한다는 뜻이지, 재료의 \(\sigma_x=\sigma_z\)를 강제한다는 뜻이 아니다.

## 0-1. ★ 고른 의도 대조

후보 표 N-123 의도: “측정 · 수송 (배치 표기 f · m) — 영상 기반 구조에서 계산한 수송 매개변수의 인공물 · 오차 정량 → 단계 7 복셀 σ 의 영상 · 격자 오차 추정 근거 후보.” 가리킨 곳 = b35 · `park2019_electrode_design_methodology_assb_3d` · L469.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| 영상 기반 구조에서 계산한 수송 매개변수의 인공물·오차 정량 | **채움** | 기준 12개에 절편 간격을 각각 15가지로 바꿔 비교. 60 nm·40% SVF·15 nm 예에서 \(\sigma_z\) +51%인 데 비해 \(D_{L,z}\) −4%. 구형 고체/기공의 3D 수치 실험. 가압·탈압 상태, 압력, 진밀도 기준이 없고 SVF는 **체적** 기준이다. 온도를 바꾼 시험도 아니다. [인쇄 p.1, p.3 §2, p.5–6, p.8] |
| 단계 7 복셀 σ의 **영상 오차** 추정 근거 | **채움 — 방법 근거** | 방향을 보존해 절편 간격/입경을 기록하고 원본 및 재조대화본의 σ를 따로 계산하는 선례. 구형계에 한해 \([0,1]\) 이차 적합, 실험 비 \(\le1/3\)이라는 명시적 가능 범위가 있다. [인쇄 p.6 Fig. 7, p.7 Table 1] |
| 단계 7 복셀 σ의 **격자 오차** 추정 근거 | **일부** | 표본을 덜 취해 **다른 형상**을 만든 데 따른 해상도 편향이다. 같은 연속 형상에서 방정식 풀이 격자만 세분한 오차, MPM 지름당 셀 수, 접촉망→복셀 변환의 보편 오차는 주지 않는다. 질문 f에는 오차 시험 설계만 간접 해당, m에는 직접 해당. [인쇄 p.2–3 §2, p.7 §4.3; 카드 판정] |
| 가리킨 카드의 2차 인용 대조 | **서지만 대조 가능** | 받은 N-123 행의 저자·제목·저널·권·쪽·해는 p.1과 일치. 행에는 DOI가 없고 원문에는 있다. L469의 실제 문장이나 2차 수치는 제공되지 않아 숫자의 일치 여부는 **정본 확인 못 함 (API)**. |

## 1. 한 줄 요약

“무엇이 얼마나 남았나”(SVF·고립 고체)와 “어느 방향으로 얼마나 잘 통하나”(σ·D)는 서로 다른 해상도 시험이다. 이 논문은 **같은 기준 구조 → 절편 누락·복제 → 같은 물성 풀이**로 그 차이를 정량화하고, 참값이 없는 영상에는 제한된 범위에서 **재조대화 후 역추정**하는 절차를 제시한다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Matthias Klingele · Roland Zengerle · Simon Thiele | *Journal of Power Sources* 275 (2015) 852–859 | `10.1016/j.jpowsour.2014.11.053` | 구형 탄소계 나노다공체를 본뜬 가상 구조; 기존 polymer electrolyte membrane fuel cell catalyst layer(PEMFC CL) 자료로 적용 시연. 배터리 carbon binder domain(CBD), 슈퍼커패시터 전극은 적용 대상으로 언급 | FIB-SEM tomography(FIB-SEMt) 절편 오차의 3D 수치 실험 및 보정법; 새 배터리 시편의 가압 시험 아님 |

[인쇄 p.1, p.2–3 §2, p.7 §4.4] 접수 2014-07-22 · 수정본 2014-09-16 · 승인 2014-11-11 · 온라인 2014-11-14 · 권 연도 **2015**. 키워드: FIB-SEM tomography · Transport parameters · PEM fuel cells · Batteries.

## 3. 핵심 수치

### 3-1. 비교 기준과 양의 정의

| 항목 | 값과 정의 | 근거 |
|---|---|---|
| 가상 기준 | \(300^3\) voxel의 무작위 구 구조, 고체 연결 100% 강제. 고체 입자 지름 \(d_s=10,20,30\) voxel, SVF 40, 50, 60, 70%. 이 범위보다 낮은 SVF에서는 저자 생성법으로 완전 연결과 대표 부피를 함께 확보하기 어렵고, 상한은 관심 에너지 소재 범위로 선택했다. | [인쇄] p.2–3 §2 |
| 계산 규모 | 기준 12개, 기준에서 \(d_c=1\) voxel edge length. 조대화 \(d_c=3,5,\ldots,31\) voxel(증분 2) 각 15개. 기준까지 포함한 192개 구조. \(12\times15=180\)개 조대화본, \(300^3=27{,}000{,}000\) voxel/기준. | [인쇄] p.3 §2, p.5 §3.2, p.6 §3.4(192); [카드 산술] p.3 입력 |
| 제어변수 | \(r=d_c/d_s\). 같은 SVF와 방향에서 σ를 \(d_c\) 대신 \(r\)에 그리면 서로 다른 입경 계열이 대체로 겹친다. 실제 시험 조합의 조대화 비는 \(3/30=0.10\)에서 \(31/10=3.10\)까지. Fig. 4b–6의 표시 범위는 \(r=2\)까지여서 작은 구 계열의 전 구간을 보여주지는 않는다. | [인쇄] p.3, p.5 §3.2, Fig. 4–6 축; [카드 산술] 양 끝의 비 |
| 실척 예 | voxel 변 2 nm를 부여하면 30 voxel 구가 60 nm; 절편 14 nm로 모사하는 예. 이는 초록의 15 nm 대표 비교와 구별한다. | [인쇄] p.3 §2, p.1 초록 |
| σ·D | 고체의 \(\sigma^\mathrm{eff}/\sigma^0\), 기공의 \(D_L^\mathrm{eff}/D_L^0,\ D_{Kn}^\mathrm{eff}/D_{Kn}^0\). 각각 해당 벌크값에 대한 **무차원 분율**. x(면내)와 z(법선)를 계산. | [인쇄] p.3 §3, p.4 Fig. 4–5 |
| 연결·형태 | 떨어진 고체의 부피 / **고체 부피가 아니라 전체 부피**. 주 계산에서는 그 고체를 제거. mgs(mean grain size)와 mps(mean pore size)는 granulometry 평균, 길이 단위는 voxel edge length. | [인쇄] p.3 §3.1, p.4 Fig. 3, p.5 Fig. 6, p.6 §3.4 |

### 3-2. 대표 조건에서의 오차 — 모사와 실제 자료를 나눠 읽기

아래 백분율은 축에서 재지 않고 저자의 본문 값을 옮겼다. \(\sigma\) 두 방향은 이 절편 범위에서 **과대**, 확산도는 이 예에서 **과소**다. 비교 기준은 같은 가상 구조의 미조대화 값이다.

| 모사 절편 \(d_c\) | \(\sigma_z\) 오차 | \(\sigma_x\) 오차 | 저자 보고 x–z 차이¹ | Laplace \(D_z\) 오차 | Knudsen D 오차² |
|---|---:|---:|---:|---:|---:|
| 10 nm | +25% | +13% | 약 13% | −2% | −7% |
| 15 nm | +51% | +26% | 약 25% | −4% | −14% |
| 20 nm | +61% | +33% | 약 28% | −6% | −17% |

[인쇄 p.5 §3.2, p.6 §3.3, p.8 §5] ¹ 저자의 등방 기준 전도도 대비 차이. ² p.6은 직전 z방향 Laplace 예에 이어 Knudsen의 오차열을 주되 그 문장에서 방향을 다시 명시하지 않는다. 초록·결론의 대표점은 **60 nm, 40% SVF, 15 nm**, 즉 \(r=15/60=0.25\) [카드 산술 p.1]. **+51%는 전 조사 범위의 최댓값이 아니다**. 이 표만으로도 더 넓은 간격에서 +61%다.

**실제 영상 적용은 별개다.** 전작 [5]의 CL은 \(d_s=65\) nm, \(d_c=13.6\) nm, SVF 42% [인쇄 p.5 §3.2]; \(r=0.21\) [인쇄 p.7 §4.4]. 이 자료의 보정과 간격 불확도 분석에서 z 최대 18%, x 최대 6%를 얻었다 [인쇄 p.8 §4.4]. 저자는 “In this example, the overall errors caused by the FIB cutting distance are smaller than predicted by the study.”라고 한다(p.8). 실제 CL과 확률 생성 구조 사이의 형태 차이는 **가능한 설명**이지, 각각의 참 전도도를 측정해서 분리한 원인이 아니다.

### 3-3. 크롭 판독 — 고체량과 전도도를 분리하는 증거

아래 **[판독]**은 각 패널의 기호 중심을 가장 가까운 두 눈금 사이에서 선형 보간한 값이다. ±는 눈금 대비 기호 크기·겹침을 고려한 **읽기 폭**이지 실험 오차·표준편차가 아니다. Fig. 3–6에서 농담은 SVF(짙을수록 큼), 기호 크기는 \(d_s\)(클수록 큰 구), 방향성 그래프에서 ●는 z, ○는 x [인쇄 p.3 §2 및 각 범례]. 겹친 점은 개별 시드를 구별하지 않고 계열의 폭으로 적는다.

| 패널 · 축 눈금 [인쇄] | 특징점 [판독] | 관측이 뜻하는 것 |
|---|---|---|
| Fig. 3a, p.4 · \(d_c\) 10 voxel 간격, 세로 고립 고체 0.5%p 간격 | 낮은 SVF의 상단 계열은 \(d_c\approx11\)에서 약 0.8%, 21에서 약 1.6%, 31에서 약 2.5%(2.5–3 사이). 우단에는 약 2.2%, 1.6%인 점도 있고 가장 짙은 계열은 거의 0선에 남는다. 가로 ±1 voxel, 세로 ±0.1%p. | 가장 큰 점만 보고 모든 시료가 고립됐다고 읽으면 안 된다. 제거 전후 재계산에서 저자는 유의한 차이를 보지 못했다(p.3 §3.1). |
| Fig. 3b, p.4 · 가로 10 voxel, 세로 SVF 5%p 간격 | 기준 40/50/60/70% [인쇄] 각각 거의 수평 띠. \(d_c\approx20\)에서도 약 40/50/60/70%, 우단 \(d_c\approx31\)의 낮은 쪽 점은 약 38.5–39/49/59/69%(각각 인접한 35–40/45–50/55–60/65–70 사이). 세로 ±0.5%p. | 고체 체적 변화는 작다. 아래 Fig. 4의 방향 분리는 이 표만 보아서는 보이지 않는다. |
| Fig. 4a, p.4 · 가로 10 voxel, 세로 \(\sigma^\mathrm{eff}/\sigma^0\) 0.1 간격 | 시작에서 70/60/50/40% SVF 띠는 약 0.40–0.42/0.26/0.14–0.15/0.07. 70%의 작은 구 ●는 \(d_c\approx11\)에서 약 0.57, \(d_c\approx31\)에서 약 0.64(0.6–0.7 사이); 같은 우단의 큰 구 ●는 약 0.57. 낮은 SVF의 일부 ○는 우단에서 약 0.03까지 내려간다. 세로 ±0.01, 가로 ±1 voxel. | 같은 절편 두께라도 입경과 방향이 다르면 오차가 다르다. |
| Fig. 4b, p.4 · 가로 \(r\) 0.5, 세로 0.1 간격 | 70% ●는 \(r\approx0.5/1/1.9\)에서 약 0.54/0.58/0.62; 같은 ○는 약 0.43/0.41/0.33. 40% ○는 \(r\approx0.5\)에서 약 0.10 부근, \(r\approx1.9\)에서 약 0.04(0–0.1 사이); 우단의 40% ●는 약 0.19. 가로 ±0.04, 세로 ±0.01. | \(r\)로 바꾸면 같은 SVF·방향의 세 크기 계열이 모이지만, z와 x는 모이지 않는다. x는 \(r\simeq0.5\) 부근에서 최대, z는 계속 올라간다 [인쇄 p.5]. |

**관측과 해석**: Fig. 2(p.3)는 SVF 40%, \(d_s=30\) voxel인 **지정 예**이지 모든 시료의 평균 사진이 아니다. \(d_c=3,7,11,19,31\) voxel [인쇄 Fig. 2b–f] 순서로, 위 타원의 작은 검은 단면이 각져 보이다 마지막에는 사라지고 오른쪽 타원에서는 경계와 고체 사이의 틈이 바뀐다 [크롭 관찰]. 저자는 불리한 절편 위치가 구조의 연결·누락·단축·연장을 만들 수 있다고 해석한다(p.2). **이 사진에서 개별 목 하나의 전도도 증가량을 재지는 않았다.** Fig. 3은 양, Fig. 4는 그 바뀐 형상에서 방정식을 푼 결과다.

### 3-4. 크롭 판독 — 확산과 입경·기공경

| 패널 · 축 눈금 [인쇄] | 특징점 [판독] | 저자 결과와 구별할 점 |
|---|---|---|
| Fig. 5a, p.4 · 가로 \(r\) 0.5, 세로 \(D_L^\mathrm{eff}/D_L^0\) 0.1 | 40% SVF는 기준 약 0.43–0.44, \(r\approx0.6\)에서 양 방향 약 0.40; \(r\approx1.9\)에서 ● 약 0.49–0.50(0.4–0.5 사이), ○ 약 0.34. 70%는 약 0.13–0.14에서 시작해 \(r\approx0.7\)에 약 0.09–0.10, 우단에 ● 약 0.13/○ 약 0.04. 가로 ±0.05, 세로 ±0.01. | 40% 쪽은 기공이 많아 D 시작값이 높다. σ와 달리 처음에는 두 방향 모두 내려간다. 저자는 Laplace 방향 차이가 \(r>0.5\)에서 생기기 시작한다고 기술한다(p.6). |
| Fig. 5b, p.4 · 가로 0.5, 세로 \(D_{Kn}^\mathrm{eff}/D_{Kn}^0\) 0.05 | 40%는 약 0.37–0.38에서 시작, \(r\approx0.6\)에 ● 약 0.29, \(r\approx1.9\)에 ● 약 0.43(0.40–0.45 사이)/○ 약 0.22–0.23. 70%는 기준 약 0.10, \(r\approx0.7\)에 약 0.05, 우단 ● 약 0.09/○ 약 0.025. 가로 ±0.05, 세로 ±0.01. | x는 대체로 하강, z는 하강 뒤 반전. 높은 \(r\)에서 Knudsen의 방향 간 벌어짐이 크다. −14%를 모든 절편 조건의 편차 부호로 연장하면 안 된다. |
| Fig. 6a, p.5 · 가로 0.5, 세로 mgs 5 voxel 간격 | \(d_s=30\) 계열은 기준 약 28–29 voxel → \(r\approx0.5\)에 약 20.5–24.5(낮은 SVF가 아래) → \(r\approx1\)에 약 24.5–28.5. \(d_s=20\)은 약 19–20 → 약 14–17 → \(r\approx1.55\)에 약 17–21. \(d_s=10\)은 최소 약 7–9, \(r\approx1.9\)에 약 9–11. 가로 ±0.05, 세로 ±0.5 voxel. | 실제로 구가 압축·분쇄된 것이 아니다. 저자는 분포가 작은 grain 쪽으로 옮겨 보인다고 해석한다. 최대 과소 27%는 SVF 40%, \(d_s=30\)에서의 값 [인쇄 p.6 §3.4]. |
| Fig. 6b, p.5 · 가로 0.5, 세로 mps 5 voxel 간격 | 큰 구·낮은 SVF 계열은 약 34 voxel에서 시작해 \(r\approx0.25–0.4\)에 약 30–31, \(r\approx1.03\)에 약 38.5(35–40 사이). 큰 구·70% 계열은 약 15–15.5 → 약 14 → 약 18. 작은 구·70%는 약 5.5에서 약 5를 거쳐 우측 약 6.5–7. 가로 ±0.06, 세로 ±0.5 voxel. | 저자가 보고한 최대 **과소**는 11%, 작은 기공 쪽 편향 정점은 \(r\approx0.25\), \(r>1\)에서는 큰 기공 쪽으로 반전 [인쇄 p.6 §3.4, p.8 §5]. 11%를 양·음 양쪽의 절대 상한으로 쓰지 않는다(§11). |

### 3-5. 크롭 판독 — 역추정의 대상과 실제 검증의 강도

| 패널 · 축 눈금 [인쇄] | 특징점 [판독] | 읽는 법 |
|---|---|---|
| Fig. 7a, p.6 · 가로 \(r\) 0.5, 세로 \(\sigma_z^\mathrm{eff}/\sigma^0\) 0.1 | 표시된 I에서 약 0.49(0.4–0.5 사이), II 약 0.55, III 약 0.57(0.5–0.6 사이); 왼쪽 IV 약 0.40. \(r\approx1.5\)로 가면 약 0.61. 세로 ±0.01, 가로 ±0.04. | I는 시작 자료, II·III는 더 성긴 자료, IV는 **왼쪽으로** 돌아가 구할 값. 그림 속 “error-free”는 절편 간격 오차에 관한 가상 기준이다. |
| Fig. 7b, p.6 · 가로 0.2, 세로 0.01 | 원본 \(r=0.21\) [인쇄 p.7]에서 z/x 약 0.166/0.158; 첫 조대화 \(r\approx0.42\)에서 0.180/0.161, 둘째 \(r\approx0.63\)에서 0.183/0.157. 왼쪽 네모(\(r\approx0.04\))는 약 0.146/0.152(각각 0.14–0.15/0.15–0.16 사이). 중앙 적합선에서 x는 약 \(r=0.4\), z는 약 \(r=0.6\) 부근에서 완만해진다. 가로 ±0.01(정점 ±0.04), 세로 ±0.001. | 원본은 z>x, 되짚은 중앙값은 z<x. **작아지고 뒤집힌 방향 차이**를 보고한 것이지, 보정 뒤 등방 전도도가 관측됐다는 뜻이 아니다 [인쇄 p.8 §4.4]. |

## 4. ★ 방법

### 4-1. 장치·시편·기하 — 실제 기술 설명과 저자 계산을 구별

- **실제 기술의 좌표계**: FIB로 절삭하고 노출면을 SEM 촬영 → 영상 정렬 → 고체/기공 분할 → 이진 3D 재구성(Fig. 1a–d, p.2). 이온빔 방향은 x, 영상은 x–y면, 표본 간격이 성겨지는 방향은 z. “The direction perpendicular to that (the direction of the FIB caused coarsening) is denoted as the z-direction (Fig. 1).” [인쇄 p.2 §1]
- **당시 장치 성능의 예이지 모사 시편 제원이 아니다**: SEM 해상도 <5 nm(Zeiss Crossbeam), FIB 절편 간격 <10 nm, 빔 폭 <3 nm(Zeiss Ga FIB), 전형적 재구성 부피 **3–10 µm³** [인쇄 p.2 §1, 쪽 그림 단위]. 통상 절편 간격이 면내 해상도의 최대 약 5배라는 설명도 있다. X선 대비의 예로 LiI 처리 microbeads의 16 nm, 대비 처리 없는 CL의 50 nm, 구분하고 싶은 탄소 입자의 30–100 nm를 든다 [인쇄 p.2 §1, 전작 인용]. 이 수치들은 Fig. 7b 시편의 촬영 설정이 아니다.
- **모사 시편**: 단일 크기 구를 무작위 배치해 이진 구조를 만든다. 조건별 SVF와 최초 완전 연결을 만족시키는 가상 기준(§3-1)이지 입자의 낙하·접촉·압착을 풀어 얻은 상태가 아니다. “Such a virtual method is necessary because an ideal reconstruction (for comparison) principally cannot be obtained by FIB-SEMt.” [인쇄 p.2 §1]
- **실제 자료**: 새로 가압·절삭한 LPSCl 전극이 아니라 전작 [5,11]의 PEMFC CL 재구성을 사용. 검증 입력의 입경·절편은 §3-2. 금형·롤·판·벽 시편·충전 높이는 쓰는 방법 자체가 아니다. 해당 치수나 압력 이력을 보고하지 않는다.

### 4-2. 연산 순서와 물리 모델

1. GeoDict®로 기준 구조 생성. “All 3D calculations presented in this work as well as the generation of the reference structures have been performed with the GeoDict® software.” [인쇄 p.3 §2]
2. z방향에서 n장마다 한 장을 보존하고 그 장을 추가로 \(n-1\)번 복제하여 사이 원래 단면을 대체한다 [인쇄 p.3 §2]. **평균 필터나 새 면 보간이 아니다.** x–y 해상도는 그대로이고, 출력 배열이 다시 정육면체 voxel을 갖더라도 잃은 정보는 복원되지 않는다.
3. 절삭 모사로 생긴 고립 고체를 제거한다. “Moreover, the direct comparison of all calculated transport and morphological parameters of reconstructions with and without the unconnected solid material yielded no significant difference.” [인쇄 p.3 §3.1] 저자의 이 판정은 **완전 연결에서 시작한 이 집합**에 대한 것이다.
4. 고체상 Ohm 법칙은 GeoDict® ConductoDict로, 기공 확산은 DiffuDict로 푼다 [인쇄 p.5 §3.2–3.3]. Laplace 모델은 기공에서 Laplace 방정식, 기공–고체 경계는 제2종(Neumann) 조건. Knudsen 모델은 분자–벽 충돌이 지배하는 극한. \(Kn=\lambda/l_\mathrm{char}\), \(Kn\ll1\)은 분자 간 충돌 우세, \(Kn\gg1\)은 벽 충돌 우세. 산소의 정상 조건 평균 자유 행로 63.3 nm, 전작 CL의 기공 지름 중 약 50%가 이보다 작다는 예 [인쇄 p.5 §3.3]. 저자는 하나의 기체 모델이 모든 기공을 대표한다고 전제하지 않는다.
5. PoroDict granulometry로 고체와 기공의 평균 크기를 계산한다. “However, showing the pore and grain size distributions of 192 reconstructions would exceed the capacity of this article, which is why the analysis here is restricted to the representative mean pore and grain sizes.” [인쇄 p.6 §3.4] 전 분포·개별 접촉면적을 내놓은 것은 아니다.
6. **맞춘 값과 검증 대상**: 재료의 영률·항복·접촉저항을 맞추지 않는다. 구조마다 **계산된 수송량/형태량 대 \(r\)** 에 직선 또는 포물선을 적합하고, 가상 기준에서 되짚은 값과 기준 계산값을 견준다. 실제 영상에서는 조대화 추세와 보정 민감도를 보인다 [인쇄 p.6–8 §4]. 입자 수·시간·병렬 비용·선형 풀이 수렴 허용치는 [미확인].

### 4-3. 이 묶음의 네 질문

| 질문 | 이 논문의 답과 원문 근거 |
|---|---|
| (i) 단단한 구·점접촉 DEM 한계를 직접 말하는가? | **아니다. 인용할 DEM 한계 문장 없음.** 이 논문의 구는 접촉력을 전달하는 DEM 입자가 아니다. 방법 문구는 “randomly placing spheres in a 3D voxel mesh and forcing 100% connectivity of all solid material as boundary condition” (p.2–3 §2). 연결 제약이지 역학 접촉 법칙이 아니다. |
| (ii) 소성·큰 변형의 난점, 우회·비용은? | **다루지 않는다.** “We build an artificial model based on the morphology of common energy conversion materials (such as PEMFC CL)” (p.2 §2). 이상화한 것은 **영상의 기준 형상**이지 소성의 우회 모델이 아니다. 격자 부피·구조 수만 §3-1처럼 알려져 있다. |
| (iii) 2D인가 3D인가? 2D→3D에 대한 원문은? | 수송은 **3D**, 입력은 2D 단면의 스택. 사전 검사로 수직인 두 단면의 분포를 비교한다. “For nominally isotropic and sphere based materials (like those under investigation in this work), the 2D mean grain size theoretically equals the 3D mean grain size due to geometrical reasons.” 이어 “This was checked for all of the artificially created reconstructions considered in this work.” [인쇄 p.7 §4.1]. 저자의 제한된 입경 추정 주장이다. 임의 단면 원의 평균 지름, 2D 기공률·접촉·전도도, 압밀 2D 결과 전체에 대한 전이식이 아니다. |
| (iv) 압력 제거 거동을 계산했나? | **아니다.** “The errors are evaluated in terms of connectivity, solid volume fraction (SVF), conductivity, diffusivity, as well as mean grain and pore sizes.” [인쇄 p.1 초록]. 전후는 절편 조대화 전후다. 누른 채/뺀 뒤, 회복·잔류 압흔·탄성 이력 구별 없음. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.2. 절삭·촬영, 스택 정렬, 단면 분할, 3D 이진화. \(d_c\)와 축이 표시됨. | 산출물에 **영상 축과 물리 축을 따로** 기록할 근거. |
| Fig. 2 · `fig_2.png` | p.3. 동일 구조를 점점 성기게 절단. 원 표시 영역에서 작은 단면이 없어지고 틈·연결의 모양이 바뀜. | 기준 구조와 조대화본을 동일 좌표의 국소 목에서 대조. |
| Fig. 3 · `fig_3.png` | p.4. (a) 고립 고체/전체 부피, (b) SVF. | 양의 보존과 수송의 보존을 별도 시험(§3-3). |
| Fig. 4 · `fig_4.png` | p.4. 방향별 전도도를 (a) 절편 간격, (b) 절편 간격/구 지름에 도시. | 단계 7의 핵심. 같은 SVF·입경에서 x와 z를 짝지어 보고. |
| Fig. 5 · `fig_5.png` | p.4. (a) Laplace, (b) Knudsen 확산도. z의 저점·반전과 x의 감소. | σ 민감도를 D나 다른 상에 대입하지 않는 반례(§3-4). |
| Fig. 6 · `fig_6.png` | p.5. (a) 평균 grain 크기, (b) 평균 pore 크기. 최대 과소가 나타나는 간격비가 서로 다름. | 영상에서 작아 보이는 입자를 파괴·소성 변형으로 단정하지 않기. |
| Fig. 7 · `fig_7.png` | p.6. (a) 적합 가능 구간과 역추정, (b) 실제 CL 원본·조대화·보정점 및 간격 불확도. | 보정 가능 범위, 각 방향의 원값·보정값과 민감도를 함께 제시. |

## 6. Post-processing ★

**저자의 세 단계** [인쇄 p.6–7 §4.1–4.3]:

1. 수직 단면 두 장을 찍고 분할한다(저자는 수작업 분할 권장). grain 크기 분포가 비슷한지 보고 명목상 등방·구형계인지 점검한 뒤 \(d_s\)를 추정한다. 구형성이 맞지 않으면 다음 표를 자동 적용할 근거가 없다.
2. 계획한 또는 이미 사용한 최소 절편 간격 \(d_c\)로 \(r=d_c/d_s\)를 계산한다. 적합 구간 상단을 \(b\), 다항식 차수를 \(k\)라 쓰면 시작 비의 상한은 \(b/(k+1)\) [원문의 문장 규칙을 기호화, p.7 §4.3]. **원본과 추가 조대화점이 모두 적합 구간 안에 있어야 하기 때문**이다.
3. 이차식이면 원본과 두 조대화본(\(r,2r,3r\)), 직선이면 원본과 한 조대화본(\(r,2r\))의 산출량을 계산한다. 방향·물성별로 적합하고 **z 간격이 면내 해상도인 지점**에서 평가한다. 가상 기준은 \(d_c=1\) voxel edge length다. 원문 용어는 *back interpolation*이지만, 쓴 관측점보다 작은 \(d_c\)로의 **역방향 외삽**이다. \(d_c=0\)이나 연속체의 무한 해상도로 보내는 방식이 아니다.

**물성별 보정표** — 아래 모든 수는 [인쇄 p.7 Table 1, §4.3]. \(q\)는 되짚은 값과 \(d_c=1\) 기준값 간의 *mean percentual deviation*. 시료 하나의 신뢰구간, 최악 오차, 실제 전극의 보장 오차 중 어느 것도 아니다.

| 산출량 | 적합식 | \(r\) 적합 구간 | 허용 시작 \(r\) 상한 | \(q\), % |
|---|---|---|---:|---:|
| \(\sigma_z^\mathrm{eff}\) | 이차 | [0,1] | 1/3 | 1.6 |
| ↳ 대안 | 선형 | [0,0.5] | 1/4 | 4.5 |
| \(\sigma_x^\mathrm{eff}\) | 이차 | [0,1] | 1/3 | 1.2 |
| ↳ 대안 | 선형 | [0,0.5] | 1/4 | 3.6 |
| \(D_{L,z}^\mathrm{eff}\) | 이차 | [0,1] | 1/3 | 1.8 |
| ↳ 대안 | 선형 | [0,0.5] | 1/4 | 4.2 |
| \(D_{L,x}^\mathrm{eff}\) | 선형 | [0,1] | 1/2 | 3.4 |
| \(D_{Kn,z}^\mathrm{eff}\) | 이차 | [0,1] | 1/3 | 2.2 |
| \(D_{Kn,x}^\mathrm{eff}\) | 이차 | [0,0.5] | 1/6 | 0.3 |
| mgs | 이차 | [0,1] | 1/3 | 3.4 |
| mps | 이차 | [0,0.5] | 1/6 | 0.4 |

**실행 예** [인쇄 p.7 §4.3]: \(d_s=60\) nm이면 σ의 이차 보정은 \(d_c=20\) nm까지, 반면 \(D_{L,x}\) 선형 보정은 \(d_c=30\) nm까지 가능하다는 게 저자의 예다. **보정 가능 ≠ 원값이 충분히 정확**. \(\sigma_z\)의 경우 \(20/60=1/3\), 세 번째 점 \(3(20/60)=1\)로 적합 구간의 끝에 닿는다 [카드 산술]. 적합점 수만큼만 계산하면 그 점들을 지나는 함수는 정할 수 있지만, **그 왼쪽의 참값은 점들을 지났다는 사실만으로 검증되지 않는다** [카드 판정]. 그래서 저자도 먼저 참값을 아는 가상 기준에서 \(q\)를 평가했다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 논문 쪽 비교 항목 | 값 · 조건 · 위치 |
|---|---|
| 구조 계량 | \(300^3\) voxel, 고체 완전 연결 출발, SVF 40–70%, 구 지름 10/20/30 voxel. 질량·진밀도 환산이나 압력별 기공 곡선 없음. [인쇄 p.3 §2] |
| 수송 해상도 감시 | 60 nm 구·SVF 40%·15 nm 절편에서 가상 기준 대비 \(\sigma_z\) +51%, \(\sigma_x\) +26%; Laplace \(D_z\) −4%. 고체 전도와 기공 확산은 서로 다른 영역·방정식. [인쇄 p.1, p.5–6, Fig. 4–5] |
| 보정 전 대조 기준 | 절편 방향 명시, \(r\) 계산, σ는 \(r\le1/3\)일 때 동일 자료 두 번 재조대화하여 이차 역추정. [인쇄 p.6–7 Fig. 7, Table 1] |
| 실자료와의 거리 | 기존 PEMFC CL의 \(r=0.21\); 보정 전후 방향 차이가 반전. 절편 간격 불확도 1 nm 고려시 최대 z 18%, x 6%. [인쇄 p.7–8 §4.4] |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 주는 것 | 못 주는 것 · 조건 차이 |
|---|---|---|
| **단계 0** | 기공률 연산자와 함께 **이진화 후 고립 고체 제거 여부, 전체 부피 분모, 절편 방향**을 결과 전에 정할 이유. SVF와 고립량이 비슷해도 σ가 크게 달랐다 [p.3–5 Fig. 3–4]. | 이 논문의 SVF는 영상 고체 부피다. 질량·진밀도로 계산한 압밀 기공률의 검증값이 아니다. |
| **단계 7** | 같은 구조의 면내/법선 σ를 원본과 가상 절편본에서 각각 계산하고, 형상 표본화가 만든 차이를 **수송 오차의 한 항**으로 분리할 수 있다 [p.3 §2, Fig. 2·4·7]. | 영상 고체 전도는 여기서 탄소 골격의 Ohm 계산이다. LPSCl 이온 전도·NCM/첨가재 전자 전도·계면저항별 검증은 따로 필요하다. |
| **후보 D0** | DEM 접촉망의 수송과 동일 배치의 복셀 수송을 견줄 때, **복셀 쪽 자체 편향부터** 계량하자는 간접 근거다. 접촉망 쪽이 틀렸다는 판정 이전에 검사할 항목이다. | DEM 접촉·퍼콜레이션 임계·Furnas dip·힘 사슬·파괴의 결과가 아니다. MPM 입자의 소성 형상 변화·부피 보존 공극 채움·변형률/응력장도 없다. 공통 관심인 기공에 대해서도 정적 형태만 있고 Heckel은 없다. |
| **결과 전 대조 항목 · 흐름 밖: 측정·수송** | Fig. 3과 Fig. 4처럼 “SVF 안정/불안정”과 “σ 안정/불안정”을 별개 판정으로 기록한다. 방향 차이가 있으면 먼저 **촬영 법선**과 **재료의 물리 축** 중 무엇을 따르는지 검사한다. | 문헌 51%나 표의 \(q\)를 합격선·교정계수로 삼지 않는다. |
| **랩 기준 · 모델 비교 자리** | 지시서 [B] 기준: 순수 SE 기공률 10–13%, LPSCl 진밀도 1.64 g/cm³는 고정. DEM 18배 연화·\(E_\mathrm{eff}=1.35\) GPa·Heckel \(P_y=138\) MPa; MPM \(E=1.53\) GPa·\(\sigma_y=0.30\) GPa·\(\nu=0.49\). **이 논문에 이 수치들과 나란히 놓을 같은 재료·시험 조건의 값은 없다.** | DEM 유효 연화에는 빠진 재배열·입계 미끄럼·미세 파괴가 묶여 있어 물성이 아니다. DEM과 MPM은 **각각 실험에만** 맞춘다. 같은 영상 연산자를 통과한 예측이 맞으면 교차검증, 어긋나면 모델·관측 한계의 정량이지 상호 피팅 사유가 아니다. |
| **직접 근거 없음** | 단계 1·2·3·4·5·6; 후보 A′-0·A·A′·B·C·C′·M0; 단위 시험 U0–U6; 조건 R1–R7. | 3D 격자 크기는 있어도 입자별 속도장 메모리·MPM 셀 규칙이 아니다. 가압·혼합 하중 분담·경계 기억·분리·탈압·항복값 맞춤·형상 변화·AM 파괴를 계산하지 않는다. U1/U6의 역학 수렴과 절편 민감도를 분리한다. |

## 9. 적용 인사이트

1. **형상 표본화와 풀이 격자 수렴을 분리한다.** [제안 · 단계 7] 같은 고해상도 이진 기준에서 절편만 생략·복제하고 같은 풀이 설정으로 σ를 재계산한다(Fig. 2·4). 그다음 **같은 형상을 고정**해 풀이 격자 수렴을 따로 검사한다. 첫 시험의 차이를 둘째 시험의 수치 오차라고 부르지 않는다.
2. **방향별 원값을 남긴다.** [제안 · 단계 0·7] 원 구조, 절편 법선, \(d_c\), 면내 간격, \(d_s\) 추정법, SVF, 고립상 분율, \(\sigma_x,\sigma_z\)를 같은 행에 둔다. 압축 축과 촬영 법선이 일치하는 영상에서만 보인 이방성은 재료 효과로 확정하지 않는다(Fig. 3–4·7).
3. **전극 형태가 달라지면 먼저 알려진 기준으로 방법을 다시 시험한다.** [제안 · 단계 7] LPSCl–NCM처럼 상이 여럿이거나 접촉 목이 눌려 납작한 경우에는 \(1/3\)·이차식부터 이식하지 않는다. 자기 구조의 고해상도 기준을 숨기고 성긴 자료만으로 되짚은 뒤 실제 기준과 비교한다(p.7 Table 1 및 §4.3의 형상 단서).
4. **민감도 띠와 실제 방향 차이를 구별해 보고한다.** [제안 · 흐름 밖: 영상 검증] 추정 절편 간격을 불확도 범위 안에서 바꿔 보정값과 방향 순위까지 다시 계산한다. Fig. 7b처럼 순위가 뒤집히면 그 사실을 남기고, 방향 평균 하나로 덮지 않는다(p.8 §4.4).

## 10. 인용 가능 문장

따옴표 안은 원문 영어다. ‘오차’는 달리 명시하지 않는 한 FIB **절편 간격**에 대한 말이다.

| 쓰임 | 원문 | 위치 |
|---|---|---|
| 문제 정의 | “Every step therefore is a possible systematic error source for the calculated transport and morphological parameters.” | p.2 §1 |
| 이번에 제외한 손상 | “However, such artifacts are not considered in this work.” (직전 문장: 과도한 FIB 전류로 인한 증발·용융) | p.2 §1 |
| 기준 구조 필요성 | “Such a virtual method is necessary because an ideal reconstruction (for comparison) principally cannot be obtained by FIB-SEMt.” | p.2 §1 |
| 기준 격자 | “The volume of all references is 300³ voxel.” | p.3 §2 |
| 길이 스케일 | “Different experimental situations can be addressed by assigning a concrete edge length to each voxel.” | p.3 §2 |
| 정규화 | “Moreover, values such as diffusivities or conductivity are presented as dimensionless fractions of the corresponding bulk values.” | p.3 §3 |
| SVF의 둔감성 | “Fig. 3b shows, that in all reconstructions shown, the SVF remains widely unaffected by FIB cutting.” | p.3 §3.1 |
| 기준의 방향성 | “Also we observe no significant anisotropic characteristics for the conductivity of the reference structures.” | p.5 §3.2 |
| z 전도도 | “This shows, that in FIB-SEMt the conductivity in the z-direction is generally overestimated and an error is generated even at very small cutting distances.” | p.5 §3.2 |
| x 전도도 | “In the x-direction, the error follows a parabolic trend and peaks at \(d_c/d_s = 0.5\).” | p.5 §3.2 |
| 방향 인공물 — **실제 등방인 구조라면** | “This shows that anisotropies in FIB-SEMt reconstructions of actual isotropic materials are artifacts originating from the FIB cutting.” | p.5 §3.2 |
| 기체 영역 | “This diffusion can be modeled with the Laplace diffusivity.” (분자 간 충돌 지배 극한) | p.5 §3.3 |
| Knudsen의 상대 민감도 | “In terms of magnitude, the absolute error in Knudsen diffusivity exceeds the error in Laplace diffusivity.” | p.6 §3.3 |
| 형태의 해석 | “The decrease of the mean grain size indicates that the FIB cutting causes a shift of the grain size distribution towards smaller grains.” | p.6 §3.4 |
| 보정이 겨냥하는 등방성 | “This enables the back interpolation of the different parameters to values which would accord to a spatially isotropic reconstruction (in terms of resolution).” | p.6 §4 |
| 입경 추정의 대상 | “For nominally isotropic and sphere based materials (like those under investigation in this work), the 2D mean grain size theoretically equals the 3D mean grain size due to geometrical reasons.” | p.7 §4.1 |
| 적합 구간의 의미 | “The applicability of the method therefore depends on the polynomial order of the fitting function and the length of the fitted interval.” | p.7 §4.3 |
| \(q\)의 한계 | “This is a measure for the accuracy of this method when applied to the artificially created structures from this work and should not be mistaken with the accuracy of this method when applied to any given experimental dataset.” | p.7 §4.3 |
| 형태 제한 | “It should be noted, that the fitting functions suggested in this work possibly hold only for unimodal, sphere based materials.” | p.7 §4.3 |
| 비구형 구조 | “For other materials with different characteristic structures, such as ellipsoids or even fibers, no substantiated statement can be made.” | p.7 §4.3 |
| 보정 뒤 방향성 | “Further, the anisotropy of the original reconstruction is decreased and inverted.” | p.8 §4.4 |
| 모델–실물 차이의 해석 | “This deviation could stem from different morphological structures of a real PEMFC catalyst layer and a stochastically reconstructed model as employed in this study.” | p.8 §4.4 |
| 일반화 한계 | “The limits of the presented approach clearly are the morphological deviations of the virtually designed structure to realistic materials.” | p.8 §5 |

## 11. 주의/한계

- **원문 내부 불일치 — 가능 조건의 방향**. p.7 §4.1에 \(d_c/d_s\)가 “needs to be sufficiently high”라고 쓰였으나, 같은 쪽 §4.2–4.3과 Table 1은 **최대 허용 비**를 준다. σ 이차식이면 \(3r\le1 \Rightarrow r\le1/3\) [카드 산술]; Fig. 7의 작동 원리와 맞는 판정은 후자다.
- **원문 내부 불일치 — \(q\) 상한의 생략된 조건**. p.7 §4.3의 “Deviations higher than 3.4% are not observed”와 달리 Table 1 전체에는 선형 대안 **4.5%, 3.6%, 4.2%**도 있다 [인쇄]. [카드 산술] 물성별 작은 \(q\)만 선택하면 \(\max(1.6,1.2,1.8,3.4,2.2,0.3,3.4,0.4)=3.4\%\); **전체 행**의 최대는 4.5%. p.3의 “down to 3% and lower”도 일괄 보장이 아니다.
- **원문 내부 불일치 — mps의 ‘maximal error’ 범위**. p.6 §3.4는 최대 오차를 11%라고 부르면서 \(r>1\)에서 과대 방향으로 반전한다고 적고, p.8 결론은 11%를 **underestimation**이라 쓴다. Fig. 6b의 큰 구·70% 예에서 기준 약 \(15.3\pm0.5\) → 끝 약 \(18.1\pm0.5\) voxel [판독 §3-4]. \((18.1/15.3-1)\times100\simeq+18\%\) [카드 산술, 판독 폭 약 ±5%p]. 따라서 **11%는 저자가 보고한 과소 오차로만** 인용한다. 그림 판독으로 전 데이터의 정확한 양의 최댓값을 정하지 않는다.
- **원문 내부 불일치 — Fig. 7b 오차막대 방향**. p.8 §4.4는 보정값의 변화를 “horizontal error-bars”라고 하지만, 그림에서 조대화 원의 가로 막대는 \(d_c/d_s\) 축, 왼쪽 보정 네모의 세로 폭은 σ 축이다. \(d_s=65\) nm를 고정하면 기본 절편 불확도 1 nm는 \(r\)에서 \(1/65\simeq0.015\) [카드 산술 p.7–8]. 간격 불확도와 역추정된 σ의 불확도를 구별한다.
- **물리 법칙의 검증과 구분**. p.8 §5는 Maxwell–Stefan 대 Fick, 나노미터 규모에서 Ohm 법칙 적용의 문제를 들어, 연구 목적은 더 정확한 물리 모델을 결정하는 것이 아니라고 밝힌다. σ는 실제 전극의 온도·조성·계면저항을 새로 측정한 값이 아니다.
- **범위 밖**. 완전 연결로 출발하는 구 기반 기준은 퍼콜레이션 경계, 이봉 입도, 섬유, 눌려 납작한 접촉, 다상 경계를 대표하지 않는다. 분할·평활화·측면 조대화·정렬은 다른 오차원이다. p.2의 분할/평활화 영향 최대 33%(porosity, [10]), 형태 정확도 12.3%([9])는 **타 연구 인용**이지 Fig. 4의 오차에 더할 독립 항으로 측정한 값이 아니다 [인쇄 p.2 §1].
- **실자료 참값 없음**. Fig. 7b에서 남는 방향 차이의 원인으로 실제 이방성과 절편 간격 추정 오차를 모두 열어 둔다(p.8). 두 적합선의 교점에 맞춰 물성을 강제 등방화하지 않는다.

## 12. 참고문헌 — 우리가 더 볼 것

p.8 참고문헌 목록의 서지대로 옮겼다. 아래 항목에 제목·DOI는 인쇄되지 않았다(서지 일부만). 권·쪽은 제공된 p.8 글 층 기준이며, 이 쪽의 별도 렌더로 재대조하지 못했다. → 메인 세션: p.8 쪽 렌더로 다섯 항목의 권·쪽·해를 대조 — 같음 [메인 세션 대조 2026-11-30].

| 원문 번호 · 서지 | 원문을 볼 이유 |
|---|---|
| [5] S. Thiele, T. Fürstenhaupt, D. Banham, T. Hutzenlaub, V. Birss, C. Ziegler, R. Zengerle, J. Power Sour. 228 (2013) 185. | 실제 CL 입경·절편·SVF 및 Fig. 7b 검증 자료의 출처. |
| [11] T. Hutzenlaub, J. Becker, R. Zengerle, S. Thiele, ECS Electrochem. Lett. 2 (2013) F14–F17. | p.2의 **측면** 조대화 연구; 본 논문의 절편 법선 조대화와 가를 비교군. |
| [10] N.S.K. Gunda, H.W. Choi, A. Berson, B. Kenney, K. Karan, J.G. Pharoah, S.K. Mitra, J. Power Sour. 196 (2011) 3592. | 분할·평활화가 기공 및 수송 계산에 미친다는 p.2의 2차 인용 원문. |
| [9] T. Prill, K. Schladitz, D. Jeulin, M. Faessel, C. Wieser, J. Microsc. 250 (2013) 77. | 분할 정확도의 정의·기준 형상 확인. 절편 간격 오차와 다른 관측 연산자. |
| [19] L. Zielke, T. Hutzenlaub, D.R. Wheeler, I. Manke, T. Arlt, N. Paust, R. Zengerle, S. Thiele, Adv. Energy Mater. 4 (8) (2014). | p.4 §3.2에서 배터리 CBD 형태·전도·수송 맥락으로 인용. 배터리 쪽 재료·해상도 조건은 이 원문에서 확인할 일. |

## 13. [미확인] 목록

- [미확인] 기준 구조별 실제 구 개수·무작위 시드·독립 반복 수·겹침/배치 알고리즘 세부·고체 연결성의 voxel 이웃 규칙.
- [미확인] 각 런의 절편 시작 위상과 끝단에서 \(n\)장이 완전히 채워지지 않을 때의 처리, 원시 voxel 배열·점별 수치표.
- [미확인] 전도도 풀이의 전체 외곽 경계 조건·반복 수렴 허용치·풀이 시간·메모리·하드웨어, 절대 벌크 전도도 및 모든 상의 계면저항.
- [미확인] 실제 CL 검증에 쓴 장치의 상세 운전 조건·시편 전체 치수·독립 등방 해상도 참값. p.2의 일반 장치 능력과 구별.
- [미확인] 압밀용 금형 지름·충전 높이·롤 지름·벽 시편 재료, 가압/탈압 구분·압력·압밀 온도·진밀도·질량 기준 기공률. 이 연구에는 해당 역학 시험 자체가 없다.

## 🔗 관련 카드

- [`park2019_electrode_design_methodology_assb_3d`](park2019_electrode_design_methodology_assb_3d.md) — N-123 출처 꼬리 b35 · L469. 후보 행의 서지는 p.1과 일치하며 DOI를 보완할 수 있다. L469 원문 문장·2차 수치는 미제공이어서 인용 오류는 단정하지 않는다. → 메인 세션: park2019 L469 = 참고 [28] · [29] 서지 행 (‘PoroDict · ConductoDict 인용 — ConductoDict 의 경계 · 솔버 관행 확인 후보’ · 카드 ‘없음’) — 2차 수치 없음 · 서지 (*J. Power Sources* 275 (2015) 852–859) 일치 · 역링크 추가 [메인 세션 대조 2026-11-30].
- 중복·동년 카드: [F] 메인 세션 기록은 해당 DOI 검색 0건, 후보 표 기록은 `klingele*` 없음·성 검색에서 Park만 지시한다. **정본 확인 못 함 (API)**. 같은 저자·같은 해의 다른 카드를 독립 확인한 것은 아니다. → 메인 세션: 정본 papers/에 이 논문 중복 카드 없음 (파일 목록 · DOI 10.1016/j.jpowsour.2014.11.053 · ‘Klingele’ 검색 — 인용 카드 park2019 만) [메인 세션 대조 2026-11-30].
- [`choi2018_fibsem_3d_composite_cathode_microstructure_tpb_pore_decomposition`](choi2018_fibsem_3d_composite_cathode_microstructure_tpb_pore_decomposition.md) — 황화물 복합 양극의 실제 FIB-SEM 재구성 (100 장 × 100 nm 절편). 이 논문의 절편 간격 비 \(r\) 와 보정 가능 조건을 대입해 볼 짝 [메인 세션 연결 2026-11-30].
- [`zhang2023_pfib_multiscale_imaging_4d_thick_cathode`](zhang2023_pfib_multiscale_imaging_4d_thick_cathode.md) — PFIB-SEM 복셀을 그대로 4D Newman 모델에 넣은 후막 양극 — 절편 법선 방향 수송 편향이 결과로 옮겨 가는 실제 사용처 [메인 세션 연결 2026-11-30].
- [`landesfeind2018_tortuosity_impedance_vs_tomography`](landesfeind2018_tortuosity_impedance_vs_tomography.md) — 같은 코팅에서 임피던스 τ 가 X선 단층촬영 τ 의 약 2 배 (미해상 바인더 · 탄소) — 영상 기반 수송값의 다른 편향 원인 (해상 한계) 과 이 논문의 절편 간격 편향을 구별할 자리 [메인 세션 연결 2026-11-30].

<!-- 끝 보고
slug klingele2015_fib_sem_tomography_artifacts_transport_parameters · 카드 약 235줄 · 크롭 첨부로 본 7 / 안 본 1 · 손/재크롭 0.
INDEX_DEM 절 제안: 측정·영상 기반 수송 검증 / 단계 7 복셀 σ의 방향별 절편 민감도 (역학 DEM 아님).
서지: 후보 행 DOI 누락 → 10.1016/j.jpowsour.2014.11.053; PDF 정보 Author 필드는 첫 저자만, 첫 쪽에는 Klingele·Zengerle·Thiele. 나머지 후보 서지 일치.
핵심: 모사 60 nm·SVF 40%·절편 15 nm에서 σ_z +51%, Laplace D_z −4%; σ 이차 보정 시작 r≤1/3.
카드 문제: Park L469 수치 원문 미제공; 원문 내부의 임계비 부등호·q 상한·mps 과소 범위·Fig. 7b 막대 방향은 §11.
미확인: 연결 이웃 규칙·구조별 반복, 풀이 경계/수렴, 실제 영상 참값.
못 한 것: 저장소 중복 및 동년 카드 대조·파일/INDEX/비교문서 수정·커밋 없음. 정본 확인 못 함 (API).
comparison_vs_ours_DEM: SVF와 σ_x/σ_z를 같은 원본·법선 조대화본에서 분리 대조. 51%나 q를 압밀 재료에 전이하지 않음.
남의 카드에 넣을 줄: [klingele2015_fib_sem_tomography_artifacts_transport_parameters](klingele2015_fib_sem_tomography_artifacts_transport_parameters.md) — FIB-SEM 절편 간격에 의한 방향별 복셀 σ 편향과 보정 가능 조건.
의도 대조: 일부 (영상 표본화 편향은 채움, 고정 형상 풀이 격자 오차는 없음)
-->
