<!-- digest 표준 양식 (paper-level STANDALONE) 을 줄인 꼴. ★ = 우리 물음과 바로 닿는 항목.
     이웃 본보기 = schwietert2020_redox_activity_vs_electrochemical_stability.md (같은 물음).
     쪽 표기 = PDF 쪽 p.1–10 (= 인쇄 2418–2427).  SI 는 S-쪽 (= PDF 쪽 · 13 쪽). -->
# 활물질 없이 Li₆PS₅Cl 만의 산화환원을 상태별로 가른 원전 — 카본 블랙 30 wt% 를 섞은 전극을 0–4.2 V 로 돌리면 SE 혼자 약 965 mAh/g 을 내고 되돌아온다 (0 V 끝에 P₂S₅ 가 남고 20 회에 약 1/4 이 준다). 저자는 Li 이온 셀의 창에서는 이 분해가 비가역이라고 적는다 — Tan · … · Banerjee · Meng (ACS Energy Letters 2019)

> **N-335** · 정독 419 · slug `tan2019_li6ps5cl_reversible_electrochemical_redox_carbon_composite` · 이름표 [Tan19Redox] · DOI `10.1021/acsenergylett.9b01693` · type `exp (Li–In 반쪽 셀 · CV · 정전류 · XPS · XRD · Raman · ⁶Li/⁷Li/³¹P MAS NMR · EIS · 자체 DFT 0)` · PDF `75._Elucidating_Reversible_Electrochemical_Redox_…pdf` (본문 10 쪽) + `75._Sup_…pdf` (SI 13 쪽) · digested `2026-12-28` · 듀엣2 · status ✅
> elements: Li, P, S, Cl, C, In, Ni, Co, Mn, O
> methods: CV, 정전류 충방전, XPS, XRD, Raman, NMR, EIS, SEM
>
> **저자**: Darren H. S. Tan · Erik A. Wu · Han Nguyen · Zheng Chen · Maxwell A. T. Marple · Jean-Marie Doux · Xuefeng Wang · Hedi Yang · **Abhik Banerjee\*** · **Ying Shirley Meng\*** (UC San Diego · Marple 은 Lawrence Livermore 국립연구소) — *ACS Energy Lett.* **4**, 2418–2427 (2019) · 접수 2019-08-06 · 승인 · 게재 2019-08-20 · 연구비 LG Chem (BIC) 등 `[본문 p.1 · p.8]`.
> **이웃 카드**: [`banerjee2019_nca_…`](banerjee2019_nca_lpscl_interface_linbo3_coating_decoupled_reactions_dft_aimd.md) (같은 연구실 · SE + 탄소 셀의 방전이 0 · §5-6) · [`banerjee2020_…`](banerjee2020_interfaces_interphases_assb_review.md) (이 논문을 먼저 옮긴 총설) · [`schwietert2020_…`](schwietert2020_redox_activity_vs_electrochemical_stability.md) · [`schwietert2021_…`](schwietert2021_intrinsic_vs_decomposition_window_sse.md) · [`du2022_lmro_…`](du2022_lmro_lpscl_reversible_redox_assb.md) · [`cronk2026_…chemistry`](cronk2026_lis_cathode_interphase_chemistry.md) · 탄소: [`strauss2020_…`](strauss2020_conductive_additive_argyrodite_ssb_cycling.md) · [`walther2020_…`](walther2020_carbon_additive_decomposition_thiophosphate_cathode.md) · [`randau2021_…`](randau2021_carbon_additive_morphology_vgcf_alumina_coated_microwire_composite_cathode.md).
> **표지**: `[본문]` 인쇄된 값 (SI 포함) · `[판독]` 그림의 원 래스터에서 눈금을 맞춰 읽은 값 · `[카드 산술]` · `[카드 해석]` · `[미확인]` 원문에 없음. 그림은 모두 래스터다.
> **이름**: LPSCl = Li₆PS₅Cl · CB = 카본 블랙 · VGCF = 기상 성장 탄소 섬유 · **상태 1–5** = 처음 (OCV) · 4.2 V 충전 · 그 뒤 1.3 V 방전 · 그 뒤 0 V 방전 · OCV 에서 곧바로 0 V 방전 (Fig. 2 · 3).
> **판독 원자료**: `litdb/figures/tan2019_li6ps5cl_reversible_electrochemical_redox_carbon_composite/digitized.csv` (305 행) · 크롭 35 장 — `figures.json`.

---

## 0. 결론 먼저 — 우리 질문에 대한 답

**한 문장**: **활물질 없이 LPSCl 만의 산화 · 환원을 상태별로 가른 원전이다.** 가역성의 첫 보고는 아니다: 저자가 *"recent studies have suggested the reversible nature of this decomposition"* (p.1 · 참고 5 · 6 · 17–19) 라 적고, 그 가운데 목록 74번 (참고 5 · 2017) 은 LPSCl 산화의 *"partial reversibility"* 를 적었다. "가역" 은 전극을 **1.3 V 나 0 V 까지 내릴 때**의 말이다. 저자는 결론에서 *"Li₆PS₅Cl decomposition is irreversible in Li-ion batteries due to the high voltage ranges used"* 라고 적는다 (p.7).

| 우리 질문 | 답 | 자리 |
|---|---|---|
| 가역의 증거는 무엇인가 | 용량 (둘째 충전 956 ≈ 첫 방전 968 mAh/g), 1.3 V 에서 되살아난 PS₄³⁻ 의 XPS, 4.2 V 의 약 6.5 kΩ 에서 139 Ω 으로 돌아온 셀 저항 | p.3 · Fig. 3 · 5 |
| 얼마나 완전한가 | 완전하지 않다. 0 V 에도 P₂S₅ 가 남고 (저자: *"partially irreversible products"*), 0–4.2 V 는 20 회에 993 → 745 mAh/g 로 준다. 1.3–4.2 V 는 278 → 284 로 버틴다 | p.4–5 `[본문]` · Fig. S1 `[판독]` |
| 산물은 무엇인가 | 산화: S · P₂S₅ (저자의 이름) · LiCl. 환원: Li₂S · Li₃P · 환원된 P · LiCl. 중간: "Li₃PS₄" — NMR 의 87 ppm 어깨가 근거이고 결정상은 보지 못했다 | Fig. 3 · 4 · §5-3 |
| 몇 V 에서 산화가 시작하나 | 정의마다 다르다. 저자의 말 2 V · 정전류 곡선이 눕기 시작하는 자리 2.3–2.4 V · 첫 CV 봉우리 2.6 V | p.3 · Fig. 2 · §3-3 |
| Li 이온 셀에서도 되돌아오나 | 아니다 (저자). 산화된 황의 환원 평탄은 2.2–1.3 V 인데 층상 산화물 셀은 거기까지 내려가지 않는다 (이 논문의 NCM811 셀은 2.5 V 에서 멈춤) | p.2 · p.3 · p.7 · Fig. 6d |
| 코팅이 이것을 막나 | 저자: 못 막는다. 코팅은 양극과 SE 의 반응만 줄이고 *"cannot prevent the formation of highly resistive oxidized SSE products"* | p.7 `[본문]` |
| 탄소를 바꾸면 | 30 wt% 셀의 첫 산화가 CB 372 → VGCF 50 mAh/g `[판독]`. NCM811 셀 (탄소 1 wt%) 의 첫 효율은 71.5 → 78.1 % (그림에 인쇄) | Fig. 6 |

