<!-- digest 표준 양식 확장 (paper-level STANDALONE). ★ = 우리 물음과 바로 닿는 항목.
     본 카드 = zhu2016_first_principles_interface_stability_assb.md (Li 계의 같은 두 접근) · lepley2013_… (길이의 본).
     쪽 표기 = 인쇄 쪽 p.163–173 (= PDF 쪽 + 162) · SI 는 p.S1–S22.  크롭 파일 이름의 p<숫자> 는 PDF 쪽이다. -->
# 고체–고체 계면 반응을 셈하는 세 접근 (알칼리만 빠른 열린계 · 모든 원소 평형 · 명시적 계면의 AIMD) 을 한 논문에서 나란히 놓고 정리한 원전 — 양극 | Na₃PS₄ 에서 평형 계산 (NaCoO₂ · CoO₂) 은 PO₄ 를 주고, 반쯤 충전한 Na₀.₅CoO₂ 의 약 61 ps AIMD 는 PO₄ 없이 S–O 결합을 준다. 저자는 P 가 Na₃P 로 환원된다고 추론하고, PO₄ 가 안 보인 것은 시간이 짧은 탓일 수 있다고 유보한다 — Tang · Deng · … · Ong (Chem. Mater. 2018)

> **N-333** · 정독 417 · slug `tang2018_solid_solid_interface_reactions_na_assb_first_principles_three_approaches` · 이름표 [Tang18Na] · DOI `10.1021/acs.chemmater.7b04096` · type `계산 (DFT — PBE · PBE+U · Materials Project 상평형 · grand potential 창 · pseudo-binary 반응 에너지 · 계면 AIMD + RDF) · 실험 0` · PDF `73._Probing_Solid-Solid_Interfacial_Reactions_…pdf` (11 쪽) + SI `73._Sup_…pdf` (22 쪽) · digested `2026-12-28` · 듀엣2 · status ✅
> elements: Na, P, S, Se, As, Sb, O, Co, Ni, Mn, Fe, Cr, V, Ti, Zr, Si, Al, Hf, Sc
> methods: DFT, AIMD, ESW, RDF, convex hull
>
> **저자**: Hanmei Tang · Zhi Deng (공동 1저자) · Zhuonan Lin · Zhenbin Wang · Iek-Heng Chu · Chi Chen · Zhuoying Zhu · Chen Zheng · **Shyue Ping Ong\*** (University of California, San Diego) — *Chem. Mater.* **30**, 163–173 (2018) · 접수 2017-09-27 · 수정 2017-12-12 · 게재 2017-12-12 · 연구비 ONR N00014-16-1-2621 `[본문 p.163 · p.171]`.
> **이웃 카드**: [`zhu2016_…`](zhu2016_first_principles_interface_stability_assb.md) · [`richards2016_…`](richards2016_interface_stability_pseudobinary.md) (Li 계의 접근 ① · ②) · [`xiao2019_…`](xiao2019_cathode_coating_screening.md) · [`sundar2025_…`](sundar2025_oxide_coating_screening_lpscl.md) (코팅 고르기) · [`haruyama2017_…`](haruyama2017_cation_mixing_co_diffusion_lco_lps.md) (LiCoO₂ | Li₃PS₄ 의 정적 계면) · 이 논문을 옮긴 총설 [`banerjee2020_…`](banerjee2020_interfaces_interphases_assb_review.md) · [`li2026_na_…`](li2026_na_sulfide_halide_interface_review.md).
> **받은 것**: 본문 (Fig. 1–8 · Table 1–2 · 식 1–5) + SI (Fig. S1–S9 · Table S1–S5). 빠진 것 없음.
> **표지**: `[본문]` 인쇄된 값 (SI 포함) · `[판독]` 그림에서 읽은 값 (§3-7) · `[카드 산술]` · `[카드 해석]` · `[미확인]`.
> **이름**: 접근 ① · ② · ③ = 원문의 Approach 1 · 2 · 3 · **ΔE** = 식 (3) 의 반응 에너지 (음수가 클수록 잘 반응) · **ΔV** = 그 반응의 부피 변화 · **NASICON** = Na₃Zr₂Si₂PO₁₂ · **RDF** = 원자쌍 거리의 분포.
> **판독 원자료**: `litdb/figures/tang2018_solid_solid_interface_reactions_na_assb_first_principles_three_approaches/digitized.csv` (622 행 · Fig. 4 · 5 · S2 의 모든 칸 + Fig. S4 · S5 · S7 의 밝기) · 크롭 56 장 (다시 자름 27 · 새로 자름 29) — `figures.json`.

## 0. 결론 먼저 — 우리 질문에 대한 답

**한 문장**: **"세 접근" 을 한데 정리한 원전이 맞다** (① · ② 는 앞선 Li 계 논문에서 쓰인 방법이라고 저자가 적는다 · p.164). ① 알칼리만 빠르게 움직이는 열린계 (전압 창), ② 두 물질을 섞어 모든 원소가 평형에 이르게 한 반응 (반응 에너지 · 부피 변화), ③ 두 물질을 맞댄 계면의 AIMD 를 한 Na 전지 (NaCoO₂ | Na₃PS₄ | Na) 에 나란히 댔고, 저자의 결론은 셋 다 한계가 있어 함께 봐야 한다는 것이다 (p.170).

| 우리 질문 | 답 | 자리 |
|---|---|---|
| 세 접근은 같은 답을 주나 (음극 쪽) | Na \| Na₃PS₄ 는 셋 다 Na₂S 와 Na 인화물이다. 다만 **② 의 표에 적힌 인화물은 Na₃P 가 아니라 NaP** 다. 본문은 *"all approaches predict Na3P and Na2S"* 라 적는다 | p.169 ↔ Table S3 (p.S10) · §3-2 |
| 양극 쪽에서는 | P 의 행방이 갈린다: ② 는 Na₃PO₄ · NaCoPO₄, ③ 은 PO₄ 없음 (저자의 풀이: Na₃P). **황산염과 Co 황화물은 두 접근에 다 있다** (Co 산화물 양극 · 다른 산화물은 §3-3 의 산물 표) | p.169 · Table S3 · Fig. 7 |
| "SO₄ 가 PO₄ 보다 먼저" 의 근거 | 300 K · 약 61 ps · 계면 모형 하나의 S–O 봉우리 (1.5 Å) 와 P–O 봉우리의 없음. 600 K 20 ps 에서도 PO₄ 는 없었다. 저자는 시간이 짧은 탓일 수 있다고 함께 적는다 | p.168–170 |
| 양극 쪽 Na₃P 의 근거 | **P 가 든 RDF 다섯에서 추론한 답이다** (*"we may conclude"* p.168). Fig. S5 의 Na₃P 첫 봉우리 자리 가운데 Na–P 2.8 Å 에서는 5 ps 뒤로 자라는 신호가 읽히지 않고, P–P 4.8–5.2 Å 는 10 ps 무렵 0.01 (상대 밝기) 까지 희미하게 오른 뒤 멈춰 가르지 못한다 `[판독]`. 밝기 지도이고 P 가 8 개뿐이라 "없다" 는 증거는 아니다 | §3-4 |
| 어느 이원 산화물이 나은가 | 저자: Sc₂O₃ · SiO₂ · TiO₂ · ZrO₂ · HfO₂ 가 Al₂O₃ 와 *"similar to or even better"*. 그림에서 티오인산 · 층상 산화물 **양쪽 모두** Al₂O₃ 보다 못하지 않은 것은 HfO₂ 다. ZrO₂ · TiO₂ (Na₃PS₄ 에서 0.01–0.02 eV/atom) 와 SiO₂ (층상 산화물에서 0.01–0.03) 는 못한 폭이 작아 가르기 어렵고, 저자는 SiO₂ 를 폴리음이온 양극 쪽 후보로 따로 적는다 (p.168). 뚜렷이 못한 것은 Na₃PS₄ 와의 Sc₂O₃ (−0.07) 다 | Fig. 5 · §3-5 |
| 값을 Li 계로 옮겨도 되나 | **방법은 되고 값은 안 된다** (§8-1). 산화물 코팅도 값은 옮기지 않는다. SE 쪽 차례 (SiO₂ · Al₂O₃ 가 가장 덜, ZrO₂ · TiO₂ · Sc₂O₃ 가 그다음) 는 Na₃PS₄ (Fig. 5 판독) 와 LPSCl (`sundar2025_…`) 이 비슷하지만 크기가 다르고 (ZrO₂ −0.01 ↔ −0.097 eV/atom), 양극 쪽은 견줄 자료가 그 카드에 없다 | §8-1 |

