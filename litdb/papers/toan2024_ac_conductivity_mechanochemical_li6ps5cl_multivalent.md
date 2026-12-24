<!-- digest 초판 2026-12-23 (듀엣 litdb-curator · N-253 · 정독 337).
     ① PDF = 본문 8 쪽 `litdb/inbox/5.pdf` + SI 8 쪽 `litdb/inbox/5_SI.pdf`. PDF 쪽 ↔ 인쇄 쪽: 본문 p.1–8 = 16240–16247 (인쇄 = PDF + 16239) · SI p.1 표지 · p.2 = Fig. S1 · p.3 = Fig. S2 · p.4 = Table S1 · p.5–8 = Fig. S3–S6.
     ② 크롭 39 장 = 도구 14 (본문 그림 5 · 표 2 · SI 그림 6 · 표 1 — 캡션까지 들어가게 전부 다시 자름) + 손 크롭 25 (번호 붙은 식 6 · 근거 문단 19). 전부 하나씩 열어 봄.
     ③ 표지: [본문] 원문 · SI 에 인쇄된 값 · [판독] 그림에서 읽은 값 (figure-read ≈) · [카드 산술] 식을 밝힌 재계산 · [카드 해석] 이 카드의 읽기 · [미확인] 원문으로 확인 못 함.
     ④ 판독 = PDF 에 박힌 원 그림의 화소를 축 눈금에 맞춘 것. 회절 화소 하나 = Fig. 1a 0.065° · Fig. 1b 0.066°. 상대 논문 (`hikima2020_…`) 의 그림과 문장도 그 PDF 에서 직접 옮겼다.
     ⑤ 이 카드는 금속이 격자에 들어갔는지를 판정하지 않는다. 저자의 말 · 그림의 표시 · 판독을 나눠 적을 뿐이다. 우리 계산값은 싣지 않았다. -->

# AC conductivity study of mechanochemically synthesized solid electrolytes of Li6−aMa/nPS5Cl (M = Ca, Mg, Ba, Zn, Al, Y) — Toan, Anh, Nguyet, Tu & Phuc (*RSC Adv.* **2024**, 14, 16240–16247)

> slug `toan2024_ac_conductivity_mechanochemical_li6ps5cl_multivalent` · DOI `10.1039/d4ra02621g` · type `exp` · PDF 본문 8 쪽 (그림 5 · 표 2 · 번호 식 6 · 참고문헌 22) + SI 8 쪽 (그림 S1–S6 · 표 S1) · digested `2026-12-23` · status ✅ · N-253 · 태그 **[외부 · SE·DFT 축 · Li₆PS₅Cl 의 Ca · Mg · Ba · Zn · Al · Y · 볼밀만 (열처리 없음) · 교류 전도도 해석 · 계산 0 · DEM 0]**

> elements: Li, P, S, Cl, Ca, Mg, Ba, Zn, Al, Y
> methods: XRD, Nelson-Riley, Williamson-Hall, SEM, EDS, EIS, Jonscher power law

> 대조 문서: `comparison_vs_ours.md` Ref key `[Toan24AC]` · §A 행 · §F 행 / `INDEX.md` `adeli2021_…` · `hikima2020_…` 행 아래.

> 🔗 **관련 카드**: `hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling` (**짝 논문** · 이 논문의 ref 14 · 여기 교신 저자 Nguyen Huu Huy Phuc 가 거기서는 둘째 저자 · 같은 볼밀 방식 · 같은 금속 다섯 · 결론은 반대 — §7) · `adeli2021_aliovalent_cation_substitution_mechanical_compression_argyrodite` (ref 11 · Ca 를 550 °C 로 구워 넣은 논문) · `zhang2020_al_substitution_li6ps5br_argyrodite` (ref 12 · Al 을 Li₆PS₅Br 에) · `adeli2019_halide_substitution_boosting_argyrodite` (ref 7) · `choi2022_cl_al_codoping_li6ps5cl_argyrodite` (Al · 구움) · `shanbhag2026_zn_incorporation_li6ps5x_argyrodite` (Zn · 볼밀 + 구움) · `ohno2020_interlab_ionic_conductivity_argyrodite` (σ 의 실험실 사이 산포).

> **저자**: Tran Viet Toan ᵃᵇ · Luu Tuan Anh ᵃᵇ · Nguyen Thi Minh Nguyet ᵇᶜ · Tran Anh Tu ᵃᵇᵈ · **Nguyen Huu Huy Phuc** ᵃᵇᵈ (교신). ᵃ Ho Chi Minh City University of Technology (HCMUT) · ᵇ Vietnam National University Ho Chi Minh City · ᶜ VNU-HCM Key Laboratory for Material Technologies · ᵈ National Key Laboratory of Polymer and Composite Materials.
>
> **서지 (p.1)**: *RSC Adv.* **2024**, 14, 16240–16247 · 접수 2024-04-08 · 게재 승인 2024-05-16 · 발행 2024-05-21 · CC-BY-NC 4.0. 지원 = HCMUT, VNU-HCM. 이해 충돌 없음 신고 (p.7).
>
> **본 그림**: `Fig. 1`–`Fig. 5` · `Table 1` · `Table 2` · `Fig. S1`–`Fig. S6` · `Table S1` 전부 (크롭 + 원 화소 확대). **안 본 그림**: 없음.

---

## 0. 먼저 알 것

| 물음 | 이 논문이 준 답 | 위치 |
|---|---|---|
| 금속이 어디에 있다고 했나 | **결정 구조 안에 들어갔다** (*"successfully incorporated into the crystal structure of Li6PS5Cl"*). 근거로 든 것 = 격자 상수 감소 · 면 간격 · 변형 · EDS · σ 와 Ea | p.4 · p.6 · p.7 |
| 둘째 상이 표시됐나 | **어느 조성에도 없다.** *"No impurity was detected"* · 그림의 표시는 ● Argyrodite 뿐 | p.2 · `Fig. 1` |
| 그림에서 따로 보이는 것은 | Ba · Zn · Y 무늬에 27.1–27.2° 의 작은 봉우리 [판독]. 원문은 말하지 않는다. 짝 논문은 같은 자리를 Li₂S 라고 적었다 | §5.2 |
| 열처리를 했나 | **안 했다** (550 rpm · 20 h 볼밀만) | p.2 · `txt_p2_synthesis_550rpm_20h_no_heat` |
| σ 는 얼마나 올랐나 | 25 °C 1.25 → 2.36 mS/cm (Al 0.02). 단 이 '25 °C' 는 잰 온도가 아니라 20–110 °C 직선에서 뽑은 값으로 보인다 (§6b) | p.6 · `Fig. 3` d |
| 꼭 조심할 것 | ① `Fig. 1` 에서 **라벨이 다른 무늬들이 잡음까지 겹쳐 보인다** — Ca 0.005 ↔ Ca 0.03 ↔ Mg 0.03 · Ca 0.1 ↔ Al 0.02 (§5.4) ② **Ca 0.03 의 전기 그림 셋이 Ca 0.002 의 SI 그림 셋과 겹쳐 보인다** (§9 ②) ③ 격자 상수의 변화 (0.005 Å) 에 오차가 없다 (§5.3) | §5 · §9 |

비유 하나: 저울이 0.5 g 줄었다고 할 때, 그 0.5 g 을 읽으려면 저울의 오차부터 알아야 한다. 이 논문의 0.005 Å 이 그 0.5 g 이다. 진짜 변화일 수도 있지만 오차가 적혀 있지 않아 이 자료만으로는 가를 수 없다.

## 1. 한 줄 요약

Li₆₋ₐM₍ₐ⁄ₙ₎PS₅Cl 을 염화물 원료로 **볼밀만** 해서 (열처리 없음) 11 조성 (무치환 + Ca 다섯 + Mg · Ba · Zn · Al · Y 하나씩 · 화학식당 금속 0.002–0.1) 만들고, 회절에 불순물이 없고 격자 상수가 9.8401 → 9.834–9.836 Å 로 준 것을 '결정 구조에 들어갔다' 의 근거로 삼는다 [본문 p.2 · p.4 · Table 1]. 교류 전도도를 Jonscher 식으로 나눈 σ_DC 는 Al 0.02 에서 가장 높고 (25 °C 2.36 · 50 °C 6.00 mS/cm) Ea 는 0.16 → 0.26–0.31 eV 로 커진다 [본문 p.6 · Table 2].

## 2. 메타 · 동기 · 질문

- **동기 (p.1)**: argyrodite 의 σ 는 S²⁻ · P⁵⁺ · Li⁺ 자리의 이종 원자가 치환으로 오른다. Li 자리의 예로 Li₅.₇Ca₀.₁₅PS₅Cl 5.2 mS/cm (ref 11) · Li₅.₄Al₀.₂PS₅Br 2.4 mS/cm (ref 12) 를 든다 [본문 · 2 차 인용]. 둘 다 고온 고상 반응이다.
- **볼밀을 고른 까닭 (p.1 · `txt_p1_heat_free_and_gb_ref14`)**: 황화물 SE 는 건조 공기에서도 ≈270 °C 에서 산소와 반응하므로 (ref 13) 상온에서 끝나는 볼밀이 대량 생산에 낫다.
- **앞 논문 소개 (p.1)**: *"The ionic conductivity of mechanochemically synthesized Li6PS5Cl at room temperature was slightly enhanced because of a multivalent cation at the grain boundary.14"* — ref 14 가 짝 논문이다. 그 논문의 '격자에 들어가지 않았다' 는 문장 (p.3) 은 언급하지 않는다.
- **질문**: 볼밀만으로 Li⁺ 를 다가 양이온으로 바꾸면 σ 가 오르나, 이온은 어떻게 움직이나 (σ′ · ε′ · tan δ 의 주파수 의존).
- 초록과 결론은 금속을 Mg · Ba · Zn · Al · Y 로만 적고 **Ca 를 빠뜨렸다** (제목 · 본문 · 그림에는 있다).

## 3. 조성 표 — 만든 조성 전부

> 이 표는 `litdb/_curation/cation_series_lpscl_2026_12_23.tsv` 에 넣을 줄과 같다. 식 Li₆₋ₐM₍ₐ⁄ₙ₎PS₅Cl 에서 n = 금속의 전하, a = 빠진 Li 수다. P 가 1 이므로 **화학식 단위당 금속 수 x = a/n** 이고 따로 환산할 것이 없다: a 0.06 이면 2가는 0.03, 3가는 0.02 다 [카드 산술].

