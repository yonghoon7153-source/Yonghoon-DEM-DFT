# batch 257 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · 후보 표 N-204)

대상: `nadernia2026_dry_mechanochemical_linbo3_coating_hebm_ncm811_lpscl_cathode` · N-204 (1저자 12-18 업로드 I3 + 12-21 다시 업로드 · DFT / DEM 나눠 쓰기 · SI 누락 확인)
서지: Hessam Addin Nadernia\*, Lennart-Benjamin Blume, Christoph Roitzheim, Kevin Voges\*\*, Arno Kwade, Peter Michalowski, Martin Finsterbusch, *Dry mechanochemical production of argyrodite-type all solid-state cathodes: Evaluating the effect of high-energy ball milling and LiNbO₃ coating*, J. Power Sources 696 (2026) 241545, doi 10.1016/j.jpowsour.2026.241545

NCM811 + Li₆PS₅Cl 복합양극을 Emax 고에너지 볼밀로 만들고 LiNbO₃ 를 섞기 · 공분쇄 · 건식 기계화학 코팅으로 넣은 실험 논문 — DEM 0 · DFT 0 · 역학 측정 0. 쪽 = PDF 쪽 (인쇄 쪽과 같음).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (LPSCl 은 NEI d10/d50/d90 = 1/2/7 µm 인용값 (p.2 · ref [26]) 뿐 · 압력 · 기공 0)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음 (SE 변형성은 *"the solid electrolyte's favorable mechanical deformability"* p.5 한 마디)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D→3D 전이의 경고·증거

이 배치에 없음

## h — DEM→FE/MPM 넘김 선례

이 배치에 없음

## i — 복합 양극(AM+SE)의 압력별 기공

- [i] nadernia2026 | 복합양극 70 : 30 wt (+ C65 1/101 은 시료 1 · 2) 를 500 MPa 일축 성형 · 운전 25 MPa — **기공 · 밀도 · 두께 측정 없음** | p.4 · 표 1 | [인쇄 조건] | 조건 꼬리표로만

## j — 카드가 스스로 '못 한다' 고 적은 것

- [j] nadernia2026 | HEBM 효과 (입자 크기 · 접촉 면적 · 변형) 를 *"cannot be fully decoupled"* · ACN 두 원인 *"does not allow these contributions to be quantitatively separated"* · EDX 해상도 ≈1 µm 라 nm 정합성 판정 불가 · 상용 코팅 NCM 비교는 *"not a controlled experiment"* | p.4 · p.6 · p.7 · 카드 §5 | [인쇄] | 가압 · 탈압 계산과 닿는 것은 없음
- [j] nadernia2026 | 카드 [미확인]: 볼 질량 · 장입 · 충전율 (공정 에너지 환산 불가) · 기공률 · 비용량 기준 질량 · 셀 수 | 카드 §14 | [미확인] | —

## k — DEM 의 한계 (원문 문장)

- [k] nadernia2026 (Nadernia · 2026 · J. Power Sources) | 말 없음 — DEM 을 쓰지도 언급하지도 않는다 (같은 그룹 frankenberg2025 는 볼밀 DEM 을 씀) | — | — | —

## l — 소성변형이 왜 어려운가 · 우회 · 비용

- [l] nadernia2026 (Nadernia · 2026 · J. Power Sources) | 말 없음 — 계산 없음.  공정 쪽 관찰 하나: HEBM 10 min 이 다결정 NCM 을 1 차 입자 이하 (< 100 nm) 로 쪼갬 (*"the aggregated polycrystals are effectively separated into primary particles and further milled to sizes less than ~100 nm"*) — 압축 전 AM 파괴 (R7) 의 실례 | p.4 · 그림 4c | [인쇄 · 그림 1 장] | 파괴 에너지 · 기준 없음

## m — 받아들일 통찰

