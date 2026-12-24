<!-- digest 표준 양식 확장 (paper-level STANDALONE). ★ = 우리 계획과 바로 닿는 항목.
     본 카드 = kollenda2024_time_sensitivity_calendered_electrode_springback_storage.md (절 번호 · 머리 상자 · 그림 표 꼴) · 형식 이웃 = jeon2026_xct_lbm_electrolyte_wetting_calendered_electrodes.md.
     쪽 표기 = 인쇄 쪽 p.5227–5235 (PDF 쪽 n = 인쇄 5226 + n) · SI = S-1…S-7 (인쇄 쪽). -->
# 흑연 + Li₆PS₅(Cl,Br) + NBR 복합 음극을 400 MPa 로 눌렀다 빼면 흑연과 고체전해질의 경계가 가압 방향과 직각으로 벌어져 있고 (폭 0.1–0.7 µm [판독]), 40 MPa 를 걸고 돌린 셀에서는 그 틈이 크게 줄어 있다 — "뺄 때 벌어졌다" 는 뺀 뒤 단면에서 이끌어 낸 추론이며, 되돌아온 양 · 기공 · 누른 채 찍은 영상은 없다 — Lee · Kim · Lee · Lee · Kim · Yoon · Ahn (ACS Applied Energy Materials 2022)

> **N-263** · 정독 347 · slug `lee2022_stack_pressure_crack_healing_binder_sei_graphite_sulfide_anode` · DOI `10.1021/acsaem.2c00603` · type `실험 (황화물 전고체 전셀 · 성형압 400 MPa → 0 → 적층압 40 MPa · 이온 밀링 단면 SEM · STEM-EDS · EELS · EIS) — 계산 없음 · 되돌아옴 양 없음 · 압력별 자료 없음` · PDF `2. Crack healing mechanism by application of stack pressure to the carbon-based composite anode of an all-solid-state battery.pdf` (+ SI `2. Sup Crack healing mechanism …pdf` 7 쪽) · digested `2026-12-24` · 듀엣2 · status ✅
> elements: Br, C, Cl, Co, Li, Mn, Ni, O, P, S
> methods: SEM, FIB, STEM, EDS, EELS, EIS
>
> **저자**: Hyun-Jeong Lee (KIST 분석센터 · 고려대) · Hae-Ryoung Kim · Kyu-Jun Lee · Yebin Lee · Hong-Kyu Kim (KIST 분석센터) · **Woo-Young Yoon\*** (고려대 Materials Science and Engineering) · **Jae-Pyoung Ahn\*** (KIST 분석센터) — *ACS Appl. Energy Mater.* **2022**, 5, 5227–5235 · 접수 2022-02-25 · 승인 2022-03-31 · 게재 2022-04-15 · 연구비 현대자동차 (Battery NGV) · NRF 2020R1A2C1012838 · 이해상충 없음 `[본문 p.5227 · p.5233]`.
> **이웃 카드**: [`kollenda2024_…`](kollenda2024_time_sensitivity_calendered_electrode_springback_storage.md) (압연 흑연 음극의 보관 중 되돌아옴) · [`miss2026_…`](miss2026_insitu_conductivity_porosity_pressure_compaction.md) (SE · NMC 펠릿의 다이 안 · 다이 밖 회복) · [`heck2026_…`](heck2026_densification_sulfide_se_binder_scalable.md) (고무 바인더 황화물 시트의 되튐) · [`koerver2018_…`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md) (이 논문의 참고 [41]) · [`doux2020_pressure_effects_…`](doux2020_pressure_effects_sulfide_se_jmca.md) (참고 [47]) · [`doux2020_stack_pressure_assb`](doux2020_stack_pressure_assb.md) (참고 [50]).
> **받은 것**: 본문 9 쪽 (Fig. 1–6 · 참고문헌 54) + SI 7 쪽 (Fig. S1–S4 · Table S1).  본문이 부른 SI 는 모두 받았다.  번호 붙은 식 · 영상은 없다.
> **표지**: `[본문]` 원문에 인쇄된 값 · `[판독]` 그림에서 읽은 값 (방법과 오차는 §3-10) · `[카드 산술]` 원문 · 판독 값으로 계산한 값 · `[카드 해석]` 이 카드의 해석 · `[미확인]` 원문에 없음.
> **이름**: SE = 고체전해질 · AM = 활물질 (여기서는 흑연) · '틈' = 원문의 crack · '적층압 셀' = 40 MPa 를 걸고 돌린 셀 · '무압 셀' = 외부 적층압 없이 돌린 CR2025 셀 (코인셀 자체의 조임 압력은 적히지 않았다) · 'pristine' = 400 MPa 를 뺀 뒤 사이클 전.
> **판독 원자료**: `litdb/figures/lee2022_stack_pressure_crack_healing_binder_sei_graphite_sulfide_anode/digitized.csv` (265 행) · 크롭 41 장 (다시 자름 10 · 손으로 새로 자름 31) — `figures.json`.

---

## 0. 결론 먼저 — 우리 질문에 대한 답

**한 문장**: 흑연 · Li₆PS₅(Cl,Br) · NBR 복합 음극을 400 MPa 로 눌렀다 빼면 흑연과 SE 사이가 가압 방향과 직각으로 벌어져 있고, 40 MPa 를 걸고 70 °C 에서 돌린 셀의 단면에서는 그 틈이 크게 줄어 있다.  다만 **언제 벌어졌는지** 를 직접 보인 자료는 없다.

| 우리 질문 | 답 | 자리 |
|---|---|---|
| 400 MPa 를 빼면 무엇이 남나 | 흑연 경계의 틈 (대부분 흑연\|SE, 일부 흑연\|흑연).  대부분 가압 방향과 직각으로 눕는다 | p.5229 · Fig. 3a |
| 틈은 얼마나 넓고 긴가 | 폭 0.1–0.7 µm (중앙값 0.25) · 단면 1 µm² 마다 길이 0.19 µm `[판독]`.  원문에는 숫자가 없다 | §3-3 |
| 뺄 때 생긴 것이 확실한가 | 아니다.  본문도 "believed" · "inferred" 로 적은 추론이다 | p.5229 · §11-1 |
| 되돌아온 양 · 기공은 | 없다 | — |
| 40 MPa 를 걸면 | 틈 길이가 1 사이클 뒤 약 1/3 · 10 사이클 뒤 약 1/10 이다 `[판독]` (세는 규칙에 따라 0.2–0.6 · 0–0.25).  다른 셀이고 70 °C · 충방전이 함께 있었다 | §3-3 |
| 압력만의 효과는 | 사이클 전 분극 저항 ≈300 → ≈100 Ω 하나로만 볼 수 있다 `[본문]` | p.5231 · Fig. 6 |
| SEI 가 틈을 메웠나 | 바인더 조성은 압력이 없어도 바뀐다.  저자도 압력은 "only a mechanical role" 이라 적는다 | p.5230 |
| 우리가 가져갈 것 | ① 400 → 0 → 40 MPa 라는 경로 ② pristine 의 틈이 AM 쪽 경계에 몰린다는 관찰 ③ '틈 길이 밀도 · 방향' 이라는 관측량 | §8 · §9 |

⛔ **떼면 안 되는 한정어**
1. **모두 압력을 빼고 셀을 분해한 뒤의 단면**이다.  적층압 셀 (Fig. 3b · c) 도 부러뜨리고 이온 밀링하느라 (S-2) 40 MPa 를 푼 뒤에 봤다.
2. **조건마다 그림 한 장 (≈400 µm²)** 이고 서로 다른 셀이다.  같은 자리를 앞뒤로 본 것이 아니다.
3. **활물질이 흑연**이다.  흑연은 충전 때 부푼다.  우리 NCM 은 단단하고 충전 때 줄어든다 (§7-3).
4. **NBR 2.5 wt%** 가 경계에 ≈100 nm 층으로 있다.  바인더 없는 계와는 경계의 세기가 다르다.
5. **70 °C · 한 사이클 명목 20 시간** (0.1C 로 셈한 값 `[카드 산술]`) — 압력 · 온도 · 시간 · 전기화학이 함께 작용했다.

⇒ **절대값 전이: 하지 않는다** (틈 폭 · Ω · 용량 모두).  옮길 수 있는 것은 압력 경로, 틈이 생기는 자리와 방향, 세는 방법이다.

---

## 0-1. ★ 고른 의도 대조

목록의 '왜' 칸: *"흑연 + argyrodite 복합체에서 성형압 400 MPa 를 빼면 미세균열이 생기고 40 MPa 로 다시 붙는다고 보고했다."* (묶음 1 — 압력을 뺄 때)

| 의도의 말 | 판정 | 원문 · 조건 |
|---|---|---|
| "흑연 + argyrodite 복합체" | **채움** | 흑연 68.25 : Li₆PS₅(Cl,Br) 29.25 : NBR 2.5 wt% (p.5228).  목록 덧말대로 양극이 아니라 **음극**이다 |
| "성형압 400 MPa 를 빼면 미세균열이 생기고" | **일부** | 뺀 뒤 단면에 틈이 있는 것은 보였다 (Fig. 3a · 4a).  "빼서 생겼다" 는 추론이다: *"It is believed that these cracks in the manufacturing stage are formed because of the back pressure generated when the high fabrication pressure of 400 MPa is released"* (p.5229) |
| "40 MPa 로 다시 붙는다" | **채움 (조건 붙음)** | *"The 1-cycle and 10-cycle ASSBs under the stack pressure demonstrated a remarkable crack healing phenomenon, while only small pores remained"* (p.5229).  40 MPa 만 걸고 사이클하지 않은 셀의 단면은 없다 |
| "고 보고했다" | **채움** | 초록이 그대로 적는다: *"The microcracks were generated when a fabrication pressure of 400 MPa was released but were mechanically bonded under a stack pressure of 40 MPa during cycle tests"* (p.5227) |
| (묶음 1 이 찾는 수치) 되돌아옴 % · 누른 채와 뺀 뒤의 기공 | **없음** | 두께 변화 · 밀도 · 기공을 재지 않았다 |
| (묶음 1 이 찾는 수치) 접촉 손실 · 전도도 변화 | **일부** | 분극 저항 ≈300 (무압) ↔ ≈100 Ω (40 MPa) `[본문 p.5231]` · 전도도 값은 없다 |

⇒ **의도 대조 결과: 일부** — 틈과 그 치유는 보고했지만, 되돌아온 양과 "뺄 때 생겼다" 는 직접 증거는 없다.

---

## 0-2. ★ 꼭 뽑을 숫자 (여섯 묶음)

