# batch 232 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · N-193)

대상: `planden2025_pybop_battery_model_parameterisation_design_optimisation` · N-193 (후보 표 밖 · 1저자 12-18 업로드 F1 · DFT / DEM 나눠 쓰기 · F2 BattMo 와 같은 소프트웨어 분류 · SI 누락 보고 요청) · 10 쪽 (인쇄 쪽 = PDF 쪽 · SI 없음 · JOSS)
서지: Brady Planden, Nicola E. Courtier, Martin Robinson, Agriya Khetarpal, Ferran Brosa Planella, David A. Howey, *PyBOP: A Python package for battery model optimisation and parameterisation*, J. Open Source Softw. 10(116), 7874 (2025) · DOI 10.21105/joss.07874

PyBaMM 연속체 전지 모델의 매개변수 추정 · 설계 최적화 패키지 소개문이다 — DFT 0 · DEM 0 · 압축 · 탈압 0 · 실험 자료 0 (합성 되찾기만). 값은 하나도 우리 쪽으로 옮기지 않는다.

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

이 배치에 없음

## g — 2D 결과를 3D 로 옮길 때의 경고나 증거

이 배치에 없음 (모델 차원 말 0 회)

## h — DEM 에서 FE · MPM 으로 넘긴 선례와 넘긴 시점

이 배치에 없음

## i — 복합 양극 (AM + SE) 의 압력별 기공

이 배치에 없음 (설계 예의 '양극 활물질 부피 분율' 0.420 → 0.429 · 기공률은 그 분율에 묶어 정함 — 압력 말 없음 · 카드 §4-6 · p.8 · [판독 벡터])

## j — 카드가 스스로 '아직 못 한다 · 한계' 라고 적은 것 가운데 가압 · 탈압과 닿는 것

이 배치에 없음 (원문 한계 문장: EIS 시뮬레이터는 기울기 최적화 · 표본추출 불가 · p.5 — 가압 · 탈압과 무관)

## k — DEM 의 한계

- [k] planden2025_pybop_… (Planden 외 2025 · J. Open Source Softw. 10, 7874) | 말 없음 (DEM 이 원문에 안 나온다). 가장 가까운 일반 문장: *"different model structures will lead to different parameter estimates from the same dataset for parameters-in-common, such as diffusion time or series resistance."* — 맞춘 값은 모델에 묶인다 (DEM 연화 E_eff 를 물성이 아닌 맞춘 값으로 부르는 근거의 일반형 · 시연 · 인용 없는 주장) | p.3 · `txt_p3_model_structures_estimates.png` | [인쇄] | 연속체 전지 모델 문맥 · DEM 직접 언급 아님

## l — 소성변형이 왜 어려운가

이 배치에 없음 (역학 모델 0)

## m — 받아들일 통찰

- [m] planden2025_pybop_… | 맞춘 값의 식별성을 **비용 지형 한 장** (맞출 값 × 다른 손잡이) 으로 먼저 본다 — 1C 방전 하나는 확산계수 방향으로 열린 골짜기 (Fig. 2), EIS 는 닫힌 띠 (Fig. 3) | 자리: 단계 4 (σ_y · E_eff 를 기공 한 점에 맞출 때) · 조건 R5 | 왜: p.4–5 · Fig. 2 · 3 [판독 눈] (지형 색 띠 단위는 원문 문제 · 카드 §10-4)
- [m] planden2025_pybop_… | 맞춘 값에 **사후 구간** 을 단다 (Haario–Bardenet MCMC · 참값 셋 모두 95 % 구간 안 · 폭 3.4 % · 6.3 %) | 자리: 단계 4 보고 · 흐름 밖: STEP4 PyBaMM 대조 매개변수 | 왜: p.7 · Fig. 7 [판독 벡터]
- [m] planden2025_pybop_… | 크기 차가 큰 두 값을 함께 맞출 때는 **로그 공간**에서 찾는다 (공통 걸음 크기 · 수렴 개선) | 자리: 단계 4 (E_eff ~GPa ↔ 마찰 ~0.1 같은 짝을 같이 맞출 때) | 왜: p.5 · `txt_p5_log_transform_bfgs.png` [인쇄]
- [m] planden2025_pybop_… | 함정 — '합성 자료 되찾기' (같은 모델로 만들고 맞춤) 는 코드 검증이지 모델 검증이 아니다 · 본문 잡음 값 (2 mV) 이 그림 (5 mV) 과 달랐다 = 합성 문제의 설정값도 그림에서 다시 확인 | 자리: U 시험 이름 붙이기 · 흐름 밖: M5 export 에 '어느 모델로 맞췄나' 칸 | 왜: p.4 · Fig. 4 · 7 [판독 벡터 · 카드 산술 §13-2]

## n — 논문 에이전트 후보

- [n] Aitio, A., Marquis, S. G., Ascencio, P., & Howey, D. (2020). Bayesian parameter estimation applied to the li-ion battery single particle model with electrolyte dynamics. IFAC-PapersOnLine, 53(2), 12497–12504. https://doi.org/10.1016/j.ifacol.2020.12.1770 | 왜: m (맞춘 값의 식별성 · 사후분포 선례 · SPMe) · 카드 §참고문헌 | litdb 확인: papers/ 에 aitio 없음
- [n] Wang, A. A., O'Kane, S. E. J., Brosa Planella, F., … Foster, J. M. (2022). Review of parameterisation and a novel database (LiionDB) for continuum Li-ion battery models. Progress in Energy, 4(3), 032004. https://doi.org/10.1088/2516-1083/ac692c | 왜: m (M5 P2D export 꼴 · 매개변수 출처 표) | litdb 확인: papers/ 에 'liiondb' · 'parameterisation' 제목 카드 없음 (wang2022_* 카드는 다른 논문)

## 카드 문제

없음 (원문 문제는 카드 §10 · 12 항목 — 잡음 2 mV ↔ 5 mV · Ω 글자 빠짐 · 지형 색 띠 단위 · SAlib 인용 없음 · 재현 정보 없음 등)
