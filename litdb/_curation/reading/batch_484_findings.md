# 배치 484 정독 근거 (한 편 · 2026-12-31 · 소듐 이온전지 축 SIB-35)

대상: `atwi2022_high_throughput_nmr_shift_prediction_liquid_solution` · SIB-35 (용액 NMR 이동의 자동 계산 절차와 오차 · Mg²⁺ · Li⁺ / DME)
서지: Atwi, Chen, Han, Mueller, Murugesan, Rajput (교신), *An automated framework for high-throughput predictions of NMR chemical shifts within liquid solutions*, *Nat. Comput. Sci.* 2 (2022) 112–122 · DOI 10.1038/s43588-022-00200-9

고전 분자동역학 + DFT + 용액 NMR 이다 — DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 이 배치에 없다 (소듐 축 · 논문의 이온은 마그네슘과 리튬).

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

- [m] `atwi2022_high_throughput_nmr_shift_prediction_liquid_solution` (Atwi et al. 2022 Nat. Comput. Sci. · Mg · Li / DME) | NMR 계산의 오차는 집합과 기준 물질을 붙여야 뜻이 있다: 유기 분자 100개 (TMS 기준 · 보정 없음 · ωB97X/def2-TZVP) 에서 ¹³C MAE 4.92 ppm, 붙은 DME 두 탄소 ((DMSO)₂ + 39.5 기준) 에서 0.09 · 0.26, ²⁵Mg 봉우리 하나에서 0.099. 뒤의 둘은 구조 하나의 차다. 중성 카보닐 열두 탄소는 계산이 figure-read ≈ 2.0–9.5 ppm 높다 (판독). 절대 이동으로 카보네이트 C=O 의 2 ppm 차를 가른다고 말할 수 없다 (닮은 카보닐끼리의 차 · 카보네이트 · 음이온은 시험하지 않음) → 배정에 쓰기 전에 닮은 표준 시료 (EC · DMC · 알킬 탄산염) 로 차의 오차를 재고, 갈라야 할 2 ppm (161 ↔ 159) 보다 작은지 본다 | 흐름 밖: SIB 물음 3 의 판정 기준 | 그림 S4 · S3a · 표 S5 · S11 · 카드 §4-1 · 4-2
- [m] 같은 카드 | 기준 분자의 어느 원자를 쓰느냐로 ¹³C 가 0.85 ppm 바뀐다: 표 S5 의 붙은 DME 는 (DMSO)₂ 의 두 분자 가운데 차폐가 큰 쪽의 두 탄소 평균, 자유 DME 는 네 탄소의 평균이다 (원자료 · 원문에 말 없음). TMS 로 잡으면 네 탄소의 평균 + 39.5 로 잡을 때보다 2.04 ppm 높다 (카드 산술). 같은 기준으로 '붙은 것 − 자유로운 것' 을 내면 기준이 지워지고 두 탄소 모두 0.5 ppm 안에서 맞는다 (카드 산술) → 이동의 절대값보다 같은 계산 안의 차를 싣고, 기준의 평균 방법을 적는다 | 흐름 밖: SIB 물음 3 의 보고 방식 | 표 S5 · 그림 4 · 카드 §4-5
- [m] 같은 카드 | MD 의 배치 이름표가 DFT 로 푼 뒤에는 달라질 수 있다: Li 의 배치 1 · 2 · 4 · 5 (MD 에서 산소 여섯 · 다섯 · 넷 · 넷) 가 모두 산소 여섯이 되고, Mg 의 배치 2 (N 하나) 는 배치 6 (N · O) 과 같은 꼴이 된다 (저장소 좌표 · 원자료). 저자는 Li 배치 5 만 적었다 → 덩어리를 푼 뒤 배위수를 다시 세어 두 칸으로 싣는다 | 흐름 밖: SIB 물음 2 → 1 의 이음새 | 그림 6c · S7 · S17 · 카드 §4-3 · 4-6 · §9 ③
- [m] 같은 카드 | 밀도가 맞아도 껍질은 모른다: 힘장 셋이 밀도를 5 % 안에서 맞히면서 Mg–O(TFSI) 배위수를 3.68 · 2.17 · 0.36 으로 낸다 (1:18 Mg(TFSI)₂/DME). FF2 → FF3 은 분극 말고 Mg 의 LJ 값과 TFSI 전하도 달라 까닭은 갈려 있지 않다 → 퍼텐셜은 배위수 · 확산 · 음이온이 닿는 정도로 함께 시험한다 | 흐름 밖: SIB 물음 2 의 퍼텐셜 검증 | 그림 2c · 표 S4 · S8 · S9 · 카드 §4-7 · §9 ⑤

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 카드 없음 — papers/ 목록 · wishlist · 받을 목록 47 편 12-31 확인)

- [n] (46) Liyana-Arachchi, T. P. et al. Polarizable molecular dynamics and experiments of 1,2-dimethoxyethane electrolytes with lithium and sodium salts: structure and transport properties. J. Phys. Chem. B 122, 8548–8559 (2018). | m (소듐염이 든 DME 의 분극 MD 와 실험 · 여기의 Li 결과를 소듐으로 잇는 자리)
- [n] (17) Gao, P., Zhang, J., Peng, Q., Zhang, J. & Glezakou, V.-A. General protocol for the accurate prediction of molecular ¹³C/¹H NMR chemical shifts via machine learning augmented DFT. J. Chem. Inf. Model. 60, 3746–3754 (2020). | m (신경망으로 고친 ¹³C 오차 5.54 → 2.10 ppm · 표 S11 재인용 · 카보닐에서도 줄어드는지)
- [n] (12) Dracinsky, M., Möller, H. M. & Exner, T. E. Conformational sampling by ab initio molecular dynamics simulations improves NMR chemical shift predictions. J. Chem. Theory Comput. 9, 3806–3815 (2013). | m (구조 여럿의 평균이 이동을 얼마나 고치는지)

## 카드 문제

새 카드다. 다른 카드의 틀린 곳은 찾지 못했다. 원문 문제 11 묶음은 카드 §9 (결론이 바뀌는 것 ①–③ · 값을 옮길 때 조심 ④–⑩ · 오타 수준 ⑪). 전제가 붙은 셈 둘: 낱구조 평균을 더한 −1.99 · −0.50 ppm 은 그림 5 의 기준이 표 S5 의 값이라고 둔 카드 산술이고, 카보닐의 치우침은 그림 S3a 의 벡터 점을 읽은 것이다 (되셈한 MAE 4.91 ↔ 인쇄 4.92).
