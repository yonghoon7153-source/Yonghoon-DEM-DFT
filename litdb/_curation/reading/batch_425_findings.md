# 배치 425 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-341)

카드 = `you2026_scenario_adaptive_training_set_mlip_li2zrcl6_deepmd` (원문 = 본문 13 쪽 + SI 17 쪽 · 크롭 48 = 그림 22 + 표 1 + 근거 문단 20 + 식 5).
서지 (k · l 인용용) = Y. You, F. Zhang, Z. Min, Z. Wang, X. Guo, S. Wu, Y. Sun, H.-M. Cheng, *Scenario-Adaptive Learning Enables Generalizable Machine-Learning Potential across Complex Solid-State Electrolytes*, ACS Nano 2026 (권 · 쪽 없음), DOI 10.1021/acsnano.6c21075.
재료 = Li₂ZrCl₆ (할라이드 · Li₆PS₅Cl 아님) · 확인용 LiCoO₂ · Li₇La₃Zr₂O₁₂.  쪽 = 본문 PDF 쪽 p.N · SI p.N.

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
이 배치에 없음.

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음.

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
이 배치에 없음. (전이 MD 가 바깥 압력 약 0 이라는 것뿐 · SI p.7)

## k — DEM 의 한계 (서지: You et al., ACS Nano 2026, DOI 10.1021/acsnano.6c21075)
- [k] you2026_scenario_adaptive_training_set_mlip_li2zrcl6_deepmd | **말 없음** | — | — | —

## l — 소성변형이 왜 어려운가
- [l] you2026_scenario_adaptive_training_set_mlip_li2zrcl6_deepmd | **말 없음** | — | — | —

## m — 받아들일 통찰
- [m] you2026_scenario_adaptive_training_set_mlip_li2zrcl6_deepmd | **라벨할 구조를 두 단계로 고른다**: 국소 환경을 다 덮는 가장 작은 씨앗 묶음 (정수 최적화 · 후보 18,705 → 52) → 상황마다 라벨 50 개로 잔차 (E_모형 − E_DFT) 예측 모형을 맞추고 큰 잔차부터 라벨, 다양성은 하나 뽑을 때마다 갱신.  우리 쪽 = 흐름 밖: 범용 MLIP 을 어디서 DFT 로 확인할지 고르기 | SI p.2–6 · Fig. 4 · 5j (카드 §3-1 · 3-4 · 8) | [본문 + 카드 해석] | 52 는 씨앗의 수이고 최종 모형의 라벨 총수는 적혀 있지 않다.  특징에 각도가 없다 (저자의 유보).  잔차 항만 뺀 시험과 무게를 바꾼 시험이 없다
- [m] 같은 카드 | **고르기 방법끼리 견줄 때는 모두가 안 본 시험 집합 하나를 먼저 떼어 둔다**: 이 논문은 공통 자료에 200 라벨씩 더해 에너지 RMSE 1.74 ↔ 13.5–39.2 meV/atom, 비리얼 8.5 ↔ 33–112 meV/atom 을 얻었다.  시험 구조는 방법마다 제 200 개만 달라 둘씩 적어도 79 % 가 같고, 같은 744 구조로 맞춘 DP-GEN 비교도 같은 방향이다 (1.56 ↔ 42.9).  힘은 무작위 · DP-GEN 보다 63 · 59 % 작고 서술자로 고르는 넷보다는 14–19 % 작다 | SI p.13–14 Table S1 (카드 §3-3) | [본문 + 카드 산술] | 되풀이 산포, 경쟁 방법의 설정, 공통 자료의 크기가 적혀 있지 않다.  저자도 Fig. 3 · 5 의 값과 견주지 말라고 적는다
- [m] 같은 카드 | **겉으로 맞는 결과 하나로 퍼텐셜을 검증했다고 적지 않는다**: α → β 전이가 약 560 · 595 K 로 실험 구간 (550–620 K) 과 맞지만, 저자가 재현성을 보이려고 실은 DP-GEN 모형도 540 · 557 K [판독] 에 비슷한 전이를 낸다 (전이 온도로 고르기 방법의 우열을 말하지 못한다).  300 K 의 D 는 실험 전도도에서 되짚은 크기와 A 구조가 세 자릿수 다르다 | Fig. 7a · S12 · 6g (카드 §3-5 · 3-6) | [본문 + 판독 + 카드 산술 (Haven 비 1 · 화학식당 부피를 약 194 Å³ 로 어림 · 실험 0.51 mS/cm = `cha2024_…`)] | 전이는 데우기 한 방향이다.  저자는 확산 비교가 정성이고 전도도로 바꾸지 않는다고 적는다
- [m] 같은 카드 | **계면 두 개를 견줄 때 닿는 면과 결정 방위부터 맞춘다**: Zr 정렬이 다른 두 구조의 Li 계면 (5 ns · 300 K) 에서 Cl 을 다 잃은 Zr 이 0.05 ↔ 0.53 % [판독] 로 갈리지만, 그림에서 하나는 Zr 팔면체 층이 Li 면에 수직이고 다른 하나는 가로 띠로 놓여, 결정 방위가 같아 보이지 않는다 | Fig. 7e · f · i (카드 §3-7) | [판독 + 카드 해석] | SI 는 둘 다 LZC(001) 이라 적는다.  구조마다 하나씩이고 되풀이는 적혀 있지 않다

