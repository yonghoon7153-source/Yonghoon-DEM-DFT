# batch 252 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · 후보 표 N-198)

대상: `song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb` · N-198 (1저자 12-18 업로드 H2 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청) · 본문 14 쪽 + SI 85 쪽
서지: Y. Song, J. Hong, H. Kim, K. Ko, J. Lee, S.-M. Lee, C. Jo, S. Park, *Chemomechanically Adaptive MXene–Si–Ag Dual-Seed Interlayer Enabling Low-Pressure Sulfide all-Solid-State Batteries*, *Adv. Energy Mater.* 16(36), e71461 (2026) · DOI 10.1002/aenm.71461

실험 논문이다 — DFT · MD · DEM · MPM · FEM 계산 0.  재료 (MXene · Si · Ag 중간층 · 음극 쪽) 가 우리 양극 계 (LPSCl · NCM 복합) 가 아니므로 값은 하나도 입력이 아니다.  쪽 = 인쇄 쪽 = PDF 쪽 · SI 쪽 = SI PDF 쪽.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (LPSCl 펠릿 149 MPa 1 분 선성형 조건만 · 두께 · 밀도 · 기공 기록 없음 · SI p.4)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (497 MPa 압착 뒤 운전압으로 내린 경로 · 되돌아온 두께 기록 없음)

## c — 항복·경도·크리프와 환산

- [c] song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb | 전극 나노압입 (HM 2000 · n = 10) 경도 Si ≈12.2 · MX ≈3.5 · MX/Si ≈4.3 MPa · 탄성률 259.3 · 141.8 · 249 MPa — 기공 있는 얇은 막의 겉보기 값 · 압입 깊이 ≈1.1–2.3 µm (막 2–4 µm 이면 50 % 넘음) · 압입자 · Oliver–Pharr · 기판 보정 미기재 | 카드 §3-3 · 그림 2c (판독) · 그림 S9 · `txt_p3_nanoindentation_decoupled.png` | [판독] · [인쇄] · [카드 산술] | 우리 E_eff · P_y · MPM E · σ_y 와 다른 양 · 다른 재료 → 입력 금지 (척도 함정 사례로만)
- [c] song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb | 입자 미세압축 파괴 응력 Si 149.9 · MX 57.1 MPa (n = 8 · 범위 ≈55–245 · ≈38–77) — 캡션은 'hardness' · 축은 Stress · 본문은 'fracture strength' (이름 셋) | 카드 §3-3 · 그림 S8 · SI p.18 · p.3 | [인쇄] · [판독 범위] | 어느 크기 Si 입자인지 [미확인] · 'MX' 는 박편 덩어리

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음 (저자의 'MX 순응 + Si 강성 = decoupled response' 는 막 측정 해석 · 하중 분담 계산 · 측정 0 · 카드 §3-3)

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 전이

이 배치에 없음

## h — DEM 에서 FE · MPM 으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음 (양극 + SE + 중간층 공압착 497 MPa 5 s 조건만 · 양극 기공 · 두께 없음 · 카드 §3-1 · §8)

## j — 카드가 스스로 적은 한계 가운데 가압 · 탈압 계산과 닿는 것

- [j] song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb | 중간층 두께 캐스팅 10–17 → 497 MPa 뒤 2–4 µm (Si 13.4 → 3.68 · MX 16.8 → 3.94 · MX/Si 11.1 → 2.05 · MX–APTES/Si 11.8 → 3.94 · Ag 판 15.3 → 2.50) — 단면 한 곳의 자 하나씩 · 산포 없음 · MX 와 MX–APTES/Si 가 같은 3.94 | 카드 §3-2 · 그림 S3 · S20 · S31 · p.2 · `txt_p2_cast_press_thickness.png` | [인쇄 그림 안 글자] · [카드 산술] | 옆 퍼짐 없다고 두면 캐스팅 막 기공 ≥67–84 % (하한) · 재료가 LPSCl 아님 → 대조 표적 아님
- [j] song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb | 운전압 다섯 값이 경로가 다르다 — 40 MPa (지그 토크) · ≈0.21 MPa (코인 스프링 선형식 계산 · SI 다른 쪽은 0.23 MPa 'torque calibrated') · 5 MPa (파우치) · 15 MPa · 63.5 MPa (하중 셀 실측 평균) | 카드 §3-1 · §7-2 · Note S2 · SI p.10 · p.8 · `eq_SN2_spring_force_pressure.png` · `txt_SIp10_coin_0p23_selfdischarge.png` · `txt_p8_stack_monitor_63p5.png` | [인쇄] · [카드 산술 0.2122 재현] | 저압 = 계산값 · 측정은 지그 하나
- [j] song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb | 수은 기공 7.15 % · 밀도 1.21 g cc⁻¹ · 면 질량 0.79 mg cm⁻² · 두께 2.5 µm 가 서로 모순 — 0.79/2.5 µm = 3.16 g cm⁻³ · 1.21/(1−0.0715) = 1.30 g cm⁻³ < Si 2.33 | 카드 §3-8 · 그림 S32a · 표 S2 · `txt_p7_porosity_hg.png` · `tab_S2.png` | [인쇄] · [카드 산술] | 인용 금지

