# batch_223 findings — kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl (N-184 · 듀엣 · 2026-12-21)

서지: Kim, Lee, Oh, Park, Hwang, Han, S. Kang, Y. Kang · *npj Comput. Mater.* 12, 26 (2026) · DOI 10.1038/s41524-025-01895-w (MLIP 방법론 · 입자 계산 아님).

## a — 순수 SE 압력별 기공 곡선
이 배치에 없음 (압력 · 기공 0).

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
이 배치에 없음.

## d — 단단한 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 다물체 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음.

## h — DEM → FE · MPM 넘김
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 (가압 · 탈압과 닿는 것)
- [j] kim2026_reewc… | 가압 · 탈압과 닿는 한계 없음. 방법 한계: 교환상관이 크게 다르면 reEWC 미세조정이 안 됨 (저자) · 확산은 800–1200 K · 100 ps · 5 반복만 · 시드 반복 없는 단일 학습 | 카드 §10 · 원문 p10 · p14 | 인쇄 | MLIP 방법 한계 — 우리 DEM/MPM 계획과 무관

## k — DEM 의 한계
- [k] kim2026_reewc… (Kim et al. 2026 npj Comput. Mater.) | 말 없음 (DEM 을 쓰지 않음) | — | — | —

## l — 소성변형이 왜 어려운가
- [l] kim2026_reewc… | 말 없음 | — | — | —

## m — 받아들일 통찰
- [m] kim2026_reewc… | 우리 MLIP committee 의 SevenNet-0 는 argyrodite 에서 연화 쪽 계통 편향 (E · F 척도 ≈ 0.88 · 800–1200 K D +24 %) → committee 산포를 UQ σ 로 읽기 전에 계통 연화 항을 분리 | 흐름 밖: MLIP committee 해석 | 카드 §7a · 원문 Fig. 4 [판독] · Fig. 6a (인쇄 라벨)
- [m] kim2026_reewc… | MLIP-MD 궤적에서 2 ps 간격으로 뽑은 구조를 DFT 단일점으로 재평가하면 'MLIP 가 DFT 가 싫어하는 구조로 가나' 를 직접 본다 (Li₃N 짧은 Li–Li 를 잡음) | 흐름 밖: MLIP-MD 검증 규약 | 카드 §3c · 원문 Fig. 9c
- [m] kim2026_reewc… | 연화 척도 (산점 평균 기울기) 하나로 판정하지 않는다 — 평균 0.95 인데 큰 힘 꼬리가 DFT 보다 큰 경화 사례 · 평균 맞춤 ≠ 꼬리 맞춤 (DEM 접촉력 분포 대조에도 같은 함정) | 흐름 밖: 검증 지표 설계 | 카드 §10 · 원문 Fig. 8e
- [m] kim2026_reewc… | 미세조정을 도입하면 보존 시험 셋 (사전학습 표본 손실 · 다른 화학 시험셋 · MD 안정 3 종) 을 결과 전에 고정 · 표적 손실만 보면 망각과 비물리 MD 를 놓침 | 흐름 밖: UMA 미세조정 설계 | 카드 §13 · 원문 Fig. 2a · Fig. 9 · Table 1

## n — 논문 에이전트 후보
- [n] Deng, B. et al. Systematic softening in universal machine learning interatomic potentials. npj Comput. Mater. 11, 1–9 (2025) | m · 우리 committee 연화 해석의 원전 (카드 §2 · §18 ref 31) | litdb 확인: papers/ 에 deng2025 · 'Systematic softening' 제목 카드 없음 (wang2026 · chang2026 등 2 차 언급만)
- [n] Lee, J. et al. Disorder-dependent Li diffusion in Li6PS5Cl investigated by machine-learning potential. ACS Appl. Mater. Interfaces 16, 46442–46453 (2024) | m · 같은 그룹 LPSCl 무질서 MLIP 확산 · 우리 committee 기준선 파일이 'lee2024' 로 가리키는 논문인지 확인 필요 (카드 §18 ref 13) | litdb 확인: lee2024_* 카드 셋은 다른 논문 (MTP 다성분 · DEM-FEM · 건식 전단)
- [n] Kirkpatrick, J. et al. Overcoming catastrophic forgetting in neural networks. Proc. Natl. Acad. Sci. USA 114, 3521–3526 (2017) | m · EWC 원전 (카드 §18 ref 37) | litdb 확인: kirkpatrick 카드 없음
- [n] Kim, J. et al. Data-efficient multifidelity training for high-fidelity machine learning interatomic potentials. J. Am. Chem. Soc. 147, 1042–1054 (2025) | m · 교환상관이 다른 라벨로 미세조정할 때 저자가 권한 경로 (SevenNet-MF) (카드 §18 ref 71) | litdb 확인: 없음
- [n] Ju, S. et al. Application of pretrained universal machine-learning interatomic potential for physicochemical simulation of liquid electrolytes in Li-ion batteries. Digit. Discov. 4, 1544–1559 (2025) | m · 미세조정 망각 선례 (DMC) · 순차 · 다표적 DMC 자료 원전 (카드 §18 ref 30) | litdb 확인: 없음

## 카드 문제
- wang2026_umlff_review_softening_forgetting_longrange §3c '그 밖' 줄 — "naive 는 … 탄성상수 · 포논 예측을 바꿨다" 가 Kim 2026 항목 안에 있으나 원문 (Kim 2026) 에 탄성상수 · 포논 계산 없음 (리뷰 자체 서술일 수 있음 · 귀속 확인 필요).
- wang2026 카드 L481 ⑫ "한 아키텍처 · SevenNet-0 에서만 시험" — 원문은 MACE 꼴 (SevenNet 틀 안 재구현) 에도 적용 (Fig. 11 · SI Note 5) → 일부 틀림.
- wang2026 카드 L104 · L432 'Kim Zenodo 999 배치' — 원문은 1000 구조 · 출처 미확인.
- 그 밖의 2 차 인용 값 (D MPE/MAPE · 자료 크기 · Fig. 2 판독) 은 원문과 같음.