**정의부터**
- **상태**: SEM · TEM 값은 모두 압력을 빼고 분해한 뒤의 값이다.  EIS 의 "pressurized" 는 40 MPa 를 건 채 잰 것으로 읽히지만 원문이 따로 적지 않았다 `[미확인]`.
- **다이**: 성형은 다이 안 일축 가압이다 (Fig. 1a).  단면은 꺼낸 뒤 봤다.
- **밀도 · 기공**: 원문에 없다.  따라서 진밀도 분모도 없다.
- **저항**: 양극까지 든 전셀의 Ω 이다.  전극 면적이 없어 면적 저항으로 바꿀 수 없고, 한 면 · 두 면 값의 구분도 없다.
- **틈 길이 밀도** (이 카드의 관측량): 단면 1 µm² 안에 있는 열린 틈의 길이 (µm).  무엇을 세는지는 §3-3 의 규칙 하나로 정했다.

| 묶음 | 항목 | 값 | 자리 |
|---|---|---|---|
| **1 압력을 뺄 때** | 되돌아옴 % | **없음** | — |
| | 기공 (누른 채 · 뺀 뒤) · 진밀도 | **없음** | — |
| | 압력 | 성형 400 MPa → 0 → 적층 40 MPa | `[본문 p.5228]` |
| | 유지 시간 | 성형 1 분 미만 (그림 안 글자) · 적층압은 사이클 내내 | `[본문 Fig. 3]` |
| | 입경 | 흑연 10–15 µm · SE "a few micrometers" · NCM711 5–10 µm | `[본문 p.5228]` |
| | 조성 | 흑연 68.25 : SE 29.25 : NBR 2.5 wt% | `[본문 p.5228]` |
| | 접촉 변화 (저항) | 분극 ≈300 (무압) → ≈100 (40 MPa) → ≈20 Ω (40 MPa · 5 사이클) | `[본문 p.5231]` |
| | 접촉 변화 (단면) | 틈 길이 밀도 0.19 → 0.07 (1 사이클) → 0.02 µm⁻¹ (10 사이클) · 범위는 §3-3 | `[판독 Fig. 3]` |
| **2 항복 · 경도 · 크리프** | 경도 · 항복 · 크리프 | **없음** | — |
| | 탄성계수 | 탄소 2.3–15.3 GPa — 출처 표시 없이 적은 인용값 | `[본문 p.5229]` |
| | Cl/Br 비 | 식 표기로 1 : 1 · EDS 로 0.68–0.89 | `[카드 산술 Table S1]` |
| **3 활물질이 지는 하중** | 하중 몫 · 입자 응력 | **없음** | — |
| | 활물질 분율 | 흑연 68.25 wt% ≈ 고체 부피의 0.60–0.63 | `[카드 산술 · 밀도 가정]` §3-1 |
| **4 MPM 접촉** | 전부 | **없음** (계산이 없다) | — |
| **5 입계 · 파괴** | 입계 강도 · 분리 에너지 · 파괴 인성 | **없음** | — |
| | 틈이 생기는 자리 | 대부분 흑연 경계 (pristine 틈 길이의 86 % · 흑연\|흑연 15 % 포함).  SE 끼리는 7–14 % | `[본문 p.5229]` · `[판독 Fig. 3a]` |
| **6 점착 · 코팅** | 표면 에너지 · 부착력 · 유동성 | **없음** | — |
| | 바인더 층 | NBR, 닫힌 경계에서 ≈100 nm | `[본문 p.5230]` |
| | 습도 | 없음.  글러브박스 산소 0.2 ppm 미만만 적혔다 | `[본문 p.5229]` |

---

## 1. 한 줄 요약
흑연 음극을 400 MPa 로 눌렀다 빼면 흑연과 SE 사이가 옆으로 벌어지고, 바인더 (NBR) 가 실처럼 늘어나 두 면을 잇고 있다.  40 MPa 를 걸고 1 · 10 사이클 돌린 셀에서는 경계가 대부분 닫혀 있고 ≈100 nm 바인더 층이 Li · C · O · S 를 담은 층으로 바뀌어 있다.  무압 셀은 틈이 남고 일곱 사이클 만에 용량을 거의 잃는다.  저자는 압력이 틈을 기계적으로 닫고, 충방전이 바인더를 SEI 로 바꿔 붙임을 굳힌다고 설명한다.

## 2. 메타
| 항목 | 내용 |
|---|---|
| 서지 | *ACS Applied Energy Materials* 5 (2022) 5227–5235 · Article |
| 분류 | 실험 · 제조 압력과 적층압이 복합 음극 단면에 주는 영향 |
| 재현에 쓸 자료 | 그림뿐.  원자료 (용량 · EIS · EDS) 공개 문장 없음 |
| SI | S-2 시료 준비 (Fig. S1) · S-3 저배율 SEM (Fig. S2) · S-4 STEM 분석 전후 (Fig. S3) · S-5 무압 1 사이클 STEM-EDS (Fig. S4) · S-6 조성표 (Table S1) |

---

## 3. 핵심 수치 ★

### 3-1. 재료 · 조성 · 셀 `[본문 p.5228]` (다른 표지는 적음)

| 항목 | 값 |
|---|---|
| 음극 조성 | 흑연 : SE : 바인더 = 68.25 : 29.25 : 2.5 wt% (합 100) |
| 도전재 | 본문은 슬러리에 *"a carbon additive"* 를 넣었다고 적지만 위 비율에는 자리가 없다 |
| 바인더 · 용매 | NBR (나이트릴 부타다이엔 고무) · 무수 자일렌 · 슬러리를 닥터 블레이드로 집전체에 바름 |
| 흑연 | 10–15 µm · 등급 · 형상 없음 |
| SE | Li₆PS₅(Cl,Br) argyrodite · *"a few micrometers"* · 전도도 · 밀도 없음 |
| 양극 | NCM711 (Li(Ni₀.₇Co₀.₁₅Mn₀.₁₅)O₂ · 5–10 µm) + SE · 배합비 없음 |
| 층 두께 | 양극 ≈100 · SE ≈30 · 음극 ≈100 µm (그림과 다르다 — §3-9) |
| 셀 | CR2025 전셀 · 2.5–4.3 V · 0.1C · 70 °C · *"up to 30 cycles"* (그림은 10 사이클까지) |
| 반복 | 셀 시험 · EIS 는 *"averaged from three replicate measurements"* · 오차 막대 없음 |
| 음극의 고체 부피 몫 `[카드 산술]` | 흑연 0.60–0.63 · SE 0.32–0.35 · NBR 0.05 — 밀도를 흑연 2.2 · SE 1.64–1.86 · NBR 1.0 g/cm³ 로 **가정**했다 (원문에 없음 · Br 이 든 SE 는 더 무거워 SE 몫이 조금 더 작다) |

### 3-2. 압력을 준 차례 (p.5228–5229 · Fig. 1a · 3)

1. 양극 + SE 층을 먼저 누른다 (압력 값 없음).
2. 음극 층을 얹어 한 방향으로 **400 MPa · 1 분 미만** 누른다.
3. 압력을 뺀다 → pristine.
4. 적층압 셀은 아래 펀치를 올려 **40 MPa** 를 걸고 (성형압의 1/10) 사이클한다.  무압 셀은 외부 압력 없이 사이클한다.
5. 압력을 풀고 셀을 부러뜨려 단면을 본다.

- **Fig. 3 의 압력 선은 개념도**다.  센서 기록이 아니고, 부피나 두께 변화도 없다.
- 40 MPa 를 일정한 힘으로 유지했는지, 간격을 고정했는지는 적히지 않았다 `[미확인]`.  간격 고정이면 사이클 동안 실제 압력이 변한다.
- 400 MPa 를 뺀 뒤 40 MPa 를 걸기까지의 시간도 없다 `[미확인]`.

### 3-3. ★ 단면의 틈 — Fig. 3a–e `[판독]`

원문은 틈의 폭 · 길이 · 밀도를 숫자로 주지 않는다.  이 카드가 원 래스터에서 축척 막대 (10 µm) 로 쟀다.  조건마다 그림 한 장 (381–404 µm²) 이고, **다섯 그림에 같은 규칙**을 썼다.

1. **열린 틈** = 흑연 속보다 어두운 곳, 또는 양쪽보다 뚜렷이 어둡고 가장자리가 밝게 번진 곳.  번짐 없는 회색 줄은 닫힌 경계로 본다.
2. **길이** = 0.5 µm 넘게 이어진 것만.  틈을 건너는 바인더 가닥 (0.5 µm 이하) 은 끊지 않고 잇는다.
3. **나누기** = 양쪽 몸체의 밝기로 흑연\|SE · 흑연\|흑연 · SE\|SE 를 가른다 (그 자리의 EDS 는 없다).  흑연 알 안의 실금과, 알 안인지 흑연끼리인지 못 가린 틈 (0–0.021 µm⁻¹) 은 뺀다.

| 그림 | 상태 | 흑연\|SE | 흑연\|흑연 | SE\|SE | 합 (µm⁻¹) | 합의 범위 (엄격 – 느슨) | 수평 45° 안 몫 | 폭 중앙 / 최대 (µm) |
|---|---|---|---|---|---|---|---|---|
| Fig. 3a | pristine | 0.133 | 0.029 | 0.013 † | **0.189** | 0.114–0.228 | 0.82 | 0.25 / 0.7 |
| Fig. 3b | 40 MPa · 1 사이클 | 0.038 | 0.005 | 0.027 | **0.070** | 0.045–0.132 | 0.55 | 0.25 / 0.6 |
| Fig. 3c | 40 MPa · 10 사이클 | 0.010 | 0.005 | 0.003 | **0.019** | 0.002–0.056 | 0.55 | 0.17 / 0.4 |
| Fig. 3d | 무압 · 1 사이클 | 0.131 | 0.018 | 0.043 | **0.193** | 0.124–0.241 | 0.80 | 0.28 / 0.8 |
| Fig. 3e | 무압 · 10 사이클 | 0.088 | 0.045 | 0.006 | **0.139** | 0.075–0.187 | 0.60 | 0.24 / 0.7 |

† 합에는 한쪽 몸체를 못 가린 0.014 가 더 있다 → SE\|SE 는 0.013–0.027 이다.  범위는 밝기 문턱 · 잇는 길이 · 최소 길이를 함께 바꾼 값이다 (문턱은 `digitized.csv`).

