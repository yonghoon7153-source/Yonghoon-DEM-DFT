<!-- digest 표준 양식 확장 (paper-level STANDALONE). ★ = 우리 물음과 바로 닿는 항목.
     본 카드 = wei2023_linbo3_coating_cutoff_voltage_lco_argyrodite.md (LiNbO₃ + 아지로다이트 실험) 의 절 꼴을 줄였다.
     쪽 표기 = PDF 쪽 p.1–8 (= 인쇄 43138–43145).  SI 는 S-쪽 (= PDF 쪽 · 22 쪽). -->
# NCA | Li₆PS₅Cl 계면 그림들의 원전 — 충전한 NCA 를 SE 와 갈아 섞으면 Ni₃S₄ · LiCl · Li₃PO₄ 가 보이고, LiNbO₃ (평균 5 nm) 를 입힌 NCA 의 XRD 에는 새 봉우리가 보이지 않는다 (검출되지 않음이지 반응 없음이 아니다). SE 는 이와 따로 첫 충전에서 스스로 산화되고 그 뒤 잦아든다 — Banerjee · Tang · … · Ong · Meng (ACS Appl. Mater. Interfaces 2019)

> **N-331** · 정독 415 · slug `banerjee2019_nca_lpscl_interface_linbo3_coating_decoupled_reactions_dft_aimd` · 이름표 [Banerjee19NCA] · DOI `10.1021/acsami.9b13955` · type `exp + DFT (닫힌계 혼합 반응 에너지 · grand potential 창) + AIMD (절반 충전 계면 · 300 K · 50 ps)` · PDF `71._Revealing_Nanoscale_Solid-Solid_Interfacial_Phenomena_…pdf` (본문 8 쪽) + `71._Sup_…pdf` (SI 22 쪽) · digested `2026-12-28` · 듀엣2 · status ✅
> elements: Li, P, S, Cl, Ni, Co, Al, O, Nb, Ti, Zr, La, Si, N, In
> methods: DFT, AIMD, ESW, XRD, Raman, XPS, XAS, EIS, cryo-STEM
>
> **저자**: Abhik Banerjee† · Hanmei Tang† (공동 1저자) · **Xuefeng Wang\*** · Ju-Hsiang Cheng · Han Nguyen · Minghao Zhang · Darren H. S. Tan · Thomas A. Wynn · Erik A. Wu · Jean-Marie Doux · Tianpin Wu · Lu Ma · George E. Sterbinsky · Macwin Savio D'Souza · **Shyue Ping Ong\*** · **Ying Shirley Meng\*** (UC San Diego · Argonne) — *ACS Appl. Mater. Interfaces* **11**, 43138–43145 (2019) · 접수 2019-08-05 · 승인 · 게재 2019-10-23 · 연구비 LG Chem · Shell 등 `[본문 p.1 · p.7–8]`. DFT 와 AIMD 는 Tang (Ong 지도) 이 했다 (p.7).
> **이름이 비슷한 다른 논문**: 같은 1저자 (Abhik Banerjee) 의 2020 년 총설 [`banerjee2020_…`](banerjee2020_interfaces_interphases_assb_review.md) [Banerjee20Rev] 은 이 논문의 그림 넷을 다시 실은 다른 논문이다 (§5-7). [`banerjee2019_tunneling_tlm_…`](banerjee2019_tunneling_tlm_parallel_nanoscale_contacts.md) (*Sci. Rep.* 2019 · 나노 접촉의 터널 저항) 은 성과 해만 같고 주제가 다르다.
> **이웃 카드**: [`wei2023_…`](wei2023_linbo3_coating_cutoff_voltage_lco_argyrodite.md) (LiNbO₃ · 전압 상한) · [`kim2025_lto_…`](kim2025_lto_pald_conformal_coating_nca.md) (NCA 의 LTO 코팅 · 이 논문을 LTO 창의 근거로 듦) · [`xiao2019_…`](xiao2019_cathode_coating_screening.md) · [`zhu2015_esw_…`](zhu2015_esw_grand_potential_origin.md) · [`zhu2016_…`](zhu2016_first_principles_interface_stability_assb.md) · [`richards2016_…`](richards2016_interface_stability_pseudobinary.md) · [`koerver2017_…`](koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate.md) · [`lu2024_lowtemp_…`](lu2024_lowtemp_assb_li2zro3_interface.md) (Li₂ZrO₃ 코팅 실험).
> **표지**: `[본문]` 인쇄된 값 (SI 포함) · `[판독]` 그림의 원 래스터에서 눈금을 맞춰 읽은 값 · `[카드 산술]` · `[카드 해석]` · `[미확인]` 원문에 없음. 그림은 모두 래스터다 (벡터 없음).
> **이름**: LPSCl = Li₆PS₅Cl (SE) · NCA = 이름값 LiNi₀.₈₅Co₀.₁Al₀.₀₅O₂ · LNO = LiNbO₃ · **oLPSCl** = 산화된 LPSCl (마른 산소에 두어 만든 것, 또는 섞음에서 생긴 것) · E_rxn = 두 상을 섞었을 때의 반응 에너지 (원자당) · **x_atom** = 이 카드가 쓰는 원자 몫.
> **판독 원자료**: `litdb/figures/banerjee2019_nca_lpscl_interface_linbo3_coating_decoupled_reactions_dft_aimd/digitized.csv` (147 행 · Fig. 2 · 5 · 6 · 7 · S1b · S4 · S6 · S7 · S10) · 크롭 46 장 — `figures.json`.

---

## 0. 결론 먼저 — 우리 질문에 대한 답

**한 문장**: **총설에 다시 실린 NCA–LPSCl 그림들의 원전이 맞다.** 이 논문은 양극 계면의 두 일을 갈라 보인다. ① NCA 와 SE 를 갈아 섞는 것만으로 일어나는 화학 반응은 LNO 코팅으로 크게 줄고, ② SE 자신의 전기화학 산화는 코팅이 있어도 첫 충전에서 일어난 뒤 잦아든다.

| 우리 질문 | 답 | 자리 |
|---|---|---|
| NCA–LPSCl 계면 현상의 원전인가 | 맞다. 총설 Fig. 14 · 17 · 18a · 33 은 이 논문의 Fig. 3 · 8 · 4a · S14 다 | §5-7 |
| 반응하면 무엇이 생기나 | Ni₃S₄ · LiCl · Li₃PO₄ + 이름을 못 붙인 상 (XRD · Raman), 산소가 들어간 oLPSCl. 계산이 함께 낸 Li₂S · Li₂SO₄ 는 보지 못했다 | Fig. 3 · 5 · p.3–4 `[본문]` |
| LNO 를 입히면 반응이 없나 | **그렇게는 말할 수 없다.** 크게 줄어드는 것은 맞다: XRD 에 새 봉우리가 없고, Raman 의 Ni₃S₄ · Li₃PO₄ 봉우리 (이 시료를 씻었는지는 안 적힘) 와 cryo-STEM 의 가장자리 띠도 보이지 않는다 (§5-2). 그러나 충전한 LNO 시료의 Raman 봉우리는 맨 LPSCl 보다 약 5–6 cm⁻¹ 낮은 쪽 (oLPSCl 쪽) 에 있고 (§11-1), 계산에서도 LNO–LPSCl 은 −0.12 ~ −0.16 eV/atom 으로 0 이 아니다 | Fig. 3 · S14 · Fig. 5a `[판독]` · Fig. 4a · 8 |
| 총설 Fig. 18a 의 "f.u." 는 무엇인가 | **NCA 원자 108 개 단위 (Li₂₇Ni₂₃Co₃AlO₅₄) 와 LPSCl 13 원자 단위를 섞은 것**으로 읽으면 두 그림이 맞는다. 원전은 처음부터 eV/atom 으로 그렸다 | §3-3 `[카드 산술]` |
| LNO 는 NCA 보다 "한 자릿수" 덜 반응하나 | 원자당으로는 약 4 배 (−0.47 ↔ −0.12), 표 (Fig. 8) 의 −0.16 으로는 약 3 배다 | §11-2 |
| Li₂ZrO₃ 값이 있나 | 있다 (총설 표에는 빠져 있던 행). E_rxn 은 NCA 와 0, LPSCl 과 −0.13 eV/atom, 창 0.34–3.41 V | Fig. 8 `[본문]` |
| LTO 창 "1.75–4.25 V" 의 출처인가 | 아니다. 이 논문의 값은 **1.75–3.71 V** 이고 4.25 라는 수는 본문 · SI 어디에도 없다 | Fig. 8 · 글자 찾기 |
| SE 의 산화는 정말 멈추나 | SE + 탄소 셀은 첫 충전 뒤 방전도 둘째 충전도 0 이다. 셀 용량은 100 회에 86 % 남는다 `[판독]`. 회차마다 잰 저항은 없다. 방전 0 은 하한 2.3 V 가 Tan 2019 의 황 환원 구간 (2.2–1.3 V) 보다 높은 탓일 수 있고, 둘째 충전 0 은 안 풀렸다 `[카드 해석]` | Fig. 6b · 요약 그림 · 7d |

⛔ **떼면 안 되는 한정어**
1. **섞음 시험은 셀이 아니다.** 액체 셀에서 4.3 V 로 충전한 NCA 를 LPSCl 과 막자로 15 분 넘게 갈았다. 저자가 *"to exaggerate the chemical reaction"* 이라고 적었다 (S-2).
2. **혼합 반응 에너지는 방전 상태 (Li₁) 의 NCA** 로 셈했다 (S-7 · Table S1). 충전한 NCA 의 반응 에너지는 이 논문에 없다.
3. LNO 의 두께 (평균 5 nm) 와 양 (2 wt%) 은 **한 가지뿐**이다. 두께의 효과는 이 논문에서 알 수 없다.
4. 셀 임피던스는 첫 충전 뒤 한 번이고, 두 전극과 SE 층을 가르지 않은 값이다.
5. 셀 용량은 한 셀씩의 값으로 읽힌다. 되풀이 수는 적혀 있지 않다.

