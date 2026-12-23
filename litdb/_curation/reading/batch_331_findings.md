# batch 331 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-23 · N-247)

대상: `merola2026_triple_phase_boundary_sulfide_oxyhalide_dual_electrolyte` · N-247 · 본문 19 쪽 + SI 37 쪽 (그림 S1–S23 · 표 S1–S4 · 식 S1–S4) + Data S1 2 쪽
서지: Leonardo Merola 외 (교신 Jürgen Janek), *Triple-phase boundary instability as a key degradation factor in sulfide|(oxy)halide dual-electrolyte solid-state batteries*, *Joule* 2026, 10, 102444 · DOI 10.1016/j.joule.2026.102444

실험 논문 (이중 전해질 셀의 계면 열화) — DEM 0 · MPM 0. 입자 압밀은 셀 제작 조건으로만 나온다.

## a — 순수 SE의 압력별 기공 곡선

- [a] merola2026_triple_phase_boundary_sulfide_oxyhalide_dual_electrolyte | 곡선도 기공 값도 없음. LPSCl 밀도 1.64 g cm⁻³ 를 부피비 셈의 입력으로 썼다 (출처 없음) · 분리막 두께 ≈466 µm 는 60 mg ÷ 1.64 ÷ 0.785 cm² 와 같다 | 카드 §6 · §11 (가) · `Table S2` · `Fig. 8A` | [본문] · [판독] · [카드 산술] | 잰 진밀도가 아니다 · 결정 구조로 셈한 ≈1.86 과 12 % 차이 ([다른 카드] beutl2024)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음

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

- [i] merola2026_triple_phase_boundary_sulfide_oxyhalide_dual_electrolyte | 곡선 아님 · 한 점: NCM82 (단결정) : LPSCl 명목 61 : 39 부피 · 375 MPa 3 분 → FIB-SEM NCM 55 · LPSCl 40 · **기공 5 %** | 카드 §5.1 · §10 ⑦ · §11 (가) · `Table S1` · `Fig. S4` · SI p.6–7 · p.31 | [본문] | 시료 하나 · 22 × 17 × 15 µm³ [카드 산술] · 압력 뺀 뒤 · 캡션 pristine ↔ 방법 'cycling 뒤' · 2D U-Net 분할 (손으로 칠한 3 장) · 여섯 할라이드 복합체의 기공 없음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] merola2026_triple_phase_boundary_sulfide_oxyhalide_dual_electrolyte | 층을 넣은 셀은 황화물과 할라이드 층 사이가 조립 직후에도 벗겨진다 — 저자는 접착 문제로 돌릴 뿐 압력 · 탈압을 재지 않았다 | 카드 §5.5 · p.8 | [본문] | 벗겨진 셀 수 · 힘 없음

## k — DEM의 한계

- [k] `merola2026_triple_phase_boundary_sulfide_oxyhalide_dual_electrolyte` (Merola, Singh, Schäfer, Cortese, Natarajan Pugazhendhi, Weiß, Qian, Singh, Benz, Sann, Bielefeld, Aktekin, Richter, Nazar, Janek, 2026, *Joule*) | **말 없음** (DEM 을 쓰지도 인용하지도 않는다) | — | [본문] | —

## l — 소성변형이 왜 어려운가

- [l] `merola2026_triple_phase_boundary_sulfide_oxyhalide_dual_electrolyte` (Merola, Singh, Schäfer, Cortese, Natarajan Pugazhendhi, Weiß, Qian, Singh, Benz, Sann, Bielefeld, Aktekin, Richter, Nazar, Janek, 2026, *Joule*) | **말 없음** (입자 변형 계산 0) | — | [본문] | —

## m — 받아들일 통찰

