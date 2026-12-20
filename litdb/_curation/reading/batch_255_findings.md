# batch 255 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · 후보 표 N-199)

대상: `palmer2026_soft_oxyhalide_garnet_hetero_electrolyte_contact_low_pressure_reservoir_free` · N-199 (1저자 12-18 업로드 H3 · 파일 이름 "3." · DFT / DEM 나눠 쓰기 · SI 누락 확인 · 11-24 W_ad 보고서 묶음 발견 검색 후보)
서지: Max Palmer†, Vipin K. Singh†, Leonardo Merola, Karthikeyen Natarajan Pugazhendhi, Pallab Barai, Insang You, Yubo Wang, Eric Carlson, Cathy Wang, Hao Zheng, Venkat Srinivasan, Jürgen Janek, Jeff Sakamoto\*, Linda F. Nazar\*, *Conformal hetero-electrolyte interface between soft oxyhalides and garnet enables low-pressure lithium-reservoir-free solid-state batteries*, *Energy Environ. Sci.* 19, 3283–3299 (2026) · DOI 10.1039/d5ee07777j

옥시할라이드 (LiNbOCl₄ · LiTaOCl₄ · Li₃Al₃O₂Cl₈) | 가넷 LLZTO 이종 전해질 계면의 실험 + 2D 상장 연속체 모델 (방법 미기재) 이다 — DEM 0 · DFT 0. 쪽 = PDF 쪽 (본문 인쇄 쪽 = 3282 + PDF 쪽 · SI 는 같음).

## a — 순수 SE의 압력별 기공 곡선

- [a] palmer2026 (Palmer · 2026 · Energy Environ. Sci.) | LPSCl (NEI ≈1 µm) 120 MPa 3 분 상대밀도 74 % · LNOC 96 % (진밀도 1.64 · 2.61 g cm⁻³) | p.3 · 그림 1a–c | [인쇄] · 측정법 [미확인] | 한 압력 한 점 · 뺀 뒤 (FIB-SEM 시편 · 다이에서 꺼냄) · 질량 기준 진밀도 분모 = 랩 표준과 같은 1.64 · 압력은 다름 (곡선 아님)
- [a] palmer2026 | 2D 모델 상대밀도–시간 (120 MPa) LPSCl ≈0.70 → 0.77 · LNOC/LTOC 0.72 → 0.90 · LAOC 34 s 에 1.0 | p.5 · 그림 2b | [판독] | 모델 · 2D · 방법 미기재 · 누른 채 (시간축)

## b — 탈압 때 되돌아오는 양과 측정법

- [b] palmer2026 | 탈압 55 → 7.2 MPa σ 감소 LPSCl −56 % (라벨) / −33 ~ −37 % (판독) · LNOC −17 · LTOC −14 · LAOC −4 % | p.4 · 그림 1f · SI 그림 S6 | [인쇄] + [판독] | 되돌아옴 두께를 안 잼 (*"Similar thickness values were considered"* · SI p.13) → 되돌아옴 양이 아니라 σ 변화 · 탄소박 전극
- [b] palmer2026 | *"larger particles tend to store more elastic energy during pressing and exhibit greater spring-back once the load is removed"* (참고 50 Pacetti 2026) | p.3 | [인쇄 · 주장] | 이 논문은 입도 · 되돌아옴 측정 0

## c — 항복·경도·크리프와 환산

