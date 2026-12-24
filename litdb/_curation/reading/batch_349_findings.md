# batch 349 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-24 · N-265)

대상: `zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode` · N-265 (받을 목록 4 번) · 본문 9 쪽 + SI 43 쪽 (그림 S1–S17 · 표 S1–S5)
서지: Jingying Zhou, Yuping Huang, Jincheng Zhong, Nana Li, Zhe-Tao Sun, Shiwei Chen, Xinyu Yu, Yunlong Guo, Wenge Yang, Hong Zhu, Shou-Hang Bo, *Nonambient Thermodynamics in Solid-State Batteries*, *ACS Energy Lett.* 2025, 10, 4304–4312 · DOI 10.1021/acsenergylett.5c01704

황화물 복합 양극의 전해질 띠 이동을 응력 지도로 바꾼 라만 실험 + 응력 × 부분 몰부피 식 + 2D 유한요소 + DFT / MD. DEM 0 · MPM 0. 쪽 = 본문은 인쇄 쪽 (p.4304–4312), 보충 자료는 SI p.1–43. 부호 = 음수가 인장 (원문대로).

## a — 순수 SE 의 압력별 기공 곡선

이 배치에 없음 (LPSC 120 mg 을 50 MPa → 375 MPa 로 눌러 "약 1 mm" 라고만 적음 · 밀도 · 기공 · 진밀도 미기재 · SI p.2 · 카드 §3-1)

## b — 압력을 뺄 때 되돌아오는 양과 잰 방법

- [b] zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode | 되돌아오는 양은 없음. 압력을 뺀 뒤의 응력 분포만 있음: 5 h 평균 −0.48 ± 0.10 → 10 h −0.53 ± 0.10 GPa (유효점 216 · 237 · 그 스캔의 점 수는 안 적힘). 15 MPa 를 뺀 계산에서 NCM 평균 −3.53 → −3.54 GPa (판독 오차 안에서 같음) | Fig. S7 · S5c · S6 · SI p.15–17 · 카드 §3-4 · §4-6 | [판독] | 누른 채 잰 라만이 없다 · 계산은 선형 탄성이라 차이가 없는 것이 당연 · 제조압 375 MPa 를 뺄 때는 다루지 않음

## c — 항복 · 경도 · 크리프 값과 정의

- [c] zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode | 잰 값 없음. 계산 입력 NMC811 E 177.5 GPa · ν 0.253, LPSC E 20 GPa · ν 0.33 (출처 안 적힘). LPSC 부피 탄성률 30.64 GPa (SCAN · 0 K · 완전 결정) | SI p.13 · p.30 · Fig. S14 · 카드 §3-9 · §4-4 | [본문] | 항복 세기 환산 없음 · 'yield' 0 회

## d — 단단한 입자의 하중 몫 · 재밍

- [d] zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode | **하중 몫 없음.** 라만은 LPSC 한 상 · 압력 0. 계산 그림은 NCM 응력만 (평균 −3.53 GPa 인장 · 첫 충전 뒤 · 15 MPa · 2D) 보이고 LPSC 는 비워 둠. SI 식 (3) 과 용량 감소로 되짚은 계산 속 LPSC 응력은 ≈ −1.2 GPa (−0.6 ~ −1.8) [카드 산술 · 어림] | Fig. 2 · S5c · 카드 §3-8 · §7-2 | [판독] | 응력의 뿌리가 누르는 힘이 아니라 활물질 수축이라 압밀의 하중 몫으로 옮길 수 없다
- [d] zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode | 상별 값의 점검 방법: 겉면에 힘이 없는 층의 평균 응력이 0 이면 LPSC 평균 −0.67 / −0.89 GPa 에 NCM 은 +0.76 ~ +0.86 / +1.01 ~ +1.14 GPa 압축이어야 한다 | 카드 §7-2 | [카드 산술] | 면내 성분은 두꺼운 펠릿이 받칠 수 있어 이것만으로 배제하지 못한다 · 부피 분율은 진밀도 가정

## e — 점접촉 법칙이 큰 변형에서 깨지는 범위와 대안

이 배치에 없음

## f — MPM 의 접촉 · 다물체 · 강체 결합과 해상도 규칙

이 배치에 없음 (유한요소의 격자 · 요소 · 수렴 미기재 · 접촉 없음 · 카드 §4-4)

## g — 2D 결과를 3D 로 옮길 때의 경고나 증거

