<!-- digest 2026-11-30 · OpenAI API (3 순위 DEM 카드 기준) · slug `armstrong1974_elastic_recovery_surface_area_compacted_powders`
본 카드 (꼴) = [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. 쪽 표기 = PDF p.1 / p.2 / p.3 / p.4 ↔ 인쇄 287 / 288 / 289 / 290. SI 없음.
값 표지: [인쇄] = 본문 · 표 · 캡션 · 그림 안에 글자로 인쇄된 값, [판독] = 첨부 스캔 그림의 눈금 사이에서 읽은 근삿값 (방법 · 오차는 §3), [카드 산술] = 식을 밝힌 환산 · 차이, [미확인] = 받은 원문 전체에 값이나 절차가 없음. [카드 제안]은 원저자의 방법과 구분한다.
첨부로 본 크롭 = fig_1.png · fig_2.png (p.2), fig_3.png · fig_4.png (p.3). 안 본 크롭 없음. 추출기 f2 번호 공백 경고와 별개로 Fig. 2의 크롭 · 쪽 그림 · 캡션 모두 있음. 회복 식과 백분율은 크롭 곡선이 아니라 p.2–3 쪽 그림의 인쇄 본문에서 확인. 손 크롭 · 다시 자른 것 없음. -->
# 누른 채의 높이 \(H_c\)와 탈형 1분 뒤 두께 \(H\)로 잰 축방향 탄성 회복 — 250 MPa에서 phenacetin 8.0%, magnesium carbonate 4.3%, sodium chloride <2%; 앞의 두 재료는 더 높은 압력에서 비표면적이 다시 늘지만 전분 결합제를 쓰면 재증가가 사라지고 압분체 파쇄 강도가 높아진다 — Armstrong · Haines-Nutt (Powder Technology, 1974)

> slug `armstrong1974_elastic_recovery_surface_area_compacted_powders` · DOI `[미확인]` · type `실험 · 금형 분말 압축 · 부하 중 높이와 탈형 후 두께 · 질소 흡착 비표면적 · 붕해 입도 · 압분체 파쇄 강도` · PDF `0b04cdbd-3._Elastic_recovery_and_surface_area_changes_in_compacted_powder_systems.pdf` · digested `2026-11-30` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-30 · 메인 세션 대조 전
>
> **원제**: Elastic Recovery and Surface Area Changes in Compacted Powder Systems
> **저자 · 소속**: N.A. ARMSTRONG and R.F. HAINES-NUTT* — Welsh School of Pharmacy, University of Wales Institute of Science and Technology, Cathays Park, Cardiff (Gt. Britain). *Present address: Beecham Research Laboratories, Clarendon Road, Worthing, Gt. Britain. · *Powder Technology*, **9** (1974) 287–290 · DOI 원문 미표기 [미확인].
> **이웃 카드 (링크만)**: [`horst2025`](horst2025.md)
> **절대값 전이**: 안 된다 — 제약 분말 압분체의 **탈형 후** 두께 회복·흡착면·파쇄 하중이다. 옮길 수 있는 것은 높이의 분모와 측정 시점, 구속 조건을 명시하는 보고법이지 LPSCl·NCM의 물성이나 금형 안 판 간격의 회복값이 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**우리 DEM에서 최대 부하 때의 판 간격은 \(H_c\)에 대응할 수 있지만, 탈압 끝의 판 간격은 그 자체로 \(H\)가 아니다.** Armstrong–Haines-Nutt의 \(H\)는 판을 물린 위치가 아니라 **금형에서 꺼낸 압분체 자체를 1분 뒤 다시 잰 두께**다 [인쇄 p.1–2, Method, 무번호 식].

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 무엇을 기준으로 몇 % 돌아왔다고 하는가? | \(100(H-H_c)/H_c\). 분모는 누르기 전 충전 높이도, 탈형 후 두께도 아닌 **해당 압력에서 누른 채 잰 높이**. 금형 내 탈압과 탈형 후 회복을 분리 측정하지 않았다. | [인쇄] p.1–2, Method |
| 압력에 따라 얼마나 돌아왔는가? | 회복률의 명시 압력점은 **250 MN m⁻²**: phenacetin **8.0%**, magnesium carbonate **4.3%**, NaCl **<2%**. 압력을 훑은 Fig. 1–4의 세로축은 회복률이 아니다. | [인쇄] p.3, 왼쪽 열; 측정 하한 p.2 |
| 높은 압력에서 왜 비표면적이 다시 증가하는가? | 앞의 두 재료만 약 **250 MN m⁻² 초과**에서 재증가. Mg carbonate는 그 구간에서 붕해 후 기하평균 지름도 커진다. 저자는 평균 입경 감소보다 **감압 때 입자가 벌어져 질소가 접근할 수 있는 면이 늘어나는 것**으로 해석했다. | [인쇄] p.2–3; [판독] Fig. 1–2, §3 |
| 결합제가 있으면? | 전분으로 과립화하면 회복률은 phenacetin **3.6%**, Mg carbonate **<2%**로 낮아지고 비표면적의 고압 재증가는 없어지며, 같은 재료·비슷한 압력에서 파쇄 강도는 커진다. | [인쇄] p.3–4; [판독] Fig. 3–4, §3 |

⛔ **한정어**: 1분은 *압축력 제거 후*가 아니라 *탈형 후* 시간을 잰 기준이다. `<2%`는 영이 아니라 이 방법으로 정량할 수 없는 구간이다. 흡착면 변화는 기공률·접촉면적·균열면을 직접 측정한 결과가 아니다.

## 0-1. ★ 고른 의도 대조

선정 근거 = 후보 표 밖 N-160 · `p3_wishlist` #152: “in-die / out-of-die 탄성 회복 기준과 측정 시점의 원 방법 (horst2025 카드 §3-3 · §6 · 식 (5) 의 ref [23]) · DEM 탈압 (언로딩) 보고 정의”.

| 의도의 문장 · 덧붙임 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| in-die / out-of-die 기준과 측정 시점의 원 방법 | **채움** | \(H_c\) = 하중을 가한 금형 안, \(H\) = 탈형 1분 뒤 금형 밖. 같은 선형 버니어로 측정. \(100(H-H_c)/H_c\) [인쇄 p.1–2]. **두 상태로 만든 회복률 하나**이며, 금형 안 회복률과 밖에서 추가로 일어난 회복률 두 개를 준 것은 아니다. |
| DEM 탈압 보고 정의 · 판 간격과의 대응 | **채움 (측정 정의), DEM 자체는 없음** | 두 판이 시편 양단을 짚을 때에만 판 간격이 높이를 대신한다. 금형 벽이 남은 채 축력이 사라진 상태와 탈형 후 상태를 구분하는 보고식을 §6에 둔다 [카드 제안; 근거 p.1–2]. |
| 압력별 회복 | **일부** | 본문이 압력을 명시한 세 재료 비교는 250 MN m⁻² 한 점 [인쇄 p.3]. 전분 값은 이 비교에 이어 나오며 압력을 다시 쓰지 않는다. 연속적인 \(R(P)\)나 언로딩 곡선은 없음. |
| 표면적 증가 → 감소 → 고압 재증가 · 결합제 · 파쇄 강도 | **채움** | 전분 없는 phenacetin과 Mg carbonate에서 세 구간, NaCl에서는 마지막 구간 없음. 전분 과립은 두 재료 모두 재증가 없음; 압분체 파쇄 하중은 전분 사용 시 더 큼 [인쇄 p.2–4; Fig. 1–4]. 전분은 **6% w/v 점액**으로 투입한 것이지 건조 정제의 전분 질량분율이 6%라는 뜻이 아니다 [인쇄 p.1]. |
| `horst2025`의 2차 인용과 일치하는가? | **원 방법 확인 · 이웃 카드 문면 대조 보류** | [F]가 가리킨 위치는 §3-3 · §6 · 식 (5)의 ref [23]. **이 논문 식은 무번호**다 [인쇄 p.2]. 이웃 카드의 식·기호·종료 상태 문장이 첨부되지 않아 일치 또는 오인용으로 판정하지 않는다. 대조할 것은 분모 \(H_c\), 탈형 여부, 1분의 기점이다. |

## 1. 한 줄 요약

압축 압력을 높였을 때 생기는 비표면적의 **첫 증가**는 입자 미세화와 양립하지만 **두 번째 증가**는 Mg carbonate 평균 입경의 감소로 설명되지 않는다. 저자는 탈형 두께 회복이 큰 재료에서만 두 번째 증가가 나타나고, 전분을 쓰면 회복과 재증가가 함께 억제되는 것을 입자 사이가 다시 벌어진다는 해석의 근거로 삼았다 [인쇄 p.1–4; Fig. 1–4].

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| N.A. Armstrong · R.F. Haines-Nutt | *Powder Technology*, **9** (1974) 287–290 | 원문에 없음 [미확인] | phenacetin · heavy magnesium carbonate · sodium chloride; 앞의 두 재료에 starch granulation 대조군 | 실제 입체 압분체 실험. 유압 프레스 가압 → 부하 중/탈형 후 높이 비교; 압분체와 그 붕해 입자 분석. 계산 모델 없음. |

첫 쪽 서지·일자 [인쇄 p.1]: “Received December 8, 1972; accepted November 8, 1973”. [F]의 서지 메모와 제목·저자·권·연도·쪽 일치. [F]의 메인 세션 중복 기록은 제목 검색 0건·`horst2025`에서 인용만; 이 실행에서 **정본 확인 못 함 (API)**.

## 3. 핵심 수치

### 3-1. 축방향 회복 — 직접 인쇄된 값

\[
R_{\rm axial}=\frac{H-H_c}{H_c}\times100\%.
\]
[인쇄 p.1–2, Method, 무번호 식]. \(H_c\)는 압축 중 높이, \(H\)는 탈형 1분 후 두께. [카드 산술] 압력 단위는 \(1\ \mathrm{MN\,m^{-2}}=10^6\ \mathrm{Pa}=1\ \mathrm{MPa}\); 아래 그림 표의 압력은 MPa로 표기한다.

| 재료 | 전분 없는 기준 | 전분 과립 | 근거와 해석 |
|---|---:|---:|---|
| Phenacetin | 8.0% | 3.6% | [인쇄 p.3] 기준군은 250 MN m⁻². 기준군도 물로 만든 과립이다 [인쇄 p.1]. 전분 사용으로 \(8.0-3.6=4.4\) %p 감소 [카드 산술]. |
| Heavy magnesium carbonate | 4.3% | <2% | [인쇄 p.3] 같은 기준 압력. 감소폭은 \(4.3-2.0=2.3\) %p **초과**로만 말할 수 있다 [카드 산술]. |
| Sodium chloride | <2% | 시험 보고 없음 | [인쇄 p.2–3] 같은 기준 압력. 비표면적의 고압 재증가가 없는 대조 재료. |

전분군의 “3.6% and less than 2% respectively” [인쇄 p.3 오른쪽 열]는 **phenacetin, magnesium carbonate** 순서다. 같은 문단 아래의 파쇄 강도 설명은 재료를 반대 순서로 열거하므로 뒤 문장의 순서로 회복률을 배정하면 안 된다. 전분군 수치는 위 압력점과의 비교 문맥에 있으나 그 문장에 별도 압력 표기는 없다. 원 논문에는 개별 \(H_c,H\)의 mm 값, 압력별 회복률 표, 회복 시간 이력은 없다.

### 3-2. Fig. 1 — 전분 없는 세 재료의 압축 압력 대 비표면적

**판독법** [판독 p.2, Fig. 1 크롭]: 아래는 `(압축 압력 MPa, 비표면적 m²/g)`의 근삿값. 가로 인접 눈금 간격 100 MPa, 세로는 절단축의 아래·위 구간 **각각** 1 m²/g 간격에서 기호 중심을 보간했다. 보통 가로 ±5 MPa, 세로 아래 ±0.05, 위 ±0.1 m²/g 정도의 **읽기 오차**다. 축 밖 끝이나 선의 완만한 극점은 기호보다 부정확하다. 실험 표준편차를 뜻하지 않는다.

| 계열 (캡션) | 시작 → 극점 → 끝 [판독] | 읽을 점 |
|---|---|---|
| ○ NaCl | `(≈0, 0.24)` → `(≈65, 0.53)` → `(≈125, 0.45)` → `(≈245, 0.35)` → `(≈365, 0.35)` | 낮은 압력의 작은 봉우리 뒤 감소·거의 평탄. 높은 압력에서 두 번째 상승 가지가 없다. |
| × Phenacetin | `(≈0, 0.55)` → `(≈65, 1.05)` → `(≈125, 1.53)`; 125–190 MPa 사이 완만한 봉우리 **≈1.6–1.7** → `(≈250, 1.06)` → `(≈300, 1.57)` → `(≈365, 1.90)` → 마지막 `>400, ≈1.97` | 첫 봉우리와 고압 가지 사이 골이 분명하다. 끝 기호는 400 눈금 밖이어서 정확한 압력점을 만들지 않는다. |
| △ Mg carbonate | `(≈0, 9.35)` → `(≈65, 11.7)` → `(≈120, 12.1)` → `(≈190, 11.1)` → `(≈245, 10.9)` → `(≈300, 11.4)` → `(≈360, 12.5)` | 그려진 선의 골은 약 225–250 MPa, 10.9 m²/g 부근. 마지막 측정 기호는 첫 봉우리보다 높다. |

[인쇄 p.2] 저자 표현은 “at pressures greater than **about** 250 MNm⁻²”. 이는 고압 가지를 가리키는 근사 압력이지 모든 재료에 공통인 임계압력이나 회복이 처음 생기는 압력이 아니다. 세로축의 생략 구간을 가로질러 선 사이 거리로 재료 간 비를 읽지 않는다.

### 3-3. Fig. 2 — Mg carbonate 압분체를 붕해시킨 뒤의 기하평균 지름

[인쇄 p.2–3] Coulter counter로 얻은 누적 초과입도 곡선을 로그–확률 축에 놓고 기하평균 지름을 도출했다. 본문 서술은 **약 125 MN m⁻² 아래에서 감소, 125–400 MN m⁻²에서 증가**. 가압 중 금형 안에서 같은 입자를 추적한 것이 아니다.

[판독 p.2, Fig. 2 크롭] 가로 눈금은 100 MPa 간격(기호 중심 약 ±5 MPa). 세로축 제목은 `Geometric mean diameter (μm)`이지만 **세로 눈금의 숫자가 보이지 않는다**. 따라서 절대 μm 값 대신, 아래 가로축으로부터의 높이를 세로 한 눈금 간격 단위로 읽었다(약 ±0.05눈금; 입경비도 아님).

| 압력 기호 위치 [판독] | ≈0 | ≈60–65 | ≈125 | ≈195 | ≈300 | ≈365 MPa |
|---|---:|---:|---:|---:|---:|---:|
| 세로 위치 (눈금 간격 수) | 3.60 | 1.40 | 0.98 | 2.16 | 3.76 | 4.52 |

초기 급감 → 약 125 MPa 기호 부근의 바닥 → 고압에서 시작점보다 위로 올라간다. **Fig. 1에서 흡착면이 다시 커지는 구간에 Fig. 2의 평균 지름은 작아지지 않는다.** 이 반증은 Mg carbonate의 *평균 입경 감소설*에 대한 것이지, 모든 재료의 모든 국소 파쇄가 없었다는 증거가 아니다. 본문 상한 400과 마지막 가시 기호 약 365 MPa 사이의 차이는 §11에 보존한다.

### 3-4. Fig. 3 — 전분으로 과립화한 뒤 비표면적의 두 번째 상승이 사라진다

[판독 p.3, Fig. 3 크롭] `(MPa, m²/g)`; 가로 100 MPa 인접 눈금, 세로는 절단축 양쪽에서 곡선 가까이의 1 m²/g 눈금을 사용. 가로 약 ±5 MPa, 아래 곡선 ±0.05, 위 곡선 ±0.1 m²/g. 왼쪽에서 기호가 분명하지 않은 곳은 선의 시작으로 읽었다.

| 계열 | 시작 · 봉우리 · 고압 가지 [판독] |
|---|---|
| × Phenacetin + starch | 왼쪽 끝 `(≈0–10, 1.0)` → `(≈65, 1.36)` → `(≈125, 1.55)` → 봉우리 `(≈180, 1.6)` → `(≈250, 1.40)` → `(≈305, 1.17)` → `(≈370, 1.08)`. Fig. 1의 250 MPa 이후 상승과 반대로 감소한다. |
| △ Mg carbonate + starch | `(≈0–5, 7.75)` → `(≈65, 9.3)` → `(≈120, 10.2)` → `(≈175, 11.0)` → 약 180–250 MPa에 걸친 넓은 봉우리 `≈11.1` → `(≈305, 10.4)` → `(≈370, 9.0)`. 끝까지 두 번째 상승이 없다. |

전분의 효과를 “어느 압력에서나 절대 비표면적이 더 작다”로 바꾸면 안 된다. 예컨대 phenacetin 기준군의 골 약 1.06과 전분군 약 1.40 m²/g은 오히려 후자가 크다 [판독 p.2–3, Fig. 1·3, 약 250 MPa; 오차 §3-2·3-4]. 저자의 비교 대상은 **곡선 형태와 회복률**이다.

### 3-5. Fig. 4 — 압분체 파쇄 강도: 결합제 효과와 압력 효과는 다르다

[인쇄 p.2] 압분체 적어도 **10개**의 평균을 Erweka hardness tester로 측정. [판독 p.3, Fig. 4 크롭] `(압축 압력 MPa, crushing strength kg)`; 가로 눈금 100 MPa, 세로 2 kg 간격으로 보간, 보통 약 ±5 MPa·±0.2 kg. 세로축의 `kg`는 원문 표기 그대로이며 응력 단위로 바꾸지 않았다.

| 계열 | 특징점 [판독] | 압력에 대한 방향 |
|---|---|---|
| △ Mg carbonate | `(≈60, 4.0)` → `(≈130, 10.0)`; 선은 이후 14 kg 눈금을 넘어선다. | 보이는 구간에서 가파르게 증가. 선의 위쪽 끝을 측정 기호로 세지 않는다. |
| □ Mg carbonate + starch | `(≈60, 6.8)` → `≈130–135 MPa에서 14 kg 눈금 바로 위`(≈14.3 kg, 마지막 2 kg 눈금 간격 기준 약 ±0.3 kg). | 같은 압력 부근에서 △보다 높다. 높은 압력 전체의 수치를 이 짧은 선으로 외삽할 수 없다. |
| × Phenacetin | `(≈60, 2.2)` → `(≈125, 2.0)` → `(≈185, 1.8)` → `(≈240, 1.55)` → `(≈315, 1.0)` → `(≈370, 0.6)`; 마지막 400 MPa 바로 밖에서 약 0.5 kg. | 압력을 올려도 강해지지 않고 감소. 고압 끝에서는 낮고 완만하다. |
| ○ Phenacetin + starch | `(≈60, 6.0)` → 봉우리 `(≈125–135, 9.0)` → `(≈190, 8.2)` → `(≈245, 4.8)` → `(≈310, 3.0)` → `(≈370, 1.7)`. | 전분 없는 ×보다 높지만, **전분군 자체도** 봉우리 뒤에는 압력을 올릴수록 약해진다. |

곡선 간 교차도 비교 짝을 가려야 한다. △ Mg carbonate와 ○ phenacetin + starch는 약 115–120 MPa, 9 kg 부근에서 교차한다 [판독 p.3, Fig. 4, 선 교점 약 ±5 MPa·±0.3 kg]. 이는 서로 다른 재료의 교차다. 저자의 결합제 결론은 **같은 재료의 □ 대 △, ○ 대 ×**에서 나온다 [인쇄 p.3–4].

## 4. ★ 방법

### 4-1. 시편과 프레스

| 항목 | 절차 · 위치 | 해석할 때 필요한 조건 |
|---|---|---|
| Phenacetin 기준군 | “Phenacetin was recrystallised from industrial methylated spirit.” 입도 **120–355 μm**, 물 **30% by weight**와 혼합, **2 mm** 망 통과, **2 h at 50°** 건조, **355–500 μm** 과립 사용 [인쇄 p.1, Materials]. | 원입자와 가압 전 과립의 크기가 다르다. `50°`는 건조 조건이지 가압 시험 온도가 아니다. |
| Mg carbonate · NaCl | “Heavy magnesium carbonate and sodium chloride (nominal size 355 - 710 μm) were dried to constant weight before use.” [인쇄 p.1] | 원문의 명목 입도 괄호는 sodium chloride 바로 뒤에 있다. Mg carbonate의 별도 원입도 범위라고 단정하지 않는다. |
| 전분군 | “Magnesium carbonate - starch and phenacetin - starch granulations were prepared as above, replacing the water with a 6% w/v starch mucilage.” [인쇄 p.1] | 결합제 용액 농도와 최종 건조 고형분 조성은 다른 양이다. NaCl + starch 시험은 보고되지 않았다. |
| 가압 · 높이 | “Compacts were prepared on an Apex model A14 hydraulic press.” “Full details are given elsewhere [3].” [인쇄 p.1, Method] 프레스에 선형 버니어 장착 → 해당 압력 부하 중 \(H_c\) 측정 → 탈압·탈형 → **탈형 1분 뒤** 같은 눈금으로 \(H\) 측정 [인쇄 p.1–2]. | 금형 지름, 초기 충전 높이·질량, 벽 재질·윤활, 가압·감압 속도, 최대하중 유지시간, 배출에 걸린 시간, 시험 온도 [미확인]. |
| 회복 완료 및 감도 | “The elastic recovery process was shown to be complete within one minute, in agreement with the work of Anmo et al. [5].” “This method did not permit the measurement of elastic recovery values of less than 2%.” [인쇄 p.2] | 저자들이 이 방법·재료에서 보고한 완료 시간과 감도. 시간 분해 데이터나 일반적인 평형 판정식은 아니다. |

### 4-2. 가압 후 서로 다른 세 관측량

- **파쇄 강도**: “The mean crushing strength of at least 10 compacts was measured with an Erweka hardness tester, model TBT.” [인쇄 p.2, Measurement of compact properties]. 결과는 압분체를 깨는 시험의 평균 하중이다. 입자 하나의 파괴 응력이나 압입 경도가 아니다.
- **비표면적**: “Surface area was measured by a low temperature nitrogen adsorption method, using a Perkin Elmer Shell Sorptometer, Model 212D.” [인쇄 p.2]. 흡착질이 접근한 단위 질량당 면적. “Full details are described elsewhere [3].” [인쇄 p.2]. 이 원문은 흡착 분석식·시료 전처리의 세부 수치를 주지 않는다.
- **붕해 후 입도**: “Particle size analyses of disintegrated magnesium carbonate compacts were carried out on a Coulter counter, Model A, fitted with a 200 μm orifice tube.” “This technique is described fully elsewhere [2].” [인쇄 p.2]. 가압 압력이 다른 압분체를 구성 입자로 붕해시켜 측정했다. 누적 초과입도 곡선 → 로그–확률 작도 → 기하평균 지름 [인쇄 p.2–3]. 오리피스 **200 μm**는 입자의 측정 지름이 아니다.
- 탈형 후 **1분**은 두께 측정에 명시된 시점이다 [인쇄 p.1–2]. 파쇄 시험·흡착 시험·붕해 시험도 그 시각에 했는지는 [미확인].

### 4-3. 이 묶음의 네 질문

| 질문 | 해당 여부 · 원문 근거 |
|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 직접 말하는가? | **없음.** “A number of substances of differing elastic recoveries were compacted and those properties of the compact which might be expected to be influenced by elastic recovery examined, e.g. crushing strength, surface area and particle size.” [p.1, Introduction] 실험 목적 문장이지 DEM 한계 문장이 아니다. |
| (ii) 입자의 소성·큰 변형을 계산하는 어려움, 우회, 비용은? | **계산하지 않았다.** “Alternatively, when the compressing force is removed, elasticity may cause separation of the individual particles in the compact, thus permitting increased access of adsorbate during surface area determination.” [p.2] 물리적 가설이지 접촉 법칙이 아니다. 격자·요소·입자 수·피팅·계산 비용 없음. |
| (iii) 2D인가 3D인가, 차원 전이 발언은? | 실물 입체 압분체이며 버니어가 읽은 것은 축방향 길이 하나다. “The press was fitted with a linear vernier scale so that the height of the tablet under compression could be measured (\(H_c\)).” [p.1] 2D/3D 계산·차원 전이·등방 부피 회복 가정에 관한 원문 발언 없음. |
| (iv) 탈압을 다루는가? | **다룬다.** “One minute after extrusion from the die, the thickness was measured again (\(H\)) using the same vernier scale.” [p.1–2] 하중 중 → 탈형 후의 두 종점을 측정한다. 하중을 내리는 도중의 힘–변위 관계, 축력 영점의 금형 내 높이, 방사 방향 회복은 측정하지 않았다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.2 · 압축 압력 대 비표면적. ○ NaCl, × phenacetin, △ Mg carbonate. 절단축. | 고압 재증가가 있는 두 재료와 없는 NaCl 대조; 회복률 곡선과 구별. |
| Fig. 2 · `fig_2.png` | p.2 · 압력별 Mg carbonate 압분체를 붕해시킨 입자의 기하평균 지름. 여기서 ×는 Mg carbonate 단일 계열. | 재증가 구간의 평균 입경 감소설 검사. 세로 숫자 없는 스캔에서 μm 절대값 생성 금지. |
| Fig. 3 · `fig_3.png` | p.3 · 전분 과립화 후의 비표면적. × phenacetin, △ Mg carbonate. 절단축. | Fig. 1과 같은 재료끼리 비교해 고압 가지의 방향을 확인. |
| Fig. 4 · `fig_4.png` | p.3 · 파쇄 강도. △ Mg carbonate, □ Mg carbonate + starch, × phenacetin, ○ phenacetin + starch. | 같은 압력에서 결합제 유무를 짝지어 비교. 가압에 따른 강도 변화와 구별. |

## 6. Post-processing ★

**원저자의 처리** [인쇄 p.1–3]: 압력마다 부하 중 두께를 분모로 삼아 탈형 후 축방향 두께 증가를 백분율로 계산한다. 예를 들어 \(R=8.0\%\)이면 \(H/H_c=1+8.0/100=1.080\) [카드 산술; phenacetin, p.3]. 이 값은 입자 재료의 탄성 변형률이나, 처음 느슨하게 채운 높이까지 회복한 분율이 아니다. 비표면적·기하평균 지름·평균 파쇄 강도는 각각 따로 처리한 측정량이다.

**DEM 보고로 옮기는 법** [카드 제안; 원 방법의 근거 p.1–2]:

| 상태 | 기록할 길이 | 판 간격이 시편 높이를 뜻하는 조건 |
|---|---|---|
| 해당 압력 부하 중 | \(h_c\): 눌린 시편의 축높이 | 두 판이 시편 양단에 접촉하면 그때의 간격으로 \(H_c\)를 대응시킬 수 있다. |
| 축력 제거, 금형 벽 유지 | \(h_{0,\mathrm{in}}\): 미리 정한 잔류 축력 기준에 도달한 금형 내 시편 높이 | 접촉·벽 구속·영점 판정 기준을 기록한다. 판이 먼저 떨어졌으면 이동한 판의 좌표 대신 시편 상·하단으로 높이를 잰다. |
| 탈형 후 지정 시각 | \(h_{\mathrm{out}}(t)\): 벽 구속도 없앤 뒤의 시편 자체 두께 | 원문과 대응하는 끝점은 \(t=\) **탈형 후 1분**. 계산에 물리적 시간 대응이 없으면 ‘탈형 후 평형’처럼 실제 쓴 조건을 쓰고 1분 실험값과 동일시하지 않는다. |

같은 분모를 유지하면 두 구간을 구분해 보고할 수 있다 [카드 산술 · 정의 분해]:
\[
R_{\rm in}=100\frac{h_{0,\rm in}-h_c}{h_c},\qquad
\Delta R_{\rm out|c}=100\frac{h_{\rm out}(t)-h_{0,\rm in}}{h_c},\qquad
R_{\rm total}(t)=R_{\rm in}+\Delta R_{\rm out|c}
                =100\frac{h_{\rm out}(t)-h_c}{h_c}.
\]
Armstrong–Haines-Nutt에 직접 대응하는 것은 **마지막 총량**이다. 중간 상태 \(h_{0,\mathrm{in}}\)는 이 논문에 없어 두 기여를 역산할 수 없다. 시편이 판에서 떨어진 뒤 생긴 빈 간격까지 넣으면 자유 공간을 재료의 회복으로 세게 된다. 금형을 없애지 않은 계산이라면 \(R_{\rm in}\)까지만 보고해도 되며, 그 값을 out-of-die라고 부르지 않는다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 비교 항목 | 이 논문 쪽의 값 · 위치 · 조건 |
|---|---|
| 하중 상태와 측정 시각 | \(H_c\) 부하 중 금형 내 → \(H\) 탈형 1분 후 금형 밖, 같은 버니어; 분모 \(H_c\) [인쇄 p.1–2]. |
| 축방향 회복 | 250 MN m⁻²에서 phenacetin 8.0%, Mg carbonate 4.3%, NaCl <2%; 전분군은 각각 phenacetin 3.6%, Mg carbonate <2% (압력 재기재 없음) [인쇄 p.3]. |
| 감도 | 2% 미만 정량 불가 [인쇄 p.2]. |
| 구조 변화의 보조 관측량 | 고압에서 흡착 비표면적 재증가 여부: 전분 없는 phenacetin·Mg carbonate만 해당 [인쇄 p.2–3; Fig. 1·3]. Mg carbonate 붕해 후 기하평균 지름은 그 구간에서 증가 [인쇄 p.3; Fig. 2]. |
| 기계적 결과 | 적어도 10개 압분체 평균 파쇄 강도 [인쇄 p.2]. 전분군이 더 크되 압력에 따른 방향은 재료별로 다름 [판독 p.3, Fig. 4, §3-5]. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

우리 쪽 고정 기준([B], 논문값 아님): 순수 SE 기공률 **10–13%**, LPSCl 진밀도 **1.64 g/cm³**. 우리 DEM의 **18배 연화·\(E_{\rm eff}=1.35\) GPa**는 재배열·입계 미끄럼·미세 파괴 등 생략한 입상 기전을 포함한 유효값이며 **Heckel \(P_y=138\) MPa**와도 다른 양이다. 우리 MPM의 **\(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\)** 역시 이 논문 파쇄 하중이나 회복률과 직접 비교할 물성 세트가 아니다. 이 실험에는 위 기준과 나란히 놓을 SE 기공률·진밀도·영률·항복값이 없다.

| 계획의 자리 | 가져올 것 | 못 주는 것 · 한정어 |
|---|---|---|
| **단계 0** | 결과 전에 ‘부하 중 / 금형 내 축력 제거 / 탈형 후’를 분리하고 각 높이의 분모·측정 시각·감도를 기록 [p.1–2; §6]. | 기공 연산자나 기공률 기준 자체는 없다. |
| **단계 6 · 조건 R4 · 후보 D0** | DEM 탈압 결과에 축방향 회복률을 붙일 때 원문의 총 회복과 금형 안 회복을 구분한다. 같은 표기 규칙을 MPM 결과에도 쓸 수 있다. | \(8.0\%\)·\(4.3\%\) [인쇄 p.3]는 약제 분말의 외부 비교 사례이지, 어느 모델의 LPSCl 회복 목표도 아니다. 언로딩 기울기나 접촉 매개변수를 주지 않는다. |
| **U4 · 조건 R2** | 판 분리 단위 시험에서 접촉이 끊긴 뒤의 판 이동을 시편 높이로 세지 않는지 확인 [카드 제안; 근거 p.1–2의 *tablet thickness*]. | 미끄럼 법칙·분리력·잔류 축력 허용값을 측정하지 않았다. |
| **단계 7** | 표면 관련 지표가 바뀌면 입도와 접근성을 따로 검사한다. Mg carbonate의 흡착면과 붕해 후 평균 입경이 고압에서 함께 증가한 것이 그 이유다 [p.2–3, Fig. 1–2]. | 흡착면은 AM 피복률·이온/전자 전도도·연결 접촉면이 아니다. |
| **결과 전 대조 항목** | \(R_{\rm axial}\)과 함께 부하 압력·시편 경계·탈형 여부·기준 시각을 표시한다. 같은 정의로 얻은 **자체 실험**과 모델별로 대조한다. | DEM과 MPM을 서로에게 맞추지 않는다. 같은 실험에 대해 일치하면 교차검증, 어긋나면 두 모델이 놓치는 회복량의 차이를 정량화한다. |
| **직접 근거 없음** | 단계 1·2·3·4·5; 후보 A′-0·A·A′·B·C·C′·M0; U0·U1·U2·U3·U5·U6; 조건 R1·R3·R5·R6·R7. | 다물체 알고리즘, 입자별 소성 형상, 강체 AM 하중 분담·파괴, 재료 피팅·해상도 시험 없음. 입도 변화는 관측했지만 단입자 파괴 시험은 아니다. |

**분업에 비추어**: 이 논문은 두 모델 어느 쪽도 실행하지 않았다. DEM이 맡는 접촉망 수송·퍼콜레이션·충전·힘 사슬·파괴를 직접 측정하지 않았고, MPM이 맡는 소성 형상·부피 보존 공극 채움·응력 및 변형률 장도 측정하지 않았다. 양쪽이 공유할 수 있는 것은 **시편 수준 축높이의 관측 정의**다. 두 모델 공통의 기공·Heckel 곡선은 이 논문에 없다.

## 9. 적용 인사이트

1. **탈압 결과표의 열을 먼저 정한다.** `부하 압력 | h_c | 잔류 축력 기준 | 금형 벽 유무 | 끝 높이를 잰 대상 | 탈형 후 경과시간 | R_axial`. 판 좌표만 저장해 두면 나중에 시편 분리 이후의 두께를 복원할 수 없다 [카드 제안; p.1–2].
2. **검출 하한은 부등호째 보존한다.** NaCl 또는 Mg carbonate + starch를 회복률 0으로 입력하지 않는다. 이 논문의 방법으로는 두 시료의 `<2%` 사이에 순위를 줄 수도 없다 [인쇄 p.2–3].
3. **파쇄와 접촉 분리를 구분할 독립 관측량을 둔다.** 면적 증가만으로 파쇄를 선언하지 말고 입도 변화와 함께 본다. 여기서는 고압에서 Mg carbonate의 기하평균 지름이 오히려 커진다 [p.2–3, Fig. 1–2]. 결합제 대조군을 쓸 때에도 ‘같은 재료·같은 압력’에서 비교해야 한다 [Fig. 3–4].

## 10. 인용 가능 문장

아래는 원문의 문장 또는 인용부호 안의 연속 구절이다. **관측**, **저자 기전 해석**, **방법 한계**를 구분했다.

| 용도 | 영어 원문 | 위치 |
|---|---|---|
| 기준 높이 | “The press was fitted with a linear vernier scale so that the height of the tablet under compression could be measured (\(H_c\)).” | p.1, Method |
| 끝 높이·시각 | “One minute after extrusion from the die, the thickness was measured again (\(H\)) using the same vernier scale.” | p.1–2 |
| 분모 | “The elastic recovery on removal of the compressing force is calculated by the formula \([(H-H_c)/H_c]\times100\%\).” | p.2 |
| 완료와 하한 | “The elastic recovery process was shown to be complete within one minute, in agreement with the work of Anmo et al. [5].” / “This method did not permit the measurement of elastic recovery values of less than 2%.” | p.2 |
| 비표면적 관측 | “Both phenacetin and magnesium carbonate show, with increased compaction pressure, a rise in surface area, followed by a fall, followed by a second rise at pressures greater than about 250 MNm⁻².” | p.2, Results and Discussion |
| 음성 대조 | “Sodium chloride, on the other hand, shows no such second rise.” | p.2 |
| 저압 쪽 대안 | “Surface area may increase due to a reduction in the particle size of the system, due to attrition” | p.2 |
| 고압 쪽 가설 | “Alternatively, when the compressing force is removed, elasticity may cause separation of the individual particles in the compact, thus permitting increased access of adsorbate during surface area determination.” | p.2 |
| 입경에 대한 판단 | “This shows that the increase in surface area at pressures above 250 MNm⁻² cannot be due to a diminution in mean particle size.” | p.3, Fig. 2 논의 |
| 회복률 비교 | “The elastic recovery of the three substances used in this study compressed at 250 MNm⁻² are phenacetin 8.0%, magnesium carbonate 4.3% and sodium chloride less than 2%.” | p.3 |
| 다공성에 대한 저자의 추정 | “The relatively high porosity of magnesium carbonate, as determined by the method of Pechukas and Gage [6], probably accounts for this substance having a somewhat lower elastic recovery than phenacetin.” | p.3; **probably**에 유의 |
| 전분 대조의 관측 | “the rise in surface area due to elastic recovery is now absent, and the experimentally determined values of elastic recovery are reduced to 3.6% and less than 2% respectively.” | p.3, Fig. 3 논의 |
| 강도 비교 | “in the presence of starch the crushing strength is increased (Fig. 4).” | p.3–4 |
| 결합제 역할의 해석 | “This finding suggests that one of the roles of the granulating agent in tablet formation is to provide a resistance to the elastic recovery forces which occur when the compressing force is removed.” | p.4; **suggests**, **one of the roles** |

**보고서용 요지**: “Armstrong과 Haines-Nutt는 압축 중 높이 대비 탈형 1분 후 두께 증가를 축방향 탄성 회복으로 보고했다. 따라서 금형 구속을 유지한 탈압 계산의 판 간격만으로 그 관측량을 재현했다고 할 수 없다.” 첫 문장은 [인쇄 p.1–2], 둘째는 [카드 판정]이다.

## 11. 주의/한계

- **원문 내부 불일치 — Fig. 2의 상한.** 본문은 “125 - 400 MNm⁻², the highest pressure studied (Fig. 2)” [인쇄 p.3]라고 쓰지만, 마지막 보이는 ×는 300·400 눈금 사이의 약 0.65 지점 [판독 p.2, Fig. 2, 약 ±5 MPa]이다. [카드 산술] \(300+0.65(400-300)\simeq365\) MPa, 서술 상한과 약 \(400-365=35\) MPa 차이. 400 MPa의 기호나 지름값을 보충하지 않는다. 본문 구간과 그림의 마지막 보이는 점을 따로 인용한다.
- **원문 내부 눈금 표기 주의 — Fig. 3.** 위 곡선 쪽 7·8·9·10·11은 등간격인데 그다음 같은 간격 표지는 스캔에서 `13`처럼 보인다 [p.3, Fig. 3]. 그대로 읽으면 \(13-11=2\)로 바로 아래의 \(11-10=1\)과 다르다 [카드 산술]. 원판 오기인지는 단정하지 않는다. §3-4의 봉우리는 확실한 10·11 눈금과 11 바로 위 기호로 읽었고 더 위의 숫자에 의존하지 않는다.
- **관측과 인과의 강도가 다르다.** 저자는 고압 재증가를 회복에 귀속한다 [p.1 Summary; p.2–3]. 근거는 재료별 회복률 차이, Mg carbonate 입경 추세, 전분군에서의 동반 변화다. 탈압 중 접촉 개방이나 흡착질의 침투 경로를 직접 영상화하지 않았고, 전분이 강도에 주는 영향을 회복 억제 기여분과 그 밖의 결합 기여분으로 나누지 않았다.
- **기공 안에서 수용되는 팽창**은 Mg carbonate가 phenacetin보다 작은 외형 회복을 보인다는 저자 설명이다 [p.3, refs [6–7]]. 기공률의 수치, 입자 안/사이 기공의 분율, 축·반경 변형률 분해는 없다. 두께 회복을 그대로 부피 회복으로 바꿀 수 없다.
- **물성의 종류를 보존한다.** Fig. 4의 `kg`는 압분체 파쇄 시험의 축이다. 시편 치수와 응력 환산식이 없어 일축 항복 강도·인장 강도·입자 경도로 환산할 수 없다. Fig. 2는 붕해 후 입도이며 Fig. 1·3은 질소 접근 가능 면적이지 입자 기하학적 총면적이 아니다.
- [인쇄 p.2] 파쇄 강도에만 최소 표본 수가 적혔다. 회복률·비표면적의 반복 수와 분산, 각 곡선의 통계 오차는 [미확인]. §3 판독 오차는 이를 대신하지 않는다.

## 12. 참고문헌 — 우리가 더 볼 것

서지는 원문 p.4의 목록 표기대로이며 DOI는 기재되지 않았다.

| 원문 ref | 서지 | 볼 이유 |
|---|---|---|
| [1] | T. Higuchi, A.M. Rao, L.W. Busse and J.V. Swintosky, The influence of degree of compression on properties of tablets, J. Am. Pharm. Assoc. Sci. Ed., 42 (1953) 194. | 이 논문이 대비한 초기 비표면적 증가·감소와 전분 과립 조건. |
| [2] | N.A. Armstrong and R.F. Haines-Nutt, The compaction of magnesium carbonate, J. Pharm. Pharmacol., 22 (1970) 8S. (원문 인쇄 = `8S` — 숫자 85 가 아니라 S 붙은 쪽 번호 [p.4 참고문헌 2]) | 붕해·입도 측정 절차와 저압 입경 변화. |
| [3] | N.A. Armstrong and R.V. Griffiths, Surface area changes in compacted powder systems, Pharm. Acta Helv., 45 (1970) 583. | 생략된 프레스·비표면적 측정 세부사항의 직접 지시처. |
| [4] | N.A. Armstrong and R.V. Griffiths, The effect of moisture on the flow properties and compression of phenacetin, paracetamol and dextrose monohydrate, Pharm. Acta Helv., 45 (1970) 693. | phenacetin의 고압 거동을 언급한 선행 연구. |
| [5] | T. Anmo, M. Washitake, K. Tatsuo and M. Naritome, Stress - relaxation studies on compaction of powders, Zakuzaigaku, 26 (1967) 267. | 회복이 1분 내 완료된다는 문장이 대조한 연구. |
| [6] | A. Pechukas and F.W. Gage, A method for determining the specific surface of small particles, Ind. Eng. Chem., 18 (1946) 370. | Mg carbonate 다공성 논의에서 지시한 측정 방법. |
| [7] | B.M. Butcher and C.H. Karnes, Dynamic compaction of porous iron, J. Appl. Phys., 40 (1969) 2967. | 회복 팽창 일부가 다공성 물질 내부에서 수용될 수 있다는 설명의 출처; 재료는 철. |

## 13. [미확인] 목록

- DOI, 금형·펀치 치수와 재질, 시편 질량·초기 충전 높이, 실제 \(H_c,H\)의 길이, 압분체 지름.
- 가압·탈압 속도, 유지시간, 축력 영점 판정, 벽 윤활·마찰, 압축력 제거부터 탈형까지의 시간, 가압·두께 측정 온도.
- 금형 안에서만 잰 무하중 두께, 탈형 직후 두께, 시간별·압력별 전체 회복 곡선, 금형 내/탈형 후 추가 회복의 분담.
- 전분 과립 회복률 측정 압력의 독립 표기, 건조 과립의 전분 질량분율, 각 재료 진밀도와 압력별 기공률.
- Fig. 2 세로 눈금의 절대 μm 값, 본문 400 MPa에 대응하는 기호; 상세 입도분포와 회복·흡착 결과의 반복 오차.
- 압분체 강도의 응력 환산 기하, 파쇄·흡착·입도 시험의 탈형 후 정확한 실시 시각.

## 🔗 관련 카드

- [`horst2025`](horst2025.md) — [F]에서 지목한 §3-3·§6·식 (5)의 ref [23] 원 방법. 연결 문구: **\(H_c\)는 부하 중, \(H\)는 탈형 1분 뒤, 분모는 \(H_c\); 금형 내 탈압만의 회복률은 별도 보고되지 않음**. 이웃 카드 문면 미첨부로 2차 인용 오류 판정은 보류한다.
- 같은 저자·같은 해 별도 카드: 정본 확인 못 함 (API). 새 slug나 상호 링크를 추정하지 않았다.

<!-- 끝 보고
slug armstrong1974_elastic_recovery_surface_area_compacted_powders · 카드 약 230줄 · 크롭 첨부로 본 4 / 안 본 0 · 다시 자름 0 · 식 크롭 0
INDEX_DEM 절 제안: 압밀 실험 기준 → 탈압·탈형 후 축방향 회복 정의
원문과 달랐던 서지: 없음 · DOI 원문 미표기
핵심 값: 100(H−H_c)/H_c, 탈형 1분 뒤; 250 MN m⁻²에서 8.0% / 4.3% / <2%; 전분군 3.6% / <2% [p.1–3]
카드 문제: Fig. 2 본문 상한 400 ↔ 마지막 가시 기호 ≈365 MPa; Fig. 3 상단 눈금 주의 · horst2025 문면 대조 보류
남은 [미확인]: 금형 내 무하중 높이 · 압력별 회복 곡선 · 금형 치수
못 한 것: 정본·이웃 카드 직접 대조, 파일·색인·비교 문서 수정, 커밋·push
comparison_vs_ours_DEM: 부하 중 높이 / 금형 내 축력 제거 높이 / 탈형 후 자유 두께와 시각을 분리
남의 카드에 넣을 🔗 관련 카드: [armstrong1974_elastic_recovery_surface_area_compacted_powders](armstrong1974_elastic_recovery_surface_area_compacted_powders.md) — horst2025 식 (5) ref [23]의 부하 중 기준 높이와 탈형 1분 후 두께
의도 대조: 채움 (원 측정·보고 정의; 압력별 회복률 곡선은 없음)
-->
- 이 논문을 인용한 카드 [메인 세션 연결 2026-11-30]: [`horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties`](horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties.md)
