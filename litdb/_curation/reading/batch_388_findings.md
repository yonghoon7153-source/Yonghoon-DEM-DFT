# 배치 388 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-304)

카드 = `lundkvist2024_dem_elastic_plastic_viscoelastic_liion_electrode_layer_relaxation` (원문 = 본문 PDF 13 쪽 · Fig. 1–9 · Table 1 · 식 1–16 · 보충 자료, 부록, 영상을 부르지 않음 · 크롭 46 = 그림 9 + 표 1 + 식 16 + 근거 문단 20 · 판독 원자료 `digitized.csv` 560 행).
서지 (k · l 인용용) = Lundkvist A., Larsson P.-L., Iyer A.H.S., Olsson E., *Discrete element modelling of the elastic-plastic and viscoelastic properties of a lithium-ion battery electrode layer*, Powder Technol. 443 (2024) 119873, DOI 10.1016/j.powtec.2024.119873.
⚠ 재료 = **NMC622 + PVDF/카본블랙 (액체 전해질 LIB 양극)** · 고체전해질 없음.  압력 · 되돌아옴 · 강성 · 접촉 수는 모두 그림 판독이다.  쪽 = 인쇄 쪽 (PDF 쪽과 같다).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (황화물 없음 · 기공 값도 없음).

## b — 탈압 되돌아옴
- [b] lundkvist2024_dem_elastic_plastic_viscoelastic_liion_electrode_layer_relaxation | 105 µm 까지 누른 뒤 놓아 압력이 봉우리의 1 % 가 되는 높이 기준 (뺀 뒤 − 105)/105 = 8.7 (기준 · 봉우리 145 MPa) · 10.8 (재료 1 · 197) · ≈11 % (재료 2 · 257 · 선이 가려져 어림) · 5 % 기준이면 6.6 · 8.6 · ≈8.8 % | Fig. 5a (카드 §4-B) | [판독 ±0.3 %p] · [카드 산술] | 계산값 · 원문은 크기를 글로 말하지 않고 실험과 견주지 않음 · 봉우리 압력이 서로 다름 · 바인더에 소성 없음
- [b] 같은 카드 | 돌려받은 일 ÷ 누른 일 = 0.63 · 0.78 · 0.77 | Fig. 5a (카드 §4-B) | [판독] · [카드 산술] | 누른 일에서 120 µm 위의 몫이 빠짐
- [b] 같은 카드 | 판을 치운 뒤 활물질 접촉 2167 · 3076 · 2964 개 (입자 5000 개) | Fig. 6 (카드 §4-D) | [판독 ±15] | 누른 채의 접촉 수는 없음

