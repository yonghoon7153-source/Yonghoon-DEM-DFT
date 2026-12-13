---
title: "FQ 처분표 — Li₂S 양극 도핑 FN 5차 재확인 (Codex FQ · 20ebe864c / 02ab9fd49) 대조 및 처분 계획"
date: 2026-12-13
updated: 2026-12-13
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, reconcile, letter]
letter: FQ
track: li2s-cathode-doping
channel: claude
kind: reconcile
status: agy 정리 2026-12-13 (⚑ 일요일 Claude 재검 · 5/5 반례 스크립트 100% 재현 일치 · 봉인 2건 + 0단계 2건 처분 대기)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FQ_prompt_li2s_cathode_doping_r5_2026_12_13.md`
회신 (Codex · 12-13 · `20ebe864c` / `02ab9fd49` · **30칸 초안 GO · 공식 봉인/0단계 NO-GO**): `kb/reviews/codex_FQ_reply_li2s_cathode_doping_r5_2026_12_13.md`
증거: `kb/reviews/codex_FQ_evidence_2026_12_13/` (`SHA256SUMS` 22/22 OK · 원본 ZIP sha256 `e0bfb782410f49cc…` · `verify.py` 51/51 OK)

> **⚑ agy 정리 — 일요일 Claude 재검.**
> - **독립 재현 (`20ebe864c`)**: 8/8 파일 SHA-256 일치 · `extract_gap.py` (`30d0933b…`) 불변 · 5개 FQ 반례 스크립트(`fq_seal_extra` · `fq_roles_extra` · `fq_qe_extra` · `fq_controls` · `fq_site`) 전부 재현 일치 ✓.
> - **차단 범위 (Codex Q3 명시)**: 봉인 전 2건(`P0-1`, `P1`) + 0단계 진입 전 2건(`P0-2`, `P0-3`) = **총 4건**만 닫으면 됨 (`P2`/`P3` 및 사전에 분리한 순위 전용 P1 3건은 차단 조건 제외).

## 1. FQ 지적 대조 및 처분표

| 항목 | 심각도 | 단계 | 우리 재현 (`20ebe864c`) | 처분 (최소 수정) |
|---|---|---|---|---|
| **① MP 후보 집합 재계산 누락** (`li2s_screen.py:825–851,5137–5159`) | **P0** | 봉인 전 | **재현됨** (`fq_seal_extra.json`) | 봉인·재검증 시 원본 docs 에서 `select_shell(docs, 0.10)` 직접 재실행 후 선택 목록 정확 일치 대조 |
| **② G0 실제 점유 궤도·고정 도펀트·허용 공공 이동·DFT 최저 상태 & `site_check` 미연결** (`li2s_screen.py:2222–2618`) | **P0** | 0단계 전 | **재현됨** (`fq_roles_extra.json` · `fq_site`) | 실제 점유 궤도·구조 지문·고정 도펀트·허용 공공 이동·DFT 최저 상태 대조 및 기존 `site_check` 를 G0 판정에 필수 연결 |
| **③ G1 생산 E4 출처 결속 미흡(Cu/I 재사용·자기 차감·일반 `gap_record` 우회)** (`li2s_screen.py:2130–2177,2705–2751`) | **P0** | 0단계 전 | **재현됨** (`fq_qe_extra.json` · `fq_roles_extra.json`) | 생산 E4 판독 증명을 봉인 SHA·G0 C* 부모·실제 이완 구조·원출력에 결속, Cu/I↔Zr 출력 중복 거부, 공통 무도핑 원본 확인 |
| **④ 6종 동일 GBRV PP 검사 누락(비GBRV `Zr.pbe-spn-kjpaw.UPF` 봉인)** (`li2s_screen.py:795–824,5125–5136`) | **P1** | 봉인 전 | **재현됨** (`fq_seal_extra.json`) | `build_neb_inputs.py` 와 동일한 GBRV 이름·디렉터리 해시 검증을 6종 전체에 적용 |
| **⑤ P2 3건 + P3 1건** (역순 E(V) 세 열 동시 정렬 · JSON 중복 키 거부 · 별도 폴더 상대경로→절대경로 · 요청서 기록 정정) | **P2/P3** | 비차단 | **확인됨** | P0/P1 수정 시 함께 정리 |

## 2. 다음 순서
- 사용자 진행 승인 후 위 4건(`P0-1..3`, `P1`) + P2 정리 일괄 수정.
