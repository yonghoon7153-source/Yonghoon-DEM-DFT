---
title: "GG 처분표 — DEM 요청문 03 2단계 Σ1 이완 GD 10차 재확인 (Codex GG · 6463ae555 / dcc92997d) — 010 조건부 GO · 111-110/승계 NO-GO"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, reconcile, letter]
letter: GG
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-14 (⚑ Claude 본 브랜치 반입 시 재검 · R10 수정 완료 105308532 · 574/574 · 실행기 312/312 · 감시기 229/229 · 변이 176/176 RED · §19 핀 a2c302fdae8c… · 11차 GI 프롬프트 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GG_prompt_dem03_gb_stage2_tools_r10_2026_12_14.md`
회신 (Codex · 12-14 · `6463ae555` / `dcc92997d` · **010 조건부 GO / 111→110·승계 NO-GO**): `kb/reviews/codex_GG_reply_dem03_gb_stage2_tools_r10_2026_12_14.md`
증거: `kb/reviews/codex_GG_evidence_2026_12_14/` (`SHA256SUMS` 49/49 OK · 원본 ZIP sha256 `619e057d311eff99…` · ZIP 227/227 OK · 5/5 JSON 일치)

> **⚑ agy 정리 — 본 브랜치 반입 시 재검.** ⛔ `W` 수치 금지.
> - ✅ **GD P0-1 완전 해소 · P0 0건 · P3 0건 · 010 조건부 GO 획득 · Q2 전부 유지** (`1단계 3/3` · `R0 4/4+6/6` · `§19 3곳` · `fm_joint` · `569/274/220` · 변이 `150/150`).
> - 남은 항목은 **P1 2건 + P2 1건**뿐 (`010` 진행 중 402147 중단 불요).

## 1. GG 지적 대조 및 처분표

| 항목 | 심각도 | 경로 | 처분 (최소 수정) |
|---|---|---|---|
| **P1-1** · `tprnfor=.true.` 완료 단계 힘 블록 전체 누락(`n_f == 0`) 및 원자 수 헤더 누락/불일치 차단 (`gb_rigid_separation.py:2833,3173,3182,3905,3989` · `run_gb_relax_ibb.sbatch:506–509` · `watch_qe_chain_ibb.sh:290–293`) | **P1** | 010 자동인계 & 111→110 | 판독기(이완 + R4 별도 응력 SCF 포함)·실행기·감시기 3경로 모두 완료 단계에서 `nat_header == input_nat` 및 `n_force_blocks == n_scf` (힘 블록 0개 예외 제거) 강제 + §19 핀 3곳 동기화 |
| **P1-2** · 자식 `.in` 허용 3줄(`mixing_beta`/`prefix`/`outdir`) namelist 소속·위치 보존 제자리 비교 (`gb_rigid_separation.py:1269–1273, 1823–1870`) | **P1** | 실패 부모 승계 | 세 줄을 제거 비교하지 말고 부모의 원래 위치·namelist(`mixing_beta` ∈ `&ELECTRONS`, `prefix`/`outdir` ∈ `&CONTROL`, 각 정확히 1회) 그대로 값과 허용 주석만 제자리 정규화 비교 (`K_POINTS` 뒤 이동 6건 차단) |
| **P2** · BFGS 요약 공백·대소문자 통일 검출 및 `bfgs steps` 상한 대조 (`gb_rigid_separation.py:2758–2797`) | P2 | 실패 부모 승계 | 대소문자·다중 공백 포함 BFGS 요약 후보 통일 계수 및 `bfgs steps <= nstep` · `<= scf cycles` 검증(정상 거절 스텝 허용) |

## 2. 다음 절차
- ✅ **R10 수정 완료 (105308532 · 통합 코드 기준 `105308532`)**: P1 2 + P2 1 전건 반영 및 §19 핀 `a2c302fdae8c…` 동기화 (`574/574` · 실행기 `312/312` · 감시기 `229/229` · 변이 `176/176` RED · `GH`+`GG` 통합 `fm_joint` 100% PASS · `gg_*` 5종 전건 교정) → 11차 좁은 재승인 프롬프트 `kb/reviews/codex_GI_prompt_dem03_gb_stage2_tools_r11_2026_12_14.md` 작성.
