---
title: "GJ 처분표 — DEM 요청문 03 θ V1 단독 GH 11차 재확인 (Codex GJ · 105308532 / 8eefa098d) — V1 단독 NO-GO (relax_uma_d3 _extra_state P0-1 1묶음 + 비차단 P2 2건)"
date: 2026-12-15
updated: 2026-12-15
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, reconcile, letter]
letter: GJ
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-15 (⚑ Claude 본 브랜치 반입 시 재검 · R11 relax_uma_d3.py 1파일 수정 완료 a01e4a64d · gb_theta_uma/러너 무변경 · 187/355/142/158 · 변이 57/57 RED · 256건 오봉인 0건 · 12차 GK 프롬프트 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GJ_prompt_dem03_gb_theta_v1_r11_2026_12_14.md`
회신 (Codex · 12-15 · `105308532` / `8eefa098d` · **V1 단독 NO-GO**): `kb/reviews/codex_GJ_reply_dem03_gb_theta_v1_r11_2026_12_14.md`
증거: `kb/reviews/codex_GJ_evidence_2026_12_14/` (`SHA256SUMS` 35/35 OK · 원본 ZIP sha256 `58a15e578c9ede2f…` · ZIP 137/137 OK · 4/4 JSON 일치)

> **⚑ agy 정리 — 본 브랜치 반입 시 재검.** ⛔ `W`·`σ̄` 수치 금지.
> - ✅ **기존 209건(GH·GE·GB·FY) 오봉인 0건 · GE P0-2 해제 유지 · GH P2 루트 배열 통일 완료 · Q2 무변경 3파일 & 183/355/142/158 · 변이 57/57 전부 통과!**
> - 남은 항목은 **`tools/wad/relax_uma_d3.py` 1파일 `P0-1` 1묶음** (+ 비차단 `P2` 2건)뿐이며, Codex가 `gj_guard.py` 대조시험으로 기존 209건 유지 + 신규 39건 오봉인 0건까지 이미 검증 완료.

## 1. GJ 지적 대조 및 처분표

| 항목 | 심각도 | 범위 | 처분 (최소 수정 · `relax_uma_d3.py` 1파일만) |
|---|---|---|---|
| **P0-1** · 순수 `_extra_state` 접두어 정렬 충돌 거부 및 `version_only` 예외 외 키 집합·지문 전수 대조 (`relax_uma_d3.py:1176–1184, 1294–1305`) | **P0 (유일 차단)** | V1 단독 | (1) `model.` 접두어 제거 정렬 시 동일 키 충돌 발생하면 즉시 `None` 반환 → 거부(`collision`, `reverse`, `innerfirst`, `outerfirst` 순서 무관 차단). (2) 순수 `{"version": <int>}` dict만 `"version_only:"` 태그로 명시적 미매칭 예외 처리하고, 그 외 모든 `_extra_state` 는 체크포인트↔활성 모델 **키 집합 + 지문 완전 일치 (`c_pe == a_pe`)** 강제(`renamed`, `bufferalias` 차단). |
| **P2-1** · `ndarray` 원시 형상(`()` vs `(1,)`) 보존 해싱 (`relax_uma_d3.py:228–234`) | P2 (비차단) | V1 단독 | `np.ascontiguousarray` 호출 전에 원시 `tuple(int(d) for d in v.shape)` 를 먼저 기록해 `()` 와 `(1,)` 형상 지문을 엄격 구분(`gj_arrays.py` `scalar2vector`/`vector2scalar` 차단, `scalar2scalar`/`vector2vector` 유지) |
| **P2-2** · `_TrackedWeightsMixin` 내부 `_metadata` 조회는 가중치 읽기로 미집계 (`relax_uma_d3.py:386–395`) | P2 (비차단) | V1 단독 | `__getitem__`/`get` 에서 `key == "_metadata"` 인 경우 `inner_reads` 집계 제외(`meta_only_*` 차단, `meta_model_none` 및 `meta_peek_none` 유지) |

## 2. 다음 절차
- ✅ **R11 수정 완료 (a01e4a64d · 코드 기준 `a01e4a64d`)**: **`tools/wad/relax_uma_d3.py` 단일 파일만 수정** (`gb_theta_uma.py` `b7230a7b…` · `run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` 바이트 동일·무변경 유지) — 유일 차단 `P0-1` (`_extra_state` 접두어 충돌 거부 + `version_only` 명시 예외 외 1:1 전수 일치) + 비차단 `P2-1`/`P2-2` 전건 해결 (`187/187` · `355/355` · `142/142` · 러너 `158/158` · 변이 `57/57` RED · 256건 오봉인 0건) → 마지막 12차 좁은 재승인 프롬프트 `kb/reviews/codex_GK_prompt_dem03_gb_theta_v1_r12_2026_12_15.md` 작성.
