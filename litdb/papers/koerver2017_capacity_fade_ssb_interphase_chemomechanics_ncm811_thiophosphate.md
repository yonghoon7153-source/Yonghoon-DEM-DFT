<!-- digest 2026-11-30 · OpenAI API (3 순위 DEM 카드 기준) · slug `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`
본 카드 (꼴) = chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. N-163은 S8 후보 표의 행이 아니라 queue.json의 번호이며, 선정 근거는 p3_wishlist #1이다.
쪽 표기: 본문 PDF p.1–9 = 인쇄 쪽 5574–5582 (인쇄 쪽 = PDF 쪽 + 5573). SI PDF p.1–7 = S1–S7. Fig. S5는 SI p.S5에 “Figure 5”로 인쇄된 그림이다. 본문 Fig. 5와 다르다.
[인쇄] = 본문·캡션·그림 안 글자. [판독] = 첨부 크롭의 눈금 사이에서 곡선·기호 중심을 눈으로 보간한 근삿값. ±는 판독 폭이지 실험 오차가 아니다. [카드 산술] = 명시한 식으로 환산. [저자 해석]과 [카드 판정]은 관측과 구별한다. [미확인] = 받은 본문·SI에 해당 정보 없음.
첨부로 본 크롭 = fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_S1.png, fig_S2.png, fig_S3.png, fig_S4.png, fig_S5.png, fig_S6.png, fig_S7.png, fig_S8.png. 안 본 크롭 없음. 본문·SI의 쪽 그림으로 글자·단위·참고문헌도 대조했다. 손 크롭·다시 자른 것 없음 (크롭은 실행기 몫).
-->
# NCM-811/β-Li₃PS₄ 양극은 첫 충전에서 계면저항이 약 140 Ω 늘고 초기 용량의 29.5%를 돌려주지 못한다 — XPS는 전해질 산화를, SEM은 수축 뒤 남은 입자 둘레 틈을 지지하지만 두 원인에 저항을 나눠 배정할 수는 없다 — Koerver et al. (Chem. Mater. 2017)

> slug `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate` · DOI `10.1021/acs.chemmater.7b00931` · type `실험 · 벌크형 전고체전지 · 전류 중단 in situ EIS / ex situ XPS·SEM · Li–In 및 LTO 음극 대조` · PDF `802f9d50-6._Capacity_Fade_in_Solid-State_Batteries_Interphase_Formation_and_Chemomechanical_Processes_in_Nickel-Rich_Layered_Oxide_Cathodes_and_Lithium_Thiophosphate_Solid_Electrolytes.pdf` · digested `2026-11-30` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-30 · 메인 세션 대조 전
>
> **원제**: Capacity Fade in Solid-State Batteries: Interphase Formation and Chemomechanical Processes in Nickel-Rich Layered Oxide Cathodes and Lithium Thiophosphate Solid Electrolytes
> **저자 · 소속**: Raimund Koerver†, Isabel Aygün†, Thomas Leichtweiß‡, Christian Dietrich†, Wenbo Zhang†, Jan O. Binder†, Pascal Hartmann§,∥, Wolfgang G. Zeier*,†,‡, Jürgen Janek*,†,‡,§. † Institute of Physical Chemistry, Justus-Liebig-University Giessen, Heinrich-Buff-Ring 17, D-35392 Giessen, Germany; ‡ Center for Materials Research (LaMa), Justus-Liebig-University Giessen, Heinrich-Buff-Ring 16, D-35392 Giessen, Germany; § BELLA − Batteries and Electrochemistry Laboratory, Institute of Nanotechnology, Karlsruhe Institute of Technology, Hermann-von-Helmholtz Platz 1, D-76344 Eggenstein-Leopoldshafen, Germany; ∥ BASF SE, 67056 Ludwigshafen am Rhein, Germany. *Chemistry of Materials* **29** (2017), 5574–5582 · DOI `10.1021/acs.chemmater.7b00931` [인쇄 p.1].
> **이웃 카드 (링크만)**: [[puls2024]] · [[strauss2018]] · [[walther2020]]
> **절대값 전이**: 안 된다 — 140 Ω은 특정 두께·면적·하중·전압 이력의 β-Li₃PS₄ 복합 셀에서 적합한 **양극측 유효저항 증가분**이다. 단일 접촉의 저항, CEI 고유저항, LPSCl 물성이 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**Rint ②에 가져올 것은 ‘첫 충전에 양극측에서 남은 저항 증가’와 그 원인을 가리는 대조 방법이다.** 같은 시점에 산화종과 계면 틈이 모두 나타나므로, 전기화학적으로 쓰이는 CAM–SE 접촉이 줄었다는 해석은 지지되지만, 저항 증가 전부를 접촉면적 감소로 환산하는 것은 지지되지 않는다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 어느 전극에서 언제 변했나? | Li–In 셀의 첫 충전 OCV 3.2–3.4 V 구간에서 양극 계면항이 가장 가파르게 증가. 약 +140 Ω이 다음 방전에도 대부분 남는다. 음극항은 반대로 방전 말기에 치솟았다가 다음 충전에 회복한다. LTO로 바꿔도 양극항의 초기 증가가 남는다. | [인쇄] p.4–5, Fig. 2–4; [판독] Fig. S6, §3-5 |
| 화학의 독립 근거는? | 무통전 혼합물에는 없던 높은 결합에너지 성분이 첫 충전 후 S 2p와 P 2p에 생긴다. 50회 방전 상태에서 더 커진다. 가압 상태로 쉬게 한 혼합물에서는 저항이 늘어도 같은 산화 피크가 생기지 않는다. | [인쇄] p.5–7, Fig. 5, Fig. S3–S4 |
| 역학의 독립 근거는? | 미사이클 시료에서 밀착했던 NCM 이차입자와 SE 사이에 첫 충전 뒤 둘레 틈이 보이고, SE 쪽에 맞은편 입자 표면의 음각이 남는다. 50회 **방전** 후에도 유사하다. | [인쇄·영상 관측] p.7, Fig. 6a–f |
| 성능상 크기는? | 첫 충·방전 176/124 mAh g⁻¹, 효율 70.5%; 50회 방전 81 mAh g⁻¹. EIS 증가분에 대응하는 IR 강하는 약 25 mV, 정전류 곡선의 첫째–둘째 사이클 과전압 증가는 약 100 mV로 서로 다르다. | [인쇄] p.3–5, Fig. 1, Fig. 4, Fig. S1 |

⛔ **한정어:** EIS는 **위치와 이력**, XPS는 **표면 결합 상태**, 해체 후 SEM은 **접촉의 형상 흔적**을 준다. 같은 입자의 operando 면적·변형률·전류를 함께 잰 실험이 아니다. CAM–SE의 ‘전기 접촉’은 여기서 **Li⁺ 교환이 가능한 전기화학적 접촉**을 뜻한다. CAM–CAM 전자 전도망 단절을 직접 잰 결과로 인용하지 않는다.

## 0-1. ★ 고른 의도 대조

선정 기록: 후보 표 밖, p3_wishlist #1 — “충전 수축 → CAM–SE 전기 접촉 감소 · 계면상 형성 + 화학–역학”. 후속 인용 단서가 있는 세 카드의 해당 문장·수치는 제공되지 않았다. 후속 카드의 표현을 원저자의 측정값으로 소급하지 않는다.

| 의도의 문장 / 꼭 뽑을 것 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| 충전 수축 → CAM–SE 접촉 감소 | **채움 (정성)** | [인쇄] p.7, Fig. 6. 첫 충전 0.1 C, 4.3 V vs Li⁺/Li 후 둘레 틈; 50회 뒤에는 방전 상태에서도 음각·틈. 미통전 셀도 같은 방식으로 해체. 탈리튬화 격자 수축의 근거는 refs 41, 48이며 이 연구 자체의 회절 측정은 아니다. |
| 계면상 형성 + 화학–역학 | **채움** | [인쇄] p.1, 5–7, Fig. 4–6. 고전위에서 남는 저항, 전위를 가한 뒤의 산화 S·P, 충전 뒤 입자 둘레 분리가 서로 다른 근거다. 이후의 완만한 열화는 저자들이 주로 계속되는 계면 분해에 귀속한다. |
| 용량 감소·네 저항의 사이클 변화 | **채움** | [인쇄] p.3–5, Fig. 1–4. 25 °C, 양극 NCM:SE = 70:30 wt, 부피 47:53, 도전 탄소 없음. 네 저항은 **첫 두 사이클**, 장기 용량은 율속 시험 포함 50회. |
| XPS 산화 황·인 / SEM 계면 균열 | **채움 (종·균열의 뜻 제한)** | [인쇄] p.6–7, Fig. 5–6. 산화 S 163.5 eV(그림)/163.7 eV(본문), 산소 결합 P 성분 133.5 eV(그림). SEM의 핵심은 **이종 계면의 벌어짐**이다. 모든 NCM 파편이 충전 중 파괴됐다는 뜻이 아니다. |
| LTO 음극 대조 | **채움** | [인쇄] p.2, 5, SI p.S5–S7; [판독] Fig. S6. 음극을 바꿔도 첫 충전 양극항이 약 60→110 Ω, 다음 방전 시작 약 135 Ω. 증가량 자체가 Li–In 셀과 같지는 않다. |
| Rint ②에 쓸 숫자와 원인 분리 | **일부** | [인쇄] p.5, Fig. 4: ΔR_SE,cathode ≈140 Ω, 약 25 mV. **양극측 귀속은 가능; 화학 몫 몇 Ω, 접촉 상실 몫 몇 Ω인지는 [미확인].** EIS는 하중 유지 중, XPS·SEM은 해체 뒤. 기공·진밀도 기준 없음. |
| 가리킨 카드의 2차 인용 수치 대조 | **대조 불가** | [F]에는 `puls2024`, `strauss2018`, `walther2020`의 인용 사실만 있다. 줄 단위 불일치를 확인한 것은 없다. |

