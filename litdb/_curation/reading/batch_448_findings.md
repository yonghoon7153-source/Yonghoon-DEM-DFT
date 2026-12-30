# 배치 448 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-30 · 듀엣3 · N-364)

카드 = `feng2026_deformable_particle_dem_critical_review_kinematic_classification` (원문 = arXiv 프리프린트 44 쪽 · Fig. 1–7 · Table 1–12 · 식 1–43 · 참고문헌 145 · 크롭 82 = 그림 7 + 표 12 + 식 43 + 근거 문단 20 · 판독 184 행 · SI 없음 (원문이 부르지 않음)).
서지 = Feng Y. T., *Modelling deformable particles in the discrete element method: A critical review and perspectives*, arXiv:2612.43847v1 (2026), DOI 10.48550/arXiv.2612.43847.
⚠ 동료심사 전의 총설이다. 숫자는 거의 다 남의 논문에서 옮긴 값 ([본문 · 2차] · 원 논문은 열지 않음) 이고, 저자의 셈은 탄성 · 마찰 0 · 구 하나 · 누르는 중이다. 유한요소는 저자가 예비라고 적었다. 쪽 = PDF 쪽 = 인쇄 쪽.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (황화물 · 고체전해질의 예가 없다).

## b — 탈압 되돌아옴
- [b] feng2026_deformable_particle_dem_critical_review_kinematic_classification | 셀룰로스 (Avicel PH102 · 다이 8 mm) 다이 압축에서 압력을 뺄 때 지름 방향 응력이 147 → 약 15 MPa (비 약 0.10). 계산도 비슷한 잔류값이나 차이는 *"undetermined"*. 되돌아옴 % 는 없다 | p.27–28 · 표 9 · 11 | [본문 · 2차] | 우리 카드 `zunker2025_…` 에 따르면 프리프린트의 값이고 출판본은 두 시험 42.5 → 11.5 · 176 → 31 MPa 다 [다른 카드] · 원문을 다시 열지 않음
- [b] feng2026_deformable_particle_dem_critical_review_kinematic_classification | 흑연 음극 코팅은 약 5 MPa 위에서 더 눌린 몫이 거의 되돌아오지 않는다 (*"practically irreversible for these coatings"* · 되돌아온 뒤의 두께로) | 표 9 (p.28) · p.31 | [본문 · 2차] | 코팅의 값이다. 저자가 입자의 항복으로 읽지 말라고 적었다

## c — 항복 · 경도 · 크리프
- [c] feng2026_deformable_particle_dem_critical_review_kinematic_classification | 마찰 없는 원형 Hertz 접촉 · ν 0.30: 최대 전단 약 0.31 p₀ → Tresca 첫 항복 p₀/Y ≈ 1.6 | p.12 | [본문] | 교과서 식 (ref 17). 재료의 항복 · 경도 · 크리프 값은 없다

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음 (단단한 것과 무른 것을 섞은 예를 평가하지 않는다).

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] feng2026_deformable_particle_dem_critical_review_kinematic_classification | 구 하나 (R 0.1 mm · E 6.1 GPa · ν 0.30) 에서 Hertz ↔ 유한요소의 힘 차 3.8 · 8.0 · 11.0 % (전체 축 변형 1 · 3 · 5 %) | p.26 · 표 11 | [본문 · 2차] | 어느 쪽이 큰지 적혀 있지 않다 · 구 하나의 탄성
- [e] feng2026_deformable_particle_dem_critical_review_kinematic_classification | 하이드로겔 514 개 (E 23.3 kPa · 축 변형 13.4 %): 최대 판 힘의 비가 독립 접촉 0.43 · 점 하중 0.44 · 구–구 0.70 · 반무한체 0.80 · 다중 접촉 DEM 1.00* | 표 8 (p.27) | [본문 · 2차] | * 는 γ ≈ 1.19 로 그 점에 맞춘 값 (저자도 적음) · 맞춘 값 하나 · 힘 오차 0.41 N 에도 그 점이 들어 있다 · 점 하중 식에도 다른 접촉이 만든 변위가 들어 있어 (`brodu2015_…` [다른 카드]) 넣는 것만으로 풀리지는 않고 어떤 영향 함수인지에 따라 갈린다
- [e] feng2026_deformable_particle_dem_critical_review_kinematic_classification | 대안의 갈래와 맞춘 값: 비국소 영향 함수 (되풀이가 듦) · 응력 자취 (β 1.71 · 방향을 구별 못 함) · 반지름 · 곡률 보정 (이웃 접촉이 만날 때까지) · 유효 반지름 (총부피를 지켜도 자리는 따로) · 벌크 응답 (자유면이 다 쓰여 갈 때부터) · SDEM 2D (상수 둘 · 원판 하나에 맞춤) | p.13–14 · 17 · 26 · 표 2 · 7 | [본문] | 방법마다 맞는 상대밀도의 범위는 총설에 없다