**절대값을 옮겨도 되나**: 재료 조합 (NCA + LPSCl + LNO) 은 우리 양극 (NCM + LPSCl) 과 가깝다. 그러나 셀의 활물질이 고체 부피의 17–20 % 뿐이라 `[카드 산술 · §3-1]` 용량 · 율속 · 저항을 우리 전극의 기준으로 옮기지 않는다. 반응 에너지는 같은 잣대라도 연구 사이에 크게 갈려 (§7) 순서만 쓴다.

---

## 0-1. ★ 고른 의도 대조

받을 목록 71번의 까닭: *"NCA–LPSCl 계면 현상의 원전 (리뷰 그림들의 출처)."*

| 의도의 문장 | 판정 | 원문이 준 것 · 위치 |
|---|---|---|
| NCA–LPSCl 계면 현상의 원전 | **채움** | 섞음 시험 (Fig. 3 · 5 · S7–S9), 혼합 반응 에너지 (Fig. 4a · S10 · Table S1), AIMD (Fig. 4b · 4c · S12), cryo-STEM (Fig. S14) 이 모두 이 논문의 자료다 |
| 리뷰 그림들의 출처 | **채움** | 총설 Fig. 14 ← Fig. 3 · Fig. 17 ← Fig. 8 · Fig. 18a ← Fig. 4a · Fig. 33 ← Fig. S14. 다만 Fig. 17 과 18a 는 원전과 행 · 축이 다르다 (§5-7) |
| (가리킨 카드의 물음) Fig. 18a 의 f.u. 는 무엇인가 | **채움** | Table S1 의 원소 균형으로 답이 나온다 (§3-3) |
| (가리킨 카드의 물음) NCA 충전 상태 · AIMD 조건 · 4.25 V | **채움** | 혼합 계산은 방전 상태 · AIMD 는 절반 충전 · 4.25 V 는 없음 |

⇒ **의도 대조: 채움.**

---

## 0-2. ★ 꼭 뽑을 숫자

**정의부터.** 용량은 활물질 (NCA) 1 g 당이고 Fig. 6b 만 LPSCl 1 g 당이다. 전압은 Li/Li⁺ 기준이다 (음극 Li₀.₅In 은 0.62 V). 임피던스는 셀 전체의 Ω 이고 넓이로 나누거나 곱하지 않은 값이다. 반응 에너지는 섞인 두 상의 원자 수로 나눈 eV/atom 이다 (식 S1). 성형 압력은 만들 때의 값이고, 순환하는 동안의 적층압과 기공은 적혀 있지 않다.

| 묶음 | 양 | 값 | 표지 · 위치 |
|---|---|---|---|
| **7 양극 계면 · 코팅** | 코팅 조성 · 양 | LiNbO₃ (비정질) · 2 wt% | p.3 `[본문]` |
| | 두께 | 평균 5 nm (그림 한 장의 폭 5.5–9.5 nm `[판독]`) | p.3 · Fig. 2c · S6 |
| | 만드는 법 | Li · Nb 에톡사이드를 마른 에탄올에 녹임 → NCA 를 넣고 1 시간 저음 → 회전 증발 → 450 °C 1 시간 → 100 °C 진공 하룻밤. 열처리 분위기는 안 적힘 | S-2 `[본문]` |
| | 첫 방전 용량 (0.1 C) | 맨 NCA **71** ↔ LNO–NCA **147** mAh/g | p.2 `[본문]` |
| | 첫 충전 용량 · 효율 | 149.8 → 47 % ↔ 217.5 → 68 % | Fig. 2a `[판독 ±1]` · `[카드 산술]` |
| | 액체 셀 (LNO–NCA · C/10) | 충전 189.4 · 방전 159.6 mAh/g | Fig. 6a · S2 `[판독 ±1]` |
| | 율속 (LNO–NCA) | 0.1 / 0.2 / 0.5 / 1 / 2 C = 148 / 130 / 101 / 67 / 32 mAh/g | Fig. S4 `[판독 ±1]` · 구간 평균 (0.1 C 는 첫 점) |
| | 율속 (맨 NCA) | 0.1 C 75 → 69 · 0.2 C 45 → 31 · 0.5 C 부터 0 | Fig. S4 `[판독]` |
| | 계면 저항 (첫 충전 뒤) | 저주파 끝에서 고주파 끝까지: 맨 NCA ≈ 1,400 · LNO–NCA ≈ 310 Ω (4.5 배) | Fig. 2b 안 그림 `[판독 ±20]` |
| | 잰 조건 | Li₀.₅In 에 견줘 3.675 V (= 4.295 V vs Li) 까지 충전하고 그 전압을 유지한 채 · 10 mV · 10⁶–10⁻² Hz | S-3 `[본문]` |
| | 유지율 (C/3.5) | 본문 93 % at 100 cycles ↔ 그림은 처음 ≈ 104, 100 회 89 mAh/g (86 %) | p.7 · Fig. 7d `[판독 ±1]` · §11-5 |
| | 계면 반응물과 본 방법 | Ni₃S₄ · LiCl · Li₃PO₄ (XRD · Raman), P₂Sₓ · P–O · Ni₃S₄ 또는 NiS₂ (XPS), oLPSCl (Raman · XRD) | §5-2 · 5-3 |
| | 산화된 SE 의 전도도 | LPSCl 1.03 mS/cm ↔ oLPSCl 10⁻⁶ S/cm | p.2 · p.6 `[본문]` · §11-6 |
| | 계산의 기준 상태 | 방전 상태 NCA (LiNi₀.₈₅Co₀.₁₁Al₀.₀₄O₂) · 닫힌계 · 0 K · PBE (+U) · Materials Project 와 같은 설정 | S-6 · S-7 |
| | 반응 에너지 | NCA–LPSCl 최저 −0.472 · LNO–LPSCl 최저 −0.120 · LNO–NCA −0.0145 eV/atom | Fig. S10 `[판독 ±0.003 · ±0.002 · ±0.0003]` |
| 1 압력을 뺄 때 | 성형 압력 | SE 층과 복합체 360 MPa · Li₀.₅In 144 MPa · Li 금속 셀은 20 MPa. 유지 시간 · 되돌아옴 · 기공 없음 | S-3 · S-4 `[본문]` |
| 2 항복 · 경도 · 크리프 | — | 없음 | — |
| 3 활물질이 지는 하중 | — | 없음 | — |
| 4 MPM 접촉 | — | 없음 | — |
| 5 입계 · 파괴 | — | 없음. 반응의 부피 변화 ΔV 만 있다 (Fig. 8 · 저자: 줄면 빈틈, 늘면 변형 · S-8) | §3-4 |
| 6 점착 · 가루 코팅 | — | 없음 (NCA 입경 · 비표면적도 안 적힘) | — |

---

## 1. 한 줄 요약

양극을 액체 셀에서만 충전하고 SE 는 탄소와만 충전해, 섞여 보이던 두 반응 (NCA 와 SE 의 화학 반응 · SE 자신의 산화) 을 따로 살폈다. LNO 5 nm 는 앞의 것을 크게 줄이고, 뒤의 것은 첫 충전에서 끝난다고 본다. DFT 는 코팅 여덟 가지를 같은 잣대로 견주고, AIMD 는 절반 충전한 계면에서 P–O · 금속–S · S–S 결합이 생기는 것을 보인다.

## 2. 메타

| 항목 | 내용 |
|---|---|
| 계 | NCA (Toda) · Li₆PS₅Cl (볼밀 합성) · LiNbO₃ 코팅 · Li₀.₅In 음극 (일부 Li 금속) |
| 묻는 것 (p.1) | LNO 코팅이 하는 일의 정확한 기전. 양극 계면의 화학 반응과 SE 의 전기화학 분해가 함께 일어나 갈라 보기 어렵다 |
| 방법 | 정전류 충방전 · EIS · CV · GITT · XRD (모세관) · Raman · XPS · S K-edge XAS · (cryo-)STEM/EDS · DFT · AIMD |
| 저자의 답 | 두 현상이 첫 충전에서 일어나 계면을 안정하게 만들고 오래 돌게 한다 (p.1) |

---

## 3. 핵심 수치 ★

### 3-1. 셀 — 옮기기 전에 볼 조건

| 항목 | 값 | 위치 |
|---|---|---|
| 복합체 비 (NCA : LPSCl : 탄소) | 본문 **11 : 16 : 1** ↔ SI **10 mg : 16 mg : 1 mg** | p.2 · S-3 `[본문]` |
| 질량 % | 39.3 : 57.1 : 3.6 ↔ 37.0 : 59.3 : 3.7 | `[카드 산술]` |
| 활물질의 고체 부피 몫 | 17–20 vol% (NCA 4.8 · 탄소 2.0 · LPSCl 1.64 또는 1.86 g/cm³ 로 둠) | `[카드 산술]` |
| 복합체 양 · 지름 | 10 mg · 13 mm → NCA 2.8–3.0 mg/cm² · 147 mAh/g 이면 0.41–0.44 mAh/cm² | S-4 `[본문]` · `[카드 산술]` |
| 전압 · 율속 | 2.5–4.3 V · 1 C = 180 mA/g · 상온 | S-4 · p.2 |
| SE 층의 양 · 적층압 · 탄소 종류 (셀) | 적혀 있지 않음 | `[미확인]` |

