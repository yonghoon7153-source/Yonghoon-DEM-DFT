# 배치 391 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-307)

카드 = `nairn2013_mpm_imperfect_interfaces_multimaterial_traction_normals` (원문 = 저자 조판본 PDF 15 쪽 · Fig. 1–13 · 식 1–36 · 표 없음 · 참고문헌 21 · 보충 자료를 부르지 않음 · 크롭 69 = 그림 13 + 식 36 + 근거 문단 20 · 판독 원자료 4461 행).
서지 (k · l 인용용) = Nairn J.A., *Modeling Imperfect Interfaces in the Material Point Method using Multimaterial Methods*, CMES: Computer Modeling in Engineering & Sciences 92(3) (2013) 271–299, DOI 10.32604/cmes.2013.092.271.
⚠ 재료 = **고분자 층 · 나무 · 유리 구 (모두 선형 탄성)** · 압밀 · 탈압 없음.  쪽 = 받은 PDF 의 1–15 (출판본 쪽이 아니다).

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음 (하중을 내리는 단계가 없다).

## c — 항복 · 경도 · 크리프
이 배치에 없음 (입력 탄성계수뿐 · p.8 · p.9 · p.12).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
- [f] nairn2013_mpm_imperfect_interfaces_multimaterial_traction_normals | **넣는 법**: 노드의 변위 차 δ → 견인력 (D_n δ_n n̂ + D_t δ_t t̂)A_i 를 내부 힘으로 · 완전히 붙이는 힘 (식 26) 을 넘으면 그 방향은 붙음 | p.4 · p.6 (카드 §5-4 · 5-6) | [본문] | 선형 탄성 법칙 · 물질 둘
- [f] 같은 카드 | **틈**: 변위 차 (처음부터 닿아 있고 상대 변위가 작을 때) 또는 위치 차 − 0.8Δx.  모든 계산이 변위법 | p.3–4 (카드 §5-2) | [본문] | 0.8 칸 식은 이 논문이 시험하지 않음 (출처 = Lemiale 외 2010)
- [f] 같은 카드 | **법선**: MVG · AVG · SN · RMVG.  자유 끝 노드에서 45° (두 층 · 격자선 · MVG), 칸 가운데면 74° · 72° 까지 벗어남 | p.7 · p.10–12 [본문 · 45° 만] · 나머지 각도는 카드 §4-D [카드 산술] | [본문 · 카드 산술] | 칸마다 물질점 넷 · uGIMP 가정
- [f] 같은 카드 | **틀린 법선의 크기**: 칸 가운데 겹이음의 강성 1.1–8.6 배 (1/D_t 0.02 → 1 mm/MPa) · 두 층 에너지 −56 ~ −82 % (0.05 → 1) | Fig. 10 · 11 (카드 §4-D) | [판독 → 카드 산술] | D_n = ∞ 일 때.  D_n = D_t 로 무르게 두거나 끝 노드를 거르면 4 % 안
- [f] 같은 카드 | **넓이**: A_i = t√(2Ω_i·min(Ω_a, Ω_b))/Δx.  안 고치면 칸 가운데 계면의 D 가 두 배로 듣는다 | p.5 · p.10 · Fig. 8 (카드 §4-E · 5-5) | [본문 · 판독] | 평평한 면
- [f] 같은 카드 | **해상도**: 구 반지름당 7 → 14 → 28 칸에서 완전 접합 K (에너지) 가 CSA 보다 +3.1 → +1.5 → +0.6 % · 뻣뻣한 계면에서는 7 칸에서 에너지가 +53 % (1/D 10⁻⁶ · 같은 자리의 평균 응력 +1 % · 시간 간격을 줄인 계산은 10⁻⁷ 에서 에너지 +100 %), 평균 응력은 최대 +7 % (1.8–3.2 × 10⁻⁶) | Fig. 12 · 13 (카드 §4-F) | [판독 → 카드 산술] | 법선 지정 · 50 µm 는 1/D 10⁻⁷ 과 10⁻⁶ 사이에 계산점 없음
- [f] 같은 카드 | **셋 이상 노드**: 나머지를 묶는 어림 · 운동량 · 힘 · 계면 에너지가 맞지 않음 | p.7–8 (카드 §5-8) | [본문] | 어긋남의 크기 없음