⛔ **떼면 안 되는 한정어**
1. **CB 30 wt% 를 볼밀로 섞은 시험 전극**이다. 실제 양극 (1 wt%) 에서 일어나는 양이 아니다.
2. **첫 방전 968 은 첫 충전 354 가 되돌아온 값이 아니다.** 1.3 V 아래의 약 667 mAh/g 은 Li–In 에서 온 Li 가 P 를 새로 환원한 몫이다 (저자의 배정 · §3-1).
3. **임피던스는 셀 전체의 Ω** 이다. 넓이와 적층압이 적혀 있지 않다. 0 V 의 400 Ω 은 산화를 거치지 않은 다른 셀 (상태 5) 의 값이다.
4. 전압 축은 Li/Li⁺ 로 적혀 있으나 대극은 Li–In 이고, 바꾼 값 · Li–In 의 조성은 적혀 있지 않다.
5. 셀 수가 적혀 있지 않다. 곡선은 조건마다 하나다.

**절대값을 옮겨도 되나**: 산물의 종류와 이론 용량 (499 · 798 mAh/g) 은 옮긴다. mAh/g · Ω 은 이 전극 (탄소 30 wt%) 의 값이라 우리 전극으로 옮기지 않는다.

---

## 0-1. ★ 고른 의도 대조

받을 목록 75번의 까닭: *"LPSCl 의 가역 산화 · 환원 원전."*

| 의도의 문장 | 판정 | 원문이 준 것 · 위치 |
|---|---|---|
| LPSCl 의 산화 · 환원 원전 | **채움 (가역성의 첫 보고는 아님)** | 활물질 없이 SE + 탄소만으로 CV · 정전류 · XPS · XRD · Raman · NMR · EIS (p.3–6). 가역성을 앞서 말한 연구를 저자가 든다 (p.1) |
| 가역 | **채움 (창 조건부)** | 0–4.2 V · 1.3–4.2 V 에서 되돌아온다. 불완전함은 저자도 적는다 (p.5 · Fig. S1b 설명문). Li 이온 셀의 창에서는 비가역 (p.7) |
| (가리킨 카드의 물음) 4.2 V 산물 · 상태별 임피던스 | **채움** | Fig. 3 · 5. 저항은 막대가 맞춤값으로 보인다 (§3-4) |

⇒ **의도 대조: 채움 (가역은 0 V 나 1.3 V 까지 내릴 때).**

---

## 0-2. ★ 꼭 뽑을 숫자

**정의부터.** 용량의 분모는 원문이 따로 적지 않는다. *"for the electrolyte itself"* (초록) 이고 이론값 499 와 같은 축에 그려 (Fig. 6c) LPSCl 1 g 당으로 읽는다. 복합체 1 g 당으로 읽으면 LPSCl 당 1002/0.7 = 1431 mAh/g 이 되어 산화 · 환원 이론의 합 1297 을 넘는다 `[카드 산술]`. NCM811 셀의 분모는 적혀 있지 않다 (활물질로 읽힌다). 전압은 원문 표기대로 Li/Li⁺ 기준. 임피던스는 이극 셀 전체의 Ω 이고 넓이로 나누거나 곱하지 않은 값이다. 성형 압력은 만들 때의 값이다.

| 묶음 | 양 | 값 | 표지 · 위치 |
|---|---|---|---|
| **7 양극 계면 · 코팅** | 코팅 조성 · 두께 · 만드는 법 | 없음 (NCM811 에 코팅이 있는지도 안 적힘) | 본문 · SI 확인 |
| | 셀 저항: OCV → 4.2 V → 1.3 V | 45 → "2 자릿수 위" (막대 10^3.8 ≈ 6500) → 139 Ω | p.6 `[본문]` · Fig. 5 `[판독 ±5 %]` |
| | 셀 저항: 곧바로 방전 0 V | 400 Ω | p.6 `[본문]` |
| | 잰 조건 | 30 mV · 1 MHz–0.1 Hz · 상온 · Ti 전극 | S-3 `[본문]` |
| | NCM811 셀 저항 (탄소 1 wt%) | 첫 충전 뒤 호의 양 끝 36 → 356 Ω | Fig. S5b `[판독 ±3]` |
| | SE 의 용량 0–4.2 V | 충전 354 → 방전 968 → 충전 956 → 방전 1002 mAh/g | p.3 `[본문]` |
| | SE 의 용량 1.3–4.2 V | 충전 345 → 방전 307 → 충전 269 → 방전 278 mAh/g | Fig. S1c `[판독 ±1]` |
| | 곧바로 방전 (OCV → 0 V) | 466 mAh/g | Fig. 2c `[판독 ±1]` |
| | 이론 용량 | 산화 499 (5 e⁻) · 환원 798 (8 e⁻) mAh/g | p.4 `[본문]` |
| | NCM811 첫 효율 · 46 회 용량 | CB 71.5 % · 152 → 122 ↔ VGCF 78.1 % · 154 → 149 mAh/g | Fig. 6d `[본문]` · S7 `[판독 ±1.5]` |
| | 율속 | 없음. SE + 탄소 셀은 0.25 mA/cm² 한 가지, NCM811 셀은 전류가 안 적힘 | p.7 |
| | 산물 섞음의 전도도 | 환원 (LiCl + Li₃P + Li₂S) 3.2 × 10⁻⁶ S/cm · 산화 (LiCl + P₂S₅ + S) *"Non-conductive"* | Fig. S6 `[본문]` |
| | 계산 | 없음 (문헌 DFT 를 인용만) | — |
| 1 압력을 뺄 때 | 성형 압력 | 370 MPa. 유지 시간 · 순환 중 압력 · 기공 없음 | S-3 `[본문]` |
| 2 · 3 · 4 · 5 | — | 없음 | — |
| 6 점착 · 가루 | 탄소 비표면적 | CB 80 · VGCF 24 m²/g. LPSCl 입경 없음 | p.7 `[본문]` |

---

## 1. 한 줄 요약

LPSCl 과 탄소만으로 만든 전극을 충방전해, 활물질이 섞이면 보이지 않던 SE 자신의 산화환원을 떼어 보았다. 4.2 V 에서 S 와 P₂S₅ 로 산화되고, 1.3 V 에서 PS₄³⁻ 로 돌아오며, 0 V 에서 Li₂S 와 Li₃P 가 된다. 셀 저항을 크게 올리는 쪽은 산화 산물이므로, 겉넓이가 작은 탄소로 산화를 늦추자고 제안한다.

## 2. 메타

| 항목 | 내용 |
|---|---|
| 묻는 것 (p.1–2) | Li 이온 전고체 셀은 SE 분해가 비가역이라 하고, Li–S 셀은 이론을 넘는 가역 용량을 낸다. 왜 갈리나 |
| 저자의 답 | 도는 전압 범위가 달라서다. Li–S 의 창은 LPSCl 의 산화 · 환원 전위와 겹친다 (Fig. 1b) |
| 문헌 표 (Table S1 · Fig. 1a) | 황화물 SE 를 쓴 Li–S 셀 27 편. **이론을 넘은 것은 3 편** (S 양극 2000 · 1850 > 1672 · Li₂S 양극 1216 > 1166 mAh/g) `[카드 산술 · 표에서 셈]`. 나머지 24 편은 이론 아래라 이 표만으로는 SE 의 몫을 말할 수 없다 |

---

## 3. 핵심 수치 ★

### 3-1. ★ 용량의 셈 — 무엇이 되돌아온 것인가