## 1. 한 줄 요약

β-Li₃PS₄의 전위 유도 산화가 남긴 저항성 양극 계면상(CEI)과, 탈리튬화한 NCM-811 주위에서 고체전해질이 다시 메우지 못한 틈은 **첫 사이클에 함께 시작하지만 서로 다른 관측으로 확인되는** 용량 손실 경로다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Koerver · Aygün · Leichtweiß · Dietrich · Zhang · Binder · Hartmann · Zeier · Janek | *Chem. Mater.* 29, 5574–5582 (2017) | 10.1021/acs.chemmater.7b00931 | LiNi₀.₈Co₀.₁Mn₀.₁O₂ / 결정성 β-Li₃PS₄; In, 대조 Li₄Ti₅O₁₂ 및 액체전해질 셀 | 벌크 압분체 전지 실험; 전기 등가회로 적합. 입자역학 계산 아님. [인쇄 p.1–3] |

- [인쇄 p.1] 접수 March 7, 2017; 수정 June 8, 2017; 발행 June 9, 2017. [인쇄 p.8] BASF SE 지원, 저자들은 경쟁적 재정 이해관계가 없다고 명시.
- 본문과 SI는 같은 연구다. SI 표지에는 **Isabel Dursun**, **Jan Binder**이며 제목도 “layered oxide cathodes **in contact with** lithium thiophosphate solid electrolytes”로 다르다 [인쇄 SI p.S1]. 정본 서지는 본문 첫 쪽을 쓴다.

## 3. 핵심 수치

아래 곡선값은 **축의 이웃한 두 눈금 사이에서 기호 중심 또는 선 끝을 보간**했다. 각 행에 해당하는 그림·눈금·판독 폭을 붙였다. 저자가 적은 값이 있는 곳은 그 값을 우선한다.

### 3-1. 무엇을 얼마나 잃었나 — Fig. 1, Fig. S1

| 위치 · 조건 | 결과 |
|---|---|
| [인쇄] p.3, Fig. 1a–b | 첫 충전 176, 방전 124 mAh g⁻¹ (활물질 기준), 효율 70.5%. 액체 셀 효율 85.9% (Fig. 1a 안 글자). 동일 NCM을 쓴 액체 셀에도 손실은 있으나 고체 셀보다 작다. |
| [카드 산술] p.3 | 첫 비가역 용량 = 176−124 = **52 mAh g⁻¹**, 충전량 대비 **29.5%**. 50회 방전 81을 첫 방전과 견주면 81/124 = **65.3%**. 이는 초기 효율도, 첫 충전 대비 보존율도 아니다. |
| [인쇄] p.2–3, Fig. 1b | 0.1, 0.25, 0.5, 1 C에서 각 5회 후 0.1 C로 복귀. 가역 용량은 0.25 C에서 66, 0.5 C에서 4 mAh g⁻¹, 1 C에서 얻지 못함. 0.1 C 평균 쿨롱 효율 99.1%; 저자 서술은 이후 충전 사이클당 1–2% 손실. 50회 값은 율속 시험을 포함한다. |
| [판독] Fig. 1a, p.3 | x 큰 눈금 30 mAh g⁻¹, y 0.5 V; 끝점 ±2 mAh g⁻¹, ±0.03 V. 고체 셀 둘째 충·방전 끝 ≈123/119 mAh g⁻¹, 50회 충전 끝 ≈80. 액체 셀 첫 충·방전 끝 ≈211/181. 고체 방전 끝은 ≈2.60 V, 액체 ≈2.70 V. 상한은 겹치지만 가로 길이는 다르다. |
| [판독] Fig. 1b, p.3 | y 눈금 25 mAh g⁻¹(±2), x 기호는 사이클별. 초기 0.1 C의 다섯째 방전 ≈114; 0.25 C로 바꾼 첫 충전 ≈77, 이어 충·방전이 겹친다. 복귀 첫 점은 충전 ≈99, 방전 ≈112이고 이후 ≈110에서 완만히 하락. 율속 전환 직후의 충·방전 한 쌍을 정상상태 효율로 쓰면 안 된다. |
| [인쇄] p.4, SI p.S2, Fig. S1a | 첫째–둘째 사이클 사이 과전압 증가 **≈100 mV**. Fig. S1의 정규화 가로축은 각 곡선의 용량을 같은 폭으로 펼친 것으로 절대 용량의 회복을 뜻하지 않는다. |
| [판독] Fig. S1a, SI p.S2 | x 눈금 0.2(±0.02), y 0.5 V(±0.04 V). 정규화 용량 ≈0.5에서 충전선은 첫째/둘째/50회 ≈3.84/3.94/4.06 V, 방전선은 첫째·둘째 ≈3.65–3.68, 50회 ≈3.52 V. 말단에서는 각각 상·하 차단 전압으로 모인다. |
| [판독] Fig. S1b, SI p.S2 | y 눈금 0.3 V(±0.03 V), x 큰 눈금 10회. 평균 충전/방전 전압은 초기 ≈3.90/3.64 V, 0.25 C ≈4.15/3.33, 0.5 C ≈4.29/2.78, 1 C ≈4.42/2.27–2.39. 0.1 C 복귀 뒤 ≈4.03/3.58 → 50회 ≈4.09/3.50 V. 고율에서 용량이 거의 없는 구간의 종축과 명목 전압창 사이에는 주의가 필요하다(§11). |

**관측과 해석:** 고율에서 거의 사라졌던 용량이 낮은 전류에서 상당 부분 돌아온다. 따라서 율속 시험 중 작은 방전량 전부가 비가역적인 활물질 소실은 아니다. 반면 첫 방전의 손실과 다음 충전의 과전압은 전류를 낮추는 것만으로 설명하지 못한다 [인쇄 p.3–5; 카드 판정].

### 3-2. EIS 원자료에서 부분 저항까지 — Fig. 2–3

- [인쇄 p.2, 4] 0.1 C = 214 µA cm⁻²에서 충전 또는 방전 **1 h마다 전류를 끊고 OCV에서** 7 MHz–1 Hz, 진폭 10 mV로 측정. 그림의 OCV는 직전 정전류 인가 전압이 아니다. 첫 충전 OCV <2.90 V에서 중·저주파 산란이 커 적합에서 제외했다. 초기 OCV는 방법 절에서 약 0.6 V. 저자들은 초기 활성화/형성 과정의 영향으로 본다.
- [판독 Fig. 2a, p.4] x는 **왼쪽으로 증가**(주 눈금 1 V), y는 1 h 간격. 약 1, 2 h의 전류 중단 가지가 각각 ≈1.3, ≈2.1 V까지 뻗고, 충→방 전환은 ≈7.4 h, 최종 방전은 ≈11.9 h 부근(±0.1 V, ±0.15 h). 가지 길이는 그 시간 동안 압력이 풀린 양이 아니다.
- [인쇄 Fig. 2b–c, p.4] 세로로 40 Ω씩 **그림상 이동**. 표시 주파수는 충전 26.5 kHz, 1.6 kHz, 9.7 Hz; 방전 12.2 kHz, 370 Hz, 3.4 Hz. 세로 위치 차 자체를 반원 저항으로 빼지 않는다.
- [판독 Fig. 2c, p.4] Re 눈금 100 Ω(±10–15 Ω). 낮은 OCV에서 높은 OCV로 갈 때 첫 골의 Re ≈470→505 Ω, 그 오른쪽 봉우리 ≈530→680 Ω, 저주파 끝 ≈610→845 Ω. 고주파 쪽 이동보다 우측 호의 성장이 크다.
- [판독 Fig. 2b, p.4] 같은 눈금(±10–20 Ω). 방전 초기에 첫 골 ≈480 Ω, 그 다음 봉우리 ≈660 Ω, 우측 끝 ≈800 Ω. 방전 말기 우측 끝이 ≈1,175 Ω까지 늘며 낮은 주파수 가지가 두드러진다. 이 늘어남 전부가 양극 CEI는 아니다.
- [인쇄 Fig. 3a–b, p.4–5] 예시는 첫 충전 OCV = **3.00 V vs Li–In**. 직렬로 이어진 네 개의 `(R∥Q)`(Q = constant phase element)로 Bode·Nyquist를 적합. 색 반원은 저자 표현으로 **“a guide-to-the-eye”**다. 중주파에 입계와 양극항이 겹치며 네 개의 독립된 실측 반원 지름을 자로 잰 것이 아니다.
- [판독 Fig. 3a, p.4] x는 Hz의 decade, |Z| 눈금 50 Ω(±8 Ω), 위상 4°(±1°). |Z|는 1 Hz ≈612 Ω, 10⁴ Hz ≈480 Ω, 10⁵ Hz ≈455 Ω에서 MHz 말단으로 가며 더 낮아진다. 위상은 저주파에서 0° 근처, kHz대 얕은 골 ≈−4°, 최고주파 끝 ≈−30°. **크기와 위상을 함께** 맞춘 사례다.
- [판독 Fig. 3b, p.4] 확대 Re 눈금 50 Ω, −Im 눈금 25 Ω(좌표 ±4/3 Ω). 실측 골 ≈(457,22), 넓은 봉우리 ≈(525,35), 우측 골 ≈(580,12), 마지막 작은 봉우리 ≈(590,14) Ω. 삽입 그림의 대부분을 벌크 호가 차지한다.