## c — 항복 · 경도 · 크리프
- [c] lundkvist2024_dem_elastic_plastic_viscoelastic_liion_electrode_layer_relaxation | NMC622 이차입자 단면 E 47 ± 3.6 · H 7.2 ± 0.75 GPa (Berkovich · 200–300 nm · 20 nm/s · 10 초 유지 · 50 nm/s 제하 · ν 0.25 가정) | p.3–4 (카드 §3-1 · §5-1) | [본문] | 횟수와 ± 의 뜻 없음 · 하중 없음 (깊이와 H 로 되짚으면 ≈3–16 mN [카드 산술]) · `xu2017_nmc532_…` 은 1 mN 에서 E 142.5 · H 8.6 GPa 이고 3–12 mN 에서 E 가 121 → 81 GPa 로 내려감 (2 mN 위는 압입 균열이 함께 있음) → E 는 하중과 깊이를 함께 옮긴다 (카드 §14-4)
- [c] 같은 카드 | 경도 → 항복 H = 3σ_Y → 2.4 GPa.  자신의 식 (9) 를 같은 넓이의 원뿔에 대면 H̄ ≈2.1 이고 되풀면 ≈4.1 GPa (E · H 의 ± 안에서 3.3–5.3) | p.4 (카드 §14-3) | [본문] · [카드 산술] | 구 압입 곡선을 뾰족한 압입에 댄 셈 · 저자는 탄성의 영향이 조금 있을 수 있어도 식 (5) 가 정확하다고 적음
- [c] 같은 카드 | 바인더 이완 상수: PVDF 필름 0.052 (1700 초) · 0.11 (38000 초) · 전극 층에서 옮긴 0.2 (200 초) · 0.2 (6000 초) | p.8 (카드 §5-5) | [본문] | SE 의 크리프가 아님

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음 (무른 입자가 없음).  층 이완이 바인더 이완의 0.55–0.67 배라는 되짚기 (첫 하락을 떼고 · 처음 응력을 뺀 정규화 · 카드 §4-E · [카드 산술]) 는 바인더의 변형에너지 몫의 어림이지 힘의 몫이 아니고 활물질 ↔ SE 의 몫이 아니다.

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] lundkvist2024_dem_elastic_plastic_viscoelastic_liion_electrode_layer_relaxation | 탄성 (Λ ≤ 3) · 넘어가는 구간 (3–160) · 완전 소성 (≥ 160) 을 한 곡선으로 잇는 접촉식 · 층 자료에 맞춘 값 0 (E · ν · σ_Y 만) · Λ = E a/[(1 − ν²)σ_Y R] | 식 8–13 · p.4–5 (카드 §5-2) | [본문] | 유한요소 (Brinell) 로 만든 곡선 · 네 상수는 [45] 로 미룸 · 접촉끼리 독립
- [e] 같은 카드 | 이 물성의 NMC 접촉은 a/R 1 이어도 Λ 23 · 47 이라 완전 소성에 닿지 않는다 | 식 8 · 9 (카드 §4-C) | [카드 산술] | 실제 a/R 의 분포는 적혀 있지 않음
- [e] 같은 카드 | 접촉식을 바꾸면 같은 높이의 압력이 1.36 · 1.77 배, 면내 강성이 0.8–1.5 배 | Fig. 5 (카드 §4-A · D) | [판독] · [카드 산술] | 기준 ↔ 재료 1 은 영률도 다름

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
말 없음 (3D 계산).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음 (전고체 아님 · 기공 없음).

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] lundkvist2024_dem_elastic_plastic_viscoelastic_liion_electrode_layer_relaxation | 바인더에 소성을 넣지 않았다 (*"including viscoelasticity, and disregarding plasticity, in the binder domain"*) | p.6 (카드 §5-3) | [본문] | 되돌아옴에 주는 영향은 말하지 않음
- [j] 같은 카드 | 이완 상수가 바인더가 아니라 층 전체의 측정에서 왔다고 저자가 밝힘 | p.8 (카드 §14-1) | [본문] | —
- [j] 같은 카드 | 입자 부풀음과 깨짐은 앞으로 다룰 수 있는 것으로만 든다 | p.3 (카드 §10-2) | [본문] | —

## k — DEM 의 한계 (서지: Lundkvist 외, Powder Technol. 443, 119873 (2024))
- [k] lundkvist2024_dem_elastic_plastic_viscoelastic_liion_electrode_layer_relaxation (Lundkvist · Larsson · Iyer · Olsson 2024, Powder Technol. 443, 119873) | 단단한 구 · 점접촉 · 접촉 독립의 한계는 말 없음.  바인더 접촉의 한계만 적는다: *"The contact model for the binder also only obtains linear viscoelastic properties, something which perhaps will not capture the true behaviour of the porous CBD, which itself might be pressure sensitive."* | p.9 (카드 §11) | [본문] | —

## l — 소성변형이 왜 어려운가 (서지: 같은 논문)
- [l] lundkvist2024_dem_elastic_plastic_viscoelastic_liion_electrode_layer_relaxation (Lundkvist · Larsson · Iyer · Olsson 2024, Powder Technol. 443, 119873) | *"No closed-form solution for the normalised hardness or the area parameter has been presented in the literature for Region II."* — 탄성과 완전 소성 사이에는 닫힌 식이 없다 | p.4 (카드 §11) | [본문] | —
- [l] 같은 카드 | 우회 = 유한요소로 만든 마스터 곡선을 네 상수 거듭제곱 식으로 · 놓기는 Hertz 탄성 · 층 자료에 맞춘 값 0 · 입자 모양은 안 변함 | 식 12 · p.5 (카드 §5-2) | [본문] | 비용은 적혀 있지 않음 · 층 결과의 실험 대조는 이완뿐