같은 연구실의 뒤 논문 `doux2020_pressure_effects_sulfide_se_jmca` 도 LNO 2 wt% 를 입힌 Toda NCA 를 11 : 16 : 1 로 섞었고, 조성을 LiNi₀.₈₀Co₀.₁₅Al₀.₀₅O₂ 로 적는다 (그 카드 68 · 153 줄). 이 논문도 Fig. 3a 안의 글자는 LiₓNi₀.₈Co₀.₁₅Al₀.₀₅O₂ 이고 본문과 SI 는 LiNi₀.₈₅Co₀.₁Al₀.₀₅O₂ 다. 어느 쪽이 실제 가루인지는 `[미확인]`.

### 3-2. 셀 용량 — 같은 이름의 셀이 그림마다 조금씩 다르다 `[판독 ±1 mAh/g]`

| 그림 | 맨 NCA 충전 → 방전 | LNO–NCA 충전 → 방전 |
|---|---|---|
| Fig. 2a (0.1 C) | 149.8 → 71 | 217.5 → 147.5 |
| Fig. 2b (첫 충전 뒤 쉬게 함) | 174 → — | 218 → — |
| Fig. S4 (첫 회 · 0.1 C) | 158 → 75 | 217.5 → 148 |
| Fig. 6a (*"at the first cycle"*) | — | **152.7** → 147 |

- Fig. 2b 의 충전 끝은 4.35 V 로 읽힌다. 전류를 끊은 뒤 그림 오른쪽 끝에서 맨 NCA 는 4.05 V, LNO–NCA 는 4.26 V 다.
- 색이 그림마다 다르다. Fig. 2a 는 **빨강이 맨 NCA**, Fig. 2b 는 **빨강이 LNO–NCA** 다.
- GITT 의 순간 전압 강하는 맨 NCA 0.15 · 0.40 V, LNO–NCA 0.01 V 다 (Fig. S5 에 인쇄 · 100 µA 1 시간).

### 3-3. ★★ 혼합 반응 에너지와 "f.u." 의 정체

**Table S1 의 Ratio x 는 화학식 단위의 몫이고, Fig. 4a · S10 의 x 는 원자의 몫이다** `[카드 산술]`. 원문은 이 차이를 적지 않는다. 확인한 길은 이렇다.

1. Table S1 의 생성물을 x 로 나눠 NCA 한 단위의 원소 수를 되살리면 **Li₂₇Ni₂₃Co₃AlO₅₄ (108 원자)** 다. 17 줄 모두 다섯 원소와 P · S · Cl 의 균형이 0.004 안에서 맞는다. 27 로 나누면 LiNi₀.₈₅Co₀.₁₁Al₀.₀₄O₂ 로 S-7 의 조성과 같다.
2. LPSCl 을 13 원자로 두고 x_atom = 108x / (108x + 13(1 − x)) 로 바꾸면 Fig. S10a 의 점 자리와 맞는다. 겹치지 않은 점은 0.001 안, 겹친 점은 0.005 안이다. LNO (5 원자) 는 0.001 안, LNO–NCA 는 0.7135 ↔ 0.7144 다.
3. 총설 Fig. 18a 는 세로축이 eV/f.u. 다. 섞인 단위의 원자 수 (13 번 점에서 47.5) 를 원전의 −0.431 eV/atom 에 곱하면 **−20.5 eV @ x = 0.364** 이고, 총설 카드가 읽은 "≈ −21 eV/f.u. @ x ≈ 0.37" 과 맞는다.

| 번호 | x (화학식) | x_atom | E (eV/atom `[판독]`) | 생성물 (Table S1 · 계수 생략) |
|---|---|---|---|---|
| 1 | 0.0709 | 0.388 | −0.439 | Li₃PO₄ · Co(NiS₂)₂ · NiS₂ · LiCl · LiAl₅O₈ · **Ni₃S₄** · Li₂S |
| 2 | 0.0714 | 0.390 | 1 과 겹침 | 1 과 같고 LiAlO₂ 로 바뀜 |
| 3 | 0.0774 | 0.411 | −0.452 | Li₃PO₄ · Co(NiS₂)₂ · Li₂SO₄ · LiCl · **Ni₃S₄** · LiAlO₂ · Li₂S |
| 4 · 5 | 0.0907 · 0.0992 | 0.453 · 0.478 | −0.460 · −0.465 | Ni₃S₄ 가 Ni₉S₈ · Ni₃S₂ 로 바뀜 |
| 6 · 7 | 0.1071 · 0.1143 | 0.499 · 0.517 | −0.467 · −0.470 | Ni₃S₂ · Co₂NiS₄ → Co₉S₈ |
| **8** | **0.1212** | **0.534** | **−0.472 (최저)** | Li₃PO₄ · Li₅AlO₄ · Ni₃S₂ · Co₉S₈ · Li₂SO₄ · LiCl · Li₂S |
| 9 | 0.1770 | 0.641 | −0.470 | Li₂S 가 사라지고 Li₂O 가 나옴 |
| 10–14 | 0.2985–0.3670 | 0.780–0.828 | −0.445 ~ −0.431 | Ni 금속이 나옴 |
| 15–17 | 0.5333–0.6667 | 0.905–0.943 | −0.280 ~ −0.192 | NiO 가 나옴 |

- **Ni₃S₄ 는 1–3 번에서만 나온다.** 저자도 "LPSCl 쪽에 가까울수록 (1–3 번)" 이라고 적는다 (p.4). 실험의 섞음 비 11 : 16 (질량) 은 x_atom 0.37 이라 `[카드 산술]` 첫 꺾임 (0.388) 바로 왼쪽이다. 그러니 이 비에서 평형 생성물은 1 번 조합 + 남은 LPSCl 조금이고, XRD 가 Ni₃S₄ 를 본 것과 맞는다 (계산은 방전 상태 NCA · 실험의 뚜렷한 봉우리는 충전 NCA).
- **LNO–LPSCl** (Table S2): 최저 −0.120 (2 번 · x_atom 0.339). 생성물은 NbS₂ · Li₃NbS₄ · LiCl · Li₃PO₄ · S 다. **LNO–NCA** (Table S3 · Fig. S10c): −0.0145 (x_atom 0.714). 생성물은 Li(NiO₂)₂ · LiCoNiO₄ · NiO · LiAlO₂ · Li₃NbO₄ 다 (표의 두 줄은 Ratio 값이 서로 바뀌어 있다 · §11-9).

### 3-4. ★ 코팅 표 (Fig. 8) 전부 `[본문 — 그림 안에 인쇄된 값]`

E_rxn · E_hull 은 eV/atom, ΔV 는 %, R_c 는 Li 통로의 반지름 (Å), E_g 는 Materials Project 의 띠틈 (eV), 창은 V vs Li/Li⁺ 다.

| 코팅 | E_rxn^NCA | E_rxn^SE | ΔV^NCA | ΔV^SE | R_c | E_g | E_hull | 창 |
|---|---|---|---|---|---|---|---|---|
| LiNbO₃ | −0.013 | −0.16 | 2.8 | −17 | 1.2 | 3.3 | 0 | 1.74–3.88 |
| Li₄Ti₅O₁₂ (유망) | −0.02 | −0.11 | −1.2 | −9.5 | 1.4 | 2.7 | 0 | **1.75–3.71** |
| **Li₂ZrO₃** | **0** | **−0.13** | 0 | −12 | 1.3 | 3.7 | 0 | **0.34–3.41** |
| LiAlO₂ (유망) | 0 | −0.041 | 0 | −14 | 1.5 | 4.6 | 0 | 0.17–3.70 |
| Li₂SiO₃ (유망) | 0 | −0.045 | 0 | 4 | 1.4 | 5.1 | 0 | 0.76–3.73 |
| Li₂PNO₂ (나쁨) | −0.34 | 0 | 6.8 | 0 | 1.4 | 5.6 | 0 | 0.68–2.64 |
| Li₇La₃Zr₂O₁₂ (나쁨) | −0.0059 | −0.19 | 11 | −9 | 1.3 | 4.5 | 0.0073 | 0.05–2.91 |
| Li₂La₂Ti₃O₁₀ (유망) | −0.015 | −0.13 | 5.5 | −9.3 | 1.5 | 2.1 | 0.02 | 1.14–3.71 |

- 띠로 그린 기준은 LPSCl 1.72–2.35 V `[판독]`, NCA 2.5–4.3 V 다. "유망 · 나쁨" 은 저자의 분류다 (p.7).
- **여덟 코팅 모두 산화 한계가 NCA 의 4.3 V 보다 낮다** (가장 높은 LNO 가 3.88 V). 저자가 말하는 *"high oxidative stability"* 는 이 표 안에서의 상대적인 말이다 `[카드 해석]`.
- Li₂ZrO₃ 는 유망에도 나쁨에도 들지 않는다. E_rxn^SE 가 유망으로 꼽힌 Li₂La₂Ti₃O₁₀ 과 같은 −0.13 이고 산화 한계는 0.3 V 낮다. 왜 빠졌는지는 적혀 있지 않다.
- 창 값은 `zhu2015_esw_…` 의 SI 값 (LTO 1.75–3.71 · LNO 1.74–3.88 · Li₂SiO₃ 0.76–3.74 · LLZO 0.05–2.91 · LiPON 0.68–2.63) 과 0.01 V 안에서 같다. 이 논문은 같은 방법으로 셈했다고 적는다 (S-8).
- 분해 생성물의 창 (Fig. S11 `[본문]`): Li₂S ~2.34 · LiCl ~4.21 · Li₃PO₄ 0.69–4.21 V.

---

## 4. ★ 방법 — 같은 실험 · 계산을 흉내 낼 때 필요한 조건