| 구간 (Fig. 2b) | 용량 mAh/g | 저자의 배정 | 이론에 견준 몫 `[카드 산술]` |
|---|---|---|---|
| 첫 충전 OCV → 4.2 V | 354 `[본문]` | S²⁻ → S | 499 의 71 % |
| 첫 방전 → 1.3 V | 301 `[판독 ±3]` | S → S²⁻ | 첫 충전의 85 % |
| 첫 방전 1.3 → 0 V | 약 667 (968 − 301) | P⁵⁺ → P/P³⁻ | 798 의 84 % |
| 둘째 충전 0 → 4.2 V | 956 `[본문]` | 둘 다 되돌아감 | 첫 방전의 99 % |
| 곧바로 방전 (다른 셀 · Fig. 2c) | 466 `[판독]` | P 의 환원만 | 798 의 58 % |

- 0–4.2 V 한 바퀴의 이론은 499 + 798 = **1297 mAh/g** 이고 둘째 방전 1002 는 그 77 % 다 `[카드 산술]`.
- **초록과 결론의 965 는 본문의 968 과 다르다.** 같은 첫 방전을 가리키는 것으로 읽힌다 (Fig. S1b 의 첫 점은 958 ± 4 `[판독]`). 본문을 따른다.
- 첫 충전은 그림마다 354 (2b) · 345 (S1c) · 372 (6c) · 380 (2d) 다 `[판독 ±1]`. 셀이 넷으로 읽히고 값은 10 % 안에서 모인다.
- **"완전한 반응" 은 용량으로는 이론의 약 7 할이다.** p.4 의 *"complete oxidation"* 은 가설의 전제이고, p.7 은 CB 와 VGCF 를 견주며 곧추선 끝을 *"a complete reaction of SSE in the composite"* 로 읽는다. 용량은 이론의 69–76 % 이고 (저자도 같은 Fig. 6c 에 이론 용량의 자리를 찍어 둔다), 저자의 XRD 는 4.2 V 에서 *"Only signals from unreacted crystalline Li₆PS₅Cl can be detected"* (p.5), XPS 와 Raman 에도 PS₄³⁻ 가 남는다.

### 3-2. 회차 (Fig. S1b · S1d) `[판독 ±4 · ±2 mAh/g · 방전으로 읽힘]`

| 창 | 1 회 | 2 회 | 10 회 | 20 회 | 저자의 말 |
|---|---|---|---|---|---|
| 0–4.2 V | 958 | 993 | 928 | 745 | *"some degree of irreversibility or poor reaction kinetics"* |
| 1.3–4.2 V | 307 | 278 | 288 | 284 | *"good Li₆PS₅Cl reversibility"* |

### 3-3. 전압 — 정의를 갈라서

| 정의 | V vs Li/Li⁺ | 자리 |
|---|---|---|
| OCV | 1.89 | Fig. 2a 표식 `[판독 ±0.02]` |
| 저자의 말: 첫 충전 평탄의 시작 | 2 | p.3 `[본문]` |
| CV 전류가 바탕을 뜸 | 2.3–2.4 (2.30 V 에 0.008 · 2.40 V 에 0.025 mA) | Fig. 2a `[판독]` · 100 µV/s |
| 정전류 곡선이 눕기 시작 (10 mAh/g 에서) | 2.33–2.42 (네 셀) | Fig. 2b · 2d · 6c · S1c `[판독 ±0.02]` · 0.25 mA/cm² |
| CV 산화 봉우리 1 · 2 | 2.6 · 3.0 | p.3 `[본문]` (둘째 회 1′ 는 2.67 `[판독]`) |
| CV 환원 봉우리 3 · 4 | 2.0 · 1.1 | p.3 `[본문]` (둘째 회 3′ 1.86 `[판독]`) |

저자의 "2 V" 는 평탄이 눕는 자리보다 OCV 를 막 벗어난 자리에 가깝다 `[카드 해석]`.

### 3-4. 임피던스 (Fig. 5)

| 상태 | 본문 (Ω) | 막대 `[판독 ±5 %]` | Nyquist 에 보이는 것 `[판독]` |
|---|---|---|---|
| 1 OCV | 45 | 47 | 35–52 Ω 의 꼬리. 반원 없음 |
| 2 4.2 V | "2 자릿수 증가" | 6500 | 둘째 호가 5090 Ω 에서도 닫히지 않음 |
| 3 1.3 V | 139 | 144 | 낮은 호 뒤 꼬리 (골 약 115 Ω) |
| 5 곧바로 방전 | 400 | 418 | 골 약 370–400 Ω |

- 막대의 6500 Ω 은 잰 점보다 오른쪽이라 등가 회로의 맞춤값으로 보인다 (범례에 *Fit*). 맞춤값의 표와 오차는 없다.
- **상태 4 (산화를 거쳐 0 V) 의 저항은 실려 있지 않다.** 설명문은 곧바로 방전한 셀을 *"for fair comparison"* 으로 썼다고 적는다.
- 저자는 Li–In 과 SE 층의 저항이 크게 바뀌지 않는다고 두고 변화를 모두 LPSCl–C 전극의 것으로 읽는다 (p.6). 이 전제를 따로 확인한 자료는 없다.
- *"regaining almost all of the conductive properties"* (p.6): 늘어난 저항 (약 6500 − 45) 의 98–99 % 가 사라졌다는 뜻으로는 맞고, 남은 저항은 처음의 약 3 배다 `[카드 산술]`.

---

## 4. ★ 방법 — 같은 실험을 흉내 낼 때 필요한 조건 `[본문 S-2 – S-3]`

| 항목 | 조건 |
|---|---|
| LPSCl | NEI 상용품 그대로 (XRD · Raman 으로 상 확인). 입경 · 전도도 측정값 없음 |
| LPSCl–C 전극 | LPSCl 70 : CB (STREM) 30 wt% · 45 ml ZrO₂ 통 (Retsch Emax) · Ar · 300 rpm 2 시간 · 막자 5 분. 공의 크기 · 수 없음. VGCF (Sigma · 흑연화 · 철 없음) 전극을 같은 식으로 섞었는지는 안 적힘 |
| Li–In | 안정화 Li 가루 + In 가루 · 볼텍스 약 5 분 · 조성비 안 적힘 |
| 셀 | Li–In 100 mg · LPSCl 75 mg · 양극 복합체 7 mg · PEEK 틀 · Ti 막대 · 370 MPa 로 눌러 만듦. **지름 · 적층압 안 적힘** |
| 충방전 | 0–4.2 V · 0.25 mA/cm² · 실온 (Fig. 2 설명문). CV 100 µV/s |
| NCM811 셀 | NCM : LPSCl : CB = 66 : 33 : 1 (Fig. S5b 안 글자). 전류 · 코팅 안 적힘 |
| XPS | Kratos AXIS Supra · 5 mA · 700 × 300 µm · CasaXPS. 결합 에너지의 기준은 안 적힘 |
| XRD · Raman | Cu Kα · 5–70° · 0.01° / Perkin Elmer 400F · 134–1500 cm⁻¹ |
| NMR | 400 MHz · ³¹P 9.8 kHz · 재순환 120 s · 48 회 · ⁷Li 8 kHz (⁶Li 5.8 kHz) · 기준물 Li₃PS₄ (NEI) · LiCl |

---

## 5. 결과와 논증의 흐름