- [m] nadernia2026 | **밀링 전처리 복합체의 AM 크기**: DEM 단계 5 설정에서 AM 입도를 원료 사양 (µm) 이 아니라 밀링 뒤 입도로 받는다 — 단계 5 · 후보 D0 · 왜: 그림 4c (3–4 µm → < 100 nm · p.4)
- [m] nadernia2026 | **EIS 배정 검산**: 문헌 R_int 를 쓸 때 C_eff (Brug) · f_char 를 다시 계산하고 f_char 가 측정 창 안인지 칸을 둔다 — 흐름 밖: B-Rint 계면 저항 문헌 대조 — 왜: 표 S-1 11 쌍 중 1 쌍 100 배 어긋남 (LNO 1.5 R4 4.7 Hz ↔ 466 Hz) · Ref · HEBM R4 f_char < 0.1 Hz (카드 §4-6)
- [m] nadernia2026 | **'% 향상' 분모 확인**: 문헌 향상률은 원 그림 값으로 다시 낸다 — 흐름 밖: 덱 · 원고 인용 — 왜: 원문 48 % ↔ 그림 판독 +92 % (카드 §12-1)

## n — 논문 에이전트 후보

- [n] F. Walther, F. Strauss, X. Wu, B. Mogwitz, J. Hertle, J. Sann, et al., The working principle of a Li2CO3/LiNbO3 coating on NCM for thiophosphate-based all-solid-state batteries, Chem. Mater. 33 (2021) 2110–2125, doi 10.1021/acs.chemmater.0c04660 | 질문 m (피복 정량 · 코팅이 실제로 덮는 몫) · 카드 §15 · §4-4 | litdb 확인: papers/ 에 walther2021 · DOI 없음 (walther2020 은 다른 논문)
- [n] J.-U. Cho, R. Rajagopal, D.H. Yoon, Y.J. Park, K.-S. Ryu, Control of side reactions using LiNbO3 mixed/doped solid electrolyte for enhanced sulfide-based all-solid-state batteries, Chem. Eng. J. 452 (2023) 138955, doi 10.1016/j.cej.2022.138955 | 이 논문과 반대 결과 (LNO 섞기 효과) — 카드 §5 ⑥ | litdb 확인: DOI · 제목 없음
- [n] J. Ruhl, L.M. Riegger, M. Ghidiu, W.G. Zeier, Impact of solvent treatment of the superionic argyrodite Li6PS5Cl on solid-state battery performance, Adv. Energy Sustain. Res. 2 (2021) 2000077, doi 10.1002/aesr.202000077 | 용매 (ACN) 공정이 LPSCl 에 주는 영향 · EIS 배정 — 카드 §5 ⑦ · §15 | litdb 확인: 없음
- [n] Y.-J. Kim, R. Rajagopal, S. Kang, K.-S. Ryu, Novel dry deposition of LiNbO3 or Li2ZrO3 on LiNi0.6Co0.2Mn0.2O2 for high performance all-solid-state lithium batteries, Chem. Eng. J. 386 (2020) 123975, doi 10.1016/j.cej.2019.123975 | 건식 코팅 선례 (흐름 밖 m) | litdb 확인: 없음
- [n] M. Batzer, K. Voges, W. Wang, P. Michalowski, A. Kwade, Systematic evaluation of materials and recipe for scalable processing of sulfide-based solid-state batteries, Mater. Today Commun. 30 (2022) 103189, doi 10.1016/j.mtcomm.2022.103189 | 같은 그룹 셀 · 조제 원전 (단계 5 조건) | litdb 확인: 없음

## 카드 문제

- 원문 문제 20 건은 카드 §12 (48 % 분모 · '최고' 판정 · Reference 불일치 · 범례 5 wt% · LNO 시료 이름 뒤바뀜 · 표 S-1 f_char 100 배 · 측정 창 밖 R4 · '한 자릿수' 기준 · 두 점 단조 · 탄소 등 통제 · 없는 0.5 wt% 셀 · 'CAM 200 mg' · 피복 서술 충돌 · AI 분석 고지 · Li₃NbO₄ · 그림 4a 눈금 · LNO 크기 두 서술 · NCM 비정질화 근거 · 참고 번호 · 반복 0).
- 다른 카드와 어긋남: 찾지 못함 (frankenberg2025 의 LPSCl 은 다른 등급 · 어긋남 아님).
