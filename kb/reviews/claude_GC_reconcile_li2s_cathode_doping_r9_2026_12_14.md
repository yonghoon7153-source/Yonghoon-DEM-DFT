---
title: "GC 처분표 — Li₂S 양극 도핑 FZ 9차 재확인 (Codex GC · 18b9808a2 / d6753bc96) 대조 및 처분 계획"
date: 2026-12-14
updated: 2026-12-14
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, reconcile, letter]
letter: GC
track: li2s-cathode-doping
channel: claude
kind: reconcile
status: agy 정리 2026-12-14 (⚑ Claude 본 브랜치 반입 시 재검 · R9 수정 완료 6463ae555 · li2s_screen 154/154 · 핵심변이 178/178 RED · 10차 GF 프롬프트 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GC_prompt_li2s_cathode_doping_r9_2026_12_14.md`
회신 (Codex · 12-14 · `18b9808a2` / `d6753bc96` · **30칸 채움·공식 봉인 GO / 0단계 진입 NO-GO**): `kb/reviews/codex_GC_reply_li2s_cathode_doping_r9_2026_12_14.md`
증거: `kb/reviews/codex_GC_evidence_2026_12_14/` (`SHA256SUMS` 37/37 OK · 원본 ZIP sha256 `0b7800c097aea938…` · ZIP 93/93 OK · 4/4 JSON 일치)

> **⚑ agy 정리 — 본 브랜치 반입 시 재검.**
> - ✅ **30칸 `manifest.json` 채움 · 공식 봉인 절차 GO 획득!** (FZ P0-1, P2-1/2, P3 및 `extract_gap.py` `30d0933b…` · `dissolution_energy.py` `59d0cad6…` 불변 확인).
> - **0단계 진입 남은 필수 해제조건은 `tools/doping/li2s_screen.py` 단 2건 (`P0`, `P1`)** + 비차단 P2 1 · P3 1 (순위 전용 P1 3건 분리 유지).

## 1. GC 지적 대조 및 처분표

| 항목 | 심각도 | 단계 | 처분 (최소 수정) |
|---|---|---|---|
| **P0** · G0② 실제 셀 필수화 + 봉인 셀 기준 최소 이미지(PBC) 검사 (`li2s_screen.py:3083–3099, 3636–3658, 8051–8054`) | **P0** | 0단계 차단 | 공식 판독에서 각 힘 행의 실제 셀 행렬(`cell_A` 또는 원본 셀) 필수화(누락·오격자 보류; forward=`host.uma`, reverse=`host.dft`) + 좌표/자리 대응을 봉인 셀 최소 이미지(PBC)로 검사(non-PBC 결합 길이 추정은 진단용으로만 유지) |
| **P1** · E3 JSON 숫자 토큰 원문 정밀도 보존 (`li2s_screen.py:319–327, 4014–4038, 7823–7825, 8041`) | **P1** | 0단계 차단 | `readout` JSON 로드시 E3 후보·요약·DFT 숫자 토큰을 `parse_float=Decimal` 로 원문 정밀도 보존(또는 float64 반올림 손실 토큰 판독 전 거부)해 `0.49999999999999999` vs `0.6` 경계 초과 차단 |
| **P2** · `selected.theoretical` 필수/복원 (`li2s_screen.py:991–1004`) | P2 | 비차단 | `selected` 항목에 `theoretical`(및 주요 필드) 누락 시 거부하거나 `docs` 에서 복원 |
| **P3** · `_dump` 원자적 쓰기 (`li2s_screen.py:7828–7830, 7996–8001`) | P3 | 비차단 | 같은 디렉터리 임시 파일(`mkstemp`)에 기록 후 `os.replace` 로 원자적 교체(중간 `OSError` 시 원본 0바이트 방지) |

## 2. 다음 절차
- ✅ **R9 수정 완료 (913e64fea · 통합 코드 기준 `6463ae555`)**: 필수 2건(`P0`, `P1`) + 비차단 `P2`/`P3` 전건 반영 (`extract_gap.py` `30d0933b…` · `dissolution_energy.py` `59d0cad6…` 불변 · `li2s_screen` 154/154 · 핵심 변이 178/178 RED · `gc_*` 4종 전건 교정) → 10차 좁은 재승인 프롬프트 `kb/reviews/codex_GF_prompt_li2s_cathode_doping_r10_2026_12_14.md` 작성.
