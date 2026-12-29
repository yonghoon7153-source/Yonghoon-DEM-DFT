# 배치 435 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-30 · 듀엣3 · N-351)

카드 = `unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode` (원문 = 출판사 PDF 14 쪽 · 보충 자료 없음 · Fig. 1–10 · Table 1 · 식 (1)–(35) · 크롭 58 = 그림과 표 11 + 패널 확대 2 + 식 25 + 근거 문단 20 · 판독과 보간 448 행 · 공개 원자료 없음).
서지 = Parakkad Unnikrishnan A., Huang J., Guin S., Wu C., Cai Q., *A Comparative Study of Uniaxial Flat-Plate and Roller-Based Calendering in Battery Electrode Manufacturing Using Discrete Element Modelling*, Batteries & Supercaps 9 (2026) e70302, DOI 10.1002/batt.70302.
⚠ 압력 · 응력 · 전도도는 거의 다 그림에서 읽은 값이다. 기공률이 누른 채인지 뺀 뒤인지 원문에 없다. 롤과 평판의 "압력" 은 같은 문장으로 정의되지만 롤에서 나눈 넓이가 없어 같은 양인지 알 수 없다. 쪽 = 논문 쪽 (= PDF 쪽).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (SE 없는 액체 LIB 양극).

## b — 탈압 되돌아옴
- [b] unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode | 되돌아옴 (h_C − h_B)/h_A (분모 = 처음 두께): 롤 0.0066 · 0.026 · 0.040 · 0.043 · 0.053 · 0.043 (10 · 20 · 30 · 35 · 40 · 45 % 압축), 평판 0.0002 · 0.012 · 0.017 · 0.019 · 0.025 · 0.037 · 0.052 · 0.050 (10 · 15 · 20 · 25 · 30 · 35 · 45 · 50 %) | 식 (19) p.5 · Fig. 5c p.8 | [판독 ±0.0003] | 계산값 · 되풀이 없음 · 크기는 값이 인쇄되지 않은 반발 계수에 크게 달렸다 (식 (7)) · 탈압 뒤 기공률과 접촉 손실은 없음
- [b] unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode | 저자는 두 방식의 차가 작다고 적지만 20–30 % 압축에서 롤이 비로는 1.5–1.6 배 크다 (차는 처음 두께의 0.9–1.6 %p 라 저자의 말과 맞는다) | p.8 · 카드 §4-C | [판독] | 꺾임은 마지막 점 하나로 정해진다

## c — 항복 · 경도 · 크리프
이 배치에 없음 (넣은 영률만: NMC622 75 · CBD 1.9 · Al 68.9 · 강철 208 GPa · Table 1 [본문]).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
- [d] unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode | NMC 와 CBD 를 나눈 하중 몫은 없다. 평판의 옆 응력이 높은 압축에서 축 응력을 넘는 것 (45 % 1.07 · 50 % 1.16) 을 저자는 막힘 (jamming) 으로 푼다 | p.8 · Fig. 6a | [본문] · [판독] | σ_zz 가 판 압력의 0.28–0.89 배라 비의 분모가 불확실하다 (판 압력을 분모로 쓰면 0.30–0.85) · 다른 압연 DEM 의 평판은 옆/축 0.16–0.83 (`ge2022_…` · `song2025_insitu_…` · `zhang2026_xct_…` · `lyu2025_…` · `du2025_…`)

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode | 이력 선형 스프링 (Walton–Braun) 을 906 MPa 까지 썼다. (1 − ε)·h 가 25 % 압축부터 줄어 50 % 에서 처음의 0.77 (누른 채로 읽을 때) – 0.85 (뺀 뒤로 읽을 때) 다 | 카드 §4-A | [카드 산술] | 점과 압축률의 짝은 개수와 눈금으로 맞춘 것 · 겹침 셈법은 원문에 없음
- [e] unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode | 맞춘 매개변수는 점착 둘 (δ_adh · r_adh) 이라고 적지만 값이 없다 | p.4 | [본문] | 마찰 · 반발 계수도 없음

## f — MPM 접촉 · 해상도
이 배치에 없음 (DEM).

## g — 2D → 3D
이 배치에 없음 (3D 만 · 2D 에 대한 말 없음).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음 (DEM 구조를 LBM · TauFactor 로 넘겨 전도만 풀었다 · p.6).

## i — 복합 양극 압력별 기공
- [i] unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode | NMC622 + CBD (SE 없음): 평판 0.406 · 0.351 · 0.300 · 0.224 · 0.190 (19 · 92 · 269 · 547 · 906 MPa), 롤 0.407 · 0.350 · 0.300 · 0.230 · 0.207 (16 · 72 · 187 · 353 · 457 MPa) | Fig. 4a,b p.7 | [판독 ±1.5 MPa · ±0.001] | 누른 채 / 뺀 뒤 안 적힘 · 롤 압력은 넓이 평균 · 같은 상태의 기공률이 그림마다 0.001–0.010 다름 (0.35 이상의 롤 ÷ 평판 비가 0.57–0.85 로 갈림 · 0.30 이하는 0.61–0.71)

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode | 롤 ÷ 평판의 압력 비를 전단의 효과로 옮기지 않는다. 압력을 나눈 넓이 (롤 쪽은 적혀 있지 않음) · 옆 경계 (y 열림) · 전단 · 접촉각 · 속도가 함께 달라졌다. 롤의 압력이 닿은 호의 평균이라면 평판 곡선을 그 호에서 평균하는 것만으로 0.49–0.67 배가 난다 | 카드 §4-I · §7 | [카드 산술] · [카드 해석] | 호 평균이라는 읽기는 원문이 확인해 주지 않는다 (저자는 롤 지름이 접촉 넓이와 압력을 바꾼다고만 적음 · p.7) · 전단의 몫을 가를 통제 계산이 원문에 없음
- [j] unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode | 반지름 400 → 3 mm 축소로 접촉각이 0.35–0.74 → 4.1–8.6° (10–45 % 압축 · 두께 75 µm), 닿는 길이가 전극 길이의 42–90 % 다 (500 µm 를 진행 방향으로 읽을 때 · 글에 없고 Fig. 4b 안의 모식도가 받침). 적힌 수로 셈한 Fr 는 7.4 ↔ 3.4 × 10⁻³ | p.4 · 카드 §4-I | [카드 산술] | 저자는 접촉 역학이 그대로라는 가정과 크기 효과 (보기 = 입자 변형) 를 유보로 적지만 접촉각은 말하지 않는다 (p.4)

