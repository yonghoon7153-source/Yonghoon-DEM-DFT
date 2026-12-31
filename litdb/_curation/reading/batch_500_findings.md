# 배치 500 정독 근거 (한 편 · 2026-12-31 · 소듐 이온전지 축 SIB-51)

대상: `amin2026_distilled_mlip_uma_na_electrolyte_ion_transport` · SIB-51 (Na⁺ 둘레 · 공개 MLIP 를 증류한 전해질 분자동역학)
서지: Amin, I.; Jian, Y. (공동 1저자); Kumar, N.; Zhang, C.; Lai, J.; Mezerkor, C. S.; Melemed, A. M.; Thurston, J. R.; Dasgupta, N. P.; Bazak, J. D.; Crumlin, E. J.; Blau, S. (교신); Krishnapriyan, A. S. (교신), *Distilling Large-Scale Machine Learning Interatomic Potentials to Predict Long-Timescale Electrolyte Transport Properties*, arXiv:2610.39513v1 [physics.chem-ph] (2026-10-29 · 동료심사 전) · DOI 10.48550/arXiv.2610.39513

MLIP 분자동역학과 액체 실험 (밀도 · 점도 · 확산 · 전도도) 이다 — DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 이 배치에 없다 (소듐 축).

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

- [m] `amin2026_distilled_mlip_uma_na_electrolyte_ion_transport` (Amin et al. 2026 arXiv) | 큰 퍼텐셜의 라벨만으로 염–용매 짝마다 작은 퍼텐셜을 만들어 41 배 빠르게 20 ns × 4 를 돌렸다 (농도마다 4,000 장면 · 학습 8.7–21.8 시간 · 인쇄값). 절반을 0.1 Å 흔들어야 하고, 빼면 두 계 모두 1 ns 안에 상자가 날아가는데 검증 집합의 힘 오차는 오히려 더 작다 (같은 검증 장면인지는 미기재) → 힘 오차만으로 궤적의 안정을 믿지 않는다 | 흐름 밖: SIB 물음 2 (긴 분자동역학의 비용과 학습법) | p.7 · p.21 · 표 S3 · S4 · 카드 §3-2 · 3-6
- [m] 같은 카드 | 학생은 선생의 치우침을 물려받는다: 밀도가 실험보다 6–15 % 높고 점도가 기하 평균 2.1 배다 (인쇄값). 저자는 밀도가 까닭일 것 같다 ("likely") 면서 증명은 아니라고 적는다. 카드가 용매로 나누면 밀도 초과는 비슷한데 PC 에서 점도가 가장 많이 틀린다 (2.9–4.8 배 · 카드 산술). 점도가 밀도에 예민한 정도는 용매마다 다르다고 저자가 적었고 PC 의 값은 없다 → 밀도의 몫은 실험 밀도에 묶은 대조 계산으로 가른다 | 흐름 밖: 증류한 퍼텐셜의 검증법 (고체 전해질의 확산에도 같다) | p.5 · p.37 · 표 S7 · S10 · 카드 §4-2 · 4-3 · §9 ③
- [m] 같은 카드 | 부피로 분자 수를 정하면 평형 뒤 '1 M' 이 1.19–1.32 M 이 된다 (인쇄값). 이 논문은 용매를 더 넣어 고친 뒤 이송을 셈했지만 밀도 표와 g(r) 은 고치기 전 상자의 것이다 (표에 말이 없음 · 카드 산술로 확인) → 상자를 평형시킨 뒤의 농도를 늘 함께 적는다 | 흐름 밖: 액체 상자의 조성 점검 | p.16–17 · 표 S1 · S7 · 카드 §4-2 · §9 ①
- [m] 같은 카드 | 전도도 하나가 맞아도 까닭이 맞는 것은 아니다: 1 M NaPF₆/DME 의 0.98 배는 느린 확산 (0.63 배) 과 약한 이온 묶임 (1.56 배) 이 서로 지운 값이다 (카드 산술 · 전도도의 표준 편차 25 % · 되풀이 넷). 네른스트–아인슈타인 값과 이온성을 나눠 싣는다 | 흐름 밖: 전도도 검증법 (이온끼리의 상관) | 표 S8 · S10 · 식 S13 · 카드 §4-4
- [m] 같은 카드 | 필요한 길이는 양마다 다르다: 1 M PC 에서 이온 확산은 figure-read ≈ 15–16 ns, NaPF₆/PC 의 전도도는 16–19 ns 에 걸쳐서야 자기 20 ns 값의 ±5 % 에 든다 (1 M TEGDME 둘은 18 ns 에도 0.93 · 0.90) (그림 S10 판독 · 자기 값으로 나눈 것이라 하한) | 흐름 밖: 분자동역학의 길이 정하기 | p.42 · 카드 §4-6

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 카드 없음 — papers/ 목록 · wishlist · 받을 목록 55 편 12-31 확인)

- [n] (8) K. D. Fong, H. K. Bergstrom, B. D. McCloskey, and K. K. Mandadapu, Transport phenomena in electrolyte solutions: Non-equilibrium thermodynamics and statistical mechanics, AIChE Journal 66, e17091 (2020). | m (이온끼리의 상관까지 넣은 전도도와 운반율의 정의)
- [n] (36) X. Wang and B. Cheng, Distilling latent electrostatics from foundation machine learning interatomic potentials (2026), arXiv:2606.15001. | m (정전기 몫까지 옮기는 증류)
- [n] (SI 12) M. J. P. Comuñas, A. Baylaucq, C. Boned, and J. Fernández. High-pressure measurements of the viscosity and density of two polyethers and two dialkyl carbonates. International Journal of Thermophysics, 22(3):749–768, 2001. | m (사슬 카보네이트의 점도가 밀도에 얼마나 예민한가)
- [n] (37) M. Kim, S. Kim, J.-Y. Jung, M. Y. Ha, and W. B. Lee, Density diversity in training data governs thermodynamic transferability of machine learning interatomic potentials, arXiv preprint arXiv:2605.05733 (2026). | m (학습 자료의 밀도 폭과 액체 밀도)

## 카드 문제

새 카드다. 이웃 카드의 틀린 곳은 찾지 못했다. 카드 11 의 되셈 (1 M 상자의 Na⁺ 17 개 · 용매 수) 이 이 논문의 표 S1 로 확인됐다 (0.5 M LiPF₆/DME 는 9 쌍 · 그 카드는 "여덟 개쯤"). 원문 문제 14 묶음은 카드 §9 (결론의 범위가 바뀌는 것 ①–⑥ · 값을 옮길 때 조심 ⑦–⑬ · 오타 수준 ⑭).