### 3-3. 네 저항 — 크기보다 ‘어느 가지가 언제 돌아오는가’

대표 정전용량은 저자의 부분회로 배정값이다 [인쇄 p.4–5]. 아래 Fig. 4 곡선값은 [판독 p.5]: OCV 눈금 0.2 V(±0.02 V), 저항 100 Ω(통상 ±5–10 Ω, 방전 끝 중첩점 ±20–30 Ω). **저자의 +140 Ω은 인쇄된 증가분**이고, 임의로 고른 두 극점의 차가 아니다.

| 부분회로 | 대표 C · 배정 | Fig. 4 첫 충전 → 첫 방전 → 둘째 사이클 |
|---|---|---|
| R_SE,bulk | ≈40 pF, 고주파 SE 체적 수송 | ≈450→483 Ω, 방전 ≈467–472 Ω, 다음 충전 ≈471–481 Ω. SOC 의존성이 작다. 전극 없는 SE의 463 Ω과도 규모가 맞는다 [인쇄 Fig. S8]. |
| R_SE,gb | 161 nF, 중주파 SE 입계 | 처음 ≈40–50→85 Ω, 첫 방전 끝 ≈110 Ω, 둘째 사이클 대체로 ≈85–100 Ω. 첫 사이클 약 +50 Ω, 특정 SOC와의 연관 없음 [인쇄 p.5]. 조립 하중에서 더 낮은 운전 하중으로 바뀐 뒤 복합체·SE가 이완한다는 것은 **저자 해석**. |
| **R_SE,cathode** | **≈1.1 µF**, 중주파 양극/SE 계면 | 첫 충전 ≈85→최소 70→약 205(3.4 V 부근)→255 Ω. 첫 방전을 높은 OCV에서 시작해도 ≈225 Ω로, 첫 충전의 낮은 기저로 돌아가지 않는다. 방전 말기의 추가 상승 ≈350–380 Ω는 다음 충전 초 ≈205 Ω로 크게 되돌아간다. 둘째 충전 ≈205→310 Ω, 둘째 방전 ≈240→440–455 Ω. **남는 바탕과 가역 진폭을 구별**한다. |
| R_SE,anode | ≈0.4 mF, 저주파 음극/SE 계면 | 첫 충전 ≈25–40 Ω. 방전 중 OCV <3.2 V에서 급증, 첫 방전 끝 ≈590 Ω, 둘째 충전 다시 수십 Ω, 둘째 방전 끝 ≈780 Ω. 본문은 **초깃값의 최대 2000%**, 다음 충전 ≈40 Ω로 회복이라 적는다 [인쇄 p.5]. 방전 중 Li–In에서 Li가 빠져나가며 저농도 합금의 반응이 느려진다는 해석. |

**전압축과 IR 검산**

- [인쇄 p.1–2, 5] 가장 큰 양극 변화는 **3.2–3.4 V vs Li–In**. 음극을 0.6 V vs Li⁺/Li로 두면 **3.8–4.0 V vs Li⁺/Li** [카드 산술: 각 OCV + 0.6 V]. 초록의 “above 3.8 V vs Li⁺/Li”와 대응한다. 보편적인 열역학적 산화 개시 전위를 정밀하게 측정한 것은 아니다.
- [인쇄 p.5] 저자의 세 값은 **≈140 Ω**, **“≈ 180 Ω·cm⁻²”**, **∼25 mV**. 면적 표기를 통상 ASR(Ω·cm²)로 조용히 고쳐 인용하면 안 된다.
- [카드 산술 p.2–3, 5] NCM 질량 = 12 mg × 0.70 = 8.4 mg. 활물질 로딩 10.7 mg cm⁻²를 쓰면 단면적 A ≈ 0.785 cm²; I = 214 µA cm⁻² × A ≈ 0.168 mA. **IΔR ≈ 23.5 mV**로 본문의 약 25 mV와 맞는다. 같은 A에서 ΔR/A ≈178 Ω·cm⁻²인 반면 **ΔR×A ≈110 Ω·cm²**. 후자는 기하 면적을 쓴 카드 환산이지 실접촉 면적 정규화값이 아니다.
- [저자 해석 p.4–5] EIS의 약 25 mV와 정전류 분극 변화 약 100 mV의 차이를 형성 효과와 연관 짓는다. **차액을 역학 몫으로 배정하는 식은 없다.** 방전 끝에서는 음극 저주파항도 동시에 치솟아 양극항의 세부 SOC 의존 해석이 특히 어렵다.

**정전용량 교차 확인.** [판독 Fig. S2, SI p.S2] y축 decade 사이를 로그 보간(대략 ±0.1 decade; 끝점·큰 오차막대는 ±0.2). 벌크 C ≈(3.4–4.0)×10⁻¹¹ F로 네 구간이 거의 수평. 입계 C는 첫 충전 ≈1.6→4→2 ×10⁻⁷ F, 이후 대체로 ≈2×10⁻⁷ F. 양극 C는 ≈1×10⁻⁶ F에서 시작, 첫 방전 끝 ≈6×10⁻⁶ F, 둘째 사이클 대부분 ≈2×10⁻⁶ F. 음극 C는 첫 충전 ≈1.5×10⁻⁴→1.2×10⁻³ F, 첫 방전 초 ≈1.8×10⁻³에서 끝 ≈2×10⁻⁵ F까지 떨어지고 둘째 충전에서 다시 ≈10⁻³ F대로 간다. **저항만이 아니라 C 규모와 이력이 다르다**는 것이 배정의 근거이지, C가 유일한 접촉면적 측정자는 아니다.

### 3-4. 화학 근거와 무통전 대조 — Fig. 5, Fig. S3–S4

| 시료·위치 | 관측 | 해석의 한계 |
|---|---|---|
| 순수 β-Li₃PS₄와 미통전 혼합 양극 [인쇄 p.3, 5–6, Fig. 5a–b] | PS₄³⁻의 P–S: S 2p **161.4 eV**, P 2p **131.9 eV**. 작은 P–S–P 배정 성분: S **162.7**, P **132.7 eV**. 순수 SE 황 신호의 약 **96 atom %**가 PS₄³⁻ 배정. 적어도 48 h 접촉한 혼합물 스펙트럼도 유사. | 작은 가교 성분은 pristine에도 있다. 이를 충전으로 생긴 산화 S로 세지 않는다. |
| 첫 충전 후 [인쇄 Fig. 5c, p.6] | 고결합에너지 어깨가 더해짐. 그림 S **163.5 eV**, 본문 설명 **163.7 eV**; 그림 P **133.5 eV**. S의 변화가 P보다 뚜렷하다. 비교값 P₂S₅ **162.6 eV**, S₈ **163.6 eV** [인쇄 p.6]. | 저자는 −S−S−, 길이가 다른 P–S–(S–)ₙ형 종을 가능한 설명으로 제시. S–Oₓ 배정과는 맞지 않고 P–Oₓ 성분은 검출됐다고 해석. 특정 단일 황 화합물이나 생성물 화학양론 확정 아님. |
| 50회 방전 후 [인쇄 p.5–7, Fig. 5d] | 두 신호 모두 더 넓고 산화 성분이 커진다. 저자 정량은 **P 2p 신호 내** 최고 결합에너지 성분 **7.2 atom %**, 저자 추산으로 **SE 약 1% 반응**. 단, 이 정량이 어느 시료 (첫 충전 c / 50 회 d) 의 값인지는 원문에 적혀 있지 않다 [미확인 — p.6 의 50 회 시료 문단 뒤 일반 모형 문단에 시료 지정 없이 나온다]. | 7.2%는 셀 전체의 산화물 질량분율이 아니다. XPS 표면 신호로 막 두께·전도도·피복률을 별도 결정하지 않았다. 벌크가 대체로 남고 반응이 계면에 집중된다는 간접 근거. |
| 무통전 press-cell 혼합물의 시간 대조 [인쇄 SI p.S3–S4, Fig. S3–S4; 본문 p.6] | 임피던스 증가와 달리 175 h 후에도 별도의 산화 S·P 성분이 필요하지 않다. 본문은 평형 대기를 “at least 180 h”로 기술. | **저항 증가만으로 화학 분해라고 판정할 수 없음.** 무반응은 이 표면 기법의 검출 범위에서의 결론이다. 전지를 사이클한 뒤의 접촉 상실량을 무통전 저항에서 빼는 대조가 아니다. |