- **자리**: pristine 틈의 약 86 % 가 흑연 경계다 (흑연\|SE 약 70 % · 흑연\|흑연 약 15 %).  SE 끼리는 드물지만 **0 은 아니다**: 맨 아래 가운데 틈은 3.7 µm 에 걸쳐 위아래가 모두 SE 다 (0–255 밝기로 아래 몸체 116–136 · SE 속 109–136 · 흑연 속 78–85).  나머지는 SE 조각 속 짧은 실금 둘 (1.1 µm) 이다.  원문도 *"most cracks"* 라고 적는다 (p.5229).  1 사이클 두 셀에서는 SE 끼리의 몫이 더 크다 (40 MPa 39 % · 무압 22 %).  40 MPa 셀은 흑연 경계의 틈이 준 탓이 크고, SE 끼리의 길이 밀도 (0.027 µm⁻¹) 는 pristine (0.013–0.027 µm⁻¹) 의 위 끝과 같다.
- **방향**: 틈은 가압 방향과 직각으로 눕는다.  pristine 의 흑연\|SE 틈만 보면 수평 45° 안 몫이 0.79 로, 흑연\|SE 경계 자체의 ≈0.6 (어림 ±0.1) 보다 크다 ⇒ 눕는 경향은 납작한 흑연이 누워 있기 때문만은 아니다 `[카드 해석]`.
- **40 MPa 셀**: 같은 규칙끼리 견주면 pristine 의 0.37 배 (0.2–0.6) · 0.10 배 (0–0.25) 다 (괄호 = 밝기 문턱 · 잇는 길이 · 최소 길이 0.2–1 µm 를 바꾼 범위).  줄었다는 것은 어느 규칙에서나 선다.  남은 것은 대부분 짧은 구멍이고 (원문 *"only small pores remained"* p.5229), 1 사이클 셀에는 SE 조각 사이의 3 µm 틈도 있다.
- **무압 셀**: 기본 규칙으로는 0.19 → 0.19 → 0.14 로 늘지 않았다 (규칙을 바꾸면 pristine 의 0.8–1.4 배 · 0.3–0.8 배).  폭도 비슷하다 (§11-5).
- **TEM 에서 가장 넓은 곳**: pristine 0.61 µm (Fig. 4a) · 무압 10 사이클 0.28 µm (Fig. 4d).

### 3-4. 용량 — Fig. 2 `[판독 · ±1 mAh/g]`

기준 질량이 적히지 않았다 (양극 활물질 기준으로 보이는 크기다 `[카드 해석]`).  열 사이클 전부는 `digitized.csv` 에 있다.

| 사이클 | 40 MPa 충전 | 40 MPa 방전 | 무압 충전 | 무압 방전 |
|---|---|---|---|---|
| 1 | 205.9 | 179.1 | 186.6 | 114.4 |
| 2 | 183.9 | 177.6 | 90.9 | 71.4 |
| 3 | 181.6 | 176.1 | 64.6 | 52.0 |
| 5 | 169.3 | 173.9 | 34.3 | 21.0 |
| 7 | 176.6 | 172.0 | 9.0 | 10.8 |
| 10 | 171.2 | 168.6 | 13.8 | 4.5 |

- 첫 사이클 충전 → 방전 손실은 **40 MPa 13.0 % · 무압 38.7 %** `[카드 산술]`.  본문은 ∼7 % · ∼42 % 라 적는다 (§11-7).
- 40 MPa 셀의 방전 용량은 10 사이클 뒤 첫 방전의 94 % `[카드 산술]`.
- 무압 셀은 7 사이클에 첫 방전의 9 % 다.  본문은 *"∼0% of the initial capacity in the first seven cycles"* 라 적는다 (p.5229).

### 3-5. 임피던스 — Fig. 6

| 셀 | 분극 저항 `[본문 p.5231]` | 되살린 값 `[판독]` | 고주파 절편 `[판독]` |
|---|---|---|---|
| 무압 pristine | ≈300 Ω | 276 Ω | 8.1 Ω |
| 40 MPa pristine | ≈100 Ω | 85 Ω | 7.6 Ω |
| 40 MPa · 5 사이클 | "roughly 20 ohm" | 20.6 Ω | 7.2 Ω |

- 앞의 두 셀은 호가 닫히지 않는다.  저주파 직선을 실수축까지 늘린 절편에서 고주파 절편을 뺐다.  5 사이클 셀은 호와 꼬리 사이 골까지 읽었다.
- 등가 회로는 R0 뒤에 R–CPE 셋 (high f · middle f · low f) 을 잇는다 (Fig. 6c).  맞춤값은 없다.
- 원문: *"the ohmic resistance (x-intercept at the high frequency) was kept almost constant regardless of the stack pressure and cycling"* (p.5232).
- ⇒ 40 MPa 가 바꾼 것은 고주파 절편 (주로 SE 분리막 층) 이 아니라 **그 뒤의 저항**이다.  거기에는 전극 안 이온 길의 저항과 AM|SE 계면의 저항이 함께 들어 있다 (Fig. 6b 의 비스듬한 직선 구간은 다공 전극의 이온 수송에서 흔한 꼴이다).  이 자료로는 둘을, 또 음극과 양극을 가르지 못한다 `[카드 해석]`.

### 3-6. 자리별 조성 — Table S1 `[본문 S-6 · TEM-EDS · at% · 적층압 셀만]`

| 원소 | 흑연 0 / 1 / 10 사이클 | 바인더 0 / 1 / 10 사이클 | SE 0 / 1 / 10 사이클 |
|---|---|---|---|
| C | 99.64 / 99.68 / 99.56 | 28.17 / 42.21 / 49.46 | 1.73 / 0.05 / 12.96 |
| O | 0.24 / 0.24 / 0.35 | 51.81 / 48.29 / 37.78 | 4.34 / 5.47 / 5.49 |
| P | 0.00 / 0.04 / 0.05 | 0.22 / 1.18 / 1.41 | 11.85 / 14.59 / 13.14 |
| S | 0.05 / 0.04 / 0.02 | 7.46 / 6.45 / 9.94 | 59.23 / 57.15 / 50.1 |
| Cl | 0.00 / 0.00 / 0.01 | 2.07 / 0.76 / 0.84 | 9.97 / 9.24 / 8.64 |
| Br | 0.00 / 0.01 / 0.01 | 2.65 / 1.13 / 1.12 | 12.38 / 13.56 / 9.68 |
| 합 `[카드 산술]` | 99.9 / 100.0 / 100.0 | **92.4** / 100.0 / 100.6 | 99.5 / 100.1 / 100.0 |

- Li 는 EDS 로 재지 못한다.  측정 자리 수와 오차는 없다.
- 바인더의 C : O 비는 1 : 1.84 → 1 : 1.14 → 1 : 0.76 이다 `[카드 산술]`.  Li₂CO₃ 는 1 : 3 이다 (§11-6).
- SE 자리의 (Cl+Br) : P 는 1.4–1.9 다 `[카드 산술]`.  식 Li₆PS₅(Cl,Br) 의 1 과 다르므로 이 EDS 값으로 SE 조성을 정하지 않는다.

### 3-7. 경계를 가로지른 EDS 선 — Fig. 4 · S4 `[판독]`

| 그림 | 상태 | 음영 폭 (µm) | O > 30 at% 띠 (µm) | 음영 안 평균 C / O / S (at%) |
|---|---|---|---|---|
| Fig. 4a | pristine | 0.46 | 0.42 | 54 / 34 / 6 |
| Fig. 4b | 40 MPa · 1 사이클 | 0.026 | 0.115 | 23 / 44 / 23 |
| Fig. 4c | 40 MPa · 10 사이클 | 0.023 | 0.159 | 19 / 52 / 19 |
| Fig. 4d | 무압 · 10 사이클 | 0.34 | 0.38 | 34 / 46 / 11 |
| Fig. S4 | 무압 · 1 사이클 | 0.063 | 0.137 | 18 / 59 / 17 |

- 닫힌 경계의 산소 띠 0.115–0.159 µm 가 본문의 *"approximately 100 nm-thick layer"* (p.5230) 에 맞는다.
- Fig. 4a · 4d 는 벌어진 틈을 가로질러서 폭이 층 두께가 아니라 **틈 폭**이다.
- 음영은 캡션이 *"marks the SEI area"* 라 하지만 사이클 전인 Fig. 4a 에도 칠해져 있다.  Fig. 4b · 4c 의 음영 폭 (0.02–0.03 µm) 을 층 두께로 옮기지 않는다.

### 3-8. EELS — Fig. 5

| 문턱 | 본문 (p.5230–5231) | 그림 `[판독 · ±0.5 eV]` |
|---|---|---|
| C K | 1 사이클 SEI 가 비정질 바인더보다 *"shifted to the right by approximately 5 eV"* | SEI 가 **왼쪽** (낮은 에너지): 10 % 높이 281.8 ↔ 284.1 eV · 50 % 높이 283.0 ↔ 287.4 eV |
| Li K | *"a strong chemical bond near 58 eV"* | 최고점 SEI 58.3 ↔ pristine 61.8 eV |
| O K | π*(C=O) 532–535 eV | 어깨가 그 구간에 있다 |
| S | *"a small amount of sulfur, although it was noisy overall"* | SEI 만 ≈181 eV 에서 계단 — 잡음 폭도 거기서 약 1/5 로 바뀌어 이어 붙인 자리로 보인다 `[카드 해석]`.  pristine 은 평평한데 본문은 그 바인더가 *"contained lithium and sulfur"* 라 적는다 |

- 비정질이라는 근거는 회절 고리 (*"broad ring pattern"* p.5230 · Fig. 5 의 O 칸 안 작은 그림) 다.  캡션은 어느 시료인지 적지 않고, 본문에서는 pristine 바인더를 말하는 대목에 나온다.  사이클 뒤 SEI 의 직접 근거로는 애매하다.

### 3-9. 층 두께 `[판독]`

| 그림 | 양극 | SE | 음극 | 방법 |
|---|---|---|---|---|
| Fig. 1b pristine | 69.5 | 39.2 | 73.1 µm | 점선 간격 ÷ 100 µm 막대 (±2 µm) |
| Fig. S2b pristine | 66.7 | 41.3 | 72.6 µm | 밝기 경계 ÷ 500 µm 막대 (±4 µm) |
| Fig. S2c 40 MPa · 10 사이클 | 57.2 | 44.0 | 64.0 µm | 같음 |
| Fig. S2d 무압 · 10 사이클 | 61.7 | 39.9 | 78.0 µm | 같음 |
| Fig. S2 a · b · c · d 의 인쇄된 점선 | 104 · 83 · 68 · 80 | 25 · 30 · 43 · 29 | 67 · 79 · 62 · 78 µm | 점선 간격 ÷ 500 µm 막대 (±2 µm) |