- [g] zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode | 원문은 2D 계산 (352 × 80 µm²) 을 하고 3D 로 옮길 때의 말을 하지 않는다. 같은 수축 (2.72 %) 과 원문 상수로 셈하면 외딴 입자의 정수압 인장이 3D 구 0.25 ↔ 2D 평면 변형 원 0.67 GPa (2.7 배) 다. 부피 변화를 셋으로 나누지 않고 선 변형으로 넣으면 다시 3 배가 된다 | SI p.5 · p.13 (식 S10) · 카드 §3-8 | [카드 산술] · [카드 해석] | 평면 변형인지 원문에 없음

## h — DEM 에서 FE · MPM 으로 넘긴 선례

이 배치에 없음 (XCT 형상 → 유한요소. 활물질 넓이 분율이 CT ≈0.38 (문턱에 따라 0.34–0.40) → 계산 형상 0.53 으로 커짐 [판독] · 카드 §3-8)

## i — 복합 양극의 압력별 기공

이 배치에 없음 (68 : 30 : 2 wt% · 375 MPa 한 점 · 기공 미기재)

## j — 카드가 적은 "아직 못 한다 · 한계" 가운데 가압 · 탈압과 닿는 것

- [j] zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode | 누른 채의 라만이 없다. 원문은 "Although conducted without stacking pressure, the quasi in situ experiments do not affect the magnitude or relative distribution of microscopic stresses" (p.4305) 라고 하지만 근거는 선형 탄성 계산과 뺀 뒤 5 h ↔ 10 h 비교다 | p.4305 · SI p.15–17 · 카드 §4-6 | [본문] | 접촉이 벌어지는 몫은 알 수 없음
- [j] zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode | 사이클 전 지도의 평균이 셀마다 −0.67 (NCM) · −0.20 (LCO) · −0.16 GPa (LTO) 로 갈려 제조 뒤 잔류 응력으로 읽을 수 없다 | Fig. 2a · S9a · S10a · 카드 §3-4 | [판독] | 영점

## k — DEM 의 한계

- [k] zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode (Zhou et al., 2025, *ACS Energy Lett.*) | **말 없음** ('discrete element' 0 회). 복합 양극을 "densely packed in point-to-point contact" 라고 그릴 뿐이다 | p.4304 · 카드 §4-6 | [본문] | —

## l — 소성변형이 왜 어려운가

- [l] zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode (Zhou et al., 2025, *ACS Energy Lett.*) | **설명 없음.** 원문: "Stress analysis is based on the assumption of linear elasticity" (SI p.12). 'plastic' · 'yield' · 'creep' 0 회. 우회 = 선형 탄성 + 삽입 변형 V̄Δc. 맞춘 값 0 개 · 검증 (라만 지도와의 비교) 없음 · 비용 미기재 | SI p.12–13 (식 S8–S10) · 카드 §4-6 | [본문] | 계산 응력 −3.5 GPa 가 LPSC 나 NCM 의 강도를 넘는지 묻지 않음

## m — 받아들일 통찰

- [m] zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode | 활물질의 사이클 수축을 퍼센트 하나가 아니라 도달 용량의 함수로 넣는다: NCM811 170 · 190 · 200 · 213.5 mAh/g 에서 −2.0 · −2.7 · −3.5 · −4.8 % (5.1 % 는 ≈217 mAh/g) | 흐름 밖: 접촉 원장 · 사이클 접촉 손실 (후보 D0 · 단계 7) | Table S4 를 이어 셈함 · 카드 §7-3 · [카드 산술]
- [m] zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode | 응력 지도를 받으면 먼저 볼 셋: 사이클 전 값 (영점), 부피가 변하지 않는 활물질 (LTO) 의 변화, 평균 응력 정리. 이 논문은 신호 −0.21 GPa 에 대조 +0.05 GPa, 영점 차이 0.5 GPa 다 | 단계 0 · 실험과의 대조 | Fig. 2 · S9 · S10 · 카드 §3-4 · §7-2 · [판독]
- [m] zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode | 고유변형 (수축) 을 넣는 코드의 회귀 시험값: E · ν 177.5 GPa · 0.253 / 20 GPa · 0.33, 부피 −2.72 % 에서 외딴 입자 정수압 0.25 (3D) · 0.67 GPa (2D 평면 변형) 인장 | U3 · U4 옆의 새 단위 시험 · 후보 A′ · B | 카드 §3-8 · [카드 산술]
- [m] zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode | 덜 충전된 활물질의 비율을 접촉망과 견줄 관측량으로 쓴다: 다섯째 충전 끝의 셀 평균은 많아야 ≈172 mAh/g 인데 저인장 상자는 ≥200, 고인장 상자는 ≈65 (37–118) 다. 두 무리로 놓으면 덜 충전된 쪽이 ≈20–30 % 다. 고인장 상자의 상태는 이 셀의 방전 끝 평균 (64–71) 과 구별되지 않아, 응력보다 고립된 입자로 읽기 쉽다 | 흐름 밖: 접촉망의 고립 활물질 비율 (후보 D0 · 단계 7) | Fig. S12 × 10 mA/g · Table S3 · 카드 §3-5 · §3-10 · §9 · [판독] · [카드 산술] (어림) · [카드 해석]