- [판독 Fig. 5a–d, p.6; Fig. S4a–b, SI p.S4] 두 XPS 축 모두 **왼쪽이 높은 에너지**, 큰 눈금 2 eV(어깨 위치 ±0.2–0.3 eV), y는 a.u.이고 숫자 눈금 없음. Fig. 5a,b 및 Fig. S4의 두 시점 모두 S 주봉의 높은 에너지 쪽 동반봉이 ≈162.5–162.7 eV, P 주봉 쪽 동반 성분이 ≈132.7–132.9 eV에 겹친다. Fig. 5c에서는 새 어깨가 작고, d에서는 S의 ≈164–165 eV 꼬리와 P의 ≈133–134 eV 폭이 뚜렷하다. 각 행의 **주봉·가교 성분·새 산화 성분**을 나눠 읽는다. 최대 높이의 시료 간 차이를 농도차로 환산하지 않았다.
- [인쇄 Fig. S3a–d, SI p.S3] 무통전 혼합물 적합은 **R₁+(R₂∥Q₂)+(R₃∥Q₃)**로, 전지의 네 RQ와 다르다. Fig. S3a에는 as prepared, 4, 16, 64, 128 h를 표시했다.
- [판독 Fig. S3a–b, SI p.S3] a의 Re 눈금 50 Ω(±4 Ω): fresh 궤적의 좌·우 끝 ≈35/128 Ω, 우측 끝은 16 h ≈185, 64 h ≈240, 128 h ≈275 Ω. b의 |Z| 눈금 20 Ω(±3 Ω), 위상 2°(±1°): 약 1 Hz에서 |Z| ≈128 Ω, 10⁵ Hz 부근 ≈55–60 Ω, 고주파 끝 ≈37 Ω. 위상은 중간 골 ≈−14°, 이어 ≈−9°까지 돌아왔다가 고주파 끝 ≈−17°.
- [판독 Fig. S3c–d, SI p.S3] c의 시간 눈금 20 h(±3 h), R 눈금 500 Ω(±50 Ω). R₁은 수십 Ω로 거의 일정, R₂는 약 0.2→0.45 kΩ, R₃는 약 0.72→1.7 kΩ. 초기 수 시간 R_total ≈1.2 kΩ, 약 80 h ≈2.0 kΩ, 140–165 h ≈2.2 kΩ로 완만해진다. d의 y는 decade(±0.1 decade): C₂ ≈(2.5–3)×10⁻⁷에서 ≈1.5×10⁻⁷ F로 낮아지고, C₃는 ≈(0.7–1.0)×10⁻⁹ F 부근. **a,b의 보이는 실수축 폭과 c의 적합 저항합은 수치 규모가 다르다**(§11). 증가 방향을 대조에 쓴다.

### 3-5. 위치 대조 — LTO 음극과 전극 없는 분리층

- [인쇄 p.2, SI p.S5; Fig. S5] Li₄Ti₅O₁₂/β-Li₃PS₄ | β-Li₃PS₄ | NCM-811/β-Li₃PS₄. 0.1 C, 1 h 간격, 세로 오프셋 **30 Ω**. 충전 표시 주파수 12.4 kHz / 1.0 kHz / 6.4 Hz; 방전 13.1 kHz / 606 Hz / 2.1 Hz. OCV 기준이 LTO로 바뀌므로 Li–In 그림의 가로축 숫자와 직접 포개지 않는다(저자 LTO 전위 가정 **1.55 V vs Li⁺/Li**).
- [판독 Fig. S5a–c, SI p.S5] a의 가로 눈금 1 V(±0.1 V), 세로 1 h(±0.15 h). 시작 가지 끝 ≈0.4 V, 1·2 h 가지 끝 ≈0.75/1.35 V, 충→방 전환 ≈7.75 h, 마지막 ≈12.3 h. Re 눈금 100 Ω(±10–15 Ω): c는 첫 골 ≈340→315 Ω, 봉우리 ≈415→400 Ω, 우측 끝 ≈480→500 Ω. b는 높은 OCV에서 골 ≈325 Ω, 우측 끝 ≈505 Ω; 낮은 OCV에서 우측 끝 ≈950 Ω. 저주파 방전 가지는 음극을 바꿔도 커질 수 있다.
- [판독 Fig. S6, SI p.S6] x 눈금 0.2 V(±0.03 V), R 눈금 50 Ω(통상 ±5 Ω, 방전 끝 겹침점 ±15–25 Ω). **양극** 첫 충전 ≈65→60→110 Ω, 첫 방전 ≈135→250 Ω, 둘째 충전 ≈185→135→165 Ω, 둘째 방전 ≈155→335 Ω. **음극** 첫 충전 ≈38→30→65 Ω, 첫 방전 ≈15→320 Ω，둘째 충전 다시 ≈30–55 Ω, 둘째 방전 끝 ≈300 Ω. **벌크**는 첫 충전 ≈335→310, 첫 방전 ≈320→375, 둘째 방전 끝 ≈380 Ω. **입계**는 대개 ≈35–60 Ω, 방전 끝 ≈80–90 Ω. Li–In과 같은 것은 **양극항 상승이 유지되는 방향**이지 네 저항의 값·곡선 모양이 아니다.
- [판독 Fig. S7, SI p.S7] C 축 로그 decade(±0.1–0.2 decade). 벌크 ≈3×10⁻¹¹ F, 입계 ≈(3–5)×10⁻⁷ F. 양극은 첫 충전부터 둘째 방전 중반까지 ≈(2–3)×10⁻⁶ F, 둘째 방전 끝 ≈(6–8)×10⁻⁶ F. 음극은 첫 충전 ≈7×10⁻⁴→3×10⁻³ F, 첫 방전 최고 ≈10⁻² F에서 끝 ≈10⁻⁴ F로 하락; 둘째 방전에도 반복. 두 전극항을 구분하는 C 규모는 대체로 보존된다.
- [인쇄 Fig. S8, SI p.S7] 전지 전극을 붙이지 않은 **60 mg β-Li₃PS₄**, `(RQ)(RQ)` 적합: **R_SE,bulk = 463 Ω, α = 0.71**. α는 CPE 지수이지 기공률이 아니다. [판독 같은 그림] 두 축 큰 눈금 100 Ω(±6 Ω); 실측점은 대략 (300,130) → 골 (450,40) → 우측 가지 (550,355) Ω. 음영 호 전체가 실측된 것은 아니다. **전극을 빼도 남는 고주파항**이 벌크 배정의 별도 근거다.

### 3-6. 역학 근거 — Fig. 6은 무엇의 자국인가

| 해체 시점 | 사진에서 보는 것 [인쇄·영상, p.7, Fig. 6] | 어디까지 말할 수 있나 |
|---|---|---|
| a,b: 가압 조립, 미통전 | 일부 SE 균열은 있으나 구형 NCM 이차입자의 경계에 SE가 밀착. 스케일 바 a 2 µm, b 0.7 µm. | 해체 자체만으로 모든 입자 둘레에 틈이 생긴다는 설명에 대한 대조. 초기 접촉률이 100%라는 측정은 아니다. |
| c,d: 첫 충전 직후 | 4.3 V vs Li⁺/Li, 0.1 C. c에서 입자 둘레를 따르는 틈, d에서 SE와 NCM 맞은편 경계가 분리됨. 바 c 2 µm, d 0.5 µm. | 미세한 결정 간 균열 일반론보다 **이종 경계의 분리**가 관측의 핵심. 바 길이는 균열 폭이 아니다. |
| e,f: 50회 뒤 방전 상태 | 입자 주위의 틈과 SE 표면의 NCM 음각이 남는다. 바 e 2 µm, f 1 µm. | 예전에 밀착했던 경계가 벌어졌다는 증거. 세 시점은 같은 입자를 추적한 영상이 아니며, 시간당 접촉면적 감소율은 얻지 못한다. |

