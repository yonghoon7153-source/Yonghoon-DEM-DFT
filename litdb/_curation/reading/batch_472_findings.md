# 배치 472 정독 근거 (한 편 · 2026-12-30 · 소듐 이온전지 축 SIB-23)

대상: `eilmes2022_explicit_hybrid_solvent_ec_reduction_potential` · SIB-23 (계산 방법의 기준 · 리튬 염 · 소듐 없음)
서지: Eilmes (교신), Kubisiak, Wróbel, *Int. J. Mol. Sci.* 23 (2022) 15590 · DOI 10.3390/ijms232415590

액체 에틸렌 카보네이트 덩어리의 고전 MD 와 DFT 계산이다. DEM 0 · MPM 0 · 가압 0.

## a — 순수 SE 의 압력별 기공 곡선

이 배치에 없음.

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음.

## c — 항복 · 경도 · 크리프와 환산

이 배치에 없음.

## d — 단단한 입자와 무른 입자의 하중 분담 · 재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음.

## f — MPM 접촉 · 강체 결합 · 해상도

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

이 배치에 없음.

## l — 소성변형이 왜 어려운가

이 배치에 없음.

## m — 받아들일 통찰

- [m] eilmes2022_explicit_hybrid_solvent_ec_reduction_potential | 덩어리에 분자를 늘리면 환원될 후보도 는다. 순수 EC · PCM 에서는 한 분자의 −EA 분포에서 N 개를 뽑아 가장 낮은 하나를 평균하기만 해도 N 25 에서 −1.61 ± 0.08 eV 로, 실제 덩어리의 figure-read ≈ −1.58 과 겹쳐 껍질의 몫과 고르기의 몫을 못 가른다. 크기 시험은 환원되는 분자를 정해 놓고 (스핀 밀도로 확인) 해야 용매화의 몫을 본다 | 카드 §4-6 · 원문 그림 1 · 2 (p.4) · p.6 | [판독] + [카드 산술] | 분자끼리 독립이라는 전제 · 100 개 분포의 꼬리에 걸림 · 껍질의 몫이 0 이라는 증명이 아님 · 진공 덩어리는 같은 셈으로 되살아나지 않음 · 흐름 밖: 명시 + 연속 용매 덩어리의 크기 정하기
- [m] eilmes2022_explicit_hybrid_solvent_ec_reduction_potential | 외삽값끼리 견주기 전에 셈한 가장 큰 크기에서 부호를 본다. Li⁺ 의 몫은 셈한 N 1–20 에서 −0.28 → −0.07 eV (환원이 쉬워짐) 인데 표 2 의 외삽값에서는 +0.34 eV 다 | 카드 §4-4 · 원문 그림 1 · 표 2 (p.4) · p.6 | 외삽값은 [본문], 셈한 크기의 값은 figure-read ≈ [판독], 차는 [카드 산술] | 리튬 이온의 값이고 소듐은 없음 · N 20 의 0.07 은 표준 오차의 두 배쯤 · 흐름 밖: 크기 외삽을 쓰는 모든 계산
- [m] eilmes2022_explicit_hybrid_solvent_ec_reduction_potential | 연속 용매를 두르지 않은 순수 EC 덩어리는 크기를 키워도 덧붙은 전자가 바깥면 여러 분자에 퍼지고 LUMO 와 −EA 가 1 eV 안팎 벌어진 채 간다 | 카드 §4-2 · 4-7 · 원문 p.6–7 | 자리는 [본문] (10–15 구조를 눈으로 봄), 차는 figure-read ≈ [판독] | 둘러도 경계의 인공물은 남는다고 저자가 적음 (p.8) · 흐름 밖: 덩어리 모형 고르기

## n — 논문 에이전트 후보

- [n] Wróbel, P.; Kubisiak, P.; Eilmes, A. MeTFSI (Me = Li, Na) Solvation in Ethylene Carbonate and Fluorinated Ethylene Carbonate: A Molecular Dynamics Study. J. Phys. Chem. B 2021, 125, 1248–1258 | 이 논문의 MD 조건이 있는 곳이고 NaTFSI 의 EC · FEC 속 용매화를 다룬다 (카드 §3-2 · §12) | litdb 확인: papers/ 에서 'wrobel' 없음 · 받을 후보 목록에 없음
- [n] Boyer, M.J.; Hwang, G.S. Theoretical Prediction of the Strong Solvent Effect on Reduced Ethylene Carbonate Ring-Opening and Its Impact on Solid Electrolyte Interphase Evolution. J. Phys. Chem. C 2019, 123, 17695–17702 | 명시 용매가 환원된 EC 의 고리 열림에 주는 몫 (카드 §12) | litdb 확인: papers/ 에서 'boyer' 없음 · 받을 후보 목록에 없음
- [n] Jankowski, P.; Wieczorek, W.; Johansson, P. SEI-forming electrolyte additives for lithium-ion batteries: Development and benchmarking of computational approaches. J. Mol. Model. 2017, 23, 6 | 결합 끊김까지 넣어야 전위가 맞는다는 근거 · EC 한 분자의 −EA 와 LUMO 비교값 (카드 §4-1 · §12) | litdb 확인: papers/ 에서 'jankowski' 없음 · 받을 후보 목록에 없음

## 카드 문제

크기마다의 값은 모두 그림 판독이다 (±0.01–0.02 eV · 식 (7) 로 다시 맞추면 표 2 · 3 의 인쇄값이 0.02 안에서 되살아남). 확신이 낮은 곳은 카드 §4-6 (가장 낮은 하나를 고르는 셈 · 순수 EC · PCM 에 한함 · 분자끼리 독립이라는 전제) 과 §4-4 의 '무한 크기에서 이온이 든 덩어리의 −EA 가 순수 EC 보다 높을 수 없다' (카드 해석) 이고 표지로 구분했다.
