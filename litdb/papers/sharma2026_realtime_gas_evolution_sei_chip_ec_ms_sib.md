<!-- 원문 = PDF 14 쪽. 이하 'p.' = PDF 쪽 (인쇄 쪽 = 281 + PDF 쪽). SI 는 없다 (본문이 SI 를 부르지 않는다 · 자료는 "available upon request to the authors" p.12).
     크롭 35 장 = 그림 6 + 표 1 + 식 8 + 근거 문단 20. 도구 크롭은 캡션이 빠지고 표가 쪽째로 잘려 전부 다시 잘랐다. 그림은 RGB 그대로 두었다.
     본 그림 = 35 장 전부. 안 본 그림 = 없음.
     표지: [본문] = 글 · 표 · 그림 안에 인쇄된 숫자 · [판독] figure-read ≈ = 그림 2 · 4 · 5 에 박힌 래스터 (300 dpi) 의 화소를 축 눈금에 맞춘 값. 한 화소 = 그림 4 의 0.07 h · 0.02 V · 0.01 (H₂ · C₂H₄) 또는 0.025 (CO · CO₂) pmol/s, 그림 5 의 0.02 µmol/g.
     [카드 산술] = 식을 밝힌 재계산 · [카드 해석] = 원문이 말하지 않은 해석 · [미확인] = 본문 · 그림 설명 · 표에 없음.
     PDF 의 글자층은 µ 를 m 으로 바꾼다. 전해질 부피 (µL) 와 습식 두께 (µm) 는 쪽 그림에서 읽었다. 인쇄값과 판독값 85 줄 = figures/<slug>/digitized.csv. -->

# 하드카본에 소듐을 처음 넣을 때 EC:DMC 전해질은 C₂H₄ 를 가장 많이 내고 diglyme 은 그 1/3 쯤을 낸다 (칩 위 질량 분석) — 저자는 이 기체에서 막의 산물 (SEDC · Na₂CO₃) 과 두께까지 짐작하지만 막을 잰 자료는 없고, C₂H₄ 가 설명하는 전하는 첫 사이클 비가역 전하의 2 % 가 안 된다 (카드 산술). H₂ 총량의 1/2–2/3 는 첫 방전이 아니라 첫 충전의 끝에서 나온다 (판독 · 카드 산술) — Sharma et al. (*Faraday Discuss.* **2026** · 269 · 282–295)

> slug `sharma2026_realtime_gas_evolution_sei_chip_ec_ms_sib` · DOI `10.1039/d6fd00028b` · type `exp` · PDF `main.pdf` (본문 14 쪽) · SI 없음 · digested `2026-12-31` · 듀엣2 · SIB-33 · 정독 482 · status ✅
> 축 = **SIB** (topics.json 태그 SIB · INDEX_SIB.md · comparison_vs_ours_SIB.md) · SE 축 · DEM 축 · Zn 축 아님

> elements: Na, C, O, H, F, P, Al
> methods: 칩 위 전기화학 질량 분석 (EC-MS) · 하드카본 ‖ Na 금속 반쪽 셀 (두 극) · 정전류 0.1 C · 동전 셀 율속과 수명 · Karl Fischer

말 정하기: **방전 = 하드카본에 소듐이 들어감**, 충전 = 빠져나옴 (반쪽 셀의 말 · 원문 그대로). SEDC = 소듐 에틸렌 다이카보네이트. diglyme = DEGDME.

## 1. 결론 먼저 — 우리 물음 넷에 무엇을 주나

물음 = 트랙 허브 `kb/projects/sib_dft_mlip_track_2026_12_30.md` §2 의 네 줄.

1. **물음 1 (무엇이 먼저 환원되고 무엇이 생기나) — 일부 준다. 기체의 종류 · 양 · 차례다.** 1 M NaPF₆ / EC:DMC 1:1 에서 C₂H₄ · H₂ · CO, diglyme 에서 H₂ · C₂H₄ 이고, CO₂ 는 두 쪽 모두 "Not detected" 다 (표 1 · p.9).
   - 양 (첫 사이클 · 활물질 1 g 당 · 그림 5) figure-read ≈ C₂H₄ 8.4 ↔ 2.7 · H₂ 5.2 ↔ 5.1 · CO 3.3 (바탕선이 흔들리는 크기 · §4-2) ↔ 없음 µmol/g (EC:DMC ↔ diglyme) [판독].
   - 차례 (EC:DMC · 그림 4a) figure-read ≈ C₂H₄ (셀 전압 약 1.0 V 부터 낮게, 0.49 V 에서 꼭대기) → H₂ (0.23 V 에서 꼭대기) → 첫 충전 끝의 H₂ [판독 · §4-3].
2. **떼면 안 되는 한정어 (가) — 이 논문이 잰 것은 기체와 셀 전압뿐이다.** SEDC · Na₂CO₃ · 소듐 메톡사이드 · '얇고 무기물이 주인 막' 은 기체와 문헌에서 짐작한 것이다 (§4-8). 사이클 뒤 전극의 XPS · NMR · 현미경 자료가 없고, 저자도 모식도를 다른 분석으로 확인해야 한다고 적는다 (p.10).
3. **떼면 안 되는 한정어 (나) — C₂H₄ 는 비가역 전하의 작은 조각이다.** 기체 하나에 전자 둘 (식 1–3) 이면 0.45 mAh/g 이고, 첫 사이클에 돌아오지 않은 약 29 mAh/g (동전 셀) 의 1.5 % 다 [카드 산술 · §4-6]. 나머지가 기체 없는 반응인지, 칩에 안 잡힌 기체인지, 탄소에 갇힌 소듐인지 이 자료로는 못 가른다. 저자도 diglyme 의 C₂H₄ 는 비가역 용량의 작은 몫이라고 적는다 (p.10 · 숫자 없음).
4. **떼면 안 되는 한정어 (다) — 셀 전압은 두 극 값이고, 전해질마다 실린 기체 곡선이 하나다.** 기체 셀의 수와 되풀이, 막대의 오차가 적혀 있지 않다.
5. **절대값을 옮겨도 되나 — 양은 안 된다.** 이웃 카드 (하드카본 · EC 만 · 머리 공간 질량 분석) 의 첫 방전 C₂H₄ 는 이 논문의 약 8 배다 (§7-1). 옮길 것은 '어느 기체가 나오나' 와 '한 셀 안의 앞뒤' 다.
6. **물음 2 (Na⁺ 둘레) — 안 준다.** 'EC 가 DMC 보다 Na⁺ 에 먼저 붙는다' 는 ref 33 의 인용이다 (p.9).
7. **물음 3 (NMR · XPS) · 4 (녹는 정도) — 안 준다.** 소듐 SEI 가 더 녹는다는 말은 서론의 인용이다 (p.2 · ref 9).

## 2. 고른 의도 대조 — "소듐 전지에서 실시간으로 잰 기체의 종류와 차례"

| 의도 칸 | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| 소듐 전지 | 채움 — 반쪽 셀 | 하드카본 (G1500) ‖ Na 금속 · 두 극 · 0.001–2.5 V · 0.1 C · "ambient conditions" (p.4–5 · 그림 4) |
| 실시간 | 채움 | 두 사이클 내내 pmol/s 로 (그림 4). 바탕선은 손으로 뺐다 (p.5) |
| 기체의 종류 | 채움 — 단서 붙음 | H₂ (m/z 2) · C₂H₄ (26 · 27 · 28) · CO (28) · CO₂ (44 · 안 보임) (표 1). 겹치는 m/z 28 을 가른 법은 적혀 있지 않다 (§4-1) |
| 차례 | 일부 — 저자는 말로만 | 저자: C₂H₄ 는 첫 방전 (p.1), H₂ 는 "initial sloping region" 과 "approximately 2.5 V" (p.9). 시각과 전압은 카드가 그림에서 읽었다 (§4-3) |
| 양 | 덤으로 채움 | 그림 5 의 막대. 글에 숫자는 없다 |

## 3. 계산 설계용 방법 ★ — 꼭 적을 것 열 가지

실험뿐인 논문이다. `없음` 은 본문 · 그림 설명 여섯 · 표 1 을 다 찾은 뒤에 적었다 (SI 는 처음부터 없다).

