# batch 209 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-170)

대상: `yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16` · N-170 (후보 표 밖 · 1저자 12-18 직접 업로드 · 요청 *"7번 논문은 우리 랩실 꺼라서 잘 파악해놔줘"* · DFT / DEM 나눠 쓰기) · 본문 13 쪽 + SI 32 쪽 (그림 S1–S23 · 표 S1–S5 · Note 1 · 누락 없음).
서지: Jonghyeok Yun, Junhee Kang, Taeyoung Yoon, Yeokyung Lee, Soo Young Yang, Jong-Won Lee, *Deciphering and Mitigating Kinetic Bottlenecks in Thick Cathodes for All-Solid-State Batteries Via Hybrid Catholyte Design*, *EcoEnergy* (2026) 00: e70201. DOI `10.1002/ece2.70201`. **우리 랩 논문.**

실험 + 연속체 전기화학 모델 논문이다 — DEM · MPM · FEM 역학 계산 0 · DFT 0.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (분리막 LPSC 100 mg 을 100 MPa 로 누른 한 점뿐 · 기공 · 밀도 측정 없음 · 진밀도 1.64 g cm⁻³ 는 참고 S3 인용으로 랩 표준과 같다 — 카드 §3-1 · 표 S1)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (운전 중 150 MPa 유지 · 탈압 측정 없음)

## c — 항복·경도·크리프와 환산

- [c] `yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16` | AFM pinpoint force spectroscopy 탄성률 LZC 20.1 ± 0.4 · LPSC1.6 17.2 ± 0.2 GPa · NCM811 120–150 GPa (인용 [60, 61]) — 탄성률만 · 항복 · 경도 없음 · 맞춤 모형 · 압흔 깊이 미기재 | 카드 §3-6 · p.7 · Fig. S18 | [인쇄] | 국소 압흔 탄성률 — 우리 DEM E_eff (연화값) 와 다른 양 · 일축 항복 환산 없음

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

- [d] `yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16` | 정성 주장만: 무른 LZC 나노 껍질 (≈17 nm · 20 GPa) 이 단단한 NCM (120–150 GPa) 과 LPSC1.6 사이의 '중간 SE 층' 이 되어 *"During electrode pressing, the conformal coating accommodates local surface asperities and promotes continuous interfacial connectivity"* — 하중 · 접촉 면적 측정 없음 · 근거는 SEM 빈틈 4.0 → 2.8 % 하나 | 카드 §3-6 · §10-13 · p.7 · Fig. 4D · S17 | [인쇄] | 400 MPa 복합층 · 시험 안 된 역학 주장

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 경고·증거

이 배치에 없음 (3D 모델만 · 2D 와 견주지 않는다 · SEM 빈틈은 2D 단면 비율인데 3D 로 옮기는 말 없음)

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음 (모델 기하는 '4 µm NCM 무작위 쌓기 + SE 채움' — 쌓기 방법 [미확인] · DEM 압밀 결과를 넘긴 것이 아니다)

## i — 복합양극의 압력별 기공

- [i] `yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16` | 400 MPa 한 점: 계산 기공률 18.6 % (적재량 · 두께 · 조성 · 진밀도 — NCM 4.79 · SE 1.64 · C 2.1 · 82 : 17 : 1 wt%) · 고체 기준 NCM 61.22 · SE 37.07 · C 1.70 vol% · SEM 이진화 빈틈 4.0 % (LPSC1.6) · 2.8 % (LZC 코팅) | 카드 §3-1 · §3-6 · 표 S1 · SI Note 1 · p.7 · p.11 | [인쇄] | 압력 한 점 · 누른 뒤 해체 · 두 정의가 6 배 다르다 · 두께 SEM 은 ±1 µm 수준 일치 (40.2 · 201 µm [카드 산술])

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] `yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16` | 3D 모델 = 강체 구 + SE 연속 채움 · 압밀 · 변형 · 접촉 저항 없음 · 기공을 기하에 넣었는지 불명 · 코팅 두께 최적화 안 함 (원문 p.7) · 압력은 150 MPa 고정 (압력 의존 없음) | 카드 §7-2 · §10-11 · §10-13 · §10-14 | [인쇄] / [카드 해석] | —

## k — DEM의 한계

- [k] `yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16` (Yun et al., 2026, *EcoEnergy*) | **말 없음** (DEM 을 쓰지 않는다). 닿는 문장: *"Since the ionic transport in sulfide-based ASSBs is confined to pre-established percolation networks formed by discrete SE particles, increasing electrode thickness not only lengthens the ionic transport distance but also magnifies tortuosity and contact heterogeneity within the composite cathode"* | p.2 · 카드 §7-2 | [인쇄] | DEM 한계가 아니라 이산 입자 망의 서술

## l — 소성변형이 왜 어려운가