- [c] palmer2026 | 미세압입 Vickers H LAOC 0.18 · LNOC 0.42 · LTOC 0.38 GPa (0.49 N · 5 s · 370 MPa 펠릿) · LPSCl 2 GPa = 문헌 나노압입 (참고 52) · 황화물 1.4–2 GPa | p.4 · 그림 1e · SI p.5 | [인쇄] | 시편 기공 · 측정법이 재료마다 다름 (LMOC 미세 · LPSCl 나노 · 문헌)
- [c] palmer2026 | **σ_y = H/3** (모델용 · LPSCl 은 T_H < 0.4 라 항복 세기 · LMOC 는 흐름 응력 σ_f 가 나을 수 있음) · 크리프 = 압밀 주 기전 가정 | p.4 · `eq_p4_yield_stress_H_over_3.png` | [인쇄] | 일축 항복 환산이 카드에 있음 (H/3) · 크리프 법칙 · 상수 없음 · 모델 경도 LPSCl ≈600 · LAOC ≈200 MPa (그림 2a 글자 [판독]) 는 실험 경도와 다름
- [c] palmer2026 | 초음파 E LTOC 7.1 · LNOC 8.2 · LAOC 7.6 GPa · ν 0.13 · 0.19 · 0.31 (370 MPa 펠릿) | SI 표 S1 | [인쇄 표] | 저자: LNOC · LTOC 값 *"may be unreliable"* (기공 반사)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음 (복합 양극 NMC 57 vol % · 370 MPa 압밀 · 기공 정성만 · 하중 분담 0)

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

- [e] palmer2026 | 점접촉 법칙 대신 2D 상장 연속체로 입자 합체 · 형상 변형을 푼 압밀 (그림 2a) · 평면 | 거친 면 접촉 분율 (그림 2c) | p.4–5 | [인쇄 · 판독] | 맞춘 값 수 · 방법 · 검증 0 (Barai 2024 JOM 참고 55 로만)

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D→3D 전이의 경고·증거

- [g] palmer2026 | 모델은 2D (5 × 5 µm · 원판) 로 그려졌으나 차원을 밝히는 문장 · 3D 전이에 대한 말이 없다 · 2D 접촉 분율을 3D 실측 계면 저항과 '추세' 로 맞춤 | p.4–5 · 그림 2 | [판독 · 카드 해석] | 말 없음

## h — DEM→FE/MPM 넘김 선례

이 배치에 없음

## i — 복합 양극(AM+SE)의 압력별 기공

이 배치에 없음 (NMC : LNOC 7 : 3 wt · 370 MPa · 그림 S29 FIB-SEM '남은 기공 · 미치밀' 정성 · 수치 0)

## j — 카드가 스스로 '못 한다' 고 적은 것

- [j] palmer2026 | 메조 모델 방법 · 매개변수 원문 0 · 상대밀도 측정법 [미확인] · LMOC 입도 0 · 탈압 두께 0 · 복합 양극 박리 정량 못 함 (원래 기공 때문 · 저자) | 카드 §10-7 · §12 · p.14 | [인쇄 · 미확인] | —

## k — DEM 의 한계 (원문 문장)

- [k] palmer2026 (Palmer · 2026 · Energy Environ. Sci.) | 말 없음 — DEM 을 쓰지도 언급하지도 않는다 (2D 상장 연속체만) | — | — | —

## l — 소성변형이 왜 어려운가 · 우회 · 비용

- [l] palmer2026 (Palmer · 2026 · Energy Environ. Sci.) | 우회 = 입자 소성 · 크리프를 상장 연속체로 (형상 변형 · 합체 허용) · 경도 → 항복 σ_y = H/3 하나로 재료 차이를 넣음 · *"Creep is assumed to be the primary mechanism by which densification is achieved"* · *"the yield stress (σ_y = H/3) is preferred over flow stress (σ_f) for LPSCl as the homologous temperature during densification at room temperature (T_H < 0.4)"* · *"it is difficult to define a melting point for LAOC due to its polymeric structure and for LNOC/LTOC due to its nanocrystalline-amorphous nature"* | p.4 | [인쇄] | 맞춘 값 수 · 계산 비용 · 입자 수 (≈40–50 원판 [판독]) · 검증 (실험 74 / 96 % ↔ 모델 0.77 / 0.90 '좋은 일치' 문장만) — 소성이 왜 어려운지 자체 설명은 없음

## m — 받아들일 통찰

