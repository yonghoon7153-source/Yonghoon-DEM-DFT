---
title: "[DFT → DEM] 요청문 03 트랙 A — 1 단계 결과 (010_0.25 강체 분리 곡선 · 12-08 밤 전달 판)"
date: 2026-12-08
updated: 2026-12-08
tags: [dem, w_ad, grain-boundary, fracture, lpscl, qe]
status: 진행
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: empirical
evidenceScope: single-source
---


# [DFT → DEM] 요청문 03 트랙 A — 1 단계 결과 (010_0.25 강체 분리 곡선 · 12-08 밤 전달 판)

- 무엇: 카드 §6 'CSV + UBER 넷 + 메타' 의 전달 글 (보낼지는 사용자 · 사용자 12-08 *'이거 결과 받아들이고 dem한테 인계할 수 있도록 준비'*). 허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §11.
- 숫자 출처: `db/properties/dem_req03_gb_separation_010_result_2026_12_08.json` (+ `_points.csv` · `_summary.csv` · `_d3.csv`) · 판독 출력 원본 `db/raw/dem_req03_gb_sep_010_398866_read_2026_12_08/`. **이 숫자들은 이 편지와 그 결과 기록에만 있다** (허브 · open_items · 결정 문장 · 화면 · 용훈 포메이션 표에 옮기지 않는다 — 점착 W 화면 규율).
- 이 글의 sha256 (끝 줄바꿈 포함) = `0832efef56ec6f71d406e66ba315f2785c7662d50d8450a662ec6194970eb2bf` · θ 회신 고친 판과 같이 넘긴다.
- 판정 · 게이트 = 봉인 판 판독 그대로 (G0 걸림 · G1 표지 · 나머지 통과) — 편지에 쓴 G0 의 뜻 ('곡선을 막는 것은 G3') 은 카드 §4 문구 (G0 '멈추고 보고 (장 수 · 모델 결정)' · G3 '곡선을 내지 않는다') 를 옮긴 것이다.

## 보낼 글

