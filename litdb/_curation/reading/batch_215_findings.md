# batch 215 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-176)

대상: `liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination` · N-176 (후보 표 밖 · 1저자 12-18 둘째 묶음 1 번 B1 직접 업로드 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청) · 본문 8 쪽 + SI 7 쪽
서지: Boyang Liu, Shengda D. Pu, Christopher Doerrer, Dominic Spencer Jolly, Robert A. House, Dominic L. R. Melvin, Paul Adamson, Patrick S. Grant, Xiangwen Gao, Peter G. Bruce, *The effect of volume change and stack pressure on solid-state battery cathodes*, *SusMat* 3, 721–728 (2023) · DOI 10.1002/sus2.162

실험 논문이다 — DEM · MPM · FEM 역학 계산 0 · DFT 0.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (LPSC 펠릿 400 MPa 5 분 한 점 · 0.9 mm · 밀도 · 기공 측정 없음 — 카드 §3-5)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (제작 400 MPa → 운전 0.1–50 MPa 전환은 방법에 한 줄도 없다 · 두께 · 되돌아옴 측정 없음 — 카드 §4)

## c — 항복·경도·크리프와 환산

이 배치에 없음 (LPSC 는 *"soft nature"* 로 FIB 커튼 줄무늬를 설명하는 데만 나온다 · 탄성률 · 항복 값 0 · SE 강도 효과는 참고 45 인용)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

- [d] `liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination` | 정성만: 운전 스택압이 *"maintain the micro-scale integrity and physical contact of a high fraction of SE/CAM particle interfaces"* — 압력 ≥2 MPa 에서 Nb₂O₅ (+3.8 %) 접촉 유지 · <2 MPa 에서 입자 사이 틈 [인쇄 p.3–4] | p.3 오른쪽 단 · 그림 3D–F · `txt_p3_lto_role_of_stack_pressure.png` | [인쇄] · 단면 [판독] | 하중 분담 · 접촉력 측정 0 · AM : LPSC = 1 : 1 부피 한 조성

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 경고·증거

이 배치에 없음 (P-FIB 로 100 µm 육면체를 파지만 조건마다 2D 단면 한 장 · 3D 재구성 · 2D ↔ 3D 비교 없음)

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

- [i] `liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination` | 운전압별 해체 단면: 0.5 MPa 30 회 *"significant voiding from inter-particle cracking"* · 5 MPa 30 회 접촉 비율 높음 · 원상 연속 (그래도 작은 빈 곳 표시 ≈10 곳 [판독]) — **공극률 수치 0** · 제작 400 MPa 뒤 기공률도 0 | p.4 오른쪽 단 · 그림 3D–F · `txt_p4_fibsem_voiding_0p5_vs_5MPa.png` | [인쇄] · [판독] | 단면 하나씩 · 정성 · 제작 기공과 순환 뒤 공극을 나누지 않음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] `liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination` | 제작 400 MPa → 운전압 전환 방법 · 스프링 강성 · 순환 중 실제 압력 (하중 센서 값) 을 보이지 않는다 · 같은 400 MPa 로 만든 셀을 운전압만 바꿨다 | SI p.3 · `txt_SI_p3_cell_assembly_loading_spring.png` | [미확인] | 운전압 '문턱' 은 탈압 이력을 모른 채 읽어야 한다
- [j] `liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination` | 저자 스스로 문턱이 입자 크기 · 전도도 · 층 두께 · 균일도 · 치밀화에도 달렸다며 *"The quantitative description is still an open question"* | p.5 오른쪽 단 · `txt_p5_critical_pressure_open_question_R.png` | [인쇄] | —

## k — DEM의 한계

- [k] `liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination` (Liu et al., 2023, *SusMat*) | **말 없음** (DEM 을 쓰지 않는다). 닿는 문장: *"It was also predicted by modeling that a lower stiffness SE has a better tolerance of the active materials volume change"* (참고 46 = Bucci 2017 · 연속체 CZM) | p.5 · `txt_p5_critical_pressure_open_question_R.png` | [인쇄] | 인용일 뿐

## l — 소성변형이 왜 어려운가

- [l] `liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination` (Liu et al., 2023, *SusMat*) | **말 없음** (소성 · 대변형 다루지 않음 · LPSC 'soft' 는 FIB 가공 흔적 설명) | p.4 | [인쇄] | —