⛔ **떼면 안 되는 한정어**
1. **Na 계**다. 전압은 vs Na⁺/Na 이고, Li 도 염소도 없다.
2. ① · ② 는 총에너지의 상평형이다. 본문과 SI 에 엔트로피 · 진동 · 압력–부피 일의 말이 없다. 산물이 전자를 통하는지, 막이 어디서 멈추는지도 다루지 않는다.
3. ③ 은 조성마다 모형 하나 · 스핀 없음 · 수십–200 ps 다. **전압을 정하지 않은 계산이다** (p.165).
4. ② 의 충전 양극은 CoO₂ 이고 ③ 의 충전 양극은 Na₀.₅CoO₂ 라 조성이 다르다.
5. "SO₄" 는 S–O 거리로 붙인 이름이다. 산소가 몇 개 붙었는지 (배위수) 는 싣지 않았다.

**절대값을 옮겨도 되나**: Na₃PS₄ · NaCoO₂ 등 이 재료들의 그때 (2017 년 접수) Materials Project 값으로만. Li 계 · LPSCl · NCM 으로는 옮기지 않는다.

## 0-1. ★ 고른 의도 대조

받을 목록 73번의 까닭: *"고체–고체 계면 반응 계산의 세 접근."*

| 의도의 문장 | 판정 | 원문이 준 것 · 위치 |
|---|---|---|
| 세 접근을 정리한 원전인가 | **채움** | Fig. 1 의 피라미드와 p.164–165 의 정의 · 식 (1)–(5) · 한 전지에 셋을 다 댄 결과 (Fig. 3 · 4 · 6 · 7) · 셋의 한계를 견준 논의 (p.169–170) |
| 어느 접근을 언제 쓰나 | **채움** | ① 은 *"rather blunt approximation"* (양극이 무엇이든 산물이 같음), ② 는 합성 온도나 긴 시간의 끝, ③ 은 처음 순간. 셋을 함께 보라고 적는다 (p.169–170) |
| 접근끼리 어긋날 때 무엇이 맞나 | **일부** | 양극 쪽 PO₄ ↔ SO₄ + Na₃P 의 어긋남을 가설 (P 가 PS₄ 안에 갇힘) 로 풀고, 실험 (XPS) 확인을 앞일로 남긴다 (p.170). 어느 쪽인지 가린 자료는 없다 |

⇒ **의도 대조: 채움** (어긋남의 판정만 일부).

## 0-2. ★ 꼭 뽑을 숫자

**정의부터.**
- **전압**: 식 (2) V = −(μ_Na − μ_Na⁰)/e. μ_Na⁰ 는 Na 금속이므로 **vs Na⁺/Na** 다.
- **창**: Na 를 넣지도 빼지도 않는 전압 구간 (*zero Na uptake*).
- **ΔE**: 식 (3). 두 물질을 x : (1 − x) 로 섞어 가장 음인 값. N 은 *"the total number of atoms involved in the reaction"* 이라 **원자당**이다. 그림의 축에는 *"eV"* 라고만 적혀 있는데, 셈으로도 원자당이 맞다 (§3-2). 그 최소의 x 값은 어디에도 없다.
- **ΔV**: (산물 − 반응물)/반응물로 읽는다. 원문은 두 부피를 *"comparing"* 한다고만 적고 분모와 섞은 비는 적지 않았다 `[미확인]`. 음수 = 줄어듦 (틈 · 접촉 손실), 양수 = 늘어남 (응력 · 균열) 이고 둘 다 *"may"* 로 적혀 있다 (p.165).
- **기준 상태**: 그때 Materials Project 에 있던 상만 쓰고 예측된 상은 넣지 않았다. 그래서 산물이 Tian 등 2017 과 조금 다르다고 저자가 적는다 (p.166).

| 묶음 | 양 | 값 | 표지 · 위치 |
|---|---|---|---|
| **7 양극 계면 · 코팅** | 코팅 조성 | 이원 산화물 12 종: ZnO · CdO · Al₂O₃ · Sc₂O₃ · Y₂O₃ · La₂O₃ · SiO₂ · TiO₂ · ZrO₂ · HfO₂ · Nb₂O₅ · Ta₂O₅ (계산으로만) | Table 1 `[본문]` |
| | 두께 · 만드는 법 | 만들지 않았다. 완충층은 보통 약 10–370 nm 라고 문헌에서 옮기고, 원자층 증착 (ALD) 을 만들 길로 든다 | p.171 · p.170 `[본문]` |
| | 계면 저항 · 용량 · 율속 | 없음 (실험 0) | — |
| | SE 의 창 (V vs Na⁺/Na) | Na₃PS₄ **1.16–2.49** · NASICON 1.13–3.35 · Na₃SbS₄ 1.54–2.35 · Na₃AsS₄ 1.94–2.12 · Na₃PSe₄ 1.55–1.61 | Table S2 `[본문]` |
| | 양극 \| Na₃PS₄ 의 ΔE (eV/atom · 방전 양극) | NaCrO₂ −0.17 · NaMnO₂ −0.20 · NaFeO₂ −0.22 · **NaCoO₂ −0.37 · NaNiO₂ −0.58** · Na₂Fe₂(SO₄)₃ −0.15 · PO₄ 양극 넷 −0.03 ~ −0.06 · NaTiS₂ 0 | Fig. 4 `[판독 ±0.01]` |
| | 같은 것 · 충전 양극 | MnO₂ −0.44 · **CoO₂ −0.70** (눈금 끝) · FePO₄ −0.17 · V₂(PO₄)₃ −0.21 · TiS₂ 0 | Fig. S2 `[판독 ±0.01]` |
| | ΔV (%) · 같은 짝 | NaCoO₂ +3.9 → CoO₂ −10.9 · NaMnO₂ +9.8 → MnO₂ −19.4 · NaFePO₄ −11.4 → FePO₄ −12.4 | Fig. 4 · S2 `[판독 ±0.5]` |
| | 음극 \| Na₃PS₄ | Na −0.47 eV/atom · −18 % / Na₂Ti₃O₇ −0.05 eV/atom · +8 % | Fig. 4 `[판독]` |
| | 코팅 \| Na₃PS₄ · 코팅 \| NaCoO₂ (eV/atom) | Al₂O₃ 0 · −0.04 / HfO₂ 0 · 0 / ZrO₂ −0.01 · 0 / TiO₂ −0.02 · −0.04 / SiO₂ 0 · −0.05 / Sc₂O₃ −0.07 · 0 / Nb₂O₅ −0.07 · −0.08 | Fig. 5 `[판독 ±0.01]` |
| | 계면 반응물 (② · 평형) | NaCoO₂ \| Na₃PS₄: Na₃PO₄ · Na₂SO₄ · Co₉S₈ · Na₂S. CoO₂ \| Na₃PS₄: Na₂SO₄ · Co₉S₈ · Co₃S₄ · NaCoPO₄ | Table S3 `[본문]` |
| | 계면 반응물 (③ · 300 K) | Na₀.₅CoO₂ \| Na₃PS₄: S–O 약 1.5 Å (1 ps 뒤) · Co–S 약 2.2 Å · PO₄ 없음 · Na₃P (저자의 추론 · §3-4) | p.168–169 `[본문]` |
| | 본 방법 | 계산 RDF 를 기준 결정의 RDF 와 견줌. XPS 등 실험은 남의 것을 견줄 뿐이다 | p.165 |
| 1 압력을 뺄 때 · 2 항복 · 경도 · 3 활물질 하중 · 4 MPM 접촉 · 5 입계 · 파괴 · 6 점착 · 가루 코팅 | — | 없음 | — |

## 1. 한 줄 요약

Na 전고체 전지에 쓰이는 SE 5 종 · 양극 11 종 (충전 상태 5 종 더) · 음극 2 종 · 산화물 완충층 12 종의 짝을 두 열역학 접근으로 훑고, 대표 전지 하나만 AIMD 로 보아, 산화물 양극과 티오인산 SE 는 크게 반응하고 (PO₄ 교환) 폴리음이온 양극은 덜 반응하며 HfO₂ 등이 코팅 후보라고 한다.

## 2. 세 접근 ★ (Fig. 1 · p.164–165)

| 접근 | 가정 | 셈하는 것 | 나오는 것 | 저자가 적은 한계 |
|---|---|---|---|---|
| ① 알칼리의 빠른 확산 | Na 만 움직인다. SE 는 Na 저장고에 열린계 | 식 (1) φ = E − μ_Na·N_Na 의 상평형 | 전압 창 · 전압마다의 산물 · Na 흡수 계단 | 양극이 무엇이든 같은 산물을 준다 (*"rather blunt"* p.169) |
| ② 여러 원소의 평형 | 두 물질이 끝까지 반응한다 | 식 (3) pseudo-binary | ΔE · 산물 · ΔV | 높은 온도 (합성) 나 긴 시간의 끝 (p.169) |
| ③ 명시적 계면 | 원자가 스스로 움직인다 (300 K) | 계면 모형의 AIMD → RDF 를 시간에 따라 봄 | 처음 생기는 결합 | 셀이 작고 시간이 짧다 · 후보 상이 많아지면 RDF 견주기가 조합으로 늘어난다 (p.170) |

## 3. 핵심 수치 ★

### 3-1. 전압 창 (Table S2 · V vs Na⁺/Na) `[본문]`

