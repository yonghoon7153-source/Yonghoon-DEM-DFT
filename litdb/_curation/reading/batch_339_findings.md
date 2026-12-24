# 배치 339 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-24 · 듀엣2 · N-255)

카드 = `sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design` (원문 = 출판본 14 쪽 (인쇄 p.1–14 = PDF p.1–14 · 논문 번호 105437) + SI 7 쪽 (Fig. S1–S7 · Table S1–S4) + SI 동영상 1 편 (23.32 s · 정지 화면만 봄 · 크롭 4 장) · 그림 크롭 44 = 도구 20 (그림 8 · SI 그림 7 · 표 5) · 그중 다시 자름 2 (표 1 = 도구가 쪽 전체를 자름 · Fig. S1 = SI 제목 줄 섞임) + 근거 문단 20 + 동영상 정지 화면 4 · 식 크롭 없음 (원문에 번호 있는 식이 없다 · IQR 경계와 상대 오차 식은 문단 크롭 안에 있다)).
서지 (k · l 인용용) = Sun P., Fernandez F., Galvez-Aranda D.E., Chehab J.-P., Vigneaux P., Franco A.A., *Machine learning surrogate modeling of materials extrusion for lithium-ion battery electrode dry manufacturing*, Energy Storage Materials 91 (2026) 105437, DOI 10.1016/j.ensm.2026.105437.
⚠ 재료 = **AM 입자 (화학식 없음) + 바인더 · 탄소나노섬유 응집체 (BC)** · 고온 용융 트윈스크류 압출 (LIB 3D 프린팅 필라멘트) · 압력 축 없음 · LPSCl · NCM 없음 · 실험 없음.  쪽 = 인쇄 쪽.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (SE 없음 · 압력 축 없음).

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
이 배치에 없음.  (BC 의 E 75–150 kPa · ν 0.29–0.49 는 축척된 DEM 입력이지 측정 물성이 아니다 · p.4–5 Table 1.)

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design | 접촉 = Hertz + SJKR 점착 (전작 그대로) · 대안 법칙 쓰지 않음 · 큰 변형 범위 말 없음 | p.3–4 | [본문] | 용융 BC 를 점착으로 흉내 — 소성 대안이 아니다

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
- [g] sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design | 3D 실기 형상 (트윈스크류 + 재순환) · 2D 와의 비교 · 전이에 대한 말 없음 | Fig. 1 · 동영상 | [본문 · 판독] | —

## h — DEM 에서 FE · MPM 으로 넘긴 선례
- [h] sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design | DEM → **ML 대리모형** 으로 넘김 (FE · MPM 아님) · 결론에서 "부피 평균 기술자를 거시 압출 · 인쇄 모델에 국소 기술자로" 넘길 수 있다고 제안 (하지 않음) | p.13 | [본문] | 넘긴 시점 = 준정상 (7 천만 걸음) 뒤의 마지막 40 기록점 평균

## i — 복합 양극 압력별 기공
이 배치에 없음 (압출 출구 국소 V_f 0.25–0.39 [판독 Fig. 4b · 이상치 제외] 는 압력 축이 없고 LIB 필라멘트다 (전해질 종류는 본문에 없음)).

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design | 대리모형은 표본 공간 안에서만 믿을 만함 · 이상 흐름 · 다른 재료에서 떨어짐 | p.13 | [본문] | 가압 · 탈압 계산 자체는 없음
- [j] 같은 카드 | 시계열 보강 모델은 입력 + 짧은 DEM 이 먼저 있어야 해 역설계에 못 쓴다 | p.12 | [본문] | —