## k — DEM 의 한계

말 없음 (DEM 을 쓰지 않음)

## l — 소성변형이 왜 어려운가

말 없음

## m — 받아들일 통찰

- [m] song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb | 문헌 운전 스택압을 표에 옮길 때 '경로' 칸 (측정 · 계산 · 토크 보정) 을 둔다 — 한 논문 안에서 0.21 / 0.23 MPa 로 갈림 | 자리: 단계 6 (탈압 · 운전압) 문헌 표 · 흐름 밖 | 근거: 카드 §9 ① · §3-1 · Note S2 | 함정: 코인셀 압력은 측정이 아니다
- [m] song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb | 경도 · 탄성률을 옮길 때 척도 · 시료 형태 (입자 하나 / 기공 막 / 국소 AM–FM) 를 같이 싣는다 — 같은 MXene 이 AM–FM 에서 GPa (Si 보다 큼) · 전극 압입에서 MPa (Si 보다 작음) | 자리: 단계 1–4 물성 입력 출처 점검 | 근거: 카드 §3-3 · §9 ② · 그림 S7 · S9 · 2c
- [m] song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb | 기공률 보고는 면 질량 · 두께 · 진밀도 · 셈식을 함께 — 넷이 모순인 반례 | 자리: 단계 0 (기공률 연산자 · 판정 기준) | 근거: 카드 §3-8 · §8 단계 0 · §9 ③ | 우리 랩 표준 (순수 SE 10–13 % · 1.64 g cm⁻³) 보고 꼴 유지
- [m] song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb | '용량당 스택압 요동' MPa/(mAh cm⁻²) — 이 논문 ≈0.31 (중간층) · ≈0.15–0.21 (참조) [판독] · kang2026 ≈0.5 [다른 카드] 두 점 · 틀 순응 · In–Li · Si 몫이 섞인 합 | 자리: 흐름 밖 (운전 스택 경계조건 대조) | 근거: 카드 §3-6 · §8 흐름 밖 · 그림 5d · S42 | 함정: 중간층 Si 의 자체 부피 변화를 가른 대조 없음

## n — 논문 에이전트 후보

- [n] Y. Sohn, J. Oh, J. Lee, et al., *Adv. Mater.* 36 (2024) 2407443 | 이중 씨앗 (Ag–ZnO) 의 앞선 판 · '이동 / 고정 씨앗' 개념의 비교 대상 · 카드 §13 | litdb 확인: papers/ 에 카드 없음 (kang2026_intertwined… 리뷰가 이름만 인용)
- [n] H. Huo, M. Jiang, Y. Bai, et al., *Nat. Mater.* 23 (2024) 543–551 | Si 음극 화학-기계 파괴 원전 · R 축 질문 · 카드 §13 | litdb 확인: huo2024* 카드 없음
- [n] J. Oh, S. H. Choi, J. Y. Kim, et al., *Adv. Energy Mater.* 13 (2023) 2301508 | 상온 · 저압 무음극 운전 앞선 사례 (MXene/Ag · 20 MPa) · 카드 §13 | litdb 확인: 카드 없음
- [n] Y. Song, S. Cho, S. Kim, et al., *Adv. Funct. Mater.* 35 (2025) 2504739 | 같은 1 저자 Si 음극 접촉 상실 설계 · 카드 §13 | litdb 확인: 이름 비슷한 song2025_* 셋은 다른 논문

## 카드 문제

없음 (2 차 인용 대조: 이 논문을 인용한 정본 카드 0 건 · kang2026_intertwined… L206 'Sohn dual-seed' 는 이 논문 ref [13] 과 같은 논문 — 원문과 맞음 · 이 논문이 인용한 lee2020 · schwietert2020 · ko2025 · xie2024_agc 카드와 어긋남 없음)