| slug | 금속 | 전구체 | 화학식(논문 그대로) | 화학식 단위당 금속 수 x | 가정한 자리와 근거 | 함께 바뀐 원소 | 호스트 Cl 수 | 볼밀 조건 | 열처리 | 회절 | 저자가 표시한 둘째 상 | 그 상에 그 금속이 들었나 | 저자 표시 없는데 보이는 봉우리 [판독] | 저자 문장(영어 · 쪽) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| toan2024_ac_conductivity_mechanochemical_li6ps5cl_multivalent | 없음 (무치환) | Li2S · P2S5 · LiCl | Li6PS5Cl | 0 | 해당 없음 · a0 9.8401 Å (Table 1) | 없음 | 1 | Pulverisette 7 · 550 rpm 20 h · 지르코니아 45 mL · 5 mm 공 ≈30 g · 공/분말 ≈15 · 한 번에 2.000 g · 건조 Ar (p.2) | 열처리 없음 ("without further heat treatment" · p.2) | Fig. 1a · Fig. 1b (맨 아래 · 두 칸이 같은 무늬) | 본문: 표시 없음 ("No impurity was detected" · p.2) / 그림: 표시 없음 (● Argyrodite 만) | 해당 없음 | 27.0° 근처의 낮은 언덕은 잡음 크기 (≈1 배 · 못 가름) · 그 밖 (LiCl 34.9 · 50.2° 자리 포함) 없음 · 본 범위 10–60° | "The a0 of Li6PS5Cl was 9.8401 Å and was consistent with the reported 9.8397(4) Å of Li6PS5Cl prepared via the mechanochemical method." (p.3) |
| toan2024_ac_conductivity_mechanochemical_li6ps5cl_multivalent | Ca | CaCl2 + Li2S · P2S5 · LiCl | Li5.996Ca0.002PS5Cl (Fig. 3a · 3b) = Li5.96Ca0.002PS5Cl (p.4 · p.6 · p.7 · Table 2 · Table S1 · Fig. S1a · S3a · S5a) | 0.002 ([카드 산술] 5.996 + 2×0.002 = 6.000 전하 맞음 · 5.96 + 2×0.002 = 5.964 안 맞음 → 5.96 은 오기로 보임) | Li 자리 — 식 Li6−aM(a/n)PS5Cl · "aliovalent substitution of Li+ with multivalent cations" (p.1). 저자의 근거: 이 조성의 a0 · d · 변형은 원문에 없음 · 점유 정련 · NMR 없음 | Li 만 줄어듦 (6 → 5.996) · S 5 · Cl 1 그대로 (염화물이 들여온 Cl 0.004 만큼 LiCl 을 0.996 로 줄여야 식이 맞음 [카드 산술] · 실제로 단 양은 [미확인]) · O · F 없음 | 1 | Pulverisette 7 · 550 rpm 20 h · 지르코니아 45 mL · 5 mm 공 ≈30 g · 공/분말 ≈15 · 한 번에 2.000 g · 건조 Ar (p.2) | 열처리 없음 ("without further heat treatment" · p.2) | 안 보임 (Fig. 1a 에 없음 · 전기 자료만 있음) | 표시 없음 (이 조성의 회절을 싣지 않음) | 해당 없음 | 볼 그림 없음 | "Fig. S1a–c† show the conductivity isotherms of Li5.96Ca0.002PS5Cl, Li5.9Ca0.05PS5Cl, and Li5.8Ca0.1PS5Cl, respectively." (p.4) |
| toan2024_ac_conductivity_mechanochemical_li6ps5cl_multivalent | Ca | CaCl2 + Li2S · P2S5 · LiCl | Li5.99Ca0.005PS5Cl (Fig. 1a · Table 1 · Fig. 3a · 3b · p.4) | 0.005 ([카드 산술] 5.99 + 2×0.005 = 6.000) | Li 자리 — 식 Li6−aM(a/n)PS5Cl · "aliovalent substitution of Li+ with multivalent cations" (p.1). 저자의 근거: a0 9.8400 Å 로 무치환과 거의 같다고 적음 (p.4) · 변형 ε 0.00418 (Table 1) · 점유 정련 · NMR 없음 | Li 만 줄어듦 (6 → 5.99) · S 5 · Cl 1 그대로 (염화물이 들여온 Cl 0.01 만큼 LiCl 을 0.99 로 줄여야 식이 맞음 [카드 산술] · 실제로 단 양은 [미확인]) · O · F 없음 | 1 | Pulverisette 7 · 550 rpm 20 h · 지르코니아 45 mL · 5 mm 공 ≈30 g · 공/분말 ≈15 · 한 번에 2.000 g · 건조 Ar (p.2) | 열처리 없음 ("without further heat treatment" · p.2) | Fig. 1a (아래에서 둘째) | 본문: 표시 없음 ("No impurity was detected" · p.2) / 그림: 표시 없음 (● Argyrodite 만) | 해당 없음 | 27.1° 약한 돌기 (잡음의 ≈3 배) · 그 밖 (LiCl 34.9 · 50.2° 자리 포함) 없음 · 본 범위 10–60° · ⚠ 이 무늬는 Fig. 1a 의 Ca 0.03 · Fig. 1b 의 Mg 0.03 과 잡음까지 겹쳐 보인다 (상관 0.97 · 0.96 · 카드 §5.4) | "The a0 of Li5.99Ca0.005PS5Cl was practically similar to that of Li6PS5Cl, indicating that the doping amount was too small to influence the measurement result." (p.3–4) |
| toan2024_ac_conductivity_mechanochemical_li6ps5cl_multivalent | Ca | CaCl2 + Li2S · P2S5 · LiCl | Li5.94Ca0.03PS5Cl (Fig. 1a · 2b · 3 · 4b · 5b · Table 1 · 2 · S1) | 0.03 ([카드 산술] a/n = 0.06/2 · 5.94 + 2×0.03 = 6.000) | Li 자리 — 식 Li6−aM(a/n)PS5Cl · "aliovalent substitution of Li+ with multivalent cations" (p.1). 저자의 근거: a0 9.8346 Å (무치환보다 0.0055 작음) · d 감소 · ε 0.00433 (Table 1) · 점유 정련 · NMR 없음 | Li 만 줄어듦 (6 → 5.94) · S 5 · Cl 1 그대로 (염화물이 들여온 Cl 0.06 만큼 LiCl 을 0.94 로 줄여야 식이 맞음 [카드 산술] · 실제로 단 양은 [미확인]) · O · F 없음 | 1 | Pulverisette 7 · 550 rpm 20 h · 지르코니아 45 mL · 5 mm 공 ≈30 g · 공/분말 ≈15 · 한 번에 2.000 g · 건조 Ar (p.2) | 열처리 없음 ("without further heat treatment" · p.2) | Fig. 1a (가운데) | 본문: 표시 없음 ("No impurity was detected" · p.2) / 그림: 표시 없음 (● Argyrodite 만) | 해당 없음 | 27.1° 약한 돌기 (잡음의 ≈3.5 배) · 그 밖 (LiCl 34.9 · 50.2° 자리 포함) 없음 · 본 범위 10–60° · ⚠ 이 무늬는 Fig. 1a 의 Ca 0.005 · Fig. 1b 의 Mg 0.03 과 잡음까지 겹쳐 보인다 (상관 0.97 · 0.96 · 카드 §5.4) | "The a0 of Li5.94Ca0.03PS5Cl was 9.8346 Å, which was smaller than that of Li6PS5Cl." (p.4) |
| toan2024_ac_conductivity_mechanochemical_li6ps5cl_multivalent | Ca | CaCl2 + Li2S · P2S5 · LiCl | Li5.9Ca0.05PS5Cl (Fig. 1a · 3a · 3b · Table 2 · S1 · Fig. S1b · S3b · S5b) | 0.05 ([카드 산술] 5.9 + 2×0.05 = 6.000) | Li 자리 — 식 Li6−aM(a/n)PS5Cl · "aliovalent substitution of Li+ with multivalent cations" (p.1). 저자의 근거: 이 조성의 a0 · d · 변형은 원문에 없음 (Table 1 에 빠짐) · 점유 정련 · NMR 없음 | Li 만 줄어듦 (6 → 5.9) · S 5 · Cl 1 그대로 (염화물이 들여온 Cl 0.10 만큼 LiCl 을 0.90 로 줄여야 식이 맞음 [카드 산술] · 실제로 단 양은 [미확인]) · O · F 없음 | 1 | Pulverisette 7 · 550 rpm 20 h · 지르코니아 45 mL · 5 mm 공 ≈30 g · 공/분말 ≈15 · 한 번에 2.000 g · 건조 Ar (p.2) | 열처리 없음 ("without further heat treatment" · p.2) | Fig. 1a (위에서 둘째) | 본문: 표시 없음 ("No impurity was detected" · p.2) / 그림: 표시 없음 (● Argyrodite 만) | 해당 없음 | 27.1° 없음 · 그 밖 (LiCl 34.9 · 50.2° 자리 포함) 없음 · 본 범위 10–60° | "No impurity was detected, and all the peaks were assignable to the argyrodite phase (JCPDS 34-0688)." (p.2) |
| toan2024_ac_conductivity_mechanochemical_li6ps5cl_multivalent | Ca | CaCl2 + Li2S · P2S5 · LiCl | Li5.8Ca0.1PS5Cl (Fig. 1a · 1c · Table 1 · 2 · S1 · Fig. S1c · S3c · S5c · Fig. 3 에는 없음) | 0.1 ([카드 산술] 5.8 + 2×0.1 = 6.000) | Li 자리 — 식 Li6−aM(a/n)PS5Cl · "aliovalent substitution of Li+ with multivalent cations" (p.1). 저자의 근거: a0 9.8341 Å (무치환보다 0.0060 작음) · ε 0.00390 (Table 1) · SEM-EDS 의 Ca 분포 (Fig. 1c) · 점유 정련 · NMR 없음 | Li 만 줄어듦 (6 → 5.8) · S 5 · Cl 1 그대로 (염화물이 들여온 Cl 0.20 만큼 LiCl 을 0.80 로 줄여야 식이 맞음 [카드 산술] · 실제로 단 양은 [미확인]) · O · F 없음 | 1 | Pulverisette 7 · 550 rpm 20 h · 지르코니아 45 mL · 5 mm 공 ≈30 g · 공/분말 ≈15 · 한 번에 2.000 g · 건조 Ar (p.2) | 열처리 없음 ("without further heat treatment" · p.2) | Fig. 1a (맨 위) | 본문: 표시 없음 ("No impurity was detected" · p.2) / 그림: 표시 없음 (● Argyrodite 만) | 해당 없음 | 27.1° 는 잡음 크기 (≈1 배 · 못 가름) · 그 밖 (LiCl 34.9 · 50.2° 자리 포함) 없음 · 본 범위 10–60° · ⚠ 이 무늬는 Fig. 1b 의 Al 0.02 와 잡음까지 겹쳐 보인다 (상관 0.96 · 카드 §5.4) | "EDS results indicated that Ca was well dispersed in the prepared powder sample. The results suggest that the multivalent cations were successfully incorporated into the crystal structure of Li6PS5Cl." (p.4) |
| toan2024_ac_conductivity_mechanochemical_li6ps5cl_multivalent | Mg | MgCl2 + Li2S · P2S5 · LiCl | Li5.94Mg0.03PS5Cl | 0.03 ([카드 산술] a/n = 0.06/2 · 5.94 + 2×0.03 = 6.000) | Li 자리 — 식 Li6−aM(a/n)PS5Cl · "aliovalent substitution of Li+ with multivalent cations" (p.1). 저자의 근거: a0 9.8356 Å (−0.0045) · d 감소 · ε 0.00488 (Table 1) · 점유 정련 · NMR 없음 | Li 만 줄어듦 (6 → 5.94) · S 5 · Cl 1 그대로 (염화물이 들여온 Cl 0.06 만큼 LiCl 을 0.94 로 줄여야 식이 맞음 [카드 산술] · 실제로 단 양은 [미확인]) · O · F 없음 | 1 | Pulverisette 7 · 550 rpm 20 h · 지르코니아 45 mL · 5 mm 공 ≈30 g · 공/분말 ≈15 · 한 번에 2.000 g · 건조 Ar (p.2) | 열처리 없음 ("without further heat treatment" · p.2) | Fig. 1b (맨 위) | 본문: 표시 없음 ("No impurity was detected" · p.2) / 그림: 표시 없음 (● Argyrodite 만) | 해당 없음 | 27.1° 약한 돌기 (잡음의 ≈3 배) · 그 밖 (LiCl 34.9 · 50.2° 자리 포함) 없음 · 본 범위 10–60° · ⚠ 이 무늬는 Fig. 1a 의 Ca 0.005 · Ca 0.03 과 잡음까지 겹쳐 보인다 (상관 0.96 · 0.96 · 카드 §5.4) | "The change in the shape of the plots of Li5.94Mg0.03PS5Cl suggests that a change occurred in the microstructure, and this process was temperature-dependent." (p.6) |
| toan2024_ac_conductivity_mechanochemical_li6ps5cl_multivalent | Ba | BaCl2 + Li2S · P2S5 · LiCl | Li5.94Ba0.03PS5Cl | 0.03 ([카드 산술] a/n = 0.06/2 · 5.94 + 2×0.03 = 6.000) | Li 자리 — 식 Li6−aM(a/n)PS5Cl · "aliovalent substitution of Li+ with multivalent cations" (p.1). 저자의 근거: a0 9.8347 Å (−0.0054) · d 감소 · ε 0.00460 (Table 1) · 점유 정련 · NMR 없음 | Li 만 줄어듦 (6 → 5.94) · S 5 · Cl 1 그대로 (염화물이 들여온 Cl 0.06 만큼 LiCl 을 0.94 로 줄여야 식이 맞음 [카드 산술] · 실제로 단 양은 [미확인]) · O · F 없음 | 1 | Pulverisette 7 · 550 rpm 20 h · 지르코니아 45 mL · 5 mm 공 ≈30 g · 공/분말 ≈15 · 한 번에 2.000 g · 건조 Ar (p.2) | 열처리 없음 ("without further heat treatment" · p.2) | Fig. 1b (아래에서 둘째) | 본문: 표시 없음 ("No impurity was detected" · p.2) / 그림: 표시 없음 (● Argyrodite 만) | 해당 없음 | 27.2° 뚜렷한 작은 봉우리 (잡음의 ≈6.5 배 · Li2S 111 자리 27.0° 와 겹침 · 상 이름은 단정하지 않음 · 같은 그림 무치환에서는 못 가름) · 그 밖 (LiCl 34.9 · 50.2° 자리 포함) 없음 · 본 범위 10–60° | "The a0 values of Li5.94M0.06/n^nPS5Cl (M^n = Mg2+, Ca2+, Ba2+, Zn2+, Al3+, Y3+) were close to each other." (p.4) |
| toan2024_ac_conductivity_mechanochemical_li6ps5cl_multivalent | Zn | ZnCl2 + Li2S · P2S5 · LiCl | Li5.94Zn0.03PS5Cl | 0.03 ([카드 산술] a/n = 0.06/2 · 5.94 + 2×0.03 = 6.000) | Li 자리 — 식 Li6−aM(a/n)PS5Cl · "aliovalent substitution of Li+ with multivalent cations" (p.1). 저자의 근거: a0 9.8348 Å (−0.0053) · d 감소 · ε 0.00458 (Table 1) · 점유 정련 · NMR 없음 | Li 만 줄어듦 (6 → 5.94) · S 5 · Cl 1 그대로 (염화물이 들여온 Cl 0.06 만큼 LiCl 을 0.94 로 줄여야 식이 맞음 [카드 산술] · 실제로 단 양은 [미확인]) · O · F 없음 | 1 | Pulverisette 7 · 550 rpm 20 h · 지르코니아 45 mL · 5 mm 공 ≈30 g · 공/분말 ≈15 · 한 번에 2.000 g · 건조 Ar (p.2) | 열처리 없음 ("without further heat treatment" · p.2) | Fig. 1b (아래에서 셋째) | 본문: 표시 없음 ("No impurity was detected" · p.2) / 그림: 표시 없음 (● Argyrodite 만) | 해당 없음 | 27.1° 뚜렷한 작은 봉우리 (잡음의 ≈6 배 · Li2S 111 자리와 겹침 · 상 이름은 단정하지 않음) · 무늬 전체가 약함 (311 높이가 무치환의 ≈0.4 배) · 그 밖 (LiCl 34.9 · 50.2° 자리 포함) 없음 · 본 범위 10–60° | "The σDC and Ea,DC results confirmed that the multivalent cation was successfully incorporated into the crystal structure of Li6PS5Cl." (p.6) |
| toan2024_ac_conductivity_mechanochemical_li6ps5cl_multivalent | Al | AlCl3 + Li2S · P2S5 · LiCl | Li5.94Al0.02PS5Cl | 0.02 ([카드 산술] a/n = 0.06/3 · 5.94 + 3×0.02 = 6.000) | Li 자리 — 식 Li6−aM(a/n)PS5Cl · "aliovalent substitution of Li+ with multivalent cations" (p.1). 저자의 근거: a0 9.8354 Å (−0.0047) · d 감소 · ε 0.00418 (Table 1) · 점유 정련 · NMR 없음 | Li 만 줄어듦 (6 → 5.94) · S 5 · Cl 1 그대로 (염화물이 들여온 Cl 0.06 만큼 LiCl 을 0.94 로 줄여야 식이 맞음 [카드 산술] · 실제로 단 양은 [미확인]) · O · F 없음 | 1 | Pulverisette 7 · 550 rpm 20 h · 지르코니아 45 mL · 5 mm 공 ≈30 g · 공/분말 ≈15 · 한 번에 2.000 g · 건조 Ar (p.2) | 열처리 없음 ("without further heat treatment" · p.2) | Fig. 1b (위에서 둘째) | 본문: 표시 없음 ("No impurity was detected" · p.2) / 그림: 표시 없음 (● Argyrodite 만) | 해당 없음 | 27.1° 는 잡음 크기 (≈1 배 · 못 가름) · 그 밖 (LiCl 34.9 · 50.2° 자리 포함) 없음 · 본 범위 10–60° · ⚠ 이 무늬는 Fig. 1a 의 Ca 0.1 과 잡음까지 겹쳐 보인다 (상관 0.96 · 카드 §5.4) | "Li5.94Al0.02PS5Cl exhibited the highest σDC (approximately 2.36 × 10−3 S cm−1) at 25 °C." (p.6) |
| toan2024_ac_conductivity_mechanochemical_li6ps5cl_multivalent | Y | YCl3 + Li2S · P2S5 · LiCl | Li5.94Y0.02PS5Cl | 0.02 ([카드 산술] a/n = 0.06/3 · 5.94 + 3×0.02 = 6.000) | Li 자리 — 식 Li6−aM(a/n)PS5Cl · "aliovalent substitution of Li+ with multivalent cations" (p.1). 저자의 근거: a0 9.8349 Å (−0.0052) · d 감소 · ε 0.00445 (Table 1) · 점유 정련 · NMR 없음 | Li 만 줄어듦 (6 → 5.94) · S 5 · Cl 1 그대로 (염화물이 들여온 Cl 0.06 만큼 LiCl 을 0.94 로 줄여야 식이 맞음 [카드 산술] · 실제로 단 양은 [미확인]) · O · F 없음 | 1 | Pulverisette 7 · 550 rpm 20 h · 지르코니아 45 mL · 5 mm 공 ≈30 g · 공/분말 ≈15 · 한 번에 2.000 g · 건조 Ar (p.2) | 열처리 없음 ("without further heat treatment" · p.2) | Fig. 1b (위에서 셋째) | 본문: 표시 없음 ("No impurity was detected" · p.2) / 그림: 표시 없음 (● Argyrodite 만) | 해당 없음 | 27.15° 뚜렷한 작은 봉우리 (잡음의 ≈5.5 배 · Li2S 111 자리와 겹침 · 상 이름은 단정하지 않음) · 그 밖 (LiCl 34.9 · 50.2° 자리 포함) 없음 · 본 범위 10–60° | "The a0; d220, d311, d222; ε; and σDC values confirmed that the multivalent cations were successfully incorporated into the crystal structure of Li6PS5Cl." (p.7) |