### 4-1. 만들기 `[본문 S-2 – S-4]`

| 단계 | 조건 |
|---|---|
| LPSCl | Li₂S + P₂S₅ + LiCl · 600 rpm 18 시간 · 지르코니아 통 50 ml · 10 mm 공 11 개 · 열처리는 적혀 있지 않음 |
| Li₀.₅In | Li 가루 + In 가루 · 볼텍스 5 분 |
| SE + 탄소 (산화 시험) | LPSCl : 활성탄 = 7 : 3 (질량) · 볼밀 300 rpm 30 분 · 5 mm 공 |
| 섞음 시험 | NCA : LPSCl = 11 : 16 (질량) · 막자 15 분 이상 · 충전 NCA 는 200 mg 펠릿 (360 MPa · 도전재와 바인더 없음) 을 액체 셀에서 C/100 으로 4.3 V 까지 충전하고 4.3 V 를 유지한 뒤 (Fig. 3a) 꺼냄 |
| 세척 | 마른 에탄올. 저자: LPSCl 은 녹고, LiCl · Li₃PO₄ 는 조금 녹고, Ni₃S₄ 는 안 녹는다 |
| oLPSCl | LPSCl 에 마른 산소를 흘림 (Fig. S13). 시간 · 온도 · 유량은 적혀 있지 않음 |
| 셀 | SE 를 360 MPa 로 눌러 펠릿 → 복합체 10 mg 을 같은 압력으로 → Li₀.₅In 70 mg 을 144 MPa 로 · PEEK 틀 · Ti 막대 |

### 4-2. 재기
XRD 는 붕소 유리 모세관 (0.5 mm) · Cu Kα, Raman 은 514 nm · 50 mW · 캡톤 밀봉이다. XPS 는 C 1s 284.8 eV 로 맞추고 Shirley 배경을 썼다. XAS 는 S K-edge (형광 · 운전 중) 이고, STEM/EDS 는 200 kV 다. 전도도는 Ti|LPSCl|Ti · 360 MPa 로 누른 펠릿 · 1 MHz–1 Hz 로 쟀고, 재는 동안의 압력은 적혀 있지 않다 (S-3 – S-6).

### 4-3. 계산 `[본문 S-6 – S-10]`

| 항목 | 값 |
|---|---|
| 코드 · 범함수 | VASP · PAW · PBE. 구조 이완과 총에너지는 +U · 520 eV · k 점 1000/원자 수 이상 (Materials Project 와 같은 설정) |
| NCA 모형 | LiCo₀.₁Ni₀.₉O₂ (ICSD 174452) 에서 LiNi₀.₈₉Co₀.₁₁O₂ 배열을 열거해 가장 낮은 것을 고르고 Al 을 바꿔 넣음 → LiNi₀.₈₅Co₀.₁₁Al₀.₀₄O₂ (E_hull 0) |
| 혼합 반응 | 식 (S1). x ∈ [0, 1] 에서 가장 낮은 값 · 원자 수 N 으로 나눔 · **방전 상태 NCA** |
| ΔV | 생성물과 반응물의 완전히 이완한 부피를 견줌 |
| 창 | Li 만 빠르게 움직이는 열린계 (grand potential) |
| AIMD 모형 | Li₀.₅Ni₀.₈₉Co₀.₁₁O₂ (Al 뺌) \| LPSCl (mp-985592) · 평균 절대 변형 1.75 % (식 S2 = xx · xy · yy 성분의 크기 평균) |
| AIMD 조건 | 스핀 없음 · Γ 점 · 2 fs · 50 ps · 300 K · NpT 뒤 NVT |
| 결합 판정 | RDF 를 E_hull < 20 meV/atom 인 기준상과 견줌. P–P 와 Cl–Cl 을 뺀 13 쌍 |
| 적혀 있지 않은 것 | 원자 수 · 맞댄 면 · AIMD 의 U 와 절단 에너지 · LPSCl 의 준안정을 어떻게 다뤘는지 · 되풀이 수 |

---

## 5. 결과와 논증의 흐름

### 5-1. 코팅의 효과 — 용량과 저항 (Fig. 2 · S3–S5)
LNO 를 입히면 첫 방전이 71 → 147 mAh/g, 첫 충전 뒤 셀의 반원이 ≈ 1,400 → 310 Ω 이 된다. 맨 NCA 는 0.5 C 부터 용량이 0 이다. 저자는 맨 NCA 의 낮은 용량을 계면의 기생 반응 탓으로 보며 *"likely"* 를 붙인다 (p.2–3). TEM 은 비정질 LNO 층을, XPS 는 Nb⁵⁺ (3d₅/₂ 207.55 eV) 를 보인다.

### 5-2. 화학 반응만 떼어 보기 (Fig. 3 · S7–S9)
- **XRD**: 충전하지 않은 NCA 와 섞으면 작은 새 봉우리가 나온다. 4.3 V 로 충전한 NCA 와 섞으면 뚜렷하고, LPSCl 의 주 봉우리 (25.6° 등) 는 거의 사라진다 (Fig. S8 의 파란 곡선). 저자는 LiCl · Ni₃S₄ · Li₃PO₄ 와 *"additional other unknown phases"* 로 읽는다.
- **LNO–NCA**: 충전한 것도 새 봉우리가 없고 LPSCl 의 봉우리가 그대로 남는다. 같은 비 · 같은 섞기이므로 맨 NCA 와의 차이는 뚜렷하다.
- **Raman (Fig. 3d)**: 갈아 섞기만 한 시료에서는 새 봉우리가 보이지 않았다. 저자는 *"Low concentrations of interfacial products buried under unreacted NCA and LPSCl likely drowned the signals"* 라고 적고, 에탄올로 LPSCl 을 씻어 낸 뒤 284 (Ni₃S₄) · 940 cm⁻¹ (Li₃PO₄) 를 봤다 (p.4). 충전한 LNO–NCA 의 섞음에서는 *"these were once again not observed"* 라고 적고 코팅의 효과를 확인해 준다고 본다 (p.4). 이 시료를 같은 식으로 씻었는지는 적혀 있지 않다.
- **cryo-STEM EDS (Fig. S14)**: 맨 NCA 는 입자 가장자리에 S 의 띠가 있고 (그림의 점선 *"interface"*) P · Cl 도 가장자리에 몰린 곳이 있다. LNO 를 입힌 입자에는 그런 띠가 보이지 않는다. 저자는 코팅이 없으면 *"part of Ni, Co, P, S, and Cl is prone to aggregate on the surface of the NCA particle"* 라고 적는다 (p.6). 입자 하나씩의 지도다.
- **XPS (Fig. S7)**: 맨 NCA 와의 섞음만 있다. Ni 2p₃/₂ 가 857.3 → 853.7 eV 로 내려가고 (저자: Ni 가 환원돼 Ni₃S₄ 또는 NiS₂), P 2p 에 P₂Sₓ 와 P–O, S 2p 에 높은 에너지 성분이 생긴다. **LNO–NCA 의 섞음 XPS 는 없다.**

### 5-3. 산소가 들어간 SE — oLPSCl (Fig. 5)
DFT 의 상 목록에 없는 산물을 찾는 절이다. PS₄³⁻ 의 Raman 봉우리가 맨 NCA 와 섞은 뒤 oLPSCl 쪽으로 옮겨 간다. oLPSCl 의 XRD 는 충전 NCA 섞음의 이름 없던 봉우리 (32.7° 부근 등) 대부분과 맞는다. 그래서 저자는 NCA 의 산소가 반응에 들어간다고 본다. 그림 (Fig. 5c) 에는 기준상 Li₃PO₄ · LiCl · P₄O₆S₃ 의 막대가 함께 있으나 본문은 P₄O₆S₃ 를 말하지 않는다.

| 시료 (Fig. 5a · 저자의 맞춤 곡선) | PS₄ 성분 (cm⁻¹) | P(S/O)₄ 성분 (cm⁻¹) | P(S/O)₄ 의 넓이 몫 `[판독 · 곡선을 읽은 오차 ±5 %p]` |
|---|---|---|---|
| LPSCl | 426.4 | — | 0 |
| oLPSCl | — | 417.6 | 100 % |
| NCA + LPSCl | 425.6 | 418.1 | 31 % |
| LNO–NCA + LPSCl | 425.9 | 419.2 | 14 % |
| NCA@4.3 V + LPSCl | — | 419.4 | 100 % |
| **LNO–NCA@4.3 V + LPSCl** | **422.7** | **417.8** | **36 %** (높이 × 폭으로 셈하면 31 %) |

⇒ 저자의 맞춤으로는 코팅이 산화된 성분을 줄이지만 (충전 시료 100 % → 약 1/3) 0 으로 만들지는 않는다 (§11-1). 이 넓이 몫은 산물의 양이 아니고 맞춤에 따라 크게 달라진다. 충전한 LNO 시료의 자료는 봉우리 하나 (약 421 cm⁻¹ · 폭 약 13 cm⁻¹) 로도 읽기 오차 안에서 맞고 `[카드 산술]`, 원문은 맞춤의 조건과 오차를 적지 않는다. 맞춤과 상관없이 말할 수 있는 것은 잰 봉우리의 꼭대기다: 맨 LPSCl 426.4 ↔ 충전한 LNO 시료 약 421 (5–6 낮음) ↔ 충전하지 않은 LNO 시료 약 425 cm⁻¹ (1 낮음) `[판독 ±0.5]`. 충전한 맨 NCA 시료는 봉우리 하나로 맞춘 자리가 419.4 cm⁻¹ 라 (위 표) 충전한 LNO 시료는 자리만으로는 이쪽에 더 가깝다.

