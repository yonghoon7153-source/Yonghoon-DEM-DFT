# 배치 490 정독 근거 (한 편 · 2026-12-31 · 소듐 이온전지 축 SIB-41)

대상: `roeder2017_multiscale_sei_film_growth_kmc_continuum` · SIB-41 (연속체 입자 모형과 격자 kMC 를 이어 SEI 가 자라는 것을 푼 틀)
서지: Röder, Braatz, Krewer, *Multi-Scale Simulation of Heterogeneous Surface Film Growth Mechanisms in Lithium-Ion Batteries*, *J. Electrochem. Soc.* 164 (2017) E3335–E3344 · DOI 10.1149/2.0241711jes

리튬 셀 (흑연 · EC · LiPF₆) 의 모형 논문이다 — DEM 0 · MPM 0 · 가압 0 · 실험 0. 질문 a–l 은 이 배치에 없다 (소듐 축).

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

- [m] `roeder2017_multiscale_sei_film_growth_kmc_continuum` (Röder et al. 2017 J. Electrochem. Soc.) | 두 규모를 잇는 꼴: 작은 쪽의 속도를 그대로 넘기지 않고, 전위와 두께에 대한 지수 꼴을 큰 쪽에 미리 심은 뒤 앞자리 λ 만 구간마다 고쳐 넘긴다 (Q = λ exp[(전위 항 − δĒ)/RT]). 내려가는 값은 표면 몫 넷과 전위, 올라가는 값은 평균 두께와 알짜 속도 셋이다. λ 가 바뀌는 만큼이 두 규모의 되먹임이다 (저자의 말) | 흐름 밖: 분자 계산 · kMC 의 결과를 연속체에 넘기는 법 | 식 17 · 18 · p.4–5 · p.9 · 카드 §3-4
- [m] 같은 카드 | 연속체에 DFT 장벽 하나만 넘기면 받는 쪽이 앞 계수를 고르게 된다. 여기서는 빌려 온 장벽 42.68 kJ/mol (Li⁺ 곁 EC · 참고 12 · 원 조건 미기재) 과 출처 없는 앞 계수 5 × 10¹² s⁻¹ 이 평탄역의 자리를 정하고, 장벽 1 kcal/mol 이 전위 0.087 V 와 같다 (α 0.5 · 이 반응 하나가 전류를 다 받을 때 · 카드 산술) | 흐름 밖: SIB 물음 1 의 값을 넘기는 표의 꼴 | 표 I · 식 14 · 카드 §4-4 · §3-5
- [m] 같은 카드 | 이 모형에서는 분해 산물의 자유 에너지 (μ⁰) 가 거꾸로 가는 속도에만 들어, 정확한 값을 넣어도 결과가 거의 안 움직인다 (카드 산술 · 참값이 평탄역보다 뚜렷이 높은 전위일 때 · 흡착 자리의 Li⁺ 값은 표면 몫을 거쳐 든다). 자유 에너지가 결과에 들게 하려면 전자가 드는 단계와 결합이 끊기는 단계를 두 줄로 갈라야 한다 (카드 해석) | 흐름 밖: 반응 줄을 나누는 법 | 식 16 · 표 II · 카드 §4-2 · Q2
- [m] 같은 카드 | 막 두께에 비례하는 전자 누설 장벽을 쓰면 끝 두께는 '고른 값' 의 역수로 정해지고 입자 크기 · 속도에는 로그로만 걸린다. 두 입자가 0 V 에서 figure-read ≈ 32 nm 로 모이는 것은 이 꼴의 결과다 (카드 산술). 누설 값은 저자가 "chosen to achieve a reasonable film thickness" 라고 적었다 | 흐름 밖: SEI 두께를 말하는 모형 문헌을 읽는 법 | 식 15 · 표 IV · p.4 · 그림 5 · 카드 §4-5
- [m] 같은 카드 | 격자 한 칸에 화학식이 몇 개인지 전하로 되셈한다. 여기서는 단위포 하나 (215.6 Å³) 에 Li₂CO₃ 를 하나만 담은 셈이라 (밀도 0.57 g/cm³ · 카드 산술) 두께와 용량 손실의 짝이 막 전체로 세 배쯤 어긋난다. 같은 셈에서 그림 8 의 LC · LEDC 이름표도 그림 7 · 9 와 뒤바뀐 것으로 나온다 (카드 되셈 · 판독) | 흐름 밖: 격자 모형의 결과를 옮기기 전의 점검 | p.6 · 그림 5 · 7 · 8 · 9 · 카드 §4-6 · 4-7

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 카드 없음 — papers/ 목록 · wishlist · 받을 목록 47 편 12-31 확인)

- [n] 18. A. M. Colclasure, K. A. Smith, and R. J. Kee, Modeling Detailed Chemistry and Transport for Solid-Electrolyte-Interface (SEI) Films in Li-Ion Batteries, Electrochimica Acta, 58, 33 (2011). | m (SEI 기본 반응의 값과 연속체 식의 바탕)
- [n] 25. A. M. Colclasure and R. J. Kee, Thermodynamically Consistent Modeling of Elementary Electrochemistry in Lithium-Ion Batteries, Electrochimica Acta, 55, 8960 (2010). | m (표준 화학 퍼텐셜에서 거꾸로 속도를 셈하는 법)
- [n] 15. R. N. Methekar, P. W. C. Northrop, K. Chen, R. D. Braatz, and V. R. Subramanian, Kinetic Monte Carlo Simulation of Surface Heterogeneity in Graphite Anodes for Lithium-Ion Batteries: Passive Layer Formation, Journal of The Electrochemical Society, 158, A363 (2011). | m (SEI kMC 의 앞선 꼴)
- [n] 10. K. Leung and J. L. Budzien, Ab Initio Molecular Dynamics Simulations of the Initial Stages of Solid-Electrolyte Interphase Formation on Lithium Ion Battery Graphitic Anodes, Physical Chemistry Chemical Physics, 12, 6583 (2010). | m (반응 1 의 근거로 든 계산)

## 카드 문제

새 카드다. 원문 문제 열 묶음은 카드 §9 (값을 옮길 때 결론이 바뀌는 것 ①–③ · 조심할 것 ④–⑨ · 오타 수준 ⑩). 다른 카드의 틀린 곳은 없다.
