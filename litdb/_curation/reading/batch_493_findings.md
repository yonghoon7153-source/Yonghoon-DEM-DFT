# 배치 493 정독 근거 (한 편 · 2026-12-31 · 소듐 이온전지 축 SIB-44)

대상: `yao2023_sei_nucleation_growth_model_li_ion` · SIB-44 (SEI 가 핵에서 자라는 꼴을 정전위 전류 봉우리의 모양으로 가르는 법)
서지: Yao, Wan, Liang, Yan, Wen, Zhang, *Nucleation and Growth Mode of Solid Electrolyte Interphase in Li-Ion Batteries*, *J. Am. Chem. Soc.* 145 (2023) 8001–8006 · DOI 10.1021/jacs.2c13878

카본블랙 / **리튬** 셀의 전기화학과 HOPG 의 AFM 실험이다 — DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 이 배치에 없다 (소듐 축).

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

- [m] `yao2023_sei_nucleation_growth_model_li_ion` (Yao et al. 2023 J. Am. Chem. Soc.) | 같은 막의 '환원 전위' 가 재는 법마다 다르다. EC 에서 온 막이 평탄역 0.95–0.75 · CV 봉우리 0.49 · AFM 의 시작 0.55–0.50 V, FSI⁻ 에서 온 막이 1.37–1.10 · 0.88 · 1.00 V 다 (vs Li/Li⁺ · 전극과 빠르기가 다름). 절대값은 0.4–0.5 V 움직이고 두 막의 차 (0.4–0.5 V) 는 남는다 (카드 산술) → 계산값은 차와 차례로 맞대고, 표에 재는 법 · 전극 · 빠르기 칸을 둔다. 어느 값도 평형 전위가 아니다: 평탄역에는 주로 막이 자라는 과전위가, AFM 의 시작에는 핵이 생기는 과전위가, CV 봉우리에는 둘이 다 섞였다 (카드 해석) | 흐름 밖: SIB 물음 1 | p.2 · p.3 · 카드 §4-1
- [m] 같은 카드 | 홀로 있을 때 더 높은 전위에서 환원되는 FSI⁻ 가 EC 0.2 M 에 밀린다. '먼저 환원된다' 와 '막을 만든다' 를 갈라 적는다. 저자의 까닭 둘은 후보 ("possibly" · 인용) 이고, 그 가운데 'EC 막이 빨리 퍼진다' 는 봉우리 시각이 받쳐 주지 않는다 (같은 1.0 V 에서 EC 를 안 넣은 전해질 (WSE) 1,300 ↔ EC 0.2 M 17,600 s. 같은 전위이지 같은 과전위가 아니지만, 평탄역 위끝 (평형 전위가 아님) 에서 비슷하게 내려간 자리끼리 놓아도 EC 0.2 M 이 1.8–2.2 배, 0.5 M 이 4–5 배 늦다 · figure-read ≈ · 판독 · 카드 산술). EC 0.2 M 은 Li⁺ 하나에 EC 0.2 개다. 리튬 · 1,4-다이옥세인의 결과다 | 흐름 밖: SIB 물음 1 · 2 | p.2 · p.4–5 · 카드 §4-2 · §9 ③
- [m] 같은 카드 | 정전위 봉우리로 핵 생성의 꼴을 가를 때 함께 실을 것: I_m 과 t_m · 시간 0 을 잡은 규칙 · 뺀 배경 전류 · 붙잡기 전의 전하 · 모형과의 잔차. 이 논문은 I_m · t_m 을 원 곡선으로만 보이고 나머지 넷은 적지 않는다. WSE 는 전류가 가장 작은 때를, EC 막은 붙잡은 순간을 0 으로 그린 것으로 나온다 (그림 1 과 되맞춤 · 카드 산술 · 원문에 말 없음). 0 을 WSE 와 같게 잡으면 EC 막의 1.0 V 곡선은 섞인 모양 쪽으로 조금 가지만, 2DI 가 가장 가까운 것은 남는다. 거꾸로 WSE 의 0 을 EC 막과 맞추면 2DI 로 다가가는 것은 거리로는 1.3 → 1.1 V 까지만 보인다 (카드 산술) | 흐름 밖: SIB 표 ⑤ | 그림 1–3 · 카드 §4-3 · §9 ①
- [m] 같은 카드 | 이 법은 봉우리가 나는 전해질에서만 쓴다. 1.0 M LiPF₆ EC:DMC 는 0.86–0.90 V 에서 줄기만 했다 (저자가 밝힘). 0.1 C 곡선에 골 (전압이 내려갔다 올라오는 자리) 이 있는지를 먼저 본다. 소듐 카보네이트 전해질에서 봉우리가 나는지는 이 논문으로 알 수 없다 | 흐름 밖: SIB 실험 설계 | p.2 · 그림 S5 · 카드 §7-2
- [m] 같은 카드 | 덮임의 시각은 0.1 V 에 1.2–1.7 배만 바뀐다 (figure-read ≈ · 판독 · 카드 산술 · 전위마다 곡선 하나). 전자 이동이 느린 단계이고 전하 이동 계수가 0.5 면 7.0 배다. 계산한 전위차나 장벽을 그 식에 넣어 시간을 말하지 않는다. 3DP 모양에 가깝다는 것도 '염의 확산이 느린 단계' 라는 뜻이 아니다 (그 식대로면 확산 계수가 전해질의 잰 값보다 2,000 배쯤 작다 · 카드 산술) | 흐름 밖: DFT 값을 속도 상수로 넣을 때 | 그림 1 · 카드 §3-2 · §4-4

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 카드 없음 — papers/ 목록 · wishlist · 받을 목록 47 편 12-31 확인)

- [n] (17) Antonopoulos, B. K.; Maglia, F.; Schmidt-Stein, F.; Schmidt, J. P.; Hoster, H. E. Formation of the Solid Electrolyte Interphase at Constant Potentials: A Model Study on Highly Oriented Pyrolytic Graphite. Batteries Supercaps 2018, 1, 110−121. | m (봉우리 없이 줄기만 하는 정전위 SEI 전류)
- [n] (19) Yao, Y. X.; Chen, X.; Yan, C.; Zhang, X. Q.; Cai, W. L.; Huang, J. Q.; Zhang, Q. Regulating Interfacial Chemistry in Lithium-Ion Batteries by a Weakly Solvating Electrolyte. Angew. Chem., Int. Ed. 2021, 60, 4090−4097. | m (같은 전해질의 용매화와 환원의 차례)
- [n] (10) Yan, C.; Jiang, L. L.; Yao, Y. X.; Lu, Y.; Huang, J. Q.; Zhang, Q. Nucleation and Growth Mechanism of Anion-Derived Solid Electrolyte Interphase in Rechargeable Batteries. Angew. Chem., Int. Ed. 2021, 60, 8521−8525. | m (음이온에서 온 막의 핵 생성)
- [n] (11) Scharifker, B. R.; Mostany, J. Nucleation and Growth of New Phases on Electrode Surfaces. In Developments in Electrochemistry: Science Inspired by Martin Fleischmann; John Wiley & Sons, 2014; pp 65−75. DOI: 10.1002/9781118694404.ch4. | m (핵 생성 식 넷의 뜻)

## 카드 문제

새 카드다. 원문 문제 열세 묶음은 카드 §9 (결론을 좁혀 읽을 것 ①–⑥ · 값을 옮길 때 조심 ⑦–⑫ · 오타 수준 ⑬). 다른 카드의 틀린 곳은 없다.