## g — 2D → 3D
- [g] nairn2013_mpm_imperfect_interfaces_multimaterial_traction_normals | 두 층은 2D 와 3D 가 같은 곡선 (1 % 안) | p.8 · Fig. 5 (카드 §4-B) | [본문 · 판독] | 전이에 대한 말 없음.  "셋 이상 노드의 수는 해상도와 무관" 은 2D 의 점 이야기이고 3D 는 모서리 선을 따라 는다 (카드 §5-8 [카드 산술])

## h — DEM → FE · MPM 넘김
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 스스로 적은 한계 (가압 · 탈압과 닿는 것)
- [j] nairn2013_mpm_imperfect_interfaces_multimaterial_traction_normals | 이력 있는 계면 법칙 (경화 · 임계 벌어짐에서 끊김) 은 이 방법으로 안 된다 | p.14 (카드 §6 · §11) | [본문] | 우회 (균열 입자) 의 시험은 없음
- [j] 같은 카드 | 자유 끝에서 법선이 자주 틀린다 · 셋 이상 노드는 늘 어림이다 | p.11 · p.7–8 (카드 §15) | [본문] | —

## k — DEM 의 한계
- [k] nairn2013_mpm_imperfect_interfaces_multimaterial_traction_normals | DEM 에 대한 말 없음 ('discrete element' 0 건) | 카드 §11 | [본문] | —

## l — 소성변형이 왜 어려운가
- [l] nairn2013_mpm_imperfect_interfaces_multimaterial_traction_normals | 알갱이 소성은 말 없음.  계면 법칙의 소성 · 끊김이 안 되는 까닭: *"interacting nodes are re-calculated on each time step and carry no history"* | p.14 (카드 §11) | [본문] | 우회 = 균열 입자가 견인력 법칙을 들고 다니기 (인용만)

## m — 받아들일 통찰
- [m] nairn2013_mpm_imperfect_interfaces_multimaterial_traction_normals | **법선 시험을 먼저**: 겹이음 계면을 칸 가운데에 두고 계산한 법선으로 강성 ÷ 해석해를 잰다 (틀리면 8 배까지 벌어짐) | 단계 2 · 후보 A′ | Fig. 11 · 카드 §10-4 · 식은 §5-7 | [판독 · 카드 산술]
- [m] 같은 카드 | **함정**: 부피로 끝 노드를 거르는 처방은 끝이 한두 곳인 시편에서만 보였다.  가루에서는 덜 찬 접촉 노드가 많아 먼저 시험해야 한다 | 후보 A′ · 단계 0 | 카드 §10-3 | [카드 해석]
- [m] 같은 카드 | **힘과 에너지를 함께 적는다**: 같은 1/D 10⁻⁶ 에서 평균 응력 +1 % ↔ 에너지 +53 % | U6 · 단계 2 | Fig. 12 · 13 · 카드 §4-F | [판독]

## n — 논문 에이전트 후보
- [n] Nairn, J. A. (2009): Analytical and numerical modeling of r curves for cracks with bridging zones. Int. J. Fract., vol. 155, pp. 167–181. | b · l (단계 6) — 균열면에 응집 견인력 법칙을 싣는 MPM (p.1) · 이력까지 담는지는 원문을 봐야 함 · 카드 §16 | 카드 없음
- [n] Hashin, Z. (1991): Thermoelastic properties of particulate composites with imperfect interface. Journal of the Mechanics and Physics of Solids, vol. 39, no. 6, pp. 745–762. | f · m (흐름 밖: 계면 강성이 있는 복합재의 탄성) — 구 + 계면 강성의 해석해 · 카드 §16 | 카드 없음

## 카드 문제
없음 (새 카드).  원문의 어긋남은 카드 §14 에 적었다.
