---
title: "FR 처분표 — DEM 요청문 03 2단계 Σ1 이완 FO 5차 재확인 (Codex FR · 20ebe864c / 02ab9fd49) 대조 및 처분 계획"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, reconcile, letter]
letter: FR
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-13 (⚑ 일요일 Claude 재검 · 5/5 반례 스크립트 JSON 5/5 완전 재현 · 111→110 순차 제출 조건부 GO)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FR_prompt_dem03_gb_stage2_tools_r5_2026_12_13.md`
회신 (Codex · 12-13 · `20ebe864c` / `02ab9fd49` · **111→110 순차 제출 조건부 GO · 010 공식 판독 NO-GO · Q2 보존 GO**): `kb/reviews/codex_FR_reply_dem03_gb_stage2_tools_r5_2026_12_13.md`
증거: `kb/reviews/codex_FR_evidence_2026_12_13/` (`SHA256SUMS` 29/29 OK · 원본 ZIP sha256 `c19adae37678f05a…` · `verify.py` 121/121 OK)

> **⚑ agy 정리 — 일요일 Claude 재검.** (⛔ 본 문서에 `W` 수치 미기재)
> - **독립 재현 (`20ebe864c`)**: 10/10 SHA-256 · 1단계 010 3/3 바이트 동일 · R0 4/4 · 재봉인 6/6 · 5개 FR 반례 스크립트(`fr_read` · `fr_carry` · `fr_r0` · `fr_runner` · `fr_mode_control`) **JSON 5/5 완전 일치 재현** ✓.
> - **즉시 실행 분리 경로 (Codex Q3 명시)**: **`111` (3 GPU) → `110` (4 GPU) 순차 제출**은 판독기 수정을 기다릴 필요 없이 `run_gb_relax_ibb.sbatch` 의 `pseudo_local` 권한 `0500` + 재개 쓰기비트 검사 + §19 실행기 SHA 갱신 **딱 1건**만 반영하면 즉시 진행 가능(Codex 가 `0500` 대조시험으로 차단 직접 확인). 가동 중 `010` (`402147`) 중단 근거 없음.

## 1. FR 지적 대조 및 처분표

| 항목 | 심각도 | 적용 시점 | 우리 재현 (`20ebe864c`) | 처분 (최소 수정) |
|---|---|---|---|---|
| **① `pseudo_local` 디렉터리 `0700` 일시 교체** (`run_gb_relax_ibb.sbatch:167–196,338–369`) | **P1** | **111 제출 전 (조건부 GO 단독 조건)** | **재현됨** (`fr_runner.json` · `fr_mode_control.json`) | 게시 전 디렉터리 `chmod 0500`, 재개 시 폴더·파일 쓰기비트 검사 + §19 세 실행기 SHA 핀 갱신 |
| **② 마지막 이온 단계 SCF 수렴 문구 누락 시 앞 수렴 승계** (`gb_rigid_separation.py:2014–2017,2294–2298,3141–3144`, `run_gb_relax_ibb.sbatch:203–206`) | **P0** | 010 공식 판독 전 | **재현됨** (`fr_read.json`) | 마지막 이온 단계 SCF 구간 내 수렴 문구 필수 확인(에너지 앞/뒤 형식 모두 지원), 근거 없으면 보류 |
| **③ 끝 좌표 vs 마지막 SCF 입력 좌표 불일치·여분 원자 행** (`gb_rigid_separation.py:1018–1024,1111–1124,3167–3180`) | **P1** | 010 공식 판독 전 | **재현됨** (`fr_read.json`) | 끝 좌표 블록 전체 소비 및 마지막 평가 구조와 일치/동등성 검증 |
| **④ `stress`/`c-scan` 컷오프·k망 변경 후 재봉인 통과** (`gb_rigid_separation.py:1678–1747,2791–3049`) | **P1** | R4 인계 전 | **재현됨** (`fr_read.json`) | 생성 때 부모 입력 변환 함수를 판독에 재사용해 전체 입력·저장 해시 대조 |
| **⑤ `states=[]` 등 예외 시 직전 승인 CSV·JSON 잔존** (`gb_rigid_separation.py:2502,3091–3093,6442–6447`) | **P1** | 결과 발행 전 | **재현됨** (`fr_carry.json`) | 자료형·상태 개수 사전 검증 및 모든 예외/실패 경로에서 기존 CSV·JSON 동시 무효화 |
| **⑥ 재시도 `first_scf_from` 오염·부모 STOP 통과** (`gb_rigid_separation.py:1461–1543,2509–2755,3111–3240`) | **P1** | 재시도 시 | **재현됨** (`fr_carry.json`) | `first_scf_from` 원입력·출력·실행명·오염 표지 및 승계 단계 부모 기록 대조 |
| **⑦ P2 1건 + P3 1건** (R0 중복 키·감시기 실패 RC/누락 입력 표시 · `fo_submit` 설명) | **P2/P3** | 후속 정비 | **재현됨** (`fr_r0.json`) | 키 유일성·종료 상태·manifest 예상 단계 목록 대조 |

## 2. 다음 순서
- 사용자 진행 승인 시 ① `pseudo_local 0500` + §19 핀으로 `111`/`110` 즉시 해제, ② `010` 판독기 5건(`P0` 1 + `P1` 4) 병렬 마감.