- [m] `merola2026_triple_phase_boundary_sulfide_oxyhalide_dual_electrolyte` (Merola, Singh, Schäfer, Cortese, Natarajan Pugazhendhi, Weiß, Qian, Singh, Benz, Sann, Bielefeld, Aktekin, Richter, Nazar, Janek, 2026, *Joule*) | 분리막과 양극의 전해질이 다르면 '두 전해질 + 활물질' 이 만나는 자리가 분리막 경계 한 면에만 생긴다 → 접촉 목록에서 세 입자 묶음의 단면적당 수를 세는 관측량을 둘 수 있다. 원문이 '가깝다' 의 거리를 주지 않으니 거리 문턱을 훑는다 · 단계 7 | 카드 §3 ① · §11 (가) · p.5 | [본문] · [카드 해석] | 침대에 분리막 층과 전해질 종류 표지가 있어야 함 · 원문은 양을 재지 않음
- [m] 같은 카드 | 층을 끼워 비교할 때 층 저항 × 전류만큼 활물질의 충전 깊이가 준다 (첫 사이클 LZC ≈0.16–0.18 V · 100 회에는 전체 저항으로 ≈0.13 V) → 유지율을 견주기 전에 충전 깊이를 맞춘다 · 흐름 밖: 셀 실험 대조 | 카드 §5.2 | [판독] · [카드 산술] | 정전류 끝점의 옴 손실만 셈
- [m] 같은 카드 | 충전 상태로 2 시간 더 쉬게 하면 계면 반응이 있는 셀만 크게 벌어진다 (LNOC 유지율 47 → 6 %) · 흐름 밖: 계면 열화의 싼 가려내기 시험 | 카드 §4b · §5.4 · `Fig. S12` | [판독] | n = 2 · 다른 셀도 조금 나빠짐
- [m] 같은 카드 | 분해 '비율' 을 견줄 때는 대조군의 물질량을 맞춘다 — 같은 전하에 LPSCl 이 2.6 배 많으면 비율은 저절로 2.6 배 낮다 · 흐름 밖: operando 대조군 짜기 (함정) | 카드 §5.8 · `Fig. S21` | [본문] · [카드 산술] | 전하의 일부는 할라이드 산화

## n — 논문 에이전트 후보

- [n] Rosenbach, C., Walther, F., Ruhl, J., Hartmann, M., Hendriks, T.A., Ohno, S., Janek, J., and Zeier, W.G. (2023). Visualizing the Chemical Incompatibility of Halide and Sulfide-Based Electrolytes in Solid-State Batteries. Adv. Energy Mater. 13, 2203673 (ref 32) | 이 현상의 첫 보고 · 45 : 55 부피비 복합체 (m) | litdb 확인: papers/ 에 rosenbach · DOI 없음
- [n] Panchal, A.A., Pennebaker, T.N.T., Sebti, E., Li, Y., Li, Y., Clément, R.J., and Canepa, P. (2024). Compatibility of Halide Bilayer Separators for All-Solid-State Batteries. ACS Energy Lett. 9, 5935–5944 (ref 49) | 할라이드와 황화물 사이 반응 엔탈피의 정의 · 상 목록 — `Table S4` 의 빈칸을 채울 1 차 자료 (m) | litdb 확인: papers/ 에 panchal · DOI 없음
- [n] Pennebaker, T., Sebti, E., Panchal, A., et al. (2025). Establishing the Compatibility of Anolytes and Catholytes in Dual Electrolyte Solid-State Batteries. ChemRxiv 10.26434/chemrxiv-2025-chtzv (ref 50) | 두 전해질 짝 고르기 (m) | litdb 확인: papers/ 에 pennebaker · DOI 없음
- [n] Samanta, S., Bera, S., Biswas, R.K., Mondal, S., Mandal, L., and Banerjee, A. (2024). Ionocovalency of the Central Metal Halide Bond-Dependent Chemical Compatibility of Halide Solid Electrolytes with Li 6 PS 5 Cl. ACS Energy Lett. 9, 3683–3693 (ref S41) | LZC 판정이 cha2024 카드와 어긋나는 까닭을 볼 자료 (m) | litdb 확인: papers/ 에 samanta 없음

## 카드 문제

- 원문 쪽 (카드 §10 에 적음): `Table S4` LIC · LNOC 줄의 원소 수 불일치 · 'LZC 가 최저 유지율' 은 `Fig. 3G` 의 LTOC 와 가려지지 않음 · `Fig. S12` ↔ `Fig. 3G` 의 셀 II 유지율 (세 셀 중 둘만 쓴 것으로 맞음) · NCM 의 Co/Mn 뒤바뀜 · `Table S3` τ2 · C5 의 지수 · P–O 139.9 eV 오식 · 압력 단위 Pa ↔ MPa · 셀 수 42 ↔ 44 · operando 대조군의 LPSCl 2.6 배.
- 다른 카드: `cha2024_dualcompatible_halide_ncm_lpscl_interface` 는 LZC 를 LPSCl 과 '7 일 무분해' 로 적는다. 이 논문은 4.3 V 사이클에서 LZC 가 나쁜 쪽이다. 조건 (전압 없음 · 얇은 코팅 ↔ 양극 전해질 전체) 이 달라 틀린 것은 아니다. 고치지 않았다.