| SE | 창 | 바로 아래 산물 | 바로 위 산물 | 0 V 의 산물 |
|---|---|---|---|---|
| Na₃Zr₂Si₂PO₁₂ | 1.13–3.35 | Na₃P₁₁ · Na₂ZrSi₂O₇ · Na₃PO₄ · ZrO₂ | ZrSiO₄ · Na₄P₂O₇ · O₂ | Na₂ZrO₃ · Na₄SiO₄ · Na₃P · ZrSi |
| **Na₃PS₄** | **1.16–2.49** | Na₂S · P | P₂S₅ · S | Na₃P · Na₂S |
| Na₃AsS₄ | 1.94–2.12 | Na₃AsS₃ · Na₂S | NaAsS₂ · S | Na₃As · Na₂S |
| Na₃SbS₄ | 1.54–2.35 | NaSbS₂ · Na₂S | NaSbS₂ · S | Na₃Sb · Na₂S |
| Na₃PSe₄ | 1.55–1.61 | Na₂PSe₃ · Na₂Se | NaSe₂ · Na₂PSe₃ | Na₃P · Na₂Se |

- Na 금속 전압에서 안정한 SE 는 없다 (p.166). Na₃PS₄ 의 0 V 산물은 Wenzel 등 2016 의 XPS 와 맞는다고 적는다.
- As · Sb 로 바꾸면 창이 좁아진다. 환원 쪽과 산화 쪽 모두 As · Sb 가 5+ 에서 3+ 로 환원되며 깨지기 때문이라고 푼다 (p.166).
- 셈한 창은 순환전압전류법으로 잰 창보다 훨씬 좁다고 저자가 적는다 (p.166).

### 3-2. ★ 음극 쪽 — ② 의 산물은 NaP 다

본문 p.169 는 *"all approaches predict Na3P and Na2S among the interfacial reaction products"* 라 적는다. Table S3 (p.S10) 의 Na \| Na₃PS₄ 칸은 **NaP · Na₂S** 이고 Na₃P 가 없다 `[본문]`. Na \| Na₃PSe₄ 도 NaP, Na \| Na₃AsS₄ 는 Na₃As 가 아니라 Na₃As₇ 이다.

**왜 그런가 `[카드 산술]`**: Table S2 의 전압 계단에 Na 흡수 수를 곱해 더하면 반응 에너지를 되살릴 수 있다. Na₃PS₄ (8 원자) + n Na 에서

| 산물 (Na₂S 와 함께) | n | 화학식당 (eV) | 원자당 (eV/atom) |
|---|---|---|---|
| P | 5 | −5.80 | −0.446 |
| Na₃P₁₁ | 5.27 | −6.11 | −0.460 |
| **NaP** | 6 | −6.58 | **−0.470** (가장 낮음) |
| Na₃P | 8 | −7.16 | −0.447 |

- 화학식당으로는 Na₃P 까지 가는 것이 가장 낮다. 식 (3) 이 **원자 수로 나누기 때문에** Na 를 덜 쓰는 NaP 가 최소가 된다. 그러니 접근끼리의 모순이 아니라 "가장 음인 원자당 값 하나" 를 싣는 규칙의 결과다. Na 가 남아도는 실제 음극에서는 ① 의 Na₃P 가 맞는 쪽이다 `[카드 해석]`.
- Fig. 4 에서 읽은 값은 −0.473 이다. −0.470 과 맞으므로 **축의 "eV" 가 원자당임이 확인된다.** Na₃SbS₄ (셈 −0.533 ↔ 판독 −0.536), Na₃PSe₄ (−0.552 ↔ −0.547) 도 맞고 산물도 표와 같다. Na₃AsS₄ 만 산물은 맞고 값이 0.05 어긋난다 (−0.590 ↔ −0.539 · 까닭은 모름).

### 3-3. 전극 | SE 의 ΔE 와 ΔV (Fig. 4 · 방전 양극) `[판독]`

칸 = ΔE (eV/atom · ±0.01) / ΔV (% · ±0.5).

| 전극 | NASICON | Na₃PS₄ | Na₃AsS₄ | Na₃SbS₄ | Na₃PSe₄ |
|---|---|---|---|---|---|
| NaCrO₂ | −0.01 / −3 | −0.17 / −2 | −0.01 / 0 | −0.01 / −1 | −0.17 / −2 |
| NaMnO₂ | −0.02 / −2 | −0.20 / +10 | −0.05 / +10 | −0.05 / +3 | −0.21 / +5 |
| NaFeO₂ | −0.02 / −1 | −0.22 / −2 | −0.05 / −4 | −0.03 / −2 | −0.23 / −3 |
| **NaCoO₂** | −0.03 / +3 | **−0.37 / +4** | −0.23 / +5 | −0.21 / −5 | −0.39 / 0 |
| **NaNiO₂** | −0.03 / +2 | **−0.58 / +3** | −0.49 / +9 | −0.48 / +3 | −0.57 / −1 |
| NaFePO₄ | 0 / 0 | −0.06 / −11 | −0.05 / −6 | −0.07 / −8 | −0.07 / −12 |
| Na₂FePO₄F | 0 / 0 | −0.05 / −11 | −0.04 / −6 | −0.06 / −9 | −0.05 / −12 |
| Na₃V₂(PO₄)₃ | 0 / −10 | −0.05 / −1 | −0.04 / 0 | −0.06 / 0 | −0.05 / −3 |
| Na₃V₂(PO₄)₂F₃ | 0 / −11 | −0.03 / −2 | −0.04 / −2 | −0.06 / −1 | −0.03 / 0 |
| Na₂Fe₂(SO₄)₃ | −0.03 / −9 | −0.15 / −8 | −0.11 / −10 | −0.12 / −11 | −0.29 / +1 |
| NaTiS₂ | −0.02 / +11 † | 0 / 0 | −0.02 / +6 | −0.02 / +6 | −0.02 / +9 |
| **Na** | −0.19 / −34 † | −0.47 / −18 | −0.54 / −15 | −0.54 / −17 | −0.55 / −14 |
| Na₂Ti₃O₇ | −0.01 / −8 | −0.05 / +8 | 0 / 0 | 0 / 0 | −0.05 / +6 |

† 색 눈금의 끝이라 더 클 수 있다.

- **층상 산화물 + Na₃PS₄ · Na₃PSe₄ 가 가장 나쁘다.** 까닭은 S · Se 가 O 와 자리를 바꿔 PO₄ 를 만드는 것이라고 적는다 (p.166).
- **As · Sb 로 바꾸면 덜 반응한다** 는 말은 다섯 층상 산화물 모두에서 맞다. 줄어드는 몫은 NaCrO₂ 에서 거의 다, NaNiO₂ 에서는 16–18 % 뿐이다. Na₃AsS₄ · Na₃SbS₄ 도 NaNiO₂ 와는 −0.5 eV/atom 쯤으로 크다.
- **폴리음이온 (PO₄) 양극은 −0.07 안**이다. SO₄ 양극은 그 사이다. *"|ΔV| < 2.5 %"* (p.167) 는 V 계 양극과 황화물 · 셀렌화물 SE 의 말이고 판독과 맞는다 (Na₃V₂(PO₄)₃ \| Na₃PSe₄ 만 −2.6 ± 0.5). NASICON 과는 −10 · −11 % 다.
- **ΔE 가 0 에 가까운 짝의 ΔV 는 뜻이 적다** `[카드 해석]`: NASICON \| Na₃V₂(PO₄)₃ 는 ΔE ≈ 0 인데 ΔV 가 −10 % 다. 반응이 일어날 힘이 없으면 부피도 바뀌지 않으니 두 지도를 함께 읽는다.
- **충전하면 ΔV 의 부호가 뒤집히는 양극이 있다** (Fig. S2): Na₃PS₄ 와 NaCoO₂ +3.9 → CoO₂ −10.9, NaMnO₂ +9.8 → MnO₂ −19.4 %. 본문은 *"larger volume changes"* 라고만 적는다 (p.167). NaFePO₄ 는 두 상태 모두 음수다. 충전 양극의 나머지 값은 `digitized.csv` 에 있다.

**② 의 산물 — Na₃PS₄ 와의 짝** (Table S3 · p.S7–S10) `[본문]`

| 전극 | 산물 |
|---|---|
| NaCrO₂ | NaCrS₂ · Na₃PO₄ |
| NaMnO₂ / MnO₂ | Na₃PO₄ · MnS · MnS₂ · Na₆MnS₄ / MnO · Na₂SO₄ · MnS₂ · NaMnPO₄ |
| NaFeO₂ | Na₃PO₄ · FeS₂ · FeS · Na₂S |
| NaCoO₂ / CoO₂ | Na₃PO₄ · Na₂SO₄ · Co₉S₈ · Na₂S / Na₂SO₄ · Co₉S₈ · Co₃S₄ · NaCoPO₄ |
| NaNiO₂ | Na₃PO₄ · Na₂SO₄ · Ni₃S₂ · Na₂S |
| NaFePO₄ / FePO₄ | Na₄P₂O₇ · FeP₂ · FeS₂ / NaPO₃ · FeP · FeS₂ |
| Na / Na₂Ti₃O₇ | NaP · Na₂S / Na₄TiP₂O₉ · Na₂TiS₂O · TiO₂ |

