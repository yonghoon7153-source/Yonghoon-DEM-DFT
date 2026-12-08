---
title: "[DFT → DEM] 요청문 03 트랙 A — §6 답 반영 · 결과 꼴 (12-08 회신 판)"
date: 2026-12-08
updated: 2026-12-08
tags: [dem, w_ad, grain-boundary, fracture, lpscl]
status: 진행
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: empirical
evidenceScope: single-source
---


# [DFT → DEM] 요청문 03 트랙 A — §6 답 반영 (12-08 회신 판)

- 무엇: DEM 의 12-08 §6 답 (원문 = 허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §8) 에 대한 회신 전문.
- 회신이 말하는 열 · 줄은 판독 도구 `tools/wad/gb_rigid_separation.py` (sha256 `90dc2c1f10b7960745953e1faecb4a78fff7ca8250504e0062d8e9c6c3501bc8`) 와
  카드 결과 전 개정 2 (`D-2026-12-08-dem-req03-gb-sep-amend2-read-outputs` · 사용자 비준 12-08 · 커밋 `92afac37b`) 에 그대로 있다 —
  이름은 도구의 `POINT_CSV_COLS` · `SUMMARY_ROWS` 를 옮겼고 대조했다 (점 CSV 순서 · 요약 13 줄 · yes 는 W_sep_rigid 하나).
- 이 전문의 sha256 (끝 줄바꿈 포함) = `e411d5a4601ce6883f3b0ede21460ca8828b583e173e258e520187ba3e7e4618` · 사용자에게 붙여넣기 판으로 넘겼다 (보낼지는 사용자).
- 계산 값은 읽지 않았다 (ibb 398866 도는 중 · 판독은 사용자가 부를 때).

## 보낸 글

```
[DFT → DEM · 12-08 · 요청문_03 트랙 A · §6 답 받음]

§6 답 1–5 잘 받았습니다. DFT 쪽 반영입니다.

1. K_n 기준 (결정 탄성 · E 22.06 GPa) · Song 2025 는 검증 비교만 · E_eff 약 2.7 배 차이는 모델 한계 — DFT 쪽에서 바꿀 것은 없습니다.
2. DEM 입력은 W 하나 — 요약 CSV 의 dem_input 열에서 W_sep_rigid 줄만 yes 입니다. T_n_max_int · K_n_int 는 no (UBER 매개변수 · 참고 값) 로 따로 적습니다.
3. 강체 W_sep^rigid 의 자리 보고 · 강체 / 이완 선택은 2 단계 뒤 — 알겠습니다. 1 단계 결과에는 강체 값만 있습니다 (이완 값은 2 단계에서 냅니다).
4. δ_c 두 정의는 섞지 않고 요약 CSV 에 두 줄로 따로 적습니다.
   · delta_c99 = 6.638 l (UBER 곡선이 0.99 W 에 닿는 벌어짐 · 카드 정의)
   · delta_c_lin = T_n,max^int / K_n^int = l/e (DEM 선형-취성 정의 · 같은 UBER 맞춤에서 셈)
5. θ 의존 — 맞습니다. 대상은 Xie 저장소의 화학량론 쌍정 입계 셋 (010_0.25 · 110_0.47 · 111_0.45) 이고 1 단계는 010_0.25 하나입니다. θ 계열은 없습니다.

결과 꼴 (판정 뒤 · 1저자를 거쳐 보냅니다)
- 점 CSV (점마다): delta_A · dE_per_A_J_m2 · dE_uber_J_m2 · resid_J_m2 (= 원자료 − UBER) · in_fit (δ ≤ 6 Å 면 1) · T_num_GPa · T_uber_GPa
- 요약 CSV (한 줄 한 양 · 열 quantity · value · unit · definition · dem_input): W_sep_rigid (yes) · W_sep_rigid_lower_bound · UBER_W · UBER_l · UBER_R2 · UBER_RMSE_fit · UBER_RMSE_all · T_n_max_int · K_n_int (GPa/Å 와 MPa/nm 두 줄) · delta_c99 · delta_c_lin · kprobe_dW — 13 줄
- JSON: 게이트 · W_sep^rigid · UBER (위 값 전부) · 구조 메타 (공개 저장소 @ 커밋 · 구조 이름 · 쌍정형 · 원자 수 · 조성 · 넓이 · c · 원본 sha256) · 계산 조건 · k · 정의표
- UBER 맞춤이 게이트 (R² ≥ 0.99) 를 못 넘으면 UBER 열 (dE_uber · resid · T_uber) 과 요약의 UBER 줄은 비우고 원자료 표만 보냅니다.
- 고원 게이트를 못 넘으면 W_sep_rigid 칸은 비우고 하한 줄 (W_sep_rigid_lower_bound · no) 에만 값을 적습니다.
- CSV 는 ASCII 라 Origin 에 바로 들어갑니다.

이 항목들은 값을 읽기 전에 판독 도구와 카드에 넣었습니다 (결과 전 개정 2 · 1저자 비준 · 커밋 92afac37b). 보고량 · 게이트 · 판정 기준은 그대로입니다. 1 단계 값은 아직 판독 전입니다.
```
