# batch 253 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · 후보 표 N-197)

대상: `lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb` · N-197 (후보 표 밖 · 1저자 12-18 업로드 H1 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청 · Source Data 엑셀 4 조각으로 받음) · 본문 14 쪽 + SI 62 쪽 + Source Data 81 시트 (저장소 밖)
서지: Hyeongseok Lee, Jihun Sung, … Young Joo Lee, Janghyuk Moon, Soojin Park, *Coupling electrolyte mechanical reinforcement and interfacial stress relaxation for near-ambient sulfide all-solid-state lithium metal batteries*, *Nat. Commun.* (2026, Article in Press) · DOI 10.1038/s41467-026-79393-w

실험 논문 + COMSOL 연속체 계산 (2D 위상장 · 2D 선형 탄성 · XCT 형상 확산) — DEM 0 · MPM 0 · DFT 0.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (압력별 곡선 0 · 열간 80 °C 500 MPa 한 점 · 기공률 측정 0). 곁가지: 표 S4 두께와 0.12 g · ⌀12 mm 로 맨 LPSCl 열간 펠릿 기하 밀도 1.63 g/cm³ [카드 산술 · 카드 §7-2] · 원문은 LPSCl 밀도 1.64 g/cm³ 를 인용 없이 'known density' 로 씀 (SI p.30) · 5 % TA 는 1.70 g/cm³ 로 자기 혼합 밀도 1.625 를 넘음 (카드 §10-⑰).

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (500 MPa 제작 → 몰드에서 꺼내 코인셀 ≈0.3 MPa · 되돌아옴 · 두께 변화 측정 없음). 압입 곡선 제하 뒤 깊이로 탄성 회복 몫 17 · 25 · 18 · 16 % (LPSCl 냉간 · 열간 · TA 냉간 · 열간) [SD S16a · 카드 산술 · 카드 §3-5] — 입자 · 펠릿 되돌아옴이 아니라 압입 국소 값.

## c — 항복·경도·크리프와 환산

- [c] `lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb` | LPSCl 나노압입 H 2.74 (냉간 500 MPa) · 5.07 GPa (열간 80 °C 500 MPa 1 h) · 5 % TA 2.61 · 1.78 GPa · H/E 0.073 · 0.094 · 0.067 · 0.056 → E = H/(H/E) 37.4 · 53.6 · 39.2 · 31.7 GPa | SI p.23 · 그림 S16 · 카드 §3-5 | [인쇄] · [SD S16b · c] · E 는 [카드 산술] | 5 mN · 최대 깊이 533–758 nm · 세 곳 · E 정의 [미확인] · 항복 환산 없음 · 정본 LPSCl 0.55–1.87 GPa 보다 높음 (산포 0.55–5.07 = 9 배)
- [c] 같은 카드 | Li 크리프: 멱법칙 크리프 · 배압 · 이동 경화를 서술 (Note 4) 하지만 크리프 속도 식 (S7) 이 S6 반복으로 빠짐 · 상수 값 0 | SI p.4–5 · `eq_S7.png` | [인쇄] | 계산에 크리프 없음
- [c] 같은 카드 | '이론 최대 정수압' σ0,max = F·ΔΦ/V_m — CPP 27.9 mV → 207 MPa · PCM CAC −0.51 V → 4086 MPa (같은 V_m 이면 3782 MPa) | p.4–5 · 식 (1) | [인쇄] · [카드 산술] | 강도 · 항복 값이 아님 (분극 역산 상한)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음 (복합 양극 70 : 28 : 2 조성만 · 하중 분담 계산 · 측정 없음)

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음 (COMSOL 위상장 · FEM 의 격자 · 해상도 · 입력 [미확인] — 카드 §4-2)

## g — 2D → 3D 경고·증거