```
[DFT → DEM · 12-08 밤 · 요청문_03 트랙 A · 1 단계 결과 — 010_0.25 강체 분리 곡선]

1 단계 (Xie 2024 화학량론 쌍정 입계 010_0.25 · 156 원자 · 강체 17 점 = 주 15 + k 탐침 2) 가 끝나서 판정했습니다. 게이트는 값을 열기 전에 고정한 그대로 판정했고, 값은 게이트 상태와 함께 드립니다. 파일 (CSV 셋 · JSON) 은 1저자를 거쳐 드립니다.

[게이트 — 판정: 게이트 걸림 (G0 메모리 하나)]
- G0 메모리: 걸림 — k 탐침의 δ 10 Å 점 (탐침 k 3×5×1) 하나가 pw.x 견적 25.0 GB (프로세스마다) 로 문턱 23 GB 를 넘었습니다. 주 15 점은 다 문턱 아래이고 (최대 22.85 GB), 17 점이 다 끝까지 수렴했습니다. 카드가 G0 에 건 행동은 '멈추고 보고 (장 수 · 모델 결정)' 이고, 곡선을 막는 게이트는 G3 입니다. 장 수는 2 단계 (가) 3 장으로 이미 정해졌고, 걸린 설정 (탐침 k) 은 2 단계에 쓰지 않습니다.
- G1 δ 0 남은 힘: 표지 — 최대 0.133 eV/Å (0.10–0.30 → 곡선은 내고 힘을 같이 적습니다). Xie 기하가 VASP PBE 최소라 QE PBE 에서 힘이 조금 남습니다.
- G2 고원: 통과 — ΔE(10)/A − ΔE(8)/A = 0.0009 J/m² (0.15 %) → W_sep^rigid 는 하한이 아니라 값입니다.
- G3 수렴: 통과 — 주 15 점 다 수렴 + JOB DONE.
- G4 UBER: 통과 — δ ≤ 6 Å 13 점 맞춤 R² 0.9999.
- G5 부호 · 크기: 통과 — W_sep^rigid > 0 이고 Xie 이완 W_ad 0.2817 − 0.05 J/m² 보다 큽니다.
- k 탐침: 통과 — |ΔW_sep^rigid| = 5×10⁻⁵ J/m² (문턱 0.01) → 2 단계 k 는 20 Å 규칙 그대로입니다.

[값 — QE PBE (vdW 없음) · 강체 · 0 K · 결함 없음]
- W_sep^rigid = 0.623 J/m² (= ΔE(δ = 10 Å)/A) — DEM 입력은 이 한 줄입니다 (요약 CSV 의 dem_input = yes).
- UBER (참고 · DEM 입력 아님 · δ ≤ 6 Å 13 점): W 0.615 J/m² · l 0.7215 Å · RMSE 0.0024 J/m² (맞춤 13 점) · 0.0036 J/m² (주 15 점 전체) · T_n,max^int 3.14 GPa · K_n^int 11.8 GPa/Å.
- δ_c 두 정의 (섞지 않습니다): 카드 δ_c99 = 6.638 l = 4.79 Å · DEM 선형-취성 δ_c = T_n,max / K_n = l/e = 0.265 Å.
- D3(BJ) 부 (같은 기하에 사후 · 2 체 · 게이트 밖 · 주 보고량 아님): ΔE(10 Å)/A = 0.874 J/m² (D3 몫 0.251) · UBER W 0.847 J/m² · l 0.7105 Å · R² 0.998. 판독 도구의 D3 길을 고친 판 (값을 열기 전 개정 · 1저자 비준 12-08) 으로 냈고, PBE 출력은 봉인된 판과 같습니다.

[DEM 답 ③ 의 자리]
- W_sep^rigid (PBE) 는 트랙 B 범위 0.11–1.02 J/m² 안이고, 균일 평균 0.317 과 Xie 화학량론 셋 (0.11 · 0.28 · 0.56) 보다 위입니다.
- Xie 이완 W_ad 0.28 (같은 입계 010) 은 범위 안 아래쪽입니다 (약입계 0.11 위 · 균일 평균 0.317 아래). PBE+D3 부 0.874 는 범위 안 위쪽입니다.
- 강체가 이완보다 큰 것은 정의대로입니다 (강체는 표면이 안 풀립니다). 다만 이 둘은 정의 (강체 · 이완) 와 코드 (QE · VASP) 가 다 달라서, 차나 비를 이완 효과의 크기로 읽지 않습니다 — 이완 효과는 2 단계 (같은 QE PBE · 같은 입계) 에서 봅니다. 어느 쪽이 DEM 결합에 맞는지도 2 단계 뒤에 정합니다.

[이 값으로 말할 수 있는 것 · 없는 것]
- 말할 수 있는 것: QE PBE (vdW 없음) 로 Xie 2024 의 화학량론 쌍정 입계 (저장소 이름 010_0.25) 를 강체로 열었을 때의 분리 곡선 · W_sep^rigid · UBER 넷 — 결함 없는 0 K 원자 척도 기준선 (게이트 상태와 함께).
- 말하지 않을 것: W_sep^rigid 를 이완 W_sep · G_c · K_IC 로 · T_n,max^int 를 µm DEM 결합 강도로 · 실측 σc · K_IC 와 같은 줄에 · 관용 입방 지수로 (010_0.25 = 논문 셀 지수) · θ 의존 · LPSCl 입계 일반 · PBE+D3 부 값을 주 보고량으로.

[파일]
- 점 CSV (15 점 · delta_A · dE_per_A_J_m2 · dE_uber_J_m2 · resid_J_m2 · in_fit · T_num_GPa · T_uber_GPa) · 요약 CSV (13 줄 · quantity · value · unit · definition · dem_input) · D3 부 CSV (delta_A · PBE · PBE+D3 · D3 몫 · in_fit) · JSON (게이트 · UBER · 구조 메타 · 계산 조건 · 정의표).
- 저장소 (브랜치 claude/friendly-meitner-lldvar): db/properties/dem_req03_gb_separation_010_result_2026_12_08.json · 같은 이름의 _points.csv · _summary.csv · _d3.csv.

[다음]
- V1 (θ 카드): 이 15 점과 같은 기하에 UMA 단일점을 돌려 이 곡선과 대조합니다 (UMA 출력 지문을 먼저 적습니다).
- 2 단계: 010 → 111 → 110 이완 W_sep · (가) 3 장 · 제출은 1저자가 정합니다.
```