### 5-4. 계산 — 왜 반응하나 (Fig. 4 · S10 · S12)
방전 상태에서도 NCA–LPSCl 은 최저 −0.47 eV/atom 이다. 저자는 Li₂S 와 Li₂SO₄ 가 예측되지만 실험에서 보지 못했고, LPSCl 과 더 반응해 Li₃PO₄ 나 LiCl 이 됐을 수 있다고 적는다 (*"possibly"* · p.4). 가장 낮은 점의 생성물은 Ni₃S₂ · Co₉S₈ 이고 Ni₃S₄ 는 SE 가 많은 쪽에서만 나온다 (§3-3).

AIMD 에서는 P–O (약 1.5 Å) 가 약 2 ps 에 처음 생기고, Ni–S · Co–S · Li–Cl 은 2 ps 안에 생긴다. S–S (약 2 Å) 도 생기며 저자는 원소 황으로 본다. 다만 저자의 말은 *"might come from LPSCl electrochemical decomposition"* 이다 (p.5). S–O 결합에 대한 말은 본문 · SI 에 없다.

**이 AIMD 에 전압을 넣었다는 말은 원문에 없다.** 적힌 것은 절반 충전한 조성 (Li₀.₅) 으로 시작했다는 것뿐이다. 저자는 *"From our best understanding, this is reported for the first time that AIMD can simulate electrochemical reaction"* 이라고 적는다 (p.5). 같은 계산 저자들의 앞 논문 (Tang 등 2018 · 목록 73번) 은 *"the voltage is not explicitly set in the AIMD simulations"* 라고 밝혔다. 그 논문의 Na₀.₅CoO₂ | Na₃PS₄ 에서는 **S–O 가 먼저 생기고 P–O 는 보이지 않았다** (30 ps 이상 · 600 K 20 ps 에서도). 두 계는 재료 · 알칼리 · 면이 모두 달라 어느 것이 차이를 만들었는지 가를 수 없다.

### 5-5. SE 자신의 산화 (Fig. 6)
LNO 가 화학 반응을 막아도 고체 셀의 첫 충전은 3.3 V 부터 올라간다 (액체 셀은 3.6 V · p.6). LPSCl + 탄소 셀은 4.3 V 까지 **약 250 mAh/g** (이론 499 의 50 %) 을 낸다. 그림의 끝은 267 mAh/g 이고 곡선은 약 2.5 V 에서 시작한다 `[판독]`. 499 는 화학식당 전자 5 개에 해당한다 `[카드 산술]`. 충전한 LPSCl 의 XRD 에는 S 와 LiCl, 남은 LPSCl 이 보이고, S K-edge 는 원소 황 쪽으로 자란다.

이 산화가 실제 셀의 첫 비가역 용량에서 차지하는 몫의 윗값 `[카드 산술]`: Fig. 2a 의 LNO–NCA 비가역 70 mAh/g_NCA 를 모두 SE 의 산화로 치면 SE 1 g 당 44–48 mAh, 이론의 9–10 % 다. 액체 셀에서도 30 은 비가역이라 실제 몫은 더 작을 수 있다.

### 5-6. ★ "자기 부동태" 를 받치는 것 (Fig. 6b · 7 · S11)

| 근거 | 받치는 것 | 못 받치는 것 |
|---|---|---|
| SE + 탄소 셀의 방전 0 (Fig. 6b) · **둘째 충전도 0** (p.1 요약 그림의 범례 *"Discharge and 2nd charge"*) | 이 셀에서 산화가 되풀이되지 않는다 | 분해층이 SE 를 지켜서인지, 탄소 30 wt% 인 복합체의 이온 길이 끊겨서인지 `[카드 해석]` · 방전 0 은 그보다 먼저 하한 2.3 V 가 Tan 2019 의 황 환원 구간 (2.2–1.3 V) 보다 높은 탓일 수 있다 (둘째 충전 0 은 안 풀림) |
| 실제 셀의 첫 충전 앞부분 (2.3–3.6 V) 이 둘째 충전부터 사라짐 (Fig. 7c) | 앞부분의 산화는 첫 회의 일이다 | 높은 전압에서 느리게 이어지는 산화 |
| XPS 성분비 (Fig. 7a · 7b) | 3 회와 50 회의 S 2p 가 같고 (0.22 : 1), P₂Sₓ 의 비도 0.56 → 0.63 으로 비슷하다 | 1 회와의 비교. 1 회 충전 시료는 LPSCl 셀이고 3 · 50 회는 LNO–NCA 복합체다. P 2p 의 이름 없는 진회색 성분은 0.93 → 1.15 로 커진다 (§11-7) |
| 쿨롱 효율 약 100 % · 100 회 유지율 (Fig. 7d) | 셀이 오래 돈다 | 저항이 그대로인지. 회차별 임피던스는 없다 |

저자의 말도 자리마다 세기가 다르다: *"it can be inferred that the decomposed species … terminates any subsequent electrochemical decomposition"* 과 *"This demonstrates the self-passivating nature"* (p.6) · *"little additional decomposition occurs after the 1st charge"* (p.7) · 결론은 *"determined to only occur in the first cycle"* (p.7). 저자는 코팅이 SE 자신의 분해를 막지 못하고 그 분해는 *"inevitable"* 이라고도 적는다 (p.7).

### 5-7. ★★ 총설 카드가 옮긴 것과 원문 대조

`banerjee2020_interfaces_interphases_assb_review` 의 줄을 하나씩 열어 견줬다 (2026-12-28).

| 총설 카드 줄 | 그 카드의 말 | 이 논문 | 판정 |
|---|---|---|---|
| 43 | 요청서의 "Fig. 4 · Fig. 8" 은 원전의 그림 번호일 것 (추정) | Fig. 4a (혼합 반응) · 4b · 4c (AIMD) · Fig. 8 (코팅 표) | 맞음 |
| 44 ① · 216–218 | Fig. 18a 는 eV/f.u. · f.u. 정의 없음 · NCA 쪽 단위가 클 것 (추정 · 예: 80 원자) | 원전은 eV/atom. f.u. 로 읽으면 NCA 는 108 원자 (§3-3) | 물음의 답 · 추정의 방향은 맞음 |
| 217 | LNO 곡선 −1.3 eV/f.u. → −0.14 ~ −0.16 eV/atom | 원전 Fig. 4a · S10b 는 **−0.120**, Fig. 8 은 **−0.16** 이다. 총설과 같은 자리 (x 0.57) 의 화학식 단위로는 −1.01 과 −1.35 eV/f.u. `[카드 산술]` 인데, 21 eV 까지 가는 축에서 읽은 −1.3 으로는 둘을 가르지 못한다 | 환산은 맞음 · 어느 값인지는 못 가림 |
| 44 ② · 137 · 313 | 코팅 표의 반응 칸에 Li₂ZrO₃ 가 없다 | 원전 Fig. 8 에는 있다 (0 · −0.13 · 창 0.34–3.41 V). 총설의 표에서 빠졌다 | 총설에 대해서는 맞음 · 원전은 다름 |
| 95 | NCA 의 충전 상태 표기 없음 | 방전 상태 (Fig. 4a 설명문 · Table S1) | 물음의 답 |
| 102 | NCA (Ni₀.₈Co₀.₁₅Al₀.₀₅) 를 4.3 V 까지 · 200 mAh/g ≈ Li₀.₂₈ · Ni₃S₄ · Li₃PO₄ · LiCl | Fig. 3 과 같다. 다만 본문의 NCA 는 Ni₀.₈₅Co₀.₁Al₀.₀₅ 다 | 맞음 (조성 표기가 둘) |
| 104 | XPS: NCA–LPSCl *사이클 뒤* PO₃⁻ · SO₃⁻ · PSO⁻ (ref 51) | 이 논문의 XPS 귀속은 P₂Sₓ · P–O · Li₂Sₓ · Ni₃S₄ 또는 NiS₂ 다. PO₃⁻ · SO₃⁻ · PSO⁻ 라는 이름은 없다 | 다름 |
| 112–122 | 코팅 일곱의 R_c · E_hull · E_rxn · ΔV | 값이 모두 같다. NCA 띠의 아래 끝은 2.63 이 아니라 2.5 V 다 | 맞음 (띠 하나 다름) |
| 124 | E_rxn · ΔV 의 단위가 인쇄돼 있지 않다 | eV/atom · % (Fig. 8 설명문) | 물음의 답 |
| 159 | 첫 충전 2.5 V 부터 분해 · 250 mAh/g · 방전 0 · 둘째 충전에 기울기 사라짐 | Fig. 6b · 7c 와 같다 | 맞음 |
| 222–223 | AIMD: P–O · S–S · Ni–S · Co–S · 조건 0 | 같다. 조건은 §4-3 | 맞음 · 물음의 답 |
| 379 | LTO "1.75–4.25 V" 의 4.25 V 를 원문으로 확정 | 1.75–3.71 V. 4.25 는 없다 | 물음의 답 |
| 391 | Fig. 33 의 원전은 ref 52 가 아니라 이 논문일 것 (추정) | Fig. S14 (cryo-STEM EDS) 가 같은 자료로 보인다. 이 카드는 총설의 그림을 다시 열지 않았고, 그 카드의 서술 (Co · S 의 점선 띠 · 50 nm 눈금자) 과 견줬다 | 맞음 (그 카드의 서술 기준) |

---

