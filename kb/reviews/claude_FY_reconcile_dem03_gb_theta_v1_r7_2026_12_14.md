---
title: "FY 처분표 — DEM 요청문 03 θ V1 단독 FV 7차 재확인 (Codex FY · b20cbf1c7 / 8d29cfe45) 대조 및 처분 계획"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, reconcile, letter]
letter: FY
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-14 (⚑ Claude 본 브랜치 반입 시 재검 · R7 Python 2파일 수정 완료 9b17c9c30 · 러너 무변경 73ab9b9d… · 112/355/142/158 · 변이 57/57 RED · 8차 GB 프롬프트 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FY_prompt_dem03_gb_theta_v1_r7_2026_12_13.md`
회신 (Codex · 12-14 · `b20cbf1c7` / `8d29cfe45` · **V1 단독 NO-GO · 러너 Q2 통과 · 재승인 필수조건 `P0` 2건만**): `kb/reviews/codex_FY_reply_dem03_gb_theta_v1_r7_2026_12_13.md`
증거: `kb/reviews/codex_FY_evidence_2026_12_14/` (`SHA256SUMS` 22/22 OK · 원본 ZIP sha256 `640b65ff5e300f5e…` · `verify.py` 98/98 OK)

> **⚑ agy 정리 — 본 브랜치 반입 시 재검.** (⛔ 본 문서에 `W`·`σ̄` 수치 미기재)
> - 기존 FV 반례 전원 차단 · 러너 Q2 완전 통과(`73ab9b9d…` 바이트 동일 · 158/158 · 재심 제외 확정) · 변이 41+8 RED · `fv_paths` 43/43 손상 0.
> - **재승인 필수조건은 `relax_uma_d3.py` P0 딱 2건뿐!** (P1 3건은 운영 조건으로 분리 가능하지만 함께 고치면 더 견고 — 러너는 절대 미수정 유지).

## 1. FY 지적 대조 및 처분표

| 항목 | 심각도 | 위치 | 처분 (최소 수정) |
|---|---|---|---|
| **① 전체 `state_dict` 대조 실패 후 더 작은 EMA 사전으로 폴백해 버퍼 제외** (`dual_bare_stale`) | **P0-1 (필수)** | `relax_uma_d3.py:251–266,419–425,524–558,641–650` | 로더가 실제 적용한 가중치 출처를 대조 전에 고정하고 대조 실패 후 다른 체크포인트 사전으로 전환 금지 · 다른 체크포인트 사전에 존재하는 키가 `extra_live_buffer_keys` 예외로 빠지지 않게 차단 (`buffer_control` 런타임 전용 버퍼 유지) |
| **② 활성 모델 조회 실패 시 저장 사본(`predictor` 백업 메서드/속성)으로 대체** (`intermittent_saved_callable`, `unavailable_stale`) | **P0-2 (필수)** | `relax_uma_d3.py:328–373,619–656`, `gb_theta_uma.py:504–508,691–698` | 활성 모델 소유 객체와 조회 경로를 고정해 평가 전·봉인 직전 동일 대상을 검사하고, 해당 모델 존재 시 조회 실패하면 즉시 거부(평가 전 0회 · 봉인 직전 봉인 0건) |
| **③ P1 3건** (링크+`..` 경로 `.sha256` 중복 제거/전수 검사 · 해시·JSON 단일 바이트 읽기 TOCTOU 방지 · 진행 기록 2곳 `mkstemp` 고유 임시 파일) + **P2** (`layer.weight`/`module.layer.weight` 정규화 키 충돌 거부) + **P3** (중복 옵션 시 단일 `--json` 정리 설명 정정) | **P1 / P2 / P3** | `gb_theta_uma.py`, `relax_uma_d3.py` | 운영 조건으로 분리 가능하나 Python 2파일 수정 시 일괄 정리 권장 (러너 `73ab9b9d…` 절대 무변경) |

## 2. 다음 순서
- ✅ **R7 수정 완료 (971874937 · 통합 코드 기준 `9b17c9c30`)**: Python 2파일(`relax_uma_d3.py`, `gb_theta_uma.py`)만 수정 (`run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` 바이트 동일·무변경 유지) — 필수 P0 2건 + P1 3건 + P2 1건 전건 해결 (`112/112` · `355/355` · `142/142` · 러너 `158/158` · 변이 `57/57` RED · `fy_live`/`fy_eval`/`fy_paths`/`fy_judge` + `fv_*` 전건 통과) → 8차 좁은 재승인 프롬프트 `kb/reviews/codex_GB_prompt_dem03_gb_theta_v1_r8_2026_12_14.md` 작성.
