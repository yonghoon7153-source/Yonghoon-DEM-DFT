# 수영 2D (`K10 g24` · `K02 unload`) 판단 자료 및 AGY 선택지·권고

- **출처 런**: `suyoung_planA_step2c_g20_and_k02g16_20261203` (`19/19` Step A-2C 팔 + `_crosscheck_K02_F00_100` = 총 `20` 폴더, 모두 `DEVELOPMENT_DATA_ONLY`, `do_unload=False`, `crosscheck_ok=True`)
- **로컬 원본 아카이브 SHA-256 (본 ZIP에는 대용량 `trace.csv` 제외, 요약·영수증·메타 JSON 전량 동봉)**:
  - `stepA2c_results.tar.gz` (`56,370,746` B): `c816dfb52f7b5b52461e635eba849e8867b8444436852aa1ba17c2c1de0b5516`
  - `stepA2c_bundle.tar.gz` (`123,670` B): `47981b45a47c50d4217c2b726d5e55587a97691873e1624e1a9c2e939cf922e8`

## 1. `stepA2c_offline_analysis.json` 밖에 사용한 원자료
1. **배치 요약 JSON 3종** (`summaries/`):
   - `stepA2c_summary.json` (`155,927` B): 전체 19팔 통합 실행 요약 (`wall_s`, `n_file_complete=19`, `n_target_reached=19`, 환경 및 팔별 리드아웃)
   - `stepA2c_k02_g16_summary.json` (`96,170` B): `K02 g16` 10팔 요약
   - `stepA2c_k10_g20_summary.json` (`87,708` B): `K10 g20` 9팔 요약
2. **개별 팔 실행 영수증 및 결과 JSON** (`arm_receipts/`, 총 `20`개 팔 폴더):
   - 각 팔 `arm_meta.json` (`spec_sha256`, `u4_status="NOT_MEASURED_LOAD_ONLY"`, `springback_status="NOT_MEASURED_LOAD_ONLY"`, `trace_sha256`, `result_sha256`, `receipt_sha256`, `max_rss_mb`)
   - 각 팔 `receipt.json` (`rows`, `trace_sha256`, `result_sha256`)
   - 각 팔 `result.json` (최종 `h_u`, `kappa_actual`, `elapsed_s`, 하중·압력·접촉 리드아웃)
3. **별도 그림**: 없음 (Step A-2C 2D 판단에는 별도 플롯을 만들지 않았으며, 위 JSON 수치와 `stepA2c_offline_analysis.json`만 사용했습니다.)

## 2. AGY 선택지와 권고 (2026-12-05 08:20 KST 정리 원안 기준)

### 판단 항목 ① · `K10` 정식 `g24` 격자 (9팔 · 예상 CPU ~35–50시간)
- **근거 (`stepA2c_offline_analysis.json` + `summaries/stepA2c_k10_g20_summary.json`)**:
  - `g12 → g16 → g20` 9계열 중 `s303` 3계열만 점근 수렴(`p > 0.5`)했고, `s101` · `s202` 6계열은 `g16 → g20`에서도 `Φ_d`가 `+0.0066 ~ +0.0143`씩 계속 증가(`N/A_ORDER_LE_0P5`)했습니다.
  - 사전등록서 §1도 정식 `12/16/24` 사다리 종결이 필요할 때만 `g24`를 별도 승인하도록 규정합니다.
- **선택지**:
  - **안 A (AGY 권고 — 2D 종결 · 3D 직행)**: 물리 서열(`F0.0 > F0.5 > S` 3/3)과 단일속도장 과저항(`P(S)/P(F0.5) > 1`, 18/18)은 이미 확고하며 본선이 3D MPM (`Wave 1C → Wave 2`)로 넘어갔으므로, 2D `g24`에 ~2일 CPU를 쓰지 않고 2D 개발 스크리닝을 여기서 마감.
  - **안 B (`g24` 9팔 추가 실행)**: 2D 논문/보고서 수준에서 `12/16/24` 격자 수렴 사다리를 정식 종결해야 한다면 별도 승인 후 9팔 실행.

### 판단 항목 ② · `K02` 제하(`UNLOAD` · `U4` 스프링백) 및 `μ = 0.0` `INTERMEDIATE` 보강 (예상 ~2–3시간)
- **근거 (`stepA2c_offline_analysis.json` + `summaries/stepA2c_k02_g16_summary.json` + `arm_receipts/K02_*/arm_meta.json`)**:
  - 19팔 전부 `do_unload=False`(가압 전용)여서 `u4_status` · `h_sep_status` · `springback_status`가 모두 `NOT_MEASURED_LOAD_ONLY`.
  - `K02`는 `g12/g16` 2격자이며 `μ = 0.0` (`native25`)에서 `mean ΔΦ_m = +0.01032`로 `INTERMEDIATE` 경계에 위치(`μ = 0.5`는 `A_SUFFICIENT`, 단 포락선 `0.01040` 경계).
- **선택지**:
  - **안 A (AGY 권고 — load-only 종결 · 제하는 3D Wave 1C에서 평가)**: 2D에서 정식 `A/F` 등급 확정이 불필요하다면 현 상태로 마감하고 제하·스프링백은 3D Wave 1C에서 평가.
  - **안 B (`K02 g16` `do_unload=True` 보강 실행)**: 2D 단계에서 공식 `A/F` 등급과 `U4` 스프링백 판정이 반드시 필요하다면 ~2–3시간 보강 실행.
