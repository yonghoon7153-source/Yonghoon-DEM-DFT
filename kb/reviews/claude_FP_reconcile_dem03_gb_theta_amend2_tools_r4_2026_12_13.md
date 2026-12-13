---
title: "FP 처분표 — DEM 요청문 03 θ 개정 2·3 FM 4차 재확인 (Codex FP · 987bf17d1 / 73697f0f5) 대조 및 단계별 처분 계획"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, reconcile, letter]
letter: FP
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-13 (⚑ 일요일 Claude 재검 · R4 V1 단독 수정 완료 20ebe864c · 5차 V1 단독 재확인 FS 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FP_prompt_dem03_gb_theta_amend2_tools_r4_2026_12_13.md`
회신 (Codex · 12-13 · `987bf17d1` / `73697f0f5` · **V1 단독 NO-GO(2건) / 전체 sweep·V3b·감시기 NO-GO**): `kb/reviews/codex_FP_reply_dem03_gb_theta_amend2_tools_r4_2026_12_13.md`
증거: `kb/reviews/codex_FP_evidence_2026_12_13/` (`SHA256SUMS` 24/24 OK · 원본 ZIP sha256 `3e8a509ff9aa35c2…`)

> **⚑ agy 정리 — 일요일 Claude 재검.** (⛔ 본 문서에 `W`·`σ̄` 수치 미기재)
> - **독립 재현 (`73697f0f5`)**: `pins.json` 11/11 SHA-256 & 50/50 Git 객체 일치 ✓ · 6개 FP 스크립트(`fp_loader` · `fp_fit` · `fp_cache` · `fp_joint` · `fp_v3b` · `fp_ops`) **JSON 6/6 완전 일치 재현** ✓.
> - **V1 우선 해제 경로 (Codex 명시 권고)**: V1 단독(1 GPU)은 **`P0-1`(성공 로드 0건·속성 단독/실패 폴백/설정 전용 dict/비확장자 핸들 교체 차단)** + **`P1-1`(`run_gb_theta_uma_ibb.sbatch` `--export=ALL` 제거 및 V1 명시 변수·빈 `RUN_DIR`/`PLANE`)** (+ 공식 판정용 `P1-5` 예외 시 이전 JSON 정리)만 닫으면 전체 `sweep`/`V3b` 수정 없이 먼저 재승인 가능.

## 1. FP 지적 대조 및 처분표

| 항목 | 심각도 | 범위 | 우리 재현 (`73697f0f5`) | 처분 (최소 수정) |
|---|---|---|---|---|
| **① V1 성공 체크포인트 로드 0건 + 속성/실패 폴백/`tasks_config` 전용/비확장자 핸들 교체 봉인** (`relax_uma_d3.py:215–387`, `gb_theta_uma.py:405–458,673–695`) | **P0** | **V1 단독** | **재현됨** (`fp_loader.json`) | 예측기에 실제 연결된 성공 가중치 로드 경로 1건 + 소비 바이트(동일 핸들/불변 사본 해시)를 첫 평가 전 필수 요구 · 경로 속성은 대조 전용(성공 로드 0건·설정 키 전용·실패 이력만 존재 시 즉시 `rc=2`, 0회 평가) |
| **② `sweep` 사전등록 5점 중 2점 결측 → 3점 외삽으로 승자 변경·인계** (`gb_theta_uma.py:819–835,1654–1689`) | **P0** | sweep | **재현됨** (`fp_fit.json` · `fp_cache.json`) | 정해진 5점 전원 유한·수렴 필수(결측/미수렴 시 해당 면 공식 순위·인계 보류) |
| **③ V3b 에너지 줄 앞 공백 2칸 → 복수 계산/이동 좌표 출력 통과** (`gb_rigid_separation.py:306,1983–1988`, `gb_theta_uma.py:2414–2418,2594–2618`) | **P0** | V3b (FO P0-1 과 공용) | **재현됨** (`fp_joint.json` · `fp_v3b.json`) | 들여쓰기 포함 원문 `! total energy` 표지·계산 시작·입력명 각각 유일 1건 및 유한 에너지 강제, 이동 좌표·추가 SCF 거부 |
| **④ `run_gb_theta_uma_ibb.sbatch` `--export=ALL` 환경변수 우선순위 → V1이 sweep으로 실행** (`run_gb_theta_uma_ibb.sbatch:14–34,102–124`) | **P1** | **V1 단독** | **재현됨** (`fp_ops.json`) | 예시·계약에서 `ALL` 제거 후 명시 목록 `--export=MODE=v1-run,SRC=...,REPO=...,PY=...` 고정 + V1 모드에서 비어 있지 않은 `PLANE`/`RUN_DIR` 즉시 거부 |
| **⑤ V3b·sweep·감시기 P1 5건** (`P1-2` bound JSON 삭제 후 `ready=true` · `P1-3` 부모 봉인 면적 vs 실구조 재계산 · `P1-4` 실패 R0 탐침 `.in`/RC=7/STOPPED 및 공유 UPF 교체 · `P1-5` 예외 시 이전 `v1_gates`/`v3b_gates` JSON 잔존 · `P1-6` 감시기 `progress` 조작/중복 RC·STOPPED 병기) | **P1** | V1 판독 / 전체 | **재현됨** (`fp_cache`/`fp_v3b`/`fp_joint`/`fp_ops`) | 파일 6개+해시 전수 확인, 구조 면적 재계산, 탐침 실파일/정상종료/작업 전용 PP 사본, `try/finally` 예외 시 이전 판정 JSON 제거, 감시기 완료 판정 봉인 직독 및 단일 종료/STOP 우선 |
| **⑥ P2 2건 + P3 2건** (잘못된 `MODE` + 완료 `RUN_DIR` 표지 덮어쓰기 · 반올림 이하 간격 변경 · 강체 힘 NaN 범위 명시 · `m129` 예외 vs 단언 실패 분리) | **P2/P3** | 전체 | **확인됨** | 모드/봉인 선검사, 정본 간격 사용, 범위 명시·`m129` 정리 |

## 2. R4 V1 단독 집중 수정 완료 및 검증 결과 (2026-12-13 · 커밋 `20ebe864c`)
- **사용자 승인(가) 반영 범위 (V1 단독 1 GPU 우선)**: `P0-1`(실제 예측기에 연결된 성공 가중치 로드 바이트 필수·경로 속성 단독/실패 폴백/설정 전용 dict/비확장자 교체 `rc=2 · evals=0 · sealed=false`) + `P1-1`(`run_gb_theta_uma_ibb.sbatch` `--export=ALL` 제거 · 명시 `--export=MODE=v1-run,SRC=...,REPO=...,PY=...` · V1 모드에서 비어 있지 않은 `PLANE`/`RUN_DIR` 및 변조 `SRC` 부분 재개 즉시 차단) + `P1-5` V1(예외/오류 시 이전 `v1_gates.json` 삭제) + `P2-1`(완료 폴더 잘못된 `MODE` 시 `done.txt` 보존·`STOPPED.txt` 미생성).
- **의도적 분리(Codex FP 권고 준수)**: `sweep` 5점 필수(`P0-2`) · `bound` JSON(`P1-2`) · `V3b` 부모/R0/malformed done(`P1-3..5`) · 감시기(`P1-6`)는 V1 통과 후 `sweep` 전 별도 마감(단 공용 파서 `FP P0-3` 공백 에너지 줄 6/6은 `7b0d42529` 에서 선행 해소).
- **교차 검증 (`20ebe864c`)**: `relax_uma_d3` **65/65** · `gb_theta_uma` **302/302** (`164/164` AST · V1/FM/FP 20/20 변이 빨강 0 예외) · `test_run_gb_theta_uma_ibb.sh` **144/144** (29/29 빨강) · `gb_csl_bicrystal` **142/142** · `fp_loader.py.txt` 원문(양성 2/2 `rc=0 · evals=15 · judge_rc=0`, 적대 8/8 `rc=2 · evals=0 · sealed=false`, `gate_cleanup` 3/3 `status=2 · old_pass_unchanged=false`) · `fm_loader.py.txt` 원문(양성 4/4 · 음성 8/8 · 비유한 힘 `rc=4`) · V1 러너 env/모드/부분재개 전건 통과 · `fm_joint.py.txt` 원문(FO 신규 `$RR/pseudo_local` 러너 합동) 100% PASS.

## 3. 다음 순서
- 5차 V1 단독 좁은 재승인 프롬프트 **`FS`** (`kb/reviews/codex_FS_prompt_dem03_gb_theta_v1_r5_2026_12_13.md`) Codex 병렬 발송 → GO 시 `ibb` 남는 GPU 1장으로 V1 단독 즉시 발사.
