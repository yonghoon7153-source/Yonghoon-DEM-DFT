# batch 221 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · N-182)

대상: `cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse` · N-182 (후보 표 밖 · 1저자 12-18 직접 업로드 B7 · 'dft, dem 잘 분류해서' · '정식본이니까 차이 보고 이걸로' · SI 누락 보고 요청) · 본문 12 쪽 + SI 3 쪽 · Research Square 프리프린트 대조
서지: Jemma L. Cox, Jack M. Hemingway, James A. Quirk, Erli Lu, James A. Dawson, *Influence of pressure on structure, stability and ionic conductivity of lithium argyrodite solid electrolytes*, *npj Energy Mater.* 1, 7 (2026) · DOI 10.1038/s44456-026-00009-1

이론 계산 논문이다 (DFT · AIMD · HSE06 · 포논) — DEM · MPM · FEM 0 · 실험 0.  압력 = 주기 단위세포에 거는 등방 정수압 0–10 GPa.  PDF 쪽 = 인쇄 쪽 (본문 · SI 모두).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (기공 없는 단결정 셀 · 압력–격자 곡선만 — 카드 §3a)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (탈압 계산 0 · 0 K 전 이완 각 압력 독립)

## c — 항복·경도·크리프와 환산

이 배치에 없음 (체적 계수 28.7 / 29.0 GPa 는 Deng 2016 인용 · 이 논문 격자로 할선 B ≈33 GPa (0–1 GPa) [카드 산술] — 항복 · 경도 없음)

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

- [j] `cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse` | 최저 0 아닌 압력 1 GPa = 우리 300 MPa 의 3.3 배 · 적층압 (20–100 MPa · ref 41 인용) 의 10–50 배 — 저자 *"Clearly, these pressures are far beyond the scope of typical device operation values but are appropriate for probing intrinsic or limiting behaviour"* | 카드 §11-1 / p9 · `txt_p9_pressures_far_beyond_device.png` · p2 · `txt_p2_stack_pressure_20_100mpa.png` | [인쇄] · [카드 산술] | 등방 정수압 · 단결정 · 0 K 이완
- [j] `cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse` | 600 K σ 의 0 → 1 GPa 변화 Cl −30 % · Br ≈−1 % · Cl₀.₅Br₀.₅ −13 % · Cl₀.₂₅Br₀.₇₅ −6 % · Cl₀.₇₅Br₀.₂₅ −18 % → 0.3 GPa 선형 축소 ≈0–9 % (압밀 펠릿 벌크 σ 의 압력 무관 가정에 대한 결과 전 대조) | 카드 §3d · §11-2 / `Fig. 7a` (p8) | [판독] · [카드 산술 · 선형 가정] | 75 % 무질서 · 52 원자 · 배열 하나 · 600 K
- [j] `cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse` | 52 원자 셀 유한 크기 — 저자 *"Although the use of this small cell may lead to an overestimation of absolute conductivities resulting from finite size effects, our focus is on trends rather than absolute values."* | 카드 §4c / p9 · `txt_p9_aimd_52atom_finite_size.png` | [인쇄] | 절대값 인용 금지

## k — DEM의 한계

- [k] `cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse` (Cox et al., 2026, *npj Energy Mater.*) | **말 없음** (DEM 을 쓰지 않는다) | — | [인쇄] | —

## l — 소성변형이 왜 어려운가

- [l] `cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse` (Cox et al., 2026, *npj Energy Mater.*) | **말 없음** (소성 · 전위 계산 없음 · 압력 유도 전위가 σ 를 올린다는 실험 (ref 43) 을 인용만) | — | [인쇄] | —

## m — 받아들일 통찰

- [m] `cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse` | 범함수 차 기준점: PBEsol 질서 Li₆PS₅Cl a 9.87 Å (0 GPa) ↔ 우리 PBE comp1 10.055 Å [카드 산술] (+1.9 %) · 실험 9.859 Å (deiseroth2008) — 우리 격자가 PBE 과대 경향 안에 있다는 문장의 문헌 하나 | 카드 §7a / p2 · `txt_p2_lattice_params_bulk_moduli.png` | [인쇄] · [카드 산술] | `HZ-eos-v0-extensive` — f.u. 당 값끼리만
- [m] `cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse` | AIMD 보고 규약: 600 K 에서 질서 셀 사건 부족으로 σ 못 냄 · Cl₀.₇₅Br₀.₂₅ 10 GPa Ea 0.42 eV 는 600 K 점 없는 3 점 맞춤 — 우리 MLIP-MD 표에 '맞춤 점 수 · 최저 온도 · 사건 수' 칸 | 카드 §10-3 · §10-5 · §14 / `Fig. 6` (p7) · `Fig. 7` 캡션 (p8) | [인쇄] · [판독] | 방법 교훈 — 값 전이 0
- [m] `cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse` | 압력 → cage 안 Li–Li ↓ (< 2.8 Å) · cage 사이 ↑ (> 3.7 Å) — 율속 cage 사이 도약이 막힌다는 기하 사슬 | 카드 §3b · §6 / p3 · `txt_p3_li_li_0k_intercage.png` · `Fig. 3a` (p4) | [인쇄] · [판독] | 질서 배열 하나 · 0 K · 도약 빈도는 세지 않음

## n — 논문 에이전트 후보

- [n] V. Faka et al., "Pressure-Induced Dislocations and Their Influence on Ionic Transport in Li+-Conducting Argyrodites," J. Am. Chem. Soc. 146 (2024): 1710–1721 | 압력 유도 전위 · σ 상승 · 10 GPa 실험 — 압밀 · 결함 축 | 참고 43 | litdb 카드 없음
- [n] V. Faka et al., "Pressure dependence of ionic conductivity in site disordered lithium superionic argyrodite Li6PS5Br," Energy Adv. 2 (2023): 1915–1925 | 무질서 Li₆PS₅Br σ 의 압력 의존 실험 — 이 논문 계산의 실험 짝 | 참고 44 | 카드 없음
- [n] J. Adjah et al., "Effects of external pressure on all-solid-state batteries: comprehensive review and analysis," Energy Storage Mater. 81 (2025): 104461 | 적층압 20–100 MPa 근거 리뷰 | 참고 41 | 카드 없음
- [n] S. Muy et al., "Tuning mobility and stability of lithium ion conductors based on lattice dynamics," Energy Environ. Sci. 11 (2018): 850–859 | PBC ↔ 수송 상관의 원전 | 참고 60 | 카드 없음

## 카드 문제

없음 — 원문 쪽 어긋남 (0 GPa σ 하한 0.54 ↔ 그림 0.70 · '단조 감소' 반례 둘 · 10 GPa Ea 범위가 0.42 를 뺌 · Cl₀.₅Br₀.₅ '최고 내성' 반례 · Fig. 2a 캡션 '부피' ↔ 축 a · 생성 에너지 정의 없음 · 띠틈 서술 셋 · VB 갈라짐 0 % 자기모순 · 결론 'up to ~ GPa') 은 카드 §10 에 적었다. SI 누락 없음 (본문이 부르는 Fig. S1–S3 모두 SI 에 있음).
