# batch 267 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · Zn 트랙 Zn-5)

대상: `wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2` · Zn-5 (Zn 배터리 축 1 순위 6 편 가운데 5 번 · 요청 PPT 'CMC · CTS · HTCC 의 ESP (폴리요오드 쪽)')
서지: Wei, Zhang, Liu, Liang, Hou, Du, Huang, Yang (Kexin), Yang (Le), Yin, *Electrostatic Confinement of Polyiodides by Cationic Biomass-Binder Toward High-Performance and Sustainable Aqueous Zinc–Iodine Batteries*, *ChemSusChem* 19 (2026) e71068 · DOI 10.1002/cssc.71068

실험 + 기체상 분자 DFT (Gaussian16 · B3LYP-D3(BJ)/def2-SVP // M06-2X-D3/def2-TZVP · Multiwfn) — DEM 0 · MPM 0 · MD 0 · 가압 0. 질문 a–l 은 DEM · 가압 계획용이라 거의 해당 없음 · m · n 은 '흐름 밖: Zn 트랙' 으로 적는다.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (고체전해질 · 가압 없음).

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음.

## c — 항복·경도·크리프와 환산

이 배치에 없음 (바인더 기계 시험은 테이프 박리 · 180° 접힘 정성뿐 · 수치 0).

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

이 배치에 없음 (수계 Zn–I₂ 양극 · 탄소천 위 슬러리 · 압력 · 기공 측정 0).

## j — 카드가 스스로 적은 한계 가운데 가압 · 탈압과 닿는 것

이 배치에 없음. (계산 한계로는 원문 SI p.5 '용매 환경을 고려하지 않아 절대 결합 에너지에 영향' · 카드 §4 · §10-⑤.)

## k — DEM 의 한계

말 없음 (DEM 을 쓰지 않음).

## l — 소성변형이 왜 어려운가

말 없음.

## m — 받아들일 통찰

- [m] `wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2` (Wei et al. 2026 ChemSusChem) | 전하가 다른 덩어리 (CMC −1 · CTS 0 · HTCC +1) 를 기체상에서 I⁻ · I₃⁻ · I₅⁻ 와 붙이면 순서 · 크기가 알짜 전하 쿨롱 항으로 정해진다 (HTCC −3.1 ~ −3.4 · CMC +0.9 ~ +1.1 eV) · 같은 그림의 중성 I₂ 는 −0.15 ~ −0.30 eV 로 바인더 차이가 작다 | 흐름 밖: Zn 트랙 계획 §2 ④ (연속 용매 · 흡착과 전하 배척을 갈라서) | 그림 1b · p.2 · SI p.5 · 카드 §3-1 · §4-4
- [m] 같은 카드 | 원문 스스로 'adsorption energy alone is insufficient to guarantee effective polyiodide confinement under realistic electrolyte conditions' (DFT 는 CTS–I₅⁻ 유리 · Raman · XPS 에 I₅⁻ 없음) — 우리 보고서에서 기체상 결합 대신 용매 안 교환 · 분광 유무를 고른 이유로 인용 | 흐름 밖: Zn 트랙 보고 방식 | p.3 · `txt_p3_cts_i5_dft_vs_spectra_discrepancy`
- [m] 같은 카드 | ESP 를 분자마다 다른 색 끝값으로 그리면 그림끼리 못 견주고 표지 뒤바뀜도 생긴다 (HTCC 색 막대) — 한 눈금 · 끝값 고정 · 등치면 값 · a.u. + kcal/mol 병기 | 흐름 밖: Zn 트랙 계획 §2 ③ | 그림 1a · 카드 §10-①②
- [m] 같은 카드 | 용량을 I₂ 질량만으로 나누면 AC (40 wt%) 이중층 몫이 섞여 이론 211 mAh/g 를 넘는 값 (216.4) 이 나온다 — 실험 원고 (채정) 의 용량 정규화 점검 항목 | 흐름 밖: Zn 트랙 실험 대조 | p.6 · SI p.4 · 그림 S11 · 카드 §10-⑨

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 확인 = papers/ grep DOI · 저자 · 제목 2026-12-21 · 없음)

- [n] [31] L. Zhou, G. Zhang, J. Guo, et al., "Electrostatic–Immobilized Polyiodides via Bifunctional Quaternary Ammonium Binder for Shuttle–Free and Ultra–Stable Zn–I2 Batteries," Advanced Functional Materials 36 (2026): e13527 (서지 일부만 — DOI 는 권호 링크) | m (4 차 암모늄 바인더 · SI 가 CDD 방법 출처로 인용 · 같은 계산 꼴의 원조인지) | litdb 카드 없음
- [n] [25] X. Wu, R. Zhang, H. Wang, et al., "Building a High-Performance Zn–I2 Battery With a Green and Affordable Cationic Cellulose Binder," ACS Sustainable Chemistry & Engineering 12 (2024): 15528, DOI 10.1021/acssuschemeng.4c05339 | m (양이온 셀룰로스 · 우리 셀룰로스 덩어리와 같은 등뼈) | litdb 카드 없음
- [n] [28] J.-L. Yang, H.-H. Liu, X.-X. Zhao, et al., "Janus Binder Chemistry for Synchronous Enhancement of Iodine Species Adsorption and Redox Kinetics Toward Sustainable Aqueous Zn–I2 Batteries," JACS 146 (2024): 6628, DOI 10.1021/jacs.3c12638 | m (CTS 바인더 원조 · 표 S3 CTS 줄) | litdb 카드 없음
- [n] [27] J. Zhang, C. Qiu, C. Zhou, et al., "Liner-Chain Polysaccharide Binders With Strong Chemisorption Capability for Iodine Species Enables Shuttle-Free Zinc-Iodine Batteries," Nano Energy 133 (2025): 110519, DOI 10.1016/j.nanoen.2024.110519 | m (다당류 바인더 · 셀룰로스 계열) | litdb 카드 없음

## 카드 문제

없음 (새 카드 · 다른 카드의 2 차 인용 대조 대상 없음). 원문 문제 23 건은 카드 §10.