인산염은 층상 산화물 모두에서 나오고, 그 가운데 황산염까지 나오는 것은 NaCoO₂ · NaNiO₂ · CoO₂ · MnO₂ 다. (V · F · SO₄ 가 든 양극의 산물은 옮기지 않았다. TiS₂ · NaTiS₂ 칸은 비어 있다.)

### 3-4. ★★ 양극 쪽 AIMD — 무엇을 봤고 무엇은 추론인가

**저자가 적은 것** (p.168–169): Na₀.₅CoO₂ \| Na₃PS₄ 에서 1 ps 뒤부터 S–O (약 1.5 Å) 봉우리가 커지고 Co–S (약 2.2 Å) 가 또렷하다. P–O 1.5 Å 는 없다. P 를 품은 RDF 다섯 (Co–P · Na–P · P–S · P–O · P–P · Fig. S5) 을 근거로 Na₃P 가 유일한 다른 상이라고 *"may conclude"* 라 적고, P 가 Na₃P 로 환원된다고 *"may infer"* 라 적는다 (p.169).

**Fig. S5 를 다시 읽으면** `[판독 · 판마다 0–1 로 맞춘 상대 밝기 · 색 눈금 숫자가 없어 결합 수가 아니고 다른 판끼리는 크기를 견주지 않는다]`:

| 신호 (거리) | 충전 0–0.5 → 40–60 ps | 방전 0–0.5 → 40–60 ps | 견줄 곳: Na \| Na₃PS₄ 0–0.5 → 40–60 → 100–173 ps |
|---|---|---|---|
| S–O (1.3–1.8 Å) | 0 → **0.17** (0.5–1 ps 에 나타나 2–5 ps 에 멈춤) | 0 → **0** (69 ps 까지) | — |
| Co–S (2.0–2.5 Å) | 0.18 → 0.37 | 0.05 → 0.32 | — |
| P–O (1.2–1.8 Å) | 0 → 0 | 0 → 0 | — |
| P–S (1.8–2.3 Å · PS₄) | 0.44 → 0.40 | 0.43 → 0.41 | 0.48 → 0.42 → 0.40 |
| P–P (4.6–5.25 Å · Na₃P) | 0 → 0.01 | 0 → 0.01 | 0 → 0.01 → 0.04 |
| Na–P (2.6–3.0 Å · Na₃P) | 0.01 → 0.03 (2–5 ps 에 이미 0.05) | 0.01 → 0.05 (2–5 ps 에 이미 0.05) | 0.03 → 0.12 → 0.15 (2–5 ps 에는 0.04) |

- **S–O 결합과 PO₄ 의 없음은 그림이 받친다.**
- **Na₃P 는 그만큼 받치지 못한다.** 충전 양극에서 Na₃P 자리의 신호는 방전 양극과 다르지 않고, PS₄ 의 P–S 봉우리는 끝까지 가장 센 채 남는다. 양극 쪽 Na–P 어깨는 첫 5 ps 안에 생긴 뒤 자라지 않고, 음극 쪽은 끝까지 자란다. 같은 판의 주 봉우리 (약 3.4 Å) 에 견준 비로는 2–5 → 40–60 ps 에 음극 0.06 → 0.18 (100 ps 뒤 0.24), 충전 0.06 → 0.04, 방전 0.08 → 0.06 이다 `[판독]`. (P–P 로는 가르지 못한다. 충전 양극은 5–10 ps 의 0.00 에서 10–20 ps 의 0.01 로 올라 그대로이고, 음극도 40–60 ps 에 0.01 이다. 충전 쪽의 것은 따로 선 봉우리가 아니라 5.4 Å 위 신호의 끝자락이다. 비의 출발을 2–5 ps 로 잡은 것은 첫 2 ps 의 값이 작고 재는 법에 따라 흔들리기 때문이다.) 반응한 P 가 여덟 개 중 하나둘이면 묻힐 수 있으므로 "Na₃P 가 없다" 는 증거도 아니다 `[카드 해석]`.
- **지우기는 "남은 후보" 를 주지 "있다" 를 주지 않는다.** 저자가 안정하다고 한 Al₂O₃ \| Na₃PS₄ 의 기준상 목록 (Table S5) 에도 Na₃P 가 들어 있으니, 목록에 있다는 것만으로는 생겼다는 뜻이 아니다 (저자도 그 계면에 Na₃P 가 있다고는 적지 않는다). P–P 와 Co–P 의 짧은 결합이 없어서 P · NaP · Na₃P₁₁ · Co 인화물이 지워지는 것은 맞다. 같은 자료는 P 가 PS₄ 에 그대로 있는 것과도 맞는다 `[카드 해석]`.
- Tang 과 Ong 이 함께 쓴 2019 년 논문 (Banerjee · Tang 등, *ACS Appl. Mater. Interfaces* 11, 43138) 의 SI p.S9–S10 은 P–P 쌍을 RDF 견주기에서 **뺀다**. P 가 적고 (< 0.05) 거리가 길다 (> 3 Å) 는 까닭이다. 이 논문의 충전 계면도 P 는 211 개 가운데 8 개 (0.038) 다 `[카드 산술]`.
- **방전 양극에서는 S–O 가 보이지 않는다.** 저자는 *"the predicted phases are relatively consistent across the charged and discharged cathodes, with the main difference being the observed reaction rates"* 라 적지만 (p.170), 실린 시간 안에서 두 지도에 함께 보이는 것은 Co–S 다. 초록의 *"NaCoO2/Na3PS4 interface"* 는 S–O 에 대해서는 반쯤 충전한 Na₀.₅CoO₂ 의 말이다.
- **짧은 S–O 는 "안정한" 코팅 계면에도 있다**: Fig. S7 의 Al₂O₃ \| Na₃PS₄ 지도에 1.6–1.8 Å 의 S–O 가 처음 0.5 ps 부터 200 ps 까지, 2.2 Å 의 Al–S 가 처음부터, 2.3 Å 의 Al–P 가 약 5 ps 부터 있다 `[판독]`. 저자는 *"relatively stable, with little change in the RDFs of most bonds"* 라 적고 (p.169) 이 봉우리들은 말하지 않는다. S–O 와 Al–S 는 뚜렷이 자라지 않아 저자의 말과 맞고, Al–P 는 약 5 ps 에 새로 생긴 뒤 그대로다 (저자의 말은 "대부분의 결합" 이다). 처음 틈이 2.5 Å 였으니 (p.165) S–O 는 지도의 t = 0 앞에서 이미 생긴 겉면 결합으로 보인다. 가운데 거리는 여기서 1.6 → 1.76 Å 로 길어지고 충전 양극에서는 약 1.55 Å 에 머물러, 두 S–O 가 같은 것이라고 할 수는 없다. 짧은 S–O 가 있다는 것만으로 황산염이라 부르지 말고 거리와 배위수를 함께 봐야 한다 `[판독 · 카드 해석]`.

**PO₄ 가 안 보인 까닭으로 저자가 적은 것** (p.169–170 · 전부): (가) P 가 PS₄ 사면체 안에 들어 있어 바깥의 S 가 먼저 산화된다는 가설, (나) SO₄ 가 생긴 뒤 더 나아가는 반응이 없었음, (다) 모의 시간이 너무 짧을 수 있음, (라) 600 K · 20 ps 에서도 PO₄ 없음, (마) 모형의 전압이 평형 전압이 아니라 속도가 실제와 다를 수 있음 (긴 거리 전자 이동이 끼면 더), (바) XPS 로 확인되기를 바람.

**뒤의 논문은 다르게 나왔다**: 같은 2019 년 논문은 반쯤 충전한 Li₀.₅Ni₀.₈₉Co₀.₁₁O₂ \| Li₆PS₅Cl 을 거의 같은 설정 (300 K · 2 fs · Γ 점 · 스핀 없음 · 50 ps) 으로 셈해 **P–O (약 1.5 Å) 가 약 2 ps 부터** 보인다고 적는다. 알칼리 · 전이금속 · SE · 계면의 평균 절대 변형 (1.75 ↔ 6.63 %) 이 모두 달라 어느 것 때문인지 가를 수 없다. `xiao2019_…` 카드 (265 줄) 도 이 논문의 인화물 결과를 "실험 확인이 필요하다" 고 유보한 문장을 옮겨 두었다.

### 3-5. ★ 완충층 — Al₂O₃ 와 짝마다 견주면 (Fig. 5) `[판독 ±0.01 eV/atom]`

저자 (p.171): *"Sc2O3, SiO2, TiO2, ZrO2, and HfO2 all have chemical stability against thiophosphate SEs and TM oxide cathodes that is similar to or even better than that of the commonly used Al2O3"*.