| # | 칸 | 원문 | 자리 · 표지 |
|---|---|---|---|
| 1 | code · 판 / 범함수 · 기저 · 분산 / 용매 모형 | 없음 (실험 논문). LUMO 를 말하지만 값도 계산도 없다 | p.3 · 10 [본문] |
| 2 | 분자 덩어리 | 없음 (실험 논문). 말로만: "EC-rich primary solvation shell" (ref 33 인용) | p.9 [본문] |
| 3 | 환원 전위 | **숫자로 적은 시작 전위 없음.** 저자는 0.1 V 위의 기운 구간을 전해질 분해의 시작과 잇는다. 기준 = 상대 전극인 Na 금속 (두 극 셀 · "vs. Na⁺/Na"). 금속의 표준 전위 −2.71 (Na⁺/Na) · −3.02 V vs SHE (Li⁺/Li) 는 재인용 (ref 2). 그림에서 읽은 셀 전압은 §4-3 · 4-4 | p.2 · 7 [본문] |
| 4 | 분해 반응식 · 생성물 · 기체 · 장벽 | 식 1–8 (§4-5): EC → SEDC 또는 Na₂CO₃ + C₂H₄ · DMC → 메톡사이드 둘 + CO · EC → 다이알콕사이드 + CO · 물 · NaOH · HF → ½ H₂. diglyme 의 식은 없음. 장벽 없음 | p.8 · 9 [본문] |
| 5 | MLIP | 없음 (실험 논문) | — |
| 6 | 녹는 에너지 · 용해도 | 없음 — "comparatively higher solubility of sodium-based SEI components" 는 ref 9 의 인용 | p.2 [본문] |
| 7 | NMR · XPS | 없음 — 사이클 뒤 전극을 본 자료가 없다. SEDC · Na₂CO₃ 의 XPS 는 ref 16 · 25 의 것 | p.8 [본문] |
| 8 | 기체 | H₂ 2 · CO 28 · CO₂ 44 · C₂H₄ 26, 27, 28. 단위 pmol/s (그림 4) · mol/g 활물질 (그림 5). 교정 기체로 정량. m/z 2–108 을 훑었지만 네 기체만 실음 | p.5 · 7 · 9 · 10 → §4-1 – 4-3 |
| 9 | 연속체 모형 | 없음 | — |
| 10 | 실험 조건 | 1 M NaPF₆ / EC:DMC 1:1 (비의 단위 미기재) 또는 diglyme · 하드카본 9 : CMC 1 · 0.1 C → §3-1 | p.3–5 [본문] |

### 3-1. 실험 조건 (쪽 칸 포함)

| 항목 | 기체 셀 (그림 4 · 5) | 동전 셀 (그림 2) | 쪽 |
|---|---|---|---|
| 염 · 용매 | 1 M NaPF₆ / EC:DMC (1:1 · 부피인지 무게인지 안 적힘) ↔ 1 M NaPF₆ / diglyme · 첨가제는 말이 없음 | 같은 전해질 | p.4 |
| 물 | EC:DMC **10.1 ppm** (용매를 분자체로 말림) ↔ diglyme **23.33 ppm** (받은 대로). HF 값은 없음 | 같음 | p.4 |
| 하드카본 | 포도당 10 wt% 수열 (230 °C · 12 h) → 질소 속 1500 °C · 2 h → 갈기 (G1500). BET 넓이 · 입경 없음 | 같음 | p.3–4 |
| 전극 | G1500 : CMC = 9 : 1 을 **Al 그물에 뿌림** · 지름 6 mm | 9 : 1 을 **Al 박에 바름** (습식 약 200 µm) · 8 × 8 mm | p.4 |
| 담지량 | 없음 → 약 0.23 (EC:DMC) · 0.19 mg (diglyme) 으로 되짚음 [카드 산술 · §4-2] | 없음 | — |
| 상대 전극 | Na 금속 · 지름 5 mm · 두께 1 mm | Na 금속 · 지름 14 mm | p.4–5 |
| 분리막 · 전해질 양 | GF/A (5 mm) + 전극과 칩 사이 Celgard (7 mm) · 10 µL 씩 두 번 = **20 µL** | GF/A (16 mm) · 양 없음 | p.4–5 |
| 질량 분석 | 미세 구멍 막 칩 (비수계용) · 전극 바로 아래에서 뽑음 · m/z 2–108 | — | p.4–5 |
| 전류 · 창 | 0.1 C · 두 사이클 · 0.001–2.5 V vs Na⁺/Na. **1 C 가 몇 mA/g 인지 없음** (카드는 300 으로 둠 · §4-2) | 0.1–2 C, 이어 0.5 C 로 100 사이클 | p.4–7 |
| 처음 쉼 | 1.5 h (그림 4 는 전류 0 을 figure-read ≈ 0.2 · 0.5 h 만 보여 줌) | — | p.5 · 7 [판독] |
| 온도 | "ambient" (값 없음) | "ambient room temperature" | p.4–7 |
| 셀 수 · 오차 | **적혀 있지 않음** · 그림 4 는 전해질마다 곡선 하나 · 그림 5 에 오차 막대 없음 | 오차 막대와 ± 가 있으나 셀 수와 뜻은 안 적힘 | p.6–10 |
| 셀 연 뒤 분석 | 없음 | 없음 | — |

DEM · 압력 · 가루 이야기: 해당 없음.

## 4. 핵심 수치

### 4-1. 신호 → 분자 → 양 — 정의

| 기체 | 표 1 의 m/z | 같은 자리에 겹칠 수 있는 것 | 원문이 적은 처리 |
|---|---|---|---|
| H₂ | 2 | — | 교정 기체로 구한 계수 · 손으로 바탕선 빼기 (p.5). 네 기체에 같은 문장 하나 |
| C₂H₄ | 26 · 27 · 28 | 28 은 CO · N₂ · 26 과 27 은 함께 빨려 든 용매 증기의 조각 (카드의 바깥 지식) · 어느 것으로 양을 셌는지 안 적힘 | 〃 |
| CO | 28 | **C₂H₄ 의 28** (표 1 에 둘 다 28 로 적힘) · N₂ (카드의 바깥 지식) | 〃 — 겹친 몫을 뺐는지 말이 없음 |
| CO₂ | 44 | — | 〃 |

- 그림 4 의 세로축은 **흐름 (pmol/s)** 이라 넓이가 양이고, 그림 5 는 첫 사이클의 합을 활물질 무게로 나눈 mol/g 다. 이웃 카드 `rapp2026_…` 의 그림은 쌓인 양이라 기울기가 흐름이다.
- **m/z 28 의 겹침은 다루긴 한 것으로 읽힌다** [카드 해석]. 그대로 두었다면 CO 칸에 C₂H₄ 만 한 봉우리가 서야 하는데, C₂H₄ 가 꼭대기인 1.45 h 에 CO 는 오히려 figure-read ≈ −0.14 pmol/s 로 꺼진다 (앞뒤 1.24 h · 1.87 h 에는 +0.05 · +0.08) [판독]. C₂H₄ 의 몫을 조금 많이 뺀 꼴로도 읽히지만, C₂H₄ 가 꼭대기의 1/4 쯤인 0.5–0.9 h 에 더 깊이 (−0.22) 꺼지고 C₂H₄ 가 없는 2.4–3.4 h 에도 −0.13 안팎이라 바탕선의 흔들림과 못 가른다. 원문에는 말이 없다.
- 칩까지 온 기체가 난 기체의 몇 할인지 (모은 효율) 는 적혀 있지 않다.

### 4-2. 첫 사이클의 양 (그림 5) 과 그림 4 의 넓이

막대 = 활물질 1 g 당 · 첫 사이클 · 0.1 C. 그림 4 의 넓이를 g 으로 나누려면 전극 무게가 있어야 한다. 원문에 없어서 전류 figure-read ≈ 7.0 · 5.8 µA 와 1 C = 300 mAh/g 으로 0.233 · 0.193 mg 을 되짚었다 [카드 산술]. 동전 셀의 첫 방전이 figure-read ≈ 328 mAh/g 에 약 10.4 h 라 (그림 2a · 3a) 0.1 C 는 31–32 mA/g 이고, 이 전제에서 3–7 % 벗어난다 [판독 · 카드 산술].

| 기체 | 전해질 | 막대 figure-read ≈ (µmol/g) [판독] | 그림 4 의 넓이 figure-read ≈ (µmol/g) [판독 · 카드 산술] | 어느 구간의 합인가 |
|---|---|---|---|---|
| C₂H₄ | EC:DMC | 8.4 | 8.4 | 0.2–2.1 h. 이 뒤로는 바탕 |
| C₂H₄ | diglyme | 2.7 | 2.2 | 0.9–2.85 h (바탕을 ±0.01 pmol/s 옮기면 ±0.4) |
| H₂ | EC:DMC | 5.2 | 1.8 + **3.5** | 첫 방전의 두 언덕 + 첫 충전 끝 (18.4–20.1 h · 18.4 h 의 뾰족점 0.5 와 전류가 뒤집힌 뒤의 꼬리 0.9 포함) |
| H₂ | diglyme | 5.1 | 2.3 + **2.6** | 첫 방전 (2.9 h 의 뾰족점 0.7 포함) + 첫 충전 끝 (16.7–18.6 h) |
| CO | EC:DMC | 3.3 | 4.6–6.8 h 의 언덕만 2.7 · 18.4 h 의 튐부터 20.1 h 까지만 2.1 · 0 을 바탕으로 0.3–10.2 h 를 다 더하면 −3.6 | 어디를 더했는지 원문에 없음 |
| CO | diglyme | 막대 없음 | 0 안팎 | — |

