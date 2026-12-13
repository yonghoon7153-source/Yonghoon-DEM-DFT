---
title: "FL 처분표 — DEM 요청문 03 2단계 Σ1 이완 FI 3차 재확인 (Codex FL · 290ed5d8e / b5416097e) 대조 및 최소 수정 계획"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, reconcile, letter]
letter: FL
track: wad
channel: claude
kind: reconcile
status: R3 수정 완료 · FL+FM 합동 교차 검증 통과 2026-12-13 (⚑ agy 정리 · 일요일 Claude 재검 · 커밋 7a109d63f / 합본 987bf17d1 · 재확인 프롬프트 FO 대기)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FL_prompt_dem03_gb_stage2_tools_r3_2026_12_13.md`
회신 (Codex · 12-13 · `290ed5d8e` / `b5416097e` · **010 공식 판독 NO-GO / 111·110 제출 조건부 GO · Q2 통과**): `kb/reviews/codex_FL_reply_dem03_gb_stage2_tools_r3_2026_12_13.md`
증거: `kb/reviews/codex_FL_evidence_2026_12_13/` (`SHA256SUMS` 22/22 OK · 원본 ZIP sha256 `dec9fb23774dec75…`)

> **⚑ agy 정리 — 일요일 Claude 재검.** (⛔ 본 문서에 `W` 수치 미기재)
> - **독립 재현 (`b5416097e` · `/tmp/venv_agy_theta` · 2단계 과학 출력 미열람 · 클러스터 미제출)**:
>   - `pinned_files.json` 10/10 SHA-256 · 44/44 Git 객체 일치 ✓.
>   - 4개 FL 반례 스크립트(`fl_chain` · `fl_cscan` · `fl_submit` · `fl_watch`) 로컬 재실행 **JSON 4/4 완전 일치 재현** ✓.
> - **핵심 진전**: Q2(1단계 마감 `010` 3/3 바이트 일치 · R0 4/4 재판독 · 세 면 봉인 6/6 일치) 완전 통과 · 기존 FI 핵심 반례 전원 차단 · **가동 중 `402147` 중단 근거 없음**.
> - **남은 수정 (순수 코드/셸/§19 버그수정 · 과학 정책 변경 0건)**: P0 3건 + P1 5건(실전 중요: Slurm `--export=NONE,NGPU=...` → `--export=NGPU=...,...` 규격 정합 + 핀 필수화) + P2 2건.

## 1. FL 지적 10건 대조 및 처분표

| 항목 | 심각도 | 대상 | 우리 재현 (`b5416097e`) | 처분 (최소 수정) |
|---|---|---|---|---|
| **① `--legacy_proof` 부모 잡 행 매칭 우회 (`.extern` COMPLETED)** (`gb_rigid_separation.py:2191–2227`) | **P0** | 010 판독 | **재현됨** (`fl_chain.json`: `402147 FAILED` + `402147.extern COMPLETED`, `1402147`, `10:0`, 탐침 전용 로그, PP 부재 통과) | 정확한 부모 잡 ID·잡 이름·상태(`COMPLETED`)·종료코드(`0:0`)를 **동일 단일 행**에서 대조 + 승인 010 입력/PP 지문 및 본 계산 완주 로그 확인 |
| **② 다른 셀/원소/중복 끝 블록 `open` 출력 통과** (`gb_rigid_separation.py:1995–1998,2601–2666,2751–2762`) | **P0** | 010 판독 | **재현됨** (`fl_chain.json` · `fl_cscan.json`: 다른 셀 `a(3)`, 최종 원소 불일치, 모순 끝 좌표 2블록 통과) | 구·신 경로 모두 본 계산 `gb`/`open` 최종 구조에 기존 `verified_carry(..., final_only=True)` + 셀/원소 일치 적용 및 R5 공유 |
| **③ 고정 구조 `stress` 에 2스텝 BFGS 이완 출력·타 입력명 통과** (`gb_rigid_separation.py:1959–1972,2436–2504`) | **P0** | 010 판독 | **재현됨** (`fl_cscan.json`: `relax_output_instead_of_stress_scf=True`, `stress_input_tag_mismatch=True`) | 단일 고정 구조 SCF (`n_scf == 1`, 이온 이동/BFGS/Final energy 없음) + 표시 입력명 일치 필수화 |
| **④ 실행기 `EXPECTED_*_SHA256` 선택 처리·단계 중 입력 변조 + §19 Slurm `--export` 규격** (`run_gb_relax_ibb.sbatch:111–114,157–162,288–294`, §19:509,538) | **P1** | 111/110 제출 | **재현됨** (`fl_submit.json`: 핀 1개 누락 시 4단계 전부 실행 · 실행 중 3단계 입력 변조 읽힘) | 본 계산(비탐침)에서 `EXPECTED_SUMS_SHA256` · `EXPECTED_PP_SUMS_SHA256` 필수화 + 매 단계 `pw.x` 직전 입력 SHA 재대조 + §19 `--export=NONE,NGPU=...` → Slurm 공식 규격 `--export=NGPU=...,SRC=...,REPO=...,EXPECTED_SUMS_SHA256=...,EXPECTED_PP_SUMS_SHA256=...` 교체 및 러너 SHA 갱신 |
| **⑤ `done.txt`/영수증 중복 `RC` 키 + `stress` PP 지문 불일치** (`gb_rigid_separation.py:2167–2176,2254–2305,2497`) | **P1** | 판독 | **재현됨** (`fl_chain.json`) | `done.txt`/영수증 중복 키 즉시 거부 + 모든 단계(stress 포함) PP 목록 승인 지문 대조 |
| **⑥ `c-scan` 초기 Li 좌표 2 Å 이동 통과** (`gb_rigid_separation.py:2535–2556`) | **P1** | 판독 | **재현됨** (`fl_cscan.json`: `wrong_initial=True`) | 기존 최종 분기 게이트에 출력 초기 원소·좌표 ↔ 입력 `.in` 대조 추가 |
| **⑦ JSON 쓰기 경로 실패 시 이전 인계 허용 CSV 잔존** (`gb_rigid_separation.py:5432–5448`) | **P1** | 판독 | **재현됨** (`fl_chain.json`: `failure_with_missing_json_parent` 잔존) | JSON 파일 쓰기/교체 예외 시에도 기존 `--summary_csv` 무효화(삭제) 후 비정상 종료 |
| **⑧ 감시기 `VERDICT=gates` 안내 누락 · 기대 입력/6키/빈 `STOPPED` + `--parsable` 잡 ID** (`watch_qe_chain_ibb.sh:31–41,235–249`, §19:509–541) | **P2** | 운영 | **재현됨** (`watcher.json` · `fl_submit.json`: `bad_id`, `qualified_id`, `missing_step_input`, `no_pp_runtime`, `empty_stop`) | 감시기에서 `SHA256SUMS` 기대 입력 집합 + 6키 영수증 + `-e STOPPED.txt` 검사, §19 안내에 `VERDICT=gates` 및 `--parsable` 클러스터명 분리 + 순수 숫자 잡 ID 검증 추가 |
| **⑨ 공용 재시도 장부 깨진 JSON → 빈 장부 처리** (`gb_rigid_separation.py:1338–1362`) | **P2** | 운영 | **재현됨** (`fl_chain.json`) | 기존 장부 파싱·쓰기 실패 시 즉시 예외 중단(fail-closed) |

## 2. R3 수정 완료 및 교차 검증 결과 (2026-12-13 · `7a109d63f` · 합본 기준 `987bf17d1`)

- **수정 커밋**: `7a109d63f` (허용 8파일: `gb_rigid_separation.py` `260dbc91…` · `gb_relax_mutations.py` `960f5fd5…` · `run_gb_relax_ibb.sbatch` `dfb2a75d…` · `test_run_gb_relax_ibb.sh` `14e3b136…` · `watch_qe_chain_ibb.sh` `0bafe09c…` · `test_stage2_gbrlx010_block.sh` `7ca2e1ef…` · `test_stage2_gbrlx111_110_block.sh` `71e87683…` · 허브 §19 `3d93c578…`).
- **원본 보존**: `db/inputs/dem_req03_gb_relax_2026_12_08/*` 무변경 · 1단계 마감 `010` 3/3 바이트 일치(`0338d846` · `d278598d` · `f2b41d1f`) · R0 4/4 `r0-fill` 6/6 바이트 일치 · 가동 중 `402147` 무변경.
- **자가시험 · 변이**: `gb_rigid_separation` **56/56 · 213/213 · 190/190** · `gb_relax_mutations` **36/36** (신규 FL 변이 **25/25 빨강**) · `test_run_gb_relax_ibb` **159/159** · `watch_qe_chain_ibb` **168/168** · `test_run_gb_sep_ibb` **36/36** · 블록 `r0p` **17(6)** · `010` **33(14)** · `111/110` **46(28)**.
- **Codex 반례 & FL+FM 합동 검증**: `fl_chain` · `fl_cscan` · `fl_submit` · `fl_watch` · `fl_reader_followup` 결함 전원 차단 · 합본 `987bf17d1` 에서 FM `gb_theta_uma` **289/289** 및 `fm_joint.py` 원문 100% 통과.
- **다음 순서**: Codex 4차 좁은 재확인 프롬프트 **`FO`** (`kb/reviews/codex_FO_prompt_dem03_gb_stage2_tools_r4_2026_12_13.md`) 병렬 발송.
