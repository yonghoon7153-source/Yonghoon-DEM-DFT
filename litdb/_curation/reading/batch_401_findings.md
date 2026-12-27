# 배치 401 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-317)

카드 = `lee2021_stack_pressure_measurement_li_sulfide_se_interface_evolution` (원문 = 본문 9 쪽 (인쇄 p.3261–3269) + SI 26 쪽 (Fig. S1–S20 · Table S1) · 크롭 46 = 그림 25 + 표 1 + 근거 문단 20).
서지 (k · l 인용용) = Lee C., Han S. Y., Lewis J. A., Shetty P. P., Yeh D., Liu Y., Klein E., Lee H.-W., McDowell M. T., *Stack Pressure Measurements to Probe the Evolution of the Lithium–Solid-State Electrolyte Interface*, ACS Energy Lett. 6 (2021) 3261–3269, DOI 10.1021/acsenergylett.1c01395.
재료 = Li₆PS₅Cl · Li₁₀SnP₂S₁₂ 펠릿과 Li 금속.  활물질은 없다.  쪽 = 인쇄 쪽 (SI 는 PDF 쪽).

---

## a — 순수 SE 압력별 기공
- [a] lee2021_stack_pressure_measurement_li_sulfide_se_interface_evolution | LPSCl 밀도 125 MPa 1.71 g/cm³ (92.2 %) · 250 MPa 1.82 g/cm³ (97.8 %) · 분모 1.860 g/cm³ (저자의 이론밀도 · Kraft 2017 인용) | Table S1 · SI p.4 (카드 §0-4 · §3-3) | [본문] | 아르키메데스 (시클로헥산) · 성형압을 뺀 뒤 (담가 재는 법이라 그렇게 읽음) · 액체가 열린 기공에 스몄는지 · 누른 시간 · 입경 · 시료 수 없음 → 우리 10–13 % (질량 기준 · 1.64) 와 판정하지 않는다 (1.64 로 나누면 100 % 를 넘음 [카드 산술])
- [a] 같은 카드 | 같은 펠릿 조건의 FIB 기공 14.7 % (125) · 3.7 % (250) | Fig. S15 (카드 §3-3) | [본문] | 겉면의 한 자리 · 약 9–10 × 9 × 5–8 µm³

## b — 탈압 되돌아옴
- [b] lee2021_stack_pressure_measurement_li_sulfide_se_interface_evolution | 제조압을 뺄 때의 되돌아옴은 없다.  적층압이 저절로 주는 양만 있다: 열린 회로 20 h 에 30 → 24.8 (Li₁₀SnP₂S₁₂) · 27.6 MPa (Li₆PS₅Cl) [본문], 부품만 넣은 틀 0.60 MPa [판독] | p.3263 · Fig. 1b · S3 (카드 §3-1) | [본문 · 판독] | 거의 고정된 간격에서의 이완이지 탈압이 아니다

## c — 항복 · 경도 · 크리프
이 배치에 없음 ("time-dependent deformation" 은 압력이 주는 까닭으로만 나오고 값이 없다 · p.3263–3264).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음 (2D 단면과 3D FIB 를 함께 보이지만 전이에 대한 말은 없다).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] lee2021_stack_pressure_measurement_li_sulfide_se_interface_evolution | 압력을 두께나 접촉 넓이로 바꿀 셀 강성이 없다.  접촉 손실은 Li 음극을 벗길 때의 것이고 제조압을 뺄 때의 것이 아니다 | 카드 §4-6 · §7-2 | [카드 해석] | —

## k — DEM 의 한계 (서지: Lee et al., ACS Energy Lett. 2021, 6, 3261)
- [k] lee2021_stack_pressure_measurement_li_sulfide_se_interface_evolution | **말 없음** (계산을 하지 않는다) | — | — | —

## l — 소성변형이 왜 어려운가
- [l] lee2021_stack_pressure_measurement_li_sulfide_se_interface_evolution | **말 없음** | — | — | —