- C₂H₄ 의 막대와 넓이가 맞으니 무게 전제는 크게 틀리지 않다.
- **H₂ 막대는 첫 충전 끝의 신호를 넣어야 채워진다.** 첫 방전에서 난 몫은 EC:DMC 에서 약 1/3, diglyme 에서 약 1/2 이다. 두 뾰족점을 빼도 첫 충전 끝의 몫은 두 쪽 다 6 할쯤이다 [카드 산술].
- **CO 막대는 바탕선의 크기다.** 3.3 µmol/g 은 첫 방전 10 h 내내 0.022 pmol/s 가 난 것과 같은데, 이것은 그림 4 의 CO 축에서 한 화소가 안 되고 CO 띠의 반폭 figure-read ≈ 0.16 pmol/s 의 1/7 이다 [판독 · 카드 산술]. 언덕 (5.8 h · 0.17 pmol/s) 하나만 세도 바탕선을 0.03 pmol/s 옮기면 1.7–3.7 로 움직인다.
- 셋을 더하면 EC:DMC 16.9 ↔ diglyme 7.8 µmol/g 이다 [카드 산술]. **diglyme 에서 준 것은 C₂H₄ (1/3) 와 CO 이고 H₂ 는 같다.** diglyme 의 가장 큰 기체는 H₂ 다.

### 4-3. 차례 — 시각과 셀 전압 (그림 4) ★

셀 전압은 Na 금속을 상대로 한 두 극 값이다. 시각의 0 은 그림의 0 (쉼의 끝 무렵). 신호가 칩에 닿는 데 걸리는 시간은 적혀 있지 않다. 읽은 오차 ±0.04 h (한 화소 0.07 h 의 절반쯤) 에 전압 쪽 한 화소를 더하면 기운 구간에서 ±0.04 V 다.

| 차례 | EC:DMC — 시각 · 셀 전압 · 흐름 (figure-read ≈ · [판독]) | diglyme (figure-read ≈ · [판독]) | 저자의 말 |
|---|---|---|---|
| 전류 켜짐 | 0.19 h · 1.90 → 1.1 V | 0.49 h · 2.02 → 1.1 V | — |
| ① C₂H₄ 의 낮은 어깨 | 0.3–1.0 h · 1.0–0.7 V · 0.18 pmol/s | 없음 | 말이 없음 |
| ② C₂H₄ 의 꼭대기 | **1.45 h · 0.49 V** · 0.9 pmol/s (선의 윗끝 · 가운데는 0.8) · 2.0 h (0.30 V) 에 끝남 | 1.0 h (0.85 V) 에 올라와 **1.9 h · 0.45 V** · 0.10 pmol/s · 2.6 h (0.23 V) 에 끝남 | "during the first discharge" (p.1 · 10) |
| ③ H₂ 의 넓은 언덕 | 1.5 h (0.47 V) 에 시작해 **2.2 h · 0.23 V** · 0.09 pmol/s | 1.6 h (0.56 V) 에 시작해 2.35 h · 0.31 V · 0.10 pmol/s | "small, broad H₂ signal … initial sloping region" (p.9) |
| ④ 평탄 구간의 작은 언덕 | 5.8–6.0 h · 0.05 V · CO 0.17 · H₂ 0.03 · CO₂ 0.03 pmol/s 가 함께 | 없음 | CO 를 "trace" 라고만 |
| ⑤ 첫 충전 끝의 H₂ | 18.4 h 의 뾰족점 뒤 셀 전압 0.8–1.0 V 에서 오르기 시작해 **19.2 h (전류가 뒤집히는 때)** · 0.48 pmol/s (선의 윗끝) | 16.9 h (약 0.7 V) 부터 **17.6 h** · 0.32 pmol/s (선의 윗끝) | "sharp H₂ peak **on discharge** at 2.5 V" (p.9) |
| ⑥ 둘째 사이클 | 충전 끝 (37.4 h 뒤) 에 H₂ 가 다시 오르다 그림이 끝남. C₂H₄ · CO 는 바탕 | 33.2 h 뒤 같은 꼴 | "exclusively during the first discharge cycle" (p.10) |

- **C₂H₄ 가 H₂ 보다 먼저 나온다.** EC:DMC 에서는 C₂H₄ 가 거의 끝날 때 H₂ 가 커진다. diglyme 도 꼭대기의 앞뒤는 같지만 처음 1 h 의 H₂ 가 크게 흔들려 시작은 덜 분명하다. 원문에는 이 앞뒤가 적혀 있지 않다.
- C₂H₄ 는 첫 방전 10 시간 가운데 처음 두 시간, 곧 흘린 전하의 약 1/5 에서 다 나온다.
- 어깨 (0.2–1.0 h) 는 C₂H₄ 넓이의 약 23 % 다 [카드 산술]. 전류를 켜자마자 시작하므로 셀 전압의 '시작' 을 하나로 적으면 1.0 V 도 0.6–0.7 V 도 된다 (§4-4).
- 18.4 h 의 뾰족점은 H₂ 와 CO 에 함께, 2.9 h (diglyme) 의 뾰족점은 H₂ 에는 위로 CO · C₂H₄ 에는 아래로 선다. 장치 쪽의 튐으로 읽힌다 [카드 해석 · 원문에 말 없음].

### 4-4. C₂H₄ 의 시작 전압 — 잣대마다 (이웃 카드 §4-3 과 같은 잣대)

'끝 값의 몇 %' = 첫 방전에 난 C₂H₄ 의 합 가운데 그만큼 쌓인 때의 셀 전압 (EC:DMC 0.19–2.1 h · diglyme 0.9–2.85 h). '큰 봉우리만' 은 1.0–2.1 h 의 합을 100 % 로 두었고 그 밑의 어깨 몫은 빼지 않았다. 어깨 (0.18 pmol/s) 가 1.0 h 부터 곧게 줄어 2.0 h 에 0 이 된다고 보고 빼면 0.63 · 0.57 · 0.48 · 0.44 V 다. 모두 [판독] figure-read ≈ ±0.04 V.

| 잣대 | EC:DMC · 어깨까지 | EC:DMC · 큰 봉우리만 (1.0 h 뒤) | diglyme | 이웃 `rapp2026_…` (EC 만 · C/5) |
|---|---|---|---|---|
| 2 % | 0.99 | 0.68 | 0.82 | 0.55 |
| 10 % | 0.85 | 0.61 | 0.71 | 0.46 |
| 50 % | 0.52 | 0.49 | 0.46 | 0.33 |
| 70 % | 0.46 | 0.45 | 0.38 | 0.24 |

- 어깨를 넣든 큰 봉우리만 보든 이 셀의 전압이 이웃보다 0.1–0.4 V 높다. 이웃 셀은 넓이당 전류가 30 배쯤 크고 (0.76 ↔ 0.025 mA/cm² [카드 산술]) 고체 분리막이 끼어 셀 전압이 낮게 읽힌다 (그 카드 §4-4 의 어림 0.10–0.16 V). 용매 (DMC 유무) · 탄소 · 바탕선 처리도 달라 남는 차를 하나로 돌릴 수 없다.
- 전류가 작은 이 셀이 두 극 어긋남은 덜하겠지만 [카드 해석], 어긋남을 잰 값은 없다.

### 4-5. 반응식 (식 1–8 · p.8–9) — 모두 저자가 적은 길이고, 기체 말고는 확인하지 않았다

| 식 | 반응 | 전자 / 기체 하나 | 출처로 든 것 |
|---|---|---|---|
| 1 | 2 EC + 2 Na⁺ + 2 e⁻ → SEDC + C₂H₄ | 2 | 배정 근거 ref 16 · 25 (XPS 등 · 남의 자료) |
| 2 | EC + 2 e⁻ + 2 Na⁺ → Na₂CO₃ + C₂H₄ | 2 | 〃 |
| 3 | SEDC + 2 Na → 2 Na₂CO₃ + C₂H₄ | 2 | "By analogy with Li-based systems" · ref 26 |
| 4 | DMC + 2 Na⁺ + 2 e⁻ → 2 NaOCH₃ + CO | 2 | ref 27 |
| 5 | EC + e⁻ + Na⁺ → •C(=O)OCH₂CH₂ONa (카보닐 쪽 C–O 가 끊김) → •OCH₂CH₂ONa + CO, 이어 + e⁻ + Na⁺ → NaOCH₂CH₂ONa | 2 (하나씩 두 번) | ref 28 (Onuki · ¹³C 표지 · 리튬) |
| 6 | H₂O + e⁻ → OH⁻ + ½ H₂ | 2 | ref 30 |
| 7 | NaOH + Na⁺ + e⁻ → Na₂O + ½ H₂ | 2 | ref 31 · 32 자리에 함께 |
| 8 | HF + Na⁺ + e⁻ → NaF + ½ H₂ | 2 | 〃 |

- 여덟 식의 원자와 전하는 모두 맞는다 [카드 산술].
- **C₂H₄ 하나에 전자 둘은 식 1 · 2 · 3 이 같다.** 그래서 C₂H₄ 의 양은 남은 고체가 SEDC 인지 Na₂CO₃ 인지 말해 주지 않는다. CO 도 식 4 (DMC) 와 식 5 (EC) 가 똑같이 전자 둘이라 어느 용매의 것인지 못 가른다.
- diglyme 의 C₂H₄ 는 "cleavage of ether backbone bonds … may account for" 까지만 적혀 있다 (p.10 · ref 34). 짝을 맞춰 적어 보면 CH₃O(CH₂CH₂O)₂CH₃ + 2 Na⁺ + 2 e⁻ → C₂H₄ + NaOCH₃ + NaOCH₂CH₂OCH₃ 다 [카드 해석 · 원문에 없음]. 이 길이면 남는 것은 유기 알콕사이드다.

### 4-6. 기체로 센 전하 ↔ 비가역 전하 [카드 산술] ★