**표 읽는 법 · 셈**
- **조성 목록이 그림 · 표마다 다르다.** 아래처럼 한 조성의 자료가 끝까지 이어지는 것은 Ca 0.03 과 Mg · Ba · Zn · Al · Y 뿐이다.

| Ca 조성 | `Fig. 1` a 회절 | `Table 1` 격자 | σ′ · ε′ · tan δ | `Table S1` A · n | `Fig. 3` σ_DC | `Table 2` Ea |
|---|---|---|---|---|---|---|
| 0.002 | 없음 | 없음 | `Fig. S1` · `S3` · `S5` 의 a | 있음 | 있음 (식 Li₅.₉₉₆) | 있음 |
| 0.005 | 있음 | 있음 | **없음** | **없음** | 있음 | **없음** |
| 0.03 | 있음 | 있음 | `Fig. 2` b · 4b · 5b (§9 ②) | 있음 | 있음 | 있음 |
| 0.05 | 있음 | **없음** | `Fig. S1` · `S3` · `S5` 의 b | 있음 | 있음 | 있음 |
| 0.1 | 있음 | 있음 | `Fig. S1` · `S3` · `S5` 의 c | 있음 | **없음** | 있음 |

- **같은 시료, 두 식**: Ca 0.002 는 `Fig. 3` 에서 Li₅.₉₉₆Ca₀.₀₀₂PS₅Cl, 본문 (p.4 · p.6 · p.7) · `Table 2` · SI 전부에서 Li₅.₉₆Ca₀.₀₀₂PS₅Cl 이다. 전하를 셈하면 5.996 쪽이 6.000 으로 맞고 5.96 쪽은 5.964 라 0.036 모자란다. 금속 수는 두 식 모두 0.002 다 [카드 산술]. (Li₅.₉₆ 이 맞고 Ca 0.02 의 오기일 가능성도 전하로는 남지만, `Fig. 3` 의 순서 — 0.002 → 0.005 → 0.03 → 0.05 — 는 0.002 와 맞는다 [카드 해석].)
- 나머지 열 조성은 Li + n·M = 6.000 으로 모두 맞는다 [카드 산술].
- **원료 셈** [카드 산술]: 금속이 염화물로 들어오므로 Cl 을 1 로 지키려면 LiCl 을 그만큼 줄여야 한다. 예) Li₅.₉₄Mg₀.₀₃PS₅Cl = 2.5 Li₂S + 0.5 P₂S₅ + 0.94 LiCl + 0.03 MgCl₂. 실제로 단 양은 *"an appropriate amount"* 뿐이라 [미확인] 이다. LiCl 을 줄이지 않았다면 Cl 이 많은 조성이 되고 다른 이야기가 된다.
- `Fig. 3` 캡션과 `Fig. 1` 캡션의 금속 목록에는 Ca 0.03 이 없지만 `Fig. 3` c · d 에는 그려져 있다.

## 4. 방법 — 적힌 것 / 안 적힌 것

**합성 (p.2 · `txt_p2_synthesis_550rpm_20h_no_heat`)** [본문] — Li₂S · P₂S₅ · LiCl · CaCl₂ · BaCl₂ · MgCl₂ · YCl₃ · AlCl₃ · ZnCl₂ (모두 Macklin 99.9 %). 한 번에 2.000 g · 유발 ≈15 분 (원문 'agar and a mortar' = agate 오기로 보임) · 지르코니아 용기 45 mL · 지르코니아 공 5 mm ≈30 g · 공/분말 질량비 ≈15 · **550 rpm 20 h** · Fritsch Pulverisette 7. *"The samples were recovered and characterized without further heat treatment."* 전 과정 건조 Ar.

**회절 · 현미경 (p.2 · `txt_p2_xrd_sem_instrument`)** [본문] — XRD Bruker 'X8' · 그림 축 표기 Cu Kα · 10–60° · Ar 글러브박스에서 밀봉 홀더에 담음. SEM Hitachi S4800 · EDS Oxford ULTIM MAX.

**격자 상수 (p.2–3 · `eq_1` · `eq_2` · `eq_3` · `txt_p2_no_impurity_planes`)** [본문] — 봉우리마다 식 (1) Bragg 과 식 (2) 입방정 관계로 a 를 내고, 식 (3) Nelson–Riley 함수 ½(cos²θ/sin θ + cos²θ/θ) 를 가로축으로 두고 직선으로 잇는 방법 (함수가 0 이 되는 끝의 a 가 a₀). **변형 ε** = 식 (4) Williamson–Hall: β cos θ = 4ε sin θ + kλ/d 의 기울기 (`eq_4`). Rietveld 정련은 없다.

**임피던스 (p.2 · `txt_p2_pellet_330MPa_1` · `txt_p2_pellet_330MPa_2`)** [본문] — Autolab PGSTAT302N · 9 MHz–10 Hz · 100 mV · 펠릿 ≈160 mg · 지름 10 mm · 두께 1.2–1.4 mm · **330 MPa** 일축 냉간 가압 (상온) · 폴리카보네이트 홀더 · 스테인리스 막대 둘 (차단 전극) · N₂ 흐름의 유리관 · 상온 → 110 °C 로 올리며 온도마다 1 h.

**σ 를 낸 법 (p.4–5 · `eq_5` · `eq_6`)** [본문] — Nyquist 절편이 아니라 σ′(ω) 에 Jonscher 식 **σ = σ_DC + Aωⁿ** 을 맞춰 σ_DC · A · n 을 얻음. Ea,DC = σ = σ₀ exp(−Ea,DC/k_BT) (lnσ 꼴 · lnσT 아님). Ea,m · τ₀,m = tan δ 의 저주파 봉우리 자리의 온도 의존.

**안 적힌 것** [모두 미확인]: 원료를 단 양 · 돌리고 쉬는 간격 · XRD 스캔 속도 · 시료 높이 보정이나 내부 표준 · 봉우리 자리를 정한 법 (Kα₂ 분리) · **격자 상수의 오차** · Williamson–Hall 의 기기 폭 보정 · 측정 중 누른 압력 · 상대 밀도 · 펠릿마다의 두께 · σ 의 반복 수와 오차 · Jonscher 맞춤의 주파수 구간 · Nyquist 그림 · 전자 전도도.

**계산 없음** — DFT · MD · MLIP 모두 원문에 없다. **수분 (H₂S) · Li 대칭 셀 · CCD · 양극 전지 시험도 원문에 없다.**

## 5. 회절을 다시 본 절 — 저자의 표시와 판독을 나눔

### 5.1 저자의 표시와 문장

| 그림 | 시료 | 저자가 그림에 표시한 것 | 저자가 글로 쓴 것 |
|---|---|---|---|
| `Fig. 1` a (10–60°) | 무치환 · Ca 0.005 · 0.03 · 0.05 · 0.1 | ● Argyrodite 만 (무늬마다 11 곳) | *"No impurity was detected, and all the peaks were assignable to the argyrodite phase (JCPDS 34-0688)."* (p.2) |
| `Fig. 1` b (10–60°) | 무치환 · Ba · Zn · Mg 0.03 · Y · Al 0.02 | ● Argyrodite 만 (무늬마다 9 곳 · Zn 만 8 곳 — ≈40° 에 표시 없음 · 55 · 59° 의 약한 선에는 모두 표시 없음) | 〃 |

기준 카드 JCPDS 34-0688 은 **Li₇PS₆** 이고 (*"indexed to cubic Li7PS6 in the F-43m space group"*) Li₆PS₅Cl 의 참조 막대는 그림에 없다.