### 5-1. 황의 평탄과 인의 평탄을 가르기 (Fig. 2)
첫 방전에 평탄이 둘이다 (2.2–1.3 V · 1.3–0 V). 저자는 앞은 S → S²⁻, 뒤는 P⁵⁺ → P/P³⁻ 라는 가설을 세우고 셀 둘로 확인한다 (p.4).
- **곧바로 방전 (Fig. 2c)**: 황이 처음부터 S²⁻ 이니 앞 평탄이 없어야 하고, 실제로 1.2 V 아래의 평탄 하나만 나온다. 배정을 잘 받친다.
- **Li–In 을 모자라게 (Fig. 2d)**: 인을 환원할 Li 가 없으니 앞 평탄만 나온다. 저자는 음극의 Li 가 *"fully consumed"* 되면 인의 환원이 일어날 수 없다고 적는다. 그렇다면 이 셀의 전압이 0 으로 떨어지는 끝은 음극 쪽의 일일 수 있어, 그 구간의 세로축을 양극의 전위로 읽지 않는다 `[카드 해석 · 원문은 이 점을 적지 않음]`. 충전으로 380 mAh/g 이 음극으로 갔고 돌아온 것은 279 다 `[판독 ±1]`.

### 5-2. 상태 다섯에서 본 것

| 상태 | XPS S 2p (2p₃/₂ eV `[판독 ±0.1]`) | XPS P 2p (2p₃/₂ eV `[판독 ±0.1–0.3]`) | XRD | Raman · NMR |
|---|---|---|---|---|
| 1 처음 | PS₄³⁻ 161.4 | PS₄³⁻ 131.8 | LPSCl | 430 cm⁻¹ · ³¹P 84.3 ppm `[본문]` |
| 2 4.2 V | S 163.3 · PS₄³⁻ 161.6. 이름표 없는 보라 띠 (P₂S₅ 색) 가 약 162 의 바탕선에 1–2 화소 | P₂S₅ 133.1 · PS₄³⁻ 132.0 | LPSCl 뿐. 비정질 언덕이 커짐 | **S 155 · 220 · 475 cm⁻¹** + PS₄³⁻ `[본문]` · NMR 없음 |
| 3 1.3 V | PS₄³⁻ 161.4 가 거의 전부. S 없음. 이름표 없는 아주 작은 성분 둘 (P₂S₅ 색의 보라 약 163 · 162 / 초록 약 167) | PS₄³⁻ 131.8 · 남은 P₂S₅ 132.4 | 뚜렷한 변화 없음 | ³¹P 87 ppm 어깨 · ⁶Li 에 Li₂₋ₓS `[본문]` |
| 4 0 V | Li₂S 160.4 · P₂S₅ 이름표의 작은 성분 | **P₂S₅ 132.8 이 가장 큼** · 환원된 P · Li₃P 약함 | Li₂S 의 넓은 봉우리 (26 · 45 · 52°) `[본문]` | — |
| 5 곧바로 0 V | Li₂S 160.4 · 남은 PS₄³⁻ | Li₃P 약 124.5 · 남은 PS₄³⁻. P₂S₅ 없음 | 4 와 비슷 | — |

- 상태 5 에 P₂S₅ 가 없다는 것이 저자의 좋은 대조다: 상태 4 의 P₂S₅ 는 충전에서 생겨 남은 것이다 (p.5).
- **LiCl 을 직접 본 자료는 약하다.** XRD 는 *"too low to be detected"*, Cl 2p 는 LiCl 과 LPSCl 을 못 가른다 (Fig. S2). 남는 것은 1.3 V 의 ⁶Li/⁷Li NMR 에서 −1 ppm 쪽이 조금 올라온 것뿐이다 (저자: *"a minor amount"*). 이 논문에는 4.2 V 에서 본 자료가 없다. 같은 연구실의 `banerjee2019_nca_…` 는 충전한 LPSCl 의 XRD 에서 S 와 LiCl 을 배정한다 (그 논문 Fig. 6c · p.6).

### 5-3. ★★ "Li₃PS₄ 중간체" 를 받치는 것과 못 받치는 것

| 근거 | 받치는 것 | 못 받치는 것 |
|---|---|---|
| XPS 상태 3 | S⁰ 가 사라지고 PS₄³⁻ 가 되살아남 | 저자: *"its configuration and structural properties cannot be determined from XPS alone"*. LPSCl 의 PS₄³⁻ 와 구별되지 않는다 |
| ³¹P NMR | 87 ppm 의 새 성분. γ-Li₃PS₄ 88.4 와 β 86.53 ppm 사이라 LPSCl (84.3) 보다 Li₃PS₄ 에 가깝다 | 저자: *"Assigning definitive isotropic chemical shifts is challenging"*. 맞춤에서 이 성분의 높이는 결정 LPSCl 성분의 약 1/4 이다 `[판독 · Fig. S4a]` |
| XRD | — | 결정 Li₃PS₄ 봉우리는 보고되지 않았다 |
| 문헌 계산 | Li₆PS₅Cl → LiCl + Li₃PS₄ 가 첫 단계 (Zhu 2015 인용 · p.4) | 이 논문의 자료가 아니다 |

**전하가 말하는 것** `[카드 산술]`. S 와 P₂S₅ 까지 간 LPSCl (5 e⁻) 이 "Li₃PS₄ + S" 로만 돌아오면 3 e⁻, 곧 첫 충전의 60 % 가 윗값이다. 실제로는 1.3 V 까지 85 % (Fig. 2b) · 89 % (Fig. S1c) · 70 % (Fig. 2d · Li 를 적게 넣은 셀 265/380 · 음극의 Li 가 먼저 바닥나 낮게 나온 것일 수 있음) 가 돌아온다 `[판독]`. 반응하지 않은 LPSCl 은 이 비를 바꾸지 않고, 첫 단계 (LiCl + Li₃PS₄ + S · 2 e⁻) 에서 멈춘 몫이 있으면 윗값은 60 % 보다 낮아진다. 1.3 V 위의 인 환원은 약 10 mAh/g 뿐이다 (Fig. 2c). 그러니 화학식의 다섯째 황도 1.3 V 위에서 일부는 S²⁻ 로 환원돼 있어야 한다 (그 10 을 빼고 셈해 앞의 두 셀은 적어도 약 55–65 %, 셋째 셀은 약 2 할). Li₂S 비슷한 것이거나 LPSCl 이 일부 다시 생긴 것인데, XRD 의 25.6° 봉우리 높이는 4.2 V 0.82 → 1.3 V 0.83 (처음 = 1 · `[판독 ±0.05]` · 세기의 정규화는 안 적힘) 이라 결정 LPSCl 이 다시 생긴 흔적은 보이지 않는다. Fig. 4a 의 가운데 상자에는 Li₃PS₄ 와 LiCl 만 있고 이 황이 없다. 저자가 XPS 로 *"clearly suggests that Li₂S has not yet been formed"* 라 적은 것과는 긴장이 있고, NMR 로 *"residual formation of Li₂₋ₓS"* 를 본 것과는 맞는 방향이다. 전제: 전하가 모두 LPSCl 의 것이다 (탄소만의 대조 셀은 없다). 뒤의 `cronk2026_…` 는 이 자리의 가역 반응을 Li₂S 를 넣어 적는다 (그 카드 174 줄).

