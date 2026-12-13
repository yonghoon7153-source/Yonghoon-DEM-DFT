---
title: "FI 처분표 — DEM 요청문 03 2단계 Σ1 이완 FF 2차 재확인 (Codex FI NO-GO · 07ba98dae) 대조 및 최소 수정 계획"
date: 2026-12-11
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, reconcile, letter]
letter: FI
track: wad
channel: claude
kind: reconcile
status: R2 수정 완료 · FI+FJ 합동 교차 검증 통과 2026-12-13 (⚑ agy 정리 · 일요일 Claude 재검 · 커밋 b0e9377cf / 합본 290ed5d8e · 재확인 프롬프트 FL 대기)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FI_prompt_dem03_gb_stage2_tools_r2_2026_12_11.md`
회신 (Codex · 12-11 · `07ba98dae` / `c82d967d3` · **010 공식 판독 NO-GO / 111·110 제출 NO-GO**): `kb/reviews/codex_FI_reply_dem03_gb_stage2_tools_r2_2026_12_11.md`
증거: `kb/reviews/codex_FI_evidence_2026_12_11/` (`SHA256SUMS` 14/14 OK · ZIP sha256 `49f8407b87bfe21e…`)

> **⚑ agy 정리 — 일요일 Claude 재검.**
> - **통과 확인**: Q2 (R0 원본 42/42 · 4탐침 바이트 복원 · 1단계 마감 `010` 3파일 바이트 일치) 완전 통과 ✓ · 원래 FF 반례(외삽·stress 누락·힘 절단·`c±` 교환·`rc=7` 재개·`squeue`·`RUN_DIR==SRC`·`PROBE_S`·0표본/0반복) 전부 해소 ✓.
> - **남은 차단 (이번 병렬 수정에서 모두 닫음)**: P0 3건 + P1 3건 + P2 2건.

## 1. FI 지적 대조 및 처분표

| 항목 | 심각도 | 처분 (최소 수정) |
|---|---|---|
| **① 작업 실패(`done.txt RC=7`·`STOPPED.txt`) 무시 → `dem_input=yes`** (`gb_rigid_separation.py:2090,2337`) | **P0** | `read --relax` 공식 판정에서 `done.txt RC=0` · `STOPPED.txt` 없음 · 단계별 영수증(`RC=0`, `IN_SHA256`, `OUT_SHA256`, `PP_SHA256`, `RUNTIME_SHA256`) 일치 필수화 (옛 러너 `402147` 용 명시적 진단/레거시 검증 경로 분리 — 미입증 시 `dem_input=no` 보류) |
| **② `σzz=NaN` R4 통과 · JSON 실패 시 승인 CSV 잔존 · 격자 다른 stress 통과** (`gb_rigid_separation.py:1796,2015,4655`) | **P0** | 응력 성분 전수 유한성(`math.isfinite`) + stress 출력의 입력 셀/원자/실행 신원(`n_runs==1`, 셀 축·부피·`nat`) 대조 + JSON 직렬화/검증을 CSV 쓰기 **이전**에 완료(실패 시 기존 CSV/JSON 모두 미발행·제거) |
| **③ `c-scan` 최종 좌표 누락·PS₄ 파손 승인 (같은 구조 가지 미검증)** (`gb_rigid_separation.py:2057`) | **P0** | 양 `c−`/`c+` 끝점의 완전한 최종 원소·좌표(`Begin/End final coordinates`, `nat`), `ps_bonds_check` 통과, 기준 이완 `gb_relax` 대비 구조 연속성(비파괴·최대 원자 변위/결합 그래프 유지) 검증 필수화 |
| **④ 대기 중 입력/합계표 및 PP/목록 동시 교체 + §19 `111`/`110` 제출 블록 누락** (`run_gb_relax_ibb.sbatch:103,152`, 허브 §19) | **P1** | `run_gb_relax_ibb.sbatch` 가 `--export=NONE` 으로 받은 `EXPECTED_SUMS_SHA256` · `EXPECTED_PP_SUMS_SHA256` 을 대기 뒤 첫 실행 전 대조(불일치 `rc=3`, 실행 0회) + 허브 §19 에 `gbrlx111` (3장) · `gbrlx110` (4장) 전용 제출 블록 + 각 모의/변이 시험 추가 |
| **⑤ 최종 `open` 전기장 보정 줄 누락 시 이전 스텝 승계 + CSV `dipfield` 병기** (`gb_rigid_separation.py:1799,2229`) | **P1** | R5 쌍극자 보정 값을 마지막 이온 스텝 세그먼트에만 결속(누락 시 보류) + 요약 CSV 에 강체(`dipfield=false`)·이완(`dipfield=true`) 설정 열 병기 |
| **⑥ 감시기 `r0_probe.txt` STEP 누락·GPU 불일치 + 본 계산 `rc=7`/영수증 누락 표시** (`watch_qe_chain_ibb.sh:159,194`) | **P1** | `SHA256SUMS` 의 기대 `[0-9][0-9]_*.in` 태그 집합 및 각 STEP `NGPU` 와 끝줄 일치 검사 추가 + 본 계산 감시에서 `STOPPED.txt`·`done.txt != RC=0`·영수증 누락 시 완주/통과 표시 보류 |
| **⑦ 운영 P2 둘 (부모 복사 재시도 이력 · §19 블록 오류 종료코드 0)** (`gb_rigid_separation.py:1290`, 허브 §19:481) | **P2** | 부모 입력 해시 기반 이력 점검 보강(복사 부모 우회 차단) + §19 제출 블록 오류 안내 뒤 `false`/비-0 종료 반환 |

## 2. R2 수정 완료 및 교차 검증 결과 (2026-12-13 · `b0e9377cf` · 합본 기준 `290ed5d8e`)

- **수정 커밋**: `b0e9377cf` (허용 8파일: `gb_rigid_separation.py` `fe0321b5…` · `gb_relax_mutations.py` `2610b087…` · `run_gb_relax_ibb.sbatch` `6d2a1ab8…` · `test_run_gb_relax_ibb.sh` `053aa981…` · `watch_qe_chain_ibb.sh` `2f7ef4bf…` · `test_stage2_gbrlx010_block.sh` `4ec46767…` · 신규 `test_stage2_gbrlx111_110_block.sh` `0b07699e…` · 허브 §19 `4c4e7dff…`).
- **원본 보존**: `db/inputs/dem_req03_gb_relax_2026_12_08/*` 무변경 · 1단계 마감 `010` 3파일 바이트 일치(`0338d846` · `d278598d` · `f2b41d1f`) · R0 4건 `r0-fill` 6파일 바이트 일치 · 가동 중 `402147` 무변경.
- **자가시험 · 변이**: `gb_rigid_separation` **56/56 · 183/183 · 185/185** · `gb_relax_mutations` **36/36** (신규 FI 변이 **24/24 빨강**) · `test_run_gb_relax_ibb` **151/151** · `watch_qe_chain_ibb` **153/153** · `test_run_gb_sep_ibb` **36/36** · 블록 시험 `r0p` **17/17 (6/6 빨강)** · `010` **27/27 (12/12 빨강)** · `111/110` **32/32 (22/22 빨강)**.
- **Codex 반례 & FI+FJ 교차 검증**: `fi_reader` · `fi_shell_checks` 기존 결함 전원 차단(`false` 전환 · `rc=3` 대기 중 입력/PP 교체 차단) · 합본 `290ed5d8e` 에서 FJ `gb_theta_uma` **266/266** 및 6키 영수증 규격 + `qe_gpu_runtime.sh` SHA(`de3a046e…`) 완전 정합.
- **다음 순서**: Codex 3차 좁은 재확인 프롬프트 **`FL`** (`kb/reviews/codex_FL_prompt_dem03_gb_stage2_tools_r3_2026_12_13.md`) 병렬 발송 → GO 수령 후 `402147` 완료 판독 및 `111`/`110` 제출.