### 5.2 저자 표시는 없는데 보이는 것 [판독]

argyrodite 선은 a = 9.8401 Å 의 F-43m 으로 셈한 자리 (15.59 · 18.01 · 25.58 · 30.10 · 31.47 · 36.50 · 39.90 · 40.99 · 45.10 · 48.00 · 52.57 · 55.18 · 56.03 · 59.35°) 로 갈라냈다 [카드 산술]. 세기는 화소 높이 ÷ 그 무늬의 잡음이고, 바탕을 빼는 법에 따라 배수가 달라진다 (2 차 바탕으로 다시 읽으면 무치환 · Ca 0.1 · Al ≈3 · Ca 0.005 · Ca 0.03 · Mg ≈5 · Ba · Zn · Y 5–11 배 · Ca 0.05 는 없음 — 센 순서는 같다). 상 이름은 붙이지 않는다.

| 시료 | 27.1° 근처 | 그 밖 (10–60°) |
|---|---|---|
| 무치환 (a · b 두 칸) | 26.95–27.0° 에 ≈1 배 — 못 가름 | 없음 |
| Ca 0.005 | 27.1° ≈3 배 — 약한 돌기 | 없음 |
| Ca 0.03 | 27.1° ≈3.5 배 — 약한 돌기 | 없음 |
| Ca 0.05 | 0.5 배 — 없음 | 없음 |
| Ca 0.1 | ≈1 배 — 못 가름 | 없음 |
| Mg 0.03 | 27.1° ≈3 배 — 약한 돌기 | 없음 |
| **Ba 0.03** | **27.2° ≈6.5 배 — 뚜렷** | 없음 |
| **Zn 0.03** | **27.1° ≈6 배 — 뚜렷** | 없음 (무늬 전체가 약함) |
| Al 0.02 | ≈1 배 — 못 가름 | 없음 |
| **Y 0.02** | **27.15° ≈5.5 배 — 뚜렷** | 없음 |

- 이 자리는 Li₂S 의 가장 센 선 (≈27.0°) 과 **겹친다**. 상 이름은 이 카드가 정하지 않는다.
- 짝 논문은 같은 다섯 금속 가운데 Ba · Zn · Al · Y 시료의 같은 자리를 두고 *"Li2S was confirmed … based on the diffraction peak at 2θ ≈ 27°"* 라고 적었다 (`hikima2020_…` 원문 p.4). 이 논문은 '불순물이 없다' 고 적었고 (p.2) 27° 봉우리는 언급하지 않는다.
- 금속 염화물이나 금속 황화물의 자리에 따로 선 봉우리는 어느 무늬에서도 보이지 않는다 [판독]. 화학식당 0.002–0.1 의 적은 양이라 실험실 회절에서 안 보이는 것이 없다는 뜻은 아니다 [카드 해석].
- **넣은 염화물의 무게 몫** [카드 산술 · 식대로 달고 금속이 모두 염화물로 남았다고 칠 때의 위쪽 끝 · x·M(MClₙ) ÷ M(조성)]: Ca 0.005 · 0.03 · 0.05 · 0.1 이 0.2 · 1.2 · 2.1 · **4.1 wt%**, Mg 1.1 · Ba 2.3 · Zn 1.5 · Al 1.0 · Y 1.5 wt% 다. 짝 논문에서 저자가 금속 든 상을 표시한 두 시료는 같은 셈으로 6.3 (CaS) · 7.5 wt% (YCl₃) 라, 이 논문의 조성은 모두 그보다 적게 넣은 것이다. 원문에 검출 한계가 없어 '불순물이 없다' 가 몇 wt% 아래를 뜻하는지는 [미확인].
- **면 지수 두 개가 자리와 안 맞는다**: 본문은 봉우리 11 개를 [111] · [200] · [220] · [311] · [222] · **[420]** · [422] · [511] · [440] · **[600]** · [620] 에 배정했다 (p.2). 그림의 표시는 ≈39.9° 와 ≈55.1° 인데 이 자리는 a = 9.84 Å 에서 331 (39.90°) 과 531 (55.18°) 이고, 420 은 40.99°, 600 은 56.03° 다 [카드 산술]. 그대로 a 를 셈하면 39.9° 봉우리에서 10.10 Å 이 나온다 [카드 산술]. 실제 계산에 이 두 봉우리를 썼는지는 [미확인] 이다.

### 5.3 격자 상수가 준 것 — 저자의 핵심 근거를 다시 재기

`Table 1` [본문] · 오른쪽 세 칸은 [카드 산술]:

| 시료 | a₀ (Å) | d₂₂₀ / d₃₁₁ / d₂₂₂ (Å) | ε | Δa₀ (Å) | a₀ 로 셈한 d 와 인쇄값 | 인쇄된 d 가 뜻하는 a (Å) |
|---|---|---|---|---|---|---|
| 무치환 | 9.8401 | 3.4790 / 2.9669 / 2.8406 | 0.00330 | 0 | 셋 다 같음 | 9.8401 |
| Ca 0.005 | 9.8400 | 3.4790 / 2.9669 / 2.8406 | 0.00418 | −0.0001 | 셋 다 같음 | 9.8401 |
| Ca 0.03 | 9.8346 | 3.4781 / 2.9661 / 2.8399 | 0.00433 | −0.0055 | **안 맞음** (3.4771 / 2.9652 / 2.8390) | 9.8374–9.8377 |
| Ca 0.1 | 9.8341 | 3.4779 / 2.9660 / 2.8397 | 0.00390 | −0.0060 | **안 맞음** (3.4769 / 2.9651 / 2.8389) | 9.8370–9.8371 |
| Ba 0.03 | 9.8347 | 3.4771 / 2.9653 / 2.8390 | 0.00460 | −0.0054 | 셋 다 같음 | 9.8347 |
| Zn 0.03 | 9.8348 | 3.4771 / 2.9653 / 2.8391 | 0.00458 | −0.0053 | 셋 다 같음 | 9.8348 |
| Mg 0.03 | 9.8356 | 3.4774 / 2.9655 / 2.8393 | 0.00488 | −0.0045 | 셋 다 같음 | 9.8356 |
| Al 0.02 | 9.8354 | 3.4778 / 2.9667 / 2.8404 | 0.00418 | −0.0047 | **안 맞음** (3.4773 / 2.9655 / 2.8392) | 9.8367–9.8394 |
| Y 0.02 | 9.8349 | 3.4772 / 2.9653 / 2.8391 | 0.00445 | −0.0052 | 셋 다 같음 | 9.8349 |

- **면 간격 d 는 독립 증거가 아니다.** 아홉 가운데 여섯 줄은 d = a₀/√(h² + k² + l²) 로 셈한 값과 넷째 자리까지 같다. 저자는 a₀ · d · ε 을 나란한 근거로 들지만 (초록 · p.7) a₀ 와 d 는 한 숫자다. 나머지 세 줄 (Ca 0.03 · Ca 0.1 · Al 0.02) 은 서로 안 맞고 까닭이 없다.
- **변화의 크기**: −0.0045 – −0.0060 Å (0.05–0.06 %). 220 에서 +0.015°, 440 에서 +0.032° 에 해당한다 [카드 산술]. **a₀ 에 오차가 없다.** 같은 문단이 인용한 문헌값은 9.8397(4) 로 오차가 있다.
- **그림에서 다시 셈해 보면** [판독 + 카드 산술 · 일곱 봉우리 (111 · 200 · 220 · 222 · 422 · 511 · 440) 의 꼭대기 무게 중심 → Nelson–Riley 직선]: 무치환 9.841 ± 0.005 Å 로 인쇄값 9.8401 이 그대로 나온다. 넣은 시료는 Ca 0.005 9.838 · Ca 0.03 9.839 · Mg 9.839 · Ca 0.05 9.840 · Ca 0.1 9.842 · Al 9.844 · Ba 9.842 · Zn 9.847 · Y 9.849 (모두 ±0.003–0.006). **그림으로는 이 크기의 줄어듦을 있다고도 없다고도 할 수 없다** — 맞춤 오차가 보고된 변화만 하다. 원자료라면 더 잘 가를 수 있겠지만 저자의 오차가 없어 확인할 수 없다.
- **눈에 보이는 봉우리 이동은 훨씬 크고 다른 꼴이다**: 무치환의 220 은 25.47°, 넣은 시료는 25.53–25.68° 이고 440 은 52.45° ↔ 52.50–52.64° 다 [판독]. 차이가 각도에 따라 커지지 않고 거의 일정하다 (Ba: +0.20 at 111 · +0.19 at 220 · +0.19 at 440). 격자 변화라면 각이 클수록 커져야 하므로 시료 높이 차이의 꼴이다 [카드 해석]. Nelson–Riley 외삽은 이런 어긋남을 걷어내는 방법이라 방법의 선택은 맞다. 다만 걷어낼 어긋남 (≈0.2°) 이 남길 신호 (≈0.02–0.03°) 의 열 배 가까이라 오차가 꼭 필요하다.
- **금속의 크기와 관계가 없다**: Ba²⁺ 는 Mg²⁺ 보다 훨씬 큰데 (짝 논문이 적은 Shannon 반지름 Ba²⁺ 1.35 ↔ Li⁺ 0.59 Å) a₀ 는 여섯 금속 (0.03 · 0.02) 이 모두 0.0010 Å 안에 모인다. 저자는 이를 *"close to each other"* 라고만 적고, 줄어드는 까닭을 이온 크기가 아니라 다가 이온과 음이온의 센 정전기 인력으로 설명한다 (p.4 · `txt_p4_a0_reduced_vacancy`).
- **양과도 비례하지 않는다**: Ca 0.005 → 0.03 에서 −0.0054 Å, 0.03 → 0.1 에서 −0.0005 Å 다 [카드 산술]. 550 °C 로 구운 `adeli2021_…` 의 Ca 0.15 는 9.8598 → 9.8414 Å (−0.018) 다 (그 카드의 값). 저자는 격자가 준 것이 ref 11 · 12 와 맞는다고 적는다 (p.4). ref 12 의 카드 (`zhang2020_…` §10 ①) 는 그쪽의 줄어듦이 자기 회절과 0.2 Å 어긋나는 대조군 값에 기댄 것이라고 적었으므로, 뒷받침으로는 ref 11 쪽만 센다 [카드 해석].
- **변형 ε**: 모두 양수이고 넣은 쪽이 크다 (0.0033 → 0.0039–0.0049). 그러나 a₀ 가 안 변했다는 Ca 0.005 에서 이미 0.0042 로 뛰고 Ca 0.1 에서 도로 준다. 넣은 양과 나란하지 않다. 기기 폭 보정은 원문에 없다.

### 5.4 서로 다른 라벨의 무늬가 겹쳐 보이는 문제 ⚠

`Fig. 1` a · b 와 짝 논문의 `Fig. 1` · `Fig. 3` 을 화소로 옮긴 뒤, 봉우리가 없는 네 구간 (10.6–14.4 · 18.9–24.3 · 33.8–38.9 · 41.6–43.8°) 에서 느린 바탕을 빼고 **잡음끼리의 상관**을 봤다. 보통 따로 잰 두 무늬의 잡음은 닮지 않는다. [판독 + 카드 산술]

| 견준 짝 | 잡음 상관 | 뜻 |
|---|---|---|
| (기준) `Fig. 1` a 무치환 ↔ `Fig. 1` b 무치환 | 0.90–0.98 (읽는 법 둘) | 같은 라벨을 두 칸에서 읽었을 때의 크기 (기준) |
| (기준) 이 논문 안 그 밖의 다른 라벨끼리 | 0.01–0.36 | 겹쳐 보이지 않는 짝의 크기 |
| (기준) 같은 짝을 0.5–1.5° 밀어 견줌 | 절댓값 0.35 이하 | 우연의 크기 |
| **Ca 0.005 ↔ Ca 0.03** | **0.97** | 라벨은 다른 조성 · 상관은 위 기준과 비슷한 크기 |
| **Ca 0.005 ↔ Mg 0.03** · **Ca 0.03 ↔ Mg 0.03** | **0.96–0.97 · 0.96** | 라벨은 다른 금속 |
| **Ca 0.1 ↔ Al 0.02** | **0.96** | 라벨은 다른 금속 |
| 이 논문 ↔ 짝 논문 (같은 금속): Ca 0.05 0.92 · Ca 0.03 0.91 · Ca 0.1 0.90–0.91 · Al 0.91 · Y 0.90–0.91 · Ba 0.84–0.85 · 무치환 0.67–0.80 | 0.67–0.92 | 두 논문의 무늬끼리 |
| 〃 Zn ↔ 짝 논문의 'ZrCl2' 라벨 | 네 구간 합 ≈0.7–0.9 (읽는 법에 따라) | 겹쳐 보임 · 짝 논문 그림의 y 축 눈금을 곡선과 함께 읽으면 첫 구간 (10.6–14.4°) 만 0.1–0.4 로 떨어짐 |
| 〃 라벨이 다른데 겹침: 이 논문 Ca 0.005 · Mg 0.03 ↔ 짝 논문 Ca 0.03 · Sr 0.03 · 이 논문 Al 0.02 ↔ 짝 논문 Ca 0.1 | 0.89–0.93 | 〃 |

