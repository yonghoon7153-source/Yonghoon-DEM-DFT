# 배치 501 정독 근거 (한 편 · 2026-12-31 · 소듐 이온전지 축 SIB-52)

대상: `batatia2026_mace_polar_1_electrostatic_foundation_mlip` · SIB-52 (장거리 정전기가 든 분자용 공개 MLIP · 카보네이트 일곱의 순수 밀도)
서지: Batatia, I.; Baldwin, W. J.; Kuryla, D.; Hart, J.; Kasoar, E.; Elena, A. M.; Moore, H.; Gawkowski, M. J.; Shi, B. X.; Kapil, V.; Kourtis, P.; Magdău, I.-B.; Csanyi, G., *MACE-POLAR-1: A Polarisable Electrostatic Foundation Model for Molecular Chemistry*, arXiv:2602.19411v1 (2026-02-23 · 동료심사 전) · DOI 10.48550/arXiv.2602.19411

분자 자료로 배운 퍼텐셜의 벤치마크와 액체 분자동역학이다 — DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 이 배치에 없다 (소듐 축).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (소듐 축).

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (소듐 축).

## c — 항복·경도·크리프와 환산

이 배치에 없음 (소듐 축).

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음 (소듐 축).

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음 (소듐 축).

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음 (소듐 축).

## g — 2D → 3D 전이

이 배치에 없음 (소듐 축).

## h — DEM 에서 FE · MPM 으로 넘긴 선례

이 배치에 없음 (소듐 축).

## i — 복합 양극 (AM + SE) 의 압력별 기공

이 배치에 없음 (소듐 축).

## j — 카드가 스스로 적은 한계 가운데 가압 · 탈압과 닿는 것

이 배치에 없음 (소듐 축).

## k — DEM 의 한계

이 배치에 없음 (소듐 축).

## l — 소성변형이 왜 어려운가

이 배치에 없음 (소듐 축).

## m — 받아들일 통찰

- [m] `batatia2026_mace_polar_1_electrostatic_foundation_mlip` (Batatia et al. 2026 arXiv) | 한 모델의 치우침이 용매의 갈래마다 다르다: L 의 순수 밀도는 고리형 카보네이트 넷에서 −1.1 ~ +3.0 %, 사슬형 셋에서 +9.4 ~ +10.9 % 다 (표 VII 의 카드 산술 · 오차 막대 없음 · 까닭은 원문에 없음). UMA-S 는 일곱 모두 +7.7–11.4 % 다 (순수 PC 는 여기 +8.9 ↔ `kumar2026_omol25_…` 의 +4.9 %) → 섞은 용매는 평균 오차로 어림하지 않고 상자마다 밀도와 평형 뒤 농도를 잰다. 순수 밀도가 맞는 것을 용매화의 근거로 쓰지 않는다 | 흐름 밖: SIB 물음 2 (액체 상자의 모델 고르기) | p.17–18 · p.45 · 카드 §4-1 · 7
- [m] 같은 카드 | 이웃을 6 Å 까지만 보는 모델은 기체 NaCl 을 떼면 6 Å 너머가 평평하다: 20 Å 에서 UMA-S 가 DFT 보다 29 kcal/mol 얕고 L 은 1.7 이다 (figure-read ≈). 받는 넓이가 66 Å 인 UMA-M 도 같다 (사이에 원자가 없음 · 카드 해석). 액체와 NaPF₆ 에서 얼마인지는 없다 → 우리 이온쌍을 진공에서 떼어 보는 싼 시험의 본보기 | 흐름 밖: 장거리 끌림의 시험법 (고체 전해질의 퍼텐셜에도 같은 물음) | p.11–12 · 그림 3d · 카드 §4-3
- [m] 같은 카드 | 전체 전하를 모든 원자에 붙는 표지로만 받는 모델은 물속 Cl₂ 와 Fe 의 시험에서 전하를 알맞은 곳에 못 두었다 (MACE-OMOL 은 Fe 에서 중간): 물속 FeCl₂ 에 +1 을 주면 UMA-S 의 Fe–O 가 FeCl₂ (0) 과 같다. 전하 0 의 두 상자는 가른다. M · L 은 전하를 알맞은 곳에 두지만 Fe²⁺–O 첫 봉우리는 figure-read ≈ 1.98 Å 로 실험 띠 (2.0–2.2) 의 아래 끝이고, 작은 분자 전자 친화도의 오차는 UMA 와 비슷하다 (figure-read ≈). 전하 자리를 본 시험에 유기 분자와 소듐 전해질은 없다 → 전자를 더하는 계산 앞에 떨어진 두 덩어리 시험을 둔다 | 흐름 밖: SIB 물음 1 (전하를 띤 상자) | p.18–20 · 그림 9 · 10 · 카드 §4-4 · §9 ③
- [m] 같은 카드 | 실험에 맞춘 상수가 든 전위표는 '상수만으로 얼마나 맞나' 와 함께 읽는다: 물속 M²⁺/M³⁺ 다섯 짝의 평균 절대 오차가 M 0.645 · L 0.591 V 인데, 다섯을 모두 실험 평균으로 찍어도 0.82 V 다 (카드 산술). 표 끝 줄의 인쇄값은 다섯 값에서 나오지 않는다 → 절대 전위로 옮기지 않는다 | 흐름 밖: 벤치마크 표 읽는 법 | p.21–22 · 표 IV · 카드 §4-6 · §9 ②

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 카드 없음 — papers/ 목록 · wishlist · 받을 목록 55 편 12-31 확인)