| 양 | EC:DMC | diglyme | 어떻게 |
|---|---|---|---|
| C₂H₄ (전자 둘) | 0.45 mAh/g | 0.15 (전자 둘로 둠) | 막대 × 2F |
| CO · H₂ (저마다 전자 둘) | 0.18 · 0.28 | — · 0.27 | 〃 |
| 첫 사이클 비가역 — 동전 셀 | 29 (27–32) mAh/g | 20 (18–22) | 가역 305 · ICE 91.2 ± 0.8 ↔ 93.82 ± 0.5 % (p.6) |
| 첫 사이클 비가역 — **기체를 잰 그 셀** | figure-read ≈ 6.3 µAh (= 27 mAh/g · 효율 91 %) | figure-read ≈ 7.1 µAh (= 37 mAh/g · 효율 87 %) | 그림 4 의 전류 × (방전 9.98 − 충전 9.08 h) ↔ (9.18 − 7.96 h) [판독] · 1 C = 300 |
| C₂H₄ 의 몫 | **1.5 % (동전) · 1.7 % (그 셀)** | 0.7 % · 0.4 % | 앞줄끼리 |
| 세 기체의 몫 | 약 3 % (첫 방전의 H₂ 만 넣으면 2.5–2.7 %) | 약 2 % · 1 % (〃 1.3 · 0.7 %) | 〃 |

- 그 셀의 1.7 % 는 되짚은 무게 없이도 나온다: 그림 4 의 C₂H₄ 넓이 (figure-read ≈ 1.97 nmol) 를 바로 전하로 바꾸면 0.106 µAh 로 6.3 µAh 의 1.7 % 다 [판독 · 카드 산술]. 다만 시각을 ±0.04 h 로 읽어 비가역 시간 (0.9 · 1.2 h) 이 ±0.1 h 흔들리고, 저자가 말하는 전해질 마름 (p.6) 의 손실도 섞였을 수 있다.
- **저자의 문장은 어디까지 서나.** "EC 가 환원됐다" 는 선다: 이 전해질에서 에틸렌 단위를 가진 용매는 EC 뿐이다. "SEI formation is governed primarily by EC reduction" (p.11) 은 기체끼리의 견줌 (C₂H₄ > CO) 으로는 맞지만, 비가역 전하의 97 % 가 기체로 설명되지 않아 막 전체의 주된 반응이라고는 이 자료만으로 말할 수 없다. 저자도 diglyme 의 C₂H₄ 는 비가역 용량의 작은 몫이라고 적는다 (p.10 · 숫자 없음).
- **diglyme 이 덜 분해된다는 말을 비가역 전하로 받치는 것은 동전 셀이다** (20 ↔ 29 mAh/g). 기체를 잰 셀에서는 diglyme 쪽이 적지 않지만 (37 ↔ 27 mAh/g), 실린 곡선이 하나씩이고 (셀 수는 안 적힘) 저자가 전해질이 마른 탓이라 한 용량 손실 (p.6) 이 섞였을 수 있어 분해의 크기로 읽지 않는다. C₂H₄ 가 1/3 이라는 것과 분해가 1/3 이라는 것은 다른 말이다.
- 이웃 `rapp2026_…` 에서는 첫 방전의 C₂H₄ + CO 만으로 4.0 mAh/g 이고, 비가역 (많아야 약 28 mAh/g) 의 적어도 1/7 이다 (그 카드 §4-7 의 값으로 셈함). 두 논문이 이만큼 다른 까닭 (겉넓이 · 모은 효율 · 전해질) 은 이 논문으로 알 수 없다: BET 넓이와 모은 효율이 적혀 있지 않다.

### 4-7. H₂ 는 적힌 물로 채워지나 [카드 산술]

전제: 전해질 20 µL · 밀도 1.3 (EC:DMC) · 1.05 g/cm³ (diglyme) 은 카드가 둔 값 · ppm 은 무게로 봄 · 식 6 만 가면 물 둘에 H₂ 하나.

| | EC:DMC (10.1 ppm) | diglyme (23.33 ppm) |
|---|---|---|
| 전해질 속 물 | 15 nmol | 27 nmol |
| 식 6 으로 나올 수 있는 H₂ | 7 nmol | 14 nmol |
| 막대의 H₂ (figure-read ≈ 5.2 · 5.1 µmol/g × 0.233 · 0.193 mg) [판독] | 1.2 nmol | 1.0 nmol |

- **적힌 물만으로 H₂ 를 채우고 남는다** (이웃 카드에서는 모자랐다: 전해질이 전극에 견줘 훨씬 적었다). 저자가 첫째로 든 물의 환원 (식 6 · p.9) 과 양에서는 어긋나지 않는다. 쉬는 1.5 h 동안 Na 금속과 먼저 반응했을 물은 빼지 않은 윗값이다 [카드 해석].
- 물이 1.9 배인데 H₂ 는 같다. 물의 양이 H₂ 를 정하지는 않는 것으로 보이지만, 실린 셀이 둘뿐이고 용매도 달라 단서일 뿐이다.

### 4-8. 기체에서 짐작한 막 ↔ 잰 것 ★

| 저자의 말 | 받치는 것 (이 논문이 잰 것) | 못 받치는 것 |
|---|---|---|
| EC 가 환원돼 C₂H₄ 를 낸다 (p.8) | 첫 방전의 뚜렷한 봉우리 (흔들림의 10 배 넘음) · DMC 에는 에틸렌 단위가 없음 | — |
| 막의 주성분은 SEDC 와 Na₂CO₃ (p.8 · 9 · 11 · 초록은 "consistent with") | 식 1 · 2 가 C₂H₄ 와 짝을 이룸 | 이 논문의 표면 자료가 없음. 근거는 ref 16 · 25. 두 산물의 비도 못 가름 |
| 카보네이트 쪽 막은 "predominantly organic" (p.9) | 없음 | 주성분으로 든 Na₂CO₃ 는 무기물이고, C₂H₄ 로는 두 산물을 못 가름 |
| CO 는 DMC 나 EC 의 작은 길 (p.8) | 막대 하나 | 바탕선 크기 (§4-2) · 소듐 메톡사이드 (표 1) 를 본 자료 없음 |
| diglyme 쪽 막은 "predominantly inorganic" (p.10) | 기체가 적음 | 기체가 안 나는 환원도 유기물을 남길 수 있다. 같은 논문의 표 1 은 diglyme 의 C₂H₄ 에 "Possibly organics" 라 적고, 그림 6 은 두 쪽 모두에 유기물과 무기물을 그렸다 |
| diglyme 쪽 막이 더 얇다 (p.10 · 그림 6) | 동전 셀의 비가역이 적음 (20 ↔ 29 mAh/g [카드 산술]) | 두께를 재지 않음. 근거는 ref 35 의 경향 |
| 막은 주로 첫 방전에 만들어진다 (p.10) | C₂H₄ 가 첫 방전 처음 2 h 에만 보임 | 흔들리는 바탕 아래의 느린 기체는 안 보인다 (§9 ③) · 기체 없는 성장은 원래 안 잡힌다 |

**저자의 유보**: 기체 분석은 "an indication of the SEI composition" 과 "a rough estimate of the amount of SEI formed" 를 줄 수 있고, 막의 그림은 "postulated and subsequently verified using complementary analytical imaging techniques" 할 것이라고 적는다 (p.10 · 결론도 같은 뜻).

우리가 계산한 이동 · 결합 에너지와 견줄 값: **없음** (NMR · XPS 를 재지 않았다). 견줄 수 있는 것은 기체의 종류와 §4-3 의 앞뒤뿐이다.

### 4-9. 동전 셀 (그림 2 · p.6)

| 무엇 | EC:DMC | diglyme | 표지 |
|---|---|---|---|
| 가역 용량 0.1 C | 약 305 mAh/g | 약 305 | [본문] |
| 첫 효율 (ICE) | 91.2 ± 0.8 % | 93.82 ± 0.5 % | [본문] · ± 의 뜻 안 적힘 |
| 2 C | 약 50 mAh/g | 약 270 | [본문] |
| 0.5 C (11–15째) figure-read ≈ | 111 → 88 | 296 → 292 | [판독] |
| 다시 0.1 C figure-read ≈ | 263–272 (둘째 사이클 304 의 87–89 %) | 302 (307 의 98 %) | [판독] |
| 0.5 C 100 사이클 (32째 → 130째) figure-read ≈ | 81 → 86 | 292 → 287 | [판독] |

- 100 사이클 동안 **두 전해질 모두 거의 안 줄었다** (EC:DMC 106 % · diglyme 98 % [카드 산술]). 갈리는 것은 용량의 높이다. 저자의 "a higher capacity and stability" (p.6) 가운데 용량은 그대로 서고, '더 안정하다' 는 0.1 C 로 돌아왔을 때의 회복 (87–89 ↔ 98 %) 과 작은 오차 막대가 받친다.
- 율속의 차를 탈용매화로 돌린 것은 ref 13 의 인용이다. 두 극 셀이라 Na 금속 쪽의 저항도 들었는데 (저자: "higher internal resistance") 임피던스나 세 극 자료는 없다.

### 4-10. 옮겨 온 값 (모두 재인용)

