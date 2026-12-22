# batch 303 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-22 · Zn 트랙 Zn-31)

대상: `melse2023_zn2_force_field_benchmark_binding_site_md` · Zn-31 (Zn 배터리 축 · 2 순위 F2 · **전지 논문 아님** — 생체분자 역장 비교)
서지: Okke Melse, Iris Antes, Ville R. I. Kaila, Martin Zacharias, "Benchmarking biomolecular force field-based Zn2+ for mono- and bimetallic ligand binding sites", J. Comput. Chem. 2023, 44(8), 912–926 · DOI 10.1002/jcc.27052 · 본문 15 쪽 + SI 18 쪽

고전 MD + MP2 곡선 — DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 DEM · 가압 계획용이라 해당 없음 · m · n 은 '흐름 밖: Zn 트랙' 으로 적는다.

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

- [m] `melse2023_zn2_force_field_benchmark_binding_site_md` (Melse et al. 2023 J Comput Chem) | 전하 +2 의 12-6 Zn²⁺ 는 결정에서 안 붙어 있는 카복실기 (Glu106) 를 첫 껍질로 당긴다 (산소 최대 1.7 개) → PAA 의 COO⁻ 결합은 역장 두 판에서 같은 방향일 때만 주장 | 흐름 밖: Zn 트랙 허브 §2 MD 길 (가) | p.6 · p.10 · Fig. 5 · 카드 §5-1
- [m] 같은 카드 | 전하 ×0.75 에서 줄어든 0.5 e 를 배위 원자 (카복실 O · 중성 His N) 에 나눠 갚은 방식 A 는 Asp118 이 다른 Zn²⁺ 에까지 붙고 (1.6 · 1.9), 전하 띤 잔기를 ×0.75 한 B–D 는 대부분 0 — 배율은 값과 함께 '어디에 얼마씩 걸었나' 를 적는다 ('이온만 줄인 판' 은 시험 안 됨) | 흐름 밖: Zn 트랙 MD 길 (가) | Table S1 · Fig. S4D · Table S7 · 카드 §5-3
- [m] 같은 카드 | 물 하나의 MP2 곡선에 맞춘 역장이 MD 에서 실패 → 점검은 물 여섯과 COO⁻ 가 섞인 껍질로 | 흐름 밖: Zn 트랙 역장 점검 표 | p.13 · Fig. S5 · 카드 §5-4
- [m] 같은 카드 | 배위수가 1/3 배수로 나온다 = 되풀이가 서로 다른 상태에 머묾 → 이어 붙인 평균 대신 되풀이별 값 · 교환 횟수 | 흐름 밖: Zn 트랙 MD 보고 꼴 | Fig. 5 · p.10–11 · 카드 §9 ⑥

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 확인 = papers/ grep 2026-12-22 · 없음)

- [n] [11] P. Li, B. P. Roberts, D. K. Chakravorty, K. M. Merz, J. Chem. Theory Comput. 2013, 9(6), 2733. | m (12-6 세 묶음 원전) | litdb 카드 없음
- [n] [12] P. Li, K. M. Merz, J. Chem. Theory Comput. 2014, 10(1), 289. | m (12-6-4 원전) | litdb 카드 없음
- [n] [18] Y. Zhang, Y. Jiang, J. Peng, H. Zhang, J. Chem. Inf. Model. 2021, 61(8), 4031. | m (깊은 우물 12-6) | litdb 카드 없음
- [n] [32] E. Duboué-Dijon, P. E. Mason, H. E. Fischer, P. Jungwirth, J. Phys. Chem. B 2018, 122(13), 3296. | m (전하 줄인 Zn²⁺) | litdb 카드 없음

## 카드 문제

없음 (새 카드). 원문 문제 12 건은 카드 §9. 다른 카드와의 대조: `meng2026_phase_inversion_binder_ultrathick_zn_iodine` 의 Zn²⁺ (Amber99SB) 가 여기 NB-Merz 와 같은 LJ 인지 확인할 것 [미확인].
