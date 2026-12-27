# 배치 392 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-308)

카드 = `zhao2022_phase_field_void_evolution_li_llzo_creep_stack_pressure` (원문 = 본문 25 쪽 · 부록 A · B 포함 · 크롭 57 = 그림 17 + 표 2 + 식 21 + 근거 문단 17).
서지 (k · l 인용용) = Zhao Y., Wang R., Martínez-Pañeda E., *A phase field electro-chemo-mechanical formulation for predicting void evolution at the Li–electrolyte interface in all-solid-state batteries*, J. Mech. Phys. Solids 2022, 167, 104999, DOI 10.1016/j.jmps.2022.104999.
재료 = Li 금속 | LLZO · 2D 평면 변형 상장 모형 · 실험 없음.  쪽 = 인쇄 쪽 (= PDF 쪽).  "박리" = Li 를 벗겨 냄 (stripping).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (전해질은 빈틈 없는 연속체).

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
- [c] zhao2022_phase_field_void_evolution_li_llzo_creep_stack_pressure | Li 점소성: 변형률 속도 = A exp(−Q/RT) [sinh(σ_e/S_a)]^(1/m) · A 4.25×10⁴ s⁻¹ · Q 37 kJ/mol · m 0.15 · S_a 처음 1.1 MPa · S₀ 2 · H₀ 10 MPa · a 2 · n 0.05 · Li E 4.9 GPa · ν 0.38 | 식 28 · 29 (p.7) · Table 1 · 2 (p.12–13) · 카드 §0-2 | [본문] | LePage 2019 인장 곡선에 맞춘 값 · 298 K · S_a 는 항복 문턱이 아니라 sinh 안의 나눔값
- [c] 같은 카드 | 변형 5 % 흐름 응력 0.44 · 0.59 · 0.82 · 1.06 MPa (4×10⁻⁵ · 3×10⁻⁴ · 3×10⁻³ · 2×10⁻² s⁻¹).  Table 2 로 되풀면 그림의 선보다 처음 약 9 % 높고 끝 약 5 % 낮다 | Fig. 6 · 카드 §4-4 | [판독 · 카드 산술] | LPSCl 의 값이 아니다 · 전해질 항복과 경도는 없다

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음 (상장 유한요소 · 계면 두께 ℓ 1 µm · 요소 ≤ ℓ/10 · 자유도 2500–3000 만 · 메시 시험은 했다고만 적음 p.11).

## g — 2D → 3D
- [g] zhao2022_phase_field_void_evolution_li_llzo_creep_stack_pressure | 평면 변형을 가정한다고만 적는다.  3D 로 옮길 때의 말은 없다 | p.11 (카드 §4-5) | [본문] | 면 밖으로 이어진 반원기둥 보이드를 푼 셈 [카드 해석]

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음 (복합 양극은 부피 변화를 무시한 고정 면 p.13).

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] zhao2022_phase_field_void_evolution_li_llzo_creep_stack_pressure | 1 MPa 에서 보이드 넓이는 93 %, ξ (Li 1 · 빈 곳 0) < 0.5 인 폭은 67 → 11–26 µm 로 주는데 전류가 막힌 계면 길이는 23 → 30 µm 로 줄지 않는다.  눌려 닿은 것만으로 두 면을 다시 잇는 규칙이 식에 없다 (도금으로는 돌아온다 · Fig. 9) | Fig. 16 · 식 41 · 42 · 57–58 (카드 §3-4 · §11-1) | [판독 · 카드 해석] | 도금 97.5 분 한 시점 (박리 22.5 분에도 막힌 길이는 18 · 17 · 17 µm)
- [j] 같은 카드 | "p = 0" 은 바깥 면의 법선 변위를 묶은 것이라, 압력의 크기와 경계 조건의 종류가 함께 바뀐다 | p.19 (카드 §11-5) | [본문] | 이 식에서는 벗겨도 응력이 거의 안 생겨 차이가 작을 것으로 보임 [카드 해석]

## k — DEM 의 한계 (서지: Zhao et al., J. Mech. Phys. Solids 2022, 167, 104999)
- [k] zhao2022_phase_field_void_evolution_li_llzo_creep_stack_pressure | **말 없음** | — | — | —