| 값 | 정의 | 원전 |
|---|---|---|
| Na⁺ 탈용매화 DME ≈ 88 · DEGDME ≈ 100 kJ/mol | **끝에서 둘째** 용매를 떼는 단계 (용매 하나를 달고 들어간다고 봄) | ref 13 (Lv 2022 · p.2) |
| EC ≈ 109 · DEC ≈ 128 kJ/mol | **마지막** 용매를 떼는 단계 | 〃 (p.2–3) |
| Na⁺/Na −2.71 · Li⁺/Li −3.02 V vs SHE | 용매 안 적힘. 이웃 카드가 옮긴 Li 값은 −3.04 | ref 2 (p.2) |

두 줄의 탈용매화 값은 단계가 달라 용매의 세기로 견주지 않는다. DMC 의 값은 없고, 셈인지 측정인지와 E 인지 G 인지도 이 글에는 없다.

## 5. 절별 결과와 논증의 흐름 (원문 순서)

① **서론 (p.1–3)** — 소듐 전지에서 SEI 가 더 녹아 다시 만들어지는 일이 거듭된다 (ref 8 · 9). 에터가 유리하다는 근거로 탈용매화 값 (ref 13) 과 높은 LUMO (ref 14) 를 든다. SEI 화학은 셀을 연 뒤의 분석에서 짐작해 왔으니, 기체를 실시간으로 재면 분해 길을 가를 수 있다고 본다. 앞선 기체 분석 (DEMS · OEMS) 은 감도와 셀 모양의 차가 약점이라고 적는다.
② **실험 (p.3–5)** — 수열 하드카본, 두 전해질, 칩 셀. 그물 전극 위에 Na 금속을 얹고 전극 아래에서 기체를 뽑는다.
③ **전기화학 (p.6–7 · 그림 2 · 3)** — 0.1 C 에서는 두 전해질이 같고 빨라질수록 벌어진다. 기체 셀의 전압 곡선은 동전 셀과 꼴이 같고 용량이 조금 작다. 전해질이 마른 탓으로 보고, "not systematic" 이라고 적는다. 0.1 V 위의 기운 구간은 "highly reproducible across measurements" 라 한다 (횟수는 없음).
④ **EC:DMC 의 기체 (p.7–9 · 그림 4a)** — C₂H₄ 가 으뜸 → EC 환원. CO 는 자취 → DMC 의 작은 분해. CO₂ 가 없음 → 탄산염이 산화되지 않고 HF 불순물의 길도 무시할 만함. H₂ 는 물 · HF 따위의 환원일 수 있으나 "cannot be assigned with certainty".
⑤ **까닭 (p.9)** — EC 가 DMC 보다 Na⁺ 에 먼저 붙어 (ref 33) 전극으로 실려 오고, 안쪽 헬름홀츠 면에서 먼저 전자를 받는다고 설명한다. 재거나 셈한 것은 아니다 ("One of the plausible reasons").
⑥ **diglyme 의 기체 (p.10 · 그림 4b)** — 기체가 적다 → 환원에 더 버틴다 (LUMO) → 얇고 무기물이 주인 막.
⑦ **막의 그림 (p.10–11 · 표 1 · 그림 5 · 6)** — 위를 모아 모식도를 그리고, 다른 분석으로 확인할 일로 남긴다.
⑧ **결론 (p.11)** — H₂ 의 출처는 모름, 휘발은 셀의 한계, 기체의 "majority" 는 첫 방전.

## 6. Figure set

본 그림: 35 장 전부 (모음으로 열어 보고, 그림 2 · 3 · 4 · 5 와 식 5 는 원래 크기로 한 번 더). 안 본 그림: 없음.

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | 칩 EC-MS 장치와 셀의 단면 · 사진 (앞 논문의 그림을 고침) | 기체를 작업 전극 바로 아래에서 뽑는다. Na 금속도 같은 칸에 있다 |
| 2 | 동전 셀의 율속 · 0.5 C 100 사이클 | §4-9. 막의 근거로 쓰지 않는다 |
| 3 | 기체 셀 ↔ 동전 셀의 전압 곡선 | 기체 셀이 먼저 끝난다. diglyme 쪽이 더 많이 줄었다 |
| 4 | H₂ · CO · CO₂ · C₂H₄ 의 흐름 · 전류 · 셀 전압 | §4-3 · 4-4 의 원자리. 계산한 산물의 차례와 맞댈 자리는 여기뿐 |
| 5 | 첫 사이클의 총량 막대 | §4-2. H₂ 막대는 충전 끝의 몫을 품고 있다 |
| 6 | 두 막의 모식도 | 잰 것이 아니다. 옮기지 않는다 |
| Table 1 | 기체 · m/z · 있을 법한 SEI 성분 | 산물 후보 목록. 제목이 "proposed" 다 |
| 식 1–8 | EC · DMC · 물 · NaOH · HF 의 환원 | §4-5. 반응 표의 점검 목록 |
| 문단 p.1–3 | txt_p1_abstract / txt_p2_na_li_standard_potentials · _sodium_sei_more_soluble_claim · _desolvation_steps_lv / txt_p3_lumo_reductive_stability · _ecms_sensitivity_identical_conditions | §4-10 · §9 의 근거 |
| 문단 p.4–5 | txt_p4_half_cell_electrolyte_water · _ecms_electrode_20ul_0p1c / txt_p5_ecms_cell_assembly_rest_mz_range · _calibration_manual_baseline | §3-1 · §4-1 의 근거 |
| 문단 p.6–8 | txt_p6_capacity_ice_rate · _ecms_vs_coin_drying / txt_p7_onset_reproducible / txt_p8_ethylene_sedc_assignment · _trace_co_no_co2 | §4-5 · 4-6 · 4-9 의 근거 |
| 문단 p.9–11 | txt_p9_hydrogen_origin · _ec_governed_solvation / txt_p10_diglyme_inorganic_first_discharge · _rough_estimate_postulated / txt_p11_conclusion | §4-8 · §9 의 근거 |

## 7. 우리 계획과 비교 (허브 §2)

우리 계산값은 아직 없다. 아래는 이 논문이 받치는 만큼만 적은 것이다.

| 물음 | 같은 점 | 다른 점 | → 설계에 반영할 것 |
|---|---|---|---|
| 1. 무엇이 먼저 환원되고 무엇이 생기나 | 카보네이트 + NaPF₆ · 하드카본 · EC 의 환원 산물을 봄 · 사슬형 (DMC) 이 섞인 전해질 | 전위가 아니라 두 극 셀 전압 · 기체만 재고 고체 산물은 짐작 · 용매마다의 시작을 가르지 않음 | (가) **EC → SEDC + C₂H₄ · EC → Na₂CO₃ + C₂H₄ · EC → 다이알콕사이드 + CO · DMC → 2 NaOCH₃ + CO 를 한 표에 둔다.** 넷 다 전자 둘이라 기체의 양으로는 짝끼리 갈리지 않는다. 가르는 일은 계산 (과 표면 분석) 의 몫이다 (나) 실험의 C₂H₄ 는 '시작' 이 어깨 (약 1.0 V) 와 큰 봉우리 (0.6–0.7 V) 로 둘이다 [판독 figure-read ≈ · 두 극 셀 전압]. 하나를 골라 계산값과 맞았다고 쓰지 않는다 (다) 에터는 계산한 환원 (Na⁺ 가 붙은 덩어리 · 결합이 끊긴 뒤까지) 으로 말하고 LUMO 로 말하지 않는다 (§9 ⑥) |
| 2. Na⁺ 둘레에 무엇이 있나 | EC 가 많은 껍질을 가정 | 잰 것도 셈한 것도 없음 (ref 33 인용) | 이 논문을 껍질 조성의 근거로 달지 않는다 |
| 3. NMR · XPS | 후보 물질이 겹침 (SEDC · Na₂CO₃ · NaOCH₃ · 다이알콕사이드 · NaF · Na₂O) | 측정 없음 | 후보 목록만. '실험이 SEDC 를 봤다' 로 인용하지 않는다 |
| 4. SEI 성분이 녹는 정도 | 서론의 문제의식 | 자료 없음 | 해당 없음 |

### 7-1. 이웃과 견줌

값은 저마다의 카드나 PDF 를 열어 확인한 것만 적었다. 편끼리 빼지 않는다.