### 5-4. 산화 산물은 P₂S₅ 인가
- **P 2p 의 자리는 받친다.** 133.1 eV 는 목록 74번 (Auvergniot 2017 *Chem. Mater.*) 이 P₂S₅ 기준물로 확인한 133.0 eV 와 맞고, PS₄³⁻ 에서의 거리도 +1.1 ~ +1.3 ↔ +1.0 eV 로 비슷하다.
- **S 2p 에서 P₂S₅ 의 몫은 거의 0 으로 맞춘 것으로 읽힌다.** Fig. 3a 의 4.2 V 칸에는 이름표 없는 보라색 (다른 칸에서 P₂S₅ 에 쓴 색) 띠가 약 162 eV 의 바탕선에 1–2 화소 높이로 깔려 있을 뿐이다 `[판독 · 원 래스터 · 성분은 색으로 읽음]`. 저자의 반응식으로는 황의 절반이 P₂S₅ 에 있어야 한다 `[카드 산술]`. 74번은 P₂S₅ 의 다리 S 와 말단 S 가 폴리설파이드 성분과 같은 163.5 · 162.1 eV 에 겹친다고 적으므로, 163.3 eV 의 "S" 봉우리에 P₂S₅ 의 황이 함께 들어 있을 수 있다 `[카드 해석]`. 원문은 이 점을 말하지 않는다.
- **원소 황의 자리가 74번과 다르다.** 이 논문은 163.3 eV (PS₄³⁻ 에서 +1.7 ~ +1.9 `[판독]`), 74번은 원소 황 164.4 (+2.7) · 다리 놓는 S 163.5 (+1.8) 다. PS₄³⁻ 로 맞춰 견주면 이 논문의 "S" 는 74번이 P₂Sₓ 와 폴리설파이드로 본 자리다. XPS 의 에너지 기준은 원문에 없다. 다만 **원소 황 자체는 Raman 이 따로 받친다** (황 기준물의 세 봉우리와 같음 · Fig. 3e).
- 이웃의 이름: `schwietert2020_…` · `du2022_…` 는 P₂S₇⁴⁻ (³¹P 95 ppm · XPS 132.5 eV) 로 적는다. 이 논문도 1.3 V 의 NMR 꼬리에는 P₂S₇⁴⁻ 를 말한다. 4.2 V 의 ³¹P NMR 이 없어 이 자료로는 가르지 못한다. "P–S–P 다리가 있는 산화된 티오인산 (저자의 이름 P₂S₅)" 으로 옮기는 것이 안전하다 `[카드 해석]`.

### 5-5. 음극 쪽 저항은 작다 (p.6 · Fig. S5 · S6)
저자의 결론은 *"it can be inferred"* 로 시작한다: 셀 저항이 크는 것은 대부분 고전압 산화 탓이고 환원은 덜하다. 까닭은 Li₃P 의 전도로 *"likely"* 하다고 본다.
- 산물 섞음: 환원 쪽 3.2 × 10⁻⁶ S/cm, 산화 쪽은 용량성 신호뿐이다 (Fig. S6). 이 대비가 가장 곧은 근거다.
- 복합 전극: 흑연 60 : LPSCl 40 은 방전 뒤의 호가 38 Ω 에서 시작해 마지막 점 203 Ω 에서도 닫히지 않고, NCM811 셀은 충전 뒤의 호가 36 Ω 에서 시작해 356 Ω 에서 거의 닫힌다 `[판독 ±3]`. 차는 많아야 두 배쯤이고, 두 전극은 활물질 · 비율 · 흐른 전기량이 달라 SE 분해만의 차가 아니다 `[카드 해석]`.
- LPSCl–C 셀에서도 0 V 400 Ω ↔ 4.2 V 약 6500 Ω 으로 방향이 같다.

### 5-6. ★★ 같은 연구실의 다른 논문은 "방전 0" 이라 했다
`banerjee2019_nca_…` (N-331) 의 LPSCl + 활성탄 70 : 30 셀은 첫 충전 약 250 mAh/g 뒤 방전도 둘째 충전도 0 이고, 그 논문은 이것을 자기 부동태의 근거로 든다. 이 논문의 같은 비율 셀은 되돌아온다. **먼저 드는 까닭은 내려간 전압이다** `[카드 해석]`: 그 셀의 방전은 2.3 V (본문) 또는 2.5 V (그림) 에서 멈췄고, 황의 환원은 이 논문에서 2.2–2.3 V 부터 시작한다 (Fig. 2b · 2d · S1c). 이 논문의 셀도 2.5 V 에서 끊으면 0, 2.3 V 에서 끊으면 많아야 약 40 mAh/g 이다 `[판독 · Fig. 2d 가 2.30 V 를 지나는 자리 25 · 전압 ±0.02 V]`. 같은 셀에서 하한만 바꾼 시험은 없다. `du2022_…` 에서도 2.0 V 까지 내린 CV 에는 환원 봉우리가 있고 2.5 V 에서 멈춘 CV 에는 없다 (그 카드 178–179 줄). 그러니 그 셀의 "방전 0" 만으로 산화층이 SE 를 지킨다고 읽지 않는다 `[카드 해석]`. 둘째 충전도 0 인 것이 층의 보호 때문인지는 이 논문으로도 가르지 못한다. 탄소의 종류와 볼밀 시간 (활성탄 30 분 ↔ CB 2 시간) 도 달라 용량의 차 (약 250 ↔ 354) 는 가르지 못한다.

### 5-7. 탄소를 바꾸면 (Fig. 6 · S3 · S7)

| 양 | CB | VGCF | 자리 |
|---|---|---|---|
| 비표면적 | 80 m²/g | 24 m²/g | p.7 `[본문]` |
| 첫 산화 (30 wt% · 4.2 V) | 372 mAh/g | 50 mAh/g | Fig. 6c `[판독 ±1]` |
| NCM811 (1 wt%) 첫 효율 | 71.5 % | 78.1 % | Fig. 6d 안 글자 `[본문]` (이름표는 "AB") |
| 곡선으로 셈한 첫 효율 | 157/212 = 74 % | 160/205.5 = 78 % | `[판독 ±1.5 + 카드 산술]` |
| NCM811 방전 용량 1 → 46 회 | 152 → 122 (80 %) | 154 → 149 (97 %) | Fig. S7 `[판독 ±1.5]` |

- 방향은 뚜렷하다: VGCF 셀은 SE 산화도 용량 감소도 작다. 셀은 조건마다 하나로 읽힌다.
- **겉넓이만의 효과는 아니다.** 겉넓이는 3.3 배, 산화 용량은 7.4 배 차다 `[카드 산술]`. 저자도 *"morphology or specific surface area"* 라고 함께 적는다. 볼밀로 섞은 뒤의 겉넓이와 접촉은 재지 않았다.
- VGCF 도 0 은 아니다. `walther2020_…` 는 VGCF–β-Li₃PS₄ 만의 전극에서 산화 전류와 XPS 변화를 봤고, `randau2021_…` 는 탄소 넷 모두가 LPS 를 산화시킨다고 적는다. 그 논문에서는 알갱이 탄소 C65 (62 m²/g) 의 첫 CV 봉우리가 0.84 mA 로 VGCF (24 m²/g · 0.78 mA) 와 거의 같다 (그 카드 80–82 줄). 이 논문의 7 배 차와 크기가 다르며, SE · 섞는 비 · 섞는 법이 달라 까닭은 가르지 못한다.

### 5-8. ★★ 이 논문을 먼저 옮긴 카드와 원문 대조 (2026-12-28 · 줄을 하나씩 엶)

