---
title: "Krauskopf, Mogwitz, Rosenbach, Zeier, Janek 2019 — Diffusion Limitation of Lithium Metal and Li-Mg Alloy Anodes on LLZO Type Solid Electrolytes as a Function of Temperature and Pressure (Adv. Energy Mater. 9, 1902568)"
source_url: https://jlupub.ub.uni-giessen.de/server/api/core/bitstreams/fbbbd4bf-3b9c-4a00-9908-611147d9953a/content
source_url_note: "대학 저장소 공개 PDF 의 글자를 읽기 도구로 봤다 (1-8 · 10 · 11쪽). 9 · 12 · 13쪽 · 보충 자료 · 그림은 못 봤다. PDF 파일은 보관하지 않는다. 이중층 용량과 접촉 면적의 관계를 찾다가 읽음 (2026-12-27)."
source_doi: 10.1002/aenm.201902568
source_license: "CC BY-NC-ND"
ingested: 2026-12-27
sha256: 4a96bba6e0bfc89bbcbfc821ede41c4928016519c1f2f4c621192ae1e40a08f7
---

# 수집 목적

**이중층 용량이 실제 접촉 면적을 따라가는가 (합성 truth 요구 R5)** 를 찾다가 읽었다 — 고체 전해질 계면에서 '용량이 준 만큼 접촉이 줄었다' 를 전자현미경과 견준 드문 논문이다. 위키는 지금까지 이 논문을 인용 목록으로만 알고 있었다.

- 서지: Thorben Krauskopf, Boris Mogwitz, Carolin Rosenbach, Wolfgang G. Zeier, Jürgen Janek — "Diffusion Limitation of Lithium Metal and Li–Mg Alloy Anodes on LLZO Type Solid Electrolytes as a Function of Temperature and Pressure", *Adv. Energy Mater.* **2019**, 9, 1902568 (13쪽 · CC BY-NC-ND).
- 읽은 범위: 대학 저장소의 공개 PDF 1–8 · 10 · 11쪽 글자. **못 본 것**: 9쪽 (확산 모형 풀이) · 12–13쪽 (참고문헌) · 보충 자료 (절대 용량 값과 추가 전자현미경은 여기에 있다) · **그림 전부** (캡션만 읽었다).

> 표기: `[인쇄]` 지면의 글자 그대로 · `[재현]` 지면의 수로 다시 계산한 값 · `[해석]` 이 위키의 해석. 표시 없는 문장은 원문이 말한 것이다.
> 여기서 **용량**은 정전 용량 (capacitance) 이다. 전지의 용량 (capacity) 은 '충방전 용량' 이라 적는다.

# 한 줄

Li 또는 Li–Mg 합금을 LLZO 위에서 벗겨 내며 계면 용량을 따라간다. 완전히 고갈됐을 때 용량은 Li 에서 처음의 **2 %**, 합금에서 **40 %** 로 남고, `[인쇄]` "The contact area of 40% estimated from the interface capacitance agrees well with the remaining contact estimated from the scanning electron microscope (SEM) analysis." (4쪽). **현미경에서 얻은 면적의 수는 본문에 인쇄돼 있지 않다.**

# 원문에 없어서 확인이 필요한 것

| # | 없는 것 | 왜 걸리나 |
|---|---|---|
| G1 | 현미경으로 잰 접촉 면적의 **숫자** · 문턱 · 시야 수 | '잘 맞는다' 는 저자의 문장뿐이다. 우리가 비율로 확인할 수 없다 |
| G2 | 용량의 **절대값** (본문에는 처음 값으로 나눈 것만 · 절대값은 보충 그림 S4 · S7) | 1 cm² 당 몇 µF 인지 모른다 → 이중층인지 다른 것인지 본문으로는 못 정한다 |
| G3 | CPE 를 용량으로 바꾼 식 | 읽은 쪽에는 없다 |
| G4 | 현미경은 **떼어 낸 뒤** 의 전극 면이다 | 떼는 동안 모양이 바뀔 수 있다 — 합금은 잘 안 떨어졌다고 적는다 |
| G5 | 용량 측정의 반복 수 | 계면 저항 초기값의 표준편차 (± 0.05 kΩ cm²) 만 있다 |

# 방법