- 이 카드가 말하는 것은 **'그림으로는 같은 무늬로 보인다' 까지**다. 봉우리 자리도 일곱 곳 모두 0.01–0.02° 안에서 같다. 까닭은 모르고 원자료도 없다 [미확인].
- **값은 재는 법에 따라 달라진다**: 이 표는 구간마다 3 차식으로 바탕을 뺐고 상대 카드 (`hikima2020_…` §5.4) 는 0.9° 이동 평균으로 뺐다. 그래서 두 논문 사이의 같은 짝이 여기서는 0.67–0.92, 거기서는 0.70–0.84 다. 겹쳐 보이는 짝은 두 법에서 같다. 두 카드의 상관 값끼리는 견주지 않고, 저마다의 기준과만 견준다. 두 논문 사이에서 겹치지 않는 짝은 0.35 이하이고, 이 논문 Ca 0.05 ↔ 짝 논문 Ca 0.2 하나만 0.38–0.45 다 [판독 + 카드 산술].
- **Zn 짝도 겹쳐 보인다**: 네 구간 합은 읽는 법에 따라 ≈0.7–0.9 이고, 상대 카드의 0.77 (라벨 색 화소만 따라 읽은 값) 도 그 안이다. 짝 논문 `Fig. 3` 에서는 y 축 눈금이 이 곡선 바로 아래 (≈11° 까지) 에 있어, 눈금까지 함께 읽으면 첫 구간 (10.6–14.4°) 의 상관이 떨어져 합이 낮게 나온다. 눈금을 빼고 읽으면 첫 구간도 나머지 구간과 비슷하게 닮았다 [판독 + 카드 산술].
- 두 논문의 방법 절이 적은 조건: 이 논문은 Bruker X8 · 550 rpm · 염화물 원료 (p.2), 짝 논문은 Rigaku Ultima IV · 600 rpm · Ca 와 Ba 는 황화물 원료 (짝 논문 p.2).
- **그래서 생기는 제약**: (1) `Fig. 1` 의 Ca 0.005 · Ca 0.03 · Mg 0.03 · Ca 0.1 · Al 0.02 무늬가 저마다 그 라벨의 조성을 나타내는지 이 논문만으로는 확인할 수 없다. (2) 무늬가 같다면 `Table 1` 의 서로 다른 a₀ (9.8400 · 9.8346 · 9.8356) 와 ε (0.00418 · 0.00433 · 0.00488) 은 조성의 차이로 읽을 수 없다. 표의 값을 어느 무늬와 어떤 맞춤으로 냈는지는 [미확인]. (3) 이 논문과 짝 논문의 회절을 **독립인 두 번의 확인으로 세지 않는다.**

### 5.5 EDS (Ca 0.1 · `Fig. 1` c)

저자: *"EDS results indicated that Ca was well dispersed in the prepared powder sample."* (p.4) 그림을 24 화소 칸으로 나눠 점 밀도를 세면 [판독 · 카드 산술] 칸마다의 흩어짐 (표준편차 ÷ 평균) 이 S 0.27 · P 0.31 · Cl 0.40 인데 **Ca 는 0.83** 이다. S 는 점이 많은데 Ca 는 거의 없는 칸이 가운데 아래와 위쪽에 넓게 있다. 입자 모양의 그늘 효과일 수 있어 뭉쳤다고 단정하지 않는다. 다만 'well dispersed' 는 이 그림에서 다른 세 원소만큼 고르다는 뜻이 아니다. 배율 (자 3 µm) 도 결정 안과 경계를 가르지 못한다.

## 6. 핵심 수치

**조건 공통**: 330 MPa 냉간 가압 펠릿 · 스테인리스 차단 전극 · N₂ 흐름 · 전체 σ (벌크 + 입계) · σ_DC = Jonscher 맞춤의 상수항 · 측정 중 압력과 상대 밀도 [미확인].

### 6a. σ_DC (mS/cm) · Ea

20–110 °C 와 25 °C 칸은 [판독 `Fig. 3` · ±3–5 %] · 굵은 숫자 넷 (무치환 1.25 · 2.15 · Al 0.02 의 2.36 · 6.00) 은 [본문 p.6]. Ea · τ₀ 는 [본문 Table 2].

| 시료 | 20 °C | 25 °C (그림 b · d) | 50 °C | 70 °C | 90 °C | 110 °C | Ea,DC (kJ/mol · eV) | Ea,m (eV) | τ₀,m (s) |
|---|---|---|---|---|---|---|---|---|---|
| 무치환 | 1.1 | **1.25** | **2.15** | 2.95 | 3.9 | 5.3 | 16 · 0.16 | 0.19 | 5.47×10⁻⁷ |
| Ca 0.002 | 1.25 | 1.30 | 2.5 | 4.5 | 9.0 | 15 | 26 · 0.26 | 0.24 | 2.56×10⁻⁹ |
| Ca 0.005 | 1.45 | 1.75 | 4.0 | 8.1 | 13 | 20 | 없음 | 없음 | 없음 |
| Ca 0.03 | 1.6 | 1.92 | 5.0 | 9.5 | 17 | 26 | 29 · 0.29 | 0.28 | 6.31×10⁻⁹ |
| **Ca 0.05** | 0.90 | 1.07 | 2.5 | 5.4 | 11 | 15.5 | 28 · 0.28 | 0.31 | 1.57×10⁻⁹ |
| Ca 0.1 | `Fig. 3` 에 없음 (≈1.1 [카드 산술 §6c]) | — | — (≈2.8–3.1) | — (≈6–7) | — | — (≈16) | 31 · 0.31 | 0.34 | 6.79×10⁻⁹ |
| Mg 0.03 | 0.95 | 1.25 | 3.5 | 6.0 | 11 | 16 | 29 · 0.29 | 0.31 | 4.42×10⁻⁹ |
| **Ba 0.03** | 0.85 | 1.13 | 3.0 | 5.0 | 8.0 | 12 | 27 · 0.27 | 0.31 | 8.66×10⁻⁹ |
| Zn 0.03 | 1.5 | 1.98 | 5.0 | 10 | 15 | 22 | 28 · 0.28 | 0.31 | 1.39×10⁻⁹ |
| **Al 0.02** | 1.85 | **2.36** | **6.00** | 12 | 20 | 30 | 29 · 0.29 | 0.33 | 2.26×10⁻⁹ |
| Y 0.02 | 1.2 | 1.69 | 5.0 | 9.0 | 14 | 21 | 29 · 0.29 | 0.30 | 1.64×10⁻⁹ |

- **'25 °C 에서 넣은 시료가 모두 높다' 는 자기 그림과 어긋난다.** `Fig. 3` b · d 에서 Ca 0.05 (1.07) 와 Ba (1.13) 는 무치환 1.25 보다 **낮고** Mg (1.25) 는 같다 [판독]. 잰 온도인 20 °C 에서는 Ca 0.05 · Mg · Ba 셋이 무치환보다 낮다. 50 °C 부터는 모두 높다.
- Al 의 상승은 25 °C 에서 1.89 배, 50 °C 에서 2.79 배다 [카드 산술].
- **Ea 가 큰 쪽이 σ 도 높다** — 그러면 앞인자가 커야 한다 [카드 산술 · σ₀ = σ·exp(Ea/kT) · 25 °C · 인쇄된 σ_DC 와 kJ/mol 값]: 무치환 (1.25 mS/cm · 16) ≈0.8 S/cm → Al (2.36 · 29) ≈280 S/cm 로 ≈360 배다. Ea 증가만으로는 25 °C σ 가 ≈1/190 로 줄어야 한다. 저자는 Ea 증가를 갇힘으로, σ 증가를 공공과 짧은 τ₀ 로 설명하지만 (p.7) σ₀ 는 식에만 있고 (p.6) 값을 주지 않는다. 짝 논문도 같은 방향이다 (50 °C · 무첨가 → Y 0.02 에서 ≈20–50 배 · `hikima2020_…` §6a).

### 6b. '25 °C' 는 맞춤 직선에서 뽑은 값으로 보인다 [카드 산술]

`Fig. 2` · `Fig. 3` a · c · SI 의 온도는 모두 **20 · 50 · 70 · 90 · 110 °C** 다. `Fig. 3` a · c 의 다섯 점에 lnσ 대 1/T 직선을 그어 25 °C 를 뽑으면 무치환 1.26 · Ca 0.002 1.30 · 0.005 1.76 · 0.03 1.99 · 0.05 1.07 · Mg 1.26 · Ba 1.13 · Zn 1.98 · Al 2.37 · Y 1.69 가 되어 인쇄된 막대와 거의 모두 1 % 안에서 같다 (0.03 만 1.92). ⇒ 초록의 **2.36 mS/cm 는 맞춤 직선에서 뽑은 값으로 보인다**. 그림에 실린 가장 낮은 온도의 값은 20 °C 1.85 다. 원문은 25 °C 값을 어떻게 얻었는지 말하지 않는다 [미확인].

Ea 도 같은 직선 (lnσ · 20–110 °C) 으로 다시 나온다: 무치환 0.166 · Ca 0.002 0.271 · Al 0.303 eV ↔ 인쇄 16 · 26 · 29 kJ/mol = 0.166 · 0.269 · 0.301 eV. 두 가지가 어긋난다: (가) `Table 2` 의 eV 는 kJ/mol 을 96.5 가 아니라 **100 으로 나눈 값**이다 (29 → 0.29 · 맞는 값 0.30). (나) Ca 0.05 는 다시 셈하면 30.6 kJ/mol 인데 28 로 적혀 있다. SI 에서 되살린 Ca 0.1 은 거꾸로 ≈28 인데 31 로 적혀 있다 — 두 칸이 바뀐 것처럼 보이지만 확인할 수 없다 [미확인].

### 6c. σ_DC 와 '평평한 구간의 σ' 는 다르다 ⚠

| 시료 | 20 °C: σ_DC / 10⁵ Hz 의 σ′ | 50 °C: σ_DC / 10⁵ Hz 의 σ′ | n (20 → 110 °C) [본문 Table S1] |
|---|---|---|---|
| 무치환 | 1.1 / ≈1.3 | 2.15 / ≈2.5 | 0.241 → 0.212 |
| Ca 0.002 | 1.25 / 1.5 | **2.5 / 6.2** | 0.106 → 0.066 |
| Ca 0.05 | 0.90 / 1.7 | **2.5 / 5.6** | 0.048 → 0.063 |
| Ca 0.1 | ≈1.1 / 1.4 | ≈2.9 / 4.6 | 0.105 → 0.104 |
| Ba 0.03 | 0.85 / 1.4 | 3.0 / 6.4 | 0.089 → 0.054 |
| Zn 0.03 | 1.5 / 1.8 | 5.0 / **8.1** | 0.135 → 0.070 |
| Mg 0.03 | 0.95 / 0.95 | 3.5 / 4.0 | 0.111 → 0.090 |
| Al 0.02 | 1.85 / ≈1.9 | 6.0 / 6.9 | 0.199 → 0.387 |
| Y 0.02 | 1.2 / 1.5 | 5.0 / **8.1** | 0.074 → 0.033 |

(σ′ 는 [판독 `Fig. 2` · `Fig. S1` · `Fig. S2` · ±5 %] · Ca 0.1 의 σ_DC 는 σ′(10⁵–10⁶ Hz) − Aωⁿ [카드 산술] · Ca 0.03 은 §9 ② 때문에 뺐다.)