| 카드 · 줄 | 그 카드의 말 | 이 논문 | 판정 |
|---|---|---|---|
| `banerjee2020_…` 38 | 총설 Fig. 8 = Tan 2019 의 CV · EIS · 도식 | Fig. 2a · 5 · 4a | 맞음 |
| 86 | 0–4 V 가역 · 4 V 에 S · P₂S₅ · 2 자릿수 · 1.3 V 에 PS₄³⁻ · 0 V 에 Li₃P · Li₂S | 창은 0–4.2 V 이고 산물도 4.2 V 의 것 | 맞음 (전압만 어림) |
| 86 | 막대 10^1.7 → 10^3.8 → 10^2.2 → 10^2.6 Ω | 10^1.68 · 3.82 · 2.16 · 2.62 `[판독]`. **마지막 0 V 는 산화를 거치지 않은 다른 셀 (상태 5) 이다** | 값은 맞음 · 화살표로 이으면 틀림 |
| 161 · 246 | VGCF 24 ↔ CB 80 m²/g · 첫 효율 71 → 78 % | 71.5 → 78.1 % (NCM811 · 1 wt%) | 맞음 |
| 247 | 4.2 V 산물 S · P₂S₅ · LiCl | LiCl 은 반응식과 막대 안 글자의 것. 이 논문에는 4.2 V 에서 직접 본 자료가 없다 (`banerjee2019_nca_…` 의 XRD 가 따로 배정 · §5-2) | 일부 |
| 383 | 우리 2.256 V 의 실측 짝 | 산화 시작이 정의에 따라 2.0–2.6 V 라 한 값의 짝이 되지 않는다 (§3-3) | 일부 |
| `cronk2026_…chemistry` 174 | 완전 산화 S + LiCl + P₂S₅ · 완전 환원 Li₂S + LiCl + Li₃P | 같다. 가운데 단계의 Li₄PS₄ · Li₂.₅PS₄ 는 이 논문에 없다 | 맞음 |
| `du2022_…` 53 | 환원 −S⁰− → S²⁻ 의 근거로 Tan 2019 | 첫 방전 평탄 S → S²⁻ (p.4) | 맞음 |
| `zuo2022_…` 55 | S²⁻ → Sₓ⁰/Sₓ²⁻ 산화가 지배 | 황의 산화는 맞음. 폴리설파이드라는 말은 원문에 없다 (원소 S 와 P₂S₅) | 일부 |
| `nam2026_particle_…` 1633 | "30 회 뒤 P₂Sₓ · Li₂Sₙ" 문장에 붙은 참고 | XPS 는 첫 회뿐이고 이름은 S · P₂S₅ 다. 30 회의 자료는 없다 | 30 회 자료의 출처가 아님 |
| `wu2026_asslsb_…` 666 | LPSCl 산화환원 경로 원전 | Fig. 4a | 맞음 |

---

## 6. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 | Li–S 셀 문헌 용량 · 전압 창 도식 | 이론 초과는 27 편 중 3 편 |
| Fig. 2 ★★ | CV · 0–4.2 V 두 회 · 곧바로 방전 · Li 적은 셀 `[판독]` | 용량 셈과 산화 시작의 정의 |
| Fig. 3 ★★ | 상태별 S 2p · P 2p · XRD · Raman `[판독]` | 산물의 종류 |
| Fig. 4 ★ | 경로 도식 · ³¹P · ⁷Li · ⁶Li NMR | "Li₃PS₄ 중간체" 의 근거 |
| Fig. 5 ★★ | 상태별 Nyquist · 막대 `[판독]` | 0 V 는 다른 셀 · 맞춤값 |
| Fig. 6 ★★ | CB ↔ VGCF (SEM · SE 산화 · NCM811 첫 회) `[판독]` | 탄소 모양의 방향 |
| Fig. S1 ★ | 두 창의 전압 곡선과 20 회 `[판독]` | 창을 좁히면 버팀 |
| Fig. S2 | Cl 2p | LiCl 을 못 가름 |
| Fig. S3 | CB · VGCF Raman | — |
| Fig. S4 | ³¹P 맞춤 · 기준물 NMR | 87 ppm 성분의 크기 |
| Fig. S5 ★ | 흑연 전극 ↔ NCM811 전극 EIS `[판독]` | 음극 · 양극 저항 비교의 한계 |
| Fig. S6 ★ | 산물 섞음의 EIS | 3.2 × 10⁻⁶ S/cm ↔ 비전도 |
| Fig. S7 ★ | NCM811 46 회 `[판독]` | VGCF 97 % ↔ CB 80 % |
| Table S1 | Li–S 문헌 27 편 | Fig. 1a 의 원자료 |

후처리: 그림은 원 래스터에서 축 눈금을 맞춰 읽었다. 인쇄값과 견준 확인: 354 ↔ 353, 45 · 139 · 400 Ω ↔ 47 · 144 · 418 Ω.

---

## 7. 우리 값과 비교

우리 값은 `comparison_vs_ours.md` 851 · 853 · 869 · 1499 줄에 이미 있는 것만 쓴다. 우리 창은 0 K 평형 계산이고 이 논문은 유한 전류의 실험이라 **같은 축에서 차를 내거나 판정하지 않는다**. 851 줄이 확정을 미뤄 둔 환원 쪽 끝의 값은 여기서 쓰지 않는다.

| 양 | 이 논문 (실험) | 우리 (Li₆PS₅Cl · MP2026 · LiS₄ 제외 · 0 K) | 견줌 |
|---|---|---|---|
| 산화의 첫 단계 산물 | 계산 문헌 (p.4) 을 들어 LiCl + Li₃PS₄ 로 적고, CV 에도 단계를 나눠 적음 (Fig. 2a 안 글자: 약 2.2–3.0 V *"Oxidize to PS₄³⁻"* · 그 위 *"S / P₂S₅ formation"*). 충전 도중 시료의 분석은 없음 | 2.256 V: Li₃PS₄ + LiCl + S | 같은 그림. 첫 CV 의 산화 봉우리가 둘 (2.6 · 3.0 V) 인 것과 맞지만, 산물을 직접 본 것은 아님 |
| 전자 5 개를 뺀 단계의 산물 | S (Raman) · "P₂S₅" (XPS) · LiCl (반응식) · 4.2 V 시료 | 2.385 V: P₂S₇ · S · LiCl (그 위의 Cl 산화 단계는 1499 줄 · 여기서 견주지 않음) | S 는 겹침. P 쪽 이름은 가르지 못함 (§5-4) |
| 완전 환원 (0 V) | Li₂S (XPS · XRD) · Li₃P 약함 · LiCl (반응식) | Li₃P + 5 Li₂S + LiCl | 종류가 같다. 환원 이론 8 e⁻ 도 같다 |
| 산화 시작 | 2.0 (저자의 말) · 2.3–2.4 (곡선) · 2.6 V (봉우리) | 2.256 V | 나란히 적기만 함 |

`comparison_vs_ours.md` 869 줄의 *"P₂S₅ 는 XPS 로 직접 관측된 적 없다"* 는 이 논문과 74번이 P 2p 133.0–133.1 eV 를 P₂S₅ 로 배정하고 있어 다시 볼 자리다 (74번은 무질서한 "P₂S₅" 와 P₂Sₓ 의 섞임으로 본다).

**우리 DEM + MPM 과**: 기공 · 응력 · 접촉 넓이 자료가 없다. 닿는 것은 탄소의 모양뿐이다. 우리 전극의 탄소는 VGCF 라 (`comparison_vs_ours_DEM.md` 2485 줄 · AM : SE : VGCF : PTFE 80 : 18 : 1 : 1), CB 보다 SE 산화를 덜 일으킨다는 방향의 근거가 된다. 크기는 30 wt% 시험의 값이라 옮기지 않는다.

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0–6 · 후보 D0 · A′-0 · A · A′ · B · C · C′ · M0 · U0–U6 · R1–R7 | 없음 (성형 370 MPa 라는 조건뿐) | 기공 · 되돌아옴 · 역학 |
| 단계 7 (수송) | 산화 산물은 Li⁺ 를 나르지 않는 층으로, 환원 산물은 10⁻⁶ S/cm 자릿수로 두는 근거 (순수 산물의 섞음) | 층의 두께 · 피복률 · 넓이당 저항 |
| 결과 전 대조 항목 | 없음 | 셀 넓이가 없어 넓이당 저항을 만들 수 없음 |
| 흐름 밖: 분해 산물 계산 | 산화 · 환원 양 끝의 산물 종류와 이론 용량 | 4.2 V 산물의 P 종 (P₂S₅ ↔ P₂S₇⁴⁻) |
| 흐름 밖: 실험 설계 | SE + 탄소 셀의 방전 하한을 1.3 V 까지 내려야 산화의 되돌림이 보인다 | — |

