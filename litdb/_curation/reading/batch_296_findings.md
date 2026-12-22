# batch 296 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-22 · Zn 트랙 Zn-24)

대상: `wang2018_zntfsi_litfsi_water_in_salt_solvation_zn_anode` · Zn-24 (Zn 배터리 축 · 2 순위 D6 'Zn²⁺ 용매화 · 탈용매화 DFT 방법 — 기본')
서지: Wang (Fei), Borodin, Gao, Fan, Sun, Han, Faraone, Dura, Xu (교신), Wang (Chunsheng · 교신), *Highly reversible zinc metal anode for aqueous batteries*, *Nat. Mater.* 17 (2018) 543–549 · DOI 10.1038/s41563-018-0063-z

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

- [m] `wang2018_zntfsi_litfsi_water_in_salt_solvation_zn_anode` (Wang et al. 2018 Nat. Mater.) | 연속 용매 안에서 [Zn(H₂O)₆]²⁺ 의 물 넷 · 여섯을 TFSI⁻ 둘 · 셋으로 바꾸는 ΔG 가 +0.7 · +2.4 / +3.1 kcal/mol 인데 표준 상태가 없다 — 물 농도 항만 +9.5 · +14.3 kcal/mol (카드 산술) 이라 놓여난 물 수가 다른 교환끼리는 보정 전 · 후를 같이 싣는다 | 흐름 밖: Zn 트랙 허브 §2 ① · §2-1 표준 상태 줄 | 표 S3 · SI p.5–6 · 카드 §4-2
- [m] 같은 카드 | [Zn(H₂O)₅(H₂O)]²⁺ 가 물 여섯보다 0.8 kcal/mol 안정 — 첫 점검에서 6 과 5 + 1 을 둘 다 낸다 | 흐름 밖: Zn 트랙 §4 첫 검증 | 표 S3 · 카드 §8
- [m] 같은 카드 | 수화 자유 에너지가 물 개수에 따라 −480 → −464 로 줄어드는 것은 물을 낱개로 셈한 자국으로 보인다 (riccardi2013 원자료의 낱개 셈 −481.1 → −466.9 와 같은 꼴) — 절대 수화 값으로 수준을 점검할 때 셈법을 먼저 정한다 | 흐름 밖: Zn 트랙 공통 틀 | 표 S2 · 카드 §4-3
- [m] 같은 카드 | Zn²⁺ 껍질의 음이온 · 물 교환은 상온에서 1000 ns 넘게 걸린다고 저자가 어림했고, 393 K 에서도 150 ns 동안 알짜 교환이 0 이다 — 상온 10 ns MD 의 껍질은 시작 구조일 수 있어 시작 둘 · 교환 사건 수를 싣는다 | 흐름 밖: Zn 트랙 MD 길 (가) | SI p.4 · 그림 S7 · 카드 §9-①
- [m] 같은 카드 | 역장을 끝점 (물 여섯) 에 맞추면 중간 배위 (물 넷) 가 24 kcal/mol 어긋난다 — 역장 점검 표에 중간 배위를 넣는다 | 흐름 밖: Zn 트랙 MD 길 (가) | 표 S1 · 카드 §5-1

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 확인 = papers/ grep 2026-12-22 · 없음)

- [n] [50] Amin, E. A. & Truhlar, D. G. Zn coordination chemistry: development of benchmark suites for geometries, dipole moments, and bond dissociation energies and their use to test and validate density functionals and molecular orbital theory. J. Chem. Theor. Comput. 4, 75–85 (2008) | m (Zn 착물 범함수 벤치마크 · 공통 틀) | litdb 카드 없음
- [n] [SI 2] Asthagiri, D., Pratt, L. R., Paulaitis, M. E. & Rempe, S. B. Hydration Structure and Free Energy of Biomolecularly Specific Aqueous Dications, Including Zn2+ and First Transition Row Metals. J. Am. Chem. Soc. 126, 1285–1289 (2004) | m (수화 자유 에너지 기준 −471.1 · −458.1) | litdb 카드 없음
- [n] [24] Suo, L. et al. 'Water-in-salt' electrolyte enables high-voltage aqueous lithium-ion chemistries. Science 350, 938–943 (2015) | m (진한 전해질의 원조 · 역장 출처) | litdb 카드 없음

## 카드 문제

없음 (새 카드). 원문 문제 14 건은 카드 §9.