| 산화물 | Na₃PS₄ | Na₃PSe₄ | 층상 산화물 다섯 | Na 금속 | Al₂O₃ 에 견줘 (18 짝 · 나음 / 비슷 / 못함) |
|---|---|---|---|---|---|
| **Al₂O₃** | 0 | 0 | 0 ~ −0.04 | −0.08 | — |
| **HfO₂** | 0 | 0 | 0 | 0 | 6 / 12 / 0 |
| ZrO₂ | −0.01 | −0.03 | 0 ~ −0.01 | −0.03 | 6 / 10 / 2 |
| Sc₂O₃ | **−0.07** | 0 | 0 | 0 | 5 / 10 / 3 |
| TiO₂ | −0.02 | −0.02 | −0.01 ~ −0.04 | −0.17 | 1 / 14 / 3 |
| SiO₂ | 0 | 0 | **−0.03 ~ −0.05** | −0.24 | 1 / 11 / 6 |
| (Nb₂O₅) | −0.07 | −0.10 | −0.06 ~ −0.08 | −0.40 | — |
| (ZnO) | −0.34 | −0.36 | 0 | −0.21 | — |

(비슷 = 차 0.01 eV/atom 안. 판독 오차가 ±0.01 이라 0.03 안의 차는 가르기 어렵다고 본다: ZrO₂ · TiO₂ 의 Na₃PS₄ 칸 0.01–0.02, SiO₂ 의 층상 산화물 칸 0.01–0.03 이 모두 그 안이다.)

- 저자의 *"similar to"* 를 0.07 eV/atom 까지로 읽으면 문장은 선다. ZnO · CdO 의 −0.3 ~ −0.5 에 견주면 모두 작다. 저자의 가장 센 추천은 HfO₂ 이고 (p.167 · 결론) 판독과 맞는다.
- 그러나 **Sc₂O₃ 의 Na₃PS₄ 칸 (−0.07) 은 추천에 들지 않은 Nb₂O₅ 의 같은 칸과 같은 크기**다. 이 문장을 "Al₂O₃ 보다 좋다" 로 줄이면 Sc₂O₃ (Na₃PS₄ 쪽 0.07) 에서 틀리고, 차가 0.03 안인 ZrO₂ · TiO₂ (티오인산 쪽) 와 SiO₂ (층상 산화물 쪽) 에서도 "좋다" 는 아니다. 저자도 전극과 SE 에 맞춰 골라야 한다고 앞에 적었고 (p.171), ZrO₂ 는 Na₃PSe₄ 와 반응성이 *"somewhat higher"* 하다는 단서를, SiO₂ 는 *"For the interface between polyanionic cathodes and SEs, SiO2 is another inexpensive and stable option"* 이라는 쓰임을 붙여 추천했다 (p.168).
- **저자가 적은 한계**: 완충층 속 Na 확산을 넣지 않았다 (p.171). 산물의 전자 전도, 층의 두께와 덮은 비율, 삼원 산화물도 다루지 않았다.

### 3-6. AIMD 모형 (Table S4 · Fig. S3)

| 계면 | 원자 수 | a × b × c (Å) | m (%) | ε̄ (%) | 본 시간 `[판독]` |
|---|---|---|---|---|---|
| Na₃PS₄ \| Na | 300 | 13.5 × 13.5 × 47.3 | 5.49 | 7.70 | 173 ps |
| NaCoO₂ \| Na₃PS₄ | 232 | 7.4 × 14.9 × 32.2 | 5.70 | 6.63 | 69 ps |
| Na₀.₅CoO₂ \| Na₃PS₄ | 211 | 〃 | 5.70 | 6.63 | 61 ps |
| Al₂O₃ \| Na | 150 | 8.9 × 9.5 × 28.3 | 2.30 | 5.03 | 200 ps |
| Al₂O₃ \| Na₃PS₄ | 184 | 9.1 × 9.8 × 30.8 | 5.39 | 7.57 | 200 ps |
| NaCoO₂ \| Al₂O₃ | 432 | 16.2 × 12.4 × 24.6 | 4.25 | 5.44 | 30 ps |
| Na₀.₅CoO₂ \| Al₂O₃ | 408 | 〃 | 4.25 | 5.44 | 30 ps |

- 양극 계면의 a 는 7.4 Å 라 RDF 의 7.4 Å 봉우리 (Na–Na · P–P · S–S) 는 **자기 자신의 주기 복사본**이다 `[카드 해석]`. 산물의 봉우리로 읽지 않는다.
- ③ 의 SE 는 입방 Na₃PS₄ (mp-985584 · E_hull 6 meV/atom), ① · ② 의 SE 는 정방 (mp-28782) 이다 (Table 2 · S1 · S5).

### 3-7. 판독 방법 · 오차

Fig. 4 · 5 는 PDF 에 박힌 원본 래스터의 칸 가운데 색을, Fig. S2 는 벡터 칸의 색을 같은 색 눈금에 맞춰 읽었다. 눈금의 양 끝은 Fig. S2 의 글자 자리로 정했다 (−0.70–0.00 eV · −34.0–+10.8 %). 같은 짝 25 개가 Fig. 4 와 S2 에 겹치며 0.001 eV/atom · 0.3 % 안에서 같다. Table S2 로 되살린 값과는 넷 중 셋이 0.005 안이다 (§3-2). **Fig. 5 는 눈금 숫자가 막대에 견줘 약 0.03 eV 왼쪽으로 밀려 있어** 막대의 양 끝을 −0.70 과 0 으로 두고 읽었다 (§11-6). RDF 지도는 색 눈금 숫자가 없어 판 안의 상대 밝기로만 쓴다. §3-4 의 "주 봉우리에 견준 비" 는 같은 판에서 2.6–3.0 Å 의 평균 밝기를 3.1–4.1 Å 안의 가장 밝은 0.2 Å 의 평균으로 나눈 값이다.

## 4. ★ 방법 — 조건 전부

| 항목 | 값 | 쪽 |
|---|---|---|
| 코드 · 범함수 | VASP · PAW · PBE | p.166 |
| 총에너지 | GGA 와 GGA+U 를 섞는 Materials Project 방식 · 520 eV · k 점 1000/(원자 수) 이상 · 스핀 있음 (강자성 고스핀에서 시작 · Co 는 저스핀) | p.166 |
| 자료 | Materials Project (미리 셈한 에너지와 부피) · pymatgen · 예측 상 뺌 | p.165–166 |
| 치환 구조 | Na₃AsS₄ · Na₃SbS₄ 는 정방 Na₃PS₄ 에서, Na₃PSe₄ 는 입방 Na₃PS₄ 에서 원소를 바꿈 | Table S1 |
| 계면 만들기 | 처음 간격 2.5 Å · 양극 면은 Wulff 꼴에 나오는 낮은 에너지 면 가운데 Na 통로가 열린 (10-10) · Na₃PS₄ (001) · Na (001) · Al₂O₃ (0001) · Stradi 등 2017 의 격자 맞춤 | p.165 · Table 2 |
| 맞춤 문턱 | 둘레의 비로 정의한 m < 6 % (식 4) · 평균 절대 변형 < 10 % (식 5) | p.165 |
| AIMD | 스핀 없음 · Γ 점 하나 · 2 fs | p.166 |
| 차례 | NpT 300 K · 1 atm (Langevin · 400 eV, O 가 있으면 600 eV) 로 부피가 2 % 안에 들 때까지 (보통 4 ps 안) → NVT 300 K (Nosé–Hoover · 280 eV, O 가 있으면 400 eV) | p.166 · Fig. S9 |
| 길이 | 전이금속이 있으면 30 ps 이상 · 없으면 160 ps 이상 (*"at least"*) | p.165 |
| 산물 판정 | E_hull < 20 meV/atom 인 기준상의 RDF 와 견줘, 있어야 할 봉우리가 없으면 지운다 | p.165 · p.168 |

- 스핀을 뺀 것은 비용 때문이고 핵심 결과에는 크게 영향이 없을 것으로 본다고 저자가 적는다 (p.166). 시험한 자료는 없다.
- **적혀 있지 않은 것**: U 값 (Materials Project 를 따른다고만) · 분산 보정 · 엔트로피 · 식 (3) 의 최소 x · RDF 그림의 t = 0 이 NpT 의 처음인지 NVT 의 처음인지 · 출발 배치를 바꾼 되풀이 · 배위수 · 600 K 계산의 그림.

### 4-1. ★ DEM 한계 · 소성 · 차원 · 탈압 (CURATOR 네 항목)

DEM 한계 문장: **말 없음**. 소성을 넣기 어려운 까닭: **말 없음**. 2D / 3D: **말 없음** (3D 주기 셀). 압력을 뺄 때: **없음**. 반응의 부피 변화가 틈 · 접촉 손실 · 응력 · 균열을 *"may cause"* 한다는 문장 (p.165) 이 가장 가깝다.

## 5. 결과와 논증의 흐름