- [l] `yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16` (Yun et al., 2026, *EcoEnergy*) | **말 없음** (입자 소성 · 대변형을 다루지 않는다 · 3D 모델 입자는 강체 icosphere) | 카드 §7-2 | — | —

## m — 받아들일 통찰

- [m] `yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16` | δ 식 (Newman–Tobias · 식 1) 으로 σ_ion,eff 를 '두께 L · 전류 j 에서 반응이 고른가' 로 옮긴다 — 우리 압밀 구조 σ 결과의 보고 방식 · α n_e (= 0.5 로 재현) 와 σ_e 를 같이 밝혀야 한다 | 단계 7 · 흐름 밖: 접촉망 수송 결과를 전극 설계 언어로 | 카드 §3-3 · §9-① · SI p.8–9 | [인쇄] / [카드 산술]
- [m] `yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16` | 같은 셀에서 기공 정의 둘 (계산 18.6 % ↔ SEM 이진화 4.0 %) 이 나란하다 — 우리 기공률 연산자를 인용할 때 정의 · 연산을 같이 싣는 근거 | 단계 0 | 카드 §3-1 · §3-6 · §10-13 | [인쇄]
- [m] `yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16` | 3D 전기화학 모델 입력표 (표 S2 · 4 µm 구 · 20 × 20 × L 상자 · i₀ 10 A m⁻² · D 5e-13 m² s⁻¹) 가 '압밀 없는 CONTACT_FREE 기하' 기준선 — 같은 모델에 우리 DEM 압밀 구조를 넣는 비교로 접촉 · 압밀 몫을 가를 수 있다 | 단계 7 · 흐름 밖: 우리 랩 전기화학 모델과의 연결 | 카드 §3-4 · §9-② | [인쇄] / [카드 해석]
- [m] `yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16` | 함정: 같은 논문 안 σ_e 입력 셋 (δ 0.40 · 3D 100 · 측정 3.02 mS cm⁻¹) · 표 S3–S5 CPE 단위 mF ↔ µF · Fig. 2D ↔ S16 위치 색 반대 · 168.5 mAh g⁻¹ 출처 — 랩 논문 값을 인용할 때 원문 대조 | 흐름 밖: 랩 논문 인용 | 카드 §10 | [인쇄] / [판독]

## n — 논문 에이전트 후보

- [n] J. Hartel, L. Ketter, E. Schlautmann, et al., "On the Role of Reaction Current Distribution to Attain Competitive Solid-State Batteries," Angew. Chem. Int. Ed. 65, no. 20 (2026): e2890151 (DOI 10.1002/ange.2890151 — 접두어 문제) | m (δ 식을 황화물 복합양극에 옮긴 논문 — 앞선 예 Bradbury 2023 · Bernges 2025 · Hartel 원문 p.2 · 카드 §3-3 · §13) | litdb 확인: papers/ 에 hartel · 2890151 없음
- [n] M. S. R. Limon, C. W. Duffee, Z. Ahmad, "Constriction and Contact Impedance of Ceramic Solid Electrolytes," ACS Energy Lett. 10, no. 4 (2025): 1999–2006 · DOI 10.1021/acsenergylett.5c00032 | j · m (협착 · 접촉 임피던스 — 우리 Holm 접촉망 · 카드 §13) | litdb 확인: limon · 5c00032 없음
- [n] H.-S. Kim, J. Y. Jung, K. Kim, et al., "Functionalized Electrode Additive for Simultaneously Reinforcing Chemo-Mechanical Properties of Millimeter-Thick Dry-Electrode for High-Energy all-Solid-State Batteries," Adv. Energy Mater. 14 (2024): 2303965 | i (빈틈 없는 57.7 mg cm⁻² 건식 후막 · 압력 균일 · 카드 §13) | litdb 확인: 202303965 없음
- [n] M. Otoyama, T. Yamaoka, H. Ito, et al., "Visualizing Local Electrical Properties of Composite Electrodes in Sulfide All-Solid-State Batteries by Scanning Probe Microscopy," J. Phys. Chem. C 125, no. 5 (2021): 2841–2849 · DOI 10.1021/acs.jpcc.0c10148 | m (KPFM ΔΦ 해석 근거 · 카드 §13) | litdb 확인: otoyama 카드 없음 (다른 카드가 인용만)

## 카드 문제

없음 — 원문 쪽 어긋남 14 곳은 카드 §10 에 적었다 (168.5 출처 · Fig. 2D / S16 범례 · ΔΦ 코팅 전후 같음 · KPFM 주사 크기 · EIS '7–5 mHz' · 참고 [10] [11] 중복 · [44] DOI 접두어 · [59] 인용 · σ_e 입력 셋 · 문헌 σ_ion · 모델 음극 · CPE 튐 · 기공 정의 · 반복 없음).
