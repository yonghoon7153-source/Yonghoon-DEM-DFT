# batch 293 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-22 · Zn 트랙 Zn-21)

대상: `ji2026_hydrogel_electrolyte_multiscale_dft_md_review_zn` · Zn-21 (Zn 배터리 축 · 2 순위 묶음 D3 · 하이드로겔 전해질의 계산 리뷰)
서지: Ji (Zhen · 공동 1), Zhao (Yingliang · 공동 1), Zhang (Xianfu), Wang, Jia, Fang, Zhang (Long · 교신), Hou (교신), *Multiscale Computational Insights for Hydrogel Electrolytes in Aqueous Zinc Metal Batteries*, *Adv. Energy Mater.* 2026, 16, e71071 · DOI 10.1002/aenm.71071

리뷰 · 자체 계산 0 · DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 DEM · 가압 계획용이라 해당 없음 · m · n 은 '흐름 밖: Zn 트랙' 으로 적는다.

## a — 순수 SE의 압력별 기공 곡선

카드에 없음 (Zn 축).

## b — 탈압 때 되돌아오는 양과 측정법

카드에 없음 (Zn 축).

## c — 항복·경도·크리프와 환산

카드에 없음 (Zn 축). 재료별 영률 막대 (Fig. 4) 는 겔 1 mPa–10 MPa (본문은 0.1 Pa–10 MPa) 로, 항복 · 경도 값이 아니다.

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

카드에 없음 (Zn 축).

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

카드에 없음 (Zn 축).

## f — MPM 접촉·강체 결합·해상도

카드에 없음 (Zn 축).

## g — 2D → 3D 전이

카드에 없음 (Zn 축).

## h — DEM 에서 FE · MPM 으로 넘긴 선례

카드에 없음 (Zn 축). 유한요소는 전기장 · 농도 모사 (ref 57) 이고 입자 모형에서 넘긴 것이 아니다.

## i — 복합 양극 (AM + SE) 의 압력별 기공

카드에 없음 (Zn 축).

## j — 카드가 스스로 적은 한계 가운데 가압 · 탈압과 닿는 것

카드에 없음 (Zn 축).

## k — DEM 의 한계

카드에 없음 (Zn 축).

## l — 소성변형이 왜 어려운가

카드에 없음 (Zn 축).

## m — 받아들일 통찰

- [m] `ji2026_hydrogel_electrolyte_multiscale_dft_md_review_zn` (Ji et al. 2026 AEM) | 같은 이름 'Zn²⁺–H₂O 결합 에너지' 가 한 리뷰 안에서 −0.032 · −0.31 · −4.53 · −4.61 · −5.36 eV — 반응식 · 전하 · 용매 · 부호를 표 머리에 적고 물 하나의 결합을 같은 수준의 잣대로 싣는다 | 흐름 밖: Zn 트랙 ① | p.11 · p.14 · p.21 · p.22 · Fig. 7g · 카드 §3a
- [m] 같은 카드 | [Zn(H₂O)₆]²⁺ 의 물 하나를 황산 에스터 음이온으로 바꾸는 자유 에너지 −4.33 kcal/mol (−0.19 eV) — 우리 교환과 같은 꼴 · 원 논문 [145] 확인 뒤 둘째 대조점 후보 | 흐름 밖: Zn 트랙 ① | p.19 · Fig. 10e · 카드 §3b
- [m] 같은 카드 | –SO₃⁻ 겔 옆 I 하나의 이동 언덕 ≈ 0.7 eV ↔ 중성 PAM 0.02 eV 인데, 이웃 논문의 음이온 겔–I₃⁻ 결합은 figure-read ≈ −0.32 eV 로 끌림 — '붙는 힘' 과 '지나가는 언덕' 을 갈라 적고 중성 대조와의 차로 읽는다 | 흐름 밖: Zn 트랙 ④ · ⑤ | p.27 · Fig. 15d · 15i · 카드 §3d
- [m] 같은 카드 | MD 의 흔한 고장 넷 (6 으로 안 나눔 의심 · 70 ps 구간 · 큰 음이온이 H₃O⁺ 보다 빠름 · 물 RDF 에 H 가 섞인 듯한 ≈ 2.7 Å 봉우리) — 순수 물 D 와 MSD 길이를 결과 전에 점검 | 흐름 밖: Zn 트랙 MD 길 | Fig. 7h · 14d,e · 카드 §3f

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 확인 = papers/ grep DOI 2026-12-22 · 없음)

- [n] [194] J.-L. Yang, T. Xiao, T. Xiao, et al., "Cation-Conduction Dominated Hydrogels for Durable Zinc–Iodine Batteries," Advanced Materials 36 (2024): 2313610, https://doi.org/10.1002/adma.202313610 | m (⑤ 투과 장벽의 계산 선례) | litdb 카드 없음
- [n] [207] J.-L. Yang, Z. Yu, J. Wu, et al., "Hetero-Polyionic Hydrogels Enable Dendrites-Free Aqueous Zn-I2 Batteries with Fast Kinetics," Advanced Materials 35 (2023): 2306531, https://doi.org/10.1002/adma.202306531 | m (④ 음이온 · 중성 · 양이온 고분자의 요오드종 결합) | litdb 카드 없음
- [n] [145] G. Guo, C. Ji, H. Mi, et al., "Zincophilic Anionic Hydrogel Electrolyte with Interfacial Specific Adsorption of Solvation Structures for Durable Zinc Ion Hybrid Supercapacitors," Advanced Functional Materials 34 (2024): 2308405, https://doi.org/10.1002/adfm.202308405 | m (① 교환 자유 에너지) | litdb 카드 없음
- [n] [171] C. Tian, J. Wang, R. Sun, et al., "Improved Interfacial Ion Migration and Deposition through the Chain-Liquid Synergistic Effect by a Carboxylated Hydrogel Electrolyte for Stable Zinc Metal Anodes," Angewandte Chemie International Edition 62 (2023): 202310970, https://doi.org/10.1002/anie.202310970 | m (–COO⁻ 겔의 DFT + MD) | litdb 카드 없음
- [n] [190] M. Hartmann, T. Clark, and R. van Eldik, "Hydration and Water Exchange of Zinc(II) Ions. Application of Density Functional Theory," Journal of the American Chemical Society 119 (1997): 7843–7850, https://doi.org/10.1021/ja970483f | m (① · ② 정의의 기본 논문) | litdb 카드 없음

## 카드 문제

없음 (새 카드). 원문 문제 18 건은 카드 §10. 허브 §2-1 의 '투과 장벽 계산 0' 은 이 리뷰의 [194] 로 '고분자 토막 옆 I 하나 — 하나' 가 된다 (고치지 않고 알린다).