## m — 받아들일 통찰
- [m] lee2021_stack_pressure_measurement_li_sulfide_se_interface_evolution | **밀도에는 벌크 값 · 분모 · 재는 법 셋을 함께 적는다**: 같은 조건의 펠릿이 아르키메데스 기공 7.8 % 와 FIB 14.7 % 로 갈린다 (앞은 분모 1.860 의 질량 기준, 뒤는 부피 몫 · 한 자리).  우리 쪽 = 단계 0 | Table S1 · Fig. S15 (카드 §3-3 · §7-1) | [본문] | 갈린 까닭은 원문에 없음
- [m] 같은 카드 | **셀끼리의 압력 차는 같은 시각의 전류 없는 짝과 견준다**: 성형압 125 ↔ 250 MPa 셀의 차가 적층압 30 MPa 에서는 3.6–8 h 에 0.3 ↔ 0.11 MPa 이하로 뚜렷하고, 15 MPa 에서는 10 h 에 0.23 · 0.25 ↔ 0.15 · 0.20 으로 비슷하다.  흐름 밖: 셀 진단 | Fig. 4 · S2b · S17 · S19 (카드 §3-4) | [판독 ±0.05] | 두 셀은 성형압이 다르다
- [m] 같은 카드 | **대조 셀을 세 겹으로 둔다** (부품만 · Li 없이 SE 만 · 전체): LPSCl 셀이 20 h 에 잃은 2.4 MPa 의 절반이 Li 와 상관없었다.  우리 쪽 = 단계 6 의 실험 대조 (유지 압력 · 되돌아옴 자료에 빈 틀 값을 함께 요구) | Fig. 1b · S3 (카드 §3-1 · §9-1) | [본문 · 판독] | —
- [m] 같은 카드 | **압력이 주는 빠르기가 느려지는 것은 접촉 손실 · 단락 · 이완 셋에서 모두 나온다 → 전압과 짝지어 가른다**.  흐름 밖: 셀 진단 | Fig. 2a · 4b · S2b (카드 §0-1) | [본문 · 판독 · 카드 해석] | 접촉 손실이라는 풀이는 저자도 "likely"

## n — 논문 에이전트 후보
- [n] Jun, S.; Nam, Y. J.; Kwak, H.; Kim, K. T.; Oh, D. Y.; Jung, Y. S. Operando Differential Electrochemical Pressiometry for Probing Electrochemo-Mechanics in All-Solid-State Batteries. Adv. Funct. Mater. 2020, 30, 2002535. (원문 참고 31 그대로) | 흐름 밖 — 운전 중 압력의 시간 미분을 읽는 법 · 카드 §13 | papers/ 파일 없음 · wishlist 에 없음
- [n] Wenzel, S.; Sedlmaier, S. J.; Dietrich, C.; Zeier, W. G.; Janek, J. Interfacial Reactivity and Interphase Growth of Argyrodite Solid Electrolytes at Lithium Metal Electrodes. Solid State Ionics 2018, 318, 102−112. (원문 참고 21 그대로) | 흐름 밖 — Li₆PS₅Cl 계면층이 멈춘다는 근거 · 카드 §13 | papers/ 파일 없음 · wishlist 에 없음

## 카드 문제
- 새 카드라 카드 문제는 없다.  원문 문제는 카드 §11 에 무게별로 적었다 (약하게 읽을 것 3 · 값을 옮길 때 조심 6 · 오타 수준 4).
- 다른 카드: 값을 잘못 옮긴 곳은 찾지 못했다.  `sandoval2023_…` 167 줄의 전도도 1.8 mS/cm 는 이 논문 p.3263 과 같고, 그 줄에 측정 조건 (성형압 125 MPa · 적층압 30 MPa · Au 전극) 은 없다.  원문에 두께와 저항을 읽은 자리가 없어 되셈은 하지 못한다.
