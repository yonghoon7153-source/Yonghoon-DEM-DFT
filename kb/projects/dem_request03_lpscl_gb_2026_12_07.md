---
title: DEM 요청문 03 — Li₆PS₅Cl 1 µm 입계 물성 (W_sep(θ) · 분리 곡선 · 기준 물성 정합)
date: 2026-12-07
updated: 2026-12-07
tags: [dem, w_ad, grain-boundary, fracture, lpscl, litdb]
status: 진행
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: empirical
evidenceScope: single-source
---

# DEM 요청문 03 — Li₆PS₅Cl 1 µm 입계 물성

트랙 = W_ad (DEM-DFT) · DEM (1저자 = 사용자). 회신 시점 = 사용자 12-07 *"우리 논문 14개 다 되면 그것들 참고해서 회신"* + *"우리 기존 litdb에 있는 내용들이랑"* —
litdb 취성 파괴 묶음 14 편 (`litdb/_curation/batch_fracture/` · lab Claude API · 12-07 16:2x 시작) 반입 뒤에 (1)–(3) 을 한 번에 회신한다.

## 1. 요청 (DEM → DFT · 12-07 · 요지)

- DEM 트랙 B 54 런 예비: 문헌 W_sep 범위 0.11–1.02 J/m² (Xie 2024) · E 22.06 GPa · ν 0.356 (민감도 27.4 GPa) 를 선형-취성 결합으로 1 µm 다결정 펠릿 (기공률 11.5–11.7 %) 에 매핑 ·
  약입계 (0.11 J/m²) 혼입 시 균일 평균 (0.317 J/m²) 대비 최대 응력 29–39 % 감소 · 무작위/균일 강도비 0.69–0.71 (체적 8 배 · 파라미터 9 개 민감도에서 불변).
- (1) LPSCl 입계의 저각 (θ < 15°) / 고각 방위차별 W_sep(θ) 나 입계 인장 분리 곡선 (T_n,max · K_n · 입계 탄성 연화) 문헌이 더 있나 (DEM 이 본 Xie 2024 화학량론 3 종은 모두 Σ1 (0°) · 분리 곡선 없음).
- (2) 문헌에 빈 곳이 있으면 DFT 세션이 고른 대표 입계 몇 종의 W_sep 과 T(δ) (또는 K_n · T_n,max) 를 DEM 결합 법칙 입력으로 받을 수 있나.
- (3) 기준 물성 (E 22.06 / 27.4 GPa · 벌크 벽개 W_f 0.43 J/m²) 과 DFT 원장 사이에 맞출 값.

## 2. DEM 의 출처 회신 (12-07 · 이 세션이 물은 두 가지)

- **E 27.4 GPa · ν 0.37** = Torii 2025 (litdb `torii2025_lpscl_mechanical_anisotropy_dft` · p.17883 표 · 카드 §3.1) — ordered 단결정 Li₆PS₅Cl · VASP PBE-D3 · relaxed-ion ·
  E 27.4 · B 34.7 · G 10.0 GPa · ν 0.37 · B/G 3.46 · A_Z 1.09. DEM 본선 기본값 E 22.06 · ν 0.356 = 우리 `comp1_v3` (QE USPP · PBE vdW 없음 · relaxed-ion · VRH) · 27.4 / 0.37 은 SENS_E27p4 민감도 팔에만.
- **W_f 0.43 J/m²** = Xie 2024 (Adv. Energy Mater. 14, 2304230 · Fig. 5 p.8 · SI Table S4 p.16) W_f = 2γ_min ·
  논문 표기 (111) = 비입방 정렬 셀 지수 · 공개 저장소 `caneparesearch/project_grainboundary` (commit `1497dd208fdd` · 구조 `111_0.45`) 좌표 판독으로 관용 입방 (F-43m) **{110}** (법선 오차 0.01° · dz_P 3.617 Å) ·
  완전 화학량론 슬랩 (Li₃PS₄)₁₂(Li₂S)₁₂(LiCl)₁₂ (156 원자 · 면적 143.698 Å² · 점유 1 · 음이온 완전 정렬 — 내부 Cl 4a · 자유 S 4c · 0.45 = 절단 shift) ·
  VASP 6.3.0 · PBE (vdW 없음) · ENMAX 520 eV · EDIFF 1e-5 · EDIFFG −0.01 · 슬랩 ISIF 2 · LDIPOL False · 진공 ≥ 15 Å · 원값 γ 0.013437365 eV/Å² = 0.21529 J/m² (Table S3 인쇄 0.22) → 2γ 0.43058.
  (DEM 비교 참고: Pustorino 2025 · 6 층 화학량론 입방 (110) 벽개 0.37 J/m² · (100) 결핍 + 과잉 쌍 평균 0.47 J/m².)

## 3. 이 세션이 미리 대조한 것 (12-07)

- E 22.06 GPa · ν 0.3559 = `db/properties/elastic.json` comp1_v3 (원장 `canonical` · 비교 묶음 `elastic-dft-relaxedion-comp1comp2-v1`) — DEM 값과 같다.
- 원장 modelc (LPSCl1.6) = 27.66 GPa · ν 0.303 (묶음 `…-modelc-standalone` · comp1 과 같은 설정이라는 근거가 원자료에 없음) — DEM 의 27.4 와는 **다른 출처** (DEM 확인).
- Torii 카드 §3.1 의 E 27.4 · B 34.7 · G 10.0 · ν 0.37 · PBE-D3 · relaxed-ion — 카드 원문과 같다 (같은 표의 선행 Deng 2016 SQS 는 E 22.1 · ν 0.37).
- 단위 환산 0.013437365 eV/Å² × 16.0218 = 0.21529 J/m² · 2γ = 0.43058 — DEM 산술과 같다.
- ⚠ 회신에서 짚을 것: 22.06 (QE USPP · vdW 없음) 와 27.4 (VASP PBE-D3) 는 코드 · vdW 가 다른 두 계산이라 민감도 팔로는 되지만 '조성' 이나 '정밀도' 차이로 읽지 않는다 ·
  W_f 0.43 은 문헌 소환값 (PBE vdW 없음 · {110} 화학량론 2γ_min) — 우리 원장의 γ (`adhesion.json`) 와 정의 · 방법이 달라 섞지 않는다 (값은 위치만) · Pustorino 0.20 단독 인용 금지 규칙.

## 4. 회신 전에 할 것

- [ ] 14 편 반입 (Xie 2024 digest 로 'Σ1 셋' · W_sep 0.11–1.02 범위 · K_IC 상 · 하한 가정 확인 · Borgsmiller 2022 응력–변위 적분 = T(δ) 정의 · Ning 2023 · Perera 학위논문 입계 강도 실측 · Lin 2025 · Mehdizadeh · Focassio MLIP 정확도)
- [ ] Xie 저장소 `caneparesearch/project_grainboundary` 를 이 세션이 직접 읽어 §2 판독 대조 (`litdb/_curation/batch_fracture/github_notes.md` 키 1 절)
- [ ] 기존 litdb: Pustorino 2025 · Torii 2025 · Sakuda 2013 · Sedlatschek 2026 (입계 미세 인장 강도) · 그 밖 입계 · 벽개 편
- [ ] (2) 는 새 계산 → 보고량 카드 (입계 고르기 · θ · T(δ) 정의 = 강체 분리 대 이완 · UMA 훑기 + DFT 기준점 · 비용 · 기계) 초안만 회신에 싣고 계산은 사용자 결정 뒤
