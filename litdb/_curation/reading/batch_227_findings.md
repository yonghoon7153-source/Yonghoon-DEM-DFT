# batch 227 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · 후보 표 N-188)

대상: `liu2026_beyond_adam_optimizer_finetuning_mace_lbfgs_refinement` · N-188 (1저자 12-18 업로드 A5 · 정식본으로 카드 · 프리프린트 차이 · GitHub Optimizers 참고 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청) · 정식본 본문 16 쪽 + SI 5 쪽 · 프리프린트 29 쪽 대조
서지: Xiaoqing Liu, Yangshuai Wang, Teng Zhao, *Beyond Adam: disentangling optimizer effects in the fine-tuning of atomistic foundation models*, *AI Sci.* 2, 015004 (2026) · DOI 10.1088/3050-287X/ae5078

MLIP 미세조정 옵티마이저 벤치마크 (ML 방법) 다 — DEM · MPM · FEM 역학 계산 0 · 압력 0 · 실험 0.  쪽 = 인쇄 쪽 (PDF 쪽 = 인쇄 + 1 · 표지 한 쪽).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음 (Mo 탄성 상수 · GSFE 는 원자 결정 물성 · MLIP 상대 오차로만 · 카드 §3-5)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 점접촉 법칙이 큰 변형에서 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉 · 다물체 · 해상도

이 배치에 없음

## g — 2D → 3D

이 배치에 없음

## h — DEM 에서 FE · MPM 으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 카드가 스스로 적은 한계 (가압 · 탈압과 닿는 것)

이 배치에 없음 (한계는 전부 MLIP 학습 쪽 · 카드 §10)

## k — DEM 의 한계

말 없음 (DEM 을 쓰지 않음)

## l — 소성변형이 왜 어려운가

말 없음

## m — 받아들일 통찰

- [m] liu2026_beyond_adam_optimizer_finetuning_mace_lbfgs_refinement (Liu · Wang · Zhao 2026 AI Sci.) | 옵티마이저는 기본값이 아니라 설계 변수 — 같은 데이터 · 같은 모델에서 3BPA 300 K 힘 RMSE 8.1 (AdamW) – 27.9 (SGD) meV/Å · 그러나 순위는 아키텍처마다 바뀐다 (NequIP: ScheduleFree 31.20 대 Adam 9.40) → 우리 MLIP 미세조정 파일럿은 옵티마이저 × 씨앗 3 × 학습률 3 으로 UMA 에서 직접 잰다 | 카드 §3-1 · §7-1 · 표 1 · SI 표 C2 | 인쇄 · 카드 산술 | 흐름 밖: MLIP 미세조정 계획
- [m] 같은 카드 | RMSE 가 낮아도 MD 가 터진다 — 그래핀–물 Adam+L-BFGS 힘 10.2 meV/Å (ScheduleFree 기본 11.5 보다 낮음) 인데 NVT 순간 온도 ≈ 1600 K 튐 → MLIP-MD 점검에 'NVT 온도 띠 이탈' 한 줄 | 카드 §3-3 · §3-5 · 표 3 · 그림 5a | 인쇄 · 판독 · 궤적 하나 | 흐름 밖: MLIP-MD 점검 규약
- [m] 같은 카드 | L-BFGS 다듬기는 곡률 쌍이 유효하도록 고정 데이터에서만 · 검증 힘 RMSE 로 조기 종료 · 최선 체크포인트 반환 (능동 학습 루프 중에는 쓰지 않음) | 카드 §5-1 · p.6 · SI 알고리즘 1 | 인쇄 | 흐름 밖: MLIP 미세조정 끝단

## n — 논문 에이전트 후보

- [n] Defazio A, Yang X, Mehta H, Mishchenko K, Khaled A and Cutkosky A 2024 The road less scheduled, Advances in Neural Information Processing Systems vol 37 pp 9974–10007 | m (ScheduleFree 실제 갱신식 — 이 논문 식 (11) · 부록 A 의 '전역 배율 s_t' 설명 대조 · 카드 §10-12) | litdb 확인: papers/ 에 defazio · 'road less scheduled' 없음
- [n] Batatia I, Lin C, Hart J, Kasoar E, Elena A M, Norwood S W, Wolf T and Csanyi G 2025 Cross learning between electronic structure theories for unifying molecular, surface, and inorganic crystal foundation force fields (arXiv:2510.25380) | m (multi-head replay 원전 — 이 논문 모든 실험의 미세조정 틀 · 카드 §4) | litdb 확인: papers/ 에 batatia · 2510.25380 없음
- [n] Deng B, Choi Y, Zhong P, Riebesell J, Anand S, Zhuohan Li, Jun K, Persson K A and Ceder G 2025 Systematic softening in universal machine learning interatomic potentials, npj Comput. Mater. 11 1–9 | m (파운데이션 MLIP 연화 원전 — 미세조정이 되돌리는 대상 · GSFE 과대 판독과 대조 · 카드 §14) | litdb 확인: papers/ 에 'Systematic softening' 없음

## 카드 문제

- 이 카드 안: Fig. 3(b) 레이더의 색 ↔ 옵티마이저 대응은 그림 3(d) 범례로 짐작 (레이더에 범례 없음) — §10-8 의 'ν 는 ScheduleFree 가 가장 나쁨' 은 이 짐작에 기댐 (카드에 적어 둠).
- 이웃 카드: `liu2026_finetuning_umlip_tutorial` 의 MACE CLI 기본값 (L170–223) 을 이 카드 §10-15 가 옮겨 씀 — 그 카드의 MACE v0.3.17 실측 기준이고 이 논문이 쓴 MACE 판과 같은지 [미확인].