- [g] `lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb` | 위상장 (입계 Li 침투) · 역학 FEM (폭 15 µm) 은 2D · 확산 굴곡도만 XCT 3D 형상 — 2D → 3D 에 대한 원문 말 없음 | 그림 S21 · 4d–e · S22 · 카드 §4-2 | [인쇄] · [SD] | 2D 입계 연결 (침투 갈래) 결론을 3D 로 옮기는 근거 없음

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] `lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb` | 이온전도도를 장비 한계로 50 MPa 운전압에서만 잼 — 낮은 운전압이 σ 를 깎아 굴곡도를 키워 보이게 한다고 저자가 인정 | SI p.31 · `txt_si30_tortuosity_47pct_reasons.png` | [인쇄] | 근상압 운전 셀의 실제 σ [미확인]
- [j] 같은 카드 | 코인셀 운전압은 웨이브 스프링 식 계산 (잰 값 아님) · 원문 식으로 0.17 MPa 점 = 0.070 MPa | SI p.2 · 식 (S2)–(S3) · 카드 §10-③ | [카드 산술] | 단계 6 운전압 꼬리표에 측정법 칸
- [j] 같은 카드 | 하중 셀 압력이 0.0434 MPa 계단 (분해능 ≈ 신호 폭의 1/4–1/10) · 이완 처리 · 지그 강성 [미확인] | SD 그림 4f · 4g · 카드 §3-8 | [SD] · [카드 산술] | —

## k — DEM의 한계

- [k] `lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb` (Lee, Sung … Moon, Park, 2026, *Nat. Commun.*) | **말 없음** (DEM 을 쓰지도 인용하지도 않는다) | — | [인쇄] | —

## l — 소성변형이 왜 어려운가

- [l] `lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb` (Lee, Sung … Moon, Park, 2026, *Nat. Commun.*) | **말 없음** — Li 금속을 0.3 MPa 준정적 **선형 탄성** 으로 두고 (*"analyzed based on the quasi-static linear elasticity theory"* p.12) 이유를 말하지 않는다. 그 결과 Li|PCM 계면 von Mises 최대 107 MPa (Li 항복 ≈0.8 MPa [다른 카드 masias2019] 의 ≈130 배) [SD 그림 4e · 카드 산술] — 소성을 빼면 날카로운 접촉 모서리에 비물리 응력이 몰린다는 실례 · 그림은 0.5 MPa 에서 잘라 안 보임 | p.12 · 그림 4e · `txt_p12_linear_elastic_0p3mpa.png` | [인쇄] · [SD] | 2D · 재료 값 [미확인]

## m — 받아들일 통찰

- [m] `lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb` | 같은 LPSCl 의 압입 경도가 시편 이력으로 2 배 바뀐다 (냉간 2.74 ↔ 열간 5.07 GPa · 같은 5 mN) — 정본 0.55–1.87 GPa 와 합치면 0.55–5.07 (9 배) → 문헌 H 로 MPM σ_y · DEM 항복 캡을 고를 때 '시편 (냉간 / 열간 · 치밀도) · 하중 · 최대 깊이' 칸이 빈 값은 쓰지 않는다 | 흐름 밖: SE 역학 값 원장 (결과 전 대조 항목 등록 규칙) · SI p.23 · `txt_si23_hardness_h_over_e.png` | [인쇄] · [SD] · [카드 산술] | —
- [m] 같은 카드 | 하중 셀 압력 폭 ≠ 부피 변화 — 직렬 스프링 P = K_eff Δh/A 라 음극 강성이 2 배면 같은 Δh 에 폭 2 배 (저자 설명) → 다른 문헌 (kang2026 CNF · ΔP 감소) 과 견줄 때 처음 압력 · 셀 강성 칸을 먼저 맞춘다 | 단계 6 · SI p.38–39 · `txt_si39_spring_model_moduli.png` · 카드 §9-④ | [인쇄] | 두께 [미확인]
- [m] 같은 카드 | 함정: FEM 그림 세로축을 잘라 최대 응력 (107 MPa) 을 숨김 · 원자료 평균은 PCM 쪽이 10 배 큼 (2.66 ↔ 0.268 MPa) → 우리 MPM · FEM 그림에 세로축 자름 · 최대값을 캡션에 적는다 | 흐름 밖: 결과 보고 방식 · 그림 4e · 카드 §9-③ | [SD] · [카드 산술] | —
- [m] 같은 카드 | 같은 시료의 굴곡도가 정의 · 해상도로 1.13 (XCT 1.3 µm 형상) ↔ 1.47 (전도도 비 × 부피분율) — XCT 해상도 아래의 상 (작은 poly(TA)) 을 놓치면 형상 τ 가 작게 나온다는 저자 진술 | 단계 7 · SI p.30–31 · `eq_S9_S11.png` | [인쇄] | ε 두 값 (0.962 ↔ 0.942)