**DEM 의 한계 · 소성 · 차원 · 탈압** (CURATOR_BRIEF 2-5): (i) DEM 한계 — 말 없음. (ii) 소성을 계산에 넣는 이야기 — 없음. (iii) 2D · 3D — 없음. (iv) 압력을 뺄 때 — 다루지 않음.

---

## 9. 적용 인사이트

1. **"SE 산화가 가역이냐" 에는 방전 하한을 붙여 답한다.** 같은 70 : 30 비율의 두 논문에서, 2.3–2.5 V 에서 멈춘 셀 (Banerjee 2019 · 활성탄) 은 0, 1.3 V 까지 내린 셀 셋 (이 논문 · CB) 은 265–307 mAh/g 이 돌아왔다 `[판독]`. 탄소와 볼밀 시간도 다르다 (§5-6).
2. **SE + 탄소 셀의 용량은 충전과 방전을 따로 적는다.** 0 V 까지 내리면 P 의 환원이 더해져 방전이 충전의 2.7 배가 된다.
3. **중간상의 이름은 전하로 검산한다.** 되돌아온 몫이 60 % 를 넘으면 Li₃PS₄ + S 만으로는 설명되지 않는다 (§5-3).
4. 탄소를 고를 때 산화 용량 (30 wt% 시험) 과 실제 배합 (1 wt%) 의 첫 효율을 함께 본다.

## 10. 인용 가능 문장 (원문보다 세지 않게)

- "In a Li₆PS₅Cl–carbon black (70:30) electrode cycled between 0 and 4.2 V vs Li/Li⁺, the electrolyte itself delivered ~965 mAh g⁻¹; the authors note that the decomposition is irreversible within the voltage range of Li-ion cells (*ACS Energy Lett.* 4, 2418 (2019))."
- "Oxidation to 4.2 V raised the total cell impedance by about two orders of magnitude, and discharge to 1.3 V brought it back to 139 Ω from an initial ~45 Ω (*ibid.*)."
- "With 1 wt% carbon in an NCM811 cathode, replacing carbon black by VGCF raised the first-cycle Coulombic efficiency from 71.5 to 78.1 % (*ibid.*)."
- ⛔ 쓰지 않을 문장: "LPSCl 의 산화는 가역이다" (창 없이) · "1.3 V 에서 결정 Li₃PS₄ 가 생긴다" · "첫 충전에서 SE 가 모두 반응한다" (저자도 남은 LPSCl 을 적음).

---

## 11. ★ 원문 문제

**결론의 세기가 바뀜**
1. **"Li₃PS₄ 중간체"** 의 상자에 다섯째 황이 없고, 되돌아온 전하 (셀 셋에서 70 · 85 · 89 %) 는 Li₃PS₄ + S 의 윗값 60 % 를 넘는다 (§5-3). 저자도 ⁶Li NMR 에서 *"suggesting residual formation of Li₂₋ₓS"* 라 적지만 (p.5) 도식에는 넣지 않았다. 초록은 유보 없이 *"first reduced to a Li₃PS₄ intermediate"* 라고 적는다. 본문은 *"proposed reaction pathway"* · *"suggests"* 다.
2. **음극 ↔ 양극 저항 비교 (Fig. S5)** 는 서로 다른 두 복합 전극이고 음극의 호가 닫히지 않는다 (§5-5).

**값을 옮길 때 조심**
3. **"complete reaction" (p.7)** 을 이론 용량이 다 나왔다는 뜻으로 옮기지 않는다. 용량은 이론의 69–76 % 이고 XRD · XPS · Raman 에 LPSCl 의 신호가 남는다. 저자도 반응하지 않은 LPSCl 이 남는다고 적는다 (p.5 · §3-1). 4.2 V 의 25.6° 봉우리 높이는 처음의 약 0.8 배다 `[판독 ±0.05 · 세기의 정규화와 SE 층이 함께 찍혔는지는 안 적힘]`.
4. 965 (초록 · 결론) ↔ 968 (본문) mAh/g.
5. 상태 3 의 이름표는 1.3 V 인데 Fig. 3c 와 Fig. 5 의 표식은 약 1.1 V 에 찍혀 있다 `[판독 ±0.05]`. 첫 방전의 무릎이 1.1–1.2 V 라 인의 환원이 조금 섞였을 수 있다 `[카드 해석]`.
6. Fig. 6d 의 CB 첫 효율 71.5 % ↔ 곡선 끝으로 셈한 74 %. VGCF 는 78.1 ↔ 78 % 로 맞는다. 정전압 구간이 있었는지는 안 적혀 있다.
7. S 2p 의 원소 황 자리와, 4.2 V 에서 거의 0 으로 맞춘 것으로 읽히는 P₂S₅ 성분 (§5-4). Fig. 3b-4 의 이름표 없는 파란 성분은 약 128 eV, Fig. 3b-5 의 Li₃P 는 약 124.5 eV 로 자리가 다르다 `[판독 ±0.5]`. 둘 다 아주 약하다.
8. p.5 는 상태 5 에서 *"only Li₂S, reduced P, and Li₃P are found"* 라 적지만 Fig. 3b-5 의 이름표는 PS₄³⁻ 와 Li₃P 다.
9. Fig. 1a 의 Li₂S 양극에 60 mAh/g 쯤의 점이 있으나 Table S1 에는 그런 값이 없고 600 이 있다. 표의 S 양극 800 은 그림에 없다 `[판독]`.

**오타 수준**
10. 탄소의 이름이 CB (본문) · Super P (Fig. S1) · AB (Fig. 6d) 로 갈린다. 만드는 법에는 STREM 의 carbon black 하나다. · p.4 의 "Cycling profiles from Figure 2a" 는 2b, p.5 의 ⁶,⁷Li NMR "Figure 4b" 는 4c 로 읽힌다. · PS₄³⁻ 의 P 2p 는 본문 131.5, 그림 131.8 eV `[판독]`. · Fig. 2c 설명문의 평탄 1.0 V 는 그림에서 1.17 → 0.8 V 로 기운다 `[판독]`.

## 12. 주의 / 한계 (over-claim 방지)

- 가장 튼튼한 것은 **평탄 둘의 배정** (Fig. 2c 의 대조 셀) 과 **4.2 V 의 원소 황** (Raman) 이다.
- 탄소만의 대조 셀이 없어 용량에 탄소의 몫이 얼마인지 모른다. VGCF 30 wt% 셀이 50 mAh/g 뿐인 것은 그 몫이 크지 않다는 간접 근거다 `[카드 해석 · 탄소가 다름]`.
- "비가역" 도 Li 이온 셀에서 잰 결과가 아니라 전압 창에서 끌어낸 말이다. p.2 는 *"would be perceived as irreversible"* 이라고 더 약하게 적는다. NCM811 셀의 산물은 분석하지 않았다.

## 13. 더 볼 참고문헌 (서지는 원문 목록 그대로 · 카드 유무는 2026-12-28 `papers/` 확인)