- [n] (80) J. L. Weber, R. D. Guha, G. Agarwal, Y. Wei, A. A. Fike, X. Xie, J. Stevenson, K. Leswing, M. D. Halls, R. Abel, and L. D. Jacobson, Efficient long-range machine learning force fields for liquid and materials properties (2025), arXiv:2505.06462 [physics.chem-ph]. | m (액체 62 가지의 실험 밀도와 처음 구조)
- [n] (86) I.-B. Magdău, D. J. Arismendi-Arrieta, H. E. Smith, C. P. Grey, K. Hermansson, and G. Csányi, Machine learning force fields for molecular liquids: Ethylene carbonate/ethyl methyl carbonate binary solvent, npj Computational Materials 9, 146 (2023). | m (섞은 카보네이트 액체의 MLIP)
- [n] (31) S. Gong, Y. Zhang, Z. Mu, Z. Pu, H. Wang, X. Han, Z. Yu, M. Chen, T. Zheng, Z. Wang, L. Chen, Z. Yang, X. Wu, S. Shi, W. Gao, W. Yan, and L. Xiang, A predictive machine learning force-field framework for liquid electrolyte development, Nature Machine Intelligence 7, 543–552 (2025). | m (액체 전해질용 퍼텐셜의 틀)
- [n] (22) E. Kocer, R. El Haouari, C. Dellago, and J. Behler, Machine learning potentials for redox chemistry in solution (2024), arXiv:2410.03299 [physics.chem-ph]. | m (산화수의 자리를 묻는 시험의 원전)
- [n] (17) B. Cheng, Latent ewald summation for machine learning of long-range interactions, npj Computational Materials 11, 10.1038/s41524-025-01577-7 (2025). | m (전하 라벨 없는 장거리 항)

## 카드 문제

새 카드다. 이웃 카드의 틀린 곳은 찾지 못했다. `fasching2026_pet_sol_…` 의 재인용 (L 의 EC · EMC 밀도 오차) 은 표 VII 과 맞는다. 같은 UMA-S-1P1 로 돌린 순수 PC 의 밀도가 `kumar2026_omol25_…` (+4.9 %) 과 이 논문 (+8.9 %) 에서 갈리고 까닭은 원문에 없다. 원문 문제 11 묶음은 카드 §9 (결론의 범위가 바뀌는 것 ①–③ · 값을 옮길 때 조심 ④–⑩ · 오타 수준 ⑪).