- 본문의 ≈100 / 30 / 100 µm 에 견주면 양극 · 음극은 약 30 % 얇고 SE 는 약 30 % 두껍다.  S2 의 점선은 보이는 층 경계와 어긋나는 곳이 있어 밝기 경계 쪽을 쓴다.  (a) 는 부러뜨린 거친 면이라 밝기 경계를 잴 수 없었다.
- 서로 다른 셀이라 두께 차이를 되돌아옴이나 압축으로 읽지 않는다.

### 3-10. 판독 방법 · 오차

- **Fig. 2 · 6**: 박힌 원 래스터에서 축 눈금을 맞추고 표지 중심을 찾았다.  저항 276 · 85 · 20.6 Ω 이 인쇄값 ≈300 · 100 · 20 과 맞는 수준이다.
- **Fig. 3**: 화소 0.062 µm.  경계를 따라 손으로 선을 긋고, 열렸는지는 §3-3 의 규칙으로 판정했다.  폭은 반높이 폭 (±0.1 µm) 이다.
- **Fig. 4 · S4 · 5**: 색으로 곡선을 뽑아 축 눈금으로 바꿨다 (농도 ±3 at% · 거리 ±0.005 µm · 에너지 ±0.5 eV).
- **어두운 화소 비율로 기공을 재지 않았다.**  틈과 흑연의 밝기가 가까워 값이 문턱에 따라 크게 바뀐다.

---

## 4. ★ 방법 · 논증 — 무엇으로 무엇을 말했나

### 4-1. 시료 준비와 측정 `[본문 p.5228–5229 · S-2]`

| 단계 | 조건 |
|---|---|
| 분해 | 셀 끝에 세라믹 칼로 홈을 내고 부러뜨림.  까닭: *"Since all-solid batteries are easily damaged during disassembly"* (S-2) |
| 단면 | Ar 이온 밀링 6 kV · 40° · 5 rpm · 2 h (Hitachi ArBlade 5000) · Ti 마스크.  시료를 식혔는지는 없음 `[미확인]` |
| SEM | FE-SEM (Hitachi Regulus) 5 kV · 10 µA · EDS 지도 10 kV · 8 min |
| TEM 시편 | FIB (Quanta 3D) 로 두께 100 nm 미만 |
| STEM-EDS | 200 kV · 250 µA · 지도 한 장 7 min (장비는 Titan TM80-300 과 Talos G2 — 어느 쪽인지는 없음) |
| EELS | 300 kV · 250 µA (Gatan GIF Quantum 966) |
| 공기 차단 | 글러브박스 (산소 분압 0.2 ppm 미만) · 장비 사이 전용 이송 키트 |
| EIS | Bio-logic SP240 · 10 mV · 7 MHz–100 mHz.  온도 · 충전 상태는 없음 `[미확인]` |
| 관찰 상태 | SEM 단면은 모두 방전 상태 (SOC 0) |

### 4-2. 저자의 논증을 한 걸음씩

| 걸음 | 저자의 말 | 받치는 자료 | 이 카드의 평가 `[카드 해석]` |
|---|---|---|---|
| ① | 틈은 사이클 전부터 있다 | pristine 단면 (Fig. 3a · 4a) | 튼튼하다.  충방전 탓이 아니다 |
| ② | 틈은 압력을 뺄 때 생겼다 | 틈이 가압 방향과 직각 · 바인더 다리의 방향 = 제하 방향 | 추론이다.  다리는 붙어 있던 면이 벌어진 자국으로 읽는 편이 자연스럽지만, **언제** 인지는 말해 주지 않는다 (§11-1) |
| ③ | 성형압이 높을수록 이 영향이 크다 | 없음 (400 MPa 하나만 시험) | 자료가 없는 주장이다 |
| ④ | 40 MPa 가 틈을 닫는다 | Fig. 3b · c · 4b · c | 크게 닫힌 것은 분명하다.  압력 말고도 사이클 · 온도 · 시간이 달랐다 |
| ⑤ | 바인더가 SEI 로 바뀐다 | Table S1 · Fig. 4 · 5 | S 와 Li 가 들어온 것은 보인다.  "Li₂CO₃ 와 비슷하다" 는 약하다 (§11-6) |
| ⑥ | 압력은 기계적 역할만 한다 | 무압 10 사이클도 조성이 비슷하게 바뀐다 (Fig. 4d) | 조성 변화가 압력과 무관하다는 뜻이다.  닫힌 뒤 무엇이 붙잡는지는 따로 재지 않았다 |
| ⑦ | SEI 가 바인더보다 잘 통한다 | 저항 100 → 20 Ω (5 사이클) | 다른 원인을 뺄 수 없다 (§4-3) |

- ② 의 원문: *"the bridge direction coincided with the unloading direction; thus, it can be inferred that the cracking in the pristine cell is due to back pressure, which occurs when the fabrication pressure is released"* (p.5229).
- ⑥ 의 원문: *"The stack pressure plays only a mechanical role in crack healing under the same electrochemical potential"* (p.5230).

### 4-3. ★ 기계적 닫힘과 SEI 메움을 가르려면 — 시험한 칸과 빈 칸

| 적층압 | 사이클 | 단면 (SEM · TEM) | EIS |
|---|---|---|---|
| 없음 | 0 | 틈 있음 (Fig. 3a · 4a) | ≈300 Ω |
| **40 MPa** | **0** | **빈 칸** | ≈100 Ω |
| 없음 | 1 | SEM 은 틈 있음 (Fig. 3d) · TEM 자리는 구멍 하나 (≈0.7 × 0.5 µm `[판독]`) 빼고 붙어 있음 (Fig. S4) | **빈 칸** |
| 없음 | 10 | 틈 있음 (Fig. 3e · 4d) | **빈 칸** |
| 40 MPa | 1 | SEM 은 크게 줄어듦 (Fig. 3b) · TEM 자리는 닫힘 (Fig. 4b) | **빈 칸** |
| 40 MPa | 5 | **빈 칸** | ≈20 Ω |
| 40 MPa | 10 | 거의 없음 (Fig. 3c · 4c) | **빈 칸** |

- **압력만의 몫**을 보여 주는 것은 사이클 전 저항 300 → 100 Ω 하나다.  이것은 "다시 닿았다" 의 근거이지 "붙었다" 의 근거는 아니다.  같은 셀을 눌러 다시 쟀는지, 다른 셀인지도 분명하지 않다 (*"the three ASSB cells"* p.5231 ↔ *"the pristine cell with and without pressure"* p.5228) `[미확인]`.
- **붙었다** 의 근거는 40 MPa 를 풀고 부러뜨린 뒤에도, 흑연이 줄어든 방전 상태에서도 경계가 대부분 닫혀 있다는 것이다.  다만 이 셀들은 모두 사이클을 했다.
- **SEI 의 몫** (100 → 20 Ω) 은 가를 수 없다.  70 °C 에서 40 MPa 를 ≈100 시간 (5 사이클 × 명목 20 h `[카드 산술]`) 받은 접촉 개선, 충전 상태의 차이, 양극 경계의 변화가 섞여 있다.
- 필요한 대조는 둘이다: ⓐ 40 MPa 만 걸고 사이클하지 않은 셀의 단면 ⓑ 같은 온도 · 압력 · 시간을 두되 충방전하지 않은 셀의 EIS.

### 4-4. ★ DEM 한계 · 소성 · 차원 · 탈압 (CURATOR 네 항목)

- **(i) DEM 한계 진술: 말 없음.**  계산이 없고 DEM 을 언급하지 않는다.
- **(ii) 소성 · 큰 변형을 계산에 넣는 어려움: 말 없음.**  재료의 무름은 두 번 나온다 — 황화물의 *"mechanical flexibility"* (p.5227) 와 *"materials with high elasticity, such as carbon (2.3−15.3 GPa)"* (p.5229).
- **(iii) 차원: 2D 단면뿐이다.**  3D 영상이 없고 2D → 3D 에 대한 말도 없다.
- **(iv) 탈압: 이 논문의 주제다.**  단 뺀 뒤의 단면만 있다.  두께 회복 · 뺀 뒤 지난 시간 · 빼는 속도 · 다른 성형압은 없다.

### 4-5. 용어 풀이

- **성형압 (fabrication pressure)** — 셀을 만들 때 한 번 주는 압력.  **적층압 (stack pressure)** — 셀을 돌리는 동안 계속 거는 압력.
- **back pressure** — 원문은 정의하지 않는다.  문맥으로는 성형압을 뺄 때 눌려 있던 재료가 되돌아오며 미는 힘이다 `[카드 해석]`.  값은 없다.
- **NBR** — 나이트릴 부타다이엔 고무.  황화물 슬러리 공정에서 흔히 쓰는 무른 바인더.
- **SEI** — 음극과 전해질 사이에 생기는 분해 생성물 층.
- **분극 저항** — 원문이 임피던스의 고주파 절편 뒤, 저주파 꼬리 앞까지의 크기에 붙인 이름.  전극 안 이온 길 저항과 계면 저항이 섞인다.
- **EELS** — 투과 전자가 잃은 에너지로 원소와 결합을 보는 분광.  문턱 (edge) 이 시작하는 에너지로 결합 상태를 읽는다.
- **이온 밀링** — Ar 이온 빔으로 단면을 깎아 매끈하게 하는 준비.

