# batch 330 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-22 · Zn 트랙 Zn-33)

대상: `ji2026_zncl2_effective_charge_scaling_force_field_md` · Zn-33 (Zn 배터리 축 · 2 순위 F4 · **프리프린트 (동료 심사 전) · SI 없음** · 전지 논문 아님)
서지: Dan Ji, Xiaolin Li, Yue Yu, "Concentration-Dependent Solvation Structure, Ion Association and Transport in Aqueous ZnCl₂ Electrolytes: A Self-Consistent Force-Field Study with Effective Charge Scaling", Research Square 프리프린트 (동료 심사 전) 2026-11-12 · DOI 10.21203/rs.3.rs-11472069/v1 · PDF 14 쪽 · SI 없음

고전 MD — DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 DEM · 가압 계획용이라 해당 없음 · m · n 은 '흐름 밖: Zn 트랙' 으로 적는다.

## a — 순수 SE의 압력별 기공 곡선

카드에 없음 (Zn 축).

## b — 탈압 때 되돌아오는 양과 측정법

카드에 없음 (Zn 축).

## c — 항복·경도·크리프와 환산

카드에 없음 (Zn 축).

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

카드에 없음 (Zn 축).

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

카드에 없음 (Zn 축).

## f — MPM 접촉·강체 결합·해상도

카드에 없음 (Zn 축).

## g — 2D → 3D 전이

카드에 없음 (Zn 축).

## h — DEM 에서 FE · MPM 으로 넘긴 선례

카드에 없음 (Zn 축).

## i — 복합 양극 (AM + SE) 의 압력별 기공

카드에 없음 (Zn 축).

## j — 카드가 스스로 적은 한계 가운데 가압 · 탈압과 닿는 것

카드에 없음 (Zn 축).

## k — DEM 의 한계

카드에 없음 (Zn 축).

## l — 소성변형이 왜 어려운가

카드에 없음 (Zn 축).

## m — 받아들일 통찰

- [m] `ji2026_zncl2_effective_charge_scaling_force_field_md` (Ji et al. 2026 Research Square 프리프린트) | 이온 전하를 줄일 때 이온 짝의 LJ 를 섞기 규칙에 맡기면 접촉 짝이 사라질 수 있다 (전하 0.90 배부터 1.5 → 0 %) → 우리 Zn²⁺–O(COO⁻ · SO₄²⁻) 도 배율을 바꾼 두 판에서 확인할 가설로 | 흐름 밖: Zn 트랙 허브 §2 MD 길 (가) | p.8 · Table 5 · 카드 §4-2
- [m] 같은 카드 | 전용 Zn–Cl 항이 있으면 유지된다는 다섯 값이 Zn 12 개의 정수 몫이고, 두 판의 물 모델이 그림 범례에서 다르다 → 대조 시험은 물 모델 · LJ 를 똑같이 두고 시작 구조를 둘로 | 흐름 밖: Zn 트랙 MD 대조 설계 | Fig. 6 · Table 5 · p.4 · 카드 §9 ① ②
- [m] 같은 카드 | Cl⁻ 의 첫 껍질 체류가 21–39 ns (카드 산술) 인데 묽은 쪽 생산은 20 ns → 생산 길이는 체류 시간을 먼저 재고 그 몇 배로 정한다 | 흐름 밖: Zn 트랙 MD 길이 | Table 6 · Fig. 7 · p.9 · 카드 §4-4

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 확인 = papers/ 파일 이름 2026-12-22 · 없음)

- [n] [18] Duboué-Dijon, E., Mason, P.E., Fischer, H.E., Jungwirth, P.: Hydration and ion pairing in aqueous Mg²⁺ and Zn²⁺ solutions: force-field description aided by neutron scattering experiments and ab initio molecular dynamics simulations. J. Phys. Chem. B 122, 3296–3306 (2018) | m (역장 원전 · 전용 항의 ε) | litdb 카드 없음
- [n] [13] Brahma, D., Avula, N.V.S., Balasubramanian, S.: Hydration environment of complexes and their dynamics in aqueous zinc chloride solutions. J. Phys. Chem. B 130, 6412–6421 (2026) | m (심사 거친 같은 주제 MD) | litdb 카드 없음
- [n] [15] Xu, Z., et al. (저자 13 명은 카드 §13): Study on the correlation between the microstructure and physical properties of ZnCl₂ aqueous solution. J. Phys. Chem. B 129, 2259–2270 (2025) | m (전도도 꼭대기 농도 확인) | litdb 카드 없음

## 카드 문제

없음 (새 카드). 원문 문제 13 건은 카드 §9. 다른 카드와의 대조: `cao2025_zncl2_neural_network_potential_md_solvation` 의 측정 전도도 꼭대기 3.5 m ↔ 이 원고 초록의 '실험 6 m 근처' — 원고 쪽 문제로 적었다.
