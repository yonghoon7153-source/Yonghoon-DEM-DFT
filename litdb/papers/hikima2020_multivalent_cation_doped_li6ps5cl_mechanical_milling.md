<!-- digest 초판 2026-12-23 (듀엣 litdb-curator · N-252 · 정독 336).
     ① PDF = 본문 7 쪽 `litdb/inbox/4.pdf` + SI 3 쪽 `litdb/inbox/4_SI.pdf`. PDF 쪽 ↔ 인쇄 쪽: 본문 p.1–7 = 22304–22310 (인쇄 = PDF + 22303) · SI p.1–3 = Fig. S1–S3 한 장씩.
     ② 크롭 27 장 = 도구 10 (본문 그림 7 · SI 그림 3 — 캡션까지 들어가게 전부 다시 자름) + 손 크롭 17 (근거 문단 16 · 번호 없는 식 1). 전부 열어 봄. 원문에 표 0 · 번호 붙은 식 0.
     ③ 표지: [본문] 원문에 인쇄된 값 · [판독] 그림에서 읽은 값 (figure-read ≈) · [카드 산술] 식을 밝힌 재계산 · [카드 해석] 이 카드의 읽기 · [미확인] 원문으로 확인 못 함. '상대 논문' 이라고 적은 값은 같은 날 만든 `toan2024_…` 의 원문 PDF 에서 직접 옮겼다.
     ④ 판독 = PDF 에 박힌 원 그림 (300 dpi 화소) 을 축 눈금 화소에 맞춘 것. 회절 화소 하나 = Fig. 1 0.046° · Fig. 3 0.057° · Fig. 6 0.059°. Fig. S1 은 벡터라 표지 좌표를 그대로 읽음 (±1 Ω).
     ⑤ 이 카드는 금속이 격자에 들어갔는지를 판정하지 않는다. 저자의 말 · 그림의 표시 · 판독을 나눠 적을 뿐이다. 우리 계산값은 싣지 않았다. -->

# High ionic conductivity of multivalent cation doped Li6PS5Cl solid electrolytes synthesized by mechanical milling — Hikima, Phuc, Tsukasaki, Mori, Muto & Matsuda (*RSC Adv.* **2020**, 10, 22304–22310)

> slug `hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling` · DOI `10.1039/d0ra02545c` · type `exp` · PDF 본문 7 쪽 (그림 7 · 표 0 · 번호 식 0 · 참고문헌 38) + SI 3 쪽 (그림 S1–S3) · digested `2026-12-23` · status ✅ · N-252 · 태그 **[외부 · SE·DFT 축 · Li₆PS₅Cl + CaS · SrS · BaS · ZnCl₂ · AlCl₃ · YCl₃ · 볼밀만 (열처리 없음) · 계산 0 · DEM 0]**

> elements: Li, P, S, Cl, Ca, Sr, Ba, Zn, Al, Y
> methods: XRD, synchrotron XRD, TEM, SAED, SEM, EDS, EIS

> 대조 문서: `comparison_vs_ours.md` Ref key `[Hikima20M]` · §A 행 · §F 행 / `INDEX.md` `adeli2021_…` 행 바로 아래.

> 🔗 **관련 카드**: `toan2024_ac_conductivity_mechanochemical_li6ps5cl_multivalent` (**짝 논문** · 같은 저자 Nguyen Huu Huy Phuc 가 여기서는 둘째 저자, 거기서는 교신 저자 · 같은 볼밀 방식 · 같은 금속 다섯을 반대로 해석 — §7) · `adeli2021_aliovalent_cation_substitution_mechanical_compression_argyrodite` (Ca · Al · Ga 를 550 °C 로 구워 넣은 논문 · 이 논문을 ref 42 로 인용) · `zhang2020_al_substitution_li6ps5br_argyrodite` (이 논문의 ref 20 · Al 을 Li₆PS₅Br 에) · `choi2022_cl_al_codoping_li6ps5cl_argyrodite` (이 논문을 ref 27 로 인용) · `shanbhag2026_zn_incorporation_li6ps5x_argyrodite` (Zn · 볼밀 + 525 °C) · `adeli2019_halide_substitution_boosting_argyrodite` (ref 15) · `kraft2017_lattice_polarizability_argyrodite_Li6PS5X` (ref 11) · `kato2016_high_power_assb_lsipscl_superionic` (ref 10) · `ohno2020_interlab_ionic_conductivity_argyrodite` (σ 의 실험실 사이 산포) · `hikima2022_operando_band_structure_assb` (같은 1저자의 다른 주제).

> **저자**: Kazuhiro Hikima ᵃ · Nguyen Huu Huy Phuc ᵃ · Hirofumi Tsukasaki ᵇ · Shigeo Mori ᵇ · Hiroyuki Muto ᶜ · **Atsunori Matsuda** ᵃ (교신). ᵃ·ᶜ Toyohashi University of Technology · ᵇ Osaka Prefecture University. 방사광 측정은 Kyoto University 의 두 사람이 했다고 감사의 말에 적음 (p.6).
>
> **서지 (p.1)**: *RSC Adv.* **2020**, 10, 22304–22310 · 접수 2020-03-19 · 게재 승인 2020-06-05 · 발행 2020-06-10 · CC-BY-NC 3.0. 지원 = NEDO 의 SOLiD-EV 과제 (JPNP18003) · SPring-8 과제 2019B1500. 이해 충돌 없음 신고.
>
> **본 그림**: `Fig. 1`–`Fig. 7` · `Fig. S1`–`Fig. S3` 전부 (크롭 + 원 화소 확대). **안 본 그림**: 없음.

---

## 0. 먼저 알 것

| 물음 | 이 논문이 준 답 | 위치 |
|---|---|---|
| 금속이 어디에 있다고 했나 | 격자가 아니라 **입자 사이 입계와 (또는) 나노 결정 사이 도메인 경계** 라고 적었다. 그러나 같은 문단 끝에서 *"there was no direct evidence of the doping element at the grain boundary, nor of a change in grain boundary resistance"* 라고도 적었다 | p.5 · `txt_p5_gb_no_direct_evidence` |
| 둘째 상은 무엇이 표시됐나 | 금속이 든 것 = **CaS** (Ca · 섞은 비 0.2) · **YCl₃** (Y · 섞은 비 0.1). 금속이 없는 것 = **Li₂S** — 치환 안 한 시료 (`Fig. 6`) 에도 표시돼 있다 | p.2 · p.4 · p.5 · `Fig. 1` · `Fig. 6` |
| 열처리를 했나 | **안 했다** (600 rpm · 20 h 볼밀만) | p.2 · `txt_p2_synthesis_600rpm_20h_no_heat` |
| σ 는 얼마나 올랐나 | 50 °C 에서 2.6 → 13 mS/cm (Y · 섞은 비 0.02). 상온에서는 '조금' (1.3 → 1.4–2.0) | p.1 · p.3–4 · `Fig. 5` |
| 조심할 것 | ① `Fig. 3` · `Fig. 5` 의 Zn 시료 라벨이 Zr 로 적혀 있다 ② `Fig. 1` 과 `Fig. 3` 에서 **서로 다른 금속의 무늬 두 쌍이 잡음까지 겹쳐 보인다** (§5.4) ③ 적힌 σ 의 일부가 SI 의 저항과 맞지 않는다 (§9) | §5.4 · §9 |

비유 하나: 밀가루 (Li₆PS₅Cl) 를 반죽하며 소금 (금속 염) 을 조금 뿌린 셈이다. 구웠다면 소금이 반죽에 스며들 틈이 있지만, 이 논문은 **일부러 굽지 않고** 소금이 반죽 덩어리 사이에 남은 상태를 만들려 했고, 결과도 그렇게 읽었다.

## 1. 한 줄 요약

Li₆PS₅Cl 원료에 CaS · SrS · BaS · ZnCl₂ · AlCl₃ · YCl₃ 를 섞은 비 0.01–0.2 로 넣고 **볼밀만** 해서 (열처리 없음) 만든 가루는, 저자 말로 '봉우리 이동이 없고' 50 °C 위에서만 전체 σ 가 크게 오른다 (0.98Li₆PS₅Cl–0.02YCl₃ 13 mS/cm ↔ 무첨가 2.6 · 50 °C) [본문 p.1 · p.4]. 저자는 도핑 원소가 입계에 남아 입계 저항을 낮춘다고 읽지만, 그 직접 증거는 없다고 스스로 적었다 [본문 p.5].

## 2. 메타 · 동기 · 질문

- **동기 (p.1)**: argyrodite 의 σ 를 올리는 길로 S²⁻ 자리 치환 (Se · Te · Cl) 과 P⁵⁺ 자리 치환 (Si · Ge · Sn) 이 많이 연구됐고, Li⁺ 자리에 다가 양이온을 넣는 길은 Li₅.₄Al₀.₂PS₅Br (2.4 mS/cm · Rietveld 로 Al³⁺ 의 Li 자리 확인 · ref 20) 이 최근 나왔다 [본문 · 2 차 인용 · `txt_p1_ref20_li_site_al`]. ref 20 의 카드 (`zhang2020_…` §3d) 는 그 점유가 명목 조성으로 묶인 값이라고 적었다 → '확인' 은 이 논문의 표현으로만 옮긴다.
- **빈칸 (p.2)**: 다른 양이온을 **입계에** 넣어 argyrodite 의 σ 를 올린 연구는 없다.
- **목적 (p.2)**: *"to introduce another cation element without causing substitution of the Li6PS5Cl crystal lattice"* · *"without solid solution formation"* [본문 · `txt_p2_aim_without_substitution`]. 곧 이 논문은 처음부터 **격자 치환을 피하려는** 설계다. 치환을 시도해 실패한 논문으로 읽으면 안 된다 [카드 해석].
- **순서**: Ca 로 섞은 비를 훑기 (0–0.2) → 좋은 비 (0.02 · 0.03) 로 다른 금속 다섯 → 가장 좋은 Y 를 방사광 XRD · TEM 으로 보기.

## 3. 조성 표 — 만든 조성 전부

> 이 표는 `litdb/_curation/cation_series_lpscl_2026_12_23.tsv` 에 넣을 줄과 같다. 논문의 x 는 **몰 섞은 비** (1 − x)Li₆PS₅Cl–xMX 의 x 다. 화학식 단위 (P 1 개) 당 금속 수는 **x/(1 − x)** 다 — Li₆PS₅Cl 이 (1 − x) 몰이면 P 도 (1 − x) 몰이기 때문이다 [카드 산술]. 아래에서 '섞은 비' 와 '화학식당' 을 늘 나눠 적는다.