- 인쇄된 σ_DC · A · n 으로 식 (5) 를 다시 그리면 (ω = 2πf · 10⁵ Hz) 표의 시료들이 대부분 그림과 ±10 % 안에서 맞고 가장 벌어진 곳도 ≈18 % 다 [카드 산술]. 곧 **20 · 50 °C 의 맞춤은 대체로 재현된다**. 표 밖에서는 Mg 70 °C 가 더 벌어진다 (맞춤 6.3 ↔ 그림 ≈8.2 mS/cm · −24 %) [판독 · 카드 산술]. 문제는 뜻이다.
- n 이 0.03–0.1 이면 Aωⁿ 은 주파수에 거의 안 변하는 **또 하나의 상수**다. 상수 둘을 한 평평한 구간에서 가르는 셈이라 σ_DC 가 맞춤 구간에 크게 휘둘린다. Ca 0.002 의 50 °C 에서는 평평한 값의 40 % 만 σ_DC 로 남는다.
- **순서가 바뀐다**: 50 °C 에서 σ_DC 는 Al 이 가장 높지만 (6.0) 평평한 구간의 σ′ 는 Zn · Y (8.1) 가 Al (6.9) 보다 높다 [판독]. 20 °C 에서는 두 방법 모두 Al 이 가장 높다.
- 짝 논문의 σ 는 Nyquist 절편이라 '평평한 구간의 σ′' 쪽에 가깝다. **두 논문의 σ 를 나란히 놓을 때 정의를 먼저 맞춰야 한다.**
- *"The A values of the doped samples were approximately 10¹ to 10² times that of Li6PS5Cl"* (p.5) 은 대체로 맞지만 (4–315 배) **σ 가 가장 높은 Al 은 0.3–2.0 배, Mg 는 50 · 70 °C 에서 1.7 · 1.8 배**다 [카드 산술 · Table S1]. A 의 크기로 σ 상승을 설명할 수 없다.

### 6d. 그 밖

| 양 | 값 | 위치 · 표지 |
|---|---|---|
| 입자 크기 (Ca 0.1 · SEM) | *"several hundred nanometer"* · 그림 한가운데에는 ≈8 µm 의 덩어리가 있다 [판독] | p.4 [본문] · `Fig. 1` c |
| 상대 밀도 | 원문에 없음. 160 mg · 지름 10 mm · 두께 1.2–1.4 mm 면 1.70–1.46 g/cm³, a₀ 로 셈한 1.87 g/cm³ 의 ≈91–78 % ('≈' 값의 셈) | p.2 · [카드 산술] |
| ε′ (10 Hz) | 20 °C 무치환 ≈6×10³ · 110 °C ≈10⁵ | `Fig. 4` a [판독] |
| τ₀ 의 비 (무치환 ÷ 넣은 시료) | 63–394 | Table 2 [카드 산술] |

## 7. 짝 논문과 나란히 — '금속이 어디에 있다고 적었나'

두 논문은 **같은 저자 (Nguyen Huu Huy Phuc) 가 걸쳐 있고** 볼밀만 쓰는 방식도 같다. 결론은 반대다. 아래 문장은 두 PDF 에서 그대로 옮겼다. 쪽은 각 PDF 의 쪽이다. 상대 논문의 x 는 몰 섞은 비라 화학식당 수는 x/(1 − x) 다 [카드 산술].

| 금속 | 이 논문 (2024) | 상대 논문 `hikima2020_…` (2020) |
|---|---|---|
| **Ca** | 0.002–0.1. *"The a0 of Li5.94Ca0.03PS5Cl was 9.8346 Å, which was smaller than that of Li6PS5Cl."* (p.4) · *"EDS results indicated that Ca was well dispersed in the prepared powder sample. The results suggest that the multivalent cations were successfully incorporated into the crystal structure of Li6PS5Cl."* (p.4) | 0.010–0.25. *"This indicated that Ca2+ was not incorporated into the Li6PS5Cl crystal lattice and a solid solution, such as Li6−2xCaxPS5Cl, did not form during planetary ball milling without heat treatment."* (p.3) |
| **Ba** | 0.03 · a₀ 9.8347 Å. 아래 공통 문장 | 0.031. *"no peak shifts of were observed in the BaS, SrS, YCl3, AlCl3, or ZnCl2 doped samples"* (p.4) |
| **Zn** | 0.03 · a₀ 9.8348 Å. 〃 | 0.031 (회절 그림) · 0.020 (σ 그림) · 그림 라벨은 Zr. 〃 |
| **Al** | 0.02 · a₀ 9.8354 Å. 〃 | 0.020. 〃 |
| **Y** | 0.02 · a₀ 9.8349 Å. 〃 | 0.020 · 0.111. 〃 · *"The TEM observations indicated that a solid solution was not formed."* (p.5) |
| **공통 문장** | *"No impurity was detected, and all the peaks were assignable to the argyrodite phase (JCPDS 34-0688)."* (p.2) · *"The σDC and Ea,DC results confirmed that the multivalent cation was successfully incorporated into the crystal structure of Li6PS5Cl."* (p.6) · *"The a0; d220, d311, d222; ε; and σDC values confirmed that the multivalent cations were successfully incorporated into the crystal structure of Li6PS5Cl."* (p.7) | *"Li2S was confirmed at both of the doping levels based on the diffraction peak at 2θ ≈ 27° assigned by Li2S (ICSD #196932)."* (p.4) · *"These findings indicated that the doping element remained at the grain boundary between the particles and/or the domain boundary among the nanocrystals, leading to reduced grain boundary resistance."* (p.5) · *"there was no direct evidence of the doping element at the grain boundary, nor of a change in grain boundary resistance"* (p.5) |
| 한쪽에만 | **Mg** (0.03) | Sr (0.031) · Mg 는 원료 · 회절 · σ 그림에 없고, 본문 한 문장에만 *"the Mg2+, Sr2+, and Ba2+ doped Li6PS5Cl was slightly higher at room temperature (Fig. 5)"* (p.4) 로 나온다 |

| 조건 | 이 논문 | 상대 논문 |
|---|---|---|
| 식 | Li₆₋ₐM₍ₐ⁄ₙ₎PS₅Cl (Li 를 빼고 Cl · S 는 그대로) | (1 − x)Li₆PS₅Cl–xMX (Li 는 그대로 · 음이온이 늘어남) |
| 금속 원료 | 모두 염화물 | Ca · Sr · Ba 는 황화물 · Zn · Al · Y 는 염화물 |
| 볼밀 · 열처리 | 550 rpm 20 h · 5 mm 공 ≈30 g · 없음 | 600 rpm 20 h · 10 mm 공 15 개 · 없음 |
| 회절기 | Bruker X8 | Rigaku Ultima IV + SPring-8 방사광 |
| 저자가 표시한 금속 든 둘째 상 | **없음** (Ca 0.1 까지) | CaS (0.25) · YCl₃ (0.111) |
| 저자가 적은 Li₂S | **없음** | 있음 (넣은 시료 · 방사광에서는 무치환에도) |
| 넣은 시료의 격자 상수 | 조성마다 (오차 없음) | 없음 (무치환 9.862(3) Å 만) |
| σ 를 낸 법 | Jonscher 상수항 | Nyquist 절편 |
| 가압 · 전극 | 330 MPa · 스테인리스 | 500 MPa · 탄소 종이 |
| 무치환 σ (25 · 50 °C) | 1.25 · 2.15 mS/cm | 1.3 · 2.6 mS/cm |
| 50 °C 최고 | Al 6.0 · Y 5.0 | Y 13 · Al ≈6 [판독] |

- **양이 겹치는 곳에서 두 논문의 표시는 어긋나지 않는다**: 이 논문의 Ca 최대 0.1 은 상대 논문이 CaS 를 표시하지 않은 0.111 보다 작고, Y 0.02 도 상대 논문의 YCl₃ 표시 (0.111) 앞이다. 갈리는 것은 **27° 의 Li₂S** (한쪽은 적고 한쪽은 안 적음) 와 **금속이 있는 곳의 해석**이다.
- 회절에서 해석이 갈린 곳은 봉우리 자리를 a₀ 로 셈했느냐로 보인다 [카드 해석]. 짝 논문은 여기에 방사광 회절과 TEM (전자 회절) 도 근거로 들었고, 이 논문에는 둘 다 없다. §5.4 대로 두 논문의 실험실 무늬는 잡음까지 겹쳐 보인다.
- 이 논문은 상대 논문을 p.1 에서 '입계의 다가 양이온 덕에 σ 가 조금 올랐다' 고 소개한다. 상대 논문의 '격자에 들어가지 않았다' 는 문장은 본문에 나오지 않는다.
- 이 카드는 어느 쪽이 맞는지 판정하지 않는다.

## 8. 치환 자리의 증거 — 저자의 말과 받치는 자료

| 저자의 말 | 받치는 자료 | 자료의 성격 |
|---|---|---|
| 불순물이 없다 (p.2) | `Fig. 1` a · b | 참조 막대 없음 · Ba · Zn · Y 의 27.1–27.2° 봉우리를 말하지 않음 (§5.2) · 라벨이 다른 무늬가 겹쳐 보임 (§5.4) |
| 격자 상수가 줄었다 (p.4) | `Table 1` a₀ | 변화 ≤0.006 Å · 오차 없음 · 그림에서 되셈하면 가를 수 없음 (§5.3) |
| 면 간격도 줄었다 (p.4) | `Table 1` d | 아홉 줄 가운데 여섯은 a₀ 를 다시 적은 것 |
| 변형이 커졌다 (p.4) | `Table 1` ε | 볼밀 · 나노 결정도 봉우리를 넓힌다. 기기 폭 보정 없음 |
| Ca 가 고르게 퍼졌다 (p.4) | `Fig. 1` c EDS (Ca 0.1 하나) | S · P · Cl 보다 훨씬 고르지 않음 [판독] · µm 배율은 결정 안과 경계를 못 가름 |
| σ_DC 와 Ea 가 '확인' 한다 (p.6) | `Fig. 3` · Table 2 | σ · Ea 의 변화는 입계에 무엇이 있어도 생길 수 있다 — 짝 논문은 같은 꼴의 변화를 입계로 읽었다 |
| Li 를 뺀 만큼 공공이 생긴다 (p.4 · p.7) | 식의 전하 셈 | 잰 것이 아님 |

점유 정련 · ⁷Li / ³¹P / ²⁷Al NMR · 전자 회절 · 나노 배율 EDS 는 **원문에 없다**. Li 자리라는 것은 식의 가정이다.

## 9. 원문 문제 (본문 ↔ 그림 ↔ 표 ↔ SI · 산술 재현)

① **회절 무늬가 서로 다른 라벨로 겹쳐 보인다** — Ca 0.005 ↔ Ca 0.03 ↔ Mg 0.03 · Ca 0.1 ↔ Al 0.02 (§5.4 · 까닭은 모름). `Table 1` 은 이들에 서로 다른 a₀ · ε 을 준다.

② **Ca 0.03 의 전기 그림 셋이 Ca 0.002 의 그림 셋과 겹쳐 보인다.** `Fig. 2` b ↔ `Fig. S1` a · `Fig. 4` b ↔ `Fig. S3` a · `Fig. 5` b ↔ `Fig. S5` a. 축을 맞춰 포개면 튀는 점까지 겹친다 (σ′ 의 차 20 °C 에서 가운데값 0.007 자릿수 · 다른 시료끼리는 0.05–0.2 자릿수) [판독]. 인쇄된 맞춤값으로 식 (5) 를 그려 어느 쪽 자료인지 보면 [카드 산술 · 10⁵ Hz · mS/cm]:

| 온도 | 그림의 σ′ | Ca 0.002 의 σ_DC · A · n 으로 | Ca 0.03 의 σ_DC · A · n 으로 |
|---|---|---|---|
| 20 °C | 1.49 | 1.54 | 2.36 |
| 50 °C | 6.0–6.2 | 6.55 | 9.33 |
| 70 °C | 11.4 | 12.0 | 17.6 |
| 110 °C | 22.6–22.7 | 24.0 | 37.1 |

 Ca 0.002 쪽이 3–7 % 안에서 맞고 Ca 0.03 쪽은 1.55–1.64 배 크다. ⇒ **그림의 값은 Ca 0.002 의 맞춤값과 맞고, Ca 0.03 의 σ_DC (Ca 시리즈의 최고값) 를 되살릴 σ′(f) 그림은 이 논문에서 찾지 못했다** [카드 해석 · 까닭은 미확인].

③ **'25 °C 에서 모두 높다'** (초록 · p.6) ↔ `Fig. 3` 의 Ca 0.05 · Ba 는 낮고 Mg 는 같다 (§6a).

④ **초록의 2.36 mS/cm 는 25 °C 에서 바로 잰 값이 아닌 것으로 보인다** — 온도 곡선 (`Fig. 2` · `Fig. 3` a · c · SI) 에는 25 °C 가 없고, `Fig. 3` b · d 의 25 °C 값은 20–110 °C 직선에서 거의 그대로 나온다 (§6b).

⑤ **τ₀ 로 '100 배 빠르다' 고 말할 수 없다** (p.7 · `txt_p7_tau_100_times_short_range`). τ₀ 는 온도를 무한히 올렸을 때의 앞자리 값이고, 실제 시간은 τ = τ₀ exp(Ea,m/k_BT) 다. Ea,m 이 함께 커져 상쇄된다. **20 °C 의 tan δ 봉우리는 무치환 ≈570 Hz · Al ≈480 Hz 로 거의 같은 자리다** [판독 `Fig. 5` a · d]. 110 °C 에서도 ≈3 ↔ ≈11 kHz 로 네 배쯤이다. '장거리 → 단거리 확산' 은 이 앞자리 값 하나에 기댄 말이다.