## k — DEM 의 한계 (서지: Sun et al., Energy Storage Mater. 91 (2026) 105437)
- [k] sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design | 비용: *"high-fidelity DEM simulations require the explicit tracking of large numbers of particles and their interactions with the processing device geometries, together with sufficiently small time steps … DEM simulations of processes commonly involve large particle populations, millions of time steps, and significant computational resources … the trade-off between physical fidelity and computational cost remains one of the major limitations for the direct use of DEM in large-scale parameter screening and process optimization"* | p.2 | [본문] | 계산비 한계만 · 점접촉 · 강체 구 한계는 말 없음
- [k] 같은 카드 | 국소 요동: *"Due to the discrete nature of the DEM approach, significant temporal fluctuations are observed at the local domain. Instantaneous values reflect local particle configurations and transient rearrangements, and therefore do not directly represent the global state of the system."* · 대표 네 경우 V_f 표준편차 0.007–0.014 | p.8 · Fig. 2b | [본문 · 판독] | 대리모형 시험 MAE (0.013 · 독립 시험이 아닌 것으로 보임) 와 크기는 비슷하나 순간값의 요동이라 40 점 평균을 맞히는 오차와 바로 견줄 수 없다 [카드 해석]
- [k] 같은 카드 | 보정값이 물성이 아님: 회전수는 *"scaled consistently with the reduced geometric dimensions and the increased effective Young's modulus … should not be interpreted as a direct representation of the experimental screw speed"* · *"intended primarily for comparative analysis … rather than for point-by-point quantitative reproduction of experimental measurements"* | p.4 | [본문] | —
- [k] 같은 카드 | 출구 막힘 (7 천만 걸음 안에 정상 상태 못 감) · 큰 수치 요동 → 이상치 (5 경우 · 6.2 %) | p.5 · p.9 · Table S1 | [본문 · 카드 산술] | —

## l — 소성변형이 왜 어려운가
- [l] sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design | **말 없음** — 소성을 다루지 않는다.  우회 = BC 의 용융 상태를 SJKR 점착 에너지 밀도 (CED 1.0–2.5 kJ/m³ · 전작 1.5) 로 흉내 · 섬유는 Halpin–Tsai 로 E_BC · ν_BC 에 균질화 · 맞춘 값 = 입력 범위 (예비 시험 · 경험) · 검증 = 전작의 추세 비교만 · 비용 = 81 경우 × 7 천만 걸음 이상 · 벽시계 20–40 일 (어림 · 전작 카드의 런 하나 8–10 주와 맞지 않음) | p.4 · SI p.2 | [본문] | —

## m — 받아들일 통찰
- [m] sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design | **보고 꼴**: 모델마다 시험 R² 와 CV-R² (± 표준편차) 를 나란히 → 단일 나눔의 눈속임 (KNN 시험 R² 1.000 vs CV −0.372) 이 드러난다 (이 논문은 시험 점이 학습에 섞인 것으로 보임 → 시험 R² 는 인용하지 않는다).  우리 쪽 = 흐름 밖: LHS → ML 인계 · 기준선 · 디자인 공간 holdout 을 더해 쓴다 | Fig. 5 · Fig. S5 | [판독] | —
- [m] 같은 카드 | **역설계 최적점에도 학습 이상치 필터를 다시 댄다**: σ_BC 최적점 (입력 상자 꼭짓점) 의 DEM 값 0.2785 가 학습에서 뺀 이상치 (0.24 · 0.27) 보다 크다.  우리 쪽 = 결과 전 대조 항목 (최적화 상자를 학습 표본 안쪽으로 제한) | Table S2–S3 · Fig. 4d | [본문 · 판독 · 카드 해석] | —
- [m] 같은 카드 | **짧은 DEM 앞부분 (A2) 또는 앞부분 + 입력 (A4) 으로 끝값 맞히기** — σ_BC R² 0.933–0.939 (점 20 개).  우리 쪽 = 흐름 밖: 긴 런 줄이기 · 단계 0 ("앞부분 길이" 와 끝값 구간이 겹치지 않게 결과 전에 적기 — 이 논문은 길이를 안 적었다) | Fig. 8 · p.6 | [판독 · 본문] | —
- [m] 같은 카드 | **기술자 정의를 옛 런으로 숫자 대조**: 전작 5000 rpm 여덟 경우의 σ_BC = 전작 σ_e/10 S m⁻¹ (차이 0.002–0.004) · τ_f = 전작 τ (차이 0.003–0.011) · V_f = 전작 D_eff·τ 역산값 (차이 0.000–0.003).  우리 쪽 = 흐름 밖: 파이프라인을 바꿀 때 옛 런을 다시 넣어 같은 숫자인지 확인 | Fig. S1–S3 · 전작 카드 §3 | [판독 · 카드 산술] | —

