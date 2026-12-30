# 배치 481 정독 근거 (한 편 · 2026-12-30 · 소듐 이온전지 축 SIB-32)

대상: `stottmeister2024_propylene_oxide_formation_alkali_metal_gas` · SIB-32 (PC 에서 프로필렌 옥사이드가 나오는 길 · 소듐 금속 담금 · 판 계산)
서지: Daniel Stottmeister · Leonie Wildersinn · Julia Maibach · Andreas Hofmann · Fabian Jeschull · Axel Groß, *Unraveling Propylene Oxide Formation in Alkali Metal Batteries*, *ChemSusChem* 17 (2024) e202300995 · DOI 10.1002/cssc.202300995

담금 실험과 판 계산을 묶은 논문이다 — DEM 0 · MPM 0 · 가압 0 (글 속의 '압력' 은 셀 안 기체의 압력). 질문 a–l 은 이 배치에 없다 (소듐 축).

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

- [m] `stottmeister2024_propylene_oxide_formation_alkali_metal_gas` (Stottmeister et al. 2024 ChemSusChem) | 반응 에너지 표는 흡착 에너지와 기준 상태의 반응 에너지로 열역학 고리를 닫아 보고 싣는다: 이 논문의 표 2 는 스무 단계 가운데 열셋이 0.06 eV 안에서 닫히고 일곱이 0.41–2.56 eV 어긋나며, 기전의 핵심 칸 (NaCl(100) a) 의 고리 닫기 −2.56 eV) 이 되셈으로는 0.00 이다 (카드 산술 · 까닭은 원문에 없고, 표 1 의 구조가 저절로 PO 로 닫혔다는 읽기도 가능하나 확인 자료 없음) → 우리 덩어리 계산도 용매화 에너지와 기체 반응 에너지로 같은 점검을 한다 | 흐름 밖: SIB 물음 1 (액체 전해질 환원) 의 표 짜기 | p.3 표 1 · p.6 표 2 · 카드 §4-4
- [m] 같은 카드 | 화살표가 잇는 두 상태가 같은 표면 · 같은 용매 위인지 적는다: 그림 12 의 −2.6 eV 는 Na 위 조각 → NaCl 위 PO 를 잇지만 값은 NaCl(100) 한 면의 것이고, 조각을 Na(100) 에서 NaCl(100) 로 옮기는 몫까지 넣으면 두 끝의 차는 +1.35 eV 다 (카드 산술 · 소듐이 소금으로 바뀌며 내놓는 에너지는 안 넣음). 저자는 염소화가 조각을 불안정하게 만든다고 적었으나 그 에너지는 셈하지 않았다 | 흐름 밖: 반응 경로 그림 읽는 법 | p.6–7 그림 12 · 카드 §4-6
- [m] 같은 카드 | 산물로 가는 길마다 전자 수를 적는다: 저자의 길은 알짜로 PC + CO + 2 Na → PO + Na₂CO₃ + C (CO 가 이미 있다고 보면 전자 둘 · 카드 산술) 이고, 탄산염이 떨어지며 고리가 닫히는 몫만 보면 전자 0 이다 → 2 Na⁺ 가 붙은 알콕사이드–카보네이트가 한 걸음에 PO + Na₂CO₃ 로 닫히는 길도 함께 푼다 (한 걸음 길은 원문에 없음 · 카드 해석) | 흐름 밖: SIB 물음 1 의 반응식 | p.5–6 그림 11 · 카드 §4-1 · §7
- [m] 같은 카드 | XPS 는 절대 자리보다 같은 시료 안의 간격으로 맞댄다: 탄산염 O 1s − C 1s 는 글 241.8 · 네 시료의 그림에서 241.7–241.9 eV (판독) 로 모이는데 탄산염 C 1s 의 절대 자리는 0.35 eV 움직인다 (판독 · 탄화수소 285.0 보정) | 흐름 밖: SIB 물음 3 (XPS 계산과 실험의 대조) | p.7–8 그림 13 · 카드 §4-9

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 카드 없음 — papers/ 목록 · wishlist · 받을 목록 47 편 12-30 확인)

- [n] [35] A. Hofmann, Z. Wang, S. P. Bautista, M. Weil, F. Müller, R. Löwe, L. Schneider, I. U. Mohsin, T. Hanemann, Data in Brief 2022, 40, 107775. | m (PO · H₂ · CO 검출의 원자료 · 그림 S24)
- [n] [25] A. Hofmann, Z. Wang, S. P. Bautista, M. Weil, F. Müller, R. Löwe, L. Schneider, I. U. Mohsin, T. Hanemann, Electrochim. Acta 2022, 403, 139670. | m (소듐 금속 + 전해질 기체 실험의 절차)
- [n] [33] D. Stottmeister, A. Groß, Batteries & Supercaps 2023, 6, e202300156. | m (PC 가 CO 를 내는 길 · 과염소산 분해의 앞 계산)
- [n] [41] R. Mogi, M. Inaba, Y. Iriyama, T. Abe, Z. Ogumi, J. Power Sources 2003, 119–121, 597, selected papers presented at the 11th International Meeting on Lithium Batteries. | m (리튬 · 과염소산염에서 나온 에틸렌 옥사이드와 다른 기전)
- [n] (낮음) [53] L. Xing, C. Wang, W. Li, M. Xu, X. Meng, S. Zhao, J. Phys. Chem. B 2009, 113, 5181. | m (PC → PO + CO₂ 를 제안한 계산)

## 카드 문제

새 카드다. 다른 카드의 틀린 곳은 찾지 못했다. 원문 문제 13 묶음은 카드 §9 (결론을 좁혀 읽을 것 ①–④ · 값을 옮길 때 조심 ⑤–⑫ · 오타 수준 ⑬).