---

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 | (a) 가압 · 셀 시험 장치 모식도 (b) pristine 전셀 단면 저배율 SEM (100 µm 막대) | 층 두께 판독 (§3-9).  NCM711 양극도 같은 이력을 겪었지만 확대 그림은 없다 |
| Fig. 2 | 용량 – 사이클 (40 MPa ↔ 무압 · 10 사이클) | 첫 사이클 손실 13 % ↔ 39 % `[판독]` |
| Fig. 3 | ★ 압력 이력 모식도 + 음극 단면 SEM 다섯 상태 | ★ 단계 6 · R4 의 정성 대조 · 틈 길이와 방향의 기준 그림 |
| Fig. 3a–e (패널) | pristine · 40 MPa 1 · 10 사이클 · 무압 1 · 10 사이클 | 틈을 세는 연습 자료 (`digitized.csv`) |
| Fig. 4 | ★ STEM · EDS 지도 (C · O · S) · 선 분석 네 상태 | 바인더 다리와 닫힌 뒤 ≈100 nm 층 — 결합 (bond) 모델의 꼴 |
| Fig. 5 | EELS 지도 · C · Li · S · O 문턱 (pristine ↔ 1 사이클) | 쓰지 않는다 (문턱 방향이 본문과 반대 — §11-6) |
| Fig. 6 | ★ 임피던스 세 셀 + 등가 회로 | 다시 누를 때 분극 저항이 1/3 로 준 사례 (절대값은 옮기지 않음) |
| Fig. S1 | 단면 만드는 법 모식도 (노치 → 파단 → 이온 밀링) | 탈압 단면 실험을 할 때의 함정 |
| Fig. S2 | 저배율 단면 (부러뜨린 뒤 · 밀링 뒤 · 10 사이클 둘) | 시료 준비 균열을 배제한 근거로는 해상도가 모자라고, 양극과 아래 판 사이는 벌어져 있다 (밀링한 pristine 은 거의 닫힘 · §11-2) |
| Fig. S3 | 같은 pristine 자리의 TEM 분석 전 · 후 | 전자빔 손상이 없다는 것만 보인다 |
| Fig. S4 | 무압 1 사이클의 STEM-EDS | Fig. 3d 와 어긋나는 자리 (§11-5) |
| Table S1 | 흑연 · 바인더 · SE 자리 조성 (0 · 1 · 10 사이클 · 적층압 셀) | SE 의 Cl/Br 비 · 조성을 옮길 때 조심 |

- 크롭 파일: 그림 `fig_1–6` · 패널 `fig_3a–e` · `fig_4a–d` · `fig_5_C` · `fig_6a–c` · SI `fig_S1–S4` · `tab_S1` · 근거 문단 `txt_p….png` 17 장.  번호 붙은 식이 없어 식 크롭도 없다.

## 6. Post-processing ★

- **원문이 한 것**: 용량 – 사이클, 자리별 EDS 조성, 선 분석, EELS 문턱 비교, 임피던스 호의 크기 읽기.
- **원문이 안 한 것**: 틈의 폭 · 길이 · 밀도 세기, 기공, 두께 회복, 등가 회로 맞춤값, 면적 정규화, 오차 막대.
- **이 카드가 더한 것**: 틈 길이 밀도 · 자리 · 방향 · 폭, 흑연|SE 경계의 방향 (분모), 용량 40 점, 저항 되살리기, EDS 선의 띠 폭, EELS 문턱 위치, 층 두께 — 모두 `digitized.csv`.

---

## 7. 우리 DEM + MPM 과 비교

우리 값은 이미 공개된 것만 쓴다: 순수 SE 300 MPa 기공 10–13 % (진밀도 1.64 g/cm³) · DEM E_SE 24 → E_eff 1.35 GPa (18 배 연화) · Heckel P_y 138 MPa · MPM E 1.53 GPa · σ_y 0.30 GPa · ν 0.49.

### 7-1. 항목별

| 항목 | 이 논문 | 우리 | 뜻 |
|---|---|---|---|
| 전극 | 흑연 음극 + NBR | NCM + LPSCl 복합 양극 | 절대값을 옮기지 않는다 |
| 압력 경로 | 400 → 0 → 40 MPa | 300 MPa → 0, 적층압 유지 팔 제안 (0 · 5 · 10 · 50 MPa) | **다 뺐다가 다시 누르는** 팔이 우리 쪽에 따로 없다 |
| 틈이 나는 자리 | 대부분 AM 쪽 경계 (AM\|SE · AM\|AM).  SE 끼리는 7–14 % | MPM 은 속도장이 하나라 닿은 면이 붙어 버린다 | AM 쪽을 뗄 규칙이 먼저 필요하다.  SE 끼리를 늘 붙여 두면 작은 몫을 놓친다 |
| 틈의 방향 | 가압 방향과 직각 | z 가 가압 방향 | z 방향 접촉부터 잃는지를 따로 셀 수 있다 |
| 관측 | 2D 단면 한 장씩 | 3D 구조 전체 | 우리 구조를 z 를 품은 단면으로 잘라 같은 방법으로 센다 |
| 시간 | 1 분 미만 가압 · 70 °C 에서 수십 – 수백 시간 | 시간에 기대지 않는 모델 | 크리프나 화학이 도운 몫은 우리 모델에 없다 |

### 7-2. 랩 기준과 나란히

- 이 논문에는 기공도 진밀도도 없다.  랩 표준 (순수 SE 300 MPa 10–13 % · 1.64 g/cm³) 옆에 놓을 숫자가 없다.
- 원문은 400 MPa 성형이 *"ensured dense packing of the composite anode"* (p.5232) 라고만 적는다.

### 7-3. ★ 누가 더 되돌아오나 — 흑연과 NCM 은 사정이 다르다 `[카드 해석]`

| | 흑연 음극 (이 논문) | 우리 NCM 양극 |
|---|---|---|
| 재료 탄성계수로 볼 때 (400 MPa ÷ E `[카드 산술]`) | 탄소 2.6–17 % > SE ≈1.7–1.8 % | SE ≈1.7–1.8 % > NCM ≈0.3 % |
| 가루 펠릿으로 잰 회복 (`miss2026_insitu_…` · 400 MPa 뒤) | 그 카드에 흑연은 없다 | 다이 안 NMC622 7.1 % > SE 2.8 % · **다이 밖 SE 6.5 % > NMC622 1.7 %** (그 카드의 판독) — 순서가 재는 상태에 따라 뒤집힌다 |
| 충전 때 활물질 | 완전 리튬화에서 ≈13 % 부푼다 (`koerver2018_…` 카드) → 틈을 **닫는** 쪽 | NCM811 은 ≈6.5 % 준다 (같은 카드 `[판독]`) → 틈을 **여는** 쪽 |
| 경계의 바인더 | NBR 층이 늘어나 두 면을 잇는다 | 바인더 없는 배합이면 그런 다리가 없다 |

(탄성계수: 탄소 2.3–15.3 GPa `[본문 p.5229]` — 흑연이라고는 적지 않았다 · SE ≈22–24 · NCM 140 GPa 는 우리 문서의 값.  다른 카드의 흑연 값 (둘 다 인용값) 20 (ohashi2021) · 32 GPa (koerver2018) 를 쓰면 1.3–2.0 % 라 SE 와 순서를 가를 수 없다.)

- **NCM 이 얼마나 되돌아오는지는 정해지지 않았다**: 다이 안 값이 맞다면, 점으로 닿은 단단한 입자끼리의 접촉이 눌렸다가 풀린 몫이 크다.  그러나 그 카드는 다이 안 값에 피스톤 틈이 섞였을 수 있어 7.9 % (300 MPa) 를 "위 끝 · 불확실" 로 적는다.  이 논문의 단면은 꺼낸 뒤의 것이라 다이 밖 순서 쪽이 가깝다.  NCM 양극에서는 **NCM 끼리 맞닿은 골격이 얼마나 이어져 있는지**도 함께 봐야 한다.
- **틈이 나는 꼴**: 이웃한 기둥끼리 되돌아오는 양이 다를 때 벌어진다고 보는 편이 자연스럽다.  흑연끼리 맞닿은 기둥이 더 늘어나면 그 사이에 낀 SE 는 위아래 흑연에서 떨어진다.  다만 흑연끼리 맞닿은 면도 벌어져 있어 (§3-3) 이 설명 하나로 끝나지는 않는다.
- NCM 골격이 이어진 배합이면 같은 꼴이, SE 가 이어진 배합이면 SE 기둥이 늘어나 NCM 의 위아래 면이 떨어지는 꼴이 예상된다.  둘 다 누운 틈이다.  **이것은 가설이며 이 논문이 보인 것이 아니다.**  활물질 분율을 바꿔 가며 어느 쪽 접촉이 열리는지 보면 가를 수 있다.
- **40 MPa 치유는 양극에 그대로 옮기지 않는다.**  흑연은 충전하며 부풀어 닫힘을 돕지만 NCM 은 충전하며 줄어든다.  `koerver2017_…` 카드의 NCM811 은 첫 충전 뒤 입자 둘레에 틈이 남았다.
- **우리 MPM 과의 관계**: 비교 문서에는 *"집합체 되돌아옴의 주역이 접촉 열림이면 단일 속도장 MPM 은 제하를 원리적으로 과소평가한다"* 는 가설이 있다 ([Nguyen17] 칸).  이 논문은 황화물 복합체에서 접촉이 실제로 열린 단면을 보여 준다.  그 열림이 되돌아옴의 몇 할인지는 재지 않았다.

### 7-4. 이웃 카드의 되돌아온 양과 나란히

이 논문에는 되돌아온 양이 없다.  비슷한 재료의 크기를 알려면 아래를 본다.

| 카드 | 재료 · 상태 | 되돌아온 양 |
|---|---|---|
| `miss2026_insitu_…` | SE 펠릿 (µc-Li₅.₅PS₄.₅Cl₁.₅) | 두께: 다이 안 +1.62 % (300 MPa) · +2.76 % (400) · 다이 밖 +6.5 % (400 뒤 · 그 카드의 판독) |
| 같은 카드 | 다결정 NMC622 펠릿 | 두께: 다이 안 +7.90 % (300 MPa · "위 끝 · 불확실") · +7.09 % (400) · 다이 밖 +1.7 % (400 뒤 · 그 카드의 판독) |
| `lee2025_heckel_…` | 순수 LPSCl 펠릿 · ≈900 MPa → 0 · 다이 안 | 높이의 ≈4.7 % |
| `heck2026_…` | β-Li₃PS₄ + 고무 바인더 (HNBR) 3 / 4.3 wt% 시트 · ≈640 MPa · Ø1 mm 펀치 | 6.7–9.2 % / 7.9–10.4 % |
| `kollenda2024_…` | 액체 LIB 흑연 음극 · 압연 뒤 28 일 보관 | 코팅 두께의 3.3–4.6 % |
| 이 논문 | 흑연 + SE + NBR · 400 MPa → 0 · 다이 밖 | **값 없음** |

- `heck2026_…` 에서는 바인더가 많을수록 더 되튀었다.  1.5 GPa 를 뺄 때 바인더 없는 β-Li₃PS₄ 분말은 공극이 다시 열린 증거가 없었고, 3 wt% 시트는 상대밀도가 0.91 → 0.80 으로 떨어졌다 (그 카드의 판독 · 산술).  NBR 2.5 wt% 가 든 이 음극도 많이 열리는 쪽일 수 있다 `[카드 해석]`.
- 크기 감각 `[카드 산술]`: 틈 길이 밀도 0.19 µm⁻¹ × 방향 평균 ⟨cos²θ⟩ 0.76 × 평균 폭 0.28 µm ≈ 가압 방향으로 4 % 벌어짐 (규칙과 폭의 오차로 2–6 %).  모든 틈이 뺄 때 열렸고 그림 한 장이 전체를 대표한다는 가정이라 **논문에 인용하지 않는다**.