- [m] palmer2026 | 탈압 실험값은 '두께를 쟀는가' 부터 본다 — σ 를 두께 고정으로 셈한 값은 되돌아옴 대조가 아니다 | 단계 6 · R4 | SI p.13 그림 S6 캡션
- [m] palmer2026 | 계면 접촉의 방향 검사 = 압력 ↑ ⇒ 계면 R ↓ · C ↑ (1.8–8.5 MPa · 세 재료) — 우리 접촉망 수송에서 접촉 분율과 '협착 항' 의 부호 확인 | 단계 7 · 결과 전 대조 항목 | p.7 · 그림 4e
- [m] palmer2026 | 압축 일 (J) 은 다이 지름 · 질량 · 펀치 보정과 함께만 — '6 mm' 가 질량 · 310 MPa 로는 6.35 mm 로 읽히는 함정 | 단계 4 · 단계 0 | SI p.5 · 카드 §3-1 [카드 산술]
- [m] palmer2026 | 흐름 밖: 이중 전해질 계면 · 가넷 표면 처리 (HT · H₃PO₄ · HCl 재오염 2–3 분) · 탈젖음 Ag 씨앗 무저장 음극 (1–7 MPa CE) — W_ad 보고서 §7 의 가넷 계 꼬리표 | 흐름 밖: W_ad 보고서 · Li 금속 음극 | p.7 · p.10–13

## n — 논문 에이전트 후보

- [n] P. Barai, T. Kinnibrugh, M. Wolfman, J. Garcia, X. Wang, T. T. Fister, H. Iddir and V. Srinivasan, JOM, 2024, 76, 1180–1191 | 이 논문 메조 모델 (크리프 압밀) 의 원전 — 방법이 거기 있을 것 (e · l · M0) · 카드 §4 · §13 | litdb 확인: papers/ 에 barai2024 없음 (barai2021 = 다른 논문)
- [n] L. Merola, V. K. Singh, M. Palmer, J. K. Eckhardt, S. L. Benz, T. Fuchs, L. F. Nazar, J. Sakamoto, F. H. Richter and J. Janek, ACS Appl. Mater. Interfaces, 2024, 16(40), 54847–54863 | LPSCl | Al-LLZO H-E 계면 압력 · 거칠기 · 협착 (m · 단계 7) · 카드 §13 | litdb 확인: merola · 54847 grep 0
- [n] M. Klimpel, C. Černe, J. Šivavec, J. F. Baumgärtner, H. Zhang, R. Widmer, F. Okur, F. Krumeich, K. V. Kravchyk and M. V. Kovalenko, ACS Appl. Energy Mater., 2025, 8(21), 15900–15910 | LPSCl | LLZO H-E 9368 Ω cm² (1 MPa) 출처로 보임 (단계 7) · 카드 §3-6 | litdb 확인: klimpel · 15900 grep 0
- [n] M. Palmer, L. Qian, V. K. Singh, L. Merola, E. Carlson, C. Haslam, J. Janek, L. F. Nazar and J. Sakamoto, Solid State Ionics, 2025, 428, 116948 | 분말-펠릿 ↔ 펠릿-펠릿 협착 (단계 7) · 카드 §13 | litdb 확인: palmer2025 · 116948 grep 0
- [n] S. Pacetti, C. Karlsson, E. Mijit, M. Drüschler, A. Di Cicco, N. Pinto, D. Bresser and J. Rezvani, J. Phys. Chem. C, 2026, 130, 3040–3049 | '입자 크기 → 탈압 되돌아옴' 주장의 출처 (b · 단계 6) · 카드 §3-2 | litdb 확인: pacetti grep 0

## 카드 문제

- 이 카드 안: 없음 (원문 어긋남 31 건은 카드 §10 에 원문 문제로 적음).
- 다른 카드와의 어긋남 (고치지 않음): `papakyriakou2021_mechanical_behavior_inorganic_li_solid_electrolytes_nanoindentation` 의 LPSCl 25 °C E_r ≈33.8 GPa · H ≈1.87 GPa [그 카드 판독] ↔ 이 논문 그림 S5d 가 그 논문 (SI 참고 9) 을 출처로 단 LPSCl E ≈22 · G ≈8.7 · K ≈21 GPa [판독] — 그 논문엔 G · K 가 없다 [다른 카드] → 이 논문 쪽 출처 표기 문제로 보임. `walther2020_carbon_additive_decomposition_thiophosphate_cathode` (탄소 첨가제 분해) 를 이 논문 p.10 이 Ag · Au 층 근거로 인용 (참고 75) — 이 논문 쪽 인용 문제로 보임.