[저자 해석 p.7] Ni-rich NCM은 탈리튬화할 때 단위격자 부피가 줄고, 이미 눌러 만든 고체 복합체의 SE는 액체처럼 새 공간을 채우지 못한다. 따라서 일부 NCM은 다음 삽입 때 전기화학적으로 접근하기 어려워진다. **저자는 접촉 상실을 주로 초기 충전 손실에, 이후의 지속적 감소를 주로 느린 계면상 성장에 연결**한다. 입자 파편은 유발 혼합·셀 해체로도 생길 수 있다고 명시했다. 하중 유지 중 3D 빈틈을 촬영했거나, 방전 때 재접촉하는 입자의 비율을 셌던 것이 아니다.

## 4. ★ 방법 — 셀, 측정 순서와 입자역학에 대한 네 질문

### 4-1. 장치·재료·하중 이력

| 공정 | 시편·치수·조건 |
|---|---|
| 양극 분말 | [인쇄 p.2] BASF SE 공급 결정성 β-Li₃PS₄(공간군 Pmna)와 NCM-811. NCM은 250 °C 진공 Büchi 오븐에서 밤새 건조, Ar 글러브박스(H₂O, O₂ 각각 <0.1 ppm)에 보관. 양극 복합분 12 mg, NCM:SE = 70:30 질량비, 47:53 부피비, 마노 유발에서 15 min 혼합. [인쇄 p.3] NCM 면적 로딩 10.7 mg cm⁻²; 도전 탄소를 넣지 않아 탄소 부반응을 배제. 부피비는 **고체상 사이 비**이지 기공을 포함한 펠릿 상대밀도가 아니다. |
| 분리층·음극 | [인쇄 p.2] β-Li₃PS₄ 60 mg, 분리층 두께 ∼400 µm. In 포일(Alfa), **지름 6 mm**, 두께 **0.125 mm**, 보고 면적용량 약 **7.7 mAh cm⁻²**. In을 넣기 **전에** 분말 일축 압축. In 포일 지름을 양극 또는 금형 지름으로 쓰지 않는다. |
| 프레스 셀 | [인쇄 p.2, 5] 자체 제작 케이스. 조립 35 kN ≈445 MPa(방법)/446 MPa(논의). 운전 중 약 70 MPa(방법); 논의에는 **5 kN, 64 MPa, 일정 힘**. 네 셀을 사용했고 제시 자료는 대표적이라고 명시. [카드 산술 p.2] F/P로 얻는 조립 단면적 ≈78.7 mm²; **원형 가정** 등가 지름 √(4F/πP) ≈10.0 mm. 금형 내경의 실측 기재는 아니다. |
| LTO 대조 | [인쇄 p.2] 음극 복합분 30 mg, LTO:SE = 35:65 wt, 23:77 vol, 음극 용량 여유 5%. 인듐 셀의 정전류 단자전압 2.00–3.70 V, LTO 셀 1.00–2.75 V. 음극 기준 전위 가정 각각 0.6, 1.55 V vs Li⁺/Li. |
| 액체전해질 대조 | [인쇄 p.2] CR2032. 전극 NCM:Super P Li:PVdF = 90:5:5 wt, NMP 슬러리 24 h 교반, 에칭 Al 박에 도포, 공기 중 24 h 건조. 전극 지름 12 mm, 캘린더 압력 약 0.6 MPa, 진공 24 h 추가 건조. 지름 16 mm Celgard 2500, 전해액 15 µL, EC/EMC 50:50 wt, LiPF₆ 1 M. 탄소·바인더·전극 구조까지 달라 전해질 상만 바꾼 일변수 시험은 아니다. |
| 전기화학 | [인쇄 p.2–4] 온도 25 °C, C-rate 기준 NCM 200 mAh g⁻¹. EIS: BioLogic SP300, EC-Lab, OCV에서 주파수 스윕; 부분 저항 적합은 RelaxIS. 장기 충·방전은 MACCOR. 원문 표현은 “after 1 h of galvanostatic cycling at 214 μA/cm² (0.1 C)”(p.2). **1 h는 전류를 흘린 간격**이지 매번 OCV에서 1 h 완화시켰다는 뜻이 아니다. |
| XPS | [인쇄 p.3] 해체한 펠릿을 Ar 이송 용기로 PHI5000 Versa Probe II(Al anode)에 전달, Ar 에칭 없음. SXI로 균질한 위치 선택, 조사면 100 µm × 1400 µm, 100 W, pass energy 상세 23.5 eV/서베이 187.9 eV. C 1s 284.8 eV 보정, 황 증발을 줄이기 위해 −80 °C, CasaXPS V2.3.17. S/P 2p 더블릿 세기비 1:2, 분리폭 1.21/0.87 eV. 이 온도는 **XPS 측정 온도**다. |
| SEM | [인쇄 p.3, 7] 해체 후 양극 조각을 Merlin 고해상도 SEM(Carl Zeiss AG)으로 촬영. 미통전, 첫 충전, 50회 방전 상태를 비교. “Representative cells were disassembled and fragments of the composite cathode extracted.”(p.7). 대표 셀이 평균에 얼마나 가까운지, 시야 선정 분포·반복별 곡선은 [미확인]. |

### 4-2. 이 묶음의 네 질문 (i)–(iv)

| 질문 | 원문의 범위와 판정 |
|---|---|
| (i) 단단한 구·독립 점접촉 DEM의 한계를 직접 말했나? | **없음.** 계산은 전기회로 적합이다. “Four resistances are required for a sufficient fit of the spectrum” (p.4). 이 문구는 스펙트럼의 필요한 항 수이지 접촉 모형의 자유도나 겹침 한계가 아니다. |
| (ii) 큰 소성변형의 계산 어려움·우회·비용은? | **입자 계산 없음.** “As SEs show quite limited plasticity and are unable to flow or infiltrate pores” (p.2)는 새 틈을 고체가 채우지 못한다는 **운전 중 재료 거동의 해석**이다. 탄소성 법칙, 입자 수, 격자, 시간 적분, 맞춘 항복값, 계산 비용·수렴 검증은 제시하지 않는다. |
| (iii) 차원과 전이는? | 물리 시편은 벌크 전지, SEM은 해체 조각의 **2D 표면상**. “A negative imprint of the surface morphology of the NCM particles is found on all edges in the solid electrolyte surface” (p.7)는 관찰된 경계에 관한 문장이다. 3D 면적 재구성·2D→3D 전이 법칙 없음. |
| (iv) 탈압을 다뤘나? | “for the battery cycling, a much lower constant force of 5 kN (64 MPa) is applied” (p.5). 조립 압력에서 **작동 하중으로 낮추고 유지**했으며, 완전 제하 후 SEM·XPS용으로 해체했다. 제하 변위·시간별 두께 회복을 재지는 않았다. Fig. S3 시간 이완도 springback 시험이 아니다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.3, SSB/LIB 전압–용량과 율속 전환·장기 용량 | 첫 비가역 용량과 고율 분극을 구별 |
| Fig. 2 · `fig_2.png` | p.4, 전류 중단 시점과 충·방전 Nyquist | OCV 기준·주파수·오프셋 확인 |
| Fig. 3 · `fig_3.png` | p.4, Bode·Nyquist와 네 RQ 적합 | Rint ②의 배정 근거와 호 중첩 |
| Fig. 4 · `fig_4.png` | p.5, 첫 두 사이클의 네 부분 저항 | 양극의 잔류 증가와 음극의 가역 급증 분리 |
| Fig. 5 · `fig_5.png` | p.6, 순수·혼합·첫 충전·50회 S/P 2p | 산화종을 pristine 가교종과 대조 |
| Fig. 6 · `fig_6.png` | p.7, 해체 SEM 세 시점 | 입자 둘레 틈·음각과 미통전 대조 |
| Fig. S1 · `fig_S1.png` | SI p.S2, 정규화 곡선·평균 전압 | 100 mV 분극과 율속 이력 |
| Fig. S2 · `fig_S2.png` | SI p.S2, Li–In 네 부분 정전용량 | R뿐 아니라 C의 규모·이력 대조 |
| Fig. S3 · `fig_S3.png` | SI p.S3, 무통전 혼합물의 R·C 시간 변화 | 저항 상승 단독으로 CEI를 진단하지 않기 |
| Fig. S4 · `fig_S4.png` | SI p.S4, 무통전 혼합 직후와 175 h의 XPS | 단순 접촉과 전위 인가 구별 |
| Fig. S5 · `fig_S5.png` | SI p.S5, LTO 셀 EIS, 인쇄 제목은 “Figure 5” | 음극을 바꾼 위치 대조 |
| Fig. S6 · `fig_S6.png` | SI p.S6, LTO 셀 네 저항 | 절대 Ω가 아닌 양극항 변화 방향 비교 |
| Fig. S7 · `fig_S7.png` | SI p.S7, LTO 셀 네 정전용량 | 저주파 음극항 구별 |
| Fig. S8 · `fig_S8.png` | SI p.S7, 전지 전극 없는 β-Li₃PS₄ | 벌크 저항 배정 확인 |