### 7-5. 어느 반쪽을 가졌나

눌렀다 뺀 뒤와 다시 누른 뒤의 단면과 저항, 곧 우리 탈압 계산 결과 옆에 놓을 **정성 그림**만 가졌다.  모델에 넣을 **입력값은 하나도 주지 않는다** (없는 것은 §0-2 와 [미확인] 목록).

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

(이름의 뜻은 정독 지시서 3 절.)

| 자리 | 주는 것 | 못 주는 것 |
|---|---|---|
| **단계 0** (기공 연산자 · 판정 기준) | 기공률 말고 **틈** 을 따로 세는 관측량의 본보기: 면적당 길이 · 방향 몫 · 어느 경계인가 | 기공 연산자 · 진밀도 |
| **단계 1** | 없음 | — |
| **단계 2 · 3** (2D MPM 단위 시험 · 접촉 표현 비교) | 2D 로 풀어 볼 문제 하나: 입자와 SE 를 눌렀다 떼면 누운 경계가 먼저 열리는가 | 기준값 |
| **단계 4** (3D 순수 SE) | 없음 | SE 만의 펠릿 자료 |
| **단계 5** (3D 복합 압밀) | 없음 | 압력별 기공 |
| **단계 6** (탈압) | ★ 400 → 0 → 40 MPa 세 상태의 단면과 저항.  **다시 누르는 팔**의 실험 짝 | 되돌아온 양 · 순간 성분과 지연 성분의 구분 |
| **단계 7** (형상 · 피복 · 수송) | 다시 누르면 고주파 절편은 그대로이고 그 뒤 저항이 1/3 로 준다 (§3-5) — 접촉을 되찾은 효과가 분리막 층이 아닌 곳에서 난다 `[카드 해석]` | 이온 길과 계면의 몫 · 면적으로 나눈 저항 · 피복률 |
| **후보 D0** (지금 DEM) | 없음 | DEM 한계 문장 |
| **후보 A′-0** (AM 자리에만 접촉 규칙) | ★ 실험 쪽 근거: pristine 틈의 86 % 가 AM 쪽 경계다 (AM\|AM 15 % 포함).  SE 끼리 벌어진 7–14 % 는 이 부품으로 내지 못한다 | 붙음 세기 |
| **후보 A** (AM 강체 · SE 한 속도장) | 주의: AM 과 SE 가 한 속도장에서 함께 움직이면 이 틈은 나올 수 없다 `[카드 해석]` | — |
| **후보 A′** (입자별 속도장) | SE 끼리까지 떼어 놓을 까닭은 pristine 에서는 약하다 (7–14 %).  1 사이클 두 셀에서는 SE 끼리도 22–39 % 다 | — |
| **후보 B · C · C′ · M0** | 없음 | 접촉 법칙 · 항복 · 압밀 곡선 |
| **U3** (단단한 구를 눌렀다 떼기) | 분리가 어느 면에서 시작하는지 견줄 그림.  단 여기서는 사이에 고무 층이 있다 | 힘 – 변위 |
| **U4** (판 분리) | 원문은 세 층끼리 붙어 있다고 적지만 (S-2), Fig. S2 에서 양극과 그 아래 판은 벌어져 있다 (밀링한 pristine 은 거의 닫힘 · §11-2).  어디가 먼저 떨어지는지는 말할 수 없다 | 숫자 |
| **U0 · U1 · U2 · U5 · U6** | 없음 | — |
| **R2** (미끄럼 · 분리) | ★ 분리가 AM 쪽 경계에 몰리고, 가압 방향으로 벌어진다 | 미끄럼 |
| **R3** (SE 입자 경계 기억) | 400 MPa 로 누른 뒤에도 SE 조각의 경계가 보이는 그림이 있다 (Fig. 3b · d) `[판독]`.  원문 말 없음 | 경계의 세기 |
| **R4** (탈압 · 되돌아옴) | 단계 6 과 같다 | — |
| **R7** (AM 파괴) | 원문 말 없음.  흑연 안의 옆 실금은 다섯 그림 모두에 보인다 `[판독]` | NCM |
| **R1 · R5 · R6** | 없음 | — |
| **결과 전 대조 항목** | "300 → 0 에서 AM\|SE · AM\|AM 의 z 쪽 접촉부터 잃고, 적층압을 다시 걸면 대부분 돌아온다" 는 **방향** 만 | 크기 |

## 9. 적용 인사이트 (내 연구에 어떻게)

1. **'멈춤' 팔과 '다시 누름' 팔을 나눈다** (단계 6).  300 MPa 에서 적층압까지만 내리는 경로와, 0 까지 뺐다가 다시 거는 경로는 접촉 이력이 다르다.  이 논문처럼 성형 뒤에 다시 눌러 돌리는 셀은 뒤쪽이다.  적층압 값은 같게 두고 두 경로의 AM\|SE · AM\|AM 접촉 수를 견준다.
2. **AM\|SE · AM\|AM · SE 끼리의 붙음을 따로 둔다** (A′-0 · R2).  pristine 의 틈은 86 % 가 흑연 경계였지만, 1 사이클 두 셀에서는 SE 끼리가 22–39 % 다 (§3-3).  규칙을 하나로 묶으면 이 차이를 잃는다.  AM\|AM 은 양극에서 전자가 지나는 길이라 따로 센다.
3. **틈은 부피와 접촉 상태를 함께 센다** (단계 0 · 6).  틈은 가늘어서 (여기서는 0.1–0.7 µm) 계산 격자보다 좁을 수 있고, 부피로만 세면 빠지거나 번진다.  '닿음 / 떨어짐' 과 방향별 접촉 수를 기공률 옆에 적는다.
4. **방향은 경계의 방향으로 나눠서 읽는다.**  흑연\|SE 틈이 눕는 몫 0.79 는 경계 자체가 눕는 몫 ≈0.6 과 견줘야 뜻이 있다.  우리 접촉 방향 통계에도 같은 분모를 둔다.
5. **해 볼 만한 실험 하나**: NCM + LPSCl 펠릿을 300 MPa 로 눌렀다 뺀 뒤, 낮은 압력과 적층압 두 상태에서 **사이클 없이** EIS 와 단면을 본다.  이 논문의 빈 칸 (압력만 준 셀 · §4-3) 을 채우고 우리 계산과 바로 견줄 수 있다.  자른 단면은 다시 뺀 뒤의 모습이므로, 누른 채를 보려면 X선 CT 같은 방법이 필요하다.  EIS 는 전송선 모형으로 이온 길과 계면 저항을 나눠 읽는다.  단 플런저 접촉이 섞이지 않게 눌러 붙인 전극을 쓴다 — `doux2020_pressure_effects_…` 카드에서 2 MPa 의 겉보기 전도도가 Ti 0.22 ↔ 탄소 1.72 mS/cm 로 갈렸다 `[판독]`.
6. **바인더 결합 모델 (흐름 밖)**: 닫힌 층이 ≈100 nm 인데 벌어진 틈에서는 실이 0.2–0.6 µm 를 잇고, 몇 가닥은 한쪽 끝이 떨어져 있다 (Fig. 4a) `[판독]`.  고무 바인더를 조금만 늘어나도 끊기는 결합으로 두면 이 다리를 못 낸다 `[카드 해석]`.

---

## 10. 인용 가능 문장 (deck / paper 용)

- "Lee et al. pressed a graphite–Li₆PS₅(Cl,Br)–NBR composite anode at 400 MPa and found cracks in the pristine cell, mostly at the lateral graphite–electrolyte interfaces perpendicular to the pressing direction; they attribute them to the back pressure generated when the fabrication pressure is released (ACS Appl. Energy Mater. 2022, 5, 5227)."
- "After 1 and 10 cycles at 70 °C under a stack pressure of 40 MPa, 'only small pores remained in the composite anode layer' (p. 5229), whereas cracks persisted in cells cycled without external stack pressure."
- "Before cycling, the polarization resistance of the full cell was approximately 300 Ω without pressure and 100 Ω under stack pressure (electrode area not reported)."
- "Because the binder composition changed with and without pressure, the authors conclude that stack pressure 'plays only a mechanical role in crack healing' (p. 5230)."
- ⛔ **쓰면 안 되는 문장**
  - "탈압이 균열을 만든다는 것이 입증됐다" — 추론이다 (§11-1).
  - "40 MPa 면 접촉이 회복된다" — 흑연 · NBR · 70 °C · 사이클과 함께인 결과다.
  - "되돌아옴이 몇 % 다" — 원문에 없다.
  - "SEI 가 균열을 메운다" — 조성은 압력이 없어도 바뀌었고, 무압 셀의 틈은 남았다.
  - "무압이면 균열이 자란다" — 실린 단면으로는 확인되지 않는다 (§11-5).

---

## 11. ★ 원문 문제

### (가) 결론이 바뀜 — 결론을 약하게 읽어야 하는 것

1. **틈이 "압력을 뺄 때" 생겼다는 직접 증거가 없다.**
   - 누른 채 찍은 영상이나 두께 – 압력 자료가 없고 성형압도 400 MPa 하나다.
   - 본문은 *"It is believed"* · *"it can be inferred"* 로 적지만 (p.5229), 초록 (*"were generated when a fabrication pressure of 400 MPa was released"* p.5227) 과 결론 (*"caused lateral cracks"* p.5232) 은 단정한다.
   - 저자 쪽 근거도 있다: 두 면을 잇는 바인더 실은 **붙어 있던 면이 벌어졌다**고 읽는 편이 자연스럽다 `[카드 해석]`.  다만 음극은 슬러리를 발라 만든 것이라 (p.5228 · 말림 조건은 안 적힘), 말릴 때 생긴 다리가 덜 닫힌 빈틈에 남았을 가능성은 배제하지 못한다 (누르기 전 단면 없음).