⑥ **봉우리가 온도에 따라 높은 주파수로 간다는 말이 Mg 에서는 50 °C 위에서 거꾸로다.** `Fig. 5` c 의 꼭대기는 ≈32 (20 °C) → ≈90 (50 · 70 °C) → ≈65 (90 °C) → ≈40 Hz (110 °C) 다 [판독]. 다섯 점으로 직선을 그으면 Ea,m 은 ≈0.03 eV 로 `Table 2` 의 0.31 이 나오지 않는다 [카드 산술]. Ca 0.002 도 20 °C 에서 꼭대기가 10 Hz 아래라 보이지 않고, Y 는 50–90 °C 에 뚜렷한 꼭대기가 없다. 표에는 값이 있고 낸 법은 적혀 있지 않다 [미확인]. Al · Ca 0.05 · Ca 0.1 은 다시 셈하면 0.34 · 0.36 · 0.38 로 대체로 맞는다 (인쇄 0.33 · 0.31 · 0.34).

⑦ **무치환의 낮은 Ea,m (0.19)** 은 70 °C 위에서 봉우리가 멈춘 탓이다: 20–70 °C 세 점만 쓰면 0.31 eV 로 넣은 시료의 인쇄값과 같다 [카드 산술 · ≈570 · 2200 · 3300 Hz]. 다만 넣은 시료도 같은 세 점으로 셈하면 함께 커진다 (Al 0.37 · Ca 0.05 0.41 · Ca 0.1 0.42 · Ba 0.41). 그래서 온도 구간을 맞춰도 넣은 쪽이 큰 것은 남고, 구간에 따라 달라지는 것은 차이의 크기다.

⑧ **저주파 봉우리의 배정**: 저자는 입계 이동으로 읽지만 (p.7) 같은 주파수에서 σ′ 가 떨어지고 ε′ 가 10⁴–10⁵ 로 커지는 것은 저자 자신이 전극 분극이라고 적은 거동이다 (p.4 · p.6). 차단 전극 셀의 이 봉우리는 전극 분극과 시료 저항의 짝일 수 있다 [카드 해석]. 전극을 바꾸거나 두께를 바꾼 대조가 없다.

⑨ **ε′ 극대와 tan δ 가 0 에 닿는 자리**가 시료 · 온도마다 ≈1–7×10⁵ Hz 에 모이고 (Ca 0.002 110 °C ≈1.1×10⁵ · 무치환 50 °C ≈7×10⁵ · Al 20 °C 만 ≈1.1×10⁶ · Mg 20 °C 는 극대 없음), 극대를 지난 ε′ 는 50–110 °C 에서 거의 한 줄로 떨어지며, 9 MHz 쪽에서 σ′ 가 갑자기 솟는다 [판독]. 물질보다 도선의 유도 성분 (배선 · 홀더) 일 수 있다 [카드 해석]. 저자는 고주파 쪽을 벌크 이동으로 읽는다.

⑩ **식과 표기**: 식 (3) 은 'a ≈ ½[…]' 로 적혀 외삽 함수를 a 와 같다고 했다 (가로축이어야 함) · 'cos θ²' 는 cos²θ · p.7 의 τ_m = τ₀ exp(**−**Ea/k_BT) 는 부호가 거꾸로다 (봉우리가 온도와 함께 빨라지려면 +) · p.5 의 'Table 1 lists the values of A and n' 은 `Table S1` 이 맞다 · Ea 는 '28–31 kJ/mol' 이라 했으나 `Table 2` 에는 26 · 27 도 있다 · kJ/mol → eV 를 100 으로 나눔 · 면 지수 [420] · [600] (§5.2) · Li₅.₉₆Ca₀.₀₀₂ (§3).

⑪ **초록 · 결론의 금속 목록에서 Ca 가 빠졌다.** 양을 바꿔 본 유일한 시리즈가 Ca 인데 결론에는 최적 양 (0.03) 에 대한 말도 없다.

⑫ **p.1 *"this value exceeded the reported ionic conductivity of argyrodite SEs prepared without heat treatment"*** 는 25 °C 에 한한 말이다. 자기 ref 14 는 열처리 없이 50 °C 에서 13 mS/cm 를 적었고 이 논문의 50 °C 최고는 6.0 이다.

⑬ **조성마다 자료가 빠진 칸** (§3 의 작은 표): Ca 0.005 는 전기 쪽이 σ_DC 뿐이고 σ′ · ε′ · tan δ 원자료가 없다 · Ca 0.05 는 격자 상수가 없다 · Ca 0.1 은 σ_DC 가 없다. 이유는 적혀 있지 않다.

## 10. 고른 의도 대조

의도 = **'Li6PS5Cl 에 그 금속을 넣을 때, 논문이 회절로 보인 것 가운데 어디까지가 단상이고 어디서 둘째 상이 나오나'.**

(가) = 회절을 보였고 저자가 둘째 상을 표시하지 않은 가장 큰 x · (나) = 저자가 둘째 상을 표시한 가장 작은 x. x 는 화학식 단위당 금속 수.

| 금속 | (가) | (나) | 회절을 보인 x 전부 | 위치 · 단서 |
|---|---|---|---|---|
| **Ca** | **0.1** | **없음** | 0.005 · 0.03 · 0.05 · 0.1 (0.002 는 회절 없음) | `Fig. 1` a · p.2 · 0.005 · 0.03 · 0.1 무늬는 §5.4 단서 |
| **Mg** | **0.03** | 없음 | 0.03 하나 | `Fig. 1` b · §5.4 단서 |
| **Ba** | **0.03** | 없음 | 0.03 하나 | `Fig. 1` b · 27.2° 봉우리 [판독] |
| **Zn** | **0.03** | 없음 | 0.03 하나 | `Fig. 1` b · 27.1° 봉우리 [판독] |
| **Al** | **0.02** | 없음 | 0.02 하나 | `Fig. 1` b · §5.4 단서 |
| **Y** | **0.02** | 없음 | 0.02 하나 | `Fig. 1` b · 27.15° 봉우리 [판독] |

- 본문 문장과 그림 표시가 갈리지 않는다 (둘 다 '없음'). 기준 = 저자의 문장과 표시.
- **둘째 상이 처음 나오는 x 를 이 논문은 주지 않는다.** 모든 금속에서 경계의 한쪽만 있다.
- 짝 논문과 이으면 (저자 표시 기준 · 열처리 없는 볼밀) Ca 는 0.111 까지 표시 없음 ↔ 0.25 CaS, Y 는 0.020 까지 표시 없음 ↔ 0.111 YCl₃ 다. 단 두 논문의 무늬가 겹쳐 보여 자료 수는 하나로 센다.
- '표시 없음' 은 저자가 그림과 글에 적지 않았다는 뜻이다. 이 카드의 판독 (27.1–27.2° 봉우리) 은 저자 표시가 아니므로 (가) · (나) 에 넣지 않았다.
- 구운 시료 (`adeli2021_…` 550 °C) 의 값과 한 줄에 놓지 않는다.

## 11. Figure set

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | (a) 무치환 · Ca 0.005 · 0.03 · 0.05 · 0.1 (b) 무치환 · Ba · Zn · Y · Al · Mg 의 XRD (Cu Kα · 10–60°) (c) Ca 0.1 의 SEM + S · Ca · P · Cl EDS | ★ 저자 표시 = argyrodite 뿐. §5.2 · §5.4 단서와 함께만 쓴다 |
| 2 | 무치환 · Ca 0.03 · Mg · Al 의 σ′(f) · 20–110 °C · (a) 에 식 (5) 의 뜻 | σ_DC 와 평평한 구간의 차이 (§6c) · (b) 는 `Fig. S1` a 와 겹쳐 보임 |
| 3 | (a) Ca 시리즈 (c) 금속별 σ_DC 의 Arrhenius 점 (b · d) 25 · 50 °C 값 | ★ σ 표의 원자료 · 25 °C 는 맞춤값으로 보임 |
| 4 | 무치환 · Ca 0.03 · Mg · Al 의 ε′(f) | Mg 20 °C 만 극대 없음 · (b) 는 `Fig. S3` a 와 겹쳐 보임 |
| 5 | 무치환 · Ca 0.03 · Mg · Al 의 tan δ(f) | ★ τ₀ 주장을 다시 보는 그림 (§9 ⑤ ⑥) · (b) 는 `Fig. S5` a 와 겹쳐 보임 |
| S1 | Ca 0.002 · 0.05 · 0.1 의 σ′(f) | Ca 0.1 의 σ 를 되살리는 자료 |
| S2 | Ba · Zn · Y 의 σ′(f) | 50 °C 위에서 Zn · Y 의 평평한 값이 Al 보다 높음 |
| S3 | Ca 0.002 · 0.05 · 0.1 의 ε′(f) | (a) 가 `Fig. 4` b 와 같은지 견주는 그림 |
| S4 | Ba · Zn · Y 의 ε′(f) | 세 시료의 극대 자리가 비슷함 (≈2–6×10⁵ Hz · §9 ⑨) |
| S5 | Ca 0.002 · 0.05 · 0.1 의 tan δ(f) | Ea,m 재셈 |
| S6 | Ba · Zn · Y 의 tan δ(f) | Zn · Y 는 고온에서 봉우리가 뭉개짐 |
| Table 1 | a₀ · d₂₂₀ · d₃₁₁ · d₂₂₂ · ε (아홉 조성) | ★ '들어갔다' 의 근거 · 오차 없음 |
| Table 2 | Ea,DC · Ea,m · τ₀,m (열 조성) | eV 칸은 100 으로 나눈 값 |
| Table S1 | A · n (열 조성 × 다섯 온도) | 맞춤 재현 (§6c · §9 ②) |

번호 붙은 식은 `eq_1`–`eq_6`, 근거 문단은 `txt_*` 19 장이다. 위에서 이름을 부르지 않은 것: `txt_p1_abstract_incorporated` (초록) · `txt_p3_a0_9p8401` (무치환 a₀) · `txt_p4_strain_eds` · `txt_p4_eds_incorporated` (p.4 의 변형 · EDS 문장) · `txt_p4_isotherm_regions` (σ′ 세 구간) · `txt_p5_A_10_to_100_times` · `txt_p6_Ea_sigma_all_higher` · `txt_p6_permittivity_mg` · `txt_p7_tan_delta_two_peaks` · `txt_p7_trap_near_multivalent` · `txt_p7_conclusion`.

### 그림마다 덧붙임
- **Fig. 2**: 저주파에서 σ′ 가 떨어지는 구간 = 전극 분극, 10⁴–10⁶ Hz 의 평평한 구간, 5 MHz 위의 급등. 원문이 '고주파 거듭제곱 구간' 이라 부른 것은 따로 보이지 않는다 [판독].
- **Fig. 3 b**: Ca 0.03 에서 꼭대기. 50 °C 에서 2.15 → 2.5 → 4.0 → 5.0 → 2.5 mS/cm 다 [판독]. Ca 0.1 이 빠져 있어 그 뒤를 볼 수 없다.
- **Fig. 5 d (Al)**: 꼭대기가 ≈480 Hz → ≈1.8 → ≈4 → ≈7 → ≈11 kHz 로 고르게 움직인다 [판독]. 저자의 해석에 가장 잘 맞는 시료다.
- **Fig. S4 (Ba · Zn · Y)**: ε′ 의 극대가 모두 ≈2–6×10⁵ Hz 에 있고 그 위에서는 다섯 온도의 점이 한 줄로 모인다 [판독]. 온도에 안 변하는 이 부분은 시료의 이온 이동으로 보기 어렵다 [카드 해석].
- **Table S1**: 넣은 시료의 n 은 대개 0.03–0.12 로 무치환 (0.14–0.24) 보다 작다. Al 만 0.14–0.39 로 크다.

## 12. 저자의 기전

1. 다가 양이온이 Li⁺ 를 바꾸며 공공을 만들고, 공공이 새 도약 자리가 된다 (p.7).
2. 다가 양이온은 Li⁺ 를 밀어내고 (p.7), 그 곁의 Li⁺ 는 갇혀 장벽이 높아진다 → Ea 가 커진다 (`txt_p7_trap_near_multivalent`).
3. 그럼에도 τ₀ 가 100 배 짧아져 σ 가 오른다 — '입계에서의 움직임이 장거리에서 단거리로 바뀐다'.
4. 받치는 문헌: Li₅.₄Al₀.₂PS₅Br 에서도 Ea 가 커졌다 (ref 12 · 단 `zhang2020_…` §3c 는 그 논문의 대조군 Ea 가 표 0.200 ↔ 그림 0.282 eV 로 어긋나 방향을 정하지 못한다고 적음) · CaI₂ + LiI 를 넣은 Li₇P₃S₁₁ 에서 같은 변화를 봤다 (ref 22 · 같은 연구실) [본문 · 2 차 인용].
5. 카드의 물음 [카드 해석]: 결정 구조에 들어갔다면서 σ 를 정하는 과정은 **입계** 이동이라고 적었다 (p.7 *"the ion migration at the grain boundary was a critical process"*). 결정 안의 공공이 입계 이동을 왜 바꾸는지는 말하지 않는다. 무치환의 Ea 0.16 eV 는 구운 Li₆PS₅Cl 의 0.34 (`adeli2021_…` 카드) 의 절반이라, 이상한 쪽은 넣은 시료가 아니라 무치환일 수 있다.

