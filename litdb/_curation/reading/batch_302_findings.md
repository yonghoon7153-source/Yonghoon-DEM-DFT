# batch 302 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-22 · Zn 트랙 Zn-30)

대상: `cao2025_zncl2_neural_network_potential_md_solvation` · Zn-30 (Zn 배터리 축 · 2 순위 F1 'ZnSO₄ 용액 · 고분자 계면 MD' — 실제 계는 ZnCl₂ 용액)
서지: Cao (Chuntian), Kingan, Hill, Kuang, Wang, Zhang, Carbone, van Dam, Yoo, Yan, Takeuchi (E. S.), Takeuchi (K. J.), Wu, Abeykoon, Marschilok (교신), Lu (교신), *Resolving the Solvation Structure and Transport Properties of Aqueous Zinc Electrolytes from Salt-in-Water to Water-in-Salt Using Neural Network Potential*, *PRX Energy* 4 (2025) 023004 · DOI 10.1103/PRXEnergy.4.023004

DEM 질문 (a–l) 은 카드에 없음 (Zn 축) · m · n 은 '흐름 밖: Zn 트랙' 으로 적는다.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음.

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음.

## c — 항복·경도·크리프와 환산

이 배치에 없음.

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음.

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음.

## g — 2D → 3D 전이

이 배치에 없음.

## h — DEM 에서 FE · MPM 으로 넘긴 선례

이 배치에 없음.

## i — 복합 양극 (AM + SE) 의 압력별 기공

이 배치에 없음.

## j — 카드가 스스로 적은 한계 가운데 가압 · 탈압과 닿는 것

이 배치에 없음.

## k — DEM 의 한계

말 없음 (Zn 축).

## l — 소성변형이 왜 어려운가

말 없음 (Zn 축).

## m — 받아들일 통찰

- [m] `cao2025_zncl2_neural_network_potential_md_solvation` (Cao et al. 2025 PRX Energy) | SCAN-DFT 951 장으로 배운 신경망 힘이 1,600 원자 · 100 ns 를 돈다 (힘 RMSE 72 meV/Å) — 원소가 Zn · Cl · O · H 뿐이라 모델은 못 쓰고, 검증 순서 (힘 · 물 g(r) · 밀도 · Zn–O · 배위수 · D) 를 우리 검증 카드로 옮긴다 | 흐름 밖: Zn 트랙 허브 §2 MD 길 (나) | SI p.1–3 · 원자료 · 카드 §3-2 · §8
- [m] 같은 카드 | 용액 속 Zn–O 2.06 Å · 물만 있는 껍질의 배위수 5.97 (묽을 때) — 첫 점검의 상식 범위 | 흐름 밖: Zn 트랙 §4 첫 검증 | p.4 · 표 S1 (배위수는 카드 산술) · 카드 §5-1 · §5-2
- [m] 같은 카드 | 1.85 m 에서도 Zn²⁺ 의 41 % 에 Cl⁻ 가 붙고, Cl⁻ 가 둘 이상이면 네 배위가 가장 많다 — 교환 식의 출발종과 배위수 6 고정을 한계로 적는다 (몫은 ZnSO₄ 로 안 옮김) | 흐름 밖: Zn 트랙 §2 ① | 표 S1 · 카드 §5-2
- [m] 같은 카드 | 실험실 좌표의 t₊ 0.27 (30 m) 은 물 기준으로 −0.77 ± 0.33 이다 (운동량 보존으로 바꿈 · 카드 산술 · 부호까지만) — 수송수는 좌표를 적지 않으면 견줄 수 없다 | 흐름 밖: Zn 트랙 MD 길 · 채정 Fig 2 수송수 | 그림 6a · SI p.11 · 카드 §4-2
- [m] 같은 카드 | 쌓은 배위수 (그림 S3) 와 껍질 표 (표 S1) 의 Cl⁻ 수가 묽은 쪽에서 0.41 ↔ 0.30 · 1.07 ↔ 0.85 로 다르다 — 궤적을 바꾸면 이쯤 흔들린다고 보고 되풀이마다의 값과 교환 횟수를 싣는다 | 흐름 밖: Zn 트랙 MD 길 | 그림 S3 판독 · 카드 §9-⑥ · ⑦

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 확인 = papers/ grep 2026-12-22 · 없음)

- [n] [55] C. Zhang, S. Yue, A. Z. Panagiotopoulos, M. L. Klein, and X. Wu, Dissolving salt is not equivalent to applying a pressure on water, Nat. Commun. 13, 822 (2022) | m (같은 방식의 NaCl 용액 · 물 g(r) 기준) | litdb 카드 없음
- [n] [65] C. Fang, A. Mistry, V. Srinivasan, N. P. Balsara, and R. Wang, Elucidating the molecular origins of the transference number in battery electrolytes using computer simulations, JACS Au 3, 306 (2023) | m (수송수의 좌표 선택) | litdb 카드 없음
- [n] [21] D. Dhakal et al., The evolution of solvation symmetry and composition in Zn halide aqueous solutions from dilute to extreme concentrations, Phys. Chem. Chem. Phys. 25, 22650 (2023) | m (껍질 몫의 X 선 흡수 대조) | litdb 카드 없음
- [n] [29] N. Rampal et al., Local molecular environment drives speciation and reactivity of ion complexes in concentrated salt solution, J. Mol. Liq. 340, 116898 (2021) | m (측정으로 고친 Zn 고전 역장 · MD 길 (가)) | litdb 카드 없음

## 카드 문제

없음 (새 카드). 원문 문제 11 건은 카드 §9.