## 6. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 | 두 반응을 가르는 설계 그림 | 실험 설계의 틀 (NCA 만 충전 / SE 만 충전) |
| Fig. 2 ★ | 첫 회 전압 · 쉬는 동안의 전압과 Nyquist · 코팅 STEM · Nb 3d `[판독]` | 코팅 유무의 용량 · 저항 (색이 a 와 b 에서 바뀜) |
| Fig. 3 ★ | 충전 곡선 · 섞음 그림 · XRD · Raman | 화학 반응의 산물 |
| Fig. 4 ★ | 혼합 반응 에너지 · P–O RDF · AIMD 앞뒤 구조 | 가로축이 원자 몫 · 방전 상태 |
| Fig. 5 ★ | Raman 맞춤 · P(S/O)₄ · oLPSCl XRD · EIS `[판독]` | 충전한 LNO 시료의 봉우리도 5–6 cm⁻¹ 낮음 |
| Fig. 6 ★ | 고체 ↔ 액체 셀 · SE + 탄소의 첫 충전 · XRD · S K-edge `[판독]` | SE 산화 용량 |
| Fig. 7 ★ | XPS (1 · 3 · 50 회) · 충전 곡선 · 수명 `[판독]` | 자기 부동태의 근거와 한계 |
| Fig. 8 ★★ | 코팅 여덟의 표와 창 | Li₂ZrO₃ · LTO 값의 원전 |
| 요약 그림 (p.1) | 둘째 충전도 0 이라는 범례가 여기에만 있다 | 자기 부동태의 보조 근거 |
| Fig. S1 | LPSCl XRD · Nyquist `[판독]` | 전도도 1.03 mS/cm 의 자료 |
| Fig. S2 | LNO–NCA 액체 셀 (C/10) | Fig. 6a 의 액체 곡선 |
| Fig. S3 | CV (0.5 mV/s) | — |
| Fig. S4 ★ | 율속 `[판독]` | 맨 NCA 는 0.5 C 부터 0 |
| Fig. S5 | GITT | 전압 강하 0.15–0.40 ↔ 0.01 V |
| Fig. S6 | LNO 층의 HRTEM `[판독]` | 두께가 고르지 않음 (5.5–9.5 nm) |
| Fig. S7 | 맨 NCA + LPSCl 의 XPS | LNO 섞음은 없음 |
| Fig. S8 · S9 | XRD 전체 · 씻기 전후와 기준상 | 산물 귀속 |
| Fig. S10 ★★ | 혼합 반응 에너지 셋 `[판독]` | §3-3 의 바탕 |
| Fig. S11 | Li₂S · LiCl · Li₃PO₄ 의 창 | 분해 생성물의 창 |
| Fig. S12 | 다섯 쌍의 RDF–시간 | 결합이 생기는 차례 |
| Fig. S13 | 산소 처리 장치 그림 | — |
| Fig. S14 | cryo-STEM EDS (맨 NCA ↔ LNO–NCA) | 맨 NCA 에만 가장자리의 S 띠 · 총설 Fig. 33 의 원전 |
| Table S1 ★★ | NCA–LPSCl 상평형 17 줄 | NCA 단위가 108 원자라는 근거 |
| Table S2 · S3 | LNO–LPSCl 4 줄 · LNO–NCA 2 줄 | S3 은 두 줄의 Ratio 값이 바뀜 |

---

## 7. 우리 값과 비교

우리 값은 `comparison_vs_ours.md` 827–830 줄과 `banerjee2020_…` 카드 307–308 줄에 이미 있는 것만 쓴다. 827 줄은 *"우리 값과 Banerjee 2019 (LiNbO₃ 코팅) 값을 같은 축에서 비교"* 를 금지한다. 그래서 아래 표는 값을 나란히 적을 뿐 같은 축에서 견주지 않는다: 차를 내지 않고 **저마다의 순서만** 보며, 어느 쪽이 맞는지 판정하지 않는다.

| 양 | 이 논문 | 우리 (LZO 코팅 과제 · MP2026 hull · 닫힌계 · 0 K · 혼합물 원자당) | 다른 문헌 |
|---|---|---|---|
| LPSCl–NCA (방전 상태) | −0.472 eV/atom | −377 ~ −389 meV/atom (조성 NCA721 · 811) · 충전하면 −681 ~ −696 까지 | NCA −388 ([Park26ML] · `comparison_vs_ours.md` 930 줄) · NCM111 −330 (`xiao2019_…`) |
| LPSCl–Li₂ZrO₃ | −0.13 eV/atom (Fig. 8) | −92 meV/atom | −88 (`xiao2019_…`) |
| LPSCl–LiNbO₃ | −0.120 (Fig. 4a) · −0.16 (Fig. 8) | 없음 | −123 (`xiao2019_…`) |
| Li₂ZrO₃–NCA | 0 (방전 상태) | 0 (방전) · −25 ~ −28 (충전) | — |
| Li₂ZrO₃ 창 | 0.34–3.41 V | 0.05–3.40 V | 0.26–3.43 (`richards2016_…` 카드의 픽셀 판독) |
| LPSCl 창 | 1.72–2.35 V `[판독]` | 1.717–2.256 V | — |

- **Fig. 8 의 E_rxn^SE 칸은 같은 논문의 Fig. 4a 보다 0.04 eV/atom 깊다** (LNO −0.16 ↔ −0.120) `[카드 산술]`. 까닭은 원문에 적혀 있지 않다. 다른 문헌 (`xiao2019_…` −123 · −88 meV/atom) 보다도 깊지만, 그것으로 셈의 규약이 다르다고 말할 수는 없다. 같은 잣대라도 연구 사이에 41–158 meV/atom 이 갈린다 (`comparison_vs_ours.md` 930 줄). 그러니 이 칸은 표 안의 순서로만 읽는다. LPSCl 의 준안정 에너지를 빼지 않아서라는 설명은 Li₂PNO₂ 칸의 0 과 맞지 않는다 `[카드 해석]`.
- 순서는 셋 다 같다: 코팅–LPSCl 의 반응은 NCA (또는 NCM)–LPSCl 보다 몇 배 얕다.
- 산화 한계 3.41 ↔ 3.40 V 는 같은 자료원 계열의 값이라 독립 확인이 아니다. 창 값만으로 "분해된다" 거나 "못 막는다" 고 쓰지 않는다 (830 줄의 유보).

**우리 DEM + MPM 과**: 겹치는 자리가 거의 없다. 이 셀의 활물질은 고체 부피의 17–20 % 라 (§3-1) 우리 코퍼스 (0.37–0.88) 의 밖이고, 우리 σ_e 식을 쓰지 않기로 한 0.3 아래다. 그런데도 0.1 C 에서 147 mAh/g 을 내는 것은 탄소 3.6–3.7 wt% 가 전자 길을 놓기 때문으로 보인다 `[카드 해석 · 전도도는 재지 않음]`.

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0–6 | 성형 이력의 보기 (SE 360 → 복합체 360 → 음극 144 MPa) | 기공 · 되돌아옴 · 유지 시간 |
| 단계 7 (수송) | 산화된 SE 층의 전도도 자릿수: 본문 10⁻⁶ S/cm (그림으로는 그보다 높을 수 있음 · §11-6) | 층의 두께 · 피복률 · 계면 저항의 넓이당 값 |
| 후보 D0 · A′-0 · A · A′ · B · C · C′ · M0 | 없음 | — |
| U0–U6 · R1–R7 | 없음 | — |
| 결과 전 대조 항목 | 코팅 유무의 셀 저항 비 (≈ 4.5 배 · 첫 충전 뒤 · 활물질 17–20 vol%) | 양극 몫만의 저항 |
| 흐름 밖: 코팅 계산 | 여덟 코팅 × 일곱 양 · Table S1 의 생성물 17 줄 (원소 균형 확인됨) | 충전한 NCA 의 반응 에너지 |
| 흐름 밖: 실험 설계 | 양극만 액체에서 충전해 섞는 시험. 코팅 시료의 XRD · Raman · XPS 를 **같은 처리** (씻기 전 · 뒤) 로 나란히 두면 이 논문의 빈칸이 채워진다 | — |

**DEM 의 한계 · 소성 · 차원 · 탈압** (CURATOR_BRIEF 2-5): (i) DEM 의 한계에 대한 말은 없다. (ii) 소성을 계산에 넣는 이야기도 없다. (iii) 2D · 3D 이야기는 없다 (계산은 3D 주기 셀). (iv) 압력을 뺄 때의 거동은 다루지 않는다.

---

## 9. 적용 인사이트

1. **그림의 x 가 화학식 몫인지 원자 몫인지 먼저 본다.** 같은 논문 안에서도 표 (Ratio 0.0709) 와 그림 (0.388) 이 달랐다. 생성물의 원소 균형을 풀면 단위의 크기까지 되살릴 수 있다. 우리 혼합 반응 자료에도 두 몫을 함께 적는다.
2. **"새 봉우리가 없다" 는 코팅 시료를 맨 시료와 같은 처리로 견줬을 때만 힘이 있다.** 이 논문의 XRD 는 같은 처리다. Fig. 3d 의 Raman 은 코팅 시료에 LPSCl 봉우리가 그대로 남아 있다.
3. **실험의 섞음 비를 상평형 그림 위에 찍어 보면** 어느 생성물이 나와야 하는지 정해진다 (11 : 16 → x_atom 0.37 → Ni₃S₄ 쪽).
4. LTO 나 LZO 의 창을 인용할 때 이 논문을 쓰려면 Fig. 8 의 인쇄값 (LTO 1.75–3.71 · LZO 0.34–3.41 V) 을 쓴다.

## 10. 인용 가능 문장 (원문보다 세지 않게)

