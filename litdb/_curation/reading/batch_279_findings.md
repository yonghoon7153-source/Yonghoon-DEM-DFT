# batch 279 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-22 · N-215)

대상: `peng2026_ht_ml_magus_phonon_screening_li2y8br9_li_conductor` · N-215 (1저자 12-22 업로드 · 의도 메모 없음) · 본문 9 쪽 + SI 3 쪽 (표 S1 · S2)
서지: Evan Peng, Ogheneyoma Aghoghovbia, Ming Hu, *High-Throughput Discovery of Lithium-Ion-Conducting Solid Electrolytes through Machine Learning-Accelerated Structure Prediction and Phonon Screening*, *J. Phys. Chem. C* (2026, ASAP · 권 · 쪽 미배정) · DOI 10.1021/acs.jpcc.6c05845

순수 원자 계산 논문 (구조 생성 + 범용 MLIP + 포논 + MD + AIMD + NEB) — 실험 0 · DEM 0 · MPM 0. 쪽 = PDF 쪽 (인쇄 A–I).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (원자 계산 · 압력 0).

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

이 배치에 없음 (Li 확산 경로가 2D 라는 말은 있으나 입자 모형의 차원 이야기가 아니다 · p.7).

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

이 배치에 없음 (가압 · 탈압과 닿는 한계 없음).

## k — DEM의 한계

- [k] `peng2026_ht_ml_magus_phonon_screening_li2y8br9_li_conductor` (Peng, Aghoghovbia, Hu, 2026, *J. Phys. Chem. C*) | **말 없음** (DEM 을 쓰지도 인용하지도 않는다) | — | [인쇄] | —

## l — 소성변형이 왜 어려운가

- [l] `peng2026_ht_ml_magus_phonon_screening_li2y8br9_li_conductor` (Peng, Aghoghovbia, Hu, 2026, *J. Phys. Chem. C*) | **말 없음** (입자 변형 계산 0) | — | [인쇄] | —

## m — 받아들일 통찰

- [m] `peng2026_ht_ml_magus_phonon_screening_li2y8br9_li_conductor` | 범용 MLIP MD 를 통과한 셋 중 AIMD 에서 골격을 지키면서 확산이 이어진 것은 하나 (힘 RMSE 0.116) · RMSE 가 가장 작은 0.096 eV/Å 후보는 떨어졌다 → 힘 RMSE 만으로 확산을 보증하지 않고 같은 창의 MSD 를 기준 계산과 견준다 · 흐름 밖: MLIP 검증 규율 | p.6 · Fig. 4 · 카드 §0-1 · §10-⑧ | [인쇄] · [카드 해석] | 후보 셋 · 탈락 둘의 AIMD 길이 · MSD 없음 — 짧은 궤적 탓일 수도 있다
- [m] 같은 카드 | 맞춤 구간을 안 적은 D 는 같은 궤적에서도 ×2–×3 흔들린다 (AIMD 0.034–0.092 · MLP 한 궤적 0.024–0.057 Å²/ps) → 창 · 시간 원점 · 시드 수를 결과 전에 적고 대리와 기준을 같은 창으로 맞춘다 · 흐름 밖: MD 확산 판독 | p.3 · p.7 · Fig. 5 · 카드 §4-2 | [판독] · [카드 산술] | 원문 맞춤 구간 [미확인] 이라 원문 값의 재현이 아니다
- [m] 같은 카드 | 만든 구조를 풀로 쓰면 전하 균형 · 평균 산화수 · 최단 금속–금속 거리를 MD 앞의 첫 거름으로 둔다 — 제약 없이 돌린 이 깔때기는 Y 평균 +0.875 · Y–Y 3.40–3.46 Å 인 후보를 남겼다 · 흐름 밖: 후보 풀 감사 | p.2 · Table S2 · 카드 §4-3 | [인쇄] (제약 없음) · [카드 산술] | Li⁺ · Br⁻ 가정 · 금속성 여부는 띠틈 계산이 없어 [미확인]
- [m] 같은 카드 | NEB 장벽은 방향과 끝점 에너지를 같이 적는다 — 경로 1 의 0.42 eV 는 격자 사이 자리를 떠나는 장벽이라고만 적혀 있고, 그림으로는 가장 낮은 골에서 되돌아가는 고개다 (앞 방향 ≈0.33 eV) · 흐름 밖: 장벽 보고 방식 | p.7 · Fig. 6b · 카드 §4-5 | [인쇄] · [판독] | 그림 판독 · 끝점 자리 [미확인]

## n — 논문 에이전트 후보

- [n] Aghoghovbia, O.; Rurali, R.; Al-Fahdi, M.; Hu, M. Chem. Mater. 2026, 38 (4), 1689−1705 | 1,304 물질의 포논 무름 ↔ Li 확산 관계 · 이 깔때기의 바탕 (m) | 참고 16 · 카드 §13 | 카드 없음
- [n] Muy, S.; Voss, J.; Schlem, R.; Koerver, R.; Sedlmaier, S. J.; Maglia, F.; Lamp, P.; Zeier, W. G.; Shao-Horn, Y. iScience 2019, 16, 270−282 | 격자 동역학 지표 고속 탐색 원전 (m) | 참고 11 · 카드 §13 | 카드 없음
- [n] Wang, J. J.; Gao, H.; Han, Y.; Ding, C.; Pan, S. N.; Wang, Y.; Jia, Q. H.; Wang, H. T.; Xing, D. Y.; Sun, J. Natl. Sci. Rev. 2023, 10 (7), nwad128 | MAGUS 원 논문 (m) | 참고 26 · 카드 §13 | 카드 없음

## 카드 문제

- 원문 안의 어긋남 (카드 §10-⑪): 1,080 ↔ ≈1,082 (Fig. 1) · 'Li2Y9Br9' 오기 (p.6) · Li10Cu21Br 힘 자료 74,400 점 = 124 원자가 식 단위 32 원자의 정수배 아님 [카드 산술] · '허수 진동수 없음' (p.6) ↔ −0.1 THz 허용 (p.3) · ref 35 = ref 46.
- 다른 카드와 어긋난 곳: 없음 (대조한 것 = kahle2020 · thakur2026 · sendek2017 · park2024 · he2018 의 해당 줄).
