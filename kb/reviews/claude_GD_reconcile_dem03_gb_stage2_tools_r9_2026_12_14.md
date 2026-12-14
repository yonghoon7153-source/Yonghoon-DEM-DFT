---
title: "GD 처분표 — DEM 요청문 03 2단계 Σ1 이완 GA 9차 재확인 (Codex GD · 18b9808a2 / d6753bc96) 대조 및 처분 계획"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, reconcile, letter]
letter: GD
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-14 (⚑ Claude 본 브랜치 반입 시 재검 · R9 수정 완료 6463ae555 · 569/569 · 실행기 274/274 · 감시기 220/220 · 변이 150/150 RED · §19 핀 c1ad116e1e03… · 10차 GG 프롬프트 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GD_prompt_dem03_gb_stage2_tools_r9_2026_12_14.md`
회신 (Codex · 12-14 · `18b9808a2` / `d6753bc96` · **010/111-110/승계 NO-GO**): `kb/reviews/codex_GD_reply_dem03_gb_stage2_tools_r9_2026_12_14.md`
증거: `kb/reviews/codex_GD_evidence_2026_12_14/` (`SHA256SUMS` 45/45 OK · 원본 ZIP sha256 `cbce09d33009e261…` · ZIP 213/213 OK · 5/5 JSON 일치)

> **⚑ agy 정리 — 본 브랜치 반입 시 재검.** ⛔ `W` 수치 금지.
> - **Q1 기존 GA 반례 전부 차단 · Q2 전부 유지** (1단계 3/3 · R0 4/4+6/6 · 봉인 3종 · §19 3곳 · `fm_joint` · `563/241/210` · 변이 `128/128` · P3 0건 · `010` 중단/재계산 불요).
> - 남은 5건(`P0-1`, `P1-1`, `P1-2`, `P1-3`, `P2`) 모두 명확한 국소 보강.

## 1. GD 지적 대조 및 처분표

| 항목 | 심각도 | 경로 | 처분 (최소 수정) |
|---|---|---|---|
| **P0-1** · SCF 내 `Writing all to output data dir` 뒤 소속 없는 원자행·중복 `Total force` 차단 (`gb_rigid_separation.py:2277–2312, 2754–2777`) | **P0** | 010 공식 인계 | 각 SCF 구간 끝까지 스캔해 힘 블록 종료 후 소속 없는 원자행·두 번째 `Total force` 전부 거부(정상 이름 있는 기여도 블록 보존) |
| **P1-1** · 모든 SCF 힘 블록 `1..nat` 완결 + 단일 `Total force` 검사 (`run_gb_relax_ibb.sbatch:369–437` · `watch_qe_chain_ibb.sh:153–221` · 판독기 `2371–2378, 2732–2756`) | **P1** | 010 & 111→110 | 3경로 모두 완결 이완의 매 SCF 힘 블록에서 주 힘 `1..nat`(기여도 전환 전 포함)와 `Total force` 정확히 1개 강제 + §19 핀 3곳 동기화 |
| **P1-2** · 실패 부모 BFGS 성공+실패 요약 합쳐 유일·에너지/주기/이동 일관성 선검사 (`gb_rigid_separation.py:1075–1091, 1724–1734, 2667–2702, 4302–4318`) | **P1** | 실패 부모 승계 | 성공·실패 BFGS 요약 합산 유일성 및 요약 횟수↔에너지/주기/이동 대조를 좌표 유무 분기 앞과 `read_relax` 양쪽에서 강제(첫 SCF 도중 중단 경로 보존) |
| **P1-3** · 자식 `.in` 허용 3줄(`mixing_beta`/`prefix`/`outdir`) 단일 대입(+주석)만 허용 (`gb_rigid_separation.py:1261–1265, 1813–1841`) | **P1** | 실패 부모 승계 | 허용 3줄에 쉼표로 이어 쓴 추가 설정·중복 `mixing_beta` 전부 거부(단일 허용 대입+선택적 주석 또는 부모 재생성 줄 일치) |
| **P2** · 재개 백업 실패 시 원본 `STOP`/`done` 보존 & `rc=` 불완전 토큰 거부 (`run_gb_relax_ibb.sbatch:578–590` · 판독기 `3239–3246`) | P2 | 재개/승계 | 백업·사전검사 완료 전 원본 `STOPPED.txt`/`done.txt` 불변 유지 + `rc=` / `rc= 0` 불완전 토큰 거부 |

## 2. 다음 절차
- ✅ **R9 수정 완료 (6463ae555 · 통합 코드 기준 `6463ae555`)**: P0 1 + P1 3 + P2 1 전건 반영 및 §19 핀 `c1ad116e1e03…` 동기화 (`569/569` · 실행기 `274/274` · 감시기 `220/220` · 변이 `150/150` RED · `GE`+`GD` 통합 `fm_joint` 100% PASS · `gd_*` 5종 전건 교정) → 10차 좁은 재승인 프롬프트 `kb/reviews/codex_GG_prompt_dem03_gb_stage2_tools_r10_2026_12_14.md` 작성.
