---
title: "GE 처분표 — DEM 요청문 03 θ V1 단독 GB 9차 재확인 (Codex GE · 18b9808a2 / d6753bc96) 대조 및 처분 계획"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, reconcile, letter]
letter: GE
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-14 (⚑ Claude 본 브랜치 반입 시 재검 · R9 relax_uma_d3.py 1파일 수정 완료 6463ae555 · gb_theta_uma/러너 무변경 · 156/355/142/158 · 변이 57/57 RED · 10차 GH 프롬프트 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GE_prompt_dem03_gb_theta_v1_r9_2026_12_14.md`
회신 (Codex · 12-14 · `18b9808a2` / `d6753bc96` · **V1 단독 NO-GO**): `kb/reviews/codex_GE_reply_dem03_gb_theta_v1_r9_2026_12_14.md`
증거: `kb/reviews/codex_GE_evidence_2026_12_14/` (`SHA256SUMS` 28/28 OK · 원본 ZIP sha256 `65deb4ed6af58fda…` · ZIP 114/114 OK · 4/4 JSON 일치)

> **⚑ agy 정리 — 본 브랜치 반입 시 재검.** ⛔ `W`·`σ̄` 수치 금지.
> - **기존 GB 14/14 · FY/FV 대조군 전부 통과 · Q2 무변경 3파일(`gb_theta_uma.py` `b7230a7b…` · 러너 `73ab9b9d…` · 시험 `cca2e66b…`) & `133/355/142/158` · 변이 `57/57` 전부 통과** (P1/P2/P3 0건).
> - Codex가 명시한 해제 출구: **`tools/wad/relax_uma_d3.py` 1파일만** 수정 — **P0-1은 지원 컨테이너/순수 메타데이터 화이트리스트 명시 + 미지원 중첩 컨테이너/배열/선택 불명 즉시 거부**, **P0-2는 Codex가 메모리 대조시험(`ge_owners_counterfactual.py`)으로 검증한 `type(obj).__getattribute__(obj, attr)` 1줄 적용!**

## 1. GE 지적 대조 및 처분표

| 항목 | 심각도 | 범위 | 처분 (최소 수정 · `relax_uma_d3.py` 1파일만) |
|---|---|---|---|
| **P0-1** · 허용 체크포인트 컨테이너/순수 메타데이터 화이트리스트 명시 및 중첩 가중치/비명시 선택 차단 (`relax_uma_d3.py:266–295, 403–412, 915–925, 1368–1374`) | **P0** | V1 단독 차단 | (1) 지원하는 최상위 컨테이너 형식과 순수 메타데이터(`_metadata` 버전 dict / primitive·bytes `_extra_state` 만 허용, tensor/ndarray 포함 중첩 dict·list·tuple 전부 거부) 명시. (2) 최상위·중첩 컨테이너(`model['state_dict']` 등) 중 미지원 중첩 텐서 컨테이너 존재 시 즉시 거부. (3) 다중 후보 컨테이너에서 키 존재 여부(`__contains__`)만으로 선택 추정 금지 — 실제 가중치 키 접근(read)으로 단일 선택이 입증되지 않으면 즉시 거부(`peek_clone_mismatch` 차단). |
| **P0-2** · 선언된 속성 조회 시 `__getattr__` 자동 위임 차단 (`relax_uma_d3.py:249–263, 584, 597, 1065`) | **P0** | V1 단독 차단 | `_lookup_attr_strict` 에서 `declared` 속성을 `type(obj).__getattribute__(obj, attr)` 로 직접 조회해 `AttributeError` 가 `__getattr__` 위임 저장 사본으로 가려지지 않도록 즉시 실패 처리 (`ge_owners_counterfactual.py` 검증 완료: 위임 5건 전부 차단 + 정상 6슬롯 별칭 유지). |

## 2. 다음 절차
- ✅ **R9 수정 완료 (c99db4a23 · 통합 코드 기준 `6463ae555`)**: **`tools/wad/relax_uma_d3.py` 단일 파일만 수정** (`gb_theta_uma.py` `b7230a7b…` · `run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` 바이트 동일·무변경 유지) — 허용 컨테이너·순수 메타데이터 화이트리스트 명시 & `type(obj).__getattribute__` 위임 차단 완료 (`156/156` · `355/355` · `142/142` · 러너 `158/158` · 변이 `57/57` RED · `ge_*` 71건 + `gb_extra` 14/14 전건 통과) → 10차 좁은 재승인 프롬프트 `kb/reviews/codex_GH_prompt_dem03_gb_theta_v1_r10_2026_12_14.md` 작성.