## n — 논문 에이전트 후보
- [n] A. Hadi, Y. Pang, D. Schott, Systematic DEM calibration of two-component mixtures using AI-accelerated surrogate models, Powder Technol. 464 (2025) 121190, https://doi.org/10.1016/j.powtec.2025.121190 (원문 참고 [36] 그대로) | m · e — 두 성분 혼합 DEM 보정에 대리모형을 쓴 선례 (우리 AM + SE 두 상 DEM 보정 · LHS → ML 인계와 같은 꼴) · 카드 §2 계보 · §9 | papers/ 목록 'hadi' 없음 · '121190' grep 0
- [n] U. Vijay, F. Fernandez, D.E. Galvez-Aranda, M. Asch, A.A. Franco, A physics-induced surrogate modeling framework for lithium-ion battery electrode manufacturing, J. Power Sources 688 (2026) 240416, https://doi.org/10.1016/j.jpowsour.2026.240416 (원문 참고 [54] 그대로) | m — 이 논문이 한계 해결책으로 가리킨 "물리 제약 대리모형" (p.13) · 카드 §5-6 · §12 | papers/ 목록 'vijay2026' 없음 · '240416' grep = sankar2026 카드의 인용만
- [n] B. Alkin, T. Kronlachner, S. Papa, S. Pirker, T. Lichtenegger, J. Brandstetter, NeuralDEM for real time simulations of industrial particular flows, Commun. Phys. 8 (2025) 440, https://doi.org/10.1038/s42005-025-02342-4 (원문 참고 [31] 그대로) | h · m — DEM 을 신경망으로 실시간 대체한 산업 유동 선례 (이 논문 서론 p.2 의 DEM 비용 문장 근거) · 카드 §15 k | papers/ 목록 'alkin' · 'NeuralDEM' 파일 없음 ('alkin' grep 은 다른 낱말 일치)

## 카드 문제
- 카드 문제 없음 (새 카드).  원문 문제는 카드 §11 에 18 항목 (Table S1 포아송비 열 = 영률 열 복사 · V_f 정의 두 곳 반대 · 모델 수 8 vs 9 · A3 τ_f R² 0.597 vs '0.5 아래' · CV 기준 모델 고르기와 SI 숫자 어긋남 · '앞부분' 길이 없음 · QSS 평균 구간 vs Fig. S1–S3 띠 · 인쇄 평균 (그림 주석 문제) · BC 질량 분율 SHAP 없음 · Fig. 5a vs S5 숫자 · SHAP 해석 어긋남 · 과적합 없음 주장 · 상대 오차 부호 · Fig. 1 신경망 그림 · Table S1 의 case 41 · 72 이름 바뀜 (Fig. S4 가 맞음) · Fig. 4a 상관 종류 미기재 (Fig. S4 로 되짚으면 Pearson · 81 경우 전부) · 전작 카드에 보탠 것 (16 번 · 원문 문제 아님) · 시험 집합이 독립으로 보이지 않음 · CED 를 p.3 은 공정 변수 · p.4 는 BC 입자 성질로 분류).
- **다른 카드에 보탠 것 (2026-12-24 · 그 카드 §4.2 · §10 (B)-5 에 한 줄씩)**: `sun2026_dem_extrusion_recirculation_dry_electrode` — ⓐ 그 카드가 n/a 로 둔 CED 값 = 1.5 kJ/m³ (이 논문 p.4) ⓑ 그 카드 §10 (B)-5 의 기공률 관례 — 이 논문의 전작 경우 V_f 가 전작 Fig. 6 보다 ≈ +0.05 높고 그 카드의 D_eff·τ 역산과 맞는다 (이 카드 §3-F).
