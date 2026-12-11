---
title: "FF 처분표 (⚑ agy 정리 — 일요일 Claude 재검) — DEM 요청문 03 2단계 도구 (9679adb0f · 개정 6) · Codex NO-GO (P0 5 · P1 1) 전 항목 재현 및 해제조건"
date: 2026-12-11
updated: 2026-12-11
tags: [review, wad, dem, grain-boundary, lpscl, reconcile, codex]
letter: FF
track: wad
channel: claude
kind: reconcile
status: ⚑ agy 정리 — 일요일 Claude 재검 (Codex FF NO-GO 반례 8/8 + R0 4/4 재현 일치 · 111·110 제출/재개/DEM 전달 보류 · 가동 중 010 유지 · FG 회신 뒤 FE·FF·FG 병렬 수정)
confidence: high
verificationStatus: unverified
explored: true
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/agy_FF_prompt_dem03_gb_theta_stage2_tools_2026_12_08.md`
회신 (Codex · 12-11 · 독립 · agy 반박 생략 · `9679adb0f`): `kb/reviews/codex_FF_reply_dem03_gb_stage2_tools_2026_12_11.md`
증거: `kb/reviews/codex_FF_evidence_2026_12_11/` (`SHA256SUMS` 2/2 OK · `Codex_FF_9679adb0f.zip` sha256 `34a8748ac6d92d06…`)

> **⚑ agy 정리 — 일요일 Claude 재검.**
> - **독립 재현 (`~/wt_agy_1209` `9679adb0f` · `/tmp/venv_agy_theta` · 2단계 과학 출력 미열람)**:
>   - 소스 5건 SHA-256 완전 일치 ✓.
>   - `ff_checks.py` 재실행 → `FF_evidence.json` 의 합성 반례 8건 + R0 원기록 4건(`r0p010` 3장 `16.94` · `r0p111` 3장 `16.62` · `r0p110a` 3장 `25.78` 거부 · `r0p110b` 4장 `19.76` 통과) **100% 동일 재현** ✓.
> - **운영 영향 (중요)**:
>   - 현재 `ibb` 에서 가동 중인 `gbrlx010` (**JOBID `402147`**) 은 **중단할 근거 없음** — 끝까지 두고 원출력·종료 기록·실행 신원을 보존한 뒤, 수정된 판독기로 판독한다.
>   - 이미 회수·봉인된 R0 원기록 4건(`db/raw/dem_req03_gb_relax_r0probe_2026_12_09/`)은 **전부 일관되어 재탐침 불필요**.
>   - **`111` · `110` 신규 제출, 기존 폴더 자동 재개, 어떤 경계든 DEM 전달**은 아래 P0 5건 + P1 1건을 고치고 시험·변이 통과할 때까지 보류한다.

## 1. 차단 사유 6건 대조 및 처분

| 항목 | 심각도 | 우리 재현 (`9679adb0f`) | 처분 (코드·시험 수정 계획) |
|---|---|---|---|
| **P0-1 · 미결 결과 DEM 전달 & 낡은 CSV 잔존** (`gb_rigid_separation.py:1987-2013,2146-2156,3803-3811`) | **P0** | **재현됨** (`extrapolation_populated_eligible=True`, `stress_missing_populated_eligible=True`, `earlier_csv_survives_failed_export=True`) | 필수 게이트(R1–R5 · R0 · 마지막 힘 · stress/c-scan 범위 내 최소) 전부 통과할 때만 정확히 한 열에 `dem_input=yes` 부여 · 외삽/stress 누락/미결 시 `dem_input=no` 및 기존 CSV 덮어쓰기/제거 처리 · 현행 잘못된 자가시험(L3803–3811) 교정 |
| **P0-2 · 마지막 힘 블록 누락 → 앞 스텝 힘으로 R2 통과** (`gb_rigid_separation.py:1566-1582,1918-1942`) | **P0** | **재현됨** (`earlier_force_passes_after_final_loses_one_row=True`) | 마지막 이온 스텝에 대응하는 단일 힘 블록에서 원자 번호·개수·유한 성분을 강제 검증, 누락 시 앞 블록으로 폴백 금지(원래 이완·c-scan 모두 미결 보류) |
| **P0-3 · 실패 단계 재개 승격 & `c−`/`c+` 출력 교환 통과** (`run_gb_relax_ibb.sbatch:202-224`, `gb_rigid_separation.py:1426-1440,1833-1853`) | **P0** | **재현됨** (`swapped_cscan_still_passes=True`, `swapped_cscan_flips_strain_direction=True`; 러너 코드 `JOB DONE` 만 확인해 `rc 7` 미검사 확인) | 단계마다 입력·PP·출력 SHA-256 과 종료코드 `0` 및 셀 파라미터를 영수증에 결속해 일치할 때만 건너뜀 · `c-scan` 판독 시 출력 셀(c/부피)을 입력 `c−`/`c+` 및 생성 원본 `stress` 출력 해시와 대조 |
| **P0-4 · R0 STEP 초과 무시·0 표본 통과·watcher 불일치** (`run_gb_relax_ibb.sbatch:169-185`, `gb_rigid_separation.py:1482-1543`, `watch_qe_chain_ibb.sh:151-172`) | **P0** | **재현됨** (`over_limit_rows_accepted_with_passing_footer=True`; 러너/watcher 코드상 0 GPU 표본·0 SCF 허용 확인) | `r0-fill` 이 각 STEP 의 장수·표본·진척·계산식·최댓값을 재검산해 footer 와 일치할 때만 봉인 · 러너는 GPU 표본 0 또는 SCF 0 이면 통과 불가(보류) · watcher 는 단계 통과 수와 최종 판정 일치 강제 · 부모 R0 복사 시 '부모 추정' 표시 및 stress OOM 뒤 4장 직접 탐침 강제 |
| **P0-5 · `squeue` 오류 통과 · `RUN_DIR=$SRC` 오염 · 환경 상속 · 백업 실패 절단** (`run_gb_relax_ibb.sbatch:46-91,212-222`, 제출 블록) | **P0** | **코드 확인 및 Codex 모의 재현 확인** | 제출 블록에서 `squeue` 실패 시 즉시 중단, `--export=NONE,<명시 변수만>` 사용 · 러너가 `RUN_DIR == SRC` 및 봉인 폴더 내부 쓰기 거부 + 백업 `mv` 실패 시 원본 절단 전 즉시 중단 + 대기 뒤 PP/보조 스크립트 SHA 재확인 + `PROBE_S` 카드 상한(360 s) 일치 |
| **P1 · 형제 재시도 중복 발급 & 후기 좌표 손상 오분류** (`gb_rigid_separation.py:1001-1017,1244-1254,1317-1329`) | **P1** | **재현됨** (`two_sibling_retry_ones=True`) | `prepare --rerun` 시 부모 폴더에 원자적 재시도 장부/잠금을 기록해 사슬당 1회 집행 · 좌표 블록이 전부 깨졌더라도 후기 이온 이동 흔적이 있으면 '첫 SCF 실패' 로 초기화하지 않고 보류 |

## 2. §6 Q1–Q11 요약 및 결과 전 확인 항목

- **이미 닫힌 것**: Q6 (`111` 156원자 셀 축소 · 연산 수 점검 OK), Q7 (`open` 뒤 `stress` 순서 OK), Q11 ①·③·⑤·⑨, 네 원 R0 탐침 기록 재사용 가능.
- **결과 전 규칙 명확화 (코드 수정과 함께 카드 작은 덧붙임/주석 정리)**:
  - `Q2` 최종 `open` 구조에서도 쌍극자 불연속 구간(`dip_region`) 진공 위치 확인 · `R3`/`R5` 표기 범위 정리.
  - `Q5` R4 보정 열은 같은 구조 가지·양의 곡률·`±1%` 안 최소·필수 게이트 통과 시에만 DEM 전달 (`B` 등방 탄성률은 경보용 대리값).
  - `Q10` 미결 시 DEM 전달 금지 · 사슬당 재시도 1회 · `stress`/`c-scan` 실패 시 보류(소급 재시도 없음).
- **부수 확인 (`test_r0probe_block.sh` 7/15)**: 역사적 `r0-fill` 이전 봉인 해시를 참조해 HEAD 에서 7/15 인 것으로 확인됨(채우기 전 3파일 복원 시 15/15 · 5/5) → 테스트 픽스처에 채우기 전 봉인 해시를 자급 고정하면 깔끔히 해소.

## 3. 다음 순서
- 사용자 지시(*'리뷰들 다 들어오면 그때부터 병렬적으로 ㄱ하자'*)에 따라 **FG Codex 회신** 수령·반입 직후, **FE · FF · FG** 코드 수정 + 음성/변이 시험 + 재확인을 병렬로 착수한다.

## 4. 병렬 코드 수정 반영 및 재검증 (2026-12-11 · `c3e6c5e41`)

- **수정 커밋**: `c3e6c5e41` (`agy/evac-2026-12-09` · 8파일 수정 · 봉인 입력 `db/inputs/dem_req03_gb_relax_2026_12_08/` 및 가동 중 `gbrlx010` `402147` 무변경).
  - `tools/wad/gb_rigid_separation.py` (`8bee0966efdb2fe3…`)
  - `tools/wad/gb_relax_mutations.py` (`33f96f39e098bf5c…`)
  - `tools/wad/run_gb_relax_ibb.sbatch` (`a90899a8362025e0…`)
  - `tools/wad/test_run_gb_relax_ibb.sh` (`1e97020babb853b1…`)
  - `tools/electronic/watch_qe_chain_ibb.sh` (`a970879e0fa185cd…`)
  - `tools/wad/test_r0probe_block.sh` (`860c80bca3781133…`)
  - `tools/wad/test_stage2_gbrlx010_block.sh` (`c49a38e0af9c8a5d…`)
  - `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` (`6338217a01aa2f66…` · §16/§19 제출 블록 `squeue` 오류 검사 및 `--export=NONE` 보강)
- **교차 자가시험 · 변이 · 불변성 · Codex 반례 재실행 (`~/wt_agy_1209` · `/tmp/venv_agy_theta`)**:
  - `gb_rigid_separation.py --selftest` (D3 포함): **56/56 · 164/164 · 177/177** · `gb_relax_mutations.py --selftest`: **36/36**.
  - `test_run_gb_relax_ibb.sh`: **144/144** · `watch_qe_chain_ibb.sh --selftest`: **130/130** · `test_run_gb_sep_ibb.sh`: **36/36**.
  - `test_r0probe_block.sh`: **17/17** · `--mutate` **6/6 빨강** · `test_stage2_gbrlx010_block.sh`: **22/22** · `--mutate` **8/8 빨강**.
  - FF/Codex 표적 변이(`gb_relax_mutations.py`): **40/40 (FF 신규 32/32 포함 100% 빨강 · 초록 0)**.
  - 1단계 마감 `010` (`db/raw/dem_req03_gb_sep_010_398866/`) 판독 출력: `report.json` (`0338d846a88a…`) · `points.csv` (`d278598db66a…`) · `summary.csv` (`f2b41d1ff6a3…`) 기존 판 대비 **바이트 일치** ✓.
  - 기존 R0 탐침 4건(`r0p010_401922` · `r0p111_401923` · `r0p110a_401924` · `r0p110b_401925`): 전부 `r0-fill` 정상 통과, 위조 요약(`110a` footer `19.00` 조작)은 `rc=2` 거부 ✓.
  - Codex `ff_checks.py` 반례 8건: 외삽/stress 누락 DEM `yes` · 형제 재시도 중복 · `c±` 출력 교환 · 마지막 힘 폴백 · 낡은 CSV 잔존 · R0 요약 위조 전부 `true → false` 차단 확인 ✓.
- **남은 것**: §2 결과 전 문구(Q2/Q5/Q10) 확인 → 좁은 Codex 재확인(GO) → `402147` 완료 시 수정 판독기로 판독 후 `111`/`110` 제출.
