---
title: "GI 처분표 — DEM 요청문 03 2단계 Σ1 이완 GG 11차 재확인 (Codex GI · 105308532 / 8eefa098d) — ✅ 전 경로 최종 GO 마감"
date: 2026-12-15
updated: 2026-12-15
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, reconcile, letter]
letter: GI
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-15 (⚑ Claude 본 브랜치 반입 시 재검 · ✅ 전 경로 최종 GO 마감 — 010 GO · 111→110 조건부 GO(FU P1-4) · 승계 GO · P0/P1/P3 0건 · 추가 재승인 불필요)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GI_prompt_dem03_gb_stage2_tools_r11_2026_12_14.md`
회신 (Codex · 12-15 · `105308532` / `8eefa098d` · **✅ 010 GO · 111→110 조건부 GO(FU P1-4) · 실패 부모 승계 GO · 추가 재승인 불필요**): `kb/reviews/codex_GI_reply_dem03_gb_stage2_tools_r11_2026_12_14.md`
증거: `kb/reviews/codex_GI_evidence_2026_12_14/` (`SHA256SUMS` 52/52 OK · 원본 ZIP sha256 `a6690561c93d4a80…` · ZIP 241/241 OK · 4/4 JSON 일치)

> **⚑ agy 정리 — 본 브랜치 반입 시 재검.** ⛔ `W` 수치 금지.
> - ✅ **DEM 03 2단계 Σ1 이완 전 경로 최종 GO 마감 (추가 Codex 재승인 라운드 불필요)!**
> - GG P1-1/P1-2/P2 전부 해제 · 1단계 3/3 · R0 4/4+6/6 · §19 3곳 (`a2c302fdae8c…`) · `fm_joint` · 574/312/229 · 변이 176/176 전부 보존 확인.

## 1. GI 비차단 참고 항목 (이번 실행 선행 수정 불요)

| 항목 | 심각도 | 기록 (후속 정비 시 참고) |
|---|---|---|
| **P2-1** · 한 줄에 `Total force =` 2회 동시 기재 (`gb_rigid_separation.py:2415,2474` · 실행기 `518–530` · 감시기 `302–314`) | P2 (비차단) | 정상 `Total SCF correction` 접미사 유지하되 한 줄당 `Total force =` 표지 1회만 허용 |
| **P2-2** · 힘 블록 뒤에 원자 수 헤더가 뒤늦게 나오는 비정형 출력 (`실행기 330–332,611–612` · `감시기 114–116,395–396`) | P2 (비차단) | Python 판독기는 이미 차단. 추후 셸 정비 시 최종 검사에서 `f_ref_nat == nat` 재대조 |

## 2. 실행 조건 및 다음 절차
- **010 (`402147`)**: 완료 후 기존 게이트 합격 시 공식 판독·자동 인계 **GO**.
- **111 (3 GPU) → 110 (4 GPU)**: §19 순서 및 `FU P1-4` 운영 조건(잡별 전용 폴더 · 읽기 전용 `pseudo_local` · 동시 동기화/복원/재개 금지) 유지하에 제출 **GO**.
- **실패 부모 승계**: 기존 증빙·입력 검사 통과 시 승계 **GO**.