1. **창** (§3-1): 다섯 SE 모두 Na 금속 전압에서 환원된다. 산화물이 가장 넓고 황화물, 셀렌화물 차례로 좁다.
2. **섞음 반응** (§3-3): 층상 산화물과 티오인산 · 셀레노인산의 짝이 가장 크게 반응하고, 폴리음이온 양극과 NASICON 은 작다. Na 금속은 모두와 반응한다. 충전하면 더 나빠지지만 차례는 대체로 남는다.
3. **완충층** (§3-5): 이원 산화물 가운데 HfO₂ 를 가장 앞에 놓는다. 이원으로 좁힌 까닭은 흔하고 다루기 쉬우며 ALD 로 두께를 맞출 수 있어서다 (p.170).
4. **AIMD** (§3-4): 음극 쪽은 열역학 · 실험과 맞고 (Na₂S · Na₃P), 양극 쪽은 P 의 행방이 어긋난다.
5. **논의**: 어긋남을 속도의 문제로 풀되 시간 · 전압의 유보를 달고, 세 접근을 함께 쓰라고 맺는다.

**용어 풀이** — **grand potential 상평형**: 한 원소 (여기서는 Na) 를 저장고와 마음대로 주고받게 두고 어느 상 묶음이 가장 낮은지 보는 셈. **pseudo-binary**: 두 물질의 섞은 비만 바꿔 가며 가장 잘 반응하는 점을 찾는 셈. **폴리음이온 양극**: PO₄ · SO₄ 처럼 산소가 강하게 묶인 덩이를 가진 양극. **E_hull**: 가장 안정한 상 묶음보다 얼마나 높은지.

## 6. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 ★ | 세 접근의 피라미드 | 계산 층을 설명할 때의 원전 그림 |
| Fig. 2 | 완충층이 있고 없는 전지의 계면 이름 (C/SE · SE/A · C/B · B/SE · B/A) | — |
| Fig. 3 | SE 다섯의 창 · Na₃PS₄ 의 상평형과 Na 흡수 계단 | 우리 Li 흡수 계단과 같은 꼴 |
| Fig. 4 ★ | 전극 × SE 의 ΔE · ΔV (방전) `[판독]` | 단순 산화물 ↔ 폴리음이온의 차 |
| Fig. 5 ★ | 산화물 12 종 × 활물질 · SE 18 종의 ΔE `[판독]` | 코팅 고르기의 "양쪽 다" 보기 |
| Fig. 6 | Na₃PS₄ \| Na 의 P–P · S–S RDF 시간 지도 | 지우기 절차의 본보기 |
| Fig. 7 ★ | 양극 \| SE 의 Na–Na · S–O · Co–S · P–O RDF (방전 · 충전) | S–O 있음 · P–O 없음의 근거 |
| Fig. 8 | Al₂O₃ 계면 셋의 Na–O RDF | — |
| Table 1 · 2 | 살핀 재료 · 계면에 쓴 구조와 면 | — |
| Fig. S1 | 나머지 네 SE 의 Na 흡수 계단 | — |
| Fig. S2 ★ | 충전 ↔ 방전 양극의 ΔE · ΔV `[판독]` | ΔV 의 부호가 뒤집히는 짝 |
| Fig. S3 | 계면 모형 일곱의 원자 구조 | — |
| Fig. S4 | Na₃PS₄ \| Na 의 RDF 여섯 `[판독]` | Na₃P 신호가 자라는 견줄 곳 |
| Fig. S5 ★ | NaCoO₂ \| Na₃PS₄ 의 RDF 열다섯 `[판독]` | Na₃P 결론의 근거 확인 |
| Fig. S6 · S8 | Al₂O₃ \| Na · NaCoO₂ \| Al₂O₃ 의 RDF | — |
| Fig. S7 ★ | Al₂O₃ \| Na₃PS₄ 의 RDF `[판독]` | "안정한" 코팅 계면의 S–O · Al–S · Al–P |
| Fig. S9 | NpT 의 압력과 부피 (약 4 ps) | — |
| Table S1 | 구조의 출처 (mp 번호) | — |
| Table S2 ★ | 전압 구간마다의 산물 | 창의 인쇄값 |
| Table S3 ★ | 접근 ② 의 산물 전부 | 평형 산물의 원자료 |
| Table S4 | 계면 모형의 크기와 어긋남 | 격자 맞춤의 자릿수 |
| Table S5 | RDF 기준 화합물 | RDF 를 견준 기준상 목록 (성격은 §11-3) |

## 7. 우리 DEM + MPM · DFT 와 비교

| 축 | 이 논문 | 우리 (공개된 비교 문서) | 견줄 수 있나 |
|---|---|---|---|
| 접근 ① 창 | Na₃PS₄ 1.16–2.49 V vs Na⁺/Na | Li₆PS₅Cl 1.717–2.256 V · Li₂ZrO₃ 0.05–3.40 V vs Li⁺/Li (MP2026) | **숫자로는 아니다** (기준 전극 · 물질 · hull 이 다름). 셈의 꼴은 같다 |
| 접근 ② 산물 | NaCoO₂ \| Na₃PS₄: Na₃PO₄ · Na₂SO₄ · Co₉S₈ · Na₂S | LiCoO₂ \| Li₆PS₅Cl: Li₃PO₄ · Li₂SO₄ · Co₉S₈ · Li₂S · LiCl (−0.3227 eV/atom) | **산물의 종류는 짝이 맞는다** (Na ↔ Li · Cl 만 더함). 값은 견주지 않는다 |
| 접근 ② 코팅 | 이원 산화물 \| Na₃PS₄ | Li₂ZrO₃ \| Li₆PS₅Cl −92 meV/atom (닫힌계 · 혼합물 원자당 · MP2026 · LZO 코팅 과제) | 아니다. 삼원 산화물이고 Li 계다 |
| 접근 ③ | 61–200 ps | 공개된 비교 문서에서 우리 코팅 계면의 결과를 찾지 못했다 | — |
| DEM · MPM | 입자 · 압력 · 기공 없음 | — | 아니다 |

**옮길 수 있는 경고 하나** `[카드 해석]`: 우리 닫힌계 산물 (Li₃PO₄ · 황산염 · 금속 황화물) 은 평형의 끝이다. 처음 수십 ps 에 어떤 결합이 먼저 생기는지는 이 셈이 말하지 않으며, 이 논문에서는 그 둘이 P 에서 어긋났다. 다만 LPSCl 계의 뒤 논문에서는 P–O 가 약 2 ps 부터 보여, 어긋남이 Li 계에서도 일어난다고 옮기지는 않는다.

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

### 8-1. ★★ Li 계로 옮길 수 있는 것 — 방법과 값

| | 옮길 수 있나 | 까닭 · Li 계의 자리 |
|---|---|---|
| **방법** 식 (1)–(3) | 예 | 원문도 Li 전지에 같게 쓸 수 있다고 적는다 (p.164). `zhu2016_…` · `richards2016_…` 가 Li 계의 같은 셈 |
| 반응 부피 변화 ΔV 셈과 부호 | 예 | 부호 (음 = 줄어듦) 를 따르고 분모 · 섞은 비를 함께 적는다 (이 논문은 안 적음) |
| 원자당 최소 하나만 싣는 규칙의 함정 | 예 | §3-2. Li 금속 \| SE 의 산물을 읽을 때 Li 가 남는 쪽을 따로 본다 |
| 격자 맞춤 문턱 (m < 6 % · ε̄ < 10 %) | 출발값으로만 | 5–8 % 의 변형을 견딘 모형이다. 뒤의 2019 년 논문은 1.75 % |
| RDF 지우기 · E_hull < 20 meV/atom | 조건부 | "지울 것" 에는 좋고 "있다" 의 증거로는 약하다 (§3-4). 자라는 봉우리 · 배위수 · 대조 계면을 함께 낸다 |
| **값** 전압 · ΔE · ΔV · 수 ps 의 순서 | **아니오** | Na 계 · 2017 년 무렵의 자료 |
| **경향** 층상 산화물 + 티오인산 → PO₄ 교환 | 예 (Li 계 카드가 따로 받침) | `zhu2016_…` 146 줄: LiCoO₂ \| Li₃PS₄ −405 meV/atom · Co₉S₈ · Li₂S · Li₂SO₄ · Li₃PO₄ · `richards2016_…` 126 줄 |
| **경향** 폴리음이온 양극이 덜 반응 · Ni 산화물이 가장 큼 | 예 (따로 받침) | `richards2016_…` 268 줄: LPSCl 의 섞음 몫 LiFePO₄ 0.00 · LiCoO₂ −0.13 · LiMnO₂ −0.20 · LiNiO₂ −0.33 eV/atom. 코팅에서도 폴리음이온이 양쪽 다 덜 반응 (`xiao2019_…` 103–104 줄) |
| **경향** 산화물 코팅의 SE 쪽 차례 | 차례는 비슷 · 값은 **아니오** | \| Na₃PS₄ (Fig. 5 판독 · eV/atom): SiO₂ 0 · Al₂O₃ 0 · ZrO₂ −0.01 · TiO₂ −0.02 · Sc₂O₃ −0.07. \| LPSCl (`sundar2025_…` 74–79 줄): 0 · −0.044 · −0.097 · −0.126 · −0.132. 둘 다 Al₂O₃ 가 ZrO₂ · TiO₂ · Sc₂O₃ 보다 덜 반응한다 (Na₃PS₄ 쪽 ZrO₂ · TiO₂ 의 차는 판독 오차 언저리다 · Nb₂O₅ 는 자리가 다르다). 저자의 "비슷하거나 낫다" 는 층상 산화물 양극까지 함께 본 말이고, 그 카드에는 양극 쪽 칸이 없어 그 문장이 Li 계에서 서는지는 여기서 말하지 않는다. 그 논문이 ZrO₂ 를 입힌 LPSCl 은 σ 가 1.26 → 0.12 mS/cm 로 줄었다 (122 줄). HfO₂ 는 그 카드에 없다 |