## k — DEM 의 한계
- [k] unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode (Parakkad Unnikrishnan 외 2026, Batteries & Supercaps 9, e70302) | *"it assumes that particle interaction parameters and contact mechanics remain physically consistent in the scaled system"* · *"certain scale-dependent effects, such as detailed particle deformation behaviour, may not be fully captured"* | p.4 | [본문] | 축소에 대한 말
- [k] unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode (Parakkad Unnikrishnan 외 2026, Batteries & Supercaps 9, e70302) | *"this simplified plate configuration fails to capture the curved deformation zone, the impact of the shear stresses, and material flow within the nip region that characterise actual calendering"* | p.2 | [본문] | 평판 근사에 대한 말 · 겹침과 상대밀도의 한계, 접촉 독립 가정은 말 없음

## l — 소성변형이 왜 어려운가
- [l] unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode (Parakkad Unnikrishnan 외 2026, Batteries & Supercaps 9, e70302) | 어려운 까닭은 말 없음. 우회 = 하중과 제하의 강성을 다르게 둔 스프링으로 *"retaining permanent particle overlap to capture plastic deformation"* | p.2 | [본문] | 모양은 구 그대로 · 계산 시간 숫자 없음 (축소의 까닭으로만 비용을 든다 · p.4)

## m — 받아들일 통찰
- [m] 하중 방식을 견줄 때 압력을 벽 반력 ÷ 투영 넓이와 부피 평균 응력 텐서 두 줄로 적고, 평판 하나에서 둘이 맞는지부터 보인다 · 단계 0 · 5 · 근거 = 이 논문에서 판 압력 ÷ σ_zz 가 1.1 → 3.6 이고 롤의 이득이 어느 쪽으로 보느냐에 따라 커지거나 줄어든다 (카드 §4-B [판독 · 카드 산술])
- [m] 전단은 롤을 그려 넣지 말고 주기 상자의 조절 변수 (전단 변형 · τ/σ_n) 로 주고, 옆 경계 × 전단의 통제 계산 넷을 짝짓는다 · 단계 5 · R2 · 근거 = 이 논문의 두 계산은 다섯 가지가 함께 달라 몫을 못 가른다 (카드 §7)
- [m] 방향 없는 지표 (배위수 · tortuosity · 한 방향 전도도) 만으로는 누르는 방식의 차가 안 보일 수 있다 → 접촉 방향 텐서와 옆 방향 전도도를 함께 낸다 · 단계 7 · 후보 D0 · 근거 = Fig. 4c · 7 · 10b 가 거의 겹친다 (방향은 재지 않음)
- [m] (1 − ε)·h 장부로 구 DEM 이 부피를 잃기 시작하는 압축률을 찾는다 · 단계 0 · 근거 = 이 논문에서는 25 % 압축부터다 (카드 §4-A [카드 산술] · 압축률 짝은 카드의 읽기)

## n — 논문 에이전트 후보
- [n] K. Yang, J. Zhao, X. Du, X. Xie, and H. Du, "Microstructure Evolution and Mechanical Analysis of Lithium Battery Electrode in Calendering Deformation Zone," Computational Particle Mechanics 11 (2024): 2791–2801 (원문 ref 14) | e · j — 닙 안의 변형 구역을 다룬 롤 DEM | 카드 없음 확인
- [n] A. P. Herman, Z. Zhou, J. Gan, and A. Yu, "Scaling up Studies for Mixing of Granular Materials in Rotating Drums," Powder Technology 403 (2022): 117408 (원문 ref 19) | 흐름 밖: 믹서의 크기 늘림 · Froude 축소의 범위 | 카드 없음 확인
- 받을 목록에 이미 있는 것: 원문 ref 12 (Ge 외 2023) · 13 (Zhang 외 2024) · 18 (Zhang 외 2022) · 25 (Ebner 2014).

## 카드 문제
- 새 카드의 원문 문제는 카드 §14 에 있다: 결론의 세기가 바뀜 5 (두 압력을 같은 양으로 볼 근거 없음 · 전단 자료 없음 · 축소가 닙을 지키지 않음 · 전도도 곡선이 평판 점만의 맞춤과 같음 · 보정 자료로 한 검증) · 값을 옮길 때 조심 9 · 오타 수준 3.
- 다른 카드에서 본 틀린 곳: 과학 오류는 찾지 못했다. `benhadjali2026_wip_vs_cup_…` 의 참고문헌 27 · 29 · 30 · 31 · 34 · 38 · 39 는 그때는 없던 카드가 지금은 있는데 "카드 없음" 으로 남아 있다.