| 무엇 | 이 카드 | 이웃 | 읽는 법 |
|---|---|---|---|
| 첫 방전의 C₂H₄ (하드카본 · Na · µmol/g) | figure-read ≈ 8.4 (EC:DMC · 0.1 C) [판독] | `rapp2026_hard_carbon_gassing_lithiation_sodiation_oems` §4-2: figure-read ≈ 63.9 (EC 만 · C/5 · BET 5.2 m²/g). 그 논문 p.8 이 옮긴 하드카본 온전지 값은 ∼68 (재인용 · 그 ref 5) | 약 8 배 차. 겉넓이 · EC 의 몫 · 칩이 모은 효율이 저마다 걸리고, 이 논문에는 BET 와 효율이 없다. **절대량은 옮기지 않는다** |
| C₂H₄ : CO (이 카드는 첫 사이클의 막대 · 이웃은 첫 방전) | 2.5 : 1 (막대 · CO 는 바탕선 크기) [카드 산술] | 같은 카드: 5.6 : 1 | DMC 가 CO 를 더했다고 읽고 싶지만 이 논문의 CO 가 그만큼 단단하지 않다 |
| 첫 방전에서 H₂ 와 C₂H₄ 의 앞뒤 | EC:DMC 에서 시작 (C₂H₄ 약 1.0 ↔ H₂ 0.47 V) 도 꼭대기 (1.45 ↔ 2.2 h) 도 C₂H₄ 가 먼저 [판독 figure-read ≈] | 같은 카드 §4-3 (그 카드의 판독 figure-read ≈): 끝 값의 2 % 로는 H₂ 0.78 ↔ C₂H₄ 0.55 V 로 H₂ 가 먼저, 50 % 로는 C₂H₄ 0.33 ↔ H₂ 0.04 V 로 C₂H₄ 가 먼저 | 반대인 것은 시작뿐이고, 많이 나는 때는 두 논문 모두 C₂H₄ 가 앞선다. 물은 비슷하고 (그쪽 10 ppm 아래 ↔ 여기 10.1 ppm) HF 는 여기에 값이 없다 (그쪽 40 ppm 아래). 전극 무게로 나눈 전해질은 그쪽이 훨씬 적고 (그쪽은 하드카본 칸만 세어 약 7 ↔ 86 µL/mg [카드 산술 · 여기 무게는 되짚은 값]), 용매 (EC 만 ↔ EC:DMC) · 전류 (C/5 ↔ 0.1 C) · Na 금속의 자리 (다른 칸 ↔ 같은 칸) 도 다르다. 시작이 갈린 까닭은 못 가른다. H₂ 의 자리를 용매 환원의 앞뒤로 쓰지 않는다 |
| 첫 방전 뒤에도 기체가 나나 | C₂H₄ · CO 는 바탕 (p.10 의 "exclusively") | 같은 카드 §4-2: 9 h 뒤 세 사이클 끝까지 C₂H₄ +13 % · CO +74 % (그 카드의 판독 figure-read ≈) | 어긋난다고 단정하지 않는다. 그 비율을 이 셀에 옮기면 C₂H₄ 는 27 h 에 약 1 µmol/g 이라 이 그림의 바탕선 아래다 (§9 ③) [카드 산술] |
| 산화 끝의 H₂ | 2.5 V 언저리 · Na 금속이 같은 칸 | 같은 카드 §4-2: 2.0 V 언저리에서도 계단 · Na 금속은 **다른 칸** | 저자가 든 'Na 금속 쪽 반응' 만으로는 설명이 모자랄 수 있다 (그 셀이 H₂ 에 새지 않는지 본 시험은 실려 있지 않다) [카드 해석] |
| CO₂ | 안 보임 (전류 아래 · 하드카본 · EC:DMC) | `liu2026_sodium_sei_formation_interface_reactor_sampling_mlip` §4-10: Na 금속에 1 M NaPF₆/EC 를 넣고 나온 기체를 Ar 흐름으로 바로 잰 GC (전류 없음 · 시간은 안 적힘) 에서 CO : CO₂ = 45.9 : 54.1 (10 °C) | 전극과 전위가 다르고 그쪽은 잰 시간을 모른다. 'CO₂ 갈래가 없다' 로 일반화하지 않는다 |
| 에터가 깨지면 무엇이 남나 | C₂H₄ → 막은 무기물이 주 (짐작) | 같은 카드 §4-7 · 4-10: **DME** + Na 금속의 모의 끝 (27 ns) 에 유기 음이온이 F⁻ 의 두 배 · 하루 담근 XPS 는 유기 Na 5.08 ↔ NaF 1.44 원자 % (저자의 이름표) | 용매 (DME ↔ diglyme) 와 전극이 다르지만 'C₂H₄ 를 내는 에터 분해는 알콕사이드를 남긴다' 는 쪽이다 |
| 식 5 의 첫 걸음 (전자 하나로 카보닐 쪽이 열림) | 식으로만 | `kumar2016_ec_vc_fec_reduction_na_ion_sei_dft` §4-2: Na⁺ 가 붙은 EC 에서 1전자로 카보닐 쪽이 끊긴 안정한 꼴을 찾지 못했고, 전자가 둘이면 카보닐 쪽 하나가 장벽 없이 끊기고 나머지가 끊겨 CO 를 내는 걸음은 ΔG −0.78 kcal/mol (장벽은 안 적힘 · B3PW91 · C-PCM) | 식 5 를 계산으로 옮길 때는 1전자 꼴이 있는지부터 본다 |
| 껍질에서 EC 를 고르는 정도 | "EC-rich primary solvation shell" (ref 33) | `cresce2017_na_carbonate_electrolyte_solvation_nmr_raman` §4-7: 액체의 ¹⁷O 로 셈한 EC/EMC 선택비 1.7 · 1.3 · 1.1 (EC 0.2 · 0.5 · 0.8 · 그 카드의 산술) | 짝이 DMC 가 아니라 EMC 지만, 액체에서 고르는 정도가 크지 않다는 쪽이다 |

## 8. 적용 인사이트 · 인용 가능 문장

**적용 인사이트**
1. 기체의 양은 고체 산물의 이름표가 아니다. 같은 C₂H₄ 하나가 SEDC 에도 Na₂CO₃ 에도 붙는다 (전자 수까지 같다).
2. 기체의 총량을 옮길 때는 **어느 구간을 더했는지** 를 먼저 본다. 이 논문의 H₂ 막대에서는 첫 방전보다 첫 충전 끝의 몫이 크거나 비슷하다.
3. 기체로 센 전하와 비가역 전하를 나란히 셈하면 '주된 반응' 이라는 말의 크기가 정해진다. 여기서는 세 기체를 다 넣어 약 3 % 다 (EC:DMC) [카드 산술].
4. 흐름 (pmol/s) 으로 재는 방법은 짧고 센 신호에 강하고 느리고 약한 신호에 약하다. 쌓인 양으로 재는 방법 (이웃 카드) 은 반대다.

**인용 가능 문장** (소환값 · 조건을 떼지 않는다)
- "Using chip-based electrochemistry–mass spectrometry on hard carbon|Na half-cells at 0.1 C, Sharma et al. detected ethylene, hydrogen, and a small CO signal with 1 M NaPF₆ in EC:DMC (1:1), but no CO₂." — p.8 · 표 1 · 그림 4.
- "With 1 M NaPF₆ in diglyme only hydrogen and small amounts of ethylene were detected." — 표 1 · p.10.
- "The authors assign the ethylene to EC reduction and, on the basis of literature reports, infer sodium ethylene dicarbonate and Na₂CO₃ as the accompanying solid products." — p.8 ("infer" 를 빼지 않는다).
- **인용 금지**: '실시간 측정으로 SEDC 와 Na₂CO₃ 를 확인했다' · 'diglyme 의 SEI 는 무기물이고 얇다는 것을 보였다' · 'EC 환원이 비가역 용량의 대부분' · 'H₂ 가 소듐화 때 5 µmol/g 난다' (충전 끝의 몫이 들었다) · '하드카본에서 CO₂ 는 나지 않는다' · 그림에서 읽은 전압과 전하 셈을 저자의 값으로.

## 9. 원문 문제

**결론을 좁혀 읽을 것**

① **'SEI 는 주로 EC 환원으로 만들어지고 SEDC · Na₂CO₃ 가 주성분이다' (p.9 · 11) 는 기체만으로 서지 않는다.** C₂H₄ 의 전하는 비가역 전하의 1.5–1.7 % 이고 세 기체를 다 넣어도 약 3 % 다 [카드 산술 · 그림 5 의 figure-read ≈ 값]. 저자에게 유리한 점: 비가역 전하에는 탄소에 갇힌 소듐처럼 막과 상관없는 몫도 들어 있어 막 가운데 C₂H₄ 를 낸 몫은 이보다 클 수 있고, 칩에 안 잡힌 기체가 있을 수 있다. 저자는 diglyme 의 C₂H₄ 를 스스로 "a minor but measurable contribution to the overall irreversible capacity" 라고 적고 (p.10 · 숫자 없음), 양은 "rough estimate", 그림은 "postulated" 라고 한다 (p.10). EC:DMC 의 C₂H₄ 가 비가역 용량에 얼마나 드는지는 적지 않았다. '기체 가운데서는 EC 의 C₂H₄ 가 으뜸' 까지는 튼튼하다. 결론의 "direct, time-resolved evidence of solvent-dependent differences in SEI chemistry" (p.11) 는 '용매에 따라 기체가 다르다는 직접 증거' 로 읽는다.