| 항목 | 값 (`[인쇄]`) |
|---|---|
| 전해질 | Li₆.₂₅Al₀.₂₅La₃Zr₂O₁₂ 소결체 · 지름 8.3 mm · 상대 밀도 95 ± 1 % · (4.6 ± 0.4) × 10⁻⁴ S cm⁻¹ |
| 작업극 | 100 µm 두께 Li · Li₀.₉₅Mg₀.₀₅ · Li₀.₉Mg₀.₁. 상대극 Li 는 400 MPa 로 눌러 저항을 0 에 가깝게 |
| 일부러 나쁜 첫 접촉 | 작업극은 약하게 눌러 (Li 약 15 MPa · 합금 약 20 MPa) 첫 계면 저항을 약 0.27 kΩ cm² 로 맞춤 — `[인쇄]` 완전한 접촉이면 변화가 "would be invisible at the beginning of the measurement" |
| 임피던스 | 전류를 흘리면서 (50 · 100 · 200 µA cm⁻²) 7 MHz–1 Hz · 교류는 직류의 10 % · 한 번에 약 30 초 |
| 맞춤 | 입계 CPE 의 α 를 약 0.9 로 고정. Kramers–Kronig 에 어긋나는 저주파는 일부 버림. 스펙트럼 3만 개 이상 |
| 현미경 | 완전히 고갈시킨 뒤 전극을 떼어 LLZO 를 보던 면을 촬영 |

# 결과 — 용량과 접촉

| 전극 (100 µA cm⁻² · 외부 압력 없음) | 고갈 때 남은 용량 | 현미경 |
|---|---:|---|
| Li | 처음의 **2 %** | `[인쇄]` "large pores (in the μm scale) have formed on the lithium metal electrode and only a small area of the lithium metal was in contact with the solid electrolyte after stripping. This is in good agreement with the interface capacitance that suggests a contact loss of 98% compared to the initial contact area." (3쪽) |
| Li₀.₉Mg₀.₁ | 처음의 **40 %** | 큰 구멍은 없고 `[인쇄]` "the full alloy area seems to have still been in contact with the garnet even after full delithiation. Nevertheless, on the sub-micrometer scale, pores can be found" (3–4쪽) |
| Li₀.₉₅Mg₀.₀₅ | 둘의 중간 | 구멍이 있으나 Li 만큼 뚜렷하지 않음 (6쪽) |

- 용량은 Li 에서 흘린 전하에 따라 곧게 줄고, 합금에서는 끝에서만 준다 (3쪽).
- **저항과 용량이 따로 움직인다**: 전류를 끊고 쉬게 하면 합금의 계면 저항은 줄지만 `[인쇄]` "the interface capacitance remains almost constant" (5쪽). 저자는 합금의 저항 증가가 접촉 손실만이 아니라 **주로** 계면의 Li 농도 감소 때문이라고 본다. Li 전극은 쉬어도 저항이 높은 그대로다 — 외부 압력이 없으면 모양 변화가 되돌아오지 않는다고 적는다.
- 외부 압력 (0 · 3.8 · 7.5 · 15 MPa · 200 µA cm⁻²): Li 의 용량은 압력이 있으면 훨씬 천천히 줄어 일정한 값에 이른다. 15 MPa 에서 조금 느는 것은 전극 지름이 눌려 커진 탓으로 돌린다 (7쪽). 합금의 고갈 시간은 압력에 크게 영향받지 않는다 (8쪽).
- 계면 저항의 활성화 에너지는 0.37 eV 이고 두 전극이 같다. `[인쇄]` "This is because the activation energy is mainly determined by migration in the solid electrolyte in the constriction zone." (6쪽)

# 우리 물음과의 관계

- `[해석]` 등급: **직접 — Li (합금)|고체 전해질**. 면적은 현미경, 용량은 임피던스, 수준은 셋 (처음 · 40 % · 2 %) 이다. 약한 점은 면적의 수가 인쇄되지 않은 것 (G1), 떼어 낸 뒤의 모습이라는 것 (G4), 견준 점이 둘 (2.5 배 · 50 배 변화) 뿐이라는 것이다 — 면적의 수가 없으므로 지수를 계산할 수 없다.
- `[해석]` 이 '계면 용량' 이 **전하 이동의 이중층**인지는 열려 있다. 저자들 스스로 저항을 '좁아진 전류 길 (constriction)' 로 읽고, 공저자가 겹치는 뒤 논문 (Eckhardt 등 2023, 10.1002/admi.202202354 — 일부만 읽음) 은 Li|LLZO 의 계면 신호를 전류 수축이 지배한다고 결론 짓는다. 그 경우의 용량은 벌어진 틈의 기하에 달린 값이다.
- `[해석]` 우리에게 쓸모 있는 것은 **저항과 용량이 다른 것을 본다** 는 관찰이다 — 농도가 돌아오면 저항은 돌아오고 용량은 안 돌아왔다. '용량은 접촉, 저항은 접촉 × 반응' 이라는 우리 두 채널 읽기와 같은 방향이지만 양극 활물질이 아니다.