## n — 논문 에이전트 후보

- [n] Brandt, L. R.; Marie, J.-J.; Moxham, T.; Förstermann, D. P.; Salvati, E.; Besnard, C.; Papadaki, C.; Wang, Z.; Bruce, P. G.; Korsunsky, A. M. Synchrotron X-Ray Quantitative Evaluation of Transient Deformation and Damage Phenomena in a Single Nickel-Rich Cathode Particle. Energy Environ. Sci. 2020, 13 (10), 3556−3566. | d — 활물질 입자의 응력을 회절로 잰 논문. 이 논문이 주지 못한 바로 그 값 (원문 ref 22) | 카드 없음 확인
- [n] Hu, J.; Sun, Z.; Gao, Y.; Li, P.; Wu, Y.; Chen, S.; Wang, R.; Li, N.; Yang, W.; Shen, Y.; Bo, S.-H. 3D Stress Mapping Reveals the Origin of Lithium-Deposition Heterogeneity in Solid-State Lithium-Metal Batteries. Cell Rep. Phys. Sci. 2022, 3 (7), No. 100938. | j — 이 라만 응력법의 앞 논문. 보정 절차와 오차 (원문 ref 27) | 카드 없음 확인
- [n] Pandurangi, S. S.; Hall, D. S.; Grey, C. P.; Deshpande, V. S.; Fleck, N. A. Chemo-Mechanical Analysis of Lithiation/Delithiation of Ni-Rich Single Crystals. J. Electrochem. Soc. 2023, 170 (5), No. 050531. | d · l — 고니켈 단결정의 수축 응력 계산 (원문 ref 12) | 카드 없음 확인
- [n] Yuan, C.; Lu, W.; Xu, J. Electrochemical-Mechanical Coupling Failure Mechanism of Composite Cathode in All-Solid-State Batteries. Energy Storage Mater. 2023, 60, No. 102834. | j — 복합 양극의 결합 파손 모델 (원문 ref 10 · 카드 여럿이 인용만) | 카드 없음 확인
- [n] Gu, J.; Liang, Z.; Shi, J.; Yang, Y. Electrochemo-Mechanical Stresses and Their Measurements in Sulfide-Based All-Solid-State Batteries: A Review. Adv. Energy Mater. 2023, 13 (2), No. 2203153. | j — 응력 측정법 비교 총설 (원문 ref 8) | 카드 없음 확인 · 받을 후보 목록 (to_get_2026_12_24_new132.tsv 51 번) 에 이미 있음

## 카드 문제

- `koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb` L133 | 그림 2b 판독 NCM-811 V̄ 3.0 (x 0.47) · 6.0 (0.35) · 9.0 (0.32) · 17.1 (0.26) 이 이 논문 Table S4 의 약 3 배다. 같은 카드 그림 2a 의 부피 변화를 미분하면 2.4 cm³/mol (x 0.46 → 0.25) 로 이 논문 (2.3) 과 맞는다. 그림 2b 가 단위 격자 (화학식 3 개) 기준일 수 있다 — 원문 확인 필요 [카드 해석]
- `sun2026_ssb_interface_electromechanical_gaps_account` L155 · L411 (와 V̄ 판독 17–20 만 옮긴 L362) | 위 판독 (최대 ≈20) 으로 "≲0.2 V" 라고 셈함. 이 논문의 값이면 최대 5.97 → 1 GPa 에 ≈34 mV. 결론은 같은 쪽으로 더 세진다
- `sun2026_ssb_interface_electromechanical_gaps_account` L80 · L83 · L84 · L92 · L93 · L99 · L173 · L417 | "n/a · ref 3" 으로 둔 칸을 이 논문이 채움: 적층압 (사이클 15 MPa · 측정 때 0) · 가로축 = 비용량 (mAh/g) · 쿨롱 효율 71 % · Rs 정의식 · 기준 전압 3.6 · 3.8 · 4.0 V (카드 판독 3.57 · 3.74 · 3.95 · 총설 그림을 다시 봐야 함) · 영역당 네 점 · 라만 조건 · 전해질 V̄ 2.66 (Bader). 자세한 표는 카드 §13
