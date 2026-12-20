# batch 258 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · N-203)

대상: `hu2027_stochastic_gamma_random_field_czm_interface_decohesion_nmc811_lpscl_cathode_stress_degradation` · N-203 (1저자 12-18 업로드 I2 · 파일 이름 "2." · DFT / DEM 나눠 쓰기 · SI 누락 확인)
서지: Tianchen Hu, Chen-Jui Huang, Shirley Meng, Bipul Barua\*, "A physics-based model explaining stress-induced degradation in composite cathode for all-solid-state batteries", Adv. Eng. Softw. 224, 104279 (2027) · DOI 10.1016/j.advengsoft.2026.104279

2D 연속체 FEM (MOOSE/EEL) + 계면 결합 영역 + SE 성질 확률장 + 실험 두 셀 맞춤이다 — DEM 0 · DFT 0.  쪽 = PDF 쪽 = 인쇄 쪽 (1–10).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (압력 계산 · 측정 0 · SE 는 빈틈 없는 장).

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (경계 전부 고정 · 탈압 없음 · 카드 §4-4 (iv)).

## c — 항복·경도·크리프와 환산

이 배치에 없음 (SE · NMC 탄성만 · E 10 · 100 GPa 출처 없음 [인쇄 p.7] · 소성 낱말 0).

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음 (NMC 면적 분율 ≈0.495 [판독 Fig. 9] 이지만 하중 분담 · 재밍 계산 0 · 고정 경계).

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

- [e] hu2027 (Hu · 2027 · Adv. Eng. Softw.) | 점접촉 대신 NMC–매트릭스 계면에 bilinear 결합 영역 (처음 접합 · 혼합 모드 포락선 · power-law / BK 𝒢_c · 비가역 D) | 카드 §4-1 식 (5)–(17) · p.2–4 | [인쇄] | 맞춘 값 2 (T_n0 2200 MPa · n 6 · 뜻이 식과 어긋남) · 나머지 계면 값 (G_I,c · G_II,c · S · K 단위) 원문에 없음 · 큰 변형 접촉 법칙이 아니라 계면 박리 법칙

## f — MPM 의 접촉·다물체·강체 결합과 해상도 규칙

이 배치에 없음 (MPM 아님 · 계면 = 끊은 요소쌍 + interior-penalty DG [인쇄 p.5] · 격자 해상도 · 수렴 시험 없음).

## g — 2D 결과를 3D 로 옮길 때의 경고나 증거

- [g] hu2027 | 계산 2D (18 × 18 µm² · 평면 변형 / 평면 응력 미기재) · 코드는 3D 육면 요소 지원 · 2D 선택 이유 · 2D 의 한계에 대한 말 없음 | 카드 §2 · §4-4 (iii) · p.5 | [인쇄] | 경고 · 증거 없음 (말 없음)

## h — DEM 에서 FE·MPM 으로 넘긴 선례와 넘긴 시점

