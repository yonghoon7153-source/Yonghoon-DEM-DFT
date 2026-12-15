---
title: "GK 처분표 — DEM 요청문 03 θ V1 단독 GJ 12차 재확인 (Codex GK · a01e4a64d / a199865ad) — ✅ V1 단독 최종 GO 마감 (3트랙 전원 GO 완료)"
date: 2026-12-15
updated: 2026-12-15
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, reconcile, letter]
letter: GK
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-15 (⚑ Claude 본 브랜치 반입 시 재검 · ✅ V1 단독 최종 GO 마감 · 잔여 P0–P3 0건 · 355건 오봉인 0건 · 추가 재승인 불필요 · 3트랙 전원 GO로 Claude 정본 복귀 준비 완료)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GK_prompt_dem03_gb_theta_v1_r12_2026_12_15.md`
회신 (Codex · 12-15 · `a01e4a64d` / `a199865ad` · **✅ V1 단독 최종 GO · 잔여 P0–P3 0건 · 추가 재승인 불필요**): `kb/reviews/codex_GK_reply_dem03_gb_theta_v1_r12_2026_12_15.md`
증거: `kb/reviews/codex_GK_evidence_2026_12_15/` (`SHA256SUMS` 12/12 OK · 원본 ZIP sha256 `2a3ce2fcea07f602…` · ZIP 155/155 OK · `gk_extra` 19건 & `gk_read` 80건 독립 재현 100% 일치)

> **⚑ agy 정리 — 본 브랜치 반입 시 재검.** ⛔ `W`·`σ̄` 수치 금지.
> - ✅ **DEM 03 θ V1 단독 (`ibb` GPU 1장 · `v1-run → v1-judge`) 최종 GO 마감 — 잔여 P0–P3 0건, 추가 선행 수정/재승인 라운드 불필요!**
> - ✅ 이로써 **대피 기간 3대 DFT 리뷰 트랙(`GF` Li₂S 0단계 · `GI` DEM 03 2단계 · `GK` DEM 03 θ V1 단독) 전원 최종 GO 완결** → 복귀 카드 `kb/projects/handoff_2026_12_15_return_to_origin.md` 로 **Claude 정본(`claude/friendly-meitner-lldvar`) 복귀**.

## 1. GK 독립 검증 확인표 (기준 `a01e4a64d` · `a199865ad`)

| 항목 | Codex GK 판정 | agy 독립 재현 확인 |
|---|---|---|
| **Q1 · GJ P0-1 (`_extra_state` 결속)** | **해제** (양쪽 접두어 충돌·이름변경·미입증 버퍼변환·버전불일치·활성단독 전부 차단 · `version_only` 예외 및 양쪽 버전 불일치 거부 확인) | ZIP `155/155` OK · 기존 256건 오봉인 0건(GJ 오승인 6건 전부 `calls=0, rc=2, sealed=False`) · 신규 `gk_extra` 19/19 JSON 일치 |
| **Q1 · GJ P2-1 (`ndarray` 원시 형상)** | **해제** (루트/내부 모두 `()` vs `(1,)` 구분 정상 · 동일 형상 4대조 통과) | `gj_arrays` 8/8 일치 (`scalar2scalar`/`vector2vector` PASS, 형상 변경 4건 차단) |
| **Q1 · GJ P2-2 (`_metadata`/`version_only` 읽기 미집계)** | **해제** (메타데이터 단독 조회 거부 · `meta_peek_none` 정상 통과) | 신규 `gk_read` 80건(메타 40 제외 / 가중치 40 기록) 100% JSON 일치 |
| **Q2 · 지정 파일 8개 SHA & 회귀/변이** | **통과** (`gb_theta_uma.py` `b7230a7b…` · `run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` · `test_run_gb_theta_uma_ibb.sh` `cca2e66b…` 바이트 동일) | `relax_uma_d3` 187/187 · `gb_theta_uma` 355/355 · `gb_csl_bicrystal` 142/142 · 러너 158/158 · 변이 57/57 RED · `v1-run --preflight` rc=0 |
| **Q3 · 최종 실행 승인** | **V1 단독 최종 GO** (잔여 P0–P3 0건 · 추가 재승인 불필요 · `sweep`/`V3b`/감시기 분리 유지) | `v1-run → v1-judge` 실측 실행은 Claude 정본 복귀 후 `ibb` GPU 1장(수 분)에서 바로 수행 |

## 2. 분리 유보 범위 (V1 실측 통과 후 처리)
- `sweep` / 5점 적합 / `V3b` / `watch_gb_theta_uma_ibb.sh` (기존 `FP` 후속 항목): V1 단독 실측(`v1-run → v1-judge`) 합격 판정 이후 `sweep` 진입 직전에 닫는다.