## f — MPM 접촉 · 해상도
- [f] feng2026_deformable_particle_dem_critical_review_kinematic_classification | 마디 속도 하나를 두 알갱이가 나눠 쓰면 떨어짐이나 미끄럼을 막을 수 있어 (*can prevent*) 속도장을 나누고 접촉 조건을 건다. 다시 메시하지 않아도 *"the narrow gaps between adjacent free surfaces must be resolved to predict first contact"* | p.10 | [본문] | [51] 을 인용한 말이라 새 증거는 아니다 · 틈 문장에는 인용도 자료도 붙지 않은 저자의 판단 · 칸 수 · 물질점 수 · 비용 없음
- [f] feng2026_deformable_particle_dem_critical_review_kinematic_classification | MPM 의 숫자 시험 = 처음 격자를 옮겨 보고, 잘게 하며 접촉 충격량을 견준다 | 표 1 (p.11) | [본문] | 시험의 이름만 있고 결과는 없다

## g — 2D → 3D
이 배치에 없음 (2D 와 3D 의 예를 가르지만 옮기는 말이나 경고는 없다).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
- [h] feng2026_deformable_particle_dem_critical_review_kinematic_classification | 몇 알갱이를 유한요소로 푼 해가 접촉식의 보정을 줄 수 있다 ([37] · 우리 카드 `harthong2009_…`) | p.9 | [본문] | 넘기는 때의 밀도는 적혀 있지 않다

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] feng2026_deformable_particle_dem_critical_review_kinematic_classification | 새 계산은 탄성 · 마찰 0 · 처음부터 구인 알갱이에 한정되고 소성 · 마찰 · 모양 · 파괴는 *"add further requirements"* 다 | p.37 | [본문] | 순수 SE 나 복합 압밀의 값으로 쓰지 않는다
- [j] feng2026_deformable_particle_dem_critical_review_kinematic_classification | 자유도를 바꿀 때 탄소성 재료 상태를 옮기는 일은 *"remains to be examined"* | p.34 | [본문] | 남은 문제로 적은 것

## k — DEM 의 한계
- [k] feng2026_deformable_particle_dem_critical_review_kinematic_classification (Feng 2026, arXiv:2612.43847v1 · 동료심사 전) | *"An independent law cannot respond to loads applied elsewhere on the same particle."* | p.4 | [본문] | 정의에서 나오는 한계 · 깨지는 밀도의 숫자는 없다
- [k] feng2026_deformable_particle_dem_critical_review_kinematic_classification (Feng 2026, arXiv:2612.43847v1 · 동료심사 전) | *"Agreement with the force required to compress a particle gives little indication of the accuracy of its predicted lateral expansion"* | p.1 (초록) · 26 · 36 | [본문] | 처음 모양을 그대로 둔 독립 접촉식은 힘 곡선을 맞춰도 새 이웃에 언제 닿는지를 말해 주지 않는다 (p.26 · 논리로 확인). 접촉식이라도 후보 점의 틈을 고치면 될 수 있다고 저자가 적는다 (p.36). 다른 방법에서 얼마나 어긋나는지는 이 글이 재지 않았다

## l — 소성변형이 왜 어려운가
- [l] feng2026_deformable_particle_dem_critical_review_kinematic_classification (Feng 2026, arXiv:2612.43847v1 · 동료심사 전) | 까닭: 눌린 자국의 이력이 입자가 아니라 접촉 짝에 붙어 셋째 입자에 넘어가지 않는다 (p.4 · 33–34) · 접촉이 옮겨 가고 합쳐진다 (p.33) · 자유면이 다 쓰이면 재료 압축성의 강성이 든다 (p.14) | p.4 · 14 · 33–34 | [본문] | 크기의 숫자는 없다
- [l] feng2026_deformable_particle_dem_critical_review_kinematic_classification (Feng 2026, arXiv:2612.43847v1 · 동료심사 전) | 우회: 탄소성 국소식 (뺄 때의 힘–변위 관계를 따로 정함 · 붙음까지 모두 들어갈 수 있다고 적음 p.12) · 밀도나 응력 보정 · 벌크 응답 (B) / 알갱이마다 연속체 (A · 일반 재료 법칙) / C1 은 작은 변형 재료식이 큰 변형에서 맞는지가 한계로 적혀 있음. 비용 숫자는 없고 *"The studies considered here do not permit such a ranking"* | p.4 · 13 · 14 · 17 · 28 · 32 | [본문] | 입자 수는 있다: 3D 10,000 (C1) · 514 (B) · 27 (C2) · 구 하나에 결합 구 545–1322 (C3) [본문 · 2차]

