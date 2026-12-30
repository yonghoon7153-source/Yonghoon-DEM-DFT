# 배치 456 정독 근거 (한 편 · 2026-12-30 · 소듐 이온전지 축 SIB-7)

대상: `debnath2023_ccsdt_li_ec_decomposition_reaction_energy_functional_benchmark` · SIB-7 (Li⁺ 곁 카보네이트 환원 분해의 단계 에너지 · 범함수 오차)
서지: Debnath, Neufeld, Jacobson, Rudshteyn, Weber, Berkelbach (교신), Friesner (교신), *Accurate Quantum Chemical Reaction Energies for Lithium-Mediated Electrolyte Decomposition and Evaluation of Density Functional Approximations*, *J. Phys. Chem. A* 127 (2023) 9178–9184 · DOI 10.1021/acs.jpca.3c04369

분자 양자화학만 있다 (리튬 · 기체 · 전자 에너지) — 주기 계산 0 · MD 0 · 실험 0 · DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 이 배치에 없다 (소듐 축).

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

- [m] `debnath2023_ccsdt_li_ec_decomposition_reaction_energy_functional_benchmark` (Debnath et al. 2023 J. Phys. Chem. A) | 범함수의 MAD 1 등이 집합과 기준에 따라 바뀐다: EC 6단계 · 기준 CCSD(T) 는 M06-2X-D3 1.48, 같은 6단계 · 기준 DLPNO-CCSD(T) 는 ωB97X-V 2.21, FEC · PC 5단계 · 기준 DLPNO-CCSD(T) 는 ωB97X-D 2.71 · B2GP-PLYP 2.67 kcal/mol (뒤 둘은 카드 산술) → 오차를 옮길 때 집합 · 기준 · 개수 · 지표를 함께 적고 '앞자리 무리' 로만 옮긴다. 리튬 · 기체 · 전자 에너지의 값이다 | 흐름 밖: SIB 물음 1 의 범함수 고르기 | 표 S-1 · S-2 · S-5 · S-6 · 카드 §4-6
- [m] 같은 카드 | PBE-D3 의 평균을 키우는 것은 전이 상태가 든 두 단계다 (절대 차 합 40.97 가운데 25.95): 빼면 MAD 로 PBE-D3 3.76 이 PBE0-D3 4.94 보다 낫고 앞자리 여덟이 1.82–2.23 에 모인다 (EC · 4단계 · 기준 CCSD(T) · 카드 산술) → 장벽을 셈할지 반응 에너지만 셈할지 먼저 정하고 고른다 | 흐름 밖: SIB 물음 1 | 카드 §4-3
- [m] 같은 카드 | 환원된 꼴이 둘 (평면 = 전자가 Li 쪽 · 비평면 = 카보닐 쪽 · 전자의 자리는 카드 해석) 이고 CCSD(T) 는 뒤를 4.65 kcal/mol 낮게 보는데 HSE06 · PBE0-D3 · ωPBEh 는 거꾸로 고른다 (리튬 · 기체 · 카드 산술) → 두 꼴을 범함수마다 다 풀고 기준 계산으로 한 번 확인한다 | 흐름 밖: SIB 물음 1 (분자 덩어리 환원 계산) | 표 S-1 · S-3 · 카드 §4-4 · §4-8
- [m] 같은 카드 | 처음과 끝이 같은 두 길의 합을 견주면 표의 어긋남이 드러난다: 방법 열셋 가운데 CAM-B3LYP-D3 2.30 · ωB97X-D3BJ 2.40 kcal/mol (카드 산술 · 까닭은 원문에 없음) → 우리 표도 올리기 전에 고리로 되셈한다 | 흐름 밖: 계산 표 점검 절차 | 카드 §4-4 · §9 ⑤

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 카드 없음 — papers/ 목록 · wishlist · 받을 목록 47 편 12-30 확인)

- [n] (50) Altun A; Neese F; Bistoni G J. Chem. Theory Comput 2020, 16, 6142–6149. | m (DLPNO-CCSD(T) 문턱을 6/7 로 옮기는 법)
- [n] (49) Sandler I; Chen J; Taylor M; Sharma S; Ho J J. Phys. Chem. A 2021, 125, 1553–1563. | m (DLPNO-CCSD(T) 가 장벽을 높게 보는 크기 · 기저의 몫)
- [n] (27) Dajnowicz S 외 J. Phys. Chem. B 2022, 126, 6271–6280. | m (액체 카보네이트 전해질용 신경망 퍼텐셜 — SIB 물음 2)

## 카드 문제

새 카드다. 다른 카드의 틀린 곳은 찾지 못했다. 원문 문제 11 묶음은 카드 §9 (결론의 세기가 바뀌는 것 ①–④ · 값을 옮길 때 조심 ⑤–⑩ · 오타 수준 ⑪).
