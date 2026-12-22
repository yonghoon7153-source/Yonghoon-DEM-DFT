# batch 295 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-22 · Zn 트랙 Zn-23)

대상: `riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg` · Zn-23 (Zn 배터리 축 · 2 순위 D5 · 전지 논문 아님 · 기초 계산)
서지: Riccardi, Guo, Parks, Gu, Liang, Smith (교신), *Cluster-Continuum Calculations of Hydration Free Energies of Anions and Group 12 Divalent Cations*, *J. Chem. Theory Comput.* 9 (2013) 555–569 · DOI 10.1021/ct300296k

고립 덩어리 양자화학만 — 주기 계산 0 · MD 0 · 실험 0 · DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 카드에 없음 (Zn 축).

## a — 순수 SE의 압력별 기공 곡선

카드에 없음 (Zn 축).

## b — 탈압 때 되돌아오는 양과 측정법

카드에 없음 (Zn 축).

## c — 항복·경도·크리프와 환산

카드에 없음 (Zn 축).

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

카드에 없음 (Zn 축).

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

카드에 없음 (Zn 축).

## f — MPM 접촉·강체 결합·해상도

카드에 없음 (Zn 축).

## g — 2D → 3D 전이

카드에 없음 (Zn 축).

## h — DEM 에서 FE · MPM 으로 넘긴 선례

카드에 없음 (Zn 축).

## i — 복합 양극 (AM + SE) 의 압력별 기공

카드에 없음 (Zn 축).

## j — 카드가 스스로 적은 한계 가운데 가압 · 탈압과 닿는 것

카드에 없음 (Zn 축).

## k — DEM 의 한계

카드에 없음 (Zn 축).

## l — 소성변형이 왜 어려운가

카드에 없음 (Zn 축).

## m — 받아들일 통찰

- [m] `riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg` (Riccardi et al. 2013 JCTC) | 표준 상태 항의 식과 수 — 기체 1 기압 → 1 M = 1.89 kcal/mol · 물 55.34 M → 나온 물 하나마다 +2.38 kcal/mol (+0.103 eV · 카드 산술) | 흐름 밖: Zn 트랙 §2 ① · ② · '표준 상태' 줄 | p.3 · 식 3 · 4 · 카드 §4
- [m] 같은 카드 | 물 수를 모든 종에 같게 두면 물 항 · 농도 항이 지워져 순서가 맞는다 · 변분 n 은 Zn²⁺ 를 3–4 로 고르고 성적도 못하다 | 흐름 밖: Zn 트랙 ① 바인더 사이 ΔΔG | p.3 · p.9 · p.13 · 표 2 · 카드 §5-3
- [m] 같은 카드 | 저자 YAML 로 셈한 첫 물 떼기 = 기체 +1.14 eV → SMD 0.00 · PCM 0.16–0.41 eV · ΔG (SMD · 물 55.34 M) −0.32 eV — 부호가 용매 모형에 달렸다 (카드 산술) | 흐름 밖: Zn 트랙 ② · 절대 부호 주장 금지 | 카드 §5-4
- [m] 같은 카드 | 맨 음이온 + SMD 는 0.4–0.7 eV 덜 안정 (물 0) · 물 둘이어도 평균 0.34 eV | 흐름 밖: Zn 트랙 ① COOH ↔ COO⁻ 를 한 표에 섞지 않는 근거 | 표 3 · 카드 §5-6
- [m] 같은 카드 | [Zn(H₂O)₆]²⁺ Zn–O 2.11 Å (여섯 같음) · 좌표 · 진동수 · 에너지가 YAML 로 공개 | 흐름 밖: Zn 트랙 첫 점검 기준 | 표 S2 · 카드 §5-5

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 카드 없음 — papers/ 목록 12-22)

- [n] (17) Bryantsev, V. S.; Diallo, M. S.; Goddard, W. A., III. J. Phys. Chem. B 2008, 112, 9709–19. | m (물 덩어리 고리 · 표준 상태의 직접 출처)
- [n] (35) Rao, L.; Cui, Q.; Xu, X. J. Am. Chem. Soc. 2010, 132, 18092–102. | m (Zn²⁺ 포함 금속–리간드 결합에 같은 틀을 쓴 예)
- [n] (63) Marenich, A. V.; Cramer, C. J.; Truhlar, D. G. J. Phys. Chem. B 2009, 113, 6378–96. | m (SMD 원전 · 이온 오차)

## 카드 문제

새 카드 · 다른 카드의 2 차 인용 대조 대상 없음. 원문 문제 10 건은 카드 §9. 다른 카드와의 대조 (고치지 않음): wei2022_sppb 의 기체 여섯 합 19.1 eV ↔ 이 논문 원자료 셈 15.3 eV · qu2026_stepwise 의 'implicit 물' 첫 단계 2.55 eV 가 이 논문의 기체 값 1.14 eV 보다도 크다.