## 6. Post-processing ★

1. **전압의 기준과 측정 순간을 붙인다.** 주 셀의 단자전압/OCV와 Li⁺/Li 기준 양극 전위를 구별한다. 충전과 방전에서 같은 OCV를 다시 지날 때의 R을 비교해야 가역성과 남은 변화를 구별할 수 있다. Fig. 4의 각 충전 구간은 왼쪽→오른쪽으로 OCV 증가, 방전 구간은 왼쪽→오른쪽으로 OCV 감소다.
2. **저항을 배정하는 순서:** 먼저 전극 없는 분리층의 고주파 호(Fig. S8), 그다음 중주파의 입계/양극항과 C 규모(Fig. 3, Fig. S2), 마지막으로 음극을 교체했을 때도 남는 양극항(Fig. S5–S7)을 본다. 이 순서는 전지 전체의 우측 실수축 끝을 곧바로 Rint로 쓰는 오류를 막는다. 첫 충전 극저 OCV의 산란 자료는 제외한다.
3. **화학 판정:** 순수 SE → 미통전 혼합물 → 첫 충전 → 장기 방전 시료에 일관된 더블릿 모형을 적용한다. 별도 장시간 미통전 시료의 XPS를 대조한다. 고결합에너지 어깨의 **출현**은 관측; 산화 CEI, 가능한 S–S 결합과 국소 이온전도 저하는 해석이다. XPS 세기로 국소 계면저항을 직접 측정하지 않았다.
4. **역학 판정:** 분말 조각의 존재보다 **맞물렸던 두 재료의 서로 대응하는 표면**을 근거로 삼는다. 미통전 해체 대조·SE 음각·방전 후 잔류 틈이 함께 있어 단순 해체 인공물 설명을 약화한다. 분리막과 양극 공극을 합한 총 기공률, 접촉면적 분율, 기공 폭 분포, 전자 경로 단절률은 산출하지 않았다.
5. **분리 가능한 것과 불가능한 것:** 예를 들어 접촉한 면이 작아지거나 그 면의 단위면적당 계면 전도도가 낮아져도 양극의 유효 R은 모두 커질 수 있다 [카드 추론]. 여기서는 XPS·SEM으로 **두 원인의 존재 근거**를 나누지만, 한 개의 양극 RQ에서 **두 저항 기여분을 역산할 식이나 독립 면적 측정은 없다**.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 논문 쪽 비교 항목 | 값 · 위치 · 조건 |
|---|---|
| 출발 조성·시편 | [인쇄 p.2–3] NCM-811/β-Li₃PS₄ 70:30 wt, 47:53 vol, 양극분 12 mg, 무탄소. |
| 압력 이력 | [인쇄 p.2, 5] 조립 35 kN(445/446 MPa) → 운전 5 kN(64 MPa; 방법에는 약 70 MPa). EIS는 누른 채, 영상은 해체 뒤. |
| 결과 전 대조용 전기 항목 | [인쇄 p.5, Fig. 4] 양극항 첫 충전 약 +140 Ω, 가장 큰 변화 3.2–3.4 V vs Li–In, 이후에도 대부분 남음. 전극 없는 SE 463 Ω [인쇄 Fig. S8, SI p.S7]. |
| 결과 전 대조용 형상 항목 | [인쇄 p.7, Fig. 6] 미통전 밀착 → 첫 충전 둘레 틈·SE 음각 → 50회 방전에도 잔류. 실접촉 면적·수축률 수치는 없음. |
| 별도 화학 대조 | [인쇄 Fig. 5, Fig. S4] 충전 뒤 산화 S·P, 175 h 무통전 혼합물에는 대응하는 새 성분이 없음. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**랩 기준과 문헌 조건을 분리한다.** 우리 순수 LPSCl의 기준은 300 MPa 기공률 10–13%, 진밀도 1.64 g cm⁻³로 고정한다 [지시서 B/E]. 여기서 쓴 β-Li₃PS₄의 47:53 부피 조성이나 463 Ω [인쇄 p.2, Fig. S8] 중 어느 것도 그 기준에 나란히 놓을 **순수 SE 기공률**이 아니다. 우리 DEM의 18배 연화·E_eff 1.35 GPa는 재배열·입계 미끄럼·미세 파괴 등 빠진 입상 기전을 포괄한 유효값이고 Heckel P_y는 138 MPa다. MPM의 E = 1.53 GPa, σ_y = 0.30 GPa, ν = 0.49와도 문헌의 **성형압력**을 물성처럼 견주지 않는다 [우리 값: 지시서 B/E].

| 계획의 자리 | 얻을 것 | 얻지 못하는 것 |
|---|---|---|
| **단계 0 · 결과 전 대조 항목** | 총 기공, CAM–SE가 맞닿은 면, 그 면에서 전기화학적으로 살아 있는 부분을 **다른 관측량으로 먼저 정의**한다. Fig. 5–6은 틈과 반응층이 같은 상태에서 함께 생길 수 있음을 보인다. 미통전/첫 충전/방전 후, 하중 유지/해체 후 표지를 사전 고정한다. | 원문은 영상 기공 판정 문턱, 접촉면적 알고리즘을 주지 않는다. |
| **단계 5 · 단계 6** | 복합 압분체에 대해 **조립 하중 → 운전 하중 → 해체**를 별도 상태로 보고한 외부 사례. 사이클에 의한 CAM 수축과 외부 하중 제거 효과를 구별할 실험 대조가 필요하다. | 압밀 곡선·AM 하중 몫·탈압 복원량 없음. 관측한 틈을 순수 기계 제하에 의한 것으로 돌릴 수 없다. |
| **단계 7 · 후보 D0** | 접촉망 수송의 망 연결 여부와 **연결된 접촉의 계면 전도 특성**을 나눠 보고할 근거. Fig. 4는 셀 규모의 유효 R, Fig. 6은 국소 접촉의 정성 대조. | DEM 접촉 하나의 conductance, 퍼콜레이션 문턱·Furnas dip·힘 사슬·파괴 법칙 없음. |
| **후보 A′-0 · 조건 R2 · U3** | 분리·잔류 압흔을 각각 볼 필요가 있다는 **형상상의 유사 사례**. Fig. 6의 SE 음각은 이전 접촉의 증거다. | U3의 구 압입–인발 곡선이 아니다. 마찰·분리 에너지·압흔 깊이나 R2 규칙을 보정하지 못한다. |
| **조건 R6 · R7** | SE가 새 틈을 채우지 못했다는 해석과, NCM 파편이 유발·해체에서 생길 수 있다는 주의(p.7)는 형상·파괴 관측을 구별하는 데 쓰인다. | SE 입자의 소성 변형장, AM의 운전 중 파괴율·강도는 없다. |
| **흐름 밖: Rint ②·사이클 열화** | Fig. 4의 첫 충전 잔류분, 무통전 이완+XPS, 음극 교체, 전극 없는 분리층을 묶어 **양극측 배정**을 시험한다. 화학 또는 역학 단독 원인이라는 해석에는 반대 근거가 된다. | CEI/접촉 상실의 Ω 또는 용량 분할, LPSCl로의 절대값 전이 없음. |
| **직접 근거 없음 (묶음)** | 단계 1–4; 후보 A·A′·B·C·C′·M0; U0–U2·U4–U6; R1·R3–R5. | 메모리·해상도·접촉 알고리즘·항복 보정·하중 분담·입자 경계 기억·springback·Heckel 적합을 시험하지 않았다. |

**분업 판정:** 이 논문은 DEM의 접촉망 수송을 **계산하지 않고 그 해석에 필요한 전기화학적 대조**를, MPM의 입자 형상·공극 채움을 **계산하지 않고 결과와 견줄 국소 형상**을 제공한다. 양쪽 공통의 기공·Heckel 자료는 없다. 두 모델은 각각 실험에만 맞춘다. 이 논문의 Ω를 어느 모델의 피팅 목표로 삼거나 두 모델을 서로에게 맞추지 않는다. 독립 실험 대조 뒤 두 결과가 일치하면 교차검증, 다르면 각 모델이 생략한 기전의 크기를 따질 근거다.

## 9. 적용 인사이트