## m — 받아들일 통찰
- [m] 구 하나를 옆 틈 (g₀/R 0.005 · 0.01 · 0.02) 을 두고 눌러 첫 접촉이 서는 닫힘을 접촉 표현마다 잰다 · 단계 2 · 단계 3 · U1 · 근거 = p.35 [본문] · 예비 유한요소의 값 Δ*/D 0.070 · 0.108 · 0.165 (ν 0.30) · 0.058 · 0.089 · 0.137 (ν 0.45) [판독 · 카드 산술] 은 기준해가 아니고 탄성이다. 어림과 예비 유한요소는 ν 0.30 · 틈 0.02 에서 구간 안에 벽에 닿는지부터 답이 갈린다 (p.36 [본문])
- [m] MPM 접촉 시험에는 처음 격자의 원점만 옮긴 되풀이를 넣는다 · 단계 2 · U1 · 근거 = 표 1 (p.11) [본문]
- [m] 맞춤에 쓴 값에 별표를 붙이고 검증을 실험 · 숫자 확인 · 일관성 · 규모로 나눠 적는다 · 단계 0 · 결과 전 대조 항목 · 근거 = 표 8 · 9 (p.27–28) [본문]
- [m] 기공이 작으면 알갱이 부피의 오차가 크게 불어난다 (빈틈 오차 = 부피 오차 ÷ 빈틈) · 단계 0 · 단계 4 · 근거 = 식 41 (p.34) [본문] · 저자는 고무 입자를 두고 말했다

## n — 논문 에이전트 후보
- [n] Z. Li, J. Chen, Q. Tian, and H. Hu. Three-dimensional soft discrete element method for large-scale simulations of soft spheres. Journal of Computational Physics, 551:114681, 2026. (원문 ref 108) | e — 고체 분율 0.95 의 정의와 1만 구의 비용 | 카드 없음 확인
- [n] G. Mollon. The soft discrete element method. Granular Matter, 24(1):11, 2022. (원문 ref 107) | e — 고른 변형 DEM 의 원전 · 보정 구간 | 카드 없음 확인
- [n] S. Nezamabadi, F. Radjai, J. Averseng, and J.-Y. Delenne. Implicit frictional-contact model for soft particle systems. Journal of the Mechanics and Physics of Solids, 83:72–87, 2015. (원문 ref 53) | f — 알갱이마다 푸는 MPM + 접촉 동역학 | 카드 없음 확인 (받을 목록 99 번에 있음)
- [n] Y. Tatara, S. Shima, and J. C. Lucero. On compression of rubber elastic sphere over a large range of displacements—Part 2: Comparison of theory and experiment. Journal of Engineering Materials and Technology, 113(3):292–297, 1991. (원문 ref 29) | e — 옆으로 퍼진 양의 실험값 | 카드 없음 확인
- [n] A.-S. Persson and G. Frenning. An experimental evaluation of discrete element simulations of confined powder compression using an extended truncated-sphere model. Powder Technology, 284:257–264, 2015. (원문 ref 90) | e — 유효 모양 접촉식의 실험 대조 | 카드 없음 확인

## 카드 문제
- 새 카드의 원문 문제는 카드 §14 에 있다: 결론의 세기가 바뀜 1 ("첫 옆 접촉을 견준 자료가 없다" 는 저자의 한정과 함께만 · 상대밀도로 잰 비교는 `harthong2009_…` 에 있고 저자의 논지와 같은 방향) · 값을 옮길 때 조심 4 (147 → 15 MPa 의 판 — 우리 카드의 기록 · 원문을 다시 열지 않음 · 식 39 의 맞음 · 밀도의 정의 · 3.8–11.0 % 의 방향) · 서지 수준 1 묶음 (ref 30 의 DOI · ref 73 의 쪽과 DOI 가 우리 카드와 다름 · 어느 쪽이 맞는지는 확인하지 않음).
- 다른 카드에서 본 틀린 곳: 찾지 못했다 (해당 줄만 열어 보았다). 총설이 옮긴 표 7 · 8 의 값은 `gonzalez2012_…` · `giannis2021_…` · `brodu2015_…` 와 모두 같다.
