# batch 233 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · N-194)

대상: `raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox` · N-194 (후보 표 밖 · 1저자 12-18 업로드 F2 · DFT / DEM 나눠 쓰기 · F1 PyBOP 과 같은 소프트웨어 분류 · SI 누락 보고 요청) · 7 쪽 (인쇄 쪽 = PDF 쪽 · SI 없음)
서지: Xavier Raynaud, Halvor Møll Nilsen, August Johansson, Eibar Flores, Lorena Hendrix, Francesca Watson, Sridevi Krishnamurthi, Olav Møyner, Simon Clark, *BattMo - Battery Modelling Toolbox*, arXiv:2512.17933v2 [physics.comp-ph] (2026-06-11) · 프리프린트 · 학술지 · DOI 없음

DFN 바탕 MATLAB 유한체적 전지 셀 모델 도구의 소개문이다 — DFT 0 · DEM 0 · 압축 · 탈압 0 · 식 0 · 검증 · 성능 숫자 0. 값은 하나도 우리 쪽으로 옮기지 않는다.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음 (이 논문의 수치 = 셀 척도 저차 유한체적 · 완전 암시 · MRST 바탕 · p.2 — MPM 아님)

## g — 2D 결과를 3D 로 옮길 때의 경고나 증거

- [g] raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox (Raynaud 외 · arXiv 2025/2026) | 셀 형상 차원만: P2D (1D 격자) · P3D (2D 격자) · 3D 코인 · 파우치 · 젤리롤 · PyBaMM 은 2D · 3D 가 "just recently (2025)" 라는 저자 평가 · 2D ↔ 3D 결과 차이 숫자 0 | p.1 §1 · p.2 §2 · §3.2 | [인쇄] | 입자 · 미세구조 차원이 아니라 셀 차원 · 증거 없음

## h — DEM 에서 FE · MPM 으로 넘긴 선례와 넘긴 시점

이 배치에 없음

## i — 복합 양극 (AM + SE) 의 압력별 기공

이 배치에 없음

## j — 카드가 스스로 '못 한다 · 한계' 라고 적은 것 (가압 · 탈압 계산과 닿는 것)

- [j] raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox | 원문은 한계를 거의 말하지 않는다 — 스스로 적은 약점은 "PyBaMM 의 열화 모델 폭이 크다" (상대 평가) 하나 · 카드가 본 빈칸: 고체 전해질 · 입자 접촉 · 적층압 0 회 · 식 0 · 검증 0 | p.2 §2 · 카드 §10 · §12 | [인쇄] · [카드 추론] | 가압 · 탈압과 닿는 것 없음

## k — DEM 의 한계

- [k] raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox (Raynaud 외 · arXiv:2512.17933) | 말 없음 (DEM 이 원문에 안 나온다 · 입자는 DFN 대표 구 입자 고체 확산뿐) | 전 7 쪽 낱말 셈 · 그림 2 | — | 인용 불가

## l — 소성변형이 왜 어려운가

- [l] raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox (Raynaud 외 · arXiv:2512.17933) | 말 없음 — 기계 쪽은 기능 목록의 "Silicon swelling model" 한 줄 (식 · 설명 · 참고문헌 0) | p.2 §3.1 | [인쇄] | 인용 불가

## m — 받아들일 통찰

- [m] raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox | 흐름 밖: M5 / T8 (P2D 파라미터 export) — 넘김 꼴 후보로 "JSON 스키마 + BattINFO 온톨로지 (FAIR)" 를 적어 둔다 · 왜: 셀 모델 쪽 소비자가 매개변수를 받는 표준 꼴 하나가 원문에 이름으로 있다 (스키마 항목은 원문 0 → 저장소 문서 대조 필요) | p.1 초록 ¶2 | [인쇄]
- [m] raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox | 흐름 밖: STEP4 대조 — PyBaMM 다음 둘째 연속체 셀 모델 후보 (MATLAB 판 · 또는 PyBattMo = Julia 판 감싸개) · 왜: 다른 이산화 (유한체적 · MRST) 의 독립 대조 · 단 같은 문제 대조 숫자가 원문에 없으니 '검증된 기준' 이라 부르지 않는다 | p.2 §2 · §3 · p.5 표 | [인쇄] · [카드 추론]
- [m] raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox | 흐름 밖: 모델 짜임 — 부분 모델을 바꾸지 않고 결합 모델에 새 가지만 더하는 계산 그래프 꼴 (뿌리 = 지배 변수 · 잎 = 지배 식) · 우리 다중 물리 결합 코드 (STEP3 · STEP4) 의 의존 정리법 참고 | p.4 §3.3 · 그림 2 | [인쇄] · [판독] (그림 2 에선 잎에 출력 cAverage 도 있음)

## n — 논문 에이전트 후보

- [n] Marc Doyle, Thomas F. Fuller, and John Newman, Modeling of Galvanostatic Charge and Discharge of the Lithium/Polymer/Insertion Cell, J. Electrochem. Soc. 140(6):1526–1533, 1993, doi 10.1149/1.2221597 | 왜: DFN 원전 — BattMo 바탕 모델 · 우리 STEP4 · M5 식의 원전 (질문 m 흐름 밖) · 카드 §13 | litdb 확인: papers/ 에 doyle 파일 0 (12 카드가 언급만)
- [n] Valentin Sulzer, Scott G Marquis, Robert Timms, Martin Robinson, and S Jon Chapman, Python battery mathematical modelling (pybamm), J. Open Res. Softw. 9(1), 2021, doi 10.5334/jors.309 | 왜: 우리 STEP4 대조 코드의 원전 · 카드 §13 | litdb 확인: sulzer · pybamm 파일 0
- [n] Simon Clark, Xavier Raynaud, Halvor Møll Nilsen, and August Johansson, Advanced coupled electrochemical-thermal simulations of 4680 cylindrical cells on a pseudo-four-dimensional grid, J. Electrochem. Soc. 173(7):070503, April 2026, doi 10.1149/1945-7111/ae4896 | 왜: BattMo 를 실제 셀에 쓴 결과 · 격자 · 비용 (이 소개문에 없는 숫자) · 카드 §13 | litdb 확인: clark · 4680 파일 0

## 카드 문제

없음 (정본 다른 카드의 BattMo 2 차 인용 0 건 — `git grep -i battmo litdb/` 결과 이 카드 밖 0)