(이웃 카드의 값은 그 카드의 줄을 열어 옮겼고 그 원문은 다시 열지 않았다.)

### 8-2. 계획의 자리마다

| 이름 | 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0–5 · 후보 D0 · A′-0 · A · A′ · B · C · C′ · M0 · U0–U6 · R1–R7 | 없음 | 입자 · 접촉 · 압력 · 항복 |
| 단계 6 (탈압) | 없음 (반응 부피 변화의 부호 규약만 · 하중을 빼는 이야기가 아님) | 되돌아옴 |
| 단계 7 (수송) | 없음 | 계면상의 저항 · 두께 |
| 결과 전 대조 항목 | 없음 (계산 값이고 Na 계) | — |
| 흐름 밖: 계면 계산 | 세 접근의 이름 · 지우기의 약점 · 대조 계면을 함께 내야 한다는 것 | LPSCl 의 산물 순서 |

## 9. 적용 인사이트

1. **계면 산물을 적을 때 어느 접근의 답인지 붙인다**: "열린계 0 V", "닫힌계 원자당 최소", "300 K 수십 ps". 이 논문은 음극 쪽에서도 앞의 둘이 Na₃P ↔ NaP 로 갈린다.
2. **닫힌계 표에는 원자당 최소와 함께 전극이 남아도는 쪽 끝의 산물도 싣는다.** Li 금속 쪽은 특히 그렇다.
3. **RDF 로 산물을 말하려면 셋을 함께 낸다**: 시간에 따라 자라는 봉우리, 배위수 (S 둘레의 O 가 몇 개인지), 반응하지 않아야 할 대조 계면의 같은 지도. 이 논문의 S–O 는 첫째 (자라는 봉우리) 를 채우고, 같은 조건의 방전 계면에는 S–O 가 없어 (Fig. 7b) 견줄 곳도 있다. 배위수는 싣지 않았다.
4. **작은 셀에서는 a 길이의 가짜 봉우리를 먼저 지운다** (여기서는 7.4 Å).
5. **"Al₂O₃ 보다 낫다" 는 짝마다 말한다.** 황화물 쪽과 양극 쪽을 따로 적는다. Sc₂O₃ 는 층상 산화물 쪽에서 같거나 낫고 Na₃PS₄ 쪽에서 못하다.

## 10. 인용 가능 문장 (원문보다 세지 않게)

- "Tang *et al.* compared three levels of theory for solid–solid interfacial reactivity — an alkali-open grand-potential model, a pseudo-binary mixing model and explicit-interface AIMD — and recommended considering all three together."
- "In their 300 K AIMD of a half-desodiated Na₀.₅CoO₂|Na₃PS₄ interface, S–O contacts near 1.5 Å appeared within a few picoseconds, whereas no P–O contacts characteristic of PO₄ were found over the simulated tens of picoseconds; the authors note that the time scale may be too short and that the cell voltage was not at equilibrium."
- 저자의 문장: *"all three approaches have limitations, and the best results are obtained by considering the predictions from all three approaches"* (p.170).

## 11. ★ 원문 문제

### (가) 결론을 좁혀 읽어야 하는 것
1. **양극 쪽 Na₃P 의 자라는 봉우리가 실린 그림에서 읽히지 않는다** `[판독]` (§3-4 · P–P 자리의 0.01 은 가르기에 너무 희미하다). 결론은 P 가 든 RDF 에서 추론한 것이다 (*"we may conclude"*). 밝기 지도라 "없다" 는 증거는 아니다. 초록과 결론의 *"formation of SO4-containing compounds and Na3P is kinetically favored"* 에서 S–O 와 "PO₄ 없음" 은 그림이 받치고, Na₃P 는 덜 받친다.

### (나) 값을 옮길 때 조심
2. **"모든 접근이 Na₃P" (p.169) 는 접근 ② 의 표와 다르다.** Table S3 은 NaP 다. 원자당으로 나누는 규칙의 결과라 물리의 모순은 아니다 (§3-2).
3. Table S5 를 본문은 *"reference collection"* 이라 적지만 (p.165) 그림에 그린 후보 여럿이 빠져 있어 지우고 남은 목록처럼 보인다 `[카드 해석]`. Na₃PS₄ \| Na 에는 남은 다섯만 있고 Fig. S4 에 그린 NaP · P₂S₅ 등은 없다. 양극 쪽 목록에는 그림에 그린 Co 황화물이 빠져 있다. 목록에 없는 상이나 비정질 토막을 이 절차가 어떻게 다루는지도 말이 없다. 후보가 늘면 어려워진다는 것은 저자가 적는다 (p.170).
4. 방전 NaCoO₂ 계면에는 69 ps 까지 S–O 가 없다 `[판독]`. 저자는 두 충전 상태의 산물이 *"relatively consistent"* 하고 주된 차는 반응 속도라고 적는데 (p.170), 방전 쪽에 S–O 가 뒤늦게 생기는지는 이 자료로 알 수 없다 (§3-4).
5. 완충층 문장의 *"similar to or even better"* 는 짝마다 다르다 (§3-5). 저자의 "similar" 를 0.07 eV/atom 까지로 보면 틀린 말은 아니다.
6. **Fig. 5 의 눈금 숫자가 막대와 어긋난다**: 막대의 오른쪽 끝이 0 이면 숫자는 약 0.03 eV 씩 왼쪽에 있다 `[판독]`. 칸의 색을 숫자로 바로 읽으면 그만큼 밀린다. 눈금선은 없고, 글자 가운데로 재면 밀린 폭은 음수 눈금에서 약 0.04, 0.00 에서 약 0.03 eV 다. Fig. 4 · S2 는 밀리지 않았다.
7. 저자가 이미 밝힌 약점: 시간이 짧음 · 전압이 평형이 아님 · 셀이 작음 (p.169–170) · 스핀을 뺌 (p.166) · 예측 상을 뺌 (p.166) · Na 확산을 넣지 않음 (p.171). 비판으로 다시 세지 않는다.

### (다) 오타 수준
8. Table S4 의 C/B (f) 줄은 화학식이 [NaCoO₂]₄₂/[Na₃PS₄]₈ 로 찍혀 있다. 원자 수 432 와 맞는 것은 [NaCoO₂]₄₈/[Al₂O₃]₄₈ 이다 `[카드 산술]` (나머지 여섯 줄은 맞는다).
9. p.167 의 "NaFePO₄F" 는 Table 1 의 Na₂FePO₄F, p.165 의 "SO₄³⁻" 는 SO₄²⁻, p.169 의 "Figures S7–S9" 는 S6–S8 이다 (S9 는 부피 수렴 그림). p.166 의 (1) 에서 큰 양의 ΔV 로 든 NaCoO₂ · NaNiO₂ 는 Na₃PS₄ 와는 +3 ~ +4 % 이고 Na₃PSe₄ 와는 0 · −1 % 다 `[판독]`.

## 12. ★ 총설 카드 `banerjee2020_…` 의 전사를 원문과 대조