## m — 받아들일 통찰

- [m] `liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination` | 제작압 (400 MPa) 과 운전압 (0.1–50 MPa) 을 나눈 셀 꾸림 = 우리 단계 5 → 6 시나리오와 같은 꼴 · 운전압 후보 0.1 (외부 지그 없음) · 2 (이 논문 문턱) · 50 MPa (실험실 관행 '>50 MPa') | p.2 · p.4 · `txt_p2_over_50MPa_practical.png` | [인쇄] | 2 MPa 는 이 조성 · 크기 · 60 °C · 30 회 · 셀 하나의 값 — 검증 대상 아님
- [m] `liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination` | 문턱 아래 손실은 첫 사이클에 몰린다 (0.1 MPa 효율 62 % → 2 회 >90 %) — 접촉 분리 모델은 첫 팽창 · 수축 한 번에서 결판나는지 먼저 본다 | p.4 · `txt_p4_first_cycle_most_severe_2col.png` | [인쇄] | 0.5 MPa 는 30 회 내내 떨어져 ≈48 % [판독] — 저자 말 없음
- [m] `liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination` | '첫 사이클 효율' 은 분모 정의 (1.4–1.9 V 방전 몫 · 1.9 V 위 ≈26 mAh g⁻¹ 제외) 를 함께 옮긴다 · 부피 변화 % 는 부호 · 방향 (b 축 +6.6 %) 을 함께 옮긴다 | 그림 1 캡션 · 표 S1 · `txt_p3_ce_definition_contact.png` | [인쇄] · [판독] · [카드 산술] | NCM 은 충전 수축 — 같은 % 로 묶지 않는다
- [m] `liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination` | 해체 단면의 틈은 AM–SE 계면 · 입자 사이 (*"SE/CAM interface delamination"*) 이지 AM 입자 파괴가 아니다 → 우리 R7 근거로 쓰지 않는다 | p.5 · 그림 3E · `txt_p5_lto_100pct_S14b_typo.png` | [인쇄] · [판독] | —

## n — 논문 에이전트 후보

- [n] A. Kato, M. Yamamoto, A. Sakuda, A. Hayashi, M. Tatsumisago, "Mechanical properties of Li₂S–P₂S₅ glasses with lithium halides and application in all-solid-state batteries," ACS Appl. Energy Mater. 1, no. 3 (2018): 1002–1007 | 'SE 강도가 낮으면 접촉 상실이 적다' 의 실험 원전 · SE 탄성률 입력 | 참고 45 | litdb 카드 없음
- [n] F. Strauss, L. de Biasi, A.-Y. Kim, et al., "Rational design of quasi-zero-strain NCM cathode materials for minimizing volume change effects in all-solid-state batteries," ACS Mater. Lett. 2, no. 1 (2020): 84–88 | 부피 변화 축의 NCM 판 | 참고 30 | 카드 없음
- [n] G. Conforto, R. Ruess, D. Schröder, et al., "Quantification of the impact of chemo-mechanical degradation on the performance and cycling stability of NCM-based cathodes in solid-state Li-ion batteries," J. Electrochem. Soc. 168, no. 7 (2021): 070546 | 화학-기계 열화 정량 | 참고 27 | 카드 없음
- [n] H.-C. Yu, D. Taha, T. Thompson, et al., "Deformation and stresses in solid-state composite battery cathodes," J. Power Sources 440 (2019): 227116 | 복합 양극 변형 · 응력 계산 (DEM 축 직접) | 참고 10 | 카드 없음
- [n] D. H. S. Tan, Y.-T. Chen, H. Yang, et al., "Carbon-free high-loading silicon anodes enabled by sulfide solid electrolytes," Science 373, no. 6562 (2021): 1494–1499 | 큰 부피 변화 (Si) 의 스택압 대조점 | 참고 44 | 카드 없음

## 카드 문제

없음 — 원문 쪽 어긋남 (오기 셋 · 적재량 / 두께 산술 · 4 / 3.8 / 6 % · α ↔ H 표기 · 입자 크기 '비슷' · 효율 분모 · 1 MPa 점 ≈94.5 %) 은 카드 §10 에 적었다. SI 누락 없음 (본문 'S14' = SI 그림 S4).
