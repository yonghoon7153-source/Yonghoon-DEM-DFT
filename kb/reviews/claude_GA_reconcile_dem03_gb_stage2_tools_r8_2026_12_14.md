---
title: "GA 처분표 — DEM 요청문 03 2단계 Σ1 이완 FX 8차 재확인 (Codex GA · 9b17c9c30 / 169a0a2b6) 대조 및 처분 계획"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, reconcile, letter]
letter: GA
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-14 (⚑ Claude 본 브랜치 반입 시 재검 · R8 수정 완료 18b9808a2 · 563/563 · 실행기 241/241 · 감시기 210/210 · 변이 128/128 RED · §19 핀 7e50747b2fef… · 9차 GD 프롬프트 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GA_prompt_dem03_gb_stage2_tools_r8_2026_12_14.md`
회신 (Codex · 12-14 · `9b17c9c30` / `169a0a2b6` · **010 / 111→110 / 승계 NO-GO · Q2 OK · `402147` 완주 유지**): `kb/reviews/codex_GA_reply_dem03_gb_stage2_tools_r8_2026_12_14.md`
증거: `kb/reviews/codex_GA_evidence_2026_12_14/` (`SHA256SUMS` 41/41 OK · 원본 ZIP sha256 `7c6f45c355299d8a…` · `verify.py` 197/197 OK)

> **⚑ agy 정리 — 본 브랜치 반입 시 재검.** (⛔ 본 문서에 `W` 수치 미기재)
> - 기존 FX 반례 전원 차단 · Q2 완전 통과(`547/547` · `211/211` · `202/202` · 변이 108/108 · 1단계 3/3 · R0 4/4+6/6 · `fm_joint` PASS) · `402147` 완주 유지.

## 1. GA 지적 대조 및 처분표

| 항목 | 심각도 | 적용 시점 | 처분 (최소 수정) |
|---|---|---|---|
| **① 단일 힘 헤더~합계 사이 2묶음 원자행 삽입 시 앞 묶음만 채택 → R2 역전** (`gb_rigid_separation.py:2238–2268,2610–2625`) | **P0-1 (필수)** | **010 판독 전** | 한 헤더부터 유일한 `Total force` 까지 전체를 검사해 총힘 원자번호 `1..nat` 정확히 1회씩만 허용 (명명된 성분별 기여 대조 유지) |
| **② 실패 부모 첫 SCF+경계 제거 시 빈 카운터 통과 → 둘째 SCF를 첫 힘으로 승계** (`gb_rigid_separation.py:1729–1732,2549–2603,4113–4128`) | **P0-2 (필수)** | **승계 전** | 발급·판독 양쪽에서 남아 있는 BFGS 요약과 SCF·에너지 수, 이온 이동 경계·순번을 대조 (정상 1 SCF·이동 0 빈 카운터 보존) |
| **③ 두 셸에서 중간 `ATOMIC_POSITIONS` 유실(`pre_pos=0`) 통과 → 04 실행 & green4** (`run_gb_relax_ibb.sbatch:312–349`, `watch_qe_chain_ibb.sh:115–152`) | **P1-1 (필수)** | **111·110 제출 전** | 두 셸 모두 N회 SCF의 `N−1` 개 경계마다 중간 좌표 정확히 1회 요구(1 SCF BFGS 머리말 허용) + §19 실행기 핀 3곳 재동기화 |
| **④ 최종 좌표 뒤 힘 헤더·합계 없는 힘 블록·수렴문 Python만 허용** (`gb_rigid_separation.py:2288,2611–2618,2890–2897`) | **P1-2 (필수)** | **010 판독 전** | 최종 좌표 구간 이후를 줄별로 검사(`re.MULTILINE`)해 후행 힘 헤더/불완전 힘/수렴문 모두 거부 |
| **⑤ P2 3묶음** (재개 초기 CPU 자원 거부 시 기존 `done.txt`/`STOPPED.txt` 보존 · `STOP` 명시 RC 및 자식 `mixing_beta` 재시도 선언 대조 · CLI `allow_abbrev=False` / 누락 인수 낡은 CSV 정리 / 배타 임시 파일) | **P2** | 동시 정비 | P0·P1 수정 시 함께 정리 |

## 2. 다음 순서
- ✅ **R8 수정 완료 (947225e97 · 통합 코드 기준 `18b9808a2`)**: P0 2 + P1 2 + P2 3 전건 반영 및 §19 핀 `7e50747b2fef…` 동기화 (`563/563` · 실행기 `241/241` · 감시기 `210/210` · 변이 `128/128` RED · `GB`+`GA` 통합 `fm_joint` 100% PASS · `ga_*` 5종 전건 교정) → 9차 좁은 재승인 프롬프트 `kb/reviews/codex_GD_prompt_dem03_gb_stage2_tools_r9_2026_12_14.md` 작성.