1. **Rint ②의 열을 ‘초기값 / 첫 충전 뒤 남은 증가 / 방전 말기 가역 변화’로 나눈다.** Fig. 4의 양극 잔류분과 음극 말기 급증은 같은 전지에서 동시에 존재한다. 동일 전압 기준·같은 충방전 방향·같은 하중에서 비교한다.
2. **접촉망의 두 가설을 독립적으로 시험한다.** 기하 변화만 허용한 경우와, 맞닿은 면의 계면 수송 특성도 변하는 경우를 나눈다. 전기 결과만으로 둘을 선택하지 말고 같은 상태의 영상과 표면 화학을 요구한다(Fig. 4–6). 이는 결과 전 비교 설계이지 +140 Ω에 맞추라는 뜻이 아니다.
3. **무통전 대기군을 둔다.** 같은 조립·운전 하중 이력에서 전위 인가 없이 둔 시료도 EIS가 변한다. Fig. S3–S4처럼 시간 이완과 산화종을 같이 확인해야 단순 저항 증가를 전해질 분해로 오인하지 않는다.
4. **탈압 사진에는 같은 방식으로 해체한 미통전 대조를 붙인다.** 입자 파편 수보다 둘레 틈·반대쪽 음각을 먼저 기록한다. 작동압에서 얻은 전기 신호와 해체 뒤의 면적을 동일한 순간의 관측량으로 나누지 않는다(Fig. 6).

## 10. 인용 가능 문장

아래 영문은 원문 문장 또는 연속된 짧은 발췌다. 오른쪽은 그 문장으로 뒷받침할 수 있는 주장이다.

| 위치 | 원문 | 인용할 때의 뜻 |
|---|---|---|
| p.1, 초록 | “most of the interphase formation takes place in the first cycle, when charging to potentials above 3.8 V vs Li⁺/Li.” | 형성의 주 시점·전압 기준 |
| p.2, Cell Assembly | “Powders were compressed uniaxially at 35 kN before adding the indium foil” | In 투입 전 성형 |
| p.2, Cell Assembly | “During electrochemical experiments, a reduced pressure of approximately 70 MPa was applied.” | 무하중 운전이 아님 |
| p.2, Cell Assembly | “A total of four cells were used, and the shown data are representative for all collected data.” | 대표 데이터, 평균±분산은 아님 |
| p.3, Battery Performance | “No conductive carbon is added to purely focus on decomposition behavior of the solid electrolyte and avoid side reactions of carbon.” | 무탄소의 실험 의도 |
| p.3, Battery Performance | “No reversible capacity was achieved at 1 C.” | 정해진 조건의 율속 한계 |
| p.3, Battery Performance | “The discharge capacity is 81 mAh/g after 50 cycles (which includes the rate capability test).” | 율속 이력 포함 |
| p.4, In Situ Impedance Spectroscopy | “During the impedance measurement, the battery cell was kept at open circuit voltage.” | EIS 측정 상태 |
| p.4, 같은 절 | “Four resistances are required for a sufficient fit of the spectrum” | 등가회로 적합의 항 수 |
| p.4, Fig. 3 캡션 | “The colored semicircles represent a guide-to-the-eye.” | 색 호는 독립 측정값이 아님 |
| p.5, EIS | “The high frequency resistance is virtually independent of the SOC” | 벌크항 배정 |
| p.5, EIS | “this observed resistance increase is almost fully irreversible and maintained in the following discharge.” | 첫 충전 양극항의 기억 |
| p.5, EIS | “The strongest increase takes place between the OCV of 3.2 and 3.4 V.” | 셀 OCV와 Li 기준 구별 |
| p.5, EIS | “the solid cathode composites are not 100% dense” | 정성 진술. 압력–기공 곡선은 아님 |
| p.5, EIS | “This may be due to the simultaneous steep resistance increase of the low frequency semicircle, RSE,anode.” | 방전 중 양극항 해석 한계 |
| p.6, XPS | “XPS spectra remain identical before and after the equilibration period” | 무통전 시간 대조 |
| p.6, XPS | “Peak changes due to electrochemically induced oxidation are more emphasized in the S 2p line, rather than P 2p.” | 두 원소 신호의 상대 명료도 |
| p.6, XPS | “This additional sulfur species cannot be correlated stoichiometrically to the simultaneously formed phosphorus species” | 생성물 화학식 단정 금지 |
| p.7, XPS | “Most of the interphase has formed after the first charging cycle, as supported by the impedance analysis” | 초기 형성 뒤 성장 둔화 |
| p.7, Cathode Microstructure | “After charging, the particles of the active material are surrounded by a spherical gap” | SEM에서 본 형상 |
| p.7, 같은 절 | “While mechanically induced contact loss is possible after disassembling” | 해체 인공물 가능성 인정 |
| p.7, 같은 절 | “During delithiation, the unit cell volume of NCM shrinks” | 선행 회절 문헌을 이용한 해석 |
| p.7, 같은 절 | “no additional solid electrolytes can fill the emerging voids.” | 고체에서 접촉이 저절로 회복되지 않는다는 설명 |
| p.7, 같은 절 | “the ongoing capacity fade can be attributed to the propagating interphase formation and decomposition reaction.” | 장기 열화의 **저자 귀속**, 정량 분해 아님 |

**보고서용 한국어 문장:** “Koerver 등은 NCM-811/β-Li₃PS₄ 전지의 첫 충전에서 양극측 적합 저항이 약 140 Ω 증가해 다음 방전에도 대부분 남는 것을 관찰했다. 충전 후의 산화 S·P 신호와 NCM 둘레의 틈은 계면상 형성과 접촉 상실을 각각 지지하지만, 두 과정의 저항 기여율은 분리되지 않았다.” [인쇄 p.5–7, Fig. 4–6; 마지막 절은 카드 판정]

## 11. 주의/한계

**원문 내부 불일치와 사용 규칙**

| 위치 | 대조·검산 | 카드에서 쓰는 방식 |
|---|---|---|
| 전류밀도: p.2 ↔ SI p.S2 Fig. S1 캡션 | [인쇄] 0.1 C가 **214 µA cm⁻²** ↔ **2.14 A cm⁻²**. [카드 산술 p.3] 200 mAh g⁻¹ × 0.0107 g cm⁻² × 0.1 h⁻¹ = 0.214 mA cm⁻². SI 표기는 이 값의 **10⁴배**. | 전기화학 조건은 본문 값. SI의 약 100 mV와 전류밀도 오기는 구분. |
| 면적 단위: p.5 | [인쇄] 140 Ω 옆에 ≈180 Ω·cm⁻²; 음극 40 Ω 옆에도 ≈50 Ω·cm⁻². [카드 산술 §3-3] 140/0.785 ≈178이지만 통상 ASR은 140×0.785 ≈110 Ω·cm². | “180 Ω·cm²”로 전재 금지. 기준값은 **증가분 140 Ω**. |
| 압력: p.2 ↔ p.5 | [인쇄] 445/446 MPa는 반올림 수준. 운전압은 약 70 / 64 MPa. [카드 산술] 5 kN / 78.7 mm² ≈63.5 MPa. | 70과 64를 별개 압력 실험 두 점으로 쓰지 않는다. |
| 전압창: p.2 ↔ p.3, Fig. 1, Fig. S1 | [인쇄] 단자 하한 2.00 V, Li–In 전위 0.6 V 가정 → [카드 산술] 양극 하한 **2.60 V**, 상한 3.70+0.60 = 4.30 V. 결과 절·캡션은 **2.7–4.3 V**. [판독] Fig. 1a 고체 셀 끝 ≈2.60±0.03 V. 또한 Fig. S1b 고율의 평균 전압으로 표시한 값 일부는 명목 창 밖(§3-1). | 명목 창·단자 설정·판독을 분리. 고율 평균의 정의나 보정은 [미확인]. |
| 표식: Fig. 1b, p.3 | 캡션은 red triangles = charge, blue circles = discharge. 그림 범례와 기호는 **파란 빈 사각형 = charge, 붉은 빈 사각형 = discharge**. | 본문 176/124와 그림 내부 범례로 방향 결정. |
| 무통전 대기: p.6 ↔ SI p.S4 | [인쇄] 본문 “at least 180 h”, Fig. S4는 **175 h**; p.6의 “at least 48 h”는 pristine 성분 접촉 설명. | 서로 다른 문맥의 시간 표기를 합치거나 정확히 같은 종료 시점이라고 단정하지 않는다. |
| 무통전 EIS: Fig. S3a–c, SI p.S3 | [판독 §3-4] fresh Re 우측 끝과 저주파 \|Z\|는 약 130 Ω인 반면 c의 초기 R₂+R₃만 ≈0.2+0.72 ≈0.92 kΩ [카드 산술]. 측정 주파수 끝과 적합 저항합은 원리상 같은 양이 아닐 수 있으나 패널 사이 규모를 잇는 설명이 없다. | 절대 저항을 전지 양극항에서 차감하지 않는다. |
| 산화 S: Fig. 5c ↔ p.6 | [인쇄] 그림 163.5 eV, 설명 163.7 eV. | 두 값을 병기. 0.2 eV 차이로 생성물 두 종을 특정하지 않는다. |
| 장기 시료 이력: p.3 ↔ p.6 | Fig. 1의 50회에는 율속 시험 포함; XPS 설명에는 “cycled 50 times at 0.1 C”. | 50회 시료들을 동일한 셀·전류 이력으로 연결하지 않는다. |
| SI 이름·그림: p.8 ↔ SI | 본문 SI 안내문에는 **Li₄Ti₅O₁₀**, 방법·SI의 실제 음극은 **Li₄Ti₅O₁₂**. SI p.S5 캡션 “Figure 5”; SI p.S7 Fig. S7 캡션 색 설명은 R 기호지만 종축·범례는 **C, F**. SI 저자·제목 표기 차이는 §2. | LTO 화학식·그림 안 변수·본문 서지를 따른다. |

