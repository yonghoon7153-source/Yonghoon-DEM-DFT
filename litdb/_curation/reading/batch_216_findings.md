# batch 216 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-177)

대상: `moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure` · N-177 (후보 표 밖 · 1저자 12-18 둘째 묶음 2 번 B2 직접 업로드 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청) · 본문 13 쪽 + SI 24 쪽 + Source Data (텍스트 · 저장소 밖)
서지: Saeed Moradi, Beniamin Zahiri, Paul V. Braun, *Cathode chemomechanics controls Li metal solid-state battery performance under low stack pressures*, *Nat. Commun.* 16, 9266 (2025) · DOI 10.1038/s41467-025-64358-2

실험 논문이다 — DEM · MPM · FEM 역학 계산 0 · DFT 0.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (LPSC 60 mg · 10 mm · 500 MPa 한 점 · 밀도 · 기공 측정 없음 — 카드 §3-1)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (500 MPa 제작 → 1 MPa 운전 전환 방법 · 두께 · 되돌아옴 측정 없음 — 카드 §12)

## c — 항복·경도·크리프와 환산

이 배치에 없음 (SE · Li 역학 값 측정 0)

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

이 배치에 없음 (복합 양극 조성만 · 기공률 0 · 공극은 Li 음극 계면의 정성 관찰 — 카드 §3-8)

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] `moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure` | 응력 셀을 400 MPa 20 분 누른 까닭을 *"crucial for minimizing mechanical relaxation during stress measurements"* 라 적고, 그래도 72 h 이완 뒤 측정 — 제작 압착 뒤 남는 이완이 kPa 단위 측정을 가린다는 인정 | 본문 p.10–11 · `txt_p11_force_sensor_setup.png` | [인쇄] | 이완 크기 · 시간 상수 수치 없음
- [j] `moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure` | 운전 스택압 거는 방법 · 순환 중 실제 압력 기록 · 양극층 두께 · 기공률이 없다 | 카드 §12 | [미확인] | 단계 6 꼬리표로만

## k — DEM의 한계

- [k] `moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure` (Moradi, Zahiri & Braun, 2025, *Nat. Commun.*) | **말 없음** (DEM · 입자 계산을 쓰지도 인용하지도 않는다 · 모델 논문 인용은 Vishnugopi 2023 하나 · 공극 전압 신호 근거로만) | p.6 | [인쇄] | —

## l — 소성변형이 왜 어려운가

- [l] `moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure` (Moradi, Zahiri & Braun, 2025, *Nat. Commun.*) | **말 없음** (소성 · 대변형을 다루지 않음 · Li 크리프도 말로만) | — | [인쇄] | —

## m — 받아들일 통찰

- [m] `moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure` | 운전압이 낮을수록 양극 부피 변화의 **부호** 가 Li 계면을 가른다 (1 MPa 에서 P ↔ N 차 · 5 MPa 에서 사라짐) → 단계 6 시나리오 표에 운전압과 AM 충전 부피 변화 부호 (우리 NMC = 수축) 를 짝으로 적는다 | 단계 6 · p.6 · 그림 3d · `txt_p6_ccd_voiding_map.png` | [인쇄] · [판독] | Li 금속 음극 셀 · 양극 복합층 압밀과 다른 계면
- [m] `moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure` | 하중 측정 이완 처리 넷 (제작 400 MPa 20 분 · 60 MPa 걸고 72 h 대기 · PEEK 대신 석영 원판 · 기준선만 빼고 평활 없음) → 압력–시간 실험값을 결과 전 대조 항목에 넣을 때 이 넷이 적힌 것만 넣는다 | 결과 전 대조 항목 · p.10–11 · `txt_p11_force_sensor_setup.png` | [인쇄] | —
- [m] `moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure` | 함정: 'MPa/(mAh/cm²)' 정규화 막대 (그림 2h) 일부가 1.2 mAh/cm² 로 나눈 kPa 원 그림 (S6) 과 안 맞는다 → 문헌의 정규화 응력을 옮길 때 분모를 먼저 확인 | 흐름 밖: 사이클 장부의 양극 ΔV · 압력 해석 · 카드 §3-4 | [판독] · [카드 산술] | —

## n — 논문 에이전트 후보

- [n] Zhang, W. et al. (Electro)chemical expansion during cycling: monitoring the pressure changes in operating solid-state lithium batteries. J. Mater. Chem. A 5, 9929–9936 (2017) | 축 하중 측정의 원전 (결과 전 대조 항목 · m 둘째 줄) | 참고 6 · 카드 §13 | litdb 카드 없음 (papers/ 에 zhang2017 · 제목 낱말 없음 · 다른 카드 속 인용뿐)
- [n] Gao, X. et al. Solid-state lithium battery cathodes operating at low pressures. Joule 6, 636–646 (2022) | 낮은 운전압 양극의 직접 선행 (단계 6 꼬리표) | 참고 46 · 카드 §13 | 카드 없음
- [n] Vishnugopi, B. S. et al. Asymmetric contact loss dynamics during plating and stripping in solid-state batteries. Adv. Energy Mater. 13, 2203671 (2023) | 접촉 상실 동역학 모델 (k · l 후보 문장이 있을 수 있는 모델 논문) | 참고 39 · 카드 §13 | 카드 없음

## 카드 문제

- `li2026_electrochemomechanical_coupling_asslmb_review` L76: *"003-LCO 충전 +≈40 kPa (압축)"* — +40 kPa 는 P-LCO (본문 p.3) 이고 003-LCO 는 ≈+95–111 kPa [판독 그림 1c–d] · *"200 사이클 > 99 %"* 는 본문 220 회 99 % (p.7). 남의 카드라 고치지 않았다.
- 원문 쪽 어긋남 (S9 / S10 캡션 ↔ 그림 · 그림 2h 정규화 · 이용률 80 ↔ 72 % · 표 S2 ↔ 본문 · S18 조성 · 그림 6b 전류 · SC-NMC622 ↔ 631 · EIS '1–500 MHz' · 'c-axis parallel' 낱말 · 4e/4f 표지 · 그림 3 캡션 a–c 순서) 은 카드 §10 에 적었다. SI 누락 없음.
- 12-18 원본 Source Data xlsx (84 시트) 를 받아 끝까지 대조: 텍스트판의 '≈1,000 줄 잘림' 은 변환본 문제였다. 고친 값 — 1c 1 C 최대 ≈+21 / +19 kPa · 그림 3a = N-LCO · 3c = P-LCO (캡션이 거꾸로) · 6a 1 mA/cm² 0.97–1.14 · S20 N 103–114 · S6d −74 · S22 −35 / −63 kPa. 새로 적은 것 — 5c 143 회 77 % · 6d 223 회 뒤 ≈268 회 ≈57 % (그림에 없음) · 6b 시트도 1.2 mA/cm² · 4e/4f 표지 바뀜은 원본에서도 같음.
