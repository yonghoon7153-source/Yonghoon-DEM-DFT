---
title: "FZ 처분표 — Li₂S 양극 도핑 FW 8차 재확인 (Codex FZ · 9b17c9c30 / 169a0a2b6) 대조 및 처분 계획"
date: 2026-12-14
updated: 2026-12-14
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, reconcile, letter]
letter: FZ
track: li2s-cathode-doping
channel: claude
kind: reconcile
status: agy 정리 2026-12-14 (⚑ Claude 본 브랜치 반입 시 재검 · R8 수정 완료 18b9808a2 · li2s_screen 151/151 · 핵심변이 167/167 RED · 9차 GC 프롬프트 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FZ_prompt_li2s_cathode_doping_r8_2026_12_14.md`
회신 (Codex · 12-14 · `9b17c9c30` / `169a0a2b6` · **30칸 초안 GO · 공식 봉인/0단계 NO-GO**): `kb/reviews/codex_FZ_reply_li2s_cathode_doping_r8_2026_12_14.md`
증거: `kb/reviews/codex_FZ_evidence_2026_12_14/` (`SHA256SUMS` 33/33 OK · 원본 ZIP sha256 `8d5f11e6c2aa1a76…` · `verify.py` 83/83 OK)

> **⚑ agy 정리 — 본 브랜치 반입 시 재검.**
> - 기존 FW 6묶음 전부 차단 · `extract_gap.py` (`30d0933b…`) & `dissolution_energy.py` (`59d0cad6…`) 불변 · 변이 152/152 RED.
> - **남은 최소 해제조건은 딱 3건 (`P0-1`, `P0-2`, `P1`)** + 비차단 P2 2건 · P3 1건 (모두 `tools/doping/li2s_screen.py` 단일 파일 + 변이 추가).

## 1. FZ 지적 대조 및 처분표

| 항목 | 심각도 | 단계 | 처분 (최소 수정) |
|---|---|---|---|
| **① 소수 화학식(`Li1.9S`)을 `LiS` 로 해석해 수지 불가 목록 봉인 통과** (`li2s_screen.py:752–762,815–856`) | **P0-1 (필수)** | 공식 봉인 전 | 공용 `dissolution_energy.py` 불변 유지 · 봉인 검사에서 파서가 온전히 해석하는 양의 정수 화학식만 허용 (`Li1.9S`/`Li19S10` 모두 거부 · `valid_no_S` `LiS` 대조 유지) |
| **② 순방향 도핑/무도핑 셀을 봉인 `host.uma` 와 미대조** (`li2s_screen.py:3293–3304,3489–3511,7649–7652`) | **P0-2 (필수)** | 0단계 전 | `readout` 에서 봉인 `host.uma` 도 전달해 순방향 모든 행의 `a_conv_A`·`cell_A`·실제 셀을 UMA 기준에 대조 (역방향·E4는 기존 DFT 기준 유지) |
| **③ 선택행 E3 원값(`0.4999999996`)과 반올림 요약값(`0.5`) 괴리로 G0⑥ 역전** (`li2s_screen.py:3865–3882`) | **P1 (필수)** | 0단계 전 | 선택행 원값으로 직접 십진 비교하고 요약값과 판정이 갈리면 보류 (`E3_at`·정상 대조 유지) |
| **④ P2 2건 + P3 1건** (`selected.theoretical` 엄격 `bool` 타입 대조 · 중첩 `hop_id` 객체 내부 표기도 동일 대칭군 정규화 · `mp-fill` 검증 실패 시 기존 파일 미덮어쓰기) | **P2 / P3** | 동시 정비 | 위 3건과 함께 `li2s_screen.py` 에서 일괄 정리 |

## 2. 다음 순서
- ✅ **R8 수정 완료 (18b9808a2 · 통합 코드 기준 `18b9808a2`)**: 필수 3건(`P0-1`, `P0-2`, `P1`) + P2 2 + P3 1 전건 반영 (`extract_gap.py` `30d0933b…` · `dissolution_energy.py` `59d0cad6…` 불변 · `li2s_screen` 151/151 · 핵심 변이 167/167 RED · `fz_*` 4종 전건 교정) → 9차 좁은 재승인 프롬프트 `kb/reviews/codex_GC_prompt_li2s_cathode_doping_r9_2026_12_14.md` 작성.