2. **시료 준비가 틈을 벌렸을 가능성이 남는다.**
   - Fig. S2 캡션은 *"there are microstructurally no cracks by sample preparation"* 이라 하지만, 박힌 그림의 화소가 ≈1.8 µm 라 0.1–0.7 µm 틈은 보이지 않는다 `[판독]`.
   - 같은 그림에서 양극과 그 아래 판 (원문 표시 없음 · 집전체로 보임) 사이가 벌어져 있다: 부러뜨린 직후의 pristine (a) ≈29 µm · 밀링한 pristine (b) 거의 닫힘 · 10 사이클 두 셀 ≈7 µm `[판독]`.  원문은 이 틈을 말하지 않는다.  같은 pristine 인데 (a) 와 (b) 가 다르므로 (같은 시편인지는 안 적혔다), **준비 과정이나 시편에 따라 약한 계면이 µm 단위로 벌어질 수 있다** `[카드 해석]`.
   - Fig. S3 은 같은 시편을 TEM 분석 **전 · 후** 로 견줬을 뿐, 자르기 전 · 후가 아니다.
   - 저자도 분해 때 응력이 걸린다고 적는다: *"the mechanical stress that occurs when disassembling the cells"* (p.5230).
   - 가장 좋은 대조는 **같은 준비를 거친 40 MPa 셀에 틈이 훨씬 적다**는 것이다.  다만 그 셀은 경계가 SEI 로 굳었을 수 있어, 약한 pristine 경계만 분해 때 벌어졌다는 설명을 막지 못한다 `[카드 해석]`.
3. **치유를 압력 · 온도 · 시간 · 충방전으로 나눌 수 없다.**  40 MPa 만 준 셀의 단면과 무압 사이클 셀의 EIS 가 없다 (§4-3).  저항 100 → 20 Ω 을 *"strongly support the assumption that the SEI is relatively more conductive than a pure binder"* (p.5231) 로 읽는 것은 자료보다 세다.
   - 초록 (*"mechanical and chemical crack healing"* p.5227) 과 결론 (*"facilitating the electrochemical formation of the SEI layer"* p.5233) 은 적층압에 화학 쪽 몫까지 주지만, 본문은 *"only a mechanical role"* 이라 적는다 (p.5230).  이 카드는 본문을 따른다.
4. **용량 소실을 음극 균열로 돌리지만 양극은 보지 않았다.**
   - 원문: *"a complete capacity loss because crack expansion blocked lithium migration"* (p.5230).
   - 무압 셀은 NCM711 양극도 적층압을 잃었다.  양극 단면 확대 그림이나 전극을 나눈 임피던스가 없어 어느 쪽 탓인지 정할 수 없다 `[카드 해석]`.
5. **"무압에서 균열이 더 심해진다" 는 실린 그림으로 확인되지 않는다** `[판독]`.
   - 틈 길이 밀도는 0.19 → 0.19 → 0.14 µm⁻¹ 로 늘지 않았고, TEM 의 가장 넓은 틈은 0.61 → 0.28 µm 로 오히려 좁다.  조건마다 그림 한 장이라 줄었다고도 말할 수 없다.
   - Fig. S4 캡션은 무압 1 사이클 시편이 40 MPa 1 사이클 시편과 *"no significant difference … in the microstructure"* 라 적는다 (S-5).  본문의 *"the severity of cracking increased"* (Fig. 3d,e · p.5229) 와 나란히 놓기 어렵다.
6. **"SEI 가 Li₂CO₃ 와 비슷하고, 강하고, 잘 통한다" 는 근거가 약하다.**
   - 비슷함: 견준 참조 스펙트럼이 그림에 없다 (*"Compared with the EELS data of the reference materials"* p.5231 이라며 [54] 와 Fig. 5 를 부르지만 Fig. 5 에는 pristine 과 SEI 뿐).  참고 [54] 는 EELS 가 아니라 연 X선 흡수 논문이다 (*"Revealed by Absorption Spectroscopy"* p.5235).
   - 방향: 본문은 C 문턱이 오른쪽으로 ≈5 eV 옮겼다고 하는데 그림은 왼쪽으로 2–4 eV 다 (§3-8).
   - 조성: C : O 비가 1 : 1.84 → 1 : 0.76 으로 사이클할수록 Li₂CO₃ (1 : 3) 에서 멀어진다 `[카드 산술]`.
   - 산소: pristine 바인더가 이미 O 52 at% 다.  저자는 바인더가 *"mainly composed of C and O in their native states"* 라 적지만 (p.5230), 이름대로의 NBR 에는 산소가 없다 `[카드 해석]`.  그렇다면 이 산소는 바인더 고유의 것이 아니고, 사이클 뒤의 산소도 SEI 의 증거로 바로 쓸 수 없다.
   - 강함 · 잘 통함: 분해 뒤에도 붙어 있었다는 것과 위 3 의 저항뿐이다.  강도와 전도도를 재지 않았다.

### (나) 값을 옮길 때 조심할 것

7. **첫 사이클 손실**: 본문 ∼7 % · ∼42 % ↔ 그림 13 % · 39 %.  충전 → 방전으로도 1 → 2 사이클로도 본문 값이 나오지 않는다.  두 셀의 첫 방전을 같은 기준 ≈195 mAh/g 으로 나누면 8 % · 41 % 로 가까워진다 `[카드 산술]`.  본문에 기준이 없다.
8. **Table S1**
   - 적층압 셀만의 값인데 본문은 *"formed with and without the stack pressure"* 의 조성으로 부른다 (p.5230).  무압 셀은 Fig. 4d · S4 의 선 분석뿐이다.
   - pristine 바인더 열의 합이 **92.4 at%** 다 `[카드 산술]`.  표에 없는 원소 (예: NBR 의 질소) 이거나 오타일 수 있다.
   - 표는 사이클할수록 C 가 늘고 O 가 주는데, Fig. 4 의 선 분석은 반대로 읽힌다 (§3-7).  잰 자리와 점 수가 없어 자리 차이와 변화를 가를 수 없다.
   - *"The binder in the 1-cycle ASSB was nearly similar to that in the pristine"* (p.5230) 라지만 C 는 28 → 42 at% 다.
   - S 는 1 사이클에 오히려 준다 (7.46 → 6.45).  본문이 1 사이클 EELS 와 함께 말하는 *"∼10 atom % S"* (p.5231) 는 10 사이클 한 칸 (9.94) 의 값이다.
9. **층 두께**: 본문 ≈100 / 30 / 100 µm ↔ 그림 70 / 39 / 73 µm `[판독]`.  Fig. S2 에 인쇄된 점선으로 재면 SE 는 25–43 µm 다 (§3-9).
10. **저항**: 전극 면적 · 온도 · 충전 상태가 없다.  '분극 저항' 에는 전극 안 이온 길 저항이 섞일 수 있다 (§3-5).  Ω 을 다른 논문과 견주지 않는다.
11. **"long-term cyclability"** (초록 · 결론) 의 자료는 10 사이클이다.  30 사이클까지 했다고 적었지만 싣지 않았다.
12. **조성**: 도전재를 넣었다고 적었지만 양이 없다 (p.5228).

### (다) 오타 수준

- Fig. 2 캡션 (*"open and close circles indicate the charging and discharging"*) 과 범례 (채움 = 충전) 가 반대다.
- SE 표기가 네 가지다: Li₆PS₅(Cl,Br) · Li₆PS₅ClBr · Li₆PS₅Cl (p.5228 서론 끝) · Li₆SP₅ClBr (Fig. 1 캡션).  Li₆PS₅ClBr 은 전하가 맞지 않는다 `[카드 산술: 6 + 5 − 10 − 2 = −1]`.
- EELS 대상을 본문은 *"pristine and 10-cycle"* 이라 적었는데 (p.5230) Fig. 5 는 1 사이클이다.
- 황의 K 문턱이라 적었지만 Fig. 5 의 황 축은 155–240 eV 로 L 문턱 자리다.
- 결론의 *"ASSB failure in the initial cycle"* (p.5233) ↔ 본문의 일곱 사이클.
- Fig. S3 캡션의 문장이 *"which show."* 에서 끊긴다.
- 참고문헌 [17] = [19] · [18] = [21] 로 겹친다.

### (라) 인용한 논문을 옮긴 말 — 우리 카드와 다른 곳

- *"Doux et al. obtained an efficiency of 80% after 229 cycles"* (p.5229, 참고 [50]) ↔ `doux2020_stack_pressure_assb` 카드: 용량 유지 80.9 % 는 **100 사이클** 값이고, 229 사이클은 평균 쿨롱 효율 98.86 % 의 구간이다.
- *"a higher stack pressure can also accelerate the chemical decomposition of the SE"* (p.5228, 참고 [50]) ↔ 같은 카드에는 높은 압력의 해로움이 Li 금속 크리프에 의한 **단락**으로 적혀 있다.  원문 PDF 를 다시 보지 않아 확정하지 않는다 `[미확인]`.

---

## 12. 주의 / 한계 (over-claim 방지)

**(A) 저자가 스스로 밝힌 것**
- 틈의 원인은 추정 (§11-1) · SEI 의 전도는 *"assumption"* (p.5231) · S 스펙트럼은 *"noisy overall"* (p.5230) · pristine 두 셀의 호가 하나인지 둘인지 분명하지 않음 (p.5231) · 다른 곳에 적용하는 길은 *"tentative"* (p.5232–5233).

**(B) 이 카드가 덧붙이는 것**
- 틈 길이 밀도는 조건마다 그림 한 장의 값이고 세는 규칙에 따라 움직인다 (§3-3).  "40 MPa 에서 크게 줄었다" 까지만 쓰고, 1 ↔ 10 사이클의 차이와 무압 0.19 ↔ 0.19 ↔ 0.14 는 해석하지 않는다.
- SEM 단면의 틈 폭에는 이온 밀링이 모서리를 깎은 몫이 들어 있을 수 있다.
- 셀 셋의 평균이라 적혔지만 산포가 없어, 저항과 용량 차이의 불확실성을 매길 수 없다.
- 음극 결과다.  양극으로 옮길 때는 §7-3 을 먼저 본다.

---

## 13. 더 볼 참고문헌 (서지는 원문 목록 그대로 · 카드 유무는 2026-12-24 `papers/` 확인)