**관측 한계:** 서로 다른 셀에서 얻은 단면상·표면 스펙트럼·전지 EIS를 결합한 인과 해석이다. Fig. 4의 가역 성분을 모두 면적 변화로, 잔류 성분을 모두 CEI로 대응시키는 법은 없다. 첫 형성 중에는 인가 전압과 OCV가 다르고, 방전 끝은 음극항의 불확실성이 크다. Fig. 6의 대칭적인 SE 껍질과 미통전 대조는 해체 인공물 가능성을 낮출 뿐 없애지 않는다. 원문은 첫 충전 손실의 두 경로를 제시했지, 사이클마다 파괴가 늘거나 모든 틈이 영구적임을 보이지 않았다.

## 12. 참고문헌 — 우리가 더 볼 것

아래는 원문 목록의 서지다(쌍점·화학식은 가독성을 위해 유니코드 표기). 이 논문이 인용했다는 것과 인용 문헌 원문까지 검증했다는 것은 다르다.

- **(13)** Sakuda, A.; Hayashi, A.; Tatsumisago, M. Sulfide Solid Electrolyte with Favorable Mechanical Property for All-Solid-State Lithium Battery. *Sci. Rep.* **2013**, *3*, 2261. [인쇄 p.8] — 황화물의 냉간 성형성 근거; 압력·밀도 정의 원문 확인 후보.
- **(29)** Zhang, W.; Weber, D. A.; Weigand, H.; Arlt, T.; Manke, I.; Schröder, D.; Koerver, R.; Leichtweiß, T.; Hartmann, P.; Zeier, W. G.; Janek, J. Interfacial Processes and Influence of Composite Cathode Microstructure Controlling the Performance of All-Solid-State Lithium Batteries. *ACS Appl. Mater. Interfaces* **2017**, *9*, 17835–17845. [인쇄 p.8–9] — 조립법·복합 양극 미세구조·음극 임피던스 배정의 선행 근거.
- **(40)** Zhang, W.; Schröder, D.; Arlt, T.; Manke, I.; Koerver, R.; Pinedo, R.; Weber, D. A.; Sann, J.; Zeier, W. G.; Janek, J. Electro(chemical) Expansion during Cycling: Monitoring the Pressure Changes in Operating Solid-State Lithium Batteries. *J. Mater. Chem. A* **2017**, *5*, 9929–9936. [인쇄 p.9] — 하중하 전지에서의 압력 추적; 해체 SEM의 시점 한계를 보완할 후보.
- **(41)** Kondrakov, A. O.; Schmidt, A.; Xu, J.; Geßwein, H.; Mönig, R.; Hartmann, P.; Sommer, H.; Brezesinski, T.; Janek, J. On the Anisotropic Lattice Strain and Mechanical Degradation of High- and Low-Nickel NCM Cathode Materials for Li-Ion Batteries. *J. Phys. Chem. C* **2017**, *121*, 3286–3294. [인쇄 p.9] — 이 카드에서 직접 재지 않은 Ni-rich NCM의 격자 변형.
- **(48)** Ishidzu, K.; Oka, Y.; Nakamura, T. Lattice Volume Change during Charge/Discharge Reaction and Cycle Performance of Li[NiₓCoᵧMn_z]O₂. *Solid State Ionics* **2016**, *288*, 176–179. [인쇄 p.9] — 조성별 격자 부피 변화; 입자 둘레 틈을 체적수축률로 오독하지 않기 위한 원자료 후보.

## 13. [미확인] 목록

- **원인 분할:** CEI 저항과 접촉 상실 저항 각각의 Ω·분율, 각각에 의한 52 mAh g⁻¹ 손실의 몫. CEI 두께·전도도·완전한 조성·공간분포.
- **형상:** 작동 중/해체 후 3D 접촉면적, 기공률, 틈 폭 분포, 입자별 수축률, NCM 파괴 시점·파괴율, 방전 시 재접촉률. 진밀도·압력별 기공곡선·완전 제하 복원량.
- **프레스:** 금형 실측 내경, 벽·펀치 재료와 마찰, 충전 높이·양극층 두께, 분말 입도분포, 압력 램프·유지 시간·완전 제하 속도. 액체 대조 캘린더의 롤 지름·간극. 6 mm는 In 포일 치수다.
- **전기·통계:** 각 EIS 전류 중단 후 스윕 전 대기 시간, 모든 적합 파라미터의 공분산·대안 회로와의 식별성, 네 셀의 개별 수치·시야별 통계·대표 곡선 선정 방식. Fig. S3 패널 간 규모 차이와 Fig. S1b 고율 평균의 상세 정의.
- **계산:** 입자역학 모델·접촉 법칙·격자·계산 비용·기계 물성 피팅·2D→3D 규칙은 연구 대상이 아니다.

## 🔗 관련 카드

- [[puls2024]] · [[strauss2018]] · [[walther2020]] — [F]에 적힌 후속 인용 키만 표시했다. 연결할 근거는 **첫 충전의 전기화학적 접촉 상실 및 산화 CEI**, 정량값은 **Li–In 셀 양극항의 ΔR**이다. 세 카드의 2차 인용 문장은 제공되지 않아 오류를 특정하지 않는다.
- [F]의 메인 세션 중복 기록은 정본 파일 목록·제목 검색 0건, `koerver2018`은 다른 논문. 이 API에서 별도로 확인한 동일 저자·동년 카드 또는 고칠 이웃 카드 줄은 없다. 정본 확인 못 함 (API).

<!-- 끝 보고
slug: koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate · 카드 약 265줄 · 크롭 첨부로 본 14 / 안 본 0 · 손/재크롭 0
INDEX_DEM 절 제안: 실험 대조 → 복합 양극 CAM–SE 접촉 상실·Rint ② (사이클 열화)
서지: Chem. Mater. 29 (2017) 5574–5582로 끝 쪽 확인; SI Dursun·Jan Binder와 제목 문구는 본문 Aygün·Jan O. Binder와 구별
핵심: 첫 충·방전 176/124 mAh g⁻¹ · 첫 충전 양극 ΔR ≈140 Ω · EIS 환산 약 25 mV
카드 문제: 원문 내부 단위·전압창·범례·SI 표기 차이 §11; 후속 카드 문장 미제공, 이웃 오류는 특정 못 함
남은 [미확인]: CEI/접촉 상실의 Ω 분할 · 실제 접촉면적/수축률 · 완전 탈압 후 복원량
못 한 것: 정본 확인·파일 쓰기·INDEX·비교 문서 갱신·커밋·push (실행기/메인 세션 몫)
comparison_vs_ours_DEM: 하중 유지 EIS와 해체 SEM을 별도 상태로; 양극 유효 ΔR을 접촉 저항으로 직접 환산하지 않음
남의 카드에 넣을 🔗 관련 카드 줄 제안: Koerver et al. 2017 — NCM-811/β-Li₃PS₄ 첫 충전의 양극 ΔR과 산화·접촉 상실의 독립 근거 (Fig. 4–6)
의도 대조: 채움 (두 기전은 정성 구별, 저항 분율은 미측정)
-->
- 이 논문을 인용한 카드 [메인 세션 연결 2026-11-30]: [`puls2024_interlab_benchmark_assb_cell_reproducibility_21_groups`](puls2024_interlab_benchmark_assb_cell_reproducibility_21_groups.md)
- 이 논문을 인용한 카드 [메인 세션 연결 2026-11-30]: [`strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation`](strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation.md)
- 이 논문을 인용한 카드 [메인 세션 연결 2026-11-30]: [`walther2020_carbon_additive_decomposition_thiophosphate_cathode`](walther2020_carbon_additive_decomposition_thiophosphate_cathode.md)