- "Hand-mixing NCA charged to 4.3 V with Li₆PS₅Cl gives XRD reflections assigned to Ni₃S₄, LiCl and Li₃PO₄, whereas no new reflections were detected for LiNbO₃-coated NCA (*ACS Appl. Mater. Interfaces* 11, 43138 (2019))."
- "A LiNbO₃ coating (2 wt%, ~5 nm) raised the first discharge capacity of an NCA | Li₆PS₅Cl | Li–In cell from 71 to 147 mAh g⁻¹ at 0.1C (*ibid.*)."
- "In a Li₆PS₅Cl–carbon (70:30) cathode, oxidation up to 4.3 V delivered ~250 mAh g⁻¹ on the first charge and no reversible capacity (*ibid.*)."
- ⛔ 쓰지 않을 문장: "LiNbO₃ 는 반응을 완전히 막는다" · "LNO 는 LPSCl 과 한 자릿수 덜 반응한다" · "LTO 는 4.25 V 까지 안정하다 (이 논문)" · "93 % after 100 cycles" (기준 회차를 밝히지 않고).

---

## 11. ★ 원문 문제

**결론의 세기가 바뀜**
1. **Raman — "이동이 없다" ↔ 저자의 맞춤.** p.6 은 *"no blue shift was detected when LPSCl was mixed with LNO−NCA"* 라고 적는다. 충전하지 않은 LNO 시료 (잰 꼭대기 약 425 ↔ LPSCl 426.4 cm⁻¹) 에는 이 말이 대체로 맞는다. 그러나 충전한 LNO–NCA@4.3 V + LPSCl 은 잰 꼭대기가 약 421 로 5–6 cm⁻¹ 낮고, 저자의 맞춤도 PS₄ 성분 (422.7) 과 P(S/O)₄ 성분 (417.8 · 넓이 약 1/3) 으로 갈라 놓았다 (Fig. 5a `[판독]`). 넓이 몫은 맞춤에 따라 달라져 산물의 양으로 읽지 않는다 (§5-3). Raman 장비가 둘 (S-5 *"Renishaw inVia/Bruker Innova"*) 인데 어느 시료를 어느 것으로 쟀는지도 적혀 있지 않다. 코팅이 크게 줄인다는 결론은 XRD 와 cryo-STEM 이 받친다 (§5-2). 이 그림에서는 저자의 맞춤 (맨 NCA@4.3 V 100 % ↔ LNO 약 1/3) 을 받아들일 때만 그렇다: 봉우리 자리만 보면 충전한 LNO 시료 (약 421) 는 맨 LPSCl (426.4) 보다 맨 NCA@4.3 V (맞춤 자리 419.4) 에 더 가깝다. "막는다 · 없앤다" (*prevent · eliminate*) 는 이 그림이 받치지 않는다. 덧붙여 Fig. 3d 의 LNO 시료에는 PS₄ 봉우리가 크게 남아 있어, 저자가 맨 NCA 섞음에 대해 적은 "낮은 농도의 산물이 묻힌다" 는 유보가 이 시료에도 걸린다 (LNO 시료를 씻었는지는 적혀 있지 않음).
2. **"an order of magnitude less exothermic" (p.4).** LNO–LPSCl 과 NCA–LPSCl 의 최저는 −0.120 ↔ −0.472 eV/atom 으로 3.9 배, Fig. 8 의 −0.16 으로는 2.9 배다. 문장이 함께 가리키는 자료에는 LNO–NCA (−0.0145 · Fig. S10c) 도 있고 그것과 견주면 한 자릿수가 넘지만, 문장은 *"with LPSCl"* 이라고 적는다. 화학식 단위로 셈하면 (NCA 108 원자) 비가 20 배쯤으로 커지지만 `[카드 산술]` 그 비는 단위의 크기에서 온다.
3. **계산의 충전 상태.** p.2 는 불안정이 *"further aggravated at the higher charge states"* 라고 적는다. 이것은 XRD (Fig. S8) 가 받친다. 혼합 반응 에너지는 방전 상태뿐이라 계산으로 견준 것은 아니다.

**값을 옮길 때 조심**
4. **LNO–LPSCl 값이 둘이다**: Fig. 4a · S10b −0.120 ↔ Fig. 8 −0.16 eV/atom. LNO–NCA 는 −0.0145 ↔ −0.013. 까닭은 적혀 있지 않다 (§7).
5. **"93 % at 100 cycles" (p.7)**: Fig. 7d 는 처음 ≈ 104, 100 회 89 mAh/g 라 86 % 다 `[판독]`. 89 를 93 % 로 만드는 기준은 ≈ 96 mAh/g 으로 20 회쯤의 값이다 `[카드 산술]`. 원문은 기준 회차를 적지 않는다. 그림은 217 회까지 가고 끝은 ≈ 83 mAh/g (처음의 80 %) 다. 첫 회의 충전 점 (≈ 89) 이 첫 방전 (≈ 103) 보다 낮은데, 앞선 충방전이 있었는지는 적혀 있지 않다 `[판독]`. 또 설명문은 LNO 와 맨 NCA 를 함께 보인다고 하지만 그림에는 한 셀 (충전 · 방전) 뿐이다. 맨 NCA 는 0.2 C 에서 이미 31–45 mAh/g 이라 (Fig. S4) LNO 셀로 보인다 `[카드 해석]`.
6. **oLPSCl 의 전도도**: 본문은 10⁻⁶ S/cm, "3 orders lower" 다. Fig. 5d 의 저항은 LPSCl ≈ 44 Ω ↔ oLPSCl ≈ 3,300 Ω (반원 끝의 최소) 으로 75 배다 `[판독]`. 두 펠릿의 두께와 넓이가 같다면 1.4 × 10⁻⁵ S/cm 가 된다 `[카드 산술]`. 펠릿 크기는 적혀 있지 않다. 크기만으로 본문의 값과 맞추려면 oLPSCl 펠릿의 두께/넓이가 LPSCl 의 약 1/14 이어야 한다 `[카드 산술]`.
7. **XPS 의 1 회 ↔ 3 · 50 회는 다른 시료다**: 1 회는 *"LPSCl-1st charge"*, 3 · 50 회는 *"LNO-NCA-LPSCl"* 이다 (Fig. 7a · 7b). S 2p 비는 0.18 ↔ 0.22 · 0.22 로 비슷하지만, P 2p 의 P₂Sₓ 주봉은 PS₄ 주봉에 견줘 0.20 → 0.56 → 0.63 이다 (높이 비 `[판독 ±0.05]`). 저자가 이름 붙인 봉우리 (Li₂Sₓ · P₂Sₓ) 가 3 → 50 회에 비슷하다는 말은 서고, "1 회 뒤로 늘지 않았다" 는 이 자료로 견줄 수 없다. 덧붙여 P 2p 의 132.2–132.5 eV 에 이름표도 설명도 없는 진회색 성분이 있고, PS₄ 주봉에 견준 높이가 0.43 (LPSCl) · 0.43 (1 회) · 0.93 (3 회) · 1.15 (50 회) 다 `[판독 ±0.05]`. 맨 LPSCl 에도 있는 성분이고 정체는 원문에 없다. Fig. S7c 의 맨 LPSCl 은 이 성분 없이 PS₄ 한 쌍으로만 맞춰져 있어 두 그림의 맞춤 방식이 다르다. Fig. S7c 는 P₂Sₓ 를 바로 이 자리 (132.5 eV) 에, Fig. 7b 는 133.3 eV 에 두므로 두 그림의 P₂Sₓ 몫을 서로 견주지 않는다.
8. **쿨롱 효율**: p.6 은 Fig. 6a 를 들어 고체 셀의 효율이 액체보다 낮다고 적는다. Fig. 6a 의 곡선은 고체 152.7 → 147 (96 %), 액체 189.4 → 159.6 (84 %) 다 `[판독]`. Fig. 2a · S4 의 첫 회 (217.5 → 147.5 · 68 %) 로는 저자의 말이 맞다.
9. **Table S3 의 두 줄**: 1 번 (0.0877) 과 2 번 (0.1034) 의 Ratio 값이 서로 바뀌어 있다. 1 번의 생성물 (LiAlO₂ 0.1034 · Li₃NbO₄ 0.8966) 은 0.1034 에서, 2 번의 생성물 (0.0877 · 0.9123) 은 0.0877 에서 원소가 0.003 안에서 맞고, 적힌 대로면 O 가 0.80 어긋난다 `[카드 산술]`. Fig. S10c 에서 이름표 1 이 붙은 점도 0.1034 쪽 (원자 몫 0.714) 이다.
10. **조성 · 비 · 전압 표기**: NCA 가 Ni₀.₈₅Co₀.₁Al₀.₀₅ (본문 · SI) ↔ Ni₀.₈Co₀.₁₅Al₀.₀₅ (Fig. 3a) · 복합체 11 : 16 : 1 (본문) ↔ 10 : 16 : 1 (SI) · SE 셀의 방전 끝 2.3 V (본문) ↔ 2.5 V (Fig. 6b) · 용량 ~250 ↔ 267 mAh/g (Fig. 6b `[판독]`). Li₂PNO₂ 와 LLZO 가 *"at 2.9 V"* 라는 문장 (p.7) 은 Fig. 8 에서 2.64 와 2.91 V 다.

**오타 수준**
11. Raman 의 *"blue shift"* 는 그림에서 낮은 파수 쪽이다 (426 → 418). · Fig. S3a 의 설명문은 "bare NCA", 범례는 LNO_NCA. · SI S-3 의 세척 결과는 "Figure S6" 이 아니라 Fig. S9. · p.6 의 oLPSCl XRD 는 "Figure 5b" 가 아니라 5c. · Ni 2p 853.7 eV (본문) ↔ 점선 854.2 (Fig. S7a `[판독 ±0.3]`). · Fig. 4b 의 기준상에 Li₄Co(PO₄)₂ 가 두 번 나온다. · RDF 기준상의 화학계 "Li–Co–Ni–P–S–Cl" 에 O 가 빠져 있다.

