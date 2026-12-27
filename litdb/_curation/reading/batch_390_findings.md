# 배치 390 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-306)

카드 = `lemiale2010_mpm_ecap_large_plastic_strain_sharp_corner_contact_normals` (원문 = 출판본 PDF 26 쪽 · Fig. 1–14 · Table 1 · 식 1–10 · 보충 자료를 부르지 않음 · 크롭 45 = 그림 14 + 표 1 + 식 10 + 근거 문단 20).
서지 (k · l 인용용) = Lemiale V., Nairn J., Hurmane A., *Material Point Method Simulation of Equal Channel Angular Pressing Involving Large Plastic Strain and Contact Through Sharp Corners*, CMES 70(1) (2010) 41–66, DOI 10.3970/cmes.2010.070.041.
⚠ 재료 = **구리 덩이 하나 ↔ 멈춘 강체 벽** · 2D 평면변형 · 마찰 0 · 가루 없음 · 하중을 내리는 계산 없음.  쪽 = 인쇄 쪽 (PDF 쪽 + 40).

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음 (누르개는 한 방향으로만 간다).

## c — 항복 · 경도 · 크리프
- [c] lemiale2010_mpm_ecap_large_plastic_strain_sharp_corner_contact_normals | 구리 입력값: E 124 GPa · ν 0.33 · σ₀ = 260 (0.013 + ε_p)^0.37 MPa · 완전 소성 400 MPa | Table 1 · 식 10 · p.50 (카드 §3-1) | [본문] | 잰 값이 아니라 입력값 · LPSCl 에 옮기지 않음

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
- [f] lemiale2010_mpm_ecap_large_plastic_strain_sharp_corner_contact_normals | **기존 접촉이 안 된 까닭** = 대부분 법선 찾기 (변형체 자신의 질량 기울기) | p.43 · 47 · 54 (카드 §0) | [본문] | *"mostly"* · 닿음 판정의 몫은 나누지 않음
- [f] 같은 카드 | **새 법선** = 부피 기울기가 큰 쪽 하나를 둘이 씀 · 강체 쪽에 R_b = 10 | 식 8 · 9 · p.48 (카드 §5-1) | [본문] | 견준 값은 1 과 10 둘 · 부호를 뒤집을 쪽은 원문에 없음
- [f] 같은 카드 | **닿음** = 다가옴 그리고 모은 위치 차 < 0.8 칸 (GIMP) | 식 3 · p.46 (카드 §5-2) | [본문] | 0.8 을 얻은 계산과 시험은 싣지 않음
- [f] 같은 카드 | **법선 셋의 비교**: 틈 A / 틈 B = 기존 0 / 13.6 · R_b 1 6.0 / 3.8 · R_b 10 8.5 / 0.25 mm² | Fig. 6 (카드 §4-B) | [판독] | 겉이 번진 색 그림 (R_b 10 의 틈 B 는 물질점 그림에서 약 0.6 · 유한요소 약 1.7) · Cu_sh · 50 ms · 원문에는 수가 없음
- [f] 같은 카드 | **격자 수렴**: 틈 A 는 MPM 2.0 → 0.4 mm 에서 5.3 → 10.9 (유한요소 0.3–0.8 mm 에서 12.4–12.9) · 고른 격자 (0.5 ↔ 0.6 mm) 에서 A −16 % · B −47 % (B 는 가장 고운 유한요소 0.3 mm 에 견주면 −10 % · 막대 겹침 · 유한요소도 수렴 전이라 MPM 오차로 옮기지 않음) · 저자는 B 가 둘 다 0.8–0.9 mm² 로 수렴한다고 적음 (p.54) | Fig. 5 (카드 §4-A) | [판독 → 카드 산술] | 재료 · Ψ 는 안 적힘 (Cu_sh · 1° 로 읽힘) · 힘과 변형률의 수렴은 없음
- [f] 같은 카드 | **해상도 비용**: 0.5 → 0.4 mm 에서 시간 2.5 배 · 틈 A 변화 4 % 이내 | p.54 (카드 §3-1) | [본문] | 절대 시간 없음

