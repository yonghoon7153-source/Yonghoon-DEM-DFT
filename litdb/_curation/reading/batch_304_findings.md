# batch 304 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-22 · Zn 트랙 Zn-32)

대상: `wu2010_amoeba_polarizable_force_field_md_zn_water` · Zn-32 (Zn 배터리 축 · 2 순위 F3 · **전지 논문 아님** — 물속 Zn²⁺ 의 분극 역장 · 본문은 저자 원고판)
서지: Johnny C. Wu, Jean-Philip Piquemal, Robin Chaudret, Peter Reinhardt, Pengyu Ren, "Polarizable molecular dynamics simulation of Zn(II) in water using the AMOEBA force field", J. Chem. Theory Comput. 2010, 6(7), 2059–2070 · DOI 10.1021/ct100091j · 저자 원고판 30 쪽 + SI 12 쪽

분극 고전 MD + 기체 양자화학 — DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 DEM · 가압 계획용이라 해당 없음 · m · n 은 '흐름 밖: Zn 트랙' 으로 적는다.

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

- [m] `wu2010_amoeba_polarizable_force_field_md_zn_water` (Wu et al. 2010 JCTC) | 분극을 직접 셈하는 역장은 물 하나 (figure-read ≈ −91 kcal/mol) 와 물 여섯 (−334.4) 을 매개변수 한 벌로 맞춘다 — 그래도 용액 Zn–O 는 1.98 Å 로 실험 2.07 보다 짧다 → 에너지가 맞아도 거리 점검을 따로 한다 (기준 2.06–2.11 Å) | 흐름 밖: Zn 트랙 허브 §2 MD 길 (가) | p.8 · Table 4 · Fig. 5 · 카드 §5-1 · §5-5
- [m] 같은 카드 | 체류 시간 2.2 ns 는 이어 돌린 길이 (2.2 ns · 합 2.7) 와 같은 숫자라 교환을 못 본 하한일 수 있고 Mg²⁺ 는 실험보다 천 배 넘게 짧다 → 체류는 교환 사건 수와 함께, 궤적과 비슷하면 하한으로만 | 흐름 밖: Zn 트랙 MD 보고 꼴 | p.6 · p.9 · Table 5 · 카드 §9 ②
- [m] 같은 카드 | 물 하나를 첫 껍질에서 둘째 껍질로 옮기는 값 (기체 · ref 62) 은 +4.0 / +2.6 kcal/mol 로, 무한히 떼는 값 (+26.2 · riccardi2013) 보다 한 자릿수 작다 → 탈용매화 표에 '떼어 낸 물의 자리' 칸 | 흐름 밖: Zn 트랙 ② | p.8 · 카드 §5-3
- [m] 같은 카드 | 물 하나짜리 복합체만 공유 결합 바구니가 있고 둘부터 사라진다 · 저자는 음전하 상대에서는 전하 이동 항이 필요할지 더 봐야 한다고 남겼다 → 교환은 여섯 배위에서 내고, 이 매개변수를 COO⁻ 계에 바로 쓰지 않는다 | 흐름 밖: Zn 트랙 ① · MD 길 (가) | p.7 · p.10 · Fig. 1–3 · 카드 §0

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 확인 = papers/ grep 2026-12-22 · 없음)

- [n] 69. D'Angelo P, Barone V, Chillemi G, Sanna N, Meyer-Klaucke W, Pavel NV. Hydrogen and Higher Shell Contributions in Zn2+, Ni2+, and Co2+ Aqueous Solutions: An X-ray Absorption Fine Structure and Molecular Dynamics Study. J Am Chem Soc 2002;124:1958–1967. | m (실험 Zn–O 기준) | litdb 카드 없음
- [n] 84. Helm L, Merbach AE. Water exchange on metal ions: experiments and simulations. Coord Chem Rev 1999;187:151–181. | m (물 교환 속도 기준) | litdb 카드 없음
- [n] 62. Tiraboschi G, Gresh N, Giessner-Prettre C, Pedersen LG, Deerfield DW. Parallel ab initio and molecular mechanics investigation of polycoordinated Zn(II) complexes with model hard and soft ligands: Variations of binding energy and of its components with number and charges of ligands. J Comput Chem 2000;21:1011–1039. | m (전하 띤 리간드의 덩어리 에너지) | litdb 카드 없음

## 카드 문제

없음 (새 카드). 원문 문제 12 건은 카드 §9. 다른 카드와의 대조: 수화 자유 에너지의 '실험값' 이 `riccardi2013_…` (Fawcett −493.5) 와 여기 (Marcus −467.7) 에서 25.8 kcal/mol 다르다 — 어느 카드의 잘못이 아니라 단일 이온 기준의 차이다.
