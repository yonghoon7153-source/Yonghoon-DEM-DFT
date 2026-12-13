---
title: "FJ 처분표 — DEM 요청문 03 θ 개정 2·3 FG 2차 재확인 (Codex FJ NO-GO · 07ba98dae) 대조 및 최소 수정 계획"
date: 2026-12-11
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, reconcile, letter]
letter: FJ
track: wad
channel: claude
kind: reconcile
status: R2 수정 완료 · FI+FJ 합동 교차 검증 통과 2026-12-13 (⚑ agy 정리 · 일요일 Claude 재검 · 커밋 290ed5d8e · 재확인 프롬프트 FM 대기)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FJ_prompt_dem03_gb_theta_amend2_tools_r2_2026_12_11.md`
회신 (Codex · 12-11 · `07ba98dae` / `c82d967d3` · **V1 단독 NO-GO / 전체 NO-GO**): `kb/reviews/codex_FJ_reply_dem03_gb_theta_amend2_tools_r2_2026_12_11.md`
증거: `kb/reviews/codex_FJ_evidence_2026_12_11/` (`SHA256SUMS` 17/17 OK · ZIP sha256 `32bb4bf5c000cfef…`)

> **⚑ agy 정리 — 일요일 Claude 재검.**
> - **독립 재현 (`07ba98dae` · `/tmp/venv_agy_theta` · 생산 UMA/DFT/ibb 제출 0건)**:
>   - `SHA256SUMS` 17/17 OK · `pin_verification.json` 파일 지문 전부 일치 ✓.
>   - 5개 반례 스크립트(`fj_v1_probes.py` · `fj_fresh_planes.py` · `fj_sweep_probes.py` · `fj_coupling.py` · `fj_operations.py`) 로컬 `07ba98dae` 재실행 **5/5 일치 재현** ✓.
> - **핵심**: 원래 FG 결합 반례(R0 3장 초과 · V3b 출력 교환 · 평행이동 불변성 · 두꺼운 셀 V3 실패 승격 · Q1/Q2/Q7 문구)는 해제됐으나, **실제 `build`→`sweep --preflight` 5면 전원 `dipole_ok` 타입 불일치(실전 치명 버그!)**, V1 체크포인트/`--v1_src`/점별 SHA, V3b 실패 영수증·PP 봉인, 재개 캐시, 감시기 표시에 **P0 3건 + P1 5건 + P2 3건**이 남아 이를 모두 닫는다.

## 1. FJ 지적 대조 및 처분표

| 항목 | 심각도 | 범위 | 우리 재현 (`07ba98dae`) | 처분 (최소 수정) |
|---|---|---|---|---|
| **① V1 미사용 캐시 체크포인트 봉인** (`gb_theta_uma.py:350`, `relax_uma_d3.py:182`) | **P0** | **V1 단독** | **재현됨** (`fj_v1_results.json`: 로더가 경로 미노출 시 엉뚱한 캐시 파일 1개 SHA 봉인 · `v1-run`/`v1-judge` rc 0) | 로더에 명시적 체크포인트 파일 경로 전달 또는 신뢰 로딩 기록에서 실제 파일 경로 검증, 입증 불가 시 첫 평가 전 즉시 거부 |
| **② 실제 `build` 후보 → `sweep --preflight` 5면 전원 실패** (`gb_csl_bicrystal.py:700,976,1745`, `gb_theta_uma.py:968`) | **P0** | **전체 경로** | **재현됨** (`fj_fresh_planes.json`: 5면 전부 `dipole_ok` NumPy bool→JSON 숫자 직렬화로 `preflight` rc 2 · `(210)` 불리언 교정 시 12/12 통과) | `gb_csl_bicrystal.py` 가 네이티브 Python `bool(...)` 로 `dipole_ok` 등 직렬화 + 실제 `build` 산출 파일을 `sweep --preflight` 에 그대로 넘기는 end-to-end 회귀시험 추가 |
| **③ V3b 판정기가 러너 실패(`rc=17`)·사후 출력 변조 통과** (`gb_theta_uma.py:2006,2028`, `run_gb_relax_ibb.sbatch:286`) | **P0** | **V3b** | **재현됨** (`fj_coupling_results.json`: `STOPPED.txt` + 영수증 2/3 상태 `v3b-judge` rc 0 통과 · 완료 후 출력 변조 시 낡은 영수증으로 판정 반전) | `v3b-judge` 통과 전 `done.txt` `RC=0` · `STOPPED.txt` 없음 · 3태그 성공 영수증 + 현재 입력/출력/PP/런타임 SHA-256 전부 일치 필수화 |
| **④ V1 `--v1_src` 정본 우회 & 점별 `in_sha256` 불일치 통과** (`gb_theta_uma.py:435,589,598`) | **P1** | **V1 단독** | **재현됨** (`fj_v1_results.json`: 이동 입력을 `--v1_src` 로 넘기면 rc 0 · 개별 점 `in_sha256` 불일치 통과) | `--v1_src` 경로와 무관하게 고정 정본 1단계 `manifest.json` + `SHA256SUMS` 해시 핀 강제 + 17점별 `in_sha256` 정본 대조 |
| **⑤ 재개 캐시 외부 계산기 `rigid.jsonl` & `raw_result.json`/`relaxed.extxyz` 교체** (`gb_theta_uma.py:1121,1249,1275`) | **P1** | **sweep** | **재현됨** (`fj_sweep_results.json`: 외부 계산기 `rigid.jsonl` 재개 시 재평가 없이 승자 변경 · 외부 이완 쌍 복사 시 외부 좌표 반환) | `rigid.jsonl` 행별 실행 지문·허용 격자·고유 키 필수화 + 이완 결과 쌍을 작업명·시작 구조·계산기·출력 해시에 결속 |
| **⑥ 후보 소실·최초 분리 표지 위조·미등록 V3b 상태 종류** (`gb_theta_uma.py:960,1017,1162,1768`) | **P1** | **sweep/V3b** | **재현됨** (`fj_sweep_results.json`: 12개 중 1개 누락·`separable` 위조 통과 · 미등록 `kind` 가 낮은 후보 숨김) | 구조 정본 후보 ID·이동 집합 대조 + `separable` 기하 재검증 + V3b 재순위에서 허용된 `kind` 집합 외 즉시 거부 |
| **⑦ V3b `PSEUDO_SHA256` 이 입력 봉인에서 누락** (`gb_theta_uma.py:1932`, `run_gb_relax_ibb.sbatch:152`) | **P1** | **V3b** | **재현됨** (`fj_coupling_results.json`: 4개 PP 와 `PSEUDO_SHA256` 동시 교체 시 `SHA256SUMS` 유지·모의 실행·판정 통과) | `v3b-prepare` `SHA256SUMS` 에 `PSEUDO_SHA256` 포함 + 정본 PP 지문 고정 대조 |
| **⑧ 감시기 보류된 두꺼운 셀을 ‘주 셀’로 표시** (`gb_theta_uma.py:1672,1713`, `watch_gb_theta_uma_ibb.sh:191`) | **P1** | **watcher** | **재현됨** (`fj_operations.json`: `v3_ready=false, main_cell=null` 기록을 ‘두꺼운 셀이 주 셀’로 표시) | 감시기가 현재 봉인의 입계별 `v3_ready` · `main_cell` 을 읽어 `ready=true` 인 주 셀만 표시(보류 시 보류 표기) |
| **⑨ 운영·문서 P2 셋 + P3 하나** (`run_gb_theta_uma_ibb.sbatch:39`, `gb_theta_uma.py:1670,1921,1963`, 카드 L188/223) | **P2/P3** | **V1/전체** | **재현됨** (`fj_operations.json`: `RUN_DIR==JOBDIR` 시 거부 표지 덮어씀 · 보류 시 옛 `*_main_bound.json` 잔존 · 카드 V3b SCF R1 1회 대 코드 중단 불일치) | ① `RUN_DIR==JOBDIR` 거부 시 기존 `done.txt`/`STOPPED.txt` 불변(별도 시도 로그만) ② 보류 시 기존 `*_main_bound.json` 정리·봉인 SHA 소비 검증 ③ 카드에 V3b SCF R1 중단·사용자 확인 정책 사전 비준 정합(1저자 확인) ④ (P3) 원자 위치 2표 형식 블록 구분 |

## 2. R2 수정 완료 및 교차 검증 결과 (2026-12-13 · `290ed5d8e`)

- **수정 커밋**: `290ed5d8e` (허용 7파일: `gb_csl_bicrystal.py` `19eb63ae…` · `gb_theta_uma.py` `d431bbdf…` · `relax_uma_d3.py` `d16e6918…` · `run_gb_theta_uma_ibb.sbatch` `c566fa77…` · `test_run_gb_theta_uma_ibb.sh` `574a039f…` · `watch_gb_theta_uma_ibb.sh` `13e720e2…` · θ 카드 `bb4877e2…` `FJ_V3b_SCF_R1_정합`).
- **자가시험 · 변이 (FI `b0e9377cf` 합본 상태)**: `gb_csl_bicrystal` **142/142** (신규 변이 **3/3 빨강**) · `gb_theta_uma` **266/266** (신규+갱신 변이 **25/25 빨강** · 전체 140 AST 유효) · `relax_uma_d3` **51/51** · `test_run_gb_theta_uma_ibb` **107/107** (**22/22 빨강**) · `watch_gb_theta_uma_ibb` **109/109** (**22/22 빨강**).
- **구조 정본 & Codex 반례 재실행**: `gb_csl_bicrystal counts` 3/3 CSV 바이트 일치 · **`fj_fresh_planes` 5/5 실제 면 원문 그대로 전원 PASS** (`preflight_rc=0`, `refused_dipole_boolean=false`) · `fj_v1_probes` · `fj_sweep_probes` · `fj_coupling` · `fj_operations` 기존 결함 전원 차단 · FI `run_gb_relax_ibb.sbatch` 6키 영수증 및 `V3B_RUNTIME_SHA256` (`de3a046e…`) 교차 정합 확인.
- **다음 순서**: Codex 3차 좁은 재확인 프롬프트 **`FM`** (`kb/reviews/codex_FM_prompt_dem03_gb_theta_amend2_tools_r3_2026_12_13.md`) 병렬 발송 → V1 단독 GO 시 `ibb` GPU 1장으로 즉시 기동 가능.
