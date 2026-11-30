<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `inoue2017_porous_electrode_structure_effective_ionic_electronic_conductivity`
본 카드 (꼴) = [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed. 이 논문 자체는 DEM 논문이 아니라 전극 영상 재구성·수송 계산·실험 논문이다.
쪽 표기: p.1–13 = PDF 쪽, 인쇄 쪽 = PDF 쪽 + 475 (476–488). SI 없음.
[인쇄] = 본문·식·그림 글자·캡션에 명시. [판독] = 첨부 크롭에서 눈금 사이를 보간한 근삿값(로그축은 로그 간격); ±는 판독 폭이지 실험 오차가 아니다. [카드 산술] = 원문 값으로 한 계산. [미확인] = 받은 원문에서 확정할 수 없음. 관측·저자 해석·카드 제안을 구별한다.
첨부로 본 크롭 = fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png, fig_8.png. 안 본 크롭 없음. 식·장치 조건은 본문/쪽 그림에서, 그래프 판독값은 해당 크롭에서 읽었다. 손 크롭·다시 자른 것 없음. -->

# LCO 양극의 이온 길은 탄소–바인더가 차지한 기공 목에서, 흑연 음극의 두께 방향 이온 길은 판상 입자의 배향에서 막힌다 — FIB-SEM 구조의 방향별 random walk를 양극 대칭 셀·압축 전기저항과 대조한 수송 방법 원전이며, 흑연의 가상 압축은 응력 계산이 아니다 — Inoue · Kawase (Journal of Power Sources 2017)

> slug `inoue2017_porous_electrode_structure_effective_ionic_electronic_conductivity` · DOI `10.1016/j.jpowsour.2016.12.098` · type `실험 + 3D FIB-SEM 재구성 + 방향별 random walk + 기하 모형·상관식; DEM/MPM 아님` · PDF `eb379395-122._Numerical_and_experimental_evaluation_of_the_relationship_between_porous_electrode_structure_and_effective_conductivity_of_ions_and_electrons_in_lithium-ion_batteries.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Numerical and experimental evaluation of the relationship between porous electrode structure and effective conductivity of ions and electrons in lithium-ion batteries
> **저자 · 소속**: Gen Inoueᵃ˒ᵇ˒*, Motoaki Kawaseᵃ — ᵃ Department of Chemical Engineering, Faculty of Engineering, Kyoto University, Kyoto-daigaku-katsura, Nishikyo-ku, Kyoto 615-8530, Japan; ᵇ JST, PRESTO, 4-1-8 Honcho, Kawaguchi, Saitama 332-0012, Japan. *교신 Gen Inoue, ginoue@cheme.kyoto-u.ac.jp. *Journal of Power Sources* **342** (2017) 476–488. DOI `10.1016/j.jpowsour.2016.12.098` [인쇄 p.1].
> **이웃 카드 (링크만)**: [`otani2023_ionic_conductivity_path_resistance_separation_model`](otani2023_ionic_conductivity_path_resistance_separation_model.md)
> **절대값 전이**: 안 된다 — 이온 전도상은 액체로 찬 공극이고 양극의 주 전자 전도상은 carbon black(CB)–PVdF 복합상이다. 고체전해질 입자·접촉계면으로 전도하는 복합 양극에 이 공극 지수·전도도·공극률을 대입할 수 없다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**고른 이유는 압밀법이 아니라 검증법이다.** 실제 전극을 상별로 분할하고, 어느 상이 어느 방향으로 이어지는지를 계산한 뒤, 같은 전극층의 이온저항과 전자저항을 **서로 다른 실험**으로 확인한다. 그 다음에야 한 상의 배치만 바꾸어 전도 저하의 원인을 시험한다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 기공률만 맞으면 수송도 맞는가? | 아니다. LCO 골격을 고정해도 좁은 목을 메우는 부상(sub-material = CB + PVdF)은 균일 피복보다 이온 전도를 크게 낮춘다. 같은 기공률에서 조성을 달리한 계산점들이 한 곡선에 포개지지 않는다. | [인쇄] p.6–10, Fig. 3–5, 식 (13) |
| 영상에서 계산한 값을 무엇과 견줬나? | 양극: 공극의 상대 이온전도도는 재구성 약 0.063, 대칭 셀 약 0.090, Bruggeman 약 0.15. 부상의 상대 전자전도도는 재구성·실험 모두 약 0.01, Bruggeman 약 0.065. 특히 전자 쪽에서 영상 계산의 이점이 크다. | [판독] p.6 Fig. 2(e), 눈금·오차 §3-2 |
| 방향 하나만 재도 되는가? | 흑연 재구성점에서 면내(XY) 약 0.048, 두께(Z) 약 0.019. 무작위 타원 입자만으로는 이 차이를 재현하지 못하고, 두께 방향으로 줄인 구조에서 차이가 나타난다. | [판독] p.11 Fig. 8, 오차 §3-5; [인쇄] p.10–11 §3.2 |
| 이 방법이 우리 계획의 어디에 놓이는가? | **단계 0**: 영상 공극과 가스가 접근하는 공극을 구별한다. **단계 7**: 압밀 결과를 받은 뒤 전도상 마스크·방향·기준전도도를 명시해 수송을 계산한다. | [카드 적용] 근거 p.3–5, 식 (5)–(7), Fig. 1–2 |

⛔ **실험 대조는 비대칭이다.** LCO 양극에는 자체 대칭 셀과 전자저항 실험이 있지만 흑연 음극에는 자체 대칭 셀 이온전도 측정이 없다. 또 Fig. 2(c)의 **누른 채 저항 측정**과 Fig. 6(b)의 **영상 층을 덜어낸 가상 압축** 어느 쪽도 압력–기공률 곡선이나 탈압 시험이 아니다.

## 0-1. ★ 고른 의도 대조

후보 N-122: “수송 방법 — 재구성 다공 전극 구조 ↔ 유효 전도도의 수치 · 실험 평가 (otani2023 · So 계보 (같은 교신) 의 수송 방법 원전)”. 출처 꼬리: b35 · `otani2023_ionic_conductivity_path_resistance_separation_model` · L262.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| 재구성 다공 전극 구조 ↔ 유효 전도도의 수치 평가 | **채움** | LCO를 활물질·부상·공극으로, 흑연을 고체·공극으로 분할. 기준면을 정한 3D random walk(RW)로 굴곡도 \(\tau\)를 구하고 상분율을 \(\tau\)로 나눈다. 영상 기공률 양극 0.290·음극 0.262 [인쇄 p.3–4, Fig. 1, 식 (5)–(7)]. |
| 수치 ↔ 실험 평가 | **채움 — 양극에서 두 운반종** | 동일 양극층을 쓴 대칭 셀, EC/DEC (1:1) + 1 M LiPF₆, 벌크 기준 0.01 S/cm(25 °C의 **문헌값**); 전자는 일정 압축 아래 두께별 저항의 영두께 절편을 제거. 부상 기준 3.23 S/cm [인쇄 p.5, 식 (10)–(12)]. 자체 음극 이온 EIS, 압축 압력 수치, 탈압 직후 값, 진밀도 기준 압밀 곡선은 없음. |
| Otani/So 계보의 수송 방법 원전 | **방법은 채움 · 계보는 일부** | 원문 첫 쪽에서 이 편의 교신이 **Gen Inoue**임을 확인. 이 편이 직접 제시하는 것은 재구성–수송–저항 대조이며, 대칭 셀 해석 자체는 Ogihara et al. [31]에서 가져왔다 [인쇄 p.4–5]. 후속 논문과의 동일 교신 및 후속 분리 모델의 세부 계승까지 이 편에서 입증할 수는 없다. |
| 가리킨 카드의 2차 인용 대조 | **서지 일치 범위만 확인** | 제공된 L262 출처 꼬리의 G. Inoue, M. Kawase, *J. Power Sources* 342 (2017) 476–488은 p.1과 일치. 후보 행에는 제목·DOI·대조할 전도도 숫자가 없다. 후속 카드 전문 및 정본 확인 못 함 (API). → 메인 세션: otani2023 L262 = 그 카드 참고문헌 표의 14 번 행 (서지 · ‘카드 없음’ 뿐 · 전도도 숫자 인용 없음) · 정본에 이 논문 카드는 없었다 (§🔗) [메인 세션 대조 2026-11-30]. |

## 1. 한 줄 요약

전해질이 차지하는 **부피**와 전해질 길이 **이어지는 방식**은 별개다. 양극에서는 CB–바인더가 입자 사이 작은 목에 붙는 모형이, 음극에서는 판상 흑연이 면내로 눕는 모형이 실제 재구성의 낮은 두께 방향 전도를 가장 잘 설명했다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Gen Inoue* · Motoaki Kawase | *Journal of Power Sources* 342 (2017) 476–488 | `10.1016/j.jpowsour.2016.12.098` | LiCoO₂(LCO) 복합 양극·흑연 음극·액체 전해질 | 영상 재구성, 수송 수치실험, 양극의 전기화학·직류 저항 대조, 기하 모형 상관식 [인쇄 p.1, §2–3] |

접수 22 August 2016, 수정본 14 November 2016, 승인 24 December 2016, 온라인 30 December 2016 [인쇄 p.1]. 발행 권의 연도는 **2017**이다. 후보 표의 성·권·쪽과 일치한다. queue의 PDF Author 필드는 Gen Inoue만 담지만 첫 쪽 저자란에는 Motoaki Kawase도 있다.

## 3. 핵심 수치

### 3-1. 실제 구조와 기준량

| 대상 | 인쇄값 · 위치 | 무엇을 센 값인가 |
|---|---|---|
| LCO 전극 | LCO : CB : PVdF 질량비 **0.926 : 0.046 : 0.028**, 3.0 mAh/cm² [인쇄 p.3 §2.1] | 영상의 붉은색은 PVdF 단독이 아니다. CB를 별도로 분해하지 않고 두 성분을 한 전도상으로 취급. |
| 흑연 전극 | 상용 CMS Graphite, SBR + CMC 바인더, 2.0 mAh/cm² [인쇄 p.3 §2.1] | 이진화한 고체/공극으로 분석. Fig. 1(b)의 한 입자 장축/단축 **2.63** [인쇄 p.4]; 분포의 평균이라는 근거는 없다. |
| 해상도 | 절편 간격 **500 nm**, 평면 **500 nm/pixel**, 연속 **160**장 [인쇄 p.3] | [카드 산술] 명목 적층 길이 \(160\times0.5=80\) µm. 전극막 두께, 영상 시야, 적층 길이는 서로 다른 양이다. |
| 기공률 \(\varepsilon\) | 재구성 **0.290 / 0.262**, He 치환 **0.349 / 0.337**, 상대 차이 **16.9% / 22.2%**(양극/음극) [인쇄 p.3] | He가 접근하는 작은 공간 일부를 영상은 놓친다는 저자 설명. 빠진 공간이 주 이온 길이 **아니라는 것은 가정**이다. |
| LCO 상분율 | 부상 \(\phi^{sub}=0.160\) [인쇄 p.3], 모형 활물질 \(\phi^{act}=0.55\) [인쇄 p.7] | [카드 산술] 재구성에서도 \(1-0.290-0.160=0.550\). CB의 **부상 내부 질량분율** 0.62 [인쇄 p.5]와 구별. |
| 정규화 | \(\sigma^R_{\rm Li}=\sigma^{eff}_{\rm Li}/\sigma^{bulk}_{\rm Li}=\varepsilon/\tau=\varepsilon^\gamma\). 양극 \(\sigma^R_e=\sigma^{eff}_e/\sigma^{sub}_e=\phi^{sub}/\tau^{sub}_e\); 음극 \(\sigma^R_e=\sigma^{eff}_e/\sigma^{act}_e=\phi^{act}/\tau^{act}_e\) [인쇄 p.4 식 (5)–(7)] | 양극 전자의 분모는 순수 CB의 전도도가 아니다. 두 운반종의 상대 막대 높이만으로 절대전도도의 대소를 말할 수 없다. |
| 기준 모형 | 일차 구 충전 기준 \(\tau=\varepsilon^{-0.5}\), \(\gamma=1.5\) [인쇄 p.2 식 (4)] | 이 논문이 최적화 비교에 택한 **일차 입자 충전** 기준. 임의의 직선 관통공을 포함한 모든 구조의 물리적 상한이라는 뜻은 아니다. |

### 3-2. 양극의 독립 저항 측정 — Fig. 2의 각 패널

아래 [판독]은 Fig. 2 크롭의 막대 상단·기호 중심·선의 끝을 눈금 사이에서 읽었다.

| 패널 | 특징점 | 읽을 때의 조건 |
|---|---|---|
| Fig. 2(a), p.6 | [판독] 세 곡선의 실수축 시작은 약 **4.7–5.2 Ω**. 빨강·파랑·초록 호의 가장 음인 \((Z_{\rm Re},Z_{\rm im})\)은 각각 약 **(13, −3.6), (13.5, −4.6), (15.3, −6.3) Ω**. 오른쪽 끝은 약 **(18.3, −2.4), (20.7, −2.7), (25.3, −3.1) Ω**. | 두 축 큰 눈금 5 Ω, 선 중심 기준 x ±0.5 Ω, y ±0.3 Ω. 같은 복합층의 서로 다른 부위에서 세 번 측정 [인쇄 p.5]. 평균 곡선이나 다른 조성 세 종류가 아니다. |
| Fig. 2(b), p.6 | [인쇄] 45° 구간의 가로 폭 표기는 **\(R_{\rm ion}/3\)**. [판독] \(R_{\rm sol}\) 제거 후 공통 시작 약 (0, 0), 점선 전환 약 **(1.4, −1.5) Ω**; \(Z_{\rm Re}\simeq5\) Ω에서 빨강·파랑·초록은 각각 약 **−3.3, −4.0, −5.0 Ω**. | 눈금 1 Ω, ±0.1 Ω. 반응 호가 달라도 초기 구간은 거의 포개진다. 본문이 적은 \(R_{\rm ion}\simeq1.5\) Ω [인쇄 p.5]와 **폭의 정의가 충돌**한다(§11). |
| Fig. 2(c), p.6 | 일정 압축 아래 4단자 링 홀더로 저항 측정. | 장치 사진이지 압력에 따른 전도도 그래프가 아니다. |
| Fig. 2(d), p.6 | [판독] \((w_{\rm CB},\sigma_e\ {\rm[S/cm]})\) 약 **(0.05, 0.0006), (0.10, 0.012), (0.15, 0.05), (0.20, 0.38), (0.25, 0.49), (0.30, 0.68), (0.35, 0.95), (0.40, 2.5), (0.45, 2.5), (0.50, 2.2)**. 처음 수 decade 상승 후 평탄해진다. | x 눈금 0.1(±0.005), y 10배 눈금에서 로그 보간(약 ±12%). 저자가 계산 입력으로 택한 수는 **3.23 S/cm** [인쇄 p.5]. 실제 양극의 부상 내부 \(w_{\rm CB}=0.62\) [인쇄 p.5]는 그림의 마지막 측정점보다 높다. |
| Fig. 2(e), p.6 | [판독] **재구성 / 실험 / Bruggeman** 순: 이온 **0.063 / 0.090 / 0.153**, 전자 **0.011 / 0.010 / 0.065**. | y 눈금 0.05; 이온 ±0.003, 작은 전자 막대 ±0.0015, 큰 전자 막대 ±0.002. 양극 두께 방향 비교. |

[카드 산술 · p.5–6 식 (5)–(6), Fig. 2(e)] 위 실험 막대에 해당 분모를 복원하면 \(\sigma^{eff}_{\rm Li}\simeq0.090\times0.01=9.0\times10^{-4}\) S/cm, \(\sigma^{eff}_e\simeq0.010\times3.23=3.2\times10^{-2}\) S/cm다. 영상 공극 경로의 \(\tau\simeq0.290/0.063=4.6\); 같은 영상 공극률의 Bruggeman \(\tau=0.290^{-0.5}\simeq1.86\). 작은 이온 막대 차이도 없지는 않다: 재구성은 실험보다 \((0.090-0.063)/0.090\simeq30\%\) 낮다. **관측**은 “두 방법이 항등”이 아니라 “특히 전자에서 서로 가깝고, 둘 다 단순 충전식보다 낮음”이다. 저자는 이를 *excellent agreement*, 공극·부상 굴곡도는 Bruggeman의 각각 약 두 배·여덟 배라고 해석했다 [인쇄 p.6 §2.5].

### 3-3. 양극의 원인 판별 — Fig. 3–4

**변수를 두 방식으로 바꾼다.** Fig. 3(a)는 실제 영상에서 LCO를 그대로 두고 **부상–공극 경계**만 팽창·침식한다. Fig. 3(b)는 같은 구형 활물질 골격에 부상 배치 규칙만 달리 적용한다. A = 균일 두께 피복, B = 작은 입자의 무작위 충전, C = 작은 틈에 메니스커스처럼 붙는 친수성 유사 형상, D = 큰 공간 쪽을 채우는 소수성 유사 형상 [인쇄 p.6–8]. C/D는 실제 젖음각을 측정한 시료군 이름이 아니다.

| 패널 | 수치 판독 · 인쇄 | 비교가 말해 주는 것 |
|---|---|---|
| Fig. 3(b) 입도, p.7 | [판독] 지름 약 **4, 14, 24 µm**에서 빈도 약 **1, 22, 1%**; 단봉. x 눈금 10 µm(±1 µm), y 5%p(±1%p). 본문은 피크 **16 µm** [인쇄 p.8]. | 서로 다른 입도분포 네 개의 시험이 아니라 공통 골격을 쓰는 시험. |
| Fig. 4(a), p.8 | [판독] 가로 로그 눈금 0.1·1·10 µm, 세로 0.2 간격. \((D,dV_{\rm pore}/d\log D)\)는 약 **(0.5, 0.02)**에서 시작, **(2.2, 0.38)** 어깨, **(4.0, 0.56)** 최대, **10–13 µm**에서 거의 0. D ±10%, 높이 ±0.03. 저자 표현은 피크 “about 5 µm” [인쇄 p.8]. | 실제 재구성의 기공 크기 분포. 횡축은 Fig. 3(b)의 **입자** 지름과 다르다. |
| Fig. 4(b), p.8 | [판독] 같은 눈금·오차. A는 약 0.4 µm·0.08에서 3.2 µm·0.55 부근 최대 후 6–7 µm에서 소멸. B는 약 0.4 µm·0.35 → 1.6 µm·0.51 → 2.0 µm·0.11 → 2.4 µm부터 거의 0. C는 작은 지름에서 거의 0, **4–5 µm 부근 약 1.0**으로 집중, 약 8 µm에서 소멸. D는 약 0.4 µm·0.18 → 2 µm·0.50 → 4–5 µm에서 거의 0. | C에서는 작은 공간이 부상으로 바뀌어 남은 **큰 공극**의 피크가 두드러진다. 이것이 통과하기 쉬운 구조라는 뜻은 아니다. |
| Fig. 4(c), p.8 선형 | [판독] \((\varepsilon,\sigma^R_{\rm Li})\): A/B/D의 높은 점군은 약 **(0.15, 0.02)** 부근에서 **(0.30, 0.11–0.14)**를 거쳐 높은 끝 **(0.42–0.43, 0.24–0.27)** 부근까지. C는 약 **(0.17, 0.01), (0.31, 0.08), (0.42, 0.24)**. 변형 영상의 빨강 삼각형은 약 **(0.14, 0.004)**에서 **(0.40, 0.12–0.16)**까지. 같은 x≈0.29의 열린 마름모는 실험 약 **0.090**, 재구성 약 **0.066**. | x 눈금 0.1, y 0.05, 보간 ±0.005·±0.004. A/B/D는 서로 겹치는 점이 많아 하나의 공통 회귀선으로 읽지 않는다. |
| Fig. 4(d), p.8 로그–로그 | [판독] 같은 자료의 낮은 쪽이 분리된다. 변형 영상은 \(\varepsilon\) 약 **0.14**에서 **0.003–0.006**, **0.20** 부근 **0.01–0.02**, **0.40** 부근 **0.1–0.16**. C는 낮은 공극률에서 이 점군을 따르고, A/B/D는 더 위에 모인다. | x 0.1·0.2·0.3·0.4·0.5의 로그 위치, y decade; x ±0.006, y 약 ±10%. (c)와 독립 반복이 아니다. |

**관측**: C와 경계를 바꾼 실제 구조의 점군이 유사하다. **저자 해석**: 부상이 작은 기공 사이의 *throat*에 붙어 이온 길의 연결을 방해한다. A/B/D는 일차 입자 충전선 \(\gamma=1.5\)에 비교적 가깝고, C는 대체로 \(\gamma=2.0\)과 2.8 사이의 더 낮은 전도를 보인다 [인쇄 p.9]. **한계**: 기공 크기 히스토그램에는 큰 공극 사이 작은 목이 직렬인지, 따로 떨어진 공극인지가 남지 않는다. 이 논문은 벽 상호작용·용매화 이온 크기가 중요해지는 경우까지 “기공 크기 무관”이라고 주장하지 않는다 [p.9].

### 3-4. 부상 조성을 분리한 양극 식 — Fig. 5

[인쇄 p.9–10 식 (13)] C형 구조에 대해
\[
 \sigma^R_{\rm Li}=\sigma^R_{\rm macro}\sigma^R_{\rm micro}
 =(1-\phi^{act})^{1.5}
 \left(\frac{\varepsilon}{\varepsilon+\phi^{sub}}\right)^n,\qquad n=3.8 .
\]
첫 항은 **활물질 골격만** 있을 때의 비활물질 공간, 둘째 항은 그 공간 안에서 **실제로 전해질이 차지한 몫**이다. \(n\)은 메니스커스가 있는 연료전지 촉매층의 산소 확산 선례 [37]에서 **4**로 출발해 **이 논문의 구조 계산점**에 맞춰 3.8로 수정했다 [인쇄 p.9–10]. 대칭 셀 여러 조성을 독립 측정해 얻은 보편 지수가 아니다.

- **Fig. 5(a), p.9** [인쇄]: 고정 \(\phi^{act}=0.45,0.50,0.55,0.60,0.65\). [판독] 점 중심을 읽으면 \(\varepsilon\simeq0.30\) 부근의 \(\sigma^R\)는 낮은 활물질 분율에서 높은 분율 순으로 대략 **0.05, 0.06, 0.07–0.08, 0.09, 0.12**. 높은 쪽 끝의 예: \(\phi^{act}=0.65\) 계열 약 **(0.35, 0.21)**, 0.60 계열 **(0.40, 0.25)**, 0.55 계열 **(0.45, 0.30)**, 0.50 계열 **(0.50, 0.35)**. 0.45 계열은 약 **(0.24, 0.015)**부터 **(0.49, 0.28)**까지 보인다. 같은 공극률이면 활물질이 많은 쪽은 그만큼 막힘을 만드는 부상이 적다.
- **Fig. 5(b), p.9** [인쇄]: 고정 \(\phi^{sub}=0.04,0.08,0.12,0.16,0.20,0.24\). [판독] \(\varepsilon\simeq0.20–0.23\)의 왼쪽 점들은 약 **0.015–0.05**, \(\varepsilon\simeq0.30\) 부근은 약 **0.05–0.13**, \(\varepsilon\simeq0.46–0.50\)의 오른쪽 점들은 대략 **0.14–0.29**. 낮은 부상 분율(0.04·0.08)의 계열이 위, 0.12·0.16이 중간, 0.20·0.24가 아래다. 실험·원재구성 마름모는 (a)와 같은 점이다. 두 패널 모두 x 눈금 0.2·0.3·0.4·0.5와 y 눈금 0.01·0.1·1 사이 로그 보간; 개별 x 약 ±0.005, y 약 ±10–15%. 같은 x에서 여섯 조성을 모두 측정한 표가 아니다.
- [카드 산술 · 식 (3), (13)] \(1-\phi^{act}=\varepsilon+\phi^{sub}\)이므로 식은 \(\varepsilon^{3.8}(\varepsilon+\phi^{sub})^{-2.3}\)이기도 하다. **고정 \(\varepsilon\)**에서 부상을 늘리면 \(\sigma^R\)가 내려가는 이유를 바로 읽을 수 있다. 원재구성 조성 대입값은 \(0.45^{1.5}(0.290/0.450)^{3.8}\simeq0.057\); 단순식 \(0.290^{1.5}\simeq0.156\)보다 영상점 쪽에 가깝다. 식이 영상점·실험점을 정확히 통과한다는 주장은 아니다.

### 3-5. 음극: 형상·배향을 가른 대조와 외부 비교 — Fig. 6–8

Fig. 6(a)는 실제 흑연 영상의 고체–공극 경계에서 고체 복셀을 더하거나 빼서 공극률을 바꾼다. Fig. 6(b)의 A는 종횡비 **3**의 무작위 타원 입자, B는 A의 두 배 두께에서 생성한 뒤 XY층 데이터를 덜어내 Z를 줄인 구조다 [인쇄 p.10]. 그림의 두께 축은 **160 → 80 µm** [인쇄 Fig. 6(b)]. 입자 회전·소성 유동·접촉력으로 얻은 응력 평형 상태가 아니다.

| 계열 | 특징점 \((\varepsilon,\sigma^R_{\rm Li})\) [판독] | 의미 |
|---|---|---|
| Fig. 7, p.11 구형(녹색) | 약 **(0.15, 0.037), (0.30, 0.14), (0.54, 0.38)** | 일차 구 기준선에 가까운 비교군. |
| Fig. 7 A(보라) | 약 **(0.15, 0.0032), (0.20, 0.012), (0.30, 0.044), (0.59, 0.32)** | 타원 형상만으로 구보다 낮아지나 일정한 \(\gamma\)선 하나를 따르지 않고 XY/Z 분리도 없다. |
| Fig. 7 B, Z / XY | \(\varepsilon\simeq0.20\): **0.0055 / 0.015**; 약 0.25: **0.013 / 0.035**; 약 0.40: **0.085 / 0.15**; 약 0.60: **0.26 / 0.38** | 같은 기하에 방향만 바꿔 RW. 가상 압축으로 면내와 두께 방향이 분리된다. |
| Fig. 7 재구성·수정 흑연 삼각형, Z / XY | \(\varepsilon\simeq0.13\): **0.006 / 0.009**; 약 0.26: **0.019 / 0.047**; 약 0.43: **0.09 / 0.17**; 약 0.59: **0.22** / XY 삼각형은 Structure A 원(≈0.33) 뒤에 가려 판독 불가 | 자체 EIS점이 아니라 **영상에서 계산한 값**. 저자는 \(\varepsilon=0.25\)에서 Z가 XY의 약 절반이고 두께 방향 \(\gamma=2.8\)이라고 요약 [인쇄 p.11]. |
| Fig. 8, p.11 원·삼각형·마름모 | 원: 양극 **(0.29, 0.066)**, 음극 XY **(0.262, 0.048)**, Z **(0.262, 0.019)**. 삼각형: **양극만 (0.29, 0.090)**. 외부 마름모: 양극 약 **(0.215, 0.058)**, 음극 약 **(0.285, 0.048)**. | Du Beshter et al. [38]의 **가스 확산** 실험을 \(\varepsilon/\tau\)로 바꾼 점이다. 같은 재료의 두께 방향 액상 EIS 재현이 아니다. |
| Fig. 8 기준선·모형선 | \(\varepsilon\approx0.10 / 0.30 / 0.60\)에서 검은 기준선 약 **0.032 / 0.16 / 0.46**, 붉은 양극선 약 **0.006 / 0.09 / 0.33**, 위 파란선 약 **0.004 / 0.056 / 0.29**, 아래 파란선 약 **0.001 / 0.027 / 0.21–0.22**. | 아래 파란선의 기울기 표기 문제는 §11. 붉은 점선은 Thorat et al., 파란 점선은 Kehrwald et al.; 실선과 점선을 서로의 검증 데이터로 세지 않는다. |

판독법(Fig. 7–8): 가로 0.1·0.2·0.3·0.4·0.5·0.6, 세로 0.001·0.01·0.1·1 로그 눈금 사이에서 기호 중심/선 높이를 읽음. \(\varepsilon\) 약 ±0.004–0.008, \(\sigma^R\) 약 ±8–12%. Fig. 7의 여러 삼각형은 서로 다른 공극률의 영상 구조이고, Fig. 8 원은 그중 원재구성 비교용이다.

[인쇄 p.11 식 (14)–(15)] 외부식은 **굴곡도**로 제시된다: 양극 Thorat \(\tau=1.8\varepsilon^{-0.53}\)(공극률 0.30–0.60), 음극 Kehrwald \(\tau=1.0\varepsilon^{-0.927}\)(0.13–0.20). [카드 산술] 상대전도도 축에 그리면 각각 \(\varepsilon^{1.53}/1.8,\ \varepsilon^{1.927}\). 저자는 [38]의 측정 장치가 같은 판에 평행한 가스 채널을 가져 그 결과(양극·음극)를 면내 특성으로 볼 수 있고, 그래서 음극 결과가 이 논문의 면내 값과 비슷하다고 **해석**한다. 구조 최적화 시 약 두 배(양극, p.6)·약 네 배(공극률 약 0.25에서의 비교, p.11)라는 말은 기준선과의 간격에 대한 저자 추정이지 최적화 전후의 실측 성능 향상률이 아니다.

## 4. ★ 방법

### 4-1. 시편 → 영상 → 전도도

1. **실제 전극.** LCO(MTI), Vulcan XC-72R CB(Cabot), PVdF(Polysciences)를 NMP(Nacalai Tesque) 중 혼합. CB–PVdF 초음파 혼합기 SONIFIER Model 250D Advanced(Branson), Al foil 위 auto-applicator(Film Applicator, Hosen) 도공·가압. 양극 조성과 면적용량은 §3-1. 음극은 상용 CMS Graphite(MTI), SBR/CMC [인쇄 p.3 §2.1]. 전극 두께는 양극 **77 µm**(가압 뒤 · Al foil 포함 여부 [미확인]) · 음극 **40 µm** [인쇄 p.3]. Fig. 1의 µm 축은 **재구성 시야**이다.
2. **영상.** LCO와 나노 CB를 동시에 낱입자로 볼 수 없어 부상을 하나로 간주하고 전자 염색. Ga ion beam, Nano-DUE’T NB5000(Hitachi High-Technology Science), SEM **2 kV**, FIB **40 kV**, 앞의 500 nm 간격·해상도 [인쇄 p.3]. 연속 단면에 Otsu 임계값 방법, Matlab(MathWorks). 양극 삼상화/음극 이진화 후 3D화(Fig. 1). He 치환식 AccuPyc II 1340(Micromeritics)로 겉보기 부피에 대한 공극률과 대조. 기공 목을 메운 붉은 부상과 면내로 누운 흑연이 후속 모형의 근거다.
3. **수송 연산자.** 일반식은 공극 이온 \(\sigma^{eff}_{\rm Li}=(\varepsilon/\tau)\sigma^{bulk}_{\rm Li}\), 전자는 활물질·부상의 \((\phi/\tau)\sigma\) 기여 합 [인쇄 p.2 식 (1)–(3)]. 양극은 LCO 전자 기여를, 음극은 부상 전자 기여를 무시해 식 (6)–(7)로 줄인다. 양극 부상은 **전자에는 전도체, 액상 이온에는 치밀한 고체벽**이다. 표준 RW의 같은 보수에서 자유공간/다공매질 평균제곱변위 비교를 설명한 뒤, 본 방법은 **한 방향의 출발·도착 평면을 고정해 그 사이의 보행 통계**로 방향별 굴곡도를 구한다. “the start and end planes of random walk were fixed in the same direction” [p.4 §2.2]. 단일 최단 길이의 비나 접촉저항망 직접 해법이 아니다. 선행 검증은 탄소 종이의 면내/두께 방향 값과 기준자료 비교 [29,30]; 이 연구의 독립 대조는 다음 양극 실험이다.
4. **양극 이온 실험.** 동일 양극 두 장, 지름 **1.5 cm**의 type **2032** 대칭 셀, **50 µm** 분리막, 전해액 EC/DEC (1:1) + 1 M LiPF₆. 중첩 전압 **20 mV**, **500 kHz–2 Hz**, 벌크 기준은 25 °C에서 0.01 S/cm [33] [인쇄 p.5 §2.3]. Ogihara의 전송선 등가회로(비패러데이/패러데이 과정 식 (8)–(9))에서 반응·전자전위 분포의 영향을 무시할 수 있을 때 초기 45° 구간을 이용. \(R_{\rm sol}\)을 뺀 뒤 \(R_{\rm ion}\)을 구해 \(\sigma^{eff}_{\rm Li}=L/(S R_{\rm ion})\), \(\tau_{\rm Li}=\varepsilon\sigma^{bulk}_{\rm Li}/\sigma^{eff}_{\rm Li}\) [식 (10)]. **50% SOC를 통제한 Ogihara의 시험과는 다르며**, 반응저항 정밀 분리가 목적이 아니다. 압착력, EIS 중 스택 압력·탈압 경과 시간은 제시하지 않는다.
5. **양극 전자 실험.** CB–바인더층을 초음파 혼합·Cu foil 위 doctor blade 도포·건조. 4단자 collector ring holder **SH2-Z, TOYO**, 일정 압축. 두께를 바꾼 층의 \(R_{\rm e}=L/(S\sigma^{eff}_e)+R_{\rm cont}\)(원문 기호 \(R_{\rm e}\); 식 (12)도 같은 기호)에서 \(L=0\) 절편을 제거 [인쇄 p.5 식 (11)]. 부상 벌크 입력은 3.23 S/cm; 저자 선행연구의 CB 충전만의 약 **200 S/cm**와 구별한다 [인쇄 p.5]. 같은 방식으로 LCO층 전자저항을 얻고, 접촉 보정한 층 저항으로 \(\sigma^{eff}_e=L/(S R_e)\), \(\tau^{sub}_e=\phi^{sub}\sigma^{sub}_e/\sigma^{eff}_e\) [식 (12)]. 외부 홀더 접촉 절편 제거가 **입자 간** 접촉저항을 각각 측정한 것은 아니다.

### 4-2. 가상 시편·맞춘 값·검증 범위

양극 모형은 **한 변 80 µm**에 단봉 분포의 완전 구를 무작위 배치해 목표 활물질 분율까지 재배치한다 [인쇄 p.6–8]. 응집 활물질은 없다. A는 피복 두께를, B의 구체적인 생성 설명은 지름 **1 µm** 부상 입자 수를 조절한다 [p.8]. C/D는 같은 곡률의 가상 구로 빈 공간을 가르고 작은 쪽/큰 쪽에 부상을 채우며 구 지름으로 분율을 조절한다. C의 접촉각 **90° 미만**은 이름을 붙인 형상 가정 [인쇄 p.8]. 계산한 상분율·RW 결과를 실제 영상, 영상 수정군, 양극 실험과 견준다. 식 (13)에서 수정해 맞춘 수는 **미시 항 지수 \(n\) 하나**다. 영상분할·구 입도·부상 배치 가정까지 유일하게 역추정했다는 뜻은 아니다.

음극은 무작위 위치·회전·입경의 타원 입자, 중력 배향 효과를 무시한 A와 두께 방향 기하 축소 B [p.10]. 종횡비 설정의 근거는 Fig. 1(b)의 한 입자. 대조 대상은 재구성 구조의 방향별 계산이며 음극 대칭 셀은 없다. RW 보행자 수·정지/수렴 기준, 수치 모형 입자 수, 전체 격자 수, 런타임·병렬 비용은 [미확인]. 영상 절편 수와 수치 입자 수는 다르다.

### 4-3. 이 묶음의 네 질문

| 질문 | 원문 문장 · 위치 | 답 |
|---|---|---|
| (i) 강체 구·독립 점접촉 DEM의 한계? | “However, as these simulations typically assume that the porous electrode structure is homogeneous with primary particle packing, the effective ionic and electric conductivities, which depend on the porous structure, are overestimated.” [p.2 §1] | **DEM 한계 직접 진술 없음.** 인용문의 대상은 균질한 일차 충전 구조를 가정한 **다공전극 수송 계산**이다. 겹침·접촉독립·고밀도 접촉력 한계의 인용으로 쓰면 안 된다. |
| (ii) 소성·큰 변형의 어려움, 우회·비용? | “Though this structure did not show the effect of the actual fabrication process because the stress analysis was not carried out, Structure B obtained by this method showed anisotropy.” [p.10 §3.2] | **소성 알고리즘이 어려운 이유의 분석은 없음.** 실제로 한 우회는 XY층 데이터 간추림이다. 재현한 것은 수송 이방성이지 부피 보존 소성 유동·응력·하중 이력이 아니다. 계산 비용 [미확인]. |
| (iii) 차원·전이? | “Fig. 1(c) and (d) show the three-dimensional reconstruction structures of the LCO cathode and graphite anode, respectively.” [p.3 §2.1] | 2D 단면을 **적층**한 3D 재구성 및 3D 모형. 면내 수송 역시 3D 시편에서 방향을 고른 결과다. 독립 2D 해를 3D로 환산하는 식·검증 없음. |
| (iv) 압력을 뺄 때? | “After drying, this electrode layer was sandwiched by four terminal collector ring-type holders (SH2-Z, TOYO) and the electrical resistance was measured under constant compression (Fig. 2(c)).” [p.5 §2.4] | 누른 채 전자저항 측정만 명시. 하중 제거·스프링백·잔류 기공, 힘–변위 및 측정 압력 수치는 없음. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.4 (a,c) LCO 삼상 단면·3D, 붉은색 CB–PVdF; (b,d) 흑연 이진 단면·3D, 한 입자 종횡비 표기 | 임계값으로 분리한 **상**과 분리하지 못한 성분 기록 |
| Fig. 2 · `fig_2.png` | p.6 (a,b) 대칭 셀 EIS와 초기 45° 구간, (c,d) 압축 치구·부상 전도도, (e) 양극 수송 대조 | 이온/전자 분모와 외부 접촉 보정을 분리; 저항 폭 표기 점검 |
| Fig. 3 · `fig_3.png` | p.7 (a) 영상 부상 경계 수정, (b) 공통 골격·입도와 피복 A–D | 피복량과 피복 위치를 분리하는 가상 대조군 |
| Fig. 4 · `fig_4.png` | p.8 기공분포 (a,b), 같은 상대전도 자료의 선형/로그 표시 (c,d) | 기공 크기 히스토그램이 목의 연결성을 대신하지 못하는 사례 |
| Fig. 5 · `fig_5.png` | p.9 활물질 분율 고정군과 부상 분율 고정군 | 같은 \(\varepsilon\) 단면에서 조성 효과 판독; 식 (13) 대조 |
| Fig. 6 · `fig_6.png` | p.10 흑연 경계 수정, 무압축 A·가상 압축 B | 응력 해법과 기하적 배향 대조군 구분 |
| Fig. 7 · `fig_7.png` | p.11 흑연·구·A·B의 방향별 상대전도도 | XY/Z 분리 및 구형 기준선과의 차이 |
| Fig. 8 · `fig_8.png` | p.11 재구성·양극 대칭 셀·외부 가스 확산점·상관식 종합 | 측정 방향, 데이터 출처, 지수와 선 좌표를 함께 검산 |

## 6. Post-processing ★

- **공극률의 분모를 고정한다.** 영상은 분할한 공극 복셀/관찰 부피, He는 가스 치환과 겉보기 부피에 근거한 값이다. [카드 산술 · p.3] 절대 공극률 차는 양극 \(0.349-0.290=0.059\), 음극 \(0.337-0.262=0.075\). 영상과 실험의 차를 곧장 압축 모델 오차로 돌리지 않는다.
- **경로마다 기준상과 면을 기록한다.** 자유공간 대비 RW 굴곡도 → 전도상 분율/\(\tau\) → 그 상의 벌크전도도를 곱하는 순서다. 식 (5)의 \(\tau\)를 쓰고 다른 논문의 \(\tau^2\) 관례를 중복 적용하지 않는다. [카드 규약 대조] 원문은 \(\tau\)를 말로는 '곡선 경로 길이/직선 길이'(p.2)라 하지만, 식 (1)·(5)·(10)·(12)에서 제곱 없이 \(\varepsilon/\tau\)로 쓰고 Bruggeman을 \(\tau=\varepsilon^{-0.5}\)(식 (4)), RW 값을 평균제곱 길이 비(p.4)로 정한다 ⇒ 원문 \(\tau\)의 숫자는 tortuosity factor = 우리 규약 **tau2(수송 tortuosity · √ 아님)**이고 \(\sigma^R\) = f다. 예: 양극 재구성 tau2 ≈ 0.290/0.063 ≈ 4.6 → tau = √tau2 ≈ 2.1 · N_M = 1/f ≈ 16. 말 정의만 보고 \(\tau_{\rm geo}\)로 읽어 다시 제곱하지 않는다. 고립공 처리·측면 경계 조건은 원문만으로 재구현이 완결되지 않는다.
- **저항에서 층의 기여를 먼저 분리한다.** 이온은 \(R_{\rm sol}\) 제거 후 구간 폭, 전자는 두께–저항 직선의 영두께 절편 제거 후 기울기. 대칭 셀 전체/전극 한 장, \(R_{\rm ion}\)/\(R_{\rm ion}/3\), 전극 두께와 면적 기준을 열로 분리해 남겨야 한다(§11).
- **다른 관측량을 한 점군으로 합치지 않는다.** Fig. 4(c,d)는 축만 바꾼 같은 데이터; Fig. 5(a,b)는 분율별로 본 구조 계산; Fig. 7은 모형·영상 계산; Fig. 8 마름모는 [38]의 \(\varepsilon/\tau\) 환산이다. “실험 대조 수”를 셀 때 서로 독립인 실험으로 더하지 않는다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 조건 · 원문 위치 |
|---|---|
| 분할 해상도와 공극 연산자 | 500 nm 간격·평면 해상도; 영상 0.290/0.262, He 0.349/0.337 [인쇄 p.3, Fig. 1]. 압력별 스윕 아님. |
| 전도상별 두께 방향 검증 | LCO 이온 재구성 약 0.063·실험 약 0.090, 전자 약 0.011·0.010 [판독 p.6 Fig. 2(e); 오차 §3-2]. 전자는 일정 압축, 이온은 대칭 셀. |
| 구조만 바꾸는 시험 | 양극 C형 부상 \(\sigma^R=(1-\phi^{act})^{1.5}[\varepsilon/(\varepsilon+\phi^{sub})]^{3.8}\) [인쇄 p.9–10 식 (13)]; 지수는 모형 계산점 피팅. |
| 방향 차 | 흑연 원재구성 \(\varepsilon=0.262\) [인쇄 p.3], XY 약 0.048·Z 약 0.019 [판독 p.11 Fig. 8; 오차 §3-5]. 응력·탈압·자체 음극 EIS 없음. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**비교의 경계.** [우리 기준 · B/D] 순수 SE의 300 MPa 기공률 **10–13%**, LPSCl 진밀도 **1.64 g/cm³**는 고정 랩 기준이다. 문헌의 액상 전극 영상/He 기공률은 이 값의 판정 자료가 아니다. 우리 DEM의 **18배 연화, \(E_{\rm eff}=1.35\) GPa, Heckel \(P_y=138\) MPa**와 MPM의 **\(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\)**에 대응하는 이 논문의 물성 측정값은 없다. DEM 연화는 빠진 재배열·입계 미끄럼·미세 파괴를 담은 유효값이다. **DEM과 MPM은 각각 실험에만 맞춘다.** 결과가 맞으면 교차검증, 어긋나면 모델 한계의 정량이다.

| 이름 | 이 논문에서 가져올 것 | 못 주는 것 · 이유 |
|---|---|---|
| 단계 0 | 영상 마스크·복셀 크기·공극률 분모와 독립 부피 측정법을 결과 전에 명시. 두 방식의 차도 결과로 보존 [p.3]. | 영상 기공을 질량–진밀도 기준 순수 SE 기공과 동일시할 수 없음. |
| 단계 5 → 단계 7 | 단계 5가 내놓을 **3D 상 배치**를 보존해야 단계 7에서 같은 기공률의 다른 피복·연결성을 가를 수 있다. 실제 방법 지원은 **단계 7**: 같은 구조의 Z/XY를 각각 계산하고 전도상별 기준값으로 정규화 [식 (5)–(7), Fig. 3–8]. | 단계 5의 압밀 해법, AM 하중 분담은 없음. 우리 쪽 이온 마스크는 액상 공극이 아닌 **연결된 SE**로 새로 정의. |
| 후보 D0 · 흐름 밖: 접촉망 수송 | 접촉망 결과와 **상 전체를 쓰는 복셀 수송 결과**를 구별해 보고할 이유. 기공률이 같아도 목의 연결에 따라 수송이 갈린다 [Fig. 4]. | 실제 접촉면 전도 법칙·계면저항·퍼콜레이션 문턱·힘 사슬·Furnas dip·AM 파괴는 측정하지 않았다. |
| 결과 전 대조 항목 | 전도상 분율, 상별 \(\sigma^{eff}/\sigma^{ref}\), 방향별 XY/Z, 외부 저항 제거 전후를 나란히 제시. 모델 간 비교에도 같은 후처리 정의를 쓰되 판정 기준은 각자의 실험이다. | Fig. 2의 절대값과 Fig. 5의 \(n\)을 우리 모델 피팅 목표로 쓰지 않는다. |
| 직접 근거 없음: 단계 1·2·3·4·6; 후보 A′-0·A·A′·B·C·C′·M0; U0–U6; R1–R7 | 없음 | 입자별 속도장·접촉·단위시험·Heckel·소성 형상 변화·탈압 없음. 수송식 지수 하나의 피팅은 R5의 압밀 물성 보정 선례가 아니며, 가상 축소는 R6의 소성 해법이 아니다. |

분업상 이 편이 가진 것은 **압밀 후 구조를 받는 수송 쪽**이다. DEM의 역학적 접촉망이나 MPM의 부피 보존 공극 채움·변형률/응력장을 가진 것이 아니다. 양쪽 공통으로 비교할 **기공**은 다루지만 **Heckel**은 다루지 않는다.

## 9. 적용 인사이트

1. **결과표를 전도상별로 만든다.** 같은 구조 ID 아래 `전도상 / 전류 방향 / 상분율 / 기준전도도 / 유효전도도 / 실험법 / 가압 상태`를 둔다. Fig. 2(e)처럼 무차원 막대가 작아도 기준상이 다르면 절대전도도 순위는 뒤집힌다.
2. **같은 골격·같은 상분율의 배치 대조군을 둔다.** 임의 피복과 좁은 목 우선 점유를 구분하고, PSD와 관통 수송을 함께 계산한다. 기공 크기 피크가 큰 Fig. 4(b)의 C가 Fig. 4(c)에서는 낮은 전도를 보이는 것이 이 시험의 이유다. 고체 SE가 목을 차지할 때에는 **어느 상의** 길을 열거나 막는지부터 다시 정한다.
3. **방향과 측정 연산자를 맞춘 뒤 대조한다.** 면내 가스 확산점이 Z 방향 대칭 셀 검증을 대신할 수 없다. 영상에 잡히지 않는 부피, XY/Z, 영두께 접촉 절편을 결과 전 별도 항목으로 둔다 [p.3, 5, 11].

## 10. 인용 가능 문장

다음은 영어 원문 인용이다. **관측·절차**, **가정**, **저자 해석**을 나누어 인용한다.

| 용도 | 원문 | 위치 |
|---|---|---|
| 문제 | “However, as these simulations typically assume that the porous electrode structure is homogeneous with primary particle packing, the effective ionic and electric conductivities, which depend on the porous structure, are overestimated.” | p.2 §1 |
| 범위 | “However, we focused on the macroscopic electrical transfer through composite electrode layers.” | p.2 §1 |
| 부상 가정 | “From this consideration, we regarded the sub-material as a unified component with the constant electrical conductivity in macroscale.” | p.2 §1 |
| 관측 한계 | “However, with FIB-SEM, it is difficult to view simultaneously the LCO particle structure and the carbon black structure as they are associated with different space resolutions.” | p.3 §2.1 |
| 분할 절차 | “In this study, Matlab (MathWorks) was used as the image processing software.” | p.3 §2.1 |
| 부피 대조 | “The measured porosities were 0.349 and 0.337 in the cathode and anode, respectively.” | p.3 §2.1 |
| 미해상 공간 가정 | “However, we assumed that this small space is not the dominant mass transport path for Li⁺, and therefore, the reconstructed structures are regarded as the actual structures with real physical properties.” | p.3 §2.1 |
| RW 정의 | “The tortuosity was calculated from the ratio of the mean square length in free space and the mean square length in the porous medium with the same step number.” | p.4 §2.2 |
| 상 경계 조건 | “Further, we assumed that the sub-material phase in the cathode layer did not have a porous structure; instead, it had a dense structure, and it was treated as the solid wall in the tortuosity calculation.” | p.4 §2.2 |
| 계산 방향 | “Finally, the effective ionic and electrical conductivities were calculated in the direction of the through-plane.” | p.4 §2.2 |
| EIS 범위 | “And the accurate measurement of reaction resistance and the quantitative comparison of each resistance are not targeted in this study.” | p.5 §2.3 |
| 반복 | “In this study, three experiments were carried out with different parts from the same composite layers.” | p.5 §2.3 |
| 외부 접촉 보정 | “We fabricated layers of various thicknesses and Rcont was set and removed by extrapolation to zero thickness.” | p.5 §2.4, \(R_{\rm cont}\) 아래첨자 평문화 |
| 단순식의 방향 | “This indicates that the mass transport performance was overestimated by the ordinary method used with the Bruggeman model.” | p.6 §2.5 |
| 가상 대조 | “The porous structures of the active materials in all the structures were fixed.” | p.7 §3.1 |
| 기공 목 해석 | “Therefore, Structure C shows low ionic conductivity because of the heterogeneous sub-material adhesion.” | p.9 §3.1 |
| PSD 한계 | “The pore network in porous media cannot be estimated by a pore size distribution.” | p.9 §3.1 |
| 식의 필요성 | “Thus, even if the electrode layer had the same porosity, the effective ionic conductivity was different because of the characteristic structure of active materials and binders.” | p.10 §3.1 |
| 음극 검증 한계 | “In the anode examination, as it is difficult to measure the actual ionic conductivity of an anode layer by the symmetry cell, experimental results and calculation results were not compared.” | p.10 §3.2 |
| 가상 압축 절차 | “After obtaining the porous structure, Structure B was compressed virtually by thinning out x-y layer data.” | p.10 §3.2 |
| 가상 압축 한계 | “Though this structure did not show the effect of the actual fabrication process because the stress analysis was not carried out, Structure B obtained by this method showed anisotropy.” | p.10 §3.2 |
| 방향차 해석 | “At porosity 0.25, the conductivity of the through-plane was almost half of that of the in-plane because of the elliptical particle shape and orientation.” | p.11 §3.2 |
| 제한된 검증 | “And also, we checked the validity of this simulation model with few experimental data and reconstructed image.” | p.12 §4 |
| 후속 문제 | “The investigation of microscopic effects, such as the contact resistance, the property of solid surface and the percolation theory, have to be examined.” | p.12 §4 |

## 11. 주의/한계

**원문 내부 불일치·정의상 주의** — 임의로 한쪽을 정답 처리하지 않는다.

1. **가장 중요한 불일치: \(R_{\rm ion}\)인가, \(R_{\rm ion}/3\)인가.** p.5의 문장은 실수축 폭이 저항의 **1/3**이라고 하면서 이어 \(R_{\rm ion}\)을 약 **1.5 Ω**라 쓴다 [인쇄]. Fig. 2(b)는 폭을 \(R_{\rm ion}/3\)로 표기하고 그 폭이 약 **1.4±0.1 Ω**다 [판독, 1 Ω 눈금]. [카드 산술] 그림 정의면 \(R_{\rm ion}\simeq3(1.4\pm0.1)=4.2\pm0.3\) Ω. 식 (10) 결과를 재사용할 때 1.5 Ω를 확정 층 저항으로 넣지 않는다. 대칭 셀에서 한 전극 기준으로 옮기는 세부 보정도 이 산술만으로 확정되지 않는다. [카드 산술] 인쇄 두께 L = 77 µm(p.3 렌더)와 S = π(0.75 cm)² = 1.767 cm²를 식 (10)에 넣으면 실험 막대 0.090(σ_eff 9.0×10⁻⁴ S/cm)은 \(R_{\rm ion}\simeq4.8\) Ω에 해당하고, \(R_{\rm ion}=1.5\) Ω이면 \(\sigma^R\simeq0.29\), 3×1.5 = 4.5 Ω이면 ≈0.097이다 → 본문 1.5 Ω은 폭(\(R_{\rm ion}/3\)) 쪽 읽기와 맞는다(77 µm의 foil 포함 여부 · 두 장 환산은 [미확인]).
2. **부상 전도도 입력과 점 위치.** p.5는 CB 질량분율 0.4 초과에서 약 **3.23 S/cm** 평탄부라 하고 이를 입력한다 [인쇄]. Fig. 2(d)에서 0.40–0.50의 세 점은 약 **2.2–2.5 S/cm** [판독 §3-2]. [카드 산술] \(3.23/2.5\simeq1.29\). 입력값은 3.23으로 인용하되 점에서 3.23을 정밀 재현했다고 쓰지 않는다.
3. **입도 피크·부상 B 생성 설명.** 주 활물질 입도 피크는 p.8 본문 **16 µm** 대 Fig. 3(b) 선 꼭대기 약 **14±1 µm** [판독 §3-3]. B는 p.7–8에 응집체 크기 분포가 활물질 골격의 기공분포에서 주어진다는 설명과, 지름 **1 µm** 단일 부상 입자를 무작위 충전한다는 구체적 생성 설명이 같이 있다. 두 크기 사이의 구성 규칙은 [미확인].
4. **Fig. 5(a)의 변화 방향.** p.9의 “Without the active material … \(\gamma=1.5\)”라는 서술과 식 (13)의 무부상 극한을 구별한다. [카드 산술] 식 (3), (13)에서 \(\phi^{sub}=0\)이면 \(\sigma^R=\varepsilon^{1.5}\); \(\phi^{act}=0\)이면 \(\sigma^R=\varepsilon^{3.8}\). Fig. 5(a)의 **한 색** 안에서는 활물질 분율이 고정이고, 같은 \(\varepsilon\)에서 색을 바꾸면 활물질 증가와 부상 감소가 동반된다. 해당 문구만으로 “활물질을 늘릴수록 이온 길이 나빠진다”를 인용할 수 없다.
5. **음극 지수와 그림선.** 두께 방향 \(\gamma=2.8\) [인쇄 p.11, Fig. 7–8]. 그러나 Fig. 8의 최하 파란선은 \(\varepsilon=0.1\)에서 약 **0.001**, 0.6에서 약 **0.21–0.22** [판독 §3-5]. [카드 산술] \(0.1^{2.8}=0.00158,\ 0.6^{2.8}=0.239\); \(0.1^3=0.001,\ 0.6^3=0.216\). 선 전체가 **\(\varepsilon^{3.0}\)**이다 [픽셀: ε 0.102 → 0.0011 · 0.3 → 0.0269 · 0.5 → 0.125 · 0.59 → 0.207, \(\varepsilon^3\)과 1–4 % 안; \(\varepsilon^{2.8}\)이면 0.0017 · 0.034 · 0.144 · 0.228]. 같은 원문 Fig. 7의 γ=2.8 안내선은 정확히 \(\varepsilon^{2.8}\)(ε 0.105 → 0.00183)이고, Fig. 8의 Z 원 (0.262, 0.019)은 \(\varepsilon^{3}\)=0.018 쪽에 놓인다(\(\varepsilon^{2.8}\)=0.024). 텍스트 지수, Fig. 7 안내선, Fig. 8에 실제 그어진 선을 같은 정밀 피팅으로 합치지 않는다. 또 Fig. 8의 Kehrwald 점선은 ε ≈ 0.18–0.29에 그려져 있으나 식 (15)에 인쇄된 적용 범위는 0.13–0.20이다 [판독 · 인쇄 p.11].
6. **실험의 x 좌표·출처.** He 양극 공극률은 **0.349** [인쇄 p.3]이지만 Fig. 4(c), Fig. 5, Fig. 8의 자체 양극 실험점은 재구성점과 같은 **약 0.29**에 표시 [판독 §§3-3–5]. [카드 산술] 같은 상대전도도 0.090에도 \(\tau=0.290/0.090\simeq3.22\)와 \(0.349/0.090\simeq3.88\)은 다르다. 또한 Fig. 7 캡션의 “experimental results”에도 불구하고 §3.2와 Fig. 8 범례에는 자체 음극 대칭 셀 값이 없다.
7. **굴곡도 배율은 반올림된 해석.** p.6의 부상 굴곡도 “eight times” [인쇄]와 Fig. 2(e)의 전자 막대비는 정확히 일치하지 않는다. [카드 산술] 같은 부상 분율을 쓰면 \(\tau_{\rm rec}/\tau_{\rm Brug}=\sigma^R_{\rm Brug}/\sigma^R_{\rm rec}\simeq0.065/0.011\simeq5.9\)(작은 막대는 상대 판독 오차가 큼). 정밀한 8배 보정계수로 쓰지 않는다.

**일반화 한계.** CB 내부의 미세기공·입자간 접촉저항을 풀지 않고 하나의 치밀한 상·상수 전도도로 둔다. 재구성 해상도 이하의 공극, 바인더/벽 상호작용, 반복 구조 간 산포에 대한 검증은 제한적이다. 검증한 것은 주로 **구조 → 거시 수송**이지 **공정 하중 → 구조 → 충방전 성능** 전 사슬이 아니다.

## 12. 참고문헌 — 우리가 더 볼 것

아래 서지는 이 논문의 참고문헌 목록(p.12–13) 표기에서 옮겼다. 해당 항목에는 DOI가 인쇄돼 있지 않다.

- [27] D.W. Chung, M. Ebner, D.R. Ely, V. Wood, R.E. García, Validity of the Bruggeman relation for porous electrodes, Model. Simul. Mater. Sci. Eng. 21 (2013) 074009. — 일차 충전 기준선의 적용 범위.
- [29] G. Inoue, T. Yoshimoto, Y. Matsukuma, M. Minemoto, Development of simulated gas diffusion layer of polymer electrolyte fuel cells and evaluation of its structure, J. Power Sources 175 (1) (2008) 145–158. — 방향별 RW의 평면·보행 통계 원전.
- [31] N. Ogihara, S. Kawauchi, C. Okuda, Y. Itou, Y. Takeuchi, Y. Ukyo, Theoretical and experimental analysis of porous electrodes for lithium-ion batteries by electrochemical impedance spectroscopy using a symmetric cell, J. Electrochem. Soc. 159 (7) (2012) A1034–A1039. — 45° 폭과 전극 저항의 관계를 확인할 우선 문헌.
- [37] G. Inoue, M. Kawase, Effect of porous structure of catalyst layer on effective oxygen diffusion coefficient in polymer electrolyte fuel cell, J. Power Sources 327 (2016) 1–10. — 곡률 부착 모형과 4승 출발값의 근거. 대상은 LIB 이온이 아닌 산소 확산.
- [38] T. DuBeshter, P.K. Sinha, A. Sakars, G.W. Fly, J. Jorne, Measurement of tortuosity and porosity of porous battery electrodes, J. Electrochem. Soc. 161 (4) (2014) A599–A605. — 가스 확산 기하와 면내/두께 방향 구분 확인.
- (원문 오식) 참고문헌 [39] Thorat et al.은 'J. Power Sources 327 (2009) 592–600'으로 인쇄돼 권·해가 맞지 않는다(같은 목록의 JPS 327권 = 2016). 정본 카드 [`thorat2009_quantifying_tortuosity_porous_liion`](thorat2009_quantifying_tortuosity_porous_liion.md) = J. Power Sources 188 (2009) 592–600.

## 13. [미확인] 목록

- 실제 양극 프레스 압력·속도·유지시간·금형/롤 지름·충전 높이, 전자저항 측정 압력·홀더 접촉면 재료/치수·두께별 원저항·절편, 탈압 후 회복량. foil 재료와 대칭 셀 지름은 §4의 확인값이다.
- 실제 EIS 시료별 SOC·측정온도와 스택 압력, 셀/단일 전극 저항 환산 상세, 음극 자체 대칭 셀값, 조성별 진밀도. 25 °C는 명시된 **벌크 기준전도도**의 온도다.
- RW 측면 경계, 고립상 처리, 보행자 수·보수·수렴 오차, 구조별 입자 수·난수 시드·반복 수·계산 시간. Otsu의 실제 임계 회색값·해상도 수렴 시험.
- 입자별 접촉·소성 모델, 응력–변형률·스프링백·계면저항 분리값. 구조를 실제 작동 셀 성능으로 검증한 결과.

## 🔗 관련 카드

- [`otani2023_ionic_conductivity_path_resistance_separation_model`](otani2023_ionic_conductivity_path_resistance_separation_model.md) — N-122가 가리킨 b35 L262. **상별 3D 길의 굴곡도 → 상대전도도 → 독립 저항 대조**의 선행 방법. 후보에 제공된 서지 부분은 일치하며, 후속 카드의 수치 오인용은 제공 자료로 확인되지 않았다.
- [`thorat2009_quantifying_tortuosity_porous_liion`](thorat2009_quantifying_tortuosity_porous_liion.md) — 참고 [39] 원 논문 카드 (*J. Power Sources* 188 (2009) 592–600 · 원문 목록의 권 327 은 오식 §12): Fig. 8 양극 점선 \(\tau=1.8\varepsilon^{-0.53}\) (식 (14) · 공극률 0.30–0.60) 의 출처 [메인 세션 연결 2026-11-30].
- [`kaiser2018_ion_transport_limitations_assb_sulfide_electrodes`](kaiser2018_ion_transport_limitations_assb_sulfide_electrodes.md) — 이 논문을 참고 [11] 로 인용 (그 카드 §3-7 서론 문헌 표 · §11): 황화물 ASSB 전극의 EIS τ. 그 표의 Inoue 행 (ε 0.28 · τ 3.1 임피던스 · 4.7 재구성) 은 이 논문 본문 글에 없는 Kaiser 쪽 값이다 — 이 카드 = 영상 ε 0.290 · σ^R 실험 ≈0.090 · 재구성 ≈0.063 → \(\tau=\varepsilon/\sigma^R\approx3.2\) · 4.6 [카드 산술] [메인 세션 연결 2026-11-30].
- [`hlushkou2018_void_space_ion_transport_assb_cathode`](hlushkou2018_void_space_ion_transport_assb_cathode.md) — 이 논문을 참고 [18] 로 인용 (수치 ↔ 실험 유효 전도 비교 선례): LPSI–LCO 복합 양극의 FIB-SEM 재구성 random walk ↔ 전자차단 대칭셀 EIS — 같은 재구성 ↔ 실험 대조의 고체 전해질 판 [메인 세션 연결 2026-11-30].
- 정본 중복 확인 [메인 세션 대조 2026-11-30]: papers/ 파일 목록 · DOI `10.1016/j.jpowsour.2016.12.098` · ‘Kawase’ 검색 — 이 논문의 카드는 없었다 (인용 카드 = otani2023 [14] · kaiser2018 [11] · hlushkou2018 [18]; so2021_dem_fabrication_degradation_ductile_particles 의 재구성 모델 개관 ‘Inoue-Kawase FIB-SEM 3D [12]’ 는 그 [12] 가 이 논문인지 그 원문 목록으로 확인하지 않았다).

<!-- 끝 보고
slug inoue2017_porous_electrode_structure_effective_ionic_electronic_conductivity · 카드 282줄 · 크롭 첨부로 본 8 / 안 본 0
INDEX_DEM 절 제안: 흐름 밖 수송 방법 — 3D 재구성·상별 굴곡도·독립 전도도 실험
서지: 후보 성·권·쪽 일치, 제목·DOI 보완; queue Author 단독 표기와 달리 첫 쪽은 Inoue·Kawase
핵심: 영상 ε 양극/음극 0.290/0.262; 양극 이온 σR 재구성/실험 약 0.063/0.090; 부상 모형 n=3.8
카드 문제: 이웃 수치 오인용 확인 없음; 원문 Rion/3 폭, 부상 평탄값, Fig. 8 지수 등 §11
남은 [미확인]: 저항 측정 압력, 단일 전극 Rion 환산, RW 수렴·비용
못 한 것: 정본 중복·계보 확인, 파일·INDEX·비교 문서 편집 및 커밋
comparison_vs_ours_DEM: 공극 연산자와 상별·방향별 수송 검증만; 압밀 물성 이식 없음
남의 카드에 넣을 줄: [Inoue·Kawase 2017](inoue2017_porous_electrode_structure_effective_ionic_electronic_conductivity.md) — 액상 전극 영상 RW와 양극 대칭 셀·압축 전자저항 대조
의도 대조: 채움 (수송 방법; 후속 동일 교신은 별도 대조)
-->
- 🔗 인용 원 논문 카드 [메인 세션 연결 2026-11-30]: [`ogihara2012_porous_electrode_eis_symmetric_cell_ionic_resistance_tortuosity`](ogihara2012_porous_electrode_eis_symmetric_cell_ionic_resistance_tortuosity.md) — 대칭셀 + 전송선 모형 (TLM) 으로 다공 전극의 이온 저항 R_ion 을 재는 원 방법
