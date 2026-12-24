---
title: mode-observability
description: "관측을 늘리면(PVS·SEV) 정말 LLI 와 LAM_PE 가 갈리는가 — Jacobian 식별 가능성 + ML 라벨 degeneracy 전파를 묻는 satellite"
created: 2026-09-03
updated: 2026-12-24
type: entity
tags: [project, satellite, battery, degradation, research]
sources: [raw/papers/2026-09-02-siwon-kim-degradation-mode-ml-seminar.md, raw/papers/sun2025_dl-eis-degradation-mode-diagnostics.md, raw/papers/oney2025_dead-slow-overworked-graphite-operando-microxrd.md, raw/papers/asheruddin2025_phantom-lam-lli-ir-hysteresis-dma.md]
confidence: medium
explored: false
verificationStatus: verified
verifiedAt: 2026-12-24
verifiedBy: agent
claimType: prescriptive
evidenceScope: single-source
---

# mode-observability

## 개요

[[degradation-degeneracy]] 의 후속 질문 — "full-cell OCV **하나**로 안 갈리면,
**관측을 늘리면** 갈리는가" — 를 다루는 두 번째 satellite. 2026-09-02 BML
세미나가 제안한 [[pvs-sev-degradation-mode-features]] 가 그 "늘린 관측" 의
구체적 후보이고, 판별 설계는 [[pvs-sev-lli-lampe-separability]] 카드의 4단계를
따른다.

## 핵심 사실

- 위치: repo root `mode-observability/` (작업 브랜치는 루트 `CLAUDE.md`
  하드룰 1 참조 — 이름은 옮겨 적지 않는다).
- Phase 1 PVS Jacobian → Phase 2 SEV P2D 시뮬레이션 → Phase 3 ML 라벨
  degeneracy 전파. 2026-09-03 개설 — Phase 1 은 실측이 있고 (1 · 1b–1n), Phase 2 · 3 은
  **미착수** (상태표 `mode-observability/README.md`).
- degradation-degeneracy 의 코드를 **읽기 전용으로 재사용**한다 — RUN_SCOPE
  (`src/ tools/ configs/ scripts/ run.sh requirements*.txt`)를 수정하지 않는
  것이 이 프로젝트의 하드 룰 1 (게이트 code identity 보호).
- Phase 1·2 는 본 실행 없이(국소 Jacobian) 판정하도록 설계했다.

## 이 위키와의 관계

- [[pvs-sev-lli-lampe-separability]] 의 `feedsInto` 대상 — 그 카드의 Evidence
  는 이 프로젝트의 실행 결과로 채워진다.
- [[22p-physics-or-degeneracy]] 의 "어떤 측정에서 분해가 의미를 갖는가" 축에
  답을 공급한다.
- 결과 수치의 정본은 이 satellite 의 artifact + docs — 위키에는 복사하지
  않는다 ([[provenance-fail-closed-verification]] 원칙).
- (2026-10-02) **Phase 3 의 실셀 견본** — Sun (Xiong) 2025 (`raw/papers/sun2025_dl-eis-degradation-mode-diagnostics.md`):
  반쪽전지 창 5-매개 맞춤의 **적합 라벨** + P2D 임피던스 1,000 개 **사전학습** + 실험 자료 재학습의 EIS → 모드 DNN.
  라벨 식별성 0 · 주의 결과는 LLI ↔ LAM_PE 의 부호 반전(r = −0.962) · 두 LAM 같은 대역. 값싼 실험 3 건(digest §17.4 —
  라벨 맞춤 식별성 · 라벨 상속 · 상관을 깬 EIS 시험)을 제안만 했다; README Phases 표 반영은 위키 밖(satellite 문서)
  일이다. 개념 쪽 정리는 [[piml-physics-injection-points]] (⑤ + ⑥).
- (2026-10-02) **Phase 1m 의 실셀 입력** — Oney 2025 (`raw/papers/oney2025_dead-slow-overworked-graphite-operando-microxrd.md`
  §(c), 2026-10-02 논문 세미나 2번째 논문): 노화 흑연의 operando µXRD 가 멈춘(비활성) 흑연의 **상 조성**을 재
  `n₁` 계수의 실셀 점유율 z_eff ≈0.17–0.25(`[재현·가정]`)를 준다 — `mode-observability/docs/PHASE1M_NOTES.md` "다음" 둘째 항(중간 점유율에서
  열화하는 실셀)의 전제에 대한 숫자이지 시험은 아니다. 같은 편의 율속 의존 비활성(+10 %p)은 [[thermo-kinetic-loss-partition]]
  함정 6. README Phases 표 반영은 위키 밖 일이다. 정리는 [[birkl-ocv-degradation-diagnostic]] 2026-10-02 절.
- (2026-10-06) **'관측을 늘린다' 의 한 후보 — 두 가지 (충전 · 방전)** — Asheruddin N 2025 (`raw/papers/asheruddin2025_phantom-lam-lli-ir-hysteresis-dma.md`,
  사전인쇄): 같은 전극 상태의 관측 둘이지만 가지별 기준 곡선 (이력 모형) 이 있을 때만 정보가 늘고 `[해석]`, 없으면 한 가지가 '유령' 모드를 만든다
  (같은 창에서 LAM_PE +3.42 · LLI +5.36 · Si-LAM 차 14.38 pp). 그 편은 동시 적합을 하지 않고 정량에는 방전 가지만 쓴다 (충전은 정성 교차검사). 우리 truth 에는 Si 의
  두 가지가 이미 있다 (current sigmoid) — Phase 설계에 넣을지는 위키 밖 결정. 정리는 [[pocv-nonequilibrium-mode-bias]].