| 원문 번호 | 서지 | 왜 | 카드 |
|---|---|---|---|
| 12 | Swamy, T.; Chen, X.; Chiang, Y.-M. Electrochemical Redox Behavior of Li Ion Conducting Sulfide Solid Electrolytes. Chem. Mater. 2019, 31 (3), 707−713. | 같은 해의 다른 SE + 탄소 산화환원 | 없음 |
| 17 | Auvergniot, J.; Cassel, A.; Foix, D.; Viallet, V.; Seznec, V.; Dedryvère, R. Redox activity of argyrodite Li6PS5Cl electrolyte in all-solid-state Li-ion battery: An XPS study. Solid State Ionics 2017, 300, 78−85. | LPSCl XPS 배정의 앞선 자료 | 없음 |
| 11 | Hakari, T.; Deguchi, M.; Mitsuhara, K.; … Structural and Electronic-State Changes of a Sulfide Solid Electrolyte during the Li Deinsertion−Insertion Processes. Chem. Mater. 2017, 29 (11), 4768−4774. | Li₃PS₄ 의 산화 · 되돌림 구조 | 없음 |
| 19 | Han, F.; Gao, T.; Zhu, Y.; Gaskell, K. J.; Wang, C. A Battery Made from a Single Material. Adv. Mater. 2015, 27 (23), 3473−83. | SE 를 두 전극으로 쓴 원조 | 없음 |
| 13 | Zhu, Y.; He, X.; Mo, Y. … ACS Appl. Mater. Interfaces 2015, 7 (42), 23685−23693. | 2 V 의 근거로 든 계산 | [`zhu2015_…`](zhu2015_esw_grand_potential_origin.md) |
| 5 | Auvergniot, J.; … Chem. Mater. 2017, 29, 3883−3890. | §5-4 의 짝 | [`auvergniot2017_…`](auvergniot2017_lpscl_lco_nmc111_lmo_interface_stability_xps_auger.md) (목록 74번) |

## 용어 풀이

- **OCV**: 전류를 흘리지 않은 셀의 전압. 여기서는 만든 직후.
- **반쪽 셀**: 한쪽 전극을 넉넉한 Li–In 으로 두어 다른 쪽만 보는 셀.
- **CV · 정전류**: 전압을 일정한 빠르기로 훑는 시험 · 전류를 고정하고 전압을 보는 시험.
- **MAS NMR**: 시료를 비스듬히 빨리 돌려 고체의 봉우리를 좁히는 NMR.
- **P₂S₇⁴⁻ · P–S–P 다리**: PS₄ 사면체 둘이 황 하나를 나눠 가진 단위. P₂S₅ 에도 이런 다리가 있다.
- **쿨롱 효율 (CE)**: 방전 용량 ÷ 충전 용량.

## [미확인] 목록

1. 셀의 지름과 순환 · 임피던스를 재는 동안의 적층압.
2. 용량의 분모 (LPSCl 무게로 읽음), Li–In 의 조성, Li/Li⁺ 로 바꾼 값.
3. NCM811 셀의 전류 · 활물질 분모 · 코팅 유무.
4. 셀의 수와 되풀이 산포.
5. 임피던스 맞춤값의 표와 상태 4 의 저항.
6. VGCF 전극의 섞는 법 (CB 와 같은지).
7. XPS 의 에너지 기준과 4.2 V S 2p 맞춤에서 P₂S₅ 의 몫이 거의 0 인 까닭.
8. XRD · NMR 시료에 SE 층의 LPSCl 이 섞였는지.

## 원문 대조 기록 (2026-12-28)

- 본문 10 쪽과 SI 13 쪽을 글자층으로 다 읽고, 그림은 PDF 안의 원 래스터를 키워 읽었다. 크롭 35 장 (그림 13 · 표 1 · 식 1 · 근거 문단 20) 을 모두 열어 봤다.
- "없다 · 안 적혀 있다" 는 본문 · 그림 설명 · SI 의 글자층과 그림 안 글자에서 찾은 뒤 적었다.
- 74번 (Auvergniot 2017) 의 결합 에너지는 그 PDF 의 글을, 71번 (Banerjee 2019) 의 방전 하한과 LiCl 배정은 그 PDF 의 Fig. 6 과 p.6 을 직접 열어 확인했다. 다른 이웃의 값은 그 카드의 줄에서 옮겼고 원문을 다시 열지 않았다.
- 초록과 본문의 숫자가 다른 곳: 965 ↔ 968 하나.

## 🔗 관련 카드

- 창과 산화환원: [`schwietert2020_…`](schwietert2020_redox_activity_vs_electrochemical_stability.md) · [`schwietert2021_…`](schwietert2021_intrinsic_vs_decomposition_window_sse.md) · [`zhu2015_…`](zhu2015_esw_grand_potential_origin.md) · [`du2022_lmro_…`](du2022_lmro_lpscl_reversible_redox_assb.md) · [`zuo2022_…`](zuo2022_chlorination_cathode_interface.md)
- 총설과 같은 연구실: [`banerjee2020_…`](banerjee2020_interfaces_interphases_assb_review.md) · [`banerjee2019_nca_…`](banerjee2019_nca_lpscl_interface_linbo3_coating_decoupled_reactions_dft_aimd.md) · [`cronk2026_…`](cronk2026_lis_cathode_interphase_chemistry.md)
- 탄소: [`strauss2020_…`](strauss2020_conductive_additive_argyrodite_ssb_cycling.md) · [`walther2020_…`](walther2020_carbon_additive_decomposition_thiophosphate_cathode.md) · [`randau2021_…`](randau2021_carbon_additive_morphology_vgcf_alumina_coated_microwire_composite_cathode.md) · [`nam2026_…`](nam2026_particle_packing_theory_assb_composite_electrode.md) · [`wu2026_asslsb_…`](wu2026_asslsb_li2s_reaction_mechanisms_engineering_review.md)

## 🗨️ Q&A 로그

**Q1. LPSCl 의 산화는 가역인가?**
1.3 V 나 0 V 까지 내리면 그렇다 (불완전). 층상 산화물 셀처럼 2.5 V 에서 멈추면 이 되돌림은 일어나지 않는다. 저자도 Li 이온 셀에서는 비가역이라고 적는다.

**Q2. 방전이 충전보다 2.7 배 큰데 효율이 270 % 인가?**
아니다. 첫 방전에는 충전에서 생긴 산물의 환원 (약 300) 과, 처음부터 P⁵⁺ 이던 인의 환원 (약 670 mAh/g) 이 함께 들어 있다. Li 는 Li–In 에서 온다.

**Q3. 우리 2.256 V 를 이 논문이 확인하나?**
같은 양이 아니다. 이 논문의 산화 시작은 정의에 따라 2.0 · 2.3–2.4 · 2.6 V 로 갈리고 유한 전류의 값이다. 산물의 종류 (S · Li₂S · Li₃P · LiCl) 가 같은 그림이라는 데까지 쓴다.

**Q4. 산화된 SE 층의 저항을 우리 모델에 어떻게 넣나?**
넓이당 저항으로는 못 넣는다 (넓이가 없다). 산화 산물의 섞음이 이온을 나르지 않는다는 것 (Fig. S6b) 과, 셀 저항이 약 45 → 6500 Ω 이 된다는 방향만 쓴다.

**Q5. VGCF 로 바꾸면 SE 산화가 없어지나?**
줄지만 없어지지 않는다. 30 wt% 셀에서 50 mAh/g 이 남고, 실제 배합에서는 첫 효율이 6.6 %p 오른다.