| 원문 번호 | 서지 | 왜 | 카드 |
|---|---|---|---|
| [49] | Kuratani, K.; Sakuda, A.; Takeuchi, T.; Kobayashi, H. Elucidation of Capacity Degradation for Graphite in Sulfide-Based All-Solid-State Lithium Batteries: A Void Formation Mechanism. *ACS Appl. Energy Mater.* 2020, 3, 5472−5478. | 같은 계열 (흑연 + 황화물) 에서 **성형압을 바꿔** 공극과 용량을 본 앞선 논문 (p.5228) — 이 논문에 없는 압력 축 | 없음 |
| [48] | Wu, X.; El Kazzi, M.; Villevieille, C. Surface and Morphological Investigation of the Electrode/Electrolyte Properties in an All-Solid-State Battery Using a Li2S-P2S5 Solid Electrolyte. *J. Electroceram.* 2017, 38, 207−214. | 사이클 중 압력이 필요하다는 근거로 든 단면 · 표면 연구 (p.5228) | 없음 |
| [39] | Zhang, W.; Schröder, D.; Arlt, T.; et al. (Electro)chemical Expansion During Cycling: Monitoring the Pressure Changes in Operating Solid-State Lithium Batteries. *J. Mater. Chem. A.* 2017, 5, 9929−9936. | 운전 중 셀 압력의 시계열 — 이 논문의 개념도에 없는 실제 센서 값 | 없음 (찾아볼 목록에 이미 있음) |
| [41] | Koerver, R.; Zhang, W.; de Biasi, L.; et al. *Energy Environ. Sci.* 2018, 11, 2142−2158. | 전극 재료별 부피 변화 | 있음 (`koerver2018_…`) |
| [47] | Doux, J-M.; Yang, Y.; Tan, D. H. S.; et al. *J. Mater. Chem. A* 2020, 8, 5049−5055. | 성형압 ↔ 적층압 구분의 근거 | 있음 (`doux2020_pressure_effects_…`) |
| [50] | Doux, J.-M.; Nguyen, H.; Tan, D. H. S.; et al. *Adv. Energy Mater.* 2020, 10, No. 1903253. | 적층압과 셀 수명 | 있음 (`doux2020_stack_pressure_assb`) |
| [51] | Nam, Y. J.; Oh, D. Y.; Jung, S. H.; Jung, Y. S. *J. Power Sources* 2018, 375, 93−101. | 같은 NBR · 자일렌 슬러리 공정의 출처 | 있음 (`nam2018_…`) |

## [미확인] 목록

- 누른 채의 두께 · 기공 · 단면.  뺀 뒤의 기공 · 밀도 · 진밀도.
- 양극 + SE 층을 먼저 누를 때의 압력.  400 MPa 를 빼는 속도.  빼고 나서 관찰 또는 재가압까지의 시간.
- 40 MPa 를 유지한 방식 (일정한 힘 · 고정 간격) 과 실제 압력 기록.
- 적층압 셀이 코인셀인지, Fig. 1a 의 장치에 그대로 든 펠릿인지.
- 무압 셀 (CR2025) 안의 실제 압력.
- 전극 면적 · 면적 용량 · 용량의 기준 질량 · 양극 배합비 · 도전재의 양.
- SE 의 실제 Cl/Br 비 · 전도도 · 입도 분포.  흑연의 형상 · 등급.
- SEM · TEM 에 쓴 셀 수와 자리 수.  Table S1 의 점 수와 오차.
- EIS 의 온도 · 충전 상태 · 맞춤값.  "pressurized" 가 측정 중 압력인지.  사이클 전 무압 ↔ 40 MPa 가 같은 셀인지 다른 셀인지.
- 이온 밀링 때 시료 냉각 여부.
- 11–30 사이클 자료.

## 원문 대조 기록 (2026-12-24)

- 본문 9 쪽과 SI 7 쪽을 글자층과 쪽 그림으로 모두 읽었다.  Table S1 은 그림으로만 들어 있어 눈으로 옮기고 열 합으로 확인했다 (pristine 바인더 열만 92.4 로 100 에 못 미친다).
- 크롭 41 장을 모두 열어 보았다.  도구가 `tab_S1` 자리에 표가 아닌 연락처를 잘라 둔 것을 표로 바꿨고, 빠져 있던 Fig. S1 을 넣었다.
- 원문 문제의 항목마다 해당 문장 · 그림 · 캡션을 다시 열어 확인했다.  EELS 의 이동 방향은 캡션의 색 설명 (검정 = pristine · 빨강 = SEI) 과 곡선을 함께 보고 판정했다.
- 판독으로 인쇄값을 되살린 것: 저항 276 · 85 · 20.6 Ω ↔ ≈300 · 100 · 20 / 산소 띠 0.115–0.159 µm ↔ ≈100 nm.  되살리지 못한 것: 첫 사이클 손실 7 % · 42 % (기준이 없다 · §11-7).
- 목록이 적은 서지와 원문이 같다.
- `kim2024_digital_twin_acsenergyletters` 카드의 글에는 이 논문을 인용한 흔적이 없다.  그 논문의 참고문헌 목록 전체는 카드에 없어 확정하지 않는다 `[미확인]`.

## 🔗 관련 카드

- **되돌아옴 · 탈압**: [`miss2026_insitu_conductivity_porosity_pressure_compaction`](miss2026_insitu_conductivity_porosity_pressure_compaction.md) · [`lee2025_heckel_argyrodite_powder_densification_nanoindentation`](lee2025_heckel_argyrodite_powder_densification_nanoindentation.md) (공저자 J.-P. Ahn) · [`heck2026_densification_sulfide_se_binder_scalable`](heck2026_densification_sulfide_se_binder_scalable.md) · [`kollenda2024_time_sensitivity_calendered_electrode_springback_storage`](kollenda2024_time_sensitivity_calendered_electrode_springback_storage.md) · `kutsch2026_springback_predensified_sulfide_se_binder_sheets_operation_pressure` (같은 묶음 · N-262)
- **적층압 · 접촉**: [`doux2020_pressure_effects_sulfide_se_jmca`](doux2020_pressure_effects_sulfide_se_jmca.md) · [`doux2020_stack_pressure_assb`](doux2020_stack_pressure_assb.md) · [`cronau2021_stack_pressure_ionic_conductivity`](cronau2021_stack_pressure_ionic_conductivity.md)
- **AM\|SE 접촉 손실 (양극)**: [`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`](koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate.md) (참고 [35]) · [`koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md) · [`lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model`](lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model.md)
- **SE 의 파괴**: [`song2025_porous_argyrodite_modulus_fracture_toughness`](song2025_porous_argyrodite_modulus_fracture_toughness.md) · [`sakuda2013_sulfide_mechanical_property`](sakuda2013_sulfide_mechanical_property.md) (참고 [43])
- **NBR 슬러리 · 바인더**: [`nam2018_dry_vs_slurry_mixed_electrode_binder_coverage_premixing_pouch`](nam2018_dry_vs_slurry_mixed_electrode_binder_coverage_premixing_pouch.md) (참고 [51])
- **접촉이 열리는 탈압을 풀 방법**: [`nguyen2017_mpm_bpm_deformable_particle_compaction`](nguyen2017_mpm_bpm_deformable_particle_compaction.md) · [`bardenhagen2000_mpm_granular_multibody_frictional_contact`](bardenhagen2000_mpm_granular_multibody_frictional_contact.md)
- **다른 음극**: [`lee2020_silver_carbon_composite_anode_all_solid_state_li_metal`](lee2020_silver_carbon_composite_anode_all_solid_state_li_metal.md) · [`wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode`](wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode.md)
- **같은 분석 그룹 (Ahn)**: [`oh2026_bimodal_composite_cathode`](oh2026_bimodal_composite_cathode.md)

## 🗨️ Q&A 로그

**Q1. 압력을 빼서 균열이 생겼다는 직접 증거가 있나?**
없다.  뺀 뒤 단면에서 틈의 방향과 바인더 실의 방향으로 이끌어 낸 추론이다.  벌어진 때가 압력을 뺄 때인지, 셀을 분해할 때인지는 가르지 못한다 (§11-1 · 2).

**Q2. 우리 NCM + LPSCl 양극에도 같은 틈이 있다고 봐도 되나?**
이 논문으로는 말할 수 없다.  같은 셀의 NCM711 양극도 400 MPa 를 겪었지만 확대 단면을 싣지 않았다.  흑연은 충전 때 부풀지만 NCM 은 줄어들고 SE 보다 훨씬 단단하다.  NCM 양극에서 어느 쪽이 더 되돌아오는지는 NCM 골격이 이어져 있는지에 따라 갈릴 수 있다.  누운 틈이 날 수 있다는 것은 가설로만 둔다 (§7-3).

**Q3. 40 MPa 면 접촉이 다 회복된다는 뜻인가?**
아니다.  흑연 · NBR · 70 °C · 1–10 사이클이 함께 있었던 결과다.  압력만의 효과로 볼 수 있는 것은 사이클 전 저항이 약 1/3 로 준 것뿐이고, 다른 압력은 시험하지 않았다 (§4-3).

**Q4. 되돌아옴을 몇 % 로 쓰면 되나?**
이 논문에서는 쓸 숫자가 없다.  SE 와 NMC 펠릿은 `miss2026_insitu_…` 를 쓰되 재는 상태를 함께 적는다 (400 MPa 뒤 다이 안 2.8 % · 7.1 % ↔ 다이 밖 6.5 % · 1.7 %).  바인더가 든 황화물 시트는 `heck2026_…` 를 쓴다 (§7-4).

**Q5. 우리 탈압 계산과 무엇을 견주면 되나?**
방향 세 가지다: ① 뺄 때 잃는 접촉이 AM 쪽 경계에 몰리는가 ② 가압 방향 (z) 쪽 접촉을 먼저 잃는가 ③ 적층압을 다시 걸면 돌아오는가.  크기는 견주지 않는다 (§8).

**Q6. 틈을 닫은 것은 압력인가, SEI 인가?**
닫은 것은 압력 쪽이다.  바인더 조성은 압력이 없어도 바뀌었는데 무압 셀의 틈은 남았다 (SEM 기준 · Fig. S4 의 TEM 한 자리는 예외).  다만 닫힌 뒤 압력을 풀어도 다시 벌어지지 않은 까닭이 SEI 인지, 70 °C 에서 오래 눌려 붙은 것인지는 이 자료로 정해지지 않는다 (§4-3).

**Q7. SE 끼리는 왜 덜 벌어졌나?**
원문은 다루지 않는다.  pristine 단면에서 SE 사이가 벌어진 곳은 맨 아래 한 곳과 조각 속 짧은 실금 둘뿐이다 `[판독]` (§3-3).  400 MPa 에서 무른 황화물끼리 눌려 붙은 면이 바인더가 낀 흑연 경계보다 강하기 때문으로 읽을 수 있다 `[카드 해석]`.

**Q8. 성형압을 300 MPa 로 낮추면 틈이 줄까?**
저자는 성형압이 높을수록 영향이 크다고 적지만 (p.5229) 400 MPa 하나만 시험했다.  성형압을 바꾼 자료는 참고 [49] (Kuratani 2020) 쪽을 봐야 한다.