이 배치에 없음 — SE 입자 '원 쌓기' 는 DEM 이 아니라 자료 시각화용 계층 원 쌓기 (ref [26] CHI '06) 이고 공분산 통계만 넘겼다 (구조는 안 넘김) [인쇄 p.6 · 카드 §4-3].

## i — 복합 양극의 압력별 기공

이 배치에 없음 (압력 · 기공 0 · 원 쌓기 빈틈 7–12 % [판독 Fig. 3] 은 계산에서 사라짐).

## j — 카드가 스스로 적은 한계 (가압 · 탈압과 닿는 것)

- [j] hu2027 | *"the present continuum description does not resolve bulk cracks: the only damage variable is the interfacial D"* | p.4 · 카드 §3-10 | [인쇄] | 몸체 균열 없음
- [j] hu2027 | SEI · 화학 반응 · NMC 상전이 · 입자 내부 균열 미해상 · NMC 상태 불변 | p.7–9 | [인쇄] | 열화 원인 계면 하나
- [j] hu2027 | 경계 전부 고정 · 압력 변수 없음 (저자가 한계로 적지 않음 · 카드가 적음) | p.7 · 카드 §10 ⑰ | [인쇄 + 카드 해석] | 스택압 · 탈압 질문에 답 없음

## k — DEM 의 한계

- [k] hu2027 (Hu · 2027 · Adv. Eng. Softw.) | 말 없음 — 'DEM' · 'discrete element' 0 회 · 서론 *"discrete particle and microstructure-resolved simulations have provided insight into crack initiation and stress localization within polycrystalline electrolytes [9,10]"* (장점만 · ref [9] 오인용) · 연속체 쪽 한계 문장 *"continuum-level homogenizations … often fail to capture such stress localization, which leads to non-conservative predictions of interfacial failure"* | p.1 · p.4 · 카드 §4-4 (i) | [인쇄] | DEM 한계로 인용 불가

## l — 소성변형이 왜 어려운가

- [l] hu2027 (Hu · 2027 · Adv. Eng. Softw.) | 소성 없음 (plastic · yield · creep 0 회) · 대변형 초탄성 + 화학 팽창 (4k) 은 있음 · 우회 = 소성 대신 SE 성질 무작위 불균일로 응력 국소화 · 이유 설명 없음 · 계산 비용 미기재 | p.2 · p.4 · 카드 §4-4 (ii) | [인쇄] | 말 없음에 가까움

## m — 받아들일 통찰

- [m] hu2027 | 손상을 반응에 걸 때 i0 (실접촉 면적) 를 깎고 전위 도약은 깎지 않는다 — η = (1 − D)[[Φ]] − U 는 D ≈ 3 % (η₀ 0.1 V / 3.6 V) 에서 부호가 바뀌어 역반응 (α^c 0.5 가정 · D 0.1 → i_BV ≈ −1100 i0) | 흐름 밖: 접촉 원장 · 계면 저항 | 카드 §10 ④ · 식 (4g)(4h) · p.3 [카드 산술]
- [m] hu2027 | 입자 쌓기에서 성질 무작위장을 만들 때 경험 공분산의 음의 골 · 첫 0 ≈ r̄ (0.51 · 1.02 · 1.65 µm [판독 Fig. 4]) 를 squared-exponential (ℓ = 2r̄ → h = r̄ 에서 0.78–0.88) 이 못 그린다 → 구조를 직접 쓰거나 hole-effect 핵 | 흐름 밖: SE 불균일 수송 · 단계 7 | 카드 §3-3 · §9 ① [판독 · 카드 산술]
- [m] hu2027 | 넘김 연산자 (입자 구조 → 연속 장) 에서 공극이 사라질 수 있다 (원 쌓기 빈틈 7–12 % → 장 0 %) → 넘김 전후 상별 면적 / 부피 보존표를 결과 전에 둔다 | 단계 0 · 단계 7 | 카드 §8 · §10 ⑦ [판독]
- [m] hu2027 | 분리 단위 시험의 해석 기준 꼴: 능동 / 비능동 분해 (7) · 혼합 모드 포락선 (10)(11) · 선형 연화 + 𝒢_c 면적 (13)–(15) · 정적 응집 갱신 (17) — 식 차원 · 극한 다 맞음 | 후보 A′-0 · U4 | 카드 §4-1 [카드 산술]

## n — 논문 에이전트 후보

- [n] Hu Tianchen, Messner Mark C, Barai Pallab, Barua Bipul. A three-dimensional, thermodynamically and variationally consistent, fully coupled, electro-chemo-thermo-mechanical model of solid-state batteries. J Electrochem Soc 2023;170(12):123501. | 이 논문 식 (1)–(4) · 계면 처리의 원전 · 빠진 계면 매개변수 (e · m) · 카드 §12 ① | litdb grep '123501' · 'Messner' 0 건
- [n] Singh Avtar, Song Jihun, Li Wei, Martin Trevor, Xu Hongyi, Finegan Donal P, Zhu Juner. Microstructure-chemomechanics relations of polycrystalline cathodes in solid-state batteries. Extrem Mech Lett 2024;69:102164. | 다결정 NMC 화학역학 (j · R7) · liu2024 카드도 인용 | litdb papers/ 에 singh2024 없음 (grep '102164' 는 liu2024 카드의 인용 줄뿐)
- [n] Camanho Pedro P, Dávila Carlos G. Mixed-Mode Decohesion Finite Elements for the Simulation of Delamination in Composite Materials. Technical report, 2002. | 혼합 모드 CZM 원전 (e · m · A′-0) · 서지 일부만 (기관 · 번호 원문에 없음) | litdb grep 'Camanho' 0 건
- [n] Huang Chen-Jui, Oh Jin An Sam, Vicencio Marta, Hu Tianchen, Yang Hedi, Burrow James N, Song Yen-Fang, Yin Gung-Chian, Shevchenko Pavel, Wiaderek Kamila M, et al. X-ray micro-computed tomography for structural analysis of all-solid-state battery at pouch cell level. ACS Energy Lett 2025;10(7):3459–70. | 복합 양극 · 파우치 미세구조 불균일 실측 (i · 단계 7 대조) | litdb papers/ 에 huang2025 XCT 카드 없음 (huang2025_dem_lbm… 은 다른 논문)

## 카드 문제

- 이 카드 자체: Fig. 9 면적 분율 · 입자 크기는 18 µm = 494 화소 가정 (그림에 축척 없음) · Fig. 3 채움은 윤곽선 포함이라 상한 쪽 · 굴곡도 식 (29) 해석 (1/|Ω| 빠짐) 은 카드 해석.
- 다른 카드와 어긋남: 없음 (B1 `liu2023_volume_change_…` · B2 `moradi2025_…` · 본 카드 `taghikhani2025_…` 와 같은 축의 숫자가 이 논문에 없어 대조할 값 없음).
