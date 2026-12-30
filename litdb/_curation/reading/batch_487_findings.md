# 배치 487 정독 근거 (한 편 · 2026-12-31 · 소듐 이온전지 축 SIB-38)

대상: `weng2023_formation_sei_growth_model_multi_reaction` · SIB-38 (포메이션 때 두 반응이 SEI 를 키우는 0차원 모형 · 리튬)
서지: Weng, Olide, Kovalchuk, Siegel, Stefanopoulou (교신 Weng), *Modeling Battery Formation: Boosted SEI Growth, Multi-Species Reactions, and Irreversible Expansion*, *J. Electrochem. Soc.* 170 (2023) 090523 · DOI 10.1149/1945-7111/aceffe

리튬 흑연/NMC622 셀의 SEI 성장을 다룬 연속체 모형이다 — DEM 0 · MPM 0 · 가압 0 (5 psi 는 두께를 재는 고정틀). 질문 a–l 은 이 배치에 없다 (소듐 축).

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

- [m] `weng2023_formation_sei_growth_model_multi_reaction` (Weng et al. 2023 J. Electrochem. Soc.) | 되돌아가지 않는 타펠 꼴에서 반응 전위 U 와 속도 상수 k 는 k·exp(αnF·U/RT) 한 묶음으로만 전류에 들어간다. αn = 1 · 25 °C 면 U 0.1 V 가 k 49 배와 똑같다 (카드 산술). 계산한 전위로 U 를 바꾸면서 맞춘 k 를 그대로 두면 모형이 깨진다 → 넘길 값은 정한 전극 전위에서의 장벽이고 앞 계수를 함께 적는다. 저자도 매개변수가 하나로 안 정해질 수 있다고 적는다 (p.18) | 흐름 밖: SEI 연속체 모형에 DFT 값 넣기 | 식 18 · 35 · p.18 · 카드 §3-4 · §4-4
- [m] 같은 카드 | 맞춘 확산도 4.2 × 10⁻²⁰ m²/s 와 k 는 가정한 매끈한 구의 면적 (3ε/R = 1.05 × 10⁵ m⁻¹) 에서의 값이다. 면적을 λ 배, D 를 1/λ², k 와 처음 막을 1/λ, 팽창 계수 c₀ 를 λ 배 하면 전류 · 전압 · 셀 두께가 그대로다 (카드 산술 · λ 10 으로 확인) → 문헌의 SEI 확산도를 견줄 때는 면적을 먼저 맞춘다 | 흐름 밖: SEI 확산도 문헌을 읽는 법 | 표 II · 식 20 · 카드 §4-5
- [m] 같은 카드 | dQ/dV 봉우리는 반응 전위가 아니라 반응 한계에서 확산 한계로 넘어가는 자리라는 저자의 풀이 (p.17). 이 모형에서는 봉우리가 넣은 전위 (문헌값) 보다 figure-read ≈ 0.61 (VC) · 0.45 V (EC) 아래다. 크기는 맞춘 k 에서 온 것이라 다른 셀로 옮기지 않는다 | 흐름 밖: SIB 물음 1 의 실험 대조 | 그림 11B · p.17 · 카드 §4-2
- [m] 같은 카드 | 되셈으로 (k 는 그대로) 첫 충전 10 시간의 막 총량은 두 전위를 함께 ± 0.2 V 옮겨도 4–6 % 만 바뀐다. 그러나 봉우리 자리는 분자마다의 절대 전위를 따라 그만큼 옮겨 가고, VC 로 간 전하는 함께 0.2 V 내리면 66 → 84 mAh, EC 만 0.2 V 올리면 66 → 42 mAh 가 된다 (카드 산술) → 환원 차례의 계산은 절대 전위와 분자 사이의 차에 오차를 따로 붙인다 | 흐름 밖: SIB 물음 1 | 카드 §4-4
- [m] 같은 카드 | 원문의 그림이 매개변수 표로 되풀이되는지 먼저 셈해 본다. 그림 6 · 7 · 9 는 표 II 로 되풀이되지만 부스트를 보이는 그림 8 은 아니다 (빠지는 시간 figure-read ≈ 11.8 시간 ↔ 표와 글의 100 분 · 까닭은 원문에 없음) | 흐름 밖: 연속체 논문의 값을 옮기기 전 점검 | 표 II · p.14 · 그림 8 · 카드 §4-3

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 카드 없음 — papers/ 목록 · wishlist · 받을 목록 47 편 12-31 확인)

- [n] [16] M. Safari, M. Morcrette, A. Teyssot, and C. Delacourt, "Multimodal physics-based aging model for life prediction of Li-ion batteries." J. Electrochem. Soc., 156, A145 (2008). | m (식의 꼴 · 농도 · 몰 부피의 출처)
- [n] [58] S.-K. Jeong, M. Inaba, R. Mogi, Y. Iriyama, T. Abe, and Z. Ogumi, "Surface film formation on a graphite negative electrode in lithium-ion batteries: atomic force microscopy study on the effects of film-forming additives in propylene carbonate solutions." Langmuir, 17, 8281 (2001). | m (VC 1.35 V 의 출처)
- [n] [64] H. Ota, Y. Sakata, A. Inoue, and S. Yamaguchi, "Analysis of vinylene carbonate derived SEI layers on graphite anode." J. Electrochem. Soc., 151, A1659 (2004). | m (VC 반응식과 기체)
- [n] [62] H. Haruna, S. Takahashi, and Y. Tanaka, "Accurate consumption analysis of vinylene carbonate as an electrolyte additive in an 18650 lithium-ion battery at the first charge-discharge cycle." J. Electrochem. Soc., 164, A6278 (2016). | m (잰 VC 소비량)
- [n] [9] W. Huang et al., "Evolution of the solid-electrolyte interphase on carbonaceous anodes visualized by atomic-resolution cryogenic electron microscopy." Nano Lett., 19, 5140 (2019). | m (EC 0.8 V 의 출처)

## 카드 문제

새 카드다. 원문 문제 스물넷은 카드 §9 (결론을 좁혀 읽을 것 ①–⑥ · 값을 옮길 때 조심 ⑦–⑯ · 부호와 오타 수준 ⑰–㉔). 다른 카드의 틀린 곳은 없다.