## m — 받아들일 통찰
- [m] lundkvist2024_dem_elastic_plastic_viscoelastic_liion_electrode_layer_relaxation | **활물질 접촉마다 Λ 를 센다**: 3–160 이면 Hertz 도 완전 소성 식도 맞지 않는다.  우리 쪽 = 후보 C′ · 후보 D0 | 식 8 · 9 (카드 §4-C · §12) | [카드 해석 · 제안] | σ_Y 가 흔들리면 Λ 도 흔들린다 (카드 §14-3)
- [m] 같은 카드 | **되돌아옴의 끝점 규칙을 먼저 적는다**: 같은 곡선이 봉우리의 10 · 5 · 1 % 에서 5.5 · 6.6 · 8.7 % 로 읽힌다.  우리 쪽 = 단계 0 · 단계 6 | Fig. 5a (카드 §4-B) | [판독] · [카드 산술] | —
- [m] 같은 카드 | **층에서 잰 이완을 성분의 물성으로 넣지 않는다**: 층은 성분 이완의 0.55–0.67 배만 풀린다 (첫 하락을 떼고 · 처음 응력을 뺀 정규화 · 그냥 나누면 0.66–0.84).  우리 쪽 = 흐름 밖: 바인더 시트 실험의 해석 | Fig. 7 · 식 15 (카드 §4-E) | [카드 산술] | 이 바인더 기하와 정규화의 값 · 그대로 나눗셈에 쓰지 않는다
- [m] 같은 카드 | **이완 % 는 처음 응력을 뺐는지에 따라 차례가 뒤집힌다** (인장 26 ↔ 42 %, 압축 27 ↔ 21 %).  우리 쪽 = 단계 0 (관측량 정의) | Fig. 7 · 8 · p.9–10 (카드 §4-F) | [본문] · [판독] | —

## n — 논문 에이전트 후보
- [n] A. Lundkvist, P.L. Larsson, E. Olsson, A discrete element analysis of the mechanical behaviour of a lithium-ion battery electrode active layer, Powder Technol. 425 (March) (2023) 118574, https://doi.org/10.1016/j.powtec.2023.118574 | b · e — 기준 접촉식 · 놓기 규칙 · 바인더 기하 · 상자 설명이 모두 여기로 미뤄짐 (카드 §17 · §18) | papers/ 파일 없음 · 다른 카드들의 참고문헌 줄에만 있음 → 카드 없음
- [n] E. Olsson, P.L. Larsson, A unified model for the contact behaviour between equal and dissimilar elastic-plastic spherical bodies, Int. J. Solids Struct. 81 (2016) 23–32, https://doi.org/10.1016/j.ijsolstr.2015.10.004 | e · l · 후보 C′ — 식 12 의 네 상수 · 크기가 다른 구 | papers/ 파일 없음 → 카드 없음
- [n] P. Gupta, I.B. Üçel, P. Gudmundson, E. Olsson, Characterization of the constitutive behavior of a cathode active layer in Lithium-ion batteries using a bending test method, Exp. Mech. 60 (6) (2020) 847–860, https://doi.org/10.1007/s11340-020-00613-5 | b — 양극 층의 면내 강성과 이완의 실측 · 정규화 방법 | papers/ 파일 없음 → 카드 없음
- [n] (낮음) E. Olsson, D. Jelagin, A contact model for the normal force between viscoelastic particles in discrete element simulations, Powder Technol. 342 (2019) 985–991, https://doi.org/10.1016/j.powtec.2018.10.022 | c · l — 접촉에 이완을 붙이는 증분 식 | papers/ 파일 없음 → 카드 없음

## 카드 문제
- 카드 문제 없음 (새 카드).  원문 문제는 카드 §14 에 9 항목 + 오타 수준: 결론의 범위가 좁아짐 1 (Prony 2 로 한 이완의 견줌) · 값을 옮길 때 조심 8.
- `song2025_insitu_ct_dem_cathode_calendering_nominal_stress_breakage` L305 · L552 의 "E 47 GPa 의 뜻 [미확인]" 은 이 카드로 풀린다: 전극 단면의 NMC622 이차입자를 Berkovich 로 200–300 nm 누른 값이고, ν 0.25 는 압입 해석의 가정이다.
- `xu2023_dem_bonded_particle_fracture_calendering` L400 은 앞 논문 (Powder Technol. 425, 118574) 을 "바인더 점탄성으로" 라 적는데, 이 논문은 시간에 따르는 거동의 모델이 새 부분이라고 적고 (p.3) 기준 계산의 바인더를 순수 탄성으로 적는다 (p.5).  앞 논문의 원문을 보지 못해 확인하지 못했다.
