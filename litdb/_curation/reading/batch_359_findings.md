# 배치 359 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-275)

카드 = `guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone` (원문 = 출판본 PDF 26 쪽 · Fig. 1–37 · Table 1–6 · 식 1–11 · 참고문헌 20 · 보충 자료를 부르지 않음 · 그림 크롭 73 = 그림 37 + 표 6 + 식 11 + 근거 문단 19 · 판독 원자료 808 행).
서지 (k · l 인용용) = Guilkey J., Alsolaiman O., Lander R., Bonnell L., Cook J., *Cohesive zones to model bonding in granular material with the material point method*, Comput. Methods Appl. Mech. Engrg. 415 (2023) 116260, DOI 10.1016/j.cma.2023.116260.
⚠ 재료 = **탄성 유리 원판 (2D) 과 석영 사암 (3D)** · 소성 없음 · 압력 35 MPa 까지 (강도 시험 80 MPa).  쪽 = PDF 쪽 = 인쇄 쪽.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (황화물이 없다.  2D 원판의 빈 넓이는 그림에서 ≈20 → 13 % 로 읽었고 입체 기공이 아니다 · 카드 §3-0).

## b — 탈압 되돌아옴
- [b] guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone | 되돌아옴 % 로 적은 값은 없다.  한 단을 올렸다 내렸을 때 남는 몫 = 1 − C_누름/C_뺌: 마지막 단 (300 ↔ 350 bar · 하중을 건 채) 에서 결합 없는 μ 0.05 55 % · μ 0.6 38 % · 결합 시험 6 22 % · 시험 1 9 % | Fig. 20–31 (카드 §4-D) | [판독 → 카드 산술] | 탄성 알갱이의 자리바꿈 몫이다 · 이미 350 bar 를 겪고 푼 묶음의 재하중 · 큰 탈압 아님
- [b] guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone | 350 → 약 5 bar 로 크게 푸는 단계는 결합을 심기 전 길들이기에만 있다 | Fig. 6 · p.7 (카드 §3-0 · §5-5) | [판독 · 본문] | 그 단계의 되돌아옴은 싣지 않았다

## c — 항복 · 경도 · 크리프
- [c] guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone | 측정 없음.  입력값만: 유리 K 38.67 · G 29.0 GPa / 석영 K 37.0 · G 44.0 GPa · Y 6.1 GPa | Table 1 · 4 (카드 §3-1) | [본문] | Y 의 뜻은 적지 않았다 · LPSCl 아님

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음 (알갱이 한 종류).

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음 (점접촉 힘 법칙을 쓰지 않는다).

## f — MPM 접촉 · 해상도
- [f] guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone | **결합을 격자에 거는 순서**: 두 물질의 격자 속도를 응집 영역 (CZ) 자리에 모음 (질량 없는 노드는 뺌) → 차를 적분해 벌어짐 → 트랙션 × 넓이 → 모양 함수 × 노드 질량으로 나눠 외력에 더함 | 식 5–8 · p.4–6 (카드 §5-3) | [본문] | 힘 나눔은 저자도 ad hoc 이라 부른다 · 식 6 · 7 인쇄 오식 (카드 §14)
- [f] 같은 카드 | **법선 · 틈**: CZ 법선은 심을 때 고정하고 갱신하지 않는다 · 틈은 속도 차의 적분.  접촉은 꼭짓점이 상대 면 요소를 뚫은 깊이의 벌칙 힘 | p.3–4 (카드 §5-1 · §5-4) | [본문] | 큰 움직임 전까지만 맞는다는 저자의 유보 · 벌칙 강성 미기재
- [f] 같은 카드 | **되붙음 막기**: 벌어짐이 한계를 넘으면 그 방향의 응력을 0 으로.  원래 식은 돌아오면 다시 붙는다 (*"heal"*) | p.4 (카드 §5-2) | [본문] | 끊긴 뒤의 재접촉은 적지 않음
- [f] 같은 카드 | **헛붙음 막기**: 원판 149 개를 속도장 다섯으로 · 같은 장끼리 놓을 때 0.04 mm (8 칸) 안에 두지 않음 · 길들인 뒤 가장 가까운 쌍은 약 2 칸 | p.6 · Fig. 5 (카드 §4-A) | [본문 · 판독 · 칸 수 카드 산술] | 2D
- [f] 같은 카드 | **해상도**: 격자 5 µm 하나 (지름당 5–25 칸) · 방향당 물질점 2.  CZ 수 두 배면 모듈러스 2 % 안 · 강도 −10 / −11 % | p.6 · p.8 · Fig. 26–31 · Table 6 (카드 §4-B · §4-D) | [본문 · 판독] | 배경 격자는 바꾸지 않음 · 수렴 여부를 저자도 모름
- [f] 같은 카드 | **시간 간격**: CZ 가 너무 뻣뻣하면 CFL 보다 작은 간격이 필요할 것이라 적음 (조사하지 않음).  어림 한계 k ≈ 2M/dx = 31 GPa/µm (이 논문) · ≈370 GPa/µm (우리 dx 0.141 µm · M 26 GPa) | p.9 [본문] · 카드 §10-2 | [본문 · 카드 산술] | 겉면 노드는 질량이 작아 한계가 더 낮을 수 있다

