---
title: "FG 처분표 (⚑ agy 정리 — 일요일 Claude 재검) — DEM 요청문 03 θ 개정 2·3 도구 (9679adb0f) · Codex NO-GO 재현 및 단계별 해제 계획"
date: 2026-12-11
updated: 2026-12-11
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, reconcile, codex]
letter: FG
track: wad
channel: claude
kind: reconcile
status: ⚑ agy 정리 — 일요일 Claude 재검 (Codex FG NO-GO 반례 3/3 + 소스 12/12 + 구조 CSV 바이트 일치 확인 · FE·FF·FG 병렬 수정 착수)
confidence: high
verificationStatus: unverified
explored: true
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/agy_FG_prompt_dem03_gb_theta_amend2_tools_2026_12_09.md`
회신 (Codex · 12-11 · 독립 · agy 반박 생략 · `9679adb0f`): `kb/reviews/codex_FG_reply_dem03_gb_theta_amend2_tools_2026_12_11.md`
증거: `kb/reviews/codex_FG_evidence_2026_12_11/` (`SHA256SUMS` 3/3 OK · `Codex_FG_9679adb0f.zip` sha256 `5e584a7b84aff42f…`)

> **⚑ agy 정리 — 일요일 Claude 재검.**
> - **독립 재현 (`~/wt_agy_1209` `9679adb0f` · `/tmp/venv_agy_theta` · θ 계산 0건)**:
>   - `checked_sha256` 12건 전부 일치 ✓ · `recount_summary.csv` ↔ 봉인 `counts_summary.csv` 바이트 일치 ✓.
>   - `fg_coupling.py` 3/3 (`over_limit_three_gpu_steps_accepted_as_four_gpu_pass=True`, `shared_R1_refuses_generated_mode=True`, `swapped_equal_nat_outputs_flip_V3b_verdict=True`) 100% 재현 ✓.
> - **핵심**: V1 단독 수집은 1단계 입력 17개 SHA 결속 + 단일 로드 체크포인트 SHA 고정만으로 먼저 열 수 있으며, 이번 병렬 수정에서 **V1 + sweep + V3b + 감시기 P0 전부를 한 번에 닫는다.**

## 1. FG §6 문항별 처분표

| 문항 | 판정 | 심각도 | 처분 (코드·문서 수정) |
|---|---|---|---|
| **Q1 · 면 간 비교 영점** (`gb_theta_uma.py:588`) | change | **P0** | `sigma_bar_rel_J_m2` 산출량을 **‘각 면 최저 대비 차이 (면 내 상대량)’** 로 한정해 코드 메타·수출표·카드에 명시 (면 간 입계 형성에너지 직접 비교 금지) |
| **Q2 · δ=0 & 이완 개방 조건** | OK | P1 | 현행 유지 · `(112)` · `(210)` 표기를 **‘이 규약에서 열 수 있는 대표 없음’** 으로 명시 |
| **Q3 · 틈 중심 이동 & 평행이동 불변성** (`gb_theta_uma.py:1104`) | change | **P0** | 평행이동 불변성 실패 시 해당 사본의 값·V3 인계를 보류하고, 결합(`ps_bonds_check`)·쌍극자(`dip_region`) 검사를 실제 넘기는 셀에서 강제 |
| **Q4 · 얇은/두꺼운 셀 V3 구조 검사** (`gb_theta_uma.py:629,1084,1270`) | change | **P0** | `pick_open` 과 최종 인계 모두 생산 입력에서 **`ok is True`** 강제(`None`/누락 거부), 두꺼운 셀 V3 실패 시 최종 승격 차단, 전부 탈락 vs 검사 미실시 상태 분리 |
| **Q5 · V3b 끝면 중복 제거** | OK | P1 | 현행 유지 (에너지 간격 중복 제거 규약 · 3 미만 판정 불가 · 구조 대칭 주장 금지) |
| **Q6 · 근접 범위·두께 승격·메타데이터** (`gb_theta_uma.py:1175,1204,1247`) | change | **P0** | 열린 셀 미수렴·두께 미판정 시 준비 완료/인계 차단 · 두꺼운 셀 승격 시 실제 주 셀에서 `c`·틈 중심 메타데이터 재계산 · 얇은 셀 근접 범위 표지 분리 |
| **Q7 · 등가성 거리·H_TIE** | change | P2 | `dev_min_A` 주석/설명을 다대일 최근접 거리 연속 이동 최적값 상한으로 정정 (`bijective` 보존 · 등가 게이트 미사용 유지) |
| **Q8 · 후보·V3b 재선별·출력 교환·R0/R1** (`gb_theta_uma.py:755,883,1337,1383,1483,1506`) | change | **P0** | 후보 preflight 에서 면·넓이·조성·알갱이 재구성·strict `bool` 타입 검증 · V3b 재선별을 적격 얇은 상태 전체에서 재계산 + 서로 다른 끝면·SID·태그 3개 강제 + 출력 셀/원자/입력 지문 대조 · R0 STEP별 GPU 수/결과/최댓값 대조 · `mode=v3b-scf` 의 R1 실패 처리를 명시적 ‘SCF 재시도 미지원·판정 불가’ 또는 전용 경로로 정리 |
| **Q9 · 재개 캐시 오염·V1 거부 보존·감시기** (`gb_theta_uma.py:842,898`, `run_gb_theta_uma_ibb.sbatch:48`, `watch_gb_theta_uma_ibb.sh:80,89`) | change | **P0** | 캐시 재사용 전 모델·체크포인트·드라이버·설정·개정 지문 대조 (불일치 거부) · 금지된 V1 `RUN_DIR` 거부 시 기존 완료 표지 삭제 금지 · `watch_gb_theta_uma_ibb.sh` 에서 JSON 파싱(들여쓰기 무관) + 현재 봉인 SHA 대조(불일치 ‘판정 미확인’) + 자유 형식 예외 문구 대신 허용 상태 코드만 출력 |
| **Q10 · V1 입력 17개 & 단일 체크포인트 SHA** (`gb_theta_uma.py:278,431,453`) | change | **P1 (V1 필수)** | V1 실행·판정에서 1단계 `manifest.json` + `SHA256SUMS` 로 17개 입력 지문 일치 강제 · 실제 로더가 연 단일 체크포인트 파일 SHA-256 1개만 고정 기록 (다중 목록 거부) |

## 2. 병렬 코드 수정 반영 및 재검증 (2026-12-11 · `0a61de4d2`)

- **수정 커밋**: `0a61de4d2` (`agy/evac-2026-12-09` · 5파일 수정 · `gb_rigid_separation.py` FF 수정본과 합동 교차 검증 통과 · 생산 UMA/DFT 제출 0건).
  - `tools/wad/gb_csl_bicrystal.py` (`2f385d53c4c1a21c…`)
  - `tools/wad/gb_theta_uma.py` (`9ccac479794b26be…`)
  - `tools/wad/run_gb_theta_uma_ibb.sbatch` (`ce733b7449842ec2…`)
  - `tools/wad/test_run_gb_theta_uma_ibb.sh` (`484d3e828b1a7317…`)
  - `tools/wad/watch_gb_theta_uma_ibb.sh` (`45122acf084a0ec7…`)
- **교차 자가시험 · 변이 · CSV 불변성 · Codex 결합 반례 재실행 (`~/wt_agy_1209` · FF `c3e6c5e41` 합동)**:
  - `gb_csl_bicrystal.py --selftest`: **140/140** (기존 138/138) · `--mutants`: **39/39 빨강**.
  - `gb_theta_uma.py --selftest` (FF 수정본 `gb_rigid_separation.py` 동시 탑재): **232/232** (양성 90 · 음성 142 · 기존 187/187) · `--mutants`: **119/119 빨강**.
  - `test_run_gb_theta_uma_ibb.sh`: **102/102** (기존 93/93) · `--mutants`: **21/21 빨강**.
  - `watch_gb_theta_uma_ibb.sh --selftest`: **93/93** (기존 68/68) · `--mutants`: **20/20 빨강**.
  - 다섯 면 구조 집계(`gb_csl_bicrystal.py counts`): `counts_candidates.csv` · `counts.csv` · `counts_summary.csv` **3/3 바이트 일치** ✓.
  - Codex `fg_coupling.py` 결합 반례 3건: ① 3장 초과 STEP 을 4장 통과로 오수용 (`false` · `Refuse` 차단), ② 미지원 `v3b-scf` R1 위임 (`false` · `stop_and_escalate_to_owner` 명시), ③ 동원자수 V3b 출력 교환 (`false` · `Reading input from`·셀·원자 대조 `Refuse` 차단) **3/3 해소·차단** ✓.
- **남은 것**: Q1/Q2/Q10 서술 범위 확인 → 좁은 Codex 재확인(GO) → V1 단독(`ibb` 남는 1장 · 수 분) 먼저 착수 가능.