| 그 카드의 줄 | 그 카드의 말 (줄임) | 원문 | 판정 |
|---|---|---|---|
| 96 | 층상 산화물 (특히 NaNiO₂ · NaCoO₂) 이 Na₃PS₄ · Na₃PSe₄ 와 가장 크게 반응 | Fig. 4: −0.58 · −0.37 / −0.57 · −0.39 | 맞음 |
| 96 | 폴리음이온 양극은 작다 | PO₄ 양극은 −0.07 안. SO₄ 양극은 −0.11 ~ −0.29 (황화물 · 셀렌화물) | 일부 |
| 96 | SbS₄ 계가 PS₄ · PSe₄ 보다 안정 | 층상 산화물과의 짝에서만. PO₄ 양극과는 0.01–0.03 eV/atom 더 나쁘고, Na 금속과는 PS₄ 보다 나쁘다 (−0.54 ↔ −0.47) | 일부 |
| 96 | 눈금 −0.6–0 · per atom 표기 없음 | 눈금 숫자는 −0.6 까지, 막대는 −0.70 까지. 식 (3) 과 §3-2 의 셈으로 원자당 | 답이 나옴 |
| 205–207 | 세 접근의 이름 · 주는 것 | p.164–165 · p.169 | 맞음 |
| 221 | 캡션 70 ps · 그림 세로축 ≈ 60 ps | 방전 69 ps · 충전 61 ps `[판독 Fig. 7]`. 본문은 30 ps 이상이라고만 | 답이 나옴 |
| 221 | S–O 는 충전에서만, Co–S 는 둘 다 | Fig. 7b · c | 맞음 ("즉시" 는 0.5–1 ps) |
| 221 | Na–Na 결합은 충전 계면에서 사라진다 | 원문은 방전 계면에서 NaCoO₂ 의 Na–Na 가 남는다고 적는다 (p.168). 충전 계면의 넓은 분포는 첫 0.3 ps 부터 그렇다 `[판독]` | 일부 (반응으로 사라졌다고 읽지 않는다) |
| 221 | (P 이야기 없음) | PO₄ 없음 · Na₃P 결론이 이 논문의 핵심 | 빠짐 |
| 223 · 426 | functional · 온도 · 셀 · 앙상블이 없다 | §3-6 · §4 | 답이 나옴 |

## 13. 주의 / 한계 (over-claim 방지)

- ⛔ "황화물 SE 와 산화물 양극에서는 PO₄ 가 아니라 SO₄ 가 생긴다". 한 Na 계면의 처음 수십 ps 이고, 평형 산물에는 둘 다 있다.
- ⛔ "AIMD 가 Na₃P 의 생성을 보였다" (양극 쪽). 음극 쪽은 본문과 그림이 함께 받친다.
- ⛔ "Sc₂O₃ · SiO₂ · TiO₂ · ZrO₂ · HfO₂ 가 Al₂O₃ 보다 좋다". 저자의 말은 *"similar to or even better"* 이고 짝마다 다르다. 값을 LPSCl 로 옮기지 않는다.
- ⛔ ΔV 를 우리 셀의 부피 변화나 접촉 손실로. 완전히 반응한 섞음의 부피 비다.
- ⛔ 이 논문을 XPS 근거로 인용. 실험은 없다.

## 14. 더 볼 참고문헌 (서지는 원문 목록 그대로 · 카드 유무는 2026-12-28 `papers/` 확인)

| 원문 번호 | 서지 | 왜 | 카드 |
|---|---|---|---|
| 19 | Tian, Y.; Shi, T.; Richards, W. D.; Li, J.; Kim, J. C.; Bo, S.; Ceder, G. Compatibility Issues Between Electrodes and Electrolytes in Solid-State Batteries. Energy Environ. Sci. 2017, 10, 1150−1166. | 같은 Na 계의 계산 + 실험 · 예측 상을 넣은 판 | 없음 |
| 18 | Wenzel, S.; Leichtweiss, T.; Weber, D. A.; Sann, J.; Zeier, W. G.; Janek, J. Interfacial Reactivity Benchmarking of the Sodium Ion Conductors Na3PS4 and Sodium β-Alumina for Protected Sodium Metal Anodes and Sodium All-Solid-State Batteries. ACS Appl. Mater. Interfaces 2016, 8, 28216−28224. | Na \| Na₃PS₄ 산물의 XPS | 없음 |
| 53 | Sumita, M.; Tanaka, Y.; Ikeda, M.; Ohno, T. Charged and Discharged States of Cathode/Sulfide Electrolyte Interfaces in All-Solid-State Lithium Ion Batteries. J. Phys. Chem. C 2016, 120, 13332−13339. | Li 계 양극 \| 황화물 계면의 충전 상태 | 없음 |
| 36 | Stradi, D.; Jelver, L.; Smidstrup, S.; Stokbro, K. Method for Determining Optimal Supercell Representation of Interfaces. J. Phys.: Condens. Matter 2017, 29, 185901. | 격자 맞춤 방법 | 없음 |
| 29 · 30 · 35 | Zhu 2016 · Richards 2016 · Haruyama 2014 | — | 있음 |

## [미확인] 목록

1. ΔV 의 분모와 섞은 비 (원문에 말 없음).
2. 식 (3) 의 최소가 놓인 x (어느 표에도 없음).
3. RDF 그림의 t = 0 이 NpT 의 처음인지 NVT 의 처음인지.
4. S–O 의 배위수 (SO₄ 인지 SO · SO₂ 토막인지).
5. Table S5 의 성격 (본문의 말은 기준상 모음 · 내용은 지우고 남은 것처럼 보임).
6. Na \| Na₃AsS₄ 의 ΔE 가 Table S2 로 셈한 값과 0.05 eV/atom 어긋나는 까닭.
7. 600 K 계산의 자료 (글로만 적힘).

## 원문 대조 기록 (2026-12-28)

- 본문 11 쪽과 SI 22 쪽을 글자층과 쪽 그림으로 다 읽었다. Table S2 · S3 의 산물은 쪽 그림에서 옮겼다.
- 크롭 56 장을 모두 열어 봤다 (그림 17 · 표 15 · 식 5 · 근거 문단 19 · 도구 크롭을 다시 자른 것 27 · 새로 자른 것 29).
- 초록과 본문의 숫자가 다른 곳은 없다 (초록에 숫자가 없다). 어긋나는 말은 §11 에 적었다.
- 2019 년 논문의 내용은 그 본문 (43141 쪽) 과 SI (S9–S10 쪽) 를 직접 열어 옮겼다.

## 🔗 관련 카드

- 같은 셈의 Li 판: [`zhu2015_…`](zhu2015_esw_grand_potential_origin.md) · [`zhu2016_…`](zhu2016_first_principles_interface_stability_assb.md) · [`richards2016_…`](richards2016_interface_stability_pseudobinary.md) · [`miara2015_…`](miara2015_llzo_cation_dopants_cathode_interphases.md) · [`xiao2019_…`](xiao2019_cathode_coating_screening.md) · [`sundar2025_…`](sundar2025_oxide_coating_screening_lpscl.md)
- 명시적 계면: [`haruyama2014_…`](haruyama2014_space_charge_layer_oxide_cathode_sulfide_se.md) · [`haruyama2017_…`](haruyama2017_cation_mixing_co_diffusion_lco_lps.md) · [`guo2025_kinetic_…`](guo2025_kinetic_cathode_se_interface.md) · [`wang2026_interface_…`](wang2026_interface_stability_kinetics_sulfide_assb.md)
- 이 논문을 옮긴 총설: [`banerjee2020_…`](banerjee2020_interfaces_interphases_assb_review.md) · [`li2026_na_…`](li2026_na_sulfide_halide_interface_review.md) · [`gao2026_sib_…`](gao2026_sib_electrolyte_ai_review.md) · [`sagagi2026_…`](sagagi2026_na_ssb_defect_interface_engineering_review.md)

## 🗨️ Q&A 로그

**Q1. 세 접근 가운데 하나만 고르라면?**
묻는 것에 따라 다르다. SE 하나가 어느 전압에서 견디는지는 ①, 어느 짝이 크게 반응하고 끝에 무엇이 남는지는 ②, 무엇이 먼저 생기는지는 ③ 이다. 저자는 하나만 쓰지 말라고 적는다. 우리 코팅 비교에는 ② 를 먼저 하고, 산물의 순서가 중요한 짝에만 ③ 을 쓰는 순서가 맞다 `[카드 해석]`.

**Q2. 그러면 LPSCl | NCM 에서 Li₃PO₄ 는 안 생기나?**
이 논문으로는 말할 수 없다. 평형 셈 (`zhu2016_…` · 우리 셈) 은 Li₃PO₄ 를 준다. Tang 과 Ong 이 함께 쓴 2019 년 AIMD 는 반쯤 충전한 Ni–Co 산화물 | Li₆PS₅Cl 에서 P–O 를 약 2 ps 부터 본다.

**Q3. ③ 이 "가장 현실적" 이라면 ② 를 버려도 되나?**
아니다. 저자가 *"most realistic"* 이라 적으며 바로 작은 셀과 짧은 시간을 단다 (p.169). 61 ps 에 안 보인 것이 끝까지 안 생긴다는 뜻이 아니다.

**Q4. Na | Na₃PS₄ 의 산물은 NaP 인가 Na₃P 인가?**
Na 가 충분하면 Na₃P 다 (0–0.29 V · Table S2). ② 의 표에 NaP 로 적힌 것은 원자당으로 가장 낮은 섞은 비를 골랐기 때문이다 (§3-2).

**Q5. LZO 코팅에 이 논문의 ZrO₂ 줄을 써도 되나?**
안 된다. ZrO₂ 는 이원이고 LZO (Li₂ZrO₃) 는 삼원이며, 상대도 Na 계다. LPSCl | Li₂ZrO₃ 는 `xiao2019_…` 의 −88 과 우리 −92 meV/atom 이 같은 양의 자리다.
