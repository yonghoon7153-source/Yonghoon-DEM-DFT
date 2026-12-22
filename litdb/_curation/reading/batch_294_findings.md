# batch 294 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-22 · Zn 트랙 Zn-22)

대상: `li2023_eutectic_electrolyte_solvation_anodeless_zn` · Zn-22 (Zn 배터리 축 · 2 순위 D4 'Zn²⁺ 용매화 · 탈용매화 DFT 방법')
서지: Li (Chang), Kingsbury, Thind, Shyamsunder, Fister, Klie, Persson (교신), Nazar (교신), *Enabling selective zinc-ion intercalation by a eutectic electrolyte for practical anodeless zinc batteries*, *Nat. Commun.* 14 (2023) 3067 · DOI 10.1038/s41467-023-38460-2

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

- [m] `li2023_eutectic_electrolyte_solvation_anodeless_zn` (Li et al. 2023 Nat. Commun.) | 교환 ΔG 에 들어가는 자유 물의 값을 물 한 분자에서 가져오느냐 물 12 개 덩어리의 1 개당으로 두느냐에 따라 물 하나에 28.0 kJ/mol (0.29 eV) 이 바뀐다 — 식 3 은 −62.4 → −6.4 kJ/mol (카드 산술) · 우리 ① 은 물 기준을 결과 전에 한 줄로 정하고 다른 기준 값을 곁에 | 흐름 밖: Zn 트랙 허브 §2 ① · §2-1 표준 상태 줄 | p.10 · 그림 S40 · 카드 §4-2
- [m] 같은 카드 | 같은 역장에서 공용매 전하 배율 하나로 완전 수화가 ≈ 13 ↔ ≈ 42 % 로 바뀌고, 배율은 원하는 결론에 맞춰 골랐다 — MD 를 하면 배율 두 판을 싣고 맞춘 대상을 검증 근거로 다시 쓰지 않는다 | 흐름 밖: Zn 트랙 MD 길 (가) | p.10 · 그림 S38 · 카드 §9-⑥
- [m] 같은 카드 | 두 교환 값을 서로 빼면 (물이 지워짐) 리간드 하나 차가 −2.28 eV 로 드러난다 — 우리 교환 표에 '리간드 ↔ 리간드 차' 검산 줄 | 흐름 밖: Zn 트랙 ① | 그림 1g · 식 3 · 4 · 카드 §4-3
- [m] 같은 카드 | 껍질이 같다는 두 전해질에서 R_ct 활성화 에너지가 41.65 ↔ 65.15 kJ/mol — 이 양은 탈용매화만의 값이 아니다 (저자도 겉막 이동으로 해석) | 흐름 밖: Zn 트랙 ② · 채정 Fig 2 | p.6 · 그림 4c
- [m] 같은 카드 | EXAFS 의 1.60 Å 는 위상 보정 없는 자리라 Zn–O 길이가 아니다 (같은 논문 MD 첫 봉우리 ≈ 2.1–2.2 Å 판독) — 첫 검증의 거리 기준은 보정된 문헌으로 | 흐름 밖: Zn 트랙 §4 첫 검증 | p.2 · 그림 S39 · 카드 §9-③

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 확인 = papers/ grep 2026-12-22 · 없음)

- [n] [59] Li, Z., Song, L. F., Li, P. & Merz, K. M. Systematic parametrization of divalent metal ions for the OPC3, OPC, TIP3P-FB, and TIP4P-FB water models. J. Chem. Theory Comput. 16, 4429–4442 (2020) | m (MD 길 (가) 의 Zn²⁺ 매개변수) | litdb 카드 없음
- [n] [44] Kirby, B. J. & Jungwirth, P. Charge scaling manifesto: a way of reconciling the inherently macroscopic and microscopic natures of molecular simulations. J. Phys. Chem. Lett. 10, 7531–7536 (2019) | m (전하 배율 근거) | litdb 카드 없음
- [n] [39] Kundu, D. et al. Aqueous vs. nonaqueous Zn-ion batteries: consequences of the desolvation penalty at the interface. Energy Environ. Sci. 11, 881–892 (2018) | m (② 활성화 에너지의 기준 논문) | litdb 카드 없음

## 카드 문제

없음 (새 카드). 원문 문제 21 건은 카드 §9.