## l — 소성변형이 왜 어려운가
- [l] zhao2022_phase_field_void_evolution_li_llzo_creep_stack_pressure | 전해질의 소성은 **말 없음**.  Li 는 점소성으로 풀었다.  어렵다고 적은 것은 보이드의 추적이다: *"computationally tracking the evolution and merging/division of voids of arbitrary shape — a formidable task"*.  우회 = 상장 | p.3 (카드 §4-5) | [본문] | 맞춘 것 = Li 인장 곡선 (여덟 값) · 출처 없이 고른 것 = L · w · κ · 비용 = 2D 에 자유도 2500–3000 만 (계산 시간 없음)

## m — 받아들일 통찰
- [m] zhao2022_phase_field_void_evolution_li_llzo_creep_stack_pressure | **"빈틈이 줄었다" · "두 면이 맞닿았다" · "전류가 지난다" 를 따로 싣는다**: 빈틈 부피 · 맞닿은 길이 · 그 면을 지나는 전류.  우리 쪽 = 단계 0 · 6 · 7 (탈압과 재가압 뒤의 접촉 판정) | Fig. 16 (카드 §3-4 · §9-1) | [판독 · 카드 해석] | —
- [m] 같은 카드 | **상장 모형의 전하량은 두 곳에서 센다**: 보이드가 커진 넓이와 붙어 있는 Li 의 ξ 가 내려간 몫.  여기서는 18 % 와 나머지로 합이 맞는다.  우리 쪽 = 흐름 밖: Li 계면 모형을 읽거나 이을 때 | Fig. 8 · 10 (카드 §3-2) | [판독 · 카드 산술] | 도금 쪽은 나머지 76 % 의 자리가 그림에 없다
- [m] 같은 카드 | **문턱은 같은 전하에서 견준다**: 같은 시간에서 견주면 전류에 비례하는 성장도 문턱처럼 보인다.  우리 쪽 = 흐름 밖: 율속 – 접촉 손실 그림 | p.17 · Fig. 11a (카드 §3-3) | [판독 · 카드 해석] | —
- [m] 같은 카드 | **압력은 무른 상의 흐름 저항으로 나눠 자리를 본다**: Li 에 1 MPa ≈ 0.9 · LPSCl 에 1 MPa ≈ 0.003 · LPSCl 에 300 MPa ≈ 1.0.  우리 쪽 = 단계 6 의 운전압 서술 | Table 2 (카드 §7-2) | [카드 산술 · 카드 해석] | S_a 와 σ_y 는 정의가 다른 양 · σ_y 0.30 GPa 는 모형 입력값

## n — 논문 에이전트 후보
- [n] Rezaei, S., Asheri, A., Xu, B.X., 2021. A consistent framework for chemo-mechanical cohesive fracture and its application in solid-state batteries. J. Mech. Phys. Solids 157, 104612. (원문 목록 그대로) | j · R2 — 전고체전지에 쓴 결합 파괴 틀 (계면이 떨어지는 쪽) · 카드 §13 | papers/ 파일 없음
- [n] Shishvan, S.S., Fleck, N.A., Deshpande, V.S., 2021. The initiation of void growth during stripping of Li electrodes in solid electrolyte cells. J. Power Sources 488. (원문 목록 그대로 · 쪽 번호 없음) | 흐름 밖 — 보이드가 커지기 시작하는 조건 · Table 1 의 출처 · 카드 §13 | papers/ 파일 없음
- (이미 받을 목록에 있음) LePage 2019, J. Electrochem. Soc. 166, A89–A97 · Anand, Narayan 2019, J. Electrochem. Soc. 166, A1092–A1095 (Li 점소성 식의 원전 · c) · Roy, Fleck, Deshpande 2021, Extreme Mech. Lett. 46.

## 카드 문제
- 이 카드 안에서 찾은 문제 없음.
- 이웃 카드: 없음 (고치지 않았다).  `lee2024_multiphysics_…` 카드의 LLZO 전자 전도도 5.5×10⁻⁸ S/cm 와 이 원문의 이온 전도도 5.5×10⁻⁶ S/m 는 같은 수다.  원전이 같은지는 확인하지 못했다.
