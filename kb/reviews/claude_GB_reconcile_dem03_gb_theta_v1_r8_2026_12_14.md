---
title: "GB 처분표 — DEM 요청문 03 θ V1 단독 FY 8차 재확인 (Codex GB · 9b17c9c30 / 169a0a2b6) 대조 및 처분 계획"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, reconcile, letter]
letter: GB
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-14 (⚑ Claude 본 브랜치 반입 시 재검 · ZIP 105/105 & gb_extra 일치 · FY P1/P2 전부 해제 · 러너 OK · relax_uma_d3.py P0 2건만)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GB_prompt_dem03_gb_theta_v1_r8_2026_12_14.md`
회신 (Codex · 12-14 · `9b17c9c30` / `169a0a2b6` · **V1 단독 NO-GO · FY P1 3건+P2 전부 해제 · 러너 Q2 OK · `relax_uma_d3.py` P0 2건만**): `kb/reviews/codex_GB_reply_dem03_gb_theta_v1_r8_2026_12_14.md`
증거: `kb/reviews/codex_GB_evidence_2026_12_14/` (`SHA256SUMS` 22/22 OK · 원본 ZIP sha256 `46c7b6f04b0c91d6…` · `verify.py` 105/105 OK)

> **⚑ agy 정리 — 본 브랜치 반입 시 재검.** (⛔ 본 문서에 `W`·`σ̄` 수치 미기재)
> - **FY P1 3건 + P2 전부 해제 ✅ · `gb_theta_uma.py` 추가 결함 0건 · 러너 `73ab9b9d…` Q2 완전 통과 (158/158) · 변이 57/57 RED!**
> - **남은 범위 = `tools/wad/relax_uma_d3.py` 단일 파일 P0 딱 2건뿐!** (P1 0건 · P2 0건 · P3는 `fy_eval`/`fv_live` 구버전 단언 문구 정리만.)

## 1. GB 지적 대조 및 처분표

| 항목 | 심각도 | 위치 | 처분 (최소 수정) |
|---|---|---|---|
| **① 전체 `state_dict` 루트에 비텐서 `_extra_state` 존재 시 후보에서 탈락 → EMA 폴백 (`rich_mismatch`)** | **P0-1 (필수)** | `relax_uma_d3.py:232–248,319–328,698–705,1112–1123` | 사전 해석 전 원래 컨테이너 키·조회 경로를 항상 추적하고, 루트 `_extra_state` 등 비텐서 메타키를 명시 허용/분리해 전체 `state_dict` 가 후보에서 탈락하지 않게 유지하며, 조회된 전체 사전을 검증 불가하면 봉인 거부(EMA 폴백 금지) |
| **② `predictor` 와 `predict_unit` 공존 시 `predict_unit.model` 미검사 · `model` 속성 `AttributeError` 시 저장 사전 폴백 (`legacy_mismatch`, `split_mismatch`, `prop_mismatch`)** | **P0-2 (필수)** | `relax_uma_d3.py:411–425,447–474,833–844` | `predictor`, `predict_unit`, `calc.model` 전부를 수집해 동일 객체(`is`)만 합치고 서로 다른 모델/소유자가 공존하면 거부 · 선언된 `model`/`module` 속성의 조회 실패(`AttributeError` 포함)와 속성 부재(`hasattr`/descriptor 검사)를 구분해 조회 실패 시 저장 사전 대체 금지 (평가 전·봉인 전 동일 적용) |

## 2. 다음 순서
- 사용자 진행 승인 시 **`tools/wad/relax_uma_d3.py` 단일 파일**만 수정 (`gb_theta_uma.py` 및 러너 `73ab9b9d…` 무변경) 후 초단기 9차 재승인 → 즉시 `ibb` GPU 1장 V1 발사.