## g — 2D → 3D
- [g] guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone | 두 차원을 같은 물음으로 견주지 않았다.  3D 에서 접선 벡터 둘을 쓰는 방식은 비선형과 끊김에 맞지 않을 수 있다 | p.4 (카드 §11) | [본문] | 3D 는 끊김을 껐다

## h — DEM → FE · MPM 넘김
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 스스로 적은 한계 (가압 · 탈압과 닿는 것)
- [j] guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone | 법선을 갱신하지 않음 (p.4) · 시간 간격 영향 미조사 (p.9) · CZ 수에 대한 강도 수렴 미확인 (p.20) · 함수 꼴과 결합 넓이를 더 살펴야 함 (p.22) | 카드 §15 | [본문] | 탈압하며 끊는 계산이 없다는 말은 원문에 없고 이 카드가 표 2 · 3 과 Fig. 6 · 9 를 대조해 적은 것이다.  내리는 시험 (Table 2) 에서 최대 응력에 닿지 않았다는 말은 있다 (p.18)

## k — DEM 의 한계
- [k] guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone | DEM 에 대한 말 없음 ('discrete element' 0 건).  격자에 기댄 접촉의 한계는 적는다: *"existent contact models described in the literature were limited by the resolution of the computational background grid"* | p.3 (카드 §11) | [본문] | MPM 접촉에 대한 말이다

## l — 소성변형이 왜 어려운가
- [l] guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone | 말 없음 ('plastic' 0 건 · 원판은 탄성) | 카드 §11 | [본문] | 결합 매개변수는 사암에서 시행착오로 골랐다 (p.11)

## m — 받아들일 통찰
- [m] guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone | **결합을 심는 때가 응력 0 의 기준을 정한다** → 탈압을 물으려면 가장 세게 눌렸을 때 심는 팔이 있어야 한다 | 단계 6 · U3 | p.7–8 · 카드 §5-5 · §10-5 | [카드 해석]
- [m] 같은 카드 | **응집 영역 표에는 끊기는 응력 · 일 · 끊김 변위 ÷ dx 를 적는다**: 식의 σ_max 는 법선으로 끊길 때 실제로 걸리는 응력의 37 배였다 | 단계 2 · U4 | 카드 §4-B | [카드 산술]
- [m] 같은 카드 | **작은 되돌리기 한 번으로 되돌아오지 않은 몫 (1 − C_누름/C_뺌) 을 잰다** → 접촉 표현을 바꿔 견줄 때 큰 탈압 없이 쓸 수 있다 | 단계 3 · 6 | 카드 §4-D | [카드 산술]
- [m] 같은 카드 | **함정**: 옆을 막은 누름에서 K 와 G 를 총 응력비로 나누면 뺄 때 값이 11–13 % 달라진다 → C 와 옆 응력을 따로 보고.  변형을 피스톤 가운데 높이로 나누면 묶음 높이로 나눈 값보다 약 10 % 작다 | 단계 0 | 카드 §14-4 · §14-8 | [판독 · 카드 산술]

## n — 논문 에이전트 후보
- [n] N. Daphalapurkar, H. Lu, D. Coker, R. Komanduri, Simulation of dynamic crack growth using the generalized interpolation material point (gimp) method, Int. J. Fract. 143 (2007) 79–102 | f · m — MPM 의 첫 응집 영역이고 이 논문이 쓴 트랙션 식의 출처 (q · r · τ_max 의 원래 쓰임을 가른다) · 카드 §16 | 카드 없음
- [n] J. Guilkey, R. Lander, L. Bonnell, A hybrid penalty and grid based contact method for the material point method, Comput. Methods Appl. Mech. Engrg. 379 (2021) 113739 | f — 벌칙 접촉의 원전 (강성 · 접촉 넓이 · 굽은 면) · 카드 §16 | 카드 없음 · 새 후보 표 95번에 있음

## 카드 문제
없음 (새 카드).  원문의 어긋남은 카드 §14 에 적었다.