② **"gas evolution is observed exclusively during the first discharge cycle" (p.10) 는 H₂ 에서 그림 4 와 맞지 않는다.** 'first discharge cycle' 을 첫 방전으로 읽으면 (바로 다음 문장의 "this initial reductive window" 가 이쪽이다) 첫 충전 끝의 H₂ 가 걸리고, 첫 사이클로 읽으면 (그다음 문장이 그림 5 의 "first cycle" 합을 부른다) 둘째 충전 끝에 다시 오르는 H₂ 만 걸린다. H₂ 의 가장 큰 봉우리는 두 전해질 모두 첫 **충전** 의 끝에 서고 (diglyme 은 2.9 h 의 뾰족점과 높이가 비슷하고 넓이는 이쪽이 크다 [판독]), 둘째 충전의 끝에도 다시 오른다. 막대의 H₂ 는 이 몫을 넣어야 채워진다 (§4-2). 저자에게 유리한 점: C₂H₄ 는 그 말대로다. 저자 자신이 2.5 V 의 H₂ 를 따로 적었고 (p.9), 결론은 "the majority of gas evolution" 으로 낮췄다 (p.11). 그림에서 읽은 넓이로도 세 기체의 합은 EC:DMC 의 약 8 할 (CO 는 4.6–6.8 h 의 언덕만 셈 · 18.4–20.1 h 의 2.1 까지 넣으면 약 7 할), diglyme 의 약 2/3 가 첫 방전이다 [판독 · 카드 산술].

③ **'첫 사이클에 막이 다 만들어진다' 고 읽을 만큼 바탕선이 낮지 않다.** 첫 방전 뒤 C₂H₄ 의 반 시간 평균은 figure-read ≈ ±0.02 pmol/s 로 오르내린다 [판독]. 0.02 pmol/s 가 10 h 이어지면 3 µmol/g, 곧 첫 사이클 C₂H₄ 의 1/3 이다 [카드 산술]. CO₂ 도 마찬가지로, diglyme 쪽 선은 처음부터 끝까지 figure-read ≈ +0.05 pmol/s 에 떠 있다 [판독]. 바탕선은 손으로 뺐고 (p.5) 검출 한계는 적혀 있지 않다. 저자는 막이 "dynamic" 하고 계속 바뀐다고도 적는다 (p.10).

④ **CO 의 막대 (3.3 µmol/g) 는 바탕선의 크기다.** 가장 뚜렷한 것이 5.8 h 의 넓은 언덕인데 높이가 띠의 반폭과 같고, 같은 때 H₂ 와 CO₂ 에도 작은 언덕이 있다. 처음 한 시간은 0 아래로 내려가고, 18.4 h 의 튐부터 20.1 h 까지도 figure-read ≈ 2.1 µmol/g 어치가 0 위에 있다 (튐의 0.6 포함 · 언덕은 2.7 · §4-2 · 4-3). 전압 평탄 (0.05 V) 에서 용매가 환원된 것인지 세 채널이 함께 흔들린 것인지 이 그림으로는 못 가른다. 원문은 CO 를 "only trace amounts" (p.8 · 11), diglyme 의 C₂H₄ 를 "only trace" (p.1) · "minute quantities" (p.11), 표 1 에서는 둘 다 "low amounts" 라 부른다. 막대로는 3.3 과 2.7 µmol/g 이라, 자취라 부른 것이 으뜸 기체 (8.4) 의 4 할과 1/3 이다. 흐름의 꼴로 보면 diglyme 의 C₂H₄ (꼭대기 0.10 ↔ 흔들림 ±0.06 pmol/s) 가 CO 보다 또렷하다.

⑤ **diglyme 의 막이 "predominantly inorganic" 하고 "thinner" 하다는 말 (p.10) 은 잰 것이 아니다.** 기체가 적다는 것에서 바로 나오지 않는다: 같은 논문의 표 1 이 C₂H₄ 에 "Possibly organics" 를 달았고, C₂H₄ 를 내는 에터 분해를 짝 맞춰 적으면 남는 것은 유기 알콕사이드다 (§4-5 [카드 해석]). 기체를 잰 셀의 비가역 전하는 diglyme 쪽이 적지 않지만, 저자가 전해질이 마른 탓이라 한 용량 손실 (p.6) 이 섞였을 수 있어 반증으로 쓰지 않는다 (§4-6). 저자에게 유리한 점: 동전 셀의 첫 효율은 diglyme 이 2.6 %p 높고, 얇다는 말에는 ref 35 를 단다.

⑥ **환원에 버티는 까닭을 LUMO 로 댄다 (p.3 · 10).** 값도 계산도 싣지 않았다 (p.3 은 ref 14 의 인용 · p.10 에는 출처가 없다). 이웃 카드 `peljo2018_homo_lumo_misconception_electrolyte_redox_window` 는 LUMO 가 환원 전위가 아니라는 정의 쪽 근거를 준다. 값 쪽으로는 `zhang2022_redox20_li_battery_solvent_redox_potential_functional_benchmark` 의 48 분자 (M08-HX · 이온 없는 분자 하나) 에서 LUMO 와 계산한 환원 전위의 상관이 r = −0.28 로 약하다 (그 카드 §4-6 의 산술). 저자에게 유리한 점: 같은 표에서 DEGDME 의 LUMO 가 EC · DMC 보다 높은 것은 저자의 말대로다 (−0.34 ↔ −0.73 · −0.41 eV · 그 PDF p.8 표 4). 그 표의 EC 환원 전위는 그 카드가 쓰지 말라고 한 값이라 여기서도 견주지 않는다.

**값을 옮길 때 조심할 것**

⑦ **"sharp H₂ peak on discharge at 2.5 V" (p.9) 는 그림으로는 충전의 끝이다.** 전류가 + (소듐이 빠지는 쪽) 인 동안 오르기 시작해 전류가 뒤집히는 때 꼭대기에 이르고, 방전에 들어서며 준다 (§4-3). 저자의 설명 (Na 금속 쪽이 강한 환원 자리) 은 충전 때 Na 금속이 환원 전극이 된다는 점과는 맞는다 [카드 해석].

⑧ **전기화학 조건은 같지만 ("identical electrochemical conditions" · p.3) 물은 다르다.** 10.1 ↔ 23.33 ppm 이고 하나는 말리고 하나는 받은 대로 썼다 (p.4). H₂ 를 견줄 때 걸린다.

⑨ **"minor loss in capacity" (p.6) 는 두 셀에서 크기가 다르다.** 첫 충전의 길이로 보면 기체 셀은 동전 셀보다 EC:DMC 에서 약 7 %, diglyme 에서 약 22 % 짧다 (그림 3 · figure-read ≈ 9.1 ↔ 9.8 h · 8.0 ↔ 10.2 h · 동전 셀은 ±0.3 h) [판독 · 카드 산술]. 저자는 전해질이 마른 탓으로 보고 "not systematic" 이라 적는다 (p.6). diglyme 의 기체 결과를 동전 셀의 성능과 이을 때 조심한다.

**오타 수준**

⑩ 식 7 은 "protic impurities such as alcohols or organic acids" 의 보기로 불렸지만 (p.9) 반응물이 NaOH 다 · 참고문헌 20 과 23 은 같은 논문의 두 판 (국제판 · 독일판) · 쓴 ixdat 는 v 0.3.0 인데 ref 24 는 0.2.8 문서 · 그림 1 의 "Celguard".

## 10. 주의 / 한계

**저자가 적은 것**: H₂ 의 출처는 정할 수 없다 (p.9 · 11) · diglyme 의 환원 길은 아직 세워지지 않았다 (p.10) · 막의 그림은 다른 분석으로 확인해야 한다 (p.10 · 11) · 휘발하는 용매의 증발이 셀의 한계이고 용량이 줄었다 (p.6 · 11) · 자료는 요청하면 준다 (p.12).

**카드가 본 것**: 기체 셀의 수와 되풀이가 안 적힘 · 기준 전극 없음 · Na 금속과 하드카본이 한 칸에 있어 어느 전극의 기체인지 못 가름 · BET 넓이 · 담지량 · 1 C 의 정의 · 모은 효율 · 검출 한계 없음 · 바탕선을 손으로 뺌 · m/z 28 의 처리 미기재 · m/z 108 까지 훑었지만 실은 것은 네 기체뿐 · 전류를 켜지 않은 대조 셀의 기체는 말이 없음.

## 11. [미확인] 목록

기체 셀의 수 · 그림 2 의 ± 의 뜻과 셀 수 · 1 C 의 정의와 담지량 · EC:DMC 1:1 이 부피인지 무게인지 · 온도의 값 · C₂H₄ 를 어느 m/z 로 셌는지와 m/z 28 을 가른 법 · 교정 기체의 조성 · 칩이 모으는 효율과 신호의 지연 · CO 막대에 더한 구간 · C₂H₄ 어깨의 정체 · 18.4 h · 2.9 h 뾰족점의 까닭 · HF 농도 · 탈용매화 값이 셈인지 측정인지 (ref 13 은 열지 않았다) · ref 16 · 25 의 배정이 어느 전해질과 전위의 것인지.

## 12. 더 볼 참고문헌 (원문 서지 그대로)