## 13. 우리 연구에 쓸 점

> 두 쪽을 따로 적는다. 우리 값은 싣지 않는다 (자리 이름만: `db/doping/site_preference_initial.json` · `litdb/our_dft_baseline.md`).

**DFT 쪽 — HTCS 도펀트 자료로 주는 것**
- 열처리 없는 볼밀에서 저자가 둘째 상을 표시하지 않은 x: Ca 0.1 · Mg · Ba · Zn 0.03 · Al · Y 0.02. **Mg 의 회절은 두 논문 가운데 이 논문에만 있지만** (짝 논문은 본문 한 문장에서 이름만 나옴), 그 무늬가 Ca 의 것과 겹쳐 보인다 (§5.4).
- 식 Li₆₋ₐM₍ₐ⁄ₙ₎PS₅Cl 은 Li 공공으로 전하를 맞추는 셀과 셈이 같다.

**DFT 쪽 — 못 주는 것**
- 둘째 상이 나오는 x · 도펀트의 자리 · 점유 · 오차 있는 격자 상수 · 벌크 σ. 0.02–0.03 은 단위포 (화학식 4 개) 에 0.08–0.12 개라 작은 셀의 도펀트 하나보다 훨씬 묽다 [카드 산술].
- `Table 1` 의 a₀ 변화를 계산 격자와 견주는 기준으로 쓰지 않는 편이 안전하다 (오차 없음 · 무늬 겹침).

**해 볼 수 있는 것**
- 라벨을 넣기 전에 저자에게 `Fig. 1` 원자료와 Ca 0.03 의 임피던스 원자료를 묻는 것.
- 도펀트 표에 '열처리 없음 / 있음' 과 'σ 정의 (절편 / Jonscher 상수항)' 칸을 두는 것.

**DEM 쪽**
- 330 MPa · ≈160 mg · 지름 10 mm · 두께 1.2–1.4 mm 로 셈한 겉보기 밀도 1.46–1.70 g/cm³ [카드 산술]. '≈' 값이고 펠릿별 자료가 아니라 기공 기준으로 쓰지 않는다. 압력별 기공 · 탄성 · 항복 값은 **원문에 없음**.
- 전극 분극이 입계처럼 읽힐 수 있다는 점은 실험 σ 를 접촉망 계산과 견줄 때의 주의로 쓸 수 있다.

## 14. 인용 가능 문장 (조건 포함)

- "Toan et al. prepared Li₆₋ₐM₍ₐ⁄ₙ₎PS₅Cl (M = Ca, Mg, Ba, Zn, Al, Y; ≤ 0.1 M per formula unit) by planetary milling without heat treatment and reported no impurity phase in laboratory XRD; from a lattice-constant decrease of about 0.005 Å (no uncertainty given) they inferred incorporation into the crystal structure." — p.2 · p.4 · `Table 1`.
- "The highest σ_DC, obtained as the constant term of a Jonscher fit, was reported for Li₅.₉₄Al₀.₀₂PS₅Cl (6.00 vs 2.15 mS cm⁻¹ for undoped at 50 °C; 330 MPa cold-pressed pellet)." — p.6 · `Fig. 3` d.
- "The same group had earlier interpreted similarly milled samples as having the cations at grain boundaries." — 이 논문 p.1 (ref 14) · `hikima2020_…` p.5. ('같은 저자가 걸친' 이 더 정확하다.)

## 15. 쓰면 안 되는 인용

- ⛔ "볼밀만으로 Ca 가 0.1 까지 격자에 들어감이 **증명**됐다 (Toan 2024)" — 저자의 해석이고 점유 정련 · NMR 이 없다.
- ⛔ 이 논문과 `hikima2020_…` 를 **독립된 두 회절**로 세기 (§5.4).
- ⛔ "Mg²⁺ 도핑 Li₆PS₅Cl 의 회절은 깨끗하다" 를 단독 근거로 — 무늬가 Ca 시료와 겹쳐 보인다.
- ⛔ "25 °C 에서 모든 도펀트가 σ 를 올린다" — `Fig. 3` 과 어긋난다.
- ⛔ "상온에서 2.36 mS/cm 를 쟀다" — 온도 곡선에 실린 온도는 20 · 50 · 70 · 90 · 110 °C 이고, `Fig. 3` d 의 25 °C 막대 2.36 은 맞춤 직선 값으로 보인다.
- ⛔ "도핑으로 Li 이동이 100 배 빨라졌다" — 앞자리 값 τ₀ 의 비다.
- ⛔ `Fig. 2` b · `Fig. 4` b · `Fig. 5` b 를 Ca 0.03 의 자료로 쓰기 (§9 ②).
- ⛔ σ_DC 를 다른 논문의 Nyquist σ 와 그대로 견주기 (§6c).

## 16. Q&A

**Q1. 둘째 상은 어디서 처음 나오나?** — 이 논문에는 없다. 저자가 표시한 둘째 상이 하나도 없어 (나) 는 비어 있다. 표시하지 않은 가장 큰 x 는 Ca 0.1 · Mg · Ba · Zn 0.03 · Al · Y 0.02 다.

**Q2. 그러면 그림에 정말 아무것도 없나?** — Ba · Zn · Y 의 27.1–27.2° 에 작은 봉우리가 있다 [판독]. 짝 논문은 같은 자리를 Li₂S 라고 적었다. 이 카드는 자리만 적는다.

**Q3. 왜 짝 논문과 결론이 반대인가?** — 짝 논문은 봉우리가 눈에 띄게 움직이지 않은 것 (방사광 · TEM 포함) 을, 이 논문은 a₀ 가 0.005 Å 준 것을 근거로 삼았다. 둘 다 정련이나 NMR 이 없고, 두 논문의 실험실 무늬는 겹쳐 보인다.

**Q4. a₀ 9.8401 → 9.8346 Å 는 믿을 만한가?** — 오차가 적혀 있지 않다. 그림에서 되셈하면 무치환 값은 그대로 나오지만 맞춤 오차가 ±0.005 Å 라 그 차이를 가를 수 없다. 원자료가 있어야 답할 수 있다.

**Q5. Ca 0.002 의 Li 는 5.96 인가 5.996 인가?** — 전하로는 5.996 이 맞다. 본문 · 표 · SI 는 5.96, `Fig. 3` 은 5.996 이다. 금속 수 0.002 는 같다.

**Q6. 어느 금속이 σ 에 가장 좋은가?** — σ_DC 로는 Al 0.02. 평평한 구간의 σ′ 로 보면 50 °C 위에서 Zn · Y 가 Al 보다 높다 [판독]. 펠릿 하나씩이고 오차가 없어 순서를 정하기 어렵다.

**Q7. Ca 0.03 이 최적이라는 말은?** — `Fig. 3` b 는 그렇게 보이지만, 그 시료의 이름으로 실린 전기 그림 셋이 Ca 0.002 의 것과 겹쳐 보인다. 원자료를 확인하기 전에는 쓰지 않는다.

**Q8. 염화물을 넣었으니 Cl 이 늘지 않나?** — 식대로 달았다면 LiCl 을 그만큼 줄여 Cl 은 1 이다. 원문은 단 양을 적지 않아 확인할 수 없다.

## 17. 용어 풀이

- **aliovalent 치환**: 전하가 다른 이온으로 바꾸는 것. 식 Li₆₋ₐM₍ₐ⁄ₙ₎PS₅Cl 에서는 Mⁿ⁺ 하나가 Li⁺ n 개를 대신한다.
- **Nelson–Riley 외삽**: 봉우리마다 셈한 a 를 ½(cos²θ/sin θ + cos²θ/θ) 에 대해 그려 0 으로 이어, 시료 높이 · 흡수 때문에 생긴 어긋남을 걷어낸 a₀ 를 얻는 법.
- **Williamson–Hall**: 봉우리 폭을 각도에 따라 나눠 결정 크기 (절편) 와 격자 변형 ε (기울기) 를 가르는 법.
- **σ′(f) isotherm**: 온도를 고정하고 주파수에 따라 그린 전도도. 가운데 평평한 값이 보통의 이온 전도도다.
- **Jonscher 거듭제곱**: σ = σ_DC + Aωⁿ. n 이 0.5–1 이면 둘째 항이 주파수와 함께 뚜렷이 크고, 0 에 가까우면 상수와 구별되지 않는다.
- **tan δ (손실 계수)**: ε″/ε′. 봉우리 자리의 주파수가 어떤 완화의 속도를 뜻한다.
- **전극 분극**: 차단 전극 앞에 이온이 쌓여 저주파에서 σ′ 가 떨어지고 ε′ 가 커지는 현상.
- **앞자리 값 τ₀**: Arrhenius 식의 앞 계수. 실제 시간은 여기에 exp(Ea/k_BT) 를 곱한 것이다.
- **잡음 상관**: 두 무늬에서 봉우리와 느린 바탕을 뺀 흔들림이 닮은 정도. 같은 자료면 1 에 가깝고 따로 잰 자료면 0 에 가깝다.

## 18. 볼 참고문헌 (원문 서지 그대로)

- 11 P. Adeli, J. D. Bazak, A. Huq, G. R. Goward and L. F. Nazar, Influence of Aliovalent Cation Substitution and Mechanical Compression on Li-Ion Conductivity and Diffusivity in Argyrodite Solid Electrolytes, *Chem. Mater.*, 2020, 33, 146–157. (카드 있음)
- 12 Z. Zhang, J. Zhang, H. Jia, L. Peng, T. An and J. Xie, Enhancing ionic conductivity of solid electrolyte by lithium substitution in halogenated Li-argyrodite, *J. Power Sources*, 2020, 450, 227601. (카드 있음)
- 14 K. Hikima, N. H. Huy Phuc, H. Tsukasaki, S. Mori, H. Muto and A. Matsuda, High ionic conductivity of multivalent cation doped Li6PS5Cl solid electrolytes synthesized by mechanical milling, *RSC Adv.*, 2020, 10, 22304–22310. (짝 카드)
- 16 S. Boulineau, M. Courty, J.-M. Tarascon and V. Viallet, Mechanochemical synthesis of Li-argyrodite Li6PS5X (X=Cl, Br, I) as sulfur-based solid electrolytes for all solid state batteries application, *Solid State Ionics*, 2012, 221, 1–5. (카드 없음 · 무치환 a₀ 9.8397(4) 의 출처)
- 22 T. A. Tu, T. V. Toan, L. T. Anh, L. V. Thang and N. H. H. Phuc, Synergic effect of CaI2 and LiI on ionic conductivity of solution-based synthesized Li7P3S11 solid electrolyte, *RSC Adv.*, 2024, 14, 5764–5770. (카드 없음 · 같은 tan δ 해석의 앞 논문)

## 19. [미확인] 목록

- 원료를 실제로 단 양 — LiCl 을 금속 염화물만큼 줄였는지 (p.2)
- `Fig. 1` 의 Ca 0.005 · Ca 0.03 · Mg 0.03 과 Ca 0.1 · Al 0.02 무늬가 겹쳐 보이는 까닭 · 어느 라벨이 맞는지 · 짝 논문의 무늬와 겹쳐 보이는 까닭
- `Fig. 2` b · 4b · 5b 가 Ca 0.002 의 것과 겹쳐 보이는 까닭 · Ca 0.03 의 원자료
- a₀ · d · ε 의 오차 · 외삽에 쓴 봉우리와 지수 · 기기 폭 보정
- Ca 0.03 · Ca 0.1 · Al 0.02 의 a₀ 와 d 가 서로 안 맞는 까닭 (`Table 1`)
- Ba · Zn · Y 의 27.1–27.2° 봉우리의 정체
- Jonscher 맞춤 구간 · 25 °C 값을 낸 법 (맞춤 직선으로 보임)
- `Table 2` 의 Ca 0.05 ↔ 0.1 Ea,DC 가 바뀌었는지
- Mg · Ca 0.002 · Y 의 Ea,m 을 낸 법
- 상대 밀도 · 측정 중 압력 · 펠릿 수 · σ 의 오차
- 110 °C 까지 데운 뒤 시료의 회절