| slug | 금속 | 전구체 | 화학식(논문 그대로) | 화학식 단위당 금속 수 x | 가정한 자리와 근거 | 함께 바뀐 원소 | 호스트 Cl 수 | 볼밀 조건 | 열처리 | 회절 | 저자가 표시한 둘째 상 | 그 상에 그 금속이 들었나 | 저자 표시 없는데 보이는 봉우리 [판독] | 저자 문장(영어 · 쪽) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling | 없음 (무치환) | Li2S · P2S5 · LiCl | Li6PS5Cl (x = 0) | 0 | 해당 없음 · a = 9.862(3) Å (p.3) | 없음 | 1 | Pulverisette 7 · 600 rpm 20 h · 지르코니아 45 ml · 10 mm 공 15 개 · 건조 Ar (p.2) · 공/분말 질량비 [미확인] | 열처리 없음 ("without a further heat treatment step" · p.2) | Fig. 1 (맨 아래) · Fig. 3 (맨 아래) · Fig. 6 방사광 (맨 위) | 본문: Li2S 봉우리 세기가 pure Li6PS5Cl 등 세 시료에서 조금 다르다 (p.5) / 그림: Fig. 6 에 Li2S (▼ ≈27°) · Fig. 1 · Fig. 3 은 표시 없음 | 아니오 (Li2S · 넣은 금속이 없음) | Fig. 1 (10–50°) · Fig. 3 (10–60°): 27.0° 는 잡음 크기 (봉우리로 못 가름) · Fig. 3 의 55.2 · 59.3° 약한 봉우리 (저자의 • 없음 · argyrodite 531 · 620 자리와 겹침 [카드 산술]) · 그 밖 없음 / Fig. 6 (10–60°): ▼ 자리 27.07° · 53.2° 어깨 (Li2S 자리와 겹침) · 21.45° 는 선 두께만 한 아주 약한 돌기 (못 가름) · 29.4° 어깨 없음 · 33° 없음 | "the peak intensities of Li2S were slightly different in the pure Li6PS5Cl, 0.98Li6PS5Cl–0.02YCl3, and 0.9Li6PS5Cl–0.1YCl3 samples" (p.5) |
| hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling | Ca | CaS + Li2S · P2S5 · LiCl | (1 − x)Li6PS5Cl–xCaS · x = 0.01 (Fig. 2b 가로축은 "x in Li6−2xCaxPS5Cl") | [카드 산술] 0.01/(1−0.01) = 0.0101 | 격자 자리를 가정하지 않음 — "without causing substitution" 이 목적 (p.2) · 저자는 도핑 원소가 입계 · 도메인 경계에 남았다고 적음 (p.5). 근거: 봉우리 이동 없음 (p.2–3) · 이 조성의 격자 상수 · 정련 없음 | S 만 늘어남 (P 1 개당 S 5 → 5.0101) · Li 6 · Cl 1 그대로 [카드 산술 · 식대로 섞었을 때] · O · F 없음 | 1 | Pulverisette 7 · 600 rpm 20 h · 지르코니아 45 ml · 10 mm 공 15 개 · 건조 Ar (p.2) · 공/분말 질량비 [미확인] | 열처리 없음 ("without a further heat treatment step" · p.2) | 안 보임 (Fig. 1 에 없음 · σ 만 Fig. 2 · 임피던스 Fig. S1b) | 표시 없음 (이 조성의 회절을 싣지 않음 · 본문은 x 0.1 아래 전체에 CaS 봉우리가 없다고만 적음 p.2) · 본문 p.5 의 Li2S 문장 ("all doped samples") 이 Ca 시료까지 가리키는지는 [미확인] | 해당 없음 | 볼 그림 없음 | "No CaS peaks were detected at doping levels below an x value of 0.1" (p.2) |
| hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling | Ca | CaS + Li2S · P2S5 · LiCl | (1 − x)Li6PS5Cl–xCaS · x = 0.02 (Fig. 2b 가로축은 "x in Li6−2xCaxPS5Cl") | [카드 산술] 0.02/(1−0.02) = 0.0204 | 격자 자리를 가정하지 않음 — "without causing substitution" 이 목적 (p.2) · 저자는 도핑 원소가 입계 · 도메인 경계에 남았다고 적음 (p.5). 근거: 봉우리 이동 없음 (p.2–3) · 이 조성의 격자 상수 · 정련 없음 | S 만 늘어남 (P 1 개당 S 5 → 5.0204) · Li 6 · Cl 1 그대로 [카드 산술 · 식대로 섞었을 때] · O · F 없음 | 1 | Pulverisette 7 · 600 rpm 20 h · 지르코니아 45 ml · 10 mm 공 15 개 · 건조 Ar (p.2) · 공/분말 질량비 [미확인] | 열처리 없음 ("without a further heat treatment step" · p.2) | 안 보임 (Fig. 1 에 없음 · σ 만 Fig. 2 · 임피던스 Fig. S1c) | 표시 없음 (이 조성의 회절을 싣지 않음 · 본문은 x 0.1 아래 전체에 CaS 봉우리가 없다고만 적음 p.2) · 본문 p.5 의 Li2S 문장 ("all doped samples") 이 Ca 시료까지 가리키는지는 [미확인] | 해당 없음 | 볼 그림 없음 | "Notably, the ionic conductivity of x = 0.02 was drastically improved." (p.3) |
| hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling | Ca | CaS + Li2S · P2S5 · LiCl | (1 − x)Li6PS5Cl–xCaS · x = 0.03 (Fig. 2b 가로축은 "x in Li6−2xCaxPS5Cl") | [카드 산술] 0.03/(1−0.03) = 0.0309 | 격자 자리를 가정하지 않음 — "without causing substitution" 이 목적 (p.2) · 저자는 도핑 원소가 입계 · 도메인 경계에 남았다고 적음 (p.5). 근거: 봉우리 이동 없음 (p.2–3) · 이 조성의 격자 상수 · 정련 없음 | S 만 늘어남 (P 1 개당 S 5 → 5.0309) · Li 6 · Cl 1 그대로 [카드 산술 · 식대로 섞었을 때] · O · F 없음 | 1 | Pulverisette 7 · 600 rpm 20 h · 지르코니아 45 ml · 10 mm 공 15 개 · 건조 Ar (p.2) · 공/분말 질량비 [미확인] | 열처리 없음 ("without a further heat treatment step" · p.2) | Fig. 1 | 표시 없음 · 본문 p.5 의 Li2S 문장 ("all doped samples") 이 Ca 시료까지 가리키는지는 [미확인] | 해당 없음 | 27.1° 약한 돌기 (잡음의 약 4 배 · Li2S 자리와 겹침 · 같은 그림 x = 0 에서는 못 가름) · 22° 없음 · 본 범위 10–50° · ⚠ 이 무늬는 Fig. 3 의 0.97–0.03 SrS 와 잡음까지 겹쳐 보인다 (상관 0.78 · 카드 §5.4) | "This indicated that Ca2+ was not incorporated into the Li6PS5Cl crystal lattice and a solid solution, such as Li6−2xCaxPS5Cl, did not form during planetary ball milling without heat treatment." (p.3) |
| hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling | Ca | CaS + Li2S · P2S5 · LiCl | (1 − x)Li6PS5Cl–xCaS · x = 0.05 (Fig. 2b 가로축은 "x in Li6−2xCaxPS5Cl") | [카드 산술] 0.05/(1−0.05) = 0.0526 | 격자 자리를 가정하지 않음 — "without causing substitution" 이 목적 (p.2) · 저자는 도핑 원소가 입계 · 도메인 경계에 남았다고 적음 (p.5). 근거: 봉우리 이동 없음 (p.2–3) · 이 조성의 격자 상수 · 정련 없음 | S 만 늘어남 (P 1 개당 S 5 → 5.0526) · Li 6 · Cl 1 그대로 [카드 산술 · 식대로 섞었을 때] · O · F 없음 | 1 | Pulverisette 7 · 600 rpm 20 h · 지르코니아 45 ml · 10 mm 공 15 개 · 건조 Ar (p.2) · 공/분말 질량비 [미확인] | 열처리 없음 ("without a further heat treatment step" · p.2) | Fig. 1 | 표시 없음 · 본문 p.5 의 Li2S 문장 ("all doped samples") 이 Ca 시료까지 가리키는지는 [미확인] | 해당 없음 | 27.1° 없음 · 22° 없음 · 311 왼쪽 발치 29.2–29.4° 에 계단 같은 것이 있으나 못 가름 (잡음 · 해상도) · 본 범위 10–50° | "All peaks were attributed to Li6PS5Cl (ICSD #259205), indicating that the argyrodite-type phase was formed in all samples." (p.2) |
| hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling | Ca | CaS + Li2S · P2S5 · LiCl | (1 − x)Li6PS5Cl–xCaS · x = 0.1 (Fig. 2b 가로축은 "x in Li6−2xCaxPS5Cl") | [카드 산술] 0.1/(1−0.1) = 0.1111 | 격자 자리를 가정하지 않음 — "without causing substitution" 이 목적 (p.2) · 저자는 도핑 원소가 입계 · 도메인 경계에 남았다고 적음 (p.5). 근거: 봉우리 이동 없음 (p.2–3) · 이 조성의 격자 상수 · 정련 없음 | S 만 늘어남 (P 1 개당 S 5 → 5.1111) · Li 6 · Cl 1 그대로 [카드 산술 · 식대로 섞었을 때] · O · F 없음 | 1 | Pulverisette 7 · 600 rpm 20 h · 지르코니아 45 ml · 10 mm 공 15 개 · 건조 Ar (p.2) · 공/분말 질량비 [미확인] | 열처리 없음 ("without a further heat treatment step" · p.2) | Fig. 1 | 표시 없음 (본문은 "below an x value of 0.1" 이라 0.1 자체는 글로 말하지 않음) · 본문 p.5 의 Li2S 문장 ("all doped samples") 이 Ca 시료까지 가리키는지는 [미확인] | 해당 없음 | 27.1° 는 잡음 크기 (못 가름) · 22° 없음 · 본 범위 10–50° · ⚠ 이 무늬는 Fig. 3 의 0.98–0.02 AlCl3 와 잡음까지 겹쳐 보인다 (상관 0.73 · 카드 §5.4) | "no peak shifts were observed in the (1 − x)Li6PS5Cl–xCaS samples within the investigated degree of substitution." (p.2–3) |
| hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling | Ca | CaS + Li2S · P2S5 · LiCl | (1 − x)Li6PS5Cl–xCaS · x = 0.2 (σ 없음) | [카드 산술] 0.2/(1−0.2) = 0.2500 | 격자 자리를 가정하지 않음 — "without causing substitution" 이 목적 (p.2) · 저자는 도핑 원소가 입계 · 도메인 경계에 남았다고 적음 (p.5). 근거: 봉우리 이동 없음 (p.2–3) · 이 조성의 격자 상수 · 정련 없음 | S 만 늘어남 (P 1 개당 S 5 → 5.2500) · Li 6 · Cl 1 그대로 [카드 산술 · 식대로 섞었을 때] · O · F 없음 | 1 | Pulverisette 7 · 600 rpm 20 h · 지르코니아 45 ml · 10 mm 공 15 개 · 건조 Ar (p.2) · 공/분말 질량비 [미확인] | 열처리 없음 ("without a further heat treatment step" · p.2) | Fig. 1 | 본문: CaS (22° · ICSD #28902 · p.2) / 그림: CaS (○ 22° 한 봉우리) · 본문 p.5 의 Li2S 문장 ("all doped samples") 이 Ca 시료까지 가리키는지는 [미확인] | 예 (CaS) | 없음 (표시된 21.96° 말고는 · 27.1° 는 잡음 크기 · 본 범위 10–50°) · 21.96° 선은 폭 ≈0.2° 로 argyrodite 선보다 훨씬 좁다 | "a CaS peak was observed at 22° when x was 0.2 (assigned using ICSD #28902 as a reference). The argyrodite-type Li6PS5Cl structure was maintained despite the formation of CaS." (p.2) |
| hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling | Sr | SrS + Li2S · P2S5 · LiCl | 0.97 Li6PS5Cl - 0.03 SrS | [카드 산술] 0.03/(1−0.03) = 0.0309 | 격자 자리를 가정하지 않음 — "without causing substitution" 이 목적 (p.2) · 저자는 도핑 원소가 입계 · 도메인 경계에 남았다고 적음 (p.5). 근거: 봉우리 이동 없음 (p.4) · 이 조성의 격자 상수 · 정련 없음 | S 만 늘어남 (P 1 개당 S 5 → 5.0309) · Li 6 · Cl 1 그대로 [카드 산술 · 식대로 섞었을 때] · O · F 없음 | 1 | Pulverisette 7 · 600 rpm 20 h · 지르코니아 45 ml · 10 mm 공 15 개 · 건조 Ar (p.2) · 공/분말 질량비 [미확인] | 열처리 없음 ("without a further heat treatment step" · p.2) | Fig. 3 (맨 위) | 본문: Li2S (2θ ≈ 27° · ICSD #196932 · "at both of the doping levels" · p.4) / 그림 (Fig. 3): 표시 없음 | 아니오 (Li2S · Sr 없음) | 27.1° 약한 돌기 (본문이 Li2S 라고 한 자리 · 그림에는 표시 없음) · 55.2 · 59.3° 약한 봉우리 (저자의 • 없음 · argyrodite 531 · 620 자리와 겹침 [카드 산술]) · 그 밖 없음 · 본 범위 10–60° · ⚠ Fig. 1 의 Ca x = 0.03 과 잡음까지 겹쳐 보인다 (상관 0.78) | "Li2S was confirmed at both of the doping levels based on the diffraction peak at 2θ ≈ 27° assigned by Li2S (ICSD #196932)." (p.4) |
| hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling | Ba | BaS + Li2S · P2S5 · LiCl | 0.97 Li6PS5Cl - 0.03 BaS | [카드 산술] 0.03/(1−0.03) = 0.0309 | 격자 자리를 가정하지 않음 — "without causing substitution" 이 목적 (p.2) · 저자는 도핑 원소가 입계 · 도메인 경계에 남았다고 적음 (p.5). 근거: 봉우리 이동 없음 (p.4) · 이 조성의 격자 상수 · 정련 없음 | S 만 늘어남 (P 1 개당 S 5 → 5.0309) · Li 6 · Cl 1 그대로 [카드 산술 · 식대로 섞었을 때] · O · F 없음 | 1 | Pulverisette 7 · 600 rpm 20 h · 지르코니아 45 ml · 10 mm 공 15 개 · 건조 Ar (p.2) · 공/분말 질량비 [미확인] | 열처리 없음 ("without a further heat treatment step" · p.2) | Fig. 3 (아래에서 둘째) | 본문: Li2S (2θ ≈ 27° · ICSD #196932 · "at both of the doping levels" · p.4) / 그림 (Fig. 3): 표시 없음 | 아니오 (Li2S · Ba 없음) | 27.2° 뚜렷한 작은 봉우리 (잡음의 약 7 배 · 본문이 Li2S 라고 한 자리) · 55.2 · 59.3° 약한 봉우리 (저자의 • 없음 · argyrodite 531 · 620 자리와 겹침 [카드 산술]) · 그 밖 없음 · 본 범위 10–60° | "Although the ionic radii of Sr2+ (1.18 Å), Ba2+ (1.35 Å), Al3+ (0.39 Å), Zn2+ (0.64 Å), and Y3+ (0.90 Å) differ from Li+ (0.59 Å), no peak shifts of were observed" (p.4) |
| hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling | Zn (그림 라벨은 Zr) | ZnCl2 (방법 p.2 · Fig. 3 캡션) + Li2S · P2S5 · LiCl · Fig. 3 안 라벨은 "ZrCl2" · 원료 목록에 Zr 없음 | Fig. 3 라벨 "0.97 Li6PS5Cl - 0.03 ZrCl2" · 캡션은 ZnCl2 · x = 0.03 | [카드 산술] 0.03/(1−0.03) = 0.0309 | 격자 자리를 가정하지 않음 — "without causing substitution" 이 목적 (p.2) · 저자는 도핑 원소가 입계 · 도메인 경계에 남았다고 적음 (p.5). 근거: 봉우리 이동 없음 (p.4) · 이 조성의 격자 상수 · 정련 없음 | Cl 만 늘어남 (P 1 개당 Cl 1 → 1.0619) · Li 6 · S 5 그대로 [카드 산술 · 식대로 섞었을 때] · O · F 없음 | 1 | Pulverisette 7 · 600 rpm 20 h · 지르코니아 45 ml · 10 mm 공 15 개 · 건조 Ar (p.2) · 공/분말 질량비 [미확인] | 열처리 없음 ("without a further heat treatment step" · p.2) | Fig. 3 (아래에서 셋째) | 본문: Li2S (2θ ≈ 27° · ICSD #196932 · "at both of the doping levels" · p.4) / 그림 (Fig. 3): 표시 없음 | 아니오 (Li2S · Zn 없음) | 27.1° 약한 돌기 (잡음의 약 5 배 · 본문이 Li2S 라고 한 자리) · 다른 무늬보다 전체 세기가 약함 (311 높이가 x = 0 의 약 0.4 배) · 55.2 · 59.3° 약한 봉우리 (저자의 • 없음 · argyrodite 531 · 620 자리와 겹침 [카드 산술]) · 그 밖 없음 · 본 범위 10–60° | "Li2S was confirmed at both of the doping levels based on the diffraction peak at 2θ ≈ 27° assigned by Li2S (ICSD #196932)." (p.4) |
| hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling | Zn (그림 라벨은 Zr) | ZnCl2 (방법 p.2 · Fig. 5 캡션) · Fig. 5 안 라벨은 "ZrCl3" | Fig. 5 라벨 "0.97 Li6PS5Cl - 0.02 ZrCl3" (합 0.99) · 캡션은 ZnCl2 · x = 0.02 — 위 줄과 같은 시료인지 [미확인] | [카드 산술] 0.02/(1−0.02) = 0.0204 · 라벨대로면 0.02/0.97 = 0.0206 | 격자 자리를 가정하지 않음 — "without causing substitution" 이 목적 (p.2) · 저자는 도핑 원소가 입계 · 도메인 경계에 남았다고 적음 (p.5). 근거: 봉우리 이동 없음 (p.4 · ZnCl2 시료에 대한 문장 · 이 라벨의 회절은 없음) · 이 조성의 격자 상수 · 정련 없음 | Cl 만 늘어남 (P 1 개당 Cl 1 → 1.0408) · Li 6 · S 5 그대로 [카드 산술 · 식대로 섞었을 때] · O · F 없음 | 1 | Pulverisette 7 · 600 rpm 20 h · 지르코니아 45 ml · 10 mm 공 15 개 · 건조 Ar (p.2) · 공/분말 질량비 [미확인] | 열처리 없음 ("without a further heat treatment step" · p.2) | 안 보임 (이 라벨로는 σ 만 Fig. 5) | 표시 없음 (이 라벨의 회절 없음) | 해당 없음 | 볼 그림 없음 | "The Sr2+, Ba2+ Al3+, and Zr2+ doped Li6PS5Cl exhibited slightly different behavior to the Ca2+ doped sample" (p.4) |
| hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling | Al | AlCl3 + Li2S · P2S5 · LiCl | 0.98 Li6PS5Cl - 0.02 AlCl3 (Fig. 3 · S2) · Fig. 5 라벨은 "0.97 Li6PS5Cl - 0.02 AlCl3" | [카드 산술] 0.02/(1−0.02) = 0.0204 | 격자 자리를 가정하지 않음 — "without causing substitution" 이 목적 (p.2) · 저자는 도핑 원소가 입계 · 도메인 경계에 남았다고 적음 (p.5). 근거: 봉우리 이동 없음 (p.4) · 이 조성의 격자 상수 · 정련 없음 · SEM-EDS 에서 Al 고른 분포 (Fig. S2) | Cl 만 늘어남 (P 1 개당 Cl 1 → 1.0612) · Li 6 · S 5 그대로 [카드 산술 · 식대로 섞었을 때] · O · F 없음 | 1 | Pulverisette 7 · 600 rpm 20 h · 지르코니아 45 ml · 10 mm 공 15 개 · 건조 Ar (p.2) · 공/분말 질량비 [미확인] | 열처리 없음 ("without a further heat treatment step" · p.2) | Fig. 3 (위에서 둘째) | 본문: Li2S (2θ ≈ 27° · ICSD #196932 · "at both of the doping levels" · p.4) / 그림 (Fig. 3): 표시 없음 | 아니오 (Li2S · Al 없음) | 27.1° 는 못 가름 (같은 그림 x = 0 과 같은 크기 · 본문 문장과 달리 봉우리로 서지 않음) · 55.2 · 59.3° 약한 봉우리 (저자의 • 없음 · argyrodite 531 · 620 자리와 겹침 [카드 산술]) · 그 밖 없음 · 본 범위 10–60° · ⚠ Fig. 1 의 Ca x = 0.1 과 잡음까지 겹쳐 보인다 (상관 0.73) | "Li2S was confirmed at both of the doping levels based on the diffraction peak at 2θ ≈ 27° assigned by Li2S (ICSD #196932)." (p.4) |
| hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling | Y | YCl3 + Li2S · P2S5 · LiCl | 0.98Li6PS5Cl–0.02YCl3 (Fig. 3 · 4 · 6 · 7 · S1g) · Fig. 5 라벨은 "0.97 Li6PS5Cl - 0.02 YCl3" | [카드 산술] 0.02/(1−0.02) = 0.0204 | 격자 자리를 가정하지 않음 — "without causing substitution" 이 목적 (p.2) · 저자는 도핑 원소가 입계 · 도메인 경계에 남았다고 적음 (p.5). 근거: 실험실 · 방사광 XRD 봉우리 이동 없음 · 전자 회절 봉우리가 모두 Li6PS5Cl (p.5) · 저자도 "no direct evidence" 라고 적음 (p.5) | Cl 만 늘어남 (P 1 개당 Cl 1 → 1.0612) · Li 6 · S 5 그대로 [카드 산술 · 식대로 섞었을 때] · O · F 없음 | 1 | Pulverisette 7 · 600 rpm 20 h · 지르코니아 45 ml · 10 mm 공 15 개 · 건조 Ar (p.2) · 공/분말 질량비 [미확인] | 열처리 없음 ("without a further heat treatment step" · p.2) | Fig. 3 (가운데 · 위에서 셋째) · Fig. 6 방사광 (가운데) · Fig. 7c,d 전자 회절 | 본문: Li2S (p.4 · p.5) / 그림: Fig. 6 에 Li2S (▼ ≈27°) · Fig. 3 은 표시 없음 · Fig. 7d 는 Li6PS5Cl (◆) 만 | 아니오 (Li2S · Y 없음) | Fig. 3: 27.1° 약한 돌기 · 55.2 · 59.3° 약한 봉우리 (저자의 • 없음 · argyrodite 531 · 620 자리와 겹침 [카드 산술]) / Fig. 6 (10–60°): 29.4° 날카로운 어깨 (뚜렷) · 21.5 · 23.1 · 36.05 · 39.5 · 43.3 · 47.3 · 48.6 · 57.5° 의 아주 작은 봉우리 또는 어깨 (표시 없음) · 53.2° 어깨 (Li2S 자리와 겹침 · x = 0 에도 있음) · x = 0 에는 29.4 · 43.3° 가 없음 · 33 · 47° (YCl3 라고 한 자리) 없음 · 읽기 오차 ±0.1° | "The Li2S starting material was observed in all doped samples" (p.5) |
| hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling | Y | YCl3 + Li2S · P2S5 · LiCl | 0.9Li6PS5Cl–0.1YCl3 (Fig. 6 · Fig. S3 TEM) | [카드 산술] 0.1/(1−0.1) = 0.1111 | 격자 자리를 가정하지 않음 — "without causing substitution" 이 목적 (p.2) · 저자는 도핑 원소가 입계 · 도메인 경계에 남았다고 적음 (p.5). 근거: 전자 회절 봉우리 표시가 모두 Li6PS5Cl (Fig. S3d) · σ 는 원문에 없음 | Cl 만 늘어남 (P 1 개당 Cl 1 → 1.3333) · Li 6 · S 5 그대로 [카드 산술 · 식대로 섞었을 때] · O · F 없음 | 1 | Pulverisette 7 · 600 rpm 20 h · 지르코니아 45 ml · 10 mm 공 15 개 · 건조 Ar (p.2) · 공/분말 질량비 [미확인] | 열처리 없음 ("without a further heat treatment step" · p.2) | Fig. 6 방사광 (맨 아래) · Fig. S3c,d 전자 회절 | 본문: YCl3 (33 · 47° · ICSD #15684) · Li2S (p.5) / 그림: Fig. 6 에 YCl3 (● 두 곳) · Li2S (▼) · Fig. S3d 는 Li6PS5Cl (◆) 만 | 예 (YCl3) · 아니오 (Li2S) | 29.4° 어깨 (x = 0.02 보다 무딤) · 21.45 · 23.2° 아주 작은 봉우리 · 표시된 ● 두 곳은 봉우리가 아니라 넓은 어깨다: ≈32.2–33.5° (가운데 ≈32.8°) · ≈46.5–47.5° · 본 범위 10–60° · 읽기 오차 ±0.1° | "The 0.9Li6PS5Cl–0.1YCl3 sample exhibited diffraction peaks at 2θ ≈ 33° and 47°, which confirmed the presence of YCl3 based on the reference synchrotron XRD patterns of YCl3 (ICSD #15684)." (p.5) |
**표 읽는 법 · 셈**
- 조성은 본문 · 방법 절 · 그림 범례 · SI 를 모두 훑어 14 줄이다. 회절이 실린 것은 11 줄 (무첨가 · Ca 넷 · Sr · Ba · Zn 하나 · Al · Y 둘), 안 실린 것은 셋 (Ca 0.01 · Ca 0.02 · 'ZrCl3 0.02' 라벨) 이다.
- **Zn 두 줄은 한 시료일 수 있다.** `Fig. 3` 은 'ZrCl2 · 0.03', `Fig. 5` 는 'ZrCl3 · 0.02' 로 적었고 두 캡션은 모두 ZnCl₂ 다. 원료 목록 (p.2) 에 Zr 염은 없고 ZnCl₂ 는 있다. 어느 비가 맞는지는 [미확인].
- **Mg²⁺** 는 p.4 문장에 한 번 나온다 (*"the ionic conductivity of the Mg2+, Sr2+, and Ba2+ doped Li6PS5Cl"*). 원료 · 회절 · σ 어디에도 없어 줄을 만들지 않았다 (`txt_p4_sigma_mx_y_highest`).
- `Fig. 5` 범례의 Y · Al · 'Zr' 은 '0.97 … 0.02' 라 합이 0.99 다. 다른 곳 (Fig. 3 · 4 · 6 · 7 · 본문) 의 0.98 을 따랐다.
- **전하와 원소 수** [카드 산술]: CaS · SrS · BaS · ZnCl₂ · AlCl₃ · YCl₃ 는 모두 중성이라 어떤 비로 섞어도 전하 합은 0 이다. 식대로 섞었다면 P 1 개당 Li 는 **6 그대로**이고 음이온이 늘어난다 (황화물 = S 가 금속 수만큼 · 염화물 = Cl 이 금속 수의 2–3 배). Li 를 빼서 빈자리를 만드는 치환식 Li₆₋₂ₓCaₓPS₅Cl 과는 **원료의 양이 다르다**.
- 그런데 `Fig. 2b` 가로축은 *"x in Li6−2xCaxPS5Cl"* 다. 실제로 단 원료의 양은 'an appropriate amount' 뿐이라 (p.2) 두 식 가운데 어느 쪽으로 달았는지는 [미확인] 이다.

## 4. 방법 — 적힌 것 / 안 적힌 것

**합성 (p.2 · `txt_p2_synthesis_600rpm_20h_no_heat`)** [본문] — Li₂S (Mitsuwa 99.9 %) · P₂S₅ (Merck 99 %) · LiCl (Wako 99.9 %) · CaS (Kojundo 99.99 %) · BaS · SrS · YCl₃ · AlCl₃ · ZnCl₂ (Aldrich 99.99 %). 유발 (원문 'agar and a mortar' = agate 오기로 보임) ≈15 분 → 지르코니아 용기 45 ml · 지르코니아 공 10 mm 15 개 · **600 rpm 20 h** · Fritsch Pulverisette 7. *"The samples were recovered and characterized without a further heat treatment step."* 전 과정 건조 Ar.

**회절 (p.2 · `txt_p2_xrd_synchrotron_conditions`)** [본문] — 실험실 XRD: Rigaku Ultima IV · Be 창 밀봉 홀더 · 그림 축 표기 Cu Kα. 방사광: SPring-8 BL02B2 · **0.6199 Å** · 석영 모세관 ≈0.3 mm 진공 봉입 · Debye–Scherrer. `Fig. 6` 은 1.541 Å 로 바꿔 그림.

**현미경** [본문 p.2] — FE-SEM + EDS JSM-7800F. FE-TEM JEM-2100F 200 kV · 비정질 탄소막 Cu 그리드 · 진공 이송 홀더 · 명시야 · HCDF (빔을 기울여 돌리며 찍는 암시야 — 회절하는 나노 결정이 밝게 보인다) · 전자 회절 (ED) → 'ProcessDiffraction' 으로 1 차원 세기 곡선.

**임피던스 (p.2 · `txt_p2_eis_500mpa_carbon_paper` · 식 `eq_sigma_l_over_SR`)** [본문] — Solartron SI 1260 · 10⁶–10 Hz · 건조 Ar 흐름 · 펠릿 ≈100 mg · 지름 ≈10 mm · 두께 ≈1 mm · **500 MPa** 일축 가압 (상온) · PEEK 홀더 · 탄소 종이 두 장 (차단 전극) · 상온 → 110 °C 로 올리며 온도마다 1 h. **σ = (l/S)(1/R)** · R = Nyquist 실수축 절편 = 입계 + 벌크 저항의 합 (p.3).

**안 적힌 것** [모두 미확인]: 원료를 단 양 · 공/분말 질량비 · 돌리고 쉬는 간격 · XRD 스캔 속도 · 봉우리 위치를 낸 방법 · 격자 상수를 낸 방법과 자료 (실험실 / 방사광) · **넣은 시료의 격자 상수** · 정련 여부 · 측정 중 누른 압력 · 상대 밀도 · 펠릿마다의 두께 · σ 의 오차와 반복 수 · Ea 를 맞춘 식 (ln σ 인지 ln σT 인지) · 전자 전도도.

**계산 없음** — DFT · MD · MLIP 모두 원문에 없다. **수분 (H₂S) · 양극 전지 · Li 대칭 셀 · CCD 시험도 원문에 없다.**

## 5. 회절을 다시 본 절 — 저자의 표시와 판독을 나눔

### 5.1 저자의 표시와 문장

| 그림 | 시료 (섞은 비) | 저자가 그림에 표시한 것 | 저자가 글로 쓴 것 |
|---|---|---|---|
| `Fig. 1` (Cu Kα · 10–50°) | Ca 0 · 0.03 · 0.05 · 0.1 | argyrodite (•) 만 | *"All peaks were attributed to Li6PS5Cl"* · *"No CaS peaks were detected at doping levels below an x value of 0.1"* (p.2) |
| 〃 | Ca 0.2 | argyrodite + **CaS (○) 한 봉우리** | *"a CaS peak was observed at 22° when x was 0.2"* (p.2 · `txt_p2_cas_peak_x02`) |
| `Fig. 3` (Cu Kα · 10–60°) | 무첨가 · Ba 0.03 · 'Zr' 0.03 · Y 0.02 · Al 0.02 · Sr 0.03 | argyrodite (•) 만 | *"Li2S was confirmed at both of the doping levels based on the diffraction peak at 2θ ≈ 27°"* (p.4 · `txt_p4_li2s_27deg_no_shift`) — **글에는 있고 그림에는 표시가 없다** |
| `Fig. 6` (방사광 · 10–60°) | 무첨가 · Y 0.02 | argyrodite (표시 없음) + **Li₂S (▼)** | *"The Li2S starting material was observed in all doped samples"* (p.5) |
| 〃 | Y 0.1 | **Li₂S (▼) + YCl₃ (● 두 곳)** | *"diffraction peaks at 2θ ≈ 33° and 47°, which confirmed the presence of YCl3"* (p.5 · `txt_p5_ycl3_peaks_x01`) |
| `Fig. 7d` · `Fig. S3d` (전자 회절) | Y 0.02 · Y 0.1 | Li₆PS₅Cl (◆) 만 | *"all peaks in the pattern were attributed to Li6PS5Cl"* (p.5 · Y 0.02 에 대한 문장) |

### 5.2 저자 표시는 없는데 보이는 것 [판독]

argyrodite 선은 a = 9.84–9.86 Å 의 F-43m 으로 셈한 자리 (15.6 · 18.0 · 25.5 · 30.1 · 31.4 · 36.5 · 39.9 · 41.0 · 45.1 · 48.0 · 52.5 · 55.1 · 56.0 · 59.3°) 로 갈라냈다 [카드 산술]. 상 이름은 붙이지 않는다. 이 자리에 있으면서 저자의 • 가 없는 것은 `Fig. 3` 여섯 무늬 모두의 ≈55.2 · ≈59.3° 약한 봉우리다 (531 · 620 자리). 아래 표의 '그 밖' 은 이 둘을 뺀 나머지다.

| 시료 | 27.1° (세기 = 화소 높이 ÷ 그 무늬의 잡음) | 그 밖 |
|---|---|---|
| 무첨가 (`Fig. 1` · `Fig. 3`) | ≈1 배 — 못 가름 | 없음 |
| Ca 0.03 | ≈4 배 — 약한 돌기 | 없음 |
| Ca 0.05 | 0 — 없음 | 29.2–29.4° 발치의 계단은 못 가름 |
| Ca 0.1 | ≈1 배 — 못 가름 | 없음 |
| Ca 0.2 | ≈0 | 표시된 21.96° 뿐 |
| Sr 0.03 | ≈4 배 | 없음 |
| Ba 0.03 | ≈7 배 (27.2°) | 없음 |
| Zn 0.03 (라벨 Zr) | ≈5 배 | 무늬 전체가 약하다 (311 높이가 무첨가의 ≈0.4 배) |
| Al 0.02 | ≈1–2 배 — 못 가름 | 없음 |
| Y 0.02 (실험실) | ≈4 배 | 없음 |
| 무첨가 (방사광) | ▼ 자리 27.07° 뚜렷 | 53.2° 어깨 (Li₂S 자리와 겹침) |
| Y 0.02 (방사광) | ▼ 자리 뚜렷 | **29.4° 의 날카로운 어깨** · 21.5 · 23.1 · 36.05 · 39.5 · 43.3 · 47.3 · 48.6 · 57.5° 의 아주 작은 봉우리 / 어깨 · 53.2° 어깨 (Li₂S 자리와 겹침 · 무첨가에도 있음) |
| Y 0.1 (방사광) | ▼ 자리 약함 | 29.4° 의 무딘 어깨 · 21.45 · 23.2° |

- **본문의 'Li₂S 가 두 비 모두에서 확인됐다' 는 `Fig. 3` 에서 Al 0.02 에 대해서는 눈으로 확인되지 않는다** [판독]. Ba · Zn · Y · Sr 에서는 보인다.
- **방사광 Y 0.02 의 표시 없는 작은 봉우리 묶음**: 21.5° 를 뺀 여덟 자리는 방해석 (CaCO₃) 선을 a 4.990 · c 17.06 Å 로 셈한 자리 (23.06 · 29.41 · 35.98 · 39.42 · 43.17 · 47.11 과 47.51 · 48.52 · 57.41°) 와 0.2° 안에서 겹친다 (47.3° 는 두 선의 가운데) [카드 산술 · 격자값은 원문 밖의 널리 알려진 값]. 이 시료에 Ca 원료는 없으므로 **겹친다는 것까지만** 적는다. 원문은 이 봉우리들을 말하지 않는다. 무첨가에는 29.4 · 43.3° 가 없다.
- **YCl₃ 라고 한 두 자리는 봉우리보다 넓은 어깨다** (≈32.2–33.5° · ≈46.5–47.5°). 같은 그림의 Li₂S 선 (폭 ≈0.25°) 보다 몇 배 넓다. 참조 막대가 없어 YCl₃ 의 다른 선과 견줄 수 없다.
- **CaS 라고 한 22° 봉우리**: 21.96° 는 d = 4.04 Å 다 [카드 산술]. 암염 꼴 CaS (a ≈ 5.69 Å · 원문 밖의 널리 알려진 값) 에서 가장 긴 간격은 a/√3 ≈ 3.29 Å 라 가장 낮은 선이 27.1° 이고, 센 선은 31.4° · 45.0° 다. 셋은 차례로 Li₂S 27° · argyrodite 222 · argyrodite 422 와 겹친다. → (가) 22° 가 어떻게 CaS 로 배정됐는지 이 카드로는 설명하지 못한다 (ICSD #28902 의 내용은 [미확인]). (나) 섞은 비 0.1 아래에서 '22° 가 없다' 는 것은 CaS 의 센 선이 없다는 뜻이 아니다 — 센 선 자리는 argyrodite 에 가려 있다 [카드 해석].

- **넣은 염의 무게 몫** [카드 산술 · 식대로 섞고 염이 그대로 남았다고 칠 때의 위쪽 끝 · x·M(염) ÷ (x·M(염) + (1 − x)·268.4)]: 저자가 표시한 두 시료는 CaS 0.2 가 **6.3 wt%**, YCl₃ 0.1 이 **7.5 wt%** 다. 표시가 없는 시료는 CaS 0.03 · 0.05 · 0.1 이 0.8 · 1.4 · 2.9, SrS 0.03 1.4 · BaS 0.03 1.9 · ZnCl₂ 0.03 1.5 · AlCl₃ 0.02 1.0 · YCl₃ 0.02 1.5 wt% 다. 곧 표시가 있는 쪽과 없는 쪽은 넣은 양부터 두 배 넘게 다르다. 원문에 검출 한계나 상 분율이 없어 '표시 없음' 이 몇 wt% 아래를 뜻하는지는 [미확인].

### 5.3 '봉우리 이동 없음' 의 분해능

- 저자의 핵심 근거는 *"No peak shifts were observed"* 다. 그러나 **넣은 시료의 격자 상수는 한 번도 주지 않았다**. 준 것은 무첨가의 9.862(3) Å 하나다 (p.3 · `txt_p3_ca_not_incorporated_lattice`).
- 실험실 무늬에서는 **무첨가의 봉우리가 넣은 시료들보다 낮은 각에 있다** [판독]: 220 이 25.50° ↔ 25.57–25.71° · 511 이 47.8–47.9° ↔ 47.9–48.05° (Ca 0.2 만 무첨가와 같음). 차이가 각도에 따라 커지지 않고 거의 일정해서 (Ba: +0.19 · +0.21 · +0.19° at 25.5 · 47.8 · 52.4°) 격자 변화보다 시료 높이 차이의 꼴이다 [카드 해석]. 원문은 이 어긋남을 말하지 않는다.
- 방사광에서 무첨가 → Y 0.02 → Y 0.1 은 440 이 52.56 → 52.60 → 52.62° 로 읽힌다 [판독]. 화소 하나가 0.059° 라 이 차이는 **읽기 한계 안**이다.
- 상대 논문이 Y 0.02 에 적은 격자 변화 (9.8401 → 9.8349 Å) 가 여기서도 일어났다면 440 은 0.03° 만 움직인다 [카드 산술 · Δ2θ = 2 tanθ · Δa/a]. 곧 **이 논문의 그림으로는 그 크기의 이동을 있다고도 없다고도 할 수 없다.** 정련한 격자 상수가 있어야 갈린다.

### 5.4 서로 다른 라벨의 무늬가 겹쳐 보이는 문제 ⚠

`Fig. 1` 과 `Fig. 3` 을 화소로 옮긴 뒤, 봉우리가 없는 네 구간 (10.6–14.4 · 18.9–24.3 · 33.8–38.9 · 41.6–43.8°) 에서 느린 바탕을 빼고 **잡음끼리의 상관**을 봤다. 보통 따로 잰 두 무늬의 잡음은 닮지 않는다. [판독 + 카드 산술]

| 견준 짝 | 잡음 상관 | 뜻 |
|---|---|---|
| (기준) `Fig. 1` 무첨가 ↔ `Fig. 3` 무첨가 | 0.83 | 같은 라벨을 두 그림에서 읽었을 때의 크기 (기준) |
| (기준) 그 밖의 다른 라벨끼리 | −0.04 – 0.33 | 겹쳐 보이지 않는 짝의 크기 |
| **`Fig. 1` Ca 0.03 ↔ `Fig. 3` Sr 0.03** | **0.78** | 라벨은 다른 금속 · 상관은 위 기준과 비슷한 크기 |
| **`Fig. 1` Ca 0.1 ↔ `Fig. 3` Al 0.02** | **0.73** | 〃 |
| 이 논문 ↔ 상대 논문 `Fig. 1`: 무첨가 0.70 · Ba 0.74 · Zn 0.77 · Y 0.79 · Al 0.83 · Ca 0.05 0.84 · Ca 0.1 0.84 · Ca 0.03 0.84 | 0.70–0.84 | 두 논문의 같은 금속 무늬끼리 |
| 이 논문 Ca 0.03 ↔ 상대 논문 Li₅.₉₉Ca₀.₀₀₅PS₅Cl 0.87 · Li₅.₉₄Mg₀.₀₃PS₅Cl 0.86 | 0.86–0.87 | 라벨이 다른데 같은 크기 |

- 이 카드가 말하는 것은 **'그림으로는 같은 무늬로 보인다' 까지**다. 까닭은 모르고 원자료도 없다 [미확인].
- **값은 재는 법에 따라 달라진다**: 이 표는 바탕을 0.9° 이동 평균으로 뺐고 상대 카드 (`toan2024_…` §5.4) 는 구간마다 3 차식으로 뺐다. 그래서 두 논문 사이의 같은 짝이 여기서는 0.70–0.84, 거기서는 0.67–0.92 다. 3 차식으로 다시 재면 Ca 0.03 ↔ Sr 0.03 은 0.89, Ca 0.1 ↔ Al 0.02 는 0.87, 두 무첨가는 0.90 이다. 겹쳐 보이는 짝은 두 법에서 같다. 겹치지 않는 짝은 0.35 이하이고 **Ca 0.05 ↔ Ca 0.2 하나만 0.24 → 0.41–0.49 로 흔들린다** [판독 + 카드 산술 · `Fig. 1` · `Fig. 3`]. 두 카드의 상관 값끼리는 견주지 않고, 저마다의 기준과만 견준다.
- **Zn 짝도 겹쳐 보인다**: 위의 0.77 은 라벨 색 화소만 따라 읽은 값이고, 읽는 법에 따라 네 구간 합이 ≈0.7–0.9 다. 이 논문의 `Fig. 3` 에서는 y 축 눈금이 이 곡선 바로 아래 (≈11° 까지) 에 있어, 눈금까지 선으로 함께 읽으면 첫 구간 (10.6–14.4°) 만 0.1–0.4 로 떨어진다. 그래서 눈금을 빼고 읽는다. 첫 구간을 뺀 세 구간은 따로 0.84–0.93 이다. 무늬가 약해 (311 높이가 무첨가의 ≈0.4 배) 다른 짝보다 읽는 법에 더 흔들린다 [판독 + 카드 산술 · `Fig. 3` ↔ 상대 논문 `Fig. 1` b].
- **그래서 생기는 제약**: (1) `Fig. 3` 의 Sr 0.03 · Al 0.02 무늬 (또는 `Fig. 1` 의 Ca 0.03 · Ca 0.1 무늬) 가 정말 그 조성의 것인지 이 논문만으로는 확인할 수 없다. (2) 이 논문과 상대 논문의 실험실 회절을 **서로 독립인 두 번의 확인으로 세지 않는다.** (3) `Fig. 6` 방사광 셋은 상대 논문에 짝이 없어 이 문제에서 벗어나 있다.

## 6. 핵심 수치

**조건 공통**: 전체 σ (벌크 + 입계 합 · 분리 못 함) · 500 MPa 냉간 가압 펠릿 · 탄소 종이 차단 전극 · 측정 중 압력 [미확인] · 상대 밀도 [미확인]. 온도는 `Fig. S1` 기준 26 · 50 · 70 · 90 · 110 °C 이고 **Y 0.02 의 상온은 21 °C** 다 (`Fig. S1` g).

### 6a. Ca 시리즈 (mS/cm) — 26 °C 와 Ea 는 [본문 p.3 · `txt_p3_ca_sigma_ea`] · 나머지는 따로 적지 않으면 [판독 `Fig. 2` · ±3 %]

| 섞은 비 x | 화학식당 [카드 산술] | 26 °C | 50 °C | 70 °C | 90 °C | 110 °C | Ea (eV) [본문] | Ea 다시 셈 (50–110 °C) ln σ / ln σT [카드 산술] |
|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 1.3 (25 °C) | 2.6 [본문] | 3.4 [본문] | 4.3 | 5.95 | **0.17** | 0.14 / 0.17 |
| 0.01 | 0.0101 | 1.6 | 3.7 | 4.9 | 7.0 | ≈13 | 0.21 | 0.22 / 0.25 |
| 0.02 | 0.0204 | 1.5 | 6.4 | 11.3 | 17.6 | ≈22 | 0.23 | 0.23 / 0.26 |
| 0.03 | 0.0309 | 1.6 | 6.4 | **12.9** [본문] | 22.4 | ≈31 | 0.28 | 0.29 / 0.32 |
| 0.05 | 0.0526 | 1.4 | 5.5 | 10.5 | 18.1 | ≈26 | 0.28 | 0.28 / 0.31 |
| 0.1 | 0.1111 | 1.4 | 5.1 | 9.7 | 16.0 | ≈23 | 0.27 | 0.27 / 0.30 |
| 0.2 | 0.25 | 원문에 없음 | — | — | — | — | — | — |

- 26 → 50 °C 한 구간의 겉보기 기울기는 넣은 시료 (0.02 · 0.03) 에서 ≈0.5 eV, 무첨가에서 ≈0.25 eV 다 (ln σ 기준) [카드 산술]. **σ 상승의 대부분이 이 한 구간에서 생긴다.** 저자는 상온 점이 직선에서 벗어나 50 °C 위만 맞췄다고 적었다 (p.3).
- **Ea 의 셈 방식이 시료마다 다를 수 있다**: 넣은 시료의 인쇄값은 'ln σ · 50–110 °C' 로 다시 셈한 값과 맞는데, 무첨가의 0.17 은 그 방식으로는 0.14 이고 'ln σ · 26–110 °C' 나 'ln σT · 50–110 °C' 라야 0.17 이 된다 [카드 산술].

- **Ea 가 큰 쪽이 σ 도 높다** — 그러면 앞인자가 커야 한다 [카드 산술 · σ₀ = σ·exp(Ea/kT) · 50 °C · 인쇄값]: 무첨가 (2.6 mS/cm · 0.17 eV) ≈1.2 S/cm → Y 0.02 (13 · 0.21) ≈25 S/cm 로 ≈20 배다. 무첨가 Ea 를 같은 방식으로 다시 셈한 0.144 (표에는 0.14) 로 두면 ≈0.46 S/cm 라 ≈50 배가 된다. Ea 증가만으로는 50 °C σ 가 ≈0.24 배로 줄어야 하는데 잰 값은 5 배다. 원문은 앞인자를 다루지 않고, 입계 저항이 준다는 설명 (p.5) 을 Ea 가 '조금 올랐다' (p.3 · p.4) 는 것과 바로 잇지도 않는다. p.5 는 50 °C 위에서 σ 의 온도 의존이 달라진 것이 입계에 남은 도핑 원소의 영향일 수 있다고만 적었다.

### 6b. 다른 금속 (mS/cm) — `Fig. 5` [판독 ±4 %] · Y 의 50–110 °C 는 [본문 p.4]

| 시료 (섞은 비) | 상온 | 50 °C | 70 °C | 90 °C | 110 °C | Ea (eV) |
|---|---|---|---|---|---|---|
| Y 0.02 | ≈1.9 (21 °C) | **13** | 22 | 33 | 44 | 0.21 [본문 p.4] |
| Zn 0.02 또는 0.03 (라벨 Zr) | ≈1.8 (26 °C) | ≈7.5 | ≈15 | ≈23 | ≈32 | ≈0.26 [카드 산술] |
| Sr 0.03 | ≈2.0 (21 °C) | ≈7.1 | ≈13 | ≈21.5 | ≈32 | ≈0.27 [카드 산술] |
| Ba 0.03 | ≈1.4 (26 °C) | ≈6.6 | ≈13 | ≈18 | ≈24 | ≈0.23 [카드 산술] |
| Al 0.02 | ≈1.7 (26 °C) | ≈6.0 | ≈11.4 | ≈18.6 | ≈27 | ≈0.27 [카드 산술] |
| 무첨가 | 1.3 (26 °C) | 2.6 | 3.4 | 4.3 | 5.95 | 0.17 [본문 p.3] |

([카드 산술] 의 Ea = ln σ 대 1/T · 50–110 °C 네 점 · 저자의 넣은 시료 값과 같은 방식.) Y 0.1 의 σ 는 원문에 없다. 저자가 50 °C 에서 견준 문헌값 [본문 p.4 · 2 차 인용]: Li₃PS₄ ≈0.5 · Li₇P₂S₈I ≈2.0 · Li₆PS₅Cl ≈2.6 · Li₇P₃S₁₁ ≈10 · LGPS ≈30 mS/cm — Y 0.02 의 13 은 LGPS 보다 낮다고 저자도 적었다. `Fig. 5` 의 상온 점은 Y · Sr 이 21 °C, 나머지가 26 °C 라 **상온 순서를 그대로 비교할 수 없다** [판독].

### 6c. 그 밖

| 양 | 값 | 위치 · 표지 |
|---|---|---|
| 격자 상수 (무첨가) | 9.862(3) Å (문헌 9.839(4) · ref 33) | p.3 [본문] |
| 저항 · 무첨가 | 68 Ω (상온) → 34 Ω (50 °C) | p.5 [본문 · `txt_p5_resistance_y_vs_undoped`] |
| 저항 · Y 0.02 | 120 Ω (상온) → 21.7 Ω (50 °C) | 〃 [본문] |
| 입자 크기 (Y 0.02 · SEM) | ≈500 nm – 2 µm · 단 `Fig. 4` 에는 3 µm 를 넘는 덩어리도 보인다 [판독] | p.4 [본문] |
| 나노 결정 (Y 0.02 · HCDF) | ≈10–30 nm · Y 0.1 도 비슷 | p.5 [본문] · `Fig. S3` b 에는 50 nm 를 넘는 밝은 점도 몇 개 [판독] |
| 이온 반지름 (Shannon) | Li⁺ 0.59 · Ca²⁺ 1.00 · Sr²⁺ 1.18 · Ba²⁺ 1.35 · Al³⁺ 0.39 · Zn²⁺ 0.64 · Y³⁺ 0.90 Å | p.2 · p.4 [본문] (ref 32 인용 · 배위수는 원문에 없음. Li · Al 은 4 배위, Ca · Sr · Ba · Y 는 6 배위 값으로 보이나 Zn 0.64 는 널리 쓰는 4 배위 0.60 · 6 배위 0.74 어느 쪽도 아니다 [카드 해석 · 원표 대조 안 함]) |

## 7. 짝 논문과 나란히 — '금속이 어디에 있다고 적었나'

두 논문은 **같은 저자 (Nguyen Huu Huy Phuc) 가 걸쳐 있고** 볼밀만 쓰는 방식도 같다. 결론은 반대다. 아래 문장은 두 PDF 에서 그대로 옮겼다. 쪽은 각 PDF 의 쪽이다.

| 금속 | 이 논문 (2020) | 상대 논문 `toan2024_…` (2024) |
|---|---|---|
| **Ca** | 화학식당 0.010–0.25. *"This indicated that Ca2+ was not incorporated into the Li6PS5Cl crystal lattice and a solid solution, such as Li6−2xCaxPS5Cl, did not form during planetary ball milling without heat treatment."* (p.3) | 화학식당 0.002 (회절 없음) · 0.005–0.1. *"The a0 of Li5.94Ca0.03PS5Cl was 9.8346 Å, which was smaller than that of Li6PS5Cl."* (p.4) · *"EDS results indicated that Ca was well dispersed in the prepared powder sample. The results suggest that the multivalent cations were successfully incorporated into the crystal structure of Li6PS5Cl."* (p.4) |
| **Ba** | 0.0309. *"no peak shifts of were observed in the BaS, SrS, YCl3, AlCl3, or ZnCl2 doped samples"* (p.4) · 자리 = 아래 공통 문장 | 0.03. 아래 공통 문장 · a₀ 9.8347 Å (Table 1) |
| **Zn** | 0.0309 또는 0.0204. 〃 | 0.03. 아래 공통 문장 · a₀ 9.8348 Å |
| **Al** | 0.0204. 〃 | 0.02. 아래 공통 문장 · a₀ 9.8354 Å |
| **Y** | 0.0204 · 0.1111. 〃 · *"The TEM observations indicated that a solid solution was not formed."* (p.5) | 0.02. 아래 공통 문장 · a₀ 9.8349 Å |
| **공통 문장** | *"These findings indicated that the doping element remained at the grain boundary between the particles and/or the domain boundary among the nanocrystals, leading to reduced grain boundary resistance."* (p.5) | *"The a0; d220, d311, d222; ε; and σDC values confirmed that the multivalent cations were successfully incorporated into the crystal structure of Li6PS5Cl."* (p.7) · *"No impurity was detected, and all the peaks were assignable to the argyrodite phase (JCPDS 34-0688)."* (p.2) |
| 한쪽에만 | Sr (0.0309) | Mg (0.03) |

| 조건 | 이 논문 | 상대 논문 |
|---|---|---|
| 식 | (1 − x)Li₆PS₅Cl–xMX (Li 6 그대로 · 음이온이 늘어남) | Li₆₋ₐM₍ₐ⁄ₙ₎PS₅Cl (Li 를 뺌) |
| 금속 원료 | Ca · Sr · Ba 는 황화물 · Zn · Al · Y 는 염화물 | 모두 염화물 |
| 볼밀 | 600 rpm 20 h · 공 10 mm 15 개 | 550 rpm 20 h · 공 5 mm ≈30 g |
| 열처리 | 없음 | 없음 (*"without further heat treatment"* p.2) |
| 가압 · 전극 | 500 MPa · 탄소 종이 | 330 MPa · 스테인리스 막대 |
| 넣은 시료의 격자 상수 | **안 적음** | 조성마다 적음 (Bragg + Nelson–Riley · 오차 표시 없음) |
| 무첨가 격자 상수 | 9.862(3) Å | 9.8401 Å |
| 무첨가 σ | 1.3 (25 °C) · 2.6 (50 °C) mS/cm | ≈1.25 (25 °C) · 2.15 (50 °C) mS/cm |

- 상대 논문은 이 논문을 ref 14 로 인용하며 *"The ionic conductivity of mechanochemically synthesized Li6PS5Cl at room temperature was slightly enhanced because of a multivalent cation at the grain boundary."* 라고만 적었다 (p.1). '격자에 들어가지 않았다' 는 문장 (이 논문 p.3) 은 언급하지 않는다.
- §5.4 에서 두 논문의 실험실 무늬는 잡음까지 겹쳐 보인다 (까닭은 모름). 상대 논문은 그 봉우리 위치에서 **격자 상수를 셈해** 적었고, 이 논문은 넣은 시료의 격자 상수를 적지 않았다. 이 논문은 방사광 회절과 TEM 도 근거로 든다.
- 이 카드는 어느 쪽이 맞는지 판정하지 않는다.

## 8. 치환 자리의 증거 — 저자의 말과 받치는 자료

| 저자의 말 | 받치는 자료 | 자료의 성격 |
|---|---|---|
| Ca²⁺ 는 격자에 들어가지 않았다 (p.3) | `Fig. 1` 봉우리 이동 없음 | 눈으로 본 비교 · 격자 상수 없음 · 정련 없음 |
| Sr · Ba · Zn · Al · Y 도 이동 없음 (p.4) | `Fig. 3` | 〃 · Zn 무늬는 라벨이 Zr · Sr / Al 무늬는 §5.4 문제 |
| Y 0.02 는 방사광으로도 이동 없음 (p.5) | `Fig. 6` | 정련 없음 · 그림의 화소 한계 0.06° |
| 나노 결정은 Li₆PS₅Cl 이다 (p.5) | `Fig. 7` c · d — 고리 위치가 ICSD #259205 와 맞음 | 전자 회절은 격자 상수의 작은 차를 가르기 어렵다 [카드 해석] · **Y 0.1 도 같은 방식으로는 Li₆PS₅Cl 만 나온다** (`Fig. S3` d) — 방사광이 YCl₃ 를 표시한 시료인데도 안 보인다 |
| 도핑 원소는 입계 · 도메인 경계에 남았다 (p.5) | 위 넷의 **소거법** | 저자 스스로 *"no direct evidence"* |
| Y · Al 은 고르게 퍼졌다 (p.4) | `Fig. 4` · `Fig. S2` EDS | 배율이 µm 다. 10–30 nm 결정의 안과 경계를 가르지 못한다. '고르다' 는 두 해석 모두와 맞는다 [카드 해석] |
| 입계 저항이 준다 (초록 · p.5 · p.6) | 전체 σ 만 있음 | 벌크와 입계를 나눈 적이 없다. p.5 는 직접 증거가 없다고 하고 결론 (p.6) 은 *"revealed"* 라고 적었다 |

## 9. 원문 문제 (본문 ↔ 그림 ↔ SI · 산술 재현)

① **무늬 두 쌍이 서로 다른 금속 라벨로 겹쳐 보인다** — Ca 0.03 ↔ Sr 0.03 · Ca 0.1 ↔ Al 0.02 (§5.4).

② **Zn 이 그림에서 Zr 로 적혔다** — `Fig. 3` 'ZrCl2 · 0.03' · `Fig. 5` 'ZrCl3 · 0.02' · p.4 'Zr2+'. 캡션 · 원료 · 이온 반지름은 Zn. 금속 이름 · 원자가 · 섞은 비가 모두 엇갈린다. p.4 의 'Mg2+' 도 해당 시료가 없다.

③ **σ 와 저항이 서로 안 맞는 시료가 있다** [카드 산술 · l = σRS · S = 0.785 cm²]. 온도를 바꿔도 펠릿 두께는 같아야 한다.

| 시료 | 셈한 두께 (mm) 상온 → 50 → 70 → 90 → 110 °C | 읽기 |
|---|---|---|
| 무첨가 | 0.69 · 0.70 · 0.75 · 0.71 · 0.69 | 일정 (단 방법 절의 '≈1 mm' 와 다름) |
| Ca 0.01 · 0.02 · 0.05 | 1.1 · 1.1–1.2 · 1.1–1.2 안에서 일정 | 일정 |
| Ca 0.1 | 0.88 · 0.89 · 1.04 · 0.93 · 0.96 | 읽기 오차 안 |
| **Ca 0.03** | **0.93 · 1.05 · 1.28 · 1.67 · 1.83** | 온도에 따라 두 배로 는다 → 저항에서 바로 셈하면 (상온에서 셈한 두께 0.93 mm 를 그대로 쓰면) 70 °C σ 는 12.9 가 아니라 **≈9.4** |
| **Y 0.02** | **1.77 · 2.2–2.3 · 2.0 · 1.9 · 1.4** (110 °C 는 읽기 오차 큼) | 본문의 저항 (120 Ω · 21.7 Ω) 과 50 °C σ 13 mS/cm 에 `Fig. 5` 의 상온 σ ≈1.87 [판독] 을 넣어도 1.76 ↔ 2.2 mm → 상온 두께로 셈하면 50 °C σ 는 13 이 아니라 **≈10** |

 (저항은 `Fig. S1` 벡터 좌표 ±1 Ω 과 본문 · σ 는 `Fig. 2` · `Fig. 5`.) 방향 (넣으면 고온 σ 가 오른다) 은 그대로지만, 최고값 둘이 이 어긋남에 걸린다.

④ **Ea 0.17 (무첨가) 은 다른 시료와 셈 방식이 다를 수 있다** (§6a). 같은 방식이면 0.14 라 '조금 올랐다' 의 폭은 더 커진다.

⑤ **CaS 봉우리 22°** 는 암염 꼴 CaS 의 선 자리로 설명되지 않는다 (§5.2). p.2 는 같은 문단에서 '모든 봉우리가 Li₆PS₅Cl' 이라 하고 이어서 'CaS 봉우리' 를 적었다.

⑥ **Li₂S**: p.4 는 `Fig. 3` 시료에서 확인됐다고 하지만 그림에 표시가 없고 Al 0.02 에서는 눈으로 안 보인다. `Fig. 1` 의 Ca 시료에 대해서는 Li₂S 를 말하지 않는다 (0.03 에 27.1° 돌기가 있다 [판독]). 또 p.5 는 무첨가와 Y 0.02 의 Li₂S 양 차이가 *"had no effect on the ionic conductivity"* 라고 적었지만, Li₂S 양을 따로 바꾼 시료나 상 분율은 원문에 없다.

⑦ **`Fig. 6` Y 0.02 의 29.4° 어깨와 작은 봉우리들**을 원문이 말하지 않는다 (§5.2). 결론은 '이동 없음 · 새 봉우리 없음' 인데 '새 봉우리 없음' 은 전자 회절에만 해당한다.

⑧ **`Fig. 2` b 가로축** 'x in Li6−2xCaxPS5Cl' 은 본문이 '생기지 않았다' 고 한 식이고, 섞은 비 x 와 화학식당 수도 다르다.

⑨ **작은 표기**: 'below an x value of 0.1' 은 0.1 을 빼지만 그림에서는 0.1 에도 표시가 없다 · p.5 'SEM observations (Fig. 3)' 은 `Fig. 4` 가 맞다 · `Fig. 5` 범례 합 0.99 · 'Ca-doped (0.17–0.28 eV)' 는 무첨가 0.17 을 포함 · 'agar and a mortar' · Ca 시리즈 0.2 는 σ 를 싣지 않은 이유가 없다 · `Fig. 1` 에 0.01 · 0.02 가 빠졌다는 말이 없다.

⑩ **비교 기준**: 'Li₆PS₅Cl 2.6 mS/cm (50 °C · ref 33)' 은 자기 무첨가 값과 같은 숫자다. 남의 값인지 자기 값인지 원문만으로는 가를 수 없다 [미확인].

## 10. 고른 의도 대조

의도 = **'Li6PS5Cl 에 그 금속을 넣을 때, 논문이 회절로 보인 것 가운데 어디까지가 단상이고 어디서 둘째 상이 나오나'.**

(가) = 회절을 보였고 저자가 둘째 상을 표시하지 않은 가장 큰 x · (나) = 저자가 둘째 상을 표시한 가장 작은 x. x 는 화학식당 수 (괄호 = 섞은 비).

| 금속 | (가) 그림 표시 기준 | (나) 금속이 든 상 | (나′) Li₂S 까지 셈 (본문 문장 포함) | 위치 |
|---|---|---|---|---|
| **Ca** | **0.111** (0.1) | **0.25** (0.2) · CaS | `Fig. 1` 에 Li₂S 표시 없음 → 같음. 단 p.5 의 *"in all doped samples"* 를 Ca 까지로 읽으면 가장 작은 0.010 (0.01) 부터 Li₂S | `Fig. 1` · p.2 · p.5 |
| **Sr** | 0.031 (0.03) | 없음 (더 안 만듦) | 0.031 · Li₂S (본문만) → (가) 없음 | `Fig. 3` · p.4 |
| **Ba** | 0.031 (0.03) | 없음 | 0.031 · Li₂S (본문만) → (가) 없음 | 〃 |
| **Zn** (라벨 Zr) | 0.031 (0.03) | 없음 | 0.031 · Li₂S (본문만) → (가) 없음 | 〃 |
| **Al** | 0.020 (0.02) | 없음 | 0.020 · Li₂S (본문만) → (가) 없음 | 〃 |
| **Y** | 0.020 (0.02) — `Fig. 3` 만 볼 때 | **0.111** (0.1) · YCl₃ | 0.020 · Li₂S (`Fig. 6` 에 표시) → (가) 없음 | `Fig. 3` · `Fig. 6` · p.5 |
| **무첨가** | — | — | 0 · Li₂S (`Fig. 6` 에 표시) | `Fig. 6` |

- **기준을 밝힌다**: 본문과 그림이 갈리는 곳은 `Fig. 3` 의 Li₂S 다 (글에만 있음). 미반응 원료까지 둘째 상으로 세면 답은 (나′) 이고, 이때 **무첨가 시료부터 Li₂S 가 표시돼 있으므로** Li₂S 표시만으로는 금속을 넣은 탓이라고 말할 수 없다 (저자는 남은 원료로 적었다 · p.5). 금속의 농도 경계로 쓸 수 있는 줄은 (나) 의 두 개 — **Ca 0.111 ↔ 0.25 · Y 0.020 ↔ 0.111** — 뿐이다.
- **'표시 없음' 이 뜻하지 않는 것**: 저자는 둘째 상이 없는 구간에서도 금속이 격자에 있지 **않다**고 적었다. 그러므로 (가) 를 '격자에 들어간 양' 으로 읽을 수 없다. 어디까지가 한 상인지에 대한 이 논문의 답은 '회절에 안 보인다' 까지다.
- Sr · Ba · Zn · Al 은 한 비만 만들었다 → 경계가 없다. Ca 0.1 · Al 0.02 · Ca 0.03 · Sr 0.03 의 무늬에는 §5.4 의 단서가 붙는다.
- 열처리 없는 볼밀의 결과다. 550 °C 로 구운 `adeli2021_…` 의 값과 한 줄에 놓지 않는다.

## 11. Figure set

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | Ca 섞은 비 0 · 0.03 · 0.05 · 0.1 · 0.2 의 XRD (Cu Kα · 10–50°) · 0.2 에 CaS ○ (22°) | ★ Ca 의 '표시 없음 / 표시 있음' 경계. 0.03 · 0.1 무늬는 §5.4 단서와 함께 |
| 2 | (a) Ca 시리즈 σ 의 Arrhenius 점 (b) σ 대 x (25 · 50 · 70 · 90 °C) | σ 표 (§6a) 의 원자료 · 가로축 식 주의 |
| 3 | Sr · Al · Y · 'Zr' · Ba · 무첨가 XRD (10–60°) — 상 표시는 argyrodite 뿐 | ★ 본문의 Li₂S 문장과 견주는 그림 · Zn 라벨 문제 |
| 4 | 0.98Li₆PS₅Cl–0.02YCl₃ 의 SEM 과 P · Y · S · Cl EDS | 입자 모양 · 크기 참고 (DEM 쪽) · 자리 증거로는 못 씀 |
| 5 | 여섯 시료 σ 의 Arrhenius 점 + 안쪽 Nyquist (무첨가 ↔ Y · 상온 ↔ 50 °C) | σ 표 (§6b) · 저항 대조 (§9 ③) |
| 6 | 무첨가 · Y 0.02 · Y 0.1 방사광 XRD (1.541 Å 환산) · Li₂S ▼ · YCl₃ ● | ★★ Y 의 경계 · 이 논문에서 가장 믿을 만한 회절 |
| 7 | Y 0.02 의 TEM · HCDF · 전자 회절 · 세기 곡선 ↔ Li₆PS₅Cl (ICSD #259205) | 나노 결정 10–30 nm · 전자 회절의 검출 한계 예 |
| S1 | 무첨가 · Ca 다섯 · Y 0.02 의 Nyquist (다섯 온도) | ★ σ 를 저항에서 다시 셈하는 원자료 |
| S2 | 0.98Li₆PS₅Cl–0.02AlCl₃ 의 SEM 과 P · Al · S · Cl EDS | Al 이 µm 배율에서 고르다는 것만 |
| S3 | 0.9Li₆PS₅Cl–0.1YCl₃ 의 TEM · HCDF · 전자 회절 · 세기 곡선 | ★ 방사광이 YCl₃ 를 표시한 시료인데 전자 회절 표시는 Li₆PS₅Cl 뿐 |

크롭 `txt_*` 16 장과 `eq_sigma_l_over_SR` 는 위 본문에서 이름으로 불렀다 (`txt_p1_abstract_no_shift_gb` = 초록 · `txt_p5_tem_no_solid_solution` = TEM 결론 문장 · `txt_p6_conclusion` = 결론).

### 그림마다 덧붙임
- **Fig. 2 b**: 50 °C 위의 세 곡선은 0 → 0.02–0.03 에서 가파르게 오르고 그 뒤 천천히 준다. 25 °C 곡선은 1.3–1.6 사이에서 거의 평평하다 [판독]. 최적 비를 고른 근거는 고온 곡선이다.
- **Fig. 5 안쪽 그림**: Y 0.02 는 상온에서 무첨가보다 저항이 **크고** (120 ↔ 68 Ω) 50 °C 에서 작다 (21.7 ↔ 34 Ω). σ 로 바꾸면 상온에서도 Y 가 높다고 나오는 것은 두께가 다르기 때문이다 (셈한 두께 1.76 ↔ 0.69 mm).
- **Fig. S1**: 반원이 보이지 않고 꼬리만 있다 → 벌크와 입계를 나눌 수 없다. (e) Ca 0.05 와 (g) Y 0.02 의 상온 첫 점은 절편보다 왼쪽에 떨어져 있다 [판독].
- **Fig. 7 d · Fig. S3 d**: 가로축 1/nm. 표시 (◆) 15 개가 눈으로 보기에 모두 참조 막대 (Li₆PS₅Cl) 자리에 있다. 1–1.5 nm⁻¹ 의 큰 언덕에는 표시가 없고 원문 설명도 없다 [판독].

## 12. 저자의 기전 — σ 는 왜 고온에서만 오르나

1. 저자의 논리: 봉우리 이동 없음 + 전자 회절에 새 봉우리 없음 → 격자에 없다 → 입계 · 도메인 경계에 있다 → 입계 저항이 준다 (p.5).
2. 덧붙인 선례: LATP 입자를 전도가 나쁜 Li₂SiO₃ 로 덮어도 입계 저항이 준 예 (ref 37) · Li₃OCl 에서 입계를 줄여 비정질 길로 전도가 오른 예 (ref 38) [본문 · 2 차 인용].
3. 카드의 물음 [카드 해석]: 입계 저항이 줄었다면 상온에서도 차이가 나야 한다. 이 자료는 상온 (21 · 26 °C) 에서 무첨가의 1.1–1.5 배이다가 50 °C 에서 1.4–5 배로 갑자기 벌어진다 [판독]. 온도에 따라 달라지는 접촉 (탄소 종이 · 펠릿 이완 · 1 h 유지하며 눌림) 이나 가열 중 변화의 가능성을 가를 자료 — 식히며 다시 잰 σ · 가열 뒤 회절 — 가 원문에 없다.
4. 110 °C 까지 온도마다 1 h 씩 데운 뒤의 회절도 없다. 그러므로 '열처리 없음' 은 **합성** 에 대한 말이고, σ 를 재는 동안 시료는 50–110 °C 를 겪었다.

## 13. 우리 연구에 쓸 점

> 두 쪽을 따로 적는다. 우리 값은 싣지 않는다 (자리 이름만: `db/doping/site_preference_initial.json` · `litdb/our_dft_baseline.md`).

**DFT 쪽 — HTCS 도펀트 자료로 주는 것**
- 열처리 없는 볼밀에서 **금속이 든 둘째 상이 처음 표시된 비**: Ca 0.25 (CaS) · Y 0.111 (YCl₃), 그 앞의 표시 없는 비 0.111 · 0.020 (화학식당). 이름이 있는 상이라 '어떤 상이 짝으로 나오는가' 를 견줄 수 있다.
- **대조 조건의 표지**: 같은 금속이라도 '구움 / 안 구움' 을 따로 적어야 한다. `adeli2021_…` (550 °C 5 h) 와 이 논문은 같은 칸에 넣지 않는다.
- Zn · Sr · Ba · Al 은 한 비뿐이고 저자가 '격자에 없다' 고 적었다. 음성 라벨로도 양성 라벨로도 쓰기 전에 본 세션의 판정이 필요하다.

**DFT 쪽 — 못 주는 것**
- 도펀트의 격자 자리 · 점유 · 넣은 시료의 격자 상수 · 벌크 σ. Al · Sr 무늬는 §5.4 의 단서가 풀리기 전에는 쓰지 않는 편이 안전하다.
- Li 를 뺀 치환식이 아니라 '염을 더한' 식이라, 전하 보상을 Li 공공으로 두는 셀과 조성이 바로 맞지 않는다.

**해 볼 수 있는 것**
- 이 논문의 그림 자료만으로 도펀트 표에 넣기 전에, 저자에게 `Fig. 1` · `Fig. 3` 원자료를 물어보는 것.
- 볼밀만 한 시료에서 자리를 가르려면 정련한 격자 상수 · ⁷Li / ³¹P NMR · 나노 배율 EDS 가운데 무엇이 가장 싸게 갈라 주는지 정리해 두는 것.

**DEM 쪽**
- 입자 ≈0.5–2 µm (SEM · 볼밀 가루 · 구운 적 없음) · 500 MPa 냉간 가압. 상대 밀도 · 압력별 기공 · 탄성 · 항복 값은 **원문에 없음**.
- 무게 ≈100 mg · 지름 ≈10 mm · 두께 ≈1 mm 는 겉보기 밀도 ≈1.27 g/cm³, 셈한 두께 0.69 mm 로는 ≈1.85 g/cm³ 다 [카드 산술]. '≈' 값의 셈이라 기공 자료로 쓰지 않는다.

## 14. 인용 가능 문장 (조건 포함)

- "Hikima et al. prepared (1 − x)Li₆PS₅Cl–xMX (MX = CaS, SrS, BaS, ZnCl₂, AlCl₃, YCl₃) by planetary milling without heat treatment and, observing no peak shifts, interpreted the added cations as remaining at grain or domain boundaries, while noting that there was no direct evidence." — p.3–5.
- "In that series the authors marked CaS at x = 0.2 and YCl₃ at x = 0.1 (molar mixing fraction); residual Li₂S was also marked in the undoped sample." — `Fig. 1` · `Fig. 6`.
- "The total conductivity of 0.98Li₆PS₅Cl–0.02YCl₃ was reported as 13 mS cm⁻¹ at 50 °C versus 2.6 mS cm⁻¹ for the undoped pellet, whereas the difference near room temperature was slight." — p.1 · p.4.

## 15. 쓰면 안 되는 인용

- ⛔ "Y 도핑 Li₆PS₅Cl 의 **상온** σ 가 13 mS/cm" — 50 °C 값이다.
- ⛔ "Li₅.₉₄Y₀.₀₂PS₅Cl" 처럼 치환식으로 옮겨 적기 — 이 논문의 식은 0.98Li₆PS₅Cl–0.02YCl₃ 다.
- ⛔ "Ca 는 x = 0.1 까지 격자에 들어간다 (Hikima 2020)" — 저자는 어느 비에서도 들어가지 않았다고 적었다.
- ⛔ "입계 저항이 준 것이 증명됐다" — 저자 스스로 직접 증거가 없다고 적었고 벌크 / 입계를 나눈 적이 없다.
- ⛔ "Zr 도핑" — 원료는 ZnCl₂ 다.
- ⛔ 이 논문과 `toan2024_…` 를 **독립된 두 회절**로 세기 (§5.4).
- ⛔ 섞은 비 x 를 화학식당 수로 그대로 쓰기 — 0.2 는 0.25, 0.1 은 0.111 이다.

## 16. Q&A

**Q1. 이 논문은 '다가 양이온은 Li₆PS₅Cl 에 안 들어간다' 는 증거인가?** — 저자의 결론은 '이 합성 (볼밀만) 에서는 격자에 들어가지 않았다' 다. 근거는 눈으로 본 봉우리 위치이고 넣은 시료의 격자 상수가 없다. 구운 시료에 대한 말은 아니다. 이 카드는 판정하지 않는다.

**Q2. 둘째 상은 어디서 처음 표시됐나?** — 금속이 든 상은 Ca 섞은 비 0.2 (화학식당 0.25) 의 CaS, Y 섞은 비 0.1 (0.111) 의 YCl₃ 다. Li₂S 는 무첨가부터 표시돼 있다.

**Q3. 왜 짝 논문은 반대로 말하나?** — 상대 논문은 격자 상수를 조성마다 셈해 0.005 Å 쯤 줄었다는 것을 '들어갔다' 의 근거로 삼았다. 이 논문은 그 셈을 하지 않았다. 실험실 무늬 자체는 두 논문이 같아 보인다 (§5.4). 그 크기의 변화는 이 논문 그림의 화소로는 확인할 수 없다.

**Q4. 섞은 비 0.02 와 '화학식당 0.02' 는 다른가?** — 0.02 / 0.98 = 0.0204 라 작은 비에서는 거의 같다. 0.2 에서는 0.25 로 크게 벌어진다.

**Q5. 염화물을 넣으면 Cl 과잉 효과가 섞이지 않나?** — 섞인다. Y 0.02 는 P 1 개당 Cl 이 1.061, Y 0.1 은 1.333 이다 (식대로 섞었을 때 [카드 산술]). 그 Cl 이 argyrodite 로 갔는지는 자료가 없다. 저자는 이 가능성을 말하지 않는다.

**Q6. σ 13 mS/cm (50 °C) 를 믿어도 되나?** — 방향은 믿을 만하다 (무첨가보다 높다). 크기는 저항과 두께로 다시 셈하면 ≈10 이 나와 25 % 쯤 흔들린다 (§9 ③). 펠릿 하나 · 오차 없음이다.

**Q7. `Fig. 6` 의 29.4° 어깨는 무엇인가?** — 원문에 말이 없다. 이 카드는 자리만 적었다. 무첨가에는 없고 Y 0.02 에서 가장 날카롭다.

**Q8. Zn 의 섞은 비는 0.02 인가 0.03 인가?** — 회절 그림은 0.03, σ 그림은 0.02 다. 원문만으로는 정할 수 없다.

## 17. 용어 풀이

- **섞은 비 (몰 분율) x**: 전체 몰수 가운데 넣은 염의 몫. 0.98 : 0.02 로 섞으면 x = 0.02.
- **볼밀 (유성형)**: 공과 가루를 넣은 통을 자전 · 공전시켜 때려서 섞고 반응시키는 법. 열을 따로 주지 않아도 결정이 생긴다.
- **입계 / 도메인 경계**: 입자와 입자 사이의 면 / 한 입자 안에서 나노 결정끼리 만나는 면.
- **HCDF (hollow-cone dark field)**: 전자빔을 원뿔 모양으로 기울여 돌리며 찍는 암시야상. 회절 조건이 맞는 나노 결정이 밝은 점으로 뜬다.
- **전자 회절 (ED) 고리**: 방향이 제각각인 나노 결정이 많을 때 점들이 이어져 생기는 고리. 반지름의 역수가 면 간격이다.
- **차단 전극**: Li⁺ 를 주고받지 않는 전극 (여기서는 탄소 종이). 임피던스에서 꼬리 모양이 생긴다.
- **전체 σ**: 벌크와 입계 저항을 합쳐 낸 전도도.
- **잡음 상관**: 두 무늬에서 봉우리와 느린 바탕을 뺀 나머지 흔들림이 얼마나 닮았는지. 같은 자료면 1 에 가깝고 따로 잰 자료면 0 에 가깝다. 그림에서 읽으면 화소 때문에 1 보다 작아진다.

## 18. 볼 참고문헌 (원문 서지 그대로)

- 15 P. Adeli, J. D. Bazak, K. H. Park, I. Kochetkov, A. Huq, G. R. Goward and L. F. Nazar, Boosting Solid-State Diffusivity and Conductivity in Lithium Superionic Argyrodites by Halide Substitution, *Angew. Chem., Int. Ed. Engl.*, 2019, 58(26), 8681–8686. (카드 있음)
- 20 Z. Zhang, J. Zhang, H. Jia, L. Peng, T. An and J. Xie, Enhancing ionic conductivity of solid electrolyte by lithium substitution in halogenated Li-Argyrodite, *J. Power Sources*, 2020, 450. (카드 있음)
- 33 S. Boulineau, M. Courty, J.-M. Tarascon and V. Viallet, Mechanochemical synthesis of Li-argyrodite Li6PS5X (X = Cl, Br, I) as sulfur-based solid electrolytes for all solid state batteries application, *Solid State Ionics*, 2012, 221, 1–5. (카드 없음 · 무첨가 격자 상수 · σ · Ea 의 비교 기준)
- 37 H. Yamada, D. Tsunoe, S. Shiraishi and G. Isomichi, Reduced Grain Boundary Resistance by Surface Modification, *J. Phys. Chem. C*, 2015, 119(10), 5412–5419. (카드 없음 · 입계 해석의 선례)
- 38 H. Xu, M. Xuan, W. Xiao, Y. Shen, Z. Li, Z. Wang, J. Hu and G. Shao, Lithium Ion Conductivity in Double Anti-perovskite Li6.5OS1.5I1.5: Alloying and Boundary Effects, *ACS Appl. Energy Mater.*, 2019, 6288–6294. (카드 없음)

## 19. [미확인] 목록

- 원료를 실제로 단 양 — (1 − x)Li₆PS₅Cl–xMX 식인지 Li₆₋₂ₓCaₓPS₅Cl 식인지 (p.2 ↔ `Fig. 2` b)
- 공/분말 질량비 · 돌리고 쉬는 간격 (p.2)
- 넣은 시료의 격자 상수 · 9.862(3) Å 를 낸 자료와 방법 (p.3)
- Zn 시료의 섞은 비 (0.02 ↔ 0.03) 와 그림 라벨 Zr 의 까닭
- `Fig. 1` Ca 0.03 ↔ `Fig. 3` Sr 0.03 · Ca 0.1 ↔ Al 0.02 무늬가 겹쳐 보이는 까닭 · 어느 라벨이 맞는지
- Mg 시료를 만들었는지 (p.4 문장에만 나옴)
- ICSD #28902 · #15684 의 구조와 22° · 33° · 47° 배정의 근거
- `Fig. 6` Y 0.02 의 29.4° 어깨와 작은 봉우리들
- 상대 밀도 · 펠릿 두께 · 측정 중 누른 압력 · σ 의 반복 수와 오차
- Ea 를 맞춘 식과 무첨가의 온도 범위
- Y 0.1 의 σ · Ca 0.2 의 σ
- 110 °C 까지 데운 뒤 시료의 회절