## g — 2D → 3D
이 배치에 없음 (모두 2D 평면변형 · 전이에 대한 말 없음).

## h — DEM → FE · MPM 넘김
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 스스로 적은 한계 (가압 · 탈압과 닿는 것)
- [j] lemiale2010_mpm_ecap_large_plastic_strain_sharp_corner_contact_normals | 마찰 없음 (유한요소가 마찰에서 수치 문제를 냄) · 완전 소성 + 날카로운 모서리에서 변형률 과대 · 유한 변형 소성 없음 | p.47 · 60–61 (카드 §10 · §14) | [본문] | 탈압이 없다는 것은 저자의 말이 아니라 이 카드가 본문 전체에서 확인한 것

## k — DEM 의 한계
- [k] lemiale2010_mpm_ecap_large_plastic_strain_sharp_corner_contact_normals | DEM 에 대한 말 없음 | 카드 §10 | [본문] | —

## l — 소성변형이 왜 어려운가
- [l] lemiale2010_mpm_ecap_large_plastic_strain_sharp_corner_contact_normals | 유한요소: *"a large distortion of the finite element mesh is expected in many instances; this distortion strongly affects the numerical predictions"* | p.42 (카드 §10) | [본문] | 우회 = 매번 새 격자를 쓰는 MPM
- [l] 같은 카드 | MPM 도 구성식이 유한 변형용이 아니면 *"expected to overestimate the strains and lose accuracy in strain and stress fields"* · *"This issue has nothing to do with MPM, but is just a limitation of NairnMPM software used in this work"* | p.61 (카드 §10) | [본문] | 고친 결과는 싣지 않음

## m — 받아들일 통찰
- [m] lemiale2010_mpm_ecap_large_plastic_strain_sharp_corner_contact_normals | **강체 상대의 접촉 법선은 강체 쪽에서 얻는다** (우리 AM 은 구라 중심에서 바로 셈) | 후보 A′-0 | Fig. 6 B → C · p.48 (카드 §9-2) | [본문 · 카드 해석]
- [m] 같은 카드 | **떨어진 넓이를 판 반력과 함께 격자 셋으로 낸다** (이 논문에서 틈 넓이는 격자마다 크게 달랐다 · 힘의 격자 수렴은 싣지 않아 어느 쪽이 더 민감한지는 모름) | 단계 0 · 후보 A′-0 | Fig. 5 (카드 §9-2) | [판독 · 제안]
- [m] 같은 카드 | **강체 모서리를 도는 완전 소성 덩이** = 해석값 (누르는 응력 2σ_y/√3 · 줄 각도 26.6°) 이 있는 단위 시험 | 단계 2 | 카드 §4-C · §9-4 | [카드 산술 · 26.6° 는 본문]
- [m] 같은 카드 | **함정**: 판에서 고정된 거리에서 힘을 재면 뒤로 갈수록 선이 다른 구간에 들어가 값이 처질 수 있다 (Ψ 20° −12 % · 45° −33 %) | 단계 0 | Fig. 11 · 12 (카드 §4-C) | [판독 · 까닭은 카드 해석]

## n — 논문 에이전트 후보
- [n] Wieckowski, Z. (2004): The material point method in large strain engineering problems. Computer Methods in Applied Mechanics and Engineering, 193, 4417-4438. | f · l — 큰 변형 공학 문제에서 MPM 이 쓸 만하다는 근거로 든 앞 논문 (p.42) · 카드 §15 | 카드 없음

## 카드 문제
- 틀린 곳은 보지 못했다.  서지의 저자 차례가 갈린다: `nairn2015_…` L665 · `nairn2018_…` L691 · `nairn2020_…` L562 는 Lemiale · Hurmane · Nairn (그 논문들의 참고문헌 그대로), 이 PDF 첫 쪽은 Lemiale · Nairn · Hurmane.
