---
title: "FS 처분표 — DEM 요청문 03 θ V1 단독 FP 5차 재확인 (Codex FS · 20ebe864c / 02ab9fd49) 대조 및 처분 계획"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, reconcile, letter]
letter: FS
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-13 (⚑ 일요일 Claude 재검 · R5 V1 전건 수정 완료 74502ec04 / 7b6e3f5f8 · 6차 V1 단독 재확인 FV 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FS_prompt_dem03_gb_theta_v1_r5_2026_12_13.md`
회신 (Codex · 12-13 · `20ebe864c` / `02ab9fd49` · **V1 단독 NO-GO · Q2 러너 완전 해제 · 재승인 조건 딱 2건**): `kb/reviews/codex_FS_reply_dem03_gb_theta_v1_r5_2026_12_13.md`
증거: `kb/reviews/codex_FS_evidence_2026_12_13/` (`SHA256SUMS` 19/19 OK · 원본 ZIP sha256 `41d955869e3e68ae…` · `verify.py` 74/74 OK)

> **⚑ agy 정리 — 일요일 Claude 재검.** (⛔ 본 문서에 `W`·`σ̄` 수치 미기재)
> - **독립 재현 (`20ebe864c`)**: 8/8 지정 SHA-256 일치 · `verify.py` 74/74 OK · 4개 FS 반례 스크립트(`fs_independent` · `fs_load_extra` · `fs_judge` · `fs_shell`) **JSON 4/4 완전 일치 재현** ✓.
> - **Q2 러너 완전 해제 ✅**: 명시적 V1 환경, 비어 있지 않은 `PLANE`/`RUN_DIR` 거부, 부분 재개 차단, 잘못된 `MODE` 완료 표지 보존 모두 통과!
> - **재승인 조건 딱 2건 (Codex Q3 명시)**: **`P0-1`**(고정 바이트에서 읽은 가중치 ↔ 실제 계산기 모듈 파라미터 키·형상·값 지문 대조) + **`P1`**(`--json` 과 `--sealed`/SHA/기준 입력 경로 충돌 시 원본 삭제·덮어쓰기 차단). (`P2` 4건은 운영 통제로 분리 가능, `sweep`/`V3b`/감시기는 계속 범위 외.)

## 1. FS 지적 대조 및 처분표

| 항목 | 심각도 | 범위 | 우리 재현 (`20ebe864c`) | 처분 (최소 수정) |
|---|---|---|---|---|
| **① 캐시 유지 교체 시 실제 계산기 모델 파라미터 ≠ 봉인 체크포인트** (`relax_uma_d3.py:431–438,490–517,543–561`, `gb_theta_uma.py:443–451,715–723`) | **P0** | **V1 단독 (재승인 조건 1/2)** | **재현됨** (`fs_independent.json` · `fs_load_extra.json`) | 고정된 바이트에서 읽은 체크포인트 가중치와 계산기가 실제 사용하는 모듈 파라미터의 키·형상·값 지문을 평가 전 대조(증명 불가·모순 시 `rc=2`, 0회 평가, 미봉인 · 판독기도 약한 증거 거부) |
| **② `--json` 과 `--sealed` 동일 파일 지정 시 원본 삭제/덮어쓰기** (`gb_theta_uma.py:660–675,792–793,4495–4498`) | **P1** | **V1 판독 (재승인 조건 2/2)** | **재현됨** (`fs_judge.json`) | 정리·쓰기 전 출력 경로가 `--sealed`, `--sha256`, 기준 입력과 동일 경로(resolve)인지 검사해 원본 보존한 채 즉시 거부 |
| **③ P2 4건** (`--sha256` 값 누락 파싱 오류 시 옛 JSON 잔존 · 기준 면적 `"NaN"` 문자열 통과 · 봉인 없는 `rc=0`/`rc=6` 완료 표시 · 별도 `RUN_DIR` 거부 시 현재 잡 실패 표지) | **P2** | 운영 통제 분리 가능 | **재현됨** (`fs_judge.json` · `fs_shell.json`) | 위 2건 수정 시 면적 유한 양수 검사·러너 봉인 확인까지 함께 정리 |

## 2. R5 V1 단독 집중 수정 완료 및 검증 결과 (2026-12-13 · 커밋 `74502ec04` / 합동 기준 `7b6e3f5f8`)
- **반영 범위**: 재승인 조건 2건(`P0-1` `torch.load` 즉시 구조화 `state_dict` 지문 스냅숏 ↔ `FAIRChemCalculator` 생성 후 실제 `calc` 활성 파라미터 지문 일치 대조·생산/소비 양쪽 강제 · `P1` `--json` vs `--sealed`/`.sha256`/기준 입력 `realpath`+`samefile` 충돌 원본 보호) + P2 4건(CLI 인자 파싱 실패 시 비충돌 옛 JSON 정리 · 기준/봉인 면적 유한 양수 & manifest 일치 · V1 `RC=0`/`rc=6` 봉인·SHA 실존 필수 · 봉인 폴더 `RUN_DIR` 거부 시 표지 보존). `sweep`/`V3b`/감시기 범위 외 유지.
- **검증 (`7b6e3f5f8`)**: `relax_uma_d3` **77/77** · `gb_theta_uma` **326/326** (`174/174` AST · **41/41** Python 변이 빨강 0 예외) · `gb_csl_bicrystal` **142/142** · `test_run_gb_theta_uma_ibb.sh` **158/158** (**32/32** 셸 변이 빨강) · `fs_independent`(`warm_A` `rc=2/calls=0`, `cold_B`/`cold_A` 보존) · `fs_load_extra` 원문(**`gate_admitted_wrong_predictor=[]` 0/8 우회**) · `fs_judge`(12/12) · `fs_shell`(16/16) · FR+FS 합동 `fm_joint` 원문 100% PASS.

## 3. 다음 순서
- 6차 V1 단독 좁은 재승인 프롬프트 **`FV`** (`kb/reviews/codex_FV_prompt_dem03_gb_theta_v1_r6_2026_12_13.md`) Codex 병렬 발송 → GO 시 `ibb` 남는 GPU 1장으로 V1 단독 즉시 발사.
