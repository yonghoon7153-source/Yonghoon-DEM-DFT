# batch 245 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-206)

대상: `moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo` · N-206 (후보 표 밖 · 1저자 12-18 업로드 S2 · SDCP 원고 새 참고문헌 묶음 · DFT / DEM 나눠 쓰기) · 본문 17 쪽 · SI 10 쪽
서지: Guy C. Moore, Matthew K. Horton, Edward Linscott, Alexander M. Ganose, Martin Siron, David D. O'Regan, Kristin A. Persson, *High-throughput determination of Hubbard U and Hund J values for transition metal oxides via the linear response formalism*, *Phys. Rev. Materials* 8, 014409 (2024) · DOI 10.1103/PhysRevMaterials.8.014409

DFT 방법 · 데이터 논문이다 — 선형 응답 U · J · 실험 0 · DEM · MPM · FEM 0 · 압력 · 입자 · 기공 축 없음.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (SE · 압축 없음)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음 (기계 물성 0)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 경고·증거

이 배치에 없음

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

이 배치에 없음 (원문의 한계는 값 이전 불가 · 표본 정의 · 캔팅 각 미재현 — 압력과 무관 · 카드 §10)

## k — DEM의 한계

- [k] `moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo` (Moore et al., 2024, *PRM*) | **말 없음** (DEM 을 쓰지 않는다 · 원자 수준 0 K 전자 구조 논문) | — | — | —

## l — 소성변형이 왜 어려운가

- [l] `moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo` (Moore et al., 2024, *PRM*) | **말 없음** | — | — | —

## m — 받아들일 통찰

- [m] `moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo` | SDCP 인용: 'Ni 3d U = 6.2 eV' 는 이 논문 Table I (p.6) · Table II (p.8) · SI p.4 에 **MP 기본값으로** 있다 → 'the Materials Project default' 라벨과 함께 달면 맞고, 이 논문의 선형 응답 값으로 읽히면 틀린다 (이 논문 Ni Ueff 5.2–5.3 · U − J 5.17) | 카드 §7-3 · §11 Q1–Q4 | `tab_1.png` · `tab_2.png` · `txt_si4_mp_default_ni62.png`
- [m] `moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo` | 원문: U · J 는 VASP PAW 투영에 딸려 QE · ABINIT 로 옮길 수 없다 (p.6) · NiO 에서 의사퍼텐셜만 바꿔 U 1.5 ↔ 6.1 (SI Table S1) → 우리 QE 계산에 이 논문의 계산값을 넣지 않는다 · U 를 적을 때 형식 · 코드 · 투영을 함께 적는다 | 카드 §7-1 · §9 | `txt_p6_not_transferable_qe.png` · `tab_S1.png`
- [m] `moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo` | 원소 안 U 분포 σ ≈ 0.8 eV (Ni · Table V) 와 MP 값이 분포 위쪽 가장자리라는 점 → SDCP 미실시 U 민감도 (4 대 6.2) 의 범위를 잡는 근거 (위치만) | 카드 §8-2 | `tab_5.png` · `fig_2.png`
- [m] `moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo` | Ni-d 만 보정하면 LiNiPO₄ 격자가 PBE 보다 나빠지고 O-p U+J 를 더하면 오차가 세 배 준다 (원문) → Ni 화합물 격자 · 결합 길이를 실험과 견주는 문장에 단서로 | 카드 §3-6 · §8-3 | `tab_4.png` · `txt_p11_geometry_op.png`

## n — 논문 에이전트 후보

- [n] L. Wang, T. Maxisch, G. Ceder, "Oxidation energies of transition metal oxides within the GGA+U framework," Phys. Rev. B 73, 195107 (2006) | MP Ueff 맞춤 방법의 원전 · 6.2 의 방법 원출처 (S1 카드 후보와 겹침) | 참고 59 | litdb 카드 없음
- [n] E. B. Linscott, D. J. Cole, M. C. Payne, D. D. O'Regan, "Role of spin in the calculation of Hubbard U and Hund's J parameters from first principles," Phys. Rev. B 98, 235157 (2018) | 스핀 분극 선형 응답 · 'scaled' / 'simple' 사상의 원전 | 참고 5 | litdb 카드 없음
- [n] F. Zhou, M. Cococcioni, C. A. Marianetti, D. Morgan, G. Ceder, "First-principles prediction of redox potentials in transition-metal compounds with LDA+U," Phys. Rev. B 70, 235121 (2004) | Table II 'Reported range' · 선형 응답 U 와 전압 | 참고 29 | litdb 카드 없음

(서지 세부는 원문 참고문헌 목록 그대로 · 제목은 카드가 원 논문에서 확인하지 않음)

## 카드 문제

없음 — 원문 쪽 어긋남 (Table I ↔ Table V 평균 · 표본 수 1000 ↔ 800 ↔ 814 · 수렴 서술 본문 ↔ SI · Table S3 O J 두 행 같음 · 부록 B ↔ Table V · Table S5 셀 크기 · 오타) 은 카드 §10 에 적었다. SI 누락 없음 (ref [77] 나열 항목 전부 SI 에 있음). Fig. 5b 영점 하나는 작성 중 다시 읽어 1.6° → 1.7° 로 고쳤다.
