# 배치 406 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-322)

카드 = `hayakawa2022_se_am_composite_particles_dry_coating_surface_morphologies` (원문 = 본문 9 쪽 + SI 2 쪽 (Fig. S1 · S2) · 크롭 34 = 그림 10 + 표 2 + 패널 확대 2 + 근거 문단 20 · 판독 원자료 547 행).
서지 (k · l 인용용) = Hayakawa E., Nakamura H., Ohsaki S., Watano S., *Characterization of solid-electrolyte/active-material composite particles with different surface morphologies for all-solid-state batteries*, Adv. Powder Technol. 33 (2022) 103470, DOI 10.1016/j.apt.2022.103470.
재료 = NCM523 (LiNbO₃ 1 wt%) + Li₆PS₅Cl · 도전재 없음.  실험만이고 계산은 없다.  시료 = 막자 혼합 · 1 분 코팅 (막 + 낱알) · 5 분 코팅 (이어진 막).

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음 (성형압 180 · 360 MPa 만 · 누른 채인지 뺀 뒤인지 적혀 있지 않음).

## c — 항복 · 경도 · 크리프
이 배치에 없음 (*"relatively hard and brittle"* NCM · *"relatively soft and ductile"* SE 라는 서술만 · p.6).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
- [d] hayakawa2022_se_am_composite_particles_dry_coating_surface_morphologies | 360 MPa 막자 전극에서만 깨진 NCM 을 화살표로 표시하고, 코팅한 것에서는 *"suppressed"* 라 적는다. 까닭 (껍질이 응력을 풀어 줌) 은 Nakamura 2020 의 인용이고 하중 몫은 재지 않았다 | p.6 · Fig. 6 (카드 §3-3) | [본문] 정성 | 단면 사진 조건마다 한 장

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음 (단면 사진과 2D 모식만).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.  180 → 360 MPa 에 빈틈이 준다는 서술 (p.5) 과 단면 사진만 있다.

## j — 스스로 적은 한계 중 가압 · 탈압과 닿는 것
이 배치에 없음 (한계 절이 없다).

## k — DEM 의 한계
- [k] hayakawa2022_se_am_composite_particles_dry_coating_surface_morphologies | **말 없음** (계산을 하지 않는다) | 카드 §10 | — | —

## l — 소성변형이 왜 어려운가
- [l] hayakawa2022_se_am_composite_particles_dry_coating_surface_morphologies | **말 없음.**  소성이 하는 일의 서술만: SE 낱알이 NCM 에 붙은 뒤 변형하고 합체해 막이 된다 (*"deformed and coalesced with each other by an external mechanical force and energy"*) | p.4 (카드 §3-1) | [본문 · Nakamura 2020 과 Sakuda 2013 인용] | 문턱 (힘 · 에너지) 없음

## m — 받아들일 통찰
- [m] hayakawa2022_se_am_composite_particles_dry_coating_surface_morphologies | **껍질 출발 상태는 하나가 아니다**: 같은 장치 · 같은 투입에서 1 분은 막 + 낱알, 5 분은 이어진 막이고, 360 MPa 의 σ_e 가 막자의 0.29 ↔ 0.17 배로 갈린다.  단계 7: 피복률과 함께 "막으로 간 SE 의 몫" 을 따로 둔다 | p.4 · Fig. 4 · 5 (카드 §3-2 · 8) | [본문 정성 + 판독] | 몫은 재지 않았다
- [m] 같은 카드 | **결과 전 대조 항목 (차례만)**: 코팅 ÷ 막자의 σ_e 가 180 → 360 MPa 에서 1 분 0.15 → 0.29, 5 분 0.052 → 0.17 로 오른다.  막자에는 SE 뭉치가 있어 우리 무작위 침대 (고른 혼합) 와 분모가 같지 않다.  단계 7 | Fig. 5 (카드 §3-2 · 13) | [판독 + 카드 산술] | 되풀이 수와 오차 없음
- [m] 같은 카드 | **함정 — 꼴과 SE 양의 교락**: 순 SE 가 11.6 ↔ 9.9 wt% 로 함께 바뀐다.  σ_ion 비 1.32 (360 MPa) 에는 조성 차의 몫이 섞여 있을 수 있고 (부피분율의 1–2 제곱이면 1.14–1.30), 압력 배수의 차 (2.9 ↔ 2.1) 는 조성만으로 설명하기 어렵다 (되풀이 산포는 모름).  σ_e 의 차는 조성과 반대 방향이라 꼴의 몫으로 읽힌다 (기공은 재지 않음).  단계 0 | Table 1 · Fig. 5 (카드 §4-2) | [카드 산술 · 지수는 가정] | 저자는 두 값이 비슷하다고 본다
- [m] 같은 카드 | **함정 — 기준 시료**: 이 논문의 막자 σ_ion (360 MPa · SE 11.0 wt%) 은 같은 그룹의 막자 (12.2 wt% · 2.20 ± 0.70) 의 0.31 배다.  코팅의 이득은 기준이 얼마나 잘 섞였는지와 함께 적는다.  흐름 밖: 믹싱 · 실험과의 대조 | 카드 §4-1 | [판독끼리] | 까닭은 원문에 없다

## n — 논문 에이전트 후보
- [n] H. Masuda, K. Matsushita, D. Ito, D. Fujita, N. Ishida, Dynamically visualizing battery reactions by operando Kelvin probe force microscopy, Commun. Chem. 2 (2019) 140. (원문 참고 36 그대로) | 흐름 밖 — 충전과 방전에서 활물질의 전위 분포가 다르다는 근거의 원전 · 카드 §4-5 · 16 | papers/ 파일 없음 · wishlist 에 없음

## 카드 문제
- 새 카드라 카드 문제는 없다.  원문 문제는 카드 §12 에 무게별로 적었다 (옮길 때 결론이 바뀜 1 · 값을 옮길 때 조심 9 · 오타 수준 4).
- 이 논문을 "카드 없음" 으로 적은 줄 다섯이 낡았다: `hayakawa2022_high_shear_mixer_…` 329 · `hayakawa2023_…` 312 · `bazzoun2026_resonant_…` 193 · `kawaguchi2023_…` 287 · `nakamura2023_…` 399.
- `bazzoun2026_resonant_…` 193 · 359 줄은 이 논문을 "연속 코팅은 전자 퍼콜레이션을 막는다" 의 원전으로 적는다.  원문은 NCM–NCM 접촉 넓이가 줄어 σ_e 가 낮아진다고 적고 (360 MPa 0.17 배 · 180 MPa 0.052 배 [판독]), 퍼콜레이션이 끊긴다고는 적지 않는다.