## n — 논문 에이전트 후보
- [n] Qi, J.; Ko, T. W.; Wood, B. C.; Pham, T. A.; Ong, S. P. Robust training of machine learning interatomic potentials with dimensionality reduction and stratified sampling. npj Comput. Mater. 2024, 10 (1), No. 43. | 흐름 밖 — DIRECT 고르기의 원 논문 · 카드 §14 | papers/ 파일 없음
- [n] Zhang, Y.; Wang, H.; Chen, W.; Zeng, J.; Zhang, L.; Wang, H.; E, W. DP-GEN: A concurrent learning platform for the generation of reliable deep learning based potential energy models. Comput. Phys. Commun. 2020, 253, No. 107206. | 흐름 밖 — DP-GEN 의 표준 설정 · 카드 §14 | papers/ 파일 없음
- [n] Wang, K.; Ren, Q.; Gu, Z.; et al. A cost-effective and humidity-tolerant chloride solid electrolyte for lithium batteries. Nat. Commun. 2021, 12 (1), No. 4410. | 흐름 밖 — Li₂ZrCl₆ 의 α → β XRD 와 전도도 · 카드 §14 | papers/ 파일 없음
- [n] You, Y.; Zhang, D.; Wu, F.; Cao, X.; Sun, Y.; Zhu, Z.-Z.; Wu, S. Principal component analysis enables the design of deep learning potential precisely capturing LLZO phase transitions. npj Comput. Mater. 2024, 10, No. 57. | 흐름 밖 — 같은 그룹의 앞 방법 · 카드 §14 | papers/ 파일 없음
- [n] Kulichenko, M.; et al. Data Generation for Machine Learning Interatomic Potentials and Beyond. Chem. Rev. 2024, 124 (24), 13681−13714. | 흐름 밖 — 학습 자료 만들기의 총설 · 카드 §14 | papers/ 파일 없음

## 카드 문제
- 이 카드 안에서 찾은 문제 없음.
- 이웃 카드에서 틀린 줄은 찾지 못했다.
- 원문의 어긋남 (카드 §11): Fig. 3b · c 의 이름표가 Fig. 3d · e 와 안 맞음 (인쇄된 "LSF 0.2" 3.3 / 77.9 는 무작위의 값, "All" 2.1 / 32.6 은 LSF 의 값 · Fig. S2 로 확인) · SI 의 정렬 지표 식이 Fig. 6e · S7 과 안 맞음 · 확산 온도 13 점 ↔ SI 다섯 점 · LiCoO₂ 4,060 이 후보 전체와 같은 크기 (SI 는 가장 엄한 허용 오차라 적음).