## n — 논문 에이전트 후보

- [n] Tu Q., Barroso-Luque, L., Shi, T. & Ceder, G. Electrodeposition and mechanical stability at lithium-solid electrolyte interface during plating in solid-state batteries. Cell Rep. Phys. Sci. 1, (2020) | 식 (1) σ0 = F·ΔΦ/V_m 과 '황화물은 수 MPa' 의 원전 (c · j) | 참고 41 · 카드 §13 | litdb 카드 없음 (papers/ 에 tu2020 · 제목 낱말 없음)
- [n] Duan, J. et al. Solid electrolyte cracking due to lithium filament growth and concept of mechanical reinforcement—an operando study. Mater. Today 70, 33–43 (2023) | 식 (1) 의 다른 출처 · 유기 채움재 보강 (c · m) | 참고 42 · 카드 §13 | 카드 없음
- [n] Jeon, J., Yoon, G. H., Vegge, T. & Chang, J. H. Phase-field investigation of lithium electrodeposition at different applied overpotentials and operating temperatures. ACS Appl. Mater. Interfaces 14, 15275–15286 (2022) | 위상장 식 (4)–(10) 원전 · 입력 값 (f) | 참고 65 · 카드 §13 | 카드 없음
- [n] Martínez-Pañeda, E. & Fleck, N. A. Crack growth resistance in metallic alloys: the role of isotropic versus kinematic hardening. J. Appl. Mech. 85, 111002 (2018) | 배압 · 이동 경화 → 균열 저항 (l) | 참고 57 · 카드 §13 | 카드 없음

## 카드 문제

- 다른 카드와 방향이 반대 (고치지 않음): `kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode` 는 다공 CNF 층이 operando ΔP 를 줄인다 (20 MPa 몰드) · 이 논문은 다공 탄소 쪽 압력 폭이 두 배 (처음 ≈0.43 MPa · 부피 구속) — 조건이 달라 모순 판정 안 함 · 두 카드를 함께 쓸 때 조건 칸을 먼저 적는다.
- 다른 카드와 값이 어긋남 (고치지 않음): `larson2025_hot_pressing_argyrodite_low_stack_pressure_conductivity` 열간 가압 경화 +8 % (0.72 → 0.78 GPa · 100 mN · 150 °C) ↔ 이 논문 +85 % (2.74 → 5.07 GPa · 5 mN · 80 °C) · comparison_vs_ours_DEM §A 의 'LPSCl 경도 0.55–1.87 GPa' 문장들은 이 카드 뒤로 상단이 5.07 이 된다 (남의 블록이라 고치지 않음 · 이 카드 블록에 적음).
- 원문 쪽 어긋남 23 건은 카드 §10 (4086 MPa 재현 안 됨 · 스페이서 Y = 0.6 하중 · 보유율 기준 섞임 · 55 °C 기준 회차 · 150 / 160 / 161 회 · 그림 6g ↔ 표 S5 · 전자전도도 100 배 · D 단위 · 식 표기 · S7 빠짐 · FEM 그림 자름 · 위상장 입력 0 · ε 두 값 · 하중 셀 해석 · 펠릿 밀도 · NMR 10 % 시료 · 경도 산포 · SD 시트 이름).
- SI 파일 누락 없음 (그림 S1–S41 · 표 S1–S6 · Note 1–4 모두 있음). SI 안의 식 (S7) 이 빠진 것은 원문 결함.