- 25 P. Zhang, S. Nakahata, B. Peng, B. Li, D. Zhang, K. Inoue, L. Wang, I. Honma and S. Ye, Online Mass Spectrometry Investigation of SEI Formation on Carbon Electrode Surfaces in Sodium-Ion Batteries: Oxygen and Additive Effects, ACS Appl. Energy Mater., 2026, 9, 319–333, DOI: 10.1021/acsaem.5c03054. — 소듐 셀의 기체와 표면을 함께 본 앞 연구. SEDC · Na₂CO₃ 배정의 근거 둘 가운데 하나.
- 16 Y. Pan, Y. Zhang, B. S. Parimalam, C. C. Nguyen, G. Wang and B. L. Lucht, Investigation of the solid electrolyte interphase on hard carbon electrode for sodium ion batteries, J. Electroanal. Chem., 2017, 799, 181–186, DOI: 10.1016/j.jelechem.2017.06.002. — 배정의 다른 근거. 하드카본 SEI 의 XPS.
- 20 D. B. Thornton, B. J. V. Davies, S. B. Scott, A. Aguadero, M. P. Ryan and I. E. L. Stephens, Probing Degradation in Lithium Ion Batteries with On-Chip Electrochemistry Mass Spectrometry, Angew. Chem., Int. Ed., 2024, 63, e202315357, DOI: 10.1002/anie.202315357. — 같은 장치의 리튬 판. m/z 를 가르고 정량한 법을 확인할 자리.
- 35 H. S. Hirsh, B. Sayahpour, A. Shen, W. Li, B. Lu, E. Zhao, M. Zhang and Y. S. Meng, Role of electrolyte in stabilizing hard carbon as an anode for rechargeable sodium-ion batteries with long cycle life, Energy Storage Mater., 2021, 42, 78–87, DOI: 10.1016/j.ensm.2021.07.021. — 에터 쪽 막이 더 얇다는 말의 출처.
- 13 Z. Lv, T. Li, X. Hou, C. Wang, H. Zhang, J. Yan, Q. Zheng and X. Li, Solvation structure and solid electrolyte interface engineering for excellent Na+ storage performances of hard carbon with the ether-based electrolytes, Chem. Eng. J., 2022, 430, 133143, DOI: 10.1016/j.cej.2021.133143. — 탈용매화 88 · 100 · 109 · 128 kJ/mol 의 원전.
- 28 M. Onuki, S. Kinoshita, Y. Sakata, M. Yanagidate, Y. Otake, M. Ue and M. Deguchi, Identification of the Source of Evolved Gas in Li-Ion Batteries Using [sup 13]C-labeled Solvents, J. Electrochem. Soc., 2008, 155, A794, DOI: 10.1149/1.2969947. — 식 5 (EC → CO) 의 출처. 동위 원소로 EC 와 사슬형의 CO 를 가른 법 (이미 받을 목록에 있음).

## 13. 용어 풀이

- **EC-MS (전기화학 질량 분석)** — 전극에서 난 기체를 곧바로 질량 분석기로 보내 전류 · 전압과 나란히 재는 방법. 여기서는 작은 구멍이 뚫린 막 칩이 전극 바로 아래에서 기체를 빨아들인다.
- **OEMS · DEMS** — 앞의 것은 셀 위 빈 공간의 기체를 조금씩 뽑아 쌓인 양을, 뒤의 것은 막이나 흐르는 기체로 나는 빠르기를 재는 방법.
- **pmol/s** — 1 초에 10⁻¹² 몰. 한 시간이면 3.6 nmol.
- **m/z** — 이온의 질량 ÷ 전하. CO 와 C₂H₄ 는 둘 다 28 에 걸려, 다른 자리 (26 · 27) 로 C₂H₄ 를 가려내야 CO 를 셀 수 있다.
- **바탕선** — 반응이 없을 때의 신호. 어디에 긋느냐에 따라 약한 기체의 양이 크게 바뀐다.
- **SEDC** — 소듐 에틸렌 다이카보네이트 (CH₂OCO₂Na)₂. EC 둘이 전자 둘을 받고 C₂H₄ 하나를 내며 남는 SEI 유기 성분 후보.
- **diglyme (DEGDME)** — 다이에틸렌 글리콜 다이메틸 에터 CH₃O(CH₂CH₂O)₂CH₃. 산소 셋이 Na⁺ 를 감싸는 에터.
- **ICE (첫 쿨롱 효율)** — 첫 충전 용량 ÷ 첫 방전 용량 (하드카본 반쪽 셀). 100 % 에서 모자란 만큼이 막을 만들거나 탄소에 갇힌 전하다.
- **두 극 셀** — 기준 전극이 따로 없는 셀. 'vs Na⁺/Na' 라고 적어도 Na 금속 쪽의 과전압이 섞인다.

## 14. 관련 카드

- [`rapp2026_hard_carbon_gassing_lithiation_sodiation_oems`](rapp2026_hard_carbon_gassing_lithiation_sodiation_oems.md) — 하드카본에서 나는 기체를 Na 와 Li 로 견준 논문. 양 · 시작 전압 · 산화 끝의 H₂ 를 견주는 짝 (§4-4 · §7-1).
- [`liu2026_sodium_sei_formation_interface_reactor_sampling_mlip`](liu2026_sodium_sei_formation_interface_reactor_sampling_mlip.md) — Na 금속 위 EC · DME 의 산물 모의와 GC · XPS (§7-1).
- [`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`](kumar2016_ec_vc_fec_reduction_na_ion_sei_dft.md) — 식 1 · 2 · 5 에 맞는 Na⁺ 곁 EC 의 두 갈래.
- [`stottmeister2024_propylene_oxide_formation_alkali_metal_gas`](stottmeister2024_propylene_oxide_formation_alkali_metal_gas.md) — PC 쪽의 기체 (프로펜 · PO · CO₂ 안 보임).
- [`peljo2018_homo_lumo_misconception_electrolyte_redox_window`](peljo2018_homo_lumo_misconception_electrolyte_redox_window.md) · [`zhang2022_redox20_li_battery_solvent_redox_potential_functional_benchmark`](zhang2022_redox20_li_battery_solvent_redox_potential_functional_benchmark.md) — LUMO 로 환원 안정성을 말하면 안 되는 까닭과, LUMO 와 계산한 환원 전위의 상관이 약한 자료 (§9 ⑥).
- [`cresce2017_na_carbonate_electrolyte_solvation_nmr_raman`](cresce2017_na_carbonate_electrolyte_solvation_nmr_raman.md) — 껍질이 EC 를 고르는 정도.
- [`mogensen2016_sei_solubility_na_vs_li_self_discharge`](mogensen2016_sei_solubility_na_vs_li_self_discharge.md) · [`ma2021_sei_dissolution_mitigation_naf_na2co3_solubility`](ma2021_sei_dissolution_mitigation_naf_na2co3_solubility.md) — 서론이 든 '더 녹는다' 의 출처는 Ma 2021 (ref 9) 이고, 이어지는 용량 손실에 단 것이 Mogensen 2016 (ref 8) 이다.

## 15. 🗨️ Q&A

**Q1. EC 는 하드카본 위에서 몇 V 에서 환원되기 시작하나?**
A. 이 논문은 숫자를 적지 않았다. 그림에서 읽으면 C₂H₄ 가 약 1.0 V 부터 낮게 나오고, 0.6–0.7 V 에서 가팔라져 0.49 V 에서 가장 세다 [판독 figure-read ≈ · 두 극 셀 전압]. '시작' 을 어느 것으로 부를지 먼저 정해야 한다.

**Q2. 이 논문이 SEDC 를 봤나?**
A. 아니다. C₂H₄ 를 봤고, EC 에서 C₂H₄ 가 나면 SEDC 나 Na₂CO₃ 가 짝으로 남아야 한다는 화학량론과 문헌 (ref 16 · 25) 으로 이름을 붙였다.

**Q3. 그러면 C₂H₄ 의 양으로 SEDC 와 Na₂CO₃ 의 비를 알 수 있나?**
A. 못 한다. 식 1 · 2 · 3 이 모두 C₂H₄ 하나에 전자 둘이다. 쓰인 EC 의 수 (둘 ↔ 하나) 는 다르지만 남은 EC 를 재지 않았다.

**Q4. diglyme 이 덜 분해된다는 것은 맞나?**
A. C₂H₄ 와 CO 가 적다는 것은 맞다. 분해 전체가 적은지는 기체만으로 모른다. 동전 셀의 첫 효율은 그쪽을 가리킨다 (93.8 ↔ 91.2 %). 기체를 잰 셀의 첫 효율은 거꾸로지만 (figure-read ≈ 87 ↔ 91 % [판독 · 카드 산술]) 실린 곡선이 하나씩이고 (셀 수는 안 적힘), 저자가 전해질이 마른 탓이라 한 용량 손실 (p.6) 이 섞였을 수 있어 반증으로 쓰지 않는다.

**Q5. H₂ 는 SEI 를 만드는 환원에서 나온 것인가?**
A. 모른다. 첫 방전에 난 몫은 막대의 1/3–1/2 이고 [카드 산술] 나머지는 첫 충전 끝에서 난다. 저자는 물 · NaOH · HF 의 환원을 후보로 들지만 (표 1 의 짝은 산화물과 플루오린화물) 하나로 정할 수 없다고 적고 (p.9 · 11), 2.5 V 의 것은 Na 금속 쪽 반응일 수 있다고 본다 (p.9). 용매가 환원된 증거로는 읽지 않는다.

**Q6. CO₂ 가 안 보였으니 CO₂ 를 내는 갈래는 계산하지 않아도 되나?**
A. 빼지 않는다. 실린 것은 '이 셀의 바탕선 위로는 안 보였다' 이고, 느리게 나는 기체나 생긴 뒤 다시 쓰인 기체는 이 자료로 알 수 없다. 다른 조건에서는 CO₂ 가 잡힌 보기가 있다 (§7-1).