## 12. 주의 / 한계 (over-claim 방지)

- 이 논문에서 가장 튼튼한 것은 **충전한 맨 NCA 와 LPSCl 이 갈아 섞는 것만으로 크게 반응하고, LNO 가 그것을 뚜렷이 줄인다**는 XRD 비교다. 두 시료의 비와 섞는 법이 같고 차이가 크다.
- 두께를 한 가지만 봤으므로 "5 nm 가 좋다" 는 결론은 나오지 않는다. 층의 이온 전도와 막음의 절충도 다루지 않는다.
- 셀이 활물질이 적고 (17–20 vol%) 얇아, 전극 안의 이온 · 전자 길이 저항을 정하는 우리 조건과 다르다.
- XRD 에 안 보이는 비정질 산물 (Li₃NbS₄ · NbS₂ · 얇은 P–O 층) 은 남는 가능성이다. 계산은 LNO–LPSCl 에서도 이런 산물을 낸다 (Table S2).

## 13. 더 볼 참고문헌 (서지는 원문 목록 그대로 · 카드 유무는 2026-12-28 `papers/` 확인)

| 원문 번호 | 서지 | 왜 | 카드 |
|---|---|---|---|
| 20 | Tang, H.; Deng, Z.; Lin, Z.; Wang, Z.; Chu, I.-H.; Chen, C.; Zhu, Z.; Zheng, C.; Ong, S. P. Probing Solid−Solid Interfacial Reactions in All-Solid-State Sodium-Ion Batteries with First-Principles Calculations. Chem. Mater. 2018, 30, 163−173. | AIMD 와 혼합 반응의 방법 원전 | 카드 있음 `tang2018_solid_solid_interface_reactions_na_assb_first_principles_three_approaches` |
| 9 | Auvergniot, J.; Cassel, A.; Ledeuil, J.-B.; Viallet, V.; Seznec, V.; Dedryvère, R. … Chem. Mater. 2017, 29, 3883−3890. | LPSCl 계면 산물의 XPS | 카드 있음 `auvergniot2017_lpscl_lco_nmc111_lmo_interface_stability_xps_auger` |
| 13 | Ohta, N.; Takada, K.; … Electrochem. Commun. 2007, 9, 1486−1490. | LiNbO₃ 코팅의 원조 | 카드 있음 `ohta2007_linbo3_coated_licoo2_thickness_interfacial_resistance_rate` |
| 25 | Koerver, R.; Walther, F.; Aygün, I.; Sann, J.; Dietrich, C.; Zeier, W. G.; Janek, J. Redox-Active Cathode Interphases in Solid-State Batteries. J. Mater. Chem. A 2017, 5, 22750−22760. | Li₂Sₓ · P₂Sₓ 귀속의 근거 | 없음 |
| 15 | Dietrich, C.; Koerver, R.; Gaultois, M. W.; … Phys. Chem. Chem. Phys. 2018, 20, 20088−20095. | 황화물 XPS · XAS 의 기준 | 없음 |
| SI 12 | Chu, I.-H.; Nguyen, H.; Hy, S.; … ACS Appl. Mater. Interfaces 2016, 8 (12), 7843-7853. | 창 계산의 방법 원전 | 없음 |

## 용어 풀이

- **혼합 반응 에너지 (pseudo-binary)**: 두 상을 x : 1 − x 로 섞어 평형까지 반응시켰을 때의 에너지 변화. 가장 낮은 값을 쓴다. 속도와 두께는 들어 있지 않다.
- **화학식 몫 ↔ 원자 몫 (x ↔ x_atom)**: 화학식 단위의 수로 센 비와 원자 수로 센 비. 단위의 크기가 다르면 (NCA 108 · LPSCl 13 원자) 크게 갈린다.
- **f.u.**: 화학식 단위. 크기를 밝히지 않으면 eV/f.u. 끼리 견줄 수 없다.
- **E_hull**: 가장 안정한 상 조합보다 높은 에너지. 0 이면 0 K 계산에서 안정한 상이다.
- **grand potential 창**: Li 만 자유롭게 드나든다고 두고 셈한, Li 를 주고받지 않는 전압 범위.
- **oLPSCl · P(S/O)₄**: 산소가 황의 일부를 바꿨다고 저자가 본 LPSCl 과 그 사면체. 둘 다 저자의 이름이다.
- **자기 부동태**: 분해 산물의 층이 다음 분해를 멈추게 한다는 풀이.
- **GITT**: 짧은 전류와 쉼을 번갈아 주어 과전압을 가르는 시험.

## [미확인] 목록

1. 순환 · 임피던스를 재는 동안의 적층압과 SE 층의 양.
2. LNO 열처리의 분위기와 NCA 입경.
3. Fig. 4a 와 Fig. 8 의 E_rxn^SE(LNO) 가 다른 까닭.
4. LPSCl 의 준안정 (E_hull) 을 식 (S1) 에서 어떻게 다뤘는지.
5. AIMD 모형의 원자 수 · 맞댄 면 · 되풀이 수.
6. Fig. 7d 가 어느 셀인지 · 93 % 의 기준 회차.
7. oLPSCl 펠릿의 두께와 산소 처리 조건.
8. Fig. 3d · 5a 의 LNO–NCA 시료를 씻었는지, 어느 Raman 장비로 쟀는지.
9. 셀에 넣은 탄소의 종류 (활성탄은 SE + 탄소 셀에만 적혀 있음).

## 원문 대조 기록 (2026-12-28)

- 본문 8 쪽과 SI 22 쪽을 글자층으로 다 읽고, 그림은 PDF 안의 원 래스터를 키워 읽었다. 크롭 46 장을 모두 열어 봤다 (그림 23 · 표 3 · 식 2 · 근거 문단 18).
- Table S1–S3 의 원소 균형은 스크립트로 셌다 (S1 17 줄 · S2 4 줄 맞음 · S3 은 두 줄의 Ratio 를 바꾸면 맞음).
- "4.25" 는 본문 · SI 의 글자층과 그림에서 찾았고 없다.
- 총설 카드와의 대조는 그 카드의 줄을 열어 했다. 총설의 PDF 는 다시 열지 않았다. 목록 73번 (Tang 2018) 은 PDF 의 글을 직접 열었다.
- 초록과 본문의 숫자가 다른 곳은 없다 (초록에는 조성 말고 숫자가 없다).

## 🔗 관련 카드

- 총설: [`banerjee2020_…`](banerjee2020_interfaces_interphases_assb_review.md) · [`xiao2020_…`](xiao2020_interface_stability_ssb_review.md)
- 코팅 실험: [`wei2023_…`](wei2023_linbo3_coating_cutoff_voltage_lco_argyrodite.md) · [`kim2025_lto_…`](kim2025_lto_pald_conformal_coating_nca.md) · [`lu2024_lowtemp_…`](lu2024_lowtemp_assb_li2zro3_interface.md) · [`jung2019_…`](jung2019_cathode_electrolyte_chemical_reaction_sulfide_assb.md)
- 계산: [`xiao2019_…`](xiao2019_cathode_coating_screening.md) · [`zhu2015_esw_…`](zhu2015_esw_grand_potential_origin.md) · [`zhu2016_…`](zhu2016_first_principles_interface_stability_assb.md) · [`richards2016_…`](richards2016_interface_stability_pseudobinary.md) · [`sundar2025_…`](sundar2025_oxide_coating_screening_lpscl.md) · [`haruyama2017_…`](haruyama2017_cation_mixing_co_diffusion_lco_lps.md)
- 같은 연구실의 셀: [`doux2020_pressure_…`](doux2020_pressure_effects_sulfide_se_jmca.md) · [`doux2020_stack_…`](doux2020_stack_pressure_assb.md)

## 🗨️ Q&A 로그

**Q1. LNO 를 입히면 NCA 와 LPSCl 이 반응하지 않나?**
크게 줄지만 없다고는 할 수 없다. XRD 에 새 봉우리가 없는 것은 검출되지 않았다는 뜻이고, 같은 논문의 Raman 에서는 충전한 코팅 시료의 봉우리도 맨 LPSCl 보다 5–6 cm⁻¹ 낮은 쪽에 있다 (Fig. 5a `[판독]`). 계산으로도 LNO–LPSCl 은 0 이 아니다.

**Q2. 총설의 "−21 eV/f.u." 를 eV/atom 으로 바꾸면?**
섞인 단위의 원자 수 (x = 0.364 에서 47.5) 로 나눠 −0.43 ~ −0.44 다. 처음부터 원전의 Fig. S10a 를 쓰면 된다 (최저 −0.472 @ 원자 몫 0.53).

**Q3. 우리 Li₂ZrO₃ −92 meV/atom 과 이 논문의 −130 은 어긋나나?**
같은 축에 놓고 견주지 않는다 (`comparison_vs_ours.md` 827 줄). 이 논문의 같은 칸은 LNO 에서도 자기 그림 (Fig. 4a) 보다 0.04 eV/atom 깊고, 원문은 까닭을 적지 않는다 (§7). 표 안의 순서만 쓴다.

**Q4. "SE 는 첫 충전에만 산화된다" 를 우리 셀에 써도 되나?**
SE + 탄소 셀에서 둘째 충전이 0 이라는 것과 실제 셀의 앞부분 기울기가 사라진다는 것까지가 자료다. 활물질이 많고 탄소가 다른 우리 전극에서 저항이 그대로 머문다는 근거는 이 논문에 없다.

**Q5. LTO 의 4.25 V 는 어디서 왔나?**
이 논문에는 없다. `kim2025_lto_…` 의 원문이 이 논문을 그 값의 근거로 들었지만, Fig. 8 의 인쇄값은 1.75–3.71 V 다.
